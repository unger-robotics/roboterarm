# Checkliste: Akademische Redlichkeit & Datenschutz beim KI-Einsatz
#roboterarm #rc-servo #ki-redlichkeit #datenschutz #dsgvo
Stand: 2026-12-14 (Version 5)  
Hinweis zur Urheberschaft: Erstellt mit KI-Unterstützung (Gemini), von Jan Unger gepromptet – als Prüf-Checkliste vor Durchführung von Schritt 3/4 und vor Abgabe von MS5.

---

## 1. Transparenz und Kennzeichnung (Schutz vor AIgiarism)

* [ ] **Eigenständiger Fließtext:** Kein Satz im finalen IMRAD-Bericht wurde ungeprüft aus einem KI-Output übernommen. KI wurde höchstens als Sparringspartner, für begründete Änderungsvorschläge oder zur Fehlersuche genutzt.
* [ ] **Offene Kennzeichnung von Einzelartefakten:** Alle KI-unterstützten Bestandteile des Projekts sind im Text, in Bildunterschriften oder im Anhang transparent benannt:
  * SVG-Schalt- und Funktionspläne (Blätter 1–7, Schriftfelder nennen bereits KI-Ersteller)
  * Diagramm-Skripte (z. B. `templates/din_plot_template.py`) und Mess-/Auswerteskripte
  * Firmware-, Treiber-, Vision- oder Planer-Code (inkl. Kennzeichnung der eigenen Anteile)
  * KI-Planer/Erkennung im laufenden Betrieb (`ai/llm_planner.py`, Schritt 3/4)
* [ ] **Vorgefertigtes HSBI-Formular:** Am Ende der Abgabe liegt das offizielle PDF-Formular der Hochschule Bielefeld (HSBI) zur Eigenständigkeitserklärung bei (handschriftlich mit Ort, Datum und Unterschrift). Darin sind alle Verwendungszwecke von KI ehrlich und vollständig angegeben (z. B. Programmier- und Skript-Unterstützung, Literaturrecherche, Fehlersuche, begründete Korrekturvorschläge, LLM im Versuchsbetrieb).
* [ ] **Quellen-Ehrlichkeit:** Jede im Abschnitt *Quellen* aufgeführte Quelle wurde tatsächlich selbst geöffnet und gelesen; ungesichtete Quellen wurden aus Text und `references.bib` entfernt.

---

## 2. Qualitätssicherung gegen Halluzinationen, AI Slop und Sycophancy

* [ ] **Primärquellen-Check für alle Literaturangaben:** Autoren, Titel, Erscheinungsjahr, Version/Heftnummer, Seitenzahlen, DOI und tatsächliches Zugriffsdatum (`urldate`) direkt im heruntergeladenen PDF geprüft (nicht der KI blind geglaubt).
* [ ] **Zahlen-, Formel- und Code-Check:** Alle Messwerte gegen die Rohdaten-CSV unter `data/` und Dokument 21 abgeglichen; alle Formeln (z. B. PCA9685-Vorteiler, Hebelarm-Drehmoment, ISO-9283-Kennwerte) händisch nachgerechnet; alle Matplotlib-Diagramme auf korrekte Achsenskalierung, Einheiten (`in mm`, nicht `[mm]`) und Fehlerbalken-Definition geprüft.
* [ ] **Präteritum-Check:** Im finalen Bericht stehen ausschließlich wirklich durchgeführte Messungen und Beobachtungen im Präteritum; kein geplanter Versuch wurde versehentlich als durchgeführt beschrieben.
* [ ] **Prüfung gegen Sycophancy & Confirmation Bias:** Die KI wurde beim Gegenlesen ausdrücklich gebeten, Schwachstellen, logische Brüche und Gegenargumente offenzulegen („den Entwurf zu verreißen“), statt ihn zu bestätigen. Das Fazit zur Leitfrage „Spielzeug oder mehr?“ stützt sich auf gemessene Zahlen inklusive Fehlschlägen aus `data/llm_logs/`.
* [ ] **Prüfung gegen AI Slop & Cargo Cult Science:** Keine aufgeblähten Werbeformulierungen und keine Fachbegriffe (z. B. 5C, SOTIF, STPA), die nicht konkret auf eigene Messungen oder Systemeigenschaften angewendet werden.

---

## 3. Datenschutz und Urheberrecht – zwei getrennte Ebenen

### Ebene A: KI im Entwicklungs-, Auswertungs- und Schreibprozess
* [ ] **Urheberrecht beachten:** Keine kostenpflichtigen, urheberrechtlich geschützten Fachbücher, DIN-/ISO-Volltexte oder fremden Materialien ohne entsprechende Berechtigung in externe Cloud-KI-Dienste hochladen.
* [ ] **Keine personenbezogenen Daten Dritter in Prompts:** Keine Namen, E-Mail-Adressen, Video-/Fotoaufnahmen oder unveränderte Protokolle der Testperson aus dem Bedientest (M6) an externe KI-Dienste senden.
* [ ] **Keine Geheimnisse / Pfade leaken:** Keine API-Schlüssel, Zugangsdaten oder lokale Systempfade mit Klarnamen in Prompts oder veröffentlichten Anhängen einfügen.

### Ebene B: KI im laufenden Roboterbetrieb (Schritt 3 & 4 – lokal vs. Cloud)
* [ ] **Grundsatzentscheidung dokumentiert:** Transparent abgewogen, ob ein lokales Modell (Edge/On-Device auf dem Mac – volle Datenkontrolle, keine Übermittlung nach außen) oder ein Cloud-LLM verwendet wird.
* [ ] **Falls Cloud-LLM genutzt wird – Pflichtprüfpunkte nach Art. 5 Abs. 1 DSGVO:**
  * **Datenminimierung (FMEA F11):** Bildbeschnitt strikt auf das Arbeitsfeld vor der Übertragung.
  * **Restrisiken am Bildrand ausschließen:** Organisatorische Regel im Betrieb, dass während der Bildaufnahme keine Hände, Arme, Namensschilder, Gesichter oder Unterlagen in das Kamerasichtfeld ragen; keine personenbezogenen Texte in freie Benutzeranweisungen eingeben.
  * **API-Vertragsbedingungen prüfen und dokumentieren:** Standort/Drittlandtransfer des Anbieters, Speicherdauer (Retention) und Deaktivierung der Nutzung von API-Eingaben für Modelltraining (Opt-out / Zero Data Retention).
  * **API-Schlüssel-Sicherheit:** Schlüssel ausschließlich als Umgebungsvariable führen, niemals im Git-Repository oder in Logdateien speichern.
* [ ] **Bedientest mit dritter Person (M6):** Entweder ausschließlich lokal ohne Cloud-Bildübertragung durchführen oder vorab eine kurze, dokumentierte Einwilligung einholen und sicherstellen, dass keinerlei Aufnahmen der Testperson in eine Cloud gelangen.
* [ ] **Lokale Protokolle (`data/llm_logs/`) und Anhang D:** Festlegen, wie lange lokale Entscheidungslogs mit Bildern aufbewahrt und wann sie nach Abschluss der Bewertung gelöscht werden (Speicherbegrenzung). Vor Abdruck in Anhang D prüfen, dass Beispiel-JSONs und Beispielbilder keine API-Header, lokalen Benutzerpfade oder personenbezogenen Merkmale enthalten.
