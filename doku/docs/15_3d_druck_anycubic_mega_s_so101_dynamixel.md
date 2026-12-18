---
title: "3D-Druck mit Anycubic Mega S: Kosten, Material & Slicer-Einstellungen"
frage_nr: 15
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "3D-Druck & Fertigung"
frage: "ich habe anycubic mega s"
anhaenge: []
tags:
  - roboterarm
  - 3d-druck
  - anycubic-mega-s
  - so101
  - pla-plus
---

# 3D-Druck mit Anycubic Mega S: Kosten, Material & Slicer-Einstellungen

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Ich habe einen Anycubic Mega S.

> [!warning] Werte ohne Quelle
>
> Preise, Drehmomente, Reichweiten und Spielangaben in diesem Dokument stammen aus der Chat-Antwort vom 12.12.2026 und haben keine Quelle [Stand 14.12.2026]. Sie sind Schätzungen, keine Belege: vor einem Kauf oder Zitat beim Händler oder im Datenblatt nachsehen. Der Preis des SO(101)-Komplettsets steht in den Dokumenten je nach Händler und Ausstattung zwischen $310$ und $350\,\text{€}$ (Dokument 04, 14, 15, 16, 17 und 20). Die Gesamtkosten in Abschnitt 1 sind nach dem Slicer-Lauf (Abschnitt 4) nicht nachgerechnet; ein Filamentpreis fehlt noch.

Ein eigener **Anycubic Mega S** (Bauraum $210 \times 210 \times 205\text{ mm}$) senkt die Kosten deutlich: Alle Einzelteile von **LeRobot SO(101)** und **Koch v1.1** passen auf das Druckbett – man muss lediglich statt großer Sammel-Druckplatten (z. B. $216 \times 215\text{ mm}$, Abschnitt 4) die **einzelnen STL-Dateien** in 2–3 Druckjobs aufteilen.

## 1. Neue Gesamtkosten mit Selbstdruck

| Option (selbst gedruckt auf Mega S) | Einzukaufende Teile (DE/EU) | Gesamtkosten ca. | Besonderheit |
| :---------- | :---------------------------- | :-------- | :-------------- |
| **1× SO(101) Follower-Arm (Einzelarm)** | • $6\times$ Waveshare ST3215 ($12\text{ V}, 30\text{ kg}\cdot\text{cm}$, BerryBase $6 \times 24{,}90\,\text{€} = 149{,}40\,\text{€}$) oder Feetech STS3215 (Eckstein $6 \times 24{,}35\,\text{€} = 146{,}10\,\text{€}$)<br>• $1\times$ Waveshare Bus Servo Adapter (A) ($4{,}90\text{--}5{,}95\,\text{€}$)<br>• M2/M3-Schrauben + ca. $380\text{--}510\text{ g}$ PLA+ (Abschnitt 4; vorher: ca. $350\text{ g}$) | **$165\text{--}175\,\text{€}$** | **Bestes Preis-Leistungs-Verhältnis:** gleicher Preis wie Joy-IT Grab-it, aber 6 DOF, $30\text{ kg}\cdot\text{cm}$, 12-Bit-Encoder und Last-Feedback |
| **SO(101) Leader + Follower Set (2 Arme)** | • Seeed Studio SO-ARM101 Servo Motor Kit Pro (ohne 3D-Teile, RobotShop EU ca. $313\,\text{€}$ inkl. 12 Servos, 2 Bus-Boards, Kabel, Netzteile)<br>• ca. $770\text{--}1040\text{ g}$ PLA+ (Abschnitt 4; vorher: ca. $700\text{ g}$) | **$330\,\text{€}$** | Komplettes Imitation-Learning-Setup (Hugging Face LeRobot) |
| **1× Koch v1.1 Follower-Arm (Dynamixel)** | • $4\times$ XL330-M288-T + $2\times$ XL430-W250-T + Bus-Adapter + $5\text{ V}$-Step-Down + Lager-Set + PLA+ | **$285\text{--}320\,\text{€}$** | Geringstes Spiel & Stromregelung, aber teurer und $5\text{ V} + 12\text{ V}$ Mischspannung |

## 2. Wichtige Druck-Empfehlungen für den Anycubic Mega S

1. **Unbedingt PLA+ statt PETG verwenden:** PETG hat einen deutlich niedrigeren Elastizitätsmodul $E$ als PLA+ und biegt sich unter Last stärker durch ($\delta \propto \frac{1}{E}$). Für minimale Elastizität und hohe Wiederholgenauigkeit ist **PLA+** klar überlegen.
2. **Passform-Test vor dem Großdruck:** Zuerst **ein einzelnes Servo-Halterungsteil** drucken und Servo-Sitz sowie einen möglichen Elefantenfuß auf der Ultrabase prüfen (im Slicer `Initial Layer Horizontal Expansion` auf $-0{,}1\text{ mm}$ bis $-0{,}2\text{ mm}$ stellen).
3. **Slicer-Parameter für hohe Steifigkeit:**
   * Düse: $0{,}4\text{ mm}$, Schichthöhe: $0{,}2\text{ mm}$
   * **Wandlinien (Perimeters): 3 bis 4** (bringt mehr Biegesteifigkeit als reines Hochdrehen des Infills)
   * **Infill:** $20\text{--}25\,\%$ Gyroid oder Kubisch (Greiferbacken/Zahnräder: $50\text{--}100\,\%$)
   * **Stützstrukturen:** nur ab $> 45^\circ$ Überhang; waagerechte M2-/M3-Schraubenlöcher ohne Supports drucken
   * **Druckzeit:** laut Slicer ca. $44\text{ h}$ (2 Wände, $15\,\%$ Infill) bis $57\text{ h}$ (4 Wände, $25\,\%$ Infill) für einen kompletten SO(101)-Follower auf 2–3 Druckplatten [gerechnet, Abschnitt 4]; vorher: ca. $12\text{--}16\text{ Stunden}$ bei $50\text{--}60\text{ mm/s}$

## 3. Sofort-Bonus (für $0\,\text{€}$) am aktuellen 4-DOF-Arm
* Maßgeschneiderte **Aufsteck-Greiferbacken mit V-Kerbe** für die $12\text{ mm}$-Holzspielkegel drucken.
* Kleine **Kabel-Clips** für das Alu-Gestänge drucken, um die durchhängende Kabelschlaufe sicher hochzubinden.

## 4. Slicer-Lauf vom 2026-12-13: Material und Druckzeit auf dem Mega S

Die Werte in Abschnitt 1 und 2 waren Schätzungen aus dem Chat. Ein Slicer-Lauf mit den offiziellen Druckplatten ergibt [gerechnet 2026-12-13]:

| Druckprofil | Follower: Filament | Follower: Druckzeit | Leader: Filament | Leader: Druckzeit |
| :------------------ | :-------- | :-------- | :-------- | :-------- |
| Bauanleitung (2 Wände, $15\,\%$ Infill) | $379\text{ g}$ | $44\text{ h}$ | $387\text{ g}$ | $44\text{ h}$ |
| `ANF-3D-04`, unten (3 Wände, $20\,\%$) | $454\text{ g}$ | $52\text{ h}$ | $466\text{ g}$ | $51\text{ h}$ |
| `ANF-3D-04`, oben (4 Wände, $25\,\%$) | $514\text{ g}$ | $57\text{ h}$ | $530\text{ g}$ | $58\text{ h}$ |

* **Verfahren:** PrusaSlicer 2.7.2 mit dem mitgelieferten Profil „Anycubic i3 Mega S“ (`0.20mm QUALITY @MEGA`, Generic PLA: Schichthöhe $0{,}2\text{ mm}$, $40\text{--}60\text{ mm/s}$, Beschleunigung $1000\text{ mm/s}^2$), Gyroid-Infill, Stützen ab $45^\circ$ eingerechnet. Platten `Ender_Follower_SO101.stl` und `Ender_Leader_SO101.stl` aus *TheRobotStudio/SO-ARM100*.
* **Grenze:** Es sind Schätzungen des Slicers, keine gemessenen Druckzeiten. Die Platten messen $216 \times 215\text{ mm}$ und sind im Slicer auf einem größeren Bett gerechnet; auf dem Mega S verteilen sich dieselben Teile auf 2–3 Platten (`ANF-3D-02`).
* **Schneller drucken:** Mit $60\text{--}80\text{ mm/s}$ und $1500\text{ mm/s}^2$ sinkt die Zeit nur um rund $10\,\%$ (Follower: $40\text{ h}$ statt $44\text{ h}$, mit 4 Wänden $52\text{ h}$ statt $57\text{ h}$).
* **Zum Vergleich:** Das MakerWorld-Profil für Bambu-Drucker (2 Wände, $15\,\%$ Infill) nennt $16{,}5\text{ h}$ für beide Arme auf 3 Platten ([makerworld.com](https://makerworld.com/en/models/1399268-lerobot-so-101-arms-_-updated), abgerufen am 2026-12-13).
