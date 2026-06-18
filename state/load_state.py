"""Load the most recent workflow state from SQLite.
"""

import json
import os
import sqlite3
from typing import Dict, Any, Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "thread_store.db")

def load_state() -> Optional[Dict[str, Any]]:
    """Return the most recent persisted state, or ``None`` if no state exists."""
    if not os.path.exists(DB_PATH):
        return None
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute("SELECT state_json FROM thread_store ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()
    if row:
        return json.loads(row[0])
    return None
