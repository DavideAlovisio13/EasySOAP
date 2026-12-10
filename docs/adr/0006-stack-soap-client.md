# 0006 – Stack SOAP client

| Campo | Valore |
| --- | --- |
| Stato | **Proposto** (la parte WS-Security va confermata dallo spike T-106) |
| Data | 2026-12-10 |
| Autore | `architetto-software` (T-011) |
| Decisore | Davide |
| ADR collegate | 0003 (agente .NET 10), 0004 (plugin), 0005 (profili) |

## Contesto

SOAP è il protocollo prioritario, esposto da un **software intermedio** non ancora identificato (decisione di Davide, 10/12/2026). Il WSDL reale non c'è; esiste il WSDL **sintetico** di riferimento `1.0.2-synthetic` (WSDL 1.1, document/literal wrapped, binding SOAP 1.2 preferito e 1.1 di ripiego, 5 operazioni di lettura).

Requisiti della specifica ("Flusso SOAP in dettaglio"):

- RF-04: importare il WSDL, verificarne l'impronta SHA-256 contro il profilo e **generare il client al volo**; un nuovo modello non deve richiedere un nuovo rilascio (profili separati dal codice).
- SOAP 1.2 se offerto, altrimenti 1.1; HTTPS preferito; HTTP in chiaro solo via gateway e solo se la politica lo consente.
- Autenticazione in ordine: **mTLS** con certificato PKI OT → **WS-Security firma X.509 con Timestamp** → **UsernameToken con PasswordDigest** (credenziali dal vault, mai mostrate).
- Parser con DTD ed entità esterne disabilitate, limiti di dimensione e profondità, timeout per operazione.

Requisiti per il client del WSDL di riferimento (README del WSDL, punti 1–7), vincolanti per T-104/T-105/T-111:

1. Limite **4 MiB** per risposta e per WSDL/XSD, applicato **durante la lettura** (interruzione oltre il limite, senza bufferizzare tutto); timeout per operazione (iniziale 10 s, nel profilo).
2. DTD **rifiutata** (non ignorata), nessuna risoluzione esterna, limiti di caratteri/profondità. In .NET: `DtdProcessing.Prohibit`, `XmlResolver = null`, `MaxCharactersInDocument`.
3. Validazione contro l'XSD dopo il parsing; un messaggio non valido è un errore (nessun campo "buono" usato).
4. Nessun valore ricevuto usato come percorso, chiave, URL o comando.
5. Filtro di caratteri Cc/Cf/bidi prima di log e UI con tabelle Unicode aggiornate e lista esplicita; `message` del fault mai all'operatore.
6. **Rifiuto del contratto sintetico in produzione** (namespace `urn:example:easysoap:synthetic-reference*`, host `example.invalid`).
7. Frazioni di secondo di `xs:dateTime` troncate a 7 cifre, senza allocazioni proporzionali.

Stato degli stack (fonti sotto):

- **WCF client per .NET** (`System.ServiceModel.*` 10.x, supportato fino al 14/11/2028) è dichiaratamente un **sottoinsieme** di WCF; la message security (`SecurityMode.Message`, credenziali UserName/certificato a livello messaggio) non è disponibile o lo è solo in parte su .NET moderno.
- Anche in WCF completo (.NET Framework) l'UsernameToken integrato supporta **solo `PasswordText`**, non `PasswordDigest`: serve un token personalizzato.
- **dotnet-svcutil** genera proxy **in fase di sviluppo** da un WSDL: non genera client a runtime.
- **CoreWCF** (1.9, supportato fino a 11/2028) è un framework **server**: utile per il simulatore, non come client.

## Opzioni considerate

| Opzione | Pro | Contro |
| --- | --- | --- |
| A. WCF client .NET 10 + proxy generati con dotnet-svcutil | Stack Microsoft supportato; mTLS e TLS gestiti | Proxy compilati: ogni nuovo WSDL richiede codice e rilascio (contrario a RF-04 e ai profili separati); message security incompleta; nessun PasswordDigest; controllo limitato su limiti in streaming e impostazioni del parser |
| B. WCF client + estensioni personalizzate (token digest, inspector per firma) | Riusa il trasporto WCF | Mantiene il problema dei proxy compilati; estendere la pipeline di sicurezza WCF parzialmente portata è fragile |
| C. **Motore SOAP proprio, guidato da WSDL e profilo**, su `HttpClient` + `XmlReader` sicuro + `XmlSchemaSet` + `System.Security.Cryptography.Xml` per la firma | Client "al volo": invocazione dinamica delle operazioni document/literal descritte dal WSDL verificato e dalla mappatura del profilo, senza compilare codice; pieno controllo di limiti, parser, TLS, proxy, log; un solo livello XML sicuro condiviso con MTConnect | Codice nostro su un'area sensibile (WS-Security): richiede revisione di sicurezza, test di interoperabilità con server di riferimento e fuzzing |
| D. WCF su .NET Framework 4.8 in un processo separato | Message security WCF completa | Solo Windows; framework in manutenzione; ancora nessun PasswordDigest; proxy compilati |
| E. Sidecar Java Apache CXF / WSS4J | WS-Security più completo e maturo | JVM da distribuire e aggiornare offline; secondo linguaggio; TPM/CNG su Windows difficile; processo in più |
| F. Generazione e compilazione di codice a runtime (Roslyn) dal WSDL | Client tipizzato "al volo" | Compilare ed eseguire codice derivato da input esterni: inaccettabile per la sicurezza; non compatibile con firma del codice |

## Decisione

**Opzione C: motore SOAP proprio in `EasySoap.Plugin.Soap`, sopra il livello comune `EasySoap.Xml`.** Il WCF client non è usato nel percorso di produzione; dotnet-svcutil e WCF possono essere usati **solo nei test** come controprova di interoperabilità.

### Ambito del motore (v1)

- **WSDL 1.1, document/literal** (wrapped e bare), conformi a WS-I Basic Profile; **rpc/encoded rifiutato** con errore chiaro (da rivalutare solo se il WSDL reale lo usa: in quel caso nuova ADR).
- SOAP 1.2 preferito, 1.1 di ripiego; nessun MTOM/SwA, WS-Addressing, WS-ReliableMessaging nella v1.
- Invocazione dinamica: il profilo indica operazione e mappatura (percorsi nei tipi XSD → campi del modello comune); il motore costruisce la richiesta con `XmlWriter` dai tipi XSD e valida la risposta con `XmlSchemaSet`. Nessun codice generato o compilato.
- WSDL/XSD: scaricati dall'endpoint del profilo **o** presi dal pacchetto profilo firmato; `import`/`include` risolti **solo** tra i file già presenti (mai rete arbitraria); normalizzazione e impronta secondo T-104.
- **Compilazione degli schemi** (vincolo per T-104/T-105): `XmlSchemaSet` con un `XmlResolver` **in memoria** che restituisce solo i documenti già letti e verificati (nessun accesso a file o rete; URI sconosciuto = errore); `XmlReaderSettings` di validazione **senza** `XmlSchemaValidationFlags.ProcessSchemaLocation` e `ProcessInlineSchema` (gli schemi indicati dal messaggio sono ignorati: vale solo l'XSD verificato); **limiti sulla normalizzazione** del WSDL prima del calcolo dell'impronta (dimensione, profondità, numero di elementi, di `import`/`include` e di livelli di inclusione, valori iniziali in T-104), così che un WSDL ostile non consumi risorse prima di essere rifiutato; difesa da `maxOccurs` enormi o `unbounded` su tipi complessi (il validatore .NET espande i modelli di contenuto: limite al valore numerico di `maxOccurs` e al numero di particelle prima di compilare, oltre il quale lo schema è rifiutato) e limite al numero di elementi ripetuti in una risposta, controllato in lettura.

### Trasporto

- `HttpClient` con `SocketsHttpHandler`: `SslProtocols = Tls12 | Tls13`; `UseProxy = false` (nessun proxy di sistema); nessun redirect automatico; certificato server validato con **trust store personalizzato** (radice PKI OT, `X509ChainTrustMode.CustomRootTrust`) e controllo di revoca; nessuna callback che accetta certificati non validi.
- **Suite TLS**: solo suite **AEAD con PFS** (TLS 1.3: `TLS_AES_128_GCM_SHA256`, `TLS_AES_256_GCM_SHA384`, `TLS_CHACHA20_POLY1305_SHA256`; TLS 1.2: `ECDHE-ECDSA/RSA` con `AES-GCM` o `CHACHA20-POLY1305`). Su Linux si impongono con `CipherSuitesPolicy`; **su Windows** .NET usa SChannel e `CipherSuitesPolicy` non è supportata: le suite e i protocolli si limitano a livello di sistema con hardening applicato dall'MSI o da GPO (T-221, con IT), e l'agente verifica a runtime la suite negoziata (`SslStream.NegotiatedCipherSuite`) chiudendo le connessioni con suite non ammesse.
- mTLS: certificato client dell'agente con chiave non esportabile nel TPM (ADR 0003).
- **HTTP in chiaro** (regola P-SOAP-C di T-005, `regole-protocollo.md` §4): consentito **solo se tutte e tre** le condizioni sono vere:
  1. l'agente è nel **ruolo `gateway`** (ADR 0003);
  2. l'endpoint è nella **Z-MAC della stessa cella** del gateway, cioè il software intermedio è registrato nel catalogo con **posizionamento A** (dato d'istanza del CNC, non del profilo) e l'indirizzo è nella rete di cella assegnata al gateway (conduit C3);
  3. la politica dell'istanza approvata da IT/OT e il profilo lo consentono esplicitamente.
  Nel **ruolo `workstation`** HTTP in chiaro è **impossibile per costruzione**: il plugin SOAP in quel ruolo non crea alcun gestore per lo schema `http` e rifiuta l'endpoint prima di aprire la connessione, qualunque cosa dicano profilo o catalogo. HTTP in chiaro è **vietato** sui conduit **C2** (PC → gateway), **C4** (PC → Z-MAC) e **C10** (PC → software intermedio in posizionamento B), anche se un profilo lo dichiara.

### Certificato server autofirmato non sostituibile (unico percorso ammesso)

Se il software intermedio presenta un certificato autofirmato che non si può sostituire con uno della PKI OT (T-005 §4), l'unico percorso ammesso è il **pinning per istanza**:

- impronta **SHA-256** del certificato completo **o** della chiave pubblica (SPKI), registrata nel catalogo **per istanza** (mai nel profilo, che descrive un modello), **approvata da IT/OT** (RF-09) e ricevuta dall'agente solo dal catalogo su **mTLS**;
- confronto **esatto** con il certificato presentato nell'handshake (nessuna accettazione per nome, emittente o scadenza al posto dell'impronta); il controllo di nome host resta attivo sull'indirizzo registrato;
- **impronta cambiata = blocco** del collegamento e **allarme** (agente e catalogo); nessuna richiesta all'operatore, nessun aggiornamento automatico: una nuova impronta richiede una nuova approvazione IT/OT;
- **mai** per OPC UA (vale il meccanismo dell'elenco di fiducia di ADR 0007) **né** per i servizi della DMZ (catalogo, EST, vault, aggiornamenti), che usano solo certificati PKI OT.

### Lettura sicura (requisiti 1–3, 7)

- Corpo della risposta letto in streaming con contatore: oltre `maxMessageBytes` (≤ 4 MiB) la lettura si interrompe e si annulla la richiesta; timeout per operazione con `CancellationToken`.
- `XmlReaderSettings`: `DtdProcessing = Prohibit`, `XmlResolver = null`, `MaxCharactersFromEntities = 0`, `MaxCharactersInDocument` coerente con il limite, `IgnoreProcessingInstructions = true`; profondità massima controllata dal lettore (valore iniziale 64).
- Validazione XSD dopo il parsing; documento non valido = errore di protocollo.
- Conversione `xs:dateTime` con troncamento a 7 cifre delle frazioni prima del parsing.

### Autenticazione

| Ordine | Metodo | Realizzazione |
| --- | --- | --- |
| 1 | mTLS | Trasporto (sopra) |
| 2 | WS-Security firma X.509 + Timestamp | Intestazione `wsse:Security` scritta dal motore: `wsu:Timestamp` (Created/Expires), `BinarySecurityToken` X.509, firma di Body e Timestamp con `SignedXml` (`System.Security.Cryptography.Xml`), canonicalizzazione esclusiva, RSA-SHA256 o ECDSA-SHA256, riferimenti per `wsu:Id`. **Firma nella risposta obbligatoria** se il profilo la dichiara (risposta non firmata o firmata male = errore, nessun ripiego); `wsu:Timestamp` della risposta verificato con tolleranza d'orologio (valore iniziale proposto 300 s, confermato da T-106) su `Created` e `Expires`. Vincoli di verifica sotto |
| 3 | UsernameToken PasswordDigest | Token scritto dal motore: Nonce casuale crittografico, Created, Digest = Base64(SHA-1(nonce + created + password)) come da OASIS UsernameToken Profile 1.1; **solo dentro TLS**; password dal vault in memoria per il tempo minimo, mai nei log |

**Verifica delle firme XML nelle risposte** (vincoli per T-106/T-107, contro wrapping e confusione di algoritmi):

- `SignedXml` esteso con override di `GetIdElement` che risolve **`wsu:Id`** (oltre a `Id`) e rifiuta ID duplicati nel documento;
- `SignatureDescription` registrata esplicitamente per **ECDSA-SHA256/384** (non presente di default in .NET); algoritmi ammessi in lista chiusa (RSA-SHA256/384/512, ECDSA-SHA256/384), SHA-1 e HMAC rifiutati;
- **solo canonicalizzazione esclusiva** (`http://www.w3.org/2001/10/xml-exc-c14n#`, senza commenti) per `SignedInfo` e trasformazioni; qualunque altra trasformazione (XSLT, XPath, enveloped fuori contesto) = rifiuto;
- i riferimenti devono essere **esattamente** Body e Timestamp del messaggio, risolti per ID e verificati come **figli attesi** di `soap:Envelope`/`soap:Header/wsse:Security` (nessun riferimento in più o in meno, nessun riferimento esterno);
- un solo `wsse:Security` destinato al client: messaggi con **più intestazioni `wsse:Security`** o più firme sono rifiutati;
- certificato del firmatario della risposta validato come quello del trasporto (PKI OT o impronta per istanza) e legato all'istanza attesa.

**UsernameToken su HTTP in cella**: la regola unica la decide **T-106** (vincolo B-4). Nota per la decisione: `PasswordDigest` non protegge la password da un attacco a dizionario offline (chi intercetta nonce, created e digest può provare password), né dal riuso entro la finestra se il server non conserva i nonce; su HTTP in chiaro, anche solo nella Z-MAC, equivale a esporre un derivato della password. Ipotesi dell'architetto: **UsernameToken mai su HTTP in chiaro**, solo dentro TLS; se il servizio offre solo HTTP + UsernameToken, il caso va a Davide come accettazione di rischio.

Il profilo indica il metodo **più forte** supportato dal servizio; l'agente non scende mai sotto quel metodo per un errore (nessun ripiego silenzioso). La catena definitiva e gli algoritmi li conferma **T-106** contro il simulatore e un server di riferimento con WS-Security completo (es. Apache CXF/WSS4J nel banco di prova).

### Altri requisiti

- **Contratto sintetico** (requisito 6): nella configurazione di produzione il motore rifiuta WSDL/XSD con namespace che inizia con `urn:example:easysoap:synthetic-reference` o endpoint su `example.invalid`, **anche se l'impronta corrisponde**; il controllo è nel motore oltre che nel profilo (ADR 0005) e nel catalogo.
- **Dati opachi** (requisito 4): nessun percorso, chiave, URL o comando costruito con valori ricevuti; nomi locali derivati da hash o identificativi interni. T-105 lo testa con i valori indicati nel README del WSDL.
- **Testi** (requisito 5): filtro unico in `EasySoap.Xml` con lista esplicita (U+061C, U+180E, U+200B–200F, U+2028–202E, U+2060–2064, U+2066–206F, U+FEFF) più categorie Cc/Cf del runtime; T-105 verifica con un test la versione Unicode del runtime .NET 10 (requisito: non più vecchia di Unicode 15).
- **Simulatore** (T-014, raccomandazione): server SOAP sul WSDL di riferimento con CoreWCF 1.9 o ASP.NET Core minimale; per WS-Security completo, server di riferimento CXF/WSS4J. Decide `sviluppatore-protocolli` in T-014.

## Conseguenze

- Più codice di nostra responsabilità (motore SOAP, WS-Security): revisione obbligatoria di `specialista-sicurezza-ot` su `EasySoap.Xml` e sulla parte WS-Security, fuzzing del parser (T-108, T-115), test di interoperabilità con almeno due stack server (T-106).
- RF-04 è soddisfatto senza compilare codice: un nuovo servizio SOAP document/literal richiede solo un profilo con WSDL e mappatura.
- Se il WSDL reale usa costrutti fuori ambito (rpc/encoded, MTOM, WS-Policy obbligatoria con SecureConversation), serve una nuova ADR: rischio da tenere aperto finché il prodotto non è identificato.
- UsernameToken digest usa SHA-1 per definizione dello standard: accettabile solo dentro TLS e come terza scelta; va segnalato nella valutazione del rischio (T-005). La regola su HTTP in cella la fissa T-106 (sopra).
- Il ruolo dell'agente e il posizionamento A/B del software intermedio diventano **dati obbligatori** rispettivamente dell'installazione (T-221/T-219) e dell'istanza nel catalogo (T-201); T-220 verifica sul gateway che l'endpoint HTTP sia nella rete di cella.
- Il pinning per istanza richiede in T-201/T-202 un campo impronta (certificato o SPKI) con approvazione IT/OT e un allarme di impronta cambiata (T-223).
- L'hardening SChannel su Windows (suite AEAD+PFS, TLS 1.0/1.1 disattivati) è un prerequisito dell'installazione (T-221) da concordare con IT perché vale per tutto il PC.
- T-104, T-105, T-107, T-108 lavorano in `src/Plugins/EasySoap.Plugin.Soap/` e `src/Shared/EasySoap.Xml/`.

## Fonti

- Microsoft, WCF Client Support Policy (10.x fino al 14/11/2028; 8.x fuori supporto dal 10/11/2026): https://dotnet.microsoft.com/en-us/platform/support/policy/wcf-client
- dotnet/wcf, README ("supports the same API surface available for Windows 8.1 Store apps", funzioni ancora in lavorazione): https://github.com/dotnet/wcf
- Microsoft Q&A, limiti di WSHttpBinding con message security e certificati client su .NET 8 (risposte della community, da confermare in T-106): https://learn.microsoft.com/en-us/answers/questions/2246859/operation-not-supported-on-this-platform-when-cons
- Microsoft (archivio blog), "UsernameToken Profile vs. WCF" (solo PasswordText nel token integrato): https://learn.microsoft.com/en-us/archive/blogs/aszego/usernametoken-profile-vs-wcf
- Microsoft Learn, `CipherSuitesPolicy` (non supportata su Windows, dove valgono le impostazioni SChannel): https://learn.microsoft.com/dotnet/api/system.net.security.ciphersuitespolicy
- Microsoft Learn, `SignedXml.GetIdElement`: https://learn.microsoft.com/dotnet/api/system.security.cryptography.xml.signedxml.getidelement
- `docs/tasks/T-005/regole-protocollo.md` §4 (software intermedio SOAP) e `docs/tasks/T-005/conduit.csv` (C2, C3, C4, C10).
- Microsoft Learn, guida a dotnet-svcutil (generazione di proxy in fase di sviluppo): https://learn.microsoft.com/en-us/dotnet/core/additional-tools/dotnet-svcutil-guide
- Microsoft, CoreWCF Support Policy (1.9, fino a 11/2028; framework server): https://dotnet.microsoft.com/en-us/platform/support/policy/corewcf
- `docs/tasks/T-002/allegati/wsdl-riferimento/README.md`, "Requisiti per il client" e "Sicurezza attesa"; `docs/specifica-tecnica.md`, "Flusso SOAP in dettaglio".
