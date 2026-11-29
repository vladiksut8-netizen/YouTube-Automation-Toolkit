# Multi-Agent Orchestration Plan

Status: design baseline only. No external model provider is connected by this document.

## Goal

Coordinate a small team of AI agents around the YouTube research toolkit, using GitHub as the shared source of truth. The system should reduce manual copy/paste while keeping the repository owner in control of credentials, paid usage, merges, publishing, and destructive actions.

## Current operating mode

Until provider APIs and credentials are deliberately configured, coordination is GitHub-based and semi-manual:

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

### Phase 1 — Close product P0 first

- Add mocked unit tests for the YouTube analyzer.
- Fix CSV formula injection.
- Verify validation, API errors, sorting, and empty-channel behavior.
- Document Windows and macOS setup.
- Have the owner perform and record a live API smoke test locally; never request the API key in chat.

### Phase 2 — Minimal orchestrator prototype

- Implement a local command-line Python orchestrator.
- Start with one provider adapter and one reviewer adapter only after the owner chooses providers and confirms API access.
- Read tasks from explicitly labeled GitHub Issues.
- Require explicit per-run limits for calls, time, and spend.
- Save task outputs as issue comments or draft PRs.
- Default to dry-run; no automatic merge, publishing, or paid action.

### Phase 3 — Multi-provider team

- Add providers one at a time after verifying official API docs, pricing, quotas, data retention, and key storage.
- Add independent review and retry limits.
- Add structured evaluation examples so agent quality can be measured.
- Keep provider-specific prompts and results traceable.

### Phase 4 — Controlled automation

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

This plan does not connect Claude, Qwen, Grok, DeepSeek, or Freebuff. Direct agent-to-agent communication requires supported provider APIs or another explicitly configured integration. Until then, GitHub Issues and PRs are the shared handoff mechanism.
