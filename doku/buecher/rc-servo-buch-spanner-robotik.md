---
titel: "RC-Servo-Roboterarm – Buchauszug Spanner: RC-Servo und Roboterarm"
typ: buchauszug
tags: [roboterarm, rc-servo, pwm, pca9685, freiheitsgrad]
verwandt: ["[[rc-servo-anforderungen]]", "[[rc-servo-code-regeln]]", "[[rc-servo-aufgabe-oszillator]]"]
status: entwurf
---

# RC-Servo-Roboterarm – Buchauszug Spanner: RC-Servo und Roboterarm

**KI:** Claude Opus 5.5 · **Version:** 2026-12-03

> [!warning] Herkunft und Stand dieser Notiz
>
> Am 14.12.2026 aus dem Nachbarprojekt übernommen; die Notiz hat den Stand der Zeile oben und wird hier nicht fortgeschrieben. Marken wie A5, B2, E4, F7, O5, R6 oder T1 verweisen auf die frühere Notiz `rc-servo-anforderungen`, die es in diesem Repo nicht gibt. Heute gilt Dokument 17: F1 bis F14 heißen `ANF-FW-01` bis `ANF-FW-14`, B7 heißt `ANF-FW-15`, R6 ist `ANF-HW-03`; die gemessenen Werte stehen in Dokument 21. Die Regeln C1 bis C42 stehen in der Fassung der Code-Regeln vor Commit ef69f02 (`git show ef69f02^:doku/projekt/rc-servo-code-regeln.md`).

> [!note] Abweichungen vom heutigen Stand (14.12.2026)
>
> - An Achse 1 sitzt seit dem 13.12.2026 ein MG996R statt des MG90S; die Aussagen zum MG90S gelten heute für Achse 2 und den Greifer ([[rc-servo-stueckliste]]).
> - „Waveshare (o. J.)“ ist die Datei `datenblatt/Waveshare_17257_Robot_Arm_Datenblatt.pdf`, eine Zusammenstellung ohne Verfasser und Datum, keine Unterlage von Waveshare. Die Angaben daraus (\qtyrange{0,5}{2,5}{\milli\second}, \qty{3}{\ampere}, \qty{2,5}{\ampere}) sind deshalb nicht belegt. Den HAT beschreibt das Waveshare-Wiki (Quellen der Stückliste).
> - Gemessen ergeben \qty{52}{\micro\second} an Achse 0 und 2 etwa \qtyrange{4,4}{4,7}{\degree} ([[rc-servo-aufgabe-oszillator]], Kasten oben); das passt zu \qty{90}{\degree} je Millisekunde.
> - Die Stellen zu \qty{1,4}{\ampere} und zu `F_OSZ_HZ` sind im Text berichtigt.

## Leitfrage und Einordnung

**Leitfrage:** Wie arbeitet ein RC-Servo, und was unterscheidet einen Servoarm von einem Industrieroboterarm?

Gebraucht für Z3, den Ergebnisbericht nach D5, und für die Umrechnung von Winkel in Pulsbreite (F2, O5). Die Nummern stehen in [[rc-servo-anforderungen]] (03.12.2026) und [[rc-servo-code-regeln]] (03.12.2026).

## Was das Buch sagt

**Kapitel 6, Aktoren:**

- Ein Servo besteht aus Elektronik, Gleichstrommotor und Potentiometer. Das Potentiometer meldet die Stellung der Achse, die Elektronik vergleicht sie laufend mit dem Steuersignal. So entsteht ein **Regelkreis**, und der Servo hält seine Stellung genau (Spanner 2019, S. 62).
- Die Stellung steckt in der Länge eines Pulses, der etwa alle \qty{20}{\milli\second} kommt. Die Periode muss nicht genau stimmen, weil nur die Pulsbreite die Information trägt: \qty{1,5}{\milli\second} ist die Mitte, \qtyrange{1}{2}{\milli\second} sind die Endausschläge. Manche Hersteller weichen davon ab, auch die Drehrichtung ist nicht einheitlich (Spanner 2019, S. 62–63, Abb. 6.5).
- Servos sollten eine eigene Versorgung mit gemeinsamer Masse haben, weil eine gemeinsame Quelle für Servo und Steuerung Zittern oder das Anfahren extremer Stellungen auslösen kann. Über den Stellbereich hinaus kann ein Servo Schaden nehmen (Spanner 2019, S. 63).
- Für mehrere Servos empfiehlt das Buch ein Treiberboard mit PCA9685, weil sechs gleichzeitig laufende Servos mit je bis zu \qty{500}{\milli\ampere} zusammen \qty{3}{\ampere} ziehen; nur wenn nie alle zugleich laufen, reicht eine schwächere Versorgung (Spanner 2019, S. 66).

**Kapitel 8, Kameras:** Für die Leitfrage bleibt nur: `fswebcam` passt eine nicht unterstützte Auflösung ohne Fehler an (Spanner 2019, S. 109).

**Kapitel 14, Roboterarme:**

- Jedes Gelenk ist ein **Freiheitsgrad** (DOF). Die Komplexität der Ansteuerung wächst weit überproportional mit der Zahl der Aktoren. Weil jeder Freiheitsgrad oft noch einen eigenen Positionssensor oder Encoder braucht, ist schon ein Arm mit mehreren Freiheitsgraden aufwendig (Spanner 2019, S. 236).
- Der **Arbeitsbereich** ist der Raum, den der Greifer erreicht; er hängt von Winkelgrenzen und Armlängen ab. Industrieroboter unterscheiden sich nach Nutzlast, Arbeitsbereich, Präzision und Tempo (Spanner 2019, S. 236).
- Servoarme lassen sich gut steuern, weil sich jeder Servo genau positionieren lässt. Ein Arm mit Getriebemotoren hat dagegen keine absolute Position und fährt nur nach Laufzeit (Spanner 2019, S. 241–242).

## Was daraus für das Projekt folgt

Die Tabelle überträgt die Aussagen auf Anforderungen und Code-Regeln:

| Aussage im Buch | Bezug | Folge für Code oder Messung [KI-Ergänzung] |
|:-------------|:-----|:------------------------------------|
| Regelkreis im Servo; nur drei Leitungen (S. 62–63) | M4, B3, M5 | Der Istwert bleibt im Servo, die Firmware kennt nur den Sollwert. Lage und Streuung misst M4 von außen; ein blockierter Servo zeigt sich nur am Strom am PeakTech (B3, M5). |
| Pulsbreiten weichen je Hersteller ab (S. 62, 67) | F2, F3, O5 | Die Datenblätter widersprechen sich: Waveshare nennt für beide Servos \qtyrange{0,5}{2,5}{\milli\second} für $\pm\qty{90}{\degree}$ (Waveshare o. J., S. 2), das MG90S-Blatt etwa \qtyrange{1}{2}{\milli\second} (MG90S datasheet o. J.), anzado für den MG996R $\pm\qty{60}{\degree}$ (anzado GmbH o. J.). Es entscheidet die Messung nach O5; die Endanschläge nach F3 liegen innerhalb des gemessenen Bereichs. |
| Eigene Versorgung, gemeinsame Masse (S. 63) | R6, R12, A2 | So aufgebaut. Die PCA-Logik hängt an der 5-V-Schiene (R12), ein Einbruch trifft also auch sie; deshalb die Schiene am Oszilloskop (M5). |
| Sechs Servos brauchen \qty{3}{\ampere} (S. 66) | F4, R7, O12 | Der Regler des HAT liefert höchstens \qty{3}{\ampere} für alle Servos zusammen (Waveshare o. J., S. 1). Für den Blockierstrom des MG996R nennt das Händlerblatt \qty{2,5}{\ampere} bei \qty{6}{\volt} (anzado GmbH o. J.), Tower Pro \qty{1,4}{\ampere} ohne Spannung ([[rc-servo-stueckliste]], Absatz „Strombedarf“). Die \qty{1,4}{\ampere} der Stückliste in Zeile R7 sind dagegen die Strombegrenzung des Netzteils (heute `ANF-HW-03`), kein Kennwert des Servos. Darum fährt nach F4 nur eine Achse zur Zeit. |
| Industrieroboter: Nutzlast, Bereich, Präzision, Tempo (S. 236) | Z3, M2, M4, M7 | Der Ergebnisbericht vergleicht Tragfähigkeit (M2), Wiederholgenauigkeit (M4) und Zeit je Kegel (M7); als Zusatz kommt der Arbeitsbereich (O9) dazu, der in Z3 kein Kennwert ist. |
| Beispielprogramm springt mit `time.sleep()` (S. 239–240) | F4, C24 | Nicht übernehmen: Ein Sprung ohne Rampe zieht Anlaufstrom, und während des Wartens kommt kein Stopp an. |

## Beispiel: Wie lang wird der Puls wirklich?

Die Idee: Der PCA9685 teilt jede Periode in 4096 Schritte. Die Pulsbreite ist der Zählwert mal der Dauer eines Schritts. Das Buch rechnet so für \qty{0,5}{\milli\second} bei \qty{50}{\hertz}: $50 \cdot 0{,}0005 \cdot 4096 = 102{,}4$ Schritte (Spanner 2019, S. 67).

Größen: Zählwert $z$ ohne Einheit, Wiederholfrequenz $f$ in \unit{\hertz}, Pulsbreite $t_\mathrm{p}$ in \unit{\second}. Die Firmware gibt für \qty{1500}{\micro\second} den Zählwert $z = 307$ aus; gemessen wurden \qty{51,7259}{\hertz} statt \qty{50,03}{\hertz} ([[rc-servo-aufgabe-oszillator]], Messung vom 03.12.2026):

$$t_\mathrm{p} = \frac{z}{4096 \cdot f} = \frac{307}{4096 \cdot \qty{51,7259}{\hertz}} = \qty{1,449}{\milli\second}$$

Das passt zu den gemessenen \qty{1,45}{\milli\second}; die Firmware erwartet \qty{1,498}{\milli\second}. Beides gilt vor dem Abgleich ($F_\mathrm{OSZ} = \qty{25}{\mega\hertz}$, Vorteiler 121). Seither rechnet die Firmware mit \qty{25848000}{\hertz} (R16), Vorteiler 125 und 308 Schritten; der Wert stand zuerst in `main.cpp`, heute in `firmware/lib/pwm/pwm.cpp`.

Die Abweichung von \qty{49}{\micro\second} entspräche etwa \qty{4,4}{\degree} bei \qty{90}{\degree\per\milli\second} (Waveshare) oder \qty{8,8}{\degree} bei \qty{180}{\degree\per\milli\second} (MG90S-Blatt); was gilt, zeigt O5.

## Grenzen

Das Buch nutzt Arduino UNO und Raspberry Pi, sein Arm hat sechs Servos, der eigene vier (R2). Bei den Pulsbreiten widerspricht es sich wie die Datenblätter [KI-Ergänzung]: S. 62 und Abb. 6.5 nennen \qtyrange{1}{2}{\milli\second} für die Endausschläge, S. 67 \qtyrange{0,5}{2,5}{\milli\second} für \qtyrange{0}{180}{\degree}. Laut NXP passen nur 62 PCA9685 an einen Bus, zwei der 64 Adressen sind belegt (NXP Semiconductors 2009, Abschn. 7.1); das Buch nennt 64 (S. 66). Für Z3 nennt es nur Kriterien (S. 236); Vergleichswerte eines Industrieroboters liefert erst ein Datenblatt, das noch fehlt.

## Verständnisprobe

**Was passiert, wenn der Greifer einen Kegel zu fest schließt?** Kurzantwort: Der Regelkreis drückt weiter, der Motor zieht Dauerstrom. Die Firmware merkt nichts, weil der Istwert im Servo bleibt (Spanner 2019, S. 62); sichtbar wird das nur am Strom am PeakTech (B3).

**Was passiert, wenn die Tabelle aus F2 die Buchwerte \qtyrange{0,5}{2,5}{\milli\second} übernimmt?** Kurzantwort: Waveshare nennt genau diese Werte, laut MG90S-Blatt liegen die Endlagen schon bei etwa 1 und \qty{2}{\milli\second}. Stimmt das MG90S-Blatt, fährt der Servo gegen den Anschlag und kann Schaden nehmen (Spanner 2019, S. 63). Deshalb erst O5 messen, dann die Endanschläge nach F3 setzen.

# Quellen

anzado GmbH (o. J.): *Datenblatt MG996R Digitaler Servo Motor mit Metall Getriebe.* Roboter-Bausatz.de, ohne Dokumentnummer und Revision.

MG90S datasheet (o. J.): *MG90S servo, Metal gear with one bearing.* Ohne Hersteller, Dokumentnummer und Revision.

NXP Semiconductors (2009): *PCA9685. 16-channel, 12-bit PWM Fm+ I2C-bus LED controller.* PCA9685_2, Rev. 02, 16.07.2009.

Spanner, G. (2019): *Robotik und Künstliche Intelligenz.* Aachen: Elektor Verlag.

Waveshare (o. J.): *Technisches Datenblatt & Spezifikationen. Waveshare 17257 – Robot Arm for Pi (no PA).* Ohne Dokumentnummer und Revision.
