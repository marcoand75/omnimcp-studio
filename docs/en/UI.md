# User interface

## 1. Panels

| Panel | Shortcuts / notes |
|---|---|
| Dashboard | status bar with status pill and quick actions, 6 **tiles** with sparklines, **percentage bars** active/ignored, pie chart, **most used tools** (from the log), per-server statistics table, operations table |
| MCP servers | filter with `QLineEdit.setClearButtonEnabled`, "Active" column (checkbox), tool count from index |
| Configuration | three tabs (json/env/env), validation on save, `.bak` backup, JSON formatting |
| Operations | 4 sections: Environment, Index, Server, Tools + progress bar |
| Log | text/level filters, automatic scrolling, saving, monospace font |
| Settings | 5 sections, each with an explanatory hint: General (language, theme), Model provider (OpenAI/local, engine, device, profile), Paths (deployment), Server (transport/host/port), Behaviour (automatic/manual start, refresh, tray) |

## 2. Theme

- **Light** (default): cool neutral background, green accent.
- **Dark**: near-black background, panels `#111823`, green/teal accents.
- Theme change from **Visualizza → Tema** or Settings → Appearance: applied at
  runtime (stylesheet only, without recreating the Fusion style or closing the app).
- CSS in `src/omnimcp_studio/theme.py`; every control has a hover/pressed/focus/disabled state
  and the tables define `alternate-background-color` to stay readable.

## 3. Internationalization

- Strings in `src/omnimcp_studio/i18n.py`, `it` / `en` dictionary.
- `tr("key")` to use a string; the active language is `i18n.translator.language`.
- Each view implements `retranslate()`; `MainWindow` calls it on all of them on language change.
- To add a string: insert it in the `it` table **and** in `en`, then call `retranslate()`
  in the view that uses it (or `refresh_data()` if the value is calculated).

## 4. Icon

Generated via code (`src/omnimcp_studio/icon.py`): 6 nodes connected to a hub, amber gradient.
- used for window, tray and build (`resources/icon.ico`);
- `save_resources()` rewrites `resources/icon.png` and `resources/icon.ico`.

## 5. System tray (tray)

- available only if `QSystemTrayIcon.isSystemTrayAvailable()` (in headless sessions it is absent:
  in that case closing asks for confirmation, without the "minimize to tray" option);
- context menu: show / hide / exit;
- *"Riduci a icona alla chiusura"* option in Settings → Comportamento.

## 6. Closing

- Tray option enabled → the app hides (notification).
- Tray option disabled → dialog with **Esci dall'app / Riduci a icona / Annulla**
  (two choices if the tray is not available) and a "do not ask again" checkbox.

## 7. Status and progress

- Status bar: **build stamp** (`version · source/executable · date`), service status
  (stopped / running / operation in progress), progress bar and latest message. The
  stamp shows which code is running: editing the source does not change an already
  running process.

- Status bar: service status (stopped / running / operation in progress),
  progress bar, last message.
- The bar is hidden with the server started: `Runner.ready` is emitted when the log
  confirms that the service is listening.

## 8. First run: prerequisite check and setup wizard

On startup (`app.main`) the app runs `check_prerequisites()` (`firstrun.py`) over
seven components: bundled engine, deployment folder, `omnimcp.exe`, `uv`,
`mcp-servers.json`, `OPENAI_API_KEY`, writable data folder.

- **Check page** (`ui/first_run.py` → `PrereqPage`): shown when a check fails. It
  lists OK/MISSING entries with details and offers *Re-check*, *Setup wizard…*,
  *Continue anyway* (disabled when a critical prerequisite is missing) and *Quit*.
- **Setup wizard** (`SetupWizard`, 5 pages):
  1. welcome + language choice (IT/EN);
  2. environment: deployment folder, creation from `vendor/omnimcp` when missing
     and `uv sync` (with a live log of the process);
  3. servers: creation of `mcp-servers.json` (from the engine template or empty);
  4. essential configuration: API key, endpoint, models, index name, Qdrant folder
     → written to `.env`;
  5. summary.
- At the end the wizard saves `setup_completed: true` in the state file
  (`%LOCALAPPDATA%\OmniMCP-Studio\state.json`): later launches open the main
  window directly.
- `python -m omnimcp_studio --check` prints the check without opening the UI
  (exit 1 only for critical prerequisites); `--setup` forces the wizard.

## 9. Dashboard data (Qdrant-free)

The dashboard no longer reads the Qdrant index: statistics come from the
configuration file (`mcp-servers.json`) and from the live log of the OmniMCP
process, so they stay available even while the server is running.

**Tiles**: active, ignored and configured servers (configuration file),
**requests served** (`POST /mcp`, counted in the uvicorn log), **tools executed**
(background tasks started by the router) and session errors, with sparklines on the
temporal metrics.

**Usage**: percentage bars for active/ignored, a pie chart and the **Most used tools**
table (tool, server, calls, last used), fed by the
Processing background tool task ... for tool 'X' on server 'Y' log lines.

**Per-server statistics**: one row for every configured server with state, type,
tools seen this session (`[server] Found N tools`) and target.

## 10. Visual style and widgets

The theme (`src/omnimcp_studio/theme.py`) is generated from tokens shared by the
light and dark variants, in a *monitoring dashboard* style: cool neutral
background, panels with thin borders and rounded corners, green accent, large
values with inline units.
Reusable components (`src/omnimcp_studio/ui/widgets.py`):
| Component | Use |
|---|---|
| `Tile` | monitor tile: uppercase label, big value, unit, hint, sparkline |
| `Sparkline` | compact line/area chart for time series (QPainter, no dependency) |
| `RingGauge` | progress ring with the percentage in the middle |
| `Card` | compact title/value/hint card |
| `make_bar_chart` / `make_pie_chart` | QtCharts charts using the theme palette |
Consistency rules: sparklines only for genuinely temporal metrics (served requests,
executed tools, errors); tiles without history keep no sparkline; numeric table values
are center-aligned.

`make_bar_chart` remains available for ad-hoc charts; the dashboard only uses
`make_pie_chart` (active/ignored split) and the sparkline tiles.
