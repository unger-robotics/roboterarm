"""Roboterarm (Waveshare 17257) in Blender bauen und animieren: Kegel greifen und sortieren.

Start: Blender öffnen > Reiter "Scripting" > "Open" > diese Datei > Dreieck (Run Script).
Danach die Maus über die 3D-Ansicht halten und die Leertaste drücken.

Das Skript legt eine eigene Szene "Roboterarm" an. Deine übrigen Szenen bleiben unberührt.
Getestet mit Blender 5.3.1.

Stand der Maße: Die Armmaße sind SCHÄTZWERTE aus Fotos (etwa +/- 3 mm), übernommen aus
rc-servo-arm-3d.html vom 10.12.2026. Trag deine Messwerte A1 bis A9 unten ein.
Das ist eine Animation: Schwerkraft, Servokraft und Spiel kommen darin nicht vor.
"""
import bpy
from math import acos, atan2, cos, degrees, hypot, pi, radians, sin
from pathlib import Path

# ---------------------------------------------------------------- Einstellungen
H0, R0 = 75, 18          # A1 Tisch bis Schulterachse, A6 Drehachse bis Schulterachse (mm)
L1, L2 = 86, 86          # A2 Oberarm, A3 Unterarm (mm)
D, E = 48, 8             # A4 und A5: Handgelenk bis Greifpunkt, waagerecht und nach unten (mm)
KURBEL = 34              # A7 und A9: Kurbel und hinterer Hebel, hier gleich lang (mm)

# Bereiche der Gelenke in Grad, aus den Endanschlägen vom 10.12.2026 umgerechnet.
# Unterarm: Messung noch mit dem MG90S. Nach dem Servotausch vom 13.12. neu eintragen.
GRENZEN = {"Drehen": (16, 168), "Oberarm": (18, 146), "Unterarm": (-82, 4.5)}

GREIFHOEHE = 16          # Hals des Spielkegels über dem Tisch (mm)
FAHRHOEHE = 62           # so hoch fährt der Greifpunkt über die Kegel (mm)
OFFEN, ZU = 30, 5.6      # Backenabstand (mm)
RADIUS = 172             # Abstand Drehachse bis Kegel (mm)

# Name, Farbe, Winkel am Start, Winkel am Ziel (90 Grad = geradeaus)
KEGEL = [
    ("rot",  "#E5383B", 74, 146),
    ("blau", "#2F6BFF", 106, 34),
]
ZONEN = [("Zone A", 146), ("Zone B", 34)]

BILDRATE = 24
FILM = Path.home() / "Desktop" / "roboterarm.mp4"
MM = 0.1                 # 1 mm im Modell = 0,1 Blender-Einheiten
SZENE = "Roboterarm"


# ---------------------------------------------------------------- Rechnen: Punkt -> Gelenkwinkel
def gelenkwinkel(winkel, radius, hoehe):
    """Rückwärtsrechnung (inverse Kinematik).

    Gegeben ist, wo der Greifpunkt hin soll. Gesucht sind die Winkel der Gelenke.
    Oberarm und Unterarm bilden mit der Strecke Schulter-Handgelenk ein Dreieck,
    der Rest ist der Kosinussatz.
    """
    x = radius - R0 - D              # Handgelenk von der Schulter aus, nach vorn
    z = hoehe + E - H0               # Handgelenk von der Schulter aus, nach oben
    strecke = hypot(x, z)
    if strecke > L1 + L2 or strecke < abs(L1 - L2):
        raise ValueError(f"Punkt bei {radius} mm, Höhe {hoehe} mm ist nicht erreichbar.")
    ecke = acos((L1**2 + strecke**2 - L2**2) / (2 * L1 * strecke))
    oberarm = atan2(z, x) + ecke
    unterarm = atan2(z - L1 * sin(oberarm), x - L1 * cos(oberarm))
    werte = {"Drehen": winkel, "Oberarm": degrees(oberarm), "Unterarm": degrees(unterarm)}
    for achse, wert in werte.items():
        unten, oben = GRENZEN[achse]
        if not unten <= wert <= oben:
            raise ValueError(f"{achse} = {wert:.1f} Grad liegt außerhalb von {unten} bis {oben}.")
    return werte


# ---------------------------------------------------------------- Formen
def netz(name, ecken, flaechen):
    n = bpy.data.meshes.new(name)
    n.from_pydata([(x * MM, y * MM, z * MM) for x, y, z in ecken], [], flaechen)
    n.update()
    return n


def quader(name, x, y, z):
    """Quader aus drei Bereichen, zum Beispiel x=(0, 86)."""
    ecken = [(a, b, c) for a in x for b in y for c in z]
    return netz(name, ecken, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])


def drehteil(name, profil, n=48):
    """Dreht ein Profil aus (Radius, Höhe) um die Hochachse, wie auf der Drehbank."""
    ecken = [(r * cos(2*pi*i/n), r * sin(2*pi*i/n), z) for r, z in profil for i in range(n)]
    flaechen = [(k*n + i, k*n + (i+1) % n, (k+1)*n + (i+1) % n, (k+1)*n + i)
                for k in range(len(profil) - 1) for i in range(n)]
    letzte = (len(profil) - 1) * n
    flaechen += [tuple(reversed(range(n))), tuple(range(letzte, letzte + n))]
    return netz(name, ecken, flaechen)


def platte(name, umriss, y):
    """Blech: Umriss in der Ebene (nach vorn, nach oben), Dicke quer dazu von y[0] bis y[1]."""
    n = len(umriss)
    ecken = [(a, y[0], b) for a, b in umriss] + [(a, y[1], b) for a, b in umriss]
    flaechen = [(i, (i+1) % n, n + (i+1) % n, n + i) for i in range(n)]
    flaechen += [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    return netz(name, ecken, flaechen)


def stange(name, laenge, breite, y, anfang=0):
    """Flachstange mit runden Enden von x=anfang bis x=laenge."""
    r = breite / 2
    rechts = [(laenge + r * cos(w), r * sin(w)) for w in [radians(-90 + 15*i) for i in range(13)]]
    links = [(anfang + r * cos(w), r * sin(w)) for w in [radians(90 + 15*i) for i in range(13)]]
    return platte(name, rechts + links, y)


def kegelform(name):
    """Spielkegel 24 x 12 mm. Nullpunkt ist der Hals, dort greift der Greifer."""
    kugel = [(4 * sin(radians(w)), 20 - 4 * cos(radians(w))) for w in range(50, 180, 10)]
    profil = [(5.6, 0), (6, 0.5), (6, 1.5), (4.6, 6), (3.5, 11), (2.8, 16)] + kugel + [(0.1, 24)]
    return drehteil(name, [(r, z - GREIFHOEHE) for r, z in profil])


# ---------------------------------------------------------------- Hilfen für Blender
def neue_szene(name):
    """Legt die Szene frisch an, damit du das Skript beliebig oft starten kannst."""
    neu = bpy.data.scenes.new(name + "_neu")
    alt = bpy.data.scenes.get(name)
    if bpy.context.window:
        bpy.context.window.scene = neu
    if alt:
        for objekt in list(alt.collection.all_objects):
            bpy.data.objects.remove(objekt, do_unlink=True)
        bpy.data.scenes.remove(alt)
    neu.name = name
    return neu


def farbe(hexwert):
    """Wandelt eine Webfarbe in Blenders lineare Farbwerte um."""
    werte = [int(hexwert[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return [w / 12.92 if w <= 0.04045 else ((w + 0.055) / 1.055) ** 2.4 for w in werte] + [1.0]


def material(name, hexwert, metall=1.0, rauheit=0.35, leuchten=0.0):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:                # nötig bei älteren Versionen
        m.use_nodes = True
    bsdf = next(k for k in m.node_tree.nodes if k.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = farbe(hexwert)
    bsdf.inputs["Metallic"].default_value = metall
    bsdf.inputs["Roughness"].default_value = rauheit
    if leuchten:
        bsdf.inputs["Emission Color"].default_value = farbe(hexwert)
        bsdf.inputs["Emission Strength"].default_value = leuchten
    return m


def objekt(szene, name, daten, ort=(0, 0, 0), mat=None, eltern=None, fase=0.0):
    o = bpy.data.objects.new(name, daten)
    szene.collection.objects.link(o)
    o.location = [k * MM for k in ort]
    if mat:
        daten.materials.append(mat)
    if eltern:
        o.parent = eltern
    if fase:                                # kleine Fase, damit Kanten Licht fangen
        b = o.modifiers.new("Fase", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = fase * MM, 2, "ANGLE", radians(50)
    return o


def interpolation(objekt_mit_animation, art):
    """BEZIER = weich anfahren und bremsen, CONSTANT = springen."""
    aktion = objekt_mit_animation.animation_data.action
    if hasattr(aktion, "layers") and len(aktion.layers):
        kurven = [k for ebene in aktion.layers for streifen in ebene.strips
                  for beutel in streifen.channelbags for k in beutel.fcurves]
    else:
        kurven = aktion.fcurves
    for kurve in kurven:
        for punkt in kurve.keyframe_points:
            punkt.interpolation = art
            punkt.handle_left_type = punkt.handle_right_type = "AUTO_CLAMPED"
        kurve.update()


def film_einstellen(szene, pfad, letztes_bild):
    szene.frame_start, szene.frame_end = 1, letztes_bild
    szene.render.fps = BILDRATE
    szene.render.resolution_x, szene.render.resolution_y = 1280, 720
    for motor in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):   # Name hängt von der Version ab
        try:
            szene.render.engine = motor
            break
        except TypeError:
            continue
    bild = szene.render.image_settings
    if hasattr(bild, "media_type"):
        bild.media_type = "VIDEO"
    bild.file_format = "FFMPEG"
    szene.render.ffmpeg.format = "MPEG4"
    szene.render.ffmpeg.codec = "H264"
    szene.render.filepath = str(pfad)


def licht(szene, name, ort, staerke, groesse, ziel):
    daten = bpy.data.lights.new(name, "AREA")
    daten.energy, daten.size = staerke, groesse
    o = objekt(szene, name, daten, ort)
    ausrichten(o, ziel)


def ausrichten(o, ziel):
    k = o.constraints.new("TRACK_TO")
    k.target, k.track_axis, k.up_axis = ziel, "TRACK_NEGATIVE_Z", "UP_Y"


def ansicht_einrichten():
    """Schaltet die 3D-Ansicht auf Kamera und Materialfarben."""
    if not bpy.context.window:
        return
    for fenster in bpy.context.window_manager.windows:
        for bereich in fenster.screen.areas:
            if bereich.type == "VIEW_3D":
                raum = bereich.spaces.active
                raum.shading.type = "MATERIAL"
                raum.region_3d.view_perspective = "CAMERA"


# ---------------------------------------------------------------- Aufbau des Arms
def gelenk(szene, name, eltern, ort, steuerung, formel, achse=1):
    """Leeres Objekt als Drehpunkt. Seine Drehung kommt aus einer Formel mit den Reglern
    d = Drehen, o = Oberarm, u = Unterarm (in Grad)."""
    g = objekt(szene, name, None, ort, eltern=eltern)
    g.empty_display_size = 0.6
    if formel:
        formel_anlegen(g, "rotation_euler", achse, steuerung, formel)
    return g


def formel_anlegen(ziel, eigenschaft, index, steuerung, formel):
    treiber = ziel.driver_add(eigenschaft, index).driver
    treiber.type = "SCRIPTED"
    for kurz, regler in (("d", "Drehen"), ("o", "Oberarm"), ("u", "Unterarm"), ("w", "Greifer")):
        v = treiber.variables.new()
        v.name = kurz
        v.targets[0].id = steuerung
        v.targets[0].data_path = f'["{regler}"]'
    treiber.expression = formel


def baue_arm(szene, st):
    alu = material("Alu", "#B8C4D0", rauheit=0.35)
    dunkel = material("Servo", "#1C2B3D", metall=0, rauheit=0.5)
    orange = material("Wanne", "#FF8A3D", metall=0.3)
    cyan = material("Oberarm", "#22C8E6", metall=0.3)
    gruen = material("Unterarm", "#2FD873", metall=0.3)
    blau = material("Greifer", "#8FA8FF", metall=0.3)

    objekt(szene, "Grundplatte", quader("Grundplatte", (-48, 48), (-48, 48), (0, 4)), mat=alu, fase=0.6)
    objekt(szene, "Sockel", drehteil("Sockel", [(30, 4), (30, 42), (26, 45)]), mat=dunkel, fase=0.5)

    # Kette: Wanne > Schulter > Ellbogen > Unterarm > Handgelenk > Greifpunkt
    wanne = gelenk(szene, "Achse 0 Drehen", None, (0, 0, 0), st, "radians(d)", achse=2)
    objekt(szene, "Wannenboden", quader("Wannenboden", (-24, 40), (-28, 28), (46, 49)), mat=orange, eltern=wanne, fase=0.5)
    for y in (-28, 25):
        objekt(szene, "Wannenwand", platte("Wannenwand", [(-24, 46), (40, 46), (32, 88), (-6, 88)], (y, y + 3)),
               mat=orange, eltern=wanne, fase=0.4)
        aussen = (y - 14, y) if y < 0 else (y + 3, y + 17)
        objekt(szene, "Servo", quader("Servo", (R0 - 17, R0 + 7), aussen, (H0 - 7, H0 + 7)),
               mat=dunkel, eltern=wanne, fase=0.6)

    schulter = gelenk(szene, "Achse 2 Oberarm", wanne, (R0, 0, H0), st, "-radians(o)")
    for y in (-13, 10):
        objekt(szene, "Oberarm", stange("Oberarm", L1, 13, (y, y + 3)), mat=cyan, eltern=schulter, fase=0.4)
    objekt(szene, "Querbolzen", quader("Querbolzen", (38, 44), (-10, 10), (-3, 3)), mat=alu, eltern=schulter, fase=0.5)

    # Der Ellbogen dreht die Neigung des Oberarms zurück und bleibt dadurch aufrecht.
    # Genau das macht am echten Arm die Parallelführung.
    ellbogen = gelenk(szene, "Ellbogen", schulter, (L1, 0, 0), st, "radians(o)")
    unterarm = gelenk(szene, "Achse 1 Unterarm", ellbogen, (0, 0, 0), st, "-radians(u)")
    for y in (-9, 6):
        objekt(szene, "Unterarm", stange("Unterarm", L2, 11, (y, y + 3), anfang=-KURBEL if y > 0 else 0),
               mat=gruen, eltern=unterarm, fase=0.4)
    handgelenk = gelenk(szene, "Handgelenk", unterarm, (L2, 0, 0), st, "radians(u)")

    # Links: Kurbel und Koppelstange, damit kippt Achse 1 den Unterarm
    kurbel = gelenk(szene, "Kurbelgelenk", wanne, (R0, 0, H0), st, "-radians(u)")
    objekt(szene, "Kurbel", stange("Kurbel", 0, 11, (19, 22), anfang=-KURBEL), mat=gruen, eltern=kurbel, fase=0.4)
    koppel = gelenk(szene, "Koppelgelenk", kurbel, (-KURBEL, 0, 0), st, "radians(u) - radians(o)")
    objekt(szene, "Koppelstange", stange("Koppelstange", L1, 7, (15, 18)), mat=gruen, eltern=koppel, fase=0.4)

    # Rechts: Parallelführung, sie hält den Greifer waagerecht
    objekt(szene, "Stütze", platte("Stuetze", [(-22, 49), (-6, 49), (-9, 95), (-19, 95)], (-21, -18)),
           mat=alu, eltern=wanne, fase=0.4)
    fest = gelenk(szene, "Feste Stange", wanne, (R0 - 32, 0, H0 + 16), st, "-radians(o)")
    objekt(szene, "Feste Stange Blech", stange("Feste Stange", L1, 6, (-18, -16)), mat=alu, eltern=fest, fase=0.3)
    objekt(szene, "Dreieck", platte("Dreieck", [(-35, 13), (3, -4), (6, 14), (-33, 20)], (-16, -14)),
           mat=alu, eltern=ellbogen, fase=0.3)
    oben = gelenk(szene, "Obere Stange", ellbogen, (2, 0, 11), st, "-radians(u)")
    objekt(szene, "Obere Stange Blech", stange("Obere Stange", L2, 6, (-18, -16)), mat=alu, eltern=oben, fase=0.3)

    # Greifer
    objekt(szene, "Handplatte", platte("Handplatte", [(-5, -12), (24, -12), (24, -4), (7, 16), (-4, 16)], (-14, -11)),
           mat=blau, eltern=handgelenk, fase=0.4)
    objekt(szene, "Greiferträger", quader("Greifertraeger", (-4, 26), (-20, 20), (-13, -10)), mat=blau, eltern=handgelenk, fase=0.4)
    objekt(szene, "Greiferservo", quader("Greiferservo", (-2, 21), (-6, 6), (-10, 12)), mat=dunkel, eltern=handgelenk, fase=0.5)
    for seite, name in ((1, "Backe links"), (-1, "Backe rechts")):
        backe = objekt(szene, name, platte_oben(name, [(20, 0), (30, 0), (56, 0), (56, 3), (40, 5), (26, 11), (20, 11)], seite,
                       (-E - 1.6, -E + 1.6)), mat=blau, eltern=handgelenk, fase=0.3)
        formel_anlegen(backe, "location", 1, st, f"{seite} * w / 2 * {MM}")
    return gelenk(szene, "Greifpunkt", handgelenk, (D, 0, -E), st, None)


def platte_oben(name, umriss, seite, z):
    """Blech, von oben gesehen gezeichnet. seite = -1 spiegelt es."""
    punkte = [(x, seite * y) for x, y in umriss]
    if seite < 0:
        punkte.reverse()
    n = len(punkte)
    ecken = [(x, y, z[0]) for x, y in punkte] + [(x, y, z[1]) for x, y in punkte]
    flaechen = [(i, (i+1) % n, n + (i+1) % n, n + i) for i in range(n)]
    flaechen += [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    return netz(name, ecken, flaechen)


# ---------------------------------------------------------------- Bewegung
def auf_kreis(winkel, hoehe):
    return (RADIUS * cos(radians(winkel)), RADIUS * sin(radians(winkel)), hoehe)


def fahrplan():
    """Liste der Stellungen: (Bild, Winkel, Höhe, Backenabstand).
    Zwischen zwei Stellungen rechnet Blender die Bewegung selbst."""
    bild, plan, griffe = 1, [], []

    def fahre(dauer, winkel, hoehe, greifer):
        nonlocal bild
        bild += dauer
        plan.append((bild, winkel, hoehe, greifer))
        return bild

    fahre(0, 90, FAHRHOEHE + 25, OFFEN)
    fahre(8, 90, FAHRHOEHE + 25, OFFEN)
    for name, _, start, ziel in KEGEL:
        fahre(20, start, FAHRHOEHE, OFFEN)
        fahre(16, start, GREIFHOEHE, OFFEN)
        zu = fahre(9, start, GREIFHOEHE, ZU)
        fahre(14, start, FAHRHOEHE, ZU)
        fahre(26, ziel, FAHRHOEHE, ZU)
        ab = fahre(16, ziel, GREIFHOEHE, ZU)
        fahre(9, ziel, GREIFHOEHE, OFFEN)
        fahre(14, ziel, FAHRHOEHE, OFFEN)
        griffe.append((name, zu, ab))
    fahre(26, 90, FAHRHOEHE + 25, OFFEN)
    fahre(10, 90, FAHRHOEHE + 25, OFFEN)
    return plan, griffe


def baue():
    szene = neue_szene(SZENE)

    # Vier Regler. Sie stehen in Blender in der Seitenleiste (Taste N > Item > Custom Properties).
    st = objekt(szene, "Steuerung", None, (0, 0, 0))
    bereiche = {**GRENZEN, "Greifer": (1, 55)}
    for regler, wert in (("Drehen", 90.0), ("Oberarm", 90.0), ("Unterarm", 0.0), ("Greifer", 28.0)):
        st[regler] = wert
        unten, oben = bereiche[regler]
        st.id_properties_ui(regler).update(min=float(unten), max=float(oben), soft_min=float(unten), soft_max=float(oben))
    greifpunkt = baue_arm(szene, st)

    # Tisch, Zonen und Kegel
    objekt(szene, "Tisch", drehteil("Tisch", [(900, -4), (900, 0)], 96), mat=material("Tisch", "#16263A", metall=0, rauheit=0.6))
    hell = material("Zonen", "#00C8E6", metall=0, leuchten=0.4)
    for name, winkel in ZONEN:
        objekt(szene, name, drehteil(name, [(27, 0.05), (27, 0.5), (24.5, 0.5), (24.5, 0.05)]), auf_kreis(winkel, 0), hell)
        schrift = bpy.data.curves.new(name, "FONT")
        schrift.body, schrift.size, schrift.align_x, schrift.align_y = name, 14 * MM, "CENTER", "CENTER"
        x, y, _ = auf_kreis(winkel, 0)
        s = objekt(szene, name + " Schrift", schrift, (x, y + 38, 0.6), hell)
        s.rotation_euler.z = pi

    # Bewegung der Regler
    plan, griffe = fahrplan()
    for bild, winkel, hoehe, greifer in plan:
        for regler, wert in {**gelenkwinkel(winkel, RADIUS, hoehe), "Greifer": greifer}.items():
            st[regler] = float(wert)
            st.keyframe_insert(f'["{regler}"]', frame=bild)
    interpolation(st, "BEZIER")

    # Kegel: hängt vom Greifen bis zum Loslassen am Greifpunkt
    for (name, hexwert, start, ziel), (_, zu, ab) in zip(KEGEL, griffe):
        k = objekt(szene, f"Kegel {name}", kegelform(name), auf_kreis(start, GREIFHOEHE),
                   material(f"Kegel {name}", hexwert, metall=0, rauheit=0.3))
        for flaeche in k.data.polygons:
            flaeche.use_smooth = len(flaeche.vertices) == 4
        halt = k.constraints.new("COPY_LOCATION")
        halt.name, halt.target = "Gegriffen", greifpunkt
        for bild, ort, folgt in ((1, start, 0), (zu, start, 1), (ab, ziel, 0)):
            k.location = [w * MM for w in auf_kreis(ort, GREIFHOEHE)]
            halt.influence = folgt
            k.keyframe_insert("location", frame=bild)
            halt.keyframe_insert("influence", frame=bild)
        interpolation(k, "CONSTANT")

    # Kamera, Licht, Hintergrund
    ziel = objekt(szene, "Blickpunkt", None, (2, 92, 72))
    kamera = objekt(szene, "Kamera", bpy.data.cameras.new("Kamera"), (190, 690, 370))
    kamera.data.lens = 57
    ausrichten(kamera, ziel)
    szene.camera = kamera
    licht(szene, "Licht vorn", (320, 380, 360), 26000, 18, ziel)
    licht(szene, "Licht links", (-380, 260, 300), 14000, 18, ziel)
    licht(szene, "Licht hinten", (0, -320, 380), 16000, 14, ziel)
    welt = bpy.data.worlds.new("Roboterarm-Welt")
    if welt.node_tree is None:
        welt.use_nodes = True
    hintergrund = next(k for k in welt.node_tree.nodes if k.type == "BACKGROUND")
    hintergrund.inputs["Color"].default_value = farbe("#24384F")
    hintergrund.inputs["Strength"].default_value = 0.8
    szene.world = welt

    film_einstellen(szene, FILM, plan[-1][0])
    ansicht_einrichten()
    print(f"Fertig: {len(KEGEL)} Kegel, {plan[-1][0]} Bilder, {plan[-1][0] / BILDRATE:.1f} s")
    return szene


if __name__ == "__main__":
    baue()
