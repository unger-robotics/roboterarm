---
titel: "RC-Servo-Roboterarm – Stückliste"
typ: stueckliste
tags: [roboterarm, rc-servo, stueckliste, einkauf]
verwandt: ["[[RC-Servo-Roboterarm-Kostenuebersicht]]", "[[rc-servo-plaene]]", "[[rc-servo-messblatt-arm]]"]
status: entwurf
---

# RC-Servo-Roboterarm – Stückliste

**KI:** Claude Opus 5.5, von Jan Unger gepromptet und korrigiert · **Version:** 2026-12-14

> [!warning] Stand dieser Notiz
>
> Die Notiz stammt aus dem Nachbarprojekt und ist am 13.12.2026 auf den gebauten Arm gebracht: MG996R an Achse 1, Sortierziel mit sechs Farben, Marken nach Dokument 17 (`ANF-HW-03`, `ANF-FW-04`, `ANF-FW-14`, `ANF-AUF-02`, `ANF-AUF-04`). Die gemessenen Werte stehen in Dokument 21. Die Kostenübersicht liegt seit dem 14.12.2026 ebenfalls im Repo.

Stand 13.12.2026. Der Arm mit Servo Driver HAT und der XIAO liegen vor. Am Arm sitzen seit dem 13.12.2026 zwei MG996R (Kanal 0 Drehachse, Kanal 1 Unterarm) und zwei MG90S (Kanal 2 Oberarm, Kanal 3 Greifer). Was der Aufbau können muss, steht in Dokument 17 (Anforderungsspezifikation). Was bestellt ist und was es gekostet hat, gibt [[RC-Servo-Roboterarm-Kostenuebersicht]] nach den Bestellübersichten an: acht Artikel für 172,14 €, beim Kraftmesser mit Versand. Alle Teile sind bestellt. Die bearbeitbare Fassung liegt als [Sheet](https://claude.ai/artifact/BEzGa47MPmNekhzEFkkqpC); ein CSV-Export davon liegt nicht in diesem Repo.

## Bestellt

| Teil | Preis | Zweck |
|:----------|---:|:----------|
| Waveshare 17257 Robot Arm for Pi (no PA), 4-DOF Metallarm mit Servo Driver HAT (geliefert mit 1 MG996R und 3 MG90S) | 54,90 € | Mechanik und Servoansteuerung; über Amazon, versandfrei |
| Logitech C270 HD, USB-Webcam, 720p | 13,90 € | Bild für Farberkennung und Ortsbestimmung |
| Webcam-Stativhalterung für Logitech C270, Marke Générique, Verkauf MICO3D | 15,50 € | setzt die C270 auf das Stativ |
| NEEWER TL253A + DS001, Tischstativ mit zwei Teleskoparmen, Kugelköpfen und Schraubadapter; Hersteller Shenzhen Neewer Technology | 50,34 € | Kamera über dem Tisch, Blick senkrecht nach unten; Rohr \qtyrange{61}{120}{\centi\metre}, Seitenarm \qtyrange{30}{51}{\centi\metre} (NEEWER o. J.) |
| Amazon Basics USB-2.0-Verlängerung, 2 m | 5,24 € | verlängert das \qty{1,5}{\metre} lange Kamerakabel (Logitech o. J.a) bis zum Mac |
| GICO 2132, 60 Holzspielkegel, 24 × 12 mm, je 10 in sechs Farben | 7,99 € | alle sechs Farben zum Sortieren in zwei Zonen (`ANF-AUF-04` in Dokument 17, seit 13.12.2026; vorher drei Farben und drei als Störobjekte) |
| BRUNNEN Millimeterblock, DIN A3, 20 Blatt | 11,47 € | Passmarken, Bildbreite messen, Wiederholgenauigkeit |
| Kraftmesser 2 N, Wiemann Lehrmittel, Artikel W-70365 | 12,80 € | Auszugskraft am Greifer; 8,85 € plus 3,95 € Versand |
| **Summe bestellt** | **172,14 €** | |

Der Servo Driver HAT mit dem 5-V-Regler gehört zum Arm-Bausatz (Waveshare o. J.b, Packliste). Der Arm ist mit dem HAT geliefert und aufgebaut (Stand 13.12.2026). Als Ersatzteil kostet der HAT einzeln 14,99 US-Dollar (Waveshare o. J.c). Der Zusatz „no PA“ in der Artikelbezeichnung bedeutet vermutlich „ohne Netzteil“ [KI-Ergänzung]; die Versorgung übernimmt ohnehin das Labornetzteil.

Der Kraftmesser misst \qtyrange{0}{2}{\newton} mit einer Teilung von \qty{0,01}{\newton} auf \qty{100}{\milli\metre} Skalenlänge. Er hat ein durchsichtiges Gehäuse mit Überdehnungsschutz sowie Aufhänge- und Lasthaken (Wiemann Lehrmittel 2026). Seine Teilung ist halb so groß wie beim geplanten 3B-Kraftmesser. Er ist geliefert; einen Nullpunktsteller hat er nicht (Angabe des Nutzers, 14.12.2026). Den Nullpunkt deshalb vor jeder Messung in derselben Lage ablesen und vom Messwert abziehen [KI-Ergänzung]. Als zweites Kraftmessmittel steht eine Küchenwaage bereit; Messbereich und Teilung sind noch nicht eingetragen. Für die Drehmomentmessung an Achse 1 mit dem MG996R ist der Messbereich vorher zu prüfen (`ANF-AUF-02` in Dokument 17).

## Vorhanden

| Teil | Hinweis |
|:----------|:------------|
| Seeed XIAO ESP32-S3 Plus, \qty{16}{\mega\byte} Flash, \qty{8}{\mega\byte} PSRAM, Antenne an U.FL-Buchse (Unger 2026, Board) | SDA an D4/GPIO5, SCL an D5/GPIO6 (Unger 2026, Pinbelegung; Seeed Studio o. J., Pin Map); 3,3-V-Logik passt zum PCA9685; der 3V3-Anschluss speist die Pull-ups |
| PeakTech 6225 A, Labor-Schaltnetzgerät, \qtyrange{0}{30}{\volt}, \qtyrange{0}{5}{\ampere} (PeakTech 2023, S. 4) | \qty{12,0}{\volt} an VIN, Strombegrenzung \qty{1,4}{\ampere}, bei ausgeschaltetem Ausgang voreinstellen; festgelegt am 11.12.2026, `ANF-HW-03` in Dokument 17 (vom 05.12. bis 11.12.2026 \qty{7,0}{\volt} mit \qty{2,4}{\ampere}) |
| Feinwaage bis \qty{500}{\gram}, Ablesung \qty{0,1}{\gram} | für Zusatzmassen und Schlaufe |
| 2 Widerstände \qty{4,7}{\kilo\ohm} | Pull-ups an SDA und SCL nach XIAO-3V3; laut Schaltplan hat der HAT keine (Waveshare 2022) |
| Zuleitung mit XT60-Stecker | vom Labornetzteil an die Schraubklemme des HAT; trennt die Servoversorgung, alternativ die Taste „Output“ des Netzteils |
| Grundplatte aus Multiplex oder MDF, mindestens \qty{15}{\milli\metre} | Arm verschrauben, Stativ mit der Tischklemme festklemmen, matte Oberfläche |
| Leitungen, Steckbrücken, Laborkabel \qty{4}{\milli\metre} | |
| Mac, Fluke, Oszilloskop Siglent SDS1104X-E, Stahllineal | Auswertung und Messungen; das Stahllineal ist in \qty{1}{\milli\metre} geteilt ([[rc-servo-messblatt-arm]], Messmittel), das geht in die Fehlerrechnung zur Drehmomentmessung ein (M1 in Dokument 20) |
| VS Code mit PlatformIO, Arduino-Framework | Firmware für den XIAO |

## Gegenüber der Planung geändert

| Geplant am 27.11.2026 | Bestellt | Folge |
|:----------|:----------|:------------|
| Waveshare-Arm bei RobotShop EU, 59,34 € | Waveshare 17257, 54,90 € | gleicher Bausatz laut Bezeichnung, versandfrei |
| Logitech C920s HD Pro, 59,00 € | Logitech C270, 13,90 € | 720p statt 1080p, Fokus fest; eigene Halterung für das Stativ |
| Ulanzi TH04, starrer Metallarm | NEEWER TL253A + DS001 | Seitenarm ausziehbar; Durchhang und Schwingen prüfen |
| Halma-Set Philos 3294, 45 Kegel in drei Farben, 13,94 € | GICO 2132, 60 Holzkegel in sechs Farben, 7,99 € | sechs Farben in zwei Zonen sortieren (`ANF-AUF-04`) |
| Millimeterpapier aus dem Bestand | Millimeterblock DIN A3 | |
| Präzisionskraftmesser 2 N (3B Scientific U20033), 21,54 € | Kraftmesser 2 N (W-70365), 12,80 € mit Versand | Teilung \qty{0,01}{\newton} statt \qty{0,02}{\newton} |
| – | USB-Verlängerung 2 m | Kamerakabel reicht bis zum Mac |
| MG90S an Achse 1, aus dem Bausatz | MG996R, zweites Stück, aus dem eigenen Vorrat | seit 13.12.2026; hebt den Arm auch aus der tiefsten Stellung, an der der MG90S blockierte |

Am 02.12.2026 berichtigt: Das Netzteil ist ein PeakTech 6225 A, nicht das zuvor genannte P 6222. Die bisher eingetragenen Bereiche von \qtyrange{0}{30}{\volt} und \qtyrange{0}{5}{\ampere} gelten auch für das 6225 A (PeakTech 2023, S. 4).

Am 03.12.2026 ergänzt: Zum Blockierstrom des MG996R steht unter „Strombedarf“ jetzt auch der höhere Wert des Händlerblatts.

Am 13.12.2026 geändert: Der MG90S an Achse 1 (Unterarm) ist gegen einen MG996R getauscht, weil er unter Last blockierte (Dokument 21, Abschnitt „Servotausch an Achse 1“). Gestänge und Hebel sind dieselben. Der zweite MG996R stammt aus dem eigenen Vorrat des Nutzers und wurde für das Projekt nicht gekauft; die Summe oben enthält ihn deshalb nicht (Angabe des Nutzers, 14.12.2026). Der Absatz „Strombedarf“ rechnet jetzt mit zwei MG996R.

## Verträglichkeit

**Netzteil und HAT.** Der Eingang VIN verträgt \qtyrange{6}{12}{\volt} (Waveshare o. J.a, Hardware Description), die eingestellten \qty{12,0}{\volt} liegen genau an der oberen Grenze dieses Bereichs und lassen keine Reserve (`ANF-HW-03`). Höher darf die Spannung deshalb nie stehen. Das Netzteil liefert bis \qty{5}{\ampere} (PeakTech 2023, S. 4), der 5-V-Regler des HAT höchstens \qty{3}{\ampere} für alle Servos zusammen. Die eingestellte Strombegrenzung von \qty{1,4}{\ampere} bei \qty{12}{\volt} sind \qty{16,8}{\watt}; bei angenommenen \qty{85}{\percent} Wirkungsgrad des Schaltreglers bleiben an der 5-V-Schiene etwa \qty{2,9}{\ampere}, also ungefähr so viel, wie der Regler liefert [gerechnet, KI-Ergänzung].

**XIAO und HAT.** Der HAT hat herausgeführte I2C-Pins für andere Steuerplatinen (Waveshare o. J.b). Sein PCA9685 arbeitet mit 3,3-V-Logik (Waveshare o. J.a, Features), das passt zu den Pegeln des ESP32-S3. Die Logikversorgung des PCA9685 kommt laut Schaltplan vom Regler RT9193-33 auf dem HAT, der an der 5-V-Schiene hängt (Waveshare 2022). Zwischen XIAO und HAT liegen damit drei Leitungen: Masse, SDA und SCL; der 3V3-Anschluss des XIAO speist nur die Pull-ups. Der ESP32-S3 selbst bekommt seine \qty{3,3}{\volt} über USB vom Mac. Die Verdrahtung zeigt [[rc-servo-plaene]]. Die I2C-Adresse ist ab Werk `0x40` (Waveshare o. J.a, FAQ).

**Strombedarf.** Die Angaben zum Blockierstrom des MG996R gehen auseinander: Tower Pro nennt \qty{1,4}{\ampere}, ohne Angabe der Spannung (Tower Pro o. J.b, Specification), das Händlerblatt \qty{2,5}{\ampere} bei \qty{6}{\volt} und \qtyrange{500}{900}{\milli\ampere} im Betrieb (anzado GmbH o. J.). Welcher Wert für den gelieferten Servo an der 5-V-Schiene gilt, ist offen. Gerechnet wird mit dem höheren. Seit dem 13.12.2026 sitzen zwei MG996R am Arm: Ein blockierter MG996R belegt gut vier Fünftel des Reglerstroms von \qty{3}{\ampere}, und für den zweiten MG996R und die zwei MG90S bleiben \qty{0,5}{\ampere}. Blockieren beide MG996R zugleich, wären es \qty{5}{\ampere}, mehr als der Regler liefert; mit dem Wert von Tower Pro wären es \qty{2,8}{\ampere} [KI-Ergänzung]. Die Achsen deshalb nacheinander und mit Rampe fahren (`ANF-FW-04`) und nacheinander zuschalten (`ANF-FW-14`).

Gemessen am 13.12.2026 nach dem Tausch (Dokument 21): Der ganze Arm zog haltend \qty{0,029}{\ampere} am Netzteil bei \qty{12}{\volt}, mit Achse 1 auf \qty{500}{\micro\second}, also unter dem heutigen Endanschlag von \qty{600}{\micro\second}. Bei \qty{600}{\micro\second} waren es \qty{0,18}{\ampere}; die Spannung war bei dieser Ablesung nicht sicher. Beim Fahren von Achse 1 brach die Versorgung nicht ein, und das Gehäuse des MG996R blieb kalt. Der blockierende MG90S hatte vorher \qty{0,4}{\ampere} gezogen.

**Kamera und Arm.** Logitech gibt für die C270 auf der Supportseite ein Sichtfeld von \qty{60}{\degree} und einen festen Fokus an (Logitech o. J.a), auf der Produktseite ein „30°-Sichtfeld“ (Logitech o. J.b); beide Angaben nennen keine Bezugsrichtung. Das Projekt rechnet mit \qty{55}{\degree} über die Bilddiagonale [gewählt]: Die zwei Höhenmessungen von Hand vom 08.12.2026 passen zu \qtyrange{53,8}{54,6}{\degree} (KI-Protokoll, nicht veröffentlicht, Eintrag zu `scripts/test_kamera_einstellen.py`), und die Kamerapose aus den Passmarken trifft damit die Höhe von Hand auf etwa \qty{2}{\percent} (\qty{521}{\milli\metre} gegen \qty{530}{\milli\metre}, `experiments/hand_messung.py`). In \qty{40}{\centi\metre} Höhe ist das Bild dann etwa \qty{36}{\centi\metre} breit und \qty{20}{\centi\metre} hoch [gerechnet]. Ein Pixel entspricht bei $1280 \times 720$ Pixeln etwa \qty{0,28}{\milli\metre}, ein Kegelsockel von \qty{12}{\milli\metre} belegt rund 42 Pixel. Für \qty{300}{\milli\metre} Bildbreite reichen etwa \qty{33}{\centi\metre} Höhe, dort stößt der angehobene Arm eher an. Am Aufbau hängt die Kamera seit dem 12.12.2026 etwa \qty{499}{\milli\metre} über dem Kalibrierblatt (`vision_calibration.h_cam_mm` in `config/waveshare_4dof.yaml`, aus den Passmarken bestimmt); das Bild deckt dort etwa \qty{453}{\milli\metre} × \qty{255}{\milli\metre} ab (Dokument 21).

**Kamera und Halter.** Die C270 hat keinen Tischfuß im Lieferumfang (Logitech o. J.a), auf der Herstellerseite steht auch kein Stativgewinde. Die Stativhalterung setzt sie auf einen der Kugelköpfe mit 1/4-Zoll-Gewinde.

Nach Herstellerangaben (NEEWER o. J.):

- Das Rohr des TL253A lässt sich von \qtyrange{61}{120}{\centi\metre} ausziehen und trägt senkrecht bis \qty{4}{\kilo\gram}.
- Der Seitenarm DS001 reicht \qtyrange{30}{51}{\centi\metre} weit und trägt waagerecht bis \qty{0,9}{\kilo\gram}; mit Klemme und Kugelkopf nennen manche Datenblätter \qtyrange{38}{57}{\centi\metre}.
- Die Tischklemme fasst Platten bis \qty{90}{\milli\metre} Stärke, also auch die Grundplatte.

Für \qty{40}{\centi\metre} Kamerahöhe muss der Seitenarm unterhalb der kleinsten Rohrlänge sitzen; ob seine Klemme so tief greift, zeigt der Aufbau [KI-Ergänzung]. Sitzt die Kamera stattdessen \qty{61}{\centi\metre} hoch, wird das Bild bei \qty{60}{\degree} Diagonale etwa \qty{61}{\centi\metre} × \qty{34}{\centi\metre} groß, ein Pixel entspricht rund \qty{0,5}{\milli\metre} und ein Kegelsockel belegt noch etwa 25 Pixel [KI-Ergänzung]. Ein weit ausgezogener Seitenarm kann durchhängen oder nachschwingen und so die Kalibrierung verschieben [KI-Ergänzung]. Ihn deshalb so kurz wie möglich halten, das Stativ an der Grundplatte festklemmen und die Lage der Passmarken vor jeder Messreihe prüfen.

**Kegel und Greifer.** GICO liefert je zehn Kegel in Blau, Rot, Grün, Gelb, Schwarz und Lila, aus Holz und poliert, Maße 24 × 12 mm (GICO o. J.). Das heißt vermutlich \qty{24}{\milli\metre} Höhe und \qty{12}{\milli\metre} Sockel [KI-Ergänzung]. Polierte Flächen können Glanzlichter werfen, die im Bild weiß statt farbig erscheinen [KI-Ergänzung]; die Einstellbilder zeigen, ob die Lampe versetzt werden muss. Die Öffnungsweite des Greifers gibt kein Händler an; gemessen ist sie in [[rc-servo-messblatt-arm]], Teil E. Der Umsetztest AK-01 gelang am 13.12.2026 zehnmal von zehn (Dokument 21).

> [!tip] Ausweg bei Spannungseinbrüchen
>
> Eine einfache PCA9685-Platine ohne eigenen Regler kostet wenige Euro. Die Servos hängen dann direkt am Labornetzteil, eingestellt auf höchstens \qty{6}{\volt}. Tower Pro nennt für die MG90S \qty{4,8}{\volt} Betriebsspannung und gibt die Drehmomente für \qty{4,8}{\volt} und \qty{6,6}{\volt} an (Tower Pro o. J.a, Specification). Die 3-A-Grenze des HAT entfällt. Vor dem Einbau prüfen, ob die Platine schon Pull-ups an SDA und SCL hat, und einen großen Elko an die Servoversorgung setzen.

# Quellen

anzado GmbH (o. J.): *Datenblatt MG996R Digitaler Servo Motor mit Metall Getriebe.* Roboter-Bausatz.de, ohne Dokumentnummer und Revision. Online unter [roboter-bausatz.de](https://roboter-bausatz.de/media/pdf/15/f5/87/RBS10997-MG996R-Datenblatt.pdf). Abgerufen am 03.12.2026.

GICO (o. J.): *GICO 60 Spielkegel 24x12 mm aus Holz, Set bunt sortiert im Baumwollbeutel, 6 Farben, 2132.* Produktbeschreibung bei Amazon.de. Abgerufen am 29.11.2026.

Logitech (o. J.a): *Technische Daten der Logitech HD Webcam C270.* Logitech Support. Online unter [support.logi.com](https://support.logi.com/hc/de-at/articles/360023462093-Technische-Daten-der-Logitech-HD-Webcam-C270). Abgerufen am 29.11.2026. Am 14.12.2026 erneut abgerufen: „Sichtfeld 60°“, „Brennweite 4,0 mm“, ohne Stand.

Logitech (o. J.b): *Logitech C270 HD-Webcam.* Produktseite, Artikel 960-001063. Online unter [logitech.com](https://www.logitech.com/de-de/products/webcams/c270-hd-webcam.960-001063.html). Abgerufen am 14.12.2026.

NEEWER (o. J.): *TL253A+DS001, Tisch-Kamerastativ mit Seitenarm.* Technische Daten des Herstellers zu Höhe, Armlänge, Traglast, Tischklemme und Gewinden; die Produktseite war nicht abrufbar, die Werte liegen als Zusammenstellung vom 29.11.2026 vor.

PeakTech (2023): *PeakTech 6225 A / 6226. Bedienungsanleitung.* Ausgabe 12/2023. Online unter [peaktech.de](https://media.pt-cdn.de/production/public/media/60/9a/e5/1703674474/PeakTech_6225A_6226_12-2023_DE-EN.pdf). Abgerufen am 02.12.2026.

Seeed Studio (o. J.): *Getting Started with Seeed Studio XIAO ESP32-S3 Series.* Seeed Studio Wiki. Online unter [wiki.seeedstudio.com](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/). Abgerufen am 27.11.2026.

Tower Pro (o. J.a): *MG90S.* Produktseite mit technischen Daten. Online unter [towerpro.com.tw](https://www.towerpro.com.tw/product/mg90s-3/). Abgerufen am 27.11.2026, erneut am 14.12.2026.

Tower Pro (o. J.b): *MG996R.* Produktseite mit technischen Daten. Online unter [towerpro.com.tw](https://www.towerpro.com.tw/product/mg996r/). Abgerufen am 27.11.2026, erneut am 14.12.2026.

Unger, J. (2026): *Hardware-Bericht XIAO ESP32S3 Plus.* Eigene Messung. Kenndaten des Boards (Flash, PSRAM, eFuse, Register), Pinbelegung nach Seeed-Wiki und Analogwerte, ausgelesen mit Testprogramm über USB, 13.09.2026. Datei `datenblatt/xiao_esp32s3_pro.md`.

Waveshare (2022): *Servo Driver HAT Schematic.* Schaltplan, PDF, erstellt 18.07.2022. Online unter [files.waveshare.com](https://files.waveshare.com/upload/a/a2/Servo_Driver_HAT_Schematic_.pdf). Abgerufen am 23.11.2026.

Waveshare (o. J.a): *Servo Driver HAT.* Waveshare Wiki, Revision oldid=79075. Online unter [waveshare.com](https://www.waveshare.com/wiki/Servo_Driver_HAT). Abgerufen am 27.11.2026; die FAQ zur I2C-Adresse am 02.12.2026 in der aktuellen Fassung gelesen.

Waveshare (o. J.b): *4-DOF Metal Robot Arm Kit for Raspberry Pi, Bluetooth / WiFi.* Produktseite. Online unter [waveshare.com](https://www.waveshare.com/robot-arm-for-pi.htm). Abgerufen am 27.11.2026.

Waveshare (o. J.c): *Servo Driver HAT for Raspberry Pi, 16-Channel, 12-bit, I2C.* Produktseite, SKU 15275. Online unter [waveshare.com](https://www.waveshare.com/servo-driver-hat.htm). Abgerufen am 14.12.2026.

Wiemann Lehrmittel (2026): *Kraftmesser 2 N, Artikel W-70365.* Angaben des Händlers zu Teilung, Messbereich und Ausstattung. Erhalten am 29.11.2026.
