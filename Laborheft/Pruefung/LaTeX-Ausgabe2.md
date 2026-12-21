# Quellenprüfung · Laborheft RC-Servo-Roboterarm

Stand 21. Dezember 2026 · Projekt 2 · Ausgabe 2

## Welche Vorlage ist vollständig?

| Geprüfte Datei | Ergebnis |
| --- | --- |
| `heft.py` | Im separaten Verzeichnis ausgeführt. Der ReportLab-Generator erzeugt 14 Seiten. Die zehn späteren Blätter fehlen in diesem Stand. |
| `audit.py` | Prüft die Tabellenkalkulation. Hier liegt kein weiterer Heftgenerator vor. |
| `Roboterarm-Projekt2.zip` | Archivprüfung bestanden. Die 19 Dateien enthalten das 24-seitige Laborheft und ergänzende Projektdateien. Es fehlt eine TEX-Datei oder ein vollständiger Generator für diese Ausgabe. |
| `Roboterarm-Laborheft.pdf` | Der extrahierte Text der Einzel-PDF stimmt auf allen 24 Seiten mit der PDF im Projektpaket überein. Diese Ausgabe bildet die Grundlage der Neufassung. |
| `RC-Servo-Roboterarm.pdf` | Aufgabenblatt zum Sortierversuch. Der Vergleich der Verfahren zur Bilderkennung und die Prüfung der Planung bleiben getrennt. |
| `M1-1-Halteprobe-14g(1).pdf`, S. 1 | Drei Läufe je Reihe. Die Werte für A und B stehen auf Blatt 03 getrennt, da unterschiedliche Größen protokolliert wurden. |
| `M1-2-Messblatt-130mm.pdf`, S. 1 und `Roboterarm-Auswertung.xlsx`, Blatt „Bestand“ | Beide Quellen belegen übereinstimmend die folgende Korrektur. |

## Fachliche Korrektur auf Blatt 03

In der bisherigen 24-seitigen PDF stand für M1.2 bei 26 g und 130 mm am Netzteil die Folge **14 / 14 / 24 mA**. Das Messblatt protokolliert für alle drei Durchläufe jeweils **0,014 / 0,014 / 0,014 A** vor, während und nach Belastung. In der Arbeitsmappe bestätigen die Zellen H14 bis J16 diese neun Ablesungen in mA. Auch der ältere Generator enthält den richtigen Endwert.

Die LaTeX-Fassung gibt deshalb **14 / 14 / 14 mA** an. An den Höhen 140 / 139 / 140 mm und dem äußeren Lastmoment 33,16 N·mm ändert sich nichts. Die Ausgangsdateien blieben unverändert.

## Rechenproben

- Bei 14 g und 130 mm ergeben sich 0,13734 N und 17,8542 N·mm. Bei 26 g und 130 mm ergeben sich 0,25506 N und 33,1578 N·mm. Für beide gilt g = 9,81 m/s².
- Die Offline-Rechenhilfe `Kameraplan.py` liefert im synthetischen Beispiel aus Blatt 09 und 11 für H = 400 mm und h = 24 mm die Objektmitte (56,40 | 134,30) mm. Der Radius beträgt 170,34 mm, der Winkel 69,74°.
- Die separate Vergleichsrechnung von Blatt 23 ergibt mit H = 498,8 mm und h = 12 mm die Objektmitte (58,89 | 135,66) mm. Der Radius beträgt 172,49 mm, der Winkel 69,12°. Die Kameraposition des aktuellen Aufbaus bleibt vor Ort zu messen.

## Technische Prüfung der LaTeX-Fassung

| Prüfung | Befund |
| --- | --- |
| Übersetzung mit latexmk und XeLaTeX | Vollständiges Paket und einzelne TEX-Datei jeweils 24 Seiten. Keine übervollen Satzboxen, fehlenden Zeichen oder offenen Querverweise im abschließenden LaTeX-Protokoll. |
| Seitenaufbau | 22 A4-Seiten hoch und 2 A4-Seiten quer. Blatt 21 enthält das einzige Rasterbild. Die Zeichnungen und Prüffelder bestehen aus TikZ-Vektoren. |
| Navigation | 24 Lesezeichen mit denselben Titeln und Zielen wie in der Vorlage. 35 interne Verweise im Arbeitsplan. Alle 14 externen Zieladressen stimmen mit der Vorlage überein, davon 10 zu GitHub. |
| Druckmaß | Auf Blatt 14 und 22 beträgt die Kontrollstrecke in der PDF jeweils 100,00 mm, gerundet auf 0,01 mm. |
| Markenerkennung | OpenCV erkannte auf den gerasterten Bildern von Blatt 22 bei 96, 150 und 300 dpi jeweils die IDs 0, 1, 2 und 3 aus DICT_4X4_50. Die größte Abweichung der digitalen Mittelpunkte lag bei 300 dpi unter 0,03 mm. |

Das LaTeX-Projekt ist neu gesetzt. Die Ausgangs-PDF wird beim Übersetzen nicht eingelesen. Zeilenumbrüche, Schriftbild der Formeln und Abstände können von der Vorlage abweichen. Die Einträge im Arbeitsplan führen jetzt einzeln zu den Seiten. Auf dem Prüfsystem meldete der PDF-Treiber eine fehlende japanische Schriftzuordnung (`kanjix.map`). Alle im Heft verwendeten Schriften sind eingebettet.

Die Prüfung der Links vergleicht die Zieladressen mit der Vorlage. Die Verweise auf [GitHub](https://github.com/unger-robotics/roboterarm/tree/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf) und die dokumentierte Simulation beziehen sich auf den im Ausgangsheft angegebenen Stand. Eine erneute Prüfung des aktuellen Hauptzweigs, ein Papierausdruck, eine Kameraaufnahme und eine Fahrt am realen Arm waren nicht Teil der Prüfung.
