# WSDL sintetico di riferimento – CNC gateway in sola lettura

> **SINTETICO, DI RIFERIMENTO, NON DI UN PRODOTTO REALE.** Questo contratto l'ha scritto l'architetto (T-002, 10/12/2026). Non viene da nessun fornitore e non descrive nessun MES, DNC o software di costruttore esistente. Il namespace `urn:example:easysoap:synthetic-reference:cnc-gateway:v1` e gli indirizzi `https://example.invalid/...` lo rendono riconoscibile e non risolvibile. In produzione l'agente lo deve rifiutare (vedi "Requisiti per il client", punto 6).

| Campo | Valore |
| --- | --- |
| Task | T-002 – documentazione equivalente **accettata da Davide il 10/12/2026** (prodotto multi-modello); il WSDL reale resta prerequisito di T-112/T-114 |
| Versione | `1.0.2-synthetic` (seconda rilavorazione dopo la verifica di `specialista-sicurezza-ot`, prima che T-014 fissi l'impronta) |
| Stile | WSDL 1.1, document/literal wrapped; binding SOAP 1.2 (preferito) e SOAP 1.1 (ripiego) |
| Operazioni | 5, tutte di lettura |
| Verifica | `python3 -I docs/tasks/T-002/strumenti/verifica_wsdl_riferimento.py` (esito atteso `PASS: 0 failure(s)`) |

## Decisione di Davide (10/12/2026)

Il WSDL sintetico è **accettato come documentazione equivalente**: il criterio "WSDL (o documentazione equivalente) nel repository" di T-002 è soddisfatto con questa cartella, e T-002 e T-003 si chiudono con i documenti di riferimento perché il prodotto è multi-modello. Il WSDL reale del software intermedio resta **prerequisito di T-112 e T-114** (vedi "Come sostituirlo con il WSDL reale").

## Storico delle versioni

| Versione | Data | Modifiche |
| --- | --- | --- |
| `1.0.0-synthetic` | 10/12/2026 | Prima stesura |
| `1.0.1-synthetic` | 10/12/2026 | Correzioni della verifica: cifre limitate (`blockNumber` = `xs:unsignedInt` max 10 cifre; `Percent` con `totalDigits=5`, `fractionDigits=2` e pattern lessicale); `machineId` e `ParameterName` con primo carattere alfanumerico e senza `..`; campi di identità non vuoti (`IdText`); caratteri di controllo e di formato (bidi, zero-width) esclusi dai testi; ordine dei metodi di autenticazione allineato alla specifica; script con controllo per operazione, errori come FAIL puliti e `--write-sums` solo se il resto passa. L'impronta cambia |
| `1.0.2-synthetic` | 10/12/2026 | Seconda verifica di `specialista-sicurezza-ot`. N-1 (medio): libxml2 2.14 usa tabelle Unicode vecchie per `\p{Cf}`, quindi U+061C, U+180E, U+2064 e U+2066–2069 (LRI, RLI, FSI, PDI) risultavano validi; ora sono elencati in modo esplicito in `ShortText` e `LongText`, insieme ai separatori di riga e paragrafo U+2028/U+2029. Residui: contatori con tipo `CounterValue` (pattern `-?[0-9]{1,19}`, niente migliaia di zeri iniziali); `IdText` con almeno un carattere che non sia spazio (spazi, NBSP e altri separatori `Z` da soli rifiutati); lingua con tipo `LanguageCode` (`xs:language`, max 35 caratteri); requisiti per il client 4, 5 e 7 precisati (dati opachi testati in T-105, tabelle Unicode aggiornate, frazioni di secondo troncate a 7 cifre); script che non passa a lxml i file rifiutati da defusedxml e controlla ogni esempio separatamente. L'impronta cambia: T-014 deve usare quella di questa versione |

## Scopo

Il WSDL reale non esiste ancora: Davide ha deciso che SOAP resta prioritario e che lo espone un **software intermedio** (MES, DNC o software del costruttore della macchina), ma il prodotto non è ancora identificato. Questo contratto sintetico permette di lavorare su un contratto stabile e verificabile mentre si aspetta quello vero.

| Task | Come usa il WSDL di riferimento |
| --- | --- |
| T-014 – Simulatore | Implementa il server SOAP simulato su questo contratto; gli `esempi/` sono le risposte di partenza |
| T-104 – Recupero e verifica WSDL | Scarica WSDL + XSD dal simulatore, normalizza, calcola SHA-256, confronta con l'impronta del profilo e prova il caso "impronta diversa = blocco" |
| T-105 – Plugin SOAP (client da WSDL) | Genera il client e mappa le risposte verso il modello dati comune; prova i limiti dello schema (lunghezze, enumerazioni, cardinalità) |
| T-106 – Spike sicurezza SOAP, parte client | Prova TLS 1.2+, mTLS, UsernameToken digest e firma X.509 dello stack client contro il simulatore. La parte server resta bloccata finché non si conosce il prodotto reale |

## File

| File | Contenuto |
| --- | --- |
| `cnc-gateway-riferimento.wsdl` | Messaggi, portType, binding SOAP 1.2 e 1.1, servizio con due porte HTTPS segnaposto |
| `cnc-gateway-riferimento.xsd` | Tipi di dato (importato dal WSDL con `schemaLocation` relativo) |
| `esempi/*.xml` | Contenuti del `soap:Body` di esempio, validi rispetto all'XSD, con dati inventati |
| `SHA256SUMS` | Impronte SHA-256 di WSDL, XSD ed esempi (formato `sha256sum`). Il README non è incluso, così si può correggere senza cambiare l'impronta del contratto |

## Operazioni e mappatura verso il modello dati comune

Ogni richiesta contiene `machineId`, perché un software intermedio di solito serve più CNC. Le entità sono quelle della specifica (`MachineState`, `Alarm`, `Counter`, `Program`, `Parameter`). L'interfaccia definitiva la fissa T-102: se cambia un nome, si aggiorna la mappatura e non il WSDL.

| Operazione | Risposta (tipo XSD) | Entità comune (T-102) | Note di mappatura |
| --- | --- | --- | --- |
| `GetMachineIdentity` | `MachineIdentity` | Identità usata da `identify` (non è un'entità del modello dati) | `manufacturer`, `model`, `firmwareVersion`, `serialNumber` della macchina. In più `gatewayProduct` e `gatewayVersion` del software intermedio: l'impronta del WSDL va legata a questi campi oltre che a famiglia e firmware (T-002, conclusione 2; input per T-111). `controlFamily` facoltativo, confrontabile con gli id di `data/cnc_controls_db.json` |
| `GetMachineState` | `MachineState` | `MachineState` | `mode` e `execution` usano valori ispirati al vocabolario MTConnect (`AUTOMATIC`, `MANUAL_DATA_INPUT`, `ACTIVE`, `FEED_HOLD`, …), così la mappatura è uguale per SOAP e MTConnect. `activeProgram` (`ProgramRef`: nome, percorso, blocco) è un sottoinsieme di `Program`, senza contenuto. `overrides` in percentuale (0–300) |
| `GetActiveAlarms` | lista di `Alarm` (0–256) | `Alarm` | `severity` = `FAULT` / `WARNING` / `INFO`; `message` nella lingua richiesta se il server la supporta; `acknowledged` solo letto, non c'è un'operazione di conferma |
| `GetPartCounters` | lista di `Counter` (0–64) | `Counter` | `kind` = `PART_COUNT`, `PART_TARGET`, `PART_TOTAL`, `PART_REJECTED`, `CYCLE_COUNT`, `OTHER`; `target` facoltativo |
| `GetParameter` | `Parameter` | `Parameter` | Un parametro per nome (`ParameterName`, caratteri ammessi limitati). `value` è sempre testo con `dataType` (`STRING`, `INTEGER`, `DECIMAL`, `BOOLEAN`): la conversione la fa il plugin |
| (tutte) | `ServiceFault` | Errore del plugin | `code` = `MACHINE_NOT_FOUND`, `PARAMETER_NOT_FOUND`, `ACCESS_DENIED`, `MACHINE_UNAVAILABLE`, `INVALID_REQUEST`, `INTERNAL_ERROR`; `retryable`. Il `message` è tecnico e va solo nei log: il testo per l'operatore lo scrive l'agente, in italiano semplice con causa e azione |

Nessuna operazione di scrittura, movimento, avvio/arresto, conferma allarmi, azzeramento contatori o trasferimento di programmi. Lo script di verifica lo controlla (solo nomi `Get*`, insieme esatto delle 5 operazioni).

Lo schema mette limiti espliciti, che servono come casi di prova per la robustezza del parser in T-105 e T-014:

| Tipo | Limite |
| --- | --- |
| `MachineId` | 1–64 caratteri, primo alfanumerico, poi `A-Z a-z 0-9 . _ -`; `..` vietato (restrizione a due passi, perché più `xs:pattern` nello stesso passo valgono in OR) |
| `ParameterName` | 1–128 caratteri, primo alfanumerico (niente `/` iniziale), poi `A-Z a-z 0-9 . _ : / [ ] -`; `..` vietato; niente `\` |
| `IdText` | Come `ShortText` ma con `minLength=1` e almeno un carattere che non sia spazio o separatore Unicode `Z` (NBSP, spazio ideografico, ecc.): `alarmId`, `code`, nomi di contatore e programma, tutti i campi di `MachineIdentity` |
| `ShortText` / `IdText` | Max 128 caratteri, nessun carattere Unicode di categoria Cc (controllo, inclusi TAB, CR, LF, C1) o Cf (formato: controlli bidi U+202A–202E e U+2066–2069, zero-width, ecc.). Poiché libxml2 2.14 usa tabelle Unicode vecchie per `\p{Cf}`, sono esclusi anche in modo esplicito U+061C, U+180E, U+2064, U+2066–2069 e i separatori U+2028/U+2029 |
| `LongText` | Max 1024 caratteri, nessun Cf (con la stessa lista esplicita di `ShortText`, U+2028/U+2029 compresi); tra i Cc ammessi solo TAB, LF, CR (messaggi su più righe) |
| `Percent` | 0–300, `totalDigits=5`, `fractionDigits=2` e pattern `[0-9]{1,3}(\.[0-9]{1,2})?`: il pattern serve perché i facet numerici agiscono sul valore e non vedono migliaia di zeri iniziali o finali |
| `blockNumber` | `xs:unsignedInt` con pattern `[0-9]{1,10}` |
| `CounterValue` (`value`, `target` dei contatori) | `xs:long` con pattern `-?[0-9]{1,19}` |
| `LanguageCode` (`language`) | `xs:language` con `maxLength=35` |
| Cardinalità | Allarmi 0–256, contatori 0–64 |

Lo script verifica che 53 esempi non validi vengano rifiutati (tra cui `..`, `a..b`, `/etc/passwd`, `a/../b`, 100.000 cifre in `blockNumber`, negli override e nei contatori, TAB/CR/LF/C1/bidi nei campi di identità, U+061C, U+180E, U+2028, U+2029, U+2064, U+2066–2069 in `IdText` e `LongText`, campi di identità vuoti o di soli spazi/NBSP, lingua oltre 35 caratteri) e che 12 casi limite validi vengano accettati.

## Requisiti per il client (T-104, T-105, T-111)

Lo schema da solo non basta: l'agente deve applicare anche queste regole, che i test di T-105 devono coprire.

1. **Limiti prima del parsing.** Ogni risposta SOAP e ogni WSDL/XSD scaricato: dimensione massima **4 MiB** (lettura interrotta oltre il limite, senza bufferizzare tutto) e tempo massimo di lettura per operazione (valore iniziale proposto 10 s, da fissare nel profilo). Superato un limite: errore, nessun parsing.
2. **Parser.** DTD vietata (documento con `<!DOCTYPE` rifiutato, non ignorato), entità esterne e risoluzione di rete disabilitate, `huge_tree=False` (o equivalente dello stack scelto in T-011: limiti di profondità e di lunghezza dei nodi di testo attivi). Con lxml: `resolve_entities=False`, `no_network=True`, `load_dtd=False`, `huge_tree=False`; con .NET: `DtdProcessing.Prohibit`, `XmlResolver = null`, `MaxCharactersInDocument` impostato.
3. **Validazione dopo il parsing.** Il messaggio parsato in sicurezza viene validato contro l'XSD; un messaggio non valido è un errore di protocollo (non si usano i campi "buoni" di un messaggio non valido).
4. **Nessun valore usato come percorso.** `machineId`, `ParameterName` e `ProgramRef/name`/`ProgramRef/path` sono dati opachi del server: il client **non li usa mai** per costruire percorsi di file, chiavi di registro, URL o comandi. Se servono nomi di file locali (cache, log), si derivano da un hash o da un identificativo interno dell'agente. I pattern dello schema sono una difesa in più, non quella principale. **T-105 deve testarlo esplicitamente**: con valori come `../../x`, `C:\Windows`, `\\host\share`, `%TEMP%`, `;` o `|` in `ProgramRef/name` e `ProgramRef/path` (che sono `ShortText` e quindi li ammettono) nessun file, chiave o comando deve essere costruito con quel testo.
5. **Testi verso log e UI.** Prima di scrivere nei log o mostrare nella vista "Dettagli tecnici", l'agente toglie CR, LF e tutti i caratteri di controllo (Cc) e di formato/bidi (Cf), e tronca alla lunghezza dello schema. Il filtro usa **tabelle Unicode aggiornate** (quelle del runtime scelto in T-011, non più vecchie di Unicode 15) e una lista esplicita che comprende almeno U+061C, U+180E, U+200B–200F, U+2028–202E, U+2060–2064, U+2066–206F e U+FEFF; **non si affida al validatore XSD**, che può usare tabelle vecchie (caso libxml2 2.14, finding N-1). Vale anche per campi già validati, perché il WSDL reale avrà vincoli diversi. Il `message` del fault non va mai mostrato all'operatore.
6. **Rifiuto del contratto sintetico in produzione (requisito per T-105 e T-111).** L'agente in configurazione di produzione **rifiuta** un WSDL/XSD con namespace `urn:example:easysoap:synthetic-reference` (qualunque suffisso) o con endpoint sull'host `example.invalid`, anche se l'impronta corrisponde a un profilo. Lo schema del profilo (T-111) deve impedire di approvare questa impronta per un profilo di produzione; il contratto è ammesso solo con simulatore e banco di prova.
7. **Date e ore.** `xs:dateTime` ammette un numero qualsiasi di cifre nelle frazioni di secondo: il client le **tronca a 7 cifre** (risoluzione di `DateTime` .NET) prima della conversione, senza errore e senza allocazioni proporzionali alla lunghezza.

## Sicurezza attesa (solo documentazione)

La policy è scritta come commento in testa al WSDL e come `wsdl:documentation`. Non è espressa come WS-Policy per non legarsi a uno stack client: la conferma arriva da T-106.

**Trasporto, sempre:** solo HTTPS, TLS 1.2 o 1.3, certificato del server emesso dalla PKI OT e verificato; nessun ripiego su HTTP e nessun "continua comunque".

**Autenticazione, in ordine di preferenza** (come la specifica tecnica, "Flusso SOAP in dettaglio", passo 4):

1. **mTLS** con certificato client X.509 dell'agente emesso dalla PKI OT (chiave non esportabile, TPM dove disponibile).
2. Se il server non supporta mTLS: **WS-Security con firma X.509** di Body e Timestamp (timestamp obbligatorio), dentro TLS.
3. Solo se il server non supporta né 1 né 2: **WS-Security UsernameToken** con PasswordDigest, Nonce e Created, dentro TLS. Le credenziali vengono dal vault e non sono mostrate all'operatore né scritte nei log.

**Autorizzazione:** account di servizio con permesso di sola lettura sul software intermedio.

Lo script controlla che il commento del WSDL riporti i tre metodi in quest'ordine.

Nei file non ci sono credenziali, certificati o indirizzi interni. Lo script cerca anche contenuti che sembrano credenziali.

## Cosa NON rappresenta

- **La sicurezza del server reale.** Se il prodotto reale supporti TLS 1.2+, mTLS o WS-Security non si sa: il rischio della specifica "il servizio SOAP non supporta TLS o WS-Security" resta aperto e la terminazione TLS sul gateway va comunque prevista.
- **Prestazioni e comportamento.** Tempi di risposta, frequenza di interrogazione ammessa, sessioni, limiti di concorrenza, paginazione: niente di tutto questo è modellato.
- **Nomi e struttura reali.** Operazioni, campi, codici di errore e unità del prodotto reale saranno diversi: la mappatura verso il modello comune andrà rifatta sul WSDL vero.
- **Funzioni oltre la lettura.** Trasferimento programmi e scrittura, previsti dopo il prototipo F1 con conferma di presenza, non sono rappresentati.
- **Il collegamento al CNC.** Il protocollo tra software intermedio e controllo è fuori dal contratto.

Il codice che dipende da questo contratto deve quindi restare confinato nel plugin SOAP e nei profili. Il modello dati comune non deve dipendere da nomi o vincoli presenti solo qui.

## Come sostituirlo con il WSDL reale

1. Davide / Manutenzione identificano il software intermedio (fornitore, prodotto, versione, PC su cui gira); il fornitore consegna WSDL, XSD importati e documentazione, oppure una persona (non un agente) scarica il `?wsdl` dal servizio reale.
2. Davide verifica che licenza o NDA consentano di versionare i file.
3. `specialista-sicurezza-ot` controlla che non ci siano credenziali e decide se oscurare gli indirizzi interni.
4. L'architetto salva i file **senza modificarli** in `docs/tasks/T-002/allegati/wsdl/<fornitore>-<prodotto>-<versione>/` con un `SHA256SUMS` (`sha256sum *.wsdl *.xsd > SHA256SUMS`) e un README con origine, data e chi li ha forniti. Il percorso è provvisorio: va allineato all'ADR sulla struttura del repository (T-011).
5. Si confrontano le operazioni reali con la tabella di mappatura qui sopra e si aggiornano il simulatore (T-014), il plugin (T-105) e i profili (T-111). Questa cartella resta come base dei test del simulatore, con il suo stato "sintetico" invariato.

## Verifica

```bash
python3 -I docs/tasks/T-002/strumenti/verifica_wsdl_riferimento.py           # controlli, esito PASS/FAIL
python3 -I docs/tasks/T-002/strumenti/verifica_wsdl_riferimento.py --write-sums  # rigenera SHA256SUMS dopo una modifica voluta
cd docs/tasks/T-002/allegati/wsdl-riferimento && sha256sum -c SHA256SUMS
```

Lo script usa `defusedxml` (DTD, entità ed entità esterne vietate) e `lxml` con `resolve_entities=False`, `no_network=True`, `load_dtd=False` e `huge_tree=False`. Controlla: dimensione dei file (max 4 MiB), XML ben formato senza DTD, marcatori "sintetico" e versione `1.0.2-synthetic` (nessuna versione precedente rimasta nei file), solo operazioni di lettura, copertura dei due binding, endpoint solo `https://example.invalid/`, assenza di credenziali, ordine dei metodi di autenticazione, un esempio valido per **ciascuna** delle 5 operazioni (risposta) e per il fault, radice di ogni esempio dichiarata nell'XSD, rifiuto dei 53 esempi non validi, accettazione dei 12 casi limite, corrispondenza con `SHA256SUMS`. Errori di lettura, parsing o compilazione dell'XSD sono righe `FAIL` (nessun traceback); un file rifiutato da defusedxml non viene mai passato a lxml e ogni esempio è controllato separatamente, così un errore non ferma i controlli successivi. `--write-sums` riscrive `SHA256SUMS` solo se tutti gli altri controlli passano. Lavora senza rete.
