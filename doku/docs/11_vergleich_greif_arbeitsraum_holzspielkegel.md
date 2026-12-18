---
title: "Vergleich der Greif-Arbeitsräume für Holzspielkegel"
frage_nr: 11
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Geometrie & Kinematik"
frage: "Vergleiche den Greif Arbeitsraum aller drei Wege für holzspielkegel"
anhaenge: []
tags:
  - roboterarm
  - arbeitsraum
  - geometrie
  - holzspielkegel
  - vergleich
---

# Vergleich der Greif-Arbeitsräume für Holzspielkegel

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Vergleiche den Greif-Arbeitsraum aller drei Wege für Holzspielkegel.

> [!note] Stand 13.12.2026
>
> Die Werte unten sind Schätzungen vom 12.12.2026. Gemessen erreicht der Waveshare 17257 in Greifhöhe $16\text{ mm}$ (statt $z \approx 12\text{ mm}$) nur den Ring $R \approx 154{,}5\text{–}176\text{ mm}$ um die Drehachse, Drehbereich 3 bis 9 Uhr ($180^\circ$). Das sind $\approx 112\text{ cm}^2$, also $\approx 9\,\%$ von A3 [gerechnet, Formel unten]. Es gilt Dokument 21. Das Sichtfeld der C270 gibt Logitech mit $60^\circ$ an, ohne Bezugsrichtung (`hardware/rc-servo-stueckliste.md`), nicht mit $\approx 55^\circ$ wie in Abschnitt 3.

Maßgeblich für die Holzspielkegel ($24 \times 12\text{ mm}$, 6 Farben) ist nicht die maximale Reichweite in der Luft, sondern der effektive **Greif-Arbeitsraum auf Tischniveau** ($z \approx 12\text{ mm}$) – inklusive Platz für 6 separate Ablagezonen auf einem DIN-A3-Blatt ($42 \times 29{,}7\text{ cm}$, Fläche $A_{\text{A3}} = 1247{,}4\text{ cm}^2$).

Die nutzbare Kreisringsektor-Fläche bei Basis-Schwenkwinkel $\Delta\theta$ (im Bogenmaß) und innerem/äußerem Greifradius $r_{\min}, r_{\max}$ ergibt sich allgemein zu:
$$A_{\text{ring}} = \frac{\Delta\theta}{2}\left(r_{\max}^2 - r_{\min}^2\right)$$

## 1. Direkter Vergleich auf Tischniveau

| Kriterium (auf Tischniveau) | Waveshare 17257 (4-DOF) | Joy-IT Grab-it (ROBOT02) | Waveshare RoArm-M3-S |
| :--------------- | :------------ | :--------------- | :----------------- |
| **Basis-Drehwinkel** | ca. $180^\circ$ | $180^\circ$ | volle $360^\circ$ |
| **Max. Reichweite (Datenblatt)** | ca. $20\text{--}26\text{ cm}$ | ca. $30\text{ cm}$ | bis $56\text{ cm}$ Radius ($112\text{ cm}\,\varnothing$); offen: Dokument 10 nennt $\approx 50\text{ cm}$, Datenblatt prüfen |
| **Greif-Ring, geschätzt ($r_{\min}$ bis $r_{\max}$)** | $\approx 9\text{--}19\text{ cm}$ *(nur horizontal)* | $\approx 11\text{--}24\text{ cm}$ *(senkrecht)*<br>bis $\approx 29\text{ cm}$ *(leicht schräg)* | $\approx 13\text{--}43\text{ cm}$ *(senkrecht)*<br>bis $\approx 50\text{ cm}$ *(schräg)* |
| **Nutzbare Ring-Tiefe ($r_{\max} - r_{\min}$)** | ca. $10\text{ cm}$ | ca. $13\text{ cm}$ (senkrecht) | ca. $30\text{ cm}$ (senkrecht) |
| **Nutzbare Tischfläche** | ca. $440\text{ cm}^2$ ($\approx 35\,\%$ von A3) | ca. $715\text{ cm}^2$ senkrecht ($\approx 57\,\%$ A3)<br>ca. $1130\text{ cm}^2$ schräg ($\approx 91\,\%$ A3) [gerechnet, $r = 11\text{--}29\text{ cm}$] | ca. $2600\text{ cm}^2$ Halbkreis ($> 2\times$ A3)<br>$> 5200\text{ cm}^2$ bei $360^\circ$ |
| **Greifrichtung** | Nur waagerecht (Parallelogramm) | Senkrecht von oben + drehbar | Senkrecht von oben + $360^\circ$ drehbar |
| **Mindestabstand zwischen Kegeln** | ca. $4\text{--}5\text{ cm}$ + freie Anflugschneise | ca. $3\text{--}4\text{ cm}$ | ca. $2{,}5\text{--}3\text{ cm}$ |
| **Umgefallene Kegel ($12\text{ mm}\,\varnothing$)** | Sehr schwierig / kaum greifbar | Gut greifbar (mit Moosgummi) | Sehr gut greifbar (drehbar + Kraftregelung) |

## 2. Praktische Bedeutung für das Sortier-Layout

* **A) Waveshare 17257 (4-DOF) – „Das schmale Halbmond-Band“:** Nutzbare Tiefe nur ca. $10\text{ cm}$ ($r \in [9, 19]\text{ cm}$). Durch das horizontale Schieben entsteht ein Schattenproblem (ein Kegel bei $r = 12\text{ cm}$ blockiert einen dahinterstehenden bei $r = 17\text{ cm}$). Realistisch laufen ca. 6–10 locker aufgestellte Kegel sauber durch.
* **B) Joy-IT „Grab-it“ (ROBOT02) – „Maßgeschneidert für DIN A3“:** Das senkrechte Abklappen der ca. $10\text{ cm}$ langen Klaue reduziert den senkrechten Radius auf $11\text{--}24\text{ cm}$. Zentrale Pick-Zone ($15 \times 20\text{ cm}$) senkrecht greifbar + 6 Ablagezonen an den äußeren $180^\circ$-Flanken (bis $27\text{ cm}$).
* **C) Waveshare RoArm-M3-S – „Arbeitsraum größer als das Kamerabild“:** Durch die $360^\circ$-Basis bleibt das gesamte DIN-A3-Feld als Pick-Zone frei; alle 6 Farbbehälter können seitlich/hinten außerhalb des Sichtfelds stehen. Wegen $\pm 5\text{ mm}$ Wiederholgenauigkeit bei voller Streckung sollte die Pick-Zone im Kernbereich $r \in [15, 35]\text{ cm}$ liegen; eine Greiferöffnung von $28\text{--}30\text{ mm}$ zentriert einen $12\text{ mm}$-Kegel auch bei $\pm 4\text{ mm}$ Fehler sicher.

## 3. Zusammenspiel mit der Logitech C270 HD ($720\text{p}$, $\approx 55^\circ$ Bilddiagonale)

Die $55^\circ$ über die Bilddiagonale sind gewählt und passen zu den Höhenmessungen am Aufbau. Logitech selbst nennt $60^\circ$ auf der Supportseite und $30^\circ$ auf der Produktseite, jeweils ohne Bezugsrichtung (Quellen in der Stückliste, Stand 2026-12-14).

* **Waveshare 17257:** Niedrige Montagehöhe ($40\text{--}45\text{ cm}$) $\rightarrow$ sehr hohe Pixeldichte pro Kegel.
* **Joy-IT Grab-it:** Montagehöhe ca. $55\text{--}65\text{ cm}$ (genug Abstand über der max. Armhöhe von $42\text{ cm}$), Auflösung für 6 Farben noch sauber ausreichend.
* **RoArm-M3-S:** Kamera deckt nur die zentrale Pick-Zone (A4–A3) mit hoher Schärfe ab; Ablagezonen liegen als feste Koordinaten außerhalb des Kamerafelds.
