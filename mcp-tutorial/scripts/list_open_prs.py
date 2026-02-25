#!/usr/bin/env python3
"""
Sample allowlisted script: List Open PRs

In a real setup this would call the GitHub API or run `gh pr list`.
For the MVP demo, it returns simulated PR data.
"""

import json
import sys
import io
from datetime import datetime

# Force UTF-8 output on Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")


def main():
    """Simulate listing open pull requests."""
    prs = [
        {
            "number": 142,
            "title": "Add API rate limiting middleware",
            "author": "seshu",
            "created": "2026-02-20",
            "labels": ["enhancement", "backend"],
            "review_status": "changes_requested",
        },
        {
            "number": 138,
            "title": "Fix timezone handling in calendar sync",
            "author": "seshu",
            "created": "2026-02-18",
            "labels": ["bug", "calendar"],
            "review_status": "approved",
        },
        {
            "number": 135,
            "title": "Update dependencies to latest patch versions",
            "author": "dependabot",
            "created": "2026-02-17",
            "labels": ["dependencies"],
            "review_status": "pending",
        },
    ]

    status_icons = {
        "approved": "[OK]",
        "changes_requested": "[CHANGES]",
        "pending": "[PENDING]",
    }

    print(f"Open PRs as of {datetime.now().strftime('%Y-%m-%d %H:%M')}:")
    print("-" * 60)
    for pr in prs:
        icon = status_icons.get(pr["review_status"], "[?]")
        print(
            f"  #{pr['number']}  {icon}  {pr['title']}"
            f"  (by {pr['author']}, {pr['review_status']})"
        )
    print("-" * 60)
    print(f"Total: {len(prs)} open PR(s)")

    # Also output JSON for programmatic consumption
    print("\n--- JSON ---")
    print(json.dumps(prs, indent=2))


if __name__ == "__main__":
    main()
