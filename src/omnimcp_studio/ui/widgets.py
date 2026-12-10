"""Componenti riutilizzabili (Cyber-Editorial Precision).

Tutti i colori provengono dai token di `omnimcp_studio.theme`: nessun valore
e' scritto a mano.  I componenti rileggono i token al cambio tema, quindi
grafici e sparkline restano coerenti con il tema attivo.
"""

from __future__ import annotations

from typing import Iterable

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QStyle,
    QStyledItemDelegate,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import i18n, theme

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
    """Tile del monitor: etichetta, valore, unita', didascalia e sparkline."""

    def __init__(self, title: str, unit: str = "", hint: str = "",
                 theme_name: str = "light", parent=None) -> None:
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

        self.spark = Sparkline(self._palette["series"][0], parent=self)
        layout.addWidget(self.spark)
        self.setMinimumHeight(112)

    def set_value(self, value, hint: str | None = None, color: str | None = None) -> None:
        """Imposta valore/didascalia; ``color`` colora anche sparkline ed etichetta."""
        self.value_label.setText(str(value))
        if hint is not None:
            self.hint_label.setText(hint)
        if color:
            self.value_label.setStyleSheet(f"color: {color};")
            self.title_label.setStyleSheet(f"color: {color};")
            self.spark.set_color(color)

    def set_history(self, values: Iterable[float]) -> None:
        self.spark.set_values(values)

    def refresh_theme(self, theme_name: str | None = None) -> None:
        """Rilegge i token del tema attivo (chiamata al cambio tema)."""
        if theme_name:
            self._theme_name = theme_name
        self._palette = theme.chart_palette(self._theme_name)
        self.spark.set_color(self._palette["series"][0])


def _apply_chart_style(chart, palette: dict) -> None:
    """Stile comune ai grafici: assi, griglia, legend (token semantici)."""
    chart.setBackgroundBrush(QBrush(QColor(palette["background"])))
    chart.setTitleFont(QFont(theme.FONT_SANS[0], 10))
    chart.legend().setFont(QFont(theme.FONT_SANS[0], 9))


def make_bar_chart(data: dict[str, int], theme_name: str | None = None):
    """Grafico a barre: conteggi per categoria (token `--chart-series-*`)."""
    from PySide6.QtCharts import QBarCategoryAxis, QBarSeries, QBarSet, QChart, QValueAxis

    palette = theme.chart_palette(theme_name)
    chart = QChart()
    _apply_chart_style(chart, palette)
    chart.legend().setVisible(False)

    names = list(data.keys())
    values = list(data.values())
    series = QBarSeries()
    bar_set = QBarSet(i18n.tr("dash.col.tools"))
    bar_set.append(values or [0])
    bar_set.setColor(QColor(palette["accent"]))
    series.append(bar_set)
    chart.addSeries(series)

    axis_x = QBarCategoryAxis()
    axis_x.append(names or ["-"])
    axis_x.setLabelsColor(QColor(palette["muted"]))
    axis_x.setLabelsFont(QFont(theme.FONT_SANS[0], 9))
    axis_x.setGridLineColor(QColor(palette["grid"]))
    chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
    series.attachAxis(axis_x)

    axis_y = QValueAxis()
    axis_y.setLabelsColor(QColor(palette["muted"]))
    axis_y.setLabelsFont(QFont(theme.FONT_SANS[0], 9))
    axis_y.setGridLineColor(QColor(palette["grid"]))
    chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
    series.attachAxis(axis_y)
    return chart


def make_pie_chart(data: dict[str, float], theme_name: str | None = None):
    """Grafico a torta: ripartizione per categoria (token `--chart-series-*`)."""
    from PySide6.QtCharts import QChart, QPieSeries

    palette = theme.chart_palette(theme_name)
    chart = QChart()
    _apply_chart_style(chart, palette)
    chart.setTitle(i18n.tr("dash.chart.share"))
    chart.legend().setVisible(True)
    chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)

    series = QPieSeries()
    positive = [(name, value) for name, value in data.items() if value]
    if not positive:
        positive = [("-", 1)]
    for name, value in positive:
        series.append(name, value)
    for index, slice_ in enumerate(series.slices()):
        slice_.setColor(QColor(palette["series"][index % len(palette["series"])]))
        slice_.setBorderColor(QColor(palette["background"]))
        slice_.setLabelColor(QColor(palette["muted"]))
    chart.addSeries(series)
    return chart
