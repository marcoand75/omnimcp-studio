"""Tema di OmniMCP-Studio: design system "Cyber-Editorial Precision" (2026).

Token semantici per i due temi (`dark` / `light`) secondo il documento
"UI/UX Design System & Architectural Standard (2026) — Dual Theme &
Multi-Language": superfici, bordi, testo, accenti, stati semantici e
telemetria. I componenti non usano mai hex hardcoded: leggono i token da
qui (o via `chart_palette` per i grafici).

Classi QSS disponibili (oltre ai widget standard):
  QFrame#card        pannello/tile con bordo sottile e angoli arrotondati
  QLabel#cardTitle   etichetta di un pannello (maiuscola, piccola, attenuata)
  QLabel#cardValue   valore grande di una card
  QLabel#cardHint    nota secondaria
  QLabel#tileLabel   etichetta tile in maiuscolo con spaziatura
  QLabel#tileValue   valore principale della tile
  QLabel#tileUnit    unità inline del valore (t/s, MB, %…)
  QLabel#tileHint    didascalia della tile
  QLabel#kicker      titolo di sezione dentro un pannello
  QLabel#mono        telemetria/ID/contatori in monospace (tabular-nums)
  QLabel#pillOk/pillBusy/pillOff   pillola di stato (running/working/stopped)
  QLabel#badgeOk/badgeWarn/badgeErr  distintivi piccoli
  QPushButton#primary   CTA primaria (una per vista, 44px)
  QPushButton#danger    azione distruttiva (outline, mai rosso pieno)
  QPushButton#flat      pulsante ghost (barre degli strumenti)
"""

from __future__ import annotations

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

FONT_STACK = '"Segoe UI", "Inter", "Noto Sans", sans-serif'
MONO_STACK = '"Cascadia Mono", "Consolas", "JetBrains Mono", monospace'


def mono_font(point_size: int | None = None) -> QFont:
    """Font monospace per telemetria, ID, tag e contatori (tabular-nums)."""
    font = QFont(MONO_STACK, point_size) if point_size else QFont(MONO_STACK)
    font.setStyleHint(QFont.StyleHint.Monospace)
    font.setFixedPitch(True)
    return font


# ---------------------------------------------------------------------------
# Token semantici (dark = default; light = sovrascrittura)
# ---------------------------------------------------------------------------
DARK = {
    # surfaces
    "bg": "#090b10",
    "panel": "#0f131c",
    "field": "#161b28",
    "surface3": "#1e2536",
    # borders
    "border": "rgba(148, 163, 184, 0.22)",
    "border_subtle": "rgba(148, 163, 184, 0.12)",
    "focus": "#38bdf8",
    "glow": "rgba(56, 189, 248, 0.35)",
    # text
    "text": "#f1f5f9",
    "muted": "#94a3b8",
    "faint": "#64748b",
    # accents
    "accent": "#6366f1",
    "accent_hover": "#818cf8",
    "accent_pressed": "#4f46e5",
    "accent_soft": "rgba(99, 102, 241, 0.14)",
    "teal": "#06b6d4",
    "teal_soft": "rgba(6, 182, 212, 0.12)",
    "magenta": "#ec4899",
    # semantic status
    "success": "#10b981",
    "success_soft": "rgba(16, 185, 129, 0.14)",
    "warn": "#f59e0b",
    "warn_soft": "rgba(245, 158, 11, 0.14)",
    "danger": "#ef4444",
    "danger_soft": "rgba(239, 68, 68, 0.14)",
    # selection
    "selection": "rgba(99, 102, 241, 0.30)",
    "selection_text": "#f1f5f9",
    # charts
    "chart_grid": "rgba(148, 163, 184, 0.14)",
}

LIGHT = {
    # surfaces
    "bg": "#f4f6fa",
    "panel": "#ffffff",
    "field": "#eef2f7",
    "surface3": "#e2e8f0",
    # borders
    "border": "rgba(15, 23, 42, 0.16)",
    "border_subtle": "rgba(15, 23, 42, 0.08)",
    "focus": "#0891b2",
    "glow": "rgba(79, 70, 229, 0.25)",
    # text
    "text": "#0f172a",
    "muted": "#475569",
    "faint": "#64748b",
    # accents (più saturi per contrasto su sfondi chiari)
    "accent": "#4f46e5",
    "accent_hover": "#4338ca",
    "accent_pressed": "#3730a3",
    "accent_soft": "rgba(79, 70, 229, 0.10)",
    "teal": "#0891b2",
    "teal_soft": "rgba(8, 145, 178, 0.12)",
    "magenta": "#db2777",
    # semantic status
    "success": "#059669",
    "success_soft": "rgba(5, 150, 105, 0.11)",
    "warn": "#d97706",
    "warn_soft": "rgba(217, 119, 6, 0.12)",
    "danger": "#dc2626",
    "danger_soft": "rgba(220, 38, 38, 0.10)",
    # selection
    "selection": "#e0e7ff",
    "selection_text": "#0f172a",
    # charts
    "chart_grid": "rgba(15, 23, 42, 0.09)",
}

THEMES = {"dark": DARK, "light": LIGHT}

# Tema attivo: i componenti lo leggono per non hardcodare mai un hex.
_current = "light"


def set_current(theme_name: str) -> None:
    """Registra il tema attivo (chiamato da ``apply``)."""
    global _current
    _current = theme_name if theme_name in THEMES else "light"


def tokens() -> dict:
    """Token semantici del tema attivo."""
    return THEMES.get(_current, LIGHT)


def chart_palette(theme: str) -> dict:
    """Colori per i grafici QtCharts, coerenti con il tema (token semantici)."""
    tokens = THEMES.get(theme, LIGHT)
    return {
        "series": [
            tokens["accent"],
            tokens["teal"],
            tokens["warn"],
            tokens["danger"],
            tokens["magenta"],
        ],
        "axis": tokens["muted"],
        "grid": tokens["chart_grid"],
        "background": tokens["panel"],
        "text": tokens["text"],
        "muted": tokens["muted"],
        "accent": tokens["accent"],
        "teal": tokens["teal"],
        "warn": tokens["warn"],
        "danger": tokens["danger"],
        "ok": tokens["success"],
    }


def _sheet(t: dict) -> str:
    return f"""
QWidget {{
    background: {t['bg']}; color: {t['text']};
    font-size: 13px; font-family: {FONT_STACK};
}}
QMainWindow {{ background: {t['bg']}; }}
QMainWindow::separator {{ background: {t['border_subtle']}; width: 1px; height: 1px; }}
QToolTip {{ background: {t['panel']}; color: {t['text']}; border: 1px solid {t['border_subtle']};
    padding: 6px 9px; border-radius: 8px; }}

QTabWidget::pane {{
    background: {t['panel']}; border: 1px solid {t['border_subtle']}; border-radius: 10px; top: -3px;
}}
QTabBar::tab {{
    background: transparent; color: {t['muted']}; padding: 9px 18px; margin-right: 6px;
    border-radius: 8px; font-weight: 600; letter-spacing: 0.2px;
}}
QTabBar::tab:hover:!selected {{ background: {t['field']}; color: {t['text']}; }}
QTabBar::tab:selected {{
    background: {t['surface3']}; color: {t['text']};
    border-bottom: 2px solid {t['teal']};
}}

QGroupBox {{
    background: {t['panel']}; border: 1px solid {t['border_subtle']}; border-radius: 10px;
    margin-top: 14px; padding: 14px; font-weight: 600;
}}
QGroupBox::title {{
    subcontrol-origin: margin; left: 16px; top: 3px; padding: 0 6px;
    color: {t['muted']}; font-size: 11px; text-transform: uppercase; letter-spacing: 1px;
}}

/* Bottoni: altezza uniforme 36px; CTA primaria 44px (gerarchia 6.3). */
QPushButton {{
    background: {t['field']}; border: 1px solid {t['border']}; border-radius: 8px;
    padding: 8px 16px; font-weight: 600; color: {t['text']}; min-height: 18px;
}}
QPushButton:hover {{ border-color: {t['muted']}; }}
QPushButton:pressed {{ background: {t['surface3']}; }}
QPushButton:focus {{ border: 1px solid {t['focus']}; }}
QPushButton:disabled {{ color: {t['faint']}; background: {t['field']}; border-color: {t['border_subtle']}; }}
QPushButton#primary {{
    background: {t['accent']}; border: 1px solid {t['accent']}; color: #FFFFFF;
    font-weight: 700; min-height: 26px; padding: 9px 20px; border-radius: 10px;
}}
QPushButton#primary:hover {{ background: {t['accent_hover']}; border-color: {t['accent_hover']}; }}
QPushButton#primary:pressed {{ background: {t['accent_pressed']}; }}
QPushButton#primary:disabled {{ background: {t['surface3']}; border-color: {t['border_subtle']}; color: {t['faint']}; }}
QPushButton#danger {{ background: transparent; border: 1px solid {t['danger']}; color: {t['danger']}; }}
QPushButton#danger:hover {{ background: {t['danger_soft']}; }}
QPushButton#flat {{ background: transparent; border: 1px solid transparent; color: {t['muted']};
    padding: 6px 12px; }}
QPushButton#flat:hover {{ background: {t['field']}; border-color: {t['border_subtle']}; color: {t['text']}; }}

/* Input/select: altezza 36px, focus-visible evidente (6.2). */
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QTableWidget, QTreeWidget, QListWidget {{
    background: {t['field']}; border: 1px solid {t['border_subtle']}; border-radius: 8px;
    padding: 7px 10px; selection-background-color: {t['selection']}; selection-color: {t['selection_text']};
}}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
    border: 1px solid {t['focus']};
}}
QComboBox::drop-down {{ border: 0; width: 20px; }}
QComboBox QAbstractItemView {{
    border: 1px solid {t['border_subtle']}; border-radius: 8px; background: {t['panel']};
    selection-background-color: {t['selection']}; selection-color: {t['selection_text']};
}}
QSpinBox::up-button, QSpinBox::down-button {{ border: 0; width: 14px; background: transparent; }}

QTableWidget, QTreeWidget {{
    gridline-color: {t['border_subtle']}; alternate-background-color: {t['field']};
    selection-background-color: {t['selection']}; selection-color: {t['selection_text']};
}}
QHeaderView::section {{
    background: transparent; color: {t['muted']}; border: 0; padding: 9px 10px;
    font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px;
    border-bottom: 1px solid {t['border_subtle']};
}}
QTableCornerButton::section {{ background: transparent; border: 0; }}

QCheckBox::indicator, QRadioButton::indicator {{
    width: 17px; height: 17px; border-radius: 5px; border: 1px solid {t['border']}; background: {t['field']};
}}
QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
    background: {t['accent']}; border-color: {t['accent']};
}}
QCheckBox, QRadioButton {{ spacing: 8px; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {t['border_subtle']}; border-radius: 5px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: {t['muted']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {t['border_subtle']}; border-radius: 5px; min-width: 28px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

QSplitter::handle:horizontal {{ width: 2px; background: {t['border_subtle']}; }}
QSplitter::handle:vertical {{ height: 2px; background: {t['border_subtle']}; }}

QFrame#card {{ background: {t['panel']}; border: 1px solid {t['border_subtle']}; border-radius: 10px; }}
QFrame#card:hover {{ border-color: {t['border']}; }}

QLabel#cardTitle {{ color: {t['muted']}; font-size: 11px; font-weight: 700; letter-spacing: 0.6px; }}
QLabel#cardValue {{ color: {t['text']}; font-size: 24px; font-weight: 700; }}
QLabel#cardHint {{ color: {t['faint']}; font-size: 11px; }}
QLabel#muted {{ color: {t['muted']}; font-size: 11px; }}
QLabel#heroTitle {{ color: {t['text']}; font-size: 16px; font-weight: 700; letter-spacing: -0.01em; }}
QLabel#led {{ font-weight: 700; }}
QLabel#mono {{ font-family: {MONO_STACK}; }}

QLabel#tileLabel {{ color: {t['muted']}; font-size: 11px; font-weight: 700; letter-spacing: 1.2px; }}
QLabel#tileValue {{ color: {t['text']}; font-size: 26px; font-weight: 700; }}
QLabel#tileUnit {{ color: {t['muted']}; font-size: 11px; font-weight: 600; }}
QLabel#tileHint {{ color: {t['faint']}; font-size: 11px; }}
QLabel#kicker {{ color: {t['muted']}; font-size: 11px; font-weight: 700; letter-spacing: 1px; }}

QLabel#pillOk {{ background: {t['success_soft']}; color: {t['success']}; border-radius: 10px;
    padding: 4px 12px; font-weight: 700; }}
QLabel#pillBusy {{ background: {t['warn_soft']}; color: {t['warn']}; border-radius: 10px;
    padding: 4px 12px; font-weight: 700; }}
QLabel#pillOff {{ background: {t['danger_soft']}; color: {t['danger']}; border-radius: 10px;
    padding: 4px 12px; font-weight: 700; }}
QLabel#badgeOk {{ color: {t['success']}; font-weight: 700; }}
QLabel#badgeWarn {{ color: {t['warn']}; font-weight: 700; }}
QLabel#badgeErr {{ color: {t['danger']}; font-weight: 700; }}

QStatusBar {{ background: {t['panel']}; color: {t['muted']}; border-top: 1px solid {t['border_subtle']}; }}
QMenuBar {{ background: {t['panel']}; color: {t['text']}; padding: 4px; }}
QMenuBar::item {{ padding: 6px 10px; border-radius: 8px; }}
QMenuBar::item:selected {{ background: {t['field']}; }}
QMenu {{ background: {t['panel']}; border: 1px solid {t['border_subtle']}; border-radius: 10px; padding: 6px; }}
QMenu::item {{ padding: 7px 22px; border-radius: 8px; }}
QMenu::item:selected {{ background: {t['selection']}; color: {t['selection_text']}; }}
QMenu::separator {{ height: 1px; background: {t['border_subtle']}; margin: 5px 6px; }}

QProgressBar {{
    border: 0; border-radius: 7px; text-align: center;
    background: {t['field']}; color: {t['muted']}; font-weight: 700; min-height: 14px;
}}
QProgressBar::chunk {{ background: {t['accent']}; border-radius: 7px; }}

QMessageBox {{ background: {t['panel']}; }}
QMessageBox QLabel {{ color: {t['text']}; }}
"""


def stylesheet(theme: str) -> str:
    return _sheet(THEMES.get(theme, LIGHT))


def apply(app: QApplication, theme: str, *, force: bool = False) -> None:
    """Applica lo stile e la palette coerente con il tema scelto.

    A runtime si cambia solo il foglio di stile: ricreare lo stile Fusion
    (``setStyle``) dopo l'avvio può distruggere le finestre dell'applicazione,
    quindi viene fatto una sola volta con ``force=True``.
    """
    set_current(theme)
    app.setStyleSheet(stylesheet(theme))
    style_name = app.style().objectName().lower() if app.style() is not None else ""
    if force or style_name != "fusion":
        app.setStyle("Fusion")