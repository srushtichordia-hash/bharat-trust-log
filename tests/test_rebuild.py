"""Tests for Rebuild-Tree attack simulation and detection (Issue #6)."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from log_server.app import create_app
from monitor.rebuild_attack import (
    CONSISTENT,
    REBUILD_TREE_DETECTED,
    detect_rebuild_tree,
    simulate_rebuild_attack,
)
from monitor.watchdog import ALERT_CONSISTENCY_INVALID, Watchdog


@pytest.fixture()
def env(tmp_path: Path):
    """Create isolated app, TestClient, and Watchdog."""
    app = create_app(
        dept_db_path=tmp_path / "dept.db",
        log_db_path=tmp_path / "log.db",
    )
    client = TestClient(app)
    watchdog = Watchdog(
        client=client,
        dept_db=app.state.service.dept_db,
        checkpoint_path=tmp_path / "checkpoints.json",
    )
    return app, client, watchdog


def test_honest_append_growth_passes_consistency_check(env) -> None:
    _, client, watchdog = env

    # Initial clean audit saves checkpoint at tree_size=30
    first = detect_rebuild_tree(watchdog)
    assert first.detected is False
    assert first.status == CONSISTENT
    assert first.old_tree_size == 30
    assert first.new_tree_size == 30

    # Honest append of a new record -> tree_size=31
    resp = client.post(
        "/dept/records",
        json={
            "department": "land_records",
            "payload": {"plot": "Plot 77, Pune", "owner": "Meena Joshi", "area_sqm": 180},
        },
    )
    assert resp.status_code == 200
    assert resp.json()["tree_size"] == 31

    second = detect_rebuild_tree(watchdog)
    assert second.detected is False
    assert second.status == CONSISTENT
    assert second.old_tree_size == 30
    assert second.new_tree_size == 31
    assert second.old_root_hash != second.new_root_hash
    assert second.alerts == []


def test_rebuild_tree_after_rewriting_earlier_leaf_is_caught(env) -> None:
    app, _, watchdog = env

    # Save honest checkpoint at tree_size=30
    initial = detect_rebuild_tree(watchdog)
    assert initial.detected is False
    old_root = initial.new_root_hash

    # Rogue server rewrites seq=0 in BOTH DeptDB and PublicLog, appends a cover record
    # (so tree_size grows 30 -> 31), and rebuilds the Merkle tree from scratch.
    info = simulate_rebuild_attack(app, target_seq=0, append_extra=True)
    assert info["old_root_hash"] == old_root
    assert info["new_root_hash"] != old_root
    assert info["new_tree_size"] == 31

    # Watchdog catches the rewrite via saved checkpoint + consistency proof
    result = detect_rebuild_tree(watchdog)
    assert result.detected is True
    assert result.status == REBUILD_TREE_DETECTED
    assert result.old_root_hash == old_root
    assert result.new_root_hash == info["new_root_hash"]
    assert any(a.alert_type == ALERT_CONSISTENCY_INVALID for a in result.alerts)


def test_rebuild_tree_same_size_rewrite_is_caught(env) -> None:
    app, _, watchdog = env

    initial = detect_rebuild_tree(watchdog)
    assert initial.detected is False
    old_root = initial.new_root_hash

    # Rogue server rewrites seq=5 and rebuilds the tree at the same tree_size=30
    info = simulate_rebuild_attack(app, target_seq=5, append_extra=False)
    assert info["new_tree_size"] == 30
    assert info["new_root_hash"] != old_root

    result = detect_rebuild_tree(watchdog)
    assert result.detected is True
    assert result.status == REBUILD_TREE_DETECTED
    assert result.old_root_hash == old_root
    assert result.new_root_hash == info["new_root_hash"]
    assert any(a.alert_type == ALERT_CONSISTENCY_INVALID for a in result.alerts)
