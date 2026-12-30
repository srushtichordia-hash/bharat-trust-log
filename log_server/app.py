"""FastAPI Public Log & Department Record server for Bharat Trust Log."""

from __future__ import annotations

import json
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from nacl.signing import SigningKey
from pydantic import BaseModel, Field

from core.merkle import MerkleTree, verify_inclusion
from core.models import EMPTY_ROOT, compute_leaf_hash, compute_record_hash, hash_node
from core.signing import generate_keypair, sign_checkpoint, verify_checkpoint
from log_server.dept_db import DeptDB
from log_server.seed import generate_seed_records, load_departments_config

LOG_ID = "bharat-trust-log-v1"
DEFAULT_LOG_DB_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "public_log.db"
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get_default_log_db_path() -> Path:
    env_path = os.environ.get("BHARAT_LOG_DB")
    if env_path:
        return Path(env_path)
    if os.environ.get("VERCEL"):
        return Path("/tmp/bharat-trust-log/public_log.db")
    return DEFAULT_LOG_DB_PATH


class PublicLogStore:
    """SQLite-backed append-only Public Log store (no personal payload data)."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path is not None else get_default_log_db_path()
        self._is_memory = str(self.db_path) == ":memory:"
        self._mem_conn: sqlite3.Connection | None = None
        if not self._is_memory:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        if self._is_memory:
            if self._mem_conn is None:
                self._mem_conn = sqlite3.connect(":memory:", check_same_thread=False)
                self._mem_conn.row_factory = sqlite3.Row
            return self._mem_conn
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS public_log (
                    seq INTEGER PRIMARY KEY,
                    record_id TEXT NOT NULL,
                    department TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    prev_record_hash TEXT,
                    issued_at TEXT NOT NULL,
                    record_hash TEXT NOT NULL,
                    leaf_hash TEXT NOT NULL,
                    UNIQUE(record_id, version)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS log_keys (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    signing_key_hex TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def get_or_create_signing_key(self) -> SigningKey:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT signing_key_hex FROM log_keys WHERE id = 1"
            ).fetchone()
            if row is not None:
                return SigningKey(bytes.fromhex(row["signing_key_hex"]))
            sk, _ = generate_keypair()
            conn.execute(
                "INSERT INTO log_keys (id, signing_key_hex) VALUES (1, ?)",
                (bytes(sk).hex(),),
            )
            conn.commit()
            return sk

    @staticmethod
    def _row_to_leaf(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "seq": row["seq"],
            "record_id": row["record_id"],
            "department": row["department"],
            "version": row["version"],
            "status": row["status"],
            "prev_record_hash": row["prev_record_hash"],
            "issued_at": row["issued_at"],
            "record_hash": row["record_hash"],
            "leaf_hash": row["leaf_hash"],
        }

    def append_leaf(self, leaf: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO public_log (
                    seq, record_id, department, version, status,
                    prev_record_hash, issued_at, record_hash, leaf_hash
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    leaf["seq"],
                    leaf["record_id"],
                    leaf["department"],
                    leaf["version"],
                    leaf["status"],
                    leaf["prev_record_hash"],
                    leaf["issued_at"],
                    leaf["record_hash"],
                    leaf["leaf_hash"],
                ),
            )
            conn.commit()
        return leaf

    def list_entries(
        self,
        offset: int = 0,
        limit: int = 1000,
        department: str | None = None,
    ) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if department is None:
                rows = conn.execute(
                    "SELECT * FROM public_log ORDER BY seq ASC LIMIT ? OFFSET ?",
                    (limit, offset),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT * FROM public_log
                    WHERE department = ?
                    ORDER BY seq ASC LIMIT ? OFFSET ?
                    """,
                    (department, limit, offset),
                ).fetchall()
        return [self._row_to_leaf(r) for r in rows]

    def get_entry(self, seq: int) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM public_log WHERE seq = ?",
                (seq,),
            ).fetchone()
        return self._row_to_leaf(row) if row is not None else None

    def get_by_record(self, record_id: str, version: int) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM public_log WHERE record_id = ? AND version = ?",
                (record_id, version),
            ).fetchone()
        return self._row_to_leaf(row) if row is not None else None

    def reset(self) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM public_log")
            conn.commit()


class CreateRecordRequest(BaseModel):
    record_id: str | None = None
    department: str
    payload: dict[str, Any]
    issued_at: str | None = None
    salt: str | None = None


class CorrectRecordRequest(BaseModel):
    payload: dict[str, Any] | None = None
    status: Literal["active", "superseded", "revoked"] = "active"
    issued_at: str | None = None
    salt: str | None = None


class TamperDemoRequest(BaseModel):
    record_id: str | None = None
    payload: dict[str, Any] | None = None


UI_DIR = Path(__file__).resolve().parent.parent / "verifier" / "ui"


def _compute_merkle_levels(leaf_hashes: list[str]) -> list[list[str]]:
    """Return Merkle tree levels from leaves (index 0) up to the root."""
    if not leaf_hashes:
        return [[EMPTY_ROOT]]
    levels: list[list[str]] = [list(leaf_hashes)]
    current = list(leaf_hashes)
    while len(current) > 1:
        nxt: list[str] = []
        for i in range(0, len(current), 2):
            if i + 1 < len(current):
                nxt.append(hash_node(current[i], current[i + 1]))
            else:
                nxt.append(current[i])
        levels.append(nxt)
        current = nxt
    return levels


class LogServiceState:
    """Holds DeptDB, PublicLogStore, MerkleTree, and Ed25519 SigningKey."""

    def __init__(
        self,
        dept_db_path: str | Path | None = None,
        log_db_path: str | Path | None = None,
    ) -> None:
        self.dept_db = DeptDB(dept_db_path)
        self.log_store = PublicLogStore(log_db_path)
        self.signing_key = self.log_store.get_or_create_signing_key()
        self.departments = {d["id"]: d for d in load_departments_config()}
        self.tree = MerkleTree()
        self._load_or_seed()

    def _load_or_seed(self) -> None:
        entries = self.log_store.list_entries(offset=0, limit=1_000_000)
        if entries:
            self.tree = MerkleTree([e["leaf_hash"] for e in entries])
        elif self.dept_db.count() == 0:
            self.reset_to_seed()

    def append_record(self, record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        stored = self.dept_db.insert_record(record)
        seq = self.tree.size
        record_hash = compute_record_hash(stored["salt"], stored["payload"])
        leaf: dict[str, Any] = {
            "seq": seq,
            "record_id": stored["record_id"],
            "department": stored["department"],
            "version": stored["version"],
            "status": stored["status"],
            "prev_record_hash": stored["prev_record_hash"],
            "issued_at": stored["issued_at"],
            "record_hash": record_hash,
        }
        leaf["leaf_hash"] = compute_leaf_hash(leaf)
        self.log_store.append_leaf(leaf)
        self.tree.append(leaf["leaf_hash"])
        return stored, leaf

    def reset_to_seed(self) -> int:
        self.dept_db.reset()
        self.log_store.reset()
        self.tree = MerkleTree()
        seed_records = generate_seed_records()
        for rec in seed_records:
            self.append_record(rec)
        return len(seed_records)

    def current_checkpoint(self) -> dict[str, Any]:
        return sign_checkpoint(
            self.signing_key,
            LOG_ID,
            self.tree.size,
            self.tree.root,
            _utc_now(),
        )


def create_app(
    dept_db_path: str | Path | None = None,
    log_db_path: str | Path | None = None,
) -> FastAPI:
    """Create and configure the Bharat Trust Log FastAPI application."""
    app = FastAPI(
        title="Bharat Trust Log",
        description="Tamper-evident public Merkle log for government records",
        version="0.1.0",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    state = LogServiceState(dept_db_path=dept_db_path, log_db_path=log_db_path)
    app.state.service = state

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "log_id": LOG_ID,
            "tree_size": state.tree.size,
            "root_hash": state.tree.root,
        }

    @app.post("/dept/records")
    def create_record(req: CreateRecordRequest) -> dict[str, Any]:
        dept = state.departments.get(req.department)
        if dept is None:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown department: {req.department}",
            )

        record_id = req.record_id
        if not record_id:
            prefix = dept["record_prefix"]
            record_id = f"{prefix}-NEW-{secrets.token_hex(3).upper()}"

        if state.dept_db.get_record(record_id, version=1) is not None:
            raise HTTPException(
                status_code=409,
                detail=f"Record {record_id} already exists",
            )

        record = {
            "record_id": record_id,
            "department": req.department,
            "version": 1,
            "status": "active",
            "prev_record_hash": None,
            "issued_at": req.issued_at or _utc_now(),
            "salt": req.salt or secrets.token_hex(16),
            "payload": req.payload,
        }
        stored, leaf = state.append_record(record)
        return {
            "record": stored,
            "leaf": leaf,
            "tree_size": state.tree.size,
        }

    @app.post("/dept/records/{record_id}/correct")
    def correct_record(record_id: str, req: CorrectRecordRequest) -> dict[str, Any]:
        prev = state.dept_db.get_record(record_id)
        if prev is None:
            raise HTTPException(status_code=404, detail=f"Record {record_id} not found")

        prev_leaf = state.log_store.get_by_record(record_id, prev["version"])
        if prev_leaf is None:
            raise HTTPException(
                status_code=404,
                detail=f"Public log entry for {record_id} v{prev['version']} not found",
            )

        new_record = {
            "record_id": record_id,
            "department": prev["department"],
            "version": prev["version"] + 1,
            "status": req.status,
            "prev_record_hash": prev_leaf["leaf_hash"],
            "issued_at": req.issued_at or _utc_now(),
            "salt": req.salt or secrets.token_hex(16),
            "payload": req.payload if req.payload is not None else prev["payload"],
        }
        stored, leaf = state.append_record(new_record)
        return {
            "record": stored,
            "leaf": leaf,
            "tree_size": state.tree.size,
        }

    @app.get("/dept/records/{record_id}")
    def get_record(
        record_id: str,
        version: int | None = Query(default=None, ge=1),
    ) -> dict[str, Any]:
        rec = state.dept_db.get_record(record_id, version=version)
        if rec is None:
            raise HTTPException(status_code=404, detail=f"Record {record_id} not found")
        return rec

    @app.get("/log/entries")
    def list_log_entries(
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=1000, ge=1, le=10000),
        department: str | None = Query(default=None),
    ) -> dict[str, Any]:
        entries = state.log_store.list_entries(
            offset=offset, limit=limit, department=department
        )
        return {
            "tree_size": state.tree.size,
            "entries": entries,
        }

    @app.get("/log/checkpoint")
    def get_checkpoint() -> dict[str, Any]:
        return state.current_checkpoint()

    @app.get("/log/proof/{seq}")
    def get_proof(seq: int) -> dict[str, Any]:
        if seq < 0 or seq >= state.tree.size:
            raise HTTPException(
                status_code=404,
                detail=f"Log entry {seq} out of range (tree_size={state.tree.size})",
            )
        leaf = state.log_store.get_entry(seq)
        if leaf is None:
            raise HTTPException(status_code=404, detail=f"Log entry {seq} not found")

        return {
            "leaf": leaf,
            "leaf_index": seq,
            "tree_size": state.tree.size,
            "inclusion_proof": state.tree.inclusion_proof(seq),
            "checkpoint": state.current_checkpoint(),
        }

    @app.get("/log/consistency")
    def get_consistency(
        from_size: int = Query(..., ge=0),
        to_size: int = Query(..., ge=0),
    ) -> dict[str, Any]:
        if from_size > to_size or to_size > state.tree.size:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Invalid consistency range: from_size={from_size}, "
                    f"to_size={to_size}, tree_size={state.tree.size}"
                ),
            )
        return {
            "from_size": from_size,
            "to_size": to_size,
            "from_root": state.tree.root_at(from_size),
            "to_root": state.tree.root_at(to_size),
            "proof": state.tree.consistency_proof(from_size, to_size),
        }

    @app.post("/demo/reset")
    def demo_reset() -> dict[str, Any]:
        seeded_count = state.reset_to_seed()
        return {
            "status": "reset",
            "tree_size": state.tree.size,
            "records_seeded": seeded_count,
        }

    @app.post("/demo/tamper")
    def demo_tamper(req: TamperDemoRequest | None = None) -> dict[str, Any]:
        target_id = req.record_id if req and req.record_id else None
        if target_id is None:
            entries = state.log_store.list_entries(offset=0, limit=1)
            if not entries:
                raise HTTPException(status_code=404, detail="No records available to tamper")
            target_id = entries[0]["record_id"]

        rec = state.dept_db.get_record(target_id)
        if rec is None:
            raise HTTPException(status_code=404, detail=f"Record {target_id} not found")

        leaf = state.log_store.get_by_record(target_id, rec["version"])
        before_hash = compute_record_hash(rec["salt"], rec["payload"])

        if req and req.payload is not None:
            new_payload = req.payload
        else:
            new_payload = dict(rec["payload"])
            if "owner" in new_payload:
                new_payload["owner"] = "TAMPERED INSIDER"
            elif "applicant" in new_payload:
                new_payload["applicant"] = "TAMPERED INSIDER"
            elif "holder" in new_payload:
                new_payload["holder"] = "TAMPERED INSIDER"
            else:
                new_payload["tampered"] = True

        updated = state.dept_db.tamper_record(
            target_id, version=rec["version"], payload=new_payload
        )
        assert updated is not None
        after_hash = compute_record_hash(updated["salt"], updated["payload"])
        return {
            "status": "tampered",
            "record_id": target_id,
            "seq": leaf["seq"] if leaf else None,
            "before_record_hash": before_hash,
            "after_record_hash": after_hash,
            "record": updated,
        }

    @app.get("/log/tree")
    def get_log_tree() -> dict[str, Any]:
        entries = state.log_store.list_entries(offset=0, limit=10000)
        leaf_hashes = [e["leaf_hash"] for e in entries]
        return {
            "tree_size": state.tree.size,
            "root_hash": state.tree.root,
            "levels": _compute_merkle_levels(leaf_hashes),
            "entries": [
                {
                    "seq": e["seq"],
                    "record_id": e["record_id"],
                    "department": e["department"],
                    "version": e["version"],
                    "status": e["status"],
                }
                for e in entries
            ],
        }

    @app.get("/verify/{record_id}")
    def verify_record(record_id: str) -> dict[str, Any]:
        rec = state.dept_db.get_record(record_id)
        if rec is None:
            raise HTTPException(status_code=404, detail=f"Record {record_id} not found")
        leaf = state.log_store.get_by_record(record_id, rec["version"])
        if leaf is None:
            raise HTTPException(
                status_code=404,
                detail=f"Public log entry for {record_id} v{rec['version']} not found",
            )

        seq = leaf["seq"]
        actual_record_hash = compute_record_hash(rec["salt"], rec["payload"])
        expected_record_hash = leaf["record_hash"]

        temp_leaf = dict(leaf)
        temp_leaf["record_hash"] = actual_record_hash
        actual_leaf_hash = compute_leaf_hash(temp_leaf)
        expected_leaf_hash = leaf["leaf_hash"]

        proof = state.tree.inclusion_proof(seq)
        checkpoint = state.current_checkpoint()

        reasons: list[str] = []
        if actual_record_hash != expected_record_hash:
            reasons.append("Department DB record payload does not match Public Log record_hash")
        if actual_leaf_hash != expected_leaf_hash:
            reasons.append("Computed leaf hash does not match Public Log leaf_hash")
        if not verify_checkpoint(checkpoint):
            reasons.append("Checkpoint Ed25519 signature invalid")
        if not verify_inclusion(
            actual_leaf_hash, seq, state.tree.size, proof, checkpoint["root_hash"]
        ):
            reasons.append("Merkle inclusion proof failed for current department record")

        return {
            "record_id": record_id,
            "seq": seq,
            "verdict": "INTACT" if not reasons else "CHANGED",
            "reasons": reasons,
            "expected_record_hash": expected_record_hash,
            "actual_record_hash": actual_record_hash,
            "expected_leaf_hash": expected_leaf_hash,
            "actual_leaf_hash": actual_leaf_hash,
            "root_hash": checkpoint["root_hash"],
            "tree_size": state.tree.size,
            "record": rec,
            "leaf": leaf,
            "inclusion_proof": proof,
            "checkpoint": checkpoint,
        }

    @app.get("/config/departments")
    def get_departments_config() -> dict[str, Any]:
        return {"departments": list(state.departments.values())}

    @app.post("/arena/attack/{kind}")
    def run_single_arena_attack(kind: str) -> dict[str, Any]:
        import random
        from fastapi.testclient import TestClient
        from monitor.attacks import ATTACK_REGISTRY
        from monitor.watchdog import Watchdog

        if kind not in ATTACK_REGISTRY:
            raise HTTPException(status_code=404, detail=f"Unknown attack type: {kind}")

        sim_app = create_app(dept_db_path=":memory:", log_db_path=":memory:")
        sim_client = TestClient(sim_app)
        wd = Watchdog(client=sim_client, dept_db=sim_app.state.service.dept_db)
        outcome = ATTACK_REGISTRY[kind](sim_app, sim_client, wd, random.Random(42))
        return {
            "attack": kind,
            "caught": outcome.caught,
            "alarm_type": outcome.alert_type,
            "detail": outcome.detail,
        }

    @app.post("/arena/run")
    def run_arena_endpoint(trials: int = 1000, clean_trials: int = 100) -> dict[str, Any]:
        from monitor.arena import run_arena

        bounded_trials = max(6, min(trials, 2000))
        bounded_clean = max(1, min(clean_trials, 500))
        return run_arena(trials=bounded_trials, clean_trials=bounded_clean)

    @app.get("/log/qr/{seq}")
    def get_qr_png(seq: int) -> Response:
        import io
        import qrcode
        from fastapi.responses import Response
        from verifier.qr_gen import encode_compact_receipt

        leaf = state.log_store.get_entry(seq)
        if leaf is None:
            raise HTTPException(status_code=404, detail=f"Sequence {seq} not found")
        receipt = {
            "leaf": leaf,
            "leaf_index": seq,
            "tree_size": state.tree.size,
            "inclusion_proof": state.tree.inclusion_proof(seq),
            "checkpoint": state.current_checkpoint(),
        }
        compact = encode_compact_receipt(receipt)
        img = qrcode.make(compact)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return Response(content=buf.getvalue(), media_type="image/png")

    @app.post("/log/qr/render")
    def render_qr_from_receipt(receipt: dict[str, Any]) -> Response:
        import io
        import qrcode
        from fastapi.responses import Response
        from verifier.qr_gen import encode_compact_receipt

        compact = encode_compact_receipt(receipt)
        img = qrcode.make(compact)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return Response(content=buf.getvalue(), media_type="image/png")

    @app.post("/verify/offline")
    def verify_offline_payload(receipt: dict[str, Any]) -> dict[str, Any]:
        from verifier.cli_verify import verify_receipt_offline

        return verify_receipt_offline(receipt)

    @app.post("/bench/run")
    def run_benchmark_endpoint(records: int = 100_000) -> dict[str, Any]:
        from bench.benchmark import run_benchmark

        bounded = max(100, min(records, 200_000))
        return run_benchmark(n_records=bounded)

    @app.get("/watchdog/status")
    def watchdog_status() -> dict[str, Any]:
        entries = state.log_store.list_entries(offset=0, limit=10000)
        alerts: list[dict[str, Any]] = []
        for leaf in entries:
            rec = state.dept_db.get_record(leaf["record_id"], version=leaf["version"])
            if rec is None:
                alerts.append(
                    {
                        "type": "DELETE",
                        "record_id": leaf["record_id"],
                        "version": leaf["version"],
                        "seq": leaf["seq"],
                        "detail": "Record present in Public Log but missing from Department DB",
                        "expected_hash": leaf["record_hash"],
                        "actual_hash": None,
                    }
                )
                continue
            actual_record_hash = compute_record_hash(rec["salt"], rec["payload"])
            if rec["issued_at"] != leaf["issued_at"]:
                alerts.append(
                    {
                        "type": "BACKDATE",
                        "record_id": leaf["record_id"],
                        "version": leaf["version"],
                        "seq": leaf["seq"],
                        "detail": f"issued_at mismatch ({rec['issued_at']} != {leaf['issued_at']})",
                        "expected_hash": leaf["leaf_hash"],
                        "actual_hash": compute_leaf_hash({**leaf, "issued_at": rec["issued_at"], "record_hash": actual_record_hash}),
                    }
                )
            elif actual_record_hash != leaf["record_hash"]:
                alerts.append(
                    {
                        "type": "EDIT",
                        "record_id": leaf["record_id"],
                        "version": leaf["version"],
                        "seq": leaf["seq"],
                        "detail": "Department DB payload modified after logging",
                        "expected_hash": leaf["record_hash"],
                        "actual_hash": actual_record_hash,
                    }
                )
        return {
            "status": "INTACT" if not alerts else "ALARM",
            "checked_records": len(entries),
            "alert_count": len(alerts),
            "alerts": alerts,
            "timestamp": _utc_now(),
        }

    @app.get("/", include_in_schema=False)
    def serve_ui_root() -> FileResponse:
        return FileResponse(UI_DIR / "index.html")

    if UI_DIR.exists():
        app.mount("/ui", StaticFiles(directory=str(UI_DIR), html=True), name="ui")

    return app


app = create_app()
