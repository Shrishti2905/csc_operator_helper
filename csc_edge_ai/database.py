from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

_DB_PATH = Path(__file__).resolve().parent / "logs.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(_DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            command TEXT NOT NULL,
            document TEXT NOT NULL,
            created_at TEXT NOT NULL,
            synced INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    return conn


def save_log(command: str, document: str) -> int:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO logs (command, document, created_at, synced) VALUES (?, ?, ?, 0)",
            (str(command), str(document), timestamp),
        )
        return int(cur.lastrowid)


def get_unsynced(limit: Optional[int] = None) -> list[tuple[int, str, str, str]]:
    query = "SELECT id, command, document, created_at FROM logs WHERE synced = 0 ORDER BY id ASC"
    params: tuple[object, ...] = ()
    if isinstance(limit, int) and limit > 0:
        query += " LIMIT ?"
        params = (limit,)

    with _connect() as conn:
        cur = conn.execute(query, params)
        return list(cur.fetchall())


def mark_synced(row_id: int) -> None:
    with _connect() as conn:
        conn.execute("UPDATE logs SET synced = 1 WHERE id = ?", (int(row_id),))
