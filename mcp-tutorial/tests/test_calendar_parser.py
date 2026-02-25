"""
Tests for connectors/calendar_parser.py
"""

import sys
import os
import tempfile
from datetime import date
from pathlib import Path

# Ensure project root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from connectors.calendar_parser import get_events_for_date, format_events_summary


SAMPLE_ICS = """\
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Test//Test//EN
BEGIN:VEVENT
DTSTART:20260223T093000
DTEND:20260223T100000
SUMMARY:Morning Standup
DESCRIPTION:Quick daily sync.
LOCATION:Zoom
END:VEVENT
BEGIN:VEVENT
DTSTART:20260223T140000
DTEND:20260223T150000
SUMMARY:Design Review
DESCRIPTION:Review new feature design.
LOCATION:Room B
END:VEVENT
BEGIN:VEVENT
DTSTART:20260224T100000
DTEND:20260224T110000
SUMMARY:Tomorrow Event
DESCRIPTION:Should not appear for Feb 23.
END:VEVENT
END:VCALENDAR
"""


def _create_temp_calendar(content: str) -> Path:
    """Write ICS content to a temp directory and return the dir path."""
    tmpdir = Path(tempfile.mkdtemp())
    (tmpdir / "test.ics").write_text(content, encoding="utf-8")
    return tmpdir


class TestCalendarParser:
    def test_gets_events_for_correct_date(self):
        cal_dir = _create_temp_calendar(SAMPLE_ICS)
        events = get_events_for_date(date(2026, 2, 23), calendar_dir=cal_dir)
        assert len(events) == 2
        summaries = [e["summary"] for e in events]
        assert "Morning Standup" in summaries
        assert "Design Review" in summaries
        assert "Tomorrow Event" not in summaries

    def test_events_sorted_by_start_time(self):
        cal_dir = _create_temp_calendar(SAMPLE_ICS)
        events = get_events_for_date(date(2026, 2, 23), calendar_dir=cal_dir)
        assert events[0]["start"] == "09:30"
        assert events[1]["start"] == "14:00"

    def test_no_events_for_empty_date(self):
        cal_dir = _create_temp_calendar(SAMPLE_ICS)
        events = get_events_for_date(date(2026, 3, 1), calendar_dir=cal_dir)
        assert events == []

    def test_event_fields(self):
        cal_dir = _create_temp_calendar(SAMPLE_ICS)
        events = get_events_for_date(date(2026, 2, 23), calendar_dir=cal_dir)
        standup = [e for e in events if e["summary"] == "Morning Standup"][0]
        assert standup["location"] == "Zoom"
        assert "daily sync" in standup["description"]
        assert standup["start"] == "09:30"
        assert standup["end"] == "10:00"

    def test_nonexistent_directory(self):
        events = get_events_for_date(
            date(2026, 2, 23),
            calendar_dir=Path("/nonexistent/path"),
        )
        assert events == []

    def test_string_date_input(self):
        cal_dir = _create_temp_calendar(SAMPLE_ICS)
        events = get_events_for_date("2026-02-23", calendar_dir=cal_dir)
        assert len(events) == 2

    def test_format_events_summary_with_events(self):
        events = [
            {"summary": "Standup", "start": "09:00", "end": "09:15",
             "location": "Zoom", "description": "Daily sync"},
        ]
        text = format_events_summary(events)
        assert "1 meeting" in text
        assert "Standup" in text
        assert "Zoom" in text

    def test_format_events_summary_empty(self):
        text = format_events_summary([])
        assert "No meetings" in text
