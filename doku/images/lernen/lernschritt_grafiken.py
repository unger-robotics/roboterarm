"""Zeichnet drei Grafiken zur Notiz rc-servo-lernschritt-erklaeren.md (helles AMR-Design)."""
from pathlib import Path

ZIEL = Path(__file__).parent
NAME = "rc-servo-lernschritt-erklaeren"
CYAN, GRUEN, ORANGE, ROT = "#007A99", "#0B8A3E", "#C25E0F", "#C1121F"
TXT, MUT, LINIE, PANEL = "#1A2430", "#5C6E82", "#C9D5E2", "#F2F6FA"
SCHRIFT = "'TeX Gyre Pagella', 'Palatino Linotype', Palatino, serif"

# Messwerte: Pulsbreite in µs, Winkel des Unterarms in Grad
PUNKTE = [(1450, 5.0), (1120, -25.5), (600, -72.0)]
x = [(t - 1400) / 100 for t, _ in PUNKTE]          # Abstand zur Nullstellung in 100 µs
y = [b for _, b in PUNKTE]
SXX = sum(a * a for a in x)
W_ZIEL = sum(a * b for a, b in zip(x, y)) / SXX    # tiefster Punkt im Fehlertal

GEWICHTE = [2.0]                                   # Start, danach 20 Lernschritte
for _ in range(20):
    w = GEWICHTE[-1]
    zug = sum(a * (b - w * a) for a, b in zip(x, y))
    GEWICHTE.append(w + 0.4 * zug / SXX)


def komma(zahl, stellen=2):
    return f"{zahl:.{stellen}f}".replace(".", ",").replace("-", "−")


def text(px, py, inhalt, farbe=TXT, groesse=13, anker="middle", fett=False):
    gewicht = ' font-weight="bold"' if fett else ""
    return (f'<text x="{px:.1f}" y="{py:.1f}" fill="{farbe}" font-size="{groesse}" '
            f'text-anchor="{anker}"{gewicht}>{inhalt}</text>')


def linie(x1, y1, x2, y2, farbe=LINIE, dicke=1.0, strich=""):
    muster = f' stroke-dasharray="{strich}"' if strich else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{farbe}" stroke-width="{dicke}"{muster}/>')


def speichern(zweck, breite, hoehe, teile):
    kopf = ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {breite} {hoehe}" '
            f'preserveAspectRatio="xMidYMid meet" font-family="{SCHRIFT}">\n'
            f'<rect width="{breite}" height="{hoehe}" fill="white"/>\n')
    datei = ZIEL / f"{NAME}-{zweck}.svg"
    datei.write_text(kopf + "\n".join(teile) + "\n</svg>\n", encoding="utf-8")


def gerade():
    """Die Gerade dreht sich mit jedem Lernschritt näher an die Messpunkte."""
    X = lambda us: 74 + (us - 500) / 1000 * 460
    Y = lambda grad: 24 + (10 - grad) / 92 * 290
    t = []
    for grad in (0, -20, -40, -60, -80):
        t.append(linie(X(500), Y(grad), X(1500), Y(grad), LINIE, 1.6 if grad == 0 else 0.8))
        t.append(text(X(500) - 8, Y(grad) + 4, f"{str(grad).replace('-', '−')}°", MUT, 12, "end"))
    for us in (600, 800, 1000, 1200, 1400):
        t.append(linie(X(us), Y(-82), X(us), Y(-82) + 5, MUT))
        t.append(text(X(us), Y(-82) + 20, str(us), MUT, 12))
    t.append(text(X(1000), Y(-82) + 40, "Pulsbreite in µs", MUT))
    t.append(text(20, 16, "Winkel des Unterarms", MUT, 13, "start"))
    arten = [(0, MUT, 1.6, "6 4"), (1, MUT, 1.6, "2 3"), (3, GRUEN, 1.8, "8 3"), (18, CYAN, 2.8, "")]
    for n, farbe, dicke, strich in arten:
        w = GEWICHTE[n]
        t.append(linie(X(515), Y(w * -8.85), X(1490), Y(w * 0.9), farbe, dicke, strich))
    # Fehler am Punkt 600 µs vor dem Lernen
    t.append(linie(X(600), Y(-72), X(600), Y(-16), ORANGE, 2.2, "4 3"))
    t.append(text(X(600) + 9, Y(-24.5), "Fehler am", ORANGE, 13, "start"))
    t.append(text(X(600) + 9, Y(-24.5) + 15, "Start: 56°", ORANGE, 13, "start"))
    for us, grad in PUNKTE:
        t.append(f'<circle cx="{X(us):.1f}" cy="{Y(grad):.1f}" r="5.5" fill="{TXT}"/>')
    # Legende im freien Feld unten rechts
    lx, ly = X(1010), Y(-41)
    t.append(f'<rect x="{lx - 12:.1f}" y="{ly - 18:.1f}" width="234" height="122" rx="6" fill="{PANEL}" stroke="{LINIE}"/>')
    for i, (n, farbe, dicke, strich) in enumerate(arten):
        t.append(linie(lx, ly + i * 22, lx + 34, ly + i * 22, farbe, dicke, strich))
        wort = "Start" if n == 0 else f"Schritt {n}"
        t.append(text(lx + 44, ly + 4 + i * 22, f"{wort}: Gewicht {komma(GEWICHTE[n])}°", TXT, 13, "start"))
    t.append(f'<circle cx="{lx + 17:.1f}" cy="{ly + 88:.1f}" r="5" fill="{TXT}"/>')
    t.append(text(lx + 44, ly + 92, "Messpunkt", TXT, 13, "start"))
    speichern("gerade", 560, 364, t)


def fehlertal():
    """Der Fehler über dem Gewicht ist ein Tal, die Schritte werden zum Boden hin kleiner."""
    X = lambda w: 40 + (w - 1) / 16 * 480
    Y = lambda w: 250 - (w - W_ZIEL) ** 2 / 64.3 * 215
    t = []
    pfad = " ".join(f"{'M' if i == 0 else 'L'}{X(1 + i * 0.1):.1f} {Y(1 + i * 0.1):.1f}" for i in range(161))
    t.append(linie(X(1), 262, X(17), 262, MUT, 1.2))
    for w in (2, 4, 6, 8, 10, 12, 14, 16):
        t.append(linie(X(w), 262, X(w), 267, MUT))
        t.append(text(X(w), 282, str(w), MUT, 12))
    t.append(text(X(9), 302, "Gewicht in Grad je 100 µs", MUT))
    t.append(linie(X(W_ZIEL), 160, X(W_ZIEL), 262, GRUEN, 1.6, "5 4"))
    t.append(text(X(W_ZIEL), 133, f"tiefster Punkt: {komma(W_ZIEL, 3)}°", GRUEN))
    t.append(text(X(W_ZIEL), 151, f"Schritt 18: {komma(GEWICHTE[18], 3)}°", CYAN, 13, "middle", True))
    t.append(f'<path d="{pfad}" fill="none" stroke="{MUT}" stroke-width="2.2"/>')
    for n in range(19):
        w = GEWICHTE[n]
        letzter = n == 18
        t.append(f'<circle cx="{X(w):.1f}" cy="{Y(w):.1f}" r="{8 if letzter else 5}" '
                 f'fill="{CYAN if letzter else "white"}" stroke="{CYAN}" stroke-width="1.8"/>')
        if n < 3:
            name = "Start" if n == 0 else f"Schritt {n}"
            t.append(text(X(w) + 13, Y(w) + 1, name, CYAN, 13, "start"))
    t.append(text(X(16.6) - 18, 40, "Höhe im Tal =", MUT, 13, "end"))
    t.append(text(X(16.6) - 18, 57, "Fehler (quadriert)", MUT, 13, "end"))
    speichern("fehlertal", 560, 312, t)


def waage():
    """Am Ziel heben sich die Züge der drei Messpunkte auf."""
    w = W_ZIEL
    zuege = [abs(b - w * a) * abs(a * 100) for a, b in zip(x, y)]
    t = []
    mitte, balken = 280, 60
    t.append(f'<path d="M{mitte} {balken} L{mitte - 16} 262 L{mitte + 16} 262 Z" fill="{PANEL}" stroke="{MUT}" stroke-width="1.4"/>')
    t.append(linie(mitte - 90, 262, mitte + 90, 262, MUT, 2))
    t.append(linie(120, balken, 440, balken, TXT, 5))
    t.append(f'<circle cx="{mitte}" cy="{balken}" r="7" fill="{CYAN}"/>')
    for px in (120, 440):
        t.append(linie(px, balken, px - 62, 216, MUT, 1.2))
        t.append(linie(px, balken, px + 62, 216, MUT, 1.2))
        t.append(linie(px - 74, 217, px + 74, 217, TXT, 3))
    m = 1.12                                        # Bildpunkte je Zugeinheit
    unten = 215
    for px, zug, us, farbe in ((120, zuege[1], 1120, CYAN), (120, zuege[0], 1450, GRUEN), (440, zuege[2], 600, ORANGE)):
        if px == 440:
            unten = 215
        h = zug * m
        t.append(f'<rect x="{px - 44}" y="{unten - h:.1f}" width="88" height="{h:.1f}" rx="3" fill="{farbe}"/>')
        my = unten - h / 2
        if h > 40:
            t.append(text(px, my - 3, f"{us} µs", "white", 13))
            t.append(text(px, my + 15, f"Zug {round(zug)}", "white", 14, fett=True))
        else:
            t.append(text(px, my + 4.5, f"{us} µs: {round(zug)}", "white", 12.5, fett=True))
        unten -= h
    t.append(text(120, 242, "wollen ein größeres Gewicht", TXT))
    t.append(text(440, 242, "will ein kleineres Gewicht", TXT))
    t.append(text(120, 260, "25 + 72 = 97", MUT))
    t.append(text(440, 260, "97", MUT))
    t.append(text(mitte, 34, "Das Lernen steht still", CYAN, 14, fett=True))
    speichern("waage", 560, 276, t)


ZIEL.mkdir(parents=True, exist_ok=True)
gerade()
fehlertal()
waage()
