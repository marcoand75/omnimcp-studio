# OmniMCP-Studio

**Interfaccia di gestione (PySide6) per OmniMCP**, il router MCP semantico: stato del servizio,
statistiche dell'indice, editor dei file di configurazione, indicizzazione, avvio/stop,
diagnostica e log live.

> Derivato da **[OmniMCP](https://github.com/milkymap/omnimcp)** — Copyright (c) 2025 Ibrahima BA —
> licenza **MIT**. Dettagli e file inclusi dal progetto originale: [`NOTICE.md`](NOTICE.md).

---

## Struttura del repository

```
E:\OMNIMCP-Studio\
├─ src\omnimcp_studio\        # codice dell'interfaccia (questo progetto)
│  ├─ app.py                  # finestra principale, menu, tray, chiusura, auto-refresh
│  ├─ config.py               # percorsi, lettura .env, stato persistente
│  ├─ runner.py               # esecuzione index/serve/uv sync (QProcess) + parsing log
│  ├─ stats.py                # statistiche configurazione e indice Qdrant
│  ├─ doctor.py               # diagnostica prerequisiti
│  ├─ i18n.py                 # traduzioni IT/EN
│  ├─ theme.py                # tema chiaro (default) / scuro
│  ├─ icon.py                 # icona generata (risorse in src\omnimcp_studio\resources\)
│  ├─ bus.py                  # bus log/attività
│  └─ ui\                     # splash, dashboard, servers, config, operazioni, log, impostazioni
├─ omnimcp\                   # DEPLOYMENT runtime di OmniMCP (config, dati, .venv)
├─ mcp\                       # server MCP locali (Windows-MCP, FlaUI-MCP, cad-mcp)
├─ vendor\omnimcp\            # progetto originale OmniMCP usato come dipendenza
├─ scripts\                   # run.bat, build.bat, index.bat, start-http.bat
├─ docs\                      # documentazione (questo file e gli altri)
├─ LICENSE  NOTICE.md  CHANGELOG.md  AGENTS.md  pyproject.toml
```

**Nota importante — due copie di OmniMCP:**
- `vendor\omnimcp\` è usato per **compilare** l'app (dipendenza Python).
- `omnimcp\` è la **deployment** che gira davvero (config, segreti, indice Qdrant, venv).
- Quando modifichi il motore, applica la modifica in `vendor\omnimcp\src\omnimcp\` e poi copia
  i file in `omnimcp\src\omnimcp\` (vedi `docs/DEVELOPMENT.md` → "Sincronizzare le due copie").

---

## Avvio rapido

```bat
scripts\run.bat                 :: avvia l'interfaccia grafica
```

Alternative equivalenti:

```powershell
E:\OMNIMCP-Studio\.venv\Scripts\omnimcp-studio.exe
uv --project E:\OMNIMCP-Studio run omnimcp-studio
E:\OMNIMCP-Studio\.venv\Scripts\python.exe -m omnimcp_studio
```

### Operazioni senza interfaccia

```bat
scripts\index.bat         :: indicizza i server configurati
scripts\start-http.bat    :: avvia il server HTTP su http://0.0.0.0:18000/mcp
```

Da riga di comando:

```powershell
cd E:\OMNIMCP-Studio\omnimcp
.\.venv\Scripts\omnimcp.exe index --config-path mcp-servers.json
.\.venv\Scripts\omnimcp.exe serve --config-path mcp-servers.json --transport http --host 0.0.0.0 --port 18000
```

### Creazione dell'ambiente dal nulla

```powershell
uv --project E:\OMNIMCP-Studio sync                                    # interfaccia
uv --project E:\OMNIMCP-Studio\omnimcp sync                            # motore/deployment
```

---

## Cosa fa l'interfaccia

Sei pannelli, tema **chiaro di default** (scuro dal menu *Visualizza*), **lingua IT/EN**
commutabile al volo, icona propria, **aggiornamento automatico** delle statistiche e
riduzione a icona nella barra delle applicazioni.

| Pannello | Contenuto |
|-----|-----------|
| **Dashboard** | stato del servizio, azioni rapide (avvia/ferma/indicizza/ricostruisci), indicatori (attivi, ignorati, configurati, indicizzati, tool, errori), grafico tool per server, torta attivi/ignorati, attività recente |
| **Server MCP** | ricerca, attivazione/disattivazione (`ignore`), tool indicizzati per server, indicizza/ricostruisci il singolo server |
| **Configurazione** | editor di `mcp-servers.json`, `.env`, `mcp-servers.env` con validazione, backup `.bak`, formattazione JSON |
| **Operazioni** | ambiente (`uv sync`), indice (indicizza / ricostruisci / elimina), server (avvia / ferma, target in sola lettura), strumenti (diagnostica, apertura cartelle) con barra di avanzamento |
| **Log** | console live con filtri testo/livello, scorrimento automatico, salvataggio |
| **Impostazioni** | lingua, tema, cartella deployment, trasporto/host/porta, intervallo di aggiornamento automatico, riduci a icona, ripristino predefiniti |

### Chiusura e barra delle applicazioni
- Con **"Riduci a icona"** attivo la chiusura nasconde l'app (menu tray: mostra / nascondi / esci).
- Con l'opzione disattiva viene chiesto **se uscire dall'app o annullare**.

---

## Configurazione predefinita dello Studio

| Impostazione | Valore |
|---|---|
| Cartella deployment | `E:\OMNIMCP-Studio\omnimcp` |
| Trasporto / host / porta | `http` / `0.0.0.0` / **18000** (allineato alla voce remota di opencode) |
| Tema | chiaro |
| Lingua | italiano |
| Aggiornamento automatico | 20 secondi |
| File di stato | `%LOCALAPPDATA%\OmniMCP-Studio\state.json` |

---

## Build dell'eseguibile

```bat
scripts\build.bat
```

Produce `dist\OmniMCP-Studio\OmniMCP-Studio.exe` (PyInstaller, onedir, icona inclusa).

---

## Documentazione

| File | Contenuto |
|---|---|
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | moduli, flusso dei dati, stati del servizio |
| [`docs/CONFIGURATION.md`](docs/CONFIGURATION.md) | tutte le variabili, schema `mcp-servers.json`, provider OpenAI-compatibili |
| [`docs/OPERATIONS.md`](docs/OPERATIONS.md) | indicizzazione, serve, offload, task in background, integrazione opencode |
| [`docs/UI.md`](docs/UI.md) | pannelli, tema, internazionalizzazione, icona, tray |
| [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md) | come continuare lo sviluppo, verifiche, aggiunta di una vista |
| [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md) | problemi noti e soluzioni |
| [`AGENTS.md`](AGENTS.md) | regole per agenti/sviluppatori che lavorano al progetto |
| [`CHANGELOG.md`](CHANGELOG.md) | storico delle versioni |

---

## Nota sui segreti

`.env`, `*.env`, `qdrant_data/`, `tool_offloaded_data/`, `omnimcp/` e `mcp/` sono esclusi da git
(`.gitignore`). Le API key vivono in `omnimcp\mcp-servers.env` e sono referenziate con
`{env:VAR}` dentro `mcp-servers.json`.