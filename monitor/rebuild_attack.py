"""Rebuild-Tree attack simulation and detection for Bharat Trust Log.

Simulates a rogue log server that rewrites or deletes an earlier record in both
the Department DB and Public Log, rebuilds the entire Merkle tree from scratch,
and signs a fresh checkpoint. The Watchdog catches the rewrite using its saved
earlier signed checkpoint and RFC 6962 consistency proof verification.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from fastapi import FastAPI

from core.merkle import MerkleTree
from core.models import compute_leaf_hash, compute_record_hash
from monitor.watchdog import ALERT_CONSISTENCY_INVALID, Alert, Watchdog

REBUILD_TREE_DETECTED = "REBUILD_TREE_DETECTED"
CONSISTENT = "CONSISTENT"


@dataclass
class RebuildAttackResult:
    """Outcome of a rebuild-tree detection check."""

    detected: bool
    status: str
    old_tree_size: int
    new_tree_size: int
    old_root_hash: str
    new_root_hash: str
    alerts: list[Alert]

    def to_dict(self) -> dict[str, Any]:
        return {
            "detected": self.detected,
            "status": self.status,
            "old_tree_size": self.old_tree_size,
            "new_tree_size": self.new_tree_size,
            "old_root_hash": self.old_root_hash,
            "new_root_hash": self.new_root_hash,
            "alerts": [a.to_dict() for a in self.alerts],
        }


def simulate_rebuild_attack(
    app: FastAPI,
    target_seq: int = 0,
    new_payload: dict[str, Any] | None = None,
    append_extra: bool = False,
    delete_entry: bool = False,
) -> dict[str, Any]:
    """Simulate a rogue log server rewriting/deleting an earlier entry and rebuilding the tree.

    Both DeptDB and PublicLogStore are updated consistently with each other, and
    the Merkle tree is rebuilt from scratch so that a naive snapshot check passes
    and the new checkpoint carries a valid Ed25519 signature.
    """
    state = app.state.service
    old_size = state.tree.size
    old_root = state.tree.root

    entries = state.log_store.list_entries(offset=0, limit=1_000_000)
    if target_seq < 0 or target_seq >= len(entries):
        raise ValueError(f"target_seq {target_seq} out of range (0..{len(entries) - 1})")

    target_entry = entries[target_seq]
    record_id = target_entry["record_id"]
    version = int(target_entry["version"])

    if delete_entry:
        state.dept_db.delete_record(record_id, version=version)
        remaining = [e for e in entries if e["seq"] != target_seq]
        # Re-number seqs and recompute leaf hashes from scratch
        rebuilt_entries: list[dict[str, Any]] = []
        for new_seq, entry in enumerate(remaining):
            rebuilt = dict(entry)
            rebuilt["seq"] = new_seq
            rebuilt["leaf_hash"] = compute_leaf_hash(rebuilt)
            rebuilt_entries.append(rebuilt)
    else:
        dept_rec = state.dept_db.get_record(record_id, version=version)
        if dept_rec is None:
            raise ValueError(f"Record {record_id} v{version} not found in DeptDB")

        tampered_payload = (
            new_payload
            if new_payload is not None
            else {**dept_rec["payload"], "owner": "Rogue Rewrite Owner", "tampered": True}
        )
        state.dept_db.update_record(record_id, version=version, payload=tampered_payload)
        updated_rec = state.dept_db.get_record(record_id, version=version)
        assert updated_rec is not None

        new_record_hash = compute_record_hash(updated_rec["salt"], updated_rec["payload"])
        rebuilt_entries = []
        for entry in entries:
            rebuilt = dict(entry)
            if rebuilt["seq"] == target_seq:
                rebuilt["record_hash"] = new_record_hash
                rebuilt["leaf_hash"] = compute_leaf_hash(rebuilt)
            rebuilt_entries.append(rebuilt)

    # Rewrite public_log from scratch
    state.log_store.reset()
    for entry in rebuilt_entries:
        state.log_store.append_leaf(entry)
    state.tree = MerkleTree([e["leaf_hash"] for e in rebuilt_entries])

    if append_extra:
        state.append_record(
            {
                "record_id": "LAND-ROGUE-9999",
                "department": "land_records",
                "version": 1,
                "status": "active",
                "prev_record_hash": None,
                "issued_at": "2027-01-20T12:00:00Z",
                "salt": "rogue_salt_1234567890",
                "payload": {"plot": "Plot 999", "owner": "Cover Story", "area_sqm": 100},
            }
        )

    return {
        "target_seq": target_seq,
        "record_id": record_id,
        "old_tree_size": old_size,
        "new_tree_size": state.tree.size,
        "old_root_hash": old_root,
        "new_root_hash": state.tree.root,
    }


def detect_rebuild_tree(watchdog: Watchdog) -> RebuildAttackResult:
    """Run the Watchdog and determine whether a rebuild-tree attack occurred."""
    prev_cp = watchdog.latest_checkpoint
    report = watchdog.run_check()

    curr_cp = report.checkpoint or {}
    old_size = int(prev_cp["tree_size"]) if prev_cp else int(curr_cp.get("tree_size", 0))
    old_root = str(prev_cp["root_hash"]) if prev_cp else str(curr_cp.get("root_hash", ""))
    new_size = int(curr_cp.get("tree_size", 0))
    new_root = str(curr_cp.get("root_hash", ""))

    consistency_alerts = [
        a for a in report.alerts if a.alert_type == ALERT_CONSISTENCY_INVALID
    ]
    detected = (not report.consistency_verified) or len(consistency_alerts) > 0

    return RebuildAttackResult(
        detected=detected,
        status=REBUILD_TREE_DETECTED if detected else CONSISTENT,
        old_tree_size=old_size,
        new_tree_size=new_size,
        old_root_hash=old_root,
        new_root_hash=new_root,
        alerts=report.alerts,
    )
