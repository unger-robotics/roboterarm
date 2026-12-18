---
title: "DC-DC-Wandler: Standard-PCA9685 vs. Waveshare Servo Driver HAT"
frage_nr: 7
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Elektronik"
frage: "Hat der servoTreiber kein dcdc wandler wo ich mit 12v reingehe"
anhaenge: []
tags:
  - roboterarm
  - pca9685
  - waveshare
  - dcdc-wandler
  - stromversorgung
---

# DC-DC-Wandler: Standard-PCA9685 vs. Waveshare Servo Driver HAT

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Hat der Servotreiber keinen DC-DC-Wandler, wo ich mit $12\text{ V}$ reingehe?

> [!note] Stand 14.12.2026
>
> Gebaut ist der Weg über den Waveshare Servo Driver HAT: $12{,}0\,\text{V}$ mit Strombegrenzung $1{,}4\,\text{A}$ an VIN, der Regler des HAT liefert $5\,\text{V}$ für die Servos (`ANF-HW-03`, Dokument 21). Ein Standard-PCA9685-Board und die Notlösung unten sind nicht eingebaut.

**Nein** – das normale **PCA9685-Servotreiber-Board** hat **keinen** eingebauten DC-DC-Wandler.

## Der entscheidende Unterschied zwischen beiden Boards

* **Standard-PCA9685-Board (für den Grab-it empfohlen):** Die Spannung an der grünen Schraubklemme (`V+`) wird **1:1 direkt an alle Servos durchgereicht** (dazwischen sitzen nur Verpolschutz und Stützkondensator). Bei $U = 12\text{ V}$ werden sofort alle sechs Grab-it-Servos (zulässig: $5\text{ V} \text{ bis } 7{,}4\text{ V}$) und meist auch der Board-Kondensator zerstört.
* **Waveshare Servo Driver HAT (aus dem 4-DOF-Kit):** Dieses Board hat einen eingebauten DC-DC-Abwärtswandler ($6\text{ V}\text{--}12\text{ V}$ Eingang $\rightarrow$ feste $5\text{ V}$ Ausgang). Genau dieser Regler ist aber der Flaschenhals für große Servos: Er liefert maximal $I_{\max} = 3\text{ A}$ ($P_{\max} = 5\text{ V} \cdot 3\text{ A} = 15\text{ W}$) und begrenzt die Spannung fest auf $5\text{ V}$.

## Konsequenz für das $30\text{ V} / 5\text{ A}$-Labornetzteil
Ein zusätzlicher DC-DC-Wandler ist nicht nötig, da das Labornetzteil direkt regelt:

1. Am Labornetzteil direkt **$6{,}0\text{ V}$** einstellen ($1{,}5\text{--}2{,}0\text{ A}$ beim Ersttest, später $5{,}0\text{ A}$).
2. Direkt auf die grüne Schraubklemme (`V+` / `GND`) des Standard-PCA9685-Boards gehen.

*(Notlösung ohne neues PCA9685-Board: Den Waveshare HAT nur für PWM-Signale und gemeinsame Masse `GND` nutzen und die roten/schwarzen Stromleitungen der Servos komplett getrennt über Wago-Klemmen aus dem $6\text{ V}$-Labornetzteil speisen. Ein separates PCA9685-Board für ca. $3\,\text{€}$ ist aber deutlich sauberer.)*
