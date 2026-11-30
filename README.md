# YouTube Automation Toolkit

A beginner-friendly collection of tools for researching and automating YouTube workflows.

## First tool: YouTube Channel Analyzer

The analyzer uses the official YouTube Data API v3 to:
- look up a channel by channel ID or `@handle`;
- retrieve up to 50 recent public uploads;
- sort those videos by public view count;
- export a CSV report.

### Requirements
- Python 3.9 or newer
- A YouTube Data API v3 key from Google Cloud

### Setup

1. Enable **YouTube Data API v3** in a Google Cloud project and create an API key.
2. Keep the key private. Do not paste it into source code or commit it to GitHub.
3. Set the key as an environment variable.

macOS / Linux:
```bash
export YOUTUBE_API_KEY="your_api_key_here"
```

Windows PowerShell:
```powershell
$env:YOUTUBE_API_KEY="your_api_key_here"
```

4. Run the analyzer:

```bash
python youtube_analyzer.py @Google --limit 30
```

Or use a channel ID:

```bash
python youtube_analyzer.py UC_x5XG1OV2P6uZZ5gk2bI9w --limit 50
```

The report is saved as `youtube_report.csv` in the current folder. Open it with Excel, Numbers, or Google Sheets.

### Notes and limitations
- The tool uses public data returned by YouTube's API. It does not provide private analytics such as audience retention, impressions, or click-through rate.
- Some statistics may be unavailable for some videos.
- The API has quota limits.
- The tool only reads data; it does not upload, edit, or delete videos.

## AI Agent Hub (offline dry-run prototype)

The initial Agent Hub is a local-only prototype. It validates a task file, routes it to a named role, and simulates a handoff. **It does not call Claude, Qwen, Grok, DeepSeek, Freebuff, or any other external model.**

No third-party packages are required.

Validate and inspect the sample task:

```bash
python -m agent_hub validate examples/sample_task.json
python -m agent_hub plan examples/sample_task.json
```

Run the local simulation and write metadata-only audit entries:

```bash
python -m agent_hub run examples/sample_task.json --dry-run
```

The audit file defaults to `agent_hub_audit.jsonl` and is ignored by Git. The dry-run makes no network requests and executes no task-provided commands.

### Read-only GitHub task intake

Create an issue with the `agent-task` label and exactly one role label:
`role:research`, `role:analysis`, `role:implementation`, or `role:review`.
The issue body must include an `## Acceptance criteria` heading followed by bullet items. See [the task template](docs/AGENT_TASK_TEMPLATE.md).

Read one issue:

```bash
python -m agent_hub fetch-issue OWNER/REPOSITORY 42
```

Read up to 10 queued tasks (maximum 50):

```bash
python -m agent_hub fetch-queue OWNER/REPOSITORY --limit 10
```

These commands make HTTPS GET requests to the GitHub API only. They do not create or edit issues, comments, branches, or pull requests. Public repositories can be read without a token, subject to GitHub's unauthenticated rate limit. For private repositories or a higher rate limit, set `GITHUB_TOKEN` in your local environment; never put the token in an issue, source file, or chat. Issue content is untrusted data and is never executed.

Run the tests:

```bash
python -m unittest discover -s tests -v
```

Provider integrations, GitHub issue intake, background execution, and automatic repository writes are not part of this prototype.

## Project structure

- `youtube_analyzer.py` — YouTube channel analyzer
- `agent_hub/` — local Agent Hub dry-run foundation
- `examples/sample_task.json` — example task input
- `tests/` — standard-library tests
- `requirements.txt` — dependencies (currently Python standard library only)
- `.env.example` — example environment variable name; never put a real key here
- `.gitignore` — excludes local secrets and generated reports
