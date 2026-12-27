"""Independent Watchdog auditor for Bharat Trust Log.

Recomputes record_hash and leaf_hash from Department DB records, compares them
against the Public Log, verifies Ed25519-signed checkpoints and Merkle
consistency proofs, and reports Edit, Delete, and Backdate anomalies.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from core.merkle import compute_root, verify_consistency
from core.models import compute_leaf_hash, compute_record_hash
from core.signing import verify_checkpoint
from log_server.dept_db import DeptDB

ALERT_EDIT = "EDIT"
ALERT_DELETE = "DELETE"
ALERT_BACKDATE = "BACKDATE"
ALERT_CHECKPOINT_INVALID = "CHECKPOINT_INVALID"
ALERT_CONSISTENCY_INVALID = "CONSISTENCY_INVALID"
ALERT_LINK_BROKEN = "LINK_BROKEN"


@dataclass
class Alert:
    """Represents a single tamper or integrity anomaly detected by the Watchdog."""

    alert_type: str
    record_id: str | None = None
    version: int | None = None
    seq: int | None = None
    department: str | None = None
    expected_hash: str | None = None
    actual_hash: str | None = None
    expected_leaf_hash: str | None = None
    actual_leaf_hash: str | None = None
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class WatchdogReport:
    """Result of a full Watchdog audit pass."""

    alerts: list[Alert]
    checked_entries: int
    checked_records: int
    checkpoint: dict[str, Any] | None
    consistency_verified: bool

    @property
    def ok(self) -> bool:
        return len(self.alerts) == 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "checked_entries": self.checked_entries,
            "checked_records": self.checked_records,
            "consistency_verified": self.consistency_verified,
            "checkpoint": self.checkpoint,
            "alerts": [a.to_dict() for a in self.alerts],
        }


class Watchdog:
    """Audits Department DB records against the Public Log and saved checkpoints."""

    def __init__(
        self,
        client: Any,
        dept_db: DeptDB | str | Path | None = None,
        checkpoint_path: str | Path | None = None,
    ) -> None:
        self.client = client
        if isinstance(dept_db, (str, Path)):
            self.dept_db: DeptDB | None = DeptDB(dept_db)
        else:
            self.dept_db = dept_db
        self.checkpoint_path = Path(checkpoint_path) if checkpoint_path is not None else None
        self._checkpoints: list[dict[str, Any]] = self._load_checkpoints()

    @property
    def checkpoints(self) -> list[dict[str, Any]]:
        return list(self._checkpoints)

    @property
    def latest_checkpoint(self) -> dict[str, Any] | None:
        return self._checkpoints[-1] if self._checkpoints else None

    def _load_checkpoints(self) -> list[dict[str, Any]]:
        if self.checkpoint_path is None or not self.checkpoint_path.exists():
            return []
        with self.checkpoint_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return list(data) if isinstance(data, list) else []

    def _save_checkpoint(self, checkpoint: dict[str, Any]) -> None:
        self._checkpoints.append(checkpoint)
        if self.checkpoint_path is not None:
            self.checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
            with self.checkpoint_path.open("w", encoding="utf-8") as f:
                json.dump(self._checkpoints, f, indent=2)

    def _fetch_all_entries(self) -> list[dict[str, Any]]:
        entries: list[dict[str, Any]] = []
        offset = 0
        limit = 1000
        while True:
            resp = self.client.get(
                "/log/entries", params={"offset": offset, "limit": limit}
            )
            resp.raise_for_status()
            data = resp.json()
            batch = data.get("entries", [])
            entries.extend(batch)
            if len(batch) < limit or len(entries) >= data.get("tree_size", len(entries)):
                break
            offset += len(batch)
        return entries

    def _fetch_dept_record_http(
        self, record_id: str, version: int
    ) -> dict[str, Any] | None:
        resp = self.client.get(
            f"/dept/records/{record_id}", params={"version": version}
        )
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.json()

    def _verify_checkpoint_and_consistency(
        self, entries: list[dict[str, Any]]
    ) -> tuple[dict[str, Any] | None, bool, list[Alert]]:
        alerts: list[Alert] = []
        resp = self.client.get("/log/checkpoint")
        resp.raise_for_status()
        checkpoint = resp.json()

        if not verify_checkpoint(checkpoint):
            alerts.append(
                Alert(
                    alert_type=ALERT_CHECKPOINT_INVALID,
                    expected_hash=checkpoint.get("root_hash"),
                    detail="Checkpoint Ed25519 signature verification failed",
                )
            )
            return checkpoint, False, alerts

        computed_root = compute_root([e["leaf_hash"] for e in entries])
        if checkpoint.get("tree_size") != len(entries) or (
            checkpoint.get("root_hash") != computed_root
        ):
            alerts.append(
                Alert(
                    alert_type=ALERT_CHECKPOINT_INVALID,
                    expected_hash=checkpoint.get("root_hash"),
                    actual_hash=computed_root,
                    detail=(
                        f"Checkpoint root/size mismatch: checkpoint=(size={checkpoint.get('tree_size')}, "
                        f"root={checkpoint.get('root_hash')}), computed=(size={len(entries)}, root={computed_root})"
                    ),
                )
            )
            return checkpoint, False, alerts

        consistency_ok = True
        prev_cp = self.latest_checkpoint
        if prev_cp is not None:
            prev_size = int(prev_cp["tree_size"])
            curr_size = int(checkpoint["tree_size"])
            if curr_size < prev_size:
                consistency_ok = False
                alerts.append(
                    Alert(
                        alert_type=ALERT_CONSISTENCY_INVALID,
                        expected_hash=prev_cp["root_hash"],
                        actual_hash=checkpoint["root_hash"],
                        detail=f"Log truncated: previous tree_size={prev_size}, current={curr_size}",
                    )
                )
            elif curr_size == prev_size:
                if checkpoint["root_hash"] != prev_cp["root_hash"]:
                    consistency_ok = False
                    alerts.append(
                        Alert(
                            alert_type=ALERT_CONSISTENCY_INVALID,
                            expected_hash=prev_cp["root_hash"],
                            actual_hash=checkpoint["root_hash"],
                            detail=f"Log equivocation at tree_size={curr_size}: root_hash changed",
                        )
                    )
            elif prev_size > 0:
                c_resp = self.client.get(
                    "/log/consistency",
                    params={"from_size": prev_size, "to_size": curr_size},
                )
                if c_resp.status_code != 200:
                    consistency_ok = False
                    alerts.append(
                        Alert(
                            alert_type=ALERT_CONSISTENCY_INVALID,
                            expected_hash=prev_cp["root_hash"],
                            actual_hash=checkpoint["root_hash"],
                            detail=f"Consistency proof request failed (HTTP {c_resp.status_code})",
                        )
                    )
                else:
                    c_data = c_resp.json()
                    proof = c_data.get("proof", [])
                    if (
                        c_data.get("from_root") != prev_cp["root_hash"]
                        or c_data.get("to_root") != checkpoint["root_hash"]
                        or not verify_consistency(
                            prev_size,
                            curr_size,
                            prev_cp["root_hash"],
                            checkpoint["root_hash"],
                            proof,
                        )
                    ):
                        consistency_ok = False
                        alerts.append(
                            Alert(
                                alert_type=ALERT_CONSISTENCY_INVALID,
                                expected_hash=prev_cp["root_hash"],
                                actual_hash=checkpoint["root_hash"],
                                detail=(
                                    f"Consistency proof failed between size {prev_size} and {curr_size}"
                                ),
                            )
                        )

        if consistency_ok and not alerts:
            self._save_checkpoint(checkpoint)

        return checkpoint, consistency_ok, alerts

    def run_check(self) -> WatchdogReport:
        """Run a full audit comparing Department DB, Public Log, and checkpoints."""
        entries = self._fetch_all_entries()
        checkpoint, consistency_ok, cp_alerts = self._verify_checkpoint_and_consistency(
            entries
        )
        alerts: list[Alert] = list(cp_alerts)

        # Index public log entries by (record_id, version) for link & completeness checks.
        log_by_key: dict[tuple[str, int], dict[str, Any]] = {}
        for entry in entries:
            log_by_key[(entry["record_id"], int(entry["version"]))] = entry

        # Load all Department DB records if direct DB access is configured.
        dept_by_key: dict[tuple[str, int], dict[str, Any]] | None = None
        if self.dept_db is not None:
            dept_records = self.dept_db.list_records()
            dept_by_key = {
                (rec["record_id"], int(rec["version"])): rec for rec in dept_records
            }
            checked_records = len(dept_records)
        else:
            checked_records = 0

        for entry in entries:
            key = (entry["record_id"], int(entry["version"]))
            seq = int(entry["seq"])

            # Verify the public log leaf's own self-consistency.
            expected_self_leaf = compute_leaf_hash(entry)
            if expected_self_leaf != entry["leaf_hash"]:
                alerts.append(
                    Alert(
                        alert_type=ALERT_EDIT,
                        record_id=entry["record_id"],
                        version=int(entry["version"]),
                        seq=seq,
                        department=entry.get("department"),
                        expected_hash=entry["leaf_hash"],
                        actual_hash=expected_self_leaf,
                        expected_leaf_hash=entry["leaf_hash"],
                        actual_leaf_hash=expected_self_leaf,
                        detail=f"Public log leaf {seq} has corrupted leaf_hash",
                    )
                )

            # Verify linked correction chain (v2+ must point to previous version's leaf_hash).
            if int(entry["version"]) > 1:
                prev_key = (entry["record_id"], int(entry["version"]) - 1)
                prev_entry = log_by_key.get(prev_key)
                if prev_entry is None or entry.get("prev_record_hash") != prev_entry["leaf_hash"]:
                    alerts.append(
                        Alert(
                            alert_type=ALERT_LINK_BROKEN,
                            record_id=entry["record_id"],
                            version=int(entry["version"]),
                            seq=seq,
                            department=entry.get("department"),
                            expected_hash=prev_entry["leaf_hash"] if prev_entry else None,
                            actual_hash=entry.get("prev_record_hash"),
                            detail=(
                                f"Broken correction link on {entry['record_id']} v{entry['version']}"
                            ),
                        )
                    )

            # Fetch corresponding Department DB record.
            if dept_by_key is not None:
                dept_rec = dept_by_key.get(key)
            else:
                dept_rec = self._fetch_dept_record_http(
                    entry["record_id"], int(entry["version"])
                )
                if dept_rec is not None:
                    checked_records += 1

            if dept_rec is None:
                alerts.append(
                    Alert(
                        alert_type=ALERT_DELETE,
                        record_id=entry["record_id"],
                        version=int(entry["version"]),
                        seq=seq,
                        department=entry.get("department"),
                        expected_hash=entry["record_hash"],
                        actual_hash=None,
                        expected_leaf_hash=entry["leaf_hash"],
                        actual_leaf_hash=None,
                        detail=(
                            f"Record {entry['record_id']} v{entry['version']} (seq={seq}) "
                            f"is in Public Log but missing from Department DB"
                        ),
                    )
                )
                continue

            recomputed_record_hash = compute_record_hash(
                dept_rec["salt"], dept_rec["payload"]
            )
            candidate_leaf = {
                "seq": seq,
                "record_id": dept_rec["record_id"],
                "department": dept_rec["department"],
                "version": int(dept_rec["version"]),
                "status": dept_rec["status"],
                "prev_record_hash": dept_rec["prev_record_hash"],
                "issued_at": dept_rec["issued_at"],
                "record_hash": recomputed_record_hash,
            }
            recomputed_leaf_hash = compute_leaf_hash(candidate_leaf)

            if dept_rec["issued_at"] != entry["issued_at"]:
                alerts.append(
                    Alert(
                        alert_type=ALERT_BACKDATE,
                        record_id=entry["record_id"],
                        version=int(entry["version"]),
                        seq=seq,
                        department=entry.get("department"),
                        expected_hash=entry["leaf_hash"],
                        actual_hash=recomputed_leaf_hash,
                        expected_leaf_hash=entry["leaf_hash"],
                        actual_leaf_hash=recomputed_leaf_hash,
                        detail=(
                            f"Timestamp anomaly (backdate/edit) on {entry['record_id']} v{entry['version']}: "
                            f"log issued_at={entry['issued_at']}, db issued_at={dept_rec['issued_at']}"
                        ),
                    )
                )

            if recomputed_record_hash != entry["record_hash"]:
                alerts.append(
                    Alert(
                        alert_type=ALERT_EDIT,
                        record_id=entry["record_id"],
                        version=int(entry["version"]),
                        seq=seq,
                        department=entry.get("department"),
                        expected_hash=entry["record_hash"],
                        actual_hash=recomputed_record_hash,
                        expected_leaf_hash=entry["leaf_hash"],
                        actual_leaf_hash=recomputed_leaf_hash,
                        detail=(
                            f"Record payload/salt mismatch on {entry['record_id']} v{entry['version']} "
                            f"(seq={seq}): expected={entry['record_hash']}, actual={recomputed_record_hash}"
                        ),
                    )
                )
            elif (
                recomputed_leaf_hash != entry["leaf_hash"]
                and dept_rec["issued_at"] == entry["issued_at"]
            ):
                alerts.append(
                    Alert(
                        alert_type=ALERT_EDIT,
                        record_id=entry["record_id"],
                        version=int(entry["version"]),
                        seq=seq,
                        department=entry.get("department"),
                        expected_hash=entry["leaf_hash"],
                        actual_hash=recomputed_leaf_hash,
                        expected_leaf_hash=entry["leaf_hash"],
                        actual_leaf_hash=recomputed_leaf_hash,
                        detail=(
                            f"Record metadata mismatch on {entry['record_id']} v{entry['version']} "
                            f"(seq={seq}): expected={entry['leaf_hash']}, actual={recomputed_leaf_hash}"
                        ),
                    )
                )

        # Check for records present in Department DB but missing from Public Log.
        if dept_by_key is not None:
            for key, dept_rec in dept_by_key.items():
                if key not in log_by_key:
                    recomputed_record_hash = compute_record_hash(
                        dept_rec["salt"], dept_rec["payload"]
                    )
                    alerts.append(
                        Alert(
                            alert_type=ALERT_DELETE,
                            record_id=dept_rec["record_id"],
                            version=int(dept_rec["version"]),
                            seq=None,
                            department=dept_rec.get("department"),
                            expected_hash=None,
                            actual_hash=recomputed_record_hash,
                            detail=(
                                f"Record {dept_rec['record_id']} v{dept_rec['version']} "
                                f"exists in Department DB but is missing from Public Log"
                            ),
                        )
                    )

        return WatchdogReport(
            alerts=alerts,
            checked_entries=len(entries),
            checked_records=checked_records,
            checkpoint=checkpoint,
            consistency_verified=consistency_ok,
        )

    def audit(self) -> WatchdogReport:
        """Alias for run_check()."""
        return self.run_check()
