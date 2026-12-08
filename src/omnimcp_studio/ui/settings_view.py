"""Vista Impostazioni: generale, aspetto, percorsi, server, comportamento."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from .. import i18n
from ..config import AppPaths


class SettingsView(QWidget):
    changed = Signal()
    theme_changed = Signal()
    language_changed = Signal(str)

    def __init__(self, paths: AppPaths, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths

        # coppie (riquadro, chiave titolo) e (form, [(chiave label, widget)])
        self._groups: list[tuple[QGroupBox, str]] = []
        self._forms: list[tuple[QFormLayout, list[tuple[str, QWidget]]]] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)
        root.addWidget(self._general_group())
        root.addWidget(self._appearance_group())
        root.addWidget(self._paths_group())
        root.addWidget(self._server_group())
        root.addWidget(self._behavior_group())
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

    # ------------------------------------------------------------- gruppi
    def _group(self, key: str) -> QGroupBox:
        group = QGroupBox(i18n.tr(key))
        self._groups.append((group, key))
        return group

    @staticmethod
    def _form(group: QGroupBox, rows: list[tuple[str, QWidget]]) -> QFormLayout:
        layout = QFormLayout(group)
        for key, widget in rows:
            layout.addRow(i18n.tr(key), widget)
        return layout

    def _register(self, layout: QFormLayout, rows: list[tuple[str, QWidget]]) -> QFormLayout:
        self._forms.append((layout, rows))
        return layout

    def _general_group(self) -> QGroupBox:
        self.language = QComboBox()
        self.language.addItems(i18n.translator.languages())
        self.language.setCurrentText(i18n.translator.language)
        group = self._group("set.general")
        self._register(self._form(group, [("set.language", self.language)]),
                       [("set.language", self.language)])
        return group

    def _appearance_group(self) -> QGroupBox:
        self.theme = QComboBox()
        self.theme.addItems(["light", "dark"])
        self.theme.setCurrentText(self.paths.theme)
        group = self._group("set.appearance")
        self._register(self._form(group, [("set.theme", self.theme)]), [("set.theme", self.theme)])
        return group

    def _paths_group(self) -> QGroupBox:
        self.omnimcp_dir = QLineEdit(self.paths.omnimcp_dir)
        browse = QPushButton(i18n.tr("set.browse"))
        browse.clicked.connect(self._browse)
        row = QHBoxLayout()
        row_container = QWidget()
        row.addWidget(self.omnimcp_dir, 1)
        row.addWidget(browse)
        row_container.setLayout(row)
        group = self._group("set.paths")
        self._register(self._form(group, [("set.deployment", row_container)]),
                       [("set.deployment", row_container)])
        self.browse_button = browse
        return group

    def _server_group(self) -> QGroupBox:
        self.transport = QComboBox()
        self.transport.addItems(["http", "stdio"])
        self.transport.setCurrentText(self.paths.transport)
        self.host = QLineEdit(self.paths.host)
        self.port = QSpinBox()
        self.port.setRange(1, 65535)
        self.port.setValue(self.paths.port)
        group = self._group("set.server")
        rows = [
            ("set.transport", self.transport),
            ("set.host", self.host),
            ("set.port", self.port),
        ]
        self._register(self._form(group, rows), rows)
        return group

    def _behavior_group(self) -> QGroupBox:
        self.refresh = QSpinBox()
        self.refresh.setRange(0, 600)
        self.refresh.setSuffix(" s")
        self.refresh.setSpecialValueText(i18n.tr("set.refresh.off"))
        self.refresh.setValue(self.paths.refresh_seconds)
        self.tray = QCheckBox(i18n.tr("set.tray"))
        self.tray.setChecked(self.paths.close_to_tray)
        group = self._group("set.behavior")
        rows = [("set.refresh", self.refresh), ("", self.tray)]
        self._register(self._form(group, rows), rows)
        return group

    # ------------------------------------------------------------- logica
    def _browse(self) -> None:
        directory = QFileDialog.getExistingDirectory(self, i18n.tr("set.deployment"))
        if directory:
            self.omnimcp_dir.setText(directory)

    def save(self) -> None:
        self.paths.language = self.language.currentText()
        self.paths.theme = self.theme.currentText()
        self.paths.omnimcp_dir = self.omnimcp_dir.text().strip() or self.paths.omnimcp_dir
        self.paths.transport = self.transport.currentText()
        self.paths.host = self.host.text().strip() or self.paths.host
        self.paths.port = self.port.value()
        self.paths.refresh_seconds = self.refresh.value()
        self.paths.close_to_tray = self.tray.isChecked()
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
        self.save()

    def retranslate(self) -> None:
        for group, key in self._groups:
            group.setTitle(i18n.tr(key))
        for layout, rows in self._forms:
            for row, (key, _) in enumerate(rows):
                if not key:
                    continue
                item = layout.itemAt(row, QFormLayout.LabelRole)
                if item is not None and item.widget() is not None:
                    item.widget().setText(i18n.tr(key))
        self.refresh.setSpecialValueText(i18n.tr("set.refresh.off"))
        self.tray.setText(i18n.tr("set.tray"))
        self.browse_button.setText(i18n.tr("set.browse"))
        self.save_button.setText(i18n.tr("set.save"))
        self.reset_button.setText(i18n.tr("set.reset"))
        self.note.setText(f"{i18n.tr('set.state_file')}: {self.paths.state_file}")