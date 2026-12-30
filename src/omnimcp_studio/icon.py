"""Icona dell'applicazione (generata, nessun asset esterno richiesto)."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QBrush,
    QGuiApplication,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)

RESOURCES = Path(__file__).parent / "resources"


def draw_pixmap(size: int = 256) -> QPixmap:
    """Disegna il logo: nodi collegati a un hub (router semantico)."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setRenderHint(QPainter.TextAntialiasing, True)

    gradient = QLinearGradient(0, 0, size, size)
    gradient.setColorAt(0.0, QBrush(Qt.GlobalColor.transparent).color().fromRgb(0xF0, 0xB4, 0x29))
    gradient.setColorAt(1.0, QBrush(Qt.GlobalColor.transparent).color().fromRgb(0xE8, 0x77, 0x0C))

    path = QPainterPath()
    path.addRoundedRect(QRectF(8, 8, size - 16, size - 16), size * 0.24, size * 0.24)
    painter.fillPath(path, QBrush(gradient))

    center = QPointF(size / 2, size / 2)
    hub_radius = size * 0.085
    node_radius = size * 0.055
    orbit = size * 0.27

    nodes = [
        QPointF(center.x() + orbit, center.y()),
        QPointF(center.x() + orbit * 0.5, center.y() - orbit * 0.87),
        QPointF(center.x() - orbit * 0.5, center.y() - orbit * 0.87),
        QPointF(center.x() - orbit, center.y()),
        QPointF(center.x() - orbit * 0.5, center.y() + orbit * 0.87),
        QPointF(center.x() + orbit * 0.5, center.y() + orbit * 0.87),
    ]

    pen = QPen(Qt.GlobalColor.white)
    pen.setWidthF(max(2.0, size * 0.022))
    pen.setCapStyle(Qt.RoundCap)
    painter.setPen(pen)
    for node in nodes:
        painter.drawLine(center, node)

    painter.setPen(Qt.NoPen)
    painter.setBrush(QBrush(Qt.GlobalColor.white))
    for node in nodes:
        painter.drawEllipse(QRectF(node.x() - node_radius, node.y() - node_radius,
                                   node_radius * 2, node_radius * 2))

    painter.drawEllipse(QRectF(center.x() - hub_radius, center.y() - hub_radius,
                               hub_radius * 2, hub_radius * 2))
    painter.end()
    return pixmap


def app_icon() -> QIcon:
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(draw_pixmap(size))
    return icon


def status_icon(status: str = "stopped") -> QIcon:
    """App icon with a small corner status dot for the system tray."""
    from PySide6.QtGui import QColor

    dot_hex = {
        "running": "#10b981",
        "external": "#06b6d4",
        "working": "#f59e0b",
        "error": "#ef4444",
    }.get(status, "#64748b")

    icon = QIcon()
    for size in (16, 24, 32, 48, 64):
        pix = draw_pixmap(size)
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.Antialiasing, True)
        r = max(3.5, size * 0.2)
        cx = size - r - 1
        cy = size - r - 1
        painter.setPen(QPen(QColor("#ffffff"), max(1.0, size * 0.05)))
        painter.setBrush(QBrush(QColor(dot_hex)))
        painter.drawEllipse(QPointF(cx, cy), r, r)
        painter.end()
        icon.addPixmap(pix)
    return icon


def save_resources() -> dict[str, str]:
    """Salva PNG e ICO per il packaging (richiede una QGuiApplication attiva)."""
    if QGuiApplication.instance() is None:
        return {}
    RESOURCES.mkdir(parents=True, exist_ok=True)
    written: dict[str, str] = {}
    png_path = RESOURCES / "icon.png"
    draw_pixmap(256).save(str(png_path), "PNG")
    written["png"] = str(png_path)
    ico_path = RESOURCES / "icon.ico"
    if draw_pixmap(256).save(str(ico_path), "ICO"):
        written["ico"] = str(ico_path)
    return written