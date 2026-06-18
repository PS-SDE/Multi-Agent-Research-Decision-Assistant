"""Streamlit profiler UI.

This simple UI reads the ``thread_store`` SQLite database (populated by the
FastAPI server after each agent step) and displays a table of timestamps,
completed tasks, and a JSON view of the latest state. In a full implementation
the UI would also render latency charts and token‑usage gauges, but for the
initial version this provides immediate visibility into the workflow.
"""

import os
import json
import sqlite3
import streamlit as st

# Resolve the path to the SQLite DB created by ``state/persist_state.py``.
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "state", "thread_store.db")

st.set_page_config(page_title="Multi‑Agent Profiler", layout="wide")
st.title("Multi‑Agent Workflow Profiler")

if not os.path.exists(DB_PATH):
    st.warning("No telemetry data found. Run the FastAPI server and execute a workflow to generate data.")
    st.stop()

# Connect to the DB and fetch all rows.
conn = sqlite3.connect(DB_PATH)
cur = conn.execute("SELECT id, state_json, timestamp FROM thread_store ORDER BY id ASC")
rows = cur.fetchall()
conn.close()

if not rows:
    st.info("The telemetry database is empty.")
    st.stop()

# Build a DataFrame‑like structure for display.
data = []
for row in rows:
    row_id, state_json, timestamp = row
    try:
        state = json.loads(state_json)
    except Exception:
        state = {}
    completed = state.get("completed_tasks", [])
    data.append({"Step": row_id, "Timestamp": timestamp, "Completed Tasks": ", ".join(completed)})

st.subheader("Execution Timeline")
st.table(data)

# Show the latest state in an expandable JSON viewer.
latest_state = json.loads(rows[-1][1])
with st.expander("Latest Full State (JSON)"):
    st.json(latest_state)
