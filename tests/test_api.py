"""Tests for the FastAPI endpoint."""

from fastapi.testclient import TestClient

from api.main import app


def test_run_endpoint(monkeypatch):
    """The /run endpoint should return the workflow state.

    The actual workflow is mocked to avoid external LLM calls.
    """
    def mock_run_workflow(prompt: str):
        return {"prompt": prompt, "recommendation_output": "mocked recommendation"}

    # Monkeypatch the workflow.run_workflow function used inside the endpoint.
    monkeypatch.setattr("workflow.run_workflow", mock_run_workflow)
    client = TestClient(app)
    response = client.post("/run", json={"prompt": "test prompt"})
    assert response.status_code == 200
    data = response.json()
    assert data["recommendation_output"] == "mocked recommendation"
