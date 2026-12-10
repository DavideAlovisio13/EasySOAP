# Specifica tecnica – Wizard di connessione guidata al CNC

> Copia in Markdown della specifica tecnica, esportata il 2026-12-10 dal [documento originale](https://claude.ai/artifact/UdJB74mfY7SFgtw3DkqeQC) (autore: Davide), che resta la fonte di riferimento. I due diagrammi del documento sono riportati qui in Mermaid.
>
> Piano di implementazione (task, stato, milestone, SAL): [Google Sheet](https://docs.google.com/spreadsheets/d/1TffLlzoVMGgbMc77x7g7jFibDM9ga76jO2YLtJlkmqw/edit).

Il sistema è un wizard installabile sul PC dell'operatore che, in meno di 5 minuti e senza toccare impostazioni di rete, trova il CNC, sceglie il protocollo giusto (SOAP per primo), stabilisce un canale cifrato e autenticato e lo registra in un catalogo centrale gestito da IT/OT. L'operatore risponde solo a domande di reparto (quale macchina, cosa vuole fare); tutte le decisioni tecniche sono prese da politiche preconfigurate.

## Scopo, ambito e glossario

**In ambito (v1)**

- Collegamento di PC Windows di reparto e gateway edge a CNC su rete Ethernet di cella o di stabilimento.
- Protocolli: SOAP/HTTP(S), OPC UA, Modbus TCP, MTConnect, driver proprietari (es. librerie del costruttore) e seriale RS-232 tramite convertitore seriale-Ethernet.
- Casi d'uso: lettura stato e allarmi, contatori pezzi, trasferimento programmi part-program (upload/download), lettura parametri.

**Fuori ambito (v1)**

- Scrittura di parametri macchina critici o comando di movimento assi da remoto.
- Modifica della configurazione di switch, firewall o VLAN aziendali: il wizard usa solo ciò che la politica IT ha già predisposto.
- Accesso dall'esterno dello stabilimento (VPN, cloud) se non tramite il gateway approvato.

**Glossario**

| Termine | Significato nel documento |
| --- | --- |
| Agente | Il programma installato sul PC o gateway che esegue il wizard e mantiene la connessione |
| Catalogo | Registro centrale di CNC, endpoint, credenziali e politiche, gestito da IT/OT |
| Cella / zona | Segmento di rete OT secondo il modello zone e conduit di IEC 62443 |
| Conduit | Canale di comunicazione controllato tra due zone |
| Profilo macchina | File che descrive un modello di CNC: protocolli supportati, porte, WSDL o nodi OPC UA, mappatura dati |
| Provisioning | Consegna sicura di certificati e credenziali all'agente |
| WSDL | Descrizione formale di un servizio SOAP: operazioni, messaggi, endpoint |

## Requisiti funzionali e non funzionali

I requisiti si dividono in funzionali (cosa fa il sistema) e non funzionali (vincoli di qualità). I valori numerici sono obiettivi iniziali da confermare con Davide.

| ID | Requisito | Priorità |
| --- | --- | --- |
| RF-01 | Scoprire automaticamente i CNC raggiungibili nella zona del PC, senza indirizzi IP inseriti a mano | Must |
| RF-02 | Identificare marca, modello e versione controllo di ogni CNC trovato e associarlo a un profilo macchina | Must |
| RF-03 | Provare i protocolli in ordine di preferenza della politica (SOAP, OPC UA, MTConnect, Modbus, proprietario) e scegliere il primo che supera il test | Must |
| RF-04 | Importare il WSDL del servizio SOAP del CNC, verificarne l'impronta contro il profilo e generare il client al volo | Must |
| RF-05 | Ottenere certificati e credenziali dal catalogo, mai chiedendoli all'operatore | Must |
| RF-06 | Eseguire un test di funzionamento leggibile (es. "Stato macchina: In ciclo, pezzi 1.284") prima di chiudere il wizard | Must |
| RF-07 | Salvare la connessione come profilo riutilizzabile e riconnettersi da solo dopo riavvii o cadute | Must |
| RF-08 | Supportare CNC seriali tramite convertitore seriale-Ethernet con parametri presi dal profilo | Should |
| RF-09 | Permettere a IT/OT di approvare o revocare una connessione dal catalogo | Must |
| RF-10 | Esportare un pacchetto diagnostico con un clic per il supporto | Should |
| RNF-01 | Tempo di collegamento guidato sotto i 5 minuti per un CNC con profilo noto | Must |
| RNF-02 | Nessun privilegio di amministratore locale richiesto all'operatore | Must |
| RNF-03 | Nessuna modifica a IP, gateway, DNS o firewall del PC | Must |
| RNF-04 | Tutto il traffico verso il CNC cifrato e autenticato dove il controllo lo supporta; in caso contrario confinato dal gateway | Must |
| RNF-05 | Livello di sicurezza obiettivo SL 2 secondo IEC 62443-3-3 per la zona del wizard | Must |
| RNF-06 | Interfaccia in italiano, con testi senza gergo di rete, utilizzabile con guanti su touch screen | Should |
| RNF-07 | Funzionamento senza Internet (rete OT isolata) | Must |
| RNF-08 | Log di audit conservati almeno 12 mesi | Should |

## Architettura dei componenti

Il sistema ha tre livelli: servizi centrali nella DMZ industriale gestiti da IT/OT, un agente sul PC dell'operatore e un gateway di cella davanti ai CNC. Il PC non parla mai con la rete uffici né con Internet.

```mermaid
flowchart TB
  subgraph DMZ["DMZ industriale (gestita da IT/OT)"]
    CAT["Catalogo<br/>CNC e profili, politiche, approvazioni"]
    PKI["PKI OT<br/>emette e revoca certificati (EST, OCSP)"]
    VAULT["Vault credenziali<br/>account per macchina e profilo, rotazione"]
    UPD["Update e SIEM<br/>pacchetti firmati, profili macchina, log di audit"]
  end
  subgraph CELLA["Zona di cella (rete OT di reparto)"]
    PC["PC operatore<br/>Wizard · Agente · Plugin protocolli (SOAP primo)<br/>API locale · chiave privata nel TPM"]
    GW["Gateway di cella<br/>firewall deny by default · termina il TLS<br/>driver proprietari · seriale-Ethernet"]
    CNC["CNC aziendale<br/>servizio SOAP (WSDL) · OPC UA, MTConnect<br/>Modbus TCP, RS-232"]
    PC -- "TLS + mTLS" --> GW
    GW -- "protocollo nativo" --> CNC
  end
  DMZ <-- "Unico conduit: HTTPS con mTLS<br/>profili, certificati, credenziali, log" --> PC
```

*Il PC raggiunge il CNC solo tramite il gateway di cella.*

Quando il CNC supporta HTTPS e mTLS sul servizio SOAP, la politica può consentire la connessione diretta PC–CNC dentro la cella; il gateway resta obbligatorio per protocolli senza sicurezza (Modbus, seriale, driver proprietari).

| Componente | Responsabilità | Tecnologia indicativa |
| --- | --- | --- |
| Wizard | Interfaccia guidata, nessun parametro tecnico esposto | App desktop (es. .NET/WPF o Electron) |
| Agente | Scoperta, scelta protocollo, gestione certificati, riconnessione, API locale | Servizio Windows / demone Linux |
| Plugin di protocollo | Un modulo per protocollo con interfaccia comune: discover, identify, connect, test, read, write | SOAP (client da WSDL), stack OPC UA, Modbus, MTConnect |
| Gateway di cella | Firewall per profilo, terminazione TLS, ospita driver proprietari e convertitori seriali | Mini PC industriale o appliance |
| Catalogo | Registro CNC, profili macchina, politiche, approvazioni, stato connessioni | Servizio web con database |
| PKI OT | Emissione, rinnovo e revoca certificati | CA dedicata con EST |
| Vault | Custodia e rotazione delle credenziali applicative | Vault di segreti aziendale |

## Scoperta automatica del CNC

La scoperta combina metodi passivi e attivi "leggeri" e si ferma ai confini della zona del PC: non scansiona mai l'intera rete aziendale. Ogni candidato trovato viene confrontato con il catalogo, che è la fonte di verità.

**Ordine dei metodi**

1. **Catalogo per prima cosa.** L'agente chiede al catalogo quali CNC sono assegnati alla sua cella (in base al certificato del PC o alla porta switch). Se il CNC è già censito, la scoperta finisce qui.
2. **Annunci di servizio.** Ascolto di mDNS/DNS-SD, OPC UA LDS-ME (Local Discovery Server con multicast) e WS-Discovery, che è lo standard di scoperta nativo per i servizi SOAP.
3. **Vicini di rete.** Lettura della tabella ARP locale e, se il gateway lo espone, di LLDP; il prefisso MAC (OUI) indica il costruttore del controllo.
4. **Sondaggio mirato.** Solo sulla sottorete della cella e solo sulle porte dei profili macchina approvati (es. 4840 OPC UA, 502 Modbus, 80/443 per SOAP o MTConnect, porte dei driver proprietari), con un limite di frequenza per non disturbare il controllo.
5. **Identificazione.** Per ogni risposta si legge una firma: GetEndpoints per OPC UA, richiesta del WSDL (`?wsdl`) per SOAP, probe MTConnect, registro identificativo Modbus (funzione 43/14). La firma seleziona il profilo macchina.
6. **Fallback guidato.** Se nulla risponde, il wizard chiede all'operatore di leggere un codice QR o l'etichetta sul quadro macchina, che contiene ID catalogo e indirizzo; in ultima istanza propone di chiamare il supporto.

**Regole di sicurezza della scoperta**

- Il sondaggio attivo è disattivato per default sulle zone indicate da IT/OT come sensibili.
- Un CNC non presente nel catalogo viene mostrato come "nuovo, in attesa di approvazione" e non può essere usato finché IT/OT non lo approva.
- Un CNC che risponde con un'identità diversa da quella registrata (impronta WSDL o certificato cambiati) blocca il collegamento e genera un allarme.

## Selezione e negoziazione del protocollo

SOAP è il protocollo preferito perché è quello esposto dal CNC aziendale; gli altri restano disponibili tramite lo stesso modello a plugin. La scelta segue la politica del catalogo: si prova il primo protocollo in elenco, si esegue un test, e si passa al successivo solo se fallisce.

| Ordine | Protocollo | Quando si usa | Sicurezza nativa | Note |
| --- | --- | --- | --- | --- |
| 1 | SOAP 1.1/1.2 su HTTPS | CNC aziendale e controlli con web service del costruttore | TLS 1.2+ con mTLS, WS-Security (UsernameToken o firma X.509) | Client generato dal WSDL; contratto verificato con impronta SHA-256 |
| 2 | OPC UA | Controlli moderni con server OPC UA (es. companion spec per macchine utensili) | SecurityMode SignAndEncrypt, policy Basic256Sha256 o superiore, certificati applicazione | Preferito se SOAP non disponibile |
| 3 | MTConnect | Solo lettura dati di stato | Nessuna nativa: richiede HTTPS tramite agente o gateway | Utile per monitoraggio |
| 4 | Driver proprietario | Librerie del costruttore per trasferimento programmi o dati non esposti altrove | Dipende dal costruttore, spesso nessuna | Isolato nel gateway, mai sul PC dell'operatore |
| 5 | Modbus TCP | PLC ausiliari, segnali semplici | Nessuna (Modbus/TCP Security con TLS raramente supportato) | Solo lettura, confinato nella zona |
| 6 | Seriale RS-232 (DNC) | Controlli datati | Nessuna | Tramite convertitore seriale-Ethernet nella zona del CNC |

**Flusso SOAP in dettaglio**

1. **Recupero contratto.** L'agente scarica il WSDL e gli XSD collegati dall'endpoint indicato dal profilo, oppure usa una copia firmata già presente nel profilo se il CNC non pubblica il WSDL.
2. **Verifica contratto.** Calcola l'impronta SHA-256 del WSDL normalizzato e la confronta con quella approvata nel catalogo. Se differisce (aggiornamento firmware o endpoint falso), si ferma e chiede approvazione a IT/OT.
3. **Binding.** Sceglie SOAP 1.2 se offerto, altrimenti 1.1; preferisce il binding HTTPS. HTTP in chiaro è permesso solo se la politica lo consente e solo attraverso il gateway, che cifra la tratta verso il PC.
4. **Autenticazione.** In ordine di preferenza: mTLS con certificato client emesso dalla PKI OT; WS-Security con firma X.509 e timestamp; UsernameToken con password digest e credenziali dal vault. Le credenziali non vengono mai mostrate all'operatore.
5. **Hardening del parser.** Parser XML con entità esterne e DTD disabilitati (difesa da XXE), limite di dimensione dei messaggi e di profondità, timeout per operazione.
6. **Test di funzionamento.** Chiama un'operazione di sola lettura definita nel profilo (es. stato macchina o versione controllo) e mostra il risultato in linguaggio semplice.
7. **Mappatura.** Le operazioni SOAP vengono tradotte nel modello dati comune dell'agente (stato, allarmi, contatori, programmi), così che le applicazioni a valle non dipendano dal protocollo.

**Modello dati comune**

Tutti i plugin espongono le stesse entità verso le applicazioni del PC: `MachineState`, `Alarm`, `Counter`, `Program`, `Parameter`. Le applicazioni locali le leggono tramite un'API locale (REST su localhost con token, o named pipe), mai parlando direttamente con il CNC.

## Flusso guidato per l'operatore

L'operatore vede al massimo sei schermate, ognuna con una sola domanda e un pulsante grande. Nessuna schermata contiene IP, porte, certificati o nomi di protocollo; quei dettagli sono visibili solo nella vista "Dettagli tecnici" per il supporto.

1. **Benvenuto.** "Collega questo PC a una macchina". L'agente verifica in background di avere un certificato valido e di essere nella zona giusta; se manca qualcosa mostra "Questo PC non è ancora abilitato, contatta il capo reparto" invece di un errore tecnico.
2. **Scegli la macchina.** Elenco dei CNC trovati, con nome di reparto (es. "Tornio 3 – Linea B"), foto del modello e stato. In alternativa "Inquadra il QR sulla macchina".
3. **Cosa vuoi fare.** Scelte tra profili d'uso approvati: "Vedere stato e allarmi", "Inviare o ricevere programmi", "Contare i pezzi". Il profilo d'uso definisce i permessi minimi necessari.
4. **Conferma sulla macchina.** Per i profili che trasferiscono programmi, il wizard mostra un codice di 6 cifre che l'operatore conferma sul pannello del CNC o con il badge (presenza fisica). Questo evita collegamenti alla macchina sbagliata.
5. **Collegamento in corso.** Barra di avanzamento con tre passi in linguaggio semplice: "Trovo la macchina", "Creo un collegamento protetto", "Provo il collegamento".
6. **Fatto.** Risultato del test (es. "Tornio 3 risponde: in ciclo, 1.284 pezzi") e pulsante "Apri". Se il test fallisce, una frase sulla causa probabile e un pulsante "Invia diagnosi al supporto".

**Principi di interfaccia**

- Ogni errore ha un messaggio con causa e azione ("Il cavo di rete sembra scollegato. Controlla la presa sotto il banco").
- Nessuna scelta che possa ridurre la sicurezza viene offerta all'operatore: niente "continua comunque" su certificati non validi.
- Le connessioni salvate si riattivano da sole all'avvio del PC; l'operatore vede solo un indicatore verde, giallo o rosso nella barra di sistema.

## Sicurezza

"Zero-touch" significa che l'operatore non configura nulla, non che IT sia escluso: IT/OT definisce una sola volta zone, politiche e PKI, e il wizard le applica in automatico. La sicurezza segue il modello zone e conduit di IEC 62443-3-2 e i requisiti di sistema di IEC 62443-3-3, con obiettivo SL 2.

**Segmentazione**

- I CNC stanno in zone di cella separate dalla rete uffici; il PC dell'operatore sta nella stessa zona oppure parla solo con il gateway di cella.
- L'unico conduit autorizzato tra PC e CNC passa dal gateway edge, che applica una lista di endpoint e porte consentiti per profilo macchina (deny by default).
- Nessun traffico dal CNC verso Internet; aggiornamenti e catalogo arrivano da un server nella DMZ industriale.
- Il wizard non cambia mai la configurazione di rete: se il PC non è nella zona giusta, lo segnala e si ferma.

**Identità e certificati**

- PKI OT dedicata (CA radice offline, CA intermedia per i dispositivi), separata dalla PKI uffici.
- Ogni agente ottiene un certificato di dispositivo al primo avvio tramite enrollment automatico (EST, RFC 7030, oppure SCEP se è l'unico disponibile), autorizzato da un token monouso generato da IT/OT o dalla prima approvazione nel catalogo.
- Chiavi private conservate nel TPM del PC o nell'archivio protetto del sistema operativo, non esportabili.
- Certificati con durata breve (es. 90 giorni) e rinnovo automatico; revoca centralizzata tramite CRL o OCSP pubblicati nella DMZ.
- Per CNC che non supportano TLS, il gateway termina il TLS lato PC e parla in chiaro con il CNC solo dentro la zona di cella.

**Credenziali**

- Le credenziali applicative (es. utente WS-Security o OPC UA) vivono in un vault centrale e sono consegnate all'agente cifrate, legate al suo certificato.
- Un account per macchina e per profilo d'uso, con permessi minimi (sola lettura per default).
- Rotazione automatica dove il CNC lo consente; dove non lo consente, rotazione programmata con promemoria a IT/OT.
- Nessuna password predefinita del costruttore resta attiva dopo la messa in servizio.

**Autorizzazione e audit**

- Ogni connessione nuova è "in attesa" finché IT/OT non la approva una prima volta; le successive dello stesso profilo sono automatiche.
- Operazioni di scrittura (invio programmi) richiedono la conferma di presenza fisica descritta nel flusso operatore.
- Log firmati di: scoperta, connessione, operazioni SOAP chiamate, trasferimenti di file, errori di autenticazione, inviati a un SIEM o syslog centrale.

**Mappatura sui requisiti IEC 62443-3-3 (estratto)**

| Requisito fondamentale | Come lo copre il sistema |
| --- | --- |
| FR1 Identificazione e autenticazione | Certificati di dispositivo, mTLS, WS-Security |
| FR2 Controllo dell'uso | Profili d'uso a permessi minimi, approvazione IT/OT, conferma di presenza |
| FR3 Integrità del sistema | Firma del codice dell'agente e dei profili, impronta WSDL, firma dei messaggi |
| FR4 Riservatezza dei dati | TLS 1.2+ su tutte le tratte fuori dalla cella |
| FR5 Flusso dati limitato | Zone e conduit, gateway deny by default |
| FR6 Risposta tempestiva agli eventi | Log centralizzati, allarme su cambio identità del CNC |
| FR7 Disponibilità delle risorse | Limiti di frequenza su scoperta e polling, nessun carico sul CNC oltre il profilo |

Il fornitore del software dovrebbe seguire anche IEC 62443-4-1 (ciclo di sviluppo sicuro) e progettare l'agente secondo IEC 62443-4-2 per i componenti.

## Distribuzione, aggiornamenti, log e diagnostica

L'agente si installa una volta per PC tramite lo strumento di distribuzione software aziendale; da lì in poi si aggiorna da solo dal server nella DMZ industriale, senza intervento dell'operatore.

- **Installazione.** Pacchetto MSI firmato per Windows (o pacchetto Linux per i gateway), installato come servizio con utente dedicato a privilegi minimi; l'interfaccia del wizard gira con i permessi dell'operatore.
- **Aggiornamenti.** Agente, plugin e profili macchina sono firmati; l'agente verifica la firma prima di applicarli. Rilascio a ondate (prima un PC pilota per reparto) e ritorno automatico alla versione precedente se il test di funzionamento fallisce.
- **Profili macchina.** Distribuiti separatamente dal codice, così che aggiungere un nuovo modello di CNC non richieda una nuova versione dell'agente.
- **Log.** Locali con rotazione e invio a syslog/SIEM; nessun dato di produzione sensibile (contenuto dei part-program) nei log, solo metadati.
- **Diagnostica.** Il pulsante "Invia diagnosi" crea un pacchetto con versione, profilo, esito dei passi del wizard, risultato del test e log degli ultimi 30 minuti, con credenziali e certificati rimossi.
- **Monitoraggio.** Il catalogo mostra lo stato di ogni connessione (attiva, in errore, revocata) e la data di scadenza dei certificati.

## Rischi e mitigazioni

Il rischio maggiore è che "zero-touch" venga letto come "senza IT": senza una PKI OT e zone di rete predisposte una volta, il sistema non può essere sicuro. Gli altri rischi sono tecnici e gestibili.

| Rischio | Impatto | Probabilità | Mitigazione |
| --- | --- | --- | --- |
| IT/OT non predispone PKI, zone e catalogo | Alto | Media | Fase 0 dedicata con IT; kit di predisposizione e checklist |
| Il servizio SOAP del CNC non supporta TLS o WS-Security | Alto | Alta | Gateway di cella che termina TLS; traffico in chiaro solo dentro la zona |
| WSDL non pubblicato o diverso tra versioni firmware | Medio | Media | WSDL firmato nel profilo; impronta per versione firmware |
| Scoperta attiva disturba il controllo o allarma l'IDS di rete | Medio | Bassa | Prima il catalogo, sondaggio limitato e solo su porte del profilo; zone sensibili escluse |
| Collegamento alla macchina sbagliata | Alto | Bassa | Conferma di presenza con codice sul pannello o badge |
| Driver proprietari senza sicurezza o con licenze per PC | Medio | Alta | Driver solo nel gateway, licenze centralizzate |
| PC operatore compromesso usato per raggiungere il CNC | Alto | Media | Permessi minimi per profilo, scritture con conferma fisica, revoca rapida dal catalogo |
| Credenziali predefinite del costruttore ancora attive | Alto | Media | Controllo in messa in servizio; il wizard rifiuta credenziali note di default |
| Scadenza certificati non rinnovati blocca la produzione | Medio | Media | Rinnovo automatico a 2/3 della durata, avvisi a 30 e 7 giorni |

## Domande aperte

Queste risposte cambiano scelte concrete del progetto: le prime cinque servono prima di iniziare lo sviluppo.

- [ ] Marca, modello e versione software del CNC aziendale (e quanti CNC, di quali modelli, sono nel perimetro)?
- [ ] Il servizio SOAP è fornito dal costruttore del CNC o da un software intermedio? Esiste un WSDL e una documentazione delle operazioni?
- [ ] Il servizio SOAP supporta HTTPS, mTLS o WS-Security, oppure solo HTTP in chiaro?
- [ ] Quali operazioni servono: solo lettura (stato, allarmi, pezzi) o anche invio e ricezione di programmi?
- [ ] Sistema operativo dei PC operatore (versione Windows, presenza di TPM 2.0, gestione centralizzata con dominio o MDM)?
- [ ] Come è fatta oggi la rete di reparto: VLAN separate per i CNC, firewall tra uffici e produzione, DHCP o IP statici sulle macchine?
- [ ] Esiste già una PKI aziendale o un vault di credenziali che possiamo riusare, oppure va creata una PKI OT dedicata?
- [ ] Ci sono macchine seriali (RS-232) da includere nella prima versione?
- [ ] Il reparto IT/OT è disponibile per la predisposizione iniziale (fase 0), anche se poi non interviene sui singoli collegamenti?
- [ ] Ci sono requisiti di conformità specifici (clienti, assicurazione, NIS2, Cyber Resilience Act per un prodotto da vendere)?
- [ ] Il software è per uso interno o diventerà un prodotto da vendere ad altre aziende?

## Roadmap e prossimi passi

Il primo passo utile è un prototipo che legga lo stato del CNC aziendale via SOAP in modo sicuro: conferma la parte più incerta prima di costruire wizard e catalogo. Le durate delle fasi dipendono dalle risposte alle domande aperte.

```mermaid
flowchart LR
  F0["0 · Predisposizione<br/>PKI OT e vault<br/>zone e gateway<br/>catalogo iniziale"]
  F1["1 · Prototipo SOAP<br/>client SOAP da WSDL<br/>un CNC aziendale<br/>test di lettura"]
  F2["2 · Pilota reparto<br/>wizard completo<br/>gateway di cella<br/>poche macchine"]
  F3["3 · Estensione<br/>OPC UA, Modbus<br/>seriale e altri CNC<br/>rilascio a ondate"]
  F0 -- "G1: IT/OT approva l'architettura" --> F1
  F1 -- "G2: il CNC risponde in modo sicuro" --> F2
  F2 -- "G3: operatori autonomi in meno di 5 minuti" --> F3
```

*Si parte dalla predisposizione IT/OT, poi un prototipo SOAP su un CNC.*

Ogni fase si chiude solo quando il suo gate è superato. Prossima azione: rispondere alle prime cinque domande aperte e, se possibile, recuperare il WSDL o la documentazione del servizio SOAP del CNC.
