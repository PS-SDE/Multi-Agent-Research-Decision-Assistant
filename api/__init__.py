"""FastAPI entry point for the Multi‑Agent Research & Decision Assistant.

The package provides a minimal HTTP API that accepts a user prompt, runs the
full LangGraph‑style workflow using the existing supervisor and agent modules,
and returns the final recommendation output (or the full state for debugging).

Only the core functionality required by the roadmap is implemented – the API
exposes a single ``/run`` endpoint that triggers the workflow synchronously.
"""

# The file is intentionally left empty; its presence makes ``api`` a Python
# package so that ``api.main`` can be imported by ``uvicorn``.
