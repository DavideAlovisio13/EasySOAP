# T-005 – Diagramma zone e conduit (modello di riferimento)

Modello di **riferimento**, non di un singolo stabilimento (decisione di Davide del 10/12/2026): una **cella tipo** che si ripete per ogni cella del sito. Elenco completo di zone e conduit in [zone.csv](zone.csv) e [conduit.csv](conduit.csv). Le porte per protocollo sono in [regole-protocollo.csv](regole-protocollo.csv).

## 1. Vista d'insieme

```mermaid
flowchart TB
  subgraph ENT["Z-ENT · Rete uffici (fuori dal SuC, non fidata)"]
    CONS["Console IT/OT<br/>SSO + MFA"]
    SIEM["SIEM aziendale"]
  end

  subgraph DMZ["Z-DMZ · DMZ industriale, servizi applicativi · SL-T 2"]
    CAT["Catalogo<br/>CNC, profili, politiche"]
    RA["Front-end EST (RA)"]
    UPD["Aggiornamenti e profili firmati"]
    OCSP["OCSP / CRL"]
    LOG["Collettore syslog TLS"]
    NTP["NTP / NTS"]
    JMP["Jump host di gestione<br/>MFA, sessioni registrate"]
  end

  subgraph TRUST["Z-TRUST · Servizi fiduciari · SL-T 3 su FR1-FR4 (proposta D-1)"]
    ICA["CA intermedia dispositivi<br/>chiave in HSM"]
    VAULT["Vault credenziali"]
  end

  subgraph ROOT["Z-ROOT · CA radice offline · nessuna rete"]
    RCA["CA radice<br/>cassaforte, doppio controllo"]
  end

  subgraph OPS["Z-OPS · Operazioni di sito L3 (nel SuC solo nel posizionamento B)"]
    SWB["Software intermedio SOAP<br/>posizionamento B (MES / DNC)"]
  end

  subgraph CELLA["Cella tipo n (si ripete per ogni cella)"]
    subgraph POST["Z-POST · Postazioni di reparto · SL-T 2"]
      PC["PC operatore<br/>wizard · agente · plugin<br/>API locale solo loopback · chiave nel TPM"]
    end
    subgraph GWZ["Z-GW · Gateway di cella · SL-T 2, SL-C >= 2"]
      GW["Gateway<br/>firewall deny by default · termina TLS<br/>driver proprietari · broker MQTT locale"]
    end
    subgraph MAC["Z-MAC · Zona macchina · SL-T 2 con contromisure compensative · SENSIBILE per default"]
      CNC["CNC<br/>OPC UA · FOCAS2 · DNC/LSV2 · S7<br/>Q-commands · SMB · MTConnect"]
      SWA["Software intermedio SOAP<br/>posizionamento A (PC di bordo / IPC)"]
      ADP["Adapter MTConnect / IIoTgateway<br/>su PC di bordo"]
      SER["Convertitore seriale-Ethernet"]
      PLC["PLC ausiliari Modbus"]
      SWA --- CNC
      ADP --- CNC
      SER -. "RS-232" .- CNC
    end
  end

  subgraph SAF["Z-SAF · Funzioni safety · nessun conduit dal prodotto"]
    FPLC["Safety PLC / F-CPU"]
  end

  CONS -- "C7 · HTTPS + MFA" --> CAT
  LOG -- "C7 · syslog TLS" --> SIEM
  RA -- "C8 · mTLS" --> ICA
  CAT -- "C8 · mTLS" --> VAULT
  RCA -. "C9 · supporto rimovibile, cerimonia" .-> ICA

  PC -- "C1 · HTTPS mTLS 443<br/>syslog TLS 6514 · NTP/NTS" --> DMZ
  GW -- "C5 · HTTPS mTLS 443<br/>syslog TLS · NTP/NTS" --> DMZ
  JMP -- "C6 · SSH/HTTPS gestione" --> GW
  PC -- "C2 · TLS 1.2+ mTLS" --> GW
  GW -- "C3 · protocolli nativi del profilo<br/>allowlist IP:porta, limiti di frequenza" --> MAC
  PC -. "C4 · opzionale: solo HTTPS+mTLS<br/>o OPC UA SignAndEncrypt" .-> CNC
  PC -. "C10 · solo posizionamento B:<br/>HTTPS + mTLS, mai HTTP" .-> SWB
  SWB -. "C11 · preesistente, a carico del sito" .-> CNC
```

Legenda: linee piene = conduit sempre presenti; linee tratteggiate = conduit condizionali (C4 per profilo, C9 manuale, C10/C11 solo nel posizionamento B). Non esiste alcun conduit tra Z-ENT e le zone di cella, tra Z-POST e Z-SAF, né tra celle diverse. Le zone **Z-TEMP** (dispositivi temporanei) e **Z-EXT** (accesso remoto esterno) e i conduit **C12** e **C13** non sono disegnati perché non sono permanenti: C12 non esiste come conduit (solo procedura del sito) e C13 è fuori ambito v1 (da censire, rischio R-12); sono definiti in [zone.csv](zone.csv) e [conduit.csv](conduit.csv).

## 2. Dove sta il software intermedio SOAP

Decisione di Davide: SOAP è esposto da un **software intermedio**, modellato come componente di zona. Due posizionamenti ammessi, da scegliere per sito quando si conosce il prodotto (T-002, domanda a Davide).

```mermaid
flowchart LR
  subgraph A["Posizionamento A · software intermedio nella zona macchina (preferito)"]
    direction LR
    PCa["PC operatore<br/>Z-POST"] -- "C2 · TLS mTLS" --> GWa["Gateway<br/>Z-GW"]
    GWa -- "C3 · HTTPS (inoltro o ri-terminazione)<br/>oppure HTTP solo dentro la cella" --> SWa["Software intermedio<br/>Z-MAC"]
    PCa -. "C4 · solo se HTTPS + mTLS" .-> SWa
    SWa -- "protocollo proprietario<br/>dentro Z-MAC" --> CNCa["CNC<br/>Z-MAC"]
  end
  subgraph B["Posizionamento B · software intermedio in Z-OPS (MES/DNC di sito)"]
    direction LR
    PCb["PC operatore<br/>Z-POST"] -- "C10 · solo HTTPS + mTLS<br/>(o TLS + WS-Security X.509)" --> SWb["Software intermedio<br/>Z-OPS"]
    SWb -- "C11 · conduit del sito<br/>censito e filtrato dal sito" --> CNCb["CNC<br/>Z-MAC"]
  end
```

Regole:

- **A**: il software intermedio è un asset della Z-MAC (anche se è un PC Windows) e va censito (colonna `pc_bordo_macchina` di T-003). HTTP in chiaro è ammesso **solo** su C3, con il gateway che cifra la tratta verso il PC.
- **B**: il conduit C10 esce dalla cella, quindi **HTTP in chiaro è vietato senza eccezioni**. Se il prodotto non supporta TLS, si torna ad A oppure il sito mette un reverse proxy TLS nella Z-OPS (decisione di sito, da rivalutare).
- In entrambi i casi l'impronta del WSDL è legata alla versione del software intermedio (T-002, conclusione 2).

## 3. Celle multiple

```mermaid
flowchart LR
  PC1["PC reparto<br/>Z-POST"] -- "C2" --> GW1["Gateway cella 1"]
  PC1 -- "C2 (se assegnato nel catalogo)" --> GW2["Gateway cella 2"]
  GW1 -- "C3" --> M1["Z-MAC cella 1"]
  GW2 -- "C3" --> M2["Z-MAC cella 2"]
  M1 -. "VIETATO: nessun conduit" .- M2
  GW1 -. "VIETATO: nessun conduit" .- M2
```

Un PC può servire più celle se il catalogo lo assegna (autorizzazione legata al certificato), ma ogni gateway raggiunge solo la propria zona macchina e le zone macchina non comunicano tra loro.
