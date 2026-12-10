# Decisioni di architettura (ADR)

Convenzioni in [0001](0001-struttura-repository-e-convenzioni.md): file `NNNN-titolo.md`, numerazione a 4 cifre senza riuso, stati `Proposto` → `Approvato` (da Davide) → `Sostituito da NNNN` / `Ritirato`. Una ADR approvata non si riscrive: si sostituisce con una nuova.

| N. | Titolo | Stato | Task |
| --- | --- | --- | --- |
| [0001](0001-struttura-repository-e-convenzioni.md) | Struttura del repository e convenzioni | Proposto | T-011 |
| [0002](0002-stack-del-wizard.md) | Stack del wizard (WPF su .NET 10) | Proposto | T-011 |
| [0003](0003-stack-agente-e-piattaforme.md) | Stack dell'agente e piattaforme supportate | Proposto | T-011 |
| [0004](0004-architettura-plugin-e-modello-dati.md) | Architettura a plugin per protocollo e modello dati comune | Proposto | T-011 |
| [0005](0005-formato-e-firma-profili-macchina.md) | Formato e firma dei profili macchina | Proposto | T-011 |
| [0006](0006-stack-soap-client.md) | Stack SOAP client | Proposto | T-011 |
| [0007](0007-stack-opcua-e-mtconnect.md) | Stack OPC UA e MTConnect | Proposto | T-011 |
| [0008](0008-database-del-catalogo.md) | Database del catalogo | Proposto | T-011 |
| [0009](0009-modalita-api-locale.md) | Modalità dell'API locale | Proposto | T-011 |

## Modello

```markdown
# NNNN – Titolo

| Campo | Valore |
| --- | --- |
| Stato | Proposto |
| Data | AAAA-MM-GG |
| Autore | <agente o persona> (<task>) |
| Decisore | Davide |
| ADR collegate | ... |

## Contesto
## Opzioni considerate
## Decisione
## Conseguenze
## Fonti
```
