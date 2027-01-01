---
title: "Projekt 2 – Modulare Roboterarm-Plattform (4-DOF → SO(101))"
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Repository-Übersicht"
tags:
  - roboterarm
  - waveshare-4dof
  - so101
  - esp32s3
  - opencv
  - aruco
  - llm-planner
  - safety
  - din461
---

# Modulare Roboterarm-Plattform (Stufe 0: 4-DOF $\rightarrow$ Stufe 1: SO(101))

Die Aufgabe stammt als Idee aus dem Projektrahmen „RC-Servo-Roboterarm“ von Jörn Loviscach ([j3l7h.de](https://j3l7h.de/lectures/2627ws/Projekt_2/)); umgesetzt ist sie eigenständig, ohne Betreuung.

Hardware-entkoppeltes Python- und Firmware-Repository für **Projekt 2: RC-Servo-Roboterarm** (Stufe 0: Waveshare 17257 + Seeed XIAO ESP32-S3; Stufe 1: 6-DOF SO(101) Follower mit Feetech STS3215; ausbaufähig auf Stufe 2: Leader + Follower).

**[Arbeitsplan zur KI-gestützten Farbsortierung](doku/projekt/rc-servo-arbeitsplan-ki.md) (Entwurf).** Der Plan beschreibt, wie die KI einen Kegel und seine Zielzone auswählt, die Steuerung den Griff prüft und ein Bildvergleich die Ablage bestätigt.

## Der Arm in Bewegung

![Animation: Der Roboterarm greift einen roten und einen blauen Spielkegel und stellt sie in die passend farbigen Kreise auf dem Kalibrierblatt.](doku/images/konstruktion/roboterarm-17257-sortieren.gif)

Der Waveshare 17257 (Stufe 0) sortiert zwei Kegel nach Farbe. Das Modell ist in FreeCAD konstruiert und in Blender animiert. Greifhöhe, Sortierzonen und Ablauf entsprechen `config/waveshare_4dof.yaml` und `ai/llm_planner.py`. Es ist eine Animation und keine Messung: Kräfte, Spiel und Servofehler kommen darin nicht vor.

## Konstruktion

![Zusammenbauzeichnung RA-17257-01 des Roboterarms: Ansicht von links und von vorn, Draufsicht, räumliche Ansicht und Stückliste mit 19 Positionen.](doku/images/konstruktion/roboterarm-17257-zusammenbau.png)

Maße ohne Klammern sind am eigenen Arm gemessen. Maße in Klammern stammen aus dem Maßbild von Waveshare oder aus Fotos und können etwa 2 mm danebenliegen. Das Blatt ist eine Studie und nicht für die Fertigung freigegeben.

- [`Roboterarm-17257/`](Konstruktion-3D-Druck/Roboterarm-17257/): dieser Arm als FreeCAD- und STEP-Modell, Zeichnungen, Messplan, Blender-Animation und Kraftsimulation im Browser
- [`Oberarm-FreeCAD-FEM/`](Konstruktion-3D-Druck/Oberarm-FreeCAD-FEM/): der Oberarm als voll parametrisches Modell mit Zeichnung und FEM
- [`Roboterarm-FreeCAD-FEM/`](Konstruktion-3D-Druck/Roboterarm-FreeCAD-FEM/): Lernblätter zum Konstruieren und ein Biegestab mit FEM-Rechnung
- [`Blender-Lernbeispiele/`](Konstruktion-3D-Druck/Blender-Lernbeispiele/): Zahnradpaar und vereinfachter Roboterarm als Blender-Skripte
- [FreeCAD, Blender und Three.js am Roboterarm](doku/lernen/rc-servo-freecad-blender-erklaeren.md): welches Programm wofür, und woher die Bewegung kommt

Die [technische Zeichnung](Konstruktion-3D-Druck/Roboterarm-17257/Roboterarm-17257-Zeichnung.pdf) umfasst drei A3-Blätter. Das [FreeCAD-Makro](Konstruktion-3D-Druck/Roboterarm-17257/README.md#zeichnung-exportieren-und-prüfen) fügt sie mit `qpdf` zusammen und prüft das Ergebnis. Die vorhandene PDF lässt sich auch ohne FreeCAD prüfen.

```sh
python3 Konstruktion-3D-Druck/Roboterarm-17257/Quellen/roboterarm_pdf.py
```

## Öffentlicher Stand

Dieses Repository ist eine bereinigte Kopie des lokalen Arbeitsstands; die Entwicklung mit voller Historie läuft lokal, hier erscheinen geprüfte Stände. Nicht enthalten sind:

- Unterlagen Dritter: die Aufgabenstellung und die Datenblätter und Anleitungen in `doku/datenblatt/` (dort stehen die Bezugsquellen in `README.md`),
- das KI-Protokoll mit den Prompts im Wortlaut und eine nachgezeichnete Buchabbildung (Urheberrecht),
- Fotos und Videos der Messläufe unter `data/` sowie die erzeugten Plots unter `plots/`,
- das Werkstattfoto des Laborhefts (das PDF in `Laborheft/Laborheft/` zeigt dort einen Platzhalter) sowie Aufgabenstellung und Eingangsprüfung zum Laborheft,
- lokale Werkzeugeinstellungen.

Code steht unter der MIT-Lizenz, Texte, Grafiken, Messdaten und CAD-Modelle unter CC BY 4.0; Einzelheiten in `LICENSE`.

## Modulstruktur

```text
roboterarm/
├── README.md
├── requirements.txt
├── doku/                                  # links.md (Obsidian-Vault)
│   ├── docs/                                # 00_INDEX.md und die nummerierten Dokumente 01_… bis 21_… (md + pdf)
│   ├── hardware/                            # Stückliste Stufe 0, Kostenübersicht (md + pdf)
│   ├── messungen/                           # Messblatt Arm, Achsenbereiche, Oszilloskop, befehle.md, Rohnotizen, stellen.json
│   ├── projekt/                             # Pläne (7 Blätter), Roadmap, Code-Regeln (md + pdf)
│   ├── lernen/                              # Herleitung des PWM-Takts, Kinematik und ArUco, FreeCAD/Blender/Three.js, Lernschritt erklärt
│   ├── imrad/                               # IMRAD-Bericht Stufe 0 mit Leitfaden, Checklisten, references.bib
│   ├── buecher/                             # Buchauszüge Schäuffele/Zurawka und Spanner
│   ├── leitfaeden/                          # Normen für Schaltpläne in Kfz und Robotik
│   ├── datenblatt/                          # HAT, PCA9685, RT9193, MP1584, I²C, Waveshare 17257, XIAO, Stativ, Lampe
│   └── images/                              # messungen/ (Fotos, Oszilloskop), plaene/ (SVG-Blätter, Roadmap), lernen/, buecher/, konstruktion/
├── Konstruktion-3D-Druck/                   # Roboterarm-17257/: der Arm als FCStd, STEP, Zeichnung, Messplan, Blender-Animation, Simulation;
│                                            #   Roboterarm-FreeCAD-FEM/: Lernblätter (md + html, pdf), Biegestab V4/V8/B4/B8 als FCStd, STEP, 3MF, Zeichnung, FEM, berechnen.py;
│                                            #   Oberarm-FreeCAD-FEM/: Oberarm S–E voll parametrisch als FCStd, STEP, Zeichnung, FEM mit CalculiX;
│                                            #   Blender-Lernbeispiele/: Zahnradpaar und Roboterarm als Blender-Skripte
├── Laborheft/                               # START.md, Projektleitfaden, Laborheft als LaTeX und PDF, sechs SVG-Tafeln,
│                                            #   M5 (Druckvorlagen, Leerfeld-, Stapel- und Bildvergleich), M6 (Sortierläufe), Messdaten,
│                                            #   Rechenhilfen (xlsx, Kameraplan.py, Notebook), Prüfung (Selbsttest, Berichte), Simulation
├── Makefile                                 # baut die PDFs der Notizen in doku/<ordner>/ und von doku/docs/01_ bis 21_ (Pandoc und LuaLaTeX)
├── latex/                                   # Style, Lua-Filter, Schriften; Stolpersteine in BUILD-HINWEISE.md;
│                                            #   schreiben_md_pdf, Stand 75a7a9c
├── config/
│   ├── waveshare_4dof.yaml                  # Stufe 0: gemessene Kinematik, 12 V / 1,4 A, XIAO ESP32-S3, Vision, LLM
│   └── so101_follower.yaml                  # Stufe 1: 6-DOF SO(101), 12 V STS3215, Block-Read, Peephole, LLM
├── drivers/
│   ├── base.py                              # Verbindlicher Schnittstellenvertrag (RobotArmBase & ArmState)
│   ├── waveshare_4dof.py                    # Stufe-0-Treiber (Einzelachsfahrten gegen die echte Firmware + SIL-Nachbildung)
│   ├── kinematik_4dof.py                    # Gemessene Kinematik: Stützstellen je Achse, Kopplung, Drehachse
│   ├── rc_servo_protokoll.py                # Zeilenformat der Firmware (ZUSTAND, HILFE)
│   └── so101_follower.py                    # Stufe-1-Treiber (STS3215 Block-Read, Schutzlimit vor Torque Enable, Peephole)
├── firmware/
│   ├── README.md                            # Bauen/Hochladen, Verdrahtung (12 V / 1,4 A) & Zeilenprotokoll
│   ├── platformio.ini                       # XIAO ESP32-S3 Plus + Umgebung native für die Tests
│   ├── src/  lib/  test/                    # Firmware Etappe 1: FREIGABE, SPERREN, STOPP, ZUSTAND, HILFE, FAHRE, PULS (38 Tests)
├── vision/
│   ├── calibration.py                       # Logitech C270 HD ArUco-Homographie, Drift-Check, Live-Vorschau, A4-Generator
│   └── peg_detector.py                      # Zeitlicher Tiefpass, CLAHE/HE, Millimeterpapier-Filter, Schwerpunkt, Gedächtnis, SoM
├── ai/
│   └── llm_planner.py                       # Function Calling gegen RobotArmBase, Set-of-Mark-Prompt, HAZOP/STPA-Wächter, JSON-Log
├── experiments/
│   ├── workspace_heatmap.py                 # Messreihe M3 gegen RobotArmBase -> CSV (24 Spalten) + DIN-Plots (PDF/SVG)
│   ├── umsetzen.py                          # Umsetztest AK-01: Kegel zwischen den Stellen G1 und A1 hin und her setzen
│   ├── kreisscheibe.py                      # Stufe 0: Polarraster um die Drehachse anfahren, optional Kamera je Punkt
│   ├── ring_test.py                         # Stufe 0: Ring in Greifhöhe prüfen (begrenzende Achse je Radius)
│   ├── hand_messung.py                      # Arm stromlos von Hand führen, Kamera misst Haltepunkte (solvePnP)
│   ├── achse1_messen.py                     # Stufe 0: Tabelle von Achse 1 (Unterarm) mit der Kamera nachmessen
│   ├── achse2_bereich.py                    # Stufe 0: oberen Bereich von Achse 2 (Oberarm) ausmessen und erweitern
│   ├── drehachse_messen.py                  # Stufe 0: Drehachse von Achse 0 als Kreis durch die Orte von Marker 10
│   ├── drehbereich.py                       # Stufe 0: Drehbereich von Achse 0 ausmessen (3 Uhr bis 9 Uhr)
│   ├── positionen_wiederholen.py            # Stufe 0: von Hand gezeigte Positionen mit Kamera wieder anfahren (Teach-in)
│   └── kamera_ausrichten.py                 # Live-Bild der C270 zum Ausrichten über dem A4-Feld
├── templates/
│   ├── din_plot_template.py                 # DIN 461/1313 & Tufte Matplotlib-Vorlage (PDF/SVG, Dezimalkomma, farbenblinden-sicher)
│   └── messprotokoll_vorlage.csv            # Präregistriertes Open-Data-Rohdatenschema
└── tests/
    ├── test_roboterarm_pdf.py               # A3-Zeichnung, Blattfolge und Abbruch bei PDF-Warnungen
    ├── test_waveshare_4dof.py               # Unit-/SIL-Tests Stufe 0 gegen die nachgebildete Firmware
    ├── test_kinematik_4dof.py               # Kinematik gegen die angelernten Stellen G1/A1, YAML = Messwerte
    ├── test_umsetzen.py                     # SIL-Test des Umsetztests AK-01
    ├── test_kreisscheibe.py                 # SIL-Test des Polarrasters um die Drehachse
    ├── test_ring_test.py                    # SIL-Test des Ring-Arbeitsraums von Stufe 0
    ├── test_drehachse_messen.py             # Kreis durch die Orte von Marker 10
    ├── test_workspace_heatmap.py            # CSV-Zuordnung der Messreihe M3 (AK-02)
    ├── test_so101_driver.py                 # Unit-/SIL-Tests Stufe 1
    ├── test_vision.py                       # OpenCV-Tests für ArUco-Homographie, Drift-Check & 6-Farben-Kegelerkennung
    └── test_llm_planner.py                  # HAZOP/STPA-, SOTIF-, Degradation- & JSON-Audit-Log-Tests (Stufe 0 & 1)
```

## Schnellstart (macOS / Linux)

Alle Befehle für den Betrieb am Arm (Monitor, Greifer, Umsetztest AK-01, Arbeitsraum, Kamera, Sortierlauf) stehen mit Erklärung in `doku/messungen/befehle.md`, Verdrahtung und Abläufe in `doku/projekt/rc-servo-plaene.md`.

```zsh
# 1. Abhängigkeiten im virtuellen Environment installieren
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Alle Unit- & SIL-Tests ohne Hardware ausführen (Stufe 0 + Stufe 1 + Vision + LLM/HAZOP)
python3 -m unittest discover -s tests -v

# 3. A4-Kalibrierblatt (Passmarken 0..3, Grundlinie y = 0 liegt 20 mm über der Blattkante) erzeugen,
#    100 % drucken; Vorderkante der Arm-Bodenplatte an die Grundlinie, Drehachse bei (-2,6 | -25,5) mm [gemessen 2026-12-13]
python3 -m vision.calibration --generate-sheet data/aruco_a4_sheet.png --config config/waveshare_4dof.yaml

# 3a. Firmware für Stufe 0 testen, bauen und hochladen (PlatformIO)
pio test -d firmware -e native
pio run -d firmware -t upload

# 4. Live-Vorschau der Logitech C270 HD zur ArUco-Homographie starten ([c] kalibriert & speichert H)
python3 -m vision.calibration --preview --config config/waveshare_4dof.yaml

# 5. Live-Kegelerkennung mit Set-of-Mark-Overlay testen ([h] HE-Modus, [m] Maske, [s] Snapshot+JSON)
python3 -m vision.peg_detector --live --config config/waveshare_4dof.yaml

# 6. Messreihe M3 auf Stufe 0: Polarraster um die Drehachse mit Kamera je Punkt
#    (Stufe 0 erreicht den Tisch nur auf einem Ring; doku/17, Zeile „Wiederholgenauigkeit“)
python3 -m experiments.kreisscheibe --driver waveshare_4dof --fahren --kamera

# 6a. Workspace-Heatmap im SIL; auf Stufe 1 dasselbe Raster für den Stufenvergleich AK-02
python3 -m experiments.workspace_heatmap \
  --driver mock_4dof \
  --out-csv data/m3.csv \
  --out-plot plots/m3

# 7. LLM-Planer im SIL-Trockenlauf testen (schreibt JSON-Entscheidungslog nach data/llm_logs/);
#    mock_4dof nimmt Kegel und Sortierzonen auf dem erreichbaren Ring aus config/waveshare_4dof.yaml
python3 -m ai.llm_planner \
  --driver mock_4dof \
  --backend fallback \
  --instruction "Sortiere rote Kegel nach links und blaue Kegel nach rechts."

# 8. Trockenlauf am Arm mit Kamera und lokalem multimodalem LLM (Ollama auf dem Mac, kein API-Schlüssel):
#    --dry-run nimmt Bilder auf, plant und prüft, fährt aber nicht; ohne --dry-run sortiert der Arm
# ollama pull qwen3-vl:8b-instruct   # Modell aus llm_planner.lokal_model; Cloud nur zum Vergleich: --backend openai|gemini
python3 -m ai.llm_planner \
  --driver waveshare_4dof \
  --config config/waveshare_4dof.yaml \
  --backend lokal \
  --dry-run \
  --instruction "Sortiere alle Kegel nach Farbe."

# 9. PDFs der Notizen in doku/ bauen (make liste zeigt, was gebaut wird)
make
make pruefen
```

Für die Notiz-PDFs mit [schreiben_md_pdf auf Stand 75a7a9c](https://github.com/unger-robotics/schreiben_md_pdf/tree/75a7a9ca71b7c37e7adf2231d6cdd9041d93f8b7) brauchst du Pandoc 3.15, LuaLaTeX aus TeX Live 2026, Python 3, `rsvg-convert` und qpdf. `make pruefen` kontrolliert die PDFs mit veraPDF und pdfinfo auf PDF/UA-2 und PDF/A-4f. Eine einzelne Ausgabe prüfst du mit `make pruefen PDF=doku/projekt/rc-servo-roadmap.pdf`.

## Nutzungsrechte

Eigener Code steht unter MIT. Die eigenen Lernmodelle, Messungen und Filme sind nach CC BY 4.0 nutzbar.

[Lizenz](LICENSE) · [Nutzungsrechte](docs/nutzungsrechte.md) · [Drittlizenzen und KI-Mitwirkung](DRITTLIZENZEN.md)
