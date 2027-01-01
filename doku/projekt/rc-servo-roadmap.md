---
titel: "RC-Servo-Roboterarm – Roadmap Stufe 0"
typ: plan
tags: [roboterarm, rc-servo, roadmap, aufgaben]
verwandt: ["[[rc-servo-plaene]]", "[[rc-servo-stueckliste]]", "[[rc-servo-code-regeln]]"]
status: entwurf
---

# RC-Servo-Roboterarm – Roadmap Stufe 0

**Fassung vom 14.12.2026** · Claude Opus 5.5 nach Vorgaben von Jan Unger

**Abgleich vom 31.12.2026** · M1 und M2 nach Dokument 20 und Laborleitfaden

Stand 13.12.2026. Der Arm ist gebaut, die Firmware läuft und der Umsetztest AK-01 ist bestanden. Von den fünf Schritten der Stufe 0 ist Schritt 1 mit MS1 abgeschlossen. Die Schritte 2 bis 5 sind offen. [Dokument 19](../docs/19_auswertung_lehrmaterial_2526ws_projekt2.md) nennt die Quelle der Aufgabenstellung. Die Anforderungen stehen in Dokument 17, die Messreihen M1 bis M6 in Dokument 20, die gemessenen Werte in [Dokument 21](../docs/21_stufe0_messwerte_stueckliste_datenblaetter.md). Die Roadmap gibt die Reihenfolge vor. Termine sind offen.

## Übersicht

Die Grafik zeigt die fünf Schritte, ihre Abhängigkeiten und die Meilensteine:

![Roadmap der Stufe 0: erledigter Stand, fünf Schritte bis zum Bericht, fünf Meilensteine und die offenen Entscheidungen](../images/plaene/rc-servo-roadmap.svg){.hoch}

Schritt 2 und Schritt 3 können nach Schritt 1 nebeneinander laufen. Schritt 4 braucht die bewertete Erkennung aus Schritt 3. Für den realen Sortiervergleich M6 müssen zusätzlich M1 bis M5 ausgewertet und die rechte Ablagezone geprüft sein. Die Freigabe dafür steht aus. Schritt 5 braucht die Ergebnisse aus Schritt 2 und Schritt 4.

## Stand nach den vier Phasen

Dokument 01 und 02 teilen das Projekt in vier Phasen. So weit ist jede am 13.12.2026:

| Phase | Stand | Offen |
|:------|:--------------|:--------------|
| 1 Hardware, Aufbau, Stromversorgung | erledigt; Achse 1 trägt seit 13.12.2026 einen MG996R, Versorgung \qty{12,0}{\volt} mit \qty{1,4}{\ampere} | Kit-Auswahl für den Bericht begründen (`ANF-AUF-01`) |
| 2 Messungen | Arbeitsraum und Kinematik sind vermessen (Dokument 21) | M1, M2 und M4; zu M3 die Wiederholungen je Punkt und die Auswertung |
| 3 Steuerung, Kinematik, Koordinaten | erledigt; gemessene Tabellen statt analytischer Kinematik, Umsetztest mit 10 von 10 | – (obere Grenze von Achse 1 und Höhe der Greiferspitze auf dem Ring am 13.12.2026 erledigt, siehe Dokument 21) |
| 4 Objekterkennung, KI im Betrieb, Erklärbarkeit | Erkennung mit OpenCV und Planer sind gebaut; Trockenlauf mit dem regelbasierten Planer am 12.12.2026 | M5, Sortierlauf am Arm mit Sprachmodell (LLM), Erklärung der KI |

## Meilensteine

Jeder Meilenstein hat ein prüfbares Kriterium:

| Meilenstein | Erreicht, wenn | Nachweis |
|:--------|:----------------|:-----------|
| MS1 Stand eingefroren | Schritt 1 ist erledigt und die Config committet | erreicht am 13.12.2026, siehe Dokument 21 |
| MS2 AK-05 erfüllt | M1 bis M3 liegen mit Rohdaten, Messunsicherheit und Diagramm vor | CSV unter `data/`, Diagramme |
| MS3 Erkennung bewertet | die Konfusionsmatrix für drei Lichtszenarien liegt vor | Auswertung zu M5 |
| MS4 AK-04 erfüllt | mindestens zehn Zyklen sind gefahren, jeder umgesetzte Kegel liegt in der Zone seiner Farbe | Entscheidungslog unter `data/llm_logs/` |
| MS5 Stufe 0 abgeschlossen | Bericht und Vortrag sind fertig | Bericht, Folien, Video |

## Aufgaben

### Schritt 1: Arm festlegen

Vor den Messreihen muss der Arm feststehen, sonst sind die Werte nicht vergleichbar:

- [x] Obere Grenze von Achse 1 prüfen. Von unten auf \qty{1450}{\micro\second} gefahren, brummt der MG996R nicht; am Netzteil \qty{0,036}{\ampere}, bei \qty{1400}{\micro\second} \qty{0,025}{\ampere} [gemessen 2026-12-13, Dokument 21].
- [x] Höhe der Greiferspitze innen und außen auf dem Ring messen. Ringtest bei \qty{45}{\degree}, \qty{90}{\degree} und \qty{135}{\degree}: bei \qty{160}{\milli\metre} im Mittel \qty{14,3}{\milli\metre}, bei \qty{170}{\milli\metre} \qty{16,7}{\milli\metre} statt \qty{16}{\milli\metre} [gemessen 2026-12-13, Dokument 21].
- [x] Die zwei Prüfpunkte zur Logikversorgung des PCA9685 in den [Plänen](rc-servo-plaene.md) abhaken: \qty{3,3}{\volt} am PCA9685 bei abgezogenem XIAO, kein Durchgang zwischen P4 Pin 1 und dem Anschluss VDD [beides gemessen 2026-12-13]. Der ESP32-S3 bekommt seine \qty{3,3}{\volt} über USB vom Mac.
- [x] Liste „Offen“ in Dokument 21 aufräumen. Der Abschnitt „Offen“ ist dort seit dem 13.12.2026 entfernt. Die Anfahrrichtung von Achse 2 ist geklärt, der Treiber fährt sie von unten an (`drivers/waveshare_4dof.py`).
- [x] Die Konfiguration für MS1 ist seit dem 13.12.2026 festgelegt (Dokument 21). Bis MS2 bleiben Kinematik und Endanschläge unverändert.

Die Tabelle von Achse 0 über \qty{2400}{\micro\second} nachzustellen, kann entfallen: Das betrifft nur Stellen jenseits von etwa \qty{169}{\degree} (\qty{2400}{\micro\second} sind laut `achse0_tabelle` \qty{168,9}{\degree}), die Sortierzonen liegen zwischen \qty{35}{\degree} und \qty{145}{\degree}.

Zwei Punkte aus dem früheren Abschnitt „Offen“ von Dokument 21 bleiben bis MS2 zurückgestellt. Die Tabellen und Ersatzwerte gelten bis dahin weiter.

- Die Tabelle von Achse 0 weicht je Puls bis \qty{1,7}{\degree} vom mittleren Versatz ab. In der Kreisscheibe vom 13.12.2026 lag die Spitze bei \qty{45}{\degree} und \qty{70}{\degree} \qtyrange{4}{7,5}{\milli\metre} im Uhrzeigersinn daneben, bei \qtyrange{90}{135}{\degree} höchstens \qty{1,5}{\milli\metre} (Dokument 21). Nachstellen ließe sie sich mit `data/drehachse_20261213_124142.csv`. Die rechten Sortierzonen liegen bei \qtyrange{35}{55}{\degree}; ob die Abweichung dort stört, prüft Schritt 4.
- Der radiale Gang über den Ring (damals etwa \qty{\pm 2,5}{\milli\metre}) bleibt ebenfalls. Nach dem Ringtest vom 13.12.2026 bleiben $h_0$, $r_0$ und die Tabellen; Kegel und Ablagezonen liegen auf $R = \qty{170}{\milli\metre}$, wo die Höhe auf etwa \qty{1}{\milli\metre} passt (Dokument 21, „Ringtest in Greifhöhe“).

### Schritt 2: Messen

Für M1 und M2 gilt [Dokument 20](../docs/20_mess_sicherheits_und_evaluationskonzept.md), Abschnitt 2.3, Stand vom 14.12.2026. Abweichungen vorab mit Datum und Grund dokumentieren. Eine Lastreihe ist damit noch nicht freigegeben.

- [ ] **M1 vorab klären.** Dokument 20 sieht eine Kraftmessung bis zum sichtbaren Nachgeben vor. Die Halteprobe nach [Laborleitfaden](../../Laborheft/Projektleitfaden.md) endet beim ersten Anzeichen von Nachgeben, Rutschen, Brummen oder Erwärmung. Sie belegt nur eine Untergrenze für die geprüfte Pose. Vor der Hauptreihe die zulässige Last und die Abbruchkriterien je Pose festlegen. Keine Grenzlast erzwingen.
- [ ] **M1 Kraft und Drehmoment.** Hebelarme \qty{100}{\milli\metre}, \qty{150}{\milli\metre} und größter Radius, jeweils mit Größtfehler. Den Nullpunkt des Kraftmessers vor jeder Messung ablesen und abziehen (siehe [Stückliste](../hardware/rc-servo-stueckliste.md)).
- [ ] **M2 Elastizität.** Präregistriert sind \qtyrange{0}{1,0}{\newton} in Schritten von \qty{0,25}{\newton} mit fünf Wiederholungen je Stufe und Entlastung dazwischen. Bei sichtbarem Nachgeben die Reihe sofort beenden und die Stufe protokollieren.
- [ ] Bildrate der C270 im Messaufbau bestimmen. Sie begrenzt, bis zu welcher Frequenz das Nachschwingen mit der Kamera messbar ist.
- [ ] M3 Wiederholgenauigkeit: zehn Anfahrten je Punkt auf dem Polarraster, Streuung und Umkehrspiel getrennt vom systematischen Fehler. `experiments/kreisscheibe.py` fährt jeden Punkt bisher einmal an; die Wiederholung fehlt noch.
- [ ] M4 Latenz: 1000 Schreib-Lese-Zyklen als Histogramm mit Median, 99. Perzentil und Maximum; dazu die Verzögerung der Kamera messen. Ein Messprogramm dafür gibt es noch nicht.
- [ ] Rohdaten jeder Messreihe als CSV nach `templates/messprotokoll_vorlage.csv` unter `data/` ablegen.

### Schritt 3: Erkennen

Die Aufgabe fragt, ob OpenCV oder ein multimodales LLM die Kegel erkennen soll. Der Vergleich ist eine eigene Entscheidung (`ANF-AUF-03`):

- [x] LLM festlegen: lokal auf dem Mac (Entscheidung des Nutzers, 14.12.2026), über Ollama und die OpenAI-kompatible Schnittstelle (`--backend lokal`). Das Kamerabild verlässt den Rechner nicht; der Planer lässt nur Adressen auf dem eigenen Rechner zu (Dokument 20, FMEA F11). Vorgabe in der Config ist `qwen3-vl:8b-instruct` [gewählt]; es verarbeitet laut der Ollama-Bibliothek Bilder und Tool-Aufrufe und braucht etwa \qty{6}{\giga\byte} [KI-Ergänzung, nach Suchergebnissen, am Mac noch nicht erprobt].
- [ ] Ollama installieren, das Modell laden und den Prompt-Grenzfall einmal mit dem lokalen LLM fahren (Dokument 20, Abschnitt 4.5; siehe [Befehle](../messungen/befehle.md)).
- [ ] Testbilder in den drei Lichtszenarien L1 bis L3 aufnehmen, mit bekannter Lage und Farbe jedes Kegels.
- [ ] OpenCV auswerten: Konfusionsmatrix über sechs Farben und Hintergrund, dazu Precision, Recall und Falsch-Positiv-Rate (FPR), gerechnet mit `evaluate_confusion_matrix` in `vision/peg_detector.py`.
- [ ] Frame-Mittelung und morphologisches Öffnen je einmal ein- und ausschalten. Beide sind eigene Übertragung, nicht aus der Arbeit von Mannherz (Dokument 18); ob sie wirken, zeigt erst dieser Vergleich.
- [ ] Dieselben Bilder dem multimodalen LLM geben und die Ergebnisse gegenüberstellen.

### Schritt 4: Sortieren

Das Sortierziel steht in `ANF-AUF-04` (sechs Farben in zwei Zonen, höchstens drei Kegel je Zone):

- [ ] Trockenlauf mit dem gewählten LLM in `ai/llm_planner.py` mit `--driver mock_4dof`, `--dry-run` und passendem `--backend`. Mit echtem Treiber kann schon das Verbinden trotz `--dry-run` die Achsen freigeben.
- [ ] An einer rechten Sortierzone (\qtyrange{35}{55}{\degree}) prüfen, ob der Kegel trotz der Abweichung der Tabelle von Achse 0 in der Zone landet (Schritt 1, zurückgestellte Punkte).
- [ ] Sicherheitsproben fahren: Fehlkoordinate, abgezogenes USB-Kabel, mehrdeutige Anweisung (Dokument 20, Abschnitt 1 und 4.3).
- [ ] Einschalt-Checkliste aus Dokument 20, Abschnitt 4.4, vor jedem Lauf durchgehen.
- [ ] Sortierlauf am Arm mit Kamera und LLM: mindestens zehn Zyklen (AK-04).
- [ ] Je Fehlschlag Auslöser und Ursache getrennt notieren; das Entscheidungslog unter `data/llm_logs/` sichern.
- [ ] Einen Lauf als Video aufnehmen, als Reserve für den Vortrag.

### Schritt 5: Auswerten und berichten

Die Checkliste für Bericht und Vortrag steht in Dokument 20, Abschnitt 6:

- [ ] Diagramme mit `templates/din_plot_template.py` erzeugen.
- [ ] Bilanz aus M6 füllen: Arm wiegen, Positionsfehler und Nachgiebigkeit eintragen.
- [ ] Kurzen Bedientest mit einer dritten Person machen (Dokument 20, M6).
- [ ] Kit-Auswahl begründen (`ANF-AUF-01`).
- [ ] Erklären, was die KI macht: Raster aus Dokument 20, Abschnitt 5, mit Beispielen aus dem Entscheidungslog (`ANF-AUF-05`).
- [ ] Leitfrage „Spielzeug oder mehr?“ beantworten (`ANF-AUF-06`).
- [ ] Bericht nach IMRAD schreiben und den Vortrag mit Live-Sortierlauf vorbereiten.
- [ ] In der [Stückliste](../hardware/rc-servo-stueckliste.md) Herkunft und Preis des zweiten MG996R nachtragen.

## Entscheidungen

Diese Punkte sind offen und stehen vor dem genannten Schritt an:

| Entscheidung | Vor | Worum es geht |
|:--------|:----|:----------------------|
| M1 an Achse 1 | Schritt 2 | Last und Abbruch je Pose klären. Die \qty{2}{\newton} bezeichnen den Messbereich des Kraftmessers. |
| Termine | Schritt 2 | Abgabe und Vortrag sind in dieser Notiz nicht bekannt; ohne sie bleibt die Roadmap eine Reihenfolge |
| Vergleichsraster für AK-02 | Stufe 1 | Polarraster auch auf Stufe 1 oder nur die gemeinsamen Punkte bei $z = \qty{55}{\milli\metre}$ |
| 3D-Drucker | Stufe 1 | Anycubic Mega S nach `ANF-HW-04` oder ein neuer Drucker; betrifft `ANF-3D-02` |

## Danach: Stufe 1

Stufe 1 beginnt erst nach MS5. Die Aufgabe verlangt sie nicht; sie ist eine eigene Erweiterung (Dokument 17, Abschnitt 0). Die Reihenfolge dort: Passform-Testdruck (`ANF-3D-05`), Teile für den SO(101)-Follower beschaffen, Arm aufbauen, Treiber am echten Bus prüfen, dieselben Messreihen fahren und mit Stufe 0 vergleichen (AK-02).

## Offene Punkte aus anderen Notizen

Diese Punkte liegen nicht auf dem Weg der Roadmap:

- `messungen/rc-servo-oszilloskop.md` hat vier offene Aufgaben zum Oszilloskop (Messung 3 Teil B, Bildschirmfoto per Skript, Dekodierung von I$^2$C und CAN). Für den Abschluss der Stufe 0 sind sie nicht nötig.
- Die Checkliste „Lieferumfang je Modul“ gilt je neuem Modul, etwa für das Messprogramm zu M4. Die aktuelle Fassung der [Code-Regeln](rc-servo-code-regeln.md) enthält diese frühere Checkliste nicht mehr.
