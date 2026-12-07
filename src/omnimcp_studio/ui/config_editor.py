"""Tab Config: editor dei file di configurazione OmniMCP."""

from __future__ import annotations

import json

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from ..config import AppPaths, expand_env_refs, validate_env_text


class ConfigEditorView(QWidget):
    config_changed = Signal()

    FILES = (
        ("mcp-servers.json", "json"),
        (".env", "env"),
        ("mcp-servers.env", "env"),
    )

    def __init__(self, paths: AppPaths, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.editors: dict[str, QPlainTextEdit] = {}
        self.status: dict[str, QLabel] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        self.tabs = QTabWidget()
        for filename, kind in self.FILES:
            page = QWidget()
            layout = QVBoxLayout(page)
            layout.setContentsMargins(0, 0, 0, 0)
            editor = QPlainTextEdit()
            editor.setLineWrapMode(QPlainTextEdit.NoWrap)
            layout.addWidget(editor, 1)
            self.editors[filename] = editor

            bar = QHBoxLayout()
            reload_button = QPushButton("Ricarica")
            reload_button.clicked.connect(lambda _=False, f=filename: self.load(f))
            save_button = QPushButton("Salva")
            save_button.clicked.connect(lambda _=False, f=filename: self.save(f))
            bar.addWidget(QLabel("Stato:"))
            status = QLabel("-")
            status.setObjectName("muted")
            self.status[filename] = status
            bar.addWidget(status, 1)
            if kind == "json":
                format_button = QPushButton("Formatta JSON")
                format_button.clicked.connect(lambda _=False, f=filename: self.format_json(f))
                bar.addWidget(format_button)
            open_button = QPushButton("Apri…")
            open_button.clicked.connect(lambda _=False, f=filename: self.open_external(f))
            bar.addWidget(open_button)
            bar.addWidget(reload_button)
            bar.addWidget(save_button)
            layout.addLayout(bar)
            self.tabs.addTab(page, filename)
        root.addWidget(self.tabs)

        note = QLabel(
            "I valori {env:VAR} nei file JSON sono risolti da OmniMCP usando "
            "mcp-servers.env (gestito qui sotto). Non serve espandere i riferimenti a mano."
        )
        note.setObjectName("muted")
        note.setWordWrap(True)
        root.addWidget(note)

        for filename, _ in self.FILES:
            self.load(filename)

    # ------------------------------------------------------------- helpers
    def path_for(self, filename: str):
        return {
            "mcp-servers.json": self.paths.mcp_config,
            ".env": self.paths.env_file,
            "mcp-servers.env": self.paths.mcp_env_file,
        }[filename]

    def load(self, filename: str) -> None:
        editor = self.editors[filename]
        path = self.path_for(filename)
        try:
            editor.setPlainText(path.read_text(encoding="utf-8", errors="replace"))
            self.status[filename].setText(f"caricato ({path})")
        except Exception as exc:
            editor.setPlainText("")
            self.status[filename].setText(f"non leggibile: {exc}")

    def _validate(self, filename: str, text: str) -> str | None:
        if filename.endswith(".json"):
            try:
                json.loads(text)
                return None
            except Exception as exc:
                return str(exc)
        errors = validate_env_text(text)
        return "; ".join(errors) if errors else None

    def save(self, filename: str) -> None:
        editor = self.editors[filename]
        text = editor.toPlainText()
        error = self._validate(filename, text)
        if error:
            QMessageBox.warning(self, "Validazione", f"Contenuto non valido:\n{error}")
            return
        path = self.path_for(filename)
        if path.exists():
            path.with_suffix(path.suffix + ".bak").write_text(
                path.read_text(encoding="utf-8", errors="replace"), encoding="utf-8"
            )
        path.write_text(text, encoding="utf-8")
        self.status[filename].setText(f"salvato ({len(text.splitlines())} righe)")
        self.config_changed.emit()

    def format_json(self, filename: str) -> None:
        editor = self.editors[filename]
        try:
            data = json.loads(editor.toPlainText())
        except Exception as exc:
            QMessageBox.warning(self, "Formattazione", f"JSON non valido: {exc}")
            return
        editor.setPlainText(json.dumps(data, indent=2, ensure_ascii=False))
        self.status[filename].setText("formattato (salva per applicare)")

    def open_external(self, filename: str) -> None:
        import os

        os.startfile(str(self.path_for(filename)))  # noqa: S606  (azione esplicita dell'utente)