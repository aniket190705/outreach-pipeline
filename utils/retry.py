"""
utils/retry.py — Exponential backoff retry decorator.
Wraps any function that makes API calls. On failure, waits
and retries up to MAX_RETRIES times before giving up.
"""

import time
import functools
import requests
from utils import logger
import config


def with_retry(func):
    """
    Decorator: retries the wrapped function up to config.MAX_RETRIES times
    on RequestException or HTTP 429/5xx errors, with exponential backoff.
    Returns None if all retries are exhausted.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        last_exc = None
        for attempt in range(1, config.MAX_RETRIES + 1):
            try:
                return func(*args, **kwargs)
            except requests.exceptions.HTTPError as e:
                code = e.response.status_code if e.response is not None else 0
                # Only retry on rate-limit or server errors
                if code == 429 or code >= 500:
                    wait = 2 ** attempt  # 2s, 4s, 8s
                    logger.warn(f"  HTTP {code} on attempt {attempt}/{config.MAX_RETRIES} — retrying in {wait}s...")
                    time.sleep(wait)
                    last_exc = e
                else:
                    raise  # Don't retry 4xx client errors (except 429)
            except requests.exceptions.RequestException as e:
                wait = 2 ** attempt
                logger.warn(f"  Network error on attempt {attempt}/{config.MAX_RETRIES} — retrying in {wait}s...")
                time.sleep(wait)
                last_exc = e

        logger.error(f"  All {config.MAX_RETRIES} retries exhausted: {last_exc}")
        return None

    return wrapper
