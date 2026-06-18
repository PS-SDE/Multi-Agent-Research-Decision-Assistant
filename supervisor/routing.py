"""Dynamic routing logic for the Supervisor.

The ``next_task`` function examines the current workflow state and returns the
fully‑qualified module path of the next agent to execute, or ``None`` when the
plan is complete.
"""

from typing import Dict, Any, List, Optional

def next_task(state: Dict[str, Any]) -> Optional[str]:
    """Determine the next agent to execute.

    ``state`` contains a ``plan`` key that holds the list of task dictionaries
    produced by ``supervisor.planning.create_plan``. Each task has a ``name``
    field that matches an agent module name. The function returns the module
    path (e.g., ``agents.research``) for the first task that has not yet been
    marked as completed, or ``None`` when all tasks are done.

    In addition to the explicit plan, the routing logic now injects a conflict
    resolution step when the analysis output is present but conflict resolution
    has not yet been performed. This ensures US‑005 is always executed.
    """
    # If analysis is done but conflict resolution is missing, run it now.
    if "analysis_output" in state and "conflict_resolution_output" not in state:
        return "agents.conflict_resolution"

    # ``plan`` is a list of task dicts, e.g. [{"name": "research", ...}, ...]
    plan: List[Dict[str, Any]] = state.get("plan", [])
    completed: List[str] = state.get("completed_tasks", [])
    for task in plan:
        name = task.get("name")
        if name and name not in completed:
            return f"agents.{name}"
    return None
