"""Splash screen di avvio (colori dai token del tema, testo bilingue)."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QApplication, QSplashScreen

from .. import i18n, theme

STEP_KEYS = (
    "splash.step.config",
    "splash.step.engine",
    "splash.step.mcp",
    "splash.step.ui",
)


class Splash(QSplashScreen):
    finished = Signal()

    def __init__(self, version: str) -> None:
        super().__init__()
        self._version = version
        self._step = 0
        self.setFixedSize(620, 340)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint)

    # ------------------------------------------------------------- disegno
    def paintEvent(self, event) -> None:  # noqa: ANN001
        t = theme.tokens()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(t["bg"]))
        painter.setPen(QPen(QColor(t["border_subtle"]), 1))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))

        painter.setPen(QColor(t["text"]))
        title_font = painter.font()
        title_font.setPointSize(26)
        title_font.setBold(True)
        painter.setFont(title_font)
        painter.drawText(60, 108, "OmniMCP-Studio")

        subtitle_font = painter.font()
        subtitle_font.setPointSize(11)
        subtitle_font.setBold(False)
        painter.setFont(subtitle_font)
        painter.setPen(QColor(t["muted"]))
        painter.drawText(60, 140, i18n.tr("app.tagline"))

        label_font = painter.font()
        label_font.setPointSize(10)
        painter.setFont(label_font)
        painter.setPen(QColor(t["muted"]))
        step_text = i18n.tr(STEP_KEYS[min(self._step, len(STEP_KEYS) - 1)])
        painter.drawText(60, 200, step_text)

        track_x, track_y, track_w, track_h = 60, 220, self.width() - 120, 8
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(t["field"]))
        painter.drawRoundedRect(track_x, track_y, track_w, track_h, 4, 4)
        fraction = min(1.0, self._step / max(1, len(STEP_KEYS) - 1))
        painter.setBrush(QColor(t["accent"]))
        painter.drawRoundedRect(track_x, track_y, int(track_w * fraction), track_h, 4, 4)

        painter.setPen(QColor(t["faint"]))
        small = painter.font()
        small.setPointSize(8)
        painter.setFont(small)
        painter.drawText(60, self.height() - 28,
                         i18n.tr("splash.footer").format(version=self._version))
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