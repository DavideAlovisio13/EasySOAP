# T-002 – Scheda Fidia (Italia) nC / C-series

Famiglia `fidia` di `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10).
Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).

Convenzioni: "conf. A–D" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). "Interfaccia n" è la posizione nell'array `interfaces`. "Non noto – da chiedere a …" vuol dire che il db non contiene il dato.

## 1. Il controllo

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Marca del controllo | Fidia (Italia) | `vendor` |
| Modelli della famiglia | nC 1x/2x, C-series (stampi, fresatura alta velocità) | `models` |
| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: il db non riporta versioni minime | `interfaces[].min_version` |
| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |
| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |
| Diffusione in Italia | Bassa (nicchia stampi). Costruttore italiano (Torino); diffusione stimata. | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: nessuna fonte nel db |

## 2. Il servizio SOAP

| Domanda | Risposta | Fonte |
| --- | --- | --- |
| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: l'unica interfaccia censita non usa SOAP o WSDL (OPC UA (Fidia Machine Monitor) / opc.tcp) | `interfaces[].protocol`, `interfaces[].transport` |
| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). Il software *Fidia Machine Monitor* gira in background sul CNC Fidia ed espone OPC UA (conf. B, `FIDIA_MM`), non SOAP secondo il db. | vedi testo |
| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |
| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |
| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: `FIDIA_MM` (vedi Fonti) | `interfaces[].sources` |
| Contatto tecnico del fornitore | Non noto – da chiedere a Fidia (Italia) (filiale o rivenditore italiano) e al costruttore della macchina | — |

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
| 1 | OPC UA (Fidia Machine Monitor) | Non indicata | Software Fidia Machine Monitor (in background sul CNC Fidia) | Non indicata | Non indicata | B | `FIDIA_MM` |

**Valutazione (architetto).** Porta, autenticazione e sicurezza "Non indicata" (conf. B): impossibile valutare la conformità a SL 2 senza risposta di Fidia.

## 4. Operazioni disponibili

Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).

| Operazione | Interfacce che la offrono (secondo il db) |
| --- | --- |
| Lettura stato macchina | OPC UA (Machine Monitor) – "Stato" (conf. B) |
| Lettura allarmi | OPC UA – "allarmi" (conf. B) |
| Contapezzi | Non esplicitato nel db |
| Lettura parametri | OPC UA – "parametri dinamici" (conf. B) |
| Invio programma al CNC | Non censito: il db cita "programma" tra i dati letti, non un trasferimento – da chiedere a Fidia |
| Ricezione programma dal CNC | Come sopra |

## Domande da porre se il CNC aziendale è di questa famiglia

- Manutenzione: modello e versione del controllo; Machine Monitor installato?
- Fidia: porta, security policy e autenticazione del server OPC UA; trasferimento programmi; contapezzi.

## Fonti

- `FIDIA_MM` – ufficiale Fidia: <https://www.fidia.it/en/products/machine-monitor/>
