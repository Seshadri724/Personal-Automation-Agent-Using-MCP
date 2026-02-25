"""
Personal Automation Agent — Configuration Settings

All paths are relative to the project root (mcp-tutorial/).
Override via environment variables where noted.
"""

import os
from pathlib import Path

# ─── Project Root ────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ─── Data Directories ───────────────────────────────────────────
CALENDAR_DIR = Path(os.getenv(
    "PA_CALENDAR_DIR",
    str(PROJECT_ROOT / "data" / "calendar")
))

NOTES_DIR = Path(os.getenv(
    "PA_NOTES_DIR",
    str(PROJECT_ROOT / "data" / "notes")
))

SCRIPTS_DIR = Path(os.getenv(
    "PA_SCRIPTS_DIR",
    str(PROJECT_ROOT / "scripts")
))

# ─── Script Runner ───────────────────────────────────────────────
# Only scripts whose filenames (without extension) appear here can be executed.
SCRIPTS_ALLOWLIST: list[str] = [
    "list_open_prs",
]

# Maximum seconds a script is allowed to run before being killed.
SCRIPT_TIMEOUT_SECONDS: int = int(os.getenv("PA_SCRIPT_TIMEOUT", "30"))

# ─── Notes Indexer ───────────────────────────────────────────────
# Maximum number of relevant notes to surface in the daily brief.
MAX_RELEVANT_NOTES: int = 3

# ─── Security ────────────────────────────────────────────────────
# Optional single-factor password. If set, the web UI requires it to start.
# Set via environment variable; empty string means no auth.
AUTH_PASSWORD: str = os.getenv("PA_AUTH_PASSWORD", "")

# ─── Web UI ──────────────────────────────────────────────────────
WEB_HOST: str = os.getenv("PA_WEB_HOST", "127.0.0.1")
WEB_PORT: int = int(os.getenv("PA_WEB_PORT", "5000"))
