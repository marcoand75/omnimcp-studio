"""Vista Operazioni: ambiente, indice, server e strumenti, raggruppati.

Layout master-detail: a sinistra i gruppi di azione (controlli), a destra la
colonna di output (avanzamento e ultime righe del processo) che resta sempre
visibile.  Una sola CTA primaria per vista: "Avvia server".
"""

from __future__ import annotations

import os

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from .. import i18n
from .. import stats
from .. import theme
from ..bus import LogBus
from ..config import AppPaths
from ..runner import Runner
from .logs_view import _is_error, _is_warn
from .widgets import sync_splitter_orientation


class OperationsView(QWidget):
    settings_changed = Signal()

    def __init__(self, paths: AppPaths, runner: Runner, bus: LogBus, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner
        self.bus = bus
        self._output: list[str] = []
        self._groups: list[tuple[QGroupBox, str]] = []
        self._texts: list[tuple[QLabel, str]] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        self._splitter = QSplitter(Qt.Orientation.Horizontal)
        self._splitter.setChildrenCollapsible(False)
        self._splitter.setHandleWidth(6)
        self._splitter.addWidget(self._controls_column())
        self._splitter.addWidget(self._output_column())
        self._splitter.setStretchFactor(0, 7)
        self._splitter.setStretchFactor(1, 5)
        self._splitter.setSizes([760, 420])
        root.addWidget(self._splitter, 1)

        runner.started.connect(self._on_started)
        runner.progress.connect(self._on_progress)
        runner.finished.connect(self._on_finished)
        runner.line.connect(self._append_output)

    # ------------------------------------------------------------- colonne
    def _controls_column(self) -> QWidget:
        """Colonna sinistra: i gruppi di azione (scorrevole su schermi compatti)."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        column = QWidget()
        layout = QVBoxLayout(column)
        layout.setContentsMargins(0, 0, 8, 0)
        layout.setSpacing(10)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        layout.addWidget(self._environment_group())
        layout.addWidget(self._index_group())
        layout.addWidget(self._server_group())
        layout.addWidget(self._tools_group())
        layout.addStretch(1)
        scroll.setWidget(column)
        return scroll

    def _output_column(self) -> QWidget:
        """Colonna destra: output del processo (resta sempre visibile)."""
        column = QWidget()
        layout = QVBoxLayout(column)
        layout.setContentsMargins(8, 0, 0, 0)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(6)
        self.output_title = QLabel(i18n.tr("act.output"))
        self.output_title.setObjectName("kicker")
        header.addWidget(self.output_title, 1)

        self.copy_output_button = QPushButton(i18n.tr("editor.copy"))
        self.copy_output_button.setObjectName("editorAction")
        self.copy_output_button.clicked.connect(self._copy_output)
        self.clear_output_button = QPushButton(i18n.tr("log.clear"))
        self.clear_output_button.setObjectName("editorAction")
        self.clear_output_button.clicked.connect(self._clear_output)
        header.addWidget(self.copy_output_button)
        header.addWidget(self.clear_output_button)
        layout.addLayout(header)

        self.output_view = QPlainTextEdit()
        self.output_view.setReadOnly(True)
        self.output_view.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.output_view.setMaximumBlockCount(2000)
        self.output_view.setFont(theme.mono_font(9))
        layout.addWidget(self.output_view, 1)

        self.output_hint = QLabel(i18n.tr("act.output.empty"))
        self.output_hint.setObjectName("faint")
        self.output_hint.setWordWrap(True)
        layout.addWidget(self.output_hint)
        return column

    # ------------------------------------------------------------- gruppi
    def _environment_group(self) -> QGroupBox:
        group = QGroupBox(i18n.tr("act.group.env"))
        self._groups.append((group, "act.group.env"))
        layout = QVBoxLayout(group)
        desc = QLabel(i18n.tr("act.group.env.desc"))
        desc.setWordWrap(True)
        self._texts.append((desc, "act.group.env.desc"))
        layout.addWidget(desc)
        buttons = QHBoxLayout()
        button = QPushButton(i18n.tr("act.setup"))
        button.clicked.connect(self.runner.run_setup)
        self.setup_button = button
        buttons.addWidget(button)
        buttons.addStretch(1)
        layout.addLayout(buttons)
        return group

    def _index_group(self) -> QGroupBox:
        group = QGroupBox(i18n.tr("act.group.index"))
        self._groups.append((group, "act.group.index"))
        layout = QVBoxLayout(group)
        desc = QLabel(i18n.tr("act.group.index.desc"))
        desc.setWordWrap(True)
        self._texts.append((desc, "act.group.index.desc"))
        layout.addWidget(desc)
        buttons = QHBoxLayout()
        index_button = QPushButton(i18n.tr("act.index"))
        index_button.clicked.connect(self.runner.run_index)
        rebuild_button = QPushButton(i18n.tr("act.rebuild"))
        rebuild_button.setObjectName("danger")
        rebuild_button.clicked.connect(self.rebuild_index)
        reset_button = QPushButton(i18n.tr("act.reset"))
        reset_button.setObjectName("danger")
        reset_button.clicked.connect(self.reset_index)
        self.index_button = index_button
        self.rebuild_button = rebuild_button
        self.reset_button = reset_button
        for button in (index_button, rebuild_button, reset_button):
            buttons.addWidget(button)
        buttons.addStretch(1)
        layout.addLayout(buttons)
        return group

    def _server_group(self) -> QGroupBox:
        """Qui si AVVIA/FERMA il server: trasporto/host/porta si impostano in Impostazioni."""
        group = QGroupBox(i18n.tr("act.group.server"))
        self._groups.append((group, "act.group.server"))
        layout = QVBoxLayout(group)

        self.target_label = QLabel()
        self.target_label.setObjectName("muted")
        layout.addWidget(self.target_label)
        self._refresh_target()

        buttons = QHBoxLayout()
        start_button = QPushButton(i18n.tr("act.start_server"))
        start_button.setObjectName("primary")
        start_button.clicked.connect(self.runner.run_serve)
        restart_button = QPushButton(i18n.tr("act.restart"))
        restart_button.clicked.connect(self.runner.restart_serve)
        stop_button = QPushButton(i18n.tr("act.stop"))
        stop_button.clicked.connect(self.runner.stop)
        self.start_button = start_button
        self.restart_button = restart_button
        self.stop_button = stop_button
        buttons.addWidget(start_button)
        buttons.addWidget(restart_button)
        buttons.addWidget(stop_button)
        buttons.addStretch(1)
        layout.addLayout(buttons)

        # guardrail: le azioni disabilitate hanno sempre una spiegazione
        self.guard_hint = QLabel()
        self.guard_hint.setObjectName("faint")
        self.guard_hint.setWordWrap(True)
        layout.addWidget(self.guard_hint)
        return group

    def _refresh_target(self) -> None:
        self.target_label.setText(f"{i18n.tr('act.group.server')}: {self.paths.endpoint_label()}")

    def _tools_group(self) -> QGroupBox:
        group = QGroupBox(i18n.tr("act.group.tools"))
        self._groups.append((group, "act.group.tools"))
        layout = QHBoxLayout(group)
        self.doctor_button = QPushButton(i18n.tr("act.diagnose"))
        self.doctor_button.clicked.connect(self.runner.run_doctor)
        self.project_button = QPushButton(i18n.tr("act.open_project"))
        self.project_button.clicked.connect(lambda: self._open(self.paths.omnimcp_dir))
        self.data_button = QPushButton(i18n.tr("act.open_data"))
        self.data_button.clicked.connect(lambda: self._open(self.paths.qdrant_path() or self.paths.omnimcp_dir))
        for button in (self.doctor_button, self.project_button, self.data_button):
            layout.addWidget(button)
        layout.addStretch(1)
        return group

    # ------------------------------------------------------------- logica
    def _update_guards(self) -> None:
        """Abilita le azioni solo quando i prerequisiti sono soddisfatti."""
        engine_ok = self.paths.omnimcp_exe.exists()
        running = self.runner.running
        ready = running and self.runner.server_ready

        self.start_button.setEnabled(engine_ok and not running)
        self.restart_button.setEnabled(running)
        self.stop_button.setEnabled(running)
        self.index_button.setEnabled(engine_ok and not running)
        self.rebuild_button.setEnabled(engine_ok and not running)
        self.reset_button.setEnabled(engine_ok)
        self.setup_button.setEnabled(not running)

        if not engine_ok:
            self.guard_hint.setText(i18n.tr("guard.engine.missing"))
        elif running and not ready:
            self.guard_hint.setText(i18n.tr("guard.busy"))
        elif ready:
            self.guard_hint.setText(i18n.tr("guard.server.running"))
        else:
            self.guard_hint.setText("")
        self.guard_hint.setVisible(bool(self.guard_hint.text()))

    def _copy_output(self) -> None:
        QApplication.clipboard().setText(self.output_view.toPlainText())

    def _clear_output(self) -> None:
        self._output.clear()
        self.output_view.clear()
        self.output_hint.setVisible(True)

    def _append_output(self, text: str) -> None:
        """Mostra le ultime righe del processo nella colonna di output."""
        text = text.rstrip("\r\n")
        if not text:
            return
        self._output.append(text)
        fmt = QTextCharFormat()
        if _is_error(text):
            fmt.setForeground(QColor(theme.token("danger")))
        elif _is_warn(text):
            fmt.setForeground(QColor(theme.token("warn")))
        elif "Uvicorn running on" in text or "MCP Server starting with" in text:
            fmt.setForeground(QColor(theme.token("info")))
        cursor = self.output_view.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(text + "\n", fmt)
        self.output_view.setTextCursor(cursor)
        self.output_view.ensureCursorVisible()
        self.output_hint.setVisible(False)

    def _on_started(self, task: str, rid: int) -> None:
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self._update_guards()

    def _on_progress(self, value: int, maximum: int) -> None:
        if maximum > 0:
            self.progress.setRange(0, maximum)
            self.progress.setValue(value)

    def set_progress_finished(self) -> None:
        self.progress.setVisible(False)
        self._update_guards()

    def _on_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        self.progress.setVisible(False)
        self._update_guards()

    def retranslate(self) -> None:
        for group, key in self._groups:
            group.setTitle(i18n.tr(key))
        for label, key in self._texts:
            label.setText(i18n.tr(key))
        self.output_title.setText(i18n.tr("act.output"))
        self.copy_output_button.setText(i18n.tr("editor.copy"))
        self.clear_output_button.setText(i18n.tr("log.clear"))
        self.output_hint.setText(i18n.tr("act.output.empty"))
        self.setup_button.setText(i18n.tr("act.setup"))
        self.index_button.setText(i18n.tr("act.index"))
        self.rebuild_button.setText(i18n.tr("act.rebuild"))
        self.reset_button.setText(i18n.tr("act.reset"))
        self.start_button.setText(i18n.tr("act.start_server"))
        self.restart_button.setText(i18n.tr("act.restart"))
        self.stop_button.setText(i18n.tr("act.stop"))
        self.doctor_button.setText(i18n.tr("act.diagnose"))
        self.project_button.setText(i18n.tr("act.open_project"))
        self.data_button.setText(i18n.tr("act.open_data"))
        self._refresh_target()
        self._update_guards()

    def refresh_settings(self) -> None:
        """Chiamata quando le impostazioni (host/porta/trasporto) cambiano."""
        self._refresh_target()
        self._update_guards()

    def _open(self, target) -> None:
        path = str(target)
        if os.path.isdir(path):
            os.startfile(path)  # noqa: S606
        elif os.path.exists(path):
            os.startfile(os.path.dirname(path))  # noqa: S606
        else:
            QMessageBox.information(self, i18n.tr("app.name"), f"{path}")

    def rebuild_index(self) -> None:
        answer = QMessageBox.question(
            self, i18n.tr("reset.title"), i18n.tr("reset.question")
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.runner.stop()
        ok, message = stats.reset_index(self.paths)
        self.runner.line.emit(("" if ok else "[Studio] ") + message)
        if ok:
            self.runner.run_index()

    def reset_index(self) -> None:
        answer = QMessageBox.question(
            self, i18n.tr("reset.server"), i18n.tr("reset.question")
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.runner.stop()
        ok, message = stats.reset_index(self.paths)
        self.runner.line.emit(("" if ok else "[Studio] ") + message)
        self.runner.data_changed.emit()

    # --------------------------------------------------------- responsive
    def resizeEvent(self, event) -> None:  # noqa: ANN001
        """Sotto 1024px il workspace passa a colonna singola."""
        super().resizeEvent(event)
        sync_splitter_orientation(self._splitter, self.width())
