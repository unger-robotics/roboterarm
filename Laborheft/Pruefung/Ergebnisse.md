# Prüfbericht · RC-Servo-Roboterarm · Ausgabe 3

**Wie stimmen Heft, Grafiken, Notebook und Projektstand überein?** Stand 21.12.2026. Abgleich mit der Eingangsprüfung (`Quellen/PRUEFUNG.md`), dem Aufgabenblatt (`Quellen/RC-Servo-Roboterarm.pdf`; beide nur in der lokalen Fassung), der bisherigen LaTeX-Fassung und dem [GitHub-Stand 4ecfa8c](https://github.com/unger-robotics/roboterarm/tree/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf). Die Eingangsprüfung bezieht sich auf die frühere PDF. Ihre Aussagen zum 24-mA-Wert und zur fehlenden TEX-Datei sind bereits seit der ersten [LaTeX-Übertragung](LaTeX-Ausgabe2.md) überholt.

## Befunde und Entscheidungen

| Bereich der Eingangsprüfung | Umsetzung | Grenze des Nachweises |
|---|---|---|
| Rahmen und Aufbau | Blatt 1, 15, 16, 20 und Projektleitfaden ergänzen Leitfrage, Auswahl, Arbeitsform, Materialkosten und Bewertung. | Die Einzelarbeit ersetzt keine unabhängige Betreuung oder Erprobung der beiden anderen Bausätze. |
| Hardware, krit-02 und krit-03 | Startbewegung, Energieabschaltung, USB, P2/P4, Pull-ups, Positionsregelung, Startposition und Pulsbeispiel stehen am jeweiligen Versuch. | Keine Endanschläge neu vermessen. Ein Umbau erfordert einen neuen Abgleich. Bei aktiven Antrieben keine Last von Hand einhängen. |
| Messung | M1.2 bleibt bei 14 / 14 / 14 mA. Blatt 3 trennt rechnerische Präzision und angenommene Fehlergrenzen. M2 verwendet drei Stufenmittel samt Nullstufe. M3 nutzt Messdaten aus AK-01. M4 trennt Rampenende und Bildzeit. | Die Halteprobe mit Massen liefert eine beobachtete Last. Sie ermittelt keine Grenzlast. M2 und M4 sind Vorversuche. |
| Koordinaten | Blatt 9, 21–24, Tafel 05 und Notebook unterscheiden Rohpixel und optionale Entzerrung, alte und aktuelle Feldlage, Kameralot, Drehachse und Punkthöhe. | Nur die markierte Negativprobe in Testdaten enthält das ältere Feld. Eine passende JSON allein belegt keine gültige Aufstellung. |
| Erkennung | 105 Bildpaare, acht mögliche Antworten, CLAHE, Öffnen und Schließen, getrennte Lichtlagen, lokale Stapelverarbeitung, exakter McNemar-Test, gesonderter Mehrfachversuch. | Referenzbilder für die 105 Aufnahmen fehlen noch. Der Mehrfachversuch bleibt eine getrennte manuelle Messung. |
| Ablauf und krit-01 | Blatt 12 trennt volle Zone und abgeschlossenen Zyklus. Log-ID und Schritt je Versuch. Blatt 19 und 24, Tafel 06 und Kapitel 7 unterscheiden tatsächlichen Entscheider, Fehlerflag und Steuerzustände. | Nur der Regelplaner mit Mock ist durch das mitgelieferte Log belegt. Ein lokaler Modelllauf steht aus. |
| Bestehende Arbeitsmappe | Unverändert als historische Rechenhilfe erhalten. Für M5 und M6 sind Bildvergleich.csv und Sortierlaeufe.csv mit den neuen Auswertungen maßgeblich. | Die alte 7 × 7-Matrix enthält kein „Unklar“. „Voll?“ in H bedeutet Zyklus abgeschlossen. Die Trefferzählung in K verlangt auch aufrechten Stand. |

Die Befunde wurden nach ihrer Bedeutung für die Laborunterlagen bearbeitet. Das ist keine Abnahme aller Anforderungen aus Dokument 17 oder des gesamten Prüfprogramms aus Dokument 20. Quellcode, Grafiken und Text der Neufassung entstanden mit KI-Unterstützung.

## Tatsächlich ausgeführte Prüfungen

- Das XeLaTeX-Projekt ergab 24 Seiten, 24 Lesezeichen und 35 interne Verweise auf Blatt 1. Keine fehlenden Textzeichen oder übervollen Satzboxen im letzten LaTeX-Protokoll. Die Seiten 14 und 22 wurden als Einzel-PDFs ausgegeben und mit den Seiten des Hefts verglichen. Beide Kontrollstrecken ergeben digital auf 0,01 mm gerundet 100,00 mm.
- Die sechs SVGs haben je ein 1920 × 1080 großes Koordinatensystem, bearbeitbare Text- und Vektorelemente, eindeutige IDs und keine eingebetteten Rastergrafiken. Alle sechs wurden mit Inkscape gerendert und betrachtet.
- Das Notebook umfasst 36 Zellen. Alle 21 Codezellen wurden in Reihenfolge in IPython ausgeführt und das Notebookformat mit nbformat validiert. Ein eigenständiger Jupyter-Server und die Browserdarstellung konnten in dieser Umgebung wegen gesperrter lokaler Socket-Verbindungen nicht geprüft werden. Der Test verwendete Python 3.12.16, NumPy 2.3.5 und OpenCV 5.1.0.
- Geprüft wurden skalierte Klickkoordinaten, Wechsel auf Blau, unbestätigter Platz, falsche Höhe, verschobener Kontrollpunkt, falsches Markenlayout, CSV/JSON-Export und Rückrechnung über Kameraplan.py. Die Kamera wurde durch eine Testquelle und einen simulierten Fehler ersetzt. Keine Aufnahme mit der realen C270.
- Die beiden Referenzreihen ergeben radial +4,34 mm bei s = 0,40 mm und tangential rund −0,67 mm bei s = 0,64 mm. Beim Umschalten zwischen den Kameramodellen auf Blatt 9 und 23 wurden die getrennten Zahlenbeispiele beibehalten.
- Der Modellvergleich wurde mit zwei synthetischen Testbildern im OpenCV-Zweig, simulierten Modellantworten und einem künstlichen Satz von 105 Bildpaaren geprüft. Dieser Satz hatte sechs einseitige Abweichungen und ergab p = 0,03125. Die Zahlen dienen nur dem Funktionstest. Der echte Ollama-Dienst wurde nicht aufgerufen.
- Das mitgelieferte Protokoll enthält zwei erfolgreiche simulierte Umsetzungen mit je neun Einträgen in fsm_trace sowie finish_task in Schritt 3. Es enthält keine gemessenen realen Greif- oder Ablageerfolge.

### Leerfeldtest an der neu erzeugten Druckvorlage

| Gerastertes Blatt 22 | ArUco-IDs | Ohne Maske | Mit lokaler Markenmaske |
|---|---|---|---|
| 1095 × 774 px | 0, 1, 2, 3 | 4 schwarz | 0 |
| 1754 × 1241 px | 0, 1, 2, 3 | 1 blau | 1 blau |

Die zweite Meldung liegt an der Grundlinie um Pixel (876 | 1122). Unterschiedliche Pixelgrößen können das Ergebnis der Flächenfilter verändern. Dieser Vergleich ist kein Nachweis der realen Erkennungsleistung. Bei einem Fehlalarm im tatsächlich verwendeten Leerfeld bleibt der Sortierlauf gesperrt. Weder der GitHub-Detektor noch die Firmware wurden im Repository geändert.

## Reproduzieren und weiterprüfen

Der Schnelltest `python Pruefung/selbsttest.py` führt acht lokale Tests durch. Das Notebook anschließend vollständig ausführen. Für die optische Kontrolle der echten Kamera gelten das gedruckte Kontrollmaß, H, C, B, K1 bis K5, ein Leerbild und der Gegenversuch mit schwarzem Kegel. Modellbeitrag, Hardwarelauf und Sortierquote sind eigenständige offene Nachweise.

## Quellen zum Nachprüfen

- [GitHub-Konfiguration](https://github.com/unger-robotics/roboterarm/blob/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/config/waveshare_4dof.yaml), [Firmware](https://github.com/unger-robotics/roboterarm/blob/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/firmware/README.md), [Entscheidungslogik](https://github.com/unger-robotics/roboterarm/blob/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/ai/llm_planner.py) und [Versuchsprogramme](https://github.com/unger-robotics/roboterarm/tree/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/experiments).
- [Dokumente 17, 20 und 21](https://github.com/unger-robotics/roboterarm/tree/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/doku/docs), [Stückliste](https://github.com/unger-robotics/roboterarm/blob/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/doku/hardware/rc-servo-stueckliste.md) und [Messdaten](../Messdaten/README.md).
- [Waveshare, Servo Driver HAT User Manual](https://files.waveshare.com/upload/1/1b/Servo_Driver_HAT_User_Manual_EN.pdf) und [Ollama, Vision](https://docs.ollama.com/capabilities/vision).
