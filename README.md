# OmniMCP-Studio

Interfaccia grafica (PySide6) per la gestione completa di [OmniMCP](https://github.com/milkymap/omnimcp):
stato del server, statistiche dell'indice, editor dei file di configurazione, indicizzazione,
avvio/stop, diagnostica e log live.

> Derivato da **OmniMCP** — Copyright (c) 2025 Ibrahima BA — licenza **MIT**.
> Dettagli e file inclusi dal progetto originale: [`NOTICE.md`](NOTICE.md).

## Cosa fa

| Tab | Contenuto |
|-----|-----------|
| **Dashboard** | stato del server, card statistiche (attivi/ignorati/indicizzati/tool/vettori/errori), grafico a barre dei tool per server, torta attivi/ignorati, tabella attività e richieste con durata |
| **Server** | elenco server da `mcp-servers.json`, attivazione/disattivazione (`ignore`), tool indicizzati per server, indicizza/ricostruisci indice per singolo server |
| **Configurazione** | editor di `mcp-servers.json`, `.env`, `mcp-servers.env` con validazione, backup `.bak` alla salvataggio, formattazione JSON |
| **Azioni** | crea/aggiorna ambiente locale (`uv sync`), indicizza, ricostruisci indice da zero, elimina indice, avvia server (http/stdio) con host/porta, ferma processo, diagnostica, apertura cartelle |
| **Log** | console live dell'output OmniMCP con filtro testo/livello, salvataggio su file, scorrimento automatico |
| **Impostazioni** | cartella deployment, tema chiaro/scuro, trasporto/host/porta predefiniti, dimensione carattere log, stato persistito |

## Requisiti

- Windows 10/11, [uv](https://docs.astral.sh/uv/) (per l'ambiente e il build)
- Una deployment OmniMCP funzionante (default `E:\OMNIMCP\omnimcp`, modificabile in **Impostazioni**)

## Avvio

```bat
scripts\run.bat
```

oppure, dalla radice del repo:

```bat
uv sync
uv run omnimcp-studio
```

## Build eseguibile

```bat
scripts\build.bat
```

Produce `dist\OmniMCP-Studio\OmniMCP-Studio.exe` (PyInstaller, onedir).

## Struttura

```
src/omnimcp_studio/     # codice dell'interfaccia
  config.py             # percorsi, lettura .env, stato persistente
  runner.py             # esecuzione index/serve/uv sync via QProcess + parsing log
  stats.py              # statistiche configurazione e indice Qdrant
  doctor.py             # diagnostica prerequisiti
  bus.py                # bus log/attività
  ui/                   # splash, dashboard, servers, config, log, azioni, impostazioni
vendor/omnimcp/         # progetto originale (dipendenza di percorso, MIT)
scripts/                # run.bat, build.bat
```

## Note operative

- Le statistiche dell'indice richiedono l'accesso esclusivo a `qdrant_data`: con il server
  in esecuzione la lettura può fallire (lock Qdrant) — in tal caso fermare il server.
- `{env:VAR}` in `mcp-servers.json` è risolto da OmniMCP usando `mcp-servers.env`.
- Non committare `.env` / `*.env`: sono esclusi da `.gitignore`.