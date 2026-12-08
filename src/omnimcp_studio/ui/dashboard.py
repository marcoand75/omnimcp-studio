"""Dashboard: stato del servizio, indicatori chiave, grafici, attività."""

from __future__ import annotations

import time

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import i18n
from .. import stats
from ..bus import LogBus
from ..config import AppPaths
from ..runner import Runner
from .widgets import Card, make_bar_chart, make_pie_chart, status_led


class DashboardView(QWidget):
    quick_action = Signal(str)  # start | stop | index | rebuild

    def __init__(self, paths: AppPaths, runner: Runner, bus: LogBus, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner
        self.bus = bus
        self._rows: dict[int, int] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        # ---- pannello stato + azioni rapide
        hero = QGroupBox()
        hero_layout = QVBoxLayout(hero)
        top = QHBoxLayout()
        self._hero_top = top
        self.led = status_led("stopped")
        self.phase = QLabel(i18n.tr("dash.state.stopped"))
        self.phase.setObjectName("muted")
        top.addWidget(self.led)
        top.addWidget(self.phase, 1)
        top.addStretch(1)
        hero_layout.addLayout(top)

        buttons = QHBoxLayout()
        self.button_start = QPushButton(i18n.tr("act.start_server"))
        self.button_start.setObjectName("primary")
        self.button_start.clicked.connect(lambda: self.quick_action.emit("start"))
        self.button_stop = QPushButton(i18n.tr("act.stop"))
        self.button_stop.clicked.connect(lambda: self.quick_action.emit("stop"))
        self.button_stop.setEnabled(False)
        self.button_index = QPushButton(i18n.tr("act.index"))
        self.button_index.clicked.connect(lambda: self.quick_action.emit("index"))
        self.button_rebuild = QPushButton(i18n.tr("act.rebuild"))
        self.button_rebuild.setObjectName("danger")
        self.button_rebuild.clicked.connect(lambda: self.quick_action.emit("rebuild"))
        for button in (self.button_start, self.button_stop, self.button_index, self.button_rebuild):
            buttons.addWidget(button)
        buttons.addStretch(1)
        hero_layout.addLayout(buttons)
        root.addWidget(hero)

        # ---- indicatori
        cards = QGridLayout()
        cards.setSpacing(10)
        self.card_state = Card(i18n.tr("dash.state"), "-")
        self.card_active = Card(i18n.tr("dash.servers.active"), "0")
        self.card_ignored = Card(i18n.tr("dash.servers.ignored"), "0")
        self.card_total = Card(i18n.tr("dash.servers.total"), "0")
        self.card_indexed = Card(i18n.tr("dash.servers.indexed"), "-")
        self.card_tools = Card(i18n.tr("dash.tools"), "-")
        self.card_errors = Card(i18n.tr("dash.errors"), "0")
        for index, card in enumerate(
            (self.card_state, self.card_active, self.card_ignored, self.card_total,
             self.card_indexed, self.card_tools, self.card_errors)
        ):
            cards.addWidget(card, index // 4, index % 4)
        root.addLayout(cards)

        # ---- grafici + attività
        splitter = QSplitter(Qt.Horizontal)
        charts_host = QWidget()
        charts_layout = QVBoxLayout(charts_host)
        charts_layout.setContentsMargins(0, 0, 0, 0)
        self.chart_host = QVBoxLayout()
        charts_layout.addLayout(self.chart_host)
        splitter.addWidget(self._box(i18n.tr("dash.index"), charts_host))

        activity = QWidget()
        activity_layout = QVBoxLayout(activity)
        activity_layout.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.action"), i18n.tr("dash.col.status"),
            i18n.tr("dash.col.duration"), i18n.tr("dash.col.time"),
        ])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        activity_layout.addWidget(self.table)
        splitter.addWidget(self._box(i18n.tr("dash.activity"), activity))
        splitter.setSizes([560, 460])
        root.addWidget(splitter, 1)

        self.label_env = QLabel()
        self.label_env.setObjectName("muted")
        root.addWidget(self.label_env)

        bus.line.connect(self._on_line)
        bus.request_added.connect(self._on_request_added)
        bus.request_updated.connect(self._on_request_updated)
        runner.started.connect(self._on_runner_started)
        runner.finished.connect(self._on_runner_finished)
        runner.phase.connect(self._on_phase)

        self.refresh_data()

    # ------------------------------------------------------------- helpers
    def _box(self, title: str, widget: QWidget) -> QGroupBox:
        group = QGroupBox(title)
        layout = QVBoxLayout(group)
        layout.addWidget(widget)
        return group

    def _clear_charts(self) -> None:
        while self.chart_host.count():
            item = self.chart_host.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def set_state(self, running: bool, working: bool = False) -> None:
        state = "working" if working else ("running" if running else "stopped")
        # il LED vive nel layout dell'intestazione (hero), non nel layout radice
        self._hero_top.removeWidget(self.led)
        self.led.deleteLater()
        self.led = status_led(state)
        self._hero_top.insertWidget(0, self.led)
        self.card_state.set_value({
            "running": i18n.tr("dash.state.running"),
            "stopped": i18n.tr("dash.state.stopped"),
            "working": i18n.tr("dash.state.working"),
        }[state])
        self.button_start.setEnabled(not running and not working)
        self.button_stop.setEnabled(running or working)

    # ------------------------------------------------------------- refresh
    def refresh_data(self) -> None:
        counts = stats.config_counts(self.paths)
        self.card_active.set_value(str(counts["active"]))
        self.card_ignored.set_value(str(counts["ignored"]))
        self.card_total.set_value(str(counts["total"]))

        index = stats.index_stats(self.paths)
        if "error" in index:
            self.card_indexed.set_value("-", i18n.tr("dash.index_locked"))
            self.card_tools.set_value("-")
            per_server: dict[str, int] = {}
        else:
            self.card_indexed.set_value(str(index.get("servers", 0)))
            self.card_tools.set_value(str(index.get("tools", 0)), f"{index.get('vectors', 0)} " + i18n.tr("dash.vectors").lower())
            per_server = index.get("per_server", {})

        self.card_errors.set_value(str(self.bus.errors))
        self._clear_charts()
        top = list(per_server.items())[:10]
        bar = make_bar_chart(i18n.tr("dash.chart.tools"), top, self.paths.theme)
        if bar is not None:
            self.chart_host.addWidget(bar)
        pie = make_pie_chart(
            i18n.tr("dash.chart.share"),
            [(i18n.tr("dash.servers.active"), counts["active"]),
             (i18n.tr("dash.servers.ignored"), counts["ignored"])],
            self.paths.theme,
        )
        if pie is not None:
            self.chart_host.addWidget(pie)
        if bar is None and pie is None:
            self.chart_host.addWidget(QLabel(i18n.tr("dash.no_data")))

        env = self.paths.read_env_file(self.paths.env_file)
        self.label_env.setText(
            f"{i18n.tr('set.server')}: {self.paths.transport} · {self.paths.host}:{self.paths.port}   |   "
            f"{i18n.tr('dash.index')}: {self.paths.qdrant_mode()} · {self.paths.index_name()}   |   "
            f"descriptor: {env.get('DESCRIPTOR_MODEL_NAME', '-')} · embedding: {env.get('EMBEDDING_MODEL_NAME', '-')}"
        )

    def retranslate(self) -> None:
        self.button_start.setText(i18n.tr("act.start_server"))
        self.button_stop.setText(i18n.tr("act.stop"))
        self.button_index.setText(i18n.tr("act.index"))
        self.button_rebuild.setText(i18n.tr("act.rebuild"))
        self.table.setHorizontalHeaderLabels([
            i18n.tr("dash.col.action"), i18n.tr("dash.col.status"),
            i18n.tr("dash.col.duration"), i18n.tr("dash.col.time"),
        ])
        for title, card in (
            (i18n.tr("dash.state"), self.card_state),
            (i18n.tr("dash.servers.active"), self.card_active),
            (i18n.tr("dash.servers.ignored"), self.card_ignored),
            (i18n.tr("dash.servers.total"), self.card_total),
            (i18n.tr("dash.servers.indexed"), self.card_indexed),
            (i18n.tr("dash.tools"), self.card_tools),
            (i18n.tr("dash.errors"), self.card_errors),
        ):
            card.title.setText(title)
        self.refresh_data()

    # ------------------------------------------------------------- segnali
    def _on_line(self, text: str) -> None:
        self.card_errors.set_value(str(self.bus.errors))

    def _on_request_added(self, rid: int) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem("…"))
        self.table.setItem(row, 1, QTableWidgetItem(i18n.tr("run.running")))
        self.table.setItem(row, 2, QTableWidgetItem("0s"))
        self.table.setItem(row, 3, QTableWidgetItem(time.strftime("%H:%M:%S")))
        self._rows[rid] = row
        self.table.scrollToBottom()

    def _on_request_updated(self, rid: int, state: str, detail: str) -> None:
        row = self._rows.get(rid)
        if row is None:
            return
        self.table.setItem(row, 0, QTableWidgetItem(detail))
        item = QTableWidgetItem(i18n.tr("run.finished") if state == "OK" else state)
        item.setForeground(Qt.GlobalColor.green if state == "OK" else Qt.GlobalColor.red)
        self.table.setItem(row, 1, item)
        self.table.setItem(row, 2, QTableWidgetItem(self.bus.elapsed(rid)))
        self.table.scrollToBottom()

    def _on_runner_started(self, task: str, rid: int) -> None:
        self._rows.setdefault(rid, self.table.rowCount())
        row = self._rows.get(rid)
        if row is not None:
            self.table.setItem(row, 0, QTableWidgetItem(task))
        self.set_state(running=True, working=True)

    def _on_runner_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        self.set_state(running=self.runner.running, working=self.runner.running)
        if ok:
            self.refresh_data()

    def _on_phase(self, text: str) -> None:
        self.phase.setText(text)