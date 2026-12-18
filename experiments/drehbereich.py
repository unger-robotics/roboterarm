"""Drehbereich von Achse 0 mit der Kamera ausmessen und schrittweise erweitern (Ziel: 3 Uhr bis 9 Uhr).

Hinein:        Arm an der Firmware mit vorläufig weiten Grenzen für Achse 0 (`HILFE`), C270 über dem
               A4-Feld; Kinematik aus `config/waveshare_4dof.yaml` (Tabelle `achse0_tabelle`)
Verarbeitung:  Arm gestreckt in z = 55 mm (Spitze R = 170 mm), damit Marker 10 auch bei 3 und 9 Uhr im
               Bild bleibt. Achse 0 fährt erst die schon gemessenen Stützstellen an (Eichung des
               Kamerawinkels gegen die Tabelle), dann in Schritten von 25 µs nach außen. Je Schritt
               misst die Kamera den Winkel der Markermitte um die Drehachse (0° = 3 Uhr, 90° = 12 Uhr).
               Abbruch der Seite, wenn 0° bzw. 180° erreicht ist, wenn der Winkel weniger als 40 % des
               erwarteten Schritts wächst (Anschlag, Servo blockiert) oder Marker 10 fehlt; dann
               sofort zurück auf den letzten guten Wert
Heraus:        Tabelle im Terminal, CSV data/drehbereich_<zeit>.csv, Vorschlag für Tabelle und Grenzen
Beispiel:      python3 -m experiments.drehbereich
Achtung:       Nur mit der Messfirmware (Achse 0 weiter als 750–2400 µs); Hand an der Taste „Output“.
               Strg+C sendet SPERREN.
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

from drivers.kinematik_4dof import zwischen
from drivers.waveshare_4dof import Waveshare4DOFArm, Waveshare4DOFConfig
from experiments.kreisscheibe import Kameramessung, ort_polar

SCHRITT_US = 25.0  # [gewählt] ≈ 2,3° je Schritt
GRAD_JE_US = 1.0 / 10.9  # [gemessen 2026-12-10] auch an den Enden ≈ 10,9 µs/°
ANTEIL_BLOCKIERT = 0.4  # [gewählt] weniger als 40 % des erwarteten Winkels -> Anschlag
TEMPO = 0.25  # speed 0,25 = 50 µs/s


def kamerawinkel(kamera: Kameramessung, achse: tuple[float, float]) -> Optional[float]:
    m = kamera.messen((achse[0] + 100.0, achse[1]), None, 0)
    if not m:
        return None
    return math.degrees(math.atan2(m["y_marker"] - achse[1], m["x_marker"] - achse[0]))


def main(argumente: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Drehbereich von Achse 0 mit der Kamera erweitern")
    parser.add_argument("--config", default="config/waveshare_4dof.yaml")
    parser.add_argument("--radius", type=float, default=170.0, help="Radius der Spitze in mm")
    parser.add_argument("--z", type=float, default=55.0)
    parser.add_argument("--bis-unten", type=float, default=550.0, help="kleinster Puls, den die Messung versucht")
    parser.add_argument("--bis-oben", type=float, default=2500.0, help="größter Puls, den die Messung versucht")
    parser.add_argument("--seite", choices=["beide", "3", "9"], default="beide", help="nur Richtung 3 oder 9 Uhr")
    args = parser.parse_args(argumente)

    cfg = Waveshare4DOFConfig.from_yaml(args.config)
    arm = Waveshare4DOFArm(cfg)
    achse = cfg.kinematics.drehachse_mm
    tabelle = list(cfg.kinematics.achse0_tabelle)
    pose = arm.inverse_kinematics_us(*ort_polar(achse, 90.0, args.radius), args.z)
    if pose is None:
        print("Pose nicht erreichbar.", file=sys.stderr)
        return 1
    kamera = Kameramessung(args.config, achse, 14.51, 10)
    zeilen: list[dict[str, object]] = []
    arm.connect()
    unten, oben = arm.endanschlaege_us[0]
    print(f"Firmware-Grenzen Achse 0: {unten:.0f} … {oben:.0f} µs", flush=True)
    try:
        if not arm.move_pulses(1500.0, pose.links_us, pose.rechts_us, speed=0.5):
            raise RuntimeError(arm.letzter_fehler)
        seiten = (
            ("3 Uhr", [u for u, _ in tabelle if u <= 1000][::-1], -1, max(args.bis_unten, unten), 0.0),
            ("9 Uhr", [u for u, _ in tabelle if u >= 2000], +1, min(args.bis_oben, oben), 180.0),
        )
        if args.seite != "beide":
            seiten = tuple(s for s in seiten if s[0].startswith(args.seite))
        for name, bekannt, richtung, grenze, ziel_grad in seiten:
            print(f"--- Richtung {name} ---", flush=True)
            versatz: list[float] = []
            letzter_gut, letzter_winkel = None, None
            for u in bekannt:  # Eichung an der vorhandenen Tabelle
                if not arm.move_pulses(dreh_us=u, speed=TEMPO):
                    raise RuntimeError(arm.letzter_fehler)
                time.sleep(0.5)
                w = kamerawinkel(kamera, achse)
                soll = zwischen(tabelle, u)
                if w is not None:
                    versatz.append(soll - w)
                    letzter_gut, letzter_winkel = u, w
                zeilen.append({"seite": name, "us": u, "kamera_grad": w, "tabelle_grad": soll, "status": "Eichung"})
                print(f"{u:6.0f} µs  Kamera {w if w is None else round(w, 2)}°  Tabelle {soll:.1f}°", flush=True)
            if not versatz or letzter_gut is None:
                print("Keine Eichung möglich (Marker nicht gesehen).", flush=True)
                continue
            if letzter_gut != bekannt[-1]:
                # Die Kamera sieht den äußeren Teil der Tabelle schon nicht mehr: dann auch nicht dahinter
                print(f"Marker 10 ab {bekannt[bekannt.index(letzter_gut) + 1]:.0f} µs nicht im Bild; "
                      "Kamera so ausrichten, dass sie bis y ≈ −80 mm sieht.", flush=True)
                if not arm.move_pulses(dreh_us=1500.0, speed=0.5):
                    raise RuntimeError(arm.letzter_fehler)
                continue
            dv = sum(versatz) / len(versatz)
            streu = max(versatz) - min(versatz)
            print(f"Versatz Kamera -> Tabelle {dv:+.2f}° (Spanne {streu:.2f}°)", flush=True)
            u = letzter_gut
            while True:
                u_neu = u + richtung * SCHRITT_US
                if (richtung < 0 and u_neu < grenze - 1e-6) or (richtung > 0 and u_neu > grenze + 1e-6):
                    print(f"Grenze der Messfirmware {grenze:.0f} µs erreicht.", flush=True)
                    break
                if not arm.move_pulses(dreh_us=u_neu, speed=TEMPO):
                    print(f"Fahrt abgelehnt: {arm.letzter_fehler}", flush=True)
                    break
                time.sleep(0.5)
                w = kamerawinkel(kamera, achse)
                if w is None:
                    zeilen.append({"seite": name, "us": u_neu, "kamera_grad": None, "status": "Marker fehlt"})
                    print(f"{u_neu:6.0f} µs  Marker 10 nicht im Bild -> zurück auf {u:.0f} µs", flush=True)
                    arm.move_pulses(dreh_us=u, speed=TEMPO)
                    break
                schritt = (w - letzter_winkel) * richtung  # Fortschritt nach außen, positiv
                erwartet = SCHRITT_US * GRAD_JE_US
                kal = w + dv
                status = "neu"
                if abs(schritt) < ANTEIL_BLOCKIERT * erwartet:
                    status = "blockiert"
                zeilen.append({"seite": name, "us": u_neu, "kamera_grad": w, "winkel_grad": kal,
                               "schritt_grad": schritt, "status": status})
                print(f"{u_neu:6.0f} µs  Winkel {kal:6.1f}°  Schritt {schritt:+.2f}° (erwartet {erwartet:.2f}°)  "
                      f"{status}", flush=True)
                if status == "blockiert":
                    print(f"Anschlag: zurück auf {u:.0f} µs", flush=True)
                    arm.move_pulses(dreh_us=u, speed=TEMPO)
                    break
                u, letzter_winkel = u_neu, w
                if (richtung < 0 and kal <= ziel_grad) or (richtung > 0 and kal >= ziel_grad):
                    print(f"{name} erreicht ({kal:.1f}°).", flush=True)
                    break
            if not arm.move_pulses(dreh_us=1500.0, speed=0.5):
                raise RuntimeError(arm.letzter_fehler)
        arm.home()
    except KeyboardInterrupt:
        arm.emergency_stop()
        print("\nStrg+C: Arm gesperrt (SPERREN).")
    except Exception as exc:  # noqa: BLE001 - sicher anhalten, dann melden
        arm.emergency_stop()
        print(f"Abbruch, Arm gesperrt: {exc}")
    finally:
        arm.disconnect()
        kamera.schliessen()

    pfad = Path(f"data/drehbereich_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    spalten = ("seite", "us", "kamera_grad", "tabelle_grad", "winkel_grad", "schritt_grad", "status")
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
