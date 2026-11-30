import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from agent_hub.__main__ import main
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

    def test_non_object_task_is_rejected(self):
        with self.assertRaises(TaskValidationError):
            validate_task(["not", "an", "object"])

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

    def test_non_string_constraint_is_rejected(self):
        task = dict(VALID_TASK, constraints=["valid", 123])
        with self.assertRaises(TaskValidationError):
            validate_task(task)

    def test_malformed_source_urls_are_rejected(self):
        task = dict(VALID_TASK, source_urls="https://example.com")
        with self.assertRaises(TaskValidationError):
            validate_task(task)

    def test_non_string_repository_is_rejected(self):
        task = dict(VALID_TASK, repository={"name": "repo"})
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

    def test_cli_validate_command(self):
        with tempfile.TemporaryDirectory() as directory:
            task_path = Path(directory) / "task.json"
            task_path.write_text(json.dumps(VALID_TASK), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                exit_code = main(["validate", str(task_path)])
        self.assertEqual(exit_code, 0)
        self.assertTrue(json.loads(output.getvalue())["valid"])

    def test_cli_run_requires_explicit_dry_run(self):
        with tempfile.TemporaryDirectory() as directory:
            task_path = Path(directory) / "task.json"
            task_path.write_text(json.dumps(VALID_TASK), encoding="utf-8")
            with self.assertRaises(SystemExit) as raised:
                main(["run", str(task_path)])
        self.assertEqual(raised.exception.code, 2)

    def test_cli_dry_run_writes_audit(self):
        with tempfile.TemporaryDirectory() as directory:
            task_path = Path(directory) / "task.json"
            audit_path = Path(directory) / "audit.jsonl"
            task_path.write_text(json.dumps(VALID_TASK), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                exit_code = main([
                    "run", str(task_path), "--dry-run", "--audit", str(audit_path)
                ])
            self.assertEqual(exit_code, 0)
            self.assertTrue(audit_path.exists())
            event = json.loads(audit_path.read_text(encoding="utf-8").strip())
            self.assertEqual(event["mode"], "dry-run")
            self.assertIsNone(event["provider"])


if __name__ == "__main__":
    unittest.main()
