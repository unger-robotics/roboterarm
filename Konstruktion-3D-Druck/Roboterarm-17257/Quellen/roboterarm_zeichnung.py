"""Technische Zeichnung (TechDraw) zum Roboterarm 17257: drei Blätter A3.

Start in FreeCAD mit Fenster: Makro > Makros ... > diese Datei > Ausführen.
Das Makro baut das Modell neu. qpdf prüft die Blätter und fügt sie zu einer PDF zusammen.
Maße ohne Klammern sind am eigenen Arm gemessen, Maße in Klammern aus Maßbild oder Foto.
"""
import os
import sys
import time

import FreeCAD as App
import FreeCADGui as Gui
import TechDraw  # noqa: F401  (meldet die Zeichnungsobjekte an)
import TechDrawGui
from PySide import QtCore

QtCore.QLocale.setDefault(QtCore.QLocale(QtCore.QLocale.German))      # Maßzahlen mit Komma

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import roboterarm_modell as rm  # noqa: E402
import roboterarm_pdf as pdf  # noqa: E402

V, M = App.Vector, rm.M
STAND = "28.12.2026"
PETROL, DUNKEL, GRAU = "#006B71", "#163244", "#78939F"
LINKS, OBEN, VORN = ((0, 1, 0), (-1, 0, 0)), ((0, 0, 1), (-1, 0, 0)), ((1, 0, 0), (0, 1, 0))   # Blickrichtung, Bild nach rechts


# ------------------------------------------------------------------ Vorlage (Schriftfeld wie im Projekt)
def txt(x, y, s, groesse=3.0, farbe=DUNKEL, fett=False, anker="start"):
    s = s.replace("&", "&amp;")
    return (f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{groesse}" text-anchor="{anker}" '
            f'font-weight="{"bold" if fett else "normal"}" fill="{farbe}">{s}</text>')


def lin(x1, y1, x2, y2, farbe=DUNKEL, b=0.25):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{farbe}" stroke-width="{b}" fill="none"/>'


def vorlage(datei, nummer, titel, unter, massstab, ueberschriften, hinweise, tabelle=None):
    t = ['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" version="1.1">',
         f'<rect x="14" y="10" width="392" height="277" stroke="{DUNKEL}" stroke-width="0.5" fill="none"/>',
         lin(14, 22, 406, 22, PETROL, 0.35), txt(19, 17.6, "ROBOTIK    /    MECHANISCHE KONSTRUKTION", 3.4, PETROL, True),
         txt(401, 17.6, f"RA-17257    /    {nummer}", 3.4, DUNKEL, True, "end")]
    for x, y, s in ueberschriften:
        t.append(txt(x, y, s, 3.2, PETROL, True))
    for x, y, zeilen in hinweise:
        for i, z in enumerate(zeilen):
            t.append(txt(x, y + i * 5.2, z, 2.9))
    if tabelle:
        x, y, kopf, breiten, zeilen = tabelle
        zh, ges = 4.75, sum(breiten)
        for i, z in enumerate([kopf] + zeilen):
            cx = x
            for w, b in zip(z, breiten):
                t.append(txt(cx + 1.2, y + i * zh + 3.4, w, 2.55, PETROL if i == 0 else DUNKEL, i == 0))
                cx += b
            t.append(lin(x, y + (i + 1) * zh, x + ges, y + (i + 1) * zh, PETROL if i == 0 else GRAU, 0.3 if i == 0 else 0.12))
    y0 = 254
    t += [lin(14, y0, 406, y0, DUNKEL, 0.5), lin(190, y0, 190, 287), lin(262, y0, 262, 287), lin(330, y0, 330, 287), lin(190, 270.5, 406, 270.5),
          txt(19, y0 + 7, "ROBOTERARM    /    WAVESHARE 17257", 3.0, PETROL, True), txt(19, y0 + 18, titel, 6.2, DUNKEL, True), txt(19, y0 + 27, unter, 3.1)]
    zellen = [(193, y0, "WERKSTOFF", "Aluminium, Servos zugekauft"), (193, 270.5, "ZEICHNUNGSNUMMER", f"RA-17257-{nummer}"), (265, y0, "MASSSTAB  /  EINHEIT", massstab + "   /   mm"),
              (265, 270.5, "STAND", STAND), (333, y0, "FORMAT  /  BLATT", f"A3   /   {int(nummer)} von 3"), (333, 270.5, "STATUS", "Studie, keine Fertigung")]
    for x, y, kopf, wert in zellen:
        t += [txt(x, y + 5, kopf, 2.4, PETROL, True), txt(x, y + 12, wert, 3.4, DUNKEL, True)]
    # Sinnbild Projektionsmethode 1 (Kegelstumpf)
    t += [f'<path d="M384 {y0 + 6}L394 {y0 + 4}L394 {y0 + 12}L384 {y0 + 10}Z" stroke="{DUNKEL}" stroke-width="0.25" fill="none"/>',
          f'<circle cx="399.5" cy="{y0 + 8}" r="2" stroke="{DUNKEL}" stroke-width="0.25" fill="none"/>', f'<circle cx="399.5" cy="{y0 + 8}" r="4" stroke="{DUNKEL}" stroke-width="0.25" fill="none"/>', "</svg>"]
    with open(datei, "w", encoding="utf-8") as f:
        f.write("\n".join(t))


# ------------------------------------------------------------------ Hilfen für TechDraw
def warte(bedingung, sekunden=180):
    t0 = time.time()
    while time.time() - t0 < sekunden:
        Gui.updateGui()
        if bedingung():
            return
        time.sleep(0.1)
    raise RuntimeError("TechDraw wurde nicht fertig")


class Blatt:
    def __init__(self, doc, name, datei):
        self.doc, self.name, self.n = doc, name, 0
        self.seite = doc.addObject("TechDraw::DrawPage", name)
        v = doc.addObject("TechDraw::DrawSVGTemplate", name + "_Vorlage")
        v.Template = datei
        self.seite.Template = v
        doc.recompute()
        self.seite.ViewObject.doubleClicked()                # Blatt öffnen, sonst fehlt im PDF das Schriftfeld
        warte(lambda: True)

    def neu(self, typ, name):
        self.n += 1
        return self.doc.addObject(typ, f"{self.name}_{name}_{self.n}")

    def ansicht(self, name, quellen, blick, massstab, x, y, verdeckt=False, xdir=None):
        a = self.neu("TechDraw::DrawViewPart", name)
        self.seite.addView(a)
        a.Source = quellen
        a.Direction, a.XDirection = V(*blick[0]), V(*(xdir or blick[1]))
        a.ScaleType, a.Scale = "Custom", massstab
        a.X, a.Y = x, 297 - y                            # y wie in der Vorlage von oben gezählt
        a.HardHidden, a.SmoothVisible, a.SeamVisible = verdeckt, False, False
        self.doc.recompute()
        warte(lambda: len(a.getVisibleEdges()) > 0)
        if a.ViewObject:
            a.ViewObject.LineWidth, a.ViewObject.HiddenWidth, a.ViewObject.ArcCenterMarks = 0.35, 0.18, False
        return Ansicht(self, a)


class Ansicht:
    def __init__(self, blatt, a):
        self.blatt, self.a, self.punkte = blatt, a, []
        self.mitte = None

    def _punkt(self, p):
        p = V(*p)
        for i, q in enumerate(self.punkte):
            if q.distanceToPoint(p) < 1e-6:
                return i
        # makeCosmeticVertex3d spiegelt in FreeCAD 1.0.2 die Höhe, deshalb selbst in die Bildebene rechnen
        x, y = self._blatt(p)
        self.a.makeCosmeticVertex(V(x / self.a.Scale, y / self.a.Scale, 0))
        self.punkte.append(p)
        return len(self.punkte) - 1

    def _blatt(self, p):
        """Punkt im Raum -> Lage auf dem Papier in mm ab Ansichtsmitte, y nach oben."""
        (x, y), (cx, cy) = self._bild(p), self._bild(self.a.getGeometricCenter())
        return (x - cx) * self.a.Scale, (y - cy) * self.a.Scale

    def _bild(self, p):
        r, b = self.a.XDirection, self.a.Direction
        hoch = b.cross(r)
        return V(*p).dot(r), V(*p).dot(hoch)

    def masse(self, liste):
        """liste: (Art, P1, P2, Lage, gemessen[, Text]); Art x, y oder s (schräg); Lage in mm auf dem Papier
        ab Ansichtsmitte: bei x die Höhe, bei y der seitliche Abstand."""
        idx = [(self._punkt(m[1]), self._punkt(m[2])) for m in liste]
        self.a.touch()
        self.blatt.doc.recompute()
        ende = time.time() + 3
        while time.time() < ende:
            Gui.updateGui()
            time.sleep(0.05)
        n = len(self.a.getVisibleVertexes())
        erste = n - len(self.punkte)
        for (art, p1, p2, lage, gemessen, *rest), (i, j) in zip(liste, idx):
            d = self.blatt.neu("TechDraw::DrawViewDimension", "Mass")
            d.Type = {"x": "DistanceX", "y": "DistanceY", "s": "Distance"}[art]
            d.References2D = [(self.a, f"Vertex{erste + i}"), (self.a, f"Vertex{erste + j}")]
            self.blatt.seite.addView(d)
            zusatz = rest[0] if rest else ""
            d.FormatSpec = (zusatz + "%.1w") if gemessen else ("(" + zusatz + "%.1w)")
            d.Arbitrary = False
            (x1, y1), (x2, y2) = self._blatt(p1), self._blatt(p2)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            versatz = rest[1] if len(rest) > 1 else 0.0
            d.X, d.Y = (mx + versatz, lage) if art == "x" else ((lage, my + versatz) if art == "y" else (mx + lage[0], my + lage[1]))
            if d.ViewObject:
                d.ViewObject.Fontsize, d.ViewObject.Arrowsize, d.ViewObject.LineWidth = 3.2, 2.4, 0.18
        self.blatt.doc.recompute()

    def ballon(self, text, p, x, y):
        b = self.blatt.neu("TechDraw::DrawViewBalloon", "Pos")
        b.SourceView, b.Text = self.a, str(text)             # erst die Ansicht zuordnen, dann aufs Blatt legen
        self.blatt.seite.addView(b)
        ox, oy = self._blatt(p)
        s = self.a.Scale
        b.OriginX, b.OriginY, b.X, b.Y = ox / s, oy / s, (ox + x) / s, (oy + y) / s
        b.ShapeScale, b.EndType = 0.75, "Dot"
        if b.ViewObject:
            b.ViewObject.Fontsize, b.ViewObject.LineWidth = 3.0, 0.18


def teil(doc, label):
    return next(o for o in doc.Objects if o.Label == label)


# ------------------------------------------------------------------ Blatt 1: Zusammenbau
STUECKLISTE = [
    ("1", "Bodenplatte", "1", "Alu 3 mm"), ("2", "Obere Platte mit 4 Bolzen", "1", "Alu 3 mm, Messing"), ("3", "Servo Achse 0, drehen", "1", "MG996R"),
    ("4", "Alu-Nabe", "1", "Alu"), ("5", "Wanne", "1", "Alublech"), ("6", "Servo Achse 1, Unterarm", "1", "MG996R (seit 13.12.)"),
    ("7", "Servo Achse 2, Oberarm", "1", "MG90S"), ("8", "Stütze (Teil 8)", "1", "Alublech"), ("9", "Kurbel S–C", "1", "Alublech"),
    ("10", "Koppelstange C–K", "1", "Alublech"), ("11", "Oberarm S–E", "1", "Alublech"), ("12", "Lange Stange K–E–H (Teil 13)", "1", "Alublech"),
    ("13", "Kurze Stange E–H", "1", "Alublech"), ("14", "Feste Stange F–T", "1", "Alublech"), ("15", "Dreieck E–A–T", "1", "Alublech"),
    ("16", "Obere Stange A–P", "1", "Alublech"), ("17", "Greiferplatte", "1", "Alublech"), ("18", "Servo Achse 3, Greifer", "1", "MG90S"),
    ("19", "Backe mit Zahnrad", "2", "Alu"),
]


def blatt1(doc, tmp):
    f = os.path.join(tmp, "RA-17257-01.svg")
    vorlage(f, "01", "Zusammenbau", "Zeichnungsstellung: Oberarm senkrecht (90°), Unterarm waagerecht (0°), Greifer am Kegelhals", "1:2",
            [(19, 31, "01    Ansicht von links"), (19, 176, "02    Draufsicht"), (196, 31, "03    Ansicht von vorn"), (276, 31, "04    Räumliche Ansicht"), (276, 133, "Stückliste")],
            [(196, 196, ["Maße ohne Klammern: am eigenen", "Arm gemessen (Messblatt Teil A,", "11.12.2026).", "Maße in Klammern: aus Maßbild", "oder Fotos, etwa ±2 mm, noch", "nachmessen.", "33,5 ist der Mittelwert aus", "Kurbel 34 und Hebel 33."])],
            (276, 137, ("Pos.", "Benennung", "Stück", "Werkstoff / Typ"), (10, 56, 12, 47), STUECKLISTE))
    b = Blatt(doc, "Blatt1", f)
    alles = [o for o in doc.RootObjects if o.TypeId == "App::Part"]
    m = M
    S, E, H = (m["r0"], 0, m["h0"]), (m["r0"], 0, m["h0"] + m["L1"]), (m["r0"] + m["L2"], 0, m["h0"] + m["L1"])
    G, K, C = (H[0] + m["d"], 0, H[2] - m["e"]), (E[0] - m["k"], 0, E[2]), (S[0] - m["k"], 0, S[2])
    vorn, hinten = m["platte_vorn"], m["platte_vorn"] - m["platte_l"]
    a = b.ansicht("Links", alles, LINKS, 0.5, 98, 104)
    a.masse([("x", H, E, 67, True), ("x", G, H, 67, True), ("x", E, K, 67, True), ("y", H, G, -82, True), ("y", S, E, 84, True), ("y", (S[0], 0, 0), S, 84, True),
             ("x", S, (0, 0, 60), -58, True), ("x", (vorn, 0, 0), (0, 0, 60), -66, True), ("x", (vorn, 0, 0), (hinten, 0, 0), -74, False),
             ("y", (0, 0, 0), (-40, 0, m["oben_oben"]), 74, False), ("y", (0, 0, 0), (0, 0, 182.2), 95, False)])
    for n, p, x, y in ((12, (55, 0, 160), -8, -14), (16, (60, 0, 173), -10, 12), (17, (112, 0, 157), -14, -20), (18, (105, 0, 172), -16, 10), (11, (15, 0, 125), -14, 2),
                       (10, (-18, 0, 125), 22, 10), (15, (0, 0, 176), 14, 9), (5, (30, 0, 95), -16, 8), (6, (20, 0, 80), -24, -8), (3, (8, 0, 25), -30, 4), (2, (-38, 0, 35), 16, 10), (1, (-90, 0, 8), 8, 8)):
        a.ballon(n, p, x, y)
    o = b.ansicht("Oben", alles, OBEN, 0.5, 98, 213)
    y = m["stangen_y"]
    o.masse([("y", (hinten, -m["platte_b"] / 2, 0), (hinten, m["platte_b"] / 2, 0), 78, False), ("y", (60, -y, 0), (60, y, 0), -46, False, "", 0), ("x", (m["r0"] + m["L2"] + m["d"], 0, 0), (0, 0, 0), 31, False)])
    for n, p, x, y2 in ((13, (70, -y, 160), 10, 6), (19, (125, 11, 150), -12, -14), (4, (0, 6, 60), 36, -6), (7, (12, -32, 80), -10, -2), (14, (-19, -17.5, 120), 26, 3)):
        o.ballon(n, p, x, y2)
    v = b.ansicht("Vorn", alles, VORN, 0.5, 232, 104)
    v.masse([("x", (0, -m["wanne_b"] / 2, 100), (0, m["wanne_b"] / 2, 100), -56, False), ("y", (0, 0, 0), (0, 0, m["wanne_boden"]), -30, False), ("y", (0, 0, m["wanne_boden"]), (0, 0, m["wanne_boden"] + m["wanne_h"]), -30, False)])
    v.ballon(8, (15, 9.75, 66), 24, -10)
    v.ballon(9, (15, 14.2, 80), 20, 15)
    r = b.ansicht("Raum", alles, ((1, 1, 0.75), (-1, 1, 0)), 0.5, 340, 82)
    return b, r


# ------------------------------------------------------------------ Blatt 2: Stangen und Backen
def blatt2(doc, tmp):
    f = os.path.join(tmp, "RA-17257-02.svg")
    t, ks = f"Blechdicke ({str(M['blech']).replace('.', ',')})", f"Bohrungen Ø ({str(M['bohrung']).replace('.', ',')}), Annahme M3"
    vorlage(f, "02", "Stangen und Backen", "Einzelteile des Gestänges, Ansicht von links, Bohrungsabstände von Mitte zu Mitte", "1:1",
            [(19, 31, "12    Lange Stange K–E–H"), (19, 68, "13    Kurze Stange E–H"), (19, 105, "16    Obere Stange A–P"), (19, 142, "10    Koppelstange C–K"), (19, 179, "14    Feste Stange F–T"),
             (19, 216, "09    Kurbel S–C"), (166, 31, "15    Dreieck E–A–T"), (166, 105, "11    Oberarm S–E, von links und von vorn"), (300, 31, "19    Backen, von oben, geschlossen")],
            [(300, 214, [t, ks, "Maße ohne Klammern: gemessen.", "Maße in Klammern: aus Fotos,", "etwa ±2 mm, noch nachmessen."])])
    b = Blatt(doc, "Blatt2", f)
    m = M
    S, E = V(m["r0"], 0, m["h0"]), V(m["r0"], 0, m["h0"] + m["L1"])
    H, K, C = E + V(m["L2"], 0, 0), E - V(m["k"], 0, 0), S - V(m["k"], 0, 0)
    A, T, F = E + V(m["a_x"], 0, m["a_z"]), E + V(m["t_x"], 0, m["t_z"]), S + V(m["t_x"], 0, m["t_z"])
    tu = lambda p: (p.x, p.y, p.z)
    hb, hs = m["stange_b"] / 2, m["schiene_b"] / 2
    stehend = ((0, 1, 0), (0, 0, -1))                    # senkrechte Teile liegend zeichnen
    a = b.ansicht("LangeStange", [teil(doc, "Lange Stange K-E-H (Teil 13)")], LINKS, 1, 86, 46)
    a.masse([("x", tu(H), tu(E), 13, True), ("x", tu(E), tu(K), 13, True), ("y", tu(H + V(-20, 0, -hb)), tu(H + V(-20, 0, hb)), -69, False)])
    a = b.ansicht("KurzeStange", [teil(doc, "Kurze Stange E-H")], LINKS, 1, 69, 83)
    a.masse([("x", tu(H), tu(E), 13, True), ("y", tu(H + V(-20, 0, -hb)), tu(H + V(-20, 0, hb)), -52, False)])
    a = b.ansicht("ObereStange", [teil(doc, "Obere Stange A-P")], LINKS, 1, 69, 120)
    a.masse([("x", tu(A + V(m["L2"], 0, 0)), tu(A), 13, False), ("y", tu(A + V(20, 0, -hb)), tu(A + V(20, 0, hb)), -52, False)])
    a = b.ansicht("Koppelstange", [teil(doc, "Koppelstange C-K")], stehend, 1, 69, 157)
    a.masse([("x", tu(K), tu(C), 13, True), ("y", tu(C + V(-hs, 0, 20)), tu(C + V(hs, 0, 20)), -52, False)])
    a = b.ansicht("FesteStange", [teil(doc, "Feste Stange F-T")], stehend, 1, 69, 194)
    a.masse([("x", tu(T), tu(F), 13, False), ("y", tu(F + V(-hs, 0, 20)), tu(F + V(hs, 0, 20)), -52, False)])
    a = b.ansicht("Kurbel", [teil(doc, "Kurbel S-C")], LINKS, 1, 46, 231)
    a.masse([("x", tu(S), tu(C), 13, True), ("y", tu(S + V(-10, 0, -hs)), tu(S + V(-10, 0, hs)), -28, False)])
    a = b.ansicht("Dreieck", [teil(doc, "Dreieck E-A-T")], LINKS, 1, 214, 66)
    a.masse([("x", tu(E), tu(T), -22, False), ("x", tu(A), tu(E), -22, False, "", -9), ("y", tu(E), tu(A), -33, False), ("y", tu(E), tu(T), 32, False)])
    a = b.ansicht("OberarmL", [teil(doc, "Oberarm S-E")], LINKS, 1, 196, 170)
    a.masse([("y", tu(S), tu(E), 16, True), ("x", tu(S + V(hs, 0, 20)), tu(S + V(-hs, 0, 20)), -54, False)])
    a = b.ansicht("OberarmV", [teil(doc, "Oberarm S-E")], VORN, 1, 250, 170)
    a.masse([("x", (0, -13.1, 90), (0, 13.1, 90), -54, False), ("y", (0, 0, m["h0"] + 24), (0, 0, m["h0"] + 62), 24, False)])
    a = b.ansicht("Backen", [teil(doc, "Backe links"), teil(doc, "Backe rechts")] if False else [o for o in doc.Objects if o.TypeId == "Part::Feature" and o.Label.startswith("Backe ")],
                  ((0, 0, 1), (0, -1, 0)), 1, 350, 88)
    gx, bx = H.x + m["d"], H.x + m["backe_x"]
    a.masse([("x", (bx, m["backe_r"], 0), (bx, -m["backe_r"], 0), -36, False), ("y", (bx, 0, 0), (gx, 0, 0), 30, False), ("x", (gx - 15, 15.4, 0), (gx - 15, -15.4, 0), 34, False)])
    return b


# ------------------------------------------------------------------ Blatt 3: Platten, Wanne, Greiferplatte
def blatt3(doc, tmp):
    f = os.path.join(tmp, "RA-17257-03.svg")
    vorlage(f, "03", "Platten, Wanne und Greiferplatte", "Sockel und Wanne nach dem Maßbild von Waveshare, Ausschnitte nach Foto", "1:1",
            [(19, 31, "01    Bodenplatte, von oben"), (19, 146, "02    Obere Platte, von oben"), (206, 31, "05    Wanne, von links"), (292, 31, "05    Wanne, von vorn"), (206, 128, "05    Wanne, von rechts"),
             (112, 146, "17    Greiferplatte, von rechts und von oben")],
            [(292, 214, ["Alle Maße in Klammern stammen aus dem", "Maßbild von Waveshare oder aus Fotos.", "Sie sind am eigenen Arm noch nachzumessen.", "Bohrbilder und Ausschnitte sind ungefähr."])])
    b = Blatt(doc, "Blatt3", f)
    m = M
    vorn, hinten = m["platte_vorn"], m["platte_vorn"] - m["platte_l"]
    a = b.ansicht("Bodenplatte", [teil(doc, "Bodenplatte")], OBEN, 1, 104, 80)
    a.masse([("x", (vorn, 0, 0), (hinten, 0, 0), 48, False), ("y", (hinten, -40, 0), (hinten, 40, 0), 82, False), ("x", (vorn, 34, 0), (vorn - 6, 34, 0), -48, False, "", -8)])
    a = b.ansicht("ObenPlatte", [teil(doc, "Obere Platte")], OBEN, 1, 58, 194)
    mx = -10.1
    a.masse([("x", (mx + 30, 0, 0), (mx - 30, 0, 0), 38, False), ("y", (mx - 30, -30, 0), (mx - 30, 30, 0), -38, False), ("x", (mx + 20.7, 0, 0), (mx - 20.7, 0, 0), -38, False)])
    w, l, z = [teil(doc, "Wanne001")] if False else [next(o for o in doc.Objects if o.TypeId == "Part::Feature" and o.Label.startswith("Wanne"))], m["wanne_l"] / 2, m["wanne_boden"]
    S, F = (m["r0"], 0, m["h0"]), (m["r0"] + m["t_x"], 0, m["h0"] + m["t_z"])
    a = b.ansicht("WanneL", w, LINKS, 1, 240, 74)
    a.masse([("x", (l, 0, z), (-l, 0, z), -38, False), ("x", (l, 0, z), S, 34, False, "", -4), ("y", (-l, 0, z), (-l, 0, z + m["wanne_h"]), 40, False), ("y", (l, 0, z), S, -38, False)])
    a = b.ansicht("WanneV", w, VORN, 1, 326, 74)
    a.masse([("x", (0, -m["wanne_b"] / 2, z), (0, m["wanne_b"] / 2, z), -38, False)])
    a = b.ansicht("WanneR", w, ((0, -1, 0), (1, 0, 0)), 1, 240, 172)
    a.masse([("x", F, S, 34, False), ("y", S, F, -38, False), ("y", (l, 0, z), S, 40, False)])
    h = [teil(doc, "Greiferplatte")]
    Hx, Hz = m["r0"] + m["L2"], m["h0"] + m["L1"]
    a = b.ansicht("GreiferR", h, ((0, -1, 0), (1, 0, 0)), 1, 145, 174)
    a.masse([("x", (Hx - 7, 0, Hz - 7), (Hx + 27.5, 0, Hz - 7), 24, False), ("y", (Hx, 0, Hz), (Hx + m["a_x"], 0, Hz + m["a_z"]), -27, False)])
    a = b.ansicht("GreiferO", h, ((0, 0, 1), (1, 0, 0)), 1, 145, 222)
    a.masse([("y", (Hx, -16.7, 0), (Hx, 16.7, 0), 27, False), ("x", (Hx, 0, 0), (Hx + m["backe_x"], 0, 0), 22, False)])
    return b


def zeichne(ziel, tmp):
    qpdf = pdf.finde_qpdf()
    doc, liste = rm.baue(ziel)
    os.makedirs(tmp, exist_ok=True)
    blaetter = [blatt1(doc, tmp)[0], blatt2(doc, tmp), blatt3(doc, tmp)]
    doc.recompute()
    ende = time.time() + 6
    while time.time() < ende:
        Gui.updateGui()
        time.sleep(0.05)
    pdf.exportiere_zeichnung(qpdf, ziel, [b.seite for b in blaetter], TechDrawGui.exportPageAsPdf)
    for o in doc.Objects:                                   # beim Öffnen soll das 3D-Modell sichtbar sein
        if o.TypeId == "TechDraw::DrawPage" and o.ViewObject:
            o.ViewObject.hide()
    doc.recompute()
    doc.save()
    return doc, liste


if __name__ in ("__main__", "roboterarm_zeichnung"):
    ordner = os.path.dirname(HIER)
    zeichne(ordner, os.path.join(HIER, "Vorlagen"))
