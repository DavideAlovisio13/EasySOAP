# T-002 – Scheda Siemens SINUMERIK 840D sl / 828D

Famiglia `siemens-840dsl-828d` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | Siemens | `vendor` |
| Modelli della famiglia | 840D sl (NCU 7x0 + PCU/IPC o Thin Client), 828D (PPU) | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: interfaccia 1 (OPC UA (SINUMERIK OPC UA Server)): CNC SW 4.5; 4.7 SP2–SP5; 4.8 SP2–SP3; 4.92 (server OPC UA V2.2 / V3.0 SP1) (conf. A) | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Alta. Presente alla tavola rotonda 2025; molto diffuso su costruttori europei e italiani (dedotto). | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: `TM2025` |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: nessuna delle 3 interfacce censite usa SOAP o WSDL (OPC UA (SINUMERIK OPC UA Server) / opc.tcp, S7 (PLC integrato) / ISO-on-TCP (S7comm), Condivisione file / Rete logica / SMB/CIFS) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). Sull'840D sl con PCU/IPC il controllo include un PC (interfaccia 1, `notes`, conf. A): è una piattaforma su cui un software del costruttore della macchina potrebbe esporre un servizio di rete. **Ipotesi**, senza evidenza nel db. | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `MM_SIE`, `SIE_OPCUA` (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a Siemens (filiale o rivenditore italiano) e al costruttore della macchina | — |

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
| 1 | OPC UA (SINUMERIK OPC UA Server) | 4840 | Licenza 'Access MyMachine / OPC UA' da attivare in Messa in servizio > Licenze | Utente/password (admin creato in messa in servizio); utenti con certificato; anonimo disattivato di default | None (disattivato di default), Basic128Rsa15, Basic256, Basic256Sha256 – Sign / SignAndEncrypt; certificato server auto-generato (20 anni); 'accetta certificati automaticamente' ATTIVO di default (consigliato disattivarlo) | A | `SIE_OPCUA`, `MM_SIE` |
| 2 | S7 (PLC integrato) | 102 | Nessuna (accesso al PLC integrato) | Nessuna / protezione di accesso PLC | Nessuna cifratura | C | nessuna fonte nel db |
| 3 | Condivisione file / Rete logica | 445 | Per drive di rete su 828D può servire opzione 'Gestione drive di rete' (da verificare) | Utente/password Windows | Dipende dalla versione SMB | C | nessuna fonte nel db |

**Valutazione (architetto).** Il server OPC UA offre Basic256Sha256 con Sign/SignAndEncrypt, utente/password e utenti con certificato; accesso anonimo disattivato di default (conf. A, `SIE_OPCUA`). Due attenzioni dai default documentati: (1) "accetta certificati automaticamente" è **attivo** di default e va disattivato in messa in servizio (checklist IT/OT); (2) il server offre anche Basic128Rsa15 e Basic256, che il profilo macchina deve escludere imponendo almeno Basic256Sha256 (coerente con la specifica, tabella protocolli). Serve la licenza 6FC5800-0AP67-0YB0 per macchina (conf. A). S7 e SMB non sono cifrati (conf. C): solo attraverso il gateway, e S7 solo se il costruttore della macchina lo consente. Su PCU/IPC la porta 4840 va aperta nel firewall del PC del controllo (conf. A): intervento di Manutenzione, non dell'operatore.

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | OPC UA – "variabili NC/PLC" (conf. A); S7 – aree PLC, "dati NC limitati" (conf. C) |
| Lettura allarmi | OPC UA – "allarmi" (conf. A) |
| Contapezzi | Non esplicitato: da verificare con il costruttore della macchina quale variabile NC/PLC lo contiene (leggibile poi via OPC UA) |
| Lettura parametri | OPC UA – lettura/scrittura "variabili NC/PLC" (conf. A); i parametri macchina non sono citati esplicitamente |
| Invio programma al CNC | OPC UA – "trasferimento file" (conf. A); SMB/CIFS – "Trasferimento programmi" (conf. C) |
| Ricezione programma dal CNC | Come sopra: OPC UA (conf. A), SMB (conf. C) |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: 840D sl o 828D, versione CNC SW, PCU/IPC o Thin Client, licenza OPC UA già attiva?
- Siemens / rivenditore: costo della licenza 6FC5800-0AP67-0YB0 e versione del server OPC UA per la versione CNC SW installata.
- Costruttore della macchina: consente l'accesso S7 al PLC? Espone un servizio SOAP sul PCU/IPC? Dove è il contapezzi?

## Fonti

- `MM_SIE` – integratore terzo: <https://support.machinemetrics.com/hc/en-us/articles/4402922798739>
- `SIE_OPCUA` – ufficiale Siemens: <https://cache.industry.siemens.com/dl/files/643/109772643/att_1001368/v1/840Dsl_828D_OPCUA_config_man_0819_en-US.pdf>
- `TM2025` – rivista IT (Tecnologie Meccaniche, giu 2025): <https://s3.eu-south-1.amazonaws.com/wp.cluster04.techmec.it/media/TAVOLA-ROTONDA-CNC_art.pdf>
- Interfacce senza fonte nel db: 2, 3 (dato dedotto, da verificare).
