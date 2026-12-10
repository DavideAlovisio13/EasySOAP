# T-002 – Scheda HEIDENHAIN TNC 320 / 620 / 640 / TNC7 / iTNC 530

Famiglia `heidenhain-tnc` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | HEIDENHAIN | `vendor` |
| Modelli della famiglia | TNC 320, TNC 620, TNC 640, TNC7 (basic/go/select), iTNC 530 (legacy), CNC PILOT 640 | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: interfaccia 1 (OPC UA (HEIDENHAIN OPC UA NC Server)): TNC 640 NC SW 10+ (dati utensile 16–17); TNC 620 08+; TNC7 16+ (basic 18+, go/select 20+). Non disponibile su TNC 320. (conf. A); interfaccia 2 (HEIDENHAIN DNC (RemoTools SDK / COM)): TNC 320, 620, 640, TNC7, TNC7 basic, iTNC 530 (conf. A) | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Alta. Presente alla tavola rotonda 2025; molto diffuso su fresatrici e centri di lavoro europei (dedotto). | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: `TM2025` |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: nessuna delle 4 interfacce censite usa SOAP o WSDL (OPC UA (HEIDENHAIN OPC UA NC Server) / opc.tcp, HEIDENHAIN DNC (RemoTools SDK / COM) / TCP (LSV2 incapsulato), LSV2 (TNCremo / trasferimento file) / TCP (binario, big-endian), RS-232 / RS-422 (FE / LSV2 seriale) / Seriale) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). HEIDENHAIN DNC è un componente COM per Windows (RemoTools SDK, interfaccia 2, conf. A), non un servizio SOAP. | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `CYBUS_HH`, `HH_DNC`, `HH_OPCUA`, `HH_OPT`, `PYLSV2` (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a HEIDENHAIN (filiale o rivenditore italiano) e al costruttore della macchina | — |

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
| 1 | OPC UA (HEIDENHAIN OPC UA NC Server) | 4840 (non indicato nella brochure, standard OPC UA) | Una opzione software per ogni applicazione client collegata (max 10 applicazioni per controllo); trial unica di 90 giorni | Certificati X.509 v3; utente/password abilitabili dal costruttore; permessi dalla gestione utenti del TNC | SignAndEncrypt obbligatorio; policy Basic256Sha256, Aes128Sha256RsaOaep, Aes256Sha256RsaPss | A | `HH_OPCUA`, `HH_OPT` |
| 2 | HEIDENHAIN DNC (RemoTools SDK / COM) | iTNC 530/TNC 426: 19000; TNC 640: 19003 + porte di ritorno 19010–19015 (CNC→PC) | Opzione 18 HEIDENHAIN DNC (software option 3-03-1) | TNC 640: password (PLC, utente, tabelle, sistema); iTNC 530: nessuna | Nessuna cifratura | A | `HH_OPT`, `HH_DNC`, `CYBUS_HH` |
| 3 | LSV2 (TNCremo / trasferimento file) | 19000 (dedotto, comune a TNCremo) | Nessuna per trasferimento file e stato base; login 'DNC' richiede l'opzione | Login a livelli (INSPECT, FILE, DNC…), password su controlli recenti | Nessuna cifratura (su controlli recenti possibile tunnel SSH – da verificare) | B | `PYLSV2` |
| 4 | RS-232 / RS-422 (FE / LSV2 seriale) | — | Di serie | — | — | C | nessuna fonte nel db |

**Valutazione (architetto).** Il server OPC UA **impone** SignAndEncrypt (Basic256Sha256, Aes128Sha256RsaOaep, Aes256Sha256RsaPss) con certificati X.509 v3 (conf. A): è l'interfaccia più allineata a SL 2 dell'intero db. Costi e limiti: un'opzione software per ogni applicazione client (opzioni 56–61, max 10 applicazioni), non disponibile su TNC 320 (conf. A); il wizard deve generare un certificato client e guidare l'accettazione sul TNC (`notes`). HEIDENHAIN DNC e LSV2 non sono cifrati (conf. A / B); DNC richiede connessioni in ingresso dal CNC al PC sulle porte 19010–19015 (conf. A): aprire il firewall del PC richiede privilegi di amministratore e contrasta con il vincolo "nessuna modifica di rete sul PC", quindi va gestito dal gateway o dall'installazione IT, mai dall'operatore.

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | OPC UA – "dati di produzione", assi (conf. A); HEIDENHAIN DNC – "stato" (conf. A); LSV2 – "stato programma, assi" (conf. B) |
| Lettura allarmi | OPC UA – "messaggi macchina" (conf. A); HEIDENHAIN DNC – "eventi" (conf. A) |
| Contapezzi | Non esplicitato: da verificare se rientra nei "dati di produzione" OPC UA (`HH_OPCUA`) |
| Lettura parametri | Non esplicitato; disponibili "tabelle" via DNC (conf. A) e dati utensile via OPC UA (conf. A) |
| Invio programma al CNC | HEIDENHAIN DNC – "file" (conf. A); LSV2 / TNCremo – "File" (conf. B); seriale (conf. C); via OPC UA non esplicitato |
| Ricezione programma dal CNC | Come sopra |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: modello TNC e versione NC SW; opzioni 18 (DNC) e 56–61 (OPC UA) presenti?
- HEIDENHAIN Italia: costo delle opzioni 56–61, porta del server OPC UA (la brochure non la indica), contapezzi e trasferimento programmi via OPC UA.
- Costruttore della macchina: autenticazione utente/password abilitata sul server OPC UA? Esiste un servizio SOAP?

## Fonti

- `CYBUS_HH` – integratore terzo: <https://docs.cybus.io/2-1-0/guides/machine-connectivity/connecting-a-machine-via-heidenhain-dnc-interface>
- `HH_DNC` – ufficiale Heidenhain: <https://www.heidenhain.com/products/software/heidenhain-dnc>
- `HH_OPCUA` – ufficiale Heidenhain: <https://www.heidenhain.de/fileadmin/pdf/en/01_Products/Broschueren/BR_OPC_UA_NC_Server_ID1355797_en.pdf>
- `HH_OPT` – ufficiale Heidenhain: <https://www.heidenhain.de/fileadmin/pdf/en/01_Products/Prospekte/PR_Options_and_Accessories_for_TNC_ID827222_en.pdf>
- `PYLSV2` – open source (reverse engineering): <https://pylsv2.readthedocs.io/en/master/protocol.html>
- `TM2025` – rivista IT (Tecnologie Meccaniche, giu 2025): <https://s3.eu-south-1.amazonaws.com/wp.cluster04.techmec.it/media/TAVOLA-ROTONDA-CNC_art.pdf>
- Interfacce senza fonte nel db: 4 (dato dedotto, da verificare).
