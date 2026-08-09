"""
Simple retry-with-backoff wrapper. Kept dependency-light (no external lib needed
for this basic pattern) but `tenacity` is available in requirements.txt for
more advanced retry policies (jitter, per-exception rules, etc.).
"""
import time
from typing import Callable, TypeVar

from src.core.logging import get_logger

logger = get_logger("retry")
T = TypeVar("T")


def retry_with_backoff(fn: Callable[[], T], max_attempts: int = 3, base_delay: float = 0.5) -> T:
    last_exc: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            if attempt == max_attempts:
                break
            delay = base_delay * (2 ** (attempt - 1))
            logger.warning("retrying_after_failure", attempt=attempt, delay=delay, error=str(exc))
            time.sleep(delay)
    assert last_exc is not None
    raise last_exc
