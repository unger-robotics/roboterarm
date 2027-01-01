#!/usr/bin/env python3
# Wandelt Obsidian-Wikilinks [[Ziel#Abschnitt|Alias]] in raw-LaTeX \wikiref{...} um.
# Nur im Dokumentkörper (YAML-Frontmatter bleibt unangetastet). Codeblöcke und
# Inline-Code bleiben, wie sie sind, sonst stünde dort \wikiref statt [[…]].
import sys, re

CODEBLOCK = r'^[ \t>]*(`{3,}|~{3,}).*?(?:^[ \t>]*\1[`~]*[ \t]*$|\Z)'
# Inline-Code endet spätestens am Absatz, ein einzelner Backtick verschluckt also nichts.
INLINECODE = r'(?<!`)(`+)(?!`)(?:(?!\n[ \t]*\n).)*?(?<!`)\2(?!`)'
WIKILINK = r'\[\[([^\]]+)\]\]'
MUSTER = re.compile(f'{CODEBLOCK}|{INLINECODE}|{WIKILINK}', re.M | re.S)

def esc(s):
    s = s.replace('\\', r'\textbackslash{}')
    for ch in ['&', '%', '$', '#', '_', '{', '}']:
        s = s.replace(ch, '\\' + ch)
    s = s.replace('~', r'\textasciitilde{}')
    s = s.replace('^', r'\textasciicircum{}')
    return s

def repl(m):
    inner = m.group(3)
    if inner is None:  # Code
        return m.group(0)
    if '|' in inner:
        display = inner.split('|', 1)[1]
    else:
        display = inner.split('#', 1)[0]
    return '`\\wikiref{' + esc(display.strip()) + '}`{=latex}'

text = sys.stdin.read()
head = ''
body = text
if text.startswith('---\n'):
    end = text.find('\n---\n', 4)
    if end != -1:
        head = text[:end + 5]
        body = text[end + 5:]
body = MUSTER.sub(repl, body)
sys.stdout.write(head + body)
