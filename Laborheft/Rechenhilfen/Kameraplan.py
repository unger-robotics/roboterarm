#!/usr/bin/env python3
"""Offline-Übung zu M5/M6 für Python 3.9 oder neuer. Keine Verbindung zum Arm.

python3 Kameraplan.py
python3 Kameraplan.py --vorlage messung.csv
python3 Kameraplan.py messung.csv --H 400 --cx 0 --cy 92 --grenze 2

Die Vorlage enthält ausschließlich synthetische Beispieldaten. Komma oder Punkt
als Dezimalzeichen, Semikolon als Spaltentrenner. Bei echter Messung alle Zeilen
prüfen. Vier Passpunkte P1..P4 und mindestens fünf unabhängige Kontrollen K...
auf der Tischfläche, danach Objektzeilen O... mit einem Bildpunkt auf der Achse
des Kegels in bekannter Höhe. Rohpixel und entzerrte Pixel nicht mischen. Limit höchstens 2 mm.
Bildursprung links oben. Feldwinkel ab +x, positiv gegen den Uhrzeigersinn.
Die Auswertung prüft einzelne Zielpunkte. Sie erkennt weder Gegenstände noch
Hindernisse im Bild und führt keine inverse Kinematik oder Bewegung aus.
"""
import argparse
import csv
import math
import sys
from pathlib import Path

HEADER = ["ID","u_px","v_px","x_mm","y_mm","Hoehe_mm","Farbe","Platz_grad","frei"]
BASE = (-2.6,-25.5)
PASS = {"P1":(-120,160),"P2":(120,160),"P3":(120,25),"P4":(-120,25)}
ZONES = {"links":(125,135,145),"rechts":(55,45,35)}
COLORS = {name:"links" for name in ("rot","gelb","lila")}
COLORS.update({name:"rechts" for name in ("blau","grün","schwarz")})
EXAMPLE = [[k,400+2*x,400-2*y,x,y,"","","",""] for k,(x,y) in PASS.items()]
for n,(x,y) in enumerate([(-80,60),(80,60),(0,90),(-60,130),(60,130)],1):
    EXAMPLE.append([f"K{n}",400+2*x,400-2*y,x,y,"","","",""])
EXAMPLE.append(["O1",520,126,"","",24,"Rot",125,"ja"])

def number(x):
    v = float(str(x).strip().replace(",","."))
    if not math.isfinite(v):
        raise ValueError("Eine Zahl ist nicht endlich.")
    return v

def homography(points):
    """Vier Punktpaare liefern acht lineare Gleichungen. h33 = 1."""
    rows = []
    for u,v,x,y in points:
        rows.extend([[u,v,1,0,0,0,-u*x,-v*x,x],[0,0,0,u,v,1,-u*y,-v*y,y]])
    for i in range(8):
        k = max(range(i,8),key=lambda j: abs(rows[j][i]))
        rows[i],rows[k] = rows[k],rows[i]
        p = rows[i][i]
        if abs(p) < 1e-10:
            raise ValueError("Passpunkte doppelt oder ungeeignet.")
        rows[i] = [a/p for a in rows[i]]
        for j in range(8):
            if i != j:
                f = rows[j][i]
                rows[j] = [a-f*b for a,b in zip(rows[j],rows[i])]
    return [r[8] for r in rows]

def project(h,u,v):
    a,b,c,d,e,f,g,k = h
    den = g*u+k*v+1
    if abs(den)<1e-9:
        raise ValueError("Projektionsnenner ist null.")
    pt = ((a*u+b*v+c)/den,(d*u+e*v+f)/den)
    if not all(map(math.isfinite,pt)):
        raise ValueError("Ungültige Projektion.")
    return pt

def polar(x,y):
    dx,dy = x-BASE[0],y-BASE[1]
    return math.hypot(dx,dy),math.degrees(math.atan2(dy,dx))%360

def analyse(rows,H,cx,cy,limit):
    if H<=0 or not 0<limit<=2 or not all(map(math.isfinite,[H,cx,cy,limit])):
        raise ValueError("Positive Kamerahöhe und Prüfschwelle von höchstens 2 mm angeben.")
    points,checks,objects,seen = {},[],[],set()
    for row in rows:
        if len(row)!=len(HEADER):
            raise ValueError("Jede Zeile muss neun Spalten enthalten.")
        key,u,v,x,y,z,color,angle,free = [str(s).strip() for s in row]
        if not key or key in seen:
            raise ValueError("ID leer oder doppelt: "+key)
        seen.add(key)
        u,v = number(u),number(v)
        if min(u,v)<0:
            raise ValueError("Pixelkoordinaten dürfen nicht negativ sein.")
        if key in PASS:
            if (number(x),number(y))!=PASS[key]:
                raise ValueError("Koordinaten der Passmarke prüfen: "+key)
            points[key] = (u,v,*PASS[key])
        elif key.startswith("K"):
            checks.append((key,u,v,number(x),number(y)))
        elif key.startswith("O"):
            objects.append((key,u,v,number(z),color.lower(),number(angle),free.lower()))
        else:
            raise ValueError("Unbekannte Zeilenart: "+key)
    if len(points)!=4 or len(checks)<5 or not objects:
        raise ValueError("Erforderlich sind P1 bis P4, mindestens 5 Kontrollen und 1 Objekt.")
    coords = [(p[3],p[4]) for p in checks]
    if len(set(coords))!=len(coords) or set(coords)&set(PASS.values()):
        raise ValueError("Kontrollen müssen eigene, verschiedene Punkte sein.")
    pf=[points[k][:2] for k in PASS]
    for i in range(4):
        a,b,c=pf[i-2],pf[i-1],pf[i]
        if (b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])<=0:
            raise ValueError("Passpunkte ab links oben im Uhrzeigersinn setzen.")
    h = homography(list(points.values()))
    print("Tischabbildung h11 bis h32 (h33 = 1)")
    print("  "+"  ".join(f"{i:.7g}" for i in h))
    errors = []
    for key,u,v,x,y in checks:
        xp,yp = project(h,u,v)
        err = math.hypot(x-xp,y-yp)
        errors.append(err)
        print(f"{key}  x={xp:.2f}  y={yp:.2f}  Fehler={err:.2f} mm")
    print(f"Kontrollen: Mittel {sum(errors)/len(errors):.2f} mm, Maximum {max(errors):.2f} mm")
    if max(errors)>limit:
        raise ValueError("Kontrollfehler über der gewählten Schwelle. Messung prüfen.")
    used = set()
    for key,u,v,z,color,angle,free in objects:
        if not 0<=z<H:
            raise ValueError("Höhe außerhalb des Kameramodells: "+key)
        xp,yp = project(h,u,v)
        x,y = cx+(xp-cx)*(1-z/H),cy+(yp-cy)*(1-z/H)
        r,t = polar(x,y)
        print(f"\n{key}  Tischprojektion ({xp:.2f} | {yp:.2f}) mm")
        print(f"Objektachse ({x:.2f} | {y:.2f}) mm, R={r:.2f} mm, Winkel={t:.2f}°")
        zone = COLORS.get(color)
        issues = []
        if not (154.5<=r<=176):
            issues.append("außerhalb des Modellrings")
        if not (60<=t<=80 or 100<=t<=120):
            issues.append("außerhalb der Suchsektoren")
        if not (-120<=xp<=120 and 25<=yp<=160):
            issues.append("außerhalb des Passmarkenrechtecks")
        if zone is None or angle not in ZONES[zone]:
            issues.append("Farbe oder Platz unpassend")
        if free!="ja" or angle in used:
            issues.append("Platz belegt oder nicht bestätigt")
        if issues:
            print("Kein Zielvorschlag: "+", ".join(issues))
            continue
        used.add(angle)
        ax = BASE[0]+170*math.cos(math.radians(angle))
        ay = BASE[1]+170*math.sin(math.radians(angle))
        print(f"{color} nach {zone}, Rechenplatz {angle:g}°. Sollpunkte x | y | z in mm")
        for task,X,Y,Z in [("Über Aufnahme, offen",x,y,55),("Absenken und greifen",x,y,16),
                          ("Anheben",x,y,55),("Über Ablage",ax,ay,55),
                          ("Absenken und öffnen",ax,ay,16),("Anheben",ax,ay,55)]:
            print(f"  {task:24s} {X:7.2f} | {Y:7.2f} | {Z:2d}")
    print("\nNur Rechenübung. Belegung, Istlage, Pulsgrenzen und sämtliche Zwischenlagen am Aufbau prüfen.")

def main():
    parser = argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("datei",nargs="?",type=Path)
    parser.add_argument("--vorlage",type=Path,help="Schreibt eine neue CSV-Datei mit Beispieldaten.")
    for name in ("H","cx","cy","grenze"):
        parser.add_argument("--"+name,type=number,help="Angabe in mm")
    args = parser.parse_args()
    if args.vorlage:
        with args.vorlage.open("x",encoding="utf-8-sig",newline="") as file:
            csv.writer(file,delimiter=";").writerows([HEADER]+EXAMPLE)
        print("Beispieldaten gespeichert:",args.vorlage)
        return
    if args.datei:
        if None in (args.H,args.cx,args.cy,args.grenze):
            parser.error("Bei CSV sind --H, --cx, --cy und --grenze in mm erforderlich.")
        with args.datei.open(encoding="utf-8-sig",newline="") as file:
            data = csv.reader(file,delimiter=";")
            if next(data,None)!=HEADER:
                raise ValueError("Spalten wie in der Vorlage verwenden.")
            rows = [r for r in data if r and any(r)]
        analyse(rows,args.H,args.cx,args.cy,args.grenze)
    else:
        print("Synthetisches Beispiel, H = 400 mm, Lotpunkt (0 | 92) mm, Prüfschwelle 2 mm.")
        analyse(EXAMPLE,400,0,92,2)

if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,csv.Error) as err:
        sys.exit("Abbruch: "+str(err))

