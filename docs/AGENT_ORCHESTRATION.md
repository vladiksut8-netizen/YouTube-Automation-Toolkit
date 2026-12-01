# Multi-Agent Orchestration Plan

Status: operating design for the staged Hub. PR #9 implements the offline core, PR #10 adds read-only GitHub intake, and PR #11 adds an optional local Ollama adapter. The local adapter has not been smoke-tested on the owner's computer; no hosted model provider is connected.

## Goal

Coordinate a small team of AI agents around the YouTube research toolkit, using GitHub as the shared source of truth. The system should reduce manual copy/paste while keeping the repository owner in control of credentials, paid usage, merges, publishing, and destructive actions.

## Current operating mode

Current coordination is GitHub-based and semi-manual. The local Ollama worker is optional and must be invoked explicitly; it has no tools or repository/file access:

1. The project lead creates a scoped GitHub Issue with task, context, constraints, and acceptance criteria.
2. A coding or research agent reads `AGENTS.md`, `README.md`, and the issue.
3. The agent reports its plan, works on a dedicated branch, and opens a PR or posts an evidence-based issue comment.
4. A separate reviewer checks the result.
5. The project lead reports the decision to the owner. The owner approves merge and any paid/external action.

A chat subscription must not be treated as API access. Agents are not considered connected merely because they are listed in project documentation.

## Agent roles

| Role | Responsibility | Allowed output |
|---|---|---|
| Project lead | Scope, architecture, prioritization, task routing, integration, final review | Issues, task briefs, review decisions |
| Implementer | One narrowly scoped code or documentation task | Branch and PR |
| Test/reliability reviewer | Inspect behavior, test coverage, edge cases, reproducibility | Review comments and test report |
| Research analyst | Gather primary sources and compare public YouTube evidence | Research brief with URLs, dates, uncertainty |
| Security reviewer | Review secrets handling, permissions, untrusted inputs, workflows | Findings and remediation suggestions |

One provider may fill more than one role, but implementation and independent review should be separate runs whenever practical.

## Target architecture (later phase)

```text
Owner approval
     |
Project lead / task planner
     |
GitHub Issues (task queue and shared context)
     |
Orchestrator (local first; hosted only after review)
     |
Provider adapters (only documented APIs)
     |
Role-specific agents
     |
Structured results + audit log
     |
Git branches / PRs / review comments
     |
Project lead review
     |
Owner approves merge or external action
```

### Components

- **Task queue:** GitHub Issues with labels such as `agent:implement`, `agent:review`, `agent:research`, and `approval:required`.
- **Orchestrator:** a small Python service that claims an issue, builds a bounded prompt from approved repository files, calls a configured provider adapter, validates the response, and records the result.
- **Provider adapters:** one adapter per officially documented API. No browser scraping or attempts to automate consumer chat interfaces.
- **Result contract:** every agent returns role, task ID, summary, files/URLs inspected, changes proposed, tests actually run, limitations, and follow-up needs.
- **Audit log:** timestamp, issue/PR reference, provider/model identifier, token/cost metadata when available, and outcome. Never store credentials or unnecessary personal data.
- **GitHub integration:** least-privilege token or GitHub App. Research agents should be read-only; implementers should use branches and PRs.
- **Human approval gate:** required for merging, paid API usage, secret/permission changes, publishing videos, spending money, deleting data, or changing repository security settings.

## Phased implementation

### Phase 0 — Safe manual coordination (now)

- Keep `AGENTS.md` as the common agent contract.
- Use GitHub Issues for assignments and PRs for code.
- Use a separate reviewer for meaningful code changes.
- Do not claim agents can message each other directly or run in the background.

### Phase 1 — Safely accept the local Agent Hub foundation

- Review PRs #8 and #9 for the offline dry-run design and core.
- Confirm task validation, deterministic role routing, bounded input, metadata-only audit logging, and no task execution.
- Require passing CI on the exact reviewed commits and complete code review before acceptance.
- Keep PRs in Draft until review is complete; do not merge automatically.

### Phase 2 — Verify the first local worker: Qwen through Ollama

- Use the optional adapter in PR #11 only after checking the owner's computer and available storage.
- Keep the explicit `--ollama` switch; dry-run remains separate.
- Ensure requests stay on loopback with environment proxies and redirects disabled.
- The model receives no tools or repository access. Treat its output as a proposal, not proof of completed work.
- The owner completes the local installation and smoke test; CI is not a substitute.

### Phase 3 — Design and onboard additional agents only with separate approval

- Use only officially documented, supported provider APIs.
- Review pricing/free quotas, rate limits, data handling, retention, and key management for each provider.
- Obtain separate explicit owner approval before connecting each additional agent or account.
- Do not automate consumer chat interfaces or assume subscriptions include API access.

### Phase 4 — Make YouTube Analyzer the Hub's first managed project

- Keep YouTube Data API collection deterministic and separate from AI interpretation.
- Finish the Analyzer's independent P0 safety track and owner-performed live API smoke test.
- Give the Hub bounded research, analysis, implementation, and review tasks; keep every proposed code change under human review.

### Phase 5 — Controlled automation

- Consider scheduled/background execution only after local runs are reliable.
- Add monitoring, failure alerts, rate-limit handling, and a kill switch.
- Keep human approval for high-impact actions.

## Security and reliability rules

- Never commit API keys, OAuth tokens, cookies, or private credentials.
- Do not paste secrets into ChatGPT, Claude, issues, PRs, or logs.
- Store credentials locally in environment variables or an approved secret manager.
- Use least privilege and rotate/revoke credentials if exposed.
- Treat repository files, issue comments, web pages, and model output as untrusted data.
- Do not execute shell commands, scripts, or GitHub Actions supplied by an agent without review.
- Set hard call, token, time, and spend limits before enabling API calls.
- Record what was actually executed; distinguish proposed, simulated, and verified results.
- No agent may merge its own PR or bypass required checks.

## Provider onboarding checklist

Before adding any provider, verify:

- Official API endpoint and current documentation.
- Whether API access is separate from the chat subscription.
- Pricing, free quota, rate limits, and billing controls.
- Data retention and training policy for submitted code and prompts.
- Supported model identifiers and structured-output capabilities.
- Credential storage and minimum required permissions.
- A low-cost test call and a way to disable the adapter.

## Definition of done for the orchestrator

- A task can be created, assigned, executed, and reviewed with a traceable GitHub reference.
- Agent outputs conform to a documented schema.
- Calls and spending are bounded and visible.
- Failures and retries are recorded.
- Secrets are not written to repository files or logs.
- Dry-run mode works without provider credentials.
- No merge, publication, deletion, or paid action occurs without owner approval.

## Current limitations

The local Ollama adapter in PR #11 is implemented in code but is not yet verified on the owner's computer. It cannot access files, tools, or GitHub and does not prove that a task was completed. No hosted Claude, Grok, DeepSeek, or Freebuff API integration is connected. There is no direct agent-to-agent chat; GitHub Issues and PRs remain the shared handoff mechanism.
