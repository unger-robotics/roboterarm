# RC-Servo-Roboterarm – IMRAD-Berichts- und Vortragspaket (v5, Stufe 0)

Stand: 2026-12-14  
Projekt: 2627ws Projekt 2 – RC-Servo-Roboterarm (Stufe 0, Git-Tag `stufe0-ms1`)  
Hinweis zur Urheberschaft: Dieses Vorlagen- und Checklistenpaket wurde mit KI-Unterstützung (Gemini) erstellt, von Jan Unger gepromptet und in v5 auf akademische Redlichkeit, Quellenprüfung und Datenschutz durchgesehen. Alle Inhalte sind Arbeitsvorlagen: Vor einer Abgabe selbst prüfen, an den Primärquellen nachweisen und im Bericht in eigenen Worten ausformulieren.

## Änderungen in Version 5 (Audit auf akademische Redlichkeit & Datenschutz)

1. **Kein ungekennzeichneter KI-Fließtext (Schutz vor AIgiarism):** `bericht_imrad.md` ist eine Arbeitsvorlage mit Gliederung, Leitfragen, Tabellen-/Abbildungsgerüsten und belegten Projektdaten (`stufe0-ms1`). Sie enthält keinen vorformulierten KI-Fließtext, der versehentlich als eigene Schreibleistung abgegeben werden könnte.
2. **KI-Herkunftshinweis in allen Dateien:** Jede Datei im Ordner nennt die KI-Unterstützung, wie `rc-servo-plaene` und `rc-servo-roadmap`.
3. **Bereinigte Quellen & Schutz vor ungelesenen Zitaten:** Vier Detailfehler in `references.bib` und `quellenverzeichnis.md` korrigiert (`@lynch2017modern`, `@firoozi2023foundation`, `@zimmermann2023sicherheit`, `@liu2024moka`). Fingierte Zugriffsdaten (`urldate`) wurden entfernt und als auszufüllende Kommentare hinterlegt; noch ungelesene Quellen stehen in `bericht_imrad.md` nicht aktiv im Literaturverzeichnis, sondern als Prüfvermerk `` `[QUELLE PRÜFEN & LESEN: @key]` ``.
4. **Keine vorweggenommenen Ergebnisse oder Urteile:** Offene Messreihen (M1–M6, AK-04, Sicherheitsproben) sind klar als `[GEPLANT]` markiert statt im Präteritum vorweggenommen; der Abschnitt „Antwort auf die Leitfrage“ bleibt ergebnisoffen und nimmt kein gefälliges Urteil vorweg.
5. **Weniger CPS-Begriffe & vollständiger Datenschutz:** Ein Architekturmodell statt mehrerer übereinander (Schutz vor *Cargo Cult Science* / *AI Slop*); neue Datei `ki_redlichkeit_datenschutz.md` trennt KI im Entwicklungs-/Schreibprozess von KI im Roboterbetrieb und ergänzt DSGVO-Prüfpunkte für Cloud-APIs, Bedientest M6, `data/llm_logs/` und Anhang D.
6. **Online-Prüfung der Quellen (14.12.2026):** Alle Einträge in `references.bib` über Crossref, arXiv-API und Abruf der Links geprüft; Angaben zu Dagalakis, Powers, Zimmermann, Szeliski und zum Verlag des Springer-Handbuchs berichtigt (Kopf von `references.bib`, `quellenverzeichnis.md`).

## Enthaltene Dateien (8 Dateien)

| Datei | Zweck |
| :--- | :--- |
| `README.md` | Übersicht, Änderungsstand (v5) und PDF-Bau mit `make` |
| `bericht_imrad.md` | Redliche, ergebnisoffene IMRAD-Arbeitsvorlage (v5): Gliederung, Leitfragen, DIN-461-Tabellen-/Abbildungsgerüste, belegte `stufe0-ms1`-Fakten, `[GEPLANT]`-Markierungen und Traceability-Tabelle (Anhang E) |
| `ki_redlichkeit_datenschutz.md` | Prüf-Checkliste vor Abgabe: Transparenz/HSBI-Formular, Primärquellen-Check, Schutz vor Halluzinationen/Sycophancy, Datenschutz im Schreibprozess und im Cloud-LLM-Betrieb |
| `cps_konzepte_mapping.md` | Kompakte Zuordnungstabelle relevanter CPS-Vorlesungskonzepte zu Projektartefakten, Messreihen (M1–M6) und Anforderungen (ANF-AUF-01 bis -06) |
| `imrad_leitfaden.md` | Leitfaden zu IMRAD, Typografie, Zitieren, Quellenkritik, Diagrammen nach DIN 461, Empirie-Gütekriterien, Biases und KI-Redlichkeit |
| `quellenverzeichnis.md` | Bereinigte Download- und Zitierliste (2 optionale Fachbücher + Kapitel, Hinweis zu Kap. 34 kostenlos auf HAL Inria, 14 0-€-Quellen, 4 Hardware-Dokumente) mit Literaturtyp, Prüfstatus und Primärquellen-Hinweisen |
| `references.bib` | Bereinigte UTF-8-BibTeX-Datei (ohne ISBN/ISSN, ohne fingierte `urldate`-Einträge, mit korrigierten Preprint-/Ausgabedaten und DOIs) |
| `vortrag_checkliste.md` | Praxis-Checkliste für den MS5-Vortrag mit Live-Sortierlauf (*Show & Tell*) inkl. CPS-Kernbegriffen für das Kolloquium |

## PDF bauen

`make` im Repo-Stamm baut `bericht_imrad.pdf` mit Style und Filtern aus `latex/` (Pandoc und LuaLaTeX). Weil der Frontmatter `bibliography: references.bib` nennt, zieht das Makefile `--citeproc` und die BibTeX-Datei aus diesem Ordner hinzu. Die Pläne aus `images/plaene/` wandelt `make` selbst in PDF um; die Bildpfade beginnen bei `doku/imrad/`. Die vier geplanten Messdiagramme sind bis zur Messung als Platzhalter gekennzeichnet.
```bash
make doku/imrad/bericht_imrad.pdf
```
Die übrigen Dateien dieses Ordners haben keinen Titel im Frontmatter und bleiben reines Markdown.

### Offizielles Formular für die Eigenständigkeitserklärung anhängen
Das vorgefertigte PDF-Formular der Hochschule Bielefeld (HSBI) – mit ehrlicher Angabe der KI-Verwendungszwecke, Ort, Datum und handschriftlicher Unterschrift – an das fertige PDF anfügen.
