"""Chrome dell'applicazione: top bar 48px e notifiche (toast).

Il design system definisce la top bar come `48px` con brand e versione a
sinistra, la navigazione al centro (max 5-6 voci) e a destra telemetria
compatta con i toggle tema e lingua.  Le notifiche compaiono in basso a
destra: auto-dismiss `4s` per informazioni e successi, chiusura manuale per
gli errori.

Tutti i colori provengono dai token di `omnimcp_studio.theme`.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QTimer, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from .. import i18n, theme

#: Durata di auto-dismiss del toast (info/successo).
TOAST_TIMEOUT_MS = 4000


class TopBar(QFrame):
    """Barra superiore 48px: brand, navigazione, telemetria, autore, toggle e guida."""

    nav_selected = Signal(int)
    theme_toggled = Signal()
    language_toggled = Signal()
    menu_requested = Signal()
    help_requested = Signal()
    repo_requested = Signal()

    def __init__(self, tab_keys: list[str], version: str, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("topbar")
        self.setFixedHeight(theme.metric("topbar_h"))
        self._tab_keys = list(tab_keys)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 0, 12, 0)
        layout.setSpacing(8)

        # --- menu dell'applicazione (accesso a File/Tools/View/Help) ---
        self.menu_button = QPushButton("≡")
        self.menu_button.setObjectName("flat")
        self.menu_button.setFixedWidth(32)
        self.menu_button.setToolTip(i18n.tr("shell.menu"))
        self.menu_button.setAccessibleName(i18n.tr("shell.menu"))
        self.menu_button.clicked.connect(self.menu_requested.emit)
        layout.addWidget(self.menu_button)

        # --- sinistra: brand + versione ---
        brand_box = QVBoxLayout()
        brand_box.setContentsMargins(0, 0, 0, 0)
        brand_box.setSpacing(0)
        self.brand_label = QLabel(i18n.tr("shell.brand"))
        self.brand_label.setObjectName("h2")
        self.version_label = QLabel(i18n.tr("shell.version").format(version=version))
        self.version_label.setObjectName("monoMuted")
        brand_box.addWidget(self.brand_label)
        brand_box.addWidget(self.version_label)
        layout.addLayout(brand_box)

        layout.addStretch(1)

        # --- centro: navigazione ---
        nav = QWidget()
        nav.setAccessibleName(i18n.tr("shell.nav"))
        nav_layout = QHBoxLayout(nav)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(0)
        self._nav_buttons: list[QPushButton] = []
        for index, key in enumerate(self._tab_keys):
            button = QPushButton(i18n.tr(key))
            button.setObjectName("nav")
            button.setProperty("navActive", False)
            button.setAccessibleName(i18n.tr(key))
            button.clicked.connect(lambda _=False, i=index: self.nav_selected.emit(i))
            nav_layout.addWidget(button)
            self._nav_buttons.append(button)
        layout.addWidget(nav)

        layout.addStretch(1)

        # --- destra: telemetria compatta + repo/licenza + toggle + guida ---
        right = QHBoxLayout()
        right.setSpacing(6)
        self.telemetry_label = QLabel("")
        self.telemetry_label.setObjectName("monoMuted")
        self.telemetry_label.setToolTip(i18n.tr("shell.telemetry.hint"))
        self.repo_button = QPushButton(i18n.tr("shell.repo"))
        self.repo_button.setObjectName("flat")
        self.repo_button.setToolTip(i18n.tr("shell.repo.hint"))
        self.repo_button.setAccessibleName(i18n.tr("shell.repo.hint"))
        self.repo_button.clicked.connect(self.repo_requested.emit)
        self.theme_button = QPushButton()
        self.theme_button.setObjectName("flat")
        self.theme_button.setToolTip(i18n.tr("shell.theme.toggle"))
        self.theme_button.clicked.connect(self.theme_toggled.emit)
        self.language_button = QPushButton()
        self.language_button.setObjectName("flat")
        self.language_button.setToolTip(i18n.tr("shell.lang.toggle"))
        self.language_button.clicked.connect(self.language_toggled.emit)
        self.help_button = QPushButton(i18n.tr("shell.help"))
        self.help_button.setObjectName("flat")
        self.help_button.setFixedWidth(30)
        self.help_button.setToolTip(i18n.tr("shell.help.hint"))
        self.help_button.setAccessibleName(i18n.tr("shell.help.hint"))
        self.help_button.clicked.connect(self.help_requested.emit)
        right.addWidget(self.telemetry_label)
        right.addWidget(self.repo_button)
        right.addWidget(self.theme_button)
        right.addWidget(self.language_button)
        right.addWidget(self.help_button)
        layout.addLayout(right)

    # ------------------------------------------------------------- stato
    def set_active(self, index: int) -> None:
        """Evidenzia la voce di navigazione attiva."""
        for position, button in enumerate(self._nav_buttons):
            active = position == index
            button.setProperty("navActive", active)
            button.style().unpolish(button)
            button.style().polish(button)

    def set_telemetry(self, text: str) -> None:
        """Aggiorna l'indicatore compatto (endpoint, code, risorse)."""
        self.telemetry_label.setText(text)

    def set_theme(self, name: str) -> None:
        self.theme_button.setText(i18n.tr(f"shell.theme.{name}"))
        self.theme_button.setAccessibleName(i18n.tr("shell.theme.toggle"))

    def set_language(self, code: str) -> None:
        self.language_button.setText(i18n.tr(f"shell.lang.{code}"))
        self.language_button.setAccessibleName(i18n.tr("shell.lang.toggle"))

    # ------------------------------------------------------------ lingua
    def retranslate(self) -> None:
        self.brand_label.setText(i18n.tr("shell.brand"))
        self.menu_button.setToolTip(i18n.tr("shell.menu"))
        self.menu_button.setAccessibleName(i18n.tr("shell.menu"))
        for button, key in zip(self._nav_buttons, self._tab_keys):
            text = i18n.tr(key)
            button.setText(text)
            button.setAccessibleName(text)
        self.telemetry_label.setToolTip(i18n.tr("shell.telemetry.hint"))
        self.repo_button.setText(i18n.tr("shell.repo"))
        self.repo_button.setToolTip(i18n.tr("shell.repo.hint"))
        self.repo_button.setAccessibleName(i18n.tr("shell.repo.hint"))
        self.theme_button.setToolTip(i18n.tr("shell.theme.toggle"))
        self.theme_button.setAccessibleName(i18n.tr("shell.theme.toggle"))
        self.language_button.setToolTip(i18n.tr("shell.lang.toggle"))
        self.language_button.setAccessibleName(i18n.tr("shell.lang.toggle"))
        self.help_button.setText(i18n.tr("shell.help"))
        self.help_button.setToolTip(i18n.tr("shell.help.hint"))
        self.help_button.setAccessibleName(i18n.tr("shell.help.hint"))


class Toast(QFrame):
    """Notifica compatta: auto-dismiss per info/successo, chiusura per errori."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("toast")
        self.setProperty("toastKind", "info")
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 8, 8)
        layout.setSpacing(8)
        self.message_label = QLabel("")
        self.message_label.setObjectName("toastText")
        self.message_label.setWordWrap(True)
        self.message_label.setMaximumWidth(360)
        self.close_button = QPushButton("×")
        self.close_button.setObjectName("toastClose")
        self.close_button.setFixedSize(22, 22)
        self.close_button.setAccessibleName(i18n.tr("shell.toast.dismiss"))
        self.close_button.clicked.connect(self.hide)
        layout.addWidget(self.message_label, 1)
        layout.addWidget(self.close_button, 0, Qt.AlignmentFlag.AlignTop)
        self.setVisible(False)

    def show_message(self, text: str, kind: str = "info") -> None:
        """Mostra la notifica; `kind` in {info, success, warn, danger}."""
        self.message_label.setText(text)
        self.setProperty("toastKind", kind)
        self.style().unpolish(self)
        self.style().polish(self)
        # gli errori restano fino alla chiusura manuale
        self.close_button.setVisible(kind == "danger")
        self.adjustSize()
        self.setVisible(True)
        self.raise_()


class ToastHost(QWidget):
    """Contenitore delle notifiche: le ancora in basso a destra."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.toast = Toast(self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.toast)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._dismiss)
        if parent is not None:
            parent.installEventFilter(self)

    # ------------------------------------------------------------- eventi
    def eventFilter(self, obj, event) -> bool:  # noqa: ANN001
        if event.type() == QEvent.Type.Resize and obj is self.parent():
            self._reposition()
        return super().eventFilter(obj, event)

    def _reposition(self) -> None:
        parent = self.parentWidget()
        if parent is None:
            return
        self.adjustSize()
        x = max(parent.width() - self.width() - 16, 0)
        y = max(parent.height() - self.height() - 16, 0)
        self.move(x, y)
        self.raise_()

    # ------------------------------------------------------------- azioni
    def notify(self, text: str, kind: str = "info") -> None:
        """Mostra una notifica con auto-dismiss (4s) per info/successo."""
        self.toast.show_message(text, kind)
        self.adjustSize()
        self._reposition()
        if kind == "danger":
            self._timer.stop()
        else:
            self._timer.start(TOAST_TIMEOUT_MS)

    def _dismiss(self) -> None:
        self.toast.hide()

    def retranslate(self) -> None:
        self.toast.close_button.setAccessibleName(i18n.tr("shell.toast.dismiss"))
