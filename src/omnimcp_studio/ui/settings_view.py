"""Vista Impostazioni: master-detail con form a sinistra e anteprima a destra.

Motivazione: `QFormLayout` con etichette lunghe e widget contenenti layout propri
produce sovrapposizioni/elisioni imprevedibili. Qui ogni riga e' una coppia
etichetta (larghezza fissa, a capo) + controllo su una `QGridLayout`, quindi la
disposizione e' deterministica e verificabile (controllo nello smoke test).

La colonna destra e' "sticky": non scorre con i pannelli di sinistra e mostra
l'anteprima della configurazione attiva (cio' che verra' applicato) e lo stato
dei modelli locali con i guardrail (azioni disabilitate + spiegazione).
"""

from __future__ import annotations

import secrets

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSpinBox,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from .. import __repo_url__, __site_url__, __version__, i18n, local_models, theme
from ..config import AppPaths
from ..monitor import display_urls, is_wildcard_host
from .widgets import StatusPill, sync_splitter_orientation


class _Panel:
    """Riquadro con griglia etichetta/controllo e riga di aiuto opzionale."""

    def __init__(self, key: str) -> None:
        self.key = key
        self.group = QGroupBox(i18n.tr(key))
        self.layout = QVBoxLayout(self.group)
        self.layout.setContentsMargins(14, 12, 14, 12)
        self.layout.setSpacing(8)
        self.grid = QGridLayout()
        self.grid.setColumnStretch(1, 1)
        self.grid.setHorizontalSpacing(14)
        self.grid.setVerticalSpacing(8)
        self.layout.addLayout(self.grid)
        self.row_index = 0
        self.labels: list[tuple[QLabel, str]] = []

    def _label(self, key: str) -> QLabel:
        label = QLabel(i18n.tr(key))
        label.setWordWrap(True)
        label.setMinimumWidth(160)
        label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.labels.append((label, key))
        return label

    def row(self, key: str, widget: QWidget) -> QWidget:
        self.grid.addWidget(self._label(key), self.row_index, 0)
        self.grid.addWidget(widget, self.row_index, 1)
        self.row_index += 1
        return widget

    def full_row(self, widget: QWidget) -> QWidget:
        self.grid.addWidget(widget, self.row_index, 0, 1, 2)
        self.row_index += 1
        return widget

    def buttons(self, buttons: list[QPushButton]) -> None:
        row = QHBoxLayout()
        for button in buttons:
            row.addWidget(button)
        row.addStretch(1)
        container = QWidget()
        container.setLayout(row)
        self.grid.addWidget(container, self.row_index, 0, 1, 2)
        self.row_index += 1

    def hint(self, key: str) -> QLabel:
        label = QLabel(i18n.tr(key))
        label.setObjectName("muted")
        label.setWordWrap(True)
        self.layout.addWidget(label)
        self.labels.append((label, key))
        return label

    def retranslate(self) -> None:
        self.group.setTitle(i18n.tr(self.key))
        for label, key in self.labels:
            label.setText(i18n.tr(key))


class SettingsView(QWidget):
    changed = Signal()
    theme_changed = Signal()
    language_changed = Signal(str)
    # modelli locali: (tier, device, engine)
    local_install = Signal(str, str, str)
    local_apply = Signal(str, str, str)
    local_serve = Signal(str, str, str)
    local_stop = Signal()
    test_connection_requested = Signal()
    check_updates_requested = Signal()

    def __init__(self, paths: AppPaths, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self._panels: list[_Panel] = []

        root = QVBoxLayout(self)
        self.root_layout = root
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        self._splitter = QSplitter(Qt.Orientation.Horizontal)
        self._splitter.setChildrenCollapsible(False)
        self._splitter.setHandleWidth(6)
        self._splitter.addWidget(self._forms_column())
        self._splitter.addWidget(self._preview_column())
        self._splitter.setStretchFactor(0, 7)
        self._splitter.setStretchFactor(1, 5)
        self._splitter.setSizes([760, 420])
        root.addWidget(self._splitter, 1)

        # una sola CTA primaria per vista: "Salva impostazioni"
        self.save_button = QPushButton(i18n.tr("set.save"))
        self.save_button.setObjectName("primary")
        self.save_button.clicked.connect(self.save)
        self.reset_button = QPushButton(i18n.tr("set.reset"))
        self.reset_button.setObjectName("flat")
        self.reset_button.clicked.connect(self.reset_defaults)
        buttons = QHBoxLayout()
        buttons.addWidget(self.save_button)
        buttons.addWidget(self.reset_button)
        buttons.addStretch(1)
        root.addLayout(buttons)

        self.note = QLabel()
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        root.addWidget(self.note)
        self.note.setText(f"{i18n.tr('set.state_file')}: {self.paths.state_file}")

        self._fill_language_combo()
        self._fill_theme_combo()
        self._fill_local_combos()
        self._fill_access_combo()
        self._fill_close_combo()
        self._connect_preview_signals()
        self._sync_access_fields()
        self._refresh_preview()
        self._update_local_guards()

    # ------------------------------------------------------------- colonne
    def _forms_column(self) -> QWidget:
        """Colonna sinistra: pannelli di configurazione (scorrevole)."""
        column = QWidget()
        layout = QVBoxLayout(column)
        layout.setContentsMargins(0, 0, 8, 0)
        layout.setSpacing(10)
        for panel in (
            self._server_panel(),
            self._behavior_panel(),
            self._general_panel(),
            self._provider_panel(),
            self._paths_panel(),
        ):
            layout.addWidget(panel.group)
        layout.addStretch(1)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(column)
        return scroll

    def _preview_column(self) -> QWidget:
        """Colonna destra: anteprima (sticky) + stato modelli locali."""
        column = QWidget()
        layout = QVBoxLayout(column)
        layout.setContentsMargins(8, 0, 0, 0)
        layout.setSpacing(10)

        # --- anteprima della configurazione ---
        self.preview_group = QGroupBox(i18n.tr("set.preview.title"))
        preview_layout = QVBoxLayout(self.preview_group)
        preview_layout.setContentsMargins(14, 12, 14, 12)
        preview_layout.setSpacing(8)
        self._preview_captions: list[tuple[QLabel, str]] = []
        self._preview_labels: dict[str, QLabel] = {}
        for key in (
            "set.preview.transport",
            "set.preview.endpoint",
            "net.lan_url",
            "net.auth.label",
            "set.preview.provider",
            "set.preview.tier",
            "set.preview.deployment",
        ):
            caption = QLabel(i18n.tr(key))
            caption.setObjectName("muted")
            self._preview_captions.append((caption, key))
            value = QLabel("-")
            value.setObjectName("mono")
            value.setWordWrap(True)
            value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
            row = QHBoxLayout()
            row.addWidget(caption)
            row.addWidget(value, 1)
            preview_layout.addLayout(row)
            self._preview_labels[key] = value

        conn_row = QHBoxLayout()
        self.conn_status_caption = QLabel(i18n.tr("set.conn.status"))
        self.conn_status_caption.setObjectName("muted")
        self.conn_status = StatusPill(i18n.tr("set.conn.unknown"), "neutral")
        self._conn_status_key = "set.conn.unknown"
        conn_row.addWidget(self.conn_status_caption)
        conn_row.addStretch(1)
        conn_row.addWidget(self.conn_status)
        preview_layout.addLayout(conn_row)

        self.test_conn_button = QPushButton(i18n.tr("set.conn.test"))
        self.test_conn_button.clicked.connect(self.test_connection_requested.emit)
        preview_layout.addWidget(self.test_conn_button)

        self.preview_hint = QLabel(i18n.tr("set.preview.hint"))
        self.preview_hint.setObjectName("faint")
        self.preview_hint.setWordWrap(True)
        preview_layout.addWidget(self.preview_hint)
        layout.addWidget(self.preview_group)

        # --- modelli locali: stato + guardrail ---
        self.local_group = QGroupBox(i18n.tr("set.local.title"))
        local_layout = QVBoxLayout(self.local_group)
        local_layout.setContentsMargins(14, 12, 14, 12)
        local_layout.setSpacing(8)

        status_row = QHBoxLayout()
        self.local_status_caption = QLabel(i18n.tr("set.local.status"))
        self.local_status_caption.setObjectName("muted")
        self.local_status = StatusPill(i18n.tr("set.local.stopped"), "neutral")
        self._local_status_key = "set.local.stopped"
        status_row.addWidget(self.local_status_caption)
        status_row.addStretch(1)
        status_row.addWidget(self.local_status)
        local_layout.addLayout(status_row)

        self.local_hint = QLabel(i18n.tr("set.local.stopped"))
        self.local_hint.setObjectName("faint")
        self.local_hint.setWordWrap(True)
        local_layout.addWidget(self.local_hint)

        self.install_button = QPushButton(i18n.tr("set.local.install"))
        self.install_button.clicked.connect(lambda: self.local_install.emit(
            self.local_tier.currentData(), self.local_device.currentData(),
            self.local_engine.currentData()))
        self.apply_button = QPushButton(i18n.tr("set.local.apply"))
        self.apply_button.setObjectName("flat")
        self.apply_button.clicked.connect(lambda: self.local_apply.emit(
            self.local_tier.currentData(), self.local_device.currentData(),
            self.local_engine.currentData()))
        self.serve_button = QPushButton(i18n.tr("set.local.serve"))
        self.serve_button.clicked.connect(lambda: self.local_serve.emit(
            self.local_tier.currentData(), self.local_device.currentData(),
            self.local_engine.currentData()))
        self.stop_button_local = QPushButton(i18n.tr("set.local.stop"))
        self.stop_button_local.setObjectName("flat")
        self.stop_button_local.clicked.connect(self.local_stop)
        buttons = QGridLayout()
        buttons.setHorizontalSpacing(8)
        buttons.setVerticalSpacing(8)
        for index, button in enumerate((self.install_button, self.apply_button,
                                        self.serve_button, self.stop_button_local)):
            buttons.addWidget(button, index // 2, index % 2)
        local_layout.addLayout(buttons)
        layout.addWidget(self.local_group)

        # --- info & updates card (author, license, updates, quick links) ---
        self.about_group = QGroupBox(i18n.tr("set.about.title"))
        about_layout = QVBoxLayout(self.about_group)
        about_layout.setContentsMargins(14, 12, 14, 12)
        about_layout.setSpacing(6)
        self.about_version_label = QLabel(f"OmniMCP-Studio v{__version__}")
        self.about_version_label.setObjectName("mono")
        about_layout.addWidget(self.about_version_label)
        self.about_credits_label = QLabel(i18n.tr("set.about.credits"))
        self.about_credits_label.setObjectName("muted")
        self.about_credits_label.setWordWrap(True)
        about_layout.addWidget(self.about_credits_label)
        about_btns = QHBoxLayout()
        about_btns.setSpacing(6)
        self.about_updates_btn = QPushButton(i18n.tr("set.about.updates"))
        self.about_updates_btn.clicked.connect(self.check_updates_requested.emit)
        self.about_site_btn = QPushButton(i18n.tr("set.about.site"))
        self.about_site_btn.setObjectName("flat")
        self.about_site_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(__site_url__)))
        self.about_repo_btn = QPushButton(i18n.tr("set.about.repo"))
        self.about_repo_btn.setObjectName("flat")
        self.about_repo_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(__repo_url__)))
        about_btns.addWidget(self.about_updates_btn)
        about_btns.addWidget(self.about_site_btn)
        about_btns.addWidget(self.about_repo_btn)
        about_btns.addStretch(1)
        about_layout.addLayout(about_btns)
        layout.addWidget(self.about_group)

        layout.addStretch(1)
        return column

    # ------------------------------------------------------------- pannelli
    def _panel(self, key: str) -> _Panel:
        panel = _Panel(key)
        self._panels.append(panel)
        return panel

    def _general_panel(self) -> _Panel:
        panel = self._panel("set.general")
        self.language = QComboBox()
        self.language.setMinimumWidth(200)
        self.theme = QComboBox()
        self.theme.setMinimumWidth(200)
        panel.row("set.language", self.language)
        panel.row("set.theme", self.theme)
        panel.hint("set.hint.language")
        return panel

    def _provider_panel(self) -> _Panel:
        panel = self._panel("set.provider")

        self.provider_openai = QRadioButton(i18n.tr("set.provider.openai"))
        self.provider_local = QRadioButton(i18n.tr("set.provider.local"))
        self.provider_openai.setChecked(self.paths.provider != "local")
        self.provider_local.setChecked(self.paths.provider == "local")
        provider_row = QHBoxLayout()
        provider_row.addWidget(self.provider_openai)
        provider_row.addWidget(self.provider_local)
        provider_row.addStretch(1)
        panel.row("set.provider", self._wrap(provider_row))

        self.local_engine = QComboBox()
        self.local_engine.setMinimumWidth(180)
        self.local_device = QComboBox()
        self.local_device.setMinimumWidth(180)
        self.local_tier = QComboBox()
        self.local_tier.setMinimumWidth(200)
        panel.row("set.local.engine", self.local_engine)
        panel.row("set.local.device", self.local_device)
        panel.row("set.local.tier", self.local_tier)
        panel.hint("set.provider.hint")
        return panel

    def _paths_panel(self) -> _Panel:
        panel = self._panel("set.paths")
        self.omnimcp_dir = QLineEdit(self.paths.omnimcp_dir)
        self.omnimcp_dir.setMinimumWidth(200)
        self.omnimcp_dir.setClearButtonEnabled(True)
        browse = QPushButton(i18n.tr("set.browse"))
        browse.clicked.connect(self._browse)
        self.browse_button = browse
        row = QHBoxLayout()
        row.addWidget(self.omnimcp_dir, 1)
        row.addWidget(browse)
        panel.row("set.deployment", self._wrap(row))
        panel.hint("set.hint.deployment")
        return panel

    def _server_panel(self) -> _Panel:
        panel = self._panel("set.server")
        self.access_mode = QComboBox()
        self.access_mode.setMinimumWidth(220)
        self.transport = QComboBox()
        self.transport.addItems(["http", "stdio"])
        self.transport.setMinimumWidth(160)
        self.transport.setCurrentText(self.paths.transport)
        self.host = QLineEdit(self.paths.host)
        self.host.setMinimumWidth(180)
        self.port = QSpinBox()
        self.port.setRange(1, 65535)
        self.port.setMinimumWidth(140)
        self.port.setValue(self.paths.port)

        self.auth_token_input = QLineEdit(self.paths.auth_token())
        self.auth_token_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.auth_token_input.setPlaceholderText(i18n.tr("set.auth.placeholder"))
        self.auth_toggle_btn = QPushButton(i18n.tr("set.auth.show"))
        self.auth_toggle_btn.setObjectName("flat")
        self.auth_toggle_btn.setCheckable(True)
        self.auth_toggle_btn.toggled.connect(self._toggle_token_visibility)
        self.auth_gen_btn = QPushButton(i18n.tr("set.auth.generate"))
        self.auth_gen_btn.setObjectName("flat")
        self.auth_gen_btn.clicked.connect(self._generate_token)
        token_row = QHBoxLayout()
        token_row.setSpacing(6)
        token_row.addWidget(self.auth_token_input, 1)
        token_row.addWidget(self.auth_toggle_btn)
        token_row.addWidget(self.auth_gen_btn)

        panel.row("set.access_mode", self.access_mode)
        panel.row("set.transport", self.transport)
        panel.row("set.host", self.host)
        panel.row("set.port", self.port)
        panel.row("set.auth.token", self._wrap(token_row))
        panel.hint("set.hint.server")
        return panel

    def _behavior_panel(self) -> _Panel:
        panel = self._panel("set.behavior")
        self.refresh = QSpinBox()
        self.refresh.setRange(0, 600)
        self.refresh.setSuffix(" s")
        self.refresh.setMinimumWidth(140)
        self.refresh.setSpecialValueText(i18n.tr("set.refresh.off"))
        self.refresh.setValue(self.paths.refresh_seconds)

        self.start_auto = QRadioButton(i18n.tr("set.start.auto"))
        self.start_manual = QRadioButton(i18n.tr("set.start.manual"))
        self.start_auto.setChecked(self.paths.start_mode == "auto")
        self.start_manual.setChecked(self.paths.start_mode != "auto")
        start_row = QHBoxLayout()
        start_row.addWidget(self.start_auto)
        start_row.addWidget(self.start_manual)
        start_row.addStretch(1)
        panel.row("set.start", self._wrap(start_row))

        self.close_behavior = QComboBox()
        self.close_behavior.setMinimumWidth(220)
        panel.row("set.close_behavior", self.close_behavior)
        panel.row("set.refresh", self.refresh)
        panel.hint("set.hint.behavior")
        return panel

    @staticmethod
    def _wrap(layout) -> QWidget:
        container = QWidget()
        container.setLayout(layout)
        return container

    # ------------------------------------------------------------- azioni
    def _browse(self) -> None:
        directory = QFileDialog.getExistingDirectory(self, i18n.tr("set.deployment"),
                                                     self.omnimcp_dir.text())
        if directory:
            self.omnimcp_dir.setText(directory)

    # ------------------------------------------------------------- logica
    def _local_plan(self) -> dict:
        return local_models.plan(
            self.local_tier.currentData() or self.paths.local_tier,
            self.local_device.currentData() or self.paths.local_device,
            self.local_engine.currentData() or self.paths.local_engine,
        )

    def _local_installed(self) -> bool:
        """True se binario e modelli del profilo scelto sono gia' in place."""
        from pathlib import Path

        plan = self._local_plan()
        server = Path(plan["llama_dir"]) / "llama-server.exe"
        return (
            server.exists()
            and Path(plan["embedding_model"]["path"]).exists()
            and Path(plan["descriptor_model"]["path"]).exists()
        )

    def _update_local_guards(self) -> None:
        """Le azioni locali sono abilitate solo quando i prerequisiti ci sono."""
        installed = self._local_installed()
        self.apply_button.setEnabled(installed)
        self.serve_button.setEnabled(installed)
        self.stop_button_local.setEnabled(installed)
        if installed:
            self.local_hint.setText(i18n.tr("set.local.installed"))
        else:
            self.local_hint.setText(i18n.tr("guard.local.notinstalled"))

    def _toggle_token_visibility(self, checked: bool) -> None:
        self.auth_token_input.setEchoMode(
            QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
        )
        self.auth_toggle_btn.setText(i18n.tr("set.auth.hide" if checked else "set.auth.show"))

    def _generate_token(self) -> None:
        self.auth_token_input.setText(secrets.token_urlsafe(24))
        self.auth_toggle_btn.setChecked(True)
        self._refresh_preview()

    def _connect_preview_signals(self) -> None:
        self.access_mode.currentIndexChanged.connect(self._on_access_mode_changed)
        self.transport.currentTextChanged.connect(self._sync_access_fields)
        self.transport.currentTextChanged.connect(self._refresh_preview)
        self.host.textChanged.connect(self._refresh_preview)
        self.port.valueChanged.connect(self._refresh_preview)
        self.auth_token_input.textChanged.connect(self._refresh_preview)
        self.omnimcp_dir.textChanged.connect(self._refresh_preview)
        self.provider_openai.toggled.connect(self._refresh_preview)
        self.provider_local.toggled.connect(self._refresh_preview)
        self.local_tier.currentIndexChanged.connect(self._on_local_selection_changed)
        self.local_device.currentIndexChanged.connect(self._on_local_selection_changed)
        self.local_engine.currentIndexChanged.connect(self._on_local_selection_changed)

    def _on_access_mode_changed(self) -> None:
        mode = self.access_mode.currentData()
        if mode == "local":
            self.host.setText("127.0.0.1")
        elif mode == "lan":
            self.host.setText("0.0.0.0")
        self._sync_access_fields()
        self._refresh_preview()

    def _sync_access_fields(self) -> None:
        is_http = self.transport.currentText() == "http"
        mode = self.access_mode.currentData() or "custom"
        self.access_mode.setEnabled(is_http)
        self.port.setEnabled(is_http)
        self.auth_token_input.setEnabled(is_http)
        self.auth_toggle_btn.setEnabled(is_http)
        self.auth_gen_btn.setEnabled(is_http)
        self.host.setEnabled(is_http and mode == "custom")

    def _on_local_selection_changed(self) -> None:
        self._refresh_preview()
        self._update_local_guards()

    def _refresh_preview(self) -> None:
        """Aggiorna l'anteprima della configurazione attiva."""
        transport = self.transport.currentText()
        urls = display_urls(self.host.text() or self.paths.host, self.port.value(), transport)
        provider = (i18n.tr("set.provider.local") if self.provider_local.isChecked()
                    else i18n.tr("set.provider.openai"))
        tier = local_models.tier_name(self.local_tier.currentData() or self.paths.local_tier)
        has_token = bool(self.auth_token_input.text().strip())
        if transport != "http":
            auth_text = "—"
        elif has_token:
            auth_text = i18n.tr("net.auth.on")
        elif urls["is_network"]:
            auth_text = i18n.tr("net.auth.open_warn")
        else:
            auth_text = i18n.tr("net.auth.off_local")

        values = {
            "set.preview.transport": transport,
            "set.preview.endpoint": urls["local_url"],
            "net.lan_url": urls["lan_url"] if urls["lan_url"] else i18n.tr("net.local_only"),
            "net.auth.label": auth_text,
            "set.preview.provider": provider,
            "set.preview.tier": tier,
            "set.preview.deployment": self.omnimcp_dir.text() or self.paths.omnimcp_dir,
        }
        for key, value in values.items():
            label = self._preview_labels.get(key)
            if label is not None:
                label.setText(value)
                if key == "net.auth.label":
                    color = (
                        theme.token("success") if has_token
                        else (theme.token("warn") if urls["is_network"] else "")
                    )
                    label.setStyleSheet(f"color: {color};" if color else "")

    def set_connection_status(self, probe: dict) -> None:
        if not probe:
            self._conn_status_key = "set.conn.unknown"
            self.conn_status.set_text(i18n.tr(self._conn_status_key))
            self.conn_status.set_kind("neutral")
            return
        if probe.get("reachable"):
            if probe.get("auth_error"):
                self._conn_status_key = "set.conn.auth_err"
                self.conn_status.set_text(i18n.tr(self._conn_status_key))
                self.conn_status.set_kind("warn")
            else:
                self._conn_status_key = "set.conn.online"
                self.conn_status.set_text(i18n.tr(self._conn_status_key))
                self.conn_status.set_kind("success")
        else:
            self._conn_status_key = "set.conn.offline"
            self.conn_status.set_text(i18n.tr(self._conn_status_key))
            self.conn_status.set_kind("neutral")

    def save(self) -> None:
        self.paths.omnimcp_dir = self.omnimcp_dir.text().strip() or self.paths.omnimcp_dir
        self.paths.transport = self.transport.currentText()
        self.paths.host = self.host.text().strip() or "127.0.0.1"
        self.paths.port = self.port.value()
        self.paths.refresh_seconds = self.refresh.value()
        self.paths.close_behavior = self.close_behavior.currentData() or "ask"
        self.paths.close_to_tray = self.paths.close_behavior == "tray"
        self.paths.start_mode = "auto" if self.start_auto.isChecked() else "manual"
        self.paths.provider = "local" if self.provider_local.isChecked() else "openai"
        self.paths.local_engine = self.local_engine.currentData()
        self.paths.local_device = self.local_device.currentData()
        self.paths.local_tier = self.local_tier.currentData()
        self.paths.language = self.language.currentData()
        self.paths.theme = self.theme.currentData()
        self.paths.save_state()

        # Persist optional API token in deployment .env (never in state.json)
        new_token = self.auth_token_input.text().strip()
        if new_token != self.paths.auth_token():
            try:
                self.paths.write_env_key(self.paths.env_file, "OMNIMCP_AUTH_TOKEN", new_token)
            except OSError:
                pass

        if self.paths.language != i18n.translator.language:
            i18n.translator.set_language(self.paths.language)
            self.language_changed.emit(self.paths.language)
        if self.paths.theme:
            self.theme_changed.emit()
        self.changed.emit()
        self.note.setText(i18n.tr("set.saved"))
        self._refresh_preview()
        self._update_local_guards()

    def reset_defaults(self) -> None:
        self.paths.reset_to_defaults()
        self.host.setText(self.paths.host)
        self.port.setValue(self.paths.port)
        self.transport.setCurrentText(self.paths.transport)
        self.start_auto.setChecked(self.paths.start_mode == "auto")
        self.start_manual.setChecked(self.paths.start_mode != "auto")
        self.refresh.setValue(self.paths.refresh_seconds)
        self.provider_openai.setChecked(self.paths.provider != "local")
        self.provider_local.setChecked(self.paths.provider == "local")
        self._fill_access_combo()
        self._fill_close_combo()
        self._fill_language_combo()
        self._fill_theme_combo()
        self._fill_local_combos()
        self._sync_access_fields()
        self.save()

    def set_local_status(self, text: str, kind: str = "neutral", key: str | None = None) -> None:
        """Aggiorna lo stato dei modelli locali (chiamato dalla finestra principale)."""
        if key is not None:
            self._local_status_key = key
        self.local_status.set_text(text)
        self.local_status.set_kind(kind)
        self.local_hint.setText(text)

    # ------------------------------------------------------------- combo
    def _fill_access_combo(self) -> None:
        host = (self.host.text() or self.paths.host).strip()
        if host in ("127.0.0.1", "localhost", "::1"):
            current = "local"
        elif is_wildcard_host(host):
            current = "lan"
        else:
            current = "custom"
        self.access_mode.blockSignals(True)
        self.access_mode.clear()
        for code in ("local", "lan", "custom"):
            self.access_mode.addItem(i18n.tr(f"set.access.{code}"), code)
        self.access_mode.setCurrentIndex(max(self.access_mode.findData(current), 0))
        self.access_mode.blockSignals(False)

    def _fill_close_combo(self) -> None:
        current = self.close_behavior.currentData() or getattr(self.paths, "close_behavior", "ask")
        self.close_behavior.blockSignals(True)
        self.close_behavior.clear()
        for code in ("ask", "tray", "exit"):
            self.close_behavior.addItem(i18n.tr(f"set.close.{code}"), code)
        self.close_behavior.setCurrentIndex(max(self.close_behavior.findData(current), 0))
        self.close_behavior.blockSignals(False)

    def _fill_language_combo(self) -> None:
        current = self.language.currentData() or self.paths.language
        self.language.clear()
        for code in ("it", "en"):
            self.language.addItem(i18n.tr(f"set.lang.{code}"), code)
        index = self.language.findData(current)
        self.language.setCurrentIndex(max(index, 0))

    def _fill_theme_combo(self) -> None:
        current = self.theme.currentData() or self.paths.theme
        self.theme.clear()
        for name in ("light", "dark"):
            self.theme.addItem(i18n.tr(f"set.theme.{name}"), name)
        index = self.theme.findData(current)
        self.theme.setCurrentIndex(max(index, 0))

    def _fill_local_combos(self) -> None:
        """Ripopola engine/device/tier conservando la selezione corrente."""
        engine_current = self.local_engine.currentData() or self.paths.local_engine
        self.local_engine.clear()
        for code in local_models.ENGINES:
            self.local_engine.addItem(local_models.engine_name(code), code)
            self.local_engine.setItemData(
                self.local_engine.count() - 1, local_models.engine_note(code),
                Qt.ItemDataRole.ToolTipRole,
            )
        index = self.local_engine.findData(engine_current)
        self.local_engine.setCurrentIndex(max(index, 0))

        device_current = self.local_device.currentData() or self.paths.local_device
        self.local_device.clear()
        for code in ("cpu", "gpu"):
            self.local_device.addItem(i18n.tr(f"set.local.device.{code}"), code)
        index = self.local_device.findData(device_current)
        self.local_device.setCurrentIndex(max(index, 0))

        tier_current = self.local_tier.currentData() or self.paths.local_tier
        self.local_tier.clear()
        for tier, info in local_models.TIERS.items():
            label = (f"{tier}. {local_models.tier_name(tier)} "
                     f"— RAM {info['ram']}, VRAM {info['vram']}")
            self.local_tier.addItem(label, tier)
            self.local_tier.setItemData(
                self.local_tier.count() - 1, local_models.tier_note(tier),
                Qt.ItemDataRole.ToolTipRole,
            )
        index = self.local_tier.findData(tier_current)
        self.local_tier.setCurrentIndex(max(index, 0))

    # ------------------------------------------------------------- lingua
    def retranslate(self) -> None:
        for panel in self._panels:
            panel.retranslate()
        self.refresh.setSpecialValueText(i18n.tr("set.refresh.off"))
        self.start_auto.setText(i18n.tr("set.start.auto"))
        self.start_manual.setText(i18n.tr("set.start.manual"))
        self.auth_token_input.setPlaceholderText(i18n.tr("set.auth.placeholder"))
        self.auth_toggle_btn.setText(
            i18n.tr("set.auth.hide" if self.auth_toggle_btn.isChecked() else "set.auth.show")
        )
        self.auth_gen_btn.setText(i18n.tr("set.auth.generate"))
        self.browse_button.setText(i18n.tr("set.browse"))
        self.provider_openai.setText(i18n.tr("set.provider.openai"))
        self.provider_local.setText(i18n.tr("set.provider.local"))
        self.install_button.setText(i18n.tr("set.local.install"))
        self.apply_button.setText(i18n.tr("set.local.apply"))
        self.serve_button.setText(i18n.tr("set.local.serve"))
        self.stop_button_local.setText(i18n.tr("set.local.stop"))
        self.save_button.setText(i18n.tr("set.save"))
        self.reset_button.setText(i18n.tr("set.reset"))
        self._fill_access_combo()
        self._fill_close_combo()
        self._fill_language_combo()
        self._fill_theme_combo()
        self._fill_local_combos()
        self.preview_group.setTitle(i18n.tr("set.preview.title"))
        for caption, key in self._preview_captions:
            caption.setText(i18n.tr(key))
        self.conn_status_caption.setText(i18n.tr("set.conn.status"))
        self.conn_status.set_text(i18n.tr(self._conn_status_key))
        self.test_conn_button.setText(i18n.tr("set.conn.test"))
        self.preview_hint.setText(i18n.tr("set.preview.hint"))
        self.local_group.setTitle(i18n.tr("set.local.title"))
        self.local_status_caption.setText(i18n.tr("set.local.status"))
        self.local_status.set_text(i18n.tr(self._local_status_key))
        self.about_group.setTitle(i18n.tr("set.about.title"))
        self.about_credits_label.setText(i18n.tr("set.about.credits"))
        self.about_updates_btn.setText(i18n.tr("set.about.updates"))
        self.about_site_btn.setText(i18n.tr("set.about.site"))
        self.about_repo_btn.setText(i18n.tr("set.about.repo"))
        self.note.setText(f"{i18n.tr('set.state_file')}: {self.paths.state_file}")
        self._refresh_preview()
        self._update_local_guards()

    # --------------------------------------------------------- responsive
    def resizeEvent(self, event) -> None:  # noqa: ANN001
        """Sotto 1024px il workspace passa a colonna singola."""
        super().resizeEvent(event)
        sync_splitter_orientation(self._splitter, self.width())
