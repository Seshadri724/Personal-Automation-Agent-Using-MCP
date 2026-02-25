"""
MCP Tool: get_daily_brief

Orchestrates calendar + notes connectors to produce a 3-part morning briefing:
  1. Concise summary of today's meetings
  2. Top relevant notes/docs
  3. Actionable TODOs with due/priority
"""

import json
from datetime import date

from connectors import calendar_parser, notes_indexer


def build_daily_brief(target_date: date | str | None = None) -> dict:
    """
    Build the daily briefing data structure.

    Returns a dict with keys: date, meetings, relevant_notes, todos, summary.
    """
    if target_date is None:
        target_date = date.today()
    elif isinstance(target_date, str):
        target_date = date.fromisoformat(target_date)

    # 1. Meetings
    events = calendar_parser.get_events_for_date(target_date)

    # 2. Relevant notes
    notes = notes_indexer.get_relevant_notes(target_date)

    # 3. TODOs
    todos = notes_indexer.extract_todos()

    # Human-readable summary
    meetings_text = calendar_parser.format_events_summary(events)
    notes_text = notes_indexer.format_notes_summary(notes)
    todos_text = notes_indexer.format_todos_summary(todos)

    summary = (
        f"🌅 **Daily Briefing — {target_date.isoformat()}**\n"
        f"{'═' * 50}\n\n"
        f"{meetings_text}\n\n"
        f"{notes_text}\n\n"
        f"{todos_text}\n"
    )

    return {
        "date": target_date.isoformat(),
        "meetings": events,
        "relevant_notes": notes,
        "todos": todos,
        "summary": summary,
    }


def get_daily_brief_json(target_date: str | None = None) -> str:
    """Return the daily briefing as a JSON string."""
    brief = build_daily_brief(target_date)
    return json.dumps(brief, indent=2, default=str)


def get_daily_brief_text(target_date: str | None = None) -> str:
    """Return the daily briefing as human-readable text."""
    brief = build_daily_brief(target_date)
    return brief["summary"]
