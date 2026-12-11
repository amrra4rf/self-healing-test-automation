"""Validate HealFlow messages against JSON schemas in docs/contracts/."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

_DEFAULT_CONTRACTS_DIR = Path(__file__).resolve().parent.parent / "docs" / "contracts"


@dataclass
class ValidationResult:
    """Outcome of validating a payload against a contract schema."""

    valid: bool
    errors: list[str] = field(default_factory=list)


def _matches_type(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    return True


def _validate_node(value: Any, schema: dict[str, Any], path: str, errors: list[str]) -> None:
    expected_type = schema.get("type")
    if isinstance(expected_type, str) and not _matches_type(value, expected_type):
        errors.append(f"{path}: expected {expected_type}, got {type(value).__name__}")
        return

    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value {value!r} not in allowed enum {schema['enum']}")

    if isinstance(value, str):
        min_len = schema.get("minLength")
        if min_len is not None and len(value) < min_len:
            errors.append(f"{path}: string length {len(value)} < minLength {min_len}")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        minimum = schema.get("minimum")
        maximum = schema.get("maximum")
        if minimum is not None and value < minimum:
            errors.append(f"{path}: value {value} < minimum {minimum}")
        if maximum is not None and value > maximum:
            errors.append(f"{path}: value {value} > maximum {maximum}")

    if isinstance(value, dict):
        for req_key in schema.get("required", []):
            if req_key not in value:
                errors.append(f"{path}: missing required field '{req_key}'")
        props = schema.get("properties", {})
        for key, prop_schema in props.items():
            if key in value:
                _validate_node(value[key], prop_schema, f"{path}.{key}", errors)

    if isinstance(value, list):
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for idx, item in enumerate(value):
                _validate_node(item, item_schema, f"{path}[{idx}]", errors)


class ContractValidator:
    """Loads ``*.schema.json`` contracts and validates message payloads."""

    def __init__(self, contracts_dir: str | Path | None = None) -> None:
        self.contracts_dir = Path(contracts_dir) if contracts_dir else _DEFAULT_CONTRACTS_DIR
        self._schemas: dict[str, dict[str, Any]] = {}
        self.reload()

    def reload(self) -> None:
        """Load all ``*.schema.json`` files from ``contracts_dir``."""
        self._schemas.clear()
        if not self.contracts_dir.exists():
            return
        for schema_path in sorted(self.contracts_dir.glob("*.schema.json")):
            name = schema_path.name.removesuffix(".schema.json")
            self._schemas[name] = json.loads(schema_path.read_text(encoding="utf-8"))

    @property
    def available_contracts(self) -> list[str]:
        return sorted(self._schemas.keys())

    def validate(self, contract_name: str, payload: Any) -> ValidationResult:
        """Validate ``payload`` against ``<contract_name>.schema.json``."""
        if contract_name not in self._schemas:
            return ValidationResult(
                valid=False,
                errors=[f"Unknown contract '{contract_name}' in {self.contracts_dir}"],
            )
        errors: list[str] = []
        _validate_node(payload, self._schemas[contract_name], "$", errors)
        return ValidationResult(valid=not errors, errors=errors)
