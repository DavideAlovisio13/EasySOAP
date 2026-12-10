# T-011 – Decisioni architetturali (ADR)

| Campo | Valore |
| --- | --- |
| Fase / Epic | F0 · Predisposizione IT/OT / Fondamenta software |
| Responsabile | `architetto-software` |
| Requisiti | `docs/specifica-tecnica.md`, sezione "Architettura dei componenti" (e sezioni collegate) |
| Input | T-002 (`docs/tasks/T-002/`: schede delle 14 famiglie, conclusioni per l'architettura, WSDL di riferimento `1.0.2-synthetic` con requisiti per il client) |
| Decisioni di Davide rispettate (10/12/2026) | SOAP prioritario, esposto da un software intermedio; compatibilità con il maggior numero di modelli/sistemi; plugin OPC UA e MTConnect anticipati in F2 (T-301, T-302) |
| Stato | ADR pubblicate in stato **Proposto**, in attesa di approvazione di Davide. Rilavorate il 10/12/2026 dopo la revisione di sicurezza di `specialista-sicurezza-ot` (6 finding medi, 17 bassi) e la verifica di `qa-tester`: vedi "Revisione di sicurezza" |

## Indice delle ADR

| N. | Decisione in una riga | Task che la usano |
| --- | --- | --- |
| [0001](../../adr/0001-struttura-repository-e-convenzioni.md) | Monorepo .NET: `src/`, `tests/`, `simulators/`, `contracts/` (plugin, API locale, **WSDL reali in `contracts/wsdl/<fornitore>-<prodotto>-<versione>/`**), `profiles/` (schema, sorgenti per `control_id`, test); WSDL sintetico resta in `docs/tasks/T-002/allegati/wsdl-riferimento/`; convenzioni di lingua, dipendenze, test, ADR | T-012 e tutte le task di sviluppo |
| [0002](../../adr/0002-stack-del-wizard.md) | Wizard in **WPF su .NET 10** (non .NET 8, fuori supporto dal 10/11/2026), MVVM con logica in libreria senza WPF per poter passare ad Avalonia; client sottile dell'API locale | T-211–T-218, T-221 |
| [0003](../../adr/0003-stack-agente-e-piattaforme.md) | Agente **.NET 10 Worker Service**, self-contained, servizio Windows con account virtuale e unità systemd; PC: una **versione Windows 11 in supporto**, Windows 11 IoT Enterprise LTSC 2024, Windows 10 **solo IoT Enterprise LTSC 2021** (Enterprise LTSC 2021 esclusa salvo ESU, D-4); cache credenziali cifrata con chiave legata al TPM; gateway: **Linux Debian 13 / Ubuntu 24.04**, Windows IoT LTSC solo per driver solo-Windows | T-101, T-103, T-219, T-221, T-007 |
| [0004](../../adr/0004-architettura-plugin-e-modello-dati.md) | Un plugin **per protocollo**, conoscenza del modello di CNC **nei profili**; plugin gestiti in-process, driver proprietari nativi out-of-process solo sul gateway; contratto versionato SemVer con manifest di capacità; vocabolario di stato ispirato a MTConnect | T-102, T-104–T-110, T-301–T-305 |
| [0005](../../adr/0005-formato-e-firma-profili-macchina.md) | Profilo **JSON + JSON Schema 2020-12**; pacchetto ZIP con manifest firmato **CMS distaccata** (catena PKI OT, EKU dedicato), 8 controlli obbligatori all'installazione (validità piena con marca temporale) e integrità + revoca al caricamento; `expiresAt`, elenco firmato dei profili revocati, anti-rollback e **rifiuto del contratto sintetico in produzione** | T-111, T-104, T-008, T-012, T-201, T-222 |
| [0006](../../adr/0006-stack-soap-client.md) | **Motore SOAP proprio** guidato da WSDL e profilo (no proxy compilati, no WCF in produzione): document/literal, `HttpClient` TLS 1.2/1.3 senza proxy, lettura in streaming con limite 4 MiB, `DtdProcessing.Prohibit`, validazione XSD; HTTP in chiaro solo ruolo gateway + Z-MAC della stessa cella (posizionamento A) + politica; certificato autofirmato solo con impronta per istanza dal catalogo; WS-Security firma X.509 e UsernameToken digest scritti da noi; conferma in T-106 | T-104–T-110, T-106, T-014 |
| [0007](../../adr/0007-stack-opcua-e-mtconnect.md) | OPC UA con **OPC Foundation UA-.NETStandard 2.0.x** (solo SignAndEncrypt, nessuna accettazione automatica), **condizionato alla verifica della licenza**; MTConnect con client minimale proprio sul livello XML sicuro | T-301, T-302, T-014 |
| [0008](../../adr/0008-database-del-catalogo.md) | Catalogo su **PostgreSQL 18** + ASP.NET Core 10 / EF Core 10; profili come byte immutabili; audit append-only; nessuna credenziale nel database; nessun DB sull'agente | T-201–T-205, T-223 |
| [0009](../../adr/0009-modalita-api-locale.md) | API locale **REST/JSON su named pipe** (Windows) / socket Unix (Linux), ACL con gruppo `EasySoap Users`, identità del chiamante dal sistema operativo, verifica dell'identità del server via SCM, conferma di presenza legata a operazione e chiamante (nonce); nessuna porta TCP | T-113, T-212–T-218, T-221 |

Indice generale e modello: [`docs/adr/README.md`](../../adr/README.md).

## Stato dei criteri di accettazione

| Criterio | Stato | Evidenza / cosa manca |
| --- | --- | --- |
| ADR pubblicate nel repository | **Soddisfatto** | 9 file in `docs/adr/` (0001–0009) con sezioni Contesto, Opzioni considerate, Decisione, Conseguenze, Fonti e stato `Proposto`; indice in `docs/adr/README.md` |
| ADR approvate | **Non soddisfatto** – richiede Davide | Davide approva (o chiede modifiche) ADR per ADR; il PM cambia lo stato in `Approvato` nei file solo dopo la conferma. Le ADR sono anche input del gate G1 (T-015, approvazione IT/OT dell'architettura) |
| Copertura minima richiesta dal brief (0001–0008) | **Soddisfatto** | Aggiunta 0009 (API locale), decisione richiesta dal ruolo dell'architetto per T-011 |
| Stato attuale di versioni e supporto verificato sul web con fonti | **Soddisfatto** | Sezione "Fonti" di ogni ADR (.NET 10, WCF client 10.x, CoreWCF 1.9, dotnet-svcutil, UA-.NETStandard 2.0.x, MTConnect.NET, PostgreSQL 18, Avalonia 12, Electron, Kestrel named pipe) |

## Decisioni che richiedono Davide

| ID | Decisione | Perché serve | ADR | Scadenza utile |
| --- | --- | --- | --- | --- |
| D-1 | **Licenza dello stack OPC UA**: verifica legale (NuGet dichiara MIT, il repository dichiara RCL per membri / GPL 2.0 per non membri) e, se serve, adesione all'OPC Foundation (quota annuale) oppure SDK commerciale (licenza a pagamento) | Con GPL 2.0 il codice applicativo andrebbe pubblicato: inaccettabile se il prodotto è venduto (T-004) | 0007 | Prima di T-301 (F2) |
| D-2 | Significato di "funzionare su **sistemi diversi**": solo diversi CNC (coperto da plugin e profili) o anche **wizard su sistemi operativi diversi da Windows** (pannelli Linux, tablet)? | Nel secondo caso il wizard va fatto in Avalonia 12 invece di WPF | 0002 | Prima di T-212 |
| D-3 | **Database del catalogo**: PostgreSQL 18 nuovo nella DMZ oppure SQL Server già esistente in azienda (licenze e DBA) | Competenze IT/OT e costi; il cambio è economico solo prima di T-201 | 0008 | Prima di T-201 |
| D-4 | **PC operatore con Windows 10 Pro/Enterprise 22H2 o Windows 10 Enterprise LTSC 2021**: aggiornamento a una versione Windows 11 in supporto, a Windows 11 IoT Enterprise LTSC 2024 o a Windows 10 IoT Enterprise LTSC 2021 (supporto fino a gennaio 2032). **Opzione da decidere**: ammettere Windows 10 Enterprise LTSC 2021 dopo il 13/01/2027 solo con ESU attive per tutto il periodo d'uso e una data di uscita fissata (al più tardi la fine delle ESU acquistate, massimo gennaio 2030) | .NET 10 non supporta Windows 10 non LTSC; Windows 10 Enterprise LTSC 2021 esce dal supporto il 13/01/2027, fra circa un mese; costo di licenze, ESU o sostituzioni | 0003 | Prima del pilota (T-228), meglio prima di T-101 |
| D-5 | **Gateway**: Linux come scelta predefinita; Windows IoT Enterprise LTSC solo per driver proprietari esistenti solo per Windows (licenze Windows IoT e dei driver) | Impatta acquisto hardware (T-007) e licenze | 0003, 0004 | Con T-007 |
| D-6 | **Certificato di firma del codice** (Authenticode) per agente, wizard, plugin e MSI: CA pubblica (costo annuo, spesso con HSM) o PKI OT (accettato solo dove IT distribuisce la CA OT) | Necessario per caricare plugin firmati e per l'MSI | 0001, 0004 | Con T-012 |
| D-7 | Approvazione delle 9 ADR (o richiesta di modifiche) | Criterio di accettazione di T-011 | tutte | Prima di T-015 (G1) |
| D-8 | **API locale senza token**: accettare lo scostamento da T-004 §5.2 (autenticazione dell'utente chiamante tramite sistema operativo invece che della singola applicazione con token) | Ogni processo di un membro di `EasySoap Users` ha gli stessi permessi di lettura; le scritture restano legate al chiamante con nonce | 0009 | Prima di T-113 |
| D-9 | **Limite d'uso dei profili installati con CRL o elenco revoche scaduti**: accettare il valore che proporrà T-008 (rischio residuo di T-005 R-15) | Bilancia continuità produttiva e rischio di usare un profilo revocato non ancora noto | 0005 | Con T-008 |

## Ipotesi dichiarate (non inventate, da confermare)

- Edizioni Windows dei PC e presenza di TPM: ipotesi di T-002, sezione 5, da confermare con IT.
- Hardware del gateway (x64 o Arm64, TPM): deciso in T-007; le ADR valgono per entrambe le architetture.
- Il WSDL reale è document/literal: se usa rpc/encoded, MTOM o WS-Policy con SecureConversation serve una nuova ADR (rischio in 0006).
- Algoritmi e catena WS-Security definitivi: da confermare con lo spike T-106 (parte client subito, parte server quando il prodotto è noto).
- Valori iniziali (4 MiB, 10 s, 8 MiB pacchetto profilo, rapporto di compressione 100:1, tolleranza d'orologio WS-Security 300 s, profondità XML 64): proposte da fissare nei profili, in T-104/T-106 e in T-005/T-008. Nessuna tolleranza CRL oltre `nextUpdate` per i profili nuovi; il limite per i profili installati lo fissa T-008 (D-9).
- UsernameToken su HTTP in cella: ipotesi "mai", da decidere in T-106 (vincolo B-4).

## Effetti sulle altre task (da portare nei brief del PM)

- **T-012**: scheletro del repository secondo 0001 (`global.json` con SDK .NET 10, gestione centralizzata dei pacchetti, file di lock, CODEOWNERS con `specialista-sicurezza-ot` su `EasySoap.Xml`, `EasySoap.Profiles`, WS-Security), firma Authenticode, firma dei profili con chiave fuori repository; aggiornare il README radice (sezione struttura).
- **T-008**: profilo di certificato con EKU/OID "firma profili EasySoap" con durata propria (non 90 giorni); CRL pubblicata nella DMZ; TSA RFC 3161 o tempo di firma attestato; limite d'uso con CRL scaduta (D-9); firma dell'elenco dei profili revocati.
- **T-014**: simulatore SOAP sul WSDL di riferimento (CoreWCF 1.9 o ASP.NET Core) e server di riferimento con WS-Security completo; server OPC UA che offra anche politiche deboli per provare il rifiuto; MTConnect.NET come agente simulato.
- **T-102**: contratto in `contracts/plugin/` e `EasySoap.Plugin.Abstractions` con i vincoli di 0004.
- **T-106**: confermare o correggere la parte WS-Security di 0006.
- **T-111**: schema in `profiles/schema/` con i vincoli di 0005 (ambiente, divieto contratto sintetico in produzione, impronte per prodotto/versione del software intermedio, `controlFamily` = `control_id`).

## Revisione di sicurezza (10/12/2026)

Revisione di `specialista-sicurezza-ot`: esito **respinta**, 0 finding alti o critici, 6 medi, 17 bassi. Verifica di `qa-tester`: **verificata** con rilievi minori. Tutti i finding sono recepiti nelle ADR (stato invariato: `Proposto`) o assegnati come vincoli alle task.

### Finding medi

| ID | Finding (sintesi) | Dove è stato recepito |
| --- | --- | --- |
| M-1 | Validità della firma dei profili nel tempo | [0005](../../adr/0005-formato-e-firma-profili-macchina.md): campo `expiresAt` nel manifest; sezioni "Elenco firmato dei profili revocati" e "Due momenti di verifica" (validità piena all'installazione con marca temporale RFC 3161 della PKI OT o tempo di firma attestato; al caricamento solo integrità e revoca); Conseguenze: certificato "firma profili" con durata propria come requisito per T-008 |
| M-2 | Regola CRL non allineata a T-005 R-15 | 0005, controllo 3: profili nuovi bloccati a `nextUpdate` scaduto, nessuna tolleranza; profili installati in uso con allarme fino al limite fissato in T-008 e accettato da Davide (D-9); il valore "7 giorni" è stato tolto |
| M-3 | HTTP in chiaro troppo permissivo | [0006](../../adr/0006-stack-soap-client.md), "Trasporto": tre condizioni congiunte (ruolo `gateway`, endpoint nella Z-MAC della stessa cella con posizionamento A registrato nel catalogo come dato d'istanza, politica che lo consente); impossibile per costruzione nel ruolo `workstation`; vietato su C2, C4, C10 (T-005 `conduit.csv`, `regole-protocollo.md` §4) |
| M-4 | Certificato server autofirmato senza percorso unico | 0006, sezione "Certificato server autofirmato non sostituibile": impronta SHA-256 (certificato o SPKI) per istanza dal catalogo, approvata IT/OT, ricevuta su mTLS; confronto esatto; impronta cambiata = blocco + allarme; mai per OPC UA (ribadito in [0007](../../adr/0007-stack-opcua-e-mtconnect.md)) né per i servizi DMZ |
| M-5 | Edizioni Windows con supporto in scadenza | [0003](../../adr/0003-stack-agente-e-piattaforme.md), Contesto e tabella piattaforme: Windows 10 Enterprise LTSC 2021 esclusa (fine supporto 13/01/2027), ammissibile solo come opzione per Davide con ESU e data di uscita; Windows 10 IoT Enterprise LTSC 2021 mantenuta (fino al 2032); "versione Windows 11 in supporto" al posto di "24H2 o successive"; D-4 aggiornata |
| M-6 | Cache locale delle credenziali applicative non regolata | 0003, sezione "Credenziali applicative in cache su agente e gateway": mai in chiaro su disco, cifrate con chiave legata al TPM (DPAPI-NG o chiave sigillata), in memoria per il tempo minimo, cancellate alla revoca e alla dismissione; vincolo per T-101, T-204, T-219; richiamo in [0008](../../adr/0008-database-del-catalogo.md) |

### Finding bassi

| ID | Sintesi | Dove è stato recepito | Task vincolata |
| --- | --- | --- | --- |
| B-1 | Firma WS-Security nella risposta obbligatoria se dichiarata nel profilo; Timestamp con tolleranza | 0006, tabella Autenticazione, riga 2 | T-106, T-107 |
| B-2 | `SignedXml`: `GetIdElement` per `wsu:Id`, `SignatureDescription` ECDSA, solo exc-c14n, riferimenti esattamente Body+Timestamp, rifiuto di `wsse:Security` multipli | 0006, "Verifica delle firme XML nelle risposte" | T-106, T-107 |
| B-3 | `XmlSchemaSet` con resolver in memoria, niente `ProcessSchemaLocation`/`ProcessInlineSchema`, limiti sulla normalizzazione del WSDL, difesa da `maxOccurs` enormi | 0006, "Ambito del motore", punto "Compilazione degli schemi" | T-104, T-105, T-108 |
| B-4 | Regola unica su UsernameToken su HTTP in cella (nota su PasswordDigest) | 0006, paragrafo "UsernameToken su HTTP in cella" (ipotesi: mai) | **T-106** decide |
| B-5 | Suite TLS su Windows via SChannel con hardening MSI/GPO, solo AEAD+PFS | 0006, "Trasporto", punto "Suite TLS"; Conseguenze | T-221, T-105 |
| B-6 | ZIP: nomi duplicati, coerenza directory centrale/intestazioni, limiti sui byte decompressi, solo Stored/Deflate, rapporto di compressione, hash sugli stessi byte parsati | 0005, controllo 1 | T-111, `EasySoap.Profiles` (task di implementazione del caricatore profili) |
| B-7 | Host sintetico case-insensitive, `*.example.invalid`, punto finale, IDN | 0005, controllo 8 | T-111, T-105, T-201 |
| B-8 | Modalità produzione/test fissata dall'MSI, radici di test assenti in produzione, cambio in audit | 0005, "Modalità produzione / test dell'agente" | T-221, T-219, T-012 |
| B-9 | Revoca che scavalca l'anti-rollback firmata dalla catena firma profili, legata a `profileId` e versione | 0005, controllo 7 ed "Elenco firmato dei profili revocati" | T-202, T-111, T-008 |
| B-10 | CMS: catena costruita a mano, mai `CheckSignature(false)`, un solo `SignerInfo`, attributi firmati obbligatori | 0005, controllo 2 | Caricatore profili (`EasySoap.Profiles`), T-012 (firma) |
| B-11 | Elenco di fiducia OPC UA solo nel catalogo per istanza; `RejectSHA1`, `MinimumCertificateKeySize` ≥ 2048, `RejectUnknownRevocationStatus`, endpoint dal profilo, controllo `ApplicationUri`/host | 0007, configurazione obbligatoria del plugin | T-301, T-201 |
| B-12 | OPC UA anonimo solo via gateway (C3) con profilo esplicito e approvazione IT/OT | 0007, punto "Token utente" | T-301, T-202 |
| B-13 | Chiave applicazione OPC UA in PFX accettabile a SL-C 2 con ACL + DPAPI, distinta da mTLS, cancellata alla dismissione | 0007, punto "Certificato applicazione" | T-301, T-103 |
| B-14 | API locale: conferma di presenza legata a operazione e chiamante (nonce), PID del server via SCM, `FILE_FLAG_FIRST_PIPE_INSTANCE`, `SO_PEERCRED` su Linux, scostamento da T-004 §5.2 documentato | [0009](../../adr/0009-modalita-api-locale.md), Decisione; D-8 | T-113, T-215 |
| B-15 | Audit ancorato fuori dal DB (SIEM o firma periodica), minimizzazione dei dati personali (T-004 A-09/A-10), trasporto API catalogo TLS 1.2+/mTLS/MFA console | 0008, Decisione e Conseguenze | T-223, T-201, T-203, T-228 |
| B-16 | Verifica Authenticode esplicita dei plugin con editore fissato su Windows, manifest firmato su Linux, anche `DriverHost` | [0004](../../adr/0004-architettura-plugin-e-modello-dati.md), "Caricamento e integrità"; Conseguenze | T-012, T-101, T-304 |
| B-17 | Hardening systemd aggiuntivo (non `MemoryDenyWriteExecute`), ACL sulla chiave TPM | 0003, "Esecuzione e privilegi" | T-219, T-101, T-012 |

### Rilievi di `qa-tester`

| Rilievo | Dove è stato recepito |
| --- | --- |
| `docs/tasks/T-002/README.md` citava `1.0.1-synthetic` come versione corrente | Aggiornato a `1.0.2-synthetic` (stato, criteri, descrizione dei file, cronologia delle versioni, numero di esempi verificati: 53 non validi, 12 casi limite); la `1.0.1` resta citata come versione accettata da Davide |
| `docs/tasks/T-002/README.md` indicava il percorso provvisorio `allegati/wsdl/` per il WSDL reale | Sostituito con `contracts/wsdl/<fornitore>-<prodotto>-<versione>/` come in [0001](../../adr/0001-struttura-repository-e-convenzioni.md) |
| CODEOWNERS con nomi di agenti | 0001, Conseguenze: T-012 mappa i ruoli su utenti o team reali, con protezione dei rami; mappatura confermata da Davide |

### Correzione aggiuntiva

- 0005: il pacchetto profilo dichiarava "nomi piatti, senza cartelle" ma elencava `wsdl/*.wsdl`; ora i contratti hanno nomi piatti (`*.wsdl`, `*.xsd`), coerenti con il controllo 1 che vieta `/`.

## Vincoli per le task (dalla revisione di sicurezza)

| Task | Vincoli |
| --- | --- |
| T-008 | Certificato "firma profili" con durata propria; TSA RFC 3161 o tempo di firma attestato; limite d'uso con CRL scaduta da far accettare a Davide (D-9); firma dell'elenco dei profili revocati (M-1, M-2, B-9) |
| T-012 | Firma Authenticode e manifest firmato dei plugin per Linux (B-16); pacchetti di test separati senza radici di test nei pacchetti di produzione (B-8); `systemd-analyze security` in CI (B-17); CODEOWNERS su persone reali |
| T-101 | Cache credenziali cifrata legata al TPM (M-6); ACL sulla chiave TPM (B-17); verifica esplicita dei plugin prima del caricamento (B-16) |
| T-104, T-105, T-108 | Resolver in memoria, niente `ProcessSchemaLocation`/`ProcessInlineSchema`, limiti di normalizzazione e su `maxOccurs` (B-3); regola HTTP per ruolo (M-3); host sintetico normalizzato (B-7); verifica della suite TLS negoziata (B-5) |
| T-106 | Firma della risposta e tolleranza del Timestamp (B-1); vincoli `SignedXml` (B-2); **decisione** su UsernameToken su HTTP in cella (B-4) |
| T-107 | Implementazione dei vincoli B-1, B-2 e del pinning per istanza (M-4) |
| T-111 | `expiresAt`, formato dell'elenco dei profili revocati, regole ZIP e host sintetico nello schema e nella documentazione (M-1, B-6, B-7, B-9) |
| T-113, T-215 | Nonce di conferma legato a operazione e chiamante, verifica PID server via SCM, `FIRST_PIPE_INSTANCE`, `SO_PEERCRED` (B-14) |
| T-201, T-202, T-203 | Dati d'istanza di sicurezza (posizionamento A/B, impronta del certificato autofirmato, elenco di fiducia OPC UA, `ApplicationUri`) con approvazione IT/OT (M-3, M-4, B-11, B-12); elenco firmato dei profili revocati (B-9); mTLS per agenti e MFA per la console (B-15) |
| T-204 | Consegna delle credenziali e durata della cache (M-6) |
| T-219 | Cache credenziali legata al TPM (M-6); hardening systemd aggiuntivo e ACL TPM (B-17); modalità produzione/test fissata dal pacchetto (B-8) |
| T-220 | Verifica che gli endpoint HTTP siano nella rete di cella del gateway (M-3) |
| T-221 | Hardening SChannel (B-5); modalità produzione/test fissata dall'MSI (B-8); rifiuto dell'installazione su edizioni Windows non ammesse (M-5) |
| T-223 | Ancoraggio dell'audit fuori dal DB, minimizzazione dei dati personali (B-15); allarmi di impronta cambiata e di CRL scaduta (M-2, M-4) |
| T-301 | Impostazioni OPC UA obbligatorie, elenco di fiducia per istanza, anonimo solo via gateway, chiave PFX alle condizioni di 0007 (B-11, B-12, B-13) |
| T-304 | Verifica esplicita di `DriverHost` e librerie native (B-16) |

## Note di metodo

- Nessun codice di prodotto, nessun accesso a sistemi reali. Non modificati: `data/`, `.claude/`, `tools/piano.py`, `graphify-out/`.
- Fonti web consultate il 10/12/2026; dove due fonti ufficiali si contraddicono (licenza OPC UA; supporto Debian 12 per .NET 10, indicato come supportato da Microsoft Learn ma non dalla matrice JSON dei sistemi supportati) la contraddizione è riportata e la scelta evita il caso dubbio (Debian 13 invece di Debian 12).
