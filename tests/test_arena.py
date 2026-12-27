"""Tests for the 6-attack Attack Arena (monitor/attacks.py & monitor/arena.py)."""

from __future__ import annotations

import random

from fastapi.testclient import TestClient

from log_server.app import create_app
from monitor.arena import run_arena
from monitor.attacks import ATTACK_REGISTRY, ATTACK_TYPES
from monitor.watchdog import Watchdog


def test_each_attack_primitive_is_caught() -> None:
    app = create_app(dept_db_path=":memory:", log_db_path=":memory:")
    client = TestClient(app)
    rng = random.Random(123)

    for attack_name in ATTACK_TYPES:
        app.state.service.reset_to_seed()
        watchdog = Watchdog(client=client, dept_db=app.state.service.dept_db)
        outcome = ATTACK_REGISTRY[attack_name](app, client, watchdog, rng)
        assert outcome.attack_type == attack_name
        assert outcome.caught is True, f"Attack {attack_name} was missed: {outcome}"


def test_run_arena_small_batch_zero_missed_zero_false_alarms() -> None:
    summary = run_arena(trials=60, clean_trials=20, seed=42)

    assert summary["total_attacks"] == 60
    assert summary["caught"] == 60
    assert summary["missed"] == 0
    assert summary["false_alarms"] == 0
    assert summary["detection_rate_pct"] == 100.0
    for attack_name in ATTACK_TYPES:
        stats = summary["by_attack"][attack_name]
        assert stats["trials"] > 0
        assert stats["caught"] == stats["trials"]
        assert stats["missed"] == 0
