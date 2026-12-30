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


def test_departments_nodal_contacts_expand_and_reset(tmp_path) -> None:
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)

    cfg = client.get("/config/departments")
    assert cfg.status_code == 200
    depts = cfg.json()["departments"]
    assert len(depts) == 3
    for d in depts:
        assert d["grievance_officer"]
        assert d["officer_role"]
        assert d["helpline"]
        assert d["escalation_email"]
        assert isinstance(d["sla_days"], int) and d["sla_days"] > 0

    expand_res = client.post("/config/departments/expand")
    assert expand_res.status_code == 200
    expand_data = expand_res.json()
    assert expand_data["status"] == "expanded"
    assert len(expand_data["departments"]) == 5
    assert expand_data["tree_size"] == 38
    dept_ids = {d["id"] for d in expand_data["departments"]}
    assert {"ration_pds", "property_tax"}.issubset(dept_ids)

    reset_res = client.post("/demo/reset")
    assert reset_res.status_code == 200
    assert reset_res.json()["tree_size"] == 30
    after_depts = client.get("/config/departments").json()["departments"]
    assert len(after_depts) == 3
    assert {d["id"] for d in after_depts} == {"land_records", "rti_replies", "certificates"}


def test_grievance_lifecycle_and_legal_v2_resolution(tmp_path) -> None:
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)

    # Tamper a record first
    tamper_res = client.post("/demo/tamper", json={"record_id": "LAND-PUNE-0001"})
    assert tamper_res.status_code == 200

    # Create grievance ticket
    create_res = client.post(
        "/grievances",
        json={
            "record_id": "LAND-PUNE-0001",
            "citizen_name": "Priya Deshmukh",
            "contact": "+91-98200-11223",
            "issue_type": "Tampering / Unauthorized Edit",
            "description": "Unauthorized owner change detected",
        },
    )
    assert create_res.status_code == 200
    ticket = create_res.json()["ticket"]
    ticket_id = ticket["ticket_id"]
    assert ticket_id.startswith("GRV-")
    assert ticket["status"] == "Submitted"
    assert ticket["expected_hash"] != ticket["actual_hash"]
    assert ticket["nodal_officer"]

    # List & get ticket
    list_res = client.get("/grievances")
    assert list_res.status_code == 200
    assert len(list_res.json()["grievances"]) == 1
    assert list_res.json()["counts"]["Submitted"] == 1

    get_res = client.get(f"/grievances/{ticket_id}")
    assert get_res.status_code == 200
    assert get_res.json()["ticket"]["ticket_id"] == ticket_id

    # Advance to Under Audit
    audit_res = client.patch(
        f"/grievances/{ticket_id}",
        json={"status": "Under Audit"},
    )
    assert audit_res.status_code == 200
    assert audit_res.json()["ticket"]["status"] == "Under Audit"

    # Resolve via Legal v2
    v2_res = client.patch(
        f"/grievances/{ticket_id}",
        json={"issue_legal_v2": True},
    )
    assert v2_res.status_code == 200
    v2_body = v2_res.json()
    assert v2_body["ticket"]["status"] == "Legal v2 Issued"
    assert v2_body["issued_record"]["version"] == 2
    assert v2_body["issued_leaf"]["prev_record_hash"] is not None

    # Verify record is now INTACT on v2 and watchdog is clean
    verify_v2 = client.get("/verify/LAND-PUNE-0001").json()
    assert verify_v2["verdict"] == "INTACT"
    assert verify_v2["record"]["version"] == 2

    # Mark Resolved
    resolved_res = client.patch(
        f"/grievances/{ticket_id}",
        json={"status": "Resolved", "resolution_note": "Citizen confirmed v2 record"},
    )
    assert resolved_res.status_code == 200
    assert resolved_res.json()["ticket"]["status"] == "Resolved"

    # Reset clears grievances
    client.post("/demo/reset")
    assert client.get("/grievances").json()["grievances"] == []


def test_version_history_and_outdated_warning(tmp_path) -> None:
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)

    # Issue v2 correction
    corr = client.post(
        "/dept/records/LAND-PUNE-0001/correct",
        json={"payload": {"plot": "Plot 1", "owner": "Ramesh Patil (v2)"}, "status": "active"},
    )
    assert corr.status_code == 200

    # History endpoint
    hist_res = client.get("/records/LAND-PUNE-0001/history")
    assert hist_res.status_code == 200
    hist = hist_res.json()
    assert hist["latest_version"] == 2
    assert len(hist["versions"]) == 2
    assert hist["versions"][0]["status"] == "superseded"
    assert hist["versions"][0]["is_latest"] is False
    assert hist["versions"][1]["is_latest"] is True
    assert hist["nodal_contact"]["grievance_officer"]

    # Viewing v1 triggers outdated_warning
    v1_res = client.get("/verify/LAND-PUNE-0001?version=1")
    assert v1_res.status_code == 200
    v1_data = v1_res.json()
    assert v1_data["outdated_warning"] is not None
    assert "superseded" in v1_data["outdated_warning"].lower()
    assert len(v1_data["versions"]) == 2

    # Viewing latest v2 has no outdated_warning
    v2_res = client.get("/verify/LAND-PUNE-0001")
    assert v2_res.status_code == 200
    assert v2_res.json()["outdated_warning"] is None

    # Revoking creates v3 with REVOKED outdated_warning
    rev = client.post(
        "/dept/records/LAND-PUNE-0001/correct",
        json={"status": "revoked"},
    )
    assert rev.status_code == 200
    v3_res = client.get("/verify/LAND-PUNE-0001")
    assert v3_res.status_code == 200
    v3_data = v3_res.json()
    assert v3_data["outdated_warning"] is not None
    assert "revoked" in v3_data["outdated_warning"].lower()


def test_key_status_rotation_and_reset(tmp_path) -> None:
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)

    keys_res = client.get("/log/keys")
    assert keys_res.status_code == 200
    keys_data = keys_res.json()
    assert keys_data["active_key_id"] == "btl-key-2027-v1"
    assert len(keys_data["keys"]) == 1
    assert keys_data["keys"][0]["status"] == "active"

    rot_res = client.post("/log/keys/rotate")
    assert rot_res.status_code == 200
    rot_data = rot_res.json()
    assert rot_data["active_key_id"] == "btl-key-2027-v2"
    assert len(rot_data["keys"]) == 2
    statuses = {k["key_id"]: k["status"] for k in rot_data["keys"]}
    assert statuses["btl-key-2027-v1"] == "rotated"
    assert statuses["btl-key-2027-v2"] == "active"
    assert rot_data["checkpoint"]["key_id"] == "btl-key-2027-v2"

    # Reset restores initial key
    client.post("/demo/reset")
    after = client.get("/log/keys").json()
    assert after["active_key_id"] == "btl-key-2027-v1"
    assert len(after["keys"]) == 1


def test_ui_citizen_auditor_grievance_arena_and_complete_i18n(client: TestClient) -> None:
    import re

    html = client.get("/").text
    # Citizen Portal vs Auditor Mode elements
    for required_id in [
        "mode-citizen",
        "mode-auditor",
        "record-search-form",
        "record-search-input",
        "btn-expand-depts",
        "citizen-verdict-banner",
        "outdated-warning-banner",
        "tamper-action-panel",
        "btn-raise-complaint",
        "grievance-modal",
        "grievance-form",
        "grievances-list",
        "auditor-inspector-panel",
        "btn-toggle-inspector",
        "key-rotation-card",
        "btn-rotate-key",
        "qr-freshness-callout",
        "btn-qr-tamper-test",
    ]:
        assert f'id="{required_id}"' in html, f"Missing DOM id: {required_id}"

    # Attack Arena 6 cards + Launch Test buttons
    for attack in ["edit", "delete", "backdate", "rebuild_tree", "split_view", "forge_signature"]:
        assert f'data-attack-card="{attack}"' in html
        assert f'data-attack="{attack}"' in html
    assert "Launch Test" in html

    # Check EN / HI / MR I18N key parity in verifier/ui/app.js
    js_text = client.get("/ui/app.js").text
    en_match = re.search(r"en:\s*\{(.*?)\n\s*\},\n\s*hi:\s*\{", js_text, re.DOTALL)
    hi_match = re.search(r"hi:\s*\{(.*?)\n\s*\},\n\s*mr:\s*\{", js_text, re.DOTALL)
    mr_match = re.search(r"mr:\s*\{(.*?)\n\s*\},\n\s*\};", js_text, re.DOTALL)
    assert en_match and hi_match and mr_match

    def top_keys(block: str) -> set[str]:
        return set(re.findall(r"^\s{6}([a-zA-Z0-9_]+):", block, re.MULTILINE))

    en_keys = top_keys(en_match.group(1))
    hi_keys = top_keys(hi_match.group(1))
    mr_keys = top_keys(mr_match.group(1))
    assert len(en_keys) >= 100
    assert en_keys == hi_keys, f"HI key mismatch: {en_keys ^ hi_keys}"
    assert en_keys == mr_keys, f"MR key mismatch: {en_keys ^ mr_keys}"

    # Verify nested attack keys across EN / HI / MR
    for lang_block in (en_match.group(1), hi_match.group(1), mr_match.group(1)):
        for attack in ["edit", "delete", "backdate", "rebuild_tree", "split_view", "forge_signature"]:
            assert f"{attack}:" in lang_block

