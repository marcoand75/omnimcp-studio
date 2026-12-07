"""Tab Log: console live dell'output di OmniMCP."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..bus import LogBus

ERROR_TOKENS = (" ERROR ", "Traceback", "Exception", "ERRORE", "failed", "Failed")
WARN_TOKENS = ("WARNING", "warning", "Skipping", "!!")


class LogsView(QWidget):
    def __init__(self, bus: LogBus, paths, parent=None) -> None:
        super().__init__(parent)
        self.bus = bus
        self.paths = paths
        self.all_lines: list[str] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        bar = QHBoxLayout()
        self.filter = QLineEdit()
        self.filter.setPlaceholderText("Filtra testo…")
        self.filter.textChanged.connect(self.rebuild)
        self.level = QComboBox()
        self.level.addItems(["Tutti", "Info", "Attenzione", "Errori"])
        self.level.currentTextChanged.connect(self.rebuild)
        bar.addWidget(self.filter, 1)
        bar.addWidget(self.level)
        autoscroll = QPushButton("Scorrimento automatico: ON")
        autoscroll.setCheckable(True)
        autoscroll.setChecked(True)
        autoscroll.clicked.connect(lambda: self._toggle_autoscroll(autoscroll))
        self._autoscroll = True
        save_button = QPushButton("Salva log…")
        save_button.clicked.connect(self.save_log)
        clear_button = QPushButton("Pulisci")
        clear_button.clicked.connect(self.clear)
        bar.addWidget(autoscroll)
        bar.addWidget(save_button)
        bar.addWidget(clear_button)
        root.addLayout(bar)

        self.view = QPlainTextEdit()
        self.view.setReadOnly(True)
        self.view.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.view.setMaximumBlockCount(20000)
        root.addWidget(self.view, 1)

        bus.line.connect(self.append)

    def _toggle_autoscroll(self, button: QPushButton) -> None:
        self._autoscroll = button.isChecked()
        button.setText(f"Scorrimento automatico: {'ON' if self._autoscroll else 'OFF'}")

    def append(self, text: str) -> None:
        self.all_lines.append(text)
        if not self._matches(text):
            return
        cursor = self.view.textCursor()
        cursor.movePosition(QTextCursor.End)
        cursor.insertText(text + "\n", self._format_for(text))
        if self._autoscroll:
            self.view.setTextCursor(cursor)
            self.view.ensureCursorVisible()

    def _format_for(self, text: str) -> QTextCharFormat:
        fmt = QTextCharFormat()
        if any(token in text for token in ERROR_TOKENS):
            fmt.setForeground(QColor("#ff7b72"))
        elif any(token in text for token in WARN_TOKENS):
            fmt.setForeground(QColor("#d29922"))
        return fmt

    def _matches(self, text: str) -> bool:
        needle = self.filter.text().strip().lower()
        if needle and needle not in text.lower():
            return False
        level = self.level.currentText()
        if level == "Errori":
            return any(token in text for token in ERROR_TOKENS)
        if level == "Attenzione":
            return any(token in text for token in WARN_TOKENS) or any(token in text for token in ERROR_TOKENS)
        if level == "Info":
            return not any(token in text for token in ERROR_TOKENS + WARN_TOKENS)
        return True

    def rebuild(self) -> None:
        self.view.clear()
        cursor = self.view.textCursor()
        cursor.movePosition(QTextCursor.End)
        for line in self.all_lines:
            if self._matches(line):
                cursor.insertText(line + "\n", self._format_for(line))
        if self._autoscroll:
            self.view.setTextCursor(cursor)
            self.view.ensureCursorVisible()

    def save_log(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Salva log", "omnimcp-studio.log", "Log (*.log *.txt)")
        if not path:
            return
        with open(path, "w", encoding="utf-8", errors="replace") as handle:
            handle.write("\n".join(self.all_lines))

    def clear(self) -> None:
        self.all_lines.clear()
        self.view.clear()