"""
Personal Automation Agent — MCP Server

Exposes three tools via the MCP protocol:
  1. get_daily_brief(date) — 3-part morning briefing
  2. summarize_doc(path)  — markdown document summary
  3. run_script(name)     — execute an allowlisted script

Run with:  mcp dev server.py
"""

from datetime import date

from mcp.server.fastmcp import FastMCP

from tools.daily_brief import build_daily_brief, get_daily_brief_text
from tools.summarize_doc import summarize_document
from tools.run_script import execute_script, list_available_scripts

# ─── Initialize MCP Server ──────────────────────────────────────
mcp = FastMCP("PersonalAutomationAgent")


# ─── Tool 1: Daily Briefing ─────────────────────────────────────
@mcp.tool()
def get_daily_brief(target_date: str = "") -> str:
    """
    Generate a morning briefing for the given date.

    The briefing contains three sections:
    1. Concise summary of today's meetings (from local .ics calendars)
    2. Top 3 most relevant notes/documents (from local markdown files)
    3. Actionable TODOs with due dates and priorities

    Args:
        target_date: ISO-format date string (YYYY-MM-DD). Defaults to today.

    Returns:
        A formatted daily briefing with meetings, notes, and TODOs.
    """
    dt = target_date if target_date else None
    return get_daily_brief_text(dt)


# ─── Tool 2: Document Summary ───────────────────────────────────
@mcp.tool()
def summarize_doc(path: str) -> str:
    """
    Summarize a local markdown document.

    Extracts the title, tags, priority, and due date from YAML front matter,
    plus the first ~500 characters of the document body.

    Args:
        path: Absolute or relative path to a .md file.

    Returns:
        A formatted summary of the document.
    """
    return summarize_document(path)


# ─── Tool 3: Run Allowlisted Script ─────────────────────────────
@mcp.tool()
def run_script(script_name: str) -> str:
    """
    Execute a pre-approved (allowlisted) local script.

    For security, only scripts explicitly listed in the allowlist can be run.
    Scripts execute with a timeout to prevent hangs.

    Available scripts can be discovered by asking the agent.

    Args:
        script_name: Name of the script WITHOUT the .py extension
                     (e.g., "list_open_prs").

    Returns:
        The stdout output of the script, or an error message if the script
        is not allowed, not found, or times out.
    """
    return execute_script(script_name)


# ─── Resource: Available Scripts ─────────────────────────────────
@mcp.resource("scripts://available")
def available_scripts() -> str:
    """List all scripts that are configured in the allowlist."""
    return list_available_scripts()


# ─── Run ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run(transport="stdio")