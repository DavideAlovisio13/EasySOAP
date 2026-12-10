#!/usr/bin/env python3
"""Hook PreToolUse che impone la gerarchia del team.

Regole (tutte bloccanti, in caso di dubbio il hook nega):
 1. Delega (strumento Agent/Task) verso un agente del team:
    - solo il pm-orchestratore avviato come agente principale
      (`claude --agent pm-orchestratore`) può delegare;
    - nessun subagente può delegare ad altri agenti;
    - il brief deve indicare una sola task ("Task: T-xxx");
    - la task deve essere "In corso" sul piano (quindi con dipendenze
      completate, controllo fatto da piano.py) e l'agente deve esserne il
      responsabile o un agente di supporto; in alternativa qa-tester e
      specialista-sicurezza-ot possono ricevere una verifica su una task
      "In corso" o "In revisione".
 2. Scritture sul piano (`piano.py aggiorna|sal|assegna-responsabili`):
    solo il pm-orchestratore come agente principale.
 3. Nessun agente può modificare le regole del team: file in .claude/agents,
    .claude/hooks, .claude/settings*.json e tools/piano.py.

Configurazione: vedi settings.esempio.json. Il hook legge il piano con le
stesse variabili di piano.py (PIANO_GSHEET_ID o PIANO_XLSX).
"""
import json
import os
import re
import shlex
import sys

PM = "pm-orchestratore"
TEAM = {
    "pm-orchestratore", "architetto-software", "ingegnere-ot-rete", "specialista-sicurezza-ot",
    "sviluppatore-backend", "sviluppatore-protocolli", "sviluppatore-desktop", "ux-designer",
    "devops-engineer", "qa-tester",
}
VERIFICATORI = {"qa-tester", "specialista-sicurezza-ot"}
PIANO_SCRITTURA = {"aggiorna", "sal", "assegna-responsabili"}
PROTETTI = (".claude/agents/", ".claude/hooks/", ".claude/settings.json",
            ".claude/settings.local.json", "tools/piano.py")


def nega(motivo):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": f"Gerarchia del team: {motivo}",
    }}, ensure_ascii=False))
    sys.exit(0)


def chiamante(ev):
    """(nome agente, è_subagente)."""
    return ev.get("agent_type"), bool(ev.get("agent_id"))


def carica_piano():
    root = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    sys.path.insert(0, os.path.join(root, "tools"))
    import piano  # noqa: E402
    return piano


def controlla_delega(ev):
    ti = ev.get("tool_input") or {}
    target = ti.get("subagent_type") or ""
    agente, sub = chiamante(ev)

    if sub:
        nega(f"un subagente ({agente}) non può delegare ad altri agenti. Restituisci il rapporto al {PM}.")
    if target not in TEAM:
        # agenti integrati (Explore, Plan...) restano liberi solo fuori dal PM,
        # che ha già la lista chiusa nel frontmatter
        return
    if agente != PM:
        nega(f"solo il {PM}, avviato con `claude --agent {PM}`, può assegnare lavoro a {target}.")
    if target == PM:
        nega("il PM non delega a se stesso.")

    testo = f"{ti.get('description', '')}\n{ti.get('prompt', '')}"
    m = re.search(r"Task:\s*(T-\d{3})", testo)
    ids = [m.group(1)] if m else sorted(set(re.findall(r"T-\d{3}", testo)))
    if len(ids) != 1:
        nega("il brief deve indicare una sola task nella riga 'Task: T-xxx'.")
    tid = ids[0]

    try:
        piano = carica_piano()
        ts = {t["ID"]: t for t in piano.apri().righe()}
        ass = piano.assegnazioni()
    except SystemExit as e:
        nega(f"piano non leggibile ({e}). Nessuna delega senza controllo del piano.")
    except Exception as e:  # fallisce chiuso
        nega(f"piano non leggibile ({type(e).__name__}: {e}). Nessuna delega senza controllo del piano.")

    t = ts.get(tid)
    if not t:
        nega(f"{tid} non esiste nel piano.")
    stato = t.get("Stato")
    a = ass.get(tid, {})
    resp = t.get("Responsabile") or a.get("Agente responsabile")
    supporto = set(a.get("supporto", []))

    if target in VERIFICATORI and stato in ("In corso", "In revisione"):
        return
    if stato != "In corso":
        nega(f"{tid} è '{stato}'. Avviala prima con `piano.py aggiorna {tid} --stato \"In corso\"` "
             "(lo script controlla che le dipendenze siano completate).")
    if target != resp and target not in supporto:
        nega(f"{target} non è responsabile né di supporto per {tid} (responsabile: {resp}; "
             f"supporto: {', '.join(sorted(supporto)) or 'nessuno'}). "
             "Cambia il responsabile sul piano se vuoi riassegnarla.")


def controlla_bash(ev):
    cmd = (ev.get("tool_input") or {}).get("command", "")
    agente, sub = chiamante(ev)
    if "piano.py" in cmd:
        try:
            parti = shlex.split(cmd)
        except ValueError:
            parti = cmd.split()
        scrive = any(p in PIANO_SCRITTURA for p in parti)
        if scrive and (agente != PM or sub):
            nega(f"solo il {PM} come agente principale aggiorna il piano. "
                 "Gli specialisti riportano l'esito nel rapporto.")
    for p in PROTETTI:
        if p in cmd and re.search(r"(>|\bsed\s+-i|\bmv\b|\brm\b|\bcp\b|\btee\b|\bchmod\b)", cmd):
            nega(f"i file del team ({p}) si modificano solo a mano, fuori dagli agenti.")


def controlla_file(ev):
    ti = ev.get("tool_input") or {}
    path = (ti.get("file_path") or ti.get("notebook_path") or "").replace("\\", "/")
    agente, _ = chiamante(ev)
    if agente in TEAM and any(p in path for p in PROTETTI):
        nega(f"i file del team ({path}) si modificano solo a mano, fuori dagli agenti.")


def main():
    try:
        ev = json.load(sys.stdin)
    except Exception:
        nega("input del hook non leggibile.")
    tool = ev.get("tool_name", "")
    if tool in ("Agent", "Task"):
        controlla_delega(ev)
    elif tool == "Bash":
        controlla_bash(ev)
    elif tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        controlla_file(ev)
    sys.exit(0)  # nessuna obiezione: decidono i permessi normali


if __name__ == "__main__":
    main()
