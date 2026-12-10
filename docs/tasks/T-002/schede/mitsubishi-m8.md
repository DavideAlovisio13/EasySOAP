# T-002 – Scheda Mitsubishi Electric M800V/M80V, M800/M80, M700/M70, C80, E80

Famiglia `mitsubishi-m8` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | Mitsubishi Electric | `vendor` |
| Modelli della famiglia | M800V/M80V, M800/M80, M700V/M70V, M700/M70, E80/E70, C80 | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: interfaccia 1 (MTConnect (Mitsubishi MTConnect Adapter / Data Collector)): M800V/M80V, M800/M80, E80, C80, M700V/M70V, M700/M70, E70 (conf. A) | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Media. Diffuso su macchine giapponesi/taiwanesi (dedotto). | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: nessuna fonte nel db |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: nessuna delle 3 interfacce censite usa SOAP o WSDL (MTConnect (Mitsubishi MTConnect Adapter / Data Collector) / HTTP/XML, EZSocket / Custom API (protocollo Ethernet proprietario) / TCP, OPC UA / opc.tcp) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). Nessun software intermedio SOAP censito; il software PC Mitsubishi censito espone MTConnect (conf. A). | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `MIT_IOT`, `MIT_MTC` (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a Mitsubishi Electric (filiale o rivenditore italiano) e al costruttore della macchina | — |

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
| 1 | MTConnect (Mitsubishi MTConnect Adapter / Data Collector) | Agent C++ MTConnect (default 5000) | Software PC Mitsubishi (Windows 11); Data Collector non più ordinabile da ott. 2025 | Nessuna | Nessuna | A | `MIT_MTC` |
| 2 | EZSocket / Custom API (protocollo Ethernet proprietario) | 683 (da verificare) | Libreria di sviluppo Mitsubishi (licenza) | Da verificare | Nessuna (dedotto) | C | `MIT_IOT` |
| 3 | OPC UA | 4840 (da verificare) | Da verificare (citato nel catalogo IoT Mitsubishi) | Da verificare | Da verificare | D | `MIT_IOT` |

**Valutazione (architetto).** MTConnect senza autenticazione né sicurezza (conf. A); EZSocket "Nessuna (dedotto)" (conf. C); OPC UA da verificare (conf. D). Solo tramite gateway. Rischio di approvvigionamento: il Data Collector MTConnect "non più ordinabile da ott. 2025" (`option_required`, conf. A).

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | MTConnect – sola lettura (conf. A); EZSocket – lettura/scrittura (conf. C); OPC UA – non noto (conf. D) |
| Lettura allarmi | Non esplicitato nel db |
| Contapezzi | Non esplicitato nel db |
| Lettura parametri | EZSocket – lettura/scrittura generica (conf. C) |
| Invio programma al CNC | Non esplicitato; EZSocket "Lettura/scrittura" (conf. C) senza dettaglio – da chiedere a Mitsubishi |
| Ricezione programma dal CNC | Come sopra |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: modello e versione software del controllo.
- Mitsubishi Electric Italia: disponibilità e sicurezza del server OPC UA; licenza e porta di EZSocket (683 da verificare); prodotto sostitutivo del Data Collector.
- Costruttore della macchina: esiste un servizio SOAP?

## Fonti

- `MIT_IOT` – ufficiale Mitsubishi Electric (catalogo): <https://eu-assets.contentstack.com/v3/assets/blt5412ff9af9aef77f/blt3846c00e028e8b20/63fe0fb023414c378cccad66/Software_Tool_&_IOT_related_products_bnpa1246engb.pdf>
- `MIT_MTC` – ufficiale Mitsubishi Electric: <https://www.mitsubishielectric.com/fa/products/cnt/cnc/pmerit/iot/mtconnect_data_collector/index.html>
