#!/usr/bin/env python3
"""Accesso al piano di implementazione per l'agente pm-orchestratore.

Legge e aggiorna il piano (foglio "Task" e "Registro SAL") toccando SOLO le
colonne operative: Responsabile, Stato, % avanzamento, Inizio effettivo,
Fine effettiva, Note. Stime, formule, dipendenze e altri fogli non vengono
mai modificati.

Due backend:
  --gsheet ID   Google Sheet (consigliato). Richiede `pip install gspread` e
                una service account con accesso Editor al foglio; il percorso
                della chiave JSON va in GOOGLE_APPLICATION_CREDENTIALS.
  --xlsx PATH   File Excel locale (copia di lavoro / prove offline).
                Richiede `pip install openpyxl`.
Il backend si può anche impostare con le variabili PIANO_GSHEET_ID o
PIANO_XLSX, così i comandi restano brevi.

Comandi:
  stato                      indicatori come nel foglio Monitoraggio
  pronte [--agente NOME]     task avviabili (dipendenze completate), in ordine
  task T-xxx                 dettaglio completo di una task (JSON)
  elenco [--stato S] [--agente NOME]
  aggiorna T-xxx [--responsabile R] [--stato S] [--perc 0-100]
                 [--inizio-eff oggi|AAAA-MM-GG] [--fine-eff oggi|AAAA-MM-GG]
                 [--nota TESTO] [--nota-append TESTO]
                 [--verificato-da AGENTE] [--conferma-umana "NOME, data"]
                 Regole: "Completata" richiede --verificato-da (un agente
                 diverso dal responsabile) e, per le task che richiedono
                 un'azione umana in assegnazioni.csv, --conferma-umana.
                 "In corso" richiede tutte le dipendenze completate.
  assegna-responsabili FILE.csv [--sovrascrivi]
                             compila Responsabile da assegnazioni.csv
                             (di default solo le celle vuote)
  sal --decisioni TESTO --prossimi TESTO [--redatto-da NOME]
                             aggiunge una riga al Registro SAL
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys

STATI = ["Da iniziare", "In corso", "Bloccata", "In revisione", "Completata"]
PRIO = {"Must": 0, "Should": 1, "Could": 2}
SCRIVIBILI = {
    "responsabile": "Responsabile",
    "stato": "Stato",
    "perc": "% avanzamento",
    "inizio_eff": "Inizio effettivo",
    "fine_eff": "Fine effettiva",
    "nota": "Note",
}


# ---------------------------------------------------------------- backend
class XlsxBackend:
    def __init__(self, path):
        import openpyxl
        self.path = path
        self.wb = openpyxl.load_workbook(path)
        self.ws = self.wb["Task"]
        self.header = [c.value for c in self.ws[1]]

    def righe(self):
        out = []
        for i, row in enumerate(self.ws.iter_rows(min_row=2, values_only=True), start=2):
            if row[0]:
                d = dict(zip(self.header, row))
                d["_riga"] = i
                # le formule non sono calcolate nel file locale
                for k, v in list(d.items()):
                    if isinstance(v, str) and v.startswith("="):
                        d[k] = None
                out.append(d)
        return out

    def scrivi(self, riga, colonna, valore):
        self.ws.cell(row=riga, column=self.header.index(colonna) + 1, value=valore)

    def sal_righe(self):
        return [list(r) for r in self.wb["Registro SAL"].iter_rows(values_only=True)]

    def sal_scrivi_riga(self, n, valori):
        ws = self.wb["Registro SAL"]
        for j, v in enumerate(valori, start=1):
            ws.cell(row=n, column=j, value=v)

    def salva(self):
        self.wb.save(self.path)


class GSheetBackend:
    def __init__(self, sheet_id):
        import gspread
        cred = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
        gc = gspread.service_account(filename=cred) if cred else gspread.service_account()
        self.sh = gc.open_by_key(sheet_id)
        self.ws = self.sh.worksheet("Task")
        self.header = self.ws.row_values(1)
        self._pending = []

    def righe(self):
        vals = self.ws.get_all_values(value_render_option="UNFORMATTED_VALUE",
                                      date_time_render_option="FORMATTED_STRING")
        out = []
        for i, row in enumerate(vals[1:], start=2):
            if row and row[0]:
                row = row + [""] * (len(self.header) - len(row))
                d = {h: (v if v != "" else None) for h, v in zip(self.header, row)}
                d["_riga"] = i
                out.append(d)
        return out

    def scrivi(self, riga, colonna, valore):
        import gspread.utils as u
        a1 = u.rowcol_to_a1(riga, self.header.index(colonna) + 1)
        if isinstance(valore, (dt.date, dt.datetime)):
            valore = valore.strftime("%Y-%m-%d")
        self._pending.append({"range": f"Task!{a1}", "values": [[valore if valore is not None else ""]]})

    def sal_righe(self):
        return self.sh.worksheet("Registro SAL").get_all_values()

    def sal_scrivi_riga(self, n, valori):
        vals = [v.strftime("%Y-%m-%d") if isinstance(v, (dt.date, dt.datetime)) else ("" if v is None else v)
                for v in valori]
        self._pending.append({"range": f"'Registro SAL'!A{n}", "values": [vals]})

    def salva(self):
        if self._pending:
            self.sh.values_batch_update({"valueInputOption": "USER_ENTERED", "data": self._pending})
            self._pending = []


def apri(args=None):
    gs = getattr(args, "gsheet", None) or os.environ.get("PIANO_GSHEET_ID")
    xl = getattr(args, "xlsx", None) or os.environ.get("PIANO_XLSX")
    if gs:
        return GSheetBackend(gs)
    if xl:
        return XlsxBackend(xl)
    sys.exit("Indicare --gsheet ID oppure --xlsx PATH (o PIANO_GSHEET_ID / PIANO_XLSX).")


# ---------------------------------------------------------------- logica
def assegnazioni():
    """Legge assegnazioni.csv (PIANO_ASSEGNAZIONI, poi .claude/agents/, poi accanto allo script)."""
    cand = [os.environ.get("PIANO_ASSEGNAZIONI"),
            os.path.join(os.environ.get("CLAUDE_PROJECT_DIR", "."), ".claude", "agents", "assegnazioni.csv"),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assegnazioni.csv")]
    for c in cand:
        if c and os.path.exists(c):
            with open(c, newline="", encoding="utf-8") as f:
                out = {}
                for r in csv.DictReader(f):
                    r["supporto"] = [x.strip() for x in (r.get("Agenti di supporto") or "").split(",") if x.strip()]
                    out[r["ID"]] = r
                return out
    return {}


def dipendenze(t):
    d = t.get("Dipendenze") or ""
    return [x.strip() for x in str(d).split(",") if x.strip().startswith("T-")]


def perc(t):
    try:
        return float(t.get("% avanzamento") or 0)
    except ValueError:
        return 0.0


def parse_data(s):
    if s in (None, ""):
        return None
    if s == "oggi":
        return dt.date.today()
    if isinstance(s, (dt.date, dt.datetime)):
        return s
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return dt.datetime.strptime(str(s), fmt).date()
        except ValueError:
            pass
    return None


def ordina(ts):
    def chiave(t):
        return (PRIO.get(t.get("Priorità"), 9), str(parse_data(t.get("Inizio pianificato")) or "9999"), t["ID"])
    return sorted(ts, key=chiave)


def pronte(ts, agente=None):
    stato = {t["ID"]: t.get("Stato") for t in ts}
    out = [t for t in ts if t.get("Stato") == "Da iniziare"
           and all(stato.get(d) == "Completata" for d in dipendenze(t))]
    if agente:
        out = [t for t in out if t.get("Responsabile") == agente]
    return ordina(out)


def indicatori(ts):
    oggi = dt.date.today()
    stime = [float(t.get("Stima (gg-persona)") or 0) for t in ts]
    tot = sum(stime)
    av = sum(s * perc(t) for s, t in zip(stime, ts)) / tot if tot else 0
    ritardo = 0
    for t in ts:
        fp = parse_data(t.get("Fine pianificata"))
        if fp and t.get("Stato") != "Completata" and oggi > (fp.date() if isinstance(fp, dt.datetime) else fp):
            ritardo += 1
    per_fase = {}
    for s, t in zip(stime, ts):
        f = per_fase.setdefault(t.get("Fase"), [0, 0])
        f[0] += s
        f[1] += s * perc(t)
    return {
        "avanzamento_complessivo": round(av, 4),
        "task_totali": len(ts),
        "task_completate": sum(t.get("Stato") == "Completata" for t in ts),
        "task_in_ritardo": ritardo,
        "task_bloccate": sum(t.get("Stato") == "Bloccata" for t in ts),
        "task_in_revisione": sum(t.get("Stato") == "In revisione" for t in ts),
        "task_in_corso": sum(t.get("Stato") == "In corso" for t in ts),
        "avanzamento_per_fase": {k: round(v[1] / v[0], 4) if v[0] else 0 for k, v in per_fase.items()},
    }


def breve(t):
    return {k: t.get(k) for k in ("ID", "Fase", "Titolo", "Priorità", "Responsabile", "Stato",
                                  "% avanzamento", "Dipendenze", "Inizio pianificato", "Fine pianificata")}


def trova(ts, tid):
    for t in ts:
        if t["ID"] == tid:
            return t
    sys.exit(f"Task {tid} non trovata")


def stampa(o):
    print(json.dumps(o, ensure_ascii=False, indent=2, default=str))


# ---------------------------------------------------------------- comandi
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--gsheet")
    p.add_argument("--xlsx")
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("stato")
    a = sp.add_parser("pronte"); a.add_argument("--agente")
    a = sp.add_parser("task"); a.add_argument("id")
    a = sp.add_parser("elenco"); a.add_argument("--stato"); a.add_argument("--agente")
    a = sp.add_parser("aggiorna"); a.add_argument("id")
    a.add_argument("--responsabile"); a.add_argument("--stato", choices=STATI)
    a.add_argument("--perc", type=float, help="0-100")
    a.add_argument("--inizio-eff"); a.add_argument("--fine-eff")
    a.add_argument("--nota"); a.add_argument("--nota-append")
    a.add_argument("--verificato-da"); a.add_argument("--conferma-umana")
    a = sp.add_parser("assegna-responsabili"); a.add_argument("csv"); a.add_argument("--sovrascrivi", action="store_true")
    a = sp.add_parser("sal"); a.add_argument("--decisioni", required=True); a.add_argument("--prossimi", required=True)
    a.add_argument("--redatto-da", default="pm-orchestratore")
    args = p.parse_args()

    b = apri(args)
    ts = b.righe()

    if args.cmd == "stato":
        stampa(indicatori(ts))
    elif args.cmd == "pronte":
        stampa([breve(t) for t in pronte(ts, args.agente)])
    elif args.cmd == "task":
        t = dict(trova(ts, args.id)); t.pop("_riga", None); stampa(t)
    elif args.cmd == "elenco":
        out = ts
        if args.stato:
            out = [t for t in out if t.get("Stato") == args.stato]
        if args.agente:
            out = [t for t in out if t.get("Responsabile") == args.agente]
        stampa([breve(t) for t in out])
    elif args.cmd == "aggiorna":
        t = trova(ts, args.id)
        r = t["_riga"]
        mod = {}
        if args.stato == "In corso" and any(
                trova(ts, d).get("Stato") != "Completata" for d in dipendenze(t)):
            sys.exit(f"{args.id}: dipendenze non completate ({', '.join(dipendenze(t))}). Non avvio la task.")
        if args.stato == "Completata":
            resp = args.responsabile or t.get("Responsabile")
            if not args.verificato_da:
                sys.exit(f"{args.id}: per 'Completata' serve --verificato-da (verifica indipendente).")
            if args.verificato_da == resp:
                sys.exit(f"{args.id}: il verificatore non può essere il responsabile ({resp}).")
            umana = (assegnazioni().get(args.id) or {}).get("Richiede azione umana")
            if umana and not args.conferma_umana:
                sys.exit(f"{args.id}: richiede un'azione umana ({umana}). "
                         "Usa 'In revisione' finché Davide non conferma, poi --conferma-umana \"Nome, data\".")
            extra = f"Verificata da {args.verificato_da}"
            if args.conferma_umana:
                extra += f"; confermata da {args.conferma_umana}"
            args.nota_append = (args.nota_append + ". " if args.nota_append else "") + extra
        if args.responsabile is not None:
            mod["Responsabile"] = args.responsabile
        if args.stato:
            mod["Stato"] = args.stato
        if args.perc is not None:
            if not 0 <= args.perc <= 100:
                sys.exit("--perc deve essere tra 0 e 100")
            mod["% avanzamento"] = round(args.perc / 100, 4)
        if args.stato == "Completata" and args.perc is None:
            mod["% avanzamento"] = 1
        for arg, col in (("inizio_eff", "Inizio effettivo"), ("fine_eff", "Fine effettiva")):
            v = getattr(args, arg)
            if v:
                d = parse_data(v)
                if not d:
                    sys.exit(f"Data non valida: {v}")
                mod[col] = d
        if args.nota is not None:
            mod["Note"] = args.nota
        if args.nota_append:
            prec = t.get("Note") or ""
            mod["Note"] = (prec + "\n" if prec else "") + f"[{dt.date.today():%d/%m}] {args.nota_append}"
        for col, v in mod.items():
            assert col in SCRIVIBILI.values()
            b.scrivi(r, col, v)
        b.salva()
        stampa({"aggiornata": args.id, "modifiche": mod})
    elif args.cmd == "assegna-responsabili":
        with open(args.csv, newline="", encoding="utf-8") as f:
            mappa = {row["ID"]: row["Agente responsabile"] for row in csv.DictReader(f)}
        fatte, saltate = [], []
        for t in ts:
            ag = mappa.get(t["ID"])
            if not ag:
                continue
            if t.get("Responsabile") and not args.sovrascrivi:
                saltate.append(t["ID"])
                continue
            b.scrivi(t["_riga"], "Responsabile", ag)
            fatte.append(t["ID"])
        b.salva()
        stampa({"compilate": len(fatte), "lasciate_invariate": saltate})
    elif args.cmd == "sal":
        ind = indicatori(ts)
        righe = b.sal_righe()
        # la prima riga con colonna A vuota o con un testo che non è una data
        n = len(righe) + 1
        nota = None
        for i, rr in enumerate(righe[1:], start=2):
            a0 = rr[0] if rr else None
            if a0 in (None, ""):
                n = i
                break
            if isinstance(a0, str) and not parse_data(a0):
                n, nota = i, list(rr)
                break
        valori = [dt.date.today(), ind["avanzamento_complessivo"], ind["task_completate"],
                  ind["task_in_ritardo"], ind["task_bloccate"], args.decisioni, args.prossimi, args.redatto_da]
        b.sal_scrivi_riga(n, valori)
        if nota:  # sposta la riga di istruzioni sotto la nuova riga
            b.sal_scrivi_riga(n + 1, nota)
        b.salva()
        stampa({"riga_sal": n, "valori": valori})


if __name__ == "__main__":
    main()
