"""Audit logging service."""
import sqlite3
from datetime import datetime, timezone
from backend.config import settings

class AuditLogger:
    def __init__(self):
        self.db = settings.audit_db
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    query TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    sources TEXT,
                    confidence REAL
                )
            """)

    def log(self, username: str, query: str, sources: list, confidence: float):
        timestamp = datetime.now(timezone.utc).isoformat()
        with sqlite3.connect(self.db) as conn:
            conn.execute(
                "INSERT INTO audit_log (username, query, timestamp, sources, confidence) VALUES (?,?,?,?,?)",
                (username, query, timestamp, json.dumps(sources), confidence)
            )

import json
audit_logger = AuditLogger()