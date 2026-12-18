"""Kreisscheibe um die Drehachse anfahren: Polarraster (Feldwinkel × Radius) in einer Höhe, mit Kamera.

Stufe 0 erreicht den Tisch nur auf einem Ring um die Drehachse (z = 16 mm: R ≈ 154,5–176 mm,
z = 55 mm: R ≈ 133,5–202 mm; Stand 2026-12-13 nach dem Umsetztest AK-01, doku/21). Dieses Programm legt ein Raster aus Feldwinkeln und Radien über die
Kreisscheibe, behält nur die Punkte, die Endanschläge und Schutzgrenzen zulassen, und fährt sie an.

Hinein:        Höhe z, Feldwinkel (0° = +x, gegen die Uhr, um die Drehachse), Radien oder Schrittweite;
               Treiber (Simulation oder Arm); mit --kamera die C270 über dem A4-Feld
Verarbeitung:  Raster planen (je Winkel kleinster und größter erreichbarer Radius, Schritt --dr);
               Schlangenlinie: Winkel aufsteigend, Radius abwechselnd nach außen und innen; je Punkt
               über Transithöhe anfahren, absenken, ruhen lassen, mit der Kamera Marker 10 per solvePnP
               messen (Spitze = Markermitte + d_tip radial), wieder anheben; am Ende Ruhestellung
Heraus:        Tabelle im Terminal, CSV und Map (JSON) data/kreisscheibe_<zeit>.csv/.json, Fotos und mit
               --video ein MP4 daneben, Bild plots/kreisscheibe_<zeit>.pdf/.svg
Beispiel:      python3 -m experiments.kreisscheibe                                  # nur planen
               python3 -m experiments.kreisscheibe --fahren                         # Simulation
               python3 -m experiments.kreisscheibe --driver waveshare_4dof --fahren --kamera
               python3 -m experiments.kreisscheibe --z 55 --winkel 60 90 120 --dr 10 --fahren

Vor --fahren am Arm: Netzteil 12,0 V / 1,4 A, Ausgang ein; Konsole, `pio device monitor` und andere
Kameraprogramme geschlossen; Tisch im Ring frei (oder Kegel bewusst stehen lassen); Hand an der Taste
„Output“. Strg+C sendet SPERREN (Arm kraftlos).
"""

from __future__ import annotations

import argparse
import csv
import json
import threading
from dataclasses import dataclass, field, replace
from datetime import datetime
import math
from pathlib import Path
import sys
import time
from typing import Optional

import numpy as np

from drivers.waveshare_4dof import SerialConfig, Waveshare4DOFArm, Waveshare4DOFConfig

STANDARD_WINKEL_GRAD = tuple(float(w) for w in range(0, 181, 15))  # [gewählt] 3 Uhr … 9 Uhr
SUCHBEREICH_MM = (60.0, 240.0)  # [gewählt] Radien, in denen nach erreichbaren Punkten gesucht wird
SPALTEN = (
    "nr", "winkel_grad", "radius_mm", "x_soll_mm", "y_soll_mm", "z_soll_mm", "dreh_us", "links_us",
    "rechts_us", "gefahren", "x_marker_mm", "y_marker_mm", "z_marker_mm", "kippung_grad", "x_ist_mm",
    "y_ist_mm", "r_ist_mm", "fehler_radial_mm", "fehler_tangential_mm", "fehler_mm", "bilder", "bemerkung",
)


@dataclass
class Rasterpunkt:
    nr: int
    winkel_grad: float
    radius_mm: float
    x_mm: float
    y_mm: float
    z_mm: float
    pulse: tuple[float, float, float]
    gefahren: bool = False
    messung: dict[str, float] = field(default_factory=dict)
    bemerkung: str = ""

    def zeile(self) -> list[str]:
        m = self.messung
        werte = [m.get(k) for k in ("x_marker", "y_marker", "z_marker", "kippung", "x_ist", "y_ist", "r_ist",
                                    "radial", "tangential", "fehler")]
        return [str(self.nr), f"{self.winkel_grad:.1f}", f"{self.radius_mm:.1f}", f"{self.x_mm:.1f}",
                f"{self.y_mm:.1f}", f"{self.z_mm:.1f}", *(f"{u:.0f}" for u in self.pulse),
                "ja" if self.gefahren else "nein", *("" if w is None else f"{w:.2f}" for w in werte),
                str(int(m.get("bilder", 0))) if m else "", self.bemerkung]


def ort_polar(achse: tuple[float, float], winkel_grad: float, radius_mm: float) -> tuple[float, float]:
    w = math.radians(winkel_grad)
    return achse[0] + radius_mm * math.cos(w), achse[1] + radius_mm * math.sin(w)


def radiusbereich(arm: Waveshare4DOFArm, winkel_grad: float, z_mm: float,
                  schritt_mm: float = 0.5) -> Optional[tuple[float, float]]:
    """Kleinster und größter erreichbarer Radius bei diesem Winkel (Endanschläge + Schutzgrenzen)."""
    achse = arm.cfg.kinematics.drehachse_mm
    treffer = [r for r in np.arange(SUCHBEREICH_MM[0], SUCHBEREICH_MM[1] + 1e-9, schritt_mm)
               if arm.is_reachable(*ort_polar(achse, winkel_grad, float(r)), z_mm)]
    return (float(min(treffer)), float(max(treffer))) if treffer else None


def plane_raster(arm: Waveshare4DOFArm, winkel: list[float], z_mm: float, dr_mm: float,
                 radien: Optional[list[float]] = None) -> tuple[list[Rasterpunkt], dict[float, Optional[tuple]]]:
    """Rasterpunkte in Fahrreihenfolge (Schlangenlinie) und der Radiusbereich je Winkel."""
    achse = arm.cfg.kinematics.drehachse_mm
    punkte: list[Rasterpunkt] = []
    bereiche: dict[float, Optional[tuple]] = {}
    for i, w in enumerate(sorted(winkel)):
        bereich = radiusbereich(arm, w, z_mm)
        bereiche[w] = bereich
        if radien is not None:
            kandidaten = sorted(radien)
        elif bereich is None:
            continue
        else:
            r0, r1 = bereich
            anzahl = max(1, int(math.floor((r1 - r0) / dr_mm + 1e-9)))
            rest = (r1 - r0) - anzahl * dr_mm  # Raster mittig in den Bereich legen
            kandidaten = [r0 + rest / 2.0 + k * dr_mm for k in range(anzahl + 1)]
        if i % 2 == 1:
            kandidaten = kandidaten[::-1]
        for r in kandidaten:
            x, y = ort_polar(achse, w, r)
            if not arm.is_reachable(x, y, z_mm):
                continue
            p = arm.inverse_kinematics_us(x, y, z_mm)
            assert p is not None
            punkte.append(Rasterpunkt(len(punkte) + 1, w, r, x, y, z_mm, (p.dreh_us, p.links_us, p.rechts_us)))
    return punkte, bereiche


class Kameramessung:
    """Marker 10 per solvePnP; Spitze = Markermitte + d_tip radial (siehe experiments/hand_messung.py)."""

    def __init__(self, config_pfad: str, achse: tuple[float, float], kante_mm: float, bilder: int,
                 video_pfad: Optional[Path] = None):
        import cv2

        from experiments.hand_messung import kameramatrix, kamerapose
        from vision.calibration import VisionCalibrationConfig, create_aruco_detector, detect_aruco_markers

        self.cv2 = cv2
        self.detect = detect_aruco_markers
        self.cfg = VisionCalibrationConfig.from_yaml(config_pfad)
        self.achse = np.asarray(achse, dtype=float)
        self.kante_mm = kante_mm
        self.bilder = bilder
        self.detektor, _ = create_aruco_detector(self.cfg.aruco_dict)
        self.kamera = cv2.VideoCapture(self.cfg.camera_index)
        if not self.kamera.isOpened():
            raise RuntimeError("Kamera lässt sich nicht öffnen (läuft noch ein anderes Kameraprogramm?).")
        self.kamera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        for _ in range(60):
            ok, bild = self.kamera.read()
            if not ok:
                continue
            try:
                self.K = kameramatrix(bild.shape[1], bild.shape[0])
                self.R, self.t = kamerapose(self.detect(bild, self.detektor), self.cfg, self.K)
                break
            except ValueError:
                time.sleep(0.05)
        else:
            raise RuntimeError("Die Passmarken 0..3 sind nicht zu sehen.")
        kam = -self.R.T @ self.t
        print(f"Kamera bei ({kam[0]:.1f} | {kam[1]:.1f} | {kam[2]:.1f}) mm", flush=True)
        # Lesethread: liest ununterbrochen, schreibt das Video und hält das neueste Bild bereit
        self._sperre = threading.Condition()
        self._bild: Optional[np.ndarray] = None
        self._zaehler = 0
        self._laeuft = True
        self._video = None
        if video_pfad is not None:
            h, w = bild.shape[:2]
            self._video = cv2.VideoWriter(str(video_pfad), cv2.VideoWriter_fourcc(*"mp4v"), 15.0, (w, h))
            self.video_pfad = video_pfad
        self._thread = threading.Thread(target=self._lesen, daemon=True)
        self._thread.start()

    def _lesen(self) -> None:
        while self._laeuft:
            ok, bild = self.kamera.read()
            if not ok:
                time.sleep(0.01)
                continue
            if self._video is not None:
                self._video.write(bild)
            with self._sperre:
                self._bild = bild
                self._zaehler += 1
                self._sperre.notify_all()

    def naechstes_bild(self, timeout_s: float = 1.0) -> Optional[np.ndarray]:
        with self._sperre:
            alt = self._zaehler
            self._sperre.wait_for(lambda: self._zaehler > alt, timeout=timeout_s)
            return self._bild if self._zaehler > alt else None

    def messen(self, soll_xy: tuple[float, float], ordner: Optional[Path], nr: int) -> dict[str, float]:
        from experiments.hand_messung import marker_pose

        for _ in range(2):  # Bilder aus der Fahrt verwerfen
            self.naechstes_bild()
        proben, bild = [], None
        for _ in range(self.bilder * 3):
            bild = self.naechstes_bild()
            if bild is None:
                continue
            erkannt = self.detect(bild, self.detektor)
            if self.cfg.gripper_marker_id in erkannt:
                proben.append(marker_pose(erkannt[self.cfg.gripper_marker_id], self.kante_mm, self.K, self.R, self.t))
            if len(proben) >= self.bilder:
                break
        if ordner is not None and bild is not None:
            self.cv2.imwrite(str(ordner / f"punkt_{nr:03d}.jpg"), bild)
        if not proben:
            return {}
        mx = float(np.mean([p["x"] for p in proben]))
        my = float(np.mean([p["y"] for p in proben]))
        radial = np.array([mx, my]) - self.achse
        e_r = radial / max(float(np.linalg.norm(radial)), 1e-9)
        ist = np.array([mx, my]) + self.cfg.d_tip_mm * e_r
        soll = np.asarray(soll_xy, dtype=float)
        e_soll = (soll - self.achse) / np.linalg.norm(soll - self.achse)
        e_tan = np.array([-e_soll[1], e_soll[0]])
        d = ist - soll
        return {"x_marker": mx, "y_marker": my, "z_marker": float(np.mean([p["h"] for p in proben])),
                "kippung": float(np.mean([p["kippung"] for p in proben])), "x_ist": float(ist[0]),
                "y_ist": float(ist[1]), "r_ist": float(np.linalg.norm(ist - self.achse)),
                "radial": float(d @ e_soll), "tangential": float(d @ e_tan), "fehler": float(np.linalg.norm(d)),
                "bilder": float(len(proben))}

    def schliessen(self) -> None:
        self._laeuft = False
        self._thread.join(timeout=2.0)
        if self._video is not None:
            self._video.release()
        self.kamera.release()


class ArmFolgtNicht(RuntimeError):
    """Die Kamera sieht die Spitze weit neben dem Soll: Gelenk klemmt, Hebel rutscht oder Kabel lose."""


def fahre_raster(arm: Waveshare4DOFArm, punkte: list[Rasterpunkt], z_safe_mm: float, speed: float,
                 pause_s: float, kamera: Optional[Kameramessung], foto_ordner: Optional[Path],
                 direkt: bool, max_fehler_mm: float = 30.0) -> None:
    """Fährt die Punkte an; mit direkt=True innerhalb eines Winkels ohne Zwischenhub.

    Wächter: Liegt die Spitze laut Kamera mehr als `max_fehler_mm` neben dem Soll, folgt der Arm den
    Pulsen nicht (open loop, die Firmware meldet trotzdem HALT ZIEL) -> ArmFolgtNicht."""
    letzter_winkel: Optional[float] = None
    for p in punkte:
        neuer_winkel = p.winkel_grad != letzter_winkel
        if neuer_winkel or not direkt:
            if not arm.move_to(p.x_mm, p.y_mm, z_safe_mm, speed=speed):
                p.bemerkung = f"Transithöhe: {arm.letzter_fehler}"
                break
        if not arm.move_to(p.x_mm, p.y_mm, p.z_mm, speed=speed):
            p.bemerkung = f"Absenken: {arm.letzter_fehler}"
            break
        p.gefahren = True
        if pause_s > 0:
            time.sleep(pause_s)
        if kamera is not None:
            p.messung = kamera.messen((p.x_mm, p.y_mm), foto_ordner, p.nr)
            if not p.messung:
                p.bemerkung = "Marker 10 nicht gesehen"
            elif p.messung["fehler"] > max_fehler_mm:
                p.bemerkung = f"Wächter: {p.messung['fehler']:.0f} mm neben dem Soll"
                zeige_punkt(p)
                raise ArmFolgtNicht(f"Punkt {p.nr}: Spitze {p.messung['fehler']:.0f} mm neben dem Soll "
                                    f"(Grenze {max_fehler_mm:.0f} mm) - Arm folgt den Pulsen nicht")
        zeige_punkt(p)
        letzter_winkel = p.winkel_grad
        naechster = punkte[p.nr] if p.nr < len(punkte) else None
        if not direkt or naechster is None or naechster.winkel_grad != p.winkel_grad:
            if not arm.move_to(p.x_mm, p.y_mm, z_safe_mm, speed=speed):
                p.bemerkung = f"Anheben: {arm.letzter_fehler}"
                break


def zeige_punkt(p: Rasterpunkt) -> None:
    m = p.messung
    text = (f"Ist ({m['x_ist']:.1f} | {m['y_ist']:.1f}) mm, radial {m['radial']:+.1f}, tangential "
            f"{m['tangential']:+.1f}, Marker z {m['z_marker']:.1f} mm") if m else p.bemerkung
    print(f"{p.nr:3d}  {p.winkel_grad:6.1f}°  R {p.radius_mm:6.1f}  Soll ({p.x_mm:6.1f} | {p.y_mm:6.1f} | "
          f"{p.z_mm:4.1f})  µs {p.pulse[0]:.0f}/{p.pulse[1]:.0f}/{p.pulse[2]:.0f}  {text}", flush=True)


def schreibe_csv(punkte: list[Rasterpunkt], pfad: Path) -> None:
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with pfad.open("w", newline="", encoding="utf-8") as datei:
        w = csv.writer(datei, delimiter=";")
        w.writerow(SPALTEN)
        for p in punkte:
            w.writerow(p.zeile())


def schreibe_karte(punkte: list[Rasterpunkt], bereiche: dict[float, Optional[tuple]],
                   achse: tuple[float, float], args: argparse.Namespace, pfad: Path) -> Path:
    """Map der Kreisscheibe: je Winkel Soll-Radiusbereich und, falls gemessen, Ist-Radien der Spitze."""
    winkel = []
    for w, b in bereiche.items():
        eigene = [p for p in punkte if p.winkel_grad == w]
        ist = [p.messung["r_ist"] for p in eigene if p.messung]
        winkel.append({
            "winkel_grad": w,
            "r_soll_min_mm": None if b is None else round(b[0], 1),
            "r_soll_max_mm": None if b is None else round(b[1], 1),
            "punkte_gefahren": sum(p.gefahren for p in eigene),
            "r_ist_min_mm": round(min(ist), 1) if ist else None,
            "r_ist_max_mm": round(max(ist), 1) if ist else None,
        })
    daten = {
        "erstellt": datetime.now().isoformat(timespec="seconds"),
        "treiber": args.driver, "z_mm": args.z, "dr_mm": args.dr, "drehachse_mm": list(achse),
        "kamera": bool(args.kamera), "marker_kante_mm": args.marker_kante,
        "winkel": winkel,
        "punkte": [dict(zip(SPALTEN, p.zeile())) for p in punkte],
    }
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")
    return pfad


def zeichne(punkte: list[Rasterpunkt], bereiche: dict[float, Optional[tuple]], achse: tuple[float, float],
            z_mm: float, stamm: Path) -> tuple[Path, Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from templates.din_plot_template import apply_din_tufte_style, german_decimal_formatter, save_vector

    apply_din_tufte_style()
    fig, ax = plt.subplots(figsize=(7.0, 5.0))
    ax.add_patch(plt.Rectangle((-148.5, -20.0), 297.0, 210.0, fill=False, lw=0.8, ls=":", color="0.5"))
    for w, b in bereiche.items():
        if b is not None:
            (x0, y0), (x1, y1) = ort_polar(achse, w, b[0]), ort_polar(achse, w, b[1])
            ax.plot([x0, x1], [y0, y1], color="0.8", lw=4, solid_capstyle="round", zorder=1)
    ax.scatter([p.x_mm for p in punkte], [p.y_mm for p in punkte], s=14, facecolors="none",
               edgecolors="#0072B2", label="Soll", zorder=3)
    gemessen = [p for p in punkte if p.messung]
    if gemessen:
        ax.scatter([p.messung["x_ist"] for p in gemessen], [p.messung["y_ist"] for p in gemessen], s=10,
                   marker="x", color="#D55E00", label="Ist (Kamera)", zorder=4)
    ax.plot(*achse, marker="+", color="0.2", ms=10)
    ax.annotate("Drehachse", achse, textcoords="offset points", xytext=(6, -12), fontsize=8)
    ax.set_aspect("equal")
    ax.set_xlabel("x in mm")
    ax.set_ylabel("y in mm")
    ax.xaxis.set_major_formatter(german_decimal_formatter(0))
    ax.yaxis.set_major_formatter(german_decimal_formatter(0))
    ax.set_title(f"Kreisscheibe Stufe 0 bei z = {z_mm:.0f} mm".replace(".", ","))
    ax.legend(loc="upper right", frameon=False)
    pfade = save_vector(fig, stamm)
    plt.close(fig)
    return pfade


def main(argumente: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Kreisscheibe um die Drehachse anfahren (Polarraster)")
    parser.add_argument("--driver", choices=["mock_4dof", "waveshare_4dof"], default="mock_4dof")
    parser.add_argument("--config", default="config/waveshare_4dof.yaml")
    parser.add_argument("--z", type=float, default=16.0, help="Höhe des Rasters in mm (Greifhöhe 16)")
    parser.add_argument("--z-safe", type=float, default=55.0, help="Transithöhe in mm")
    parser.add_argument("--winkel", type=float, nargs="+", default=list(STANDARD_WINKEL_GRAD),
                        help="Feldwinkel in Grad (0° = +x)")
    parser.add_argument("--dr", type=float, default=3.0, help="Radiusschritt in mm")
    parser.add_argument("--radien", type=float, nargs="+", default=None, help="feste Radien statt --dr")
    parser.add_argument("--speed", type=float, default=0.5, help="0..1; 0,5 = 100 µs/s")
    parser.add_argument("--pause", type=float, default=0.5, help="Ruhezeit je Punkt in s vor der Messung")
    parser.add_argument("--direkt", action="store_true", help="innerhalb eines Winkels ohne Zwischenhub fahren")
    parser.add_argument("--fahren", action="store_true", help="Punkte anfahren (sonst nur planen)")
    parser.add_argument("--kamera", action="store_true", help="jeden Punkt mit der C270 messen (nur am Arm)")
    parser.add_argument("--marker-kante", type=float, default=14.51, help="wirksame Kante von Marker 10 in mm")
    parser.add_argument("--bilder", type=int, default=10, help="Kamerabilder je Punkt")
    parser.add_argument("--out", default=None, help="Dateistamm (Standard data/kreisscheibe_<zeit>)")
    parser.add_argument("--video", action="store_true", help="mit --kamera den ganzen Lauf als MP4 aufzeichnen")
    parser.add_argument("--max-fehler", type=float, default=30.0,
                        help="Wächter: Abbruch mit SPERREN, wenn die Spitze weiter als so viele mm neben dem Soll liegt")
    parser.add_argument("--kein-plot", action="store_true")
    args = parser.parse_args(argumente)

    if args.kamera and args.driver == "mock_4dof":
        parser.error("--kamera misst den echten Arm; mit --driver mock_4dof ergibt das keinen Sinn.")

    cfg = Waveshare4DOFConfig.from_yaml(args.config)
    if args.driver == "mock_4dof":
        cfg = replace(cfg, serial=SerialConfig(simulated_serial=True))
    arm = Waveshare4DOFArm(cfg)
    achse = cfg.kinematics.drehachse_mm
    stempel = datetime.now().strftime("%Y%m%d_%H%M%S")
    stamm = Path(args.out or f"data/kreisscheibe_{stempel}")

    kamera: Optional[Kameramessung] = None
    foto_ordner: Optional[Path] = None
    if args.fahren:
        if args.kamera:
            foto_ordner = stamm.parent / (stamm.name + "_fotos")
            foto_ordner.mkdir(parents=True, exist_ok=True)
            video = stamm.parent / (stamm.name + ".mp4") if args.video else None
            kamera = Kameramessung(args.config, achse, args.marker_kante, args.bilder, video)
        arm.connect()  # Endanschläge aus HILFE, FREIGABE, Achse 1 auf Ruhe

    try:
        punkte, bereiche = plane_raster(arm, args.winkel, args.z, args.dr, args.radien)
        for w, b in bereiche.items():
            print(f"{w:6.1f}°: " + (f"R {b[0]:.1f} … {b[1]:.1f} mm" if b else "nicht erreichbar"))
        print(f"{len(punkte)} Punkte bei z = {args.z:.0f} mm", flush=True)
        if args.fahren:
            try:
                fahre_raster(arm, punkte, args.z_safe, args.speed, args.pause, kamera, foto_ordner, args.direkt,
                             args.max_fehler)
            except KeyboardInterrupt:
                arm.emergency_stop()
                print("\nStrg+C: Arm gesperrt (SPERREN).")
            except ArmFolgtNicht as exc:
                arm.emergency_stop()
                print(f"\nAbbruch, Arm gesperrt (SPERREN): {exc}")
            else:
                arm.home()
        else:
            for p in punkte:
                zeige_punkt(p)
    finally:
        if args.fahren:
            arm.disconnect()
        if kamera is not None:
            kamera.schliessen()

    csv_pfad = stamm.with_suffix(".csv")
    schreibe_csv(punkte, csv_pfad)
    print(f"CSV: {csv_pfad}")
    karte = schreibe_karte(punkte, bereiche, achse, args, stamm.with_suffix(".json"))
    print(f"Map: {karte}")
    if kamera is not None and kamera._video is not None:
        print(f"Video: {kamera.video_pfad}")
    gemessen = [p.messung for p in punkte if p.messung]
    if gemessen:
        f = np.array([m["fehler"] for m in gemessen])
        print(f"Kamera: {len(gemessen)} Punkte, Fehler Mittel {f.mean():.1f} mm, größter {f.max():.1f} mm; "
              f"radial Mittel {np.mean([m['radial'] for m in gemessen]):+.1f} mm")
    if not args.kein_plot and punkte:
        pdf, _svg = zeichne(punkte, bereiche, achse, args.z,
                            Path("plots") / stamm.name if args.out is None else stamm)
        print(f"Bild: {pdf}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
