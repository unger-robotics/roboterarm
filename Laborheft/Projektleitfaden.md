# Projektleitfaden · Ausgabe 3

**Was ist vor jedem Versuch zu prüfen?** Erst die Messkette ohne Antrieb kontrollieren. Danach die simulierten Entscheidungen prüfen. Reale Bewegungen sind ein eigenständiger, beaufsichtigter Versuch. Die folgenden Programmbeispiele für den Planer wählen ausschließlich den simulierten Treiber.

## Vorbereitung und Versuchsgrenzen · Blatt 1, 2 und 15

Die Aufgabe sieht zwei bis drei Personen mit Betreuung vor. Die eigene Umsetzung ist eine Abweichung davon. Bei Einzelarbeit die Referenz vor der Auswertung verdeckt festhalten und, soweit verfügbar, von einer zweiten Person unabhängig prüfen lassen. Die Herkunft der Aufgabe, der Software und der Auswertungen getrennt protokollieren.

| Auswahl | Was ist belegt? | Offene Gegenprobe |
|---|---|---|
| Waveshare 17257 | Bestand, Preis 54,90 € laut Projektstückliste, vier Servokanäle, starre Greiferausrichtung | Greiferweite an Spitze und engster Stelle, Reichweite beim realen Kegel |
| Funduino 4DOF Mini und verlinktes AliExpress-Beispiel | Beispiele auf dem Aufgabenblatt | Vergleich mit identischer Last, Öffnung, Versorgung, Ersatzteilen und Gesamtkosten. Keine Messwerte im Paket. |

K1 wurde von MG90S auf MG996R geändert. Nach einem Umbau Befestigung, neutrale Servostellung, Hebelposition, freie Kabel, mechanische Grenzen, Startwerte und Kopplung erneut dokumentieren. Frühere Pulswerte sind kein Einstellrezept. Vor dem Berühren beweglicher Teile Last und Arm sichern, Energiequellen trennen und unbeabsichtigtes Anlaufen verhindern. Mit montierter Schlaufe oder einer Stütze in der Startbahn keine Freigabe erteilen.

Der Mac versorgt das XIAO über USB. XIAO und HAT sind im Projekt mit GND, D4/SDA und D5/SCL verbunden. Die beiden Pull-ups mit je 4,7 kΩ gehen an XIAO-3V3. Am beschriebenen HAT bleiben P2/1 und P4/2 sowie P4/4 frei. Platinenrevision vor Ort kontrollieren. Die Einstellung 12 V und 1,4 A bezieht sich auf VIN. 12 V × 1,4 A ergeben 16,8 W als rechnerische Eingangsgrenze. Bei nur angenommenen 85 % wären das 2,86 A an 5 V vor weiteren Verlusten. Dieser Überschlag belegt keine Dauerstromreserve. Spannungseinbrüche sind unter realer Last separat zu messen.

### M0 · Bezug zwischen Befehl und Bewegung

Das [Firmwareprotokoll](https://github.com/unger-robotics/roboterarm/blob/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/firmware/README.md) arbeitet mit 115200 Baud und Zeilenende LF. Nur eine Anwendung darf die Schnittstelle benutzen. HILFE meldet Grenzen, ZUSTAND den Betriebszustand und die ausgegebenen Pulse. Ein nachgewiesener Istwinkel am Gelenk erfordert eine zusätzliche Messung.

FREIGABE steuert alle vier Kanäle im Abstand von einer Sekunde an. Ein echter Treiber kann schon beim Verbinden Bewegung auslösen. Für den manuellen Kanaltest erst die unbelastete Startstellung und die mechanischen Grenzen prüfen. PULS adressiert Achse, Pulsdauer und Rate. Kein Pulswert aus einem Beispiel wird automatisch übertragen. STOPP erhält das Steuersignal. SPERREN kann die Last fallen lassen. Funkstille stoppt die laufende Fahrt nach 500 ms. Die USB-Verbindung ersetzt keine Antriebsabschaltung.

## M1 und M2 · Blatt 3–5

Die Messungen mit bekannten Massen sind Vorversuche. Dokument 20 beschreibt zusätzlich einen Kraftversuch bis zum Nachgeben. Hier endet die Untersuchung beim ersten Anzeichen von Nachgeben, Rutschen, Brummen oder Erwärmung. Das größte stabil beobachtete Zusatzmoment lässt sich als Untergrenze für diese Pose berichten. Eine maximale Haltekraft oder ein Blockiermoment folgt daraus nicht. Keine Grenzlast durch Blockieren oder steigende Last erzwingen.

Für M1.3 bleibt die Pose gleich. Nur den erreichbaren horizontalen Abstand zur Schnur ändern. Bei jeder Änderung der Lastvorrichtung Schritt 02 von Blatt 4 wiederholen. Höhen immer an der Oberkante der vorderen Greifbacke messen. Für M2 die Last an derselben Stelle lassen und die Gesamtmasse einschließlich Aufhängung protokollieren. Der 2-N-Kraftmesser dient der unabhängigen Kontrolle einer separat aufgehängten Masse.

Drei Stufenmittel aus je fünf gültigen Versuchen liefern die Steigung c einer Ausgleichsgeraden mit freiem Achsenabschnitt. Die Zahl der Freiheitsgrade ist 3 − 2 = 1. Der Standardfehler im Notebook beschreibt die Geradenanpassung. Die 1-mm-Teilung des Lineals und Nullpunktdrift separat beurteilen. Bei c ≤ 0 keine Steifigkeit angeben.

## M3 und M4 · Blatt 6–8

Die nachfolgenden Befehle setzen eine eingerichtete, separate Kopie des [Projektstands](https://github.com/unger-robotics/roboterarm/tree/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf) voraus. Für die Beispiele vom Projektordner aus den Pfad zur vorhandenen Kopie eintragen.

```bash
LABOR="$PWD"
REPO="$HOME/roboterarm"
cd "$REPO"
python3 -m experiments.ring_test --driver mock_4dof --winkel 45 90 135 --radien 170 --z 16
python3 -m experiments.kreisscheibe --driver mock_4dof --winkel 45 90 135 --radien 170 --z 16
```

Diese Befehle prüfen die geplanten Punkte ohne Fahranforderung. Anschließend die Messmethode festlegen. Bei der realen Reihe mit derselben Endanfahrrichtung zehnmal je Ziel messen. Ein 10-mm-Raster löst die erwartete Streuung unter 1 mm nicht auf. Die Spitze aus Marker 10, dessen Höhe und dem gemessenen Versatz bestimmen. B nach dem Umsetzen über eine separat gemessene Kreisbahn kontrollieren. Der frühere 33-mm-Versatz und die Markerhöhe von 53 mm gelten für den dokumentierten Aufbau.

M4 trennt Antwort, geschätztes Rampenende, letzte Bewegung und erstes frisches Bild. Zeit aus einer monotonen Uhr am Rechner erfassen. Bei 300 µs Pulsweg und 100 µs/s sind 3 s Rampendauer zu erwarten. HALT ZIEL bestätigt den Ablauf im Controller. Gepufferte Kamerabilder und Belichtungszeit können die Bildauswertung verzögern. Für die Vorprobe Erstaufruf und zehn Wiederholungen getrennt ablegen.

## M5.1 · Kamera einmessen

1. C270 über dem Arm befestigen. Blatt 22 plan fixieren. Achsen, tatsächliche Bildgröße, H, C und B dokumentieren. Die Objektivachse zeigt senkrecht nach unten. Der Lotpunkt C kann seitlich von B liegen.
2. Die Datei in Pruefung/Testdaten ist ein absichtlich unpassender Altstand. Vorhandene Kalibrierdatei im Repository sichern und mit Blatt 22 neu einmessen. Detektor und Planer erst anschließend verwenden. Die vier Markenmitten liegen oben links beginnend bei (−120 | 160), (120 | 160), (120 | 25), (−120 | 25) mm.
3. Für die Kameraprogramme den Antrieb getrennt lassen. Jupyter-Vorschau beenden. Im GitHub-Ordner zunächst die ersten beiden Aufrufe einzeln ausführen. Die Taste q beendet die jeweilige Vorschau. In der zweiten Vorschau speichert c die Homografie.

```bash
cd "$REPO"
python3 -m experiments.kamera_ausrichten
python3 -m vision.calibration --preview --config config/waveshare_4dof.yaml
```

4. Die Transformation kann an exakt vier Punkten sehr gut passen und dazwischen falsch liegen. K1–K5 im selben Kamerabild separat markieren und die Abstände auswerten. Lernziel maximal 2 mm je Punkt. Bei Umbau, anderer Bildgröße oder Feldverschiebung neu beginnen. Für die automatische Anzeige ist eine separate Schätzung per `python3 -m experiments.hand_messung --dauer 600` möglich. Optisches Modell und mechanisches Lot unabhängig vergleichen. Werte in beiden YAML-Abschnitten vision_calibration und workspace_scan prüfen.
5. Nun im Repository `python3 -m vision.peg_detector --live --config config/waveshare_4dof.yaml` aufrufen. Mit m die Maske ansehen. Keine Bewegung bei unklarer Lage oder einem als Kegel erkannten Feldzeichen.

## M5.2 und M5.3 · Leerfeld und Bildvergleich

Im Laborordner mit aktivierter Python-Umgebung testen. Wer die vorigen Schritte im GitHub-Ordner ausgeführt hat, wechselt zunächst mit `cd "$LABOR"` zurück in den Laborordner. Die Referenzdateien aus dem geprüften GitHub-Stand liegen bereits in M5/Referenz. Für ein reales Leerbild den Dateinamen ersetzen.

```bash
python3 M5/Leerfeldtest.py M5/Leerfeld-digital.png
python3 M5/Leerfeldtest.py M5/Leerfeld-150dpi.png
```

Bei beiden Bildern wird zuerst die Transformation aus den vier Marken neu bestimmt. Die optionale Ausblendung vergrößert die Markenkontur um 10 % pro Seite. Eine verdeckte Kante kann echte Kegel abschneiden. Bei jeder Auflösung mit einem schwarzen Kegel neben der Maske gegenprüfen. Die Änderung wirkt nur im Leerfeldtest. Der unveränderte GitHub-Planer übernimmt sie nicht.

Für den Bildvergleich über alle 105 Bilder einen identischen, vorab festgelegten rechteckigen Ausschnitt ohne Markierungen und private Bildbereiche wählen. Alternativ alle PNGs bereits identisch zugeschnitten speichern. Die Bilder heißen B001.png bis B105.png. Je Lichtlage jede Sollklasse fünfmal neu aufbauen. 15 leere Bilder sind enthalten. L1 Deckenlicht, L2 Seitenlicht mit Schatten, L3 gedimmtes Mischlicht mit Reflexen. Aufnahme.csv für Lux, Quelle, Belichtung, Weißabgleich und Ausschnitt nutzen. Einstellbilder für HSV, Modellaufwärmung und Zeitlimit getrennt halten. Referenzen dokumentieren und während der Vorhersagen verdecken. Eine Kopie von Bildvergleich.csv mit den korrekten Referenzen füllen.

**Optionale Stapelprüfung** · Der GitHub-Detektor arbeitet pro Bild mit zurückgesetztem Zustand, Fenstergröße 1 und ausgeschaltetem Gedächtnis. Dessen Ergebnis ist bei keinem Objekt „Leer“, bei einem die erkannte Farbe und bei mehreren „Unklar“. Für die andere Spalte sendet Stapeltest.py dasselbe Bild als PNG an einen lokalen Ollama-Dienst auf 127.0.0.1. Die Modellantwort ist auf eine der acht Angaben von Blatt 17 begrenzt. Das erste Ergebnis zählt. Bei Fehler oder Zeitüberschreitung gilt „Unklar“. Die echte Referenz wird dem Modell nicht mitgeteilt.

Nach Einrichtung von Ollama und Start des lokalen Dienstes das Modell einmalig laden. Der folgende Ablauf setzt Aufnahmen im Ordner M5/Bilder, ein eigenes Einstellbild und eine ausgefüllte Referenzkopie voraus.

```bash
ollama pull qwen3-vl:8b-instruct
python3 M5/Stapeltest.py --liste M5/Referenz.csv --bilder M5/Bilder --ausgabe M5/Ergebnis.csv --warmup M5/Einstellbild.png --lokal --limit 120
python3 M5/Bildvergleich.py M5/Ergebnis.csv
```

Mit `--feld X Y BREITE HOEHE` denselben festen Ausschnitt in Pixeln auf beide Verfahren anwenden. Mit `--hsv-config` eine separate YAML mit vorab eingestellten HSV-Grenzen nutzen. Ohne `--lokal` bleibt die Modellspalte offen. Ergebnisse in eine neue Datei schreiben. Modellversion, Konfiguration, unklare Antworten und Laufzeiten protokollieren. Für die 7 × 8-Matrix zählt Unklar als Fehler. Der gepaarte exakte McNemar-Test vergleicht nur die Diskordanzen bei α = 0,05. Mehrfachkegel mit zwei bis sechs Objekten separat über Mehrere-Kegel.csv nach Anzahl, Farbe und Lage auswerten. Dazu zuerst einen Zuordnungsradius in Pixeln festlegen und jede Beobachtung höchstens einmal zuordnen. Dieser Mehrfachversuch ist manuell.

## M6 · Vergleich von Planung und Ausführung

Der Farbtest fragt nach einer Farbe. Im Planertest erhält das Modell die Szene und die Objektliste. Beide Programme im Repository mit gleicher Aufgabe und derselben simulierten Ausgangslage starten. Die zweite Zeile mit Planeraufruf setzt das lokale Modell voraus.

```bash
cd "$REPO"
python3 -m unittest tests.test_llm_planner -v
python3 -m ai.llm_planner --driver mock_4dof --backend fallback
python3 -m ai.llm_planner --driver mock_4dof --backend lokal
cd "$LABOR"
python3 M6/Logvergleich.py Simulation/data/llm_logs/decision_log_20261221_152242.json
```

Die beiden neu erzeugten JSON-Dateien in `$REPO/data/llm_logs/` anschließend gemeinsam an Logvergleich.py übergeben. Mit `--csv Vergleich.csv` die Übersicht ablegen. Pro Schritt zählen der tatsächliche Planer, gewählte Objekt-ID, Sollfarbe, Zone, Prüfung, Latenz, mögliche Fehler und die Einträge in fsm_trace. Ein Lauf mit Wechsel zu festen Regeln ist kein reiner Modellerfolg. Das Fehlerflag allein reicht zur Zuordnung nicht aus. Ein vertrauenswürdig klingender Begründungstext beweist keine richtige Zuordnung.

Der Standard-Mock enthält zwei vorgegebene Objekte. Für Verdeckung, volle Zone, falsche Farbe oder Leerszene sind separate Gegenproben erforderlich. Die Tests im Repository und die expliziten Laborregeln im Notebook haben unterschiedliche Reichweiten. Insbesondere die zusätzliche Prüfung der Sollfarbe darf dem GitHub-Schutzcode nicht zugeschrieben werden. Ein Aufruf mit echtem Treiber kann schon beim Verbinden Bewegung auslösen, auch mit --dry-run. Das Laborprojekt sendet keine Motorbefehle.

### Laufzettel und Auswertung

M6/Sortierlaeufe.csv verwendet ein Semikolon als Trennzeichen. In der Vorlage je begonnenem Versuch genau eine Zeile eintragen. Im Notebook wertet die letzte Codezelle die Datei bei erneuter Ausführung nach Modus getrennt aus. Weitere Läufe unter fortlaufender Nummer anfügen.

| Feld | Eintrag |
|---|---|
| Modus | Eindeutig kennzeichnen, etwa Handwahl, Mock-Regel, Mock-Modell, Arm-Regel, Arm-Modell, Arm-Rückfall. |
| Istfarbe, Erkannt | Verdeckte Referenz und erste Meldung getrennt führen. |
| Sollzone, Plan, Istzone | Soll aus Istfarbe. Links für Rot, Gelb, Lila. Rechts für Blau, Grün, Schwarz. Istzone bei verfehlter Zone „Keine“. |
| Zone_voll | Ja oder Nein vor dem Griff. Die übrigen Ablagen bleiben bei einem neuen Versuch stehen. |
| Zyklus_fertig | Ja bei abgeschlossener Umsetzung, Nein bei Ablehnung oder Abbruch. |
| Steht | Ja oder Nein nach abgeschlossener Ablage. |
| Log_ID, Schritt | Laufbezeichnung und Planerschritt. Erste Fehlerstelle und Sekunden gesondert notieren. |

**AK-04** · Mindestens zehn vollständige Umsetzungen über Kamera, Erkennung, Planer, Schutzprüfung und Arm mit Entscheidungsprotokoll. Die Zonenquote ist die Zahl der richtigen Zonen geteilt durch vollständige Zyklen. Die strengere Quote ist die Zahl der richtigen und aufrechten Ablagen geteilt durch alle Starts. Offene oder widersprüchliche Angaben vor der Bewertung klären. Der bestehende Excel-Bogen heißt „Sortieren“. Dessen H-Spalte „Voll?“ meint den vollständigen Zyklus. Die Trefferformel erfordert zusätzlich den aufrechten Stand. Für die beiden hier definierten Quoten ist der CSV-Bogen mit dem Notebook maßgeblich. Das bisherige Excel-Blatt „Farben“ kennt nur sieben Antwortklassen. Für unklare Ergebnisse die CSV-Auswertung verwenden.

**Spielzeug oder mehr?** Die wiederholten Umsetzungen zeigen die Eignung für bekannte Zielpunkte im geprüften Aufbau. Für wechselnde Szenen fehlen die reale Trefferquote, Fehleranalyse und unabhängige Wiederholung. Für das Urteil Materialkosten, Masse, Austauschaufwand, wiederholbare Kalibrierung, Lichtabhängigkeit und die fehlende Gelenkrückmeldung getrennt beurteilen. Die Aufgabe gibt keine Mindesttrefferquote vor.
