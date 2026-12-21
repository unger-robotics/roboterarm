"""Ein Protokoll oder mehrere Läufe nach tatsächlichem Planer auswerten."""
from pathlib import Path
import json, csv, argparse, sys

def protokoll(datei):
    daten = json.loads(Path(datei).read_text(encoding="utf-8-sig"))
    if not isinstance(daten.get("steps"), list) or not daten["steps"]:
        raise ValueError("Keine Planerschritte im Log.")
    for eintrag in daten["steps"]:
        tool = eintrag.get("tool_call") or {}
        aktion = eintrag.get("execution") or {}
        schutz = eintrag.get("safety_check") or {}
        args = tool.get("arguments") or {}
        trace = aktion.get("fsm_trace") or []
        yield {"Lauf":daten.get("run_id","?"),"Schritt":eintrag.get("step"),
               "Planer":tool.get("backend_name","unbekannt"),"Aktion":tool.get("name","–"),
               "ID":args.get("mark_id","–"),"Zone":args.get("target_zone","–"),
               "Prüfung":schutz.get("verdict","–"), "Status":aktion.get("status","–"),
               "FSM":len(trace),"OK":sum(str(x).startswith("OK:") for x in trace),
               "Fehlerflag":eintrag.get("degraded_to_fallback"),"API-Fehler":eintrag.get("api_error"),
               "Zeit_ms":tool.get("latency_ms"),"Laufstatus":daten.get("status","–")}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("logs", nargs="+", type=Path)
    p.add_argument("--csv",type=Path)
    args = p.parse_args()
    daten=[zeile for f in args.logs for zeile in protokoll(f)]
    ziel = args.csv.open("x", encoding="utf-8-sig",newline="") if args.csv else sys.stdout
    try:
        w=csv.DictWriter(ziel,fieldnames=list(daten[0]), delimiter=";")
        w.writeheader()
        w.writerows(daten)
    finally:
        if args.csv: ziel.close()
