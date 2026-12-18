---
titel: "RC-Servo-Roboterarm – Aufgabe Oszillatorabgleich"
untertitel: "Verständnisprobe nach E7 zur Firmware Etappe 0"
typ: aufgabe
tags: [roboterarm, rc-servo, pca9685, firmware, verstaendnisprobe]
verwandt: ["[[rc-servo-oszilloskop]]"]
status: offen
---

# RC-Servo-Roboterarm – Aufgabe Oszillatorabgleich

**KI:** Claude Fable 5.2 · **Version:** 2026-12-03

> [!warning] Stand und Marken dieser Notiz
>
> Die Notiz stammt aus dem Nachbarprojekt und hat den Stand, den die Zeile oben nennt. Marken wie R6, F7, O5, E6 oder M6 verweisen auf die Notiz `rc-servo-anforderungen`, die es in diesem Repo seit dem 13.12.2026 nicht mehr gibt. Heute gilt: F1 bis F14 heißen `ANF-FW-01` bis `ANF-FW-14` und B7 heißt `ANF-FW-15` (Dokument 17, Abschnitt 4.4), R6 ist `ANF-HW-03`, und die gemessenen Werte stehen in Dokument 21. Die Messreihen M1 bis M6 in Dokument 20 sind etwas anderes als die Zeilen M1 bis M7 der früheren Notiz. Der Buchauszug zu Spanner liegt seit dem 14.12.2026 ebenfalls im Repo; das KI-Protokoll (Prompts im Wortlaut) ist nicht veröffentlicht, Verweise darauf nennen nur die Herkunft.
>
> Auch Codeauszüge, Zeilennummern und die Taste `n` zeigen die Firmware von Etappe 0 am 03.12.2026. Heute (Stand 13.12.2026) steht `F_OSZ_HZ = 25848000` in `firmware/lib/pwm/pwm.cpp`, die Prüfung des gelesenen Vorteilers in `firmware/src/pca9685.cpp`. Die Firmware kennt die Taste `n` nicht mehr, nur das Zeilenprotokoll aus `firmware/README.md`.

> [!note] Abweichungen vom heutigen Stand (14.12.2026)
>
> - **Weg für \qty{52}{\micro\second} (Aufgabe 5):** Die gemessenen Tabellen in `config/waveshare_4dof.yaml` ergeben für \qtyrange{1449}{1501}{\micro\second} an Achse 0 etwa \qty{4,4}{\degree} und an Achse 2 etwa \qty{4,7}{\degree} [gerechnet, lineare Interpolation]; an Achse 1 sind es mit \qty{11,0}{\micro\second} je Grad aus den Anschlagsnotizen etwa \qty{4,7}{\degree} [gerechnet]. Das liegt am unteren Ende der Schätzung von \qtyrange{5}{9}{\degree} und passt zu \qty{90}{\degree} je Millisekunde, nicht zu den \qty{180}{\degree} des MG90S-Blatts.
> - **Quelle „Waveshare (o. J.)“:** Die Angabe \qtyrange{0,5}{2,5}{\milli\second} für $\pm\qty{90}{\degree}$ stammt aus `datenblatt/Waveshare_17257_Robot_Arm_Datenblatt.pdf`. Das ist eine Zusammenstellung ohne Verfasser und Datum, keine Unterlage von Waveshare (vermerkt in `00_INDEX.md`, Zeile `datenblatt/`); als Beleg taugt sie nicht.
> - **`?` in Aufgabe 3:** Ob `?` in der Firmware von Etappe 0 eine Taste oder ein Befehl war, lässt sich nicht mehr prüfen; ihr Quelltext liegt nicht in diesem Repo. Die Firmware von heute kennt `?` nicht, ihre Befehle stehen in `firmware/README.md`.

Das Aufgabenblatt ist die Verständnisprobe nach E7 zur Firmware aus Etappe 0, wie sie im KI-Protokoll (nicht veröffentlicht) vorgeschlagen ist. Ein Einstellwert (`F_OSZ_HZ`) ändert sich, du sagst die Wirkung vorher und prüfst sie am Oszilloskop und am Arm. Der neue Wert ist seit dem 03.12.2026 eingetragen und gemessen (R16; Messung 2 in [[rc-servo-oszilloskop]]). Die Probe gilt trotzdem: Rechne alle Aufgaben, bevor du eine Lösung aufklappst oder die Spalte Oszilloskop liest, und trag deine Werte in die Tabelle am Ende ein. In Obsidian sind die Lösungen zugeklappt, im PDF stehen sie im Anhang „Lösungen“.

## Ausgangslage

Am 03.12.2026 lief die Firmware mit `F_OSZ_HZ = 25000000`. Gemessen an Kanal 0 nach `n` mit dem Siglent SDS1104X-E:

| Größe | Firmware rechnet | Oszilloskop misst |
|:-----------|:-----------|:-----------|
| Vorteiler | 121 | (nicht messbar) |
| Zählwert für \qty{1500}{\micro\second} | 307 | (nicht messbar) |
| Periode | \qty{19,99}{\milli\second} | \qtyrange{19,331}{19,335}{\milli\second} |
| Frequenz | \qty{50,03}{\hertz} | \qtyrange{51,7207}{51,7309}{\hertz}, Mittel \qty{51,7259}{\hertz} |
| Puls | \qty{1498}{\micro\second} | \qty{1,45}{\milli\second} |
| Tastgrad | \qty{7,50}{\percent} | \qty{7,49}{\percent} |

Aus dem Mittel der vier Ablesungen des Frequenzzählers in [[rc-servo-oszilloskop]] folgt der echte Takt des Oszillators: $4096 \cdot 122 \cdot \qty{51,7259}{\hertz} = \qty{25,848}{\mega\hertz}$. Für die Probe wird `F_OSZ_HZ = 25848000` eingetragen (R16).

## Gleichung 1 aus dem Datenblatt

Den Vorteiler (prescale) für eine gewünschte Frequenz der Pulsweitenmodulation (PWM) gibt das Datenblatt so an (NXP Semiconductors 2009, S. 24):

$$
\text{prescale value} = \mathrm{round}\left(\frac{\text{osc\_clock}}{4096 \times \text{update\_rate}}\right) - 1 \qquad (1)
$$

Umgekehrt liefert ein eingestellter Vorteiler bei einem Takt $f_\mathrm{OSZ}$ die PWM-Frequenz (NXP Semiconductors 2009, S. 13, dort für den externen Takt am Pin EXTCLK):

$$
f_\mathrm{PWM} = \frac{f_\mathrm{OSZ}}{4096 \cdot (\text{prescale} + 1)}
\qquad
T = \frac{4096 \cdot (\text{prescale} + 1)}{f_\mathrm{OSZ}}
\qquad
t_\mathrm{Schritt} = \frac{\text{prescale} + 1}{f_\mathrm{OSZ}}
$$

Eine Periode hat 4096 Schritte, der Zähler läuft von 0 bis 4095. Der Ausgang schaltet beim Zählerstand `LEDn_ON` ein und bei `LEDn_OFF` aus; mit `LEDn_ON` = 0 bleibt er so viele Schritte HIGH, wie der Zählwert angibt (NXP Semiconductors 2009, S. 15 f.).

## Codestellen in main.cpp

Teil 3 von `firmware/src/main.cpp` rechnet den Vorteiler zur Übersetzungszeit aus `F_OSZ_HZ`. Der Auszug (Zeilen 90 bis 104) zeigt den Stand vor der Probe; nach dem Abgleich standen dort damals der gemessene Wert und das neue Rechenbeispiel:

```cpp
constexpr uint32_t F_OSZ_HZ = 25000000;        // [NXP 2009, S. 3] typisch
constexpr uint32_t PWM_FREQ_HZ = 50;           // [Annahme] bei RC-Servos üblich;
                                               // [Waveshare 2018, S. 13] verlangt 50 Hz;
                                               // [Spanner 2019, S. 62]: etwa 50 Hz,
                                               // muss nicht genau eingehalten werden
constexpr uint32_t SCHRITTE_JE_PERIODE = 4096; // [NXP 2009, S. 24, Gl. 1] 12-Bit-Zähler
constexpr uint32_t US_JE_SEKUNDE = 1000000;    // Einheitenumrechnung

// Vorteiler nach [NXP 2009, S. 24, Gl. 1]:
//   Vorteiler = round( F_OSZ / (4096 * f_PWM) ) - 1
//             = round( 25 000 000 / 204 800 ) - 1 = round(122,07) - 1 = 121
// round(a/b) rechnet in Ganzzahlen als (a + b/2) / b.
constexpr uint32_t VORTEILER =
    (F_OSZ_HZ + SCHRITTE_JE_PERIODE * PWM_FREQ_HZ / 2) / (SCHRITTE_JE_PERIODE * PWM_FREQ_HZ) - 1;
```

Teil 5 rechnet eine Pulsbreite in den Zählwert um und zurück (Zeilen 161 bis 170):

```cpp
uint16_t pulsZuZaehlwert(uint16_t puls_us) {
    const uint64_t zaehler = (uint64_t)puls_us * F_OSZ_HZ;
    const uint64_t nenner = (uint64_t)US_JE_SEKUNDE * (VORTEILER + 1);
    return (uint16_t)((zaehler + nenner / 2) / nenner);
}

// Rechnet einen Zählwert zurück in µs, damit die Ausgabe zeigt, was am Stift ankommt.
float zaehlwertZuPuls(uint16_t zaehlwert) {
    return (float)zaehlwert * US_JE_SEKUNDE * (VORTEILER + 1) / F_OSZ_HZ;
}
```

Beim Einrichten gibt die Bibliothek ihren eigenen Vorteiler an den PCA9685 weiter; die Firmware liest ihn zurück, vergleicht ihn mit `VORTEILER` und meldet das Ergebnis (Zeilen 219 bis 234):

```cpp
    pca.setOscillatorFrequency(F_OSZ_HZ);
    pca.setPWMFreq(PWM_FREQ_HZ);
    pca.setOutputMode(true);

    const uint8_t gelesen = pca.readPrescale();
    if (gelesen != VORTEILER) {
        Serial.printf("FEHLER: Vorteiler gelesen %u, erwartet %u. Ausgänge bleiben aus.\n", gelesen,
                      (unsigned)VORTEILER);
        alleAusgaengeAus();
        return false;
    }
    pcaBereit = true;
    fehlversuche = 0;
    Serial.printf("PCA9685 eingerichtet: Vorteiler %u, Periode %.2f ms, Schritt %.2f µs. "
                  "Alle Ausgänge aus.\n",
                  gelesen, SCHRITTE_JE_PERIODE * zaehlwertZuPuls(1) / 1000.0f, zaehlwertZuPuls(1));
```

Die Bibliothek rechnet den Vorteiler in `setPWMFreq` mit Gleitkomma (Adafruit Industries o. J., `Adafruit_PWMServoDriver.cpp`, Zeilen 155 und 160):

```cpp
  float prescaleval = ((_oscillator_freq / (freq * 4096.0)) + 0.5) - 1;
  uint8_t prescale = (uint8_t)prescaleval;
```

## Aufgabe 1: Vorteiler

Welchen Vorteiler rechnet die Firmware mit `F_OSZ_HZ = 25848000`? Rechne einmal mit Gleichung 1 und einmal so, wie der Code in Ganzzahlen rechnet. Kommt die Bibliothek auf denselben Wert, oder meldet die Firmware „FEHLER: Vorteiler gelesen …“?

<details><summary>Lösung</summary>

Gleichung 1: $25\,848\,000 / 204\,800 = 126{,}21$, gerundet 126, minus 1 ergibt **125**.

Ganzzahlen im Code: $(25\,848\,000 + 102\,400) / 204\,800 = 126{,}71$, abgeschnitten 126, minus 1 ergibt 125.

Bibliothek: $126{,}21 + 0{,}5 - 1 = 125{,}71$, die Umwandlung nach `uint8_t` schneidet ab, also 125. Beide Rechnungen stimmen überein, die Firmware meldet keinen Fehler.

</details>

## Aufgabe 2: Zählwert

Welchen Zählwert gibt `pulsZuZaehlwert(1500)` jetzt zurück, und warum nicht mehr 307?

<details><summary>Lösung</summary>

$1500 \cdot 25\,848\,000 / (1\,000\,000 \cdot 126) = 307{,}71$, gerundet **308**.

Ein Schritt ist jetzt kürzer: $126 / \qty{25,848}{\mega\hertz} = \qty{4,875}{\micro\second}$ statt $122 / \qty{25}{\mega\hertz} = \qty{4,880}{\micro\second}$. Für dieselben \qty{1500}{\micro\second} braucht es deshalb etwas mehr Schritte.

</details>

## Aufgabe 3: Ausgabe im Monitor

Was steht nach dem Hochladen in der Zeile „PCA9685 eingerichtet: …“, und was zeigt `?` in der Zeile „F_OSZ …“?

<details><summary>Lösung</summary>

Die Firmware rechnet nur mit `F_OSZ_HZ`, den echten Takt kennt sie nicht:

- „PCA9685 eingerichtet: Vorteiler 125, Periode 19.97 ms, Schritt 4.87 µs.“ Die Periode ist $4096 \cdot \qty{4,8747}{\micro\second} = \qty{19,967}{\milli\second}$; `%.2f` rundet auf zwei Stellen.
- „F_OSZ 25848000 Hz, PWM 50 Hz, Vorteiler 125, Neutral 1500 µs = 308 Schritte“.
- Die Kanalzeilen zeigen weiter „1500 µs“, denn dort steht der verlangte Puls, nicht der gemessene.

</details>

## Aufgabe 4: Oszilloskop

Welche Periode, Frequenz, Pulsbreite und welchen Tastgrad misst das Oszilloskop an Kanal 0 nach `n`? Rechne mit dem echten Takt aus der Ausgangslage.

<details><summary>Lösung</summary>

- Periode: $4096 \cdot 126 / \qty{25,848}{\mega\hertz} = \qty{19,967}{\milli\second}$
- Frequenz: \qty{50,08}{\hertz}
- Puls: $308 \cdot 126 / \qty{25,848}{\mega\hertz} = \qty{1501}{\micro\second}$, die Anzeige zeigt \qty{1,50}{\milli\second}
- Tastgrad: $308 / 4096 = \qty{7,52}{\percent}$

Vorher waren es \qty{19,335}{\milli\second} und \qty{1449}{\micro\second}. Messung und Ausgabe im Monitor stimmen jetzt überein, weil `F_OSZ_HZ` dem echten Takt entspricht. Der Takt kann leicht wandern; dann weicht die Messung um einige Hundertstel Prozent ab.

</details>

## Aufgabe 5: Arm

Was siehst du am Arm, wenn du nach dem Hochladen `n` drückst? Um wie viele Mikrosekunden ändert sich der Puls gegenüber dem Puls, bei dem die Servohörner montiert wurden?

<details><summary>Lösung</summary>

Der Puls steigt von \qty{1449}{\micro\second} auf \qty{1501}{\micro\second}, also um etwa \qty{52}{\micro\second}. Alle vier Servos fahren deshalb ein kleines Stück aus der Stellung, in der die Hörner montiert wurden.

- **Wie weit:** Die Datenblätter widersprechen sich. Waveshare nennt für beide Servos \qtyrange{0,5}{2,5}{\milli\second} für $\pm\qty{90}{\degree}$ (Waveshare o. J., S. 2, nach [[rc-servo-buch-spanner-robotik]]). Das sind \qty{90}{\degree} je Millisekunde, also etwa \qty{4,7}{\degree} für \qty{52}{\micro\second}; so rechnen auch die „üblichen Pulslängen“ für \qtyrange{0}{180}{\degree} (Spanner 2019, S. 67). Das MG90S-Blatt nennt dagegen etwa \qty{1}{\milli\second} und \qty{2}{\milli\second} für die Endlagen bei rund \qty{180}{\degree} Stellbereich (MG90S datasheet o. J.); dieselben Pulsbreiten nennt Spanner (2019, S. 62) für die Maximalausschläge. Das sind \qty{180}{\degree} je Millisekunde, also etwa \qty{9,4}{\degree}. Für den MG996R nennt das Händlerblatt nur etwa \qty{60}{\degree} in jede Richtung und keine Pulsbreite (anzado GmbH o. J.). Der Weg liegt damit zwischen etwa \qty{5}{\degree} und \qty{9}{\degree} und bleibt eine Abschätzung. Gemessen wird er in Etappe 1 mit der Winkeltabelle (O5).
- **Bezug der Zahl:** [[rc-servo-buch-spanner-robotik]] rechnet mit \qty{49}{\micro\second}. Das ist der Abstand der gemessenen \qty{1449}{\micro\second} zu den \qty{1498}{\micro\second}, die die Firmware vor dem Abgleich erwartete. Am Arm zählt der Weg vom alten zum neuen Puls, also \qty{52}{\micro\second}.
- **Welche Richtung:** Das hängt vom Hersteller ab (Spanner 2019, S. 62) und davon, wie der Servo eingebaut ist (Brandes 2022, S. 138). Die beiden Armgelenke sitzen sich gegenüber; sie können deshalb gegensinnig drehen [KI-Ergänzung].

</details>

## Aufgabe 6: genau 50 Hz?

Warum zeigt das Oszilloskop auch mit dem richtigen Takt nicht genau \qty{50}{\hertz}? Welche Frequenzen wären mit Vorteiler 124 und 126 möglich?

<details><summary>Lösung</summary>

Der Vorteiler ist eine ganze Zahl. Ändert er sich um 1, ändert sich die Periode um $1/126$, also um etwa \qty{0,8}{\percent}. Bei \qty{25,848}{\mega\hertz} ergeben sich:

- Vorteiler 124: $25\,848\,000 / (4096 \cdot 125) = \qty{50,48}{\hertz}$
- Vorteiler 125: \qty{50,08}{\hertz}
- Vorteiler 126: $25\,848\,000 / (4096 \cdot 127) = \qty{49,69}{\hertz}$

\qty{50,08}{\hertz} liegt am nächsten an \qty{50}{\hertz}.

Für den Servo spielt das keine Rolle: Die Periode von etwa \qty{20}{\milli\second} muss nicht genau eingehalten werden, die Information steckt in der Pulsbreite (Spanner 2019, S. 62; Spanner 2017, S. 226). Die Pulsbreite stimmt auf einen halben Schritt genau, also auf rund \qty{2,4}{\micro\second}, weil der Zählwert gerundet wird. Deshalb war vor dem Abgleich nicht die Periode von \qty{19,3}{\milli\second} das Problem, sondern der Puls: Er lag mit \qty{1449}{\micro\second} um \qty{51}{\micro\second} unter den verlangten \qty{1500}{\micro\second}.

</details>

## Vorhersage und Messung

Der Wert `25848000` stand ab dem 03.12.2026 in `firmware/src/main.cpp` (heute in `firmware/lib/pwm/pwm.cpp`). Fülle erst die Spalte Vorhersage aus den Aufgaben 1 bis 5 aus, drücke dann `n`, lies den Monitor ab und vergleiche beides mit der Spalte Oszilloskop. Die Spalte Oszilloskop stammt aus Messung 2 in [[rc-servo-oszilloskop]]:

| Größe | Vorhersage | Monitor | Oszilloskop |
|:--------------------------|:--------------------|:--------------------|:--------------------|
| Vorteiler | | | (nicht messbar) |
| Zählwert für \qty{1500}{\micro\second} | | | (nicht messbar) |
| Periode | | | \qtyrange{19,96}{19,97}{\milli\second} |
| Frequenz | | | \qtyrange{50,0749}{50,0860}{\hertz}, Mittel \qty{50,0800}{\hertz} |
| Puls | | | \qty{1,50}{\milli\second} |
| Tastgrad | | | \qty{7,52}{\percent} |
| Bewegung am Arm | | | |

`F_OSZ_HZ = 25848000` trägt die Marke `[gemessen 2026-12-03]` (R16), und die Rechenbeispiele in den Kommentaren von Teil 3 und Teil 5 haben die neuen Zahlen (E6). Beides ist am 03.12.2026 eingetragen. Die Bewegung am Arm zeigt sich nur beim Wechsel des Werts: Wer sie nicht notiert hat, spielt für einen Versuch `25000000` auf, drückt `n` und spielt danach wieder den gemessenen Wert auf [KI-Ergänzung].

# Quellen

Adafruit Industries (o. J.): *Adafruit PWM Servo Driver Library.* Version 3.0.3, Datei `Adafruit_PWMServoDriver.cpp`. Installiert von PlatformIO unter `firmware/.pio/libdeps/`.

anzado GmbH (o. J.): *Datenblatt MG996R Digitaler Servo Motor mit Metall Getriebe.* Roboter-Bausatz.de, ohne Dokumentnummer und Revision. Online unter [roboter-bausatz.de](https://roboter-bausatz.de/media/pdf/15/f5/87/RBS10997-MG996R-Datenblatt.pdf). Abgerufen am 03.12.2026.

Brandes, U. (2022): *ESP32 steuert Roboterauto.* Aachen: Elektor Verlag.

MG90S datasheet (o. J.): *MG90S servo, Metal gear with one bearing.* Ohne Hersteller, Dokumentnummer und Revision. Gelesen in der Kopie unter [w3.braude.ac.il](https://w3.braude.ac.il/wp-content/uploads/2021/03/MG90.pdf). Abgerufen am 03.12.2026.

NXP Semiconductors (2009): *PCA9685. 16-channel, 12-bit PWM Fm+ I2C-bus LED controller.* Product data sheet PCA9685_2, Rev. 02, 16.07.2009. Datei `datenblatt/PCA96_datasheet.pdf`.

Spanner, G. (2017): *Arduino. Schaltungsprojekte für Profis.* 2. Aufl. Aachen: Elektor Verlag.

Spanner, G. (2019): *Robotik und Künstliche Intelligenz.* Aachen: Elektor Verlag.

Waveshare (o. J.): *Technisches Datenblatt & Spezifikationen. Waveshare 17257 – Robot Arm for Pi (no PA).* Ohne Dokumentnummer und Revision. Angabe übernommen aus [[rc-servo-buch-spanner-robotik]].
