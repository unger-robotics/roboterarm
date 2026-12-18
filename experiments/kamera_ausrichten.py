"""Live-Bild der C270 zum Ausrichten über dem A4-Feld und dem Sockel des Arms.

Hinein:        Kamerabild; Passmarken 0..3 und Drehachse aus `config/waveshare_4dof.yaml`
Verarbeitung:  je Bild Homographie aus den sichtbaren Passmarken (alle vier nötig), daraus Linien auf
               dem Tisch ins Bild: Grundlinie y = 0, Ziellinie y = --ziel-y (Standard −80 mm),
               Drehachse und die Kreise R = 126 und 199 mm um sie (3 Uhr bis 9 Uhr)
Heraus:        Fenster mit Bild und Anzeige; Ende mit Taste q, Esc oder Datei data/kamera_ausrichten.stop;
               beim Ende ein Standbild data/kamera_ausrichten.jpg und die Abdeckung im Terminal
Beispiel:      python3 -m experiments.kamera_ausrichten
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
import sys

import cv2
import numpy as np

from drivers.waveshare_4dof import Waveshare4DOFConfig
from vision.calibration import (
    VisionCalibrationConfig,
    compute_homography_from_markers,
    create_aruco_detector,
    detect_aruco_markers,
    world_mm_to_pixel,
)


def linie(bild: np.ndarray, H: np.ndarray, punkte_mm: list[tuple[float, float]], farbe: tuple[int, int, int],
          dicke: int = 2) -> None:
    px = world_mm_to_pixel(np.asarray(punkte_mm, dtype=float), H).astype(np.int32)
    cv2.polylines(bild, [px.reshape(-1, 1, 2)], False, farbe, dicke, cv2.LINE_AA)


def main(argumente: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Kamera über dem Feld ausrichten (Live-Bild mit Hilfslinien)")
    parser.add_argument("--config", default="config/waveshare_4dof.yaml")
    parser.add_argument("--ziel-y", type=float, default=-80.0, help="so weit unter die Grundlinie soll das Bild reichen")
    args = parser.parse_args(argumente)

    cfg = VisionCalibrationConfig.from_yaml(args.config)
    ax, ay = Waveshare4DOFConfig.from_yaml(args.config).kinematics.drehachse_mm
    detektor, _ = create_aruco_detector(cfg.aruco_dict)
    kamera = cv2.VideoCapture(cfg.camera_index)
    kamera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    stopp = Path("data/kamera_ausrichten.stop")
    stopp.unlink(missing_ok=True)
    fenster = "Kamera ausrichten (q = Ende)"
    H, bild, abdeckung = None, None, ""
    while not stopp.exists():
        ok, bild = kamera.read()
        if not ok:
            continue
        erkannt = detect_aruco_markers(bild, detektor)
        sichtbar = [i for i in cfg.board_corner_coords_mm if i in erkannt]
        anzeige = bild.copy()
        try:
            H, _ = compute_homography_from_markers(erkannt, cfg.board_corner_coords_mm)
        except ValueError:
            H = None
        if H is not None:
            Hi = np.linalg.inv(H)
            ecken = cv2.perspectiveTransform(np.array([[[640.0, 719.0], [640.0, 0.0]]]), Hi)[0]
            unten_y, oben_y = float(ecken[0][1]), float(ecken[1][1])
            linie(anzeige, H, [(-200.0, 0.0), (200.0, 0.0)], (0, 200, 0))
            linie(anzeige, H, [(-200.0, args.ziel_y), (200.0, args.ziel_y)], (0, 140, 255))
            for r in (126.0, 199.0):
                bogen = [(ax + r * math.cos(math.radians(w)), ay + r * math.sin(math.radians(w))) for w in range(0, 181, 3)]
                linie(anzeige, H, bogen, (255, 160, 0), 1)
            c = world_mm_to_pixel(np.array([[ax, ay]]), H)[0].astype(int)
            cv2.drawMarker(anzeige, tuple(int(v) for v in c), (0, 0, 255), cv2.MARKER_CROSS, 24, 2)
            gut = unten_y <= args.ziel_y and oben_y >= 180.0 and len(sichtbar) == 4
            abdeckung = (f"Bild unten y = {unten_y:.0f} mm (Ziel <= {args.ziel_y:.0f}), oben y = {oben_y:.0f} mm "
                         f"(Ziel >= 180); Passmarken {len(sichtbar)}/4")
            farbe = (0, 180, 0) if gut else (0, 0, 230)
            cv2.putText(anzeige, abdeckung, (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, farbe, 2, cv2.LINE_AA)
            cv2.putText(anzeige, "PASST" if gut else "weiter ausrichten", (12, 62), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                        farbe, 2, cv2.LINE_AA)
        else:
            abdeckung = f"Passmarken {len(sichtbar)}/4 - alle vier müssen sichtbar sein"
            cv2.putText(anzeige, abdeckung, (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 230), 2, cv2.LINE_AA)
        cv2.imshow(fenster, anzeige)
        if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
            break
    kamera.release()
    cv2.destroyAllWindows()
    if bild is not None:
        Path("data").mkdir(exist_ok=True)
        cv2.imwrite("data/kamera_ausrichten.jpg", bild)
    stopp.unlink(missing_ok=True)
    print(abdeckung, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
