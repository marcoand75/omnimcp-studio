"""Temi chiaro/scuro di OmniMCP-Studio."""

from __future__ import annotations

from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication

LIGHT = """
QWidget { background: #f6f8fb; color: #1f2933; font-size: 13px; font-family: "Segoe UI"; }
QMainWindow, QTabWidget::pane { background: #f6f8fb; border: 1px solid #e2e8f0; }
QTabWidget::pane { border-radius: 8px; top: -2px; }
QTabBar::tab { background: transparent; color: #52606d; padding: 9px 16px; margin-right: 4px;
               border-radius: 6px; font-weight: 600; }
QTabBar::tab:selected { background: #ffffff; color: #1f6feb; border: 1px solid #dbe3ec; }
QTabBar::tab:hover:!selected { background: #eaeef4; }
QGroupBox { background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px;
            margin-top: 12px; padding: 12px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; top: 2px; padding: 0 4px; color: #64748b; }
QPushButton { background: #ffffff; border: 1px solid #d5dee8; border-radius: 8px; padding: 7px 14px;
              font-weight: 600; color: #1f2933; }
QPushButton:hover { background: #f1f5f9; border-color: #a9b8c9; }
QPushButton:pressed { background: #e2e8f0; }
QPushButton:disabled { color: #a0aec0; background: #f8fafc; border-color: #edf1f6; }
QPushButton#primary { background: #1f6feb; border-color: #1f6feb; color: #ffffff; }
QPushButton#primary:hover { background: #1a5fd0; }
QPushButton#danger { background: #ffffff; border-color: #f0a5a5; color: #b91c1c; }
QPushButton#danger:hover { background: #fef2f2; }
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QTableWidget, QCheckBox {
    background: #ffffff; border: 1px solid #d5dee8; border-radius: 8px; padding: 5px; }
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus { border-color: #1f6feb; }
QComboBox::drop-down { border: 0; width: 18px; }
QHeaderView::section { background: #f1f5f9; color: #52606d; border: 0; padding: 7px;
                       border-bottom: 1px solid #e2e8f0; font-weight: 600; }
QTableWidget { gridline-color: #edf1f6; selection-background-color: #e8f1ff; }
QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #cbd5e1; background: #ffffff; }
QCheckBox::indicator:checked { background: #1f6feb; border-color: #1f6feb; }
QFrame#card { background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px; }
QFrame#card:hover { border-color: #c7d4e3; }
QLabel#cardTitle { color: #64748b; font-size: 11px; font-weight: 700; }
QLabel#cardValue { color: #0f172a; font-size: 24px; font-weight: 700; }
QLabel#cardHint { color: #94a3b8; font-size: 11px; }
QLabel#muted { color: #64748b; font-size: 11px; }
QLabel#heroTitle { color: #0f172a; font-size: 19px; font-weight: 700; }
QLabel#led { font-weight: 700; }
QStatusBar { background: #ffffff; color: #64748b; border-top: 1px solid #e2e8f0; }
QMenuBar { background: #ffffff; color: #1f2933; }
QMenuBar::item:selected { background: #eef2f7; border-radius: 4px; }
QMenu { background: #ffffff; border: 1px solid #e2e8f0; }
QMenu::item:selected { background: #1f6feb; color: #ffffff; }
QProgressBar { border: 1px solid #d5dee8; border-radius: 8px; text-align: center;
               background: #ffffff; color: #1f2933; font-weight: 600; }
QProgressBar::chunk { background: #1f6feb; border-radius: 6px; }
QToolTip { background: #0f172a; color: #ffffff; border: 0; padding: 6px; border-radius: 6px; }
"""

DARK = """
QWidget { background: #0d1117; color: #e6edf3; font-size: 13px; font-family: "Segoe UI"; }
QMainWindow, QTabWidget::pane { background: #0d1117; border: 1px solid #21262d; }
QTabWidget::pane { border-radius: 8px; top: -2px; }
QTabBar::tab { background: transparent; color: #8b949e; padding: 9px 16px; margin-right: 4px;
               border-radius: 6px; font-weight: 600; }
QTabBar::tab:selected { background: #161b22; color: #58a6ff; border: 1px solid #30363d; }
QTabBar::tab:hover:!selected { background: #161b22; }
QGroupBox { background: #161b22; border: 1px solid #21262d; border-radius: 10px;
            margin-top: 12px; padding: 12px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; top: 2px; padding: 0 4px; color: #8b949e; }
QPushButton { background: #21262d; border: 1px solid #30363d; border-radius: 8px; padding: 7px 14px;
              font-weight: 600; color: #e6edf3; }
QPushButton:hover { background: #30363d; border-color: #8b949e; }
QPushButton:pressed { background: #161b22; }
QPushButton:disabled { color: #6e7681; background: #161b22; }
QPushButton#primary { background: #1f6feb; border-color: #1f6feb; color: #ffffff; }
QPushButton#primary:hover { background: #388bfd; }
QPushButton#danger { background: #161b22; border-color: #6e3033; color: #ff7b72; }
QPushButton#danger:hover { background: #2c1416; }
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QTableWidget, QCheckBox {
    background: #010409; border: 1px solid #30363d; border-radius: 8px; padding: 5px; }
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus { border-color: #1f6feb; }
QComboBox::drop-down { border: 0; width: 18px; }
QHeaderView::section { background: #161b22; color: #8b949e; border: 0; padding: 7px;
                       border-bottom: 1px solid #21262d; font-weight: 600; }
QTableWidget { gridline-color: #21262d; selection-background-color: #1f3a5f; }
QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #30363d; background: #010409; }
QCheckBox::indicator:checked { background: #1f6feb; border-color: #1f6feb; }
QFrame#card { background: #161b22; border: 1px solid #21262d; border-radius: 12px; }
QFrame#card:hover { border-color: #30363d; }
QLabel#cardTitle { color: #8b949e; font-size: 11px; font-weight: 700; }
QLabel#cardValue { color: #f0f6fc; font-size: 24px; font-weight: 700; }
QLabel#cardHint { color: #6e7681; font-size: 11px; }
QLabel#muted { color: #8b949e; font-size: 11px; }
QLabel#heroTitle { color: #f0f6fc; font-size: 19px; font-weight: 700; }
QLabel#led { font-weight: 700; }
QStatusBar { background: #161b22; color: #8b949e; border-top: 1px solid #21262d; }
QMenuBar { background: #161b22; color: #e6edf3; }
QMenuBar::item:selected { background: #21262d; border-radius: 4px; }
QMenu { background: #161b22; border: 1px solid #30363d; }
QMenu::item:selected { background: #1f6feb; color: #ffffff; }
QProgressBar { border: 1px solid #30363d; border-radius: 8px; text-align: center;
               background: #010409; color: #e6edf3; font-weight: 600; }
QProgressBar::chunk { background: #1f6feb; border-radius: 6px; }
QToolTip { background: #161b22; color: #e6edf3; border: 1px solid #30363d; padding: 6px; border-radius: 6px; }
"""

ACCENT = "#1f6feb"


def stylesheet(theme: str) -> str:
    return DARK if theme == "dark" else LIGHT


def apply(app: QApplication, theme: str) -> None:
    app.setStyleSheet(stylesheet(theme))
    palette = QPalette()
    if theme == "dark":
        app.setStyle("Fusion")
    else:
        app.setStyle("Fusion")
    return palette