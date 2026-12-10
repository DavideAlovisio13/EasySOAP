# T-005 – Valutazione del rischio IEC 62443-3-2 (zone e conduit)

| Campo | Valore |
| --- | --- |
| Fase / Epic | F0 · Predisposizione IT/OT / Rete e zone |
| Responsabile | `specialista-sicurezza-ot` (supporto: `ingegnere-ot-rete` per la parte di rete) |
| Requisiti | RNF-04, RNF-05 (SL 2 secondo IEC 62443-3-3); specifica, sezioni Architettura, Scoperta, Sicurezza |
| Ingressi | [T-002](../T-002/README.md) (interfacce cifrate per famiglia, SOAP da software intermedio), [T-003](../T-003/README.md) (inventario di riferimento, "Conseguenze per zone e conduit"), `data/cnc_controls_db.json` (34 interfacce, 14 famiglie) |
| Stato | Bozza completa, **in attesa di approvazione di Davide** (vale come approvazione IT/OT); revisione di rete di `ingegnere-ot-rete` eseguita e rilievi recepiti (10/12/2026) |

Per decisione di Davide (10/12/2026) il modello è **di riferimento**: descrive una cella tipo valida per famiglia e protocollo, da istanziare in ogni sito (sezione 9). Nessun sistema o rete reale è stato consultato.

## Deliverable

| File | Contenuto |
| --- | --- |
| README.md (questo file) | Metodo ZCR 1–7, sistema in esame, minacce, analisi del rischio, contromisure, rischi residui, decisioni, input per T-006/T-007/T-008/T-010 |
| [diagramma-zone-conduit.md](diagramma-zone-conduit.md) | Diagrammi Mermaid: vista d'insieme, posizionamento del software intermedio SOAP, celle multiple |
| [sl-t-zone-conduit.md](sl-t-zone-conduit.md) | Tabella SL-T per zona e per conduit con motivazione, divario SL-C/SL-T per famiglia, contromisure compensative |
| [regole-protocollo.md](regole-protocollo.md), [regole-protocollo.csv](regole-protocollo.csv) | 21 regole per protocollo (14 collegate al database con `regex_db`, 7 senza: SOAP, Modbus, scoperta, servizi DMZ, API locale): cosa resta in cella, conduit ammessi, porte, accesso v1; matrice per le 14 famiglie |
| [zone-sensibili.md](zone-sensibili.md) | Classi dei metodi di scoperta, elenco delle zone sensibili, regole del sondaggio attivo |
| [zone.csv](zone.csv), [conduit.csv](conduit.csv) | Zone e conduit in formato tabellare (input diretto per T-006) |
| [registro-rischi.csv](registro-rischi.csv) | 20 scenari con rischio iniziale, contromisure, rischio residuo, esito |
| [strumenti/verifica_t005.py](strumenti/verifica_t005.py) | Verifica di coerenza: copertura delle 34 interfacce del database, zone e conduit referenziati, SL-T di zone e conduit, calcoli e campi del registro rischi, diagramma contro CSV, rischi da accettare nel README, numero di regole dichiarato |

Verifica riproducibile (sola lettura):

```
python3 -I /home/user/easysoap/docs/tasks/T-005/strumenti/verifica_t005.py
```

Esito al 10/12/2026: 21 regole, di cui 14 con `regex_db` che coprono le 34 interfacce del database; 11 zone, 13 conduit, 20 rischi, nessun errore.

## 1. Metodo (IEC 62443-3-2, ZCR 1–7)

| ZCR | Attività | Dove |
| --- | --- | --- |
| ZCR 1 | Identificare il sistema in esame (SuC) e i punti di accesso | Sezione 2 |
| ZCR 2 | Valutazione iniziale del rischio (caso peggiore, senza contromisure) | Sezione 3 |
| ZCR 3 | Suddivisione in zone e conduit (3.1 raggruppamento, 3.2 business/controllo separati, 3.3 safety separati, 3.4 dispositivi temporanei, 3.5 wireless, 3.6 reti esterne) | Sezione 4, diagramma, `zone.csv`, `conduit.csv` |
| ZCR 4 | Confronto del rischio iniziale con il rischio tollerabile | Sezione 3 |
| ZCR 5 | Valutazione di dettaglio: minacce (5.1), vulnerabilità (5.2), conseguenze (5.3), probabilità (5.4), rischio non mitigato (5.5), SL-T (5.6), confronto (5.7), contromisure esistenti e aggiuntive (5.8–5.12), documentazione (5.13) | Sezioni 5–6, `registro-rischi.csv`, `sl-t-zone-conduit.md` |
| ZCR 6 | Requisiti di sicurezza, ipotesi e vincoli (CRS) | Sezioni 7–8 |
| ZCR 7 | Approvazione del proprietario dell'asset | Sezione 10 (Davide, per IT/OT) |

### Criteri di rischio (proposta, decisione D-2)

Rischio = Impatto × Probabilità, scala 1–5.

| Valore | Impatto | Probabilità (capacità della minaccia) |
| --- | --- | --- |
| 1 | Trascurabile | Rara: serve attaccante esperto con accesso fisico e conoscenze specifiche |
| 2 | Minore: fermo di una macchina < 1 h, nessun danno | Improbabile |
| 3 | Moderato: fermo di una cella < 1 turno, pezzi scartati, divulgazione di dati non critici | Possibile: mezzi semplici e informazioni pubbliche bastano |
| 4 | Grave: fermo di più celle > 1 turno, danno a macchina o utensile, furto di part-program, incidente notificabile NIS2 | Probabile |
| 5 | Critico: rischio per le persone, fermo dello stabilimento o di più siti, compromissione della PKI di un sito | Quasi certa |

Soglie: **≤ 6 tollerabile**; **8–12 tollerabile solo con accettazione formale di Davide**; **≥ 15 non tollerabile**, va ridotto.

## 2. Sistema in esame e punti di accesso (ZCR 1)

**SuC**: servizi centrali EasySOAP nella DMZ industriale (catalogo, front-end EST, aggiornamenti e profili, OCSP/CRL, syslog, vault, CA intermedia) e la CA radice offline; PC di reparto con agente; gateway di cella; zona macchina con CNC, PC di bordo, software intermedio SOAP, adapter, convertitori seriali, PLC ausiliari. Fuori dal SuC: rete uffici, Internet, funzioni safety, teleassistenza esterna (specifica, "Fuori ambito").

**Software intermedio SOAP**: modellato come componente di zona con due posizionamenti (diagramma, sezione 2): **A** nella zona macchina (PC di bordo o IPC del controllo, preferito) oppure **B** nella zona operazioni di sito (MES/DNC). In B il conduit esce dalla cella e quindi richiede HTTPS + mTLS senza eccezioni.

**Punti di accesso** (dove un attaccante può entrare):

| # | Punto di accesso | Zona | Rischi |
| --- | --- | --- | --- |
| AP-1 | Firewall OT/DMZ e console IT/OT dalla rete uffici | Z-ENT → Z-DMZ | R-01 |
| AP-2 | PC operatore: utente, porte USB, posta o browser se presenti | Z-POST | R-01, R-02, R-05 |
| AP-3 | Prese di rete libere nella cella, switch di cella | Z-MAC | R-03, R-11 |
| AP-4 | Pannello del CNC, porte USB e seriali del controllo | Z-MAC | R-03, R-13 |
| AP-5 | PC di bordo e software intermedio del costruttore della macchina | Z-MAC / Z-OPS | R-18 |
| AP-6 | Router di teleassistenza, modem 4G | Z-EXT → Z-MAC | R-12 |
| AP-7 | Pacchetti di aggiornamento, plugin, profili macchina (catena di fornitura) | Z-DMZ | R-07 |
| AP-8 | Enrollment EST e token monouso | Z-DMZ / Z-TRUST | R-06 |
| AP-9 | Supporti rimovibili della cerimonia CA radice | Z-ROOT | R-06 |
| AP-10 | Interfaccia di gestione di gateway e convertitori seriali | Z-GW, Z-MAC | R-14 |
| AP-11 | Dispositivi temporanei (laptop di manutenzione) | Z-TEMP | R-03 |

## 3. Valutazione iniziale e confronto (ZCR 2 e ZCR 4)

Caso peggiore senza contromisure: un PC o un dispositivo nella cella scrive con FOCAS2, DNC o S7 su correttori, parametri o PLC (nessuna autenticazione, database conf. A–C), con possibile collisione e rischio per le persone: **impatto 5, probabilità 4, rischio 20**. Anche la propagazione di un ransomware dagli uffici vale 20 (R-01). Il rischio iniziale supera la soglia di tollerabilità, quindi serve la valutazione di dettaglio (ZCR 5) e la suddivisione in zone e conduit con SL-T 2.

## 4. Zone e conduit (ZCR 3)

Undici zone ([zone.csv](zone.csv)) e tredici conduit ([conduit.csv](conduit.csv)); diagramma in [diagramma-zone-conduit.md](diagramma-zone-conduit.md).

| Criterio ZCR 3 | Applicazione |
| --- | --- |
| 3.1 Raggruppamento per rischio e funzione | DMZ applicativa e servizi fiduciari separati (Z-DMZ, Z-TRUST, Z-ROOT); postazioni (Z-POST) separate da gateway (Z-GW) e macchine (Z-MAC) |
| 3.2 Business separato dal controllo | Nessun conduit Z-ENT → celle; la DMZ spezza le sessioni (C7) |
| 3.3 Safety separata | Z-SAF senza alcun conduit dal prodotto; S7 mai su aree safety |
| 3.4 Dispositivi temporanei | Z-TEMP, nessun conduit permanente (C12) |
| 3.5 Wireless | Nessun wireless nel modello (ipotesi A-3) |
| 3.6 Reti esterne | Z-EXT fuori ambito v1; teleassistenza da censire (C13, R-12) |

Scelte principali:

1. **Il PC operatore non sta mai nella zona macchina.** La specifica ammette "stessa zona oppure solo gateway"; con il parco del database ogni zona macchina contiene almeno un'interfaccia in chiaro, che RNF-04 vuole confinata dal gateway. Il collegamento diretto PC–CNC previsto dalla specifica diventa il conduit **C4**, ammesso solo per servizi HTTPS + mTLS o OPC UA SignAndEncrypt e filtrato da ACL sul firewall di reparto, non dal gateway (decisione D-5, raccomandazione sotto).
2. **Il gateway è una zona a sé** (Z-GW) perché custodisce chiavi TLS e credenziali verso il CNC ed esegue i driver: è la contromisura compensativa di tutta la zona macchina e deve avere SL-C ≥ 2.
3. **Servizi fiduciari separati** (Z-TRUST) dalla DMZ applicativa, con SL-T proposto 3 su FR1–FR4 (D-1).
4. **Una Z-MAC e una Z-GW per cella**, nessun conduit tra celle; un PC può servire più celle se il catalogo lo assegna.
5. **Gestione degli switch di cella** (rilievo di rete 1): gli switch e i convertitori seriali stanno in Z-MAC, ma le loro interfacce di gestione sono su una **VLAN di gestione della cella collegata solo alla terza interfaccia del gateway**. La sessione parte sempre dal jump host via C6 e il gateway la inoltra come proxy applicativo (SSH ProxyJump o equivalente), senza inoltro IP. Non nasce un conduit Z-DMZ → Z-MAC: è un'estensione documentata di C6 ([conduit.csv](conduit.csv)).

### Raccomandazione per C4 (rilievo di rete 3)

**Scelta: ACL stateful sul firewall di reparto** (in alternativa, dove il firewall di reparto non c'è, ACL sullo switch L3 di cella che ammettono il ritorno solo per connessioni stabilite). **Il gateway non instrada**: inoltro IP disattivato nell'immagine del gateway e nessuna "modalità filtro" in v1.

Motivazione:

1. Il gateway è la contromisura compensativa di tutta la Z-MAC (SL-C ≥ 2). Attivarne l'inoltro IP, anche con ACL disattivate per default, trasforma un componente che termina le sessioni in un router fra Z-POST e Z-MAC: un errore di configurazione o una vulnerabilità del filtro esporrebbe direttamente FOCAS2, DNC, S7 e gli altri protocolli in chiaro (R-02, R-03), cioè proprio ciò che il confinamento deve impedire (FR5, SR 5.1/5.2). "Inoltro IP spento" è una proprietà semplice da verificare nei test (T-115) e nel pentest (T-226).
2. C4 è già un'eccezione approvata da IT/OT CNC per CNC: il passo manuale di inserire una ACL fa parte della stessa approvazione e separa i compiti (il prodotto chiede, IT/OT apre).
3. Su C4 il traffico è cifrato da capo a capo (HTTPS + mTLS, OPC UA SignAndEncrypt): basta un filtro L3/L4 per IP sorgente del PC assegnato, IP:porta del servizio sicuro e direzione; non serve ispezione applicativa sul gateway.
4. Svantaggio accettato: le ACL sono fuori dal controllo del prodotto e possono divergere dal catalogo. Contromisura: deny by default con log dei rifiuti al SIEM e confronto periodico ACL ↔ catalogo nella checklist di T-006. Il nuovo percorso Z-POST → Z-MAC sul firewall di reparto esiste solo per gli IP:porta approvati.

Se T-007 propone un gateway con funzione di filtro certificata (IEC 62443-4-2 SL-C 2 anche per l'inoltro), la scelta si può rivalutare con una nuova ADR; fino ad allora C4 resta opzionale.

## 5. Minacce e vulnerabilità (ZCR 5.1–5.2)

| Sorgente di minaccia | Capacità (SL) | Vettori |
| --- | --- | --- |
| Criminale esterno con strumenti generici (ransomware) | SL 2 | Rete uffici, posta, credenziali di dominio, supporti USB |
| Insider non qualificato o negligente (operatore, tecnico) | SL 1–2 | PC operatore, prese di cella, laptop personale, errori di collegamento |
| Terzi con accesso fisico (manutentori esterni, costruttore macchina) | SL 2 | Prese di cella, PC di bordo, teleassistenza |
| Attaccante mirato verso PKI, vault o fornitore del software | SL 3 | DMZ, enrollment, catena di fornitura |
| Il prodotto stesso (effetti indesiderati) | n.a. | Sondaggio, polling, esaurimento delle sessioni |

Vulnerabilità strutturali del parco (dal database e da T-002/T-003):

- **Nessuna autenticazione né cifratura** su FOCAS2, HEIDENHAIN DNC/LSV2 (iTNC 530 senza password), S7, Haas Q-commands, EZSocket, Mazak Fusion Client, MTConnect, MQTT 1883, Modbus, seriale.
- **Default deboli**: OPC UA Siemens con accettazione automatica dei certificati attiva e policy Basic128Rsa15/Basic256 offerte; NUM con None attivabile; password predefinite dei costruttori.
- **Risorse limitate**: FANUC Embedded Ethernet max 5 client e uso della CPU del CNC.
- **Flussi dal CNC**: HEIDENHAIN DNC apre connessioni di ritorno 19010–19015; NUM MQTT dal CNC verso il broker.
- **PC di bordo non gestiti** (MTConnect Server FANUC, IIoTgateway NUM, software intermedio SOAP) su Windows del costruttore.
- **Famiglie non documentate** (OSAI, ECS, D.Electron, interfacce conf. D).
- **Nessuna famiglia espone SOAP**: il servizio SOAP arriva da un software intermedio di sicurezza ignota (T-002).

## 6. Analisi del rischio e contromisure (ZCR 5.3–5.12)

Dettaglio completo in [registro-rischi.csv](registro-rischi.csv). Sintesi:

| ID | Scenario | Iniziale | Contromisure principali | Residuo | Esito |
| --- | --- | --- | --- | --- | --- |
| R-01 | Ransomware dagli uffici verso le celle | 20 | Nessun conduit ENT→celle, DMZ, mTLS, allowlisting sul PC | **10** | Da accettare |
| R-02 | PC operatore compromesso usato verso il CNC | 16 | Gateway deny by default, sola lettura, conferma di presenza, revoca | **8** | Da accettare |
| R-03 | Dispositivo nella cella usa le interfacce in chiaro | 20 | Isolamento Z-MAC, port security/802.1X, controllo fisico, allarme nuovi MAC | **10** | Da accettare |
| R-04 | CNC o software intermedio falsificato | 9 | Impronta WSDL, certificato, allarme su cambio identità | 3 | Tollerabile |
| R-05 | Furto di credenziali applicative | 12 | Vault, credenziali sul gateway, un account per macchina e profilo | 4 | Tollerabile |
| R-06 | Abuso dell'enrollment o della CA intermedia | 10 | Radice offline, HSM, token monouso, 90 giorni, OCSP/CRL | 5 | Tollerabile |
| R-07 | Aggiornamento o profilo manomesso | 15 | Firma, SBOM, SDL 62443-4-1, ondate con rollback | 5 | Tollerabile |
| R-08 | Sondaggio che disturba il CNC o l'IDS | 9 | Catalogo per primo, sondaggio solo dal gateway, opt-in, limiti | 3 | Tollerabile |
| R-09 | Esaurimento delle sessioni del CNC | 9 | Una sessione del gateway per CNC, limiti per profilo | 3 | Tollerabile |
| R-10 | Macchina sbagliata | 8 | Conferma di presenza | 4 | Tollerabile |
| R-11 | Intercettazione del chiaro in cella | 9 | Confinamento, SMB 3 con firma, account per macchina | 6 | Tollerabile |
| R-12 | Teleassistenza che aggira i conduit | 15 | Censimento, vietati router diretti, accesso via DMZ con MFA | **10** | Da accettare + azione del sito |
| R-13 | Default deboli (password, OPC UA None, auto-accept) | 16 | Controllo in messa in servizio, profilo impone le policy | 4 | Tollerabile |
| R-14 | Gateway compromesso | 8 | SL-C 2, avvio sicuro, TPM, gestione solo da jump host | 4 | Tollerabile |
| R-15 | DMZ non disponibile | 9 | Connessioni salvate continuano entro la validità di CRL/OCSP, nuove fail-closed | 6 | Tollerabile |
| R-16 | Interfacce non documentate | 9 | Nessun conduit finché non documentate | 3 | Tollerabile |
| R-17 | Log alterati | 9 | Log firmati, SIEM, NTP/NTS | 3 | Tollerabile |
| R-18 | Software intermedio su PC di bordo non gestito | 16 | Asset Z-MAC, solo via gateway o HTTPS+mTLS, impronta WSDL | **12** | Da accettare |
| R-19 | MQTT o adapter che spinge dati fuori cella | 9 | Broker sul gateway, uscita vietata | 3 | Tollerabile |
| R-20 | Connessioni di ritorno HEIDENHAIN verso il PC | 9 | Driver solo sul gateway | 3 | Tollerabile |

Nessun rischio residuo resta ≥ 15. SL-T per zona e conduit, con motivazione: [sl-t-zone-conduit.md](sl-t-zone-conduit.md). Regole per protocollo: [regole-protocollo.md](regole-protocollo.md). Zone sensibili e sondaggio: [zone-sensibili.md](zone-sensibili.md).

## 7. Rischi residui e decisioni da portare a Davide

### Rischi residui da accettare (soglia 8–12)

| ID | Residuo | Perché non si riduce oltre | Cosa ridurrebbe ancora |
| --- | --- | --- | --- |
| R-01 | 10 | Il PC Windows di reparto resta un bersaglio; l'impatto massimo non cambia | Application allowlisting e EDR OT sui PC (a carico del sito) |
| R-02 | 8 | Un PC compromesso può comunque leggere dati del profilo e tentare scritture con presenza fisica | Profili solo lettura nel pilota |
| R-03 | 10 | I protocolli in chiaro non si possono rendere sicuri; resta chi entra fisicamente in cella | 802.1X ovunque, IDS passivo OT |
| R-12 | 10 | La teleassistenza esistente non è sotto il controllo del prodotto | Censimento e rimozione dei router diretti (sito) |
| R-18 | 12 | Il software intermedio e il suo PC sono del costruttore della macchina, sicurezza ignota | Conoscere il prodotto (T-002) e richiederne l'hardening, posizionamento A |

### Decisioni ed eccezioni

| ID | Decisione richiesta | Proposta |
| --- | --- | --- |
| D-1 | SL-T 3 su FR1–FR4 per Z-TRUST (CA intermedia, vault) e Z-ROOT, sopra l'obiettivo SL 2 | Approvare: sono asset a propagazione su tutto il sito |
| D-2 | Criteri di rischio (scale e soglie della sezione 1) | Approvare come criterio di rischio tollerabile del proprietario dell'asset |
| D-3 | Sondaggio attivo opt-in (disattivato per default ovunque), più restrittivo della specifica | Approvare |
| D-4 | Accettazione dei rischi residui R-01, R-02, R-03, R-12, R-18 | Accettare con le azioni di sito indicate |
| D-5 | Il PC non sta mai nella zona macchina; il collegamento diretto della specifica diventa il conduit C4 | Approvare (scostamento dal testo della specifica, "Segmentazione") |
| E-1 | OCSP e CRL su HTTP (oggetti firmati) nei conduit C1/C5, invece di HTTPS | Accettare come eccezione limitata agli host DMZ elencati, oppure imporre HTTPS in T-008 |

## 8. Requisiti, ipotesi e vincoli (ZCR 6) e input per le task successive

### Ipotesi

- **A-1** Ogni sito ha IT/OT in grado di creare VLAN e regole firewall (fase 0).
- **A-2** PC Windows con TPM 2.0 e gestione centralizzata (ipotesi di T-002).
- **A-3** Nessun wireless in cella; se presente diventa una zona separata da valutare.
- **A-4** Un gateway dedicato per cella (T-007).
- **A-5** Le funzioni safety del CNC sono indipendenti dalla rete e il prodotto non le tocca.
- **A-6** I conduit preesistenti Z-OPS → Z-MAC (MES, DNC) sono censiti e filtrati dal sito.
- **A-7** Gli SL-C delle interfacce CNC sono stime dal database, non certificazioni.
- **A-8** NTP/NTS disponibile nella DMZ (validità dei certificati e dei log).

### Input per T-006 – Rete di cella e regole firewall (`ingegnere-ot-rete`)

1. Implementare zone e conduit di [zone.csv](zone.csv) e [conduit.csv](conduit.csv): una VLAN/segmento per Z-POST, Z-GW (lato macchina e lato postazioni) e Z-MAC per cella; DMZ separata con Z-TRUST in un segmento a sé.
2. Deny by default su ogni confine; nessun instradamento Z-POST ↔ Z-MAC se non C2 → gateway → C3, e C4 solo per IP:porta abilitati nel catalogo.
3. Matrice porte da [regole-protocollo.csv](regole-protocollo.csv), con le eccezioni di direzione: HEIDENHAIN 19010–19015 CNC → gateway; MQTT CNC → broker sul gateway.
4. Port security o 802.1X sulle prese della cella, prese non usate disattivate, multicast confinato nella zona, log dei rifiuti al SIEM.
5. Gestione del gateway solo dal jump host via C6, sulla terza interfaccia del gateway. Gestione degli switch di cella (e dei convertitori seriali): VLAN di gestione dedicata per cella, collegata solo alla terza interfaccia del gateway e non instradata verso altre zone; la sessione è sempre avviata dal jump host via C6 e proxata dal gateway. Nessuna interfaccia di gestione raggiungibile da Z-POST o dalla VLAN macchina.
6. Validare sul banco i limiti di frequenza proposti in [zone-sensibili.md](zone-sensibili.md).
7. Checklist di sito: censimento della teleassistenza (R-12), posizionamento del software intermedio (A/B), marcatura delle zone sensibili.
8. C4: ACL stateful sul firewall di reparto (o switch L3 di cella), deny by default, solo IP del PC assegnato → IP:porta del servizio sicuro approvato; confronto periodico ACL ↔ catalogo (sezione 4, raccomandazione per C4).

### Input per T-007 – Hardware del gateway (`architetto-software`)

1. Capacità **IEC 62443-4-2 SL-C ≥ 2** su FR1–FR7 (il gateway compensa la zona macchina).
2. **Tre interfacce fisiche separate (requisito)**: lato postazioni (C2), lato macchina (C3), gestione e uplink DMZ (C5, C6 e VLAN di gestione di switch e convertitori della cella); nessun wireless. Inoltro IP tra le interfacce disattivato: il gateway termina le sessioni e non instrada (nessuna modalità filtro per C4 in v1).
3. TPM 2.0, avvio sicuro, aggiornamenti firmati con rollback, disco cifrato (custodisce credenziali verso il CNC).
4. Terminazione TLS 1.2+/1.3 con mTLS, inoltro TLS per C4, firewall per profilo con allowlist IP:porta:direzione, limiti di frequenza e di sessioni.
5. Filtro dei codici funzione Modbus (sola lettura), broker MQTT locale, client verso convertitori seriali.
6. **Sistema operativo**: HEIDENHAIN RemoTools (COM) e Mitsubishi EZSocket sono librerie Windows secondo il database; FOCAS ha anche una versione Linux. Serve un gateway che le esegua (Windows IoT o host driver isolato) oppure escluderle dalla v1: decisione per T-007/T-304.
7. Log locali con buffer e invio syslog TLS; orologio sincronizzato.

### Input per T-008 – PKI OT (`specialista-sicurezza-ot`)

1. Radice offline in Z-ROOT, intermedia dispositivi in HSM in Z-TRUST, SL-T 3 su FR1–FR4 (se D-1 approvata); passaggi radice ↔ intermedia solo su supporto rimovibile con doppio controllo (C9).
2. Prodotto multi-sito: **una gerarchia per organizzazione cliente**, mai radici condivise tra clienti; valutare un'intermedia per sito.
3. Profili di certificato necessari: dispositivo PC (client C1, C2, C4); gateway (server C2, client C5 e C3 dove TLS); servizi DMZ (server C1/C5); certificato applicazione OPC UA per agente e gateway (URI applicazione nel SAN, usi della chiave richiesti da OPC UA); certificato server del software intermedio dove sostituibile; firma WS-Security.
4. Durata 90 giorni, rinnovo a 2/3, avvisi a 30 e 7 giorni; OCSP/CRL nella DMZ raggiungibili da C1 e C5 (eccezione E-1 o HTTPS).
5. Regola di disponibilità (R-15): connessioni già attive continuano entro `nextUpdate` dell'ultima CRL/risposta OCSP valida; nuovi collegamenti ed enrollment fail-closed.
6. Per T-009: EST esposto solo nella Z-DMZ su C1/C5; primo enrollment con token monouso a scadenza breve e approvazione nel catalogo.

### Input per T-010 – Vault delle credenziali (`specialista-sicurezza-ot`)

1. Vault in Z-TRUST, raggiungibile solo dai servizi DMZ autorizzati (C8); agenti e gateway ricevono le credenziali tramite il catalogo su C1/C5, cifrate e legate al certificato del destinatario.
2. **Destinatario corretto**: le credenziali dei protocolli confinati (UsernameToken su HTTP, utenti OPC UA su C3, SMB, LSV2/DNC TNC 640, MQTT) vanno **al gateway**, non al PC. Al PC solo quelle dei conduit diretti C4/C10.
3. Un account per macchina e per profilo d'uso, sola lettura per default; account di scrittura separati legati al profilo "programmi".
4. Rotazione automatica dove il protocollo lo consente, altrimenti programmata con promemoria; elenco di credenziali predefinite note da rifiutare (R-13).
5. Nessuna credenziale nei log, nella diagnosi o nell'interfaccia.

## 9. Come si istanzia il modello in un sito

| Passo | Chi | Esito |
| --- | --- | --- |
| 1. Elenco delle celle e delle macchine dal censimento T-003 | OT del sito, Manutenzione | Una Z-MAC e una Z-GW per cella |
| 2. Famiglia e interfacce per macchina dal database | Ingegnere OT | Regole P-xxx applicabili, porte di C3 |
| 3. Posizionamento del software intermedio SOAP (A o B) e sua sicurezza | Davide, costruttore della macchina | C3/C4 oppure C10 |
| 4. Marcatura delle zone sensibili ZS-1…ZS-7 | IT/OT, Produzione | Campo nel catalogo, sondaggio attivo spento |
| 5. Censimento di teleassistenza e conduit preesistenti (C11, C13) | IT/OT | Rischio R-12 chiuso o accettato dal sito |
| 6. Approvazione del modello istanziato | Responsabile IT/OT del sito | ZCR 7 per il sito |

## 10. Approvazione (ZCR 7)

| Elemento | Approvatore | Esito |
| --- | --- | --- |
| Diagramma zone/conduit e tabella SL-T | Davide (vale come IT/OT, decisione del 10/12/2026) | **In attesa** |
| Elenco delle zone sensibili e regola D-3 | Davide | **In attesa** |
| Decisioni D-1, D-2, D-5 ed eccezione E-1 | Davide | **In attesa** |
| Accettazione dei rischi residui (D-4) | Davide | **In attesa** |
| Revisione della parte di rete | `ingegnere-ot-rete` (coinvolto dal PM) | Eseguita il 10/12/2026, rilievi 1–3 e 5 recepiti, rilievo 4 in attesa di D-3 |

## Stato dei criteri di accettazione

| Criterio | Stato | Evidenza |
| --- | --- | --- |
| Diagramma zone/conduit e tabella SL-T approvati da IT/OT | Prodotti, **approvazione non ancora data** | [diagramma-zone-conduit.md](diagramma-zone-conduit.md), [sl-t-zone-conduit.md](sl-t-zone-conduit.md); serve il messaggio di approvazione di Davide |
| Elenco zone sensibili | Prodotto | [zone-sensibili.md](zone-sensibili.md), sezione 3 (ZS-1…ZS-7) e sezione 4 (regole) |

## Revisione di rete (ingegnere-ot-rete)

Revisione del 10/12/2026 su zone.csv, conduit.csv, regole-protocollo.csv/.md, zone-sensibili.md, diagramma, confrontati con `data/cnc_controls_db.json` e con l'inventario T-003. Nessun accesso a reti reali.

### Verificato senza rilievi

- Porte e direzioni di tutte le 34 interfacce del database: FOCAS2 8193, MTConnect 5000 (Haas 8082 e Okuma/Mazak "dedotto"), OPC UA 4840 (NUM configurabile), S7 102, SMB 445, HEIDENHAIN 19000/19003 con ritorno 19010-19015 CNC -> gateway, LSV2 19000, EZSocket 683, Haas Q 5051, Mazak UDP 51001, MQTT 1883/8883 CNC -> broker sul gateway. Le eccezioni di direzione sono dichiarate in C3 e coerenti con T-003 (conseguenze 3 e 6).
- Syslog TLS 6514, NTS-KE 4460, filtro Modbus (1, 2, 3, 4, 43/14 ammessi; 5, 6, 15, 16, 22, 23 bloccati), nessun conduit verso Z-SAF.
- Limiti di frequenza di zone-sensibili.md: coerenti tra loro (1 connessione/s per host, 5 s tra porte dello stesso host, una sessione per host, FANUC una sola sessione) e compatibili con RNF-01. Da validare sul banco in T-115 resta il tetto di 10 pacchetti/s per Z-MAC: con piu host in parallelo una connessione TCP (SYN, ACK, RST) ne usa circa 3, quindi il tetto vale come limite aggregato e il gateway deve serializzare le prove.

### Correzione applicata

| File | Modifica | Motivo |
| --- | --- | --- |
| regole-protocollo.csv, regola P-SERIALE | La gestione del convertitore seriale-Ethernet non e piu "raggiungibile solo dal jump host (C6)" ma "solo dal gateway, su sessione avviata dal jump host attraverso C6" | C6 e Z-DMZ -> Z-GW: il convertitore sta in Z-MAC e non esiste (e non deve esistere) un conduit Z-DMZ -> Z-MAC. Prima la regola richiedeva un flusso che il modello vieta |

### Rilievi non corretti (richiedono decisione o sono di competenza di altri)

1. **Gestione degli switch di cella.** Il README (input T-006, punto 5) dice "gateway e switch solo dal jump host (C6)", ma gli switch di cella stanno in Z-MAC (zone.csv) e C6 raggiunge solo Z-GW. Proposta per T-006: VLAN di gestione dedicata sulla terza interfaccia del gateway, switch gestiti da li, sessione sempre avviata dal jump host via C6. Va aggiunta come contromisura di C6 o come conduit dedicato: lo decide chi ha scritto il modello.
2. **Interfacce del gateway (input T-007, punto 2).** Con due sole interfacce, C2 (da Z-POST), C5 (verso DMZ) e C6 (dal jump host) arrivano sullo stesso lato "postazioni": la regola "gestione mai raggiungibile da Z-POST" si regge solo con filtri per IP sorgente sullo stesso segmento. Proposta: la terza interfaccia (gestione/uplink DMZ) diventa **requisito**, non "meglio". Una cella tipo regge cosi: VLAN postazioni, VLAN macchina, VLAN gestione/uplink, gateway come unico punto di passaggio, DMZ dietro il firewall OT.
3. **C4 e gateway in modalita filtro.** Richiede inoltro IP attivo tra le due interfacce, contrario al principio "il gateway non instrada". Va deciso in T-006/T-007: o routing con ACL per IP:porta ammessi dal catalogo (disattivato per default, attivabile per profilo), oppure ACL sull'switch di cella o sul firewall di reparto. Fino ad allora C4 resta opzionale come previsto.
4. **zone.csv, Z-MAC "sensibile_per_default = si".** In zone-sensibili.md (sezione 4) esistono zone macchina non sensibili. Il valore corretto e "si, salvo marcatura contraria di IT/OT" (a ogni modo il sondaggio attivo e spento per default, D-3). Non modificato perche dipende dall'approvazione di D-3.
5. **Sondaggio dei convertitori seriali.** Sono in ZS-3 e quindi P1-P2 vietati: la loro individuazione passa dal catalogo, non dalla scoperta.

Esito della verifica: `python3 -I docs/tasks/T-005/strumenti/verifica_t005.py` verde dopo la modifica (11 zone, 13 conduit, 21 regole, 34 interfacce coperte).

### Esito dei rilievi (specialista-sicurezza-ot, 10/12/2026)

| Rilievo | Esito | Dove |
| --- | --- | --- |
| 1. Gestione degli switch di cella | Accolto: VLAN di gestione della cella sulla terza interfaccia del gateway, sessione avviata dal jump host via C6 e proxata dal gateway, senza inoltro IP; estensione documentata di C6 | Sezione 4 (scelta 5), input T-006 punto 5, `conduit.csv` C6, `sl-t-zone-conduit.md` C6 |
| 2. Interfacce del gateway | Accolto: la terza interfaccia (gestione/uplink DMZ) è requisito | Input T-007 punto 2 |
| 3. C4 e gateway in modalità filtro | Deciso: ACL stateful sul firewall di reparto (o switch L3), gateway senza inoltro IP in v1 | Sezione 4, "Raccomandazione per C4"; `conduit.csv` C4; input T-006 punto 8 |
| 4. Z-MAC `sensibile_per_default` | In attesa della decisione D-3, non modificato | `zone.csv` |
| 5. Sondaggio dei convertitori seriali | Confermato: ZS-3, individuazione solo dal catalogo | `zone-sensibili.md` |
