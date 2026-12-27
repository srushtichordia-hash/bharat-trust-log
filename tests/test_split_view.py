"""Tests for split-view (equivocation) attack simulation and detection."""

from __future__ import annotations

from core.merkle import MerkleTree
from core.models import compute_leaf_hash, compute_record_hash
from core.signing import generate_keypair, sign_checkpoint
from monitor.split_view import (
    CHECKPOINT_INVALID,
    SPLIT_VIEW_DETECTED,
    compare_witness_checkpoints,
    detect_split_view,
    simulate_split_view_attack,
)


def _make_tree(n: int, tag: str = "honest") -> MerkleTree:
    leaves = []
    for i in range(n):
        rh = compute_record_hash(f"salt-{i}", {"idx": i, "tag": tag})
        lh = compute_leaf_hash(
            {
                "seq": i,
                "record_id": f"LAND-TEST-{i:04d}",
                "department": "land_records",
                "version": 1,
                "status": "active",
                "prev_record_hash": None,
                "issued_at": "2027-01-15T10:00:00Z",
                "record_hash": rh,
            }
        )
        leaves.append(lh)
    return MerkleTree(leaves)


def test_consistent_checkpoints_pass_with_zero_alerts() -> None:
    sk, _ = generate_keypair()
    tree_10 = _make_tree(10)
    tree_12 = _make_tree(12)

    cp_a = sign_checkpoint(sk, "bharat-trust-log-v1", 10, tree_10.root, "2027-01-15T10:00:00Z")
    cp_b = sign_checkpoint(sk, "bharat-trust-log-v1", 10, tree_10.root, "2027-01-15T10:05:00Z")
    cp_c = sign_checkpoint(sk, "bharat-trust-log-v1", 12, tree_12.root, "2027-01-15T10:10:00Z")

    same_size = detect_split_view(cp_a, cp_b)
    assert same_size.ok
    assert not same_size.split_view_detected
    assert same_size.alert_type is None
    assert same_size.signatures_valid

    diff_size = detect_split_view(cp_a, cp_c)
    assert diff_size.ok
    assert not diff_size.split_view_detected

    gossip = compare_witness_checkpoints([cp_a, cp_b, cp_c])
    assert gossip["ok"] is True
    assert gossip["alerts"] == []


def test_equivocating_checkpoints_detected_immediately() -> None:
    sim = simulate_split_view_attack(tree_size=15)
    cp_a = sim["checkpoint_a"]
    cp_b = sim["checkpoint_b"]
    det = sim["detection"]

    assert det["ok"] is False
    assert det["split_view_detected"] is True
    assert det["alert_type"] == SPLIT_VIEW_DETECTED
    assert det["signatures_valid"] is True
    assert det["tree_size"] == 15
    assert det["root_a"] == cp_a["root_hash"]
    assert det["root_b"] == cp_b["root_hash"]
    assert det["root_a"] != det["root_b"]

    gossip = compare_witness_checkpoints([cp_a, cp_b])
    assert gossip["ok"] is False
    assert len(gossip["alerts"]) == 1
    assert gossip["alerts"][0]["alert_type"] == SPLIT_VIEW_DETECTED


def test_invalid_signature_rejected() -> None:
    sk, _ = generate_keypair()
    tree = _make_tree(5)
    cp_a = sign_checkpoint(sk, "bharat-trust-log-v1", 5, tree.root, "2027-01-15T10:00:00Z")
    cp_b = dict(cp_a)
    cp_b["root_hash"] = "0" * 64  # tamper without re-signing

    res = detect_split_view(cp_a, cp_b)
    assert res.ok is False
    assert res.signatures_valid is False
    assert res.alert_type == CHECKPOINT_INVALID
