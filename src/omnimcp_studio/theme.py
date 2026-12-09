"""Tema di OmniMCP-Studio: design system "console" con variante chiara e scura.

Ispirato alle dashboard di monitoraggio (tile con sparkline, anelli, tabelle dense,
accenti verde/teal su fondo neutro freddo). Ogni tema è generato dagli stessi token,
così chiaro e scuro restano sempre allineati.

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
  QLabel#pillOk/pillBusy/pillOff   pillola di stato (running/working/stopped)
  QLabel#badgeOk/badgeWarn/badgeErr  distintivi piccoli
  QPushButton#flat   pulsante senza bordo (barre degli strumenti)
"""

from __future__ import annotations

from PySide6.QtWidgets import QApplication

FONT_STACK = '"Segoe UI", "Inter", "Noto Sans", sans-serif'
MONO_STACK = '"Cascadia Mono", "Consolas", "JetBrains Mono", monospace'

# ---------------------------------------------------------------------------
# Token
# ---------------------------------------------------------------------------
DARK = {
    "bg": "#0B0E14",
    "panel": "#111823",
    "field": "#0D131C",
    "border": "#1E2836",
    "text": "#E6EDF3",
    "muted": "#8A97A6",
    "faint": "#5B6B7C",
    "accent": "#3FB950",
    "accent_hover": "#4FC95F",
    "accent_pressed": "#349B43",
    "accent_soft": "rgba(63, 185, 80, 0.13)",
    "teal": "#2DD4BF",
    "warn": "#F0B429",
    "warn_soft": "rgba(240, 180, 41, 0.13)",
    "danger": "#F85149",
    "danger_soft": "rgba(248, 81, 73, 0.13)",
    "selection": "#1B3A2A",
    "selection_text": "#D7F4DF",
}

LIGHT = {
    "bg": "#F3F5F8",
    "panel": "#FFFFFF",
    "field": "#F7F9FC",
    "border": "#E2E8F0",
    "text": "#16202E",
    "muted": "#5D6B7F",
    "faint": "#94A3B8",
    "accent": "#15803D",
    "accent_hover": "#126F35",
    "accent_pressed": "#0F5C2C",
    "accent_soft": "#E8F6EE",
    "teal": "#0E9488",
    "warn": "#B7791F",
    "warn_soft": "#FCF3DF",
    "danger": "#C53030",
    "danger_soft": "#FBEAEA",
    "selection": "#D9EFE1",
    "selection_text": "#10321F",
}

THEMES = {"dark": DARK, "light": LIGHT}


def chart_palette(theme: str) -> dict:
    """Colori per i grafici QtCharts, coerenti con il tema."""
    tokens = THEMES.get(theme, LIGHT)
    series = [tokens["accent"], tokens["teal"], tokens["warn"], tokens["danger"]]
    if theme == "dark":
        series.append("#7C8CF8")
        series.append("#E879B9")
    else:
        series.append("#4F6BD8")
        series.append("#B5497F")
    return {
        "series": series,
        "axis": tokens["muted"],
        "grid": tokens["border"],
        "background": tokens["panel"],
        "text": tokens["text"],
        "muted": tokens["muted"],
        "accent": tokens["accent"],
        "teal": tokens["teal"],
        "warn": tokens["warn"],
        "danger": tokens["danger"],
        "ok": tokens["accent"],
    }


def _sheet(t: dict) -> str:
    return f"""
QWidget {{
    background: {t['bg']}; color: {t['text']};
    font-size: 13px; font-family: {FONT_STACK};
}}
QMainWindow {{ background: {t['bg']}; }}
QMainWindow::separator {{ background: {t['border']}; width: 1px; height: 1px; }}
QToolTip {{ background: {t['panel']}; color: {t['text']}; border: 1px solid {t['border']};
    padding: 6px 9px; border-radius: 8px; }}

QTabWidget::pane {{
    background: {t['panel']}; border: 1px solid {t['border']}; border-radius: 14px; top: -3px;
}}
QTabBar::tab {{
    background: transparent; color: {t['muted']}; padding: 9px 18px; margin-right: 6px;
    border-radius: 12px; font-weight: 600; letter-spacing: 0.2px;
}}
QTabBar::tab:hover:!selected {{ background: {t['field']}; color: {t['text']}; }}
QTabBar::tab:selected {{ background: {t['panel']}; color: {t['accent']}; border: 1px solid {t['border']}; }}

QGroupBox {{
    background: {t['panel']}; border: 1px solid {t['border']}; border-radius: 14px;
    margin-top: 14px; padding: 14px; font-weight: 600;
}}
QGroupBox::title {{
    subcontrol-origin: margin; left: 16px; top: 3px; padding: 0 6px;
    color: {t['muted']}; font-size: 11px; text-transform: uppercase; letter-spacing: 1px;
}}

QPushButton {{
    background: {t['field']}; border: 1px solid {t['border']}; border-radius: 10px;
    padding: 8px 16px; font-weight: 600; color: {t['text']}; min-height: 18px;
}}
QPushButton:hover {{ border-color: {t['accent']}; color: {t['text']}; }}
QPushButton:pressed {{ background: {t['border']}; }}
QPushButton:disabled {{ color: {t['faint']}; background: {t['field']}; border-color: {t['border']}; }}
QPushButton#primary {{ background: {t['accent']}; border-color: {t['accent']}; color: #FFFFFF; }}
QPushButton#primary:hover {{ background: {t['accent_hover']}; border-color: {t['accent_hover']}; color: #FFFFFF; }}
QPushButton#primary:pressed {{ background: {t['accent_pressed']}; }}
QPushButton#primary:disabled {{ background: {t['border']}; border-color: {t['border']}; color: {t['faint']}; }}
QPushButton#danger {{ background: transparent; border-color: {t['danger']}; color: {t['danger']}; }}
QPushButton#danger:hover {{ background: {t['danger_soft']}; color: {t['danger']}; }}
QPushButton#flat {{ background: transparent; border-color: transparent; color: {t['muted']};
    padding: 6px 12px; }}
QPushButton#flat:hover {{ background: {t['field']}; border-color: {t['border']}; color: {t['text']}; }}

QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QTableWidget, QTreeWidget, QListWidget {{
    background: {t['field']}; border: 1px solid {t['border']}; border-radius: 10px;
    padding: 7px 10px; selection-background-color: {t['selection']}; selection-color: {t['selection_text']};
}}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus {{ border-color: {t['accent']}; }}
QComboBox::drop-down {{ border: 0; width: 20px; }}
QComboBox QAbstractItemView {{
    border: 1px solid {t['border']}; border-radius: 10px; background: {t['panel']};
    selection-background-color: {t['selection']}; selection-color: {t['selection_text']};
}}
QSpinBox::up-button, QSpinBox::down-button {{ border: 0; width: 14px; background: transparent; }}

QTableWidget, QTreeWidget {{
    gridline-color: {t['border']}; alternate-background-color: {t['field']};
    selection-background-color: {t['selection']}; selection-color: {t['selection_text']};
}}
QHeaderView::section {{
    background: transparent; color: {t['muted']}; border: 0; padding: 9px 10px;
    font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px;
    border-bottom: 1px solid {t['border']};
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
QScrollBar::handle:vertical {{ background: {t['border']}; border-radius: 5px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: {t['muted']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {t['border']}; border-radius: 5px; min-width: 28px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

QSplitter::handle:horizontal {{ width: 2px; background: {t['border']}; }}
QSplitter::handle:vertical {{ height: 2px; background: {t['border']}; }}

QFrame#card {{ background: {t['panel']}; border: 1px solid {t['border']}; border-radius: 14px; }}
QFrame#card:hover {{ border-color: {t['accent']}; }}

QLabel#cardTitle {{ color: {t['muted']}; font-size: 11px; font-weight: 700; letter-spacing: 0.6px; }}
QLabel#cardValue {{ color: {t['text']}; font-size: 24px; font-weight: 700; }}
QLabel#cardHint {{ color: {t['faint']}; font-size: 11px; }}
QLabel#muted {{ color: {t['muted']}; font-size: 11px; }}
QLabel#heroTitle {{ color: {t['text']}; font-size: 19px; font-weight: 700; }}
QLabel#led {{ font-weight: 700; }}

QLabel#tileLabel {{ color: {t['muted']}; font-size: 10px; font-weight: 700; letter-spacing: 1.2px; }}
QLabel#tileValue {{ color: {t['text']}; font-size: 26px; font-weight: 700; }}
QLabel#tileUnit {{ color: {t['muted']}; font-size: 11px; font-weight: 600; }}
QLabel#tileHint {{ color: {t['faint']}; font-size: 10px; }}
QLabel#kicker {{ color: {t['muted']}; font-size: 11px; font-weight: 700; letter-spacing: 1px; }}

QLabel#pillOk {{ background: {t['accent_soft']}; color: {t['accent']}; border-radius: 10px;
    padding: 4px 12px; font-weight: 700; }}
QLabel#pillBusy {{ background: {t['warn_soft']}; color: {t['warn']}; border-radius: 10px;
    padding: 4px 12px; font-weight: 700; }}
QLabel#pillOff {{ background: {t['danger_soft']}; color: {t['danger']}; border-radius: 10px;
    padding: 4px 12px; font-weight: 700; }}
QLabel#badgeOk {{ color: {t['accent']}; font-weight: 700; }}
QLabel#badgeWarn {{ color: {t['warn']}; font-weight: 700; }}
QLabel#badgeErr {{ color: {t['danger']}; font-weight: 700; }}

QStatusBar {{ background: {t['panel']}; color: {t['muted']}; border-top: 1px solid {t['border']}; }}
QMenuBar {{ background: {t['panel']}; color: {t['text']}; padding: 4px; }}
QMenuBar::item {{ padding: 6px 10px; border-radius: 8px; }}
QMenuBar::item:selected {{ background: {t['field']}; }}
QMenu {{ background: {t['panel']}; border: 1px solid {t['border']}; border-radius: 10px; padding: 6px; }}
QMenu::item {{ padding: 7px 22px; border-radius: 8px; }}
QMenu::item:selected {{ background: {t['selection']}; color: {t['selection_text']}; }}
QMenu::separator {{ height: 1px; background: {t['border']}; margin: 5px 6px; }}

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
    app.setStyleSheet(stylesheet(theme))
    style_name = app.style().objectName().lower() if app.style() is not None else ""
    if force or style_name != "fusion":
        app.setStyle("Fusion")