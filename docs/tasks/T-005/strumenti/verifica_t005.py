#!/usr/bin/env python3
"""Coherence checks for the T-005 deliverables (zones, conduits, protocol rules, risks).

Read-only: reads data/cnc_controls_db.json and the CSV/Markdown files of docs/tasks/T-005
(zone.csv, conduit.csv, regole-protocollo.csv, registro-rischi.csv, diagramma-zone-conduit.md,
README.md).
Exit code 0 if every check passes, 1 otherwise.
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = HERE.parent
REPO = TASK.parents[2]
DB = REPO / "data" / "cnc_controls_db.json"

errors = []


def load(name):
    with open(TASK / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


zones = load("zone.csv")
conduits = load("conduit.csv")
rules = load("regole-protocollo.csv")
risks = load("registro-rischi.csv")

zone_ids = {z["id_zona"] for z in zones}

# 1. Every conduit references known zones.
for c in conduits:
    for side in ("da_zona", "a_zona"):
        for zid in re.split(r"\s+o\s+", c[side]):
            if zid not in zone_ids:
                errors.append(f"conduit {c['id_conduit']}: zona sconosciuta {zid!r}")

# 2. Every zone inside the SuC has a full SL-T vector.
for z in zones:
    if z["nel_suc"] == "si":
        for fr in range(1, 8):
            v = z[f"sl_t_fr{fr}"]
            if v not in {"1", "2", "3", "4", "n.a."}:
                errors.append(f"zona {z['id_zona']}: SL-T FR{fr} non valido {v!r}")

# 3. Every interface of the CNC database matches a protocol rule (first match wins).
db = json.loads(DB.read_text(encoding="utf-8"))
patterns = [(r["id_regola"], re.compile(r["regex_db"])) for r in rules if r["regex_db"]]
coverage = {}
for ctrl in db["controls"]:
    for itf in ctrl["interfaces"]:
        key = f"{itf['protocol']}|{itf['transport']}"
        rid = next((i for i, p in patterns if p.search(key)), None)
        if rid is None:
            errors.append(f"{ctrl['id']}: interfaccia senza regola: {key!r}")
        coverage.setdefault(rid, []).append(f"{ctrl['id']}: {itf['protocol']}")

# 4. Every conduit cited by a rule exists.
conduit_ids = {c["id_conduit"] for c in conduits}
for r in rules:
    for cid in re.findall(r"\bC\d+\b", r["conduit_ammessi"]):
        if cid not in conduit_ids:
            errors.append(f"regola {r['id_regola']}: conduit inesistente {cid}")

# 5. Risk scores are consistent and residual risk >= 15 is never left open.
for r in risks:
    i, l, s = int(r["impatto"]), int(r["prob_iniziale"]), int(r["rischio_iniziale"])
    ir, lr, sr = int(r["impatto_res"]), int(r["prob_res"]), int(r["rischio_res"])
    if i * l != s or ir * lr != sr:
        errors.append(f"{r['id']}: prodotto impatto x probabilita errato")
    if sr >= 15:
        errors.append(f"{r['id']}: rischio residuo {sr} non tollerabile")
    expected = "tollerabile" if sr <= 6 else "da accettare"
    if not r["esito"].startswith(expected):
        errors.append(f"{r['id']}: esito {r['esito']!r} incoerente con rischio residuo {sr}")

# 6. Zones and conduits drawn in the diagram match the CSV files.
#    Non-permanent zones/conduits are not drawn and must be declared in the legend.
NOT_DRAWN_ZONES = {"Z-TEMP", "Z-EXT"}
NOT_DRAWN_CONDUITS = {"C12", "C13"}
diagram = (TASK / "diagramma-zone-conduit.md").read_text(encoding="utf-8")
mermaid = "\n".join(re.findall(r"```mermaid\n(.*?)```", diagram, flags=re.S))
outside = re.sub(r"```mermaid\n.*?```", "", diagram, flags=re.S)
drawn_zones = set(re.findall(r"\bZ-[A-Z]+\b", mermaid))
drawn_conduits = set(re.findall(r"\bC\d+\b", mermaid))
for zid in sorted(zone_ids - NOT_DRAWN_ZONES - drawn_zones):
    errors.append(f"diagramma: zona {zid} del CSV non disegnata")
for zid in sorted(drawn_zones - zone_ids):
    errors.append(f"diagramma: zona {zid} disegnata ma assente da zone.csv")
for cid in sorted(conduit_ids - NOT_DRAWN_CONDUITS - drawn_conduits):
    errors.append(f"diagramma: conduit {cid} del CSV non disegnato")
for cid in sorted(drawn_conduits - conduit_ids):
    errors.append(f"diagramma: conduit {cid} disegnato ma assente da conduit.csv")
for item in sorted((NOT_DRAWN_ZONES & drawn_zones) | (NOT_DRAWN_CONDUITS & drawn_conduits)):
    errors.append(f"diagramma: {item} e non permanente ma risulta disegnato")
for item in sorted(NOT_DRAWN_ZONES | NOT_DRAWN_CONDUITS):
    if not re.search(rf"\b{item}\b", outside):
        errors.append(f"diagramma: legenda non dichiara {item} come non disegnato")

# 7. Mandatory fields of the risk register are not empty.
for r in risks:
    for field, value in r.items():
        if field is None or value is None or not value.strip():
            errors.append(f"{r.get('id') or '?'}: campo obbligatorio vuoto {field!r}")

# 8. Conduit SL-T values are valid; mandatory conduits reach at least SL 2.
SLT = re.compile(r"^(?P<sl>[1-4])(\s*\(.+\))?$")
for c in conduits:
    v = c["sl_t"].strip()
    m = SLT.match(v)
    if v == "n.a.":
        if c["obbligatorio"].strip() != "no":
            errors.append(f"conduit {c['id_conduit']}: SL-T n.a. ammesso solo per conduit non obbligatori")
    elif not m:
        errors.append(f"conduit {c['id_conduit']}: SL-T non valido {v!r}")
    elif c["obbligatorio"].startswith("si") and int(m["sl"]) < 2:
        errors.append(f"conduit {c['id_conduit']}: SL-T {v} sotto l'obiettivo SL 2")

# 9. Risks to be accepted (residual 8-12) are listed in the README with the same residual
#    value, and in decision D-4; the README lists no other risk as "da accettare".
readme = (TASK / "README.md").read_text(encoding="utf-8")
sec = re.search(r"### Rischi residui da accettare.*?(?=\n### )", readme, flags=re.S)
listed = {}
if sec is None:
    errors.append("README: sezione 'Rischi residui da accettare' assente")
else:
    listed = {m[0]: int(m[1]) for m in re.findall(r"^\| (R-\d+) \| (\d+) \|", sec.group(0), flags=re.M)}
d4 = re.search(r"^\| D-4 \|[^\n]*", readme, flags=re.M)
to_accept = {r["id"]: int(r["rischio_res"]) for r in risks if r["esito"].startswith("da accettare")}
for rid, res in sorted(to_accept.items()):
    if rid not in listed:
        errors.append(f"README: rischio da accettare {rid} assente dalla sezione 7")
    elif listed[rid] != res:
        errors.append(f"README: {rid} residuo {listed[rid]} diverso dal registro ({res})")
    if d4 is None or not re.search(rf"\b{rid}\b", d4.group(0)):
        errors.append(f"README: rischio da accettare {rid} assente dalla decisione D-4")
for rid in sorted(set(listed) - set(to_accept)):
    errors.append(f"README: {rid} elencato come da accettare ma tollerabile nel registro")

# 10. Every rule count stated in the README matches the CSV.
rules_with_regex = sum(1 for r in rules if r["regex_db"])
for n in re.findall(r"\b(\d+) regole\b", readme):
    if int(n) != len(rules):
        errors.append(f"README: dichiarate {n} regole, il CSV ne ha {len(rules)}")
for n in re.findall(r"\b(\d+) (?:collegate al database|con `regex_db`)", readme):
    if int(n) != rules_with_regex:
        errors.append(f"README: dichiarate {n} regole con regex_db, il CSV ne ha {rules_with_regex}")

for rid, items in sorted(coverage.items(), key=lambda kv: str(kv[0])):
    print(f"{rid}: {len(items)} interfacce")
total = sum(len(v) for v in coverage.values())
print(f"Interfacce del database: {total}; zone: {len(zones)}; conduit: {len(conduits)}; "
      f"regole: {len(rules)} ({rules_with_regex} con regex_db); rischi: {len(risks)}; "
      f"da accettare: {', '.join(sorted(to_accept))}")
if errors:
    print("ERRORI:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("OK: tutte le verifiche superate")
