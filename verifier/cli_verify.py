"""Standalone offline receipt verifier and CLI for Bharat Trust Log."""

from __future__ import annotations

import argparse
import base64
import json
import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = str(Path(__file__).resolve().parent.parent)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from nacl.signing import VerifyKey

from core.merkle import verify_inclusion
from core.models import compute_leaf_hash
from core.signing import verify_checkpoint
from verifier.qr_gen import decode_compact_receipt


def _normalize_public_key(key: str | bytes | VerifyKey | None) -> str | None:
    if key is None:
        return None
    if isinstance(key, VerifyKey):
        return base64.b64encode(bytes(key)).decode("ascii")
    if isinstance(key, bytes):
        return base64.b64encode(key).decode("ascii")
    return key


def verify_receipt_offline(
    receipt_dict: dict[str, Any],
    trusted_public_key: str | bytes | VerifyKey | None = None,
) -> dict[str, Any]:
    """Verify a receipt completely offline using Ed25519 + RFC 6962 Merkle proofs.

    Accepts either a standard receipt dict or a compact QR receipt dict.
    Returns ``{"verdict": "INTACT" | "CHANGED", "reasons": [...], ...}``.
    """
    reasons: list[str] = []

    try:
        receipt = decode_compact_receipt(receipt_dict)
    except (KeyError, TypeError, ValueError) as exc:
        return {
            "verdict": "CHANGED",
            "reasons": [f"Malformed receipt payload: {exc}"],
            "record_id": None,
            "leaf_index": None,
            "tree_size": None,
            "leaf_hash": None,
            "root_hash": None,
            "checks": {
                "signature_valid": False,
                "trusted_key_valid": False,
                "leaf_hash_valid": False,
                "inclusion_valid": False,
            },
        }

    leaf = receipt.get("leaf")
    leaf_index = receipt.get("leaf_index")
    tree_size = receipt.get("tree_size")
    inclusion_proof = receipt.get("inclusion_proof")
    checkpoint = receipt.get("checkpoint")

    if not isinstance(leaf, dict):
        reasons.append("Missing or invalid 'leaf' object")
    if not isinstance(leaf_index, int) or isinstance(leaf_index, bool):
        reasons.append("Missing or invalid 'leaf_index'")
    if not isinstance(tree_size, int) or isinstance(tree_size, bool) or tree_size <= 0:
        reasons.append("Missing or invalid 'tree_size'")
    if not isinstance(inclusion_proof, list):
        reasons.append("Missing or invalid 'inclusion_proof'")
    if not isinstance(checkpoint, dict):
        reasons.append("Missing or invalid 'checkpoint' object")

    expected_pk = _normalize_public_key(trusted_public_key)
    trusted_key_valid = True
    if expected_pk is not None:
        actual_pk = checkpoint.get("public_key") if isinstance(checkpoint, dict) else None
        if actual_pk != expected_pk:
            trusted_key_valid = False
            reasons.append("Checkpoint public_key does not match trusted_public_key")

    signature_valid = isinstance(checkpoint, dict) and verify_checkpoint(checkpoint)
    if not signature_valid:
        reasons.append("Invalid Ed25519 checkpoint signature")

    if (
        isinstance(checkpoint, dict)
        and isinstance(tree_size, int)
        and checkpoint.get("tree_size") != tree_size
    ):
        reasons.append("Receipt tree_size does not match checkpoint tree_size")

    if (
        isinstance(leaf, dict)
        and isinstance(leaf_index, int)
        and "seq" in leaf
        and leaf["seq"] != leaf_index
    ):
        reasons.append("Receipt leaf_index does not match leaf.seq")

    computed_leaf_hash: str | None = None
    leaf_hash_valid = False
    if isinstance(leaf, dict):
        try:
            computed_leaf_hash = compute_leaf_hash(leaf)
            if "leaf_hash" in leaf and leaf["leaf_hash"] != computed_leaf_hash:
                reasons.append("Leaf hash mismatch: leaf payload was tampered with")
            else:
                leaf_hash_valid = True
        except (TypeError, ValueError) as exc:
            reasons.append(f"Failed to compute leaf hash: {exc}")

    inclusion_valid = False
    root_hash = checkpoint.get("root_hash") if isinstance(checkpoint, dict) else None
    if (
        computed_leaf_hash is not None
        and isinstance(leaf_index, int)
        and not isinstance(leaf_index, bool)
        and isinstance(tree_size, int)
        and not isinstance(tree_size, bool)
        and isinstance(inclusion_proof, list)
        and isinstance(root_hash, str)
    ):
        inclusion_valid = verify_inclusion(
            computed_leaf_hash,
            leaf_index,
            tree_size,
            inclusion_proof,
            root_hash,
        )
        if not inclusion_valid:
            reasons.append("Merkle inclusion proof verification failed against checkpoint root_hash")
    elif not reasons:
        reasons.append("Missing fields required for Merkle inclusion verification")

    return {
        "verdict": "INTACT" if not reasons else "CHANGED",
        "reasons": reasons,
        "record_id": leaf.get("record_id") if isinstance(leaf, dict) else None,
        "leaf_index": leaf_index if isinstance(leaf_index, int) else None,
        "tree_size": tree_size if isinstance(tree_size, int) else None,
        "leaf_hash": computed_leaf_hash,
        "root_hash": root_hash if isinstance(root_hash, str) else None,
        "checks": {
            "signature_valid": signature_valid,
            "trusted_key_valid": trusted_key_valid,
            "leaf_hash_valid": leaf_hash_valid,
            "inclusion_valid": inclusion_valid,
        },
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for offline receipt verification."""
    parser = argparse.ArgumentParser(
        description="Offline cryptographic receipt verifier for Bharat Trust Log."
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--receipt",
        type=Path,
        help="Path to a receipt JSON file.",
    )
    source.add_argument(
        "--qr-payload",
        type=str,
        help="Compact or standard receipt JSON string (e.g. decoded from QR).",
    )
    parser.add_argument(
        "--trusted-key",
        type=str,
        default=None,
        help="Optional base64-encoded trusted Ed25519 public key.",
    )

    args = parser.parse_args(argv)

    try:
        if args.receipt is not None:
            raw = args.receipt.read_text(encoding="utf-8")
            receipt_data = json.loads(raw)
        else:
            receipt_data = json.loads(args.qr_payload)
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"verdict": "CHANGED", "reasons": [f"Failed to load receipt: {exc}"]}, indent=2))
        return 1

    result = verify_receipt_offline(receipt_data, trusted_public_key=args.trusted_key)
    print(json.dumps(result, indent=2))
    return 0 if result["verdict"] == "INTACT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
