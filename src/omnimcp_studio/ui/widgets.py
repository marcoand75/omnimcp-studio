"""Widget grafici condivisi: card, tile, sparkline, gauge e chart QtCharts."""

from __future__ import annotations

from typing import Iterable

from PySide6.QtCore import QMargins, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from .. import i18n, theme


# --------------------------------------------------------------------- card
class Card(QFrame):
    """Scheda informativa compatta (titolo, valore, nota)."""

    def __init__(self, title: str, value: str = "-", hint: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(2)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("cardTitle")
        self.value_label = QLabel(value)
        self.value_label.setObjectName("cardValue")
        self.hint_label = QLabel(hint)
        self.hint_label.setObjectName("cardHint")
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
    """Tile da monitor: etichetta, valore grande con unità, didascalia e sparkline."""

    def __init__(
        self,
        title: str,
        unit: str = "",
        hint: str = "",
        theme_name: str = "light",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self._palette = theme.chart_palette(theme_name)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(2)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("tileLabel")
        self.value_label = QLabel("-")
        self.value_label.setObjectName("tileValue")
        self.unit_label = QLabel(unit)
        self.unit_label.setObjectName("tileUnit")
        self.hint_label = QLabel(hint)
        self.hint_label.setObjectName("tileHint")
        self.spark = Sparkline(self._palette["accent"], parent=self)

        value_row = QHBoxLayout()
        value_row.setSpacing(5)
        value_row.setContentsMargins(0, 0, 0, 0)
        value_row.addWidget(self.value_label)
        value_row.addWidget(self.unit_label)
        value_row.addStretch(1)

        layout.addWidget(self.title_label)
        layout.addLayout(value_row)
        layout.addWidget(self.hint_label)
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
        self.spark.set_values(list(values))


def status_led(text: str, running: bool = False, busy: bool = False) -> QLabel:
    """LED testuale con punto pieno/vuoto e colore di stato (token semantici)."""
    led = QLabel(("◉ " if running or busy else "○ ") + text)
    led.setObjectName("led")
    t = theme.tokens()
    if running:
        led.setStyleSheet(f"color: {t['success']};")
    elif busy:
        led.setStyleSheet(f"color: {t['warn']};")
    else:
        led.setStyleSheet(f"color: {t['danger']};")
    return led


# ---------------------------------------------------------------- sparkline
class Sparkline(QWidget):
    """Mini grafico a linea/area per serie temporali compatte."""

    def __init__(self, color: str | None = None, parent=None) -> None:
        super().__init__(parent)
        self._values: list[float] = []
        self._color = QColor(color) if color else QColor(theme.tokens()["accent"])
        self.setMinimumHeight(32)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_color(self, color: str) -> None:
        self._color = QColor(color)
        self.update()

    def set_values(self, values: list[float]) -> None:
        self._values = values[-48:]
        self.update()

    def append(self, value: float, keep: int = 48) -> None:
        self._values.append(float(value))
        del self._values[:-keep]
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - nome imposto da Qt
        if len(self._values) < 2:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        width = max(self.width(), 1)
        height = max(self.height(), 1)
        low, high = min(self._values), max(self._values)
        span = (high - low) or 1.0
        step = width / (len(self._values) - 1)

        points = [
            (index * step, height - ((value - low) / span) * (height - 4) - 2)
            for index, value in enumerate(self._values)
        ]

        area = QColor(self._color)
        area.setAlpha(46)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(area)
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]
                                      + [QPointF(points[-1][0], height), QPointF(points[0][0], height)]))
        painter.setPen(QPen(self._color, 1.8))
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            painter.drawLine(x0, y0, x1, y1)
        painter.end()


# -------------------------------------------------------------------- gauge
class RingGauge(QWidget):
    """Anello di avanzamento con valore centrale (stile monitoraggio)."""

    def __init__(self, size: int = 112, thickness: int = 9, parent=None) -> None:
        super().__init__(parent)
        self._thickness = thickness
        self._fraction = 0.0
        self._text = ""
        t = theme.tokens()
        self._color = QColor(t["accent"])
        self._track = QColor(t["border_subtle"])
        self._text_color = QColor(t["text"])
        self.setFixedSize(size, size)

    def set_colors(self, color: str, track: str, text: str) -> None:
        self._color = QColor(color)
        self._track = QColor(track)
        self._text_color = QColor(text)
        self.update()

    def set_value(self, fraction: float, text: str) -> None:
        self._fraction = max(0.0, min(1.0, fraction))
        self._text = text
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - nome imposto da Qt
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        side = min(self.width(), self.height())
        margin = self._thickness / 2 + 2
        rect = QRectF(margin, margin, side - margin * 2, side - margin * 2)
        start = 90 * 16
        span_full = 360 * 16

        painter.setPen(QPen(self._track, self._thickness, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawArc(rect, start, -span_full)
        painter.setPen(QPen(self._color, self._thickness, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawArc(rect, start, -int(span_full * self._fraction))

        font = painter.font()
        font.setPointSize(15)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(self._text_color)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, self._text)
        painter.end()


# ------------------------------------------------------------------- charts
def _chart_margins() -> QMargins:
    return QMargins(8, 8, 8, 8)


def _apply_chart_style(chart, palette: dict) -> None:
    chart.setAnimationOptions(chart.AnimationOption.NoAnimation)
    chart.setBackgroundBrush(QColor(palette["background"]))
    chart.setBackgroundPen(QColor(palette["grid"]))
    chart.layout().setContentsMargins(0, 0, 0, 0)
    chart.setMargins(_chart_margins())
    chart.setTitleBrush(QColor(palette["muted"]))
    chart.setTitleFont(QFont(theme.FONT_STACK, 10))
    chart.legend().setLabelColor(QColor(palette["muted"]))
    chart.legend().setFont(QFont(theme.FONT_STACK, 9))


def make_bar_chart(data: dict[str, int], theme_name: str) -> object:
    """Grafico a barre: tool indicizzati per server."""
    from PySide6.QtCharts import QBarCategoryAxis, QBarSeries, QBarSet, QChart, QValueAxis

    palette = theme.chart_palette(theme_name)
    chart = QChart()
    _apply_chart_style(chart, palette)
    chart.setTitle(i18n.tr("dash.chart.tools"))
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
    axis_x.setLabelsFont(QFont(theme.FONT_STACK, 9))
    axis_x.setGridLineColor(QColor(palette["grid"]))
    chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
    series.attachAxis(axis_x)

    axis_y = QValueAxis()
    axis_y.setLabelsColor(QColor(palette["muted"]))
    axis_y.setLabelsFont(QFont(theme.FONT_STACK, 9))
    axis_y.setGridLineColor(QColor(palette["grid"]))
    axis_y.setLabelFormat("%d")
    chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
    series.attachAxis(axis_y)
    return chart


def make_pie_chart(data: dict[str, int], theme_name: str) -> object:
    """Torta: attivi / ignorati / altri conteggi."""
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
