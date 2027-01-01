#!/usr/bin/env python3
"""pruefen.py — fertige Notiz-PDFs auf PDF/UA-2 und PDF/A-4f prüfen (BUILD-HINWEISE §20).

Aufruf: python3 latex/pruefen.py docs/<ordner>/<notiz>.pdf …   (oder: make pruefen)
Exit 0: alles in Ordnung, 1: Verstoß gefunden, 2: ein Werkzeug fehlt.

veraPDF prüft die Norm. Es meldet aber weder Überschriften, die in der Struktur
fehlen, noch einen Dateipfad als Alternativtext. Das prüft dieses Skript selbst:
  - jede Grafik hat einen Alternativtext, der kein Dateipfad ist
  - Titel, Autor und Sprache stehen in den Metadaten
  - jede Überschrift der Notiz steht mit ihrem Wortlaut in der Struktur
  - das Inhaltsverzeichnis hat Einträge
  - keine TrueType-Schrift enthält eine Glyphe aus Nullbytes (Acrobat, §21)
Umgebungsvariable VERAPDF: Pfad zu verapdf, falls es nicht im PATH liegt.
"""
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

PROFILE = {"ua2": "PDF/UA-2", "4f": "PDF/A-4f"}
PFAD = re.compile(r"\.(pdf|svg|png|jpe?g|heic|gif)$", re.I)
KERNE = max(1, min(6, (os.cpu_count() or 2) // 2))
ZEITLIMIT = 60  # Sekunden je Versuch für veraPDF, dazu 1 s je PDF; normal sind wenige Sekunden


def verapdf(programm, profil, pdfs):
    """Verstöße je PDF: {Pfad: [Text, …]}"""
    nach_pfad = {os.path.abspath(p): p for p in pdfs}
    fehler = {p: [f"{PROFILE[profil]}: kein Ergebnis von veraPDF"] for p in pdfs}
    # Ohne --processes: Mit mehreren Prozessen bleibt veraPDF selten stehen und legt einen
    # leeren Ordner „""“ an, schneller ist es damit nicht (§20).
    befehl = [programm, "-f", profil, "--format", "xml", *nach_pfad]
    zeit = ZEITLIMIT + len(pdfs)
    ausgabe = b""
    for folge in ("zweiter Versuch", "Abbruch"):
        try:
            ausgabe = subprocess.run(befehl, capture_output=True, timeout=zeit).stdout
            break
        except subprocess.TimeoutExpired:
            print(f"pruefen.py: veraPDF ({PROFILE[profil]}) ist nach {zeit} s nicht fertig, {folge}",
                  file=sys.stderr, flush=True)
    try:
        wurzel = ET.fromstring(ausgabe)
    except ET.ParseError:
        return fehler
    for auftrag in wurzel.iter("job"):
        pdf = nach_pfad.get(os.path.abspath(auftrag.findtext("item/name") or ""))
        bericht = auftrag.find("validationReport")
        if pdf is None or bericht is None:
            continue
        fehler[pdf] = [
            f"{PROFILE[profil]}, {r.get('clause')}-{r.get('testNumber')} "
            f"({r.get('failedChecks')}×): {(r.findtext('description') or '').strip()[:160]}"
            for r in bericht.iter("rule") if r.get("status") == "failed"]
        if bericht.get("isCompliant") != "true" and not fehler[pdf]:
            fehler[pdf] = [f"{PROFILE[profil]}: nicht konform"]
    return fehler


def text(wert):
    """Zeichenkette aus dem JSON von qpdf: „u:“ Text, „b:“ Bytes als Hexzahl"""
    if not isinstance(wert, str):
        return ""
    if wert.startswith("b:"):
        return bytes.fromhex(wert[2:]).decode("utf-8", "replace")
    return wert[2:] if wert.startswith("u:") else wert


def klartext(x):
    """Wortlaut eines pandoc-Bausteins; None, wenn Mathe oder rohes LaTeX darin steht"""
    if isinstance(x, list):
        teile = [klartext(v) for v in x]
        return None if None in teile else "".join(teile)
    if isinstance(x, dict):
        if x.get("t") in ("Math", "RawInline"):
            return None
        if x.get("t") in ("Space", "SoftBreak", "LineBreak"):
            return " "
        if x.get("t") == "Code":
            return x["c"][1]
        if x.get("t") == "Quoted":
            return klartext(x["c"][1])
        if x.get("t") in ("Link", "Span"):
            return klartext(x["c"][1])
        return klartext(x.get("c", ""))
    return x if isinstance(x, str) else ""


def kern(s):
    """Nur Buchstaben und Ziffern: Trennstriche, Anführungszeichen, Umbrüche zählen nicht"""
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", unicodedata.normalize("NFKC", s))
    return "".join(c for c in s if c.isalnum()).lower()


def ueberschriften_der_notiz(md):
    """Wortlaut der Überschriften, ohne eine H1, die nur den Titel wiederholt (§19)"""
    baum = json.loads(subprocess.run(
        ["pandoc", "-f", "markdown+tex_math_single_backslash", "-t", "json", md],
        capture_output=True, check=True).stdout)
    kopf = []

    def suche(x):
        if isinstance(x, dict):
            if x.get("t") == "Header":
                kopf.append((x["c"][0], klartext(x["c"][2])))
            for v in x.values():
                suche(v)
        elif isinstance(x, list):
            for v in x:
                suche(v)

    suche(baum["blocks"])
    meta = baum["meta"]
    titel = klartext(meta.get("title") or meta.get("titel") or "")
    if kopf and kopf[0] == (1, titel):
        kopf.pop(0)
    return [k for _, k in kopf]


def ueberschriften_im_pdf(pdf):
    """Wortlaut aller H1 bis H6 in der Struktur des PDF, ohne Fußnoten darin"""
    aus = subprocess.run(["pdfinfo", "-struct-text", pdf], capture_output=True)
    liste, tiefe, note = [], None, None
    for zeile in aus.stdout.decode("utf-8", "replace").splitlines():
        einzug = len(zeile) - len(zeile.lstrip())
        if re.match(r"\s*H[1-6]\b", zeile):
            liste.append("")
            tiefe, note = einzug, None
        elif tiefe is not None and einzug > tiefe:
            if note is not None and einzug > note:
                continue
            note = einzug if re.match(r"\s*(Lbl|Note|FENote)\b", zeile) else None
            m = re.match(r'\s*"(.*)"\s*$', zeile)
            liste[-1] += m[1] if m else ""
        else:
            tiefe = None
    return [kern(k) for k in liste]


def fehlende_ueberschriften(md, pdf):
    da = ueberschriften_im_pdf(pdf)
    soll = ueberschriften_der_notiz(md)
    fehlt = []
    for titel in soll:
        if titel is None:        # Mathe: Wortlaut nicht vergleichbar
            continue
        k = kern(titel)
        treffer = k if k in da else next((d for d in da if k in d), None)
        if treffer is None:
            fehlt.append(f"Überschrift fehlt in der Struktur: {titel}")
        else:
            da.remove(treffer)
    offen = soll.count(None) - len(da)
    if offen > 0:
        fehlt.append(f"{offen} Überschriften mit Formel fehlen in der Struktur")
    return fehlt


def nullglyphen(ttf):
    """Nummern der Glyphen, die Daten haben, aber nur Nullbytes (§21)"""
    tabelle = {}
    for i in range(struct.unpack(">H", ttf[4:6])[0]):
        name, _, lage, laenge = struct.unpack(">4sIII", ttf[12 + 16 * i:28 + 16 * i])
        tabelle[name] = ttf[lage:lage + laenge]
    anzahl = struct.unpack(">H", tabelle[b"maxp"][4:6])[0] + 1
    if struct.unpack(">h", tabelle[b"head"][50:52])[0]:
        loca = struct.unpack(f">{anzahl}I", tabelle[b"loca"][:4 * anzahl])
    else:
        loca = [2 * x for x in struct.unpack(f">{anzahl}H", tabelle[b"loca"][:2 * anzahl])]
    return [i for i, (von, bis) in enumerate(zip(loca, loca[1:]))
            if bis > von and not any(tabelle[b"glyf"][von:bis])]


def schriftfehler(pdf, werte):
    """Eingebettete TrueType-Schriften, die Acrobat beim Öffnen bemängelt (§21)"""
    fehler = []
    for w in werte:
        if w.get("/Type") != "/FontDescriptor" or "/FontFile2" not in w:
            continue
        name = str(w.get("/FontName", "")).lstrip("/")
        nummer = str(w["/FontFile2"]).split(" ")[0]
        ttf = subprocess.run(["qpdf", f"--show-object={nummer}", "--filtered-stream-data", pdf],
                             capture_output=True).stdout
        try:
            glyphen = nullglyphen(ttf)
        except (struct.error, KeyError):
            fehler.append(f"Schrift {name} ist nicht lesbar")
            continue
        if glyphen:
            fehler.append(f"Schrift {name}: Glyphe {', '.join(map(str, glyphen))} besteht aus "
                          "Nullbytes, Acrobat meldet beim Öffnen einen Fehler (§21)")
    return fehler


def eigene_pruefung(pdf):
    """(Verstöße, Hinweise) aus Struktur und Metadaten"""
    fehler, hinweise = [], []
    lauf = subprocess.run(["qpdf", "--json=2", "--json-key=qpdf", pdf], capture_output=True)
    try:
        objekte = json.loads(lauf.stdout)["qpdf"][1]
    except (ValueError, KeyError, IndexError):
        return ["qpdf kann die Datei nicht lesen"], hinweise
    werte = [o.get("value") for o in objekte.values()]
    werte += [(o.get("stream") or {}).get("dict") for o in objekte.values()]
    werte = [w for w in werte if isinstance(w, dict)]
    elemente = [w for w in werte if "/S" in w and ("/P" in w or "/K" in w)]
    if not any(w.get("/Type") == "/StructTreeRoot" for w in werte):
        return ["kein Tagging (kein Strukturbaum)"], hinweise

    for e in elemente:
        if e["/S"] != "/Figure":
            continue
        alt = text(e.get("/Alt") or e.get("/ActualText")).strip()
        if not alt:
            fehler.append("Grafik ohne Alternativtext")
        elif PFAD.search(alt):
            fehler.append(f"Alternativtext ist ein Dateipfad: {alt}")

    arten = {e["/S"] for e in elemente}
    if "/TOC" in arten and "/TOCI" not in arten:
        fehler.append("Inhaltsverzeichnis ist leer")
    fehler += schriftfehler(pdf, werte)

    katalog = next((w for w in werte if w.get("/Type") == "/Catalog"), {})
    if not text(katalog.get("/Lang")):
        fehler.append("Sprache des Dokuments fehlt")
    nummer = str(katalog.get("/Metadata", "")).split(" ")[0]
    xmp = ""
    if nummer.isdigit():
        xmp = subprocess.run(["qpdf", f"--show-object={nummer}", "--filtered-stream-data", pdf],
                             capture_output=True).stdout.decode("utf-8", "replace")

    def leer(feld):
        treffer = re.search(rf"<dc:{feld}>(.*?)</dc:{feld}>", xmp, re.S)
        return not treffer or not re.sub(r"<[^>]*>|\s", "", treffer[1])

    fehler += [f"{name} fehlt in den Metadaten"
               for feld, name in (("title", "Titel"), ("creator", "Autor")) if leer(feld)]
    if leer("subject"):
        hinweise.append("keine Schlagwörter (tags: im YAML-Kopf)")

    md = os.path.splitext(pdf)[0] + ".md"
    if os.path.exists(md):
        fehler += fehlende_ueberschriften(md, pdf)
    return fehler, hinweise


def main(pdfs):
    if not pdfs:
        sys.exit(__doc__)
    programm = os.environ.get("VERAPDF") or "verapdf"
    fehlt = [p for p in (programm, "qpdf", "pandoc", "pdfinfo") if not shutil.which(p)]
    if fehlt:
        print(f"pruefen.py: nicht gefunden: {', '.join(fehlt)}. "
              "macOS: brew install verapdf qpdf pandoc poppler", file=sys.stderr)
        return 2
    ohne = [p for p in pdfs if not os.path.isfile(p)]
    if ohne:
        print("pruefen.py: Datei fehlt: " + ", ".join(ohne), file=sys.stderr)
        return 1
    norm = [verapdf(programm, profil, pdfs) for profil in PROFILE]
    with ThreadPoolExecutor(KERNE) as pool:
        eigen = list(pool.map(eigene_pruefung, pdfs))
    schlecht = 0
    for pdf, (fehler, hinweise) in zip(pdfs, eigen):
        fehler = [f for n in norm for f in n[pdf]] + fehler
        schlecht += bool(fehler)
        print(("FEHLER " if fehler else "ok     ") + pdf)
        for f in fehler:
            print("       - " + f)
        for h in hinweise:
            print("       Hinweis: " + h)
    print(f"{len(pdfs) - schlecht} von {len(pdfs)} PDFs erfüllen PDF/UA-2 und PDF/A-4f.")
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
