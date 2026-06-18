"""Audience Agent.

Generates audience personas and segment metrics using OpenRouter.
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
    return cfg["models"]["audience"]

@retry(max_attempts=3)
def run(state: Dict[str, Any]) -> Dict[str, Any]:
    """Execute the audience step.

    Returns the state with an added ``audience_output`` field and applies
    token‑budget reduction if necessary.
    """
    model = _load_model()
    messages = [
        {"role": "system", "content": "You are an audience analysis assistant. Produce a short list of key audience segments with metrics."},
        {"role": "user", "content": state.get("prompt", "")},
    ]
    result = invoke(model, messages)
    state["audience_output"] = result
    # Reduce state if token usage exceeds limit
    state = reduce_state(state)
    return state
