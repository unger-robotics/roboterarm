"""Baut den Roboterarm Waveshare 17257 als FreeCAD-Baugruppe.

Start in FreeCAD: Makro > Makros ... > diese Datei wählen > Ausführen.
Start ohne Fenster:  freecadcmd roboterarm_modell.py

Heraus kommen im Ordner darüber: Roboterarm-17257.FCStd, Roboterarm-17257.step
und Quellen/netze.json (dieselben Teile als Dreiecksnetze für Blender und Three.js).

Koordinaten: x nach vorn (Richtung Greifer), y nach links, z nach oben.
Nullpunkt ist die Drehachse auf Höhe des Tischs. Alle Maße in mm.

Herkunft der Maße:
  gemessen  = Messblatt Teil A, 11.12.2026 (doku/messungen/rc-servo-messblatt-arm.md)
  Maßbild   = Maßbild von Waveshare, übernommen aus doku/messungen/rc-servo-arm-3d.html
  Foto      = aus den Fotos in doku/images/messungen/ abgegriffen, etwa +/- 2 mm
  Normteil  = übliche Gehäusemaße dieser Servos, nicht am eigenen Teil gemessen
"""
import json
import math
import os

import FreeCAD as App
import Part

V = App.Vector

# ------------------------------------------------------------------ Maße
MASSE = [
    # Name, Wert, Herkunft, Bedeutung
    ("h0", 80.0, "gemessen A1", "Tisch bis Schulterachse S"),
    ("r0", 15.0, "gemessen A6", "Drehachse bis Schulterachse S"),
    ("L1", 80.0, "gemessen A2", "Oberarm S-E"),
    ("L2", 80.0, "gemessen A3", "Unterarm E-H"),
    ("d", 48.0, "gemessen A4", "Handgelenk H bis Greifpunkt G, waagerecht"),
    ("e", 10.0, "gemessen A5", "Handgelenk H bis Greifpunkt G, senkrecht"),
    ("k", 33.5, "gemessen A7/A9: 34 und 33, hier Mittelwert", "Kurbel S-C und Hebel E-K"),
    ("s", 80.0, "gemessen A8", "Koppelstange C-K"),
    ("platte_l", 149.6, "Maßbild", "Bodenplatte Länge"),
    ("platte_b", 80.0, "Maßbild", "Bodenplatte Breite"),
    ("platte_oben", 9.37, "Maßbild", "Oberkante Bodenplatte"),
    ("platte_vorn", 25.5, "gemessen (Kalibrierblatt)", "Vorderkante Bodenplatte vor der Drehachse"),
    ("oben_l", 60.0, "Maßbild", "obere Platte, Kantenlänge"),
    ("oben_oben", 36.2, "Maßbild", "Oberkante obere Platte"),
    ("platte_t", 3.0, "Foto", "Dicke von Bodenplatte und oberer Platte"),
    ("wanne_l", 59.8, "Maßbild", "Wanne Länge"),
    ("wanne_b", 42.7, "Maßbild", "Wanne Breite außen"),
    ("wanne_h", 49.84, "Maßbild", "Wanne Höhe"),
    ("wanne_boden", 53.5, "Maßbild", "Unterkante Wanne"),
    ("blech", 1.5, "Foto", "Blechdicke der Stangen und der Wanne"),
    ("stange_b", 9.0, "Foto", "Breite der Unterarmstangen"),
    ("schiene_b", 8.0, "Foto", "Breite von Oberarm, Koppel- und fester Stange"),
    ("stangen_y", 17.5, "Foto", "Abstand der Unterarmstangen von der Mitte"),
    ("t_x", -35.0, "Foto", "Dreieck: Bohrung T hinter E"),
    ("t_z", 18.0, "Foto", "Dreieck: Bohrung T über E"),
    ("a_x", 3.0, "Foto", "Dreieck: Bohrung A vor E"),
    ("a_z", 13.0, "Foto", "Dreieck: Bohrung A über E"),
    ("bohrung", 3.2, "Annahme M3", "Bohrungen der Gelenke"),
    ("backe_x", 15.0, "Foto", "Drehpunkte der Backen vor H"),
    ("backe_r", 9.0, "Foto", "Teilkreisradius der Backenzahnräder"),
]
M = {name: wert for name, wert, _, _ in MASSE}

# Stellung der Zeichnung: Oberarm senkrecht, Unterarm waagerecht, Greifer am Kegelhals
STELLUNG = [("drehen", 0.0, "Drehwinkel der Wanne, 0 = geradeaus, + = links"),
            ("alpha", 90.0, "Oberarm gegen die Waagerechte"),
            ("beta", 0.0, "Unterarm gegen die Waagerechte, + = nach oben"),
            ("backen", 0.0, "Öffnungswinkel je Backe, 0 = zu")]

FARBE = {"blau": (0.09, 0.18, 0.55), "stahl": (0.75, 0.77, 0.80), "messing": (0.78, 0.62, 0.28),
         "schwarz": (0.07, 0.07, 0.09), "nylon": (0.92, 0.92, 0.90), "grau": (0.30, 0.31, 0.36)}
DICHTE = {"blau": 2.70, "stahl": 7.85, "messing": 8.5, "nylon": 1.15}          # g/cm³
SERVO_MASSE = {"MG996R": 55.0, "MG90S": 13.4}                                  # g, Datenblattwerte


# ------------------------------------------------------------------ Grundformen
def box(x, y, z):
    return Part.makeBox(x[1] - x[0], y[1] - y[0], z[1] - z[0], V(x[0], y[0], z[0]))


def zyl(r, von, bis):
    von, bis = V(*von), V(*bis)
    return Part.makeCylinder(r, von.distanceToPoint(bis), von, bis - von)


def blech(punkte, y0, y1, radien=0.0):
    """Blechteil in der x-z-Ebene. punkte = [(x, z), ...]; radien = eine Zahl oder je Ecke eine."""
    n = len(punkte)
    r = radien if isinstance(radien, (list, tuple)) else [radien] * n
    kanten, ende = [], []
    for i in range(n):
        p, a, b = V(punkte[i][0], y0, punkte[i][1]), punkte[i - 1], punkte[(i + 1) % n]
        a, b = V(a[0], y0, a[1]), V(b[0], y0, b[1])
        if r[i] <= 0:
            ende.append((p, p, None))
            continue
        u, w = (a - p).normalize(), (b - p).normalize()
        halb = u.getAngle(w) / 2
        t = r[i] / math.tan(halb)
        mitte = p + (u + w).normalize() * (r[i] / math.sin(halb))
        ende.append((p + u * t, p + w * t, mitte + (p - mitte).normalize() * r[i]))
    for i in range(n):
        an, ab, bogen = ende[i]
        if bogen is not None:
            kanten.append(Part.Arc(an, bogen, ab).toShape())
        naechster = ende[(i + 1) % n][0]
        if ab.distanceToPoint(naechster) > 1e-6:
            kanten.append(Part.makeLine(ab, naechster))
    return Part.Face(Part.Wire(kanten)).extrude(V(0, y1 - y0, 0))


def stange(laenge, breite, y0, y1, anfang=0.0, ende_a=None, ende_b=None):
    """Flachstange längs x mit gerundeten Ecken, Bohrungen bei x = anfang und x = laenge."""
    a = anfang - (ende_a or breite / 2)
    b = laenge + (ende_b or breite / 2)
    h = breite / 2
    return blech([(a, -h), (b, -h), (b, h), (a, h)], y0, y1, breite * 0.38)


def bohren(koerper, orte, y0, y1, d=None):
    r = (d or M["bohrung"]) / 2
    for x, z in orte:
        koerper = koerper.cut(zyl(r, (x, y0 - 1, z), (x, y1 + 1, z)))
    return koerper


def schraube(x, z, y_kopf, y_mutter, r=1.5):
    """Gelenkschraube quer zum Arm, Kopf außen bei y_kopf, Mutter innen bei y_mutter."""
    s = 1 if y_kopf > y_mutter else -1
    k = zyl(r, (x, y_kopf, z), (x, y_mutter - s * 3.5, z)).fuse(zyl(2.4, (x, y_kopf, z), (x, y_kopf + s * 1.6, z)))
    ecken = [V(x + 3.1 * math.cos(math.radians(60 * i)), y_mutter, z + 3.1 * math.sin(math.radians(60 * i))) for i in range(7)]
    return k.fuse(Part.Face(Part.makePolygon(ecken)).extrude(V(0, -s * 2.4, 0))).removeSplitter()


# ------------------------------------------------------------------ Servos (Normteile)
def servo(typ):
    """Servo stehend: Abtriebswelle auf der z-Achse nach oben, z = 0 ist die Unterkante der Lasche.
    Die lange Seite liegt längs x, das Gehäuse reicht nach hinten (-x)."""
    if typ == "MG996R":
        l, b, unten, oben, lasche_l, lasche_t, versatz, rw, rb, hb, hw = 40.7, 19.7, 26.6, 10.6, 54.5, 2.5, 10.1, 2.9, 6.5, 1.2, 4.5
        loch, loch_b, rl = 49.5, 10.0, 2.2
    else:
        l, b, unten, oben, lasche_l, lasche_t, versatz, rw, rb, hb, hw = 22.8, 12.2, 16.0, 6.5, 32.5, 2.5, 5.9, 2.3, 5.8, 3.0, 2.8
        loch, loch_b, rl = 27.8, 0.0, 1.1
    m = -versatz
    k = box((m - l / 2, m + l / 2), (-b / 2, b / 2), (-unten, oben))
    k = k.fuse(box((m - lasche_l / 2, m + lasche_l / 2), (-b / 2, b / 2), (0, lasche_t)))
    k = k.fuse(zyl(rb, (0, 0, oben), (0, 0, oben + hb)))
    for sx in (-1, 1):
        for sy in ((-1, 1) if loch_b else (0,)):
            p = (m + sx * loch / 2, sy * loch_b / 2)
            k = k.cut(zyl(rl, (p[0], p[1], -1), (p[0], p[1], lasche_t + 1)))
    welle = zyl(rw, (0, 0, oben + hb), (0, 0, oben + hb + hw))
    return k.removeSplitter(), welle


def drehe(form, achse, winkel, ort=(0, 0, 0)):
    f = form.copy()
    f.Placement = App.Placement(V(*ort), App.Rotation(V(*achse), winkel)).multiply(f.Placement)
    return f


# ------------------------------------------------------------------ Baugruppen
def sockel():
    m = M
    vorn, hinten = m["platte_vorn"], m["platte_vorn"] - m["platte_l"]
    b, zo, t = m["platte_b"] / 2, m["platte_oben"], m["platte_t"]
    platte = box((hinten, vorn), (-b, b), (zo - t, zo))
    platte = platte.makeFillet(4, [k for k in platte.Edges if abs(k.Vertexes[0].Z - k.Vertexes[1].Z) > t / 2])
    fuesse = [(x, y) for x in (vorn - 6, hinten + 6) for y in (-b + 6, b - 6)]
    for x, y in fuesse:
        platte = platte.cut(zyl(1.6, (x, y, 0), (x, y, 20)))
    mx, h = -10.1, m["oben_l"] / 2                      # Mitte der oberen Platte = Mitte des Servos
    oz = m["oben_oben"]
    oben = box((mx - h, mx + h), (-h, h), (oz - t, oz))
    oben = oben.makeFillet(3, [k for k in oben.Edges if abs(k.Vertexes[0].Z - k.Vertexes[1].Z) > t / 2])
    oben = oben.cut(box((mx - 20.7, mx + 20.7), (-10.2, 10.2), (0, 60)))
    bolzen = [(mx + sx * (h - 5), sy * (h - 5)) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in bolzen:
        oben = oben.cut(zyl(1.6, (x, y, 0), (x, y, 60)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            oben = oben.cut(zyl(1.6, (mx + sx * 24.75, sy * 5, 0), (mx + sx * 24.75, sy * 5, 60)))
    gehaeuse, welle = servo("MG996R")
    teile = [("Bodenplatte", platte, "blau"), ("Obere Platte", oben, "blau"),
             ("Servo Achse 0 (MG996R)", drehe(gehaeuse, (0, 0, 1), 0, (0, 0, oz)), "schwarz"),
             ("Welle Achse 0", drehe(welle, (0, 0, 1), 0, (0, 0, oz)), "stahl")]
    for i, (x, y) in enumerate(fuesse):
        teile.append((f"Fuß {i + 1}", zyl(2.6, (x, y, 0), (x, y, zo - t)), "messing"))
        teile.append((f"Schraube Bodenplatte {i + 1}", zyl(2.75, (x, y, zo), (x, y, zo + 1.8)), "stahl"))
    for i, (x, y) in enumerate(bolzen):
        teile.append((f"Abstandsbolzen {i + 1}", zyl(2.6, (x, y, zo), (x, y, oz - t)), "messing"))
        teile.append((f"Schraube obere Platte {i + 1}", zyl(2.75, (x, y, oz), (x, y, oz + 1.8)), "stahl"))
    return teile


def wanne():
    m = M
    l, b, z0, h, t = m["wanne_l"] / 2, m["wanne_b"] / 2, m["wanne_boden"], m["wanne_h"], m["blech"]
    S = (m["r0"], m["h0"])
    boden = box((-l, l), (-b, b), (z0, z0 + t))
    for x, y in ((0, 6.5), (0, -6.5), (6.5, 0), (-6.5, 0)):
        boden = boden.cut(zyl(1.6, (x, y, z0 - 1), (x, y, z0 + t + 1)))
    boden = boden.cut(zyl(3.2, (0, 0, z0 - 1), (0, 0, z0 + t + 1)))
    wand = [(-l, z0), (l, z0), (l, z0 + h), (-l, z0 + h)]
    links = blech(wand, b - t, b, [0, 0, 5, 5])
    rechts = blech(wand, -b, -b + t, [0, 0, 5, 5])
    links = links.cut(zyl(7.2, (S[0], b - 5, S[1]), (S[0], b + 5, S[1])))
    rechts = rechts.cut(box((S[0] - 5.9 - 11.6, S[0] - 5.9 + 11.6), (-b - 5, -b + 5), (S[1] - 6.3, S[1] + 6.3)))
    for dx in (-10.1 - 24.75, -10.1 + 24.75):
        for dz in (-5, 5):
            links = links.cut(zyl(1.6, (S[0] + dx, b - 5, S[1] + dz), (S[0] + dx, b + 5, S[1] + dz)))
    F = (S[0] + m["t_x"], S[1] + m["t_z"])
    rechts = bohren(rechts, [F], -b, -b + t)
    koerper = boden.fuse([links, rechts]).removeSplitter()
    nabe = zyl(10, (0, 0, m["oben_oben"] + 11.8), (0, 0, z0))
    # Stütze (Teil 8) auf dem Wannenboden trägt den Bolzen, auf dem die linke Oberarmschiene läuft
    stuetze = blech([(S[0] - 6, z0 + t), (S[0] + 6, z0 + t), (S[0] + 5, S[1] + 5), (S[0] - 5, S[1] + 5)], 9.0, 10.5, [0, 0, 3, 3])
    stuetze = stuetze.fuse(box((S[0] - 6, S[0] + 6), (0, 10.5), (z0 + t, z0 + 2 * t))).removeSplitter()
    # Servo Achse 1, links außen, seit 13.12.2026 ein MG996R auf Abstandshülsen
    g1, w1 = servo("MG996R")
    ort1 = (S[0], b + 0.4 + 10.6, S[1])
    g1, w1 = (drehe(f, (1, 0, 0), 90, ort1) for f in (g1, w1))
    huelsen = None
    for dx in (-10.1 - 24.75, -10.1 + 24.75):
        for dz in (-5, 5):
            hz = zyl(3.0, (S[0] + dx, b, S[1] + dz), (S[0] + dx, ort1[1] - 2.5, S[1] + dz))
            huelsen = hz if huelsen is None else huelsen.fuse(hz)
    # Servo Achse 2, rechts außen, MG90S direkt an der Wand
    g2, w2 = servo("MG90S")
    ort2 = (S[0], -b - 2.5, S[1])
    g2, w2 = (drehe(f, (1, 0, 0), -90, ort2) for f in (g2, w2))
    return [("Wanne", koerper, "blau"), ("Alu-Nabe", nabe, "stahl"), ("Stütze (Teil 8)", stuetze, "blau"),
            ("Lagerbolzen links", zyl(1.5, (S[0], 8, S[1]), (S[0], 13.6, S[1])), "stahl"),
            ("Servo Achse 1 (MG996R)", g1, "schwarz"), ("Welle Achse 1", w1, "stahl"), ("Abstandshülsen Achse 1", huelsen, "nylon"),
            ("Servo Achse 2 (MG90S)", g2, "grau"), ("Welle Achse 2", w2, "stahl"),
            ("Schraube F", zyl(1.5, (F[0], -b - 2, F[1]), (F[0], -m["stangen_y"] + 2.6, F[1])), "stahl")]


def kurbel():
    y0, y1 = 13.4, 14.9
    k = bohren(stange(0, M["schiene_b"], y0, y1, anfang=-M["k"]), [(0, 0), (-M["k"], 0)], y0, y1)
    horn = zyl(7.0, (0, y1, 0), (0, M["wanne_b"] / 2 - M["blech"] - 0.3, 0))
    return [("Kurbel S-C", k, "blau"), ("Servohorn Achse 1", horn, "schwarz"), ("Schraube C", schraube(-M["k"], 0, 16.6, 13.4), "stahl")]


def oberarm():
    b, l, t = M["schiene_b"], M["L1"], M["blech"]
    li = bohren(stange(l, b, 11.6, 11.6 + t), [(0, 0), (l, 0)], 11.6, 13.1)
    re = bohren(stange(l, b, -11.6 - t, -11.6), [(0, 0), (l, 0)], -13.1, -11.6)
    steg = box((24, 62), (-11.6, 11.6), (-b / 2, -b / 2 + t))
    k = li.fuse([re, steg]).removeSplitter()
    horn = zyl(5.5, (0, -M["wanne_b"] / 2 + 7.0, 0), (0, -11.6 - t, 0))
    return [("Oberarm S-E", k, "blau"), ("Servohorn Achse 2", horn, "schwarz")]


def koppelstange():
    y0, y1 = 15.1, 16.6
    return [("Koppelstange C-K", bohren(stange(M["s"], M["schiene_b"], y0, y1), [(0, 0), (M["s"], 0)], y0, y1), "blau")]


def unterarm():
    y, t, b, l, k = M["stangen_y"], M["blech"], M["stange_b"], M["L2"], M["k"]
    li = bohren(stange(l, b, y - t / 2, y + t / 2, anfang=-k), [(-k, 0), (0, 0), (l, 0)], y - 1, y + 1)
    re = bohren(stange(l, b, -y - t / 2, -y + t / 2), [(0, 0), (l, 0)], -y - 1, -y + 1)
    a = y + t / 2
    return [("Lange Stange K-E-H (Teil 13)", li, "blau"), ("Kurze Stange E-H", re, "blau"),
            ("Schraube E links", schraube(0, 0, a, 11.6), "stahl"), ("Schraube E rechts", schraube(0, 0, -a, -11.6), "stahl"),
            ("Schraube K", schraube(-k, 0, a, 15.1), "stahl")]


def feste_stange():
    y, t = M["stangen_y"], M["blech"]
    s = bohren(stange(M["L1"], M["schiene_b"], -y - t / 2, -y + t / 2), [(0, 0), (M["L1"], 0)], -y - 1, -y + 1)
    return [("Feste Stange F-T", s, "blau")]


def dreieck():
    T, A, y0, y1 = (M["t_x"], M["t_z"]), (M["a_x"], M["a_z"]), -16.6, -15.1
    k = blech([(-4.5, -4.5), (4.5, -4.5), (A[0] + 4.5, A[1] + 4), (A[0] - 2, A[1] + 4.6), (T[0] + 3, T[1] + 4.2), (T[0] - 4.2, T[1] + 4.2),
               (T[0] - 4.2, T[1] - 4.2), (T[0] + 9, T[1] - 4.5), (-9, 5)], y0, y1, [2.5, 2.5, 3, 2, 2, 3, 3, 8, 9])
    k = bohren(k, [(0, 0), T, A], y0, y1)
    a = -M["stangen_y"] - M["blech"] / 2
    return [("Dreieck E-A-T", k, "blau"), ("Schraube T", schraube(*T, a, -15.1), "stahl"), ("Schraube A", schraube(*A, a, -15.1), "stahl")]


def obere_stange():
    y, t = M["stangen_y"], M["blech"]
    s = bohren(stange(M["L2"], M["stange_b"], -y - t / 2, -y + t / 2), [(0, 0), (M["L2"], 0)], -y - 1, -y + 1)
    return [("Obere Stange A-P", s, "blau")]


def hand():
    t, a = M["blech"], 16.7
    P = (M["a_x"], M["a_z"])
    boden = box((-7, 27.5), (-a, a), (-7, -7 + t))
    links = blech([(-7, -7), (27.5, -7), (27.5, 4), (-7, 4)], a - t, a, [0, 0, 2, 4])
    rechts = blech([(-7, -7), (27.5, -7), (27.5, 4), (P[0] + 6.5, 4), (P[0] + 4.5, P[1] + 4.2), (P[0] - 4.5, P[1] + 4.2), (-5, 4), (-7, 2)],
                   -a, -a + t, [0, 0, 2, 2, 3, 3, 0, 0])
    k = boden.fuse([links, rechts])
    bx, by = M["backe_x"], M["backe_r"]
    k = k.cut(box((bx - 5.9 - 11.6, bx - 5.9 + 11.6), (-by - 6.2, -by + 6.2), (-10, 0)))
    k = k.cut(zyl(1.6, (bx, by, -10), (bx, by, 0)))
    k = bohren(k, [(0, 0), (11, 0), (22.5, 0)], a - t, a)
    k = bohren(k, [(0, 0), P], -a, -a + t).removeSplitter()
    g, w = servo("MG90S")
    ort = (bx, -by, 0.5)
    g, w = (drehe(f, (1, 0, 0), 180, ort) for f in (g, w))
    aussen = M["stangen_y"] + t / 2
    huelsen = zyl(2.2, (bx - 5.9 - 13.9, -by, -5.5), (bx - 5.9 - 13.9, -by, -2)).fuse(zyl(2.2, (bx - 5.9 + 13.9, -by, -5.5), (bx - 5.9 + 13.9, -by, -2)))
    return [("Greiferplatte", k, "blau"), ("Servo Achse 3 (MG90S)", g, "grau"), ("Welle Achse 3", w, "stahl"), ("Hülsen Achse 3", huelsen, "nylon"),
            ("Lagerbolzen Backe", zyl(1.5, (bx, by, -13.5), (bx, by, -4.5)).fuse(zyl(2.6, (bx, by, -9.1), (bx, by, -7))), "stahl"),
            ("Schraube H links", schraube(0, 0, aussen, a - t), "stahl"), ("Schraube H rechts", schraube(0, 0, -aussen, -a + t), "stahl"),
            ("Schraube P", schraube(*P, -aussen, -a + t), "stahl"),
            ("Marker 10", box((bx - 21, bx + 12), (-16, 16), (17.0, 18.2)), "nylon")]


def zahnrad(r, z=14, versatz=0.0):
    m = 2 * r / z
    pts = []
    for i in range(z):
        for da, rr in ((-0.31, r - 1.1 * m), (-0.15, r + 0.85 * m), (0.15, r + 0.85 * m), (0.31, r - 1.1 * m)):
            w = 2 * math.pi * (i + versatz + da) / z
            pts.append(V(rr * math.cos(w), rr * math.sin(w), 0))
    return Part.Face(Part.makePolygon(pts + [pts[0]]))


def backe(seite):
    """Greiferbacke mit Zahnrad. Nullpunkt ist ihr Drehpunkt; gezeichnet in der Stellung „zu“."""
    r, g = M["backe_r"], M["d"] - M["backe_x"]            # g = Drehpunkt bis Greifpunkt
    z0, z1 = -M["e"] - M["blech"] / 2, -M["e"] + M["blech"] / 2
    # Umriss, x ab Greifpunkt nach vorn, y ab Mittellinie (aus dem Foto von oben, Backen zu)
    umriss = [(-g - 3, 15.4), (-4.2, 15.4), (3.3, 3.0), (-3.3, 2.7), (-7.6, 7.1), (-g + 3, 7.1)]
    pts = [V(x + g, seite * (y - r), 0) for x, y in umriss]
    if seite < 0:
        pts.reverse()
    k = Part.Face(Part.makePolygon(pts + [pts[0]]))
    rad = zahnrad(r, versatz=0.0 if seite > 0 else 0.5)
    k = k.fuse(rad).removeSplitter().extrude(V(0, 0, z1 - z0))
    k.translate(V(0, 0, z0))
    k = k.cut(zyl(1.6 if seite > 0 else 2.4, (0, 0, z0 - 1), (0, 0, z1 + 1)))
    mutter = zyl(2.75, (0, 0, z0 - 2.2), (0, 0, z0))
    return [("Backe " + ("links" if seite > 0 else "rechts"), k, "blau"), ("Mutter Backe " + ("links" if seite > 0 else "rechts"), mutter, "stahl")]


# Glied: Name, Elternglied, Teile, Ausdrücke für Lage (x, y, z) und Drehung (Achse, Winkel) aus der Tabelle
W = "<<Stellung>>."
D = "<<Masse>>.m_"          # Kürzel wie h0 sind in FreeCAD Zelladressen, daher m_h0
GLIEDER = [
    ("Sockel", None, sockel, None, None),
    ("Wanne", None, wanne, None, ((0, 0, 1), W + "drehen")),
    ("Kurbel", "Wanne", kurbel, (D + "r0", None, D + "h0"), ((0, -1, 0), W + "beta")),
    ("Oberarm", "Wanne", oberarm, (D + "r0", None, D + "h0"), ((0, -1, 0), W + "alpha")),
    ("Koppelstange", "Wanne", koppelstange, (f"{D}r0 - {D}k * cos({W}beta)", None, f"{D}h0 - {D}k * sin({W}beta)"), ((0, -1, 0), W + "alpha")),
    ("Feste Stange", "Wanne", feste_stange, (f"{D}r0 + {D}t_x", None, f"{D}h0 + {D}t_z"), ((0, -1, 0), W + "alpha")),
    ("Unterarm", "Wanne", unterarm, (f"{D}r0 + {D}L1 * cos({W}alpha)", None, f"{D}h0 + {D}L1 * sin({W}alpha)"), ((0, -1, 0), W + "beta")),
    ("Dreieck", "Wanne", dreieck, (f"{D}r0 + {D}L1 * cos({W}alpha)", None, f"{D}h0 + {D}L1 * sin({W}alpha)"), None),
    ("Obere Stange", "Wanne", obere_stange, (f"{D}r0 + {D}L1 * cos({W}alpha) + {D}a_x", None, f"{D}h0 + {D}L1 * sin({W}alpha) + {D}a_z"), ((0, -1, 0), W + "beta")),
    ("Hand", "Wanne", hand, (f"{D}r0 + {D}L1 * cos({W}alpha) + {D}L2 * cos({W}beta)", None, f"{D}h0 + {D}L1 * sin({W}alpha) + {D}L2 * sin({W}beta)"), None),
    ("Backe links", "Hand", lambda: backe(1), (D + "backe_x", D + "backe_r", None), ((0, 0, 1), W + "backen")),
    ("Backe rechts", "Hand", lambda: backe(-1), (D + "backe_x", "-" + D + "backe_r", None), ((0, 0, -1), W + "backen")),
]


# ------------------------------------------------------------------ Dokument
def tabelle(doc, name, kopf, zeilen):
    t = doc.addObject("Spreadsheet::Sheet", name)
    for i, wort in enumerate(kopf):
        t.set(f"{chr(65 + i)}1", wort)
        t.setStyle(f"{chr(65 + i)}1", "bold")
    for n, zeile in enumerate(zeilen, 2):
        alias, wert, *rest = zeile
        t.set(f"A{n}", alias)
        t.set(f"B{n}", f"={wert}" + (" mm" if name == "Masse" else " deg"))
        t.setAlias(f"B{n}", ("m_" if name == "Masse" else "") + alias)
        for i, wort in enumerate(rest):
            t.set(f"{chr(67 + i)}{n}", wort)
    return t


def baue(ziel, name="Roboterarm-17257"):
    doc = App.newDocument(name)
    tabelle(doc, "Stellung", ["Winkel", "Wert", "Bedeutung"], STELLUNG)
    tabelle(doc, "Masse", ["Zeichen", "Wert", "Herkunft", "Bedeutung"], MASSE)
    doc.recompute()
    glied, netze, bericht = {}, [], []
    for gname, eltern, machen, lage, drehung in GLIEDER:
        g = doc.addObject("App::Part", "Glied_" + gname.replace(" ", "_").replace("ß", "ss"))
        g.Label = gname
        glied[gname] = g
        if eltern:
            glied[eltern].addObject(g)
        if drehung:
            g.Placement = App.Placement(V(), App.Rotation(V(*drehung[0]), 1e-3))
            g.setExpression("Placement.Rotation.Angle", drehung[1])
        for achse, ausdruck in zip("xyz", lage or ()):
            if ausdruck:
                g.setExpression("Placement.Base." + achse, ausdruck)
        eintrag = {"name": gname, "eltern": eltern, "teile": []}
        for tname, form, farbe in machen():
            o = doc.addObject("Part::Feature", "T_" + "".join(c if c.isascii() and c.isalnum() else "_" for c in tname))
            o.Label, o.Shape = tname, form
            if o.ViewObject:
                o.ViewObject.ShapeColor = FARBE[farbe]
            g.addObject(o)
            if not form.isValid() or form.Volume <= 0:
                raise ValueError(f"{tname}: Körper ungültig")
            art = next((k for k in SERVO_MASSE if k in tname), None)
            masse = SERVO_MASSE[art] if art else form.Volume / 1000 * DICHTE.get(farbe, 1.2)
            if tname == "Marker 10":
                masse = 0.8
            sp = form.CenterOfGravity if hasattr(form, "CenterOfGravity") else form.CenterOfMass
            punkte, dreiecke = form.tessellate(0.12)
            eintrag["teile"].append({"name": tname, "farbe": farbe, "masse_g": round(masse, 3), "sp": [round(c, 3) for c in sp],
                                     "p": [round(c, 3) for p in punkte for c in p], "i": [i for d in dreiecke for i in d]})
            bericht.append((gname, tname, farbe, form.Volume / 1000, masse))
        netze.append(eintrag)
    doc.recompute()
    os.makedirs(os.path.join(ziel, "Quellen"), exist_ok=True)
    with open(os.path.join(ziel, "Quellen", "netze.json"), "w", encoding="utf-8") as f:
        json.dump({"masse": M, "herkunft": {n: h for n, _, h, _ in MASSE}, "farben": FARBE, "glieder": netze}, f, ensure_ascii=False, separators=(",", ":"))
    doc.saveAs(os.path.join(ziel, name + ".FCStd"))
    return doc, bericht


def alle_teile(doc):
    """Alle Einzelteile mit ihrer Lage im Raum: [(Glied, Teil, Form)]."""
    raus = []
    for o in doc.Objects:
        if o.TypeId == "Part::Feature":
            f = o.Shape.copy()
            f.Placement = o.getGlobalPlacement()
            raus.append((o.getParentGeoFeatureGroup().Label, o.Label, f))
    return raus


def step_schreiben(doc, datei):
    # Mit Fenster schreibt ImportGui die Farben mit, ohne Fenster nur die Form.
    # RootObjects taugt hier nicht: Sobald eine Zeichnung auf die Glieder verweist, ist die Liste leer.
    if App.GuiUp:
        import ImportGui as ausgabe
    else:
        import Import as ausgabe
    ausgabe.export([o for o in doc.Objects if o.TypeId == "App::Part" and o.getParentGeoFeatureGroup() is None], datei)


if __name__ == "__main__" or (__name__ == "roboterarm_modell" and "roboterarm_modell.py" in " ".join(__import__("sys").argv)):
    ordner = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dokument, liste = baue(ordner)
    step_schreiben(dokument, os.path.join(ordner, "Roboterarm-17257.step"))
    summe = 0
    for g, t, f, vol, m in liste:
        summe += m
    print(f"Fertig: {len(liste)} Teile, zusammen etwa {summe:.0f} g ohne Kabel und Elektronik")
