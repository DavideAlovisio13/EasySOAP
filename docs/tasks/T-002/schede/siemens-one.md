# T-002 – Scheda Siemens SINUMERIK ONE / MC

Famiglia `siemens-one` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | Siemens | `vendor` |
| Modelli della famiglia | SINUMERIK ONE (NCU 1750/1760, PPU 1740), SINUMERIK MC | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: interfaccia 1 (OPC UA (SINUMERIK OPC UA Server)): Manuale di configurazione ONE 07/2024 (conf. B) | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Media (in crescita). Successore dell'840D sl, presente sulle macchine nuove (dedotto). | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: `SIE_ONE` |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: l'unica interfaccia censita non usa SOAP o WSDL (OPC UA (SINUMERIK OPC UA Server) / opc.tcp) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). Nessun software intermedio censito per questa famiglia. | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `SIE_ONE` (vedi Fonti) | `interfaces[].sources` |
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
| 1 | OPC UA (SINUMERIK OPC UA Server) | 4840 | Licenza OPC UA (stessa famiglia 'Access MyMachine / OPC UA' – codice da confermare per ONE) | Utente/password, certificati | Come 840D sl (Basic256Sha256 Sign/SignAndEncrypt); dettagli nel manuale ONE | B | `SIE_ONE` |

**Valutazione (architetto).** OPC UA con utente/password e certificati, Basic256Sha256 Sign/SignAndEncrypt "come 840D sl" (conf. B). I default (accettazione automatica dei certificati, policy deprecate) non sono riportati per ONE: da verificare nel manuale `SIE_ONE` prima di scrivere il profilo. Codice licenza per ONE "da confermare" (`option_required`).

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | OPC UA – "Lettura/scrittura" (conf. B) |
| Lettura allarmi | Non esplicitato nel record SINUMERIK ONE (per l'840D sl sì, conf. A): da verificare nel manuale ONE (`SIE_ONE`) |
| Contapezzi | Non esplicitato; supporto umati/OPC UA for Machine Tools indicato come "dedotto" (conf. B) |
| Lettura parametri | OPC UA – lettura/scrittura (conf. B), dettaglio non riportato |
| Invio programma al CNC | Non esplicitato nel db – da verificare (per l'840D sl il server OPC UA offre trasferimento file, conf. A) |
| Ricezione programma dal CNC | Non esplicitato nel db – come sopra |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: modello (NCU 1750/1760, PPU 1740, MC) e versione software.
- Siemens / rivenditore: codice della licenza OPC UA per ONE; disponibilità di allarmi, trasferimento file e companion spec umati; default di sicurezza del server.
- Costruttore della macchina: esiste un servizio SOAP sulla macchina?

## Fonti

- `SIE_ONE` – ufficiale Siemens: <https://cache.industry.siemens.com/dl/files/027/109974027/att_1295645/v1/ONE_OPCUA_config_man_0724_de-DE.pdf>
