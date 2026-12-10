# Graph Report - easysoap  (2026-12-10)

## Corpus Check
- 66 files · ~90,919 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: .csv 8, .xml 7, (none) 5)
- WARNING: 23 of 89 files seen (26%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 607 nodes · 810 edges · 37 communities (36 shown, 1 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 84 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fe64e745`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- sviluppatore-protocolli (agente)
- Orchestrazione PM e verifica
- piano.py
- Sicurezza OT, backend e DevOps
- Allegato al kick-off – Questionario sulle domande aperte 1–5
- Wizard operatore e UX
- adr/README.md
- T-002/README.md
- Roadmap e gate
- T-004 – Analisi tecnico-normativa: conformità e destinazione d'uso
- T-005/README.md
- T-005 – Valutazione del rischio IEC 62443-3-2 (zone e conduit)
- verifica_wsdl_riferimento.py
- specialista-sicurezza-ot (agente)
- Decisione
- T-002 – Risposte alle domande aperte 1–5
- T-011 – Decisioni architetturali (ADR)
- Decisione
- 0004 – Architettura a plugin per protocollo e modello dati comune
- qa-tester (agente)
- 0001 – Struttura del repository e convenzioni
- T-002 – Scheda D.Electron (Italia) Z32
- T-002 – Scheda ECS / BDF Digital (Italia) ECS CNC
- T-002 – Scheda FANUC Series 0i / 30i / 31i / 32i
- T-002 – Scheda Fidia (Italia) nC / C-series
- T-002 – Scheda Haas Next Generation Control (NGC) / Classic Haas Control
- T-002 – Scheda HEIDENHAIN TNC 320 / 620 / 640 / TNC7 / iTNC 530
- T-002 – Scheda Mazak MAZATROL Matrix / Smooth (X, G, Ai, EZ)
- T-002 – Scheda Mitsubishi Electric M800V/M80V, M800/M80, M700/M70, C80, E80
- T-002 – Scheda NUM Flexium+ / Flexium / Axium Power
- T-002 – Scheda OSAI (Italia) OPEN / 10 Series
- T-002 – Scheda Siemens SINUMERIK 840D sl / 828D
- T-002 – Scheda Siemens SINUMERIK ONE / MC
- 0003 – Stack dell'agente e piattaforme supportate
- graphify nel progetto EasySOAP
- Database controlli CNC (cnc_controls_db.json)
- devops-engineer (agente)

## God Nodes (most connected - your core abstractions)
1. `pm-orchestratore (agente)` - 20 edges
2. `sviluppatore-protocolli (agente)` - 16 edges
3. `Wizard di connessione guidata al CNC` - 15 edges
4. `specialista-sicurezza-ot (agente)` - 15 edges
5. `sviluppatore-backend (agente)` - 15 edges
6. `T-005 – Valutazione del rischio IEC 62443-3-2 (zone e conduit)` - 14 edges
7. `main()` - 13 edges
8. `architetto-software (agente)` - 13 edges
9. `T-002 – Risposte alle domande aperte 1–5` - 12 edges
10. `ingegnere-ot-rete (agente)` - 12 edges

## Surprising Connections (you probably didn't know these)
- `sviluppatore-backend (agente)` --references--> `Regole di sicurezza della scoperta`  [INFERRED]
  .claude/agents/sviluppatore-backend.md → docs/specifica-tecnica.md
- `Verifica a quattro occhi` --semantically_similar_to--> `Verifica indipendente dei criteri di accettazione`  [INFERRED] [semantically similar]
  docs/team-agenti.md → .claude/agents/qa-tester.md
- `Flusso di orchestrazione` --semantically_similar_to--> `Ciclo di orchestrazione (9 passi)`  [INFERRED] [semantically similar]
  docs/team-agenti.md → .claude/agents/pm-orchestratore.md
- `EasySOAP (progetto)` --conceptually_related_to--> `Wizard di connessione guidata al CNC`  [INFERRED]
  CLAUDE.md → docs/specifica-tecnica.md
- `sviluppatore-backend (agente)` --references--> `Pacchetto diagnostico 'Invia diagnosi'`  [INFERRED]
  .claude/agents/sviluppatore-backend.md → docs/specifica-tecnica.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Architettura a tre livelli: DMZ, PC operatore, gateway di cella** — docs_specifica_tecnica_dmz_industriale, docs_specifica_tecnica_catalogo, docs_specifica_tecnica_pki_ot, docs_specifica_tecnica_vault_credenziali, docs_specifica_tecnica_agente, docs_specifica_tecnica_gateway_di_cella [EXTRACTED 1.00]
- **Catena di sicurezza del flusso SOAP** — docs_specifica_tecnica_verifica_impronta_wsdl, docs_specifica_tecnica_autenticazione_soap, docs_specifica_tecnica_hardening_parser_xml, docs_specifica_tecnica_test_di_funzionamento, docs_specifica_tecnica_modello_dati_comune [EXTRACTED 1.00]
- **Gerarchia imposta: PM, hook, piano.py e verificatori** — _claude_agents_pm_orchestratore_pm_orchestratore, claude_hook_gerarchia, claude_piano_py, _claude_agents_qa_tester_qa_tester, _claude_agents_specialista_sicurezza_ot_specialista_sicurezza_ot, claude_piano_di_implementazione [EXTRACTED 1.00]

## Communities (37 total, 1 thin omitted)

### Community 0 - "sviluppatore-protocolli (agente)"
Cohesion: 0.20
Nodes (13): Spike sicurezza SOAP (T-106), Plugin SOAP (T-104–T-110), sviluppatore-protocolli (agente), Autenticazione SOAP (mTLS, WS-Security X.509, UsernameToken digest), Catalogo centrale (CNC, profili, politiche, approvazioni), Driver proprietario (isolato nel gateway), Flusso SOAP in dettaglio, Hardening del parser XML (difesa XXE) (+5 more)

### Community 1 - "Orchestrazione PM e verifica"
Cohesion: 0.16
Nodes (14): ADR (docs/adr/NNNN-titolo.md), Milestone G1=T-015, G2=T-116, G3=T-229, rollout T-309, chiusura T-310, pm-orchestratore (agente), SAL settimanale e Registro SAL, assegnazioni.csv (task, responsabile, supporto, azione umana), Davide (committente e unico decisore), EasySOAP (progetto), Hook PreToolUse .claude/hooks/gerarchia.py (+6 more)

### Community 2 - "piano.py"
Cohesion: 0.06
Nodes (23): carica_piano(), chiamante(), controlla_bash(), controlla_delega(), controlla_file(), main(), nega(), load() (+15 more)

### Community 3 - "Sicurezza OT, backend e DevOps"
Cohesion: 0.28
Nodes (12): architetto-software (agente), Agente: servizio Windows a privilegi minimi (T-101, T-103, T-113), Log di audit firmati e pacchetto diagnostico (T-223, T-224), sviluppatore-backend (agente), Agente (PC o gateway), API locale (REST su localhost con token o named pipe), Domande aperte (prime cinque prima dello sviluppo), Enrollment EST (RFC 7030) e chiave nel TPM (+4 more)

### Community 4 - "Allegato al kick-off – Questionario sulle domande aperte 1–5"
Cohesion: 0.05
Nodes (35): Agenda tipo del SAL (30 minuti), Calendario fase 0 (date pianificate dal kick-off), Canale di escalation, Regole di aggiornamento del piano, SAL settimanale, T-001 – Cadenza SAL, escalation e regole di aggiornamento del piano, Agenda, Materiale da inviare prima (+27 more)

### Community 5 - "Wizard operatore e UX"
Cohesion: 0.31
Nodes (10): Console web IT/OT (T-203), Schermate del wizard (T-212–T-218), sviluppatore-desktop (agente), Catalogo dei messaggi d'errore con causa e azione, ux-designer (agente), Wireframe e test con operatori (T-211), Conferma di presenza fisica (codice 6 cifre o badge), Fallback guidato con QR o etichetta (+2 more)

### Community 6 - "adr/README.md"
Cohesion: 0.06
Nodes (28): 0002 – Stack del wizard, Conseguenze, Contesto, Decisione, Fonti, Opzioni considerate, 0007 – Stack OPC UA e MTConnect, Conseguenze (+20 more)

### Community 7 - "T-002/README.md"
Cohesion: 0.06
Nodes (32): Come sostituirlo con il WSDL reale, Cosa NON rappresenta, Decisione di Davide (10/12/2026), File, Operazioni e mappatura verso il modello dati comune, Requisiti per il client (T-104, T-105, T-111), Scopo, Sicurezza attesa (solo documentazione) (+24 more)

### Community 9 - "T-004 – Analisi tecnico-normativa: conformità e destinazione d'uso"
Cohesion: 0.06
Nodes (30): Decisioni per Davide – Fase 0, giro del 10/12/2026, T-004 – Conformità ([nota](../tasks/T-004/README.md)), T-005 – Zone e conduit ([README](../tasks/T-005/README.md)), T-011 – ADR ([indice](../adr/README.md)), 0. Sintesi per Davide, 1. Fonti consultate, 2. Calendario normativo rilevante, 3.1 Perimetro (+22 more)

### Community 10 - "T-005/README.md"
Cohesion: 0.06
Nodes (27): Chi deve fare cosa per chiudere il criterio, Come è stato compilato, Conseguenze per zone e conduit (T-005), Decisione di Davide (10/12/2026), Punti da verificare in reparto, per famiglia, Stato dei criteri di accettazione, T-003 – Inventario CNC del perimetro (inventario di riferimento), 1. Vista d'insieme (+19 more)

### Community 11 - "T-005 – Valutazione del rischio IEC 62443-3-2 (zone e conduit)"
Cohesion: 0.07
Nodes (27): 10. Approvazione (ZCR 7), 1. Metodo (IEC 62443-3-2, ZCR 1–7), 2. Sistema in esame e punti di accesso (ZCR 1), 3. Valutazione iniziale e confronto (ZCR 2 e ZCR 4), 4. Zone e conduit (ZCR 3), 5. Minacce e vulnerabilità (ZCR 5.1–5.2), 6. Analisi del rischio e contromisure (ZCR 5.3–5.12), 7. Rischi residui e decisioni da portare a Davide (+19 more)

### Community 12 - "verifica_wsdl_riferimento.py"
Cohesion: 0.13
Nodes (11): check(), files_for_sums(), main(), overrides_feed(), program_block(), q(), run(), safe_lxml_parser() (+3 more)

### Community 13 - "specialista-sicurezza-ot (agente)"
Cohesion: 0.20
Nodes (15): ingegnere-ot-rete (agente), Progetto rete di cella e regole firewall deny-by-default (T-006), Penetration test indipendente (T-226), Revisione di sicurezza (finding classificati per FR1–FR7), specialista-sicurezza-ot (agente), DMZ industriale, Gateway di cella (deny by default, terminazione TLS), IEC 62443-3-3, obiettivo SL 2 (+7 more)

### Community 14 - "Decisione"
Cohesion: 0.13
Nodes (15): 0005 – Formato e firma dei profili macchina, Conseguenze, Contenuto minimo del profilo (vincoli per T-111), Contesto, Decisione, Due momenti di verifica: installazione e caricamento, Elenco firmato dei profili revocati, Firma (+7 more)

### Community 15 - "T-002 – Risposte alle domande aperte 1–5"
Cohesion: 0.13
Nodes (15): 4. Operazioni necessarie (ipotesi di progetto), 5. PC degli operatori (ipotesi di progetto), Conclusioni per l'architettura, Decisione di Davide (10/12/2026), Deliverable, Domande consolidate per destinatario, Note di metodo, Requisito di Davide (10/12/2026): compatibilità con molti modelli (+7 more)

### Community 16 - "T-011 – Decisioni architetturali (ADR)"
Cohesion: 0.15
Nodes (13): Correzione aggiuntiva, Decisioni che richiedono Davide, Effetti sulle altre task (da portare nei brief del PM), Finding bassi, Finding medi, Indice delle ADR, Ipotesi dichiarate (non inventate, da confermare), Note di metodo (+5 more)

### Community 17 - "Decisione"
Cohesion: 0.17
Nodes (12): 0006 – Stack SOAP client, Altri requisiti, Ambito del motore (v1), Autenticazione, Certificato server autofirmato non sostituibile (unico percorso ammesso), Conseguenze, Contesto, Decisione (+4 more)

### Community 18 - "0004 – Architettura a plugin per protocollo e modello dati comune"
Cohesion: 0.18
Nodes (11): 0004 – Architettura a plugin per protocollo e modello dati comune, Caricamento e integrità, Compatibilità multi-modello, Conseguenze, Contesto, Contratto (fissato da T-102, qui i vincoli), Decisione, Fonti (+3 more)

### Community 19 - "qa-tester (agente)"
Cohesion: 0.24
Nodes (8): Brief di task (modello), Stati ammessi delle task (Da iniziare, In corso, Bloccata, In revisione, Completata), qa-tester (agente), Test end-to-end e regressione automatica (T-225), Verifica indipendente dei criteri di accettazione, Banco di prova e simulatori (T-014), Flusso di orchestrazione, Rapporto standard degli agenti

### Community 20 - "0001 – Struttura del repository e convenzioni"
Cohesion: 0.20
Nodes (10): 0001 – Struttura del repository e convenzioni, Conseguenze, Contesto, Convenzioni, Decisione, Dove vanno i profili, Dove vanno i WSDL, Fonti (+2 more)

### Community 21 - "T-002 – Scheda D.Electron (Italia) Z32"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 22 - "T-002 – Scheda ECS / BDF Digital (Italia) ECS CNC"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 23 - "T-002 – Scheda FANUC Series 0i / 30i / 31i / 32i"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 24 - "T-002 – Scheda Fidia (Italia) nC / C-series"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 25 - "T-002 – Scheda Haas Next Generation Control (NGC) / Classic Haas Control"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 26 - "T-002 – Scheda HEIDENHAIN TNC 320 / 620 / 640 / TNC7 / iTNC 530"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 27 - "T-002 – Scheda Mazak MAZATROL Matrix / Smooth (X, G, Ai, EZ)"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 28 - "T-002 – Scheda Mitsubishi Electric M800V/M80V, M800/M80, M700/M70, C80, E80"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 29 - "T-002 – Scheda NUM Flexium+ / Flexium / Axium Power"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 30 - "T-002 – Scheda OSAI (Italia) OPEN / 10 Series"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 31 - "T-002 – Scheda Siemens SINUMERIK 840D sl / 828D"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 32 - "T-002 – Scheda Siemens SINUMERIK ONE / MC"
Cohesion: 0.20
Nodes (9): 1. Il controllo, 2. Il servizio SOAP, 3.1 Servizio SOAP, 3.2 Interfacce alternative censite nel db, 3. Sicurezza, 4. Operazioni disponibili, Domande da porre se il CNC aziendale è di questa famiglia, Fonti (+1 more)

### Community 33 - "0003 – Stack dell'agente e piattaforme supportate"
Cohesion: 0.22
Nodes (9): 0003 – Stack dell'agente e piattaforme supportate, Conseguenze, Contesto, Credenziali applicative in cache su agente e gateway (vincolo per T-101, T-204, T-219), Decisione, Esecuzione e privilegi, Fonti, Opzioni considerate (+1 more)

### Community 34 - "graphify nel progetto EasySOAP"
Cohesion: 0.22
Nodes (8): Chi aggiorna il grafo e come, Come si usa, Cosa c'è nel repository, Facoltativo: promemoria automatico prima di grep e letture, graphify nel progetto EasySOAP, Installazione sul PC (una volta), Modifiche manuali ai file del team, Sicurezza

### Community 35 - "Database controlli CNC (cnc_controls_db.json)"
Cohesion: 0.29
Nodes (6): Schema del profilo macchina v1 (JSON Schema), Inventario CNC del perimetro (T-003), build_db.py (generatore del database), Database controlli CNC (cnc_controls_db.json), Livelli di confidenza A–D, Profilo macchina

### Community 36 - "devops-engineer (agente)"
Cohesion: 0.40
Nodes (6): Repository, CI/CD, SBOM e firma del codice (T-012), devops-engineer (agente), Aggiornamenti firmati a ondate con rollback, IEC 62443-4-1 ciclo di sviluppo sicuro, Pacchetto MSI firmato, Test di funzionamento leggibile

## Knowledge Gaps
- **12 isolated node(s):** `build_db.py (generatore del database)`, `Livelli di confidenza A–D`, `Milestone G1=T-015, G2=T-116, G3=T-229, rollout T-309, chiusura T-310`, `Stati ammessi delle task (Da iniziare, In corso, Bloccata, In revisione, Completata)`, `Test end-to-end e regressione automatica (T-225)` (+7 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 353 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `T-005 – Valutazione del rischio IEC 62443-3-2 (zone e conduit)` connect `T-005 – Valutazione del rischio IEC 62443-3-2 (zone e conduit)` to `T-005/README.md`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `pm-orchestratore (agente)` (e.g. with `architetto-software (agente)` and `devops-engineer (agente)`) actually correct?**
  _`pm-orchestratore (agente)` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `build_db.py (generatore del database)`, `Livelli di confidenza A–D`, `Milestone G1=T-015, G2=T-116, G3=T-229, rollout T-309, chiusura T-310` to the rest of the system?**
  _12 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `piano.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06312098188194039 - nodes in this community are weakly interconnected._
- **Why does `T-002 – Risposte alle domande aperte 1–5` connect `T-002 – Risposte alle domande aperte 1–5` to `T-002/README.md`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `sviluppatore-protocolli (agente)` (e.g. with `pm-orchestratore (agente)` and `qa-tester (agente)`) actually correct?**
  _`sviluppatore-protocolli (agente)` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `Allegato al kick-off – Questionario sulle domande aperte 1–5` be split into smaller, more focused modules?**
  _Cohesion score 0.054878048780487805 - nodes in this community are weakly interconnected._