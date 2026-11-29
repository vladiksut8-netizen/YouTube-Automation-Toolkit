# YouTube Automation Toolkit

A beginner-friendly collection of tools for researching and automating YouTube workflows.

## First tool: YouTube Channel Analyzer

The analyzer uses the official YouTube Data API v3 to:
- look up a channel by channel ID or `@handle`;
- retrieve up to 50 recent public uploads;
- sort those videos by public view count;
- export a spreadsheet-safe CSV report.

### Requirements
- Python 3.9 or newer
- A YouTube Data API v3 key from Google Cloud

### Setup

1. Enable **YouTube Data API v3** in a Google Cloud project and create an API key.
2. Keep the key private. Do not paste it into source code, chat, issues, or commits.
3. Set the key as an environment variable for the current terminal session.

macOS / Linux (Terminal):
```bash
export YOUTUBE_API_KEY="your_api_key_here"
```

Windows (PowerShell):
```powershell
$env:YOUTUBE_API_KEY="your_api_key_here"
```

4. Run the analyzer from the repository folder:

```bash
python youtube_analyzer.py @Google --limit 30
```

Or use a channel ID:

```bash
python youtube_analyzer.py UC_x5XG1OV2P6uZZ5gk2bI9w --limit 50
```

The report is saved as `youtube_report.csv` in the current folder. Open it with Excel, Numbers, or Google Sheets.

### Run automated tests

The test suite uses Python's standard library and mocked API responses. It does not need a YouTube API key or a network connection.

macOS / Linux:
```bash
python3 -m unittest discover -s tests -v
```

Windows (PowerShell):
```powershell
py -m unittest discover -s tests -v
```

### Notes and limitations
- The tool uses public data returned by YouTube's API. It does not provide private analytics such as audience retention, impressions, or click-through rate.
- Some public statistics may be unavailable; missing counts are reported as zero.
- CSV text values that begin with spreadsheet formula characters (=, +, -, or @), including after leading whitespace, are prefixed to reduce formula-injection risk when opened in spreadsheet software.
- The API has quota limits.
- The tool only reads data; it does not upload, edit, or delete videos.
- A successful mocked test run does not replace a live API smoke test using the owner's own key.

## Project structure

- `youtube_analyzer.py` — first tool
- `tests/` — automated unit tests
- `requirements.txt` — dependencies (currently Python standard library only)
- `.env.example` — example environment variable name; never put a real key here
- `.gitignore` — excludes local secrets and generated reports
