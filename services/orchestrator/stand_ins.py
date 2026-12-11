"""Deterministic stand-in (fallback) handlers for every HealFlow module.

These allow the Test Engineer to run and verify the full Mind pipeline even when
teammate modules (AI 1, AI 2, AI 3, or live browser services) are unavailable.
"""

from __future__ import annotations

from typing import Any, Callable

from srs.analyzer import analyze_srs_document
from srs.export_excel import export_to_excel


def stand_in_srs_analyzer(payload: dict[str, Any]) -> dict[str, Any]:
    """Run the current file-based SRS analyzer and export its review workbook."""
    source_path = payload.get("path") or payload.get("file_path")
    if not source_path:
        raise ValueError("SRS analyzer input must include 'path' or 'file_path'.")
    analysis = analyze_srs_document(
        source_path,
        model=payload.get("model"),
        use_llm=payload.get("use_llm", True),
    )
    workbook_path = export_to_excel(
        analysis["requirements"],
        analysis["test_cases"],
        payload.get("output_path", "output/srs_review.xlsx"),
    )
    return {
        **analysis,
        "excel_path": str(workbook_path),
        "approval_required": True,
    }


def stand_in_test_designer(requirement: dict[str, Any]) -> list[dict[str, Any]]:
    req_id = requirement["id"]
    tc_num = req_id.split("-")[-1] if "-" in req_id else "01"
    return [
        {
            "id": f"TC-{tc_num}",
            "requirement_id": req_id,
            "title": f"Verify {requirement['title']}",
            "preconditions": ["Application is running and reachable."],
            "steps": [
                "Open the target page.",
                f"Perform the action described in {req_id}.",
                "Observe the resulting page state.",
            ],
            "expected_result": requirement["acceptance_criteria"][0],
        }
    ]


def stand_in_script_generator_and_runner(payload: Any) -> dict[str, Any]:
    """Fallback accepting a file, prompt, approved workbook, or test-case dict and returning a run_result."""
    if isinstance(payload, dict) and "id" in payload:
        tc_id = str(payload["id"])
        title = str(payload.get("title", "test_case"))
        slug = "".join(ch.lower() if ch.isalnum() else "_" for ch in title).strip("_")
        slug = "_".join(part for part in slug.split("_") if part)[:32]
        script_path = f"tests/generated/{tc_id}_{slug}.py"
    else:
        tc_id = "TC-01"
        script_path = "tests/generated/TC-01_stand_in.py"

    return {
        "test_case_id": tc_id,
        "script_path": script_path,
        "status": "PASSED",
        "duration_ms": 120.0,
        "source": "stand_in",
    }


def stand_in_repair(run_result: dict[str, Any]) -> dict[str, Any]:
    return {
        "test_case_id": run_result["test_case_id"],
        "healed": False,
        "strategy": "none",
        "confidence": 0.0,
        "reason": "Stand-in repair does not modify scripts.",
    }


def stand_in_root_cause(run_result: dict[str, Any]) -> dict[str, Any]:
    return {
        "test_case_id": run_result["test_case_id"],
        "category": "application_bug",
        "summary": run_result.get("error_message", "Assertion failed during test run."),
    }


def stand_in_visual_flaky(run_result: dict[str, Any]) -> dict[str, Any]:
    return {
        "test_case_id": run_result["test_case_id"],
        "visual_ok": True,
        "flaky_score": 0.0,
        "label": "stable",
    }


DEFAULT_STAND_INS: dict[str, Callable[[Any], Any]] = {
    "srs.analyzer": stand_in_srs_analyzer,
    "test_designer": stand_in_test_designer,
    "services.script_generator_and_runner": stand_in_script_generator_and_runner,
    "repair": stand_in_repair,
    "root_cause": stand_in_root_cause,
    "visual_flaky": stand_in_visual_flaky,
}