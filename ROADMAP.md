# Project Roadmap

Last updated: 2026-11-30

## Product direction
Build a local-first AI Agent Hub that can safely coordinate specialized workers, then use YouTube research as its first real project. Keep the initial system free, auditable, and human-supervised.

## Current repository baseline
- `youtube_analyzer.py`: retrieves a channel's recent public uploads using YouTube Data API v3 and exports a CSV ranked by views.
- `agent_hub/`: local Hub with offline dry-run, read-only GitHub issue intake, and an optional local Ollama adapter; no hosted model provider is connected.
- `docs/AGENT_HUB_MVP.md`: architecture and phased implementation plan for the Hub.
- `requirements.txt`: currently no third-party packages are required.
- `.env.example`: documents the local `YOUTUBE_API_KEY` environment variable.
- `.gitignore`: excludes local secrets and generated reports.

Important: the analyzer has not yet been executed against the live YouTube API in the owner's local environment. PRs #8–#11 have passing GitHub Actions runs on their reviewed commits, but the Hub has not yet been smoke-tested on the owner's computer. The local Ollama/Qwen adapter is code- and CI-tested only; do not call it operational until the owner completes the local setup and smoke test.

## Priorities

### P0-A — Agent Hub offline foundation
Status: the offline core is implemented in PR #9; CI passed on Python 3.9, 3.11, and 3.13. PRs #8–#12 remain Draft and require review; local computer verification is still pending.
- Validate bounded task JSON.
- Route tasks deterministically to research, analysis, implementation, or review roles.
- Simulate handoffs locally without network access or provider credentials.
- Record metadata-only audit events.
- Cover validation, routing, CLI behavior, and audit behavior with standard-library tests.
- Run the full test suite and CLI smoke checks in CI or on the owner's computer.

### P0-B — Keep YouTube Analyzer safe and testable
This remains an independent safety track and must not be silently dropped while Hub development proceeds.
- Review input validation and API error handling.
- Add/maintain unit tests using mocked API responses (no real API key required).
- Verify CSV output and empty-channel behavior.
- Confirm API key never appears in logs or committed files.
- Owner performs a live YouTube API smoke test locally before acceptance.

### P1 — GitHub task intake (read-only)
Status: implemented in PR #10; CI passed on Python 3.9, 3.11, and 3.13. The integration performs GET requests only and remains under review.
- Read explicitly labeled GitHub Issues as bounded task records.
- Validate and route tasks through the Hub.
- Preserve issue numbers and URLs in results.
- Treat issue descriptions and comments as untrusted input.
- Do not automatically post comments, create branches, or merge changes.

### P2 — First local model worker (Qwen via Ollama)
Status: optional local adapter introduced in PR #11; PR #12 adds proxy-free loopback enforcement and a regression test. PR #12 CI passed on Python 3.9, 3.11, and 3.13. The owner's Ollama/model installation and local smoke test are still pending.
- Keep invocation explicit with `--ollama`; `--dry-run` remains a separate mode.
- Restrict requests to loopback, disable environment proxies and redirects, and never execute model output.
- Treat all model results as untrusted proposals; verify evidence and tests independently.
- Do not describe Qwen as connected or operational until the local smoke test succeeds.

### P3 — Additional agents (approval-gated)
- Design role-specific adapters only against officially documented, supported interfaces.
- For each provider, review API availability, pricing/free quota, rate limits, data retention, training/data handling, and credential requirements.
- Connect any additional hosted agent only after separate explicit owner approval for that provider and scope.
- Do not automate consumer chat interfaces or assume a chat subscription includes API access.
- Keep provider calls disabled by default; no paid service or external account is enabled without approval.

### P4 — YouTube Analyzer as the Hub's first managed project
- Give the Hub bounded research, analysis, implementation, and review tasks related to YouTube.
- Keep YouTube Data API collection deterministic and separate from AI interpretation.
- Compare public channels using consistent sample windows.
- Calculate median views and relative outliers per channel.
- Clearly state that competitor impressions, CTR, retention, and private watch-time analytics are not public.
- Separate verified facts, interpretations, and unverified claims.

### P5 — Research brief and packaging
- Create a structured brief for a selected idea.
- Draft title and thumbnail concepts.
- Include evidence links and uncertainty labels.
- Require human review before publication.

## Safety and operating rules
- Dry-run is the default until each integration is independently reviewed.
- No automatic code execution from task text or model output.
- No automatic merge, publishing, spending, deletion, or permission changes.
- Use least-privilege credentials and keep secrets out of issues, prompts, commits, and logs.
- Distinguish planned, simulated, and verified actions in every report.
- The owner retains approval over provider onboarding, paid usage, and consequential external actions.

## Decision log
- Prioritize the AI Agent Hub before connecting the YouTube Analyzer to it.
- Develop the offline Hub foundation in parallel with the analyzer's independent P0 safety work.
- Use GitHub Issues and PRs as auditable handoff records.
- Use ordinary Python for repeatable data collection and calculations; use AI for research synthesis and drafting.
- Keep uploads and publishing outside the initial scope.
