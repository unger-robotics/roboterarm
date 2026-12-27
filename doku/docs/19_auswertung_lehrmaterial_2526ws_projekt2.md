---
title: "Auswertung des Lehrmaterials 2526ws & Ingenieurmathematik 1/2 (Jörn Loviscach) für Projekt 2: RC-Servo-Roboterarm"
frage_nr: 19
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Lehrmaterial-Auswertung"
frage: "Was kann ich aus Lehre > 2526ws sowie Ingenieurmathematik 1 & 2 für mein Projekt nutzen (Projektrahmen 2627ws > Projekt_2 > RC-Servo-Roboterarm)?"
anhaenge:
  - "RC-Servo-Roboterarm.pdf"
  - "2526ws_lehrmaterial_roboterarm.zip"
  - "Einfuehrung.docx"
  - "Menschzentrierte_Entwicklung.docx"
  - "Security.docx"
  - "Ingenieurmathematik_1.zip"
  - "Ingenieurmathematik_2.zip"
tags:
  - roboterarm
  - lehrmaterial
  - cps
  - security
  - privacy
  - hci
  - empirie
  - diagramme
  - safety
  - ki-erklaerbarkeit
  - ingenieurmathematik
---

# Auswertung des Lehrmaterials 2526ws & Ingenieurmathematik 1/2 (Jörn Loviscach) für Projekt 2: RC-Servo-Roboterarm

> **Frage:** Was kann ich aus `Lehre > 2526ws` sowie `Ingenieurmathematik 1` (Analysis) und `Ingenieurmathematik 2` für mein Projekt nutzen, wobei der Projektrahmen aus `2627ws > Projekt_2 > RC-Servo-Roboterarm.pdf` stammt?

## 1. Rollenverteilung der Quellen

* **Verbindlicher Projektrahmen (`2627ws/Projekt_2/RC-Servo-Roboterarm.pdf`):** Leitfrage *„Ist das nur Spielzeug oder taugt so eine Lösung für mehr?“* am Beispiel einer Sortieranwendung (bunte Halmakegel, Webcam, Python am PC, Mikrocontroller/Servo-Ansteuerung). Teilaufgaben, in der Aufgabe als Beispiele genannt: Montagekit-Auswahl, Hardware/Verdrahtung/Stromversorgung, Messung von **Kräften, Drehmomenten, Elastizität und Wiederholgenauigkeit**, Koordinaten-Umrechnung, Objekterkennung (**OpenCV oder multimodales LLM?** – in der Aufgabe als Frage gestellt, der Vergleich ist eine eigene Entscheidung), Bewegungsplanung sowie **massiver KI-Einsatz mit nachvollziehbarer Erklärung, was die KI dort macht**.
* **Vorjahres-Lehrmaterial (`2526ws`):** Liefert die fachlichen, methodischen und formalen Bewertungsmaßstäbe von Jörn Loviscach aus *Cyber-physische Systeme* (Einführung, Architektur, KI, Sensorik, Datenanalyse, Regelung, Autonome Systeme, Vernetzung & Kommunikation, Mensch-Maschine-Schnittstellen, Safety, Security & Privacy, Entwicklungsprozesse, Menschzentrierte Entwicklung, Deployment & Betrieb, Praktika 1–6) und *Regenerative Energiewirtschaft* (Wissenschaftliches Arbeiten: Aufbau/Form, Empirie, Diagramme, Denkfehler & Betrug, KI im wissenschaftlichen Arbeiten, Quellen, Zitieren, Vortragsgestaltung).
* **Ingenieurmathematik 1 (Analysis) & Ingenieurmathematik 2:** Liefern das mathematische Werkzeug für Kinematik, Arbeitsraum-Geometrie, Trajektorien-Interpolation, Linearisierung/Fehlerfortpflanzung, Dynamik/Schwingungen und Kalibrierungs-Optimierung. *(Hinweis: `Ingenieurmathematik_1.zip` enthält ausschließlich den Analysis-Teil; Lineare Algebra lief als eigene Veranstaltung, deren Termine laut Modulübersicht mit denen der Analysis verschachtelt waren.)*

---

## 2. Zuordnung der relevanten `2526ws`-Skripte zum Projekt

### 2.1 Kernmodule Cyber-physische Systeme & Wissenschaftliches Arbeiten

Am 13.12.2026 gegen die Quelle geprüft. Was nicht im Material steht, ist seitdem als eigene Ergänzung benannt; Verweise auf Dateien des Projekts in Klammern sind durchweg eigene Übertragung.

| Datei (`2526ws`) | Relevanz | Direkt übertragbare Vorgaben & Konzepte |
| :--------- | :--------- | :------------------------------------------- |
| **`Einfuehrung.docx`** | **Sehr hoch** | Abgrenzung **CPS vs. Mechatronik**, CPS-Kernherausforderungen (**„Echtzeit ohne Undo“**, Unsicherheit über Status und Zukunft, Aufgabenteilung/Synergie Cyber vs. Physik), systematische Abwägung *„Warum CPS? Warum nicht?“* (Intelligenz, Effizienz, Wartbarkeit vs. Robustheit, Komplexität, Hackbarkeit) – für Einleitung und Diskussion der Leitfrage |
| **`Diagramme.docx`** & **`Praktikum_6.pdf`** | **Sehr hoch** | DIN 461/1313 (Einheiten mit `in mm`, `in N`, `in °`, `in °C` statt `[mm]`), Dezimalkommas (so in `Praktikum_6.pdf`), Fehlerbalken-Typ deklarieren (Größtfehler / SD / SE), Tufte (*Data-to-Ink-Ratio*), farbenblindentaugliche Farben + Marker, zwei y-Achsen meiden (die Lesbarkeit leidet oft; häufig sind zwei Diagramme übereinander klarer), alle Diagramme einer Arbeit gleich skalieren, Vektorgrafik (PDF/SVG) |
| **`Empirie.docx`** & **`Denkfehler_und_Betrug.docx`** | **Sehr hoch** | Vier Gütekriterien (Objektivität, Validität, Reliabilität, Generalisierbarkeit), Effektstärke & praktische Relevanz statt bloßer $p$-Werte, Schutz vor *Cherry Picking*, *Confirmation Bias*, *Survivorship Bias*, *Goodhart's Law* und *HARKing*, Trennung Auslöser vs. Ursache, Präregistrierung & *Open Data* |
| **`Safety.docx`** / **`Safety.pdf`** | **Sehr hoch** | Abgrenzung Fehler/Ausfall/Störung, Gefährdung/Schaden/Risiko/Restrisiko, Safety vs. Security vs. Reliability, **SOTIF** (fehlerfreie Technik in unklaren Umgebungen – passt zu Vision und LLM), **FMEA** ($\text{RPZ} = B \cdot A \cdot E$), **HAZOP/STPA**, Fail-Safe/Watchdog/Degradation, *Human Factors* (*Slip*, *Lapse*, *Mistake*, *Swiss Cheese Model*, Reaktionszeit $200\text{--}300\,\text{ms}$) |
| **`Security.docx`** | **Hoch** | **Safety/Security Nexus**, Bedrohungsmodellierung & **Security by Design** (minimale Angriffsfläche, minimale Privilegien, *Defense-in-Depth*), Authentisierung/Autorisierung, Supply-Chain-Sicherheit, **Privacy by Design** (DSGVO Art. 5: Datenminimierung, Zweckbindung, lokale Verarbeitung statt unnötiger Cloud-Übertragung von Kamerabildern) sowie Zielkonflikt *Logging (Safety/Security) vs. Privacy* |
| **`Intelligente_Sensorik.docx`** | **Sehr hoch** | Sensorfusion (komplementär/redundant/kooperativ), **Zeit- und Raumsynchronisation** (Webcam-Latenz vs. Roboterpose in `vision/calibration.py`), Beobachter/Zustandsschätzung, virtuelle Sensoren, Messrauschen & Auflösung |
| **`KI-Grundlagen.docx`**, **`Intelligente_Datenanalyse.docx`**, **`Autonome_Systeme.docx`** | **Sehr hoch** | **Feature-Engineering vs. Bitter Lesson** (OpenCV vs. multimodales LLM), Detektionstheorie (Konfusionsmatrix, Precision/Recall/FPR, Grundgesamtheits-Abhängigkeit), **LLM als High-Level-Planer** über Tool-/API-Aufrufe, FSM/Behavior Trees, Black-Box-Risiken, *Distribution Shift*, Explainability (Saliency Maps; LIME, SHAP und Set-of-Mark stehen nicht im Material und sind eigene Ergänzung) |
| **`KI_im_wissenschaftlichen_Arbeiten.docx`** | **Sehr hoch** | Vermeidung von *AI Slop*, Halluzinationen, *Sycophancy* und *AIgiarism*; in der Eigenständigkeitserklärung auf dem offiziellen Formular die Verwendungszwecke der KI angeben (das Formular der HSBI nennt `Aufbau_und_Form.docx`). Die Regel „Zeile für Zeile verstehen und erklären“ und das Prüfen von Vibe-Coding-Code stehen nicht hier, sondern in den Praktika (Abschnitt 2.2) |
| **`Architektur.docx`** & **`Entwicklungsprozesse.docx`** / **`.pdf`** | **Hoch** | „Teile und herrsche“ (Domänen-/Schichtenzerlegung, **Schnittstellenvertrag** `RobotArmBase`), inkrementelles/iteratives **V-Modell** mit Traceability (`ANF-*` $\rightarrow$ `AK-*`), **Co-Design Cyber & Physik**, Teststufen (Unit/Integration/System/Acceptance sowie MIL, SIL, HIL, Feldtests), Variantenmanagement (`config/*.yaml`) |
| **`Vernetzung_und_Kommunikation.docx`** | **Hoch** | Protokollvergleich, **Durchsatz, Latenz, QoS, Robustheit**, Request/Response vs. Publish/Subscribe, **Informationsmodellierung & Versionierung** – Grundlage für `firmware/README.md` und den seriellen Bus-Benchmark (M4) |
| **`Intelligente_Regelung.docx`** | **Hoch** | White-/Grey-/Black-Box-Modellierung, Linearisierung, Trennung **Identifikation $\rightarrow$ Kalibrierung $\rightarrow$ Validierung**, Unsicherheiten, Model Predictive Control (Zielfunktion, Constraints), Safe Exploration |
| **`Mensch-Maschine-Schnittstellen.docx`** | **Mittel–Hoch** | Klassische GUIs/HMIs, **intelligente Bedienschnittstellen**, **KI-Assistenz**, **Alarme und Handover** (sichere Übergabe an den Menschen im Fehlerfall für `ai/llm_planner.py` und Laborbetrieb) |
| **`Menschzentrierte_Entwicklung.docx`** | **Mittel–Hoch** | **Spiralmodell (DIN EN ISO 9241-210)**, Personas/User Stories, **Prototyping (Paper Prototype, Wireframe, Wizard of Oz** für KI-Prompt-/Sprachinterfaces), Usability-Evaluation (Heuristiken, Cognitive Walkthrough, Think Aloud, Triangulation), Informationsvisualisierung (**Heatmaps, Parallel Coordinates**), **soziotechnische Systeme** (Fehlalarme, „aus der Schleife fallen“) |
| **`Deployment_und_Betrieb.docx`** / **`.pdf`** | **Mittel–Hoch** | Open Source und Open Hardware, *Right to Repair* und Obsoleszenz-Management (der *SO-ARM101* als Beispiel und der Begriff Lock-in sind eigene Ergänzung), lokales Telemetrie-Logging (`ArmState`) für Debugging & *Predictive Maintenance*, Rollback-/Update-Strategien, KI-Hilfe beim Warten von Open-Source-Treibern |
| **`Extended_Kalman_Filter.pdf`** | **Mittel** | Optionaler Bonus für zeitliche Glättung verrauschter Webcam-Koordinaten oder Fusion von Kameradaten mit Gelenkwinkeln (für statisches Pick-and-Place nicht zwingend) |
| **`Aufbau_und_Form.docx`**, **`Quellen.docx`**, **`Zitieren.docx`**, **`Vortragsgestaltung.docx`** | **Hoch** (Bericht & Vortrag) | **IMRAD-Struktur**, keine einsamen Unterkapitel (`2.1` erfordert `2.2`), Absätze mindestens 3–4 Sätze (Richtwert 5–8 Zeilen), Blocksatz nur mit Silbentrennung, **CRediT**-Beitragsübersicht im Team, Hersteller-Datenblätter kritisch kennzeichnen, **Show & Tell** + 6×6-Regel ($\ge 24\,\text{pt}$, serifenlos) im Vortrag |

### 2.2 Vollständige Einordnung der sechs CPS-Praktika (`Praktikum_1.pdf`–`Praktikum_6.pdf`)

| Datei | Thema laut Modulplan | Inhalt des Praktikums und Nutzen für Projekt 2 |
| :--------- | :----------- | :---------------------------------------- |
| **`Praktikum_1.pdf`** | Schnelleinstieg in Python | Regel zur KI-Nutzung, wörtlich auch in Praktikum 2 und 3: erlaubt, wenn man Zeile für Zeile versteht und erklären kann, was die KI programmiert. Referenz für eigenständig erklärbaren Python-Code |
| **`Praktikum_2.pdf`** | Orientierungsschätzung mit IMU (das PDF selbst heißt „Neigungsschätzung mit Complimentary Filter und Kalman-Filter“) | Praktische Anwendung zu `Extended_Kalman_Filter.pdf`; optional bei späterer Sensorfusion / zeitlicher Filterung |
| **`Praktikum_3.pdf`** | Klassifizierung mit PyTorch | Faltungsnetz für Verkehrsschilder (Datensatz GTSRB) mit Konfusionsmatrix. **Hoch relevant** als eigene Übertragung: Brücke zwischen klassischem OpenCV-Feature-Engineering und multimodalem LLM für die 6-Farben-Klassifizierung (`vision/peg_detector.py`, M5) |
| **`Praktikum_4.pdf`** | Simulator für Model Predictive Control | Per Vibe-Coding entstandener Simulator für eine Anlage aus Wärmepumpe, Photovoltaik und Batteriespeicher, in dem logische und fachliche Fehler stecken; Aufgabe: Fehler finden und die Größenordnungen der von der KI gewählten Konstanten prüfen. **Hoch relevant** als Vorbild für das Prüfen von KI-Code. Eigene Übertragung: Zielfunktion und Simulation vor Hardware-Tests; Gelenkwinkel- und Geschwindigkeitsgrenzen kommen im Praktikum nicht vor |
| **`Praktikum_5.pdf`** | Probabilistic Roadmap & A\*-Pfadsuche | Per Vibe-Coding entstandene Simulation eines Roboterarms zwischen Hindernissen: Roadmap aus gewürfelten Konfigurationen, kürzester Pfad mit A\*, kürzester Weg von Winkel zu Winkel, weiche Bewegungen. Relevant für kollisionsfreie Pfadplanung; der SO(101) ist eigene Übertragung |
| **`Praktikum_6.pdf`** | GUI und Datenvisualisierung (das PDF selbst heißt „GUI und Visualisierung“) | Verlangt unter anderem Dezimalkommas im Diagramm. Nutzbar für `templates/din_plot_template.py` und Bedienoberflächen |

*Literaturtipp aus der CPS-Modulübersicht:* **Siciliano/Khatib (Hrsg.): *Springer Handbook of Robotics*** (DOI: `10.1007/978-3-319-32552-1`) als zitierfähiges Standardwerk für Kinematik, Arbeitsraum und Wiederholgenauigkeit.

---

## 3. Zuordnung von Ingenieurmathematik 1 (Analysis) & Ingenieurmathematik 2

Für Projekt 2 sind aus beiden Mathematik-Modulen 21 Kapitel nutzbar: 10 aus Ingenieurmathematik 1 und 11 aus Ingenieurmathematik 2 (die übrigen Kapitel wie Partialbruchzerlegung oder rein analytische Substitution sind für die Python-Implementierung nachrangig). Die Kapiteltitel stimmen mit den Modulübersichten überein [geprüft 2026-12-13]. Die Spalte „Direkte Anwendung“ ist eigene Übertragung auf das Projekt: Kosinussatz und Drehmoment etwa stehen nicht im Skript zu Kapitel 05, die Jacobi-Matrix nicht im Skript zu Kapitel 11.

### 3.1 Ingenieurmathematik 1: Analysis (`IMA1_AN_*`)

| Kapitel | Relevanz | Direkte Anwendung im Roboterarm-Projekt |
| :--------------- | :-------- | :-------------------------------------- |
| **05:** Dreiecke, Einheitskreis, trigonometrische Funktionen | **Sehr hoch** | Vorwärts- und Rückwärtskinematik (Kosinussatz, $\operatorname{atan2}$) in `drivers/kinematik_4dof.py` & `so101_follower.py`, Drehmoment $\tau = r \cdot F \cdot \cos\theta$ (M1), Halbmond-Arbeitsraum (`doku/docs/13_...md`) |
| **09:** Ableitung, Ableitungsregeln | **Sehr hoch** | Gelenkgeschwindigkeiten/-beschleunigungen für ruckfreie Rampen sowie 1D-Sensitivität ($\frac{dx}{d\theta}$) für Servo-Spiel/Quantisierung |
| **10:** Lineare Näherung, Newton-Verfahren | **Sehr hoch** | **Lineare Näherung** als Basis für Größtfehler-Abschätzung / Fehlerfortpflanzung (M1–M3); **Newton-Verfahren** für numerische Rückwärtskinematik oder nichtlineare Kalibrierung |
| **04:** Polynomfunktionen, rationale Funktionen, Interpolation | **Hoch** | Polynom-Interpolation für weiche Trajektorien zwischen Stützpunkten sowie nichtlineare Kennlinien-Fits (`vision/calibration.py`) |
| **07:** Eulersche Zahl, Eulersche Formel, Additionstheoreme | **Hoch** | **Additionstheoreme** ($\sin(\alpha+\beta)$, $\cos(\alpha+\beta)$) als Herleitung für 2D-Drehungen und verkettete Armsegmente |
| **11:** Extrema, Wendepunkte, Krümmung | **Hoch** | Worst-Case-Posen (maximales Lastmoment, maximale Durchbiegung), maximale Bahngeschwindigkeit am Wendepunkt einer S-Kurve, Bahnkrümmung |
| **14:** Flächen, Volumina, Rotationskörper, Arbeit im Kraftfeld | **Mittel–Hoch** | Exakte Fläche des Halbmond-Bands (auf Stufe 0 ein schmaler Ring, Dokument 21) und 3D-Arbeitsvolumen als Rotationskörper (`workspace_heatmap.py`); Hub- und Verformungsarbeit $W = \int F\,ds$ (M2) |
| **02** (Lineare/quadr. Fkt.), **03** (Python-Plot, Monotonie/Umkehrbarkeit), **12** (Num. Integration) | **Mittel** | Elastizitätsgerade $\Delta z(F)$, Eindeutigkeit der IK (Ellenbogen-oben vs. -unten über Bereichseinschränkung), numerische Integration geloggter Strom-/Leistungsdaten |

### 3.2 Ingenieurmathematik 2 (`IMA2_*`)

| Kapitel | Relevanz | Direkte Anwendung im Roboterarm-Projekt |
| :---------- | :------- | :------------------------------------------- |
| **10:** Funktionen mehrerer Veränderlicher | **Sehr hoch** | Vorwärtskinematik $\vec{p}(\theta_1, \dots, \theta_n)$, 2D-Workspace-Heatmaps (`workspace_heatmap.py`), partielle Ableitungen als Grundlage für Kapitel 11 |
| **11:** Gradient | **Sehr hoch** | **Fehlerfortpflanzung und Größtfehler in linearer Näherung** (Tangentialebene; steht in Skript und Aufgaben zu diesem Kapitel, nicht in Kapitel 10) für die Fehlerbalken; Optimierung in der Kamerakalibrierung (`vision/calibration.py`), numerische IK per Gradientenabstieg, Sensitivitätsanalyse (Richtung größter Positionsabweichung) & Brücke zur Jacobi-Matrix |
| **07:** Taylor-Reihe | **Hoch** | Das Skript linearisiert nichtlineare Kennlinien um einen Arbeitspunkt und schwingende Systeme um ihre Gleichgewichtslage (Kleinsignalanalyse) und schätzt den Näherungsfehler mit dem Restglied ab. Eigene Übertragung: Linearisierung der Kinematik- und Regelungsmodelle (`Intelligente_Regelung.docx`, `Extended_Kalman_Filter.pdf`) und Kleinwinkelnäherungen |
| **01–03:** Einführung, homogene & inhomogene lineare DGLs | **Mittel–Hoch** | Modellierung des gedämpften Nachschwingens am TCP aus gemessener Steifigkeit $k$ (M2) und Arm-/Kegelmasse sowie Einschwingverhalten der RC-Servos |
| **06:** Numerische Lösung von DGLs | **Mittel–Hoch** | Python-Simulation von Bewegungs- und Schwingungsmodellen (SIL-Stufe der Testpyramide, passend zu `Praktikum_4.pdf`) |
| **12:** Mehrfachintegrale | **Mittel** | Arbeitsraum-Volumina und Schwerpunkt-/Massenträgheitsmoment-Abschätzung der Armsegmente (M1) |
| **08–09** (Fourier-Reihe) & **05** (Laplace-Transformation) | **Mittel** | Kapitel 09 behandelt Effektivwert, Oberschwingungen, Spektrum und Frequenzgang sowie die Spektralanalyse aus Messwerten (DFT/FFT) mit Leck-Effekt, Aliasing und Abtasttheorem. Eigene Übertragung: Frequenzanalyse von Servo-Jitter und Vibrationen, Tiefpassfilter und Übertragungsfunktionen der Regelungstechnik |

*(Hinweis zu den NotebookLM-Dateien `*_ohne_Gewaehr.*`, die die Verzeichnisse von Ingenieurmathematik 1 und 2 und die CPS-Modulübersicht online verlinken: nur zum schnellen Einstieg nutzen; für Formeln und Herleitungen im Bericht ausschließlich die offiziellen Skripte heranziehen. Die lokale Kopie enthält diese Dateien nicht. `IMA2_07_Skript.pdf` und `IMA2_09_Skript.pdf` fehlten zunächst, liegen seit dem 13.12.2026 vor und sind gegen die Zeilen zu Taylor-Reihe und Fourier-Reihe geprüft.)*

---

## 4. Zusammenfassung der wichtigsten Konsequenzen

1. **Messungen & Mathematik:** Neben der 2D-Workspace-Heatmap werden **statische Elastizität** ($\Delta z / \Delta F$ in $\text{mm/N}$), **Haltekraft/Drehmoment** gegen Datenblattangaben, **Zeit-/Raumsynchronisation** (`Intelligente_Sensorik.docx`), **Fehlerfortpflanzung/Größtfehler** (`IMA1_AN_10`/`IMA2_11`) und eine **6-Farben-Konfusionsmatrix** (OpenCV vs. PyTorch/LLM) operationalisiert und präregistriert.
2. **Diagramme & Visualisierung:** Das Plot-Skript (`templates/din_plot_template.py`) setzt DIN 461/1313 (`in mm`), deutsche Dezimalkommas, farbenblindensichere Paletten und PDF/SVG-Vektorexport um; für mehrdimensionale Parametervergleiche bietet `Menschzentrierte_Entwicklung.docx` zusätzlich *Parallel Coordinates*.
3. **Sicherheit, Security/Privacy & HCI:** Die Verknüpfung von **SOTIF**, **FMEA/HAZOP**, **Swiss Cheese Model**, **Safety/Security Nexus**, **Privacy by Design** (`Security.docx`), **Spiralmodell/Wizard-of-Oz** (`Menschzentrierte_Entwicklung.docx`) sowie **„Echtzeit ohne Undo“ & CPS-Abwägung** (`Einfuehrung.docx`) liefert Fachvokabular und Argumentationsstruktur von Jörn Loviscach.

Die Erkenntnisse aus den sechs Abschlussarbeiten (Dokument 18), dem `2526ws`-Material und `Ingenieurmathematik 1 & 2` (dieses Dokument) führt Dokument 20 zu einem umsetzbaren Konzept zusammen.

---

# Quellen

Im Text stehen die Dateinamen; sie gehören zu Loviscach (2025, 2025/2026a, 2025/2026b, 2026). Die lokalen Kopien liegen außerhalb dieses Repos unter `~/daten/Fachbibliothek/Robotik-Autonomes-Fahren/loviscach/`. Dieses Material ist am 12.12.2026 abgerufen, die Skripte `IMA2_07` und `IMA2_09` am 13.12.2026. Am 13.12.2026 geprüft: Jede im Text genannte Datei liegt dort vor, und die Aussagen der Abschnitte 2 und 3 sind mit Stichwörtern und Textstellen gegen die docx-Fassungen, die Praktikumsblätter, die Skripte und die Modulübersichten gehalten. Nicht prüfbar war die handschriftliche Tafelmitschrift `Extended_Kalman_Filter.pdf`.

Loviscach, J. (2025): *Ingenieurmathematik 1 (Analysis).* Modulübersicht mit Stand 2025-10-11. Skripte `IMA1_AN_02` bis `IMA1_AN_14` und Seminaraufgaben bis `IMA1_AN_15`. Lokale Kopie `Ingenieurmathematik_1/`.

Loviscach, J. (2025/2026a): *Cyber-physische Systeme.* Lehrtexte, Praktikumsblätter und Modulübersicht, Wintersemester 2025/26; Modulübersicht mit Stand 2026-03-04. Online unter [j3l7h.de/lectures/2526ws](https://j3l7h.de/lectures/2526ws/). Lokale Kopie `2526ws_lehrmaterial_roboterarm/Cyber-physische_Systeme/`. Versionen laut Kopfzeile: `Einfuehrung.docx` 2025-10-13, `Architektur.docx` 2025-10-16, `KI-Grundlagen.docx` 2025-10-24, `Intelligente_Sensorik.docx` 2025-10-26, `Intelligente_Datenanalyse.docx` 2025-11-02, `Intelligente_Regelung.docx` 2025-11-09, `Autonome_Systeme.docx` 2025-11-18, `Vernetzung_und_Kommunikation.docx` 2025-11-27, `Mensch-Maschine-Schnittstellen.docx` 2025-12-04, `Entwicklungsprozesse.docx` 2025-12-27, `Safety.docx` 2025-12-30, `Security.docx` 2026-01-01, `Deployment_und_Betrieb.docx` 2026-01-16, `Menschzentrierte_Entwicklung.docx` 2026-01-16; dazu `Praktikum_1.pdf` bis `Praktikum_6.pdf` und die Tafelmitschrift `Extended_Kalman_Filter.pdf` vom 2025-11-07.

Loviscach, J. (2025/2026b): *Regenerative Energiewirtschaft.* Lehrtexte zum wissenschaftlichen Arbeiten aus dem Modul, Wintersemester 2025/26. Online unter derselben Adresse wie Loviscach (2025/2026a). Lokale Kopie `2526ws_lehrmaterial_roboterarm/Regenerative_Energiewirtschaft/`. Versionen laut Kopfzeile: `Quellen.docx` 2025-10-12, `Zitieren.docx` 2025-10-12, `Aufbau_und_Form.docx` 2025-11-08, `Vortragsgestaltung.docx` 2025-11-08, `KI_im_wissenschaftlichen_Arbeiten.docx` 2025-11-16, `Empirie.docx` 2025-11-19, `Diagramme.docx` 2025-12-12, `Denkfehler_und_Betrug.docx` 2026-01-10.

Loviscach, J. (2026): *Ingenieurmathematik 2.* Modulübersicht mit Stand 2026-05-20. Skripte und Aufgaben `IMA2_01` bis `IMA2_12`; die Skripte zu `IMA2_07` (Version 27. Mai 2026) und `IMA2_09` (Version 10. Juni 2026) sind am 13.12.2026 nachgeladen. Lokale Kopie `Ingenieurmathematik_2/`.

Loviscach, J. (o. J.): *Projekt 2: RC-Servo-Roboterarm.* Aufgabenstellung, Wintersemester 2026/27, 1 S. Datei `projekt/RC-Servo-Roboterarm.pdf` in diesem Repo (Dateidatum 23.11.2026), online im Ordner [j3l7h.de/lectures/2627ws/Projekt_2](https://j3l7h.de/lectures/2627ws/Projekt_2/).

Das *Springer Handbook of Robotics* von Siciliano und Khatib nennt die Modulübersicht in Loviscach (2025/2026a) als weiterführende Literatur. Es liegt in der eigenen Fachbuch-Bibliothek nicht vor und ist für dieses Dokument nicht gelesen; unter `loviscach/` liegen nur Titelei und Inhaltsverzeichnis der 2. Auflage (`Springer-Handbook-of-Robotics_inhalt.pdf`), die den DOI in Abschnitt 2.2 bestätigen.
