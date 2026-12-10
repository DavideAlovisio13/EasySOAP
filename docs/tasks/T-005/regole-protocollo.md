# T-005 – Regole per protocollo e conduit ammessi

Tabella completa e leggibile da programma: [regole-protocollo.csv](regole-protocollo.csv) (colonna `regex_db` per il collegamento al database, prima regola che corrisponde). La copertura di tutte le interfacce di `data/cnc_controls_db.json` si verifica con:

```
python3 -I /home/user/easysoap/docs/tasks/T-005/strumenti/verifica_t005.py
```

## 1. Principio

1. **In chiaro resta in cella.** Ogni protocollo senza cifratura e autenticazione (classe C) è ammesso solo su **C3**, tra gateway e zona macchina. Non attraversa mai C1, C2, C5, C10 o un conduit fuori dalla cella.
2. **Sicuro può arrivare al PC.** Solo SOAP su HTTPS con mTLS e OPC UA SignAndEncrypt con policy ammessa (classe S) possono usare il conduit diretto C4 (o C10 nel posizionamento B).
3. **Driver proprietari solo sul gateway**, mai sul PC dell'operatore (specifica, tabella protocolli).
4. **Nessuna documentazione = nessun conduit** (P-DAVER). Vale anche per le interfacce OPC UA di confidenza D (FANUC, Fagor, Mitsubishi, Okuma P500): **nessuna apertura finché l'interfaccia non è verificata** (T-003, conseguenza 7), cioè nessuna regola firewall e nessun profilo, nemmeno su C3.
5. **Nessuna eccezione per l'operatore**: niente "continua comunque" su certificati non validi, nessuna policy debole selezionabile.

## 2. Sintesi

| Protocollo | Classe | Conduit ammessi | Accesso v1 |
| --- | --- | --- | --- |
| SOAP su HTTPS + mTLS / WS-Security X.509 | S | C4, C10, C2+C3 | Lettura |
| SOAP su HTTP | C | Solo C3 (posizionamento A) | Lettura |
| OPC UA SignAndEncrypt (Basic256Sha256, Aes128Sha256RsaOaep, Aes256Sha256RsaPss) | S | C4, C2+C3 | Lettura, file con T-307 |
| OPC UA None / Sign / Basic128Rsa15 / Basic256 | vietato fuori cella | None, Basic128Rsa15, Basic256 vietati ovunque; Sign solo C3 | – |
| OPC UA di confidenza D (FANUC, Fagor, Mitsubishi, Okuma P500) | D | Nessuno: nessuna apertura finché l'interfaccia non è verificata | – |
| MTConnect | C | Solo C3 | Sola lettura |
| MQTT 1883 / 8883 | C / S | Solo dentro la cella verso broker sul gateway | Sola lettura |
| SMB/CIFS (v3 con firma) | C | Solo C3, SMBv1 vietato | Programmi con T-307 |
| S7comm | C | Solo C3, disattivato per default | Sola lettura se approvato |
| FOCAS2, HEIDENHAIN DNC, LSV2, EZSocket, Haas Q, Mazak Fusion | C | Solo C3, driver sul gateway | Lettura (programmi con T-307) |
| Seriale via convertitore | C | Solo C3 verso il convertitore | Programmi con T-307 |
| Modbus TCP | C | Solo C3, codici funzione di sola lettura | Sola lettura |
| Servizi DMZ (catalogo, EST, vault, syslog, NTP, OCSP/CRL) | infrastruttura | C1, C5 | – |
| API locale | infrastruttura | Nessuno (loopback) | – |

"Programmi con T-307" = trasferimento part-program solo con il profilo d'uso che lo consente, approvazione IT/OT e conferma di presenza fisica. Parametri macchina critici e movimenti assi: mai (fuori ambito v1).

## 3. Matrice per famiglia (14 famiglie del database)

| Famiglia | Interfacce e regola | Conduit verso il PC | Sensibile per default (zone-sensibili.md) |
| --- | --- | --- | --- |
| FANUC 0i/30i | FOCAS2 8193 (P-FOCAS), MTConnect 5000 (P-MTC), OPC UA conf. D (nessuna apertura finché l'interfaccia non è verificata), RS-232 (P-SERIALE) | Solo via gateway (C2+C3) | Sì: ZS-3, ZS-4 |
| Siemens 840D sl / 828D | OPC UA 4840 (P-OPCUA classe S), S7 102 (P-S7), SMB 445 (P-SMB) | C4 per OPC UA; S7 e SMB via gateway | Sì se S7 abilitato (ZS-2) |
| Siemens ONE / MC | OPC UA 4840 (P-OPCUA, S dopo verifica conf. B) | C4 dopo verifica | No, salvo ZS-6/7 |
| HEIDENHAIN TNC | OPC UA 4840 (S), DNC 19000/19003 + ritorno 19010–19015 (P-HH-DNC), LSV2 19000 (P-LSV2), seriale | C4 per OPC UA; resto via gateway | Sì se DNC/LSV2 o iTNC 530 (ZS-3, ZS-4) |
| Fagor 8065 | OPC UA conf. D (nessuna apertura finché l'interfaccia non è verificata), MTConnect 5000 (P-MTC), SMB 445 (P-SMB) | Solo via gateway | Sì per OPC UA conf. D (ZS-5) |
| NUM Flexium | OPC UA IIoTgateway (S se None disattivato), MTConnect 5000, MQTT 1883/8883 (P-MQTT) | C4 verso IIoTgateway per OPC UA | No, salvo ZS-6/7 |
| Mitsubishi M8 | MTConnect 5000, EZSocket 683 da verificare (P-EZSOCKET), OPC UA conf. D (nessuna apertura finché l'interfaccia non è verificata) | Solo via gateway | Sì: ZS-4, ZS-5 |
| Haas NGC | Q-commands 5051 (P-HAAS-Q), MTConnect 8082 da verificare, SMB 445, RS-232 (CHC) | Solo via gateway | Sì: ZS-3 (CHC), ZS-4 |
| Mazak | MTConnect 5000, Fusion Client UDP 51001 (P-MAZAK) | Solo via gateway | Sì: ZS-4 |
| Okuma OSP | MTConnect 5000, THINC locale (P-THINC, non usata), OPC UA P500 conf. D (nessuna apertura finché l'interfaccia non è verificata) | Solo via gateway | Sì per conf. D (ZS-5) |
| OSAI | Non documentata (P-DAVER) | Nessuno | Sì: ZS-5 |
| Fidia | OPC UA Machine Monitor, conf. B ma porta e sicurezza non indicate (P-OPCUA classe C finché non verificata) | Solo via gateway (C2+C3), dopo che porta e sicurezza sono note | No per ZS-1…ZS-5 (interfaccia conf. B, il trigger ZS-5 "P-DAVER o confidenza D" non si applica), salvo ZS-6/7 |
| ECS | Non documentata (P-DAVER) | Nessuno | Sì: ZS-5 |
| D.Electron | Non documentata (P-DAVER) | Nessuno | Sì: ZS-5 |

## 4. Software intermedio SOAP

| Caso | Regola |
| --- | --- |
| Supporta HTTPS + mTLS (o TLS + WS-Security X.509) | C4 (posizionamento A) o C10 (posizionamento B), oppure via gateway. Certificato server dalla PKI OT o impronta nel catalogo |
| Supporta solo HTTPS con UsernameToken | Ammesso su C4/C10 con TLS 1.2+, UsernameToken digest dal vault (terza scelta della specifica) |
| Solo HTTP | Solo posizionamento A, solo su C3 dietro il gateway. In posizionamento B: non ammesso |
| TLS con certificato autofirmato non sostituibile | Ammesso solo con impronta registrata nel catalogo e approvata da IT/OT; cambio di impronta = blocco e allarme |
