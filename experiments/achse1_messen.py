"""Tabelle von Achse 1 (Unterarm beta) mit der Kamera nachmessen.

Hinein:        Arm an der Firmware, C270 über dem Feld, Kinematik aus `config/waveshare_4dof.yaml`
Verarbeitung:  Achse 0 auf 1500 µs (12 Uhr). Für jede Stellung von Achse 2 (--rechts) fährt Achse 1 die
               Pulse aus --links an (der Treiber hebt Achse 1 immer von oben an, wie die Tabelle gemessen
               ist). Stellungen, deren Spitze laut Modell tiefer als --z-min käme, werden übersprungen. Je
               Stellung misst die Kamera Marker 10; aus Radius und Höhe der Spitze folgen per Modell
               (zwei Gleichungen, zwei Unbekannte) die Winkel alpha und beta. Ausgabe: Abweichung beider
               Winkel von der Tabelle. Wächter: Spitze mehr als --max-fehler neben dem Modell -> SPERREN
Heraus:        Tabelle im Terminal, CSV data/achse1_messen_<zeit>.csv, Mittel und Streuung des Versatzes
Beispiel:      python3 -m experiments.achse1_messen
Achtung:       Strg+C sendet SPERREN.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
import math
from pathlib import Path
import sys
import time
from typing import Optional

import numpy as np

from drivers.kinematik_4dof import Gelenke, zwischen
from drivers.waveshare_4dof import Waveshare4DOFArm, Waveshare4DOFConfig
from experiments.achse2_bereich import spitze_rz
from experiments.kreisscheibe import Kameramessung

TEMPO = 0.25


def main(argumente: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Tabelle von Achse 1 mit der Kamera nachmessen")
    parser.add_argument("--config", default="config/waveshare_4dof.yaml")
    parser.add_argument("--links", type=float, nargs="+",
                        default=[500, 600, 800, 1000, 1100, 1200, 1300, 1400, 1450])
    parser.add_argument("--rechts", type=float, nargs="+", default=[1500, 1900])
    parser.add_argument("--z-min", type=float, default=30.0, help="Stellungen mit tieferer Spitze auslassen (mm)")
    parser.add_argument("--max-fehler", type=float, default=40.0, help="Wächter in mm")
    args = parser.parse_args(argumente)

    cfg = Waveshare4DOFConfig.from_yaml(args.config)
    kin = Waveshare4DOFArm(cfg).kin
    k = cfg.kinematics
    achse = k.drehachse_mm
    dreh = zwischen(k.achse0_tabelle, 1500.0) + k.achse0_versatz_grad

    def modell_rz(alpha_t: float, beta: float) -> tuple[float, float]:
        o = kin.ort_aus_gelenken(Gelenke(dreh, kin._alpha(alpha_t, beta), beta))
        return math.hypot(o.x_mm - achse[0], o.y_mm - achse[1]), o.z_mm

    def winkel_aus(r: float, z: float, a0: float, b0: float) -> tuple[float, float, float]:
        """alpha (Tabelle) und beta, die (r, z) am besten erklären; Suche um den Tabellenwert."""
        beste = (float("inf"), a0, b0)
        for schritt, weite in ((1.0, 30.0), (0.1, 1.5), (0.01, 0.15)):
            _, ma, mb = beste if beste[0] < float("inf") else (0, a0, b0)
            for a in np.arange(ma - weite, ma + weite + 1e-9, schritt):
                for b in np.arange(mb - weite, mb + weite + 1e-9, schritt):
                    mr, mz = modell_rz(a, b)
                    d = (mr - r) ** 2 + (mz - z) ** 2
                    if d < beste[0]:
                        beste = (d, float(a), float(b))
        return beste[1], beste[2], math.sqrt(beste[0])

    plan = []
    for u2 in args.rechts:
        for u1 in sorted(args.links, reverse=True):  # von oben nach unten
            a_t, b_t = zwischen(k.achse2_tabelle, u2), zwischen(k.achse1_tabelle, u1)
            r, z = modell_rz(a_t, b_t)
            if z < args.z_min:
                print(f"auslassen: Achse 1 {u1:.0f} / Achse 2 {u2:.0f} µs, Spitze laut Modell z {z:.0f} mm")
                continue
            plan.append((u1, u2, a_t, b_t, r, z))

    kamera = Kameramessung(args.config, achse, 14.51, 10)
    arm = Waveshare4DOFArm(cfg)
    zeilen = []
    arm.connect()
    try:
        for u1, u2, a_t, b_t, mr, mz in plan:
            if not arm.move_pulses(1500.0, u1, u2, speed=TEMPO):
                raise RuntimeError(arm.letzter_fehler)
            time.sleep(0.6)
            m = kamera.messen((0.0, 100.0), None, 0)
            if not m:
                print(f"Achse 1 {u1:5.0f} / Achse 2 {u2:5.0f} µs: Marker 10 nicht gesehen", flush=True)
                continue
            r, z = spitze_rz(m, achse)
            abst = math.hypot(r - mr, z - mz)
            if abst > args.max_fehler:
                raise RuntimeError(f"Wächter bei Achse 1 {u1:.0f} / Achse 2 {u2:.0f} µs: Spitze R {r:.1f} z {z:.1f} mm, "
                                   f"Modell R {mr:.1f} z {mz:.1f} mm, {abst:.0f} mm daneben")
            a, b, rest = winkel_aus(r, z, a_t, b_t)
            zeilen.append({"links_us": u1, "rechts_us": u2, "r_mm": r, "z_mm": z, "r_modell_mm": mr,
                           "z_modell_mm": mz, "beta_tabelle_grad": b_t, "beta_kamera_grad": b,
                           "d_beta_grad": b - b_t, "alpha_tabelle_grad": a_t, "alpha_kamera_grad": a,
                           "d_alpha_grad": a - a_t, "rest_mm": rest})
            print(f"Achse 1 {u1:5.0f} / Achse 2 {u2:5.0f} µs: Spitze R {r:6.1f} z {z:5.1f} (Modell {mr:6.1f} / "
                  f"{mz:5.1f}) -> beta {b:6.1f}° (Tabelle {b_t:6.1f}°, {b - b_t:+5.1f}°), "
                  f"alpha {a:5.1f}° ({a - a_t:+5.1f}°), Rest {rest:.1f} mm", flush=True)
        arm.home()
    except KeyboardInterrupt:
        arm.emergency_stop()
        print("\nStrg+C: Arm gesperrt (SPERREN).")
    except Exception as exc:  # noqa: BLE001
        arm.emergency_stop()
        print(f"Abbruch, Arm gesperrt (SPERREN): {exc}")
    finally:
        arm.disconnect()
        kamera.schliessen()

    if zeilen:
        db = np.array([z["d_beta_grad"] for z in zeilen])
        da = np.array([z["d_alpha_grad"] for z in zeilen])
        print(f"Versatz beta {db.mean():+.2f}° (Streuung {db.std(ddof=1) if len(db) > 1 else 0:.2f}°), "
              f"alpha {da.mean():+.2f}° (Streuung {da.std(ddof=1) if len(da) > 1 else 0:.2f}°), n = {len(zeilen)}")
    pfad = Path(f"data/achse1_messen_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    spalten = ("links_us", "rechts_us", "r_mm", "z_mm", "r_modell_mm", "z_modell_mm", "beta_tabelle_grad",
               "beta_kamera_grad", "d_beta_grad", "alpha_tabelle_grad", "alpha_kamera_grad", "d_alpha_grad",
               "rest_mm")
    with pfad.open("w", newline="", encoding="utf-8") as datei:
        w = csv.DictWriter(datei, fieldnames=spalten, delimiter=";")
        w.writeheader()
        for z in zeilen:
            w.writerow({s: f"{z[s]:.2f}" for s in spalten})
    print(f"CSV: {pfad}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
