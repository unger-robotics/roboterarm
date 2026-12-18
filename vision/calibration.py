"""Top-Down ArUco-Kalibrierung, Homographie & Live-Vorschau für die Logitech C270 HD.

Stellt den von `experiments/workspace_heatmap.py` erwarteten Einstiegspunkt
`make_aruco_corner_reader(config_path)` bereit und funktioniert unverändert
für Stufe 0 (`config/waveshare_4dof.yaml`) und Stufe 1 (`config/so101_follower.yaml`).

Wichtige Merkmale (abgeleitet aus FMEA F5, ANF-HW-01, ANF-3D-11 & Ruiz Holtgrefe 2025):
  - Feste 4-Punkt-ArUco-Homographie (`cv2.findHomography` mit RANSAC) von Bildpixeln
    auf Tischkoordinaten $(x, y)$ in mm inkl. Reprojektionsfehler-Kontrolle.
  - Automatische Kamera-Drift-Erkennung (`check_camera_drift_mm`): warnt sofort,
    wenn das Stativ angestoßen wurde (FMEA F5).
  - Deaktivierung von Autofokus/Auto-Belichtung (soweit vom Kameratreiber unterstützt)
    zur Stabilisierung der Messung.
  - Wiederverwendbare Parallaxenkorrektur (`apply_parallax_correction_mm`) für
    Greifer-Marker ($h_{\text{marker}}$) und Holzspielkegel ($h_{\text{kegel}}$).
  - Interaktive Live-Vorschau (`--preview`) und Generator für ein druckfertiges
    DIN-A4-Kalibrierblatt (`--generate-sheet`).
"""

from __future__ import annotations

import argparse
import atexit
from dataclasses import dataclass, field
from datetime import datetime
import json
from pathlib import Path
from typing import Any, Callable, Optional, Sequence

import cv2
import numpy as np


# Standard-Positionen der 4 Eck-ArUco-Marker auf einem DIN-A4-Querformat-Blatt (in mm)
# Ursprung (0, 0) = Mitte der unteren Blattkante (Arm-Basis zeigt entlang +y)
# Passmarken-Mitten des A4-Kalibrierfelds (Kante 30 mm), auf das sich die gemessene Stufe-0-Kinematik
# bezieht: Ursprung = Schnitt von Grundlinie und Mittellinie, x nach rechts, y vom Arm weg.
DEFAULT_BOARD_CORNERS_MM: dict[int, tuple[float, float]] = {
    0: (-120.0, 160.0),  # Oben links
    1: (120.0, 160.0),   # Oben rechts
    2: (120.0, 25.0),    # Unten rechts
    3: (-120.0, 25.0),   # Unten links
}
SHEET_BASELINE_MM = 20.0  # Grundlinie (y = 0) über der unteren Blattkante; die Arm-Bodenplatte steht an ihr


@dataclass(frozen=True)
class VisionCalibrationConfig:
    """Konfiguration für Kamera, ArUco-Kalibrierfeld und Parallaxenkorrektur."""

    camera_model: str = "Logitech C270 HD"
    camera_index: int = 0
    frame_width: int = 1280
    frame_height: int = 720
    disable_autofocus: bool = True
    disable_auto_wb: bool = False
    manual_exposure: Optional[float] = None

    aruco_dict: str = "DICT_4X4_50"
    gripper_marker_id: int = 10
    board_corner_coords_mm: dict[int, tuple[float, float]] = field(
        default_factory=lambda: dict(DEFAULT_BOARD_CORNERS_MM)
    )

    # Physisch mit Messschieber/Lineal bestimmte Geometrie (in mm). Die Vorgaben sind nur Platzhalter;
    # wirksam sind die Werte aus vision_calibration der YAML je Stufe (Stufe 0: h_cam 498,8,
    # h_marker 53, d_tip 33; Stufe 1: 450, 62, 38).
    h_cam_mm: float = 450.0
    x_cam_mm: float = 0.0
    y_cam_mm: float = 105.0
    h_marker_mm: float = 55.0
    d_tip_mm: float = 40.0

    # Persistenz & Drift-Überwachung (FMEA F5)
    homography_cache_path: str = "data/homography_c270.json"
    max_reproj_error_mm: float = 2.0
    max_drift_warn_mm: float = 1.5
    live_preview: bool = False

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> "VisionCalibrationConfig":
        """Lädt den Abschnitt `vision_calibration` aus einer Projekt-YAML."""
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError(
                "PyYAML ist nicht installiert. Bitte `pip install pyyaml` ausführen."
            ) from exc

        raw: dict[str, Any] = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8")) or {}
        sec = raw.get("vision_calibration", raw)
        return cls.from_dict(sec)

    @classmethod
    def from_dict(cls, sec: dict[str, Any]) -> "VisionCalibrationConfig":
        kwargs: dict[str, Any] = {}
        for f_name in cls.__dataclass_fields__:
            if f_name in sec and sec[f_name] is not None:
                if f_name == "board_corner_coords_mm":
                    kwargs[f_name] = {int(k): (float(v[0]), float(v[1])) for k, v in sec[f_name].items()}
                else:
                    kwargs[f_name] = sec[f_name]
        return cls(**kwargs)


# ---------------------------------------------------------------------------
# 1. ArUco-Erkennung & Homographie-Mathematik
# ---------------------------------------------------------------------------
def get_aruco_dictionary(dict_name: str = "DICT_4X4_50") -> Any:
    """Gibt das gewünschte OpenCV-ArUco-Wörterbuch zurück."""
    if not hasattr(cv2, "aruco"):
        raise ImportError(
            "cv2.aruco fehlt. Bitte `pip install opencv-contrib-python` installieren."
        )
    dict_id = getattr(cv2.aruco, dict_name, None)
    if dict_id is None:
        raise ValueError(f"Unbekanntes ArUco-Wörterbuch: {dict_name}")
    return cv2.aruco.getPredefinedDictionary(dict_id)


def create_aruco_detector(dict_name: str = "DICT_4X4_50") -> tuple[Any, Any]:
    """Erstellt kompatibel zu OpenCV 4.7+ (und älter) den ArUco-Detektor."""
    dictionary = get_aruco_dictionary(dict_name)
    if hasattr(cv2.aruco, "DetectorParameters"):
        params = cv2.aruco.DetectorParameters()
    else:
        params = cv2.aruco.DetectorParameters_create()

    # Subpixel-Eckenverfeinerung für maximale Positionsgenauigkeit
    if hasattr(cv2.aruco, "CORNER_REFINE_SUBPIX"):
        params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX

    if hasattr(cv2.aruco, "ArucoDetector"):
        return cv2.aruco.ArucoDetector(dictionary, params), dictionary
    return (dictionary, params), dictionary


def detect_aruco_markers(frame_bgr: np.ndarray, detector: Any) -> dict[int, np.ndarray]:
    """Erkennt alle ArUco-Marker im Bild und liefert `{marker_id: corners_(4,2)_px}`."""
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY) if frame_bgr.ndim == 3 else frame_bgr

    if hasattr(detector, "detectMarkers"):
        corners_list, ids, _ = detector.detectMarkers(gray)
    else:
        dictionary, params = detector
        corners_list, ids, _ = cv2.aruco.detectMarkers(gray, dictionary, parameters=params)

    result: dict[int, np.ndarray] = {}
    if ids is None:
        return result
    # OpenCV 4 liefert ids als (N, 1), OpenCV 5 als (N,) -> flach machen, damit beides funktioniert.
    for marker_corners, mid in zip(corners_list, np.asarray(ids).reshape(-1).tolist()):
        pts = np.asarray(marker_corners, dtype=np.float64).reshape(4, 2)
        result[mid] = pts
    return result


def compute_homography_from_markers(
    detected_px: dict[int, np.ndarray],
    board_corner_coords_mm: dict[int, tuple[float, float]],
) -> tuple[np.ndarray, float]:
    """Berechnet die 3x3-Homographie H (Pixel -> Tisch-mm) und den mittleren Reprojektionsfehler in mm."""
    src_pts: list[np.ndarray] = []
    dst_pts: list[tuple[float, float]] = []

    for mid, world_xy in sorted(board_corner_coords_mm.items()):
        if mid in detected_px:
            center_px = detected_px[mid].mean(axis=0)
            src_pts.append(center_px)
            dst_pts.append(world_xy)

    if len(src_pts) < 4:
        missing = [mid for mid in sorted(board_corner_coords_mm) if mid not in detected_px]
        raise ValueError(
            f"Mindestens 4 Kalibrier-Marker nötig, nur {len(src_pts)} gefunden. Fehlend: {missing}"
        )

    src_arr = np.asarray(src_pts, dtype=np.float64)
    dst_arr = np.asarray(dst_pts, dtype=np.float64)
    H, _mask = cv2.findHomography(src_arr, dst_arr, method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if H is None:
        raise RuntimeError("cv2.findHomography konnte keine gültige Projektionsmatrix berechnen.")

    # Reprojektionsfehler an den Stützpunkten in mm prüfen
    projected_mm = pixel_to_world_mm(src_arr, H)
    reproj_err_mm = float(np.linalg.norm(projected_mm - dst_arr, axis=1).mean())
    return H, reproj_err_mm


def pixel_to_world_mm(points_px: np.ndarray, H: np.ndarray) -> np.ndarray:
    """Transformiert Pixelkoordinaten Shape (N, 2) über Homographie H in Tisch-mm Shape (N, 2)."""
    pts = np.asarray(points_px, dtype=np.float64).reshape(-1, 1, 2)
    transformed = cv2.perspectiveTransform(pts, np.asarray(H, dtype=np.float64))
    return transformed.reshape(-1, 2)


def world_mm_to_pixel(points_mm: np.ndarray, H: np.ndarray) -> np.ndarray:
    """Rückprojektion von Tisch-mm Shape (N, 2) in Kamerapixel Shape (N, 2) (z. B. für Live-Overlay)."""
    H_inv = np.linalg.inv(np.asarray(H, dtype=np.float64))
    pts = np.asarray(points_mm, dtype=np.float64).reshape(-1, 1, 2)
    transformed = cv2.perspectiveTransform(pts, H_inv)
    return transformed.reshape(-1, 2)


def apply_parallax_correction_mm(
    point_proj_mm: np.ndarray | Sequence[float],
    object_height_mm: float,
    h_cam_mm: float,
    cam_xy_mm: tuple[float, float],
) -> np.ndarray:
    """Korrigiert die perspektivische Parallaxe für Objekte oberhalb der Tischebene (z = 0).

    Formel (identisch zu Datei 16 & 20):
        x_korr = x_cam + (x_proj - x_cam) * (1 - h_obj / H_cam)
        y_korr = y_cam + (y_proj - y_cam) * (1 - h_obj / H_cam)
    """
    if h_cam_mm <= 0.0:
        raise ValueError("h_cam_mm muss > 0 sein.")
    scale = 1.0 - (object_height_mm / h_cam_mm)
    p = np.asarray(point_proj_mm, dtype=np.float64)
    cam = np.asarray(cam_xy_mm, dtype=np.float64)
    return cam + (p - cam) * scale


def save_homography_json(
    H: np.ndarray,
    reproj_error_mm: float,
    cfg: VisionCalibrationConfig,
    path: str | Path,
) -> Path:
    """Speichert Homographie H samt Metadaten als JSON (Open Data & Reproduzierbarkeit)."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "saved_at": datetime.now().isoformat(timespec="seconds"),
        "camera_model": cfg.camera_model,
        "frame_width": cfg.frame_width,
        "frame_height": cfg.frame_height,
        "aruco_dict": cfg.aruco_dict,
        "reproj_error_mm": round(reproj_error_mm, 4),
        "board_corner_coords_mm": {str(k): list(v) for k, v in cfg.board_corner_coords_mm.items()},
        "homography": np.asarray(H, dtype=np.float64).tolist(),
    }
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return out


def load_homography_json(path: str | Path) -> tuple[np.ndarray, float, dict[str, Any]]:
    """Lädt eine gespeicherte Homographie aus JSON -> `(H, reproj_error_mm, meta)`."""
    meta = json.loads(Path(path).read_text(encoding="utf-8"))
    H = np.asarray(meta["homography"], dtype=np.float64)
    if H.shape != (3, 3):
        raise ValueError(f"Ungültige Homographie-Form in {path}: {H.shape}")
    return H, float(meta.get("reproj_error_mm", 0.0)), meta


# ---------------------------------------------------------------------------
# 2. Druckfertiges DIN-A4-Kalibrierblatt erzeugen (IDs 0..3 + Greifer-ID 10)
# ---------------------------------------------------------------------------
def _draw_aruco_marker_img(dictionary: Any, marker_id: int, size_px: int) -> np.ndarray:
    if hasattr(cv2.aruco, "generateImageMarker"):
        return cv2.aruco.generateImageMarker(dictionary, marker_id, size_px)
    img = np.zeros((size_px, size_px), dtype=np.uint8)
    cv2.aruco.drawMarker(dictionary, marker_id, size_px, img, 1)
    return img


def generate_calibration_sheet_png(
    out_path: str | Path,
    cfg: Optional[VisionCalibrationConfig] = None,
    dpi: int = 150,
    board_marker_size_mm: float = 30.0,
    gripper_marker_size_mm: float = 20.0,
) -> Path:
    """Erzeugt ein maßstabsgetreues DIN-A4-Querformat-Kalibrierblatt (297 x 210 mm) als PNG.

    Enthält:
      - 4 Eck-Marker (IDs 0..3) exakt an `cfg.board_corner_coords_mm`
      - Grundlinie (y = 0) 20 mm über der unteren Blattkante, Mittellinie (x = 0), Lotpunkt
        (gleiches Feld wie das A4-Kalibrierfeld der Messungen in doku/messungen/)
      - 1 ausschneidbaren Greifer-Marker (`cfg.gripper_marker_id`, 20 x 20 mm)
    Am Arm der Stufe 0 sitzt stattdessen Marker 10 mit 15 mm Kante vom dritten Markerblatt
    (doku/lernen/rc-servo-kinematik-aruco-erklaeren.md, Markertabelle; Messschieber 14,77 mm,
    wirksam 14,51 mm = `--marker-kante` in experiments/kreisscheibe.py und
    experiments/hand_messung.py [gemessen 2026-12-12]); wer diesen 20-mm-Marker aufklebt, muss
    die Kante dort anpassen.
    Beim Ausdrucken im Druckdialog unbedingt "100 % / Tatsächliche Größe" wählen!
    """
    cfg = cfg or VisionCalibrationConfig()
    px_per_mm = dpi / 25.4
    w_mm, h_mm = 297.0, 210.0
    w_px = int(round(w_mm * px_per_mm))
    h_px = int(round(h_mm * px_per_mm))

    canvas = np.full((h_px, w_px, 3), 255, dtype=np.uint8)
    dictionary = get_aruco_dictionary(cfg.aruco_dict)

    def world_to_sheet_px(x_mm: float, y_mm: float) -> tuple[int, int]:
        u = int(round((x_mm + w_mm / 2.0) * px_per_mm))
        v = int(round((h_mm - SHEET_BASELINE_MM - y_mm) * px_per_mm))
        return u, v

    # Feines 20-mm-Kontrollraster
    for gx in range(-120, 121, 20):
        p1 = world_to_sheet_px(gx, 0.0)
        p2 = world_to_sheet_px(gx, 180.0)
        cv2.line(canvas, p1, p2, (230, 230, 230), 1)
    for gy in range(20, 181, 20):
        p1 = world_to_sheet_px(-140.0, gy)
        p2 = world_to_sheet_px(140.0, gy)
        cv2.line(canvas, p1, p2, (230, 230, 230), 1)
    # Grundlinie (x-Achse, Vorderkante der Arm-Bodenplatte) und Mittellinie (y-Achse)
    cv2.line(canvas, world_to_sheet_px(-140.0, 0.0), world_to_sheet_px(140.0, 0.0), (60, 60, 60), 2)
    cv2.line(canvas, world_to_sheet_px(0.0, 0.0), world_to_sheet_px(0.0, 180.0), (60, 60, 60), 1)

    # 4 Kalibrier-Marker platzieren
    m_px = int(round(board_marker_size_mm * px_per_mm))
    for mid, (wx, wy) in cfg.board_corner_coords_mm.items():
        m_gray = _draw_aruco_marker_img(dictionary, mid, m_px)
        m_bgr = cv2.cvtColor(m_gray, cv2.COLOR_GRAY2BGR)
        cx, cy = world_to_sheet_px(wx, wy)
        x0, y0 = cx - m_px // 2, cy - m_px // 2
        canvas[y0 : y0 + m_px, x0 : x0 + m_px] = m_bgr
        cv2.putText(
            canvas,
            f"ID {mid} ({wx:.0f}, {wy:.0f}) mm",
            (x0, y0 - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (40, 40, 40),
            1,
            cv2.LINE_AA,
        )

    # Greifer-Marker zum Ausschneiden oben mittig platzieren
    gm_px = int(round(gripper_marker_size_mm * px_per_mm))
    gm_bgr = cv2.cvtColor(_draw_aruco_marker_img(dictionary, cfg.gripper_marker_id, gm_px), cv2.COLOR_GRAY2BGR)
    gx0, gy0 = world_to_sheet_px(0.0, 172.0)
    gx0 -= gm_px // 2
    gy0 -= gm_px // 2
    canvas[gy0 : gy0 + gm_px, gx0 : gx0 + gm_px] = gm_bgr
    cv2.rectangle(canvas, (gx0 - 4, gy0 - 4), (gx0 + gm_px + 4, gy0 + gm_px + 4), (120, 120, 120), 1)
    cv2.putText(
        canvas,
        f"Greifer-Marker ID {cfg.gripper_marker_id} ({gripper_marker_size_mm:.0f} mm) - ausschneiden",
        (gx0 - 95, gy0 + gm_px + 22),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (40, 40, 40),
        1,
        cv2.LINE_AA,
    )

    # Kamera-Lotpunkt markieren
    lx, ly = world_to_sheet_px(cfg.x_cam_mm, cfg.y_cam_mm)
    cv2.drawMarker(canvas, (lx, ly), (0, 114, 178), cv2.MARKER_CROSS, 18, 2)
    cv2.putText(
        canvas,
        f"Lotpunkt ({cfg.x_cam_mm:.0f}, {cfg.y_cam_mm:.0f})",
        (lx + 10, ly - 8),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (0, 114, 178),
        1,
        cv2.LINE_AA,
    )

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), canvas)
    return out


# ---------------------------------------------------------------------------
# 3. Kamera-Sitzung für Logitech C270 HD inkl. Live-Vorschau & Drift-Check
# ---------------------------------------------------------------------------
class ArucoCalibrationSession:
    """Verwaltet Logitech C270 HD, ArUco-Homographie, Drift-Prüfung und Live-Vorschau."""

    def __init__(
        self,
        config: VisionCalibrationConfig,
        frame_provider: Optional[Callable[[], Optional[np.ndarray]]] = None,
    ):
        self.cfg = config
        self._frame_provider = frame_provider
        self._cap: Optional[cv2.VideoCapture] = None
        self._detector, self._dictionary = create_aruco_detector(self.cfg.aruco_dict)
        self.homography: Optional[np.ndarray] = None
        self.reproj_error_mm: Optional[float] = None
        self._window_name = f"{self.cfg.camera_model} – ArUco Kalibrierung & Live-Vorschau"

    def open(self) -> None:
        """Öffnet die Kamera (falls kein externer `frame_provider` übergeben wurde) und lädt ggf. H."""
        if self._frame_provider is None:
            self._cap = cv2.VideoCapture(self.cfg.camera_index)
            if not self._cap.isOpened():
                raise RuntimeError(
                    f"Kamera Index {self.cfg.camera_index} ({self.cfg.camera_model}) konnte nicht geöffnet werden."
                )
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, float(self.cfg.frame_width))
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, float(self.cfg.frame_height))
            # FMEA F5: Autofokus/Auto-WB deaktivieren soweit vom OS-Treiber unterstützt
            if self.cfg.disable_autofocus:
                self._cap.set(cv2.CAP_PROP_AUTOFOCUS, 0.0)
            if self.cfg.disable_auto_wb:
                self._cap.set(cv2.CAP_PROP_AUTO_WB, 0.0)
            if self.cfg.manual_exposure is not None:
                self._cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
                self._cap.set(cv2.CAP_PROP_EXPOSURE, float(self.cfg.manual_exposure))

        cache = Path(self.cfg.homography_cache_path)
        if cache.exists():
            try:
                self.homography, self.reproj_error_mm, _ = load_homography_json(cache)
            except Exception:
                self.homography = None

    def close(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        if self.cfg.live_preview:
            try:
                cv2.destroyWindow(self._window_name)
            except Exception:
                pass

    def __enter__(self) -> "ArucoCalibrationSession":
        self.open()
        return self

    def __exit__(self, _exc_type: Any, _exc: Any, _tb: Any) -> None:
        self.close()

    def read_frame(self) -> Optional[np.ndarray]:
        if self._frame_provider is not None:
            return self._frame_provider()
        if self._cap is None:
            raise RuntimeError("ArucoCalibrationSession ist nicht geöffnet.")
        ok, frame = self._cap.read()
        return frame if ok else None

    def update_homography(
        self,
        frame_bgr: np.ndarray,
        save_to_cache: bool = True,
    ) -> Optional[float]:
        """Berechnet H aus den 4 Eck-Markern des aktuellen Frames und speichert optional im Cache."""
        detected = detect_aruco_markers(frame_bgr, self._detector)
        try:
            H, err_mm = compute_homography_from_markers(detected, self.cfg.board_corner_coords_mm)
        except ValueError:
            return None

        self.homography = H
        self.reproj_error_mm = err_mm
        if save_to_cache:
            save_homography_json(H, err_mm, self.cfg, self.cfg.homography_cache_path)
        return err_mm

    def check_camera_drift_mm(self, frame_bgr: np.ndarray) -> Optional[float]:
        """Prüft (FMEA F5), ob die sichtbaren Referenzmarker noch zu H passen (mittlerer Drift in mm)."""
        if self.homography is None:
            return None
        detected = detect_aruco_markers(frame_bgr, self._detector)
        errs: list[float] = []
        for mid, expected_xy in self.cfg.board_corner_coords_mm.items():
            if mid in detected:
                center_px = detected[mid].mean(axis=0, keepdims=True)
                actual_mm = pixel_to_world_mm(center_px, self.homography)[0]
                errs.append(float(np.linalg.norm(actual_mm - np.asarray(expected_xy))))
        return float(np.mean(errs)) if errs else None

    def read_gripper_corners_mm(
        self,
        frame_bgr: Optional[np.ndarray] = None,
    ) -> Optional[np.ndarray]:
        """Liefert die 4 Ecken des Greifer-Markers in Tisch-mm (Shape `(4, 2)`) oder `None`."""
        frame = self.read_frame() if frame_bgr is None else frame_bgr
        if frame is None:
            return None

        detected = detect_aruco_markers(frame, self._detector)

        # Falls noch keine Homographie existiert, automatisch aus den Board-Markern berechnen
        if self.homography is None:
            try:
                H, err_mm = compute_homography_from_markers(detected, self.cfg.board_corner_coords_mm)
                self.homography = H
                self.reproj_error_mm = err_mm
                save_homography_json(H, err_mm, self.cfg, self.cfg.homography_cache_path)
            except ValueError:
                if self.cfg.live_preview:
                    vis = self.draw_live_overlay(frame, detected=detected, status_text="Warte auf 4 Eck-Marker...")
                    cv2.imshow(self._window_name, vis)
                    cv2.waitKey(1)
                return None

        corners_mm: Optional[np.ndarray] = None
        if self.cfg.gripper_marker_id in detected:
            corners_px = detected[self.cfg.gripper_marker_id]
            corners_mm = pixel_to_world_mm(corners_px, self.homography)

        if self.cfg.live_preview:
            vis = self.draw_live_overlay(frame, detected=detected, gripper_corners_mm=corners_mm)
            cv2.imshow(self._window_name, vis)
            cv2.waitKey(1)

        return corners_mm

    def draw_live_overlay(
        self,
        frame_bgr: np.ndarray,
        detected: Optional[dict[int, np.ndarray]] = None,
        gripper_corners_mm: Optional[np.ndarray] = None,
        status_text: str = "",
    ) -> np.ndarray:
        """Zeichnet Board-Marker, Greifer-TCP (parallaxenkorrigiert) und Drift-Warnung ins Bild."""
        vis = frame_bgr.copy()
        det = detect_aruco_markers(frame_bgr, self._detector) if detected is None else detected

        for mid, pts in det.items():
            pts_i = np.round(pts).astype(np.int32)
            is_gripper = mid == self.cfg.gripper_marker_id
            color = (0, 94, 213) if is_gripper else (115, 158, 0)  # Vermillion / Bluish-Green (BGR)
            cv2.polylines(vis, [pts_i], isClosed=True, color=color, thickness=2)
            c_px = tuple(np.round(pts.mean(axis=0)).astype(int))
            cv2.putText(
                vis,
                f"ID {mid}",
                (c_px[0] + 6, c_px[1] - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                color,
                2,
                cv2.LINE_AA,
            )

        if self.homography is not None and gripper_corners_mm is not None:
            center_proj = gripper_corners_mm.mean(axis=0)
            center_corr = apply_parallax_correction_mm(
                center_proj,
                self.cfg.h_marker_mm,
                self.cfg.h_cam_mm,
                (self.cfg.x_cam_mm, self.cfg.y_cam_mm),
            )
            front_mid = 0.5 * (gripper_corners_mm[0] + gripper_corners_mm[1])
            back_mid = 0.5 * (gripper_corners_mm[2] + gripper_corners_mm[3])
            fwd = front_mid - back_mid
            norm = float(np.linalg.norm(fwd))
            if norm > 1e-6:
                tcp_mm = center_corr + self.cfg.d_tip_mm * (fwd / norm)
                tcp_px = tuple(np.round(world_mm_to_pixel(tcp_mm[None, :], self.homography)[0]).astype(int))
                c_px = tuple(np.round(world_mm_to_pixel(center_corr[None, :], self.homography)[0]).astype(int))
                cv2.arrowedLine(vis, c_px, tcp_px, (0, 94, 213), 2, tipLength=0.25)
                cv2.drawMarker(vis, tcp_px, (178, 114, 0), cv2.MARKER_CROSS, 16, 2)
                cv2.putText(
                    vis,
                    f"TCP ({tcp_mm[0]:.1f}, {tcp_mm[1]:.1f}) mm",
                    (tcp_px[0] + 8, tcp_px[1] + 18),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (178, 114, 0),
                    2,
                    cv2.LINE_AA,
                )

        # Status-Banner (inkl. Reprojektionsfehler / Drift-Warnung nach FMEA F5)
        drift_mm = self.check_camera_drift_mm(frame_bgr)
        h_info = (
            f"H aktiv (Reproj: {self.reproj_error_mm:.2f} mm)"
            if self.homography is not None and self.reproj_error_mm is not None
            else "H fehlt - Taste [c] druecken"
        )
        drift_info = ""
        banner_color = (30, 30, 30)
        if drift_mm is not None:
            drift_info = f" | Drift: {drift_mm:.2f} mm"
            if drift_mm > self.cfg.max_drift_warn_mm:
                drift_info += " [WARNUNG: Stativ pruefen!]"
                banner_color = (0, 0, 160)

        cv2.rectangle(vis, (0, 0), (vis.shape[1], 36), banner_color, -1)
        full_status = status_text or f"{h_info}{drift_info} | [c] Kalibrieren  [s] Foto  [q] Ende"
        cv2.putText(vis, full_status, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
        return vis

    def run_live_preview(self) -> None:
        """Startet die interaktive Live-Vorschau für die Logitech C270 HD."""
        self.open()
        try:
            while True:
                frame = self.read_frame()
                if frame is None:
                    continue
                det = detect_aruco_markers(frame, self._detector)
                g_mm = (
                    pixel_to_world_mm(det[self.cfg.gripper_marker_id], self.homography)
                    if self.homography is not None and self.cfg.gripper_marker_id in det
                    else None
                )
                vis = self.draw_live_overlay(frame, detected=det, gripper_corners_mm=g_mm)
                cv2.imshow(self._window_name, vis)

                key = cv2.waitKey(15) & 0xFF
                if key in (ord("q"), 27):
                    break
                if key == ord("c"):
                    err = self.update_homography(frame, save_to_cache=True)
                    if err is not None:
                        print(f"Homographie gespeichert ({self.cfg.homography_cache_path}), Reproj-Fehler: {err:.3f} mm")
                    else:
                        print("Kalibrierung fehlgeschlagen: Nicht alle 4 Eck-Marker sichtbar.")
                if key == ord("s"):
                    snap = Path("data") / f"calibration_snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    snap.parent.mkdir(parents=True, exist_ok=True)
                    cv2.imwrite(str(snap), vis)
                    print(f"Snapshot gespeichert: {snap}")
        finally:
            self.close()
            cv2.destroyAllWindows()


# ---------------------------------------------------------------------------
# 4. Offizieller Einstiegspunkt für experiments/workspace_heatmap.py
# ---------------------------------------------------------------------------
def make_aruco_corner_reader(
    config_path: Optional[str | Path] = None,
    live_preview: bool = False,
    frame_provider: Optional[Callable[[], Optional[np.ndarray]]] = None,
) -> Callable[[], Optional[np.ndarray]]:
    """Erzeugt den `MarkerReader` für `experiments/workspace_heatmap.py`.

    Gibt ein Callable zurück, das pro Aufruf die 4 ArUco-Ecken des Greifer-Markers
    als `np.ndarray` mit Shape `(4, 2)` in Tisch-mm (`[TL, TR, BR, BL]`) oder `None` liefert.
    """
    cfg = VisionCalibrationConfig.from_yaml(config_path) if config_path else VisionCalibrationConfig()
    if live_preview:
        cfg = VisionCalibrationConfig(**{**cfg.__dict__, "live_preview": True})

    session = ArucoCalibrationSession(cfg, frame_provider=frame_provider)
    session.open()
    atexit.register(session.close)

    def _read_corners() -> Optional[np.ndarray]:
        return session.read_gripper_corners_mm()

    # Hilfs-Attribute für explizites Schließen / Inspektion
    _read_corners.session = session  # type: ignore[attr-defined]
    _read_corners.close = session.close  # type: ignore[attr-defined]
    return _read_corners


def main() -> None:
    parser = argparse.ArgumentParser(description="Logitech C270 HD ArUco-Kalibrierung & Live-Vorschau")
    parser.add_argument("--config", type=str, default=None, help="Pfad zu config/waveshare_4dof.yaml oder so101_follower.yaml")
    parser.add_argument("--preview", action="store_true", help="Interaktive Live-Vorschau starten.")
    parser.add_argument("--generate-sheet", type=str, default=None, help="Druckfertiges DIN-A4-ArUco-Blatt (PNG) erzeugen.")
    args = parser.parse_args()

    cfg = VisionCalibrationConfig.from_yaml(args.config) if args.config else VisionCalibrationConfig()

    if args.generate_sheet:
        p = generate_calibration_sheet_png(args.generate_sheet, cfg)
        print(f"DIN-A4-Kalibrierblatt erstellt (100 % Skalierung drucken!): {p}")
        return

    if args.preview or not args.generate_sheet:
        session = ArucoCalibrationSession(cfg)
        session.run_live_preview()


if __name__ == "__main__":
    main()
