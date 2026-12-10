# Allegato al kick-off – Scheda di censimento CNC

Modulo preparato dal `pm-orchestratore` per il censimento fisico che servirà a **T-003** (responsabile `ingegnere-ot-rete`). T-003 parte solo quando T-001 è approvata: il modulo si consegna al kick-off così OT e Manutenzione sanno già cosa raccogliere.

Il censimento lo fanno **persone in reparto** (OT e Manutenzione), leggendo targhe e schermate del CNC. Nessuno deve cambiare impostazioni sulle macchine o sulla rete per compilarlo.

## Come compilare

Una riga per macchina del reparto pilota nel file [scheda-censimento-cnc.csv](scheda-censimento-cnc.csv) (separatore punto e virgola, si apre con Excel). La prima riga è un esempio da cancellare.

| Colonna | Cosa scrivere |
| --- | --- |
| id_macchina | Codice interno della macchina (cespite o sigla di reparto) |
| reparto, cella | Dove si trova |
| costruttore_macchina, modello_macchina, matricola | Dalla targa della macchina |
| control_id_db | Codice della famiglia del controllo nel database del progetto (tabella sotto); `altro` se non c'è |
| marca_controllo, modello_controllo, versione_firmware | Dalla schermata di sistema del CNC (es. SYSTEM / Diagnosi / Info) |
| opzioni_software_abilitate | Opzioni di comunicazione attive, se note (es. OPC UA, FOCAS, MTConnect, DNC) |
| protocolli_disponibili | Protocolli che la macchina offre oggi, se noti |
| porta_ethernet | Sì / No: la macchina ha una presa di rete collegata? |
| vlan, ip, assegnazione_ip | Da IT/OT: rete a cui è collegata, indirizzo, Statico o DHCP |
| porta_seriale_rs232 | Sì / No |
| convertitore_seriale_ethernet | Sì / No, con modello se presente |
| pc_bordo_macchina | Sì / No: c'è un PC vicino alla macchina che parla con il CNC? |
| note, censito_da, data_censimento | Libere |

## Famiglie di controlli nel database del progetto

| control_id_db | Marca | Famiglia |
| --- | --- | --- |
| fanuc-0i-30i | FANUC | Series 0i / 30i / 31i / 32i |
| siemens-840dsl-828d | Siemens | SINUMERIK 840D sl / 828D |
| siemens-one | Siemens | SINUMERIK ONE / MC |
| heidenhain-tnc | HEIDENHAIN | TNC 320 / 620 / 640 / TNC7 / iTNC 530 |
| fagor-8065 | Fagor Automation | CNC 8065 / 8060 / 8058 (+ 8055 legacy) |
| num-flexium | NUM | Flexium+ / Flexium / Axium Power |
| mitsubishi-m8 | Mitsubishi Electric | M800V/M80V, M800/M80, M700/M70, C80, E80 |
| haas-ngc | Haas | Next Generation Control (NGC) / Classic Haas Control |
| mazak-mazatrol | Mazak | MAZATROL Matrix / Smooth (X, G, Ai, EZ) |
| okuma-osp | Okuma | OSP-P500 / P300 / P200 / P100-II |
| osai | OSAI | OPEN / 10 Series |
| fidia | Fidia | nC / C-series |
| ecs | ECS / BDF Digital | ECS CNC |
| delectron | D.Electron | Z32 |

Fonte: `data/cnc_controls_db.json`. Il criterio di T-003 chiede che ogni riga sia collegata a una di queste famiglie: per le macchine `altro` l'ingegnere OT proporrà come estendere il database.

## Attenzione

Indirizzi IP e VLAN sono informazioni riservate della rete di produzione: il file compilato va consegnato al PM per canale interno e non va pubblicato fuori dal repository privato del progetto.
