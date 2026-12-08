"""Utility grafiche condivise (card, stato, grafici)."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget


class Card(QFrame):
    """Riquadro compatto: titolo, valore, nota opzionale."""

    def __init__(self, title: str, value: str = "-", hint: str = "") -> None:
        super().__init__()
        self.setObjectName("card")
        self.setFrameShape(QFrame.StyledPanel)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(1)

        self.title = QLabel(title)
        self.title.setObjectName("cardTitle")
        self.value = QLabel(value)
        self.value.setObjectName("cardValue")
        self.hint = QLabel(hint)
        self.hint.setObjectName("cardHint")

        layout.addWidget(self.title)
        layout.addWidget(self.value)
        if hint:
            layout.addWidget(self.hint)

    def set_value(self, value: str, hint: str | None = None) -> None:
        self.value.setText(value)
        if hint is not None:
            self.hint.setText(hint)


STATE_COLORS = {
    "running": ("#15803d", "#3fb950"),
    "stopped": ("#64748b", "#8b949e"),
    "working": ("#b45309", "#d29922"),
    "error": ("#b91c1c", "#f85149"),
}


def status_led(state: str) -> QLabel:
    """Etichetta con pallino colorato; il colore è indipendente dal tema."""
    from .. import i18n

    colors = {
        "running": "#2E9E5B",
        "stopped": "#9A938A",
        "working": "#E8930C",
        "error": "#C2453D",
    }
    labels = {
        "running": "dash.state.running",
        "stopped": "dash.state.stopped",
        "working": "dash.state.working",
        "error": "run.interrupted",
    }
    color = colors.get(state, colors["stopped"])
    label = QLabel(f'<span style="color:{color};">●</span> {i18n.tr(labels[state])}')
    label.setObjectName("led")
    label.setTextFormat(Qt.TextFormat.RichText)
    return label


def _chart_available() -> bool:
    try:
        import PySide6.QtCharts  # noqa: F401

        return True
    except Exception:
        return False


def make_bar_chart(title: str, data: list[tuple[str, int]], theme: str = "light") -> QWidget | None:
    """Grafico a barre dei tool per server (top N)."""
    if not data or not _chart_available():
        return None
    from PySide6.QtCharts import (
        QBarCategoryAxis,
        QBarSeries,
        QBarSet,
        QChart,
        QChartView,
        QValueAxis,
    )
    from PySide6.QtGui import QPainter

    categories = [name for name, _ in data]
    values = [count for _, count in data]
    bar_set = QBarSet("tools")
    bar_set.append(values)
    try:
        bar_set.setColor(Qt.GlobalColor.transparent)
    except Exception:
        pass
    series = QBarSeries()
    series.append(bar_set)

    chart = QChart()
    chart.addSeries(series)
    chart.setTitle(title)
    chart.setAnimationOptions(QChart.SeriesAnimations)
    chart.legend().setVisible(False)

    axis_y = QBarCategoryAxis()
    axis_y.append(categories)
    axis_x = QValueAxis()
    axis_x.setRange(0, max(values) if max(values) > 0 else 1)
    axis_x.setLabelFormat("%d")
    chart.addAxis(axis_x, Qt.AlignBottom)
    chart.addAxis(axis_y, Qt.AlignLeft)
    series.attachAxis(axis_x)
    series.attachAxis(axis_y)

    view = QChartView(chart)
    view.setRenderHint(QPainter.Antialiasing)
    view.setMinimumHeight(200)
    return view


def make_pie_chart(title: str, data: list[tuple[str, int]], theme: str = "light") -> QWidget | None:
    """Torta attivi/ignorati."""
    if not data or not any(value > 0 for _, value in data) or not _chart_available():
        return None
    from PySide6.QtCharts import QChart, QChartView, QPieSeries, QPieSlice
    from PySide6.QtGui import QPainter

    series = QPieSeries()
    for label, value in data:
        if value <= 0:
            continue
        slice_ = series.append(label, value)
        slice_.setLabelVisible(True)
        slice_.setLabel(f"{label} ({value})")
    series.setLabelsPosition(QPieSlice.LabelPosition.LabelOutside)

    chart = QChart()
    chart.addSeries(series)
    chart.setTitle(title)
    chart.setAnimationOptions(QChart.SeriesAnimations)
    chart.legend().setAlignment(Qt.AlignBottom)
    view = QChartView(chart)
    view.setRenderHint(QPainter.Antialiasing)
    view.setMinimumHeight(190)
    return view