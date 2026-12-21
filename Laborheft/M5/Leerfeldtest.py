"""M5 – gespeichertes Einzelbild mit und ohne Ausschluss der Passmarken vergleichen.

In der eingerichteten Python-Umgebung des Projekts aufrufen. Kein Kamera-
oder Armzugriff. Weder Firmware noch Kalibrierdatei werden verändert.
Die Ausgabe "maskiert" ist eine lokale Gegenprobe, keine Bewegungsfreigabe.
"""
from pathlib import Path
import argparse
import sys
import cv2
import numpy as np


def pruefe(repo, bild):
    repo = Path(repo).resolve()
    cfg = repo / 'config' / 'waveshare_4dof.yaml'
    if not cfg.is_file():
        raise ValueError('Projektordner mit config/waveshare_4dof.yaml angeben.')
    sys.path.insert(0, str(repo))
    from vision.calibration import (VisionCalibrationConfig, create_aruco_detector,
                                    detect_aruco_markers, compute_homography_from_markers)
    from vision.peg_detector import PegDetector

    frame = cv2.imread(str(bild))
    if frame is None:
        raise ValueError('Bild nicht lesbar.')
    kal = VisionCalibrationConfig.from_yaml(cfg)
    detektor, _ = create_aruco_detector(kal.aruco_dict)
    ecken = detect_aruco_markers(frame, detektor)
    fehlt = set(kal.board_corner_coords_mm) - set(ecken)
    if fehlt:
        raise ValueError(f'Passmarken fehlen: {sorted(fehlt)}. Bild neu aufnehmen.')
    H, _ = compute_homography_from_markers(ecken, kal.board_corner_coords_mm)

    # Nur die Erkennung nutzt die Maske. Je 10 % Rand als Versuchsparameter.
    maske = np.full(frame.shape[:2], 255, dtype=np.uint8)
    for mid in set(kal.board_corner_coords_mm) | {kal.gripper_marker_id}:
        if mid in ecken:
            poly = np.array(ecken[mid], dtype=float).reshape(4, 2)
            poly = poly.mean(axis=0) + 1.2 * (poly - poly.mean(axis=0))
            cv2.fillConvexPoly(maske, np.rint(poly).astype(np.int32), 0)
    det = PegDetector.from_yaml(cfg)
    vor = det.detect(frame, homography=H)
    det.reset()
    nach = det.detect(frame, homography=H, roi_mask=maske)
    return vor, nach


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bild', type=Path, help='Foto als PNG oder JPEG ohne Einblendungen')
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parent/"Referenz", help='Ordner roboterarm')
    a = parser.parse_args()
    try:
        ergebnis = pruefe(a.repo, a.bild)
    except (ValueError, ImportError, OSError, cv2.error) as e:
        parser.error(str(e))
    for label, objekte in zip(('Ohne Maske', 'Mit Maske'), ergebnis):
        print(label, len(objekte), [obj.color for obj in objekte])
    print('Kegel am Maskenrand können verdeckt werden. Vollständigkeit am Originalbild kontrollieren.')


if __name__ == '__main__':
    main()
