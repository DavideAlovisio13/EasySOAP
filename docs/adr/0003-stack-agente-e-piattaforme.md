# 0003 – Stack dell'agente e piattaforme supportate

| Campo | Valore |
| --- | --- |
| Stato | **Proposto** |
| Data | 2026-12-10 |
| Autore | `architetto-software` (T-011) |
| Decisore | Davide |
| ADR collegate | 0001, 0002, 0004 (plugin), 0009 (API locale); T-007 (hardware gateway) |

## Contesto

L'agente è il componente che esegue scoperta, scelta del protocollo, gestione certificati (EST, chiave nel TPM), riconnessione e API locale (specifica, "Architettura dei componenti"). Gira:

- sul **PC operatore Windows** come servizio con utente dedicato a privilegi minimi (specifica, "Distribuzione");
- sul **gateway di cella**, che la specifica indica come "mini PC industriale o appliance" con "pacchetto Linux per i gateway", dove ospita anche i driver proprietari e i convertitori seriali.

Vincoli: RNF-02 (nessun amministratore per l'operatore), RNF-03 (nessuna modifica di rete), RNF-07 (nessun Internet: runtime incluso nel pacchetto), chiavi non esportabili nel TPM o nell'archivio protetto del sistema, aggiornamenti firmati con rollback, IEC 62443-4-2 per i componenti.

Ipotesi T-002 (sezione 5, da confermare con IT): PC con Windows 10/11 64 bit Pro, Enterprise o IoT Enterprise LTSC, TPM 2.0, nel dominio.

Stato del runtime (fonti sotto): .NET 8 e .NET 9 fuori supporto dal 10/11/2026; **.NET 10 LTS fino a novembre 2028**. Il runtime .NET 10 supporta le versioni di Windows 11 in supporto, **Windows 10 solo nelle edizioni LTSC/IoT LTSC** (21H2, 1809, 1607), Windows Server 2016–2025, **Debian 13**, **Ubuntu 22.04/24.04/26.04**, su x64 e Arm64.

Stato del sistema operativo (fonti sotto, verificate il 10/12/2026): **Windows 10 Enterprise LTSC 2021** esce dal supporto il **13/01/2027** (poi solo ESU a pagamento, anno per anno, al massimo fino a gennaio 2030); **Windows 10 IoT Enterprise LTSC 2021** è supportata fino a **gennaio 2032**. Il supporto del runtime non basta: un sistema operativo senza aggiornamenti di sicurezza non è accettabile a SL 2 (FR3, gestione delle patch).

## Opzioni considerate

| Opzione | Pro | Contro |
| --- | --- | --- |
| A. **.NET 10 Worker Service** (C#), servizio Windows e unità systemd dallo stesso codice | LTS; `Microsoft.Extensions.Hosting.WindowsServices` e `.Systemd` ufficiali; stessa base di wizard e catalogo; librerie mature per TLS, X.509, CNG/TPM, XML sicuro, OPC UA (ADR 0007); distribuzione self-contained offline; Linux e Windows, x64 e Arm64 | Runtime grande (decine di MB) se self-contained; ciclo LTS di 3 anni da seguire |
| B. Go | Binario unico piccolo, ottimo su Linux | Nessuno stack OPC UA sicuro maturo quanto quello .NET; WS-Security e firma XML da scrivere; TPM su Windows meno integrato; secondo linguaggio rispetto al wizard |
| C. Java (Apache CXF/WSS4J) | WS-Security completo e maturo | JVM da distribuire e aggiornare; integrazione TPM/CNG su Windows debole; secondo linguaggio |
| D. C++ / Rust | Prestazioni, footprint | Costo di sviluppo e di verifica molto più alto per XML/SOAP/OPC UA; superficie di errori di memoria (C++) |
| E. .NET Framework 4.8 (per avere WCF completo) | WCF con message security completo | Solo Windows, nessun gateway Linux; framework in sola manutenzione; non risolve UsernameToken digest (ADR 0006) |

## Decisione

**Opzione A: agente in C# su .NET 10 LTS, Worker Service**, un solo codice per PC e gateway con ruolo configurato dall'installazione (`role: workstation | gateway`).

### Piattaforme supportate (v1)

| Ruolo | Sistema operativo | Architettura | Note |
| --- | --- | --- | --- |
| PC operatore | Windows 11 Pro/Enterprise/IoT Enterprise in una **versione Windows 11 in supporto** (da Microsoft e dal runtime .NET 10); Windows 11 IoT Enterprise LTSC 2024; Windows 10 IoT Enterprise LTSC 2021 (supporto fino a gennaio 2032) | x64 (Arm64 solo se richiesto) | **Esclusi**: Windows 10 Pro/Enterprise non LTSC (22H2), non supportato da .NET 10 né aggiornato da Microsoft senza ESU; **Windows 10 Enterprise LTSC 2021**, fuori supporto dal 13/01/2027. Quest'ultima è ammissibile solo come eccezione decisa da Davide (D-4), con ESU attive per tutto il periodo d'uso e una data di uscita pianificata, entro la fine delle ESU acquistate |
| Gateway di cella | **Linux: Debian 13 o Ubuntu 24.04 LTS** (preferito), immagine minimale con systemd | x64 o Arm64 (dipende da T-007) | Agente in ruolo `gateway` + `EasySoap.DriverHost` |
| Gateway di cella, eccezione | Windows 10/11 IoT Enterprise LTSC | x64 | Solo se un driver proprietario necessario esiste **solo per Windows** (es. librerie Windows del costruttore): da decidere in T-007/T-304 per singolo driver |

### Esecuzione e privilegi

- **Windows**: servizio installato dall'MSI con **account di servizio virtuale** `NT SERVICE\EasySoapAgent` (nessuna password da gestire, nessun diritto di amministratore), cartelle dati in `%ProgramData%\EasySoap\` con ACL ristrette al servizio. Il wizard non condivide il processo.
- **Linux**: unità systemd con utente di sistema dedicato `easysoap`, `NoNewPrivileges=yes`, `ProtectSystem=strict`, `PrivateTmp=yes`, capacità Linux vuote, rete limitata alle interfacce di cella (dettaglio in T-219).
- **Self-contained** (runtime incluso): nessun download a installazione o avvio (RNF-07); aggiornamento del runtime insieme all'agente (T-222). Native AOT **non** si usa per l'agente: è incompatibile con il caricamento dei plugin e con parti delle librerie OPC UA e XML; si valuta ReadyToRun per il tempo di avvio.
- **Chiave privata**: Windows → provider CNG "Microsoft Platform Crypto Provider" (TPM 2.0), chiave non esportabile; senza TPM, archivio protetto del sistema con chiave non esportabile (da valutare con `specialista-sicurezza-ot` in T-103). Linux → TPM 2.0 tramite PKCS#11 o provider OpenSSL tpm2, scelta in T-103/T-219 secondo l'hardware T-007.
- **Rete**: l'agente non modifica mai configurazione di rete; il client HTTP **non usa il proxy di sistema** (il PC non deve uscire verso la rete uffici) e si collega solo a endpoint dei profili approvati.
- **Log**: `Microsoft.Extensions.Logging` con sink locale a rotazione e inoltro syslog/SIEM (T-223); filtri che impediscono credenziali e contenuti dei part-program nei log.
- **Hardening systemd aggiuntivo** (Linux, oltre a quanto sopra; dettaglio in T-219): `RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6` (più `AF_NETLINK` solo se serve), `SystemCallFilter=@system-service` con `SystemCallArchitectures=native`, `ProtectHome=yes`, `ProtectKernelTunables=yes`, `ProtectKernelModules=yes`, `ProtectKernelLogs=yes`, `ProtectControlGroups=yes`, `ProtectClock=yes`, `RestrictNamespaces=yes`, `RestrictSUIDSGID=yes`, `LockPersonality=yes`, `PrivateDevices=yes` con `DeviceAllow=/dev/tpmrm0 rw`. **Non** si usa `MemoryDenyWriteExecute=yes`: è incompatibile con il compilatore JIT di .NET. `systemd-analyze security` va eseguito in CI (T-012) sull'unità finale.
- **ACL sulla chiave nel TPM**: Windows → chiave CNG con descrittore di sicurezza che concede l'uso solo al SID del servizio `NT SERVICE\EasySoapAgent` (e a SYSTEM); Linux → accesso a `/dev/tpmrm0` solo al gruppo `tss` di cui fa parte l'utente `easysoap`, file di contesto o handle della chiave con permessi `0600` dell'utente `easysoap`, eventuale PIN/autorizzazione della chiave fuori dai file leggibili da altri.

### Credenziali applicative in cache su agente e gateway (vincolo per T-101, T-204, T-219)

Le credenziali applicative per macchina (password UsernameToken, utenti OPC UA, ecc.) arrivano dal vault (T-010, T-204) su canale mTLS. Se l'agente o il gateway ne conservano una copia per riconnettersi senza la DMZ (R-15):

- **mai in chiaro su disco**, né in file di configurazione, log, dump o pacchetti diagnostici;
- **cifrate con una chiave legata al TPM**: Windows → DPAPI-NG (`NCryptProtectSecret`) con descrittore legato a un certificato la cui chiave è nel TPM (Microsoft Platform Crypto Provider), oppure cifratura AES-256-GCM con chiave dati avvolta da una chiave TPM non esportabile; Linux → oggetto sigillato nel TPM 2.0 (tpm2-tss) con politica legata alla macchina. Scelta del meccanismo in T-101/T-219 con revisione di `specialista-sicurezza-ot`. DPAPI classico legato al solo account di servizio **non** basta: la copia del disco non deve bastare a decifrare;
- file della cache con ACL del solo servizio (`%ProgramData%\EasySoap\` / `/var/lib/easysoap/`);
- in memoria per il **tempo minimo** necessario all'autenticazione (buffer azzerati dopo l'uso, nessuna `string` .NET per la password dove evitabile), mai passate ai plugin come testo (handle opachi, ADR 0004);
- durata della cache limitata (valore fissato in T-204 con IT/OT) e **cancellazione** alla revoca della connessione, alla dismissione del PC o del gateway (cancellazione della chiave nel TPM e dei file, T-101/T-219, IEC 62443-3-3 SR 4.2, persistenza delle informazioni).

## Conseguenze

- IT deve confermare che i PC del pilota rientrino nelle edizioni della tabella: i PC con Windows 10 Pro/Enterprise 22H2 o con Windows 10 Enterprise LTSC 2021 vanno aggiornati a una versione Windows 11 in supporto, a Windows 11 IoT Enterprise LTSC 2024 o a Windows 10 IoT Enterprise LTSC 2021 (costo, domanda D-4 nel README di T-011). L'eccezione Windows 10 Enterprise LTSC 2021 con ESU è una scelta di Davide, con data di uscita.
- L'installer (T-221) e il wizard verificano edizione e versione del sistema operativo e rifiutano l'installazione su sistemi non elencati, con un messaggio per IT (non per l'operatore).
- La cache delle credenziali (sezione sopra) è un vincolo per T-101 (agente su PC), T-204 (consegna dal vault e durata della cache) e T-219 (gateway); è codice di sicurezza con revisione di `specialista-sicurezza-ot`.
- Il gateway Linux è la scelta predefinita per T-007 e T-219; i driver solo-Windows richiedono un gateway Windows IoT o un host separato: impatto su costo e licenze da valutare driver per driver.
- Fine supporto .NET 10 a novembre 2028: la migrazione alla LTS successiva (.NET 12, prevista a novembre 2027 secondo la cadenza annuale) va pianificata nel 2028.
- T-101 implementa l'host con queste impostazioni; T-221 crea l'account virtuale e le ACL; T-219 crea l'unità systemd.
- Un solo codice per due sistemi operativi richiede test CI su entrambi (T-012) e astrazioni per TPM, archivio certificati e trasporto dell'API locale (named pipe / socket Unix, ADR 0009).

## Fonti

- Microsoft, fine supporto .NET 8 e 9 il 10/11/2026; .NET 10 LTS fino a 11/2028: https://devblogs.microsoft.com/dotnet/dotnet-8-9-end-of-support/
- Microsoft, criteri di supporto .NET: https://dotnet.microsoft.com/platform/support/policy/dotnet-core
- Microsoft Learn, ciclo di vita di Windows 10 Enterprise LTSC 2021 (fine supporto 13/01/2027; ESU anni 1–3 fino a 01/2030): https://learn.microsoft.com/en-us/lifecycle/products/windows-10-enterprise-ltsc-2021
- Microsoft Learn, ciclo di vita di Windows 10 IoT Enterprise LTSC 2021 (supporto esteso fino al 14/01/2032 ora del Pacifico): https://learn.microsoft.com/en-us/lifecycle/products/windows-10-iot-enterprise-ltsc-2021
- Matrice dei sistemi operativi supportati da .NET 10 (Windows 10 solo LTSC/IoT LTSC; Debian 13; Ubuntu 22.04/24.04/26.04; x64/Arm64): https://builds.dotnet.microsoft.com/dotnet/release-metadata/10.0/supported-os.json
- Microsoft Learn, installazione .NET su Debian: https://learn.microsoft.com/dotnet/core/install/linux-debian
- Canonical, ".NET 10 is now available on Ubuntu 24.04 LTS": https://discourse.ubuntu.com/t/net-10-is-now-available-on-ubuntu-24-04-lts/73896
- `docs/specifica-tecnica.md`, "Architettura dei componenti", "Identità e certificati", "Distribuzione"; `docs/tasks/T-002/README.md`, sezione 5.
