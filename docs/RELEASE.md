# Release e versionamento — Versionamento SemVer

## 1. Schema di versione

**SemVer** `MAJOR.MINOR.PATCH`:

| Incremento | Quando | Esempio |
|---|---|---|
| `MAJOR` | cambiamenti incompatibili con le versioni precedenti | `1.4.2` → `2.0.0` |
| `MINOR` | nuove funzionalità, compatibili | `1.4.2` → `1.5.0` |
| `PATCH` | correzioni, compatibili | `1.4.2` → `1.4.3` |

La versione è memorizzata nei punti seguenti (allineati automaticamente da `scripts\release.ps1`):

- `pyproject.toml` → `[project] version = "X.Y.Z"`
- `src/omnimcp_studio/__init__.py` → `__version__ = "X.Y.Z"`
- `packaging/version_info.txt` (risorsa versione EXE Windows)
- `packaging/installer/OmniMCP-Studio.iss` (script Inno Setup 6)

I pacchetti release comprendono `LICENSE`, `NOTICE.md`, `THIRD-PARTY-NOTICES.txt`,
`README.md` e `README.it.md` accanto a `OmniMCP-Studio.exe` (`scripts\build-installer.ps1`
crea lo zip portabile + `.sha256` e l'installer Inno Setup 6 + `.sha256`).
Le note estese per versione vivono in `docs/RELEASE_NOTES/<X.Y.Z>.md`.

I tag git hanno il prefisso `v`: `vX.Y.Z`.

## 2. Preparare una release

1. Aggiornare il [`CHANGELOG.md`](../CHANGELOG.md): spostare le voci dalla
   sezione `## [Unreleased]` alla nuova versione (data `AAAA-MM-GG`).
2. Bump della versione:

   ```powershell
   scripts\release.ps1 -Bump patch          # oppure minor / major
   scripts\release.ps1 -Version 1.2.0       # versione esplicita
   scripts\release.ps1 -Bump minor -Tag     # crea anche il tag git locale
   ```

   Lo script aggiorna `pyproject.toml`, `__init__.py` e il `CHANGELOG.md`
   (sezione `[Unreleased]` → `[X.Y.Z] — data`). **Non committa e non pusha.**
3. Verifiche (obbligatorie):

   ```powershell
   pwsh -NoProfile -File scripts\smoke-headless.ps1 -NoPause
   scripts\build.bat                       # verifica anche il build PyInstaller
   ```

## 3. Pubblicazione

```powershell
git add pyproject.toml src/omnimcp_studio/__init__.py CHANGELOG.md
git commit -m "Release 1.4.3"
git push origin master
git tag -a v1.4.3 -m "OmniMCP-Studio 1.4.3"
git push origin v1.4.3        # scatena il workflow di release
```

Il push del tag attiva [`.github/workflows/release.yml`](../.github/workflows/release.yml), che:

1. esegue `scripts\smoke-headless.ps1` (compileall, prerequisiti, primo avvio,
   finestra principale in modalità headless);
2. estrae le note di rilascio dal `CHANGELOG.md` (`scripts\changelog-notes.ps1`);
3. costruisce l'eseguibile con `scripts\build.bat` (PyInstaller, `.venv` locale);
4. impacchetta tramite `scripts\build-installer.ps1` sia `OmniMCP-Studio-vX.Y.Z-win64.zip` + `.sha256` sia `OmniMCP-Studio-vX.Y.Z-win64-setup.exe` + `.sha256`;
5. pubblica la **GitHub Release** con le note e tutti gli artefatti allegati
   (prerelease se il tag contiene un trattino, es. `v1.5.0-rc1`).

## 4. Repository GitHub

- Nome repository: **`omnimcp-studio`**.
- Repository **privato** durante lo sviluppo, poi pubblico per la distribuzione:

  ```powershell
  # creazione (da questa cartella) — privato
  gh repo create marcoand75/omnimcp-studio --private --source=. --remote=origin --push

  # passaggio a pubblico (quando la release è pronta)
  gh repo edit marcoand75/omnimcp-studio --visibility public --accept-visibility-change-consequences
  ```

- Rami: sviluppo su `master`, release tramite tag `vX.Y.Z`.
- Segreti: `.gitignore` esclude `.env`, `*.env`, `qdrant_data/`,
  `tool_offloaded_data//`, `omnimcp/` e `mcp/`. `vendor/omnimcp` è **incluso**
  (dipendenza di percorso): contiene solo `mcp-servers.example.json` e `.env.example`.

## 5. Versioni pre-release

Suffissi SemVer gestiti: `v1.5.0-alpha.1`, `v1.5.0-rc.1`. Il workflow marca
automaticamente la release come *prerelease* (presenza di `-` nel tag).