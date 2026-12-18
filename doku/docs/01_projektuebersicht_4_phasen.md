---
title: "Projektübersicht & Umsetzung in 4 Phasen"
frage_nr: 1
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Projektplanung"
frage: "Wie würdest du das umsetzen führ mich da ein bisschen durch"
anhaenge:
  - "RC-Servo-Roboterarm.pdf"
tags:
  - roboterarm
  - rc-servo
  - projektplanung
  - kinematik
  - ki
---

# Projektübersicht & Umsetzung in 4 Phasen

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Wie würdest du das umsetzen? Führ mich da ein bisschen durch.  
> **Anhang:** `RC-Servo-Roboterarm.pdf` (Projekt 2: RC-Servo-Roboterarm, Aufgabe von Jörn Loviscach)

Das Projekt hat zwei Kerne. Zum einen ist experimentell zu beantworten, ob günstige RC-Servos mit Montagekits nur Spielzeug sind oder ernsthaft taugen. Zum anderen wird KI intensiv eingesetzt, beim Programmieren und im Betrieb, und ihre Funktionsweise soll erklärbar sein.

Die Umsetzung gliedert sich in vier aufeinander aufbauende Phasen. Bei zwei bis drei Personen lassen sich Hardware, Software und KI-Evaluation parallel bearbeiten.

## 1. Hardware, Aufbau & Stromversorgung

Der häufigste Stolperstein bei RC-Servo-Projekten ist nicht der Code, sondern wackelige Mechanik und eine unterdimensionierte Stromversorgung.

* **Montagekit & Servos auswählen:** Idealerweise eine 4- bis 6-Achs-Aluminiumkonstruktion (z. B. klassische Alu-U-Winkel-Kits) statt dünnem Acryl oder Plastik, da sich Kunststoff unter Last stark verwindet. Für die unteren Gelenke (Basis und Schulter) lohnen sich Metallgetriebe-Servos mit höherem Drehmoment (z. B. MG996R oder besser DS3218 mit $20\text{ kg}\cdot\text{cm}$), da die Hebelwirkung dort am größten ist.
* **Stromversorgung & Verdrahtung:** Servos **niemals** über den $5\text{ V}$-Pin des Arduino versorgen. Ein einzelner großer Servo zieht beim Anfahren kurzzeitig $1\text{ A}$ bis $2\text{ A}$; bei mehreren Servos bricht die Spannung sofort ein und der Mikrocontroller stürzt ab. Separates $5\text{ V}$- oder $6\text{ V}$-Netzteil mit mindestens $5\text{ A}$ bis $10\text{ A}$ nutzen und dessen Masse ($\text{GND}$) mit dem $\text{GND}$ des Arduino verbinden.
* **Steuerungs-Elektronik:** Ein Arduino Uno/Nano plus ein kleines **PCA9685-Treiberboard** (per $\text{I}^2\text{C}$ angebunden) erspart viel Ärger. Servos direkt dort einstecken, externen Strom zentral am Board einspeisen und saubere 12-Bit-PWM-Signale ohne Zittern erhalten.
* **Kamera-Setup:** Die Webcam starr und senkrecht von oben (Top-Down) über der Arbeitsfläche montieren (z. B. an einem Aluprofil oder Galgenstativ). Je unbeweglicher die Kamera sitzt, desto stabiler bleibt die Koordinatenkalibrierung.

## 2. Messungen: Spielzeug oder Werkzeug?

Bevor der Arm intelligent sortiert, liefert diese Phase die Messdaten für die Leitfrage des Projekts. Die vier geforderten Kennwerte lassen sich mit einfachen Mitteln bestimmen:

* **Kräfte & Drehmomente:** Arm horizontal ausstrecken und schrittweise bekannte Gewichte (oder eine Federwaage/Kofferwaage) an den Greifer hängen, bis der Schulterservo nachgibt oder brummend stehen bleibt. Über den gemessenen Hebelarm $r$ und die Gewichtskraft $F$ berechnet sich das reale Drehmoment zu:
  $$M = F \cdot r$$
  Anschließend mit dem (meist übertriebenen) Datenblattwert vergleichen.
* **Elastizität & Spiel:** Lineal oder Millimeterpapier direkt hinter den Greifer stellen. Messen, wie viele Millimeter der Arm unter einer kleinen Last (z. B. $50\text{ g}$ und $100\text{ g}$) nachgibt. Denselben Punkt einmal von links und einmal von rechts anfahren – die Differenz zeigt das mechanische Getriebespiel (Backlash).
* **Wiederholgenauigkeit:** Filzstift in den Greifer klemmen, Millimeterpapier darunterlegen und den Arm $20$-mal aus verschiedenen Startpositionen denselben Punkt antippen lassen. Der Durchmesser der entstehenden Punktwolke ist der direkte Messwert.

## 3. Software-Architektur, Kinematik & Koordinaten

Die Aufgaben von normalem Computer (Python) und Mikrocontroller (Arduino) bleiben strikt getrennt: Der Arduino ist nur der „dumme“ Muskel, Python übernimmt das Denken.

1. **Stabile Kommunikation & sanfte Bewegung:** Per USB-Serial einfache Textbefehle mit Zielwinkeln von Python an den Arduino schicken (z. B. `90,45,120,30\n`). Der Arduino springt nicht sofort auf den Zielwinkel, sondern interpoliert in kleinen Schritten (Rampe/Easing). Das verhindert Nachschwingen oder Umkippen.
2. **Anfahren vorgegebener Positionen (Inverse Kinematik):** Um statt abstrakter Winkel echte Raumkoordinaten $(x, y, z)$ anzufahren, wird die Inverse Kinematik (IK) benötigt. Für einen Standard-Arm lässt sich diese geometrisch über einfache Trigonometrie ($\operatorname{atan2}$ für die Basisdrehung, Kosinussatz für Schulter und Ellbogen) selbst in Python schreiben – alternativ kann man Bibliotheken wie `ikpy` zur Validierung nutzen.
3. **Kamera- auf Raumkoordinaten umrechnen:** Da die Halmakegel alle auf derselben Tischebene stehen ($z = \text{konstant}$), reicht ein 2D-Ansatz. Vier Referenzpunkte (oder ArUco-Marker) in den Ecken des Arbeitsbereichs mit bekannten $(x, y)$-Positionen liefern eine 2D-**Homographie-Matrix** (`cv2.findHomography` in OpenCV), die jeden Kamerapixel $(u, v)$ direkt in Millimeterkoordinaten $(x, y)$ auf dem Tisch umrechnet.

## 4. KI im Betrieb & Erklärbarkeit

Bei der Frage *„OpenCV oder multimodales LLM?“* bietet sich kein Entweder-oder an, sondern ein direkter Vergleich oder ein hybrider Ansatz:

| Ansatz | Aufgabe im Projekt | Stärken | Typische Schwächen |
| :---------- | :------------------- | :----------------- | :--------------- |
| **Klassisch (OpenCV)** | Farberkennung (HSV-Farbraum) & Schwerpunkt-Berechnung der Kegel | millisekundenschnell, pixelgenau, $100\,\%$ deterministisch | Empfindlich gegenüber Schatten, Kunstlicht und Reflexionen |
| **Multimodales LLM (VLM)** | Semantische Bildanalyse (z. B. „Welcher Kegel liegt um?“) & Sortierlogik | Versteht komplexe Anweisungen, weniger empfindlich gegen leichte Lichtwechsel | Latenz (Sekunden), schlecht bei exakten Pixelkoordinaten |
| **Hybrid (Empfehlung)** | Vision-Modell/OpenCV für Koordinaten + LLM für Ablaufsteuerung | Verbindet geometrische Präzision mit flexibler Planung | Etwas mehr Schnittstellen-Aufwand |

**Umsetzung der KI-Ablaufsteuerung:**

* **Objekterkennung:** Experimenteller Vergleich von OpenCV-Farbsegmentierung mit einem multimodalen LLM (oder YOLO). Trick für räumliche Präzision beim LLM: **Set-of-Mark-Prompting** (OpenCV zeichnet nummerierte Kästchen und ein Koordinatengitter ins Bild, bevor es ans LLM geht).
* **Planung per Function Calling:** Feste Python-Funktionen definieren (z. B. `greife_objekt(id)`, `fahre_zu_ziel(farbe)`, `oeffne_greifer()`). Das LLM generiert den Ablaufplan strukturiert als Funktionsaufrufe.
* **Erklärbarkeit sichern:** Von Anfang an ein Debug-Dashboard bauen (HSV-Masken + Konturen bei OpenCV; Patch-Tokenisierung, Attention und gezielte Fehlerszenarien beim LLM).

## Sinnvolle Arbeitsteilung (für 2–3 Personen)

* **Person A (Mechanik & Embedded):** Kit-Auswahl, Zusammenbau, Stromversorgung, Arduino-Steuerung und physikalische Messreihen.
* **Person B (Computer Vision & Kinematik):** Kamera-Aufbau, Homographie-Kalibrierung, OpenCV-Pipeline und Inverse Kinematik in Python.
* **Person C (KI-Integration & Ablaufsteuerung):** Anbindung des multimodalen LLMs, Prompt-Design / Function Calling, Vergleichstests und Aufbereitung der Erklärbarkeit.
