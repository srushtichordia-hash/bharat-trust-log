"""Six attack primitives and detection checks for the Bharat Trust Log Attack Arena."""

from __future__ import annotations

import base64
import random
from dataclasses import asdict, dataclass
from typing import Any, Callable

from fastapi import FastAPI

from core.signing import generate_keypair, sign_checkpoint, verify_checkpoint
from monitor.rebuild_attack import detect_rebuild_tree, simulate_rebuild_attack
from monitor.split_view import detect_split_view, simulate_split_view_attack
from monitor.watchdog import (
    ALERT_BACKDATE,
    ALERT_DELETE,
    ALERT_EDIT,
    Watchdog,
)

ATTACK_TYPES = (
    "edit",
    "delete",
    "backdate",
    "rebuild_tree",
    "split_view",
    "forge_signature",
)


@dataclass
class AttackOutcome:
    """Result of a single simulated attack and its detection."""

    attack_type: str
    caught: bool
    alert_type: str | None
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def attack_edit(
    app: FastAPI,
    client: Any,
    watchdog: Watchdog,
    rng: random.Random,
) -> AttackOutcome:
    """Tamper with a random record's payload in SQLite and run Watchdog."""
    watchdog.run_check()
    records = app.state.service.dept_db.list_records()
    target = rng.choice(records)
    tampered_payload = dict(target["payload"])
    tampered_payload["_tampered_nonce"] = rng.randint(1, 1_000_000)
    app.state.service.dept_db.update_record(
        target["record_id"], version=target["version"], payload=tampered_payload
    )

    report = watchdog.run_check()
    edit_alerts = [a for a in report.alerts if a.alert_type == ALERT_EDIT]
    return AttackOutcome(
        attack_type="edit",
        caught=bool(edit_alerts),
        alert_type=edit_alerts[0].alert_type if edit_alerts else None,
        detail=f"Edited {target['record_id']} payload in SQLite",
    )


def attack_delete(
    app: FastAPI,
    client: Any,
    watchdog: Watchdog,
    rng: random.Random,
) -> AttackOutcome:
    """Delete a random record from SQLite and run Watchdog."""
    watchdog.run_check()
    records = app.state.service.dept_db.list_records()
    target = rng.choice(records)
    app.state.service.dept_db.delete_record(
        target["record_id"], version=target["version"]
    )

    report = watchdog.run_check()
    delete_alerts = [a for a in report.alerts if a.alert_type == ALERT_DELETE]
    return AttackOutcome(
        attack_type="delete",
        caught=bool(delete_alerts),
        alert_type=delete_alerts[0].alert_type if delete_alerts else None,
        detail=f"Deleted {target['record_id']} from SQLite",
    )


def attack_backdate(
    app: FastAPI,
    client: Any,
    watchdog: Watchdog,
    rng: random.Random,
) -> AttackOutcome:
    """Backdate a random record's issued_at timestamp in SQLite and run Watchdog."""
    watchdog.run_check()
    records = app.state.service.dept_db.list_records()
    target = rng.choice(records)
    past_year = rng.randint(2015, 2024)
    app.state.service.dept_db.update_record(
        target["record_id"],
        version=target["version"],
        issued_at=f"{past_year}-01-01T00:00:00Z",
    )

    report = watchdog.run_check()
    backdate_alerts = [a for a in report.alerts if a.alert_type == ALERT_BACKDATE]
    return AttackOutcome(
        attack_type="backdate",
        caught=bool(backdate_alerts),
        alert_type=backdate_alerts[0].alert_type if backdate_alerts else None,
        detail=f"Backdated {target['record_id']} to {past_year}-01-01T00:00:00Z",
    )


def attack_rebuild_tree(
    app: FastAPI,
    client: Any,
    watchdog: Watchdog,
    rng: random.Random,
) -> AttackOutcome:
    """Rewrite an earlier leaf and rebuild the entire Merkle tree from scratch."""
    watchdog.run_check()
    tree_size = app.state.service.tree.size
    target_seq = rng.randrange(0, tree_size)
    append_extra = rng.choice([True, False])
    simulate_rebuild_attack(
        app,
        target_seq=target_seq,
        new_payload={"tampered_seq": target_seq, "nonce": rng.randint(1, 99999)},
        append_extra=append_extra,
    )

    result = detect_rebuild_tree(watchdog)
    alert_type = result.alerts[0].alert_type if result.alerts else None
    return AttackOutcome(
        attack_type="rebuild_tree",
        caught=result.detected,
        alert_type=alert_type,
        detail=f"Rebuilt tree after rewriting seq={target_seq} (append_extra={append_extra})",
    )


def attack_split_view(
    app: FastAPI,
    client: Any,
    watchdog: Watchdog,
    rng: random.Random,
) -> AttackOutcome:
    """Serve two conflicting signed checkpoints at the same tree_size."""
    tree_size = rng.randint(5, 30)
    sim = simulate_split_view_attack(tree_size=tree_size)
    finding = detect_split_view(sim["checkpoint_a"], sim["checkpoint_b"])
    return AttackOutcome(
        attack_type="split_view",
        caught=finding.split_view_detected,
        alert_type=finding.alert_type,
        detail=f"Split-view equivocation at tree_size={tree_size}",
    )


def attack_forge_signature(
    app: FastAPI,
    client: Any,
    watchdog: Watchdog,
    rng: random.Random,
) -> AttackOutcome:
    """Forge or corrupt an Ed25519 checkpoint signature and verify it fails."""
    cp = client.get("/log/checkpoint").json()
    mode = rng.choice(["rogue_key", "corrupt_sig", "tamper_root"])
    forged = dict(cp)

    if mode == "rogue_key":
        rogue_sk, _ = generate_keypair()
        rogue_cp = sign_checkpoint(
            rogue_sk,
            cp["log_id"],
            cp["tree_size"],
            cp["root_hash"],
            cp["timestamp"],
        )
        # Keep original trusted public_key with rogue signature
        forged["signature"] = rogue_cp["signature"]
    elif mode == "corrupt_sig":
        sig_bytes = bytearray(base64.b64decode(cp["signature"]))
        sig_bytes[0] ^= 0xFF
        forged["signature"] = base64.b64encode(bytes(sig_bytes)).decode("ascii")
    else:
        forged["root_hash"] = ("0" if cp["root_hash"][0] != "0" else "1") + cp["root_hash"][1:]

    valid = verify_checkpoint(forged)
    return AttackOutcome(
        attack_type="forge_signature",
        caught=not valid,
        alert_type="CHECKPOINT_INVALID" if not valid else None,
        detail=f"Forged checkpoint signature ({mode})",
    )


ATTACK_REGISTRY: dict[
    str, Callable[[FastAPI, Any, Watchdog, random.Random], AttackOutcome]
] = {
    "edit": attack_edit,
    "delete": attack_delete,
    "backdate": attack_backdate,
    "rebuild_tree": attack_rebuild_tree,
    "split_view": attack_split_view,
    "forge_signature": attack_forge_signature,
}
