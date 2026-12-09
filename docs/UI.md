# Interfaccia utente

## 1. Pannelli

| Pannello | Scorciatoie / note |
|---|---|
| Dashboard | barra di stato con pillola e azioni rapide, 6 **tile** con sparkline, **barre percentuali** attivi/ignorati, torta, **tool più usati** (dal log), tabella statistiche per server, tabella operazioni |
| Server MCP | filtro con `QLineEdit.setClearButtonEnabled`, colonna "Attivo" (checkbox), conteggio tool da indice |
| Configurazione | tre tab (json/env/env), validazione al salvataggio, backup `.bak`, formattazione JSON |
| Operazioni | 4 riquadri: Ambiente, Indice, Server, Strumenti + barra di avanzamento |
| Log | filtri testo/livello, scorrimento automatico, salvataggio, font monospace |
| Impostazioni | 5 riquadri con nota esplicativa sotto ciascuno: Generale (lingua, tema), Provider modelli (OpenAI/locale, motore, dispositivo, profilo), Percorsi (deployment), Server (trasporto/host/porta), Comportamento (avvio automatico/manuale, aggiornamento, tray) |

## 2. Tema

- **Chiaro** (predefinito): fondo neutro freddo, accento verde.
- **Scuro**: fondo near-black, pannelli `#111823`, accenti verde/teal.
- Cambio tema da **Visualizza → Tema** o Impostazioni → Aspetto: applicato a runtime
  (solo foglio di stile, senza ricreare lo stile Fusion e senza chiudere l'app).
- CSS in `src/omnimcp_studio/theme.py`; ogni controllo ha stato hover/pressed/focus/disabled
  e le tabelle definiscono `alternate-background-color` per restare leggibili.

## 3. Internazionalizzazione

- Stringhe in `src/omnimcp_studio/i18n.py`, dizionario `it` / `en`.
- `tr("chiave")` per usare una stringa; la lingua attiva è `i18n.translator.language`.
- Ogni vista implementa `retranslate()`; `MainWindow` lo richiama su tutte al cambio lingua.
- Per aggiungere una stringa: inserirla nella tabella `it` **e** `en`, poi chiamare `retranslate()`
  nella vista che la usa (o `refresh_data()` se il valore è calcolato).

## 4. Icona

Generata via codice (`src/omnimcp_studio/icon.py`): 6 nodi collegati a un hub, gradiente ambra.
- usata per finestra, tray e build (`resources/icon.ico`);
- `save_resources()` riscrive `resources/icon.png` e `resources/icon.ico`.

## 5. Barra delle applicazioni (tray)

- disponibile solo se `QSystemTrayIcon.isSystemTrayAvailable()` (in sessioni headless è assente:
  in tal caso la chiusura chiede conferma, senza l'opzione "riduci a icona");
- menu contestuale: mostra / nascondi / esci;
- opzione *"Riduci a icona alla chiusura"* in Impostazioni → Comportamento.

## 6. Chiusura

- Opzione tray attiva → l'app si nasconde (notifica).
- Opzione tray disattiva → dialogo con **Esci dall'app / Riduci a icona / Annulla**
  (due scelte se la tray non è disponibile) e spunta "non chiedere più".

## 7. Stato e avanzamento

- Barra di stato: **timbro di build** (`versione · sorgente/eseguibile · data`),
  stato del servizio (fermo / in esecuzione / operazione in corso),
  barra di avanzamento, ultimo messaggio. Il timbro serve a capire quale codice è
  in esecuzione: modificare il sorgente non cambia un processo già avviato.

- Barra di stato: stato del servizio (fermo / in esecuzione / operazione in corso),
  barra di avanzamento, ultimo messaggio.
- La barra è nascosta a server avviato: `Runner.ready` viene emesso quando il log
  conferma che il servizio è in ascolto.

## 8. Primo avvio: controllo prerequisiti e configurazione guidata

All'avvio (`app.main`) l'app esegue `check_prerequisites()` (`firstrun.py`) su
sette componenti: motore incorporato, cartella deployment, `omnimcp.exe`, `uv`,
`mcp-servers.json`, `OPENAI_API_KEY`, cartella dati scrivibile.

- **Pagina di controllo** (`ui/first_run.py` → `PrereqPage`): mostrata se un
  controllo fallisce. Elenca OK/MANCANTE con dettaglio e offre *Ricontrolla*,
  *Configurazione guidata…*, *Continua comunque* (disabilitato se manca un
  prerequisito critico) e *Esci*.
- **Configurazione guidata** (`SetupWizard`, 5 pagine):
  1. benvenuto + scelta lingua (IT/EN);
  2. ambiente: cartella deployment, creazione da `vendor/omnimcp` se assente e
     `uv sync` (con log live del processo);
  3. server: creazione di `mcp-servers.json` (dal modello del motore oppure vuoto);
  4. configurazione essenziale: chiave API, endpoint, modelli, nome indice,
     cartella Qdrant → scritti in `.env`;
  5. riepilogo.
- Al termine il wizard salva `setup_completed: true` nello stato
  (`%LOCALAPPDATA%\OmniMCP-Studio\state.json`): i successivi avvii aprono
  direttamente la finestra principale.
- `python -m omnimcp_studio --check` stampa il controllo senza aprire l'interfaccia
  (exit 1 solo in caso di prerequisiti critici); `--setup` forza il wizard.

## 9. Dati della dashboard (senza Qdrant)

La dashboard non legge piu' l'indice Qdrant: le statistiche vengono dal file di
configurazione (`mcp-servers.json`) e dal log live del processo OmniMCP, quindi
restano disponibili anche con il server in esecuzione.

**Tile**: server attivi, ignorati e configurati (file di configurazione),
**richieste servite** (`POST /mcp` contate dal log di uvicorn), **tool eseguiti**
(task in background avviati dal router) ed errori di sessione, con sparkline sulle
metriche temporali.

**Utilizzo**: barre percentuali attivi/ignorati, torta di ripartizione e tabella
**Tool piu' usati** (tool, server, esecuzioni, ultimo uso) alimentata dalle righe
`Processing background tool task ... for tool 'X' on server 'Y'`.

**Statistiche per server**: una riga per ogni server configurato con stato, tipo,
tool rilevati in sessione (`[server] Found N tools`) e target.

## 10. Stile e componenti grafici


Il tema (`src/omnimcp_studio/theme.py`) è generato da token condivisi tra chiaro e
scuro, in stile *dashboard di monitoraggio*: fondo neutro freddo, pannelli con
bordo sottile e angoli arrotondati, accento verde, valori grandi con unità inline.

Componenti riutilizzabili (`src/omnimcp_studio/ui/widgets.py`):

| Componente | Uso |
| `Tile` | tile del monitor: etichetta maiuscola, valore grande, unità, didascalia, sparkline |
| `Sparkline` | mini grafico linea/area per serie temporali (QPainter, nessuna dipendenza) |
| `RingGauge` | anello di avanzamento con percentuale centrale |
| `Card` | scheda compatta titolo/valore/nota |
| `make_bar_chart` / `make_pie_chart` | grafici QtCharts con la palette del tema |

Regole di coerenza: una sparkline solo per metriche realmente temporali (richieste
servite, tool eseguiti, errori); le tile senza storia restano senza sparkline; i valori
numerici nelle tabelle sono centrati.

`make_bar_chart` resta disponibile per grafici su richiesta; la dashboard usa solo
`make_pie_chart` (ripartizione attivi/ignorati) e le tile con sparkline.
