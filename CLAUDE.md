# CLAUDE.md

Istruzioni per Claude Code in questo repository. Lingua di lavoro: **italiano** (documenti, messaggi, commenti, commit).

## Il progetto

EasySOAP è un wizard zero-touch che collega in sicurezza un PC di reparto o un gateway edge a un CNC industriale: SOAP per primo, poi OPC UA, MTConnect, Modbus TCP, driver proprietari (FOCAS ecc.) e seriale. Sicurezza secondo IEC 62443 (obiettivo SL 2). Committente e unico decisore: **Davide**.

Fonti di verità, in quest'ordine:

1. **Piano di implementazione** – Google Sheet `1TffLlzoVMGgbMc77x7g7jFibDM9ga76jO2YLtJlkmqw` ([link](https://docs.google.com/spreadsheets/d/1TffLlzoVMGgbMc77x7g7jFibDM9ga76jO2YLtJlkmqw/edit)), letto e aggiornato solo con `tools/piano.py`.
2. **Specifica tecnica** – `docs/specifica-tecnica.md`.
3. **Database controlli CNC** – `data/cnc_controls_db.json` (si rigenera con `data/build_db.py`, mai a mano).
4. **ADR** – `docs/adr/NNNN-titolo.md`.
5. **Assegnazioni** – `.claude/agents/assegnazioni.csv`.

## Struttura

| Percorso | Contenuto |
| --- | --- |
| `.claude/agents/` | 10 agenti: `pm-orchestratore` + 9 specialisti |
| `.claude/hooks/gerarchia.py` | hook PreToolUse che impone la gerarchia |
| `.claude/settings.json` | agente predefinito, hook, permessi, `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` |
| `tools/piano.py` | CLI del piano (`stato`, `pronte`, `task`, `elenco`, `aggiorna`, `assegna-responsabili`, `sal`) |
| `data/` | database dei controlli CNC |
| `docs/tasks/<ID>/` | deliverable di ogni task (es. `docs/tasks/T-011/`) |
| `docs/adr/` | decisioni di architettura |
| `graphify-out/` | grafo della conoscenza del repository (graphify): `graph.json`, `GRAPH_REPORT.md`, `graph.html` |
| `.claude/skills/graphify/` | skill graphify per Claude Code (`/graphify`) |
| `docs/graphify/` | guida all'uso di graphify e patch delle modifiche manuali |

## Regola di gerarchia

**Solo il `pm-orchestratore` delega lavoro e aggiorna il piano.**

- Il PM va avviato come agente principale (`claude --agent pm-orchestratore`, già predefinito in `.claude/settings.json`). Assegna una task alla volta con un brief che contiene la riga `Task: T-xxx`, solo se la task è `In corso` sul piano e l'agente ne è responsabile o di supporto.
- Gli specialisti non delegano ad altri agenti (non hanno lo strumento Agent) e non scrivono sul piano: lavorano sulla task ricevuta e restituiscono un rapporto standard al PM.
- Verifica a quattro occhi: chi produce non verifica. `qa-tester` verifica codice e test, `specialista-sicurezza-ot` tutto ciò che tocca certificati, credenziali, parser, autenticazione, scoperta e aggiornamenti.
- Il PM scrive solo Responsabile, Stato, % avanzamento, Inizio/Fine effettiva e Note, più righe del Registro SAL. Stime, dipendenze, date pianificate, milestone e rischi li decide Davide.
- `Completata` richiede `--verificato-da` (agente diverso dal responsabile); le 20 task con azione umana richiedono anche `--conferma-umana "Davide, data"`.
- Nessun agente modifica `.claude/agents/`, `.claude/hooks/`, `.claude/settings*.json` o `tools/piano.py`: si cambiano solo a mano.
- Se l'hook nega un'azione, leggere il motivo e completare il passo mancante: niente scorciatoie. Se il piano non è leggibile, le deleghe sono negate.

Una sessione normale (senza `--agent`) può lavorare sul codice e usare gli agenti integrati (Explore, Plan), ma non assegna lavoro agli agenti del team e non aggiorna il piano.

## Regole di lavoro

- Gli agenti lavorano su repository, simulatori e documenti, **mai su macchine o reti reali**. Le azioni fisiche (censimento, switch e firewall, prova sul CNC reale, cerimonia CA) le fanno persone: gli agenti preparano documenti e checklist.
- **Mai committare credenziali**: chiavi service account Google, `.env`, chiavi private, certificati. Sono in `.gitignore`; le variabili locali vanno in `.claude/settings.local.json`.
- Sicurezza nel codice: parser XML con DTD ed entità esterne disabilitate, TLS 1.2+, nessuna credenziale mostrata all'operatore o scritta nei log, nessun "continua comunque" su certificati non validi.
- Testi rivolti all'operatore: italiano semplice, senza gergo di rete, ogni errore con causa e azione.

## Mappa del progetto (graphify)

`graphify-out/` contiene un grafo della conoscenza costruito con [graphify](https://github.com/Graphify-Labs/graphify) su documenti, prompt degli agenti e codice. Guida completa in `docs/graphify/README.md`.

- **È una mappa, non una fonte di verità.** Requisiti, criteri di accettazione, stati e dati si citano sempre dalle fonti elencate sopra, mai dal grafo.
- Prima di cercare con grep o aprire file per una domanda sul progetto, se `graphify-out/graph.json` esiste interroga il grafo e poi leggi solo i file e le righe che indica:
  - `graphify query "<domanda>"` per capire come un tema attraversa specifica, agenti e codice;
  - `graphify explain "<concetto>"` per un nodo e i suoi collegamenti;
  - `graphify path "<A>" "<B>"` per il legame tra due elementi;
  - `graphify affected "<elemento>"` per sapere cosa tocca una modifica;
  - per il codice: `graphify def NOME`, `graphify callers NOME`, `graphify outline FILE`.
- Chi non ha la shell (es. `ux-designer`) legge `graphify-out/GRAPH_REPORT.md`.
- **Chi aggiorna il grafo**: solo il `pm-orchestratore`, a fine ciclo, con `graphify update .` (solo codice, senza LLM e senza costi). Gli specialisti non modificano `graphify-out/`, per evitare scritture concorrenti.
- Quando cambiano i documenti (`docs/`, `data/README.md`, `.claude/agents/`), l'estrazione semantica va rifatta con `/graphify . --update` da una sessione normale (servono subagenti generici, che il PM non può avviare). Il PM lo segnala a Davide nel rapporto di fine ciclo.
- `graph.json` viene riscritto per intero a ogni ricostruzione: un diff grande in una PR è normale.
- La skill in `.claude/skills/graphify/` si aggiorna solo a mano, come gli altri file del team.
