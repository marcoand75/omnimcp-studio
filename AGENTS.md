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
- La documentazione è **bilingue**: ogni documento in `docs/` ha il mirror inglese
  in `docs/en/` (vedi `docs/README.md`); le stringhe dell'interfaccia sono in
  `src/omnimcp_studio/i18n.py` con dizionari `it` ed `en`.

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
# + smoke headless: pwsh -NoProfile -File scripts\smoke-headless.ps1 -NoPause
#   (compileall + prerequisiti + primo avvio + finestra principale IT/EN)
# + controllo prerequisiti: uv run python -m omnimcp_studio --check
# + avvio reale: scripts\run.bat
```

## Primo avvio e release

- All'avvio l'app esegue `check_prerequisites()` (`src/omnimcp_studio/firstrun.py`):
  se qualcosa manca mostra la pagina di controllo, altrimenti (primo avvio) la
  configurazione guidata in `src/omnimcp_studio/ui/first_run.py`. Lo stato
  `setup_completed` in `%LOCALAPPDATA%\OmniMCP-Studio\state.json` ricorda il
  completamento; `--setup` forza il wizard e `--check` stampa il controllo.
- Versionamento SemVer e pubblicazione: [`docs/RELEASE.md`](docs/RELEASE.md)
  (`scripts/release.ps1`, workflow `.github/workflows/release.yml`).

## Repository GitHub

| Repository | Contenuto | Visibilità | URL |
|---|---|---|---|
| omnimcp-studio | GUI + vendor/omnimcp (copia vendored del motore), documentazione, script, site/ | pubblico | https://github.com/marcoand75/omnimcp-studio |
| omnimcp-engine | il motore con le modifiche locali (working copy in E:\OMNIMCP-Engine) | pubblico | https://github.com/marcoand75/omnimcp-engine |

- Il repo del motore **non** è un submodule: vendor/omnimcp resta una copia
  sincronizzata a mano (come da `docs/DEVELOPMENT.md` §6), così build e release non
  dipendono da token per repo privati.
- omnimcp/ (deployment) e mcp/ restano **fuori** da git (dati e chiavi).
- La copia vendored è ripulita da configurazioni personali (mcp-servers.json,
  mcp_config.json) e dai workflow CI dell'upstream.
- Licenza: il motore è © Ibrahima BA (MIT); le modifiche sono documentate in
  NOTICE.md sia nel repo del motore sia nella copia vendored.

## Cose da non fare
- Non avviare due processi OmniMCP sullo stesso `qdrant_data` (lock esclusivo).
- Non scrivere chiavi in chiaro in `mcp-servers.json`: usare `{env:VAR}` + `mcp-servers.env`.
- Non modificare `LICENSE`, `NOTICE.md`, `vendor/omnimcp/uv.lock` senza motivo.
- Non usare `mcp>=2` / `fastmcp>=4` finché il motore non viene portato alla nuova API.