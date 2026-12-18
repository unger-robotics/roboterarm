---
title: "Gesamtplan: Waveshare RoArm-M3-S"
frage_nr: 10
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Gesamtplan"
frage: "Erstelle genauso einen Gesamtplan für Waveshare RoArm-M3-S"
anhaenge: []
tags:
  - roboterarm
  - gesamtplan
  - roarm-m3-s
  - bus-servos
  - st3215
---

# Gesamtplan: Waveshare RoArm-M3-S

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Erstelle genauso einen Gesamtplan für Waveshare RoArm-M3-S.

> [!warning] Werte ohne Quelle
>
> Preise, Drehmomente, Reichweiten und Spielangaben in diesem Dokument stammen aus der Chat-Antwort vom 12.12.2026 und haben keine Quelle [Stand 14.12.2026]. Sie sind Schätzungen, keine Belege: vor einem Kauf oder Zitat beim Händler oder im Datenblatt nachsehen.

> [!note] Stand 14.12.2026
>
> Der RoArm-M3-S ist nicht beschafft. Als Stufe 1 ist der SO(101) Follower mit Feetech STS3215 geplant (Dokument 14 und 17, `config/so101_follower.yaml`).

*(Hinweis vor dem Kauf: Da der RoArm-M3-S vormontiert mit seriellen Bus-Servos und integriertem ESP32 geliefert wird, vorab prüfen, ob er zur Aufgabe mit RC-Servos passt. Starkes Argument: direkter Messvergleich zwischen „blinden“ PWM-Servos am 4-DOF-Arm und Bus-Servos mit Encoder-Rückmeldung.)*

## 1. Noch zu bestellen (Rest-Einkaufsliste)

1. **Waveshare RoArm-M3-S (5+1 DOF)** – **$279{,}90\,\text{€}$** (BerryBase): vormontierter Arm mit $360^\circ$-Basis, 2-DOF-Handgelenk, Direktantrieb-Greifer, integriertem ESP32-WROOM-32 (OLED, IMU, INA219-Sensor) und beiliegendem $12\text{ V} / 5\text{ A}$-Netzteil.

Kein separates PCA9685-Board, kein eigenes Netzteil und kein XIAO ESP32-S3 nötig.

## 2. Vollständiges Hardware-Setup

| Bereich | Komponenten | Status |
| :---------- | :---------------------------------------- | :---------- |
| **Roboterarm** | Waveshare RoArm-M3-S (5+1 DOF, serielle Bus-Servos ST3215, 12-Bit-Magnetencoder, $30\text{ kg}\cdot\text{cm}$ bei $12\text{ V}$, Dual-Drive-Schulter) | Neu bestellen |
| **Steuerung & Treiber** | Integrierter ESP32-WROOM-32 (USB-C/UART, WLAN, HTTP/JSON-API, OLED, INA219) | Im RoArm verbaut |
| **Stromversorgung** | Beiliegendes $12\text{ V} / 5\text{ A}$-Netzteil (optional Labornetzteil für Spannungsmessreihen) | Im Lieferumfang / Vorhanden |
| **Kamera-Setup** | Logitech C270 HD, Stativhalterung, $2\text{ m}$-USB-Verlängerung, NEEWER TL253A + DS001 | Vorhanden |
| **Arbeits- & Messmittel** | 60 Holzspielkegel ($24 \times 12\text{ mm}$), DIN-A3-Millimeterblock, $2\text{ N}$-Kraftmesser | Vorhanden |
| **Vergleichs-Referenz** | Waveshare 17257 4-DOF-Arm + Seeed XIAO ESP32-S3 | Vorhanden |

## 3. Verkabelungs- & Sicherheitsplan

* **Anschluss:** $12\text{ V} / 5\text{ A}$-Netzteil an die Fußbuchse, PC-Verbindung per USB-C (UART) oder WLAN (HTTP-JSON), Fuß zwingend per Tischklemme fixieren (bis $\approx 50\text{ cm}$ Radius, $\approx 1\text{ kg}$ Eigengewicht).
* **Die 4 Sicherheitsregeln:**
  1. **Strikte Spannungsgrenze:** $7{,}0\text{ V} \le U \le 12{,}6\text{ V}$ (niemals über $12{,}6\text{ V}$ am Labornetzteil!).
  2. **Nicht zerlegen:** Werkseitig kalibriert inkl. synchronisiertem Dual-Drive an der Schulter.
  3. **Drehmoment beachten:** $30\text{ kg}\cdot\text{cm}$ pro Bus-Servo – beim Entwickeln softwareseitige Drehmomentbegrenzung nutzen.
  4. **Geschwindigkeitsrampe optimieren:** Zu niedrige Zielgeschwindigkeiten können leichtes Ruckeln erzeugen.

## 4. 4-Phasen-Fahrplan (RoArm-M3-S-spezifisch)

* **Phase 1 (Inbetriebnahme):** Fixierung am Tisch, Kurztest per eingebauter Web-App, C270 über DIN A3 ausrichten, Greifkraft per Software begrenzen.
* **Phase 2 (Messungen mit Live-Telemetrie):**
  * Nenn-Nutzlast $m = 0{,}2\text{ kg}$ bei $r = 0{,}5\text{ m}$ entspricht:
    $$F = m \cdot g = 0{,}2\text{ kg} \cdot 9{,}81\text{ m/s}^2 \approx 1{,}96\text{ N}$$
    Der $2\text{ N}$-Kraftmesser deckt die Nennlast bei voller Ausstreckung gerade ab, hat aber keine Reserve: Lasten über der Nennlast misst er nicht.
  * Trennung von **Servo-Regelfehler** (Soll- vs. Encoder-Ist-Winkel, Auflösung $360^\circ / 4096 \approx 0{,}088^\circ$) und **mechanischer Biegung** (tatsächliche Greiferspitze auf Millimeterpapier).
  * Kalibrierung des internen `INA219`-Sensors gegen das Labornetzteil ($9\text{ V}$ vs. $12\text{ V}$).
* **Phase 3 (Python-Steuerung & Kinematik):** JSON-Befehle per USB-Serial/HTTP. Eigene Inverse Kinematik in Python herleiten und gegen die integrierte Firmware-IK validieren; 2D-Homographie über 4 Eckpunkte.
* **Phase 4 (KI mit Closed-Loop-Feedback):**
  * OpenCV-Baseline + Set-of-Mark-LLM-Planer.
  * **Alleinstellungsmerkmal:** Live-Drehmoment-Feedback am Greifer erkennt sofort, ob ein Kegel gegriffen wurde oder weggerutscht ist $\rightarrow$ Rückmeldung ans LLM zur Selbstkorrektur.
  * **Optionaler Bonus:** Kompatibilität zu Hugging Face LeRobot (Imitation Learning).

## Kurzvergleich aller drei Wege

| Kriterium | Waveshare 17257 (4-DOF) | Joy-IT Grab-it (ROBOT02) | Waveshare RoArm-M3-S |
| :------------- | :-------------- | :-------------- | :------------------- |
| **Zusatzkosten** | **$0\,\text{€}$** | ca. $152\text{--}189\,\text{€}$ | ca. $280\,\text{€}$ |
| **Aufgaben-Treue** | $100\,\%$ (RC-Servos + Selbstbau) | $100\,\%$ (RC-Servos + Selbstbau) | Vorab klären |
| **Greif-Komfort** | Nur horizontal (Parallelogramm) | Senkrecht von oben (5 DOF) | Senkrecht + drehbar (5+1 DOF, $360^\circ$) |
| **Sensor-Feedback** | Keins („blind“) | Keins („blind“) | Voll ($0{,}088^\circ$, Last, Strom, Temp.) |
| **Hardware-/Firmware-Aufwand** | Mittel | Hoch | Sehr niedrig |
