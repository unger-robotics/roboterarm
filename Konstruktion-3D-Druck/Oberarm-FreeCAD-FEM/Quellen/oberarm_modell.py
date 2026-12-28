"""Baut den Oberarm S-E des Roboterarms 17257 als parametrisches FreeCAD-Modell mit FEM-Analyse.

Start in FreeCAD: Makro > Makros ... > Quellen/oberarm_zeichnung.py (baut Modell, FEM und Zeichnung).
Start ohne Fenster:  freecadcmd oberarm_modell.py  rechnet Netzstudie und Maßänderungen nach FEM/Studie.json.

Koordinaten: x von der Schulter S zum Ellbogen E, y nach links, z nach oben. Der Arm liegt
waagerecht nach vorn (alpha = 0), der Steg liegt dann oben. Maße in mm, Kräfte in N, Spannungen in MPa.

Jedes Maß steht einmal in der Tabelle „Masse“ im FreeCAD-Dokument; Skizzen, Netz und Last lesen es dort.

Herkunft der Maße:
  gemessen   = Messblatt Teil A, 11.12.2026 (doku/messungen/rc-servo-messblatt-arm.md)
  Anleitung  = Frontansicht in Schritt 6 der Montageanleitung von Waveshare (2019) ausgemessen,
               Maßstab aus der Wannenbreite 42,7 mm, etwa +/- 1 mm
  Foto       = wie im Modell des ganzen Arms, etwa +/- 1 mm
"""
import json
import os
import shutil
import sys

import FreeCAD as App
import ObjectsFem
import Part
import Sketcher

V = App.Vector
NAME = "Oberarm-17257"

MASSE = [
    # Kürzel, Wert oder Formel, Einheit, Herkunft, Bedeutung
    ("L1", "80", "mm", "gemessen A2", "Bohrung S bis Bohrung E"),
    ("breite", "8", "mm", "Foto, Messplan Z5", "Breite der Schienen, Enden halbrund"),
    ("blech", "1.5", "mm", "Foto, Messplan Z6", "Blechdicke"),
    ("unten", "16", "mm", "Anleitung", "Breite über beide Schienen bei S, außen"),
    ("oben", "31.5", "mm", "Anleitung", "Breite über beide Haken bei E, außen"),
    ("haken", "17", "mm", "Anleitung", "Spitze bei E bis Unterseite der Kröpfung"),
    ("steg_a", "34", "mm", "Anleitung", "unteres Blechende bis Anfang Steg"),
    ("steg_l", "20", "mm", "Anleitung", "Länge des Stegs"),
    ("radius", "1", "mm", "angenommen", "Innenradius der Biegungen"),
    ("bohrung", "3.2", "mm", "Annahme M3, Messplan Z14", "Durchmesser der vier Bohrungen"),
    ("kraft", "2", "N", "gewählt", "Last an E, wie beim Biegestab; Messbereich des Kraftmessers"),
    ("netz", "2", "mm", "gewählt", "größte Kantenlänge der FEM-Elemente"),
]
W = "<<Masse>>.m_"                                    # L1 allein wäre in FreeCAD eine Zelladresse, daher m_L1

WERKSTOFF = {"Name": "Aluminium, Legierung unbekannt", "YoungsModulus": "70000 MPa", "PoissonRatio": "0.33",
             "Density": "2700 kg/m^3"}                # übliche Werte für Aluminium, nicht gemessen


def mass(doc, name):
    """Zahlenwert aus der Tabelle in mm oder N."""
    return float(getattr(doc.Masse, "m_" + name).getValueAs("N" if name == "kraft" else "mm"))


# ------------------------------------------------------------------ Tabelle
def tabelle(doc):
    t = doc.addObject("Spreadsheet::Sheet", "Masse")
    for i, wort in enumerate(["Kürzel", "Wert", "Herkunft", "Bedeutung"]):
        t.set(f"{'ABCD'[i]}1", wort)
        t.setStyle(f"{'ABCD'[i]}1", "bold")
    for n, (kurz, wert, einheit, herkunft, bedeutung) in enumerate(MASSE, 2):
        t.set(f"A{n}", kurz)
        t.set(f"B{n}", f"={wert} {einheit}")
        t.setAlias(f"B{n}", "m_" + kurz)
        t.set(f"C{n}", herkunft)
        t.set(f"D{n}", bedeutung)
    t.setColumnWidth("C", 190)
    t.setColumnWidth("D", 380)
    doc.recompute()
    return t


# ------------------------------------------------------------------ Skizzen
class Skizze:
    """Skizze auf einer Hauptebene. Maße heißen wie in der Tabelle und hängen als Ausdruck an ihr."""

    def __init__(self, koerper, name, ebene, tiefe=None):
        self.s = koerper.newObject("Sketcher::SketchObject", name)
        self.s.AttachmentSupport = [(next(o for o in koerper.Origin.OriginFeatures if ebene in o.Name), "")]
        self.s.MapMode = "FlatFace"
        if tiefe:
            self.s.setExpression("AttachmentOffset.Base.z", tiefe)

    def bed(self, *argumente):
        return self.s.addConstraint(Sketcher.Constraint(*argumente))

    def mass(self, name, ausdruck, art, *bezug):
        i = self.bed(art, *bezug, self._jetzt(ausdruck))
        self.s.renameConstraint(i, name)
        self.s.setExpression("Constraints." + name, ausdruck)

    def _jetzt(self, ausdruck):
        w = self.s.evalExpression(ausdruck)
        return float(getattr(w, "Value", w))

    def vieleck(self, punkte, mittig=()):
        """Geschlossener Linienzug, nur waagerechte und senkrechte Linien. Liefert die Liniennummern.
        mittig = Linien, die symmetrisch zur x-Achse liegen; das schließt „senkrecht“ schon ein."""
        n, nr = len(punkte), []
        for i in range(n):
            nr.append(self.s.addGeometry(Part.LineSegment(V(*punkte[i], 0), V(*punkte[(i + 1) % n], 0)), False))
        for i in range(n):
            self.bed("Coincident", nr[i], 2, nr[(i + 1) % n], 1)
            if i in mittig:
                self.bed("Symmetric", nr[i], 1, nr[i], 2, -1)
                continue
            waagerecht = abs(punkte[i][1] - punkte[(i + 1) % n][1]) < 1e-9
            self.bed("Horizontal" if waagerecht else "Vertical", nr[i])
        return nr

    def fertig(self):
        self.s.solve()
        if self.s.FullyConstrained is False:
            raise ValueError(f"{self.s.Name}: Skizze ist nicht vollständig bestimmt")
        return self.s


def skizze_seite(k, m):
    """Umriss einer Schiene von der Seite mit den Bohrungen S und E."""
    import math
    z = Skizze(k, "Skizze_Seite", "XZ")
    L, r, d = m("L1"), m("breite") / 2, m("bohrung") / 2
    s = z.s
    o = s.addGeometry(Part.LineSegment(V(0, r, 0), V(L, r, 0)), False)
    u = s.addGeometry(Part.LineSegment(V(L, -r, 0), V(0, -r, 0)), False)
    a = s.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), r), math.pi / 2, 3 * math.pi / 2), False)
    b = s.addGeometry(Part.ArcOfCircle(Part.Circle(V(L, 0, 0), V(0, 0, 1), r), -math.pi / 2, math.pi / 2), False)
    for p in ((o, 1, a, 1), (a, 2, u, 2), (u, 1, b, 1), (b, 2, o, 2)):
        z.bed("Tangent", *p)
    z.bed("Coincident", a, 3, -1, 1)
    z.bed("PointOnObject", b, 3, -1)
    z.bed("Horizontal", o)
    c1 = s.addGeometry(Part.Circle(V(0, 0, 0), V(0, 0, 1), d), False)
    c2 = s.addGeometry(Part.Circle(V(L, 0, 0), V(0, 0, 1), d), False)
    z.bed("Coincident", c1, 3, a, 3)
    z.bed("Coincident", c2, 3, b, 3)
    z.bed("Equal", c1, c2)
    z.mass("L1", W + "L1", "DistanceX", -1, 1, b, 3)
    z.mass("Halbmesser", W + "breite / 2", "Radius", a)
    z.mass("Bohrung", W + "bohrung", "Diameter", c1)
    return z.fertig()


def skizze_aussen(k, m):
    """Zwei Rechtecke neben dem schmalen Teil: Was hier liegt, fällt weg."""
    z = Skizze(k, "Skizze_Aussen", "XY")
    x0, x1 = -m("breite"), m("L1") + m("breite") / 2 - m("haken")
    y0, y1 = m("unten") / 2, m("oben") / 2 + 2
    li = z.vieleck([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    re = z.vieleck([(x0, -y0), (x1, -y0), (x1, -y1), (x0, -y1)])
    z.bed("Symmetric", li[0], 1, re[0], 1, -1)
    z.bed("Symmetric", li[1], 2, re[1], 2, -1)
    z.mass("Ueberstand", W + "breite", "DistanceX", li[0], 1, -1, 1)
    z.mass("Kroepfung", f"{W}L1 + {W}breite / 2 - {W}haken", "DistanceX", -1, 1, li[0], 2)
    z.mass("Unten", W + "unten", "DistanceY", re[0], 1, li[0], 1)
    z.mass("Oben", W + "oben + 4 mm", "DistanceY", re[1], 2, li[1], 2)
    return z.fertig()


def skizze_innen(k, m):
    """Freiraum zwischen den Schienen: vor dem Steg gerade, dahinter mit der Aufweitung an der Kröpfung."""
    z = Skizze(k, "Skizze_Innen", "XY")
    b, t = m("breite"), m("blech")
    ys, ye = m("unten") / 2 - t, m("oben") / 2 - t
    xa = m("steg_a") - b / 2
    xs, xk, xe = xa + m("steg_l"), m("L1") + b / 2 - m("haken") + t, m("L1") + b
    a = z.vieleck([(-b, -ys), (xa, -ys), (xa, ys), (-b, ys)], mittig=(3,))
    e = z.vieleck([(xs, ys), (xk, ys), (xk, ye), (xe, ye), (xe, -ye), (xk, -ye), (xk, -ys), (xs, -ys)], mittig=(3, 7))
    z.bed("Equal", e[0], e[6])
    z.mass("Ueberstand", W + "breite", "DistanceX", a[0], 1, -1, 1)
    z.mass("Steg_a", f"{W}steg_a - {W}breite / 2", "DistanceX", -1, 1, a[0], 2)
    z.mass("Steg_e", f"{W}steg_a - {W}breite / 2 + {W}steg_l", "DistanceX", -1, 1, e[0], 1)
    z.mass("Kroepfung", f"{W}L1 + {W}breite / 2 - {W}haken + {W}blech", "DistanceX", -1, 1, e[0], 2)
    z.mass("Ende", f"{W}L1 + {W}breite", "DistanceX", -1, 1, e[2], 2)
    z.mass("Innen_S", f"{W}unten - 2 * {W}blech", "DistanceY", a[1], 1, a[1], 2)
    z.mass("Innen_Steg", f"{W}unten - 2 * {W}blech", "DistanceY", e[7], 1, e[7], 2)
    z.mass("Innen_E", f"{W}oben - 2 * {W}blech", "DistanceY", e[3], 2, e[3], 1)
    return z.fertig()


def skizze_steg(k, m):
    """Tasche unter dem Steg; stehen bleibt oben eine Blechdicke."""
    z = Skizze(k, "Skizze_Steg", "XY", f"-{W}breite / 2")
    xa = m("steg_a") - m("breite") / 2
    xs, ys = xa + m("steg_l"), m("unten") / 2 - m("blech")
    a = z.vieleck([(xa, -ys), (xs, -ys), (xs, ys), (xa, ys)], mittig=(3,))
    z.mass("Steg_a", f"{W}steg_a - {W}breite / 2", "DistanceX", -1, 1, a[0], 1)
    z.mass("Steg_l", W + "steg_l", "DistanceX", a[0], 1, a[0], 2)
    z.mass("Innen", f"{W}unten - 2 * {W}blech", "DistanceY", a[1], 1, a[1], 2)
    return z.fertig()


# ------------------------------------------------------------------ Körper
def kanten(form, passt):
    return [f"Edge{i}" for i, k in enumerate(form.Edges, 1) if passt(k)]


def nah(a, b):
    return abs(a - b) < 1e-4


def flaeche(form, passt):
    treffer = [f"Face{i}" for i, f in enumerate(form.Faces, 1) if passt(f)]
    if len(treffer) != 1:
        raise ValueError(f"Fläche nicht eindeutig: {treffer}")
    return treffer[0]


def bohrung(form, x, seite):
    """Zylinderfläche der Bohrung bei x in der linken (+1) oder rechten (-1) Schiene."""
    def passt(f):
        return (f.Surface.TypeId == "Part::GeomCylinder" and nah(abs(f.Surface.Axis.y), 1) and nah(f.Surface.Center.x, x)
                and nah(f.Surface.Center.z, 0) and f.CenterOfMass.y * seite > 0 and abs(f.BoundBox.XLength - 2 * f.Surface.Radius) < 1e-2)   # voller Kreis, nicht das Halbrund am Ende
    return flaeche(form, passt)


def koerper(doc):
    def m(name):
        return mass(doc, name)

    k = doc.addObject("PartDesign::Body", "Oberarm")
    k.Label = "Oberarm S–E"

    def tasche(name, skizze, laenge=None):
        p = k.newObject("PartDesign::Pocket", name)
        p.Profile = skizze
        if laenge:
            p.Type, p.Reversed = "Length", True
            p.setExpression("Length", laenge)
        else:
            p.Type, p.SideType = "ThroughAll", "Symmetric"
        return p

    roh = k.newObject("PartDesign::Pad", "Rohling")
    roh.Profile = skizze_seite(k, m)
    roh.Type, roh.SideType = "Length", "Symmetric"
    roh.setExpression("Length", W + "oben")
    tasche("Aussen_frei", skizze_aussen(k, m))
    tasche("Innen_frei", skizze_innen(k, m))
    t = tasche("Unter_dem_Steg", skizze_steg(k, m), f"{W}breite - {W}blech")
    doc.recompute()

    b, d = m("breite") / 2, m("blech")
    xu, yu, yo = m("L1") + b - m("haken"), m("unten") / 2, m("oben") / 2      # xu = Unterseite der Kröpfung

    def rundung(name, vorher, orte, ausdruck):
        r = k.newObject("PartDesign::Fillet", name)
        r.Base = (vorher, kanten(vorher.Shape, orte))
        r.setExpression("Radius", ausdruck)
        doc.recompute()
        return r, len(r.Base[1])

    def senkrecht(e, x, y):
        s = e.BoundBox
        return nah(s.XLength, 0) and nah(s.YLength, 0) and nah(s.XMin, x) and nah(abs(s.YMin), y)

    def innen(e):
        s = e.BoundBox
        steg = nah(s.YLength, 0) and nah(s.ZLength, 0) and nah(abs(s.YMin), yu - d) and nah(s.ZMin, b - d) and nah(s.XLength, m("steg_l"))
        return steg or senkrecht(e, xu, yu) or senkrecht(e, xu + d, yo - d)

    r1, n1 = rundung("Biegung_innen", t, innen, W + "radius")
    r2, n2 = rundung("Biegung_aussen", r1, lambda e: senkrecht(e, xu + d, yu - d) or senkrecht(e, xu, yo), f"{W}radius + {W}blech")
    if (n1, n2) != (6, 4):
        raise ValueError(f"Biegekanten nicht gefunden: {n1} innen, {n2} außen")
    k.Tip = r2
    doc.recompute()
    form = k.Shape
    if not form.isValid() or len(form.Solids) != 1:
        raise ValueError("Körper ungültig oder nicht zusammenhängend")
    if k.ViewObject:
        k.ViewObject.ShapeColor = (0.09, 0.18, 0.55)
    return k


# ------------------------------------------------------------------ FEM
def fem(doc, k):
    """Rechte Schiene fest am Servohorn, linke Schiene drehbar auf dem Bolzen, Last an beiden Haken nach unten."""
    form, L = k.Shape, mass(doc, "L1")
    s_rechts, s_links = bohrung(form, 0, -1), bohrung(form, 0, 1)
    e_beide = (bohrung(form, L, -1), bohrung(form, L, 1))
    oben = flaeche(form, lambda f: f.Surface.TypeId == "Part::GeomPlane" and nah(f.CenterOfMass.z, mass(doc, "breite") / 2))

    a = ObjectsFem.makeAnalysis(doc, "Analyse")
    a.Label = "FEM · Last an E"
    w = ObjectsFem.makeMaterialSolid(doc, "Werkstoff")
    w.Label, w.Material = "Werkstoff · Aluminium", WERKSTOFF
    fest = ObjectsFem.makeConstraintFixed(doc, "Lager_S_rechts")
    fest.Label, fest.References = "S rechts · fest am Servohorn", [(k, s_rechts)]
    # Linke Schiene: in Zylinderkoordinaten um die Bohrungsachse nur radial gehalten, Drehung und Längsspiel frei
    achse = ObjectsFem.makeConstraintTransform(doc, "Achse_S_links")
    achse.Label, achse.TransformType, achse.References = "S links · Zylinderkoordinaten", "Cylindrical", [(k, s_links)]
    lager = ObjectsFem.makeConstraintDisplacement(doc, "Lager_S_links")
    lager.Label, lager.References = "S links · drehbar auf dem Bolzen", [(k, s_links)]
    lager.xFree, lager.xDisplacement, lager.yFree, lager.zFree = False, 0, True, True
    last = ObjectsFem.makeConstraintForce(doc, "Last_E")
    last.Label, last.References = "Last an E", [(k, e_beide)]
    last.Direction, last.Reversed = (k, [oben]), True
    last.setExpression("Force", W + "kraft")
    netz = ObjectsFem.makeMeshGmsh(doc, "Netz")
    netz.Shape, netz.ElementOrder = k, "2nd"
    netz.setExpression("CharacteristicLengthMax", W + "netz")
    loeser = ObjectsFem.makeSolverCalculiXCcxTools(doc, "CalculiX")
    loeser.AnalysisType, loeser.GeometricalNonlinearity = "static", False
    loeser.SplitInputWriter = False
    for o in (loeser, w, fest, achse, lager, last, netz):
        a.addObject(o)
    doc.recompute()
    return a


def programm(name):
    """gmsh und ccx liegen im FreeCAD-Paket neben FreeCAD selbst; sonst gilt der Suchpfad."""
    orte = [os.path.join(App.getHomePath(), "bin"), os.path.dirname(sys.executable), os.path.join(sys.prefix, "bin")]
    return next((p for p in (os.path.join(o, name) for o in orte) if os.path.isfile(p)), None) or shutil.which(name)


def rechne(doc, ordner):
    """Vernetzt, rechnet mit CalculiX im Ordner und legt das Ergebnis in die Analyse. Liefert die Kennwerte."""
    from femmesh.gmshtools import GmshTools
    from femtools import ccxtools
    einst = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/")
    for gruppe, name in (("Gmsh", "gmsh"), ("Ccx", "ccx")):
        pfad = programm(name)
        if pfad and not einst.GetGroup(gruppe).GetString(name + "BinaryPath"):
            einst.GetGroup(gruppe).SetBool("UseStandard" + name.capitalize() + "Location", False)
            einst.GetGroup(gruppe).SetString(name + "BinaryPath", pfad)
    fehler = GmshTools(doc.Netz).create_mesh()
    if doc.Netz.FemMesh.VolumeCount == 0:
        raise RuntimeError(f"Kein Netz: {fehler}")
    os.makedirs(ordner, exist_ok=True)
    f = ccxtools.FemToolsCcx(doc.Analyse, doc.CalculiX)
    f.purge_results()
    f.update_objects()
    f.setup_working_dir(ordner)
    f.setup_ccx()
    meldung = f.check_prerequisites()
    if meldung:
        raise RuntimeError(meldung)
    f.write_inp_file()
    if f.ccx_run():
        raise RuntimeError("CalculiX ist abgebrochen, siehe " + ordner)
    f.load_results()
    doc.CalculiX.WorkingDir = ""                      # sonst steht der Pfad dieses Rechners in der Datei
    for o in list(doc.Objects):                       # doppelte Ablage derselben Felder, macht die Datei nur groß
        if o.TypeId == "Fem::FemPostPipeline":
            doc.removeObject(o.Name)
        elif o.TypeId == "App::TextDocument":
            o.Label = "CalculiX · Auflagerkräfte"
        elif o.isDerivedFrom("Fem::FemResultObject"):
            o.Label, o.Mesh.Label = "Ergebnis · Last an E", "Ergebnisnetz"
    doc.recompute()
    return kennwerte(doc, f.inp_file_name)


def ergebnis(doc):
    return next(o for o in doc.Objects if o.isDerivedFrom("Fem::FemResultObject"))


def kennwerte(doc, inp):
    k, erg = doc.Oberarm, ergebnis(doc)
    form, netz = k.Shape, doc.Netz.FemMesh
    u = dict(zip(erg.NodeNumbers, erg.DisplacementVectors))
    vm = dict(zip(erg.NodeNumbers, erg.vonMises))
    knoten = netz.Nodes

    def senkung(x, seite):
        n = netz.getNodesByFace(form.getElement(bohrung(form, x, seite)))
        return -sum(u[i].z for i in n) / len(n)

    L = mass(doc, "L1")
    spitze = max(vm, key=vm.get)
    kraft = auflager(os.path.splitext(inp)[0] + ".dat")
    return {
        "masse_g": round(form.Volume * 2.7e-3, 2),
        "volumen_mm3": round(form.Volume, 2),
        "netz_mm": mass(doc, "netz"), "knoten": netz.NodeCount, "elemente": netz.VolumeCount,
        "kraft_N": mass(doc, "kraft"),
        "senkung_E_links_mm": round(senkung(L, 1), 5), "senkung_E_rechts_mm": round(senkung(L, -1), 5),
        "senkung_E_mittel_mm": round((senkung(L, 1) + senkung(L, -1)) / 2, 5),
        "vonMises_max_MPa": round(vm[spitze], 2), "vonMises_max_ort_mm": [round(c, 2) for c in knoten[spitze]],
        "auflager_N": kraft,
    }


def auflager(datei):
    """Summe der Auflagerkräfte aus der Ergebnisliste von CalculiX (fx, fy, fz)."""
    summen, zeilen = [], open(datei, encoding="ascii", errors="replace").read().splitlines()
    for i, z in enumerate(zeilen):
        if "total force" in z:
            summen.append([float(w) for w in zeilen[i + 2].split()])
    return [round(sum(s[j] for s in summen), 5) for j in range(3)] if summen else None


def studie(ordner, arbeit):
    """Netzstudie und Maßänderungen. Jeder Fall ändert nur die Tabelle, das prüft zugleich die Parametrik."""
    faelle = [("Netz 2,0", {}), ("Netz 1,2", {"netz": 1.2}), ("Netz 0,6", {"netz": 0.6}),
              ("Blech 1,0", {"blech": 1.0}), ("Blech 2,0", {"blech": 2.0}), ("Breite 7", {"breite": 7}), ("Breite 9", {"breite": 9})]
    liste = []
    for i, (fall, aendern) in enumerate(faelle):
        doc = baue()
        setze(doc, aendern)
        liste.append({"fall": fall, **{n: mass(doc, n) for n in ("blech", "breite")}, **rechne(doc, os.path.join(arbeit, str(i)))})
        App.closeDocument(doc.Name)
    with open(os.path.join(ordner, "Studie.json"), "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return liste


# ------------------------------------------------------------------ Dokument
def baue():
    doc = App.newDocument(NAME)
    tabelle(doc)
    fem(doc, koerper(doc))
    return doc


def setze(doc, aendern):
    """aendern = {"blech": 2.0} ändert Werte in der Tabelle; Körper, Lager und Last folgen."""
    namen = [zeile[0] for zeile in MASSE]
    for kurz, wert in aendern.items():
        n = namen.index(kurz)
        doc.Masse.set(f"B{n + 2}", f"={wert} {MASSE[n][2]}")
    doc.recompute()
    kaputt = [o.Label for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    if kaputt or not doc.Oberarm.Shape.isValid():
        raise ValueError(f"Diese Maße passen nicht zusammen: {aendern}, Fehler in {kaputt}")


def step_schreiben(doc, datei):
    if App.GuiUp:
        import ImportGui as schreiber
    else:
        import Import as schreiber
    schreiber.export([doc.Oberarm], datei)


if __name__ == "__main__" or (__name__ == "oberarm_modell" and "oberarm_modell.py" in " ".join(sys.argv)):
    import tempfile
    ziel = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "FEM")
    os.makedirs(ziel, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        for z in studie(ziel, temp):
            print(f"{z['fall']:10} {z['knoten']:7} Knoten  Senkung E {z['senkung_E_mittel_mm']:.4f} mm  von Mises {z['vonMises_max_MPa']:.1f} MPa")
