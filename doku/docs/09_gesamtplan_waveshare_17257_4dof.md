---
title: "Gesamtplan: Waveshare 17257 (4-DOF-Arm)"
frage_nr: 9
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Gesamtplan"
frage: "Erstelle genauso einen Gesamtplan für Waveshare 17257 4-DOF-Arm"
anhaenge: []
tags:
  - roboterarm
  - gesamtplan
  - waveshare-17257
  - 4-dof
  - esp32s3
---

# Gesamtplan: Waveshare 17257 (4-DOF-Arm)

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Erstelle genauso einen Gesamtplan für Waveshare 17257 4-DOF-Arm.

> **Stand 13.12.2026:** Dieses Dokument ist der ursprüngliche Plan und bleibt als solcher stehen. Gebaut ist der Arm an sechs Stellen anders. Es gelten Dokument 21 (Messwerte im Code) und Dokument 17 (Anforderungen).
>
> * **Servos:** Der MG90S an Achse 1 (Unterarm) ist am 13.12.2026 gegen einen MG996R getauscht. Am Arm sitzen jetzt $2\times$ MG996R (Kanal 0 Drehachse, Kanal 1 Unterarm) und $2\times$ MG90S (Kanal 2 Oberarm, Kanal 3 Greifer) statt $1\times$ und $3\times$. Die Wege $(r, z)$ in Phase 3 steuern also ein MG996R und ein MG90S.
> * **Versorgung:** $12{,}0\,\text{V}$ mit Strombegrenzung $1{,}4\,\text{A}$ (seit 11.12.2026, `ANF-HW-03`) statt $9{,}0\,\text{V}$ mit $0{,}8\,\text{A}$ oder $2{,}0\,\text{A}$ in Regel 1 und 3. Die Zuleitung hat einen XT60-Stecker vor der Klemme VIN.
> * **Steuerung:** XIAO ESP32-S3 Plus; die beiden Pull-ups mit $4{,}7\,\text{k}\Omega$ nach `3V3` sind eingebaut.
> * **Logikversorgung:** Den PCA9685 speist der Regler U1 des HAT mit $3{,}3\,\text{V}$. Pin 1 („3.3V“) des HAT hat keine Verbindung zu VDD des PCA9685 [gemessen 2026-12-13]; der Anschluss `3V3` des XIAO speist nur die Pull-ups an SDA und SCL. Die erste Zeile der Tabelle in Abschnitt 3 gilt so nicht (Blatt 3 in `projekt/rc-servo-plaene.md`).
> * **Kinematik:** Gemessene Tabellen je Achse (Pulsbreite zu Winkel) statt der Formeln in Phase 3; die Drehachse liegt bei $(-2{,}6 \mid -25{,}5)\,\text{mm}$ im Feld des Kalibrierblatts.
> * **Messungen:** Es gelten die Verfahren M1 bis M3 in Dokument 20 statt Phase 2 (Kamera und 10 Anfahrten statt 20 Filzstiftpunkten). Der $2\,\text{N}$-Kraftmesser passt zu den MG90S; für Achse 1 mit dem MG996R ist der Messbereich vor M1 zu prüfen (`ANF-AUF-02` in Dokument 17).

## 1. Noch zu bestellen (Rest-Einkaufsliste)

**Gesamtkosten für weitere Hardware: $0\,\text{€}$.**  
Alle Kernkomponenten sind bereits vorhanden. Das Waveshare-Kit enthält neben der Alu-Mechanik und den 4 Servos ($1\times$ MG996R, $3\times$ MG90S) bereits den **Waveshare Servo Driver HAT** (PCA9685, $\text{I}^2\text{C}$-Adresse `0x40`, inkl. eingebautem $5\text{ V} / 3\text{ A}$-DC-DC-Wandler).

*(Kleinkram aus dem Fundus: Moosgummi/Isolierband für Greifbacken, dünner Filzstift, ggf. zwei $4{,}7\text{ k}\Omega$-Widerstände als $\text{I}^2\text{C}$-Pull-ups, Gewicht/Klebeband zum Beschweren der Grundplatte.)*

## 2. Vollständiges Hardware-Setup

| Bereich | Komponenten | Status |
| :---------- | :---------------------------------------- | :---------- |
| **Roboterarm** | Waveshare 17257 (4-DOF Vollaluminium, $1\times$ MG996R + $3\times$ MG90S, Metallgreifer) | Vorhanden |
| **Treiber** | Waveshare Servo Driver HAT (PCA9685, `0x40`, inkl. $5\text{ V} / 3\text{ A}$-DC-DC-Wandler) | Im Kit enthalten |
| **Steuerung** | Seeed Studio XIAO ESP32-S3 (per USB-C am PC) | Vorhanden |
| **Stromversorgung** | Labornetzteil (max. $30\text{ V} / 5\text{ A}$) + Kabel/Adapter | Vorhanden |
| **Kamera-Setup** | Logitech C270 HD Webcam, Stativhalterung, $2\text{ m}$-USB-Verlängerung, NEEWER TL253A + DS001 | Vorhanden |
| **Arbeits- & Messmittel** | 60 Holzspielkegel ($24 \times 12\text{ mm}$, 6 Farben), DIN-A3-Millimeterblock, $2\text{ N}$-Kraftmesser | Vorhanden |

## 3. Verkabelungs- & Sicherheitsplan

| Quelle | Ziel am Waveshare Servo Driver HAT | Hinweis |
| :-------------- | :--------------------- | :-------------------------- |
| **XIAO `3V3`** | **Pin 1 (`3.3V`)** oder $\text{I}^2\text{C}$-Pad **`VCC`** | Versorgt $3{,}3\text{ V}$-Logik. Niemals an `5V` (Pin 2/4)! |
| **XIAO `GND`** | **Pin 6 (`GND`)** oder $\text{I}^2\text{C}$-Pad **`GND`** | Gemeinsame Masse zwingend nötig |
| **XIAO `D4` (`GPIO 5`)** | **Pin 3 (`SDA`)** oder $\text{I}^2\text{C}$-Pad **`SDA`** | $\text{I}^2\text{C}$-Datenleitung |
| **XIAO `D5` (`GPIO 6`)** | **Pin 5 (`SCL`)** oder $\text{I}^2\text{C}$-Pad **`SCL`** | $\text{I}^2\text{C}$-Taktleitung |
| **Labornetzteil `+` (rot)** | **Grüne Schraubklemme `VIN`** | Eingang für DC-DC-Wandler (erlaubt: $6\text{ V}\text{--}12\text{ V}$) |
| **Labornetzteil `-` (schwarz)** | **Grüne Schraubklemme `GND`** | Masse der Servo-Versorgung |
| **$4\times$ Waveshare-Servos** | **Kanäle `0` bis `3`** | Braun = `GND`, Rot = `V+`, Gelb/Orange = `PWM` |

**Die 4 Sicherheitsregeln:**

1. **Eingangsspannung $9{,}0\text{ V}$ empfohlen** (zulässig $6\text{ V}\text{--}12\text{ V}$, niemals $> 12\text{ V}$). Bei $9{,}0\text{ V}$ arbeitet der DC-DC-Wandler stabil und kühler als bei $12\text{ V}$.
2. **Kein $5\text{ V}$-Rückstrom zum PC:** Pin 2/4 (`5V`) des HAT niemals mit `5V`/`VBUS` des XIAO verbinden, solange der XIAO per USB-C am PC hängt.
3. **Strombegrenzung am Labornetzteil:** Da der Wandler von $9\text{ V}$ auf $5\text{ V}$ regelt, entsprechen $P = 5\text{ V} \cdot 3\text{ A} = 15\text{ W}$ am Eingang nur:
   $$I_{\text{in}} \approx \frac{15\text{ W}}{9\text{ V} \cdot \eta} \approx 1{,}8\text{ A} \quad (\text{bei } \eta \approx 0{,}9)$$
   * Kalibrieren & Ersttest: **$9{,}0\text{ V} / 0{,}8\text{ A}$**
   * Normalbetrieb: **$9{,}0\text{ V} / 2{,}0\text{ A}$**
4. **$\text{I}^2\text{C}$-Pull-ups:** Falls `0x40` beim Scan nicht erscheint, interne Pull-ups aktivieren oder zwei $4{,}7\text{ k}\Omega$-Widerstände von `SDA`/`SCL` gegen `3V3` setzen.

## 4. 4-Phasen-Fahrplan (4-DOF-spezifisch)

* **Phase 1 (Mechanik & Aufbau):** Alle 4 Servos vor dem Verschrauben auf $90^\circ$ zentrieren; Logitech C270 wegen der kürzeren Reichweite des Arms ($15\text{--}18\text{ cm}$) für maximale Pixeldichte etwas tiefer ausrichten; Greifer-Schließwinkel in Software begrenzen, damit der kleine MG90S nicht brummend aufläuft.
* **Phase 2 (Messungen):** Der vorhandene **$2\text{ N}$-Kraftmesser** passt zu den kleinen MG90S-Servos ($\approx 1{,}8\text{--}2{,}2\text{ kg}\cdot\text{cm}$). Messen von $M = F \cdot r$, Durchbiegung unter $20\text{ g} / 50\text{ g}$, Backlash, Wiederholgenauigkeit ($20\times$ Filzstift) und Leistungsprofil $P = U \cdot I$.
* **Phase 3 (Kinematik & Koordinaten):**
  * **Parallelogramm-Gestänge:** Greifer bleibt bauartbedingt horizontal parallel zum Tisch.
  * Basisdrehung $\theta_0 = \operatorname{atan2}(y, x)$; die beiden seitlichen MG90S steuern $(r, z)$.
  * Zweistufige Anflugstrategie (z. B. erst $r - 25\text{ mm}$ oder von oben über den Kegel absenken), plus 2D-Homographie (`cv2.findHomography`).
* **Phase 4 (Objekterkennung, KI & Erklärbarkeit):**
  * Baseline: OpenCV-HSV-Segmentierung der 6 Farben.
  * KI-Mehrwert speziell für 4 DOF: Da der horizontale Greifer vordere Kegel umstoßen könnte, plant das multimodale LLM anhand von Set-of-Mark-Bildern per Function Calling eine **kollisionsfreie Sortierreihenfolge** (erst vordere/freistehende Kegel wegräumen).
  * Erklärbarkeit: Live-Debug-Fenster + gezielte Stresstests.
