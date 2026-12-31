# OmniMCP-Studio — Static Project Site

Sito statico bilingue (`IT` / `EN`) per [OmniMCP-Studio](https://github.com/marcoand75/omnimcp-studio), costruito senza step di build secondo [`SITE_STANDARD.md`](SITE_STANDARD.md) (v2.1) ed allineato all'ecosistema [`marcoand75.github.io`](https://marcoand75.github.io/).

## Pagine

- `index.html` — Panoramica, metriche da `assets/stats.js`, Hub delle 6 viste e pipeline operative
- `interface.html` — Galleria filtrabile Dark/Light (10 screenshot reali), token Design System e widget riutilizzabili
- `architecture.html` — Diagramma vettoriale interattivo a 5 livelli, Runner `QProcess`, telemetria Qdrant-free e lock singolo HTTP
- `setup.html` — 7 controlli prerequisiti, wizard 5 passi, 3 fasce modelli locali (`llama.cpp` / `Ollama` / `vLLM`), segreti `{env:VAR}` e PyInstaller
- `download.html` — Download diretti Installer Inno Setup / Archivio ZIP portatile, verifica SHA-256 e updater in-app
- `releases.html` — Derivazione da `milkymap/omnimcp` e `marcoand75/omnimcp-engine` (`v0.3.1`), roadmap `v1.2.1`, smoke test offscreen e workflow SemVer
- `404.html` — Pagina errore personalizzata

## Anteprima locale & controlli

Gli ES module (`assets/site.js` + `assets/i18n.js`) richiedono un server HTTP locale:

```powershell
# Aggiorna metriche reali dal codice in site/assets/stats.js
pwsh -NoProfile -File tools/site_update.ps1

# Controllo statico completo (HTML, SEO, IT/EN parity, link, SVG/IMG)
python tools/check_site.py

# Server HTTP locale
python -m http.server 8765 --directory site
```

## Pubblicazione GitHub Pages

Il workflow [`.github/workflows/pages.yml`](../.github/workflows/pages.yml) valida `tools/check_site.py` su ogni push/PR e pubblica `site/` quando la variabile repository `SITE_PUBLISH` è impostata su `true`.
