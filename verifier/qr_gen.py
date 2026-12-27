"""Compact receipt encoding and QR code PNG generation for Bharat Trust Log."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import qrcode

from core.models import compute_leaf_hash


def encode_compact_receipt(receipt: dict[str, Any]) -> str:
    """Serialize a standard receipt dict into a compact JSON string for QR embedding."""
    leaf = receipt["leaf"]
    compact_leaf = {k: v for k, v in leaf.items() if k != "leaf_hash"}

    compact_proof = [
        ["R" if step["side"] == "right" else "L", step["hash"]]
        for step in receipt["inclusion_proof"]
    ]

    cp = receipt["checkpoint"]
    compact_cp = {
        "id": cp["log_id"],
        "ts": cp["tree_size"],
        "rh": cp["root_hash"],
        "tm": cp["timestamp"],
        "sig": cp["signature"],
        "pk": cp["public_key"],
    }

    compact = {
        "v": 1,
        "l": compact_leaf,
        "i": receipt["leaf_index"],
        "t": receipt["tree_size"],
        "p": compact_proof,
        "c": compact_cp,
    }
    return json.dumps(compact, separators=(",", ":"), ensure_ascii=False)


def decode_compact_receipt(payload: str | dict[str, Any]) -> dict[str, Any]:
    """Decode a compact QR JSON payload (or dict) back into a standard receipt dict.

    If `payload` is already in the standard receipt format, it is returned as-is.
    """
    data = json.loads(payload) if isinstance(payload, str) else payload
    if not isinstance(data, dict):
        raise ValueError("Receipt payload must be a JSON object")

    if "leaf" in data and "checkpoint" in data:
        return data

    if data.get("v") != 1:
        raise ValueError(f"Unsupported compact receipt version: {data.get('v')}")

    leaf = dict(data["l"])
    if "leaf_hash" not in leaf:
        leaf["leaf_hash"] = compute_leaf_hash(leaf)

    inclusion_proof = [
        {
            "side": "right" if step[0] == "R" else "left",
            "hash": step[1],
        }
        for step in data["p"]
    ]

    cp = data["c"]
    checkpoint = {
        "log_id": cp["id"],
        "tree_size": cp["ts"],
        "root_hash": cp["rh"],
        "timestamp": cp["tm"],
        "signature": cp["sig"],
        "public_key": cp["pk"],
    }

    return {
        "leaf": leaf,
        "leaf_index": data["i"],
        "tree_size": data["t"],
        "inclusion_proof": inclusion_proof,
        "checkpoint": checkpoint,
    }


def generate_receipt_qr(receipt: dict[str, Any], out_path: str | Path) -> Path:
    """Generate a QR code PNG containing the compact JSON receipt payload."""
    compact_json = encode_compact_receipt(receipt)

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=8,
        border=4,
    )
    qr.add_data(compact_json)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    dest = Path(out_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(dest))
    return dest
