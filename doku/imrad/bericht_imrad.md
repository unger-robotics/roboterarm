---
title: "RC-Servo-Roboterarm: Spielzeug oder mehr?"
subtitle: "Empirische Bewertung eines kamerageführten cyber-physischen 4-DOF-Roboterarms mit LLM-gestützter Sortierplanung (Projekt 2, Stufe 0)"
author: "Jan Unger"
date: "2026-12-14"
lang: de-DE
bibliography: references.bib
link-citations: true
geometry: margin=25mm
fontsize: 11pt
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Bericht"
tags:
  - roboterarm
  - rc-servo
  - imrad
  - bericht
---

<!--
=============================================================================
ARBEITSVORLAGE (VERSION 5 – AKADEMISCH REDLICH & ERGEBNISOFFEN)
Erstellt als Strukturgerüst mit KI-Unterstützung (Gemini), von Jan Unger
gepromptet.

WICHTIGE REGELN FÜR DIE AUSARBEITUNG (SCHUTZ VOR AIGIARISM & HALLUZINATIONEN):
1. Diese Datei enthält bewusst KEINEN abgabereifen KI-Fließtext, sondern eine
   Gliederung mit Leitfragen, Tabellen-/Abbildungsgerüsten und belegten
   Projektdaten (Stand stufe0-ms1, 13.12.2026). Alle Absätze im Hauptteil
   selbst in eigenen Worten als Fließtext (3–8 Zeilen/Absatz) ausformulieren.
2. Noch nicht gelesene Literaturquellen stehen in Backticks als Prüfvermerk
   (`[QUELLE PRÜFEN & LESEN: @key]`). Erst nach eigener Lektüre der
   Primärquelle in echte Pandoc-Zitate ([@key]) umwandeln und in
   references.bib das tatsächliche Abrufdatum (urldate) eintragen!
3. Bereits gelesene Hardware-Datenblätter (02.12.2026) sind aktiv zitiert.
4. Noch offene Messreihen (M1–M6, AK-04, Sicherheitsproben) sind als
   [GEPLANT] gekennzeichnet und dürfen erst nach tatsächlicher Durchführung
   ins Präteritum gesetzt werden.
5. Schreibreihenfolge: Abbildungen/Tabellen -> Material und Methoden ->
   Ergebnisse -> Diskussion -> Einleitung -> Kurzfassung (1 Absatz).
6. Vor Abgabe vollständig gegen ki_redlichkeit_datenschutz.md prüfen!
=============================================================================
-->

# Kurzfassung {-}

[SCHREIBIMPULS – ganz zum Schluss als **einen einzelnen, geschlossenen Absatz** (ca. 150–250 Wörter) selbst verfassen: (1) Leitfrage „Spielzeug oder mehr?“ am Anwendungsfall Halmakegel-Sortieren, (2) knappe Beschreibung des eingefrorenen Aufbaus (`stufe0-ms1`) und der untersuchten Messreihen M1–M6, (3) wichtigste gemessene Kennzahlen, (4) differenziertes, ausschließlich auf die Messdaten gestütztes Gesamturteil.]

---

# Einleitung

## Motivation und Forschungsfrage

[SCHREIBIMPULS – 1 bis 2 Absätze Fließtext selbst verfassen:

- Ausgangspunkt: Preisgünstige RC-Servos, einfache Aluminium-Montagekits, Standard-Webcam und Python/Mikrocontroller-Steuerung im Vergleich zu Industrierobotern.
- Leitfrage des Projekts (`ANF-AUF-06`): „Ist das nur Spielzeug oder taugt so eine Lösung für mehr?“
- Konkreter Anwendungsfall: Autonomes Sortieren bunter Halmakegel nach Farben auf einer ebenen Arbeitsfläche, Vergleich klassischer Bildverarbeitung (OpenCV) mit einem multimodalen Large Language Model (LLM) (`ANF-AUF-03`) sowie Erklärbarkeit der KI-Entscheidungen im Betrieb (`ANF-AUF-05`). Verweis auf Anhang E für die vollständige Zuordnung aller Projektanforderungen.]

## Einordnung als cyber-physisches System und Stand der Technik

[SCHREIBIMPULS – 2 bis 3 Absätze Fließtext selbst verfassen; nur Begriffe einführen, die in den Kapiteln Ergebnisse und Diskussion auch tatsächlich ausgewertet werden:

- Abgrenzung Mechatronik vs. **cyber-physisches System (CPS)** nach dem Kriterium der Vorlesung: Schon die Mechatronik integriert Mechanik, Elektronik und Informatik; ein CPS kennzeichnet darüber hinaus die Vernetzung über Systemgrenzen hinweg, die Einbindung in größere Netze sowie Selbstorganisation und Lernen (`[QUELLE PRÜFEN & LESEN: @loviscach2025einfuehrung]`, Abschnitt „Grundlagen und begriffliche Einordnung“). Die Kopplung von Kamera, Planer und Servos allein erfüllt das nicht, sie ist eine geschlossene mechatronische Kette. Zu begründen ist deshalb, was davon über die Systemgrenze reicht: die Planung über ein Sprachmodell in der Cloud (`OpenAICompatibleBackend`, `GeminiRESTBackend`), also ein vernetzter, gelernter Dienst außerhalb des Aufbaus, und die Rohdaten und Entscheidungslogs als offene Daten. Entscheidung vom 14.12.2026: Das LLM läuft lokal auf dem Mac (`--backend lokal`, Ollama; Roadmap Schritt 3), Kamerabild und Weltmodell verlassen den Rechner nicht. Damit trägt das Argument über das Cloud-LLM für den eigenen Aufbau nicht mehr, es bleibt nur als Vergleich. Ehrlich abgrenzen: Mit dem lokalen LLM wie mit dem regelbasierten Planer ohne Netz (`RuleBasedFallbackBackend`) bleibt Stufe 0 nach diesem Kriterium ein mechatronisches System mit Bildverarbeitung und gelerntem Planer; CPS-typische Herausforderungen wie *Echtzeit ohne Undo* und Unsicherheit über den Zustand (open loop, keine Rückmeldung der Servos) gelten trotzdem und tragen die Sicherheitsargumentation [KI-Ergänzung].
- Industrieller Vergleichsrahmen: Leistungskennwerte serieller Manipulatoren (`[QUELLE PRÜFEN & LESEN: @dagalakis1998standards]`, `[QUELLE PRÜFEN & LESEN: @dguv2015_209_074]`), fehlende Positionsrückmeldung einfacher RC-Servos gegenüber geschlossener industrieller Überwachung (`[QUELLE PRÜFEN & LESEN: @dguv2017_fbhm080]`, `[QUELLE PRÜFEN & LESEN: @zimmermann2023sicherheit]`) sowie Abgrenzung *Eye-to-Hand / Look-and-Move* gegen kontinuierliches *Visual Servoing* (`[QUELLE PRÜFEN & LESEN: @chaumette2016visual]`).
- KI-Vergleichsrahmen: Klassisches *Feature-Engineering* (OpenCV, `[QUELLE PRÜFEN & LESEN: @szeliski2022vision]`) vs. datengetriebene Foundation Models (*Bitter Lesson*, *In-Context Learning* mit nummerierten Bildmarken / *Set-of-Mark Prompting*: `[QUELLE PRÜFEN & LESEN: @yang2023som]`, `[QUELLE PRÜFEN & LESEN: @liu2024moka]`) samt Risiken wie Halluzinationen, Latenz und fehlender Sicherheitsgarantien (`[QUELLE PRÜFEN & LESEN: @firoozi2023foundation]`). Preprint-Status der arXiv-Quellen transparent erwähnen.]

## Zielsetzung, Hypothesen und Abgrenzung

[SCHREIBIMPULS – vor Beginn der Messreihen M1–M6 (einschließlich AK-04) eigene, messbare Hypothesen festschreiben (Schutz vor *HARKing*) und den Umfang klar abgrenzen:

- 2 bis 3 selbst formulierte, falsifizierbare Hypothesen zu Mechanik/Genauigkeit (M1–M3), Bildvorverarbeitung/Erkennung (M5) und abgesichertem Sortierbetrieb (AK-04).
- Klare Abgrenzung: Dieser Bericht bewertet ausschließlich **Stufe 0** (MS1 bis MS5, AK-01, AK-04, AK-05). Das Folgeprojekt **Stufe 1** (*LeRobot SO(101)-Follower*, 6 Freiheitsgrade, `AK-02`) bildet das nächste Entwicklungsinkrement und ist nur Ausblick.]

---

# Material und Methoden

[SCHREIBIMPULS – Einleitungsabsatz zu Prozess & Methodik selbst verfassen:

- Inkrementelles, iteratives V-Modell mit durchgehender Nachverfolgbarkeit (*Traceability*, Anhang E) und eingefrorenem Konfigurationsstand vor den Messreihen M1–M6 (Git-Tag `stufe0-ms1`, 13.12.2026). Die Vorab-Messungen (AK-01, Ringtest, Prüfung von Achse 1) liefen am selben Tag vor dem Setzen des Tags mit derselben Config; seither ist sie nur in Kommentaren geändert (`git diff stufe0-ms1 -- config/`).
- Kombination dreier empirischer Methoden: funktionsfähiger **Prototyp**, kontrollierte **Laborexperimente** (M1–M5, Sicherheitsproben) und strukturierte **Beobachtung einer Testperson** (Bedientest M6).
- Kurzer Hinweis zur Transparenz: Kennzeichnen, welche Pläne, Diagramm-Skripte oder Codemodule mit KI-Unterstützung erstellt und eigenständig geprüft wurden.]

## Hardwareaufbau, Kit-Auswahl und Energieversorgung

[SCHREIBIMPULS (`ANF-AUF-01`) – 1 Absatz selbst verfassen:

- Begründung der Kit-Auswahl (Waveshare 17257 [@waveshare2019arm]): Kosten, Verfügbarkeit, Aluminium-Struktur vs. Kunststoffkits, vier Freiheitsgrade (*Degrees of Freedom*, DOF) für planare Pick-and-Place-Aufgaben (`[QUELLE PRÜFEN & LESEN: @lynch2017modern]`, `[QUELLE PRÜFEN & LESEN: @dguv2015_209_074]`), Ansteuerbarkeit über PCA9685.
- Umbau am 13.12.2026 sachlich dokumentieren (Co-Design Cyber/Physik): Austausch des MG90S an Kanal 1 (Unterarm) durch einen MG996R, da der MG90S am 12.12.2026 unter Last nur noch bis etwa $650$ bis $730\,\mu\text{s}$ kam und beim Anheben aus dieser Stellung blockierte ($0{,}4\,\text{A}$ bei $12\,\text{V}$; Dokument 21, Abschnitt „Servotausch an Achse 1“). Auf Tabelle 1 verweisen.]

Table: Kanalbelegung und Aktorik des eingefrorenen Aufbaus (`stufe0-ms1`, Stand 13.12.2026).

| Kanal | Referenz | Aktor | Funktion | Betriebszustand (`stufe0-ms1`) |
| :---: | :---: | :--- | :--- | :--- |
| 0 | `-M1` | MG996R | Drehachse (Basis) | Sortierbereich $35^\circ$ bis $145^\circ$ |
| 1 | `-M2` | MG996R | Armgelenk links (kippt Unterarm) | Umbau 13.12.2026; bis $1450\,\mu\text{s}$ brummfrei ($0{,}036\,\text{A}$ am Netzteil, ganzer Arm) |
| 2 | `-M3` | MG90S | Armgelenk rechts (dreht Oberarm) | Anfahrt durch Treiber stets von unten |
| 3 | `-M4` | MG90S | Greifer | Öffnen und Schließen für Halmakegel |

[SCHREIBIMPULS – 2 kurze Absätze selbst verfassen (Servoversorgung und Logikversorgung getrennt) und vorab auf Abbildung 1 sowie Anhang A (Blatt 2 und 3) verweisen:

- **Servoversorgung:** Labornetzteil `-G1` (PeakTech 6225 A) bei $12{,}0\,\text{V}$ / Strombegrenzung $1{,}4\,\text{A}$, allpolige Trennstelle `-X1` (XT60), *Servo Driver HAT* `-K2` mit Abwärtsregler MP1584 ($5\,\text{V}$, max. $3\,\text{A}$) und Linearregler RT9193-33 ($3{,}3\,\text{V}$ für PCA9685 `VDD`, Pin 28) [@waveshare2022schematic; @nxp2009pca9685]. Eigene Messung am 13.12.2026 (Prüfpunkt `MP1`: $3{,}3\,\text{V}$ gegen Masse bei abgezogenem XIAO; kein Durchgang zwischen `P4` Pin 1 und `VDD`).
- **Logikversorgung & Bus:** Seeed XIAO ESP32-S3 Plus (`-K1`) getrennt über USB ($5\,\text{V} \rightarrow 3{,}3\,\text{V}$) vom Mac (`-K3`); `3V3` des XIAO speist nur die Pull-up-Widerstände `-R1`, `-R2` ($4{,}7\,\text{k}\Omega$) am *Inter-Integrated-Circuit*-Bus (I²C: `SDA` GPIO5, `SCL` GPIO6); `P2` Pin 1 ($5\,\text{V}$) bleibt gegen Rückspeisung frei.]

![Übersichtsschaltplan des Gesamtaufbaus mit Versorgung, Datenwegen, Pulsweitenmodulation (PWM) sowie Optik und Mechanik (Blatt 1; SVG mit KI-Unterstützung nach eigenen Vorgaben erstellt, geprüft 13.12.2026, neu gesetzt 14.12.2026).](../images/plaene/rc-servo-uebersichtsplan.svg){width=95%}

[SCHREIBIMPULS – 1 Absatz zur PWM-Takterzeugung selbst verfassen: 12-Bit-Auflösung (4096 Schritte) des PCA9685 [@nxp2009pca9685], Formel für den Vorteiler (unten), eigener Messwert $f_{\text{osz}} = 25{,}848\,\text{MHz}$ (statt $25\,\text{MHz}$ Datenblatt-Nennwert), resultierender Vorteiler 125 bei $f_{\text{PWM}} = 50\,\text{Hz}$ (Periode $\approx 19{,}97\,\text{ms}$, Schrittweite $\approx 4{,}87\,\mu\text{s}$, $1{,}5\,\text{ms} \approx 308$ Schritte).]

$$\text{Vorteiler} = \operatorname{round}\!\left(\frac{f_{\text{osz}}}{4096 \cdot f_{\text{PWM}}}\right) - 1$$

## Systemarchitektur, Firmware und Kinematik

[SCHREIBIMPULS – 3 kompakte Absätze selbst verfassen; ein klares Architekturmodell wählen (z. B. vertikale Schichtenzerlegung Host/Mikrocontroller + Autonomie-Stack), statt zu viele Modelle zu stapeln; vorab auf Abbildung 2 sowie Blatt 5 und 7 (Anhang A) verweisen:

- **Absatz 1 (Architektur & Schnittstellenvertrag):** Trennung zwischen Host-Rechner (`-K3`, Python: Wahrnehmung, Kalibrierung, Planung, Kinematik) und Mikrocontroller (`-K1`, C++: Endanschläge, Rampen, I²C-Ausgabe). Synchroner *Request-Response*-Vertrag über USB: jeder Befehl bekommt genau eine Quittung (`ANF-FW-01`, `ANF-FW-15`), Firmware sendet nie unaufgefordert.
- **Absatz 2 (Firmware-Zustandsautomat):** `firmware/lib/zustand/zustand.cpp` (11 der 38 automatisierten Firmware-Unit-Tests, `pio test -d firmware -e native`), *Finite State Machine* (`GESPERRT`, `BEREIT`, `FAHRT`), *Fail-Safe*-Anlauf (`setup()` schaltet PWM ab, `ANF-FW-05`), gestaffeltes Zuschalten alle $1000\,\text{ms}$ (`ANF-FW-14`), achsweise Rampen (`ANF-FW-04`), Endanschläge (`ANF-FW-03`), 500-ms-Watchdog (`ANF-FW-07`), Vorteiler-Rücklesen (`ANF-FW-10`), Vorrang von `STOPP` (hält) und `SPERREN` (kraftlos, `ANF-FW-12`).
- **Absatz 3 (Kamera & zweistufige Kinematik):** Logitech C270 ($1280 \times 720\,\text{Pixel}$) mit vier ArUco-Marken und projektiver Homographie (`vision/calibration.py`, `ANF-SW-03`, `[QUELLE PRÜFEN & LESEN: @szeliski2022vision]`). Zweistufige Berechnung (`drivers/kinematik_4dof.py`): (1) Zielkoordinaten über die Armmaße in Gelenkwinkel (`[QUELLE PRÜFEN & LESEN: @lynch2017modern]`; $h_0 = 85\,\text{mm}$ und $r_0 = 2{,}7\,\text{mm}$ sind keine gemessenen Maße, sondern beim Greifen an G1 nachgestellte Wirkwerte, Dokument 21), (2) empirisch vermessene Stützstellen-Tabellen (`config/waveshare_4dof.yaml`) in Pulsbreiten (`PULS <achse> <us> <us/s>`), da reale Servos vom Nennbereich ($500\,\mu\text{s}$ bis $2500\,\mu\text{s}$) [@waveshare2018hat] abweichen.]

![Funktionsschaltplan Signalweg von der Bildaufnahme über Erkennung, Umrechnung und Firmware bis zur Greiferlage (Blatt 4; SVG mit KI-Unterstützung erstellt, geprüft 13.12.2026, neu gesetzt 14.12.2026).](../images/plaene/rc-servo-funktionsplan-signalweg.svg){width=95%}

## Objekterkennung, KI-Planung, Schutzschicht und Datenschutz

[SCHREIBIMPULS – 3 kompakte Absätze selbst verfassen und vorab auf Abbildung 3 verweisen:

- **Absatz 1 (Erkennungsverfahren `ANF-AUF-03`):** Gegenüberstellung von OpenCV (`vision/peg_detector.py`: Farbsegmentierung, optionale Frame-Mittelung und morphologisches Öffnen, `[QUELLE PRÜFEN & LESEN: @szeliski2022vision]`) und dem gewählten multimodalen LLM [TODO: Modell, lokal/Edge vs. Cloud und Prompt-Struktur erst nach Entscheidung in Schritt 3 exakt eintragen].
- **Absatz 2 (Datenschutz / *Privacy by Design* nach Art. 5 Abs. 1 Verordnung (EU) 2016/679 [DSGVO]):** Entschieden ist das lokale LLM (14.12.2026): Das Kamerabild bleibt auf dem Mac, der Planer lässt nur Adressen auf dem eigenen Rechner zu (FMEA F11). Nur falls doch ein Cloud-LLM zum Vergleich läuft, dokumentieren: Bildbeschnitt auf das Arbeitsfeld (FMEA F11), organisatorische Regel gegen Hände/Personen/Dokumente im Sichtfeld, API-Schlüssel nur als Umgebungsvariable, geprüfte Anbieter-Bedingungen zu Drittlandtransfer/Speicherdauer/Trainings-Opt-out, lokale Lösung bzw. Einwilligung für den Bedientest M6 sowie Speicher- und Löschkonzept für `data/llm_logs/`.
- **Absatz 3 (Sortierablauf, Schutzschicht & Degradation `ANF-AUF-04`):** `run_sorting_session` (`ai/llm_planner.py`), max. 20 Planungszyklen (*Wahrnehmen, Planen, Prüfen, Ausführen, Protokollieren*), nummerierte Kegel im Bild (`[QUELLE PRÜFEN & LESEN: @yang2023som]`, `[QUELLE PRÜFEN & LESEN: @liu2024moka]`). Deterministische Schutzschicht (`ANF-SW-06`) aus Fehlermöglichkeits- und Einflussanalyse (FMEA), *Hazard and Operability Study* (HAZOP) und *Systems-Theoretic Process Analysis* (STPA, `[QUELLE PRÜFEN & LESEN: @leveson2018stpa]`): Prüfung von Format, Erreichbarkeit, Tempo, Zonenbelegung (max. 3 Kegel je Zone) und Erkennungssicherheit. Gestufte **Degradation**: Bei LLM-Ausfall plant der regelbasierte Planer nur diesen einen Zug, im nächsten Zyklus fragt das Programm wieder das LLM; nach 3 Ablehnungen in Folge übernimmt der regelbasierte Planer ganz; nach erneut 3 Ablehnungen in Folge geordneter Abbruch mit Ruhestellung – klar abgrenzen vom Sofortabbruch (`Strg+C` / Laufzeitfehler sendet `SPERREN`, Arm wird kraftlos ohne Ruhestellung). Übergabe (*Handover*) an Menschen, 9 feste Bewegungsschritte, Trockenlauf `--dry-run` (wahrnehmen, planen, prüfen und protokollieren, aber kein Fahrbefehl an den Arm; die Schritte stehen nur als `DRY_RUN` im Log, unabhängig vom gewählten Treiber). Davon getrennt: `--driver mock_4dof` nutzt den echten Treiber mit simuliertem Transport (Nachbildung der Firmware mit virtueller Uhr), aber ohne Physikmodell der Mechanik.]

![Programmablaufplan des Sortierbetriebs mit Schutzschicht, Degradation auf den regelbasierten Planer und Handover (Blatt 6; SVG mit KI-Unterstützung erstellt, geprüft 13.12.2026, neu gesetzt 14.12.2026).](../images/plaene/rc-servo-funktionsplan-sortierablauf.svg){width=75%}

## Versuchs- und Messdesign

<!-- WICHTIG: Die folgenden Messreihen M1–M6, AK-04 und die Sicherheitsproben sind am Stand 13.12.2026 (stufe0-ms1) noch GEPLANT! Erst NACH tatsächlicher Durchführung ins Präteritum umformulieren und etwaige Abweichungen im realen Ablauf ehrlich dokumentieren. -->

[GEPLANT – nach Abschluss von MS2–MS4 als 3 bis 4 Fließtext-Absätze im Präteritum ausformulieren:

- **Allgemein:** Einheitliche Protokollierung nach `templates/messprotokoll_vorlage.csv` (Rohdaten unter `data/`), Unsicherheitsauswertung nach *Guide to the Expression of Uncertainty in Measurement* (GUM, `[QUELLE PRÜFEN & LESEN: @jcgm2008gum]`), Diagrammerstellung per Python-Skript (`templates/din_plot_template.py`, KI-Unterstützung offenlegen) in Anlehnung an DIN 461 (`[QUELLE PRÜFEN & LESEN: @ihk_din461]`) als Vektor-PDF.
- **M1 (Kraft/Drehmoment, `ANF-AUF-02`):** Statische Kraftmessung an Hebelarmen $100\,\text{mm}$, $150\,\text{mm}$ und $r_{\max}$ inklusive Größtfehler; $r$ ist der waagerechte Abstand von der Achse des Schultergelenks in der flachsten erreichbaren Pose ($\alpha = 13{,}1^\circ$, $\beta = -7{,}1^\circ$; Dokument 20, M1), Umrechnung in Gelenkmomente (`[QUELLE PRÜFEN & LESEN: @lynch2017modern]`). Eingesetztes Messmittel (Kraftmesser/Prüfmassen) und dessen Messunsicherheit konkret angeben. Offen: Ob der Kraftmesser mit $2\,\text{N}$ Messbereich den MG996R an Achse 1 zum Nachgeben bringt (Dokument 20, M1); sonst bleibt die Spalte „Beobachtete Grenze“ leer bzw. „> Messbereich“.
- **M2 (Elastizität/Nachschwingen):** Stufenweise Belastung $0{,}25\,\text{N}$ bis $1{,}0\,\text{N}$ (je 5 Wiederholungen mit Entlastung dazwischen; höchstens $0{,}15\,\text{N}\cdot\text{m}$, unter dem Blockiermoment des MG90S, Dokument 20, M2); Bestimmung der effektiven Bildrate der C270; nach dem Abtasttheorem erfasst die Kamera nur Schwingungen unterhalb der halben Bildrate (`[QUELLE PRÜFEN & LESEN: @szeliski2022vision]`), unter Beachtung von Bewegungsunschärfe und Rolling-Shutter.
- **M3 (Wiederholgenauigkeit/Umkehrspiel):** `experiments/kreisscheibe.py` fährt das Polarraster an und misst jeden Punkt mit 10 Kamerabildern (`--bilder`); Anfahrten wiederholt das Skript nicht; für die Wiederholstreuung deshalb den Lauf [TODO: Anzahl] Mal wiederholen bzw. die zehn Hin- und Rückfahrten des Umsetztests (`experiments/umsetzen.py`, `AK-01`) auswerten; getrennte Auswertung von systematischem Fehler, Streuung und Umkehrspiel in Anlehnung an ISO 9283 (`[QUELLE PRÜFEN & LESEN: @dagalakis1998standards]`).
- **M4 (Latenz):** 1000 serielle Schreib-Lese-Zyklen (Median, 99. Perzentil, Maximum als Histogramm) + Kamera-Erfassungsverzögerung (`[QUELLE PRÜFEN & LESEN: @chaumette2016visual]`); die Antwortzeit des LLM je Planungszyklus erst nach der Modellwahl in Schritt 3 (Feld `latency_ms` im Entscheidungslog unter `data/llm_logs/`).
- **M5 (Objekterkennung):** Testbilder in drei Lichtszenarien **L1–L3** (*Distribution Shift*) mit Grundwahrheit; 7×7-Konfusionsmatrix (sechs Farben + Hintergrund), ausgewertet über Makro-Precision und Makro-Recall der sechs Farbklassen sowie separate Hintergrund-FPR (`[QUELLE PRÜFEN & LESEN: @powers2020evaluation]`); offen: was eine Hintergrundprobe ist (z. B. Kandidatenregion oder Rasterzelle), sonst lassen sich die richtig Negativen nicht zählen. Ablation von Frame-Mittelung und morphologischem Öffnen; offen: welche übrigen Stufen von `vision/peg_detector.py` (CLAHE, morphologisches Schließen) in der Konfiguration „ohne Filter“ eingeschaltet bleiben. Mittlere Laufzeit je Bild für jede Konfiguration; Direktvergleich mit dem multimodalen LLM auf identischen Bildern.
- **Sortierbetrieb (`AK-04`), Sicherheitsproben & M6:** Mindestens 10 Sortierzyklen nach Einschalt-Checkliste (Schutz gegen *Lapses*); drei Sicherheitsproben (Fehlkoordinate, gezogenes USB-Kabel in `FAHRT`, mehrdeutige Anweisung); M6 mit Armmasse, Bilanz und Bedientest mit einer ungeschulten dritten Person (`[QUELLE PRÜFEN & LESEN: @dguv2017_fbhm080]`).]

---

# Ergebnisse

<!-- WICHTIG: Ausschließlich gemessene Daten, Unsicherheiten, Tabellen und Beobachtungen berichten – keinerlei Ursachenforschung oder Wertung! -->

## Vorab-Verifikation und Basisdaten (`stufe0-ms1`, Stand 13.12.2026)

[SCHREIBIMPULS – bereits abgeschlossene Messwerte vom 13.12.2026 (Dokument 21) in einem kurzen, sachlichen Absatz im Präteritum übertragen:

- Umsetztest **AK-01:** 10 von 10 Umsetzungen gegriffen und abgelegt, zwischen zwei Stellen auf $R = 170\,\text{mm}$ ($30^\circ$ auseinander), G1 $(0 \mid 144{,}5)$ und A1 $(-87{,}6 \mid 121{,}7)\,\text{mm}$, mit einem Kegel. Vorher griff ein erster Lauf nicht; $h_0$, $r_0$, der Versatz von Achse 0 und die Greifhöhe ($15 \rightarrow 16\,\text{mm}$) wurden danach an G1 nachgestellt. G1 war damit zugleich Justier- und Prüfstelle. Kamera bei allen 20 Absenkungen: Spitze radial $+4{,}3\,\text{mm}$ ($s = 0{,}40\,\text{mm}$), tangential $-0{,}7\,\text{mm}$ ($s = 0{,}64\,\text{mm}$) (Dokument 21). Bei 10 von 10 liegt die untere Grenze des zweiseitigen 95-%-Vertrauensbereichs der Erfolgsquote bei etwa $69\,\%$ [gerechnet, Clopper-Pearson: $0{,}025^{1/10} \approx 0{,}69$]; die Aussage gilt nur für diese zwei Stellen.
- Ringtest der Greiferhöhe ($z_{\text{Soll}} = 16\,\text{mm}$ bei $45^\circ$, $90^\circ$, $135^\circ$; mit dem Geodreieck auf ganze Millimeter abgelesen): bei $R = 160\,\text{mm}$ im Mittel $14{,}3\,\text{mm}$, bei $R = 170\,\text{mm}$ im Mittel $16{,}7\,\text{mm}$.
- Achse 1 (MG996R, Prüffahrt von unten in Schritten von $50\,\mu\text{s}$; im Betrieb fährt der Treiber Achse 1 von oben an, weil ihre Tabelle so gemessen ist): bis $1450\,\mu\text{s}$ brummfrei bei $0{,}036\,\text{A}$ Netzteilstrom des ganzen Arms ($0{,}025\,\text{A}$ bei $1400\,\mu\text{s}$).]

## Mechanische Kennwerte: Kraft, Elastizität und Genauigkeit (M1–M3)

### M1: Kraft und Drehmoment

[GEPLANT – nach MS2 Ergebnisse sachlich in 2–3 Sätzen einführen und auf Tabelle 2 sowie Abbildung 4 verweisen.]

Table: Gemessene statische Kräfte und berechnete Drehmomente der Messreihe M1 (Unsicherheiten als Größtfehler).

| Hebelarm $r$ in mm | Gemessene Kraft $F \pm \Delta F$ in N | Drehmoment $M \pm \Delta M$ in N·m | Beobachtete Grenze |
| :---: | :---: | :---: | :--- |
| 100 | [TODO] | [TODO] | [TODO] |
| 150 | [TODO] | [TODO] | [TODO] |
| [TODO: $r_{\max}$] | [TODO] | [TODO] | [TODO] |

**Geplante Abbildung** · Kraft und Drehmoment in Abhängigkeit vom Hebelarm in Anlehnung an DIN 461 (M1; Fehlerbalken zeigen den Größtfehler). Datei nach der Messung einfügen (`../../plots/m1_kraft_drehmoment.pdf`).

### M2: Elastizität und Nachschwingen

[GEPLANT – nach MS2 Auslenkungen für $0{,}5\,\text{N}$ bis $2{,}0\,\text{N}$ (Mittelwert und Standardabweichung über je 5 Wiederholungen), Nachgiebigkeit in $\text{mm}/\text{N}$, gemessene Bildrate der C270 in $\text{Bilder}/\text{s}$ (fps), theoretische Frequenzgrenze (halbe Bildrate) und beobachtetes Nachschwingen sachlich berichten; auf Abbildung 5 verweisen.]

**Geplante Abbildung** · Auslenkung am Greifer über der Prüflast in Anlehnung an DIN 461 (M2; Fehlerbalken zeigen die Standardabweichung aus $n = 5$ Wiederholungen). Datei nach der Messung einfügen (`../../plots/m2_elastizitaet.pdf`).

### M3: Wiederholgenauigkeit und Umkehrspiel

[GEPLANT – nach MS2 systematischen Positionsfehler, zufällige Streuung (Wiederholgenauigkeit) und Umkehrspiel in mm aus [TODO: Zahl] Anfahrten je Rasterpunkt getrennt berichten; auf Abbildung 6 verweisen.]

**Geplante Abbildung** · Räumliche Verteilung von Positionsfehler, Wiederholstreuung und Umkehrspiel auf dem Polarraster (M3; $n =$ [TODO] Anfahrten je Punkt). Datei nach der Messung einfügen (`../../plots/m3_wiederholgenauigkeit.pdf`).

## Zeitverhalten und Latenz (M4)

[GEPLANT – nach MS2 Ergebnisse der 1000 Schreib-Lese-Zyklen und der Kamera-Latenz, nach Schritt 3 die LLM-Antwortzeiten sachlich zusammenfassen; auf Tabelle 3 und Abbildung 7 verweisen.]

Table: Ergebnisse der Latenzmessungen (M4).

| Messgröße | Stichprobe $n$ | Median in ms | 99. Perzentil in ms | Maximum in ms |
| :--- | :---: | :---: | :---: | :---: |
| USB-Seriell Schreib-Lese-Zyklus (Mac $\leftrightarrow$ XIAO) | 1000 | [TODO] | [TODO] | [TODO] |
| Kamera-Erfassungsverzögerung (Logitech C270) | [TODO] | [TODO] | [TODO] | [TODO] |
| Antwortzeit multimodales LLM pro Planungszyklus | [TODO] | [TODO] | [TODO] | [TODO] |

**Geplante Abbildung** · Histogramm der seriellen Bus-Latenz über $n = 1000$ Schreib-Lese-Zyklen in Anlehnung an DIN 461 (M4). Datei nach der Messung einfügen (`../../plots/m4_latenz_histogramm.pdf`).

## Objekterkennung: OpenCV und multimodales LLM im Vergleich (M5)

[GEPLANT – nach MS3 Kennzahlen aus den Konfusionsmatrizen über L1–L3, Effekt der einzeln geschalteten Filter und LLM-Vergleich sachlich berichten; auf Tabelle 4 verweisen.]

Table: Ergebnisse der Objekterkennung in den drei Lichtszenarien L1 bis L3 (M5; Precision und Recall als Makro-Mittelwert über sechs Farbklassen, FPR für die Hintergrundklasse).

| Verfahren / Konfiguration | Lichtszenario | Makro-Precision | Makro-Recall | Hintergrund-FPR | Mittlere Laufzeit je Bild in ms |
| :--- | :---: | :---: | :---: | :---: | :---: |
| OpenCV (ohne Filter) | L1 / L2 / L3 | [TODO] | [TODO] | [TODO] | [TODO] |
| OpenCV (nur Frame-Mittelung) | L1 / L2 / L3 | [TODO] | [TODO] | [TODO] | [TODO] |
| OpenCV (nur morphologisches Öffnen) | L1 / L2 / L3 | [TODO] | [TODO] | [TODO] | [TODO] |
| OpenCV (beide Filter aktiv) | L1 / L2 / L3 | [TODO] | [TODO] | [TODO] | [TODO] |
| Multimodales LLM ([TODO: Modell]) | L1 / L2 / L3 | [TODO] | [TODO] | [TODO] | [TODO] |

## Sortierbetrieb, Sicherheitsproben und Bilanz (AK-04, M6)

### Sortierlauf (AK-04)

[GEPLANT – nach MS4 Zahl der Zyklen ($\ge 10$), Anteil korrekt sortierter Kegel, Zahl abgelehnter Züge durch die Schutzschicht, Zahl der Fallbacks auf den regelbasierten Planer sowie protokollierte Fehlschläge aus `data/llm_logs/` rein beschreibend berichten.]

### Sicherheitsproben

[GEPLANT – nach MS4 Ergebnisse der drei Sicherheitsproben aus Tabelle 5 knapp und wertfrei einführen.]

Table: Protokollierte Ergebnisse der drei Sicherheitsproben.

| Prüfprobe (FMEA / HAZOP / STPA) | Erwartetes Verhalten | Beobachtetes Verhalten | Ergebnis |
| :--- | :--- | :--- | :---: |
| Fehlkoordinate außerhalb des Arbeitsraums | Ablehnung durch Schutzschicht (`ANF-SW-06`), keine Fahrt | [TODO] | [TODO] |
| Abgezogenes USB-Kabel in `FAHRT` | [TODO] (erwartet, nicht gemessen: XIAO ohne Versorgung, PCA9685 hält die letzte Pulsbreite; `rc-servo-plaene`, Abschnitt Blatt 5, [KI-Ergänzung]) | [TODO] | [TODO] |
| Mehrdeutige Benutzeranweisung | Rückfrage, Handover an Menschen oder Ablehnung | [TODO] | [TODO] |

### Gesamtbilanz und Bedientest (M6)

[GEPLANT – nach MS4/M6 Gesamtmasse des Arms in g, zusammengefasste Werte für Positionsfehler und Nachgiebigkeit sowie rein beschreibende Beobachtungen aus dem Bedientest mit einer dritten Person (Dauer, Rückfragen, Fehlbedienungen) berichten.]

---

# Diskussion

## Erklärbarkeit der KI, Datenanalyse und Datenschutz

[SCHREIBIMPULS – nach MS4 als 3 bis 4 geschlossene Fließtext-Absätze selbst ausformulieren:

- **Absatz 1 (Erklärbarkeit an echten Logs, `ANF-AUF-05`):** Anhand von 2–3 konkreten Beispielen aus `data/llm_logs/` – ausdrücklich **inklusive** eines abgelehnten Zugs oder Fehlschlags (Schutz gegen *Cherry Picking* und *Survivorship Bias*) – erklären, wie das Modell vom nummerierten Kamerabild (`[QUELLE PRÜFEN & LESEN: @yang2023som]`, `[QUELLE PRÜFEN & LESEN: @liu2024moka]`) zu seinem Funktionsaufruf gelangt und wo Black-Box-Grenzen bzw. Halluzinationen auftreten (`[QUELLE PRÜFEN & LESEN: @firoozi2023foundation]`).
- **Absatz 2 (OpenCV vs. LLM & Datenanalyse):** Vergleich *Feature-Engineering* vs. Foundation Model auf Basis der eigenen M5-Zahlen; Einordnung des Basisraten-Problems (`[QUELLE PRÜFEN & LESEN: @powers2020evaluation]`) und kritische Prüfung, ob Frame-Mittelung und morphologisches Öffnen praktisch relevant waren (statt nur messbar).
- **Absatz 3 (Datenschutz & Zielkonflikt):** Begründung der Entscheidung für das lokale Edge-Modell gegenüber der Cloud-API (Latenz, Kosten, Art. 5 Abs. 1 DSGVO, Retention/Trainings-Opt-out; Modellgüte des kleinen lokalen Modells als Preis) sowie Reflexion des Zielkonflikts zwischen ausführlichen Entscheidungslogs mit Bildern (Safety/Erklärbarkeit) und Datenminimierung/Speicherbegrenzung.]

## Mechanik, Sicherheit, menschliche Faktoren und empirische Gütekriterien

[SCHREIBIMPULS – nach MS2–MS4 als 3 bis 4 geschlossene Fließtext-Absätze selbst ausformulieren und jede Aussage auf eigene Messwerte aus dem Kapitel Ergebnisse stützen:

- **Absatz 1 (Fehlerarten & SOTIF):** Trennung zwischen *Fault* (Abweichung des PCA9685-Oszillators vom Nennwert, einmal gemessen und im Code ausgeglichen, Getriebespiel), *Failure* (MG90S unter Last, LLM-Ausfall) und *Disturbance* (Lichtwechsel L1–L3); Bewertung, inwieweit Fehlklassifikationen bei intakter Hardware/Software ein *SOTIF*-Problem darstellen.
- **Absatz 2 (Mechanik, Kinematik & Latenz):** Erklärung von M1–M3 und der Höhenabweichung ($14{,}3\,\text{mm}$ vs. $16{,}7\,\text{mm}$); Reichweite der zweistufigen Tabellen-Kinematik ohne Positionsrückmeldung; Einordnung der M4-Latenz im *Look-and-Move*-Betrieb (`[QUELLE PRÜFEN & LESEN: @chaumette2016visual]`); strikte Trennung von **Auslöser** und **Ursache** bei Fehlgriffen in AK-04.
- **Absatz 3 (*Swiss Cheese Model*, STPA & Restrisiken):** Bewertung der gestaffelten Barrieren (Schutzschicht gegen *Unsafe Control Actions* `[QUELLE PRÜFEN & LESEN: @leveson2018stpa]`, Firmware-Grenzen/Watchdog, 1,4-A-Begrenzung, XT60-Trennstelle, Checkliste) samt ehrlicher Benennung offener Löcher (kraftloses Absinken bei `SPERREN`; weiterlaufendes letztes PWM-Signal des PCA9685 bei gezogenem USB-Kabel, erwartet, aber erst mit der Sicherheitsprobe zu prüfen). Ausdrücklicher Hinweis (*Absence of Evidence* $\neq$ *Evidence of Absence*): Drei bestandene Sicherheitsproben beweisen keine generelle Maschinensicherheit.
- **Absatz 4 (Empirische Gütekriterien & *Human Factors*):** Kritische Bewertung von Objektivität, Validität, Reliabilität und Generalisierbarkeit der eigenen Messreihen sowie Einordnung des Bedientests M6 nach *Slips*, *Lapses*, *Mistakes* und *Handover*.]

## Antwort auf die Leitfrage: „Spielzeug oder mehr?“

[SCHREIBIMPULS – **strikt ergebnisoffen** erst nach Vorliegen aller Messwerte M1–M6 und AK-04 selbst verfassen (Schutz vor *Sycophancy*, *Motivated Reasoning* und *Confirmation Bias*):

- Eigene Messwerte (M1 Traglast/Moment, M2 Nachgiebigkeit, M3 Genauigkeit/Umkehrspiel, M4 Latenz, M5 Erkennungsgüte, AK-04 Erfolgsquote mit Vertrauensbereich, da $n \ge 10$ Zyklen nur eine grobe Aussage tragen, M6 Bedientest) sachlich gegen industrielle Maßstäbe und den rechtlich-normativen Rahmen spiegeln: Verordnung (EU) 2023/988 (Produktsicherheitsverordnung, ProdSVO), Verordnung (EU) 2023/1230 (Maschinenverordnung, anwendbar ab 2027), ISO-9283-Kennwerte (`[QUELLE PRÜFEN & LESEN: @dagalakis1998standards]`), DGUV-/IFA-Kollaborationsgrenzwerte (`[QUELLE PRÜFEN & LESEN: @dguv2015_209_074]`, `[QUELLE PRÜFEN & LESEN: @dguv2017_fbhm080]`, `[QUELLE PRÜFEN & LESEN: @zimmermann2023sicherheit]`) sowie die Anforderungen an einen belastbaren *Safety Case* und Security im *Safety/Security Nexus*.
- **Bewusst beide Seiten gleichwertig prüfen:** Welche Messwerte sprechen für „nur Spielzeug“ (z. B. geringe Traglast, Umkehrspiel, Ausfall MG90S, fehlende Rückmeldung/Sicherheit)? Welche belegen einen darüber hinausgehenden Nutzen (z. B. reproduzierbare Handhabung innerhalb bestimmter Toleranzen oder Eignung als Lehr-/Laborprüfstand)?
- Daraus ein eigenes, klares und an die Messdaten gebundenes Gesamturteil ableiten.]

## Limitationen und Ausblick auf Stufe 1

[SCHREIBIMPULS – 1 bis 2 Absätze selbst verfassen:

- Methodische Grenzen der Stufe 0 offen benennen (z. B. Bildrate, Bewegungsunschärfe und Rolling-Shutter der C270 bei M2; fehlende Kraft-/Kontaktmessung am Greifer; Stichprobengröße $n = 1$ im Bedientest M6; Preprint-Status einzelner KI-Quellen; eigene KI-Nutzung im Projekt).
- Konkrete, prüfbare Fragestellungen für das Folgeprojekt **Stufe 1** (*LeRobot SO(101)-Follower*, 6 DOF, serielle Bus-Servos mit Positionsrückmeldung, gleiches Vergleichsraster nach `AK-02`) ableiten.]

---

# Quellen {-}

::: {#refs}
:::

---

# Anhang {-}

## Anhang A: Schalt- und Funktionspläne (Blätter 1–7) {-}

Die maßhaltigen Vektorpläne liegen im Projektverzeichnis unter `images/plaene/` vor: Übersichtsschaltplan (Blatt 1), Verbindungsschaltplan (Blatt 2), Übersichtsschaltplan Versorgung (Blatt 3), Funktionsschaltplan Signalweg (Blatt 4), Zustandsdiagramm Firmware (Blatt 5), Programmablaufplan Sortieren (Blatt 6) sowie Aufbau und Aufgabenteilung (Blatt 7). Die Ersteller- und KI-Hinweise sind jeweils im Schriftfeld der Pläne vermerkt.

## Anhang B: Rohdaten und Messprotokolle (M1–M6) {-}

Alle Rohdaten liegen als CSV- und JSON-Dateien im Ordner `data/`, zusammengefasst in Dokument 21 (Messwerte der Stufe 0). Die Rastermessung `experiments/workspace_heatmap.py` schreibt das 24-Spalten-Schema von `templates/messprotokoll_vorlage.csv`; die Mess-Skripte der Stufe 0 (Ringtest, Kreisscheibe, Umsetztest, Achsmessungen) schreiben eigene Spalten mit Semikolon als Trenner.

## Anhang C: Stückliste und Kostenübersicht {-}

Die vollständige Stückliste mit Preisen und Herkunft der Teile steht in `hardware/rc-servo-stueckliste.md`; dort ist der Tausch an Achse 1 gegen ein zweites Stück MG996R vermerkt. [TODO: Preis und Herkunft des zweiten MG996R in der Stückliste nachtragen.]

## Anhang D: Auszug aus den KI-Entscheidungsprotokollen (`data/llm_logs/`) {-}

[TODO: Zwei repräsentative JSON-Protokollauszüge – einen regulär freigegebenen Zug und einen von der Schutzschicht abgelehnten Zug – zusammen mit dem zugehörigen nummerierten Kamerabild dokumentieren. Vor Abdruck auf Datenschutz prüfen: keine API-Header, keine lokalen Benutzerpfade mit Klarnamen, keine personenbezogenen Bildmerkmale.]

## Anhang E: Nachverfolgbarkeit der Projektanforderungen {-}

Table: Zuordnung der Aufgaben-Anforderungen zu Abschnitten, Messreihen und Nachweisen.

| Anforderung | Inhalt | Abschnitt im Bericht | Nachweis / Artefakt |
| :--- | :--- | :--- | :--- |
| `ANF-AUF-01` | Kit-Auswahl begründen | Hardwareaufbau, Kit-Auswahl und Energieversorgung | Stückliste, Waveshare-Unterlagen |
| `ANF-AUF-02` | Kraft, Drehmoment, Elastizität und Wiederholgenauigkeit (M1–M3, `AK-05`) | Versuchs- und Messdesign; Mechanische Kennwerte | CSV unter `data/`, Tab. 2, Abb. 4–6 |
| `ANF-AUF-03` | Vergleich OpenCV vs. multimodales LLM (M5) | Objekterkennung, KI-Planung, Schutzschicht und Datenschutz; Versuchs- und Messdesign; Objekterkennung (M5); Erklärbarkeit der KI | Konfusionsmatrizen, Tab. 4 |
| `ANF-AUF-04` | Sortieren (6 Farben, 2 Zonen, 10 Zyklen) | Objekterkennung, KI-Planung, Schutzschicht und Datenschutz; Versuchs- und Messdesign; Sortierbetrieb (AK-04, M6) | `data/llm_logs/`, Tab. 5 |
| `ANF-AUF-05` | Erklären, was die KI macht | Erklärbarkeit der KI; Anhang D | Beispiel-Logs mit Bildmarken |
| `ANF-AUF-06` | Leitfrage „Spielzeug oder mehr?“ beantworten | Motivation und Forschungsfrage; Antwort auf die Leitfrage | Bilanz M6, Industriebenchmark |

---

# Eigenständigkeitserklärung {-}

[TODO: Bei Abgabe das **vorgefertigte PDF-Formular der Hochschule Bielefeld (HSBI)** anfügen, handschriftlich mit Ort, Datum und Unterschrift versehen und darin alle Verwendungszwecke von KI-Werkzeugen (z. B. Programmier- und Skript-Unterstützung, Erstellung/Überarbeitung von SVG-Plänen, Literaturrecherche, begründete Text-Korrekturvorschläge, LLM im Versuchsbetrieb) vollständig und wahrheitsgemäß angeben.]
