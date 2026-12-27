"""Shared cryptographic primitives for Bharat Trust Log."""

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
    LEAF_PREFIX,
    NODE_PREFIX,
    canonical_bytes,
    compute_leaf_hash,
    compute_record_hash,
    hash_leaf_bytes,
    hash_node,
)
from core.signing import generate_keypair, sign_checkpoint, verify_checkpoint

__all__ = [
    "EMPTY_ROOT",
    "LEAF_PREFIX",
    "NODE_PREFIX",
    "MerkleTree",
    "canonical_bytes",
    "compute_leaf_hash",
    "compute_record_hash",
    "compute_root",
    "consistency_proof",
    "generate_keypair",
    "hash_leaf_bytes",
    "hash_node",
    "inclusion_proof",
    "sign_checkpoint",
    "verify_checkpoint",
    "verify_consistency",
    "verify_inclusion",
]
