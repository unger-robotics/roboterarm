"""Baut alles zum Oberarm: Modell, FEM-Ergebnis, Zeichnungsblatt A4, STEP und PDF.

Start in FreeCAD mit Fenster: Makro > Makros ... > diese Datei > Ausführen.
Die Maße des Blatts hängen an Kanten und Bohrungsmitten des Modells: Wer in FreeCAD einen Wert in der
Tabelle „Masse“ ändert, bekommt Körper und Zeichnung sofort neu, die FEM nach neuem Netz und Rechenlauf.
Maße ohne Klammern sind am eigenen Arm gemessen, Maße in Klammern aus Foto oder Montageanleitung.
"""
import json
import os
import sys
import tempfile
import time

import FreeCAD as App
import FreeCADGui as Gui
import TechDraw  # noqa: F401  (meldet die Zeichnungsobjekte an)
import TechDrawGui
from PySide import QtCore, QtGui

QtCore.QLocale.setDefault(QtCore.QLocale(QtCore.QLocale.German))      # Maßzahlen mit Komma

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import oberarm_modell as om  # noqa: E402

for schnitt in ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"):              # Schrift der Vorlage, liegt im Repo
    QtGui.QFontDatabase.addApplicationFont(os.path.join(HIER, "..", "..", "..", "latex", "fonts", schnitt))

V = App.Vector
NUMMER, STAND = "RA-17257-11", "28.12.2026"                            # 11 = Position im Zusammenbau
PETROL, DUNKEL, GRAU = "#006B71", "#163244", "#78939F"


# ------------------------------------------------------------------ Vorlage
def txt(x, y, s, groesse=3.0, farbe=DUNKEL, fett=False):
    s = s.replace("&", "&amp;")
    return (f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{groesse}" '
            f'font-weight="{"bold" if fett else "normal"}" fill="{farbe}">{s}</text>')


def lin(x1, y1, x2, y2, farbe=DUNKEL, b=0.25):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{farbe}" stroke-width="{b}" fill="none"/>'


def vorlage(datei):
    t = ['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210" version="1.1">',
         f'<rect x="14" y="10" width="273" height="190" stroke="{DUNKEL}" stroke-width="0.45" fill="none"/>',
         lin(14, 22, 287, 22, PETROL, 0.35), txt(19, 17.6, "ROBOTIK    /    MECHANISCHE KONSTRUKTION", 3.2, PETROL, True),
         txt(213, 17.6, "EINZELTEIL    /    " + NUMMER, 3.1, DUNKEL, True),
         txt(19, 30, "01    Ansicht von rechts", 3.0, PETROL, True), txt(19, 78, "02    Draufsicht", 3.0, PETROL, True),
         txt(176, 30, "03    Räumliche Ansicht", 3.0, PETROL, True), lin(170, 27, 170, 156, GRAU, 0.17), lin(175, 101, 282, 101, GRAU, 0.17),
         txt(176, 109, "Hinweise", 3.15, PETROL, True)]
    hinweise = ["Lage: Arm waagerecht nach vorn, Steg oben.", "Links im Bild S (Servohorn), rechts E (Ellbogen).",
                "Maß ohne Klammern: am eigenen Arm gemessen.", "Maße in Klammern: Foto oder Montageanleitung,", "etwa ±1 mm, vor dem Fertigen nachmessen.",
                "Nicht gezeichnet: Langloch für die Schraube des", "Servohorns und Freischnitte an den Biegungen."]
    t += [txt(176, 116.5 + i * 5.6, z, 2.9) for i, z in enumerate(hinweise)]
    y0 = 161
    t += [lin(14, y0, 287, y0, DUNKEL, 0.45), lin(125, y0, 125, 200), lin(191, y0, 191, 200), lin(241, y0, 241, 200), lin(125, 180, 287, 180),
          txt(19, 169, "ROBOTERARM    /    WAVESHARE 17257", 2.9, PETROL, True), txt(19, 182, "Oberarm S–E", 5.5, DUNKEL, True),
          txt(19, 194, "Teil 4 der Montageanleitung, Position 11", 3.1)]
    for x, y, kopf, wert in ((128, y0, "WERKSTOFF", "Aluminiumblech"), (128, 180, "ZEICHNUNGSNUMMER", NUMMER), (194, y0, "MASSSTAB  /  EINHEIT", "1:1   /   mm"),
                             (194, 180, "STAND", STAND), (244, y0, "FORMAT  /  BLATT", "A4   /   1 von 1"), (244, 180, "STATUS", "Studie, keine Fertigung")):
        t += [txt(x, y + 5.4, kopf, 2.4, PETROL, True), txt(x, y + 12.5, wert, 3.1, DUNKEL, True)]
    t.append("</svg>")
    os.makedirs(os.path.dirname(datei), exist_ok=True)
    with open(datei, "w", encoding="utf-8") as f:
        f.write("\n".join(t) + "\n")


# ------------------------------------------------------------------ Blatt
def warte(sekunden=0.5, bis=None, laengstens=60):
    anfang = time.time()
    while time.time() - anfang < (laengstens if bis else sekunden):
        Gui.updateGui()
        if bis and bis():
            return
        time.sleep(0.03)
    if bis:
        raise RuntimeError("TechDraw wurde nicht fertig")


def ansicht(doc, blatt, name, titel, blick, rechts, x, y, verdeckt=False):
    a = doc.addObject("TechDraw::DrawViewPart", name)
    blatt.addView(a)
    a.Label, a.Source = titel, [doc.Oberarm]
    a.Direction, a.XDirection = V(*blick), V(*rechts)
    a.ScaleType, a.Scale = "Custom", 1.0
    a.X, a.Y = x, 210 - y                                             # y wie in der Vorlage von oben gezählt
    a.HardHidden, a.SmoothVisible, a.SeamVisible = verdeckt, False, False
    doc.recompute()
    warte(bis=lambda: len(a.getVisibleEdges()) > 0)
    a.ViewObject.LineWidth, a.ViewObject.HiddenWidth, a.ViewObject.ArcCenterMarks = 0.35, 0.18, False
    return a


def ecke(a, x, y):
    """Name des Punkts bei (x, y) im Bild, gezählt ab der Mitte des Teils, y zeigt auf dem Papier nach unten."""
    treffer = [i for i, p in enumerate(a.getVisibleVertexes()) if abs(p.x - x) < 1e-3 and abs(p.y - y) < 1e-3]
    if not treffer:
        raise ValueError(f"{a.Label}: kein Punkt bei {x:.2f} | {y:.2f}")
    return f"Vertex{treffer[0]}"


def kreis(a, x, y, r):
    """Name des Kreises oder Bogens mit Mitte (x, y) und Halbmesser r."""
    for i, k in enumerate(a.getVisibleEdges()):
        c = k.Curve
        if c.TypeId == "Part::GeomCircle" and abs(c.Radius - r) < 1e-3 and abs(c.Center.x - x) < 1e-3 and abs(c.Center.y - y) < 1e-3:
            return f"Edge{i}"
    raise ValueError(f"{a.Label}: kein Kreis bei {x:.2f} | {y:.2f}")


def bemassen(doc, blatt, a, name, art, bezug, x, y, text):
    d = doc.addObject("TechDraw::DrawViewDimension", "Mass_" + name)
    d.Type = art
    d.References2D = [(a, b) for b in bezug]
    blatt.addView(d)
    d.Label, d.FormatSpec, d.Arbitrary = "Maß " + name, text, False
    d.X, d.Y = x, y                                                   # mm auf dem Papier ab Mitte der Ansicht, y nach oben
    d.ViewObject.Fontsize, d.ViewObject.Arrowsize, d.ViewObject.LineWidth = 3.2, 2.2, 0.18
    return d


def zeichnung(doc, svg):
    vorlage(svg)
    blatt = doc.addObject("TechDraw::DrawPage", "Blatt")
    blatt.Label = "Zeichnung · Oberarm · A4"
    v = doc.addObject("TechDraw::DrawSVGTemplate", "Vorlage")
    hier = os.getcwd()                                                # nur den Dateinamen merken, keinen Pfad dieses Rechners
    os.chdir(os.path.dirname(svg))
    v.Template = os.path.basename(svg)
    os.chdir(hier)
    blatt.Template = v
    doc.recompute()
    blatt.ViewObject.doubleClicked()                                  # Blatt öffnen, sonst fehlt im PDF das Schriftfeld
    warte()
    m = {zeile[0]: om.mass(doc, zeile[0]) for zeile in om.MASSE}
    L, b, t, r = m["L1"] / 2, m["breite"] / 2, m["blech"], m["bohrung"] / 2
    ende, yu, yo = L + b, m["unten"] / 2, m["oben"] / 2
    steg, kroepfung = m["steg_a"] - ende, ende - m["haken"]

    s = ansicht(doc, blatt, "Seite", "Ansicht von rechts", (0, -1, 0), (1, 0, 0), 89, 52, verdeckt=True)
    o = ansicht(doc, blatt, "Drauf", "Draufsicht", (0, 0, 1), (1, 0, 0), 89, 112)
    ansicht(doc, blatt, "Raum", "Räumliche Ansicht", (1, -2, 1.65), (2, 1, 0), 228, 66)

    def mass(a, name, art, bezug, x, y, text="(%.1w)"):
        return bemassen(doc, blatt, a, name, art, bezug, x, y, text)

    mass(s, "L1", "DistanceX", [ecke(s, -L, 0), ecke(s, L, 0)], 0, 13, "%.1w")
    mass(s, "breite", "DistanceY", [ecke(s, L, -b), ecke(s, L, b)], ende + 11, 0)
    mass(s, "bohrung", "Diameter", [kreis(s, -L, 0, r)], -L + 15, -13, "4 × Ø(%.1w)")
    mass(o, "steg_a", "DistanceX", [ecke(o, -ende, yu), ecke(o, steg, yu - t)], (steg - ende) / 2, -26)
    mass(o, "steg_l", "DistanceX", [ecke(o, steg, yu - t), ecke(o, steg + m["steg_l"], yu - t)], steg + m["steg_l"] / 2, -26)
    mass(o, "haken", "DistanceX", [ecke(o, kroepfung, yo - m["radius"] - t), ecke(o, ende, yo)], (kroepfung + ende) / 2, -26)
    mass(o, "unten", "DistanceY", [ecke(o, -ende, -yu), ecke(o, -ende, yu)], -ende - 11, 0)
    mass(o, "oben", "DistanceY", [ecke(o, ende, -yo), ecke(o, ende, yo)], ende + 21, 0)
    mass(o, "blech", "DistanceY", [ecke(o, ende, -yo), ecke(o, ende, t - yo)], ende + 9, yo - 9)
    mass(o, "radius", "Radius", [kreis(o, kroepfung + t + m["radius"], t + m["radius"] - yo, m["radius"])], kroepfung + t + 9, 4, "R(%.1w)")
    doc.recompute()
    warte(1.5)
    return blatt


def massliste(doc):
    """Maßzahlen, wie sie auf dem Blatt stehen, zum Vergleich mit der Tabelle."""
    return {o.Name[5:]: round(o.getRawValue(), 4) for o in doc.Objects if o.TypeId == "TechDraw::DrawViewDimension"}


# ------------------------------------------------------------------ Alles bauen
def alles(ziel):
    fem = os.path.join(ziel, "FEM")
    os.makedirs(fem, exist_ok=True)
    doc = om.baue()
    with tempfile.TemporaryDirectory() as temp:
        werte = om.rechne(doc, temp)
    with open(os.path.join(fem, "Ergebnis.json"), "w", encoding="utf-8") as f:
        json.dump(werte, f, ensure_ascii=False, indent=2)
        f.write("\n")
    blatt = zeichnung(doc, os.path.join(HIER, "Vorlagen", NUMMER + ".svg"))
    TechDrawGui.exportPageAsPdf(blatt, os.path.join(ziel, "Oberarm-17257-Zeichnung.pdf"))
    warte()
    om.step_schreiben(doc, os.path.join(ziel, "Oberarm-17257.step"))
    for o in doc.Objects:                                             # beim Öffnen soll nur der Körper sichtbar sein
        if o.ViewObject and (o.isDerivedFrom("Fem::FemMeshObject") or o.isDerivedFrom("TechDraw::DrawPage")):
            o.ViewObject.hide()
    doc.Oberarm.ViewObject.show()
    doc.recompute()
    doc.saveAs(os.path.join(ziel, "Oberarm-17257.FCStd"))
    return doc, werte


if __name__ in ("__main__", "oberarm_zeichnung"):
    if "oberarm_nur_laden" not in sys.argv:
        dokument, ergebnis = alles(os.path.dirname(HIER))
        App.Console.PrintMessage(f"Oberarm fertig: Senkung an E {ergebnis['senkung_E_mittel_mm']:.3f} mm bei {ergebnis['kraft_N']:g} N\n")
