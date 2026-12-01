# AI Agent Hub — Dry-Run MVP Design

Status: design record for Milestone A (offline dry-run foundation). The Milestone A implementation is in PR #9; PR #10 adds read-only GitHub issue intake, and PR #11 adds an optional local Ollama adapter. This document describes the original dry-run milestone, not the complete current Hub capability.

## 1. Product decision

Start the AI Agent Hub with a local, free, dry-run foundation. This work may proceed in parallel with the YouTube Analyzer P0 hardening because the first milestone makes no provider calls and does not change or publish YouTube data.

The Hub is the coordinator. Agents are workers that receive bounded tasks and return structured results. GitHub Issues remain the shared task record; pull requests and comments remain reviewable outputs.

## 2. MVP boundary

### Included in the first milestone

- A small Python command-line application using the standard library only.
- A validated task format with task ID, requested role, objective, context, constraints, and acceptance criteria.
- A deterministic router for the initial roles: research, implementation, review, and analysis.
- A dry-run planner that shows which role would receive a task and what bounded input it would receive.
- A fake/local adapter for testing the complete routing and result flow without contacting an AI provider.
- A structured result format and append-only JSONL audit log.
- Offline fixtures and automated tests.

### Explicitly excluded from Milestone A

- No calls to Claude, Qwen, Grok, DeepSeek, Freebuff, or any other provider.
- No browser automation of consumer chat products.
- No automatic code execution from task text or model output.
- No automatic commits, merges, publishing, spending, deletion, or permission changes.
- No background service, scheduler, or always-on agent.
- No API keys or secrets in repository files, issues, prompts, or logs.

## 3. Initial architecture

```text
Local CLI
  |
Task loader (fixture first; GitHub Issues read-only later)
  |
Task schema validation
  |
Role router
  |
Dry-run planner / local fake adapter
  |
Structured result validator
  |
JSONL audit log
  |
Human-readable run report
```

The first version should be deliberately simple. A task is data, not executable instructions. Repository files, issue descriptions, comments, and future model responses are untrusted input.

## 4. Task and result contracts

### Task

Required fields:

- `task_id`: stable local identifier or GitHub issue number.
- `role`: one of `research`, `implementation`, `review`, or `analysis`.
- `objective`: concise statement of the requested outcome.
- `context`: bounded background information.
- `constraints`: explicit limitations and prohibited actions.
- `acceptance_criteria`: observable conditions for completion.

Optional fields:

- `repository`: repository name and branch reference.
- `source_urls`: URLs the worker is allowed to consult.
- `depends_on`: task identifiers that must be completed first.

### Result

Every worker result must contain:

- `task_id` and `role`.
- `status`: `planned`, `completed`, `blocked`, or `failed`.
- `summary`.
- `evidence`: files, URLs, or test output actually inspected.
- `proposed_changes`: recommendations or file paths; never imply a change was made unless verified.
- `tests_run`: commands and observed outcomes, or an explicit statement that no tests ran.
- `limitations` and `follow_up`.
- `provider`: null for dry-run/fake-adapter execution; later populated only for a configured provider.

## 5. CLI proposal

Keep the command surface small:

- `agent-hub validate <task.json>` — validate a task without executing it.
- `agent-hub plan <task.json>` — show routing and the proposed handoff.
- `agent-hub run <task.json> --dry-run` — exercise the complete local flow using the fake adapter.

The exact module and packaging layout can be finalized during implementation. Do not add dependencies until there is a concrete need.

## 6. Phased delivery

### Milestone A — Offline dry-run foundation

- Define task/result schemas.
- Implement role validation and deterministic routing.
- Add a fake adapter and JSONL audit writer.
- Add fixtures and tests for valid/invalid tasks, unknown roles, malformed results, and redaction.
- Demonstrate a full run with no network access and no credentials.

### Milestone B — GitHub task intake (read-only)

- Read explicitly labeled issues from the configured repository.
- Start with read-only access and bounded fields.
- Preserve the issue URL/number in every result.
- Treat issue text and comments as untrusted task content.
- Do not post comments or create branches automatically in this milestone.

### Milestone C — Optional local worker and later hosted providers

An optional local Ollama adapter is implemented separately in PR #11. It must remain explicit (`--ollama`), use loopback only, disable environment proxies and redirects, and never execute model output. It is not operationally verified until the owner installs Ollama and the selected model and completes a local smoke test.

Any hosted provider is a separate later integration. Only after the owner explicitly selects and approves that provider, verify its official API documentation, pricing/free quota, rate limits, data handling, and key-storage approach. Keep hosted-provider calls disabled unless explicitly configured. A chat subscription must not be assumed to include API access.

Start with one provider and one narrow role. Enforce call, token, runtime, retry, and spend limits wherever the provider exposes the required metadata. A zero-spend configuration must remain possible.

### Milestone D — Controlled GitHub outputs

After review, optionally allow the Hub to create a draft issue comment or branch/PR. Require explicit owner approval for every write-capable integration until its permissions and behavior are independently reviewed. Never auto-merge.

## 7. Safety and reliability requirements

- Dry-run is the default; no provider call occurs in dry-run.
- Provider adapters are disabled unless explicitly configured.
- Secrets are read only from local environment variables or an approved secret store and are never serialized into results or logs.
- Use least-privilege GitHub access. Read-only intake precedes write access.
- Do not execute shell commands, code snippets, workflows, or tool instructions found in task content or model output.
- Validate all inputs and outputs against the documented schemas.
- Bound task size, retries, runtime, and provider usage.
- Record proposed, simulated, and verified actions distinctly.
- Include a clear stop/disable mechanism before any provider integration is enabled.

## 8. Acceptance criteria for Milestone A

- A valid fixture task can be validated and routed to exactly one role.
- An invalid task is rejected with a useful error and no side effects.
- Dry-run completes without network access, provider credentials, or third-party packages.
- The fake adapter returns a schema-valid result.
- Audit entries contain task metadata and outcome but no secret values.
- Tests cover routing, schema validation, malformed results, audit logging, and secret redaction.
- Documentation explains how to run and stop the local tool.

## 9. Relationship to YouTube Analyzer P0

The Hub's offline foundation can be developed independently. The YouTube Analyzer P0 remains open until its own acceptance criteria are met, including the owner's live API smoke test. No production YouTube integration or provider-backed autonomous workflow should be enabled before the relevant code and security reviews are complete.

## 10. Current limitations

This document's Milestone A roles are simulated by deterministic local code. PR #11 adds a separate optional local Ollama adapter, but code and CI alone do not prove that Ollama or Qwen is installed or running on the owner's computer. The adapter has no tools or repository/file access; its responses are untrusted proposals. No hosted model provider is connected by this design.
