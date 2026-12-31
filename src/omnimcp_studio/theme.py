"""Design tokens e foglio di stile (Cyber-Editorial Precision).

Questo modulo e' l'unica fonte dei colori dell'interfaccia: corrisponde alle
variabili semantiche CSS del design system (`:root`, `[data-theme="dark"]`,
`[data-theme="light"]`).  Qt non supporta le custom properties, quindi i token
vivono qui e il foglio di stile viene costruito da essi: nessun colore e'
scritto a mano nei componenti, nei grafici o nei canvas.

I valori con alpha usano il formato Qt ``#AARRGGBB`` (equivalente delle
``rgba(...)`` del design system: alpha 0.12 -> ``1F``).

Token definiti (stessi nomi del design system, con prefisso Python):

    superfici   bg, panel, field, surface3, glass, media_badge
    bordi       border_subtle, border, focus, glow
    testo       text, muted, faint, on_accent, on_media
    accenti     accent, accent_hover, accent_press, cyan, magenta
    stato       success, success_bg, warn, warn_bg, danger, danger_bg,
                info, info_bg
    grafici     chart1, chart2, chart3, chart_area1, chart_area2, chart_grid
    editor      editor_gutter_bg, editor_line_active
    misure      radius_sm, radius_md, radius_lg, radius_pill,
                control_h, cta_h
"""

from __future__ import annotations

from string import Template

from PySide6.QtGui import QFont

# --------------------------------------------------------------- tipografia
FONT_STACK = "Inter, Segoe UI, Noto Sans, sans-serif"
MONO_STACK = "JetBrains Mono, Cascadia Mono, Consolas, ui-monospace, monospace"

FONT_SANS = ["Inter", "Segoe UI", "Noto Sans", "Arial"]
FONT_MONO = ["JetBrains Mono", "Cascadia Mono", "Consolas", "Courier New"]

# ------------------------------------------------------------------- token
#: Tema scuro (`:root` / `[data-theme="dark"]`).
DARK: dict[str, str] = {
    # superfici
    "bg": "#090b10",
    "panel": "#0f131c",
    "field": "#161b28",
    "surface3": "#1e2536",
    "glass": "#D60f131c",          # rgba(15, 19, 28, 0.84)
    "media_badge": "#CC090b10",     # rgba(9, 11, 16, 0.80)
    # bordi
    "border_subtle": "#1F94a3b8",  # rgba(148, 163, 184, 0.12)
    "border": "#3894a3b8",         # rgba(148, 163, 184, 0.22)
    "focus": "#38bdf8",
    "glow": "#3838bdf8",           # rgba(56, 189, 248, 0.22)
    # testo
    "text": "#f1f5f9",
    "muted": "#94a3b8",
    "faint": "#64748b",
    "on_accent": "#ffffff",
    "on_media": "#f8fafc",
    # accenti
    "accent": "#6366f1",
    "accent_hover": "#818cf8",
    "accent_press": "#4f46e5",
    "cyan": "#06b6d4",
    "magenta": "#ec4899",
    # stato
    "success": "#10b981",
    "success_bg": "#2410b981",     # rgba(16, 185, 129, 0.14)
    "warn": "#f59e0b",
    "warn_bg": "#24f59e0b",        # rgba(245, 158, 11, 0.14)
    "danger": "#ef4444",
    "danger_bg": "#24ef4444",      # rgba(239, 68, 68, 0.14)
    "info": "#38bdf8",
    "info_bg": "#2438bdf8",        # rgba(56, 189, 248, 0.14)
    # grafici
    "chart1": "#818cf8",
    "chart2": "#10b981",
    "chart3": "#06b6d4",
    "chart_area1": "#29818cf8",    # rgba(129, 140, 248, 0.16)
    "chart_area2": "#1F10b981",    # rgba(16, 185, 129, 0.12)
    "chart_grid": "#2194a3b8",     # rgba(148, 163, 184, 0.13)
    # editor
    "editor_gutter_bg": "#0c1018",
    "editor_line_active": "#1A6366f1",  # rgba(99, 102, 241, 0.10)
    # selezione
    "selection": "#2938bdf8",      # rgba(56, 189, 248, 0.16)
    "selection_text": "#e0f2fe",
}

#: Tema chiaro (`[data-theme="light"]`).
LIGHT: dict[str, str] = {
    # superfici
    "bg": "#f4f6fa",
    "panel": "#ffffff",
    "field": "#eef2f7",
    "surface3": "#e2e8f0",
    "glass": "#E0ffffff",          # rgba(255, 255, 255, 0.88)
    "media_badge": "#CC0f172a",    # rgba(15, 23, 42, 0.80)
    # bordi
    "border_subtle": "#140f172a",  # rgba(15, 23, 42, 0.08)
    "border": "#290f172a",         # rgba(15, 23, 42, 0.16)
    "focus": "#0891b2",
    "glow": "#2E0891b2",           # rgba(8, 145, 178, 0.18)
    # testo
    "text": "#0f172a",
    "muted": "#475569",
    "faint": "#64748b",
    "on_accent": "#ffffff",
    "on_media": "#f8fafc",
    # accenti
    "accent": "#4f46e5",
    "accent_hover": "#4338ca",
    "accent_press": "#3730a3",
    "cyan": "#0891b2",
    "magenta": "#db2777",
    # stato
    "success": "#059669",
    "success_bg": "#1C059669",     # rgba(5, 150, 105, 0.11)
    "warn": "#d97706",
    "warn_bg": "#1Fd97706",        # rgba(217, 119, 6, 0.12)
    "danger": "#dc2626",
    "danger_bg": "#1Cdc2626",      # rgba(220, 38, 68, 0.11)
    "info": "#0284c7",
    "info_bg": "#1C0284c7",        # rgba(2, 132, 199, 0.11)
    # grafici
    "chart1": "#4f46e5",
    "chart2": "#059669",
    "chart3": "#0891b2",
    "chart_area1": "#1F4f46e5",    # rgba(79, 70, 229, 0.12)
    "chart_area2": "#1A059669",    # rgba(5, 150, 105, 0.10)
    "chart_grid": "#170f172a",     # rgba(15, 23, 42, 0.09)
    # editor
    "editor_gutter_bg": "#f8fafc",
    "editor_line_active": "#124f46e5",  # rgba(79, 70, 229, 0.07)
    # selezione
    "selection": "#1F0284c7",      # rgba(2, 132, 199, 0.12)
    "selection_text": "#0c4a6e",
}

THEMES: dict[str, dict[str, str]] = {"dark": DARK, "light": LIGHT}

#: Misure (stesse del design system).
METRICS: dict[str, int] = {
    "radius_sm": 6,
    "radius_md": 10,
    "radius_lg": 14,
    "radius_pill": 9999,
    "control_h": 36,
    "cta_h": 46,
    "topbar_h": 48,
    "footer_h": 28,
    "row_h": 44,
    "header_h": 38,
}

_current = "light"
_observers: list = []


# ------------------------------------------------------------------ helpers
def current_theme() -> str:
    """Nome del tema attivo (`dark` o `light`)."""
    return _current


def set_current(name: str) -> None:
    """Imposta il tema attivo (senza riapplicare il foglio di stile)."""
    global _current
    _current = name if name in THEMES else "light"


def tokens() -> dict[str, str]:
    """Token semantici del tema attivo."""
    return dict(THEMES[_current])


def token(name: str) -> str:
    """Un singolo token del tema attivo (con fallback sul tema scuro)."""
    return THEMES[_current].get(name) or DARK.get(name, "#ff00ff")


def metric(name: str) -> int:
    """Misura del design system (raggi, altezze)."""
    return METRICS.get(name, 0)


def on_change(callback) -> None:
    """Registra un callback invocato a ogni cambio tema (ricalcolo grafici)."""
    if callback not in _observers:
        _observers.append(callback)


def _notify() -> None:
    for callback in list(_observers):
        try:
            callback()
        except Exception:  # noqa: BLE001 - un listener non deve fermare il tema
            pass


def chart_palette(theme_name: str | None = None, default: str = "light") -> dict:
    """Colori per i grafici QtCharts, coerenti con i token del tema."""
    palette = THEMES.get(theme_name or _current, THEMES[default])
    return {
        "series": [
            palette["chart1"],
            palette["chart2"],
            palette["chart3"],
            palette["accent"],
            palette["cyan"],
            palette["magenta"],
        ],
        "axis": palette["muted"],
        "grid": palette["chart_grid"],
        "background": palette["panel"],
        "text": palette["text"],
        "muted": palette["muted"],
        "accent": palette["accent"],
        "teal": palette["cyan"],
        "warn": palette["warn"],
        "danger": palette["danger"],
        "ok": palette["success"],
        "area1": palette["chart_area1"],
        "area2": palette["chart_area2"],
    }


def mono_font(size: int = 10, bold: bool = False) -> QFont:
    """Font monospace con cifre tabulari (identificatori, telemetria, contatori)."""
    font = QFont()
    font.setFamilies(FONT_MONO)
    font.setPointSize(size)
    font.setBold(bold)
    try:  # cifre tabulari: larghezza costante dei numeri
        font.setFeature(QFont.Tag("tnum"), 1)
    except Exception:  # noqa: BLE001 - il font di sistema puo' non supportarlo
        pass
    return font


def sans_font(size: int = 10, bold: bool = False) -> QFont:
    """Font sans-serif per la UI."""
    font = QFont()
    font.setFamilies(FONT_SANS)
    font.setPointSize(size)
    font.setBold(bold)
    return font


# ------------------------------------------------------------- foglio stile
_QSS = Template("""
QWidget {
    font-family: $sans;
    font-size: 13px;
    color: $text;
}
QMainWindow, QDialog, QWizard, QWizardPage {
    background: $bg;
    color: $text;
}
QFrame[frameShape="4"], QFrame[frameShape="5"] {
    color: $border_subtle;
    background: $border_subtle;
    max-height: 1px;
    border: none;
}
QLabel#subtitle {
    color: $muted;
    font-size: 11px;
    font-weight: 600;
}
QScrollArea {
    background: transparent;
    border: none;
}
QScrollArea > QWidget > QWidget {
    background: transparent;
}
QToolTip {
    background: $panel;
    color: $text;
    border: 1px solid $border;
    padding: 4px 6px;
}

QFrame#topbar {
    background: $panel;
    border-bottom: 1px solid $border_subtle;
}
QFrame#card {
    background: $panel;
    border: 1px solid $border_subtle;
    border-radius: $radius_md;
}
QFrame#gutter {
    background: $editor_gutter_bg;
    border-right: 1px solid $border_subtle;
}
QFrame#editor {
    background: $panel;
    border: 1px solid $border;
    border-radius: $radius_md;
}
QFrame#editorToolbar {
    background: $field;
    border-bottom: 1px solid $border_subtle;
}
QFrame#editorFooter {
    background: $field;
    border-top: 1px solid $border_subtle;
}
QPushButton#editorAction {
    background: transparent;
    color: $muted;
    border: 1px solid $border_subtle;
    border-radius: $radius_sm;
    height: 28px;
    padding: 0 10px;
    font-size: 11px;
    font-weight: 600;
}
QPushButton#editorAction:hover { background: $surface3; color: $text; border-color: $border; }
QPushButton#editorAction:focus { border-color: $focus; }
QFrame#toast {
    background: $glass;
    border: 1px solid $border;
    border-left: 3px solid $info;
    border-radius: $radius_md;
}
QFrame#toast[toastKind="success"] { border-left-color: $success; }
QFrame#toast[toastKind="warn"] { border-left-color: $warn; }
QFrame#toast[toastKind="danger"] { border-left-color: $danger; }
QLabel#toastText { color: $text; }
QPushButton#toastClose {
    background: transparent;
    border: none;
    color: $muted;
    height: 22px;
    padding: 0;
    font-weight: 700;
}
QPushButton#toastClose:hover { color: $text; }

QLabel { background: transparent; }
QLabel#muted { color: $muted; font-size: 11px; }
QLabel#faint { color: $faint; font-size: 11px; }
QLabel#mono {
    font-family: $mono;
    font-size: 11px;
}
QLabel#monoMuted {
    font-family: $mono;
    font-size: 11px;
    color: $muted;
}
QLabel#h1 { font-size: 20px; font-weight: 700; }
QLabel#h2 { font-size: 15px; font-weight: 600; }
QLabel#kicker {
    color: $muted;
    font-size: 11px;
    font-weight: 700;
}
QLabel#pillSuccess, QLabel#pillWarn, QLabel#pillDanger,
QLabel#pillInfo, QLabel#pillNeutral {
    font-family: $mono;
    font-size: 11px;
    font-weight: 600;
    border-radius: $radius_pill;
    padding: 2px 8px;
}
QLabel#pillSuccess { color: $success; background: $success_bg; }
QLabel#pillWarn { color: $warn; background: $warn_bg; }
QLabel#pillDanger { color: $danger; background: $danger_bg; }
QLabel#pillInfo { color: $info; background: $info_bg; }
QLabel#pillNeutral { color: $muted; background: $field; }

QGroupBox {
    background: $panel;
    border: 1px solid $border_subtle;
    border-radius: $radius_md;
    margin-top: 16px;
    padding: 10px 12px 12px 12px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 10px;
    padding: 0 4px;
    color: $muted;
}

QTabWidget::pane {
    border: 1px solid $border_subtle;
    border-radius: $radius_md;
    background: $panel;
    top: -1px;
}
QTabBar::tab {
    background: transparent;
    color: $muted;
    border: none;
    border-bottom: 2px solid transparent;
    padding: 8px 14px;
}
QTabBar::tab:selected { color: $text; border-bottom: 2px solid $accent; }
QTabBar::tab:hover { color: $text; }

QHeaderView::section {
    background: $field;
    color: $muted;
    padding: 6px 8px;
    border: none;
    border-right: 1px solid $border_subtle;
    border-bottom: 1px solid $border_subtle;
    font-size: 11px;
    font-weight: 600;
}
QTableWidget, QTableView, QTreeWidget, QListWidget {
    background: $panel;
    alternate-background-color: $field;
    border: 1px solid $border_subtle;
    border-radius: $radius_md;
    gridline-color: $border_subtle;
    selection-background-color: $selection;
    selection-color: $selection_text;
    outline: none;
}
QTableWidget::item, QTreeWidget::item, QListWidget::item { padding: 4px 6px; }
QTreeWidget::branch { background: transparent; }

QPushButton {
    background: $field;
    color: $text;
    border: 1px solid $border;
    border-radius: $radius_sm;
    height: $control_h;
    padding: 0 12px;
    font-weight: 600;
}
QPushButton:hover { background: $surface3; border-color: $accent; }
QPushButton:pressed { background: $accent_press; color: $on_accent; }
QPushButton:focus { border-color: $focus; background: $surface3; }
QPushButton:disabled { color: $faint; background: $field; border-color: $border_subtle; }
QPushButton#primary {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 $accent, stop:1 $cyan);
    color: $on_accent;
    border: 1px solid $accent;
    height: $cta_h;
    padding: 0 18px;
    font-weight: 700;
}
QPushButton#primary:hover { border-color: $focus; }
QPushButton#primary:pressed { background: $accent_press; }
QPushButton#primary:disabled { background: $field; color: $faint; border-color: $border_subtle; }
QPushButton#flat {
    background: transparent;
    color: $muted;
    border: 1px solid transparent;
}
QPushButton#flat:hover { background: $field; color: $text; border-color: $border_subtle; }
QPushButton#flat:checked {
    background: $surface3;
    color: $accent;
    border-color: $border;
}
QPushButton#danger {
    background: $danger_bg;
    color: $danger;
    border: 1px solid $danger;
    height: $control_h;
    padding: 0 14px;
    font-weight: 700;
}
QPushButton#danger:hover { background: $danger; color: $on_accent; }
QPushButton#danger:disabled { background: $field; color: $faint; border-color: $border_subtle; }
QPushButton#dangerCta {
    background: $danger_bg;
    color: $danger;
    border: 1px solid $danger;
    height: $cta_h;
    padding: 0 18px;
    font-weight: 700;
}
QPushButton#dangerCta:hover { background: $danger; color: $on_accent; }
QPushButton#nav {
    background: transparent;
    color: $muted;
    border: none;
    border-bottom: 2px solid transparent;
    border-radius: 0;
    height: 46px;
    padding: 0 14px;
}
QPushButton#nav:hover { color: $text; background: $field; }
QPushButton#nav:focus { color: $text; border-bottom: 2px solid $focus; }
QPushButton#nav[navActive="true"] { color: $text; border-bottom: 2px solid $accent; }
QPushButton#segment {
    background: transparent;
    color: $muted;
    border: none;
    border-right: 1px solid $border;
    border-radius: 0;
    height: $control_h;
    padding: 0 14px;
    font-weight: 600;
}
QPushButton#segment:hover { background: $field; color: $text; }
QPushButton#segment[segmentActive="true"] {
    background: $surface3;
    color: $accent;
    border-right: 1px solid $border;
}

QLineEdit, QComboBox, QSpinBox {
    background: $field;
    color: $text;
    border: 1px solid $border;
    border-radius: $radius_sm;
    height: 34px;
    padding: 0 10px;
    selection-background-color: $selection;
    selection-color: $selection_text;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border-color: $focus;
    background: $panel;
}
QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled { color: $faint; }
QComboBox::drop-down { border: none; width: 20px; }
QComboBox QAbstractItemView {
    background: $panel;
    border: 1px solid $border;
    selection-background-color: $selection;
    selection-color: $selection_text;
    outline: none;
}
QSpinBox::up-button, QSpinBox::down-button { width: 16px; border: none; }

QTextEdit, QPlainTextEdit {
    background: $panel;
    color: $text;
    border: 1px solid $border;
    border-radius: $radius_sm;
    padding: 8px 10px;
    selection-background-color: $selection;
    selection-color: $selection_text;
}
QTextEdit:focus, QPlainTextEdit:focus { border-color: $focus; }

QCheckBox, QRadioButton { spacing: 8px; }
QCheckBox::indicator, QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid $border;
    background: $field;
}
QCheckBox::indicator { border-radius: 4px; }
QRadioButton::indicator { border-radius: 8px; }
QCheckBox::indicator:checked {
    background: $accent;
    border-color: $accent;
}
QRadioButton::indicator:checked {
    width: 8px;
    height: 8px;
    border-radius: 8px;
    background: $accent;
    border: 4px solid $field;
}
QCheckBox:focus, QRadioButton:focus { color: $focus; }

QProgressBar {
    background: $field;
    border: 1px solid $border_subtle;
    border-radius: $radius_sm;
    color: $muted;
    height: 8px;
    text-align: center;
}
QProgressBar::chunk { background: $accent; border-radius: $radius_sm; }

QScrollBar:vertical { background: transparent; width: 10px; margin: 0; }
QScrollBar::handle:vertical { background: $surface3; border-radius: 5px; min-height: 24px; }
QScrollBar::handle:vertical:hover { background: $border; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 0; }
QScrollBar::handle:horizontal { background: $surface3; border-radius: 5px; min-width: 24px; }
QScrollBar::handle:horizontal:hover { background: $border; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }

QSplitter::handle { background: $border_subtle; }
QSplitter::handle:horizontal { width: 1px; }
QSplitter::handle:vertical { height: 1px; }

QMenuBar { background: $panel; color: $text; padding: 4px; }
QMenuBar::item { padding: 6px 10px; border-radius: 8px; }
QMenuBar::item:selected { background: $field; }
QMenu {
    background: $panel;
    border: 1px solid $border;
    border-radius: $radius_md;
    padding: 6px;
}
QMenu::item { padding: 7px 22px; border-radius: 8px; }
QMenu::item:selected { background: $selection; color: $selection_text; }
QMenu::separator { height: 1px; background: $border_subtle; margin: 5px 6px; }

QStatusBar {
    background: $panel;
    color: $muted;
    border-top: 1px solid $border_subtle;
}
QStatusBar::item { border: none; }
QMessageBox { background: $panel; }
QMessageBox QLabel { color: $text; }
""")


def stylesheet(theme_name: str | None = None) -> str:
    """Foglio di stile costruito dai token del tema richiesto."""
    palette = THEMES.get(theme_name or _current, LIGHT)
    values = dict(palette)
    values["sans"] = FONT_STACK
    values["mono"] = MONO_STACK
    for key, value in METRICS.items():
        values[key] = f"{value}px"
    return _QSS.substitute(values)


def apply(app, name: str, force: bool = False) -> None:
    """Applica il tema all'applicazione e notifica gli osservatori.

    A runtime si cambia solo il foglio di stile: ricreare lo stile Fusion
    (``setStyle``) dopo l'avvio puo' distruggere le finestre dell'applicazione,
    quindi viene fatto una sola volta con ``force=True``.
    """
    set_current(name)
    app.setStyleSheet(stylesheet(name))
    style_name = app.style().objectName().lower() if app.style() is not None else ""
    if force or style_name != "fusion":
        app.setStyle("Fusion")
    _notify()
