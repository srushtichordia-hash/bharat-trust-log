"""Unit tests for core cryptographic primitives (models, merkle, signing)."""

from __future__ import annotations

import hashlib

import pytest

from core.merkle import (
    MerkleTree,
    compute_root,
    consistency_proof,
    inclusion_proof,
    verify_consistency,
    verify_inclusion,
)
from core.models import (
    EMPTY_ROOT,
    canonical_bytes,
    compute_leaf_hash,
    compute_record_hash,
)
from core.signing import generate_keypair, sign_checkpoint, verify_checkpoint


def _make_leaves(count: int) -> list[str]:
    leaves = []
    for i in range(count):
        rec_hash = compute_record_hash(
            salt=f"salt-{i}",
            payload={"plot": f"Plot {i}", "owner": f"Citizen {i}", "area_sqm": 100 + i},
        )
        leaf = {
            "seq": i,
            "record_id": f"LAND-PUNE-{i:04d}",
            "department": "land_records",
            "version": 1,
            "status": "active",
            "prev_record_hash": None,
            "issued_at": "2027-01-15T10:30:00Z",
            "record_hash": rec_hash,
        }
        leaves.append(compute_leaf_hash(leaf))
    return leaves


def test_canonical_bytes_sorting_and_unicode() -> None:
    obj1 = {"b": 2, "a": "पुणे", "c": [1, 2]}
    obj2 = {"c": [1, 2], "a": "पुणे", "b": 2}
    raw1 = canonical_bytes(obj1)
    raw2 = canonical_bytes(obj2)
    assert raw1 == raw2
    assert raw1 == '{"a":"पुणे","b":2,"c":[1,2]}'.encode("utf-8")


def test_compute_record_and_leaf_hash_rfc6962_prefix() -> None:
    payload = {"plot": "Plot 42", "owner": "Ramesh Patil", "area_sqm": 240}
    rh = compute_record_hash("abc123", payload)
    assert len(rh) == 64
    assert rh == compute_record_hash("abc123", dict(reversed(list(payload.items()))))
    assert rh != compute_record_hash("abc124", payload)

    leaf = {
        "seq": 0,
        "record_id": "LAND-PUNE-0042",
        "department": "land_records",
        "version": 1,
        "status": "active",
        "prev_record_hash": None,
        "issued_at": "2027-01-15T10:30:00Z",
        "record_hash": rh,
    }
    lh = compute_leaf_hash(leaf)
    expected = hashlib.sha256(b"\x00" + canonical_bytes(leaf)).hexdigest()
    assert lh == expected

    # Including leaf_hash in the dict must not change the computed leaf_hash
    leaf_with_hash = {**leaf, "leaf_hash": lh}
    assert compute_leaf_hash(leaf_with_hash) == lh


def test_empty_tree_root() -> None:
    assert EMPTY_ROOT == hashlib.sha256(b"").hexdigest()
    tree = MerkleTree()
    assert tree.size == 0
    assert tree.root == EMPTY_ROOT
    assert compute_root([]) == EMPTY_ROOT


@pytest.mark.parametrize("tree_size", [1, 2, 3, 5, 7, 100])
def test_inclusion_proofs_various_sizes(tree_size: int) -> None:
    leaves = _make_leaves(tree_size)
    tree = MerkleTree(leaves)
    root = tree.root
    assert len(root) == 64

    for idx in range(tree_size):
        proof = tree.inclusion_proof(idx)
        assert verify_inclusion(leaves[idx], idx, tree_size, proof, root)
        # Functional API matches class API
        assert proof == inclusion_proof(leaves, idx, tree_size)


def test_tampered_inclusion_proof_and_leaf_failures() -> None:
    leaves = _make_leaves(7)
    tree = MerkleTree(leaves)
    root = tree.root
    proof = tree.inclusion_proof(3)

    assert verify_inclusion(leaves[3], 3, 7, proof, root)

    # Tampered leaf hash
    bad_leaf = "0" * 64 if leaves[3] != "0" * 64 else "1" * 64
    assert not verify_inclusion(bad_leaf, 3, 7, proof, root)

    # Tampered root hash
    bad_root = "f" * 64 if root != "f" * 64 else "e" * 64
    assert not verify_inclusion(leaves[3], 3, 7, proof, bad_root)

    # Wrong index or tree_size
    assert not verify_inclusion(leaves[3], 2, 7, proof, root)
    assert not verify_inclusion(leaves[3], 3, 4, proof, root)
    assert not verify_inclusion(leaves[3], 3, 6, proof, tree.root_at(6))
    assert not verify_inclusion(leaves[3], -1, 7, proof, root)
    assert not verify_inclusion(leaves[3], 3, 0, proof, root)

    # Tampered proof node hash
    tampered_hash_proof = [dict(step) for step in proof]
    tampered_hash_proof[0]["hash"] = "a" * 64
    assert not verify_inclusion(leaves[3], 3, 7, tampered_hash_proof, root)

    # Swapped proof side
    tampered_side_proof = [dict(step) for step in proof]
    tampered_side_proof[0]["side"] = (
        "left" if tampered_side_proof[0]["side"] == "right" else "right"
    )
    assert not verify_inclusion(leaves[3], 3, 7, tampered_side_proof, root)

    # Truncated or extended proof
    assert not verify_inclusion(leaves[3], 3, 7, proof[:-1], root)
    assert not verify_inclusion(
        leaves[3], 3, 7, proof + [{"side": "right", "hash": "0" * 64}], root
    )


def test_consistency_proofs_all_pairs_up_to_10_and_100() -> None:
    leaves = _make_leaves(100)
    tree = MerkleTree(leaves)

    # Exhaustive check for small trees (0..10)
    for m in range(0, 11):
        from_root = tree.root_at(m)
        for n in range(m, 11):
            to_root = tree.root_at(n)
            proof = tree.consistency_proof(m, n)
            assert verify_consistency(m, n, from_root, to_root, proof)
            assert proof == consistency_proof(leaves, m, n)

    # Specific pairs up to 100
    for m, n in [(1, 100), (2, 100), (3, 100), (5, 100), (7, 100), (30, 100), (64, 100)]:
        from_root = tree.root_at(m)
        to_root = tree.root_at(n)
        proof = tree.consistency_proof(m, n)
        assert verify_consistency(m, n, from_root, to_root, proof)


def test_tampered_consistency_proof_failures() -> None:
    leaves = _make_leaves(7)
    tree = MerkleTree(leaves)
    from_root = tree.root_at(3)
    to_root = tree.root_at(7)
    proof = tree.consistency_proof(3, 7)

    assert verify_consistency(3, 7, from_root, to_root, proof)

    # Tampered proof element
    bad_proof = list(proof)
    bad_proof[0] = "0" * 64
    assert not verify_consistency(3, 7, from_root, to_root, bad_proof)

    # Tampered roots
    assert not verify_consistency(3, 7, "0" * 64, to_root, proof)
    assert not verify_consistency(3, 7, from_root, "0" * 64, proof)

    # Wrong sizes
    assert not verify_consistency(4, 7, from_root, to_root, proof)
    assert not verify_consistency(7, 3, to_root, from_root, proof)
    assert not verify_consistency(3, 7, from_root, to_root, [])

    # Truncated / extended
    assert not verify_consistency(3, 7, from_root, to_root, proof[:-1])
    assert not verify_consistency(3, 7, from_root, to_root, proof + ["0" * 64])


def test_checkpoint_signing_and_tamper_detection() -> None:
    sk, vk = generate_keypair()
    leaves = _make_leaves(5)
    root = MerkleTree(leaves).root

    ckpt = sign_checkpoint(
        signing_key=sk,
        log_id="bharat-trust-log-v1",
        tree_size=5,
        root_hash=root,
        timestamp="2027-01-15T10:35:00Z",
    )
    assert verify_checkpoint(ckpt)

    # Tamper each field
    for field, bad_val in [
        ("tree_size", 6),
        ("root_hash", "0" * 64),
        ("timestamp", "2027-01-15T10:36:00Z"),
        ("log_id", "evil-log"),
        ("signature", "A" * 88),
        ("public_key", "B" * 44),
    ]:
        tampered = dict(ckpt)
        tampered[field] = bad_val
        assert not verify_checkpoint(tampered)

    # Missing field
    incomplete = dict(ckpt)
    del incomplete["signature"]
    assert not verify_checkpoint(incomplete)
