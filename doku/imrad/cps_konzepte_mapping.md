# CPS-Fachkonzepte im Projekt RC-Servo-Roboterarm (Mapping für Bericht & Kolloquium)
#roboterarm #rc-servo #cps #safety #security #architektur
Stand: 2026-12-14 (Version 5)  
Hinweis zur Urheberschaft: Erstellt mit KI-Unterstützung (Gemini), von Jan Unger gepromptet – als Arbeits- und Lernübersicht; im Bericht nur jene Begriffe verwenden, die dort auch konkret analytisch genutzt werden (Vermeidung von *Cargo Cult Science*).

---

## 1. Einführung & Systemverständnis

| CPS-Konzept | Konkreter Bezug im Roboterarm-Projekt | Platz im IMRAD-Bericht |
| :--- | :--- | :--- |
| **CPS vs. Mechatronik** | Laut Vorlesung integriert schon die Mechatronik Mechanik, Elektronik und Informatik; ein CPS kennzeichnet vor allem die Vernetzung über Systemgrenzen hinweg, die Einbindung in größere Netze sowie Selbstorganisation und Lernen. Der reine 4-DOF-Arm mit PCA9685 ist danach ein mechatronisches System; in Richtung CPS weisen vor allem die (ggf. vernetzte) LLM-Planung und die Kopplung mit Vision, Logging und Schutzschicht. Ob das für „CPS“ reicht, ist im Bericht zu begründen. | Einordnung als CPS |
| **Echtzeit ohne Undo** | Ein fehlerhafter Fahrbefehl lässt sich nicht „zurückrollen“ – er führt unmittelbar zu Kollisionen, umgeworfenen Kegeln oder mechanischer Überlastung. | Einordnung als CPS; Systemarchitektur; Mechanik und Sicherheit |
| **Co-Design / Aufgabenteilung Cyber vs. Physik** | Mechanische Grenzen (MG90S an Achse 1 blockiert unter Last) erzwingen den Hardware-Umbau (MG996R); systematische Abweichungen zwischen Nenn- und Realwinkel werden dagegen in Software per Stützstellen-Tabelle kompensiert. | Hardwareaufbau; Systemarchitektur; Mechanik und Sicherheit |
| **Warum CPS? (+/-)** | Plus: Flexibilität (LLM-Planung, Farbsortierung), Software-Updates; Minus: geringere Robustheit, höhere Komplexität, potenzielle Angriffsflächen. | Leitfrage |

---

## 2. Architektur & Autonomie

*Hinweis gegen Begriffs-Überfrachtung: Im Bericht genügt ein konsistentes Rahmenmodell (z. B. vertikale Schichtenzerlegung Host/Mikrocontroller + Autonomie-Stack). Das 5C-Modell ist optional für das Kolloquium.*

| CPS-Konzept | Konkreter Bezug im Roboterarm-Projekt | Platz im IMRAD-Bericht |
| :--- | :--- | :--- |
| **Schichtenzerlegung & Schnittstellenvertrag** | Host Mac/Python (Wahrnehmung, Planung, Umrechnung) ↔ XIAO ESP32-S3 (Endanschläge, Rampen, PWM). Strikter serieller Request-Response-Vertrag: jeder Befehl erhält genau eine Quittung (`ANF-FW-01`), Firmware sendet nie unaufgefordert. | Systemarchitektur (Blatt 4, 5 & 7) |
| **Worst-Case-Timing** | In **M4** werden gezielt **99. Perzentil und Maximum** statt nur Durchschnittswerte bestimmt (Echtzeit-Betrachtung am Worst Case). | Versuchs- und Messdesign; Zeitverhalten (M4) |
| **Edge vs. Cloud** | Architekturentscheidung in Schritt 3, getroffen am 14.12.2026: lokales LLM auf dem Mac (Edge / On-Device, `--backend lokal` über Ollama) statt Cloud-LLM; Datenschutz, Kosten und Unabhängigkeit vom Netz gegen die Modellgüte eines kleinen Modells. | Objekterkennung und KI-Planung; Erklärbarkeit der KI |
| **Autonomie-Stack** *(optional: 5C)* | **Perception** (C270 + OpenCV) → **Location/Mapping** (ArUco-Homographie) → **Planning** (LLM / regelbasierter Planer) → **Controls** (Rampen + interne Servo-Regelkreise). | Systemarchitektur |
| **Entscheidungsfindung: FSM + LLM-Agent** | Hybride Architektur: deterministische **Finite State Machine** (`GESPERRT`, `BEREIT`, `FAHRT`) auf dem XIAO kombiniert mit **LLM-gestütztem Agenten** (feste Funktionsaufrufe auf hoher Abstraktionsebene) innerhalb deterministischer Sicherheitsgrenzen. | Systemarchitektur; Objekterkennung und KI-Planung; Erklärbarkeit der KI |

---

## 3. KI-Grundlagen & Intelligente Datenanalyse

| CPS-Konzept | Konkreter Bezug im Roboterarm-Projekt | Platz im IMRAD-Bericht |
| :--- | :--- | :--- |
| **Feature-Engineering vs. Bitter Lesson** | Kernvergleich in **ANF-AUF-03 / M5**: OpenCV nutzt explizites Feature-Engineering (Farbräume, Frame-Mittelung, morphologisches Öffnen – schnell, transparent, datensparsam); das multimodale LLM verarbeitet Rohpixel per Transformer und *In-Context Learning* (Set-of-Mark-Prompt). | Einordnung als CPS; Objekterkennung und KI-Planung; Erklärbarkeit der KI |
| **Detektionstheorie & Basisraten-Problem** | **M5** nutzt Konfusionsmatrix, TPR/Recall, FPR und Precision über 6 Farben + Hintergrund (Makro-Mittelwert über Farbklassen + Hintergrund-FPR; offen: was als Hintergrundprobe zählt, sonst sind die richtig Negativen nicht zählbar). Wenn Hintergrund/Nicht-Kegel dominieren, senkt schon eine kleine FPR die Precision erheblich (Basisraten-Problem). | Versuchs- und Messdesign; Objekterkennung (M5); Erklärbarkeit der KI |
| **Verteilungsverschiebung (Distribution Shift)** | Die drei Lichtszenarien **L1–L3** prüfen gezielt, wie empfindlich OpenCV-Schwellwerte und das LLM auf veränderte Umgebungsbedingungen reagieren. | Versuchs- und Messdesign; Erklärbarkeit der KI; Mechanik und Sicherheit |
| **Erklärbarkeit, Testbarkeit & Fallbacks** | LLMs liefern Pseudo-Wahrscheinlichkeiten für Tokens, sind Black-Box-Systeme und nicht erschöpfend testbar – daher zwingend geschützt durch Schutzschicht (`ANF-SW-06`), JSON-Logging und Fallback auf den regelbasierten Planer. | Objekterkennung und KI-Planung; Erklärbarkeit der KI |

---

## 4. Entwicklungsprozesse & Teststrategie

| CPS-Konzept | Konkreter Bezug im Roboterarm-Projekt | Platz im IMRAD-Bericht |
| :--- | :--- | :--- |
| **Inkrementelles V-Modell** | Phasen 1–4 und Meilensteine MS1–MS5 spiegeln Entwurf (links) gegen Verifikation/Abnahme (rechts: 38 Firmware-Tests, AK-01, AK-04, AK-05); Stufe 1 (SO(101)) bildet das nächste Inkrement. | Material und Methoden; Limitationen |
| **Requirements Engineering & Traceability** | Rückverfolgbarkeit von Anforderungen (`ANF-FW-01` bis `-15`, `ANF-SW-03`/`06`, `ANF-AUF-01` bis `-06`) bis in Schaltpläne, Code und Prüfproben (Anhang E). | Material und Methoden; Anhang E |
| **Testpyramide (Unit / Mock-Test / System / Abnahme)** | 38 Firmware-Unit-Tests, Trockenlauf `--dry-run` (planen, prüfen, protokollieren, kein Fahrbefehl an den Arm, unabhängig vom Treiber), Simulation mit `--driver mock_4dof` (echter Treiber, simulierter Transport als Nachbildung der Firmware, ohne Physikmodell der Mechanik), reale Messreihen M1–M4 sowie Gesamtsystem- und Abnahmetests (AK-01, AK-04). | Systemarchitektur; Objekterkennung und KI-Planung; Versuchs- und Messdesign |
| **Konfigurationsmanagement** | Einfrieren von Hardwarestand, Endanschlägen und Stützstellen-Kinematik per Git-Tag `stufe0-ms1` vor allen Messreihen. | Material und Methoden |

---

## 5. Safety, Human Factors, Security & Privacy

| CPS-Konzept | Konkreter Bezug im Roboterarm-Projekt | Platz im IMRAD-Bericht |
| :--- | :--- | :--- |
| **Fehler / Ausfall / Störung** | **Fehler (Fault):** Abweichung des PCA9685-Oszillators vom Nennwert (25,848 MHz statt 25 MHz, einmal gemessen, im Code ausgeglichen), Getriebespiel. **Ausfall (Failure):** MG90S an Achse 1 kam unter Last nur bis etwa 650–730 µs und blockierte beim Anheben (12.12.2026); Ausfall des LLM-Backends. **Störung (Disturbance):** Fremdlicht/Schatten in L1–L3. | Hardwareaufbau; Mechanik und Sicherheit |
| **Gefährdung, Schaden, Grenz-/Restrisiko** | **Gefährdung:** bewegter Arm/Greifer, kraftloses Absinken bei `SPERREN`. **Restrisiko:** verbleibendes Risiko nach Schutzschicht, Endanschlägen und Strombegrenzung (1,4 A). Abgrenzung **Safety vs. Security vs. Reliability**. | Einordnung als CPS; Mechanik und Sicherheit; Leitfrage |
| **Normen-Pyramide & SOTIF** | Verordnung (EU) 2023/988 (ProdSVO) & Verordnung (EU) 2023/1230 (Maschinenverordnung, ab 2027, explizit mit Software & HMI), Typ-A (ISO 12100), Typ-B (ISO 13849 PL), IEC 61508 (SIL). **SOTIF** (*Safety of the Intended Functionality*): Fehlklassifikation durch Lichtwechsel/Blendung bei technisch intakter Kamera und fehlerfreiem Code. | Einordnung als CPS; Mechanik und Sicherheit; Leitfrage |
| **FMEA, HAZOP & STPA** | **FMEA** (bottom-up, F1–F13 in Dokument 20, z. B. F1 Netzteil, F3 Greifer-Servo, F4 USB-Seriell-Bus); **HAZOP** (Abweichungen: zu schnell, außerhalb Bereich); **STPA** (*Unsafe Control Action*: technisch gültiger Fahrbefehl auf belegte Zielzone oder unsichere Koordinate). | Objekterkennung und KI-Planung; Versuchs- und Messdesign; Mechanik und Sicherheit |
| **Fail-Safe, Watchdog, Plausibilität & Degradation** | **Fail-Safe:** `STOPP`/`SPERREN`, `setup()` schaltet PWM ab (`ANF-FW-05`). **Watchdog:** 500-ms-Funkstille-Timeout (`ANF-FW-07`). **Plausibilität:** Endanschläge (`ANF-FW-03`), Vorteiler-Rücklesen (`ANF-FW-10`), Schutzschicht (`ANF-SW-06`). **Degradation:** bei LLM-Ausfall plant der regelbasierte Planer nur diesen Zug, nach 3 Ablehnungen in Folge übernimmt er ganz; erst nach erneut 3 Ablehnungen in Folge geordneter Abbruch in die Ruhestellung (dagegen führt `Strg+C`/Laufzeitfehler über `SPERREN` zu kraftlosem Stopp). | Systemarchitektur; Objekterkennung und KI-Planung; Mechanik und Sicherheit |
| **Swiss Cheese Model & Restlücken** | Mehrere Barrieren (Schutzschicht, Endanschläge, 1,4-A-Begrenzung, XT60-Trennstelle, Checkliste) – samt offener Benennung verbleibender Löcher (abgezogenes USB-Kabel schaltet XIAO ab, während PCA9685 über Netzteil versorgt bleibt und voraussichtlich den letzten Puls hält; nicht gemessen, Sicherheitsprobe offen). | Mechanik und Sicherheit |
| **Human Factors & Handover (M6)** | **Slips** (Ausführungsfehler → klare Kommandos/UI), **Lapses** (Gedächtnisfehler → Einschalt-Checkliste), **Mistakes** (falsches mentales Modell → klare Zustandsmeldungen). **Handover:** explizite Übergabe vom Planer an den Menschen (Blatt 6) ohne Überforderung. | Objekterkennung und KI-Planung; Versuchs- und Messdesign; Mechanik und Sicherheit |
| **Safety-Lifecycle & Safety Case** | Das Projekt bildet einen verkleinerten Safety-Lifecycle ab, liefert aber mangels zertifizierter Hardware, Redundanz und formaler Nachweise keinen rechtlich tragfähigen *Safety Case* (zentral für „Spielzeug oder mehr?“). | Mechanik und Sicherheit; Leitfrage |
| **Safety/Security Nexus & Privacy by Design (DSGVO)** | **Security:** API-Schlüssel nur als Umgebungsvariable, Risiko von Fehl-/Prompt-Injektionen. **Privacy by Design (Art. 5 Abs. 1 DSGVO):** Bildbeschnitt auf das Arbeitsfeld (FMEA F11), keine Hände/Personen im Sichtfeld, Prüfung von Cloud-Speicher-/Trainingsbedingungen, Löschkonzept für `data/llm_logs/`, lokale Verarbeitung für M6 bevorzugen. | Objekterkennung und KI-Planung; Erklärbarkeit der KI; Mechanik und Sicherheit |
