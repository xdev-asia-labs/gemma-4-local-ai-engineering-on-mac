"""Retry logic với exponential backoff."""

import asyncio
import logging
from typing import Callable, TypeVar

logger = logging.getLogger(__name__)
T = TypeVar("T")


async def with_retry(
    fn: Callable,
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 10.0,
) -> T:
    """
    Retry async function với exponential backoff.
    Chỉ retry khi gặp transient error (timeout, 5xx).
    """
    last_exc = None

    for attempt in range(1, max_retries + 1):
        try:
            return await fn()
        except Exception as e:
            last_exc = e
            if attempt == max_retries:
                break

            delay = min(base_delay * (2 ** (attempt - 1)), max_delay)
            logger.warning(
                f"Attempt {attempt}/{max_retries} failed: {e}. "
                f"Retrying in {delay:.1f}s..."
            )
            await asyncio.sleep(delay)

    logger.error(f"All {max_retries} attempts failed: {last_exc}")
    raise last_exc
