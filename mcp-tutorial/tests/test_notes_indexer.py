"""
Tests for connectors/notes_indexer.py
"""

import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from connectors.notes_indexer import (
    get_all_notes,
    get_relevant_notes,
    get_note_summary,
    extract_todos,
    format_notes_summary,
    format_todos_summary,
)


SAMPLE_NOTE_HIGH = """\
---
title: "Urgent Bug Fix"
tags: [bug, backend]
priority: high
due: "2026-02-23"
---

# Urgent Bug Fix

Fix the authentication bypass vulnerability.

## Action Items
- [ ] Patch the auth middleware
- [ ] Write regression test
"""

SAMPLE_NOTE_LOW = """\
---
title: "Nice-to-have Feature"
tags: [feature]
priority: low
due: "2026-03-15"
---

# Nice-to-have Feature

Add dark mode toggle to settings page.

- [ ] Design dark mode palette
"""

SAMPLE_NOTE_NO_FM = """\
# Plain Note

This note has no YAML front matter.

- [ ] Do something
"""


def _create_temp_notes(*contents: str) -> Path:
    """Write markdown files to a temp dir and return the dir path."""
    tmpdir = Path(tempfile.mkdtemp())
    for i, content in enumerate(contents):
        (tmpdir / f"note_{i}.md").write_text(content, encoding="utf-8")
    return tmpdir


class TestNotesIndexer:
    def test_get_all_notes(self):
        notes_dir = _create_temp_notes(SAMPLE_NOTE_HIGH, SAMPLE_NOTE_LOW)
        notes = get_all_notes(notes_dir)
        assert len(notes) == 2

    def test_relevant_notes_ranking(self):
        notes_dir = _create_temp_notes(
            SAMPLE_NOTE_HIGH, SAMPLE_NOTE_LOW, SAMPLE_NOTE_NO_FM
        )
        relevant = get_relevant_notes(
            date(2026, 2, 23), limit=2, notes_dir=notes_dir
        )
        assert len(relevant) == 2
        # The high-priority note due today should rank first
        assert relevant[0]["title"] == "Urgent Bug Fix"

    def test_get_note_summary(self):
        notes_dir = _create_temp_notes(SAMPLE_NOTE_HIGH)
        note_path = str(notes_dir / "note_0.md")
        summary = get_note_summary(note_path)
        assert "Urgent Bug Fix" in summary
        assert "high" in summary
        assert "2026-02-23" in summary

    def test_extract_todos(self):
        notes_dir = _create_temp_notes(SAMPLE_NOTE_HIGH, SAMPLE_NOTE_LOW)
        todos = extract_todos(notes_dir)
        assert len(todos) == 3  # 2 from high + 1 from low
        # High-priority TODOs should come first
        assert todos[0]["priority"] == "high"

    def test_note_without_front_matter(self):
        notes_dir = _create_temp_notes(SAMPLE_NOTE_NO_FM)
        notes = get_all_notes(notes_dir)
        assert len(notes) == 1
        assert notes[0]["priority"] == "low"  # default
        assert notes[0]["tags"] == []

    def test_nonexistent_directory(self):
        notes = get_all_notes(Path("/nonexistent/path"))
        assert notes == []

    def test_format_notes_summary(self):
        notes = [
            {"title": "Test", "tags": ["a"], "priority": "high",
             "due": "2026-02-23", "path": "x", "filename": "x.md",
             "relevance_score": 80},
        ]
        text = format_notes_summary(notes)
        assert "Test" in text
        assert "high" in text

    def test_format_todos_summary(self):
        todos = [
            {"task": "Fix bug", "source": "Test Note",
             "priority": "high", "due": "2026-02-23"},
        ]
        text = format_todos_summary(todos)
        assert "Fix bug" in text

    def test_format_empty(self):
        assert "No relevant" in format_notes_summary([])
        assert "No pending" in format_todos_summary([])
