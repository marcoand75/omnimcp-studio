"""Dashboard homepage: service controls, KPI strip, per-MCP charts and tables.

Statistics come from the engine's live HTTP `/stats` endpoint (when running
locally or over the LAN) and fall back to persisted `usage_stats.json` when
stopped — zero Qdrant file-lock conflicts and zero UI blocking.
"""

from __future__ import annotations

import re
import time
from datetime import datetime

from PySide6.QtCharts import QChartView
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QScrollArea,
    QSplitter,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import i18n, stats, theme
from ..bus import LogBus
from ..config import AppPaths
from ..monitor import display_urls
from ..runner import Runner
from .widgets import (
    SortItem,
    StatusPill,
    StatusPillDelegate,
    Tile,
    configure_table,
    make_bar_chart,
    make_hourly_chart,
    make_pie_chart,
    mutate_table,
    sync_splitter_orientation,
)

# --- patterns parsed from live process logs (fallback / instant feedback) ---
RE_REQUEST = re.compile(r'"(?:POST|GET) /mcp HTTP/[\d.]+" (\d{3})')
RE_SERVER_TOOLS = re.compile(r"^\[(.+?)\] Found (\d+) tools")
RE_DISCOVERED = re.compile(r"Retrieved (\d+) tools from MCP server '?([^'\s]+)'?")
RE_BG_TOOL = re.compile(
    r"Processing background tool task \S+ for tool '([^']+)' on server '([^']+)'"
)
RE_FG_TOOL = re.compile(
    r"Tool call \[([^/\]]+)/([^\]]+)\] (ok|error|timeout|failed) \((\d+)ms\)"
)

#: Custom Qt role: request ID in the activity table.
ROLE_RID = int(Qt.ItemDataRole.UserRole) + 1


def _short_ts(iso_str: str) -> str:
    """Format ISO timestamp compactly for table cells."""
    if not iso_str:
        return "—"
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        local_dt = dt.astimezone()
        return local_dt.strftime("%d/%m %H:%M")
    except Exception:
        return iso_str[:16].replace("T", " ")


def _fmt_ms(ms: float) -> str:
    if ms <= 0:
        return "—"
    if ms >= 1000:
        return f"{ms / 1000:.2f}s"
    return f"{ms:.0f}ms"


class DashboardView(QWidget):
    """Main homepage: clear status, service controls, per-MCP charts and tables."""

    quick_action = Signal(str)

    def __init__(self, paths: AppPaths, runner: Runner, bus: LogBus, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner
        self.bus = bus
        self._palette = theme.chart_palette(paths.theme)
        self._external_online = False
        self._stats_snapshot: dict | None = None
        self._stats_source = "none"  # live | external | disk | none

        # Sparkline histories
        self._hist_requests: list[float] = []
        self._hist_errors: list[float] = []
        self._hist_tool_calls: list[float] = []

        # Live session counters (parsed from logs for instant feedback)
        self._requests = 0
        self._tool_calls = 0
        self._ops_total = 0
        self._ops_ok = 0
        self._ops_errors = 0
        self._tool_usage: dict[str, dict] = {}
        self._server_tools: dict[str, int] = {}
        self._active_rid: int | None = None
        self._pending_ids: set[int] = set()
        self._started_at: dict[int, float] = {}
        self._counts: dict[str, int] = {"total": 0, "active": 0, "ignored": 0}
        self._last_chart_sig: tuple | None = None
        self._group_titles: list[tuple[QGroupBox, str]] = []
        self._captions: list[tuple[QLabel, str]] = []

        # Outer scrollable canvas so everything breathes nicely at smaller heights
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(scroll)

        canvas = QWidget()
        root = QVBoxLayout(canvas)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)
        scroll.setWidget(canvas)

        root.addWidget(self._controls_panel())
        root.addLayout(self._tile_grid())
        root.addLayout(self._charts_row())

        self._splitter = QSplitter(Qt.Orientation.Horizontal)
        self._splitter.setChildrenCollapsible(False)
        self._splitter.setHandleWidth(6)
        self._splitter.addWidget(self._master_tabs())
        self._splitter.addWidget(self._detail_column())
        self._splitter.setStretchFactor(0, 7)
        self._splitter.setStretchFactor(1, 4)
        self._splitter.setSizes([780, 400])
        root.addWidget(self._splitter, 1)

        bus.request_added.connect(self._on_request_added)
        bus.request_updated.connect(self._on_request_updated)
        bus.line.connect(self._on_line)
        runner.started.connect(self._on_runner_started)
        runner.progress.connect(self._on_progress)
        runner.finished.connect(self._on_runner_finished)
        runner.data_changed.connect(self.refresh_data)
        runner.phase.connect(self._on_phase)
        runner.ready.connect(self._on_ready)

        self._apply_refresh_interval(paths.refresh_seconds)

    # ------------------------------------------------------------- sections
    def _controls_panel(self) -> QGroupBox:
        """Top hero bar: status pill, plain-language hint, URL and main actions."""
        panel = QGroupBox(i18n.tr("detail.controls"))
        self._group_titles.append((panel, "detail.controls"))
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        top_row = QHBoxLayout()
        top_row.setSpacing(10)

        left_box = QVBoxLayout()
        left_box.setSpacing(3)
        status_line = QHBoxLayout()
        status_line.setSpacing(8)
        self.state_label = StatusPill(i18n.tr("dash.state.stopped"), "neutral")
        status_line.addWidget(self.state_label)
        self.source_badge = StatusPill(i18n.tr("dash.source.none"), "neutral")
        status_line.addWidget(self.source_badge)
        status_line.addStretch(1)
        left_box.addLayout(status_line)

        self.hero_info = QLabel()
        self.hero_info.setObjectName("monoMuted")
        self.hero_info.setWordWrap(True)
        left_box.addWidget(self.hero_info)

        self.phase = QLabel()
        self.phase.setObjectName("muted")
        self.phase.setWordWrap(True)
        left_box.addWidget(self.phase)
        top_row.addLayout(left_box, 1)

        buttons = QHBoxLayout()
        buttons.setSpacing(6)
        self.run_button = QPushButton(i18n.tr("act.start_server"))
        self.run_button.setObjectName("primary")
        self.run_button.clicked.connect(self._on_run_clicked)
        self.restart_button = QPushButton(i18n.tr("act.restart"))
        self.restart_button.clicked.connect(lambda: self.quick_action.emit("restart"))
        self.index_button = QPushButton(i18n.tr("act.index"))
        self.index_button.clicked.connect(lambda: self.quick_action.emit("index"))
        self.copy_url_button = QPushButton(i18n.tr("net.copy_url"))
        self.copy_url_button.setObjectName("flat")
        self.copy_url_button.clicked.connect(lambda: self.quick_action.emit("copy_url"))
        self.connect_button = QPushButton(i18n.tr("net.connect_btn"))
        self.connect_button.setObjectName("flat")
        self.connect_button.clicked.connect(lambda: self.quick_action.emit("connect_guide"))
        self.refresh_button = QPushButton(i18n.tr("dash.refresh"))
        self.refresh_button.setObjectName("flat")
        self.refresh_button.clicked.connect(self.refresh_data)
        for btn in (
            self.run_button,
            self.restart_button,
            self.index_button,
            self.copy_url_button,
            self.connect_button,
            self.refresh_button,
        ):
            buttons.addWidget(btn)
        top_row.addLayout(buttons)
        layout.addLayout(top_row)

        self.guard_hint = QLabel()
        self.guard_hint.setObjectName("muted")
        self.guard_hint.setWordWrap(True)
        layout.addWidget(self.guard_hint)

        self._refresh_hero_info()
        self._update_guards()
        return panel

    def _tile(self, key: str, *, sparkline: bool = False) -> Tile:
        return Tile(i18n.tr(key), theme_name=self.paths.theme, sparkline=sparkline)

    def _tile_grid(self) -> QGridLayout:
        grid = QGridLayout()
        grid.setSpacing(8)
        self.tile_active = self._tile("dash.servers.active")
        self.tile_indexed_tools = self._tile("dash.tools.indexed")
        self.tile_requests = self._tile("dash.requests", sparkline=True)
        self.tile_tool_calls = self._tile("dash.toolcalls", sparkline=True)
        self.tile_errors = self._tile("dash.errors", sparkline=True)
        self.tile_latency = self._tile("dash.latency.avg")
        # Legacy aliases kept for callers that inspect tile_ignored/tile_total
        self.tile_ignored = self._tile("dash.servers.ignored")
        self.tile_total = self._tile("dash.servers.total")
        self.tile_ignored.setVisible(False)
        self.tile_total.setVisible(False)

        self._tile_keys = [
            (self.tile_active, "dash.servers.active"),
            (self.tile_indexed_tools, "dash.tools.indexed"),
            (self.tile_requests, "dash.requests"),
            (self.tile_tool_calls, "dash.toolcalls"),
            (self.tile_errors, "dash.errors"),
            (self.tile_latency, "dash.latency.avg"),
        ]
        for index, (tile, _key) in enumerate(self._tile_keys):
            grid.addWidget(tile, 0, index)
        return grid

    def _charts_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(10)

        self.chart_servers_box = QGroupBox(i18n.tr("dash.chart.per_server"))
        self._group_titles.append((self.chart_servers_box, "dash.chart.per_server"))
        cs_layout = QVBoxLayout(self.chart_servers_box)
        cs_layout.setContentsMargins(6, 6, 6, 6)
        self.chart_servers_host = QVBoxLayout()
        cs_layout.addLayout(self.chart_servers_host)
        self.chart_servers_empty = QLabel(i18n.tr("dash.chart.per_server.empty"))
        self.chart_servers_empty.setObjectName("faint")
        self.chart_servers_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.chart_servers_empty.setWordWrap(True)
        self.chart_servers_empty.setMinimumHeight(180)
        cs_layout.addWidget(self.chart_servers_empty)

        self.chart_hourly_box = QGroupBox(i18n.tr("dash.chart.hourly"))
        self._group_titles.append((self.chart_hourly_box, "dash.chart.hourly"))
        ch_layout = QVBoxLayout(self.chart_hourly_box)
        ch_layout.setContentsMargins(6, 6, 6, 6)
        self.chart_hourly_host = QVBoxLayout()
        ch_layout.addLayout(self.chart_hourly_host)

        self.chart_share_box = QGroupBox(i18n.tr("dash.chart.share"))
        self._group_titles.append((self.chart_share_box, "dash.chart.share"))
        cp_layout = QVBoxLayout(self.chart_share_box)
        cp_layout.setContentsMargins(6, 6, 6, 6)
        self.pie_host = QVBoxLayout()
        cp_layout.addLayout(self.pie_host)

        row.addWidget(self.chart_servers_box, 6)
        row.addWidget(self.chart_hourly_box, 5)
        row.addWidget(self.chart_share_box, 4)
        return row

    def _master_tabs(self) -> QTabWidget:
        """Left workspace tabs: Per-MCP stats, Top tools, Activity log."""
        self.data_tabs = QTabWidget()
        self.data_tabs.addTab(self._servers_panel(), i18n.tr("dash.servers.table"))
        self.data_tabs.addTab(self._usage_panel(), i18n.tr("dash.usage.tools"))
        self.data_tabs.addTab(self._activity_panel(), i18n.tr("dash.activity"))
        return self.data_tabs

    def _servers_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        self.servers_table = QTableWidget(0, 8)
        self.servers_table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.server"),
            i18n.tr("dash.col.status"),
            i18n.tr("dash.col.type"),
            i18n.tr("dash.col.tools"),
            i18n.tr("dash.col.calls"),
            i18n.tr("dash.col.errors"),
            i18n.tr("dash.col.latency"),
            i18n.tr("dash.col.last"),
        ])
        configure_table(self.servers_table, mono_columns=(3, 4, 5, 6, 7))
        header = self.servers_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)
        self.servers_table.setColumnWidth(1, 96)
        self.servers_table.setColumnWidth(2, 64)
        self.servers_table.setColumnWidth(3, 60)
        self.servers_table.setColumnWidth(4, 78)
        self.servers_table.setColumnWidth(5, 62)
        self.servers_table.setColumnWidth(6, 76)
        self.servers_table.setColumnWidth(7, 100)
        self.servers_table.setMinimumHeight(250)
        self.servers_table.setItemDelegateForColumn(1, StatusPillDelegate(self.servers_table))
        self.servers_table.itemSelectionChanged.connect(self._update_server_detail)
        layout.addWidget(self.servers_table, 1)

        self.servers_hint = QLabel(i18n.tr("dash.servers.hint"))
        self.servers_hint.setObjectName("muted")
        self.servers_hint.setWordWrap(True)
        layout.addWidget(self.servers_hint)
        return panel

    def _usage_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        self.usage_table = QTableWidget(0, 6)
        self.usage_table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.tool"),
            i18n.tr("dash.col.server"),
            i18n.tr("dash.col.calls"),
            i18n.tr("dash.col.errors"),
            i18n.tr("dash.col.latency"),
            i18n.tr("dash.col.last"),
        ])
        configure_table(self.usage_table, mono_columns=(2, 3, 4, 5))
        header = self.usage_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.usage_table.setColumnWidth(2, 78)
        self.usage_table.setColumnWidth(3, 62)
        self.usage_table.setColumnWidth(4, 76)
        self.usage_table.setColumnWidth(5, 100)
        self.usage_table.setMinimumHeight(220)
        layout.addWidget(self.usage_table, 1)

        self.usage_hint = QLabel(i18n.tr("dash.usage.empty"))
        self.usage_hint.setObjectName("muted")
        self.usage_hint.setWordWrap(True)
        layout.addWidget(self.usage_hint)
        return panel

    def _activity_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        self.ops_summary = QLabel(i18n.tr("dash.ops.summary").format(total=0, ok=0, errors=0))
        self.ops_summary.setObjectName("muted")
        layout.addWidget(self.ops_summary)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.time"),
            i18n.tr("dash.col.action"),
            i18n.tr("dash.col.status"),
            i18n.tr("dash.col.duration"),
            i18n.tr("dash.col.detail"),
        ])
        configure_table(self.table, mono_columns=(0, 3))
        header = self.table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnWidth(0, 86)
        self.table.setColumnWidth(2, 108)
        self.table.setColumnWidth(3, 76)
        self.table.setMinimumHeight(200)
        self.table.setItemDelegateForColumn(2, StatusPillDelegate(self.table))
        layout.addWidget(self.table, 1)
        return panel

    def _detail_column(self) -> QWidget:
        column = QWidget()
        layout = QVBoxLayout(column)
        layout.setContentsMargins(6, 0, 0, 0)
        layout.setSpacing(10)
        layout.addWidget(self._detail_panel())
        layout.addWidget(self._monitor_panel())
        layout.addStretch(1)
        return column

    def _detail_panel(self) -> QGroupBox:
        panel = QGroupBox(i18n.tr("dash.detail.title"))
        self._group_titles.append((panel, "dash.detail.title"))
        layout = QVBoxLayout(panel)
        layout.setSpacing(6)

        self.detail_empty = QLabel(i18n.tr("dash.detail.empty"))
        self.detail_empty.setObjectName("faint")
        self.detail_empty.setWordWrap(True)
        layout.addWidget(self.detail_empty)

        self.detail_name = QLabel()
        self.detail_name.setObjectName("h2")
        self.detail_name.setWordWrap(True)
        layout.addWidget(self.detail_name)

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(5)
        grid.setColumnStretch(1, 1)
        self.detail_type = self._kv_row(grid, 0, "dash.detail.type")
        self.detail_state = self._kv_row(grid, 1, "dash.detail.state")
        self.detail_tools = self._kv_row(grid, 2, "dash.detail.tools")
        self.detail_calls = self._kv_row(grid, 3, "dash.col.calls")
        self.detail_errors = self._kv_row(grid, 4, "dash.col.errors")
        self.detail_latency = self._kv_row(grid, 5, "dash.col.latency")
        self.detail_last_tool = self._kv_row(grid, 6, "dash.detail.last_tool")
        self.detail_target = self._kv_row(grid, 7, "dash.detail.target")
        layout.addLayout(grid)

        self.detail_last_err = QLabel()
        self.detail_last_err.setObjectName("faint")
        self.detail_last_err.setWordWrap(True)
        self.detail_last_err.setVisible(False)
        layout.addWidget(self.detail_last_err)
        return panel

    def _monitor_panel(self) -> QGroupBox:
        panel = QGroupBox(i18n.tr("dash.monitor.title"))
        self._group_titles.append((panel, "dash.monitor.title"))
        layout = QVBoxLayout(panel)
        layout.setSpacing(6)

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(5)
        grid.setColumnStretch(1, 1)
        self.monitor_target = self._kv_row(grid, 0, "dash.monitor.target")
        self.monitor_lan = self._kv_row(grid, 1, "net.lan_url")
        self.monitor_auth = self._kv_row(grid, 2, "net.auth.label")
        self.monitor_engine = self._kv_row(grid, 3, "dash.monitor.engine")
        self.monitor_uptime = self._kv_row(grid, 4, "dash.monitor.uptime")
        self.monitor_queue = self._kv_row(grid, 5, "dash.monitor.queue")
        layout.addLayout(grid)

        self.recent_err_label = QLabel()
        self.recent_err_label.setObjectName("faint")
        self.recent_err_label.setWordWrap(True)
        layout.addWidget(self.recent_err_label)

        quick_row = QHBoxLayout()
        self.open_logs_btn = QPushButton(i18n.tr("tab.logs"))
        self.open_logs_btn.setObjectName("flat")
        self.open_logs_btn.clicked.connect(lambda: self.quick_action.emit("open_logs"))
        self.open_settings_btn = QPushButton(i18n.tr("tab.settings"))
        self.open_settings_btn.setObjectName("flat")
        self.open_settings_btn.clicked.connect(lambda: self.quick_action.emit("open_settings"))
        quick_row.addWidget(self.open_logs_btn)
        quick_row.addWidget(self.open_settings_btn)
        quick_row.addStretch(1)
        layout.addLayout(quick_row)
        return panel

    def _kv_row(self, grid: QGridLayout, row: int, key: str) -> QLabel:
        caption = QLabel(i18n.tr(key))
        caption.setObjectName("muted")
        self._captions.append((caption, key))
        value = QLabel("—")
        value.setObjectName("mono")
        value.setWordWrap(True)
        value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        grid.addWidget(caption, row, 0)
        grid.addWidget(value, row, 1)
        return value

    # -------------------------------------------------------- stats syncing
    def apply_stats_snapshot(self, snapshot: dict, *, source: str = "live") -> None:
        """Apply live `/stats` JSON or disk `usage_stats.json` snapshot."""
        self._stats_snapshot = snapshot
        self._stats_source = source
        # Merge known tool counts from snapshot
        for name, sdata in (snapshot.get("servers") or {}).items():
            idx_tools = int(sdata.get("indexed_tools", 0) or 0)
            if idx_tools > 0:
                self._server_tools[name] = idx_tools
        self.refresh_data()

    def _merged_server_stats(self) -> dict[str, dict]:
        """Combine snapshot per-server stats with any live log counters."""
        merged: dict[str, dict] = {}
        snap = self._stats_snapshot or {}
        for name, raw in (snap.get("servers") or {}).items():
            merged[name] = dict(raw)
        for name, count in self._server_tools.items():
            entry = merged.setdefault(name, {"server": name, "state": "stopped", "calls": 0, "ok": 0, "errors": 0, "avg_ms": 0.0, "last_used": "", "last_tool": "", "last_error": "", "indexed_tools": 0})
            if not entry.get("indexed_tools"):
                entry["indexed_tools"] = count
        return merged

    def _merged_top_tools(self) -> list[dict]:
        """Return sorted top tools from snapshot, falling back to session log parsing."""
        snap = self._stats_snapshot or {}
        snap_tools = snap.get("top_tools") or []
        if snap_tools:
            return list(snap_tools)
        out = []
        for tool, data in self._tool_usage.items():
            out.append({
                "tool": tool,
                "server": data.get("server", ""),
                "calls": int(data.get("count", 0)),
                "errors": int(data.get("errors", 0)),
                "avg_ms": float(data.get("avg_ms", 0.0)),
                "last_used": data.get("last", ""),
            })
        out.sort(key=lambda item: (-item["calls"], item["server"], item["tool"]))
        return out

    # -------------------------------------------------------------- refresh
    def refresh_data(self) -> None:
        counts = stats.config_counts(self.paths)
        self._counts = counts
        snap = self._stats_snapshot or {}
        totals = snap.get("totals") or {}
        session = snap.get("session") or {}

        # Source pill
        source_map = {
            "live": ("dash.source.live", "success"),
            "external": ("dash.source.external", "info"),
            "disk": ("dash.source.disk", "neutral"),
            "none": ("dash.source.none", "neutral"),
        }
        src_key, src_kind = source_map.get(self._stats_source, ("dash.source.none", "neutral"))
        self.source_badge.set_text(i18n.tr(src_key))
        self.source_badge.set_kind(src_kind)

        total_indexed_tools = int(snap.get("indexed_tools_count", 0) or sum(self._server_tools.values()))
        total_requests = int(totals.get("requests", 0) or 0) or self._requests
        total_searches = int(totals.get("searches", 0) or 0)
        total_calls = int(totals.get("tool_calls", 0) or 0) or self._tool_calls
        total_errors = int(totals.get("tool_errors", 0) or 0) + (0 if totals else self.bus.errors)
        avg_ms = float(totals.get("avg_ms", 0.0) or 0.0)
        error_rate = float(totals.get("error_rate", 0.0) or 0.0)

        self.tile_active.set_value(
            counts["active"],
            i18n.tr("dash.tile.of").format(value=counts["active"], total=counts["total"]),
        )
        self.tile_indexed_tools.set_value(
            total_indexed_tools,
            i18n.tr("dash.tile.indexed_hint").format(ignored=counts["ignored"]),
        )

        self._hist_requests = (self._hist_requests + [float(total_requests)])[-24:]
        self._hist_tool_calls = (self._hist_tool_calls + [float(total_calls)])[-24:]
        self._hist_errors = (self._hist_errors + [float(total_errors)])[-24:]

        self.tile_requests.set_value(
            total_requests,
            i18n.tr("dash.tile.searches").format(count=total_searches),
        )
        self.tile_requests.set_history(self._hist_requests)

        sess_calls = int(session.get("tool_calls", 0) or 0) or self._tool_calls
        self.tile_tool_calls.set_value(
            total_calls,
            i18n.tr("dash.tile.session").format(count=sess_calls),
        )
        self.tile_tool_calls.set_history(self._hist_tool_calls)

        err_color = self._palette["danger"] if total_errors > 0 else None
        self.tile_errors.set_value(
            total_errors,
            i18n.tr("dash.tile.error_rate").format(rate=f"{error_rate:.1f}"),
            color=err_color,
        )
        self.tile_errors.set_history(self._hist_errors)

        self.tile_latency.set_value(
            _fmt_ms(avg_ms),
            i18n.tr("dash.tile.latency_hint"),
        )

        self._fill_servers_table()
        self._fill_usage_table()
        self._rebuild_charts(counts)
        self._refresh_monitor()
        self._refresh_hero_info()
        self._update_guards()
        self._update_server_detail()

    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

    def _wrap_chart(self, chart, height: int = 195) -> QChartView:
        view = QChartView(chart)
        view.setFixedHeight(height)
        view.setRenderHint(QPainter.RenderHint.Antialiasing)
        view.setStyleSheet(
            f"background: {theme.chart_palette(self.paths.theme)['background']};"
            f"border: none; border-radius: {theme.metric('radius_md')}px;"
        )
        return view

    def _rebuild_charts(self, counts: dict) -> None:
        merged = self._merged_server_stats()
        used = sorted(
            [(name, int(info.get("calls", 0))) for name, info in merged.items() if int(info.get("calls", 0)) > 0],
            key=lambda kv: (-kv[1], kv[0]),
        )[:8]
        indexed_bars = sorted(
            [(name, int(info.get("indexed_tools", 0))) for name, info in merged.items() if int(info.get("indexed_tools", 0)) > 0],
            key=lambda kv: (-kv[1], kv[0]),
        )[:8] if not used else []
        hourly = (self._stats_snapshot or {}).get("hourly") or []
        if not hourly:
            hourly = [{"label": f"{h:02d}:00", "tool_calls": 0, "errors": 0} for h in range(24)]
        running_count = sum(1 for info in merged.values() if info.get("state") == "running")
        active_idle = max(counts["active"] - running_count, 0)
        sig = (
            self.paths.theme,
            i18n.translator.language,
            tuple(used),
            tuple(indexed_bars),
            tuple((h.get("label", ""), int(h.get("tool_calls", 0)), int(h.get("errors", 0))) for h in hourly),
            running_count,
            active_idle,
            int(counts["ignored"]),
        )
        # Skip recreating QtCharts views when nothing changed (prevents 5s polling flicker).
        if sig == self._last_chart_sig:
            return
        self._last_chart_sig = sig

        # 1. Per-MCP server calls bar chart (top 8 used servers)
        self._clear_layout(self.chart_servers_host)
        if used:
            self.chart_servers_empty.setVisible(False)
            # Horizontal bar displays top item at the bottom unless reversed
            bar_data = {name: val for name, val in reversed(used)}
            chart = make_bar_chart(
                bar_data,
                self.paths.theme,
                series_label=i18n.tr("dash.col.calls"),
                color_key="accent",
                horizontal=True,
            )
            self.chart_servers_host.addWidget(self._wrap_chart(chart, 195))
        else:
            # Show indexed tools per server if no calls yet, otherwise friendly empty text
            if indexed_bars:
                self.chart_servers_empty.setVisible(False)
                bar_data = {name: val for name, val in reversed(indexed_bars)}
                chart = make_bar_chart(
                    bar_data,
                    self.paths.theme,
                    title=i18n.tr("dash.chart.tools_fallback"),
                    series_label=i18n.tr("dash.col.tools"),
                    color_key="teal",
                    horizontal=True,
                )
                self.chart_servers_host.addWidget(self._wrap_chart(chart, 195))
            else:
                self.chart_servers_empty.setText(i18n.tr("dash.chart.per_server.empty"))
                self.chart_servers_empty.setVisible(True)

        # 2. 24-hour activity chart
        self._clear_layout(self.chart_hourly_host)
        hourly_chart = make_hourly_chart(
            hourly,
            self.paths.theme,
            calls_label=i18n.tr("dash.col.calls"),
            errors_label=i18n.tr("dash.col.errors"),
        )
        self.chart_hourly_host.addWidget(self._wrap_chart(hourly_chart, 195))

        # 3. Donut chart: server status breakdown
        self._clear_layout(self.pie_host)
        pie_data = {}
        if running_count:
            pie_data[i18n.tr("dash.pie.running")] = running_count
        if active_idle:
            pie_data[i18n.tr("dash.pie.idle")] = active_idle
        if counts["ignored"]:
            pie_data[i18n.tr("dash.pie.ignored")] = counts["ignored"]
        if not pie_data:
            pie_data[i18n.tr("dash.pie.empty")] = 1
        pie = make_pie_chart(pie_data, self.paths.theme, title="")
        self.pie_host.addWidget(self._wrap_chart(pie, 215))

    def _fill_servers_table(self) -> None:
        rows = stats.server_rows(self.paths)
        merged = self._merged_server_stats()
        selected = None
        cur_row = self.servers_table.currentRow()
        if cur_row >= 0:
            cur_item = self.servers_table.item(cur_row, 0)
            if cur_item is not None:
                selected = cur_item.data(Qt.ItemDataRole.UserRole)

        def fill() -> None:
            self.servers_table.setRowCount(0)
            for row in rows:
                name = row["name"]
                info = merged.get(name, {})
                tools = info.get("indexed_tools") or self._server_tools.get(name)
                calls = int(info.get("calls", 0) or 0)
                errors = int(info.get("errors", 0) or 0)
                avg_ms = float(info.get("avg_ms", 0.0) or 0.0)
                last_used = info.get("last_used", "")
                rt_state = "ignored" if not row["active"] else info.get("state", "stopped")

                index_row = self.servers_table.rowCount()
                self.servers_table.insertRow(index_row)

                item = QTableWidgetItem(name)
                item.setData(Qt.ItemDataRole.UserRole, name)
                self.servers_table.setItem(index_row, 0, item)

                st_label, st_kind = {
                    "running": (i18n.tr("state.running"), "success"),
                    "starting": (i18n.tr("state.starting"), "warn"),
                    "failed": (i18n.tr("state.failed"), "danger"),
                    "ignored": (i18n.tr("state.inactive"), "neutral"),
                }.get(rt_state, (i18n.tr("state.ready"), "info"))
                state_item = QTableWidgetItem(st_label)
                state_item.setData(Qt.ItemDataRole.UserRole, st_kind)
                state_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.servers_table.setItem(index_row, 1, state_item)

                kind = QTableWidgetItem(row["type"])
                kind.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.servers_table.setItem(index_row, 2, kind)

                t_item = SortItem(str(tools) if tools else "—", sort_key=tools or -1)
                t_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                t_item.setFont(theme.mono_font(9))
                self.servers_table.setItem(index_row, 3, t_item)

                c_item = SortItem(str(calls), sort_key=calls)
                c_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                c_item.setFont(theme.mono_font(9))
                self.servers_table.setItem(index_row, 4, c_item)

                e_item = SortItem(str(errors), sort_key=errors)
                e_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                e_item.setFont(theme.mono_font(9))
                if errors > 0:
                    e_item.setForeground(self._danger_brush())
                self.servers_table.setItem(index_row, 5, e_item)

                l_item = SortItem(_fmt_ms(avg_ms), sort_key=avg_ms)
                l_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                l_item.setFont(theme.mono_font(9))
                self.servers_table.setItem(index_row, 6, l_item)

                u_item = SortItem(_short_ts(last_used), sort_key=last_used)
                u_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                u_item.setFont(theme.mono_font(9))
                self.servers_table.setItem(index_row, 7, u_item)

            if not rows:
                self.servers_table.setRowCount(1)
                item = QTableWidgetItem(i18n.tr("dash.servers.empty"))
                self.servers_table.setItem(0, 0, item)

        mutate_table(self.servers_table, fill)

        if selected:
            for r in range(self.servers_table.rowCount()):
                it = self.servers_table.item(r, 0)
                if it is not None and it.data(Qt.ItemDataRole.UserRole) == selected:
                    self.servers_table.selectRow(r)
                    break
        elif rows and self.servers_table.rowCount() > 0:
            self.servers_table.selectRow(0)

    @staticmethod
    def _danger_brush():
        from PySide6.QtGui import QBrush, QColor
        return QBrush(QColor(theme.token("danger")))

    def _fill_usage_table(self) -> None:
        top = self._merged_top_tools()[:30]

        def fill() -> None:
            self.usage_table.setRowCount(0)
            for item in top:
                r = self.usage_table.rowCount()
                self.usage_table.insertRow(r)
                self.usage_table.setItem(r, 0, QTableWidgetItem(str(item.get("tool", ""))))
                self.usage_table.setItem(r, 1, QTableWidgetItem(str(item.get("server", ""))))
                calls = int(item.get("calls", 0))
                c_item = SortItem(str(calls), sort_key=calls)
                c_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                c_item.setFont(theme.mono_font(9))
                self.usage_table.setItem(r, 2, c_item)
                errors = int(item.get("errors", 0))
                e_item = SortItem(str(errors), sort_key=errors)
                e_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                e_item.setFont(theme.mono_font(9))
                if errors > 0:
                    e_item.setForeground(self._danger_brush())
                self.usage_table.setItem(r, 3, e_item)
                avg_ms = float(item.get("avg_ms", 0.0))
                l_item = SortItem(_fmt_ms(avg_ms), sort_key=avg_ms)
                l_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                l_item.setFont(theme.mono_font(9))
                self.usage_table.setItem(r, 4, l_item)
                u_item = SortItem(_short_ts(str(item.get("last_used", ""))), sort_key=str(item.get("last_used", "")))
                u_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                u_item.setFont(theme.mono_font(9))
                self.usage_table.setItem(r, 5, u_item)

        mutate_table(self.usage_table, fill)
        self.usage_hint.setVisible(not top)

    # -------------------------------------------------------------- status
    def _refresh_hero_info(self) -> None:
        urls = display_urls(self.paths.host, self.paths.port, self.paths.transport)
        if urls["transport"] == "http":
            parts = [urls["local_url"]]
            if urls["is_network"] and urls["lan_url"]:
                parts.append(f"LAN: {urls['lan_url']}")
            self.hero_info.setText("  ·  ".join(parts))
        else:
            self.hero_info.setText(f"stdio  ·  {self.paths.omnimcp_dir}")

    def _refresh_monitor(self) -> None:
        urls = display_urls(self.paths.host, self.paths.port, self.paths.transport)
        self.monitor_target.setText(urls["local_url"])
        self.monitor_lan.setText(urls["lan_url"] if urls["lan_url"] else i18n.tr("net.local_only"))

        has_token = bool(self.paths.auth_token())
        if urls["transport"] == "stdio":
            self.monitor_auth.setText("—")
            self.monitor_auth.setStyleSheet("")
        elif has_token:
            self.monitor_auth.setText(i18n.tr("net.auth.on"))
            self.monitor_auth.setStyleSheet(f"color: {theme.token('success')};")
        elif urls["is_network"]:
            self.monitor_auth.setText(i18n.tr("net.auth.open_warn"))
            self.monitor_auth.setStyleSheet(f"color: {theme.token('warn')};")
        else:
            self.monitor_auth.setText(i18n.tr("net.auth.off_local"))
            self.monitor_auth.setStyleSheet("")

        engine_ok = self.paths.omnimcp_exe.exists()
        self.monitor_engine.setText(
            i18n.tr("dash.monitor.engine.ready") if engine_ok
            else i18n.tr("dash.monitor.engine.missing")
        )
        self.monitor_engine.setStyleSheet(
            f"color: {theme.token('success') if engine_ok else theme.token('warn')};"
        )

        snap = self._stats_snapshot or {}
        uptime_s = int(snap.get("uptime_s", 0) or 0)
        self.monitor_uptime.setText(i18n.fmt_duration(uptime_s) if uptime_s > 0 else "—")
        queue_val = int(snap.get("queue_size", 0) or len(self._pending_ids))
        self.monitor_queue.setText(i18n.fmt_number(queue_val))

        recent_errors = snap.get("recent_errors") or []
        if recent_errors:
            last = recent_errors[0]
            self.recent_err_label.setText(
                f"{i18n.tr('dash.last_error')}: [{last.get('server', '?')}/{last.get('tool', '?')}] "
                f"{str(last.get('message', ''))[:120]}"
            )
            self.recent_err_label.setStyleSheet(f"color: {theme.token('danger')};")
        else:
            self.recent_err_label.setText(i18n.tr("dash.no_recent_errors"))
            self.recent_err_label.setStyleSheet("")

    def _update_guards(self) -> None:
        engine_ok = self.paths.omnimcp_exe.exists()
        running = self.runner.running
        ready = running and self.runner.server_ready

        if ready:
            self.run_button.setText(i18n.tr("act.stop"))
            self.run_button.setObjectName("dangerCta")
            self.run_button.setEnabled(True)
            self.restart_button.setEnabled(True)
            self.index_button.setEnabled(False)
            self.guard_hint.setText(i18n.tr("guard.server.running"))
        elif running:
            self.run_button.setText(i18n.tr("act.stop"))
            self.run_button.setObjectName("dangerCta")
            self.run_button.setEnabled(True)
            self.restart_button.setEnabled(False)
            self.index_button.setEnabled(False)
            self.guard_hint.setText(i18n.tr("guard.busy"))
        elif self._external_online:
            self.run_button.setText(i18n.tr("act.start_server"))
            self.run_button.setObjectName("primary")
            self.run_button.setEnabled(False)
            self.restart_button.setEnabled(False)
            self.index_button.setEnabled(False)
            self.guard_hint.setText(i18n.tr("guard.server.external"))
        else:
            self.run_button.setText(i18n.tr("act.start_server"))
            self.run_button.setObjectName("primary")
            self.run_button.setEnabled(engine_ok)
            self.restart_button.setEnabled(False)
            self.index_button.setEnabled(engine_ok)
            self.guard_hint.setText("" if engine_ok else i18n.tr("guard.engine.missing"))
        self.run_button.style().unpolish(self.run_button)
        self.run_button.style().polish(self.run_button)
        self.guard_hint.setVisible(bool(self.guard_hint.text()))

    def _on_run_clicked(self) -> None:
        if self.runner.running:
            self.quick_action.emit("stop")
        else:
            self.quick_action.emit("start")

    def set_state(self, running: bool | None = None, working: bool | None = None, *, external: bool | None = None) -> None:
        if external is not None:
            self._external_online = external
        if running is None:
            running = self.runner.running or self._external_online
        if working is None:
            working = self.runner.running and not self.runner.server_ready
        if working:
            text, kind = i18n.tr("dash.state.working"), "warn"
        elif self._external_online and not self.runner.running:
            text, kind = i18n.tr("dash.state.external"), "info"
        elif running:
            text, kind = i18n.tr("dash.state.running"), "success"
        else:
            text, kind = i18n.tr("dash.state.stopped"), "neutral"
        self.state_label.set_text(text)
        self.state_label.set_kind(kind)
        self._update_guards()

    def _on_ready(self) -> None:
        self.set_state(running=True, working=False, external=False)
        self.phase.clear()

    def _on_progress(self, value: int, maximum: int) -> None:
        if maximum > 0 and isinstance(value, int):
            self.phase.setText(i18n.tr("op.progress").format(done=value, total=maximum))
        else:
            self.phase.setText(i18n.tr("dash.state.working"))

    # ------------------------------------------------------------- signals
    def _on_line(self, text: str) -> None:
        if '"/mcp' in text or "/mcp HTTP/" in text:
            if RE_REQUEST.search(text) is not None:
                self._requests += 1

        if match := RE_SERVER_TOOLS.search(text):
            name, tools = match.group(1), int(match.group(2))
            self._server_tools[name] = tools
            self._refresh_server_tool_cell(name, tools)

        if match := RE_DISCOVERED.search(text):
            tools, name = int(match.group(1)), match.group(2).strip()
            self._server_tools[name] = tools
            self._refresh_server_tool_cell(name, tools)

        if match := RE_BG_TOOL.search(text):
            tool, server = match.group(1), match.group(2)
            entry = self._tool_usage.setdefault(tool, {"server": server, "count": 0, "errors": 0, "avg_ms": 0.0, "last": ""})
            entry["count"] += 1
            entry["last"] = i18n.fmt_time(datetime.now())
            self._tool_calls += 1
            self._fill_usage_table()

        elif match := RE_FG_TOOL.search(text):
            server, tool, outcome, ms_str = match.group(1), match.group(2), match.group(3), match.group(4)
            entry = self._tool_usage.setdefault(tool, {"server": server, "count": 0, "errors": 0, "avg_ms": 0.0, "last": ""})
            entry["count"] += 1
            if outcome != "ok":
                entry["errors"] = entry.get("errors", 0) + 1
            entry["avg_ms"] = float(ms_str)
            entry["last"] = i18n.fmt_time(datetime.now())
            self._tool_calls += 1
            self._fill_usage_table()

    def _refresh_server_tool_cell(self, name: str, tools: int) -> None:
        for row in range(self.servers_table.rowCount()):
            item = self.servers_table.item(row, 0)
            if item is not None and item.text() == name:
                cell = self.servers_table.item(row, 3)
                if cell is not None:
                    cell.setText(str(tools))
                    if isinstance(cell, SortItem):
                        cell._sort_key = tools
                return

    def _activity_row(self, rid: int) -> int | None:
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item is not None and item.data(ROLE_RID) == rid:
                return row
        return None

    def _on_request_added(self, rid: int) -> None:
        self._pending_ids.add(rid)
        self._started_at[rid] = time.time()

        def add() -> None:
            row = self.table.rowCount()
            self.table.insertRow(row)
            stamp = SortItem(i18n.fmt_time(datetime.now()), sort_key=self._started_at[rid])
            stamp.setData(ROLE_RID, rid)
            stamp.setFont(theme.mono_font(9))
            self.table.setItem(row, 0, stamp)
            self.table.setItem(row, 1, QTableWidgetItem("…"))
            status = QTableWidgetItem(i18n.tr("run.running"))
            status.setData(Qt.ItemDataRole.UserRole, "info")
            status.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 2, status)
            duration = SortItem("0s", sort_key=0)
            duration.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            duration.setFont(theme.mono_font(9))
            self.table.setItem(row, 3, duration)
            self.table.setItem(row, 4, QTableWidgetItem("…"))

        mutate_table(self.table, add)
        self._ops_total += 1
        self._update_ops_summary()
        self._refresh_monitor()
        self.table.scrollToBottom()

    def _on_request_updated(self, rid: int, state: str, detail: str) -> None:
        self._pending_ids.discard(rid)
        row = self._activity_row(rid)
        if row is None:
            self._refresh_monitor()
            return

        def update() -> None:
            self.table.setItem(row, 1, QTableWidgetItem(detail))
            if state == "OK":
                text, kind = i18n.tr("run.finished"), "success"
            elif state.startswith("ERRORE"):
                text, kind = state, "danger"
            else:
                text, kind = state, "warn"
            status = QTableWidgetItem(text)
            status.setData(Qt.ItemDataRole.UserRole, kind)
            status.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 2, status)
            elapsed = max(int(time.time() - self._started_at.get(rid, time.time())), 0)
            duration = SortItem(i18n.fmt_duration(elapsed), sort_key=elapsed)
            duration.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            duration.setFont(theme.mono_font(9))
            self.table.setItem(row, 3, duration)

        mutate_table(self.table, update)
        if state == "OK":
            self._ops_ok += 1
        else:
            self._ops_errors += 1
        self._update_ops_summary()
        self._refresh_monitor()
        self.table.scrollToBottom()

    def _on_runner_started(self, task: str, rid: int) -> None:
        self._active_rid = rid
        self._started_at.setdefault(rid, time.time())
        row = self._activity_row(rid)
        if row is None:
            self._on_request_added(rid)
            row = self._activity_row(rid)
        if row is not None:
            self.table.setItem(row, 1, QTableWidgetItem(task))
        self.set_state(running=True, working=True)

    def _on_runner_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        self._active_rid = None
        self.set_state(running=self.runner.running or self._external_online, working=False)
        if ok:
            self.refresh_data()

    def _on_phase(self, text: str) -> None:
        self.phase.setText(text)
        if self._active_rid is None:
            return
        row = self._activity_row(self._active_rid)
        if row is not None:
            self.table.setItem(row, 4, QTableWidgetItem(text[:80]))

    def _update_ops_summary(self) -> None:
        self.ops_summary.setText(i18n.tr("dash.ops.summary").format(
            total=self._ops_total, ok=self._ops_ok, errors=self._ops_errors,
        ))

    # ------------------------------------------------------- server detail
    def _update_server_detail(self) -> None:
        row = self.servers_table.currentRow()
        item = self.servers_table.item(row, 0) if row >= 0 else None
        name = item.data(Qt.ItemDataRole.UserRole) if item is not None else None
        if not name:
            self.detail_empty.setVisible(True)
            self.detail_name.clear()
            for w in (
                self.detail_type, self.detail_state, self.detail_tools,
                self.detail_calls, self.detail_errors, self.detail_latency,
                self.detail_last_tool, self.detail_target,
            ):
                w.setText("—")
            self.detail_last_err.setVisible(False)
            return

        self.detail_empty.setVisible(False)
        self.detail_name.setText(str(name))
        servers = {r["name"]: r for r in stats.server_rows(self.paths)}
        data = servers.get(str(name))
        if data is None:
            return
        merged = self._merged_server_stats().get(str(name), {})
        self.detail_type.setText(str(data["type"]))
        st = "ignored" if not data["active"] else merged.get("state", "stopped")
        self.detail_state.setText({
            "running": i18n.tr("state.running"),
            "starting": i18n.tr("state.starting"),
            "failed": i18n.tr("state.failed"),
            "ignored": i18n.tr("state.inactive"),
        }.get(st, i18n.tr("state.ready")))
        self.detail_state.setStyleSheet(
            f"color: {theme.token('success') if st == 'running' else (theme.token('danger') if st == 'failed' else theme.token('muted'))};"
        )
        tools = merged.get("indexed_tools") or self._server_tools.get(str(name))
        self.detail_tools.setText(str(tools) if tools else "—")
        self.detail_calls.setText(str(int(merged.get("calls", 0) or 0)))
        errors = int(merged.get("errors", 0) or 0)
        self.detail_errors.setText(str(errors))
        self.detail_errors.setStyleSheet(f"color: {theme.token('danger')};" if errors > 0 else "")
        self.detail_latency.setText(_fmt_ms(float(merged.get("avg_ms", 0.0) or 0.0)))
        self.detail_last_tool.setText(merged.get("last_tool") or "—")
        self.detail_target.setText(str(data["target"]))

        last_err = merged.get("last_error", "")
        if last_err:
            self.detail_last_err.setText(f"{i18n.tr('dash.last_error')}: {last_err}")
            self.detail_last_err.setStyleSheet(f"color: {theme.token('danger')};")
            self.detail_last_err.setVisible(True)
        else:
            self.detail_last_err.setVisible(False)

    # ------------------------------------------------------------ timers
    def _apply_refresh_interval(self, seconds: int) -> None:
        if hasattr(self, "_timer"):
            self._timer.stop()
        timer = QTimer(self)
        timer.setInterval(max(seconds, 1) * 1000)
        timer.timeout.connect(self.refresh_data)
        if seconds > 0:
            timer.start()
        self._timer = timer

    def refresh_settings(self) -> None:
        self._apply_refresh_interval(self.paths.refresh_seconds)
        self._refresh_hero_info()
        self.refresh_data()

    def refresh_theme(self) -> None:
        self._palette = theme.chart_palette(self.paths.theme)
        for tile, _key in self._tile_keys:
            tile.refresh_theme(self.paths.theme)
        self._rebuild_charts(self._counts)
        self._refresh_monitor()
        self._update_server_detail()

    # ------------------------------------------------------------ i18n
    def retranslate(self) -> None:
        for group, key in self._group_titles:
            group.setTitle(i18n.tr(key))
        for label, key in self._captions:
            label.setText(i18n.tr(key))
        for tile, key in self._tile_keys:
            tile.set_title(i18n.tr(key))
        self.data_tabs.setTabText(0, i18n.tr("dash.servers.table"))
        self.data_tabs.setTabText(1, i18n.tr("dash.usage.tools"))
        self.data_tabs.setTabText(2, i18n.tr("dash.activity"))
        self.restart_button.setText(i18n.tr("act.restart"))
        self.index_button.setText(i18n.tr("act.index"))
        self.copy_url_button.setText(i18n.tr("net.copy_url"))
        self.connect_button.setText(i18n.tr("net.connect_btn"))
        self.refresh_button.setText(i18n.tr("dash.refresh"))
        self.open_logs_btn.setText(i18n.tr("tab.logs"))
        self.open_settings_btn.setText(i18n.tr("tab.settings"))
        self.servers_table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.server"), i18n.tr("dash.col.status"), i18n.tr("dash.col.type"),
            i18n.tr("dash.col.tools"), i18n.tr("dash.col.calls"), i18n.tr("dash.col.errors"),
            i18n.tr("dash.col.latency"), i18n.tr("dash.col.last"),
        ])
        self.usage_table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.tool"), i18n.tr("dash.col.server"), i18n.tr("dash.col.calls"),
            i18n.tr("dash.col.errors"), i18n.tr("dash.col.latency"), i18n.tr("dash.col.last"),
        ])
        self.table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.time"), i18n.tr("dash.col.action"), i18n.tr("dash.col.status"),
            i18n.tr("dash.col.duration"), i18n.tr("dash.col.detail"),
        ])
        self.servers_hint.setText(i18n.tr("dash.servers.hint"))
        self.usage_hint.setText(i18n.tr("dash.usage.empty"))
        self.detail_empty.setText(i18n.tr("dash.detail.empty"))
        self._refresh_hero_info()
        self._update_ops_summary()
        self.set_state()
        self.refresh_data()

    # --------------------------------------------------------- responsive
    def resizeEvent(self, event) -> None:  # noqa: ANN001
        super().resizeEvent(event)
        sync_splitter_orientation(self._splitter, self.width())
