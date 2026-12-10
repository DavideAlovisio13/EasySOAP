# T-002 – Scheda Haas Next Generation Control (NGC) / Classic Haas Control

Famiglia `haas-ngc` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | Haas | `vendor` |
| Modelli della famiglia | NGC (dal 2014 circa), Classic Haas Control (CHC, legacy) | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: il db non riporta versioni minime | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Media (installato su macchine Haas). Controllo proprietario delle macchine Haas (dedotto). | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: nessuna fonte nel db |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: nessuna delle 4 interfacce censite usa SOAP o WSDL (Machine Data Collection (comandi Q) / TCP (testo ASCII, comandi Q100/Q500/Q600…), MTConnect (agent integrato NGC) / HTTP/XML, Net Share (condivisione file) / SMB/CIFS, RS-232 (Classic Haas Control) / Seriale) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). Nessun software intermedio censito. | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `CHATTER_HAAS`, `HAAS_MDC`, `TRAK_HAAS` (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a Haas (filiale o rivenditore italiano) e al costruttore della macchina | — |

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
| 1 | Machine Data Collection (comandi Q) | 5051 (valore tipico) | Nessuna su NGC (verificare versione software) | Nessuna | Nessuna cifratura | B | `HAAS_MDC`, `CHATTER_HAAS` |
| 2 | MTConnect (agent integrato NGC) | 8082 (dedotto, da verificare) | Integrato su NGC con software recente (da verificare) | Nessuna | Nessuna | C | `TRAK_HAAS` |
| 3 | Net Share (condivisione file) | 445 | Nessuna | Utente/password | Dipende dalla versione SMB | C | nessuna fonte nel db |
| 4 | RS-232 (Classic Haas Control) | — | Di serie su CHC | — | — | B | `CHATTER_HAAS` |

**Valutazione (architetto).** Nessuna interfaccia con autenticazione o cifratura: MDC (conf. B), MTConnect (conf. C), Net Share con sicurezza dipendente dalla versione SMB (conf. C), RS-232. Solo tramite gateway; Net Share richiede di verificare la versione SMB (SMBv1 da escludere – valutazione dell'architetto, non dato del db).

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | MDC (comandi Q) – "stato" (conf. B); MTConnect integrato – sola lettura (conf. C) |
| Lettura allarmi | Non esplicitato nel db |
| Contapezzi | MDC (comandi Q) – "contapezzi" (conf. B) |
| Lettura parametri | MDC – "variabili macro", scrittura limitata (conf. B); parametri non citati |
| Invio programma al CNC | Net Share SMB – "Trasferimento programmi" (conf. C); RS-232 su CHC – DNC (conf. B) |
| Ricezione programma dal CNC | Come sopra |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: NGC o Classic Haas Control, versione software, valore del Setting 143.
- Rivenditore Haas: disponibilità e porta dell'agent MTConnect integrato (8082 dedotta); versione SMB di Net Share; lettura allarmi via MDC.
- Davide: esiste un software intermedio (MES) che espone SOAP per le macchine Haas?

## Fonti

- `CHATTER_HAAS` – integratore terzo: <https://support.chatter.dev/docs/integration/haas-ngc>
- `HAAS_MDC` – ufficiale Haas (pagina non scaricabile in automatico): <https://www.haascnc.com/service/online-manuals/next-gen-control-electrical---service-manual/ngc---machine-data-collection.html>
- `TRAK_HAAS` – community: <https://github.com/TrakHound/MTConnect.NET/discussions/43>
- Interfacce senza fonte nel db: 3 (dato dedotto, da verificare).
