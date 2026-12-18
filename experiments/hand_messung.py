"""Kamera misst den Greifer, während der stromlose Arm von Hand geführt und gehalten wird.

Hinein:        Kamerabild der C270 (A4-Feld mit Passmarken 0..3, Greifermarker 10 mit 15 mm Kante),
               Werte aus `config/waveshare_4dof.yaml` → `vision_calibration` und `kinematics`
Verarbeitung:  Homographie aus den Passmarken (einmal am Anfang, Drift laufend geprüft); je Bild die
               Ecken von Marker 10 auf der Tischebene. Lage im Raum per solvePnP: Kamerapose aus den
               Passmarken (Brennweite aus 55° Bilddiagonale), Marker 10 mit IPPE_SQUARE → Mitte (x, y, z)
               und Kippung gegen den Tisch. Ruht der Marker `--ruhe-s` lang innerhalb `--ruhe-mm`, wird ein
               Haltepunkt gespeichert (Mittel über das Fenster, Foto); der nächste erst nach Bewegung
Heraus:        Zeilen im Terminal, CSV `data/hand_messung_<zeit>.csv`, Fotos im gleichnamigen Ordner
Beispiel:      python3 -m experiments.hand_messung --dauer 600
Ende:          nach `--dauer` s, mit Strg+C oder wenn die Datei `data/hand_messung.stop` existiert

Grenzen [gemessen 2026-12-12]: x und y auf etwa 0,5 mm; die Höhe nur auf etwa ±10 mm, weil Marker 10
im Bild nur etwa 40 px groß ist (1 px an den Ecken ≈ 12 mm Höhe). Bezug: Marker von Hand 55 mm hoch,
solvePnP 45–50 mm. Die Kante von Marker 10 ist 14,77 mm (Messschieber), nicht die gedruckten 15 mm;
die Ecken werden im Bild etwas zu weit außen erkannt, deshalb rechnet das Programm mit der an zwei
Bezugshöhen geeichten wirksamen Kante 14,51 mm (Rest etwa ±1 mm an den Bezugspunkten).
"""

from __future__ import annotations

import argparse
import csv
from collections import deque
from datetime import datetime
import math
from pathlib import Path
import sys
import time

import cv2
import numpy as np

from drivers.waveshare_4dof import Waveshare4DOFConfig
from vision.calibration import (
    VisionCalibrationConfig,
    compute_homography_from_markers,
    create_aruco_detector,
    detect_aruco_markers,
    pixel_to_world_mm,
)

SPALTEN = ("nr", "zeit", "bilder", "x_marker_mm", "y_marker_mm", "h_marker_mm", "x_spitze_mm", "y_spitze_mm",
           "r_spitze_mm", "feldwinkel_grad", "streuung_mm", "kippung_grad", "drift_mm", "foto")
FOV_DIAGONAL_GRAD = 55.0  # [gewählt] passt zu den Höhenmessungen von Hand (53,8..54,6°); Logitech nennt 60° bzw. 30° ohne Bezugsrichtung (Stückliste). Kamerapose damit 521 mm, von Hand 530 mm


def kameramatrix(breite: int, hoehe: int) -> np.ndarray:
    f = math.hypot(breite, hoehe) / 2.0 / math.tan(math.radians(FOV_DIAGONAL_GRAD / 2.0))
    return np.array([[f, 0.0, breite / 2.0], [0.0, f, hoehe / 2.0], [0.0, 0.0, 1.0]])


def kamerapose(erkannt: dict[int, np.ndarray], cfg: VisionCalibrationConfig, K: np.ndarray,
               kante_brett_mm: float = 30.0) -> tuple[np.ndarray, np.ndarray]:
    """Rotation und Translation Tisch → Kamera aus den Passmarken (Ecken TL, TR, BR, BL; y vom Arm weg)."""
    a = kante_brett_mm / 2.0
    obj, pix = [], []
    for i, (x, y) in cfg.board_corner_coords_mm.items():
        if i in erkannt:
            obj += [[x - a, y + a, 0.0], [x + a, y + a, 0.0], [x + a, y - a, 0.0], [x - a, y - a, 0.0]]
            pix += list(erkannt[i])
    if len(obj) < 12:
        raise ValueError("zu wenige Passmarken")
    ok, rv, tv = cv2.solvePnP(np.float32(obj), np.float32(pix), K, np.zeros(5))
    R, _ = cv2.Rodrigues(rv)
    return R, tv.reshape(3)


def marker_pose(ecken_px: np.ndarray, kante_mm: float, K: np.ndarray, R: np.ndarray,
                t: np.ndarray) -> dict[str, float]:
    """Mitte von Marker 10 in Tischkoordinaten (x, y, z) und Kippung gegen den Tisch."""
    a = kante_mm / 2.0
    obj = np.float32([[-a, a, 0], [a, a, 0], [a, -a, 0], [-a, -a, 0]])
    ok, rvs, tvs, fehler = cv2.solvePnPGeneric(obj, np.float32(ecken_px), K, np.zeros(5),
                                               flags=cv2.SOLVEPNP_IPPE_SQUARE)
    rm, tm = rvs[0], tvs[0]  # Lösungen nach Rückprojektionsfehler sortiert
    Rm, _ = cv2.Rodrigues(rm)
    p = R.T @ (tm.reshape(3) - t)
    n = R.T @ (Rm @ np.array([0.0, 0.0, 1.0]))
    return {"x": float(p[0]), "y": float(p[1]), "h": float(p[2]),
            "kippung": math.degrees(math.acos(min(1.0, abs(float(n[2])))))}


def main(argumente: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Greifer per Kamera messen, während der Arm von Hand gehalten wird")
    parser.add_argument("--config", default="config/waveshare_4dof.yaml")
    parser.add_argument("--kamera", type=int, default=None, help="Kameraindex (Standard aus der Config)")
    parser.add_argument("--marker-kante", type=float, default=14.51,
                        help="wirksame Kante von Marker 10 in mm: Messschieber 14,77 mm, an zwei Höhen von Hand "
                             "(55 und 52 mm) auf 14,51 mm geeicht [gemessen 2026-12-12]")
    parser.add_argument("--dauer", type=float, default=600.0, help="Laufzeit in s")
    parser.add_argument("--ruhe-s", type=float, default=1.5, help="so lange muss der Marker ruhen")
    parser.add_argument("--ruhe-mm", type=float, default=0.8, help="erlaubte Bewegung beim Ruhen (Spanne)")
    parser.add_argument("--neu-mm", type=float, default=5.0, help="Mindestweg bis zum nächsten Haltepunkt")
    args = parser.parse_args(argumente)

    cfg = VisionCalibrationConfig.from_yaml(args.config)
    ax, ay = Waveshare4DOFConfig.from_yaml(args.config).kinematics.drehachse_mm
    stempel = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_pfad = Path(f"data/hand_messung_{stempel}.csv")
    foto_ordner = Path(f"data/hand_messung_{stempel}")
    foto_ordner.mkdir(parents=True, exist_ok=True)
    stopp_datei = Path("data/hand_messung.stop")
    stopp_datei.unlink(missing_ok=True)

    detektor, _ = create_aruco_detector(cfg.aruco_dict)
    kamera = cv2.VideoCapture(cfg.camera_index if args.kamera is None else args.kamera)
    if not kamera.isOpened():
        print("Kamera lässt sich nicht öffnen.", file=sys.stderr)
        return 1
    kamera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    H = None
    for _ in range(60):
        ok, bild = kamera.read()
        if ok:
            try:
                H, fehler = compute_homography_from_markers(detect_aruco_markers(bild, detektor),
                                                            cfg.board_corner_coords_mm)
                break
            except ValueError:
                pass
        time.sleep(0.05)
    if H is None:
        print("Die vier Passmarken sind nicht zu sehen.", file=sys.stderr)
        return 1
    K = kameramatrix(bild.shape[1], bild.shape[0])
    R_kam, t_kam = kamerapose(detect_aruco_markers(bild, detektor), cfg, K)
    kam = -R_kam.T @ t_kam
    print(f"Homographie: Rückprojektionsfehler {fehler:.2f} mm; Drehachse ({ax:.1f} | {ay:.1f}) mm; "
          f"Kamera ({kam[0]:.1f} | {kam[1]:.1f} | {kam[2]:.1f}) mm", flush=True)

    fenster: deque[tuple[float, dict[str, float]]] = deque()
    letzter_halt: np.ndarray | None = None
    nr = 0
    start = letzte_ausgabe = time.monotonic()
    drift = math.nan
    with csv_pfad.open("w", newline="", encoding="utf-8") as datei:
        schreiber = csv.writer(datei, delimiter=";")
        schreiber.writerow(SPALTEN)
        try:
            while time.monotonic() - start < args.dauer and not stopp_datei.exists():
                ok, bild = kamera.read()
                if not ok:
                    continue
                jetzt = time.monotonic()
                erkannt = detect_aruco_markers(bild, detektor)
                abweichungen = [float(np.linalg.norm(pixel_to_world_mm(erkannt[i].mean(axis=0, keepdims=True), H)[0]
                                                     - np.asarray(soll)))
                                for i, soll in cfg.board_corner_coords_mm.items() if i in erkannt]
                if abweichungen:
                    drift = float(np.mean(abweichungen))
                if cfg.gripper_marker_id not in erkannt:
                    fenster.clear()
                    if jetzt - letzte_ausgabe > 2.0:
                        print("  Marker 10 nicht im Bild", flush=True)
                        letzte_ausgabe = jetzt
                    continue
                m = marker_pose(erkannt[cfg.gripper_marker_id], args.marker_kante, K, R_kam, t_kam)
                fenster.append((jetzt, m))
                while fenster and jetzt - fenster[0][0] > args.ruhe_s:
                    fenster.popleft()
                if jetzt - letzte_ausgabe > 1.0:
                    print(f"  Marker ({m['x']:7.1f} | {m['y']:6.1f}) mm, Höhe {m['h']:5.1f} mm, Kippung {m['kippung']:4.1f}°",
                      flush=True)
                    letzte_ausgabe = jetzt
                pts = np.array([[f["x"], f["y"]] for _, f in fenster])
                if len(fenster) < 8 or jetzt - fenster[0][0] < 0.9 * args.ruhe_s:
                    continue
                if float(np.max(np.ptp(pts, axis=0))) > args.ruhe_mm:
                    continue
                mitte = pts.mean(axis=0)
                if letzter_halt is not None and float(np.linalg.norm(mitte - letzter_halt)) < args.neu_mm:
                    continue
                # Haltepunkt
                nr += 1
                letzter_halt = mitte
                h = float(np.mean([f["h"] for _, f in fenster]))
                # Ohne Handgelenk zeigt der Greifer waagerecht immer radial von der Drehachse weg;
                # die Markerecken taugen dafür nicht (Marker 10 ist um 90° gedreht aufgeklebt).
                radial = np.array([mitte[0] - ax, mitte[1] - ay])
                spitze = mitte + cfg.d_tip_mm * radial / max(float(np.linalg.norm(radial)), 1e-9)
                r = float(math.hypot(spitze[0] - ax, spitze[1] - ay))
                winkel = math.degrees(math.atan2(spitze[1] - ay, spitze[0] - ax))
                streuung = float(np.mean(np.linalg.norm(pts - mitte, axis=1)))
                kipp = float(np.mean([f["kippung"] for _, f in fenster]))
                foto = foto_ordner / f"halt_{nr:02d}.jpg"
                cv2.imwrite(str(foto), bild)
                schreiber.writerow([nr, datetime.now().strftime("%H:%M:%S"), len(fenster), f"{mitte[0]:.1f}",
                                    f"{mitte[1]:.1f}", f"{h:.1f}", f"{spitze[0]:.1f}", f"{spitze[1]:.1f}", f"{r:.1f}",
                                    f"{winkel:.1f}", f"{streuung:.2f}", f"{kipp:.1f}", f"{drift:.2f}", str(foto)])
                datei.flush()
                print(f"HALT {nr}: Marker ({mitte[0]:.1f} | {mitte[1]:.1f}) mm, Höhe {h:.1f} mm; "
                      f"Spitze ({spitze[0]:.1f} | {spitze[1]:.1f}) mm, R = {r:.1f} mm, {winkel:.1f}°; "
                      f"Streuung {streuung:.2f} mm, Kippung {kipp:.1f}°, Drift {drift:.2f} mm", flush=True)
        except KeyboardInterrupt:
            pass
    kamera.release()
    print(f"Ende: {nr} Haltepunkte, CSV {csv_pfad}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
