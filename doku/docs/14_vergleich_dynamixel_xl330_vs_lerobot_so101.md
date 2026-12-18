---
title: "Vergleich: Dynamixel XL330 (Koch v1.1) vs. LeRobot SO(101) Kit"
frage_nr: 14
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Hardware-Vergleich"
frage: "was hälst du von Dynamixel XL330 vs LeRobot SO(101) Kit?"
anhaenge: []
tags:
  - roboterarm
  - dynamixel
  - xl330
  - lerobot
  - so101
  - sts3215
---

# Vergleich: Dynamixel XL330 (Koch v1.1) vs. LeRobot SO(101) Kit

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Was hältst du von Dynamixel XL330 vs. LeRobot SO(101) Kit?

> [!warning] Werte ohne Quelle
>
> Preise, Drehmomente, Reichweiten und Spielangaben in diesem Dokument stammen aus der Chat-Antwort vom 12.12.2026 und haben keine Quelle [Stand 14.12.2026]. Sie sind Schätzungen, keine Belege: vor einem Kauf oder Zitat beim Händler oder im Datenblatt nachsehen. Der Preis des SO(101)-Komplettsets steht in den Dokumenten je nach Händler und Ausstattung zwischen $310$ und $350\,\text{€}$ (Dokument 04, 14, 15, 16, 17 und 20).

Beide Systeme laufen nativ mit **Hugging Face LeRobot**. Wichtig vorab: Der **Dynamixel XL330** ist ein einzelner Mini-Smart-Servo (typischerweise verbaut im **Koch v1.1**-Arm in Kombination mit XL430), während der **LeRobot SO(101)** ein komplettes 6-DOF-Arm-Design rund um **Feetech-STS3215-Servos** ist.

**Kernfazit:** Dynamixel gewinnt bei Präzision und Kraftregelung; der SO(101) gewinnt klar bei Drehmoment, Preis und einfachem Aufbau.

## Direkter Vergleich

| Kriterium | Dynamixel XL330 *(z. B. im Koch v1.1)* | LeRobot SO(101) Kit *(Feetech STS3215)* |
| :---------- | :------------------------ | :------------------------- |
| **Verbaute Servos (Follower-Arm)** | $4\times$ XL330-M288-T (Handgelenk/Greifer/Basis) + $2\times$ XL430-W250-T (Schulter/Ellbogen) | $6\times$ Feetech STS3215 ($1:345$ Untersetzung) |
| **Drehmoment** | XL330: $0{,}52\text{ N}\cdot\text{m}$ ($\approx 5{,}3\text{ kg}\cdot\text{cm}$) bei $5\text{ V}$<br>XL430: $1{,}5\text{ N}\cdot\text{m}$ ($\approx 15\text{ kg}\cdot\text{cm}$) bei $12\text{ V}$ | bis $\approx 2{,}9\text{ N}\cdot\text{m}$ ($30\text{ kg}\cdot\text{cm}$) bei $12\text{ V}$ *(fast $6\times$ so stark wie XL330)* |
| **Encoder & Spiel (Backlash)** | 12-Bit-Magnetencoder ($360^\circ / 4096 \approx 0{,}088^\circ$), **sehr wenig Spiel** | 12-Bit-Magnetencoder ($0{,}088^\circ$), mehr Getriebespiel ($\approx 0{,}5^\circ\text{--}0{,}8^\circ \Rightarrow$ bis $\approx 6\text{ mm}$ bei voller Streckung) |
| **Regelungsmodi** | Position, Geschwindigkeit, **echte strombasierte Positionsregelung** | Position, Geschwindigkeit, Beschleunigung, Last-/Strom-Auslesung |
| **Stromversorgung** | **2 Spannungen nötig:** $12\text{ V}$ (XL430) **und** $5\text{ V}$ Step-Down (XL330; $12\text{ V}$ zerstören XL330 sofort!) | **1 Spannung:** Durchgängig $12\text{ V}$ für alle 6 Follower-Servos *(Leader nutzt $5\text{ V} / 7{,}4\text{ V}$)* |
| **Mechanik** | 3D-Druckteile (PLA+/PETG) + ROBOTIS-Lagersets | 3D-Druckteile (PLA+/PETG) |
| **Preis (DE, 1 Follower-Arm)** | ca. $290\text{--}350\,\text{€}+$ | ab $210\,\text{€}$ (Bausatz) · Leader+Follower Motor-Kit (ohne Druckteile) ca. $313{,}45\,\text{€}$ |
| **Einzelservo-Preis (DE)** | XL330: ca. $40\text{--}42\,\text{€}$ · XL430: ca. $36\text{--}43\,\text{€}$ | STS3215 / ST3215: ca. $24{,}35\text{--}24{,}90\,\text{€}$ |

## Stärken, Haken & Projekt-Einordnung

* **Dynamixel (Koch v1.1):** In der Hochschul-Robotik (ROS2) verbreitet, geringstes Spiel, echte Strom-/Kraftregelung am Greifer. Haken: XL330 allein ist zu schwach für Schulter/Ellbogen, Mischspannung ($5\text{ V} + 12\text{ V}$) fehleranfällig, teure Einzelbeschaffung.
* **LeRobot SO(101):** Alle 6 Follower-Servos an einheitlich $12\text{ V}$ (passt direkt ans Labornetzteil), günstig, große Nutzergemeinschaft. Haken: Etwas mehr Getriebespiel als Dynamixel; bei günstigen Kits fehlen oft die 3D-Druckteile.
* **Entscheidungshilfe:**
  1. **Imitation Learning (Vormachen per Leader + Follower):** LeRobot SO(101) Komplettset ($\approx 310\text{--}350\,\text{€}$).
  2. **Einzelarm ohne 3D-Druck-Basteln:** Waveshare RoArm-M3-S ($\approx 280\,\text{€}$) nutzt dieselben ST3215-Servos in steifem Aluminium.
  3. **Langfristige ROS2-/Präzisionsforschung mit eigenem 3D-Drucker:** Koch v1.1 mit Dynamixel.
