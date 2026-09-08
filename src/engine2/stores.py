"""Local-only audit and replay stores for Engine 2."""

import json
import os
import sqlite3
from threading import RLock
from typing import Dict, Optional

from .messages import AuditEvent, ReplayRecord


class InMemoryAuditStore:
    def __init__(self, *, fail_writes: bool = False):
        self.fail_writes = fail_writes
        self._events: Dict[str, AuditEvent] = {}
        self._lock = RLock()

    def append(self, event: AuditEvent) -> None:
        if self.fail_writes:
            raise OSError("audit persistence failed")
        with self._lock:
            if event.event_id in self._events:
                raise ValueError("duplicate audit event")
            self._events[event.event_id] = event

    def get(self, event_id: str) -> Optional[AuditEvent]:
        with self._lock:
            return self._events.get(event_id)


class InMemoryReplayStore:
    def __init__(self):
        self._records: Dict[str, ReplayRecord] = {}
        self._lock = RLock()

    def put(self, record: ReplayRecord) -> None:
        with self._lock:
            self._records[record.audit_event.event_id] = record

    def get(self, event_id: str) -> Optional[ReplayRecord]:
        with self._lock:
            return self._records.get(event_id)


class SQLiteEvidenceStore:
    """Append-only local persistence implementing both audit and replay ports."""

    def __init__(self, path: str):
        self.path = os.path.abspath(path)
        directory = os.path.dirname(self.path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        self._lock = RLock()
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS engine2_audit_events (
                event_id TEXT PRIMARY KEY,
                event_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS engine2_replay_records (
                event_id TEXT PRIMARY KEY,
                result_json TEXT NOT NULL,
                evidence_manifest_sha256 TEXT NOT NULL,
                FOREIGN KEY(event_id) REFERENCES engine2_audit_events(event_id)
            );
            """
        )
        self._conn.commit()

    def append(self, event: AuditEvent) -> None:
        payload = json.dumps(event.to_dict(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        with self._lock:
            try:
                self._conn.execute(
                    "INSERT INTO engine2_audit_events(event_id, event_json) VALUES (?, ?)",
                    (event.event_id, payload),
                )
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise

    def persist(self, record: ReplayRecord) -> None:
        """Atomically append the audit event and its replay evidence."""
        event_json = json.dumps(record.audit_event.to_dict(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        result_json = json.dumps(record.result.to_dict(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        with self._lock:
            try:
                self._conn.execute("BEGIN")
                self._conn.execute(
                    "INSERT INTO engine2_audit_events(event_id, event_json) VALUES (?, ?)",
                    (record.audit_event.event_id, event_json),
                )
                self._conn.execute(
                    "INSERT INTO engine2_replay_records(event_id, result_json, evidence_manifest_sha256) VALUES (?, ?, ?)",
                    (record.audit_event.event_id, result_json, record.evidence_manifest_sha256),
                )
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise

    def put(self, record: ReplayRecord) -> None:
        payload = json.dumps(record.result.to_dict(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        with self._lock:
            try:
                self._conn.execute(
                    "INSERT INTO engine2_replay_records(event_id, result_json, evidence_manifest_sha256) VALUES (?, ?, ?)",
                    (record.audit_event.event_id, payload, record.evidence_manifest_sha256),
                )
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise

    def get(self, event_id: str) -> Optional[ReplayRecord]:
        with self._lock:
            row = self._conn.execute(
                """SELECT a.event_json, r.result_json, r.evidence_manifest_sha256
                   FROM engine2_audit_events a
                   JOIN engine2_replay_records r ON r.event_id = a.event_id
                   WHERE a.event_id = ?""",
                (event_id,),
            ).fetchone()
        if row is None:
            return None
        event = AuditEvent(**json.loads(row[0]))
        from .messages import EngineRetrievalResult

        result = EngineRetrievalResult(**json.loads(row[1]))
        return ReplayRecord(event, result, row[2])

    def get_event(self, event_id: str) -> Optional[AuditEvent]:
        with self._lock:
            row = self._conn.execute(
                "SELECT event_json FROM engine2_audit_events WHERE event_id = ?",
                (event_id,),
            ).fetchone()
        return AuditEvent(**json.loads(row[0])) if row else None

    def close(self) -> None:
        with self._lock:
            self._conn.close()
