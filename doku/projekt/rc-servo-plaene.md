---
titel: "RC-Servo-Roboterarm – Pläne"
typ: plaene
tags: [roboterarm, rc-servo, schaltplan, funktionsplan, uebersichtsplan]
verwandt: ["[[Normen-Schaltplaene-Kfz-Robotik]]", "[[rc-servo-stueckliste]]", "[[rc-servo-code-regeln]]"]
status: entwurf
---

# RC-Servo-Roboterarm – Pläne

**KI:** Claude Opus 5.5, von Jan Unger gepromptet und korrigiert · **Version:** 2026-12-14

Stand 14. Dezember 2026. Die Notiz enthält sieben Blätter: zwei Übersichtsschaltpläne, einen Verbindungsschaltplan, einen Funktionsschaltplan, zwei Software-Diagramme und ein Blatt zum Aufbau mit der Aufgabenteilung zwischen Mac und Mikrocontroller. Die Schaltpläne stützen sich auf den Schaltplan des Servo Driver HAT (Waveshare 2022), das Handbuch des HAT (Waveshare 2018), die Aufbauanleitung des Arms (Waveshare 2019) und das Datenblatt des PCA9685 (NXP Semiconductors 2009).

Maßgeblich für die Anforderungen sind drei Dokumente im Ordner `doku/`: Dokument 17 (Anforderungsspezifikation, darin die Firmware-Regeln `ANF-FW-01` bis `ANF-FW-15`), Dokument 20 (Mess-, Sicherheits- und Evaluationskonzept) und Dokument 21 (Messwerte der Stufe 0). Die frühere Notiz `rc-servo-anforderungen` ist entfallen. Der Aufbau ist nach Blatt 2 verdrahtet. Gemessen sind die I2C-Adresse und der Takt des Oszillators (Dokument 21, Zeilen „I2C-Bus“ und „PCA9685-Takt“) und die beiden Prüfpunkte zur Logikversorgung des PCA9685 (Abschnitt „Übersichtsschaltplan Versorgung“) [gemessen 2026-12-13].

Am 13. Dezember 2026 sind die Notiz und alle sieben Blätter an diese Dokumente, an die Firmware der Etappe 1 und an das Programm angepasst. Am 14. Dezember 2026 sind alle Blätter mit größerer Schrift neu gesetzt; ihre Schriftfelder tragen dieses Datum. Was sich wann geändert hat, steht am Ende unter „Verlauf“.

Die Pläne liegen als SVG im Ordner `images/plaene/`. Jedes SVG ist ein Blatt im Format A4 mit Rahmen und Schriftfeld:

| Blatt | Planart | Datei | Zeigt |
|:--|:---------|:-------------|:-----------|
| 1 | Übersichtsschaltplan | `rc-servo-uebersichtsplan.svg` | alle Geräte und ihre Verbindungen |
| 2 | Verbindungsschaltplan | `rc-servo-schaltplan-verdrahtung.svg` | jede Leitung zwischen Netzteil, XIAO, HAT und Servos |
| 3 | Übersichtsschaltplan Versorgung | `rc-servo-schaltplan-versorgung.svg` | woher jede Spannung kommt |
| 4 | Funktionsschaltplan Signalweg | `rc-servo-funktionsplan-signalweg.svg` | wie aus einem Bild eine Greiferlage wird |
| 5 | Zustandsdiagramm Firmware | `rc-servo-funktionsplan-firmware.svg` | Zustände der Firmware auf dem XIAO |
| 6 | Programmablaufplan Sortieren | `rc-servo-funktionsplan-sortierablauf.svg` | Schritte und Entscheidungen eines Durchlaufs |
| 7 | Aufbau: Aufgabenteilung | `rc-servo-aufbau-aufgabenteilung.svg` | was der Mac rechnet und was der Mikrocontroller nur ausführt |

## Darstellung nach den Normregeln

Die Blätter folgen den Regeln aus [[Normen-Schaltplaene-Kfz-Robotik]]. Die Normtexte selbst sind nicht gelesen, auch die Zahlenwerte jener Notiz (Schrifthöhe, Linienbreiten, Raster) sind nicht am Normtext geprüft; maßgeblich ist, was jene Notiz als Umsetzung im SVG nennt. So ist jede Regel umgesetzt:

| Regel | Umsetzung in den Blättern |
|:-----------|:------------------------------|
| Blattformat | A4 quer mit `viewBox="0 0 297 210"`, der Ablaufplan A4 hoch; eine Einheit ist \qty{1}{\milli\metre} |
| Rahmen und Schriftfeld | Rahmen mit \qty{20}{\milli\metre} Heftrand links und \qty{10}{\milli\metre} an den anderen Seiten [KI-Ergänzung]; unten das Schriftfeld mit Titel, Planart, Blatt, Datum, Stand, Ersteller und einer Normzeile |
| Schrift | Schriftgrad (`font-size`) der kleinsten Schrift \qty{3,7}{\milli\metre}, auch im Schriftfeld; die Großbuchstaben der TeX Gyre Pagella sind \qty{69,2}{\percent} des Schriftgrads hoch, fett \qty{68,1}{\percent} [gerechnet, Feld `sCapHeight` der Schriftdateien in `latex/fonts/`], also mindestens \qty{2,52}{\milli\metre} und damit nicht unter der Schrifthöhe von \qty{2,5}{\milli\metre}, die jene Notiz nennt; kein gedrehter Text |
| Linien | nur zwei Breiten: \qty{0,25}{\milli\metre} für Verbindungen, Kästen und Schaltzeichen, \qty{0,5}{\milli\metre} zum Hervorheben: Rahmen, Schriftfeld, Baugruppen, Zustände, die 5-V-Schiene und die Masse auf Blatt 3 |
| Verbindungslinien | nur waagerecht und senkrecht, Abzweig mit Punkt; der Fluss läuft von links nach rechts und von oben nach unten, nach oben laufen nur Rückführungen: der Kreis auf Blatt 1 und 4, die Wiederholung auf Blatt 6 und die Rückwege im Zustandsdiagramm |
| Raster | im Verbindungsschaltplan liegen alle Anschlüsse, Leitungen, Kastenkanten, die Legende und der Messpunkt MP1 im Raster von \qty{2,5}{\milli\metre}; die Widerstände -R1, -R2 und das Kreuz an P2 Pin 1 stehen mittig auf einer Rasterlinie, Text liegt frei; die übrigen Blätter sind nicht durchgehend gerastert |
| Schaltzeichen | Widerstand als Rechteck; Geräte und der Stecker -X1 sind Blocksymbole, kein Zeichen ist gegen IEC 60617 geprüft |
| Kennzeichen | Referenzkennzeichen mit Bindestrich am Symbol, siehe Tabelle unten |
| Farben | keine Aussage hängt allein an der Farbe: Jede Leitung trägt ihren Namen und im Verbindungsschaltplan das Farbkurzzeichen der Ader; Rot ist `#C1121F` wie in `latex/BUILD-HINWEISE.md`, §6 und §10 |

Die Referenzkennzeichen in den Blättern:

| Kennzeichen | Gerät | Klasse |
|:------|:-----------|:-----------------|
| -G1 | Labornetzteil PeakTech 6225 A | G, Energie bereitstellen |
| -X1 | XT60-Stecker in der Zuleitung | X, verbinden |
| -K1 | Seeed XIAO ESP32-S3 Plus | K, Signale verarbeiten |
| -K2 | Servo Driver HAT | K, Signale verarbeiten |
| -K3 | Mac | K, Signale verarbeiten |
| -R1, -R2 | Pull-ups an SDA und SCL | R |
| -M1 bis -M4 | Servos an Kanal 0 bis 3 | M, antreiben [KI-Ergänzung] |
| -B1 | Kamera Logitech C270 | B, Größe in ein Signal wandeln [KI-Ergänzung] |

Die Buchstaben G, K, X und R stammen aus der Tabelle in [[Normen-Schaltplaene-Kfz-Robotik]]; dort ist die Spalte mit den Normbuchstaben selbst als [KI-Ergänzung] gekennzeichnet, weil DIN EN IEC 81346-2 nicht gelesen ist. Innerhalb des HAT bleiben U1, U2, R17, C9, P1, P2 und P4 stehen. Das sind die Bezeichner aus dem Schaltplan des Herstellers (Waveshare 2022), und nur so findest du die Teile dort wieder.

Drei Blätter sind keine Planart der DIN EN 61082-1: Das Zustandsdiagramm und der Programmablaufplan beschreiben Software, Blatt 7 mischt Geräte und Programmschritte. Sie haben dasselbe Blatt und Schriftfeld; ihre Normzeile sagt aber ausdrücklich, dass sie keine Planart der Norm sind.

In der Notiz erscheinen die Blätter verkleinert, die Schrift ist dort noch kleiner. Ein maßhaltiges Blatt entsteht mit diesem Aufruf:

```bash
rsvg-convert -f pdf -w 297mm -h 210mm -o plan.pdf images/plaene/rc-servo-schaltplan-verdrahtung.svg
rsvg-convert -f pdf -w 210mm -h 297mm -o ablauf.pdf images/plaene/rc-servo-funktionsplan-sortierablauf.svg
```

## Übersichtsschaltplan

Der Übersichtsschaltplan zeigt den ganzen Aufbau:

![Blatt 1, Übersichtsschaltplan: Geräte des Aufbaus mit Versorgung, Daten, Servo-PWM sowie Optik und Mechanik](../images/plaene/rc-servo-uebersichtsplan.svg){width=100%}

Der Plan trennt drei Wege:

- **Versorgung:** Das Labornetzteil speist über die Zuleitung mit XT60-Stecker den HAT. Einen Schalter gibt es nicht; getrennt wird am Stecker oder mit der Taste „Output“ des Netzteils. Der HAT macht daraus \qty{5}{\volt} für die Servos und \qty{3,3}{\volt} für den PCA9685. Den 5-V-Regler U2, einen MP1584, nennt der Schaltplan (Waveshare 2022); höchstens \qty{3}{\ampere} liefert er laut Handbuch für alle Servos zusammen (Waveshare 2018, S. 1–2). Das ist die Angabe „höchstens 3 A“ auf Blatt 1 und 3.
- **Signal und Daten:** Die Kamera liefert das Bild an den Mac. Der Mac schickt Befehle an den XIAO, der XIAO stellt über I2C den PCA9685 ein, und der PCA9685 gibt die PWM-Signale an die vier Servos.
- **Optik und Mechanik:** Die Kamera sieht die Arbeitsfläche, der Arm greift dort die Kegel. Über Optik und Mechanik schließt sich der Kreis.

Die Aufbauanleitung zeigt den MG996R unter der Grundplatte des Arms als Antrieb der Drehachse, zwei MG90S am Gestänge und einen MG90S am Greifer (Waveshare 2019). Am eigenen Arm sitzt seit dem 13. Dezember 2026 am Armgelenk links ein MG996R statt des MG90S, weil der MG90S unter Last nicht mehr bis zum unteren Endanschlag kam (Dokument 21). Die Blätter 1, 2 und 7 zeigen diesen Stand.

## Verbindungsschaltplan

Dieser Plan zeigt jede Leitung, die du selbst steckst oder klemmst:

![Blatt 2, Verbindungsschaltplan: Netzteil, XIAO, Servo Driver HAT und vier Servos](../images/plaene/rc-servo-schaltplan-verdrahtung.svg){width=100%}

Die Farben der Linien entsprechen den Leitungen am Aufbau. Weil eine Farbe allein nichts aussagen darf, steht an jeder Leitung zusätzlich das Kurzzeichen der Aderfarbe:

| Kurzzeichen | Farbe | Leitung |
|:----|:------|:--------------------|
| RD | rot | Versorgung: \qty{12,0}{\volt} vom Netzteil, \qty{5}{\volt} zu den Servos, \qty{3,3}{\volt} zu den Pull-ups |
| BK | schwarz | Masse vom Netzteil |
| BN | braun | Masse zu den Servos; im Plan schwarz gezeichnet |
| BNVT | braun-lila | Masse zwischen XIAO und HAT |
| BU | blau | SDA, die Datenleitung des I2C-Busses |
| GN | grün | SCL, die Taktleitung des I2C-Busses |
| OG | orange | PWM-Signal zu den Servos, wie die Signalader der Servokabel |

Die Kurzzeichen folgen der Schreibweise der DIN EN IEC 60757, aus dem Gedächtnis und ohne den Normtext [KI-Ergänzung]. Die Blätter 1, 3 und 4 benutzen dieselben Farben: Rot für Versorgung, Blau für Daten, Orange für das Servo-PWM. Optik und Mechanik sind dort grau gestrichelt.

Die Verbindungen als Liste zum Abhaken:

| Von | Nach | Leitung | Hinweis |
|:----------|:----------|:------|:-------------|
| Netzteil Plus | XT60-Stecker, dann HAT P1 VIN | \qty{12,0}{\volt}, rot | P1 Pin 1 ist VIN, Pin 2 ist GND (Waveshare 2022); Aufdruck an der Klemme vergleichen |
| Netzteil Minus | XT60-Stecker, dann HAT P1 GND | Masse, schwarz | der Stecker trennt beide Pole |
| XIAO GND | HAT P2 Pin 2 | Masse, braun-lila | verbindet die Masse von XIAO und HAT |
| XIAO D4/GPIO5 | HAT P2 Pin 3 | SDA, blau | Pinbelegung des XIAO nach [[rc-servo-stueckliste]] |
| XIAO D5/GPIO6 | HAT P2 Pin 4 | SCL, grün | |
| XIAO 3V3 | -R1 und -R2 | \qty{3,3}{\volt} | -R1 an SDA, -R2 an SCL, je \qty{4,7}{\kilo\ohm} |
| HAT P2 Pin 1 | bleibt frei | \qty{5}{\volt} | führt die 5-V-Schiene der Servos (Waveshare 2022) |
| HAT Kanal 0 bis 3 | Servos -M1 bis -M4 | GND, \qty{5}{\volt}, PWM | Zuordnung siehe Tabelle unten |

Die Stiftleiste P2 trägt in dieser Reihenfolge \qty{5}{\volt}, GND, SDA und SCL (Waveshare 2022). Dieselben I2C-Signale liegen auch an der 40-poligen Leiste P4: SDA an Pin 3, SCL an Pin 5, GND unter anderem an Pin 6 und 9.

Der gestrichelte Kasten im HAT zeigt, was nicht zu stecken ist: Laut Schaltplan macht der HAT aus VIN erst \qty{5}{\volt} und daraus \qty{3,3}{\volt} für den PCA9685 (Waveshare 2022). Am Messpunkt MP1, dem Anschluss VDD an Pin 28, lagen bei abgezogenem XIAO \qty{3,3}{\volt} gegen GND [gemessen 2026-12-13]. Der 3V3-Anschluss des XIAO speist deshalb nur die Pull-ups -R1 und -R2.

An den Servo-Stiftleisten sind die schwarzen Stifte GND, die roten \qty{5}{\volt} und die gelben das PWM-Signal; die braune Ader des Servos gehört an den schwarzen Stift (Waveshare 2018, Hardware). Die Aufbauanleitung verlangt die Kanäle 0 bis 3, sagt aber nicht, welcher Servo an welchen Kanal gehört (Waveshare 2019, Schritt 19). Die Zuordnung ist seit dem 2. Dezember 2026 festgelegt und am Aufbau so gesteckt:

| Kanal | Servo | Achse |
|:---|:------|:----------|
| 0 | MG996R | Drehachse |
| 1 | MG996R, seit 13. Dezember 2026 (vorher MG90S) | Armgelenk links, kippt den Unterarm |
| 2 | MG90S | Armgelenk rechts, dreht den Oberarm |
| 3 | MG90S | Greifer |

Links und rechts gelten mit Blick vom XIAO in Richtung Greifer. Dieselbe Zuordnung steht in Dokument 21, Zeile „Kanäle“, und in `firmware/lib/achsen/achsen.cpp`.

## Übersichtsschaltplan Versorgung

Dieser Plan zeigt, woher jede Spannung kommt und welche Anschlüsse nicht verbunden werden dürfen:

![Blatt 3, Übersichtsschaltplan Versorgung: Servoversorgung über das Netzteil und Logikversorgung des XIAO über USB](../images/plaene/rc-servo-schaltplan-versorgung.svg){width=100%}

> [!warning] Die Logikspannung des PCA9685 kommt vom HAT selbst
>
> Laut Schaltplan speist der Regler U1 (RT9193-33) aus der 5-V-Schiene das Netz 3V3, und an diesem Netz hängt der Anschluss VDD des PCA9685, Pin 28 (Waveshare 2022). Die Pins 1 und 17 der 40-poligen Leiste P4 heißen dort „3.3V“ und haben im Schaltplan keine Verbindung zum Netz 3V3. Der 3V3-Anschluss des XIAO wird für den PCA9685 also nicht gebraucht. Er speist nur die Pull-ups -R1 und -R2.
>
> Es gibt damit zwei getrennte Logikversorgungen: Der ESP32-S3 auf dem XIAO bekommt seine \qty{3,3}{\volt} über USB vom Mac, der XIAO macht sie selbst aus den \qty{5}{\volt} des USB-Anschlusses [KI-Ergänzung]. Der PCA9685 bekommt seine \qty{3,3}{\volt} vom Regler U1 auf dem HAT, also über das Netzteil. Das weicht von der Festlegung vom 2. Dezember 2026 ab (Zeile R12 der früheren Notiz, siehe „Verlauf“).

Der Schaltplan ist eine Herstellerunterlage, keine Messung. Zwei Messungen mit dem Fluke haben geklärt, dass dein HAT so gebaut ist:

- [x] Servoversorgung an, XIAO abgezogen: Am Anschluss VDD des PCA9685 (Pin 28, daran hängt der Kondensator C9) liegen \qty{3,3}{\volt} gegen GND [gemessen 2026-12-13]. Das ist Messpunkt MP1 auf Blatt 2.
- [x] Alles spannungslos: Zwischen P4 Pin 1 und dem Anschluss VDD des PCA9685 besteht kein Durchgang [gemessen 2026-12-13].

So findest du die Punkte: Pin 28 liegt Pin 1 am selben Ende des Gehäuses direkt gegenüber; Pin 1 trägt die Markierung (NXP Semiconductors 2009, Abschn. 6.1). Als GND dient die Schraube der Klemme P1, an der die schwarze Leitung sitzt. P4 Pin 1 ist der Eckstift der inneren Reihe an dem Ende der Leiste, das zur Klemme P1 zeigt [KI-Ergänzung, aus der Lage der Leiste abgeleitet]. Zur Probe: Die zwei Stifte daneben in der äußeren Reihe, Pin 2 und 4, haben Durchgang zu einem roten Servo-Stift (Waveshare 2022).

Aus dem Plan folgen fünf Dinge für den Betrieb:

1. **Der XT60-Stecker schaltet auch den PCA9685.** Ist der Stecker gezogen oder der Ausgang des Netzteils aus, fehlen die 5-V-Schiene und damit die \qty{3,3}{\volt} des HAT. Der PCA9685 antwortet dann nicht am I2C-Bus.
2. **Nach dem Einschalten ist der PCA9685 im Ausgangszustand.** Er startet im Schlafmodus mit abgeschaltetem Oszillator (NXP Semiconductors 2009, S. 13, Tabelle 4), und seine Ausgänge sind nach dem Einschalten LOW (NXP Semiconductors 2009, S. 1). Die Servos bekommen also kein Signal, bis die Firmware den Baustein einrichtet. Das passt zu `ANF-FW-05`.
3. **Nach kurzem Aus und Ein antwortet er wieder, ist aber nicht mehr eingerichtet.** Beim Einschalten gehen alle Register in den Ausgangszustand (NXP Semiconductors 2009, Abschn. 7.5). Die Bestätigung am Bus allein zeigt das nicht. Deshalb liest die Firmware nach `ANF-FW-10` den Vorteiler zurück [KI-Ergänzung].
4. **Startet nur der XIAO neu, läuft der PCA9685 weiter.** Er bleibt über den XT60-Stecker versorgt und gibt die letzte Pulsbreite aus. Für `ANF-FW-05` muss `setup()` die Ausgänge deshalb aktiv abschalten [KI-Ergänzung].
5. **Die Pull-ups am XIAO schaden dem stromlosen PCA9685 nicht.** Seine Ein- und Ausgänge vertragen bis \qty{5,5}{\volt} (NXP Semiconductors 2009, S. 37, Tabelle 12); die \qty{3,3}{\volt} über -R1 und -R2 liegen darunter.

Der HAT führt seine 5-V-Schiene an P2 Pin 1 und über den Widerstand R17 mit \qty{0}{\ohm} an P4 Pin 2 und 4 heraus (Waveshare 2022). Diese Anschlüsse bleiben frei, sonst speist der Servoregler in den XIAO und in den USB-Anschluss des Mac zurück [KI-Ergänzung].

## Funktionsschaltplan Signalweg

Der Plan zeigt, welche Größe von Stufe zu Stufe weitergegeben wird:

![Blatt 4, Funktionsschaltplan Signalweg: vom Kamerabild über Erkennung, Umrechnung und Firmware bis zur Lage des Greifers](../images/plaene/rc-servo-funktionsplan-signalweg.svg){width=100%}

Jede Stufe hat einen Eingang und einen Ausgang, die sich einzeln prüfen lassen:

| Stufe | Eingang | Ausgang | Bezug |
|:--------|:-----------|:-----------|:---------|
| Kamera | Licht von der Fläche | Bild mit $1280 \times 720$ Pixeln | `ANF-HW-01`, `vision/calibration.py` |
| Erkennung | Bild | Farbe und Ort in Pixeln | `vision/peg_detector.py`, Messreihe M5 |
| Umrechnung | Ort in Pixeln | Ort in Millimetern | `vision/calibration.py`, `ANF-SW-03` |
| Bewegung | Ort in Millimetern | Pulsbreite je Achse | `drivers/kinematik_4dof.py`, Dokument 21, „Armmaße“ und „Gelenkwinkel“ |
| Schnittstelle | Pulsbreite je Achse | Textbefehl `PULS` über USB | `ANF-FW-01`, `ANF-FW-15` |
| Firmware | Textbefehl | Zählwert je Kanal über I2C | `ANF-FW-02` bis `ANF-FW-04` |
| PCA9685 | Zählwert | Puls mit eingestellter Breite | Dokument 21, „PCA9685-Takt“ |
| Servo | Pulsbreite | Drehwinkel der Welle | Dokument 21, „Kanäle“ und „Endanschläge“ |
| Arm und Greifer | Drehwinkel | Lage des Greifers | Dokument 21, „Armmaße“ und „Greifer“ |

Die Kästen auf Blatt 4 nennen dieselben Zeilen von Dokument 21. Die Stufe Bewegung rechnet den Ort über die gemessenen Armmaße in Gelenkwinkel um und über Stützstellen je Achse in Pulsbreiten. Der Treiber fährt deshalb mit `PULS` und nicht mit `FAHRE`. Weil die Firmware nur eine Achse zur Zeit bewegt (`ANF-FW-04`), fährt er jede Zielstellung als Folge von Einzelfahrten.

Die Stufe vom Winkel zum Puls lässt sich nachrechnen. Die Idee: Der PCA9685 teilt jede Periode in 4096 gleiche Schritte und schaltet den Ausgang für eine einstellbare Zahl davon ein. Die Periodendauer legt ein Vorteiler fest, den das Datenblatt so angibt (NXP Semiconductors 2009, S. 24, Gleichung 1):

$$
\mathrm{Vorteiler} = \mathrm{round}\left(\frac{f_\mathrm{osz}}{4096 \cdot f_\mathrm{PWM}}\right) - 1
$$

Dabei ist $f_\mathrm{osz}$ die Frequenz des eingebauten Oszillators und $f_\mathrm{PWM}$ die gewünschte Frequenz der Pulse. Das Datenblatt nennt für den Oszillator typisch \qty{25}{\mega\hertz} (NXP Semiconductors 2009, S. 3), am eigenen HAT sind \qty{25,848}{\mega\hertz} gemessen (Dokument 21, Zeile „PCA9685-Takt“). Rechnung mit dem gemessenen Wert für \qty{50}{\hertz}, die bei RC-Servos übliche Frequenz [KI-Ergänzung]:

- Vorteiler: $25\,848\,000 / (4096 \cdot 50) \approx 126{,}21$, gerundet 126, minus 1 ergibt 125.
- Periodendauer: $4096 \cdot 126 / \qty{25,848}{\mega\hertz}$ sind rund \qty{19,97}{\milli\second}.
- Ein Schritt: $126 / \qty{25,848}{\mega\hertz}$ sind rund \qty{4,87}{\micro\second}.
- Ein Puls von \qty{1,5}{\milli\second} entspricht damit 308 Schritten.

Mit dem Datenblattwert von \qty{25}{\mega\hertz} kämen Vorteiler 121 und 307 Schritte heraus; der Puls wäre am eigenen HAT dann rund \qty{50}{\micro\second} zu kurz. Die Herleitung steht in [[rc-servo-aufgabe-oszillator]].

Welche Pulsbreite zu welchem Winkel gehört, ist je Achse gemessen. Die Firmware rechnet für `FAHRE` mit dem Nennwert des Handbuchs: \qty{500}{\micro\second} sind \qty{0}{\degree}, \qty{2500}{\micro\second} sind \qty{180}{\degree}, also rund \qty{11,1}{\micro\second} je Grad (Waveshare 2018, S. 13; Tabelle in `firmware/lib/achsen/achsen.cpp`, `ANF-FW-02`). Die wirklichen Gelenkwinkel weichen davon ab. Sie stehen als Stützstellen je Achse in `config/waveshare_4dof.yaml` (Dokument 21, Zeile „Gelenkwinkel“).

## Zustandsdiagramm Firmware

Der Plan zeigt die drei Zustände der Firmware und was sie wechseln lässt:

![Blatt 5, Zustandsdiagramm Firmware: Zustände Gesperrt, Bereit und Fahrt mit ihren Übergängen; die Freigabe führt nach Bereit, dort schalten die Achsen nacheinander zu](../images/plaene/rc-servo-funktionsplan-firmware.svg){width=100%}

Die Übergänge mit Antwort und Regel, so wie `firmware/lib/zustand/zustand.cpp` sie umsetzt; das Zuschalten und `FEHLER ANLAUF` stehen in `firmware/src/main.cpp`:

| Von | Nach | Auslöser | Antwort | Regel |
|:-----|:-----|:----------------|:------------|:-----|
| Einschalten | Gesperrt | Einschalten oder Neustart; `setup()` schaltet die Ausgänge ab | keine | `ANF-FW-05` |
| Gesperrt | Bereit | `FREIGABE`, PCA9685 eingerichtet; Kanal 0 schaltet sofort zu, die anderen folgen im Abstand von \qty{1000}{\milli\second} | `OK` | `ANF-FW-05`, `ANF-FW-10`, `ANF-FW-14` |
| Gesperrt | Gesperrt | `FREIGABE`, PCA9685 antwortet nicht | `FEHLER PCA_ANTWORTET_NICHT` | `ANF-FW-10` |
| Gesperrt | Gesperrt | Fahrbefehl | `FEHLER GESPERRT` mit der Fehlerursache | `ANF-FW-01`, `ANF-FW-12` |
| Bereit | Bereit | Fahrbefehl, solange die Achsen noch zuschalten | `FEHLER ANLAUF` | `ANF-FW-14` |
| Bereit | Fahrt | Fahrbefehl innerhalb der Endanschläge der Achse | `OK` | `ANF-FW-02` bis `ANF-FW-04` |
| Bereit | Bereit | Fahrbefehl außerhalb der Endanschläge der Achse, bei `PULS` auch jenseits der harten Grenze; ebenso unbekannte Achse oder Tempo außerhalb der Grenzen | Fehlertext, bei den Endanschlägen mit deren Werten | `ANF-FW-03` |
| Bereit | Bereit | `FREIGABE` | `FEHLER SCHON_BEREIT` | `ANF-FW-12` |
| Bereit | Gesperrt | `SPERREN` | `OK` | `ANF-FW-12` |
| Fahrt | Bereit | Ziel erreicht | keine, Haltegrund `ZIEL` in der nächsten Abfrage | `ANF-FW-04`, `ANF-FW-11` |
| Fahrt | Bereit | `STOPP` | `OK` | `ANF-FW-06` |
| Fahrt | Bereit | \qty{500}{\milli\second} keine Zeile vom Mac | keine, Haltegrund `FUNKSTILLE` in der nächsten Abfrage | `ANF-FW-07`, `ANF-FW-11` |
| Fahrt | Fahrt | Fahrbefehl oder `FREIGABE` | `FEHLER IN_FAHRT`, die Rampe läuft weiter | `ANF-FW-04`, `ANF-FW-12` |
| Fahrt | Gesperrt | `SPERREN` | `OK` | `ANF-FW-12` |
| Bereit, Fahrt | Gesperrt | PCA9685 antwortet nicht oder der Vorteiler stimmt nicht | Fehlertext auf den laufenden Befehl, sonst Fehlerursache in der nächsten Abfrage | `ANF-FW-10`, `ANF-FW-11` |
| jeder | derselbe | `ZUSTAND` | Zustandszeile | `ANF-FW-11` |
| jeder | derselbe | `HILFE` | Befehle und Endanschläge je Achse | `ANF-FW-03` |
| Gesperrt, Bereit | derselbe | `STOPP` | `OK` | `ANF-FW-12` |
| Gesperrt | Gesperrt | `SPERREN` | `OK`, die Ausgänge werden noch einmal abgeschaltet | `ANF-FW-12` |

Fünf Regeln stehen hinter der Tabelle:

- **Jeder Befehl bekommt genau eine Antwort (`ANF-FW-01`).** Deshalb hat jeder Zustand auch für unpassende Befehle einen Übergang auf sich selbst mit Fehlertext.
- **Was in den sicheren Zustand führt, geht immer (`ANF-FW-12`).** Nach `STOPP` bleibt das Signal an, der Arm hält. Nach `SPERREN` fehlt das Signal, der Arm kann unter Last absinken.
- **Die Firmware sendet nie von sich aus (`ANF-FW-01`).** Ziel erreicht, Funkstille und einen PCA-Fehler ohne offenen Befehl merkt sie als Haltegrund oder Fehlerursache. Der Mac erfährt davon mit der nächsten Zustandsabfrage (`ANF-FW-11`). Diese Abfrage ist in Fahrt zugleich das Lebenszeichen für `ANF-FW-07`.
- **Bei mehreren Ereignissen im selben Durchlauf gilt ein Vorrang (`ANF-FW-13`).** Die Reihenfolge ist PCA-Fehler, empfangener Befehl, Funkstille, Ziel erreicht.
- **Das Zuschalten läuft in Bereit (`ANF-FW-14`).** Die Firmware kennt nach der Freigabe die wirkliche Lage des Arms nicht, weil RC-Servos nichts zurückmelden. Deshalb schaltet sie die Achsen einzeln auf ihre Startstellung: Kanal 0 sofort, dann Kanal 1, 2 und 3 im Abstand von \qty{1000}{\milli\second} (`ANLAUF_ABSTAND_MS` in `firmware/src/main.cpp`). Sie steht dabei schon in Bereit, lehnt Fahrbefehle aber mit `FEHLER ANLAUF` ab, bis die letzte Achse ein Signal hat. `STOPP` unterbricht das Zuschalten nicht, `SPERREN` bricht es ab und schaltet alle Ausgänge aus. Der Entwurf vom 5. Dezember 2026 sah das Zuschalten als Fahrt mit \qty{500}{\milli\second} Abstand vor und einen Wechsel nach Gesperrt, wenn es unterbrochen wird; so ist die Firmware nicht gebaut.

Gesperrt heißt nicht immer „kein Signal“. Ist etwa eine Leitung gebrochen, antwortet der PCA9685 nicht, bleibt aber versorgt und gibt die letzte Pulsbreite weiter aus. Die Firmware kann ihn dann nicht abschalten (`ANF-FW-10`). Ein gezogenes USB-Kabel prüft `ANF-FW-07` nicht: Der XIAO hängt nur am USB und ist dann aus, der PCA9685 hält die zuletzt geschriebene Pulsbreite [KI-Ergänzung].

Die Zustände heißen in der Firmware `GESPERRT`, `BEREIT` und `FAHRT`. Die Befehle der Etappe 1, mit Format und Fehlertexten in `firmware/README.md`:

| Befehl | Art | Grenzen |
|:------|:------|:----------------|
| `FREIGABE`, `SPERREN`, `STOPP` | Zustand wechseln | keine |
| `ZUSTAND` | Zustandsabfrage (`ANF-FW-11`) | keine |
| `HILFE` | Hilfetext und Datenquelle: Befehle, dann die Endanschläge je Achse, nach `GRENZEN` in Grad, nach `PULS` in \unit{\micro\second}; der Treiber liest daraus bei `connect()` seine Grenzen (`drivers/waveshare_4dof.py`), Tests halten das Format fest | keine |
| `FAHRE <achse> <grad> <grad/s>` | Fahrbefehl, Nennwinkel | Endanschläge der Achse (`ANF-FW-03`), Tempo \qtyrange{1}{60}{\degree\per\second} |
| `PULS <achse> <us> <us/s>` | Fahrbefehl, Pulsbreite | dieselben Endanschläge (`ANF-FW-03`), dahinter \qtyrange{500}{2500}{\micro\second} (Waveshare 2018, S. 13), Tempo \qtyrange{1}{200}{\micro\second\per\second} |

## Programmablaufplan Sortieren

Blatt 6 zeigt einen Durchlauf, so wie `run_sorting_session` in `ai/llm_planner.py` ihn ausführt:

![Blatt 6, Programmablaufplan Sortieren: wahrnehmen, planen, prüfen, ausführen und protokollieren, höchstens 20 Schritte](../images/plaene/rc-servo-funktionsplan-sortierablauf.svg){width=100%}

Die Schritte im Einzelnen:

1. **Start:** Arm verbinden und in die Ruhestellung fahren.
2. **Wahrnehmen:** Bild aufnehmen, Kegel erkennen und mit Nummern ins Bild einzeichnen.
3. **Planen:** Das Sprachmodell (LLM) oder der regelbasierte Planer nennt den nächsten Zug als Aufruf aus einer festen Liste. Fällt das LLM aus, plant der regelbasierte Planer diesen einen Zug; im nächsten Schritt wird wieder das LLM gefragt.
4. **Prüfen:** Die Schutzschicht prüft Format, Erreichbarkeit, Tempo, Belegung des Zielplatzes und ob der Kegel sicher erkannt ist. Ein abgelehnter Zug wird nicht gefahren, aber protokolliert, und er zählt als Schritt. Nach drei Ablehnungen in Folge übernimmt der regelbasierte Planer. Plant er schon, bricht der Lauf ab und endet wie in Schritt 7.
5. **Ausführen:** Greifen und Ablegen laufen in neun festen Schritten: öffnen, über den Kegel fahren, senken, greifen, heben, über die Ablage fahren, senken, loslassen, heben.
6. **Wiederholen:** Zurück zu Schritt 2, höchstens 20 Schritte; ausgeführte und abgelehnte Züge zählen gleich. Der Lauf endet vorher, wenn der Planer „fertig“ meldet oder an den Menschen übergibt.
7. **Ende:** Der Arm fährt in die Ruhestellung. Jede Entscheidung steht mit Bild und Prüfergebnis im Protokoll unter `data/llm_logs/`.

Strg+C oder ein Fehler im Lauf bricht ihn ab; der Treiber sendet dann `SPERREN`, und der Arm wird kraftlos. Die Ruhestellung fährt der Arm danach nicht mehr an. Im Trockenlauf (`--dry-run`) fährt der Arm weder in die Ruhestellung noch einen Zug. Die Prüfungen aus Schritt 4 gehören zu `ANF-SW-06` und zum HAZOP-Raster in Dokument 20, Abschnitt 4.3.

Der Entwurf vom 3. Dezember 2026 sah nach jedem Ablegen eine eigene Prüfung vor, ob der Kegel seinen Platz verlassen hat, und höchstens zwei Fehlgriffe je Kegel. Das Programm hat diese Prüfung nicht. Es nimmt vor jedem Zug ein neues Bild auf und plant daraus.

## Aufbau und Aufgabenteilung

Blatt 7 fasst den Aufbau für den Einstieg zusammen. Es zeigt dieselben Geräte wie Blatt 1, legt den Blick aber auf die Frage, wer was tut:

![Blatt 7, Aufbau und Aufgabenteilung: Mac mit Python für Bild, Erkennung, Umrechnung und Ablauf, XIAO ESP32-S3 Plus nur für die Servos](../images/plaene/rc-servo-aufbau-aufgabenteilung.svg){width=100%}

- **Mac mit Python (-K3):** holt das Bild, erkennt Kegel und Passmarken, rechnet Pixel in Millimeter und über die Gelenkwinkel in Pulsbreiten um und führt den Sortierablauf.
- **XIAO ESP32-S3 Plus (-K1):** nimmt `PULS`-Befehle an, prüft die Endanschläge, fährt die Rampe und meldet nur auf Anfrage. Winkel rechnet er nur für `FAHRE` und für die Anzeige in `ZUSTAND` und `HILFE` um; `FAHRE` benutzt der Treiber nicht.
- **USB-seriell:** Zwischen beiden laufen nur Textbefehle und Quittungen, keine Bilder.

Das Blatt mischt Geräte und Programmschritte. Es ist deshalb eine Übersicht zum Einstieg und keine Planart der DIN EN 61082-1; das sagt auch seine Normzeile. Maßgeblich für die Verdrahtung bleibt Blatt 2. Das Blatt entstand aus dem Skript `rc-servo-aufbau-aufgabenteilung.py` im Nachbarprojekt. Das Skript liegt nicht in diesem Repo; seit dem 13. Dezember 2026 wird wie bei den anderen Blättern nur das SVG gepflegt [KI-Ergänzung].

## Verlauf

Die Einträge bis zum 11. Dezember 2026 nennen noch die Zeilen der früheren Notiz `rc-servo-anforderungen` (R, A, F und O mit Nummer). Sie bleiben als Verlauf stehen; F1 bis F14 heißen heute `ANF-FW-01` bis `ANF-FW-14` in Dokument 17.

Beim Zeichnen sind vier Punkte aufgefallen, die in der früheren Notiz eingetragen wurden:

- **R12 berichtigt:** Die Logikversorgung des PCA9685 kommt vom Regler auf dem HAT, nicht vom XIAO.
- **A2 angepasst:** Zwischen XIAO und HAT liegen drei Leitungen: Masse, SDA und SCL.
- **F10 neu:** Die Firmware erkennt, wenn der PCA9685 nicht antwortet, und richtet ihn nach dem Wiedereinschalten neu ein.
- **O4 wieder offen:** Die beiden Messungen aus dem Abschnitt zur Versorgung standen damals noch aus; heute sind beide erledigt [gemessen 2026-12-13].

Am 3. Dezember 2026 sind vier Blätter an die Anforderungen angepasst:

- **Blatt 2:** Die 3,3-V-Leitung trägt das Kurzzeichen RD.
- **Blatt 3:** Die Abgänge der 5-V-Schiene haben Abzweigpunkte; der Kasten nennt den Neustart des XIAO.
- **Blatt 5:** Die Übergänge folgen F1, F7 und F10 bis F13.
- **Blatt 6:** Das Ende heißt „kein sortierbarer Kegel mehr im Feld“.

Am 5. Dezember 2026 sind Blatt 5 und seine Übergangstabelle an die Anforderungen F14 und O14 angepasst:

- **Freigabe führt nach Fahrt:** Die Achsen schalten nacheinander zu, erst danach ist die Firmware bereit.
- **Unterbrochenes Zuschalten führt nach Gesperrt:** „Stopp“ und Funkstille schalten in diesem Fall alle Ausgänge ab.
- **Blatt 5 nachgezogen:** Der Pfeil „Freigabe“ führt links an Bereit vorbei nach Fahrt; die Beschriftungen nennen F14, der Kasten „In jedem Zustand“ steht jetzt rechts unten.

Am 6. Dezember 2026 ist Blatt 7 dazugekommen; die Schriftfelder der Blätter 1 bis 6 zählen jetzt „von 7“.

Am 11. Dezember 2026 sind vier Blätter an die geänderte Servoversorgung angepasst (damals R6, heute `ANF-HW-03`): Das Netzteil steht auf \qty{12,0}{\volt} mit einer Strombegrenzung von \qty{1,4}{\ampere}, vorher \qty{7,0}{\volt} und auf den Blättern noch eine Grenze von \qty{3}{\ampere}. Die Schriftfelder tragen das Datum 2026-12-11, der Stand bleibt „Entwurf“:

- **Blatt 1:** Kasten -G1 und die Leitung zu -X1 zeigen \qty{12,0}{\volt} und die Grenze \qty{1,4}{\ampere}.
- **Blatt 2:** Kasten -G1, die Leitung RD hinter -X1 und die Legende RD zeigen \qty{12,0}{\volt}, der Kasten die Grenze \qty{1,4}{\ampere}; ebenso die Tabellen zu den Aderfarben und zu den Verbindungen in dieser Notiz.
- **Blatt 3:** Kasten -G1 zeigt \qty{12,0}{\volt} und die Grenze \qty{1,4}{\ampere}. Die \qty{12}{\volt} sind zugleich die obere Grenze des Eingangs VIN, den das Blatt mit „6 bis 12 V“ nennt.
- **Blatt 7:** Kasten -G1 und die Leitung zu -X1 wie Blatt 1, geändert im Skript `rc-servo-aufbau-aufgabenteilung.py` des Nachbarprojekts und daraus neu erzeugt.

Am 11. Dezember 2026 sind die Übergangstabelle zu Blatt 5 und die Liste der Befehle an F3 angepasst, bestätigt am selben Tag: Auch der Fahrbefehl PULS prüft die Endanschläge je Achse und wird außerhalb abgelehnt. Das Blatt selbst nennt nur „innerhalb“ und „außerhalb der Grenzen“ und bleibt unverändert.

Am 13. Dezember 2026 sind die Notiz und alle sieben Blätter an Dokument 17, 20 und 21, an die Firmware der Etappe 1 und an das Programm angepasst. Die Schriftfelder tragen das Datum 2026-12-13:

- **Marken:** Die Tabellen nennen `ANF-FW-…`, `ANF-HW-…` und die Zeilen von Dokument 21 statt der Zeilen der früheren Notiz.
- **Blatt 1, 2 und 7:** -M2 am Armgelenk links ist ein MG996R. Blatt 1 nennt die Ablagezonen links, Mitte und rechts wie `config/waveshare_4dof.yaml`.
- **Blatt 2, Nachtrag vom selben Tag:** Der Kasten -K2 zeigt gestrichelt die interne Logikversorgung und den Messpunkt MP1 mit \qty{3,3}{\volt} [gemessen 2026-12-13].
- **Blatt 3, Nachtrag vom selben Tag:** Der Kasten zu P4 Pin 1 und 17 nennt jetzt die Messung: kein Durchgang zu VDD des PCA9685 [gemessen 2026-12-13] statt nur „laut Schaltplan“.
- **Blatt 3:** Der Kasten „Folge für den Betrieb“ nennt `ANF-FW-05`.
- **Blatt 4:** Die Stufe Bewegung gibt Pulsbreiten je Achse weiter, nicht Achswinkel. Die Kästen nennen die neuen Marken.
- **Blatt 5 und Übergangstabelle:** Die Freigabe führt nach Bereit, und die Achsen schalten dort im Abstand von \qty{1000}{\milli\second} zu; ein Fahrbefehl währenddessen bekommt `FEHLER ANLAUF`. So setzt es `firmware/lib/zustand/zustand.cpp` um. Der Stand vom 5. Dezember 2026 (Freigabe führt nach Fahrt, unterbrochenes Zuschalten nach Gesperrt) ist nie gebaut worden.
- **Blatt 6:** neu gezeichnet nach dem Ablauf in `ai/llm_planner.py`: wahrnehmen, planen, prüfen durch die Schutzschicht, ausführen und protokollieren, höchstens 20 Schritte. Der Entwurf vom 3. Dezember 2026 mit der Prüfung nach dem Ablegen und der Zählung der Fehlgriffe entfällt.
- **Kanaltabelle:** Kanal 1 trägt den MG996R.

Am Abend des 13. Dezember 2026 sind die Blätter gegen Code und Dokumente geprüft, drei Fehler in den Blättern behoben und die Notiz berichtigt:

- **Blatt 7:** Der Mac rechnet „Pixel → mm → Pulsbreite“, der XIAO „Rampe fahren“ statt „Winkel → Pulsbreite“. So passt das Blatt zu Blatt 4 und zum Treiber, der mit `PULS` fährt.
- **Blatt 6:** Ein abgelehnter Zug läuft jetzt über „protokollieren“ und die Frage nach den 20 Schritten, wie in `run_sorting_session`; vorher sprang der Pfeil an beiden vorbei zurück zum Bild. Der Abbruch nach wiederholten Ablehnungen hat einen eigenen Pfeil zum Ende. Der Kasten „Außerdem gilt“ steht unten und nennt auch den Abbruch durch einen Fehler.
- **Blatt 1:** Die Ablagezonen heißen „links, rechts; Mitte ohne Farbe“, wie `ANF-AUF-04` in Dokument 17.
- **Notiz:** Die Einleitung nennt die Logikversorgung als gemessen; die Aufgabenteilung zu Blatt 7 ist berichtigt.

Am 13. Dezember 2026 ist die Logikversorgung klarer getrennt: Der ESP32-S3 bekommt seine \qty{3,3}{\volt} über USB, der PCA9685 vom HAT. Blatt 3 zeigt im Kasten -K1 „USB 5 V → 3,3 V für ESP32-S3 und 3V3“; die Einleitung und der Kasten zur Logikspannung nennen beide Versorgungen.

Am 14. Dezember 2026 heißt die Stellung am Anfang und Ende eines Sortierlaufs auf Blatt 6 und in der Notiz „Ruhestellung“ statt „Grundstellung“, wie im Code. Danach sind Blatt 6 und die Notiz noch einmal gegen `ai/llm_planner.py` und die Firmware geprüft:

- **Blatt 6:** Der Kasten „Außerdem gilt“ sagt, dass der Regel-Planer bei einem Ausfall des LLM nur diesen Zug plant; im nächsten Schritt fragt das Programm wieder das LLM. Das Schriftfeld trägt weiter das Datum 2026-12-13.
- **Übergangstabelle:** `SPERREN` in Gesperrt hat eine eigene Zeile; die Zeile zu abgelehnten Fahrbefehlen in Bereit nennt auch unbekannte Achse und Tempo außerhalb der Grenzen.

Am 14. Dezember 2026 sind alle sieben Blätter nach den Punkten unter „Pläne“ in [[rc-servo-offene-punkte]] (Fassung von Commit 7ae7f9a) neu gesetzt. Die Schriftfelder tragen das Datum 2026-12-14 und als Ersteller „KI: Claude Opus 5.5, Fable 5.2“:

- **Schrift:** Die kleinste Schrift hat \qty{3,7}{\milli\metre} statt \qty{2,75}{\milli\metre}, im Schriftfeld statt \qty{2,5}{\milli\metre}; die Großbuchstaben sind damit mindestens \qty{2,5}{\milli\metre} hoch. Kästen und Leitungen sind dafür neu angeordnet. Das Schriftfeld ist höher und nennt die Normen in zwei oder drei Zeilen. Die Maße im SVG sind jetzt Millimeter ohne `scale(0.25)`.
- **Farbe:** Rot ist `#C1121F` statt `#C21E3C` (Blatt 1, 2, 3, 5 und 7).
- **Blatt 2:** Es gibt nur noch die Linienbreiten \qty{0,25}{\milli\metre} und \qty{0,5}{\milli\metre}, vorher auch \qty{0,2}{\milli\metre} und \qty{0,35}{\milli\metre}. Der gestrichelte Kasten im HAT, MP1, die Widerstände und die Legende liegen im Raster von \qty{2,5}{\milli\metre}.
- **Blatt 4:** Die Kästen nennen dieselben Zeilen von Dokument 21 wie die Tabelle zu Blatt 4: Bewegung „Armmaße“ und „Gelenkwinkel“, Servos „Kanäle“ und „Endanschläge“, Arm und Greifer „Armmaße“ und „Greifer“, PCA9685 „PCA9685-Takt“. Die Leitung zur Firmware heißt „USB: Befehl PULS“.
- **Blatt 5:** Gesperrt sagt „PWM aus, wenn der PCA9685 am I2C-Bus antwortet“ statt „PWM aus, wenn erreichbar“.
- **Blatt 6:** „regelbasierter Planer“ wie in dieser Notiz statt „Regel-Planer“; der Hinweis auf `run_sorting_session` steht im Kasten „Außerdem gilt“.
- **Blatt 7:** Die Normzeile sagt, dass das Blatt keine Planart der DIN EN 61082-1 ist; „I2C“ statt „I²C“ wie auf den anderen Blättern.
- **Roadmap-Grafik in [[rc-servo-roadmap]]:** „Höhe der Spitze, Soll z = 16 mm“ statt „bei z = 16 mm“; so ist erkennbar, dass \qty{16}{\milli\metre} der Sollwert ist.

Am 14. Dezember 2026 sind die Blätter noch einmal gegen den Stand nach den übernommenen Notizen geprüft (Bestückung, Endanschläge, 38 Komponententests, Kanäle, Normen-Leitfaden). Die Blätter selbst bleiben unverändert, die Notiz ist ergänzt:

- **Blatt 1 und 3:** Für „MP1584, höchstens 3 A“ nennt der Abschnitt „Übersichtsschaltplan“ jetzt die Belege, Schaltplan (Waveshare 2022) und Handbuch (Waveshare 2018, S. 1–2).
- **Normregeln:** Die Zahlenwerte aus [[Normen-Schaltplaene-Kfz-Robotik]] sind als nicht am Normtext geprüft gekennzeichnet, die Kennbuchstaben als [KI-Ergänzung] wie dort.

# Quellen

NXP Semiconductors (2009): *PCA9685. 16-channel, 12-bit PWM Fm+ I2C-bus LED controller.* Product data sheet PCA9685_2, Rev. 02, 16.07.2009. Datei `datenblatt/PCA96_datasheet.pdf`. Gelesen am 02.12.2026.

Waveshare (2018): *Servo Driver HAT. User Manual.* PDF, 13 Seiten, erstellt 04.09.2018. Datei `datenblatt/Servo_Driver_HAT_User_Manual_EN.pdf`. Gelesen am 02.12.2026.

Waveshare (2019): *Robot Arm Assembly.* Aufbauanleitung zum Arm-Bausatz, PDF, erstellt 17.04.2019. Datei `datenblatt/Robot_arm_kit_assembly_en.pdf`. Gelesen am 02.12.2026.

Waveshare (2022): *Servo Driver HAT Schematic.* Schaltplan, PDF, erstellt 18.07.2022. Datei `datenblatt/Servo_Driver_HAT_Schematic_.pdf`. Gelesen am 02.12.2026.

Die Angaben zu XIAO, Netzteil, Kamera und Widerständen stammen aus [[rc-servo-stueckliste]], Fassung vom 02.12.2026.
