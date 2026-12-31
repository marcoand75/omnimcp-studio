"""Componenti riutilizzabili (Cyber-Editorial Precision).

Tutti i colori provengono dai token di `omnimcp_studio.theme`: nessun valore
e' scritto a mano.  I componenti rileggono i token al cambio tema, quindi
grafici e sparkline restano coerenti con il tema attivo.
"""

from __future__ import annotations

import re
from typing import Iterable

from PySide6.QtCore import QMargins, QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QPainter,
    QPainterPath,
    QPen,
    QSyntaxHighlighter,
    QTextCharFormat,
)
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QStyle,
    QStyledItemDelegate,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import i18n, theme

#: Larghezza massima (px) sotto la quale i workspace master-detail passano a colonna singola.
BREAKPOINT_W = 1024


def sync_splitter_orientation(splitter: QSplitter, width: int) -> None:
    """Passa il splitter a verticale sotto `BREAKPOINT_W`, orizzontale sopra."""
    wanted = Qt.Orientation.Vertical if width < BREAKPOINT_W else Qt.Orientation.Horizontal
    if splitter.orientation() != wanted:
        splitter.setOrientation(wanted)


def mutate_table(table: QTableWidget, action) -> None:  # noqa: ANN001
    """Esegue `action` sulla tabella con l'ordinamento temporaneamente spento."""
    sorting = table.isSortingEnabled()
    if sorting:
        table.setSortingEnabled(False)
    try:
        action()
    finally:
        if sorting:
            table.setSortingEnabled(True)


# --------------------------------------------------------------- tabelle
def configure_table(table: QTableWidget, *, mono_columns: tuple[int, ...] = ()) -> None:
    """Stile cyber-editoriale di una tabella: header 38px, righe 44px, ordinamento.

    Le colonne elencate in `mono_columns` ricevono il font monospace con cifre
    tabulari (identificatori, conteggi, durate).
    """
    table.setAlternatingRowColors(True)
    table.setSortingEnabled(True)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setShowGrid(False)
    table.setWordWrap(False)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(theme.metric("row_h"))
    header = table.horizontalHeader()
    header.setDefaultSectionSize(140)
    header.setMinimumSectionSize(64)
    header.setHighlightSections(False)
    header.setSortIndicatorShown(True)
    header.setStretchLastSection(True)
    for column in mono_columns:
        if 0 <= column < table.columnCount():
            table.setColumnWidth(column, 100)


def apply_mono_column(table: QTableWidget, column: int, size: int = 10) -> None:
    """Applica il font monospace tabulare a una colonna gia' popolata."""
    font = theme.mono_font(size)
    for row in range(table.rowCount()):
        item = table.item(row, column)
        if item is not None:
            item.setFont(font)


class SortItem(QTableWidgetItem):
    """Item con chiave di ordinamento dedicata (le colonne quantitative
    ordinano per valore numerico, non per la stringa visualizzata)."""

    def __init__(self, text: str, sort_key: float | str | None = None) -> None:
        super().__init__(text)
        self._sort_key = sort_key

    def __lt__(self, other) -> bool:  # noqa: ANN001
        if isinstance(other, SortItem) and self._sort_key is not None \
                and other._sort_key is not None:
            try:
                return self._sort_key < other._sort_key
            except TypeError:
                pass
        return super().__lt__(other)


class StatusPillDelegate(QStyledItemDelegate):
    """Disegna la cella come status pill (testo maiuscolo, colori semantici).

    Il ruolo ``UserRole`` dell'item indica il tipo di stato
    (``success``/``warn``/``danger``/``info``/``neutral``): la cella resta
    quindi un normale item, e l'ordinamento delle colonne continua a funzionare.
    """

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

    @staticmethod
    def _colors(kind: str) -> tuple[str, str]:
        tokens = theme.tokens()
        return {
            "success": (tokens["success"], tokens["success_bg"]),
            "warn": (tokens["warn"], tokens["warn_bg"]),
            "danger": (tokens["danger"], tokens["danger_bg"]),
            "info": (tokens["info"], tokens["info_bg"]),
        }.get(kind, (tokens["muted"], tokens["field"]))

    def paint(self, painter, option, index) -> None:  # noqa: ANN001
        kind = index.data(Qt.ItemDataRole.UserRole)
        text = index.data(Qt.ItemDataRole.DisplayRole)
        if not kind or not text:
            super().paint(painter, option, index)
            return
        foreground, background = self._colors(str(kind))
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = option.rect.adjusted(8, 8, -8, -8)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(background))
        painter.drawRoundedRect(rect, rect.height() / 2, rect.height() / 2)
        painter.setPen(QColor(foreground))
        painter.setFont(theme.mono_font(8))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(text).upper())
        painter.restore()

    def sizeHint(self, option, index) -> QSize:  # noqa: ANN001
        size = super().sizeHint(option, index)
        return QSize(size.width() + 16, max(size.height(), 28))


# ------------------------------------------------------------------ stato
PILL_KINDS = {
    "success": "pillSuccess",
    "warn": "pillWarn",
    "danger": "pillDanger",
    "info": "pillInfo",
    "neutral": "pillNeutral",
}


class StatusPill(QLabel):
    """Etichetta di stato pill (mono, maiuscola, colori semantici)."""

    def __init__(self, text: str = "", kind: str = "neutral", parent=None) -> None:
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setObjectName(PILL_KINDS.get(kind, "pillNeutral"))
        self.set_text(text)

    def set_text(self, text: str) -> None:
        self.setText(text.upper() if text else "")

    def set_kind(self, kind: str) -> None:
        self.setObjectName(PILL_KINDS.get(kind, "pillNeutral"))
        self.style().unpolish(self)
        self.style().polish(self)


def status_led(text: str, running: bool = False, busy: bool = False) -> QLabel:
    """LED testuale con punto pieno/vuoto e colore di stato (token semantici)."""
    led = QLabel(("◉ " if running or busy else "○ ") + text)
    led.setObjectName("mono")
    t = theme.tokens()
    if running:
        led.setStyleSheet(f"color: {t['success']};")
    elif busy:
        led.setStyleSheet(f"color: {t['warn']};")
    else:
        led.setStyleSheet(f"color: {t['faint']};")
    return led


# ------------------------------------------------------------- segmenti
class SegmentedGroup(QWidget):
    """Gruppo radio segmentato (`role=radiogroup`): un solo bottone attivo."""

    valueChanged = Signal(str)

    def __init__(self, options: list[tuple[str, str]], parent=None) -> None:
        """`options` e' una lista di (etichetta, valore)."""
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: dict[str, QPushButton] = {}
        for index, (label, value) in enumerate(options):
            button = QPushButton(label)
            button.setObjectName("segment")
            button.setCheckable(True)
            button.setProperty("segmentActive", False)
            button.setAccessibleName(label)
            self._group.addButton(button, index)
            layout.addWidget(button)
            self._buttons[value] = button
        self._group.idClicked.connect(lambda _id: self._sync())

    def _sync(self) -> None:
        value = self.value()
        for key, item in self._buttons.items():
            active = key == value
            item.setProperty("segmentActive", active)
            item.style().unpolish(item)
            item.style().polish(item)
        self.valueChanged.emit(value)

    def set_value(self, value: str) -> None:
        button = self._buttons.get(value)
        if button is None:
            return
        button.setChecked(True)
        self._sync()

    def value(self) -> str:
        checked = self._group.checkedButton()
        if checked is None:
            return ""
        for key, button in self._buttons.items():
            if button is checked:
                return key
        return ""

    def set_labels(self, labels: dict[str, str]) -> None:
        """Ritraduce le etichette (valore -> testo localizzato)."""
        for value, button in self._buttons.items():
            text = labels.get(value)
            if text:
                button.setText(text)
                button.setAccessibleName(text)


# --------------------------------------------------------------- editor
class CodeEditor(QWidget):
    """Editor di codice: toolbar 40px, gutter con numeri di riga, contatori.

    Il testo vive in `editor` (QPlainTextEdit): l'editor e' il componente
    riusabile, la toolbar e il footer sono ornamenti del design system.
    """

    def __init__(self, title: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("editor")

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # --- toolbar 40px: nome file a sinistra, azioni a destra ---
        self.toolbar = QFrame()
        self.toolbar.setObjectName("editorToolbar")
        self.toolbar.setFixedHeight(40)
        bar = QHBoxLayout(self.toolbar)
        bar.setContentsMargins(12, 0, 8, 0)
        bar.setSpacing(6)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("muted")
        bar.addWidget(self.title_label)
        bar.addStretch(1)

        self.copy_button = QPushButton(i18n.tr("editor.copy"))
        self.copy_button.setObjectName("editorAction")
        self.copy_button.clicked.connect(self._on_copy)
        self.validate_button = QPushButton(i18n.tr("editor.validate"))
        self.validate_button.setObjectName("editorAction")
        self.validate_button.clicked.connect(self._on_validate)
        self.format_button = QPushButton(i18n.tr("editor.format"))
        self.format_button.setObjectName("editorAction")
        self.format_button.clicked.connect(self._on_format)
        for button in (self.copy_button, self.validate_button, self.format_button):
            bar.addWidget(button)
        root.addWidget(self.toolbar)

        # --- gutter + area di testo ---
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        self.editor = QPlainTextEdit()
        self.editor.setFrameShape(QFrame.Shape.NoFrame)
        self.editor.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.gutter = _LineNumberGutter(self.editor)
        body_layout.addWidget(self.gutter)
        body_layout.addWidget(self.editor, 1)
        root.addWidget(body, 1)

        # --- footer: badge di validazione + contatori ---
        self.footer = QFrame()
        self.footer.setObjectName("editorFooter")
        self.footer.setMinimumHeight(34)
        foot = QHBoxLayout(self.footer)
        foot.setContentsMargins(12, 6, 12, 6)
        foot.setSpacing(12)
        self.valid_badge = StatusPill("", "neutral")
        self.valid_badge.setVisible(False)
        foot.addWidget(self.valid_badge)
        self.counters = QLabel()
        self.counters.setObjectName("monoMuted")
        foot.addWidget(self.counters, 1)
        root.addWidget(self.footer)

        self.editor.textChanged.connect(self._update_counters)
        self._update_counters()

    # ------------------------------------------------------------- segnali
    copy_requested = Signal()
    validate_requested = Signal()
    format_requested = Signal()

    # ------------------------------------------------------------- metodi
    def set_title(self, title: str) -> None:
        self.title_label.setText(title)

    def set_valid(self, valid: bool | None, detail: str = "") -> None:
        """Badge di validazione: `None` = non verificato, altrimenti esito."""
        if valid is None:
            self.valid_badge.set_text("")
            self.valid_badge.set_kind("neutral")
            self.valid_badge.setVisible(bool(detail))
        elif valid:
            self.valid_badge.set_text(detail or i18n.tr("editor.valid"))
            self.valid_badge.set_kind("success")
            self.valid_badge.setVisible(True)
        else:
            self.valid_badge.set_text(detail or i18n.tr("editor.invalid"))
            self.valid_badge.set_kind("danger")
            self.valid_badge.setVisible(True)

    def _update_counters(self) -> None:
        text = self.editor.toPlainText()
        lines = text.count("\n") + 1 if text else 0
        self.counters.setText(
            f"{i18n.tr('editor.lines').format(count=lines)} · "
            f"{i18n.tr('editor.chars').format(count=len(text))}"
        )

    def _on_copy(self) -> None:
        QApplication.clipboard().setText(self.editor.toPlainText())
        self.copy_requested.emit()

    def retranslate(self, title: str | None = None) -> None:
        """Aggiorna le etichette localizzate dell'editor."""
        if title is not None:
            self.set_title(title)
        self.copy_button.setText(i18n.tr("editor.copy"))
        self.validate_button.setText(i18n.tr("editor.validate"))
        self.format_button.setText(i18n.tr("editor.format"))
        self._update_counters()

    def _on_validate(self) -> None:
        self.validate_requested.emit()

    def _on_format(self) -> None:
        self.format_requested.emit()


class ConfigSyntaxHighlighter(QSyntaxHighlighter):
    """Lightweight theme-aware syntax highlighter for JSON and dotenv files."""

    _RE_JSON_KEY = re.compile(r'"(?:\\.|[^"\\])*"(?=\s*:)')
    _RE_JSON_STR = re.compile(r'"(?:\\.|[^"\\])*"')
    _RE_JSON_NUM = re.compile(r"(?<![\w.])(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)(?![\w.])")
    _RE_JSON_LIT = re.compile(r"\b(?:true|false|null)\b")
    _RE_ENV_REF = re.compile(r"\{env:[A-Za-z_][A-Za-z0-9_]*\}")
    _RE_ENV_COMMENT = re.compile(r"^\s*#.*$")
    _RE_ENV_PAIR = re.compile(r"^(\s*(?:export\s+)?)([A-Za-z_][A-Za-z0-9_]*)(\s*=)(.*)$")

    def __init__(self, document, mode: str = "json") -> None:
        super().__init__(document)
        self._mode = mode  # "json" | "env"
        self._rebuild_formats()

    def _fmt(self, color_key: str, *, bold: bool = False, italic: bool = False) -> QTextCharFormat:
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(theme.token(color_key)))
        if bold:
            fmt.setFontWeight(QFont.Weight.Bold)
        if italic:
            fmt.setFontItalic(True)
        return fmt

    def _rebuild_formats(self) -> None:
        self._fmt_key = self._fmt("info", bold=True)
        self._fmt_str = self._fmt("success")
        self._fmt_num = self._fmt("warn")
        self._fmt_lit = self._fmt("magenta", bold=True)
        self._fmt_comment = self._fmt("faint", italic=True)
        self._fmt_env_ref = self._fmt("accent", bold=True)

    def refresh_theme(self) -> None:
        self._rebuild_formats()
        self.rehighlight()

    def highlightBlock(self, text: str) -> None:  # noqa: N802
        if self._mode == "env":
            if self._RE_ENV_COMMENT.match(text):
                self.setFormat(0, len(text), self._fmt_comment)
                return
            match = self._RE_ENV_PAIR.match(text)
            if match:
                self.setFormat(match.start(2), len(match.group(2)), self._fmt_key)
                if match.group(4):
                    self.setFormat(match.start(4), len(match.group(4)), self._fmt_str)
            for ref in self._RE_ENV_REF.finditer(text):
                self.setFormat(ref.start(), ref.end() - ref.start(), self._fmt_env_ref)
            return

        for match in self._RE_JSON_STR.finditer(text):
            self.setFormat(match.start(), match.end() - match.start(), self._fmt_str)
        for match in self._RE_JSON_KEY.finditer(text):
            self.setFormat(match.start(), match.end() - match.start(), self._fmt_key)
        for match in self._RE_JSON_NUM.finditer(text):
            # Avoid recoloring digits inside quoted strings
            if self.format(match.start()).foreground().color() != self._fmt_str.foreground().color():
                self.setFormat(match.start(), match.end() - match.start(), self._fmt_num)
        for match in self._RE_JSON_LIT.finditer(text):
            if self.format(match.start()).foreground().color() != self._fmt_str.foreground().color():
                self.setFormat(match.start(), match.end() - match.start(), self._fmt_lit)
        for ref in self._RE_ENV_REF.finditer(text):
            self.setFormat(ref.start(), ref.end() - ref.start(), self._fmt_env_ref)


class _LineNumberGutter(QWidget):
    """Colonna dei numeri di riga, sincronizzata con l'editor."""

    def __init__(self, editor: QPlainTextEdit, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("gutter")
        self._editor = editor
        self.setFixedWidth(46)
        editor.blockCountChanged.connect(self._update_width)
        editor.updateRequest.connect(self._update)
        editor.cursorPositionChanged.connect(self._update)
        self._update_width()

    def _update_width(self) -> None:
        digits = len(str(max(self._editor.blockCount(), 1)))
        self.setFixedWidth(18 + 10 * digits)
        self.update()

    def _update(self, *args) -> None:  # noqa: ANN002
        self.update()

    def paintEvent(self, event) -> None:  # noqa: ANN001
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(theme.token("editor_gutter_bg")))
        painter.setFont(theme.mono_font(9))
        painter.setPen(QColor(theme.token("muted")))

        editor = self._editor
        block = editor.firstVisibleBlock()
        block_number = block.blockNumber()
        top = editor.blockBoundingGeometry(block).translated(editor.contentOffset()).top()
        bottom = top + editor.blockBoundingRect(block).height()
        current = editor.textCursor().blockNumber()

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                if block_number == current:
                    painter.setPen(QColor(theme.token("accent")))
                    painter.setFont(theme.mono_font(9, bold=True))
                else:
                    painter.setPen(QColor(theme.token("muted")))
                    painter.setFont(theme.mono_font(9))
                painter.drawText(
                    0, int(top), self.width() - 8, self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight, str(block_number + 1),
                )
            block = block.next()
            top = bottom
            bottom = top + editor.blockBoundingRect(block).height()
            block_number += 1


# ---------------------------------------------------------------- widget
class Sparkline(QWidget):
    """Mini grafico linea/area per serie temporali (QPainter, nessuna dipendenza)."""

    def __init__(self, color: str | None = None, parent=None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(32)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._values: list[float] = []
        self._color = QColor(color) if color else QColor(theme.tokens()["chart1"])
        self.set_values([])

    def set_values(self, values: Iterable[float]) -> None:
        self._values = list(values)
        self.update()

    def set_color(self, color: str | None) -> None:
        self._color = QColor(color) if color else QColor(theme.tokens()["chart1"])
        self.update()

    def paintEvent(self, event) -> None:  # noqa: ANN001
        if len(self._values) < 2:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = self._color
        width = self.width()
        height = self.height()
        low = min(self._values)
        high = max(self._values)
        span = (high - low) or 1.0
        step = width / (len(self._values) - 1)

        points = [
            QPointF(index * step, height - 2 - (value - low) / span * (height - 6))
            for index, value in enumerate(self._values)
        ]

        area = QPainterPath()
        area.moveTo(points[0].x(), height)
        for point in points:
            area.lineTo(point)
        area.lineTo(points[-1].x(), height)
        area.closeSubpath()
        fill = QColor(color)
        fill.setAlpha(64)
        painter.fillPath(area, fill)

        painter.setPen(QPen(color, 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                             Qt.PenJoinStyle.RoundJoin))
        painter.drawPolyline(points)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(points[-1], 2.5, 2.5)
        painter.end()


class RingGauge(QWidget):
    """Anello di avanzamento con percentuale al centro."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(92, 92)
        self._value = 0.0
        self._caption = ""

    def set_value(self, value: float, caption: str = "") -> None:
        self._value = max(0.0, min(1.0, float(value)))
        self._caption = caption
        self.update()

    def paintEvent(self, event) -> None:  # noqa: ANN001
        t = theme.tokens()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(8, 8, -8, -8)
        painter.setPen(QPen(QColor(t["border_subtle"]), 7))
        painter.drawArc(rect, 0, 360 * 16)
        if self._value > 0:
            painter.setPen(QPen(QColor(t["accent"]), 7, Qt.PenStyle.SolidLine,
                                Qt.PenCapStyle.RoundCap))
            painter.drawArc(rect, 90 * 16, int(-360 * 16 * self._value))
        painter.setPen(QColor(t["text"]))
        painter.setFont(theme.sans_font(13, bold=True))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                         f"{int(self._value * 100)}%")
        if self._caption:
            painter.setPen(QColor(t["muted"]))
            painter.setFont(theme.sans_font(8))
            painter.drawText(QRectF(0, self.height() * 0.62, self.width(), 16),
                             Qt.AlignmentFlag.AlignCenter, self._caption)
        painter.end()


class Card(QFrame):
    """Scheda compatta: titolo, valore, nota."""

    def __init__(self, title: str = "", value: str = "-", hint: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("muted")
        self.value_label = QLabel(value)
        self.value_label.setObjectName("h2")
        self.hint_label = QLabel(hint)
        self.hint_label.setObjectName("faint")
        self.hint_label.setWordWrap(True)
        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.hint_label)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_value(self, value: str, hint: str | None = None) -> None:
        self.value_label.setText(value)
        if hint is not None:
            self.hint_label.setText(hint)


class Tile(QFrame):
    """Tile del monitor: etichetta, valore, unita', didascalia e sparkline opzionale."""

    def __init__(self, title: str, unit: str = "", hint: str = "",
                 theme_name: str = "light", sparkline: bool = True, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self._theme_name = theme_name
        self._palette = theme.chart_palette(theme_name)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("muted")
        layout.addWidget(self.title_label)

        row = QHBoxLayout()
        row.setSpacing(5)
        self.value_label = QLabel("-")
        self.value_label.setObjectName("mono")
        self.value_label.setStyleSheet("font-size: 22px; font-weight: 700;")
        row.addWidget(self.value_label)
        self.unit_label = QLabel(unit)
        self.unit_label.setObjectName("faint")
        row.addWidget(self.unit_label)
        row.addStretch(1)
        layout.addLayout(row)

        self.hint_label = QLabel(hint)
        self.hint_label.setObjectName("faint")
        self.hint_label.setWordWrap(True)
        layout.addWidget(self.hint_label)

        self.spark: Sparkline | None = None
        if sparkline:
            self.spark = Sparkline(self._palette["series"][0], parent=self)
            layout.addWidget(self.spark)
            self.setMinimumHeight(112)
        else:
            layout.addStretch(1)
            self.setMinimumHeight(88)

    def set_title(self, title: str) -> None:
        self.title_label.setText(title)

    def set_value(self, value, hint: str | None = None, color: str | None = None) -> None:
        """Imposta valore/didascalia; ``color`` colora anche sparkline ed etichetta."""
        self.value_label.setText(str(value))
        if hint is not None:
            self.hint_label.setText(hint)
        if color:
            self.value_label.setStyleSheet(f"font-size: 22px; font-weight: 700; color: {color};")
            self.title_label.setStyleSheet(f"color: {color};")
            if self.spark is not None:
                self.spark.set_color(color)
        else:
            self.value_label.setStyleSheet("font-size: 22px; font-weight: 700;")
            self.title_label.setStyleSheet("")
            if self.spark is not None:
                self.spark.set_color(self._palette["series"][0])

    def set_history(self, values: Iterable[float]) -> None:
        if self.spark is not None:
            self.spark.set_values(values)

    def refresh_theme(self, theme_name: str | None = None) -> None:
        """Rilegge i token del tema attivo (chiamata al cambio tema)."""
        if theme_name:
            self._theme_name = theme_name
        self._palette = theme.chart_palette(self._theme_name)
        if self.spark is not None:
            self.spark.set_color(self._palette["series"][0])


def _apply_chart_style(chart, palette: dict) -> None:
    """Stile comune ai grafici: assi, griglia, legend (token semantici)."""
    chart.setBackgroundBrush(QBrush(QColor(palette["background"])))
    chart.setMargins(QMargins(4, 4, 4, 4))
    if chart.layout() is not None:
        chart.layout().setContentsMargins(2, 2, 2, 2)
    chart.setTitleBrush(QBrush(QColor(palette["muted"])))
    chart.setTitleFont(theme.sans_font(10, bold=True))
    chart.legend().setLabelColor(QColor(palette["muted"]))
    chart.legend().setFont(theme.sans_font(9))


def make_bar_chart(
    data: dict[str, int],
    theme_name: str | None = None,
    *,
    title: str = "",
    series_label: str = "",
    color_key: str = "accent",
    horizontal: bool = False,
):
    """Grafico a barre (verticali o orizzontali) con token semantici."""
    from PySide6.QtCharts import (
        QBarCategoryAxis,
        QBarSeries,
        QBarSet,
        QChart,
        QHorizontalBarSeries,
        QValueAxis,
    )

    palette = theme.chart_palette(theme_name)
    chart = QChart()
    _apply_chart_style(chart, palette)
    if title:
        chart.setTitle(title)
    chart.legend().setVisible(False)

    names = [
        (name if len(name) <= 14 else name[:13] + "…")
        for name in (list(data.keys()) or ["-"])
    ]
    values = [float(v) for v in data.values()] or [0.0]
    series = QHorizontalBarSeries() if horizontal else QBarSeries()
    bar_set = QBarSet(series_label or i18n.tr("dash.col.calls"))
    bar_set.append(values)
    bar_set.setColor(QColor(palette.get(color_key, palette["accent"])))
    bar_set.setBorderColor(QColor(palette.get(color_key, palette["accent"])))
    series.append(bar_set)
    series.setLabelsVisible(True)
    series.setLabelsPosition(QBarSeries.LabelsPosition.LabelsOutsideEnd)
    chart.addSeries(series)

    axis_cat = QBarCategoryAxis()
    axis_cat.append(names)
    axis_cat.setLabelsColor(QColor(palette["muted"]))
    axis_cat.setLabelsFont(theme.sans_font(8))
    axis_cat.setGridLineVisible(False)
    if horizontal:
        axis_cat.setTruncateLabels(False)
        chart.setMargins(QMargins(4, 4, 14, 4))

    axis_val = QValueAxis()
    max_val = max(values) if values else 1.0
    nice_max = max(1.0, float(int(max_val * 1.15) + 1))
    axis_val.setRange(0, nice_max)
    axis_val.setLabelFormat("%d")
    axis_val.setLabelsColor(QColor(palette["muted"]))
    axis_val.setLabelsFont(theme.sans_font(8))
    axis_val.setGridLineColor(QColor(palette["grid"]))
    axis_val.setTickCount(min(5, int(nice_max) + 1) if nice_max <= 10 else 5)

    if horizontal:
        chart.addAxis(axis_cat, Qt.AlignmentFlag.AlignLeft)
        chart.addAxis(axis_val, Qt.AlignmentFlag.AlignBottom)
    else:
        chart.addAxis(axis_cat, Qt.AlignmentFlag.AlignBottom)
        chart.addAxis(axis_val, Qt.AlignmentFlag.AlignLeft)
    series.attachAxis(axis_cat)
    series.attachAxis(axis_val)
    return chart


def make_hourly_chart(
    hourly: list[dict],
    theme_name: str | None = None,
    *,
    title: str = "",
    calls_label: str = "Calls",
    errors_label: str = "Errors",
):
    """Grafico a barre delle ultime 24h (esecuzioni + errori)."""
    from PySide6.QtCharts import QBarCategoryAxis, QBarSeries, QBarSet, QChart, QValueAxis

    palette = theme.chart_palette(theme_name)
    chart = QChart()
    _apply_chart_style(chart, palette)
    chart.setMargins(QMargins(6, 4, 8, 2))
    if title:
        chart.setTitle(title)
    chart.legend().setVisible(True)
    chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)

    raw_labels = [str(item.get("label", "")) for item in hourly]
    short_labels = [lbl[:-3] if lbl.endswith(":00") and len(lbl) == 5 else lbl for lbl in raw_labels]
    # Keep every 4th hour + last tick so compact cards never elide labels to "02:..."
    display_labels = [
        lbl if (idx % 4 == 0 or idx == len(short_labels) - 1) else ""
        for idx, lbl in enumerate(short_labels)
    ]
    calls = [int(item.get("tool_calls", 0)) for item in hourly]
    errors = [int(item.get("errors", 0)) for item in hourly]

    set_calls = QBarSet(calls_label)
    set_calls.setColor(QColor(palette["accent"]))
    set_calls.setBorderColor(QColor(palette["accent"]))
    set_calls.append(calls or [0])

    set_err = QBarSet(errors_label)
    set_err.setColor(QColor(palette["danger"]))
    set_err.setBorderColor(QColor(palette["danger"]))
    set_err.append(errors or [0])

    series = QBarSeries()
    series.append(set_calls)
    series.append(set_err)
    series.setBarWidth(0.85)
    chart.addSeries(series)

    axis_x = QBarCategoryAxis()
    axis_x.append(display_labels or ["-"])
    axis_x.setLabelsColor(QColor(palette["muted"]))
    axis_x.setLabelsFont(theme.sans_font(7))
    axis_x.setGridLineVisible(False)
    chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
    series.attachAxis(axis_x)

    max_val = max(calls + errors + [1])
    nice_max = max(2.0, float(int(max_val * 1.2) + 1))
    axis_y = QValueAxis()
    axis_y.setRange(0, nice_max)
    axis_y.setLabelFormat("%d")
    axis_y.setLabelsColor(QColor(palette["muted"]))
    axis_y.setLabelsFont(theme.sans_font(8))
    axis_y.setGridLineColor(QColor(palette["grid"]))
    axis_y.setTickCount(min(5, int(nice_max) + 1) if nice_max <= 10 else 5)
    chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
    series.attachAxis(axis_y)
    return chart


def make_pie_chart(data: dict[str, float], theme_name: str | None = None, *, title: str = ""):
    """Grafico a torta: ripartizione per categoria (token `--chart-series-*`)."""
    from PySide6.QtCharts import QChart, QPieSeries

    palette = theme.chart_palette(theme_name)
    chart = QChart()
    _apply_chart_style(chart, palette)
    chart.setMargins(QMargins(4, 4, 4, 2))
    if title:
        chart.setTitle(title)
    chart.legend().setVisible(True)
    # Bottom legend uses full card width so Italian/English status labels never truncate
    chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)
    chart.legend().setFont(theme.sans_font(8))

    series = QPieSeries()
    series.setHoleSize(0.55)
    series.setPieSize(0.76)
    positive = [(name, value) for name, value in data.items() if value]
    if not positive:
        positive = [("-", 1)]
    for name, value in positive:
        series.append(f"{name} ({int(value)})", value)
    for index, slice_ in enumerate(series.slices()):
        slice_.setColor(QColor(palette["series"][index % len(palette["series"])]))
        slice_.setBorderColor(QColor(palette["background"]))
        slice_.setBorderWidth(2)
        slice_.setLabelVisible(False)
    chart.addSeries(series)
    return chart
