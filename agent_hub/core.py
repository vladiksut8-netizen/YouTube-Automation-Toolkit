"""Validation, deterministic routing, dry-run execution, and audit logging."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROLES = {"research", "implementation", "review", "analysis"}
REQUIRED_FIELDS = {
    "task_id",
    "role",
    "objective",
    "context",
    "constraints",
    "acceptance_criteria",
}
OPTIONAL_FIELDS = {"repository", "source_urls", "depends_on"}
MAX_TASK_BYTES = 64 * 1024


class TaskValidationError(ValueError):
    """Raised when a task does not match the supported task contract."""


def validate_task(task: Any) -> dict[str, Any]:
    """Validate a task object and return a shallow copy.

    Unknown fields are rejected so secrets or executable configuration cannot
    silently become part of the task contract.
    """
    if not isinstance(task, Mapping):
        raise TaskValidationError("Task must be a JSON object.")

    keys = set(task)
    missing = REQUIRED_FIELDS - keys
    unknown = keys - REQUIRED_FIELDS - OPTIONAL_FIELDS
    if missing:
        raise TaskValidationError(
            "Missing required field(s): " + ", ".join(sorted(missing))
        )
    if unknown:
        raise TaskValidationError(
            "Unsupported field(s): " + ", ".join(sorted(unknown))
        )

    for field in ("task_id", "role", "objective", "context"):
        value = task[field]
        if not isinstance(value, str) or not value.strip():
            raise TaskValidationError(f"'{field}' must be a non-empty string.")

    if task["role"] not in ROLES:
        raise TaskValidationError(
            f"Unsupported role '{task['role']}'. Allowed roles: "
            + ", ".join(sorted(ROLES))
        )

    for field in ("constraints", "acceptance_criteria"):
        value = task[field]
        if not isinstance(value, list) or not value:
            raise TaskValidationError(f"'{field}' must be a non-empty list.")
        if any(not isinstance(item, str) or not item.strip() for item in value):
            raise TaskValidationError(
                f"Every item in '{field}' must be a non-empty string."
            )

    if "source_urls" in task:
        urls = task["source_urls"]
        if not isinstance(urls, list) or any(
            not isinstance(url, str) or not url.strip() for url in urls
        ):
            raise TaskValidationError("'source_urls' must be a list of strings.")

    if "depends_on" in task:
        deps = task["depends_on"]
        if not isinstance(deps, list) or any(
            not isinstance(dep, str) or not dep.strip() for dep in deps
        ):
            raise TaskValidationError("'depends_on' must be a list of strings.")

    if "repository" in task and not isinstance(task["repository"], str):
        raise TaskValidationError("'repository' must be a string.")

    return dict(task)


def load_task(path: str | Path) -> dict[str, Any]:
    """Load and validate a bounded UTF-8 JSON task file."""
    task_path = Path(path)
    try:
        with task_path.open("rb") as handle:
            raw = handle.read(MAX_TASK_BYTES + 1)
    except OSError as exc:
        raise TaskValidationError(f"Cannot read task file: {exc}") from exc

    if len(raw) > MAX_TASK_BYTES:
        raise TaskValidationError(
            f"Task file exceeds the {MAX_TASK_BYTES}-byte size limit."
        )

    try:
        parsed = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TaskValidationError(f"Task file is not valid UTF-8 JSON: {exc}") from exc

    return validate_task(parsed)


def plan_task(task: Mapping[str, Any]) -> dict[str, Any]:
    """Return a safe routing plan without calling a model or executing code."""
    validated = validate_task(task)
    return {
        "task_id": validated["task_id"],
        "role": validated["role"],
        "objective": validated["objective"],
        "acceptance_criteria_count": len(validated["acceptance_criteria"]),
        "mode": "local-model" if result.get("provider") else "dry-run",
        "provider": result.get("provider"),
        "action": "simulate_handoff_only",
    }


def run_dry_run(task: Mapping[str, Any]) -> dict[str, Any]:
    """Simulate a worker handoff and return a structured result."""
    validated = validate_task(task)
    return {
        "task_id": validated["task_id"],
        "role": validated["role"],
        "status": "planned",
        "summary": (
            f"Task validated and routed to the '{validated['role']}' role. "
            "No external agent was called."
        ),
        "evidence": ["Local task file validated against the task contract."],
        "proposed_changes": [],
        "tests_run": [],
        "limitations": [
            "Dry-run only: no provider API, network request, or code execution occurred."
        ],
        "follow_up": ["Configure and review a provider adapter in a later milestone."],
        "provider": None,
    }


def append_audit(path: str | Path, result: Mapping[str, Any]) -> None:
    """Append minimal task metadata; never persist task text or credentials."""
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "task_id": result["task_id"],
        "role": result["role"],
        "status": result["status"],
        "mode": "dry-run",
        "provider": None,
    }
    audit_path = Path(path)
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    with audit_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\n")
