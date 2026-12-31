# Interfaccia utente

L'interfaccia segue lo standard **Cyber-Editorial Precision (2026)**: struttura
strumentale ad alto contrasto, griglia `8pt`, controllo uniforme a `36px` (`46px`
per la CTA primaria), layout master-detail `7fr/5fr` (colonna singola sotto
`1024px`), supporto nativo a **doppio tema (`light` / `dark`)** e **doppia lingua
(`it` / `en`)**.

## 1. Shell e navigazione (`ui/shell.py`)

- **Top bar (`48px`)**: pulsante menu (`≡`), brand + versione a sinistra, tab di
  navigazione al centro (6 viste), telemetria compatta dell'endpoint, badge
  cliccabile `marcoand75 · MIT`, toggle rapidi tema/lingua e pulsante **`?`**
  (*Guida rapida, aggiornamenti e attribuzioni*) a destra.
- **Footer (`28px`)**: timbro di build (`versione · sorgente/eseguibile · data · Marco Andreacchio (MIT)`),
  stato del servizio (`fermo` / `in esecuzione` / `operazione in corso`), contatore
  coda, barra di avanzamento e stato sintetico del job.
- **Notifiche (toast)**: `ToastHost` ancorato in basso a destra con auto-dismiss a
  `4s` per informazioni/successi e chiusura manuale per gli errori.

## 2. Pannelli

| Pannello | Struttura / note |
|---|---|
| **Dashboard** | Master-detail: hero di stato, 6 **KPI tile**, 3 grafici `QtCharts` (chiamate per server, serie oraria 24h, errori/successi), tabella **Statistiche per server** a 8 colonne, **Tool più usati**, scheda **Attività recente** e pannello **Dettaglio server** alimentati da `GET /health` + `GET /stats` (e `usage_stats.json` offline). |
| **Server MCP** | Master-detail: filtro `QLineEdit.setClearButtonEnabled`, tabella ordinabile a 8 colonne con statistiche da cache (senza bloccare Qdrant) e azioni per singolo server (*Indicizza*, *Ricostruisci*). |
| **Configurazione** | Tre tab (`mcp-servers.json`, `.env`, `mcp-servers.env`) con `CodeEditor`, indicatore `*` per modifiche non salvate, conferma scarto, toolbar `40px`, validazione live e backup `.bak`. |
| **Operazioni** | Master-detail: 4 riquadri scorrevoli (Ambiente, Indice, Server con *Riavvia*, Strumenti) e console **Output del processo** con stripping ANSI. |
| **Log** | Ring buffer (`deque(maxlen=10000)`), filtri categoria e livello (`SegmentedGroup`), contatori live, zoom carattere (`A-`/`A+`), copia righe visibili, *Scorrimento automatico*, *Pulisci* e *Salva log…*. |
| **Impostazioni** | Master-detail: accesso **Locale / LAN / Personalizzato** (default `127.0.0.1`), token API opzionale (`OMNIMCP_AUTH_TOKEN` con Mostra/Genera in `.env`), comportamento chiusura (*Chiedi / Tray / Esci*), stato connessione live con *Test*, **Anteprima** e **Modelli locali**. |

## 3. Tema (`theme.py`)

Tutti i colori provengono esclusivamente dai token semantici in `theme.py`
(nessun hex hardcoded nei componenti o nei grafici):

- **Chiaro** (`light`, predefinito): canvas `#f4f6fa`, superfici `#ffffff` / `#eef2f7`,
  testo `#0f172a`, accenti **Indigo** (`#4f46e5`) e **Cyan** (`#0891b2`).
- **Scuro** (`dark`): canvas `#090b10`, superfici `#0f131c` / `#161b28`,
  testo `#f1f5f9`, accenti **Indigo** (`#6366f1`) e **Cyan** (`#06b6d4`).
- Cambio tema dalla **Top bar** (toggle rapido), da **Visualizza → Tema** o da
  **Impostazioni → Generale**: applicato a runtime tramite sostituzione del QSS e
  notifica agli osservatori (`theme.on_change`, aggiornamento grafici e log).

## 4. Internazionalizzazione (`i18n.py`)

- Dizionari completi `it` / `en` con parità di chiavi verificata e formattazione
  localizzata per numeri (`fmt_number`), orari (`fmt_time`), date (`fmt_datetime`) e
  durate (`fmt_duration`).
- Ogni vista, menu, top bar, toast, pagina prerequisiti e wizard implementa
  `retranslate()`, richiamato da `MainWindow` al cambio lingua senza perdere
  modifiche non salvate negli editor.

## 5. Icona (`icon.py`)

Generata via codice: 6 nodi collegati a un hub, gradiente ambra.
- Usata per finestra, tray e build (`resources/icon.ico`);
- `save_resources()` riscrive `resources/icon.png` e `resources/icon.ico`.

## 6. Barra delle applicazioni, istanza singola e chiusura

- Tray disponibile solo se `QSystemTrayIcon.isSystemTrayAvailable()` con pallino di
  stato dinamico (`running` verde, `external` ciano, `working` ambra, `error`
  rosso, `stopped` grigio).
- Menu contestuale: stato corrente, Mostra / Nascondi, Avvia / Ferma / Riavvia,
  Copia URL, Esci. Attivazione con **solo clic singolo sinistro** (`Trigger`) per
  evitare aperture duplicate.
- Guardia di istanza singola (`QLocalServer` / `QLocalSocket`): un secondo avvio
  risveglia la finestra esistente (anche se nascosta nella tray) ed esce subito.
- Comportamento alla chiusura configurabile (`close_behavior`: `ask`, `tray`,
  `exit`): in modalità `ask` il dialogo offre **Esci dall'app / Riduci a icona /
  Annulla** con spunta *"Ricorda la mia scelta"*.

## 7. Primo avvio: prerequisiti e configurazione guidata

All'avvio (`app.main`) `check_prerequisites()` (`firstrun.py`) verifica 7 componenti:
motore incorporato, cartella deployment, `omnimcp.exe`, `uv`, `mcp-servers.json`,
`OPENAI_API_KEY`, cartella dati scrivibile.

- **Pagina di controllo** (`ui/first_run.py` → `PrereqPage`): mostrata se un
  controllo fallisce; elenca `OK` / `MANCANTE` con dettaglio e offre *Ricontrolla*,
  *Configurazione guidata…*, *Continua comunque* e *Esci*.
- **Configurazione guidata** (`SetupWizard`, 5 pagine): lingua, ambiente (`uv sync`
  con log live), `mcp-servers.json`, configurazione essenziale `.env` (consente
  endpoint locali compatibili OpenAI anche senza `OPENAI_API_KEY`), riepilogo.
- Salva `setup_completed: true` in `%LOCALAPPDATA%\OmniMCP-Studio\state.json`.
- `python -m omnimcp_studio --check` stampa il controllo senza GUI (`exit 1` solo
  su prerequisiti critici); `--setup` forza il wizard.

## 8. Dati della dashboard (senza Qdrant)

La dashboard legge il file `mcp-servers.json` e il log live del processo OmniMCP,
restando disponibile anche quando il server tiene il lock su `qdrant_data`:
- **Tile**: server attivi, ignorati, configurati; **richieste servite** (`POST /mcp`),
  **tool eseguiti** e **errori di sessione** con sparkline temporali.
- **Utilizzo**: barre percentuali, grafico a ciambella e tabella **Tool più usati**.
- **Statistiche per server** e **Attività recente**: tabelle ordinabili con
  `SortItem` numerico/temporale e `StatusPillDelegate`.

## 9. Componenti riutilizzabili (`ui/widgets.py`)

| Componente | Uso |
|---|---|
| `Tile` / `Sparkline` | tile KPI con eventuale mini-grafico QPainter |
| `StatusPill` / `StatusPillDelegate` | badge semantico in card e celle di tabella |
| `SegmentedGroup` | gruppo radio segmentato (`36px`) |
| `CodeEditor` | editor monospace con toolbar `40px`, gutter, contatori e badge validazione |
| `configure_table` / `SortItem` / `mutate_table` | tabelle ordinabili `44px/38px` con colonne monospace tabulari |
| `sync_splitter_orientation` | passaggio automatico a colonna singola sotto `1024px` |
| `make_pie_chart` / `make_bar_chart` | grafici QtCharts con palette dai token del tema |
