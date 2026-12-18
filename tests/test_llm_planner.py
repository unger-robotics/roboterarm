"""Unit- & SIL-Tests für ai/llm_planner.py (HAZOP/STPA-Wächter, Degradation & JSON-Audit-Log)."""

from dataclasses import replace
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest import mock

import numpy as np

from ai.llm_planner import (
    LLMSortingPlanner,
    LocalOpenAICompatibleBackend,
    PlannerConfig,
    RuleBasedFallbackBackend,
    SafetyGuard,
    ScriptedMockLLMBackend,
    ToolCall,
    format_explainability_summary,
    ist_lokale_url,
    make_camera_perceive_fn,
)
from drivers.so101_follower import (
    SO101BusConfig,
    SO101Config,
    SO101FollowerArm,
    SO101TelemetryConfig,
)
from drivers.waveshare_4dof import (
    SerialConfig,
    Waveshare4DOFArm,
    Waveshare4DOFConfig,
)
from vision.peg_detector import DetectedPeg

ROOT = Path(__file__).resolve().parents[1]


class TestLLMPlannerAndSafetyGuard(unittest.TestCase):
    def _make_so101(self) -> SO101FollowerArm:
        return SO101FollowerArm(
            SO101Config(
                bus=SO101BusConfig(post_init_delay_s=0.0, simulated_bus=True),
                telemetry=SO101TelemetryConfig(peephole_enabled=True, peephole_period_cycles=1, log_csv_path=None),
            )
        )

    def _make_4dof(self) -> Waveshare4DOFArm:
        return Waveshare4DOFArm(
            Waveshare4DOFConfig(serial=SerialConfig(boot_delay_s=0.0, simulated_serial=True))
        )

    def _sample_pegs(self) -> list[DetectedPeg]:
        return [
            DetectedPeg(1, "Rot", (200.0, 260.0), (185, 245, 30, 30), 650.0, (0.0, 130.0), 4.0, 10, False),
            DetectedPeg(2, "Blau", (320.0, 220.0), (305, 205, 30, 30), 650.0, (25.0, 150.0), 4.0, 10, False),
            DetectedPeg(3, "Grün", (150.0, 200.0), (135, 185, 30, 30), 650.0, (-30.0, 160.0), 3.0, 5, True),
        ]

    def test_hazop_guard_blocks_all_unsafe_llm_hallucinations(self) -> None:
        """Prüft alle 5 HAZOP/STPA-Barrieren gegen gezielt injizierte LLM-Fehler."""
        arm = self._make_so101()
        arm.connect()
        try:
            cfg = PlannerConfig(settle_time_s=0.0, min_speed=0.15, max_speed=0.80)
            guard = SafetyGuard(cfg)
            pegs = self._sample_pegs()

            # 1) Unbekanntes Tool (Halluzination)
            res_unknown = guard.validate(ToolCall("set_raw_pwm", {"ch": 1, "us": 2400}), pegs, arm)
            self.assertFalse(res_unknown.approved)
            self.assertIn("SCHEMA_UNKNOWN_TOOL", res_unknown.hazop_rules_triggered)

            # 2) Nicht existierende mark_id (Halluzination)
            res_id = guard.validate(
                ToolCall("pick_and_place", {"mark_id": 99, "target_zone": "links", "reason": "Test"}),
                pegs,
                arm,
            )
            self.assertFalse(res_id.approved)
            self.assertIn("HAZOP_WIDERSPRUECHLICH_UNKNOWN_ID", res_id.hazop_rules_triggered)

            # 3) SOTIF: Verdeckter Kegel (#3, occluded=True) wird blockiert
            res_occl = guard.validate(
                ToolCall("pick_and_place", {"mark_id": 3, "target_zone": "rechts", "reason": "Test"}),
                pegs,
                arm,
            )
            self.assertFalse(res_occl.approved)
            self.assertIn("SOTIF_OCCLUDED_TARGET", res_occl.hazop_rules_triggered)

            # 4) HAZOP „Zu weit“: Ziel außerhalb Arbeitsraum
            res_far = guard.validate(
                ToolCall("pick_and_place_xy", {"mark_id": 1, "target_x_mm": 450.0, "target_y_mm": 500.0, "reason": "Test"}),
                pegs,
                arm,
            )
            self.assertFalse(res_far.approved)
            self.assertIn("HAZOP_ZU_WEIT_PLACE_UNREACHABLE", res_far.hazop_rules_triggered)

            # 5) HAZOP „Widersprüchlich“: Zielplatz bereits durch Kegel #2 belegt
            res_occ = guard.validate(
                ToolCall("pick_and_place_xy", {"mark_id": 1, "target_x_mm": 25.0, "target_y_mm": 150.0, "reason": "Test"}),
                pegs,
                arm,
            )
            self.assertFalse(res_occ.approved)
            self.assertIn("HAZOP_WIDERSPRUECHLICH_OCCUPIED", res_occ.hazop_rules_triggered)

            # 6) HAZOP „Zu schnell“: speed=2.5 wird sicher auf max_speed=0.80 geklemmt (CLAMPED)
            res_clamp = guard.validate(
                ToolCall("pick_and_place", {"mark_id": 1, "target_zone": "links", "speed": 2.5, "reason": "Schnell"}),
                pegs,
                arm,
            )
            self.assertTrue(res_clamp.approved)
            self.assertEqual(res_clamp.verdict, "CLAMPED")
            assert res_clamp.sanitized_call is not None
            self.assertAlmostEqual(res_clamp.sanitized_call.arguments["speed"], 0.80)
        finally:
            arm.disconnect()

    def test_end_to_end_sorting_with_degradation_and_json_audit_log(self) -> None:
        """Testet komplette Schleife (Stufe 0 & 1): Halluzination -> Block -> Timeout -> Fallback -> JSON-Log."""
        with tempfile.TemporaryDirectory() as tmp:
            # Stufe 0 erreicht den Tisch nur auf dem Ring um die Drehachse: Kegel und Zonen aus
            # config/waveshare_4dof.yaml; Stufe 1 mit den Vorgabezonen
            ws_cfg = PlannerConfig.from_yaml(ROOT / "config" / "waveshare_4dof.yaml")
            szenarien = [
                ("4DOF", self._make_4dof(), ws_cfg.sorting_zones_mm, (69.2, 128.6), (-74.4, 128.6)),
                ("SO101", self._make_so101(), PlannerConfig().sorting_zones_mm, (0.0, 125.0), (20.0, 145.0)),
            ]
            for arm_label, arm, zonen, rot_xy, blau_xy in szenarien:
                log_dir = Path(tmp) / arm_label
                cfg = PlannerConfig(
                    settle_time_s=0.0,
                    decision_log_dir=str(log_dir),
                    save_som_snapshots=True,
                    degrade_to_fallback_on_error=True,
                    sorting_zones_mm=zonen,
                    z_place_mm=ws_cfg.z_place_mm if arm_label == "4DOF" else PlannerConfig().z_place_mm,
                )

                # Weltmodell mit 2 Kegeln (Rot vorne, Blau dahinter)
                world = [
                    DetectedPeg(1, "Rot", (220.0, 260.0), (205, 245, 30, 30), 650.0, rot_xy, 4.0, 10, False),
                    DetectedPeg(2, "Blau", (300.0, 210.0), (285, 195, 30, 30), 650.0, blau_xy, 4.0, 10, False),
                ]
                frame = np.full((360, 480, 3), 240, dtype=np.uint8)

                # Simuliere: Schritt 1 = halluzinierte ID 99 (muss blockiert werden),
                # Schritt 2 = API-Timeout (muss sauber auf RuleBasedFallback degradieren),
                # Schritt 3 = regulärer Zug für Kegel #2, Schritt 4 = finish_task
                scripted = ScriptedMockLLMBackend([
                    ToolCall("pick_and_place", {"mark_id": 99, "target_zone": "links", "reason": "Halluziniert"}),
                    TimeoutError("Simulierter API-Timeout"),
                    ToolCall("pick_and_place", {"mark_id": 2, "target_zone": "rechts", "speed": 1.4, "reason": "Blau nach rechts"}),
                    ToolCall("finish_task", {"summary": "Rot links, Blau rechts sortiert."}),
                ])

                moved_ids: set[int] = set()

                def _perceive() -> tuple[list[DetectedPeg], np.ndarray]:
                    # Aktualisiere Positionen bereits bewegter Kegel im simulierten Weltmodell
                    if 1 in moved_ids:
                        world[0].world_xy_mm = cfg.sorting_zones_mm["links"][0]
                    if 2 in moved_ids:
                        world[1].world_xy_mm = cfg.sorting_zones_mm["rechts"][0]
                    return list(world), frame

                # Nach dem 2. Schritt (Fallback bewegt #1) und 3. Schritt (#2) Weltmodell nachführen
                orig_exec = LLMSortingPlanner.run_sorting_session

                # Sauberer Wrapper über perceive_fn anhand der aktuellen Historie:
                call_count = {"n": 0}

                def _perceive_tracked() -> tuple[list[DetectedPeg], np.ndarray]:
                    c = call_count["n"]
                    call_count["n"] += 1
                    if c >= 2:
                        moved_ids.add(1)
                    if c >= 3:
                        moved_ids.add(2)
                    return _perceive()

                planner = LLMSortingPlanner(
                    arm=arm,
                    perceive_fn=_perceive_tracked,
                    cfg=cfg,
                    backend=scripted,
                    fallback_backend=RuleBasedFallbackBackend(),
                )
                log_data = planner.run_sorting_session("Sortiere Rot nach links und Blau nach rechts.")

                self.assertEqual(log_data["status"], "COMPLETED", f"Status fehlerhaft bei {arm_label}")
                self.assertEqual(len(log_data["steps"]), 4)
                # Schritt 1 blockiert
                self.assertEqual(log_data["steps"][0]["safety_check"]["verdict"], "REJECTED")
                # Schritt 2 degradiert auf Fallback & führt 9-Schritt-FSM aus
                self.assertTrue(log_data["steps"][1]["degraded_to_fallback"])
                self.assertEqual(len(log_data["steps"][1]["execution"]["fsm_trace"]), 9)
                # Schritt 3 speed geklemmt (1.4 -> 0.85)
                self.assertEqual(log_data["steps"][2]["safety_check"]["verdict"], "CLAMPED")

                # JSON-Datei und Set-of-Mark-Snapshots müssen auf Disk existieren
                json_files = list(log_dir.glob("decision_log_*.json"))
                som_files = list(log_dir.glob("som_*.png"))
                self.assertEqual(len(json_files), 1)
                self.assertEqual(len(som_files), 4)
                loaded = json.loads(json_files[0].read_text(encoding="utf-8"))
                self.assertEqual(loaded["status"], "COMPLETED")

                md_summary = format_explainability_summary(loaded)
                self.assertIn("BLOCKIERT", md_summary)
                self.assertIn("CLAMPED", md_summary)



    def test_make_camera_perceive_fn_auto_calibrates_homography(self) -> None:
        """Prüft, dass fehlende Homographie im Kamera-Modus automatisch nachkalibriert wird."""
        class _DummyCam:
            def __init__(self) -> None:
                self.homography = None
                self.update_calls = 0

            def read_frame(self) -> np.ndarray:
                return np.zeros((100, 100, 3), dtype=np.uint8)

            def update_homography(self, _frame: np.ndarray, save_to_cache: bool = True) -> float:
                self.update_calls += 1
                self.homography = np.eye(3, dtype=np.float64)
                return 0.25

        class _DummyDet:
            def __init__(self) -> None:
                self.seen_h = None

            def detect(self, _frame: np.ndarray, homography=None) -> list[DetectedPeg]:
                self.seen_h = homography
                return []

        cam = _DummyCam()
        det = _DummyDet()
        perceive = make_camera_perceive_fn(cam, det)
        pegs, frame = perceive()
        self.assertEqual(pegs, [])
        self.assertIsNotNone(frame)
        self.assertEqual(cam.update_calls, 1)
        self.assertIsNotNone(det.seen_h)


class TestLokalesLLM(unittest.TestCase):
    """Backend `lokal` (Entscheidung 2026-12-14): nur Server auf dem Mac, kein Schlüssel (FMEA F11)."""

    def test_ist_lokale_url(self) -> None:
        for url in ("http://localhost:11434/v1", "http://127.0.0.1:1234/v1", "http://[::1]:11434/v1"):
            self.assertTrue(ist_lokale_url(url), url)
        for url in ("https://api.openai.com/v1", "http://192.168.1.20:11434/v1", "http://localhost.example.com/v1", ""):
            self.assertFalse(ist_lokale_url(url), url)

    def test_planer_verweigert_fremde_adresse(self) -> None:
        cfg = PlannerConfig(backend="lokal", lokal_api_base_url="https://api.openai.com/v1")
        with self.assertRaises(ValueError):
            LLMSortingPlanner(arm=None, perceive_fn=lambda: ([], None), cfg=cfg)  # type: ignore[arg-type]
        planer = LLMSortingPlanner(arm=None, perceive_fn=lambda: ([], None), cfg=PlannerConfig(backend="lokal"))  # type: ignore[arg-type]
        self.assertIsInstance(planer.backend, LocalOpenAICompatibleBackend)

    def test_backend_fragt_lokalen_server_ohne_schluessel(self) -> None:
        """Ersatz für Ollama auf 127.0.0.1: Pfad, Modell, Tools und fehlender Schlüssel werden geprüft."""
        anfragen: list[dict] = []

        class _Ollama(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                laenge = int(self.headers.get("Content-Length", "0"))
                anfragen.append({
                    "pfad": self.path,
                    "auth": self.headers.get("Authorization"),
                    "body": json.loads(self.rfile.read(laenge).decode("utf-8")),
                })
                antwort = {"choices": [{"message": {"content": "", "tool_calls": [{"function": {
                    "name": "ask_human",
                    "arguments": json.dumps({"question": "Welche Kegel?", "reason": "mehrdeutig"}),
                }}]}}]}
                daten = json.dumps(antwort).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(daten)))
                self.end_headers()
                self.wfile.write(daten)

            def log_message(self, *_args) -> None:
                pass

        server = HTTPServer(("127.0.0.1", 0), _Ollama)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            cfg = replace(
                PlannerConfig(),
                lokal_api_base_url=f"http://127.0.0.1:{server.server_port}/v1",
                lokal_api_timeout_s=5.0,
            )
            with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "geheim"}):
                call = LocalOpenAICompatibleBackend().plan_next_action("Räum mal auf.", [], cfg, [])
        finally:
            server.shutdown()
            server.server_close()

        self.assertEqual(call.name, "ask_human")
        self.assertEqual(call.backend_name, f"lokal:{cfg.lokal_model}")
        self.assertEqual(len(anfragen), 1)
        self.assertEqual(anfragen[0]["pfad"], "/v1/chat/completions")
        self.assertIsNone(anfragen[0]["auth"])
        self.assertEqual(anfragen[0]["body"]["model"], cfg.lokal_model)
        self.assertEqual(
            {t["function"]["name"] for t in anfragen[0]["body"]["tools"]},
            {"pick_and_place", "pick_and_place_xy", "home_arm", "ask_human", "finish_task"},
        )

    def test_yaml_stellt_lokales_llm_ein(self) -> None:
        for name in ("waveshare_4dof.yaml", "so101_follower.yaml"):
            cfg = PlannerConfig.from_yaml(ROOT / "config" / name)
            self.assertTrue(ist_lokale_url(cfg.lokal_api_base_url), name)
            self.assertEqual(cfg.lokal_model, PlannerConfig().lokal_model, name)
            self.assertEqual(cfg.lokal_api_timeout_s, PlannerConfig().lokal_api_timeout_s, name)


if __name__ == "__main__":
    unittest.main()
