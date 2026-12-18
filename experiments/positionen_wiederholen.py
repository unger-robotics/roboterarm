"""Von Hand gezeigte Positionen mit Kamera-Rückführung wieder anfahren (Teach-in für Stufe 0).

Hinein:        CSV von `experiments/hand_messung.py` (Haltepunkte: Marker 10 x, y, Höhe; Spitze x, y),
               Auswahl der Haltepunkte, Arm und C270 über dem Feld
Verarbeitung:  je Position Ziel = Marker 10 (x, y, Höhe) wie von Hand gezeigt. Erster Befehl über die
               Kinematik: Spitze = Haltepunkt, z = Markerhöhe − 35 mm (Greifstellung: Marker 50, Spitze
               15 mm). Anfahrt über Transithöhe, dann absenken, Kamera misst Marker 10; die Abweichung
               wird auf den Befehl aufgeschlagen (x, y und z), bis sie unter --genau liegt oder
               --schritte erreicht sind. Liegt ein Befehl außerhalb der Endanschläge, nimmt das Programm
               den nächsten erreichbaren Punkt (gleicher Winkel, Radius und Höhe in 1-mm-Schritten).
               Wächter: mehr als --max-fehler daneben -> SPERREN
Heraus:        Tabelle im Terminal; JSON data/positionen_<zeit>.json mit gefundenen Pulsen je Position
Beispiel:      python3 -m experiments.positionen_wiederholen data/hand_messung_20261212_170518.csv --halt 2 3 4
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
import json
import math
from pathlib import Path
import sys
import time
from typing import Optional

import numpy as np

from drivers.waveshare_4dof import Waveshare4DOFArm, Waveshare4DOFConfig
from experiments.kreisscheibe import Kameramessung

MARKER_UEBER_SPITZE_MM = 35.0  # [gemessen 2026-12-11, Teil E] Marker 50 mm bei Spitze 15 mm


def naechster_erreichbarer(arm: Waveshare4DOFArm, x: float, y: float, z: float,
                           suche_mm: int = 40) -> Optional[tuple[float, float, float]]:
    """Der Punkt mit gleichem Winkel um die Drehachse, der (x, y, z) am nächsten liegt und erreichbar ist."""
    if arm.is_reachable(x, y, z):
        return x, y, z
    ax, ay = arm.cfg.kinematics.drehachse_mm
    r0 = math.hypot(x - ax, y - ay)
    w = math.atan2(y - ay, x - ax)
    beste, beste_d = None, float("inf")
    for dr in range(-suche_mm, suche_mm + 1):
        for dz in range(-suche_mm, suche_mm + 1):
            if abs(dr) + abs(dz) >= beste_d:
                continue
            r, zz = r0 + dr, z + dz
            px, py = ax + r * math.cos(w), ay + r * math.sin(w)
            if arm.is_reachable(px, py, zz):
                beste, beste_d = (px, py, zz), math.hypot(dr, dz)
    return beste


def main(argumente: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Von Hand gezeigte Positionen mit Kamera-Rückführung anfahren")
    parser.add_argument("csv", help="CSV von experiments/hand_messung.py")
    parser.add_argument("--halt", type=int, nargs="+", required=True, help="Nummern der Haltepunkte")
    parser.add_argument("--config", default="config/waveshare_4dof.yaml")
    parser.add_argument("--z-safe", type=float, default=55.0)
    parser.add_argument("--speed", type=float, default=0.5)
    parser.add_argument("--schritte", type=int, default=4, help="Nachstellschritte je Position")
    parser.add_argument("--genau", type=float, default=2.0, help="fertig, wenn Marker 10 so nah am Ziel ist (mm)")
    parser.add_argument("--max-fehler", type=float, default=60.0, help="Wächter in mm")
    args = parser.parse_args(argumente)

    with open(args.csv, encoding="utf-8") as datei:
        halte = {int(z["nr"]): z for z in csv.DictReader(datei, delimiter=";")}
    cfg = Waveshare4DOFConfig.from_yaml(args.config)
    arm = Waveshare4DOFArm(cfg)
    achse = cfg.kinematics.drehachse_mm
    kamera = Kameramessung(args.config, achse, 14.51, 10)
    ergebnisse = []
    arm.connect()
    try:
        for nr in args.halt:
            h = halte[nr]
            ziel = np.array([float(h["x_marker_mm"]), float(h["y_marker_mm"]), float(h["h_marker_mm"])])
            befehl = np.array([float(h["x_spitze_mm"]), float(h["y_spitze_mm"]),
                               ziel[2] - MARKER_UEBER_SPITZE_MM])
            eintrag = {"halt": nr, "ziel_marker_mm": ziel.round(1).tolist(), "schritte": []}
            print(f"--- Haltepunkt {nr}: Marker-Ziel ({ziel[0]:.1f} | {ziel[1]:.1f} | {ziel[2]:.1f}) mm ---", flush=True)
            erster = True
            for schritt in range(args.schritte + 1):
                punkt = naechster_erreichbarer(arm, *befehl)
                if punkt is None:
                    print("  kein erreichbarer Punkt in der Nähe", flush=True)
                    break
                begrenzt = float(np.linalg.norm(np.array(punkt) - befehl)) > 0.5
                if erster:
                    if not arm.move_to(punkt[0], punkt[1], max(args.z_safe, punkt[2]), speed=args.speed):
                        raise RuntimeError(arm.letzter_fehler)
                    erster = False
                if not arm.move_to(*punkt, speed=args.speed):
                    raise RuntimeError(arm.letzter_fehler)
                time.sleep(0.5)
                m = kamera.messen((punkt[0], punkt[1]), None, 0)
                if not m:
                    print("  Marker 10 nicht gesehen", flush=True)
                    break
                ist = np.array([m["x_marker"], m["y_marker"], m["z_marker"]])
                fehler = ziel - ist
                pulse = arm.inverse_kinematics_us(*punkt)
                eintrag["schritte"].append({"befehl_mm": [round(v, 1) for v in punkt], "begrenzt": begrenzt,
                                            "pulse_us": [round(pulse.dreh_us), round(pulse.links_us), round(pulse.rechts_us)],
                                            "marker_ist_mm": ist.round(1).tolist(),
                                            "fehler_mm": round(float(np.linalg.norm(fehler)), 1)})
                print(f"  Schritt {schritt}: Befehl ({punkt[0]:.1f} | {punkt[1]:.1f} | {punkt[2]:.1f})"
                      f"{' [Endanschlag]' if begrenzt else ''}, µs {pulse.dreh_us:.0f}/{pulse.links_us:.0f}/"
                      f"{pulse.rechts_us:.0f}; Marker ({ist[0]:.1f} | {ist[1]:.1f} | {ist[2]:.1f}), "
                      f"Abstand {np.linalg.norm(fehler):.1f} mm (dx {fehler[0]:+.1f}, dy {fehler[1]:+.1f}, dz {fehler[2]:+.1f})",
                      flush=True)
                if np.linalg.norm(fehler) > args.max_fehler:
                    raise RuntimeError(f"Wächter: Marker {np.linalg.norm(fehler):.0f} mm neben dem Ziel")
                if np.linalg.norm(fehler) < args.genau:
                    break
                neu = np.array(punkt) + fehler
                if begrenzt and float(np.linalg.norm(neu - np.array(punkt))) < 0.5:
                    break
                befehl = befehl + fehler  # Abweichung auf den (ggf. unerreichbaren) Befehl aufschlagen
                if begrenzt and naechster_erreichbarer(arm, *befehl) == punkt:
                    print("  am Endanschlag, näher geht es nicht", flush=True)
                    break
            ergebnisse.append(eintrag)
            if eintrag["schritte"]:  # wieder auf Transithöhe
                bx, by, _bz = eintrag["schritte"][-1]["befehl_mm"]
                if not arm.move_to(bx, by, max(args.z_safe, _bz), speed=args.speed):
                    raise RuntimeError(arm.letzter_fehler)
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
    pfad = Path(f"data/positionen_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(json.dumps({"quelle": args.csv, "positionen": ergebnisse}, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print(f"JSON: {pfad}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
