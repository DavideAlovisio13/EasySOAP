# 0009 – Modalità dell'API locale

| Campo | Valore |
| --- | --- |
| Stato | **Proposto** |
| Data | 2026-12-10 |
| Autore | `architetto-software` (T-011) |
| Decisore | Davide |
| ADR collegate | 0002 (wizard), 0003 (agente), 0004 (modello dati) |

## Contesto

La specifica lascia aperta la scelta: le applicazioni del PC leggono il modello dati comune tramite un'API locale "REST su localhost con token, o named pipe", mai parlando con il CNC. La stessa API serve al wizard (ADR 0002) per pilotare l'agente. Vincoli: RNF-02 (operatore senza amministratore), RNF-03 (nessuna modifica di rete, nessuna regola firewall), nessuna credenziale mostrata o scritta su file leggibili dall'utente, permessi minimi per profilo d'uso, scritture con conferma di presenza. Sul gateway Linux l'API serve solo a strumenti locali di diagnostica.

## Opzioni considerate

| Opzione | Pro | Contro |
| --- | --- | --- |
| A. REST su `127.0.0.1` con token | Semplice da usare da qualunque linguaggio | Porta TCP: qualunque processo locale di qualunque utente può connettersi; il token va distribuito e protetto su disco; conflitti di porta; nessuna identità del chiamante dal sistema operativo |
| B. **HTTP/JSON (REST) su named pipe** (Windows) e **socket Unix** (Linux), con Kestrel | Nessuna porta TCP, nessuna regola firewall; accesso controllato da **ACL del sistema operativo**; identità Windows del chiamante disponibile al server; nessun token da conservare; Kestrel supporta named pipe da .NET 8 e socket Unix | Client devono usare un trasporto non TCP (supportato da `HttpClient` con `SocketsHttpHandler.ConnectCallback`); attenzione all'occupazione del nome della pipe da parte di processi malevoli |
| C. gRPC su named pipe | Contratti tipizzati, streaming | Strumenti meno accessibili per applicazioni di terzi; protobuf in più nello SBOM |

## Decisione

**Opzione B: API REST/JSON servita da Kestrel su named pipe in Windows e su socket Unix in Linux.** Nessun listener TCP.

- Nome della pipe: `\\.\pipe\EasySoap.Agent.v1` (versione nel nome per evoluzioni incompatibili); socket Linux: `/run/easysoap/agent.sock` con permessi `0660` e gruppo dedicato.
- **ACL della pipe** (Windows): account di servizio dell'agente con `ReadWrite | CreateNewInstance`; gruppo locale `EasySoap Users` (creato dall'MSI e popolato da IT via GPO) con solo `ReadWrite`. Nessun gruppo ampio (`Users`, `Domain Users`, `Everyone`). Le regole si costruiscono con SID, non con nomi localizzati.
- **Autorizzazione per chiamante**: l'agente legge l'identità Windows del client dalla connessione e applica i permessi del profilo d'uso: lettura per i membri di `EasySoap Users`; operazioni di scrittura (invio programmi) solo con conferma di presenza fisica in corso (T-215) e registrate nell'audit con l'utente. Su Linux l'identità del chiamante si legge con `SO_PEERCRED` (uid, gid, pid) sul socket.
- **Conferma di presenza legata a operazione e chiamante**: l'agente emette un **nonce** monouso, a scadenza breve, legato all'hash dell'operazione richiesta (entità, CNC, contenuto), all'identità del chiamante (SID o uid) e alla connessione; la conferma (T-215) restituisce quel nonce e vale solo per quell'operazione e quel chiamante. Un'altra applicazione dello stesso utente non può riusarla.
- **Autenticità del server** (difesa dall'occupazione del nome): il servizio crea la pipe all'avvio con `FILE_FLAG_FIRST_PIPE_INSTANCE` (`PipeOptions.FirstPipeInstance`), così l'avvio fallisce se un altro processo ha già creato il nome (il listener named pipe di Kestrel imposta già il flag sulla prima istanza; T-113 lo verifica con un test e non sostituisce `CreateNamedPipeServerStream` senza mantenerlo); se l'avvio fallisce per nome occupato, allarme e nessun ripiego su un altro nome. Il client (wizard, librerie), prima di inviare dati, ottiene l'ID del processo server (`GetNamedPipeServerProcessId`) e lo confronta con l'ID del processo del servizio `EasySoapAgent` letto dal **Service Control Manager** (`QueryServiceStatusEx`); su Linux confronta `SO_PEERCRED` del server con l'uid dell'utente `easysoap`. Nessun client concede `CreateNewInstance`.
- **Scostamento da T-004 §5.2**: T-004 indica per l'API locale "CR 1.2 autenticazione delle applicazioni chiamanti (token)". Questa ADR **non usa token**: autentica l'**utente** del processo chiamante tramite il sistema operativo (ACL e identità della connessione), non la singola applicazione. È una scelta voluta (nessun segreto su disco da proteggere), ma significa che ogni processo dell'utente membro di `EasySoap Users` ha gli stessi permessi di lettura; le scritture restano protette dalla conferma di presenza legata al chiamante. Lo scostamento va valutato da `specialista-sicurezza-ot` e accettato da Davide; T-004 andrebbe allineata.
- Contratto descritto in OpenAPI in `contracts/local-api/` (T-113); DTO condivisi in `EasySoap.LocalApi.Contracts` (ADR 0001). Versionamento nel percorso (`/v1/...`).
- L'API non restituisce mai credenziali, chiavi o certificati privati; i testi provenienti dal CNC sono già filtrati (ADR 0006).
- Limiti: dimensione delle richieste, numero di connessioni contemporanee e frequenza per chiamante, per proteggere l'agente e quindi il CNC (FR7).

## Conseguenze

- Applicazioni di terzi sul PC devono usare un client HTTP su named pipe: T-113 pubblica un esempio C# e uno per un secondo linguaggio di uso comune in reparto (da indicare a T-113).
- L'MSI (T-221) crea il gruppo `EasySoap Users`; IT decide chi ne fa parte (input per la checklist di installazione).
- Nessun impatto sul firewall del PC (RNF-03) e nessun segreto su disco per l'API.
- La verifica dell'identità del server pipe, il nonce di conferma e la lettura di `SO_PEERCRED` sono codice di sicurezza: revisione di `specialista-sicurezza-ot` in T-113 e T-215.
- T-113 documenta nel contratto OpenAPI il flusso nonce → conferma → operazione.

## Fonti

- Microsoft Learn, "Inter-process communication with gRPC and Named pipes" (Kestrel su named pipe da .NET 8, `PipeSecurity`, rischio di `CreateNewInstance`, `CurrentUserOnly`, SID invece di nomi): https://learn.microsoft.com/en-us/aspnet/core/grpc/interprocess-namedpipes
- Sorgente di Kestrel, `NamedPipeConnectionListener` (`PipeOptions.FirstPipeInstance` sulla prima istanza, `PipeSecurity`, `CurrentUserOnly`): https://source.dot.net/Microsoft.AspNetCore.Server.Kestrel.Transport.NamedPipes/Internal/NamedPipeConnectionListener.cs.html
- `docs/tasks/T-004/analisi-sicurezza.md` §5.2 (API locale, CR 1.2 con token).
- Microsoft Learn, `KestrelServerOptions.ListenNamedPipe`: https://learn.microsoft.com/en-us/dotnet/api/microsoft.aspnetcore.server.kestrel.core.kestrelserveroptions.listennamedpipe
- `docs/specifica-tecnica.md`, "Modello dati comune", RNF-02, RNF-03, "Autorizzazione e audit".
