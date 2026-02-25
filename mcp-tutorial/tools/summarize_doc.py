"""
MCP Tool: summarize_doc

Reads a markdown file, extracts front matter and provides a concise summary.
"""

from connectors.notes_indexer import get_note_summary


def summarize_document(path: str, max_chars: int = 500) -> str:
    """
    Return a summary of the markdown document at *path*.

    Includes the title from YAML front matter, tags, priority, due date,
    and the first *max_chars* characters of the document body.
    """
    return get_note_summary(path, max_chars)
