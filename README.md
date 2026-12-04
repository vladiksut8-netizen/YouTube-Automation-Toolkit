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

### Optional local Qwen worker through Ollama

The Hub can also send one task to a model running locally on the same computer. This does not use a paid cloud API or send the task to a remote model provider. The initial download of the model does require an internet connection and several gigabytes of disk space.

1. Install Ollama from the [official download page](https://ollama.com/download).
2. In a terminal, download and start the Qwen model:

```bash
ollama run qwen3.5:4b
```

3. In a second terminal, run one task explicitly through the local model:

```bash
python -m agent_hub run examples/sample_task.json --ollama --model qwen3.5:4b
```

The adapter sends requests only to `127.0.0.1` on the local computer, explicitly disables environment HTTP proxies and redirects, does not provide tools to the model, and never executes model output. Use `--dry-run` when you only want to simulate the handoff.

The model receives only the supplied task record; it cannot inspect local files, read the repository, run tests, or make changes. Its structured response is an unverified proposal. A `completed` status means only that the model returned a validly structured response, not that the requested work was actually performed or independently checked.

For a lightweight connectivity check that does not require web research or local file access, use the dedicated smoke-test task:

```powershell
python -m agent_hub run examples/ollama_smoke_test.json --ollama --model qwen2.5:0.5b
```

This checks whether the local model can return a structured response using only the supplied context. It does not test web research, file editing, or autonomous execution.

Model speed and suitability depend on the computer's memory and processor. Check the model size and your computer's available storage before downloading it.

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

The current prototype includes read-only GitHub issue intake and an optional local Ollama worker. It does not include hosted/cloud model providers, background execution, or automatic repository writes.

## Project structure

- `youtube_analyzer.py` — YouTube channel analyzer
- `agent_hub/` — local Agent Hub dry-run foundation
- `examples/sample_task.json` — example task input
- `tests/` — standard-library tests
- `requirements.txt` — dependencies (currently Python standard library only)
- `.env.example` — example environment variable name; never put a real key here
- `.gitignore` — excludes local secrets and generated reports
