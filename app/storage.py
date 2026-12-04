import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List


class ReliabilityStorage:
    def __init__(self, db_path: str = "data/reliability.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS attempt_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    attempt_num INTEGER NOT NULL,
                    passed INTEGER NOT NULL,
                    latency_ms REAL NOT NULL,
                    issues_json TEXT NOT NULL,
                    output_preview TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def log_attempt(
        self,
        request_id: str,
        attempt_num: int,
        passed: bool,
        latency_ms: float,
        issues: List[str],
        output_text: str,
    ) -> None:
        preview = (output_text or "").strip().replace("\n", " ")[:300]
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO attempt_logs (
                    request_id, attempt_num, passed, latency_ms, issues_json, output_preview
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    request_id,
                    attempt_num,
                    1 if passed else 0,
                    round(latency_ms, 2),
                    json.dumps(issues, ensure_ascii=False),
                    preview,
                ),
            )
            conn.commit()

    def get_summary(self) -> Dict[str, Any]:
        with self._connect() as conn:
            total_attempts = conn.execute(
                "SELECT COUNT(*) FROM attempt_logs"
            ).fetchone()[0]
            passed_attempts = conn.execute(
                "SELECT COUNT(*) FROM attempt_logs WHERE passed = 1"
            ).fetchone()[0]
            avg_latency = conn.execute(
                "SELECT COALESCE(AVG(latency_ms), 0) FROM attempt_logs"
            ).fetchone()[0]

        pass_rate = (
            round((passed_attempts / total_attempts) * 100, 2)
            if total_attempts > 0
            else 0.0
        )
        return {
            "total_attempts": total_attempts,
            "passed_attempts": passed_attempts,
            "pass_rate_percent": pass_rate,
            "avg_latency_ms": round(avg_latency, 2),
        }
