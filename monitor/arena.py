"""Attack Arena runner: executes 1,000 randomized attacks across all 6 types."""

from __future__ import annotations

import argparse
import random
import time
from typing import Any

from fastapi.testclient import TestClient

from log_server.app import create_app
from monitor.attacks import ATTACK_REGISTRY, ATTACK_TYPES
from monitor.watchdog import Watchdog


def run_arena(
    trials: int = 1000,
    clean_trials: int = 100,
    seed: int = 42,
) -> dict[str, Any]:
    """Run randomized attacks across all 6 attack types plus clean baseline trials."""
    rng = random.Random(seed)
    app = create_app(dept_db_path=":memory:", log_db_path=":memory:")
    client = TestClient(app)

    by_attack: dict[str, dict[str, int]] = {
        name: {"trials": 0, "caught": 0, "missed": 0} for name in ATTACK_TYPES
    }
    caught = 0
    missed = 0
    false_alarms = 0

    t0 = time.perf_counter()

    for _ in range(trials):
        app.state.service.reset_to_seed()
        watchdog = Watchdog(client=client, dept_db=app.state.service.dept_db)
        attack_name = rng.choice(ATTACK_TYPES)
        outcome = ATTACK_REGISTRY[attack_name](app, client, watchdog, rng)

        by_attack[attack_name]["trials"] += 1
        if outcome.caught:
            caught += 1
            by_attack[attack_name]["caught"] += 1
        else:
            missed += 1
            by_attack[attack_name]["missed"] += 1

    for idx in range(clean_trials):
        app.state.service.reset_to_seed()
        watchdog = Watchdog(client=client, dept_db=app.state.service.dept_db)
        watchdog.run_check()

        # On half the clean trials, perform a legitimate linked correction v1 -> v2
        if idx % 2 == 1:
            rec = rng.choice(app.state.service.dept_db.list_records())
            client.post(
                f"/dept/records/{rec['record_id']}/correct",
                json={"payload": {**rec["payload"], "verified_revision": idx}},
            )

        report = watchdog.run_check()
        if not report.ok:
            false_alarms += 1

    elapsed_s = time.perf_counter() - t0
    detection_rate = (caught / trials * 100.0) if trials > 0 else 100.0

    return {
        "total_attacks": trials,
        "clean_trials": clean_trials,
        "caught": caught,
        "missed": missed,
        "false_alarms": false_alarms,
        "detection_rate_pct": round(detection_rate, 2),
        "elapsed_seconds": round(elapsed_s, 3),
        "by_attack": by_attack,
    }


def _print_scorecard(summary: dict[str, Any]) -> None:
    print("=== Bharat Trust Log — Attack Arena Scorecard ===")
    print(f"Total Attacks : {summary['total_attacks']}")
    print(f"Caught        : {summary['caught']}")
    print(f"Missed        : {summary['missed']}")
    print(f"Clean Trials  : {summary['clean_trials']}")
    print(f"False Alarms  : {summary['false_alarms']}")
    print(f"Detection Rate: {summary['detection_rate_pct']}%")
    print(f"Elapsed       : {summary['elapsed_seconds']}s")
    print("-" * 48)
    print(f"{'Attack Type':<18} {'Trials':>8} {'Caught':>8} {'Missed':>8}")
    print("-" * 48)
    for name, stats in summary["by_attack"].items():
        print(
            f"{name:<18} {stats['trials']:>8} {stats['caught']:>8} {stats['missed']:>8}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Bharat Trust Log Attack Arena")
    parser.add_argument("--trials", type=int, default=1000)
    parser.add_argument("--clean-trials", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    summary = run_arena(
        trials=args.trials,
        clean_trials=args.clean_trials,
        seed=args.seed,
    )
    _print_scorecard(summary)


if __name__ == "__main__":
    main()
