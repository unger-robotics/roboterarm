#!/usr/bin/env python3
"""cidmap.py: CIDToGIDMap in den Grafik-PDFs von rsvg-convert ergänzen (§10).

Aufruf: python3 latex/cidmap.py images/datei.pdf   (ändert die Datei selbst)

rsvg-convert (cairo) bettet TrueType-Schriften wie JetBrains Mono als
CIDFontType2 ohne /CIDToGIDMap ein. Ohne Eintrag gilt laut PDF-Norm Identity,
PDF/A und PDF/UA verlangen ihn aber ausdrücklich. Ergänzt wird nur dieser
Eintrag, Zeichnung und Text bleiben, wie sie sind. Scheitert das, wird die Datei
gelöscht, damit make sie beim nächsten Lauf neu baut.
"""
import json
import os
import subprocess
import sys
import tempfile


def ergaenzen(pdf):
    roh = subprocess.run(["qpdf", "--json-output", pdf, "-"],
                         capture_output=True, check=True).stdout
    daten = json.loads(roh)
    kopf, objekte = daten["qpdf"]
    neu = {}
    for name, obj in objekte.items():
        wert = obj.get("value")
        if (isinstance(wert, dict) and wert.get("/Subtype") == "/CIDFontType2"
                and "/CIDToGIDMap" not in wert):
            wert["/CIDToGIDMap"] = "/Identity"
            neu[name] = obj
    if not neu:
        return
    with tempfile.TemporaryDirectory(dir=os.path.dirname(pdf) or ".") as ordner:
        aenderung = os.path.join(ordner, "neu.json")
        ziel = os.path.join(ordner, "neu.pdf")
        with open(aenderung, "w", encoding="utf-8") as f:
            json.dump({"qpdf": [kopf, neu]}, f)
        subprocess.run(["qpdf", pdf, "--update-from-json=" + aenderung, ziel], check=True)
        os.replace(ziel, pdf)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Aufruf: python3 latex/cidmap.py <grafik.pdf>")
    try:
        ergaenzen(sys.argv[1])
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as fehler:
        if os.path.exists(sys.argv[1]):
            os.remove(sys.argv[1])
        sys.exit(f"cidmap.py: {sys.argv[1]}: {fehler}")
