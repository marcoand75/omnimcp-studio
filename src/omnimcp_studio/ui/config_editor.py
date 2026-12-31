"""Vista Configurazione: editor dei file di OmniMCP.

Ogni file e' un editor di codice completo: toolbar 40px (nome file a sinistra,
azioni a destra), gutter con i numeri di riga, area di testo monospace e
footer con contatori (righe/caratteri) e badge di validazione.
"""

from __future__ import annotations

import json

from PySide6.QtCore import QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .. import i18n
from .. import theme
from ..config import AppPaths, validate_env_text
from .widgets import CodeEditor, ConfigSyntaxHighlighter


class ConfigEditorView(QWidget):
    config_changed = Signal()

    FILES = ("mcp-servers.json", ".env", "mcp-servers.env")

    def __init__(self, paths: AppPaths, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self.editors: dict[str, QPlainTextEdit] = {}
        self.status: dict[str, str] = {}
        self.boxes: dict[str, CodeEditor] = {}
        self._timers: dict[str, QTimer] = {}
        self._dirty: dict[str, bool] = {}
        self._highlighters: dict[str, ConfigSyntaxHighlighter] = {}
        self._loading = False
        self._help_labels: dict[str, QLabel] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        self.tabs = QTabWidget()
        for filename in self.FILES:
            page = QWidget()
            layout = QVBoxLayout(page)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(8)

            help_label = QLabel(i18n.tr(f"cfg.help.{filename}"))
            help_label.setObjectName("muted")
            help_label.setWordWrap(True)
            layout.addWidget(help_label)
            self._help_labels[filename] = help_label

            box = CodeEditor(filename)
            box.editor.setLineWrapMode(QPlainTextEdit.NoWrap)
            box.editor.setFont(theme.mono_font(10))
            mode = "json" if filename.endswith(".json") else "env"
            self._highlighters[filename] = ConfigSyntaxHighlighter(box.editor.document(), mode=mode)
            box.copy_requested.connect(lambda _=False, f=filename: self.copy(f))
            box.validate_requested.connect(lambda _=False, f=filename: self.validate(f))
            box.format_requested.connect(lambda _=False, f=filename: self.format_json(f))
            if not filename.endswith(".json"):
                box.format_button.setVisible(False)
            # validazione live: il badge segue la digitazione senza bloccarla
            box.editor.textChanged.connect(
                lambda _=False, f=filename: self._on_text_changed(f)
            )
            layout.addWidget(box, 1)
            self.boxes[filename] = box
            self.editors[filename] = box.editor
            self.status[filename] = "-"
            self._dirty[filename] = False
            self.tabs.addTab(page, filename)
        root.addWidget(self.tabs)

        # --- barra azioni condivisa: una sola CTA primaria per la vista ---
        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.status_label = QLabel("-")
        self.status_label.setObjectName("muted")
        self.status_label.setFont(theme.mono_font(9))
        bar.addWidget(self.status_label, 1)

        self.reload_button = QPushButton(i18n.tr("cfg.reload"))
        self.reload_button.setObjectName("flat")
        self.reload_button.clicked.connect(self._reload_current)
        self.open_button = QPushButton(i18n.tr("cfg.open"))
        self.open_button.setObjectName("flat")
        self.open_button.clicked.connect(self._open_current)
        self.save_button = QPushButton(i18n.tr("cfg.save"))
        self.save_button.setObjectName("primary")
        self.save_button.clicked.connect(self._save_current)
        for button in (self.reload_button, self.open_button, self.save_button):
            bar.addWidget(button)
        root.addLayout(bar)

        note = QLabel(i18n.tr("cfg.note"))
        note.setObjectName("muted")
        note.setWordWrap(True)
        root.addWidget(note)
        self.note = note

        self._save_shortcut = QShortcut(QKeySequence.StandardKey.Save, self)
        self._save_shortcut.activated.connect(self._save_current)
        self.tabs.currentChanged.connect(self._sync_actions)
        for filename in self.FILES:
            self.load(filename)
        self._sync_actions(0)

    # ------------------------------------------------------------- helpers
    def path_for(self, filename: str):
        return {
            "mcp-servers.json": self.paths.mcp_config,
            ".env": self.paths.env_file,
            "mcp-servers.env": self.paths.mcp_env_file,
        }[filename]

    def current_file(self) -> str:
        """Nome del file attualmente mostrato nelle tab."""
        index = max(self.tabs.currentIndex(), 0)
        return self.FILES[index]

    def _set_status(self, filename: str, text: str) -> None:
        self.status[filename] = text
        if filename == self.current_file():
            self.status_label.setText(text)

    def _sync_actions(self, index: int) -> None:
        """Allinea stato e azioni condivise al file attivo."""
        filename = self.current_file()
        self.status_label.setText(self.status.get(filename, "-"))

    def _on_text_changed(self, filename: str) -> None:
        if not self._loading:
            self._set_dirty(filename, True)
        self._schedule_validation(filename)

    def _set_dirty(self, filename: str, dirty: bool) -> None:
        self._dirty[filename] = dirty
        idx = self.FILES.index(filename)
        self.tabs.setTabText(idx, f"{filename} *" if dirty else filename)

    def has_unsaved_changes(self) -> list[str]:
        """Return list of filenames with unsaved edits."""
        return [f for f in self.FILES if self._dirty.get(f)]

    def refresh_theme(self) -> None:
        """Re-apply syntax highlighting colors after switching Light/Dark theme."""
        for hl in self._highlighters.values():
            hl.refresh_theme()

    def _reload_current(self) -> None:
        filename = self.current_file()
        if self._dirty.get(filename):
            ans = QMessageBox.question(
                self, i18n.tr("cfg.reload"), i18n.tr("cfg.discard_confirm").format(file=filename)
            )
            if ans != QMessageBox.StandardButton.Yes:
                return
        self.load(filename)

    def _open_current(self) -> None:
        self.open_external(self.current_file())

    def _save_current(self) -> None:
        self.save(self.current_file())

    def load(self, filename: str) -> None:
        editor = self.editors[filename]
        path = self.path_for(filename)
        self._loading = True
        try:
            editor.setPlainText(path.read_text(encoding="utf-8", errors="replace"))
            self._set_status(filename, f"{i18n.tr('cfg.loaded')} · {path}")
        except Exception as exc:
            editor.setPlainText("")
            self._set_status(filename, f"{i18n.tr('cfg.invalid_json')}: {exc}")
        finally:
            self._loading = False
        self._set_dirty(filename, False)
        self._validate_badge(filename)

    def _validate(self, filename: str, text: str) -> str | None:
        if filename.endswith(".json"):
            try:
                json.loads(text)
                return None
            except Exception as exc:
                return str(exc)
        errors = validate_env_text(text)
        return "; ".join(errors) if errors else None

    def _schedule_validation(self, filename: str) -> None:
        """Ricalcola il badge di validazione dopo una breve pausa di digitazione."""
        timer = self._timers.get(filename)
        if timer is None:
            timer = QTimer(self)
            timer.setSingleShot(True)
            timer.setInterval(350)
            timer.timeout.connect(lambda f=filename: self._validate_badge(f))
            self._timers[filename] = timer
        timer.start()

    def _validate_badge(self, filename: str) -> bool:
        """Aggiorna il badge di validazione; restituisce l'esito."""
        text = self.editors[filename].toPlainText()
        error = self._validate(filename, text)
        box = self.boxes[filename]
        if filename.endswith(".json"):
            ok, bad = i18n.tr("editor.json.valid"), i18n.tr("editor.json.invalid")
        else:
            ok, bad = i18n.tr("editor.valid"), i18n.tr("editor.invalid")
        if error:
            box.set_valid(False, bad)
        else:
            box.set_valid(True, ok)
        return error is None

    def copy(self, filename: str) -> None:
        """Copia il contenuto negli appunti e lo segnala."""
        QApplication.clipboard().setText(self.editors[filename].toPlainText())
        self._set_status(filename, i18n.tr("editor.copied"))

    def validate(self, filename: str) -> None:
        """Verifica la sintassi e mostra il risultato nel badge."""
        if self._validate_badge(filename):
            self._set_status(filename, i18n.tr("editor.valid"))
        else:
            self._set_status(filename, i18n.tr("editor.invalid"))

    def save(self, filename: str) -> None:
        text = self.editors[filename].toPlainText()
        error = self._validate(filename, text)
        if error:
            QMessageBox.warning(self, i18n.tr("cfg.invalid_json"), error)
            self._validate_badge(filename)
            return
        path = self.path_for(filename)
        if path.exists():
            path.with_suffix(path.suffix + ".bak").write_text(
                path.read_text(encoding="utf-8", errors="replace"), encoding="utf-8"
            )
        path.write_text(text, encoding="utf-8")
        self._set_dirty(filename, False)
        self._set_status(filename, f"{i18n.tr('cfg.saved')} · {i18n.tr('cfg.backup')}")
        self._validate_badge(filename)
        self.config_changed.emit()

    def format_json(self, filename: str) -> None:
        editor = self.editors[filename]
        try:
            data = json.loads(editor.toPlainText())
        except Exception as exc:
            QMessageBox.warning(self, i18n.tr("cfg.invalid_json"), str(exc))
            self._validate_badge(filename)
            return
        editor.setPlainText(json.dumps(data, indent=2, ensure_ascii=False))
        self._set_status(filename, f"{i18n.tr('cfg.status')}: JSON")
        self._validate_badge(filename)

    def open_external(self, filename: str) -> None:
        import os

        os.startfile(str(self.path_for(filename)))  # noqa: S606

    def retranslate(self) -> None:
        for index, filename in enumerate(self.FILES):
            self.tabs.setTabText(index, f"{filename} *" if self._dirty.get(filename) else filename)
            if filename in self._help_labels:
                self._help_labels[filename].setText(i18n.tr(f"cfg.help.{filename}"))
        self.note.setText(i18n.tr("cfg.note"))
        self.reload_button.setText(i18n.tr("cfg.reload"))
        self.open_button.setText(i18n.tr("cfg.open"))
        self.save_button.setText(i18n.tr("cfg.save"))
        for filename, box in self.boxes.items():
            box.retranslate(filename)
            self._validate_badge(filename)
        self._sync_actions(self.tabs.currentIndex())