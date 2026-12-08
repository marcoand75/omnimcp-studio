# OmniMCP-Studio

Interfaccia grafica (PySide6) per la gestione completa di [OmniMCP](https://github.com/milkymap/omnimcp):
stato del servizio, statistiche dell'indice, editor dei file di configurazione, indicizzazione,
avvio/stop, diagnostica e log live.

> Derivato da **OmniMCP** — Copyright (c) 2025 Ibrahima BA — licenza **MIT**.
> Dettagli e file inclusi dal progetto originale: [`NOTICE.md`](NOTICE.md).

## Cosa fa

Sei pannelli, tema **chiaro di default** (scuro opzionale dal menu *Visualizza*), **lingua IT/EN**
commutabile al volo, icona propria, **aggiornamento automatico** delle statistiche e
riduzione a icona nella barra delle applicazioni.

| Pannello | Contenuto |
|-----|-----------|
| **Dashboard** | stato del servizio, azioni rapide (avvia/ferma/indicizza/ricostruisci), indicatori (attivi, ignorati, configurati, indicizzati, tool, errori), grafico tool per server, torta attivi/ignorati, attività recente |
| **Server MCP** | ricerca, attivazione/disattivazione (`ignore`), tool indicizzati per server, indicizza/ricostruisci il singolo server |
| **Configurazione** | editor di `mcp-servers.json`, `.env`, `mcp-servers.env` con validazione, backup `.bak`, formattazione JSON |
| **Operazioni** | ambiente (`uv sync`), indice (indicizza / ricostruisci / elimina), server (trasporto, host, porta, avvia, ferma), strumenti (diagnostica, apertura cartelle) con barra di avanzamento |
| **Log** | console live con filtri testo/livello, scorrimento automatico, salvataggio |
| **Impostazioni** | lingua, tema, cartella deployment, trasporto/host/porta, intervallo di aggiornamento automatico, riduci a icona, ripristino predefiniti |

### Chiusura e barra delle applicazioni
- Con **"Riduci a icona"** attivo la chiusura nasconde l'app (menu tray: mostra / nascondi / esci).
- Con l'opzione disattiva viene chiesta conferma, con possibilità di non farlo più chiedere.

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
  i18n.py               # traduzioni IT/EN
  theme.py              # tema chiaro/scuro
  icon.py               # icona generata (PNG/ICO in resources/)
  bus.py                # bus log/attività
  ui/                   # splash, dashboard, servers, config, operazioni, log, impostazioni
vendor/omnimcp/         # progetto originale (dipendenza di percorso, MIT)
scripts/                # run.bat, build.bat
```

## Note operative

- Le statistiche dell'indice richiedono l'accesso esclusivo a `qdrant_data`: con il server
  in esecuzione la lettura può fallire (lock Qdrant) — in tal caso fermare il server.
- `{env:VAR}` in `mcp-servers.json` è risolto da OmniMCP usando `mcp-servers.env`.
- Non committare `.env` / `*.env`: sono esclusi da `.gitignore`.