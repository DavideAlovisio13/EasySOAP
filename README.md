# EasySOAP – Wizard di connessione guidata al CNC

EasySOAP è un software **zero-touch** che permette a un operatore di reparto, senza competenze IT, di collegare in sicurezza un PC (o un gateway edge) a un CNC industriale in meno di 5 minuti, senza toccare impostazioni di rete. Il wizard trova la macchina, sceglie il protocollo, stabilisce un canale cifrato e autenticato e registra la connessione in un catalogo centrale gestito da IT/OT.

- **Protocolli**: SOAP/HTTP(S) per primo (è quello esposto dal CNC aziendale), poi OPC UA, MTConnect, Modbus TCP, driver proprietari (es. FANUC FOCAS) e seriale RS-232 tramite convertitore.
- **Sicurezza**: modello zone e conduit IEC 62443-3-2, obiettivo SL 2 secondo IEC 62443-3-3; PKI OT dedicata, certificati di dispositivo via EST, credenziali in vault, gateway di cella deny by default.
- **Zero-touch non vuol dire senza IT**: IT/OT predispone una volta zone, politiche e PKI; il wizard le applica in automatico e l'operatore risponde solo a domande di reparto.

## Documenti

| Documento | Dove |
| --- | --- |
| Specifica tecnica | [docs/specifica-tecnica.md](docs/specifica-tecnica.md) (copia del [documento originale](https://claude.ai/artifact/UdJB74mfY7SFgtw3DkqeQC)) |
| Piano di implementazione (70 task, fasi F0–F3, milestone, rischi, SAL) | [Google Sheet](https://docs.google.com/spreadsheets/d/1TffLlzoVMGgbMc77x7g7jFibDM9ga76jO2YLtJlkmqw/edit) |
| Team di agenti Claude Code | [docs/team-agenti.md](docs/team-agenti.md) |
| Database dei controlli CNC | [data/README.md](data/README.md) |
| Grafo della conoscenza del repository (graphify) | [docs/graphify/README.md](docs/graphify/README.md), rapporto in [graphify-out/GRAPH_REPORT.md](graphify-out/GRAPH_REPORT.md) |

## Struttura del repository

```
.
├── README.md                  questo file
├── CLAUDE.md                  regole per Claude Code (struttura, gerarchia del team)
├── .claude/
│   ├── settings.json          agente predefinito (pm-orchestratore), hook, permessi
│   ├── agents/                10 agenti: PM orchestratore + 9 specialisti
│   │   └── assegnazioni.csv   task → agente responsabile, supporto, azione umana
│   └── hooks/gerarchia.py     hook PreToolUse che impone la gerarchia del team
├── tools/
│   └── piano.py               lettura/aggiornamento del piano (Google Sheet o copia .xlsx)
├── data/                      database dei controlli CNC (JSON, CSV, XLSX + generatore)
├── graphify-out/              grafo della conoscenza (graph.json, GRAPH_REPORT.md, graph.html)
└── docs/
    ├── specifica-tecnica.md
    ├── team-agenti.md
    ├── adr/                   decisioni di architettura (create dagli agenti)
    └── tasks/<ID>/            deliverable di ogni task del piano
```

Il codice del wizard, dell'agente e dei plugin di protocollo arriverà con le prime task di sviluppo: struttura e linguaggio saranno fissati dalle ADR (task T-011).

## Lavorare con il team di agenti

Il progetto è gestito da un team di agenti Claude Code. Il **PM orchestratore** è l'agente predefinito del repository: legge il piano, assegna le task agli specialisti, verifica i risultati e aggiorna il foglio.

```bash
pip install gspread
export GOOGLE_APPLICATION_CREDENTIALS=~/.config/cnc-wizard/sa.json   # chiave FUORI dal repository
export PIANO_GSHEET_ID=1TffLlzoVMGgbMc77x7g7jFibDM9ga76jO2YLtJlkmqw
python tools/piano.py stato        # prova di accesso al piano
claude                             # parte come pm-orchestratore
```

Regola di gerarchia: **solo il PM delega e aggiorna il piano**. Gli specialisti lavorano sulla task ricevuta e restituiscono un rapporto; non possono delegare né scrivere sul foglio. Lo impone l'hook `.claude/hooks/gerarchia.py`. Dettagli, comandi e configurazione della service account in [docs/team-agenti.md](docs/team-agenti.md).

## Credenziali

Nessuna chiave o credenziale va nel repository: chiavi delle service account Google, file `.env`, chiavi private e certificati sono esclusi da `.gitignore`, e la lettura di `sa.json` e `.env` è negata agli agenti in `.claude/settings.json`. Le variabili locali vanno in `.claude/settings.local.json` (non versionato).
