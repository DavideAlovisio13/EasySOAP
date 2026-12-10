# T-002 – Risposte alle domande aperte 1–5

| Campo | Valore |
| --- | --- |
| Fase / Epic | F0 · Predisposizione IT/OT / Governance |
| Responsabile | `architetto-software` |
| Requisiti | `docs/specifica-tecnica.md`, sezione "Domande aperte" (1–5) |
| Modulo di partenza | `docs/tasks/T-001/questionario-domande-aperte.md` |
| Fonte dei dati | `data/cnc_controls_db.json` (schema 1.0, generato il 2026-12-10): 14 famiglie, 34 interfacce |
| Stato | **Approvato da Davide il 10/12/2026.** Documento risposte approvato; WSDL sintetico di riferimento accettato come documentazione equivalente (accettato nella `1.0.1-synthetic`; versione corrente `1.0.2-synthetic`, che corregge solo finding di sicurezza). WSDL reale non disponibile: prerequisito di T-112/T-114 |

## Sintesi

Il CNC aziendale non è ancora identificato. Per decisione di Davide, il questionario è stato compilato **per ciascuna delle 14 famiglie** del database, usando i campi `interfaces`, `auth`, `security`, `option_required`, `min_version`, `sources` e `confidence`. Ogni risposta cita il campo del db e la sua confidenza; dove il db non dice nulla è scritto "non noto – da chiedere a …".

Risultati principali:

1. **Nessuna delle 14 famiglie espone un servizio SOAP nativo.** Su 34 interfacce censite nessuna usa SOAP né pubblica un WSDL (verifica sotto). Il presupposto della specifica ("SOAP è il protocollo preferito perché è quello esposto dal CNC aziendale") non trova riscontro nel database: se in azienda esiste un servizio SOAP, quasi certamente lo fornisce un **software intermedio** (del costruttore della macchina, un MES o una supervisione), non il controllo.
2. **Solo tre famiglie hanno un'interfaccia cifrata e autenticata documentata dal costruttore (conf. A):** SINUMERIK 840D sl/828D, HEIDENHAIN TNC (dove SignAndEncrypt è obbligatorio) e NUM Flexium tramite IIoTgateway, tutte via OPC UA. SINUMERIK ONE ha OPC UA sicuro con conf. B.
3. **Per le altre famiglie le interfacce documentate non sono sicure** (FOCAS2, MTConnect, comandi Q Haas, LSV2/DNC, S7, SMB, seriale) oppure non sono documentate (conf. D). Il gateway di cella è quindi indispensabile per la maggior parte del parco.
4. **Il WSDL reale non può esistere nel repository** finché non si identificano il CNC aziendale e chi fornisce il servizio SOAP. Al suo posto c'è un WSDL sintetico di riferimento, accettato da Davide il 10/12/2026 come documentazione equivalente (vedi "Stato dei criteri di accettazione").

### Verifica dell'assenza di SOAP nel database

```bash
grep -c -i "soap\|wsdl" data/cnc_controls_db.json data/cnc_controls_db.csv data/build_db.py
# risultato: 0 per tutti e tre i file
python3 -c "import json;d=json.load(open('data/cnc_controls_db.json'));print(sum(len(c['interfaces']) for c in d['controls']), [i['protocol'] for c in d['controls'] for i in c['interfaces'] if 'soap' in (i['protocol']+i['transport']).lower()])"
# risultato: 34 []
```

Limite della verifica: il db raccoglie fonti pubbliche. Per OSAI, ECS, D.Electron (tutte conf. D, nessuna documentazione pubblica) e per le opzioni OPC UA di FANUC, Fagor, Mitsubishi e Okuma P500 (conf. D) l'assenza di SOAP **non è dimostrata**: va chiesta ai costruttori (domande nelle schede).

## Deliverable

| File | Contenuto |
| --- | --- |
| [README.md](README.md) | Questo documento: sintesi, tabella comparativa, conclusioni, sezioni 4 e 5 come ipotesi di progetto, stato dei criteri |
| [schede/](schede/) | Una scheda per famiglia con le sezioni 1–4 del questionario, le domande da porre e le fonti |
| [strumenti/genera_schede.py](strumenti/genera_schede.py) | Script che rigenera le schede dal db (le valutazioni dell'architetto sono nel dizionario `HAND`); da rilanciare se il db cambia |
| [allegati/wsdl-riferimento/](allegati/wsdl-riferimento/) | WSDL **sintetico** di riferimento (SOAP 1.2 + 1.1, sola lettura, 5 operazioni), XSD, esempi, `SHA256SUMS` e README con mappatura verso il modello dati comune |
| [strumenti/verifica_wsdl_riferimento.py](strumenti/verifica_wsdl_riferimento.py) | Verifica offline del WSDL di riferimento (XML senza DTD, solo lettura, solo HTTPS segnaposto, ordine di autenticazione, un esempio per operazione e per il fault, 28 esempi non validi rifiutati, impronte) |

Schede:

| # | Famiglia (id db) | Scheda |
| --- | --- | --- |
| 1 | FANUC Series 0i / 30i / 31i / 32i | [fanuc-0i-30i.md](schede/fanuc-0i-30i.md) |
| 2 | Siemens SINUMERIK 840D sl / 828D | [siemens-840dsl-828d.md](schede/siemens-840dsl-828d.md) |
| 3 | Siemens SINUMERIK ONE / MC | [siemens-one.md](schede/siemens-one.md) |
| 4 | HEIDENHAIN TNC 320 / 620 / 640 / TNC7 / iTNC 530 | [heidenhain-tnc.md](schede/heidenhain-tnc.md) |
| 5 | Fagor CNC 8065 / 8060 / 8058 (+ 8055) | [fagor-8065.md](schede/fagor-8065.md) |
| 6 | NUM Flexium+ / Flexium / Axium Power | [num-flexium.md](schede/num-flexium.md) |
| 7 | Mitsubishi Electric M800V/M80V … E80 | [mitsubishi-m8.md](schede/mitsubishi-m8.md) |
| 8 | Haas NGC / Classic Haas Control | [haas-ngc.md](schede/haas-ngc.md) |
| 9 | Mazak MAZATROL Matrix / Smooth | [mazak-mazatrol.md](schede/mazak-mazatrol.md) |
| 10 | Okuma OSP-P500 / P300 / P200 / P100-II | [okuma-osp.md](schede/okuma-osp.md) |
| 11 | OSAI OPEN / 10 Series | [osai.md](schede/osai.md) |
| 12 | Fidia nC / C-series | [fidia.md](schede/fidia.md) |
| 13 | ECS / BDF Digital ECS CNC | [ecs.md](schede/ecs.md) |
| 14 | D.Electron Z32 | [delectron.md](schede/delectron.md) |

## Tabella comparativa delle 14 famiglie

Legenda: tra parentesi la confidenza del db (A ufficiale, B fonti terze, C dedotto, D non reperibile). "n.e." = non esplicitato nel db. "HTTPS/mTLS/WS-Security" si riferisce al servizio SOAP: non applicabile (n.a.) perché nessuna famiglia ne ha uno.

| Famiglia | SOAP nativo | Chi fornirebbe il SOAP | HTTPS / mTLS / WS-Sec. | Alternativa cifrata e autenticata | Alternative non sicure | Lettura stato / allarmi | Trasferimento programmi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FANUC 0i/30i | No | Non noto; l'unico software FANUC su PC censito (MTConnect Server, A) non espone SOAP | n.a. | OPC UA Server (opzione), sicurezza da verificare (D) | FOCAS2 (B), MTConnect (A), RS-232 (C) | Stato: FOCAS2 (B), MTConnect (A). Allarmi: n.e. | FOCAS2 (B), RS-232 (C) |
| SINUMERIK 840D sl/828D | No | Non noto; PCU/IPC è una possibile piattaforma (ipotesi) | n.a. | **OPC UA** Basic256Sha256 Sign/SignAndEncrypt, utente/password o certificati, licenza (A) | S7 (C), SMB (C) | OPC UA: stato e allarmi (A) | OPC UA (A), SMB (C) |
| SINUMERIK ONE/MC | No | Non noto | n.a. | **OPC UA** Basic256Sha256, utente/password o certificati (B) | — | Stato: OPC UA (B). Allarmi: n.e. | n.e. |
| HEIDENHAIN TNC | No | Non noto | n.a. | **OPC UA** SignAndEncrypt obbligatorio, X.509 (A); opzioni 56–61, non su TNC 320 | DNC (A), LSV2 (B), seriale (C) | OPC UA e DNC: stato e messaggi/eventi (A) | DNC (A), LSV2 (B), seriale (C) |
| Fagor 8065 | No | Non noto; da chiedere se la Fagor Digital Suite espone servizi web | n.a. | OPC UA, sicurezza da verificare (D) | MTConnect (C), SMB (C) | Stato: MTConnect (C). Allarmi: non noto | SMB (C) |
| NUM Flexium | No | IIoTgateway (software NUM su PC, A) espone OPC UA/MTConnect/MQTT, non SOAP | n.a. | **OPC UA** Basic256Sha256 / Aes… (A), None attivabile da vietare; MQTT con TLS (A) | MTConnect (A) | OPC UA: Data Access e Alarms & Conditions (A) | Non censito |
| Mitsubishi M8 | No | Non noto | n.a. | OPC UA, da verificare (D) | MTConnect (A), EZSocket (C) | Stato: MTConnect (A). Allarmi: n.e. | n.e. (EZSocket generico, C) |
| Haas NGC | No | Non noto | n.a. | Nessuna | MDC comandi Q (B), MTConnect (C), Net Share SMB (C), RS-232 (B) | Stato e contapezzi: MDC (B). Allarmi: n.e. | Net Share (C), RS-232 (B) |
| Mazak MAZATROL | No | Non noto | n.a. | Nessuna | MTConnect (B), Fusion Client UDP (B) | Stato: MTConnect (B). Allarmi: n.e. | Non censito |
| Okuma OSP | No | Non noto; app THINC sul controllo come possibile piattaforma (ipotesi) | n.a. | OPC UA su P500, cifratura dichiarata senza dettagli (D) | MTConnect (B) | Stato: MTConnect (B), THINC locale (A) | Solo THINC API locale (A) |
| OSAI | No (non dimostrato, D) | Non noto | n.a. | Non noto (D) | Non noto | Non noto | Non noto |
| Fidia | No | Machine Monitor (sul CNC) espone OPC UA, non SOAP (B) | n.a. | OPC UA, sicurezza "non indicata" (B) | — | OPC UA: stato e allarmi (B) | Non censito |
| ECS | No (non dimostrato, D) | Non noto | n.a. | Non noto (D) | Non noto | Non noto | Non noto |
| D.Electron Z32 | No (non dimostrato, D) | Non noto | n.a. | Non noto (D) | Non noto | Non noto | Non noto |

Distribuzione della confidenza sulle 34 interfacce: A 9, B 9, C 9, D 7.

## Conclusioni per l'architettura

1. **Chi fornisce realisticamente il servizio SOAP.** Dato che nessun controllo del db lo espone, le ipotesi sono, in ordine di probabilità secondo l'architetto (nessuna confermata): (a) un software del **costruttore della macchina** installato sul PC del controllo o su un PC di bordo (piattaforme possibili citate nel db: PCU/IPC Siemens, Fagor 8065 su Windows embedded, app THINC Okuma); (b) un **MES, DNC o supervisione** aziendale che fa da tramite verso il CNC con un protocollo proprietario; (c) un **gateway di un integratore**. La domanda decisiva per Davide è: *dove è stato visto il servizio SOAP, chi lo ha installato e a quale indirizzo risponde il `?wsdl`?*
2. **Impatto su T-104 (recupero e verifica WSDL).** Il WSDL arriverà dal fornitore del software intermedio, non dal costruttore del CNC. L'impronta SHA-256 va quindi legata alla **versione del prodotto che espone il servizio** oltre che alla famiglia e al firmware del CNC sottostante: è un requisito per lo schema del profilo (T-111). Il software intermedio è un componente della zona di cella (probabilmente un PC Windows) e va incluso nel censimento (T-003) e nel modello zone e conduit. Senza WSDL reale T-104 e T-105 possono procedere solo su un simulatore con un WSDL sintetico, dichiarato come tale.
3. **Impatto su T-106 (spike sicurezza SOAP).** Il lato server (TLS, mTLS, WS-Security) dipende dallo stack del software intermedio, oggi ignoto: la parte server dello spike è bloccata finché non si conosce il prodotto. La parte client (TLS 1.2+, mTLS, firma X.509, UsernameToken) si può verificare subito contro un simulatore. Il rischio della specifica "Il servizio SOAP del CNC non supporta TLS o WS-Security" (impatto alto, probabilità alta) resta pienamente valido: va pianificata la terminazione TLS sul gateway.
4. **Ordine dei protocolli (RF-03).** Per SINUMERIK 840D sl/828D, HEIDENHAIN TNC e NUM l'unico percorso documentato che soddisfa SL 2 senza terminazione sul gateway è OPC UA SignAndEncrypt. L'ordine per profilo macchina già previsto dalla specifica permette di mettere SOAP primo solo dove un servizio SOAP è confermato. **Decisione per Davide**: confermare SOAP come protocollo prioritario del progetto, o renderlo prioritario solo per i profili in cui è presente, anticipando il plugin OPC UA.
5. **Gateway di cella (T-007).** Solo 4 famiglie su 14 hanno un'interfaccia sicura documentata (SINUMERIK 840D sl/828D, SINUMERIK ONE, HEIDENHAIN, NUM). Delle altre 10: per 5 la sicurezza dell'OPC UA è da verificare o non indicata (FANUC, Fagor, Mitsubishi, Okuma, Fidia), 3 sono del tutto non documentate (OSAI, ECS, D.Electron) e 2 hanno solo interfacce non sicure (Haas, Mazak). Il gateway con terminazione TLS e deny by default serve quindi per la maggior parte del parco, non è un caso limite. Anche nelle 4 famiglie sicure le interfacce non cifrate passano comunque dal gateway (S7, SMB, DNC, LSV2).
6. **Trasferimento programmi.** L'unico canale cifrato documentato è il trasferimento file OPC UA di SINUMERIK 840D sl (A). Negli altri casi passa da canali non cifrati (FOCAS2, SMB, DNC/LSV2, seriale): nella v1 la scrittura richiede gateway e conferma di presenza, come prevede la specifica.
7. **Opzioni e licenze a pagamento** (voce di budget per Davide): licenza OPC UA Siemens 6FC5800-0AP67-0YB0, opzioni HEIDENHAIN 56–61 (una per applicazione client) e 18, licenza NUM IIoTgateway, FANUC MTConnect Server, MTConnect Mazak su alcuni modelli, opzione OPC UA FANUC (codice non reperito).
8. **Messa in servizio sicura.** Alcuni default documentati vanno corretti da Manutenzione/IT prima del collegamento: accettazione automatica dei certificati attiva su SINUMERIK (A), modalità None:None attivabile su NUM (A), policy deboli offerte da SINUMERIK (Basic128Rsa15, Basic256). Il profilo macchina deve imporre almeno Basic256Sha256 e SignAndEncrypt.
9. **Vincoli sul PC.** HEIDENHAIN DNC richiede connessioni in ingresso al PC (porte 19010–19015, A): non è compatibile con "nessuna modifica di rete sul PC" e operatore senza privilegi di amministratore, se non tramite gateway o configurazione fatta da IT in installazione.

## 4. Operazioni necessarie (ipotesi di progetto)

Le operazioni necessarie non dipendono dal controllo. Ipotesi dell'architetto, basata sulla specifica (account "sola lettura per default", prototipo F1 "test di lettura", scrittura con conferma di presenza), **da confermare con Davide**:

| Operazione | Serve nella v1? (ipotesi) | Chi la usa e perché | Fonte dell'ipotesi |
| --- | --- | --- | --- |
| Lettura stato macchina | Sì (F1 e F2) | Operatore e applicazioni a valle: stato di lavoro | Specifica, roadmap F1 "test di lettura" |
| Lettura allarmi | Sì (F2) | Operatore, manutenzione | Specifica, modello dati comune (stato, allarmi, contatori, programmi) |
| Contapezzi | Sì (F2) | Produzione | Specifica, idem |
| Lettura parametri | Da decidere – solo lettura, se serve | Manutenzione | Non indicata nella specifica: da chiedere a Davide |
| Invio programma al CNC | Non nel prototipo F1; da decidere per F2 | Operatore, con conferma di presenza fisica | Specifica, "Autorizzazione e audit" |
| Ricezione programma dal CNC | Non nel prototipo F1; da decidere per F2 | Programmazione / backup | Specifica, modello dati comune |

## 5. PC degli operatori (ipotesi di progetto)

Questa sezione non dipende dal controllo. Nessun dato è noto: sono ipotesi di progetto **da confermare con Davide e IT**, con l'impatto se l'ipotesi è falsa.

| Domanda | Ipotesi | Impatto se falsa | Da confermare con |
| --- | --- | --- | --- |
| Versione di Windows | Windows 10/11 a 64 bit in edizione Pro, Enterprise o IoT Enterprise LTSC, con aggiornamenti di sicurezza attivi. Nota (conoscenza generale, da verificare con IT): Windows 10 non LTSC non riceve più aggiornamenti gratuiti dall'ottobre 2025 | Versioni senza supporto vanno sostituite o isolate: requisito di patch management IEC 62443 | IT |
| TPM 2.0 presente e attivo | Sì su tutti i PC (requisito di Windows 11) | Senza TPM la specifica prevede l'archivio protetto del sistema operativo: chiave meno protetta, da valutare in T-103 e con `specialista-sicurezza-ot` | IT |
| PC nel dominio, gestione centralizzata | PC nel dominio aziendale con GPO o MDM, che IT usa per installare il pacchetto MSI e distribuire la fiducia nella CA OT | Senza gestione centrale servono installazione manuale da parte di IT e un metodo alternativo per distribuire la CA e il token di enrollment | IT |
| Operatore senza privilegi di amministratore | Sì: account standard (vincolo della specifica) | Nessuno: è un vincolo, non un'ipotesi da negoziare | — |
| Quanti PC nel reparto pilota | Non noto – da chiedere a Davide | Dimensiona il pilota F2 e il carico sul catalogo | Davide |
| Chi installa il software oggi | IT, con strumenti di distribuzione | Se installa un fornitore esterno va regolato l'accesso | IT |
| PC senza Internet | Sì: nessun accesso Internet dalla zona di cella (specifica) | Il runtime dell'agente deve essere incluso nel pacchetto (input per T-011) | IT/OT |

## Stato dei criteri di accettazione

| Criterio | Stato | Cosa manca |
| --- | --- | --- |
| Documento risposte approvato | **Soddisfatto**: approvato da Davide il 10/12/2026 (questo README + 14 schede) | Nulla per T-002. Le risposte per il singolo CNC aziendale si completano quando si identificano CNC e software intermedio, fuori da T-002 |
| WSDL (o documentazione equivalente) nel repository | **Soddisfatto con documentazione equivalente**: [WSDL sintetico di riferimento](allegati/wsdl-riferimento/README.md), accettato da Davide il 10/12/2026 (nella `1.0.1-synthetic`; versione corrente `1.0.2-synthetic`) | Nulla per T-002. Il WSDL reale resta prerequisito di T-112/T-114 (vedi sotto) |

### WSDL sintetico di riferimento (documentazione equivalente accettata)

- File: `allegati/wsdl-riferimento/cnc-gateway-riferimento.wsdl` + `.xsd` (versione `1.0.2-synthetic`), 7 esempi, `SHA256SUMS`. Dichiarato **sintetico** in testa ai file, nel namespace (`urn:example:easysoap:synthetic-reference:cnc-gateway:v1`) e negli indirizzi (`https://example.invalid/...`).
- Contenuto: servizio SOAP 1.2 con binding SOAP 1.1 di ripiego, **sola lettura**: `GetMachineIdentity`, `GetMachineState`, `GetActiveAlarms`, `GetPartCounters`, `GetParameter`. Tipi allineati alle entità `MachineState`, `Alarm`, `Counter`, `Parameter` (e `Program` come riferimento al programma attivo). Policy solo come documentazione, senza credenziali: TLS 1.2+; autenticazione in ordine di preferenza 1) mTLS, 2) WS-Security firma X.509 con timestamp, 3) UsernameToken digest con credenziali dal vault (come la specifica). In produzione l'agente rifiuta il contratto sintetico (namespace `urn:example:easysoap:synthetic-reference` o host `example.invalid`): requisito per T-105/T-111.
- Sblocca: T-014 (simulatore), T-104 (recupero e verifica WSDL sul simulatore), T-105 (plugin SOAP), parte client di T-106.
- Non sblocca: la parte server di T-106, né la validazione sul servizio reale.
- Verifica: `python3 -I docs/tasks/T-002/strumenti/verifica_wsdl_riferimento.py` → `PASS: 0 failure(s)` (inclusi 53 esempi non validi che devono essere rifiutati e 12 casi limite validi), poi `cd docs/tasks/T-002/allegati/wsdl-riferimento && sha256sum -c SHA256SUMS`.
- Versione `1.0.1-synthetic`: correzioni della verifica di `specialista-sicurezza-ot` e `qa-tester` (limiti sulle cifre, identificativi senza `..`, campi di identità non vuoti, caratteri di controllo/bidi esclusi, ordine di autenticazione, requisiti per il client nel README del WSDL). L'impronta è cambiata rispetto alla `1.0.0`.
- Versione `1.0.2-synthetic` (corrente): seconda verifica di `specialista-sicurezza-ot` (caratteri bidi e separatori elencati in modo esplicito, tipi `CounterValue`, `IdText`, `LanguageCode`, requisiti per il client 4, 5 e 7 precisati); dettaglio nella cronologia del [README del WSDL](allegati/wsdl-riferimento/README.md). L'impronta è cambiata di nuovo: T-014 deve usare quella della `1.0.2-synthetic`.

**Decisione di Davide (10/12/2026)**: il WSDL sintetico è **accettato** come documentazione equivalente; T-002 e T-003 si chiudono con i documenti di riferimento perché il prodotto è multi-modello. Il WSDL reale resta prerequisito di T-112/T-114. Il rischio che il codice si adatti a nomi inventati è contenuto confinando il contratto nel plugin SOAP e nei profili (vedi README del WSDL, "Cosa NON rappresenta") e con il rifiuto del contratto sintetico in produzione.

### WSDL reale: prerequisito di T-112 e T-114

Nonostante l'accettazione del WSDL sintetico, il WSDL reale del software intermedio serve **prima di T-112 e T-114**, come indicato nel brief del PM: il contratto sintetico non sostituisce il WSDL reale dove serve il servizio vero. Passi per ottenerlo:

1. **Davide / Manutenzione**: identificare il CNC aziendale e il software intermedio che espone il servizio SOAP (fornitore, prodotto, versione, PC su cui gira), compilando le sezioni 1–2 del modulo T-001.
2. **Fornitore del servizio**: consegnare WSDL, XSD importati, documentazione delle operazioni e versione. In alternativa una persona (IT o Manutenzione, non un agente) scarica il `?wsdl` dal servizio reale.
3. **Davide**: verificare che licenza o NDA consentano di versionare il WSDL nel repository.
4. **`specialista-sicurezza-ot`**: controllare che i file non contengano credenziali e valutare se gli indirizzi interni degli endpoint vanno oscurati.
5. **Architetto**: salvare i file senza modificarli in `contracts/wsdl/<fornitore>-<prodotto>-<versione>/` con un file `SHA256SUMS` e un `README.md` di provenienza (regole in [ADR 0001](../../adr/0001-struttura-repository-e-convenzioni.md), "Dove vanno i WSDL"), confrontarli con la mappatura del WSDL di riferimento e segnalare le differenze a T-014, T-105 e T-111. Il percorso provvisorio `docs/tasks/T-002/allegati/wsdl/` non si usa più.

## Domande consolidate per destinatario

| Destinatario | Domande |
| --- | --- |
| Davide | 1. Dove è stato visto il servizio SOAP e chi lo ha installato? 2. Il CNC aziendale è di una delle 14 famiglie? 3. Esiste un MES, DNC o supervisione che espone SOAP? 4. Conferma delle operazioni v1 (sezione 4). 5. Conferma della priorità di SOAP rispetto a OPC UA (conclusione 4). 6. Numero di PC nel reparto pilota |
| Manutenzione | Marca, modello e versione software del CNC; opzioni attive (vedi "Domande" in ogni scheda) |
| IT | Sezione 5: versione di Windows, TPM, dominio/MDM, chi installa |
| Costruttore della macchina | Esiste un servizio SOAP? Prodotto, versione, WSDL, sicurezza supportata (TLS, mTLS, WS-Security), contatto tecnico; dove si trova il contapezzi |
| Costruttore del controllo | Domande specifiche nella sezione "Domande" di ciascuna scheda |

## Note di metodo

- Fonte unica: `data/cnc_controls_db.json`. Il db non è stato modificato. Le fonti web non sono state riconsultate: i dati riportati sono quelli del db con la loro confidenza.
- Le frasi "Valutazione (architetto)" e le voci marcate **ipotesi** sono interpretazioni dell'architetto, non dati del db.
- Nessun accesso a macchine o reti reali.

## Decisione di Davide (10/12/2026)

SOAP resta il protocollo prioritario del progetto, esposto da un **software intermedio** (MES, DNC o software del costruttore della macchina) e non dal controllo. Il WSDL va chiesto al fornitore di quel software. Serve sapere quale prodotto è, la versione e su quale PC gira.

## Requisito di Davide (10/12/2026): compatibilità con molti modelli

L'applicazione deve funzionare su sistemi diversi ed essere compatibile con il maggior numero possibile di modelli di CNC. Il "CNC aziendale" delle domande aperte diventa quindi un **primo bersaglio**, non l'unico.

Copertura dei protocolli sulle 14 famiglie del database (tra parentesi la confidenza):

| Protocollo | Famiglie | Quali |
| --- | --- | --- |
| OPC UA | 9 | Siemens 840D sl/828D (A), Siemens ONE (B), HEIDENHAIN (A), NUM (A), Fidia (B), FANUC (D), Fagor (D), Mitsubishi (D), Okuma (D) |
| MTConnect | 7 | FANUC (A), NUM (A), Mitsubishi (A), Mazak (B), Okuma (B), Fagor (C), Haas (C) |
| OPC UA o MTConnect | 11 | tutte tranne OSAI, ECS, D.Electron (interfacce non documentate) |
| Protocolli proprietari | 1 ciascuno | FOCAS2, S7, HEIDENHAIN DNC/LSV2, EZSocket, THINC, Mazak Fusion, Haas MDC |
| SOAP nativo | 0 | solo tramite software intermedio |

Conseguenze da portare in T-011 (ADR) e T-102 (interfaccia plugin): architettura a plugin per protocollo, profili macchina per famiglia, modello dati comune indipendente dal protocollo. Se il software sarà venduto ad altre aziende, in T-004 si applica il Cyber Resilience Act.

Decisione di Davide (10/12/2026): il prototipo F1 resta SOAP; i plugin OPC UA (T-301) e MTConnect (T-302) passano da F3 a F2. Fase, dipendenze e date sul foglio le modifica Davide.

Decisione di Davide (10/12/2026): il WSDL sintetico di riferimento è accettato come documentazione equivalente e il documento risposte è approvato. Il criterio "WSDL (o documentazione equivalente) nel repository" è soddisfatto; T-002 e T-003 si chiudono con i documenti di riferimento perché il prodotto è multi-modello. Il WSDL reale resta prerequisito di T-112/T-114.
