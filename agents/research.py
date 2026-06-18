"""Research Agent.

Queries OpenRouter for market research data based on the current prompt.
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
    return cfg["models"]["research"]

@retry(max_attempts=3)
def run(state: Dict[str, Any]) -> Dict[str, Any]:
    """Execute the research step.

    Expects ``state`` to contain a ``prompt`` key with the user query.
    Returns the state with an added ``research_output`` field.
    """
    model = _load_model()
    messages = [
        {"role": "system", "content": "You are a market research assistant. Provide concise, data‑driven insights."},
        {"role": "user", "content": state.get("prompt", "")},
    ]
    result = invoke(model, messages)
    state["research_output"] = result
    # Reduce state if token usage exceeds limit
    state = reduce_state(state)
    return state
