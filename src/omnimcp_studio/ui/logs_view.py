"""Live log console with bounded buffer, level + category filters, and counters."""

from __future__ import annotations

from collections import deque

from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .. import i18n, theme
from ..bus import LogBus
from ..config import AppPaths
from .widgets import SegmentedGroup

MAX_LOG_LINES = 10000
ERROR_TOKENS = ("[ERROR]", " ERROR ", "| ERROR", "Traceback", "Exception", "ERRORE", "failed", "Failed")
WARN_TOKENS = ("[WARNING]", "[WARN]", "WARNING", "| WARNING", "warning", "!!")


def _is_error(text: str) -> bool:
    return any(t in text for t in ERROR_TOKENS)


def _is_warn(text: str) -> bool:
    if _is_error(text):
        return False
    if any(t in text for t in WARN_TOKENS):
        return True
    # Only flag "Skipping" as warning when it is not a normal --skip-index INFO line.
    return "Skipping" in text and "Skipping startup indexing" not in text


def _classify_category(text: str) -> str:
    low = text.lower()
    if "tool call [" in low or "background tool task" in low or "queued tool" in low:
        return "tool"
    if "indexing" in low or "discovering tools" in low or "embedding" in low or "] done (" in low:
        return "index"
    if "[local" in low:
        return "local"
    if "uvicorn" in low or "/mcp" in low or "/health" in low or "/stats" in low or "mcp server" in low:
        return "server"
    return "system"


class LogsView(QWidget):
    def __init__(self, bus: LogBus, paths: AppPaths, parent=None) -> None:
        super().__init__(parent)
        self.bus = bus
        self.paths = paths
        self.all_lines: deque[str] = deque(maxlen=MAX_LOG_LINES)
        self._autoscroll = True
        self._error_count = 0
        self._warn_count = 0
        self._font_size = max(8, min(16, int(getattr(paths, "log_font", 10) or 10)))

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # Row 1: search + category + level
        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.filter = QLineEdit()
        self.filter.setPlaceholderText(i18n.tr("log.filter"))
        self.filter.setClearButtonEnabled(True)
        self.filter.textChanged.connect(self.rebuild)
        bar.addWidget(self.filter, 1)

        self.category = QComboBox()
        self.category.setMinimumWidth(140)
        self._fill_categories()
        self.category.currentIndexChanged.connect(self.rebuild)
        bar.addWidget(self.category)

        self.level = SegmentedGroup([
            (i18n.tr("log.all"), "all"),
            (i18n.tr("log.info"), "info"),
            (i18n.tr("log.warn"), "warn"),
            (i18n.tr("log.error"), "error"),
        ])
        self.level.set_value("all")
        self.level.valueChanged.connect(self.rebuild)
        bar.addWidget(self.level)
        root.addLayout(bar)

        # Row 2: counters + compact actions
        actions = QHBoxLayout()
        actions.setSpacing(6)
        self.counter_label = QLabel()
        self.counter_label.setObjectName("monoMuted")
        actions.addWidget(self.counter_label)
        actions.addStretch(1)

        self.font_minus = QPushButton("A-")
        self.font_minus.setObjectName("flat")
        self.font_minus.setFixedWidth(40)
        self.font_minus.setStyleSheet("padding: 0 4px;")
        self.font_minus.clicked.connect(lambda: self._change_font(-1))
        self.font_plus = QPushButton("A+")
        self.font_plus.setObjectName("flat")
        self.font_plus.setFixedWidth(40)
        self.font_plus.setStyleSheet("padding: 0 4px;")
        self.font_plus.clicked.connect(lambda: self._change_font(1))
        actions.addWidget(self.font_minus)
        actions.addWidget(self.font_plus)

        self.copy_button = QPushButton(i18n.tr("editor.copy"))
        self.copy_button.setObjectName("flat")
        self.copy_button.clicked.connect(self.copy_visible)
        actions.addWidget(self.copy_button)

        self.autoscroll_button = QPushButton(i18n.tr("log.autoscroll"))
        self.autoscroll_button.setObjectName("flat")
        self.autoscroll_button.setCheckable(True)
        self.autoscroll_button.setChecked(True)
        self.autoscroll_button.clicked.connect(self._toggle_autoscroll)
        actions.addWidget(self.autoscroll_button)

        self.clear_button = QPushButton(i18n.tr("log.clear"))
        self.clear_button.setObjectName("flat")
        self.clear_button.clicked.connect(self.clear)
        actions.addWidget(self.clear_button)

        self.save_button = QPushButton(i18n.tr("log.save"))
        self.save_button.setObjectName("primary")
        self.save_button.clicked.connect(self.save_log)
        actions.addWidget(self.save_button)
        root.addLayout(actions)

        self.view = QPlainTextEdit()
        self.view.setReadOnly(True)
        self.view.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.view.setMaximumBlockCount(MAX_LOG_LINES)
        self.view.setFrameShape(QPlainTextEdit.NoFrame)
        self.view.setFont(theme.mono_font(self._font_size))
        root.addWidget(self.view, 1)

        self.empty_hint = QLabel(i18n.tr("log.empty"))
        self.empty_hint.setObjectName("faint")
        self.empty_hint.setWordWrap(True)
        root.addWidget(self.empty_hint)

        self._update_counters()
        bus.line.connect(self.append)

    def _fill_categories(self) -> None:
        current = self.category.currentData() or "all"
        self.category.blockSignals(True)
        self.category.clear()
        for code in ("all", "server", "tool", "index", "local", "system"):
            self.category.addItem(i18n.tr(f"log.cat.{code}"), code)
        idx = self.category.findData(current)
        self.category.setCurrentIndex(max(idx, 0))
        self.category.blockSignals(False)

    def _change_font(self, delta: int) -> None:
        self._font_size = max(8, min(16, self._font_size + delta))
        self.view.setFont(theme.mono_font(self._font_size))
        self.paths.log_font = self._font_size

    def _toggle_autoscroll(self) -> None:
        self._autoscroll = self.autoscroll_button.isChecked()

    def _level(self) -> str:
        return self.level.value() or "all"

    def _update_counters(self) -> None:
        self.counter_label.setText(
            i18n.tr("log.counters").format(
                total=len(self.all_lines),
                warns=self._warn_count,
                errors=self._error_count,
            )
        )

    def append(self, text: str) -> None:
        text = text.rstrip("\r\n")
        if not text:
            return
        if len(self.all_lines) == MAX_LOG_LINES:
            dropped = self.all_lines[0]
            if _is_error(dropped):
                self._error_count = max(0, self._error_count - 1)
            elif _is_warn(dropped):
                self._warn_count = max(0, self._warn_count - 1)
        self.all_lines.append(text)
        if _is_error(text):
            self._error_count += 1
        elif _is_warn(text):
            self._warn_count += 1
        self._update_counters()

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
        if _is_error(text):
            fmt.setForeground(QColor(t["danger"]))
        elif _is_warn(text):
            fmt.setForeground(QColor(t["warn"]))
        elif "Tool call [" in text and "] ok" in text:
            fmt.setForeground(QColor(t["success"]))
        elif "Uvicorn running on" in text or "MCP Server starting with" in text:
            fmt.setForeground(QColor(t["info"]))
        return fmt

    def _matches(self, text: str) -> bool:
        needle = self.filter.text().strip().lower()
        if needle and needle not in text.lower():
            return False
        cat = self.category.currentData() or "all"
        if cat != "all" and _classify_category(text) != cat:
            return False
        level = self._level()
        if level == "error":
            return _is_error(text)
        if level == "warn":
            return _is_warn(text) or _is_error(text)
        if level == "info":
            return not _is_error(text) and not _is_warn(text)
        return True

    def _sync_empty_state(self) -> None:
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

    def copy_visible(self) -> None:
        QApplication.clipboard().setText(self.view.toPlainText())

    def save_log(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, i18n.tr("log.save"), "omnimcp-studio.log", "Log (*.log *.txt)")
        if not path:
            return
        with open(path, "w", encoding="utf-8", errors="replace") as handle:
            handle.write("\n".join(self.all_lines))

    def clear(self) -> None:
        self.all_lines.clear()
        self._error_count = 0
        self._warn_count = 0
        self.view.clear()
        self._update_counters()
        self._sync_empty_state()

    def retranslate(self) -> None:
        self.filter.setPlaceholderText(i18n.tr("log.filter"))
        self._fill_categories()
        self.level.set_labels({
            "all": i18n.tr("log.all"),
            "info": i18n.tr("log.info"),
            "warn": i18n.tr("log.warn"),
            "error": i18n.tr("log.error"),
        })
        self.copy_button.setText(i18n.tr("editor.copy"))
        self.autoscroll_button.setText(i18n.tr("log.autoscroll"))
        self.clear_button.setText(i18n.tr("log.clear"))
        self.save_button.setText(i18n.tr("log.save"))
        self.empty_hint.setText(i18n.tr("log.empty"))
        self._update_counters()
        self.rebuild()
