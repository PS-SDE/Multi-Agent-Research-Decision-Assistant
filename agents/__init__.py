"""Agents package.

Each agent implements a ``run(state: dict) -> dict`` function that receives the
current LangGraph state, performs an LLM call via ``openrouter_client``, and
returns an updated state dictionary.
"""
