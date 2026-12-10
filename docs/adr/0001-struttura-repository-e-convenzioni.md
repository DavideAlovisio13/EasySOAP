# 0001 – Struttura del repository e convenzioni

| Campo | Valore |
| --- | --- |
| Stato | **Proposto** |
| Data | 2026-12-10 |
| Autore | `architetto-software` (T-011) |
| Decisore | Davide |
| ADR collegate | 0002–0009 |

## Contesto

Oggi il repository contiene solo documenti (`docs/`), il database dei controlli (`data/`), gli strumenti del piano (`tools/`) e la configurazione del team (`.claude/`). Le task di sviluppo F0–F2 (T-012 CI, T-014 simulatori, T-101 agente, T-102 contratto plugin, T-104/T-105 SOAP, T-111 profili, T-201 catalogo, T-212+ wizard, T-219 gateway, T-221 MSI) devono sapere **dove** mettere codice, contratti, profili e WSDL, e con quali convenzioni.

Vincoli che incidono sulla struttura:

- Specifica, "Distribuzione": i **profili macchina sono distribuiti separatamente dal codice** (aggiungere un CNC non richiede una nuova versione dell'agente).
- T-002: il WSDL reale verrà da un **software intermedio** e va versionato senza modifiche, con `SHA256SUMS` e provenienza; il percorso provvisorio `docs/tasks/T-002/allegati/wsdl/...` va allineato a questa ADR. Il WSDL **sintetico** di riferimento (`1.0.2-synthetic`) resta un deliverable di T-002.
- `.gitignore` esclude già chiavi e certificati (`*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.crt`, `*.csr`, `secrets/`) e i file `token*.json`: i materiali crittografici di test non possono essere versionati.
- `CLAUDE.md`: documenti, commenti e commit in italiano; nessuna modifica a `data/` a mano, a `.claude/` o a `tools/piano.py` da parte degli agenti.
- Un solo linguaggio per agente, wizard, plugin e catalogo (ADR 0002, 0003, 0008): C# su .NET 10.

## Opzioni considerate

| Opzione | Pro | Contro |
| --- | --- | --- |
| A. Monorepo unico con soluzione .NET, profili e contratti in cartelle dedicate | Una sola CI, versioni coerenti tra contratto plugin, agente e profili; revisione a quattro occhi su un solo flusso; SBOM unico | Repository più grande; serve disciplina sui confini tra cartelle |
| B. Repository separati (agente, wizard, catalogo, profili) | Rilasci indipendenti, permessi distinti | Contratti duplicati o pacchetti interni da pubblicare; nessun feed NuGet interno oggi disponibile offline; più lavoro per T-012 |
| C. Monorepo per il codice + repository separato per i profili | Profili rilasciabili da IT/OT senza toccare il codice | Lo schema del profilo (T-111) e il codice che lo legge divergono facilmente; il disaccoppiamento si ottiene già con pacchetti firmati separati (ADR 0005) |

## Decisione

**Opzione A: monorepo.** La separazione tra codice e profili si ottiene nel **rilascio** (pacchetti firmati distinti, ADR 0005), non nel repository.

### Struttura

```
.
├── global.json                    SDK .NET 10 fissato (rollForward: latestPatch)
├── Directory.Build.props          impostazioni comuni (nullable, analizzatori, warning come errori)
├── Directory.Packages.props       gestione centralizzata delle versioni NuGet
├── nuget.config                   sorgenti consentite con package source mapping
├── EasySoap.sln
├── src/
│   ├── Shared/
│   │   ├── EasySoap.Xml/                  lettura XML sicura e limiti (ADR 0006), usata da SOAP e MTConnect
│   │   ├── EasySoap.Profiles/             caricamento, validazione schema e verifica firma dei profili (ADR 0005)
│   │   └── EasySoap.LocalApi.Contracts/   DTO dell'API locale (ADR 0009)
│   ├── Plugins/
│   │   ├── EasySoap.Plugin.Abstractions/  contratto plugin e modello dati comune (ADR 0004, T-102)
│   │   ├── EasySoap.Plugin.Soap/          (T-104, T-105, T-107–T-110)
│   │   ├── EasySoap.Plugin.OpcUa/         (T-301)
│   │   ├── EasySoap.Plugin.MTConnect/     (T-302)
│   │   └── EasySoap.Plugin.Modbus/        (T-303)
│   ├── Agent/
│   │   ├── EasySoap.Agent.Core/           orchestrazione: scoperta, scelta protocollo, certificati, riconnessione
│   │   └── EasySoap.Agent/                host Worker Service (servizio Windows / unità systemd), API locale
│   ├── Gateway/
│   │   └── EasySoap.DriverHost/           processo separato per driver proprietari nativi (ADR 0004, T-304)
│   ├── Wizard/
│   │   ├── EasySoap.Wizard.Core/          view model e logica di presentazione, senza dipendenze WPF (ADR 0002)
│   │   └── EasySoap.Wizard/               applicazione WPF
│   └── Catalog/
│       └── EasySoap.Catalog.Api/          backend del catalogo (ADR 0008, T-201)
├── tests/                         un progetto di test per ogni progetto di src/ (EasySoap.<X>.Tests)
├── simulators/                    simulatori del banco di prova (T-014): soap/, opcua/, mtconnect/, modbus/
├── contracts/
│   ├── plugin/                    contratto plugin versionato: documento, esempi JSON (T-102)
│   ├── local-api/                 descrizione OpenAPI dell'API locale (T-113)
│   └── wsdl/                      WSDL/XSD REALI, uno per cartella (vedi sotto)
├── profiles/
│   ├── schema/                    machine-profile.v1.schema.json (T-111)
│   ├── families/<control_id>/     sorgenti dei profili di produzione, NON firmati (T-112, T-306)
│   └── test/                      profili di test e banco (ammessi contratti sintetici)
├── packaging/
│   ├── windows/                   progetto MSI (T-221)
│   └── linux/                     pacchetto e immagine gateway (T-219)
├── data/  docs/  tools/  .claude/  graphify-out/   (come oggi, invariati)
```

`.github/workflows/` o equivalente lo decide T-012 in base alla piattaforma CI disponibile.

### Dove vanno i WSDL

| Tipo | Percorso | Regole |
| --- | --- | --- |
| WSDL **reale** del software intermedio | `contracts/wsdl/<fornitore>-<prodotto>-<versione>/` | File **non modificati** (WSDL + XSD importati), `SHA256SUMS` (`sha256sum *.wsdl *.xsd > SHA256SUMS`), `README.md` con origine, data, chi li ha forniti, esito del controllo di `specialista-sicurezza-ot` (assenza di credenziali, eventuale oscuramento di indirizzi interni). Se licenza o NDA non consentono di versionarli, nel repository va solo il README con le impronte e il riferimento all'archivio interno. Sostituisce il percorso provvisorio `docs/tasks/T-002/allegati/wsdl/` |
| WSDL **sintetico** di riferimento | `docs/tasks/T-002/allegati/wsdl-riferimento/` (resta dove è) | Deliverable chiuso di T-002, non si copia: simulatori e test lo referenziano con quel percorso. Una nuova versione sintetica si crea solo con una task del piano |
| Copia del WSDL dentro un profilo | Nel pacchetto profilo firmato (ADR 0005), referenziata per SHA-256 | Usata quando il servizio non pubblica `?wsdl` (specifica, "Flusso SOAP", passo 1) |

### Dove vanno i profili

- Sorgenti in chiaro e non firmati in `profiles/families/<control_id>/<profile-id>.profile.json`, dove `<control_id>` è un `id` di `data/cnc_controls_db.json` (es. `siemens-840dsl-828d`). Un profilo per un software intermedio SOAP usa la famiglia del CNC sottostante; se non è nota, `profiles/families/unknown/` con `controlFamily` assente (lo gestisce lo schema T-111).
- Profili di test in `profiles/test/`, con campo ambiente `test` (ADR 0005): sono gli unici che possono riferire il contratto sintetico.
- I pacchetti **firmati** non si versionano: li produce la pipeline di rilascio (T-012) con la chiave di firma profili, che non entra mai nel repository.

### Convenzioni

| Ambito | Regola |
| --- | --- |
| Lingua | Documenti, commenti nel codice, messaggi di commit e testi per l'operatore in **italiano** (`CLAUDE.md`). Identificatori, nomi di progetti, file di codice e chiavi JSON in **inglese** |
| Nomi | Prefisso `EasySoap.` per progetti e namespace; un namespace per cartella |
| Codice C# | `Nullable` abilitato, `TreatWarningsAsErrors`, analizzatori .NET di sicurezza e stile al livello `recommended`, `InvariantGlobalization` disattivato solo nel wizard (testi italiani) |
| Dipendenze | Versioni solo in `Directory.Packages.props`; file di lock NuGet (`packages.lock.json`) versionati e `--locked-mode` in CI; sorgenti limitate con package source mapping. Ogni nuova dipendenza va motivata nella PR (impatto su SBOM e licenze) |
| Test | xUnit; test di unità accanto al progetto in `tests/`; certificati e chiavi di test **generati a runtime** dai test (mai versionati, coerente con `.gitignore`) |
| Segreti | Nessuna credenziale, chiave o certificato nel repository; configurazioni locali fuori dal repository |
| ADR | `docs/adr/NNNN-titolo-in-minuscolo.md`, numerazione a 4 cifre senza riuso; stati `Proposto` → `Approvato` (da Davide) → `Sostituito da NNNN` o `Ritirato`. Una ADR approvata non si riscrive: si sostituisce con una nuova |
| Documenti di task | `docs/tasks/<ID>/`, come oggi |
| Versioni | SemVer per agente, wizard, plugin e contratto plugin; il contratto plugin ha una versione propria (ADR 0004) |

## Conseguenze

- T-012 crea lo scheletro (`global.json`, `Directory.*.props`, soluzione, CI) secondo questa struttura; può aggiungere cartelle tecniche (es. `build/`) senza nuova ADR, ma non spostare `contracts/`, `profiles/` o `src/`.
- `docs/tasks/T-002/README.md` è già allineato a `contracts/wsdl/<fornitore>-<prodotto>-<versione>/` (rilavorazione T-011 del 10/12/2026). Se il README radice cita ancora un percorso provvisorio per il WSDL reale, l'aggiornamento è un'attività di T-012.
- Gli agenti `sviluppatore-*` trovano qui "i percorsi del repository previsti dalle ADR".
- Lo schema del profilo (T-111) deve accettare `control_id` del database come chiave di famiglia e prevedere il caso "famiglia non nota".
- Rischio: il monorepo cresce e le revisioni diventano grandi. Mitigazione: CODEOWNERS per cartella in T-012 (es. `src/Shared/EasySoap.Xml/` e `src/Shared/EasySoap.Profiles/` richiedono `specialista-sicurezza-ot`).
- **CODEOWNERS su persone reali**: i nomi degli agenti (`specialista-sicurezza-ot`, `qa-tester`, …) sono **ruoli**, non account della piattaforma di versionamento. T-012 mappa ogni ruolo su utenti o team reali (es. un team "sicurezza-ot" con almeno un revisore umano) e abilita la protezione dei rami che rende obbligatoria l'approvazione dei proprietari; senza questa mappatura CODEOWNERS non ha effetto. La mappatura ruolo → persone la conferma Davide.

## Fonti

- `docs/specifica-tecnica.md`, sezioni "Architettura dei componenti" e "Distribuzione, aggiornamenti, log e diagnostica".
- `docs/tasks/T-002/README.md`, "WSDL reale: prerequisito di T-112 e T-114"; `docs/tasks/T-002/allegati/wsdl-riferimento/README.md`, "Come sostituirlo con il WSDL reale".
- `.gitignore` del repository; `CLAUDE.md`.
