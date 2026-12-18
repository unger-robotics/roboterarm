---
title: "Betrieb und Sicherheit mit 30-V-/5-A-Labornetzteil"
frage_nr: 6
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Stromversorgung"
frage: "Habe ein labornetzteil mit Max 30v und 5A"
anhaenge: []
tags:
  - roboterarm
  - labornetzteil
  - stromversorgung
  - sicherheit
  - pca9685
---

# Betrieb und Sicherheit mit 30-V-/5-A-Labornetzteil

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Habe ein Labornetzteil mit max. $30\text{ V}$ und $5\text{ A}$.

> [!note] Stand 14.12.2026
>
> Der Grab-it ist nicht beschafft (Dokument 05). Gebaut ist Stufe 0 mit dem Waveshare 17257: Das Labornetzteil (PeakTech 6225 A) speist über eine Zuleitung mit XT60-Stecker die Klemme VIN des Servo Driver HAT mit $12{,}0\,\text{V}$ und Strombegrenzung $1{,}4\,\text{A}$ (`ANF-HW-03`); der Regler des HAT macht daraus $5\,\text{V}$ für die Servos. Die $6{,}0\text{ V}$ unten gelten nur für ein PCA9685-Board ohne eigenen Regler. Es gelten Dokument 21 und `projekt/rc-servo-plaene.md`.

Ein $30\text{ V} / 5\text{ A}$-Labornetzteil bringt Vorteile: Das separate Tischnetzteil samt Hohlstecker-Adapter entfällt, und gleichzeitig steht ein präzises Messgerät für Phase 2 bereit.

## 1. Geschrumpfte Einkaufsliste
* **Joy-IT „Grab-it“ (ROBOT02)** (ca. $149\,\text{€}$)
* **$1\times$ PCA9685 16-Kanal-PWM-Treiberboard** (ca. $3\text{--}19\,\text{€}$)
* **Kabel:** $4\times$ Jumper-Kabel für die Logikseite (ESP32-S3 $\leftrightarrow$ PCA9685) sowie $2\times$ kräftige Zuleitungen ($\ge 1{,}0\text{--}1{,}5\text{ mm}^2$ Litze) vom Labornetzteil zur grünen Schraubklemme des PCA9685 (keine dünnen Breadboard-Jumperkabel für den Laststrom).

## 2. Spannung & Stromgrenze richtig wählen
* **Optimale Betriebsspannung: $U = 6{,}0\text{ V}$.** Die Grab-it-Servos arbeiten im Bereich $5\text{ V} \le U \le 7{,}4\text{ V}$, während die meisten PCA9685-Boards für $5\text{ V} \text{ bis } 6\text{ V}$ ausgelegt sind.
  * *Tipp für $7{,}4\text{ V}$-Maximalmessung:* Aufschrift des zylindrischen Stützkondensators am PCA9685 prüfen. Steht dort $10\text{ V}$, verträgt `V+` kurzzeitig auch $7{,}4\text{ V}$ (bei getrenntem `VCC` an $3{,}3\text{ V}$). Steht dort $6{,}3\text{ V}$, maximal $6{,}0\text{ V}$ anlegen und $7{,}4\text{ V}$ nur direkt an Plus/Minus des einzelnen Schulterservos einspeisen.
* **Reichen $I_{\max} = 5\text{ A}$?** Ja, für den normalen Sortierbetrieb mit den leichten Holzspielkegeln reichen $5\text{ A}$ aus – vorausgesetzt, die Servos werden über eine **weiche Bewegungsrampe** statt ruckartig gleichzeitig angesteuert. Falls das Netzteil kurz in den Konstantstrommodus (CC) geht, die maximale Verfahrgeschwindigkeit in Software reduzieren.

## 3. Drei Vorteile & Sicherheitsregel am $30\text{ V}$-Gerät

**Vorteile:**

1. **Schutz beim Ersttest (Strombegrenzung):** Beim Zusammenbau und Kalibrieren den Strom auf $1{,}5\text{ A}\text{--}2{,}0\text{ A}$ begrenzen; im normalen Betrieb auf $5{,}0\text{ A}$ erhöhen.
2. **Echte Messdaten für Phase 2:** Direktes Ablesen von Haltestrom, Bewegungsstrom und Leistungsaufnahme $P = U \cdot I$ bei $5{,}0\text{ V}$ vs. $6{,}0\text{ V}$ vs. $7{,}4\text{ V}$.
3. **Saubere Trennung:** XIAO ESP32-S3 hängt per USB-C am PC, Servos am Labornetzteil (gemeinsame Masse `GND` verbinden).

**Wichtige Sicherheitsregel:** Ein versehentlicher Dreh am Spannungsregler zerstört sofort alle sechs Servos. Immer **vor dem Einschalten des Ausgangs** $6{,}0\text{ V}$ einstellen und – falls vorhanden – **Tastensperre (Lock)** sowie **Überspannungsschutz (OVP)** auf ca. $6{,}5\text{ V}$ aktivieren. Für die $7{,}4\text{ V}$-Messung aus Abschnitt 2 die OVP nur für diese Messung knapp über $7{,}4\text{ V}$ setzen.
