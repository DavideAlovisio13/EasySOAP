# Team di agenti – Wizard di connessione guidata al CNC

Il repository contiene un team di 10 agenti Claude Code: un **PM orchestratore** che assegna e controlla le task del piano di implementazione e nove **agenti specialisti**, uno per ruolo del piano.

## Il team

| Agente | Modello | Task da responsabile | Ambito |
|---|---|---|---|
| `pm-orchestratore` | opus | 10 | Assegna le task, verifica i criteri di accettazione, aggiorna il piano, redige il SAL. Gate G1–G3, pilota, rollout, chiusura |
| `architetto-software` | opus | 6 | Domande aperte, ADR, interfaccia plugin e modello dati, schema profili, spike sicurezza SOAP, hardware gateway |
| `specialista-sicurezza-ot` | opus | 7 | IEC 62443 (rischio, SDL), PKI OT, EST, vault, test di sicurezza, pentest esterno, revisioni di sicurezza |
| `ingegnere-ot-rete` | sonnet | 3 (+7 di supporto) | Inventario CNC, rete di cella e firewall, immagine gateway, prove in cella, rollout |
| `sviluppatore-backend` | sonnet | 10 | Servizio agente, certificati EST/TPM, API locale, catalogo, approvazioni, scoperta da catalogo, audit, diagnostica |
| `sviluppatore-protocolli` | sonnet | 19 | Banco di prova, plugin SOAP completo, scoperta di rete, TLS gateway, plugin OPC UA/MTConnect/Modbus/proprietari/seriale |
| `sviluppatore-desktop` | sonnet | 9 | Schermate del wizard, conferma di presenza, indicatore di stato, fallback QR, console web IT/OT |
| `ux-designer` | sonnet | 1 (+2 di supporto) | Wireframe, test con operatori, testi e messaggi d'errore, guida rapida |
| `devops-engineer` | sonnet | 3 (+1 di supporto) | Repository, CI/CD, firma, SBOM, MSI, aggiornamenti con rollback |
| `qa-tester` | sonnet | 2 (+1 di supporto) | Strategia di test, prova su CNC reale, end-to-end, **verifica indipendente** di ogni task |

Il ruolo "Frontend" del piano (console web, T-203) è affidato a `sviluppatore-desktop`; "Sicurezza (esterno)" (pentest, T-226) a `specialista-sicurezza-ot`, che prepara ambito e regole e verifica i finding del fornitore esterno. Per i ruoli composti (es. "Sicurezza + OT") il primo ruolo è il responsabile, gli altri sono di supporto. L'elenco completo, task per task, è in [assegnazioni.csv](../.claude/agents/assegnazioni.csv).

## Dove si trovano i file nel repository

```
.claude/
├── settings.json             agente predefinito, hook, permessi, profondità di delega
├── agents/                   un file .md per agente (frontmatter + prompt di sistema)
│   └── assegnazioni.csv      70 task → agente responsabile, supporto, azione umana richiesta
└── hooks/gerarchia.py        hook che impone la gerarchia del team
tools/piano.py                script con cui il PM legge e aggiorna il piano
docs/specifica-tecnica.md     specifica tecnica (copia del Doc)
data/cnc_controls_db.json     database dei controlli CNC
```

Gli agenti cercano specifica, database e ADR (`docs/adr/`) in questi percorsi. Se li spostate, cambiate la sezione "Fonti" nei file degli agenti.

## Come si usa

Il PM va avviato come **agente principale** della sessione, perché è lui a delegare agli altri:

```bash
claude --agent pm-orchestratore
```

oppure, per renderlo il default del progetto, `"agent": "pm-orchestratore"` in `.claude/settings.json` (già impostato). All'avvio il PM legge il piano, mostra le task pronte e propone le assegnazioni del giro. Frasi utili:

- "avanti" – esegue un ciclo: assegna le task pronte, raccoglie i rapporti, li verifica e aggiorna il foglio
- "procedi in autonomia per questa sessione" – non chiede conferma prima di delegare
- "SAL" – ciclo completo più nuova riga nel Registro SAL e confronto con le milestone
- "stato" – solo la fotografia, senza assegnare nulla
- "T-104 è approvata da IT/OT" – sposta una task da In revisione a Completata

Gli specialisti si possono anche chiamare direttamente in una sessione normale ("usa architetto-software per…"), ma così il piano non viene aggiornato: per il lavoro del progetto conviene passare sempre dal PM.

## Flusso di orchestrazione

```
            ┌────────────── piano (Google Sheet) ──────────────┐
            │  Task · Monitoraggio · Milestone · Registro SAL  │
            └───────▲───────────────────────────────┬──────────┘
      aggiorna stato│%│date│note             legge  │pronte / stato
                    │                               ▼
              ┌─────┴─────────── pm-orchestratore ─────────────┐
              │ 1 fotografia  2 task pronte  3 proposta a Davide│
              │ 4 avvio       5 delega       6 verifica         │
              │ 7 esito       8 rischi       9 rapporto / SAL   │
              └─────┬──────────────▲───────────────┬────────────┘
           brief di │task    rapporto│        verifica│indipendente
                    ▼              │                ▼
          agente responsabile ─────┘     qa-tester / specialista-sicurezza-ot
          (+ agenti di supporto)
```

1. **Task pronta**: `Da iniziare` e tutte le dipendenze `Completata`. Ordine: fase, poi Must > Should > Could, poi inizio pianificato. Massimo 3 task in corso per agente e 6 in totale.
2. **Delega** con un brief standard (descrizione, requisiti, criteri di accettazione, deliverable in `docs/tasks/<ID>/`).
3. **Rapporto standard** da ogni agente: esito, deliverable, criteri uno per uno con evidenza, azioni umane, rischi, nuove task.
4. **Verifica a quattro occhi**: chi produce non verifica da solo. `qa-tester` controlla codice e test; `specialista-sicurezza-ot` rivede tutto ciò che tocca certificati, credenziali, parser, autenticazione, scoperta e aggiornamenti.
5. **Esito sul foglio**:
   - `Completata` (100%) se i criteri sono soddisfatti e non serve nessuna persona;
   - `In revisione` (90%) se serve un'approvazione o un'azione umana; diventa Completata quando Davide conferma;
   - `Bloccata` dopo 2 rilavorazioni senza esito o se manca un input esterno, con causa e azione nella colonna Note;
   - `In corso` con la percentuale stimata se il lavoro è parziale.

### Gerarchia imposta dal hook

La gerarchia non è affidata solo ai prompt: un hook `PreToolUse` (`.claude/hooks/gerarchia.py`, registrato in `.claude/settings.json`) controlla ogni delega, ogni scrittura sul piano e ogni modifica ai file del team, e blocca ciò che è fuori regola spiegando il motivo all'agente.

| Azione | Chi può farla | Cosa controlla il hook |
|---|---|---|
| Assegnare lavoro a un agente del team | solo `pm-orchestratore` avviato con `claude --agent` | il brief indica una sola `Task: T-xxx`; la task è `In corso` sul piano; l'agente ne è responsabile o di supporto (verifiche: `qa-tester` e `specialista-sicurezza-ot` anche su task `In revisione`) |
| Delegare ad altri agenti | nessun subagente | gli specialisti non hanno lo strumento Agent e la profondità di delega è fissata a 1 (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`) |
| Aggiornare il piano (`piano.py aggiorna`, `sal`, `assegna-responsabili`) | solo `pm-orchestratore` | gli specialisti possono solo leggerlo |
| Modificare `.claude/agents`, `.claude/hooks`, `.claude/settings*.json`, `tools/piano.py` | nessun agente | si cambiano solo a mano |

A questo si aggiungono le regole dentro `piano.py`, valide per chiunque lo usi:
- una task va `In corso` solo con tutte le dipendenze `Completata`;
- `Completata` richiede `--verificato-da` con un agente diverso dal responsabile;
- le 20 task con azione umana diventano `Completata` solo con `--conferma-umana "Davide, data"`.

Se il piano non è leggibile (credenziali mancanti, rete assente), il hook **nega** le deleghe: nessun lavoro parte senza controllo. Le sessioni normali, senza `--agent`, non possono assegnare lavoro agli agenti del team ma possono usare gli agenti integrati come Explore.

Limite da conoscere: il hook riconosce le scritture fatte con `piano.py`. Un agente che scrivesse sul foglio con codice proprio usando la stessa chiave lo aggirerebbe; per questo la chiave della service account sta fuori dal repository e la sua lettura è negata nei permessi. Per un isolamento completo, date la chiave solo all'ambiente in cui gira il PM.

### Dove servono le persone

Gli agenti lavorano su repository, simulatori e documenti, mai su macchine o reti reali. 20 task richiedono comunque un'azione umana e sono segnate in `assegnazioni.csv` (colonna "Richiede azione umana"): approvazioni di IT/OT e Produzione, gate G1–G3, censimento fisico delle macchine, configurazione reale di switch e firewall, cerimonia della CA radice, acquisto hardware, prova sul CNC reale, test con operatori, pentest esterno, pilota e rollout. Per queste gli agenti preparano documenti, checklist e verbali; la task resta `In revisione` finché Davide non conferma.

### Cosa il PM può e non può modificare

Il PM scrive solo Responsabile, Stato, % avanzamento, Inizio effettivo, Fine effettiva e Note del foglio Task, più nuove righe del Registro SAL. Stime, dipendenze, formule, date pianificate, milestone, rischi e parametri restano a Davide: il PM propone, Davide decide. Lo script `piano.py` applica questo limite e rifiuta di mettere `In corso` una task con dipendenze aperte.

## Come il PM accede al foglio Google

### Opzione consigliata: service account + `piano.py`

È l'unico modo che consente al PM di leggere i valori calcolati (date pianificate, semaforo) **e** di scrivere singole celle senza ricaricare il file.

1. In Google Cloud Console crea (o riusa) un progetto e abilita **Google Sheets API**.
2. Crea una **service account** e scarica la chiave JSON. Conservala fuori dal repository (es. `~/.config/cnc-wizard/sa.json`).
3. Nel foglio, **Condividi** con l'email della service account (`…@….iam.gserviceaccount.com`) come **Editor**. Solo quel foglio: non serve altro accesso a Drive.
4. Sul PC dove gira Claude Code:
   ```bash
   pip install gspread
   export GOOGLE_APPLICATION_CREDENTIALS=~/.config/cnc-wizard/sa.json
   export PIANO_GSHEET_ID=1TffLlzoVMGgbMc77x7g7jFibDM9ga76jO2YLtJlkmqw
   python tools/piano.py stato     # prova
   ```
5. Facoltativo: metti le due variabili nella sezione `env` di `.claude/settings.local.json` (non versionato) così il PM le trova sempre.

Comandi dello script: `stato`, `pronte [--agente]`, `task T-xxx`, `elenco [--stato] [--agente]`, `aggiorna T-xxx [...]`, `assegna-responsabili assegnazioni.csv`, `sal --decisioni --prossimi`. `python tools/piano.py -h` mostra l'aiuto completo. Le modifiche di ogni comando vanno in un'unica scrittura e la cronologia versioni di Google Sheets permette sempre di tornare indietro.

### Prove offline: copia Excel

Con `PIANO_XLSX=percorso/piano.xlsx` lo stesso script lavora su un file Excel locale (utile per provare il flusso senza toccare il foglio vero). Il file locale non calcola le formule, quindi date pianificate e ritardi risultano vuoti. Non usarlo come fonte di verità in parallelo al Google Sheet.

### Perché non basta il connettore Google Drive

Il connettore Google Drive di Claude legge il foglio, ma restituisce solo un campione delle righe e non può modificare singole celle: per aggiornare stato e avanzamento dovrebbe ricaricare l'intero file. Il connettore **Google Sheets** di claude.ai (strumenti `get_values`, `update_values`) invece scrive le singole celle: se lo attivate e lo usate anche in Claude Code, aggiungete i suoi strumenti alla riga `tools` del PM (il nome esatto, del tipo `mcp__<nome-server>__*`, si vede con `/mcp`) e dite al PM di scrivere solo le colonne consentite. Lo script resta comunque la via più prevedibile, perché applica i limiti su cosa il PM può scrivere.

## Note

- Gli specialisti non possono delegare ad altri agenti (non hanno lo strumento Agent): tutto il coordinamento passa dal PM.
- Il PM usa la memoria di progetto (`memory: project`) per ricordare decisioni, persone di riferimento e convenzioni tra una sessione e l'altra.
- Formato dei file agenti e opzioni del frontmatter: [documentazione dei subagent di Claude Code](https://code.claude.com/docs/en/sub-agents).
