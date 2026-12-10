# graphify nel progetto EasySOAP

[graphify](https://github.com/Graphify-Labs/graphify) (pacchetto PyPI `graphifyy`, licenza Apache-2.0) trasforma documenti e codice del repository in un **grafo della conoscenza** che gli agenti interrogano prima di aprire i file. Serve a orientarsi in fretta (quali sezioni della specifica, quali agenti e quali task riguardano un tema) e a spendere meno contesto.

Il grafo è una **mappa, non una fonte di verità**: requisiti, criteri di accettazione, stati e dati si citano sempre da piano, specifica, database CNC, ADR e assegnazioni (vedi `CLAUDE.md`).

## Cosa c'è nel repository

| Percorso | Contenuto |
| --- | --- |
| `.claude/skills/graphify/` | skill graphify 0.9.129 per Claude Code (comando `/graphify`) |
| `.graphifyignore` | esclusioni: copie `.xlsx`/`.csv` del database CNC (nel grafo c'è il `.json`), `graphify-out/`, la skill |
| `graphify-out/graph.json` | il grafo completo, interrogabile con la CLI |
| `graphify-out/GRAPH_REPORT.md` | rapporto leggibile: concetti principali, comunità, collegamenti inattesi |
| `graphify-out/graph.html` | grafo interattivo, si apre con un browser senza server |
| `graphify-out/manifest.json`, `graphify-out/cache/semantic/`, `graphify-out/.graphify_labels.json` | stato per gli aggiornamenti incrementali (evitano di rielaborare i documenti invariati) |
| `docs/graphify/modifiche-manuali.patch` | modifiche ai file del team da applicare a mano (vedi sotto) |

Primo grafo (10/12/2026, su `main`): 20 file (15 documenti, 5 file di codice e dati), **153 nodi, 317 archi, 9 comunità** (protocolli e database CNC, orchestrazione PM e verifica, piano Google Sheet, sicurezza OT/backend/DevOps, hook di gerarchia, wizard e UX, generatore del database, piano Excel, roadmap). Il 74% dei collegamenti è esplicito nei file, il 26% è dedotto (confidenza media 0,89).

## Installazione sul PC (una volta)

Serve Python 3.11 o successivo.

```powershell
# Windows (PowerShell), con uv (consigliato) oppure pipx
uv tool install graphifyy
# oppure: pipx install graphifyy
graphify --version          # deve rispondere 0.9.129 o successiva
```

Il nome del pacchetto ha due "y": altri pacchetti `graphify*` su PyPI non c'entrano.

Facoltativo ma utile: `graphify hook install` dentro `D:\Kali\EasySOAP` aggiunge hook git locali (post-commit, post-checkout, post-merge) che eseguono `graphify update .` in automatico. Sono locali al PC e non vengono versionati.

## Come si usa

```bash
graphify query "requisiti e rischi del plugin SOAP"          # come un tema attraversa documenti e codice
graphify explain "qa-tester (agente)"                        # un nodo e i suoi collegamenti
graphify path "Plugin SOAP (T-104–T-110)" "IEC 62443-3-3, obiettivo SL 2"
graphify affected "Schema del profilo macchina v1 (JSON Schema)"
graphify god-nodes                                           # i nodi più collegati
graphify def apri                                            # dove è definita una funzione (file:riga)
```

In Claude Code: `/graphify query "<domanda>"` fa la stessa cosa tramite la skill.

## Chi aggiorna il grafo e come

| Cosa è cambiato | Comando | Chi |
| --- | --- | --- |
| Codice (`tools/`, `data/build_db.py`, hook, futuro codice del wizard) | `graphify update .` (solo AST, nessun LLM, nessun costo) | `pm-orchestratore` a fine ciclo, oppure gli hook git locali |
| Documenti (`docs/`, `data/README.md`, `.claude/agents/`, `README.md`, `CLAUDE.md`) | `/graphify . --update` in Claude Code | Davide, da una sessione normale (non come PM) |

L'estrazione dei documenti usa il modello della sessione Claude Code tramite subagenti generici: il PM non può avviarli (ha la lista chiusa degli agenti del team), per questo la segnala a Davide nel rapporto di fine ciclo. In alternativa si può usare `graphify extract . --backend claude` con una chiave API Anthropic impostata nelle variabili locali (mai nel repository).

Gli specialisti leggono il grafo ma non lo rigenerano, per evitare scritture concorrenti su `graph.json`.

**Da fare dopo il merge della PR con i documenti T-001…T-003**: eseguire `/graphify . --update` per aggiungerli al grafo.

## Modifiche manuali ai file del team

Le regole del progetto vietano agli agenti di modificare `.claude/agents/`, `.claude/hooks/` e `.claude/settings*.json`: si cambiano solo a mano. Per questo le modifiche che servono sono raccolte in una patch da rivedere e applicare a mano:

```bash
cd D:\Kali\EasySOAP
git apply --check docs/graphify/modifiche-manuali.patch   # controllo
git apply docs/graphify/modifiche-manuali.patch
```

La patch contiene:

1. **`pm-orchestratore.md`**: nuova sezione "Mappa del progetto (graphify)" (uso del grafo in fotografia, brief, verifica e fine ciclo) e la riga `Contesto dal grafo:` nel modello di brief.
2. **I 9 specialisti**: un paragrafo "Mappa del progetto (graphify)" sotto le fonti (con i comandi per chi ha la shell; per `ux-designer`, che non ce l'ha, la lettura di `GRAPH_REPORT.md`).
3. **`gerarchia.py`**: `.claude/skills/` aggiunto ai percorsi protetti, così nessun agente del team modifica la skill graphify.

Anche senza la patch le regole valgono già, perché sono scritte in `CLAUDE.md`, che tutti gli agenti seguono.

### Facoltativo: promemoria automatico prima di grep e letture

graphify offre un hook PreToolUse che, prima di una ricerca o della lettura di un file, ricorda all'agente di interrogare il grafo (non blocca nulla). Non è stato attivato: `graphify install` lo scriverebbe in `.claude/settings.json` con un percorso assoluto della macchina di installazione. Se lo vuoi, aggiungi a mano in `.claude/settings.json`, dentro `hooks.PreToolUse`, dopo il blocco esistente di `gerarchia.py`:

```json
{
  "matcher": "Bash|Grep",
  "hooks": [{ "type": "command", "command": "graphify hook-guard search", "timeout": 10 }]
},
{
  "matcher": "Read|Glob",
  "hooks": [{ "type": "command", "command": "graphify hook-guard read", "timeout": 10 }]
}
```

Funziona solo se `graphify` è nel PATH di chi avvia Claude Code. La modalità `--strict` (che nega letture ripetute senza una query al grafo) è sconsigliata qui: aggiungerebbe dinieghi a quelli dell'hook di gerarchia.

## Sicurezza

- Il grafo resta nel repository: nessun servizio esterno. Non usare Graphify Cloud per questo progetto.
- `graphify-out/` non contiene credenziali: graphify rispetta `.gitignore`, quindi `sa.json`, `.env`, chiavi e certificati non vengono letti.
- File esclusi dal versionamento perché legati alla macchina: `graphify-out/.graphify_python`, `.graphify_root`, `cost.json`, `cache/ast/`, `cache/stat-index.json` e i file temporanei `.graphify_*`.
