"""Structured audit log of every message routed through Mind."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class MessageRecord:
    """Single message hop recorded by the orchestrator."""

    trace_id: str
    source: str
    target: str
    message_type: str
    payload: Any
    valid: bool
    used_stand_in: bool = False
    error: str | None = None
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MessageLog:
    """Keeps message records in memory and optionally writes JSONL to disk."""

    def __init__(self, log_path: str | Path | None = None) -> None:
        self.log_path = Path(log_path) if log_path else None
        self.records: list[MessageRecord] = []

    def record(
        self,
        *,
        trace_id: str,
        source: str,
        target: str,
        message_type: str,
        payload: Any,
        valid: bool,
        used_stand_in: bool = False,
        error: str | None = None,
    ) -> MessageRecord:
        entry = MessageRecord(
            trace_id=trace_id,
            source=source,
            target=target,
            message_type=message_type,
            payload=payload,
            valid=valid,
            used_stand_in=used_stand_in,
            error=error,
        )
        self.records.append(entry)
        if self.log_path is not None:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(asdict(entry), default=str) + "\n")
        return entry

    def for_trace(self, trace_id: str) -> list[MessageRecord]:
        return [item for item in self.records if item.trace_id == trace_id]
