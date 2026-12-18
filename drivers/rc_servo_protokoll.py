"""Zeilenprotokoll der Stufe-0-Firmware (XIAO ESP32-S3 + Waveshare Servo Driver HAT).

Die Firmware liegt in `firmware/` (PlatformIO, Etappe 1, Stand 2026-12-11); das Format ist in
`firmware/src/main.cpp` und `firmware/lib/befehl/` festgelegt und in `firmware/README.md`
beschrieben. Wer es ändert, ändert Firmware, dieses Modul und `SimulatedESP32Transport` zusammen.

Befehle (eine Zeile, `\\n`, Groß-/Kleinschreibung gleich, Dezimalpunkt), je genau eine Antwort:
    FREIGABE                     PCA9685 einrichten, Achsen im Abstand von 1 s einschalten
    SPERREN                      Rampe anhalten, alle Ausgänge aus (Arm wird kraftlos)
    STOPP                        laufende Rampe an der erreichten Stelle anhalten
    ZUSTAND                      Zustandszeile (16 Wörter)
    HILFE                        Befehle und Endanschläge je Achse (Grad und µs)
    FAHRE <achse> <grad> <grad/s>  Nennwinkel, Tempo 1..60 °/s
    PULS  <achse> <us> <us/s>      Pulsbreite innerhalb der Endanschläge, Tempo 1..200 µs/s

Zustandszeile:
    ZUSTAND <GESPERRT|BEREIT|FAHRT> W <w0..w3> P <p0..p3> FEHLER <ursache> HALT <grund>
Antwort auf HILFE endet mit:
    ... GRENZEN <u0> <o0> .. <u3> <o3> PULS <u0> <o0> .. <u3> <o3>

Reines Modul: kein Port, keine Datei, keine Uhr.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

ANZAHL_ACHSEN = 4  # 0 Drehachse, 1 Armgelenk links, 2 Armgelenk rechts, 3 Greifer
ANTWORTWOERTER = ("OK", "FEHLER", "ZUSTAND", "HILFE")
OHNE_WERT = "-"  # Achse ohne Puls
WOERTER_ZUSTAND = 16
WERTE_GRENZEN = 2 * ANZAHL_ACHSEN

GESPERRT, BEREIT, FAHRT = "GESPERRT", "BEREIT", "FAHRT"

# Umrechnung der Firmware, nur für Nennwinkel (kein Gelenkwinkel am Arm!):
# 500 µs = 0°, 2500 µs = 180° [Waveshare 2018, S. 13]
NENN_US_0_GRAD = 500.0
NENN_US_JE_GRAD = 2000.0 / 180.0

# Endanschläge je Achse: (unten, oben) in µs, Index = Achse
Grenzen = tuple[tuple[float, float], ...]


@dataclass(frozen=True)
class Zustandszeile:
    """Die Felder der Antwort auf ZUSTAND."""

    zustand: str
    winkel_grad: tuple[Optional[float], ...]
    puls_us: tuple[Optional[float], ...]
    fehler: str
    halt: str


def erstes_wort(zeile: str) -> str:
    """Erstes Wort in Großbuchstaben, "" bei leerer Zeile."""
    woerter = zeile.split()
    return woerter[0].upper() if woerter else ""


def ist_antwort(zeile: str) -> bool:
    """True für Antworten der Firmware; False etwa für Startmeldungen des ESP32 nach Reset."""
    return erstes_wort(zeile) in ANTWORTWOERTER


def _zahl_oder_nichts(wort: str) -> Optional[float]:
    return None if wort == OHNE_WERT else float(wort)


def zerlege_zustand(zeile: str) -> Optional[Zustandszeile]:
    """Zerlegt die Antwort auf ZUSTAND; None bei falscher Form.

    Beispiel: "ZUSTAND BEREIT W 90.0 - - - P 1500.0 - - - FEHLER KEINER HALT ZIEL"
    ergibt Zustandszeile("BEREIT", (90.0, None, None, None), (1500.0, None, None, None),
    "KEINER", "ZIEL")
    """
    w = zeile.split()
    if len(w) != WOERTER_ZUSTAND:
        return None
    if not (w[0] == "ZUSTAND" and w[2] == "W" and w[7] == "P" and w[12] == "FEHLER" and w[14] == "HALT"):
        return None
    try:
        winkel = tuple(_zahl_oder_nichts(x) for x in w[3:7])
        pulse = tuple(_zahl_oder_nichts(x) for x in w[8:12])
    except ValueError:
        return None
    return Zustandszeile(w[1], winkel, pulse, w[13], w[15])


def zerlege_hilfe(zeile: str) -> Optional[Grenzen]:
    """Liest die Endanschläge je Achse in µs aus der Antwort auf HILFE; None bei falscher Form.

    Beispiel: "HILFE ... GRENZEN 22.5 171.0 0.0 85.5 40.5 153.0 63.0 117.0 PULS 750 2400
    500 1450 950 2200 1200 1800" ergibt ((750, 2400), (500, 1450), (950, 2200), (1200, 1800))
    """
    w = zeile.split()
    if not w or w[0] != "HILFE" or "GRENZEN" not in w:
        return None
    stelle_puls = w.index("GRENZEN") + 1 + WERTE_GRENZEN
    if len(w) != stelle_puls + 1 + WERTE_GRENZEN or w[stelle_puls] != "PULS":
        return None
    try:
        werte = [float(x) for x in w[stelle_puls + 1:]]
    except ValueError:
        return None
    grenzen = tuple((werte[2 * a], werte[2 * a + 1]) for a in range(ANZAHL_ACHSEN))
    if any(not unten < oben for unten, oben in grenzen):
        return None
    return grenzen


def nennwinkel_aus_puls(us: float) -> float:
    """Nennwinkel der Firmware zu einer Pulsbreite: (µs - 500) * 0,09."""
    return (us - NENN_US_0_GRAD) / NENN_US_JE_GRAD


def puls_aus_nennwinkel(grad: float) -> float:
    """Pulsbreite zu einem Nennwinkel der Firmware."""
    return NENN_US_0_GRAD + grad * NENN_US_JE_GRAD
