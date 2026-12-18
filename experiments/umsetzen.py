"""Umsetztest AK-01: einen Halmakegel zwischen zwei angelernten Stellen G1 und A1 hin und her setzen.

Hinein:        Stellen G1 und A1 in mm im Feld des A4-Kalibrierblatts (Standard aus
               doku/messungen/stellen.json), Anzahl der Umsetzungen, Arm an der Firmware; ein Kegel
               steht auf G1
Verarbeitung:  erst in die Ruhestellung; je Umsetzung die feste 9-Schritt-FSM aus ai/llm_planner.py (öffnen, über den Kegel auf
               Transithöhe, absenken, greifen, anheben, über die Ablage, absenken, loslassen, anheben);
               abwechselnd G1 -> A1 und A1 -> G1. Höhen und Tempo aus dem Abschnitt `llm_planner` der
               YAML. Ohne Kamera: Ob der Kegel gegriffen und abgelegt wurde, zählt der Mensch (AK-01).
               Vor dem Fahren zeigt das Programm die Pulse je Stelle; mit --nur-zeigen fährt es nicht.
               Anlernen: --zeigen G1 (oder jede andere Stelle aus stellen.json, z. B. W0, W175) fährt mit offenem Greifer (mit --greifer zu geschlossen) auf die Stelle
               in Greifhöhe und lässt den Arm dort stehen (kein SPERREN beim Trennen); --greifer zu|auf
               allein fährt nur den Greifer; --ruhe fährt nur in die Ruhestellung (home_us aus der YAML),
               --strecken streckt den Arm so weit aus, wie die Endanschläge erlauben (Achse 1 und 2 an
               den oberen Anschlag aus HILFE, Drehachse wie in Ruhe); beide lassen den Arm dort stehen;
               mit --kamera misst die C270 dabei Marker 10 (Mitte, Höhe, Kippung, waagerechter Abstand
               zur Stelle = d_tip, wenn der Kegel genau auf der Stelle steht)
               Mit --kamera (nur am Arm) misst die C270 bei jedem Absenken auf Greif- bzw. Ablagehöhe
               Marker 10 und die Spitze gegen die Stelle; --video zeichnet den ganzen Lauf auf
Heraus:        Tabelle im Terminal, CSV data/umsetzen_<zeit>.csv (je Umsetzung von, nach, FSM-Spur,
               Dauer, mit --kamera Abweichung der Spitze beim Greifen und Ablegen); Fotos und Video
               daneben; am Ende Ruhestellung
Beispiel:      python3 -m experiments.umsetzen --nur-zeigen
               python3 -m experiments.umsetzen --driver waveshare_4dof --anzahl 10
               python3 -m experiments.umsetzen --g1 -2.6 144.5 --a1 -87.6 121.7 --anzahl 2
               python3 -m experiments.umsetzen --driver waveshare_4dof --zeigen G1 --kamera
               python3 -m experiments.umsetzen --driver waveshare_4dof --greifer zu --kamera
               python3 -m experiments.umsetzen --driver waveshare_4dof --zeigen W0 --greifer zu --kamera
               python3 -m experiments.umsetzen --driver waveshare_4dof --ruhe
               python3 -m experiments.umsetzen --driver waveshare_4dof --strecken
Achtung:       Hand an der Taste „Output“. Strg+C sendet SPERREN (Arm kraftlos).
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import replace
from datetime import datetime
import json
from pathlib import Path
import sys
import time
from typing import Optional

STELLEN = Path("doku/messungen/stellen.json")


class MessArm:
    """Reicht alles an den Arm durch; misst nach jedem Absenken auf Greifhöhe mit der Kamera.

    So bleibt die feste 9-Schritt-FSM aus ai/llm_planner.py unverändert, und die Kamera sieht die
    Spitze genau dann, wenn der Greifer schließt bzw. öffnet."""

    def __init__(self, arm, kamera, z_mess_mm: float, ordner: Optional[Path]):
        self._arm = arm
        self._kamera = kamera
        self._z_mess = z_mess_mm
        self._ordner = ordner
        self.messungen: list[dict[str, float]] = []
        self._nr = 0

    def __getattr__(self, name: str):
        return getattr(self._arm, name)

    def move_to(self, x_mm: float, y_mm: float, z_mm: float, speed: float = 0.5) -> bool:
        ok = self._arm.move_to(x_mm, y_mm, z_mm, speed=speed)
        if ok and abs(z_mm - self._z_mess) < 0.5:
            self._nr += 1
            self.messungen.append(self._kamera.messen((x_mm, y_mm), self._ordner, self._nr))
        return ok


def stellen_laden(pfad: Path = STELLEN) -> dict[str, tuple[float, float]]:
    """G1, A1 … aus der Stellendatei als (x, y) in mm."""
    daten = json.loads(pfad.read_text(encoding="utf-8"))
    return {name: (float(s["x_mm"]), float(s["y_mm"])) for name, s in daten["stellen"].items()}


def anlernen(arm, p_cfg, speed: float, name: Optional[str], ziel: Optional[tuple[float, float]],
             greifer: Optional[str], kamera: bool, config: str, simuliert: bool) -> int:
    """Stelle zeigen bzw. Greifer fahren; der Arm bleibt danach stehen (kein SPERREN)."""
    import math

    arm.cfg = replace(arm.cfg, firmware=replace(arm.cfg.firmware, sperren_beim_trennen=simuliert))
    arm.connect()
    try:
        if ziel is not None:
            arm.set_gripper(0.0 if greifer == "zu" else 1.0)
            for z_mm in (p_cfg.z_safe_mm, p_cfg.z_greif_mm):
                if not arm.move_to(ziel[0], ziel[1], z_mm, speed=speed):
                    print(f"Fahrt abgelehnt: {arm.letzter_fehler}", file=sys.stderr)
                    return 1
            print(f"Arm steht mit {'geschlossenem' if greifer == 'zu' else 'offenem'} Greifer auf {name} "
                  f"({ziel[0]:.1f} | {ziel[1]:.1f} | {p_cfg.z_greif_mm:.0f}) mm.")
        elif greifer is not None:
            arm.set_gripper(0.0 if greifer == "zu" else 1.0)
            print(f"Greifer {greifer}.")
        if kamera and not simuliert:
            from experiments.kreisscheibe import Kameramessung

            achse = arm.cfg.kinematics.drehachse_mm
            k = Kameramessung(config, achse, 14.51, 20)
            try:
                bezug = ziel if ziel is not None else (achse[0], achse[1] + 170.0)
                m = k.messen(bezug, None, 0)
            finally:
                k.schliessen()
            if not m:
                print("Marker 10 nicht gesehen.")
            else:
                print(f"Marker 10 ({m['x_marker']:.1f} | {m['y_marker']:.1f}) mm, Höhe {m['z_marker']:.1f} mm, "
                      f"Kippung {m['kippung']:.1f}°")
                print(f"Spitze laut Kamera ({m['x_ist']:.1f} | {m['y_ist']:.1f}) mm, R {m['r_ist']:.1f} mm")
                if ziel is not None:
                    d = math.hypot(ziel[0] - m["x_marker"], ziel[1] - m["y_marker"])
                    print(f"Stelle minus Spitze: radial {-m['radial']:+.1f} mm, tangential {-m['tangential']:+.1f} mm; "
                          f"Marker -> Stelle waagerecht {d:.1f} mm (d_tip in der YAML 33,0 mm)")
    finally:
        arm.disconnect()
    if not simuliert:
        print("Arm bleibt stehen (BEREIT). Kraftlos erst mit SPERREN.")
    return 0


def feste_stellung(arm, simuliert: bool, strecken: bool = False) -> int:
    """Ruhestellung oder ganz ausgestreckt fahren; der Arm bleibt danach stehen (kein SPERREN).

    Ausgestreckt: Achse 1 (Unterarm) und Achse 2 (Oberarm) an den oberen Endanschlag, den die
    Firmware mit HILFE meldet (1450 bzw. 2325 µs), Achse 0 auf home_us; Spitze etwa 208 mm vor der
    Drehachse in 82 mm Höhe [gerechnet 2026-12-16]. Achse 2 (MG90S) steht dort am Anschlag mit dem
    längsten Hebel, deshalb nicht lange so stehen lassen.
    """
    import math

    from drivers.kinematik_4dof import Pulse

    arm.cfg = replace(arm.cfg, firmware=replace(arm.cfg.firmware, sperren_beim_trennen=simuliert))
    home = {a.achse: a.home_us for a in arm.cfg.achsen}
    arm.connect()
    try:
        if strecken:
            g = arm.endanschlaege_us
            ziel = (home[0], g[1][1], g[2][1])
            if not arm.move_pulses(*ziel, speed=arm.cfg.safety.default_speed):
                print(f"Fahrt abgelehnt: {arm.letzter_fehler}", file=sys.stderr)
                return 1
        else:
            arm.home()
    except KeyboardInterrupt:
        arm.emergency_stop()
        print("\nStrg+C: Arm gesperrt (SPERREN).")
        return 1
    finally:
        arm.disconnect()
    if strecken:
        x, y, z = arm.forward_kinematics_mm(Pulse(*ziel))
        ax, ay = arm.cfg.kinematics.drehachse_mm
        print(f"Ausgestreckt, Pulse {ziel[0]:.0f} / {ziel[1]:.0f} / {ziel[2]:.0f} µs (Achse 0 bis 2); Spitze "
              f"({x:.1f} | {y:.1f} | {z:.1f}) mm, R {math.hypot(x - ax, y - ay):.1f} mm um die Drehachse.")
    else:
        pulse = " / ".join(f"{home[a]:.0f}" for a in sorted(home))
        print(f"Ruhestellung, Pulse {pulse} µs (Achse 0 bis 3).")
    if not simuliert:
        print("Arm bleibt stehen (BEREIT). Kraftlos erst mit SPERREN.")
    return 0


def main(argumente: Optional[list[str]] = None) -> int:
    from ai.llm_planner import PlannerConfig, execute_pick_and_place_fsm
    from drivers.waveshare_4dof import SerialConfig, Waveshare4DOFArm, Waveshare4DOFConfig

    parser = argparse.ArgumentParser(description="Umsetztest AK-01 zwischen G1 und A1")
    parser.add_argument("--config", default="config/waveshare_4dof.yaml")
    parser.add_argument("--driver", choices=["mock_4dof", "waveshare_4dof"], default="mock_4dof",
                        help="mock_4dof = echter Treiber mit nachgebildeter Firmware")
    parser.add_argument("--g1", type=float, nargs=2, metavar=("X", "Y"), help="Greifstelle in mm")
    parser.add_argument("--a1", type=float, nargs=2, metavar=("X", "Y"), help="Ablage in mm")
    parser.add_argument("--anzahl", type=int, default=10, help="Umsetzungen, abwechselnd hin und zurück")
    parser.add_argument("--speed", type=float, default=None, help="0..1; Standard aus der YAML")
    parser.add_argument("--pause", type=float, default=1.0, help="Pause zwischen zwei Umsetzungen in s")
    parser.add_argument("--nur-zeigen", action="store_true", help="nur Stellen und Pulse zeigen")
    parser.add_argument("--out", default=None, help="CSV-Pfad (Standard data/umsetzen_<zeit>.csv)")
    parser.add_argument("--zeigen", default=None, metavar="STELLE",
                        help="mit offenem Greifer auf die Stelle (G1, A1 oder ein Name aus stellen.json) "
                             "in Greifhöhe fahren und dort stehen bleiben")
    parser.add_argument("--greifer", choices=["auf", "zu"], default=None,
                        help="nur den Greifer fahren, der Arm bleibt stehen")
    parser.add_argument("--ruhe", action="store_true",
                        help="nur in die Ruhestellung fahren und dort stehen bleiben")
    parser.add_argument("--strecken", action="store_true",
                        help="Arm so weit ausstrecken, wie die Endanschläge erlauben, und stehen bleiben")
    parser.add_argument("--kamera", action="store_true",
                        help="Marker 10 messen: beim Umsetzen nach jedem Absenken, sonst mit --zeigen/--greifer")
    parser.add_argument("--video", action="store_true", help="mit --kamera den Lauf als MP4 aufzeichnen")
    args = parser.parse_args(argumente)
    andere = args.zeigen is not None or args.greifer is not None or args.nur_zeigen or args.kamera
    if (args.ruhe or args.strecken) and (andere or (args.ruhe and args.strecken)):
        parser.error("--ruhe und --strecken nur allein (mit --driver und --config)")

    stellen = stellen_laden() if (args.g1 is None or args.a1 is None or args.zeigen is not None) else {}
    g1 = tuple(args.g1) if args.g1 is not None else stellen["G1"]
    a1 = tuple(args.a1) if args.a1 is not None else stellen["A1"]
    stellen.update({"G1": g1, "A1": a1})
    if args.zeigen is not None and args.zeigen not in stellen:
        print(f"Stelle {args.zeigen} fehlt in {STELLEN}; bekannt: {', '.join(stellen)}", file=sys.stderr)
        return 1
    gezeigt = [("G1", g1), ("A1", a1)]
    if args.zeigen not in (None, "G1", "A1"):
        gezeigt.append((args.zeigen, stellen[args.zeigen]))
    p_cfg = replace(PlannerConfig.from_yaml(args.config), settle_time_s=0.25)
    speed = p_cfg.default_speed if args.speed is None else args.speed

    cfg = Waveshare4DOFConfig.from_yaml(args.config)
    if args.driver == "mock_4dof":
        cfg = replace(cfg, serial=SerialConfig(boot_delay_s=0.0, simulated_serial=True))
    arm = Waveshare4DOFArm(cfg)
    if args.ruhe or args.strecken:
        return feste_stellung(arm, args.driver == "mock_4dof", strecken=args.strecken)
    print(f"Höhen: greifen {p_cfg.z_greif_mm:.0f} mm, ablegen {p_cfg.z_place_mm:.0f} mm, "
          f"Transit {p_cfg.z_safe_mm:.0f} mm; speed {speed:.2f}")
    for name, (x, y) in gezeigt:
        p = arm.inverse_kinematics_us(x, y, p_cfg.z_greif_mm)
        if p is None:
            print(f"{name} ({x:.1f} | {y:.1f}) mm ist in Greifhöhe nicht erreichbar.", file=sys.stderr)
            return 1
        print(f"{name} ({x:6.1f} | {y:6.1f}) mm  Pulse {p.dreh_us:.0f} / {p.links_us:.0f} / {p.rechts_us:.0f} µs")
    if args.nur_zeigen:
        return 0
    if args.zeigen is not None or args.greifer is not None:
        ziel = stellen.get(args.zeigen or "", None)
        return anlernen(arm, p_cfg, speed, args.zeigen, ziel, args.greifer, args.kamera, args.config,
                        args.driver == "mock_4dof")

    if args.kamera and args.driver == "mock_4dof":
        print("--kamera nur am Arm (--driver waveshare_4dof).", file=sys.stderr)
        return 1
    stempel = datetime.now().strftime("%Y%m%d_%H%M%S")
    pfad = Path(args.out or f"data/umsetzen_{stempel}.csv")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    kamera, fahrarm = None, arm
    if args.kamera:
        from experiments.kreisscheibe import Kameramessung

        ordner = pfad.with_suffix("")
        ordner.mkdir(parents=True, exist_ok=True)
        video = ordner / "lauf.mp4" if args.video else None
        kamera = Kameramessung(args.config, cfg.kinematics.drehachse_mm, 14.51, 10, video)
        fahrarm = MessArm(arm, kamera, p_cfg.z_greif_mm, ordner)

    def _messwerte(m: dict[str, float]) -> str:
        if not m:
            return "Marker 10 nicht gesehen"
        return f"radial {m['radial']:+.1f} tangential {m['tangential']:+.1f} mm, Marker {m['z_marker']:.1f} mm"

    zeilen: list[dict[str, object]] = []
    arm.connect()
    try:
        arm.home()  # immer aus der Ruhestellung beginnen, auch wenn der Arm noch von --zeigen steht
        for i in range(args.anzahl):
            von, nach = (("G1", g1), ("A1", a1)) if i % 2 == 0 else (("A1", a1), ("G1", g1))
            t0 = time.monotonic()
            n_vorher = len(fahrarm.messungen) if kamera is not None else 0
            ok, spur = execute_pick_and_place_fsm(fahrarm, von[1], nach[1], speed, p_cfg)
            dauer = time.monotonic() - t0
            zeile: dict[str, object] = {"nr": i + 1, "von": von[0], "nach": nach[0], "ok": "ja" if ok else "nein",
                                        "dauer_s": f"{dauer:.1f}", "spur": " ".join(spur)}
            text = ""
            if kamera is not None:
                neu = fahrarm.messungen[n_vorher:]
                for name, m in zip(("greifen", "ablegen"), neu):
                    if m:
                        zeile.update({f"{name}_radial_mm": f"{m['radial']:.1f}", f"{name}_tangential_mm":
                                      f"{m['tangential']:.1f}", f"{name}_marker_z_mm": f"{m['z_marker']:.1f}"})
                    text += f"\n      {name}: {_messwerte(m)}"
            zeilen.append(zeile)
            print(f"{i + 1:2d}  {von[0]} -> {nach[0]}  {'fertig' if ok else 'ABBRUCH'}  {dauer:5.1f} s"
                  + ("" if ok else f"  {spur[-1]}: {arm.letzter_fehler}") + text, flush=True)
            if not ok:
                break
            if args.pause > 0 and i + 1 < args.anzahl:
                time.sleep(args.pause)
        arm.home()
    except KeyboardInterrupt:
        arm.emergency_stop()
        print("\nStrg+C: Arm gesperrt (SPERREN).")
    finally:
        arm.disconnect()
        if kamera is not None:
            kamera.schliessen()

    spalten = ["nr", "von", "nach", "ok", "dauer_s", "spur"]
    if kamera is not None:
        spalten += [f"{n}_{g}" for n in ("greifen", "ablegen") for g in ("radial_mm", "tangential_mm", "marker_z_mm")]
    with pfad.open("w", newline="", encoding="utf-8") as datei:
        w = csv.DictWriter(datei, fieldnames=spalten, delimiter=";", restval="")
        w.writeheader()
        w.writerows(zeilen)
    fertig = sum(1 for z in zeilen if z["ok"] == "ja")
    print(f"{fertig} von {args.anzahl} Umsetzungen ohne Abbruch gefahren (gegriffen und abgelegt zählt der Mensch).")
    print(f"CSV: {pfad}")
    return 0 if fertig == args.anzahl else 1


if __name__ == "__main__":
    sys.exit(main())
