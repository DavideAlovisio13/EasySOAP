# T-002 – Scheda NUM Flexium+ / Flexium / Axium Power

Famiglia `num-flexium` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | NUM | `vendor` |
| Modelli della famiglia | Flexium+ 6/8/68, Flexium, Axium Power | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: interfaccia 1 (OPC UA (NUM IIoTgateway)): Flexium > 3.6.0.0; Axium Power > R2 (conf. A) | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Media (nicchia: rettifica utensili, macchine speciali). NUM presente alla tavola rotonda 2025. | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: `TM2025` |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: nessuna delle 3 interfacce censite usa SOAP o WSDL (OPC UA (NUM IIoTgateway) / opc.tcp, MTConnect (NUM IIoTgateway / MDTO) / HTTP/XML, MQTT (NUM IIoTgateway) / MQTT) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). NUM IIoTgateway è un software intermedio NUM che gira su PC Windows (interfaccia 1, `notes`, conf. A) ed espone OPC UA, MTConnect e MQTT: secondo il db non espone SOAP. | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `NUM_I40` (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a NUM (filiale o rivenditore italiano) e al costruttore della macchina | — |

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
| 1 | OPC UA (NUM IIoTgateway) | Configurabile (esempio nel manuale: 48030) | NUM IIoTgateway con file di licenza (trial 1 ora); dati NUMROTO: opzione CH-50052026 | Gestione utenti (sezione Flexium OPC UA server) | None:None (attivabile) + Basic256Sha256, Aes128Sha256RsaOaep, Aes256Sha256RsaPss (Sign / SignAndEncrypt) | A | `NUM_I40` |
| 2 | MTConnect (NUM IIoTgateway / MDTO) | 5000 | Licenza IIoTgateway | Nessuna | Nessuna | A | `NUM_I40` |
| 3 | MQTT (NUM IIoTgateway) | 1883 (8883 con TLS) | Licenza IIoTgateway | Utente/password broker | No TLS / TLS / TLS con certificati non attendibili | A | `NUM_I40` |

**Valutazione (architetto).** OPC UA con Basic256Sha256, Aes128Sha256RsaOaep, Aes256Sha256RsaPss (Sign/SignAndEncrypt) e gestione utenti (conf. A); la modalità None:None è attivabile e il profilo deve vietarla. MQTT prevede anche "TLS con certificati non attendibili" (conf. A): il profilo deve imporre TLS con verifica del certificato. MTConnect senza sicurezza (conf. A). Il gateway NUM gira su un PC Windows con porta aperta nel firewall (conf. A): da installare e configurare a cura di IT/OT, non dell'operatore. Licenza IIoTgateway necessaria (trial di 1 ora).

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | OPC UA – Data Access (conf. A); MTConnect – sola lettura (conf. A); MQTT – pubblicazione dati (conf. A) |
| Lettura allarmi | OPC UA – Alarms & Conditions (conf. A) |
| Contapezzi | Non esplicitato; NodeSet umati e NUM disponibili (conf. A): da verificare nel manuale `NUM_I40` |
| Lettura parametri | Non esplicitato |
| Invio programma al CNC | Non censito nel db – da chiedere a NUM |
| Ricezione programma dal CNC | Non censito nel db – da chiedere a NUM |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: modello (Flexium+, Flexium, Axium Power) e versione software (requisito Flexium > 3.6.0.0).
- NUM / rivenditore: costo della licenza IIoTgateway; trasferimento programmi; disponibilità di contapezzi nei NodeSet.
- Costruttore della macchina: esiste un servizio SOAP?

## Fonti

- `NUM_I40` – ufficiale NUM: <https://www.num.com/fileadmin/documents/Manuals/FlexiumPlus/M00059EN-02_NUM_Industry_4.0_solutions_User_manual.pdf>
- `TM2025` – rivista IT (Tecnologie Meccaniche, giu 2025): <https://s3.eu-south-1.amazonaws.com/wp.cluster04.techmec.it/media/TAVOLA-ROTONDA-CNC_art.pdf>
