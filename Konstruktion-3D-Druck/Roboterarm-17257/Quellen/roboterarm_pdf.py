"""Drei TechDraw-Blätter als eine geprüfte A3-Zeichnung ausgeben."""
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

DATEINAME = "Roboterarm-17257-Zeichnung.pdf"
BLATTZAHL = 3


def finde_qpdf():
    programm = shutil.which("qpdf")
    if not programm and sys.platform == "darwin":
        # Über den Finder gestartetes FreeCAD kennt die Homebrew-Pfade oft nicht.
        programm = shutil.which("qpdf", path="/opt/homebrew/bin:/usr/local/bin")
    if not programm:
        raise RuntimeError("Für die Zeichnung bitte qpdf installieren und FreeCAD neu starten.")
    return programm


def _ausfuehren(qpdf, *argumente):
    ergebnis = subprocess.run([qpdf, *argumente], capture_output=True, text=True)
    if ergebnis.returncode:
        # Auch eine Warnung (Status 3) verhindert den Austausch der bisherigen PDF.
        meldung = ergebnis.stderr.strip() or ergebnis.stdout.strip()
        raise RuntimeError(f"qpdf meldet Status {ergebnis.returncode} für {argumente[-1]}\n{meldung}")
    return ergebnis.stdout


def pruefe_pdf(qpdf, datei, anzahl):
    _ausfuehren(qpdf, "--check", datei)
    daten = json.loads(_ausfuehren(qpdf, "--json=2", "--json-key=pages", "--json-key=qpdf", datei))
    seiten = daten["pages"]
    if len(seiten) != anzahl:
        raise ValueError(f"{datei} hat {len(seiten)} statt {anzahl} Seiten.")
    objekte = daten["qpdf"][1]
    for nr, seite in enumerate(seiten, 1):
        if not seite["contents"]:
            raise ValueError(f"{datei}, Blatt {nr} hat keinen Seiteninhalt.")
        # TechDraw schreibt das Format in PDF-Punkten direkt an jede Seite.
        werte = objekte["obj:" + seite["object"]]["value"]
        x0, y0, x1, y1 = werte["/MediaBox"]
        if abs(x1 - x0 - 1191) > 1 or abs(y1 - y0 - 842) > 1 or werte.get("/Rotate", 0) % 360:
            raise ValueError(f"{datei}, Blatt {nr} hat nicht das erwartete A3-Querformat.")


def exportiere_zeichnung(qpdf, ziel, seiten, exportiere_blatt):
    """Einzelblätter nur für diesen Lauf anlegen und die Gesamt-PDF atomar ersetzen."""
    if len(seiten) != BLATTZAHL:
        raise ValueError(f"Die Zeichnung braucht genau {BLATTZAHL} Blätter.")
    ziel = Path(ziel).resolve()
    with TemporaryDirectory(dir=ziel, prefix=".zeichnung-") as ordner:
        pfade = []
        for nr, seite in enumerate(seiten, 1):
            datei = Path(ordner) / f"RA-17257-{nr:02d}.pdf"
            exportiere_blatt(seite, str(datei))
            pruefe_pdf(qpdf, datei, 1)
            pfade.append(datei)
        neu = Path(ordner) / DATEINAME
        # Ohne die Metadaten eines Einzelblatts starten (z. B. Titel „Blatt1“).
        _ausfuehren(qpdf, "--empty", "--stream-data=preserve", "--deterministic-id",
                    "--pages", *pfade, "--", neu)
        pruefe_pdf(qpdf, neu, BLATTZAHL)
        neu.replace(ziel / DATEINAME)


if __name__ == "__main__":
    zeichnung = Path(__file__).resolve().parents[1] / DATEINAME
    pruefe_pdf(finde_qpdf(), zeichnung, BLATTZAHL)
    print(f"{zeichnung.name} geprüft. Drei Blätter A3 quer, keine qpdf-Warnung.")
