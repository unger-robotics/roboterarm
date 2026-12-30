---
title: "Inhaltsverzeichnis – Projekt 2: RC-Servo-Roboterarm (Doku & Code)"
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Index"
tags:
  - roboterarm
  - rc-servo
  - so101
  - index
  - dokumentation
---

# Inhaltsverzeichnis – Projekt 2: RC-Servo-Roboterarm

Das Repo enthält die Projektdokumentation (`doku/`, ein Obsidian-Vault) und den Python- und ESP32-S3-Code (**Stufe 0: Waveshare 4-DOF $\rightarrow$ Stufe 1: SO(101) Follower**).

## 1. Chronologische Projektdokumentation (`doku/docs/`)

Zu jedem Dokument 01 bis 21 liegt seit 13.12.2026 daneben ein PDF gleichen Namens (`make` im Repo-Stamm). Die Dokumente 01 bis 16 sind Planungs- und Recherchestände vom 12.12.2026, Antworten aus einem Chat mit Gemini (Kopfzeile „KI“ je Dokument), und bleiben so stehen; Preise und technische Werte darin haben meist keine Quelle; manche tragen einen Hinweis zum späteren Stand. Die Anforderungen stehen in 17, das Messkonzept in 20, der gebaute und gemessene Stand in 21.

| Nr. | Datei | Thema | Anhänge / Quellenbezug |
| :--- | :--- | :--- | :--- |
| 01 | [01_projektuebersicht_4_phasen.md](01_projektuebersicht_4_phasen.md) | Projektübersicht & Umsetzung in 4 Phasen | `RC-Servo-Roboterarm.pdf` |
| 02 | [02_solo_umsetzungsplan_4_phasen.md](02_solo_umsetzungsplan_4_phasen.md) | Solo-Umsetzungsplan durch alle 4 Phasen inkl. Hardware | – |
| 03 | [03_recherche_aluminium_roboterarm_kits.md](03_recherche_aluminium_roboterarm_kits.md) | Recherche: Aluminium-Roboterarm-Kits (U-Winkel-Bausatz inkl. Greifer) | – |
| 04 | [04_upgrade_optionen_vom_4dof_kit.md](04_upgrade_optionen_vom_4dof_kit.md) | Upgrade-Optionen ausgehend vom 4-DOF-Metall-Arm-Kit | – |
| 05 | [05_umstieg_joy_it_grab_it_esp32s3.md](05_umstieg_joy_it_grab_it_esp32s3.md) | Umstieg auf Joy-IT „Grab-it“ (ROBOT02) mit Seeed XIAO ESP32-S3 | `RC-Servo-Roboterarm-Kostenuebersicht.pdf` |
| 06 | [06_betrieb_mit_labornetzteil_30v_5a.md](06_betrieb_mit_labornetzteil_30v_5a.md) | Betrieb und Sicherheit mit 30-V-/5-A-Labornetzteil | – |
| 07 | [07_pca9685_vs_waveshare_hat_dcdc_wandler.md](07_pca9685_vs_waveshare_hat_dcdc_wandler.md) | DC-DC-Wandler: Standard-PCA9685 vs. Waveshare Servo Driver HAT | – |
| 08 | [08_gesamtplan_joy_it_grab_it_robot02.md](08_gesamtplan_joy_it_grab_it_robot02.md) | Gesamtplan: Joy-IT „Grab-it“ (ROBOT02) | – |
| 09 | [09_gesamtplan_waveshare_17257_4dof.md](09_gesamtplan_waveshare_17257_4dof.md) | Gesamtplan: Waveshare 17257 (4-DOF-Arm); Planstand, der gebaute Stand steht in Dokument 21 | – |
| 10 | [10_gesamtplan_waveshare_roarm_m3s.md](10_gesamtplan_waveshare_roarm_m3s.md) | Gesamtplan: Waveshare RoArm-M3-S | – |
| 11 | [11_vergleich_greif_arbeitsraum_holzspielkegel.md](11_vergleich_greif_arbeitsraum_holzspielkegel.md) | Vergleich der Greif-Arbeitsräume für Holzspielkegel | – |
| 12 | [12_videoanalyse_erster_greiftest.md](12_videoanalyse_erster_greiftest.md) | Videoanalyse: Erster Greif- und Umsetztest am 4-DOF-Arm | `IMG_8112.MOV` |
| 13 | [13_exakte_bestimmung_halbmond_band_arbeitsraum.md](13_exakte_bestimmung_halbmond_band_arbeitsraum.md) | Exakte Bestimmung des „Halbmond-Bands“ & Parallaxenkorrektur | `IMG_8111.MOV`, Setup-Foto |
| 14 | [14_vergleich_dynamixel_xl330_vs_lerobot_so101.md](14_vergleich_dynamixel_xl330_vs_lerobot_so101.md) | Vergleich: Dynamixel XL330 (Koch v1.1) vs. LeRobot SO(101) Kit | – |
| 15 | [15_3d_druck_anycubic_mega_s_so101_dynamixel.md](15_3d_druck_anycubic_mega_s_so101_dynamixel.md) | 3D-Druck mit Anycubic Mega S: Kosten, Material & Slicer-Einstellungen | – |
| 16 | [16_workspace_heatmap_anleitung_und_python_skript.md](16_workspace_heatmap_anleitung_und_python_skript.md) | Workspace-Heatmap auf dem 4-DOF-Arm: Anleitung & Python-Skript; Querverweis auf die DIN-Plotvorlage | – |
| 17 | [17_anforderungsspezifikation_modulare_roboterarm_plattform.md](17_anforderungsspezifikation_modulare_roboterarm_plattform.md) | Anforderungsspezifikation: Modulare Roboterarm-Plattform (4-DOF → SO(101)); seit 13.12.2026 mit dem Bezug zur Aufgabenstellung (`ANF-AUF-01` bis `ANF-AUF-06`, AK-04, AK-05) und den Firmware-Regeln `ANF-FW-01` bis `ANF-FW-15` | `RC-Servo-Roboterarm.pdf` |
| 18 | [18_nutzung_abschlussarbeiten_roboterarm_projekt.md](18_nutzung_abschlussarbeiten_roboterarm_projekt.md) | Auswertung von sechs Robotik-Abschlussarbeiten für die modulare Roboterarm-Plattform (4-DOF → SO(101)) | 6 Abschlussarbeiten (PDF) |
| 19 | [19_auswertung_lehrmaterial_2526ws_projekt2.md](19_auswertung_lehrmaterial_2526ws_projekt2.md) | Auswertung des Lehrmaterials 2526ws & Ingenieurmathematik 1/2 (Jörn Loviscach) für Projekt 2: RC-Servo-Roboterarm; mit Einführung, HCI, Security | `RC-Servo-Roboterarm.pdf`, `2526ws`, Ingenieurmathematik 1/2 |
| 20 | [20_mess_sicherheits_und_evaluationskonzept.md](20_mess_sicherheits_und_evaluationskonzept.md) | Mess-, Sicherheits- und Evaluationskonzept: Modulare Roboterarm-Plattform (4-DOF → SO(101)); Master-Konzept mit Security/Privacy (Fehlerfortpflanzung, Sync, DIN-Plots, FMEA F1–F13, HAZOP, KI-Raster, IMRAD) | Synthese aus `17`–`19` |
| 21 | [21_stufe0_messwerte_stueckliste_datenblaetter.md](21_stufe0_messwerte_stueckliste_datenblaetter.md) | Stufe 0: Messwerte, Stückliste und Datenblätter im Code; gemessene Kinematik, Endanschläge, 12-V-Versorgung, Ring-Arbeitsraum & Sortierzonen im Code; Servotausch Achse 1 auf MG996R und neue Drehachse, Umsetztest AK-01 zehn von zehn mit neuen Stellen auf dem Ring, Ringtest-Höhe und eingefrorener Stand `stufe0-ms1` (13.12.2026) | `hardware/`, `messungen/`, `projekt/`, `lernen/`, `datenblatt/`, `images/` |
| – | [hardware/rc-servo-stueckliste.md](../hardware/rc-servo-stueckliste.md) | Stückliste Stufe 0 (172,14 €), Verträglichkeit Netzteil/HAT/Kamera | `rc-servo-stueckliste.pdf` |
| – | [messungen/rc-servo-messblatt-arm.md](../messungen/rc-servo-messblatt-arm.md), [messungen/rc-servo-achsenbereiche.md](../messungen/rc-servo-achsenbereiche.md), [messungen/rc-servo-oszilloskop.md](../messungen/rc-servo-oszilloskop.md) | Messungen am Arm (03.12.2026 bis 11.12.2026) | PDF-Fassungen, `images/messungen/` |
| – | [messungen/2026-12-10_notizen-anschlaege.md](../messungen/2026-12-10_notizen-anschlaege.md) | Rohnotizen vom 10.12.2026: Endanschläge, Greifstellen, `PULS`-Stufen von Achse 0 und 1 mit Kamera; Herkunft der Endanschläge in `firmware/lib/achsen/achsen.cpp`. Die Mitschriften `*.tsv` liegen nicht im Repo | – |
| – | [messungen/befehle.md](../messungen/befehle.md) | Befehle für die Konsole: Monitor, Greifer, Umsetztest AK-01, Arbeitsraum und M3, Kamera, Sortierlauf, Tests (Stand 13.12.2026) | `befehle.pdf` |
| – | [imrad/README.md](../imrad/README.md), [imrad/bericht_imrad.md](../imrad/bericht_imrad.md), [imrad/imrad_leitfaden.md](../imrad/imrad_leitfaden.md), [imrad/cps_konzepte_mapping.md](../imrad/cps_konzepte_mapping.md), [imrad/ki_redlichkeit_datenschutz.md](../imrad/ki_redlichkeit_datenschutz.md), [imrad/vortrag_checkliste.md](../imrad/vortrag_checkliste.md), [imrad/quellenverzeichnis.md](../imrad/quellenverzeichnis.md) | IMRAD-Berichtspaket Stufe 0 (Stand 14.12.2026, mit KI-Unterstützung erstellt, Gemini): Gliederung des Berichts mit Leitfragen und `[GEPLANT]`-Marken, Leitfaden, CPS-Zuordnung, Checklisten zu KI-Redlichkeit/Datenschutz und Vortrag, Quellenverzeichnis mit `references.bib` | `bericht_imrad.pdf` |
| – | [projekt/rc-servo-roadmap.md](../projekt/rc-servo-roadmap.md) | Roadmap Stufe 0 (Stand 13.12.2026): fünf Schritte, fünf Meilensteine, Aufgaben und offene Entscheidungen; Grafik `images/plaene/rc-servo-roadmap.svg` | `rc-servo-roadmap.pdf` |
| – | [projekt/rc-servo-offene-punkte.md](../projekt/rc-servo-offene-punkte.md) | Offene Punkte aus der Überarbeitung vom 14.12.2026 (drei Durchgänge nach Loviscach: Logik, Sprache, Formalia), nur noch die unerledigten: FMEA-Werte und Injektionstests (Dokument 20), Küchenwaage, IMRAD-Bericht, Kosten in Dokument 15; die erledigten in der Fassung von Commit 7ae7f9a | `rc-servo-offene-punkte.pdf` |
| – | [projekt/rc-servo-plaene.md](../projekt/rc-servo-plaene.md), [projekt/rc-servo-code-regeln.md](../projekt/rc-servo-code-regeln.md), [lernen/rc-servo-aufgabe-oszillator.md](../lernen/rc-servo-aufgabe-oszillator.md) | Pläne (Schaltplan, Funktionspläne), Code-Regeln (V-Modell und Quellen; die Regeln C1–C42 stehen in der Fassung vor Commit ef69f02, `git show ef69f02^:doku/projekt/rc-servo-code-regeln.md`), Herleitung des PWM-Takts. Die Marken in Firmware und Config verweisen seit 13.12.2026 auf Dokument 17 (`ANF-…`, `AK-…`), 20 (FMEA, `M1`–`M6`) und 21 (`doku/21: Zeile`); die frühere Notiz `rc-servo-anforderungen` ist entfallen | PDF-Fassungen, `images/plaene/` |
| – | `datenblatt/`, [datenblatt/xiao_esp32s3_pro.md](../datenblatt/xiao_esp32s3_pro.md) | Datenblätter HAT, PCA9685, RT9193, MP1584, I²C, Waveshare 17257 (Montageanleitung; `Waveshare_17257_Robot_Arm_Datenblatt.pdf` ist eine Zusammenstellung ohne Verfasser und Datum, nicht zitieren), XIAO ESP32-S3, Stativ, Lampe; Bild des Kraftmessers, Stativadapter der C270 als STL; Hardware-Bericht XIAO ESP32S3 Plus (Rohbericht ohne PDF) | – |
| – | [hardware/RC-Servo-Roboterarm-Kostenuebersicht.md](../hardware/RC-Servo-Roboterarm-Kostenuebersicht.md) | Kostenübersicht (Stand 29.11.2026, 172,14 €); am 14.12.2026 aus dem Nachbarprojekt übernommen | `RC-Servo-Roboterarm-Kostenuebersicht.pdf` |
| – | `projekt/rc-servo-ki-protokoll.md` (nur lokal, nicht veröffentlicht) | KI-Protokoll der Firmware-Entwicklung bis 11.12.2026: Modell, Datum, Prompt, übernommene und geänderte Teile; am 14.12.2026 aus dem Nachbarprojekt übernommen | `rc-servo-ki-protokoll.pdf` |
| – | [lernen/rc-servo-kinematik-aruco-erklaeren.md](../lernen/rc-servo-kinematik-aruco-erklaeren.md) | Vom Kamerabild zum Greifpunkt – Erklärung (Stand 06.12.2026): Kinematik, ArUco-Marker, Homographie; am 14.12.2026 aus dem Nachbarprojekt übernommen | `rc-servo-kinematik-aruco-erklaeren.pdf` |
| – | [lernen/rc-servo-freecad-blender-erklaeren.md](../lernen/rc-servo-freecad-blender-erklaeren.md), [lernen/rc-servo-lernschritt-erklaeren.md](../lernen/rc-servo-lernschritt-erklaeren.md) | FreeCAD, Blender und Three.js am Roboterarm; Lernschritt: wie ein Modell aus Messwerten lernt (lineare Regression an Achse 1); beide Stand 28.12.2026, am selben Tag übernommen. Drei der Grafiken zeichnet `images/lernen/lernschritt_grafiken.py`, die Blender-Skripte liegen in `Konstruktion-3D-Druck/Blender-Lernbeispiele/` | je ein PDF |
| – | [Zeichnung 17257 exportieren und prüfen](../../Konstruktion-3D-Druck/Roboterarm-17257/README.md#zeichnung-exportieren-und-prüfen) | TechDraw und qpdf erzeugen die Blätter RA-17257-01 bis -03. [Tests für Blattfolge und Fehlerfälle](../../tests/test_roboterarm_pdf.py) | [3 × A3 quer](../../Konstruktion-3D-Druck/Roboterarm-17257/Roboterarm-17257-Zeichnung.pdf) |
| – | [buecher/rc-servo-buch-schaeuffele-zurawka.md](../buecher/rc-servo-buch-schaeuffele-zurawka.md), [buecher/rc-servo-buch-spanner-robotik.md](../buecher/rc-servo-buch-spanner-robotik.md) | Buchauszüge: Schäuffele und Zurawka (V-Modell und Test), Spanner (RC-Servo und Roboterarm); am 14.12.2026 aus dem Nachbarprojekt übernommen | je ein PDF |
| – | [leitfaeden/Normen-Schaltplaene-Kfz-Robotik.md](../leitfaeden/Normen-Schaltplaene-Kfz-Robotik.md) | Leitfaden: Normen für Schaltpläne und Platinen in Kfz und Robotik (Stand 26.11.2026); Grundlage der Normregeln in den Plänen; am 14.12.2026 aus dem Nachbarprojekt übernommen | `Normen-Schaltplaene-Kfz-Robotik.pdf` |
| – | [links.md](../links.md) | Kuratierte Linksammlung (Lehre, Neurorobotik, SO-ARM101, Hardware/Bare-Metal) | – |

## 2. Implementierte Software-, Firmware- & Messmodule (Repository-Stamm)

| Modul / Datei | Beschreibung |
| :--- | :--- |
| [../README.md](../../README.md) | Projekt- und Schnellstartanleitung für macOS / Linux |
| [../config/waveshare_4dof.yaml](../../config/waveshare_4dof.yaml) & [../config/so101_follower.yaml](../../config/so101_follower.yaml) | Vollständige YAML-Konfigurationen für Stufe 0 & Stufe 1 (inkl. Vision, Kegelerkennung & LLM-Planer) |
| [../drivers/base.py](../../drivers/base.py), [../drivers/waveshare_4dof.py](../../drivers/waveshare_4dof.py), [../drivers/so101_follower.py](../../drivers/so101_follower.py) | Abstrakter Vertrag `RobotArmBase` + Stufe-0-Treiber (Einzelachsfahrten gegen die echte Firmware, SIL-Nachbildung) + Stufe-1-Treiber (STS3215 Block-Read, Schutzlimit vor Torque Enable, Peephole) |
| [../drivers/kinematik_4dof.py](../../drivers/kinematik_4dof.py) & [../drivers/rc_servo_protokoll.py](../../drivers/rc_servo_protokoll.py) | Gemessene Stufe-0-Kinematik (Stützstellen, Kopplung, Drehachse) & Zeilenformat der Firmware |
| [../firmware/README.md](../../firmware/README.md), `../firmware/src`, `../firmware/lib`, `../firmware/test` | Stufe-0-Firmware (PlatformIO, XIAO ESP32-S3 + PCA9685): Verdrahtung, 12-V-Versorgung & Protokoll (`FREIGABE`, `FAHRE`, `PULS`, `ZUSTAND`, `STOPP`, `SPERREN`, `HILFE`), 38 Komponententests |
| [../vision/calibration.py](../../vision/calibration.py) & [../vision/peg_detector.py](../../vision/peg_detector.py) | ArUco-Homographie, Drift-Check, Live-Vorschau, A4-Blatt-Generator, 6-Farben-Kegelerkennung & Set-of-Mark |
| [../ai/llm_planner.py](../../ai/llm_planner.py) | Function Calling gegen `RobotArmBase`, Set-of-Mark-Prompt, HAZOP/STPA-Wächter, 9-Schritt-FSM & JSON-Entscheidungslog |
| [../experiments/workspace_heatmap.py](../../experiments/workspace_heatmap.py) | Messreihe M3 (`AK-01`/`AK-02`) gegen `RobotArmBase` mit CSV-Export und DIN-Vektorplots |
| [../experiments/umsetzen.py](../../experiments/umsetzen.py) | Umsetztest `AK-01`: Kegel zwischen den Stellen G1 und A1 aus `messungen/stellen.json` hin und her setzen |
| [../experiments/kreisscheibe.py](../../experiments/kreisscheibe.py), [../experiments/ring_test.py](../../experiments/ring_test.py), [../experiments/hand_messung.py](../../experiments/hand_messung.py) | Stufe 0: Polarraster um die Drehachse, Ring in Greifhöhe, Arm von Hand geführt mit Kameramessung |
| [../experiments/achse1_messen.py](../../experiments/achse1_messen.py), [../experiments/achse2_bereich.py](../../experiments/achse2_bereich.py), [../experiments/drehachse_messen.py](../../experiments/drehachse_messen.py), [../experiments/drehbereich.py](../../experiments/drehbereich.py) | Stufe 0: Tabellen, Bereiche und Drehachse der Achsen 0 bis 2 mit der Kamera messen |
| [../experiments/positionen_wiederholen.py](../../experiments/positionen_wiederholen.py), [../experiments/kamera_ausrichten.py](../../experiments/kamera_ausrichten.py) | Teach-in mit Kamera-Rückführung und Live-Bild zum Ausrichten der C270 |
| [../templates/din_plot_template.py](../../templates/din_plot_template.py) & [../templates/messprotokoll_vorlage.csv](../../templates/messprotokoll_vorlage.csv) | DIN-461/1313- & Tufte-konforme Matplotlib-Vorlage (PDF/SVG) + 24-Spalten-Rohdatenschema |
| `../tests/` | Unit- & SIL-Testsuite für Stufe 0 (Treiber, Kinematik, Umsetztest, Kreisscheibe, Ringtest, Drehachse), Stufe 1, Vision, Heatmap & LLM/HAZOP; zehn Testdateien, 54 Tests |

## 3. Quellen

| Quelle | Ort auf dem Mac | Wofür | Volle Angabe |
| :--- | :--- | :--- | :--- |
| Aufgabenstellung (Loviscach, Projekt 2, Wintersemester 2026/27) | [Projektrahmen](../links.md) · `RC-Servo-Roboterarm.pdf` nur lokal | Herkunft und Rahmen des Projekts | Dokument 19, Quellen |
| Lehrmaterial `2526ws`, Ingenieurmathematik 1 und 2 (Loviscach) | `~/daten/Fachbibliothek/Robotik-Autonomes-Fahren/loviscach/` | Maßstäbe für Umsetzung, Messung, Sicherheit, Bericht und Vortrag | Dokument 19, Quellen |
| Sechs Abschlussarbeiten aus dem Neurorobotik-Labor | `~/daten/Fachbibliothek/Robotik-Autonomes-Fahren/humanoiden-robotik/` | Übertragbare Lösungen für Bus-Servos, Bildverarbeitung und Mechanik | Dokument 18, Quellen |
| Fachbuch-Bibliothek | `~/daten/Fachbibliothek/` mit `INDEX.md` und `literatur.bib` | Grundlagen; zitiert wird nach Autor-Jahr mit gedruckter Buchseite (`latex/SCHREIB-HINWEISE.md`) | Lesehinweise in Dokument 20, Abschnitt 7.1 |
