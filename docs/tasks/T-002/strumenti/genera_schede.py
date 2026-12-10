#!/usr/bin/env python3
"""Genera le schede T-002 (una per famiglia) dal database controlli CNC.

Uso (dalla radice del repository):
  python3 -I docs/tasks/T-002/strumenti/genera_schede.py data/cnc_controls_db.json docs/tasks/T-002/schede
I dati vengono dal db; le valutazioni per famiglia sono nel dizionario HAND.
"""
import json
import sys
from pathlib import Path

DB = Path(sys.argv[1])
OUT = Path(sys.argv[2])
d = json.loads(DB.read_text(encoding="utf-8"))
SRC = d["sources"]


def esc(v):
    v = (v or "").strip()
    return v.replace("|", "\\|") if v else "—"


def srcs(keys):
    return ", ".join(f"`{k}`" for k in keys) if keys else "nessuna fonte nel db"


# Valutazioni scritte a mano per famiglia. Ogni affermazione rimanda a un
# campo del db (interfaccia n, confidenza) oppure è marcata come ipotesi.
HAND = {
"fanuc-0i-30i": dict(
  soap_note="L'unico software FANUC su PC censito è *FANUC MTConnect Server*, che gira su un PC/IPC Windows vicino alla macchina e parla FOCAS con il CNC (interfaccia 2, `notes`/`option_required`, conf. A, `FANUC_MTC`): conferma che con FANUC il dato passa spesso da un software su PC, ma quel prodotto espone MTConnect, non SOAP.",
  ops=[
    ("Lettura stato macchina", "FOCAS2 – `access` \"stato\" (conf. B); MTConnect Server – sola lettura (conf. A, insieme dei dati non dettagliato nel db); OPC UA – \"Lettura (dedotto)\" (conf. D)"),
    ("Lettura allarmi", "Non esplicitato nel db per nessuna interfaccia – da verificare con FANUC Italia"),
    ("Contapezzi", "Non esplicitato. FOCAS2 legge \"variabili macro, parametri\" (conf. B): in quale variabile o parametro il costruttore tiene il contapezzi è da chiedere al costruttore della macchina"),
    ("Lettura parametri", "FOCAS2 – \"parametri\", anche PMC (conf. B)"),
    ("Invio programma al CNC", "FOCAS2 – lettura/scrittura \"programmi\" (conf. B); RS-232 / DNC seriale – \"Trasferimento programmi / DNC\" (conf. C)"),
    ("Ricezione programma dal CNC", "Come sopra: FOCAS2 (conf. B), RS-232 (conf. C)"),
  ],
  sec_eval="Nessuna interfaccia con cifratura o autenticazione confermata: FOCAS2 senza autenticazione e senza cifratura (conf. B), MTConnect Server senza autenticazione (conf. A), OPC UA con autenticazione e sicurezza \"Da verificare\" (conf. D). Per SL 2 il collegamento passa obbligatoriamente dal gateway di cella (deny by default, TLS verso il PC). Vincolo operativo: l'Embedded Ethernet usa la CPU del CNC e accetta al massimo 5 client (`max_clients`, `notes`, conf. B): il plugin deve limitare la frequenza di polling.",
  ask=[
    "Manutenzione: serie e modello esatti, versione software (schermata di sistema), presenza di Embedded Ethernet o (Fast) Ethernet Board, stato del parametro 14779#0.",
    "FANUC Italia: codice, prerequisiti e costo dell'opzione OPC UA Server; meccanismi di autenticazione e security policy supportati; disponibilità allarmi e contapezzi via OPC UA o FOCAS.",
    "Costruttore della macchina: esiste un servizio SOAP (HMI, PC di bordo, software di supervisione)? Con quale WSDL? Dove è memorizzato il contapezzi?",
  ]),
"siemens-840dsl-828d": dict(
  soap_note="Sull'840D sl con PCU/IPC il controllo include un PC (interfaccia 1, `notes`, conf. A): è una piattaforma su cui un software del costruttore della macchina potrebbe esporre un servizio di rete. **Ipotesi**, senza evidenza nel db.",
  ops=[
    ("Lettura stato macchina", "OPC UA – \"variabili NC/PLC\" (conf. A); S7 – aree PLC, \"dati NC limitati\" (conf. C)"),
    ("Lettura allarmi", "OPC UA – \"allarmi\" (conf. A)"),
    ("Contapezzi", "Non esplicitato: da verificare con il costruttore della macchina quale variabile NC/PLC lo contiene (leggibile poi via OPC UA)"),
    ("Lettura parametri", "OPC UA – lettura/scrittura \"variabili NC/PLC\" (conf. A); i parametri macchina non sono citati esplicitamente"),
    ("Invio programma al CNC", "OPC UA – \"trasferimento file\" (conf. A); SMB/CIFS – \"Trasferimento programmi\" (conf. C)"),
    ("Ricezione programma dal CNC", "Come sopra: OPC UA (conf. A), SMB (conf. C)"),
  ],
  sec_eval="Il server OPC UA offre Basic256Sha256 con Sign/SignAndEncrypt, utente/password e utenti con certificato; accesso anonimo disattivato di default (conf. A, `SIE_OPCUA`). Due attenzioni dai default documentati: (1) \"accetta certificati automaticamente\" è **attivo** di default e va disattivato in messa in servizio (checklist IT/OT); (2) il server offre anche Basic128Rsa15 e Basic256, che il profilo macchina deve escludere imponendo almeno Basic256Sha256 (coerente con la specifica, tabella protocolli). Serve la licenza 6FC5800-0AP67-0YB0 per macchina (conf. A). S7 e SMB non sono cifrati (conf. C): solo attraverso il gateway, e S7 solo se il costruttore della macchina lo consente. Su PCU/IPC la porta 4840 va aperta nel firewall del PC del controllo (conf. A): intervento di Manutenzione, non dell'operatore.",
  ask=[
    "Manutenzione: 840D sl o 828D, versione CNC SW, PCU/IPC o Thin Client, licenza OPC UA già attiva?",
    "Siemens / rivenditore: costo della licenza 6FC5800-0AP67-0YB0 e versione del server OPC UA per la versione CNC SW installata.",
    "Costruttore della macchina: consente l'accesso S7 al PLC? Espone un servizio SOAP sul PCU/IPC? Dove è il contapezzi?",
  ]),
"siemens-one": dict(
  soap_note="Nessun software intermedio censito per questa famiglia.",
  ops=[
    ("Lettura stato macchina", "OPC UA – \"Lettura/scrittura\" (conf. B)"),
    ("Lettura allarmi", "Non esplicitato nel record SINUMERIK ONE (per l'840D sl sì, conf. A): da verificare nel manuale ONE (`SIE_ONE`)"),
    ("Contapezzi", "Non esplicitato; supporto umati/OPC UA for Machine Tools indicato come \"dedotto\" (conf. B)"),
    ("Lettura parametri", "OPC UA – lettura/scrittura (conf. B), dettaglio non riportato"),
    ("Invio programma al CNC", "Non esplicitato nel db – da verificare (per l'840D sl il server OPC UA offre trasferimento file, conf. A)"),
    ("Ricezione programma dal CNC", "Non esplicitato nel db – come sopra"),
  ],
  sec_eval="OPC UA con utente/password e certificati, Basic256Sha256 Sign/SignAndEncrypt \"come 840D sl\" (conf. B). I default (accettazione automatica dei certificati, policy deprecate) non sono riportati per ONE: da verificare nel manuale `SIE_ONE` prima di scrivere il profilo. Codice licenza per ONE \"da confermare\" (`option_required`).",
  ask=[
    "Manutenzione: modello (NCU 1750/1760, PPU 1740, MC) e versione software.",
    "Siemens / rivenditore: codice della licenza OPC UA per ONE; disponibilità di allarmi, trasferimento file e companion spec umati; default di sicurezza del server.",
    "Costruttore della macchina: esiste un servizio SOAP sulla macchina?",
  ]),
"heidenhain-tnc": dict(
  soap_note="HEIDENHAIN DNC è un componente COM per Windows (RemoTools SDK, interfaccia 2, conf. A), non un servizio SOAP.",
  ops=[
    ("Lettura stato macchina", "OPC UA – \"dati di produzione\", assi (conf. A); HEIDENHAIN DNC – \"stato\" (conf. A); LSV2 – \"stato programma, assi\" (conf. B)"),
    ("Lettura allarmi", "OPC UA – \"messaggi macchina\" (conf. A); HEIDENHAIN DNC – \"eventi\" (conf. A)"),
    ("Contapezzi", "Non esplicitato: da verificare se rientra nei \"dati di produzione\" OPC UA (`HH_OPCUA`)"),
    ("Lettura parametri", "Non esplicitato; disponibili \"tabelle\" via DNC (conf. A) e dati utensile via OPC UA (conf. A)"),
    ("Invio programma al CNC", "HEIDENHAIN DNC – \"file\" (conf. A); LSV2 / TNCremo – \"File\" (conf. B); seriale (conf. C); via OPC UA non esplicitato"),
    ("Ricezione programma dal CNC", "Come sopra"),
  ],
  sec_eval="Il server OPC UA **impone** SignAndEncrypt (Basic256Sha256, Aes128Sha256RsaOaep, Aes256Sha256RsaPss) con certificati X.509 v3 (conf. A): è l'interfaccia più allineata a SL 2 dell'intero db. Costi e limiti: un'opzione software per ogni applicazione client (opzioni 56–61, max 10 applicazioni), non disponibile su TNC 320 (conf. A); il wizard deve generare un certificato client e guidare l'accettazione sul TNC (`notes`). HEIDENHAIN DNC e LSV2 non sono cifrati (conf. A / B); DNC richiede connessioni in ingresso dal CNC al PC sulle porte 19010–19015 (conf. A): aprire il firewall del PC richiede privilegi di amministratore e contrasta con il vincolo \"nessuna modifica di rete sul PC\", quindi va gestito dal gateway o dall'installazione IT, mai dall'operatore.",
  ask=[
    "Manutenzione: modello TNC e versione NC SW; opzioni 18 (DNC) e 56–61 (OPC UA) presenti?",
    "HEIDENHAIN Italia: costo delle opzioni 56–61, porta del server OPC UA (la brochure non la indica), contapezzi e trasferimento programmi via OPC UA.",
    "Costruttore della macchina: autenticazione utente/password abilitata sul server OPC UA? Esiste un servizio SOAP?",
  ]),
"fagor-8065": dict(
  soap_note="Il db cita la *Fagor Digital Suite* (`FAGOR_DS`) come possibile veicolo dell'opzione OPC UA (conf. D) ma non ne riporta i protocolli; l'8065 sarebbe basato su Windows embedded (interfaccia 3, `option_required`, conf. C, dedotto). Se la Digital Suite o un'applicazione sul controllo esponga servizi web/SOAP è **da chiedere a Fagor Italia**.",
  ops=[
    ("Lettura stato macchina", "OPC UA – `access` vuoto (conf. D); MTConnect (adapter Fagor) – sola lettura (conf. C)"),
    ("Lettura allarmi", "Non noto – da chiedere a Fagor Italia"),
    ("Contapezzi", "Non noto – da chiedere a Fagor Italia"),
    ("Lettura parametri", "Non noto – da chiedere a Fagor Italia"),
    ("Invio programma al CNC", "SMB/CIFS – \"Trasferimento programmi\" (conf. C)"),
    ("Ricezione programma dal CNC", "SMB/CIFS (conf. C)"),
  ],
  sec_eval="Nessuna informazione verificata: OPC UA con autenticazione e sicurezza \"Da verificare\" (conf. D), MTConnect senza sicurezza (conf. C), SMB \"dipende dalla configurazione\" (conf. C). La documentazione Fagor è in area clienti con login (`notes`). Fino a risposta del costruttore la famiglia va trattata come non sicura: solo tramite gateway.",
  ask=[
    "Manutenzione: modello (8065/8060/8058/8055) e versione software.",
    "Fagor Italia: opzione OPC UA (codice, prerequisiti, autenticazione, security policy); disponibilità dell'adapter MTConnect; protocolli esposti dalla Fagor Digital Suite (servizi web/SOAP?).",
    "Costruttore della macchina: esiste un servizio SOAP?",
  ]),
"num-flexium": dict(
  soap_note="NUM IIoTgateway è un software intermedio NUM che gira su PC Windows (interfaccia 1, `notes`, conf. A) ed espone OPC UA, MTConnect e MQTT: secondo il db non espone SOAP.",
  ops=[
    ("Lettura stato macchina", "OPC UA – Data Access (conf. A); MTConnect – sola lettura (conf. A); MQTT – pubblicazione dati (conf. A)"),
    ("Lettura allarmi", "OPC UA – Alarms & Conditions (conf. A)"),
    ("Contapezzi", "Non esplicitato; NodeSet umati e NUM disponibili (conf. A): da verificare nel manuale `NUM_I40`"),
    ("Lettura parametri", "Non esplicitato"),
    ("Invio programma al CNC", "Non censito nel db – da chiedere a NUM"),
    ("Ricezione programma dal CNC", "Non censito nel db – da chiedere a NUM"),
  ],
  sec_eval="OPC UA con Basic256Sha256, Aes128Sha256RsaOaep, Aes256Sha256RsaPss (Sign/SignAndEncrypt) e gestione utenti (conf. A); la modalità None:None è attivabile e il profilo deve vietarla. MQTT prevede anche \"TLS con certificati non attendibili\" (conf. A): il profilo deve imporre TLS con verifica del certificato. MTConnect senza sicurezza (conf. A). Il gateway NUM gira su un PC Windows con porta aperta nel firewall (conf. A): da installare e configurare a cura di IT/OT, non dell'operatore. Licenza IIoTgateway necessaria (trial di 1 ora).",
  ask=[
    "Manutenzione: modello (Flexium+, Flexium, Axium Power) e versione software (requisito Flexium > 3.6.0.0).",
    "NUM / rivenditore: costo della licenza IIoTgateway; trasferimento programmi; disponibilità di contapezzi nei NodeSet.",
    "Costruttore della macchina: esiste un servizio SOAP?",
  ]),
"mitsubishi-m8": dict(
  soap_note="Nessun software intermedio SOAP censito; il software PC Mitsubishi censito espone MTConnect (conf. A).",
  ops=[
    ("Lettura stato macchina", "MTConnect – sola lettura (conf. A); EZSocket – lettura/scrittura (conf. C); OPC UA – non noto (conf. D)"),
    ("Lettura allarmi", "Non esplicitato nel db"),
    ("Contapezzi", "Non esplicitato nel db"),
    ("Lettura parametri", "EZSocket – lettura/scrittura generica (conf. C)"),
    ("Invio programma al CNC", "Non esplicitato; EZSocket \"Lettura/scrittura\" (conf. C) senza dettaglio – da chiedere a Mitsubishi"),
    ("Ricezione programma dal CNC", "Come sopra"),
  ],
  sec_eval="MTConnect senza autenticazione né sicurezza (conf. A); EZSocket \"Nessuna (dedotto)\" (conf. C); OPC UA da verificare (conf. D). Solo tramite gateway. Rischio di approvvigionamento: il Data Collector MTConnect \"non più ordinabile da ott. 2025\" (`option_required`, conf. A).",
  ask=[
    "Manutenzione: modello e versione software del controllo.",
    "Mitsubishi Electric Italia: disponibilità e sicurezza del server OPC UA; licenza e porta di EZSocket (683 da verificare); prodotto sostitutivo del Data Collector.",
    "Costruttore della macchina: esiste un servizio SOAP?",
  ]),
"haas-ngc": dict(
  soap_note="Nessun software intermedio censito.",
  ops=[
    ("Lettura stato macchina", "MDC (comandi Q) – \"stato\" (conf. B); MTConnect integrato – sola lettura (conf. C)"),
    ("Lettura allarmi", "Non esplicitato nel db"),
    ("Contapezzi", "MDC (comandi Q) – \"contapezzi\" (conf. B)"),
    ("Lettura parametri", "MDC – \"variabili macro\", scrittura limitata (conf. B); parametri non citati"),
    ("Invio programma al CNC", "Net Share SMB – \"Trasferimento programmi\" (conf. C); RS-232 su CHC – DNC (conf. B)"),
    ("Ricezione programma dal CNC", "Come sopra"),
  ],
  sec_eval="Nessuna interfaccia con autenticazione o cifratura: MDC (conf. B), MTConnect (conf. C), Net Share con sicurezza dipendente dalla versione SMB (conf. C), RS-232. Solo tramite gateway; Net Share richiede di verificare la versione SMB (SMBv1 da escludere – valutazione dell'architetto, non dato del db).",
  ask=[
    "Manutenzione: NGC o Classic Haas Control, versione software, valore del Setting 143.",
    "Rivenditore Haas: disponibilità e porta dell'agent MTConnect integrato (8082 dedotta); versione SMB di Net Share; lettura allarmi via MDC.",
    "Davide: esiste un software intermedio (MES) che espone SOAP per le macchine Haas?",
  ]),
"mazak-mazatrol": dict(
  soap_note="Nessun software intermedio SOAP censito. Il db nota che i controlli Mazak sono \"spesso su base Mitsubishi (dedotto)\" (`note_diffusione`, senza confidenza).",
  ops=[
    ("Lettura stato macchina", "MTConnect – sola lettura (conf. B); Mazak Fusion Client – lettura (conf. B)"),
    ("Lettura allarmi", "Non esplicitato nel db"),
    ("Contapezzi", "Non esplicitato nel db"),
    ("Lettura parametri", "Non esplicitato nel db"),
    ("Invio programma al CNC", "Non censito nel db – da chiedere a Mazak"),
    ("Ricezione programma dal CNC", "Non censito nel db – da chiedere a Mazak"),
  ],
  sec_eval="Nessuna interfaccia con autenticazione o cifratura (MTConnect conf. B, Fusion Client su UDP 51001 conf. B). Solo tramite gateway. MTConnect nativo solo su SmoothEZ, a pagamento su altri modelli (conf. B).",
  ask=[
    "Manutenzione: modello MAZATROL e versione software.",
    "Mazak Italia: MTConnect nativo o opzione per il modello; interfacce per trasferimento programmi; esistenza di un servizio SOAP.",
  ]),
"okuma-osp": dict(
  soap_note="THINC API è un'API .NET locale sul PC Windows del controllo, usata da applicazioni installate sul controllo (interfaccia 2, conf. A, `OKUMA_P300`). Un'applicazione del costruttore o di un integratore potrebbe esporre un servizio di rete (anche SOAP) sopra THINC: **ipotesi**, senza evidenza nel db.",
  ops=[
    ("Lettura stato macchina", "MTConnect (THINC App) – sola lettura (conf. B); THINC API – lettura/scrittura locale (conf. A)"),
    ("Lettura allarmi", "Non esplicitato nel db"),
    ("Contapezzi", "Non esplicitato nel db"),
    ("Lettura parametri", "THINC API – lettura/scrittura locale (conf. A), dettaglio non riportato"),
    ("Invio programma al CNC", "Non esplicitato; solo THINC API locale (conf. A) – da chiedere a Okuma"),
    ("Ricezione programma dal CNC", "Come sopra"),
  ],
  sec_eval="MTConnect senza autenticazione né sicurezza (conf. B); THINC API è locale e non ha un canale di rete proprio; OPC UA su OSP-P500 con \"identificazione avanzata e cifratura\" dichiarate ma senza dettagli pubblici (conf. D). Solo tramite gateway fino a verifica dell'OPC UA P500.",
  ask=[
    "Manutenzione: modello OSP e versione; THINC API installata?",
    "Okuma Europe / rivenditore: dettagli del server OPC UA su P500 (policy, autenticazione, opzione); applicazioni THINC che espongono servizi di rete (SOAP?).",
  ]),
"osai": dict(
  soap_note="Nessuna documentazione tecnica pubblica (`notes`, conf. D).",
  ops=[(op, "Non noto – da chiedere a OSAI o al costruttore della macchina") for op in (
    "Lettura stato macchina", "Lettura allarmi", "Contapezzi", "Lettura parametri",
    "Invio programma al CNC", "Ricezione programma dal CNC")],
  sec_eval="Nessuna informazione (conf. D). La famiglia va trattata come non sicura (solo tramite gateway) finché OSAI non documenta le interfacce.",
  ask=[
    "Manutenzione: modello e versione del controllo.",
    "OSAI o costruttore della macchina: interfacce disponibili (OPC UA, API proprietaria, servizi web/SOAP), porte, autenticazione, cifratura, documentazione.",
  ]),
"fidia": dict(
  soap_note="Il software *Fidia Machine Monitor* gira in background sul CNC Fidia ed espone OPC UA (conf. B, `FIDIA_MM`), non SOAP secondo il db.",
  ops=[
    ("Lettura stato macchina", "OPC UA (Machine Monitor) – \"Stato\" (conf. B)"),
    ("Lettura allarmi", "OPC UA – \"allarmi\" (conf. B)"),
    ("Contapezzi", "Non esplicitato nel db"),
    ("Lettura parametri", "OPC UA – \"parametri dinamici\" (conf. B)"),
    ("Invio programma al CNC", "Non censito: il db cita \"programma\" tra i dati letti, non un trasferimento – da chiedere a Fidia"),
    ("Ricezione programma dal CNC", "Come sopra"),
  ],
  sec_eval="Porta, autenticazione e sicurezza \"Non indicata\" (conf. B): impossibile valutare la conformità a SL 2 senza risposta di Fidia.",
  ask=[
    "Manutenzione: modello e versione del controllo; Machine Monitor installato?",
    "Fidia: porta, security policy e autenticazione del server OPC UA; trasferimento programmi; contapezzi.",
  ]),
"ecs": dict(
  soap_note="Nessuna documentazione pubblica (`notes`, conf. D).",
  ops=[(op, "Non noto – da chiedere a ECS / BDF Digital o al costruttore della macchina") for op in (
    "Lettura stato macchina", "Lettura allarmi", "Contapezzi", "Lettura parametri",
    "Invio programma al CNC", "Ricezione programma dal CNC")],
  sec_eval="Nessuna informazione (conf. D): trattare come non sicura (solo tramite gateway).",
  ask=[
    "Manutenzione: modello e versione del controllo.",
    "ECS / BDF Digital o costruttore della macchina: interfacce disponibili (incluso SOAP), porte, autenticazione, cifratura, documentazione.",
  ]),
"delectron": dict(
  soap_note="Nessuna documentazione pubblica (`notes`, conf. D).",
  ops=[(op, "Non noto – da chiedere a D.Electron o al costruttore della macchina") for op in (
    "Lettura stato macchina", "Lettura allarmi", "Contapezzi", "Lettura parametri",
    "Invio programma al CNC", "Ricezione programma dal CNC")],
  sec_eval="Nessuna informazione (conf. D): trattare come non sicura (solo tramite gateway).",
  ask=[
    "Manutenzione: modello e versione del controllo.",
    "D.Electron o costruttore della macchina: interfacce disponibili (incluso SOAP), porte, autenticazione, cifratura, documentazione.",
  ]),
}


def scheda(c):
    h = HAND[c["id"]]
    ifs = c["interfaces"]
    L = []
    a = L.append
    a(f"# T-002 – Scheda {c['vendor']} {c['family']}")
    a("")
    a(f"Famiglia `{c['id']}` di `data/cnc_controls_db.json` (schema {d['schema_version']}, generato il {d['generated']}).")
    a("Questionario delle domande aperte 1–4 (modulo `docs/tasks/T-001/questionario-domande-aperte.md`), compilato **dal database**, perché il CNC aziendale non è ancora identificato. La sezione 5 (PC operatore) è nel [README](../README.md#5-pc-degli-operatori-ipotesi-di-progetto).")
    a("")
    a("Convenzioni: \"conf. A–D\" è il campo `confidence` dell'interfaccia (A ufficiale costruttore, B fonti terze concordanti, C dedotto, D non reperibile). \"Interfaccia n\" è la posizione nell'array `interfaces`. \"Non noto – da chiedere a …\" vuol dire che il db non contiene il dato.")
    a("")
    a("## 1. Il controllo")
    a("")
    a("| Domanda | Risposta | Fonte |")
    a("| --- | --- | --- |")
    a(f"| Marca del controllo | {esc(c['vendor'])} | `vendor` |")
    a(f"| Modelli della famiglia | {esc(c['models'])} | `models` |")
    mv = [f"interfaccia {i+1} ({esc(x['protocol'])}): {esc(x['min_version'])} (conf. {x['confidence']})" for i, x in enumerate(ifs) if x["min_version"].strip()]
    mvtxt = "; ".join(mv) if mv else "il db non riporta versioni minime"
    a(f"| Versione software / firmware del CNC aziendale | Non noto – da leggere a bordo macchina (Manutenzione). Versioni minime richieste dalle interfacce: {mvtxt} | `interfaces[].min_version` |")
    a("| Costruttore e modello della macchina utensile | Non noto – da chiedere a Davide / Manutenzione | — |")
    a("| Quanti CNC di questa famiglia nel perimetro | Non noto – da chiedere a Davide (esito del censimento T-003) | — |")
    a(f"| Diffusione in Italia | {esc(c['diffusione_it'])}. {esc(c['note_diffusione'])} | `diffusione_it`, `note_diffusione` (nessuna confidenza a livello di famiglia); fonti: {srcs(c['sources_diffusione'])} |")
    a("")
    a("## 2. Il servizio SOAP")
    a("")
    protos = ", ".join(f"{esc(x['protocol'])} / {esc(x['transport'])}" for x in ifs)
    a("| Domanda | Risposta | Fonte |")
    a("| --- | --- | --- |")
    quante = "l'unica interfaccia censita non usa" if len(ifs) == 1 else f"nessuna delle {len(ifs)} interfacce censite usa"
    nondim = "; assenza **non dimostrata**: interfacce non documentate (conf. D), da chiedere al costruttore" if all(x["confidence"] == "D" for x in ifs) else ""
    a(f"| Il controllo espone un servizio SOAP nativo? | **No, secondo il db**: {quante} SOAP o WSDL ({protos}){nondim} | `interfaces[].protocol`, `interfaces[].transport` |")
    a(f"| Chi fornisce il servizio SOAP (costruttore CNC, costruttore macchina, software intermedio)? | Non noto – il db non censisce servizi SOAP per questa famiglia, né del costruttore del CNC né di software intermedi. Da chiedere al costruttore della macchina e a Davide (MES, PC di bordo, supervisione). {h['soap_note']} | vedi testo |")
    a("| Nome e versione del prodotto che espone il servizio | Non noto – da chiedere al fornitore del servizio SOAP, se esiste | — |")
    a("| Esiste un WSDL? | Non disponibile: non esiste un WSDL del controllo secondo il db; va richiesto al fornitore dell'eventuale servizio SOAP | — |")
    docs = sorted({k for x in ifs for k in x["sources"]})
    a(f"| Esiste una documentazione delle operazioni? | Per SOAP: non nota. Per le interfacce alternative il db cita: {srcs(docs)} (vedi Fonti) | `interfaces[].sources` |")
    a(f"| Contatto tecnico del fornitore | Non noto – da chiedere a {c['vendor']} (filiale o rivenditore italiano) e al costruttore della macchina | — |")
    a("")
    a("## 3. Sicurezza")
    a("")
    a("### 3.1 Servizio SOAP")
    a("")
    a("| Funzione | Sì | No | Non so | Note |")
    a("| --- | --- | --- | --- | --- |")
    for f in ("HTTP in chiaro", "HTTPS (TLS) – versione", "Certificato client (mTLS)", "WS-Security (UsernameToken, firma, cifratura)"):
        a(f"| {f} | ☐ | ☐ | ☒ | Non applicabile al controllo (nessun servizio SOAP nel db); da chiedere al fornitore dell'eventuale servizio SOAP |")
    a("| Chi gestisce oggi utenti e password del servizio | | | ☒ | Non noto – da chiedere a Davide / IT |")
    a("")
    a("### 3.2 Interfacce alternative censite nel db")
    a("")
    a("| # | Protocollo | Porta predefinita | Opzione richiesta | Autenticazione | Sicurezza | Conf. | Fonti |")
    a("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for i, x in enumerate(ifs):
        a(f"| {i+1} | {esc(x['protocol'])} | {esc(x['default_port'])} | {esc(x['option_required'])} | {esc(x['auth'])} | {esc(x['security'])} | {x['confidence']} | {srcs(x['sources'])} |")
    a("")
    a(f"**Valutazione (architetto).** {h['sec_eval']}")
    a("")
    a("## 4. Operazioni disponibili")
    a("")
    a("Cosa il db dice che le interfacce della famiglia permettono (campo `access`). Quali operazioni servono nella v1 non dipende dal controllo: vedi l'ipotesi nel [README](../README.md#4-operazioni-necessarie-ipotesi-di-progetto).")
    a("")
    a("| Operazione | Interfacce che la offrono (secondo il db) |")
    a("| --- | --- |")
    for op, txt in h["ops"]:
        a(f"| {op} | {txt} |")
    a("")
    a("## Domande da porre se il CNC aziendale è di questa famiglia")
    a("")
    for q in h["ask"]:
        a(f"- {q}")
    a("")
    a("## Fonti")
    a("")
    keys = sorted(set(docs) | set(c["sources_diffusione"]))
    if keys:
        for k in keys:
            s = SRC[k]
            a(f"- `{k}` – {s['type']}: <{s['url']}>")
    else:
        a("- Il db non cita fonti per questa famiglia.")
    nosrc = [str(i+1) for i, x in enumerate(ifs) if not x["sources"]]
    if nosrc:
        a(f"- Interfacce senza fonte nel db: {', '.join(nosrc)} (dato dedotto, da verificare).")
    a("")
    return "\n".join(L)


OUT.mkdir(parents=True, exist_ok=True)
assert set(HAND) == {c["id"] for c in d["controls"]}, "HAND non allineato al db"
for c in d["controls"]:
    (OUT / f"{c['id']}.md").write_text(scheda(c), encoding="utf-8")
    print(OUT / f"{c['id']}.md")
