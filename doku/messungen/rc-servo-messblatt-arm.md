---
titel: "Messblatt Arm: Längen, Pulsbreiten und Greifer"
untertitel: "Zum Ausdrucken und Ausfüllen am Aufbau, zu O6, O7 und B4"
typ: messung
tags: [rc-servo-roboterarm, messung, kinematik, pulsbreite]
verwandt: ["[[rc-servo-kinematik-aruco-erklaeren]]"]
status: entwurf
---

# Messblatt Arm: Längen, Pulsbreiten und Greifer

**KI:** Claude Opus 5.5, von Jan Unger gepromptet und korrigiert · **Version:** 2026-12-14

> [!warning] Stand und Marken dieser Notiz
>
> Die Notiz stammt aus dem Nachbarprojekt und hat den Stand vom 11.12.2026. Marken wie R6, F7, O5, E6 oder M6 verweisen auf die Notiz `rc-servo-anforderungen`, die es in diesem Repo seit dem 13.12.2026 nicht mehr gibt. Heute gilt: F1 bis F14 heißen `ANF-FW-01` bis `ANF-FW-14` und B7 heißt `ANF-FW-15` (Dokument 17, Abschnitt 4.4), R6 ist `ANF-HW-03`, und die gemessenen Werte stehen in Dokument 21. Die Messreihen M1 bis M6 in Dokument 20 sind etwas anderes als die Zeilen M1 bis M7 der früheren Notiz. Die Erklärung „Vom Kamerabild zum Greifpunkt“ liegt seit dem 14.12.2026 ebenfalls im Repo; das KI-Protokoll (Prompts im Wortlaut) ist nicht veröffentlicht, Verweise darauf nennen nur die Herkunft. Pfade wie `roboterarm/…` und `scripts/…`, die Mitschriften unter `firmware/monitor/` und die genannten Commits gehören zum Nachbarprojekt und liegen hier nicht; der Umsetztest heißt hier `experiments/umsetzen.py`. Die Messwerte zu Achse 1 stammen vom MG90S; seit dem 13.12.2026 sitzt dort ein MG996R, die neuen Werte stehen in Dokument 21, Abschnitt „Servotausch an Achse 1“. Die zehn von zehn für B6 vom 11.12.2026 gelten für die damaligen Stellen; nach dem Servotausch gelang der Umsetztest AK-01 am 13.12.2026 zwischen G1 $(0 \mid 144{,}5)$ und A1 $(-87{,}6 \mid 121{,}7)$ zehnmal von zehn (Dokument 21).

Dieses Blatt ersetzt das Messblatt vom 05.12.2026, das als `druck/rc-servo-messblatt-arm.pdf` vorlag und am 08.12.2026 gelöscht wurde. Von Hand gemessen werden die Längen des Arms und des Koppelgetriebes (Teil A), die Zuordnung der Servos (Teil B) und der Greifer (Teil E); die Gelenkwinkel (Teil C) kommen aus Fotos. Den Drehwinkel der Drehachse und die Lage des Greifpunkts misst die Kamera über Marker 10. Die Messung über Papierkreuze und Sehne entfällt deshalb. Aus den Werten entstehen die Achsentabelle nach F2 (O5), das Spiel des Greifers nach B4 (O6) und die Maße für die Umrechnung.

Gegenüber dem alten Blatt hat sich geändert:

- Servoversorgung \qty{12,0}{\volt} mit Strombegrenzung \qty{1,4}{\ampere} (R6, seit 11.12.2026, O13 und O17 geklärt). Das alte Blatt nannte \qty{3}{\ampere}, vom 05.12. bis 11.12.2026 galten \qty{7,0}{\volt} und \qty{2,4}{\ampere}.
- Das Maß $e$ bekommt ein Vorzeichen: Die Backen liegen etwa in der Höhe der Greiferplatte, der Greifpunkt kann also auch über dem Handgelenk liegen.
- Teil D (Drehachse über die Sehne) entfällt, die Kamera misst den Drehwinkel direkt.
- Die Höhe $z_\mathrm{H}$ in Teil C entfällt, die Kamera misst sie über Marker 10 (Streuung \qty{0,8}{\milli\metre}, gemessen am 09.12.2026).
- Bild 1 und Bild 2 zeigen den Arm, wie er gebaut ist (Skizze und Fotos des Nutzers vom 10.12.2026, Montageanleitung von Waveshare 2019): beide Armservos auf der Schulterachse, Kurbel und Koppelstange zum Unterarm, Parallelführung für die Greiferplatte. Teil A hat dafür drei Maße am Koppelgetriebe (A7 bis A9) und eine Höhe als Probe (A10) bekommen.

Stand 10.12.2026: Die Pulsbreiten aller vier Achsen sind mit der Kamera gemessen, die Endanschläge standen damals als O5 in `firmware/lib/achsen/achsen.cpp` (KI-Protokoll Eintrag 28; heutige Werte in der Tabelle unten). Teil D ist damit erledigt. Teil B und C fahren nur noch innerhalb dieser Grenzen. Offen waren damals die Längen (Teil A), die Zuordnung Oberarm und Unterarm (Teil B), die Winkel von Hand (Teil C) und die Öffnung des Greifers, die am 10.12. zweimal verschieden gemessen wurde (Teil E); Teil B und Teil E sind seit 11.12.2026 erledigt.

Stand 11.12.2026: Der Arm fährt vorerst angelernte Stellen an, wie die Greifstelle G1 und die Ablage A1 in `roboterarm/umsetzen.py`; an ihnen wird geprüft, ob Greifen und Ablegen gelingen. O7 bleibt offen. Gemessen werden deshalb zuerst Teil B (erledigt am 11.12.2026), Teil E (Öffnung und Halten erledigt am 11.12.2026) und die Lage des Greifpunkts zu Marker 10 (Teil E, dritte Tabelle: \qty{33}{\milli\metre} vor und \qty{35}{\milli\metre} unter der Markermitte, erledigt am 11.12.2026). Mit \qty{1235}{\micro\second} als Schließstellung gelangen am Nachmittag sieben weitere Umsetzungen, zusammen zehn von zehn für B6 (Teil E). Am Abend folgten Teil A und Teil C (Ergebnisse dort); damit ist das Blatt abgearbeitet. Die Maße braucht die Umrechnung von Ort in Gelenkwinkel, falls O7 so entschieden wird, und das 3D-Modell.

## Was schon gemessen ist

Am 08.12.2026 mit der C270 von oben und von Hand gemessen (KI-Protokoll Eintrag 24):

| Größe | Wert | Herkunft |
|:--|:--|:--|
| Drehachse im Feld | $(-2{,}4 \mid -34{,}0)$ in mm; heute $(-2{,}6 \mid -25{,}5)$, dazwischen $(-3{,}1 \mid -30{,}6)$ vom 09.12. (Stand 2026-12-13, Dokument 21) | Kreis durch 26 Orte von Marker 10, Streuung \qty{1,2}{\milli\metre} |
| Alu-Nabe im Feld | $(-4{,}5 \mid -33{,}5)$ in mm | von oben, Höhe auf \qty{30}{\milli\metre} geschätzt |
| Marker 10 bis Greifpunkt | \qty{38}{\milli\metre} nach vorn, \qty{23}{\milli\metre} nach unten | von Hand gemessen, mit der Kamera geprüft; mit Kegel am Hals seit 11.12.2026 \qty{33}{\milli\metre} und \qty{35}{\milli\metre} (Teil E) |
| Marker 10 über dem Blatt | \qtyrange{22}{23}{\milli\metre} | Greifer liegt auf dem Blatt |
| Kante der festen oberen Platte | \qty{0,28}{\degree} gegen die x-Achse | von oben, bleibt beim Drehen stehen |

Am 10.12.2026 mit `PULS` in Schritten von \qtyrange{50}{100}{\micro\second} und der Kamera gemessen (`doku/messungen/2026-12-10_notizen-anschlaege.md`, KI-Protokoll Eintrag 28):

| Größe | Wert | Herkunft |
|:--|:--|:--|
| Endanschläge nach O5 | damals Achse 0: 750–2400, Achse 1: 500–1450, Achse 2: 950–2200, Achse 3: 1200–\qty{1800}{\micro\second}; heute Achse 0: 575–2500, Achse 1: 600–1450, Achse 2: 950–2325, Achse 3: 1200–\qty{1800}{\micro\second} (Stand 2026-12-13, Dokument 21) | Kamera und Strom am Netzteil, in `achsen.cpp` |
| Achse 0, Drehachse | kleinere Pulse drehen von oben im Uhrzeigersinn; im Mittel \qty{10,8}{\micro\second} je Grad, in der Mitte \num{12,3}; \qty{1500}{\micro\second} liegt \qty{4,1}{\degree} rechts von 12 Uhr; Umkehrspanne \qtyrange{0,29}{0,65}{\degree} | Drehung von Marker 10 |
| Achse 1, Armgelenk links | kleinere Pulse senken den Greifer, etwa \qty{11,0}{\micro\second} je Grad; Ziele von oben anfahren: Von unten brummt das Servo mit \qtyrange{0,09}{0,14}{\ampere}, von oben hält es mit \qty{0,03}{\ampere} | Kreis durch die Markerorte, Winkel nur ungefähr |
| Achse 2, Armgelenk rechts | kleinere Pulse ziehen den Arm ein, größere strecken ihn; etwa \qty{9,7}{\micro\second} je Grad; Umkehrspanne \qty{3,5}{\degree} | wie Achse 1 |
| Greifer | kleinere Pulse schließen; Kegel fällt bei \qty{1300}{\micro\second} durch, hält bei \qty{1250}{\micro\second} mit \qtyrange{0,10}{0,16}{\ampere}, bei \qty{1200}{\micro\second} fest mit \qtyrange{0,3}{0,4}{\ampere} | Angaben des Nutzers |
| Greifring auf dem Tisch | Greifpunkt \qtyrange{157}{210}{\milli\metre} von der Drehachse, Arm kraftlos von Hand geführt; gerechnet mit \qty{38}{\milli\metre} Versatz (seit 11.12. \qty{33}{\milli\metre}, Teil E) und der damaligen Drehachse. Heute erreicht der Greifpunkt innerhalb der Endanschläge in Greifhöhe nur \qtyrange{154,5}{176}{\milli\metre} (Stand 2026-12-13, Dokument 21) | Kamera |
| Höhe von Marker 10 | Kamera \qtyrange{13}{20}{\milli\metre} tiefer als von Hand; Winkel aus Kamerahöhen deshalb nur ungefähr | Vergleich Kamera und Lineal |

Alle Ströme in dieser Tabelle sind am Netzteil bei \qty{7,0}{\volt} abgelesen. Seit 11.12.2026 liegen \qty{12,0}{\volt} an (R6). Der 5-V-Regler des HAT ist ein Schaltregler (O13). Am Netzteil fließt bei gleicher Leistung der Servos deshalb nur etwa $7/12$ des Stroms: Aus \qty{0,16}{\ampere} würden rund \qty{0,09}{\ampere} [gerechnet, gleiche Leistung $U \cdot I$, Wirkungsgrad gleich angenommen]. Die Ströme in Teil C und E werden deshalb neu bei \qty{12,0}{\volt} gemessen.

## Bild 1: Messpunkte in der Seitenansicht

Der Arm von links gesehen, Greifer links wie im Foto vom 10.12.2026, in der Ruhestellung (Achse 0, 2 und 3 auf \qty{1500}{\micro\second}, Achse 1 auf \qty{1400}{\micro\second}, von oben angefahren). Sockel, Wanne und $L_1$ sind nach dem Maßbild von Waveshare gezeichnet (Waveshare o. J., Abschnitt „Dimensions“), $h_0 = \qty{78}{\milli\metre}$ ist aus dessen Seitenansicht abgegriffen [KI-Ergänzung]. Die übrigen Proportionen sind aus den Fotos und dem Teilefoto der Montageanleitung geschätzt (Waveshare 2019, Teileübersicht), die Maße selbst kommen aus Teil A. Die Vorderkante der Bodenplatte steht an der x-Achse des Kalibrierfelds (Foto des Nutzers vom 10.12.2026):

![Seitenansicht des Arms von links in der Ruhestellung mit den Messpunkten S, E, H, G, K, C und Marker 10 und den Maßen A1 bis A10](../images/messungen/rc-servo-messblatt-arm-seitenansicht.svg){width=100%}

So ist der Arm gebaut (Waveshare 2019, Schritte 5 bis 13; Fotos des Nutzers vom 10.12.2026 von links, von vorn und von hinten):

- Beide Armservos sitzen außen an der Wanne, links und rechts. Ihre Wellen liegen auf derselben Achse S.
- Das rechte Servo (Achse 2, vor und zurück) dreht den Oberarm direkt: Sein schwarzes Horn ist an die rechte Schiene des Oberarms geschraubt. Die linke Schiene läuft frei auf einem Bolzen, den die Stütze (Teil 8) auf dem Wannenboden trägt.
- Das linke Servo (Achse 1, hoch und runter) sitzt auf weißen Abstandshülsen und dreht nur die Kurbel S–C. Die Koppelstange C–K zieht und schiebt das hintere Ende der langen Stange K–E–H (Teil 13), die links den Unterarm bildet. Rechts läuft eine kurze Stange E–H mit.
- Kurbel, Koppelstange, hinterer Hebel und Oberarm bilden das Viereck S–C–K–E. In der Ruhestellung zeigt die Kurbel nach hinten und die Koppelstange steht hinter dem Oberarm, wie in der Skizze des Nutzers.
- Die Parallelführung (grau) sitzt rechts und hält die Greiferplatte waagerecht: Die feste Stange F–T hängt an einer Schraube oben hinten in der rechten Wand und führt das Dreieck E–A–T am Ellbogen, die obere Stange A–P den Winkel an der Greiferplatte. In der Seitenansicht liegt F–T fast deckungsgleich hinter C–K.

Achse 1 und Achse 2 haben damit getrennte Wege: Die Kurbel ist nicht mit dem Oberarm verbunden, sie greift erst oben an K am Unterarm an.

Die Messpunkte:

- **S Schulter:** gemeinsame Achse der beiden Servowellen. Von links ist das Gehäuse des linken Servos zu sehen; seine Welle sitzt am vorderen Ende des Gehäuses, auf halber Höhe der schmalen Seite [KI-Ergänzung].
- **E Ellbogen:** Schraube durch die Haken am oberen Ende des Oberarms, an der beide Unterarmstangen hängen.
- **H Handgelenk:** Schraube, an der die Unterarmstange an der Seitenwand der Greiferplatte endet; im Foto von links die hintere Schraube, davor liegen eine kleine Schraube und ein Loch.
- **G Greifpunkt:** Achse des Kegels zwischen den Backenspitzen, in Höhe der Backen (Foto des Nutzers vom 10.12.2026). Steht der Kegel auf dem Tisch, greifen die Backen am Hals, etwa \qty{16}{\milli\metre} über dem Tisch [KI-Ergänzung, aus dem Foto geschätzt; Kegel \qty{24}{\milli\metre} hoch].
- **M Marker 10:** Mitte des Markers auf dem Greiferservo.
- **C Kurbelende:** Schraube am Ende der Kurbel, links in der Wanne, an der die Koppelstange unten hängt.
- **K Koppelpunkt:** Schraube am hinteren Ende der langen Stange links, an der die Koppelstange oben hängt.

Die Winkel: $\alpha$ ist der Winkel des Oberarms gegen die Waagerechte nach vorn, $\beta$ die Neigung des Unterarms gegen die Waagerechte, nach oben positiv und nach unten negativ wie in der Erklärung zur Kinematik.

Die Schrauben F, T, A und P der Parallelführung gehören nicht zu den Messpunkten. Höhen zählen ab der Grundplatte (Tisch) mit dem Kalibrierblatt, also ab derselben Fläche, auf der die Kamera $z = 0$ setzt, nicht ab der blauen Bodenplatte des Arms.

## Bild 2: Draufsicht

Der Arm von oben in der Ruhestellung, Greifer nach vorn. Hier ist zu sehen, was links und was rechts sitzt, und von oben misst sich $r_0$. Die Backen bilden ein vorn offenes Sechseck, der Kegel sitzt zwischen den Spitzen (Foto des Nutzers vom 10.12.2026); das Gestänge ist seitlich nur geschätzt:

![Draufsicht des Arms in der Ruhestellung mit Drehachse, Achse S, den Servos von Achse 1 und 2 und den Maßen A4 und A6](../images/messungen/rc-servo-messblatt-arm-draufsicht.svg){width=85%}

Zum Ausprobieren gibt es das 3D-Modell `rc-servo-arm-3d.html`: Dort lassen sich die vier Achsen in \unit{\micro\second} bewegen und Kegel umsetzen. Seit dem 13.12.2026 rechnet es wie `drivers/kinematik_4dof.py`: $L_1$, $L_2$, $d$ und $e$ aus Teil A, $h_0$ und $r_0$ als wirksame Werte (Teil A, erster Absatz), die Stützstellen von Achse 2 aus Teil C und die von Achse 1 aus der Messung mit dem MG996R vom 13.12.2026 (Dokument 21).

## Vorbereitung

1. Kegel aus der Reichweite des Arms nehmen. Kalibrierblatt und Kamera bleiben, wo sie sind.
2. Netzteil auf \qty{12,0}{\volt} und Strombegrenzung \qty{1,4}{\ampere} (R6, seit 11.12.2026). Die Messwerte vom 10.12.2026 auf diesem Blatt entstanden noch mit \qty{7,0}{\volt} und \qty{2,4}{\ampere}.
3. Arm ohne Strom von Hand ungefähr in die Startstellung bringen: Oberarm senkrecht, Unterarm waagerecht nach vorn, Greifer frei über dem Blatt. `FREIGABE` schaltet jede Achse ohne Rampe auf ihre Startstellung: Achse 0, 2 und 3 auf \qty{1500}{\micro\second}, Achse 1 auf \qty{1450}{\micro\second} (`firmware/README.md`). Steht der Arm anders, schlägt er beim Einschalten hoch.
4. Netzteil an, Konsole starten: `.venv/bin/python -m roboterarm.konsole`.
5. `FREIGABE` eingeben, \qty{4}{\second} warten. Die Firmware schaltet die vier Achsen im Abstand von \qty{1}{\second} ein. Dann `PULS 1 1400 50`: Achse 1 brummt auf \qty{1450}{\micro\second} leise und hört auf \qty{1400}{\micro\second} auf (MG90S; der MG996R brummt dort nicht, Stand 2026-12-13, `firmware/README.md`).
6. Gefahren wird nur mit `PULS <achse> <us> 50`, also \qty{50}{\micro\second} je Sekunde. `PULS` prüft seit 11.12.2026 die Endanschläge (damals die Werte aus der Tabelle oben, heute die aus Dokument 21) und lehnt Werte außerhalb mit `FEHLER PULS_AUSSERHALB` ab, der Arm bleibt dann stehen (F3, `firmware/README.md`). Achse 1 nimmt deshalb nichts über \qty{1450}{\micro\second} an. Achse 1 fährt jedes Ziel von oben an: liegt es höher als die jetzige Stellung, erst \qty{50}{\micro\second} darüber, dann zurück. Beim ersten Anstoßen, Knacken oder Stromsprung am Netzteil sofort Strg+C: Die Konsole sendet dann `STOPP`. Nach dem Ende einer Rampe hilft das nicht mehr, dann `SPERREN` oder Netzteil aus.
7. Für Teil C läuft eine Kameramessung mit: `scripts/marker_protokoll.py` schreibt fünfmal je Sekunde Ort, Höhe und Winkel von Marker 10 mit Uhrzeit nach `firmware/monitor/JJJJ-MM-TT_HHMMSS_kamera.tsv`, neben die Mitschrift der Konsole. Über die Uhrzeit wird danach jeder Pulsbreite ihre Stellung zugeordnet. Claude startet sie vor Teil C; Hände nach jedem Befehl aus dem Bild nehmen.

## Messkopf

Nach M6 gehören zu jeder Messung Aufbau und Messmittel samt Teilung:

| Angabe | Teil B und E, 11.12.2026 | Teil A und C |
|:----------------------|:----------------------------------------|:----------------|
| Datum, Uhrzeit Beginn und Ende | 11.12.2026, 14:50 bis 15:22 Uhr (Mitschrift `2026-12-11_145022_konsole.tsv`, `FREIGABE` 14:50:45, `SPERREN` 15:21:45); Kamera ab 15:08 (`2026-12-11_150803_kamera.tsv`) | 11.12.2026, Teil A ohne Strom bis 16:50 Uhr; Teil C 17:03 bis 17:12 Uhr, Kamera ab 16:53 (`2026-12-11_165331_kamera.tsv`) |
| Netzteil: Spannung und Strombegrenzung laut Anzeige | \qty{12,0}{\volt}, \qty{1,4}{\ampere} (R6) | \qty{12,0}{\volt}, \qty{1,4}{\ampere} (R6) |
| Strom in Ruhe nach `FREIGABE` | nicht notiert; nach `SPERREN` \qty{0,01}{\ampere} (Sitzung `2026-12-11_141557_konsole.tsv`); alle vier Servos mit Greifer auf \qty{1800}{\micro\second} \qty{0,023}{\ampere} (Teil E) | \qty{0,009}{\ampere} (unplausibel, weniger als nach `SPERREN`; nicht nachgemessen) |
| Firmware: Stand laut `git log -1` | `5b3cad3` vom 11.12.2026 (F3: `PULS` prüft die Endanschläge), am Arm geprüft mit `5576f0e` | `5b3cad3` |
| Kamera und Kalibrierblatt unverändert seit der letzten Messung (A5) | nicht notiert; Kamera seit 09.12.2026 auf \qty{525}{\milli\metre} eingestellt | ja (Angabe des Nutzers) |

Messmittel:

| Messmittel | Teilung | für |
|:----------------------|:----------|:----------------------|
| Messschieber | \qty{0,05}{\milli\metre} [Annahme, am eigenen Gerät ablesen] | Teil A, Teil E |
| Geodreieck | \qty{1}{\milli\metre}, \qty{1}{\degree} | Teil A, Teil C, Teil E |
| Stahllineal | \qty{1}{\milli\metre} | A6 |
| iPhone, App „Maßband“, Wasserwaage | \qty{1}{\degree} | Teil C |
| Fotos von links, Kanten mit OpenCV `LineSegmentDetector` | etwa \qty{1}{\degree} (Ergebnis Teil C) | Teil C |
| Netzteil PeakTech 6225 A, Stromanzeige | \qty{0,001}{\ampere} [abgelesen 2026-12-11: die Anzeige zeigt drei Nachkommastellen, etwa \qty{0,017}{\ampere}] | Teil C, Teil E |

## A Längen

Gemessen am 11.12.2026 von Hand, A10 in der Ruhestellung unter Strom (Werte des Nutzers; Ergebnis der Proben unter der Liste). Die Umrechnung im Code rechnet heute mit den wirksamen Werten $h_0 = \qty{85}{\milli\metre}$ und $r_0 = \qty{2,7}{\milli\metre}$ statt der gemessenen 80 und \qty{15}{\milli\metre} (Stand 2026-12-13, Dokument 21).

Gebraucht werden sechs Maße für die Umrechnung (A1 bis A6), drei am Koppelgetriebe (A7 bis A9) und eine Höhe als Probe (A10). A2, A3 und A7 bis A9 sind feste Längen von Teilen; A1, A4, A5 und A6 ändern sich mit der Stellung der Armservos nicht. Sie lassen sich alle ohne Strom messen. Nur A10 gilt für die Ruhestellung unter Strom:

| Maß | Zeichen | von … bis | Messwert in mm |
|:----|:----|:------------------------------------|:------------|
| A1 | $h_0$ | Grundplatte (Tisch) bis Achse S, senkrecht | 80 |
| A2 | $L_1$ | Oberarm: S bis E | 80 |
| A3 | $L_2$ | Unterarm: E bis H | 80 |
| A4 | $d$ | H bis G, waagerecht | 48 |
| A5 | $e$ | H bis G, senkrecht; positiv, wenn G tiefer liegt als H | 10 |
| A6 | $r_0$ | Drehachse bis Achse S, waagerecht, von oben; positiv, wenn S vor der Drehachse liegt | 15 |
| A7 | $k$ | Kurbel: S bis C | 34 |
| A8 | $s$ | Koppelstange: C bis K | 80 |
| A9 | $m$ | hinterer Hebel des Unterarms: E bis K | 33 |
| A10 | $z_\mathrm{H}$ | Grundplatte (Tisch) bis H, senkrecht, in der Ruhestellung | 155 |

Wo und wie gemessen wird:

1. **A2, A3, A8, A9:** mit dem Messschieber von Schraubenmitte zu Schraubenmitte. Sind beide Schraubenköpfe oder Bohrungen gleich groß, ist der Abstand der linken Kanten gleich dem Abstand der Mitten; das lässt sich leichter ablesen. A3 an einer der beiden Unterarmstangen von E bis H, A8 an der Koppelstange links von C bis K, A9 an der langen Stange links von E bis K.
2. **A1:** S ist von außen verdeckt. Das Gehäuse des linken Armservos liegt quer an der Wanne, die Welle sitzt auf halber Höhe der schmalen Gehäuseseite [KI-Ergänzung, am Maßbild im Datenblatt des MG90S prüfen]. Deshalb mit dem Geodreieck hochkant auf dem Tisch die Unterkante und die Oberkante des Gehäuses messen, $h_0$ ist der Mittelwert. Am rechten Servo wiederholen, die Werte sollen gleich sein.
3. **A2 und A7 an S:** an der Schraube in der Mitte des Servohorns anlegen, von innen in der Wanne: A2 rechts am Oberarm bis E, A7 links an der Kurbel bis C. Kommt der Messschieber dort nicht hin, den Oberarm senkrecht stellen (Wasserwaage), die Höhe von E über dem Tisch messen und $h_0$ abziehen: Das ist $L_1$.
4. **A4 und A5:** einen Kegel greifen wie im Foto vom 10.12., Greiferplatte waagerecht (Wasserwaage). Für $e$ die Höhe der Schraube H und die Höhe der Backen am Kegel über dem Tisch messen und voneinander abziehen. Für $d$ das Geodreieck hochkant an die Kegelachse stellen und waagerecht bis zur Mitte der Schraube H messen. Beim Öffnen schwenken die Backenspitzen nach hinten, $d$ gilt deshalb nur mit Kegel [KI-Ergänzung].
5. **A6:** von oben, siehe Bild 2. Das Stahllineal quer über die Wanne legen, mit der Kante über den Mitten der beiden Servowellen. Von dieser Kante rechtwinklig bis zur Schraube in der Mitte der Alu-Nabe messen.
6. **A10:** in der Ruhestellung unter Strom, zusammen mit der ersten Zeile von Teil C (`PULS 1 1400 50`), Geodreieck hochkant auf dem Tisch bis zur Mitte der Schraube H.

Drei Proben zeigen, ob die Maße zusammenpassen [KI-Ergänzung]:

- **Koppelgetriebe:** Sind $k = m$ und $s = L_1$ auf etwa \qty{0,5}{\milli\metre} genau, bilden S, C, K und E ein Parallelogramm. Dann folgt die Neigung des Unterarms allein dem Servo an der Kurbel, gleich wo der Oberarm steht, und Teil C reicht für die Umrechnung. Weichen die Maße ab, hängt $\beta$ von beiden Servos ab. Ohne Messschieber an S geht die Probe auch mit der Wasserwaage: In zwei verschiedenen Stellungen muss die Kurbel so geneigt sein wie der hintere Hebel und die Koppelstange so wie der Oberarm.
- **Höhe:** Mit $\alpha$ und $\beta$ aus der ersten Zeile von Teil C muss $z_\mathrm{H} = h_0 + L_1 \sin\alpha + L_2 \sin\beta$ gelten. Weicht die Rechnung um mehr als etwa \qty{3}{\milli\metre} ab, stimmt ein Maß oder ein Winkel nicht.
- **Greifer:** Von der Mitte von Marker 10 bis H waagerecht $a$ und senkrecht $b$ messen. Dann muss $d = a + x_\mathrm{M}$ und $e = z_\mathrm{M} - b$ gelten, mit $x_\mathrm{M}$ und $z_\mathrm{M}$ aus der dritten Tabelle in Teil E.

Ergebnis der Proben vom 11.12.2026:

- **Koppelgetriebe:** $s = L_1 = \qty{80}{\milli\metre}$, $k = \qty{34}{\milli\metre}$ gegen $m = \qty{33}{\milli\metre}$, also \qty{1}{\milli\metre} Unterschied statt höchstens 0,5. Im Foto `images/messungen/rechterwinkel_als_bezug.jpg` ist der Abstand E–K \num{0,40}-mal so lang wie E–H, mit $L_2 = \qty{80}{\milli\metre}$ also $m \approx \qty{32}{\milli\metre}$ [gerechnet, Schraubenmitten im Foto]. Der Unterschied liegt damit eher in der Ablesung; Teil B zeigt mit dem Auge ebenfalls ein Parallelogramm.
- **Höhe:** Winkel in der Ruhestellung aus dem Foto `images/messungen/rechterwinkel_als_bezug.jpg` (16:48 Uhr, 1500/1400/1500/\qty{1500}{\micro\second}), Bezug ist die Kante eines Anschlagwinkels hinter dem Arm: Oberarm $\alpha \approx \qty{87,8}{\degree}$, nach vorn geneigt, Unterarm $\beta \approx \qty{-2,7}{\degree}$, vorn tiefer [gemessen 2026-12-11, Kanten im Foto angepasst, etwa \qty{0,5}{\degree} unsicher, weil das Handy nicht genau quer zum Arm stand]. Der Nutzer maß $\alpha = \qty{87}{\degree}$ von Hand. Damit $z_\mathrm{H} = 80 + 80 \sin 87{,}8° + 80 \sin(-2{,}7°) \approx \qty{156}{\milli\metre}$ [gerechnet], gemessen \qty{155}{\milli\metre}: Die Probe trägt. Eine erste Messung mit \qty{170}{\milli\metre} ging nicht bis zur Schraube H.
- **Greifer:** $b$ ließ sich nicht messen. Aus $d$, $e$ und Teil E folgen $a = 48 - 33 = \qty{15}{\milli\metre}$ und $b = 35 - 10 = \qty{25}{\milli\metre}$ [gerechnet]; nachzuprüfen an einem Foto von der Seite.

## B Welches Servo bewegt was?

Nach Bild 1 haben Achse 1 und Achse 2 getrennte Wege: Ein Servo dreht den Oberarm, das andere über Kurbel und Koppelstange den Unterarm. Ob S, C, K und E ein Parallelogramm bilden, zeigt die Probe in Teil A. Oberarm heißt hier die Stange S–E, die in der Ruhestellung senkrecht steht, Unterarm die Stange E–H, die waagerecht nach vorn liegt. Dieser Versuch prüft die Zuordnung und zeigt, ob der Unterarm seine Neigung hält. Gemessen am 11.12.2026 bei \qty{12,0}{\volt}, Mitschrift `firmware/monitor/2026-12-11_145022_konsole.tsv`, Beobachtung des Nutzers mit dem Auge:

| Befehl | Beobachtung | Prüfung |
|:--|:--|:--|
| `PULS 1 1300 50` | bewegt: Unterarm, er kippt nach unten | Oberarm bleibt stehen: ja |
| `PULS 1 1450 50` | zurück, erst darüber | |
| `PULS 1 1400 50` | von oben auf \qty{1400}{\micro\second} | |
| `PULS 2 1600 50` | bewegt: Oberarm, er kippt nach vorn | Unterarm hält seine Neigung: ja |
| `PULS 2 1500 50` | zurück | |

Ergebnis: Achse 1 (links) kippt den Unterarm, Achse 2 (rechts) dreht den Oberarm, wie nach den Fotos vom 10.12. erwartet. Fährt nur Achse 2, bleibt der Unterarm waagerecht; fährt nur Achse 1, bleibt der Oberarm stehen (Angabe des Nutzers). Das spricht für das Parallelogramm aus Teil A, ersetzt die Probe mit $k$, $s$ und $m$ aber nicht, weil die Neigung nur mit dem Auge beurteilt ist. Das erste `FREIGABE` ergab `FEHLER PCA_ANTWORTET_NICHT`, das zweite \qty{12}{\second} später `OK`; vermutlich lag die Servoversorgung beim ersten Versuch noch nicht an [Annahme, nicht notiert].

Das passt zu den Kamerawerten vom 10.12.: Achse 1 senkt den Greifer auf einem Kreisbogen um E, Achse 2 zieht ihn zur Drehachse oder streckt ihn.

## C Armgelenke: Winkel je Pulsbreite (Kanal 1 und 2)

Gemessen am 11.12.2026 von 17:03 bis 17:12 Uhr bei \qty{12,0}{\volt}, Ergebnis unter den Tabellen. Die Kamera misst Lage und Höhe des Greifpunkts. Dazu kommen $\alpha$ und $\beta$ aus Fotos von links, auf etwa \qty{1}{\degree} genau; geplant war das Geodreieck hochkant neben dem Gelenk. So lässt sich prüfen, ob Kamera und Winkel zusammenpassen.

> [!tip] Handy statt Geodreieck
>
> - Auf dem iPhone die App „Maßband“, unten „Wasserwaage“, misst auf etwa \qty{1}{\degree} genau, wie das Geodreieck.
> - Das Handy nie auf den Arm legen, es biegt die Achsen der MG90S durch. Nur mit der Kante leicht an einen geraden Teil halten.
> - Gut geeignet, um vorher zu prüfen, ob die Grundplatte waagerecht liegt. Liegt sie schief, steckt die Neigung in jedem Winkel.

Kanal 1, Achse 0 und 2 auf \qty{1500}{\micro\second}; jede Stufe liegt tiefer als die vorige, wird also von oben angefahren. Zeigt der Unterarm nach unten, $\beta$ mit Minus eintragen:

| Befehl | $\alpha$ in ° | $\beta$ in ° | Strom in A | Marker sichtbar? Bemerkung |
|:--------------------|:-------------|:-------------|:----------|:------------------------------|
| `PULS 1 1400 50` | 87,4 | −1,6 | 0,017 | Bezug; ja; Foto 8094 |
| `PULS 1 1300 50` | 86,5 | −10,1 | 0,017 | ja; Foto 8095 |
| `PULS 1 1200 50` | 86,1 | −18,6 | 0,017 | ja; Foto 8096 |
| `PULS 1 1100 50` | 86,2 | −27,0 | 0,017 | ja; Foto 8097 |
| `PULS 1 1000 50` | – | −34 [gerechnet] | 0,021 | ja; kein Foto, $\beta$ aus dem Kameraort |
| `PULS 1 800 50` | 85,9 | −50,6 | 0,043 | ja; Foto 8098 |
| `PULS 1 600 50` | 85,9 | −65,6 | 0,042 | ja, Ort nachgerechnet; Foto 8099 |
| `PULS 1 1450 50` | 87,0 | 0,0 | 0,053 | zurück, erst darüber; ja; Foto 8100 |
| `PULS 1 1400 50` | 86,6 | −1,6 | 0,017 | von oben auf den Bezug; ja; Foto 8101 |

Kanal 2, Achse 0 auf \qty{1500}{\micro\second}, Achse 1 auf \qty{1400}{\micro\second}. Wegen der Umkehrspanne von \qty{3,5}{\degree} erst ganz einziehen und dann nur strecken:

| Befehl | $\alpha$ in ° | $\beta$ in ° | Strom in A | Marker sichtbar? Bemerkung |
|:--------------------|:-------------|:-------------|:----------|:------------------------------|
| `PULS 2 950 50` | 134,7 | −2,9 | 0,020 | eingezogen, unterer Endanschlag; Marker 10 nicht erkannt; Foto 8102 |
| `PULS 2 1100 50` | 124,8 | −3,0 | 0,046 | Marker 10 nicht erkannt; Foto 8103 |
| `PULS 2 1300 50` | 105,3 | −2,2 | 0,029 | ja; Foto 8104 |
| `PULS 2 1500 50` | 87,3 | −1,9 | 0,022 | Bezug; ja; Foto 8105 |
| `PULS 2 1700 50` | 70,1 | −1,7 | 0,020 | ja; Foto 8106 |
| `PULS 2 1900 50` | 52,2 | −1,8 | 0,017 | ja; Foto 8107 |
| `PULS 2 2100 50` | 34,5 | −1,6 | 0,023 | ja; Foto 8108 |
| `PULS 2 2200 50` | 26,4 | −1,8 | 0,025 | gestreckt, oberer Endanschlag; ja; Foto 8109 |
| `PULS 2 1500 50` | 85,4 | −2,6 | 0,024 | zurück; ja; Foto 8110 |

Alle Stufen liegen innerhalb der Endanschläge und sind am 10.12. schon mit der Kamera gefahren worden, die Kamerawerte stehen in `doku/messungen/2026-12-10_notizen-anschlaege.md`. Neu sind $\alpha$ und $\beta$ aus den Fotos und der Strom am Netzteil nach dem Ende jeder Rampe, Achse in Ruhe, für M5 bei \qty{12,0}{\volt}; die Kamera läuft wieder mit, damit beide Messungen über die Uhrzeit zusammenpassen. Ist Marker 10 nicht zu sehen, das in der letzten Spalte vermerken; am 10.12. verschwand er bei Achse 1 ab \qty{850}{\micro\second} zeitweise.

Ergebnis vom 11.12.2026. Claude hat die Stufen auf Wunsch des Nutzers über die Konsole gefahren, eine je Antwort (Mitschrift `firmware/monitor/2026-12-11_170316_konsole.tsv`). Der Nutzer hat je Stufe den Strom am Netzteil abgelesen und ein Foto von links gemacht, das Handy an fester Stelle, dahinter der Anschlagwinkel aus dem Foto `rechterwinkel_als_bezug.jpg`. Die Fotos liegen als JPG mit 1920 Pixel Breite und ohne Ortsdaten in `images/messungen/teil_c1/` (Achse 1, IMG_8094 bis 8101) und `teil_c2/` (Achse 2, IMG_8102 bis 8110), die Originale lokal in `video/`. Zur Stufe \qty{1000}{\micro\second} fehlt das Foto; Bild 8098 zeigt nach dem Winkel \qty{800}{\micro\second}, die Aufnahmezeiten passen dazu.

- **Winkel aus den Fotos:** Die Kanten der Stangen hat ein Liniendetektor gesucht (OpenCV `LineSegmentDetector`), $\beta$ an den beiden Unterarmstangen, $\alpha$ an der vorderen senkrechten Stange, dem Oberarm. Bezug ist die linke Kante des Anschlagwinkels; sie kippt in allen Bildern um \qty{0,5}{\degree}. Die Stangen eines Bildes streuen um etwa \qty{1}{\degree}. Die Ruhestellung aus einem anderen Blickwinkel (Foto von 16:48) ergab $\alpha = \qty{87,8}{\degree}$ und $\beta = \qty{-2,7}{\degree}$ statt 87,4 und −1,6. Die Winkel sind deshalb auf etwa \qty{1}{\degree} genau [gemessen 2026-12-11, Fotos].
- **Probe Koppelgetriebe:** Fährt nur Achse 1, bleibt $\alpha$ bei \qtyrange{85,9}{87,4}{\degree}; fährt nur Achse 2, bleibt $\beta$ bei \qtyrange{-3,0}{-1,6}{\degree}. Die Achsen sind also entkoppelt, wie es das Parallelogramm aus Teil A verlangt. Senkt sich der Unterarm, neigt sich der Oberarm um etwa \qty{1,5}{\degree} nach vorn, vermutlich durch Spiel im Getriebe von Achse 2 unter der Last [KI-Ergänzung].
- **Pulsbreite je Grad:** Achse 1 dreht von 1400 bis \qty{600}{\micro\second} um \qty{64,0}{\degree}, also \qty{12,5}{\micro\second} je Grad, nach unten etwas mehr (\num{11,8} zwischen 1400 und 1100, \num{13,3} zwischen 800 und 600). Achse 2 dreht von 950 bis \qty{2200}{\micro\second} um \qty{108,3}{\degree}, also \qty{11,5}{\micro\second} je Grad [gerechnet, aus der Tabelle]. Die Nennwinkel in `achsen.cpp` rechnen mit \qty{11,1}{\micro\second} je Grad; die Kamera vom 10.12. hatte für Achse 1 \num{11,0} und für Achse 2 \num{9,7} geschätzt.
- **Umkehrspanne Achse 2:** Auf \qty{1500}{\micro\second} von unten ist $\alpha = \qty{87,3}{\degree}$, von oben \qty{85,4}{\degree}, also \qty{1,9}{\degree} Unterschied. Die Kamera sieht dabei \qty{2,6}{\milli\metre} mehr Radius; aus den beiden Winkeln gerechnet sind es ebenfalls \qty{2,6}{\milli\metre}. Am 10.12. waren es \qty{3,5}{\degree}.
- **Probe mit der Kamera:** Aus den Winkeln und den Maßen aus Teil A folgt der Ort von Marker 10 als $r = r_0 + L_1 \cos\alpha + L_2 \cos\beta + a$ und $z = h_0 + L_1 \sin\alpha + L_2 \sin\beta + b$, mit $a = \qty{15}{\milli\metre}$ und $b = \qty{25}{\milli\metre}$ aus der Probe Greifer in Teil A [gerechnet]. Ab 17:02 war eine Passmarke verdeckt, die Mitschrift `2026-12-11_165331_kamera.tsv` hat deshalb keinen Ort. Die Ecken von Marker 10 stehen aber in jeder Zeile. Mit der Kameralage aus einem Bild um 17:19 mit allen vier Passmarken (Kamera unverändert, ihr Ort auf \qty{1}{\milli\metre} wie um 16:53) sind die Orte nachgerechnet, `firmware/monitor/2026-12-11_165331_kamera_nachgerechnet.tsv`; in den Zeilen mit vier Passmarken weichen sie im Mittel \qty{0,1}{\milli\metre} von den alten ab. In allen 15 Stufen mit Foto und Kameraort liegt die Kamera beim Radius \qtyrange{2,2}{4,9}{\milli\metre} unter der Rechnung, im Mittel \qty{3,6}{\milli\metre}, und in der Höhe \qtyrange{12,7}{17,4}{\milli\metre}, im Mittel \qty{14,8}{\milli\metre}; das gilt über \qtyrange{66}{178}{\milli\metre} Radius und \qtyrange{97}{170}{\milli\metre} Höhe [gemessen 2026-12-11, Kamera; gerechnet]. Der feste Versatz in der Höhe ist der bekannte Fehler der Kamerahöhe (\qtyrange{13}{20}{\milli\metre} am 10.12.); der Versatz im Radius kann in $r_0$ oder $a$ stecken. Nach Abzug der beiden Versätze bleiben höchstens \qty{1,4}{\milli\metre} im Radius und \qty{2,6}{\milli\metre} in der Höhe: Armmaße, Fotowinkel und Kamera passen zusammen.
- **$\beta$ bei 1000 µs:** Ohne Foto ist $\beta$ aus dem Kameraort zurückgerechnet, mit beiden Versätzen und $\alpha = \qty{86}{\degree}$: aus dem Radius \qty{-33,4}{\degree}, aus der Höhe \qty{-34,3}{\degree} [gerechnet]. Das liegt auf der Linie zwischen 1100 und \qty{800}{\micro\second}.
- **Strom (M5):** In Ruhe fließen \qtyrange{0,017}{0,029}{\ampere} am Netzteil bei \qty{12,0}{\volt}. Mehr ziehen Achse 1 am oberen Endanschlag \qty{1450}{\micro\second} (\qty{0,053}{\ampere}, sie brummt), Achse 1 mit tief gesenktem Unterarm bei 800 und \qty{600}{\micro\second} (\qty{0,043}{\ampere}) und Achse 2 bei \qty{1100}{\micro\second} (\qty{0,046}{\ampere}). Marker 10 war bei Achse 2 auf 950 und \qty{1100}{\micro\second} nicht zu erkennen.

## D Drehachse (Kanal 0)

Erledigt am 10.12.2026: Die Kamera hat die Drehachse von 750 bis \qty{2400}{\micro\second} gemessen, Werte in der Tabelle oben und je Stufe in `doku/messungen/2026-12-10_notizen-anschlaege.md`. Kleinere Pulse drehen von oben gesehen im Uhrzeigersinn. Bei \qty{750}{\micro\second} fehlen bis zum Anschlag von Hand noch etwa \qty{16}{\degree}, bei \qty{2400}{\micro\second} etwa \qty{11}{\degree}; unter \qty{750}{\micro\second} verlässt Marker 10 das Bild.

## E Greifer (Kanal 3, zu O6)

Die Pulsbreiten sind seit 10.12. bekannt (Tabelle oben). Offen war bis 11.12. die Öffnung: Am Vormittag des 10.12. ergab die Messung von Hand \qty{30}{\milli\metre} an der Spitze und \qty{25}{\milli\metre} an der engsten Stelle, am Nachmittag bei \qty{1800}{\micro\second} \qty{55}{\milli\metre} und \qty{45}{\milli\metre}. Für B4 zählt die Öffnung, mit der der Greifer den Kegel anfährt, und zwar dort, wo der Kegel im Greifer sitzt (B4, Fassung vom 11.12.2026). `roboterarm/umsetzen.py` fährt mit \qty{1450}{\micro\second} an; die Öffnungen bei \qty{1450}{\micro\second} und \qty{1600}{\micro\second} stehen in der Anforderungsnotiz bisher nur als gleichmäßig verteilte Annahme. Deshalb von \qty{1800}{\micro\second} aus schließen und an drei festen Stellen messen, Backen innen, mit dem Messschieber; Strom am Netzteil bei \qty{12,0}{\volt}:

| Befehl | Spitze in mm | Stelle des Kegels in mm | engste Stelle in mm | Strom in A |
|:----------------------|:---------------|:----------------|:---------------|:-------------|
| `PULS 3 1800 50` | 55 | – | 45 | 0,023 |
| `PULS 3 1600 50` | 40 | – | 35 | 0,024 |
| `PULS 3 1500 50` | 35 | – | 25 | 0,033 |
| `PULS 3 1450 50` | 28 | – | 24 | 0,034 |
| `PULS 3 1200 50` | 2 | – | 2 | 0,028 |

Gemessen am 11.12.2026 bei \qty{12,0}{\volt}, Mitschrift `firmware/monitor/2026-12-11_145022_konsole.tsv` ab \qty{1087}{\second}. Der Nutzer hat je Stellung zwei Weiten notiert, an der Spitze und an der engsten Stelle (bestätigt am 11.12.2026). Die Stelle des Kegels ist nicht eigens gemessen. Der Strom ist der Strom aller vier Servos am Netzteil.

Daraus das Spiel nach B4, $(w - \qty{12}{\milli\metre})/2$ mit der Öffnung $w$ [gerechnet, B4]:

| Pulsbreite | Spiel mit $w$ an der Spitze | Spiel mit $w$ an der engsten Stelle | Annahme bisher (Anforderungsnotiz) |
|:----------|:----------|:----------|:----------|
| \qty{1800}{\micro\second} | \qty{21,5}{\milli\metre} | \qty{16,5}{\milli\metre} | \qty{21,5}{\milli\metre} |
| \qty{1600}{\micro\second} | \qty{14}{\milli\metre} | \qty{11,5}{\milli\metre} | \qty{12,5}{\milli\metre} |
| \qty{1500}{\micro\second} | \qty{11,5}{\milli\metre} | \qty{6,5}{\milli\metre} | – |
| \qty{1450}{\micro\second} | \qty{8}{\milli\metre} | \qty{6}{\milli\metre} | \qty{6}{\milli\metre} |

Bei \qty{1450}{\micro\second}, der Öffnung beim Umsetzen, bleiben also \qtyrange{6}{8}{\milli\metre} Spiel; die Annahme in der Anforderungsnotiz lag an der unteren Grenze. Zwischen 1500 und \qty{1450}{\micro\second} ändert sich die engste Stelle kaum, die Spitze um \qty{7}{\milli\metre}.

Danach mit Kegel, Sockel \qty{12}{\milli\metre} (R9), von \qty{1800}{\micro\second} aus schließen:

| Befehl | Kegel hält: ja / locker / nein | Strom in A |
|:--|:--|:--|
| `PULS 3 1250 50` | locker; Spitze \qty{8}{\milli\metre}, engste Stelle \qty{5}{\milli\metre} | 0,028 |
| `PULS 3 1225 50` | ja, fest; Spitze \qty{6}{\milli\metre}, engste Stelle \qty{5}{\milli\metre} | 0,106 |
| `PULS 3 1800 50` | loslassen | |

An der Greifstelle G1 (letzter Abschnitt von Teil E) mit dem Kegel auf dem Tisch: \qty{1250}{\micro\second} „leicht fest“ mit \qty{0,036}{\ampere}, \qty{1200}{\micro\second} „merklich fest“ mit \qty{0,200}{\ampere} (Angaben des Nutzers, 11.12.2026).

\qty{1225}{\micro\second} soll zeigen, ob der Kegel fest sitzt, ohne dass das Servo dauernd blockiert wie bei \qty{1200}{\micro\second} (\qtyrange{0,3}{0,4}{\ampere} bei \qty{7,0}{\volt}). Das ist die Prüfung zu B3 und der Vorversuch zu M1.

Ergebnis vom 11.12.2026: \qty{1225}{\micro\second} hält den Kegel fest mit \qty{0,106}{\ampere}; \qty{1250}{\micro\second} hält ihn nur locker oder leicht fest. Die \qty{0,200}{\ampere} bei \qty{1200}{\micro\second} stammen aus dem anderen Aufbau, mit dem Kegel auf dem Tisch an G1 statt im Greifer eingelegt; mit den \qty{0,106}{\ampere} lassen sie sich nicht direkt vergleichen. Wie stark der Aufbau zählt, zeigt \qty{1250}{\micro\second}, in beiden gemessen: \qty{0,028}{\ampere} eingelegt, \qty{0,036}{\ampere} an G1. Für B3 hat der Nutzer \qty{1235}{\micro\second} gewählt, zwischen locker und fest; `GREIFER_ZU_US` in `roboterarm/umsetzen.py` steht seit 11.12.2026 darauf (vorher \qty{1250}{\micro\second}). Wichtig für die Bewertung: Mit \qty{1250}{\micro\second} hat `roboterarm/umsetzen.py` am 11.12.2026 dreimal von drei umgesetzt (Mitschriften `2026-12-11_142741_umsetzen.tsv` und `2026-12-11_143142_umsetzen.tsv`, Commit `de33d2e`): Der Kegel blieb beim Heben auf \qty{1100}{\micro\second} und beim Schwenken im Greifer und stand an der Ablage. „Locker“ heißt hier also nicht, dass der Kegel herausrutscht; \qty{1235}{\micro\second} gibt nur mehr Reserve. Am Arm geprüft ist \qty{1235}{\micro\second} seit dem Nachmittag des 11.12.2026: `roboterarm/umsetzen.py` hat damit siebenmal von sieben umgesetzt (Mitschrift `2026-12-11_155618_umsetzen.tsv`, Commit `d6171ca`), mit den drei Umsetzungen bei \qty{1250}{\micro\second} zehn von zehn für B6, in beiden Richtungen. Den Strom bei \qty{1235}{\micro\second} hat dabei niemand abgelesen; vorhergesagt waren \qtyrange{0,036}{0,106}{\ampere}. Die Vorhersage aus KI-Protokoll Eintrag 33, \qty{0,09}{\ampere} bei \qty{1250}{\micro\second}, trifft nicht: gemessen sind \qtyrange{0,028}{0,036}{\ampere}. Bei \qty{1200}{\micro\second} passt das Verhältnis $0{,}200 / (0{,}3 \ldots 0{,}4) \approx 0{,}5 \ldots 0{,}67$ zu $7/12 \approx 0{,}58$. Bei \qty{1250}{\micro\second} hängt der Strom offenbar mehr davon ab, wie fest die Backen gerade anliegen, als von der Spannung [KI-Ergänzung].

Zuletzt die Lage des Greifpunkts zu Marker 10, mit Kegel im Greifer bei \qty{1250}{\micro\second}, Greiferplatte waagerecht (Wasserwaage). Die Kamera rechnet bisher mit \qty{38}{\milli\metre} nach vorn und \qty{23}{\milli\metre} nach unten (08.12.2026); in den Fotos vom 10.12. liegt die Markermitte eher \qtyrange{30}{36}{\milli\metre} über der Greifhöhe [KI-Ergänzung, aus den Fotos geschätzt]. Die Werte gehen in den Greifpunkt aus dem Kamerabild ein und damit in B2 und M4:

| Maß | von … bis | Messwert in mm | bisher |
|:----|:------------------------------------|:------------|:------------|
| $x_\mathrm{M}$ | Mitte Marker 10 bis Kegelachse, waagerecht, von oben mit dem Geodreieck | 33, Kamera | \qty{38}{\milli\metre} |
| $z_\mathrm{1}$ | Tisch bis Mitte Marker 10, senkrecht, Geodreieck hochkant | 50 | \qtyrange{22}{23}{\milli\metre}, Greifer auf dem Blatt |
| $z_\mathrm{2}$ | Tisch bis Mitte der Backen am Kegel, senkrecht | 15 | etwa \qty{16}{\milli\metre} [KI-Ergänzung] |
| $z_\mathrm{M}$ | $z_\mathrm{1} - z_\mathrm{2}$, gerechnet | 35 | \qty{23}{\milli\metre} |

Am einfachsten an der Greifstelle G1: Kegel bei Feld $(0 \mid 120)$ in mm aufstellen (damalige Stelle G1; heute liegt G1 bei $(0 \mid 144{,}5)$, und `PULS 1 500 50` lehnt die Firmware ab, weil Achse 1 erst bei \qty{600}{\micro\second} beginnt; Stand 2026-12-13, Dokument 21), dann dieselbe Folge wie in `roboterarm/umsetzen.py` (`plane_umsetzen`), aus der Ruhestellung:

```text
PULS 3 1450 50
PULS 1 1100 50
PULS 0 1545 50
PULS 2 2180 50
PULS 1 800 50
PULS 1 500 50
PULS 3 1250 50
```

Danach messen, ohne den Arm zu berühren.

Stand 11.12.2026: Die Folge ist gefahren und gemessen. Die Kamera hat mitgeschrieben (`firmware/monitor/2026-12-11_150803_kamera.tsv`, Mitschrift der Konsole ab \qty{1694}{\second}). An G1 mit gegriffenem Kegel liegt Marker 10 bei $(3{,}4 \mid 86{,}7)$ in mm, Streuung \qty{0,1}{\milli\metre}, über drei Abschnitte mit 1250, 1200 und wieder \qty{1250}{\micro\second}. Der Kegel stand genau bei $(0 \mid 120)$ (Angabe des Nutzers). Seine Achse liegt damit \qty{33}{\milli\metre} vor der Markermitte, in Richtung von der Drehachse weg, und \qty{5}{\milli\metre} quer dazu [gerechnet, Abstand der beiden Punkte zerlegt nach der Richtung Drehachse–Marker; mit der Drehachse vom 08.12. oder vom 09.12. gleich auf \qty{0,3}{\milli\metre}]. Das ist weniger als die \qty{38}{\milli\metre}, mit denen die Kamera bisher rechnet; im Programmcode steht der Wert nicht, er ging nur in die Auswertungen vom 10.12. ein. Die \qty{5}{\milli\metre} quer zeigen, dass Marker 10 nicht genau auf der Mittellinie des Greifers sitzt oder die Backen den Kegel beim Schließen seitlich verschoben haben [KI-Ergänzung]. Von Hand gemessen an G1 mit \qty{1250}{\micro\second}: $z_1 = \qty{50}{\milli\metre}$, $z_2 = \qty{15}{\milli\metre}$, also $z_\mathrm{M} = \qty{35}{\milli\metre}$ statt 23 [gemessen 2026-12-11, Geodreieck]. Das liegt in der Spanne \qtyrange{30}{36}{\milli\metre} aus den Fotos; die \qty{23}{\milli\metre} vom 08.12. galten mit dem Greifer auf dem Blatt, nicht am Hals des Kegels [KI-Ergänzung]. Die Kamera sah den Marker an G1 \qtyrange{37}{41}{\milli\metre} hoch, also \qtyrange{9}{13}{\milli\metre} tiefer als von Hand, etwas weniger als die \qtyrange{13}{20}{\milli\metre} vom 10.12. Für den Greifpunkt aus dem Kamerabild gilt damit: \qty{33}{\milli\metre} vor und \qty{35}{\milli\metre} unter der Markermitte. Die Höhe des Markers aus der Kamera, \qtyrange{37}{41}{\milli\metre}, taugt wegen des bekannten Fehlers von \qtyrange{13}{20}{\milli\metre} nicht für $z_\mathrm{1}$. Beim Schließen von 1250 auf \qty{1200}{\micro\second} sinkt sie um \qty{3,7}{\milli\metre} und steigt beim Öffnen auf \qty{1250}{\micro\second} um \qty{2,8}{\milli\metre} wieder [gemessen 2026-12-11, Kamera].

Zurück mit `PULS 3 1450 50`, `PULS 1 1150 50`, `PULS 1 1100 50` (höheres Ziel von oben), dann `PULS 2 1500 50`, `PULS 1 1450 50`, `PULS 1 1400 50`, `PULS 0 1500 50`.

## Ende

`SPERREN` eingeben, dann das Netzteil ausschalten. Das Blatt abfotografieren oder die Werte in den Chat schreiben. Daraus entstehen:

- die Achsentabelle nach F2 mit gemessenen Endanschlägen (O5): seit 10.12.2026 in `achsen.cpp`,
- die Öffnungsweite beim Anfahren und damit das Spiel für B4 (O6) aus Teil E, dazu die Schließstellung nach B3: seit 11.12.2026 gemessen, bei \qty{1450}{\micro\second} \qtyrange{6}{8}{\milli\metre} Spiel, fest bei \qty{1225}{\micro\second} mit \qty{0,106}{\ampere}, gewählt \qty{1235}{\micro\second},
- die Lage des Greifpunkts zu Marker 10 für den Greifpunkt aus dem Kamerabild (Teil E): seit 11.12.2026 \qty{33}{\milli\metre} nach vorn aus der Kamera und \qty{35}{\milli\metre} nach unten von Hand,
- die Zuordnung der Gelenke (Teil B): seit 11.12.2026 bestätigt,
- die Winkel als Probe für die Kamera und die Ströme je Stellung für M5 (Teil C): seit 11.12.2026 aus Fotos gemessen, \qty{12,5}{\micro\second} je Grad an Achse 1 und \qty{11,5}{\micro\second} je Grad an Achse 2, Kamera und Rechnung bis auf feste Versätze gleich,
- die Armmaße $h_0$, $L_1$, $L_2$, $d$, $e$, $r_0$ für die Umrechnung von Ort in Gelenkwinkel, dazu $k$, $s$, $m$ für das Koppelgetriebe (Teil A, zu O7): seit 11.12.2026 gemessen, Probe der Höhe auf \qty{1}{\milli\metre}.

# Quellen

Waveshare (2019): *Robot Arm Assembly.* Montageanleitung zum Robot Arm for Pi, 1 S., PDF-Stand 23.04.2019. Datei `datenblatt/Robot_arm_kit_assembly_en.pdf`.

Waveshare (o. J.): *Robot Arm for Pi. 4-DOF Metal Robot Arm Kit for Raspberry Pi.* Produktseite, Abschnitt „Dimensions“ mit Maßbild. Online unter [waveshare.com](https://www.waveshare.com/robot-arm-for-pi.htm). Gelesen am 10.12.2026 als Bildschirmfoto des Nutzers.
