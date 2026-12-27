"""Unit tests for offline receipt verifier and QR receipt generator."""

from __future__ import annotations

import base64
import copy
import json
from pathlib import Path
from typing import Any

from PIL import Image

from core.merkle import MerkleTree
from core.models import compute_leaf_hash, compute_record_hash
from core.signing import generate_keypair, sign_checkpoint
from verifier.cli_verify import main, verify_receipt_offline
from verifier.qr_gen import (
    decode_compact_receipt,
    encode_compact_receipt,
    generate_receipt_qr,
)


def _build_sample_receipt(index: int = 3, count: int = 10) -> tuple[dict[str, Any], str]:
    """Build a valid receipt and return (receipt_dict, public_key_b64)."""
    sk, vk = generate_keypair()
    leaves: list[dict[str, Any]] = []
    tree = MerkleTree()

    for i in range(count):
        rec_hash = compute_record_hash(
            salt=f"salt-{i}",
            payload={"plot": f"Plot {i}", "owner": f"Citizen {i}", "area_sqm": 120 + i},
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
        leaf["leaf_hash"] = compute_leaf_hash(leaf)
        leaves.append(leaf)
        tree.append(leaf["leaf_hash"])

    checkpoint = sign_checkpoint(
        sk,
        log_id="bharat-trust-log-v1",
        tree_size=tree.size,
        root_hash=tree.root,
        timestamp="2027-01-15T10:35:00Z",
    )
    receipt = {
        "leaf": leaves[index],
        "leaf_index": index,
        "tree_size": tree.size,
        "inclusion_proof": tree.inclusion_proof(index),
        "checkpoint": checkpoint,
    }
    pub_b64 = base64.b64encode(bytes(vk)).decode("ascii")
    return receipt, pub_b64


def test_valid_receipt_is_intact() -> None:
    receipt, pub_b64 = _build_sample_receipt()

    res = verify_receipt_offline(receipt)
    assert res["verdict"] == "INTACT"
    assert res["reasons"] == []
    assert res["record_id"] == "LAND-PUNE-0003"
    assert all(res["checks"].values())

    res_trusted = verify_receipt_offline(receipt, trusted_public_key=pub_b64)
    assert res_trusted["verdict"] == "INTACT"
    assert res_trusted["reasons"] == []


def test_untrusted_public_key_is_changed() -> None:
    receipt, _ = _build_sample_receipt()
    _, other_vk = generate_keypair()

    res = verify_receipt_offline(receipt, trusted_public_key=other_vk)
    assert res["verdict"] == "CHANGED"
    assert res["checks"]["trusted_key_valid"] is False
    assert any("trusted_public_key" in r for r in res["reasons"])


def test_tampered_leaf_is_changed() -> None:
    receipt, _ = _build_sample_receipt()

    # Case 1: Tamper with leaf field without updating leaf_hash
    tampered_field = copy.deepcopy(receipt)
    tampered_field["leaf"]["status"] = "revoked"
    res1 = verify_receipt_offline(tampered_field)
    assert res1["verdict"] == "CHANGED"
    assert res1["checks"]["leaf_hash_valid"] is False

    # Case 2: Tamper with leaf field AND recompute leaf_hash (still fails Merkle inclusion)
    tampered_rehashed = copy.deepcopy(receipt)
    tampered_rehashed["leaf"]["status"] = "revoked"
    tampered_rehashed["leaf"]["leaf_hash"] = compute_leaf_hash(tampered_rehashed["leaf"])
    res2 = verify_receipt_offline(tampered_rehashed)
    assert res2["verdict"] == "CHANGED"
    assert res2["checks"]["inclusion_valid"] is False


def test_tampered_proof_is_changed() -> None:
    receipt, _ = _build_sample_receipt()
    tampered = copy.deepcopy(receipt)
    first_hash = tampered["inclusion_proof"][0]["hash"]
    flipped = ("0" if first_hash[0] != "0" else "1") + first_hash[1:]
    tampered["inclusion_proof"][0]["hash"] = flipped

    res = verify_receipt_offline(tampered)
    assert res["verdict"] == "CHANGED"
    assert res["checks"]["inclusion_valid"] is False


def test_tampered_checkpoint_signature_is_changed() -> None:
    receipt, _ = _build_sample_receipt()
    tampered = copy.deepcopy(receipt)
    sig_bytes = bytearray(base64.b64decode(tampered["checkpoint"]["signature"]))
    sig_bytes[0] ^= 0xFF
    tampered["checkpoint"]["signature"] = base64.b64encode(bytes(sig_bytes)).decode("ascii")

    res = verify_receipt_offline(tampered)
    assert res["verdict"] == "CHANGED"
    assert res["checks"]["signature_valid"] is False


def test_qr_generation_and_round_trip(tmp_path: Path) -> None:
    receipt, pub_b64 = _build_sample_receipt(index=7, count=15)
    qr_path = tmp_path / "receipt_qr.png"

    out = generate_receipt_qr(receipt, qr_path)
    assert out == qr_path
    assert qr_path.exists()
    assert qr_path.stat().st_size > 0

    with Image.open(qr_path) as img:
        assert img.format == "PNG"
        assert img.size[0] > 0 and img.size[1] > 0

    compact_json = encode_compact_receipt(receipt)
    assert len(compact_json) < len(json.dumps(receipt))

    decoded = decode_compact_receipt(compact_json)
    assert decoded["leaf"]["leaf_hash"] == receipt["leaf"]["leaf_hash"]
    assert decoded["inclusion_proof"] == receipt["inclusion_proof"]
    assert decoded["checkpoint"] == receipt["checkpoint"]

    res = verify_receipt_offline(decoded, trusted_public_key=pub_b64)
    assert res["verdict"] == "INTACT"
    assert res["reasons"] == []


def test_cli_main_receipt_and_qr_payload(tmp_path: Path, capsys: Any) -> None:
    receipt, pub_b64 = _build_sample_receipt()
    receipt_file = tmp_path / "receipt.json"
    receipt_file.write_text(json.dumps(receipt), encoding="utf-8")

    exit_code = main(["--receipt", str(receipt_file), "--trusted-key", pub_b64])
    assert exit_code == 0
    out = json.loads(capsys.readouterr().out)
    assert out["verdict"] == "INTACT"

    compact_json = encode_compact_receipt(receipt)
    exit_qr = main(["--qr-payload", compact_json])
    assert exit_qr == 0
    out_qr = json.loads(capsys.readouterr().out)
    assert out_qr["verdict"] == "INTACT"

    tampered = copy.deepcopy(receipt)
    tampered["leaf"]["record_id"] = "LAND-PUNE-9999"
    tampered_file = tmp_path / "tampered.json"
    tampered_file.write_text(json.dumps(tampered), encoding="utf-8")

    exit_bad = main(["--receipt", str(tampered_file)])
    assert exit_bad == 1
    out_bad = json.loads(capsys.readouterr().out)
    assert out_bad["verdict"] == "CHANGED"
