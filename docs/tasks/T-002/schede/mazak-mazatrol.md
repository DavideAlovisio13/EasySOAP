# T-002 – Scheda Mazak MAZATROL Matrix / Smooth (X, G, Ai, EZ)

Famiglia `mazak-mazatrol` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | Mazak | `vendor` |
| Modelli della famiglia | MAZATROL 640, Matrix, Matrix 2, SmoothX, SmoothG, SmoothAi, SmoothEZ, Preview G, Smart | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: il db non riporta versioni minime | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Media (installato su macchine Mazak). Controllo proprietario Mazak, spesso su base Mitsubishi (dedotto). | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: nessuna fonte nel db |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: nessuna delle 2 interfacce censite usa SOAP o WSDL (MTConnect / HTTP/XML, Mazak Fusion Client (MAZA-CARE) / UDP) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). Nessun software intermedio SOAP censito. Il db nota che i controlli Mazak sono "spesso su base Mitsubishi (dedotto)" (`note_diffusione`, senza confidenza). | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `MM_MAZAK` (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a Mazak (filiale o rivenditore italiano) e al costruttore della macchina | — |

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
| 1 | MTConnect | 5000 (dedotto) | Nativo su SmoothEZ; da acquistare da Mazak per Preview G, SmoothEZ, Smart | Nessuna | Nessuna | B | `MM_MAZAK` |
| 2 | Mazak Fusion Client (MAZA-CARE) | 51001 | Applicazione Fusion Client ≥ 2.1 (Matrix, SmoothX/Ai/G) | Nessuna | Nessuna | B | `MM_MAZAK` |

**Valutazione (architetto).** Nessuna interfaccia con autenticazione o cifratura (MTConnect conf. B, Fusion Client su UDP 51001 conf. B). Solo tramite gateway. MTConnect nativo solo su SmoothEZ, a pagamento su altri modelli (conf. B).

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | MTConnect – sola lettura (conf. B); Mazak Fusion Client – lettura (conf. B) |
| Lettura allarmi | Non esplicitato nel db |
| Contapezzi | Non esplicitato nel db |
| Lettura parametri | Non esplicitato nel db |
| Invio programma al CNC | Non censito nel db – da chiedere a Mazak |
| Ricezione programma dal CNC | Non censito nel db – da chiedere a Mazak |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: modello MAZATROL e versione software.
- Mazak Italia: MTConnect nativo o opzione per il modello; interfacce per trasferimento programmi; esistenza di un servizio SOAP.

## Fonti

- `MM_MAZAK` – integratore terzo: <https://support-hub.svc.machinemetrics.com/docs/machine-connectivity/mazak-connectivity-guide>
