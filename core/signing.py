"""Ed25519 checkpoint signing and verification using PyNaCl."""

from __future__ import annotations

import base64
from typing import Any

from nacl.exceptions import BadSignatureError
from nacl.signing import SigningKey, VerifyKey

from core.models import canonical_bytes


DEFAULT_KEY_ID = "btl-key-2027-v1"


def generate_keypair() -> tuple[SigningKey, VerifyKey]:
    """Generate a fresh Ed25519 (SigningKey, VerifyKey) pair."""
    signing_key = SigningKey.generate()
    return signing_key, signing_key.verify_key


def _checkpoint_payload(
    log_id: str,
    tree_size: int,
    root_hash: str,
    timestamp: str,
) -> bytes:
    return canonical_bytes(
        {
            "log_id": log_id,
            "tree_size": tree_size,
            "root_hash": root_hash,
            "timestamp": timestamp,
        }
    )


def sign_checkpoint(
    signing_key: SigningKey,
    log_id: str,
    tree_size: int,
    root_hash: str,
    timestamp: str,
    key_id: str | None = None,
) -> dict[str, Any]:
    """Sign a checkpoint over canonical JSON of {log_id, tree_size, root_hash, timestamp}."""
    msg = _checkpoint_payload(log_id, tree_size, root_hash, timestamp)
    signed = signing_key.sign(msg)
    checkpoint: dict[str, Any] = {
        "log_id": log_id,
        "tree_size": tree_size,
        "root_hash": root_hash,
        "timestamp": timestamp,
        "signature": base64.b64encode(signed.signature).decode("ascii"),
        "public_key": base64.b64encode(bytes(signing_key.verify_key)).decode("ascii"),
    }
    if key_id is not None:
        checkpoint["key_id"] = key_id
    return checkpoint


def verify_checkpoint(checkpoint_dict: dict[str, Any]) -> bool:
    """Verify an Ed25519-signed checkpoint dictionary."""
    try:
        msg = _checkpoint_payload(
            checkpoint_dict["log_id"],
            checkpoint_dict["tree_size"],
            checkpoint_dict["root_hash"],
            checkpoint_dict["timestamp"],
        )
        pub_bytes = base64.b64decode(checkpoint_dict["public_key"], validate=True)
        sig_bytes = base64.b64decode(checkpoint_dict["signature"], validate=True)
        verify_key = VerifyKey(pub_bytes)
        verify_key.verify(msg, sig_bytes)
        return True
    except (BadSignatureError, KeyError, TypeError, ValueError):
        return False
