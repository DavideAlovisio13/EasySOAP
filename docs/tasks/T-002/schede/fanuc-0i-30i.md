# T-002 – Scheda FANUC Series 0i / 30i / 31i / 32i

Famiglia `fanuc-0i-30i` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | FANUC | `vendor` |
| Modelli della famiglia | 0i-D, 0i-F, 0i-F Plus, 30i/31i/32i-A, -B, -B Plus (anche 16i/18i/21i con Ethernet board) | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: interfaccia 2 (MTConnect (FANUC MTConnect Server)): Serie 30i/31i/32i-A/B, 0i-D/F (conf. A); interfaccia 3 (OPC UA (FANUC OPC UA Server)): 30i-B Plus / 0i-F Plus (dedotto) (conf. D) | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Alta. Partecipa alla tavola rotonda CNC di Tecnologie Meccaniche (2025); controllo standard su moltissime macchine giapponesi/taiwanesi e italiane (dedotto, nessun dato di quota pubblico). | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: `TM2025` |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: nessuna delle 4 interfacce censite usa SOAP o WSDL (FOCAS2 (Ethernet) / TCP (binario proprietario), MTConnect (FANUC MTConnect Server) / HTTP/XML, OPC UA (FANUC OPC UA Server) / opc.tcp, RS-232 / DNC seriale / Seriale RS-232) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). L'unico software FANUC su PC censito è *FANUC MTConnect Server*, che gira su un PC/IPC Windows vicino alla macchina e parla FOCAS con il CNC (interfaccia 2, `notes`/`option_required`, conf. A, `FANUC_MTC`): conferma che con FANUC il dato passa spesso da un software su PC, ma quel prodotto espone MTConnect, non SOAP. | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `DW_FANUC`, `FANUC_EU`, `FANUC_MTC`, `KEP_FOCAS` (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a FANUC (filiale o rivenditore italiano) e al costruttore della macchina | — |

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
| 1 | FOCAS2 (Ethernet) | 8193 | Embedded Ethernet o (Fast) Ethernet Board; abilitazione Embedded Ethernet con parametro 14779#0 (secondo fonte terza) | Nessuna | Nessuna cifratura: isolare su VLAN/segmento dedicato | B | `DW_FANUC`, `KEP_FOCAS` |
| 2 | MTConnect (FANUC MTConnect Server) | 5000 (default agent MTConnect, da verificare) | Software PC FANUC MTConnect Server (licenza a pagamento), che usa FOCAS verso il CNC | Nessuna (HTTP) | Nessuna di default | A | `FANUC_MTC` |
| 3 | OPC UA (FANUC OPC UA Server) | 4840 (standard OPC UA, da verificare) | Opzione software CNC 'OPC UA Server' (serie Plus) – da confermare con FANUC Italia | Da verificare | Da verificare | D | `FANUC_EU` |
| 4 | RS-232 / DNC seriale | — | Di serie (porta I/O canale 0/1) | Nessuna | — | C | nessuna fonte nel db |

**Valutazione (architetto).** Nessuna interfaccia con cifratura o autenticazione confermata: FOCAS2 senza autenticazione e senza cifratura (conf. B), MTConnect Server senza autenticazione (conf. A), OPC UA con autenticazione e sicurezza "Da verificare" (conf. D). Per SL 2 il collegamento passa obbligatoriamente dal gateway di cella (deny by default, TLS verso il PC). Vincolo operativo: l'Embedded Ethernet usa la CPU del CNC e accetta al massimo 5 client (`max_clients`, `notes`, conf. B): il plugin deve limitare la frequenza di polling.

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | FOCAS2 – `access` "stato" (conf. B); MTConnect Server – sola lettura (conf. A, insieme dei dati non dettagliato nel db); OPC UA – "Lettura (dedotto)" (conf. D) |
| Lettura allarmi | Non esplicitato nel db per nessuna interfaccia – da verificare con FANUC Italia |
| Contapezzi | Non esplicitato. FOCAS2 legge "variabili macro, parametri" (conf. B): in quale variabile o parametro il costruttore tiene il contapezzi è da chiedere al costruttore della macchina |
| Lettura parametri | FOCAS2 – "parametri", anche PMC (conf. B) |
| Invio programma al CNC | FOCAS2 – lettura/scrittura "programmi" (conf. B); RS-232 / DNC seriale – "Trasferimento programmi / DNC" (conf. C) |
| Ricezione programma dal CNC | Come sopra: FOCAS2 (conf. B), RS-232 (conf. C) |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: serie e modello esatti, versione software (schermata di sistema), presenza di Embedded Ethernet o (Fast) Ethernet Board, stato del parametro 14779#0.
- FANUC Italia: codice, prerequisiti e costo dell'opzione OPC UA Server; meccanismi di autenticazione e security policy supportati; disponibilità allarmi e contapezzi via OPC UA o FOCAS.
- Costruttore della macchina: esiste un servizio SOAP (HMI, PC di bordo, software di supervisione)? Con quale WSDL? Dove è memorizzato il contapezzi?

## Fonti

- `DW_FANUC` – integratore terzo: <https://docs.devicewise.com/Content/Products/GatewayDevelopersGuide/Devices/DeviceTypes/FANUCCNC/FANUC-CNC-setting-ethernet-board-ethernet-function.htm>
- `FANUC_EU` – ufficiale FANUC Europe: <https://fanuc.eu/ch/it/cnc/connectivity/opc-server>
- `FANUC_MTC` – ufficiale FANUC America: <https://www.fanucamerica.com/products/software/mt-connect-server>
- `KEP_FOCAS` – integratore terzo: <https://www.ptc.com/en/store/kepware/drivers/fanuc-focas-ethernet>
- `TM2025` – rivista IT (Tecnologie Meccaniche, giu 2025): <https://s3.eu-south-1.amazonaws.com/wp.cluster04.techmec.it/media/TAVOLA-ROTONDA-CNC_art.pdf>
- Interfacce senza fonte nel db: 4 (dato dedotto, da verificare).
