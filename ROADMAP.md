# Project Roadmap

Last updated: 2026-12-15

## Product direction

Build a local-first AI Agent Hub that safely coordinates specialized workers, then use YouTube research as its first managed project. Keep the initial system auditable, human-supervised, and usable without paid provider APIs.

## Current repository baseline

- `youtube_analyzer.py`: retrieves recent public uploads using YouTube Data API v3 and exports a CSV ranked by views.
- `agent_hub/`: proposed local Hub implementation across open Draft PRs #9–#14, including offline task validation/routing, dry-run, read-only GitHub Issues intake, and an optional local Ollama adapter.
- `docs/AGENT_HUB_MVP.md` and `docs/AGENT_ORCHESTRATION.md`: design and phased operating model.
- `LOCAL_SETUP/QUICK_START.md` and `tools/windows/preflight-agent-hub.ps1`: Windows preflight proposal in open Draft PRs #15–#17.
- `requirements.txt`: standard-library-only baseline; no third-party packages required for the Hub prototype.

Important: open Draft PRs are not part of `main` until reviewed and merged. CI results do not prove local Windows/Ollama operation. No hosted model provider is currently authorized or connected.

## Priorities

### P0 — Review and accept the AI Agent Hub foundation

- Review the architecture and implementation stack in PRs #8–#14.
- Confirm task validation, deterministic role routing, dry-run, metadata-only audit logging, and read-only GitHub intake.
- Confirm the Ollama adapter remains loopback-only, proxy-free, redirect-blocked, explicitly invoked, and does not execute model output.
- Reconcile stacked PR bases and duplicate architecture history before merging.
- Keep all changes in reviewed PRs; do not merge automatically.

### P1 — Verify the local Windows environment and first Qwen worker

- Review and accept the Windows setup/preflight changes in PRs #15–#17.
- Verify the downloaded preflight script's SHA-256 before opening or running it.
- Run local unit tests and CLI smoke checks on the owner's computer.
- Inspect hardware, free disk space, Ollama version, and already-installed models.
- Select a model only after the hardware report is available.
- Perform a real local Ollama/Qwen smoke test and record the exact model and observed result.

### P2 — Additional agent integrations (approval-gated)

- Add one provider at a time, only after separate explicit owner approval for the provider, purpose, and scope.
- Use officially documented interfaces; do not automate consumer chat websites.
- Review pricing/free quotas, rate limits, data handling, retention, and credential requirements before implementation.
- Keep integrations disabled by default, bounded, tested, and independently reviewed.
- A chat subscription must not be assumed to include API access.

### P3 — YouTube Analyzer as the Hub's first managed project

- Use the Hub to coordinate bounded research, analysis, implementation, and review tasks.
- Keep YouTube Data API collection deterministic and separate from AI interpretation.
- Compare public channels using consistent sample windows and report median views/outliers.
- Clearly state that impressions, CTR, retention, and private watch-time analytics are not public.
- Require human review before publication.

### P4 — Research brief and packaging

- Produce structured briefs with evidence links and uncertainty labels.
- Draft title and thumbnail concepts.
- Keep verified facts separate from interpretations and unverified claims.
- Require human approval before publishing.

## Parallel safety track — YouTube Analyzer P0

The Analyzer's safety work remains independent of Hub acceptance and must not be silently dropped.

- Reconcile overlapping PRs #4 and #5 into one reviewed implementation; do not merge both unchanged.
- Complete a historical secret-exposure review and verify logs/source contain no credentials.
- Have the owner perform the live API smoke test locally without sharing the key in chat.
- Keep Issue #7 (unavailable statistics versus numeric zero) as a separate follow-up unless explicitly rescheduled.

## Safety and operating rules

- Dry-run remains the default; provider calls require explicit configuration.
- No automatic execution of task text or model output.
- No automatic merge, publishing, spending, deletion, or permission changes.
- Use least-privilege credentials and keep secrets out of issues, prompts, commits, and logs.
- Distinguish planned, simulated, and verified actions in every report.
- The repository owner retains approval over provider onboarding, paid usage, merges, and consequential external actions.

## Decision log

- Prioritize the AI Agent Hub foundation before connecting YouTube Analyzer to it.
- Develop the Hub foundation in parallel with the Analyzer's independent P0 safety work.
- Use GitHub Issues and PRs as auditable handoff records.
- Use ordinary Python for repeatable data collection and calculations; use AI for research synthesis and drafting.
- Keep uploads and publishing outside the initial scope.
