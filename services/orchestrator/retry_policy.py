"""Retry, timeout, and fallback execution policy for Mind handlers."""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from dataclasses import dataclass
from typing import Any, Callable, TypeVar

T = TypeVar("T")


@dataclass
class RetryPolicy:
    """Configuration for retrying a module call before falling back."""

    max_attempts: int = 2
    base_delay_sec: float = 0.05
    timeout_sec: float = 30.0
    use_stand_in_on_failure: bool = True


def execute_with_retry(
    fn: Callable[..., T],
    *args: Any,
    policy: RetryPolicy | None = None,
    **kwargs: Any,
) -> T:
    """Run ``fn(*args, **kwargs)`` with bounded retries and timeout."""
    active_policy = policy or RetryPolicy()
    last_error: Exception | None = None

    for attempt in range(1, max(1, active_policy.max_attempts) + 1):
        try:
            with ThreadPoolExecutor(max_workers=1) as pool:
                future = pool.submit(fn, *args, **kwargs)
                return future.result(timeout=active_policy.timeout_sec)
        except FuturesTimeoutError as exc:
            last_error = TimeoutError(
                f"Handler timed out after {active_policy.timeout_sec}s (attempt {attempt})"
            )
            last_error.__cause__ = exc
        except Exception as exc:  # noqa: BLE001
            last_error = exc

        if attempt < active_policy.max_attempts and active_policy.base_delay_sec > 0:
            time.sleep(active_policy.base_delay_sec * attempt)

    assert last_error is not None
    raise last_error
