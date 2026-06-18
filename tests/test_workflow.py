"""Tests for the workflow orchestration."""

import builtins
from unittest.mock import patch

import pytest

# Import the function under test.
from workflow import run_workflow


@pytest.fixture
def mock_plan():
    """Return a deterministic plan for the workflow."""
    return {
        "plan": [
            {"name": "research"},
            {"name": "audience"},
            {"name": "analysis"},
            {"name": "recommendation"},
        ],
        "prompt": "Test prompt",
    }


def test_workflow_runs_successfully(mock_plan):
    """The workflow should execute all agents in order and return a state
    containing the expected output fields.
    """
    # Mock the planning step to return a known plan.
    with patch("supervisor.planning.create_plan", return_value=mock_plan):
        # Mock the reducer to be a no‑op (avoid extra LLM calls).
        with patch("reducer.reduce_state", side_effect=lambda s, token_limit=3500: s):
            # Mock the OpenRouter client to return a simple string for any model.
            with patch("openrouter_client.invoke", return_value="mocked response"):
                final_state = run_workflow("Any prompt")

    # Verify that the final state contains outputs from each agent.
    expected_keys = [
        "research_output",
        "audience_output",
        "analysis_output",
        "recommendation_output",
        "completed_tasks",
    ]
    for key in expected_keys:
        assert key in final_state, f"{key} missing from final state"
    # The completed_tasks list should contain all agent names.
    assert set(final_state["completed_tasks"]) == {
        "research",
        "audience",
        "analysis",
        "recommendation",
    }
