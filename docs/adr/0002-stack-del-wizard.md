# 0002 – Stack del wizard

| Campo | Valore |
| --- | --- |
| Stato | **Proposto** |
| Data | 2026-12-10 |
| Autore | `architetto-software` (T-011) |
| Decisore | Davide |
| ADR collegate | 0001 (struttura), 0003 (agente), 0009 (API locale) |

## Contesto

Il wizard è l'interfaccia dell'operatore: al massimo sei schermate, una domanda ciascuna, pulsanti grandi, utilizzabile con i guanti su touch screen (RNF-06), in italiano semplice, nessun parametro tecnico esposto. Vincoli della specifica:

- RNF-02: gira con i **permessi dell'operatore**, nessun privilegio di amministratore.
- RNF-03: nessuna modifica di rete sul PC.
- RNF-07: funziona **senza Internet**; il runtime va incluso nel pacchetto (T-002, sezione 5).
- Il wizard **non parla mai con il CNC**: usa solo l'API locale dell'agente (specifica, "Modello dati comune"; ADR 0009).
- Installazione con MSI firmato tramite gli strumenti di distribuzione di IT (specifica, "Distribuzione").
- Sicurezza: nessun "continua comunque", nessuna credenziale mostrata; superficie d'attacco minima su un PC di reparto.

Ambito v1 della specifica: **PC Windows di reparto** (i gateway edge sono senza interfaccia). Davide (10/12/2026) chiede che l'applicazione "funzioni su sistemi diversi" e sia compatibile con il maggior numero di modelli di CNC: la compatibilità con i CNC è affidata ai plugin e ai profili (ADR 0004, 0005); l'eventuale esigenza di un wizard su sistemi operativi diversi da Windows è trattata sotto.

Il brief di T-011 cita ".NET 8 WPF": **.NET 8 è fuori supporto dal 10 novembre 2026**; la versione LTS corrente è **.NET 10**, supportata fino a novembre 2028 (fonti sotto). Ogni opzione .NET qui sotto si intende su .NET 10.

## Opzioni considerate

| Opzione | Pro | Contro |
| --- | --- | --- |
| A. **WPF su .NET 10** | Framework Microsoft maturo e supportato con il runtime .NET 10 (LTS fino a 11/2028); touch e penna nativi; UI Automation per accessibilità; tema Fluent esteso in .NET 10; stesso linguaggio dell'agente, contratti condivisi (`EasySoap.LocalApi.Contracts`); distribuzione self-contained senza Internet; nessun browser incorporato | Solo Windows; aspetto moderno richiede lavoro di stile (Fluent ancora "in corso" secondo Microsoft) |
| B. **Avalonia 12** (MIT, .NET 10) | XAML molto simile a WPF; multipiattaforma (Windows, Linux, macOS); accessibilità anche su Linux (AT-SPI2); touch | Dipendenza di terze parti (supporto enterprise a pagamento); meno esperienza diffusa; per il perimetro v1 (solo Windows) il vantaggio multipiattaforma non si usa |
| C. **Electron** | Multipiattaforma; UI web; molti sviluppatori | Incorpora Chromium e Node.js: superficie d'attacco e SBOM molto più grandi; supportate solo le **ultime 3 versioni major con cadenza di 8 settimane**, quindi aggiornamenti di sicurezza frequenti difficili da sostenere su PC OT senza Internet; secondo linguaggio (TypeScript) e contratti duplicati; pacchetti grandi |
| D. WinUI 3 / Windows App SDK | Aspetto Windows moderno | Solo Windows come WPF, ma con modello di distribuzione (runtime Windows App SDK) più complesso per MSI offline e meno maturo per applicazioni desktop line-of-business |
| E. .NET MAUI | Multipiattaforma Microsoft | Su desktop Windows si appoggia a WinUI 3; nessun supporto Linux ufficiale; orientato al mobile |
| F. Interfaccia web servita dall'agente nel browser | Nessun client da installare | Richiede un server HTTP sul PC raggiungibile dal browser (porta TCP locale, token), contrario alla scelta della named pipe (ADR 0009); dipende dal browser installato e dalle sue politiche |

## Decisione

**Opzione A: WPF su .NET 10**, con due vincoli che tengono aperta l'opzione B senza riscrivere la logica:

1. **MVVM con logica separata**: view model, navigazione tra le sei schermate, testi e mappatura degli errori in `EasySoap.Wizard.Core` (libreria `net10.0` senza riferimenti a WPF, ADR 0001); il progetto `EasySoap.Wizard` contiene solo viste XAML, stili e avvio. Passare ad Avalonia costerebbe quindi solo le viste.
2. **Client sottile**: il wizard non contiene logica di protocollo, certificati o credenziali; conosce solo l'API locale (ADR 0009).

Dettagli:

- Distribuzione **self-contained** (runtime .NET incluso) nello stesso MSI dell'agente (T-221); avvio per utente nella sessione dell'operatore, nessun diritto di amministratore. Native AOT non si usa (WPF non lo supporta).
- Testi in risorse `.resx` italiane; nessuna stringa per l'operatore nel codice; ogni errore con causa e azione (dizionario degli errori in `EasySoap.Wizard.Core`, input per T-217).
- Touch: dimensione minima dei controlli e spaziature stabilite da T-211 (UX); nessuna funzione raggiungibile solo con mouse o tastiera.
- Indicatore verde/giallo/rosso nell'area di notifica (T-218) nello stesso processo del wizard, avviato all'accesso dell'utente.
- La vista "Dettagli tecnici" mostra solo dati già filtrati dall'agente (caratteri di controllo e bidi rimossi, ADR 0006).
- La console web IT/OT (T-203) **non** è coperta da questa ADR: è un'applicazione del catalogo (ADR 0008), da decidere con una ADR propria all'avvio di T-203.

## Conseguenze

- Il wizard funziona solo su Windows. Se Davide intende "sistemi diversi" anche come **pannelli operatore Linux o tablet** nella v1, questa ADR va sostituita con l'opzione B (Avalonia 12) prima di T-212: è la domanda D-2 in `docs/tasks/T-011/README.md`.
- Un solo linguaggio (C#) per wizard, agente, plugin e catalogo: SBOM, analisi statica e revisione unificate (T-012, T-013).
- Il ciclo di vita del wizard segue quello di .NET 10 (fine supporto novembre 2028): la migrazione alla LTS successiva va pianificata entro il 2028 (input per il piano di manutenzione).
- T-211 (UX) deve produrre misure dei controlli touch compatibili con WPF; T-212–T-218 lavorano in `src/Wizard/`.

## Fonti

- Microsoft, ".NET 8 and .NET 9 reach end of support on November 10, 2026" (.NET 10 LTS supportato fino a novembre 2028): https://devblogs.microsoft.com/dotnet/dotnet-8-9-end-of-support/
- Microsoft, criteri di supporto .NET: https://dotnet.microsoft.com/platform/support/policy/dotnet-core
- Microsoft Learn, "What's new in WPF for .NET 10" (Fluent esteso, prestazioni; Fluent "ancora in corso"): https://learn.microsoft.com/en-us/dotnet/desktop/wpf/whats-new/net100
- Avalonia, "Avalonia 12 – Ready for What's Next" (aprile 2026, MIT, .NET 10, AT-SPI2): https://avaloniaui.net/blog/avalonia-12
- Electron, "Electron Releases" (ultime 3 major supportate, cadenza 8 settimane): https://electronjs.org/docs/latest/tutorial/electron-timelines
- `docs/specifica-tecnica.md`, "Flusso guidato per l'operatore", RNF-02, RNF-06, RNF-07.
