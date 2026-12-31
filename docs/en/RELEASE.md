# Release and versioning — SemVer

## 1. Version scheme

**SemVer** `MAJOR.MINOR.PATCH`:

| Bump | When | Example |
|---|---|---|
| `MAJOR` | incompatible changes with earlier versions | `1.4.2` → `2.0.0` |
| `MINOR` | new features, backwards compatible | `1.4.2` → `1.5.0` |
| `PATCH` | fixes, backwards compatible | `1.4.2` → `1.4.3` |

The version is stored in these files (automatically aligned by `scripts\release.ps1`):

- `pyproject.toml` → `[project] version = "X.Y.Z"`
- `src/omnimcp_studio/__init__.py` → `__version__ = "X.Y.Z"`
- `packaging/version_info.txt` (Windows EXE version resource)
- `packaging/installer/OmniMCP-Studio.iss` (Inno Setup 6 script)

Release packages bundle `LICENSE`, `NOTICE.md`, `THIRD-PARTY-NOTICES.txt`,
`README.md`, and `README.it.md` right next to `OmniMCP-Studio.exe`
(`scripts\build-installer.ps1` builds the portable ZIP + `.sha256` and the
Inno Setup 6 installer + `.sha256`). Extended per-version notes live in
`docs/RELEASE_NOTES/<X.Y.Z>.md`.

Git tags carry the `v` prefix: `vX.Y.Z`.

## 2. Preparing a release

1. Update [`CHANGELOG.md`](../CHANGELOG.md): move entries from the
   `## [Unreleased]` section to the new version (date `YYYY-MM-DD`).
2. Bump the version:

   ```powershell
   scripts\release.ps1 -Bump patch          # or minor / major
   scripts\release.ps1 -Version 1.2.0       # explicit version
   scripts\release.ps1 -Bump minor -Tag     # also creates the local git tag
   ```

   The script updates `pyproject.toml`, `__init__.py` and `CHANGELOG.md`
   (`[Unreleased]` section → `[X.Y.Z] — date`). It does **not** commit or push.
3. Verification (mandatory):

   ```powershell
   pwsh -NoProfile -File scripts\smoke-headless.ps1 -NoPause
   scripts\build.bat                       # also verifies the PyInstaller build
   ```

## 3. Publishing

```powershell
git add pyproject.toml src/omnimcp_studio/__init__.py CHANGELOG.md
git commit -m "Release 1.4.3"
git push origin master
git tag -a v1.4.3 -m "OmniMCP-Studio 1.4.3"
git push origin v1.4.3        # triggers the release workflow
```

Pushing the tag triggers [`.github/workflows/release.yml`](../.github/workflows/release.yml), which:

1. runs `scripts\smoke-headless.ps1` (compileall, prerequisites, first run,
   main window, headless);
2. extracts the release notes from `CHANGELOG.md` (`scripts\changelog-notes.ps1`);
3. builds the executable with `scripts\build.bat` (PyInstaller, local `.venv`);
4. runs `scripts\build-installer.ps1` to produce both `OmniMCP-Studio-vX.Y.Z-win64.zip` + `.sha256` and `OmniMCP-Studio-vX.Y.Z-win64-setup.exe` + `.sha256`;
5. publishes the **GitHub Release** with notes and attached artifacts
   (marked as prerelease when the tag contains a dash, e.g. `v1.5.0-rc1`).

## 4. GitHub repository

- Repository name: **`omnimcp-studio`**.
- **Private** repository during development, public for distribution:

  ```powershell
  # creation (from this folder) — private
  gh repo create marcoand75/omnimcp-studio --private --source=. --remote=origin --push

  # switch to public (once the release is ready)
  gh repo edit marcoand75/omnimcp-studio --visibility public --accept-visibility-change-consequences
  ```

- Branches: development on `master`, releases through `vX.Y.Z` tags.
- Secrets: `.gitignore` excludes `.env`, `*.env`, `qdrant_data/`,
  `tool_offloaded_data//`, `omnimcp/` and `mcp/`. `vendor/omnimcp` **is included**
  (path dependency): it only ships `mcp-servers.example.json` and `.env.example`.

## 5. Pre-release versions

Supported SemVer suffixes: `v1.5.0-alpha.1`, `v1.5.0-rc.1`. The workflow
automatically marks such releases as *prerelease* (a dash in the tag).