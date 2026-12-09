"""Vista Dashboard: stato del servizio, tile con sparkline, utilizzo e server.

Tutte le statistiche sono **Qdrant-free**: provengono dal file di configurazione
(`mcp-servers.json`) e dal log live del processo OmniMCP, così restano
disponibili anche mentre il server è in esecuzione e l'indice è occupato.
"""

from __future__ import annotations

import re
import time

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtCharts import QChartView
from PySide6.QtWidgets import (
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QProgressBar,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import i18n, stats, theme
from ..bus import LogBus
from ..config import AppPaths
from ..runner import Runner
from .widgets import Tile, make_pie_chart, status_led

# --- pattern dal log live del motore (nessun accesso all'indice) ------------
RE_REQUEST = re.compile(r'"(?:POST|GET) /mcp HTTP/[\d.]+" (\d{3})')
RE_SERVER_TOOLS = re.compile(r"^\[(.+?)\] Found (\d+) tools")
RE_DISCOVERED = re.compile(r"Retrieved (\d+) tools from MCP server (.+?)$")
# "Processing" = task avviato; "Completed" = task concluso (un task logga entrambi:
# si conta solo l'avvio per non doppieggiare)
RE_BG_TOOL = re.compile(
    r"Processing background tool task \S+ for tool '([^']+)' on server '([^']+)'"
)
RE_ERROR = re.compile(r"\[Studio\] (ERRORE|Error)|ERROR")


class DashboardView(QWidget):
    """Pagina principale: stato, indicatori, utilizzo e attività recente."""

    quick_action = Signal(str)

    def __init__(self, paths: AppPaths, runner: Runner, bus: LogBus, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner
        self.bus = bus
        self._palette = theme.chart_palette(paths.theme)
        self._rows: dict[int, int] = {}
        # serie temporali per le sparkline
        self._hist_requests: list[float] = []
        self._hist_errors: list[float] = []
        self._hist_tool_calls: list[float] = []
        # contatori di sessione
        self._requests = 0
        self._tool_calls = 0
        self._ops_total = 0
        self._ops_ok = 0
        self._ops_errors = 0
        # utilizzo: tool → server, esecuzioni, ultimo uso; tool per server (log)
        self._tool_usage: dict[str, dict] = {}
        self._server_tools: dict[str, int] = {}
        self._active_rid: int | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)
        root.addWidget(self._hero_panel())
        root.addLayout(self._tile_grid())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._servers_panel())
        splitter.addWidget(self._usage_panel())
        splitter.setSizes([660, 420])
        root.addWidget(splitter, 3)

        root.addWidget(self._activity_panel(), 2)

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

    # ------------------------------------------------------------ pannelli
    def _hero_panel(self) -> QGroupBox:
        """Master-detail: controlli a sinistra, monitoraggio stato a destra."""
        hero = QGroupBox(i18n.tr("app.name"))
        layout = QHBoxLayout(hero)
        layout.setSpacing(16)

        # --- colonna sinistra: controlli (una sola CTA primaria) ---
        controls = QVBoxLayout()
        controls.setSpacing(8)
        self.start_button = QPushButton(i18n.tr("act.start_server"))
        self.start_button.setObjectName("primary")
        self.start_button.clicked.connect(lambda: self.quick_action.emit("start"))
        self.stop_button = QPushButton(i18n.tr("act.stop"))
        self.stop_button.clicked.connect(lambda: self.quick_action.emit("stop"))
        self.index_button = QPushButton(i18n.tr("act.index"))
        self.index_button.clicked.connect(lambda: self.quick_action.emit("index"))
        self.refresh_button = QPushButton(i18n.tr("dash.refresh"))
        self.refresh_button.setObjectName("flat")
        self.refresh_button.clicked.connect(self.refresh_data)
        controls.addWidget(self.start_button)
        controls.addWidget(self.stop_button)
        controls.addWidget(self.index_button)
        controls.addWidget(self.refresh_button)
        layout.addLayout(controls)

        # --- colonna destra: monitoraggio (telemetria in monospace) ---
        monitor = QVBoxLayout()
        monitor.setSpacing(6)
        self.hero_title = QLabel(i18n.tr("dash.state"))
        self.hero_title.setObjectName("kicker")
        self.state_label = status_led("…", running=False)
        self.phase = QLabel()
        self.phase.setObjectName("muted")
        self.phase.setFont(theme.mono_font(10))
        self.phase.setWordWrap(True)
        monitor.addWidget(self.hero_title)
        monitor.addWidget(self.state_label)
        monitor.addWidget(self.phase)

        self.hero_info = QLabel()
        self.hero_info.setObjectName("muted")
        self.hero_info.setFont(theme.mono_font(9))
        self.hero_info.setWordWrap(True)
        monitor.addWidget(self.hero_info)
        layout.addLayout(monitor, 1)
        self._refresh_hero_info()
        return hero

    def _tile(self, key: str) -> Tile:
        return Tile(i18n.tr(key), theme_name=self.paths.theme)

    def _tile_grid(self) -> QGridLayout:
        grid = QGridLayout()
        grid.setSpacing(10)
        self.tile_active = self._tile("dash.servers.active")
        self.tile_ignored = self._tile("dash.servers.ignored")
        self.tile_total = self._tile("dash.servers.total")
        self.tile_requests = self._tile("dash.requests")
        self.tile_tool_calls = self._tile("dash.toolcalls")
        self.tile_errors = self._tile("dash.errors")
        tiles = [
            self.tile_active, self.tile_ignored, self.tile_total,
            self.tile_requests, self.tile_tool_calls, self.tile_errors,
        ]
        for index, tile in enumerate(tiles):
            grid.addWidget(tile, index // 3, index % 3)
        return grid

    def _servers_panel(self) -> QGroupBox:
        panel = QGroupBox(i18n.tr("dash.servers.table"))
        layout = QVBoxLayout(panel)

        self.servers_table = QTableWidget(0, 5)
        self.servers_table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.server"), i18n.tr("dash.col.active"), i18n.tr("dash.col.type"),
            i18n.tr("dash.col.tools"), i18n.tr("dash.col.target"),
        ])
        self.servers_table.verticalHeader().setVisible(False)
        self.servers_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.servers_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.servers_table.setAlternatingRowColors(True)
        self.servers_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.servers_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.servers_table)

        self.servers_hint = QLabel(i18n.tr("dash.servers.hint"))
        self.servers_hint.setObjectName("muted")
        self.servers_hint.setWordWrap(True)
        layout.addWidget(self.servers_hint)
        layout.addStretch(1)
        return panel

    def _usage_panel(self) -> QGroupBox:
        panel = QGroupBox(i18n.tr("dash.usage.title"))
        layout = QVBoxLayout(panel)

        # barre percentuali: server attivi / ignorati (dal file di configurazione)
        self.bar_active = self._percent_bar("dash.servers.active")
        self.bar_ignored = self._percent_bar("dash.servers.ignored")
        layout.addWidget(self.bar_active[0])
        layout.addWidget(self.bar_ignored[0])

        # torta attivi/ignorati (altezza fissa: non deve "mangiare" il pannello)
        self.pie_host = QHBoxLayout()
        self.pie_host.setSpacing(10)
        layout.addLayout(self.pie_host)

        # tool più usati (dal log live)
        self.usage_title = QLabel(i18n.tr("dash.usage.tools"))
        self.usage_title.setObjectName("kicker")
        layout.addWidget(self.usage_title)

        self.usage_table = QTableWidget(0, 4)
        self.usage_table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.tool"), i18n.tr("dash.col.server"),
            i18n.tr("dash.col.calls"), i18n.tr("dash.col.last"),
        ])
        self.usage_table.verticalHeader().setVisible(False)
        self.usage_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.usage_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.usage_table.setAlternatingRowColors(True)
        self.usage_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.usage_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.usage_table.setMinimumHeight(150)
        self.usage_table.setMaximumHeight(220)
        layout.addWidget(self.usage_table)

        self.usage_hint = QLabel(i18n.tr("dash.usage.empty"))
        self.usage_hint.setObjectName("muted")
        self.usage_hint.setWordWrap(True)
        layout.addWidget(self.usage_hint)
        layout.addStretch(1)
        return panel

    def _percent_bar(self, key: str) -> tuple[QWidget, QProgressBar]:
        """Barra percentuale sottile con etichetta e conteggio sopra."""
        row = QWidget()
        layout = QVBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(3)
        label = QLabel(i18n.tr(key))
        label.setObjectName("muted")
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(0)
        bar.setFormat("%p%")
        bar.setFixedHeight(12)
        bar.setTextVisible(True)
        layout.addWidget(label)
        layout.addWidget(bar)
        return row, bar

    def _activity_panel(self) -> QGroupBox:
        panel = QGroupBox(i18n.tr("dash.activity"))
        layout = QVBoxLayout(panel)

        self.ops_summary = QLabel(i18n.tr("dash.ops.summary").format(total=0, ok=0, errors=0))
        self.ops_summary.setObjectName("muted")
        layout.addWidget(self.ops_summary)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.time"), i18n.tr("dash.col.action"), i18n.tr("dash.col.status"),
            i18n.tr("dash.col.duration"), i18n.tr("dash.col.detail"),
        ])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        return panel

    # ----------------------------------------------------------- refresh
    def refresh_data(self) -> None:
        counts = stats.config_counts(self.paths)
        total = max(counts["total"], 1)
        for tile, value, hint in (
            (self.tile_active, counts["active"],
             i18n.tr("dash.tile.of").format(value=counts["active"], total=counts["total"])),
            (self.tile_ignored, counts["ignored"],
             i18n.tr("dash.tile.of").format(value=counts["ignored"], total=counts["total"])),
            (self.tile_total, counts["total"], None),
        ):
            tile.set_value(value, hint)

        self._hist_requests.append(float(self._requests))
        self._hist_tool_calls.append(float(self._tool_calls))
        self._hist_errors.append(float(self.bus.errors))
        self.tile_requests.set_value(self._requests)
        self.tile_requests.set_history(self._hist_requests)
        self.tile_tool_calls.set_value(
            self._tool_calls, i18n.tr("dash.usage.summary").format(
                tools=len(self._tool_usage), servers=len(self._server_tools))
        )
        self.tile_tool_calls.set_history(self._hist_tool_calls)
        self.tile_errors.set_value(self.bus.errors, color=self._palette["danger"] if self.bus.errors else None)
        self.tile_errors.set_history(self._hist_errors)

        self._fill_servers_table()
        self._fill_percent_bars(counts)
        self._fill_usage_table()

    def _fill_servers_table(self) -> None:
        rows = stats.server_rows(self.paths)
        self.servers_table.setRowCount(0)
        for row in rows:
            name = row["name"]
            tools = self._server_tools.get(name)
            values = [
                name,
                i18n.tr("dash.value.yes") if row["active"] else i18n.tr("dash.value.no"),
                row["type"],
                str(tools) if tools is not None else "-",
                row["target"],
            ]
            index_row = self.servers_table.rowCount()
            self.servers_table.insertRow(index_row)
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column in (2, 3):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if not row["active"]:
                    item.setForeground(Qt.GlobalColor.gray)
                self.servers_table.setItem(index_row, column, item)
        if not rows:
            self.servers_table.setRowCount(1)
            item = QTableWidgetItem(i18n.tr("dash.servers.empty"))
            self.servers_table.setItem(0, 0, item)

    def _fill_percent_bars(self, counts: dict) -> None:
        total = max(counts["total"], 1)
        active_pct = counts["active"] * 100 // total
        ignored_pct = counts["ignored"] * 100 // total
        self.bar_active[1].setValue(active_pct)
        self.bar_ignored[1].setValue(ignored_pct)
        # etichetta sopra la barra: nome, conteggio e percentuale
        self.bar_active[0].layout().itemAt(0).widget().setText(
            f"{i18n.tr('dash.servers.active')} — {counts['active']} ({active_pct}%)"
        )
        self.bar_ignored[0].layout().itemAt(0).widget().setText(
            f"{i18n.tr('dash.servers.ignored')} — {counts['ignored']} ({ignored_pct}%)"
        )

        while self.pie_host.count():
            item = self.pie_host.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        if counts["total"]:
            pie = make_pie_chart(
                {
                    i18n.tr("dash.servers.active"): counts["active"],
                    i18n.tr("dash.servers.ignored"): counts["ignored"],
                },
                self.paths.theme,
            )
            pie.setMaximumHeight(150)
            self.pie_host.addWidget(QChartView(pie))

    def _fill_usage_table(self) -> None:
        top = sorted(self._tool_usage.items(), key=lambda kv: (-kv[1]["count"], kv[0]))[:12]
        self.usage_table.setRowCount(0)
        for tool, data in top:
            values = [
                tool,
                data["server"],
                str(data["count"]),
                data["last"],
            ]
            index_row = self.usage_table.rowCount()
            self.usage_table.insertRow(index_row)
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column == 2:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.usage_table.setItem(index_row, column, item)
        self.usage_hint.setVisible(not top)
        if not top:
            self.usage_hint.setText(i18n.tr("dash.usage.empty"))

    # -------------------------------------------------------------- stato
    def _refresh_hero_info(self) -> None:
        if self.paths.transport == "http":
            target = f"http://{self.paths.host}:{self.paths.port}"
        else:
            target = "stdio"
        self.hero_info.setText(f"{i18n.tr('set.transport')}: {target} · {self.paths.omnimcp_dir}")

    def set_state(self, running: bool | None = None, working: bool | None = None) -> None:
        if running is None:
            running = self.runner.running
        if working is None:
            working = self.runner.running
        if working:
            text, running_flag = i18n.tr("dash.state.working"), True
        elif running:
            text, running_flag = i18n.tr("dash.state.running"), True
        else:
            text, running_flag = i18n.tr("dash.state.stopped"), False
        self.state_label.setText(("◉ " if running_flag else "○ ") + text)
        t = theme.tokens()
        color = t["warn"] if working else (t["success"] if running_flag else t["danger"])
        self.state_label.setStyleSheet(f"color: {color};")

    def _on_ready(self) -> None:
        self.set_state(running=True, working=False)
        self.phase.clear()

    def _on_progress(self, value: int, maximum: int) -> None:
        if maximum > 0 and isinstance(value, int):
            self.phase.setText(i18n.tr("op.progress").format(done=value, total=maximum))
        else:
            self.phase.setText(i18n.tr("dash.state.working"))

    # ------------------------------------------------------------- segnali
    def _on_line(self, text: str) -> None:
        """Estrae dal log live i dati di utilizzo (nessun accesso a Qdrant)."""
        if '"/mcp' in text or "/mcp HTTP/" in text:
            match = RE_REQUEST.search(text)
            if match is not None:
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
            entry = self._tool_usage.setdefault(
                tool, {"server": server, "count": 0, "last": ""}
            )
            entry["count"] += 1
            entry["last"] = time.strftime("%H:%M:%S")
            self._tool_calls += 1
            self.tile_tool_calls.set_value(
                self._tool_calls,
                i18n.tr("dash.usage.summary").format(
                    tools=len(self._tool_usage), servers=len(self._server_tools)),
            )
            self.tile_tool_calls.set_history(self._hist_tool_calls + [float(self._tool_calls)])
            self._fill_usage_table()

    def _refresh_server_tool_cell(self, name: str, tools: int) -> None:
        """Aggiorna la colonna Tool del server senza ricostruire la tabella."""
        for row in range(self.servers_table.rowCount()):
            item = self.servers_table.item(row, 0)
            if item is not None and item.text() == name:
                cell = self.servers_table.item(row, 3)
                if cell is not None:
                    cell.setText(str(tools))
                return

    def _on_request_added(self, rid: int) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(time.strftime("%H:%M:%S")))
        self.table.setItem(row, 1, QTableWidgetItem("…"))
        self.table.setItem(row, 2, QTableWidgetItem(i18n.tr("run.running")))
        self.table.setItem(row, 3, QTableWidgetItem("0s"))
        self.table.setItem(row, 4, QTableWidgetItem("…"))
        self._rows[rid] = row
        self._ops_total += 1
        self._update_ops_summary()
        self.table.scrollToBottom()

    def _on_request_updated(self, rid: int, state: str, detail: str) -> None:
        row = self._rows.get(rid)
        if row is None:
            return
        self.table.setItem(row, 1, QTableWidgetItem(detail))
        item = QTableWidgetItem(i18n.tr("run.finished") if state == "OK" else state)
        item.setForeground(Qt.GlobalColor.green if state == "OK" else Qt.GlobalColor.red)
        self.table.setItem(row, 2, item)
        self.table.setItem(row, 3, QTableWidgetItem(self.bus.elapsed(rid)))
        if state == "OK":
            self._ops_ok += 1
        else:
            self._ops_errors += 1
        self._update_ops_summary()
        self.table.scrollToBottom()

    def _on_runner_started(self, task: str, rid: int) -> None:
        self._active_rid = rid
        self._rows.setdefault(rid, self.table.rowCount())
        row = self._rows.get(rid)
        if row is not None:
            self.table.setItem(row, 1, QTableWidgetItem(task))
        self.set_state(running=True, working=True)

    def _on_runner_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        self._active_rid = None
        self.set_state(running=self.runner.running, working=self.runner.running)
        if ok:
            self.refresh_data()

    def _on_phase(self, text: str) -> None:
        self.phase.setText(text)
        if self._active_rid is None:
            return
        row = self._rows.get(self._active_rid)
        if row is not None:
            self.table.setItem(row, 4, QTableWidgetItem(text[:80]))

    def _update_ops_summary(self) -> None:
        self.ops_summary.setText(i18n.tr("dash.ops.summary").format(
            total=self._ops_total, ok=self._ops_ok, errors=self._ops_errors,
        ))

    # ------------------------------------------------------------ timer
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
        """Chiamata quando cambiano trasporto/host/porta."""
        self._refresh_hero_info()
        self.refresh_data()

    # ------------------------------------------------------------ lingua
    def retranslate(self) -> None:
        self.start_button.setText(i18n.tr("act.start_server"))
        self.stop_button.setText(i18n.tr("act.stop"))
        self.index_button.setText(i18n.tr("act.index"))
        self.refresh_button.setText(i18n.tr("dash.refresh"))
        self.servers_table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.server"), i18n.tr("dash.col.active"), i18n.tr("dash.col.type"),
            i18n.tr("dash.col.tools"), i18n.tr("dash.col.target"),
        ])
        self.table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.time"), i18n.tr("dash.col.action"), i18n.tr("dash.col.status"),
            i18n.tr("dash.col.duration"), i18n.tr("dash.col.detail"),
        ])
        self.usage_table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.tool"), i18n.tr("dash.col.server"),
            i18n.tr("dash.col.calls"), i18n.tr("dash.col.last"),
        ])
        self.usage_title.setText(i18n.tr("dash.usage.tools"))
        self.servers_hint.setText(i18n.tr("dash.servers.hint"))
        self.usage_hint.setText(i18n.tr("dash.usage.empty"))
        self._update_ops_summary()
        self.set_state()
        self.refresh_data()