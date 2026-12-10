# T-001 – Kick-off, RACI e cadenza SAL

| Campo | Valore |
| --- | --- |
| Fase / Epic | F0 · Predisposizione IT/OT / Governance |
| Responsabile | `pm-orchestratore` |
| Stato | Completata il 10/12/2026: verificata da `qa-tester`, conferma umana "Davide, 10/12/2026" |
| Criteri di accettazione | RACI approvato da Produzione e IT/OT; calendario SAL condiviso; responsabili assegnati alle task di F0. |

## Deliverable

| File | Contenuto |
| --- | --- |
| [raci.md](raci.md) | Stakeholder, RACI per le 15 task di F0 e per fasi e gate |
| [responsabili-F0.csv](responsabili-F0.csv) | Agente responsabile, supporto, approvatore umano e azione umana per T-001…T-015 |
| [governance-sal.md](governance-sal.md) | Cadenza e agenda del SAL, calendario F0, canale di escalation, regole di aggiornamento del piano |
| [kickoff.md](kickoff.md) | Agenda del kick-off e verbale da compilare con le firme di approvazione della RACI |
| [questionario-domande-aperte.md](questionario-domande-aperte.md) | Allegato: modulo per le domande aperte 1–5, in vista di T-002 |
| [scheda-censimento-cnc.md](scheda-censimento-cnc.md), [.csv](scheda-censimento-cnc.csv) | Allegato: scheda di censimento CNC collegata al database controlli, in vista di T-003 |

## Stato dei criteri

| Criterio | Stato | Cosa manca |
| --- | --- | --- |
| RACI approvato da Produzione e IT/OT | Bozza pronta | Firma di Produzione e IT/OT sul verbale di kick-off |
| Calendario SAL condiviso | Proposta pronta | Conferma di giorno e ora al kick-off e invio dell'invito |
| Responsabili assegnati alle task di F0 | Pronto nel repository | Scrittura della colonna Responsabile sul foglio (vedi sotto) |

## Azioni umane

1. Davide: indicare i referenti di Produzione, IT, OT, Sicurezza e Manutenzione.
2. Davide: convocare il kick-off (proposta lun 11/01/2027) e inviare il materiale.
3. Produzione e IT/OT: approvare la RACI firmando il verbale.
4. Davide: confermare a PM l'approvazione ("Davide, data") per chiudere la task.

## Aggiornamenti al piano

Da fare con `tools/piano.py` (sessione `claude --agent pm-orchestratore` con service account) o a mano sul foglio Task:

| Celle | Valore |
| --- | --- |
| Responsabile di T-001…T-015 | colonna "Responsabile (agente)" di [responsabili-F0.csv](responsabili-F0.csv) |
| T-001 Stato / % | In revisione / 90 |
| T-001 Inizio effettivo | 10/12/2026 |
| T-001 Note | Deliverable in docs/tasks/T-001/. In attesa di approvazione RACI da Produzione e IT/OT al kick-off. |

## Verifica

Verifica indipendente di `qa-tester` il 10/12/2026: **verificata**. CSV dei responsabili allineato 15/15 con `assegnazioni.csv`, regole del piano coerenti con CLAUDE.md, calendario controllato. Recepite le due osservazioni: firma congiunta IT e OT su T-005 e T-006, lunedì festivi 2027 nel calendario SAL. I criteri "RACI approvato" e "calendario condiviso" restano aperti solo per le azioni umane elencate sopra.

## Approvazione

Il 10/12/2026 Davide, committente e unico decisore, ha approvato il deliverable anche per conto di Produzione e IT/OT e ha stabilito che i suoi messaggi valgono come approvazione umana per le task del piano. La firma del verbale di kick-off resta consigliata quando i referenti saranno nominati.
