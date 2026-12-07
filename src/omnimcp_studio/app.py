"""Finestra principale e assemblaggio dell'applicazione."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QGuiApplication
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QStatusBar,
    QTabWidget,
)

from . import __version__
from .bus import LogBus
from .config import AppPaths
from .runner import Runner
from .ui.actions_view import ActionsView
from .ui.config_editor import ConfigEditorView
from .ui.dashboard import DashboardView
from .ui.logs_view import LogsView
from .ui.servers_view import ServersView
from .ui.settings_view import SettingsView

STYLE_SHEET_DARK = """
QWidget { background: #0d1117; color: #e6edf3; font-size: 13px; }
QMainWindow, QTabWidget::pane { background: #0d1117; border: 1px solid #21262d; }
QTabBar::tab { background: #161b22; color: #8b949e; padding: 8px 14px; margin-right: 2px; border-radius: 4px; }
QTabBar::tab:selected { background: #1f6feb; color: #ffffff; }
QGroupBox { border: 1px solid #21262d; border-radius: 8px; margin-top: 10px; padding: 10px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; color: #58a6ff; }
QPushButton { background: #21262d; border: 1px solid #30363d; border-radius: 6px; padding: 6px 12px; }
QPushButton:hover { background: #30363d; border-color: #8b949e; }
QPushButton:pressed { background: #161b22; }
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QTableWidget {
    background: #010409; border: 1px solid #30363d; border-radius: 6px; padding: 4px;
}
QHeaderView::section { background: #161b22; color: #8b949e; border: 0; padding: 6px; }
QTableWidget { gridline-color: #21262d; }
QFrame#card { background: #161b22; border: 1px solid #21262d; border-radius: 10px; }
QLabel#cardTitle { color: #8b949e; font-size: 11px; text-transform: uppercase; }
QLabel#cardValue { color: #f0f6fc; font-size: 22px; font-weight: 700; }
QLabel#cardHint { color: #6e7681; font-size: 11px; }
QLabel#muted { color: #8b949e; font-size: 11px; }
QStatusBar { background: #161b22; color: #8b949e; }
QMenuBar { background: #161b22; color: #e6edf3; }
QMenuBar::item:selected { background: #21262d; }
QMenu { background: #161b22; border: 1px solid #30363d; }
QMenu::item:selected { background: #1f6feb; }
"""

STYLE_SHEET_LIGHT = """
QWidget { background: #f6f8fa; color: #1f2328; font-size: 13px; }
QTabBar::tab { background: #eaeef2; color: #57606a; padding: 8px 14px; margin-right: 2px; border-radius: 4px; }
QTabBar::tab:selected { background: #0969da; color: #ffffff; }
QGroupBox { border: 1px solid #d0d7de; border-radius: 8px; margin-top: 10px; padding: 10px; font-weight: 600; }
QGroupBox::title { color: #0969da; }
QPushButton { background: #ffffff; border: 1px solid #d0d7de; border-radius: 6px; padding: 6px 12px; }
QPushButton:hover { background: #f3f4f6; }
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QTableWidget {
    background: #ffffff; border: 1px solid #d0d7de; border-radius: 6px; padding: 4px;
}
QFrame#card { background: #ffffff; border: 1px solid #d0d7de; border-radius: 10px; }
QLabel#cardTitle { color: #57606a; font-size: 11px; }
QLabel#cardValue { color: #1f2328; font-size: 22px; font-weight: 700; }
QLabel#muted { color: #57606a; font-size: 11px; }
"""


class MainWindow(QMainWindow):
    def __init__(self, paths: AppPaths) -> None:
        super().__init__()
        self.paths = paths
        self.bus = LogBus()
        self.runner = Runner(paths, self.bus)

        self.setWindowTitle("OmniMCP-Studio — gestione OmniMCP")
        self.resize(1280, 820)
        QGuiApplication.setApplicationDisplayName("OmniMCP-Studio")

        tabs = QTabWidget()
        tabs.setDocumentMode(True)
        self.dashboard = DashboardView(paths, self.runner, self.bus)
        self.servers = ServersView(paths, self.runner)
        self.config_editor = ConfigEditorView(paths)
        self.logs = LogsView(self.bus, paths)
        self.actions = ActionsView(paths, self.runner, self.bus)
        self.settings = SettingsView(paths)
        tabs.addTab(self.dashboard, "Dashboard")
        tabs.addTab(self.servers, "Server")
        tabs.addTab(self.config_editor, "Configurazione")
        tabs.addTab(self.actions, "Azioni")
        tabs.addTab(self.logs, "Log")
        tabs.addTab(self.settings, "Impostazioni")
        self.setCentralWidget(tabs)

        self._build_statusbar()
        self._build_menu()

        self.bus.line.connect(self.logs.append)
        self.runner.phase.connect(self._set_phase)
        self.runner.finished.connect(self._on_finished)
        self.config_editor.config_changed.connect(self._on_config_changed)
        self.servers.config_changed.connect(self._on_config_changed)
        self.settings.changed.connect(self._on_settings_changed)
        self.actions.settings_changed.connect(self._on_settings_changed)

        self.apply_theme(paths.theme)
        self._set_phase("Pronto. OmniMCP-Studio avviato.")
        self.logs.view.setPlainText("")

    # ------------------------------------------------------------- chrome
    def _build_statusbar(self) -> None:
        bar = QStatusBar()
        self.setStatusBar(bar)
        self.phase_label = QLabel("Pronto")
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setMaximumWidth(220)
        self.progress.setVisible(False)
        self.state_label = QLabel("fermo")
        bar.addWidget(self.state_label, 1)
        bar.addPermanentWidget(self.progress)
        bar.addPermanentWidget(self.phase_label)

    def _build_menu(self) -> None:
        menu = self.menuBar().addMenu("&File")
        save_action = QAction("Salva impostazioni", self)
        save_action.triggered.connect(self.paths.save_state)
        menu.addAction(save_action)
        quit_action = QAction("Esci", self)
        quit_action.triggered.connect(self.close)
        menu.addAction(quit_action)

        tools = self.menuBar().addMenu("&Strumenti")
        index_action = QAction("Indicizza", self)
        index_action.triggered.connect(self.runner.run_index)
        tools.addAction(index_action)
        serve_action = QAction("Avvia server", self)
        serve_action.triggered.connect(self.runner.run_serve)
        tools.addAction(serve_action)
        stop_action = QAction("Ferma processo", self)
        stop_action.triggered.connect(self.runner.stop)
        tools.addAction(stop_action)
        tools.addSeparator()
        doctor_action = QAction("Diagnostica", self)
        doctor_action.triggered.connect(self.runner.run_doctor)
        tools.addAction(doctor_action)
        refresh_action = QAction("Aggiorna statistiche", self)
        refresh_action.triggered.connect(self.dashboard.refresh_data)
        tools.addAction(refresh_action)

        help_menu = self.menuBar().addMenu("&Aiuto")
        about = QAction("Informazioni", self)
        about.triggered.connect(self._about)
        help_menu.addAction(about)

    # ------------------------------------------------------------- eventi
    def _set_phase(self, text: str) -> None:
        self.phase_label.setText(text[:120])

    def _on_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        self.progress.setVisible(False)
        self.state_label.setText("fermo")
        if not ok and task:
            QMessageBox.warning(self, task, f"Operazione terminata con errore (codice {code}).\nControlla la tab Log.")

    def _on_config_changed(self) -> None:
        self.dashboard.refresh_data()

    def _on_settings_changed(self) -> None:
        self.apply_theme(self.paths.theme)
        self.logs.view.setFont(self._log_font())
        self.dashboard.refresh_data()

    def _log_font(self):
        font = self.logs.view.font()
        font.setPointSize(self.paths.log_font)
        return font

    def apply_theme(self, theme: str) -> None:
        self.setStyleSheet(STYLE_SHEET_DARK if theme != "light" else STYLE_SHEET_LIGHT)

    def _about(self) -> None:
        QMessageBox.about(
            self,
            "OmniMCP-Studio",
            f"<b>OmniMCP-Studio</b> v{__version__}<br>"
            "Interfaccia di gestione per OmniMCP (router MCP semantico).<br><br>"
            "Derivato da OmniMCP © Ibrahima BA — licenza MIT (vedi NOTICE.md).",
        )

    def closeEvent(self, event) -> None:  # noqa: ANN001
        self.runner.stop()
        self.paths.save_state({"active_tab": self.centralWidget().currentIndex()})
        super().closeEvent(event)


def main() -> int:
    paths = AppPaths().load_state()
    app = QApplication(sys.argv)
    app.setApplicationName("OmniMCP-Studio")
    app.setApplicationVersion(__version__)
    app.setStyle("Fusion")

    from .ui.splash import Splash

    splash = Splash(__version__)
    splash.show()
    app.processEvents()

    steps = (
        lambda: None,
        lambda: None,
        lambda: paths.load_state(),
        lambda: app.setStyleSheet(STYLE_SHEET_DARK if paths.theme != "light" else STYLE_SHEET_LIGHT),
    )

    def open_window() -> None:
        window = MainWindow(paths)
        window.show()
        splash.close()
        # Mantieni un riferimento esplicito: senza, il GC distrugge la finestra e
        # QApplication esce subito (quitOnLastWindowClosed).
        app._studio_splash = splash
        app._studio_window = window

    splash.finished.connect(open_window)
    splash.run_sequence(list(steps))
    return app.exec()