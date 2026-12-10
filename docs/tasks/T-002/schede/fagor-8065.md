# T-002 – Scheda Fagor Automation CNC 8065 / 8060 / 8058 (+ 8055 legacy)

Famiglia `fagor-8065` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | Fagor Automation | `vendor` |
| Modelli della famiglia | 8065 (M/T, elite/power), 8060, 8058, 8055 (fuori produzione) | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: il db non riporta versioni minime | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Media. Fagor Italia presente alla tavola rotonda 2025, dichiara crescita a doppia cifra in Italia nel Q1 2025. | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: `TM2025` |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: nessuna delle 3 interfacce censite usa SOAP o WSDL (OPC UA / opc.tcp, MTConnect (adapter Fagor) / HTTP/XML, Condivisione file Windows / SMB/CIFS) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). Il db cita la *Fagor Digital Suite* (`FAGOR_DS`) come possibile veicolo dell'opzione OPC UA (conf. D) ma non ne riporta i protocolli; l'8065 sarebbe basato su Windows embedded (interfaccia 3, `option_required`, conf. C, dedotto). Se la Digital Suite o un'applicazione sul controllo esponga servizi web/SOAP è **da chiedere a Fagor Italia**. | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `FAGOR_DS`, `FAGOR_MAG` (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a Fagor Automation (filiale o rivenditore italiano) e al costruttore della macchina | — |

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
| 1 | OPC UA | 4840 (da verificare) | Probabile opzione software / Fagor Digital Suite – da verificare | Da verificare | Da verificare | D | `FAGOR_DS`, `FAGOR_MAG` |
| 2 | MTConnect (adapter Fagor) | 5000 (da verificare) | Adapter MTConnect Fagor (annunciato ~2015) – da verificare disponibilità | Nessuna | Nessuna | C | `FAGOR_MAG` |
| 3 | Condivisione file Windows | 445 | Nessuna (8065 basato su Windows embedded – dedotto) | Utente/password Windows | Dipende dalla configurazione | C | nessuna fonte nel db |

**Valutazione (architetto).** Nessuna informazione verificata: OPC UA con autenticazione e sicurezza "Da verificare" (conf. D), MTConnect senza sicurezza (conf. C), SMB "dipende dalla configurazione" (conf. C). La documentazione Fagor è in area clienti con login (`notes`). Fino a risposta del costruttore la famiglia va trattata come non sicura: solo tramite gateway.

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | OPC UA – `access` vuoto (conf. D); MTConnect (adapter Fagor) – sola lettura (conf. C) |
| Lettura allarmi | Non noto – da chiedere a Fagor Italia |
| Contapezzi | Non noto – da chiedere a Fagor Italia |
| Lettura parametri | Non noto – da chiedere a Fagor Italia |
| Invio programma al CNC | SMB/CIFS – "Trasferimento programmi" (conf. C) |
| Ricezione programma dal CNC | SMB/CIFS (conf. C) |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: modello (8065/8060/8058/8055) e versione software.
- Fagor Italia: opzione OPC UA (codice, prerequisiti, autenticazione, security policy); disponibilità dell'adapter MTConnect; protocolli esposti dalla Fagor Digital Suite (servizi web/SOAP?).
- Costruttore della macchina: esiste un servizio SOAP?

## Fonti

- `FAGOR_DS` – distributore (presentazione Fagor): <https://www.cncpd.com/wp-content/uploads/2025/01/FAGOR-DIGITAL-SUITE-full-slide-show.pdf>
- `FAGOR_MAG` – ufficiale Fagor (magazine): <https://www.fagorautomation.com/downloads/boletines/it/magazine_3.pdf>
- `TM2025` – rivista IT (Tecnologie Meccaniche, giu 2025): <https://s3.eu-south-1.amazonaws.com/wp.cluster04.techmec.it/media/TAVOLA-ROTONDA-CNC_art.pdf>
- Interfacce senza fonte nel db: 3 (dato dedotto, da verificare).
