"""Unit- & SIL-Tests für vision/calibration.py und vision/peg_detector.py (mit echtem OpenCV)."""

import math
from pathlib import Path
import tempfile
import unittest

import cv2
import numpy as np

from vision.calibration import (
    DEFAULT_BOARD_CORNERS_MM,
    ArucoCalibrationSession,
    VisionCalibrationConfig,
    _draw_aruco_marker_img,
    apply_parallax_correction_mm,
    compute_homography_from_markers,
    create_aruco_detector,
    detect_aruco_markers,
    generate_calibration_sheet_png,
    load_homography_json,
    make_aruco_corner_reader,
    pixel_to_world_mm,
    save_homography_json,
)
from vision.peg_detector import (
    PEG_COLORS,
    PegDetector,
    PegDetectorConfig,
    evaluate_confusion_matrix,
    pegs_to_llm_context,
    render_set_of_mark_overlay,
)


def _render_synthetic_aruco_frame(
    cfg: VisionCalibrationConfig,
    gripper_world_xy_mm: tuple[float, float] = (20.0, 120.0),
    perspective_shift_px: float = 18.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Erzeugt ein perspektivisch verzerrtes Kamerabild mit 4 Eck-Markern + Greifer-Marker."""
    w_px, h_px = 960, 720
    # Synthetische Blatt-Draufsicht: 3 px/mm
    scale = 3.0
    board_img = np.full((h_px, w_px, 3), 245, dtype=np.uint8)
    _, dictionary = create_aruco_detector(cfg.aruco_dict)

    def w2p(x_mm: float, y_mm: float) -> tuple[int, int]:
        u = int(round(w_px / 2.0 + x_mm * scale))
        v = int(round(h_px - 45.0 - y_mm * scale))
        return u, v

    # 4 Eck-Marker (IDs 0..3)
    m_size = 76
    for mid, (wx, wy) in cfg.board_corner_coords_mm.items():
        m_bgr = cv2.cvtColor(_draw_aruco_marker_img(dictionary, mid, m_size), cv2.COLOR_GRAY2BGR)
        cx, cy = w2p(wx, wy)
        board_img[cy - m_size // 2 : cy + m_size // 2, cx - m_size // 2 : cx + m_size // 2] = m_bgr

    # Greifer-Marker (ID 10)
    gm_size = 64
    gm_bgr = cv2.cvtColor(_draw_aruco_marker_img(dictionary, cfg.gripper_marker_id, gm_size), cv2.COLOR_GRAY2BGR)
    gx, gy = w2p(*gripper_world_xy_mm)
    board_img[gy - gm_size // 2 : gy + gm_size // 2, gx - gm_size // 2 : gx + gm_size // 2] = gm_bgr

    # Leichte realistische Perspektivverzerrung (Kamera leicht schräg)
    src = np.float32([[0, 0], [w_px, 0], [w_px, h_px], [0, h_px]])
    dst = np.float32([
        [perspective_shift_px, perspective_shift_px * 0.5],
        [w_px - perspective_shift_px * 0.7, perspective_shift_px * 0.9],
        [w_px - perspective_shift_px * 0.3, h_px - perspective_shift_px * 0.4],
        [perspective_shift_px * 0.4, h_px - perspective_shift_px * 0.6],
    ])
    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(board_img, M, (w_px, h_px), borderValue=(220, 220, 220))
    return warped, M


def _render_synthetic_grid_and_pegs(
    pegs_spec: list[tuple[str, tuple[int, int], tuple[int, int, int]]],
    brightness_scale: float = 1.0,
    flicker_offset: float = 0.0,
    hide_indices: set[int] | None = None,
) -> np.ndarray:
    """Erzeugt ein DIN-A3-Millimeterpapier-Bild mit 6 farbigen Holzspielkegeln."""
    img = np.full((480, 640, 3), 235, dtype=np.uint8)
    # Feines orange-graues Millimeterpapier-Raster (1-px Linien, soll morphologisch verschwinden)
    for x in range(0, 640, 12):
        cv2.line(img, (x, 0), (x, 480), (190, 205, 225), 1)
    for y in range(0, 480, 12):
        cv2.line(img, (0, y), (640, y), (190, 205, 225), 1)

    hide = hide_indices or set()
    for idx, (_color_name, (cx, cy), bgr) in enumerate(pegs_spec):
        if idx in hide:
            continue
        cv2.circle(img, (cx, cy), 18, bgr, -1)
        # Kleiner Glanzpunkt auf der Kegelspitze (realistische Lack-Reflexion)
        cv2.circle(img, (cx - 4, cy - 4), 2, (240, 240, 240), -1)

    out = np.clip(img.astype(np.float32) * brightness_scale + flicker_offset, 0, 255).astype(np.uint8)
    return out


class TestVisionCalibration(unittest.TestCase):
    def test_homography_reprojection_and_gripper_marker_reader(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / "H.json"
            cfg = VisionCalibrationConfig(homography_cache_path=str(cache))
            target_xy = (25.0, 130.0)
            frame, _ = _render_synthetic_aruco_frame(cfg, gripper_world_xy_mm=target_xy)

            detector, _ = create_aruco_detector(cfg.aruco_dict)
            detected = detect_aruco_markers(frame, detector)
            for mid in (0, 1, 2, 3, 10):
                self.assertIn(mid, detected, f"Marker ID {mid} nicht erkannt")

            H, reproj_err = compute_homography_from_markers(detected, DEFAULT_BOARD_CORNERS_MM)
            self.assertLess(reproj_err, 0.5, f"Reprojektionsfehler zu groß: {reproj_err} mm")

            save_homography_json(H, reproj_err, cfg, cache)
            H_loaded, err_loaded, _ = load_homography_json(cache)
            np.testing.assert_allclose(H, H_loaded, atol=1e-6)
            self.assertAlmostEqual(reproj_err, err_loaded, places=3)

            # Test make_aruco_corner_reader mit frame_provider
            reader = make_aruco_corner_reader(frame_provider=lambda: frame)
            try:
                corners_mm = reader()
                self.assertIsNotNone(corners_mm)
                assert corners_mm is not None
                self.assertEqual(corners_mm.shape, (4, 2))
                center_mm = corners_mm.mean(axis=0)
                err_target = math.dist(target_xy, (float(center_mm[0]), float(center_mm[1])))
                self.assertLess(err_target, 1.0, f"Greifer-Marker-Abweichung zu groß: {err_target:.3f} mm")
            finally:
                reader.close()  # type: ignore[attr-defined]

    def test_parallax_correction_and_drift_detection(self) -> None:
        corr = apply_parallax_correction_mm((100.0, 205.0), object_height_mm=45.0, h_cam_mm=450.0, cam_xy_mm=(0.0, 105.0))
        np.testing.assert_allclose(corr, [90.0, 195.0], atol=1e-6)

        with tempfile.TemporaryDirectory() as tmp:
            cfg = VisionCalibrationConfig(homography_cache_path=str(Path(tmp) / "H.json"))
            frame_ref, _ = _render_synthetic_aruco_frame(cfg, perspective_shift_px=15.0)
            frame_bumped, _ = _render_synthetic_aruco_frame(cfg, perspective_shift_px=35.0)

            session = ArucoCalibrationSession(cfg, frame_provider=lambda: frame_ref)
            session.open()
            try:
                err = session.update_homography(frame_ref, save_to_cache=True)
                self.assertIsNotNone(err)
                drift_ok = session.check_camera_drift_mm(frame_ref)
                drift_bad = session.check_camera_drift_mm(frame_bumped)
                assert drift_ok is not None and drift_bad is not None
                self.assertLess(drift_ok, 0.5)
                self.assertGreater(drift_bad, 1.5, "Stativ-Verschiebung (FMEA F5) wurde nicht erkannt!")
            finally:
                session.close()

    def test_generate_calibration_sheet_png(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_png = generate_calibration_sheet_png(Path(tmp) / "a4_sheet.png", dpi=100)
            self.assertTrue(out_png.exists())
            img = cv2.imread(str(out_png))
            self.assertIsNotNone(img)
            det, _ = create_aruco_detector("DICT_4X4_50")
            markers = detect_aruco_markers(img, det)
            for mid in (0, 1, 2, 3, 10):
                self.assertIn(mid, markers)


class TestPegDetector(unittest.TestCase):
    def _sample_pegs_spec(self) -> list[tuple[str, tuple[int, int], tuple[int, int, int]]]:
        # BGR-Farben passend zu den 6 Holzspielkegeln
        return [
            ("Rot", (110, 140), (25, 25, 210)),
            ("Gelb", (220, 140), (20, 215, 230)),
            ("Grün", (330, 140), (45, 175, 40)),
            ("Blau", (440, 140), (210, 95, 25)),
            ("Lila", (180, 300), (195, 55, 155)),
            ("Schwarz", (360, 300), (25, 25, 25)),
        ]

    def test_detects_all_6_colors_on_grid_paper_and_renders_som(self) -> None:
        spec = self._sample_pegs_spec()
        # Identitäts-Homographie: 1 px = 0.5 mm (einfache lineare Welt-Zuordnung)
        H = np.array([[0.5, 0.0, -160.0], [0.0, -0.5, 240.0], [0.0, 0.0, 1.0]], dtype=np.float64)

        cfg = PegDetectorConfig(temporal_window=3, illumination_mode="clahe", peg_height_mm=0.0)
        detector = PegDetector(cfg)

        # 3 leicht flackernde Frames (simuliert 50/100 Hz Kunstlicht)
        pegs = []
        for flicker in (-6.0, 4.0, -2.0):
            frame = _render_synthetic_grid_and_pegs(spec, brightness_scale=0.95, flicker_offset=flicker)
            pegs = detector.detect(frame, homography=H)

        found_colors = {p.color for p in pegs}
        self.assertEqual(found_colors, set(PEG_COLORS), f"Nicht alle 6 Farben erkannt: {found_colors}")
        self.assertEqual(len(pegs), 6, "Millimeterpapier-Linien dürfen keine Geister-Detektionen erzeugen")

        # Set-of-Mark-Overlay & LLM-Kontext prüfen
        vis = render_set_of_mark_overlay(frame, pegs)
        self.assertEqual(vis.shape, frame.shape)
        ctx = pegs_to_llm_context(pegs)
        self.assertEqual(ctx["count"], 6)

        # M5-Konfusionsmatrix prüfen (perfektes Matching -> 100 % Precision/Recall)
        gt = [(c, 0.5 * x - 160.0, -0.5 * y + 240.0) for c, (x, y), _ in spec]
        cm, metrics = evaluate_confusion_matrix(pegs, gt, tolerance_mm=5.0)
        self.assertEqual(cm.shape, (7, 7))
        for c in PEG_COLORS:
            self.assertAlmostEqual(metrics[c]["precision"], 1.0)
            self.assertAlmostEqual(metrics[c]["recall"], 1.0)

    def test_short_term_memory_bridges_temporary_arm_occlusion(self) -> None:
        """Pessel (2025): Kurzzeitig vom Arm verdeckter Kegel bleibt im Kurzzeitgedächtnis erhalten."""
        spec = self._sample_pegs_spec()
        cfg = PegDetectorConfig(temporal_window=1, decay_max=6, memory_enabled=True)
        detector = PegDetector(cfg)

        frame_full = _render_synthetic_grid_and_pegs(spec)
        pegs_t0 = detector.detect(frame_full)
        self.assertEqual(len(pegs_t0), 6)

        # Kegel 0 ("Rot") wird für 2 Frames vom Roboterarm verdeckt
        frame_occl = _render_synthetic_grid_and_pegs(spec, hide_indices={0})
        pegs_t1 = detector.detect(frame_occl)
        red_tracks = [p for p in pegs_t1 if p.color == "Rot"]
        self.assertEqual(len(red_tracks), 1, "Verdeckter roter Kegel darf nicht sofort verschwinden")
        self.assertTrue(red_tracks[0].occluded)


if __name__ == "__main__":
    unittest.main()
