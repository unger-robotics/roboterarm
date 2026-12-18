---
title: "Exakte Bestimmung des „Halbmond-Bands“ & Parallaxenkorrektur"
frage_nr: 13
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Messtechnik & Kinematik"
frage: "Ich habe den Test umsetzen 10x fehlerfrei laufen lassen , das Blatt ist dina4. Und A) Waveshare 17257 (4-DOF) – „Das schmale Halbmond-Band“ können wir das noch besser bestimmen"
anhaenge:
  - "IMG_8111.MOV"
  - "2E346D2D-D1A9-40F5-A726-C7AD1B9F8D79.png"
tags:
  - roboterarm
  - arbeitsraum
  - heatmap
  - aruco
  - parallaxe
  - waveshare-17257
---

# Exakte Bestimmung des „Halbmond-Bands“ & Parallaxenkorrektur

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Ich habe den Umsetztest $10\times$ fehlerfrei laufen lassen, das Blatt ist DIN A4. Können wir das „schmale Halbmond-Band“ am Waveshare 17257 (4-DOF) noch genauer bestimmen?  
> **Anhänge:** `IMG_8111.MOV` ($54{,}1\text{ s}$), Setup-Foto (`2E346D2D-D1A9-40F5-A726-C7AD1B9F8D79.png`)

> [!note] Stand 14.12.2026
>
> Der Umsetztest aus der Frage lief vor dem Servotausch vom 13.12.2026. Gemessen erreicht der Arm in Greifhöhe $16\text{ mm}$ nur den Ring $R \approx 154{,}5\text{–}176\text{ mm}$ um die Drehachse $(-2{,}6 \mid -25{,}5)\text{ mm}$, Drehbereich 3 bis 9 Uhr ($180^\circ$). Im Code liegt $y = 0$ auf der Grundlinie $20\text{ mm}$ über der unteren Blattkante (`vision/calibration.py`), nicht an der Blattkante wie in Abschnitt 1. Den Umsetztest `AK-01` mit zehn von zehn zwischen G1 und A1 auf dem Ring beschreibt Dokument 21.

## Beobachtung aus Video & Setup-Foto
* $10\times$ fehlerfreies Umsetzen ist ein Meilenstein; im Video laufen Absenken (`0:18–0:24`), Umsetzen und Abstellen (`0:42–0:50`) sehr reproduzierbar.
* Das Foto zeigt den Elektronik- und Messaufbau: Lochrasterplatine mit XIAO ESP32-S3, Pull-ups, Waveshare HAT, DIN-A4-ArUco-Kalibrierfeld ($297 \times 210\text{ mm}$) mit Graukarten und **ArUco-Marker direkt auf dem Greifer**.
* In der Seitenansicht (`0:18–0:24`) wird der Kegel **von oben mit geöffneten Backen umgriffen** statt rein horizontal angefahren – das entschärft das Schattenproblem erheblich.

## Exakte Bestimmung des Arbeitsraums in 3 Stufen

### 1. Theoretisches Band aus Kinematik & Servo-Grenzen
Auf Greifhöhe $z = z_{\text{greif}} \approx 12\text{--}15\text{ mm}$ (heute $16\text{ mm}$, Stand 13.12.2026) bestimmen vier harte Grenzen die theoretische Kontur auf dem DIN-A4-Blatt ($x \in [-148, +148]\text{ mm}$, $y \in [0, 210]\text{ mm}$):

* Servo-Winkelgrenzen $\theta_1 \in [\theta_{1,\min}, \theta_{1,\max}]$ und $\theta_2 \in [\theta_{2,\min}, \theta_{2,\max}]$ sowie die Kopplungsgrenze des Parallelogramm-Gestänges.
* **Innerer Radius $r_{\min}$:** Minimaler Abstand vor Kollision mit Basis/Schulterservo.
* **Äußerer Radius $r_{\max}$:** Maximaler Abstand, bei dem $z_{\text{greif}}$ noch stabil ohne starkes Nachgeben erreicht wird.
* **Realer Basis-Schwenkbereich $\theta_0$:** Oft ca. $160^\circ\text{--}170^\circ$ statt voller $180^\circ$.

### 2. Experimentelle Vermessung („Workspace-Heatmap“) per Greifer-ArUco-Marker
1. Gleichmäßiges Messraster (z. B. $15\text{ mm}$ oder $20\text{ mm}$ Schrittweite) über alle IK-erreichbaren Punkte legen.
2. Jeden Punkt auf $z_{\text{greif}}$ anfahren, ca. $0{,}4\text{--}0{,}5\text{ s}$ ausschwingen lassen und den Greifer-ArUco-Marker über die Top-Down-Kamera auslesen.
3. Positionsfehler je Punkt berechnen:
   $$e(x, y) = \sqrt{(x_{\text{ist}} - x_{\text{soll}})^2 + (y_{\text{ist}} - y_{\text{soll}})^2}$$
4. **Dreistufige Klassifizierung (Ampel-Karte):**
   * **Grün (sicherer Greifraum):** Erreichbar und $e \le 3\text{ mm}$ (bei $12\text{ mm}$-Kegeln und $\approx 28\text{ mm}$ Backenöffnung praktisch immer fehlerfrei).
   * **Gelb (Ablege-/Randzone):** Erreichbar und $e \in (3\text{ mm}, 6\text{ mm}]$.
   * **Rot (außerhalb):** IK unlösbar, Servo-Limit oder $e > 6\text{ mm}$.

#### Korrektur: Parallaxe des erhöhten Greifer-Markers
Da der ArUco-Marker auf Höhe $h_{\text{marker}}$ über dem DIN-A4-Blatt ($z = 0$) klebt und die Kamera auf Höhe $H_{\text{cam}}$ hängt, projiziert die Perspektive ihn nach außen verschoben. Relativ zum Kamera-Lotpunkt $(x_c, y_c)$ auf dem Blatt korrigiert der Strahlensatz die Position zu:

$$x_{\text{real}} = x_c + (x_{\text{proj}} - x_c) \cdot \left(1 - \frac{h_{\text{marker}}}{H_{\text{cam}}}\right)$$

$$y_{\text{real}} = y_c + (y_{\text{proj}} - y_c) \cdot \left(1 - \frac{h_{\text{marker}}}{H_{\text{cam}}}\right)$$

Alternativ liefert `cv2.solvePnP` mit kalibrierter Kamera die 3D-Höhe direkt mit.

### 3. Realer Kegel-Stresstest entlang der Grenzen
Entlang fünf Richtungen ($0^\circ$, $\pm 45^\circ$, $\pm 75^\circ$) den Kegel schrittweise nach innen ($r_{\min}$) und außen ($r_{\max}$) versetzen, bis der reale Greifvorgang scheitert, und die Grenzlinie als Overlay auf das DIN-A4-Foto zeichnen.
