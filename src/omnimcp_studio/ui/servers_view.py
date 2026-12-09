"""Vista Server: ricerca, attivazione, azioni per singolo server."""

from __future__ import annotations

import json

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import i18n
from .. import stats
from .. import theme
from ..config import AppPaths, write_json
from ..runner import Runner


class ServersView(QWidget):
    config_changed = Signal()

    def __init__(self, paths: AppPaths, runner: Runner, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        toolbar = QHBoxLayout()
        self.filter = QLineEdit()
        self.filter.setPlaceholderText(i18n.tr("srv.search"))
        self.filter.setClearButtonEnabled(True)
        self.filter.textChanged.connect(self.reload)
        toolbar.addWidget(self.filter, 1)
        for text, slot in (
            (i18n.tr("srv.reload"), self.reload),
            (i18n.tr("srv.index_one"), self.index_selected),
            (i18n.tr("srv.rebuild_one"), self.rebuild_selected),
        ):
            button = QPushButton(text)
            button.clicked.connect(slot)
            toolbar.addWidget(button)
        self.counter = QLabel()
        self.counter.setObjectName("muted")
        self.counter.setFont(theme.mono_font(10))
        toolbar.addWidget(self.counter)
        root.addLayout(toolbar)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            i18n.tr("srv.col.active"), i18n.tr("srv.col.name"), i18n.tr("srv.col.type"),
            i18n.tr("srv.col.target"), i18n.tr("srv.col.tools"),
        ])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        root.addWidget(self.table, 1)

        self.hint = QLabel(i18n.tr("cfg.note"))
        self.hint.setObjectName("muted")
        self.hint.setWordWrap(True)
        root.addWidget(self.hint)

        runner.data_changed.connect(self.reload)
        self.reload()

    # ------------------------------------------------------------- helpers
    def _load(self) -> dict:
        try:
            return json.loads(self.paths.mcp_config.read_text(encoding="utf-8"))
        except Exception as exc:
            QMessageBox.critical(self, i18n.tr("cfg.invalid_json"), str(exc))
            return {"mcpServers": {}}

    def _save(self, data: dict) -> None:
        write_json(self.paths.mcp_config, data)
        self.config_changed.emit()
        self.reload()

    def reload(self) -> None:
        data = self._load().get("mcpServers", {})
        per_server: dict[str, int] = {}
        index = stats.index_stats(self.paths)
        if "error" not in index:
            per_server = index.get("per_server", {})
        needle = self.filter.text().strip().lower()
        self.table.setRowCount(0)
        for name, value in sorted(data.items(), key=lambda kv: (kv[1].get("ignore", False), kv[0].lower())):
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
            layout.setContentsMargins(8, 0, 8, 0)
            layout.addWidget(checkbox, alignment=Qt.AlignCenter)
            self.table.setCellWidget(row, 0, cell)

            self.table.setItem(row, 1, QTableWidgetItem(name))
            self.table.setItem(row, 2, QTableWidgetItem(kind))
            self.table.setItem(row, 3, QTableWidgetItem(target))
            count = per_server.get(name)
            item = QTableWidgetItem(str(count) if count else "—")
            item.setTextAlignment(Qt.AlignCenter)
            item.setFont(theme.mono_font(10))
            self.table.setItem(row, 4, item)

        self.counter.setText(f"{len(data)}")
        if self.table.rowCount() == 0 and needle:
            self.table.setRowCount(1)
            self.table.setItem(0, 1, QTableWidgetItem(i18n.tr("srv.empty")))
            self.table.setRowCount(0)

    def _selected(self) -> str | None:
        row = self.table.currentRow()
        return self.table.item(row, 1).text() if row >= 0 else None

    def retranslate(self) -> None:
        self.filter.setPlaceholderText(i18n.tr("srv.search"))
        self.table.setHorizontalHeaderLabels([
            i18n.tr("srv.col.active"), i18n.tr("srv.col.name"), i18n.tr("srv.col.type"),
            i18n.tr("srv.col.target"), i18n.tr("srv.col.tools"),
        ])
        for index in range(self.table.columnCount()):
            pass
        self.hint.setText(i18n.tr("cfg.note"))
        self.reload()

    # ------------------------------------------------------------- azioni
    def toggle(self, name: str, active: bool) -> None:
        data = self._load()
        servers = data.get("mcpServers", {})
        if name not in servers:
            return
        servers[name]["ignore"] = not active
        self._save(data)

    def index_selected(self) -> None:
        name = self._selected()
        if not name:
            QMessageBox.information(self, i18n.tr("app.name"), i18n.tr("srv.select"))
            return
        data = self._load()
        data["mcpServers"][name]["ignore"] = False
        write_json(self.paths.mcp_config, data)
        self.config_changed.emit()
        self.runner.run_index()

    def rebuild_selected(self) -> None:
        name = self._selected()
        if not name:
            QMessageBox.information(self, i18n.tr("app.name"), i18n.tr("srv.select"))
            return
        data = self._load()
        data["mcpServers"][name]["ignore"] = False
        data["mcpServers"][name]["overwrite"] = True
        write_json(self.paths.mcp_config, data)
        self.config_changed.emit()
        self.runner.run_index()