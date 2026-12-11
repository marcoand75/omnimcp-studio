# User interface

The UI follows the **Cyber-Editorial Precision (2026)** standard: crisp `1px`
structural layout, `8pt` grid, uniform `36px` control height (`46px` for the
primary CTA), `7fr/5fr` master-detail split (collapsing to a single column below
`1024px`), and native **dual theme (`light` / `dark`)** + **dual language (`it` / `en`)**
support.

## 1. Shell and navigation (`ui/shell.py`)

- **Top bar (`48px`)**: menu button (`≡`), brand + version on the left, center
  navigation tabs (6 views), compact endpoint telemetry and quick theme/language
  toggles on the right.
- **Footer (`28px`)**: build stamp (`version · source/executable · date`), service
  status (`stopped` / `running` / `operation in progress`), queue counter,
  progress bar and synthetic job state.
- **Notifications (toast)**: `ToastHost` anchored at the bottom-right with `4s`
  auto-dismiss for info/success and manual close for errors.

## 2. Panels

| Panel | Structure / notes |
|---|---|
| **Dashboard** | Master-detail: left column with controls (single primary CTA *Start server*), 6 **tiles** (3 static + 3 temporal with sparklines), sortable **Server statistics** and **Recent activity** tables with status pills; right column with **Service monitoring**, **Server detail**, and **Usage** (percentage bars, donut chart, **Most used tools**). |
| **MCP servers** | Master-detail: search box with `QLineEdit.setClearButtonEnabled`, sortable table with *Active* status pill, single-server actions (*Index*, *Rebuild*), right-hand **Server detail** panel with selection guardrails. |
| **Configuration** | Three tabs (`mcp-servers.json`, `.env`, `mcp-servers.env`) powered by `CodeEditor`: `40px` toolbar (*Copy*, *Validate*, *Format*), line-number gutter, line/character counters, live validation badge (`.json` and `KEY=VALUE`), `.bak` backups on save. |
| **Operations** | Master-detail: scrollable left action groups (Environment, Index, Server, Tools) with progress bar and guardrails; right sticky **Process output** console with error highlighting. |
| **Log** | Text filter, `SegmentedGroup` level selector (*All* / *Info* / *Warning* / *Errors*), *Auto-scroll* toggle, *Clear*, *Save log…*, informative empty state. |
| **Settings** | Master-detail: scrollable left form panels (General, Model provider, Paths, Server, Behaviour) on an explicit grid; right live **Preview** and **Local models** panel with guardrails. |

## 3. Theme (`theme.py`)

Every color comes strictly from the semantic tokens in `theme.py` (no hardcoded
hex values in widgets or charts):

- **Light** (`light`, default): canvas `#f4f6fa`, surfaces `#ffffff` / `#eef2f7`,
  text `#0f172a`, **Indigo** (`#4f46e5`) and **Cyan** (`#0891b2`) accents.
- **Dark** (`dark`): canvas `#090b10`, surfaces `#0f131c` / `#161b28`,
  text `#f1f5f9`, **Indigo** (`#6366f1`) and **Cyan** (`#06b6d4`) accents.
- Switch themes from the **Top bar** toggle, **View → Theme**, or **Settings →
  General**: applied at runtime by swapping the QSS and notifying observers
  (`theme.on_change`, refreshing charts and log colors).

## 4. Internationalization (`i18n.py`)

- Full `it` / `en` dictionaries with verified key parity and locale-aware
  formatting for numbers (`fmt_number`), times (`fmt_time`), dates
  (`fmt_datetime`) and durations (`fmt_duration`).
- Every view, menu, top bar, toast, prerequisite page and wizard implements
  `retranslate()`, called by `MainWindow` on language change without discarding
  unsaved edits in configuration editors.

## 5. Icon (`icon.py`)

Generated procedurally: 6 nodes linked to a hub with an amber gradient.
- Used for the window, tray and executable (`resources/icon.ico`);
- `save_resources()` writes `resources/icon.png` and `resources/icon.ico`.

## 6. System tray and closing

- Tray available only when `QSystemTrayIcon.isSystemTrayAvailable()`.
- Context menu: Show / Hide / Quit.
- Closing with tray enabled → hides to tray with notification; disabled →
  dialog with **Exit app / Minimize to tray / Cancel** and a *"Do not ask again
  (minimize to tray)"* checkbox.

## 7. First run: prerequisite check and setup wizard

On startup (`app.main`) `check_prerequisites()` (`firstrun.py`) checks 7 components:
bundled engine, deployment folder, `omnimcp.exe`, `uv`, `mcp-servers.json`,
`OPENAI_API_KEY`, writable data folder.

- **Check page** (`ui/first_run.py` → `PrereqPage`): shown if any check fails;
  lists `OK` / `MISSING` with details and offers *Re-check*, *Setup wizard…*,
  *Continue anyway* and *Quit*.
- **Setup wizard** (`SetupWizard`, 5 pages): language, environment (`uv sync`
  with live log), `mcp-servers.json`, essential `.env` configuration, summary.
- Writes `setup_completed: true` to `%LOCALAPPDATA%\OmniMCP-Studio\state.json`.
- `python -m omnimcp_studio --check` prints the check without opening the GUI
  (`exit 1` only on critical failures); `--setup` forces the wizard.

## 8. Dashboard data (Qdrant-free)

The dashboard reads `mcp-servers.json` and the live OmniMCP process log, so it
remains available even while the server holds the `qdrant_data` lock:
- **Tiles**: active, ignored, configured servers; **requests served** (`POST /mcp`),
  **tools executed** and **session errors** with temporal sparklines.
- **Usage**: percentage bars, donut chart and **Most used tools** table.
- **Server statistics** and **Recent activity**: sortable tables using numeric/time
  `SortItem` and `StatusPillDelegate`.

## 9. Reusable widgets (`ui/widgets.py`)

| Component | Use |
|---|---|
| `Tile` / `Sparkline` | KPI tile with optional QPainter mini-chart |
| `StatusPill` / `StatusPillDelegate` | semantic badge in cards and table cells |
| `SegmentedGroup` | segmented radio group (`36px`) |
| `CodeEditor` | monospace editor with `40px` toolbar, gutter, counters and validation badge |
| `configure_table` / `SortItem` / `mutate_table` | sortable `44px/38px` tables with tabular monospace columns |
| `sync_splitter_orientation` | automatic single-column collapse below `1024px` |
| `make_pie_chart` / `make_bar_chart` | QtCharts themed from active design tokens |
