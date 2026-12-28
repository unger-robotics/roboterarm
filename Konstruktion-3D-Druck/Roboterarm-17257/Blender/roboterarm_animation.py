"""Animiert den Roboterarm aus dem FreeCAD-Modell: zwei Kegel greifen und sortieren.

Einfachster Weg: Roboterarm-17257.blend öffnen und die Leertaste drücken.
Dieses Skript baut die Datei neu, etwa nach geänderten Maßen:
    Blender > Reiter "Scripting" > "Open" > diese Datei > Dreieck (Run Script)

Gelesen wird ../Quellen/netze.json aus dem FreeCAD-Skript. Greifhöhe, Fahrhöhe und Orte
folgen config/waveshare_4dof.yaml und dem Ablauf mit neun Schritten aus ai/llm_planner.py.
Es ist eine Animation: Der Arm fährt genau dorthin, wo er soll. Kräfte rechnet die Simulation.
"""
import json
from math import acos, atan2, cos, degrees, hypot, pi, radians, sin
from pathlib import Path

import bpy

try:
    HIER = Path(__file__).resolve().parent
except NameError:
    HIER = Path(bpy.path.abspath("//"))
if not (HIER.parent / "Quellen" / "netze.json").exists():        # aus dem Text-Editor von Blender gestartet
    HIER = Path(bpy.path.abspath("//")) if bpy.data.filepath else HIER
DATEN = json.loads((HIER.parent / "Quellen" / "netze.json").read_text(encoding="utf-8"))
M = DATEN["masse"]

MM = 0.01                       # 1 mm im Modell = 0,01 Blender-Einheiten
BILDRATE = 24
SZENE = "Roboterarm 17257"
Z_GREIF, Z_FAHR = 16.0, 55.0    # Greifhöhe und sichere Höhe in mm (config: z_greif_mm, z_safe_mm)
OFFEN, ZU = 28.0, 5.4           # Öffnung an der Spitze in mm (1450 µs und am Kegelhals)
DREHACHSE = (-2.6, -25.5)       # im Feld des Kalibrierblatts (config: drehachse_mm)
RADIUS = 170.0                  # Ablagen liegen auf diesem Kreis (config: sorting_zones_mm)
GRENZEN = {"Drehen": (-2.9, 175.5), "Oberarm": (3.0, 134.7), "Unterarm": (-71.3, -7.1)}
KEGEL = [("rot", "#C8202B", 72, 135), ("blau", "#1D3FA8", 108, 45)]    # Name, Farbe, Winkel vorher, Winkel nachher


# ------------------------------------------------------------------ Rechnen
def backenwinkel(oeffnung):
    """Öffnung an der Spitze (mm) -> Drehwinkel je Backe (Grad)."""
    g, r = M["d"] - M["backe_x"], M["backe_r"]
    y, x = 2.7 - r, g - 3.3                                      # Spitze innen, vom Drehpunkt der Backe aus
    ziel, lo, hi = oeffnung / 2 - r, 0.0, 60.0
    for _ in range(40):
        m = (lo + hi) / 2
        if x * sin(radians(m)) + y * cos(radians(m)) < ziel:
            lo = m
        else:
            hi = m
    return lo


def gelenkwinkel(winkel, radius, z):
    u, w = radius - M["r0"] - M["d"], z + M["e"] - M["h0"]
    c = hypot(u, w)
    ecke = acos((M["L1"] ** 2 + c * c - M["L2"] ** 2) / (2 * M["L1"] * c))
    a = atan2(w, u) + ecke
    b = atan2(w - M["L1"] * sin(a), u - M["L1"] * cos(a))
    werte = {"Drehen": winkel, "Oberarm": degrees(a), "Unterarm": degrees(b)}
    for name, wert in werte.items():
        if not GRENZEN[name][0] <= wert <= GRENZEN[name][1]:
            raise ValueError(f"{name} = {wert:.1f} Grad liegt außerhalb von {GRENZEN[name]}")
    return werte


def ort(winkel, z=0.0, radius=RADIUS):
    """Feldwinkel (90 = geradeaus) -> Punkt im Modell, x nach vorn, y nach links."""
    w = radians(winkel - 90)
    return radius * cos(w), radius * sin(w), z


# ------------------------------------------------------------------ Hilfen
def linear(hexwert):
    werte = [int(hexwert[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [w / 12.92 if w <= 0.04045 else ((w + 0.055) / 1.055) ** 2.4 for w in werte] + [1.0]


def material(name, farbe, metall=0.0, rauheit=0.4, **mehr):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    b = next(k for k in m.node_tree.nodes if k.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = linear(farbe) if isinstance(farbe, str) else farbe
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metall, rauheit
    for k, v in mehr.items():
        b.inputs[k].default_value = v
    return m


def lege_an(szene, name, daten=None, lage=(0, 0, 0), eltern=None, mat=None):
    o = bpy.data.objects.new(name, daten)
    szene.collection.objects.link(o)
    o.location = [c * MM for c in lage]
    o.parent = eltern
    if mat:
        daten.materials.append(mat)
    if daten is None:
        o.empty_display_size = 0.08
    return o


def netz(name, punkte, dreiecke, kante=35):
    n = bpy.data.meshes.new(name)
    p = [(punkte[i] * MM, punkte[i + 1] * MM, punkte[i + 2] * MM) for i in range(0, len(punkte), 3)]
    n.from_pydata(p, [], [tuple(dreiecke[i:i + 3]) for i in range(0, len(dreiecke), 3)])
    n.update()
    for f in n.polygons:
        f.use_smooth = True
    n.set_sharp_from_angle(angle=radians(kante))
    return n


def treiber(ziel, pfad, index, regler, formel):
    t = (ziel.driver_add(pfad, index) if index is not None else ziel.driver_add(pfad)).driver
    t.type = "SCRIPTED"
    for kurz, name in (("d", "Drehen"), ("o", "Oberarm"), ("u", "Unterarm"), ("g", "Backen")):
        v = t.variables.new()
        v.name = kurz
        v.targets[0].id, v.targets[0].data_path = regler, f'["{name}"]'
    t.expression = formel


def kurven(objekt):
    a = objekt.animation_data.action
    if hasattr(a, "layers") and len(a.layers):
        return [k for e in a.layers for s in e.strips for b in s.channelbags for k in b.fcurves]
    return a.fcurves


def interpolation(objekt, art):
    for kurve in kurven(objekt):
        for p in kurve.keyframe_points:
            p.interpolation = art
            p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
        kurve.update()


# ------------------------------------------------------------------ Aufbau
def baue_arm(szene, st):
    mats = {"blau": material("Alu blau eloxiert", "#142C8C", 0.75, 0.36), "stahl": material("Stahl", "#C9CCD2", 1.0, 0.28),
            "messing": material("Messing", "#C9A24B", 1.0, 0.35), "schwarz": material("Servo schwarz", "#0C0D10", 0.0, 0.45),
            "nylon": material("Nylon", "#E9E7DF", 0.0, 0.5), "grau": material("Servo klar", "#2B2D33", 0.1, 0.25)}
    m, S = M, f"{M['r0']}"
    ex, ez = f"({S} + {m['L1']}*cos(radians(o)))", f"({m['h0']} + {m['L1']}*sin(radians(o)))"
    hx, hz = f"({ex} + {m['L2']}*cos(radians(u)))", f"({ez} + {m['L2']}*sin(radians(u)))"
    lage = {                                                        # x, z und Neigung der Glieder in der Armebene
        "Kurbel": (S, f"{m['h0']}", "-radians(u)"), "Oberarm": (S, f"{m['h0']}", "-radians(o)"),
        "Koppelstange": (f"({S} - {m['k']}*cos(radians(u)))", f"({m['h0']} - {m['k']}*sin(radians(u)))", "-radians(o)"),
        "Feste Stange": (f"({S} + {m['t_x']})", f"({m['h0']} + {m['t_z']})", "-radians(o)"),
        "Unterarm": (ex, ez, "-radians(u)"), "Dreieck": (ex, ez, None),
        "Obere Stange": (f"({ex} + {m['a_x']})", f"({ez} + {m['a_z']})", "-radians(u)"), "Hand": (hx, hz, None)}
    glied = {}
    for g in DATEN["glieder"]:
        leer = lege_an(szene, g["name"], eltern=glied.get(g["eltern"]))
        glied[g["name"]] = leer
        if g["name"] == "Wanne":
            treiber(leer, "rotation_euler", 2, st, "radians(d - 90)")
        elif g["name"] in lage:
            x, z, neigung = lage[g["name"]]
            treiber(leer, "location", 0, st, f"{MM}*{x}")
            treiber(leer, "location", 2, st, f"{MM}*{z}")
            if neigung:
                treiber(leer, "rotation_euler", 1, st, neigung)
        elif g["name"].startswith("Backe"):
            s = 1 if g["name"].endswith("links") else -1
            leer.location = (m["backe_x"] * MM, s * m["backe_r"] * MM, 0)
            treiber(leer, "rotation_euler", 2, st, f"{s}*radians(g)")
        for t in g["teile"]:
            lege_an(szene, t["name"], netz(t["name"], t["p"], t["i"]), eltern=leer, mat=mats[t["farbe"]])
    return lege_an(szene, "Greifpunkt G", lage=(m["d"], 0, -m["e"]), eltern=glied["Hand"])


def drehteil(name, profil, n=56):
    p, f = [], []
    for r, z in profil:
        for i in range(n):
            p += [r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z]
    for k in range(len(profil) - 1):
        for i in range(n):
            a, b, c, d = k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i
            f += [a, b, c, a, c, d]
    return netz(name, p, f, 50)


def kegel(name):
    """Halmakegel 24 x 12 mm, Profil aus doku/messungen/rc-servo-arm-3d.html; Nullpunkt in Greifhöhe."""
    prof = [(0.01, 0), (6, 0), (6, 1.5), (5.2, 5), (3.7, 11), (2.7, 15), (2.8, 16.6), (4.2, 18.4), (4.6, 20.4), (3.8, 22.7), (2, 23.7), (0.01, 24)]
    return drehteil(name, [(r, z - Z_GREIF) for r, z in prof])


def flaeche(name, x0, x1, y0, y1, z):
    n = bpy.data.meshes.new(name)
    n.from_pydata([(x0 * MM, y0 * MM, z * MM), (x1 * MM, y0 * MM, z * MM), (x1 * MM, y1 * MM, z * MM), (x0 * MM, y1 * MM, z * MM)], [], [(0, 1, 2, 3)])
    uv = n.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    return n


def umgebung(szene):
    holz = material("Tischplatte", "#8A5A2E", 0.0, 0.55)
    nt = holz.node_tree
    b = next(k for k in nt.nodes if k.type == "BSDF_PRINCIPLED")
    maser, rampe, koord, skal = (nt.nodes.new(t) for t in ("ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeTexCoord", "ShaderNodeMapping"))
    maser.inputs["Scale"].default_value, maser.inputs["Detail"].default_value, maser.inputs["Roughness"].default_value = 1.0, 6.0, 0.6
    skal.inputs["Scale"].default_value = (0.22, 5.5, 1)                 # stark gestreckt ergibt Holzmaserung
    rampe.color_ramp.elements[0].position, rampe.color_ramp.elements[1].position = 0.32, 0.72
    rampe.color_ramp.elements[0].color, rampe.color_ramp.elements[1].color = linear("#9A6B3E"), linear("#C09058")
    nt.links.new(koord.outputs["Object"], skal.inputs["Vector"])
    nt.links.new(skal.outputs["Vector"], maser.inputs["Vector"])
    nt.links.new(maser.outputs["Fac"] if "Fac" in maser.outputs else maser.outputs[0], rampe.inputs["Fac"])
    nt.links.new(rampe.outputs["Color"], b.inputs["Base Color"])
    lege_an(szene, "Tisch", flaeche("Tisch", -900, 900, -900, 900, -0.3), mat=holz)
    # Das eigene Kalibrierblatt: A4 quer, Grundlinie 20 mm über der Blattkante
    blatt = material("Kalibrierblatt", "#FFFFFF", 0.0, 0.85)
    bild = HIER / "Kalibrierblatt-A4.png"
    if bild.exists():
        nt = blatt.node_tree
        b = next(k for k in nt.nodes if k.type == "BSDF_PRINCIPLED")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(bild))
        tex.image.pack()
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    o = lege_an(szene, "Kalibrierblatt", flaeche("Kalibrierblatt", -148.5, 148.5, -20, 190, 0.0), mat=blatt)
    # Feld (x rechts, y vom Arm weg) in Modellkoordinaten (x vorn, y links), Drehachse im Nullpunkt
    o.rotation_euler.z = -pi / 2
    o.location = (-DREHACHSE[1] * MM, DREHACHSE[0] * MM, 0)
    for name, winkel, farbe in (("Zone links", 135, "#C8202B"), ("Zone rechts", 45, "#1D3FA8")):
        ring = drehteil(name, [(19, 0.15), (19, 0.5), (17.4, 0.5), (17.4, 0.15)])
        lege_an(szene, name, ring, ort(winkel), mat=material(name, farbe, 0, 0.6))


def zeige_auf(o, ziel):
    k = o.constraints.new("TRACK_TO")
    k.target, k.track_axis, k.up_axis = ziel, "TRACK_NEGATIVE_Z", "UP_Y"


def fahrplan():
    """Ablauf wie die neun Schritte des Projekts, je Stellung: (Bild, Winkel, Radius, Höhe, Öffnung)."""
    bild, plan, griffe = 1, [], []

    def f(dauer, *stellung):
        nonlocal bild
        bild += dauer
        plan.append((bild, *stellung))
        return bild

    ruhe = (90, 146, 138, OFFEN)                # Ruhestellung 1500/1400/1500 µs, gerundet
    f(0, *ruhe)
    f(10, *ruhe)
    for name, _, a, b in KEGEL:
        f(26, a, RADIUS, Z_FAHR, OFFEN)          # 2 über den Kegel
        f(18, a, RADIUS, Z_GREIF, OFFEN)         # 3 absenken
        zu = f(12, a, RADIUS, Z_GREIF, ZU)       # 4 greifen
        f(16, a, RADIUS, Z_FAHR, ZU)             # 5 anheben
        f(32, b, RADIUS, Z_FAHR, ZU)             # 6 schwenken
        ab = f(18, b, RADIUS, Z_GREIF, ZU)       # 7 absenken
        f(12, b, RADIUS, Z_GREIF, OFFEN)         # 8 loslassen
        f(16, b, RADIUS, Z_FAHR, OFFEN)          # 9 zurückziehen
        griffe.append((zu, ab))
    f(28, *ruhe)
    f(12, *ruhe)
    return plan, griffe


def baue():
    szene = bpy.data.scenes.new(SZENE + " neu")
    alt = bpy.data.scenes.get(SZENE)
    if bpy.context.window:
        bpy.context.window.scene = szene
    if alt:
        for o in list(alt.collection.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.scenes.remove(alt)
    szene.name = SZENE
    st = lege_an(szene, "Steuerung", lage=(0, 0, 230))
    for name, wert, (u, o) in (("Drehen", 90.0, GRENZEN["Drehen"]), ("Oberarm", 90.0, GRENZEN["Oberarm"]),
                               ("Unterarm", -8.0, GRENZEN["Unterarm"]), ("Backen", 0.0, (0.0, 45.0))):
        st[name] = wert
        st.id_properties_ui(name).update(min=u, max=o, soft_min=u, soft_max=o)
    greifpunkt = baue_arm(szene, st)
    umgebung(szene)
    plan, griffe = fahrplan()
    for bild, winkel, radius, z, offen in plan:
        for name, wert in {**gelenkwinkel(winkel, radius, z), "Backen": backenwinkel(offen)}.items():
            st[name] = float(wert)
            st.keyframe_insert(f'["{name}"]', frame=bild)
    interpolation(st, "BEZIER")
    for (name, farbe, a, b), (zu, ab) in zip(KEGEL, griffe):
        k = lege_an(szene, f"Kegel {name}", kegel(name), ort(a, Z_GREIF), mat=material(f"Kegel {name}", farbe, 0, 0.35))
        halt = k.constraints.new("COPY_LOCATION")
        halt.name, halt.target = "Gegriffen", greifpunkt
        for bild, w, folgt in ((1, a, 0.0), (zu, a, 1.0), (ab, b, 0.0)):
            k.location = [c * MM for c in ort(w, Z_GREIF)]
            halt.influence = folgt
            k.keyframe_insert("location", frame=bild)
            halt.keyframe_insert("influence", frame=bild)
        interpolation(k, "CONSTANT")
    ziel = lege_an(szene, "Blickpunkt", lage=(88, 14, 68))
    kam = lege_an(szene, "Kamera", bpy.data.cameras.new("Kamera"), (470, 370, 300))
    kam.data.lens = 42
    zeige_auf(kam, ziel)
    szene.camera = kam
    for name, wo, watt, gross in (("Licht Fenster", (250, 420, 480), 170, 3.2), ("Licht links", (420, -320, 380), 80, 3.0), ("Licht hinten", (-420, -120, 420), 95, 2.4)):
        l = bpy.data.lights.new(name, "AREA")
        l.energy, l.size = watt, gross
        zeige_auf(lege_an(szene, name, l, wo), ziel)
    welt = bpy.data.worlds.new("Raumlicht")
    if welt.node_tree is None:
        welt.use_nodes = True
    h = next(k for k in welt.node_tree.nodes if k.type == "BACKGROUND")
    h.inputs["Color"].default_value, h.inputs["Strength"].default_value = linear("#C6D0DC"), 0.75
    szene.world = welt
    szene.frame_start, szene.frame_end = 1, plan[-1][0]
    r = szene.render
    r.fps, r.resolution_x, r.resolution_y = BILDRATE, 1280, 720
    for motor in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            r.engine = motor
            break
        except TypeError:
            continue
    if hasattr(r.image_settings, "media_type"):
        r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec = "MPEG4", "H264"
    r.filepath = "//Roboterarm-17257-Film.mp4"
    if bpy.context.window:
        for fenster in bpy.context.window_manager.windows:
            for bereich in fenster.screen.areas:
                if bereich.type == "VIEW_3D":
                    bereich.spaces.active.shading.type = "MATERIAL"
                    bereich.spaces.active.region_3d.view_perspective = "CAMERA"
    print(f"Fertig: {plan[-1][0]} Bilder, {plan[-1][0] / BILDRATE:.1f} s")
    return szene


if __name__ == "__main__":
    baue()
