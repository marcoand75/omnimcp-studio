# Sviluppo

## 1. Ambiente

```powershell
uv --project E:\OMNIMCP-Studio sync            # interfaccia (+ extra 'build' se serve)
uv --project E:\OMNIMCP-Studio\omnimcp sync    # motore nella deployment
```

Python ≥ 3.12, `uv` per la gestione dei pacchetti.

## 2. Comandi utili

| Comando | Scopo |
|---|---|
| `scripts\run.bat` | avvia l'interfaccia |
| `uv run omnimcp-studio` | equivalente da riga di comando |
| `uv run python -m compileall src` | controllo sintassi |
| `scripts\build.bat` | eseguibile PyInstaller |
| `QT_QPA_PLATFORM=offscreen uv run python <smoke>` | test headless dell'interfaccia |

## 3. Pattern di verifica headless

L'interfaccia è testabile senza schermo:

```python
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication
from omnimcp_studio.app import MainWindow
from omnimcp_studio.config import AppPaths

paths = AppPaths().load_state()
app = QApplication([])
window = MainWindow(paths)      # costruisce tutte le viste
window.show()
# ... azioni e asserzioni con app.processEvents()
os._exit(0)                     # evita i thread non-daemon di pyzmq/tornado
```

Per isolare un test dal Qdrant reale si crea una deployment temporanea
(copia di `.env` con `QDRANT_DATA_PATH` e `TOOL_OFFLOADED_DATA_PATH` ridiretti).

Per i dialoghi modali: sostituire `QMessageBox` **nel modulo** (`app.QMessageBox = FakeDialog`)
così il test non si blocca.

## 4. Aggiungere una vista

1. creare `src/omnimcp_studio/ui/nuova_vista.py` con:
   - costruttore `(paths, runner, bus, parent=None)`;
   - metodo `retranslate()` che aggiorna testi da `i18n.tr(...)`;
   - segnali per le azioni (`Signal`).
2. aggiungere le stringhe in `i18n.py` (**it** e **en**);
3. registrarla in `app.py`: costruzione, `addTab` con chiave i18n, aggiunta a `self._views`
   (così `retranslate()` la copre) e a `self.tab_keys`;
4. stilarla via CSS esistente (nomi oggetto: `card`, `muted`, `heroTitle`, `led`).

## 5. Aggiungere un'operazione al Runner

1. metodo in `Runner` che chiama `self._start(nome_task, exe, args)`;
2. se serve un nuovo evento di log, aggiungere il pattern in `Runner._parse`;
3. esporre il pulsante in `OperationsView` (o in Dashboard tramite `quick_action`);
4. i18n per etichette/messaggi.

## 6. Sincronizzare le due copie di OmniMCP

```powershell
$src = "E:\OMNIMCP-Studio\vendor\omnimcp\src\omnimcp"
$dst = "E:\OMNIMCP-Studio\omnimcp\src\omnimcp"
Copy-Item "$src\*.py" $dst -Force
Copy-Item "$src\services\*.py" "$dst\services" -Force
Copy-Item "$src\tools\*.py" "$dst\tools" -Force
```

Poi riverificare con `compileall` su entrambe e una smoke test del flusso interessato.

## 7. Regole di stile

- type hints obbligatorie, `from __future__ import annotations`;
- commenti e stringhe utente in italiano (il codice resta in inglese);
- log del runner senza segreti;
- nessuna formattazione massiva di file non toccati: diff minimi;
- nuove configurazioni sempre con valore predefinito sicuro.

## 8. Prima di chiudere una modifica

1. `uv run python -m compileall src` (e sul motore se toccato);
2. smoke headless del flusso modificato;
3. avvio reale di `scripts\run.bat` (o dell'eseguibile) per confermare che non esce subito;
4. commit con messaggio descrittivo (`git -C E:\OMNIMCP-Studio ...`).