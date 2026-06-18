"""Reliability utilities for LLM calls.

Provides a simple retry decorator that can be applied to functions that
interact with the OpenRouter API. The decorator retries the wrapped function
up to ``max_attempts`` times with exponential back‑off.
"""

import time
import functools
from typing import Callable, Any


def retry(max_attempts: int = 3, backoff_factor: float = 0.5):
    """
    Decorator to retry a function on exception up to ``max_attempts``.

    Parameters
    ----------
    max_attempts: int
        Number of attempts before giving up.
    backoff_factor: float
        Base back‑off factor in seconds. The actual sleep time is
        ``backoff_factor * (2 ** (attempt - 1))``.
    """
    def decorator(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            while True:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempt += 1
                    if attempt >= max_attempts:
                        # Re‑raise the last exception
                        raise
                    sleep_time = backoff_factor * (2 ** (attempt - 1))
                    time.sleep(sleep_time)
        return wrapper
    return decorator
