# RC-Servo-Roboterarm · Projekt 2

**Wie zuverlässig sortiert der Arm Halmakegel?** Das Laborheft enthält den vollständigen Ablauf. Die Seiten 2 bis 14 behalten ihre bisherigen Themen. Das Arbeitsblatt auf Seite 21 bezieht sich auf den fotografierten Aufbau mit senkrechter Kamera.

## Einstieg am Tisch

1. Aufbau und Anschlüsse auf Seite 2 und 15 kontrollieren. Für den nächsten mechanischen Versuch M1.3 auf Seite 4 verwenden.
2. Für den Kameratest die Antriebe getrennt lassen. Die Vorlage im Ordner M5 auf DIN A4 quer bei 100 % drucken. Der Kontrollstrich muss 100 mm messen. Die vier Marken sind 30 mm breit. Für die manuelle Punktwahl liegt ein eigenes Blatt auf Seite 14.
3. Die Kamera blickt senkrecht nach unten. Höhe H und Lotpunkt C neu bestimmen. Der Abstand zur Drehachse folgt aus der Messung. Die Werte im Notebook stammen aus einem Rechenbeispiel. Die Geometrie im Repository dokumentiert eine frühere Aufnahme.
4. Das leere Feld vor dem ersten Kegel prüfen. Anschließend den Farbtest auf Seite 17 vorbereiten. Erst nach der Bildprüfung den simulierten Ablauf mit dem Entscheidungsprotokoll auf Seite 19 vergleichen.

## Was enthält das Paket?

- Das Laborheft umfasst 24 Seiten. Auf Seite 24 stehen Links zum [geprüften GitHub-Stand](https://github.com/unger-robotics/roboterarm/tree/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf). Das PDF liegt nur in der lokalen Fassung, nicht im öffentlichen Repository.
- Im Ordner Grafiken liegen fünf bearbeitbare SVG-Tafeln. Die fünfte Tafel erklärt die senkrechte Blickrichtung.
- Im Ordner Rechenhilfen liegen die bisherige Arbeitsmappe, die Offline-Rechenhilfe und das Jupyter-Notebook. Sie bleiben unverändert. Das Kameralabor dient der manuellen Punktwahl. Seine erste Zelle enthält die Einrichtung. Eine Farbe und einen freien Platz von Hand auszuwählen gehört zur Übung.
- Im Ordner M5 liegen Druckvorlage, digitales Leerbild, der getrennte Maskentest sowie die CSV-Tabelle mit Auswertung. Kein Programm in diesem Ordner sendet Befehle an den Arm.
- Der Ordner Simulation enthält das tatsächliche Protokoll und die drei schematischen Bilder des ausgeführten Regeltests. Die Objektlisten der Simulation stammen aus dem Programm. Sie belegen keine Kameraleistung. Der Eintrag dry_run=false gilt hier für die simulierte Firmware mit mock_4dof. Das Ergebnis belegt zwei fehlerfrei durchlaufene Programmfolgen.

## M5 · Leerfeldtest ohne Armverbindung

Der Test nutzt die installierten Python-Abhängigkeiten des lokalen Repositorys und dessen Detektor. In den Ordner M5 wechseln. Im ersten Befehl den Pfad zur lokalen Kopie des Projekts einsetzen.

```bash
REPO="$HOME/roboterarm"
python3 Leerfeldtest.py --repo "$REPO" Leerfeld-digital.png
```

Der digitale Probelauf bei 1095 × 774 px mit OpenCV 5.1.0 ergab vier schwarze Kandidaten ohne Maske und null mit Maske. Zusätzlich blieb ein schwarzer synthetischer Testkreis außerhalb der Marken sichtbar. Die tatsächlich beobachteten Zahlen können je nach Kamera, Auflösung und Softwarestand abweichen.

Für die Wiederholung ein unverändertes Bild des leeren Feldes als PNG oder JPEG ohne eingeblendete Nummern und Texte verwenden. Im zweiten Durchgang einen realen schwarzen Kegel neben das Feld der Marken und innerhalb des Sichtbereichs stellen. Zum Vergleich die Dateinamen im Aufruf ändern. Die Maske vergrößert jede Markenkontur um 10 % der Kantenlänge je Seite. Ein Objekt am Rand kann dadurch verschwinden. Vor dem Modellvergleich das gewählte Suchfeld und die Ausschlüsse für beide Methoden identisch festhalten. Der Test verändert weder den Quellcode des Projekts noch die laufende Erkennung.

## M5 · 105 Sollbilder auswerten

Eine Kopie der Tabelle mit Semikolon als Spaltentrenner und UTF-8-Kodierung bearbeiten. Jede Zeile enthält eine neutrale ID und eine Lichtlage. Die Reihenfolge vor der Aufnahme zufällig festlegen. Pro Lichtlage fünf verschiedene Aufnahmen je Klasse verwenden. Die zulässigen Einträge lauten Blau, Rot, Grün, Gelb, Schwarz, Lila und Leer. Als Antwort ist zusätzlich Unklar erlaubt. Ein Ausfall zählt als Unklar. Ein leeres Eingabefeld steht für eine noch ausstehende Bearbeitung.

```bash
python3 Bildvergleich.py Bildvergleich.csv
```

Referenz und beide Vorhersagen gemeinsam ergänzen. Unbearbeitete Zeilen dürfen leer bleiben. Zeitangaben in Millisekunden sind optional. Die Auswertung nennt ihre jeweilige Stichprobengröße. Die CSV-Auswertung benötigt Python 3.9 oder neuer und verwendet die Standardbibliothek. Sie wertet die Einträge aus. Den Modellaufruf dokumentiert das Arbeitsblatt auf Seite 17.

## Grenzen

Das verknüpfte Repository beschreibt eine eigenständige Umsetzung. Die Kamera ist am gezeigten Arbeitsplatz noch einzumessen. Für das Ergebnis der realen Sortierreihe fehlen Messdaten. Der Zugriff auf den echten Treiber kann schon beim Verbinden Bewegung auslösen, auch mit --dry-run. Für Simulationen ausschließlich mock_4dof verwenden. Der Quellcode des Repositorys blieb dabei unverändert.
