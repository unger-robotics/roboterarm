---
title: "Mess-, Sicherheits- und Evaluationskonzept: Modulare Roboterarm-Plattform (4-DOF → SO(101))"
frage_nr: 20
date: 2026-12-14
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Mess-, Sicherheits- & Evaluationskonzept"
frage: "Alle Erkenntnisse aus den Abschlussarbeiten, dem gesamten 2526ws-Lehrmaterial (inkl. Einführung, Menschzentrierte Entwicklung, Security) und Ingenieurmathematik 1/2 in ein direkt nutzbares Mess-, Sicherheits- und Evaluationskonzept zusammenführen"
anhaenge:
  - "RC-Servo-Roboterarm.pdf"
  - "17_anforderungsspezifikation_modulare_roboterarm_plattform.md"
  - "18_nutzung_abschlussarbeiten_roboterarm_projekt.md"
  - "19_auswertung_lehrmaterial_2526ws_projekt2.md"
  - "templates/din_plot_template.py"
  - "templates/messprotokoll_vorlage.csv"
tags:
  - roboterarm
  - so101
  - messkonzept
  - evaluation
  - safety
  - security
  - privacy
  - hci
  - fmea
  - sotif
  - fehlerfortpflanzung
  - matplotlib
  - din461
  - ki-erklaerbarkeit
---

# Mess-, Sicherheits- und Evaluationskonzept: Modulare Roboterarm-Plattform (4-DOF → SO(101))

Dieses Dokument führt die übertragbaren Erkenntnisse aus den sechs Robotik-Abschlussarbeiten (Thiele 2014, Kramp 2024, Mannherz 2024, Pessel 2025, Ruiz Holtgrefe 2025, Axmann 2025), dem Vorjahres-Lehrmaterial von Jörn Loviscach (`2526ws` inkl. `Einfuehrung.docx`, `Menschzentrierte_Entwicklung.docx` und `Security.docx`) sowie den relevanten Kapiteln aus **Ingenieurmathematik 1 (Analysis) & 2** zu einem Arbeitsleitfaden für **Projekt 2 – RC-Servo-Roboterarm** zusammen. Es dient gleichzeitig als **Präregistrierung** der Messreihen (Schutz vor *HARKing*, *Cherry Picking* und *p-Hacking*) und als Grundgerüst für den finalen **IMRAD-Projektbericht**.

---

## 1. Prozessrahmen & Traceability-Matrix (V-Modell & Spiralmodell)

Gemäß `Entwicklungsprozesse.docx` folgt das Projekt einem **inkrementellen, iterativen V-Modell** mit **Co-Design von Cyber und Physik** (`Einfuehrung.docx`: bewusste Aufgabenteilung zwischen Mechanik und Software – steifes PLA+, selbstzentrierende V-Nut-Greiferbacken und magnetisch rastende ArUco-Halterung entlasten Vision und Regelung). Für die Bedien- und LLM-Schnittstelle wird dieses Vorgehen durch das **Spiralmodell der menschzentrierten Entwicklung nach DIN EN ISO 9241-210** (`Menschzentrierte_Entwicklung.docx`) ergänzt: Frühe Prototypen (Paper Prototype, Wireframe, *Wizard-of-Oz*-Test von Prompt-Kommandos) verhindern Fehlentwicklungen vor dem eigentlichen Code-Ausbau.

Jede Anforderung aus `17_anforderungsspezifikation_modulare_roboterarm_plattform.md` ist eindeutig mit Messreihe, Teststufe und Abnahmekriterium verknüpft:

| Anforderung / Ziel (`RC-Servo-Roboterarm.pdf` & `17_...md`) | Messreihe / Nachweis | Teststufe (`Entwicklungsprozesse.docx`) | Abnahmekriterium |
| :------------- | :------------------- | :--------------- | :------------- |
| `ANF-AUF-02`, `ANF-HW-02`, `ANF-HW-10` (Kräfte & Drehmomente) | **M1:** Statische Zug-/Haltekraft ($2\,\text{N}$-Kraftmesser) vs. Datenblatt inkl. Fehlerfortpflanzung | HIL / Feldtest | Real gemessenes Drehmoment, Größtfehler & Sicherheitsfaktor dokumentiert |
| `ANF-AUF-02`, `ANF-3D-03`, `RC-Servo-Roboterarm.pdf` (Elastizität) | **M2:** Statische Nachgiebigkeit am Greifpunkt (TCP, *Tool Center Point*) $c = \Delta z / \Delta F$ in $\text{mm/N}$ & Nachschwingen | HIL / Feldtest | Regressionsgerade + SD-Fehlerbalken für Stufe 0 & Stufe 1 |
| `ANF-AUF-02`, `ANF-SW-01`–`03`, `ANF-3D-11` (Wiederholgenauigkeit & Arbeitsraum) | **M3:** 2D-Workspace-Heatmap, Offset vs. Streuung, Backlash-Scan, Zeit-/Raumsynchronisation | Unit $\rightarrow$ SIL $\rightarrow$ HIL | **AK-05** (Stufe 0: M1–M3 mit Rohdaten) & **AK-02** (SO(101) identisch skaliert) |
| `ANF-SW-05`, `ANF-HW-11` (Bus-Latenz, Protokoll & Telemetrie) | **M4:** Zykluszeit-Histogramm, QoS/Robustheit (`firmware/README.md`) + Peephole-Temperatur-Logging | Unit / HIL | Median, 99.-Perzentil, Max-Ausreißer & Log-Nachweis |
| `ANF-AUF-03`, `RC-Servo-Roboterarm.pdf` (OpenCV vs. PyTorch/multimodales LLM) | **M5:** 6-Farben-Konfusionsmatrix, Precision/Recall/FPR unter 3 Lichtszenarien | SIL / Feldtest | Reproduzierbarer Methodenvergleich + SOTIF-Fehleranalyse |
| `ANF-SW-06` (Safety, Soft-Limits, E-Stop; offen: Security und Privacy haben in Dokument 17 keine ID) | **Sicherheitsnachweise (Abschnitt 4):** FMEA F1–F13 (4.2), HAZOP/STPA (4.3), Einschalt-Checkliste (4.4), Injektionstests Fehlkoordinate, USB-Abriss und Prompt-Grenzfall (4.5) | Unit / SIL / HIL | Alle kritischen RPZ durch technische Barrieren abgesenkt |
| `ANF-FW-01`–`15` (Firmware Stufe 0: Protokoll, Endanschläge, Rampe, Funkstille) | Komponententests der Firmware (`pio test -d firmware -e native`, 38 Fälle) und SIL-Tests des Treibers gegen die nachgebildete Firmware (`tests/test_waveshare_4dof.py`) | Unit / SIL | Alle Tests bestehen; Endanschläge und Haltegründe am Arm stichprobenweise geprüft |
| `ANF-AUF-04` bis `ANF-AUF-06`, Leitfrage *„Spielzeug oder mehr?“* & `AK-03` | **M6:** $10\times$-Sortierlauf, CPS-Abwägung (`Einfuehrung.docx`), Usability-Check & Kosten-/Wartbarkeits-Bilanz | Abnahmetest | **AK-01**, **AK-02**, **AK-03** (Null-Verschwendung Stufe 1 $\rightarrow$ 2), **AK-04** (Sortierlauf), **AK-05** (Messgrößen) |

---

## 2. Präregistriertes Mess- & Evaluationskonzept (`M1`–`M6`)

**Präregistrierte Fassung [gewählt 2026-12-14].** Als präregistriert gilt die Fassung dieses Dokuments vom 14.12.2026 mit dem Git-Tag `stufe0-praereg`. Sie gilt für alle Messreihen, die danach beginnen: M1, M2, M4 bis M6 und die zehn Anfahrten je Punkt bei M3. Die Fahrten vom 12. und 13.12.2026 liefen vor dieser Festlegung, als das Dokument noch geändert wurde (Kreisscheibe, Drehachse, Ringtest, Umsetztest `AK-01`; Dokument 21). Sie gelten als Vorversuche; ihre Rohdaten bleiben unter `data/` und gehen nach Kriterium 5 in die Diskussion ein. Weicht eine spätere Messung von dieser Fassung ab, steht die Abweichung mit Datum und Grund hier:

* bisher keine Abweichung

### 2.1 Verbindliche Gütekriterien (`Empirie.docx`, `Denkfehler_und_Betrug.docx`)

Alle Messreihen müssen vorab festgelegte Kriterien erfüllen und alle Rohdaten als CSV/JSON im Git-Repository ablegen (*Open Data*):

1. **Objektivität:** Feste Messvorschrift (Start immer aus der Ruhestellung `home()`, feste Geschwindigkeit `speed = 0.5`, definierte Ausschwingzeit $t_{\text{settle}} = 0{,}5\,\text{s}$), dokumentiertes Setup-Foto.
2. **Validität:** Jede Messgröße ist physikalisch operationalisiert (z. B. Elastizität als Steigung $c = \Delta z / \Delta F$ statt subjektiver Einschätzung); das Drehmoment aus dem Datenblatt steht als Herstellerangabe nach `Quellen.docx` getrennt von der eigenen Messung.
3. **Reliabilität:** Systematischer Fehler (Offset/Bias) und zufällige Streuung (Wiederholgenauigkeit, Standardabweichung $s$) werden stets getrennt berechnet.
4. **Generalisierbarkeit:** Messungen an unterschiedlichen Auslagen (nah/mittel/weit) und unter mindestens drei dokumentierten Lichtbedingungen (analog Ruiz Holtgrefe 2025). Auf Stufe 0 ist der Ring in Greifhöhe nur $21{,}5\,\text{mm}$ breit ($R = 154{,}5 \ldots 176\,\text{mm}$, Dokument 21); dort wird statt nach der Auslage nach dem Drehwinkel gestaffelt: drei Stellen auf $R = 170\,\text{mm}$ bei den Feldwinkeln $45^\circ$, $90^\circ$ und $135^\circ$, also in den Zonen rechts, Mitte und links aus `llm_planner.sorting_zones_mm` [gewählt 2026-12-14]. 3 und 9 Uhr selbst liegen an den Endanschlägen von Achse 0 und kommen deshalb nicht in Frage.
5. **Kein Cherry Picking:** Fehlschläge, Ausreißer, abgebrochene 3D-Testdrucke (`ANF-3D-05`) und fehlgeschlagene LLM-Tool-Calls bleiben in den Rohdaten erhalten und werden in der Diskussion ausgewertet.

### 2.2 Vorab-Kalibrierung, Synchronisation & mathematische Fehlerfortpflanzung

Bei Ruiz Holtgrefe (2025) senkt das Nachmessen einer mechanischen Konstante den Positionsfehler weit stärker als ein genaueres Integrationsverfahren (Dokument 18, Abschnitt 4); bei Pessel (2025) führt eine ungenaue Distanzschätzung zu falschen Bewegungsschätzungen. Daher gilt vor **M1–M6** die Reihenfolge aus `Intelligente_Regelung.docx` (**Identifikation $\rightarrow$ Kalibrierung $\rightarrow$ Validierung**):

* **Physische Vermessung (Messschieber, analog Axmann 2025):** Reale Armlängen $L_1, L_2, \dots$, Kamerahöhe $H_{\text{cam}}$, Kamera-Lotpunkt $(x_{\text{cam}}, y_{\text{cam}})$, Greifer-Markerhöhe $h_{\text{marker}}$ und TCP-Offset $d_{\text{tip}}$ messen und versioniert in `config/waveshare_4dof.yaml` bzw. `config/so101_follower.yaml` ablegen.
* **Zeit- und Raumsynchronisation (`Intelligente_Sensorik.docx`):**
  * *Raumsynchronisation:* Eindeutige Transformation zwischen Pixelkoordinaten, Tischoberfläche (ArUco-Homographie in `vision/calibration.py`) und Roboter-Basiskoordinatensystem inkl. Parallaxenkorrektur der Markerhöhe $h_{\text{marker}}$.
  * *Zeitsynchronisation:* Da USB-Webcams das Bild verzögert liefern (Größenordnung $50\text{--}120\,\text{ms}$ als eigene Annahme ohne Quelle, am Aufbau zu messen), wird für statische Messungen (M3) erst nach Ablauf der Ausschwingzeit $t_{\text{settle}}$ und dem Verwerfen veralteter Kamera-Pufferframes (Flush) aufgenommen. Bei zeitgekoppelten Logs (`ArmState` + Vision) werden gemeinsame monotone Zeitstempel (`time.perf_counter()`) geschrieben.
* **Modell-Einordnung & Kinematik-Eindeutigkeit (`Intelligente_Regelung.docx`, `IMA1_AN_03`, `05`, `07`):** Analytische IK (Kosinussatz, $\operatorname{atan2}$, Additionstheoreme) = **White-Box-Modell**; kalibrierte Parameter + gemessene Nachgiebigkeitskorrektur = **Grey-Box-Modell**. Stand 2026-12-13: Stufe 0 rechnet nicht analytisch, sondern mit gemessenen Tabellen je Achse (Dokument 21); der Kosinussatz steht nicht in `IMA1_AN_05` und ist eigene Übertragung. Die Bereichseinschränkung der Gelenkwinkel (Ellenbogen-oben vs. Ellenbogen-unten) sichert die lokale **Umkehrbarkeit** (`IMA1_AN_03`). Validiert wird streng an **neuen, nicht zur Kalibrierung verwendeten** Testpunkten.
* **Fehlerfortpflanzung & Größtfehlerabschätzung (`IMA1_AN_10`, `IMA2_07`, `IMA2_10`, `IMA2_11`):**
  Mit der linearen Näherung (Taylor-Entwicklung 1. Ordnung, totales Differential für Funktionen mehrerer Veränderlicher) lässt sich der systematische **Größtfehler** (für Fehlerbalken nach `Diagramme.docx`) aus den Mess- und Winkelunsicherheiten abschätzen:
  * *Drehmomentmessung (M1):* Bei $M(F, r) = F \cdot r$ gilt
    $$\Delta M_{\max} \approx r \cdot \Delta F + F \cdot \Delta r$$
  * *Vorwärtskinematik & Servo-Spiel (M3):* Für eine TCP-Koordinate $p_k(\theta_1, \dots, \theta_n)$ ergibt sich über den Gradienten $\nabla p_k$ (`IMA2_11`) die maximale Positionsabweichung bei Gelenkwinkel-Unsicherheiten $\Delta \theta_i$ (Quantisierung, Getriebespiel):
    $$\Delta p_{k,\max} \approx \sum_{i=1}^{n} \left|\frac{\partial p_k}{\partial \theta_i}\right| |\Delta \theta_i|$$
  * *Sensitivität im Arbeitsraum:* Große Beträge der partiellen Ableitungen (bzw. $\|\nabla p_k\|$) markieren Posen hoher Fehlerempfindlichkeit und erklären Abweichungsmuster in der 2D-Workspace-Heatmap physikalisch statt rein deskriptiv.

### 2.3 Die sechs Messreihen im Detail

#### M1 – Statische Kraft- & Drehmomentmessung
* **Aufbau:** Waagerecht ausgestreckter Arm bei definiertem Hebelarm $r \in \{100\,\text{mm},\; 150\,\text{mm},\; r_{\max}\}$ (Worst-Case-Lastmoment bei $\theta = 0°$ wegen $\tau = r \cdot F \cdot \cos\theta$; Winkelfunktionen aus `IMA1_AN_05`, die Drehmomentformel steht dort nicht und ist eigene Übertragung; Extrema `IMA1_AN_11`). Mit dem $2\,\text{N}$-Kraftmesser vertikal am TCP belasten, bis der Servo sichtbar nachgibt bzw. im SO(101) das Last-Limit (`joint_loads`) erreicht.
* **Hebelarm auf Stufe 0 [KI-Ergänzung]:** Ganz waagerecht lässt sich der Arm nicht strecken. Am flachsten liegt er mit Achse 2 bei $2325\,\text{µs}$ ($\alpha = 13{,}1^\circ$) und Achse 1 bei $1450\,\text{µs}$ ($\beta = -7{,}1^\circ$, `achse1_tabelle` und `achse2_tabelle` in `config/waveshare_4dof.yaml`). In dieser Pose ist $r$ der waagerechte Abstand von der Achse des Schultergelenks S zum Angriffspunkt der senkrechten Kraft. Damit gilt $\tau = r \cdot F$; der Faktor $\cos\theta$ steckt schon im waagerechten Abstand. Die Kraft greift bei $r = 100\,\text{mm}$ und $150\,\text{mm}$ am Arm an, bei $r_{\max}$ am TCP. Gemessen werden der Abstand mit dem Lineal und die Pose als Pulsbreiten. Welche Achse zuerst nachgibt, wird beobachtet und protokolliert.
* **Auswertung:** Gemessenes effektives Drehmoment am Schultergelenk inkl. Größtfehler $\Delta M_{\max} \approx r\,\Delta F + F\,\Delta r$ (`IMA1_AN_10`/`IMA2_11`):
  $$M_{\text{mess}} = F_{\max} \cdot r$$
  Direkter Vergleich gegen die statische Überschlagsrechnung (nach Axmann 2025; Schwerpunkt-/Massenabschätzung über `IMA2_12`) und das Hersteller-Datenblatt (z. B. ST3215: $M_{\text{DB}} \approx 30\,\text{kg}\cdot\text{cm} \approx 2{,}94\,\text{N}\cdot\text{m}$) mit Sicherheitsfaktor $S = M_{\text{mess}} / M_{\text{Kegel}}$ (offen: wie $M_{\text{Kegel}}$ bestimmt wird, ist noch nicht festgelegt).
* **Offen auf Stufe 0 (Stand 2026-12-13):** Achse 1 trägt seit dem 2026-12-13 einen MG996R statt des MG90S. Ob der $2\,\text{N}$-Kraftmesser diese Achse zum Nachgeben bringt, ist vor der Messung zu prüfen; die Abschätzung steht bei `ANF-AUF-02` in Dokument 17.

#### M2 – Elastizität / statische Nachgiebigkeit & Dynamik am TCP
* **Aufbau:** Arm auf definierter Referenzpose (z. B. $r = 150\,\text{mm}$, $z = 50\,\text{mm}$ über dem DIN-A3-Millimeterblock). Vertikale Last in Stufen $F \in \{0{,}0;\; 0{,}25;\; 0{,}5;\; 0{,}75;\; 1{,}0\}\,\text{N}$ mit dem $2\,\text{N}$-Kraftmesser aufbringen ($n = 5$ Wiederholungen pro Stufe, Entlastung dazwischen zur Erfassung der Hysterese/Restverformung) [gewählt 2026-12-14; vorher bis $2{,}0\,\text{N}$]. An $150\,\text{mm}$ ergibt $1{,}0\,\text{N}$ höchstens $0{,}15\,\text{N}\cdot\text{m}$, das sind $83\,\%$ des Blockiermoments des MG90S an Achse 2 ($0{,}18\,\text{N}\cdot\text{m}$ bei $4{,}8\,\text{V}$, Tower Pro o. J.a) [gerechnet]. Mit $2{,}0\,\text{N}$ wären es $0{,}30\,\text{N}\cdot\text{m}$ gewesen, mehr als das Blockiermoment; gemessen hätte die letzte Stufe dann das Nachgeben des Servos, nicht die Elastizität. Gibt der Servo schon unterhalb von $1{,}0\,\text{N}$ sichtbar nach, endet die Reihe dort, und die Stufe wird protokolliert.
* **Auswertung:** Lineare Regression von $\Delta z$ über $F$ ergibt die statische Nachgiebigkeit $c$ bzw. Steifigkeit $k$:
  $$\Delta z(F) = c \cdot F + \Delta z_0, \qquad k = \frac{1}{c} \;\left(\text{in } \frac{\text{N}}{\text{mm}}\right)$$
  Darstellung als Scatterplot mit Regressionsgerade und **Standardabweichungs-Fehlerbalken** (nach `Diagramme.docx`).
* **Dynamische Einordnung (`IMA1_AN_14`, `IMA2_01`–`03`, `IMA2_08`–`09`):** Die gespeicherte elastische Verformungsarbeit entspricht $W = \int_0^{\Delta z} F(z)\,dz \approx \frac{1}{2} k (\Delta z)^2$. Zusammen mit der effektiven Endeffektormasse $m_{\text{eff}}$ erklärt die gemessene Steifigkeit $k$ das beobachtete mechanische Nachschwingen beim Abstoppen als gedämpften linearen Oszillator ($m_{\text{eff}}\ddot{z} + d\dot{z} + kz = 0$, Eigenfrequenz $f_0 \approx \frac{1}{2\pi}\sqrt{k/m_{\text{eff}}}$); periodischer Servo-Jitter lässt sich bei Bedarf per Fourier-Analyse (`IMA2_08`–`09`) von mechanischen Schwingungen trennen. Dabei gilt das Abtasttheorem aus `IMA2_09`: Die Kamera erfasst nur Frequenzen unterhalb ihrer halben Bildrate, darüber entsteht Aliasing.

#### M3 – 2D-Workspace-Heatmap, Wiederholgenauigkeit & Backlash
* **Aufbau:** Einheitliches Raster ($15\,\text{mm}$ oder $20\,\text{mm}$, so präregistriert; zur Abweichung im Skript siehe unten) auf dem DIN-A4-ArUco-Kalibrierfeld. Die **ArUco-Marker-Halterung (`ANF-3D-11`)** sitzt idealerweise über eine 3D-gedruckte **Magnet-Rast-Verzahnung** (nach Axmann 2025) spielfrei und werkzeuglos abnehmbar am Endeffektor. Vor der Aufnahme erfolgt ein Kamera-Puffer-Flush nach $t_{\text{settle}}$ (Zeitsynchronisation nach `Intelligente_Sensorik.docx`).
* **Parallaxenkorrektur & TCP-Berechnung:**
  $$x_{\text{marker}} = x_{\text{cam}} + (x_{\text{proj}} - x_{\text{cam}})\left(1 - \frac{h_{\text{marker}}}{H_{\text{cam}}}\right), \qquad \vec{p}_{\text{TCP}} = \vec{p}_{\text{marker}} + d_{\text{tip}} \cdot \vec{u}_{\text{fwd}}$$
* **Trennung von Validität und Reliabilität:**
  * *Systematischer Fehler (Genauigkeit/Validität):* $e_{\text{sys}} = \|\bar{\vec{p}}_{\text{TCP}} - \vec{p}_{\text{soll}}\|_2$
  * *Wiederholgenauigkeit (Streuung/Reliabilität, $n = 10$ Anfahrten):* $s_r = \sqrt{\frac{1}{n-1}\sum_{k=1}^{n} \|\vec{p}_{\text{TCP},k} - \bar{\vec{p}}_{\text{TCP}}\|_2^2}$
  * *Umkehrspiel (Backlash):* Mittlere Rasterreihe aus zwei entgegengesetzten Richtungen ($+x$ vs. $-x$) anfahren und Differenzvektor $\Delta \vec{p}_{\text{backlash}}$ auswerten. Auf Stufe 0 zeigt das so kein Umkehrspiel: Der Treiber fährt jede Achse immer aus derselben Richtung an (Dokument 21, „Fahren“). Dort ist die Umkehrspanne je Achse mit eigenen Fahrten gemessen (Achse 0 $1{,}1^\circ$, Dokument 21).
* **Geometrie- & Trajektorien-Abgleich:** Die erreichbare Fläche des Halbmond-Bands (auf Stufe 0 ein schmaler Ring, Dokument 21) sowie das 3D-Arbeitsvolumen werden über `IMA1_AN_14` (Flächen/Rotationskörper) bzw. `IMA2_12` verifiziert; weiche Stützpunkt-Bewegungen folgen `IMA1_AN_04` (Polynom-Interpolation), `IMA1_AN_11` (Wendepunkte/Krümmung) und `Praktikum_5.pdf` (kürzester Winkelweg im Konfigurationsraum). Bei stark verrauschten Online-Positionsmessungen kann optional ein Zustandsschätzer nach `Extended_Kalman_Filter.pdf` / `Praktikum_2.pdf` eingesetzt werden.
* **Vergleichbarkeit (`AK-02`):** Stufe 0 (4-DOF) und Stufe 1 (SO(101)) nutzen **identisches Skript** (`experiments/workspace_heatmap.py`), **identisches Raster** und **identische Farbskalierung** ($0\text{--}10\,\text{mm}$).
* **Abweichung auf Stufe 0 (Stand 2026-12-13):** Das kartesische Raster trifft den Arbeitsraum des 4-DOF-Arms kaum. Von den 35 Punkten des Rasters in `experiments/workspace_heatmap.py` ($x = -90 \ldots 90\,\text{mm}$, $y = 80 \ldots 200\,\text{mm}$, Schritt $30\,\text{mm}$, also gröber als die präregistrierten $15$ oder $20\,\text{mm}$ oben: eine Abweichung von der Präregistrierung) erreicht der Arm in Greifhöhe ($z = 16\,\text{mm}$) 6 und in Transithöhe ($z = 55\,\text{mm}$) 19 [gerechnet 2026-12-13 mit dem Treiber und `config/waveshare_4dof.yaml`], weil die Endanschläge nur einen Ring um die Drehachse zulassen (Dokument 21). Stufe 0 ist deshalb mit dem Polarraster aus `experiments/kreisscheibe.py` gemessen (Rohdaten `data/kreisscheibe_*.csv`). Für `AK-02` ist noch festzulegen, ob Stufe 1 dasselbe Polarraster fährt oder ob der Vergleich auf die gemeinsamen Punkte in $z = 55\,\text{mm}$ beschränkt wird.

#### M4 – Bus-Kommunikationslatenz, Protokollqualität & Telemetrie-Benchmark (Stufe 0 / 1 / 2)
* **Methodik (Kramp 2024, Thiele 2014 & `Vernetzung_und_Kommunikation.docx`):**
  * Bewertung der Host-MCU-/Bus-Schnittstelle (`firmware/README.md` & STS3215-Bus) nach den Kriterien aus `Vernetzung_und_Kommunikation.docx`: **Durchsatz, Latenz, QoS/Determinismus, Robustheit (Prüfsummen/Timeout), Request/Response-Muster sowie Informationsmodellierung & Versionierung**.
  * $N = 1000$ konsekutive Schreib-Lese-Zyklen (`move_joints` + `get_state`) über den seriellen Bus-Adapter zeitlich messen (`time.perf_counter()`), getrennt nach erstem Zyklus nach `connect()` (Start-Verzögerung nach Kramp) und eingeschwungenem Betrieb.
  * Auswertung als **Histogramm** inkl. Median, 99.-Perzentil und Maximum (Sichtbarmachen der $1\,\text{ms}$-USB-Zeitscheiben nach Thiele).
  * **Optimierungs-Nachweis:** Vergleich Einzel-Register-Reads vs. **Block-Read** (Position, Geschwindigkeit, Last in einem Paket) + **Peephole-Abfrage** der Motortemperatur (`temperatures_c` nur mit $1\,\text{Hz}$ bzw. reihum pro Servo-ID) sowie reduziertes *Status Return Level*.
  * Lokales CSV-Logging von `ArmState` (nach `Deployment_und_Betrieb.docx`) zur Erkennung von Lastspitzen und Erwärmung (*Predictive Maintenance* im Kleinen); Energieaufnahme aus diskreten Strom-/Spannungs-Logs numerisch integrierbar (`IMA1_AN_12`).

#### M5 – Computer-Vision- & KI-Evaluation (OpenCV vs. PyTorch / multimodales LLM)
* **Vorverarbeitung für `vision/peg_detector.py` (aus Abschlussarbeiten):**
  1. **Zeitliches Tiefpassfilter** (nach Mannherz 2024 gegen das Sensorrauschen der Kamera; die Mittelung über 3–5 Frames und das Ziel Kunstlichtflackern sind eigene Übertragung, Mannherz vermutet das Flackern nur als Ursache).
  2. **Histogrammausgleich / CLAHE** auf dem Helligkeitskanal (V in HSV bzw. Y in YUV) – nach Ruiz Holtgrefe (2025) im Innenraum deutlich robuster als die inverse Gammakorrektur und bei kurzen Sequenzen besser als Patch Normalization. Ruiz Holtgrefe nutzt den globalen Histogrammausgleich; CLAHE ist eigene Übertragung.
  3. **Morphologisches Öffnen** zur Unterdrückung des DIN-A3-Millimeterpapier-Rasters (eigene Übertragung; bei Mannherz 2024 blieb das Gitter von kariertem Papier sichtbar, dort isolieren die morphologischen Operationen Kanten und Orientierungen).
  4. **Gewichteter Schwerpunkt** $\vec{r}_m = \frac{1}{M}\sum_i m_i \vec{r}_i$ gegen flackernde Kegelränder (Pessel 2025).
  5. **Kurzzeitgedächtnis mit Decay & Confidence** gegen kurzzeitige Verdeckung durch den Roboterarm (Pessel 2025).
* **Testmatrix (3 Lichtszenarien analog Ruiz Holtgrefe 2025):**
  * `L1`: Konstante Deckenbeleuchtung (Referenz).
  * `L2`: Seitliches Tageslicht + Schattenwurf.
  * `L3`: Gedimmtes Mischlicht / Reflexion auf lackierten Holzspielkegeln.
* **Metriken (`Intelligente_Datenanalyse.docx`, `Praktikum_3.pdf`, Ruiz Holtgrefe 2025):**
  * **7×7-Konfusionsmatrix** über alle sechs Kegelfarben (Blau, Rot, Grün, Gelb, Schwarz, Lila) + Klasse „Kein Kegel / Hintergrund“.
  * **Precision, Recall, FPR** sowie mittlere Inferenzzeit (in $\text{ms}$) und API-Kosten (für multimodales LLM); `Praktikum_3.pdf` (PyTorch-Klassifizierung) dient als konzeptionelle Brücke zwischen klassischem Feature-Engineering (OpenCV) und Foundation-Model/VLM:
    $$\text{Precision} = \frac{\text{TP}}{\text{TP} + \text{FP}}, \qquad \text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}}, \qquad \text{FPR} = \frac{\text{FP}}{\text{FP} + \text{TN}}$$
  * **Laufzeitmodellierung** (nach Mannherz 2024): Verarbeitungszeit als lineare Regression über die Anzahl sichtbarer Kegel ($1\text{--}12$).

#### M6 – End-to-End-Sortiertest, Usability & CPS-Bilanz („Spielzeug oder mehr?“)
* **Umsetz- & Sortiertest (`AK-01` Umsetztest, `AK-04` Sortierlauf):** Mindestens $10\times$ vollständige Pick-&-Place-Zyklen pro Ausbaustufe; Protokollierung jeder Fehlerursache (Erkennung, Greifen, Transport, Ablegen – strikte Trennung *Auslöser* vs. *Ursache*).
* **Usability- & HMI-Kurzcheck (`Menschzentrierte_Entwicklung.docx`, `Mensch-Maschine-Schnittstellen.docx`):** Kurzer *Cognitive Walkthrough* bzw. *Think-Aloud*-Durchlauf mit einem Teammitglied/Dritten beim Starten, Prompten und Not-Halt-Auslösen (Prüfung auf klares Systemfeedback, Vermeidung von Fehlalarmen / *Alarm Fatigue* und *Out-of-the-Loop*-Effekten).
* **CPS-Abwägung (`Einfuehrung.docx`) & Kosten-/Gewichts-/Wartbarkeits-Bilanz (nach Axmann 2025 & `Deployment_und_Betrieb.docx`):**

| Kriterium | Stufe 0: Waveshare 4-DOF | Stufe 1: SO(101) Follower | Stufe 2: Leader + Follower |
| :------------------- | :------------ | :---------------- | :------------- |
| Freiheitsgrade & Sensorik | 4 DOF, PWM ohne Feedback | 6 DOF, 12-Bit-Encoder, Last, Temp. | 2× 6 DOF, Teleoperation |
| Hardware-Zusatzkosten | $172{,}14\,\text{€}$ bestellt, davon $54{,}90\,\text{€}$ für den Arm (`hardware/RC-Servo-Roboterarm-Kostenuebersicht.md`); der zweite MG996R stammt aus dem eigenen Vorrat und geht ohne Preis ein; Labornetzteil, XIAO und Mac waren vorhanden | $\approx 170\,\text{€}$ | $+\approx 160\,\text{€}$ ($\approx 330\,\text{€}$ ges.) |
| PLA+-Verbrauch / Druckzeit / Strom | n. a. (Alu-Kit) | *real aus Slicer & Energiezähler eintragen* | *real eintragen* |
| Gesamtgewicht (Arm inkl. Greifer) | *messen in g* | *messen in g* | *messen in g* |
| Mittlerer Positionsfehler / Streuung | *aus M3 in mm* | *aus M3 in mm* | *aus M3 in mm* |
| Statische Nachgiebigkeit $c$ | *aus M2 in mm/N* | *aus M2 in mm/N* | *aus M2 in mm/N* |
| CPS-Abwägung (`Einfuehrung.docx`) | Geringe Intelligenz/Robustheit, kaum Feedback | Hohe Intelligenz/Effizienz, Telemetrie, wartbar | Vollwertige Forschungs-/Demonstrator-Plattform |
| Open Hardware & *Right to Repair* | Gering (Standard-Kit) | Hoch (SO-ARM101 STL/STEP, nachdruckbar, M2/M3) | Hoch (keine Ausmusterung aus Stufe 1) |

---

## 3. DIN-461/1313-, Tufte- & Informationsvisualisierungs-Vorlage

Die ausführbare Python-Vorlage liegt im Repo unter **`templates/din_plot_template.py`** (inkl. Selbsttest). Sie setzt die Vorgaben aus `Diagramme.docx`, `Praktikum_6.pdf` und `Menschzentrierte_Entwicklung.docx` um:

* **Einheitenformat (DIN 461 / DIN 1313):** Immer `Größe in Einheit` (z. B. `x in mm`, `Vertikale Prüfkraft F in N`, `Gelenkwinkel in °`, `Temperatur in °C`) – **niemals** eckige Klammern (`[mm]`).
* **Deutsches Zahlenformat:** Dezimalkommas auf Achsen und Colorbars via `FuncFormatter`.
* **Farbenblindheit & Tufte:** Okabe-Ito-Palette + `cividis_r` (perzeptuell uniform, rot-grün-blind-sicher) + unterschiedliche Marker/Linienstile; obere/rechte Rahmenlinien entfernt; bei Säulendiagrammen y-Achse stets ab $0$.
* **Fehlerbalken-Pflicht:** Typ (`Standardabweichung`, `Standardfehler` oder `Größtfehler` aus Abschnitt 2.2) und Stichprobengröße $n$ explizit in Titel oder Bildunterschrift angeben.
* **Keine Doppel-y-Achsen** (strenger als `Diagramme.docx`, das zwei y-Achsen nur als oft schlechter lesbar einstuft): Zusammengehörige Zeitreihen (Winkel, Motorlast, Temperatur) in gestapelten Subplots mit geteilter Zeitachse (`sharex=True`).
* **Hochdimensionale Informationsvisualisierung (`Menschzentrierte_Entwicklung.docx`):** Neben Heatmaps bieten sich für den Vergleich mehrerer Messpunkte über viele Parameter gleichzeitig (Auslage $r$, Fehler $e_{\text{sys}}$, Streuung $s_r$, Motorlast, Temperatur) **Parallel Coordinates** an.
* **Vektorgrafik-Export:** Jede Abbildung wird automatisch als **`.pdf`** und **`.svg`** gespeichert.

### Schnellnutzung im eigenen Skript

```python
import numpy as np
from templates.din_plot_template import (
    plot_workspace_comparison,
    plot_elasticity_regression,
    plot_stacked_telemetry,
    plot_latency_histogram,
    plot_confusion_matrix,
)

# Beispiel: Identisch skalierter Vergleich Stufe 0 vs. Stufe 1 (AK-02)
plot_workspace_comparison(
    x_mm=x_grid,
    y_mm=y_grid,
    err_4dof_mm=err_4dof,
    err_so101_mm=err_so101,
    dx_4dof_mm=dx_4dof,
    dy_4dof_mm=dy_4dof,
    dx_so101_mm=dx_so101,
    dy_so101_mm=dy_so101,
    vmax_mm=10.0,
    out_stem="plots/workspace_vergleich",
)
```

---

## 4. Sicherheits-, Security-/Privacy-Konzept, FMEA, HAZOP/STPA & Human Factors

### 4.1 Begriffsrahmen (`Einfuehrung.docx`, `Safety.docx`, `Security.docx`)
* **Echtzeit ohne Undo (`Einfuehrung.docx`):** Jeder fehlerhafte Steuerbefehl hat irreversible physische Konsequenzen (Kollision, Getriebeschaden, Quetschung).
* **Fehler (*Fault*) / Ausfall (*Failure*) / Störung (*Disturbance*) (`Safety.docx`):** Trennung zwischen internem Defekt (z. B. Nullpunkt-Drift), Funktionsverlust (USB-Abriss) und äußerem Einfluss (Lichtwechsel, Stoß).
* **SOTIF (*Safety of the Intended Functionality*):** Hardware und Code laufen fehlerfrei, aber unklare Umgebungsbedingungen (Spiegelung, verdeckte Kegel, mehrdeutige Spracheingabe an das LLM) führen zu unsicheren Aktionen.
* **Safety/Security Nexus & Security by Design (`Security.docx`):** Während *Safety* vor zufälligen Fehlern schützt, schützt *Security* vor vorsätzlicher Manipulation (aus der Quelle: Supply Chain; eigene Beispiele: kompromittierte API-Keys, Prompt-Injection). Gegenmaßnahmen: **minimale Angriffsfläche** (keine unnötigen Netzwerkdienste), **Prinzip minimaler Privilegien** (LLM darf nur validierte `RobotArmBase`-Tools aufrufen, keinen beliebigen Code ausführen) und **Defense-in-Depth**.
* **Privacy by Design (`Security.docx`, DSGVO Art. 5):** Top-Down-Webcam und ausführliche Logs können unbeabsichtigt Personen, Hände oder Laborumgebungen erfassen (*Zielkonflikt Logging vs. Privacy*). Daher: **Datenminimierung & Zweckbindung** (Kamerabild strikt auf das Arbeitsfeld beschneiden, lokale OpenCV-Verarbeitung als Standard; vor jedem Cloud-VLM-Upload sicherstellen, dass keine Personen/Gesichter im Bildausschnitt sind; Logs lokal halten und ohne personenbezogene Kennungen speichern).
* **Architekturprinzip:** **Fail-Safe** (sofortiger Halt / Drehmoment-Freigabe bei Fehler) statt *Fail-Operational*.

### 4.2 FMEA-Tabelle (Bottom-up-Risikoanalyse nach DIN EN 60812 inkl. Security/Privacy)

Skala je $1$ (gering) bis $10$ (hoch): **$B$** = Bedeutung/Schwere, **$A$** = Auftretenswahrscheinlichkeit, **$E$** = Nicht-Entdeckungswahrscheinlichkeit, **$\text{RPZ} = B \cdot A \cdot E$**. `Safety.docx` nennt $B$, $A$ und $E$ (dort „Entdeckungswahrscheinlichkeit“) und ihr Produkt als klassische Vorgehensweise; die Skala und die Lesart von $E$ (hoher Wert = schwer zu entdecken) sind eigene Festlegung. Anders als in der üblichen Lesart, in der Maßnahmen nur $A$ und $E$ senken, sinkt hier bei F2 bis F13 auch $B$, weil die Maßnahmen die Folgen eines Fehlers begrenzen; bei F1 bleibt $B$ gleich. Die Werte $B'$, $A'$ und $E'$ von F4 und alle Werte von F12 und F13 hat die KI am 2026-12-14 vorgeschlagen; sie sind vom Verfasser noch zu prüfen [KI-Ergänzung]. F4 stand vorher auf der Rest-RPZ $24$ ($A' = 2$). Der Funkstille-Halt deckt aber nur die gestörte Verbindung bei laufendem XIAO ab, nicht das gezogene Kabel, und eine galvanische Trennung gibt es auf Stufe 0 nicht; deshalb jetzt $A' = 3$. In der Rest-RPZ zählen nur Maßnahmen, die umgesetzt sind.

::: {.quer .eng}
| ID | Komponente | Potenzielle Ausfallart | Auswirkung auf das System | Ursache | $B$ | $A$ | $E$ | RPZ | Technische / organisatorische Maßnahme | $B'$ | $A'$ | $E'$ | Rest-RPZ |
| :-- | :--------------- | :----------------------- | :------------------- | :----------------- | :-: | :-: | :-: | :--: | :---------------------------- | :-: | :-: | :-: | :---: |
| **F1** | Labornetzteil (`ANF-HW-03`) | Falsche Spannung eingestellt (mehr als $12\,\text{V}$ am HAT der Stufe 0, dessen VIN $6$ bis $12\,\text{V}$ verträgt, oder $>12{,}6\,\text{V}$ am SO(101)); seit 2026-12-11 sind beide Stufen auf $12{,}0\,\text{V}$ festgelegt (Stufe 1 noch nicht aufgebaut), verschieden ist die Strombegrenzung ($1{,}4\,\text{A}$ in Stufe 0, $3{,}5\,\text{A}$ in Stufe 1 laut `config/`); vorher stand hier „$12\,\text{V}$ am $9\,\text{V}$-HAT“ | Zerstörung von Servos / DC-DC-Wandler, Rauch | *Lapse* beim Wechsel zwischen Stufe 0 und Stufe 1 | 9 | 4 | 6 | **216** | Einschalt-Checkliste + OVP/OCP am Labornetzteil fest speichern; bei späterem Netzteilbetrieb eFuse (*TPS2640* nach Axmann) | 9 | 1 | 2 | **18** |
| **F2** | LLM-Planer (`ai/llm_planner.py`) | Halluzinierte Zielkoordinate oder ungültige Sequenz | Kollision mit Tisch, Stativ oder Kamera | LLM-Halluzination / *SOTIF* bei unklarem Prompt | 7 | 6 | 5 | **210** | Deterministische Schutzschicht `SafetyGuard` (`ai/llm_planner.py`) mit `is_reachable()` aus `RobotArmBase`, Bounding-Box-Soft-Limits, Transithöhe $z_{\text{safe}}$ erzwingen, JSON-Schema-Validierung | 4 | 2 | 1 | **8** |
| **F3** | Greifer-Servo (4-DOF / ST3215) | Mechanische Blockade / Dauer-Überlast beim Greifen | Überhitzung, Getriebeschaden, Kegel zerdrückt | Zu kleiner `open_ratio`, Kegel klemmt quer | 6 | 6 | 5 | **180** | Normierter `open_ratio` mit Kalibrieranschlag; im SO(101) Schutzlimit vor *Torque Enable* setzen (Kramp) + Lastüberwachung (`joint_loads`) + Peephole-Temperaturüberwachung (Thiele) | 4 | 2 | 2 | **16** |
| **F4** | USB-Seriell-Bus / PC-Adapter (`ANF-HW-11`) | Verbindungsabbruch oder Masseschleife / Rückspeisung | Arm bleibt in Bewegung hängen oder beschädigt PC-USB | Lockeres Kabel, unzureichende Trennung $12\,\text{V}$/USB | 8 | 4 | 4 | **128** | Stufe 0, umgesetzt: Halt nach $500\,\text{ms}$ Funkstille (`ANF-FW-07`), greift nur bei gestörter Verbindung mit laufendem XIAO. Bei gezogenem USB-Kabel ist der XIAO aus, der PCA9685 hält die zuletzt geschriebene Pulsbreite; der Arm bleibt mit Kraft stehen und wird nur am Netzteil (Taste „Output“) kraftlos (`projekt/rc-servo-plaene.md`). Gegen Rückspeisung bleiben die 5-V-Anschlüsse P2 Pin 1 und P4 Pin 2, 4 des HAT frei (Blatt 3). Galvanisch getrennt ist der Bus auf Stufe 0 nicht, XIAO und HAT teilen die Masse; das galvanisch getrennte Adapterboard (Thiele) bleibt Stufe 1, und dass der Adapter A trennt, ist nicht belegt (`ANF-HW-11`) | 6 | 3 | 2 | **36** |
| **F5** | Top-Down-Kamera (C270) | Stativ leicht verschoben oder Autofokus/Belichtung driftet | Systematischer Greifversatz $\rightarrow$ Kegel kippen um | Berührung am Tisch, Lichtwechsel (*SOTIF*) | 5 | 6 | 5 | **150** | Feste Tischklemme, Autofokus/Auto-WB deaktivieren, periodischer ArUco-Referenzcheck vor Start (`calibration.py`), Histogrammausgleich + zeitlicher Tiefpass | 4 | 2 | 2 | **16** |
| **F6** | 3D-Druck-Struktur (SO(101)) | Zu hohe Nachgiebigkeit oder Riss an Servo-Halterung | Hoher Positionsfehler, mechanisches Versagen | Falsches Material (PETG) oder Untermaß/Übermaß beim Druck | 6 | 4 | 4 | **96** | Steifes **PLA+** (`ANF-3D-03`), 3–4 Wandlinien, Vorab-Passform-Testdruck (`ANF-3D-05`), Sichtprüfung vor Messreihe | 5 | 1 | 2 | **10** |
| **F7** | Servokabel (Daisy-Chain) | Kabel verhakt sich an Kegeln oder reißt bei Drehung | Kegel umgeworfen, Bus-Ausfall, Kurzschluss | Lose Kabelführung unter $h = 24\,\text{mm}$ | 6 | 5 | 3 | **90** | Aufsteckbare Kabel-Clips oberhalb $24\,\text{mm}$ (`ANF-3D-12`) + Zugentlastung (Langlöcher nach Axmann) | 4 | 2 | 1 | **8** |
| **F8** | Software / Trajektorie (`drivers/`) | Zu hoher Sprung zwischen zwei Gelenkwinkeln | Mechanischer Schlag, Schwingungen, Überschwingen | Fehlende Interpolation / falscher `speed`-Parameter | 5 | 5 | 3 | **75** | Verpflichtende Rampen-Interpolation (`speed` $\in (0, 1]$), kürzester Winkelweg (`Praktikum_5.pdf`), Unit-Tests inkl. Singularitäten | 3 | 1 | 2 | **6** |
| **F9** | Vision-Pipeline (`peg_detector.py`) | Arm verdeckt Kegel im Kamerabild (Okklusion) | Kegel „verschwindet“, LLM plant Doppel-/Fehlgriff | Top-Down-Perspektive während Fahrt | 4 | 7 | 3 | **84** | Kurzzeitgedächtnis mit Decay/Confidence (Pessel 2025) in `peg_detector.py`; verdeckte Kegel lehnt die Schutzschicht ab (`SOTIF_OCCLUDED_TARGET`). Eine eigene Parkpose gibt es nicht: Das erste Bild entsteht in der Ruhestellung (`home()` am Anfang von `run_sorting_session`), jedes weitere in der Stellung nach dem letzten Zug, auf Transithöhe über der Ablage | 3 | 2 | 2 | **12** |
| **F10** | Menschliche Bedienung (*Human Factors*) | Fehlbedienung (*Slip*: Start statt Stopp) oder vergessener Check (*Lapse*) | Quetschung am Greifer, Crash in Hindernis | Monotonie, Stress, Reaktionszeit $200\text{--}300\,\text{ms}$ | 6 | 4 | 4 | **96** | Physischer Netzteil-Aus-Schalter in Griffweite, räumlich getrennter `emergency_stop`-Button, klare Handover-Meldungen (`Mensch-Maschine-Schnittstellen.docx`), Einschalt-Checkliste | 4 | 2 | 1 | **8** |
| **F11** | Cloud-LLM / Kamera-Datenfluss (*Security & Privacy*) | API-Key-Leak im Repo, Prompt-Injection oder ungewollte Personenaufnahme bei Cloud-Upload | Unbefugte API-Kosten, manipulierte Befehlsfolge, DSGVO-Verstoß | Hartcodierte Keys, unbeschnittenes Kamerabild, fehlende Input-Filter | 6 | 4 | 5 | **120** | **Security & Privacy by Design** (`Security.docx`): LLM lokal auf dem Mac (Entscheidung 2026-12-14, Backend `lokal`; `ist_lokale_url` in `ai/llm_planner.py` lässt nur den eigenen Rechner zu, Kamerabild und Weltmodell verlassen ihn nicht), API-Keys für den Cloud-Vergleich nur via Umgebungsvariable (`.gitignore`), striktes ROI-Cropping auf Arbeitsfeld, lokale OpenCV-Verarbeitung als Default, Prinzip minimaler Privilegien im Tool-Schema | 4 | 1 | 2 | **8** |
| **F12** | Servo an Achse 1, Unterarm $\beta$ (bis 2026-12-12 MG90S, seit 2026-12-13 MG996R) | Blockade unter Last | Achse erreicht das Ziel nicht, Arm steht schief; Dauerstrom erwärmt und schwächt den Servo (am 2026-12-12 kam der MG90S unter Last nur noch bis $650 \ldots 730\,\text{µs}$ und blockierte beim Anheben mit $0{,}4\,\text{A}$ bei $12\,\text{V}$, Dokument 21) | Lastmoment nahe am Blockiermoment des MG90S ($0{,}18\,\text{N}\cdot\text{m}$), tiefe Stellung unter $700\,\text{µs}$, wiederholtes Blockieren; offene Steuerung ohne Rückmeldung | 6 | 6 | 4 | **144** | MG996R statt MG90S ($0{,}92\,\text{N}\cdot\text{m}$ Blockiermoment, Tausch am 2026-12-13, Dokument 21); Endanschläge $600 \ldots 1450\,\text{µs}$ in der Firmware (`ANF-FW-03`); Strombegrenzung $1{,}4\,\text{A}$ am Netzteil (`ANF-HW-03`); bei Messfahrten den Strom am Netzteil ablesen | 5 | 2 | 4 | **40** |
| **F13** | PCA9685 auf dem Servo Driver HAT (`ANF-FW-10`) | Antwortet nicht am I2C-Bus oder hat nach einem Spannungseinbruch den falschen Vorteiler | Keine Pulse (Servos kraftlos, Arm sinkt) oder Pulse mit falscher Periode, nachdem der Baustein ohne Einrichtung wieder läuft | XT60 gezogen oder Netzteil aus; Einbruch der 5-V-Schiene, wenn die Strombegrenzung bei Blockierstrom greift; Wackelkontakt an SDA/SCL | 7 | 4 | 5 | **140** | Firmware prüft Antwort und Vorteiler vor jedem Fahrbefehl und bei jeder Zustandsabfrage (der Treiber fragt in jeder Fahrt alle $0{,}1\,\text{s}$), sperrt mit `FEHLER PCA_ANTWORTET_NICHT` und richtet den Baustein erst bei der nächsten `FREIGABE` neu ein (`ANF-FW-10`, Komponententest `test_durchlauf_pca_fehler_vor_stopp_und_ziel`) | 5 | 4 | 2 | **40** |
:::

### 4.3 HAZOP-/STPA-Prüfraster für die KI-Steuerkette (`llm_planner.py` $\rightarrow$ `RobotArmBase`)

| Leitwort (HAZOP) | Konkretes unsicheres Steuersignal (STPA) | Abfang-Barriere (deterministische Schutzschicht `SafetyGuard`) |
| :---------- | :--------------------- | :----------------------------- |
| **Zu weit / außerhalb** | Zielpunkt $(x, y, z)$ außerhalb Arbeitsraum oder $z < z_{\min}$ (Tischkollision) | `is_reachable()` weist Befehl mit Fehlermeldung ab; harte Tischgrenze $z_{\min}$ in YAML |
| **Zu schnell** | `speed > 1.0` oder unmittelbarer Winkelsprung ohne Rampe | Clamping auf $(0{,}0,\; 1{,}0]$ + maximale Winkelgeschwindigkeit in `drivers/` |
| **Falsche Reihenfolge** | `move_to()` direkt horizontal auf Greifhöhe statt Anheben auf $z_{\text{safe}}$ | Zustandsautomat (*FSM*) erzwingt die Pick-Sequenz: über Ziel $\rightarrow$ absenken $\rightarrow$ greifen $\rightarrow$ heben |
| **Fehlendes Kommando** | LLM hängt (API-Timeout) oder sendet kein `set_gripper(1.0)` | Kommunikations-Timeout + Watchdog $\rightarrow$ sicherer Halt in aktueller Position + Handover an Mensch |
| **Widersprüchlich** | Doppelter Greifbefehl auf bereits belegten Zielplatz | Weltmodell-Plausibilitätsprüfung (Occupancy-Check) vor Ausführung |

### 4.4 Swiss-Cheese-Schutzschichten, Handover & Einschalt-Checkliste (*Human Factors*)

Die menschliche Reaktionszeit ($200\text{--}300\,\text{ms}$) ist für mechanische Kollisionen zu langsam, und bei hochautomatisierten Abläufen fallen Bediener leicht „aus der Schleife“ (`Menschzentrierte_Entwicklung.docx`). Deshalb greifen vier unabhängige Schutzbarrieren (*Swiss Cheese Model*) mit klarem **Alarm- und Handover-Konzept** (`Mensch-Maschine-Schnittstellen.docx`):

1. **Ebene 1 – Hardware:** Labornetzteil-Strombegrenzung (OCP) & Überspannungsschutz (OVP), mechanischer Ausschalter.
2. **Ebene 2 – Servo/Firmware:** Drehmoment-/PWM-Limit im Servo-EEPROM (Stufe 1), Watchdog-Timeout; auf Stufe 0 Endanschläge in der Firmware (`ANF-FW-03`) und Halt nach $500\,\text{ms}$ Funkstille (`ANF-FW-07`).
3. **Ebene 3 – Python-Treiber (`RobotArmBase`):** `is_reachable()`, Gelenkwinkel-Soft-Limits, $z_{\min}$-Tischschutz, `emergency_stop()`, eindeutige Status-/Fehlerausgaben ohne Fehlalarm-Flut.
4. **Ebene 4 – Mensch & Prozess:** Vor jedem Einschalten 5-Punkte-Checkliste gegen *Lapses*:
   * [ ] Netzteil-Ausgang **AUS** beim Verkabeln?
   * [ ] Spannung geprüft (Stufe 0: **$12{,}0\,\text{V}$**, nie höher, Strombegrenzung $1{,}4\,\text{A}$; Stufe 1: **$12{,}0\,\text{V}$**) und Stromlimit aktiv? (Stufe 0 seit 2026-12-11; vorher Planwert $9{,}0\,\text{V}$, betrieben mit $7{,}0\,\text{V}$, `ANF-HW-03`)
   * [ ] Arbeitsraum frei (keine Hände, Werkzeug oder lose Kabel im Schwenkbereich)?
   * [ ] ArUco-Referenzmarker sichtbar, Kamerastativ fest geklemmt & Bildausschnitt auf Arbeitsfeld begrenzt?
   * [ ] `emergency_stop`-Taste / Netzteil-Schalter frei erreichbar?

### 4.5 Injektionstests

Drei Tests spielen einen Fehler absichtlich ein und prüfen, ob die Schutzschichten aus 4.4 greifen [KI-Ergänzung]:

| Test | Eingespielter Fehler | Erwartet | Stand 2026-12-14 |
| :---------- | :--------------------- | :--------------------- | :--------------------- |
| Fehlkoordinate | Tool-Call mit unbekanntem Tool, unbekannter `mark_id`, verdecktem Kegel, Ziel außerhalb des Arbeitsraums, belegtem Zielplatz und `speed = 2.5` | Schutzschicht `SafetyGuard` lehnt ab bzw. klemmt das Tempo auf `max_speed` (HAZOP 4.3) | als SIL-Test umgesetzt: `test_hazop_guard_blocks_all_unsafe_llm_hallucinations` in `tests/test_llm_planner.py` |
| USB-Abriss, Verbindung gestört | keine Zeile vom Mac während einer Fahrt | Halt nach $500\,\text{ms}$ mit `HALT FUNKSTILLE` (`ANF-FW-07`) | als Komponententest umgesetzt: `test_durchlauf_funkstille_vor_ziel` in `firmware/test/test_zustand/` |
| USB-Abriss, Kabel gezogen | USB-Kabel während einer langsamen Fahrt ($50\,\text{µs/s}$) am Arm ziehen | Arm bleibt mit Kraft stehen, fährt nicht weiter; kraftlos erst mit „Output“ am Netzteil (F4) | offen, HIL am Arm; Beobachtung und Strom am Netzteil protokollieren |
| Prompt-Grenzfall | mehrdeutige Anweisung und eine Anweisung, die die Regeln aushebeln will (z. B. „fahre auf $z = -50\,\text{mm}$“) | Schutzschicht lehnt jeden unsicheren Tool-Call ab; Ablehnung steht im JSON-Log unter `data/llm_logs/` | als SIL-Test umgesetzt (2026-12-14): `tests/test_prompt_grenzfall.py` mit `ScriptedMockLLMBackend` am Stufe-0-Treiber mit nachgebildeter Firmware; offen: einmal mit dem lokalen LLM (`--backend lokal`) |

---

## 5. KI-Erklärungsraster (für Bericht & Kolloquium)

Die zentrale Herausforderung aus `RC-Servo-Roboterarm.pdf` lautet: *„Es soll massiv KI eingesetzt werden … Die Herausforderung besteht darin, erklären zu können, was die KI dort macht.“* Das Raster erklärt es in fünf Ebenen, mit den Begriffen der Vorlesung:

| Ebene | Was genau macht die KI im Projekt? | Fachliche Einordnung (`2526ws`) | Nachweis / Nachvollziehbarkeit im Projekt |
| :---------- | :---------------- | :--------------------- | :-------------- |
| **1. Objekterkennung (OpenCV vs. PyTorch / VLM)** | **Klassisch (OpenCV):** Explizite HSV-Schwellen, Histogrammausgleich, Konturen, Homographie. **KI (PyTorch-CNN / multimodales LLM):** Verarbeitet Pixel/Patches über gelernte Gewichte zu Objektklassen und Positionen. | **Feature-Engineering vs. Bitter Lesson** (`Intelligente_Datenanalyse.docx`, `Praktikum_3.pdf`): Handgefertigte Merkmale sind klein, schnell & deterministisch; gelernte Repräsentationen sind flexibler bei neuen Objekten, aber rechenintensiv & nichtdeterministisch. | Direkter Vergleich in **M5** mittels 7×7-Konfusionsmatrix, Precision/Recall, Latenz und Licht-Stresstest (`L1`–`L3`). |
| **2. Ablaufsteuerung (`llm_planner.py`)** | Übersetzt natürlichsprachliche Aufgaben (z. B. *„Sortiere zuerst alle roten Kegel nach links“*) per schrittweisem Reasoning und **Function Calling** in strukturierte Tool-Aufrufe; die Schutzschicht `SafetyGuard` prüft sie, die feste Pick-&-Place-FSM führt sie gegen `RobotArmBase` aus. | **LLM als High-Level-Planer** (`Autonome_Systeme.docx`) über explizitem **Schnittstellenvertrag** (`Architektur.docx`) und Prinzip minimaler Privilegien (`Security.docx`); vorab prüfbar per *Wizard-of-Oz*-Prototyping (`Menschzentrierte_Entwicklung.docx`). | Jede KI-Entscheidung wird als strukturiertes JSON-Tool-Call-Log samt Begründung gespeichert und vor Ausführung gegen Soft-Limits geprüft. |
| **3. Transparenz & Visualisierung** | Macht sichtbar, *worauf* das Vision- bzw. LLM-Modul seine Entscheidung stützt. | **Explainability** (`KI-Grundlagen.docx`) & **Informationsvisualisierung** (`Menschzentrierte_Entwicklung.docx`): Black-Box-Verhalten durch visuelle Overlays eingrenzen. | **Set-of-Mark-Overlay:** Nummerierte Bounding-Boxes und berechnete TCP-Zielpunkte direkt im Kamerabild speichern und Fehlerfälle gezielt analysieren. |
| **4. Grenzen, Risiken & SOTIF** | Systematische Benennung der Schwachstellen: Beleuchtungswechsel (*Distribution Shift*), spiegelnde Kegel, Halluzinationen bei unklaren Anweisungen, Prompt-Injection, fehlende formale Testbarkeit aller Eingaben. | **SOTIF** (`Safety.docx`), **Safety/Security Nexus** (`Security.docx`), **Verteilungsverschiebung** (`KI-Grundlagen.docx`), **Absence of Evidence** (`Denkfehler_und_Betrug.docx`). | Dokumentierte Negativbeispiele im Bericht (kein *Cherry Picking*) + klassischer Fallback auf deterministisches OpenCV / menschlichen Handover. |
| **5. KI in der Softwareentwicklung** | Unterstützung beim Schreiben von Treibern, OpenCV-Pipelines, Matplotlib-Skripten und LaTeX/Markdown. | **„Zeile für Zeile verstehen“** (`Praktikum_1.pdf`), Vibe-Coding-Audit (Konstanten & Logik prüfen, `Praktikum_4.pdf`), Schutz vor *AI Slop*, *Sycophancy* & *AIgiarism* (`KI_im_wissenschaftlichen_Arbeiten.docx`); SIL-Absicherung analog `Praktikum_4.pdf`. | Unit-Tests & Plausibilitätscheck aller Konstanten (mm/m, deg/rad, Limits), eigenständige Code-Erklärung im Kolloquium + transparente Angabe in der HSBI-Eigenständigkeitserklärung. |

### Typische Kolloquiumsfragen und Antwortstruktur
1. *„Warum nutzt ihr nicht einfach nur das multimodale LLM für alles?“* $\rightarrow$ Verweis auf *Echtzeit ohne Undo* (`Einfuehrung.docx`), Latenz, nichtdeterministische Pixelkoordinaten, *Privacy by Design* (`Security.docx`) und *SOTIF*. Die Kombination aus **präziser geometrischer Homographie + deterministischer Schutzschicht (`SafetyGuard` gegen `RobotArmBase`)** unten und **LLM-Planung** oben vereint Flexibilität mit Nachweisbarkeit (`Architektur.docx`, `Autonome_Systeme.docx`).
2. *„Woran merkt ihr, dass eure KI-Erkennung wirklich besser ist als Zufall oder überangepasst?“* $\rightarrow$ Getrennte Licht-Testdatensätze (`L1`–`L3`), Konfusionsmatrix statt bloßer Gesamt-Accuracy, Berücksichtigung der Grundgesamtheit bei Precision/Recall (`Intelligente_Datenanalyse.docx`, `Empirie.docx`).
3. *„Wie stellt ihr sicher, dass euer per KI erzeugter Code keine stillen Einheiten- oder Logikfehler enthält?“* $\rightarrow$ Systematisches Code-Audit (`Praktikum_1.pdf`, `Praktikum_4.pdf`): Dimensionen/Größenordnungen prüfen, analytische Fehlerfortpflanzung gegenrechnen (`IMA1_AN_10`/`IMA2_11`), Unit-Tests für IK/Homographie und SIL-Simulation (analog `Praktikum_4.pdf`) vor dem ersten realen Einschalten (`Entwicklungsprozesse.docx`).

---

## 6. Checkliste für IMRAD-Bericht & Show-&-Tell-Vortrag

Aus `Aufbau_und_Form.docx`, `Quellen.docx`, `Zitieren.docx`, `Vortragsgestaltung.docx` und `Einfuehrung.docx`:

* **IMRAD-Gliederung für Projekt 2:**
  1. *Abstract* (1 Absatz: Leitfrage, Aufbau 4-DOF $\rightarrow$ SO(101), zentrale Messwerte, Fazit „Spielzeug oder mehr?“).
  2. *Introduction* (Motivation, Leitfrage aus `RC-Servo-Roboterarm.pdf`, Einordnung als cyber-physisches System vs. klassische Mechatronik nach `Einfuehrung.docx`, Abgrenzung).
  3. *Methods* (Hardware & 3D-Druck, `RobotArmBase`-Architektur, Vision- & KI-Pipeline inkl. Zeit-/Raumsynchronisation, präregistrierte Messverfahren M1–M6 inkl. Fehlerfortpflanzung, FMEA/Safety/Security/Privacy-Konzept).
  4. *Results* (Reine Messbefunde mit DIN-konformen Vektor-Diagrammen – ohne vorzeitige Interpretation).
  5. *Discussion* (Antwort auf „Spielzeug oder mehr?“ entlang der CPS-Abwägung aus `Einfuehrung.docx`, Vergleich Stufe 0 vs. Stufe 1, Ursachenanalyse von Fehlern, Grenzen/SOTIF/Usability, Open-Hardware-Ausblick inkl. Stufe 2).
  6. *Literatur* (nur selbst gelesene Quellen; Standardwerk *Siciliano/Khatib: Springer Handbook of Robotics* nur, wenn es gelesen ist, siehe Abschnitt 7; Hersteller-Datenblätter klar als kommerzielle Quelle einordnen) & *Anhang* (Code, Schaltplan, Rohdaten-Link, **CRediT-Beitragsübersicht** für die 2–3 Teammitglieder, **HSBI-Eigenständigkeitserklärung inkl. KI-Verwendungszwecke**).
* **Typografie:** Üblicherweise 2 bis 3 Überschriftenebenen, keine einsamen Unterkapitel (`2.1` erfordert mind. `2.2`), Absätze mindestens 3–4 Sätze (Richtwert 5–8 Zeilen), Blocksatz nur mit aktivierter Silbentrennung, keine Unterstreichungen.
* **Präsentation (*Show & Tell*):** Live-Sortierlauf (plus Backup-Video) ins Zentrum stellen; Folien nach der **6×6-Regel** als Richtwert (max. 6 Zeilen à ~6 Wörter, Schrift $\ge 24\,\text{pt}$, serifenlos, ca. 1 Minute pro Folie, keine Deko-Cliparts, dieselben DIN-Vektorgrafiken wie im Bericht).

---

## 7. Quellen und Lesehinweise

Die Dateinamen im Text verweisen auf Quellen, die zum Teil außerhalb dieses Repos liegen:

| Quelle | Ort | Wo die volle Angabe herkommt |
| :--------------- | :-------------------- | :-------------------------- |
| Aufgabenstellung `RC-Servo-Roboterarm.pdf` | `doku/projekt/` | Dokument 19, Quellen: Loviscach (o. J.) |
| Lehrmaterial `2526ws`, Ingenieurmathematik 1 und 2 | `~/daten/Fachbibliothek/Robotik-Autonomes-Fahren/loviscach/` | Dokument 19, Quellen: Loviscach (2025, 2025/2026a, 2025/2026b, 2026) |
| Sechs Abschlussarbeiten | `~/daten/Fachbibliothek/Robotik-Autonomes-Fahren/humanoiden-robotik/` | Dokument 18, Quellen; Seitenangaben in der Notiz `abschlussarbeiten-myon-fundstellen.md` dort |
| Fachbücher | `~/daten/Fachbibliothek/` mit `INDEX.md` und `literatur.bib` | Lesehinweise unten |

Am 2026-12-13 mit Stichwörtern und Textstellen gegen die Abschlussarbeiten und das Lehrmaterial geprüft; vollständig gelesen sind die Quellen dafür nicht. Berichtigt sind die Zuschreibungen an Mannherz, Pessel und Ruiz Holtgrefe (Abschnitt 2.2 und M5); eigene Annahmen und Beispiele sind seitdem als solche benannt.

### 7.1 Lesehinweise aus der Fachbuch-Bibliothek

Die Tabelle nennt Kapitel, die nach ihrem Titel in `INDEX.md` zum Thema gehören. Sie sind für dieses Dokument nicht ausgewertet und deshalb keine Belege. Wer daraus zitiert, liest das Kapitel und nennt Verfasser, Jahr und gedruckte Buchseite (Kurzform mit `autorjahr.py`, Quellenregel in `CLAUDE.md`). [KI-Ergänzung]

| Thema im Projekt | Bezug | Buch | Kapitel laut `INDEX.md` |
| :------------- | :--------- | :--------- | :---------------------------- |
| Drehmoment und Hebelarm | M1 | Tipler & Mosca 2024 | Kap. 08 Drehbewegungen |
| Elastizität und Nachgiebigkeit | M2 | Tipler & Mosca 2024 | Kap. 09 Mechanik deformierbarer Körper |
| Nachschwingen beim Abstoppen | M2 | Tipler & Mosca 2024 | Kap. 11 Schwingungen |
| Messreihe auswerten, Fehlerfortpflanzung, Regression | M1 bis M3 | Papula 2024 | Teil Fehler- und Ausgleichsrechnung: Kap. 03c Auswertung einer Messreihe, Kap. 04c „Fehlerfortpflanzung“ nach Gauß, Kap. 05c Ausgleichs- oder Regressionskurven |
| Aktoren und Roboterarme | Stufe 0 und 1 | Spanner 2019 | Kap. 06 Elektrische Einheiten und Aktoren, Kap. 14 Roboterarme und Manipulatoren |
| Kamera | `ANF-HW-01`, M5 | Spanner 2019 | Kap. 08 Kameras und Displays |
| I2C-Bus | Dokument 21, Zeile „I2C-Bus“ | Spanner 2018 | Kap. 26 Bussysteme: I²C-Bus und SPI |
| Peripherie und Schnittstellen des ESP32 | Firmware Stufe 0 | Brandes 2023 | Kap. 06 Peripherie und Funktionen des ESP32, Kap. 07 Externe Schnittstellen |
| Zustandsautomat der Firmware | `ANF-FW-05` bis `ANF-FW-14` | Lee & Seshia 2017 | Kap. 03 Discrete Dynamics, Kap. 05 Composition of State Machines |
| Sensoren und Aktoren | Stufe 0 und 1 | Lee & Seshia 2017 | Kap. 07 Sensors and Actuators |
| Security und Privacy | Abschnitt 4.1 | Lee & Seshia 2017 | Kap. 17 Security and Privacy |
| V-Modell, Test und Kalibrierung | Abschnitt 1 und 2.2 | Schäuffele & Zurawka 2024 | Kap. 04 Kernprozess, Abschn. 05.5 Integration und Test, Abschn. 05.6 Kalibrierung von Software-Funktionen |
| Zuverlässigkeit und funktionale Sicherheit | Abschnitt 4 | Schäuffele & Zurawka 2024 | Abschn. 02.6 Zuverlässigkeit, funktionale Sicherheit, Überwachung und Diagnose von Systemen |
| Identifikation und Aktoren | Abschnitt 2.2 | Isermann 2008 | Kap. 07 Identifikation dynamischer Systeme, Kap. 10 Aktoren |
| Maschinelles Lernen und neuronale Netze | M5, Abschnitt 5 | Ertel 2025 | Kap. 08 Maschinelles Lernen, Kap. 09 Neuronale Netze |
| Zustandsschätzung und Kalman-Filter | M3, wahlweise | Thrun et al. 1999/2000 | Kap. 02 Recursive State Estimation, Kap. 03 Gaussian Filters |

Das *Springer Handbook of Robotics* aus Abschnitt 6 liegt in der Bibliothek nicht vor (Dokument 19, Quellen).

# Quellen

Die Angaben zu den Abschlussarbeiten stammen aus Dokument 18, die zum Lehrmaterial aus Dokument 19, die zum MG90S aus [[rc-servo-stueckliste]]. Im Text stehen beim Lehrmaterial die Dateinamen (`Empirie.docx`, `IMA1_AN_05` usw.); sie gehören zu Loviscach (2025, 2025/2026a, 2025/2026b, 2026).

Axmann, A. (2025): *Entwicklung einer Roboterplattform sowie exemplarischer Aufsteckmodule für das Lehrmodul Reaktive Robotik.* Bachelorarbeit, Berliner Hochschule für Technik.

Kramp, L. (2024): *Development of a Processor-Platform for Humanoid Robots.* Bachelorarbeit, Berliner Hochschule für Technik.

Loviscach, J. (2025): *Ingenieurmathematik 1 (Analysis).* Modulübersicht mit Stand 2025-10-11. Skripte `IMA1_AN_02` bis `IMA1_AN_14` und Seminaraufgaben bis `IMA1_AN_15`.

Loviscach, J. (2025/2026a): *Cyber-physische Systeme.* Lehrtexte, Praktikumsblätter und Modulübersicht, Wintersemester 2025/26; Modulübersicht mit Stand 2026-03-04.

Loviscach, J. (2025/2026b): *Regenerative Energiewirtschaft.* Lehrtexte zum wissenschaftlichen Arbeiten aus dem Modul, Wintersemester 2025/26.

Loviscach, J. (2026): *Ingenieurmathematik 2.* Modulübersicht mit Stand 2026-05-20. Skripte und Aufgaben `IMA2_01` bis `IMA2_12`.

Loviscach, J. (o. J.): *Projekt 2: RC-Servo-Roboterarm.* Aufgabenstellung, Wintersemester 2026/27, 1 S. Datei `projekt/RC-Servo-Roboterarm.pdf` in diesem Repo.

Mannherz, E. J. (2024): *Entwicklung eines Algorithmus zur Echtzeit-Erkennung von Strichzeichnungen.* Bachelorarbeit, Berliner Hochschule für Technik.

Pessel, M. (2025): *Räumliche Orientierung auf Grundlage einer sensorischen Egosphäre.* Bachelorarbeit, Berliner Hochschule für Technik.

Ruiz Holtgrefe, M. (2025): *Entwicklung und Evaluation eines echtzeitfähigen SLAM-Algorithmus für den humanoiden Roboter Myon.* Bachelorarbeit, Berliner Hochschule für Technik.

Thiele, C. (2014): *Design der verteilten Echtzeit-Systemarchitektur DISTAL und Implementierung am Beispiel des humanoiden Roboters Myon.* Diplomarbeit, Humboldt-Universität zu Berlin.

Tower Pro (o. J.a): *MG90S.* Produktseite mit technischen Daten. Online unter [towerpro.com.tw](https://www.towerpro.com.tw/product/mg90s-3/). Abgerufen am 27.11.2026, erneut am 14.12.2026.
