---
title: "Umstieg auf Joy-IT „Grab-it“ (ROBOT02) mit Seeed XIAO ESP32-S3"
frage_nr: 5
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Hardware-Integration"
frage: "Was brauche ich um auf Joy-IT „Grab-it“ (ROBOT02) umsteigen zu können habe siehe Anhang mit esp32s3 von seeed"
anhaenge:
  - "RC-Servo-Roboterarm-Kostenuebersicht.pdf"
tags:
  - roboterarm
  - joy-it
  - esp32s3
  - pca9685
  - kostenuebersicht
---

# Umstieg auf Joy-IT „Grab-it“ (ROBOT02) mit Seeed XIAO ESP32-S3

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> [!note] Stand 13.12.2026
>
> Dieses Dokument plant einen Umstieg, der nicht umgesetzt ist. Gebaut ist Stufe 0 mit dem Waveshare 17257 und dem Waveshare Servo Driver HAT. Dort gilt die Verdrahtung aus [[rc-servo-plaene]], Blatt 2 und 3: Der XIAO hängt am USB des Mac und bekommt seine $3{,}3\,\text{V}$ von dort. Den PCA9685 versorgt der HAT selbst über seinen Regler U1 aus der 5-V-Schiene [gemessen 2026-12-13]. Der 3V3-Anschluss des XIAO speist am HAT nur die Pull-ups an SDA und SCL. Abschnitt 3 unten gilt nur für ein einzelnes PCA9685-Board ohne eigenen 3,3-V-Regler.

> **Frage:** Was brauche ich, um auf Joy-IT „Grab-it“ (ROBOT02) umsteigen zu können? (Anhang: `RC-Servo-Roboterarm-Kostenuebersicht.pdf` + Seeed Studio XIAO ESP32-S3)

Fast alles aus der bisherigen Kostenübersicht ($172{,}14\,\text{€}$ Gesamtbestellungen) lässt sich 1:1 weiterverwenden. Auch der **Seeed Studio XIAO ESP32-S3** ist ein guter Ersatz für einen Arduino.

## 1. Was behalten werden kann – und was nicht reicht

**Direkt weiterverwendbar:**

* **Kamera-Setup:** Logitech C270 HD Webcam, Stativhalterung, $2\text{ m}$-USB-Verlängerung und NEEWER TL253A + DS001 Tisch-Kamerastativ.
* **Test- & Messmaterial:** 60 GICO-Holzspielkegel ($24 \times 12\text{ mm}$, 6 Farben) und BRUNNEN DIN-A3-Millimeterblock.
* **Mikrocontroller:** Seeed Studio XIAO ESP32-S3 (USB-C zum PC, $\text{I}^2\text{C}$ zum Servotreiber).

**Was nicht ausreicht:**

* **Waveshare Servo Driver HAT:** Der integrierte $5\text{ V}$-Regler liefert maximal $3\text{ A}$. Die sechs starken Servos des Joy-IT Grab-it ziehen bis zu $2\text{ A}$ pro Motor (zusammen kurzzeitig bis $12\text{ A}$ bei Blockade) – der HAT würde einbrechen oder überhitzen. Zudem wurde das Kit ohne Netzteil (`no PA`) bestellt.
* **2-N-Kraftmesser:** Bei $r = 30\text{ cm}$ Armlänge entsprechen $F = 2\text{ N}$ nur einem Drehmoment von:
  $$M = F \cdot r = 2\text{ N} \cdot 0{,}30\text{ m} = 0{,}60\text{ N}\cdot\text{m} \approx 6{,}1\text{ kg}\cdot\text{cm}$$
  Der Grab-it schafft deutlich mehr. Für Phase 2 daher zusätzlich Gewichte (Becher + Wasser + Küchenwaage) oder einen $10\text{ N}$-Kraftmesser nutzen.

## 2. Einkaufsliste für den Umstieg (ca. $176\text{--}195\,\text{€}$ [gerechnet, Tabelle])

| Bauteil | Empfehlung | Preis ca. | Zweck |
| :---------- | :------------------------ | :---- | :---------------------- |
| **1. Roboterarm-Kit** | Joy-IT „Grab-it“ (ROBOT02) (Pollin $148{,}95\,\text{€}$, Conrad $149\,\text{€}$, Reichelt $169{,}95\,\text{€}$) | $149\,\text{€}$ | Alu-Mechanik, Kugellager, Klaue, $6\times 21{,}5\text{ kg}\cdot\text{cm}$-Servos, Acryl-Grundplatte |
| **2. PWM-Treiberboard** | 16-Kanal-Servotreiber PCA9685 (BerryBase $2{,}80\,\text{€}$ / Reichelt $18{,}80\,\text{€}$) | $3\text{--}19\,\text{€}$ | Trennt $3{,}3\text{ V}$-Logik des ESP32-S3 von der hohen Servo-Lastspannung |
| **3. Starkes Netzteil** | MeanWell GST60A05 Tischnetzteil $5\text{ V} / 6\text{ A}$ (Reichelt $19{,}10\,\text{€}$ / BerryBase) | $19\,\text{€}$ | Sicheres geschlossenes Netzteil; $6\text{ A}$ reichen für sanftes Sortieren leichter Kegel |
| **4. Adapter & Kabel** | DC-Buchse ($5{,}5 \times 2{,}1\text{ mm}$) auf Schraubklemme + Jumper-Kabel + $1{,}0\text{--}1{,}5\text{ mm}^2$ Litze | $5\text{--}8\,\text{€}$ | Verbindung Netzteil $\leftrightarrow$ PCA9685 |

**Spannungshinweis:** Die Grab-it-Servos arbeiten zwischen $5\text{ V}$ und $7{,}4\text{ V}$ (maximales Drehmoment $21{,}5\text{ kg}\cdot\text{cm}$ bei $7{,}4\text{ V}$). Günstige PCA9685-Boards vertragen wegen des Stützkondensators an der Schraubklemme oft maximal $6\text{ V}$. Mit $5\text{ V}$ bzw. $6\text{ V}$ ist man elektrisch auf der sicheren Seite.

## 3. Sichere Verkabelung am Seeed XIAO ESP32-S3

Der XIAO ESP32-S3 bekommt seine Versorgung über USB-C vom PC; die $3{,}3\text{ V}$ für den ESP32-S3 und an seinem Anschluss `3V3` stammen also aus dem USB-Anschluss. Alle GPIO-Pins des **XIAO ESP32-S3** arbeiten mit **$3{,}3\text{ V}$ und sind NICHT $5\text{ V}$-tolerant**. Ein einzelnes PCA9685-Board hat keinen eigenen $3{,}3\text{ V}$-Regler; seine Pull-ups an SDA und SCL hängen an `VCC` [KI-Ergänzung]. Daher `VCC` dieses Boards an `3V3` des XIAO anschließen, nie an $5\text{ V}$:

* XIAO `3V3` $\rightarrow$ PCA9685 `VCC` (Logikspannung des Boards, gespeist aus dem USB des XIAO; gilt nicht für den Waveshare Servo Driver HAT, siehe Hinweis oben)
* XIAO `GND` $\rightarrow$ PCA9685 `GND` (gemeinsame Masse)
* XIAO `D4` (`GPIO 5` / `SDA`) $\rightarrow$ PCA9685 `SDA`
* XIAO `D5` (`GPIO 6` / `SCL`) $\rightarrow$ PCA9685 `SCL`
* Netzteil (`+` / `-`) $\rightarrow$ PCA9685 grüne Schraubklemme (`V+` / `GND`)
* $6\times$ Grab-it-Servos $\rightarrow$ Kanäle `0` bis `5` (Dunkel = `GND`, Rot = `V+`, Hell/Orange = `PWM`)
