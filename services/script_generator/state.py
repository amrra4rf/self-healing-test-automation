
from typing import TypedDict, Any


class State(TypedDict):
    test_case: str
    report: dict | None
    error: str | None
    retry_decision: bool | None
    retry_count: int

