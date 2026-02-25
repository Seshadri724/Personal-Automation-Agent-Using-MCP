"""
Calendar Parser Connector

Parses .ics (iCalendar) files and extracts events for a given date.
"""

from datetime import datetime, date, timedelta
from pathlib import Path

from icalendar import Calendar
from dateutil import tz

from config import settings


def _parse_dt(dt_prop) -> datetime:
    """Normalise an icalendar date/datetime to a timezone-aware datetime."""
    if dt_prop is None:
        return datetime.min.replace(tzinfo=tz.UTC)
    val = dt_prop.dt if hasattr(dt_prop, "dt") else dt_prop
    if isinstance(val, datetime):
        if val.tzinfo is None:
            return val.replace(tzinfo=tz.tzlocal())
        return val
    # It's a pure date — treat as midnight local
    if isinstance(val, date):
        return datetime.combine(val, datetime.min.time(), tzinfo=tz.tzlocal())
    return datetime.min.replace(tzinfo=tz.UTC)


def get_events_for_date(
    target_date: date | str | None = None,
    calendar_dir: Path | None = None,
) -> list[dict]:
    """
    Return all events that fall on *target_date*.

    Parameters
    ----------
    target_date : date or ISO-format str, optional
        Defaults to today.
    calendar_dir : Path, optional
        Directory containing .ics files. Defaults to settings.CALENDAR_DIR.

    Returns
    -------
    list[dict]  — each dict has keys:
        summary, start, end, location, description
    """
    if target_date is None:
        target_date = date.today()
    elif isinstance(target_date, str):
        target_date = date.fromisoformat(target_date)

    cal_dir = calendar_dir or settings.CALENDAR_DIR

    if not cal_dir.exists():
        return []

    events: list[dict] = []

    for ics_path in cal_dir.glob("*.ics"):
        try:
            with open(ics_path, "r", encoding="utf-8") as f:
                cal = Calendar.from_ical(f.read())

            for component in cal.walk():
                if component.name != "VEVENT":
                    continue

                dt_start = _parse_dt(component.get("DTSTART"))
                dt_end = _parse_dt(component.get("DTEND"))

                # Check if the event falls on the target date
                if dt_start.date() == target_date:
                    events.append({
                        "summary": str(component.get("SUMMARY", "No Title")),
                        "start": dt_start.strftime("%H:%M"),
                        "end": dt_end.strftime("%H:%M"),
                        "location": str(component.get("LOCATION", "")),
                        "description": str(component.get("DESCRIPTION", "")),
                    })
        except Exception as e:
            # Log but don't crash — one bad file shouldn't break everything
            print(f"[calendar_parser] Warning: could not parse {ics_path}: {e}")

    # Sort by start time
    events.sort(key=lambda e: e["start"])
    return events


def format_events_summary(events: list[dict]) -> str:
    """Return a human-readable summary of today's meetings."""
    if not events:
        return "📅 No meetings scheduled for today."

    lines = [f"📅 **{len(events)} meeting(s) today:**\n"]
    for i, ev in enumerate(events, 1):
        loc = f" 📍 {ev['location']}" if ev["location"] else ""
        lines.append(
            f"  {i}. **{ev['summary']}**  ⏰ {ev['start']}–{ev['end']}{loc}"
        )
        if ev["description"]:
            # Show first 120 chars of description
            desc = ev["description"][:120].replace("\n", " ")
            lines.append(f"     _{desc}_")
    return "\n".join(lines)
