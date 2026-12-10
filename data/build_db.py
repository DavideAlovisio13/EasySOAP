#!/usr/bin/env python3
"""Genera il database dei controlli CNC (JSON per il wizard, CSV, XLSX consultabile)."""
import csv, json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

OUT = sys.argv[1]

# Fonti (id -> url, tipo)
SRC = {
 "TM2025": ("https://s3.eu-south-1.amazonaws.com/wp.cluster04.techmec.it/media/TAVOLA-ROTONDA-CNC_art.pdf", "rivista IT (Tecnologie Meccaniche, giu 2025)"),
 "SIE_OPCUA": ("https://cache.industry.siemens.com/dl/files/643/109772643/att_1001368/v1/840Dsl_828D_OPCUA_config_man_0819_en-US.pdf", "ufficiale Siemens"),
 "SIE_ONE": ("https://cache.industry.siemens.com/dl/files/027/109974027/att_1295645/v1/ONE_OPCUA_config_man_0724_de-DE.pdf", "ufficiale Siemens"),
 "MM_SIE": ("https://support.machinemetrics.com/hc/en-us/articles/4402922798739", "integratore terzo"),
 "HH_OPCUA": ("https://www.heidenhain.de/fileadmin/pdf/en/01_Products/Broschueren/BR_OPC_UA_NC_Server_ID1355797_en.pdf", "ufficiale Heidenhain"),
 "HH_OPT": ("https://www.heidenhain.de/fileadmin/pdf/en/01_Products/Prospekte/PR_Options_and_Accessories_for_TNC_ID827222_en.pdf", "ufficiale Heidenhain"),
 "HH_DNC": ("https://www.heidenhain.com/products/software/heidenhain-dnc", "ufficiale Heidenhain"),
 "CYBUS_HH": ("https://docs.cybus.io/2-1-0/guides/machine-connectivity/connecting-a-machine-via-heidenhain-dnc-interface", "integratore terzo"),
 "PYLSV2": ("https://pylsv2.readthedocs.io/en/master/protocol.html", "open source (reverse engineering)"),
 "DW_FANUC": ("https://docs.devicewise.com/Content/Products/GatewayDevelopersGuide/Devices/DeviceTypes/FANUCCNC/FANUC-CNC-setting-ethernet-board-ethernet-function.htm", "integratore terzo"),
 "KEP_FOCAS": ("https://www.ptc.com/en/store/kepware/drivers/fanuc-focas-ethernet", "integratore terzo"),
 "FANUC_MTC": ("https://www.fanucamerica.com/products/software/mt-connect-server", "ufficiale FANUC America"),
 "FANUC_EU": ("https://fanuc.eu/ch/it/cnc/connectivity/opc-server", "ufficiale FANUC Europe"),
 "HAAS_MDC": ("https://www.haascnc.com/service/online-manuals/next-gen-control-electrical---service-manual/ngc---machine-data-collection.html", "ufficiale Haas (pagina non scaricabile in automatico)"),
 "CHATTER_HAAS": ("https://support.chatter.dev/docs/integration/haas-ngc", "integratore terzo"),
 "TRAK_HAAS": ("https://github.com/TrakHound/MTConnect.NET/discussions/43", "community"),
 "MM_MAZAK": ("https://support-hub.svc.machinemetrics.com/docs/machine-connectivity/mazak-connectivity-guide", "integratore terzo"),
 "MM_OKUMA": ("https://support.machinemetrics.com/hc/en-us/articles/360051647593-Okuma-Collecting-Data-with-MTConnect", "integratore terzo"),
 "OKUMA_P300": ("https://www.okuma.com/files/documents/p300_whitepaper_final_2013_11_22.pdf", "ufficiale Okuma"),
 "OKUMA_P500": ("https://www.okuma.eu/technology/control/osp-p500/", "ufficiale Okuma Europe"),
 "MIT_MTC": ("https://www.mitsubishielectric.com/fa/products/cnt/cnc/pmerit/iot/mtconnect_data_collector/index.html", "ufficiale Mitsubishi Electric"),
 "MIT_IOT": ("https://eu-assets.contentstack.com/v3/assets/blt5412ff9af9aef77f/blt3846c00e028e8b20/63fe0fb023414c378cccad66/Software_Tool_&_IOT_related_products_bnpa1246engb.pdf", "ufficiale Mitsubishi Electric (catalogo)"),
 "NUM_I40": ("https://www.num.com/fileadmin/documents/Manuals/FlexiumPlus/M00059EN-02_NUM_Industry_4.0_solutions_User_manual.pdf", "ufficiale NUM"),
 "FIDIA_MM": ("https://www.fidia.it/en/products/machine-monitor/", "ufficiale Fidia"),
 "FAGOR_DS": ("https://www.cncpd.com/wp-content/uploads/2025/01/FAGOR-DIGITAL-SUITE-full-slide-show.pdf", "distributore (presentazione Fagor)"),
 "FAGOR_MAG": ("https://www.fagorautomation.com/downloads/boletines/it/magazine_3.pdf", "ufficiale Fagor (magazine)"),
 "OPCF_CNC": ("https://reference.opcfoundation.org/CNC/v100/docs/4", "standard OPC Foundation"),
 "UMATI": ("https://www.emco-world.com/it/prodotti/formazione/softwarecontrolli/estensioni/umati.html", "costruttore terzo"),
}

# Affidabilità:
#  A = verificato su documentazione ufficiale del costruttore
#  B = verificato su fonti terze concordanti (integratori, community)
#  C = dedotto / conoscenza di settore, NON verificato in questa ricerca
#  D = informazione non reperibile pubblicamente (serve costruttore/rivenditore)

CONTROLS = [
 # ---------------- FANUC
 dict(id="fanuc-0i-30i", vendor="FANUC", family="Series 0i / 30i / 31i / 32i",
      models="0i-D, 0i-F, 0i-F Plus, 30i/31i/32i-A, -B, -B Plus (anche 16i/18i/21i con Ethernet board)",
      diffusione_it="Alta", note_diffusione="Partecipa alla tavola rotonda CNC di Tecnologie Meccaniche (2025); controllo standard su moltissime macchine giapponesi/taiwanesi e italiane (dedotto, nessun dato di quota pubblico).",
      sources_diffusione=["TM2025"]),
 dict(id="siemens-840dsl-828d", vendor="Siemens", family="SINUMERIK 840D sl / 828D",
      models="840D sl (NCU 7x0 + PCU/IPC o Thin Client), 828D (PPU)",
      diffusione_it="Alta", note_diffusione="Presente alla tavola rotonda 2025; molto diffuso su costruttori europei e italiani (dedotto).", sources_diffusione=["TM2025"]),
 dict(id="siemens-one", vendor="Siemens", family="SINUMERIK ONE / MC",
      models="SINUMERIK ONE (NCU 1750/1760, PPU 1740), SINUMERIK MC",
      diffusione_it="Media (in crescita)", note_diffusione="Successore dell'840D sl, presente sulle macchine nuove (dedotto).", sources_diffusione=["SIE_ONE"]),
 dict(id="heidenhain-tnc", vendor="HEIDENHAIN", family="TNC 320 / 620 / 640 / TNC7 / iTNC 530",
      models="TNC 320, TNC 620, TNC 640, TNC7 (basic/go/select), iTNC 530 (legacy), CNC PILOT 640",
      diffusione_it="Alta", note_diffusione="Presente alla tavola rotonda 2025; molto diffuso su fresatrici e centri di lavoro europei (dedotto).", sources_diffusione=["TM2025"]),
 dict(id="fagor-8065", vendor="Fagor Automation", family="CNC 8065 / 8060 / 8058 (+ 8055 legacy)",
      models="8065 (M/T, elite/power), 8060, 8058, 8055 (fuori produzione)",
      diffusione_it="Media", note_diffusione="Fagor Italia presente alla tavola rotonda 2025, dichiara crescita a doppia cifra in Italia nel Q1 2025.", sources_diffusione=["TM2025"]),
 dict(id="num-flexium", vendor="NUM", family="Flexium+ / Flexium / Axium Power",
      models="Flexium+ 6/8/68, Flexium, Axium Power",
      diffusione_it="Media (nicchia: rettifica utensili, macchine speciali)", note_diffusione="NUM presente alla tavola rotonda 2025.", sources_diffusione=["TM2025"]),
 dict(id="mitsubishi-m8", vendor="Mitsubishi Electric", family="M800V/M80V, M800/M80, M700/M70, C80, E80",
      models="M800V/M80V, M800/M80, M700V/M70V, M700/M70, E80/E70, C80",
      diffusione_it="Media", note_diffusione="Diffuso su macchine giapponesi/taiwanesi (dedotto).", sources_diffusione=[]),
 dict(id="haas-ngc", vendor="Haas", family="Next Generation Control (NGC) / Classic Haas Control",
      models="NGC (dal 2014 circa), Classic Haas Control (CHC, legacy)",
      diffusione_it="Media (installato su macchine Haas)", note_diffusione="Controllo proprietario delle macchine Haas (dedotto).", sources_diffusione=[]),
 dict(id="mazak-mazatrol", vendor="Mazak", family="MAZATROL Matrix / Smooth (X, G, Ai, EZ)",
      models="MAZATROL 640, Matrix, Matrix 2, SmoothX, SmoothG, SmoothAi, SmoothEZ, Preview G, Smart",
      diffusione_it="Media (installato su macchine Mazak)", note_diffusione="Controllo proprietario Mazak, spesso su base Mitsubishi (dedotto).", sources_diffusione=[]),
 dict(id="okuma-osp", vendor="Okuma", family="OSP-P500 / P300 / P200 / P100-II",
      models="OSP-P500, OSP-P300, OSP-P200, OSP-P100II",
      diffusione_it="Bassa-Media (installato su macchine Okuma)", note_diffusione="Controllo proprietario Okuma (dedotto).", sources_diffusione=[]),
 dict(id="osai", vendor="OSAI (Italia)", family="OPEN / 10 Series",
      models="OPENcontrol, Series 10 (varie generazioni)",
      diffusione_it="Media (nicchia: legno, vetro, marmo, macchine speciali)", note_diffusione="Costruttore italiano; diffusione stimata, nessun dato pubblico.", sources_diffusione=[]),
 dict(id="fidia", vendor="Fidia (Italia)", family="nC / C-series",
      models="nC 1x/2x, C-series (stampi, fresatura alta velocità)",
      diffusione_it="Bassa (nicchia stampi)", note_diffusione="Costruttore italiano (Torino); diffusione stimata.", sources_diffusione=[]),
 dict(id="ecs", vendor="ECS / BDF Digital (Italia)", family="ECS CNC",
      models="ECS serie 2000 e successive",
      diffusione_it="Bassa (nicchia)", note_diffusione="Presente alla tavola rotonda 2025.", sources_diffusione=["TM2025"]),
 dict(id="delectron", vendor="D.Electron (Italia)", family="Z32",
      models="Z32 e derivati",
      diffusione_it="Bassa (nicchia)", note_diffusione="Presente alla tavola rotonda 2025.", sources_diffusione=["TM2025"]),
]

# Interfacce: una riga per (controllo, protocollo)
I = []
def add(cid, protocol, **k):
    base = dict(control_id=cid, protocol=protocol, transport="", default_port="", port_configurable="",
                direction="PC→CNC", option_required="", option_code="", min_version="", auth="",
                security="", max_clients="", access="", sdk_client="", wizard_probe="", notes="",
                confidence="C", sources=[])
    base.update(k); I.append(base)

# FANUC
add("fanuc-0i-30i", "FOCAS2 (Ethernet)", transport="TCP (binario proprietario)", default_port="8193",
    port_configurable="Sì (5001–65535, schermata SYSTEM > EMBED PORT/ETHER BOARD > FOCAS2)",
    option_required="Embedded Ethernet o (Fast) Ethernet Board; abilitazione Embedded Ethernet con parametro 14779#0 (secondo fonte terza)",
    option_code="Da verificare per serie (su 0i-F/30i-B l'Embedded Ethernet è normalmente di serie)",
    auth="Nessuna", security="Nessuna cifratura: isolare su VLAN/segmento dedicato",
    max_clients="Fast Ethernet Board 20; Ethernet Board 10; Embedded Ethernet 5 client (1 PC consigliato)",
    access="Lettura/scrittura (stato, programmi, variabili macro, parametri, PMC)",
    sdk_client="Libreria FANUC FOCAS (Fwlib32/Fwlib64 Windows, versione Linux); driver Kepware, Neuron, ecc.",
    wizard_probe="TCP connect su 8193; poi cnc_allclibhndl3 + cnc_sysinfo per serie/modello",
    notes="Parametri utili: 0020 (I/O device per DNC), 0904 (DHCP/DNS), 0924 (attesa). L'Embedded Ethernet usa la CPU del CNC: limitare la frequenza di polling.",
    confidence="B", sources=["DW_FANUC", "KEP_FOCAS"])
add("fanuc-0i-30i", "MTConnect (FANUC MTConnect Server)", transport="HTTP/XML", default_port="5000 (default agent MTConnect, da verificare)",
    port_configurable="Sì", option_required="Software PC FANUC MTConnect Server (licenza a pagamento), che usa FOCAS verso il CNC",
    min_version="Serie 30i/31i/32i-A/B, 0i-D/F", auth="Nessuna (HTTP)", security="Nessuna di default",
    access="Sola lettura", sdk_client="Qualsiasi client MTConnect (HTTP GET /probe, /current, /sample)",
    wizard_probe="HTTP GET http://<ip>:5000/probe", notes="Non è un'opzione embedded: gira su un PC/IPC vicino alla macchina (Windows 7/10).",
    confidence="A", sources=["FANUC_MTC"])
add("fanuc-0i-30i", "OPC UA (FANUC OPC UA Server)", transport="opc.tcp", default_port="4840 (standard OPC UA, da verificare)",
    option_required="Opzione software CNC 'OPC UA Server' (serie Plus) – da confermare con FANUC Italia", option_code="Non reperito",
    min_version="30i-B Plus / 0i-F Plus (dedotto)", auth="Da verificare", security="Da verificare",
    access="Lettura (dedotto)", wizard_probe="OPC UA GetEndpoints su opc.tcp://<ip>:4840",
    notes="La pagina ufficiale FANUC Europe 'OPC Server' non riporta dettagli tecnici: informazione da chiedere a FANUC.",
    confidence="D", sources=["FANUC_EU"])
add("fanuc-0i-30i", "RS-232 / DNC seriale", transport="Seriale RS-232", default_port="—", direction="Bidirezionale",
    option_required="Di serie (porta I/O canale 0/1)", auth="Nessuna", security="—",
    access="Trasferimento programmi / DNC", wizard_probe="Non rilevabile in rete: chiedere all'operatore",
    notes="Parametri I/O (es. 0020, 0101–0113 baud/stop bit) – valori da documentare per singola macchina.",
    confidence="C")

# SIEMENS 840D sl / 828D
add("siemens-840dsl-828d", "OPC UA (SINUMERIK OPC UA Server)", transport="opc.tcp", default_port="4840",
    port_configurable="Sì (sconsigliato cambiarla)",
    option_required="Licenza 'Access MyMachine / OPC UA' da attivare in Messa in servizio > Licenze",
    option_code="6FC5800-0AP67-0YB0",
    min_version="CNC SW 4.5; 4.7 SP2–SP5; 4.8 SP2–SP3; 4.92 (server OPC UA V2.2 / V3.0 SP1)",
    auth="Utente/password (admin creato in messa in servizio); utenti con certificato; anonimo disattivato di default",
    security="None (disattivato di default), Basic128Rsa15, Basic256, Basic256Sha256 – Sign / SignAndEncrypt; certificato server auto-generato (20 anni); 'accetta certificati automaticamente' ATTIVO di default (consigliato disattivarlo)",
    access="Lettura/scrittura variabili NC/PLC, allarmi, trasferimento file, metodi",
    sdk_client="Qualsiasi client OPC UA (open62541, .NET Standard, UaExpert per test)",
    wizard_probe="OPC UA GetEndpoints su opc.tcp://<ip>:4840",
    notes="Interfacce: 828D → X130; 840D sl con Thin Client → X120/X130 dell'NCU; 840D sl con PCU/IPC → eth1/eth2 (non eth3). Su PCU/IPC la porta va aperta a mano nel firewall.",
    confidence="A", sources=["SIE_OPCUA", "MM_SIE"])
add("siemens-840dsl-828d", "S7 (PLC integrato)", transport="ISO-on-TCP (S7comm)", default_port="102",
    option_required="Nessuna (accesso al PLC integrato)", auth="Nessuna / protezione di accesso PLC", security="Nessuna cifratura",
    access="Lettura/scrittura aree PLC (DB, merker)", sdk_client="Snap7, libnodave, driver Kepware",
    wizard_probe="TCP connect su 102", notes="Da usare solo se il costruttore della macchina lo consente; dati NC limitati.",
    confidence="C")
add("siemens-840dsl-828d", "Condivisione file / Rete logica", transport="SMB/CIFS", default_port="445", direction="Bidirezionale",
    option_required="Per drive di rete su 828D può servire opzione 'Gestione drive di rete' (da verificare)", auth="Utente/password Windows", security="Dipende dalla versione SMB",
    access="Trasferimento programmi", wizard_probe="TCP 445", confidence="C")

# SIEMENS ONE
add("siemens-one", "OPC UA (SINUMERIK OPC UA Server)", transport="opc.tcp", default_port="4840",
    option_required="Licenza OPC UA (stessa famiglia 'Access MyMachine / OPC UA' – codice da confermare per ONE)",
    min_version="Manuale di configurazione ONE 07/2024", auth="Utente/password, certificati",
    security="Come 840D sl (Basic256Sha256 Sign/SignAndEncrypt); dettagli nel manuale ONE",
    access="Lettura/scrittura; supporto umati/OPC UA for Machine Tools (dedotto)",
    wizard_probe="OPC UA GetEndpoints su opc.tcp://<ip>:4840", confidence="B", sources=["SIE_ONE"])

# HEIDENHAIN
add("heidenhain-tnc", "OPC UA (HEIDENHAIN OPC UA NC Server)", transport="opc.tcp", default_port="4840 (non indicato nella brochure, standard OPC UA)",
    option_required="Una opzione software per ogni applicazione client collegata (max 10 applicazioni per controllo); trial unica di 90 giorni",
    option_code="Opzioni 56–61 (SIK ID 1291434-01…-06); SIK2 software option 3-02-1 (ID 1395873-01)",
    min_version="TNC 640 NC SW 10+ (dati utensile 16–17); TNC 620 08+; TNC7 16+ (basic 18+, go/select 20+). Non disponibile su TNC 320.",
    auth="Certificati X.509 v3; utente/password abilitabili dal costruttore; permessi dalla gestione utenti del TNC",
    security="SignAndEncrypt obbligatorio; policy Basic256Sha256, Aes128Sha256RsaOaep, Aes256Sha256RsaPss",
    access="Lettura dati di produzione, messaggi macchina, utensili, assi; automazione (scrittura) da versioni recenti",
    sdk_client="Qualsiasi client OPC UA con supporto SignAndEncrypt",
    wizard_probe="OPC UA GetEndpoints su opc.tcp://<ip>:4840; gestire scambio certificati con l'operatore",
    notes="Non supporta connessioni non cifrate: il wizard deve generare un certificato client e guidare l'accettazione sul TNC.",
    confidence="A", sources=["HH_OPCUA", "HH_OPT"])
add("heidenhain-tnc", "HEIDENHAIN DNC (RemoTools SDK / COM)", transport="TCP (LSV2 incapsulato)", default_port="iTNC 530/TNC 426: 19000; TNC 640: 19003 + porte di ritorno 19010–19015 (CNC→PC)",
    option_required="Opzione 18 HEIDENHAIN DNC (software option 3-03-1)", option_code="Opzione 18",
    min_version="TNC 320, 620, 640, TNC7, TNC7 basic, iTNC 530",
    auth="TNC 640: password (PLC, utente, tabelle, sistema); iTNC 530: nessuna", security="Nessuna cifratura",
    access="Lettura/scrittura (stato, tabelle, file, eventi)", sdk_client="HEIDENHAIN RemoTools SDK (componente COM, solo Windows)",
    wizard_probe="TCP connect su 19000/19003", notes="Richiede PC Windows; il firewall deve permettere connessioni in ingresso dal CNC (19010–19015).",
    confidence="A", sources=["HH_OPT", "HH_DNC", "CYBUS_HH"])
add("heidenhain-tnc", "LSV2 (TNCremo / trasferimento file)", transport="TCP (binario, big-endian)", default_port="19000 (dedotto, comune a TNCremo)",
    option_required="Nessuna per trasferimento file e stato base; login 'DNC' richiede l'opzione", auth="Login a livelli (INSPECT, FILE, DNC…), password su controlli recenti",
    security="Nessuna cifratura (su controlli recenti possibile tunnel SSH – da verificare)",
    access="File, stato programma, assi", sdk_client="TNCremo (Heidenhain), pyLSV2 (open source)",
    wizard_probe="TCP connect su 19000", confidence="B", sources=["PYLSV2"])
add("heidenhain-tnc", "RS-232 / RS-422 (FE / LSV2 seriale)", transport="Seriale", default_port="—", direction="Bidirezionale",
    option_required="Di serie", auth="—", security="—", access="Trasferimento programmi", wizard_probe="Non rilevabile in rete", confidence="C")

# FAGOR
add("fagor-8065", "OPC UA", transport="opc.tcp", default_port="4840 (da verificare)",
    option_required="Probabile opzione software / Fagor Digital Suite – da verificare", option_code="Non reperito",
    auth="Da verificare", security="Da verificare", wizard_probe="OPC UA GetEndpoints su 4840",
    notes="La documentazione tecnica Fagor è dietro login (area clienti): chiedere a Fagor Italia.",
    confidence="D", sources=["FAGOR_DS", "FAGOR_MAG"])
add("fagor-8065", "MTConnect (adapter Fagor)", transport="HTTP/XML", default_port="5000 (da verificare)",
    option_required="Adapter MTConnect Fagor (annunciato ~2015) – da verificare disponibilità", auth="Nessuna", security="Nessuna",
    access="Sola lettura", wizard_probe="HTTP GET /probe", confidence="C", sources=["FAGOR_MAG"])
add("fagor-8065", "Condivisione file Windows", transport="SMB/CIFS", default_port="445", direction="Bidirezionale",
    option_required="Nessuna (8065 basato su Windows embedded – dedotto)", auth="Utente/password Windows", security="Dipende dalla configurazione",
    access="Trasferimento programmi", wizard_probe="TCP 445", confidence="C")

# NUM
add("num-flexium", "OPC UA (NUM IIoTgateway)", transport="opc.tcp", default_port="Configurabile (esempio nel manuale: 48030)",
    option_required="NUM IIoTgateway con file di licenza (trial 1 ora); dati NUMROTO: opzione CH-50052026", option_code="CH-50052026 (per dati NUMROTO)",
    min_version="Flexium > 3.6.0.0; Axium Power > R2", auth="Gestione utenti (sezione Flexium OPC UA server)",
    security="None:None (attivabile) + Basic256Sha256, Aes128Sha256RsaOaep, Aes256Sha256RsaPss (Sign / SignAndEncrypt)",
    access="Data Access, History Access, Alarms & Conditions; NodeSet umati e NUM",
    sdk_client="Qualsiasi client OPC UA", wizard_probe="OPC UA GetEndpoints sulla porta configurata",
    notes="Il gateway gira su PC Windows; aprire NUM.IIoTgateway.exe e la porta nel firewall.",
    confidence="A", sources=["NUM_I40"])
add("num-flexium", "MTConnect (NUM IIoTgateway / MDTO)", transport="HTTP/XML", default_port="5000", port_configurable="Sì (1–49000)",
    option_required="Licenza IIoTgateway", auth="Nessuna", security="Nessuna", access="Sola lettura",
    wizard_probe="HTTP GET http://<ip>:5000/probe", confidence="A", sources=["NUM_I40"])
add("num-flexium", "MQTT (NUM IIoTgateway)", transport="MQTT", default_port="1883 (8883 con TLS)", direction="CNC→broker",
    option_required="Licenza IIoTgateway", auth="Utente/password broker", security="No TLS / TLS / TLS con certificati non attendibili",
    access="Pubblicazione dati", wizard_probe="—", confidence="A", sources=["NUM_I40"])

# MITSUBISHI
add("mitsubishi-m8", "MTConnect (Mitsubishi MTConnect Adapter / Data Collector)", transport="HTTP/XML", default_port="Agent C++ MTConnect (default 5000)",
    option_required="Software PC Mitsubishi (Windows 11); Data Collector non più ordinabile da ott. 2025",
    min_version="M800V/M80V, M800/M80, E80, C80, M700V/M70V, M700/M70, E70", auth="Nessuna", security="Nessuna",
    access="Sola lettura", sdk_client="MTConnect C++ Agent ≥ 13.0.11 consigliato", wizard_probe="HTTP GET /probe",
    confidence="A", sources=["MIT_MTC"])
add("mitsubishi-m8", "EZSocket / Custom API (protocollo Ethernet proprietario)", transport="TCP", default_port="683 (da verificare)",
    option_required="Libreria di sviluppo Mitsubishi (licenza)", auth="Da verificare", security="Nessuna (dedotto)",
    access="Lettura/scrittura", sdk_client="EZSocket (Windows), driver Kepware/Neuron", wizard_probe="TCP connect su 683",
    confidence="C", sources=["MIT_IOT"])
add("mitsubishi-m8", "OPC UA", transport="opc.tcp", default_port="4840 (da verificare)",
    option_required="Da verificare (citato nel catalogo IoT Mitsubishi)", auth="Da verificare", security="Da verificare",
    wizard_probe="OPC UA GetEndpoints", confidence="D", sources=["MIT_IOT"])

# HAAS
add("haas-ngc", "Machine Data Collection (comandi Q)", transport="TCP (testo ASCII, comandi Q100/Q500/Q600…)", default_port="5051 (valore tipico)",
    port_configurable="Sì – Setting 143 = porta (0 = disattivato)", option_required="Nessuna su NGC (verificare versione software)",
    auth="Nessuna", security="Nessuna cifratura", access="Lettura (stato, contapezzi, variabili macro) – scrittura limitata variabili",
    sdk_client="Socket TCP semplice", wizard_probe="TCP connect sulla porta del Setting 143, invio '?Q100'",
    notes="Disattivare HaasConnect/HaasDrop/Remote Net Share se creano problemi (fonte terza); IP statico consigliato.",
    confidence="B", sources=["HAAS_MDC", "CHATTER_HAAS"])
add("haas-ngc", "MTConnect (agent integrato NGC)", transport="HTTP/XML", default_port="8082 (dedotto, da verificare)",
    option_required="Integrato su NGC con software recente (da verificare)", auth="Nessuna", security="Nessuna", access="Sola lettura",
    wizard_probe="HTTP GET http://<ip>:8082/probe", confidence="C", sources=["TRAK_HAAS"])
add("haas-ngc", "Net Share (condivisione file)", transport="SMB/CIFS", default_port="445", direction="Bidirezionale",
    option_required="Nessuna", auth="Utente/password", security="Dipende dalla versione SMB", access="Trasferimento programmi",
    wizard_probe="TCP 445", confidence="C")
add("haas-ngc", "RS-232 (Classic Haas Control)", transport="Seriale", default_port="—", direction="Bidirezionale",
    option_required="Di serie su CHC", auth="—", security="—", access="DNC / MDC seriale (Q-commands)", wizard_probe="Non rilevabile in rete", confidence="B", sources=["CHATTER_HAAS"])

# MAZAK
add("mazak-mazatrol", "MTConnect", transport="HTTP/XML", default_port="5000 (dedotto)",
    option_required="Nativo su SmoothEZ; da acquistare da Mazak per Preview G, SmoothEZ, Smart",
    auth="Nessuna", security="Nessuna", access="Sola lettura", wizard_probe="HTTP GET http://<ip>:5000/probe",
    confidence="B", sources=["MM_MAZAK"])
add("mazak-mazatrol", "Mazak Fusion Client (MAZA-CARE)", transport="UDP", default_port="51001",
    option_required="Applicazione Fusion Client ≥ 2.1 (Matrix, SmoothX/Ai/G)", auth="Nessuna", security="Nessuna",
    access="Lettura", wizard_probe="—", confidence="B", sources=["MM_MAZAK"])

# OKUMA
add("okuma-osp", "MTConnect (THINC App)", transport="HTTP/XML", default_port="5000 (dedotto)",
    option_required="OSP-P300: app MTConnect dal THINC App Store (auto-installabile); P200/P100-II: aggiornamento THINC API dal rivenditore + app",
    min_version="OSP-P300, P200, P100-II (altri P100 non supportati)", auth="Nessuna", security="Nessuna", access="Sola lettura",
    notes="Spuntare 'Enable Monitoring Tags'. Verifica compatibilità con tool Scout su MyOkuma.", wizard_probe="HTTP GET /probe",
    confidence="B", sources=["MM_OKUMA"])
add("okuma-osp", "THINC API (.NET, locale)", transport="API .NET sul PC del controllo", default_port="— (locale)",
    option_required="THINC API (versione legata al controllo)", auth="—", security="—", access="Lettura/scrittura locale",
    sdk_client="App .NET installata sul controllo Windows", wizard_probe="—", confidence="A", sources=["OKUMA_P300"])
add("okuma-osp", "OPC UA (OSP-P500)", transport="opc.tcp", default_port="4840 (da verificare)",
    option_required="Da verificare", auth="Okuma dichiara identificazione avanzata e cifratura delle comunicazioni", security="Cifratura (dichiarata, dettagli non pubblici)",
    wizard_probe="OPC UA GetEndpoints", confidence="D", sources=["OKUMA_P500"])

# OSAI / FIDIA / ECS / D.ELECTRON
add("osai", "OPC UA / API proprietaria", transport="Da verificare", default_port="Da verificare",
    option_required="Da verificare", auth="Da verificare", security="Da verificare",
    notes="Nessuna documentazione tecnica pubblica trovata: contattare OSAI o il costruttore della macchina.", confidence="D")
add("fidia", "OPC UA (Fidia Machine Monitor)", transport="opc.tcp", default_port="Non indicata",
    option_required="Software Fidia Machine Monitor (in background sul CNC Fidia)", auth="Non indicata", security="Non indicata",
    access="Stato, allarmi, programma, parametri dinamici, energia (da database locale)", wizard_probe="OPC UA GetEndpoints",
    confidence="B", sources=["FIDIA_MM"])
add("ecs", "Da verificare", notes="Nessuna documentazione pubblica trovata.", confidence="D")
add("delectron", "Da verificare", notes="Nessuna documentazione pubblica trovata.", confidence="D")

PROTOCOLS = [
 dict(protocol="OPC UA", default_port="4840/tcp", note="Standard aperto; companion spec OPC 40502 (CNC Systems) e umati / OPC UA for Machine Tools", source="OPCF_CNC"),
 dict(protocol="MTConnect", default_port="5000/tcp (agent HTTP)", note="Standard aperto, sola lettura, XML/JSON su HTTP", source=""),
 dict(protocol="FOCAS2", default_port="8193/tcp", note="Proprietario FANUC, nessuna autenticazione", source="DW_FANUC"),
 dict(protocol="LSV2 / HEIDENHAIN DNC", default_port="19000/tcp (TNC 640: 19003 + 19010–19015)", note="Proprietario Heidenhain", source="CYBUS_HH"),
 dict(protocol="Haas MDC (Q-commands)", default_port="Setting 143 (tipico 5051)", note="Testo ASCII su TCP", source="CHATTER_HAAS"),
 dict(protocol="S7comm", default_port="102/tcp", note="PLC Siemens integrato", source=""),
 dict(protocol="Modbus TCP", default_port="502/tcp", note="Raramente nativo sui CNC: tipicamente via PLC/gateway della macchina (dedotto)", source=""),
 dict(protocol="SMB/CIFS", default_port="445/tcp", note="Condivisione programmi", source=""),
 dict(protocol="MQTT", default_port="1883/tcp, 8883 con TLS", note="Via gateway (es. NUM IIoTgateway)", source="NUM_I40"),
]

CONF = {"A": "Verificato su documentazione ufficiale del costruttore",
        "B": "Verificato su fonti terze concordanti (integratori/community)",
        "C": "Dedotto / conoscenza di settore, non verificato in questa ricerca",
        "D": "Non reperibile pubblicamente: chiedere al costruttore/rivenditore"}

def src_urls(ids): return [SRC[i][0] for i in ids]

db = {
  "schema_version": "1.0",
  "generated": "2026-12-10",
  "confidence_legend": CONF,
  "sources": {k: {"url": v[0], "type": v[1]} for k, v in SRC.items()},
  "protocols": PROTOCOLS,
  "controls": [dict(c, interfaces=[{k: v for k, v in i.items() if k != "control_id"} for i in I if i["control_id"] == c["id"]]) for c in CONTROLS],
}
with open(f"{OUT}/cnc_controls_db.json", "w", encoding="utf-8") as f:
    json.dump(db, f, ensure_ascii=False, indent=2)

cmap = {c["id"]: c for c in CONTROLS}
cols = ["vendor", "family", "models", "diffusione_it", "protocol", "transport", "default_port", "port_configurable", "direction",
        "option_required", "option_code", "min_version", "auth", "security", "max_clients", "access", "sdk_client",
        "wizard_probe", "notes", "confidence", "sources"]
rows = []
for i in I:
    c = cmap[i["control_id"]]
    r = {**{k: c[k] for k in ["vendor", "family", "models", "diffusione_it"]}, **i}
    r["sources"] = " | ".join(src_urls(i["sources"]))
    rows.append(r)
with open(f"{OUT}/cnc_controls_db.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["control_id"] + cols, extrasaction="ignore", delimiter=";")
    w.writeheader(); w.writerows(rows)

wb = Workbook()
ws = wb.active; ws.title = "Interfacce"
hdr = ["Costruttore", "Famiglia", "Modelli", "Diffusione IT", "Protocollo", "Trasporto", "Porta default", "Porta configurabile", "Direzione",
       "Opzione/licenza necessaria", "Codice opzione", "Versioni minime", "Autenticazione", "Sicurezza/TLS", "Max client", "Accesso",
       "SDK/client", "Test del wizard", "Note", "Affidabilità", "Fonti"]
ws.append(hdr)
fill = {"A": "C6EFCE", "B": "DDEBF7", "C": "FFEB9C", "D": "F8CBAD"}
for r in rows:
    ws.append([r[k] for k in cols])
    ws.cell(ws.max_row, 20).fill = PatternFill("solid", fgColor=fill[r["confidence"]])
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E78")
widths = [14, 26, 34, 18, 30, 22, 22, 22, 12, 40, 26, 34, 34, 40, 22, 30, 30, 34, 44, 11, 50]
for n, wd in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(n)].width = wd
for row in ws.iter_rows(min_row=2):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
ws.freeze_panes = "F2"; ws.auto_filter.ref = ws.dimensions

ws2 = wb.create_sheet("Controlli")
ws2.append(["ID", "Costruttore", "Famiglia", "Modelli", "Diffusione IT", "Note diffusione", "Fonti"])
for c in CONTROLS:
    ws2.append([c["id"], c["vendor"], c["family"], c["models"], c["diffusione_it"], c["note_diffusione"], " | ".join(src_urls(c["sources_diffusione"]))])
ws3 = wb.create_sheet("Protocolli")
ws3.append(["Protocollo", "Porta default", "Note", "Fonte"])
for p in PROTOCOLS: ws3.append([p["protocol"], p["default_port"], p["note"], SRC[p["source"]][0] if p["source"] else ""])
ws4 = wb.create_sheet("Legenda e fonti")
ws4.append(["Codice", "Significato"])
for k, v in CONF.items(): ws4.append([k, v])
ws4.append([]); ws4.append(["ID fonte", "URL", "Tipo"])
for k, v in SRC.items(): ws4.append([k, v[0], v[1]])
for s in (ws2, ws3, ws4):
    for c in s[1]: c.font = Font(bold=True)
    for col in range(1, s.max_column + 1): s.column_dimensions[get_column_letter(col)].width = 40
wb.save(f"{OUT}/cnc_controls_db.xlsx")
print(len(CONTROLS), "controlli,", len(I), "interfacce")
