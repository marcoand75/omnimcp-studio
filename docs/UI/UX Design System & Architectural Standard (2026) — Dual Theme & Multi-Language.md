# UI/UX Design System & Architectural Standard (2026) — Dual Theme & Multi-Language
> **Target:** Desktop / Web Apps, Local AI Studios, Creative & Engineering Tools
> **Estetica:** *Cyber-Editorial Precision* — Pulizia strutturale moderna ed elegante (stile Linear / Raycast / DaVinci Resolve) con accenti neon controllati, gerarchia visiva ad alto contrasto, supporto nativo **Doppio Tema (`dark` / `light`)** e **Doppia Lingua (`it` / `en`)**.
> **Destinatario:** LLM / Coding Agent (istruzioni prescrittive per refactoring e generazione UI).

---

## 1. Filosofia e Principi Non Negoziabili
1. **Gerarchia prima della decorazione:** Il cyberpunk in ambito produttivo non è caos cromatico né font illeggibili; è **precisione strumentale** con superfici coerenti (`dark` per sessioni prolungate e ambienti scuri, `light` per ambienti luminosi e leggibilità editoriale), bordi nitidi da `1px`, dati telemetrici in monospace e accenti luminosi usati **esclusivamente** per stato attivo, focus e CTA primaria.
2. **Parità funzionale e di contrasto tra temi:** Il cambio tema (`dark` ↔ `light`) non deve limitarsi a invertire bianco e nero: ogni superficie, bordo, ombra, grafico (`canvas`), badge e accento deve essere calibrato per mantenere un contrasto leggibile (`>= 4.5:1` per il testo normale) senza abbagliamenti né grigi spenti.
3. **Densità adattiva (Progressive Disclosure):** Mostra subito solo ciò che serve al task corrente. Parametri avanzati, log di sistema e debug vivono in drawer collassabili, tab dedicate o modali contestuali.
4. **Un solo fuoco primario per schermata:** Ogni vista deve avere **un'unica CTA primaria** ad alto contrasto. Tutte le altre azioni sono secondarie (`outline`/`surface`) o terziarie (`ghost`).
5. **Feedback deterministico:** Nessuna azione deve sembrare "morta". Ogni click produce cambio di stato immediato (`hover` → `active` → `loading/progress` → `toast/badge`), con tempi stimati (ETA), stati discreti e messaggi d'errore azionabili.
6. **Coerenza spaziale (8pt Grid System):** Ogni padding, margin, gap e dimensione componente deve essere un multiplo di `4px` o `8px` (`4, 8, 12, 16, 24, 32, 48`).

---

## 2. Design Tokens (Dark & Light Theme)

Definisci sempre le variabili semantiche in `:root` (default `dark`) e sovrascrivile in `[data-theme="light"]`. **Vietato** usare colori hex hardcoded nei componenti o nei disegni su `<canvas>` (leggi sempre i token tramite `getComputedStyle`).

```css
:root,
[data-theme="dark"] {
  /* === SURFACES === */
  --bg-canvas: #090b10;
  --bg-surface-1: #0f131c;
  --bg-surface-2: #161b28;
  --bg-surface-3: #1e2536;
  --bg-glass: rgba(15, 19, 28, 0.82);

  /* === BORDERS & DIVIDERS === */
  --border-subtle: rgba(148, 163, 184, 0.12);
  --border-default: rgba(148, 163, 184, 0.22);
  --border-focus: #38bdf8;
  --border-glow: rgba(56, 189, 248, 0.35);

  /* === TYPOGRAPHY === */
  --text-primary: #f1f5f9;
  --text-secondary: #94a3b8;
  --text-muted: #64748b;
  --text-on-accent: #ffffff;

  /* === ACCENTS === */
  --accent-primary: #6366f1;
  --accent-primary-hover: #818cf8;
  --accent-cyan: #06b6d4;
  --accent-magenta: #ec4899;
  --accent-grad: linear-gradient(135deg, #6366f1 0%, #06b6d4 100%);

  /* === SEMANTIC STATUS === */
  --status-success: #10b981;
  --status-success-bg: rgba(16, 185, 129, 0.14);
  --status-warning: #f59e0b;
  --status-warning-bg: rgba(245, 158, 11, 0.14);
  --status-danger: #ef4444;
  --status-danger-bg: rgba(239, 68, 68, 0.14);

  /* === TELEMETRY & CHARTS === */
  --chart-vram: #818cf8;
  --chart-ram: #10b981;
  --chart-grid: rgba(148, 163, 184, 0.14);

  /* === GEOMETRY & ELEVATION === */
  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 14px;
  --radius-pill: 9999px;
  --shadow-card: 0 6px 22px -6px rgba(0, 0, 0, 0.55);
  --shadow-glow: 0 0 20px -4px rgba(99, 102, 241, 0.45);
}

[data-theme="light"] {
  /* === SURFACES === */
  --bg-canvas: #f4f6fa;
  --bg-surface-1: #ffffff;
  --bg-surface-2: #eef2f7;
  --bg-surface-3: #e2e8f0;
  --bg-glass: rgba(255, 255, 255, 0.86);

  /* === BORDERS & DIVIDERS === */
  --border-subtle: rgba(15, 23, 42, 0.08);
  --border-default: rgba(15, 23, 42, 0.16);
  --border-focus: #0891b2;
  --border-glow: rgba(79, 70, 229, 0.25);

  /* === TYPOGRAPHY === */
  --text-primary: #0f172a;
  --text-secondary: #475569;
  --text-muted: #64748b;
  --text-on-accent: #ffffff;

  /* === ACCENTS (leggermente più saturi per contrasto su sfondi chiari) === */
  --accent-primary: #4f46e5;
  --accent-primary-hover: #4338ca;
  --accent-cyan: #0891b2;
  --accent-magenta: #db2777;
  --accent-grad: linear-gradient(135deg, #4f46e5 0%, #0891b2 100%);

  /* === SEMANTIC STATUS === */
  --status-success: #059669;
  --status-success-bg: rgba(5, 150, 105, 0.11);
  --status-warning: #d97706;
  --status-warning-bg: rgba(217, 119, 6, 0.12);
  --status-danger: #dc2626;
  --status-danger-bg: rgba(220, 38, 38, 0.11);

  /* === TELEMETRY & CHARTS === */
  --chart-vram: #4f46e5;
  --chart-ram: #059669;
  --chart-grid: rgba(15, 23, 42, 0.09);

  /* === GEOMETRY & ELEVATION === */
  --shadow-card: 0 4px 16px -4px rgba(15, 23, 42, 0.08);
  --shadow-glow: 0 8px 20px -6px rgba(79, 70, 229, 0.35);
}

```

---

## 3. Standard Doppio Tema (`dark` / `light`) e Doppia Lingua (`it` / `en`)

### 3.1 Gestione Doppio Tema

* **Inizializzazione pre-paint:** applica `data-theme` su `<html>` in uno script sincrono nell `<head>` leggendo `localStorage` (con fallback su `window.matchMedia('(prefers-color-scheme: dark)')`) prima del primo render, così da evitare flash bianco/nero (*FOUC*).
* **Persistenza e controllo:** salva la scelta in `localStorage` (`app-theme`) e aggiorna `document.documentElement.setAttribute('data-theme', theme)`. Il pulsante di switch deve mostrare sempre chiaramente l'azione o lo stato corrente con `aria-pressed` e `aria-label` tradotti.
* **Overlay, badge e media:** evita overlay scuri fissi (`rgba(0,0,0,0.8)`) sulle card in tema chiaro; usa superfici legate ai token (`var(--bg-glass)` o badge semantici) e aggiungi `color-scheme: dark` / `color-scheme: light` sul root per allineare scrollbar, input nativi e `<select>`.

### 3.2 Gestione Doppia Lingua (`it` / `en`)

* **Fonte unica di traduzione:** centralizza tutte le stringhe visibili in un dizionario/JSON strutturato per chiave (`section.key`) con varianti `it` ed `en`. Evita stringhe UI cablate dentro la logica di rendering.
* **Persistenza e attributo `lang`:** salva la lingua in `localStorage` (`app-lang`), imposta `document.documentElement.setAttribute('lang', lang)` e riapplica traduzioni, `placeholder`, `title`/`aria-label`, formattazione date/numeri (`Intl.DateTimeFormat` / `Intl.NumberFormat`) e componenti dinamici (`stepper`, tabelle, `about`, messaggi di stato).
* **Lunghezza testo e layout:** le frasi in italiano sono mediamente il `15–25%` più lunghe di quelle in inglese. Progetta bottoni, tab e card con `min-width` / `gap` adeguati, `white-space: nowrap` solo dove sicuro e troncatura controllata (`text-overflow: ellipsis`) con attributo `title` completo dove necessario.
* **Fallback sicuro:** se manca una chiave nella lingua attiva, ripiega sulla lingua secondaria o sulla chiave stessa senza mai mostrare `undefined` o `null`.

---

## 4. Tipografia e Gerarchia Testuale

* **Font UI (`--font-sans`):** usato per titoli, label, pulsanti, descrizioni e istruzioni.
* **Font Telemetria (`--font-mono`):** obbligatorio per numeri, VRAM/RAM, timer, ETA, percentuali, ID job, tag (`<Picture 1>`), percorsi file e console log. Usare sempre `font-variant-numeric: tabular-nums` per evitare salti visivi durante l'aggiornamento dei contatori.
* **Scala dimensionale rigorosa (mai scendere sotto `11px` per testo leggibile):**
* **Page / App Title:** `15px–16px`, weight `700`, tracking `-0.01em`.
* **Section / Card Header:** `13px–14px`, weight `600`, colore `--text-primary`.
* **Form Label:** `11px`, weight `600`, `text-transform: uppercase`, `letter-spacing: 0.05em`, colore `--text-secondary`.
* **Body / Input Value:** `13px`, weight `400–500`, `line-height: 1.45`.
* **Helper / Hint Text:** `11.5px`, colore `--text-muted`, max 1 riga sotto l'input.
* **Micro-badge / Tag:** `11px` monospace, weight `600`.



---

## 5. Architettura del Layout e Navigazione

### 5.1 Shell Applicativa (3 Zone Fisse)

1. **Top Bar (`height: 48px`):**
* **Sinistra:** Logo badge (`28x28px`) + Nome App + Version pill.
* **Centro:** Navigazione principale (Tab bar orizzontale pulita). Max 5–6 voci.
* **Destra:** Telemetria compatta live (stato motore + VRAM + RAM) + switch tema (`dark`/`light`) e lingua (`IT`/`EN`).


2. **Workspace Area (`flex: 1`, `max-width: 1440px`, `padding: 16px`):**
* **Layout Master-Detail / Split 60/40 (`grid-template-columns: minmax(0, 7fr) minmax(0, 5fr)`):**
* **Colonna Sinistra (Input & Controllo):** Wizard a step o form raggruppati per dominio logico.
* **Colonna Destra (Monitoraggio & Output, `position: sticky; top: 16px`):** Risorse live, pipeline di esecuzione, coda job e player/anteprima risultato. Sempre visibile senza dover scrollare.


* **Responsive:** Sotto `1024px` collassa in colonna singola (`1fr`).


3. **Status Footer (`height: 28px`):**
* Stato connessione backend/WebSocket, coda attiva e stato sintetico del job corrente.



### 5.2 Regole per Menu e Tab

* **Tab attive:** evidenziate con background `--bg-surface-3`, testo `--text-primary` e una linea inferiore o pill accentata (`2px solid var(--accent-cyan)`). Non usare gradienti pesanti su tutte le tab.
* **Badge contatori:** se una tab ha elementi pendenti (es. `Coda (2)` o `Setup (!)`), mostrare un pill numerico compatto accanto al testo.
* **Wizard / Stepper:**
* Usare per flussi sequenziali con dipendenze (es. *Parametri → Media → Prompt → Verifica → Genera*).
* Ogni step mostra chiaramente: **numero/check**, **titolo breve**, **stato** (`done`, `current`, `locked`).
* Consentire navigazione libera tra gli step già sbloccati.



---

## 6. Standard dei Componenti UI

### 6.1 Pannelli e Card

* Ogni card deve avere: `background: var(--bg-surface-1)`, `border: 1px solid var(--border-subtle)`, `border-radius: var(--radius-md)`, `padding: 16px`, `box-shadow: var(--shadow-card)`.
* **Divisori interni:** preferire lo spazio (`gap: 12px` o `16px`) alle linee orizzontali (`<hr>`). Usare `border-top: 1px solid var(--border-subtle)` solo per separare l'header o il footer della card dal corpo.
* **Raggruppamento campi:** mai più di 3–4 controlli per riga (`grid-template-columns: repeat(auto-fit, minmax(160px, 1fr))`).

### 6.2 Input, Select e Controlli Form

* **Altezza uniforme:** tutti gli `<input>`, `<select>` e pulsanti inline devono avere altezza fissa `36px` (`padding: 0 12px`) per allineamento orizzontale perfetto.
* **Stati visivi obbligatori:**
* `default`: `bg: var(--bg-surface-2)`, `border: 1px solid var(--border-default)`.
* `hover`: `border-color: var(--text-muted)`.
* `focus-visible`: `border-color: var(--border-focus)`, `box-shadow: 0 0 0 3px var(--border-glow)`, `outline: none`.
* `disabled`: `opacity: 0.45`, `cursor: not-allowed`.


* **Toggle / Chip selezionabili:** usare per opzioni booleane o scelte multiple rapide (es. *Anteprima Live*, *Conserva Volto*). Stato attivo: bordo `--accent-cyan`, sfondo `rgba(6, 182, 212, 0.12)` (o `rgba(8, 145, 178, 0.12)` in light), icona check visibile.

### 6.3 Gerarchia dei Pulsanti

1. **Primary CTA (1 per vista):** `background: var(--accent-grad)`, testo `var(--text-on-accent)`, `font-weight: 700`, `height: 44px` (o `48px` per azione finale), `box-shadow: var(--shadow-glow)`.
2. **Secondary Action:** `background: var(--bg-surface-2)`, `border: 1px solid var(--border-default)`, testo `--text-primary`, `height: 36px`.
3. **Ghost / Utility:** `background: transparent`, testo `--text-secondary`, hover `--bg-surface-2`.
4. **Destructive (Stop / Elimina):** `background: var(--status-danger-bg)`, `border: 1px solid rgba(239, 68, 68, 0.4)`, testo `--status-danger`. Mai rosso pieno salvo conferma modale irreversibile.

### 6.4 Media Card & Asset Grid (Upload / Reference)

* Griglia responsive `repeat(auto-fill, minmax(150px, 1fr))`, `gap: 10px`.
* Ogni card mostra:
* **Top-left:** Badge indice/tag in monospace (`<Picture 1>`) su sfondo scuro semi-opaco (`rgba(9, 11, 16, 0.78)` con `color: #f8fafc` e `backdrop-filter: blur(4px)`), leggibile sia su foto chiare che scure.
* **Top-right:** Pulsante rimozione (`22x22px`), visibile su hover/focus.
* **Bottom:** Controllo ruolo (`<select>` compatto) + azione rapida (`+ tag`).


* **Empty State:** box con bordo tratteggiato (`1px dashed var(--border-default)`), icona, istruzione chiara e area interamente cliccabile / drag-and-drop.

### 6.5 Telemetria, Progress e Stato Pipeline

* **Pipeline a fasi (Stepper orizzontale):** segmenti separati da `4px` che mostrano chiaramente fase completata (`--status-success`), in corso (`--accent-cyan` con animazione discreta) e in attesa (`--bg-surface-3`).
* **Metriche critiche (VRAM / RAM / ETA):** usare card KPI compatte (`2x2` o `3x1`) con etichetta uppercase `11px` sopra e valore monospace `14px` bold (`tabular-nums`) sotto.
* **Toast Notifications:** posizionati in basso a destra, auto-dismiss dopo `4s` per info/successo, persistenti (con pulsante chiusura) per errori critici.

---

## 7. Regole UX, Doppio Tema, Doppia Lingua & Accessibilità (Checklist per l'AI)

Prima di finalizzare qualsiasi modifica o schermata, verifica questi requisiti:

* [ ] **Doppio tema completo (`dark` / `light`):** entrambi i temi usano i token CSS, mantengono alto contrasto su testo, bordi, tabelle, modali e grafici `<canvas>`, e persistono in `localStorage` senza flash iniziale.
* [ ] **Doppia lingua completa (`it` / `en`):** tutte le etichette, pulsanti, hint, messaggi di stato, errori, `aria-label` e componenti dinamici sono tradotti e aggiornati istantaneamente allo switch lingua, tenendo conto delle diverse lunghezze testuali.
* [ ] **Zero gergo tecnico esposto inutilmente:** traduci nomi di nodi o parametri interni in etichette comprensibili all'utente, lasciando i dettagli tecnici nei tooltip o nei log.
* [ ] **Prevenzione errori (Guardrails):** disabilita i pulsanti di avanzamento/generazione quando mancano prerequisiti, spiegando il motivo con un hint inline (es. *"Carica almeno 1 immagine per continuare"* / *"Upload at least 1 image to continue"*).
* [ ] **Navigazione da tastiera:** ogni controllo interattivo deve essere raggiungibile via `Tab`, con `:focus-visible` ben visibile; `Esc` chiude sempre modali e drawer.
* [ ] **Stati vuoti significativi:** nessuna tabella, lista o player deve apparire come un riquadro vuoto rotto; mostra sempre un messaggio orientato all'azione.
* [ ] **Protezione dati in ingresso:** sanitizza sempre gli input utente prima di interpolarli in prompt, comandi o DOM (`escapeHtml`).
* [ ] **Separazione responsabilità:** mantieni token CSS, dizionario i18n, logica di dominio/state e rendering DOM ben disaccoppiati e modulari.

---

## 8. Prompt Operativo da Passare all'AI per Refactoring UI

Copia e incolla questo blocco quando chiedi a un modello AI di aggiornare o creare un'interfaccia:

```text
Applica rigorosamente lo standard definito nel documento "UI/UX Design System & Architectural Standard (2026) — Dual Theme & Multi-Language":
1. Usa esclusivamente i Design Tokens CSS semantici per entrambi i temi (:root / [data-theme="dark"] e [data-theme="light"]), senza colori hex hardcoded nei componenti o nei canvas.
2. Garantisci supporto completo a doppio tema (dark e light con persistenza e zero FOUC) e doppia lingua (IT ed EN su tutte le stringhe, attributi accessibili e formattazioni).
3. Mantieni uno stile Cyber-Editorial moderno ed elegante: bordi nitidi da 1px, spaziatura su griglia 8pt, font sans-serif per la UI e font monospace (tabular-nums) per telemetria, ID, tag e contatori.
4. Struttura il layout in Master-Detail (controlli a sinistra, monitoraggio/anteprima sticky a destra) con gerarchia visiva chiara e un'unica CTA primaria per vista.
5. Garantisci altezze uniformi (36px) per input/select/pulsanti inline, stati :focus-visible evidenti, empty states informativi e feedback di avanzamento deterministico.
6. Non rimuovere né alterare alcuna logica funzionale o endpoint API esistente; migliora solo struttura, usabilità, chiarezza visiva, bilinguismo, bitematismo e pulizia del codice.

```

```
