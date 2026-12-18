---
titel: "Achsenbereiche: was die Servos anfahren können"
untertitel: "Bereiche nach O5 und Prüfung der Anzeige „Achsen · Pulsbreite“"
typ: messung
tags: [rc-servo-roboterarm, messung, pulsbreite, achsen]
verwandt: ["[[rc-servo-messblatt-arm]]", "[[rc-servo-kinematik-aruco-erklaeren]]"]
status: entwurf
---

# Achsenbereiche: was die Servos anfahren können

**KI:** Claude Opus 5.5, von Jan Unger gepromptet und korrigiert · **Version:** 2026-12-14

> [!warning] Stand und Marken dieser Notiz
>
> Die Notiz stammt aus dem Nachbarprojekt und hat den Stand vom 11.12.2026; nur der Nachtrag zu den Grenzen und die Zeile zu Achse 1 in der ersten Tabelle sind vom 13.12.2026. Marken wie R6, F7, O5, E6 oder M6 verweisen auf die Notiz `rc-servo-anforderungen`, die es in diesem Repo seit dem 13.12.2026 nicht mehr gibt. Heute gilt: F1 bis F14 heißen `ANF-FW-01` bis `ANF-FW-14` und B7 heißt `ANF-FW-15` (Dokument 17, Abschnitt 4.4), R6 ist `ANF-HW-03`, und die gemessenen Werte stehen in Dokument 21. Die Messreihen M1 bis M6 in Dokument 20 sind etwas anderes als die Zeilen M1 bis M7 der früheren Notiz. Die Erklärung „Vom Kamerabild zum Greifpunkt“ (Unger 2026d) liegt seit dem 14.12.2026 ebenfalls im Repo; das KI-Protokoll (Prompts im Wortlaut) ist nicht veröffentlicht, Verweise darauf nennen nur die Herkunft.

Die Notiz fasst zusammen, welchen Bereich jede Achse anfahren darf und wie weit sich der Arm dabei bewegt. Die Grenzen stehen seit dem 10.12.2026 als O5 in der Achsentabelle der Firmware (Unger 2026c), die Messwerte in den Notizen zu den Anschlägen vom selben Tag (Unger 2026b). Der zweite Teil prüft die Anzeige „Achsen · Pulsbreite in µs“ (Unger 2026e) gegen diese Werte.

## Anfahrbare Bereiche

Pulsbreite und Nennwinkel sind die Grenzen der Firmware, die Bewegung am Arm ist mit der C270 über Marker 10 gemessen:

| Achse | Servo, Kanal | Pulsbreite | Nennwinkel für `FAHRE` | Bewegung am Arm, gemessen |
|:--|:--|:--|:--|:--|
| 0 Drehen | MG996R, 0 | \qtyrange{750}{2400}{\micro\second} | \qtyrange{22,5}{171}{\degree} | \qty{153}{\degree}: \qty{74}{\degree} rechts bis \qty{79}{\degree} links von 12 Uhr |
| 1 links, hoch/runter | MG996R seit 13.12.2026 (Zeile gemessen mit MG90S), 1 | \qtyrange{500}{1450}{\micro\second} | \qtyrange{0}{85,5}{\degree} | rund \qty{85}{\degree}: Unterarm $\beta$ von etwa \qty{5}{\degree} bis etwa \qty{-80}{\degree} |
| 2 rechts, vor/zurück | MG90S, 2 | \qtyrange{950}{2200}{\micro\second} | \qtyrange{40,5}{153}{\degree} | etwa \qty{103}{\degree} zwischen \qty{1000}{\micro\second} und \qty{2000}{\micro\second} |
| 3 Greifer | MG90S, 3 | \qtyrange{1200}{1800}{\micro\second} | \qtyrange{63}{117}{\degree} | Spalt \qtyrange{1}{2}{\milli\metre} bis \qty{55}{\milli\metre} an der Spitze |

> **Nachtrag 13.12.2026:** Achse 1 trägt seit dem 13.12.2026 einen MG996R statt des MG90S, bei gleichem Gestänge. Die Grenzen sind jetzt \qtyrange{600}{1450}{\micro\second}, denn unter etwa \qty{600}{\micro\second} dreht der MG996R nicht weiter. Achse 0 steht inzwischen auf \qtyrange{575}{2500}{\micro\second}, Achse 2 auf \qtyrange{950}{2325}{\micro\second} (12.12.2026). Die Tabelle oben ist der Stand vom 10.12.2026; Befund und aktuelle Werte in Dokument 21.

Die Bewegung und die Gründe für die Grenzen je Achse (Unger 2026b, 2026c):

- **Achse 0, Drehen:** \qty{15,6}{\degree} bis \qty{168,9}{\degree} um die Achse, mit \qty{0}{\degree} = 3 Uhr und \qty{90}{\degree} = 12 Uhr. Bei \qty{700}{\micro\second} verlässt Marker 10 das Bild; bei \qty{2400}{\micro\second} fehlen bis zum Anschlag von Hand noch etwa \qty{11}{\degree}. Der Strom bleibt bei \qtyrange{0,034}{0,045}{\ampere}.
- **Achse 1, links, hoch/runter:** $\beta$ etwa \qty{5}{\degree} bei \qty{1450}{\micro\second} und \qty{-72}{\degree} bei \qty{600}{\micro\second}. Darunter erkennt die Kamera den Marker nicht; für \qty{500}{\micro\second} schätzt die Rohnotiz etwa \qty{-90}{\degree} gegen \qty{1500}{\micro\second} (Unger 2026b), mit $\beta = \qty{9,2}{\degree}$ bei \qty{1500}{\micro\second} also etwa \qty{-80}{\degree} [gerechnet]. Oben ist bei \qty{1450}{\micro\second} Schluss, weil der Servo ab \qty{1500}{\micro\second}, von unten angefahren, brummt und \qtyrange{0,09}{0,14}{\ampere} zieht. Unten bis \qty{500}{\micro\second} kein Anschlag, höchstens \qty{0,099}{\ampere}; der Anschlag von Hand liegt \qty{110}{\degree} unter der Stellung bei \qty{1500}{\micro\second}, also bei $\beta \approx \qty{-101}{\degree}$ [gerechnet].
- **Achse 2, rechts, vor/zurück:** gemessen nur von \qtyrange{1000}{2000}{\micro\second}, \qty{-53}{\degree} bis \qty{50}{\degree} gegen \qty{1500}{\micro\second}; der Marker liegt dabei \qtyrange{55}{166}{\milli\metre} von der Drehachse. Unten ist bei \qty{950}{\micro\second} Schluss, weil ab \qty{900}{\micro\second} der Strom steigt und bei \qty{850}{\micro\second} das Gestänge nachgibt. Oben bis \qty{2200}{\micro\second} gleichmäßig, \qty{0,057}{\ampere}.
- **Achse 3, Greifer:** \qty{1200}{\micro\second} zu, Spalt \qtyrange{1}{2}{\milli\metre}; \qty{1800}{\micro\second} ganz offen, \qty{55}{\milli\metre} an der Spitze. Ein Kegel hält ab \qty{1250}{\micro\second}.

Dazu gilt für alle Achsen:

- `PULS` nimmt seit 11.12.2026 nur Pulsbreiten innerhalb der Tabelle oben an, wie `FAHRE` (F3). Dahinter prüft die Firmware den Bereich aus dem Handbuch des HAT, \qtyrange{500}{2500}{\micro\second} (Waveshare 2018, S. 13). Wer nach einem Umbau neu ausmessen muss, weitet die Tabelle in `firmware/lib/achsen/achsen.cpp` bewusst und baut neu (`firmware/README.md`).
- Der Nennwinkel ist nur aus der Pulsbreite umgerechnet, (µs − 500) · 0,09, und kein Gelenkwinkel am Arm. Gemessen sind \qtyrange{10,8}{12,3}{\micro\second} je Grad an Achse 0, etwa \qty{11,0}{\micro\second} je Grad an Achse 1 und \qty{9,7}{\micro\second} je Grad an Achse 2 (Unger 2026b).
- Die Winkel der Achsen 1 und 2 sind nur ungefähr, weil die Kamerahöhe $z$ einen Maßstabsfehler hat (Unger 2026b). Die Fotos in Teil C von [[rc-servo-messblatt-arm]] (11.12.2026) ergeben \qty{12,5}{\micro\second} je Grad an Achse 1 und \qty{11,5}{\micro\second} je Grad an Achse 2.
- Achse 2 hat \qty{3,5}{\degree} Umkehrspanne, Achse 0 nur \qtyrange{0,3}{0,65}{\degree}. Ziele für Achse 2 deshalb immer aus derselben Richtung anfahren.
- Offen (Stand 10.12.2026): Achse 2 außerhalb \qtyrange{1000}{2000}{\micro\second} und Achse 1 unter \qty{600}{\micro\second} sind nicht mit der Kamera gemessen. Heute ist Achse 2 oben bis \qty{2325}{\micro\second} mit der Kamera gemessen [gemessen 2026-12-12, `config/waveshare_4dof.yaml`], und Achse 1 endet mit dem MG996R bei \qty{600}{\micro\second}.

## Prüfung der Anzeige „Achsen · Pulsbreite“

Die Anzeige hat vier Schieberegler mit den Bereichen der Achsen und einen Winkel unter jedem Regler (Unger 2026e). Im Bildschirmfoto standen Achse 0 auf \qty{1380}{\micro\second} mit „$\varphi$ = \qty{15,2}{\degree} ab 12 Uhr“, Achse 1 auf \qty{1120}{\micro\second} mit „Unterarm $\beta$ = \qty{25,5}{\degree}“, Achse 2 auf \qty{1500}{\micro\second} mit „Oberarm $\alpha$ = \qty{90,0}{\degree}“ und Achse 3 auf \qty{1500}{\micro\second} mit „Öffnung etwa \qty{30}{\milli\metre}“; darunter die Taste „Neutralstellung“.

### Was stimmt

Bereiche, Kanäle und Bewegungsrichtungen der Anzeige passen zur Firmware vom 10.12.2026 und zu R13 (Unger 2026a); zu den heutigen Grenzen passen die Bereiche nicht mehr (Nachtrag oben):

| Achse | Anzeige | Firmware und Messung | Ergebnis |
|:--|:--|:--|:--|
| 0 Drehen | \qtyrange{750}{2400}{\micro\second} | \qtyrange{750}{2400}{\micro\second}, Kanal 0, MG996R | stimmt |
| 1 links, hoch/runter | \qtyrange{500}{1450}{\micro\second} | \qtyrange{500}{1450}{\micro\second}; kleinere Pulse senken den Greifer | stimmt |
| 2 rechts, vor/zurück | \qtyrange{950}{2200}{\micro\second} | \qtyrange{950}{2200}{\micro\second}; kleinere Pulse ziehen den Arm ein | stimmt |
| 3 Greifer auf/zu | \qtyrange{1200}{1800}{\micro\second} | \qty{1200}{\micro\second} zu, \qty{1800}{\micro\second} offen | stimmt |

- Links und rechts entsprechen R13: Kanal 1 links, Kanal 2 rechts, mit Blick vom XIAO zum Greifer.
- Die Knöpfe der Regler stehen anteilig richtig, zum Beispiel Achse 1 mit \qty{1120}{\micro\second} bei \qty{65}{\percent} der Strecke.
- Achse 2 als Oberarm ($\alpha$) und Achse 1 als Unterarm ($\beta$) passen zu den Messungen [KI-Ergänzung]: Verbindet man die beiden Kreise aus den PULS-Fahrten, liegt der Ellbogen etwa \qty{71}{\milli\metre} fast senkrecht über einem Schulterpunkt. Der Oberarm steht bei \qty{1500}{\micro\second} also bei $\alpha \approx \qty{86}{\degree}$, die Anzeige nennt \qty{90}{\degree}; der Unterschied liegt im Rahmen des Höhenfehlers der Kamera. Die Erklärung zur Kinematik führt diese Zuordnung noch als offen (Unger 2026d); belegt ist sie erst mit Teil B des Messblatts.

### Was nicht passt

1. **Achse 1, Vorzeichen von $\beta$.** Bei \qty{1120}{\micro\second} ist der Greifer abgesenkt. Der Unterarm steht bei \qty{1500}{\micro\second} bei \qty{9,2}{\degree} (Unger 2026b); mit etwa \qty{11}{\micro\second} je Grad folgt für \qty{1120}{\micro\second} $\beta \approx 9{,}2 - 380/11 \approx \qty{-25,3}{\degree}$ [KI-Ergänzung]. Nach unten ist $\beta$ negativ (Unger 2026d). Die Anzeige zeigt \qty{25,5}{\degree}: Der Betrag stimmt, das Minus fehlt.
2. **Achse 0, Richtung von $\varphi$.** Kleinere Pulse drehen im Uhrzeigersinn, \qty{1380}{\micro\second} liegt also rechts von 12 Uhr; „ab 12 Uhr“ nennt die Richtung nicht. Zwischen den Messpunkten \qty{1300}{\micro\second} (\qty{69,2}{\degree} um die Achse) und \qty{1400}{\micro\second} (\qty{77,4}{\degree}) liegt \qty{1380}{\micro\second} bei etwa \qty{75,8}{\degree}, also \qty{14,2}{\degree} rechts von 12 Uhr [KI-Ergänzung; gerechnet, lineare Interpolation]. Wie die Anzeige auf \qty{15,2}{\degree} kommt, lässt sich nicht mehr prüfen: Ihr Quelltext vom 10.12.2026 liegt nicht im Projekt, die Fassungen im Repo rechnen schon mit der gemessenen Tabelle. Mit dem Nennwert \qty{11,1}{\micro\second} je Grad und \qty{1500}{\micro\second} = 12 Uhr ergäben sich etwa \qty{10,8}{\degree} [gerechnet]. Legt man 12 Uhr dagegen auf etwa \qty{1550}{\micro\second}, wie die Rohnotiz aus der Messung ableitet (Unger 2026b), ergeben sich $(1550 - 1380) \cdot 0{,}09 \approx \qty{15,3}{\degree}$ [gerechnet]; das trifft die Anzeige bis auf Rundung, ist aber nur eine Vermutung [KI-Ergänzung]. In der Mitte sind \qty{12,3}{\micro\second} je Grad gemessen. Vorschlag: „$\varphi \approx \qty{14}{\degree}$ rechts von 12 Uhr“.
3. **Taste „Neutralstellung“.** Setzt sie alle Achsen auf \qty{1500}{\micro\second}, liegt Achse 1 außerhalb ihres Bereichs \qtyrange{500}{1450}{\micro\second} und brummt, wenn sie von unten kommt. Die Firmware nimmt nach `FREIGABE` für Achse 1 deshalb \qty{1450}{\micro\second} als Startstellung (Unger 2026c).

Am Rand: „Öffnung etwa \qty{30}{\milli\metre}“ bei \qty{1500}{\micro\second} setzt voraus, dass sich der Greifer gleichmäßig öffnet. Gemessen sind nur die Enden mit \qtyrange{1}{2}{\milli\metre} und \qty{55}{\milli\metre}; dazwischen ergeben sich rund \qty{28}{\milli\metre} [KI-Ergänzung]. Die Öffnung an der Spitze wurde am 10.12.2026 zweimal verschieden gemessen, am Vormittag von Hand \qty{30}{\milli\metre}, am Nachmittag \qty{55}{\milli\metre} (Unger 2026b); welcher Wert gilt, klärt Teil E des Messblatts.

# Quellen

Unger, J. (2026a): *RC-Servo-Roboterarm – Anforderungen.* Projektunterlage, Datei `doku/projekt/rc-servo-anforderungen.md`, Zeile R13. Projekt RC-Servo-Roboterarm. Die Datei ist am 13.12.2026 entfallen; die Kanalbelegung steht in Dokument 21, Zeile „Kanäle“.

Unger, J. (2026b): *Zwischenergebnisse 2026-12-10 (für Messblatt A/C/D/E und O5/O6).* Messnotizen mit Konsolen- und Kamera-Mitschriften, Datei `doku/messungen/2026-12-10_notizen-anschlaege.md`. Projekt RC-Servo-Roboterarm.

Unger, J. (2026c): *Firmware RC-Servo-Roboterarm.* Quelltext `firmware/lib/achsen/achsen.cpp`, Stand 2026-12-10. Projekt RC-Servo-Roboterarm.

Unger, J. (2026d): *Vom Kamerabild zum Greifpunkt – Erklärung.* Projektnotiz, Datei `doku/lernen/rc-servo-kinematik-aruco-erklaeren.md`. Projekt RC-Servo-Roboterarm.

Unger, J. (2026e): *Achsen · Pulsbreite in µs.* Bildschirmfoto der Achsenanzeige vom 10.12.2026, nicht im Projekt abgelegt. Projekt RC-Servo-Roboterarm.

Waveshare (2018): *Servo Driver HAT. User Manual.* PDF, 13 Seiten, erstellt 04.09.2018. Datei `datenblatt/Servo_Driver_HAT_User_Manual_EN.pdf`.
