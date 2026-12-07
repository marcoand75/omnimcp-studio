"""Splash screen di avvio."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QApplication, QSplashScreen


class Splash(QSplashScreen):
    finished = Signal()

    STEPS = (
        "Caricamento configurazione",
        "Verifica ambiente OmniMCP",
        "Lettura configurazione MCP",
        "Preparazione interfaccia",
    )

    def __init__(self, version: str) -> None:
        super().__init__()
        self._version = version
        self._step = 0
        self.setFixedSize(620, 340)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint)

    # ------------------------------------------------------------- disegno
    def paintEvent(self, event) -> None:  # noqa: ANN001
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("#0d1117"))
        painter.setPen(QPen(QColor("#21262d"), 1))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))

        painter.setPen(QColor("#f0f6fc"))
        title_font = painter.font()
        title_font.setPointSize(26)
        title_font.setBold(True)
        painter.setFont(title_font)
        painter.drawText(60, 108, "OmniMCP-Studio")

        subtitle_font = painter.font()
        subtitle_font.setPointSize(11)
        subtitle_font.setBold(False)
        painter.setFont(subtitle_font)
        painter.setPen(QColor("#8b949e"))
        painter.drawText(60, 140, "Gestione completa del router MCP semantico")

        label_font = painter.font()
        label_font.setPointSize(10)
        painter.setFont(label_font)
        painter.drawText(60, 200, self.STEPS[min(self._step, len(self.STEPS) - 1)])

        track_x, track_y, track_w, track_h = 60, 220, self.width() - 120, 8
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#21262d"))
        painter.drawRoundedRect(track_x, track_y, track_w, track_h, 4, 4)
        fraction = min(1.0, self._step / max(1, len(self.STEPS) - 1))
        painter.setBrush(QColor("#2f81f7"))
        painter.drawRoundedRect(track_x, track_y, int(track_w * fraction), track_h, 4, 4)

        painter.setPen(QColor("#6e7681"))
        small = painter.font()
        small.setPointSize(8)
        painter.setFont(small)
        painter.drawText(60, self.height() - 28, f"versione {self._version}  •  MIT  •  derivato da OmniMCP")
        painter.end()

    # ------------------------------------------------------------ sequenza
    def run_sequence(self, steps: list, delay_ms: int = 260) -> None:
        """Esegue gli step di inizializzazione uno alla volta, poi emette finished."""
        self._pending = list(steps)
        self._advance()

    def _advance(self) -> None:
        if not self._pending:
            self.finished.emit()
            return
        step, self._pending = self._pending[0], self._pending[1:]
        try:
            step()
        except Exception:
            pass
        self._step += 1
        self.show()
        self.repaint()
        QApplication.processEvents()
        QTimer.singleShot(160, self._advance)