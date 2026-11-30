import json
import tempfile
import unittest
from pathlib import Path

from agent_hub.core import (
    TaskValidationError,
    append_audit,
    load_task,
    plan_task,
    run_dry_run,
    validate_task,
)

VALID_TASK = {
    "task_id": "test-001",
    "role": "research",
    "objective": "Research a topic.",
    "context": "Small test context.",
    "constraints": ["Do not modify files."],
    "acceptance_criteria": ["Return source links."],
}


class AgentHubCoreTests(unittest.TestCase):
    def test_valid_task_routes_to_one_role(self):
        plan = plan_task(VALID_TASK)
        self.assertEqual(plan["role"], "research")
        self.assertEqual(plan["action"], "simulate_handoff_only")
        self.assertIsNone(plan["provider"])

    def test_unknown_role_is_rejected(self):
        task = dict(VALID_TASK, role="unlisted")
        with self.assertRaises(TaskValidationError):
            validate_task(task)

    def test_missing_field_is_rejected(self):
        task = dict(VALID_TASK)
        del task["objective"]
        with self.assertRaisesRegex(TaskValidationError, "objective"):
            validate_task(task)

    def test_unknown_field_is_rejected(self):
        task = dict(VALID_TASK, api_key="do-not-accept")
        with self.assertRaisesRegex(TaskValidationError, "Unsupported field"):
            validate_task(task)

    def test_empty_acceptance_criteria_is_rejected(self):
        task = dict(VALID_TASK, acceptance_criteria=[])
        with self.assertRaises(TaskValidationError):
            validate_task(task)

    def test_load_task_rejects_invalid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "task.json"
            path.write_text("{bad json", encoding="utf-8")
            with self.assertRaises(TaskValidationError):
                load_task(path)

    def test_load_task_rejects_oversized_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "task.json"
            path.write_bytes(b" " * (64 * 1024 + 1))
            with self.assertRaisesRegex(TaskValidationError, "exceeds"):
                load_task(path)

    def test_dry_run_never_claims_provider_execution(self):
        result = run_dry_run(VALID_TASK)
        self.assertEqual(result["status"], "planned")
        self.assertIsNone(result["provider"])
        self.assertIn("No external agent", result["summary"])

    def test_audit_contains_metadata_not_task_text(self):
        task = dict(VALID_TASK, objective="private marker: do-not-log")
        result = run_dry_run(task)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "audit.jsonl"
            append_audit(path, result)
            line = path.read_text(encoding="utf-8").strip()
        event = json.loads(line)
        self.assertEqual(event["task_id"], "test-001")
        self.assertNotIn("do-not-log", line)
        self.assertNotIn("objective", event)


if __name__ == "__main__":
    unittest.main()
