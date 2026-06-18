"""Thin wrapper around OpenRouter API.

Provides a simple ``invoke`` function that sends a list of messages to the
specified model and returns the generated content. Handles basic error
reporting and respects a simple rate‑limit (60 requests per minute).
"""

import os
import time
import threading
from typing import List, Dict
import requests

_lock = threading.Lock()
_last_request_timestamp = 0.0
_REQUEST_INTERVAL = 1.0  # seconds (≈ 60 req/min)

def _rate_limit() -> None:
    """Simple token‑bucket style rate limiter.

    Blocks the calling thread until enough time has passed since the previous
    request.
    """
    global _last_request_timestamp
    with _lock:
        now = time.time()
        elapsed = now - _last_request_timestamp
        if elapsed < _REQUEST_INTERVAL:
            time.sleep(_REQUEST_INTERVAL - elapsed)
        _last_request_timestamp = time.time()


def invoke(model: str, messages: List[Dict[str, str]], temperature: float = 0.2) -> str:
    """Call the OpenRouter API and return the generated content.

    Parameters
    ----------
    model: str
        Model identifier from ``config.yaml``.
    messages: List[Dict[str, str]]
        Chat messages in OpenAI format.
    temperature: float, optional
        Sampling temperature (default 0.2 for deterministic output).

    Returns
    -------
    str
        The generated content from the model.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY environment variable not set")

    _rate_limit()

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        json=payload,
        headers=headers,
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    # OpenRouter mirrors OpenAI's response format.
    return data["choices"][0]["message"]["content"]
