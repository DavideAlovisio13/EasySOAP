# Database dei controlli CNC

Catalogo di riferimento dei controlli CNC più diffusi in Italia (14 famiglie di controllo, 9 protocolli) con le interfacce di connessione di ciascuno: protocollo, trasporto, porta predefinita, opzioni software richieste, autenticazione, sicurezza, livello di confidenza e fonti. Serve al wizard per scegliere quali protocolli e porte provare (scoperta mirata) e agli agenti per collegare i profili macchina alle famiglie di controllo.

| File | Uso |
| --- | --- |
| `cnc_controls_db.json` | Formato principale, letto da wizard e agenti (`schema_version`, `sources`, `protocols`, `controls`) |
| `cnc_controls_db.csv` | Una riga per interfaccia, separatore `;`, UTF-8 con BOM (si apre direttamente in Excel) |
| `cnc_controls_db.xlsx` | Versione consultabile con formattazione |
| `build_db.py` | Script che genera i tre file sopra: i dati sono definiti nello script |

## Rigenerare i file

```bash
pip install openpyxl
python data/build_db.py data
```

Si modifica `build_db.py`, poi si rigenera: non modificare a mano JSON, CSV e XLSX, altrimenti alla prossima generazione le modifiche vanno perse.

## Livelli di confidenza

| Livello | Significato |
| --- | --- |
| A | Verificato su documentazione ufficiale del costruttore |
| B | Verificato su fonti terze concordanti (integratori/community) |
| C | Dedotto / conoscenza di settore, non verificato |
| D | Non reperibile pubblicamente: chiedere al costruttore/rivenditore |
