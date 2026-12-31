"""Finestra principale e assemblaggio dell'applicazione."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QGuiApplication
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QProgressBar,
    QStatusBar,
    QSystemTrayIcon,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from . import __engine_url__, __repo_url__, __site_url__, __upstream_url__, __version__, i18n, theme
from . import icon as icon_module
from .bus import LogBus
from .config import AppPaths
from .firstrun import check_prerequisites, needs_setup, report
from .monitor import StatusPoller, client_config_snippets, display_urls, read_local_usage_stats
from .runner import Runner
from .updater import UpdateChecker, UpdateInfo, launch_staged_update
from .ui.config_editor import ConfigEditorView
from .ui.dashboard import DashboardView
from .ui.first_run import PrereqPage, SetupWizard
from .ui.logs_view import LogsView
from .ui.operations_view import OperationsView
from .ui.servers_view import ServersView
from .ui.settings_view import SettingsView
from .ui.shell import ToastHost, TopBar

#: Chiavi i18n delle voci di navigazione della top bar (max 5-6).
NAV_KEYS = [
    "shell.nav.dashboard", "shell.nav.servers", "shell.nav.config",
    "shell.nav.operations", "shell.nav.logs", "shell.nav.settings",
]


class MainWindow(QMainWindow):
    def __init__(self, paths: AppPaths) -> None:
        super().__init__()
        self.paths = paths
        self.bus = LogBus()
        self.runner = Runner(paths, self.bus)
        self.tray = None
        self._tray_menu = None
        self._pending_ids: set[int] = set()
        self._external_online = False
        self._last_stats: dict | None = read_local_usage_stats(paths)
        self._last_probe: dict | None = None
        self._poller = StatusPoller(paths, interval_seconds=5, parent=self)
        self._updater = UpdateChecker(__version__, parent=self)
        self._updater.checked.connect(self._on_update_checked)
        self._updater.failed.connect(self._on_update_failed)
        self._updater.downloaded.connect(self._on_update_downloaded)
        self._updater.download_failed.connect(self._on_update_download_failed)

        self.setWindowTitle("OmniMCP-Studio")
        self.resize(1240, 820)
        # larghezza minima sotto i 1024px: le viste passano a colonna singola
        self.setMinimumSize(880, 640)
        QGuiApplication.setApplicationDisplayName("OmniMCP-Studio")

        tabs = QTabWidget()
        tabs.setDocumentMode(True)
        # la navigazione è affidata alla top bar: la tab bar nativa resta nascosta
        tabs.tabBar().setVisible(False)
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

        # --- shell: top bar 48px + contenuto + notifiche in overlay ---
        self.topbar = TopBar(NAV_KEYS, __version__)
        self.topbar.nav_selected.connect(tabs.setCurrentIndex)
        self.topbar.theme_toggled.connect(self._toggle_theme)
        self.topbar.language_toggled.connect(self._toggle_language)
        self.topbar.menu_requested.connect(self._popup_menu)
        self.topbar.repo_requested.connect(lambda: QDesktopServices.openUrl(QUrl(__repo_url__)))
        self.topbar.help_requested.connect(self._show_quick_guide)
        tabs.currentChanged.connect(self.topbar.set_active)

        shell = QWidget()
        shell_layout = QVBoxLayout(shell)
        shell_layout.setContentsMargins(0, 0, 0, 0)
        shell_layout.setSpacing(0)
        shell_layout.addWidget(self.topbar)
        shell_layout.addWidget(tabs, 1)
        self.setCentralWidget(shell)

        self.toast_host = ToastHost(shell)
        self.topbar.set_active(tabs.currentIndex())
        self.topbar.set_theme(self.paths.theme)
        self.topbar.set_language(self.paths.language)
        self._refresh_telemetry()

        self._build_statusbar()
        self._build_menu()
        self._build_tray()

        self.dashboard.quick_action.connect(self._quick_action)
        self._poller.snapshot_ready.connect(self._on_status_snapshot)
        # LogsView si iscrive da solo al bus: nessuna connessione duplicata qui
        # (evitava di stampare ogni riga due volte).
        self.bus.request_added.connect(self._on_request_added)
        self.bus.request_updated.connect(self._on_request_updated)
        self.runner.phase.connect(self._set_phase)
        self.runner.started.connect(self._on_runner_started)
        self.runner.ready.connect(self._on_runner_ready)
        self.runner.finished.connect(self._on_runner_finished)
        self.config_editor.config_changed.connect(self._on_config_saved)
        self.servers.config_changed.connect(self._on_config_changed)
        self.operations.settings_changed.connect(self._on_settings_changed)
        self.settings.changed.connect(self._on_settings_saved)
        self.settings.language_changed.connect(self._on_language_changed)
        self.settings.theme_changed.connect(self._apply_theme)
        self.settings.local_install.connect(self._on_local_install)
        self.settings.local_apply.connect(self._on_local_apply)
        self.settings.local_serve.connect(self._on_local_serve)
        self.settings.local_stop.connect(self.runner.stop)
        self.settings.test_connection_requested.connect(self._test_connection_now)
        self.settings.check_updates_requested.connect(self._check_updates)

        i18n.translator.subscribe(self.retranslate)
        self._refresh_timer = QTimer(self)
        self._refresh_timer.timeout.connect(self._auto_refresh)
        self._apply_refresh_interval()

        self._on_settings_changed()
        if self._last_stats:
            self.dashboard.apply_stats_snapshot(self._last_stats, source="disk")
            self.servers.apply_stats_snapshot(self._last_stats)
        # all'avvio nessun processo è in esecuzione: stato "fermo", nessuna barra
        self.state_label.setText(i18n.tr("dash.state.stopped"))
        self.progress.setVisible(False)
        self.dashboard.set_state(running=False, working=False)
        self._update_tray_state()
        self._set_queue(0)
        self._set_job_state("idle")
        self._set_phase(f"{i18n.tr('app.name')} {__version__}")
        # probe immediato per rilevare se il server è già attivo in rete/esterno
        QTimer.singleShot(300, self._poller.check_now)

    # ------------------------------------------------------------- chrome
    def _build_statusbar(self) -> None:
        """Footer 28px: build, stato servizio, coda e stato del job."""
        bar = QStatusBar()
        bar.setFixedHeight(theme.metric("footer_h"))
        self.setStatusBar(bar)

        self.build_label = QLabel(build_stamp())
        self.build_label.setObjectName("monoMuted")
        bar.addWidget(self.build_label)

        self.state_label = QLabel(i18n.tr("dash.state.stopped"))
        self.state_label.setObjectName("mono")
        bar.addWidget(self.state_label)

        self.queue_label = QLabel()
        self.queue_label.setObjectName("monoMuted")
        bar.addWidget(self.queue_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setMaximumWidth(200)
        self.progress.setVisible(False)
        self.phase_label = QLabel("")
        self.phase_label.setFont(theme.mono_font(9))
        self.job_label = QLabel("")
        self.job_label.setObjectName("monoMuted")
        bar.addPermanentWidget(self.job_label)
        bar.addPermanentWidget(self.progress)
        bar.addPermanentWidget(self.phase_label)

    def _build_menu(self) -> None:
        self._menu_actions: list[tuple[QAction, str]] = []

        def add(menu: QMenu, key: str, slot) -> QAction:
            action = menu.addAction(i18n.tr(key), slot)
            self._menu_actions.append((action, key))
            return action

        menu_file = self.menuBar().addMenu(i18n.tr("menu.file"))
        add(menu_file, "menu.save_settings", self.paths.save_state)
        menu_file.addSeparator()
        add(menu_file, "menu.quit", self.close)

        menu_tools = self.menuBar().addMenu(i18n.tr("menu.tools"))
        add(menu_tools, "menu.index", self.runner.run_index)
        add(menu_tools, "menu.start", self._start_server)
        add(menu_tools, "menu.stop", self.runner.stop)
        menu_tools.addSeparator()
        add(menu_tools, "menu.doctor", self.runner.run_doctor)
        add(menu_tools, "menu.refresh", self.refresh_all)

        menu_view = self.menuBar().addMenu(i18n.tr("menu.view"))
        self.theme_group = []
        action_light = QAction(i18n.tr("menu.theme.light"), self, checkable=True)
        action_dark = QAction(i18n.tr("menu.theme.dark"), self, checkable=True)
        action_light.setChecked(self.paths.theme != "dark")
        action_dark.setChecked(self.paths.theme == "dark")
        action_light.triggered.connect(lambda: self._select_theme("light"))
        action_dark.triggered.connect(lambda: self._select_theme("dark"))
        self._theme_actions = {"light": action_light, "dark": action_dark}
        self._menu_actions.extend([
            (action_light, "menu.theme.light"),
            (action_dark, "menu.theme.dark"),
        ])
        theme_menu = menu_view.addMenu(i18n.tr("menu.theme"))
        theme_menu.addActions([action_light, action_dark])

        self._language_actions = {}
        language_menu = menu_view.addMenu(i18n.tr("menu.language"))
        for code in ("it", "en"):
            action = QAction(i18n.tr(f"set.lang.{code}"), self, checkable=True)
            action.setChecked(i18n.translator.language == code)
            action.triggered.connect(lambda _=False, c=code: self._select_language(c))
            self._language_actions[code] = action
            self._menu_actions.append((action, f"set.lang.{code}"))
            language_menu.addAction(action)

        menu_help = self.menuBar().addMenu(i18n.tr("menu.help"))
        add(menu_help, "menu.docs", lambda: QDesktopServices.openUrl(QUrl(__site_url__)))
        add(menu_help, "menu.repo", lambda: QDesktopServices.openUrl(QUrl(__repo_url__)))
        add(menu_help, "menu.releases", lambda: QDesktopServices.openUrl(QUrl(f"{__repo_url__}/releases")))
        add(menu_help, "menu.engine", lambda: QDesktopServices.openUrl(QUrl(__engine_url__)))
        menu_help.addSeparator()
        add(menu_help, "menu.check_updates", self._check_updates)
        menu_help.addSeparator()
        add(menu_help, "menu.about", self._about)

        self._menus = {
            "file": (menu_file, "menu.file"),
            "tools": (menu_tools, "menu.tools"),
            "view": (menu_view, "menu.view"),
            "theme": (theme_menu, "menu.theme"),
            "language": (language_menu, "menu.language"),
            "help": (menu_help, "menu.help"),
        }
        # la barra dei menu nativa occuperebbe una riga extra: il design system
        # prevede una sola top bar 48px, che apre il menu su richiesta.
        self.menuBar().setVisible(False)

    def _build_tray(self) -> None:
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(icon_module.status_icon("stopped"))
        self.tray.setToolTip("OmniMCP-Studio")
        self.tray.activated.connect(self._on_tray_activated)

        menu = self.tray.contextMenu()
        if menu is None:
            menu = QMenu(self)
        self._tray_menu = menu
        self._rebuild_tray_menu()
        self.tray.setContextMenu(menu)
        self.tray.show()

    def _rebuild_tray_menu(self) -> None:
        if self.tray is None or self._tray_menu is None:
            return
        menu = self._tray_menu
        menu.clear()
        running = self.runner.running
        status_key = self._current_status_key()
        header = menu.addAction(f"OmniMCP-Studio — {i18n.tr(status_key)}")
        header.setEnabled(False)
        menu.addSeparator()
        menu.addAction(i18n.tr("tray.show"), self.show_normal)
        menu.addAction(i18n.tr("tray.hide"), self.hide)
        menu.addSeparator()
        act_start = menu.addAction(i18n.tr("act.start_server"), self._start_server)
        act_start.setEnabled(not running and not self._external_online and self.paths.omnimcp_exe.exists())
        act_stop = menu.addAction(i18n.tr("act.stop"), self.runner.stop)
        act_stop.setEnabled(running)
        act_restart = menu.addAction(i18n.tr("act.restart"), self._restart_server)
        act_restart.setEnabled(running)
        if self.paths.transport == "http":
            menu.addAction(i18n.tr("net.copy_url"), self._copy_endpoint_url)
        menu.addSeparator()
        menu.addAction(i18n.tr("tray.quit"), self._quit_from_tray)

    def _current_status_key(self) -> str:
        if self.runner.running and self.runner.server_ready:
            return "dash.state.running"
        if self.runner.running:
            return "dash.state.working"
        if self._external_online:
            return "dash.state.external"
        return "dash.state.stopped"

    def _update_tray_state(self) -> None:
        if self.tray is None:
            return
        if self.runner.running and self.runner.server_ready:
            icon_key = "running"
        elif self.runner.running:
            icon_key = "working"
        elif self._external_online:
            icon_key = "external"
        else:
            icon_key = "stopped"
        self.tray.setIcon(icon_module.status_icon(icon_key))
        endpoint = self.paths.endpoint_label()
        self.tray.setToolTip(f"OmniMCP-Studio — {i18n.tr(self._current_status_key())}\n{endpoint}")
        self._rebuild_tray_menu()

    def _on_tray_activated(self, reason) -> None:  # noqa: ANN001
        # Handle single click only: DoubleClick also emits Trigger and would fire twice.
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.isVisible() and not self.isMinimized():
                self.activateWindow()
                self.raise_()
            else:
                self.show_normal()

    def show_normal(self) -> None:
        self.show()
        self.setWindowState(self.windowState() & ~Qt.WindowState.WindowMinimized)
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
        elif action == "restart":
            self._restart_server()
        elif action == "index":
            self.runner.run_index()
        elif action == "rebuild":
            self.operations.rebuild_index()
        elif action == "copy_url":
            self._copy_endpoint_url()
        elif action == "connect_guide":
            self._show_connect_guide()
        elif action == "open_logs":
            self.tabs.setCurrentWidget(self.logs)
        elif action == "open_servers":
            self.tabs.setCurrentWidget(self.servers)
        elif action == "open_settings":
            self.tabs.setCurrentWidget(self.settings)

    def _start_server(self) -> None:
        if self.runner.running:
            self._set_phase(i18n.tr("run.busy"))
            return
        if self._external_online:
            message = i18n.tr("net.already_running").format(url=self.paths.endpoint_label())
            self._notify(message, "warn")
            self._set_phase(message)
            return
        self.runner.run_serve()

    def _restart_server(self) -> None:
        if not self.runner.running:
            self._start_server()
            return
        self.runner.restart_serve()

    def _copy_endpoint_url(self) -> None:
        urls = display_urls(self.paths.host, self.paths.port, self.paths.transport)
        target = urls["lan_url"] if (urls["is_network"] and urls["lan_url"]) else urls["local_url"]
        QApplication.clipboard().setText(target)
        self._notify(i18n.tr("net.copied").format(url=target), "success")

    def _show_connect_guide(self) -> None:
        """Simple, clear dialog showing how to connect MCP clients (local or LAN)."""
        from PySide6.QtWidgets import QPlainTextEdit, QPushButton, QHBoxLayout

        urls = display_urls(self.paths.host, self.paths.port, self.paths.transport)
        auth_token = self.paths.auth_token()
        dlg = QDialog(self)
        dlg.setWindowTitle(i18n.tr("net.guide.title"))
        dlg.setMinimumSize(620, 480)
        layout = QVBoxLayout(dlg)
        layout.setSpacing(10)

        intro = QLabel(i18n.tr("net.guide.intro"))
        intro.setWordWrap(True)
        layout.addWidget(intro)

        url_box = QLabel(
            f"<b>{i18n.tr('net.local_url')}:</b> <code>{urls['local_url']}</code>"
            + (f"<br><b>{i18n.tr('net.lan_url')}:</b> <code>{urls['lan_url']}</code>" if urls.get("lan_url") else "")
            + (f"<br><b>Health:</b> <code>{urls['health_url']}</code>" if urls.get("health_url") else "")
        )
        url_box.setWordWrap(True)
        url_box.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(url_box)

        if urls.get("is_network") and not auth_token:
            warn = QLabel(i18n.tr("net.guide.auth_warn"))
            warn.setWordWrap(True)
            warn.setStyleSheet(f"color: {theme.token('warn')};")
            layout.addWidget(warn)

        use_url = urls["lan_url"] if (urls.get("is_network") and urls.get("lan_url")) else urls["local_url"]
        snippets = client_config_snippets(use_url, auth_token=auth_token)
        tabs = QTabWidget()
        for label, key in (("OpenCode", "opencode"), ("Claude / Cursor / JSON", "generic"), ("Health / Stats (curl)", "curl")):
            page = QWidget()
            pl = QVBoxLayout(page)
            ed = QPlainTextEdit(snippets[key])
            ed.setReadOnly(True)
            ed.setFont(theme.mono_font(9))
            pl.addWidget(ed)
            copy_btn = QPushButton(i18n.tr("editor.copy"))
            copy_btn.clicked.connect(lambda _=False, t=snippets[key]: (
                QApplication.clipboard().setText(t),
                self._notify(i18n.tr("editor.copied"), "success"),
            ))
            pl.addWidget(copy_btn)
            tabs.addTab(page, label)
        layout.addWidget(tabs, 1)

        close_row = QHBoxLayout()
        close_row.addStretch(1)
        close_btn = QPushButton(i18n.tr("net.guide.close"))
        close_btn.setObjectName("primary")
        close_btn.clicked.connect(dlg.accept)
        close_row.addWidget(close_btn)
        layout.addLayout(close_row)
        dlg.exec()

    def _test_connection_now(self) -> None:
        self._poller.check_now()
        self._notify(i18n.tr("net.testing"), "info")

    def _on_status_snapshot(self, probe: dict) -> None:
        self._last_probe = probe
        reachable = bool(probe.get("reachable"))
        was_external = self._external_online
        self._external_online = reachable and not self.runner.running

        stats_data = probe.get("stats")
        if reachable and isinstance(stats_data, dict):
            self._last_stats = stats_data
            source = "live" if self.runner.running else "external"
            self.dashboard.apply_stats_snapshot(stats_data, source=source)
            self.servers.apply_stats_snapshot(stats_data)
        elif not self.runner.running:
            local_stats = read_local_usage_stats(self.paths)
            if local_stats is not None:
                self._last_stats = local_stats
                self.dashboard.apply_stats_snapshot(local_stats, source="disk")
                self.servers.apply_stats_snapshot(local_stats)

        self.settings.set_connection_status(probe)

        if not self.runner.running:
            if self._external_online:
                self.state_label.setText(i18n.tr("dash.state.external"))
                self.dashboard.set_state(running=True, working=False, external=True)
                self._set_job_state("ready")
            elif was_external:
                self.state_label.setText(i18n.tr("dash.state.stopped"))
                self.dashboard.set_state(running=False, working=False, external=False)
                self._set_job_state("idle")
        self._update_tray_state()

    def _popup_menu(self) -> None:
        """Apre il menu dell'applicazione sotto il pulsante della top bar."""
        button = self.topbar.menu_button
        menu = QMenu(self)
        for action in self.menuBar().actions():
            menu.addAction(action)
        self._menu_popup = menu
        menu.popup(button.mapToGlobal(button.rect().bottomLeft()))
    def _select_theme(self, name: str) -> None:
        self.paths.theme = name
        self.paths.save_state()
        self._apply_theme()

    def _select_language(self, code: str) -> None:
        self.paths.language = code
        self.paths.save_state()
        i18n.translator.set_language(code)
        for key, action in self._language_actions.items():
            action.setChecked(key == code)
        self.topbar.set_language(code)

    def _toggle_theme(self) -> None:
        """Toggle rapido tema chiaro/scuro dalla top bar."""
        self._select_theme("dark" if theme.current_theme() == "light" else "light")

    def _toggle_language(self) -> None:
        """Toggle rapido lingua IT/EN dalla top bar."""
        self._select_language("en" if i18n.translator.language == "it" else "it")

    def _on_language_changed(self, code: str) -> None:
        for key, action in self._language_actions.items():
            action.setChecked(key == code)
        self.topbar.set_language(code)

    def refresh_all(self) -> None:
        self.dashboard.refresh_data()
        self.servers.reload()
        self._refresh_telemetry()

    def _refresh_telemetry(self) -> None:
        """Telemetria compatta nella top bar (endpoint attivo + badge rete)."""
        urls = display_urls(self.paths.host, self.paths.port, self.paths.transport)
        if urls["transport"] == "http" and urls["is_network"]:
            label = f"LAN {urls['lan_url'] or self.paths.endpoint_label(with_scheme=False)}"
        else:
            label = self.paths.endpoint_label(with_scheme=False)
        self.topbar.set_telemetry(label)

    def _apply_theme(self) -> None:
        """Applica il tema scelto e allinea i toggle e i componenti."""
        theme.apply(QApplication.instance(), self.paths.theme)
        for key, action in self._theme_actions.items():
            action.setChecked(key == self.paths.theme)
        self.topbar.set_theme(self.paths.theme)
        self.dashboard.refresh_theme()
        self.config_editor.refresh_theme()
        self.logs.rebuild()

    def _set_job_state(self, state: str) -> None:
        """Aggiorna lo stato sintetico del job nel footer."""
        self.job_label.setText(f"{i18n.tr('shell.footer.job')}: {i18n.tr(f'shell.footer.{state}')}")

    def _set_queue(self, count: int) -> None:
        """Aggiorna il contatore della coda nel footer."""
        self.queue_label.setText(f"{i18n.tr('shell.footer.queue')}: {count}")

    def _notify(self, text: str, kind: str = "info") -> None:
        """Mostra una notifica (toast) in basso a destra."""
        self.toast_host.notify(text, kind)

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
        self._set_job_state("busy")
        self._update_tray_state()

    def _on_runner_ready(self, message: str) -> None:
        """Il processo è avviato e operativo: non è più una 'operazione in corso'."""
        self.progress.setVisible(False)
        self.state_label.setText(i18n.tr("dash.state.running"))
        self.dashboard.set_state(running=True, working=False)
        self.operations.set_progress_finished()
        self._set_job_state("ready")
        self._update_tray_state()
        QTimer.singleShot(500, self._poller.check_now)

    def _on_runner_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        self.progress.setVisible(False)
        self.operations.set_progress_finished()
        kind = self.runner.task_kind
        if self.runner.running:
            self.state_label.setText(i18n.tr("dash.state.working"))
            self.dashboard.set_state(running=False, working=True)
            self._set_job_state("busy")
        elif self._external_online:
            self.state_label.setText(i18n.tr("dash.state.external"))
            self.dashboard.set_state(running=True, working=False, external=True)
            self._set_job_state("ready")
        else:
            self.state_label.setText(i18n.tr("dash.state.stopped"))
            self.dashboard.set_state(running=False, working=False)
            self._set_job_state("idle")
        if not ok:
            message = i18n.tr("run.fail").format(code=code)
            self._set_phase(message)
            self._notify(message, "danger")
        else:
            self._set_job_state("ready" if (self.runner.running or self._external_online) else "idle")
            self._notify(i18n.tr("run.ok"), "success")
        self.settings._update_local_guards()
        if kind in ("local_install", "local_serve", "local_config") and not self.runner.running:
            self.settings.set_local_status(i18n.tr("set.local.stopped"), "neutral", "set.local.stopped")
        self._update_tray_state()
        if kind in ("server", "index"):
            QTimer.singleShot(400, self._poller.check_now)

    def _on_config_changed(self) -> None:
        self.refresh_all()

    def _on_config_saved(self) -> None:
        self.refresh_all()
        self._notify(i18n.tr("cfg.saved"), "success")

    def _on_request_added(self, rid: int) -> None:
        """Contatore coda del footer: operazioni in attesa di completamento."""
        self._pending_ids.add(rid)
        self._set_queue(len(self._pending_ids))

    def _on_request_updated(self, rid: int, state: str, detail: str) -> None:
        self._pending_ids.discard(rid)
        self._set_queue(len(self._pending_ids))

    def _on_settings_changed(self) -> None:
        self._apply_refresh_interval()
        self.operations.refresh_settings()
        self.dashboard.refresh_settings()
        self.refresh_all()
        self._update_tray_state()
        QTimer.singleShot(250, self._poller.check_now)

    def _on_settings_saved(self) -> None:
        self._on_settings_changed()
        self._notify(i18n.tr("set.saved"), "success")

    def _on_local_install(self, tier: str, device: str, engine: str) -> None:
        self.settings.set_local_status(i18n.tr("run.running"), "warn", "run.running")
        self.runner.run_local_install(tier, device, engine)

    def _on_local_serve(self, tier: str, device: str, engine: str) -> None:
        self.settings.set_local_status(i18n.tr("set.local.running"), "success", "set.local.running")
        self.runner.run_local_serve(tier, device, engine)

    def _on_local_apply(self, tier: str, device: str, engine: str) -> None:
        self.settings.set_local_status(i18n.tr("set.local.ready"), "info", "set.local.ready")
        self.runner.run_local_apply_env(tier, device, engine)

    def _check_updates(self) -> None:
        if self._updater.check_async():
            self._notify(i18n.tr("upd.checking"), "info")

    def _on_update_checked(self, info: UpdateInfo) -> None:
        if info.update_available:
            box = QMessageBox(self)
            box.setIcon(QMessageBox.Icon.Information)
            box.setWindowTitle(i18n.tr("upd.title"))
            box.setTextFormat(Qt.TextFormat.RichText)
            box.setText(i18n.tr("upd.available").format(latest=info.latest, current=info.current))
            if info.notes_summary:
                box.setInformativeText(info.notes_summary)
            install_btn = None
            if getattr(sys, "frozen", False) and info.has_package_asset:
                install_btn = box.addButton(i18n.tr("upd.download_install"), QMessageBox.ButtonRole.AcceptRole)
            open_btn = box.addButton(i18n.tr("upd.open_release"), QMessageBox.ButtonRole.ActionRole)
            box.addButton(QMessageBox.StandardButton.Close)
            box.exec()
            clicked = box.clickedButton()
            if install_btn is not None and clicked is install_btn:
                updates_dir = self.paths.state_file.parent / "updates"
                if self._updater.download_async(info, updates_dir):
                    self._notify(i18n.tr("upd.downloading"), "info")
            elif clicked is open_btn:
                QDesktopServices.openUrl(QUrl(info.url))
        else:
            QMessageBox.information(
                self,
                i18n.tr("upd.title"),
                i18n.tr("upd.up_to_date").format(current=info.current),
            )

    def _on_update_downloaded(self, package_path: str) -> None:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(i18n.tr("upd.title"))
        box.setText(i18n.tr("upd.ready_restart").format(path=package_path))
        yes_btn = box.addButton(i18n.tr("upd.download_install"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(QMessageBox.StandardButton.Cancel)
        box.exec()
        if box.clickedButton() is yes_btn:
            launch_staged_update(Path(package_path), Path(sys.executable).parent, Path(sys.executable))
            self._force_quit = True
            self.close()

    def _on_update_download_failed(self, error: str) -> None:
        QMessageBox.warning(
            self,
            i18n.tr("upd.title"),
            i18n.tr("upd.download_failed").format(error=error[:240]),
        )

    def _on_update_failed(self, error: str) -> None:
        QMessageBox.warning(
            self,
            i18n.tr("upd.title"),
            i18n.tr("upd.error").format(error=error[:200]),
        )

    def _show_quick_guide(self) -> None:
        box = QMessageBox(self)
        box.setWindowTitle(i18n.tr("guide.title"))
        box.setIcon(QMessageBox.Icon.Information)
        box.setTextFormat(Qt.TextFormat.RichText)
        box.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        box.setText(
            i18n.tr("guide.body").format(
                version=__version__,
                site=__site_url__,
                repo=__repo_url__,
                engine=__engine_url__,
                upstream=__upstream_url__,
            )
        )
        docs_btn = box.addButton(i18n.tr("guide.docs"), QMessageBox.ButtonRole.ActionRole)
        repo_btn = box.addButton(i18n.tr("guide.repo"), QMessageBox.ButtonRole.ActionRole)
        upd_btn = box.addButton(i18n.tr("guide.updates"), QMessageBox.ButtonRole.ActionRole)
        about_btn = box.addButton(i18n.tr("guide.about"), QMessageBox.ButtonRole.ActionRole)
        box.addButton(QMessageBox.StandardButton.Close)
        box.exec()
        clicked = box.clickedButton()
        if clicked is docs_btn:
            QDesktopServices.openUrl(QUrl(__site_url__))
        elif clicked is repo_btn:
            QDesktopServices.openUrl(QUrl(__repo_url__))
        elif clicked is upd_btn:
            self._check_updates()
        elif clicked is about_btn:
            self._about()

    def _about(self) -> None:
        body = (
            f"{i18n.tr('about.body').format(version=__version__, site=__site_url__, repo=__repo_url__, engine=__engine_url__, upstream=__upstream_url__)}"
            f"<br><br><small>{build_stamp()}</small>"
        )
        box = QMessageBox(self)
        box.setWindowTitle(i18n.tr("about.title"))
        box.setIcon(QMessageBox.Icon.Information)
        box.setTextFormat(Qt.TextFormat.RichText)
        box.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        box.setText(body)
        box.exec()

    def retranslate(self) -> None:
        for index, key in enumerate(self.tab_keys):
            self.tabs.setTabText(index, i18n.tr(key))
        for menu, key in self._menus.values():
            menu.setTitle(i18n.tr(key))
        for action, key in self._menu_actions:
            action.setText(i18n.tr(key))
        for view in self._views:
            view.retranslate()
        self.topbar.retranslate()
        self.topbar.set_theme(self.paths.theme)
        self.topbar.set_language(i18n.translator.language)
        self.toast_host.retranslate()
        self.build_label.setText(build_stamp())
        if not self.runner.running:
            self.state_label.setText(i18n.tr("dash.state.stopped"))
            self._set_job_state("idle")
        elif self.runner.server_ready:
            self.state_label.setText(i18n.tr("dash.state.running"))
            self._set_job_state("ready")
        else:
            self.state_label.setText(i18n.tr("dash.state.working"))
            self._set_job_state("busy")
        self._set_queue(len(self._pending_ids))
        self._update_tray_state()
        self._set_phase(f"{i18n.tr('app.name')} {__version__}")

    # ------------------------------------------------------------- chiusura
    def closeEvent(self, event) -> None:  # noqa: ANN001
        if getattr(self, "_force_quit", False):
            self._shutdown_and_accept(event)
            return

        behavior = getattr(self.paths, "close_behavior", "ask")
        if behavior == "exit":
            self._shutdown_and_accept(event)
            return
        if (behavior == "tray" or self.paths.close_to_tray) and self.tray is not None:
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
                self.paths.close_behavior = "exit"
                self.paths.close_to_tray = False
                self.paths.save_state()
            self._shutdown_and_accept(event)
        elif tray_button is not None and clicked is tray_button:
            if checkbox.isChecked():
                self.paths.close_behavior = "tray"
                self.paths.close_to_tray = True
                self.paths.save_state()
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
        unsaved = self.config_editor.has_unsaved_changes()
        if unsaved:
            ans = QMessageBox.question(
                self,
                i18n.tr("close.title"),
                i18n.tr("cfg.unsaved.exit").format(files=", ".join(unsaved)),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if ans != QMessageBox.StandardButton.Yes:
                self._force_quit = False
                event.ignore()
                return
        self._poller.stop()
        self.runner.stop()
        self._refresh_timer.stop()
        self.paths.save_state({"active_tab": self.tabs.currentIndex()})
        app = QApplication.instance()
        server = getattr(app, "_studio_single_server", None)
        if server is not None:
            server.close()
            QLocalServer.removeServer(SINGLE_INSTANCE_NAME)
        event.accept()


SINGLE_INSTANCE_NAME = "OmniMCP-Studio-SingleInstance"


def _signal_existing_instance() -> bool:
    """If another OmniMCP-Studio instance is running, ask it to show its window and return True."""
    sock = QLocalSocket()
    sock.connectToServer(SINGLE_INSTANCE_NAME)
    if not sock.waitForConnected(250):
        return False
    sock.write(b"show\n")
    sock.waitForBytesWritten(250)
    sock.disconnectFromServer()
    return True


def _start_single_instance_server(app: QApplication) -> QLocalServer | None:
    """Listen for wake signals from secondary launches (handles hidden-in-tray restore)."""
    QLocalServer.removeServer(SINGLE_INSTANCE_NAME)
    server = QLocalServer(app)
    if not server.listen(SINGLE_INSTANCE_NAME):
        return None

    def on_new_connection() -> None:
        conn = server.nextPendingConnection()
        if conn is None:
            return
        conn.waitForReadyRead(100)
        conn.readAll()
        conn.disconnectFromServer()
        win = getattr(app, "_studio_window", None)
        if win is not None:
            win.show_normal()

    server.newConnection.connect(on_new_connection)
    app._studio_single_server = server
    return server


def build_stamp() -> str:
    """Identificativo della build in esecuzione (sorgente o eseguibile) + data.

    È il massimo tra le date di modifica dei file del pacchetto (o la data
    dell'eseguibile), così riflette davvero il codice caricato: serve a capire a
    colpo d'occhio se l'interfaccia che si sta guardando corrisponde al sorgente
    attuale — modificare il sorgente non cambia un processo già avviato.
    """
    import datetime

    import omnimcp_studio as package

    source = (i18n.tr("build.binary") if getattr(sys, "frozen", False)
              else i18n.tr("build.source"))
    try:
        if getattr(sys, "frozen", False):
            newest = os.path.getmtime(sys.executable)
        else:
            root = Path(package.__file__).parent
            newest = max(
                os.path.getmtime(item)
                for item in root.rglob("*.py")
            )
        stamp = datetime.datetime.fromtimestamp(newest).strftime("%Y-%m-%d %H:%M")
    except OSError:
        stamp = "?"
    return i18n.tr("build.stamp").format(version=__version__, mode=source, date=stamp)


def main(argv: list[str] | None = None) -> int:
    """Avvio dell'applicazione.

    Opzioni:
      ``--check``  stampa il controllo dei prerequisiti ed esce (0 = tutto ok);
      ``--setup``  apre comunque la configurazione guidata del primo avvio.
    """
    argv = list(sys.argv if argv is None else argv)
    paths = AppPaths().load_state()
    i18n.translator.set_language(paths.language)

    # azioni da riga di comando dei modelli locali (funzionano anche nell'eseguibile)
    local_actions = ("--local-install", "--local-serve", "--local-plan")
    if any(flag in argv for flag in local_actions):
        from .local_models import main as local_main

        mapping = {"--local-install": "--install", "--local-serve": "--serve", "--local-plan": "--print-plan"}
        start = min(argv.index(flag) for flag in local_actions if flag in argv)
        forwarded = [mapping.get(item, item) for item in argv[start:]]
        return local_main(forwarded)

    if "--check" in argv or "--doctor-cli" in argv:
        critical, lines = report(paths)
        report_text = "\n".join(lines)
        if sys.stdout is not None:
            print(report_text)
        return 1 if critical else 0

    app = QApplication(sys.argv)
    app.setApplicationName("OmniMCP-Studio")
    app.setApplicationVersion(__version__)

    # Single-instance guard: wake the existing (even hidden-in-tray) window instead of duplicating.
    if _signal_existing_instance():
        return 0
    _start_single_instance_server(app)

    app_icon = icon_module.app_icon()
    app.setWindowIcon(app_icon)

    theme.apply(app, paths.theme, force=True)

    from .ui.splash import Splash

    splash = Splash(__version__)
    splash.setPixmap(icon_module.draw_pixmap(256))
    splash.show()
    app.processEvents()

    def open_window() -> None:
        _open_main_window(app, paths, splash, argv)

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
    # Attenzione: nell'eseguibile windowed (console=False) sys.stdout/sys.stderr sono None.
    if sys.stdout is not None:
        sys.stdout.flush()
    if sys.stderr is not None:
        sys.stderr.flush()
    os._exit(code)


def _show_main_window(app: QApplication, paths: AppPaths) -> MainWindow:
    window = MainWindow(paths)
    window.show()
    app._studio_window = window
    if window.tray is not None:
        window.tray.showMessage("OmniMCP-Studio", i18n.tr("tray.started"),
                                QSystemTrayIcon.MessageIcon.Information, 2500)
    # avvio del servizio: "auto" (impostazione) oppure manuale dal pannello
    if paths.start_mode == "auto":
        QTimer.singleShot(700, window._start_server)
    return window


def _open_main_window(app: QApplication, paths: AppPaths, splash, argv: list[str]) -> None:
    """Primo avvio: prerequisiti → configurazione guidata → finestra principale."""
    splash.close()
    app._studio_splash = splash

    failed = [check for check in check_prerequisites(paths) if not check.ok]
    if failed:
        page = PrereqPage(paths)
        app._studio_prereq = page  # evita la distruzione da GC
        page.exec()
        if page.result() == QDialog.DialogCode.Rejected:
            app.quit()
            return

    if needs_setup(paths) or "--setup" in argv:
        wizard = SetupWizard(paths)
        app._studio_wizard = wizard  # evita la distruzione da GC
        wizard.exec()

    _show_main_window(app, paths)
