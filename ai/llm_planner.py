r"""High-Level LLM-Ablaufplaner mit Function Calling, Set-of-Mark, HAZOP/STPA-Wächter & JSON-Log.

Setzt die Architektur- und KI-Erklärbarkeitsvorgaben aus Projekt 2 um:
  - **Architektur (`Autonome_Systeme.docx`, `Architektur.docx`):**
    Das LLM agiert ausschließlich als Planer auf hoher Abstraktionsebene via
    Function Calling. Es hat **keinen** direkten Zugriff auf Motoren oder PWM-Werte.
    Darunter liegt eine deterministische Schutzschicht (`SafetyGuard`) und eine
    feste 9-Schritt-Pick-&-Place-Zustandsmaschine (FSM) gegen `drivers.base.RobotArmBase`.
  - **Set-of-Mark (SoM) & Multimodales Prompting (`KI-Grundlagen.docx`):**
    Kombiniert das annotierte Set-of-Mark-Kamerabild (`#1`, `#2`, ...) aus
    `vision/peg_detector.py` mit den kalibrierten Tischkoordinaten in mm. Das LLM
    referenziert Objekte nur über `mark_id` statt halluzinationsanfälliger Pixelwerte.
  - **HAZOP / STPA-Sicherheitswächter (`Safety.docx`, FMEA F2/F3/F8/F9):**
    Prüft jeden Tool-Call vor der Ausführung deterministisch auf:
      1. Schema & gültige `mark_id`
      2. „Zu weit / außerhalb“ (`is_reachable`, $z \ge z_{\min}$, Transithöhe $z_{\text{safe}}$)
      3. „Zu schnell“ (Clamping von `speed` auf $[v_{\min}, v_{\max}]$)
      4. „Falsche Reihenfolge“ (atomare 9-Schritt-FSM mit Transithöhe $z_{\text{safe}}$)
      5. „Widersprüchlich“ (Occupancy-Check am Zielplatz, Konfidenz- & Okklusionsprüfung)
      6. „Fehlendes Kommando / Timeout“ (API-Timeout, Schrittlimit, Degradation auf Fallback)
  - **Erklärbarkeit & Nachvollziehbarkeit (`RC-Servo-Roboterarm.pdf`):**
    Jeder Planungsschritt (Weltmodell, Begründung des LLM, HAZOP-Prüfergebnis,
    FSM-Ausführung, Telemetrie) wird strukturiert in ein JSON-Entscheidungslog geschrieben.

Unterstützte Backends (ohne Pflicht-SDKs, reine Python-Standardbibliothek):
  - `RuleBasedFallbackBackend`: Deterministischer Offline-Planer (Baseline & Degradation)
  - `OpenAICompatibleBackend`: OpenAI API, lokales Ollama, LM Studio, vLLM (`/v1/chat/completions`)
  - `LocalOpenAICompatibleBackend`: dasselbe, aber nur gegen einen Server auf dem Mac
    (`lokal_api_base_url`, Standard Ollama); Bilder verlassen den Rechner nicht (FMEA F11)
  - `GeminiRESTBackend`: Google Gemini REST API (`generateContent` mit `functionDeclarations`)
  - `ScriptedMockLLMBackend`: Für Unit- & SIL-Fehler-Injektionstests
"""

from __future__ import annotations

import argparse
import base64
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime
import json
import math
from pathlib import Path
import time
from typing import Any, Callable, Optional, Protocol, Sequence
from urllib import error as urllib_error
from urllib import parse as urllib_parse
from urllib import request as urllib_request

import cv2
import numpy as np

from drivers.base import ArmState, RobotArmBase
from vision.peg_detector import DetectedPeg, pegs_to_llm_context, render_set_of_mark_overlay


# ---------------------------------------------------------------------------
# 1. Konfiguration (aus config/waveshare_4dof.yaml oder so101_follower.yaml)
# ---------------------------------------------------------------------------
DEFAULT_SORTING_ZONES_MM: dict[str, list[tuple[float, float]]] = {
    "links": [(-90.0, 120.0), (-90.0, 150.0), (-60.0, 120.0), (-60.0, 150.0)],
    "mitte": [(-15.0, 155.0), (15.0, 155.0), (0.0, 130.0)],
    "rechts": [(60.0, 120.0), (60.0, 150.0), (90.0, 120.0), (90.0, 150.0)],
}


@dataclass(frozen=True)
class PlannerConfig:
    """Konfiguration für LLM-Backend, FSM-Höhen, HAZOP-Wächter und Entscheidungslog."""

    # Backend-Auswahl: "fallback", "lokal", "openai", "gemini"
    backend: str = "fallback"
    model: str = "gpt-4o-mini"
    api_base_url: str = "https://api.openai.com/v1"
    api_key_env: str = "OPENAI_API_KEY"
    api_timeout_s: float = 20.0
    # Lokales LLM auf dem Mac (Entscheidung 2026-12-14, Roadmap Schritt 3): OpenAI-kompatibler
    # Server wie Ollama; nur Adressen auf dem eigenen Rechner sind zulässig (FMEA F11)
    lokal_api_base_url: str = "http://localhost:11434/v1"
    lokal_model: str = "qwen3-vl:8b-instruct"  # [gewählt] Bild + Tools, etwa 6 GB
    lokal_api_timeout_s: float = 120.0  # erster Aufruf lädt das Modell in den Speicher
    temperature: float = 0.0
    send_som_image: bool = True

    # Deterministische FSM-Bewegungsparameter (in mm / s)
    z_greif_mm: float = 15.0
    z_place_mm: float = 18.0
    z_safe_mm: float = 55.0
    z_min_mm: float = 5.0
    min_speed: float = 0.15
    max_speed: float = 0.85
    default_speed: float = 0.5
    settle_time_s: float = 0.25

    # HAZOP / STPA & SOTIF Sicherheitsgrenzen
    min_peg_confidence: float = 0.5
    allow_occluded_pick: bool = False
    occupancy_clearance_mm: float = 18.0
    max_steps: int = 20
    max_consecutive_rejections: int = 3
    degrade_to_fallback_on_error: bool = True
    dry_run: bool = False

    # Sortierzonen (Name -> Liste freier Ablage-Slots in Tisch-mm)
    sorting_zones_mm: dict[str, list[tuple[float, float]]] = field(
        default_factory=lambda: {k: list(v) for k, v in DEFAULT_SORTING_ZONES_MM.items()}
    )

    # Audit- & Erklärbarkeits-Log
    decision_log_dir: str = "data/llm_logs"
    save_som_snapshots: bool = True

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> "PlannerConfig":
        """Lädt `llm_planner` (plus Höhen aus `workspace_scan`/`safety`) aus der Projekt-YAML."""
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError(
                "PyYAML ist nicht installiert. Bitte `pip install pyyaml` ausführen."
            ) from exc

        raw: dict[str, Any] = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8")) or {}
        sec = raw.get("llm_planner", {})
        ws = raw.get("workspace_scan", {})
        saf = raw.get("safety", {})
        merged = {
            "z_greif_mm": ws.get("z_greif_mm", 15.0),
            "z_safe_mm": ws.get("z_safe_mm", 55.0),
            "z_min_mm": saf.get("z_min_mm", 5.0),
            **sec,
        }
        kwargs: dict[str, Any] = {}
        for f_name in cls.__dataclass_fields__:
            if f_name in merged and merged[f_name] is not None:
                if f_name == "sorting_zones_mm":
                    kwargs[f_name] = {
                        str(zone): [(float(pt[0]), float(pt[1])) for pt in pts]
                        for zone, pts in merged[f_name].items()
                    }
                else:
                    kwargs[f_name] = merged[f_name]
        return cls(**kwargs)


# ---------------------------------------------------------------------------
# 2. Verbindliches Function-Calling-Tool-Schema & Datenstrukturen
# ---------------------------------------------------------------------------
TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "pick_and_place",
        "description": (
            "Greift den Kegel mit der angegebenen Set-of-Mark-ID (mark_id) und legt ihn "
            "auf dem nächsten freien Platz in einer benannten Sortierzone ab. "
            "Die sichere 9-Schritt-Bewegungssequenz (über Transithöhe z_safe) wird automatisch ausgeführt."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "mark_id": {"type": "integer", "description": "Nummer des Kegels aus dem Set-of-Mark-Overlay."},
                "target_zone": {"type": "string", "description": "Name der Ziel-Sortierzone (z. B. 'links', 'rechts', 'mitte')."},
                "speed": {"type": "number", "description": "Normierte Geschwindigkeit in (0.0, 1.0], Standard 0.5."},
                "reason": {"type": "string", "description": "Kurze, nachvollziehbare Begründung (z. B. Farbe & Kollisionsfreiheit)."},
            },
            "required": ["mark_id", "target_zone", "reason"],
        },
    },
    {
        "name": "pick_and_place_xy",
        "description": (
            "Greift den Kegel mit mark_id und legt ihn an einer expliziten Tischkoordinate "
            "(target_x_mm, target_y_mm) in Millimetern ab."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "mark_id": {"type": "integer", "description": "Nummer des Kegels aus dem Set-of-Mark-Overlay."},
                "target_x_mm": {"type": "number", "description": "Ziel-x-Koordinate auf dem Tisch in mm."},
                "target_y_mm": {"type": "number", "description": "Ziel-y-Koordinate auf dem Tisch in mm."},
                "speed": {"type": "number", "description": "Normierte Geschwindigkeit in (0.0, 1.0], Standard 0.5."},
                "reason": {"type": "string", "description": "Kurze Begründung für Zielwahl und Reihenfolge."},
            },
            "required": ["mark_id", "target_x_mm", "target_y_mm", "reason"],
        },
    },
    {
        "name": "home_arm",
        "description": "Fährt den Roboterarm sicher in die definierte Park-/Home-Position (z. B. für freie Kamerasicht).",
        "parameters": {
            "type": "object",
            "properties": {
                "reason": {"type": "string", "description": "Begründung für die Fahrt in die Home-Position."},
            },
            "required": ["reason"],
        },
    },
    {
        "name": "ask_human",
        "description": (
            "SOTIF-Rückfrage an den Menschen, wenn die Szene mehrdeutig ist, Kegel verdeckt sind "
            "oder die Anweisung nicht eindeutig und sicher ausführbar ist."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "question": {"type": "string", "description": "Konkrete Rückfrage an die Bedienperson."},
                "reason": {"type": "string", "description": "Warum eine sichere autonome Entscheidung nicht möglich ist."},
            },
            "required": ["question", "reason"],
        },
    },
    {
        "name": "finish_task",
        "description": "Beendet den Sortierauftrag, sobald alle geforderten Kegel korrekt einsortiert sind.",
        "parameters": {
            "type": "object",
            "properties": {
                "summary": {"type": "string", "description": "Kurze Zusammenfassung der ausgeführten Aktionen."},
            },
            "required": ["summary"],
        },
    },
]


@dataclass(frozen=True)
class ToolCall:
    """Ein einzelner strukturierter Funktionsaufruf des LLM (oder Fallback-Planers)."""

    name: str
    arguments: dict[str, Any]
    raw_text: str = ""
    backend_name: str = "unknown"
    latency_ms: float = 0.0


@dataclass(frozen=True)
class SafetyCheckResult:
    """Ergebnis des deterministischen HAZOP/STPA-Sicherheitswächters."""

    approved: bool
    verdict: str  # "APPROVED", "CLAMPED", "REJECTED"
    hazop_rules_triggered: tuple[str, ...] = ()
    reasons: tuple[str, ...] = ()
    sanitized_call: Optional[ToolCall] = None
    resolved_pick_xy_mm: Optional[tuple[float, float]] = None
    resolved_place_xy_mm: Optional[tuple[float, float]] = None


# ---------------------------------------------------------------------------
# 3. Set-of-Mark Prompt-Aufbau
# ---------------------------------------------------------------------------
def build_som_system_prompt(cfg: PlannerConfig) -> str:
    """Erzeugt den System-Prompt für multimodales Set-of-Mark Function Calling."""
    zones_desc = ", ".join(
        f"'{z}' ({len(pts)} Plätze)" for z, pts in sorted(cfg.sorting_zones_mm.items())
    )
    return (
        "Du bist ein High-Level-Ablaufplaner für einen Roboterarm, der bunte Holzspielkegel "
        "(24x12 mm, Farben: Blau, Rot, Grün, Gelb, Schwarz, Lila) auf einem Tisch sortiert.\n"
        "ARCHITEKTUR & SICHERHEIT:\n"
        "- Du gibst NIEMALS direkte Motor- oder Winkelbefehle aus, sondern rufst exakt EINE "
        "der bereitgestellten Funktionen pro Schritt auf.\n"
        "- Alle Tischkoordinaten sind in mm (x nach rechts, y nach vorne, z nach oben).\n"
        "- Verfügbare Sortierzonen: " + zones_desc + ".\n"
        "- Wähle bei mehreren Kegeln bevorzugt freistehende bzw. vordere Kegel (kleineres y), "
        "damit der Greifer keine anderen Kegel umstößt.\n"
        "- Referenziere Kegel ausschließlich über ihre Set-of-Mark-Nummer `mark_id`.\n"
        "- Gib im Feld `reason` IMMER eine knappe, überprüfbare Begründung an (Erklärbarkeit).\n"
        "- SOTIF-Regel: Wenn die Szene unklar ist, Kegel verdeckt sind (`occluded: true`) oder "
        "kein sicherer Zug existiert, rufe `ask_human` statt zu raten. Wenn alles erledigt ist, rufe `finish_task`."
    )


def build_som_user_prompt(
    instruction: str,
    pegs: Sequence[DetectedPeg],
    cfg: PlannerConfig,
    history_summary: Sequence[dict[str, Any]],
) -> str:
    """Baut den strukturierten Nutzereingabe-Prompt inkl. Weltmodell & bisherigem Verlauf."""
    world_json = json.dumps(pegs_to_llm_context(pegs), ensure_ascii=False, indent=2)
    zones_json = json.dumps(
        {z: [[round(x, 1), round(y, 1)] for x, y in pts] for z, pts in cfg.sorting_zones_mm.items()},
        ensure_ascii=False,
    )
    hist_tail = list(history_summary[-5:])
    hist_json = json.dumps(hist_tail, ensure_ascii=False, indent=2)
    return (
        f"AUFTRAG: {instruction}\n\n"
        f"AKTUELLES WELTMODELL (Set-of-Mark-Kegel in Tisch-mm):\n{world_json}\n\n"
        f"SORTIERZONEN (Koordinaten in mm):\n{zones_json}\n\n"
        f"BISHERIGE SCHRITTE (letzte {len(hist_tail)}):\n{hist_json}\n\n"
        "Wähle jetzt exakt den nächsten sinnvollen Tool-Aufruf."
    )


def encode_image_png_base64(image_bgr: np.ndarray) -> str:
    """Kodiert ein OpenCV-BGR-Bild als Base64-PNG für multimodale APIs."""
    ok, buf = cv2.imencode(".png", image_bgr)
    if not ok:
        raise RuntimeError("PNG-Kodierung des Set-of-Mark-Bildes fehlgeschlagen.")
    return base64.b64encode(buf.tobytes()).decode("ascii")


# ---------------------------------------------------------------------------
# 4. HAZOP / STPA Deterministischer Sicherheitswächter (SafetyGuard)
# ---------------------------------------------------------------------------
class SafetyGuard:
    r"""Deterministische Schutzschicht zwischen LLM-Planer und `RobotArmBase`.

    Setzt alle 5 HAZOP/STPA-Prüfregeln (FMEA F2, F3, F8, F9) verbindlich durch:
      - Schema & bekannte Tool-Namen
      - Zu weit / außerhalb (`is_reachable` für Pick, Place und `z_safe_mm` + $z \ge z_{\min}$)
      - Zu schnell (Clamping von `speed` auf `[min_speed, max_speed]`)
      - Widersprüchlich (gültige `mark_id`, Konfidenz- & Okklusionsprüfung, Occupancy-Check am Ziel)
      - Falsche Reihenfolge (atomare FSM-Ausführung, kein direkter Roh-Move durch LLM)
    """

    VALID_TOOLS = {t["name"] for t in TOOL_DEFINITIONS}

    def __init__(self, cfg: PlannerConfig):
        self.cfg = cfg

    def _is_point_occupied(
        self,
        xy_mm: tuple[float, float],
        pegs: Sequence[DetectedPeg],
        ignore_mark_id: Optional[int] = None,
    ) -> Optional[DetectedPeg]:
        """Prüft, ob am Zielpunkt bereits ein anderer Kegel innerhalb `occupancy_clearance_mm` steht."""
        for p in pegs:
            if ignore_mark_id is not None and p.mark_id == ignore_mark_id:
                continue
            if p.world_xy_mm is None:
                continue
            if math.dist(xy_mm, p.world_xy_mm) < self.cfg.occupancy_clearance_mm:
                return p
        return None

    def _find_free_slot_in_zone(
        self,
        zone_name: str,
        pegs: Sequence[DetectedPeg],
        arm: RobotArmBase,
        ignore_mark_id: int,
    ) -> Optional[tuple[float, float]]:
        slots = self.cfg.sorting_zones_mm.get(zone_name)
        if not slots:
            return None
        for slot_xy in slots:
            if self._is_point_occupied(slot_xy, pegs, ignore_mark_id=ignore_mark_id) is not None:
                continue
            if (
                arm.is_reachable(slot_xy[0], slot_xy[1], self.cfg.z_safe_mm)
                and arm.is_reachable(slot_xy[0], slot_xy[1], self.cfg.z_place_mm)
            ):
                return slot_xy
        return None

    def validate(
        self,
        call: ToolCall,
        pegs: Sequence[DetectedPeg],
        arm: RobotArmBase,
    ) -> SafetyCheckResult:
        rules: list[str] = []
        reasons: list[str] = []

        # 1) Tool-Name prüfen
        if call.name not in self.VALID_TOOLS:
            return SafetyCheckResult(
                approved=False,
                verdict="REJECTED",
                hazop_rules_triggered=("SCHEMA_UNKNOWN_TOOL",),
                reasons=(f"Unbekannter Funktionsname vom LLM: {call.name!r}",),
            )

        args = dict(call.arguments)

        # Unkritische Kontroll-Tools direkt durchlassen (mit Schema-Check)
        if call.name in ("home_arm", "ask_human", "finish_task"):
            return SafetyCheckResult(
                approved=True,
                verdict="APPROVED",
                sanitized_call=call,
            )

        # 2) Gemeinsame Prüfungen für pick_and_place / pick_and_place_xy
        if "mark_id" not in args:
            return SafetyCheckResult(
                approved=False,
                verdict="REJECTED",
                hazop_rules_triggered=("SCHEMA_MISSING_ARG",),
                reasons=("Pflichtparameter 'mark_id' fehlt.",),
            )

        try:
            mark_id = int(args["mark_id"])
        except (TypeError, ValueError):
            return SafetyCheckResult(
                approved=False,
                verdict="REJECTED",
                hazop_rules_triggered=("SCHEMA_INVALID_TYPE",),
                reasons=(f"Ungültige mark_id: {args['mark_id']!r}",),
            )

        peg_map = {p.mark_id: p for p in pegs}
        peg = peg_map.get(mark_id)
        if peg is None:
            return SafetyCheckResult(
                approved=False,
                verdict="REJECTED",
                hazop_rules_triggered=("HAZOP_WIDERSPRUECHLICH_UNKNOWN_ID",),
                reasons=(f"Kegel #{mark_id} existiert im aktuellen Weltmodell nicht (Halluzination).",),
            )

        if peg.world_xy_mm is None:
            return SafetyCheckResult(
                approved=False,
                verdict="REJECTED",
                hazop_rules_triggered=("SOTIF_NO_WORLD_COORDS",),
                reasons=(f"Kegel #{mark_id} hat keine kalibrierten Tischkoordinaten (Homographie fehlt).",),
            )

        # SOTIF: Konfidenz & Okklusion prüfen (FMEA F9)
        if peg.occluded and not self.cfg.allow_occluded_pick:
            return SafetyCheckResult(
                approved=False,
                verdict="REJECTED",
                hazop_rules_triggered=("SOTIF_OCCLUDED_TARGET",),
                reasons=(f"Kegel #{mark_id} ist aktuell verdeckt ([MEM]) – Greifen aus Sicherheitsgründen blockiert.",),
            )
        if peg.confidence < self.cfg.min_peg_confidence:
            return SafetyCheckResult(
                approved=False,
                verdict="REJECTED",
                hazop_rules_triggered=("SOTIF_LOW_CONFIDENCE",),
                reasons=(
                    f"Konfidenz für Kegel #{mark_id} ({peg.confidence:.2f}) unter Schwellwert {self.cfg.min_peg_confidence:.2f}.",
                ),
            )

        # 3) HAZOP „Zu schnell“: Geschwindigkeit sanft klemmen (clamping)
        raw_speed = args.get("speed", self.cfg.default_speed)
        try:
            speed_val = float(raw_speed)
        except (TypeError, ValueError):
            speed_val = self.cfg.default_speed
        clamped_speed = max(self.cfg.min_speed, min(self.cfg.max_speed, speed_val))
        was_clamped = abs(clamped_speed - speed_val) > 1e-6
        if was_clamped:
            rules.append("HAZOP_ZU_SCHNELL_CLAMPED")
            reasons.append(
                f"Geschwindigkeit {speed_val:.2f} auf zulässigen Bereich [{self.cfg.min_speed:.2f}, {self.cfg.max_speed:.2f}] -> {clamped_speed:.2f} begrenzt."
            )
        args["speed"] = clamped_speed
        args["mark_id"] = mark_id

        # 4) Tisch-Schutzgrenze prüfen
        if self.cfg.z_greif_mm < self.cfg.z_min_mm or self.cfg.z_place_mm < self.cfg.z_min_mm:
            return SafetyCheckResult(
                approved=False,
                verdict="REJECTED",
                hazop_rules_triggered=("HAZOP_ZU_WEIT_TABLE_LIMIT",),
                reasons=(f"Greif-/Ablagehöhe unterhalb harter Tischgrenze z_min={self.cfg.z_min_mm} mm.",),
            )

        # 5) Pick-Erreichbarkeit prüfen (Greifpunkt + Transithöhe z_safe)
        pick_xy = peg.world_xy_mm
        if not (
            arm.is_reachable(pick_xy[0], pick_xy[1], self.cfg.z_safe_mm)
            and arm.is_reachable(pick_xy[0], pick_xy[1], self.cfg.z_greif_mm)
        ):
            return SafetyCheckResult(
                approved=False,
                verdict="REJECTED",
                hazop_rules_triggered=("HAZOP_ZU_WEIT_PICK_UNREACHABLE",),
                reasons=(f"Kegel #{mark_id} bei ({pick_xy[0]:.1f}, {pick_xy[1]:.1f}) mm ist kinematisch nicht erreichbar.",),
            )

        # 6) Zielpunkt auflösen & HAZOP „Widersprüchlich“ (Occupancy) + „Zu weit“ prüfen
        place_xy: Optional[tuple[float, float]] = None
        if call.name == "pick_and_place":
            zone = str(args.get("target_zone", "")).strip()
            if zone not in self.cfg.sorting_zones_mm:
                return SafetyCheckResult(
                    approved=False,
                    verdict="REJECTED",
                    hazop_rules_triggered=("HAZOP_WIDERSPRUECHLICH_UNKNOWN_ZONE",),
                    reasons=(f"Unbekannte Sortierzone: {zone!r}. Erlaubt: {sorted(self.cfg.sorting_zones_mm)}",),
                )
            place_xy = self._find_free_slot_in_zone(zone, pegs, arm, ignore_mark_id=mark_id)
            if place_xy is None:
                return SafetyCheckResult(
                    approved=False,
                    verdict="REJECTED",
                    hazop_rules_triggered=("HAZOP_WIDERSPRUECHLICH_ZONE_FULL",),
                    reasons=(f"Kein freier, erreichbarer Ablageplatz in Zone '{zone}' verfügbar.",),
                )
        else:  # pick_and_place_xy
            try:
                tx = float(args["target_x_mm"])
                ty = float(args["target_y_mm"])
            except (KeyError, TypeError, ValueError):
                return SafetyCheckResult(
                    approved=False,
                    verdict="REJECTED",
                    hazop_rules_triggered=("SCHEMA_INVALID_COORDS",),
                    reasons=("Ungültige oder fehlende Zielkoordinaten target_x_mm / target_y_mm.",),
                )
            place_xy = (tx, ty)
            blocker = self._is_point_occupied(place_xy, pegs, ignore_mark_id=mark_id)
            if blocker is not None:
                return SafetyCheckResult(
                    approved=False,
                    verdict="REJECTED",
                    hazop_rules_triggered=("HAZOP_WIDERSPRUECHLICH_OCCUPIED",),
                    reasons=(
                        f"Zielplatz ({tx:.1f}, {ty:.1f}) mm bereits durch Kegel #{blocker.mark_id} ({blocker.color}) belegt.",
                    ),
                )
            if not (
                arm.is_reachable(tx, ty, self.cfg.z_safe_mm)
                and arm.is_reachable(tx, ty, self.cfg.z_place_mm)
            ):
                return SafetyCheckResult(
                    approved=False,
                    verdict="REJECTED",
                    hazop_rules_triggered=("HAZOP_ZU_WEIT_PLACE_UNREACHABLE",),
                    reasons=(f"Zielkoordinate ({tx:.1f}, {ty:.1f}) mm liegt außerhalb des Arbeitsraums.",),
                )

        sanitized = ToolCall(
            name=call.name,
            arguments=args,
            raw_text=call.raw_text,
            backend_name=call.backend_name,
            latency_ms=call.latency_ms,
        )
        return SafetyCheckResult(
            approved=True,
            verdict="CLAMPED" if was_clamped else "APPROVED",
            hazop_rules_triggered=tuple(rules),
            reasons=tuple(reasons),
            sanitized_call=sanitized,
            resolved_pick_xy_mm=pick_xy,
            resolved_place_xy_mm=place_xy,
        )


# ---------------------------------------------------------------------------
# 5. Atomare Pick-&-Place-Zustandsmaschine (FSM) gegen RobotArmBase
# ---------------------------------------------------------------------------
def execute_pick_and_place_fsm(
    arm: RobotArmBase,
    pick_xy_mm: tuple[float, float],
    place_xy_mm: tuple[float, float],
    speed: float,
    cfg: PlannerConfig,
) -> tuple[bool, list[str]]:
    """Führt eine kollisionsfreie 9-Schritt-FSM aus (HAZOP: verhindert falsche Reihenfolge)."""
    trace: list[str] = []
    px, py = pick_xy_mm
    tx, ty = place_xy_mm

    def _step(label: str, action: Callable[[], bool]) -> bool:
        if cfg.dry_run:
            trace.append(f"DRY_RUN:{label}")
            return True
        try:
            ok = action()
        except Exception as exc:  # z. B. Greiferfahrt der Firmware abgebrochen (FMEA F10)
            trace.append(f"FAIL:{label}:{exc}")
            return False
        trace.append(f"{'OK' if ok else 'FAIL'}:{label}")
        if ok and cfg.settle_time_s > 0:
            time.sleep(cfg.settle_time_s)
        return ok

    # 1) Greifer öffnen
    if not _step("OPEN_GRIPPER", lambda: (arm.set_gripper(1.0) or True)):
        return False, trace
    # 2) Über Greifpunkt auf Transithöhe z_safe fahren
    if not _step("TRANSIT_ABOVE_PICK", lambda: arm.move_to(px, py, cfg.z_safe_mm, speed=speed)):
        return False, trace
    # 3) Senkrecht auf Greifhöhe absenken
    if not _step("DESCEND_PICK", lambda: arm.move_to(px, py, cfg.z_greif_mm, speed=speed)):
        return False, trace
    # 4) Greifer schließen (0.0 = Kegel sicher gegriffen)
    if not _step("CLOSE_GRIPPER", lambda: (arm.set_gripper(0.0) or True)):
        return False, trace
    # 5) Senkrecht auf Transithöhe anheben
    if not _step("LIFT_SAFE", lambda: arm.move_to(px, py, cfg.z_safe_mm, speed=speed)):
        return False, trace
    # 6) Horizontal auf Transithöhe über Zielplatz fahren
    if not _step("TRANSIT_ABOVE_PLACE", lambda: arm.move_to(tx, ty, cfg.z_safe_mm, speed=speed)):
        return False, trace
    # 7) Auf Ablagehöhe absenken
    if not _step("DESCEND_PLACE", lambda: arm.move_to(tx, ty, cfg.z_place_mm, speed=speed)):
        return False, trace
    # 8) Kegel loslassen
    if not _step("RELEASE_GRIPPER", lambda: (arm.set_gripper(1.0) or True)):
        return False, trace
    # 9) Sicher auf Transithöhe zurückziehen
    if not _step("RETRACT_SAFE", lambda: arm.move_to(tx, ty, cfg.z_safe_mm, speed=speed)):
        return False, trace

    return True, trace


# ---------------------------------------------------------------------------
# 6. LLM-Backends (Fallback, OpenAI-kompatibel, Gemini REST, ScriptedMock)
# ---------------------------------------------------------------------------
class LLMBackend(Protocol):
    backend_name: str

    def plan_next_action(
        self,
        instruction: str,
        pegs: Sequence[DetectedPeg],
        cfg: PlannerConfig,
        history_summary: Sequence[dict[str, Any]],
        som_image_bgr: Optional[np.ndarray] = None,
    ) -> ToolCall: ...


class RuleBasedFallbackBackend:
    """Deterministischer, vollständig transparenter Fallback- & Baseline-Planer ohne API-Key.

    Versteht einfache Farbsortier-Zuordnungen (Standard: Rot/Gelb/Lila -> 'links',
    Blau/Grün/Schwarz -> 'rechts') und wählt immer zuerst den vordersten noch nicht
    einsortierten Kegel (kleinstes y -> kollisionsfreies Abräumen beim 4-DOF-Greifer).
    """

    backend_name = "rule_based_fallback"

    DEFAULT_COLOR_TO_ZONE: dict[str, str] = {
        "Rot": "links",
        "Gelb": "links",
        "Lila": "links",
        "Blau": "rechts",
        "Grün": "rechts",
        "Schwarz": "rechts",
    }

    def __init__(self, color_to_zone: Optional[dict[str, str]] = None):
        self.color_to_zone = dict(color_to_zone or self.DEFAULT_COLOR_TO_ZONE)

    def _is_already_in_zone(
        self,
        peg: DetectedPeg,
        zone_name: str,
        cfg: PlannerConfig,
    ) -> bool:
        if peg.world_xy_mm is None:
            return False
        slots = cfg.sorting_zones_mm.get(zone_name, [])
        return any(math.dist(peg.world_xy_mm, s) <= cfg.occupancy_clearance_mm for s in slots)

    def plan_next_action(
        self,
        instruction: str,
        pegs: Sequence[DetectedPeg],
        cfg: PlannerConfig,
        history_summary: Sequence[dict[str, Any]],
        som_image_bgr: Optional[np.ndarray] = None,
    ) -> ToolCall:
        t0 = time.perf_counter()
        # Filter auf sichtbare Kegel mit Weltkoordinaten, die noch nicht in ihrer Zielzone liegen
        candidates: list[tuple[float, DetectedPeg, str]] = []
        for p in pegs:
            if p.occluded or p.world_xy_mm is None:
                continue
            target_zone = self.color_to_zone.get(p.color)
            if target_zone is None or target_zone not in cfg.sorting_zones_mm:
                continue
            if self._is_already_in_zone(p, target_zone, cfg):
                continue
            # Sortierschlüssel: kleinstes y (vorderster Kegel zuerst gegen Umstoßen!)
            candidates.append((p.world_xy_mm[1], p, target_zone))

        if not candidates:
            dt = (time.perf_counter() - t0) * 1000.0
            return ToolCall(
                name="finish_task",
                arguments={"summary": "Alle sichtbaren Kegel befinden sich in ihren Zielzonen."},
                backend_name=self.backend_name,
                latency_ms=dt,
            )

        candidates.sort(key=lambda item: (item[0], item[1].mark_id))
        _, chosen, zone = candidates[0]
        dt = (time.perf_counter() - t0) * 1000.0
        return ToolCall(
            name="pick_and_place",
            arguments={
                "mark_id": chosen.mark_id,
                "target_zone": zone,
                "speed": cfg.default_speed,
                "reason": (
                    f"Deterministischer Fallback: Kegel #{chosen.mark_id} ({chosen.color}) "
                    f"liegt am weitesten vorne (y={chosen.world_xy_mm[1]:.1f} mm) und gehört in Zone '{zone}'."
                ),
            },
            backend_name=self.backend_name,
            latency_ms=dt,
        )


class OpenAICompatibleBackend:
    """OpenAI-/Ollama-/vLLM-kompatibles multimodales Function-Calling-Backend (ohne Extra-SDK)."""

    def __init__(self, api_key: Optional[str] = None):
        import os

        self._api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.backend_name = "openai_compatible"

    def plan_next_action(
        self,
        instruction: str,
        pegs: Sequence[DetectedPeg],
        cfg: PlannerConfig,
        history_summary: Sequence[dict[str, Any]],
        som_image_bgr: Optional[np.ndarray] = None,
    ) -> ToolCall:
        import os

        key = self._api_key or (os.environ.get(cfg.api_key_env, "") if cfg.api_key_env else "")
        url = cfg.api_base_url.rstrip("/") + "/chat/completions"

        user_content: Any = build_som_user_prompt(instruction, pegs, cfg, history_summary)
        if cfg.send_som_image and som_image_bgr is not None:
            b64 = encode_image_png_base64(som_image_bgr)
            user_content = [
                {"type": "text", "text": user_content},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
            ]

        payload = {
            "model": cfg.model,
            "temperature": cfg.temperature,
            "messages": [
                {"role": "system", "content": build_som_system_prompt(cfg)},
                {"role": "user", "content": user_content},
            ],
            "tools": [{"type": "function", "function": t} for t in TOOL_DEFINITIONS],
            "tool_choice": "required",
        }

        headers = {"Content-Type": "application/json"}
        if key:
            headers["Authorization"] = f"Bearer {key}"

        req = urllib_request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        t0 = time.perf_counter()
        try:
            with urllib_request.urlopen(req, timeout=cfg.api_timeout_s) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib_error.URLError as exc:
            raise TimeoutError(f"LLM-API nicht erreichbar ({url}): {exc}") from exc
        dt = (time.perf_counter() - t0) * 1000.0

        msg = body["choices"][0]["message"]
        tcalls = msg.get("tool_calls") or []
        if not tcalls:
            return ToolCall(
                name="ask_human",
                arguments={
                    "question": "Das LLM hat keinen Funktionsaufruf geliefert. Wie soll fortgefahren werden?",
                    "reason": "Leere tool_calls-Antwort",
                },
                raw_text=str(msg.get("content", "")),
                backend_name=f"{self.backend_name}:{cfg.model}",
                latency_ms=dt,
            )

        fn = tcalls[0]["function"]
        raw_args = fn.get("arguments", "{}")
        parsed_args = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
        return ToolCall(
            name=str(fn["name"]),
            arguments=parsed_args,
            raw_text=str(msg.get("content", "") or ""),
            backend_name=f"{self.backend_name}:{cfg.model}",
            latency_ms=dt,
        )


LOKALE_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})


def ist_lokale_url(url: str) -> bool:
    """True, wenn `url` auf einen Server auf diesem Rechner zeigt (FMEA F11: kein Bild nach außen)."""
    host = urllib_parse.urlsplit(url).hostname or ""
    return host.lower() in LOKALE_HOSTS


class LocalOpenAICompatibleBackend(OpenAICompatibleBackend):
    """Lokales LLM (z. B. Ollama) über die OpenAI-kompatible Schnittstelle, ohne API-Schlüssel.

    Nimmt `lokal_api_base_url`, `lokal_model` und `lokal_api_timeout_s` aus der Konfiguration
    und weigert sich, eine Adresse außerhalb des Rechners anzusprechen: Kamerabild und
    Weltmodell bleiben auf dem Mac (FMEA F11, Privacy by Design).
    """

    def __init__(self) -> None:
        super().__init__(api_key=None)
        self._api_key = ""  # einen gesetzten OPENAI_API_KEY nicht an den lokalen Server senden
        self.backend_name = "lokal"

    def plan_next_action(
        self,
        instruction: str,
        pegs: Sequence[DetectedPeg],
        cfg: PlannerConfig,
        history_summary: Sequence[dict[str, Any]],
        som_image_bgr: Optional[np.ndarray] = None,
    ) -> ToolCall:
        if not ist_lokale_url(cfg.lokal_api_base_url):
            raise ValueError(
                f"lokal_api_base_url {cfg.lokal_api_base_url!r} liegt nicht auf diesem Rechner (FMEA F11)."
            )
        lokal_cfg = replace(
            cfg,
            api_base_url=cfg.lokal_api_base_url,
            model=cfg.lokal_model,
            api_timeout_s=cfg.lokal_api_timeout_s,
            api_key_env="",
        )
        return super().plan_next_action(instruction, pegs, lokal_cfg, history_summary, som_image_bgr)


class GeminiRESTBackend:
    """Google Gemini REST API Backend mit multimodaler Set-of-Mark-Eingabe & Function Calling."""

    def __init__(self, api_key: Optional[str] = None):
        import os

        self._api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        self.backend_name = "gemini_rest"

    def plan_next_action(
        self,
        instruction: str,
        pegs: Sequence[DetectedPeg],
        cfg: PlannerConfig,
        history_summary: Sequence[dict[str, Any]],
        som_image_bgr: Optional[np.ndarray] = None,
    ) -> ToolCall:
        import os

        key = self._api_key or os.environ.get(cfg.api_key_env, "") or os.environ.get("GEMINI_API_KEY", "")
        if not key:
            raise RuntimeError("GEMINI_API_KEY nicht gesetzt.")

        base = cfg.api_base_url.rstrip("/")
        if "generativelanguage.googleapis.com" not in base:
            base = "https://generativelanguage.googleapis.com/v1beta"
        url = f"{base}/models/{cfg.model}:generateContent?key={key}"

        parts: list[dict[str, Any]] = [
            {"text": build_som_user_prompt(instruction, pegs, cfg, history_summary)}
        ]
        if cfg.send_som_image and som_image_bgr is not None:
            parts.append({
                "inline_data": {
                    "mime_type": "image/png",
                    "data": encode_image_png_base64(som_image_bgr),
                }
            })

        payload = {
            "system_instruction": {"parts": [{"text": build_som_system_prompt(cfg)}]},
            "contents": [{"role": "user", "parts": parts}],
            "tools": [{"function_declarations": TOOL_DEFINITIONS}],
            "tool_config": {"function_calling_config": {"mode": "ANY"}},
            "generation_config": {"temperature": cfg.temperature},
        }

        req = urllib_request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        t0 = time.perf_counter()
        try:
            with urllib_request.urlopen(req, timeout=cfg.api_timeout_s) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib_error.URLError as exc:
            raise TimeoutError(f"Gemini-API Fehler: {exc}") from exc
        dt = (time.perf_counter() - t0) * 1000.0

        cand_parts = body["candidates"][0]["content"].get("parts", [])
        for part in cand_parts:
            if "functionCall" in part:
                fc = part["functionCall"]
                return ToolCall(
                    name=str(fc["name"]),
                    arguments=dict(fc.get("args", {})),
                    backend_name=f"{self.backend_name}:{cfg.model}",
                    latency_ms=dt,
                )

        return ToolCall(
            name="ask_human",
            arguments={
                "question": "Gemini hat keinen Funktionsaufruf zurückgegeben. Wie weiter?",
                "reason": "Kein functionCall in Antwort",
            },
            raw_text=json.dumps(cand_parts, ensure_ascii=False),
            backend_name=f"{self.backend_name}:{cfg.model}",
            latency_ms=dt,
        )


class ScriptedMockLLMBackend:
    """Deterministisches Test-Backend zur gezielten Injektion normaler & fehlerhafter LLM-Antworten."""

    backend_name = "scripted_mock_llm"

    def __init__(self, responses: Sequence[ToolCall | Exception]):
        self._responses = list(responses)
        self._idx = 0

    def plan_next_action(
        self,
        instruction: str,
        pegs: Sequence[DetectedPeg],
        cfg: PlannerConfig,
        history_summary: Sequence[dict[str, Any]],
        som_image_bgr: Optional[np.ndarray] = None,
    ) -> ToolCall:
        if self._idx >= len(self._responses):
            return ToolCall(
                name="finish_task",
                arguments={"summary": "Skript-Ende erreicht."},
                backend_name=self.backend_name,
            )
        item = self._responses[self._idx]
        self._idx += 1
        if isinstance(item, Exception):
            raise item
        return item


# ---------------------------------------------------------------------------
# 7. Strukturiertes JSON-Entscheidungslog für KI-Erklärbarkeit (Audit-Trail)
# ---------------------------------------------------------------------------
class DecisionLogger:
    """Protokolliert jede KI-Entscheidung, HAZOP-Prüfung und Ausführung als JSON."""

    def __init__(self, log_dir: str | Path, run_id: str, metadata: dict[str, Any]):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.run_id = run_id
        self.log_path = self.log_dir / f"decision_log_{run_id}.json"
        self.data: dict[str, Any] = {
            "run_id": run_id,
            "started_at": datetime.now().isoformat(timespec="seconds"),
            "metadata": metadata,
            "steps": [],
            "finished_at": None,
            "status": "RUNNING",
        }
        self._flush()

    def record_step(self, entry: dict[str, Any]) -> None:
        self.data["steps"].append(entry)
        self._flush()

    def finalize(self, status: str, summary: str = "") -> Path:
        self.data["finished_at"] = datetime.now().isoformat(timespec="seconds")
        self.data["status"] = status
        self.data["summary"] = summary
        self._flush()
        return self.log_path

    def _flush(self) -> None:
        self.log_path.write_text(
            json.dumps(self.data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )


def format_explainability_summary(log_data: dict[str, Any]) -> str:
    """Erzeugt eine kompakte, lesbare Markdown-Tabelle für Bericht & Kolloquium."""
    lines = [
        f"### KI-Entscheidungsprotokoll (`{log_data['run_id']}`) – Status: {log_data['status']}",
        "",
        "| Schritt | Backend | Tool | HAZOP-Urteil | Ausführung | Begründung |",
        "| :---: | :--- | :--- | :--- | :--- | :--- |",
    ]
    for s in log_data.get("steps", []):
        tc = s.get("tool_call") or {}
        sc = s.get("safety_check") or {}
        ex = s.get("execution") or {}
        reason = str(tc.get("arguments", {}).get("reason") or tc.get("arguments", {}).get("summary") or "-")
        if sc.get("verdict") == "REJECTED" and sc.get("reasons"):
            reason = f"BLOCKIERT: {'; '.join(sc['reasons'])}"
        lines.append(
            f"| {s['step']} | {tc.get('backend_name', '-')} | `{tc.get('name', '-')}` "
            f"| **{sc.get('verdict', '-')}** | {ex.get('status', '-')} | {reason} |"
        )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 8. Haupt-Orchestrator: LLMSortingPlanner
# ---------------------------------------------------------------------------
class LLMSortingPlanner:
    """Steuert die komplette Schleife: Wahrnehmen -> Planen (LLM) -> Prüfen (HAZOP) -> Ausführen (FSM) -> Loggen."""

    def __init__(
        self,
        arm: RobotArmBase,
        perceive_fn: Callable[[], tuple[list[DetectedPeg], Optional[np.ndarray]]],
        cfg: Optional[PlannerConfig] = None,
        backend: Optional[LLMBackend] = None,
        fallback_backend: Optional[LLMBackend] = None,
    ):
        self.arm = arm
        self.perceive_fn = perceive_fn
        self.cfg = cfg or PlannerConfig()
        self.guard = SafetyGuard(self.cfg)
        self.fallback: LLMBackend = fallback_backend or RuleBasedFallbackBackend()

        if backend is not None:
            self.backend = backend
        elif self.cfg.backend == "lokal":
            if not ist_lokale_url(self.cfg.lokal_api_base_url):
                raise ValueError(
                    f"lokal_api_base_url {self.cfg.lokal_api_base_url!r} liegt nicht auf diesem Rechner (FMEA F11)."
                )
            self.backend = LocalOpenAICompatibleBackend()
        elif self.cfg.backend == "openai":
            self.backend = OpenAICompatibleBackend()
        elif self.cfg.backend == "gemini":
            self.backend = GeminiRESTBackend()
        else:
            self.backend = self.fallback

    def _serialize_state(self, state: Optional[ArmState]) -> Optional[dict[str, Any]]:
        if state is None:
            return None
        return asdict(state)

    def run_sorting_session(
        self,
        instruction: str,
        connect_arm: bool = True,
    ) -> dict[str, Any]:
        """Führt einen vollständigen Sortierauftrag inkl. JSON-Audit-Log und Fail-Safe-Shutdown aus."""
        run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        logger = DecisionLogger(
            self.cfg.decision_log_dir,
            run_id=run_id,
            metadata={
                "instruction": instruction,
                "arm_name": self.arm.name,
                "has_feedback": self.arm.has_feedback,
                "backend": self.backend.backend_name,
                "dry_run": self.cfg.dry_run,
            },
        )
        history_summary: list[dict[str, Any]] = []
        consecutive_rejections = 0
        final_status = "MAX_STEPS_REACHED"
        final_summary = ""

        if connect_arm:
            self.arm.connect()
        try:
            if not self.cfg.dry_run:
                self.arm.home()

            for step in range(1, self.cfg.max_steps + 1):
                pegs, frame_bgr = self.perceive_fn()
                som_img = render_set_of_mark_overlay(frame_bgr, pegs) if frame_bgr is not None else None
                som_path_str: Optional[str] = None
                if som_img is not None and self.cfg.save_som_snapshots:
                    som_path = logger.log_dir / f"som_{run_id}_step{step:02d}.png"
                    cv2.imwrite(str(som_path), som_img)
                    som_path_str = str(som_path)

                # 1) Planungsaufruf an LLM (mit sauberer Degradation auf Fallback bei API-Fehler)
                used_fallback = False
                api_error: Optional[str] = None
                try:
                    call = self.backend.plan_next_action(
                        instruction=instruction,
                        pegs=pegs,
                        cfg=self.cfg,
                        history_summary=history_summary,
                        som_image_bgr=som_img,
                    )
                except Exception as exc:
                    api_error = str(exc)
                    if self.cfg.degrade_to_fallback_on_error:
                        used_fallback = True
                        call = self.fallback.plan_next_action(
                            instruction=instruction,
                            pegs=pegs,
                            cfg=self.cfg,
                            history_summary=history_summary,
                            som_image_bgr=som_img,
                        )
                    else:
                        final_status = "LLM_ERROR"
                        final_summary = api_error
                        logger.record_step({
                            "step": step,
                            "timestamp": datetime.now().isoformat(timespec="seconds"),
                            "world_model": pegs_to_llm_context(pegs),
                            "som_image_path": som_path_str,
                            "api_error": api_error,
                            "tool_call": None,
                            "safety_check": {"approved": False, "verdict": "ABORTED"},
                            "execution": {"status": "ABORTED"},
                        })
                        break

                # 2) Deterministische HAZOP/STPA-Prüfung
                check = self.guard.validate(call, pegs, self.arm)
                state_before = self.arm.get_state() if self.arm.has_feedback else None
                exec_info: dict[str, Any] = {"status": "SKIPPED", "fsm_trace": []}

                # 3) Ausführung nur bei Freigabe durch SafetyGuard
                if not check.approved or check.sanitized_call is None:
                    consecutive_rejections += 1
                    exec_info = {"status": "BLOCKED_BY_SAFETY_GUARD", "fsm_trace": []}
                    history_summary.append({
                        "step": step,
                        "tool": call.name,
                        "verdict": check.verdict,
                        "reasons": list(check.reasons),
                    })
                    logger.record_step({
                        "step": step,
                        "timestamp": datetime.now().isoformat(timespec="seconds"),
                        "world_model": pegs_to_llm_context(pegs),
                        "som_image_path": som_path_str,
                        "api_error": api_error,
                        "degraded_to_fallback": used_fallback,
                        "tool_call": asdict(call),
                        "safety_check": asdict(check),
                        "execution": exec_info,
                    })
                    if consecutive_rejections >= self.cfg.max_consecutive_rejections:
                        if self.cfg.degrade_to_fallback_on_error and self.backend is not self.fallback:
                            # Wechsel in sicheren degradierten Modus (Safety.docx: Degradation)
                            self.backend = self.fallback
                            consecutive_rejections = 0
                        else:
                            final_status = "SAFETY_ABORT_REPEATED_REJECTIONS"
                            final_summary = f"{consecutive_rejections} fehlerhafte KI-Aufrufe in Folge blockiert."
                            break
                    continue

                consecutive_rejections = 0
                safe_call = check.sanitized_call
                t_exec = time.perf_counter()

                if safe_call.name == "finish_task":
                    exec_info = {"status": "FINISHED", "fsm_trace": []}
                    final_status = "COMPLETED"
                    final_summary = str(safe_call.arguments.get("summary", ""))
                elif safe_call.name == "ask_human":
                    exec_info = {
                        "status": "HUMAN_HANDOVER",
                        "question": safe_call.arguments.get("question", ""),
                        "fsm_trace": [],
                    }
                    final_status = "HUMAN_HANDOVER"
                    final_summary = str(safe_call.arguments.get("question", ""))
                elif safe_call.name == "home_arm":
                    if not self.cfg.dry_run:
                        self.arm.home()
                    exec_info = {"status": "OK", "fsm_trace": ["HOME"]}
                elif safe_call.name in ("pick_and_place", "pick_and_place_xy"):
                    assert check.resolved_pick_xy_mm is not None and check.resolved_place_xy_mm is not None
                    ok, fsm_trace = execute_pick_and_place_fsm(
                        arm=self.arm,
                        pick_xy_mm=check.resolved_pick_xy_mm,
                        place_xy_mm=check.resolved_place_xy_mm,
                        speed=float(safe_call.arguments["speed"]),
                        cfg=self.cfg,
                    )
                    exec_info = {
                        "status": "OK" if ok else "FSM_FAILED",
                        "fsm_trace": fsm_trace,
                        "pick_xy_mm": list(check.resolved_pick_xy_mm),
                        "place_xy_mm": list(check.resolved_place_xy_mm),
                    }

                exec_info["duration_ms"] = round((time.perf_counter() - t_exec) * 1000.0, 2)
                state_after = self.arm.get_state() if self.arm.has_feedback else None

                history_summary.append({
                    "step": step,
                    "tool": safe_call.name,
                    "args": safe_call.arguments,
                    "verdict": check.verdict,
                    "execution_status": exec_info["status"],
                })
                logger.record_step({
                    "step": step,
                    "timestamp": datetime.now().isoformat(timespec="seconds"),
                    "world_model": pegs_to_llm_context(pegs),
                    "som_image_path": som_path_str,
                    "api_error": api_error,
                    "degraded_to_fallback": used_fallback,
                    "tool_call": asdict(safe_call),
                    "safety_check": asdict(check),
                    "execution": exec_info,
                    "arm_state_before": self._serialize_state(state_before),
                    "arm_state_after": self._serialize_state(state_after),
                })

                if safe_call.name in ("finish_task", "ask_human"):
                    break

            if not self.cfg.dry_run:
                self.arm.home()
        except KeyboardInterrupt:
            self.arm.emergency_stop()
            final_status = "EMERGENCY_STOP_USER"
            raise
        except Exception as exc:
            self.arm.emergency_stop()
            final_status = "EMERGENCY_STOP_EXCEPTION"
            final_summary = str(exc)
            raise
        finally:
            logger.finalize(final_status, final_summary)
            if connect_arm:
                self.arm.disconnect()

        return logger.data


# ---------------------------------------------------------------------------
# 9. CLI-Einstiegspunkt (SIL-Demo oder realer Lauf für Stufe 0 & Stufe 1)
# ---------------------------------------------------------------------------
def make_camera_perceive_fn(
    cam: Any,
    detector: Any,
) -> Callable[[], tuple[list[DetectedPeg], Optional[np.ndarray]]]:
    """Baut `perceive_fn` mit automatischem Homographie-Check und klarer Warnung (FMEA F5)."""
    warned_missing_h = {"done": False}

    def _perceive() -> tuple[list[DetectedPeg], Optional[np.ndarray]]:
        frame = cam.read_frame()
        if frame is None:
            return [], None
        if cam.homography is None:
            err_mm = cam.update_homography(frame, save_to_cache=True)
            if err_mm is not None:
                print(
                    f"[Vision] ArUco-Homographie automatisch kalibriert "
                    f"(Reprojektionsfehler: {err_mm:.2f} mm)."
                )
            elif not warned_missing_h["done"]:
                print(
                    "[WARNUNG] Keine Homographie aktiv und < 4 Eck-Marker sichtbar. "
                    "Bitte zuerst `python3 -m vision.calibration --preview` ausführen."
                )
                warned_missing_h["done"] = True
        return detector.detect(frame, homography=cam.homography), frame

    return _perceive


def main() -> None:
    parser = argparse.ArgumentParser(description="High-Level LLM-Planer gegen RobotArmBase")
    parser.add_argument(
        "--driver",
        choices=["mock_4dof", "mock_so101", "waveshare_4dof", "so101_follower"],
        default="mock_so101",
    )
    parser.add_argument("--config", type=str, default=None, help="Pfad zur YAML-Konfiguration")
    parser.add_argument(
        "--backend",
        choices=["fallback", "lokal", "openai", "gemini"],
        default="fallback",
        help="fallback = Regel-Planer; lokal = LLM auf dem Mac (lokal_api_base_url, z. B. Ollama); "
        "openai/gemini = Cloud, nur mit API-Schlüssel",
    )
    parser.add_argument("--instruction", type=str, default="Sortiere rote Kegel nach links und blaue Kegel nach rechts.")
    parser.add_argument("--dry-run", action="store_true", help="Nur planen, HAZOP-prüfen & loggen (keine Motorfahrt).")
    args = parser.parse_args()

    config_path = args.config
    if config_path is None and args.driver in ("mock_4dof", "waveshare_4dof"):
        # Stufe 0 erreicht den Tisch nur auf einem Ring: Sortierzonen aus der Stufe-0-Config
        config_path = "config/waveshare_4dof.yaml"
    cfg = PlannerConfig.from_yaml(config_path) if config_path else PlannerConfig()
    cfg = PlannerConfig(**{**cfg.__dict__, "backend": args.backend, "dry_run": args.dry_run})

    if args.driver == "mock_4dof":
        from drivers.waveshare_4dof import SerialConfig, Waveshare4DOFArm, Waveshare4DOFConfig
        ws_cfg = Waveshare4DOFConfig.from_yaml(config_path or "config/waveshare_4dof.yaml")
        ws_cfg = Waveshare4DOFConfig(**{**ws_cfg.__dict__, "serial": SerialConfig(simulated_serial=True)})
        arm: RobotArmBase = Waveshare4DOFArm(ws_cfg)
        cfg = PlannerConfig(**{**cfg.__dict__, "settle_time_s": 0.0})
    elif args.driver == "mock_so101":
        from drivers.so101_follower import SO101BusConfig, SO101Config, SO101FollowerArm, SO101TelemetryConfig
        arm = SO101FollowerArm(SO101Config(
            bus=SO101BusConfig(post_init_delay_s=0.0, simulated_bus=True),
            telemetry=SO101TelemetryConfig(peephole_enabled=True, peephole_period_cycles=1, log_csv_path=None),
        ))
        cfg = PlannerConfig(**{**cfg.__dict__, "settle_time_s": 0.0})
    elif args.driver == "waveshare_4dof":
        from drivers.waveshare_4dof import Waveshare4DOFArm
        arm = Waveshare4DOFArm.from_yaml(args.config or "config/waveshare_4dof.yaml")
    else:
        from drivers.so101_follower import SO101FollowerArm
        arm = SO101FollowerArm.from_yaml(args.config or "config/so101_follower.yaml")

    cam: Any = None
    try:
        if args.driver.startswith("mock_"):
            # Synthetische Demo-Szene (2 Kegel werden nacheinander umsortiert); Stufe 0 erreicht
            # den Tisch nur auf dem Ring um die Drehachse (Feldwinkel 65° und 115°, R = 170 mm)
            rot_xy, blau_xy = ((69.2, 128.6), (-74.4, 128.6)) if args.driver == "mock_4dof" else ((0.0, 125.0), (15.0, 145.0))
            demo_pegs = [
                DetectedPeg(1, "Rot", (220.0, 260.0), (205, 245, 30, 30), 700.0, rot_xy, 5.0, 10, False),
                DetectedPeg(2, "Blau", (310.0, 220.0), (295, 205, 30, 30), 700.0, blau_xy, 5.0, 10, False),
            ]
            demo_frame = np.full((480, 640, 3), 235, dtype=np.uint8)
            step_counter = {"n": 0}

            def _perceive() -> tuple[list[DetectedPeg], Optional[np.ndarray]]:
                # Nach jedem erfolgreichen Zug simulieren wir das Umsetzen im Weltmodell
                n = step_counter["n"]
                step_counter["n"] += 1
                if n == 1:
                    demo_pegs[0].world_xy_mm = cfg.sorting_zones_mm["links"][0]
                elif n >= 2:
                    demo_pegs[1].world_xy_mm = cfg.sorting_zones_mm["rechts"][0]
                return list(demo_pegs), demo_frame
        else:
            from vision.calibration import ArucoCalibrationSession, VisionCalibrationConfig
            from vision.peg_detector import PegDetector, PegDetectorConfig

            v_cfg = VisionCalibrationConfig.from_yaml(config_path) if config_path else VisionCalibrationConfig()
            p_cfg = PegDetectorConfig.from_yaml(config_path) if config_path else PegDetectorConfig()
            cam = ArucoCalibrationSession(v_cfg)
            cam.open()
            det = PegDetector(p_cfg)
            _perceive = make_camera_perceive_fn(cam, det)

        planner = LLMSortingPlanner(arm=arm, perceive_fn=_perceive, cfg=cfg)
        log_data = planner.run_sorting_session(args.instruction)
        print(format_explainability_summary(log_data))
    finally:
        if cam is not None:
            cam.close()


if __name__ == "__main__":
    main()
