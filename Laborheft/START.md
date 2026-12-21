# RC-Servo-Roboterarm · Projekt 2

**Was lässt sich mit dem vorhandenen Arm zuverlässig sortieren?**  
Ausgabe 3 · 21. Dezember 2026 · Waveshare 17257 · C270 senkrecht über dem Arbeitsfeld

Das Projekt beginnt mit den gemessenen Halteproben. Zehn Umsetzungen zwischen zwei bekannten Punkten sind dokumentiert. Ob das System wechselnde Kegelfarben erkennt und aufrecht in die richtige Zone stellt, muss ein eigener Sortierversuch zeigen.

## In fünf Minuten zum Rechenbeispiel

1. ZIP ganz entpacken. [Laborheft](Laborheft/Roboterarm-Laborheft-LaTeX.pdf) und [sechs Schaubilder](Grafiken/Roboterarm-Schaubilder.pdf) öffnen. Blatt 1 enthält einen anklickbaren Arbeitsplan.
2. Im Terminal in den entpackten Ordner `Roboterarm-Projekt2` wechseln. Auf dem Mac lässt sich der Ordner nach `cd ` ins Terminal ziehen. Empfohlen ist Python 3.12. Beim ersten Einrichten werden die Python-Pakete aus dem Internet geladen.
3. Im Projektordner ausführen.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python Pruefung/selbsttest.py
python -m jupyterlab Rechenhilfen/Roboterarm-Kameralabor.ipynb
```

Danach in JupyterLab den Python-Kernel wählen und alle Zellen der Reihe nach ausführen. Beim nächsten Start genügen die Aktivierungszeile und der letzte Befehl. Die gespeicherten Abbildungen lassen sich schon vor dem Ausführen ansehen. Das interaktive Bedienfeld in Kapitel 5 entsteht beim Ausführen der Zelle. Der Zugriff auf die Kamera erfolgt erst mit **Live starten** am Rechner, auf dem der Kernel läuft.

**Erste Kontrolle** · Im Modellbild ist O1 bei (520 | 126) px markiert. H = 400 mm, C = (0 | 92) mm, h = 24 mm ergeben Q = (56,40 | 134,30) mm. Mit h = 0 mm verschiebt sich Q um 4,50 mm. Nach Änderung der Farbe den freien Platz erneut bestätigen. Die reale Kamerahöhe und das Lot sind vor Ort zu messen.

## Wo liegt was?

| Teil | Inhalt und Einstieg |
|---|---|
| [Laborheft](Laborheft/README.md) | 24 A4-Seiten als PDF und bearbeitbarer XeLaTeX-Quelltext mit Foto, Schriften und Lizenzen |
| [Grafiken](Grafiken/Roboterarm-Schaubilder.pdf) | Sechs einzeln editierbare 16:9-SVGs, zusätzlich als gemeinsames PDF |
| [Rechenhilfen](Rechenhilfen/Roboterarm-Kameralabor.ipynb) | Notebook mit 7 Kapiteln, Kameraplan.py und bisherige Excel-Arbeitsmappe |
| [Messdaten](Messdaten/README.md) | Ringtest und zehn Umsetzungen vom 13.12.2026 aus GitHub |
| [M5](M5/ArUco-A4.pdf) | Zwei Druckvorlagen, Leerfeldtests, Bildaufnahme, Modellvergleich und Statistik |
| [M6](M6/Sortierlaeufe.csv) | Laufbogen, getrennte Quoten und Logvergleich |
| [Simulation](Simulation/data/llm_logs/decision_log_20261221_152242.json) | Archivierter Regelplanerlauf mit drei schematischen Szenenbildern |
| [Projektleitfaden](Projektleitfaden.md) | Werkstatt, Messmethoden, optionale GitHub-Aufrufe, lokale KI und Auswertungsregeln |
| [Prüfbericht](Pruefung/Ergebnisse.md) | Befunde, Änderungen, ausgeführte Tests und noch offene Praxisversuche |
| Aufgabe und Eingangsprüfung | `Quellen/RC-Servo-Roboterarm.pdf` und `Quellen/PRUEFUNG.md`, unveränderte Unterlagen zur Aufgabenstellung und zur vorigen Ausgabe, nur in der lokalen Fassung |

## Welches Schaubild passt zum Versuch?

| SVG | Frage | Laborheft |
|---|---|---|
| [01 · Systemaufbau](Grafiken/01-Systemaufbau.svg) | Was übernehmen Mac, XIAO, HAT und Servos? | 2, 15, 21 |
| [02 · Versuchsreihe](Grafiken/02-Versuchsreihe.svg) | Was messen M1 bis M6? | 3–12 |
| [03 · Mathematik](Grafiken/03-Mathematik.svg) | Wie hängen Kraft, Gelenkwinkel und Greifpunkt zusammen? | 3–6, 9, 11, 23 |
| [04 · KI-Vergleich](Grafiken/04-KI-Vergleich.svg) | Wie lassen sich zwei Verfahren an denselben Bildern vergleichen? | 10, 17–19 |
| [05 · Kamera](Grafiken/05-Kamera-senkrecht.svg) | Was unterscheidet den Lotpunkt C von der Drehachse B? | 9, 21–23 |
| [06 · Planer und Quoten](Grafiken/06-Planer-und-Quoten.svg) | Wer hat entschieden und welcher Versuch zählt im Nenner? | 12, 19, 20, 24 |

Die Grafiken sind schematisch. Ausschließlich [Blatt 14](M5/Handwahl-A4.pdf) und [Blatt 22](M5/ArUco-A4.pdf) als Messvorlage in A4 quer bei 100 % verwenden. Den 100-mm-Strich nachmessen.

## Grenzen

Das Paket enthält alle Laborunterlagen. Python-Rechnungen und die mitgelieferten Beispiele arbeiten eigenständig. Die Antriebssoftware und die Firmware verbleiben im [separaten GitHub-Projekt](https://github.com/unger-robotics/roboterarm/tree/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf). Für den Bildtest enthält M5/Referenz den Detektor, die Kalibrierfunktionen und die YAML aus diesem Stand. Zum Starten des GitHub-Planers ist das vollständige Repository mit seinen Abhängigkeiten erforderlich. Für den optionalen Modellvergleich werden Ollama und das lokale Modell benötigt. Das Öffnen des Notebooks aktiviert keinen Antrieb. Das Paket enthält ein Werkstattfoto und Projektunterlagen. Vor einer öffentlichen Weitergabe private Inhalte prüfen. Im öffentlichen GitHub-Projekt fehlen deshalb das Werkstattfoto und der Ordner Quellen. Das Laborheft-PDF dort ist ohne Foto gesetzt und zeigt auf Blatt 21 einen Platzhalter.
