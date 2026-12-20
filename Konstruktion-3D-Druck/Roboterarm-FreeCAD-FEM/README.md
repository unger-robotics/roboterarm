# Roboterarm im Biegeversuch

**Einstieg** · [Vergleich und alle vier Zeichnungen](01-Vergleich-und-Zeichnungen.pdf). Die ersten drei Seiten erklären die Berechnung. Ab Seite 4 folgen die Zeichnungen im A4-Querformat.

Das Beispiel bildet einen einzelnen Armabschnitt als einseitig eingespannten Stab ab. Das Modell umfasst weder Servo noch Greifer, Gelenke oder Schrauben. V4 und V8 entsprechen dem Vollstab aus dem Lernblatt. B4 und B8 sind zusätzliche Varianten mit zwei Bohrungen.

| Modell in FreeCAD | Außenmaße in mm | Bohrungen | Mittlere Absenkung bei 2 N |
|---|---|---|---:|
| [V4](V4/Roboterarm-V4.FCStd) | 100 × 20 × 4 | keine | 3,0552 mm |
| [V8](V8/Roboterarm-V8.FCStd) | 100 × 20 × 8 | keine | 0,3847 mm |
| [B4](Zusatz-mit-Bohrungen/B4/Roboterarm-B4.FCStd) | 100 × 20 × 4 | 2 × Ø 3,4 mm | 3,1340 mm |
| [B8](Zusatz-mit-Bohrungen/B8/Roboterarm-B8.FCStd) | 100 × 20 × 8 | 2 × Ø 3,4 mm | 0,3960 mm |

## In FreeCAD öffnen

1. ZIP vollständig entpacken und zunächst `V4/Roboterarm-V4.FCStd` öffnen. Alle vier Dateien wurden mit FreeCAD 1.0 erstellt und nach dem Speichern wieder eingelesen.
2. Im Modellbaum **Zeichnung · V4 · A4** doppelt anklicken. Die drei Ansichten und ihre Maße sind mit der Geometrie verknüpft. Für den Papierausdruck die jeweilige PDF mit **100 % / tatsächliche Größe** drucken und das 100-mm-Maß prüfen. Die Toleranz ±0,1 mm ist eine Beispielannahme für die Dicke beider Varianten.
3. Zurück im 3D-Fenster den Arbeitsbereich **FEM** wählen. Die Analyse **FEM · Querlast 2 N** aufklappen und bei Bedarf per Doppelklick aktivieren. Sie enthält Werkstoff, Einspannung, Kraft, Volumennetz, Ergebnis und einen optionalen Solver.
4. Zum Betrachten **Ergebnis · 3D-FEM · V4** doppelt anklicken. Für die Durchbiegung die Z-Verschiebung auswählen, für die örtliche Belastung die von-Mises-Spannung. Bei Überdeckung den Vollstab oder die Bohrungsvariante im Baum markieren und mit der Leertaste ausblenden. Die gespeicherten Ergebnisse erfordern keinen neuen Rechenlauf.
5. Mit V8 vergleichen. Negative Z-Werte bezeichnen die Bewegung nach unten. Die Übersicht gibt die mittlere Absenkung der belasteten Fläche als positiven Betrag an. Das Extrem einer einzelnen Knotenverschiebung weicht geringfügig davon ab.

**Bei Änderungen** · Der Grundkörper ist ein parametrischer Quader. Seine Höhe bestimmt die Dicke. B4 und B8 enthalten zwei subtrahierte Zylinder. Nach Änderungen Maße und Schriftfeld prüfen, die Lastflächen kontrollieren, ein neues Netz erzeugen und erneut rechnen. Das gespeicherte Netz, die Ergebnisse und die Hinweise beziehen sich auf den Ausgangszustand. Das Rechenprogramm liest keine geänderten CAD-Dateien ein.

## Dateien pro Modell

| Datei | Verwendung |
|---|---|
| `.FCStd` | Bearbeitbares FreeCAD-Modell mit TechDraw-Zeichnung und FEM-Analyse |
| `.pdf` | Einzeln exportierte technische Zeichnung |
| `.step` | Volumenkörper für den Austausch mit anderer CAD-Software |
| `.3mf` | Geschlossenes Dreiecksnetz in mm für den Slicer, ohne Druckprofil oder G-Code |
| `FEM/Netzstudie.json` | Drei Netzstufen, Reaktionskräfte, Moment um Y und Gleichgewichtsfehler |
| `FEM/Knoten.csv` | Knotenpositionen, Verschiebungen, Spannungskomponenten, Vergleichsspannung und äußere Knotenlast in Z |
| `FEM/Balken-10.csv` | Nur V4 und V8. Elf Knoten der eindimensionalen Vergleichsrechnung |
| `FEM/Felder.npz` | NumPy-Archiv mit Netz, Lasten, Verschiebungen, Dehnungen und Spannungen |
| `FEM/*.inp` | Optionaler Eingabedatensatz für einen separaten CalculiX-Lauf |

CSV-Dateien verwenden das Semikolon als Spaltentrenner und den Punkt als Dezimalzeichen. Das Archiv enthält die Koordinaten X, die Elementknoten T mit Index ab 0, die Verschiebung U, die Last P, die Spannungen S, die Dehnungen eps und die Vergleichsspannung vm. Die sechs Tensorkomponenten folgen der Reihenfolge XX, YY, ZZ, XY, YZ, XZ. Die Knotennummern in FreeCAD, CSV und INP beginnen bei 1.

## Rechenweg und Gegenproben

Das mitgelieferte Python-Programm hat die Ergebnisse berechnet. Die FreeCAD-Dateien enthalten diese Resultate als mechanische FEM-Ergebnisobjekte. CalculiX ist als zusätzlicher Solver eingerichtet. Der Export der FreeCAD-Eingabedaten wurde geprüft. Ein zusätzlicher CalculiX-Rechenlauf wurde nicht ausgeführt.

- Die linke Stirnfläche bei X = 0 mm ist in allen drei Richtungen fest. Die rechte Stirnfläche bei X = 100 mm trägt insgesamt 2 N in Richtung −Z. Ein konsistenter Lastvektor verteilt die Flächenlast auf quadratische Elemente. Einzelne positive Eckknotenkräfte sind dabei rechnerisch bedingt. Die Summe ist −2 N.
- B4 und B8 haben freie Durchgangsbohrungen parallel zu Z mit Mittelpunkten bei (10 mm, 10 mm) und (90 mm, 10 mm). Diese Anordnung ist eine Konstruktionsannahme. Die Bohrungen bilden keine Lager.
- Das Modell ist statisch und linear elastisch. Der angenommene Elastizitätsmodul beträgt 2.000 MPa, die Querkontraktionszahl 0,35. Die Elementsteifigkeit der quadratischen 20-Knoten-Hexaeder wird mit 3 × 3 × 3 Gaußpunkten integriert. Die Spannungskomponenten an gemeinsamen Knoten sind arithmetisch über die angrenzenden Elemente gemittelt. Andere Auswertungsmethoden können andere Spitzenwerte liefern.
- Die Balken-FEM mit zehn Elementen wird für die Vollstäbe mit der geschlossenen Biegelinie verglichen. Der 3D-Lauf prüft Elementvolumen, positive Jacobi-Determinanten an den Integrationspunkten, freie Restkräfte und die Auflagerreaktionen. Die Statik liefert am Fuß +2 N und −200 N·mm um Y.
- Die Werte für PETG sind Modellannahmen. Druckrichtung, Schichtverbund, Konturen, Füllgrad, Temperatur, Kriechen, Eigengewicht und dynamische Belastung bleiben offen. Aus der Rechnung folgt keine Traglastfreigabe für gedruckte Teile.

## Berechnung wiederholen

Optional im entpackten Hauptordner in einer Python-Umgebung ausführen. Getestet mit Python 3.12, NumPy 2.3.5 und SciPy 1.17.0.

```bash
python3 -m pip install numpy scipy
python3 Quellen/berechnen.py --ausgabe Neu
```

Der zweite Befehl erzeugt die vier Ergebnisordner in `Neu`. Die vorhandenen CAD-Dateien und Zeichnungen bleiben unverändert. Die SVG-Vorlagen in `Quellen/Vorlagen` sind zusätzlich in den FreeCAD-Dateien eingebettet.

## Übertragung auf einen Versuch

Für 100 mm **freie** Länge muss zwischen der tatsächlichen Klemmkante und dem Angriffspunkt der Kraft ein Abstand von 100 mm bleiben. Die CAD-Modelle enthalten keine zusätzliche Einspannlänge. Ein zwischen Schraubstockbacken gehaltener Stab von insgesamt 100 mm hat daher eine kürzere freie Länge. Für den praktischen Vergleich zuerst die unbelastete Lage messen und die Absenkung bei identischer freier Länge und gleicher Last bestimmen.
