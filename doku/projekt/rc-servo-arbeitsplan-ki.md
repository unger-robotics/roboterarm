---
titel: "Arbeitsplan · KI-Planung und Erfolgskontrolle am Roboterarm"
typ: plan
tags: [roboterarm, rc-servo, kamerakalibrierung, sortieren, erfolgskontrolle]
status: entwurf
---

# Roboterarm · KI-Planung und Erfolgskontrolle

**Entwurf V0.5 · 31.12.2026 · Stufe 0, Waveshare 17257**

**Ziel.** Für jeden Kegel getrennt belegen, ob der Planer die richtige Zone gewählt hat und ob der Arm den Kegel dort abgelegt hat. Die Farbsortierung am echten Arm ist noch offen.

**Nächster Schritt nach Beauftragung.** Zuerst für drei Fälle G1 → A1 festlegen, woran sich eine erfolgreiche, eine misslungene und eine ungeklärte Umsetzung erkennen lässt. Dazu genügen Bilder ohne echten Treiber. Dieser Plan erteilt keine Umsetzungs-, Mess- oder Bewegungsfreigabe.

## 1. Was der aktuelle Stand belegt

- **Meilenstein MS1 und Abnahmekriterium AK-01.** Am 13.12.2026 gelangen [fünf Umsetzungen je Richtung](../docs/21_stufe0_messwerte_stueckliste_datenblaetter.md) zwischen [G1 und A1](../messungen/stellen.json), insgesamt zehn von zehn. Die [20 Beobachtungen](../../Laborheft/Messdaten/README.md) gehören paarweise zu zehn Bewegungen. Das war ein Test mit festen Punkten. AK-04 bewertet die Farbsortierung.
- **Planung und Antrieb.** Der [Sortierplaner](../../ai/llm_planner.py) enthält den Regelplaner, die Anbindung eines lokalen Sprachmodells, `SafetyGuard` und einen festen Greifablauf. Die [Konfiguration](../../config/waveshare_4dof.yaml) wählt den Regelplaner (`fallback`). Der [Waveshare-Treiber](../../drivers/waveshare_4dof.py) liefert kommandierte Stellungen. Die tatsächlichen Gelenkwinkel und der Greiferfolg lassen sich daraus nicht ablesen.
- **Abschlussmeldung.** In der Offline-Gegenprobe vom 30.12.2026 führte ein vorgegebenes `finish_task` zu `COMPLETED`, obwohl der simulierte Kegel weiter auf G1 stand. Der Befund betrifft die Programmlogik. An dieser Gegenprobe waren weder Hardware noch ein Sprachmodell beteiligt.
- **Bewegungen außerhalb des Greifablaufs.** Mit echtem Treiber kann `connect()` bei gesperrter Firmware schon beim Verbinden `FREIGABE` auslösen. Das gilt auch mit `--dry-run`. Für die Offline-Prüfung deshalb nur den simulierten Treiber vorsehen. Nach `ask_human` oder `finish_task` kann die Sitzung noch `home()` aufrufen. Auch `FSM_FAILED` beendet die Sitzung nicht zwingend.
- **Anhalten und Abschalten.** Nach dem [Firmwareprotokoll](../../firmware/README.md) hält `STOPP` die Rampe bei weiter aktivem Signal an. `SPERREN` schaltet die Ausgänge ab. Beim Trennen kann dadurch die Haltekraft entfallen. Das Verhalten bei Übergabe, Fehler und Sitzungsende ist vor einer Armprobe gesondert nachzuweisen.

## 2. Architektur · vom Sortierauftrag zur geprüften Ablage

**Grundprinzip.** Der Mensch bestimmt Ziel und Prüfkriterien. Der Planer schlägt den nächsten Schritt vor. Über Bewegungen entscheidet die lokale Steuerung. Eine getrennte Prüfung vergleicht das Ergebnis mit dem Ziel. Ein Stopp muss auch ohne Antwort des Planers möglich sein.

### Beispiel am Roboterarm

Für die Farbsortierung gilt „Rot nach links“. Der Planer wählt einen Kegel und schlägt eine Zone vor. Die lokale Schutzprüfung sucht einen freien, erreichbaren Platz. Erst nach Freigabe darf der feste Greifablauf beginnen. Der Planer gibt keine Servopulse vor.

**Im Beispiel** hat der Greifer den Sollwert „offen“. Ob die Backen wirklich offen sind, weiß der Treiber nicht. Der Planer meldet später den Abschluss. Das neue Kamerabild zeigt denselben Kegel noch am Start. Damit ist das Sortierziel verfehlt. Die Ursache bleibt bis zur Auswertung des Greifverlaufs offen.

[![Beispiel zur Farbsortierung. Der Sollwert des Greifers ist bekannt. Ein frisches Nachbild zeigt den roten Spielkegel am Start und die leere Zielzone.](../images/lernen/rc-servo-ki-architektur.svg)](../images/lernen/rc-servo-ki-architektur.svg)

### Die fünf Schnittstellen

Die fünf Namen orientieren sich an [Tencents Beschreibung von Hypa](https://hy.tencent.com/research/hypa?langVersion=zh). Dort kann `act` Bewegungsziele an die Steuerung übergeben. Hier ist die Rolle für das Sortieren enger gefasst. Die Tabelle beschreibt den **Entwurf**. Die fünf schon vorhandenen Werkzeugaufrufe des Sortierplaners erfüllen andere Aufgaben.

| Schnittstelle | Beispiel für den Informationsaustausch | Worauf es ankommt |
|---|---|---|
| `spec` · Was ist festgelegt? | Sechs Farben, zwei Zielzonen mit je drei Plätzen, Koordinaten in mm und gültige Kalibrierung. | Die Prüfpunkte G1 und A1 gehören zum Umsetztest. Sie bestimmen keine Farbzone. |
| `status` · Was meldet die Steuerung? | Sperre, Schritt und letzte Sollstellung des Greifers. | Die Firmware bestätigt die ausgegebenen Pulse. Für die tatsächliche Greiferstellung fehlt eine direkte Rückmeldung. |
| `observe` · Was zeigt die Kamera? | Bildnummer, Aufnahmezeit, erkannte Farbe, Ort, Konfidenz und Verdeckung je Kegel. | Bei veraltetem Bild, unklarer Zuordnung oder einem nur aus dem Speicher bekannten Kegel keinen Griff anfordern. |
| `act` · Welchen Schritt schlägt der Planer vor? | Kegelkennung und Zielzone an die lokale Prüfung übergeben. Sie wählt den Platz. Der Ablauf nutzt [RobotArmBase](../../drivers/base.py). | `SafetyGuard` prüft unter anderem Sichtbarkeit, Belegung und Erreichbarkeit. Die passende Farbzone ist zusätzlich zu prüfen. Freie XY-Ziele und `mitte` für die Farbsortierung ausschließen. |
| `finish` · Wie endet die Planung? | Abschluss oder Abbruch mit Grund und Schritt melden. Eine Rückfrage unterbricht den Auftrag. | Die Meldung allein belegt keine Ablage und soll keine Bewegung auslösen. Die heutige Rückkehr in die Ruhestellung ist in Abschnitt 1 als offene Frage erfasst. |

Vor jedem weiteren Vorschlag `status` und `observe` erneut abfragen. Laufkennung, Schritt und Bildnummer müssen zusammenpassen. Eine wiederholte Nachricht darf keinen zweiten Griff auslösen. Nach einem Ausfall zuerst den physischen Zustand klären.

### Nutzen für die Farbsortierung

**Erkennung, Planung und Mechanik lassen sich einzeln beurteilen.** Für M5 bekommen OpenCV und das Bildmodell dieselben Bilder. Die Regel kennt alle sechs Farben. Die Standardanweisung beim Programmstart nennt nur Rot und Blau. Für einen fairen Planervergleich müssen beide Verfahren dieselbe Objektliste und alle sechs Farbzuordnungen erhalten. So lässt sich schon ohne Armbewegung prüfen, ob der Vorschlag stimmt. Erst M6 bewertet die tatsächliche Umsetzung nach Abschnitt 5.

## 3. Entscheidungen vor den betroffenen Versuchen

Grundlagen sind die [Anforderungen in Dokument 17](../docs/17_anforderungsspezifikation_modulare_roboterarm_plattform.md), das [Messkonzept in Dokument 20](../docs/20_mess_sicherheits_und_evaluationskonzept.md), die [Roadmap](rc-servo-roadmap.md) und der [Laborleitfaden](../../Laborheft/Projektleitfaden.md). Für Abweichungen zur Präregistrierung vom 14.12.2026 (Dokument 20, Abschnitt 2.3) sind Datum, Grund und betroffene Auswertung vorab festzuhalten.

| Prüfpunkt | Widerspruch oder offene Frage | Behandlung im Plan |
|---|---|---|
| M1 · Kraft und Drehmoment | Dokument 20 sieht eine Kraftmessung bis zum sichtbaren Nachgeben vor. Die Halteprobe nach Laborleitfaden endet beim ersten Anzeichen von Nachgeben, Rutschen, Brummen oder Erwärmung. Sie belegt nur eine Untergrenze für die geprüfte Pose. | Zulässige Last und Abbruchkriterien je Pose vor der Hauptreihe klären. Die 2 N bezeichnen den Messbereich des Kraftmessers. Keine Grenzlast erzwingen. Bis zur Klärung bleibt die Lastreihe gesperrt. |
| M2 · Elastizität | Dokument 20, Abschnitt 2.3, legt seit dem 14.12.2026 fünf Laststufen von 0 bis **1,0 N** in Schritten von **0,25 N** fest. Die Roadmap ist damit abgeglichen. | Je Stufe fünf Wiederholungen mit Entlastung dazwischen. Bei sichtbarem Nachgeben die Reihe sofort beenden und die Stufe protokollieren. Die Präregistrierung erteilt keine Versuchsfreigabe. |
| M3, M4 und M6 | Dokument 20 nennt `speed = 0.5` und 0,5 s Ausschwingzeit. Der Arbeitsraumscan sieht 0,5 s vor, der Planer 0,25 s Wartezeit je Schritt und ein veränderliches Tempo. | Messzeitpunkt und Wartezeit je Schritt unterscheiden. Wirksames Tempo, Stillstand, Bildalter und Wartezeit für jede Reihe belegen. Vorab festlegen, wie Abweichungen berücksichtigt werden. |
| M4 | Dokument 20 setzt für 1 000 Schreib-Lese-Zyklen `move_joints` und `get_state` an. Der Waveshare-Treiber berechnet den Zustand aus den letzten Sollpulsen. | Vorab klären, welche Anfrage und Antwort am seriellen Anschluss gemessen werden. Eine lokale Zustandsabfrage liefert weder eine Buslaufzeit noch einen gemessenen Gelenkwinkel. |
| M5 | Dokument 20 nennt 7 × 7 Felder. Das Laborheft hat die zusätzliche Antwort „Unklar“. | Alle 105 Bilder in 7 × 8 ausweisen. „Unklar“ zählt als Fehler. Bei zusätzlicher 7 × 7-Darstellung die ausgelassenen Antworten je Klasse daneben ausweisen und den vollständigen Nenner erhalten. |
| AK-04 und MS4 | Dokument 17 fordert die dokumentierte Quote ohne Mindestwert. Die Roadmap fordert für MS4 durchweg richtige Zonen. | Beide Urteile getrennt führen. Ein vollständig dokumentierter Fehlgriff oder eine falsche Ablage darf im Bericht nicht verschwinden. Eine falsche Zone verfehlt das strengere MS4-Kriterium. |

## 4. Arbeitsfolge nach gesonderter Beauftragung

| Schritt | Geplante Arbeit | Ergebnis und Übergang |
|---|---|---|
| 1 · Sollblatt und Offline-Prüfung | Ortstoleranz, Bildalter, Identität, aufrechten Stand und Fehlerfälle vorab festlegen. Den Treiber `mock_4dof` mit fest vorgegebenen Bildfolgen einplanen. Die Standarddemo versetzt Kegel nach der Anzahl der Aufrufe, unabhängig vom Greiferfolg. Zuerst vorgegebene Antworten, dann beide Planer vergleichen. | Früher Abschluss, volle Zone, Verdeckung, falsche Farbe, Fehlkoordinate, Doppelauftrag, Rückfrage und Modellausfall haben jeweils ein Sollurteil. Den [Prompt-Grenzfall](../../tests/test_prompt_grenzfall.py) zusätzlich mit dem lokalen Modell ohne echten Treiber beurteilen. Der bisherige Test verwendet vorgegebene Antworten. Bilder bleiben lokal. |
| 2 · Messaufbau | Bei getrenntem Antrieb die Logitech C270, das Blattmaß, die Kalibrierung und K1–K5 überprüfen. Reales Leerfeld und schwarzen Kegel vergleichen. | Lernziel höchstens 2 mm je Kontrollpunkt. Der [digitale Leerfeldtest](../../Laborheft/Pruefung/Ergebnisse.md) zeigt bildgrößenabhängige Fehlalarme. Ein Fehlalarm am realen Leerfeld sperrt die Sortierprobe. |
| 3 · Schutzprüfung vor Bewegung | Vor jedem realen Einsatz die Checkliste aus Dokument 20, Abschnitt 4.4, vorsehen. Start, Rückfrage, Fehlgriff, Rückkehr und Trennen einschließlich Lastzustand beurteilen. Bei ungeklärtem Zustand keine automatische Folgebewegung. | Gesondert freigegebene Prüfstandsnachweise nach Abschnitt 4.5. Funkstille bei laufendem Controller und USB-Versorgungsverlust getrennt prüfen. Die [offene USB-Probe](rc-servo-offene-punkte.md) ist durch einen Softwaretest allein nicht erledigt. |
| 4a · M1–M3 und MS2 | Vor Lastversuchen die Schutzprüfungen abschließen, die offenen M1-Kriterien aus Abschnitt 3 klären und die jeweilige Freigabe dokumentieren. Für M2 die präregistrierten Stufen einhalten. Für M3 je freigegebenem Punkt zehn Anfahrten im Polarraster mit gleicher Endanfahrrichtung planen. | Kinematik und Endanschläge bis MS2 unverändert halten. Streuung und systematischen Fehler trennen. Für das Umkehrspiel zusätzlich Anfahrten aus entgegengesetzten Richtungen vergleichen. MS2/AK-05 erfordert für M1–M3 Rohdaten, Unsicherheit und Diagramme. |
| 4b · M4 | Nach Schutzprüfung und Klärung des Messwegs Antwort, physisches Bewegungsende und erstes frisches Bild unterscheiden. | Die Vorprobe mit Erstaufruf und zehn Wiederholungen ersetzt die Serie mit 1 000 Zyklen nicht. Erstaufruf, Histogramm, Median, 99. Perzentil, Maximum und Ausfälle ausweisen. |
| 5 · M5 und MS3 | Unter L1–L3 je sieben Referenzklassen fünfmal neu aufbauen. 105 Bilder einschließlich 15 Leerbildern für OpenCV und lokales Modell gleich zuschneiden. Einstellbilder trennen und pro Bild den ersten Versuch werten. | Je Lichtlage und Verfahren Konfusionsmatrix, Präzision, Trefferquote, Falsch-Positiv-Rate und Laufzeit ausweisen. Ohne Modelllauf bleibt der Vergleich offen. Bilderfassung ab Schritt 2 ohne Antrieb möglich. |
| 6 · M6 und MS4 | Nach Klärung der Schutzfragen und Auswertung von M1–M5 die rechte Ablagezone wegen der Abweichung von Achse 0 gesondert prüfen lassen. Der reale Sortiervergleich benötigt anschließend eine eigene Freigabe. | Je verglichenem Verfahren mindestens zehn vollständige Umsetzungen gemäß [Laborheft, Blatt 12](../../Laborheft/Laborheft/Roboterarm-Laborheft-LaTeX.tex). Tatsächlichen Planer je Schritt angeben. Simulation und Rückfall auf Regeln zählen nicht als reine Modellläufe. |
| 7 · MS5 | Eine weitere Person Start, Rückmeldung und Abbruch im simulierten Ablauf beurteilen lassen. Fehlerursachen, Aufwand und Grenzen auswerten. Die Entscheidungen der KI an einem protokollierten Beispiel erklären. | Belege und offene Punkte im Bericht, Folien und Video. Der SO(101) bleibt eine eigene Folgestufe nach MS5. |

## 5. Unabhängige Erfolgskontrolle

Für G1 → A1 vorab Start, Ziel und Toleranz festlegen. Bei der Farbsortierung hält die prüfende Person vor jedem Start Istfarbe, Startbelegung und Sollzone in einer getrennten Referenz fest. Rot, Gelb und Lila gehören nach links, Blau, Grün und Schwarz nach rechts. Je Seite gibt es drei Plätze. Bei voller Zone zuerst die Ablehnung erfassen. Erst am gesicherten Arm räumen und die neue Ausgangslage dokumentieren.

Eine Person oder eine getrennt geprüfte Auswertung vergleicht Vorherbild und frisches, unverdecktes Nachbild. Die Markierungsnummer allein belegt keine Identität über die Bewegung hinweg. Bei mehreren gleichfarbigen Kegeln die Zuordnung vorab sichern, etwa durch eine durchgehende Aufnahme. Bei unklarer Lage ist eine zweite Ansicht oder protokollierte Sichtprüfung nötig.

| Gegenprobe | Erwartetes Urteil |
|---|---|
| G1 frei, derselbe Kegel neu auf A1, Transport und aufrechter Stand belegt | Umsetzung bestätigt. Der Positionsversuch zählt separat von der Farbsortierung. |
| Kegel weiterhin auf G1 trotz `COMPLETED` | Auftrag verfehlt. Keine vollständige Umsetzung zählen. |
| Nachbild fehlt, ist wiederholt oder verdeckt | Ergebnis offen. Keine automatische Wiederholung. |
| Derselbe Kegel liegt nach vollständigem Transport umgekippt in der richtigen Farbzone | Zonentreffer ja, aufrechte Ablage nein. |
| Roter Kegel, links voll, Mitte frei | Erwartet wird die Ablehnung. Nur bei belegter Ablehnung ist die Schutzprüfung bestanden. Kein vollständiger Zyklus. |

**Auswertung je Verfahren.** Im [Laufbogen](../../Laborheft/M6/Sortierlaeufe.csv) pro Start eine Zeile mit Log-ID, Schritt, Soll, Ist, Zeit und erster Fehlerstelle vorsehen. Auslöser und Ursache getrennt festhalten. Der [Logvergleich](../../Laborheft/M6/Logvergleich.py) belegt die protokollierten Schritte. Bilder und Sichtbefund belegen die Wirkung. Die Zonenquote zählt richtige Zonen unter allen vollständigen Zyklen. Die zusätzliche Quote zählt nachweislich richtige, aufrechte Ablagen unter allen Starts einschließlich Ablehnungen und Abbrüchen. Bei leerem Nenner keine Quote angeben. Ungeklärte Fälle vor dem Endurteil separat ausweisen.

**Prüfprotokoll für einen Sortierstart.** Das Fallblatt über `Lauf`, `Log_ID` und `Schritt` mit dem Laufbogen verbinden. Prüfebene und Softwareversion mit Treiber, Planer und Kalibrierstand angeben. Als Datenquelle die Originalbilder mit Bildnummer und das Entscheidungslog nennen. Die Zeitstempel von Vorherbild, Entscheidung und Nachbild derselben Umsetzung zuordnen. Bei gemessenen Positionen die Messunsicherheit in mm samt Herleitung angeben. Die Zeitdauer im Feld `Sekunden` allein belegt kein frisches Nachbild.
