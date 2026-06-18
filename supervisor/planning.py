"""Planning utilities for the Supervisor.

The ``create_plan`` function transforms a free‑form user prompt into a structured
JSON plan that enumerates sub‑tasks for each agent. The plan is stored in the
workflow ``state`` under the ``plan`` key.
"""

from typing import Dict, Any
import json
import os
import yaml
from openrouter_client import invoke

def _load_model() -> str:
    """Load the default planning model from ``config.yaml``.

    The roadmap suggests using the same model as the research agents for
    planning; this function reads the configuration file and returns the model
    identifier.
    """
    cfg_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    # Use the research model as a generic LLM for planning.
    return cfg["models"]["research"]

def create_plan(prompt: str) -> Dict[str, Any]:
    """Generate a JSON plan from the user prompt.

    The LLM is prompted to return a JSON array of tasks, each with a ``name``
    (matching one of the agent modules: ``research``, ``audience``, ``analysis``,
    ``recommendation``) and a short ``description``. The function attempts to
    parse the LLM output; if parsing fails it extracts a JSON code block.
    """
    model = _load_model()
    system_msg = (
        "You are a planning assistant. Convert the user request into a JSON "
        "array of tasks. Each task must have a \"name\" (one of: research, "
        "audience, analysis, recommendation) and a brief \"description\". "
        "Preserve the logical order of execution."
    )
    messages = [
        {"role": "system", "content": system_msg},
        {"role": "user", "content": prompt},
    ]
    raw = invoke(model, messages)
    try:
        plan = json.loads(raw)
    except json.JSONDecodeError:
        # Attempt to extract a JSON code block.
        import re
        match = re.search(r"```json\n(.*?)\n```", raw, re.DOTALL)
        if match:
            plan = json.loads(match.group(1))
        else:
            raise ValueError("Failed to parse planning JSON from LLM output")
    return {"plan": plan, "prompt": prompt}
