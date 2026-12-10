# Allegato al kick-off – Questionario sulle domande aperte 1–5

Modulo preparato dal `pm-orchestratore` per raccogliere al kick-off le informazioni che servono a **T-002** (responsabile `architetto-software`). T-002 parte solo quando T-001 è approvata: questo modulo serve a non perdere tempo nel frattempo. Le domande vengono dalla sezione "Domande aperte" della specifica tecnica.

Chi compila: Davide, con Manutenzione e IT. Dove una risposta non è nota, scrivere "non so" e chi può saperlo.

## 1. Il CNC aziendale

| Domanda | Risposta | Fonte (targa, manuale, schermata) |
| --- | --- | --- |
| Marca del controllo (es. FANUC, Siemens, HEIDENHAIN…) | | |
| Modello del controllo | | |
| Versione del software / firmware del controllo | | |
| Costruttore e modello della macchina utensile | | |
| Quanti CNC di questo modello ci sono nel perimetro del progetto? | | |
| Altri modelli di CNC nel perimetro (marca, modello, quantità) | | |

## 2. Il servizio SOAP

| Domanda | Risposta |
| --- | --- |
| Chi fornisce il servizio SOAP: il costruttore del CNC, il costruttore della macchina o un software intermedio (es. MES, PC di bordo)? | |
| Nome e versione del prodotto che espone il servizio | |
| Esiste un WSDL? Se sì, allegarlo (file o indirizzo) | |
| Esiste una documentazione delle operazioni? Allegarla | |
| Contatto tecnico del fornitore del servizio | |

## 3. Sicurezza del servizio SOAP

Barrare ciò che è supportato (anche "non so").

| Funzione | Sì | No | Non so | Note |
| --- | --- | --- | --- | --- |
| HTTP in chiaro | ☐ | ☐ | ☐ | |
| HTTPS (TLS) – quale versione? | ☐ | ☐ | ☐ | |
| Certificato client (mTLS) | ☐ | ☐ | ☐ | |
| WS-Security (utente/password, firma, cifratura) | ☐ | ☐ | ☐ | |
| Utenti e password del servizio: chi li gestisce oggi? | | | | |

## 4. Operazioni necessarie

| Operazione | Serve nella v1? | Chi la usa e perché |
| --- | --- | --- |
| Lettura stato macchina | ☐ | |
| Lettura allarmi | ☐ | |
| Contapezzi | ☐ | |
| Lettura parametri | ☐ | |
| Invio programma al CNC (download) | ☐ | |
| Ricezione programma dal CNC (upload) | ☐ | |
| Altro | ☐ | |

## 5. PC degli operatori

| Domanda | Risposta |
| --- | --- |
| Versione di Windows (es. 10 IoT LTSC, 11 Pro) | |
| TPM 2.0 presente e attivo? | |
| PC nel dominio aziendale? Gestione centralizzata (GPO, Intune, altro MDM)? | |
| Quanti PC operatore nel reparto pilota? | |
| Chi installa il software sui PC oggi? | |

## Consegna

Il modulo compilato e gli allegati (WSDL, manuali) vanno consegnati al PM, che li passa all'`architetto-software` all'avvio di T-002. **Non inviare password o credenziali** in questo modulo: basta indicare chi le gestisce.
