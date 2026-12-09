"""Vista Configurazione: editor dei file di OmniMCP."""

from __future__ import annotations

import json

from PySide6.QtGui import QFont, QFontInfo

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .. import i18n
from .. import theme
from ..config import AppPaths, validate_env_text


class ConfigEditorView(QWidget):
    config_changed = Signal()

    FILES = ("mcp-servers.json", ".env", "mcp-servers.env")

    def __init__(self, paths: AppPaths, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.editors: dict[str, QPlainTextEdit] = {}
        self.status: dict[str, QLabel] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        self.tabs = QTabWidget()
        for filename in self.FILES:
            page = QWidget()
            layout = QVBoxLayout(page)
            layout.setContentsMargins(0, 0, 0, 0)

            editor = QPlainTextEdit()
            editor.setLineWrapMode(QPlainTextEdit.NoWrap)
            font = QFont("Cascadia Mono", 10)
            if not QFontInfo(font).exactMatch():
                font = QFont("Consolas", 10)
            font.setStyleHint(QFont.StyleHint.Monospace)
            font.setFixedPitch(True)
            editor.setFont(font)
            layout.addWidget(editor, 1)
            self.editors[filename] = editor

            bar = QHBoxLayout()
            label = QLabel(i18n.tr("cfg.status"))
            label.setObjectName("muted")
            status = QLabel("-")
            status.setObjectName("muted")
            status.setFont(theme.mono_font(9))
            self.status[filename] = status
            bar.addWidget(label)
            bar.addWidget(status, 1)

            reload_button = QPushButton(i18n.tr("cfg.reload"))
            reload_button.setObjectName("flat")
            reload_button.clicked.connect(lambda _=False, f=filename: self.load(f))
            save_button = QPushButton(i18n.tr("cfg.save"))
            save_button.setObjectName("primary")
            save_button.clicked.connect(lambda _=False, f=filename: self.save(f))
            bar.addWidget(reload_button)
            bar.addWidget(save_button)

            if filename.endswith(".json"):
                format_button = QPushButton(i18n.tr("cfg.format"))
                format_button.clicked.connect(lambda _=False, f=filename: self.format_json(f))
                bar.addWidget(format_button)
            open_button = QPushButton(i18n.tr("cfg.open"))
            open_button.clicked.connect(lambda _=False, f=filename: self.open_external(f))
            bar.addWidget(open_button)

            layout.addLayout(bar)
            self.tabs.addTab(page, filename)
        root.addWidget(self.tabs)

        note = QLabel(i18n.tr("cfg.note"))
        note.setObjectName("muted")
        note.setWordWrap(True)
        root.addWidget(note)
        self.note = note

        for filename in self.FILES:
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
            self.status[filename].setText(f"{i18n.tr('cfg.loaded')} · {path}")
        except Exception as exc:
            editor.setPlainText("")
            self.status[filename].setText(f"{i18n.tr('cfg.invalid_json')}: {exc}")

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
        text = self.editors[filename].toPlainText()
        error = self._validate(filename, text)
        if error:
            QMessageBox.warning(self, i18n.tr("cfg.invalid_json"), error)
            return
        path = self.path_for(filename)
        if path.exists():
            path.with_suffix(path.suffix + ".bak").write_text(
                path.read_text(encoding="utf-8", errors="replace"), encoding="utf-8"
            )
        path.write_text(text, encoding="utf-8")
        self.status[filename].setText(f"{i18n.tr('cfg.saved')} · {i18n.tr('cfg.backup')}")
        self.config_changed.emit()

    def format_json(self, filename: str) -> None:
        editor = self.editors[filename]
        try:
            data = json.loads(editor.toPlainText())
        except Exception as exc:
            QMessageBox.warning(self, i18n.tr("cfg.invalid_json"), str(exc))
            return
        editor.setPlainText(json.dumps(data, indent=2, ensure_ascii=False))
        self.status[filename].setText(f"{i18n.tr('cfg.status')}: JSON")

    def open_external(self, filename: str) -> None:
        import os

        os.startfile(str(self.path_for(filename)))  # noqa: S606

    def retranslate(self) -> None:
        for index, filename in enumerate(self.FILES):
            self.tabs.setTabText(index, filename)
        self.note.setText(i18n.tr("cfg.note"))
        for filename in self.FILES:
            self.load(filename)