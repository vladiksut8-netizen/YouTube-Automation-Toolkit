# Project Roadmap

Last updated: 2026-11-29

## Product direction
Build a practical YouTube research assistant that helps creators decide what to make next using public, explainable evidence.

## Current repository baseline
- `youtube_analyzer.py`: retrieves a channel's recent public uploads using YouTube Data API v3 and exports a CSV ranked by views.
- `requirements.txt`: currently no third-party packages are required.
- `.env.example`: documents the local `YOUTUBE_API_KEY` environment variable.
- `.gitignore`: excludes local secrets and generated reports.
- `RESEARCH.md`: product research and proposed architecture.

Important: the analyzer has not yet been executed against the live YouTube API in the owner's local environment. A mocked P0 hardening change is in review on `fix/p0-analyzer-hardening`; owner-performed live verification remains required.

## Priorities

### P0 — Make the current analyzer safe and testable
- Review input validation and API error handling.
- Add unit tests using mocked API responses (no real API key required).
- Add clear setup/run instructions for Windows and macOS.
- Verify CSV output and empty-channel behavior.
- Confirm API key never appears in logs or committed files.

### P1 — Competitor research
- Accept a user-selected list of public channels.
- Compare recent uploads using consistent sample windows.
- Calculate median views and relative outliers per channel.
- Export a combined report with source video URLs.
- Clearly state that competitor impressions, CTR, retention, and private watch-time analytics are not public.

### P2 — Topic research
- Cluster videos by topic and format.
- Identify recurring angles and title patterns.
- Suggest distinct video ideas with evidence links and uncertainty labels.
- Keep AI interpretation separate from measured metrics.

### P3 — Research brief and packaging
- Create a structured brief for a selected idea.
- Draft title and thumbnail concepts.
- Separate verified facts, interpretations, and unverified claims.
- Require human review before publication.

### P4 — Optional multi-agent integration
- Start with a small number of agents and clearly scoped tasks.
- Use repository issues/PRs as the handoff mechanism.
- Add external model APIs only after checking pricing, free quotas, data handling, and key management.
- Do not assume a chat subscription includes API access.

## Acceptance criteria for the first milestone
A creator can enter a public YouTube channel handle or ID, retrieve up to 50 recent public videos, and produce a correctly sorted CSV report with title, publish date, views, likes, comments, and video URL. Errors are understandable, tests cover core parsing/ranking behavior, and setup instructions are reproducible.

## Decision log
- Use official YouTube Data API v3 for public channel/video data.
- Keep the first milestone small; do not build a full video-generation factory.
- Use ordinary Python for repeatable data collection and calculations; use AI for research synthesis and drafting.
- Keep uploads and publishing outside the initial scope.
