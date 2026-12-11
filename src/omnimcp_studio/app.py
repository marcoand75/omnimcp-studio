"""Finestra principale e assemblaggio dell'applicazione."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QAction, QGuiApplication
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

from . import __version__, i18n, theme
from . import icon as icon_module
from .bus import LogBus
from .config import AppPaths
from .firstrun import check_prerequisites, needs_setup, report
from .runner import Runner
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
        self._pending_ids: set[int] = set()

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

        i18n.translator.subscribe(self.retranslate)
        self._refresh_timer = QTimer(self)
        self._refresh_timer.timeout.connect(self._auto_refresh)
        self._apply_refresh_interval()

        self._on_settings_changed()
        # all'avvio nessun processo è in esecuzione: stato "fermo", nessuna barra
        self.state_label.setText(i18n.tr("dash.state.stopped"))
        self.progress.setVisible(False)
        self.dashboard.set_state(running=False, working=False)
        self._set_queue(0)
        self._set_job_state("idle")
        self._set_phase(f"{i18n.tr('app.name')} {__version__}")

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
        """Telemetria compatta nella top bar (endpoint attivo)."""
        self.topbar.set_telemetry(self.paths.endpoint_label(with_scheme=False))

    def _apply_theme(self) -> None:
        """Applica il tema scelto e allinea i toggle e i componenti."""
        theme.apply(QApplication.instance(), self.paths.theme)
        for key, action in self._theme_actions.items():
            action.setChecked(key == self.paths.theme)
        self.topbar.set_theme(self.paths.theme)
        self.dashboard.refresh_theme()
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

    def _on_runner_ready(self, message: str) -> None:
        """Il processo è avviato e operativo: non è più una 'operazione in corso'."""
        self.progress.setVisible(False)
        self.state_label.setText(i18n.tr("dash.state.running"))
        self.dashboard.set_state(running=True, working=False)
        self.operations.set_progress_finished()
        self._set_job_state("ready")

    def _on_runner_finished(self, task: str, ok: bool, code: int, rid: int) -> None:
        self.progress.setVisible(False)
        self.operations.set_progress_finished()
        if self.runner.running:
            self.state_label.setText(i18n.tr("dash.state.working"))
            self.dashboard.set_state(running=False, working=True)
            self._set_job_state("busy")
        else:
            self.state_label.setText(i18n.tr("dash.state.stopped"))
            self.dashboard.set_state(running=False, working=False)
            self._set_job_state("idle")
        if not ok:
            message = i18n.tr("run.fail").format(code=code)
            self._set_phase(message)
            self._notify(message, "danger")
        else:
            self._set_job_state("ready" if self.runner.running else "idle")
            self._notify(i18n.tr("run.ok"), "success")
        self.settings._update_local_guards()
        if not self.runner.running:
            self.settings.set_local_status(i18n.tr("set.local.stopped"), "neutral", "set.local.stopped")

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

    def _about(self) -> None:
        body = f"{i18n.tr('about.body').format(version=__version__)}\n\n{build_stamp()}"
        QMessageBox.about(self, i18n.tr("about.title"), body)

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
            if checkbox.isChecked():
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
        self.runner.stop()
        self._refresh_timer.stop()
        self.paths.save_state({"active_tab": self.tabs.currentIndex()})
        event.accept()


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
