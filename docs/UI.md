# Interfaccia utente

## 1. Pannelli

| Pannello | Scorciatoie / note |
|---|---|
| Dashboard | LED di stato, azioni rapide, 7 card, grafici QtCharts, tabella attività |
| Server MCP | filtro con `QLineEdit.setClearButtonEnabled`, colonna "Attivo" (checkbox), conteggio tool da indice |
| Configurazione | tre tab (json/env/env), validazione al salvataggio, backup `.bak`, formattazione JSON |
| Operazioni | 4 riquadri: Ambiente, Indice, Server, Strumenti + barra di avanzamento |
| Log | filtri testo/livello, scorrimento automatico, salvataggio, font monospace |
| Impostazioni | 5 riquadri: Generale, Aspetto, Percorsi, Server, Comportamento |

## 2. Tema

- **Chiaro** (predefinito): fondo `#F7F6F3`, accento ambra `#E8930C`.
- **Scuro**: fondo `#191714`, pannelli `#221F1C`, stesso accento.
- Cambio tema da **Visualizza → Tema** o Impostazioni → Aspetto.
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

- Barra di stato: stato del servizio (fermo / in esecuzione / operazione in corso),
  barra di avanzamento, ultimo messaggio.
- La barra è nascosta a server avviato: `Runner.ready` viene emesso quando il log
  conferma che il servizio è in ascolto.