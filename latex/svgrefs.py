#!/usr/bin/env python3
# Listet alle per ![alt](datei.svg) eingebundenen SVG-Pfade einer Notiz (stdin),
# einen pro Zeile, dedupliziert. Das Makefile macht daraus die images/*.pdf-
# Prerequisites. Als Skript ausgelagert, weil Make die Klammern einer solchen
# Regex innerhalb von $(shell ...) mitzaehlt und der Ausdruck dort zerfaellt.
# Beispiele in Codeblöcken und Inline-Code sind keine Grafiken und zählen nicht.
import sys, re

CODEBLOCK = re.compile(r'^[ \t>]*(`{3,}|~{3,}).*?(?:^[ \t>]*\1[`~]*[ \t]*$|\Z)', re.M | re.S)
# Inline-Code endet spätestens am Absatz, ein einzelner Backtick verschluckt also nichts.
INLINECODE = re.compile(r'(?<!`)(`+)(?!`)(?:(?!\n[ \t]*\n).)*?(?<!`)\1(?!`)', re.S)

# ![...](pfad.svg)  bzw. ![...](<pfad mit leerzeichen.svg> "Titel")
MUSTER = re.compile(r'!\[[^\]]*\]\(\s*<?([^)<>"]+?\.svg)>?(?:\s+"[^"]*")?\s*\)', re.I)

text = INLINECODE.sub('', CODEBLOCK.sub('', sys.stdin.read()))
gesehen = []
for pfad in MUSTER.findall(text):
    pfad = pfad.strip()
    # Externe Bilder laedt das Makefile nicht -- die muss pandoc selbst holen.
    if pfad.startswith(('http://', 'https://')) or pfad in gesehen:
        continue
    gesehen.append(pfad)

print('\n'.join(gesehen))
