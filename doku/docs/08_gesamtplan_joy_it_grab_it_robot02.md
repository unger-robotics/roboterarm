---
title: "Gesamtplan: Joy-IT „Grab-it“ (ROBOT02)"
frage_nr: 8
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Gesamtplan"
frage: "Erstelle nochmal alles zusammen Adapter und Kabel habe ich"
anhaenge: []
tags:
  - roboterarm
  - gesamtplan
  - joy-it
  - robot02
  - esp32s3
---

# Gesamtplan: Joy-IT „Grab-it“ (ROBOT02)

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Erstelle nochmal alles zusammen – Adapter und Kabel habe ich.

> [!note] Stand 14.12.2026
>
> Dieser Plan ist nicht umgesetzt; der Grab-it und das PCA9685-Board sind nicht beschafft. Gebaut ist Stufe 0 mit dem Waveshare 17257 nach Dokument 09 mit den Abweichungen, die dort oben stehen; es gelten Dokument 21 und 17.

Kompletter, bereinigter Gesamtplan für den Umstieg auf den **Joy-IT „Grab-it“ (ROBOT02)** mit **Seeed Studio XIAO ESP32-S3**, **$30\text{ V} / 5\text{ A}$-Labornetzteil** und bereits vorhandenem Zubehör.

## 1. Noch zu bestellen (Rest-Einkaufsliste, ca. $152\text{--}189\,\text{€}$ [gerechnet, Posten 1 und 2])

1. **Joy-IT „Grab-it“ (ROBOT02)** (ca. $149\,\text{€}$ bei Pollin/Conrad bzw. $169{,}95\,\text{€}$ bei Reichelt): komplette Alu-U-Winkel-Mechanik (5 Achsen + Metallgreifer), Kugellager, $6\times 21{,}5\text{ kg}\cdot\text{cm}$-Metallgetriebe-Servos, Acryl-Grundplatte.
2. **$1\times$ PCA9685 16-Kanal-PWM-Servotreiber** (ca. $2{,}80\,\text{€}$ bei BerryBase oder $18{,}80\,\text{€}$ bei Reichelt): reines Durchschleif-Board ohne DC-DC-Wandler.

*(Haushalts-/Werkstatt-Kleinkram: schweres Holzbrett oder 2 Schraubzwingen, Streifen Moosgummi/Isolierband für die Greifbacken, Filzstift, Küchenwaage + Becher/Gewichte für Lasten $> 2\text{ N}$.)*

## 2. Vollständiges Hardware-Setup

| Bereich | Komponenten | Status |
| :----------- | :----------------------------------------- | :--------- |
| **Roboterarm** | Joy-IT Grab-it (ROBOT02) – 5 DOF + Greifer | Neu bestellen |
| **Treiber** | PCA9685 16-Kanal $\text{I}^2\text{C}$-PWM-Board | Neu bestellen |
| **Steuerung** | Seeed Studio XIAO ESP32-S3 (per USB-C am PC) | Vorhanden |
| **Stromversorgung** | Labornetzteil (max. $30\text{ V} / 5\text{ A}$) + vorhandene Zuleitungen | Vorhanden |
| **Kamera-Setup** | Logitech C270 HD Webcam, Stativhalterung, $2\text{ m}$-USB-Verlängerung, NEEWER TL253A + DS001 Tischstativ | Vorhanden |
| **Arbeits- & Messmittel** | 60 Holzspielkegel ($24 \times 12\text{ mm}$, 6 Farben), BRUNNEN DIN-A3-Millimeterblock, $2\text{ N}$-Kraftmesser | Vorhanden |
| **Vergleichs-Referenz** | Waveshare 17257 4-DOF-Arm | Vorhanden |

## 3. Verkabelungs- & Sicherheitsplan

| Quelle | Ziel am PCA9685 | Hinweis |
| :----------------- | :----------- | :-------------------------------- |
| **XIAO `3V3`** | **`VCC`** | Zwingend $3{,}3\text{ V}$ (ESP32-S3 ist nicht $5\text{ V}$-tolerant) |
| **XIAO `GND`** | **`GND`** (Logikleiste) | Gemeinsame Masse zwingend nötig |
| **XIAO `D4` (`GPIO 5`)** | **`SDA`** | $\text{I}^2\text{C}$-Datenleitung |
| **XIAO `D5` (`GPIO 6`)** | **`SCL`** | $\text{I}^2\text{C}$-Taktleitung |
| **Labornetzteil `+` (rot)** | **Grüne Klemme `V+`** | Kräftige Litze ($\ge 1{,}0\text{--}1{,}5\text{ mm}^2$) |
| **Labornetzteil `-` (schwarz)** | **Grüne Klemme `GND`** | Interne Masseverbindung auf PCA9685 |
| **$6\times$ Grab-it-Servos** | **Kanäle `0` bis `5`** | Dunkel = `GND`, Rot = `V+`, Hell/Orange = `PWM` |

**Die 4 Sicherheitsregeln:**

1. **Keine $12\text{ V}$:** PCA9685 hat keinen DC-DC-Wandler.
2. **Betriebsspannung fest auf $6{,}0\text{ V}$** einstellen, bevor der Ausgang eingeschaltet wird (Lock/OVP auf ca. $6{,}5\text{ V}$ aktivieren).
3. **Strombegrenzung stufen:** Ersttest/Zentrieren $1{,}5\text{--}2{,}0\text{ A}$; Normalbetrieb $5{,}0\text{ A}$ mit weicher Bewegungsrampe.
4. **Erst auf $90^\circ$ zentrieren, dann verschrauben.**

## 4. 4-Phasen-Fahrplan (Solo-Umsetzung)

* **Phase 1 (Mechanik & Aufbau):** Servos auf $90^\circ$ kalibrieren, Arm montieren, Grundplatte kippsicher fixieren, C270 am NEEWER-Stativ senkrecht über DIN-A3-Millimeterpapier ausrichten, Greiferbacken innen mit Moosgummi bekleben.
* **Phase 2 (Messungen):**
  * Drehmoment $M = F \cdot r$ (Waveshare mit $2\text{ N}$-Kraftmesser, Grab-it mit abgewogenen Gewichten).
  * Strom- und Leistungsaufnahme $P = U \cdot I$ bei $5{,}0\text{ V}$ vs. $6{,}0\text{ V}$.
  * Elastizität ($50\text{ g} / 100\text{ g}$), Backlash (Links- vs. Rechtsanfahrt) und Wiederholgenauigkeit ($20\times$ Filzstift-Test).
* **Phase 3 (Steuerung, Kinematik & Koordinaten):**
  * XIAO ESP32-S3 empfängt Winkelpakete (z. B. `90,60,120,90,90,40\n`) und fährt sie per weicher Rampe an.
  * Python-IK: $\theta_0 = \operatorname{atan2}(y, x)$, Schulter/Ellbogen per Kosinussatz in der $(r, z)$-Ebene, Handgelenk senkrecht nach unten.
  * 2D-Homographie (`cv2.findHomography`) über vier Eckpunkte auf dem Millimeterpapier: $(u, v) \mapsto (x, y)$.
* **Phase 4 (Objekterkennung, KI & Erklärbarkeit):**
  * Baseline: OpenCV-HSV-Segmentierung aller 6 Farben (Schwarz über geringe Helligkeit $V$ auf weißem Papier).
  * KI-Betrieb: Set-of-Mark-Prompting + multimodales LLM mit Function Calling (`pick_and_place(id, target_zone)`).
  * Erklärbarkeit: Live-Debug-Ansicht (Rohbild, HSV-Masken, LLM-Log) + Stresstests (Schatten, Seitenlicht, dicht stehende Kegel).
