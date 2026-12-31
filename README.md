# OmniMCP-Studio

**Interfaccia di gestione (PySide6) per OmniMCP**, il router MCP semantico:
stato del servizio, statistiche dell'indice, editor dei file di configurazione,
indicizzazione, avvio/stop, diagnostica e log live.

**Control interface (PySide6) for OmniMCP**, the semantic MCP router: service
status, index statistics, configuration file editor, indexing, start/stop,
diagnostics and live log.

[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)](#)
[![Release](https://img.shields.io/badge/Release-v1.2.1-green.svg)](https://github.com/marcoand75/omnimcp-studio/releases)
[![Website](https://img.shields.io/badge/Site-GitHub%20Pages-orange.svg)](https://marcoand75.github.io/omnimcp-studio/)
[![Core Engine](https://img.shields.io/badge/Engine-v0.3.1-teal.svg)](https://github.com/marcoand75/omnimcp-engine)

**[Italiano (README.it.md)](README.it.md)** · **[Download & Setup](https://marcoand75.github.io/omnimcp-studio/download.html)** · **[Sito / Site](https://marcoand75.github.io/omnimcp-studio/)** · **[OmniMCP Engine](https://marcoand75.github.io/omnimcp-engine/)**

> Costruito come interfaccia e gestore desktop per **[OmniMCP Engine](https://github.com/marcoand75/omnimcp-engine)**
> ([sito e docs Engine](https://marcoand75.github.io/omnimcp-engine/)), derivato da **[OmniMCP](https://github.com/milkymap/omnimcp)** — Copyright (c) 2025
> Ibrahima BA — licenza **MIT**. Dettagli e file inclusi dal progetto originale:
> [`NOTICE.md`](NOTICE.md).
>
> Built as the desktop UI and manager for **[OmniMCP Engine](https://github.com/marcoand75/omnimcp-engine)**
> ([Engine site & docs](https://marcoand75.github.io/omnimcp-engine/)), derived from **[OmniMCP](https://github.com/milkymap/omnimcp)** — Copyright (c) 2025
> Ibrahima BA — **MIT** license. Details and files bundled from the original
> project: [`NOTICE.md`](NOTICE.md).

---

<a name="italiano"></a>

## Italiano

### Cos'è

OmniMCP-Studio è l'interfaccia grafica completa e il gestore desktop per
**[OmniMCP Engine](https://github.com/marcoand75/omnimcp-engine)** ([documentazione Engine](https://marcoand75.github.io/omnimcp-engine/)), il router che
espone un unico tool `semantic_router` a qualsiasi client MCP (opencode, Claude
Desktop, Cline…). Dall'interfaccia si controlla l'ambiente, si configurano i
server MCP, si indicizzano i tool e si monitora il servizio.

Autore: **Marco Andreacchio** ([marcoand75](https://github.com/marcoand75),
marcoand75@gmail.com) — sito progetto: [marcoand75.github.io/omnimcp-studio](https://marcoand75.github.io/omnimcp-studio/) · altri progetti su [marcoand75.github.io](https://marcoand75.github.io/).

<p align="center">
  <img src="site/assets/img/ui-dashboard-dark.jpg" alt="OmniMCP-Studio Dashboard (Dark)" width="49%" />
  <img src="site/assets/img/ui-dashboard-light.jpg" alt="OmniMCP-Studio Dashboard (Light)" width="49%" />
</p>

### Funzionalità

- **Dashboard**: barra di stato hero, 6 KPI, **3 grafici `QtCharts`** (chiamate
  per server, serie oraria 24h, errori/successi), **statistiche per ogni server**
  (tabella a 8 colonne), tool più usati, attività live e pannello dettaglio, con
  polling HTTP `GET /health` + `GET /stats` e fallback offline `usage_stats.json`.
- **Server MCP**: ricerca, attivazione/disattivazione, statistiche a 8 colonne da
  cache (senza bloccare Qdrant), indicizzazione e ricostruzione del singolo server.
- **Configurazione**: editor di `mcp-servers.json`, `.env`, `mcp-servers.env`
  con validazione, indicatore `*` modifiche non salvate, conferma scarto,
  backup `.bak` e formattazione JSON.
- **Operazioni**: ambiente (`uv sync`), indice (indicizza / ricostruisci /
  elimina), server (avvia / ferma / riavvia con `--skip-index` rapido),
  diagnostica (`OMNIMCP_AUTH_TOKEN` e `/health`) e apertura cartelle.
- **Log**: ring buffer (`deque(maxlen=10000)`), filtri testo/categoria/livello,
  contatori live, zoom carattere (`A-`/`A+`), copia righe visibili, scorrimento
  automatico e salvataggio.
- **Impostazioni**: lingua, tema chiaro/scuro, cartella deployment, modalità
  **Locale / LAN / Personalizzato** (default sicuro `127.0.0.1`), token API
  opzionale (`OMNIMCP_AUTH_TOKEN` Mostra/Genera in `.env`), comportamento alla
  chiusura (*Chiedi / Tray / Esci*), test connessione live e **avvio automatico o
  manuale**.
- **Tray icon di stato, istanza singola e aggiornamenti**: icona con pallino di
  stato dinamico, menu contestuale completo, guardia `QLocalServer` (niente
  istanze duplicate) e voce *Aiuto → Controlla aggiornamenti…* su GitHub Releases.
- **Primo avvio guidato**: pagina di controllo dei prerequisiti e wizard di
  configurazione dell'ambiente (vedi sotto).

### Requisiti

| Componente | Necessario per |
|---|---|
| Windows 10/11 | piattaforma dell'interfaccia e degli script |
| [uv](https://docs.astral.sh/uv/) | creazione degli ambienti Python (`omnimcp sync`) |
| Endpoint OpenAI o compatibile | descrizione dei tool e embedding (anche locale: llama.cpp, vLLM…) |
| `npx`/Node (facoltativo) | server MCP di esempio basati su Node |

Il servizio OmniMCP (trasporto HTTP) accetta **più connessioni contemporanee**:
più client MCP (opencode, Claude Desktop, più sessioni dello stesso client)
condividono lo stesso processo server. La verifica è automatizzata in
`scripts\check-multi-connection.py` (vedi `docs/OPERATIONS.md`).

### Installazione

**Pacchetto pronto all'uso (consigliato).** Dalla pagina
[Releases](https://github.com/marcoand75/omnimcp-studio/releases) scarica
`OmniMCP-Studio-vX.Y.Z-win64.zip`, estraila ed esegui
`OmniMCP-Studio\OmniMCP-Studio.exe`. Al primo avvio la procedura guidata crea
l'ambiente locale e scrive la configurazione.

**Dal codice sorgente.**

```powershell
git clone https://github.com/marcoand75/omnimcp-studio.git
cd omnimcp-studio
scripts\setup.ps1                 # verifica uv, crea la .venv, avvia l'app
```

### Primo avvio: controllo e configurazione guidata

Al primo avvio l'app verifica sette prerequisiti (motore incorporato, cartella
deployment, `omnimcp.exe`, `uv`, `mcp-servers.json`, `OPENAI_API_KEY`, cartella
dati scrivibile):

1. se un controllo fallisce compare la **pagina di controllo** con l'elenco
   OK/MANCANTE e le azioni possibili (*Ricontrolla*, *Configurazione guidata…*,
   *Continua comunque*, *Esci*);
2. la **configurazione guidata** (5 passi) chiede la lingua, la cartella di
   deploy, crea l'ambiente con `uv sync`, prepara `mcp-servers.json` e salva in
   `.env` chiavi, modelli, nome indice e cartella Qdrant;
3. superato il wizard, gli avvii successivi aprono direttamente la finestra
   principale.

Da riga di comando:

```powershell
.venv\Scripts\python.exe -m omnimcp_studio --check    # controllo prerequisiti
.venv\Scripts\python.exe -m omnimcp_studio --setup    # apre il wizard
```

### Avvio rapido e operazioni senza interfaccia

```bat
scripts\run.bat                 :: avvia l'interfaccia grafica
scripts\index.bat               :: indicizza i server configurati
scripts\start-http.bat          :: server HTTP su http://0.0.0.0:18000/mcp
```

### Configurazione

- Modello delle variabili: [`.env.example`](.env.example) (da copiare in
  `omnimcp\.env`; il wizard lo scrive da sé).
- Guida completa: [`docs/CONFIGURATION.md`](docs/CONFIGURATION.md) e
  [`docs/en/CONFIGURATION.md`](docs/en/CONFIGURATION.md).
- Le API key dei singoli server vivono in `mcp-servers.env` e si riferiscono con
  `{env:VAR}` dentro `mcp-servers.json`. I segreti sono esclusi da git.

### Struttura del repository

```
omnimcp-studio\
├─ src\omnimcp_studio\      codice dell'interfaccia (app, runner, i18n, doctor…)
│  └─ ui\                   viste: dashboard, server, config, operazioni, log, impostazioni
│                            + first_run.py (pagina prerequisiti e wizard)
├─ scripts\                 setup.ps1, run.bat, index.bat, start-http.bat, build.bat,
│                           build-installer.ps1, release.ps1, changelog-notes.ps1, smoke-headless.ps1
├─ packaging\               version_info.txt, installer\OmniMCP-Studio.iss (Inno Setup 6)
├─ site\                    Bilingual GitHub Pages site (index, interface, architecture, setup, download, releases)
├─ docs\                    documentazione italiana (docs\en\ = inglese)
├─ vendor\omnimcp\          progetto OmniMCP originale (dipendenza di percorso)
├─ omnimcp\                 deployment runtime (config, dati, .venv) — esclusa da git
├─ mcp\                     server MCP locali — esclusi da git
├─ .github\workflows\       ci.yml (verifiche) e release.yml (build + release)
├─ OmniMCP-Studio.spec      build PyInstaller portatile
├─ .env.example             modello delle variabili d'ambiente
└─ LICENSE  NOTICE.md  CHANGELOG.md  AGENTS.md  pyproject.toml
```

### Build dell'eseguibile

```bat
scripts\build.bat
```

Produce `dist\OmniMCP-Studio\OmniMCP-Studio.exe` (PyInstaller, cartella onedir,
icona inclusa), con la venv locale del progetto.

### Release

Versionamento **SemVer** e pubblicazione su GitHub Releases sono descritti in
[`docs/RELEASE.md`](docs/RELEASE.md) /
[`docs/en/RELEASE.md`](docs/en/RELEASE.md). In sintesi:
`scripts\release.ps1 -Bump patch` → verifiche → commit → tag `vX.Y.Z` → push del
tag (il workflow costruisce e pubblica gli artefatti).

### Documentazione

| Documento | Italiano | English |
|---|---|---|
| Indice / Index | [docs/README.md](docs/README.md) | — |
| Architettura / Architecture | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | [docs/en/ARCHITECTURE.md](docs/en/ARCHITECTURE.md) |
| Configurazione / Configuration | [docs/CONFIGURATION.md](docs/CONFIGURATION.md) | [docs/en/CONFIGURATION.md](docs/en/CONFIGURATION.md) |
| Interfaccia / UI | [docs/UI.md](docs/UI.md) | [docs/en/UI.md](docs/en/UI.md) |
| Operazioni / Operations | [docs/OPERATIONS.md](docs/OPERATIONS.md) | [docs/en/OPERATIONS.md](docs/en/OPERATIONS.md) |
| Sviluppo / Development | [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) | [docs/en/DEVELOPMENT.md](docs/en/DEVELOPMENT.md) |
| Problemi / Troubleshooting | [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | [docs/en/TROUBLESHOOTING.md](docs/en/TROUBLESHOOTING.md) |
| Release | [docs/RELEASE.md](docs/RELEASE.md) | [docs/en/RELEASE.md](docs/en/RELEASE.md) |
| Note di rilascio / Release notes | [docs/RELEASE_NOTES/1.2.0.md](docs/RELEASE_NOTES/1.2.0.md) | [docs/RELEASE_NOTES/1.2.0.md](docs/RELEASE_NOTES/1.2.0.md) |
| Sicurezza / Security | [SECURITY.md](SECURITY.md) | [SECURITY.md](SECURITY.md) |
| Contribuzione / Contributing | [CONTRIBUTING.md](CONTRIBUTING.md) | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Terze parti / Third-party notices | [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt) | [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt) |
| Regole per agenti / Agent rules | [AGENTS.md](AGENTS.md) | [AGENTS.md](AGENTS.md) |

### Licenza

**MIT** — vedi [`LICENSE`](LICENSE). Il motore OmniMCP resta © Ibrahima BA con
licenza MIT (dettagli in [`NOTICE.md`](NOTICE.md)).

---

<a name="english"></a>

## English

### What it is

OmniMCP-Studio is the complete graphical interface and desktop manager for
**[OmniMCP Engine](https://github.com/marcoand75/omnimcp-engine)** ([Engine documentation](https://marcoand75.github.io/omnimcp-engine/)), the router
that exposes a single `semantic_router` tool to any MCP client (opencode, Claude
Desktop, Cline…). From the UI you manage the environment, configure MCP servers,
index the tools and monitor the service.

Author: **Marco Andreacchio** ([marcoand75](https://github.com/marcoand75),
marcoand75@gmail.com) — project website: [marcoand75.github.io/omnimcp-studio](https://marcoand75.github.io/omnimcp-studio/) · more projects at [marcoand75.github.io](https://marcoand75.github.io/).

### Features

- **Dashboard**: hero status bar, 6 KPIs, **3 `QtCharts` charts** (calls per
  server, 24h hourly series, success/error split), **per-server statistics**
  (8-column table), top tools, live activity and detail panel powered by HTTP
  `GET /health` + `GET /stats` polling with offline `usage_stats.json` fallback.
- **MCP servers**: search, enable/disable, cached 8-column stats (never blocking
  Qdrant), single-server indexing and rebuild.
- **Configuration**: editor for `mcp-servers.json`, `.env`, `mcp-servers.env`
  with validation, unsaved `*` marker, discard confirmation, `.bak` backups and
  JSON formatting.
- **Operations**: environment (`uv sync`), index (index / rebuild / delete),
  server (start / stop / restart with fast `--skip-index`), diagnostics
  (`OMNIMCP_AUTH_TOKEN` and `/health`) and folder shortcuts.
- **Log**: ring buffer (`deque(maxlen=10000)`), text/category/level filters, live
  counters, font zoom (`A-`/`A+`), copy visible lines, auto-scroll and save.
- **Settings**: language, light/dark theme, deployment folder, **Local / LAN /
  Custom** mode (secure `127.0.0.1` default), optional API token
  (`OMNIMCP_AUTH_TOKEN` Show/Generate in `.env`), close behavior (*Ask / Tray /
  Exit*), live connection test and **automatic or manual service start**.
- **Status tray icon, single instance & updates**: dynamic corner status dot,
  full context menu, `QLocalServer` single-instance guard (no duplicate windows)
  and *Help → Check for updates…* via GitHub Releases.
- **Guided first run**: prerequisite check page and environment setup wizard
  (see below).

### Requirements

| Component | Needed for |
|---|---|
| Windows 10/11 | platform of the UI and the scripts |
| [uv](https://docs.astral.sh/uv/) | creation of the Python environments (`uv sync`) |
| OpenAI or compatible endpoint | tool descriptions and embeddings (also local: llama.cpp, vLLM…) |
| `npx`/Node (optional) | example Node-based MCP servers |

The OmniMCP service (HTTP transport) accepts **multiple concurrent
connections**: several MCP clients (opencode, Claude Desktop, multiple sessions
of the same client) share the same server process. Verification is automated in
`scripts\check-multi-connection.py` (see `docs/en/OPERATIONS.md`).

### Installation

**Ready-to-use package (recommended).** From the
[Releases](https://github.com/marcoand75/omnimcp-studio/releases) page (or
[Download page](https://marcoand75.github.io/omnimcp-studio/download.html))
download either the **Windows Installer** (`OmniMCP-Studio-vX.Y.Z-win64-setup.exe`)
or the **Portable ZIP** (`OmniMCP-Studio-vX.Y.Z-win64.zip`), verify `.sha256`,
and launch `OmniMCP-Studio.exe`. Built-in GitHub updates (`?` → *Check updates*)
can verify SHA-256 and update binaries while keeping all configs and local
models intact.

**From source.**

```powershell
git clone https://github.com/marcoand75/omnimcp-studio.git
cd omnimcp-studio
scripts\setup.ps1                 # checks uv, creates the .venv, starts the app
```

### First run: check page and setup wizard

On first run the app checks seven prerequisites (bundled engine, deployment
folder, `omnimcp.exe`, `uv`, `mcp-servers.json`, `OPENAI_API_KEY`, writable
data folder):

1. when a check fails, the **check page** appears with the OK/MISSING list and
   the available actions (*Re-check*, *Setup wizard…*, *Continue anyway*, *Quit*);
2. the **setup wizard** (5 steps) asks for the language and the deployment
   folder, creates the environment with `uv sync`, prepares
   `mcp-servers.json` and saves keys, models, index name and Qdrant folder to
   `.env`;
3. once the wizard is completed, later launches open the main window directly.

From the command line:

```powershell
.venv\Scripts\python.exe -m omnimcp_studio --check    # prerequisite check
.venv\Scripts\python.exe -m omnimcp_studio --setup    # opens the wizard
```

### Quick start and headless operations

```bat
scripts\run.bat                 :: starts the graphical interface
scripts\index.bat               :: indexes the configured servers
scripts\start-http.bat          :: HTTP server on http://0.0.0.0:18000/mcp
```

### Configuration

- Environment variables template: [`.env.example`](.env.example) (copy it to
  `omnimcp\.env`; the wizard writes it for you).
- Full guide: [`docs/en/CONFIGURATION.md`](docs/en/CONFIGURATION.md) and
  [`docs/CONFIGURATION.md`](docs/CONFIGURATION.md).
- Per-server API keys live in `mcp-servers.env` and are referenced with
  `{env:VAR}` inside `mcp-servers.json`. Secrets are excluded from git.

### Repository layout

```
omnimcp-studio\
├─ src\omnimcp_studio\      interface code (app, runner, i18n, doctor…)
│  └─ ui\                   views: dashboard, servers, config, operations, log, settings
│                            + first_run.py (prerequisite page and wizard)
├─ scripts\                 setup.ps1, run.bat, index.bat, start-http.bat, build.bat,
│                           build-installer.ps1, release.ps1, changelog-notes.ps1, smoke-headless.ps1
├─ packaging\               version_info.txt, installer\OmniMCP-Studio.iss (Inno Setup 6)
├─ site\                    Bilingual GitHub Pages site (index, interface, architecture, setup, download, releases)
├─ docs\                    Italian documentation (docs\en\ = English)
├─ vendor\omnimcp\          original OmniMCP project (path dependency)
├─ omnimcp\                 runtime deployment (config, data, .venv) — excluded from git
├─ mcp\                     local MCP servers — excluded from git
├─ .github\workflows\       ci.yml (checks) and release.yml (build + release)
├─ OmniMCP-Studio.spec      portable PyInstaller build spec
├─ .env.example             environment variables template
└─ LICENSE  NOTICE.md  CHANGELOG.md  AGENTS.md  pyproject.toml
```

### Building the executable

```bat
scripts\build.bat
```

Produces `dist\OmniMCP-Studio\OmniMCP-Studio.exe` (PyInstaller, onedir folder,
icon included), using the project local virtual environment.

### Releases

**SemVer** versioning and publishing on GitHub Releases are described in
[`docs/en/RELEASE.md`](docs/en/RELEASE.md) /
[`docs/RELEASE.md`](docs/RELEASE.md). In short:
`scripts\release.ps1 -Bump patch` → checks → commit → tag `vX.Y.Z` → push the
tag (the workflow builds and publishes the artifacts).

### Documentation

| Document | English | Italiano |
|---|---|---|
| Index | — | [docs/README.md](docs/README.md) |
| Architecture | [docs/en/ARCHITECTURE.md](docs/en/ARCHITECTURE.md) | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Configuration | [docs/en/CONFIGURATION.md](docs/en/CONFIGURATION.md) | [docs/CONFIGURATION.md](docs/CONFIGURATION.md) |
| UI | [docs/en/UI.md](docs/en/UI.md) | [docs/UI.md](docs/UI.md) |
| Operations | [docs/en/OPERATIONS.md](docs/en/OPERATIONS.md) | [docs/OPERATIONS.md](docs/OPERATIONS.md) |
| Development | [docs/en/DEVELOPMENT.md](docs/en/DEVELOPMENT.md) | [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) |
| Troubleshooting | [docs/en/TROUBLESHOOTING.md](docs/en/TROUBLESHOOTING.md) | [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) |
| Release | [docs/en/RELEASE.md](docs/en/RELEASE.md) | [docs/RELEASE.md](docs/RELEASE.md) |
| Release notes | [docs/RELEASE_NOTES/1.2.1.md](docs/RELEASE_NOTES/1.2.1.md) | [docs/RELEASE_NOTES/1.2.1.md](docs/RELEASE_NOTES/1.2.1.md) |
| Security | [SECURITY.md](SECURITY.md) | [SECURITY.md](SECURITY.md) |
| Contributing | [CONTRIBUTING.md](CONTRIBUTING.md) | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Third-party notices | [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt) | [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt) |
| Agent rules | [AGENTS.md](AGENTS.md) | [AGENTS.md](AGENTS.md) |

### License

**MIT** — see [`LICENSE`](LICENSE). The OmniMCP engine stays © Ibrahima BA under
the MIT license (details in [`NOTICE.md`](NOTICE.md)).

### Contact

- Author: Marco Andreacchio — [marcoand75@gmail.com](mailto:marcoand75@gmail.com)
- GitHub: [github.com/marcoand75](https://github.com/marcoand75) ·
  Issues: [omnimcp-studio/issues](https://github.com/marcoand75/omnimcp-studio/issues)
- Website: [marcoand75.github.io](https://marcoand75.github.io/) (IT/EN)