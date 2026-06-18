"""FastAPI entry point for the Multi‑Agent Research & Decision Assistant.

The API provides a single ``/run`` endpoint that accepts a user prompt, executes
the full LangGraph‑style workflow defined in the repository, and returns the
final recommendation output (or the complete state for debugging).

Running the server:
    uvicorn api.main:app --host 0.0.0.0 --port 8000

The implementation deliberately avoids any asynchronous LLM calls – the agents
are synchronous and rely on the ``openrouter_client`` wrapper.  For production
use you may want to run the server behind a process manager and secure the
``OPENROUTER_API_KEY`` environment variable.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from workflow import run_workflow

app = FastAPI(title="Multi‑Agent Research & Decision Assistant API")


class PromptRequest(BaseModel):
    """Request model for the ``/run`` endpoint.

    ``prompt`` – The free‑form business question supplied by the user.
    """

    prompt: str


@app.post("/run")
def run_endpoint(request: PromptRequest) -> Dict[str, Any]:
    """Execute the full workflow for the supplied ``prompt``.

    The function imports ``run_workflow`` lazily so that tests can monkey‑patch
    ``workflow.run_workflow`` without needing to reload the module.
    """
    try:
        # Import inside the function to allow monkeypatching in tests.
        from workflow import run_workflow
        final_state = run_workflow(request.prompt)
        return final_state
    except Exception as exc:  # pragma: no cover – generic error handling
        raise HTTPException(status_code=500, detail=str(exc))
