"""Zahnradpaar in Blender bauen und animieren.

Start: Blender öffnen > Reiter "Scripting" > "Open" > diese Datei > Dreieck (Run Script).
Danach die Maus über die 3D-Ansicht halten und die Leertaste drücken.

Das Skript legt eine eigene Szene "Getriebe" an. Deine übrigen Szenen bleiben unberührt.
Getestet mit Blender 5.3.1.
"""
import bpy
from math import acos, cos, pi, radians, sin, tan
from pathlib import Path

# ---------------------------------------------------------------- Einstellungen
Z1 = 18                  # Zähne am Antrieb
Z2 = 36                  # Zähne am Abtrieb
MODUL = 2.0              # Modul in mm, bestimmt die Zahngröße
BREITE = 12.0            # Zahnbreite in mm
SPIEL = 0.10             # Flankenspiel je Rad in mm
UMDREHUNGEN = 1          # Umdrehungen des Abtriebs im ganzen Film
SEKUNDEN = 8             # Länge des Films
BILDRATE = 24            # Bilder je Sekunde
FILM = Path.home() / "Desktop" / "getriebe.mp4"

EINGRIFFSWINKEL = radians(20)   # üblicher Wert bei Evolventenverzahnung
MM = 0.1                        # 1 mm im Modell = 0,1 Blender-Einheiten
SZENE = "Getriebe"


# ---------------------------------------------------------------- Zahnform
def involut(winkel):
    """Evolventenfunktion: sagt, wie weit sich die Flanke vom Grundkreis wegdreht."""
    return tan(winkel) - winkel


def zahnrad_umriss(z):
    """Umriss eines Stirnrads als Punktliste in mm, Zahn 0 zeigt nach rechts (+x)."""
    r = MODUL * z / 2                      # Teilkreis: hier rollen die Räder aufeinander ab
    r_kopf = r + MODUL
    r_fuss = r - 1.25 * MODUL
    r_grund = r * cos(EINGRIFFSWINKEL)     # ab hier beginnt die Evolvente
    halb = pi / (2 * z) - SPIEL / (2 * r)  # halbe Zahndicke am Teilkreis als Winkel

    def halbe_dicke(radius):
        a = acos(r_grund / radius) if radius > r_grund else 0.0
        return halb + involut(EINGRIFFSWINKEL) - involut(a)

    start = max(r_fuss, r_grund)
    flanke = [start + (r_kopf - start) * i / 8 for i in range(9)]
    if r_fuss < r_grund:
        flanke.insert(0, r_fuss)

    punkte = []
    for zahn in range(z):
        mitte = 2 * pi * zahn / z
        punkte += [(radius, mitte - halbe_dicke(radius)) for radius in flanke]
        punkte += [(radius, mitte + halbe_dicke(radius)) for radius in reversed(flanke)]
    return [(radius * cos(w), radius * sin(w)) for radius, w in punkte]


def zahnrad_netz(name, z, bohrung):
    """Macht aus dem Umriss einen Körper mit Bohrung."""
    aussen = zahnrad_umriss(z)
    n = len(aussen)
    versatz = -pi / z
    innen = [(bohrung * cos(versatz + 2 * pi * i / n), bohrung * sin(versatz + 2 * pi * i / n))
             for i in range(n)]
    h = BREITE / 2
    ecken = ([(x, y, -h) for x, y in aussen] + [(x, y, h) for x, y in aussen]
             + [(x, y, -h) for x, y in innen] + [(x, y, h) for x, y in innen])
    flaechen = []
    for i in range(n):
        j = (i + 1) % n
        flaechen.append((i, j, n + j, n + i))                          # Zahnflanken
        flaechen.append((2*n + j, 2*n + i, 3*n + i, 3*n + j))          # Bohrung
        flaechen.append((n + i, n + j, 3*n + j, 3*n + i))              # Oberseite
        flaechen.append((j, i, 2*n + i, 2*n + j))                      # Unterseite
    netz = bpy.data.meshes.new(name)
    netz.from_pydata([(x * MM, y * MM, zz * MM) for x, y, zz in ecken], [], flaechen)
    netz.update()
    return netz


def zylinder_netz(name, radius, hoehe, n=64):
    kreis = [(radius * cos(2*pi*i/n), radius * sin(2*pi*i/n)) for i in range(n)]
    ecken = [(x, y, -hoehe/2) for x, y in kreis] + [(x, y, hoehe/2) for x, y in kreis]
    flaechen = [(i, (i+1) % n, n + (i+1) % n, n + i) for i in range(n)]
    flaechen += [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    netz = bpy.data.meshes.new(name)
    netz.from_pydata([(x * MM, y * MM, z * MM) for x, y, z in ecken], [], flaechen)
    netz.update()
    return netz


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


def linear(objekt_mit_animation):
    """Stellt gleichmäßige Drehzahl ein. Ohne das würde Blender anfahren und abbremsen."""
    aktion = objekt_mit_animation.animation_data.action
    if hasattr(aktion, "layers") and len(aktion.layers):
        kurven = [k for ebene in aktion.layers for streifen in ebene.strips
                  for beutel in streifen.channelbags for k in beutel.fcurves]
    else:
        kurven = aktion.fcurves
    for kurve in kurven:
        for punkt in kurve.keyframe_points:
            punkt.interpolation = "LINEAR"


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


# ---------------------------------------------------------------- Aufbau
def baue():
    if Z1 + Z2 < 24 or min(Z1, Z2) < 8:
        raise ValueError("Bitte mindestens 8 Zähne je Rad wählen.")
    if min(Z1, Z2) < 17:
        print("Hinweis: Bei echten Rädern unter 17 Zähnen drohen geschwächte Zahnfüße (Unterschnitt).")

    szene = neue_szene(SZENE)
    r1, r2 = MODUL * Z1 / 2, MODUL * Z2 / 2
    achsabstand = r1 + r2
    x1, x2 = -achsabstand / 2 - (r2 - r1) / 2, achsabstand / 2 - (r2 - r1) / 2

    cyan = material("Antrieb", "#00C8E6")
    orange = material("Abtrieb", "#FF8A3D")
    stahl = material("Stahl", "#B8C4D0", rauheit=0.25)
    marke = material("Marke", "#FFFFFF", metall=0, leuchten=1.5)
    boden = material("Boden", "#16263A", metall=0, rauheit=0.6)

    rad1 = objekt(szene, "Antriebsrad", zahnrad_netz("Antriebsrad", Z1, 5), (x1, 0, 0), cyan, fase=0.25)
    rad2 = objekt(szene, "Abtriebsrad", zahnrad_netz("Abtriebsrad", Z2, 7), (x2, 0, 0), orange, fase=0.25)
    objekt(szene, "Welle 1", zylinder_netz("Welle 1", 5, BREITE + 16), (x1, 0, 0), stahl, fase=0.5)
    objekt(szene, "Welle 2", zylinder_netz("Welle 2", 7, BREITE + 16), (x2, 0, 0), stahl, fase=0.5)
    # Weiße Marken, damit man die Drehung gut sieht
    objekt(szene, "Marke 1", zylinder_netz("Marke 1", 1.3, 0.6), (r1 * 0.68, 0, BREITE/2 + 0.1), marke, rad1)
    objekt(szene, "Marke 2", zylinder_netz("Marke 2", 1.6, 0.6), (-r2 * 0.80, 0, BREITE/2 + 0.1), marke, rad2)
    objekt(szene, "Boden", zylinder_netz("Boden", 600, 2, 96), (0, 0, -BREITE/2 - 9), boden)

    # ---- Animation: nur der Antrieb bekommt Keyframes
    letztes = SEKUNDEN * BILDRATE
    rad1.rotation_euler.z = 0
    rad1.keyframe_insert("rotation_euler", index=2, frame=1)
    rad1.rotation_euler.z = 2 * pi * UMDREHUNGEN * Z2 / Z1
    rad1.keyframe_insert("rotation_euler", index=2, frame=letztes + 1)
    linear(rad1)

    # ---- Der Abtrieb folgt über eine Formel (Driver):
    #      Winkel 2 = Startwinkel - Winkel 1 * Z1 / Z2
    #      Der Startwinkel dreht Rad 2 so, dass links eine Lücke auf den Zahn von Rad 1 trifft.
    startwinkel = pi + pi / Z2
    treiber = rad2.driver_add("rotation_euler", 2).driver
    treiber.type = "SCRIPTED"
    v = treiber.variables.new()
    v.name = "antrieb"
    v.targets[0].id = rad1
    v.targets[0].data_path = "rotation_euler[2]"
    treiber.expression = f"{startwinkel:.6f} - antrieb * {Z1} / {Z2}"

    # ---- Kamera, Licht, Hintergrund
    ziel = objekt(szene, "Blickpunkt", None, (0, -4, 0))
    kamera = objekt(szene, "Kamera", bpy.data.cameras.new("Kamera"),
                    (-0.35 * achsabstand, -2.35 * achsabstand, 2.1 * achsabstand))
    kamera.data.lens = 50
    ausrichten(kamera, ziel)
    szene.camera = kamera
    licht(szene, "Licht vorn", (-130, -110, 110), 2600, 6, ziel)
    licht(szene, "Licht hinten", (120, 130, 110), 1000, 5, ziel)
    licht(szene, "Licht oben", (-40, 0, 170), 900, 9, ziel)
    welt = bpy.data.worlds.new("Getriebe-Welt")
    if welt.node_tree is None:
        welt.use_nodes = True
    hintergrund = next(k for k in welt.node_tree.nodes if k.type == "BACKGROUND")
    hintergrund.inputs["Color"].default_value = farbe("#24384F")
    hintergrund.inputs["Strength"].default_value = 0.8
    szene.world = welt

    film_einstellen(szene, FILM, letztes)
    ansicht_einrichten()
    print(f"Fertig: {Z1}/{Z2} Zähne, Übersetzung {Z2 / Z1:.2f} : 1, Achsabstand {achsabstand:.1f} mm")
    return szene


if __name__ == "__main__":
    baue()
