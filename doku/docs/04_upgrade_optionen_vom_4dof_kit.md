---
title: "Upgrade-Optionen ausgehend vom 4-DOF-Metall-Arm-Kit"
frage_nr: 4
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Hardware-Vergleich"
frage: "Ich habe den 4-DOF Metall-Arm-Kit und möchte auf was besseres umsteigen"
anhaenge: []
tags:
  - roboterarm
  - upgrade
  - joy-it
  - roarm-m3-s
  - lerobot
  - so101
---

# Upgrade-Optionen ausgehend vom 4-DOF-Metall-Arm-Kit

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Ich habe das 4-DOF-Metall-Arm-Kit und möchte auf etwas Besseres umsteigen.

> [!warning] Werte ohne Quelle
>
> Preise, Drehmomente, Reichweiten und Spielangaben in diesem Dokument stammen aus der Chat-Antwort vom 12.12.2026 und haben keine Quelle [Stand 14.12.2026]. Sie sind Schätzungen, keine Belege: vor einem Kauf oder Zitat beim Händler oder im Datenblatt nachsehen. Der Preis des SO(101)-Komplettsets steht in den Dokumenten je nach Händler und Ausstattung zwischen $310$ und $350\,\text{€}$ (Dokument 04, 14, 15, 16, 17 und 20).

Das vorhandene 4-DOF-Kit ist als Ausgangspunkt sogar ein Vorteil: Seine Grenzen (kleine MG90S-Servos, Spiel, fehlendes kippbares Handgelenk) lassen sich direkt dokumentieren und dem Upgrade gegenüberstellen.

## Die 3 Upgrade-Optionen im Vergleich

| Option | Antrieb & Mechanik | Freiheitsgrade & Traglast | Besonderheit fürs Projekt | Preis & Händler |
| :--------- | :--------------- | :--------- | :----------------- | :--------- |
| **Joy-IT „Grab-it“ (ROBOT02)** | Klassische PWM-RC-Servos ($6\times 21{,}5\text{ kg}\cdot\text{cm}$, Metallgetriebe), Alu-U-Winkel, kugelgelagert | 5 DOF + Greifer, ca. $30\text{ cm}$ Reichweite | $100\,\%$ treu zur Aufgabenstellung (RC-Servos + Montagekit + Mikrocontroller); inkl. Grundplatte | $148{,}95\,\text{€}$ (Pollin) · $149{,}00\,\text{€}$ (Conrad) · $162{,}90\,\text{€}$ (Botland) · $169{,}95\,\text{€}$ (Reichelt) |
| **Waveshare RoArm-M3-S** | Serielle Bus-Servos ($7\times$ ST3215, bis $30\text{ kg}\cdot\text{cm}$, 12-Bit-Magnetencoder), Direktantrieb, ESP32 | 5+1 DOF, $360^\circ$-Basis, $0{,}2\text{ kg}$ bei $0{,}5\text{ m}$ | Echte Positions-, Last- und Stromrückmeldung; vormontiert inkl. $12\text{ V}$-Netzteil | $279{,}90\,\text{€}$ (BerryBase) |
| **LeRobot SO(101) Kit** | Serielle Bus-Servos (High-Torque), 3D-gedruckte Kunststoff-Struktur | 6 DOF (Follower-Arm) | Open-Source-Standard für KI / Imitation Learning (Hugging Face LeRobot) | ab $210{,}00\,\text{€}$ (Einzelarm, autodiscovery.eu) · Komplettsets ab ca. $329\,\text{€}$ |

*(Hinweis: Der kleinere 4-DOF-Bruder **Waveshare RoArm-M2-S** für ca. $210\text{--}240\,\text{€}$ hat schlechte Verfügbarkeit und ebenfalls kein kippbares Handgelenk.)*

## Einordnung der Stufen

1. **Die sicherste Wahl – Joy-IT Grab-it (ROBOT02, ca. $149\,\text{€}$):**
   * Durchgängig kräftige Standard-Metallgetriebe-Servos, spielfreiere Kugellager und ein vollwertiges Handgelenk zum senkrechten Greifen.
   * Passt zu $100\,\%$ zur Aufgabenstellung (klassisches RC-Servo-Montagekit).
   * Zusatzkosten: $6\text{ V}$-Netzteil ($\approx 15\text{--}20\,\text{€}$), Mikrocontroller, PCA9685-Board ($\approx 5\text{--}10\,\text{€}$), sofern noch nicht vorhanden.
2. **Sensor-Feedback & Robotik-Niveau – Waveshare RoArm-M3-S (ca. $280\,\text{€}$):**
   * Klassische RC-Servos sind „blind“; serielle Bus-Servos melden Ist-Winkel, Drehmoment/Last, Spannung, Strom und Temperatur live an Python zurück.
   * Da der Arm vormontiert ist und Bus-Servos nutzt, vorab prüfen, ob er zur Aufgabe mit RC-Servos passt.
   * Praktisch keine Zusatzkosten (Netzteil, ESP32 und Montagezubehör liegen bei).
3. **Nicht empfehlenswert – Arduino TinkerKit Braccio (ab ca. $286\,\text{€}$):**
   * Besteht aus Kunststoff, biegt sich stärker durch und schafft voll ausgestreckt nur ca. $150\text{ g}$ Traglast. Für weniger Geld bietet der Grab-it Aluminium, und für denselben Preis liegt der RoArm-M3-S technisch weit darüber.
