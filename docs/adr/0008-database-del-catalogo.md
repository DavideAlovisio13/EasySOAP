# 0008 – Database del catalogo

| Campo | Valore |
| --- | --- |
| Stato | **Proposto** |
| Data | 2026-12-10 |
| Autore | `architetto-software` (T-011) |
| Decisore | Davide |
| ADR collegate | 0003 (linguaggio), 0005 (pacchetti profilo firmati) |

## Contesto

Il catalogo, nella DMZ industriale, è la fonte di verità per CNC, endpoint, profili, politiche, approvazioni e stato delle connessioni (specifica, "Architettura" e "Scoperta": "Catalogo per prima cosa"). Requisiti che incidono sul database:

- RF-09: approvazione e revoca IT/OT; ogni connessione nuova è "in attesa".
- Registro di audit (RNF-08: conservazione almeno 12 mesi; invio a SIEM) e stato delle connessioni, scadenza dei certificati.
- Pacchetti profilo **firmati** da conservare come byte immutabili (ADR 0005).
- Le **credenziali non stanno nel catalogo**: sono nel vault (T-010); il catalogo conserva solo riferimenti.
- Funzionamento senza Internet; carico modesto (decine–centinaia di PC e CNC per stabilimento), ma concorrenza reale (agenti, console IT/OT) e necessità di backup e alta affidabilità ragionevole.
- Stack del backend allineato al resto: C#/.NET 10 (ADR 0003).

## Opzioni considerate

| Opzione | Pro | Contro |
| --- | --- | --- |
| A. **PostgreSQL 18** | Open source (licenza PostgreSQL), nessun costo di licenza; supporto della versione fino al 14/11/2030; transazioni, vincoli, `jsonb` per parti semi-strutturate; ruoli e Row-Level Security; Npgsql + EF Core 10 maturi; gira su Linux nella DMZ | Serve competenza di amministrazione PostgreSQL in IT/OT |
| B. Microsoft SQL Server | Spesso già presente in azienda con DBA; ottimo supporto .NET | Licenze (per core) e costi; legato a Windows o a container specifici; edizione Express con limiti |
| C. SQLite | Nessun server, semplice | Concorrenza in scrittura limitata, nessun controllo accessi per ruolo, backup e alta affidabilità da inventare: adatto all'agente, non al catalogo centrale |
| D. Database documentale (MongoDB) | Schema flessibile per i profili | Licenza SSPL per le versioni recenti del server; vincoli relazionali (approvazioni, revoche, unicità) più deboli; competenze meno diffuse in OT |

## Decisione

**Opzione A: PostgreSQL 18** come database del catalogo, con backend `EasySoap.Catalog.Api` in **ASP.NET Core 10** ed **EF Core 10** con provider Npgsql.

Regole di modellazione (dettaglio in T-201):

- Modello **relazionale** per entità con vincoli e storia: celle/zone, CNC (istanze), assegnazioni a cella, PC/agenti (con impronta del certificato), connessioni, approvazioni e revoche, politiche.
- Pacchetti profilo memorizzati come **`bytea` immutabili** con impronta SHA-256 e metadati estratti (`profileId`, `profileVersion`, `environment`); eventuale copia `jsonb` solo per ricerca, mai usata per ridistribuire (la firma vale sui byte originali).
- Impronte WSDL approvate in tabella dedicata legata a profilo, `gatewayProduct`, `gatewayVersion` e firmware; vincolo che impedisce di approvare impronte di contratti sintetici per profili `production` (ADR 0005, controllo 8).
- **Audit append-only**: tabella con soli `INSERT` concessi al ruolo applicativo (niente `UPDATE`/`DELETE`), catena di hash tra righe per evidenza di manomissione, partizionamento mensile, conservazione ≥ 12 mesi; inoltro a syslog/SIEM (T-223).
- **Ancoraggio dell'audit fuori dal database**: la catena di hash da sola non resiste a chi controlla il database (può riscriverla tutta). La testa della catena è ancorata fuori: inoltro quasi in tempo reale al SIEM aziendale **e/o** punto di controllo periodico (valore iniziale: ogni ora) con l'hash dell'ultima riga **firmato** con una chiave del catalogo non accessibile al ruolo del database e conservato fuori dal DB. T-223 sceglie con IT/OT.
- **Minimizzazione dei dati personali** (T-004 A-09, A-10): nell'audit si registrano postazione, agente e profilo d'uso; l'identità dell'operatore solo dove serve (conferma di presenza, scritture); campi e conservazione definiti con DPO e HR prima del pilota (T-223, T-228).
- Ruoli distinti: migrazioni (solo in rilascio), applicazione (minimo necessario), sola lettura per report; connessione al database solo da backend, con TLS 1.2+ e autenticazione SCRAM o certificato.
- **Trasporto dell'API del catalogo**: solo TLS 1.2+ con certificato server PKI OT; agenti e gateway autenticati con **mTLS** (certificato EST, C1/C5); console IT/OT (C7) con autenticazione degli amministratori a più fattori (**MFA**) e ruoli distinti per approvazione e amministrazione.
- Nessuna credenziale CNC nel database: solo riferimenti al vault (T-010, T-204).
- Backup cifrati con prova di ripristino periodica; replica in standby se IT/OT lo richiede (decisione in T-201 con IT/OT).

**Stato locale dell'agente**: nessun motore di database sul PC. Connessioni salvate, profili verificati e stato di riconnessione sono file in `%ProgramData%\EasySoap\` (`/var/lib/easysoap/` sul gateway) con ACL del solo servizio e scrittura atomica; i pacchetti profilo restano nella forma firmata e sono riverificati al caricamento.

## Conseguenze

- IT/OT deve fornire o accettare un'istanza PostgreSQL nella DMZ industriale (VM Linux): competenze di amministrazione da confermare (domanda D-3). Se l'azienda ha già SQL Server gestito da un DBA, l'opzione B resta praticabile: EF Core riduce il costo del cambio, ma `jsonb`, Row-Level Security e alcune migrazioni andrebbero riviste; il cambio va deciso **prima** di T-201.
- PostgreSQL 18 è supportato fino a novembre 2030, oltre la fine di .NET 10: nessuna migrazione di database forzata nel ciclo di vita v1.
- La console web IT/OT (T-203) userà lo stesso backend; il suo stack UI richiede una ADR propria (proposta come nuova task).
- T-201 progetta lo schema; T-202 approvazioni e revoche (incluso l'elenco firmato dei profili revocati, ADR 0005); T-223 l'inoltro e l'ancoraggio dell'audit; T-201/T-203 il trasporto mTLS e l'MFA della console.
- Il catalogo conserva per istanza dati che diventano di sicurezza: ruolo e posizionamento A/B del software intermedio, impronta del certificato autofirmato (ADR 0006), elenco di fiducia OPC UA e `ApplicationUri` (ADR 0007), tutti modificabili solo con approvazione IT/OT registrata nell'audit.
- Le credenziali consegnate dal vault e conservate in cache su agente e gateway seguono ADR 0003 ("Credenziali applicative in cache").

## Fonti

- PostgreSQL, Versioning Policy (18: rilascio 25/09/2025, fine supporto 14/11/2030; 19 rilasciata il 19/11/2026): https://www.postgresql.org/support/versioning
- Microsoft, criteri di supporto .NET (.NET 10 LTS fino a 11/2028): https://dotnet.microsoft.com/platform/support/policy/dotnet-core
- `docs/specifica-tecnica.md`, "Architettura dei componenti", "Autorizzazione e audit", RF-09, RNF-08.
