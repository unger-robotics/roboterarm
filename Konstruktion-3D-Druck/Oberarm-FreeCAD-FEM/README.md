---
titel: "Oberarm S–E als parametrisches FreeCAD-Modell mit Zeichnung und FEM"
tags: [roboterarm, freecad, technische-zeichnung, fem, parametrisch]
quelle: "Messblatt Teil A vom 11.12.2026, Montageanleitung von Waveshare (2019), Fotos in doku/images/messungen"
---

# Oberarm S–E in FreeCAD

**KI:** Claude Opus 5.6 · **Version:** 2026-12-28

Der Oberarm verbindet die Schulter S mit dem Ellbogen E. Er ist ein gebogenes Blechteil: zwei Schienen mit einem Steg dazwischen, nahe E nach außen gekröpft (Waveshare 2019, Schritt 5, Teil 4). Alle Maße stehen einmal in der Tabelle „Masse“. Körper, Zeichnung, Lager und Last hängen daran.

| Datei | Wozu |
|------------------------------|--------------------------------------------------|
| `Oberarm-17257.FCStd` | Modell, Zeichnungsblatt und FEM mit Ergebnis, FreeCAD 26.3 |
| `Oberarm-17257-Zeichnung.pdf` | Zeichnung RA-17257-11, A4, Maßstab 1:1 |
| `Oberarm-17257.step` | Volumenkörper für andere CAD-Programme |
| `FEM/Ergebnis.json` | Kennwerte zum gespeicherten Stand |
| `FEM/Studie.json` | Netzstudie und Rechnung mit anderer Dicke und Breite |
| `Quellen/` | Skripte, die alles bauen |

## Ein Maß ändern

1. Im Baum die Tabelle „Masse“ doppelt anklicken und den Wert in Spalte B ändern, zum Beispiel `=1 mm` bei `blech`. Körper und Zeichnung folgen sofort.
2. FEM neu rechnen: „Netz“ doppelt anklicken und neu vernetzen. Danach „CalculiX“ doppelt anklicken, die Eingabedatei schreiben und den Lauf starten. Bis dahin gehört das Ergebnis noch zum alten Maß.
3. „Ergebnis · Last an E“ doppelt anklicken und die Verschiebung in z oder die von-Mises-Spannung wählen.

Soll der Wert dauerhaft gelten, kommt er in die Liste `MASSE` in `Quellen/oberarm_modell.py`. Danach `Quellen/oberarm_zeichnung.py` als Makro ausführen: Es baut FCStd, STEP, PDF und `Ergebnis.json` neu. Die Studie rechnet `freecadcmd Quellen/oberarm_modell.py`.

## Was noch zu messen ist

Nur der Abstand S–E ist am eigenen Arm gemessen. Die übrigen Werte stammen aus Fotos und aus der Frontansicht in Schritt 6 der Montageanleitung und können etwa 1 mm danebenliegen.

| Kürzel | So misst du | Angenommen |
|--------------|------------------------------------------------------|----------:|
| `blech` | Blechdicke an einem Haken | 1,5 mm |
| `breite` | Breite einer Schiene | 8 mm |
| `bohrung` | Durchmesser der Bohrung an E | 3,2 mm |
| `unten`, `oben` | über beide Schienen außen, bei S und bei E | 16 und 31,5 mm |
| `haken` | Spitze bei E bis Unterseite der Kröpfung | 17 mm |
| `steg_a`, `steg_l` | unteres Blechende bis Steg, Länge des Stegs | 34 und 20 mm |

- **Blechdicke zuerst messen.** In der Frontansicht der Anleitung ist das Blech nur etwa zwei Bildpunkte dick, das entspricht rund 1 mm.
- **Bohrung:** 3,2 mm gilt für M3. Die Anleitung nennt an E Schrauben M2×4 (Waveshare 2019, Schritt 11).

## Was gerechnet ist

- **Stellung:** Arm waagerecht nach vorn. Hier ist der Hebel am größten.
- **Last:** 2 N nach unten, verteilt auf beide Bohrungen an E. Das ist die Last vom Biegestab und das Ende des Messbereichs vom Kraftmesser.
- **Rechte Schiene:** an der Bohrung S fest, dort sitzt das Servohorn.
- **Linke Schiene:** an der Bohrung S drehbar, dort läuft sie frei auf dem Bolzen.
- **Werkstoff:** Aluminium mit E = 70 000 MPa und ν = 0,33. Das sind übliche Werte, die Legierung ist unbekannt [KI-Ergänzung].
- **Netz:** Tetraeder zweiter Ordnung, höchstens 2 mm, gelöst mit CalculiX.

| Fall | Senkung an E, Mittel aus links und rechts |
|--------------------------|---------------:|
| **1,5 mm dick, 8 mm breit** | **0,10 mm** |
| 1,0 mm dick | 0,21 mm |
| 2,0 mm dick | 0,06 mm |
| 7 mm breit | 0,13 mm |
| 9 mm breit | 0,08 mm |

Die linke Seite sinkt um 0,14 mm, die rechte um 0,06 mm. Links hält kein Servohorn dagegen, deshalb verdreht sich der Oberarm unter der Last leicht.

## Wie belastbar das ist

- **Netz:** Mit 0,6 mm statt 2 mm ändert sich die Senkung um 1 %.
- **Gegenprobe:** Die Balkentheorie ergibt für die rechte Seite 0,063 mm, die FEM 0,064 mm. Die Aufteilung der Lagerkräfte stammt dabei aus der FEM.
- **Lastsumme:** Die Lager tragen 1,996 N statt 2 N. FreeCAD verteilt die Last über ebene Teilflächen auf die runde Bohrung und verliert dabei 0,2 %.
- **Spannung:** Der Höchstwert von 18 MPa sitzt am Rand der fest eingespannten Bohrung und hängt dort vom Netz ab. Er taugt nicht als Festigkeitsnachweis. In 10 mm Abstand von S sind es 8 MPa, dort stimmen FEM und Balkentheorie überein.
- **Nicht im Modell:** Spiel in Servo und Gelenken, das Langloch für die Schraube des Servohorns, Schraubenkräfte, seitliche Last und Bewegung.

## Unterschied zum Modell des ganzen Arms

In `Roboterarm-17257/` ist der Oberarm vereinfacht: gerade Schienen, 26,2 mm breit, mit einem 38 mm langen Steg auf der Vorderseite. Am echten Teil sind die Schienen gekröpft, und der Steg ist etwa 20 mm lang und sitzt hinten. Für Drehpunkte und Bewegung macht das keinen Unterschied, für die FEM schon.

# Quellen

Unger, J. (2026): *Maße des Arms, Messblatt Teil A.* Eigene Messung. Längen, Messschieber und Stahllineal, 11.12.2026.

Waveshare (2019): *Robot Arm Assembly.* Aufbauanleitung zum Arm-Bausatz, PDF, eine Seite, erstellt 17.04.2019. Datei `Robot_arm_kit_assembly_en.pdf`.
