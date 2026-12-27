"""Split-view (equivocation) attack simulation and detection for Bharat Trust Log.

A split-view attack occurs when a dishonest log server presents two different,
validly signed checkpoints for the same (log_id, tree_size) to different
citizens or witnesses. Gossiping checkpoints between witnesses catches this
immediately because both signatures are valid yet their root hashes conflict.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Sequence

from core.merkle import MerkleTree
from core.models import compute_leaf_hash, compute_record_hash
from core.signing import generate_keypair, sign_checkpoint, verify_checkpoint

SPLIT_VIEW_DETECTED = "SPLIT_VIEW_DETECTED"
CHECKPOINT_INVALID = "CHECKPOINT_INVALID"


@dataclass
class SplitViewFinding:
    """Result of comparing two checkpoints for split-view equivocation."""

    ok: bool
    split_view_detected: bool
    alert_type: str | None
    log_id: str | None
    tree_size: int | None
    root_a: str | None
    root_b: str | None
    signatures_valid: bool
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def detect_split_view(
    checkpoint_a: dict[str, Any],
    checkpoint_b: dict[str, Any],
) -> SplitViewFinding:
    """Compare two checkpoints and detect split-view equivocation.

    Verifies Ed25519 signatures on both checkpoints. If both are validly signed
    for the same ``log_id`` and ``tree_size`` but have different ``root_hash``
    values, returns ``SPLIT_VIEW_DETECTED`` with both conflicting root hashes.
    """
    sig_a_ok = verify_checkpoint(checkpoint_a)
    sig_b_ok = verify_checkpoint(checkpoint_b)
    if not sig_a_ok or not sig_b_ok:
        bad = []
        if not sig_a_ok:
            bad.append("checkpoint_a")
        if not sig_b_ok:
            bad.append("checkpoint_b")
        return SplitViewFinding(
            ok=False,
            split_view_detected=False,
            alert_type=CHECKPOINT_INVALID,
            log_id=checkpoint_a.get("log_id"),
            tree_size=checkpoint_a.get("tree_size"),
            root_a=checkpoint_a.get("root_hash"),
            root_b=checkpoint_b.get("root_hash"),
            signatures_valid=False,
            detail=f"Invalid Ed25519 signature on {', '.join(bad)}",
        )

    log_a = checkpoint_a["log_id"]
    log_b = checkpoint_b["log_id"]
    size_a = int(checkpoint_a["tree_size"])
    size_b = int(checkpoint_b["tree_size"])
    root_a = checkpoint_a["root_hash"]
    root_b = checkpoint_b["root_hash"]

    if log_a == log_b and size_a == size_b and root_a != root_b:
        return SplitViewFinding(
            ok=False,
            split_view_detected=True,
            alert_type=SPLIT_VIEW_DETECTED,
            log_id=log_a,
            tree_size=size_a,
            root_a=root_a,
            root_b=root_b,
            signatures_valid=True,
            detail=(
                f"Equivocation detected for {log_a} at tree_size={size_a}: "
                f"root_a={root_a[:12]}... != root_b={root_b[:12]}..."
            ),
        )

    return SplitViewFinding(
        ok=True,
        split_view_detected=False,
        alert_type=None,
        log_id=log_a,
        tree_size=size_a,
        root_a=root_a,
        root_b=root_b,
        signatures_valid=True,
        detail="No split-view equivocation detected between checkpoints.",
    )


def compare_witness_checkpoints(
    checkpoints: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    """Compare checkpoints gathered from multiple witnesses/citizens.

    Verifies every checkpoint signature and checks all pairs sharing the same
    ``(log_id, tree_size)`` for conflicting root hashes.
    """
    alerts: list[dict[str, Any]] = []
    valid_checkpoints: list[dict[str, Any]] = []

    for idx, cp in enumerate(checkpoints):
        if not verify_checkpoint(cp):
            alerts.append(
                {
                    "alert_type": CHECKPOINT_INVALID,
                    "witness_index": idx,
                    "tree_size": cp.get("tree_size"),
                    "root_hash": cp.get("root_hash"),
                    "detail": f"Witness {idx} checkpoint failed Ed25519 signature verification",
                }
            )
        else:
            valid_checkpoints.append(cp)

    by_size: dict[tuple[str, int], list[dict[str, Any]]] = {}
    for cp in valid_checkpoints:
        key = (cp["log_id"], int(cp["tree_size"]))
        by_size.setdefault(key, []).append(cp)

    seen_conflicts: set[tuple[str, int, str, str]] = set()
    for (log_id, tree_size), group in by_size.items():
        anchor = group[0]
        for other in group[1:]:
            finding = detect_split_view(anchor, other)
            if finding.split_view_detected:
                pair = tuple(sorted([finding.root_a or "", finding.root_b or ""]))
                dedup_key = (log_id, tree_size, pair[0], pair[1])
                if dedup_key not in seen_conflicts:
                    seen_conflicts.add(dedup_key)
                    alerts.append(finding.to_dict())

    return {
        "ok": len(alerts) == 0,
        "checkpoints_checked": len(checkpoints),
        "alerts": alerts,
    }


def _build_synthetic_leaf(seq: int, owner: str) -> str:
    salt = f"split-view-salt-{seq:04d}"
    payload = {"plot": f"Plot {seq}", "owner": owner, "area_sqm": 200 + seq}
    leaf = {
        "seq": seq,
        "record_id": f"LAND-SIM-{seq:04d}",
        "department": "land_records",
        "version": 1,
        "status": "active",
        "prev_record_hash": None,
        "issued_at": "2027-01-15T10:00:00Z",
        "record_hash": compute_record_hash(salt, payload),
    }
    return compute_leaf_hash(leaf)


def simulate_split_view_attack(
    tree_size: int = 10,
    log_id: str = "bharat-trust-log-v1",
) -> dict[str, Any]:
    """Simulate a split-view attack and return both checkpoints and detection result."""
    if tree_size < 1:
        raise ValueError("tree_size must be >= 1")

    sk, _ = generate_keypair()

    leaves_a = [_build_synthetic_leaf(i, f"Citizen-{i}") for i in range(tree_size)]
    leaves_b = list(leaves_a)
    leaves_b[0] = _build_synthetic_leaf(0, "Forked-Owner-B")

    tree_a = MerkleTree(leaves_a)
    tree_b = MerkleTree(leaves_b)

    cp_a = sign_checkpoint(sk, log_id, tree_size, tree_a.root, "2027-01-15T10:30:00Z")
    cp_b = sign_checkpoint(sk, log_id, tree_size, tree_b.root, "2027-01-15T10:30:01Z")

    finding = detect_split_view(cp_a, cp_b)
    return {
        "checkpoint_a": cp_a,
        "checkpoint_b": cp_b,
        "detection": finding.to_dict(),
    }
