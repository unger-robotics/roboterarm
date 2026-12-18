# Zwischenergebnisse 2026-12-10 (für Messblatt A/C/D/E und O5/O6)

Mitschriften: firmware/monitor/2026-12-10_120233_konsole.tsv, 2026-12-10_120022_kamera.tsv (12:00–13:00), 2026-12-10_130030_kamera.tsv (ab 13:00:30)

## Schritt 1 mit Versorgung (7,0 V, 2,4 A)
- Ruhe 0,011 A, Halten 0,058 A, Anlauf nicht abgelesen
- Achse 0: FAHRE 0 95 5 -> links (von oben gegen Uhrzeiger), 0,069 A; Kamera: 86,5° -> 90,5° = 4,0° statt 5° (55,6 µs) -> ca. 13,9 µs/°
- Achse 1: FAHRE 1 95 5 -> Rampe bis 1555,6 µs, Greifer nur ~3 mm hoch, dann Blockade, >1,5 A, Ausgang aus. Servo danach kühl, Gelenk leichtgängig.
- Strg+C (STOPP) hilft nach Rampenende nicht; SPERREN oder Ausgang aus.

## Anschläge von Hand (Versorgung aus)
- Achse 0: Neutral 85,5° (Kamera, Winkel um Achse, 0° = +x). Sichtbar 20°..163° (-65°..+77°). Anschläge per Hand: links 9 Uhr (~180°, ~+95°), rechts 3 Uhr (~0°, ~-85°).
- Achse 1 (links): Kreisbogen R 74,7 mm (Streuung 1,8 mm). oben +1,3° über Neutral (Kamera 97 mm/205 mm; Hand Marker 225, Greifer-Unterkante 195), unten -110° (Kamera 46 mm/92 mm; Hand Marker 105, Greifer 70). Neutral = 1500 µs nur ~1,3° unter oberem Anschlag -> nie > 1500 µs.
- Achse 2 (rechts): oben = eingezogen r 41 mm, Kamera z 114, Hand Marker 130 / Greifer 100; unten = ausgestreckt r 182 mm, Kamera z 51, Hand Marker 70 / Greifer 32. Kreis passt schlecht (19 mm), Servo 1 wanderte mit -> nur Orte, keine Winkel.
- Achse 3 (Greifer): ganz auf 25 mm engste Stelle, 30 mm an der Spitze; ganz zu ohne Kegel: kein Spalt; mit Kegel: 6 mm an engster Stelle (Deutung offen).
- Kamera-Höhe des Markers 13–20 mm zu niedrig gegen Hand (Größe des 15-mm-Markers). Markerkante mit Messschieber prüfen (offen).
- Marker 30–35 mm über Unterkante Greifer (kippt beim Absenken).

## Greifstellung von Hand (13:20, Arm kraftlos, Kegel im Greifer)
- Hand: Marker 50 mm, Greifer-Unterkante 15 mm über Kalibrierfeld
- Kamera (Mittel ab 13:19:40): Marker x 9,6, y 109,4, z ~34 (16 mm zu tief), Drehung 88°, Winkel um Achse 84,8°, r 140,5 mm
- Greifpunkt geschätzt: Marker + 38 mm entlang Greiferachse (~88°) -> etwa (10,9 | 147,4) mm, r ~178 mm von der Drehachse
- Neu gerechnet (Median 13:20:15–13:28:00): Marker (9,6|109,4), Drehung 88,1° -> Greifpunkt (10,9|147,4), r 178,5 mm. Name: "Mitte weit".

## Greifstelle "Mitte nah" (13:29–13:30, kraftlos)
- Hand: Marker 50 mm, Greifer 15 mm
- Kamera: Marker (1,2|88,0), z 34,6, Drehung 91,0° -> Greifpunkt (0,5|126,0), r 156,6 mm
- Bogen auf Markerradius ~117–118 mm von Hand: Winkel 127° (links, x -74) bis 54,5° (rechts, x +65) gesehen, Höhe dabei Kamera 17–35 mm
- "Mitte nah" ist laut Nutzer die nächste Greifstelle.

## Greifstelle "Mitte fern" (13:32:37–13:33:34, kraftlos) = fernste Stelle laut Nutzer
- Kamera: Marker (2,3|141,1), z 35,7, Drehung 91,1° -> Greifpunkt (1,6|179,1), r 209,7 mm (2. Ruhe 13:34:23: (4,4|177,5), r 208,2)
- Bogen von Hand: Markerrichtung geschätzt aus Markerkante (nur 2 Passmarken frei) 15,6° bis 162,6°; Höhe dabei unbekannt
- Ergebnis: Greifring auf dem Tisch ca. 157–210 mm von der Drehachse (Greifpunkt), Mitte des Rings ~183 mm
- Nutzer: Greifer war am Rand des Bogens (16°..163°) noch auf Tischhöhe.

## Zweite FREIGABE aus der Greifstellung (ca. 13:40)
- Anlaufstrom 0,155 A (höchste Anzeige), Haltestrom 0,053 A -> Achse 1 drückt in Neutral nicht an den Anschlag

## PULS Achse 0 (14:39–14:44, 50 µs/s, 7,0 V)
Mitschriften: 2026-12-10_142927_konsole.tsv, 2026-12-10_142931_kamera.tsv. Drehung des Markers aus den Bildecken (Versatz zum Feld 0,21°), weil bei 1000–1200 und 2000 µs eine Passmarke verdeckt ist. Median der letzten 3 s vor dem nächsten Befehl, Streuung je Stufe 0,1–0,3°.

| µs | Drehung ° | gegen 1500 ° |
|--:|--:|--:|
| 1000 | 42,81 | −46,3 |
| 1100 | 53,93 | −35,2 |
| 1200 | 63,19 | −25,9 |
| 1300 | 72,45 | −16,7 |
| 1400 | 80,66 | −8,5 |
| 1500 | 89,15 (Start), 88,90 (von unten), 89,19 (von oben) | 0 |
| 1600 | 96,98 | +7,9 |
| 1700 | 106,08 | +17,0 |
| 1800 | 115,52 | +26,4 |
| 1900 | 124,81 | +35,7 |
| 2000 | 135,36 | +46,3 |

- 1000–2000 µs = 92,6° -> im Mittel 10,8 µs/°; in der Mitte (1400–1600) 16,3° auf 200 µs = 12,3 µs/°, an den Enden 10–11° je 100 µs (nicht linear).
- Kleinere Pulse = Drehung im Uhrzeigersinn (von oben, nach rechts), größere = gegen den Uhrzeigersinn.
- Umkehrspanne an 1500 µs: 0,29° (von unten 88,90°, von oben 89,19°).
- Markerradius um die Drehachse bleibt 112–114 mm.
- 2000 µs = +46° liegt weit vor dem Anschlag von Hand (~+95°), 1000 µs = −46° weit vor ~−85°.
- Absolute Lage (Winkel um die Drehachse = Drehung − 3,28°, Median aus allen Bildern mit 4 Passmarken; 90° = 12 Uhr, 0° = 3 Uhr, 180° = 9 Uhr): 1500 µs = 85,9°, also 4,1° rechts von 12 Uhr (vgl. 85,5° von Hand). 1000 µs = 39,5° (Abstand zum rechten Anschlag ~0° noch ~40°), 2000 µs = 132,1° (Abstand zum linken Anschlag ~180° noch ~48°). 12 Uhr läge bei etwa 1500 + 4,1° × 12,3 µs/° ≈ 1550 µs.
- Nutzer: nichts aufgefallen, Ströme während der Fahrten nicht abgelesen; Halten danach 0,039 A (Achse 0 auf 1500 µs, alle Achsen frei).

## PULS Achse 1 (links), 1500 -> 1000 µs, 50 µs/s
Greifer senkt sich bei kleineren Pulsen. Strom vom Nutzer, Kamera-Median der letzten 3 s je Stufe. Gelenkwinkel aus einem Kreis durch die sechs Markerorte (r, z): Mitte r 49,1 mm, z 172,9 mm, R 64,6 mm, größter Rest 0,4 mm (R von Hand 74,7 mm, Kamera-z hat Maßstabsfehler, Winkel daher nur ungefähr).

| µs | Strom A | r mm | z mm (Kamera) | Winkel gegen 1500 ° |
|--:|--:|--:|--:|--:|
| 1500 | 0,039 | 112,9 | 183,2 | 0 |
| 1400 | 0,034 | 113,9 | 173,2 | −8,9 |
| 1300 | 0,040 | 113,1 | 164,6 | −16,6 |
| 1200 | 0,048 | 110,5 | 153,9 | −26,4 |
| 1100 | 0,050 | 106,9 | 143,1 | −36,5 |
| 1000 | 0,055 | 101,0 | 134,6 | −45,6 |
| 1500 zurück | **0,14** | 112,1 | 181,6 | −1,3 |

- 1000–1500 µs = 45,6° -> 11,0 µs/° (wie Achse 0: 10,8).
- Zurück auf 1500 µs bleibt der Marker 1,3° (1,6 mm) tiefer als vorher, der Strom steigt von 0,039 auf 0,14 A; Achse 0 steht dabei 0,45° weiter links (85,93° -> 86,38°). Ursache offen.
- Nachprüfung: bei 1500 µs (von unten) leichtes Brummen, Strom inzwischen 0,087 A. `PULS 1 1480 50`: Marker bewegt sich nicht (r 112,0, z 181,6 wie bei 1500). `PULS 1 1400 50`: Strom 0,029 A, Marker r 113,5 / z 173,1 (erste Fahrt auf 1400: 113,9 / 173,2) -> Wiederkehr auf 1400 innerhalb 0,4 mm.
- Deutung: Von unten kommend erreicht Achse 1 die Lage von 1500 µs nicht ganz und drückt dauernd (Brummen, 0,09–0,14 A). Vorschlag O5 Achse 1: oben höchstens 1450 µs, bis die Ursache (Anschlag oder Gestänge) geklärt ist.

## PULS Achse 2 (rechts), 1000–2000 µs, 50 µs/s, Achse 1 auf 1400
Kleinere Pulse ziehen den Arm zurück (Greifer zur Drehachse), größere strecken ihn. Strom vom Nutzer. Winkel aus einem Kreis durch die elf Orte: Mitte r 109,1 / z 102,5 mm, R 70,3 mm, größter Rest 1,35 mm (Kamera-z mit Maßstabsfehler, Winkel nur ungefähr). Positiv = strecken.

| µs | Strom A | r mm | z mm (Kamera) | Winkel gegen 1500 ° |
|--:|--:|--:|--:|--:|
| 1000 | 0,029 | 55,4 | 148,0 | −53,3 |
| 1100 | 0,036 | 66,6 | 157,9 | −41,0 |
| 1200 | 0,036 | 78,0 | 165,7 | −29,8 |
| 1300 | 0,036 | 90,6 | 170,1 | −18,9 |
| 1400 | 0,036 | 102,9 | 173,0 | −8,6 |
| 1500 (Start) | – | 113,5 | 173,1 | 0 |
| 1500 von unten | 0,074 | 111,2 | 171,8 | −1,8 |
| 1600 | 0,083 | 122,1 | 171,2 | +7,1 |
| 1700 | 0,068 | 134,6 | 166,5 | +18,2 |
| 1800 | 0,067 | 145,2 | 163,5 | +27,0 |
| 1900 | 0,053 | 156,5 | 154,4 | +38,8 |
| 2000 | 0,054 | 165,9 | 144,1 | +50,2 |
| 1500 von oben | 0,046 (Spitze 0,111) | 115,5 | 172,5 | +1,7 |

- 1000–2000 µs ≈ 103° -> etwa 9,7 µs/° (ungenau wegen Kamera-z).
- Umkehrspanne an 1500 µs: 3,5° bzw. 4,3 mm in r (Achse 0: 0,29°) -> Spiel in Getriebe und Gestänge; Ziele für Achse 2 immer aus derselben Richtung anfahren.
- Achse 0 bleibt dabei auf 85,4–85,9°, Achse 1 läuft nicht sichtbar mit.
- Marker-r von 55 bis 166 mm, Greifer bei 2000 µs noch nicht auf dem Tisch (Kamera z 144).

## PULS Achse 0 jenseits 1000–2000 µs (nach Upload mit Grenzen 500–2500, 15:15–15:22)
Mitschriften: 2026-12-10_151500_konsole.tsv, Kamera wie oben. Drehung aus den Bildecken, Winkel um die Achse = Drehung − 3,24°. Strom rechts durchweg 0,034 A, links 0,045 A, kein Brummen.

| µs | Drehung ° | Winkel um Achse ° | gegen 1500 ° |
|--:|--:|--:|--:|
| 700 | – (Marker aus dem Bild ab 15:18:05) | ≈ 11 (geschätzt) | ≈ −75 |
| 750 | 18,87 | 15,6 | −70,0 |
| 800 | 23,56 | 20,3 | −65,3 |
| 850 | 27,78 | 24,5 | −61,1 |
| 900 | 32,67 | 29,4 | −56,2 |
| 950 | 37,11 | 33,9 | −51,8 |
| 1500 von unten | 88,44 | 85,2 | 0 |
| 2050 | 139,67 | 136,4 | +50,8 |
| 2100 | 145,12 | 141,9 | +56,3 |
| 2150 | 149,32 | 146,1 | +60,5 |
| 2200 | 153,98 | 150,7 | +65,1 |
| 2250 | 159,25 | 156,0 | +70,4 |
| 2300 | 163,80 | 160,6 | +74,9 |
| 2350 | 167,90 | 164,7 | +79,1 |
| 2400 | 172,13 | 168,9 | +83,3 |
| 1500 von oben | 89,09 | 85,9 | 0 |

- Auch an den Enden ≈ 4,6° je 50 µs (≈ 10,9 µs/°), kein Abflachen vor einem Anschlag.
- Bei 750 µs bis 3 Uhr (0°) noch ≈ 16°, bei 2400 µs bis 9 Uhr (180°) noch ≈ 11° (Anschläge von Hand nur grob).
- Umkehrspanne an 1500 µs diesmal 0,65°.
- Grenzprobe `PULS 0 2600 50` lief im Zustand GESPERRT und ergab `FEHLER GESPERRT KEINER`; danach in BEREIT wiederholt: `FEHLER PULS_AUSSERHALB 0 500 2500`, Arm steht. `PULS 0 950 50` wurde angenommen -> neue Firmware läuft.

## PULS Achse 1 unter 1000 µs (15:31–15:35), Achse 0 und 2 auf 1500
Strom vom Nutzer. Marker wird beim Absenken oft nicht erkannt (700, 550, 500 µs gar nicht; 850, 650 nur teilweise), Kamera-z springt (750 µs: 157 mm, Ausreißer). Winkel deshalb nur aus r mit dem Kreis von oben (Mitte r 49,1, R 64,6): Winkel = −acos((r − 49,1)/64,6), gegen 1500 µs (+9,2°). Ungefähr.

| µs | Strom A | r mm | Winkel gegen 1500 ° | Marker im Bild (v px) |
|--:|--:|--:|--:|--:|
| 1000 | 0,053 | 102,1 | −44 | 375 |
| 950 | 0,054 | 98,7 | −49 | 388 |
| 900 | 0,058 | 95,0 | −54 | 401 |
| 850 | 0,065 | 90,7 | −59 | 416 |
| 800 | 0,076 | 86,8 | −63 | 429 |
| 750 | 0,079 | (84,8) | – | 444 |
| 700 | 0,087 | – | – | nicht erkannt |
| 650 | 0,083 | 73,4 | −77 | 474 |
| 600 | 0,094 | 69,7 | −81 | 485 |
| 550 | 0,099 | – | – | nicht erkannt |
| 500 | 0,073 | – | – | nicht erkannt |
| 1400 zurück | 0,111 (Spitze 0,3 bei 100 µs/s) | 111,8 | – | 336 |

- Bildlage wandert gleichmäßig ≈ 13 px je 50 µs bis 600 µs -> kein Anschlag bis 600; Strom auch bei 500 µs klein (0,073 A) -> 500 µs vermutlich noch vor dem Anschlag (von Hand −110°, Schätzung bei 500 µs ≈ −90°).
- Zurück auf 1400 µs (von unten): Haltestrom 0,111 A statt 0,029 A (von oben), Marker 3 mm tiefer/innen, Achse 0 wieder 0,8° weiter links (85,74° -> 86,51°). Gleiches Bild wie beim ersten Rückweg auf 1500: Anfahrt von unten hält mit mehr Strom.
- Gegenprobe (ca. 15:40): `PULS 1 1450 50`, dann `PULS 1 1400 50` (Anfahrt von oben) -> Brummen weg, Strom 0,032 A (vorher 0,111 A nach Anfahrt von unten). Bestätigt: Achse 1 Ziele von oben anfahren (bzw. mit kleinem Überschwingen nach oben und zurück).

## PULS Achse 2 jenseits 1000–2000 µs (15:42–15:45), Achse 0 auf 1500, Achse 1 auf 1400 (von oben)
Winkel aus dem Kreis von Achse 2 oben (Mitte r 109,1 / z 102,5, R 70,3); „R“ = Abstand des Markers von dieser Mitte, wächst er, bewegt sich noch etwas anderes.

| µs | Strom A | r mm | z mm (Kamera) | Winkel gegen 1500 ° | R mm |
|--:|--:|--:|--:|--:|--:|
| 1000 | 0,028 | 54,2 | 146,2 | −55,0 | 70,2 |
| 950 | 0,030 | 49,0 | 140,3 | −61,4 | 71,0 |
| 900 | 0,073 | 46,0 | 138,3 | −64,0 | 72,5 |
| 850 | 0,092 | 38,3 | 132,6 | −70,5 | 76,9 |
| 1500 von unten | 0,081 | 109,8 | 169,6 | – | – |
| 2000 | 0,057 | 164,3 | 146,6 | +47,8 | 70,7 |
| 2050 | 0,057 | 168,6 | 141,0 | +53,5 | 70,9 |
| 2100 | 0,057 | 172,4 | 135,0 | +59,3 | 71,2 |
| 2150 | 0,057 | 175,6 | 130,5 | +63,6 | 72,2 |
| 2200 | 0,057 | 178,6 | 123,9 | +69,3 | 72,7 |
| 1500 von oben | 0,049 (Spitze 0,13) | 115,4 | 172,4 | – | – |

- Einziehen: ab 900 µs steigt der Strom (0,03 -> 0,073 -> 0,092 A), der Schritt 950->900 ist nur 2,6°, bei 850 µs verlässt der Marker den Kreis (R 76,9) und r 38 mm liegt jenseits des Anschlags von Hand (41 mm) -> Anschlag zwischen 900 und 950 µs, bei 850 gibt etwas nach. Vorschlag O5: unten 950 µs.
- Strecken: gleichmäßig ≈ 5,4° je 50 µs, Strom konstant 0,057 A, R bleibt 71–73 -> bis 2200 µs kein Anschlag; r 178,6 mm nahe dem Anschlag von Hand (182 mm). Vorschlag O5: oben 2200 µs.

## Vorschlag O5 (Stand 15:45, noch nicht in achsen.cpp)
| Achse | unten µs | oben µs | Bemerkung |
|:--|--:|--:|:--|
| 0 Drehachse | 750 | 2400 | 700 Marker aus dem Bild |
| 1 links | 500 | 1450 | Ziele von oben anfahren (sonst Brummen, 0,1 A) |
| 2 rechts | 950 | 2200 | Umkehrspanne 3,5° |
| 3 Greifer | offen | offen | |

## PULS Achse 3 (Greifer) ohne Kegel, 100-µs-Schritte (ca. 15:48)
Kleinere Pulse schließen, größere öffnen. Kamera sieht die Backen nicht, nur Angaben des Nutzers.

| µs | Strom A | Stellung |
|--:|--:|:--|
| 1400 | 0,063 | schließt |
| 1300 | 0,063 | |
| 1200 | 0,068 | zu |
| 1500 | 0,050 | |
| 1600 | 0,060 | öffnet |
| 1700 | 0,061 | |
| 1800 | 0,057 | ganz offen („Grenze“) |
| 1500 | 0,063 | |

- Strom steigt beim Schließen auf 1200 kaum -> Backen liegen an, drücken aber (noch) nicht stark. Vorschlag O5: 1200 bis 1800 µs; Öffnung in mm offen (Messblatt Teil E).

## Greifer: Öffnung und Kegel (ca. 15:55, Angaben des Nutzers)
- 1800 µs ganz offen: vorn (Spitze) 55 mm, hinten (engste Stelle an der Greiferöffnung) 45 mm. (Von Hand am Vormittag notiert: 25 mm engste Stelle, 30 mm Spitze – Widerspruch, Messstelle klären.)
- 1200 µs zu, ohne Kegel: Spalt 1–2 mm (einmal gefaltetes Blatt passt durch).
- Mit Kegel stehend, von 1800 aus geschlossen:

| µs | Kegel | Strom A |
|--:|:--|--:|
| 1300 | fällt durch | 0,04 |
| 1250 | hält, leicht beweglich | 0,103 |
| 1200 | hält fest | 0,3–0,4 |

- Deutung: Backen berühren den Kegel zwischen 1300 und 1250 µs; bei 1200 µs drückt der Servo dauernd mit 0,3–0,4 A (blockiert, Wärme). Für B6 vorläufig 1225 µs prüfen (fest genug bei weniger Strom?), Greifzeit kurz halten.
- Vorschlag O5 Achse 3: 1200 bis 1800 µs.

## Nach Upload O5 (16:12)
- `HILFE`: GRENZEN 22.5 171.0 0.0 85.5 40.5 153.0 63.0 117.0 PULS 500 2500 – wie erwartet.
- `FREIGABE`: Achse 1 auf 1450 µs (Start), leises Brummen, 0,078 A. `PULS 1 1400 50` (von oben): 0,034 A.

## B6 Greifstelle anlernen (ab 16:20), Kegel bei (0|120) mm
- Ausgang: FREIGABE, PULS 1 1400, PULS 3 1700, PULS 2 1700/1900, PULS 1 1200/1000: Greifer 65 mm über Tisch (Nutzer), Greifpunkt (12,5|154,0), r 185 -> 35 mm zu weit, 3,6° zu weit rechts.
- PULS 0 1545 (Richtung passt danach auf 0,5°), PULS 1 900/800/700: Marker je 100 µs r −7 bis −10 mm, Kamera-z −5 bis −11 mm (zusammen −26 mm); Nutzer misst Greifer 55 mm über Tisch (nur −10 mm?). Greifpunkt (1,3|127,5), r 158 -> noch 8 mm zu weit. Greifer 1350 µs. Bis zur Taille des Kegels fehlen 44 mm (Nutzer).
- PULS 3 1450, PULS 2 2000, PULS 1 600: Greifer 40 mm (Nutzer, −15), Kamera-z −17; Greifpunkt (2,4|126,1), r 156,8.
- PULS 2 2100, PULS 1 500: Greifer 30 mm (Nutzer, −10), Kamera-z −13; Greifpunkt (3,4|122,9), r 153,6, Richtung 87,6°. Achse 1 an der unteren Grenze. Marker r 116, z 51,6 – bei „Mitte nah“ von Hand (kraftlos) gleicher Radius, aber z 34,6 -> von Hand ging es 17 mm tiefer als mit den O5-Grenzen.
- PULS 2 2180: Greifer 15 mm über Boden, Strom 0,09 A. PULS 3 1250: **Kegel hält fest**, 0,16 A.
- **Angelernte Greifstelle G1 (Kegel bei (0|120) mm): 1545 / 500 / 2180 / 1250 µs.**
- Vor dem Greifen probierte der Nutzer `PULS 2 2250/2280/2300` (über der O5-Grenze 2200; PULS prüft die Tabelle nicht): Marker-z 35,8 / 29,4 / 29,3, dann zurück auf 2200 und 2180.
- Umsetzen (16:44–16:46): PULS 1 800 / 1100 (Anheben: Greifpunkt r 157 -> 177 -> 205 mm, Marker-z 37 -> 59 -> 85), PULS 0 1900, PULS 1 800 / 500, PULS 3 1450, PULS 1 1000. Kegel rutscht beim Schwenken nicht. `PULS 1 480/450/300` -> FEHLER PULS_AUSSERHALB (Grenze 500 greift).
- Ablage: Greifpunkt (−82,4|106,8), r 158,6 mm, Richtung 120,0°; Greifstelle (2,7|126,5), r 157,2 mm, 87,9° -> 32,1° für 355 µs (11,1 µs/°), Radius gleich auf 1,4 mm. Beim Abstellen fehlten etwa 2 mm bis zum Tisch (Nutzer), Kegel steht trotzdem. Marker-z an der Ablage 34 statt 37–39 an der Greifstelle.
- **Angelernte Ablagestelle A1: 1900 / 500 / 2180 / 1450 µs.** Erstes Umsetzen gelungen (1 von 1).
