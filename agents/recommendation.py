"""Recommendation Agent.

Synthesises the final recommendation report from prior agent outputs.
"""

from typing import Dict, Any
import os
import yaml
from openrouter_client import invoke

def _load_model() -> str:
    cfg_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    return cfg["models"]["recommendation"]

def run(state: Dict[str, Any]) -> Dict[str, Any]:
    """Execute the recommendation step.

    Expects ``state`` to contain ``research_output``, ``audience_output`` and
    ``analysis_output``. Returns the state with an added ``recommendation_output``.
    """
    model = _load_model()
    research = state.get("research_output", "")
    audience = state.get("audience_output", "")
    analysis = state.get("analysis_output", "")
    messages = [
        {"role": "system", "content": "You are a senior strategist. Produce an executive summary, supporting evidence, risk factors, and actionable recommendations based on the provided data."},
        {"role": "user", "content": f"Research:\n{research}\n\nAudience:\n{audience}\n\nAnalysis:\n{analysis}"},
    ]
    result = invoke(model, messages)
    state["recommendation_output"] = result
    return state
