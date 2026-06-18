"""Context reducer for token‑budget management.

The reducer monitors the cumulative token usage of the workflow state and,
when a configured limit is exceeded, it summarises older outputs using the
OpenRouter summarisation model. This helps keep the active context within the
model's token window.
"""

from typing import Dict, Any
from openrouter_client import invoke


def _approx_token_count(text: str) -> int:
    """Approximate token count by assuming 4 characters per token.

    This heuristic works reasonably well for English text and avoids the
    overhead of a full tokenizer.
    """
    return len(text) // 4


def reduce_state(state: Dict[str, Any], token_limit: int = 3500) -> Dict[str, Any]:
    """Reduce the state if the total token count exceeds ``token_limit``.

    The function summarises the oldest large fields (research, audience,
    analysis) using a summarisation prompt. If summarisation fails, the field
    is truncated to a safe length.
    """
    # Compute total token usage across all string values in the state.
    total_tokens = sum(_approx_token_count(str(v)) for v in state.values())
    if total_tokens <= token_limit:
        return state

    # Fields to consider for reduction, ordered by age of generation.
    fields = ["research_output", "audience_output", "analysis_output"]
    # Use the same model as the research agent for summarisation.
    model = "openrouter/mistralai/mistral-7b-instruct"

    for field in fields:
        if field not in state:
            continue
        # Summarise the field content.
        messages = [
            {"role": "system", "content": "You are a summarisation assistant. Produce a concise summary preserving key points."},
            {"role": "user", "content": state[field]},
        ]
        try:
            summary = invoke(model, messages)
            state[field] = summary
        except Exception:
            # Fallback: truncate the content.
            state[field] = state[field][:500] + "... (truncated)"

        # Re‑calculate token usage after each reduction.
        total_tokens = sum(_approx_token_count(str(v)) for v in state.values())
        if total_tokens <= token_limit:
            break

    return state
