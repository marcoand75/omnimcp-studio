"""Tab Azioni: creazione ambiente, indicizzazione, server, reset indice, diagnosi."""

from __future__ import annotations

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

from .. import stats
from ..bus import LogBus
from ..config import AppPaths
from ..runner import Runner


class ActionsView(QWidget):
    settings_changed = Signal()

    def __init__(self, paths: AppPaths, runner: Runner, bus: LogBus, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.runner = runner
        self.bus = bus

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setVisible(False)
        root.addWidget(self.progress)

        environment_box = QGroupBox("Ambiente")
        environment_layout = QVBoxLayout(environment_box)
        setup_button = QPushButton("Crea / aggiorna ambiente locale (uv sync)")
        setup_button.clicked.connect(runner.run_setup)
        environment_layout.addWidget(setup_button)
        info = QLabel(
            "Installa le dipendenze di OmniMCP nella cartella deployment "
            "(.venv). Necessario al primo avvio o dopo un aggiornamento."
        )
        info.setObjectName("muted")
        info.setWordWrap(True)
        environment_layout.addWidget(info)
        root.addWidget(environment_box)

        index_box = QGroupBox("Indice")
        index_layout = QVBoxLayout(index_box)
        index_button = QPushButton("Indicizza i server attivi")
        index_button.clicked.connect(runner.run_index)
        rebuild_button = QPushButton("Ricostruisci indice da zero (elimina qdrant + indicizza)")
        rebuild_button.clicked.connect(self.rebuild_index)
        reset_button = QPushButton("Elimina indice (qdrant_data)")
        reset_button.clicked.connect(self.reset_index)
        for button in (index_button, rebuild_button, reset_button):
            index_layout.addWidget(button)
        root.addWidget(index_box)

        server_box = QGroupBox("Server MCP")
        server_layout = QFormLayout(server_box)
        self.transport = QComboBox()
        self.transport.addItems(["http", "stdio"])
        self.transport.setCurrentText(paths.transport)
        self.transport.currentTextChanged.connect(self._apply_transport)
        self.host = QLineEdit(paths.host)
        self.host.textChanged.connect(self._apply_transport)
        self.port = QSpinBox()
        self.port.setRange(1, 65535)
        self.port.setValue(paths.port)
        self.port.valueChanged.connect(self._apply_transport)
        server_layout.addRow("Trasporto", self.transport)
        server_layout.addRow("Host", self.host)
        server_layout.addRow("Porta", self.port)

        buttons = QHBoxLayout()
        start_button = QPushButton("Avvia server")
        start_button.clicked.connect(runner.run_serve)
        stop_button = QPushButton("Ferma processo")
        stop_button.clicked.connect(runner.stop)
        buttons.addWidget(start_button)
        buttons.addWidget(stop_button)
        server_layout.addRow(buttons)
        root.addWidget(server_box)

        tools_box = QGroupBox("Strumenti")
        tools_layout = QVBoxLayout(tools_box)
        doctor_button = QPushButton("Esegui diagnostica")
        doctor_button.clicked.connect(runner.run_doctor)
        open_project = QPushButton("Apri cartella deployment")
        open_project.clicked.connect(lambda: self._open(paths.omnimcp_dir))
        open_data = QPushButton("Apri cartella dati / indice")
        open_data.clicked.connect(lambda: self._open(paths.qdrant_path() or paths.omnimcp_dir))
        for button in (doctor_button, open_project, open_data):
            tools_layout.addWidget(button)
        root.addWidget(tools_box)

        root.addStretch(1)

        runner.started.connect(self._on_started)
        runner.progress.connect(self._on_progress)
        runner.finished.connect(self._on_finished)
        runner.phase.connect(lambda text: self._set_phase(text))

    # ------------------------------------------------------------- helpers
    def _apply_transport(self) -> None:
        self.paths.transport = self.transport.currentText()
        self.paths.host = self.host.text() or self.paths.host
        self.paths.port = self.port.value()
        self.settings_changed.emit()

    def _set_phase(self, text: str) -> None:
        self._phase = text

    def _on_started(self, task: str, rid: int) -> None:
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self._set_phase(f"{task} in corso…")

    def _on_progress(self, value: int, maximum: int) -> None:
        if maximum > 0:
            self.progress.setRange(0, maximum)
            self.progress.setValue(value)
        elif value == 0 and maximum == 0:
            self.progress.setRange(0, 0)

    def _on_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        self.progress.setVisible(False)
        self._set_phase(f"{task}: {'OK' if ok else 'errore ' + str(code)}")

    def _open(self, target) -> None:
        import os

        path = str(target)
        if os.path.isdir(path):
            os.startfile(path)  # noqa: S606
        elif os.path.exists(path):
            os.startfile(os.path.dirname(path))
        else:
            QMessageBox.information(self, "Apri", f"Percorso non trovato: {path}")

    def rebuild_index(self) -> None:
        answer = QMessageBox.question(
            self,
            "Ricostruisci indice",
            "Verrà eliminato l'indice corrente e rifatta l'indicizzazione. Continuare?",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.runner.stop()
        ok, message = stats.reset_index(self.paths)
        self.runner.line.emit(message if ok else f"[Studio] {message}")
        if ok:
            self.runner.run_index()

    def reset_index(self) -> None:
        answer = QMessageBox.question(
            self, "Elimina indice", "Eliminare definitivamente qdrant_data?"
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.runner.stop()
        ok, message = stats.reset_index(self.paths)
        self.runner.line.emit(message if ok else f"[Studio] {message}")
        self.runner.data_changed.emit()