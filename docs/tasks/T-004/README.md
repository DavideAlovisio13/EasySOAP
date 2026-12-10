# T-004 – Nota di conformità e destinazione d'uso

Nota del `pm-orchestratore` (responsabile), costruita sull'analisi tecnico-normativa di `specialista-sicurezza-ot` (supporto): [analisi-sicurezza.md](analisi-sicurezza.md), che contiene fonti, articoli e scadenze. Questa nota **non è un parere legale** (vedi D-08).

| Campo | Valore |
| --- | --- |
| Fase / Epic | F0 · Predisposizione IT/OT / Governance |
| Criterio di accettazione | Nota di conformità approvata con elenco obblighi applicabili e responsabili |
| Stato | Bozza da approvare da Davide |

## 1. Destinazione d'uso

Davide ha stabilito (10/12/2026) che l'applicazione deve funzionare su sistemi diversi ed essere compatibile con il maggior numero possibile di modelli. La vendita ad altre aziende non è ancora decisa.

**Proposta del PM:** uso interno oggi (scenario A), progettato fin da subito come prodotto (scenario B), con decisione formale entro il gate G2 (T-116). Questo evita rifacimenti di processo e documentazione se il software verrà fornito a terzi.

Attenzione: con il Cyber Resilience Act, anche **una sola copia fornita a un'altra azienda nell'ambito di un'attività commerciale**, perfino gratuita (da valutare caso per caso, incluse le società del gruppo), rende applicabili gli obblighi di segnalazione delle vulnerabilità sfruttate (24 h / 72 h), già in vigore dall'11/09/2026. Prima di qualsiasi fornitura serve un referente per le vulnerabilità (PSIRT) reperibile.

## 2. Obblighi applicabili e responsabili (sintesi)

| Ambito | Obbligo | Quando | Responsabile proposto | Task |
| --- | --- | --- | --- | --- |
| NIS2 (A) | Verificare se l'azienda è soggetto NIS e chi è il Referente CSIRT | Subito | Davide con IT | T-004 |
| NIS2 (A) | Misure di gestione del rischio, catena di fornitura, notifica incidenti 24 h/72 h | Secondo la data di inserimento | Referente NIS, Sicurezza | T-005, T-013, T-223 |
| IEC 62443 (A) | SL-T 2 IEC 62443-3-3, valutazione del rischio 3-2 | Gate G1 | `specialista-sicurezza-ot` | T-005, T-015 |
| Macchine (A/B) | Nessuna modifica sostanziale dei CNC, nessuna scrittura di parametri di sicurezza né comando assi | Dal 20/01/2027 (principio già oggi) | Davide, Manutenzione | T-215, T-307 |
| GDPR e Statuto lavoratori (A) | Dati dell'operatore nei log: minimizzazione, informativa, possibile accordo sindacale | Prima del pilota F2 | DPO, HR, legale | T-223, T-228 |
| CRA (B) | Requisiti essenziali del prodotto (sicuro per default, aggiornamenti, cancellazione sicura dei dati) | 11/12/2027 | `architetto-software`, Sicurezza | T-011, T-102, T-222 |
| CRA (B) | Gestione vulnerabilità, SBOM, divulgazione coordinata, PSIRT | Segnalazione già ora; resto 11/12/2027 | PSIRT, `devops-engineer` | T-012, T-013 |
| CRA (B) | Periodo di supporto ≥ 5 anni, elenco ristretto di sistemi operativi | 11/12/2027 | Davide, `architetto-software` | T-011 |
| CRA (B) | Valutazione di conformità (categoria predefinita, modulo A) | 11/12/2027 | Sicurezza (R), Davide (A) | T-013, T-226 |
| CRA (B) | Documentazione tecnica conservata 10 anni, dichiarazione UE e marcatura CE, istruzioni per l'utilizzatore | 11/12/2027 | `pm-orchestratore` (R), Davide (A) | T-013, T-227 |
| Responsabilità prodotto (B) | Il software è "prodotto": una vulnerabilità non corretta può essere un difetto | Prodotti immessi dal 9/12/2026 | Legale | T-013, T-222 |

Elenco completo: obblighi A-01…A-11 (sezione 3.2) e B-01…B-15 (sezione 4.3) dell'analisi.

## 3. Classificazione CRA proposta

Categoria **predefinita** (autovalutazione, modulo A), a condizione che:
- il gateway di cella sia un gateway di protocollo e il firewall resti un prodotto di terzi (altrimenti classe II, organismo notificato);
- PKI e vault siano prodotti esistenti riusati tramite EST e API, non sviluppati in proprio (altrimenti classe I);
- i servizi centrali siano installati presso il cliente, non offerti come servizio ospitato.

## 4. Obiettivo di sicurezza

SL-T 2 IEC 62443-3-3 per il sistema, SL-C 2 IEC 62443-4-2 per i componenti, processo IEC 62443-4-1 a livello di maturità 2 subito e 3 prima di un'eventuale immissione sul mercato. È improbabile che IEC 62443-4-1/4-2 diano presunzione di conformità al CRA: servono come base tecnica, insieme alle EN 40000-1-x. Alcuni articoli sono segnati "da verificare" nell'analisi: li valida il consulente legale (D-08).

## 5. Decisioni per Davide

D-01…D-10 nella sezione 7 dell'analisi. Raccomandazioni del PM: progettare come prodotto (D-01), verificare subito lo stato NIS (D-02), gateway di protocollo (D-03), riuso di PKI e vault (D-04), supporto minimo 5 anni con elenco ristretto di sistemi (D-05), consulente legale prima di ogni fornitura a terzi (D-08), servizi solo presso il cliente (D-09), minimizzare i dati dell'operatore nei log (D-10).

## 6. Effetti sul piano

Nuovi ruoli da aggiungere alla RACI di T-001: Referente NIS, DPO, HR, Legale, PSIRT. Proposte di nuove sotto-attività in T-013 (corrispondenza CRA/IEC 62443, processo PSIRT) e una funzione di dismissione sicura (T-101 o T-202): le valuta Davide.
