"""Conflict Resolution Agent.

Reconciles contradictory outputs from the Research and Audience agents.
The agent uses the OpenRouter LLM to produce a single unified summary that
resolves any conflicts between the two sources.
"""

from typing import Dict, Any
import os
import yaml
from openrouter_client import invoke
from reliability import retry


@retry(max_attempts=3)
def _load_model() -> str:
    """Load the model identifier for conflict resolution from ``config.yaml``.

    The roadmap suggests using the same model as the analysis step for conflict
    resolution, so we reuse the ``analysis`` entry.
    """
    cfg_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    return cfg["models"]["analysis"]


@retry(max_attempts=3)
def run(state: Dict[str, Any]) -> Dict[str, Any]:
    """Execute the conflict resolution step.

    Expects ``state`` to contain ``research_output`` and ``audience_output``.
    Returns the state with an added ``conflict_resolution_output`` field.
    """
    model = _load_model()
    research = state.get("research_output", "")
    audience = state.get("audience_output", "")
    messages = [
        {"role": "system", "content": "You are a conflict resolution assistant. Identify contradictions between the research and audience data and produce a single reconciled summary."},
        {"role": "user", "content": f"Research:\n{research}\n\nAudience:\n{audience}"},
    ]
    result = invoke(model, messages)
    state["conflict_resolution_output"] = result
    return state
