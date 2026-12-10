# T-002 – Scheda Okuma OSP-P500 / P300 / P200 / P100-II

Famiglia `okuma-osp` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | Okuma | `vendor` |
| Modelli della famiglia | OSP-P500, OSP-P300, OSP-P200, OSP-P100II | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: interfaccia 1 (MTConnect (THINC App)): OSP-P300, P200, P100-II (altri P100 non supportati) (conf. B) | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Bassa-Media (installato su macchine Okuma). Controllo proprietario Okuma (dedotto). | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: nessuna fonte nel db |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: nessuna delle 3 interfacce censite usa SOAP o WSDL (MTConnect (THINC App) / HTTP/XML, THINC API (.NET, locale) / API .NET sul PC del controllo, OPC UA (OSP-P500) / opc.tcp) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). THINC API è un'API .NET locale sul PC Windows del controllo, usata da applicazioni installate sul controllo (interfaccia 2, conf. A, `OKUMA_P300`). Un'applicazione del costruttore o di un integratore potrebbe esporre un servizio di rete (anche SOAP) sopra THINC: **ipotesi**, senza evidenza nel db. | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `MM_OKUMA`, `OKUMA_P300`, `OKUMA_P500` (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a Okuma (filiale o rivenditore italiano) e al costruttore della macchina | — |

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
| 1 | MTConnect (THINC App) | 5000 (dedotto) | OSP-P300: app MTConnect dal THINC App Store (auto-installabile); P200/P100-II: aggiornamento THINC API dal rivenditore + app | Nessuna | Nessuna | B | `MM_OKUMA` |
| 2 | THINC API (.NET, locale) | — (locale) | THINC API (versione legata al controllo) | — | — | A | `OKUMA_P300` |
| 3 | OPC UA (OSP-P500) | 4840 (da verificare) | Da verificare | Okuma dichiara identificazione avanzata e cifratura delle comunicazioni | Cifratura (dichiarata, dettagli non pubblici) | D | `OKUMA_P500` |

**Valutazione (architetto).** MTConnect senza autenticazione né sicurezza (conf. B); THINC API è locale e non ha un canale di rete proprio; OPC UA su OSP-P500 con "identificazione avanzata e cifratura" dichiarate ma senza dettagli pubblici (conf. D). Solo tramite gateway fino a verifica dell'OPC UA P500.

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | MTConnect (THINC App) – sola lettura (conf. B); THINC API – lettura/scrittura locale (conf. A) |
| Lettura allarmi | Non esplicitato nel db |
| Contapezzi | Non esplicitato nel db |
| Lettura parametri | THINC API – lettura/scrittura locale (conf. A), dettaglio non riportato |
| Invio programma al CNC | Non esplicitato; solo THINC API locale (conf. A) – da chiedere a Okuma |
| Ricezione programma dal CNC | Come sopra |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: modello OSP e versione; THINC API installata?
- Okuma Europe / rivenditore: dettagli del server OPC UA su P500 (policy, autenticazione, opzione); applicazioni THINC che espongono servizi di rete (SOAP?).

## Fonti

- `MM_OKUMA` – integratore terzo: <https://support.machinemetrics.com/hc/en-us/articles/360051647593-Okuma-Collecting-Data-with-MTConnect>
- `OKUMA_P300` – ufficiale Okuma: <https://www.okuma.com/files/documents/p300_whitepaper_final_2013_11_22.pdf>
- `OKUMA_P500` – ufficiale Okuma Europe: <https://www.okuma.eu/technology/control/osp-p500/>
