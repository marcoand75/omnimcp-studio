# Development

## 1. Environment

```powershell
uv --project E:\OMNIMCP-Studio sync            # UI (+ 'build' extra if needed)
uv --project E:\OMNIMCP-Studio\omnimcp sync    # engine in the deployment
```

Python ≥ 3.12, `uv` for package management.

## 2. Useful commands

| Command | Purpose |
|---|---|
| `scripts\run.bat` | starts the UI |
| `uv run omnimcp-studio` | command line equivalent |
| `uv run python -m compileall src` | syntax check |
| `python -m omnimcp_studio --check` | prints the prerequisite check (exit 1 if critical) |
| `python -m omnimcp_studio --setup` | opens the first-run setup wizard |
| `scripts\smoke-headless.ps1` | compileall + checks + first run + main window, headless |
| `scripts\setup.ps1` | prepares the environments (uv) and starts the app |
| `scripts\build.bat` | PyInstaller executable (uses the local `.venv`) |
| `scripts\release.ps1 -Bump patch` | prepares a SemVer release (does not commit/push) |
| `QT_QPA_PLATFORM=offscreen uv run python <smoke>` | headless UI test |

## 3. Headless verification pattern

The script used by the CI/release workflows is `scripts\smoke_headless.py`
(run by `scripts\smoke-headless.ps1`): prerequisite checks, check page,
setup-wizard application and main window in IT/EN, with a temporary
`LOCALAPPDATA`.

The UI can be tested without a screen:

```python
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication
from omnimcp_studio.app import MainWindow
from omnimcp_studio.config import AppPaths

paths = AppPaths().load_state()
app = QApplication([])
window = MainWindow(paths)      # builds all views
window.show()
# ... actions and assertions with app.processEvents()
os._exit(0)                     # avoids pyzmq/tornado non-daemon threads
```

To isolate a test from the real Qdrant, create a temporary deployment
(copy of `.env` with `QDRANT_DATA_PATH` and `TOOL_OFFLOADED_DATA_PATH` redirected).

For modal dialogs: replace `QMessageBox` **in the module** (`app.QMessageBox = FakeDialog`)
so the test does not block.

## 4. Adding a view

1. create `src/omnimcp_studio/ui/nuova_vista.py` with:
   - constructor `(paths, runner, bus, parent=None)`;
   - `retranslate()` method that updates texts from `i18n.tr(...)`;
   - signals for actions (`Signal`).
2. add the strings in `i18n.py` (**it** and **en**);
3. register it in `app.py`: construction, `addTab` with i18n key, addition to `self._views`
   (so `retranslate()` covers it) and to `self.tab_keys`;
4. style it via the tokens/object names in `theme.py` (`card`, `muted`, `faint`, `mono`,
   `h2`, `kicker`, `pillSuccess`…) and shared helpers in `ui/widgets.py`
   (`configure_table`, `mutate_table`, `sync_splitter_orientation`).

## 5. Adding an operation to the Runner

1. method in `Runner` that calls `self._start(nome_task, exe, args)`;
2. if a new log event is needed, add the pattern in `Runner._parse`;
3. expose the button in `OperationsView` (or in Dashboard via `quick_action`);
4. i18n for labels/messages.

## 6. Synchronizing the two copies of OmniMCP

```powershell
$src = "E:\OMNIMCP-Studio\vendor\omnimcp\src\omnimcp"
$dst = "E:\OMNIMCP-Studio\omnimcp\src\omnimcp"
Copy-Item "$src\*.py" $dst -Force
Copy-Item "$src\services\*.py" "$dst\services" -Force
Copy-Item "$src\tools\*.py" "$dst\tools" -Force
```

Then re-verify with `compileall` on both and a smoke test of the affected flow.

## 7. Style rules

- mandatory type hints, `from __future__ import annotations`;
- comments and user strings in Italian (the code stays in English);
- runner logs without secrets;
- no mass formatting of untouched files: minimal diffs;
- new configurations always with a safe default value.

## 8. Before closing a change

1. `uv run python -m compileall src` (and on the engine if touched);
2. headless smoke test of the modified flow;
3. real launch of `scripts\run.bat` (or of the executable) to confirm it does not exit immediately;
4. commit with a descriptive message (`git -C E:\OMNIMCP-Studio ...`).

## 9. Release

The whole process (SemVer bump, CHANGELOG, tag, GitHub workflow, artifacts) is
described in [`docs/RELEASE.md`](RELEASE.md). In short:
`scripts\release.ps1 -Bump <major|minor|patch>` → checks → commit → tag `vX.Y.Z`
→ push the tag (the `.github/workflows/release.yml` workflow builds and publishes).