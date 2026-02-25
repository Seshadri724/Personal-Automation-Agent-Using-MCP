"""
MCP Tool: run_script

Executes an allowlisted script and returns its output.
"""

from connectors.script_runner import (
    get_allowed_scripts,
    run_allowed_script,
    ScriptNotAllowedError,
    ScriptNotFoundError,
)


def execute_script(script_name: str) -> str:
    """
    Run an allowlisted script by name and return its output.

    Parameters
    ----------
    script_name : str
        Name of the script (without .py extension), e.g. "list_open_prs".

    Returns
    -------
    str — stdout from the script, or an error message.
    """
    try:
        return run_allowed_script(script_name)
    except (ScriptNotAllowedError, ScriptNotFoundError) as e:
        return str(e)


def list_available_scripts() -> str:
    """Return a human-readable list of all allowlisted scripts."""
    scripts = get_allowed_scripts()
    if not scripts:
        return "No scripts are configured in the allowlist."

    lines = ["📜 **Available scripts:**\n"]
    for s in scripts:
        status = "✅ ready" if s["exists"] else "❌ file missing"
        lines.append(f"  - `{s['name']}` → {status}")
    return "\n".join(lines)
