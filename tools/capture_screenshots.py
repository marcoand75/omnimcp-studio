"""Capture fresh, anonymized offscreen screenshots of OmniMCP-Studio for site/.

Generates a temporary deployment directory with synthetic demo MCP servers and
usage statistics (zero personal configs or keys) and renders all 6 views in
Dark/Light themes plus PrereqPage and SetupWizard.

Usage:
    uv run python tools/capture_screenshots.py
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ.setdefault("QT_QPA_FONTDIR", r"C:\Windows\Fonts")
ROOT = Path(__file__).resolve().parents[1]
_TMP_ROOT = ROOT / "build" / "_shots_tmp"
if _TMP_ROOT.exists():
    import shutil as _shutil
    _shutil.rmtree(_TMP_ROOT, ignore_errors=True)
_TMP_ROOT.mkdir(parents=True, exist_ok=True)
os.environ["LOCALAPPDATA"] = str(_TMP_ROOT / "localappdata")
_FAKE_HOME = _TMP_ROOT / "home"
(_FAKE_HOME / ".local" / "bin").mkdir(parents=True, exist_ok=True)
(_FAKE_HOME / ".local" / "bin" / "uv.exe").write_bytes(b"")
os.environ["USERPROFILE"] = str(_FAKE_HOME)
os.environ["HOME"] = str(_FAKE_HOME)

OUT = ROOT / "site" / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from omnimcp_studio import i18n, theme  # noqa: E402
from omnimcp_studio.app import MainWindow  # noqa: E402
from omnimcp_studio.config import AppPaths  # noqa: E402
from omnimcp_studio.ui.first_run import PrereqPage, SetupWizard  # noqa: E402


def _make_demo_deployment(base: Path) -> Path:
    dep = base / "omnimcp"
    dep.mkdir(parents=True, exist_ok=True)
    (dep / "pyproject.toml").write_text('[project]\nname = "omnimcp"\nversion = "0.3.1"\n', encoding="utf-8")
    (dep / "mcp-servers.json").write_text(
        json.dumps(
            {
                "mcpServers": {
                    "filesystem": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:\\workspace"], "hints": ["files", "read", "write"]},
                    "github": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-github"], "env": {"GITHUB_TOKEN": "{env:GITHUB_TOKEN}"}, "hints": ["repos", "issues", "pull requests"]},
                    "postgres": {"command": "uvx", "args": ["mcp-server-postgres"], "env": {"DATABASE_URL": "{env:DATABASE_URL}"}, "hints": ["sql", "database"]},
                    "brave-search": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-brave-search"], "env": {"BRAVE_API_KEY": "{env:BRAVE_API_KEY}"}, "hints": ["web", "search"]},
                    "playwright": {"command": "npx", "args": ["-y", "@playwright/mcp@latest"], "hints": ["browser", "automation"]},
                    "fetch": {"url": "http://127.0.0.1:9001/mcp", "hints": ["http", "scrape"]},
                    "memory": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-memory"], "ignore": True, "hints": ["graph", "notes"]},
                }
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (dep / ".env").write_text(
        "CONFIG_PATH=mcp-servers.json\n"
        "OPENAI_API_KEY=sk-demo-placeholder\n"
        "OPENAI_BASE_URL=https://api.openai.com/v1\n"
        "DESCRIPTOR_MODEL_NAME=gpt-4o-mini\n"
        "EMBEDDING_MODEL_NAME=text-embedding-3-small\n"
        "DIMENSIONS=1024\n"
        "INDEX_NAME=omnimcp_idx\n"
        "QDRANT_DATA_PATH=qdrant_data\n"
        "TOOL_OFFLOADED_DATA_PATH=tool_offloaded_data\n"
        "SKIP_INDEX_ON_SERVE=true\n"
        "INDEX_RETRY_COOLDOWN_SECONDS=3600\n"
        "LLM_REQUEST_TIMEOUT_SECONDS=30\n",
        encoding="utf-8",
    )
    (dep / "mcp-servers.env").write_text(
        "GITHUB_TOKEN=ghp_demo_placeholder\n"
        "DATABASE_URL=postgresql://user:pass@localhost/app\n"
        "BRAVE_API_KEY=brv_demo_placeholder\n",
        encoding="utf-8",
    )
    offload = dep / "tool_offloaded_data"
    offload.mkdir(parents=True, exist_ok=True)
    exe_dir = dep / ".venv" / "Scripts"
    exe_dir.mkdir(parents=True, exist_ok=True)
    (exe_dir / "omnimcp.exe").write_bytes(b"")
    return dep


def _demo_stats() -> dict:
    now = dt.datetime.now(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
    hourly = []
    counts = [2, 1, 0, 1, 3, 5, 9, 14, 18, 26, 31, 28, 22, 34, 41, 38, 46, 52, 44, 36, 29, 24, 17, 12]
    for i, c in enumerate(counts):
        ts = now - dt.timedelta(hours=23 - i)
        err = 1 if i in (8, 15, 20) else 0
        hourly.append({
            "hour": ts.strftime("%Y-%m-%dT%H"),
            "label": ts.strftime("%H:00"),
            "tool_calls": c,
            "errors": err,
        })
    servers = {
        "github": {"server": "github", "state": "running", "indexed_tools": 35, "calls": 184, "ok": 182, "errors": 2, "avg_ms": 218.4, "last_used": now.isoformat(), "last_tool": "search_code", "last_error": ""},
        "filesystem": {"server": "filesystem", "state": "running", "indexed_tools": 14, "calls": 146, "ok": 146, "errors": 0, "avg_ms": 42.1, "last_used": now.isoformat(), "last_tool": "read_file", "last_error": ""},
        "playwright": {"server": "playwright", "state": "running", "indexed_tools": 21, "calls": 89, "ok": 86, "errors": 3, "avg_ms": 612.8, "last_used": (now - dt.timedelta(minutes=6)).isoformat(), "last_tool": "browser_navigate", "last_error": "timeout waiting for selector"},
        "brave-search": {"server": "brave-search", "state": "running", "indexed_tools": 6, "calls": 63, "ok": 63, "errors": 0, "avg_ms": 344.2, "last_used": (now - dt.timedelta(minutes=12)).isoformat(), "last_tool": "web_search", "last_error": ""},
        "postgres": {"server": "postgres", "state": "stopped", "indexed_tools": 12, "calls": 48, "ok": 47, "errors": 1, "avg_ms": 96.5, "last_used": (now - dt.timedelta(minutes=25)).isoformat(), "last_tool": "query", "last_error": ""},
        "fetch": {"server": "fetch", "state": "stopped", "indexed_tools": 4, "calls": 22, "ok": 22, "errors": 0, "avg_ms": 185.0, "last_used": (now - dt.timedelta(hours=1)).isoformat(), "last_tool": "fetch_url", "last_error": ""},
    }
    top_tools = [
        {"server": "filesystem", "tool": "read_file", "calls": 82, "errors": 0, "avg_ms": 29.4, "last_used": now.isoformat()},
        {"server": "github", "tool": "search_code", "calls": 61, "errors": 0, "avg_ms": 241.0, "last_used": now.isoformat()},
        {"server": "brave-search", "tool": "web_search", "calls": 49, "errors": 0, "avg_ms": 322.9, "last_used": (now - dt.timedelta(minutes=12)).isoformat()},
        {"server": "playwright", "tool": "browser_navigate", "calls": 44, "errors": 1, "avg_ms": 580.7, "last_used": (now - dt.timedelta(minutes=6)).isoformat()},
        {"server": "postgres", "tool": "query", "calls": 39, "errors": 1, "avg_ms": 88.3, "last_used": (now - dt.timedelta(minutes=25)).isoformat()},
        {"server": "filesystem", "tool": "write_file", "calls": 38, "errors": 0, "avg_ms": 35.1, "last_used": (now - dt.timedelta(minutes=3)).isoformat()},
        {"server": "github", "tool": "create_pull_request", "calls": 34, "errors": 1, "avg_ms": 318.2, "last_used": (now - dt.timedelta(hours=1)).isoformat()},
    ]
    return {
        "status": "ok",
        "uptime_s": 14820,
        "indexed_tools_count": 92,
        "totals": {"requests": 612, "searches": 198, "tool_calls": 552, "tool_errors": 6, "avg_ms": 236.5, "error_rate": 1.1},
        "session": {"requests": 114, "searches": 38, "tool_calls": 96, "tool_errors": 1},
        "servers": servers,
        "top_tools": top_tools,
        "hourly": hourly,
        "recent_errors": [
            {"ts": (now - dt.timedelta(minutes=6)).isoformat(), "server": "playwright", "tool": "browser_navigate", "message": "timeout waiting for selector '#results'"},
            {"ts": (now - dt.timedelta(hours=2)).isoformat(), "server": "github", "tool": "create_pull_request", "message": "secondary rate limit exceeded"},
        ],
    }


def _pump(app: QApplication, ticks: int = 8) -> None:
    for _ in range(ticks):
        app.processEvents()


def _save_widget(widget, filename: str, max_w: int = 1060) -> None:
    pix = widget.grab()
    if pix.width() > max_w:
        pix = pix.scaledToWidth(max_w, Qt.TransformationMode.SmoothTransformation)
    dest = OUT / filename
    pix.save(str(dest), "JPG", 84)
    size_kb = dest.stat().st_size / 1024
    print(f"[shot] {filename}: {pix.width()}x{pix.height()} ({size_kb:.1f} KB)", flush=True)


def _populate_logs(win: MainWindow) -> None:
    lines = [
        "[INFO] OmniMCP Engine v0.3.0 starting on http://127.0.0.1:18000/mcp",
        "[INFO] Loaded index cache: 6 servers, 92 tools (0 LLM calls needed)",
        "[INFO] Skipping startup indexing (--skip-index active)",
        "[INFO] Exposed endpoints: /mcp, GET /health, GET /stats",
        "[INFO] Uvicorn running on http://127.0.0.1:18000 (Press CTRL+C to quit)",
        "[INFO] POST /mcp -> semantic_router(search_tools, query='open pull request')",
        "[INFO] [github] Tool create_pull_request completed in 284 ms",
        "[INFO] [filesystem] Tool read_file completed in 24 ms",
        "[WARNING] [playwright] Slow response (612 ms) on browser_navigate",
        "[ERROR] [playwright] timeout waiting for selector '#results'",
        "[INFO] GET /stats -> 200 OK (6 servers, 552 tool calls)",
    ]
    for line in lines:
        win.bus.line.emit(line)
        if "[ERROR]" in line:
            win.bus.errors += 1
            win.bus.error.emit(line)


def _mask_text(value: str) -> str:
    if not value:
        return value
    return (
        value.replace(str(_TMP_ROOT / "localappdata"), r"C:\Users\demo\AppData\Local")
        .replace(str(_FAKE_HOME), r"C:\Users\demo")
        .replace(str(_TMP_ROOT), r"C:\OmniMCP-Studio")
        .replace(str(ROOT), r"C:\OmniMCP-Studio")
    )


def _sanitize_paths(widget) -> None:
    from PySide6.QtWidgets import QLabel, QLineEdit, QTreeWidget
    for lbl in widget.findChildren(QLabel):
        lbl.setText(_mask_text(lbl.text()))
    for edit in widget.findChildren(QLineEdit):
        edit.setText(_mask_text(edit.text()))
    for tree in widget.findChildren(QTreeWidget):
        for i in range(tree.topLevelItemCount()):
            item = tree.topLevelItem(i)
            for col in range(tree.columnCount()):
                item.setText(col, _mask_text(item.text(col)))


def main() -> int:
    app = QApplication(sys.argv)
    from PySide6.QtGui import QFont, QFontDatabase
    win_fonts = Path(r"C:\Windows\Fonts")
    for fname in ("segoeui.ttf", "segoeuib.ttf", "seguisb.ttf", "consola.ttf", "consolab.ttf", "arial.ttf"):
        fpath = win_fonts / fname
        if fpath.is_file():
            QFontDatabase.addApplicationFont(str(fpath))
    app.setFont(QFont("Segoe UI", 9))

    dep = _make_demo_deployment(_TMP_ROOT)
    stats = _demo_stats()
    (dep / "tool_offloaded_data" / "usage_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")

    paths = AppPaths(
        omnimcp_dir=str(dep),
        host="127.0.0.1",
        port=18000,
        transport="http",
        theme="dark",
        language="it",
        setup_completed=True,
        close_behavior="tray",
        close_to_tray=True,
    )
    i18n.translator.set_language("it")
    theme.apply(app, "dark", force=True)

    from omnimcp_studio import monitor as _monitor
    from omnimcp_studio.runner import Runner as _Runner
    _orig_running = _Runner.running
    _Runner.running = property(lambda self: True)

    _monitor.StatusPoller.check_now = lambda self: None  # keep demo data isolated from live server

    win = MainWindow(paths)
    win._poller.stop()
    win._refresh_timer.stop()
    win.runner.server_ready = True
    win.resize(1280, 840)
    win.dashboard.set_state(running=True, working=False, external=False)
    win.dashboard.apply_stats_snapshot(stats, source="live")
    win.servers.apply_stats_snapshot(stats)
    win.state_label.setText(i18n.tr("dash.state.running"))
    win._set_job_state("ready")
    win._set_phase("http://127.0.0.1:18000 · 92 tool indicizzati")
    _populate_logs(win)
    win.show()
    _pump(app, 12)

    # Dark captures
    win.tabs.setCurrentWidget(win.dashboard)
    _pump(app, 12)
    _save_widget(win, "ui-dashboard-dark.jpg", 1060)

    win.tabs.setCurrentWidget(win.servers)
    _pump(app, 8)
    _save_widget(win, "ui-servers-dark.jpg", 980)

    win.tabs.setCurrentWidget(win.config_editor)
    _sanitize_paths(win.config_editor)
    _pump(app, 8)
    _save_widget(win, "ui-config-dark.jpg", 980)

    win.tabs.setCurrentWidget(win.operations)
    for op_line in (
        "[INFO] Starting indexing of 6 MCP servers",
        "[INFO] [github] Done (35 tools)",
        "[WARNING] [playwright] Slow response (612 ms)",
        "[ERROR] [fetch] connection timeout after 30s",
        "[INFO] Indexing complete: 6 servers, 92 tools indexed, 1 failures",
    ):
        win.operations._append_output(op_line)
    _pump(app, 8)
    _save_widget(win, "ui-operations-dark.jpg", 980)

    win.tabs.setCurrentWidget(win.logs)
    _pump(app, 8)
    _save_widget(win, "ui-logs-dark.jpg", 980)

    win.tabs.setCurrentWidget(win.settings)
    win.settings.set_connection_status({"reachable": True, "health": {"status": "ok"}, "latency_ms": 12.4, "auth_required": False, "url": "http://127.0.0.1:18000/health", "version": "0.3.1"})
    _sanitize_paths(win.settings)
    _pump(app, 8)
    _save_widget(win, "ui-settings-dark.jpg", 980)

    # Light captures
    win._select_theme("light")
    _pump(app, 12)
    win.tabs.setCurrentWidget(win.dashboard)
    _pump(app, 12)
    _save_widget(win, "ui-dashboard-light.jpg", 1060)

    win.tabs.setCurrentWidget(win.settings)
    _sanitize_paths(win.settings)
    _pump(app, 8)
    _save_widget(win, "ui-settings-light.jpg", 980)

    # Onboarding dialogs (Dark)
    win._select_theme("dark")
    _pump(app, 6)
    prereq = PrereqPage(paths)
    prereq.resize(760, 460)
    prereq.show()
    _sanitize_paths(prereq)
    _pump(app, 8)
    _save_widget(prereq, "ui-prereq-dark.jpg", 760)
    prereq.hide()

    wizard = SetupWizard(paths)
    wizard.resize(760, 540)
    wizard.show()
    _sanitize_paths(wizard)
    _pump(app, 8)
    _save_widget(wizard, "ui-wizard-dark.jpg", 760)
    wizard.hide()

    _Runner.running = _orig_running
    win._force_quit = True
    win.hide()
    import shutil as _shutil
    _shutil.rmtree(_TMP_ROOT, ignore_errors=True)
    os._exit(0)


if __name__ == "__main__":
    raise SystemExit(main())
