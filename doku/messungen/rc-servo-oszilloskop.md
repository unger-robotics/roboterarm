---
titel: "Oszilloskop Siglent SDS1104X-E am Servo-PWM"
untertitel: "Bedienung, Messungen am PCA9685 und Bildschirmfotos"
typ: messung
tags: [rc-servo-roboterarm, oszilloskop, pwm, messtechnik]
verwandt: ["[[rc-servo-aufgabe-oszillator]]", "[[rc-servo-code-regeln]]", "[[rc-servo-ki-protokoll]]", "[[rc-servo-plaene]]"]
status: entwurf
---

# Oszilloskop Siglent SDS1104X-E am Servo-PWM

**KI:** Claude Opus 5.5 · **Version:** 2026-12-14

> [!warning] Stand und Marken dieser Notiz
>
> Die Notiz stammt aus dem Nachbarprojekt und hat den Stand vom 03.12.2026. Marken wie R6, F7, O5, E6 oder M6 verweisen auf die Notiz `rc-servo-anforderungen`, die es in diesem Repo seit dem 13.12.2026 nicht mehr gibt. Heute gilt: F1 bis F14 heißen `ANF-FW-01` bis `ANF-FW-14` und B7 heißt `ANF-FW-15` (Dokument 17, Abschnitt 4.4), R6 ist `ANF-HW-03`, und die gemessenen Werte stehen in Dokument 21. Die Messreihen M1 bis M6 in Dokument 20 sind etwas anderes als die Zeilen M1 bis M7 der früheren Notiz. Das KI-Protokoll liegt seit dem 14.12.2026 ebenfalls im Repo. Das Skript `scripts/oszi_screenshot.py` und der Pfad im Abschnitt zu den Bildschirmfotos gehören zum Nachbarprojekt und liegen hier nicht. Die Notiz beschreibt die Firmware der Etappe 0 mit Einzeichenbefehlen (`n`, `0` bis `3`, `a`, `?`) und `main.cpp` in der damaligen Gliederung; heute läuft Etappe 1 mit dem Zeilenprotokoll aus `firmware/README.md`, und `F_OSZ_HZ` steht in `firmware/lib/pwm/pwm.cpp` (Stand 2026-12-13).

Die Notiz zeigt, wie du das Oszilloskop für das Servo-PWM einstellst, was die vier Messungen an Kanal 0 ergeben haben, wie du Bildschirmfotos auf den Mac holst und wie du I$^2$C und CAN mitliest. Die Messwerte stammen aus eigenen Messungen vom 03.12.2026 (Unger 2026), die Gerätedaten aus dem Datenblatt, die Sollwerte aus der Firmware der Etappe 0. Eigene Zusätze der KI tragen die Marke [KI-Ergänzung].

## Das Wichtigste in Kürze

Der Oszillator des PCA9685 läuft mit $\qty{25,848}{\mega\hertz}$ statt mit den angenommenen $\qty{25}{\mega\hertz}$. Dadurch waren alle Pulse etwa $\qty{3,3}{\percent}$ zu kurz. Seit in der Firmware `F_OSZ_HZ = 25848000` steht, stimmen sie:

| Vorgabe | vor der Korrektur | nach der Korrektur |
|------------------|----------------------------|------------------------|
| Neutral, $\qty{1500}{\micro\second}$ | $\qty{1,45}{\milli\second}$ gemessen | $\qty{1,50}{\milli\second}$ gemessen |
| untere Stufe, $\qty{1400}{\micro\second}$ | $\qty{1,35}{\milli\second}$ gerechnet | $\qty{1,40}{\milli\second}$ gemessen |
| obere Stufe, $\qty{1600}{\micro\second}$ | $\qty{1,55}{\milli\second}$ gerechnet | $\qty{1,60}{\milli\second}$ gemessen |
| Frequenz | $\qty{51,73}{\hertz}$ gemessen | $\qty{50,08}{\hertz}$ gemessen |

Noch nicht gemessen sind Teil B der Messung 3, also die ganze Probefolge in einem Bild, und die Bus-Dekodierung. Die Liste steht im Abschnitt Offen.

## Gerät

Die Daten, die für dieses Projekt zählen (Siglent o. J., Abschnitt Specifications):

| Merkmal | Wert | Bedeutung hier |
|----------------|--------------------------|--------------------------------|
| Bandbreite | $\qty{100}{\mega\hertz}$, 4 Kanäle | für Servo-PWM, I$^2$C und CAN weit ausreichend |
| Zeitbasis | Fehler höchstens $\pm\qty{25}{ppm}$ | Zeiten und Frequenzen sehr genau |
| Spannung | $\qty{8}{\bit}$, Fehler bis $\qty{3}{\percent}$ | Pegel nur auf einige Prozent genau |
| Eingang | $\qty{1}{\mega\ohm}$, höchstens $\qty{400}{\volt}$ Spitze | Kopplung DC, AC oder GND |
| Dekoder | I$^2$C, SPI, UART, CAN, LIN | zwei gleichzeitig, ohne Aufpreis |
| Bildschirm | $800 \times 480$ Bildpunkte | so groß ist auch ein Bildschirmfoto |
| Netzwerk | LAN | Bildschirmfotos und Fernbedienung |

> [!warning] Masse des Tastkopfs
>
> [KI-Ergänzung] Die Masseklemme des Tastkopfs ist bei einem Tischgerät mit dem Schutzleiter verbunden. Sie gehört nur an die Schaltungsmasse. Für Netzspannung und Hochvolt ist das Gerät ohne Differenztastkopf nicht geeignet.

## Grundeinstellung für das Servo-PWM

Mit diesen Einstellungen steht das Bild ruhig, oben links erscheint „Trig'd“:

| Einstellung | Wert | Warum |
|-------------|----------------------------|--------------------------------|
| Kanal 1 | DC, $\qty[per-mode=symbol]{1}{\volt\per\oszidiv}$, Tastkopf 1X | das Signal hat $\qty{3,3}{\volt}$ |
| Zeitbasis | $\qty[per-mode=symbol]{5}{\milli\second\per\oszidiv}$ | zwei Perioden im Bild, Periode und Tastgrad messbar |
| Zeitbasis für einen Puls | $\qty[per-mode=symbol]{500}{\micro\second\per\oszidiv}$ | ein Puls füllt das Bild |
| Trigger | Flanke, CH1, steigend, Pegel $\qty{1,64}{\volt}$ | Mitte des Signals |
| Modus | Auto | zeichnet auch, wenn kein Signal kommt |

Ein Druck auf den Pegelknopf im Trigger-Feld setzt den Pegel auf die Mitte des Signals. Ein Druck auf den Positionsknopf im Feld Horizontal setzt die Verschiebung (Delay) auf null.

> [!warning] Tastkopf-Schalter prüfen
>
> Der Schalter am Tastkopf und die Einstellung im Kanalmenü müssen gleich sein. Steht der Schalter auf 10X und das Menü auf 1X, liest du nur ein Zehntel der Spannung ab.

## Trigger-Modi und Befehle

Der Trigger legt fest, an welcher Stelle des Signals das Bild beginnt. Die drei Modi:

| Modus | Verhalten | Einsatz |
|---------|------------------------------|------------------------------|
| Auto | zeichnet auch ohne Auslösung | laufendes Signal, Test mit `a` |
| Normal | zeichnet nur bei Auslösung | seltene Ereignisse |
| Single | nimmt genau ein Ereignis auf, dann Stop | erster Puls, ganze Probefolge |

Im Modus Normal bleibt das letzte Bild stehen, wenn das Signal aufhört. Ein abgeschaltetes Signal sieht dann aus wie ein laufendes.

Die Messungen nutzen die Befehle der Firmware im seriellen Monitor, je ein Zeichen (main.cpp, Kopfkommentar):

| Befehl | Wirkung |
|---------|------------------------------------------|
| `n` | alle vier Kanäle nacheinander auf Neutral |
| `0` bis `3` | Probefolge an einem Kanal: $\qty{1500}{\micro\second}$, $\qty{1400}{\micro\second}$, $\qty{1600}{\micro\second}$, $\qty{1500}{\micro\second}$, je $\qty{0,5}{\second}$ |
| `a` | alle Ausgänge aus |
| `?` | Hilfe und Zustand |

## Messen und Statistik

So richtest du eine Messung ein (Siglent 2020, S. 143–150):

1. Taste **Measure** drücken.
1. Softkey **Typ** drücken. Es erscheint eine Liste aller Messgrößen.
1. Mit dem Universalknopf oben links eine Größe anwählen und den Knopf einmal drücken. Die Größe bekommt einen Haken, ihr Wert steht über den Softkeys.
1. Softkey **Typ** noch einmal drücken, die Liste schließt.
1. Softkey **Statistik** auf Ein stellen. Unten im Bild erscheint eine Tabelle mit Momentan, Mittel, Min., Max., Std.-Abw. und Zähler.
1. Die Taste **Clear Sweeps** setzt die Statistik auf null (Siglent 2019a, S. 18).

Das Gerät zeigt höchstens vier Messgrößen. Für das Servo-PWM genügen $+$Weite, Periode, Frequenz und $+$Tastverh.

Die wichtigsten Anzeigen:

| Anzeige | Bedeutung |
|----------------|------------------------------------------|
| f = … oben rechts | Frequenzzähler mit sechs Stellen, der genaueste Wert |
| $+$Weite | Pulsbreite, Dauer von HIGH |
| Per., Freq. | Periode und Frequenz |
| $+$Tastverh. | Tastgrad, Pulsbreite durch Periode |
| Dach, Basis | Pegel von HIGH und LOW |
| Sa, Curr | Abtastrate und Speichertiefe |

Die Spalte Bedeutung ist [KI-Ergänzung]. Darauf musst du achten:

- **Sternchen statt Wert:** Periode, Frequenz und Tastgrad brauchen eine ganze Periode im Bild. Bei $\qty[per-mode=symbol]{500}{\micro\second\per\oszidiv}$ zeigt das Gerät dafür nur Sternchen.
- **Statistik bleibt leer:** Dann ist keine Messgröße mehr angehakt. Ein zweiter Druck auf den Universalknopf nimmt den Haken vermutlich wieder weg.
- **Bild ist geteilt:** Ein Druck auf den großen Knopf im Feld Horizontal schaltet den Zoom ein, oben steht dann „Z …“. Ein zweiter Druck schaltet ihn aus.
- **Genauigkeit:** Die Pulsbreite hat nur drei Stellen, der Frequenzzähler sechs. Den Takt rechnest du deshalb aus dem Zähler. Spannungen springen bei $\qty[per-mode=symbol]{1}{\volt\per\oszidiv}$ in Stufen von $\qty{40}{\milli\volt}$.

## Messung 1: vor der Korrektur

Kanal 0 in Neutralstellung nach `n`, in der Firmware steht `F_OSZ_HZ` auf $\qty{25}{\mega\hertz}$:

![Messung 1, zwei Perioden im Bild, mit Übersicht aller Messwerte](images/messungen/rc-servo-oszi-kanal0-25mhz-5ms-uebersicht.jpg){width=100%}

![Messung 1, ein Puls gedehnt, mit Statistik der Pulsbreite](images/messungen/rc-servo-oszi-kanal0-25mhz-500us-statistik.jpg){width=100%}

Messwerte und Sollwerte aus der Firmware (main.cpp, Teil 3 und Teil 5):

| Größe | gemessen | erwartet |
|------------------|--------------------------------|----------------------|
| Frequenz (Zähler) | im Mittel $\qty{51,7259}{\hertz}$ | $\qty{50,03}{\hertz}$ |
| Periode | $\qty{19,34}{\milli\second}$ | $\qty{19,99}{\milli\second}$ |
| Pulsbreite | $\qty{1,45}{\milli\second}$ | $\qty{1498}{\micro\second}$ |
| Tastgrad | $\qty{7,49}{\percent}$ | $\frac{307}{4096} = \qty{7,50}{\percent}$ |
| Pegel (Dach) | $\qty{3,28}{\volt}$ | $\qty{3,3}{\volt}$ |

Der Zähler zeigte in vier Ablesungen $\qty{51,7207}{\hertz}$ bis $\qty{51,7309}{\hertz}$.

[KI-Ergänzung] Was die Messung zeigt:

1. **Der Tastgrad stimmt, die Zeiten nicht.** Periode und Pulsbreite sind beide etwa $\qty{3,3}{\percent}$ zu kurz. Der PCA9685 zählt also die richtigen Schritte, aber jeder Schritt ist zu kurz. Die Ursache liegt im Takt.
1. **Das Oszilloskop ist es nicht.** Seine Zeitbasis weicht höchstens um $\pm\qty{25}{ppm}$ ab, das sind $\qty{0,0025}{\percent}$ (Siglent o. J.).
1. **Der Oszillator des PCA9685 ist nur „typisch“ angegeben.** Das Datenblatt nennt „25 MHz typical internal oscillator“ ohne Toleranz (NXP Semiconductors 2009, S. 3); die Tabelle der dynamischen Kennwerte nennt nur den externen Takt an EXTCLK bis $\qty{50}{\mega\hertz}$ (S. 39).

Der echte Takt folgt aus dem Zähler. Das Datenblatt rechnet den Vorteiler als $\mathrm{round}(f_\mathrm{OSZ} / (4096 \cdot f_\mathrm{PWM})) - 1$ (NXP Semiconductors 2009, S. 24, Gleichung 1). In der Formel unten ist 122 deshalb der Vorteiler 121 plus 1 (main.cpp, Teil 3):

$$
f_\mathrm{OSZ} = 4096 \cdot 122 \cdot \qty{51,7259}{\hertz} \approx \qty{25,848}{\mega\hertz}
$$

Die Korrektur ist eine Zeile in main.cpp:

```cpp
constexpr uint32_t F_OSZ_HZ = 25848000;  // [gemessen 2026-12-03]
```

Warum die Zahlen so zusammenhängen, erklärt [[rc-servo-aufgabe-oszillator]].

## Messung 2: nach der Korrektur

Kanal 0 in Neutralstellung nach `n`, mit `F_OSZ_HZ = 25848000`:

![Messung 2, zwei Perioden im Bild, mit Übersicht und Statistik](images/messungen/rc-servo-oszi-kanal0-25848khz-5ms-uebersicht.jpg){width=100%}

![Messung 2, ein Puls gedehnt, mit Übersicht und Statistik](images/messungen/rc-servo-oszi-kanal0-25848khz-500us-uebersicht.jpg){width=100%}

Vergleich mit den erwarteten Werten:

| Größe | erwartet | gemessen |
|------------------|------------------|--------------------------------|
| Frequenz (Zähler) | $\qty{50,08}{\hertz}$ | im Mittel $\qty{50,0800}{\hertz}$ |
| Periode | $\qty{19,97}{\milli\second}$ | $\qty{19,96}{\milli\second}$ bis $\qty{19,97}{\milli\second}$ |
| Pulsbreite Neutral | $\qty{1501,4}{\micro\second}$ | $\qty{1,50}{\milli\second}$ |
| Tastgrad | $\qty{7,52}{\percent}$ | $\qty{7,52}{\percent}$ |

Der Zähler zeigte in vier Ablesungen $\qty{50,0749}{\hertz}$ bis $\qty{50,0860}{\hertz}$.

[KI-Ergänzung] Was die Messung zeigt:

- Die Frequenz von $\qty{50,08}{\hertz}$ belegt den neuen Vorteiler 125. Mit dem alten Vorteiler wären es weiter $\qty{51,7}{\hertz}$.
- Der Tastgrad von $\qty{7,52}{\percent}$ ist genau $\frac{308}{4096}$, also 308 Zählschritte.
- Der Takt wandert um etwa $\qty{0,02}{\percent}$. Das ist viel weniger als ein Zählschritt, eine weitere Korrektur ist nicht nötig.

## Messung 3: Probefolge

Der Befehl `0` fährt Kanal 0 nacheinander auf $\qty{1500}{\micro\second}$, $\qty{1400}{\micro\second}$, $\qty{1600}{\micro\second}$ und $\qty{1500}{\micro\second}$ (main.cpp, Teil 7). Messung 3 prüft die beiden äußeren Stufen.

> [!warning] Die Drehachse bewegt sich
>
> Kanal 0 ist die Drehachse. Bei `0` schwenkt der ganze Arm kurz in beide Richtungen. Vorher den Schwenkbereich freiräumen.

### Ergebnis über Min. und Max.

Die Statistik merkt sich den kürzesten und den längsten Puls. Der Trigger bleibt auf Flanke im Modus Auto. Ablauf: `n` senden, Clear Sweeps drücken, dann `0` senden. Gemessen mit fünfmal `0`.

Vergleich von Vorgabe, Ausgabe im Monitor und Oszilloskop:

| Stufe | Schritte | Monitor, am Stift | Oszilloskop |
|-------------|----------|--------------------|--------------------|
| $\qty{1400}{\micro\second}$ | 287 | $\qty{1399,0}{\micro\second}$ | Min. $\qty{1,40}{\milli\second}$ |
| $\qty{1500}{\micro\second}$ | 308 | $\qty{1501,4}{\micro\second}$ | Mittel $\qty{1,50}{\milli\second}$ |
| $\qty{1600}{\micro\second}$ | 328 | $\qty{1598,9}{\micro\second}$ | Max. $\qty{1,60}{\milli\second}$ |

Beide äußeren Stufen stimmen. Die Statistik zählte 198 Messungen mit einer Standardabweichung von $\qty{22,46}{\micro\second}$. [KI-Ergänzung] Das passt zu etwa zehn Messungen an den Außenstufen, also einem erfassten Puls je Stufe und Durchlauf. Dieser Weg liefert deshalb nur die äußersten Werte, keinen Mittelwert und keinen Tastgrad je Stufe. Dafür ist Teil B da.

### Teil B: die ganze Folge in einem Bild

Eine einzige Aufnahme über $\qty{1,4}{\second}$ zeigt alle Stufen. Danach misst du jede Stufe einzeln mit dem Gate. Das Gate sind zwei senkrechte Linien, gemessen wird nur dazwischen (Siglent 2020, S. 150).

1. **Messgrößen:** $+$Weite, Periode, Frequenz und $+$Tastverh. anhaken.
1. **Speichertiefe:** Acquire, Mem Depth, 14M (Siglent 2019a, S. 40 f.).
1. **Zeitbasis:** $\qty[per-mode=symbol]{100}{\milli\second\per\oszidiv}$. Den Delay auf $\qty{400}{\milli\second}$ drehen, das Dreieck steht dann auf der dritten Teilung von links.
1. **Trigger:** Setup, Typ Pulse, Quelle CH1, Polarität positiv, Limit Range `<=`, Zeit $\qty{1,45}{\milli\second}$ (Siglent 2020, S. 73 f.). Der Neutralpuls löst dann nicht aus, erst der erste kurze Puls.
1. **Aufnehmen:** Single drücken, auf „Ready“ warten, `0` senden. Nach etwa $\qty{2}{\second}$ steht oben links „Stop“.
1. **Gate:** Measure, Gate, Ein. Mit Gate A und Gate B die Linien in eine Stufe legen und die Werte ablesen. Mit Gate A-B wandern beide Linien gemeinsam zur nächsten Stufe.
1. **Zurückstellen:** Gate aus, Trigger wieder auf Flanke, Modus Auto.

[KI-Ergänzung] So liegt die Folge im Bild, gezählt in Teilungen von links, gerechnet aus $\qty{0,5}{\second}$ je Stufe:

| Teilung | Stufe | $+$Weite erwartet | Tastgrad erwartet | $+$Weite gemessen | Tastgrad gemessen |
|----------|----------|----------|----------|----------|----------|
| 0 bis 3 | Neutral | $\qty{1,50}{\milli\second}$ | $\qty{7,52}{\percent}$ | | |
| 3 bis 8 | $\qty{1400}{\micro\second}$ | $\qty{1,40}{\milli\second}$ | $\qty{7,01}{\percent}$ | | |
| 8 bis 13 | $\qty{1600}{\micro\second}$ | $\qty{1,60}{\milli\second}$ | $\qty{8,01}{\percent}$ | | |

Die Frequenz bleibt in allen Stufen bei $\qty{50,08}{\hertz}$. Halte mit den Gate-Linien etwas Abstand zu den Stufengrenzen. Löst Single sofort aus, steht der Trigger noch auf Flanke.

## Messung 4: Neutral über 4000 Pulse

Kanal 0 in Neutralstellung, Gerät eingestellt wie in Messung 3, Teil B: $\qty[per-mode=symbol]{100}{\milli\second\per\oszidiv}$, Delay $\qty{400}{\milli\second}$, Trigger Impuls $\le \qty{1,45}{\milli\second}$, Speichertiefe 14M. Oben links steht „Ready“: Das Gerät wartet auf den ersten kurzen Puls, `0` war noch nicht gesendet. Das Bild ist das erste Bildschirmfoto, das `scripts/oszi_screenshot.py` vom Gerät geholt hat, am 03.12.2026, noch mit der Fassung vor dem Umbau nach den Code-Regeln:

![Messung 4, Neutralpulse über 1,4 s mit Statistik, Bildschirmfoto über LAN](images/messungen/rc-servo-oszi-test.png){width=100%}

Abgelesen aus der Statistik:

| Größe | Mittel | Min. bis Max. | Std.-Abw. | Zähler |
|------------------|------------|------------------|----------|--------|
| $+$Weite | $\qty{1,50}{\milli\second}$ | $\qty{1,50}{\milli\second}$ bis $\qty{1,50}{\milli\second}$ | $\qty{225,63}{\nano\second}$ | 4105 |
| Periode | $\qty{19,97}{\milli\second}$ | $\qty{19,96}{\milli\second}$ bis $\qty{19,97}{\milli\second}$ | $\qty{2,12}{\micro\second}$ | 3959 |
| Frequenz | $\qty{50,08}{\hertz}$ | $\qty{50,06}{\hertz}$ bis $\qty{50,10}{\hertz}$ | $\qty{5,33}{\milli\hertz}$ | 3959 |
| $+$Tastverh. | $\qty{7,52}{\percent}$ | $\qty{7,52}{\percent}$ bis $\qty{7,52}{\percent}$ | $\qty{0,00}{\percent}$ | 3959 |

Der Frequenzzähler oben rechts zeigte $\qty{50,0817}{\hertz}$.

[KI-Ergänzung] Die Werte bestätigen Messung 2 über rund 4000 Pulse: Frequenz und Tastgrad stimmen mit den erwarteten $\qty{50,08}{\hertz}$ und $\qty{7,52}{\percent}$ überein, und Min. und Max. der Pulsbreite liegen in der dreistelligen Anzeige gleich. In der Statistik steckt nur Neutral; die Stufen der Probefolge misst Teil B.

## Bildschirmfotos auf den Mac

Das Oszilloskop hängt am Netzwerk und hat die Adresse 192.168.1.70. Ein Skript im Ordner `scripts/` holt den Bildschirm als Bild:

```bash
cd ~/daten/projekts/rc-servo-roboterarm
python3 scripts/oszi_screenshot.py rc-servo-oszi-test --zeigen
```

Das Bild liegt danach als PNG im Ordner `images/messungen/`. In eine Notiz kommt es so:

```markdown
![Titel](images/messungen/rc-servo-oszi-test.png){width=100%}
```

Der Name steht ohne Endung. Erlaubt sind Buchstaben ohne Umlaute, Ziffern, Punkt, Bindestrich und Unterstrich. Das Skript meldet am Ende den Pfad der Datei und ihre Größe in Bildpunkten.

So arbeitet das Skript: Es prüft zuerst den Namen. Dann verbindet es sich mit dem Gerät am Port 5025 und sendet den Befehl `SCDP`. Das Gerät antwortet mit dem Bildschirm als BMP-Datei (Siglent 2019b). Das Skript prüft, ob die Datei vollständig angekommen ist, speichert sie und wandelt sie auf dem Mac mit `sips` in PNG um. Bei einem Fehler speichert es nichts und nennt den Grund. Nur wenn die Umwandlung scheitert, bleibt die BMP-Datei liegen.

Die Optionen:

| Option | Wirkung |
|----------------|------------------------------------------|
| `--zeigen` | öffnet das Bild nach dem Speichern |
| `--faktor 2` | vervielfacht jeden Bildpunkt, für den Druck; Standard ist 1, möglich sind 1 bis 4 |
| `--address` | andere Adresse des Geräts |
| `--ordner` | anderer Zielordner |

Zur Bildqualität:

- **Auflösung:** Das Bild hat $800 \times 480$ Bildpunkte, mehr liefert das Gerät nicht. Es kommt verlustfrei an, anders als ein Handyfoto.
- **Inhalt:** Das Bild zeigt genau das, was auf dem Bildschirm steht. Warte deshalb, bis oben links „Stop“ oder „Trig'd“ steht, und blende störende Menüs mit der Taste Menu On/Off aus.
- **Format:** PNG behalten. JPG verschmiert Linien und Schrift.

Die häufigsten Meldungen (`scripts/oszi_screenshot.py`, Funktion `fehlermeldung`):

| Meldung beginnt mit | Was du tust |
|--------------------|------------------------------------------|
| Der Name … geht nicht | Leerzeichen, Umlaute und Schrägstriche aus dem Namen nehmen |
| Keine Verbindung zu … | Gerät einschalten, Adresse am Gerät prüfen, mit `--address` angeben |
| Bild unvollständig | [KI-Ergänzung] den Befehl noch einmal aufrufen |

Die Adresse steht am Gerät unter Utility, IO Set, IP Set (Siglent 2020, S. 192 f.). Der Router vergibt sie und kann sie ändern. Das Werkzeug lxi-tools ist auf dem Mac beim Bildschirmfoto abgestürzt und wird nicht gebraucht.

Das Skript ist am 03.12.2026 nach [[rc-servo-code-regeln]] umgebaut. Seine 27 Tests laufen ohne Gerät:

```bash
python3 -m unittest discover -s scripts
```

Am 03.12.2026 liefen die Tests auf dem Mac ohne Fehler. Am Oszilloskop selbst ist die umgebaute Fassung noch nicht gelaufen; das Bildschirmfoto in Messung 4 stammt von der Fassung davor.

## Bus-Dekodierung

Das Gerät hat zwei Dekoder. Jeder liest ein Protokoll mit und zeigt die Bytes als Band unter dem Signal (Siglent 2020, S. 91–113). Der Ablauf ist immer gleich: Signal anschließen und Schwelle setzen, auf den Bus triggern, Dekodierung einschalten. Beide Protokolle sind an diesem Aufbau noch nicht gemessen.

### I2C am PCA9685

[KI-Ergänzung] Anschluss für diesen Aufbau: Kanal 1 an SCL (grün, D5), Kanal 2 an SDA (blau, D4), beide Masseklemmen an GND. Beide Kanäle $\qty[per-mode=symbol]{1}{\volt\per\oszidiv}$, Schwelle $\qty{1,65}{\volt}$, Zeitbasis $\qty[per-mode=symbol]{100}{\micro\second\per\oszidiv}$.

1. Taste **Decode**, Decode1 wählen, **Protocol** auf I2C.
1. **Signal:** SCL auf CH1, SDA auf CH2, je die Schwelle setzen.
1. Trigger: **Setup**, Typ Serial, Protocol I2C, Bedingung Start. Modus Normal oder Single, weil der Bus meist ruht.
1. **Display** auf On. **List** zeigt die Telegramme als Tabelle.

Die Adresse steht am Anfang, beim Schreiben grün, beim Lesen gelb. Die Marke ~A hinter einem Byte bedeutet: keine Bestätigung (Siglent 2020, S. 96 f.).

[KI-Ergänzung] Erwartete Telegramme, abgeleitet aus main.cpp nach der Korrektur:

| Auslöser | erwartet auf dem Bus |
|--------------|------------------------------------------|
| Befehl `a` | `0x40` (W), dann `FD 10` |
| Befehl `n`, Kanal 0 | `0x40` (W), dann `06 00 00 34 01`; 308 Schritte sind `0x0134` |
| alle $\qty{2}{\second}$ | `0x40` (W), danach Lesen des Vorteilers mit dem Wert `7D`, das ist 125 |

Laut Datenblatt ist `06` das Register LED0_ON_L, der Anfang der vier Register von Kanal 0 (NXP Semiconductors 2009, S. 9, Table 3), und `FD` ist ALL_LED_OFF_H (S. 12); eine 1 in Bit 4 davon, also `10`, schaltet alle Ausgänge ganz aus (S. 14). Erscheint `0x80` statt `0x40`, ist es dieselbe Adresse mit Richtungsbit.

### CAN

Der Dekoder braucht einen Kanal, eine Schwelle und die Bitrate (Siglent 2020, S. 110). Welche Ader gemeint ist, sagt das Handbuch nicht.

[KI-Ergänzung] Vorschlag mit üblichen Pegeln, nicht belegt: Tastkopf an CAN_H, Masseklemme an Bus-GND, $\qty[per-mode=symbol]{1}{\volt\per\oszidiv}$, Schwelle etwa $\qty{3,0}{\volt}$.

1. Taste **Decode**, Decode1 oder Decode2 wählen, **Protocol** auf CAN.
1. **Signal:** Source auf den Kanal, Schwelle setzen.
1. **Configure**, **Baud:** die Bitrate der Knoten einstellen, sonst liest der Dekoder Unsinn.
1. Trigger: **Setup**, Typ Serial, Protocol CAN, Bedingung Start. Modus Normal.
1. **Display** auf On und **List** einschalten.

Die Liste zeigt Zeit, Typ, Kennung, Länge, Daten, CRC und ACK (Siglent 2020, S. 113). Miss zuerst ein Telegramm, dessen Kennung und Daten du aus der Firmware kennst. Stimmen beide, passen Ader, Schwelle und Bitrate.

## Offen

- [ ] Messung 3, Teil B: Probefolge mit Single und Gate messen, Tabelle ausfüllen
- [x] Umgebautes Skript: Tests auf dem Mac laufen lassen
- [ ] Umgebautes Skript: ein Bildschirmfoto vom Gerät holen
- [ ] I$^2$C am PCA9685 dekodieren und mit den erwarteten Telegrammen vergleichen
- [ ] CAN-Dekodierung am bekannten Telegramm prüfen

# Quellen

NXP Semiconductors (2009): *PCA9685. 16-channel, 12-bit PWM Fm+ I2C-bus LED controller.* Product data sheet, Rev. 02, 16.07.2009. Datei `datenblatt/PCA96_datasheet.pdf`. Für diese Notiz am 14.12.2026 gelesen, S. 3, 9, 12, 14, 24 und 39.

Siglent (o. J.): *SDS1000X-E Digital Oscilloscope. Data Sheet.* Rev. 04H. Online unter [int.siglent.com](https://int.siglent.com/u_file/download/25_04_27/SDS1000X-E_DataSheet_EN04H.pdf). Abgerufen am 03.12.2026. Seitenzahlen fehlen, weil sie sich aus dem abgerufenen Text nicht sicher bestimmen ließen.

Siglent (2019a): *SDS1000X-E User Manual.* UM0101E-E03B, PDF erstellt am 26.12.2019. Lokale Datei `SDS1000X-E User Manual.pdf` im Geräteordner des Oszilloskops. Gelesen am 03.12.2026.

Siglent (2019b): *Programming Example: SDS Oscilloscope screen image capture using Python over LAN.* Application Note, 08.03.2019. Online unter [siglentna.com](https://siglentna.com/application-note/programming-example-sds-oscilloscope-screen-capture-python/). Abgerufen am 03.12.2026.

Siglent (2020): *SDS1000X-E & SDS1000X-U User Manual.* UM0101E-E05A, Juli 2020. Online unter [siglent.com](https://www.siglent.com/wp-content/uploads/2024/08/SDS1000X-ESDS1000X-U_UserManual_UM0101E-E05A.pdf). Abgerufen am 03.12.2026.

Unger, J. (2026): *Servo-PWM an Kanal 0 des PCA9685.* Eigene Messung. Pulsbreite, Periode, Frequenz und Tastgrad, Oszilloskop Siglent SDS1104X-E, 03.12.2026. Fotos und Bildschirmfotos in `images/messungen/`; Sollwerte aus `firmware/src/main.cpp`, Etappe 0.
