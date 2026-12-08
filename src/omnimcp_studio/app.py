"""Finestra principale e assemblaggio dell'applicazione."""

from __future__ import annotations

import os
import sys

from PySide6.QtCore import QTimer
from PySide6.QtGui import QAction, QGuiApplication
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QStatusBar,
    QSystemTrayIcon,
    QTabWidget,
)

from . import __version__, i18n, theme
from . import icon as icon_module
from .bus import LogBus
from .config import AppPaths
from .runner import Runner
from .ui.config_editor import ConfigEditorView
from .ui.dashboard import DashboardView
from .ui.logs_view import LogsView
from .ui.operations_view import OperationsView
from .ui.servers_view import ServersView
from .ui.settings_view import SettingsView


class MainWindow(QMainWindow):
    def __init__(self, paths: AppPaths) -> None:
        super().__init__()
        self.paths = paths
        self.bus = LogBus()
        self.runner = Runner(paths, self.bus)
        self.tray = None

        self.setWindowTitle("OmniMCP-Studio")
        self.resize(1240, 820)
        self.setMinimumSize(1024, 680)
        QGuiApplication.setApplicationDisplayName("OmniMCP-Studio")

        tabs = QTabWidget()
        tabs.setDocumentMode(True)
        self.tabs = tabs

        self.dashboard = DashboardView(paths, self.runner, self.bus)
        self.servers = ServersView(paths, self.runner)
        self.config_editor = ConfigEditorView(paths)
        self.operations = OperationsView(paths, self.runner, self.bus)
        self.logs = LogsView(self.bus, paths)
        self.settings = SettingsView(paths)

        for view, key in (
            (self.dashboard, "tab.dashboard"),
            (self.servers, "tab.servers"),
            (self.config_editor, "tab.config"),
            (self.operations, "tab.operations"),
            (self.logs, "tab.logs"),
            (self.settings, "tab.settings"),
        ):
            tabs.addTab(view, i18n.tr(key))
        self.tab_keys = [
            "tab.dashboard", "tab.servers", "tab.config",
            "tab.operations", "tab.logs", "tab.settings",
        ]
        self._views = [self.dashboard, self.servers, self.config_editor,
                       self.operations, self.logs, self.settings]
        self.setCentralWidget(tabs)

        self._build_statusbar()
        self._build_menu()
        self._build_tray()

        self.dashboard.quick_action.connect(self._quick_action)
        # LogsView si iscrive da solo al bus: nessuna connessione duplicata qui
        # (evitava di stampare ogni riga due volte).
        self.runner.phase.connect(self._set_phase)
        self.runner.started.connect(self._on_runner_started)
        self.runner.ready.connect(self._on_runner_ready)
        self.runner.finished.connect(self._on_runner_finished)
        self.config_editor.config_changed.connect(self._on_config_changed)
        self.servers.config_changed.connect(self._on_config_changed)
        self.operations.settings_changed.connect(self._on_settings_changed)
        self.settings.changed.connect(self._on_settings_changed)
        self.settings.language_changed.connect(self._on_language_changed)
        self.settings.theme_changed.connect(lambda: theme.apply(QApplication.instance(), self.paths.theme))

        i18n.translator.subscribe(self.retranslate)
        self._refresh_timer = QTimer(self)
        self._refresh_timer.timeout.connect(self._auto_refresh)
        self._apply_refresh_interval()

        self._on_settings_changed()
        # all'avvio nessun processo è in esecuzione: stato "fermo", nessuna barra
        self.state_label.setText(i18n.tr("dash.state.stopped"))
        self.progress.setVisible(False)
        self.dashboard.set_state(running=False, working=False)
        self._set_phase(f"{i18n.tr('app.name')} {__version__}")

    # ------------------------------------------------------------- chrome
    def _build_statusbar(self) -> None:
        bar = QStatusBar()
        self.setStatusBar(bar)
        self.state_label = QLabel(i18n.tr("dash.state.stopped"))
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setMaximumWidth(200)
        self.progress.setVisible(False)
        self.phase_label = QLabel("")
        bar.addWidget(self.state_label)
        bar.addPermanentWidget(self.progress)
        bar.addPermanentWidget(self.phase_label)

    def _build_menu(self) -> None:
        menu_file = self.menuBar().addMenu(i18n.tr("menu.file"))
        menu_file.addAction(i18n.tr("menu.save_settings"), self.paths.save_state)
        menu_file.addSeparator()
        menu_file.addAction(i18n.tr("menu.quit"), self.close)

        menu_tools = self.menuBar().addMenu(i18n.tr("menu.tools"))
        menu_tools.addAction(i18n.tr("menu.index"), self.runner.run_index)
        menu_tools.addAction(i18n.tr("menu.start"), self._start_server)
        menu_tools.addAction(i18n.tr("menu.stop"), self.runner.stop)
        menu_tools.addSeparator()
        menu_tools.addAction(i18n.tr("menu.doctor"), self.runner.run_doctor)
        menu_tools.addAction(i18n.tr("menu.refresh"), self.refresh_all)

        menu_view = self.menuBar().addMenu(i18n.tr("menu.view"))
        self.theme_group = []
        action_light = QAction(i18n.tr("menu.theme.light"), self, checkable=True)
        action_dark = QAction(i18n.tr("menu.theme.dark"), self, checkable=True)
        action_light.setChecked(self.paths.theme != "dark")
        action_dark.setChecked(self.paths.theme == "dark")
        action_light.triggered.connect(lambda: self._select_theme("light"))
        action_dark.triggered.connect(lambda: self._select_theme("dark"))
        self._theme_actions = {"light": action_light, "dark": action_dark}
        theme_menu = menu_view.addMenu(i18n.tr("menu.theme"))
        theme_menu.addActions([action_light, action_dark])

        self._language_actions = {}
        language_menu = menu_view.addMenu(i18n.tr("menu.language"))
        for code in ("it", "en"):
            action = QAction({"it": "Italiano", "en": "English"}[code], self, checkable=True)
            action.setChecked(i18n.translator.language == code)
            action.triggered.connect(lambda _=False, c=code: self._select_language(c))
            self._language_actions[code] = action
            language_menu.addAction(action)

        menu_help = self.menuBar().addMenu(i18n.tr("menu.help"))
        menu_help.addAction(i18n.tr("menu.about"), self._about)

        self._menus = {
            "file": (menu_file, "menu.file"),
            "tools": (menu_tools, "menu.tools"),
            "view": (menu_view, "menu.view"),
            "theme": (theme_menu, "menu.theme"),
            "language": (language_menu, "menu.language"),
            "help": (menu_help, "menu.help"),
        }

    def _build_tray(self) -> None:
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(QApplication.instance().windowIcon())
        self.tray.setToolTip("OmniMCP-Studio")
        self.tray.activated.connect(self._on_tray_activated)

        menu = self.tray.contextMenu()
        if menu is None:
            from PySide6.QtWidgets import QMenu

            menu = QMenu(self)
        self._tray_menu = menu
        menu.clear()
        menu.addAction(i18n.tr("tray.show"), self.show_normal)
        menu.addAction(i18n.tr("tray.hide"), self.hide)
        menu.addSeparator()
        menu.addAction(i18n.tr("tray.quit"), self._quit_from_tray)
        self.tray.setContextMenu(menu)
        self.tray.show()

    def _on_tray_activated(self, reason) -> None:  # noqa: ANN001
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_normal()

    def show_normal(self) -> None:
        self.show()
        self.raise_()
        self.activateWindow()

    def _quit_from_tray(self) -> None:
        self._force_quit = True
        self.close()
        QApplication.instance().quit()

    # ------------------------------------------------------------- azioni
    def _quick_action(self, action: str) -> None:
        if action == "start":
            self._start_server()
        elif action == "stop":
            self.runner.stop()
        elif action == "index":
            self.runner.run_index()
        elif action == "rebuild":
            self.operations.rebuild_index()

    def _start_server(self) -> None:
        if self.runner.running:
            self._set_phase(i18n.tr("run.busy"))
            return
        self.runner.run_serve()

    def _select_theme(self, name: str) -> None:
        self.paths.theme = name
        self.paths.save_state()
        theme.apply(QApplication.instance(), name)
        for key, action in self._theme_actions.items():
            action.setChecked(key == name)

    def _select_language(self, code: str) -> None:
        self.paths.language = code
        self.paths.save_state()
        i18n.translator.set_language(code)
        for key, action in self._language_actions.items():
            action.setChecked(key == code)

    def _on_language_changed(self, code: str) -> None:
        for key, action in self._language_actions.items():
            action.setChecked(key == code)

    def refresh_all(self) -> None:
        self.dashboard.refresh_data()
        self.servers.reload()

    def _apply_refresh_interval(self) -> None:
        self._refresh_timer.stop()
        if self.paths.refresh_seconds > 0:
            self._refresh_timer.start(self.paths.refresh_seconds * 1000)

    def _auto_refresh(self) -> None:
        if self.runner.running:
            return
        self.refresh_all()

    def _set_phase(self, text: str) -> None:
        self.phase_label.setText(text[:120])

    def _on_runner_started(self, task: str, rid: int) -> None:
        self.progress.setVisible(True)
        self.state_label.setText(i18n.tr("dash.state.working"))
        self.dashboard.set_state(running=False, working=True)

    def _on_runner_ready(self, message: str) -> None:
        """Il processo è avviato e operativo: non è più una 'operazione in corso'."""
        self.progress.setVisible(False)
        self.state_label.setText(i18n.tr("dash.state.running"))
        self.dashboard.set_state(running=True, working=False)
        self.operations.set_progress_finished()

    def _on_runner_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        self.progress.setVisible(False)
        self.operations.set_progress_finished()
        if self.runner.running:
            self.state_label.setText(i18n.tr("dash.state.working"))
            self.dashboard.set_state(running=False, working=True)
        else:
            self.state_label.setText(i18n.tr("dash.state.stopped"))
            self.dashboard.set_state(running=False, working=False)
        if not ok:
            self._set_phase(i18n.tr("run.fail").format(code=code))

    def _on_config_changed(self) -> None:
        self.refresh_all()

    def _on_settings_changed(self) -> None:
        self._apply_refresh_interval()
        self.operations.refresh_settings()
        self.refresh_all()

    def _about(self) -> None:
        QMessageBox.about(self, i18n.tr("about.title"), i18n.tr("about.body").format(version=__version__))

    def retranslate(self) -> None:
        for index, key in enumerate(self.tab_keys):
            self.tabs.setTabText(index, i18n.tr(key))
        for menu, key in self._menus.values():
            menu.setTitle(i18n.tr(key))
        for view in self._views:
            view.retranslate()
        self.state_label.setText(i18n.tr("dash.state.stopped") if not self.runner.running
                                 else i18n.tr("dash.state.working"))
        if self.tray is not None and self._tray_menu is not None:
            self._tray_menu.clear()
            self._tray_menu.addAction(i18n.tr("tray.show"), self.show_normal)
            self._tray_menu.addAction(i18n.tr("tray.hide"), self.hide)
            self._tray_menu.addSeparator()
            self._tray_menu.addAction(i18n.tr("tray.quit"), self._quit_from_tray)
        self._set_phase(f"{i18n.tr('app.name')} {__version__}")

    # ------------------------------------------------------------- chiusura
    def closeEvent(self, event) -> None:  # noqa: ANN001
        if getattr(self, "_force_quit", False):
            self._shutdown_and_accept(event)
            return

        if self.paths.close_to_tray and self.tray is not None:
            event.ignore()
            self.hide()
            self.tray.showMessage(
                "OmniMCP-Studio",
                i18n.tr("tray.minimized"),
                QSystemTrayIcon.MessageIcon.Information,
                3000,
            )
            return

        dialog = QMessageBox(self)
        dialog.setWindowTitle(i18n.tr("close.title"))
        dialog.setText(i18n.tr("close.question"))
        dialog.setIcon(QMessageBox.Icon.Question)

        checkbox = QCheckBox(i18n.tr("close.remember"))
        dialog.setCheckBox(checkbox)

        exit_button = dialog.addButton(i18n.tr("close.exit"), QMessageBox.ButtonRole.YesRole)
        tray_button = (
            dialog.addButton(i18n.tr("close.tray"), QMessageBox.ButtonRole.AcceptRole)
            if self.tray is not None else None
        )
        cancel_button = dialog.addButton(i18n.tr("close.cancel"), QMessageBox.ButtonRole.RejectRole)
        dialog.setDefaultButton(cancel_button)
        dialog.exec()

        clicked = dialog.clickedButton()
        if clicked is exit_button:
            if checkbox.isChecked():
                self.paths.close_to_tray = True
                self.paths.save_state()
            self._shutdown_and_accept(event)
        elif tray_button is not None and clicked is tray_button:
            event.ignore()
            self.hide()
            if self.tray is not None:
                self.tray.showMessage(
                    "OmniMCP-Studio", i18n.tr("tray.minimized"),
                    QSystemTrayIcon.MessageIcon.Information, 3000,
                )
        else:
            event.ignore()

    def _shutdown_and_accept(self, event) -> None:
        self.runner.stop()
        self._refresh_timer.stop()
        self.paths.save_state({"active_tab": self.tabs.currentIndex()})
        event.accept()


def main() -> int:
    paths = AppPaths().load_state()
    i18n.translator.set_language(paths.language)

    app = QApplication(sys.argv)
    app.setApplicationName("OmniMCP-Studio")
    app.setApplicationVersion(__version__)

    app_icon = icon_module.app_icon()
    app.setWindowIcon(app_icon)

    theme.apply(app, paths.theme)

    from .ui.splash import Splash

    splash = Splash(__version__)
    splash.setPixmap(icon_module.draw_pixmap(256))
    splash.show()
    app.processEvents()

    def open_window() -> None:
        window = MainWindow(paths)
        window.show()
        splash.close()
        app._studio_splash = splash
        app._studio_window = window
        if window.tray is not None:
            window.tray.showMessage("OmniMCP-Studio", i18n.tr("tray.started"),
                                    QSystemTrayIcon.MessageIcon.Information, 2500)

    splash.finished.connect(open_window)
    splash.run_sequence([
        lambda: None,
        lambda: paths.load_state(),
        lambda: icon_module.save_resources(),
        lambda: None,
    ])
    code = app.exec()
    # Alcune dipendenze (pyzmq/tornado) lasciano thread non-daemon: garantiamo la chiusura
    # del processo. Lo stato è già salvato in closeEvent.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(code)