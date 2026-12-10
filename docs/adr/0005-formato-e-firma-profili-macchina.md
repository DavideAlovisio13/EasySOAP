# 0005 – Formato e firma dei profili macchina

| Campo | Valore |
| --- | --- |
| Stato | **Proposto** |
| Data | 2026-12-10 |
| Autore | `architetto-software` (T-011) |
| Decisore | Davide |
| ADR collegate | 0001 (dove vivono i sorgenti), 0004 (plugin), 0006 (SOAP), 0008 (catalogo); T-111 definisce lo schema JSON; T-008 la PKI OT |

## Contesto

Il profilo macchina descrive un modello di CNC: protocolli in ordine di preferenza, porte, endpoint WSDL e impronta SHA-256 per versione firmware, nodi OPC UA, mappatura dati, profili d'uso con permessi minimi (specifica, glossario e "Distribuzione"). Requisiti:

- **Firmato**; l'agente verifica la firma prima di usarlo (specifica, "Aggiornamenti"; FR3 Integrità).
- **Distribuito separatamente dal codice** dell'agente.
- Può contenere una **copia firmata del WSDL** se il servizio non lo pubblica (specifica, "Flusso SOAP", passo 1).
- T-002: impronta WSDL legata anche a prodotto e versione del software intermedio; l'agente in produzione **rifiuta** il contratto sintetico (namespace `urn:example:easysoap:synthetic-reference`, host `example.invalid`) e lo schema deve impedire di approvarne l'impronta in un profilo di produzione.
- Funzionamento offline; verifica con la PKI OT dedicata (CA radice offline, CA intermedia; CRL/OCSP nella DMZ).
- Il profilo è un input non fidato fino a verifica: il formato deve essere semplice da validare.

## Opzioni considerate

### Formato

| Opzione | Pro | Contro |
| --- | --- | --- |
| **JSON** (RFC 8259, sottoinsieme I-JSON RFC 7493) + **JSON Schema 2020-12** | Leggibile, diffuso, validatori maturi in .NET; schema pubblicabile come contratto (T-111); il catalogo lo gestisce come documento | Nessuna forma canonica nativa (rilevante solo se si firma il contenuto e non i byte) |
| XML + XSD | Firma XML standard | Parser XML con rischi noti (XXE, wrapping della firma) proprio sui file che controllano la sicurezza; più verboso |
| YAML | Comodo da scrivere | Parser con funzioni pericolose (tag, ancore), ambiguità di tipi |

### Firma

| Opzione | Pro | Contro |
| --- | --- | --- |
| A. **CMS/PKCS#7 SignedData distaccata** (RFC 5652) sui **byte esatti** di un manifest | Supporto nativo .NET (`SignedCms`, `Detached = true`); catena X.509 verso la PKI OT già prevista; verificabile da terzi con `openssl cms -verify`; nessuna canonicalizzazione (si firmano byte, non strutture) | Formato binario ASN.1 (parser maturo nel sistema, non scritto da noi) |
| B. JWS (RFC 7515) con canonicalizzazione JCS (RFC 8785) | JSON nativo | La canonicalizzazione è una fonte nota di errori; catena X.509 (`x5c`) da validare a mano; più codice nostro |
| C. Firma XML (XMLDSig) | Standard | Richiede formato XML; attacchi di wrapping |
| D. Chiave grezza Ed25519/minisign | Semplice | Fuori dalla PKI OT: revoca, scadenza e rotazione da reinventare |
| E. TUF / Sigstore | Protezione completa del canale di aggiornamento (rollback, freeze) | Sigstore richiede servizi online; TUF è un progetto a sé: da valutare per T-222 (aggiornamenti), eccessivo come formato del profilo |

## Decisione

**Profilo in JSON validato con JSON Schema 2020-12; pacchetto firmato con CMS distaccata su un manifest che elenca le impronte SHA-256 di tutti i file.**

### Pacchetto profilo

Un archivio ZIP `<profile-id>-<versione>.esprofile` (nomi di file **piatti**, senza cartelle; metodo di compressione solo Stored o Deflate) con:

| File | Contenuto |
| --- | --- |
| `manifest.json` | `profileId`, `profileVersion` (SemVer), `schemaVersion` (es. `1.0`), `environment` (`production` \| `test`), `issuedAt`, **`expiresAt`** (scadenza del profilo, obbligatoria; durata massima fissata in T-008/T-111), elenco `files` con `name`, `sha256`, `size` |
| `manifest.json.p7s` | Firma CMS distaccata (DER) sui byte esatti di `manifest.json`, con marca temporale RFC 3161 come attributo non firmato se T-008 prevede la TSA |
| `profile.json` | Il profilo, valido rispetto a `profiles/schema/machine-profile.v1.schema.json` (T-111) |
| `*.wsdl`, `*.xsd` (facoltativi) | Copie del contratto, nomi piatti (es. `contract-1.wsdl`), ciascuna con impronta nel manifest; il profilo le riferisce per impronta |

### Elenco firmato dei profili revocati

Il catalogo distribuisce un **elenco dei profili revocati** (`revoked-profiles.json` + firma CMS distaccata `.p7s`, stessa catena e stesso EKU "firma profili"), con: numero di sequenza monotono, `issuedAt`, `nextUpdate`, voci `{ profileId, profileVersion, sha256 }` del pacchetto revocato e motivo codificato. L'agente rifiuta un elenco con sequenza inferiore all'ultimo accettato. Un profilo presente nell'elenco non si installa e, se installato, **smette di essere usato** (collegamenti chiusi, allarme, stato visibile nel wizard con causa e azione). Revoca dei profili: T-202; formato: T-111.

### Due momenti di verifica: installazione e caricamento

La firma di un profilo deve restare valida anche dopo la scadenza del certificato che l'ha firmata, altrimenti tutti i profili installati smetterebbero di funzionare insieme al certificato. Per questo:

- **Installazione** (primo arrivo del pacchetto sull'agente): **validità piena**, controlli 1–8 sotto. La validità temporale del certificato del firmatario è verificata **al momento della firma**, provato da una **marca temporale RFC 3161** emessa dalla TSA della PKI OT (certificato TSA con EKU `id-kp-timeStamping`, catena verso la stessa radice fissata), oppure, se T-008 non prevede la TSA, da un tempo di firma attestato dalla PKI OT secondo T-008; in assenza di entrambi, il certificato deve essere valido **all'ora corrente** dell'agente (sincronizzata, C1). L'attributo `signingTime` del CMS da solo **non** è considerato attestato. Esito, impronta del pacchetto e certificato del firmatario sono registrati nell'audit locale.
- **Caricamento** (avvio dell'agente, ricarica, prima di ogni nuovo collegamento): solo **integrità e revoca**: firma CMS crittograficamente valida sui byte del manifest, stesso certificato firmatario registrato all'installazione, impronte dei file, assenza del certificato firmatario dalla CRL e del pacchetto dall'elenco dei profili revocati, `expiresAt` non superato. La scadenza del certificato del firmatario **non** invalida un profilo già installato.
- Un profilo con `expiresAt` superato non si installa; se è già installato non avvia nuovi collegamenti e quelli in corso continuano con allarme secondo la regola del controllo 3 (limite di T-008).

### Regole di verifica all'installazione

**Tutte obbligatorie, in quest'ordine, nessun "continua comunque"**:

1. **Limiti e struttura dell'archivio, prima di decomprimere**: dimensione massima del pacchetto (valore iniziale 8 MiB) e di ogni file (4 MiB, come i WSDL in ADR 0006); numero massimo di file (32); nomi senza `/`, `\`, `..`, caratteri di controllo, confrontati senza distinzione tra maiuscole e minuscole; **nessun nome duplicato** (anche solo per maiuscole/minuscole o normalizzazione Unicode); **coerenza tra directory centrale e intestazioni locali** (nome, dimensioni, CRC, metodo; voci presenti solo in una delle due = rifiuto); solo metodi **Stored o Deflate**; niente cifratura ZIP, ZIP64 oltre i limiti, file multi-volume, dati dopo la directory centrale; limite sui **byte decompressi** applicato durante la decompressione (interruzione oltre il limite, non dopo) e **rapporto di compressione** massimo per file (valore iniziale 100:1); nessun file non elencato; estrazione **in memoria**, mai su percorsi derivati dai nomi. Le impronte (controllo 4) sono calcolate **sugli stessi byte decompressi** che vengono poi passati al parser JSON/XML, mai su una seconda lettura.
2. **Firma CMS** valida su `manifest.json`; algoritmo ECDSA P-256 o P-384 con SHA-256/384 (RSA ≥ 3072 ammesso se la PKI OT lo impone, decisione T-008). Vincoli di implementazione `SignedCms`: **esattamente un `SignerInfo`**; nessuna controfirma tranne la marca temporale RFC 3161; **attributi firmati obbligatori** (`contentType` = `id-data`, `messageDigest`, `signingTime`) e verificati; verifica crittografica con `CheckSignature(verifySignatureOnly: true)` e **catena costruita a mano** (`X509Chain` con `TrustMode = CustomRootTrust`, radice fissata, `ExtraStore` solo con i certificati intermedi attesi); **mai** `CheckSignature(false)`, che usa l'archivio di sistema; certificati inclusi nel CMS usati solo come candidati per la catena.
3. **Certificato del firmatario**: catena verso la **radice PKI OT fissata nell'agente** (trust store personalizzato, non quello di sistema), EKU/OID dedicato **"firma profili EasySoap"** (definito in T-008), validità temporale secondo "Due momenti di verifica", revoca controllata su CRL della DMZ. **CRL**: se `nextUpdate` dell'ultima CRL valida è superato, i profili **nuovi** sono rifiutati (nessuna tolleranza oltre `nextUpdate`, coerente con T-005 R-15: nuovi collegamenti fail-closed); i profili **già installati** restano in uso **con allarme** fino a un limite fissato in **T-008** e accettato da Davide (rischio residuo di R-15), oltre il quale l'agente li tratta come non verificabili e non avvia nuovi collegamenti. La stessa regola vale per l'elenco dei profili revocati.
4. Impronta SHA-256 e dimensione di ogni file uguali al manifest.
5. `profile.json` letto con limiti (profondità, lunghezza stringhe, nessuna chiave duplicata) e validato contro lo schema della `schemaVersion` dichiarata; schema non supportato = rifiuto.
6. **Revoca del profilo**: pacchetto (per `sha256`, e coppia `profileId`/`profileVersion`) assente dall'elenco firmato dei profili revocati.
7. **Anti-rollback**: `profileVersion` non inferiore all'ultima installata per lo stesso `profileId`. L'unica eccezione è una revoca firmata: si può tornare a una versione inferiore solo se **tutte** le versioni superiori installate per quel `profileId` compaiono nell'elenco firmato dei profili revocati (catena "firma profili", voci legate a `profileId` e `profileVersion`). Nessun altro meccanismo (comando dal catalogo, opzione locale) scavalca l'anti-rollback.
8. **Ambiente**: un agente in modalità produzione rifiuta `environment: test` e rifiuta qualunque profilo (anche `production`) che contenga il namespace `urn:example:easysoap:synthetic-reference` o un host sintetico in endpoint, WSDL o XSD. **Host sintetico**: il nome host, dopo conversione IDN in forma ASCII (UTS #46) e rimozione di un eventuale punto finale, confrontato **senza distinzione tra maiuscole e minuscole**, è `example.invalid` o termina con `.example.invalid`; un host non convertibile è rifiutato. Lo schema T-111 lo vieta anche a livello di validazione per `environment: production`; il catalogo (T-201) rifiuta di approvare queste impronte per profili di produzione. I tre controlli sono indipendenti (difesa in profondità).

### Modalità produzione / test dell'agente

- La modalità (`production` | `test`) è fissata **dall'MSI o dal pacchetto Linux** all'installazione, in configurazione protetta scrivibile solo da amministratori; non si cambia dal wizard, dall'API locale, da variabili d'ambiente o da un profilo.
- I pacchetti di produzione **non contengono** radici o certificati di test; le radici di test esistono solo nei pacchetti di test generati dalla CI e mai firmati con la chiave di rilascio di produzione.
- Ogni cambio di modalità (reinstallazione) è registrato nell'audit locale e inoltrato al SIEM all'avvio successivo.

### Contenuto minimo del profilo (vincoli per T-111)

- `controlFamily`: un `id` di `data/cnc_controls_db.json` o assente se non noto.
- `protocols`: elenco ordinato per preferenza, ciascuno con porte ammesse e parametri del plugin.
- Per SOAP: endpoint, versione SOAP preferita, **impronte SHA-256 del WSDL normalizzato** per combinazione (`gatewayProduct`, `gatewayVersion`, firmware CNC), metodo di autenticazione ammesso più forte, operazione di test, limiti (`maxMessageBytes` ≤ 4 MiB, `operationTimeoutSeconds`, valore iniziale 10 s).
- Per OPC UA: politiche di sicurezza ammesse (mai `None`, `Basic128Rsa15`, `Basic256`), nodi e mappatura.
- `usageProfiles`: profili d'uso con entità e permessi minimi (sola lettura per default; scrittura solo con conferma di presenza).
- Nessuna credenziale, chiave o indirizzo IP specifico di macchina nel profilo: il profilo descrive un **modello**; l'istanza (indirizzo, credenziali) vive nel catalogo e nel vault.

### Firma e rilascio

- I sorgenti in `profiles/` (ADR 0001) non sono firmati. La pipeline di rilascio (T-012) valida lo schema, costruisce il pacchetto e lo firma con la chiave "firma profili" custodita fuori dal repository (HSM o servizio di firma della PKI OT, T-008). Firmare richiede una revisione approvata (quattro occhi).
- Per i test, i test stessi generano una CA e un certificato di firma temporanei (mai versionati) e l'agente di test li accetta solo in configurazione `test`.
- La normalizzazione del WSDL per l'impronta è definita da T-104 e documentata nello schema T-111 (algoritmo con identificativo versionato, es. `wsdl-norm-v1`).

## Conseguenze

- **Requisiti per T-008**: profilo di certificato "firma profili EasySoap" con OID/EKU dedicato e **durata propria** (non i 90 giorni dei certificati di agente e gateway; durata e rotazione della chiave decise in T-008, con chiave in HSM o servizio di firma); pubblicazione della CRL nella DMZ con `nextUpdate` dichiarato; decisione su TSA RFC 3161 della PKI OT (consigliata) o alternativa di tempo di firma attestato; **limite** di uso dei profili installati con CRL o elenco revoche scaduti, da far accettare a Davide (R-15); firma dell'elenco dei profili revocati con la stessa catena.
- T-111 scrive lo schema rispettando i vincoli sopra, incluso il divieto del contratto sintetico per `production`.
- `EasySoap.Profiles` (ADR 0001) implementa gli 8 controlli e la verifica al caricamento; è codice di sicurezza: revisione obbligatoria di `specialista-sicurezza-ot` e test con pacchetti malformati (ZIP con percorsi `..`, nomi duplicati, directory centrale incoerente, bombe di decompressione, metodi non ammessi, file non elencati, firme di altre CA, più `SignerInfo`, attributi firmati mancanti, certificato scaduto con e senza marca temporale, profilo revocato, versioni più vecchie, ambiente sbagliato, host sintetici in maiuscolo, con punto finale e in forma IDN).
- T-111 aggiunge `expiresAt` al manifest e definisce il formato dell'elenco dei profili revocati; T-202 lo produce e lo distribuisce; T-221/T-219 fissano la modalità produzione/test all'installazione.
- Il catalogo memorizza il pacchetto come **byte** (non riserializzato), altrimenti la firma non vale (ADR 0008).
- Protezione completa del canale di aggiornamento (freeze attack, chiavi multiple) rimandata a T-222, dove si valuta TUF.

## Fonti

- IETF RFC 5652, Cryptographic Message Syntax: https://www.rfc-editor.org/rfc/rfc5652
- IETF RFC 3161, Time-Stamp Protocol: https://www.rfc-editor.org/rfc/rfc3161 ; Unicode UTS #46, IDNA Compatibility Processing: https://www.unicode.org/reports/tr46/
- Microsoft Learn, `SignedCms` e proprietà `Detached` (.NET 10): https://learn.microsoft.com/dotnet/api/system.security.cryptography.pkcs.signedcms ; https://learn.microsoft.com/it-ch/dotnet/api/system.security.cryptography.pkcs.signedcms.detached?view=net-10.0
- IETF RFC 8259 (JSON), RFC 7493 (I-JSON), RFC 7515 (JWS), RFC 8785 (JCS) come opzioni valutate.
- `docs/specifica-tecnica.md`, "Flusso SOAP in dettaglio", "Distribuzione", "Mappatura IEC 62443-3-3" (FR3).
- `docs/tasks/T-002/allegati/wsdl-riferimento/README.md`, "Requisiti per il client", punto 6.
