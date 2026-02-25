"""
Personal Automation Agent — Web UI

A minimal Flask application that provides:
  - A "Prepare My Day" page showing the daily briefing
  - Buttons to run allowlisted scripts

Run with:
  python web_ui.py
Or:
  flask --app web_ui run --debug
"""

from flask import Flask, render_template, request, jsonify
from datetime import date

from tools.daily_brief import build_daily_brief
from tools.run_script import execute_script, list_available_scripts
from connectors.script_runner import get_allowed_scripts
from config import settings

app = Flask(__name__)


@app.route("/")
def index():
    """Render the main briefing page."""
    target_date = request.args.get("date", date.today().isoformat())
    brief = build_daily_brief(target_date)
    scripts = get_allowed_scripts()
    return render_template(
        "index.html",
        brief=brief,
        scripts=scripts,
        target_date=target_date,
    )


@app.route("/api/brief")
def api_brief():
    """JSON endpoint for the daily briefing."""
    target_date = request.args.get("date", date.today().isoformat())
    brief = build_daily_brief(target_date)
    return jsonify(brief)


@app.route("/api/run-script", methods=["POST"])
def api_run_script():
    """Execute an allowlisted script and return the output."""
    data = request.get_json(force=True)
    script_name = data.get("script_name", "")
    output = execute_script(script_name)
    return jsonify({"script_name": script_name, "output": output})


if __name__ == "__main__":
    app.run(
        host=settings.WEB_HOST,
        port=settings.WEB_PORT,
        debug=True,
    )
