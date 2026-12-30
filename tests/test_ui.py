"""Tests for the Citizen Checker Web UI, /log/tree, /verify, and /demo/tamper."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from log_server.app import create_app


@pytest.fixture()
def client() -> TestClient:
    app = create_app(dept_db_path=":memory:", log_db_path=":memory:")
    return TestClient(app)


def test_ui_routes_serve_static_assets(client: TestClient) -> None:
    root_resp = client.get("/")
    assert root_resp.status_code == 200
    assert "Bharat Trust Log" in root_resp.text
    assert "merkle-svg" in root_resp.text
    assert "Honest Limits" in root_resp.text
    assert "What Bharat Trust Log Proves" in root_resp.text
    assert "What It Does NOT Prove" in root_resp.text
    assert "हिन्दी" in root_resp.text
    assert "मराठी" in root_resp.text

    ui_resp = client.get("/ui/")
    assert ui_resp.status_code == 200
    assert "Bharat Trust Log" in ui_resp.text

    css_resp = client.get("/ui/styles.css")
    assert css_resp.status_code == 200
    assert "--intact" in css_resp.text

    js_resp = client.get("/ui/app.js")
    assert js_resp.status_code == 200
    assert "renderMerkleTree" in js_resp.text
    assert "अखंडित" in js_resp.text
    assert "बदला हुआ" in js_resp.text
    assert "अखंड" in js_resp.text
    assert "बदललेले" in js_resp.text


def test_departments_config_endpoint(client: TestClient) -> None:
    resp = client.get("/config/departments")
    assert resp.status_code == 200
    depts = resp.json()["departments"]
    assert len(depts) == 3
    ids = {d["id"] for d in depts}
    assert ids == {"land_records", "rti_replies", "certificates"}
    for d in depts:
        assert d["name_hi"]
        assert d["name_mr"]


def test_log_tree_and_verify_tamper_reset_flow(client: TestClient) -> None:
    tree_resp = client.get("/log/tree")
    assert tree_resp.status_code == 200
    tree = tree_resp.json()
    assert tree["tree_size"] == 30
    assert len(tree["entries"]) == 30
    assert len(tree["levels"][0]) == 30
    assert tree["levels"][-1] == [tree["root_hash"]]

    first_id = tree["entries"][0]["record_id"]

    # Initially INTACT
    v1 = client.get(f"/verify/{first_id}")
    assert v1.status_code == 200
    v1_data = v1.json()
    assert v1_data["verdict"] == "INTACT"
    assert v1_data["expected_record_hash"] == v1_data["actual_record_hash"]
    assert v1_data["expected_leaf_hash"] == v1_data["actual_leaf_hash"]

    # Simulate insider tamper
    tamper_resp = client.post("/demo/tamper", json={"record_id": first_id})
    assert tamper_resp.status_code == 200
    tamper_data = tamper_resp.json()
    assert tamper_data["status"] == "tampered"
    assert tamper_data["record_id"] == first_id
    assert tamper_data["before_record_hash"] != tamper_data["after_record_hash"]

    # Now CHANGED
    v2 = client.get(f"/verify/{first_id}")
    assert v2.status_code == 200
    v2_data = v2.json()
    assert v2_data["verdict"] == "CHANGED"
    assert v2_data["expected_record_hash"] != v2_data["actual_record_hash"]
    assert v2_data["expected_leaf_hash"] != v2_data["actual_leaf_hash"]

    # Demo reset restores INTACT
    reset_resp = client.post("/demo/reset")
    assert reset_resp.status_code == 200
    assert reset_resp.json()["status"] == "reset"

    v3 = client.get(f"/verify/{first_id}")
    assert v3.status_code == 200
    assert v3.json()["verdict"] == "INTACT"


def test_watchdog_status_endpoint_intact_tamper_reset(tmp_path) -> None:
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)

    res = client.get("/watchdog/status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "INTACT"
    assert data["checked_records"] == 30
    assert data["alert_count"] == 0

    tamper_res = client.post("/demo/tamper", json={"record_id": "LAND-PUNE-0001"})
    assert tamper_res.status_code == 200

    alarm_res = client.get("/watchdog/status")
    assert alarm_res.status_code == 200
    alarm = alarm_res.json()
    assert alarm["status"] == "ALARM"
    assert alarm["alert_count"] == 1
    assert alarm["alerts"][0]["type"] == "EDIT"
    assert alarm["alerts"][0]["record_id"] == "LAND-PUNE-0001"

    client.post("/demo/reset")
    clean = client.get("/watchdog/status").json()
    assert clean["status"] == "INTACT"
    assert clean["alert_count"] == 0


def test_legal_v2_correction_keeps_watchdog_intact(tmp_path) -> None:
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)

    res = client.post(
        "/dept/records/LAND-PUNE-0001/correct",
        json={"payload": {"plot": "Plot 1", "owner": "Meera Deshmukh"}, "status": "active"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["record"]["version"] == 2
    assert body["leaf"]["prev_record_hash"] is not None

    wd = client.get("/watchdog/status").json()
    assert wd["status"] == "INTACT"
    assert wd["alert_count"] == 0
    assert wd["checked_records"] == 31


def test_arena_endpoints_single_and_batch(tmp_path) -> None:
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)

    single = client.post("/arena/attack/rebuild_tree")
    assert single.status_code == 200
    assert single.json()["caught"] is True

    batch = client.post("/arena/run?trials=12&clean_trials=2")
    assert batch.status_code == 200
    data = batch.json()
    assert data["total_attacks"] == 12
    assert data["caught"] == 12
    assert data["missed"] == 0
    assert data["false_alarms"] == 0


def test_qr_png_and_offline_verify_endpoint(tmp_path) -> None:
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)

    qr_res = client.get("/log/qr/0")
    assert qr_res.status_code == 200
    assert qr_res.headers["content-type"] == "image/png"
    assert qr_res.content[:8] == b"\x89PNG\r\n\x1a\n"

    receipt = client.get("/log/proof/0").json()
    ok = client.post("/verify/offline", json=receipt)
    assert ok.status_code == 200
    assert ok.json()["verdict"] == "INTACT"

    receipt["leaf"]["record_hash"] = "0" * 64
    bad = client.post("/verify/offline", json=receipt)
    assert bad.status_code == 200
    assert bad.json()["verdict"] == "CHANGED"


def test_bench_run_endpoint(tmp_path) -> None:
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)

    res = client.post("/bench/run?records=500")
    assert res.status_code == 200
    data = res.json()
    assert data["n_records"] == 500
    assert data["all_verified"] is True
    assert data["target_under_2s"] is True


def test_qr_render_from_receipt_endpoint(tmp_path) -> None:
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)
    receipt = client.get("/log/proof/0").json()
    res = client.post("/log/qr/render", json=receipt)
    assert res.status_code == 200
    assert res.headers["content-type"] == "image/png"
    assert res.content[:8] == b"\x89PNG\r\n\x1a\n"
