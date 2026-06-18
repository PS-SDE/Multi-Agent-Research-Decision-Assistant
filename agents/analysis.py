"""Analysis Agent.

Compares research and audience outputs, computes scores, and adds analysis to the state.
"""

from typing import Dict, Any
import os
import yaml
from openrouter_client import invoke
from reliability import retry
from reducer import reduce_state

def _load_model() -> str:
    cfg_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    return cfg["models"]["analysis"]

@retry(max_attempts=3)
def run(state: Dict[str, Any]) -> Dict[str, Any]:
    """Execute the analysis step.

    Expects ``state`` to contain ``research_output`` and ``audience_output``.
    Returns the state with an added ``analysis_output`` field and applies token‑budget reduction.
    """
    model = _load_model()
    research = state.get("research_output", "")
    audience = state.get("audience_output", "")
    messages = [
        {"role": "system", "content": "You are an analysis assistant. Compare the research and audience data and provide a concise evaluation with scores."},
        {"role": "user", "content": f"Research:\n{research}\n\nAudience:\n{audience}"},
    ]
    result = invoke(model, messages)
    state["analysis_output"] = result
    # Reduce state if token usage exceeds limit
    state = reduce_state(state)
    return state
