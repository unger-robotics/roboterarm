# RC-Servo-Roboterarm · Laborheft in LaTeX

**Welche Datei lässt sich bearbeiten?** Alle 24 Blätter stehen in `Roboterarm-Laborheft-LaTeX.tex`. Die gleichnamige PDF zeigt das kompilierte Ergebnis. Die Änderungen zur Ausgabe 3 stehen im [Prüfbericht](../Pruefung/Ergebnisse.md). Die erste Übertragung in LaTeX dokumentiert [Ausgabe 2](../Pruefung/LaTeX-Ausgabe2.md).

## Am Mac oder in einem LaTeX-Editor

1. ZIP vollständig entpacken. Die Unterordner `bilder` und `schriften` neben der TEX-Datei belassen.
2. Die TEX-Datei in TeXShop oder einem anderen LaTeX-Editor als UTF-8 öffnen. Als Compiler **XeLaTeX** wählen. Für Overleaf nur den Inhalt des Ordners Laborheft als ZIP importieren und ebenfalls XeLaTeX einstellen.
3. Im Projektordner mit dem folgenden Befehl übersetzen. Eine vollständige TeX-Live- oder MacTeX-Installation enthält die benötigten Pakete.

```bash
latexmk -xelatex -interaction=nonstopmode -halt-on-error Roboterarm-Laborheft-LaTeX.tex
```

Alternativ im Editor zweimal mit XeLaTeX setzen. Nach Änderungen an Verweisen oder Seitenpositionen erneut setzen, bis keine Aufforderung zum Wiederholen erscheint. Die Prüfblätter verwenden absolute Seitenkoordinaten.

## Direkt zur richtigen Stelle

| Aufgabe | Im Quelltext suchen |
| --- | --- |
| Farben und Schriftgrößen anpassen | `Typografie und Farbpalette` |
| Reihen M1.1 und M1.2 ändern | `% BLATT 03` |
| Messzeilen für neue Hebelarme einfügen | `% BLATT 04` |
| Kinematik oder Kamerarechnung anpassen | `% BLATT 06`, `% BLATT 09`, `% BLATT 23` |
| Kontrollpunkte auf beiden Druckseiten ändern | `\newcommand{\Kontrollpunkte}` |
| Kamerabild und senkrechte Sichtachse ändern | `% BLATT 21` |
| ArUco-Muster und Positionen prüfen | `% BLATT 22` und `\newcommand{\Marke}` |
| GitHub-Verweise gemeinsam ändern | `\newcommand{\Projektdatei}` und `% BLATT 24` |

Jedes Blatt hat eine eigene Suchmarke. In einer Tabelle trennt `&` die Spalten. Die Umgebung `Messwerte` erhält zuerst die Mindesthöhe einer Zeile in typografischen Punkten (bp), danach die Spaltenaufteilung. Die Zeile für M1.2 auf Blatt 03 enthält sieben Spalten.

```tex
M1.2 & 26 & 140 / 139 / 140 & 14 / 14 / 14 & 1~mm & 0~mm & 33,16 \\\hline
```

Die Zahlentabellen, Rechnungen und TikZ-Diagramme sind von Hand gepflegt. Bei geänderten Messwerten auch die zugehörigen Ergebnisse und Diagrammkoordinaten aktualisieren. Die Tabellen haben keine Live-Verbindung zur Arbeitsmappe. Bei längeren Ergänzungen den Seitenumbruch und die ausgeschriebenen Seitenhinweise kontrollieren. Die Arbeitsblätter sind für den Ausdruck ausgelegt.

## Foto, Schriften und Druck

- `bilder/werkstatt.png` ist der Fotoausschnitt aus dem bisherigen Heft. Ein eigenes quadratisches Foto kann ihn unter demselben Namen ersetzen. Im öffentlichen GitHub-Projekt fehlt der Ordner `bilder`; das PDF dort ist ohne Foto gesetzt.
- `schriften/` enthält IBM Plex Sans und DM Mono mit den Lizenztexten der SIL Open Font License 1.1. Die Dateien werden direkt aus diesem Ordner geladen.
- Die TEX-Datei allein lässt sich ebenfalls setzen. Ohne die Zusatzordner erscheinen Latin Modern und ein beschrifteter Platzhalter anstelle des Fotos.
- Blatt 14 und 22 auf A4 quer mit **100 % / Tatsächliche Größe** drucken. Automatische Seitenanpassung ausschalten. Die 100-mm-Strecke vor der Benutzung mit einem Lineal prüfen. Beide Vorlagen verwenden die Vorderkante der Bodenplatte als Bezug für y = 0.

Für das Setzen sind weder Python noch die Projektprogramme oder eine Verbindung zum Roboter nötig. Die Rechenhilfen und die SVG-Tafeln stehen in den gleichnamigen Nachbarordnern.
