"""
Script Runner Connector

Executes allowlisted scripts in a restricted subprocess with timeout enforcement.
Security: only scripts whose base name (without .py) appears in SCRIPTS_ALLOWLIST
can be executed.
"""

import subprocess
import sys
from pathlib import Path

from config import settings


class ScriptNotAllowedError(Exception):
    """Raised when a script is not in the allowlist."""


class ScriptNotFoundError(Exception):
    """Raised when an allowlisted script cannot be found on disk."""


def get_allowed_scripts() -> list[dict]:
    """Return metadata for all allowlisted scripts that exist on disk."""
    scripts = []
    for name in settings.SCRIPTS_ALLOWLIST:
        script_path = settings.SCRIPTS_DIR / f"{name}.py"
        if script_path.exists():
            scripts.append({
                "name": name,
                "path": str(script_path),
                "exists": True,
            })
        else:
            scripts.append({
                "name": name,
                "path": str(script_path),
                "exists": False,
            })
    return scripts


def run_allowed_script(script_name: str) -> str:
    """
    Execute an allowlisted script and return its stdout.

    Parameters
    ----------
    script_name : str
        The script name WITHOUT the .py extension (e.g., "list_open_prs").

    Returns
    -------
    str — combined stdout output from the script.

    Raises
    ------
    ScriptNotAllowedError  — if the name is not in the allowlist.
    ScriptNotFoundError    — if the .py file doesn't exist.
    subprocess.TimeoutExpired — if the script exceeds the timeout.
    """
    # ── Security check ──
    if script_name not in settings.SCRIPTS_ALLOWLIST:
        raise ScriptNotAllowedError(
            f"🚫 Script '{script_name}' is not in the allowlist. "
            f"Allowed scripts: {', '.join(settings.SCRIPTS_ALLOWLIST)}"
        )

    script_path = settings.SCRIPTS_DIR / f"{script_name}.py"
    if not script_path.exists():
        raise ScriptNotFoundError(
            f"⚠️ Script file not found: {script_path}"
        )

    # ── Execute ──
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=settings.SCRIPT_TIMEOUT_SECONDS,
            cwd=str(settings.SCRIPTS_DIR),
        )

        output_parts = []
        if result.stdout:
            output_parts.append(result.stdout.strip())
        if result.stderr:
            output_parts.append(f"\n⚠️ STDERR:\n{result.stderr.strip()}")
        if result.returncode != 0:
            output_parts.append(
                f"\n❌ Script exited with code {result.returncode}"
            )

        return "\n".join(output_parts) if output_parts else "(no output)"

    except subprocess.TimeoutExpired:
        return (
            f"⏱️ Script '{script_name}' timed out after "
            f"{settings.SCRIPT_TIMEOUT_SECONDS}s and was terminated."
        )
    except Exception as e:
        return f"❌ Error running script '{script_name}': {e}"
