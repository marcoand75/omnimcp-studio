"""Tab Impostazioni: percorsi, preferenze e persistenza dello stato."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ..config import AppPaths


class SettingsView(QWidget):
    changed = Signal()

    def __init__(self, paths: AppPaths, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        deployment = QGroupBox("Deployment OmniMCP")
        form = QFormLayout(deployment)
        self.omnimcp_dir = QLineEdit(paths.omnimcp_dir)
        browse = QPushButton("Sfoglia…")
        browse.clicked.connect(self._browse)
        row = QHBoxLayout()
        row.addWidget(self.omnimcp_dir, 1)
        row.addWidget(browse)
        form.addRow("Cartella progetto", row)
        root.addWidget(deployment)

        defaults = QGroupBox("Preferenze")
        defaults_form = QFormLayout(defaults)
        self.theme = QComboBox()
        self.theme.addItems(["dark", "light"])
        self.theme.setCurrentText(paths.theme)
        self.transport = QComboBox()
        self.transport.addItems(["http", "stdio"])
        self.transport.setCurrentText(paths.transport)
        self.host = QLineEdit(paths.host)
        self.port = QSpinBox()
        self.port.setRange(1, 65535)
        self.port.setValue(paths.port)
        self.log_font = QSpinBox()
        self.log_font.setRange(7, 20)
        self.log_font.setValue(paths.log_font)
        defaults_form.addRow("Tema", self.theme)
        defaults_form.addRow("Trasporto predefinito", self.transport)
        defaults_form.addRow("Host predefinito", self.host)
        defaults_form.addRow("Porta predefinita", self.port)
        defaults_form.addRow("Dimensione carattere log", self.log_font)
        root.addWidget(defaults)

        save = QPushButton("Salva impostazioni")
        save.clicked.connect(self.save)
        root.addWidget(save)

        note = QLabel(
            f"File di stato: {paths.state_file}\n"
            "La cartella deployment contiene .venv, mcp-servers.json, .env e mcp-servers.env."
        )
        note.setObjectName("muted")
        note.setWordWrap(True)
        root.addWidget(note)
        root.addStretch(1)

    def _browse(self) -> None:
        directory = QFileDialog.getExistingDirectory(self, "Seleziona cartella deployment OmniMCP")
        if directory:
            self.omnimcp_dir.setText(directory)

    def save(self) -> None:
        self.paths.omnimcp_dir = self.omnimcp_dir.text().strip() or self.paths.omnimcp_dir
        self.paths.theme = self.theme.currentText()
        self.paths.transport = self.transport.currentText()
        self.paths.host = self.host.text().strip() or self.paths.host
        self.paths.port = self.port.value()
        self.paths.log_font = self.log_font.value()
        self.paths.save_state()
        self.changed.emit()