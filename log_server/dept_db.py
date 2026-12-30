"""SQLite-backed Department Records database for Bharat Trust Log."""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

DEFAULT_DEPT_DB_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "dept_records.db"
)

_ALLOWED_UPDATE_FIELDS = {
    "department",
    "status",
    "prev_record_hash",
    "issued_at",
    "salt",
    "payload",
}

GRIEVANCE_STATUSES = (
    "Submitted",
    "Under Audit",
    "Legal v2 Issued",
    "Resolved",
)

_ALLOWED_GRIEVANCE_UPDATE_FIELDS = {
    "status",
    "resolution_note",
    "updated_at",
    "expected_hash",
    "actual_hash",
    "seq",
    "checkpoint_root",
}


def get_default_dept_db_path() -> Path:
    env_path = os.environ.get("BHARAT_DEPT_DB")
    if env_path:
        return Path(env_path)
    if os.environ.get("VERCEL"):
        return Path("/tmp/bharat-trust-log/dept_records.db")
    return DEFAULT_DEPT_DB_PATH


class DeptDB:
    """Manages department records stored in SQLite."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path is not None else get_default_dept_db_path()
        self._is_memory = str(self.db_path) == ":memory:"
        self._mem_conn: sqlite3.Connection | None = None
        if not self._is_memory:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    def _connect(self) -> sqlite3.Connection:
        if self._is_memory:
            if self._mem_conn is None:
                self._mem_conn = sqlite3.connect(":memory:", check_same_thread=False)
                self._mem_conn.row_factory = sqlite3.Row
            return self._mem_conn
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        """Create the dept_records and grievances tables if they do not exist."""
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS dept_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    record_id TEXT NOT NULL,
                    department TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    prev_record_hash TEXT,
                    issued_at TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    UNIQUE(record_id, version)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS grievances (
                    ticket_id TEXT PRIMARY KEY,
                    record_id TEXT NOT NULL,
                    department TEXT NOT NULL,
                    citizen_name TEXT NOT NULL,
                    contact TEXT NOT NULL,
                    issue_type TEXT NOT NULL,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL,
                    expected_hash TEXT,
                    actual_hash TEXT,
                    seq INTEGER,
                    checkpoint_root TEXT,
                    nodal_officer TEXT,
                    resolution_note TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "record_id": row["record_id"],
            "department": row["department"],
            "version": row["version"],
            "status": row["status"],
            "prev_record_hash": row["prev_record_hash"],
            "issued_at": row["issued_at"],
            "salt": row["salt"],
            "payload": json.loads(row["payload"]),
        }

    def insert_record(self, record: dict[str, Any]) -> dict[str, Any]:
        """Insert a department record and return the stored dictionary."""
        payload_json = json.dumps(record["payload"], ensure_ascii=False)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO dept_records (
                    record_id, department, version, status,
                    prev_record_hash, issued_at, salt, payload
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["record_id"],
                    record["department"],
                    int(record.get("version", 1)),
                    record.get("status", "active"),
                    record.get("prev_record_hash"),
                    record["issued_at"],
                    record["salt"],
                    payload_json,
                ),
            )
            conn.commit()
        stored = self.get_record(record["record_id"], version=int(record.get("version", 1)))
        assert stored is not None
        return stored

    def get_record(
        self, record_id: str, version: int | None = None
    ) -> dict[str, Any] | None:
        """Fetch a record by record_id (latest version by default, or a specific version)."""
        with self._connect() as conn:
            if version is None:
                row = conn.execute(
                    """
                    SELECT * FROM dept_records
                    WHERE record_id = ?
                    ORDER BY version DESC
                    LIMIT 1
                    """,
                    (record_id,),
                ).fetchone()
            else:
                row = conn.execute(
                    """
                    SELECT * FROM dept_records
                    WHERE record_id = ? AND version = ?
                    """,
                    (record_id, version),
                ).fetchone()
        return self._row_to_dict(row) if row is not None else None

    def get_all_versions(self, record_id: str) -> list[dict[str, Any]]:
        """Return all versions of a given record_id ordered by version ascending."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM dept_records
                WHERE record_id = ?
                ORDER BY version ASC
                """,
                (record_id,),
            ).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def list_records(self, department: str | None = None) -> list[dict[str, Any]]:
        """List all records in insertion order, optionally filtered by department."""
        with self._connect() as conn:
            if department is None:
                rows = conn.execute(
                    "SELECT * FROM dept_records ORDER BY id ASC"
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM dept_records WHERE department = ? ORDER BY id ASC",
                    (department,),
                ).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def update_record(
        self,
        record_id: str,
        version: int | None = None,
        **fields: Any,
    ) -> dict[str, Any] | None:
        """Update fields on an existing record (used for demo/tamper testing).

        If version is None, targets the latest version of record_id.
        """
        invalid = set(fields.keys()) - _ALLOWED_UPDATE_FIELDS
        if invalid:
            raise ValueError(f"Unsupported update fields: {sorted(invalid)}")
        if not fields:
            return self.get_record(record_id, version=version)

        target = self.get_record(record_id, version=version)
        if target is None:
            return None

        target_version = target["version"]
        assignments: list[str] = []
        values: list[Any] = []
        for key, value in fields.items():
            assignments.append(f"{key} = ?")
            if key == "payload":
                values.append(json.dumps(value, ensure_ascii=False))
            else:
                values.append(value)

        values.extend([record_id, target_version])
        with self._connect() as conn:
            conn.execute(
                f"UPDATE dept_records SET {', '.join(assignments)} WHERE record_id = ? AND version = ?",
                tuple(values),
            )
            conn.commit()
        return self.get_record(record_id, version=target_version)

    def tamper_record(
        self,
        record_id: str,
        version: int | None = None,
        **fields: Any,
    ) -> dict[str, Any] | None:
        """Alias for update_record to simulate unauthorized tampering in demos/tests."""
        return self.update_record(record_id, version=version, **fields)

    def delete_record(self, record_id: str, version: int | None = None) -> int:
        """Delete a record (specific version or all versions). Returns rows deleted."""
        with self._connect() as conn:
            if version is None:
                cur = conn.execute(
                    "DELETE FROM dept_records WHERE record_id = ?",
                    (record_id,),
                )
            else:
                cur = conn.execute(
                    "DELETE FROM dept_records WHERE record_id = ? AND version = ?",
                    (record_id, version),
                )
            conn.commit()
            return cur.rowcount

    def count(self) -> int:
        """Return total number of rows in dept_records."""
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM dept_records").fetchone()
        return int(row["cnt"]) if row is not None else 0

    def reset(self) -> None:
        """Delete all records and grievances from the department database."""
        with self._connect() as conn:
            conn.execute("DELETE FROM dept_records")
            conn.execute("DELETE FROM grievances")
            try:
                conn.execute("DELETE FROM sqlite_sequence WHERE name = 'dept_records'")
            except sqlite3.OperationalError:
                pass
            conn.commit()

    @staticmethod
    def _grievance_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "ticket_id": row["ticket_id"],
            "record_id": row["record_id"],
            "department": row["department"],
            "citizen_name": row["citizen_name"],
            "contact": row["contact"],
            "issue_type": row["issue_type"],
            "description": row["description"],
            "status": row["status"],
            "expected_hash": row["expected_hash"],
            "actual_hash": row["actual_hash"],
            "seq": row["seq"],
            "checkpoint_root": row["checkpoint_root"],
            "nodal_officer": row["nodal_officer"],
            "resolution_note": row["resolution_note"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def next_ticket_id(self) -> str:
        """Return the next sequential grievance ticket ID (e.g. GRV-2027-0001)."""
        with self._connect() as conn:
            rows = conn.execute("SELECT ticket_id FROM grievances").fetchall()
        max_num = 0
        for r in rows:
            tid = str(r["ticket_id"])
            parts = tid.rsplit("-", 1)
            if len(parts) == 2 and parts[1].isdigit():
                max_num = max(max_num, int(parts[1]))
        return f"GRV-2027-{max_num + 1:04d}"

    def create_grievance(self, grievance: dict[str, Any]) -> dict[str, Any]:
        """Insert a grievance ticket and return the stored dictionary."""
        ticket_id = grievance.get("ticket_id") or self.next_ticket_id()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO grievances (
                    ticket_id, record_id, department, citizen_name, contact,
                    issue_type, description, status, expected_hash, actual_hash,
                    seq, checkpoint_root, nodal_officer, resolution_note,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket_id,
                    grievance["record_id"],
                    grievance["department"],
                    grievance["citizen_name"],
                    grievance["contact"],
                    grievance["issue_type"],
                    grievance["description"],
                    grievance.get("status", "Submitted"),
                    grievance.get("expected_hash"),
                    grievance.get("actual_hash"),
                    grievance.get("seq"),
                    grievance.get("checkpoint_root"),
                    grievance.get("nodal_officer"),
                    grievance.get("resolution_note", ""),
                    grievance["created_at"],
                    grievance.get("updated_at", grievance["created_at"]),
                ),
            )
            conn.commit()
        stored = self.get_grievance(ticket_id)
        assert stored is not None
        return stored

    def get_grievance(self, ticket_id: str) -> dict[str, Any] | None:
        """Fetch a single grievance ticket by ticket_id."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM grievances WHERE ticket_id = ?",
                (ticket_id,),
            ).fetchone()
        return self._grievance_row_to_dict(row) if row is not None else None

    def list_grievances(
        self,
        record_id: str | None = None,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        """List grievance tickets ordered newest-first, optionally filtered."""
        clauses: list[str] = []
        params: list[Any] = []
        if record_id:
            clauses.append("record_id = ?")
            params.append(record_id)
        if status:
            clauses.append("status = ?")
            params.append(status)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM grievances {where} ORDER BY rowid DESC",
                tuple(params),
            ).fetchall()
        return [self._grievance_row_to_dict(r) for r in rows]

    def grievance_counts(self, record_id: str | None = None) -> dict[str, int]:
        """Return total and per-status grievance counts."""
        counts: dict[str, int] = {"total": 0}
        for s in GRIEVANCE_STATUSES:
            counts[s] = 0
        with self._connect() as conn:
            if record_id:
                rows = conn.execute(
                    "SELECT status, COUNT(*) AS cnt FROM grievances WHERE record_id = ? GROUP BY status",
                    (record_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT status, COUNT(*) AS cnt FROM grievances GROUP BY status"
                ).fetchall()
        for r in rows:
            cnt = int(r["cnt"])
            counts["total"] += cnt
            counts[r["status"]] = cnt
        return counts

    def update_grievance(self, ticket_id: str, **fields: Any) -> dict[str, Any] | None:
        """Update allowed fields on a grievance ticket."""
        invalid = set(fields.keys()) - _ALLOWED_GRIEVANCE_UPDATE_FIELDS
        if invalid:
            raise ValueError(f"Unsupported grievance update fields: {sorted(invalid)}")
        if not fields:
            return self.get_grievance(ticket_id)
        existing = self.get_grievance(ticket_id)
        if existing is None:
            return None
        assignments = [f"{k} = ?" for k in fields]
        values = list(fields.values()) + [ticket_id]
        with self._connect() as conn:
            conn.execute(
                f"UPDATE grievances SET {', '.join(assignments)} WHERE ticket_id = ?",
                tuple(values),
            )
            conn.commit()
        return self.get_grievance(ticket_id)
