"""Vista Impostazioni: layout a griglia esplicito (niente QFormLayout).

Motivazione: `QFormLayout` con etichette lunghe e widget contenenti layout propri
produce sovrapposizioni/elisioni imprevedibili. Qui ogni riga è una coppia
etichetta (larghezza fissa, a capo) + controllo su una `QGridLayout`, quindi la
disposizione è deterministica e verificabile (controllo nello smoke test).
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from .. import i18n
from ..config import AppPaths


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
        label.setMinimumWidth(200)
        label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.labels.append((label, key))
        return label

    def row(self, key: str, widget: QWidget) -> QWidget:
        self.grid.addWidget(self._label(key), self.row_index, 0)
        self.grid.addWidget(widget, self.row_index, 1)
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

    def __init__(self, paths: AppPaths, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self._panels: list[_Panel] = []

        root = QVBoxLayout(self)
        self.root_layout = root
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)
        root.addWidget(self._general_panel().group)
        root.addWidget(self._provider_panel().group)
        root.addWidget(self._paths_panel().group)
        root.addWidget(self._server_panel().group)
        root.addWidget(self._behavior_panel().group)
        root.addStretch(1)

        self.save_button = QPushButton(i18n.tr("set.save"))
        self.save_button.setObjectName("primary")
        self.save_button.clicked.connect(self.save)
        self.reset_button = QPushButton(i18n.tr("set.reset"))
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
        from .. import local_models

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
        self.local_engine.setMinimumWidth(240)
        self.local_device = QComboBox()
        self.local_device.setMinimumWidth(240)
        self.local_tier = QComboBox()
        self.local_tier.setMinimumWidth(300)
        panel.row("set.local.engine", self.local_engine)
        panel.row("set.local.device", self.local_device)
        panel.row("set.local.tier", self.local_tier)
        panel.hint("set.provider.hint")

        self.install_button = QPushButton(i18n.tr("set.local.install"))
        self.install_button.clicked.connect(lambda: self.local_install.emit(
            self.local_tier.currentData(), self.local_device.currentData(),
            self.local_engine.currentData()))
        self.apply_button = QPushButton(i18n.tr("set.local.apply"))
        self.apply_button.clicked.connect(lambda: self.local_apply.emit(
            self.local_tier.currentData(), self.local_device.currentData(),
            self.local_engine.currentData()))
        self.serve_button = QPushButton(i18n.tr("set.local.serve"))
        self.serve_button.setObjectName("primary")
        self.serve_button.clicked.connect(lambda: self.local_serve.emit(
            self.local_tier.currentData(), self.local_device.currentData(),
            self.local_engine.currentData()))
        self.stop_button_local = QPushButton(i18n.tr("set.local.stop"))
        self.stop_button_local.clicked.connect(self.local_stop)
        panel.buttons([self.install_button, self.apply_button,
                       self.serve_button, self.stop_button_local])

        self.local_status = QLabel(i18n.tr("set.local.stopped"))
        self.local_status.setObjectName("muted")
        self.local_status.setWordWrap(True)
        panel.row("set.local.status", self.local_status)
        return panel

    def _paths_panel(self) -> _Panel:
        panel = self._panel("set.paths")
        self.omnimcp_dir = QLineEdit(self.paths.omnimcp_dir)
        self.omnimcp_dir.setMinimumWidth(340)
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
        self.transport = QComboBox()
        self.transport.addItems(["http", "stdio"])
        self.transport.setMinimumWidth(220)
        self.transport.setCurrentText(self.paths.transport)
        self.host = QLineEdit(self.paths.host)
        self.host.setMinimumWidth(240)
        self.port = QSpinBox()
        self.port.setRange(1, 65535)
        self.port.setMinimumWidth(160)
        self.port.setValue(self.paths.port)
        panel.row("set.transport", self.transport)
        panel.row("set.host", self.host)
        panel.row("set.port", self.port)
        panel.hint("set.hint.server")
        return panel

    def _behavior_panel(self) -> _Panel:
        panel = self._panel("set.behavior")
        self.refresh = QSpinBox()
        self.refresh.setRange(0, 600)
        self.refresh.setSuffix(" s")
        self.refresh.setMinimumWidth(160)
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
        panel.row("set.refresh", self.refresh)

        self.tray = QCheckBox(i18n.tr("set.tray"))
        self.tray.setChecked(self.paths.close_to_tray)
        panel.row("", self.tray)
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
    def save(self) -> None:
        self.paths.omnimcp_dir = self.omnimcp_dir.text().strip() or self.paths.omnimcp_dir
        self.paths.transport = self.transport.currentText()
        self.paths.host = self.host.text().strip()
        self.paths.port = self.port.value()
        self.paths.refresh_seconds = self.refresh.value()
        self.paths.close_to_tray = self.tray.isChecked()
        self.paths.start_mode = "auto" if self.start_auto.isChecked() else "manual"
        self.paths.provider = "local" if self.provider_local.isChecked() else "openai"
        self.paths.local_engine = self.local_engine.currentData()
        self.paths.local_device = self.local_device.currentData()
        self.paths.local_tier = self.local_tier.currentData()
        self.paths.language = self.language.currentData()
        self.paths.theme = self.theme.currentData()
        self.paths.save_state()

        if self.paths.language != i18n.translator.language:
            i18n.translator.set_language(self.paths.language)
            self.language_changed.emit(self.paths.language)
        if self.paths.theme:
            self.theme_changed.emit()
        self.changed.emit()
        self.note.setText(i18n.tr("set.saved"))

    def reset_defaults(self) -> None:
        self.paths.reset_to_defaults()
        self.start_auto.setChecked(self.paths.start_mode == "auto")
        self.start_manual.setChecked(self.paths.start_mode != "auto")
        self.refresh.setValue(self.paths.refresh_seconds)
        self.tray.setChecked(self.paths.close_to_tray)
        self.provider_openai.setChecked(self.paths.provider != "local")
        self.provider_local.setChecked(self.paths.provider == "local")
        self._fill_language_combo()
        self._fill_theme_combo()
        self._fill_local_combos()
        self.save()

    def set_local_status(self, text: str) -> None:
        """Aggiorna lo stato dei modelli locali (chiamato dalla finestra principale)."""
        self.local_status.setText(text)

    # ------------------------------------------------------------- combo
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
        from .. import local_models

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
        self.tray.setText(i18n.tr("set.tray"))
        self.browse_button.setText(i18n.tr("set.browse"))
        self.provider_openai.setText(i18n.tr("set.provider.openai"))
        self.provider_local.setText(i18n.tr("set.provider.local"))
        self.install_button.setText(i18n.tr("set.local.install"))
        self.apply_button.setText(i18n.tr("set.local.apply"))
        self.serve_button.setText(i18n.tr("set.local.serve"))
        self.stop_button_local.setText(i18n.tr("set.local.stop"))
        self.save_button.setText(i18n.tr("set.save"))
        self.reset_button.setText(i18n.tr("set.reset"))
        self._fill_language_combo()
        self._fill_theme_combo()
        self._fill_local_combos()
        self.note.setText(f"{i18n.tr('set.state_file')}: {self.paths.state_file}")