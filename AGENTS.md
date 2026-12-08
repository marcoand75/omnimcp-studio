# Regole per agenti e sviluppatori (OmniMCP-Studio)

Progetto: **OmniMCP-Studio** — interfaccia PySide6 per il router MCP semantico **OmniMCP**
(derivato, licenza MIT del progetto originale di Ibrahima BA).

## Politiche del repository

- **Due copie di OmniMCP**: `vendor/omnimcp` (build/dipendenza) e `omnimcp/` (deployment runtime).
  Una modifica al motore va applicata in `vendor/omnimcp/src/omnimcp/` e quindi copiata in
  `omnimcp/src/omnimcp/` (script in `docs/DEVELOPMENT.md` §6).
- `vendor/omnimcp/LICENSE` e `LICENSE`/`NOTICE.md` non vanno mai rimossi o modificati nel
  testo della licenza originale.
- Segreti: solo in `omnimcp/.env` e `omnimcp/mcp-servers.env`; entrambi esclusi da git.
- Versioni dipendenze del motore bloccate in `pyproject.toml`
  (`mcp==1.22.0`, `fastmcp==2.13.1`) — necessarie per l'API usata da OmniMCP.

## Percorsi predefiniti

- Deployment: `E:\OMNIMCP-Studio\omnimcp`
- Server MCP locali: `E:\OMNIMCP-Studio\mcp`
- Porta HTTP dello Studio: **18000** (allineata alla voce remota di opencode)
- Stato interfaccia: `%LOCALAPPDATA%\OmniMCP-Studio\state.json`

## Convenzioni

- Codice e commenti tecnici in **inglese**; testi dell'interfaccia in **italiano** (con `en`
  corrispondente in `i18n.py`).
- Ogni vista espone `retranslate()`; le nuove stringhe vanno aggiunte a entrambe le lingue.
- Diff minimi: non riformattare codice non toccato.
- Prima di consegnare: `compileall`, smoke headless del flusso, avvio reale, commit.

## Verifiche minime prima di un commit

```powershell
uv --project E:\OMNIMCP-Studio run python -m compileall src
# + smoke headless (QT_QPA_PLATFORM=offscreen) del flusso modificato
# + avvio reale: scripts\run.bat
```

## Cose da non fare

- Non avviare due processi OmniMCP sullo stesso `qdrant_data` (lock esclusivo).
- Non scrivere chiavi in chiaro in `mcp-servers.json`: usare `{env:VAR}` + `mcp-servers.env`.
- Non modificare `LICENSE`, `NOTICE.md`, `vendor/omnimcp/uv.lock` senza motivo.
- Non usare `mcp>=2` / `fastmcp>=4` finché il motore non viene portato alla nuova API.