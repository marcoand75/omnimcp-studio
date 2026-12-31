# User interface

The UI follows the **Cyber-Editorial Precision (2026)** standard: crisp `1px`
structural layout, `8pt` grid, uniform `36px` control height (`46px` for the
primary CTA), `7fr/5fr` master-detail split (collapsing to a single column below
`1024px`), and native **dual theme (`light` / `dark`)** + **dual language (`it` / `en`)**
support.

## 1. Shell and navigation (`ui/shell.py`)

- **Top bar (`48px`)**: menu button (`≡`), brand + version on the left, center
  navigation tabs (6 views), compact endpoint telemetry, clickable `marcoand75 · MIT`
  badge, quick theme/language toggles, and **`?`** (*Quick Guide, updates & attributions*) button on the right.
- **Footer (`28px`)**: build stamp (`version · source/executable · date · Marco Andreacchio (MIT)`),
  service status (`stopped` / `running` / `operation in progress`), queue counter,
  progress bar and synthetic job state.
- **Notifications (toast)**: `ToastHost` anchored at the bottom-right with `4s`
  auto-dismiss for info/success and manual close for errors.

## 2. Panels

| Panel | Structure / notes |
|---|---|
| **Dashboard** | Master-detail: hero status bar, 6 **KPI tiles**, 3 `QtCharts` charts (calls per server, 24h hourly series, success/error split), 8-column **Server statistics** table, **Most used tools**, **Recent activity** tab, and **Server detail** panel fed by `GET /health` + `GET /stats` (plus offline `usage_stats.json`). |
| **MCP servers** | Master-detail: search box with `QLineEdit.setClearButtonEnabled`, sortable 8-column table powered by cached stats (never blocking Qdrant), and per-server actions (*Index*, *Rebuild*). |
| **Configuration** | Three tabs (`mcp-servers.json`, `.env`, `mcp-servers.env`) with `CodeEditor`, unsaved `*` indicator, discard confirmation, `40px` toolbar, live validation, and `.bak` backups. |
| **Operations** | Master-detail: 4 scrollable action groups (Environment, Index, Server with *Restart*, Tools) and ANSI-stripped **Process output** console. |
| **Log** | Ring buffer (`deque(maxlen=10000)`), category and level filters (`SegmentedGroup`), live counters, font zoom (`A-`/`A+`), copy visible lines, *Auto-scroll*, *Clear*, and *Save log…*. |
| **Settings** | Master-detail: **Local / LAN / Custom** access mode (default `127.0.0.1`), optional API token (`OMNIMCP_AUTH_TOKEN` Show/Generate stored in `.env`), close behavior (*Ask / Tray / Exit*), live connection status + *Test*, **Preview**, and **Local models**. |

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

## 6. System tray, single instance and closing

- Tray available only when `QSystemTrayIcon.isSystemTrayAvailable()`, featuring a
  dynamic status dot (`running` green, `external` cyan, `working` amber, `error`
  red, `stopped` gray).
- Context menu: live status, Show / Hide, Start / Stop / Restart, Copy URL, Quit.
  Handles **single left-click only** (`Trigger`) to avoid double activation.
- Single-instance guard (`QLocalServer` / `QLocalSocket`): a second launch wakes
  the existing window (even when hidden in tray) and exits immediately.
- Configurable close behavior (`close_behavior`: `ask`, `tray`, `exit`): in `ask`
  mode the dialog offers **Exit app / Minimize to tray / Cancel** with a
  *"Remember my choice"* checkbox.

## 7. First run: prerequisite check and setup wizard

On startup (`app.main`) `check_prerequisites()` (`firstrun.py`) checks 7 components:
bundled engine, deployment folder, `omnimcp.exe`, `uv`, `mcp-servers.json`,
`OPENAI_API_KEY`, writable data folder.

- **Check page** (`ui/first_run.py` → `PrereqPage`): shown if any check fails;
  lists `OK` / `MISSING` with details and offers *Re-check*, *Setup wizard…*,
  *Continue anyway* and *Quit*.
- **Setup wizard** (`SetupWizard`, 5 pages): language, environment (`uv sync`
  with live log), `mcp-servers.json`, essential `.env` configuration (allows local
  OpenAI-compatible endpoints without requiring `OPENAI_API_KEY`), summary.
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
