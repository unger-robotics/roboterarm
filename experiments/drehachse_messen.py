"""Drehachse von Achse 0 mit der Kamera neu messen: Kreis durch die Orte von Marker 10.

Hinein:        Arm an der Firmware, C270 über dem A4-Feld, Kinematik aus `config/waveshare_4dof.yaml`
Verarbeitung:  Arm gestreckt in --z (Spitze laut Modell auf --radius), damit Marker 10 auch weit links und
               rechts im Bild bleibt. Achse 0 fährt die Pulse aus --pulse erst aufwärts, dann abwärts an
               (vor jeder Richtung 100 µs Anlauf, höchstens bis zum Endanschlag, damit jede Richtung für
               sich gleichsinnig ist). Die Kamera startet erst in der gestreckten Stellung bei 90°, damit
               der Arm keine Passmarke verdeckt. Je
               Stellung misst die Kamera die Markermitte (x, y). Durch alle Orte geht ein Kreis
               (algebraisch nach Kasa, danach geometrisch nach Gauß-Newton verfeinert). Ausgabe:
               Mittelpunkt = Drehachse im Feld, Radius, Rest je Punkt, Umkehrspanne je Puls und der
               Drehwinkel um die neue Achse gegen `achse0_tabelle`
Heraus:        Tabelle im Terminal, CSV data/drehachse_<zeit>.csv, Vorschlag für `drehachse_mm`
Beispiel:      python3 -m experiments.drehachse_messen
               python3 -m experiments.drehachse_messen --pulse 800 1200 1600 2000 2400
               python3 -m experiments.drehachse_messen --pulse 700 1000 1400 1800 2200 2300 2400 2425 2450 2475 2500
Achtung:       Hand an der Taste „Output“. Strg+C sendet SPERREN.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
import math
from pathlib import Path
import sys
import time
from typing import Optional, Sequence

import numpy as np

from drivers.kinematik_4dof import zwischen

ANLAUF_US = 100.0  # [gewählt] Umkehrspanne Achse 0 liegt weit darunter
TEMPO = 0.25  # speed 0,25 = 50 µs/s


def kreis_anpassen(punkte: Sequence[tuple[float, float]], schritte: int = 20) -> tuple[float, float, float, float]:
    """Kreis durch Punkte (x, y) in mm: Mittelpunkt, Radius und Rest (RMS der Abstände zum Kreis).

    Beispiel: drei Punkte auf dem Kreis um (1 | 2) mit Radius 5 ergeben (1, 2, 5, 0)."""
    p = np.asarray(punkte, dtype=float)
    if len(p) < 3:
        raise ValueError("Für einen Kreis braucht es mindestens drei Punkte.")
    # Kasa: x² + y² + D x + E y + F = 0, linear in D, E, F
    a = np.column_stack([p[:, 0], p[:, 1], np.ones(len(p))])
    b = -(p[:, 0] ** 2 + p[:, 1] ** 2)
    (d, e, f), *_ = np.linalg.lstsq(a, b, rcond=None)
    cx, cy = -d / 2.0, -e / 2.0
    r = math.sqrt(max(cx * cx + cy * cy - f, 0.0))
    # Gauß-Newton auf die Abstände |p - c| - r
    for _ in range(schritte):
        dx, dy = p[:, 0] - cx, p[:, 1] - cy
        abst = np.hypot(dx, dy)
        abst = np.where(abst < 1e-9, 1e-9, abst)
        rest = abst - r
        jac = np.column_stack([-dx / abst, -dy / abst, -np.ones(len(p))])
        delta, *_ = np.linalg.lstsq(jac, -rest, rcond=None)
        cx, cy, r = cx + delta[0], cy + delta[1], r + delta[2]
        if float(np.max(np.abs(delta))) < 1e-6:
            break
    rest = np.hypot(p[:, 0] - cx, p[:, 1] - cy) - r
    return float(cx), float(cy), float(r), float(math.sqrt(np.mean(rest ** 2)))


def main(argumente: Optional[list[str]] = None) -> int:
    from drivers.waveshare_4dof import Waveshare4DOFArm, Waveshare4DOFConfig
    from experiments.kreisscheibe import Kameramessung, ort_polar

    parser = argparse.ArgumentParser(description="Drehachse von Achse 0 mit Marker 10 neu messen")
    parser.add_argument("--config", default="config/waveshare_4dof.yaml")
    parser.add_argument("--radius", type=float, default=170.0, help="Radius der Spitze laut Modell in mm")
    parser.add_argument("--z", type=float, default=55.0, help="Höhe der Spitze in mm")
    parser.add_argument("--pulse", type=float, nargs="+",
                        default=[700, 800, 900, 1000, 1200, 1400, 1500, 1600, 1800, 2000, 2100, 2200, 2300, 2400])
    parser.add_argument("--bilder", type=int, default=10, help="Kamerabilder je Stellung")
    args = parser.parse_args(argumente)

    cfg = Waveshare4DOFConfig.from_yaml(args.config)
    arm = Waveshare4DOFArm(cfg)
    k = cfg.kinematics
    achse_alt = k.drehachse_mm
    pose = arm.inverse_kinematics_us(*ort_polar(achse_alt, 90.0, args.radius), args.z)
    if pose is None:
        print("Pose nicht erreichbar.", file=sys.stderr)
        return 1
    pulse = sorted(args.pulse)
    unten, oben = pulse[0] - ANLAUF_US, pulse[-1] + ANLAUF_US

    zeilen: list[dict[str, float | str]] = []
    arm.connect()
    lo, hi = arm.endanschlaege_us[0]
    if pulse[0] < lo or pulse[-1] > hi:
        print(f"Pulse {pulse[0]:.0f} … {pulse[-1]:.0f} µs liegen außerhalb der Endanschläge {lo:.0f} … {hi:.0f} µs.",
              file=sys.stderr)
        arm.disconnect()
        return 1
    unten, oben = max(unten, lo), min(oben, hi)  # Anlauf höchstens bis zum Endanschlag
    kamera = None
    try:
        if not arm.move_pulses(1500.0, pose.links_us, pose.rechts_us, speed=0.5):
            raise RuntimeError(arm.letzter_fehler)
        kamera = Kameramessung(args.config, achse_alt, 14.51, args.bilder)  # erst jetzt: Passmarken frei
        for richtung, anlauf, folge in (("auf", unten, pulse), ("ab", oben, pulse[::-1])):
            if not arm.move_pulses(dreh_us=anlauf, speed=0.5):
                raise RuntimeError(arm.letzter_fehler)
            for u in folge:
                if not arm.move_pulses(dreh_us=u, speed=TEMPO):
                    raise RuntimeError(arm.letzter_fehler)
                time.sleep(0.5)
                m = kamera.messen((achse_alt[0], achse_alt[1] + args.radius), None, 0)
                if not m:
                    print(f"{richtung:>3} {u:6.0f} µs  Marker 10 nicht gesehen", flush=True)
                    continue
                zeilen.append({"richtung": richtung, "us": u, "x_marker": m["x_marker"], "y_marker": m["y_marker"],
                               "z_marker": m["z_marker"]})
                print(f"{richtung:>3} {u:6.0f} µs  Marker ({m['x_marker']:7.1f} | {m['y_marker']:6.1f} | "
                      f"{m['z_marker']:5.1f}) mm", flush=True)
        arm.home()
    except KeyboardInterrupt:
        arm.emergency_stop()
        print("\nStrg+C: Arm gesperrt (SPERREN).")
    except Exception as exc:  # noqa: BLE001
        arm.emergency_stop()
        print(f"Abbruch, Arm gesperrt (SPERREN): {exc}")
    finally:
        arm.disconnect()
        if kamera is not None:
            kamera.schliessen()

    if len(zeilen) < 3:
        print("Zu wenige Punkte für einen Kreis.")
        return 1
    cx, cy, r, rms = kreis_anpassen([(float(z["x_marker"]), float(z["y_marker"])) for z in zeilen])
    print(f"\nDrehachse ({cx:.1f} | {cy:.1f}) mm, vorher ({achse_alt[0]:.1f} | {achse_alt[1]:.1f}) mm, "
          f"verschoben um {math.hypot(cx - achse_alt[0], cy - achse_alt[1]):.1f} mm")
    print(f"Radius Marker 10 {r:.1f} mm, Rest {rms:.2f} mm RMS, n = {len(zeilen)}")

    versatz = []
    for z in zeilen:
        w = math.degrees(math.atan2(float(z["y_marker"]) - cy, float(z["x_marker"]) - cx))
        soll = zwischen(k.achse0_tabelle, float(z["us"])) + k.achse0_versatz_grad
        z["winkel_grad"], z["tabelle_grad"] = w, soll
        z["rest_mm"] = math.hypot(float(z["x_marker"]) - cx, float(z["y_marker"]) - cy) - r
        versatz.append(w - soll)
    print(f"Winkel um die neue Achse minus Tabelle: Mittel {np.mean(versatz):+.2f}°, "
          f"Spanne {min(versatz):+.2f} … {max(versatz):+.2f}°")
    auf = {float(z["us"]): float(z["winkel_grad"]) for z in zeilen if z["richtung"] == "auf"}
    ab = {float(z["us"]): float(z["winkel_grad"]) for z in zeilen if z["richtung"] == "ab"}
    spannen = [ab[u] - auf[u] for u in auf if u in ab]
    if spannen:
        print(f"Umkehrspanne Achse 0 (ab minus auf): Mittel {np.mean(spannen):+.2f}°, "
              f"größte {max(spannen, key=abs):+.2f}°")

    pfad = Path(f"data/drehachse_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    spalten = ("richtung", "us", "x_marker", "y_marker", "z_marker", "winkel_grad", "tabelle_grad", "rest_mm")
    with pfad.open("w", newline="", encoding="utf-8") as datei:
        w = csv.DictWriter(datei, fieldnames=spalten, delimiter=";")
        w.writeheader()
        for z in zeilen:
            w.writerow({s: (z[s] if isinstance(z[s], str) else f"{float(z[s]):.2f}") for s in spalten})
        datei.write(f"# Kreis: Mitte ({cx:.2f} | {cy:.2f}) mm, Radius {r:.2f} mm, Rest {rms:.2f} mm RMS\n")
    print(f"CSV: {pfad}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
