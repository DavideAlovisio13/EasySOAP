# T-001 – Cadenza SAL, escalation e regole di aggiornamento del piano

Bozza del `pm-orchestratore`, 10/12/2026. Le date seguono la data di inizio progetto del foglio Parametri (**lunedì 11/01/2027, ipotesi da confermare**).

## SAL settimanale

| Voce | Proposta |
| --- | --- |
| Cadenza | Ogni lunedì, 30 minuti |
| Orario | 09:30–10:00 (da confermare con Produzione per evitare il cambio turno) |
| Partecipanti fissi | Davide, PM (rapporto preparato prima), referente OT |
| Partecipanti a chiamata | IT, Sicurezza, Produzione, Manutenzione quando ci sono loro task in revisione o azioni umane in scadenza |
| Fonte | Foglio "Monitoraggio" del piano, Registro SAL, rapporti degli agenti |
| Uscita | Una riga nel Registro SAL (valori di Monitoraggio, decisioni prese, prossimi passi) |

### Calendario fase 0 (date pianificate dal kick-off)

| Data | Evento |
| --- | --- |
| lun 11/01/2027 | Kick-off (T-001): approvazione RACI e calendario |
| lun 18/01/2027 | SAL 1 |
| lun 25/01/2027 | SAL 2 |
| lun 01/02/2027 | SAL 3 |
| lun 08/02/2027 | SAL 4 |
| … | ogni lunedì fino al Gate G1 (T-015) |

Lunedì festivi nel 2027: **29/03** (Lunedì dell'Angelo) → SAL martedì 30/03; **01/11** (Ognissanti) → SAL martedì 02/11; **09/08** (chiusura estiva, ipotesi) → SAL al rientro. Le festività ufficiali restano quelle del foglio Parametri.

Le date dei gate restano quelle calcolate dal foglio (Milestone). Il PM segnala nel SAL ogni scostamento.

### Agenda tipo del SAL (30 minuti)

1. Indicatori (5 min): avanzamento, completate, in ritardo, bloccate.
2. Task in revisione che aspettano una persona (10 min): chi deve fare cosa ed entro quando.
3. Bloccate e rischi nuovi (10 min): il PM propone, Davide decide.
4. Prossimo giro (5 min): task pronte e agenti assegnati.

## Canale di escalation

| Livello | Quando | Chi | Tempo di risposta atteso |
| --- | --- | --- | --- |
| 1 | Criterio non soddisfatto, dubbio tecnico tra agenti | PM, con proposta di `architetto-software` (tecnica) o `specialista-sicurezza-ot` (sicurezza) | entro il giro successivo |
| 2 | Task bloccata dopo 2 rilavorazioni, input esterno mancante, azione umana in ritardo di oltre 5 giorni lavorativi | PM → Davide, con causa e azione per sbloccare | entro 2 giorni lavorativi |
| 3 | Decisione che cambia ambito, date, gate o rischi accettati; problema di sicurezza su macchine o rete | Davide → referenti IT/OT e Sicurezza (riunione straordinaria) | entro 1 giorno lavorativo |

Un incidente di sicurezza reale (macchina o rete) non passa dal progetto: segue la procedura aziendale di IT/OT.

Canale scritto: il thread di progetto in Claude per il lavoro degli agenti; e-mail del referente per le richieste a IT, OT, Produzione e Manutenzione (da confermare al kick-off).

## Regole di aggiornamento del piano

1. Il piano (Google Sheet) è la fonte di verità per stato e avanzamento.
2. Il PM aggiorna **solo** Responsabile, Stato, % avanzamento, Inizio effettivo, Fine effettiva, Note e le nuove righe del Registro SAL, usando `tools/piano.py`. Se lo script non può scrivere (service account non configurata), il PM indica a Davide le celle esatte e Davide le compila a mano.
3. Stime, persone, dipendenze, date pianificate, milestone, rischi e parametri li cambia solo Davide.
4. Stati: `Da iniziare` → `In corso` (solo con dipendenze completate) → `In revisione` → `Completata`. `Bloccata` con causa e azione per sbloccare nella nota.
5. `Completata` richiede la verifica di un agente diverso dal responsabile; per le 20 task con azione umana serve anche la conferma di Davide ("Davide, data") nella nota. Decisione del 10/12/2026: i messaggi di Davide valgono come approvazione umana, anche dove il piano cita IT/OT o Produzione. L'approvazione non sostituisce i dati reali (risposte, WSDL, censimento, prove in cella), che vanno comunque forniti.
6. La % resta al massimo 90 finché la verifica non è chiusa.
7. Ogni nota cita l'evidenza (percorso nel repository o link alla PR).
8. Il Registro SAL si aggiorna una volta a settimana copiando i valori, non le formule, del foglio Monitoraggio.
