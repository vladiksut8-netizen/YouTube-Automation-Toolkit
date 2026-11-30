"""Command-line entry point for the local Agent Hub."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import (
    TaskValidationError,
    append_audit,
    load_task,
    plan_task,
    run_dry_run,
)
from .github_issues import (
    GitHubIssueError,
    fetch_issue_queue,
    fetch_issue_task,
)
from .ollama_adapter import OllamaAdapter, OllamaError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent-hub",
        description="Local-first AI Agent Hub with explicit dry-run and local-model modes.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    for name in ("validate", "plan"):
        command = subparsers.add_parser(name)
        command.add_argument("task_file", type=Path)

    run = subparsers.add_parser("run")
    run.add_argument("task_file", type=Path)
    mode = run.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate routing locally; no network or model calls.",
    )
    mode.add_argument(
        "--ollama",
        action="store_true",
        help="Send the task to a model already running in local Ollama.",
    )
    run.add_argument(
        "--model",
        default="qwen3.5:4b",
        help="Local Ollama model name (used only with --ollama).",
    )
    run.add_argument(
        "--audit",
        type=Path,
        default=Path("agent_hub_audit.jsonl"),
        help="Local JSONL audit file (stores metadata only).",
    )

    fetch_issue = subparsers.add_parser(
        "fetch-issue",
        help="Read one explicitly labeled GitHub issue as a task (GET only).",
    )
    fetch_issue.add_argument("repository", help="GitHub owner/name repository.")
    fetch_issue.add_argument("issue_number", type=int)

    fetch_queue = subparsers.add_parser(
        "fetch-queue",
        help="Read a bounded queue of open GitHub Agent Hub tasks (GET only).",
    )
    fetch_queue.add_argument("repository", help="GitHub owner/name repository.")
    fetch_queue.add_argument("--limit", type=int, default=10)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "fetch-issue":
            output = fetch_issue_task(args.repository, args.issue_number)
        elif args.command == "fetch-queue":
            output = fetch_issue_queue(args.repository, args.limit)
        elif args.command == "fetch-queue":
            output = fetch_issue_queue(args.repository, args.limit)
        else:
            task = load_task(args.task_file)
            if args.command == "validate":
                output = {
                    "valid": True,
                    "task_id": task["task_id"],
                    "role": task["role"],
                }
            elif args.command == "plan":
                output = plan_task(task)
            elif args.command == "run" and args.dry_run:
                output = run_dry_run(task)
                append_audit(args.audit, output)
            else:
                output = OllamaAdapter(args.model).run(task)
                append_audit(args.audit, output)

        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0
    except (TaskValidationError, GitHubIssueError, OllamaError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Error writing audit log: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
