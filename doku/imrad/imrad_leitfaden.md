# Leitfaden: IMRAD-Bericht, wissenschaftliches Arbeiten & CPS-Begriffe
#roboterarm #rc-servo #imrad #leitfaden #cps
Stand: 2026-12-14 (Version 5)  
Hinweis zur Urheberschaft: Erstellt mit KI-Unterstützung (Gemini), von Jan Unger gepromptet – verdichtet die Regeln aus den Kurs-Skripten zum wissenschaftlichen Arbeiten und den CPS-Unterlagen.

## 1. Was ist ein IMRAD-Bericht?

**IMRAD** (*Introduction, Methods, Results and Discussion*) ist das internationale Grundgerüst empirischer und ingenieurwissenschaftlicher Arbeiten. Eingerahmt werden die vier Hauptkapitel von einer **Kurzfassung (Abstract)** (typischerweise ein Absatz), dem Abschnitt **Literatur** (im Deutschen ohne „-verzeichnis“; im Repo heißt er nach Projektregel „Quellen“), optionalen **Anhängen** (z. B. Schaltpläne, Code, Rohdaten) sowie der **Eigenständigkeitserklärung** am Ende.

Entscheidend ist, **Fakten** (gemessene Daten in *Ergebnisse*) und **Interpretation** (begründete Bewertung und Einordnung in *Diskussion*) zu trennen.

| Abschnitt | Leitfrage | Konkreter Inhalt für den RC-Servo-Roboterarm (Stufe 0) |
| :--- | :--- | :--- |
| **Kurzfassung** *(1 Absatz)* | Worum geht es, wie wurde gemessen, was kam heraus? | Leitfrage, kurzer Abriss des CPS-Aufbaus (`stufe0-ms1`), zentrale Kennwerte aus M1–M6, ergebnisgestütztes Gesamturteil. |
| **1. Einleitung** | Warum das Projekt, welche Frage und welche Hypothesen? | Motivation und Leitfrage („Spielzeug oder mehr?“, ANF-AUF-06), knappe CPS-Einordnung, vorab formulierte Hypothesen, Abgrenzung zu Stufe 1 (SO(101)). |
| **2. Material und Methoden** | Wie wurde gebaut, programmiert und gemessen (reproduzierbar)? | Eingefrorener Stand (`stufe0-ms1`), Kit-Auswahl (ANF-AUF-01), Hardware/Versorgung (Blatt 1–3), Architektur & Schnittstellenvertrag (Blatt 4, 5, 7), zweistufige Kinematik, FSM + LLM-Agent + Degradation/Schutzschicht (Blatt 6), Versuchs- und Messdesign für M1–M6 und Sicherheitsproben. |
| **3. Ergebnisse** | Was genau wurde gemessen? *(Nur Fakten, keine Wertung!)* | Kennwerte, Messunsicherheiten und Diagramme in Anlehnung an DIN 461 zu M1–M4 (inkl. Worst-Case-Perzentilen in M4), Konfusionsmatrizen und Ablation zu M5, Ergebnisse von AK-01, AK-04, Sicherheitsproben und Bilanz/Bedientest M6. |
| **4. Diskussion** | Was bedeuten die Zahlen und welche Grenzen gelten? | KI-Erklärbarkeit (ANF-AUF-05), Feature-Engineering vs. Bitter Lesson & Basisraten-Problem, Privacy by Design & Zielkonflikt Logging vs. Datenschutz, Safety-Analyse (Fault/Failure/Disturbance, SOTIF, STPA, Swiss Cheese Model, Human Factors & Handover), Empirie-Gütekriterien & Bias-Reflexion, ergebnisoffene Antwort auf die Leitfrage gegen Industriebenchmarks/Safety Case (ANF-AUF-06), Limitationen und Ausblick auf Stufe 1. |
| **Literatur & Anhang** | Worauf stützt sich der Text? | Einheitliches Verzeichnis (nur selbst gelesene Quellen!), Anhänge mit Schaltplänen, Rohdaten-Verweisen, Stückliste, Log-Auszügen und Traceability-Tabelle; danach offizielle HSBI-Eigenständigkeitserklärung. |

---

## 2. Formale Gestaltung, Typografie und Schreibprozess

* **Überschriftenhierarchie:** Zwei bis drei Ebenen nutzen, einsprachige deutsche Überschriften wählen [KI-Ergänzung], keine manuellen Ziffern bei aktiviertem `--number-sections` setzen (`make` im Repo nummeriert nicht, Verweise deshalb über die Überschrift) und niemals ein alleinstehendes Unterkapitel anlegen (auf `2.1` muss mindestens `2.2` folgen).
* **Fließtext und Absatzlänge:** Im Haupttext zusammenhängenden Fließtext statt Spiegelstrich-Listen schreiben. Ein Absatz umfasst typischerweise mindestens drei bis vier Sätze (Richtwert fünf bis acht Zeilen) für einen geschlossenen Gedankenschritt.
* **Blocksatz und Auszeichnungen:** Blocksatz verlangt zwingend aktivierte automatische Silbentrennung (`lang: de-DE` in Pandoc/LaTeX); sonst linksbündigen Flattersatz wählen. Kursiv für Betonungen, Fett sparsam für Kernbegriffe, **keine Unterstreichungen**. Abkürzungen beim ersten Auftreten ausschreiben [KI-Ergänzung]. Durchgängig Formatvorlagen nutzen.
* **Tabellen und Abbildungen:** Tabellenüberschriften gehören **über** die Tabelle (in Pandoc über `Table: ...`), Bildunterschriften **unter** die Abbildung. Jede Abbildung und jede Tabelle muss vorab im Fließtext referenziert werden. [KI-Ergänzung]
* **Schreibreihenfolge (iterativ, nicht linear):** Nicht mit der Einleitung beginnen, sondern mit *Material und Methoden*; Einleitung und Diskussion entstehen, wenn die mittleren Kapitel stehen. Für diesen Bericht: zuerst Diagramme/Tabellen fertigstellen → *Material und Methoden* → *Ergebnisse* → *Diskussion* → *Einleitung* → *Kurzfassung* (ein Absatz) [KI-Ergänzung]. Danach drei getrennte Überarbeitungsdurchgänge: (1) Argumentation und Logik, (2) sprachliche Klarheit, (3) Rechtschreibung, Zeichensetzung und Formalia.
* **Zeitformen:** Präsens für Systemarchitektur, dauerhafte Eigenschaften und Verweise auf Abbildungen; Präteritum ausschließlich für **tatsächlich bereits durchgeführte** Versuche und Messungen. [KI-Ergänzung]

---

## 3. Zitieren und Quellenkritik

* **Gelesen-Regel:** Nur Quellen zitieren, die tatsächlich selbst geöffnet und gelesen wurden – sonst drohen im Kolloquium unangenehme Rückfragen. Zugriffsdaten (`urldate`) erst nach eigener Sichtung eintragen.
* **Keine ISBN/ISSN im Literaturverzeichnis:** ISBN und ISSN sind keine Qualitätsmerkmale und gehören nicht ins Literaturverzeichnis. **DOIs** hingegen sollen angegeben werden, sobald verfügbar.
* **URLs, Programme, Gesetze und Vorlesungsskripte:** Links von Tracking-Anhängseln (`?utm_source=...`, `?fbclid=...`, `#:~:text=...`) säubern. Programme und allgemeine Hersteller-Webseiten gehören in Fußnoten statt ins Literaturverzeichnis. Gesetze und EU-Verordnungen (wie Art. 5 Abs. 1 DSGVO, Verordnung (EU) 2023/988 [ProdSVO] oder Verordnung (EU) 2023/1230 [Maschinenverordnung]) werden präzise im Text genannt und nicht im Literaturverzeichnis aufgeführt; Normen dagegen gehören ins Literaturverzeichnis (sofern selbst gelesen; sonst die gelesene Sekundärquelle zitieren und „in Anlehnung an DIN …“ formulieren). Interne Vorlesungsskripte dienen als Begriffsrahmen, nicht als Ersatz für Primär- und Standardliteratur [KI-Ergänzung].
* **Direkte vs. indirekte Zitate:** In MINT-Fächern sind wörtliche Zitate selten; stattdessen sinngemäß paraphrasieren (im Deutschen bei fremden Positionen ggf. mit Konjunktiv zur Distanzierung) und immer belegen.
* **Quellenkategorien & Peer Review:** Primär-, Sekundär- und Tertiärliteratur unterscheiden. **Preprints (z. B. arXiv)** sind *nicht* peer-reviewt; Herstellerangaben können kommerzielle Interessen widerspiegeln und müssen empirisch geprüft werden.

---

## 4. Diagramme in Anlehnung an DIN 461, DIN 1313 und Tufte

* **Keine eckigen Klammern für Einheiten:** Niemals `Kraft [N]` oder `Hebelarm [mm]` schreiben, sondern **`Kraft in N`** bzw. **`Hebelarm in mm`** (alternativ `Hebelarm / mm`, aber bei Intervallskalen wie `°C` immer `in °C`).
* **Fehlerbalken explizit benennen:** In jeder Bildunterschrift oder Legende klar angeben, ob Fehlerbalken den **Größtfehler**, die **Standardabweichung** oder den **Standardfehler** zeigen.
* **Verbindungslinien prüfen:** Messpunkte nur verbinden, wenn Zwischenwerte physikalisch sinnvoll sind; sonst reine Streudiagramme oder explizite Regressionskurven nutzen.
* **Ehrlichkeit & Klarheit:** Keine abgeschnittenen Säulendiagramm-Achsen, keine 3D- oder Tortendiagramme, möglichst viel Information je Strich (*Data-to-Ink-Ratio* nach Tufte). Statt zweier y-Achsen lieber zwei Diagramme untereinander mit gemeinsamer x-Achse setzen.
* **Barrierefreiheit & Konsistenz:** Gedämpfte, bei Rot-Grün-Schwäche unterscheidbare Farben plus unterschiedliche Linienstile/Symbole. Einheitliche Schriftart (wie im Fließtext), Schriftgröße, Strichstärken und Skalierungen; Einbindung als Vektorgrafik (**PDF**, **SVG** oder **TikZ**).

---

## 5. Empirie-Gütekriterien, Denkfehler und CPS-Präzision

* **Drei empirische Methoden:** Von den fünf Arten empirischer Untersuchung im Kurs (Experimente, Simulationen, Prototypen, Umfragen, Beobachtungen von Testpersonen) nutzt das Projekt drei: Prototyp (4-DOF-Arm), kontrollierte Experimente (M1–M5, Sicherheitsproben) und Beobachtung einer Testperson (Bedientest M6).
* **Vier Gütekriterien:** Objektivität, Validität (z. B. theoretische Abtastgrenze der C270-Bildrate sowie Bewegungsunschärfe/Rolling-Shutter bei M2), Reliabilität (M2/M3 – hohe Reliabilität allein sichert keine Validität bei systematischem Offset) und Generalisierbarkeit (Lichtbedingungen, Stichprobengröße $n = 1$ in M6).
* **Denkfehler vermeiden:** Kein *HARKing*/*p-Hacking* (Hypothesen und `stufe0-ms1` vorab festlegen); statistische Signifikanz vs. praktische Relevanz (M5-Ablation); kein *Cherry Picking*/*Survivorship Bias* (auch Fehlschläge und abgelehnte Züge zeigen); **Auslöser vs. Ursache** trennen; **Absence of Evidence ≠ Evidence of Absence** (drei bestandene Sicherheitsproben ersetzen keinen Safety Case); **Basisraten-Problem** bei Precision/Recall in M5 beachten; kein *Cargo Cult Science* (nur Begriffe nutzen, die analytisch tragen).

---

## 6. Akademische Redlichkeit & Datenschutz beim Einsatz von KI

* **Transparenz und Kennzeichnung:** KI-generierte oder KI-unterstützte Texte, Grafiken, Diagramm-Skripte und Programmcode offen kennzeichnen – nicht nur pauschal am Ende, sondern nachvollziehbar am jeweiligen Artefakt (Projektregel; das Formular verlangt derzeit nur grob die Verwendungszwecke). Für die Abgabe das **vorgefertigte PDF-Formular der HSBI** verwenden und dort die Verwendungszwecke von KI ehrlich angeben.
* **Qualitätssicherung:** Gegen Halluzinationen, *AI Slop* und *Sycophancy* jede KI-Angabe (Quellen, Zahlen, Formeln, Diagramm-Skalierungen) selbst an der Primärquelle prüfen. Statt fertige Textblöcke generieren zu lassen, gezielt um begründete Änderungsvorschläge und kritische Prüfung („Verreißen“) bitten.
* **Datenschutz auf zwei Ebenen:** Sowohl beim **Entwickeln/Schreiben** (keine geschützten Volltexte oder personenbezogenen Daten Dritter in Cloud-KI) als auch im **Roboterbetrieb** (Schritt 3/4: *Privacy by Design* nach Art. 5 Abs. 1 DSGVO, Bildbeschnitt FMEA F11, keine Hände/Personen im Sichtfeld, Prüfung von API-Retention/Trainings-Opt-out, lokale Verarbeitung bei M6, Löschkonzept für `data/llm_logs/`). Vollständige Prüf-Checkliste siehe `ki_redlichkeit_datenschutz.md`.
