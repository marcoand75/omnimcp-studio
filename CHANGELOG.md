# Changelog

Tutte le modifiche rilevanti al progetto. Formato ispirato a
[Keep a Changelog](https://keepachangelog.com/).
Versionamento **SemVer** (`MAJOR.MINOR.PATCH`, tag `vX.Y.Z`): il processo di
rilascio è descritto in [`docs/RELEASE.md`](docs/RELEASE.md).
All notable changes to this project. Format inspired by
[Keep a Changelog](https://keepachangelog.com/). **SemVer** versioning
(`MAJOR.MINOR.PATCH`, tags `vX.Y.Z`): the release process is described in
[`docs/en/RELEASE.md`](docs/en/RELEASE.md).

Le voci della sezione non ancora rilasciata sono bilingui (italiano con
traduzione inglese annidata).
Entries in the unreleased section are bilingual (Italian with a nested English
translation).

## [1.2.2] - 2026-12-31

### Aggiunto / Added
- **Syntax highlighting & `Ctrl+S` (`ui/widgets.py`, `ui/config_editor.py`)**: nuovo `ConfigSyntaxHighlighter` (JSON e `.env`, incluso `{env:VAR}`, sensibile al cambio tema), scorciatoia `Ctrl+S` e controllo `has_unsaved_changes()` alla chiusura.
  - *EN:* **Syntax highlighting & `Ctrl+S` (`ui/widgets.py`, `ui/config_editor.py`)**: added theme-aware `ConfigSyntaxHighlighter` for JSON and `.env` (including `{env:VAR}`), `Ctrl+S` save shortcut, and `has_unsaved_changes()` exit guard.
- **Vista Server a 8 colonne (`ui/servers_view.py`)**: aggiunte colonne `Esecuzioni`, `Errori`, `Latenza`, `Ultimo uso`, dettagli completi nel pannello destro (incluso ultimo tool/errore), rimosso titolo duplicato e selezione automatica prima riga.
  - *EN:* **8-column Servers view (`ui/servers_view.py`)**: added `Calls`, `Errors`, `Latency`, `Last used`, full right-hand detail card (including last tool/error), removed duplicate heading, and auto-selected first row.
- **Controlli output & scheda Info in Impostazioni (`ui/operations_view.py`, `ui/settings_view.py`)**: pulsanti *Copia*/*Pulisci* nell'header output processo, colorazione unificata `[ERROR]`/`[WARNING]`/`info`, e scheda *Informazioni e Aggiornamenti* in Impostazioni (versione, crediti, *Aggiornamenti…*, *Sito web*, *GitHub*).
  - *EN:* **Output controls & Settings Info card (`ui/operations_view.py`, `ui/settings_view.py`)**: *Copy*/*Clear* buttons in process output header, unified `[ERROR]`/`[WARNING]`/`info` coloring, and *About and Updates* card in Settings.
- **Wizard & Prerequisiti (`ui/first_run.py`, `theme.py`)**: indicatore *Passo X di 5* nel `SetupWizard`, colonna *Dettaglio* estesa senza scrollbar orizzontale e separatori `QWizard` integrati nel tema scuro.
  - *EN:* **Wizard & Prerequisites polish (`ui/first_run.py`, `theme.py`)**: *Step X of 5* subtitle in `SetupWizard`, stretched *Detail* column (no horizontal scrollbar), and dark-theme-aware `QWizard` separators.

### Modificato / Changed
- **Ottimizzazione Dashboard (`ui/dashboard.py`, `theme.py`)**: cache `_last_chart_sig` sui grafici (zero flicker durante il polling a 5 s), stile `dangerCta` per il pulsante *Ferma* quando attivo e stile `:disabled` dedicato per i pulsanti `danger`.
  - *EN:* **Dashboard optimization (`ui/dashboard.py`, `theme.py`)**: chart signature caching (`_last_chart_sig`, zero 5s polling flicker), `dangerCta` style on active *Stop* button, and dimmed `:disabled` style for `danger` buttons.

### Corretto / Fixed
- **Runner (`runner.py`)**: eliminato doppio `QTimer` in `restart_serve()`, riconosciuto `[ERROR]` in `_emit()`, inoltrati gli esiti di `run_local_apply_env()` a `LogBus`.
  - *EN:* **Runner (`runner.py`)**: eliminated duplicate `QTimer` in `restart_serve()`, recognized `[ERROR]` in `_emit()`, and forwarded `run_local_apply_env()` output to `LogBus`.
- **Chiave i18n e mnemonic Qt (`ui/servers_view.py`, `i18n.py`)**: corretta chiave `dash.last_tool` → `dash.detail.last_tool` e rimosso `&` dal titolo `QGroupBox` *Informazioni e Aggiornamenti*.
  - *EN:* **i18n key & Qt mnemonic (`ui/servers_view.py`, `i18n.py`)**: fixed `dash.last_tool` → `dash.detail.last_tool` and removed `&` from `QGroupBox` title *About and Updates*.

## [1.2.1] - 2026-12-31

### Aggiunto / Added
- **Aggiornamento diretto verificato da GitHub (`updater.py`, `app.py`)**: rilevamento automatico degli asset ufficiali (`-win64.zip` e `-win64-setup.exe`), verifica checksum SHA-256 e applicazione sicura in-app preservando `state.json`, cartella `omnimcp/` e modelli locali.
  - *EN:* **Verified GitHub in-app updater (`updater.py`, `app.py`)**: automatic asset detection (`-win64.zip` / `-win64-setup.exe`), SHA-256 verification, and safe binary replacement preserving `state.json`, `omnimcp/`, and local models.
- **Autore, licenza e guida rapida sempre visibili (`ui/shell.py`, `app.py`, `i18n.py`)**: badge cliccabile `marcoand75 · MIT` e pulsante guida rapida `?` nella top bar, più attribuzione autore nella barra di stato e finestra **Guida rapida & Attribuzioni**.
  - *EN:* **Always-visible author, license & quick guide (`ui/shell.py`, `app.py`, `i18n.py`)**: clickable `marcoand75 · MIT` badge and `?` quick guide button in the top bar, plus author/MIT footer stamp and **Quick Guide & Attributions** dialog.
- **Sito progetto & CI Installer (`site/download.html`, `.github/workflows/release.yml`, `README.it.md`)**: nuova pagina `download.html` conforme a `SITE_STANDARD.md` v2.1, README italiano in bundle con l'app e build automatica di Inno Setup installer `.exe` + ZIP portatile su GitHub Releases.
  - *EN:* **Project site & Installer CI (`site/download.html`, `.github/workflows/release.yml`, `README.it.md`)**: dedicated `download.html` page under `SITE_STANDARD.md` v2.1, bundled Italian README, and CI packaging of both Inno Setup `.exe` installer and portable ZIP on GitHub Releases.

### Modificato / Changed
- **Motore sincronizzato `omnimcp-engine v0.3.1`** (`vendor/omnimcp/`): aggiornati fallback versione (`mcp_server.py`), `.env.example`, `THIRD-PARTY-NOTICES.txt` e documentazione tecnica bilingue.
  - *EN:* **Synced `omnimcp-engine v0.3.1`** (`vendor/omnimcp/`): updated version fallback (`mcp_server.py`), `.env.example`, `THIRD-PARTY-NOTICES.txt`, and bilingual technical docs.

### Corretto / Fixed
- **Leggibilità grafici Dashboard e accenti italiani (`ui/widgets.py`, `ui/dashboard.py`, `i18n.py`)**: risolta l'elisione della legenda del grafico ad anello (`AlignBottom`, etichette compatte) e dell'asse X 24h (`02..22`), e corretti gli apostrofi ASCII residui (`più`, `è`, `già`, `Attività`, `Modalità`, `Qualità`, `velocità`, `sì`).
  - *EN:* **Dashboard chart labels & Italian typography (`ui/widgets.py`, `ui/dashboard.py`, `i18n.py`)**: eliminated donut legend truncation (`AlignBottom` + concise labels) and 24h X-axis truncation (`02..22`), and fixed remaining ASCII apostrophes in Italian UI strings.
- **SetupWizard compatibile con endpoint locali senza API key (`ui/first_run.py`)**: il wizard consente di completare `ConfigPage` quando è impostato `OPENAI_BASE_URL` anche con `OPENAI_API_KEY` vuota.
  - *EN:* **SetupWizard local endpoint support (`ui/first_run.py`)**: allows completing `ConfigPage` when `OPENAI_BASE_URL` is configured without requiring an API key.
- **Screenshot pubblici anonimizzati (`tools/capture_screenshots.py`)**: mascherati i percorsi locali/utente temporanei e ripristinato lo stato coerente *Ferma / Riavvia* sulla Dashboard negli screenshot dimostrativi.
  - *EN:* **Clean anonymized screenshots (`tools/capture_screenshots.py`)**: masked temporary workspace/user paths and fixed consistent running-server hero controls in demo captures.

## [Unreleased]

### Aggiunto / Added

### Modificato / Changed

### Corretto / Fixed

## [1.2.0] - 2026-12-31

### Aggiunto / Added
- **Dashboard completamente ridisegnata** (`ui/dashboard.py`, `ui/widgets.py`, `monitor.py`): hero bar, 6 KPI, 3 grafici `QtCharts` (chiamate per server, serie oraria 24h, distribuzione errori/successi), tabella per-MCP a 8 colonne, classifica tool più usati, scheda attività, pannello dettaglio server e lettore offline `usage_stats.json` combinato con polling HTTP live `GET /health` + `GET /stats` (`StatusPoller`).
  - *EN:* **Redesigned Dashboard** (`ui/dashboard.py`, `ui/widgets.py`, `monitor.py`): hero bar, 6 KPIs, 3 `QtCharts` charts (calls per server, 24h hourly series, error/success split), 8-column per-MCP table, top tools ranking, activity tab, server detail panel, and offline `usage_stats.json` fallback combined with non-blocking HTTP `GET /health` + `GET /stats` polling (`StatusPoller`).
- **Impostazioni rete e sicurezza semplificate** (`ui/settings_view.py`, `config.py`): modalità accesso **Locale / LAN / Personalizzato**, gestione token API opzionale (`OMNIMCP_AUTH_TOKEN` con Mostra/Genera salvato solo in `.env`), comportamento alla chiusura (`ask` / `tray` / `exit`), stato connessione live con pulsante *Test*, URL locali/LAN e snippet pronti per OpenCode, Claude/Cursor e `curl`.
  - *EN:* **Simplified network & security settings** (`ui/settings_view.py`, `config.py`): **Local / LAN / Custom** access mode, optional API token (`OMNIMCP_AUTH_TOKEN` with Show/Generate saved only in `.env`), close behavior (`ask` / `tray` / `exit`), live connection status with *Test* button, local/LAN URLs, and ready-to-copy snippets for OpenCode, Claude/Cursor, and `curl`.
- **Tray icon di stato e finestra singola** (`icon.py`, `app.py`): pallino di stato dinamico nell'angolo dell'icona (in esecuzione / esterno / avvio / errore / fermo), menu contestuale completo (mostra/nascondi, avvia/ferma/riavvia, copia URL, esci), guardia di istanza singola tramite `QLocalServer` / `QLocalSocket` (risveglia la finestra nascosta nella tray invece di duplicare processi) e gestione solo clic singolo (`Trigger`).
  - *EN:* **Status-dot tray icon & single-instance guard** (`icon.py`, `app.py`): dynamic corner status dot (running / external / working / error / stopped), full context menu (show/hide, start/stop/restart, copy URL, quit), `QLocalServer` / `QLocalSocket` single-instance guard (wakes the tray-hidden window instead of duplicating processes), and single-click (`Trigger`) handling only.
- **Controllo aggiornamenti e attribuzioni in app** (`updater.py`, `app.py`, `i18n.py`): menu *Aiuto* arricchito (Sito/Documentazione, Repository, Release, OmniMCP Engine, Controlla aggiornamenti via GitHub API senza dipendenze extra) e finestra *Informazioni* HTML cliccabile con crediti completi (Marco Andreacchio / `marcoand75`, OmniMCP Engine, upstream `milkymap/omnimcp` © Ibrahima BA, MIT).
  - *EN:* **In-app update checker & visible attributions** (`updater.py`, `app.py`, `i18n.py`): enriched *Help* menu (Website/Docs, Repository, Releases, OmniMCP Engine, Check for updates via stdlib GitHub API) and rich clickable *About* dialog with full credits (Marco Andreacchio / `marcoand75`, OmniMCP Engine, upstream `milkymap/omnimcp` © Ibrahima BA, MIT).
- **Miglioramenti viste operative** (`ui/logs_view.py`, `ui/servers_view.py`, `ui/config_editor.py`, `ui/operations_view.py`, `doctor.py`, `runner.py`): ring buffer `deque(maxlen=10000)` con filtri categoria/livello, contatori live, `A-`/`A+` e copia visibili; tabella server a 8 colonne senza bloccare Qdrant; indicatore `*` per file non salvati e conferma scarto; pulsante *Riavvia*; avvio con `--skip-index` quando l'indice esiste; controlli `OMNIMCP_AUTH_TOKEN` e `/health` in `doctor.py`.
  - *EN:* **Operational view improvements** (`ui/logs_view.py`, `ui/servers_view.py`, `ui/config_editor.py`, `ui/operations_view.py`, `doctor.py`, `runner.py`): `deque(maxlen=10000)` log buffer with category/level filters, live counters, `A-`/`A+`, and copy visible; non-blocking 8-column servers table; dirty `*` indicator and discard confirmation; *Restart* action; default `--skip-index` startup when index exists; `OMNIMCP_AUTH_TOKEN` and `/health` checks in `doctor.py`.
- **Motore sincronizzato `omnimcp-engine v0.3.0`** (`vendor/omnimcp/`): include `index_cache.py`, `usage.py`, `/health`, `/stats`, `OMNIMCP_AUTH_TOKEN`, `--skip-index`, timeout ZMQ, fix `CancelledError` Python 3.12+ e `vendor/omnimcp/NOTICE.md`.
  - *EN:* **Synced `omnimcp-engine v0.3.0`** (`vendor/omnimcp/`): includes `index_cache.py`, `usage.py`, `/health`, `/stats`, `OMNIMCP_AUTH_TOKEN`, `--skip-index`, ZMQ safety timeout, Python 3.12+ `CancelledError` fix, and `vendor/omnimcp/NOTICE.md`.
- **Governance, installer e distribuzione** (`THIRD-PARTY-NOTICES.txt`, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `.github/`, `packaging/installer/OmniMCP-Studio.iss`, `packaging/version_info.txt`, `scripts/build-installer.ps1`, `docs/RELEASE_NOTES/1.2.0.md`): template Issue/PR, `dependabot.yml`, script Inno Setup 6, metadati versione EXE Windows e licenze MIT copiate accanto all'eseguibile.
  - *EN:* **Governance, installer & distribution** (`THIRD-PARTY-NOTICES.txt`, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `.github/`, `packaging/installer/OmniMCP-Studio.iss`, `packaging/version_info.txt`, `scripts/build-installer.ps1`, `docs/RELEASE_NOTES/1.2.0.md`): Issue/PR templates, `dependabot.yml`, Inno Setup 6 installer script, Windows EXE version resource, and MIT notices bundled next to the executable.

### Modificato / Changed
- **Host predefinito sicuro (`config.py`)**: allineato il default di `AppPaths.host` a `127.0.0.1` (coerente con `reset_to_defaults()` e la documentazione); la modalità LAN resta attivabile con un clic dalle Impostazioni.
  - *EN:* **Secure default host (`config.py`)**: aligned `AppPaths.host` default to `127.0.0.1` (matching `reset_to_defaults()` and docs); LAN mode remains a single click away in Settings.
- **Testo `close.remember` (`i18n.py`)**: chiarito in *"Ricorda la mia scelta"* / *"Remember my choice"* (vale sia per *Esci* sia per *Riduci a icona*).
  - *EN:* **Clearer `close.remember` label (`i18n.py`)**: updated to *"Remember my choice"* (applies to both *Exit* and *Minimize to tray*).
- **Sito progetto (`site/`)**: screenshot rigenerati dalla GUI `v1.2.0` (temi Scuro e Chiaro), statistiche aggiornate (`stats.js`), standard `SITE_STANDARD.md` v2.1, fix ramo `master` in `site.config.json`.
  - *EN:* **Project site (`site/`)**: refreshed screenshots captured from the `v1.2.0` UI (Dark and Light), updated metrics (`stats.js`), `SITE_STANDARD.md` v2.1, and `master` branch note fix in `site.config.json`.

### Corretto / Fixed
- **Crash/blocchi indicizzazione & avvio server**: propagazione completa delle correzioni di `omnimcp-engine v0.3.0` (`CancelledError`, timeout ZMQ, `isError=True`, `list_running_servers()`).
  - *EN:* **Indexing & server startup fixes**: integrated all `omnimcp-engine v0.3.0` fixes (`CancelledError`, ZMQ timeout, `isError=True`, `list_running_servers()`).
- **Doppie icone / istanze duplicate**: risolto tramite `QLocalServer` single-instance e gestione del solo clic singolo sulla tray icon.
  - *EN:* **Duplicate tray icons / instances**: prevented via `QLocalServer` single-instance guard and single-click-only tray activation.
- **Workflow GitHub Pages (`pages.yml`)**: corretto `type:` -> `types:` nel trigger `pull_request`.
  - *EN:* **GitHub Pages workflow (`pages.yml`)**: fixed `type:` -> `types:` in `pull_request` trigger.

## [1.1.0] - 2026-12-11

### Aggiunto / Added
- **Shell Cyber-Editorial Precision (2026)** (`theme.py`, `ui/shell.py`, `ui/widgets.py`):
  top bar `48px` con navigazione centrata, telemetria compatta e toggle rapidi
  tema/lingua; footer `28px` con stato coda/job; notifiche toast (`ToastHost`)
  in basso a destra; `CodeEditor` con toolbar `40px`, gutter numeri di riga,
  contatori e badge di validazione live; `SegmentedGroup` (`36px`), `StatusPill`,
  `StatusPillDelegate` e tabelle ordinabili con `SortItem` e cifre tabulari;
  layout master-detail `7fr/5fr` con collasso automatico sotto `1024px`.
  - *EN:* **Cyber-Editorial Precision (2026) shell** (`theme.py`, `ui/shell.py`,
    `ui/widgets.py`): `48px` top bar with centered navigation, compact telemetry
    and quick theme/language toggles; `28px` footer with queue/job state;
    bottom-right toast notifications (`ToastHost`); `CodeEditor` with `40px`
    toolbar, line-number gutter, counters and live validation badge;
    `SegmentedGroup` (`36px`), `StatusPill`, `StatusPillDelegate` and sortable
    tables with `SortItem` and tabular figures; `7fr/5fr` master-detail layout
    collapsing below `1024px`.
- **Modelli locali in app** (`src/omnimcp_studio/local_models.py`, Impostazioni →
  Provider modelli): scelta provider OpenAI/locale, motore di inferenza (llama.cpp
  precompilato / ollama / vLLM), dispositivo CPU/GPU e tre profili a consumo crescente
  — 1 Leggero CPU: LFM2.5-Embedding-350M Q8 + LFM3-1.7B Q4 (~1,4 GB, ~2 GB RAM, nessuna
  VRAM); 2 Medio: descrittore Q6 (~1,8 GB, ~3 GB); 3 Pesante GPU: Qwen2.5-7B Q4 (~5 GB,
  8 GB VRAM). Installazione automatica (binario + GGUF in
  `%LOCALAPPDATA%\OmniMCP-Studio\local-llm`), "Applica al progetto" scrive gli endpoint
  locali (embedding :8081, chat :8082) nel `.env` della deployment preservando le chiavi
  esistenti, avvio/stop dei due server OpenAI-compatibili dal Runner. Anche da CLI:
  `python -m omnimcp_studio --local-install|--local-serve|--local-plan`.
  - *EN:* **In-app local models** (`src/omnimcp_studio/local_models.py`, Settings →
    Model provider): OpenAI/local provider choice, inference engine (prebuilt
    llama.cpp / ollama / vLLM), CPU/GPU device and three profiles with increasing
    footprint — 1 Light CPU: LFM2.5-Embedding-350M Q8 + LFM3-1.7B Q4 (~1.4 GB, ~2 GB
    RAM, no VRAM); 2 Medium: Q6 descriptor (~1.8 GB, ~3 GB); 3 Heavy GPU: Qwen2.5-7B Q4
    (~5 GB, 8 GB VRAM). Automatic install (binary + GGUF into
    `%LOCALAPPDATA%\OmniMCP-Studio\local-llm`), "Apply to project" writes the local
    endpoints (embedding :8081, chat :8082) into the deployment `.env` preserving the
    existing keys, start/stop of the two OpenAI-compatible servers from the Runner.
    Also from the CLI:
    `python -m omnimcp_studio --local-install|--local-serve|--local-plan`.
- **Percorso config da deployment alternativa**: `AppPaths.omnimcp_dir` resta il default
  e la modalità locale può essere attivata senza toccare i file esistenti.
  - *EN:* **Deployment-independent config**: `AppPaths.omnimcp_dir` stays the default and
    the local mode can be enabled without touching the existing files.
- Dashboard: tabella **"Statistiche per server"** (stato, tipo, tool indicizzati,
  operazioni della sessione, target) e tabella **Operazioni** estesa (ora,
  operazione, esito, durata, dettaglio dall'ultimo messaggio di fase) con
  riepilogo delle operazioni di sessione.
  - *EN:* Dashboard: **"Server statistics"** table (state, type, indexed tools,
    session operations, target) and extended **Operations** table (time,
    operation, outcome, duration, detail from the latest phase message) with a
    session operations summary.
- Impostazioni: riquadro **"Avvio del servizio"** con scelta *Automatico/Manuale*
  (`start_mode` nello stato dell'app): con Automatico il server OmniMCP viene
  avviato all'apertura dell'interfaccia.
  - *EN:* Settings: **"Service start"** section with an *Automatic/Manual*
    choice (`start_mode` in the app state): with Automatic the OmniMCP server
    starts when the UI opens.
- `scripts/check-multi-connection.py`: verifica automatica che il server HTTP
  accetti connessioni multiple in ingresso (client sequenziali, contemporanei e
  sessioni sovrapposte).
  - *EN:* `scripts/check-multi-connection.py`: automated verification that the
    HTTP server accepts multiple incoming connections (sequential, concurrent
    and overlapping clients).
- Primo avvio: pagina di controllo dei prerequisiti (`firstrun.py`) — motore
  incorporato, cartella deployment, `omnimcp.exe`, `uv`, `mcp-servers.json`,
  `OPENAI_API_KEY`, cartella dati scrivibile; sette controlli con esito
  critico/opzionale.
  - *EN:* first-run prerequisite check page — bundled engine, deployment folder,
    `omnimcp.exe`, `uv`, `mcp-servers.json`, `OPENAI_API_KEY`, writable data
    folder; seven checks with critical/optional outcome.
- Configurazione guidata (`ui/first_run.py`, 5 pagine): scelta lingua, cartella
  deployment con creazione da `vendor/omnimcp` + `uv sync` (log live),
  creazione di `mcp-servers.json`, salvataggio in `.env` di chiavi/modelli/
  indice/Qdrant, riepilogo; al termine imposta `setup_completed` nello stato.
  - *EN:* setup wizard (`ui/first_run.py`, 5 pages): language choice, deployment
    folder with creation from `vendor/omnimcp` + `uv sync` (live log), creation
    of `mcp-servers.json`, keys/models/index/Qdrant saved to `.env`, summary;
    it sets `setup_completed` in the state file.
- Opzioni a riga di comando: `python -m omnimcp_studio --check` (stampa il
  controllo dei prerequisiti; exit 1 solo se un controllo è critico) e
  `--setup` (apre la configurazione guidata).
  - *EN:* command line options: `python -m omnimcp_studio --check` (prints the
    prerequisite check; exit 1 only on critical failures) and `--setup`
    (opens the setup wizard).
- Strumenti di rilascio e verifica: `scripts/release.ps1` (bump SemVer),
  `scripts/changelog-notes.ps1` (note di rilascio dal CHANGELOG),
  `scripts/setup.ps1` (bootstrap utente), `scripts/smoke-headless.ps1` +
  `scripts/smoke_headless.py` (smoke headless usato dai workflow).
  - *EN:* release and verification tooling: `scripts/release.ps1` (SemVer bump),
    `scripts/changelog-notes.ps1` (release notes from the CHANGELOG),
    `scripts/setup.ps1` (user bootstrap), `scripts/smoke-headless.ps1` +
    `scripts/smoke_headless.py` (headless smoke test used by the workflows).
- Workflow GitHub: `.github/workflows/ci.yml` (verifiche a ogni push/PR) e
  `.github/workflows/release.yml` (build + zip + sha256 + GitHub Release al
  push di un tag `vX.Y.Z`).
  - *EN:* GitHub workflows: `.github/workflows/ci.yml` (checks on every push/PR)
    and `.github/workflows/release.yml` (build + zip + sha256 + GitHub Release
    on pushing a `vX.Y.Z` tag).
- Documentazione bilingue: `README.md` (IT/EN), mirror inglesi `docs/en/*` di
  tutti i documenti, nuovo `docs/RELEASE.md` (+ `docs/en/RELEASE.md`), indice
  bilingue `docs/README.md`, modello `.env.example` bilingue.
  - *EN:* bilingual documentation: `README.md` (IT/EN), English mirrors
    `docs/en/*` for every document, new `docs/RELEASE.md` (+ `docs/en/RELEASE.md`),
    bilingual index `docs/README.md`, bilingual `.env.example` template.
- **Sito di progetto statico (`site/`) & GitHub Pages** (`.github/workflows/pages.yml`,
  `tools/site_update.ps1`, `tools/check_site.py`): sito bilingue IT/EN a 6 pagine
  secondo `docs/SITE_STANDARD.md` v2.0 con tema Dark/Light, galleria UI filtrabile,
  diagramma architetturale interattivo, comparativa modelli locali e collegamenti
  espliciti a OmniMCP Engine (`https://marcoand75.github.io/omnimcp-engine/`).
  - *EN:* **Static project website (`site/`) & GitHub Pages** (`.github/workflows/pages.yml`,
    `tools/site_update.ps1`, `tools/check_site.py`): 6-page bilingual IT/EN site
    following `docs/SITE_STANDARD.md` v2.0 with Dark/Light themes, filterable UI
    gallery, interactive architecture diagram, local model tier comparison and
    direct links to OmniMCP Engine (`https://marcoand75.github.io/omnimcp-engine/`).
- Metadati di pubblicazione in `pyproject.toml`: autore, URL (home, repository,
  issues, changelog), parole chiave e classificatori.
  - *EN:* publishing metadata in `pyproject.toml`: author, URLs (home,
    repository, issues, changelog), keywords and classifiers.

### Modificato / Changed
- **Pagina Impostazioni riorganizzata**: da 6 riquadri a 4 (Generale con lingua e tema,
  Percorsi, Server, Comportamento con avvio automatico/manuale, aggiornamento e tray),
  ognuno con una nota che spiega a cosa serve; combo localizzate
  ("Italiano/English", "Chiaro/Scuro"), campi con larghezza minima e checkbox su riga
  singola (non si sovrappone più alle sezioni).
  - *EN:* **Settings page reorganized**: from 6 sections to 4 (General with language
    and theme, Paths, Server, Behaviour with automatic/manual start, refresh and
    tray), each with an explanatory hint; localized combo boxes
    ("Italiano/English", "Chiaro/Scuro"), controls with minimum widths and a
    single-line checkbox row (no longer overlaps the sections).
- **Dashboard senza Qdrant**: rimosse tutte le statistiche che richiedevano l'accesso
  all'indice (tool indicizzati, vettori, copertura indice, tool per server) perché non
  disponibili mentre il server OmniMCP è attivo. Nuovi dati, tutti da file di
  configurazione e log live: tile **richieste servite** (`POST /mcp`), **tool
  eseguiti** (task in background), errori di sessione, **barre percentuali**
  attivi/ignorati, torta, tabella **Tool più usati** (tool, server, esecuzioni,
  ultimo uso) e tool rilevati in sessione per server (`[server] Found N tools`).
  - *EN:* **Dashboard without Qdrant**: removed every statistic that required index
    access (indexed tools, vectors, index coverage, tools per server) because they
    are unavailable while the OmniMCP server runs. New data, all from the
    configuration file and the live log: **served requests** (`POST /mcp`),
    **executed tools** (background tasks) and session error tiles, **percentage
    bars** for active/ignored, pie chart, **Most used tools** table (tool, server,
    calls, last used) and per-server tools seen this session
    (`[server] Found N tools`).
- **Rinnovamento grafico** in stile dashboard di monitoraggio: nuovo design system
  con token condivisi chiaro/scuro (`theme.py`), tema chiaro neutro freddo e tema
  scuro near-black con accenti verde/teal, barre delle tab come pillole, tabelle
  con intestazioni maiuscole, scrollbar sottili, progress bar sottili.
  - *EN:* **Visual refresh** in a monitoring-dashboard style: new design system
    with shared light/dark tokens (`theme.py`), cool neutral light theme and
    near-black dark theme with green/teal accents, pill-shaped tab bar, tables
    with uppercase headers, thin scrollbars, thin progress bars.
- **Dashboard riorganizzata**: hero con pillola di stato e azioni rapide, griglia
  di 6 tile con valori grandi/unità/didascalia e **sparkline** per le metriche
  temporali (errori, tool, operazioni), **anello di copertura indice** con barra,
  grafici QtCharts con la palette del tema, tabella statistiche per server e
  tabella operazioni (ora, operazione, esito, durata, dettaglio).
  - *EN:* **Reorganized dashboard**: hero with status pill and quick actions, grid
    of 6 tiles with big values/units/hints and **sparklines** for temporal metrics
    (errors, tools, operations), **index coverage ring** with progress bar,
    QtCharts using the theme palette, per-server statistics table and operations
    table (time, operation, outcome, duration, detail).
- Nuovi widget riutilizzabili in `ui/widgets.py`: `Tile`, `Sparkline`, `RingGauge`
  (QPainter, senza dipendenze), `make_bar_chart`/`make_pie_chart` tematizzati.
  - *EN:* New reusable widgets in `ui/widgets.py`: `Tile`, `Sparkline`, `RingGauge`
    (QPainter, no extra dependencies), themed `make_bar_chart`/`make_pie_chart`.

### Corretto / Fixed
- **Motore OmniMCP**: rimosso il `RuntimeWarning` di pyzmq ("Proactor event loop
  does not implement add_reader") applicando
  `asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())`
  all'avvio di `index` e `serve` (`src/omnimcp/__init__.py`, entrambe le copie
  `vendor/` e deployment). Il warning era del processo OmniMCP, non di un server
  MCP configurato. Richiede il riavvio del server.
  - *EN:* **OmniMCP engine**: removed the pyzmq `RuntimeWarning` ("Proactor event
    loop does not implement add_reader") by applying
    `asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())`
    when starting `index` and `serve` (`src/omnimcp/__init__.py`, both the
    `vendor/` and deployment copies). The warning came from the OmniMCP process
    itself, not from a configured MCP server. Requires a server restart.
- **Cambio tema**: cambiare tema da *Visualizza → Tema* chiudeva l'applicazione
  (ricreare lo stile Fusion a runtime). Ora il cambio tema è a runtime: si aggiorna
  solo il foglio di stile, senza toccare lo stile (impostato una volta all'avvio).
  - *EN:* **Theme switch**: changing the theme from *View → Theme* closed the
    application (recreating the Fusion style at runtime). Theme changes are now
    runtime-only: the stylesheet is swapped, the style is set once at startup.
- **Configurazione guidata**: il pulsante *Avanti* restava disabilitato sulla prima
  pagina (i campi "obbligatori" di QWizard con le combo). Rimosti i marker
  obbligatori: la disponibilità dei pulsanti passa da `isComplete()` su ogni pagina
  (verificato nello smoke per tutte le pagine, con *Fine* sull'ultima).
  - *EN:* **Setup wizard**: the *Next* button stayed disabled on the first page
    (QWizard mandatory fields with combo boxes). The mandatory markers were
    removed: button availability now comes from `isComplete()` on every page
    (verified in the smoke for all pages, with *Finish* on the last one).
- **Wizard lingua**: `_apply` salvava l'etichetta visualizzata invece del codice
  lingua (`currentText` → `currentData`).
  - *EN:* **Wizard language**: `_apply` saved the displayed label instead of the
    language code (`currentText` → `currentData`).
- **Preparazione pubblicazione (repo privati)**: dalla copia vendored del motore
  togliamo da git `mcp-servers.json` e `mcp_config.json` (contenevano l'elenco
  dei server personali e puntavano a tutto il disco `e:\`) e l'intera cartella
  `.github` del upstream (i workflow `publish.yml`/`tests.yml` pubblicavano su
  PyPI ed eseguivo CI nel repo destinatario); il default della cartella deployment non
  e' piu' un percorso assoluto della macchina di sviluppo ma `<repo>\\omnimcp`
  (override con `OMNIMCP_DIR`).
  - *EN:* **Publication preparation (private repos)**: from the vendored engine copy
    we removed `mcp-servers.json` and `mcp_config.json` from git (they held the
    personal server list pointing at the whole `e:\` drive) and the whole upstream
    `.github` folder (its `publish.yml`/`tests.yml` workflows would publish to
    PyPI and run CI in the receiving repo); the default deployment folder is no longer
    an absolute path of the development machine but `<repo>\\omnimcp`
    (override with `OMNIMCP_DIR`).
- **Timbro di build visibile**: la barra di stato e la finestra Informazioni mostrano
  `versione · sorgente/eseguibile · data` (data piu' recente tra i file del pacchetto
  caricati, o la data dell'eseguibile). Serve a distinguere a colpo d'occhio se
  l'interfaccia aperta corrisponde al codice attuale: modificare il sorgente non
  cambia un processo gia' avviato.
  - *EN:* **Visible build stamp**: the status bar and the About dialog show
    `version · source/executable · date` (the most recent date among the loaded
    package files, or the executable date). It makes it immediately clear whether
    the running UI matches the current code: editing the source does not change an
    already running process.
- **Pagina Impostazioni, fix definitivo**: abbandonato QFormLayout (causa delle
  sovrapposizioni fra etichette e campi) a favore di una griglia esplicita con
  etichette a larghezza fissa e controlli in colonna separata; ogni riquadro ha una
  nota esplicativa. Aggiunto allo smoke test un controllo geometrico che **fallisce se
  due controlli si sovrappongono** (verificato con un caso sintetico), così il
  regressione non può ripresentarsi.
  - *EN:* **Settings page, definitive fix**: dropped QFormLayout (the cause of
    label/field overlaps) for an explicit grid with fixed-width labels and controls in
    a separate column; every panel has an explanatory hint. The smoke test now has a
    geometric check that **fails if two controls overlap** (validated with a synthetic
    case), so the regression cannot silently come back.
- **Pagina Impostazioni**: layout riscritto (etichette allineate, campi con larghezza
  minima, checkbox su riga singola senza sovrapposizioni) e combo localizzate
  ("Italiano/English", "Chiaro/Scuro") invece dei codici grezzi.
  - *EN:* **Settings page**: rewritten layout (aligned labels, min-width controls,
    single-line checkbox row without overlaps) and localized combo boxes
    ("Italiano/English", "Chiaro/Scuro") instead of raw codes.
- **Dashboard - indice bloccato**: la riga di avviso ha ora un'azione *Ferma e
  aggiorna* e mostra l'errore tecnico nel tooltip; `stats.index_stats` supporta
  anche Qdrant remoto (`QDRANT_URL`/`QDRANT_API_KEY`), che elimina il lock
  esclusivo perché server e Studio leggono l'indice via HTTP.
  - *EN:* **Dashboard - locked index**: the warning row now has a *Stop and refresh*
    action and shows the technical error in a tooltip; `stats.index_stats` also
    supports remote Qdrant (`QDRANT_URL`/`QDRANT_API_KEY`), which removes the
    exclusive lock since the server and the Studio read the index over HTTP.
- **Smoke test**: forza una cartella di stato temporanea: in esecuzione diretta
  (`python scripts\smoke_headless.py`) sovrascriveva `state.json` reale
  (percorso deployment, lingua).
  - *EN:* **Smoke test**: forces a temporary state directory: a direct run
    (`python scripts\smoke_headless.py`) was overwriting the real `state.json`
    (deployment path, language).
- **Uscita dall'app**: `AttributeError: 'NoneType' object has no attribute 'flush'`
  nell'eseguibile windowed — `sys.stdout`/`sys.stderr` sono `None` con
  `console=False`: i flush in uscita e la stampa di `--check` sono ora protetti.
  - *EN:* **App exit**: `AttributeError: 'NoneType' object has no attribute 'flush'`
    in the windowed executable — `sys.stdout`/`sys.stderr` are `None` with
    `console=False`: the shutdown flushes and the `--check` output are now guarded.
- Dashboard: usata la struttura reale di `stats.index_stats` (`vector_store`) e
  `config_counts` (nessuna chiave `indexed`): anello e grafici tornano corretti.
  - *EN:* Dashboard: now uses the real structure of `stats.index_stats`
    (`vector_store`) and `config_counts` (no `indexed` key): the ring and charts
    are correct again.
- Grafico a torta: rimosso l'uso di `QPieSlice.setVisible` (assente in PySide6) che
  generava un `AttributeError` all'apertura della dashboard con indice disponibile;
  le fette nulle non vengono più aggiunte.
  - *EN:* Pie chart: removed the use of `QPieSlice.setVisible` (missing in PySide6)
    which raised `AttributeError` when opening the dashboard with an available
    index; empty slices are no longer added.
- `scripts/build.bat` usa lo spec portabile `OmniMCP-Studio.spec` (percorsi
  derivati da `SPECPATH`) e la venv locale `.venv\Scripts\pyinstaller.exe`;
  `CI=1` elimina le pause (utile in GitHub Actions).
  - *EN:* `scripts/build.bat` uses the portable spec `OmniMCP-Studio.spec`
    (paths derived from `SPECPATH`) and the local virtual environment
    `.venv\Scripts\pyinstaller.exe`; `CI=1` disables the pauses (GitHub Actions).
- Commenti degli script batch (`run.bat`, `index.bat`, `start-http.bat`,
  `build.bat`) resi bilingui IT/EN.
  - *EN:* batch script comments (`run.bat`, `index.bat`, `start-http.bat`,
    `build.bat`) are now bilingual IT/EN.
- `i18n.Translator.unsubscribe()`: le viste temporanee (pagina di controllo,
  configurazione guidata) si disiscrivono alla chiusura.
  - *EN:* `i18n.Translator.unsubscribe()`: transient views (check page, setup
    wizard) unsubscribe on close.

### Corretto / Fixed
- `--check` restituisce exit 1 solo per i prerequisiti **critici**: le
  componenti mancanti (deployment, chiavi) non bloccano più l'uso in CI.
  - *EN:* `--check` exits 1 only on **critical** prerequisites: missing
    components (deployment, keys) no longer break the CI exit code.

### Verificato / Verified
- Il server OmniMCP (trasporto HTTP) accetta e risponde a **connessioni multiple
  in ingresso**: verificato con `scripts/check-multi-connection.py` sul server
  attivo — 7 prove su 7 OK (sequenziali, contemporanee, sessioni sovrapposte).
  - *EN:* the OmniMCP server (HTTP transport) accepts and answers **multiple
    incoming connections**: verified with `scripts/check-multi-connection.py`
    against the running server — 7 out of 7 checks OK (sequential, concurrent,
    overlapping sessions).

## [Unreleased]

### Aggiunto / Added
- **Statistiche persistenti per MCP e API HTTP del motore** (`usage.py`, `mcp_server.py`, sincronizzato da OmniMCP Engine v0.2.1): tracciamento atomico su `usage_stats.json` di richieste, ricerche semantiche, esecuzioni/errori/latenza media per ogni server MCP e per ogni tool, serie oraria 24h e ultimi 20 errori; nuovi endpoint HTTP `GET /health` (pubblico) e `GET /stats` (protetto se è impostato un token).
  - *EN:* **Persistent per-MCP stats and engine HTTP API** (`usage.py`, `mcp_server.py`, synced from OmniMCP Engine v0.2.1): atomic `usage_stats.json` tracking of requests, semantic searches, calls/errors/average latency per MCP server and per tool, 24h hourly series and last 20 errors; new `GET /health` (public) and `GET /stats` HTTP endpoints.
- **Autenticazione opzionale per uso in rete** (`OMNIMCP_AUTH_TOKEN`): protegge `/mcp` e `/stats` con `Bearer` o `X-API-Key` lasciando libero `/health`; gestibile da Impostazioni → Server (salvato solo in `.env`, mai in `state.json`).
  - *EN:* **Optional network authentication** (`OMNIMCP_AUTH_TOKEN`): protects `/mcp` and `/stats` via `Bearer` or `X-API-Key` while keeping `/health` public; configurable from Settings → Server (stored only in `.env`, never in `state.json`).
- **Monitor di rete non bloccante** (`src/omnimcp_studio/monitor.py`): polling `/health` e `/stats` in thread dedicato, rilevamento di server già attivi esternamente o in LAN, rilevamento IP LAN reale, pulsante **Copia URL** e guida **Connetti client…** con snippet per OpenCode, Claude/Cursor e curl.
  - *EN:* **Non-blocking network monitor** (`src/omnimcp_studio/monitor.py`): background-thread polling of `/health` and `/stats`, detection of external/LAN instances, automatic LAN IP detection, **Copy URL** button and **Connect client…** guide with OpenCode, Claude/Cursor and curl snippets.
- **Dashboard con statistiche per ogni MCP e grafici**: 6 KPI (Server attivi, Tool indicizzati, Richieste/Ricerche, Tool eseguiti, Errori, Latenza media), 3 grafici QtCharts (esecuzioni per server MCP, attività ultime 24h, stato server), tabella server a 8 colonne ordinabili, dettaglio server selezionato, storico visibile anche a server fermo da `usage_stats.json`.
  - *EN:* **Dashboard with per-MCP statistics and charts**: 6 KPIs (Active servers, Indexed tools, Requests/Searches, Tool calls, Errors, Avg latency), 3 QtCharts (calls per MCP server, last 24h activity, server state share), 8-column sortable servers table, selected server detail panel, and offline history from `usage_stats.json`.
- **Tray potenziato e Log riorganizzati**: icona tray con pallino di stato (verde/ciano/ambra/grigio), menu completo (Avvia/Ferma/Riavvia/Copia URL/Mostra/Nascondi/Esci), buffer log circolare (`10000` righe), filtro per categoria + livello, contatori live, `A-`/`A+`, copia visibili e `NO_COLOR=1`.
  - *EN:* **Upgraded tray and logs**: tray icon with status dot (green/cyan/amber/gray), full service menu (Start/Stop/Restart/Copy URL/Show/Hide/Quit), bounded log ring buffer (`10000` lines), category + level filters, live counters, `A-`/`A+`, copy visible and `NO_COLOR=1`.
- **Editor configurazione**: descrizioni semplici per ogni file, indicatore `*` per modifiche non salvate e conferma prima di ricaricare dal disco.
  - *EN:* **Configuration editor**: plain-language help per file, `*` dirty tab indicator and confirmation before discarding unsaved edits on reload.

### Modificato / Changed
- **Impostazioni semplificate**: scelta guidata *Solo questo PC (`127.0.0.1`)* / *Rete locale LAN (`0.0.0.0`)* / *Personalizzato*, token API opzionale con *Mostra/Genera*, comportamento alla chiusura esplicito (*Chiedi ogni volta / Riduci a icona / Esci completamente*), anteprima connessione live con *Testa connessione*.
  - *EN:* **Simplified Settings**: guided *This PC only (`127.0.0.1`)* / *Local network LAN (`0.0.0.0`)* / *Custom* access mode, optional API token with *Show/Generate*, explicit close behavior (*Ask every time / Minimize to tray / Quit completely*), live connection preview with *Test connection*.
- **Motore sincronizzato**: `vendor/omnimcp` e `omnimcp/` allineati a OmniMCP Engine v0.2.1 (+ `usage.py`, `/health`, `/stats`, `OMNIMCP_AUTH_TOKEN`, timeout ZMQ di sicurezza e rilevamento `isError=True`).
  - *EN:* **Synced engine**: `vendor/omnimcp` and `omnimcp/` aligned to OmniMCP Engine v0.2.1 (+ `usage.py`, `/health`, `/stats`, `OMNIMCP_AUTH_TOKEN`, ZMQ safety timeout and `isError=True` detection).
- **Bundle PyInstaller**: `OmniMCP-Studio.spec` include ora i sorgenti `vendor/omnimcp` (esclusi cache e file personali) per il wizard al primo avvio dall'eseguibile distribuito.
  - *EN:* **PyInstaller bundle**: `OmniMCP-Studio.spec` now bundles `vendor/omnimcp` sources (excluding caches and personal files) so the packaged executable's first-run wizard works standalone.

### Corretto / Fixed
- **Bug chiusura/tray**: cliccando *Esci* con *"Ricorda la mia scelta"* attivo veniva impostato `close_to_tray = True`. Ora usa `close_behavior` esplicito (`ask`/`tray`/`exit`).
  - *EN:* **Close/tray bug**: clicking *Exit* with *"Remember my choice"* enabled previously set `close_to_tray = True`. Now uses explicit `close_behavior` (`ask`/`tray`/`exit`).
- **Conteggio tool foreground**: la Dashboard e il motore tracciano ora tutte le chiamate tool, non solo quelle in background.
  - *EN:* **Foreground tool counting**: Dashboard and engine now track all tool calls, not only background tasks.
- **UI non bloccante in Server MCP**: rimosso l'accesso sincrono a Qdrant durante reload/selezione riga.
  - *EN:* **Non-blocking Servers view**: removed synchronous Qdrant calls during reload/row selection.
- **Stato modelli locali**: non viene più sovrascritto al termine di task non locali (`index`/`serve`).
  - *EN:* **Local models status**: no longer overwritten when non-local tasks (`index`/`serve`) finish.
- **Workflow GitHub Pages**: corretto `type:` → `types:` in `.github/workflows/pages.yml`.
  - *EN:* **GitHub Pages workflow**: fixed `type:` → `types:` in `.github/workflows/pages.yml`.
- **Typo `i18n.py`**: corretto `{{env:VAR}}` → `{env:VAR}` in `cfg.note` e `doctor.envkeys`.
  - *EN:* **`i18n.py` typo**: fixed `{{env:VAR}}` → `{env:VAR}` in `cfg.note` and `doctor.envkeys`.
- **Shutdown ordinato**: `runner.stop()` tenta la chiusura pulita prima del `taskkill` forzato.
  - *EN:* **Graceful shutdown**: `runner.stop()` attempts clean termination before falling back to `taskkill`.

## [1.0.0] — 2026-12-08

### Aggiunto
- Interfaccia OmniMCP-Studio (PySide6): splash, 6 pannelli, icone, stato, grafici.
- Runner dei processi OmniMCP (`index`, `serve`, `uv sync`) con parsing dei log e barre di avanzamento.
- Statistiche: configurazione (`mcp-servers.json`) e indice Qdrant (server, tool, vettori, per-server).
- Editor dei file `mcp-servers.json`, `.env`, `mcp-servers.env` con validazione e backup `.bak`.
- Diagnostica dei prerequisiti (`doctor.py`).
- Tema chiaro (predefinito) e scuro; internazionalizzazione IT/EN; icona generata.
- Riduzione a icona nella barra delle applicazioni e conferma di chiusura a 3 scelte.
- Aggiornamento automatico delle statistiche (intervallo configurabile).
- Build PyInstaller (`scripts/build.bat`) con icona.

### Corretto
- Finestra principale distrutta dal garbage collector (l'app si chiudeva dopo lo splash).
- Righe del log stampate due volte (doppia connessione al bus).
- Tema chiaro: righe alternate illeggibili (definiti `alternate-background-color` e stili tabella).
- Uscita del processo bloccata da thread non-daemon (pyzmq/tornado): chiusura esplicita.
- Stato della barra: "operazione in corso" permanente a server avviato → distinzione
  tra servizio operativo e operazione in corso (segnale `ready`, `Runner.busy`).
- Duplicazione delle impostazioni server tra Impostazioni e Operazioni: la configurazione
  vive solo in Impostazioni, Operazioni mostra il target in sola lettura.
- `stats.py` usava `CollectionInfo.vectors_count` (rimosso in qdrant-client 1.x) → `points_count`.
- `runner.stop()` stampava errori per PID già terminati.

### Modificato
- Layout del repository: deployment OmniMCP spostata in `omnimcp/` e server MCP locali in `mcp/`
  sotto `E:\OMNIMCP-Studio`; percorsi aggiornati in `.env`, `mcp-servers.json`, config opencode.
- Porta HTTP predefinita dello Studio allineata a 18000 (voce remota di opencode).
- Dipendenze del motore bloccate alle versioni del lock originale (`mcp==1.22.0`, `fastmcp==2.13.1`).

### Documentazione
- `README.md`, `docs/ARCHITECTURE.md`, `docs/CONFIGURATION.md`, `docs/OPERATIONS.md`,
  `docs/UI.md`, `docs/DEVELOPMENT.md`, `docs/TROUBLESHOOTING.md`, `AGENTS.md`, `CHANGELOG.md`.

## [0.1.1] — progetto originale OmniMCP

Rilascio originale di Ibrahima BA (`v0.1.1`), incluso in `vendor/omnimcp` e in `omnimcp/`.

### Modifiche applicate al motore (mantenute in entrambe le copie)
- Parsing dello stato dei task server basato su `split("_")` sostituito da una mappa di stati
  esplicita (risolto il crash con nomi server contenenti underscore).
- Loop del server MCP resiliente: distinzione tra errori transitori (retry con backoff) e
  persistenti; `MCP_SERVER_MAX_LOOP_ERRORS`.
- `search_tools`: `enhanced=False` come predefinito.
- Istruzioni del router uniformate (rimosso "Pulsar"), workflow chiaro, trasparenza su
  stati/bloccati/ignorati/offload con cause d'errore esplicite.
- Provider: chiave API opzionale e endpoint separati per embedding/descriptor/vision
  (`EMBEDDING_BASE_URL`, `DESCRIPTOR_BASE_URL`, `VISION_BASE_URL`, relative chiavi).
- `execute_tool` con autostart (`MCP_TOOL_AUTOSTART`) e messaggi di errore con causa.
- Messaggi di offload strutturati (`ref_id`, `total_chunks`, `total_tokens`, comandi `get_content`).

## Collegamenti / Links

- [Unreleased]: https://github.com/marcoand75/omnimcp-studio/compare/v1.1.0...master
- [1.1.0]: https://github.com/marcoand75/omnimcp-studio/releases/tag/v1.1.0
- [1.0.0]: https://github.com/marcoand75/omnimcp-studio/releases/tag/v1.0.0
- [0.1.1]: https://github.com/milkymap/omnimcp/releases/tag/v0.1.1
