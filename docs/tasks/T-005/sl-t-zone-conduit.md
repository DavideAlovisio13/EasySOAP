# T-005 – Livelli di sicurezza obiettivo (SL-T) per zona e conduit

Fonte dati: [zone.csv](zone.csv), [conduit.csv](conduit.csv). Riferimenti: IEC 62443-3-2 ZCR 5.6 (determinazione dello SL-T), IEC 62443-3-3 (requisiti di sistema SR per FR1–FR7), IEC 62443-4-2 (capacità dei componenti, SL-C).

## 1. Che cosa vuol dire SL 2 qui

| SL | Contro chi protegge (IEC 62443-3-3) | Esempi nel nostro contesto |
| --- | --- | --- |
| 1 | Violazione casuale o accidentale | Operatore che collega il PC alla macchina sbagliata, tecnico che apre una porta per errore |
| **2** | Violazione **intenzionale** con mezzi semplici, poche risorse, competenze generiche, bassa motivazione | Ransomware generico, malware da chiavetta, insider curioso con strumenti scaricati da Internet, uso di FOCAS/Modbus da documentazione pubblica |
| 3 | Violazione intenzionale con mezzi sofisticati, risorse moderate, competenze specifiche ICS, motivazione moderata | Attaccante mirato che vuole controllare la PKI o il vault di un sito, gruppo criminale che attacca il fornitore del software |
| 4 | Come 3 con risorse estese e motivazione alta | Stato nazionale: fuori dall'obiettivo del progetto |

Obiettivo di progetto RNF-05: SL 2. Lo SL-T è espresso come vettore `{FR1, FR2, FR3, FR4, FR5, FR6, FR7}`.

## 2. SL-T per zona

| Zona | FR1 IAC | FR2 UC | FR3 SI | FR4 DC | FR5 RDF | FR6 TRE | FR7 RA | Motivazione |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Z-ENT Rete uffici | – | – | – | – | – | – | – | Fuori dal SuC, trattata come non fidata |
| Z-DMZ Servizi applicativi | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Unico punto di contatto tra cella e servizi centrali. Compromissione = politiche e profili falsi per tutto il sito, mitigata dalla firma dei profili (FR3) |
| Z-TRUST CA intermedia + vault | **3** | **3** | **3** | **3** | 2 | 2 | 2 | Asset a propagazione: chi li controlla controlla identità e credenziali di tutte le celle. La minaccia realistica è SL 3 (attaccante mirato). **Proposta D-1** a Davide; se non approvata, SL-T 2 su tutti gli FR con rischio R-06 rivalutato |
| Z-ROOT CA radice offline | 3 | 3 | 3 | 3 | n.a. | 2 | 1 | Nessuna rete (FR5 per costruzione). FR1–FR4 con controlli fisici e procedurali (cerimonia a doppio controllo, T-008). Disponibilità bassa accettabile: usata poche volte l'anno, con copia di riserva |
| Z-OPS L3 di sito (solo posizionamento B) | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Requisito verso il sito come prerequisito, non realizzato dal prodotto |
| Z-POST Postazioni | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Componente più esposto ma senza CNC e senza protocolli in chiaro. Chiave nel TPM (FR1), firma di codice (FR3), nessuna credenziale verso il CNC sul PC salvo C4 (FR4) |
| Z-GW Gateway di cella | 2 | 2 | 2 | 2 | 2 | 2 | 2 | È la contromisura compensativa della Z-MAC: il **componente** deve avere SL-C ≥ 2 su tutti gli FR (IEC 62443-4-2), requisito per T-007/T-219 |
| Z-MAC Zona macchina | 2 | 2 | 2 | 2 | 2 | 2 | 2 | SL-T 2 raggiunto **con contromisure compensative** perché i componenti hanno SL-C 0–1 (sezione 4) |
| Z-SAF Safety | – | – | – | – | – | – | – | ZCR 3.3: fuori ambito, nessun conduit dal prodotto. SL-T a cura della valutazione safety/security del sito |
| Z-TEMP, Z-EXT | – | – | – | – | – | – | – | Non fidate, nessun conduit permanente (C12, C13) |

Nota su FR4 della Z-MAC: IEC 62443-3-3 SR 4.1 RE1 (riservatezza attraverso i confini di zona) è richiesto da SL 2. Il modello lo soddisfa cifrando **tutti** i conduit che escono dalla Z-MAC (C2 terminato sul gateway, C4, C10). Il traffico in chiaro resta solo dentro la zona, dove la riservatezza è affidata a confinamento e controllo fisico (contromisura compensativa, rischio R-11).

## 3. SL-T per conduit

Regola: un conduit ha lo SL-T della zona più alta che collega, e le contromisure sono applicate al confine (firewall o terminazione TLS).

| Conduit | Tra | SL-T | Contromisure che lo portano allo SL-T | FR principali |
| --- | --- | --- | --- | --- |
| C1 | Z-POST → Z-DMZ | 2 | TLS 1.2+ mTLS, firewall deny by default, solo il PC apre la connessione | FR1, FR4, FR5 |
| C2 | Z-POST → Z-GW | 2 | mTLS bidirezionale PKI OT, autorizzazione per cella e profilo dal catalogo, limite di sessioni | FR1, FR2, FR4, FR7 |
| C3 | Z-GW → Z-MAC | 2 | Allowlist IP:porta:direzione per profilo, filtro codici funzione Modbus, limiti di frequenza, credenziali per macchina | FR2, FR5, FR7 |
| C4 | Z-POST → Z-MAC (opzionale) | 2 | Solo HTTPS+mTLS o OPC UA SignAndEncrypt, abilitato per singolo CNC, filtrato da ACL stateful sul firewall di reparto (o sullo switch L3 di cella), mai dal gateway: inoltro IP del gateway disattivato (README, sezione 4) | FR1, FR3, FR4, FR5 |
| C5 | Z-GW → Z-DMZ | 2 | Come C1 | FR1, FR4, FR5 |
| C6 | Z-DMZ → Z-GW (gestione) | 2 | Solo dal jump host, MFA, account nominativi, sessioni registrate; arriva sulla terza interfaccia (gestione) del gateway; switch e convertitori della cella gestiti dalla VLAN di gestione su quella interfaccia, con sessione proxata dal gateway | FR1, FR2, FR6 |
| C7 | Z-ENT ↔ Z-DMZ | 2 | SSO + MFA sulla console, DMZ che spezza le sessioni | FR1, FR5 |
| C8 | Z-DMZ → Z-TRUST | 3 (D-1) | mTLS di servizio, solo host elencati, HSM | FR1, FR2, FR3 |
| C9 | Z-ROOT → Z-TRUST (manuale) | 3 (D-1) | Supporti dedicati, doppio controllo, verbale | FR1, FR3 |
| C10 | Z-POST → Z-OPS (posizionamento B) | 2 | Solo HTTPS+mTLS o TLS + WS-Security X.509, mai HTTP | FR1, FR3, FR4 |
| C11 | Z-OPS → Z-MAC | 2 (requisito per il sito) | A cura del sito | FR5 |

## 4. Divario SL-C / SL-T nella zona macchina (per famiglia)

Lo SL-C qui è una **stima di capacità dell'interfaccia** ricavata dal database (`auth`, `security`, confidenza), non una certificazione IEC 62443-4-2 del controllo, che nessun costruttore del database dichiara.

| Famiglia | Interfaccia migliore | SL-C stimato FR1 / FR3 / FR4 | Conduit possibile verso il PC | Compensazione richiesta |
| --- | --- | --- | --- | --- |
| Siemens 840D sl / 828D | OPC UA SignAndEncrypt Basic256Sha256, utenti/certificati (A) | 2 / 2 / 2 | C4 ammesso | Disattivare accettazione automatica dei certificati e policy deboli. S7 e SMB restano su C3 |
| Siemens ONE / MC | OPC UA Basic256Sha256 (B) | 2 / 2 / 2 (da confermare) | C4 dopo verifica (conf. B) | Come 840D sl |
| HEIDENHAIN TNC (escluso TNC 320) | OPC UA SignAndEncrypt obbligatorio, X.509 (A) | 2 / 2 / 2 | C4 ammesso | DNC/LSV2 solo su C3; iTNC 530 senza password |
| NUM Flexium | OPC UA via IIoTgateway (A) | 2 / 2 / 2 se None disattivato | C4 ammesso verso l'IIoTgateway | Vietare None; MTConnect e MQTT 1883 su C3 |
| FANUC 0i/30i | FOCAS2, MTConnect (OPC UA conf. D) | 0 / 0 / 0 | No | Tutto via gateway; OPC UA conf. D: nessuna apertura finché l'interfaccia non è verificata |
| Fagor, Mitsubishi, Okuma, Fidia | MTConnect, OPC UA non documentato (Fagor, Mitsubishi, Okuma conf. D; Fidia conf. B con sicurezza non indicata) | 0 / 0 / 0 finché non verificato | No | Tutto via gateway. OPC UA conf. D: nessuna apertura finché l'interfaccia non è verificata. Fidia: OPC UA classe C solo su C3, dopo che porta e sicurezza sono note. Rivalutare quando i costruttori rispondono |
| Haas NGC, Mazak | Q-commands, MTConnect, Fusion Client | 0 / 0 / 0 | No | Tutto via gateway |
| OSAI, ECS, D.Electron | Non documentata (D) | ignoto | No | Nessun conduit (P-DAVER) |
| Software intermedio SOAP | Dipende dal prodotto (ignoto) | ignoto | C4/C10 solo se HTTPS+mTLS | Altrimenti posizionamento A con HTTP solo su C3 |

Contromisure compensative per la Z-MAC (IEC 62443-3-3, contromisure compensative ammesse se documentate):

1. **FR1/FR2**: autenticazione e autorizzazione al confine sul gateway (mTLS del PC + profilo d'uso), port security o 802.1X sulle prese della cella, controllo accessi fisico.
2. **FR3**: verifica dell'identità del CNC (impronta WSDL, certificato, firma di identificazione) e allarme su cambio.
3. **FR4**: cifratura su tutti i conduit in uscita, confinamento del chiaro.
4. **FR5**: Z-MAC senza instradamento verso altre zone se non tramite C3/C4/C11.
5. **FR6**: log del gateway (connessioni, rifiuti, nuovi MAC) verso il SIEM.
6. **FR7**: una sessione del gateway per CNC, limiti di frequenza, sondaggio limitato o vietato.
