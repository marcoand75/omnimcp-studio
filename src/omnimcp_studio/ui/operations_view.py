"""Vista Operazioni: ambiente, indice, server e strumenti, raggruppati."""

from __future__ import annotations

import os

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from .. import i18n
from .. import stats
from ..bus import LogBus
from ..config import AppPaths
from ..runner import Runner


class OperationsView(QWidget):
    settings_changed = Signal()

    def __init__(self, paths: AppPaths, runner: Runner, bus: LogBus, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner
        self.bus = bus

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setVisible(False)
        root.addWidget(self.progress)

        root.addWidget(self._environment_group())
        root.addWidget(self._index_group())
        root.addWidget(self._server_group())
        root.addWidget(self._tools_group())
        root.addStretch(1)

        runner.started.connect(self._on_started)
        runner.progress.connect(self._on_progress)
        runner.finished.connect(self._on_finished)

    # ------------------------------------------------------------- gruppi
    def _environment_group(self) -> QGroupBox:
        group = QGroupBox(i18n.tr("act.group.env"))
        layout = QVBoxLayout(group)
        layout.addWidget(QLabel(i18n.tr("act.group.env.desc")))
        button = QPushButton(i18n.tr("act.setup"))
        button.clicked.connect(self.runner.run_setup)
        layout.addWidget(button)
        return group

    def _index_group(self) -> QGroupBox:
        group = QGroupBox(i18n.tr("act.group.index"))
        layout = QVBoxLayout(group)
        layout.addWidget(QLabel(i18n.tr("act.group.index.desc")))
        buttons = QHBoxLayout()
        index_button = QPushButton(i18n.tr("act.index"))
        index_button.setObjectName("primary")
        index_button.clicked.connect(self.runner.run_index)
        rebuild_button = QPushButton(i18n.tr("act.rebuild"))
        rebuild_button.setObjectName("danger")
        rebuild_button.clicked.connect(self.rebuild_index)
        reset_button = QPushButton(i18n.tr("act.reset"))
        reset_button.setObjectName("danger")
        reset_button.clicked.connect(self.reset_index)
        for button in (index_button, rebuild_button, reset_button):
            buttons.addWidget(button)
        buttons.addStretch(1)
        layout.addLayout(buttons)
        return group

    def _server_group(self) -> QGroupBox:
        group = QGroupBox(i18n.tr("act.group.server"))
        layout = QFormLayout(group)

        form = QHBoxLayout()
        self.transport = QComboBox()
        self.transport.addItems(["http", "stdio"])
        self.transport.setCurrentText(self.paths.transport)
        self.host = QLineEdit(self.paths.host)
        self.port = QSpinBox()
        self.port.setRange(1, 65535)
        self.port.setValue(self.paths.port)
        layout.addRow(i18n.tr("act.transport"), self.transport)
        layout.addRow(i18n.tr("act.host"), self.host)
        layout.addRow(i18n.tr("act.port"), self.port)

        buttons = QHBoxLayout()
        start_button = QPushButton(i18n.tr("act.start_server"))
        start_button.setObjectName("primary")
        start_button.clicked.connect(self.runner.run_serve)
        stop_button = QPushButton(i18n.tr("act.stop"))
        stop_button.clicked.connect(self.runner.stop)
        buttons.addWidget(start_button)
        buttons.addWidget(stop_button)
        buttons.addStretch(1)
        layout.addRow("", buttons)
        return group

    def _tools_group(self) -> QGroupBox:
        group = QGroupBox(i18n.tr("act.group.tools"))
        layout = QHBoxLayout(group)
        doctor_button = QPushButton(i18n.tr("act.diagnose"))
        doctor_button.clicked.connect(self.runner.run_doctor)
        project_button = QPushButton(i18n.tr("act.open_project"))
        project_button.clicked.connect(lambda: self._open(self.paths.omnimcp_dir))
        data_button = QPushButton(i18n.tr("act.open_data"))
        data_button.clicked.connect(lambda: self._open(self.paths.qdrant_path() or self.paths.omnimcp_dir))
        for button in (doctor_button, project_button, data_button):
            layout.addWidget(button)
        layout.addStretch(1)
        return group

    # ------------------------------------------------------------- logica
    def _apply_server_defaults(self) -> None:
        self.paths.transport = self.transport.currentText()
        self.paths.host = self.host.text().strip() or self.paths.host
        self.paths.port = self.port.value()
        self.settings_changed.emit()

    def _on_started(self, task: str, rid: int) -> None:
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)

    def _on_progress(self, value: int, maximum: int) -> None:
        if maximum > 0:
            self.progress.setRange(0, maximum)
            self.progress.setValue(value)

    def _on_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        self.progress.setVisible(False)

    def retranslate(self) -> None:
        # ricostruisce le etichette dei gruppi senza perdere lo stato
        for index, key in enumerate(
            ("act.group.env", "act.group.index", "act.group.server", "act.group.tools")
        ):
            widget = self.layout().itemAt(index + 1).widget()
            if isinstance(widget, QGroupBox):
                widget.setTitle(i18n.tr(key))
        self.layout().update()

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