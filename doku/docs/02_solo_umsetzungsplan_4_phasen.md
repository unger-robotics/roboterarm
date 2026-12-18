---
title: "Solo-Umsetzungsplan durch alle 4 Phasen inkl. Hardware"
frage_nr: 2
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Projektplanung"
frage: "Ich bin alleine und habe mir das Projekt ausgesucht bringe mich dadurch bei allen vier Phasen inklusive Hardware"
anhaenge: []
tags:
  - roboterarm
  - rc-servo
  - solo-projekt
  - hardware
  - kinematik
---

# Solo-Umsetzungsplan durch alle 4 Phasen inkl. Hardware

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Ich bin alleine und habe mir das Projekt ausgesucht – bringe mich dadurch bei allen vier Phasen inklusive Hardware.

Da das Projekt eigentlich für zwei bis drei Personen ausgelegt ist, braucht eine Einzelperson eine klare Strategie: keine überkomplexe Mechanik, saubere Schnittstellen und von Anfang an ein lauffähiges Minimal-System, das Schritt für Schritt erweitert wird. Außerdem ist ausgiebiger KI-Einsatz beim Programmieren ausdrücklich erwünscht; für eine Einzelperson ist das der größte Hebel.

## Phase 1: Hardware-Auswahl, Einkauf & Aufbau

Für ein Solo-Projekt empfiehlt sich ein **4- oder 5-Achs-Aluminium-Montagekit** (Basisdrehung, Schulter, Ellbogen, Handgelenks-Neigung, Greifer). Durch das Handgelenk kann der Greifer immer senkrecht von oben auf die Halmakegel fahren, was Mechanik und Mathematik stark vereinfacht.

**Konkrete Einkaufsliste (ca. $90\text{--}140\,\text{€}$ gesamt):**

* **Mechanik:** $1\times$ Aluminium-Roboterarm-Kit (U-Winkel-Bausatz inkl. Greifer).
* **Servos:** $2\times$ starke Metallgetriebe-Servos (z. B. *DS3218* mit $20\text{ kg}\cdot\text{cm}$) für Schulter und Ellbogen, plus $3\times$ günstige Standard-Servos (z. B. *MG996R* oder *MG90S* für Basis, Handgelenk und Greifer).
* **Steuerung:** $1\times$ Arduino Uno oder Nano + $1\times$ **PCA9685 16-Kanal-PWM-Treiberboard**.
* **Stromversorgung:** $1\times$ Schaltnetzteil $6\text{ V}$ mit mindestens $6\text{ A}$ bis $10\text{ A}$ (bei $6\text{ V}$ liefern RC-Servos deutlich mehr Drehmoment als bei $5\text{ V}$) + Hohlstecker-auf-Schraubklemmen-Adapter.
* **Kleinkram:** Jumper-Kabel (Male-Female), schweres Holzbrett (ca. $40 \times 50\text{ cm}$) als Grundplatte, normale USB-Webcam, einfaches Stativ oder Galgen und bunte Halmakegel.

**Ablauf beim Zusammenbau & Verdrahten:**

1. **Servos vorab zentrieren:** Zuerst Arduino, PCA9685-Board und Netzteil anschließen und per Test-Sketch **alle Servos auf exakt $90^\circ$** fahren. Erst danach die Aluminiumteile in Mittelstellung montieren.
2. **Saubere Verkabelung:**
   * Arduino `5V` $\rightarrow$ PCA9685 `VCC` (Logikspannung)
   * Arduino `GND` $\rightarrow$ PCA9685 `GND`
   * Arduino `A4` (`SDA`) / `A5` (`SCL`) $\rightarrow$ PCA9685 `SDA` / `SCL`
   * $6\text{ V}$-Netzteil $\rightarrow$ PCA9685 grüne Schraubklemme (`V+` und `GND`). Servos **nie** über den Arduino speisen.
3. **Fixierung:** Roboterarm-Basis fest auf das Holzbrett schrauben und Webcam starr senkrecht über dem Arbeitsbereich auf demselben Brett montieren.

## Phase 2: Messungen („Spielzeug oder Werkzeug?“)

* **Drehmoment & maximale Tragkraft:** Arm waagerecht ausstrecken, Abstand $r$ von der Schulterachse bis zum Greifer messen und schrittweise bekannte Massen $m$ (z. B. Becher + Wasser auf Küchenwaage) anhängen, bis der Arm absackt. Berechnung über:
  $$M = m \cdot g \cdot r \quad (\text{mit } g \approx 9{,}81\text{ m/s}^2)$$
  Vergleich mit der Herstellerangabe.
* **Elastizität & Getriebespiel:** Millimeterpapier senkrecht direkt hinter die Greiferspitze stellen. Absenkung in Millimetern unter $0\text{ g}$, $50\text{ g}$ und $100\text{ g}$ Last messen. Denselben Zielwinkel einmal von links und einmal von rechts anfahren $\rightarrow$ Differenz = mechanisches Spiel (Backlash).
* **Wiederholgenauigkeit:** Filzstift senkrecht in den Greifer klemmen, Millimeterpapier darunterlegen, $20$-mal aus verschiedenen Startpositionen denselben Punkt antippen und Durchmesser des Streuungskreises ausmessen.

## Phase 3: Steuerung, Kinematik & Koordinaten

Strikte Trennung: Der Arduino steuert nur die Servos, der normale Rechner macht die gesamte Rechenarbeit in Python.

1. **Arduino-Firmware (der „Muskel“):** Empfängt per USB-Serial eine Zeile mit Zielwinkeln (z. B. `90,60,120,90,40\n`) und interpoliert schrittweise (z. B. alle $15\text{ ms}$ um $1^\circ$).
2. **Inverse Kinematik in Python:** Zielpunkt $(x, y, z)$ im Raum zerlegen:
   * Basiswinkel aus der Draufsicht:
     $$\theta_0 = \operatorname{atan2}(y, x)$$
   * Reduktion auf ein 2D-Dreieck in der Ebene $(r, z)$ mit dem radialen Abstand:
     $$r = \sqrt{x^2 + y^2}$$
   * Berechnung von Schulterwinkel $\theta_1$ und Ellbogenwinkel $\theta_2$ per Kosinussatz.
   * Handgelenkswinkel $\theta_3$ so wählen, dass der Greifer stets senkrecht nach unten zeigt.
3. **Kamera- auf Raumkoordinaten:** Vier Markierungen (z. B. ArUco-Marker) in den Ecken der Arbeitsfläche vermessen; OpenCV (`cv2.findHomography`) rechnet jeden Bildpixel $(u, v)$ in Millimeterkoordinaten $(x, y)$ auf dem Brett um.

## Phase 4: Objekterkennung, KI im Betrieb & Erklärbarkeit

* **Stufe A – Klassisch mit OpenCV (Baseline):** HSV-Farbraum, Farbbereiche für die Halmakegel, Konturensuche (`cv2.findContours`) $\rightarrow$ Schwerpunkt $\rightarrow$ Homographie $\rightarrow$ Greifkoordinaten.
* **Stufe B – Multimodales LLM für Erkennung & Ablaufsteuerung:** **Set-of-Mark-Prompting** (OpenCV nummeriert alle Objekte mit `#1`, `#2`, `#3` … im Bild). Das multimodale LLM übernimmt die Ablaufplanung via **Function Calling** (z. B. `move_peg(object_id, target_zone)`).
* **Stufe C – Erklärbarkeit demonstrieren:**
  1. **Visuelles Debugging:** Rohbild, OpenCV-HSV-Masken und JSON-Ausgabe/Funktionsaufrufe des LLMs parallel anzeigen.
  2. **Direkter Stresstest:** Vergleich unter schwierigen Bedingungen (warmes Seitenlicht, Schatten, eng stehende Kegel), um Stärken und Grenzen deterministischer Bildverarbeitung vs. Vision-Language-Models fundiert zu erklären.
