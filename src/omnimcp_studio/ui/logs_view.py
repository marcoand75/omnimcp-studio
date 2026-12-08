"""Vista Log: console live con filtri."""

from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QFontInfo, QTextCharFormat, QTextCursor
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

from .. import i18n
from ..bus import LogBus
from ..config import AppPaths

ERROR_TOKENS = (" ERROR ", "Traceback", "Exception", "ERRORE", "failed", "Failed")
WARN_TOKENS = ("WARNING", "warning", "Skipping", "!!")


class LogsView(QWidget):
    def __init__(self, bus: LogBus, paths: AppPaths, parent=None) -> None:
        super().__init__(parent)
        self.bus = bus
        self.paths = paths
        self.all_lines: list[str] = []
        self._autoscroll = True

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        bar = QHBoxLayout()
        self.filter = QLineEdit()
        self.filter.setPlaceholderText(i18n.tr("log.filter"))
        self.filter.setClearButtonEnabled(True)
        self.filter.textChanged.connect(self.rebuild)
        self.level = QComboBox()
        self.level.addItems([
            i18n.tr("log.all"), i18n.tr("log.info"),
            i18n.tr("log.warn"), i18n.tr("log.error"),
        ])
        self.level.currentTextChanged.connect(self.rebuild)
        self.autoscroll_button = QPushButton(i18n.tr("log.autoscroll"))
        self.autoscroll_button.setCheckable(True)
        self.autoscroll_button.setChecked(True)
        self.autoscroll_button.clicked.connect(self._toggle_autoscroll)
        save_button = QPushButton(i18n.tr("log.save"))
        save_button.clicked.connect(self.save_log)
        clear_button = QPushButton(i18n.tr("log.clear"))
        clear_button.clicked.connect(self.clear)
        for widget in (self.filter, self.level, self.autoscroll_button, save_button, clear_button):
            bar.addWidget(widget)
        root.addLayout(bar)

        self.view = QPlainTextEdit()
        self.view.setReadOnly(True)
        self.view.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.view.setMaximumBlockCount(20000)
        font = QFont("Cascadia Mono", self.paths.log_font)
        if not QFontInfo(font).exactMatch():
            font = QFont("Consolas", self.paths.log_font)
        font.setStyleHint(QFont.StyleHint.Monospace)
        font.setFixedPitch(True)
        self.view.setFont(font)
        root.addWidget(self.view, 1)

        bus.line.connect(self.append)

    def _toggle_autoscroll(self) -> None:
        self._autoscroll = self.autoscroll_button.isChecked()

    def append(self, text: str) -> None:
        text = text.rstrip("\r\n")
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
        level = self.level.currentIndex()
        if level == 3:
            return any(token in text for token in ERROR_TOKENS)
        if level == 2:
            return any(token in text for token in WARN_TOKENS) or any(token in text for token in ERROR_TOKENS)
        if level == 1:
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
        path, _ = QFileDialog.getSaveFileName(self, i18n.tr("log.save"), "omnimcp-studio.log", "Log (*.log *.txt)")
        if not path:
            return
        with open(path, "w", encoding="utf-8", errors="replace") as handle:
            handle.write("\n".join(self.all_lines))

    def clear(self) -> None:
        self.all_lines.clear()
        self.view.clear()

    def retranslate(self) -> None:
        self.filter.setPlaceholderText(i18n.tr("log.filter"))
        self.level.clear()
        self.level.addItems([
            i18n.tr("log.all"), i18n.tr("log.info"),
            i18n.tr("log.warn"), i18n.tr("log.error"),
        ])
        self.autoscroll_button.setText(i18n.tr("log.autoscroll"))
        self.rebuild()