# 0007 – Stack OPC UA e MTConnect

| Campo | Valore |
| --- | --- |
| Stato | **Proposto** (la libreria OPC UA richiede verifica della licenza, decisione D-1) |
| Data | 2026-12-10 |
| Autore | `architetto-software` (T-011) |
| Decisore | Davide |
| ADR collegate | 0003, 0004, 0005, 0006 (livello XML sicuro condiviso) |

## Contesto

Davide (10/12/2026) ha anticipato i plugin OPC UA (T-301) e MTConnect (T-302) in F2. Dal database (T-002): OPC UA in 9 famiglie su 14, l'unico protocollo con cifratura e autenticazione documentate (SINUMERIK 840D sl/828D e ONE, HEIDENHAIN con SignAndEncrypt obbligatorio, NUM); MTConnect in 7 famiglie, **senza sicurezza nativa** (solo lettura, via gateway).

Requisiti di sicurezza (specifica e T-002, conclusione 8):

- OPC UA: SecurityMode **SignAndEncrypt**, policy **Basic256Sha256 o superiore**, certificati applicazione dalla PKI OT; rifiuto di `None`, `Basic128Rsa15`, `Basic256`; nessuna accettazione automatica di certificati (SINUMERIK la offre attiva di default lato server); credenziali utente dal vault.
- MTConnect: HTTP senza autenticazione, quindi solo su rete di cella tramite gateway, che cifra la tratta verso il PC (RNF-04); parser XML con le stesse regole di SOAP.

Stato delle librerie (fonti sotto):

- **OPC Foundation UA-.NETStandard**: versione **2.0.x** (2.0.0 a ottobre 2026; su NuGet `OPCFoundation.NetStandard.Opc.Ua.Core` 2.0.3, destinazioni .NET 10 e .NET Framework 4.8); politiche ECC e AES-GCM disponibili. **Licenza ambigua**: il pacchetto NuGet riporta "OPC Foundation MIT License 1.00", mentre la documentazione del repository dichiara per lo stack una **doppia licenza RCL (membri OPC Foundation) / GPL 2.0 (non membri)**, con MIT solo per esempi e file generati.
- SDK commerciali (es. Unified Automation .NET SDK, Softing, Traeger): licenza a pagamento, supporto del fornitore.
- **MTConnect.NET** (TrakHound): licenza MIT, standard fino a 2.7, client HTTP con TLS; libreria ampia (agent, adapter, moduli).

## Opzioni considerate

### OPC UA

| Opzione | Pro | Contro |
| --- | --- | --- |
| A. **OPC Foundation UA-.NETStandard 2.0** | Implementazione di riferimento della Fondazione, mantenuta, .NET 10, politiche moderne, gestione certificati integrata, companion spec | Licenza da chiarire (MIT su NuGet vs RCL/GPL nel repository); API 2.0 nuova (cambi rispetto a 1.5) |
| B. SDK commerciale .NET | Licenza chiara, supporto contrattuale | Costo per sviluppatore/distribuzione; dipendenza da fornitore; spesso basato comunque sullo stack della Fondazione |
| C. open62541 (C, MPL 2.0) via interop | Licenza chiara e permissiva | Interop nativa, gestione memoria, binari per piattaforma: più rischio e più lavoro |
| D. Implementazione propria | — | Fuori questione per costo e rischio di sicurezza |

### MTConnect

| Opzione | Pro | Contro |
| --- | --- | --- |
| E. MTConnect.NET come client | Completo, MIT, aggiornato al modello 2.x | Molto più ampio del necessario; impostazioni del parser XML da verificare e non controllate da noi |
| F. **Client minimale proprio** su `EasySoap.Xml` (richieste `probe`, `current`, `sample`) | Superficie ridotta; stesse regole di limiti, parser e filtro testi del SOAP (ADR 0006); nessuna dipendenza in più | Mappatura del vocabolario MTConnect da scrivere (comunque necessaria per il modello comune) |

## Decisione

**OPC UA: opzione A (OPC Foundation UA-.NETStandard 2.0.x), condizionata alla verifica della licenza (D-1).** Se la verifica legale conclude che per il nostro uso vale la GPL 2.0 e Davide non vuole aderire alla Fondazione come membro, si passa all'opzione B prima di T-301; il contratto plugin (ADR 0004) isola il cambio dentro `EasySoap.Plugin.OpcUa`.

Configurazione obbligatoria del plugin OPC UA:

- Solo `MessageSecurityMode.SignAndEncrypt`; politiche ammesse: `Basic256Sha256`, `Aes128_Sha256_RsaOaep`, `Aes256_Sha256_RsaPss` (ECC solo se il profilo lo indica e T-106/T-301 lo hanno provato). Il profilo può restringere, mai allargare.
- `AutoAcceptUntrustedCertificates = false`; certificato server accettato solo se emesso dalla PKI OT **o** presente nell'**elenco di fiducia dell'istanza nel catalogo** (mai nel profilo, che descrive un modello), approvato da IT/OT e ricevuto su mTLS; nessuna richiesta di "fidati di questo certificato" all'operatore. Il pinning per impronta di ADR 0006 **non** si applica a OPC UA.
- Impostazioni della libreria obbligatorie (vincolo per T-301): `RejectSHA1SignedCertificates = true`; `MinimumCertificateKeySize` ≥ 2048; `RejectUnknownRevocationStatus = true` (con la regola CRL di ADR 0005 controllo 3 per i collegamenti già in uso); endpoint e politica presi **dal profilo e dal catalogo**, non scelti dalla lista restituita da `GetEndpoints` (che serve solo a verificare che la combinazione attesa esista); controllo che `ApplicationUri` del certificato server corrisponda a quello dell'istanza nel catalogo e che il nome host o l'indirizzo dell'endpoint sia nel `subjectAltName`.
- Certificato applicazione dell'agente dalla PKI OT (EST, T-103) con chiave nel TPM ove la libreria lo consente; altrimenti archivio protetto del sistema, da valutare con `specialista-sicurezza-ot` in T-301. Se la libreria richiede una chiave in **PFX**, la soluzione è accettabile a SL-C 2 alle condizioni seguenti: file con ACL del solo servizio, protetto con DPAPI (DPAPI-NG legato al TPM dove possibile, ADR 0003), chiave **distinta** da quella usata per mTLS, rinnovo con EST, **cancellazione** alla dismissione.
- Archivi certificati della libreria in `%ProgramData%\EasySoap\pki\` / `/var/lib/easysoap/pki/` con ACL del solo servizio (mai cartelle condivise).
- Token utente: nome utente/password dal vault o certificato utente. **Anonimo** ammesso **solo via gateway** (conduit C3, mai dal PC su C4), con profilo che lo dichiara esplicitamente e approvazione IT/OT dell'istanza nel catalogo; mai anonimo se il server offre altro.
- Mappatura verso il modello comune guidata dal profilo (nodi o browse path, companion spec OPC 40501 Machine Tools dove disponibile).

**MTConnect: opzione F (client minimale proprio)** in `EasySoap.Plugin.MTConnect`, solo lettura, sopra `EasySoap.Xml` con gli stessi limiti del SOAP (dimensione in streaming, DTD vietata, validazione, filtro testi). Nessuno streaming lungo (`multipart`) nella v1: polling con `current`/`sample` a frequenza limitata dal profilo (FR7). MTConnect.NET può essere usato **nel banco di prova** come agente simulato (T-014), non nel prodotto.

## Conseguenze

- **Decisione D-1 per Davide**: verifica legale della licenza dello stack OPC UA (MIT su NuGet vs RCL/GPL 2.0 nel repository) e, se serve, scelta tra adesione all'OPC Foundation come membro (quota annuale) e SDK commerciale (licenza). La risposta dipende anche da T-004 (uso interno o prodotto da vendere).
- T-301 parte con la 2.0.x; le politiche ammesse e il trattamento dei certificati devono essere provati sul banco (T-014) con un server che offre anche politiche deboli, per verificare che il client le rifiuti.
- T-302 riusa `EasySoap.Xml`: una correzione al livello XML vale per SOAP e MTConnect.
- T-201 aggiunge all'istanza CNC l'elenco di fiducia OPC UA (certificati server approvati) e l'`ApplicationUri` atteso; T-301 prova sul banco il rifiuto di certificati SHA-1, chiavi < 2048 bit, revoca sconosciuta, `ApplicationUri` diverso e utente anonimo fuori dal gateway.
- Le licenze lato CNC (es. Siemens 6FC5800-0AP67-0YB0, HEIDENHAIN opzioni 56–61) restano voci di budget già indicate in T-002 e non dipendono da questa ADR.

## Fonti

- OPC Foundation, UA-.NETStandard (documentazione: doppia licenza RCL/GPL 2.0, MIT per esempi): https://opcfoundation.github.io/UA-.NETStandard
- OPC Foundation, rilasci UA-.NETStandard (2.0.0, 2.0.1; ECC e AES-GCM): https://www.github.com/OPCFoundation/UA-.NETStandard/releases
- NuGet, `OPCFoundation.NetStandard.Opc.Ua.Core` 2.0.3 (licenza MIT dichiarata, .NET 10 e .NET Framework 4.8): https://www.nuget.org/packages/OPCFoundation.NetStandard.Opc.Ua.Core
- NuGet, testo di licenza dei pacchetti 2.0 ("OPC Foundation MIT License 1.00"): https://feed.nuget.org/packages/OPCFoundation.NetStandard.Opc.Ua.Core.Types.Debug/2.0.0-preview.4/License
- Industrial Monitor Direct, "OPC UA Stack & SDK Licensing Explained: RCL vs GPLv2" (fonte terza): https://industrialmonitordirect.com/blogs/knowledgebase/opc-ua-stack-sdk-licensing-explained-rcl-vs-gplv2
- TrakHound, MTConnect.NET (MIT, standard fino a 2.7): https://github.com/TrakHound/MTConnect.NET
- `docs/tasks/T-002/README.md`, conclusioni 4, 5, 8 e tabella di copertura dei protocolli.
