"""Tema chiaro/scuro di OmniMCP-Studio, ispirato a un UI kit soft con accento ambra."""

from __future__ import annotations

from PySide6.QtWidgets import QApplication

ACCENT = "#E8930C"
ACCENT_HOVER = "#C97F0A"
ACCENT_SOFT = "#FDF3E3"
DANGER = "#C2453D"

FONT_STACK = '"Segoe UI", "Inter", "Noto Sans", sans-serif'
MONO_STACK = '"Cascadia Mono", "Consolas", "JetBrains Mono", monospace'

LIGHT = f"""
QWidget {{
    background: #F7F6F3; color: #2B2A28; font-size: 13px; font-family: {FONT_STACK};
}}
QMainWindow {{ background: #F7F6F3; }}
QMainWindow::separator {{ background: #E7E4DE; width: 1px; height: 1px; }}
QTabWidget::pane {{
    background: #FFFFFF; border: 1px solid #E7E4DE; border-radius: 14px; top: -3px;
}}
QTabBar::tab {{
    background: transparent; color: #6B675F; padding: 9px 18px; margin-right: 6px;
    border-radius: 12px; font-weight: 600; letter-spacing: 0.2px;
}}
QTabBar::tab:hover:!selected {{ background: #EFEBE3; color: #2B2A28; }}
QTabBar::tab:selected {{ background: #FFFFFF; color: #8A5A00; border: 1px solid #E7E4DE; }}

QGroupBox {{
    background: #FFFFFF; border: 1px solid #E7E4DE; border-radius: 14px;
    margin-top: 14px; padding: 14px; font-weight: 600;
}}
QGroupBox::title {{
    subcontrol-origin: margin; left: 16px; top: 3px; padding: 0 6px;
    color: #8A8578; font-size: 11px; text-transform: uppercase; letter-spacing: 1px;
}}

QPushButton {{
    background: #FFFFFF; border: 1px solid #DFDBD2; border-radius: 12px;
    padding: 8px 16px; font-weight: 600; color: #2B2A28; min-height: 18px;
}}
QPushButton:hover {{ background: #FBF8F2; border-color: #C9C3B6; }}
QPushButton:pressed {{ background: #F1ECE3; }}
QPushButton:disabled {{ color: #B4AF9F; background: #F7F6F3; border-color: #E7E4DE; }}
QPushButton#primary {{ background: {ACCENT}; border-color: {ACCENT}; color: #FFFFFF; }}
QPushButton#primary:hover {{ background: {ACCENT_HOVER}; border-color: {ACCENT_HOVER}; }}
QPushButton#primary:pressed {{ background: #A66C08; }}
QPushButton#danger {{ background: #FFFFFF; border-color: #E9C9C6; color: {DANGER}; }}
QPushButton#danger:hover {{ background: #FCF1F0; border-color: #DDA9A4; }}

QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QTableWidget, QListWidget {{
    background: #FFFFFF; border: 1px solid #DFDBD2; border-radius: 12px; padding: 7px 10px;
    selection-background-color: {ACCENT_SOFT}; selection-color: #6B4400;
}}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
    border-color: {ACCENT};
}}
QComboBox::drop-down {{ border: 0; width: 20px; }}
QComboBox QAbstractItemView {{
    border: 1px solid #E7E4DE; border-radius: 10px; background: #FFFFFF;
    selection-background-color: {ACCENT_SOFT};
}}
QSpinBox::up-button, QSpinBox::down-button {{ border: 0; width: 14px; background: transparent; }}

QTableWidget {{
    gridline-color: #EFEBE3; alternate-background-color: #FBFAF7;
    selection-background-color: {ACCENT_SOFT}; selection-color: #5C3B00;
}}
QHeaderView::section {{
    background: #F7F6F3; color: #7C776A; border: 0; padding: 9px 10px;
    font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px;
    border-bottom: 1px solid #E7E4DE;
}}
QTableCornerButton::section {{ background: #F7F6F3; border: 0; }}

QCheckBox::indicator, QRadioButton::indicator {{
    width: 17px; height: 17px; border-radius: 5px; border: 1px solid #CFC9BB; background: #FFFFFF;
}}
QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; }}
QCheckBox {{ spacing: 8px; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #DCD6CA; border-radius: 5px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: #C6BEAE; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: #DCD6CA; border-radius: 5px; min-width: 28px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

QFrame#card {{ background: #FFFFFF; border: 1px solid #E7E4DE; border-radius: 16px; }}
QFrame#card:hover {{ border-color: #D9D2C4; }}
QLabel#cardTitle {{ color: #8A8578; font-size: 11px; font-weight: 700; letter-spacing: 0.6px; }}
QLabel#cardValue {{ color: #1F1E1C; font-size: 24px; font-weight: 700; }}
QLabel#cardHint {{ color: #A39E90; font-size: 11px; }}
QLabel#muted {{ color: #8A8578; font-size: 11px; }}
QLabel#heroTitle {{ color: #1F1E1C; font-size: 19px; font-weight: 700; }}
QLabel#led {{ font-weight: 700; }}

QStatusBar {{ background: #FFFFFF; color: #7C776A; border-top: 1px solid #E7E4DE; }}
QMenuBar {{ background: #FFFFFF; color: #2B2A28; padding: 4px; }}
QMenuBar::item {{ padding: 6px 10px; border-radius: 8px; }}
QMenuBar::item:selected {{ background: #F1ECE3; }}
QMenu {{ background: #FFFFFF; border: 1px solid #E7E4DE; border-radius: 10px; padding: 6px; }}
QMenu::item {{ padding: 7px 22px; border-radius: 8px; }}
QMenu::item:selected {{ background: {ACCENT_SOFT}; color: #6B4400; }}
QMenu::separator {{ height: 1px; background: #EFEBE3; margin: 5px 6px; }}

QProgressBar {{
    border: 1px solid #DFDBD2; border-radius: 12px; text-align: center;
    background: #FFFFFF; color: #6B675F; font-weight: 700; min-height: 16px;
}}
QProgressBar::chunk {{ background: {ACCENT}; border-radius: 10px; }}

QToolTip {{
    background: #2B2A28; color: #FFFFFF; border: 0; padding: 7px 10px; border-radius: 8px;
}}
QMessageBox {{ background: #FFFFFF; }}
QMessageBox QLabel {{ color: #2B2A28; }}
"""

DARK = f"""
QWidget {{
    background: #191714; color: #EDE9E0; font-size: 13px; font-family: {FONT_STACK};
}}
QMainWindow {{ background: #191714; }}
QMainWindow::separator {{ background: #2C2825; width: 1px; height: 1px; }}
QTabWidget::pane {{
    background: #221F1C; border: 1px solid #332F2B; border-radius: 14px; top: -3px;
}}
QTabBar::tab {{
    background: transparent; color: #9A938A; padding: 9px 18px; margin-right: 6px;
    border-radius: 12px; font-weight: 600; letter-spacing: 0.2px;
}}
QTabBar::tab:hover:!selected {{ background: #2A2724; color: #EDE9E0; }}
QTabBar::tab:selected {{ background: #221F1C; color: #F0B429; border: 1px solid #3A352F; }}

QGroupBox {{
    background: #221F1C; border: 1px solid #332F2B; border-radius: 14px;
    margin-top: 14px; padding: 14px; font-weight: 600;
}}
QGroupBox::title {{
    subcontrol-origin: margin; left: 16px; top: 3px; padding: 0 6px;
    color: #8A837A; font-size: 11px; text-transform: uppercase; letter-spacing: 1px;
}}

QPushButton {{
    background: #2A2724; border: 1px solid #3A352F; border-radius: 12px;
    padding: 8px 16px; font-weight: 600; color: #EDE9E0; min-height: 18px;
}}
QPushButton:hover {{ background: #332F2B; border-color: #4A453E; }}
QPushButton:pressed {{ background: #221F1C; }}
QPushButton:disabled {{ color: #6B655C; background: #221F1C; border-color: #2C2825; }}
QPushButton#primary {{ background: {ACCENT}; border-color: {ACCENT}; color: #FFFFFF; }}
QPushButton#primary:hover {{ background: {ACCENT_HOVER}; border-color: {ACCENT_HOVER}; }}
QPushButton#primary:pressed {{ background: #A66C08; }}
QPushButton#danger {{ background: #221F1C; border-color: #6E3B37; color: #F08A80; }}
QPushButton#danger:hover {{ background: #2E1D1B; border-color: #8A4B45; }}

QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QTableWidget, QListWidget {{
    background: #141210; border: 1px solid #332F2B; border-radius: 12px; padding: 7px 10px;
    selection-background-color: #4A3A1A; selection-color: #FFE7B0;
}}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus {{ border-color: {ACCENT}; }}
QComboBox::drop-down {{ border: 0; width: 20px; }}
QComboBox QAbstractItemView {{
    border: 1px solid #332F2B; border-radius: 10px; background: #221F1C;
    selection-background-color: #3A2E17;
}}
QSpinBox::up-button, QSpinBox::down-button {{ border: 0; width: 14px; background: transparent; }}

QTableWidget {{
    gridline-color: #2C2825; alternate-background-color: #1E1B18;
    selection-background-color: #3A2E17; selection-color: #FFE7B0;
}}
QHeaderView::section {{
    background: #221F1C; color: #8A837A; border: 0; padding: 9px 10px;
    font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px;
    border-bottom: 1px solid #2C2825;
}}
QTableCornerButton::section {{ background: #221F1C; border: 0; }}

QCheckBox::indicator, QRadioButton::indicator {{
    width: 17px; height: 17px; border-radius: 5px; border: 1px solid #3A352F; background: #141210;
}}
QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; }}
QCheckBox {{ spacing: 8px; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #3A352F; border-radius: 5px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: #4A453E; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: #3A352F; border-radius: 5px; min-width: 28px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

QFrame#card {{ background: #221F1C; border: 1px solid #332F2B; border-radius: 16px; }}
QFrame#card:hover {{ border-color: #463F38; }}
QLabel#cardTitle {{ color: #8A837A; font-size: 11px; font-weight: 700; letter-spacing: 0.6px; }}
QLabel#cardValue {{ color: #F7F4EE; font-size: 24px; font-weight: 700; }}
QLabel#cardHint {{ color: #6B655C; font-size: 11px; }}
QLabel#muted {{ color: #9A938A; font-size: 11px; }}
QLabel#heroTitle {{ color: #F7F4EE; font-size: 19px; font-weight: 700; }}
QLabel#led {{ font-weight: 700; }}

QStatusBar {{ background: #221F1C; color: #9A938A; border-top: 1px solid #2C2825; }}
QMenuBar {{ background: #221F1C; color: #EDE9E0; padding: 4px; }}
QMenuBar::item {{ padding: 6px 10px; border-radius: 8px; }}
QMenuBar::item:selected {{ background: #2A2724; }}
QMenu {{ background: #221F1C; border: 1px solid #332F2B; border-radius: 10px; padding: 6px; }}
QMenu::item {{ padding: 7px 22px; border-radius: 8px; }}
QMenu::item:selected {{ background: #3A2E17; color: #FFE7B0; }}
QMenu::separator {{ height: 1px; background: #2C2825; margin: 5px 6px; }}

QProgressBar {{
    border: 1px solid #332F2B; border-radius: 12px; text-align: center;
    background: #141210; color: #C6BFB3; font-weight: 700; min-height: 16px;
}}
QProgressBar::chunk {{ background: {ACCENT}; border-radius: 10px; }}

QToolTip {{
    background: #2A2724; color: #EDE9E0; border: 1px solid #3A352F; padding: 7px 10px; border-radius: 8px;
}}
QMessageBox {{ background: #221F1C; }}
QMessageBox QLabel {{ color: #EDE9E0; }}
"""


def stylesheet(theme: str) -> str:
    return DARK if theme == "dark" else LIGHT


def apply(app: QApplication, theme: str) -> None:
    """Applica lo stile e la palette coerente con il tema scelto."""
    app.setStyleSheet(stylesheet(theme))
    app.setStyle("Fusion")