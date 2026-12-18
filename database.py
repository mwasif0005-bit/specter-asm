import sqlite3
import json
from datetime import datetime

DB_NAME = "recon_history.db"

class ReconDatabase:
    @staticmethod
    def init_db():
        """Creates the recon history table if it doesn't already exist."""
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scan_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                module_name TEXT,
                target TEXT,
                score INTEGER,
                summary TEXT,
                raw_data TEXT
            )
        """)
        conn.commit()
        conn.close()

    @staticmethod
    def save_scan(module_name: str, target: str, score: int, summary: str, raw_data: dict):
        """Saves a completed scan report into the local database."""
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO scan_records (timestamp, module_name, target, score, summary, raw_data)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            module_name,
            target,
            score,
            summary,
            json.dumps(raw_data)
        ))
        conn.commit()
        conn.close()

    @staticmethod
    def get_recent_scans(limit: int = 25) -> list:
        """Fetches the latest scan records from the database."""
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, timestamp, module_name, target, score, summary
            FROM scan_records
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_scan_by_id(record_id: int) -> dict:
        """Retrieves complete details of a specific past scan."""
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT raw_data FROM scan_records WHERE id = ?", (record_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return json.loads(row[0])
        return {}