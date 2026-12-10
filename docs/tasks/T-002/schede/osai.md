# T-002 – Scheda OSAI (Italia) OPEN / 10 Series

Famiglia `osai` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | OSAI (Italia) | `vendor` |
| Modelli della famiglia | OPENcontrol, Series 10 (varie generazioni) | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: il db non riporta versioni minime | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Media (nicchia: legno, vetro, marmo, macchine speciali). Costruttore italiano; diffusione stimata, nessun dato pubblico. | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: nessuna fonte nel db |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: l'unica interfaccia censita non usa SOAP o WSDL (OPC UA / API proprietaria / Da verificare); assenza **non dimostrata**: interfacce non documentate (conf. D), da chiedere al costruttore | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). Nessuna documentazione tecnica pubblica (`notes`, conf. D). | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: nessuna fonte nel db (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a OSAI (Italia) (filiale o rivenditore italiano) e al costruttore della macchina | — |

## 3. Sicurezza

### 3.1 Servizio SOAP

| Funzione | Sì | No | Non so | Note |
| --- | --- | --- | --- | --- |
| HTTP in chiaro | ☐ | ☐ | ☒ | Non applicabile al controllo (nessun servizio SOAP nel db); da chiedere al fornitore dell'eventuale servizio SOAP |
| HTTPS (TLS) – versione | ☐ | ☐ | ☒ | Non applicabile al controllo (nessun servizio SOAP nel db); da chiedere al fornitore dell'eventuale servizio SOAP |
| Certificato client (mTLS) | ☐ | ☐ | ☒ | Non applicabile al controllo (nessun servizio SOAP nel db); da chiedere al fornitore dell'eventuale servizio SOAP |
| WS-Security (UsernameToken, firma, cifratura) | ☐ | ☐ | ☒ | Non applicabile al controllo (nessun servizio SOAP nel db); da chiedere al fornitore dell'eventuale servizio SOAP |
| Chi gestisce oggi utenti e password del servizio | | | ☒ | Non noto – da chiedere a Davide / IT |

### 3.2 Interfacce alternative censite nel db

| # | Protocollo | Porta predefinita | Opzione richiesta | Autenticazione | Sicurezza | Conf. | Fonti |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | OPC UA / API proprietaria | Da verificare | Da verificare | Da verificare | Da verificare | D | nessuna fonte nel db |

**Valutazione (architetto).** Nessuna informazione (conf. D). La famiglia va trattata come non sicura (solo tramite gateway) finché OSAI non documenta le interfacce.

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | Non noto – da chiedere a OSAI o al costruttore della macchina |
| Lettura allarmi | Non noto – da chiedere a OSAI o al costruttore della macchina |
| Contapezzi | Non noto – da chiedere a OSAI o al costruttore della macchina |
| Lettura parametri | Non noto – da chiedere a OSAI o al costruttore della macchina |
| Invio programma al CNC | Non noto – da chiedere a OSAI o al costruttore della macchina |
| Ricezione programma dal CNC | Non noto – da chiedere a OSAI o al costruttore della macchina |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: modello e versione del controllo.
- OSAI o costruttore della macchina: interfacce disponibili (OPC UA, API proprietaria, servizi web/SOAP), porte, autenticazione, cifratura, documentazione.

## Fonti

- Il db non cita fonti per questa famiglia.
- Interfacce senza fonte nel db: 1 (dato dedotto, da verificare).
