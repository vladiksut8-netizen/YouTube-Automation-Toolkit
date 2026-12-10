import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from agent_hub.__main__ import main
from agent_hub.github_issues import (
    GitHubIssueError,
    fetch_issue_queue,
    fetch_issue_task,
    issue_to_task,
)
from agent_hub.ollama_adapter import (
    LOCAL_CHAT_URL,
    OllamaAdapter,
    OllamaError,
)
from unittest.mock import Mock, patch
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


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self, size=-1):
        return self.payload[:size]


VALID_ISSUE = {
    "number": 42,
    "state": "open",
    "title": "Research a competitor channel",
    "body": "## Context\nCompare public upload patterns.\n\n## Acceptance criteria\n- Include source URLs.\n- Separate facts from interpretation.",
    "html_url": "https://github.com/example/project/issues/42",
    "labels": [
        {"name": "agent-task"},
        {"name": "role:research"},
    ],
}


class GitHubIssueIntakeTests(unittest.TestCase):
    def test_issue_converts_to_validated_task(self):
        task = issue_to_task(VALID_ISSUE, "example/project")
        self.assertEqual(task["task_id"], "example/project#42")
        self.assertEqual(task["role"], "research")
        self.assertEqual(len(task["acceptance_criteria"]), 2)
        self.assertIn("untrusted data", task["constraints"][0])

    def test_issue_without_agent_label_is_rejected(self):
        issue = dict(VALID_ISSUE, labels=[{"name": "role:research"}])
        with self.assertRaises(GitHubIssueError):
            issue_to_task(issue, "example/project")

    def test_issue_with_multiple_roles_is_rejected(self):
        issue = dict(
            VALID_ISSUE,
            labels=[
                {"name": "agent-task"},
                {"name": "role:research"},
                {"name": "role:review"},
            ],
        )
        with self.assertRaises(GitHubIssueError):
            issue_to_task(issue, "example/project")

    def test_pull_request_payload_is_rejected(self):
        issue = dict(VALID_ISSUE, pull_request={"url": "https://api.github.com/..."})
        with self.assertRaises(GitHubIssueError):
            issue_to_task(issue, "example/project")

    def test_missing_acceptance_criteria_is_rejected(self):
        issue = dict(VALID_ISSUE, body="Just a description.")
        with self.assertRaises(GitHubIssueError):
            issue_to_task(issue, "example/project")

    def test_issue_url_must_use_exact_github_host(self):
        issue = dict(
            VALID_ISSUE,
            html_url="https://github.com.attacker.invalid/example/project/issues/42",
        )
        with self.assertRaises(GitHubIssueError):
            issue_to_task(issue, "example/project")

    def test_issue_url_must_match_repository_and_number(self):
        issue = dict(
            VALID_ISSUE,
            html_url="https://github.com/other/repository/issues/999",
        )
        with self.assertRaises(GitHubIssueError):
            issue_to_task(issue, "example/project")

    def test_issue_url_allows_case_insensitive_repository_path(self):
        issue = dict(
            VALID_ISSUE,
            html_url="https://github.com/Example/Project/issues/42",
        )
        task = issue_to_task(issue, "example/project")
        self.assertEqual(task["task_id"], "example/project#42")

    def test_invalid_repository_is_rejected_before_network(self):
        with patch("agent_hub.github_issues.urllib.request.build_opener") as build_opener:
            with self.assertRaises(GitHubIssueError):
                fetch_issue_task("../not-a-repository", 42)
            build_opener.assert_not_called()

    def test_redirect_handler_rejects_redirects(self):
        import urllib.request
        from agent_hub.github_issues import _NoRedirect

        request = urllib.request.Request("https://api.github.com/repos/example/project/issues/42")
        handler = _NoRedirect()
        redirected = handler.redirect_request(
            request,
            response=None,
            code=302,
            message="Found",
            headers={},
            new_url="https://attacker.invalid/collect",
        )
        self.assertIsNone(redirected)

    def test_fetch_uses_get_and_returns_task(self):
        import json

        payload = json.dumps(VALID_ISSUE).encode("utf-8")
        opener = FakeOpener(FakeResponse(payload))
        with patch(
            "agent_hub.github_issues.urllib.request.build_opener",
            return_value=opener,
        ) as build_opener:
            task = fetch_issue_task("example/project", 42, token="test-token")
        import urllib.request
        from agent_hub.github_issues import _NoRedirect
        handlers = build_opener.call_args.args
        self.assertTrue(any(
            isinstance(handler, urllib.request.ProxyHandler) and handler.proxies == {}
            for handler in handlers
        ))
        self.assertTrue(any(isinstance(handler, _NoRedirect) for handler in handlers))
        request = opener.request
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
        self.assertEqual(task["task_id"], "example/project#42")

    def test_invalid_token_is_rejected_before_network(self):
        with patch("agent_hub.github_issues.urllib.request.build_opener") as build_opener:
            with self.assertRaises(GitHubIssueError):
                fetch_issue_task("example/project", 42, token="bad\ntoken")
            build_opener.assert_not_called()

    def test_queue_skips_pull_requests_and_returns_labeled_tasks(self):
        import json

        pull_request = {"pull_request": {"url": "https://api.github.com/..." }}
        payload = json.dumps([VALID_ISSUE, pull_request]).encode("utf-8")
        opener = FakeOpener(FakeResponse(payload))
        with patch(
            "agent_hub.github_issues.urllib.request.build_opener",
            return_value=opener,
        ):
            tasks = fetch_issue_queue("example/project", limit=5)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["task_id"], "example/project#42")
        request = opener.request
        self.assertEqual(request.get_method(), "GET")
        self.assertIn("per_page=5", request.full_url)

    def test_queue_limit_is_bounded_before_network(self):
        with patch("agent_hub.github_issues.urllib.request.build_opener") as build_opener:
            with self.assertRaises(GitHubIssueError):
                fetch_issue_queue("example/project", limit=51)
            build_opener.assert_not_called()

    def test_cli_fetch_issue_calls_read_only_loader(self):
        task = {"task_id": "example/project#42", "role": "research"}
        output = io.StringIO()
        with patch("agent_hub.__main__.fetch_issue_task", return_value=task) as fetch:
            with contextlib.redirect_stdout(output):
                exit_code = main(["fetch-issue", "example/project", "42"])
        self.assertEqual(exit_code, 0)
        fetch.assert_called_once_with("example/project", 42)
        self.assertEqual(json.loads(output.getvalue()), task)

    def test_cli_fetch_queue_calls_bounded_loader(self):
        tasks = [{"task_id": "example/project#42", "role": "research"}]
        output = io.StringIO()
        with patch("agent_hub.__main__.fetch_issue_queue", return_value=tasks) as fetch:
            with contextlib.redirect_stdout(output):
                exit_code = main(["fetch-queue", "example/project", "--limit", "3"])
        self.assertEqual(exit_code, 0)
        fetch.assert_called_once_with("example/project", 3)
        self.assertEqual(json.loads(output.getvalue()), tasks)

    def test_http_error_does_not_expose_token(self):
        import urllib.error

        opener = FakeOpener(None)
        opener.open = Mock(side_effect=urllib.error.HTTPError(
            "https://api.github.com/", 401, "unauthorized", {}, None
        ))
        with patch(
            "agent_hub.github_issues.urllib.request.build_opener",
            return_value=opener,
        ):
            with self.assertRaises(GitHubIssueError) as raised:
                fetch_issue_task("example/project", 42, token="secret-token")
        self.assertNotIn("secret-token", str(raised.exception))


OLLAMA_RESULT = {
    "task_id": "test-001",
    "role": "research",
    "status": "completed",
    "summary": "Completed a bounded local test task.",
    "evidence": ["Only the supplied task context was used."],
    "proposed_changes": [],
    "tests_run": [],
    "limitations": ["No external research was performed."],
    "follow_up": [],
    "provider": "ollama:qwen3.5:4b",
}


class FakeOpener:
    def __init__(self, response):
        self.response = response
        self.request = None
        self.timeout = None

    def open(self, request, timeout=None):
        self.request = request
        self.timeout = timeout
        return self.response


class OllamaAdapterTests(unittest.TestCase):
    def test_local_adapter_posts_only_to_loopback_and_validates_result(self):
        import json

        envelope = {"message": {"content": json.dumps(OLLAMA_RESULT)}}
        response = FakeResponse(json.dumps(envelope).encode("utf-8"))
        opener = FakeOpener(response)
        with patch(
            "agent_hub.ollama_adapter.urllib.request.build_opener",
            return_value=opener,
        ) as build_opener:
            result = OllamaAdapter("qwen3.5:4b").run(VALID_TASK)

        import urllib.request
        from agent_hub.ollama_adapter import _NoRedirect

        handlers = build_opener.call_args.args
        self.assertTrue(any(
            isinstance(handler, urllib.request.ProxyHandler)
            and handler.proxies == {}
            for handler in handlers
        ))
        self.assertTrue(any(isinstance(handler, _NoRedirect) for handler in handlers))
        self.assertEqual(opener.request.full_url, LOCAL_CHAT_URL)
        self.assertEqual(opener.request.get_method(), "POST")
        self.assertEqual(opener.timeout, 120)
        request_body = json.loads(opener.request.data.decode("utf-8"))
        self.assertEqual(request_body["model"], "qwen3.5:4b")
        self.assertEqual(request_body["format"], "json")
        self.assertFalse(request_body["stream"])
        self.assertNotIn("tools", request_body)
        self.assertEqual(result["provider"], "ollama:qwen3.5:4b")
        self.assertEqual(result["status"], "completed")

    def test_invalid_model_name_is_rejected(self):
        with self.assertRaises(OllamaError):
            OllamaAdapter("../remote-host/model")

    def test_model_result_cannot_change_assigned_task_identity(self):
        altered = dict(OLLAMA_RESULT, task_id="other-task")
        with self.assertRaises(OllamaError):
            from agent_hub.ollama_adapter import validate_result
            validate_result(altered, VALID_TASK, "qwen3.5:4b")

    def test_unhashable_status_is_rejected_cleanly(self):
        altered = dict(OLLAMA_RESULT, status=["completed"])
        with self.assertRaises(OllamaError):
            from agent_hub.ollama_adapter import validate_result
            validate_result(altered, VALID_TASK, "qwen3.5:4b")

    def test_cli_ollama_requires_explicit_mode_and_uses_adapter(self):
        task = {"task_id": "test-001", "role": "research"}
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as directory:
            task_path = Path(directory) / "task.json"
            task_path.write_text(json.dumps(VALID_TASK), encoding="utf-8")
            with patch("agent_hub.__main__.OllamaAdapter") as adapter_class:
                adapter_class.return_value.run.return_value = OLLAMA_RESULT
                with contextlib.redirect_stdout(output):
                    exit_code = main([
                        "run", str(task_path), "--ollama", "--model", "qwen3.5:4b"
                    ])
        self.assertEqual(exit_code, 0)
        adapter_class.assert_called_once_with("qwen3.5:4b")
        self.assertEqual(json.loads(output.getvalue()), OLLAMA_RESULT)


if __name__ == "__main__":
    unittest.main()
