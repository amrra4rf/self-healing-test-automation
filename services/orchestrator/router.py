"""MindRouter: routes messages between HealFlow modules using routes.yaml."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import yaml

from mind.message_log import MessageLog
from mind.retry_policy import RetryPolicy, execute_with_retry
from mind.stand_ins import DEFAULT_STAND_INS
from mind.validator import ContractValidator

_DEFAULT_ROUTES_PATH = Path(__file__).resolve().parent / "routes.yaml"


@dataclass
class RouteMatch:
    """A matched route entry from ``routes.yaml``."""

    message_type: str
    target: str
    output_type: str
    contract: str | None = None


class MindRouter:
    """Central orchestrator that validates, routes, retries, and logs messages."""

    def __init__(
        self,
        *,
        routes_path: str | Path | None = None,
        validator: ContractValidator | None = None,
        message_log: MessageLog | None = None,
        retry_policy: RetryPolicy | None = None,
        handlers: dict[str, Callable[[Any], Any]] | None = None,
        stand_ins: dict[str, Callable[[Any], Any]] | None = None,
    ) -> None:
        self.routes_path = Path(routes_path) if routes_path else _DEFAULT_ROUTES_PATH
        self.validator = validator or ContractValidator()
        self.message_log = message_log or MessageLog()
        self.retry_policy = retry_policy or RetryPolicy()
        self.handlers: dict[str, Callable[[Any], Any]] = dict(handlers or {})
        self.stand_ins: dict[str, Callable[[Any], Any]] = dict(DEFAULT_STAND_INS)
        if stand_ins:
            self.stand_ins.update(stand_ins)
        self._routes = self._load_routes()

    def _load_routes(self) -> list[dict[str, Any]]:
        data = yaml.safe_load(self.routes_path.read_text(encoding="utf-8")) or {}
        return list(data.get("routes", []))

    def register_handler(self, target: str, fn: Callable[[Any], Any]) -> None:
        """Register a live module handler for a target name in ``routes.yaml``."""
        self.handlers[target] = fn

##loops through each route in route.yaml and tell tells u the right route and target to go 
    def resolve_route(self, message_type: str, payload: Any) -> RouteMatch | None:
        """Find the first route matching ``message_type`` and any ``when`` conditions."""
        for entry in self._routes:
            if entry.get("message_type") != message_type:
                continue
            conditions = entry.get("when")
            if conditions:
                if not isinstance(payload, dict):
                    continue
                if any(payload.get(k) != v for k, v in conditions.items()):
                    continue
            return RouteMatch(
                message_type=message_type,
                target=entry["target"],
                output_type=entry["output_type"],
                contract=entry.get("contract"),
            )
        return None

    def dispatch(
        self,
        message_type: str,
        payload: Any,
        *,
        source: str = "caller",
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        """Validate ``payload``, route to the matching target, and return the result."""
        active_trace = trace_id or uuid.uuid4().hex[:12]
        route = self.resolve_route(message_type, payload)
        ## if this route is invalid 
        if route is None:
            self.message_log.record(
                trace_id=active_trace,
                source=source,
                target="unrouted",
                message_type=message_type,
                payload=payload,
                valid=False,
                error=f"No matching route for message_type='{message_type}'",
            )
            raise ValueError(f"No matching route for message_type='{message_type}'")
        ## if 
        if route.contract:
            validation = self.validator.validate(route.contract, payload)
            if not validation.valid:
                error_msg = "; ".join(validation.errors)
                self.message_log.record(
                    trace_id=active_trace,
                    source=source,
                    target=route.target,
                    message_type=message_type,
                    payload=payload,
                    valid=False,
                    error=error_msg,
                )
                raise ValueError(f"Contract '{route.contract}' failed: {error_msg}")

        used_stand_in = False
        handler = self.handlers.get(route.target)
        if handler is None:
            used_stand_in = True
            handler = self.stand_ins.get(route.target)
        if handler is None:
            raise LookupError(f"No handler or stand-in registered for '{route.target}'")

        try:
            output = execute_with_retry(handler, payload, policy=self.retry_policy)
        except Exception as exc:
            if not used_stand_in and self.retry_policy.use_stand_in_on_failure:
                fallback = self.stand_ins.get(route.target)
                if fallback is not None:
                    used_stand_in = True
                    output = fallback(payload)
                else:
                    raise
            else:
                self.message_log.record(
                    trace_id=active_trace,
                    source=source,
                    target=route.target,
                    message_type=message_type,
                    payload=payload,
                    valid=False,
                    error=str(exc),
                )
                raise

        self.message_log.record(
            trace_id=active_trace,
            source=source,
            target=route.target,
            message_type=message_type,
            payload=payload,
            valid=True,
            used_stand_in=used_stand_in,
        )
        return {
            "trace_id": active_trace,
            "target": route.target,
            "output_type": route.output_type,
            "used_stand_in": used_stand_in,
            "output": output,
        }

    def run_pipeline(self, srs_file: dict[str, Any], *, trace_id: str | None = None) -> dict[str, Any]:
        """ 
            Analyze an SRS file and pause for workbook review and user approval.
            After the user approves the returned workbook, dispatch it separately as
           ``approved_srs_excel`` so it can be passed to the script generator and runner.
        """
        active_trace = trace_id or uuid.uuid4().hex[:12]
        review_step = self.dispatch(
            "srs_file", srs_file, source="srs_input", trace_id=active_trace
        )
        return {
            "trace_id": active_trace,
            "review": review_step["output"],
            "approval_required": True,
        }
