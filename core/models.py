"""Canonical serialization and SHA-256 hashing helpers (RFC 6962 style)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

LEAF_PREFIX = b"\x00"
NODE_PREFIX = b"\x01"
EMPTY_ROOT = hashlib.sha256(b"").hexdigest()


def canonical_bytes(obj: Any) -> bytes:
    """Serialize obj to UTF-8 JSON with sorted keys and no extra whitespace."""
    return json.dumps(
        obj,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def hash_leaf_bytes(data: bytes) -> str:
    """Return SHA-256 hex digest of a leaf with RFC 6962 0x00 domain prefix."""
    return hashlib.sha256(LEAF_PREFIX + data).hexdigest()


def hash_node(left_hex: str, right_hex: str) -> str:
    """Return SHA-256 hex digest of an internal node with 0x01 domain prefix."""
    left_bytes = bytes.fromhex(left_hex)
    right_bytes = bytes.fromhex(right_hex)
    return hashlib.sha256(NODE_PREFIX + left_bytes + right_bytes).hexdigest()


def compute_record_hash(salt: str, payload: dict[str, Any]) -> str:
    """Compute SHA-256 hex digest of canonical(salt + payload)."""
    return hashlib.sha256(
        canonical_bytes({"salt": salt, "payload": payload})
    ).hexdigest()


def compute_leaf_hash(leaf_dict: dict[str, Any]) -> str:
    """Compute RFC 6962 leaf hash (0x00 prefix) excluding any existing 'leaf_hash' key."""
    body = {k: v for k, v in leaf_dict.items() if k != "leaf_hash"}
    return hash_leaf_bytes(canonical_bytes(body))
