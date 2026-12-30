---
titel: "Roboterarm 17257 in FreeCAD, Blender und Three.js"
tags: [roboterarm, freecad, technische-zeichnung, blender, simulation]
quelle: "Projekt roboterarm, Messblatt Teil A vom 11.12.2026, Fotos in doku/images/messungen"
---

# Roboterarm 17257 in FreeCAD, Blender und Three.js

**KI:** Claude Opus 5.6 und Codex · **Version:** 2026-12-30

Aus einem CAD-Modell entstehen die Zeichnung, der Film und die Simulation. Ändert sich ein Maß, ändern sich alle drei.

| Datei | Wozu |
|------------------------------------|------------------------------------------------|
| `Roboterarm-17257.FCStd` | Modell und drei Zeichnungsblätter, für FreeCAD ab 1.0 |
| `Roboterarm-17257.step` | dasselbe Modell für andere CAD-Programme |
| [Roboterarm-17257-Zeichnung.pdf](Roboterarm-17257-Zeichnung.pdf) | drei A3-Blätter zum Zusammenbau, zu Stangen und Backen sowie zu Platten, Wanne und Greiferplatte |
| `Roboterarm-17257-Messplan.pdf` | sechs Blätter A4 mit eingezeichneten Messpunkten, zum Ausfüllen |
| `Blender/Roboterarm-17257.blend` | Animation, gespeichert mit Blender 5.3 |
| `Blender/Roboterarm-17257-Film.mp4` | fertiger Film |
| `Simulation/Roboterarm-17257-Simulation.html` | Kraftsimulation, im Browser öffnen, läuft ohne Netz |
| `Quellen/` | Skripte, die Modell, Zeichnung und Netze bauen |

## Bedienen

**FreeCAD.** Links im Baum die Tabelle „Stellung“ doppelt anklicken und die Winkel in Spalte B ändern. Der Arm folgt. Die Tabelle „Masse“ zeigt jedes Maß mit seiner Herkunft. Eine Zeichnung öffnet sich mit Doppelklick auf „Blatt1“ bis „Blatt3“.

**Blender.** Datei öffnen, Leertaste startet die Animation. Von Hand geht es am Objekt „Steuerung“ mit den Werten Drehen, Oberarm, Unterarm und Backen (Objekteigenschaften, eigene Eigenschaften). Den Film rendert Strg+F12, am Mac Befehl+F12.

**Simulation.** HTML-Datei doppelt anklicken.

## Neu bauen nach geänderten Maßen

1. In `Quellen/roboterarm_modell.py` den Wert in der Liste `MASSE` ändern.
2. In FreeCAD über Makro → Makros das [Zeichnungsmakro](Quellen/roboterarm_zeichnung.py) ausführen. Es baut Modell, Zeichnung und `netze.json` neu. Für die PDF muss [qpdf installiert sein](#zeichnung-exportieren-und-prüfen).
3. In Blender unter „Scripting“ das Skript `Blender/roboterarm_animation.py` ausführen.

Die Simulation trägt eine Kopie der Netze in sich und ändert sich dabei nicht von selbst.

## Zeichnung exportieren und prüfen

Das Makro benötigt die FreeCAD-Oberfläche mit TechDraw und das Programm `qpdf` mit Unterstützung für `--json=2`. Auf dem Mac installiert `brew install qpdf` das Werkzeug. Nach der Installation FreeCAD neu starten.

TechDraw exportiert die Blätter RA-17257-01 bis -03 für jeden Lauf in einen neuen temporären Ordner. Das [PDF-Skript](Quellen/roboterarm_pdf.py) prüft jedes Einzelblatt mit `qpdf --check` und verbindet die drei Blätter in dieser Reihenfolge. Es prüft die Gesamtdatei erneut auf PDF-Fehler, Seitenzahl, vorhandene Inhaltsströme und A3-Querformat. Die SVG-Vorlagen bleiben in `Quellen/Vorlagen/`.

**Bei einer Warnung bleibt die bisherige PDF erhalten.** Das gilt auch für eine falsche Größenangabe im PDF-Trailer (Feld `/Size`, qpdf-Status 3). Die Meldung im FreeCAD-Ausgabefenster prüfen, die Ursache beheben und den Export wiederholen. Modell und Netze können zu diesem Zeitpunkt schon aktualisiert sein.

Im Ordner `Roboterarm-17257` prüft dieser Befehl die gespeicherte Zeichnung, ohne FreeCAD zu starten oder Dateien zu ersetzen.

```sh
python3 Quellen/roboterarm_pdf.py
```

Nach Änderungen an der Konstruktion alle drei Blätter öffnen und Maße, Schriftfelder und Stückliste kontrollieren. Die automatische Prüfung bewertet die technische Richtigkeit der Zeichnung nicht.

Die [Exporttests](../../tests/test_roboterarm_pdf.py) prüfen auch die Blattfolge und den Schutz der bisherigen PDF bei Fehlern. Sie laufen mit `python3 -m unittest tests.test_roboterarm_pdf -v` im Stamm dieses Repositorys.

## Was gemessen ist und was nicht

Maße ohne Klammern stammen vom Messblatt. Maße in Klammern kommen aus dem Maßbild von Waveshare oder aus Fotos und können etwa 2 mm danebenliegen. Zum Fertigen reicht das nicht. Diese Werte fehlen noch:

| Teil | Nachmessen | Angenommen |
|--------------------|--------------------------------|--------------------|
| Stangen | Blechdicke, Breite | 1,5 mm, 8 und 9 mm |
| Dreieck | drei Lochabstände | E–T 39,4 mm, E–A 13,3 mm, A–T 38,3 mm |
| Unterarm | Abstand der beiden Stangen, Mitte zu Mitte | 35 mm |
| Wanne | Länge, Breite, Höhe, Blechdicke | 59,8 / 42,7 / 49,8 / 1,5 mm |
| Platten | Dicke | 3 mm |
| Backen | Abstand der Drehpunkte, Zähnezahl | 18 mm, 14 Zähne |
| Greifer mit Servo | Masse | 29 g, gerechnet |

Kabel, Servo Driver HAT und Raspberry-Bohrbild fehlen im Modell.
