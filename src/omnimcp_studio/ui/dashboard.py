"""Vista Dashboard: layout master-detail (tabelle | monitoraggio).

Colonna sinistra: controlli, tile di sintesi, statistiche per server e
attivita' recente.  Colonna destra (sticky): monitoraggio del servizio,
dettaglio del server selezionato e utilizzo.

Tutte le statistiche sono **Qdrant-free**: provengono dal file di configurazione
(`mcp-servers.json`) e dal log live del processo OmniMCP, cosi' restano
disponibili anche mentre il server e' in esecuzione e l'indice e' occupato.
"""

from __future__ import annotations

import re
import time
from datetime import datetime

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtCharts import QChartView
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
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
from .widgets import (
    SortItem,
    StatusPill,
    StatusPillDelegate,
    Tile,
    configure_table,
    make_pie_chart,
    mutate_table,
    sync_splitter_orientation,
)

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

#: Ruolo Qt custom: identificativo della richiesta nella tabella attivita'.
ROLE_RID = int(Qt.ItemDataRole.UserRole) + 1


class DashboardView(QWidget):
    """Pagina principale: stato, indicatori, utilizzo e attivita' recente."""

    quick_action = Signal(str)

    def __init__(self, paths: AppPaths, runner: Runner, bus: LogBus, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner
        self.bus = bus
        self._palette = theme.chart_palette(paths.theme)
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
        # utilizzo: tool -> server, esecuzioni, ultimo uso; tool per server (log)
        self._tool_usage: dict[str, dict] = {}
        self._server_tools: dict[str, int] = {}
        self._active_rid: int | None = None
        # richieste in coda (monitoraggio) e timestamp di avvio (durate)
        self._pending_ids: set[int] = set()
        self._started_at: dict[int, float] = {}
        # ultimo conteggio dei server (ricalcolo grafici al cambio tema)
        self._counts: dict[str, int] = {"total": 0, "active": 0, "ignored": 0}
        self._group_titles: list[tuple[QGroupBox, str]] = []
        self._captions: list[tuple[QLabel, str]] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        # workspace split 7fr/5fr: a sinistra contenuti e tabelle, a destra la
        # colonna di monitoraggio (resta visibile mentre la sinistra scorre).
        self._splitter = QSplitter(Qt.Orientation.Horizontal)
        self._splitter.setChildrenCollapsible(False)
        self._splitter.setHandleWidth(6)
        self._splitter.addWidget(self._master_column())
        self._splitter.addWidget(self._detail_column())
        self._splitter.setStretchFactor(0, 7)
        self._splitter.setStretchFactor(1, 5)
        self._splitter.setSizes([700, 500])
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

    # ------------------------------------------------------------- colonne
    def _master_column(self) -> QWidget:
        """Colonna sinistra scrollabile: controlli, tile, tabelle."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 8, 0)
        layout.setSpacing(10)
        layout.addWidget(self._controls_panel())
        layout.addLayout(self._tile_grid())
        layout.addWidget(self._servers_panel(), 3)
        layout.addWidget(self._activity_panel(), 2)
        layout.addStretch(1)

        scroll.setWidget(content)
        return scroll

    def _detail_column(self) -> QWidget:
        """Colonna destra: monitoraggio, dettaglio server, utilizzo."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(8, 0, 0, 0)
        layout.setSpacing(10)
        layout.addWidget(self._monitor_panel())
        layout.addWidget(self._detail_panel())
        layout.addWidget(self._usage_panel(), 1)
        layout.addStretch(1)

        scroll.setWidget(content)
        return scroll

    # ------------------------------------------------------------ pannelli
    def _controls_panel(self) -> QGroupBox:
        """Controlli: una sola CTA primaria (avvia/ferma il servizio)."""
        panel = QGroupBox(i18n.tr("detail.controls"))
        self._group_titles.append((panel, "detail.controls"))
        layout = QVBoxLayout(panel)
        layout.setSpacing(8)

        buttons = QHBoxLayout()
        buttons.setSpacing(8)
        self.run_button = QPushButton(i18n.tr("act.start_server"))
        self.run_button.setObjectName("primary")
        self.run_button.clicked.connect(self._on_run_clicked)
        self.index_button = QPushButton(i18n.tr("act.index"))
        self.index_button.clicked.connect(lambda: self.quick_action.emit("index"))
        self.refresh_button = QPushButton(i18n.tr("dash.refresh"))
        self.refresh_button.setObjectName("flat")
        self.refresh_button.clicked.connect(self.refresh_data)
        buttons.addWidget(self.run_button)
        buttons.addWidget(self.index_button)
        buttons.addWidget(self.refresh_button)
        buttons.addStretch(1)
        layout.addLayout(buttons)

        # guardrail: motivo per cui un'azione non e' disponibile
        self.guard_hint = QLabel()
        self.guard_hint.setObjectName("muted")
        self.guard_hint.setWordWrap(True)
        layout.addWidget(self.guard_hint)

        self._update_guards()
        return panel

    def _monitor_panel(self) -> QGroupBox:
        """Colonna di monitoraggio: stato, endpoint, coda, risorse."""
        panel = QGroupBox(i18n.tr("dash.monitor.title"))
        self._group_titles.append((panel, "dash.monitor.title"))
        layout = QVBoxLayout(panel)
        layout.setSpacing(8)

        self.monitor_hint = QLabel(i18n.tr("dash.monitor.hint"))
        self.monitor_hint.setObjectName("muted")
        self.monitor_hint.setWordWrap(True)
        self._captions.append((self.monitor_hint, "dash.monitor.hint"))
        layout.addWidget(self.monitor_hint)

        self.state_label = StatusPill(i18n.tr("dash.state.stopped"), "neutral")
        layout.addWidget(self.state_label, 0, Qt.AlignmentFlag.AlignLeft)

        self.phase = QLabel()
        self.phase.setObjectName("muted")
        self.phase.setFont(theme.mono_font(10))
        self.phase.setWordWrap(True)
        layout.addWidget(self.phase)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(6)
        grid.setColumnStretch(1, 1)
        self.monitor_target = self._monitor_row(grid, 0, "dash.monitor.target")
        self.monitor_engine = self._monitor_row(grid, 1, "dash.monitor.engine")
        self.monitor_queue = self._monitor_row(grid, 2, "dash.monitor.queue")
        self.monitor_requests = self._monitor_row(grid, 3, "dash.monitor.requests")
        self.monitor_tools = self._monitor_row(grid, 4, "dash.monitor.tools")
        self.monitor_errors = self._monitor_row(grid, 5, "dash.monitor.errors")
        layout.addLayout(grid)

        self.queue_hint = QLabel(i18n.tr("dash.monitor.queue.empty"))
        self.queue_hint.setObjectName("faint")
        self.queue_hint.setWordWrap(True)
        layout.addWidget(self.queue_hint)

        self.hero_info = QLabel()
        self.hero_info.setObjectName("faint")
        self.hero_info.setFont(theme.mono_font(9))
        self.hero_info.setWordWrap(True)
        layout.addWidget(self.hero_info)

        self._refresh_hero_info()
        self._refresh_monitor()
        return panel

    def _monitor_row(self, grid: QGridLayout, row: int, key: str) -> QLabel:
        """Riga etichetta/valore del monitoraggio (valore in monospace)."""
        caption = QLabel(i18n.tr(key))
        caption.setObjectName("muted")
        self._captions.append((caption, key))
        value = QLabel("-")
        value.setObjectName("mono")
        value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        grid.addWidget(caption, row, 0)
        grid.addWidget(value, row, 1)
        return value

    def _detail_panel(self) -> QGroupBox:
        """Dettaglio del server selezionato nella tabella a sinistra."""
        panel = QGroupBox(i18n.tr("dash.detail.title"))
        self._group_titles.append((panel, "dash.detail.title"))
        layout = QVBoxLayout(panel)
        layout.setSpacing(6)

        self.detail_hint = QLabel(i18n.tr("dash.detail.hint"))
        self.detail_hint.setObjectName("muted")
        self.detail_hint.setWordWrap(True)
        layout.addWidget(self.detail_hint)

        self.detail_empty = QLabel(i18n.tr("dash.detail.empty"))
        self.detail_empty.setObjectName("faint")
        self.detail_empty.setWordWrap(True)
        layout.addWidget(self.detail_empty)

        self.detail_name = QLabel()
        self.detail_name.setObjectName("h2")
        self.detail_name.setWordWrap(True)
        layout.addWidget(self.detail_name)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(6)
        grid.setColumnStretch(1, 1)
        self.detail_type = self._detail_row(grid, 0, "dash.detail.type")
        self.detail_target = self._detail_row(grid, 1, "dash.detail.target")
        self.detail_tools = self._detail_row(grid, 2, "dash.detail.tools")
        self.detail_state = self._detail_row(grid, 3, "dash.detail.state")
        layout.addLayout(grid)
        layout.addStretch(1)
        return panel

    def _detail_row(self, grid: QGridLayout, row: int, key: str) -> QLabel:
        caption = QLabel(i18n.tr(key))
        caption.setObjectName("muted")
        self._captions.append((caption, key))
        value = QLabel("-")
        value.setObjectName("mono")
        value.setWordWrap(True)
        grid.addWidget(caption, row, 0)
        grid.addWidget(value, row, 1)
        return value

    def _tile(self, key: str, *, sparkline: bool = True) -> Tile:
        return Tile(i18n.tr(key), theme_name=self.paths.theme, sparkline=sparkline)

    def _tile_grid(self) -> QGridLayout:
        grid = QGridLayout()
        grid.setSpacing(10)
        self.tile_active = self._tile("dash.servers.active", sparkline=False)
        self.tile_ignored = self._tile("dash.servers.ignored", sparkline=False)
        self.tile_total = self._tile("dash.servers.total", sparkline=False)
        self.tile_requests = self._tile("dash.requests", sparkline=True)
        self.tile_tool_calls = self._tile("dash.toolcalls", sparkline=True)
        self.tile_errors = self._tile("dash.errors", sparkline=True)
        self._tile_keys = [
            (self.tile_active, "dash.servers.active"),
            (self.tile_ignored, "dash.servers.ignored"),
            (self.tile_total, "dash.servers.total"),
            (self.tile_requests, "dash.requests"),
            (self.tile_tool_calls, "dash.toolcalls"),
            (self.tile_errors, "dash.errors"),
        ]
        for index, (tile, _key) in enumerate(self._tile_keys):
            grid.addWidget(tile, index // 3, index % 3)
        return grid

    def _servers_panel(self) -> QGroupBox:
        panel = QGroupBox(i18n.tr("dash.servers.table"))
        self._group_titles.append((panel, "dash.servers.table"))
        layout = QVBoxLayout(panel)

        self.servers_table = QTableWidget(0, 5)
        self.servers_table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.server"), i18n.tr("dash.col.active"), i18n.tr("dash.col.type"),
            i18n.tr("dash.col.tools"), i18n.tr("dash.col.target"),
        ])
        configure_table(self.servers_table, mono_columns=(3,))
        header = self.servers_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.servers_table.setColumnWidth(1, 88)
        self.servers_table.setColumnWidth(2, 72)
        self.servers_table.setColumnWidth(3, 64)
        self.servers_table.setMinimumHeight(230)
        self.servers_table.setItemDelegateForColumn(1, StatusPillDelegate(self.servers_table))
        self.servers_table.itemSelectionChanged.connect(self._update_server_detail)
        layout.addWidget(self.servers_table)

        self.servers_hint = QLabel(i18n.tr("dash.servers.hint"))
        self.servers_hint.setObjectName("muted")
        self.servers_hint.setWordWrap(True)
        layout.addWidget(self.servers_hint)
        return panel

    def _usage_panel(self) -> QGroupBox:
        panel = QGroupBox(i18n.tr("dash.usage.title"))
        self._group_titles.append((panel, "dash.usage.title"))
        layout = QVBoxLayout(panel)

        # barre percentuali: server attivi / ignorati (dal file di configurazione)
        self.bar_active = self._percent_bar("dash.servers.active")
        self.bar_ignored = self._percent_bar("dash.servers.ignored")
        layout.addWidget(self.bar_active[0])
        layout.addWidget(self.bar_ignored[0])

        # torta attivi/ignorati (altezza fissa adeguata a titolo + ciambella + legenda)
        self.pie_host = QHBoxLayout()
        self.pie_host.setSpacing(10)
        layout.addLayout(self.pie_host)

        # tool piu' usati (dal log live)
        self.usage_title = QLabel(i18n.tr("dash.usage.tools"))
        self.usage_title.setObjectName("kicker")
        layout.addWidget(self.usage_title)

        self.usage_table = QTableWidget(0, 4)
        self.usage_table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.tool"), i18n.tr("dash.col.server"),
            i18n.tr("dash.col.calls"), i18n.tr("dash.col.last"),
        ])
        configure_table(self.usage_table, mono_columns=(2,))
        header = self.usage_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.usage_table.setColumnWidth(2, 82)
        self.usage_table.setColumnWidth(3, 96)
        self.usage_table.setMinimumHeight(140)
        self.usage_table.setMaximumHeight(220)
        layout.addWidget(self.usage_table)

        self.usage_hint = QLabel(i18n.tr("dash.usage.empty"))
        self.usage_hint.setObjectName("muted")
        self.usage_hint.setWordWrap(True)
        layout.addWidget(self.usage_hint)
        return panel

    def _percent_bar(self, key: str) -> tuple[QWidget, QProgressBar, QLabel]:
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
        bar.setFixedHeight(8)
        bar.setTextVisible(False)
        layout.addWidget(label)
        layout.addWidget(bar)
        return row, bar, label

    def _activity_panel(self) -> QGroupBox:
        panel = QGroupBox(i18n.tr("dash.activity"))
        self._group_titles.append((panel, "dash.activity"))
        layout = QVBoxLayout(panel)

        self.ops_summary = QLabel(i18n.tr("dash.ops.summary").format(total=0, ok=0, errors=0))
        self.ops_summary.setObjectName("muted")
        layout.addWidget(self.ops_summary)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.time"), i18n.tr("dash.col.action"), i18n.tr("dash.col.status"),
            i18n.tr("dash.col.duration"), i18n.tr("dash.col.detail"),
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
        self.table.setMinimumHeight(180)
        self.table.setItemDelegateForColumn(2, StatusPillDelegate(self.table))
        layout.addWidget(self.table)
        return panel

    # ----------------------------------------------------------- refresh
    def refresh_data(self) -> None:
        counts = stats.config_counts(self.paths)
        self._counts = counts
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
        self._refresh_monitor()
        self._update_guards()

    def _fill_servers_table(self) -> None:
        rows = stats.server_rows(self.paths)

        def fill() -> None:
            self.servers_table.setRowCount(0)
            for row in rows:
                name = row["name"]
                tools = self._server_tools.get(name)
                index_row = self.servers_table.rowCount()
                self.servers_table.insertRow(index_row)

                item = QTableWidgetItem(name)
                item.setData(Qt.ItemDataRole.UserRole, name)
                self.servers_table.setItem(index_row, 0, item)

                # colonna "attivo": status pill (success/neutral)
                active = QTableWidgetItem(
                    i18n.tr("dash.value.yes") if row["active"] else i18n.tr("dash.value.no")
                )
                active.setData(Qt.ItemDataRole.UserRole, "success" if row["active"] else "neutral")
                active.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.servers_table.setItem(index_row, 1, active)

                kind = QTableWidgetItem(row["type"])
                kind.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.servers_table.setItem(index_row, 2, kind)

                count = SortItem(str(tools) if tools is not None else "-",
                                 sort_key=tools if tools is not None else -1)
                count.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                count.setFont(theme.mono_font(10))
                self.servers_table.setItem(index_row, 3, count)

                target = QTableWidgetItem(row["target"])
                self.servers_table.setItem(index_row, 4, target)

            if not rows:
                self.servers_table.setRowCount(1)
                item = QTableWidgetItem(i18n.tr("dash.servers.empty"))
                item.setForeground(theme.token("faint"))
                self.servers_table.setItem(0, 0, item)

        mutate_table(self.servers_table, fill)

    def _fill_percent_bars(self, counts: dict) -> None:
        total = max(counts["total"], 1)
        active_pct = counts["active"] * 100 // total
        ignored_pct = counts["ignored"] * 100 // total
        self.bar_active[1].setValue(active_pct)
        self.bar_ignored[1].setValue(ignored_pct)
        # etichetta sopra la barra: nome, conteggio e percentuale
        self.bar_active[2].setText(
            f"{i18n.tr('dash.servers.active')} — {counts['active']} ({active_pct}%)"
        )
        self.bar_ignored[2].setText(
            f"{i18n.tr('dash.servers.ignored')} — {counts['ignored']} ({ignored_pct}%)"
        )

        while self.pie_host.count():
            item = self.pie_host.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()
        if counts["total"]:
            pie = make_pie_chart(
                {
                    i18n.tr("dash.servers.active"): counts["active"],
                    i18n.tr("dash.servers.ignored"): counts["ignored"],
                },
                self.paths.theme,
            )
            view = QChartView(pie)
            view.setFixedHeight(190)
            view.setRenderHint(QPainter.RenderHint.Antialiasing)
            # lo sfondo del widget segue il tema (il QSS non copre QChartView)
            view.setStyleSheet(
                f"background: {theme.chart_palette(self.paths.theme)['background']};"
                f"border: none; border-radius: {theme.metric('radius_md')}px;"
            )
            self.pie_host.addWidget(view)

    def _fill_usage_table(self) -> None:
        top = sorted(self._tool_usage.items(), key=lambda kv: (-kv[1]["count"], kv[0]))[:12]

        def fill() -> None:
            self.usage_table.setRowCount(0)
            for tool, data in top:
                index_row = self.usage_table.rowCount()
                self.usage_table.insertRow(index_row)
                self.usage_table.setItem(index_row, 0, QTableWidgetItem(tool))
                self.usage_table.setItem(index_row, 1, QTableWidgetItem(data["server"]))
                count = SortItem(str(data["count"]), sort_key=data["count"])
                count.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                count.setFont(theme.mono_font(10))
                self.usage_table.setItem(index_row, 2, count)
                last = QTableWidgetItem(data["last"])
                last.setFont(theme.mono_font(9))
                self.usage_table.setItem(index_row, 3, last)

        mutate_table(self.usage_table, fill)
        self.usage_hint.setVisible(not top)
        if not top:
            self.usage_hint.setText(i18n.tr("dash.usage.empty"))

    # -------------------------------------------------------------- stato
    def _refresh_hero_info(self) -> None:
        target = self.paths.endpoint_label()
        self.hero_info.setText(f"{i18n.tr('dash.monitor.target')}: {target} · {self.paths.omnimcp_dir}")

    def _refresh_monitor(self) -> None:
        """Aggiorna i valori della colonna di monitoraggio."""
        self.monitor_target.setText(self.paths.endpoint_label())

        engine_ok = self.paths.omnimcp_exe.exists()
        self.monitor_engine.setText(
            i18n.tr("dash.monitor.engine.ready") if engine_ok
            else i18n.tr("dash.monitor.engine.missing")
        )
        self.monitor_engine.setStyleSheet(
            f"color: {theme.token('success') if engine_ok else theme.token('warn')};"
        )

        queued = len(self._pending_ids)
        self.monitor_queue.setText(i18n.fmt_number(queued))
        self.queue_hint.setVisible(queued == 0)
        self.monitor_requests.setText(i18n.fmt_number(self._requests))
        self.monitor_tools.setText(i18n.fmt_number(self._tool_calls))
        self.monitor_errors.setText(i18n.fmt_number(self.bus.errors))

    def _update_guards(self) -> None:
        """Abilita le azioni solo quando i prerequisiti sono soddisfatti."""
        engine_ok = self.paths.omnimcp_exe.exists()
        running = self.runner.running
        ready = running and self.runner.server_ready

        if ready:
            self.run_button.setText(i18n.tr("act.stop"))
            self.run_button.setEnabled(True)
            self.index_button.setEnabled(False)
            self.guard_hint.setText(i18n.tr("guard.server.running"))
        elif running:
            self.run_button.setText(i18n.tr("act.start_server"))
            self.run_button.setEnabled(False)
            self.index_button.setEnabled(False)
            self.guard_hint.setText(i18n.tr("guard.busy"))
        else:
            self.run_button.setText(i18n.tr("act.start_server"))
            self.run_button.setEnabled(engine_ok)
            self.index_button.setEnabled(engine_ok)
            self.guard_hint.setText("" if engine_ok else i18n.tr("guard.engine.missing"))
        self.guard_hint.setVisible(bool(self.guard_hint.text()))

    def _on_run_clicked(self) -> None:
        """CTA primaria: avvia il servizio o lo ferma, se gia' in esecuzione."""
        if self.runner.running and self.runner.server_ready:
            self.quick_action.emit("stop")
        else:
            self.quick_action.emit("start")

    def set_state(self, running: bool | None = None, working: bool | None = None) -> None:
        if running is None:
            running = self.runner.running
        if working is None:
            working = self.runner.running
        if working:
            text, kind = i18n.tr("dash.state.working"), "warn"
        elif running:
            text, kind = i18n.tr("dash.state.running"), "success"
        else:
            text, kind = i18n.tr("dash.state.stopped"), "neutral"
        self.state_label.set_text(text)
        self.state_label.set_kind(kind)
        self._update_guards()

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
            entry["last"] = i18n.fmt_time(datetime.now())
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
                    if isinstance(cell, SortItem):
                        cell._sort_key = tools
                return

    def _activity_row(self, rid: int) -> int | None:
        """Indice della riga che contiene la richiesta `rid` (-1 se assente)."""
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
        self.set_state(running=self.runner.running, working=self.runner.running)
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

    # ------------------------------------------------------- dettaglio server
    def _update_server_detail(self) -> None:
        """Mostra nella colonna destra i dati del server selezionato."""
        row = self.servers_table.currentRow()
        item = self.servers_table.item(row, 0) if row >= 0 else None
        name = item.data(Qt.ItemDataRole.UserRole) if item is not None else None
        if not name:
            self.detail_empty.setVisible(True)
            self.detail_name.clear()
            for value in (self.detail_type, self.detail_target, self.detail_tools, self.detail_state):
                value.setText("-")
            return

        self.detail_empty.setVisible(False)
        self.detail_name.setText(str(name))
        servers = {row_data["name"]: row_data for row_data in stats.server_rows(self.paths)}
        data = servers.get(str(name))
        if data is None:
            return
        self.detail_type.setText(str(data["type"]))
        self.detail_target.setText(str(data["target"]))
        tools = self._server_tools.get(str(name))
        self.detail_tools.setText(str(tools) if tools is not None else "-")
        self.detail_state.setText(
            i18n.tr("state.active") if data["active"] else i18n.tr("state.inactive")
        )
        self.detail_state.setStyleSheet(
            f"color: {theme.token('success') if data['active'] else theme.token('muted')};"
        )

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
        """Chiamata quando cambiano trasporto/host/porta/intervallo."""
        self._apply_refresh_interval(self.paths.refresh_seconds)
        self._refresh_hero_info()
        self.refresh_data()

    def refresh_theme(self) -> None:
        """Ricalcola grafici e sparkline dopo un cambio tema."""
        self._palette = theme.chart_palette(self.paths.theme)
        for tile, _key in self._tile_keys:
            tile.refresh_theme(self.paths.theme)
        self.tile_errors.set_value(
            self.bus.errors, color=self._palette["danger"] if self.bus.errors else None
        )
        self._fill_percent_bars(self._counts)
        self._refresh_monitor()
        self._update_server_detail()

    # ------------------------------------------------------------ lingua
    def retranslate(self) -> None:
        for group, key in self._group_titles:
            group.setTitle(i18n.tr(key))
        for label, key in self._captions:
            label.setText(i18n.tr(key))
        for tile, key in self._tile_keys:
            tile.set_title(i18n.tr(key))
        self.run_button.setText(i18n.tr("act.stop") if self.runner.server_ready
                                else i18n.tr("act.start_server"))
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
        self.detail_hint.setText(i18n.tr("dash.detail.hint"))
        self.detail_empty.setText(i18n.tr("dash.detail.empty"))
        self.queue_hint.setText(i18n.tr("dash.monitor.queue.empty"))
        self._refresh_hero_info()
        self._update_ops_summary()
        self.set_state()
        self.refresh_data()
        self._update_server_detail()

    # --------------------------------------------------------- responsive
    def resizeEvent(self, event) -> None:  # noqa: ANN001
        """Sotto 1024px il workspace passa a colonna singola."""
        super().resizeEvent(event)
        sync_splitter_orientation(self._splitter, self.width())
