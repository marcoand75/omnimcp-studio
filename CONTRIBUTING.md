# Contributing / Contribuzione

Grazie per il tempo che dedichi a **OmniMCP-Studio**!
Thanks for contributing to **OmniMCP-Studio**!

Il progetto è bilingue: testi dell'interfaccia in `src/omnimcp_studio/i18n.py`
(`it` + `en` sempre allineati) e documentazione speculare in `docs/` e `docs/en/`.

## Verifiche obbligatorie prima di una PR / Required checks

```powershell
uv --project E:\OMNIMCP-Studio run python -m compileall src
pwsh -NoProfile -File scripts\smoke-headless.ps1 -NoPause
uv run python -m omnimcp_studio --check
python tools/check_site.py
```

## Convenzioni / Conventions

- Codice e commenti tecnici in **inglese**; stringhe UI in italiano con mirror inglese.
- Ogni vista espone `retranslate()`.
- Modifiche al motore: prima in `marcoand75/omnimcp-engine`, poi sincronizzate in
  `vendor/omnimcp/` e `omnimcp/` (`docs/DEVELOPMENT.md` §6).
- Non modificare `LICENSE`, `vendor/omnimcp/LICENSE`, `vendor/omnimcp/uv.lock`.
- Non committare segreti (`.env`, `mcp-servers.env`), `omnimcp/`, `mcp/`.
- Versioni bloccate: `mcp==1.22.0`, `fastmcp==2.13.1`.
- Rilasci SemVer e note di rilascio in `docs/RELEASE_NOTES/<ver>.md` (`docs/RELEASE.md`).
