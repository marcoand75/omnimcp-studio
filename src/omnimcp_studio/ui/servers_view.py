"""Vista Server: ricerca, attivazione, azioni per singolo server.

Layout master-detail: a sinistra la tabella dei server (master), a destra il
dettaglio del server selezionato con lo stato e le azioni (Attiva/Disattiva).
Lo stato e' disegnato come status pill dentro la cella: resta un item
ordinabile, quindi l'ordinamento delle colonne non disallinea i dati.
"""

from __future__ import annotations

import json

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSplitter,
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
from .widgets import (
    SortItem,
    StatusPillDelegate,
    configure_table,
    mutate_table,
    sync_splitter_orientation,
)


class ServersView(QWidget):
    config_changed = Signal()

    def __init__(self, paths: AppPaths, runner: Runner, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner
        self._selected_name: str | None = None
        self._detail_captions: list[tuple[QLabel, str]] = []
        self._cached_stats: dict[str, dict] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        toolbar = QHBoxLayout()
        self.filter = QLineEdit()
        self.filter.setPlaceholderText(i18n.tr("srv.search"))
        self.filter.setClearButtonEnabled(True)
        self.filter.textChanged.connect(self.reload)
        toolbar.addWidget(self.filter, 1)

        self.reload_button = QPushButton(i18n.tr("srv.reload"))
        self.reload_button.setObjectName("flat")
        self.reload_button.clicked.connect(self.reload)
        self.index_button = QPushButton(i18n.tr("srv.index_one"))
        self.index_button.clicked.connect(self.index_selected)
        self.rebuild_button = QPushButton(i18n.tr("srv.rebuild_one"))
        self.rebuild_button.clicked.connect(self.rebuild_selected)
        for button in (self.reload_button, self.index_button, self.rebuild_button):
            toolbar.addWidget(button)
        self.counter = QLabel()
        self.counter.setObjectName("muted")
        self.counter.setFont(theme.mono_font(10))
        toolbar.addWidget(self.counter)
        root.addLayout(toolbar)

        # workspace split 7fr/5fr: tabella a sinistra, dettaglio a destra
        self._splitter = QSplitter(Qt.Orientation.Horizontal)
        self._splitter.setChildrenCollapsible(False)
        self._splitter.setHandleWidth(6)
        self._splitter.addWidget(self._table_panel())
        self._splitter.addWidget(self._detail_panel())
        self._splitter.setStretchFactor(0, 7)
        self._splitter.setStretchFactor(1, 5)
        self._splitter.setSizes([760, 420])
        root.addWidget(self._splitter, 1)

        self.hint = QLabel(i18n.tr("cfg.note"))
        self.hint.setObjectName("muted")
        self.hint.setWordWrap(True)
        root.addWidget(self.hint)

        runner.data_changed.connect(self.reload)
        self.reload()

    # ------------------------------------------------------------- pannelli
    def _table_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 8, 0)
        layout.setSpacing(8)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels([
            i18n.tr("srv.col.active"), i18n.tr("srv.col.name"), i18n.tr("srv.col.type"),
            i18n.tr("srv.col.tools"), i18n.tr("dash.col.calls"), i18n.tr("dash.col.errors"),
            i18n.tr("dash.col.latency"), i18n.tr("dash.col.last"),
        ])
        configure_table(self.table, mono_columns=(3, 4, 5, 6, 7))
        header = self.table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 76)
        self.table.setColumnWidth(2, 62)
        self.table.setColumnWidth(3, 58)
        self.table.setColumnWidth(4, 78)
        self.table.setColumnWidth(5, 60)
        self.table.setColumnWidth(6, 76)
        self.table.setColumnWidth(7, 98)
        self.table.setItemDelegateForColumn(0, StatusPillDelegate(self.table))
        self.table.itemSelectionChanged.connect(self._on_selection)
        layout.addWidget(self.table, 1)

        self.empty_hint = QLabel(i18n.tr("srv.empty"))
        self.empty_hint.setObjectName("faint")
        self.empty_hint.setWordWrap(True)
        layout.addWidget(self.empty_hint)
        return panel

    def _detail_panel(self) -> QWidget:
        panel = QWidget()
        outer = QVBoxLayout(panel)
        outer.setContentsMargins(8, 0, 0, 0)
        outer.setSpacing(0)

        self.detail_group = QGroupBox(i18n.tr("dash.detail.title"))
        layout = QVBoxLayout(self.detail_group)
        layout.setSpacing(8)

        self.detail_title = QLabel("")
        self.detail_title.setObjectName("h2")
        self.detail_title.setWordWrap(True)
        self.detail_title.setVisible(False)
        layout.addWidget(self.detail_title)

        self.detail_hint = QLabel(i18n.tr("dash.detail.hint"))
        self.detail_hint.setObjectName("muted")
        self.detail_hint.setWordWrap(True)
        layout.addWidget(self.detail_hint)

        self.detail_type = self._row(layout, "dash.detail.type")
        self.detail_target = self._row(layout, "dash.detail.target")
        self.detail_tools = self._row(layout, "dash.detail.tools")
        self.detail_calls = self._row(layout, "dash.col.calls")
        self.detail_errors = self._row(layout, "dash.col.errors")
        self.detail_latency = self._row(layout, "dash.col.latency")
        self.detail_last_tool = self._row(layout, "dash.detail.last_tool")
        self.detail_state = self._row(layout, "dash.detail.state")
        self.detail_last_err = QLabel("")
        self.detail_last_err.setObjectName("muted")
        self.detail_last_err.setWordWrap(True)
        self.detail_last_err.setVisible(False)
        layout.addWidget(self.detail_last_err)

        buttons = QHBoxLayout()
        self.toggle_button = QPushButton(i18n.tr("dash.action.deactivate"))
        self.toggle_button.clicked.connect(self.toggle_selected)
        buttons.addWidget(self.toggle_button)
        buttons.addStretch(1)
        layout.addLayout(buttons)

        # guardrail: le azioni che richiedono una riga selezionata
        self.guard_hint = QLabel()
        self.guard_hint.setObjectName("faint")
        self.guard_hint.setWordWrap(True)
        layout.addWidget(self.guard_hint)
        layout.addStretch(1)

        outer.addWidget(self.detail_group)
        outer.addStretch(1)
        return panel

    def _row(self, layout: QVBoxLayout, key: str) -> QLabel:
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        caption = QLabel(i18n.tr(key))
        caption.setObjectName("muted")
        self._detail_captions.append((caption, key))
        value = QLabel("-")
        value.setObjectName("mono")
        value.setWordWrap(True)
        value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        row_layout.addWidget(caption)
        row_layout.addWidget(value, 1)
        layout.addWidget(row)
        return value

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

    def apply_stats_snapshot(self, snapshot: dict) -> None:
        """Cache live/persisted per-server stats so reload/selection never blocks on Qdrant."""
        self._cached_stats = dict(snapshot.get("servers") or {})
        self.reload()

    def reload(self) -> None:
        data = self._load().get("mcpServers", {})
        needle = self.filter.text().strip().lower()

        rows = sorted(
            data.items(), key=lambda kv: (kv[1].get("ignore", False), kv[0].lower())
        )
        visible = [
            (name, value) for name, value in rows
            if not needle or needle in f"{name} {_kind(value)} {_target(value)}".lower()
        ]

        selected = self._selected_name

        def fill() -> None:
            self.table.setRowCount(0)
            for name, value in visible:
                row = self.table.rowCount()
                self.table.insertRow(row)

                # colonna "attivo": status pill (success/neutral)
                active = QTableWidgetItem(
                    i18n.tr("dash.value.yes") if not value.get("ignore") else i18n.tr("dash.value.no")
                )
                active.setData(
                    Qt.ItemDataRole.UserRole,
                    "success" if not value.get("ignore") else "neutral",
                )
                active.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, 0, active)

                name_item = QTableWidgetItem(name)
                name_item.setData(Qt.ItemDataRole.UserRole, name)
                self.table.setItem(row, 1, name_item)

                kind = QTableWidgetItem(_kind(value))
                kind.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, 2, kind)

                cached = self._cached_stats.get(name, {})
                count = int(cached.get("indexed_tools", 0) or 0)
                tools = SortItem(str(count) if count else "—", sort_key=count or -1)
                tools.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                tools.setFont(theme.mono_font(9))
                self.table.setItem(row, 3, tools)

                calls_val = int(cached.get("calls", 0) or 0)
                calls_it = SortItem(str(calls_val), sort_key=calls_val)
                calls_it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                calls_it.setFont(theme.mono_font(9))
                self.table.setItem(row, 4, calls_it)

                err_val = int(cached.get("errors", 0) or 0)
                err_it = SortItem(str(err_val), sort_key=err_val)
                err_it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                err_it.setFont(theme.mono_font(9))
                if err_val > 0:
                    err_it.setForeground(QBrush(QColor(theme.token("danger"))))
                self.table.setItem(row, 5, err_it)

                avg_ms = float(cached.get("avg_ms", 0.0) or 0.0)
                lat_text = "—" if avg_ms <= 0 else (f"{avg_ms / 1000:.2f}s" if avg_ms >= 1000 else f"{avg_ms:.0f}ms")
                lat_it = SortItem(lat_text, sort_key=avg_ms)
                lat_it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                lat_it.setFont(theme.mono_font(9))
                self.table.setItem(row, 6, lat_it)

                raw_ts = str(cached.get("last_used", "") or "")
                short_ts = f"{raw_ts[8:10]}/{raw_ts[5:7]} {raw_ts[11:16]}" if len(raw_ts) >= 16 and "T" in raw_ts else (raw_ts or "—")
                ts_it = SortItem(short_ts, sort_key=raw_ts)
                ts_it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                ts_it.setFont(theme.mono_font(9))
                self.table.setItem(row, 7, ts_it)

        mutate_table(self.table, fill)

        if selected:
            for row in range(self.table.rowCount()):
                item = self.table.item(row, 1)
                if item is not None and item.data(Qt.ItemDataRole.UserRole) == selected:
                    self.table.selectRow(row)
                    break
        elif self.table.rowCount() > 0:
            self.table.selectRow(0)

        self.counter.setText(f"{len(visible)} / {len(data)}")
        self.empty_hint.setVisible(not visible)
        self._update_detail()

    # -------------------------------------------------------------- dettaglio
    def _on_selection(self) -> None:
        self._update_detail()

    def _update_detail(self) -> None:
        row = self.table.currentRow()
        item = self.table.item(row, 1) if row >= 0 else None
        name = item.data(Qt.ItemDataRole.UserRole) if item is not None else None
        self._selected_name = str(name) if name else None

        if not self._selected_name:
            self.detail_title.clear()
            self.detail_title.setVisible(False)
            self.detail_hint.setText(i18n.tr("dash.detail.empty"))
            for value in (
                self.detail_type, self.detail_target, self.detail_tools,
                self.detail_calls, self.detail_errors, self.detail_latency,
                self.detail_last_tool, self.detail_state,
            ):
                value.setText("—")
            self.detail_last_err.setVisible(False)
            self.toggle_button.setText(i18n.tr("dash.action.deactivate"))
            self.toggle_button.setEnabled(False)
            self.guard_hint.setText(i18n.tr("guard.no.selection"))
            self.guard_hint.setVisible(True)
            return

        servers = {row_data["name"]: row_data for row_data in stats.server_rows(self.paths)}
        data = servers.get(self._selected_name)
        if data is None:
            return
        self.detail_title.setText(self._selected_name)
        self.detail_title.setVisible(True)
        self.detail_hint.setText(i18n.tr("dash.detail.hint"))
        self.detail_type.setText(str(data["type"]))
        self.detail_target.setText(str(data["target"]))
        cached = self._cached_stats.get(self._selected_name, {})
        count = int(cached.get("indexed_tools", 0) or 0)
        self.detail_tools.setText(str(count) if count else "—")
        calls = int(cached.get("calls", 0) or 0)
        self.detail_calls.setText(str(calls))
        err_val = int(cached.get("errors", 0) or 0)
        self.detail_errors.setText(str(err_val))
        self.detail_errors.setStyleSheet(f"color: {theme.token('danger')};" if err_val > 0 else "")
        avg_ms = float(cached.get("avg_ms", 0.0) or 0.0)
        self.detail_latency.setText("—" if avg_ms <= 0 else (f"{avg_ms / 1000:.2f}s" if avg_ms >= 1000 else f"{avg_ms:.0f}ms"))
        self.detail_last_tool.setText(str(cached.get("last_tool") or "—"))
        last_err = str(cached.get("last_error") or "")
        if last_err:
            self.detail_last_err.setText(f"{i18n.tr('dash.last_error')}: {last_err}")
            self.detail_last_err.setStyleSheet(f"color: {theme.token('danger')};")
            self.detail_last_err.setVisible(True)
        else:
            self.detail_last_err.setVisible(False)
        active = bool(data["active"])
        self.detail_state.setText(i18n.tr("state.active") if active else i18n.tr("state.inactive"))
        self.detail_state.setStyleSheet(
            f"color: {theme.token('success') if active else theme.token('muted')};"
        )
        self.toggle_button.setText(
            i18n.tr("dash.action.deactivate") if active else i18n.tr("dash.action.activate")
        )
        self.toggle_button.setEnabled(True)
        self.guard_hint.setVisible(False)

    def _selected(self) -> str | None:
        return self._selected_name

    def retranslate(self) -> None:
        self.filter.setPlaceholderText(i18n.tr("srv.search"))
        self.reload_button.setText(i18n.tr("srv.reload"))
        self.index_button.setText(i18n.tr("srv.index_one"))
        self.rebuild_button.setText(i18n.tr("srv.rebuild_one"))
        self.table.setHorizontalHeaderLabels([
            i18n.tr("srv.col.active"), i18n.tr("srv.col.name"), i18n.tr("srv.col.type"),
            i18n.tr("srv.col.tools"), i18n.tr("dash.col.calls"), i18n.tr("dash.col.errors"),
            i18n.tr("dash.col.latency"), i18n.tr("dash.col.last"),
        ])
        self.hint.setText(i18n.tr("cfg.note"))
        self.empty_hint.setText(i18n.tr("srv.empty"))
        self.detail_group.setTitle(i18n.tr("dash.detail.title"))
        for caption, key in self._detail_captions:
            caption.setText(i18n.tr(key))
        self.guard_hint.setText(i18n.tr("guard.no.selection"))
        self.reload()

    # ------------------------------------------------------------- azioni
    def toggle(self, name: str, active: bool) -> None:
        data = self._load()
        servers = data.get("mcpServers", {})
        if name not in servers:
            return
        servers[name]["ignore"] = not active
        self._save(data)

    def toggle_selected(self) -> None:
        """Attiva o disattiva il server selezionato."""
        name = self._selected()
        if not name:
            QMessageBox.information(self, i18n.tr("app.name"), i18n.tr("guard.no.selection"))
            return
        rows = {row_data["name"]: row_data for row_data in stats.server_rows(self.paths)}
        data = rows.get(name)
        if data is None:
            return
        self.toggle(name, not data["active"])

    def index_selected(self) -> None:
        name = self._selected()
        if not name:
            QMessageBox.information(self, i18n.tr("app.name"), i18n.tr("guard.no.selection"))
            return
        data = self._load()
        data["mcpServers"][name]["ignore"] = False
        write_json(self.paths.mcp_config, data)
        self.config_changed.emit()
        self.runner.run_index()

    def rebuild_selected(self) -> None:
        name = self._selected()
        if not name:
            QMessageBox.information(self, i18n.tr("app.name"), i18n.tr("guard.no.selection"))
            return
        data = self._load()
        data["mcpServers"][name]["ignore"] = False
        data["mcpServers"][name]["overwrite"] = True
        write_json(self.paths.mcp_config, data)
        self.config_changed.emit()
        self.runner.run_index()

    # --------------------------------------------------------- responsive
    def resizeEvent(self, event) -> None:  # noqa: ANN001
        """Sotto 1024px il workspace passa a colonna singola."""
        super().resizeEvent(event)
        sync_splitter_orientation(self._splitter, self.width())


def _kind(value: dict) -> str:
    return "http" if value.get("url") else "stdio"


def _target(value: dict) -> str:
    if value.get("url"):
        return value["url"]
    command = value.get("command", "")
    args = " ".join(value.get("args", []))
    return (command + (" " + args if args else "")).strip()
