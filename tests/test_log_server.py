"""Tests for log_server (dept_db, seed, and FastAPI endpoints)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from core.merkle import verify_consistency, verify_inclusion
from core.models import compute_leaf_hash, compute_record_hash
from core.signing import verify_checkpoint
from log_server.app import create_app
from log_server.dept_db import DeptDB
from log_server.seed import seed_database


@pytest.fixture()
def client() -> TestClient:
    app = create_app(dept_db_path=":memory:", log_db_path=":memory:")
    return TestClient(app)


def test_dept_db_crud_and_tamper() -> None:
    db = DeptDB(":memory:")
    seeded = seed_database(db)
    assert len(seeded) == 30
    assert db.count() == 30

    assert len(db.list_records("land_records")) == 10
    assert len(db.list_records("rti_replies")) == 10
    assert len(db.list_records("certificates")) == 10

    first = seeded[0]
    fetched = db.get_record(first["record_id"])
    assert fetched is not None
    assert fetched["payload"] == first["payload"]

    tampered = db.tamper_record(
        first["record_id"], payload={**first["payload"], "owner": "Tampered Owner"}
    )
    assert tampered is not None
    assert tampered["payload"]["owner"] == "Tampered Owner"

    deleted = db.delete_record(first["record_id"])
    assert deleted == 1
    assert db.get_record(first["record_id"]) is None
    assert db.count() == 29

    db.reset()
    assert db.count() == 0


def test_health_and_seeded_entries(client: TestClient) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["tree_size"] == 30

    entries_resp = client.get("/log/entries")
    assert entries_resp.status_code == 200
    entries_data = entries_resp.json()
    assert entries_data["tree_size"] == 30
    assert len(entries_data["entries"]) == 30
    # Ensure personal payload never leaks into public log entries
    for entry in entries_data["entries"]:
        assert "payload" not in entry
        assert "salt" not in entry
        assert len(entry["record_hash"]) == 64
        assert len(entry["leaf_hash"]) == 64


def test_create_record_and_verify_receipt(client: TestClient) -> None:
    create_resp = client.post(
        "/dept/records",
        json={
            "record_id": "LAND-PUNE-9999",
            "department": "land_records",
            "payload": {"plot": "Plot 99, Pune", "owner": "Asha Kale", "area_sqm": 180},
        },
    )
    assert create_resp.status_code == 200
    created = create_resp.json()
    assert created["tree_size"] == 31
    assert created["leaf"]["seq"] == 30
    assert created["leaf"]["version"] == 1

    # Verify stored Dept DB record matches hashes
    rec_resp = client.get("/dept/records/LAND-PUNE-9999")
    assert rec_resp.status_code == 200
    rec = rec_resp.json()
    expected_record_hash = compute_record_hash(rec["salt"], rec["payload"])
    assert expected_record_hash == created["leaf"]["record_hash"]

    # Fetch receipt and verify inclusion + checkpoint signature
    proof_resp = client.get("/log/proof/30")
    assert proof_resp.status_code == 200
    receipt = proof_resp.json()
    assert receipt["leaf_index"] == 30
    assert receipt["tree_size"] == 31
    assert verify_checkpoint(receipt["checkpoint"])
    assert verify_inclusion(
        receipt["leaf"]["leaf_hash"],
        receipt["leaf_index"],
        receipt["tree_size"],
        receipt["inclusion_proof"],
        receipt["checkpoint"]["root_hash"],
    )


def test_correct_record_links_prev_leaf_hash(client: TestClient) -> None:
    v1_resp = client.get("/log/proof/0")
    assert v1_resp.status_code == 200
    v1_leaf = v1_resp.json()["leaf"]
    record_id = v1_leaf["record_id"]

    corr_resp = client.post(
        f"/dept/records/{record_id}/correct",
        json={
            "status": "active",
            "payload": {"plot": "Plot 42, Kothrud, Pune", "owner": "Ramesh Patil (Corrected)", "area_sqm": 245},
        },
    )
    assert corr_resp.status_code == 200
    corr = corr_resp.json()
    assert corr["record"]["version"] == 2
    assert corr["record"]["prev_record_hash"] == v1_leaf["leaf_hash"]
    assert corr["leaf"]["prev_record_hash"] == v1_leaf["leaf_hash"]
    assert corr["tree_size"] == 31

    # Latest GET returns v2, version=1 GET still returns v1
    latest = client.get(f"/dept/records/{record_id}").json()
    assert latest["version"] == 2
    v1 = client.get(f"/dept/records/{record_id}?version=1").json()
    assert v1["version"] == 1
    assert compute_leaf_hash({**v1_leaf}) == v1_leaf["leaf_hash"]


def test_checkpoint_consistency_and_reset(client: TestClient) -> None:
    cp1 = client.get("/log/checkpoint").json()
    assert cp1["tree_size"] == 30
    assert verify_checkpoint(cp1)

    client.post(
        "/dept/records",
        json={
            "department": "rti_replies",
            "payload": {"applicant": "Test", "subject": "Bridge audit"},
        },
    )

    cons_resp = client.get("/log/consistency?from_size=30&to_size=31")
    assert cons_resp.status_code == 200
    cons = cons_resp.json()
    assert verify_consistency(
        cons["from_size"],
        cons["to_size"],
        cons["from_root"],
        cons["to_root"],
        cons["proof"],
    )

    reset_resp = client.post("/demo/reset")
    assert reset_resp.status_code == 200
    assert reset_resp.json()["tree_size"] == 30
    assert client.get("/health").json()["tree_size"] == 30
