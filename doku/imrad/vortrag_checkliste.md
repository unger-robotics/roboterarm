# Checkliste: Vortrag & Live-Sortierlauf (MS5)
#roboterarm #rc-servo #vortrag #ms5 #cps
Stand: 2026-12-14 (Version 5)  
Hinweis zur Urheberschaft: Erstellt mit KI-Unterstützung (Gemini), von Jan Unger gepromptet – abgeglichen mit `Vortragsgestaltung.docx`, `Diagramme.docx`, `KI_im_wissenschaftlichen_Arbeiten.docx` und den CPS-Unterlagen.

## 1. Format und Dramaturgie

* **Format-Mix nutzen:** Klassischer wissenschaftlicher Kurzbericht kombiniert mit **Show & Tell** (Live-Sortierlauf direkt am realen Roboterarm + getestetes Reserve-Video für den Notfall).
* **Klare Dreiteilung:**
  1. **Einleitung:** Publikum abholen, Leitfrage („Spielzeug oder mehr?“) und Anwendungsfall (Halmakegel sortieren als kleines CPS mit *Echtzeit ohne Undo*) sofort sichtbar machen.
  2. **Hauptteil:** Logische Progression ohne Gedankensprünge: Architektur & Aufgabenteilung (Blatt 7, Request-Response, FSM auf XIAO) → Messmethodik & zentrale Messwerte (M1–M5 inkl. Worst-Case-Latenz und OpenCV vs. LLM) → **Show & Tell** (Live-Sortierlauf oder Reserve-Video) → Erklärbarkeit der KI & Sicherheit an einem echten Log-Beispiel (inkl. abgelehntem Zug der Schutzschicht und Degradation auf den regelbasierten Planer).
  3. **Schluss:** Kernaussagen zusammenfassen, Leitfrage zahlenbasiert und ehrlich beantworten (inkl. Abgrenzung zum industriellen *Safety Case* sowie kurzem Hinweis auf eigene KI-Nutzung und Grenzen), Ausblick auf Stufe 1 (SO(101)-Follower) geben und Diskussion eröffnen.
* **Timing:** Faustregel **ca. 1 Minute Redezeit pro Folie**. Braucht eine Folie mehrere Minuten, ist sie zu komplex und muss aufgeteilt werden. Bei mehr als ca. 10 Minuten Vortragsdauer zu Beginn eine Gliederung zeigen und im Verlauf Orientierung geben (z. B. Zwischentitel oder schmale Gliederungsübersicht am Folienrand).

## 2. Foliengestaltung (statt „PowerPoint-Textwüsten“)

* **Weniger ist mehr:** Folien sind visuelle Unterstützung, kein Ableseskript. Orientierung an der **6×6-Regel** (maximal ca. sechs Zeilen mit je etwa sechs Wörtern).
* **Lesbarkeit:** Mindestens **24 pt** für Fließtext, klare **serifenlose** Schriftart, starker Kontrast (dunkler Text auf hellem Grund für helle Seminarräume).
* **Farben & Diagramme:** Sparsames, konsistentes Farbschema, **tauglich für Rot-Grün-Schwäche** (zusätzlich Symbole/Linienstile nutzen). Einheiten in Anlehnung an DIN 461 (**`in mm`**, nicht `[mm]`), Fehlerbalken-Art benennen. Komplexe Schaubilder (z. B. Signalweg Blatt 4 oder Zustandsautomat Blatt 5) schrittweise erläutern, statt die Folie mit allem auf einmal zu überfrachten.
* **Kein Zierrat:** Keine ablenkenden Animationen und keine unnötigen Cliparts.

## 3. Die „wichtigen Kleinigkeiten“ (prüfen vor der Generalprobe)

* **Quellen direkt auf der Folie:** Autor*innen, Jahr und Kurztitel klein direkt auf die jeweilige Folie setzen – niemals kryptische Nummern wie `[12]`. Nur selbst gelesene Quellen nennen!
* **KI-Transparenz auf Folien:** Falls KI-generierte Grafiken oder Pläne gezeigt werden, kurz und sachlich kennzeichnen (wie bereits im Schriftfeld der SVG-Pläne).
* **Foliennummern:** Jede Folie nummerieren, damit das Publikum bei Rückfragen gezielt auf Folien verweisen kann.
* **Vortragstitel am Rand:** Falls parallel mehrere Vorträge stattfinden, Kurztitel klein in die Fuß- oder Randzeile setzen.
* **Rhetorik & Abschluss:** Füllwörter („Genau!“, „Äh“) abtrainieren und den Vortrag **nicht** mit „Das war’s!“ beenden, sondern mit einem pointierten Schlusssatz.

## 4. Erwartbare CPS- & Redlichkeits-Fragen für das Kolloquium

* **Warum Schutzschicht + Fallback auf regelbasierten Planer?** *STPA* (*Unsafe Control Actions*) + gestufte *Degradation* statt binärem Ausfall; ein LLM ist probabilistisch und nicht erschöpfend testbar.
* **Warum Lichtszenarien L1–L3?** Prüfung gegen *Distribution Shift* und *SOTIF* (Fehlverhalten bei technisch fehlerfreier Kamera und Software).
* **Warum 99. Perzentil & Maximum in M4?** Echtzeit-Betrachtung richtet sich nach dem *Worst Case*, nicht nach dem Mittelwert.
* **Unterschied zwischen `--dry-run` und echtem SIL?** `--dry-run` plant, prüft und protokolliert, schickt aber keinen Fahrbefehl an den Arm, egal mit welchem Treiber. `--driver mock_4dof` nutzt den echten Treiber mit simuliertem Transport (Nachbildung der Firmware); ein Physikmodell der Mechanik fehlt beiden.
* **Welche Sicherheitslücke bleibt bewusst offen?** *Swiss Cheese Model*: Abgezogenes USB-Kabel schaltet den XIAO ab, während der PCA9685 über das Netzteil versorgt bleibt und voraussichtlich den letzten Puls hält (nicht gemessen, Sicherheitsprobe offen) – daher allpolige Trennstelle `-X1` (XT60) und Einschalt-Checkliste (gegen *Lapses*).
* **Datenschutz bei Cloud-LLM?** *Privacy by Design* (Art. 5 Abs. 1 DSGVO): Bildbeschnitt auf das Arbeitsfeld (FMEA F11), keine Hände/Personen im Sichtfeld, geprüfte API-Speicher-/Trainingsbedingungen und lokale Verarbeitung bzw. Einwilligung bei M6.
* **Wie wurde KI im Projekt genutzt und überprüft?** Klare Trennung zwischen KI im Betrieb (`ai/llm_planner.py`, erklärt an echten Logs inkl. Ablehnungen) und KI als Werkzeug bei Entwicklung/Dokumentation (alle Quellen, Formeln, Code und Messwerte eigenständig verifiziert).

## 5. Vorbereitung und Probe

1. Zuerst Kernbotschaft und Gliederung auf Papier/Text entwerfen, erst dann Folien bauen.
2. Live-Demo mit der Einschalt-Checkliste (Dokument 20, Abschn. 4.4) vorab am Vortragsort prüfen; Reserve-Video getestet bereithalten.
3. Mindestens zwei vollständige Durchläufe mit Stoppuhr proben – idealerweise vor kritischen Zuhörenden.
