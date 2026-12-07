"""Tab Dashboard: stato, statistiche, grafici e attività recenti."""

from __future__ import annotations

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

from .. import stats
from ..bus import LogBus
from ..config import AppPaths
from ..runner import Runner
from .widgets import Card, make_bar_chart, make_pie_chart, status_led


class DashboardView(QWidget):
    refresh_requested = Signal()

    def __init__(self, paths: AppPaths, runner: Runner, bus: LogBus, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner
        self.bus = bus
        self._rows: dict[int, int] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        header = QHBoxLayout()
        self.led = status_led("stopped")
        self.phase = QLabel("Pronto.")
        self.phase.setObjectName("muted")
        refresh = QPushButton("Aggiorna")
        refresh.clicked.connect(self.refresh_data)
        header.addWidget(self.led)
        header.addWidget(self.phase, 1)
        header.addWidget(refresh)
        root.addLayout(header)

        cards = QGridLayout()
        cards.setSpacing(10)
        self.card_active = Card("Server attivi", "0")
        self.card_ignored = Card("Server ignorati", "0")
        self.card_total = Card("Server in configurazione", "0")
        self.card_indexed = Card("Server indicizzati", "-")
        self.card_tools = Card("Tool indicizzati", "-")
        self.card_vectors = Card("Vettori", "-")
        self.card_errors = Card("Errori (sessione)", "0")
        self.card_requests = Card("Operazioni (sessione)", "0")
        cards.addWidget(self.card_active, 0, 0)
        cards.addWidget(self.card_ignored, 0, 1)
        cards.addWidget(self.card_total, 0, 2)
        cards.addWidget(self.card_indexed, 0, 3)
        cards.addWidget(self.card_tools, 1, 0)
        cards.addWidget(self.card_vectors, 1, 1)
        cards.addWidget(self.card_errors, 1, 2)
        cards.addWidget(self.card_requests, 1, 3)
        root.addLayout(cards)

        splitter = QSplitter(Qt.Horizontal)
        charts = QWidget()
        charts_layout = QVBoxLayout(charts)
        charts_layout.setContentsMargins(0, 0, 0, 0)
        self.chart_host = QVBoxLayout()
        charts_layout.addLayout(self.chart_host)
        splitter.addWidget(self._box("Distribuzione tool per server", charts))

        activity = QWidget()
        activity_layout = QVBoxLayout(activity)
        activity_layout.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["#", "Operazione", "Stato", "Durata"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        activity_layout.addWidget(self.table)
        splitter.addWidget(self._box("Attività e richieste recenti", activity))
        splitter.setSizes([620, 420])
        root.addWidget(splitter, 1)

        info = QHBoxLayout()
        self.label_mode = QLabel()
        self.label_models = QLabel()
        self.label_mode.setObjectName("muted")
        self.label_models.setObjectName("muted")
        info.addWidget(self.label_mode, 1)
        info.addWidget(self.label_models, 1)
        root.addLayout(info)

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

    # -------------------------------------------------------------- update
    def refresh_data(self) -> None:
        counts = stats.config_counts(self.paths)
        self.card_active.set_value(str(counts["active"]))
        self.card_ignored.set_value(str(counts["ignored"]))
        self.card_total.set_value(str(counts["total"]), self.paths.mcp_config.name)

        index = stats.index_stats(self.paths)
        if "error" in index:
            self.card_indexed.set_value("-", index["error"])
            self.card_tools.set_value("-")
            self.card_vectors.set_value("-")
            per_server: dict[str, int] = {}
        else:
            self.card_indexed.set_value(str(index.get("servers", 0)))
            self.card_tools.set_value(str(index.get("tools", 0)))
            self.card_vectors.set_value(str(index.get("vectors", 0)))
            per_server = index.get("per_server", {})

        self.card_errors.set_value(str(self.bus.errors))
        self._clear_charts()
        bar = make_bar_chart("Tool indicizzati per server", list(per_server.items())[:12])
        if bar is not None:
            self.chart_host.addWidget(bar)
        pie = make_pie_chart(
            "Server attivi / ignorati",
            [("attivi", counts["active"], "#2f81f7"), ("ignorati", counts["ignored"], "#6e7681")],
        )
        if pie is not None:
            self.chart_host.addWidget(pie)
        if bar is None and pie is None:
            self.chart_host.addWidget(QLabel("QtCharts non disponibile: usa la tab Servers per i conteggi."))

        self.label_mode.setText(f"Qdrant: {self.paths.qdrant_mode()}  •  Indice: {self.paths.index_name()}")
        env = self.paths.read_env_file(self.paths.env_file)
        self.label_models.setText(
            f"API: {env.get('OPENAI_BASE_URL', 'OpenAI ufficiale')}  •  "
            f"descriptor: {env.get('DESCRIPTOR_MODEL_NAME', '-')}  •  embedding: {env.get('EMBEDDING_MODEL_NAME', '-')}"
        )

    def set_state(self, state: str) -> None:
        from .widgets import status_led

        index = self.layout().itemAt(0)
        layout = index.layout()
        layout.removeWidget(self.led)
        self.led.deleteLater()
        self.led = status_led(state)
        layout.insertWidget(0, self.led)

    # ------------------------------------------------------------- segnali
    def _on_line(self, text: str) -> None:
        self.card_errors.set_value(str(self.bus.errors))

    def _on_request_added(self, rid: int) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(str(rid)))
        self.table.setItem(row, 1, QTableWidgetItem("..."))
        self.table.setItem(row, 2, QTableWidgetItem("in corso"))
        self.table.setItem(row, 3, QTableWidgetItem("-"))
        self._rows[rid] = row
        self.table.scrollToBottom()
        self.card_requests.set_value(str(self.bus.counter))

    def _on_request_updated(self, rid: int, state: str, detail: str) -> None:
        row = self._rows.get(rid)
        if row is None:
            return
        self.table.setItem(row, 1, QTableWidgetItem(detail or self.table.item(row, 1).text()))
        item = QTableWidgetItem(state)
        item.setForeground(Qt.GlobalColor.green if state == "OK" else Qt.GlobalColor.red)
        self.table.setItem(row, 2, item)
        self.table.setItem(row, 3, QTableWidgetItem(self.bus.elapsed(rid)))
        self.table.scrollToBottom()

    def _on_runner_started(self, task: str, rid: int) -> None:
        self._rows.setdefault(rid, self.table.rowCount())

    def _on_runner_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        if ok:
            self.refresh_data()

    def _on_phase(self, text: str) -> None:
        self.phase.setText(text)