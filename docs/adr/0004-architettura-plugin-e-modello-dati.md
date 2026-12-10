# 0004 – Architettura a plugin per protocollo e modello dati comune

| Campo | Valore |
| --- | --- |
| Stato | **Proposto** |
| Data | 2026-12-10 |
| Autore | `architetto-software` (T-011) |
| Decisore | Davide |
| ADR collegate | 0003 (agente), 0005 (profili), 0006 (SOAP), 0007 (OPC UA, MTConnect); T-102 definisce il contratto in dettaglio |

## Contesto

- Specifica: un plugin per protocollo con interfaccia comune `discover`, `identify`, `connect`, `test`, `read`, `write`; tutte le entità esposte alle applicazioni sono `MachineState`, `Alarm`, `Counter`, `Program`, `Parameter`; le applicazioni non dipendono dal protocollo.
- Davide (10/12/2026): il prodotto deve essere compatibile con **il maggior numero possibile di modelli di CNC**; SOAP resta prioritario (tramite software intermedio); OPC UA e MTConnect anticipati in F2.
- T-002: sulle 14 famiglie del database, OPC UA copre 9 famiglie, MTConnect 7, OPC UA o MTConnect 11; 7 protocolli proprietari diversi (FOCAS2, S7, HEIDENHAIN DNC/LSV2, EZSocket, THINC, Mazak Fusion, Haas MDC), uno per famiglia; SOAP nativo 0.
- Specifica: i driver proprietari stanno **solo nel gateway**, mai sul PC; Modbus solo lettura; seriale tramite convertitore nella zona del CNC.
- I plugin elaborano **dati non fidati** (XML SOAP, binario OPC UA, risposte proprietarie) e alcuni driver sono librerie native del costruttore (spesso senza sicurezza, alcune solo 32 bit).

## Opzioni considerate

| Opzione | Pro | Contro |
| --- | --- | --- |
| A. Un plugin per **modello di CNC** | Ottimizzabile per macchina | Esplosione combinatoria (14 famiglie × versioni); aggiungere un modello richiede codice e un rilascio: contrario a "profili separati dal codice" |
| B. Un plugin per **protocollo**, conoscenza del modello nei **profili** (dati firmati) | Numero di plugin limitato al numero di protocolli; un nuovo modello = nuovo profilo, senza rilascio dell'agente; massima compatibilità multi-modello | Il profilo deve essere abbastanza espressivo (mappature, nodi, operazioni): lo schema T-111 diventa centrale |
| C. Plugin tutti **in-process**, caricati da cartella | Semplice, veloce | Un crash o una vulnerabilità di una libreria nativa compromette il servizio; impossibile caricare DLL native 32 bit in un processo 64 bit |
| D. Plugin tutti **out-of-process** | Isolamento massimo | Complessità e latenza per protocolli gestiti e già sicuri; più processi da firmare e monitorare |
| E. **Ibrido**: plugin gestiti di prima parte in-process; driver nativi/proprietari in un processo host separato sul gateway, con lo stesso contratto | Isolamento dove serve davvero (codice nativo di terzi), semplicità per il resto | Due modalità di hosting da mantenere |

## Decisione

**Opzione B (plugin per protocollo, modello nei profili) con hosting E (ibrido).**

### Plugin previsti

| Plugin | Dove gira | Hosting | Task |
| --- | --- | --- | --- |
| `EasySoap.Plugin.Soap` | PC (diretto se HTTPS+mTLS e politica lo consente) o gateway | In-process | T-104, T-105, T-107–T-110 |
| `EasySoap.Plugin.OpcUa` | PC o gateway | In-process | T-301 (F2) |
| `EasySoap.Plugin.MTConnect` | Gateway (MTConnect non ha sicurezza nativa) | In-process | T-302 (F2) |
| `EasySoap.Plugin.Modbus` (sola lettura) | Gateway | In-process | T-303 |
| Driver proprietari (FOCAS2, …) e seriale | **Solo gateway** | Out-of-process in `EasySoap.DriverHost`, un processo per driver, utente dedicato | T-304, T-305 |

### Contratto (fissato da T-102, qui i vincoli)

- Assembly `EasySoap.Plugin.Abstractions` con **versione propria SemVer** (`contractVersion`, es. `1.0.0`). L'agente carica solo plugin con la stessa major; i plugin dichiarano la minima minor richiesta.
- Operazioni: `DiscoverAsync`, `IdentifyAsync`, `ConnectAsync`, `TestAsync`, `ReadAsync`, `WriteAsync`; tutte asincrone con `CancellationToken` e timeout dal profilo; nessuna eccezione di libreria esce dal plugin: errori tipizzati (codice, `retryable`, dettaglio tecnico solo per log) che l'agente traduce in frasi per l'operatore.
- Ogni plugin dichiara un **manifest di capacità**: protocollo, entità leggibili, entità scrivibili, metodi di autenticazione supportati. Il wizard offre solo i profili d'uso realizzabili con le capacità del plugin scelto e i permessi del profilo.
- `WriteAsync` esiste nel contratto ma nella v1 è disabilitato per default: richiede capacità del plugin, permesso del profilo d'uso **e** conferma di presenza fisica (specifica, "Autorizzazione e audit"). Scrittura di parametri critici e comandi di movimento sono fuori ambito e non hanno operazione nel contratto.
- Il plugin riceve dall'agente un **profilo già verificato** (firma, schema, ADR 0005), credenziali e certificati come handle opachi (mai stringhe di password nei log), e una fabbrica di connessioni HTTP/TLS/XML sicure condivisa (`EasySoap.Xml`, ADR 0006).
- Il plugin **non** legge file, registro o rete al di fuori di ciò che il profilo consente (endpoint e porte del profilo).

### Modello dati comune

- Entità: `MachineState`, `Alarm`, `Counter`, `Program`, `Parameter`, più `MachineIdentity` usata da `identify` (non esposta come entità di dominio). Definizione dei campi in T-102.
- Vocabolario di `MachineState.mode` ed `execution` **ispirato a MTConnect** (come già fatto nel WSDL di riferimento): la mappatura è uguale per SOAP, MTConnect e OPC UA (companion spec Machine Tools).
- Il modello **non dipende** da nomi o vincoli presenti solo nel WSDL sintetico (README del WSDL, "Cosa NON rappresenta"): ogni campo deve essere giustificato da almeno due protocolli o dalla specifica.
- I valori ricevuti dal CNC sono dati opachi: mai usati per costruire percorsi, chiavi di registro, URL o comandi.

### Caricamento e integrità

- In-process: solo assembly **firmati** (Authenticode, T-012) presenti nella cartella di installazione protetta in scrittura (`Program Files` / `/opt/easysoap`); nessun caricamento da cartelle scrivibili dall'utente. `AssemblyLoadContext` dedicato per plugin.
- **Verifica esplicita prima del caricamento** (non basta la protezione della cartella né il controllo del sistema operativo): Windows → `WinVerifyTrust` sul file e confronto del certificato firmatario con l'**editore fissato** nella configurazione protetta dell'agente (impronta o chiave pubblica del certificato Authenticode di D-6); Linux → **manifest dei plugin firmato** (CMS distaccata, come ADR 0005, con catena di firma del codice) che elenca SHA-256 di ogni assembly, eseguibile e libreria nativa, verificato prima di caricare. Le stesse regole valgono per `EasySoap.DriverHost` e per le librerie native dei driver che carica; file non firmati o con editore diverso = non caricati e allarme.
- Out-of-process: l'agente avvia `EasySoap.DriverHost` con argomenti fissi; comunicazione su named pipe o socket Unix con ACL limitate all'utente dell'agente; il processo host ha solo la rete verso il CNC della sua cella (regole del gateway, T-006/T-220).
- Plugin e driver si aggiornano con l'agente (pacchetto firmato), **non** con i profili.

### Compatibilità multi-modello

La compatibilità si ottiene così: ogni famiglia del database (`control_id`) ha uno o più profili che indicano protocolli in ordine di preferenza, porte, operazioni/nodi e mappatura verso il modello comune (ADR 0005, T-111). Per i CNC dietro un software intermedio SOAP il profilo lega l'impronta del WSDL al prodotto e alla versione del software intermedio (`gatewayProduct`, `gatewayVersion`) oltre che alla famiglia (T-002, conclusione 2). Aggiungere una famiglia già servita da un protocollo esistente richiede **solo un profilo**.

## Conseguenze

- T-102 pubblica il contratto in `contracts/plugin/` (documento versionato + esempi JSON) e in `src/Plugins/EasySoap.Plugin.Abstractions/`.
- T-111 deve rendere il profilo abbastanza espressivo da evitare codice per modello; se un caso non è esprimibile, si estende lo schema (versione minore) prima di scrivere codice specifico.
- Il `DriverHost` richiede una sua revisione di sicurezza (`specialista-sicurezza-ot`) e un banco con driver simulati (T-014).
- T-012 produce le firme Authenticode e il manifest firmato dei plugin per Linux; T-101 e T-304 implementano la verifica esplicita prima del caricamento. Le DLL native di terzi non firmate dal costruttore vanno incluse nel manifest firmato anche su Windows.
- Le DLL native a 32 bit (es. Fwlib32) richiedono un `DriverHost` x86 su gateway Windows o la versione Linux del driver: da chiarire in T-304 e T-007.
- I profili d'uso del wizard derivano da capacità del plugin ∩ permessi del profilo: T-214 non contiene liste fisse di funzioni.

## Fonti

- `docs/specifica-tecnica.md`, "Architettura dei componenti", "Selezione e negoziazione del protocollo", "Modello dati comune".
- `docs/tasks/T-002/README.md`, "Requisito di Davide: compatibilità con molti modelli" e "Conclusioni per l'architettura".
- `docs/tasks/T-002/allegati/wsdl-riferimento/README.md`, "Operazioni e mappatura verso il modello dati comune", "Requisiti per il client".
- `data/cnc_controls_db.json` (14 famiglie, 34 interfacce, campo `sdk_client`).
