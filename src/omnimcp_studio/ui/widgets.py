"""Utility grafiche condivise."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget


class Card(QFrame):
    """Riquadro con titolo e valore grande."""

    def __init__(self, title: str, value: str = "-", hint: str = "") -> None:
        super().__init__()
        self.setObjectName("card")
        self.setFrameShape(QFrame.StyledPanel)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(2)

        self.title = QLabel(title)
        self.title.setObjectName("cardTitle")
        self.value = QLabel(value)
        self.value.setObjectName("cardValue")
        self.hint = QLabel(hint)
        self.hint.setObjectName("cardHint")
        self.hint.setWordWrap(True)

        layout.addWidget(self.title)
        layout.addWidget(self.value)
        if hint:
            layout.addWidget(self.hint)

    def set_value(self, value: str, hint: str | None = None) -> None:
        self.value.setText(value)
        if hint is not None:
            self.hint.setText(hint)


def status_led(state: str) -> QLabel:
    """Etichetta con pallino colorato per lo stato."""
    label = QLabel()
    colors = {
        "running": "#3ddc84",
        "stopped": "#8b949e",
        "error": "#ff5f56",
        "working": "#f5a623",
        "offline": "#8b949e",
    }
    label.setObjectName("led")
    label.setProperty("state", state)
    label.setText({
        "running": "● in esecuzione",
        "stopped": "● fermo",
        "error": "● errore",
        "working": "● operazione in corso",
        "offline": "● non avviato",
    }[state])
    label.setStyleSheet(f"color: {colors.get(state, '#8b949e')}; font-weight: 600;")
    return label


def make_bar_chart(title: str, data: list[tuple[str, int]]) -> QWidget | None:
    """Grafico a barre orizzontale; None se QtCharts non è disponibile."""
    if not data:
        return None
    try:
        from PySide6.QtCharts import (
            QBarCategoryAxis,
            QBarSeries,
            QBarSet,
            QChart,
            QChartView,
            QValueAxis,
        )
        from PySide6.QtGui import QPainter
    except Exception:
        return None

    categories = [name for name, _ in data]
    values = [count for _, count in data]
    bar_set = QBarSet("Tool")
    bar_set.append(values)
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
    view.setMinimumHeight(220)
    return view


def make_pie_chart(title: str, data: list[tuple[str, int, str]]) -> QWidget | None:
    """Grafico a torta (etichetta, valore, colore); None se QtCharts manca."""
    if not data or all(value == 0 for _, value, _ in data):
        return None
    try:
        from PySide6.QtCharts import QChart, QChartView, QPieSeries, QPieSlice
        from PySide6.QtGui import QPainter
    except Exception:
        return None

    series = QPieSeries()
    for label, value, color in data:
        if value <= 0:
            continue
        slice_ = series.append(label, value)
        slice_.setLabelVisible(True)
        slice_.setLabel(f"{label} ({value})")
        slice_.setColor(color)
    series.setLabelsPosition(QPieSlice.LabelPosition.LabelOutside)

    chart = QChart()
    chart.addSeries(series)
    chart.setTitle(title)
    chart.setAnimationOptions(QChart.SeriesAnimations)
    chart.legend().setAlignment(Qt.AlignBottom)
    view = QChartView(chart)
    view.setRenderHint(QPainter.Antialiasing)
    view.setMinimumHeight(220)
    return view