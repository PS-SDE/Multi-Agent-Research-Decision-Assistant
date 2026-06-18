"""Workflow orchestration for the Multi‑Agent Research & Decision Assistant.

The ``run_workflow`` function is the core driver used by the FastAPI endpoint
and can also be invoked directly from a Python script.  It performs the
following steps:

1. Initialise the workflow ``state`` with the user ``prompt``.
2. Generate a plan using ``supervisor.planning.create_plan``.
3. Persist the initial state.
4. Repeatedly ask ``supervisor.routing.next_task`` for the next agent module
   to execute, import that module dynamically, run its ``run`` function, mark
   the task as completed, and persist the updated state.
5. Return the final state dictionary.

All agents are synchronous and rely on the ``openrouter_client`` wrapper for
LLM calls.  The function is deliberately simple – error handling is performed
by propagating exceptions to the caller (the FastAPI endpoint converts them to
HTTP 500 responses).
"""

from __future__ import annotations

import importlib
from typing import Dict, Any

from supervisor.planning import create_plan
from supervisor.routing import next_task
from state.persist_state import persist_state


def run_workflow(prompt: str) -> Dict[str, Any]:
    """Execute the full multi‑agent workflow for ``prompt``.

    Parameters
    ----------
    prompt: str
        The free‑form business question supplied by the user.

    Returns
    -------
    dict
        The final workflow state, containing all intermediate outputs and the
        ``recommendation_output`` produced by the final agent.
    """
    # Initialise the state with the prompt and an empty list of completed tasks.
    state: Dict[str, Any] = {"prompt": prompt, "completed_tasks": []}

    # Step 1: create a structured plan from the prompt.
    plan_dict = create_plan(prompt)
    # ``create_plan`` returns a dict with keys ``plan`` and ``prompt`` – merge it.
    state.update(plan_dict)

    # Persist the initial state before any agent runs.
    persist_state(state)

    # Main execution loop – keep asking the router for the next task.
    while True:
        module_path = next_task(state)
        if not module_path:
            # No further tasks – the workflow is complete.
            break

        # Dynamically import the agent module (e.g., ``agents.research``).
        module = importlib.import_module(module_path)
        if not hasattr(module, "run"):
            raise RuntimeError(f"Agent module {module_path} does not expose a run() function")

        # Execute the agent and obtain the updated state.
        state = module.run(state)  # type: ignore[arg-type]

        # Record the completed task name (the module name after the last dot).
        task_name = module_path.split(".")[-1]
        completed = state.setdefault("completed_tasks", [])
        if task_name not in completed:
            completed.append(task_name)

        # Persist after each step so that the workflow can be resumed on crash.
        persist_state(state)

    return state
