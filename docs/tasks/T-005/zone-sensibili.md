# T-005 – Zone sensibili e regole del sondaggio attivo

Riferimenti: specifica, "Scoperta automatica del CNC" e "Regole di sicurezza della scoperta"; IEC 62443-3-3 FR7 (SR 7.1 protezione da DoS, SR 7.2 gestione delle risorse); rischi R-08, R-09, R-16 in [registro-rischi.csv](registro-rischi.csv).

## 1. Classi dei metodi di scoperta

| Classe | Metodi (numerazione della specifica) | Traffico generato verso il CNC | Chi lo esegue |
| --- | --- | --- | --- |
| **C0 – Catalogo** | 1. Catalogo per prima cosa; 6. QR o etichetta | Nessuno | Agente (via C1) |
| **P0 – Passivo** | 2. Ascolto annunci (mDNS/DNS-SD, LDS-ME, WS-Discovery Hello/Bye); 3. Lettura della cache ARP e di LLDP dal gateway | Nessuno | Gateway nella propria Z-MAC; agente solo nella Z-POST |
| **P1 – Attivo multicast** | WS-Discovery Probe, query mDNS, OPC UA FindServersOnNetwork | Un pacchetto multicast ricevuto da tutti i dispositivi del segmento | Solo gateway |
| **P2 – Attivo unicast mirato** | 4. Sondaggio mirato: connessione TCP (o UDP per Mazak) sulle porte dei profili approvati | Apertura di connessione su ogni host e porta provati | Solo gateway |
| **P3 – Identificazione** | 5. GetEndpoints, `?wsdl`, MTConnect `/probe`, Modbus 43/14, `cnc_sysinfo` FOCAS ecc. | Sessione applicativa sul controllo | Gateway (o agente su C4 verso un endpoint già censito) |

Conseguenza dell'architettura: il PC operatore sta nella Z-POST e **non sonda mai la Z-MAC**. I metodi P0–P3 verso le macchine li esegue solo il gateway della cella, entro la sua zona. Il multicast non attraversa i confini di zona.

## 2. Regole generali (valgono in tutte le zone)

1. **Prima il catalogo.** Se il catalogo restituisce i CNC della cella, la scoperta finisce lì (nessun P1–P3).
2. **Mai fuori dalla propria zona.** Nessun sondaggio verso Z-DMZ, Z-OPS, Z-ENT, altre celle o Z-SAF. Il gateway sonda solo le sottoreti della propria Z-MAC indicate dal catalogo.
3. **Solo porte dei profili approvati.** Nessuna scansione di porte generica, nessuna porta di famiglie a confidenza D (P-DAVER).
4. **Limiti di frequenza** (valori proposti, da validare sul banco in T-115 e da ingegnere-ot-rete in T-006):
   - al massimo 1 nuova connessione al secondo per host e 10 pacchetti al secondo per Z-MAC;
   - una sola connessione contemporanea per host durante il sondaggio;
   - attesa minima 5 s tra due porte dello stesso host; timeout 2 s, nessun nuovo tentativo immediato;
   - stop sull'host alla prima identificazione riuscita;
   - FANUC con Embedded Ethernet: una sola sessione FOCAS, mai in parallelo con altre (max 5 client, usa la CPU del CNC).
5. **Identificazione in sola lettura.** P3 usa solo richieste di lettura previste dal profilo, senza login amministrativi e senza scritture.
6. **Registrazione.** Ogni campagna di sondaggio è registrata (chi, quando, quale zona, quanti host) e inviata al SIEM; IT/OT viene avvisato prima se è presente un IDS (per evitare falsi allarmi).
7. **CNC sconosciuto = in attesa.** Un CNC trovato e non presente nel catalogo è "nuovo, in attesa di approvazione" e non si usa; un CNC con identità diversa blocca il collegamento e genera un allarme (specifica).

## 3. Zone sensibili: elenco di riferimento

Il prodotto è multi-sito, quindi l'elenco è una **tipologia**: in ogni sito IT/OT marca nel catalogo quali celle ricadono in uno di questi casi.

| ID | Zona sensibile | Perché | Trigger nel catalogo o nel database |
| --- | --- | --- | --- |
| ZS-1 | Zone con funzioni safety (Z-SAF), robot collaborativi, barriere, F-PLC | Interferenza con funzioni di sicurezza delle persone | Sempre: nessun conduit e nessun sondaggio |
| ZS-2 | Celle con PLC ausiliari o PLC integrati raggiungibili (S7 102, Modbus 502) | Stack PLC noti per bloccarsi con traffico inatteso | Profilo con P-S7 o P-MODBUS |
| ZS-3 | Celle con controlli a risorse limitate o datati: FANUC Embedded Ethernet, iTNC 530, Haas Classic, controlli su Windows non più supportati, convertitori seriale-Ethernet | Pochi client ammessi, CPU del CNC condivisa, stack fragili | Famiglia/modello nel profilo; presenza di P-SERIALE |
| ZS-4 | Celle con protocolli senza autenticazione in scrittura (FOCAS2, DNC/LSV2, EZSocket, Fusion Client UDP) | Una sonda di identificazione apre una sessione su un'interfaccia che permette scritture | Profilo con P-FOCAS, P-HH-DNC, P-LSV2, P-EZSOCKET, P-MAZAK |
| ZS-5 | Celle con famiglie non documentate (OSAI, ECS, D.Electron, interfacce conf. D) | Comportamento ignoto | P-DAVER o confidenza D |
| ZS-6 | Celle con lavorazioni lunghe non interrompibili o produzione critica (indicate dalla Produzione) | Un blocco del controllo costa un pezzo o uno stampo | Marcatura manuale di IT/OT |
| ZS-7 | Segmenti monitorati da IDS/NDR OT | Il sondaggio genera allarmi e rumore nel SOC | Marcatura manuale di IT/OT |

Osservazione: con il parco del database (14 famiglie), quasi ogni cella reale ricade in almeno uno dei casi ZS-2…ZS-5. Per questo la proposta sotto rende il sondaggio attivo **opt-in**.

## 4. Regole del sondaggio per tipo di zona

| Tipo di zona | C0 | P0 | P1 | P2 | P3 |
| --- | --- | --- | --- | --- | --- |
| ZS-1 safety | – | – | **vietato** | **vietato** | **vietato** |
| ZS-2…ZS-7 sensibili | sì | sì | **vietato** | **vietato** | Solo verso un endpoint già censito e approvato nel catalogo, come primo passo del collegamento, una volta |
| Zona macchina non sensibile, sondaggio abilitato da IT/OT | sì | sì | sì, con limiti | sì, con limiti | sì, con limiti |
| Zona macchina non sensibile, sondaggio non abilitato (default) | sì | sì | no | no | come zone sensibili |
| Z-POST, Z-DMZ, Z-OPS, Z-ENT, altre celle | – | solo nella propria zona (agente) | **vietato** | **vietato** | **vietato** |

**Proposta D-3 per Davide**: sondaggio attivo (P1–P3) **disattivato per default in tutte le zone** e abilitato da IT/OT cella per cella, solo dove nessun caso ZS si applica. La specifica dice "disattivato per default sulle zone indicate come sensibili": la proposta è più restrittiva. Impatto: dove il catalogo non è popolato si usa il QR o l'etichetta (metodo 6), quindi RNF-01 (sotto i 5 minuti) si mantiene se il catalogo iniziale è completo (fase 0). Se Davide non approva, vale la regola della specifica con l'elenco ZS-1…ZS-7 come zone sensibili predefinite.

## 5. Requisiti derivati per lo sviluppo

| Requisito | Task |
| --- | --- |
| Campo `sondaggio_attivo` per cella (default `false`) e classificazione ZS nel catalogo | T-201, T-210 |
| Scoperta passiva e attiva eseguita dal gateway, non dal PC | T-206, T-207, T-208, T-219 |
| Limiti di frequenza configurabili da politica, non dall'operatore | T-208, T-210 |
| Il database (`wizard_probe`) non si usa per sondare durante il censimento: solo come riferimento per i profili | T-003, T-306 |
| Test sul banco dei limiti di frequenza con simulatori, mai su CNC reali | T-115 |
