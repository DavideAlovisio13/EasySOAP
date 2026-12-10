# Graph Report - easysoap  (2026-12-10)

## Corpus Check
- Corpus is ~22,420 words - fits in a single context window. You may not need a graph.

## Summary
- 153 nodes · 317 edges · 9 communities (6 shown, 3 thin omitted)
- Extraction: 74% EXTRACTED · 26% INFERRED · 0% AMBIGUOUS · INFERRED: 84 edges (avg confidence: 0.89)
- Token cost: 103,107 input · 0 output

## Community Hubs (Navigation)
- Protocolli, rete e database CNC
- Orchestrazione PM e verifica
- Piano: CLI e backend Google Sheet
- Sicurezza OT, backend e DevOps
- Hook di gerarchia del team
- Wizard operatore e UX
- Piano: backend Excel locale
- Roadmap e gate

## God Nodes (most connected - your core abstractions)
1. `pm-orchestratore (agente)` - 20 edges
2. `sviluppatore-protocolli (agente)` - 16 edges
3. `specialista-sicurezza-ot (agente)` - 15 edges
4. `sviluppatore-backend (agente)` - 15 edges
5. `Wizard di connessione guidata al CNC` - 15 edges
6. `main()` - 13 edges
7. `architetto-software (agente)` - 13 edges
8. `ingegnere-ot-rete (agente)` - 12 edges
9. `qa-tester (agente)` - 12 edges
10. `Team di 10 agenti Claude Code` - 12 edges

## Surprising Connections (you probably didn't know these)
- `sviluppatore-backend (agente)` --references--> `Pacchetto diagnostico 'Invia diagnosi'`  [INFERRED]
  .claude/agents/sviluppatore-backend.md → docs/specifica-tecnica.md
- `sviluppatore-backend (agente)` --references--> `Regole di sicurezza della scoperta`  [INFERRED]
  .claude/agents/sviluppatore-backend.md → docs/specifica-tecnica.md
- `Flusso di orchestrazione` --semantically_similar_to--> `Ciclo di orchestrazione (9 passi)`  [INFERRED] [semantically similar]
  docs/team-agenti.md → .claude/agents/pm-orchestratore.md
- `Verifica a quattro occhi` --semantically_similar_to--> `Verifica indipendente dei criteri di accettazione`  [INFERRED] [semantically similar]
  docs/team-agenti.md → .claude/agents/qa-tester.md
- `EasySOAP (progetto)` --conceptually_related_to--> `Wizard di connessione guidata al CNC`  [INFERRED]
  CLAUDE.md → docs/specifica-tecnica.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Architettura a tre livelli: DMZ, PC operatore, gateway di cella** — docs_specifica_tecnica_dmz_industriale, docs_specifica_tecnica_catalogo, docs_specifica_tecnica_pki_ot, docs_specifica_tecnica_vault_credenziali, docs_specifica_tecnica_agente, docs_specifica_tecnica_gateway_di_cella [EXTRACTED 1.00]
- **Catena di sicurezza del flusso SOAP** — docs_specifica_tecnica_verifica_impronta_wsdl, docs_specifica_tecnica_autenticazione_soap, docs_specifica_tecnica_hardening_parser_xml, docs_specifica_tecnica_test_di_funzionamento, docs_specifica_tecnica_modello_dati_comune [EXTRACTED 1.00]
- **Gerarchia imposta: PM, hook, piano.py e verificatori** — _claude_agents_pm_orchestratore_pm_orchestratore, claude_hook_gerarchia, claude_piano_py, _claude_agents_qa_tester_qa_tester, _claude_agents_specialista_sicurezza_ot_specialista_sicurezza_ot, claude_piano_di_implementazione [EXTRACTED 1.00]

## Communities (9 total, 3 thin omitted)

### Community 0 - "Protocolli, rete e database CNC"
Cohesion: 0.09
Nodes (30): Schema del profilo macchina v1 (JSON Schema), Spike sicurezza SOAP (T-106), ingegnere-ot-rete (agente), Inventario CNC del perimetro (T-003), Progetto rete di cella e regole firewall deny-by-default (T-006), Plugin SOAP (T-104–T-110), sviluppatore-protocolli (agente), build_db.py (generatore del database) (+22 more)

### Community 1 - "Orchestrazione PM e verifica"
Cohesion: 0.10
Nodes (22): ADR (docs/adr/NNNN-titolo.md), Brief di task (modello), Milestone G1=T-015, G2=T-116, G3=T-229, rollout T-309, chiusura T-310, pm-orchestratore (agente), SAL settimanale e Registro SAL, Stati ammessi delle task (Da iniziare, In corso, Bloccata, In revisione, Completata), qa-tester (agente), Test end-to-end e regressione automatica (T-225) (+14 more)

### Community 2 - "Piano: CLI e backend Google Sheet"
Cohesion: 0.13
Nodes (14): apri(), assegnazioni(), breve(), dipendenze(), GSheetBackend, indicatori(), main(), ordina() (+6 more)

### Community 3 - "Sicurezza OT, backend e DevOps"
Cohesion: 0.16
Nodes (22): architetto-software (agente), Repository, CI/CD, SBOM e firma del codice (T-012), devops-engineer (agente), Penetration test indipendente (T-226), Revisione di sicurezza (finding classificati per FR1–FR7), specialista-sicurezza-ot (agente), Agente: servizio Windows a privilegi minimi (T-101, T-103, T-113), Log di audit firmati e pacchetto diagnostico (T-223, T-224) (+14 more)

### Community 4 - "Hook di gerarchia del team"
Cohesion: 0.33
Nodes (7): carica_piano(), chiamante(), controlla_bash(), controlla_delega(), controlla_file(), main(), nega()

### Community 5 - "Wizard operatore e UX"
Cohesion: 0.31
Nodes (10): Console web IT/OT (T-203), Schermate del wizard (T-212–T-218), sviluppatore-desktop (agente), Catalogo dei messaggi d'errore con causa e azione, ux-designer (agente), Wireframe e test con operatori (T-211), Conferma di presenza fisica (codice 6 cifre o badge), Fallback guidato con QR o etichetta (+2 more)

## Knowledge Gaps
- **12 isolated node(s):** `Stati ammessi delle task (Da iniziare, In corso, Bloccata, In revisione, Completata)`, `Milestone G1=T-015, G2=T-116, G3=T-229, rollout T-309, chiusura T-310`, `Test end-to-end e regressione automatica (T-225)`, `Penetration test indipendente (T-226)`, `Console web IT/OT (T-203)` (+7 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 38 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `pm-orchestratore (agente)` connect `Orchestrazione PM e verifica` to `Protocolli, rete e database CNC`, `Sicurezza OT, backend e DevOps`, `Wizard operatore e UX`?**
  _High betweenness centrality (0.111) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `pm-orchestratore (agente)` (e.g. with `architetto-software (agente)` and `devops-engineer (agente)`) actually correct?**
  _`pm-orchestratore (agente)` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Stati ammessi delle task (Da iniziare, In corso, Bloccata, In revisione, Completata)`, `Milestone G1=T-015, G2=T-116, G3=T-229, rollout T-309, chiusura T-310`, `Test end-to-end e regressione automatica (T-225)` to the rest of the system?**
  _12 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Protocolli, rete e database CNC` be split into smaller, more focused modules?**
  _Cohesion score 0.09411764705882353 - nodes in this community are weakly interconnected._
- **Why does `sviluppatore-protocolli (agente)` connect `Protocolli, rete e database CNC` to `Orchestrazione PM e verifica`, `Sicurezza OT, backend e DevOps`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `sviluppatore-protocolli (agente)` (e.g. with `pm-orchestratore (agente)` and `qa-tester (agente)`) actually correct?**
  _`sviluppatore-protocolli (agente)` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `Orchestrazione PM e verifica` be split into smaller, more focused modules?**
  _Cohesion score 0.10344827586206896 - nodes in this community are weakly interconnected._