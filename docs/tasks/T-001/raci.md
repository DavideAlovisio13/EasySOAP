# T-001 – Matrice RACI

Bozza preparata dal `pm-orchestratore` il 10/12/2026. **Da approvare** da Produzione e IT/OT al kick-off (vedi [kickoff.md](kickoff.md)).

## Legenda

| Lettera | Significato |
| --- | --- |
| **R** – Responsabile | Esegue il lavoro e produce il deliverable |
| **A** – Approva | Decide e firma: uno solo per riga |
| **C** – Consultato | Dà informazioni o pareri prima della decisione |
| **I** – Informato | Riceve l'esito |

## Stakeholder

I nomi delle persone vanno inseriti al kick-off. Finché non ci sono, i ruoli valgono come segnaposto.

| Sigla | Ruolo | Persona | Compito nel progetto |
| --- | --- | --- | --- |
| DAV | Committente e unico decisore | Davide | Decide ambito, date, stime, rischi accettati; approva i deliverable di progetto |
| PRO | Produzione (capo reparto pilota) | _da indicare_ | Disponibilità di macchine e operatori, finestre di fermo, test con operatori |
| IT | IT aziendale | _da indicare_ | Dominio, PC operatore, server, backup, identità |
| OT | OT / reti di stabilimento | _da indicare_ | Rete di cella, switch e firewall, censimento CNC, presenza in cella |
| SIC | Sicurezza (IT/OT security) | _da indicare_ | Zone e SL-T, PKI, vault, accettazione dei rischi residui |
| MAN | Manutenzione | _da indicare_ | Accesso fisico ai CNC, documentazione del costruttore, assistenza nelle prove in cella |
| PM | `pm-orchestratore` (agente) | – | Assegna le task agli agenti, verifica, aggiorna il piano, redige il SAL |
| AG | Agenti specialisti | – | Producono i deliverable su repository, simulatori e documenti (mai su macchine o reti reali) |

IT e OT approvano insieme dove il piano dice "IT/OT": in quel caso la firma è di chi tra i due è indicato come referente al kick-off.

## RACI per le task di fase 0

L'agente responsabile (R) di ogni task è in [responsabili-F0.csv](responsabili-F0.csv). Chi produce non verifica: la verifica indipendente è sempre di un agente diverso (di norma `qa-tester`, più `specialista-sicurezza-ot` per certificati, credenziali, parser, autenticazione, scoperta e aggiornamenti).

| Task | Titolo | AG (R) | PM | DAV | PRO | IT | OT | SIC | MAN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T-001 | Kick-off, RACI e cadenza SAL | – | R | A | C | C | C | C | I |
| T-002 | Risposte domande aperte 1–5 | architetto-software | I | A | C | C | C | I | C |
| T-003 | Inventario CNC del perimetro | ingegnere-ot-rete | I | I | C | I | A | I | C |
| T-004 | Conformità e destinazione d'uso | specialista-sicurezza-ot (supp.) | R | A | I | C | I | C | – |
| T-005 | Rischio IEC 62443-3-2 (zone e conduit) | specialista-sicurezza-ot | I | C | I | A | A | C | – |
| T-006 | Rete di cella e regole firewall | ingegnere-ot-rete | I | I | C | A | A | C | – |
| T-007 | Hardware gateway di cella | architetto-software | I | A | I | C | C | C | – |
| T-008 | PKI OT (CA radice e intermedia) | specialista-sicurezza-ot | I | I | – | C | C | A | – |
| T-009 | Enrollment EST | specialista-sicurezza-ot | I | I | – | C | I | A | – |
| T-010 | Vault delle credenziali | specialista-sicurezza-ot | I | I | – | C | I | A | – |
| T-011 | Decisioni architetturali (ADR) | architetto-software | I | A | – | C | C | C | – |
| T-012 | Repository, CI/CD, firma, SBOM | devops-engineer | I | A | – | C | – | C | – |
| T-013 | Processo di sviluppo sicuro | specialista-sicurezza-ot | I | C | – | I | I | A | – |
| T-014 | Banco di prova e simulatori | sviluppatore-protocolli | I | A | – | – | C | I | C |
| T-015 | Gate G1 – IT/OT approva l'architettura | – | R | C | I | A | A | C | I |

T-005, T-006 e T-015 hanno firma congiunta IT e OT perché il piano chiede l'approvazione "IT/OT". Se al kick-off si decide un solo referente IT/OT, la colonna A passa a lui.

Per T-001 Davide approva il deliverable (A); il criterio del piano chiede in più la firma di Produzione e IT/OT sulla RACI, raccolta nel verbale di [kickoff.md](kickoff.md).

## RACI per fase e gate (vista d'insieme)

| Attività | PM | DAV | PRO | IT | OT | SIC | MAN |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Pianificazione: stime, dipendenze, date, milestone, rischi | C | A/R | I | I | I | I | I |
| Aggiornamento operativo del piano (stato, %, date effettive, note, SAL) | R | A | I | I | I | I | – |
| G1 – architettura approvata (T-015) | R | C | I | A | A | C | I |
| G2 – il CNC risponde in modo sicuro (T-116) | R | A | I | C | C | C | I |
| G3 – operatori autonomi in meno di 5 minuti (T-229) | R | A | C | C | C | C | I |
| Prove su CNC reale in cella | C | A | C | I | R | I | R |
| Accettazione dei rischi residui | C | A | I | C | C | R | – |
| Rollout e chiusura (T-309, T-310) | R | A | C | C | C | C | C |

## Escalation

Vedi [governance-sal.md](governance-sal.md#canale-di-escalation).
