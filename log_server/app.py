"""FastAPI Public Log & Department Record server for Bharat Trust Log."""

from __future__ import annotations

import copy
import hashlib
import io
import json
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

import qrcode
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from nacl.signing import SigningKey
from pydantic import BaseModel, Field

from core.merkle import MerkleTree, verify_inclusion
from core.models import EMPTY_ROOT, compute_leaf_hash, compute_record_hash, hash_node
from core.signing import DEFAULT_KEY_ID, generate_keypair, sign_checkpoint, verify_checkpoint
from log_server.dept_db import DeptDB, GRIEVANCE_STATUSES
from log_server.seed import (
    DEFAULT_DEPARTMENTS_CONFIG,
    generate_seed_records,
    load_departments_config,
)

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
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS key_registry (
                    seq_num INTEGER PRIMARY KEY AUTOINCREMENT,
                    key_id TEXT UNIQUE NOT NULL,
                    status TEXT NOT NULL,
                    signing_key_hex TEXT NOT NULL,
                    public_key_hex TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def get_or_create_active_key(self) -> tuple[str, SigningKey]:
        with self._connect() as conn:
            reg_row = conn.execute(
                """
                SELECT key_id, signing_key_hex FROM key_registry
                WHERE status = 'active'
                ORDER BY seq_num DESC
                LIMIT 1
                """
            ).fetchone()
            if reg_row is not None:
                return (
                    reg_row["key_id"],
                    SigningKey(bytes.fromhex(reg_row["signing_key_hex"])),
                )

            legacy_row = conn.execute(
                "SELECT signing_key_hex FROM log_keys WHERE id = 1"
            ).fetchone()
            if legacy_row is not None:
                sk = SigningKey(bytes.fromhex(legacy_row["signing_key_hex"]))
            else:
                sk, _ = generate_keypair()
                conn.execute(
                    "INSERT INTO log_keys (id, signing_key_hex) VALUES (1, ?)",
                    (bytes(sk).hex(),),
                )

            pub_hex = bytes(sk.verify_key).hex()
            conn.execute(
                """
                INSERT INTO key_registry (
                    key_id, status, signing_key_hex, public_key_hex, created_at
                ) VALUES (?, 'active', ?, ?, ?)
                """,
                (DEFAULT_KEY_ID, bytes(sk).hex(), pub_hex, _utc_now()),
            )
            conn.commit()
            return DEFAULT_KEY_ID, sk

    def get_or_create_signing_key(self) -> SigningKey:
        _, sk = self.get_or_create_active_key()
        return sk

    def list_keys(self) -> list[dict[str, Any]]:
        self.get_or_create_active_key()
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT key_id, status, public_key_hex, created_at
                FROM key_registry
                ORDER BY seq_num ASC
                """
            ).fetchall()
        return [
            {
                "key_id": r["key_id"],
                "status": r["status"],
                "public_key_hex": r["public_key_hex"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def rotate_key(self) -> tuple[str, SigningKey]:
        self.get_or_create_active_key()
        with self._connect() as conn:
            rows = conn.execute("SELECT key_id FROM key_registry").fetchall()
            existing_ids = {r["key_id"] for r in rows}
            idx = len(rows) + 1
            new_key_id = f"btl-key-2027-v{idx}"
            while new_key_id in existing_ids:
                idx += 1
                new_key_id = f"btl-key-2027-v{idx}"

            sk, vk = generate_keypair()
            sk_hex = bytes(sk).hex()
            pk_hex = bytes(vk).hex()
            conn.execute(
                "UPDATE key_registry SET status = 'rotated' WHERE status = 'active'"
            )
            conn.execute(
                """
                INSERT INTO key_registry (
                    key_id, status, signing_key_hex, public_key_hex, created_at
                ) VALUES (?, 'active', ?, ?, ?)
                """,
                (new_key_id, sk_hex, pk_hex, _utc_now()),
            )
            conn.execute(
                """
                INSERT INTO log_keys (id, signing_key_hex) VALUES (1, ?)
                ON CONFLICT(id) DO UPDATE SET signing_key_hex = excluded.signing_key_hex
                """,
                (sk_hex,),
            )
            conn.commit()
        return new_key_id, sk

    def reset_keys(self) -> tuple[str, SigningKey]:
        with self._connect() as conn:
            v1_row = conn.execute(
                "SELECT signing_key_hex FROM key_registry WHERE key_id = ?",
                (DEFAULT_KEY_ID,),
            ).fetchone()
            if v1_row is not None:
                sk_hex = v1_row["signing_key_hex"]
                conn.execute(
                    "DELETE FROM key_registry WHERE key_id != ?",
                    (DEFAULT_KEY_ID,),
                )
                conn.execute(
                    "UPDATE key_registry SET status = 'active' WHERE key_id = ?",
                    (DEFAULT_KEY_ID,),
                )
                conn.execute(
                    """
                    INSERT INTO log_keys (id, signing_key_hex) VALUES (1, ?)
                    ON CONFLICT(id) DO UPDATE SET signing_key_hex = excluded.signing_key_hex
                    """,
                    (sk_hex,),
                )
                conn.commit()
                return DEFAULT_KEY_ID, SigningKey(bytes.fromhex(sk_hex))
            conn.execute("DELETE FROM key_registry")
            conn.execute("DELETE FROM log_keys")
            conn.commit()
        return self.get_or_create_active_key()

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

    def list_by_record(self, record_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM public_log WHERE record_id = ? ORDER BY version ASC",
                (record_id,),
            ).fetchall()
        return [self._row_to_leaf(r) for r in rows]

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


class RegisterDepartmentRequest(BaseModel):
    id: str = Field(..., min_length=2)
    name: str = Field(..., min_length=2)
    record_prefix: str = Field(..., min_length=2, max_length=12)
    name_hi: str | None = None
    name_mr: str | None = None
    grievance_officer: str = "Nodal Grievance Officer"
    officer_role: str = "Department Grievance Cell"
    helpline: str = "1800-233-4500"
    escalation_email: str = "grievance@bharattrust.gov.in"
    sla_days: int = Field(default=7, ge=1, le=90)


class CreateGrievanceRequest(BaseModel):
    record_id: str = Field(..., min_length=1)
    citizen_name: str = Field(..., min_length=1)
    contact: str = Field(..., min_length=1)
    issue_type: str = Field(..., min_length=1)
    description: str = ""


class UpdateGrievanceRequest(BaseModel):
    status: Literal["Submitted", "Under Audit", "Legal v2 Issued", "Resolved"] | None = None
    resolution_note: str | None = None
    issue_legal_v2: bool = False


def _load_expandable_departments(
    config_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    path = Path(config_path) if config_path is not None else DEFAULT_DEPARTMENTS_CONFIG
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return list(data.get("expandable_departments", []))


def _deterministic_seed_salt(record_id: str) -> str:
    return hashlib.sha256(f"bharat-trust-log-seed:{record_id}".encode("utf-8")).hexdigest()[:32]


def _extract_nodal_contact(dept_cfg: dict[str, Any] | None) -> dict[str, Any]:
    cfg = dept_cfg or {}
    return {
        "grievance_officer": cfg.get("grievance_officer", "Nodal Grievance Officer"),
        "officer_role": cfg.get("officer_role", "Department Grievance Cell"),
        "helpline": cfg.get("helpline", "1800-233-4500"),
        "escalation_email": cfg.get("escalation_email", "grievance@bharattrust.gov.in"),
        "sla_days": cfg.get("sla_days", 7),
    }


def _expandable_sample_records(dept_id: str, prefix: str) -> list[dict[str, Any]]:
    samples_by_dept: dict[str, list[tuple[str, dict[str, Any]]]] = {
        "ration_pds": [
            ("PUNE", {"card_no": "MH-PDS-411038-01", "head_of_family": "Sunil More", "category": "PHH (Priority Household)", "fps_shop": "FPS-214 Kothrud"}),
            ("MUM", {"card_no": "MH-PDS-400001-02", "head_of_family": "Lata Parab", "category": "AAY (Antyodaya)", "fps_shop": "FPS-089 Dadar"}),
            ("NAG", {"card_no": "MH-PDS-440001-03", "head_of_family": "Imran Sheikh", "category": "PHH (Priority Household)", "fps_shop": "FPS-112 Sitabuldi"}),
            ("NSK", {"card_no": "MH-PDS-422001-04", "head_of_family": "Vandana Pawar", "category": "NPHH", "fps_shop": "FPS-047 Panchavati"}),
        ],
        "property_tax": [
            ("PUNE", {"property_id": "PMC-KOT-8821", "assessee": "Harshad Gokhale", "ward": "Kothrud Ward 11", "annual_tax_inr": 6400}),
            ("MUM", {"property_id": "BMC-AND-4410", "assessee": "Meenakshi Iyer", "ward": "K-West Andheri", "annual_tax_inr": 14200}),
            ("THN", {"property_id": "TMC-GHO-1904", "assessee": "Pravin Salunkhe", "ward": "Ghodbunder Ward 4", "annual_tax_inr": 5150}),
            ("NGP", {"property_id": "NMC-DHA-3307", "assessee": "Shalini Deshmukh", "ward": "Dharampeth Zone 2", "annual_tax_inr": 4800}),
        ],
    }
    rows = samples_by_dept.get(dept_id, [])
    records: list[dict[str, Any]] = []
    for idx, (city, payload) in enumerate(rows, start=1):
        record_id = f"{prefix}-{city}-{idx:04d}"
        records.append(
            {
                "record_id": record_id,
                "department": dept_id,
                "version": 1,
                "status": "active",
                "prev_record_hash": None,
                "issued_at": f"2027-01-16T09:{idx * 5:02d}:00Z",
                "salt": _deterministic_seed_salt(record_id),
                "payload": payload,
            }
        )
    return records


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
        self.active_key_id, self.signing_key = self.log_store.get_or_create_active_key()
        self.departments = {d["id"]: d for d in load_departments_config()}
        self._clean_payload_cache: dict[tuple[str, int], dict[str, Any]] = {}
        self.tree = MerkleTree()
        self._load_or_seed()

    def _load_or_seed(self) -> None:
        entries = self.log_store.list_entries(offset=0, limit=1_000_000)
        if entries:
            self.tree = MerkleTree([e["leaf_hash"] for e in entries])
            for rec in generate_seed_records():
                self._clean_payload_cache[(rec["record_id"], rec["version"])] = copy.deepcopy(
                    rec["payload"]
                )
            for e in entries:
                db_rec = self.dept_db.get_record(e["record_id"], version=e["version"])
                if db_rec is not None:
                    if compute_record_hash(db_rec["salt"], db_rec["payload"]) == e["record_hash"]:
                        self._clean_payload_cache[(e["record_id"], e["version"])] = copy.deepcopy(
                            db_rec["payload"]
                        )
        elif self.dept_db.count() == 0:
            self.reset_to_seed()

    def append_record(self, record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        stored = self.dept_db.insert_record(record)
        self._clean_payload_cache[(stored["record_id"], stored["version"])] = copy.deepcopy(
            stored["payload"]
        )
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
        self.departments = {d["id"]: d for d in load_departments_config()}
        self.dept_db.reset()
        self.log_store.reset()
        self.active_key_id, self.signing_key = self.log_store.reset_keys()
        self._clean_payload_cache.clear()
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
            key_id=self.active_key_id,
        )

    def build_version_history(
        self,
        record_id: str,
        selected_version: int | None = None,
    ) -> tuple[list[dict[str, Any]], str | None]:
        leaves = self.log_store.list_by_record(record_id)
        if not leaves:
            return [], None
        latest_version = max(item["version"] for item in leaves)
        versions: list[dict[str, Any]] = []
        for item in leaves:
            db_rec = self.dept_db.get_record(record_id, version=item["version"])
            raw_status = db_rec["status"] if db_rec is not None else item["status"]
            is_latest = item["version"] == latest_version
            if raw_status == "revoked":
                effective_status = "revoked"
            elif not is_latest:
                effective_status = "superseded"
            else:
                effective_status = raw_status
            versions.append(
                {
                    "version": item["version"],
                    "seq": item["seq"],
                    "status": effective_status,
                    "is_latest": is_latest,
                    "issued_at": item["issued_at"],
                    "record_hash": item["record_hash"],
                    "leaf_hash": item["leaf_hash"],
                    "prev_record_hash": item["prev_record_hash"],
                }
            )

        target_ver = selected_version if selected_version is not None else latest_version
        target_item = next((v for v in versions if v["version"] == target_ver), versions[-1])
        outdated_warning: str | None = None
        if target_item["status"] == "revoked":
            outdated_warning = (
                f"Record {record_id} v{target_ver} has been REVOKED and is no longer valid."
            )
        elif target_ver < latest_version:
            outdated_warning = (
                f"You are viewing v{target_ver} (superseded). "
                f"A newer version v{latest_version} is available."
            )
        return versions, outdated_warning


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

        checkpoint = state.current_checkpoint()
        return {
            "leaf": leaf,
            "leaf_index": seq,
            "tree_size": state.tree.size,
            "snapshot_tree_size": state.tree.size,
            "issued_at": leaf["issued_at"],
            "inclusion_proof": state.tree.inclusion_proof(seq),
            "checkpoint": checkpoint,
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
            elif "holder_name" in new_payload:
                new_payload["holder_name"] = "TAMPERED INSIDER"
            elif "head_of_family" in new_payload:
                new_payload["head_of_family"] = "TAMPERED INSIDER"
            elif "assessee" in new_payload:
                new_payload["assessee"] = "TAMPERED INSIDER"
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
    def verify_record(
        record_id: str,
        version: int | None = Query(default=None, ge=1),
    ) -> dict[str, Any]:
        rec = state.dept_db.get_record(record_id, version=version)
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

        versions, outdated_warning = state.build_version_history(
            record_id, selected_version=rec["version"]
        )
        nodal_contact = _extract_nodal_contact(state.departments.get(rec["department"]))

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
            "versions": versions,
            "outdated_warning": outdated_warning,
            "nodal_contact": nodal_contact,
        }

    @app.get("/records/{record_id}/history")
    def get_record_history(record_id: str) -> dict[str, Any]:
        latest = state.dept_db.get_record(record_id)
        leaves = state.log_store.list_by_record(record_id)
        if latest is None and not leaves:
            raise HTTPException(status_code=404, detail=f"Record {record_id} not found")
        versions, outdated_warning = state.build_version_history(record_id)
        dept_id = latest["department"] if latest is not None else leaves[-1]["department"]
        latest_ver = versions[-1]["version"] if versions else 1
        latest_status = versions[-1]["status"] if versions else (latest["status"] if latest else "unknown")
        return {
            "record_id": record_id,
            "department": dept_id,
            "latest_version": latest_ver,
            "latest_status": latest_status,
            "outdated_warning": outdated_warning,
            "nodal_contact": _extract_nodal_contact(state.departments.get(dept_id)),
            "versions": versions,
        }

    @app.get("/config/departments")
    def get_departments_config() -> dict[str, Any]:
        return {"departments": list(state.departments.values())}

    @app.post("/config/departments/expand")
    def expand_departments() -> dict[str, Any]:
        expandable = _load_expandable_departments()
        added_departments: list[dict[str, Any]] = []
        added_records: list[str] = []
        for dept in expandable:
            dept_id = dept["id"]
            if dept_id not in state.departments:
                state.departments[dept_id] = dept
                added_departments.append(dept)
            for rec in _expandable_sample_records(dept_id, dept["record_prefix"]):
                if state.dept_db.get_record(rec["record_id"], version=1) is None:
                    state.append_record(rec)
                    added_records.append(rec["record_id"])
        return {
            "status": "expanded",
            "departments": list(state.departments.values()),
            "added_departments": added_departments,
            "added_records": added_records,
            "tree_size": state.tree.size,
        }

    @app.post("/config/departments")
    def register_department(req: RegisterDepartmentRequest) -> dict[str, Any]:
        dept_id = req.id.strip()
        if dept_id in state.departments:
            raise HTTPException(status_code=409, detail=f"Department {dept_id} already exists")
        dept_obj = {
            "id": dept_id,
            "name": req.name.strip(),
            "name_hi": (req.name_hi or req.name).strip(),
            "name_mr": (req.name_mr or req.name).strip(),
            "record_prefix": req.record_prefix.strip().upper(),
            "grievance_officer": req.grievance_officer.strip(),
            "officer_role": req.officer_role.strip(),
            "helpline": req.helpline.strip(),
            "escalation_email": req.escalation_email.strip(),
            "sla_days": req.sla_days,
        }
        state.departments[dept_id] = dept_obj
        return {
            "status": "registered",
            "department": dept_obj,
            "departments": list(state.departments.values()),
        }

    @app.post("/grievances")
    def create_grievance(req: CreateGrievanceRequest) -> dict[str, Any]:
        rec = state.dept_db.get_record(req.record_id)
        if rec is None:
            raise HTTPException(status_code=404, detail=f"Record {req.record_id} not found")
        leaf = state.log_store.get_by_record(req.record_id, rec["version"])
        expected_hash = leaf["record_hash"] if leaf is not None else None
        actual_hash = compute_record_hash(rec["salt"], rec["payload"])
        seq = leaf["seq"] if leaf is not None else None
        nodal_officer = _extract_nodal_contact(
            state.departments.get(rec["department"])
        )["grievance_officer"]
        now = _utc_now()
        ticket = state.dept_db.create_grievance(
            {
                "record_id": req.record_id,
                "department": rec["department"],
                "citizen_name": req.citizen_name.strip(),
                "contact": req.contact.strip(),
                "issue_type": req.issue_type.strip(),
                "description": req.description.strip(),
                "status": "Submitted",
                "expected_hash": expected_hash,
                "actual_hash": actual_hash,
                "seq": seq,
                "checkpoint_root": state.tree.root,
                "nodal_officer": nodal_officer,
                "resolution_note": "",
                "created_at": now,
                "updated_at": now,
            }
        )
        return {"ticket": ticket}

    @app.get("/grievances")
    def list_grievances(
        record_id: str | None = Query(default=None),
        status: str | None = Query(default=None),
    ) -> dict[str, Any]:
        rid = record_id.strip() if record_id else None
        st = status.strip() if status else None
        items = state.dept_db.list_grievances(record_id=rid, status=st)
        counts = state.dept_db.grievance_counts(record_id=rid)
        return {"grievances": items, "counts": counts}

    @app.get("/grievances/{ticket_id}")
    def get_grievance(ticket_id: str) -> dict[str, Any]:
        ticket = state.dept_db.get_grievance(ticket_id)
        if ticket is None:
            raise HTTPException(status_code=404, detail=f"Grievance {ticket_id} not found")
        return {"ticket": ticket}

    @app.patch("/grievances/{ticket_id}")
    def update_grievance(ticket_id: str, req: UpdateGrievanceRequest) -> dict[str, Any]:
        ticket = state.dept_db.get_grievance(ticket_id)
        if ticket is None:
            raise HTTPException(status_code=404, detail=f"Grievance {ticket_id} not found")

        issued_record: dict[str, Any] | None = None
        issued_leaf: dict[str, Any] | None = None
        new_status = req.status or ticket["status"]
        new_note = req.resolution_note if req.resolution_note is not None else ticket["resolution_note"]

        if req.issue_legal_v2:
            rec = state.dept_db.get_record(ticket["record_id"])
            if rec is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Record {ticket['record_id']} not found",
                )
            prev_leaf = state.log_store.get_by_record(ticket["record_id"], rec["version"])
            if prev_leaf is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Public log entry for {ticket['record_id']} v{rec['version']} not found",
                )

            actual_hash = compute_record_hash(rec["salt"], rec["payload"])
            was_tampered = (
                actual_hash != prev_leaf["record_hash"]
                or rec["issued_at"] != prev_leaf["issued_at"]
            )
            clean_payload = rec["payload"]
            if was_tampered:
                cached = state._clean_payload_cache.get((rec["record_id"], rec["version"]))
                if cached is not None:
                    clean_payload = copy.deepcopy(cached)
                    state.dept_db.update_record(
                        rec["record_id"],
                        version=rec["version"],
                        payload=clean_payload,
                        issued_at=prev_leaf["issued_at"],
                    )

            if was_tampered or ticket["status"] not in ("Legal v2 Issued", "Resolved"):
                v2_record = {
                    "record_id": rec["record_id"],
                    "department": rec["department"],
                    "version": rec["version"] + 1,
                    "status": "active",
                    "prev_record_hash": prev_leaf["leaf_hash"],
                    "issued_at": _utc_now(),
                    "salt": secrets.token_hex(16),
                    "payload": clean_payload,
                }
                issued_record, issued_leaf = state.append_record(v2_record)
                if req.resolution_note is None:
                    new_note = (
                        f"Legal v{issued_record['version']} issued (seq #{issued_leaf['seq']}) "
                        f"chained to prev_record_hash {prev_leaf['leaf_hash'][:12]}..."
                    )

            if req.status is None:
                new_status = "Legal v2 Issued"

        updated = state.dept_db.update_grievance(
            ticket_id,
            status=new_status,
            resolution_note=new_note,
            updated_at=_utc_now(),
        )
        return {
            "ticket": updated,
            "issued_record": issued_record,
            "issued_leaf": issued_leaf,
            "tree_size": state.tree.size,
        }

    @app.get("/log/keys")
    def get_log_keys() -> dict[str, Any]:
        return {
            "active_key_id": state.active_key_id,
            "keys": state.log_store.list_keys(),
        }

    @app.post("/log/keys/rotate")
    def rotate_log_key() -> dict[str, Any]:
        new_key_id, new_sk = state.log_store.rotate_key()
        state.active_key_id = new_key_id
        state.signing_key = new_sk
        checkpoint = state.current_checkpoint()
        return {
            "active_key_id": state.active_key_id,
            "keys": state.log_store.list_keys(),
            "checkpoint": checkpoint,
        }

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
        from verifier.qr_gen import encode_compact_receipt

        leaf = state.log_store.get_entry(seq)
        if leaf is None:
            raise HTTPException(status_code=404, detail=f"Sequence {seq} not found")
        checkpoint = state.current_checkpoint()
        receipt = {
            "leaf": leaf,
            "leaf_index": seq,
            "tree_size": state.tree.size,
            "inclusion_proof": state.tree.inclusion_proof(seq),
            "checkpoint": checkpoint,
        }
        compact = encode_compact_receipt(receipt)
        img = qrcode.make(compact)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        headers = {
            "X-Snapshot-Tree-Size": str(state.tree.size),
            "X-Checkpoint-Timestamp": str(checkpoint.get("timestamp", "")),
            "X-Issued-At": str(leaf.get("issued_at", "")),
            "X-Key-Id": str(checkpoint.get("key_id", state.active_key_id)),
        }
        return Response(content=buf.getvalue(), media_type="image/png", headers=headers)

    @app.post("/log/qr/render")
    def render_qr_from_receipt(receipt: dict[str, Any]) -> Response:
        from verifier.qr_gen import encode_compact_receipt

        compact = encode_compact_receipt(receipt)
        img = qrcode.make(compact)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return Response(content=buf.getvalue(), media_type="image/png")

    @app.post("/verify/offline")
    def verify_offline_payload(receipt: dict[str, Any]) -> dict[str, Any]:
        from verifier.cli_verify import verify_receipt_offline
        from verifier.qr_gen import decode_compact_receipt

        result = verify_receipt_offline(receipt)
        checkpoint_ts: str | None = None
        checkpoint_tree_size: int | None = None
        issued_at: str | None = None
        key_id: str | None = None
        try:
            decoded = decode_compact_receipt(receipt)
            cp = decoded.get("checkpoint") if isinstance(decoded, dict) else None
            lf = decoded.get("leaf") if isinstance(decoded, dict) else None
            if isinstance(cp, dict):
                checkpoint_ts = cp.get("timestamp")
                checkpoint_tree_size = cp.get("tree_size")
                key_id = cp.get("key_id")
            if isinstance(lf, dict):
                issued_at = lf.get("issued_at")
        except (KeyError, TypeError, ValueError):
            pass
        result["checkpoint_timestamp"] = checkpoint_ts
        result["checkpoint_tree_size"] = checkpoint_tree_size
        result["snapshot_tree_size"] = result.get("tree_size") or checkpoint_tree_size
        result["issued_at"] = issued_at
        if key_id is not None:
            result["key_id"] = key_id
        return result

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
