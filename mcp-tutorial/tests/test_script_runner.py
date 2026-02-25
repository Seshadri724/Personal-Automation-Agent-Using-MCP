"""
Tests for connectors/script_runner.py
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from connectors.script_runner import (
    run_allowed_script,
    get_allowed_scripts,
    ScriptNotAllowedError,
    ScriptNotFoundError,
)
from config import settings
import pytest


class TestScriptRunner:
    def test_run_allowed_script_success(self):
        """The sample list_open_prs script should execute and produce output."""
        output = run_allowed_script("list_open_prs")
        assert "Open PRs" in output
        assert "#142" in output

    def test_script_not_in_allowlist(self):
        """Attempting to run an unlisted script should raise an error."""
        with pytest.raises(ScriptNotAllowedError):
            run_allowed_script("malicious_script")

    def test_script_file_missing(self):
        """An allowlisted script with no file on disk should raise an error."""
        # Temporarily add a nonexistent script to the allowlist
        original = settings.SCRIPTS_ALLOWLIST.copy()
        settings.SCRIPTS_ALLOWLIST.append("nonexistent_script")
        try:
            with pytest.raises(ScriptNotFoundError):
                run_allowed_script("nonexistent_script")
        finally:
            settings.SCRIPTS_ALLOWLIST[:] = original

    def test_get_allowed_scripts(self):
        """Should list all scripts with their on-disk existence status."""
        scripts = get_allowed_scripts()
        assert len(scripts) >= 1
        pr_script = [s for s in scripts if s["name"] == "list_open_prs"]
        assert len(pr_script) == 1
        assert pr_script[0]["exists"] is True
