# T-004 – Analisi tecnico-normativa: conformità e destinazione d'uso

| Campo | Valore |
| --- | --- |
| Task | T-004 – Requisiti di conformità e destinazione d'uso (F0) |
| Responsabile della task | `pm-orchestratore` (assembla la nota di conformità finale) |
| Autore di questo documento | `specialista-sicurezza-ot` (agente di supporto) |
| Requisiti collegati | RNF-05 (SL 2 secondo IEC 62443-3-3), `docs/specifica-tecnica.md` sezione "Sicurezza" |
| Input | `docs/specifica-tecnica.md`; `docs/tasks/T-002/README.md` (decisioni di Davide del 10/12/2026: SOAP prioritario tramite software intermedio, compatibilità con molti modelli di CNC); `docs/tasks/T-003/README.md`; `docs/tasks/T-001/raci.md` |
| Data | 10/12/2026 |
| Stato | **Bozza tecnica da approvare.** Non è un parere legale: le parti normative vanno confermate da un consulente legale prima di decisioni commerciali (vedi D-08) |

## 0. Sintesi per Davide

1. **Scenario A (uso interno).** Se EasySOAP resta uno strumento usato solo dalla propria azienda, il Cyber Resilience Act (CRA) **non si applica al software**, perché non viene "messo a disposizione sul mercato". Restano: NIS2 (se l'azienda è un soggetto NIS, da verificare, vedi D-02), protezione dei dati e controllo a distanza dei lavoratori (i log identificano l'operatore), Regolamento Macchine come vincolo (non modificare le funzioni di sicurezza delle macchine) e IEC 62443 come riferimento tecnico interno (SL-T 2).
2. **Scenario B (prodotto immesso sul mercato UE, anche gratuito in ambito commerciale).** Si applica il CRA per intero dall'**11/12/2027**. Gli obblighi di segnalazione (art. 14) sono già in vigore dall'**11/09/2026** e valgono anche per i prodotti messi sul mercato prima del 2027. Si applica inoltre la nuova disciplina sulla responsabilità per prodotti difettosi (D.Lgs. 211/2026, prodotti immessi dal 9/12/2026), che include il software.
3. **Classificazione CRA proposta: prodotto di categoria "predefinita"** (non importante, non critico), con autovalutazione (modulo A). La condizione è che la funzione principale resti "collegare PC e CNC e leggere/trasferire dati". Tre componenti possono far salire la classe se vengono venduti come prodotti o diventano la funzione principale: **PKI/emissione certificati** (importante classe I), **vault delle credenziali** (importante classe I, gestione degli accessi privilegiati / password manager), **gateway di cella con firewall** (importante classe II, firewall). Raccomandazione: PKI e vault integrati da prodotti di terzi tramite interfacce standard, gateway progettato come "gateway di protocollo" con decisione esplicita di Davide (D-03).
4. **SL-T 2** IEC 62443-3-3 per la zona del wizard (RNF-05) confermato come obiettivo; per i componenti si propone **SL-C 2 secondo IEC 62443-4-2** e sviluppo secondo **IEC 62443-4-1** con livello di maturità almeno ML2 subito e ML3 prima dell'eventuale immissione sul mercato. Oggi **nessuna norma armonizzata CRA è citata nella Gazzetta ufficiale UE**: IEC 62443 non dà presunzione di conformità, ma resta il riferimento tecnico principale per l'OT.
5. **Per non precludere lo scenario B** conviene progettare da subito come se fosse un prodotto (SDL 4-1, SBOM, aggiornamenti firmati, sicuro per impostazione predefinita, gestione vulnerabilità, documentazione tecnica): costa poco ora e molto se aggiunto dopo. Elenco in sezione 6.

## 1. Fonti consultate

Fonti primarie (EUR-Lex, Commissione europea, Gazzetta Ufficiale/Normattiva) dove raggiungibili; dove il testo ufficiale non era leggibile dallo strumento è indicata la fonte secondaria usata e il punto è segnato "da verificare sul testo ufficiale".

| # | Fonte | URL |
| --- | --- | --- |
| F1 | Regolamento (UE) 2024/2847 (Cyber Resilience Act), testo ufficiale EUR-Lex | https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng |
| F2 | Commissione europea, pagina CRA (calendario: in vigore 10/12/2024, segnalazioni dall'11/09/2026, obblighi principali dall'11/12/2027, linee guida del 27/07/2026) | https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act |
| F3 | Commissione europea, obblighi di segnalazione CRA e Single Reporting Platform | https://digital-strategy.ec.europa.eu/en/policies/cra-reporting |
| F4 | Comunicazione della Commissione C/2026/6013, linee guida sull'applicazione del CRA (non vincolanti) | https://eur-lex.europa.eu/eli/C/2026/6013 |
| F5 | Sintesi delle linee guida CRA (Orrick, settembre 2026) – fonte secondaria | https://www.orrick.com/en/Insights/2026/09/EU-Cyber-Resilience-Act-New-Guidance-Clarifies-Scope-Reporting |
| F6 | Allegato III CRA (testo riportato da Springlex, che cita GU L 2024/2847) – fonte secondaria, da confrontare con F1 | https://www.springlex.eu/en/packages/cra/cra-regulation/annex-3/ |
| F7 | Regolamento di esecuzione (UE) 2025/2392, descrizione tecnica delle categorie di prodotti importanti e critici | https://eur-lex.europa.eu/eli/reg_impl/2025/2392/oj/eng |
| F8 | Sintesi del Reg. 2025/2392 e del criterio della funzione principale (HSF Kramer, 2026) – fonte secondaria | https://www.hsfkramer.com/it/notes/cybersecurity/2026-posts/cyber-resilience-act-commission-clarifies-important-and-critical-product-categories |
| F9 | CEN-CENELEC, pubblicazione di EN 40000-1-1 e EN 40000-1-2 (19/11/2026) | https://www.cencenelec.eu/news-events/news/2026/en-in-the-spotlight/2026-11-19-cra-standards-en-40000-1-1-and-en-40000-1-2/ |
| F10 | Stato della normazione CRA, serie prEN 50770 basata su IEC 62443, proroga del mandato M/606 (IBF Solutions) – fonte secondaria | https://www.ibf-solutions.com/en/news-and-knowledge/technical-papers-and-news-on-ce-marking/current-status-of-standardisation-for-the-cyber-resilience-act |
| F11 | Tracker delle norme armonizzate CRA in GU UE (Cenitia, aggiornato al 21/11/2026: nessuna norma citata) – fonte secondaria | https://cenitia.com/library/cra-harmonised-standards-tracker |
| F12 | CEN-CENELEC, webinar "IEC 62443 series for CRA" (08/09/2025) | https://www.cencenelec.eu/media/CEN-CENELEC/Events/Webinars/2025/2025-09-08_webinar_unlocking_cra_iec62443-series-for-cra.pdf |
| F13 | Direttiva (UE) 2022/2555 (NIS2), EUR-Lex | https://eur-lex.europa.eu/eli/dir/2022/2555/oj |
| F14 | D.Lgs. 4 settembre 2024, n. 138 (recepimento NIS2), Gazzetta Ufficiale Serie Generale n. 230 del 1/10/2024 | https://www.gazzettaufficiale.it/eli/gu/2024/10/01/230/sg/html |
| F15 | Determinazione ACN 379907/2025 (obblighi di base, applicabile dal 15/01/2026; 18 mesi misure, 9 mesi notifica) – sintesi Cybersecurity360 | https://www.cybersecurity360.it/legal/acn-aggiorna-le-specifiche-di-base-nis2-cosa-devono-fare-i-soggetti-interessati/ |
| F16 | Determinazioni ACN 127434/2026 e 127437/2026 (termini per i nuovi soggetti 2026, fornitori rilevanti) – sintesi CMS | https://cms.law/it/ita/publication/pubblicate-le-nuove-determinazioni-acn-127434-2026-e-127437-2026 |
| F17 | Testo della Determinazione ACN 127434/2026 | https://www.dirittobancario.it/wp-content/uploads/2026/04/Determina-ACN-13-aprile-2026-n.-127434.pdf |
| F18 | Regolamento (UE) 2023/1230 (Regolamento Macchine), scheda EU-OSHA | https://osha.europa.eu/en/legislation/directive/regulation-20231230eu-machinery |
| F19 | DGUV-IFA, guida ai requisiti 1.1.9 e 1.2.1 del Regolamento Macchine (protezione dalla corruzione) | https://dguv.de/medien/ifa/en/fac/industrial-security/protection_against_corruption_119_121.pdf |
| F20 | Direttiva (UE) 2024/2853 (responsabilità per prodotti difettosi), EUR-Lex | https://eur-lex.europa.eu/eli/dir/2024/2853/oj/ita |
| F21 | D.Lgs. 6 novembre 2026, n. 211 (recepimento della Direttiva 2024/2853), Normattiva; sintesi CMS | https://www.normattiva.it/eli/id/2026/11/21/26G00231/CONSOLIDATED · https://cms.law/it/ita/publication/recepimento-della-product-liability-directive-in-italia-le-novita-del-d.-lgs.-211-2026 |
| F22 | Regolamento (UE) 2016/679 (GDPR), EUR-Lex | https://eur-lex.europa.eu/eli/reg/2016/679/oj |
| F23 | IEC 62443-3-3:2013, IEC 62443-4-1:2018, IEC 62443-4-2:2019, IEC 62443-3-2:2020 (IEC Webstore, norme a pagamento: **non consultate in testo integrale in questa task**) | https://webstore.iec.ch/en/publication/7033 · https://webstore.iec.ch/en/publication/33615 · https://webstore.iec.ch/en/publication/34421 · https://webstore.iec.ch/en/publication/30727 |

Limiti: (a) il testo integrale di articoli e allegati del CRA non era leggibile dallo strumento su EUR-Lex (pagina troncata ai considerando); i numeri di articolo citati vengono dalla conoscenza del testo pubblicato in GU L del 20/11/2024 e dalle fonti F2–F6 e vanno confrontati con F1 dal consulente legale. (b) Le norme IEC sono a pagamento: le corrispondenze con i singoli requisiti (SR/CR e relativi RE) in sezione 5 vanno verificate sul testo in T-005 e T-013. (c) Il D.Lgs. 138/2024 è citato per articolo dalla GU (F14); i termini attuali vengono dalle determinazioni ACN (F15–F17).

## 2. Calendario normativo rilevante

| Data | Evento | Fonte |
| --- | --- | --- |
| 16/10/2024 | Entrata in vigore del D.Lgs. 138/2024 (NIS2 in Italia) | F14 |
| 10/12/2024 | Entrata in vigore del CRA | F1, F2 |
| 15/01/2026 | Applicazione della Determinazione ACN 379907/2025 (obblighi di base NIS) | F15 |
| 11/06/2026 | CRA: disposizioni sugli organismi notificati (capo IV) | F1, art. 71(2) – da verificare su F1 |
| 11/09/2026 | CRA: obblighi di segnalazione (art. 14) applicabili; Single Reporting Platform ENISA operativa | F2, F3 |
| 18/11/2026 | Pubblicate EN 40000-1-1 e EN 40000-1-2 (non citate in GU UE) | F9, F10, F11 |
| 6/12/2026 – 9/12/2026 | D.Lgs. 211/2026 in vigore il 6/12; si applica ai prodotti immessi sul mercato dal 9/12/2026 (software incluso) | F21 |
| 31/12/2026 | NIS: designazione del Referente CSIRT per i soggetti inseriti nell'elenco nel 2026 | F16 |
| 1/01/2027 | NIS: notifica degli incidenti significativi di base per i soggetti inseriti nel 2026 | F16, F17 |
| 20/01/2027 | Applicazione del Regolamento Macchine (UE) 2023/1230 | F18 |
| 31/07/2027 | NIS: misure di sicurezza di base per i soggetti inseriti nel 2026 | F16, F17 |
| 11/12/2027 | CRA: applicazione di tutti gli obblighi (requisiti essenziali, valutazione di conformità, marcatura CE) | F1, F2 |

Per i soggetti NIS inseriti nell'elenco nel 2025 valgono 18 mesi (misure) e 9 mesi (notifica) dalla comunicazione di inserimento (F15, F16): la data esatta dipende da quando l'azienda ha ricevuto la comunicazione (D-02).

## 3. Scenario A – Uso interno

### 3.1 Perimetro

EasySOAP è sviluppato e usato solo all'interno dell'azienda, sui propri PC, gateway e CNC. Non è fornito ad altre persone giuridiche, nemmeno gratis.

- **CRA.** Il CRA si applica ai prodotti "messi a disposizione sul mercato", cioè forniti per distribuzione o uso nell'ambito di un'attività commerciale, a pagamento o gratis (F4, par. 10). Il software sviluppato e usato solo internamente non è messo a disposizione sul mercato. Le linee guida (F4) non contengono un paragrafo esplicito sul software "per uso proprio" (verificato sulla parte leggibile, vedi limiti): la conclusione è un'interpretazione da confermare con il consulente legale.
  - **Attenzione 1 – società del gruppo.** Fornire il software a un'altra società del gruppo (persona giuridica distinta) può costituire messa a disposizione sul mercato. Se esistono altre società, va chiarito (D-01).
  - **Attenzione 2 – fornitori e integratori.** Se il codice viene dato in licenza a terzi, anche per una piattaforma interna del terzo, chi lo licenzia lo mette sul mercato (F4, Esempio 7).
  - **Effetto indiretto.** Dall'11/12/2027 i componenti acquistati (hardware del gateway, sistema operativo, librerie commerciali, eventuale vault o PKI di terzi) dovranno essere conformi al CRA: è un criterio di acquisto.
- **NIS2.** Si applica all'**azienda** (non al software) se è un soggetto NIS: ad esempio settore "Fabbricazione" dell'allegato II del D.Lgs. 138/2024 (tra cui computer ed elettronica, apparecchiature elettriche, macchinari n.c.a., autoveicoli, altri mezzi di trasporto) con dimensione almeno media. **Non sappiamo se lo è** (D-02). EasySOAP introduce asset nel perimetro NIS (PKI OT, vault, catalogo, gateway) e contribuisce alle misure di sicurezza richieste.

### 3.2 Obblighi applicabili – Scenario A

Sigle dei responsabili come in `docs/tasks/T-001/raci.md` (DAV, IT, OT, SIC, PRO, MAN). Ruoli nuovi proposti, da aggiungere alla RACI: **RNIS** = Referente NIS / Referente CSIRT aziendale; **DPO** = responsabile della protezione dei dati o, in assenza, referente privacy; **HR** = risorse umane / relazioni sindacali; **LEG** = consulente legale.

| # | Obbligo | Fonte (articolo) | Scadenza | Impatto sul progetto | Responsabile proposto | Task collegata |
| --- | --- | --- | --- | --- | --- | --- |
| A-01 | Verificare se l'azienda è soggetto NIS (essenziale o importante), registrazione e aggiornamento annuale sulla piattaforma ACN | D.Lgs. 138/2024 artt. 3 e 7, allegati I–II (F14); Det. ACN 127437/2026 (F16) | Registrazione e aggiornamento annuale 1/1–28/2; elenco attività e servizi 1/5–30/6 | Se sì, tutti gli obblighi A-02…A-06 diventano legali e non solo buona pratica; PKI, vault, catalogo e gateway vanno nell'elenco di attività e servizi | DAV (A), RNIS (R) | T-004 (decisione), T-005 |
| A-02 | Misure di gestione del rischio cyber proporzionate e allo stato dell'arte: analisi del rischio, gestione incidenti, continuità, sicurezza della catena di approvvigionamento, sicurezza nello sviluppo e manutenzione dei sistemi con gestione delle vulnerabilità, crittografia, controllo accessi, gestione degli asset, autenticazione a più fattori | D.Lgs. 138/2024 art. 24 (F14); Det. ACN 379907/2025, allegati 1 (importanti) e 2 (essenziali) (F15) | Soggetti 2025: 18 mesi dalla comunicazione di inserimento; soggetti 2026: 31/07/2027 (F16) | EasySOAP è parte delle misure: segmentazione zone/conduit, mTLS, account per macchina, log. Le stesse misure si applicano a PKI, vault e catalogo nella DMZ | DAV (A), RNIS + SIC (R), IT/OT (C) | T-005, T-006, T-008, T-010, T-013 |
| A-03 | Notifica degli incidenti significativi al CSIRT Italia: pre-notifica entro 24 h, notifica entro 72 h, relazione finale entro un mese | D.Lgs. 138/2024 art. 25 (F14); Det. ACN 379907/2025, allegati 3–4 (F15) | Soggetti 2025: 9 mesi dalla comunicazione; soggetti 2026: dal 1/01/2027 (F16) | I log di audit firmati e l'invio al SIEM (RNF-08, T-223) devono permettere di rilevare e ricostruire un incidente sul conduit PC–CNC entro 24 h; il pacchetto diagnostico (T-224) è anche evidenza | RNIS (R), SIC (C), IT (C) | T-223, T-224 |
| A-04 | Organi di amministrazione: approvano le misure, ne sorvegliano l'attuazione, seguono formazione; sono responsabili delle violazioni | D.Lgs. 138/2024 art. 23 (F14) | Con A-02 | La nota di conformità T-004 e l'analisi T-005 vanno approvate dall'organo di amministrazione, non solo da IT/OT | DAV (A e R) | T-004, T-005, T-015 |
| A-05 | Sicurezza della catena di approvvigionamento ed elenco dei fornitori rilevanti | D.Lgs. 138/2024 art. 24 (F14); Det. ACN 127437/2026 art. 18 (F16) | Finestra annuale (2026: 15/4–31/5) | Fornitori del software intermedio SOAP, dell'hardware del gateway, dei CNC (opzioni OPC UA) sono fornitori rilevanti: servono requisiti di sicurezza nei contratti (TLS, aggiornamenti, vulnerabilità) | RNIS (R), IT/OT (C), DAV (A) | T-002 (follow-up fornitore SOAP), T-007 |
| A-06 | Sanzioni NIS: fino a 7 M€ o 1,4% del fatturato (importanti), 10 M€ o 2% (essenziali) | D.Lgs. 138/2024 art. 38 (F14) | – | Motivo per non accettare scorciatoie sulle misure (es. "continua comunque") | DAV | – |
| A-07 | Obiettivo SL-T 2 IEC 62443-3-3 per la zona del wizard, valutazione del rischio IEC 62443-3-2 | Requisito interno RNF-05; IEC 62443-3-2/3-3 (F23). Riferimento "stato dell'arte" ai sensi dell'art. 24 D.Lgs. 138/2024 | Gate G1 (T-015) | Base tecnica di A-02; vedi sezione 5 | SIC (A), `specialista-sicurezza-ot` (R), OT (C) | T-005, T-015 |
| A-08 | Non introdurre modifiche sostanziali alle macchine; nessuna alterazione di software o parametri di sicurezza del CNC; non aggirare le protezioni previste dal costruttore | Reg. (UE) 2023/1230, art. 3 (modifica sostanziale) e art. 18 (chi modifica sostanzialmente diventa fabbricante); allegato III, requisiti 1.1.9 e 1.2.1 (F18, F19) – articoli da verificare sul testo | 20/01/2027 per le macchine immesse da quella data; principio valido già oggi | Conferma il fuori ambito v1 (nessuna scrittura di parametri critici, nessun comando assi). Il trasferimento di part-program (T-307) è uso previsto ma va valutato con il costruttore; il wizard non deve disattivare protezioni del CNC (es. accettazione automatica certificati va **disattivata**, non aggirata) | DAV (A), MAN + OT (R), SIC (C) | T-215, T-307, T-114 |
| A-09 | Trattamento dei dati personali degli operatori nei log di audit (identità, orari, operazioni) e nel pacchetto diagnostico: base giuridica, informativa, minimizzazione, conservazione (RNF-08: 12 mesi) | GDPR artt. 5, 6, 13, 25, 32, 35 (F22) | Prima del pilota F2 (T-228) | Campi del log e durata di conservazione da definire con il DPO; eventuale DPIA | DPO (R), DAV (A), SIC (C) | T-223, T-224, T-228 |
| A-10 | Controllo a distanza dei lavoratori: i log che tracciano le azioni dell'operatore possono richiedere accordo sindacale o autorizzazione dell'Ispettorato | L. 300/1970 (Statuto dei lavoratori) art. 4 – **da verificare con LEG e HR** | Prima del pilota F2 | Può limitare quali dati dell'operatore si registrano e come si usano; meglio identificare la postazione e il profilo d'uso, e l'operatore solo dove serve (presenza fisica) | HR + LEG (R), DAV (A), DPO (C) | T-223, T-215, T-228 |
| A-11 | Componenti acquistati conformi al CRA (marcatura CE, periodo di supporto dichiarato) | Reg. (UE) 2024/2847, artt. 13 e 28–30 (F1) | Per i prodotti immessi dall'11/12/2027 | Criterio di scelta dell'hardware del gateway, di eventuali vault/PKI commerciali, delle librerie commerciali | IT/OT (R), SIC (C) | T-007, T-008, T-010, T-012 |

## 4. Scenario B – Prodotto immesso sul mercato UE

### 4.1 Perimetro

EasySOAP (wizard, agente, plugin, profili macchina, catalogo, eventualmente gateway) è fornito ad altre aziende nell'UE, a pagamento o gratis nell'ambito di un'attività commerciale (ad esempio insieme a macchine o servizi, o con supporto a pagamento). È "attività commerciale" anche la fornitura gratuita in un contesto d'impresa; si valuta caso per caso (F4, parr. 40–41, che richiamano il considerando 15 e la Blue Guide). L'azienda diventa **fabbricante** ai sensi del CRA.

Note di perimetro:

- **Software open source gratuito** pubblicato da una persona giuridica che offre anche una versione a pagamento: la versione gratuita ricade negli obblighi da "steward" (F5). Non è uno scenario previsto, ma va considerato se si pensa a una "community edition".
- **Servizi centrali erogati dal fornitore (SaaS).** Se catalogo, PKI o vault vengono ospitati e gestiti dal fornitore per i clienti, possono diventare "soluzione di trattamento dati da remoto" del prodotto (CRA) e il fornitore può ricadere nella NIS2 come fornitore di servizi gestiti (allegato I, "Gestione dei servizi TIC – B2B"). Le linee guida chiariscono che i sistemi interni del fabbricante, come la catena CI/CD e l'infrastruttura di distribuzione degli aggiornamenti, non sono trattamento dati da remoto (F5). Raccomandazione: servizi centrali installati e gestiti dal cliente nella sua DMZ, come già prevede la specifica (D-09).
- **Prodotti già immessi prima dell'11/12/2027**: l'art. 14 (segnalazioni) si applica anche a loro (art. 69(3), da verificare su F1). Se si vende o regala anche una sola copia prima del 2027, l'obbligo di segnalazione vale da subito.

### 4.2 Classificazione CRA proposta

**Proposta: prodotto con elementi digitali di categoria predefinita** (né "importante" dell'allegato III né "critico" dell'allegato IV).

**Criterio.** La classe dipende dalla **funzione principale** (core functionality) del prodotto. Integrare un componente che rientra in una categoria importante non riclassifica da solo l'intero prodotto, e un prodotto non entra in una categoria solo perché svolge qualche funzione affine (Reg. di esecuzione 2025/2392, F7, sintesi F8; art. 7(1) CRA). Il fabbricante deve comunque valutare la sicurezza dell'intero prodotto, componenti compresi.

**Funzione principale di EasySOAP**: collegare un PC o un gateway a un CNC, leggere stato, allarmi, contatori e trasferire programmi, tramite plugin di protocollo. Questa funzione non compare nell'allegato III né nell'allegato IV (F6).

Confronto con le categorie dell'allegato III vicine (F6):

| Categoria allegato III | Classe | Pertinenza per EasySOAP | Valutazione |
| --- | --- | --- | --- |
| Sistemi di gestione delle identità e software/hardware di gestione degli accessi privilegiati (punto 1) | I | Il catalogo approva connessioni; il **vault** custodisce e consegna credenziali applicative per macchina | Il catalogo non è un sistema di gestione identità come funzione principale. Il **vault**, se fornito come componente proprio o venduto a parte, rischia di essere "gestione accessi privilegiati" o "password manager" (punto 3, che il Reg. 2025/2392 estende alle soluzioni aziendali, F8). **Rischio medio** |
| Password manager (punto 3) | I | Vault | Come sopra |
| Prodotti con funzione VPN (punto 5) | I | L'agente crea canali TLS/mTLS verso gateway e CNC | Il TLS applicativo non è una funzione VPN (nessun tunnel di rete generico). Rischio basso, da mantenere tale: **nessun tunnel IP generico** nel prodotto |
| Sistemi di gestione della rete (punto 6) | I | Il catalogo mostra lo stato delle connessioni | Non gestisce dispositivi di rete né la loro configurazione (la specifica vieta di toccare switch, firewall e VLAN). Rischio basso |
| SIEM (punto 7) | I | Log di audit inviati a un SIEM esterno | EasySOAP produce log, non è un SIEM. Rischio basso |
| Software di infrastruttura a chiave pubblica e di emissione di certificati digitali (punto 9) | I | PKI OT ed enrollment EST | Se il prodotto **include e distribuisce** una CA o un server EST propri, quel componente è software PKI. Se venduto separatamente è classe I a sé; se integrato, non riclassifica il prodotto (F8) ma va valutato. **Rischio medio-alto** |
| Interfacce di rete fisiche e virtuali (punto 10); router e switch (punto 12) | I | Gateway di cella | Solo se il gateway è venduto come appliance di rete. Rischio da valutare con D-03 |
| Firewall, sistemi di rilevamento e prevenzione delle intrusioni (classe II, punto 2) | II | Gateway di cella "firewall deny by default" | Se il gateway è commercializzato come firewall o la sua destinazione d'uso dichiarata è filtrare il traffico, rischia la classe II con valutazione obbligatoria da organismo notificato. **Rischio alto** se il gateway diventa prodotto |

**Conseguenze della classe (art. 32 CRA, da verificare su F1):**

- Predefinita: autovalutazione, modulo A (controllo interno).
- Importante classe I: modulo A solo se si applicano integralmente norme armonizzate, specifiche comuni o schemi di certificazione europei; altrimenti valutazione di terza parte (moduli B+C o H). Oggi **nessuna norma armonizzata CRA è citata in GU** (F10, F11): un componente di classe I richiederebbe di fatto un organismo notificato.
- Importante classe II: valutazione di terza parte obbligatoria (B+C, H o schema europeo di certificazione).

**Raccomandazione sulla classificazione.**

1. Mantenere la funzione principale dichiarata come "connettività industriale verso CNC" in destinazione d'uso, documentazione, materiale commerciale e nome del prodotto.
2. **PKI ed EST**: il prodotto si integra con la PKI del cliente tramite interfacce standard (EST RFC 7030, OCSP/CRL). Per il proprio stabilimento si usa una CA di terzi o open source configurata da IT/OT (T-008). Non distribuire una CA come parte del prodotto.
3. **Vault**: integrazione con il vault di segreti del cliente tramite un connettore; nessun vault proprio nel prodotto (T-010, T-204).
4. **Gateway di cella**: due opzioni da decidere (D-03). (a) Il gateway è un "gateway di protocollo" che termina il TLS e ospita i driver, e il filtraggio di rete è affidato al firewall del cliente (prodotto di terzi già conforme); (b) il gateway include il firewall ed è un prodotto separato, accettando la possibile classe II e la valutazione di terza parte. Con l'opzione (a) la regola "deny by default" resta obbligatoria, ma è realizzata dal firewall di cella del cliente o dal sistema operativo del gateway configurato da IT/OT, e il prodotto non si presenta come firewall.
5. Riesaminare la classificazione a ogni modifica della destinazione d'uso e prima della dichiarazione di conformità, sul testo degli allegati del Reg. 2025/2392 (non letto in dettaglio in questa task: descrizioni dei punti 1, 3, 9 e della classe II da verificare su F7).

### 4.3 Obblighi applicabili – Scenario B (in aggiunta a quelli dello scenario A)

Gli obblighi A-01…A-11 restano validi per l'azienda come utilizzatrice del proprio software. Nuovo ruolo proposto: **PSIRT** = gruppo di risposta alle vulnerabilità del prodotto, con un referente e un sostituto reperibili per la scadenza delle 24 h.

| # | Obbligo | Fonte (articolo) | Scadenza | Impatto sul progetto | Responsabile proposto | Task collegata |
| --- | --- | --- | --- | --- | --- | --- |
| B-01 | Requisiti essenziali di cybersicurezza del prodotto (allegato I, parte I): niente vulnerabilità note sfruttabili, configurazione sicura per impostazione predefinita, aggiornamenti di sicurezza (automatici per default, con possibilità di disattivarli), protezione da accessi non autorizzati, riservatezza e integrità, minimizzazione dei dati, disponibilità, superficie di attacco ridotta, registrazione degli eventi, cancellazione sicura dei dati | CRA art. 6, art. 13(1), allegato I parte I (F1) | 11/12/2027 | Guida l'intero progetto: coincide in gran parte con SL-C 2 IEC 62443-4-2 (sezione 5). Da aggiungere: funzione di **cancellazione sicura** di certificati, credenziali e profili alla dismissione del PC; aggiornamenti di sicurezza separabili da quelli funzionali | `architetto-software` (R progetto), SIC (A), `specialista-sicurezza-ot` (verifica) | T-011, T-102, T-221, T-222, T-224 |
| B-02 | Valutazione del rischio di cybersicurezza **del prodotto**, documentata e aggiornata per tutto il periodo di supporto | CRA art. 13(2)–(4) (F1) | 11/12/2027 (da avviare ora) | Diversa dalla valutazione di sistema T-005 (che riguarda lo stabilimento): serve il threat model del prodotto nel processo T-013 | `specialista-sicurezza-ot` (R), `architetto-software` (C) | T-013, T-005 |
| B-03 | Due diligence sui componenti di terze parti, open source inclusi; segnalazione delle vulnerabilità trovate al manutentore del componente | CRA art. 13(5) e 13(6) (F1); linee guida F4/F5 | 11/12/2027 | Politica di scelta delle dipendenze (licenza, manutenzione, storico vulnerabilità), SBOM in CI | `devops-engineer` (R), `specialista-sicurezza-ot` (A) | T-012, T-013 |
| B-04 | Gestione delle vulnerabilità (allegato I, parte II): SBOM, correzione senza ritardo, test regolari, divulgazione delle vulnerabilità corrette, politica di divulgazione coordinata, punto di contatto per le segnalazioni, distribuzione sicura e gratuita degli aggiornamenti | CRA art. 13(8), allegato I parte II (F1) | 11/12/2027 | Processo PSIRT, `security.txt` o pagina equivalente, canale di aggiornamento firmato con rollback (già previsto in T-222) | PSIRT (R), `devops-engineer` (R tecnico), DAV (A) | T-013, T-012, T-222 |
| B-05 | Periodo di supporto di almeno 5 anni (salvo uso previsto più breve), dichiarato all'acquisto; aggiornamenti di sicurezza disponibili per almeno 10 anni dal rilascio o per il periodo di supporto | CRA art. 13(8)–(9), art. 13(19) (F1) – da verificare | 11/12/2027 | In OT la vita utile di PC e gateway è lunga: va scelta una politica LTS e un elenco ristretto di sistemi operativi supportati (requisito "sistemi diversi" di Davide). Ogni sistema operativo in più moltiplica i costi di supporto | DAV (A), `architetto-software` (R) | T-011, T-012 |
| B-06 | Segnalazione di vulnerabilità attivamente sfruttate e di incidenti gravi tramite Single Reporting Platform (CSIRT Italia + ENISA): preallarme 24 h, notifica 72 h, relazione finale entro 14 giorni dalla correzione (vulnerabilità) o un mese (incidenti); informazione agli utilizzatori | CRA art. 14 e art. 16 (F1, F3); art. 69(3) per i prodotti già immessi | **Già applicabile dall'11/09/2026**, dalla prima immissione | Serve un PSIRT reperibile prima di fornire la prima copia a un'altra azienda; l'agente deve poter ricevere avvisi e aggiornamenti urgenti | PSIRT (R), RNIS (C), DAV (A) | T-013 |
| B-07 | Valutazione di conformità secondo la classe (sezione 4.2) | CRA art. 32 (F1) | 11/12/2027 | Categoria predefinita: modulo A. Se il gateway o la PKI entrano nel prodotto con funzione principale propria: organismo notificato (tempi e costi) | DAV (A), SIC (R), LEG (C) | T-226 (pentest come evidenza), T-013 |
| B-08 | Documentazione tecnica (allegato VII) conservata 10 anni | CRA art. 31, art. 13(13), allegato VII (F1) | 11/12/2027 | Struttura documentale da definire ora: architettura, valutazione del rischio, SBOM, rapporti di test, procedure di vulnerabilità. I deliverable `docs/tasks/` sono la base | `pm-orchestratore` (R raccolta), `architetto-software` + `specialista-sicurezza-ot` (C) | T-011, T-013, T-115, T-226 |
| B-09 | Dichiarazione UE di conformità, marcatura CE, informazioni e istruzioni per l'utilizzatore (allegato II), identificazione del fabbricante e indirizzo di contatto, data di fine supporto | CRA artt. 13(15)–(19), 28, 29, 30, allegati II e V (F1) | 11/12/2027 | Le istruzioni per IT/OT del cliente (zone, PKI, vault, messa in servizio sicura) diventano parte obbligatoria del prodotto | DAV (A), `pm-orchestratore` (R), `ux-designer` (C) | T-227 |
| B-10 | Sanzioni CRA: fino a 15 M€ o 2,5% del fatturato mondiale per violazione dei requisiti essenziali e degli artt. 13–14; importi minori per altre violazioni | CRA art. 64 (F1) – importi da verificare | 11/12/2027 (per l'art. 14 già ora) | Motivo per pianificare B-01…B-09 dentro le fasi esistenti e non dopo | DAV | – |
| B-11 | Responsabilità per danno da prodotti difettosi: il software è prodotto; si valutano interconnessione, requisiti di cybersicurezza, aggiornamenti; obbligo di garantire gli aggiornamenti necessari alla sicurezza | Dir. (UE) 2024/2853 (F20); D.Lgs. 211/2026, artt. 114–127 Codice del consumo come sostituiti (F21) | Prodotti immessi **dal 9/12/2026** | Una vulnerabilità non corretta può diventare "difetto". Rafforza B-04/B-05 e la tracciabilità delle versioni | LEG (R), DAV (A) | T-013, T-222 |
| B-12 | Requisiti di sicurezza richiesti dai clienti soggetti NIS2 per la propria catena di approvvigionamento (prove di sviluppo sicuro, SBOM, gestione vulnerabilità, livelli di sicurezza dei componenti) | D.Lgs. 138/2024 art. 24 (F14) applicato ai clienti; Dir. (UE) 2022/2555 art. 21(2)(d) e 21(3) (F13) | Già oggi (requisito contrattuale dei clienti) | Una certificazione IEC 62443-4-1 e una dichiarazione di SL-C per i componenti 4-2 sono argomenti di vendita forti nel settore | DAV (A), SIC (R) | T-013, T-226 |
| B-13 | NIS2 per il fornitore: solo se l'azienda è già soggetto NIS o se eroga servizi gestiti (es. catalogo/PKI/vault ospitati per i clienti) | D.Lgs. 138/2024 allegato I, "Gestione dei servizi TIC (B2B)" (F14) | Al momento dell'avvio del servizio | Evitare il modello SaaS per i servizi centrali, salvo decisione esplicita (D-09) | DAV (A), LEG (C) | T-011 |
| B-14 | Regolamento Macchine: EasySOAP **non** è un componente di sicurezza né software che svolge funzioni di sicurezza (allegato I, parte B), purché non scriva parametri di sicurezza né comandi movimenti. Se fornito da un costruttore di macchine insieme alla macchina, contribuisce ai requisiti 1.1.9 e 1.2.1 della macchina (collegare un dispositivo non deve creare situazioni pericolose; resistenza a tentativi malevoli ragionevolmente prevedibili) | Reg. (UE) 2023/1230, allegato I parte B, allegato III 1.1.9 e 1.2.1 (F18, F19) – da verificare | 20/01/2027 | Mantenere nel prodotto il vincolo del fuori ambito v1 e documentarlo nella destinazione d'uso; fornire ai costruttori le informazioni per la loro valutazione | DAV (A), `architetto-software` (R), MAN (C) | T-011, T-307 |
| B-15 | Trattamento di dati personali dei clienti nei pacchetti diagnostici inviati al supporto del fornitore: accordo di nomina a responsabile del trattamento | GDPR art. 28 (F22) | Prima del primo contratto di supporto | Il pacchetto diagnostico (T-224) deve già togliere credenziali e certificati; aggiungere la pseudonimizzazione dell'identità operatore | DPO (R), LEG (C) | T-224 |

## 5. SL-T 2 (IEC 62443-3-3) e SL-C 2 (IEC 62443-4-2) per i componenti

### 5.1 Obiettivo confermato

- **Sistema (IEC 62443-3-3, RNF-05)**: SL-T 2 per la zona del wizard (PC operatore, gateway di cella) e per i conduit PC–gateway e PC–DMZ. SL 2 corrisponde alla protezione da violazioni intenzionali con mezzi semplici, poche risorse, competenze generiche e bassa motivazione (definizione IEC 62443-3-3, F23). Le SL-T definitive per ogni zona (comprese DMZ con PKI e vault, e zone di cella con protocolli non cifrati) le assegna **T-005**; questa nota propone SL-T 2 come base, con verifica in T-005 se la zona PKI/vault richieda SL-T 3 per FR1 e FR3 (la compromissione della CA intermedia vale per tutti i reparti).
- **Componenti (IEC 62443-4-2)**: SL-C 2 per ciascun componente, perché una zona SL-T 2 si può ottenere con componenti di capacità inferiore solo con contromisure compensative, che nel modello zero-touch non sono gestibili per ogni cella.
- **Processo (IEC 62443-4-1)**: livello di maturità ML2 (processo documentato e seguito) da F0/F1; ML3 (processo definito, ripetibile e misurato a livello di organizzazione) prima dell'eventuale immissione sul mercato. Certificazione di terza parte del processo (es. schemi ISASecure SDLA o IECEE) facoltativa, decisione D-06.

### 5.2 Tipi di componente IEC 62443-4-2

| Componente | Tipo IEC 62443-4-2 | SL-C proposto | Requisiti di componente più rilevanti (da verificare sul testo, F23) |
| --- | --- | --- | --- |
| Wizard (interfaccia operatore) | Applicazione software (SAR) | 2 | CR 1.1/RE1 identificazione univoca degli utenti umani (qui via account Windows); CR 2.1 applicazione delle autorizzazioni per profilo d'uso; nessuna credenziale mostrata; nessuna scelta che abbassi la sicurezza |
| Agente (servizio Windows o demone Linux) + plugin | Applicazione software (SAR) su dispositivo host | 2 | CR 1.2 autenticazione dei processi software e dei dispositivi (certificato del PC); CR 1.5 gestione degli autenticatori; CR 1.8/1.9 certificati PKI e robustezza dell'autenticazione a chiave pubblica; CR 2.8 eventi verificabili; CR 3.1 integrità delle comunicazioni; CR 3.4 integrità del software e delle informazioni (firma dei plugin e dei profili); CR 3.5 validazione degli input (parser XML); CR 4.1 riservatezza; CR 4.3 crittografia; CR 7.1 protezione dal DoS (limiti di frequenza verso il CNC); CR 7.7 funzionalità minima; SAR 3.2 protezione da codice malevolo (coordinata con l'EDR aziendale) |
| API locale (REST su localhost o named pipe) | Parte dell'agente (SAR) | 2 | CR 1.2 autenticazione delle applicazioni chiamanti (token); CR 2.1 autorizzazione per entità del modello dati; CR 3.5 validazione input |
| PC operatore (Windows, TPM) | Dispositivo host (HDR) – **componente del cliente o dell'azienda, non del prodotto** | 2 richiesto come prerequisito | Chiavi non esportabili nel TPM (CR 1.5 con supporto hardware); HDR 3.10 aggiornamenti; HDR 3.14 integrità del processo di avvio. Il prodotto dichiara questi prerequisiti nelle istruzioni (B-09) |
| Gateway di cella | Dispositivo di rete (NDR) e dispositivo host (HDR) | 2 | NDR 5.2 protezione del confine di zona con deny by default; NDR 1.13 accesso da reti non fidate; CR 7.6 impostazioni di rete e sicurezza; HDR/NDR 3.10 aggiornamenti firmati; 3.11 resistenza alla manomissione fisica (armadio di cella); 3.12–3.13 radici di fiducia del fornitore e del proprietario; 3.14 avvio sicuro |
| Catalogo, servizio EST, connettore vault, server aggiornamenti (DMZ) | Applicazioni software (SAR) su host del cliente | 2 (valutare 3 per FR1/FR3 su EST e PKI, in T-005/T-008) | CR 1.1–1.3 identificazione e gestione account degli amministratori IT/OT con MFA; CR 2.8–2.9 audit e capacità di memorizzazione; CR 3.4 integrità; CR 6.1 accessibilità dei log; CR 7.3 backup |
| Profili macchina | Dati firmati gestiti come software (CR 3.4) | – | Firma e verifica prima dell'uso; impronta WSDL per versione del prodotto intermedio (vedi T-002) |

### 5.3 Requisiti di sistema IEC 62443-3-3 SL 2 a più forte impatto sul progetto

Corrispondenza con la tabella FR1–FR7 della specifica. Da verificare voce per voce in T-005 (i RE indicati sono quelli che, a memoria del testo, entrano a SL 2).

| FR | Requisiti SL 2 a impatto | Dove si realizzano |
| --- | --- | --- |
| FR1 | SR 1.1 RE1 identificazione univoca degli utenti umani; SR 1.2 autenticazione dei dispositivi e dei processi; SR 1.8 certificati PKI; SR 1.9 robustezza dell'autenticazione a chiave pubblica; SR 1.13 RE1 approvazione esplicita degli accessi da reti non fidate | T-008, T-009, T-103, T-107, T-202 |
| FR2 | SR 2.1 RE1/RE2 autorizzazione per tutti gli utenti e associazione permessi–ruoli (profili d'uso); SR 2.8–2.12 audit, marcatura temporale sincronizzata | T-202, T-214, T-215, T-223 |
| FR3 | SR 3.1 integrità delle comunicazioni; SR 3.2 RE1 protezione dal codice malevolo sui punti di ingresso; SR 3.4 integrità del software e delle informazioni; SR 3.5 validazione degli input | T-104, T-108, T-221, T-222 |
| FR4 | SR 4.1 RE1 riservatezza in transito su reti non fidate; SR 4.2 persistenza delle informazioni (cancellazione); SR 4.3 crittografia conforme a norme riconosciute | T-105, T-220, B-01 (cancellazione sicura) |
| FR5 | SR 5.1 segmentazione; SR 5.2 RE1 deny by default ai confini di zona | T-005, T-006, T-219 |
| FR6 | SR 6.1 accessibilità dei log; SR 6.2 monitoraggio continuo | T-223 |
| FR7 | SR 7.1 RE1 gestione dei carichi di comunicazione; SR 7.3 backup; SR 7.6 impostazioni di rete e sicurezza; SR 7.7 funzionalità minima; SR 7.8 inventario dei componenti | T-208, T-210, T-003 |

### 5.4 IEC 62443 e presunzione di conformità CRA

- Oggi **nessuna norma armonizzata CRA è citata nella Gazzetta ufficiale UE** (F11, aggiornato al 21/11/2026; F10). EN 40000-1-1 e EN 40000-1-2 sono pubblicate dal 18/11/2026 ma, secondo F10, solo prEN 40000-1-3 è previsto per la citazione in GU. Il mandato M/606 è stato prorogato di tre mesi per le norme di prodotto e alcune orizzontali (decisione C(2026) 7861 del 10/11/2026, F10).
- **IEC 62443-4-1 e 4-2 non danno presunzione di conformità** al CRA e, secondo F10, è improbabile che vengano citate in GU anche con gli emendamenti in preparazione. La serie prEN 50770 per prodotti OT (firewall, gestione di rete, interfacce, VPN, router/switch, SIEM) è basata su IEC 62443 ed è in sviluppo (F10, fonte secondaria). IEC 62443 resta il riferimento tecnico principale per l'OT e il metodo di analisi del rischio di 4-1 è ripreso nei lavori EN 50770 (F10, F12).
- Conseguenza: nello scenario B con categoria predefinita, il modulo A non richiede norme armonizzate. Si dimostra la conformità con la documentazione tecnica: una tabella di corrispondenza allegato I CRA ↔ IEC 62443-4-1/4-2 ↔ EN 40000-1-2 è il modo più efficiente. Va preparata in T-013 (proposta di sotto-attività, vedi rapporto).

## 6. Raccomandazioni di progetto (per non precludere lo scenario B)

Valgono anche nello scenario A: sono buona pratica IEC 62443 e misure NIS2. Il costo è basso se fatte ora.

| # | Raccomandazione | Riferimento | Task |
| --- | --- | --- | --- |
| R-01 | Applicare IEC 62443-4-1 da subito con evidenze conservate (threat model, revisioni, test, decisioni): sono la base della documentazione tecnica allegato VII | CRA art. 13(2), art. 31; IEC 62443-4-1 | T-013 |
| R-02 | SBOM generata in CI a ogni build (formato CycloneDX o SPDX), firmata e archiviata con il rilascio; monitoraggio automatico delle vulnerabilità delle dipendenze | CRA allegato I parte II(1); art. 13(5) | T-012, T-013 |
| R-03 | Sicuro per impostazione predefinita: nessuna password predefinita, HTTP in chiaro disattivato fuori dalla cella, TLS 1.2+, nessun "continua comunque", porte e funzioni non usate disattivate | CRA allegato I parte I(2)(b),(j); SR 7.7 | T-105, T-220, T-221 |
| R-04 | Aggiornamenti firmati, automatici per default con possibilità di disattivazione documentata, rilascio a ondate e rollback; aggiornamenti di sicurezza separabili da quelli funzionali; profili macchina firmati nello stesso canale | CRA allegato I parte I(2)(c), parte II(8) | T-222 |
| R-05 | Le funzioni di scrittura (invio programmi) possono essere presenti ma disattivate: se la valutazione del rischio iniziale ne copre l'attivazione, attivarle con un aggiornamento non è una modifica sostanziale | F4, Esempio 43 | T-307, T-013 |
| R-06 | PKI e vault come integrazioni tramite interfacce standard (EST, OCSP/CRL, API del vault), non componenti propri del prodotto | Sezione 4.2; Allegato III punti 1, 3, 9 | T-008, T-009, T-010, T-204 |
| R-07 | Gateway: separare logicamente la funzione "gateway di protocollo" dal filtraggio di rete, in attesa di D-03 | Allegato III classe II punto 2 | T-007, T-219 |
| R-08 | Nessun legame con un singolo cliente nel codice: configurazione, profili e politiche fuori dal codice; nessun indirizzo, nome o segreto aziendale nel repository | CRA allegato I; regole del repository | T-011, T-111 |
| R-09 | Nessuna telemetria verso il fornitore e servizi centrali installati presso il cliente; se in futuro si offre un servizio ospitato, rivalutare CRA (trattamento dati da remoto) e NIS2 (servizi gestiti) | F5; D.Lgs. 138/2024 allegato I | T-011 |
| R-10 | Funzione di dismissione: cancellazione sicura di certificati, credenziali, profili e log locali, con revoca del certificato nel catalogo | CRA allegato I parte I(2)(m); SR 4.2 | Nuova sotto-attività in T-101/T-202 (proposta) |
| R-11 | Elenco ristretto e dichiarato di sistemi operativi supportati con date di fine supporto allineate a quelle del sistema operativo; nessun supporto a sistemi operativi senza aggiornamenti di sicurezza | CRA art. 13(8); requisito "sistemi diversi" di Davide | T-011, T-012 |
| R-12 | Processo PSIRT con punto di contatto pubblico, politica di divulgazione coordinata e procedura per la Single Reporting Platform (24 h) pronto **prima** della prima fornitura a terzi | CRA art. 13(17), art. 14 | T-013 |
| R-13 | Log di audit: registrare eventi di sicurezza senza contenuto dei part-program e con identità dell'operatore solo dove serve (presenza fisica); durata configurabile dal cliente | CRA allegato I parte I(2)(g),(l); GDPR art. 25; L. 300/1970 art. 4 | T-223 |
| R-14 | Mantenere i limiti del fuori ambito v1 (nessuna scrittura di parametri critici, nessun comando assi) come vincolo di destinazione d'uso documentato | Reg. 2023/1230 allegato III 1.1.9, 1.2.1 | T-011 |
| R-15 | Pentest indipendente (T-226) con ambito che copra anche i requisiti dell'allegato I, così da usarlo come evidenza nella documentazione tecnica | CRA allegato I parte II(3) | T-115, T-226 |

## 7. Punti che restano decisione di Davide

| # | Decisione | Opzioni | Raccomandazione tecnica | Impatto se rimandata |
| --- | --- | --- | --- | --- |
| D-01 | Destinazione d'uso: uso interno (A) o prodotto (B); in caso di B, quando avverrà la prima fornitura a terzi; esistono altre società del gruppo che lo useranno | A / B / A ora con B possibile | Progettare come B (sezione 6), decidere entro il gate G2 (T-116) | Se B arriva tardi senza R-01…R-12, servono rifacimenti di processo e documentazione |
| D-02 | L'azienda è soggetto NIS (essenziale o importante)? Quando ha ricevuto la comunicazione di inserimento? Chi è il Referente CSIRT? | Sì / No / da verificare | Verificare subito con IT e consulente | Scadenze di misure e notifica indeterminate |
| D-03 | Gateway di cella: gateway di protocollo con firewall di terzi, oppure appliance con firewall integrato | (a) / (b) | (a) per lo scenario B | (b) può richiedere organismo notificato (classe II) |
| D-04 | PKI e vault: riuso di prodotti esistenti o di terzi (raccomandato) oppure sviluppo proprio | Riuso / sviluppo | Riuso | Lo sviluppo proprio porta componenti di classe I |
| D-05 | Periodo di supporto e sistemi operativi supportati | ≥ 5 anni; elenco SO | 5 anni minimo, LTS; elenco ristretto | Costo di supporto non stimabile |
| D-06 | Certificazione di terza parte IEC 62443-4-1 (processo) e 4-2 (componenti) | Sì / No / più avanti | Valutare dopo il pilota F2, se B | Nessun obbligo di legge; incide sulla vendita a clienti NIS2 |
| D-07 | Conferma di SL-T 2 come obiettivo e accettazione di eventuali SL-T 3 per le zone PKI/vault se T-005 lo indica | SL-T 2 / 2 con eccezioni | SL-T 2 con valutazione specifica in T-005 | – |
| D-08 | Incarico a un consulente legale per validare questa analisi (CRA, NIS2, D.Lgs. 211/2026, Statuto dei lavoratori) | Sì / No | Sì, prima di qualsiasi fornitura a terzi | Rischio di interpretazioni errate |
| D-09 | Servizi centrali solo presso il cliente oppure anche come servizio ospitato dal fornitore | Presso il cliente / SaaS | Presso il cliente | SaaS porta CRA (trattamento remoto) e possibile NIS2 come fornitore di servizi gestiti |
| D-10 | Dati dell'operatore nei log: quali campi, durata (RNF-08: 12 mesi), coinvolgimento di DPO, HR e rappresentanze sindacali | – | Minimizzare; decidere prima del pilota | Possibile blocco del pilota F2 |

## 8. Ipotesi fatte (da confermare)

- L'azienda ha sede e stabilimenti in Italia e non è un costruttore di macchine. Se lo fosse e fornisse EasySOAP con le macchine, si è nello scenario B e B-14 diventa centrale.
- La v1 resta nel perimetro della specifica: niente scrittura di parametri critici, niente comandi di movimento.
- I numeri di articolo del CRA e del Regolamento Macchine indicati come "da verificare" vanno confrontati con il testo ufficiale (limite (a) della sezione 1).
- La corrispondenza SR/CR ↔ SL della sezione 5 si basa sulla conoscenza delle norme, non sul testo consultato (norme a pagamento).
