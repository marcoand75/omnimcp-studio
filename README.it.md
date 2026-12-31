# OmniMCP-Studio (Italiano)

**Interfaccia desktop Windows (PySide6) per [OmniMCP Engine](https://github.com/marcoand75/omnimcp-engine)** — router semantico MCP con controllo completo del ciclo di vita, editor validato, telemetria live `GET /health` + `GET /stats`, modelli locali in-app (`llama.cpp` / Ollama / vLLM), installer Windows e aggiornamento diretto verificato via SHA-256 da GitHub.

> Preferisci l'inglese? Consulta **[README.md](README.md)** · **[Documentazione EN](docs/en/UI.md)**

---

## Collegamenti rapidi

- **Sito & Download**: [marcoand75.github.io/omnimcp-studio](https://marcoand75.github.io/omnimcp-studio/) · [download.html](https://marcoand75.github.io/omnimcp-studio/download.html)
- **GitHub Releases (ZIP portatile & Installer Windows)**: [releases](https://github.com/marcoand75/omnimcp-studio/releases)
- **Motore semantico (`vendor/omnimcp`)**: [marcoand75/omnimcp-engine](https://github.com/marcoand75/omnimcp-engine) · [Docs Engine](https://marcoand75.github.io/omnimcp-engine/)
- **Autore**: **Marco Andreacchio** ([marcoand75](https://github.com/marcoand75) · [marcoand75.github.io](https://marcoand75.github.io/))
- **Upstream & Licenza**: derivato da [milkymap/omnimcp](https://github.com/milkymap/omnimcp) © 2025 Ibrahima BA — **MIT License** (`LICENSE`, `NOTICE.md`, `THIRD-PARTY-NOTICES.txt`)

## Installazione rapida

1. Scarica da **[GitHub Releases](https://github.com/marcoand75/omnimcp-studio/releases)** o da **[download.html](https://marcoand75.github.io/omnimcp-studio/download.html)**:
   - **`OmniMCP-Studio-v1.2.2-win64-setup.exe`** (Installer Inno Setup per-user, icone menu Start/Desktop, disinstallazione pulita), oppure
   - **`OmniMCP-Studio-v1.2.2-win64.zip`** (archivio portatile zero-install).
2. Al primo avvio, il **controllo prerequisiti** e la **configurazione guidata in 5 passi** preparano l'ambiente `uv`, `mcp-servers.json` e `.env` (anche con endpoint locali compatibili OpenAI senza chiave API).
3. Puoi verificare e installare gli aggiornamenti direttamente dall'app dal pulsante **`?`** nella barra superiore (**Guida rapida → Aggiornamenti**) con controllo automatico SHA-256.

## Build locale & verifiche

```powershell
# Clona ed prepara l'ambiente virtuale (incluso extra build per PyInstaller)
uv sync --extra build

# Suite headless Qt offscreen + compileall
pwsh -NoProfile -File scripts\smoke-headless.ps1 -NoPause

# Build eseguibile portatile (dist\OmniMCP-Studio\OmniMCP-Studio.exe)
scripts\build.bat

# Crea archivio ZIP + SHA256 e (se Inno Setup 6 è installato) l'installer .exe
pwsh -NoProfile -File scripts\build-installer.ps1
```

## Documentazione completa

- [Indice docs](docs/README.md) · [Architettura](docs/ARCHITECTURE.md) · [Interfaccia UI](docs/UI.md)
- [Configurazione](docs/CONFIGURATION.md) · [Operazioni & CLI](docs/OPERATIONS.md)
- [Sviluppo](docs/DEVELOPMENT.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Rilascio](docs/RELEASE.md)
