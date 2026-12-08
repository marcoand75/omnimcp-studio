# Changelog

Tutte le modifiche rilevanti al progetto. Formato ispirato a
[Keep a Changelog](https://keepachangelog.com/).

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