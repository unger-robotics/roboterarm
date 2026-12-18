"""Oberen Bereich von Achse 2 (Oberarm strecken) mit der Kamera ausmessen und erweitern.

Hinein:        Arm an der Messfirmware (Achse 2 oben weiter als 2200 µs, `HILFE`), C270 über dem Feld,
               Kinematik aus `config/waveshare_4dof.yaml`
Verarbeitung:  Achse 0 auf 1500 µs (12 Uhr), Achse 1 auf --links (Standard 1100 µs: die Spitze bleibt auch
               gestreckt über dem Tisch). Achse 2 fährt die bekannten Stützstellen 2000–2200 µs an: Eichung
               des Versatzes zwischen Kamera und Modell (Spitze radial und Höhe). Dann in 25-µs-Schritten
               nach oben. Je Schritt misst die Kamera Marker 10; aus Radius und Höhe der Spitze folgt per
               Modell der Tabellenwinkel alpha. Abbruch: Spitze unter --z-min (Tisch), Weg je Schritt unter
               40 % des Mittels der Eichung (Anschlag, Gestänge klemmt), Marker fehlt, --bis erreicht;
               dann sofort zurück auf den letzten guten Wert
Heraus:        Tabelle im Terminal, CSV data/achse2_bereich_<zeit>.csv, Vorschlag für die Tabelle
Beispiel:      python3 -m experiments.achse2_bereich
Achtung:       Nur mit der Messfirmware; Hand an der Taste „Output“. Strg+C sendet SPERREN.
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
from experiments.kreisscheibe import Kameramessung

SCHRITT_US = 25.0  # [gewählt]
EICHUNG_US = (2000.0, 2050.0, 2100.0, 2150.0, 2200.0)  # in der Tabelle (2100, 2200) bzw. dazwischen
MARKER_INNEN_MM = 33.0  # [gemessen 2026-12-11, Teil E] Markermitte -> Spitze waagerecht
MARKER_UEBER_SPITZE_MM = 35.0  # [gemessen 2026-12-11, Teil E]
ANTEIL_BLOCKIERT = 0.4  # [gewählt]
TEMPO = 0.25  # 50 µs/s


def spitze_rz(m: dict[str, float], achse: tuple[float, float]) -> tuple[float, float]:
    """Radius und Höhe der Spitze aus der Markermessung."""
    r_marker = math.hypot(m["x_marker"] - achse[0], m["y_marker"] - achse[1])
    return r_marker + MARKER_INNEN_MM, m["z_marker"] - MARKER_UEBER_SPITZE_MM


def main(argumente: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Oberen Bereich von Achse 2 mit der Kamera erweitern")
    parser.add_argument("--config", default="config/waveshare_4dof.yaml")
    parser.add_argument("--links", type=float, default=1100.0, help="Achse 1 in µs während der Messung")
    parser.add_argument("--bis", type=float, default=2500.0, help="größter Puls, den die Messung versucht")
    parser.add_argument("--z-min", type=float, default=25.0, help="Abbruch, wenn die Spitze tiefer kommt (mm)")
    args = parser.parse_args(argumente)

    cfg = Waveshare4DOFConfig.from_yaml(args.config)
    arm = Waveshare4DOFArm(cfg)
    kin = arm.kin
    achse = cfg.kinematics.drehachse_mm
    beta = zwischen(cfg.kinematics.achse1_tabelle, args.links)
    dreh = zwischen(cfg.kinematics.achse0_tabelle, 1500.0) + cfg.kinematics.achse0_versatz_grad

    def modell_rz(alpha_t: float) -> tuple[float, float]:
        o = kin.ort_aus_gelenken(Gelenke(dreh, kin._alpha(alpha_t, beta), beta))
        return math.hypot(o.x_mm - achse[0], o.y_mm - achse[1]), o.z_mm

    def alpha_aus(r: float, z: float) -> float:
        raster = np.arange(-40.0, 140.0, 0.05)
        abst = [math.hypot(*(np.array(modell_rz(a)) - (r, z))) for a in raster]
        return float(raster[int(np.argmin(abst))])

    kamera = Kameramessung(args.config, achse, 14.51, 10)
    zeilen: list[dict[str, object]] = []
    arm.connect()
    oben = arm.endanschlaege_us[2][1]
    print(f"Firmware-Grenze Achse 2 oben: {oben:.0f} µs; beta bei {args.links:.0f} µs = {beta:.1f}°", flush=True)
    try:
        if not arm.move_pulses(1500.0, args.links, EICHUNG_US[0], speed=0.5):
            raise RuntimeError(arm.letzter_fehler)
        versatz, wege, letzter, letzter_gut = [], [], None, None
        for u in EICHUNG_US:
            if not arm.move_pulses(rechts_us=u, speed=TEMPO):
                raise RuntimeError(arm.letzter_fehler)
            time.sleep(0.5)
            m = kamera.messen((0.0, 100.0), None, 0)
            if not m:
                raise RuntimeError(f"Marker 10 bei {u:.0f} µs nicht gesehen")
            r, z = spitze_rz(m, achse)
            a_tab = zwischen(cfg.kinematics.achse2_tabelle, u)
            mr, mz = modell_rz(a_tab)
            versatz.append((r - mr, z - mz))
            if letzter is not None:
                wege.append(math.hypot(r - letzter[0], z - letzter[1]))
            letzter, letzter_gut = (r, z), u
            zeilen.append({"us": u, "r_mm": r, "z_mm": z, "alpha_tabelle_grad": a_tab, "status": "Eichung"})
            print(f"{u:6.0f} µs  Spitze R {r:6.1f}  z {z:5.1f} mm  Modell R {mr:6.1f}  z {mz:5.1f}", flush=True)
        dr, dz = np.mean(versatz, axis=0)
        weg_mittel = float(np.mean(wege))
        print(f"Versatz Kamera - Modell: R {dr:+.1f} mm, z {dz:+.1f} mm; Weg je 50 µs {weg_mittel:.1f} mm", flush=True)
        erwartet = weg_mittel * SCHRITT_US / 50.0
        u = letzter_gut
        while u + SCHRITT_US <= min(args.bis, oben) + 1e-6:
            u_neu = u + SCHRITT_US
            if not arm.move_pulses(rechts_us=u_neu, speed=TEMPO):
                print(f"Fahrt abgelehnt: {arm.letzter_fehler}", flush=True)
                break
            time.sleep(0.5)
            m = kamera.messen((0.0, 100.0), None, 0)
            if not m:
                print(f"{u_neu:6.0f} µs  Marker 10 nicht im Bild -> zurück auf {u:.0f} µs", flush=True)
                arm.move_pulses(rechts_us=u, speed=TEMPO)  # Treiber kommt von unten an
                break
            r, z = spitze_rz(m, achse)
            weg = math.hypot(r - letzter[0], z - letzter[1])
            a_tab = alpha_aus(r - dr, z - dz)
            status = "neu"
            if z < args.z_min:
                status = "zu tief"
            elif weg < ANTEIL_BLOCKIERT * erwartet:
                status = "blockiert"
            zeilen.append({"us": u_neu, "r_mm": r, "z_mm": z, "alpha_tabelle_grad": a_tab, "weg_mm": weg,
                           "status": status})
            print(f"{u_neu:6.0f} µs  Spitze R {r:6.1f}  z {z:5.1f} mm  Weg {weg:4.1f} mm (erwartet {erwartet:.1f})  "
                  f"alpha Tabelle {a_tab:5.1f}°  {status}", flush=True)
            if status != "neu":
                print(f"Abbruch ({status}): zurück auf {u:.0f} µs", flush=True)
                arm.move_pulses(rechts_us=u, speed=TEMPO)  # Treiber kommt von unten an
                break
            u, letzter = u_neu, (r, z)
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

    pfad = Path(f"data/achse2_bereich_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    spalten = ("us", "r_mm", "z_mm", "alpha_tabelle_grad", "weg_mm", "status")
    with pfad.open("w", newline="", encoding="utf-8") as datei:
        w = csv.DictWriter(datei, fieldnames=spalten, delimiter=";")
        w.writeheader()
        for z in zeilen:
            w.writerow({k: ("" if z.get(k) is None else (f"{z[k]:.2f}" if isinstance(z.get(k), float) else z[k]))
                        for k in spalten})
    print(f"CSV: {pfad}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
