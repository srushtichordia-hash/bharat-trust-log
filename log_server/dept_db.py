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
        """Create the dept_records table if it does not exist."""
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
        """Delete all records from dept_records."""
        with self._connect() as conn:
            conn.execute("DELETE FROM dept_records")
            try:
                conn.execute("DELETE FROM sqlite_sequence WHERE name = 'dept_records'")
            except sqlite3.OperationalError:
                pass
            conn.commit()
