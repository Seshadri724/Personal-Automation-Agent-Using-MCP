# Personal Automation Agent

A local MCP-based personal automation agent that synthesizes your calendar, notes, and scripts into a **"Prepare My Day"** morning briefing — all running locally, keeping your data private.

## What It Does

The agent produces a **3-part morning briefing**:

1. **Meetings** — Concise summary of today's events from local `.ics` calendar files
2. **Relevant Notes** — Top 3 notes ranked by due-date proximity, priority, and recency
3. **Actionable TODOs** — Extracted from markdown checkboxes, sorted by priority and urgency

Plus: **Run allowlisted scripts** on demand (e.g., list open PRs).

## Quick Start

```bash
# 1. Clone and enter the project
cd mcp-tutorial

# 2. Create virtual environment (if not already)
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4a. Run as MCP Server (for AI clients like Claude Desktop)
mcp dev server.py

# 4b. Run the Web UI
python web_ui.py
# Open http://127.0.0.1:5000
```

## MCP Tools

| Tool | Description |
|------|-------------|
| `get_daily_brief(date)` | 3-part briefing: meetings + notes + TODOs |
| `summarize_doc(path)` | Summarize a local markdown file |
| `run_script(name)` | Execute an allowlisted script |

## Project Structure

```
mcp-tutorial/
├── server.py              # MCP server entry point
├── web_ui.py              # Flask web UI
├── requirements.txt
├── config/
│   └── settings.py        # Centralized configuration
├── connectors/
│   ├── calendar_parser.py # ICS calendar parsing
│   ├── notes_indexer.py   # Markdown notes indexing & ranking
│   └── script_runner.py   # Allowlisted script execution
├── tools/
│   ├── daily_brief.py     # Daily briefing orchestrator
│   ├── summarize_doc.py   # Document summary tool
│   └── run_script.py      # Script execution tool
├── data/
│   ├── calendar/          # Put .ics files here
│   └── notes/             # Put .md notes here
├── scripts/               # Allowlisted scripts
│   └── list_open_prs.py   # Sample script
├── templates/
│   └── index.html         # Web UI template
├── static/
│   └── style.css          # Web UI styles
└── tests/
    ├── test_calendar_parser.py
    ├── test_notes_indexer.py
    └── test_script_runner.py
```

## Configuration

All settings live in `config/settings.py` and can be overridden via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `PA_CALENDAR_DIR` | `data/calendar/` | Directory with `.ics` files |
| `PA_NOTES_DIR` | `data/notes/` | Directory with `.md` notes |
| `PA_SCRIPTS_DIR` | `scripts/` | Directory with allowlisted scripts |
| `PA_SCRIPT_TIMEOUT` | `30` | Max seconds for script execution |
| `PA_AUTH_PASSWORD` | `""` | Optional password for the web UI |
| `PA_WEB_HOST` | `127.0.0.1` | Web server host |
| `PA_WEB_PORT` | `5000` | Web server port |

## Notes Format

Notes are standard markdown files with optional YAML front matter:

```markdown
---
title: "My Note Title"
tags: [project, backend]
priority: high
due: "2026-02-23"
---

# My Note Title

Content here...

- [ ] A TODO item that gets extracted
```

## Security

- **Script allowlist**: Only scripts listed in `SCRIPTS_ALLOWLIST` can be executed
- **Local only**: No data leaves your machine
- **Timeout enforcement**: Scripts are killed after the configured timeout
- **Optional auth**: Set `PA_AUTH_PASSWORD` to require a password

## Running Tests

```bash
python -m pytest tests/ -v
```

## Demo Scenario

1. Run `mcp dev server.py` or `python web_ui.py`
2. Open the web UI at `http://127.0.0.1:5000`
3. See your 3-part morning briefing
4. Click **"List Open PRs"** to run the sample allowlisted script
