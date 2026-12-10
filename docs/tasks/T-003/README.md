# T-003 – Inventario CNC del perimetro (inventario di riferimento)

Stato: **parziale**. Per decisione di Davide, in questo giro la scheda è compilata per **ciascuna delle 14 famiglie** di `data/cnc_controls_db.json` (chiave `controls`), come base da cui parte il censimento fisico. Non è ancora un inventario delle macchine del reparto pilota.

## Come è stato compilato

- File: [inventario-riferimento.csv](inventario-riferimento.csv). Stesse 22 colonne e stesso separatore (`;`) di [../T-001/scheda-censimento-cnc.csv](../T-001/scheda-censimento-cnc.csv). Una riga per famiglia, `id_macchina` = `REF-<control_id>`, 14 righe più intestazione. La riga di esempio di T-001 non è stata riportata.
- Compilato dal database, senza altre fonti e senza alcun accesso a macchine o reti:
  - `control_id_db`, `marca_controllo` (campo `vendor`), `modello_controllo` (campo `models`).
  - `versione_firmware`: i soli valori `min_version` delle interfacce, con confidenza. Sono requisiti minimi dichiarati dal database, non il firmware di una macchina.
  - `opzioni_software_abilitate`: i campi `option_required` e `option_code` per ogni protocollo, con confidenza. Sono le opzioni **necessarie**, non quelle verificate come attive.
  - `protocolli_disponibili`: `protocol` e `default_port` come scritti nel database (anche "da verificare"), con confidenza.
  - `porta_seriale_rs232`: "Previsto dal db (da verificare)" solo dove il database elenca un'interfaccia seriale/DNC (FANUC, HEIDENHAIN, Haas). Le altre famiglie restano vuote: il database non dice che non ce l'hanno.
  - `note`: "da censire", campo e confidenza del database, rischi di rete letti dal campo `security`.
- **Lasciati vuoti** perché esistono solo sulla macchina reale: reparto, cella, costruttore_macchina, modello_macchina, matricola, vlan, ip, assegnazione_ip, porta_ethernet, convertitore_seriale_ethernet, pc_bordo_macchina, censito_da, data_censimento.
- Nessun valore è stato aggiunto o corretto rispetto al database. Dove il database dice "da verificare" o "non reperito", la riga lo ripete. Le righe `ecs` e `delectron` non hanno interfacce documentate (confidenza D): protocolli e opzioni restano da chiedere al costruttore.
- Legenda confidenza del database: A = documentazione ufficiale; B = fonti terze concordanti; C = dedotto; D = non reperibile, chiedere al costruttore.

## Punti da verificare in reparto, per famiglia

Regola generale per chi censisce: **sola lettura** di targhe e schermate. Nessuna modifica a parametri, opzioni o rete, nessun test di connessione. Dove il database non indica la schermata, la tabella dice "non indicato nel db": si usa la schermata di informazioni di sistema del CNC o il manuale della macchina, come previsto dal modulo T-001.

| Famiglia (control_id) | Dove leggere firmware e opzioni | Opzioni o licenze da controllare | Rischi di rete noti (dal db) |
| --- | --- | --- | --- |
| FANUC (fanuc-0i-30i) | Schermata SYSTEM; la porta FOCAS2 è in SYSTEM > EMBED PORT/ETHER BOARD > FOCAS2 (db, conf. B). Serie e versione: non indicato nel db oltre alla schermata di sistema. | Embedded Ethernet o Ethernet Board (parametro 14779#0 secondo fonte terza, conf. B); software PC "MTConnect Server" (a pagamento, gira su un PC vicino alla macchina); opzione "OPC UA Server" solo serie Plus, da confermare con FANUC Italia (conf. D); seriale di serie (conf. C) | FOCAS2 senza autenticazione né cifratura: isolare su VLAN dedicata. MTConnect senza autenticazione. Embedded Ethernet: max 5 client e usa la CPU del CNC. |
| Siemens 840D sl / 828D (siemens-840dsl-828d) | Licenze: Messa in servizio > Licenze (db, conf. A). Versione CNC SW: non indicato nel db. | Licenza "Access MyMachine / OPC UA" (codice 6FC5800-0AP67-0YB0); versioni CNC SW minime nel CSV; su 828D eventuale opzione gestione drive di rete (conf. C). Interfaccia: 828D X130; 840D sl con Thin Client X120/X130; con PCU/IPC eth1/eth2 | OPC UA: policy "None" possibile, accettazione automatica dei certificati attiva di default (il db ne consiglia la disattivazione). S7 (102) senza cifratura. Su PCU/IPC la porta 4840 va aperta a mano nel firewall locale. |
| Siemens ONE / MC (siemens-one) | Non indicato nel db. Riferimento: manuale di configurazione ONE 07/2024 (conf. B). | Licenza OPC UA, codice da confermare per ONE (conf. B) | Come 840D sl (Basic256Sha256): dettagli da manuale, non nel db. |
| HEIDENHAIN (heidenhain-tnc) | Non indicato nel db. Elenco opzioni: indicazione SIK/ID nel CSV, lettura dal controllo non descritta nel db. | OPC UA: opzioni 56-61 (una per applicazione client, max 10) o SIK2 3-02-1; non disponibile su TNC 320. Opzione 18 HEIDENHAIN DNC (3-03-1) | DNC e LSV2 senza cifratura (porte 19000 o 19003 e ritorno 19010-19015 dal CNC verso il PC): isolare. OPC UA richiede scambio certificati con l'operatore. |
| Fagor (fagor-8065) | Non indicato nel db: documentazione dietro login, chiedere a Fagor Italia. | OPC UA: probabile opzione, da verificare (conf. D); adapter MTConnect da verificare (conf. C) | Condivisione file 445 (conf. C), MTConnect senza cifratura. |
| NUM (num-flexium) | Non indicato nel db. | Licenza NUM IIoTgateway (file di licenza; trial 1 ora); opzione CH-50052026 per dati NUMROTO; versioni minime nel CSV | MTConnect senza autenticazione; MQTT in chiaro sulla 1883 (TLS su 8883) con traffico dal CNC verso il broker: va confinato nella cella. Il gateway gira su un PC Windows. |
| Mitsubishi (mitsubishi-m8) | Non indicato nel db. | Software PC MTConnect (Data Collector non più ordinabile da ott. 2025); libreria EZSocket (licenza); OPC UA da verificare (conf. D) | MTConnect ed EZSocket (683, da verificare) senza cifratura. |
| Haas (haas-ngc) | Porta dati: Setting 143 (0 = disattivato), db conf. B. Versione software: non indicato nel db. | Comandi Q: nessuna opzione su NGC (verificare versione); agent MTConnect integrato su software recente, porta 8082 dedotta (conf. C) | Raccolta dati senza cifratura né autenticazione; Net Share 445. Seriale solo su Classic (CHC). |
| Mazak (mazak-mazatrol) | Non indicato nel db. | MTConnect nativo su SmoothEZ, da acquistare per Preview G, SmoothEZ, Smart; Fusion Client >= 2.1 (porta 51001) | MTConnect e Fusion Client senza autenticazione. |
| Okuma (okuma-osp) | Non indicato nel db. | App MTConnect dal THINC App Store (P300) o aggiornamento THINC API dal rivenditore (P200, P100-II); OPC UA su P500 da verificare (conf. D) | MTConnect senza autenticazione. |
| OSAI (osai) | Non indicato nel db. | Tutto da verificare (conf. D): contattare OSAI o il costruttore | Non valutabile: nessuna documentazione pubblica. |
| Fidia (fidia) | Non indicato nel db. | Software "Fidia Machine Monitor" attivo sul CNC (conf. B) | Sicurezza non indicata. |
| ECS (ecs) | Non indicato nel db. | Nessun dato (conf. D) | Non valutabile. |
| D.Electron (delectron) | Non indicato nel db. | Nessun dato (conf. D) | Non valutabile. |

## Conseguenze per zone e conduit (T-005)

Indicazioni dal database, da confermare con il censimento fisico:

1. **FOCAS2, DNC/LSV2 HEIDENHAIN, S7, EZSocket e comandi Q Haas non hanno cifratura**: queste macchine vanno in una zona di cella isolata, con conduit verso il gateway di cella (terminazione TLS sul gateway) e nessun accesso diretto dalla rete di reparto.
2. **MTConnect e MQTT senza cifratura** (FANUC, NUM, Mitsubishi, Haas, Mazak, Okuma, Fagor): trattati come traffico di sola lettura confinato nella zona di cella. Il conduit esterno passa solo dal gateway.
3. **HEIDENHAIN DNC** richiede connessioni dal CNC verso il PC (19010-19015): è l'unico caso del db con flusso CNC verso PC su porte multiple. Il conduit va dichiarato bidirezionale e limitato a quell'host. MQTT NUM è CNC verso broker: stesso trattamento, broker dentro la cella.
4. **Server su PC vicino alla macchina** (FANUC MTConnect Server, NUM IIoTgateway, Mitsubishi, Fusion Client): il PC di bordo entra nella zona della macchina e va inventariato (colonna `pc_bordo_macchina`).
5. **OPC UA** (Siemens, HEIDENHAIN, NUM): è l'unico protocollo con cifratura e certificati. Servono regole di gestione certificati in T-005 e un controllo sull'accettazione automatica dei certificati Siemens.
6. **Seriale** (FANUC, HEIDENHAIN, Haas CHC): non è raggiungibile dalla rete. Serve un convertitore seriale-Ethernet dentro la zona di cella (vedere T-305). Il database non dà modelli di convertitore.
7. **Famiglie con dati D** (OSAI, ECS, D.Electron, e le interfacce D di FANUC, Fagor, Mitsubishi, Okuma): non si può definire un profilo di porte consentite. Nessuna regola firewall per queste finché non arrivano le informazioni dai costruttori.
8. Il sondaggio attivo resta vietato nelle zone sensibili: i campi `wizard_probe` del database non vanno usati per il censimento.

## Stato dei criteri di accettazione

| Criterio | Stato | Evidenza |
| --- | --- | --- |
| Ogni riga collegata a una famiglia del database controlli | Soddisfatto per le 14 righe di riferimento | colonna `control_id_db` di [inventario-riferimento.csv](inventario-riferimento.csv), tutti gli id presenti nel db |
| Inventario completo per il 100% delle macchine del reparto pilota | **Non soddisfatto, non soddisfacibile senza censimento fisico** | Le righe sono famiglie, non macchine: mancano reparto, cella, matricola, firmware reale, VLAN/IP, porte, seriale, PC di bordo |

## Chi deve fare cosa per chiudere il criterio

| Chi | Azione |
| --- | --- |
| Responsabile OT del reparto pilota | Fornire l'elenco delle macchine del reparto pilota (id, cella). Compilare VLAN, IP e assegnazione IP (dati riservati) a partire dai dati di rete esistenti, senza scansioni. |
| Manutenzione | Per ogni macchina, in sola lettura: targa (costruttore, modello, matricola), schermata di sistema del CNC (modello, versione firmware), elenco opzioni/licenze, presenza porta di rete collegata, porta seriale, convertitori e PC di bordo. Scegliere nel CSV il `control_id_db` della riga di riferimento più vicina, oppure `altro`. |
| Ingegnere OT (T-003, secondo passaggio) | Copiare le righe di riferimento per ogni macchina, controllare coerenza e completezza, proporre estensioni del database per le macchine `altro`. |
| Davide | Confermare perimetro e reparto pilota. Decidere se contattare i costruttori per le interfacce con confidenza D. |

Il file compilato contiene IP e VLAN: consegnare per canale interno, non pubblicare fuori dal repository privato.

## Decisione di Davide (10/12/2026)

Il prodotto deve essere compatibile con il maggior numero possibile di modelli: T-003 si chiude con l'**inventario di riferimento per le 14 famiglie** del database al posto del censimento di un singolo reparto. Il censimento fisico (OT e Manutenzione, sola lettura) resta da fare per ogni sito prima del pilota e della prova in cella (T-114, T-228), usando questo file come base.
