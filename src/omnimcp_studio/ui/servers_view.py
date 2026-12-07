"""Tab Servers: gestione dei server MCP presenti in configurazione."""

from __future__ import annotations

import json

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import stats
from ..config import AppPaths, write_json
from ..runner import Runner


class ServersView(QWidget):
    config_changed = Signal()

    def __init__(self, paths: AppPaths, runner: Runner, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        toolbar = QHBoxLayout()
        self.filter = QLineEdit()
        self.filter.setPlaceholderText("Filtra per nome / comando / url…")
        self.filter.textChanged.connect(self.reload)
        toolbar.addWidget(self.filter, 1)
        for text, slot in (
            ("Ricarica", self.reload),
            ("Indicizza selezionato", self.index_selected),
            ("Ricostruisci indice selezionato", self.rebuild_selected),
        ):
            button = QPushButton(text)
            button.clicked.connect(slot)
            toolbar.addWidget(button)
        toolbar.addWidget(QLabel("Totale: 0"))
        self.counter = toolbar.itemAt(toolbar.count() - 1).widget()
        root.addLayout(toolbar)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Attivo", "Server", "Tipo", "Destinazione", "Tool indicizzati"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        root.addWidget(self.table, 1)

        hint = QLabel("Disattivando un server viene messo in ignore:true (resta in configurazione, non viene indicizzato).")
        hint.setObjectName("muted")
        root.addWidget(hint)

        runner.data_changed.connect(self.reload)
        self.reload()

    # ------------------------------------------------------------- helpers
    def _load(self) -> dict:
        try:
            return json.loads(self.paths.mcp_config.read_text(encoding="utf-8"))
        except Exception as exc:
            QMessageBox.critical(self, "Config non valida", str(exc))
            return {"mcpServers": {}}

    def _save(self, data: dict) -> None:
        write_json(self.paths.mcp_config, data)
        self.config_changed.emit()
        self.reload()

    def reload(self) -> None:
        data = self._load().get("mcpServers", {})
        per_server = {}
        index = stats.index_stats(self.paths)
        if "error" not in index:
            per_server = index.get("per_server", {})
        needle = self.filter.text().strip().lower()
        self.table.setRowCount(0)
        for name, value in sorted(data.items(), key=lambda kv: kv[0].lower()):
            kind = "http" if value.get("url") else "stdio"
            if kind == "http":
                target = value.get("url", "")
            else:
                target = (value.get("command", "") + " " + " ".join(value.get("args", []))).strip()
            if needle and needle not in f"{name} {kind} {target}".lower():
                continue
            row = self.table.rowCount()
            self.table.insertRow(row)
            checkbox = QCheckBox()
            checkbox.setChecked(not value.get("ignore"))
            checkbox.toggled.connect(lambda checked, n=name: self.toggle(n, checked))
            cell = QWidget()
            layout = QHBoxLayout(cell)
            layout.setContentsMargins(6, 0, 6, 0)
            layout.addWidget(checkbox, alignment=Qt.AlignCenter)
            self.table.setCellWidget(row, 0, cell)
            self.table.setItem(row, 1, QTableWidgetItem(name))
            self.table.setItem(row, 2, QTableWidgetItem(kind))
            self.table.setItem(row, 3, QTableWidgetItem(target))
            count = per_server.get(name)
            item = QTableWidgetItem(str(count) if count else "—")
            item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 4, item)
        self.counter.setText(f"Totale: {len(data)}")

    def _selected_name(self) -> str | None:
        row = self.table.currentRow()
        if row < 0:
            return None
        return self.table.item(row, 1).text()

    # ------------------------------------------------------------- azioni
    def toggle(self, name: str, active: bool) -> None:
        data = self._load()
        servers = data.get("mcpServers", {})
        if name not in servers:
            return
        servers[name]["ignore"] = not active
        self._save(data)

    def index_selected(self) -> None:
        name = self._selected_name()
        if not name:
            QMessageBox.information(self, "Selezione", "Seleziona un server dalla tabella.")
            return
        data = self._load()
        servers = data.get("mcpServers", {})
        servers[name]["ignore"] = False
        write_json(self.paths.mcp_config, data)
        self.config_changed.emit()
        self.runner.run_index()

    def rebuild_selected(self) -> None:
        name = self._selected_name()
        if not name:
            QMessageBox.information(self, "Selezione", "Seleziona un server dalla tabella.")
            return
        data = self._load()
        servers = data.get("mcpServers", {})
        servers[name]["ignore"] = False
        servers[name]["overwrite"] = True
        write_json(self.paths.mcp_config, data)
        self.config_changed.emit()
        self.runner.run_index()
