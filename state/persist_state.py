"""Persist the current workflow state to SQLite.

The function stores a JSON representation of the state in a ``thread_store``
table. It creates the table if it does not exist.
"""

import json
import os
import sqlite3
from datetime import datetime
from typing import Dict, Any

DB_PATH = os.path.join(os.path.dirname(__file__), "thread_store.db")

def _ensure_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS thread_store (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            state_json TEXT NOT NULL,
            timestamp DATETIME NOT NULL
        )
        """
    )
    conn.commit()

def persist_state(state: Dict[str, Any]) -> None:
    conn = sqlite3.connect(DB_PATH)
    _ensure_table(conn)
    json_state = json.dumps(state)
    conn.execute(
        "INSERT INTO thread_store (state_json, timestamp) VALUES (?, ?)",
        (json_state, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()
