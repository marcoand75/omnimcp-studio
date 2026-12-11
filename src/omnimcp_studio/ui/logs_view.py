"""Vista Log: console live con filtri.

Filtro livello tramite segmented radio group, auto-scroll come toggle e una
sola CTA primaria ("Salva log").  Lo stato vuoto informa quando la console
non contiene ancora righe.
"""

from __future__ import annotations

from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .. import i18n
from .. import theme
from ..bus import LogBus
from ..config import AppPaths
from .widgets import SegmentedGroup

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
        bar.setSpacing(8)
        self.filter = QLineEdit()
        self.filter.setPlaceholderText(i18n.tr("log.filter"))
        self.filter.setClearButtonEnabled(True)
        self.filter.textChanged.connect(self.rebuild)
        bar.addWidget(self.filter, 1)

        # livello: segmented radio group (una sola scelta attiva)
        self.level = SegmentedGroup([
            (i18n.tr("log.all"), "all"),
            (i18n.tr("log.info"), "info"),
            (i18n.tr("log.warn"), "warn"),
            (i18n.tr("log.error"), "error"),
        ])
        self.level.set_value("all")
        self.level.valueChanged.connect(self.rebuild)
        bar.addWidget(self.level)

        self.autoscroll_button = QPushButton(i18n.tr("log.autoscroll"))
        self.autoscroll_button.setObjectName("flat")
        self.autoscroll_button.setCheckable(True)
        self.autoscroll_button.setChecked(True)
        self.autoscroll_button.clicked.connect(self._toggle_autoscroll)
        bar.addWidget(self.autoscroll_button)

        self.clear_button = QPushButton(i18n.tr("log.clear"))
        self.clear_button.setObjectName("flat")
        self.clear_button.clicked.connect(self.clear)
        bar.addWidget(self.clear_button)

        self.save_button = QPushButton(i18n.tr("log.save"))
        self.save_button.setObjectName("primary")
        self.save_button.clicked.connect(self.save_log)
        bar.addWidget(self.save_button)
        root.addLayout(bar)

        self.view = QPlainTextEdit()
        self.view.setReadOnly(True)
        self.view.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.view.setMaximumBlockCount(20000)
        self.view.setFrameShape(QPlainTextEdit.NoFrame)
        font = theme.mono_font(self.paths.log_font)
        self.view.setFont(font)
        root.addWidget(self.view, 1)

        self.empty_hint = QLabel(i18n.tr("log.empty"))
        self.empty_hint.setObjectName("faint")
        self.empty_hint.setWordWrap(True)
        root.addWidget(self.empty_hint)

        bus.line.connect(self.append)

    # ------------------------------------------------------------- filtri
    def _toggle_autoscroll(self) -> None:
        self._autoscroll = self.autoscroll_button.isChecked()

    def _level(self) -> str:
        return self.level.value() or "all"

    def append(self, text: str) -> None:
        text = text.rstrip("\r\n")
        self.all_lines.append(text)
        if not self._matches(text):
            self._sync_empty_state()
            return
        cursor = self.view.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(text + "\n", self._format_for(text))
        if self._autoscroll:
            self.view.setTextCursor(cursor)
            self.view.ensureCursorVisible()
        self._sync_empty_state()

    def _format_for(self, text: str) -> QTextCharFormat:
        fmt = QTextCharFormat()
        t = theme.tokens()
        if any(token in text for token in ERROR_TOKENS):
            fmt.setForeground(QColor(t["danger"]))
        elif any(token in text for token in WARN_TOKENS):
            fmt.setForeground(QColor(t["warn"]))
        return fmt

    def _matches(self, text: str) -> bool:
        needle = self.filter.text().strip().lower()
        if needle and needle not in text.lower():
            return False
        level = self._level()
        if level == "error":
            return any(token in text for token in ERROR_TOKENS)
        if level == "warn":
            return any(token in text for token in WARN_TOKENS) or any(token in text for token in ERROR_TOKENS)
        if level == "info":
            return not any(token in text for token in ERROR_TOKENS + WARN_TOKENS)
        return True

    def _sync_empty_state(self) -> None:
        """Lo stato vuoto compare solo quando il filtro non lascia righe."""
        self.empty_hint.setVisible(self.view.toPlainText().strip() == "")

    def rebuild(self) -> None:
        self.view.clear()
        cursor = self.view.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        for line in self.all_lines:
            if self._matches(line):
                cursor.insertText(line + "\n", self._format_for(line))
        if self._autoscroll:
            self.view.setTextCursor(cursor)
            self.view.ensureCursorVisible()
        self._sync_empty_state()

    def save_log(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, i18n.tr("log.save"), "omnimcp-studio.log", "Log (*.log *.txt)")
        if not path:
            return
        with open(path, "w", encoding="utf-8", errors="replace") as handle:
            handle.write("\n".join(self.all_lines))

    def clear(self) -> None:
        self.all_lines.clear()
        self.view.clear()
        self._sync_empty_state()

    def retranslate(self) -> None:
        self.filter.setPlaceholderText(i18n.tr("log.filter"))
        self.level.set_labels({
            "all": i18n.tr("log.all"),
            "info": i18n.tr("log.info"),
            "warn": i18n.tr("log.warn"),
            "error": i18n.tr("log.error"),
        })
        self.autoscroll_button.setText(i18n.tr("log.autoscroll"))
        self.clear_button.setText(i18n.tr("log.clear"))
        self.save_button.setText(i18n.tr("log.save"))
        self.empty_hint.setText(i18n.tr("log.empty"))
        self.rebuild()
