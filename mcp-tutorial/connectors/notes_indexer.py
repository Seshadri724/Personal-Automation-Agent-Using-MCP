"""
Notes Indexer Connector

Scans a directory of Markdown files, parses YAML front matter, and
ranks notes by relevance to a given date (due-date proximity → priority → mtime).
"""

import os
import re
from datetime import date, datetime
from pathlib import Path

import yaml

from config import settings


# ─── Front-matter parsing ───────────────────────────────────────
_FRONT_MATTER_RE = re.compile(
    r"^---\s*\n(.*?)\n---\s*\n",
    re.DOTALL,
)

PRIORITY_SCORES = {"high": 3, "medium": 2, "low": 1}


def _parse_note(path: Path) -> dict | None:
    """Read a markdown file and return metadata + body."""
    try:
        content = path.read_text(encoding="utf-8")
    except Exception:
        return None

    meta: dict = {}
    body = content

    match = _FRONT_MATTER_RE.match(content)
    if match:
        try:
            meta = yaml.safe_load(match.group(1)) or {}
        except yaml.YAMLError:
            meta = {}
        body = content[match.end():]

    return {
        "path": str(path),
        "filename": path.name,
        "title": meta.get("title", path.stem.replace("-", " ").title()),
        "tags": meta.get("tags", []),
        "priority": meta.get("priority", "low"),
        "due": meta.get("due"),
        "body": body.strip(),
        "mtime": datetime.fromtimestamp(os.path.getmtime(path)),
    }


# ─── Relevance scoring ──────────────────────────────────────────

def _relevance_score(note: dict, target_date: date) -> float:
    """
    Higher score = more relevant.

    Scoring factors (additive):
      - Due-date proximity to target_date  (max 50 pts)
      - Priority                           (max 30 pts)
      - Recency (mtime)                    (max 20 pts)
    """
    score = 0.0

    # Due-date proximity
    if note["due"]:
        try:
            due_date = (
                date.fromisoformat(note["due"])
                if isinstance(note["due"], str)
                else note["due"]
            )
            days_away = abs((due_date - target_date).days)
            # Due today = 50, due tomorrow = 40, etc.  Caps at 0.
            score += max(0, 50 - days_away * 10)
        except (ValueError, TypeError):
            pass

    # Priority
    score += PRIORITY_SCORES.get(note["priority"], 0) * 10  # max 30

    # Recency — newer is better, max 20 pts
    days_old = (datetime.now() - note["mtime"]).days
    score += max(0, 20 - days_old)

    return score


# ─── Public API ──────────────────────────────────────────────────

def get_all_notes(notes_dir: Path | None = None) -> list[dict]:
    """Return parsed metadata for every markdown file in the notes directory."""
    nd = notes_dir or settings.NOTES_DIR
    if not nd.exists():
        return []

    notes = []
    for md_path in sorted(nd.rglob("*.md")):
        note = _parse_note(md_path)
        if note:
            notes.append(note)
    return notes


def get_relevant_notes(
    target_date: date | str | None = None,
    limit: int | None = None,
    notes_dir: Path | None = None,
) -> list[dict]:
    """
    Return the top-N most relevant notes for *target_date*.

    Relevance is scored by due-date proximity, priority, and recency.
    """
    if target_date is None:
        target_date = date.today()
    elif isinstance(target_date, str):
        target_date = date.fromisoformat(target_date)

    limit = limit or settings.MAX_RELEVANT_NOTES
    notes = get_all_notes(notes_dir)

    for note in notes:
        note["_score"] = _relevance_score(note, target_date)

    notes.sort(key=lambda n: n["_score"], reverse=True)

    # Strip internal score and body before returning
    result = []
    for n in notes[:limit]:
        result.append({
            "path": n["path"],
            "filename": n["filename"],
            "title": n["title"],
            "tags": n["tags"],
            "priority": n["priority"],
            "due": n["due"],
            "relevance_score": round(n["_score"], 1),
        })
    return result


def get_note_summary(path: str, max_chars: int = 500) -> str:
    """Return the front-matter title plus the first *max_chars* of body text."""
    note = _parse_note(Path(path))
    if note is None:
        return f"⚠️ Could not read note: {path}"

    header = f"# {note['title']}\n"
    meta_lines = []
    if note["tags"]:
        meta_lines.append(f"**Tags:** {', '.join(note['tags'])}")
    if note["priority"]:
        meta_lines.append(f"**Priority:** {note['priority']}")
    if note["due"]:
        meta_lines.append(f"**Due:** {note['due']}")
    meta = " | ".join(meta_lines)

    body_preview = note["body"][:max_chars]
    if len(note["body"]) > max_chars:
        body_preview += "\n\n…(truncated)"

    return f"{header}{meta}\n\n{body_preview}"


def extract_todos(notes_dir: Path | None = None) -> list[dict]:
    """Extract incomplete TODO items (markdown checkboxes) from all notes."""
    nd = notes_dir or settings.NOTES_DIR
    if not nd.exists():
        return []

    todo_re = re.compile(r"^[-*]\s*\[ \]\s*(.+)$", re.MULTILINE)
    todos: list[dict] = []

    for md_path in sorted(nd.rglob("*.md")):
        note = _parse_note(md_path)
        if not note:
            continue
        for match in todo_re.finditer(note["body"]):
            todos.append({
                "task": match.group(1).strip(),
                "source": note["title"],
                "priority": note["priority"],
                "due": note["due"],
            })

    # Sort: high priority first, then by due date
    def _sort_key(t):
        prio = PRIORITY_SCORES.get(t["priority"], 0)
        due = t["due"] or "9999-12-31"
        return (-prio, due)

    todos.sort(key=_sort_key)
    return todos


def format_notes_summary(notes: list[dict]) -> str:
    """Human-readable notes summary."""
    if not notes:
        return "📝 No relevant notes found."

    lines = [f"📝 **Top {len(notes)} relevant note(s):**\n"]
    for i, n in enumerate(notes, 1):
        due_str = f"  📅 Due: {n['due']}" if n["due"] else ""
        lines.append(
            f"  {i}. **{n['title']}**  "
            f"🏷️ {', '.join(n['tags']) if n['tags'] else 'none'}  "
            f"⚡ {n['priority']}{due_str}"
        )
    return "\n".join(lines)


def format_todos_summary(todos: list[dict]) -> str:
    """Human-readable TODO list."""
    if not todos:
        return "✅ No pending TODOs found."

    lines = ["✅ **Actionable TODOs:**\n"]
    for i, t in enumerate(todos, 1):
        due = f"  📅 {t['due']}" if t["due"] else ""
        lines.append(
            f"  {i}. {t['task']}  "
            f"(from _{t['source']}_  ⚡{t['priority']}{due})"
        )
    return "\n".join(lines)
