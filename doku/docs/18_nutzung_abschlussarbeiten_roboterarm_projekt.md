---
title: "Auswertung von sechs Robotik-Abschlussarbeiten für die modulare Roboterarm-Plattform (4-DOF → SO(101))"
frage_nr: 18
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Literatur- & Konzeptübertragung"
frage: "Was kann ich aus den Abschlussarbeiten für mein Projekt nutzen?"
anhaenge:
  - "2014-Thiele-Diplomarbeit.pdf"
  - "2024-Kramp-Bachelorarbeit.pdf"
  - "2024-Mannherz-Bachelorarbeit.pdf"
  - "2024-Pessel-Bachelorarbeit.pdf"
  - "2025-Holfgrefe-Bachelorarbeit.pdf"
  - "2025-Axmann-Bachelorarbeit.pdf"
  - "17_anforderungsspezifikation_modulare_roboterarm_plattform.md"
tags:
  - roboterarm
  - so101
  - literaturanalyse
  - bus-servos
  - computer-vision
  - 3d-druck
  - kalibrierung
  - evaluation
---

# Auswertung von sechs Robotik-Abschlussarbeiten für die modulare Roboterarm-Plattform (4-DOF → SO(101))

> **Frage:** Was kann ich aus den Abschlussarbeiten für mein Projekt nutzen?

> [!note] Stand 13.12.2026
>
> Viele der Übertragungen unten sind inzwischen umgesetzt: Block-Read, Peephole-Temperatur reihum und Drehmomentlimit vor Torque Enable in `drivers/so101_follower.py`; zeitlicher Tiefpass, CLAHE, gewichteter Schwerpunkt und Kurzzeitgedächtnis in `vision/peg_detector.py`; Mock-Treiber (`MockRobotArm`) und simulierte Transporte für Tests ohne Hardware. Die Kinematik der Stufe 0 ist gemessen (`drivers/kinematik_4dof.py`, Dokument 21).

Die sechs vorgelegten Abschlussarbeiten stammen aus dem Forschungslabor Neurorobotik (Myon / HU Berlin bzw. BHT Berlin). Sie behandeln andere Roboter (humanoide Lauf- und Fahrroboter, analoge mobile Lehrplattformen), enthalten aber übertragbare Konzepte für die **Treiberarchitektur** (`drivers/`), die **OpenCV-Objekterkennung** (`vision/`), die **3D-Druck-Konstruktion auf dem Anycubic Mega S** (`ANF-3D`) sowie die **Kalibrierung und Evaluation** (`experiments/`, `ANF-QA`).

## Überblick nach Relevanz für das Projekt

| Abschlussarbeit | Relevanz | Wichtigster Nutzen für das Projekt |
| :------------ | :---------- | :-------------------------------------- |
| **Kramp (2024)** – *Processor-Platform (AB6D)* | **Sehr hoch** (Stufe 1 & 2) | Optimierung serieller Halbduplex-Bus-Servos, Timing-Benchmarks, sichere Initialisierungsreihenfolge (`drivers/so101_follower.py`) |
| **Axmann (2025)** – *Plattform Reaktive Robotik* | **Sehr hoch** (Mechanik & Doku) | FDM-Konstruktionsdetails für kompakte Druckbetten, Magnet-Rast-Halterungen, eFuse-Schutz, Stück-/Gewichtslisten (`ANF-3D`, `ANF-HW`) |
| **Ruiz Holtgrefe (2025)** – *Echtzeit-SLAM (SeqSLAM)* | **Hoch** (Vision & QA) | Beleuchtungsrobuste Vorverarbeitung (Histogrammausgleich), Ground-Truth-Evaluation, Priorität mechanischer Kalibrierung (`vision/`, `experiments/`) |
| **Mannherz (2024)** – *Strichzeichnungen* | **Mittel–Hoch** (Vision) | Zeitliche Tiefpassfilterung gegen Kamerarauschen, Trennung über seltene Farben, Linienerkennung auf kariertem Untergrund (`vision/peg_detector.py`) |
| **Pessel (2025)** – *Sensorische Egosphäre* | **Mittel** (Vision & Tracking) | Gewichtete Schwerpunktberechnung gegen Kantenflackern, Kurzzeitgedächtnis (Decay/Confidence) gegen Verdeckung (`vision/peg_detector.py`) |
| **Thiele (2014)** – *Systemarchitektur DISTAL* | **Mittel** (Architektur) | Peephole-Telemetrie, USB-Latenzgrenzen ($1\,\text{ms}$-Zeitscheiben), galvanische Trennung, Plugin-Entkopplung (`drivers/base.py`, `ANF-HW-11`) |

---

## 1. Bus-Servo-Treiber & Software-Architektur (`drivers/`)

Für den Übergang auf die ST3215-Servos von Feetech/Waveshare für $12\,\text{V}$ (Stufe 1) sowie die optionale Leader-Follower-Teleoperation (Stufe 2) lassen sich Protokoll- und Architekturmuster aus den Arbeiten übernehmen:

* **Block-Reads & reduzierter Antwort-Overhead (Kramp 2024):**
  Für Halbduplex-Bus-Servos (Dynamixel XL330, Protokoll 2.0 bei $4\,\text{Mbaud}$) senkt Kramp den Bus-Overhead mit zwei Maßnahmen:
  1. Zusammenfassen zusammenhängender Telemetrie-Register (Strom, Geschwindigkeit, Position, Temperatur) in einen einzelnen Lesezyklus (u. a. per *Indirect Addressing*), wodurch ein kompletter Schreib-Lese-Zyklus auf $50\,\text{Byte} = 500\,\text{Bit}$ sinkt (10 Bit je Byte mit Start- und Stoppbit, so bei Kramp):
     $$t_{\text{transfer}} = \frac{500\,\text{Bit}}{4\cdot 10^6\,\text{Bit/s}} = 125\,\mu\text{s}$$
     *(real gemessen über 100 000 Zyklen inkl. Verarbeitung: $218\text{--}284\,\mu\text{s}$; der Höchstwert $284\,\mu\text{s}$ trat zehnmal auf).*
  2. Abschalten von Status-Antworten bei reinen Schreibbefehlen (*Status Return Level* $= 1$), sodass nur noch Lese- und Ping-Befehle eine Antwort erzeugen.

  **Übertragung:** Damit Stufe 2 hohe Regelfrequenzen erreicht, sollte `drivers/so101_follower.py` Ist-Winkel, Geschwindigkeit und Last mit einem Block-Read abfragen und unnötige Quittungen auf Schreibbefehle einsparen.

* **Peephole-Verfahren für langsame Telemetrie (Thiele 2014):**
  In der DISTAL-Architektur werden zeitkritische Daten in jedem Takt ($100\,\text{Hz}$) übertragen, während langsam veränderliche Größen (Motortemperatur, Versorgungsspannung, Uptime, Firmware-Version) über ein gemeinsames $16\,\text{Bit}$-*Peephole*-Feld im Round-Robin-Verfahren verteilt werden (z. B. $4\,\text{Index-Bits}$ und $12\,\text{Daten-Bits}$ für $2^4 = 16$ Werte, Aktualisierung alle $160\,\text{ms} \approx 6{,}25\,\text{Hz}$).

  **Übertragung:** Für `ArmState` in `drivers/base.py` genügt es, `joint_angles_deg` und `joint_loads` in jedem Zyklus abzufragen, während `temperatures_c` nur periodisch (z. B. mit $1\,\text{Hz}$ bzw. reihum pro Servo-ID) aktualisiert wird.

* **Sichere Initialisierungsreihenfolge & Schutzlimits (Kramp 2024):**
  Kramp konfiguriert zuerst Baudrate, Betriebsmodus und ein Schutzlimit (PWM-/Drehmomentgrenze), bevor *Torque Enable* gesetzt wird – unter anderem, weil EEPROM-Register bei aktiviertem Drehmoment gesperrt sind.

  **Übertragung:** Dieselbe Reihenfolge passt für `connect()` in `so101_follower.py`; so greifen die Greifer-Lastgrenze (`so101_follower.yaml`) und die Sicherheitsanforderung `ANF-SW-06`.

* **USB-Latenzgrenzen & hardwarefreie Test-Plugins (Thiele 2014):**
  Thiele dokumentiert, dass eine PC-Steuerung über USB-Seriell-Adapter (*Transparent Mode*) wegen der $1\,\text{ms}$-USB-Zeitscheiben nicht zuverlässig genug ist, um die sensomotorische Schleife eines vollständigen Roboters über den PC zu fahren; für ein einzelnes Körperteil reicht sie. Zudem entkoppelt sein *BrainDesigner* die Steuerlogik über ein `PlayerHandler`-Interface, sodass neben echten Robotern auch ein `FileInOut`-Plugin angebunden werden kann.

  **Übertragung:** Mit einem schlanken Mock- oder Log-Treiber gegen `RobotArmBase` lassen sich `experiments/workspace_heatmap.py` und `ai/llm_planner.py` ohne angeschlossene Hardware reproduzierbar testen.

---

## 2. Computer Vision & Beleuchtungsrobustheit (`vision/`)

Die Top-Down-Kamera (Logitech C270 HD) muss $24 \times 12\,\text{mm}$ große Holzspielkegel in 6 Farben zuverlässig auf einem DIN-A3-Millimeterblock erkennen (`ANF-HW-01`, `ANF-HW-02`). Dafür liefern drei Arbeiten konkrete Bausteine:

* **Histogrammausgleich statt inverser Gammakorrektur (Ruiz Holtgrefe 2025):**
  Ruiz Holtgrefe vergleicht auf 8-Bit-Kamerabildern in Innenräumen unter wechselndem Tages- und Kunstlicht drei Vorverarbeitungen: *Histogrammausgleich (HA)*, *Patch Normalization (PN)* und *inverse Gammakorrektur (iGK)* mit $L_{\text{linear}} = L_{\text{sRGB}}^{1/0{,}45}$.
  * **Ergebnis:** Globaler Histogrammausgleich (CDF-Transformation $\hat{r} = \operatorname{round}\!\left(255 \sum_{j=0}^{r} \text{pmf}(j)\right)$) und Patch Normalization schneiden beide deutlich besser ab als die inverse Gammakorrektur; bei Sequenzlänge 10 sticht der Histogrammausgleich als beste Methode hervor. iGK erzeugt bei 8-Bit-Bildern Quantisierungsrauschen in dunklen Bereichen; PN verstärkt Rauschen auf homogenen Flächen (z. B. weiße Wände).
  * **Übertragung:** Für `vision/peg_detector.py` empfiehlt sich eine Kontrast-/Helligkeitsnormalisierung (z. B. Histogrammausgleich / CLAHE auf dem V-Kanal in HSV bzw. Y-Kanal in YUV) statt starrer globaler HSV-Schwellwerte.

* **Zeitliches Tiefpassfilter & karierter Untergrund (Mannherz 2024):**
  Mannherz filtert das eingehende Bild mit einem zeitlichen Tiefpassfilter, um das Sensorrauschen der Kamera zu mindern. Trotzdem schwankt die Erkennung bei unbewegtem Bild in einem wiederkehrenden Muster; als Quelle vermutet er das Flackern künstlicher Lichtquellen. Vordergrund und Hintergrund trennt er über die Farbhäufigkeit (seltene Farben $=$ relevante Objekte); morphologische Operationen isolieren bei ihm Kanten und Orientierungen. Auf kariertem Papier blieb das Gitter nach der Vorverarbeitung klar sichtbar, die Linien wurden meist trotzdem erkannt; ein Fall ließ sich durch Verschieben des Bildausschnitts lösen.
  * **Übertragung (eigene, nicht aus der Arbeit):** Eine Frame-Mittelung vor der Greifkoordinaten-Berechnung und morphologisches Öffnen gegen die dünnen Linien des DIN-A3-Millimeterblocks sind gängige Bildverarbeitung. Ob sie am eigenen Aufbau wirken, zeigt erst M5.

* **Gewichteter Schwerpunkt (*Center of Mass*, Pessel 2025):**
  Um das Positionsrauschen durch flackernde Randpixel zu reduzieren, ersetzt Pessel die ungewichtete Mittelung durch einen gewichteten Schwerpunkt:
  $$\vec{r}_m = \frac{1}{M} \sum_{i} m_i \cdot \vec{r}_i$$
  * **Übertragung:** In OpenCV liefern intensitäts- bzw. maskengewichtete Bildmomente (kombiniert mit zeitlicher Mittelung über 3–5 Frames) präzisere $(x, y)$-Zielkoordinaten für die nur $12\,\text{mm}$ breiten Kegel.

* **Kurzzeitgedächtnis mit Decay & Confidence gegen Verdeckung (Pessel 2025):**
  Pessels sensorische Egosphäre (SES) verwaltet erkannte Objekte über einen *Decay*- und einen *Confidence*-Wert, sodass kurzzeitig verdeckte Objekte nicht sofort aus dem Weltmodell verschwinden.
  * **Übertragung:** Ein einfaches Objekt-Tracking mit Decay/Confidence in `peg_detector.py` verhindert, dass Kegel für `ai/llm_planner.py` „verschwinden“, wenn der Roboterarm während einer Bewegung kurzzeitig die Top-Down-Kamera verdeckt.

---

## 3. Mechanik, 3D-Druck & elektrische Absicherung (`ANF-3D`, `ANF-HW`)

Vor allem Axmann (2025) gibt Details für den FDM-Druck auf kleinen Druckbetten und für die elektrische Absicherung:

* **FDM-Konstruktionsdetails für den Anycubic Mega S (Axmann 2025):**
  Axmann konstruiert bewusst für ein kompaktes Druckbett von $180 \times 180\,\text{mm}$ – das passt auch für den vorhandenen **Anycubic Mega S** ($210 \times 210 \times 205\,\text{mm}$, `ANF-HW-04`, `ANF-3D-02`):
  * Supportstrukturen an Unterseiten vermeiden, indem Absätze/Abstufungen auf der Bauteiloberseite platziert werden.
  * Aussparungen für M2-Muttern auf der Rückseite vorsehen (Montage mit nur einem Schraubendreher).
  * Eingeschmolzene M2-Gewindeeinsätze für wiederkehrend demontierbare Teile und Langlöcher für Kabelbinder als Zugentlastung nutzen.
  * **Übertragung:** Anwendbar auf die Eigenkonstruktionen in `ANF-3D-10` (Kegel-Greiferbacken), `ANF-3D-11` (ArUco-Halterung) und `ANF-3D-12` (Kabel-Clips).

* **Werkzeuglos wechselbare Magnet-Rast-Halterungen (Axmann 2025):**
  Für wiederholbar ausgerichtete, werkzeuglos abnehmbare Sensoren kombiniert Axmann eine 3D-gedruckte Rastverzahnung ($12$ Positionen in $30^\circ$-Schritten) mit während des Druckvorgangs eingelegten Magneten (ohne Klebstoff, kaum Verschleiß).
  * **Übertragung:** Passendes Befestigungsprinzip für die **ArUco-Marker-Trägerplatte (`ANF-3D-11`)**, damit sie für die Messfahrten nach M3 (`workspace_heatmap.py`, auf Stufe 0 `kreisscheibe.py`) reproduzierbar spielfrei sitzt und im Sortierbetrieb schnell abgenommen werden kann.

* **Elektrische Absicherung & galvanische Trennung (Thiele 2014, Axmann 2025):**
  Thiele nutzt im USB-RS-485-Adapter (*Matchbox 2.0*) Optokoppler zur galvanischen Trennung zwischen PC und Roboterbus – ein Argument dafür, in `ANF-HW-11` eine galvanische Trennung zu verlangen; ob der dort genannte Adapter das leistet, ist offen. Axmann setzt zusätzlich eine eFuse (*TPS2640*) ein: für Verpolungsschutz, Unter-/Überspannungsschutz ($6{,}1\,\text{V}$ / $12{,}1\,\text{V}$), aktive Strombegrenzung ($I_{\text{OL}} = \frac{12}{R_{\text{ILIM}}}$) und In-Rush-Strombegrenzung ($I_{\text{INRUSH}} = C_{\text{OUT}} \cdot \frac{U_{\text{IN}}}{t_{\text{dVdT}}}$). Dazu kommen lokale Stützkondensatoren am Motortreiber.
  * **Übertragung:** Solange das Labornetzteil (`ANF-HW-03`) genutzt wird, übernimmt dieses die Strombegrenzung; bei einem späteren mobilen Betrieb des SO(101) an einem Standard-$12\,\text{V}$-Netzteil ist eine eFuse-Schutzschaltung mit lokalen Pufferkondensatoren sinnvoll.

---

## 4. Kalibrierung, Evaluation & Dokumentation (`ANF-QA`)

Für die wissenschaftliche Auswertung und den direkten Vergleich von Stufe 0 (4-DOF) und Stufe 1 (SO(101)) geben die Arbeiten methodische Vorlagen:

* **Mechanische Kalibrierung vor Software-Optimierung (Ruiz Holtgrefe 2025, Pessel 2025):**
  Ruiz Holtgrefe zeigt, dass der Wechsel von expliziter Euler-Integration auf Runge-Kutta 2. Ordnung (*Midpoint-Methode*) auf $92{,}1\,\text{m}$ Strecke lediglich $1{,}53\,\text{cm}$ Verbesserung bringt, während die exakte Nachmessung der mechanischen Konstanten (Radumfang um $\approx 0{,}5\,\text{cm}$ korrigiert) den Positionsfehler von $88{,}1\,\text{cm}$ auf $12{,}48\,\text{cm}$ senkt. Auch Pessel weist nach, dass geometrische Schätzfehler trotz sauberer Simulation im Praxistest zu Folgefehlern führen.
  * **Übertragung:** Die realen Armlängen, TCP-Offsets und die Parallaxenkorrektur in `config/waveshare_4dof.yaml` und `config/so101_follower.yaml` sollten am Arm genau nachgemessen werden (analog zum 3D-gedruckten Prüfstand mit Messschieber bei Axmann 2025).

* **Systematische Benchmarks & Licht-Testreihen (Kramp 2024, Ruiz Holtgrefe 2025, Mannherz 2024):**
  * **Kommunikationslatenz (Kramp):** Bus-Zykluszeiten über viele Durchläufe als Histogramm erfassen (inkl. Worst-Case-Ausreißer und Einschwingzeit direkt nach der Initialisierung).
  * **Vision-Evaluation (Ruiz Holtgrefe):** Datensätze explizit unter dokumentierten Lichtbedingungen (Tageszeit, Sonne, Kunstlicht) mit Toleranzfenster und Precision-Recall bewerten:
    $$\text{Precision} = \frac{\text{TP}}{\text{TP} + \text{FP}}, \qquad \text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}}$$
  * **Laufzeitmodellierung (Mannherz):** Rechenzeit in Abhängigkeit von der Objektanzahl per linearer Regression auswerten.

* **Kosten-, Gewichts- & Drehmoment-Dokumentation (Axmann 2025):**
  Axmanns transparente Tabellen für PLA-Verbrauch, Druckzeit, Stromkosten, Gesamtgewicht nach Ausbaustufe sowie die einfache statische Drehmoment-Überschlagsrechnung bieten eine direkte Vorlage für die Kosten- und Gewichtsbilanz in M6 (Dokument 20), für `AK-03` und für die Kraftmessungen mit dem $2\,\text{N}$-Kraftmesser (M1, `AK-05`).

---

## 5. Abgrenzung: Was nicht übernommen werden sollte

Folgende Themen der Arbeiten sind spezifisch für Myon bzw. die analoge Erstsemester-Lehre und für den SO(101)-Roboterarm nicht zielführend:

* **Thiele (2014):** Dezentrale RS-485-/FPGA-Architektur ohne Zentralrechner sowie neuronaler Bytecode und *BrainDesigner*.
* **Kramp (2024):** Interruptfreie Bare-Metal-STM32-DMA-Zustandsautomaten für SD-Karten (SPI-FSM) und PDM-Mikrofonfilter (MDF/CIC).
* **Ruiz Holtgrefe (2025) & Pessel (2025):** Mobile 2D-Navigation, Rad-Odometrie, Pose-Graph-SLAM und *Kidnapped-Robot*-Lokalisierung.
* **Axmann (2025):** Rein analoge Verhaltensschaltungen (Komparatoren, Transistorverstärker, CMOS-Schalter) ohne Mikrocontroller.

---

# Quellen

Axmann, A. (2025): *Entwicklung einer Roboterplattform sowie exemplarischer Aufsteckmodule für das Lehrmodul Reaktive Robotik.* Bachelorarbeit, Berliner Hochschule für Technik. Online unter [neurorobotik.de](http://www.neurorobotik.de/downloads/publications/2025%20%5BAxmann%5D%20Bachelorarbeit.pdf), Publikationsliste des Forschungslabors Neurorobotik. Abgerufen am 18.12.2026.

Kramp, L. (2024): *Development of a Processor-Platform for Humanoid Robots.* Bachelorarbeit, Berliner Hochschule für Technik. Online unter [neurorobotik.de](http://www.neurorobotik.de/downloads/publications/2024%20%5BKramp%5D%20Bachelorarbeit.pdf), Publikationsliste des Forschungslabors Neurorobotik. Abgerufen am 18.12.2026.

Mannherz, E. J. (2024): *Entwicklung eines Algorithmus zur Echtzeit-Erkennung von Strichzeichnungen.* Bachelorarbeit, Berliner Hochschule für Technik. Online unter [neurorobotik.de](http://www.neurorobotik.de/downloads/publications/2024%20%5BMannherz%5D%20Bachelorarbeit.pdf), Publikationsliste des Forschungslabors Neurorobotik. Abgerufen am 18.12.2026.

Pessel, M. (2025): *Räumliche Orientierung auf Grundlage einer sensorischen Egosphäre.* Bachelorarbeit, Berliner Hochschule für Technik. Online unter [neurorobotik.de](http://www.neurorobotik.de/downloads/publications/2024%20%5BPessel%5D%20Bachelorarbeit.pdf), Publikationsliste des Forschungslabors Neurorobotik. Abgerufen am 18.12.2026.

Ruiz Holtgrefe, M. (2025): *Entwicklung und Evaluation eines echtzeitfähigen SLAM-Algorithmus für den humanoiden Roboter Myon.* Bachelorarbeit, Berliner Hochschule für Technik. Online unter [neurorobotik.de](http://www.neurorobotik.de/downloads/publications/2025%20%5BRuiz%20Holtgrefe%5D%20Bachelorarbeit.pdf), Publikationsliste des Forschungslabors Neurorobotik. Abgerufen am 18.12.2026.

Thiele, C. (2014): *Design der verteilten Echtzeit-Systemarchitektur DISTAL und Implementierung am Beispiel des humanoiden Roboters Myon.* Diplomarbeit, Humboldt-Universität zu Berlin. Online unter [neurorobotik.de](http://www.neurorobotik.de/downloads/publications/2014%20Thiele%20-%20Design%20der%20verteilten%20Echtzeit-Systemarchitektur%20DISTAL%20und%20Implementierung%20am%20Beispiel%20des%20humanoiden%20Roboters%20Myon.pdf), Publikationsliste des Forschungslabors Neurorobotik. Abgerufen am 18.12.2026.

Gelesen sind die PDF-Dateien dieser Publikationsliste; sie liegen nicht im Repository. Die Liste führt Pessel unter 2024, abgegeben ist die Arbeit laut Titelblatt am 07.02.2025. Gedruckte Seiten, PDF-Seiten und der gelesene Umfang je Arbeit stehen in einer lokalen Notiz, die nicht veröffentlicht ist. Am 13.12.2026 gegen die Titelblätter geprüft; die Zahlen zu Kramp (50 Byte, 218 bis 284 µs) und Thiele (160 ms, 1-ms-Zeitscheiben) stehen so in den Arbeiten. Am selben Tag sind die Aussagen der Abschnitte 1 bis 4 mit Textstellen gegen die Arbeiten gehalten; berichtigt sind die Absätze zu Mannherz, Kramp, Ruiz Holtgrefe und Thiele. Vollständig gelesen sind die Arbeiten dafür nicht.
