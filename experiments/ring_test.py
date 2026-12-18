"""Prüfung des Ring-Arbeitsraums von Stufe 0: Wo erreicht der Greifpunkt den Tisch?

Rechnung (doku/21): Mit den Endanschlägen erreicht der Greifpunkt die Greifhöhe z = 16 mm nur auf
einem Ring von etwa 154,5 bis 176 mm um die Drehachse (Stand 2026-12-13, h0 = 85 mm, r0 = 2,7 mm). Innen begrenzt Achse 1
(Unterarm, 600 µs), außen Achse 2 (Oberarm, 2325 µs). Dieses Programm prüft das am Arm:

Hinein:        Feldwinkel um die Drehachse (0° = +x, gegen die Uhr), Radien in mm, Greifhöhe;
               --fahren für den Arm, sonst nur Rechnung
Verarbeitung:  je Punkt die Rückwärtsrechnung und die begrenzende Achse; mit --fahren erreichbare
               Punkte über Transithöhe anfahren, auf Greifhöhe absenken, die gemessene Höhe der
               Greiferspitze abfragen (Geodreieck oder Kamera), wieder anheben; am Ende Ruhestellung
Heraus:        Tabelle im Terminal und CSV (Standard data/ring_test_<zeit>.csv)
Beispiel:      python3 -m experiments.ring_test                       # nur rechnen
               python3 -m experiments.ring_test --driver mock_4dof --fahren
               python3 -m experiments.ring_test --driver waveshare_4dof --fahren --winkel 90 115

Vor --fahren am Arm: Netzteil 12,0 V / 1,4 A, XT60 gesteckt, Ausgang ein; Konsole und
`pio device monitor` geschlossen; Hand an der Taste „Output“. Strg+C hält an und sperrt den Arm.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
import math
import re
import time
from pathlib import Path
import sys
from typing import Callable, Optional

from drivers.kinematik_4dof import Kinematik4DOF, KinematikFehler, Ort
from drivers.waveshare_4dof import SerialConfig, Waveshare4DOFArm, Waveshare4DOFConfig

STANDARD_RADIEN_MM = (153.0, 160.0, 170.0, 180.0, 187.0)  # [gewählt 2026-12-13] je 1 Punkt innen/außen, 3 auf dem Ring
STANDARD_WINKEL_GRAD = (90.0,)  # [gewählt] vor dem Arm
SPALTEN = (
    "winkel_grad", "radius_mm", "x_mm", "y_mm", "z_soll_mm", "ergebnis", "begrenzung",
    "dreh_us", "links_us", "rechts_us", "gefahren", "z_gemessen_mm", "bemerkung",
)


@dataclass
class Pruefpunkt:
    winkel_grad: float
    radius_mm: float
    x_mm: float
    y_mm: float
    z_mm: float
    ergebnis: str = ""
    begrenzung: str = ""
    pulse: tuple[float, float, float] | None = None
    gefahren: str = "nein"
    z_gemessen_mm: str = ""
    bemerkung: str = ""

    def zeile(self) -> list[str]:
        p = self.pulse or (math.nan, math.nan, math.nan)
        return [f"{self.winkel_grad:.1f}", f"{self.radius_mm:.1f}", f"{self.x_mm:.1f}", f"{self.y_mm:.1f}",
                f"{self.z_mm:.1f}", self.ergebnis, self.begrenzung, *(f"{u:.0f}" for u in p),
                self.gefahren, self.z_gemessen_mm, self.bemerkung]


def begrenzung(kin: Kinematik4DOF, ort: Ort, grenzen: tuple[tuple[float, float], ...]) -> tuple[str, str]:
    """Ergebnis der Rückwärtsrechnung und welche Achse den Punkt verhindert."""
    g = kin.gelenke_aus_ort(ort)
    if g is None:
        return KinematikFehler.AUSSER_REICHWEITE.name, "Armlänge (L1 + L2)"
    c = kin.cfg
    gruende = []
    b_min, b_max = c.achse1_tabelle[0][1], c.achse1_tabelle[-1][1]  # beta steigt mit µs
    a_t = kin.alpha_tabelle(g.alpha_grad, g.beta_grad)
    a_max, a_min = c.achse2_tabelle[0][1], c.achse2_tabelle[-1][1]  # alpha fällt mit µs
    if g.beta_grad < b_min:
        gruende.append(f"Achse 1 < {c.achse1_tabelle[0][0]:.0f} µs (beta {g.beta_grad:.1f}° < {b_min:.1f}°)")
    if g.beta_grad > b_max:
        gruende.append(f"Achse 1 > {c.achse1_tabelle[-1][0]:.0f} µs (beta {g.beta_grad:.1f}° > {b_max:.1f}°)")
    if a_t < a_min:
        gruende.append(f"Achse 2 > {c.achse2_tabelle[-1][0]:.0f} µs (alpha Tabelle {a_t:.1f}° < {a_min:.1f}°)")
    if a_t > a_max:
        gruende.append(f"Achse 2 < {c.achse2_tabelle[0][0]:.0f} µs (alpha Tabelle {a_t:.1f}° > {a_max:.1f}°)")
    fehler, pulse = kin.rueckwaerts(ort)
    if pulse is not None:
        for achse, us in enumerate((pulse.dreh_us, pulse.links_us, pulse.rechts_us)):
            unten, oben = grenzen[achse]
            if not unten <= us <= oben:
                gruende.append(f"Achse {achse} {us:.0f} µs außerhalb {unten:.0f}..{oben:.0f} µs (Firmware)")
        if not gruende:
            return KinematikFehler.OK.name, ""
    if not gruende:
        gruende.append("Achse 0 (Drehbereich)")
    return (fehler.name if fehler != KinematikFehler.OK else "AUSSER_ENDANSCHLAG"), "; ".join(gruende)


def plane(arm: Waveshare4DOFArm, winkel: list[float], radien: list[float], z_mm: float) -> list[Pruefpunkt]:
    ax, ay = arm.cfg.kinematics.drehachse_mm
    punkte = []
    for w in winkel:
        for r in radien:
            x = ax + r * math.cos(math.radians(w))
            y = ay + r * math.sin(math.radians(w))
            p = Pruefpunkt(w, r, x, y, z_mm)
            p.ergebnis, p.begrenzung = begrenzung(arm.kin, Ort(x, y, z_mm), arm.endanschlaege_us)
            pulse = arm.inverse_kinematics_us(x, y, z_mm)
            p.pulse = (pulse.dreh_us, pulse.links_us, pulse.rechts_us) if pulse else None
            if p.ergebnis == "OK" and not arm.is_reachable(x, y, z_mm):
                p.ergebnis, p.begrenzung = "SCHUTZGRENZE", "safety: x/y/z außerhalb der Grenzen"
            punkte.append(p)
    return punkte


def lies_hoehe(antwort: str) -> float | None:
    """Höhe aus der Eingabe: Dezimalkomma und angehängtes „mm“ erlaubt („15“, „15,5 mm“); sonst None."""
    treffer = re.fullmatch(r"([-+]?\d+(?:[.,]\d+)?)\s*(?:mm)?", antwort.strip(), re.IGNORECASE)
    return float(treffer.group(1).replace(",", ".")) if treffer else None


def fahre(arm: Waveshare4DOFArm, punkte: list[Pruefpunkt], z_safe_mm: float, speed: float,
          frage: Callable[[str], str]) -> None:
    """Fährt die erreichbaren Punkte an; fragt je Punkt die gemessene Höhe ab."""
    for p in punkte:
        if p.ergebnis != "OK":
            continue
        if not arm.move_to(p.x_mm, p.y_mm, z_safe_mm, speed=speed):
            p.bemerkung = f"Transithöhe: {arm.letzter_fehler}"
            break
        if not arm.move_to(p.x_mm, p.y_mm, p.z_mm, speed=speed):
            p.bemerkung = f"Absenken: {arm.letzter_fehler}"
            break
        p.gefahren = "ja"
        antwort = frage(f"R = {p.radius_mm:.0f} mm, {p.winkel_grad:.0f}°: Höhe der Greiferspitze in mm "
                        "(Enter = nicht gemessen, q = Ende): ").strip()
        if antwort.lower() == "q":
            arm.move_to(p.x_mm, p.y_mm, z_safe_mm, speed=speed)
            break
        if antwort:
            hoehe = lies_hoehe(antwort)
            if hoehe is None:
                p.bemerkung = f"Eingabe {antwort!r}"
            else:
                p.z_gemessen_mm = f"{hoehe:.1f}"
        if not arm.move_to(p.x_mm, p.y_mm, z_safe_mm, speed=speed):
            p.bemerkung = f"Anheben: {arm.letzter_fehler}"
            break


def schreibe_csv(punkte: list[Pruefpunkt], pfad: Path) -> None:
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with pfad.open("w", newline="", encoding="utf-8") as datei:
        w = csv.writer(datei, delimiter=";")
        w.writerow(SPALTEN)
        for p in punkte:
            w.writerow(p.zeile())


def zeige(punkte: list[Pruefpunkt]) -> None:
    print(f"{'Winkel':>7} {'R mm':>6} {'x mm':>7} {'y mm':>7}  {'Ergebnis':<19} {'µs (0, 1, 2)':<18} {'gefahren':<8} Begrenzung / Bemerkung")
    for p in punkte:
        us = ", ".join(f"{u:.0f}" for u in p.pulse) if p.pulse else "–"
        text = p.begrenzung or p.bemerkung
        if p.z_gemessen_mm:
            text = f"z gemessen {p.z_gemessen_mm} mm" + (f"; {text}" if text else "")
        print(f"{p.winkel_grad:7.1f} {p.radius_mm:6.1f} {p.x_mm:7.1f} {p.y_mm:7.1f}  {p.ergebnis:<19} {us:<18} {p.gefahren:<8} {text}")


def main(argumente: Optional[list[str]] = None, frage: Callable[[str], str] = input) -> int:
    parser = argparse.ArgumentParser(description="Ring-Arbeitsraum von Stufe 0 prüfen (rechnen oder am Arm fahren)")
    parser.add_argument("--driver", choices=["mock_4dof", "waveshare_4dof"], default="mock_4dof")
    parser.add_argument("--config", default="config/waveshare_4dof.yaml")
    parser.add_argument("--winkel", type=float, nargs="+", default=list(STANDARD_WINKEL_GRAD), help="Feldwinkel in Grad")
    parser.add_argument("--radien", type=float, nargs="+", default=list(STANDARD_RADIEN_MM), help="Radien in mm")
    parser.add_argument("--z", type=float, default=16.0, help="Greifhöhe in mm (seit 2026-12-13 16 mm)")
    parser.add_argument("--z-safe", type=float, default=55.0, help="Transithöhe in mm")
    parser.add_argument("--speed", type=float, default=0.5, help="0..1; 0,5 = 100 µs/s")
    parser.add_argument("--pause", type=float, default=None,
                        help="statt der Abfrage so viele Sekunden auf Greifhöhe halten (ohne Tastatur)")
    parser.add_argument("--fahren", action="store_true", help="Punkte am Arm (bzw. in der Simulation) anfahren")
    parser.add_argument("--out-csv", default=None)
    args = parser.parse_args(argumente)

    cfg = Waveshare4DOFConfig.from_yaml(args.config)
    if args.driver == "mock_4dof":
        cfg = Waveshare4DOFConfig(**{**cfg.__dict__, "serial": SerialConfig(simulated_serial=True)})
        frage = lambda _text: ""  # noqa: E731 - Simulation fragt nicht
    elif args.pause is not None:
        def frage(text: str, _s: float = args.pause) -> str:
            print(f"{text.split(':')[0]}: halte {_s:.0f} s", flush=True)
            time.sleep(_s)
            return ""
    arm = Waveshare4DOFArm(cfg)

    if args.fahren:
        arm.connect()  # liest die Endanschläge aus HILFE, FREIGABE, Achse 1 auf Ruhe
    try:
        punkte = plane(arm, args.winkel, args.radien, args.z)
        if args.fahren:
            try:
                fahre(arm, punkte, args.z_safe, args.speed, frage)
            except KeyboardInterrupt:
                arm.emergency_stop()
                print("\nStrg+C: Arm gesperrt (SPERREN).")
            else:
                arm.home()
    finally:
        if args.fahren:
            arm.disconnect()

    zeige(punkte)
    pfad = Path(args.out_csv or f"data/ring_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
    schreibe_csv(punkte, pfad)
    print(f"CSV: {pfad}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
