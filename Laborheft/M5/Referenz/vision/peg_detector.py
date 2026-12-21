r"""OpenCV-Kegelerkennung mit Beleuchtungsnormalisierung, Millimeterpapier-Filter & Set-of-Mark.

Kombiniert gezielt die vier übertragbaren Vision-Ergebnisse aus den ausgewerteten
Abschlussarbeiten für die 6 Holzspielkegel (24 x 12 mm, ANF-HW-02):
  1. **Zeitliches Tiefpassfilter (nach Mannherz 2024):**
     Mittelt über N Frames (bzw. EMA). Mannherz mindert so das Sensorrauschen der Kamera; Kunstlichtflackern
     vermutet er nur als Ursache. Fenstergröße und das Ziel Kunstlichtflackern (50/100 Hz) sind eigene Übertragung.
  2. **Histogrammausgleich / CLAHE auf dem Helligkeitskanal (Ruiz Holtgrefe 2025):**
     Normalisiert den V-Kanal in HSV (statt inverser Gammakorrektur oder roher
     Patch Normalization) für hohe Robustheit gegenüber Innenraum-Lichtwechseln (L1–L3).
  3. **Morphologische Millimeterpapier-Filterung (eigene Übertragung):**
     Morphologisches Öffnen (`MORPH_OPEN`) entfernt dünne Linien des DIN-A3-Millimeterblocks;
     leichtes Schließen (`MORPH_CLOSE`) schließt Glanzpunkte auf lackierten Kegeln.
     Bei Mannherz (2024) isolieren morphologische Operationen Kanten und Orientierungen; das Gitter von
     kariertem Papier blieb dort sichtbar.
  4. **Gewichteter Schwerpunkt & Kurzzeitgedächtnis mit Decay/Confidence (Pessel 2025):**
     Berechnet den intensitäts-/sättigungsgewichteten Schwerpunkt $\vec{r}_m = \frac{1}{M}\sum m_i \vec{r}_i$
     gegen flackernde Randpixel und hält Kegel bei kurzzeitiger Verdeckung durch den
     Roboterarm stabil im Weltmodell (`PegShortTermMemory`).
  5. **Set-of-Mark (SoM) Overlay (eigene Ergänzung) & M5-Konfusionsmatrix (`Praktikum_3.pdf`):**
     Zeichnet nummerierte Badges (`#1`, `#2`, ...) ins Kamerabild als direkte Eingabe
     für `ai/llm_planner.py` (Erklärbarkeit!) und liefert die M5-Evaluation gegen Ground Truth.
"""

from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
import json
import math
from pathlib import Path
from typing import Any, Optional, Sequence

import cv2
import numpy as np

from vision.calibration import (
    ArucoCalibrationSession,
    VisionCalibrationConfig,
    apply_parallax_correction_mm,
    pixel_to_world_mm,
)


PEG_COLORS: tuple[str, ...] = ("Blau", "Rot", "Grün", "Gelb", "Schwarz", "Lila")

# Farbenblinden-taugliche BGR-Anzeigefarben für das Set-of-Mark-Overlay (Okabe-Ito)
OVERLAY_BGR: dict[str, tuple[int, int, int]] = {
    "Blau": (178, 114, 0),
    "Rot": (0, 94, 213),
    "Grün": (115, 158, 0),
    "Gelb": (0, 159, 230),
    "Schwarz": (40, 40, 40),
    "Lila": (167, 121, 204),
}

# Standard-HSV-Bereiche (OpenCV: H in 0..179, S in 0..255, V in 0..255)
# Jede Farbe darf eine Liste aus (lower, upper)-Intervallen haben (z. B. Rot über 0°/180°).
DEFAULT_HSV_RANGES: dict[str, list[tuple[tuple[int, int, int], tuple[int, int, int]]]] = {
    "Rot": [
        ((0, 95, 70), (10, 255, 255)),
        ((170, 95, 70), (179, 255, 255)),
    ],
    "Gelb": [
        ((18, 95, 90), (36, 255, 255)),
    ],
    "Grün": [
        ((42, 75, 60), (88, 255, 255)),
    ],
    "Blau": [
        ((96, 85, 65), (128, 255, 255)),
    ],
    "Lila": [
        ((130, 60, 60), (165, 255, 255)),
    ],
    "Schwarz": [
        ((0, 0, 0), (179, 85, 68)),
    ],
}


@dataclass(frozen=True)
class PegDetectorConfig:
    """Parameter für Vorverarbeitung, Filterung, Parallaxe und Kurzzeitgedächtnis."""

    # 1. Zeitlicher Tiefpass (nach Mannherz 2024; Fenstergröße eigene Wahl)
    temporal_window: int = 4

    # 2. Beleuchtungsnormalisierung auf V-Kanal (Ruiz Holtgrefe 2025)
    # "clahe" (empfohlen), "global_he" (klassischer Histogrammausgleich) oder "none"
    illumination_mode: str = "clahe"
    clahe_clip_limit: float = 2.0
    clahe_grid_size: tuple[int, int] = (8, 8)

    # 3. Morphologische Filterung gegen DIN-A3-Millimeterpapier (eigene Übertragung, nicht aus Mannherz 2024)
    morph_open_kernel: int = 5
    morph_close_kernel: int = 5
    min_area_px: float = 80.0
    max_area_px: float = 12000.0
    min_circularity: float = 0.25

    # 4. Kegel-Parallaxenkorrektur (ANF-HW-02: Kegelhöhe 24 mm -> Mitte 12 mm)
    peg_height_mm: float = 12.0
    h_cam_mm: float = 450.0
    x_cam_mm: float = 0.0
    y_cam_mm: float = 105.0

    # 5. Kurzzeitgedächtnis mit Decay & Confidence gegen Okklusion (Pessel 2025)
    memory_enabled: bool = True
    match_radius_mm: float = 16.0
    match_radius_px: float = 28.0
    decay_max: int = 12
    conf_init: float = 1.0
    conf_inc: float = 1.5
    conf_dec: float = 0.4
    conf_max: float = 10.0
    conf_min_visible: float = 0.5

    hsv_ranges: dict[str, list[tuple[tuple[int, int, int], tuple[int, int, int]]]] = field(
        default_factory=lambda: {k: list(v) for k, v in DEFAULT_HSV_RANGES.items()}
    )

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> "PegDetectorConfig":
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError(
                "PyYAML ist nicht installiert. Bitte `pip install pyyaml` ausführen."
            ) from exc

        raw: dict[str, Any] = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8")) or {}
        sec = raw.get("peg_detector", {})
        vcal = raw.get("vision_calibration", {})
        merged = {
            "h_cam_mm": vcal.get("h_cam_mm", 450.0),
            "x_cam_mm": vcal.get("x_cam_mm", 0.0),
            "y_cam_mm": vcal.get("y_cam_mm", 105.0),
            **sec,
        }
        kwargs: dict[str, Any] = {}
        for f_name in cls.__dataclass_fields__:
            if f_name in merged and merged[f_name] is not None:
                if f_name == "clahe_grid_size":
                    kwargs[f_name] = (int(merged[f_name][0]), int(merged[f_name][1]))
                elif f_name == "hsv_ranges":
                    kwargs[f_name] = {
                        str(c): [(tuple(int(x) for x in lo), tuple(int(x) for x in hi)) for lo, hi in pairs]
                        for c, pairs in merged[f_name].items()
                    }
                else:
                    kwargs[f_name] = merged[f_name]
        return cls(**kwargs)


@dataclass
class DetectedPeg:
    """Einzelner erkannter (oder im Kurzzeitgedächtnis gehaltener) Holzspielkegel."""

    mark_id: int
    color: str
    pixel_xy: tuple[float, float]
    bbox_px: tuple[int, int, int, int]  # (x, y, w, h)
    area_px: float
    world_xy_mm: Optional[tuple[float, float]] = None
    confidence: float = 1.0
    decay: int = 1
    occluded: bool = False  # True = aktuell im Bild verdeckt, aus Kurzzeitgedächtnis gehalten

    def to_dict(self) -> dict[str, Any]:
        return {
            "mark_id": self.mark_id,
            "color": self.color,
            "world_x_mm": round(self.world_xy_mm[0], 2) if self.world_xy_mm else None,
            "world_y_mm": round(self.world_xy_mm[1], 2) if self.world_xy_mm else None,
            "pixel_x": round(self.pixel_xy[0], 1),
            "pixel_y": round(self.pixel_xy[1], 1),
            "confidence": round(self.confidence, 2),
            "occluded": self.occluded,
        }


# ---------------------------------------------------------------------------
# 1. Modulare Vorverarbeitungs-Bausteine (einzeln test- & erklärbar)
# ---------------------------------------------------------------------------
class TemporalLowPassFilter:
    """Gleitendes zeitliches Mittel über `window_size` Frames (zeitlicher Tiefpass nach Mannherz 2024; das Ziel Kunstlichtflackern ist eigene Übertragung)."""

    def __init__(self, window_size: int = 4):
        self.window_size = max(1, int(window_size))
        self._buffer: deque[np.ndarray] = deque(maxlen=self.window_size)

    def reset(self) -> None:
        self._buffer.clear()

    def update(self, frame_bgr: np.ndarray) -> np.ndarray:
        f32 = frame_bgr.astype(np.float32)
        if self._buffer and self._buffer[0].shape != f32.shape:
            self._buffer.clear()
        self._buffer.append(f32)
        mean_frame = np.mean(self._buffer, axis=0)
        return np.clip(np.round(mean_frame), 0, 255).astype(np.uint8)


def normalize_illumination_hsv(
    frame_bgr: np.ndarray,
    mode: str = "clahe",
    clahe_clip_limit: float = 2.0,
    clahe_grid_size: tuple[int, int] = (8, 8),
) -> np.ndarray:
    """Konvertiert BGR -> HSV und normalisiert den V-Kanal per Histogrammausgleich (Ruiz Holtgrefe 2025).

    Bewusst auf dem Helligkeitskanal (V), damit die Farbtöne (H) der 6 Kegel stabil bleiben
    und kein 8-Bit-Quantisierungsrauschen wie bei inverser Gammakorrektur entsteht.
    """
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    if mode == "none":
        return hsv
    h, s, v = cv2.split(hsv)
    if mode == "global_he":
        v_eq = cv2.equalizeHist(v)
    elif mode == "clahe":
        clahe = cv2.createCLAHE(clipLimit=float(clahe_clip_limit), tileGridSize=clahe_grid_size)
        v_eq = clahe.apply(v)
    else:
        raise ValueError(f"Unbekannter illumination_mode: {mode!r}")
    return cv2.merge((h, s, v_eq))


def extract_color_mask(
    hsv_img: np.ndarray,
    ranges: Sequence[tuple[tuple[int, int, int], tuple[int, int, int]]],
    morph_open_kernel: int = 5,
    morph_close_kernel: int = 5,
) -> np.ndarray:
    """Segmentiert eine Kegelfarbe und entfernt per morphologischem Öffnen Millimeterpapier-Linien."""
    mask = np.zeros(hsv_img.shape[:2], dtype=np.uint8)
    for lo, hi in ranges:
        part = cv2.inRange(hsv_img, np.asarray(lo, dtype=np.uint8), np.asarray(hi, dtype=np.uint8))
        mask = cv2.bitwise_or(mask, part)

    if morph_open_kernel > 1:
        k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (morph_open_kernel, morph_open_kernel))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k_open)
    if morph_close_kernel > 1:
        k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (morph_close_kernel, morph_close_kernel))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k_close)
    return mask


def compute_weighted_centroid(
    contour: np.ndarray,
    hsv_img: np.ndarray,
    color_name: str,
) -> tuple[float, float]:
    """Berechnet den gewichteten Schwerpunkt r_m = (1/M) * sum(m_i * r_i) (Pessel 2025).

    Bei bunten Kegeln gewichtet die Sättigung S (Kegelmitte > flackernder Rand),
    bei schwarzen Kegeln die Dunkelheit (255 - V).
    """
    x, y, w, h = cv2.boundingRect(contour)
    roi_mask = np.zeros((h, w), dtype=np.uint8)
    shifted = contour - np.array([[[x, y]]], dtype=contour.dtype)
    cv2.drawContours(roi_mask, [shifted], -1, 255, thickness=-1)

    roi_hsv = hsv_img[y : y + h, x : x + w]
    if color_name == "Schwarz":
        weights = (255.0 - roi_hsv[:, :, 2].astype(np.float64)) * (roi_mask > 0)
    else:
        weights = (roi_hsv[:, :, 1].astype(np.float64) + 1.0) * (roi_mask > 0)

    total_mass = float(weights.sum())
    if total_mass <= 1e-6:
        m = cv2.moments(contour)
        if m["m00"] > 1e-6:
            return (m["m10"] / m["m00"], m["m01"] / m["m00"])
        return (x + w / 2.0, y + h / 2.0)

    ys_idx, xs_idx = np.indices((h, w), dtype=np.float64)
    cx = x + float((xs_idx * weights).sum() / total_mass)
    cy = y + float((ys_idx * weights).sum() / total_mass)
    return (cx, cy)


# ---------------------------------------------------------------------------
# 2. Kurzzeitgedächtnis mit Decay & Confidence gegen Okklusion (Pessel 2025)
# ---------------------------------------------------------------------------
class PegShortTermMemory:
    """Hält Kegel über Decay- und Confidence-Werte stabil, wenn der Arm die Kamera verdeckt."""

    def __init__(self, cfg: PegDetectorConfig):
        self.cfg = cfg
        self._tracks: list[DetectedPeg] = []
        self._next_mark_id: int = 1

    def reset(self) -> None:
        self._tracks.clear()
        self._next_mark_id = 1

    def _distance(self, a: DetectedPeg, b: DetectedPeg) -> tuple[float, float]:
        if a.world_xy_mm is not None and b.world_xy_mm is not None:
            return math.dist(a.world_xy_mm, b.world_xy_mm), self.cfg.match_radius_mm
        return math.dist(a.pixel_xy, b.pixel_xy), self.cfg.match_radius_px

    def update(self, raw_detections: Sequence[DetectedPeg]) -> list[DetectedPeg]:
        matched_track_ids: set[int] = set()

        # 1) Alle existierenden Einträge um einen Zeitschritt verfallen lassen
        for tr in self._tracks:
            tr.decay -= 1
            tr.confidence = max(0.0, tr.confidence - self.cfg.conf_dec)
            tr.occluded = True

        # 2) Neue Detektionen gleicher Farbe nächstem Track zuordnen
        for det in raw_detections:
            best_track: Optional[DetectedPeg] = None
            best_dist = float("inf")
            for tr in self._tracks:
                if tr.mark_id in matched_track_ids or tr.color != det.color:
                    continue
                d, limit = self._distance(tr, det)
                if d <= limit and d < best_dist:
                    best_dist = d
                    best_track = tr

            if best_track is not None:
                matched_track_ids.add(best_track.mark_id)
                # Exponentielle Glättung der Position für ruhige Zielkoordinaten
                best_track.pixel_xy = (
                    0.5 * best_track.pixel_xy[0] + 0.5 * det.pixel_xy[0],
                    0.5 * best_track.pixel_xy[1] + 0.5 * det.pixel_xy[1],
                )
                if det.world_xy_mm is not None:
                    if best_track.world_xy_mm is not None:
                        best_track.world_xy_mm = (
                            0.5 * best_track.world_xy_mm[0] + 0.5 * det.world_xy_mm[0],
                            0.5 * best_track.world_xy_mm[1] + 0.5 * det.world_xy_mm[1],
                        )
                    else:
                        best_track.world_xy_mm = det.world_xy_mm
                best_track.bbox_px = det.bbox_px
                best_track.area_px = det.area_px
                best_track.decay = self.cfg.decay_max
                best_track.confidence = min(self.cfg.conf_max, best_track.confidence + self.cfg.conf_inc)
                best_track.occluded = False
            else:
                new_peg = DetectedPeg(
                    mark_id=self._next_mark_id,
                    color=det.color,
                    pixel_xy=det.pixel_xy,
                    bbox_px=det.bbox_px,
                    area_px=det.area_px,
                    world_xy_mm=det.world_xy_mm,
                    confidence=self.cfg.conf_init,
                    decay=self.cfg.decay_max,
                    occluded=False,
                )
                self._next_mark_id += 1
                self._tracks.append(new_peg)
                matched_track_ids.add(new_peg.mark_id)

        # 3) Abgelaufene Einträge vergessen
        self._tracks = [
            tr for tr in self._tracks if tr.decay > 0 or tr.confidence >= self.cfg.conf_min_visible
        ]
        return sorted(self._tracks, key=lambda p: p.mark_id)


# ---------------------------------------------------------------------------
# 3. Hauptklasse PegDetector + Set-of-Mark-Overlay
# ---------------------------------------------------------------------------
class PegDetector:
    """Komplette OpenCV-Erkennungspipeline für die 6 Holzspielkegel (Baseline für M5 & LLM-Input)."""

    def __init__(self, config: Optional[PegDetectorConfig] = None):
        self.cfg = config or PegDetectorConfig()
        self._temporal = TemporalLowPassFilter(self.cfg.temporal_window)
        self._memory = PegShortTermMemory(self.cfg)
        self.last_masks: dict[str, np.ndarray] = {}
        self.last_hsv_norm: Optional[np.ndarray] = None

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> "PegDetector":
        return cls(PegDetectorConfig.from_yaml(yaml_path))

    def reset(self) -> None:
        self._temporal.reset()
        self._memory.reset()

    def detect(
        self,
        frame_bgr: np.ndarray,
        homography: Optional[np.ndarray] = None,
        roi_mask: Optional[np.ndarray] = None,
    ) -> list[DetectedPeg]:
        """Erkennt Kegel im Bild, korrigiert Parallaxe und aktualisiert das Kurzzeitgedächtnis."""
        # Schritt 1: Zeitliches Tiefpassfilter gegen Kunstlichtflackern
        filtered_bgr = self._temporal.update(frame_bgr)

        # Schritt 2: Histogrammausgleich / CLAHE auf dem V-Kanal (Beleuchtungsrobustheit)
        hsv_norm = normalize_illumination_hsv(
            filtered_bgr,
            mode=self.cfg.illumination_mode,
            clahe_clip_limit=self.cfg.clahe_clip_limit,
            clahe_grid_size=self.cfg.clahe_grid_size,
        )
        self.last_hsv_norm = hsv_norm
        self.last_masks = {}

        raw_detections: list[DetectedPeg] = []
        tmp_id = 1

        # Schritt 3 & 4: Farbsegmentierung + Millimeterpapier-Filter + gewichteter Schwerpunkt
        for color_name, ranges in self.cfg.hsv_ranges.items():
            mask = extract_color_mask(
                hsv_norm,
                ranges,
                morph_open_kernel=self.cfg.morph_open_kernel,
                morph_close_kernel=self.cfg.morph_close_kernel,
            )
            if roi_mask is not None:
                mask = cv2.bitwise_and(mask, roi_mask)
            self.last_masks[color_name] = mask

            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for cnt in contours:
                area = float(cv2.contourArea(cnt))
                if not (self.cfg.min_area_px <= area <= self.cfg.max_area_px):
                    continue
                peri = float(cv2.arcLength(cnt, True))
                circ = (4.0 * math.pi * area / (peri * peri)) if peri > 1e-6 else 0.0
                if circ < self.cfg.min_circularity:
                    continue

                cx, cy = compute_weighted_centroid(cnt, hsv_norm, color_name)
                bbox = cv2.boundingRect(cnt)

                world_xy: Optional[tuple[float, float]] = None
                if homography is not None:
                    proj_mm = pixel_to_world_mm(np.array([[cx, cy]], dtype=np.float64), homography)[0]
                    corr_mm = apply_parallax_correction_mm(
                        proj_mm,
                        object_height_mm=self.cfg.peg_height_mm,
                        h_cam_mm=self.cfg.h_cam_mm,
                        cam_xy_mm=(self.cfg.x_cam_mm, self.cfg.y_cam_mm),
                    )
                    world_xy = (float(corr_mm[0]), float(corr_mm[1]))

                raw_detections.append(
                    DetectedPeg(
                        mark_id=tmp_id,
                        color=color_name,
                        pixel_xy=(cx, cy),
                        bbox_px=(int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])),
                        area_px=area,
                        world_xy_mm=world_xy,
                        confidence=1.0,
                        decay=self.cfg.decay_max,
                        occluded=False,
                    )
                )
                tmp_id += 1

        # Schritt 5: Kurzzeitgedächtnis gegen kurzzeitige Verdeckung durch den Roboterarm
        if self.cfg.memory_enabled:
            return self._memory.update(raw_detections)
        return raw_detections


def render_set_of_mark_overlay(
    frame_bgr: np.ndarray,
    pegs: Sequence[DetectedPeg],
    show_world_coords: bool = True,
) -> np.ndarray:
    """Zeichnet das Set-of-Mark-Overlay (#1, #2, ...) für das multimodale LLM & Explainability."""
    vis = frame_bgr.copy()
    for peg in pegs:
        color_bgr = OVERLAY_BGR.get(peg.color, (128, 128, 128))
        x, y, w, h = peg.bbox_px
        cx, cy = int(round(peg.pixel_xy[0])), int(round(peg.pixel_xy[1]))

        # Verdeckte (aus Gedächtnis gehaltene) Kegel gestrichelt / dünner kennzeichnen
        thickness = 1 if peg.occluded else 2
        cv2.rectangle(vis, (x, y), (x + w, y + h), color_bgr, thickness)
        cv2.drawMarker(vis, (cx, cy), color_bgr, cv2.MARKER_CROSS, 10, 2)

        # Gut lesbares rundes Nummerierungs-Badge (#ID) für Set-of-Mark-Prompting
        badge_r = 12
        bx = max(badge_r + 2, x)
        by = max(badge_r + 2, y - 8)
        cv2.circle(vis, (bx, by), badge_r, color_bgr, -1)
        cv2.circle(vis, (bx, by), badge_r, (255, 255, 255), 1)
        id_txt = str(peg.mark_id)
        cv2.putText(
            vis,
            id_txt,
            (bx - (5 if len(id_txt) == 1 else 9), by + 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        # Beschriftung: Farbe + Weltkoordinaten (oder Okklusions-Hinweis)
        label = f"{peg.color}"
        if show_world_coords and peg.world_xy_mm is not None:
            label += f" ({peg.world_xy_mm[0]:.0f},{peg.world_xy_mm[1]:.0f})"
        if peg.occluded:
            label += " [MEM]"
        cv2.putText(
            vis,
            label,
            (bx + badge_r + 4, by + 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            color_bgr,
            2,
            cv2.LINE_AA,
        )

    return vis


def pegs_to_llm_context(pegs: Sequence[DetectedPeg]) -> dict[str, Any]:
    """Serialisiert erkannte Kegel als kompaktes JSON-Weltmodell für `ai/llm_planner.py`."""
    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "count": len(pegs),
        "pegs": [p.to_dict() for p in pegs],
    }


# ---------------------------------------------------------------------------
# 4. M5-Evaluations-Helper: Konfusionsmatrix, Precision, Recall, FPR
# ---------------------------------------------------------------------------
def evaluate_confusion_matrix(
    predictions: Sequence[DetectedPeg],
    ground_truth: Sequence[tuple[str, float, float]],
    tolerance_mm: float = 12.0,
    class_names: Sequence[str] = PEG_COLORS,
) -> tuple[np.ndarray, dict[str, dict[str, float]]]:
    """Berechnet die (K+1)x(K+1)-Konfusionsmatrix (6 Farben + Hintergrund) & Metriken für M5.

    - `ground_truth`: Liste aus `(wahre_farbe, x_mm, y_mm)`
    - Letzte Zeile/Spalte (`len(class_names)`): Klasse `"Hintergrund"` (für FP und FN).
    - Direkt kompatibel mit `templates/din_plot_template.py::plot_confusion_matrix`.
    """
    labels = list(class_names) + ["Hintergrund"]
    bg_idx = len(class_names)
    idx_of = {name: i for i, name in enumerate(labels)}
    cm = np.zeros((len(labels), len(labels)), dtype=int)

    used_preds: set[int] = set()
    for gt_color, gx, gy in ground_truth:
        best_i: Optional[int] = None
        best_d = float("inf")
        for i, p in enumerate(predictions):
            if i in used_preds or p.world_xy_mm is None:
                continue
            d = math.dist((gx, gy), p.world_xy_mm)
            if d <= tolerance_mm and d < best_d:
                best_d = d
                best_i = i

        true_idx = idx_of.get(gt_color, bg_idx)
        if best_i is not None:
            used_preds.add(best_i)
            pred_idx = idx_of.get(predictions[best_i].color, bg_idx)
            cm[true_idx, pred_idx] += 1
        else:
            cm[true_idx, bg_idx] += 1  # False Negative (Kegel übersehen)

    # Nicht zugeordnete Detektionen -> False Positives (Hintergrund als Kegel erkannt)
    for i, p in enumerate(predictions):
        if i not in used_preds:
            pred_idx = idx_of.get(p.color, bg_idx)
            cm[bg_idx, pred_idx] += 1

    # Pro-Klasse Precision, Recall, FPR
    total = int(cm.sum())
    metrics: dict[str, dict[str, float]] = {}
    for c_name in class_names:
        c = idx_of[c_name]
        tp = int(cm[c, c])
        fp = int(cm[:, c].sum() - tp)
        fn = int(cm[c, :].sum() - tp)
        tn = total - tp - fp - fn
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        metrics[c_name] = {"precision": prec, "recall": rec, "fpr": fpr, "tp": tp, "fp": fp, "fn": fn}

    return cm, metrics


# ---------------------------------------------------------------------------
# 5. Live-Debug-CLI (Logitech C270 HD + Set-of-Mark + Masken-Umschalter)
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="Live-Kegelerkennung (OpenCV + Set-of-Mark)")
    parser.add_argument("--config", type=str, default=None, help="Pfad zur YAML-Konfiguration")
    parser.add_argument("--live", action="store_true", help="Live-Vorschau mit der Logitech C270 HD starten")
    args = parser.parse_args()

    v_cfg = VisionCalibrationConfig.from_yaml(args.config) if args.config else VisionCalibrationConfig()
    p_cfg = PegDetectorConfig.from_yaml(args.config) if args.config else PegDetectorConfig(
        h_cam_mm=v_cfg.h_cam_mm, x_cam_mm=v_cfg.x_cam_mm, y_cam_mm=v_cfg.y_cam_mm
    )

    detector = PegDetector(p_cfg)
    show_mask = False
    he_modes = ["clahe", "global_he", "none"]
    he_idx = he_modes.index(p_cfg.illumination_mode) if p_cfg.illumination_mode in he_modes else 0

    with ArucoCalibrationSession(v_cfg) as cam:
        while True:
            frame = cam.read_frame()
            if frame is None:
                continue
            pegs = detector.detect(frame, homography=cam.homography)
            vis = render_set_of_mark_overlay(frame, pegs)

            bar = (
                f"Kegel: {len(pegs)} | HE: {detector.cfg.illumination_mode} "
                f"| [c] Homographie  [h] HE-Modus  [m] Maske  [s] SoM+JSON speichern  [q] Ende"
            )
            cv2.rectangle(vis, (0, 0), (vis.shape[1], 34), (30, 30, 30), -1)
            cv2.putText(vis, bar, (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.imshow("Set-of-Mark Kegelerkennung (Logitech C270 HD)", vis)

            if show_mask and detector.last_masks:
                combined = np.zeros(frame.shape[:2], dtype=np.uint8)
                for m in detector.last_masks.values():
                    combined = cv2.bitwise_or(combined, m)
                cv2.imshow("Kombinierte Farbmaske (nach Millimeterpapier-Filter)", combined)

            key = cv2.waitKey(15) & 0xFF
            if key in (ord("q"), 27):
                break
            if key == ord("c"):
                err = cam.update_homography(frame, save_to_cache=True)
                print(f"Homographie aktualisiert: Reproj={err}" if err is not None else "4 Eck-Marker nicht sichtbar")
            if key == ord("h"):
                he_idx = (he_idx + 1) % len(he_modes)
                detector.cfg = PegDetectorConfig(**{**detector.cfg.__dict__, "illumination_mode": he_modes[he_idx]})
            if key == ord("m"):
                show_mask = not show_mask
                if not show_mask:
                    try:
                        cv2.destroyWindow("Kombinierte Farbmaske (nach Millimeterpapier-Filter)")
                    except Exception:
                        pass
            if key == ord("s"):
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                out_dir = Path("data")
                out_dir.mkdir(parents=True, exist_ok=True)
                cv2.imwrite(str(out_dir / f"som_{ts}.png"), vis)
                (out_dir / f"som_{ts}.json").write_text(
                    json.dumps(pegs_to_llm_context(pegs), indent=2, ensure_ascii=False),
                    encoding="utf-8",
                )
                print(f"Set-of-Mark & JSON gespeichert: data/som_{ts}.{{png,json}}")

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
