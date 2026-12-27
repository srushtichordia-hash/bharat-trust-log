"""Tests for the Bharat Trust Log Watchdog (monitor/watchdog.py)."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from log_server.app import create_app
from monitor.watchdog import (
    ALERT_BACKDATE,
    ALERT_DELETE,
    ALERT_EDIT,
    Watchdog,
)


@pytest.fixture()
def env(tmp_path: Path):
    """Create an isolated FastAPI app, TestClient, and Watchdog."""
    dept_db_path = tmp_path / "dept.db"
    log_db_path = tmp_path / "log.db"
    checkpoint_path = tmp_path / "checkpoints.json"
    app = create_app(dept_db_path=dept_db_path, log_db_path=log_db_path)
    client = TestClient(app)
    watchdog = Watchdog(
        client=client,
        dept_db=app.state.service.dept_db,
        checkpoint_path=checkpoint_path,
    )
    return app, client, watchdog, checkpoint_path


def test_clean_30_records_passes_with_zero_alerts(env) -> None:
    _, _, watchdog, checkpoint_path = env

    report = watchdog.run_check()

    assert report.ok is True
    assert report.alerts == []
    assert report.checked_entries == 30
    assert report.checked_records == 30
    assert report.consistency_verified is True
    assert report.checkpoint is not None
    assert report.checkpoint["tree_size"] == 30
    assert len(watchdog.checkpoints) == 1
    assert checkpoint_path.exists()


def test_edit_land_record_triggers_edit_alarm_with_both_hashes(env) -> None:
    app, _, watchdog, _ = env
    dept_db = app.state.service.dept_db

    # First clean pass stores checkpoint
    assert watchdog.run_check().ok is True

    # Tamper with a land_records entry directly in SQLite
    land_records = dept_db.list_records(department="land_records")
    assert len(land_records) == 10
    target = land_records[0]
    tampered_payload = dict(target["payload"])
    tampered_payload["owner"] = "Tampered Owner"
    tampered_payload["area_sqm"] = 9999
    dept_db.update_record(target["record_id"], payload=tampered_payload)

    report = watchdog.run_check()

    assert report.ok is False
    edit_alerts = [a for a in report.alerts if a.alert_type == ALERT_EDIT]
    assert len(edit_alerts) == 1
    alert = edit_alerts[0]
    assert alert.record_id == target["record_id"]
    assert alert.expected_hash is not None
    assert alert.actual_hash is not None
    assert alert.expected_hash != alert.actual_hash
    assert alert.expected_leaf_hash is not None
    assert alert.actual_leaf_hash is not None
    assert alert.expected_leaf_hash != alert.actual_leaf_hash


def test_delete_rti_reply_triggers_delete_alarm(env) -> None:
    app, _, watchdog, _ = env
    dept_db = app.state.service.dept_db

    assert watchdog.run_check().ok is True

    rti_records = dept_db.list_records(department="rti_replies")
    assert len(rti_records) == 10
    target = rti_records[0]
    deleted = dept_db.delete_record(target["record_id"], version=target["version"])
    assert deleted == 1

    report = watchdog.run_check()

    assert report.ok is False
    delete_alerts = [a for a in report.alerts if a.alert_type == ALERT_DELETE]
    assert len(delete_alerts) == 1
    alert = delete_alerts[0]
    assert alert.record_id == target["record_id"]
    assert alert.expected_hash is not None
    assert alert.actual_hash is None


def test_backdate_certificate_triggers_backdate_alarm(env) -> None:
    app, _, watchdog, _ = env
    dept_db = app.state.service.dept_db

    assert watchdog.run_check().ok is True

    cert_records = dept_db.list_records(department="certificates")
    assert len(cert_records) == 10
    target = cert_records[0]
    dept_db.update_record(target["record_id"], issued_at="2020-01-01T00:00:00Z")

    report = watchdog.run_check()

    assert report.ok is False
    backdate_alerts = [a for a in report.alerts if a.alert_type == ALERT_BACKDATE]
    assert len(backdate_alerts) == 1
    alert = backdate_alerts[0]
    assert alert.record_id == target["record_id"]
    assert alert.expected_hash is not None
    assert alert.actual_hash is not None
    assert alert.expected_hash != alert.actual_hash


def test_linked_correction_v1_to_v2_passes_with_zero_false_alarms(env) -> None:
    app, client, watchdog, _ = env
    dept_db = app.state.service.dept_db

    # Initial check at tree_size=30 stores checkpoint
    r1 = watchdog.run_check()
    assert r1.ok is True
    assert r1.checked_entries == 30

    # Issue a legal linked correction (v1 -> v2) via the API
    target = dept_db.list_records(department="land_records")[0]
    updated_payload = dict(target["payload"])
    updated_payload["area_sqm"] = 260
    resp = client.post(
        f"/dept/records/{target['record_id']}/correct",
        json={"payload": updated_payload, "status": "active"},
    )
    assert resp.status_code == 200
    assert resp.json()["record"]["version"] == 2
    assert resp.json()["tree_size"] == 31

    # Watchdog verifies consistency proof (30 -> 31) and v1 -> v2 link with 0 alerts
    r2 = watchdog.run_check()
    assert r2.ok is True
    assert r2.alerts == []
    assert r2.checked_entries == 31
    assert r2.checked_records == 31
    assert r2.consistency_verified is True
    assert len(watchdog.checkpoints) == 2
