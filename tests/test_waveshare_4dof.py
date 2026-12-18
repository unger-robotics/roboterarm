"""Unit- & SIL-Tests für drivers/waveshare_4dof.py gegen die nachgebildete Firmware (ohne Hardware)."""

from dataclasses import replace
import math
import unittest

from drivers.waveshare_4dof import (
    FirmwareConfig,
    SerialConfig,
    SimulatedESP32Transport,
    Waveshare4DOFArm,
    Waveshare4DOFConfig,
)

RING90 = (-2.6, 144.5)  # [gerechnet 2026-12-13] vor dem Arm (90°), Mitte des Rings R = 170 mm
Z_GREIF, Z_SAFE = 15.0, 55.0


def _pulse_befehle(tr: SimulatedESP32Transport) -> list[str]:
    return [c for c in tr.command_history if c.startswith("PULS ")]


class TestWaveshare4DOFDriver(unittest.TestCase):
    def _make_arm(self, **kwargs: object) -> tuple[Waveshare4DOFArm, SimulatedESP32Transport]:
        transport = SimulatedESP32Transport(**kwargs)  # type: ignore[arg-type]
        cfg = Waveshare4DOFConfig(serial=SerialConfig(simulated_serial=True))
        return Waveshare4DOFArm(cfg, transport=transport), transport

    def test_connect_handshake_and_open_loop_state(self) -> None:
        """HILFE/FREIGABE, Achse 1 von 1450 auf 1400 µs, ANF-SW-05 (has_feedback=False, loads/temps=None)."""
        arm, tr = self._make_arm()
        self.assertFalse(arm.has_feedback)
        arm.connect()
        try:
            self.assertEqual(tr.command_history[:2], ["HILFE", "ZUSTAND"])
            self.assertIn("FREIGABE", tr.command_history)
            self.assertEqual(_pulse_befehle(tr), ["PULS 1 1400 100"])
            self.assertEqual(arm.endanschlaege_us[1], (600.0, 1450.0))
            st = arm.get_state()
            assert st is not None
            self.assertEqual(len(st.joint_angles_deg), 4)
            self.assertIsNone(st.joint_loads)
            self.assertIsNone(st.temperatures_c)
            assert st.tcp_xyz_mm is not None
            self.assertAlmostEqual(st.joint_angles_deg[2], -7.9, places=3)  # beta in Ruhe [gemessen 2026-12-13]
        finally:
            arm.disconnect()
        self.assertEqual(tr.command_history[-1], "SPERREN")
        self.assertEqual(tr.zustand, "GESPERRT")

    def test_connect_aborts_if_pca9685_missing(self) -> None:
        """FEHLER PCA_ANTWORTET_NICHT (Servoversorgung fehlt) bricht connect() ab."""
        arm, tr = self._make_arm()
        tr.pca_ok = False
        with self.assertRaises(ConnectionError):
            arm.connect()
        self.assertFalse(tr.is_open)

    def test_connect_waits_for_axis_startup(self) -> None:
        """Firmware schaltet die Achsen im Abstand von 1 s ein; vorher gäbe es FEHLER ANLAUF."""
        arm, tr = self._make_arm(anlauf_s=1.0)
        arm.connect()
        try:
            self.assertGreaterEqual(tr.uhr_s, 3.0)
            self.assertTrue(arm.move_to(*RING90, Z_SAFE))
        finally:
            arm.disconnect()

    def test_ik_fk_consistency_and_table_safety(self) -> None:
        """Greifpunkt RING90 auf 1 mm, Ring-Arbeitsraum und harte Tischgrenze z_min."""
        arm, tr = self._make_arm()
        arm.connect()
        try:
            self.assertFalse(arm.is_reachable(*RING90, 2.0))  # unter z_min
            self.assertFalse(arm.move_to(*RING90, 2.0))
            self.assertFalse(arm.is_reachable(0.0, 250.0, 20.0))  # zu weit
            self.assertFalse(arm.is_reachable(0.0, 60.0, 15.0))  # Unterarm müsste unter 600 µs

            for target in [(*RING90, Z_SAFE), (*RING90, Z_GREIF), (-122.8, 94.7, Z_GREIF), (94.9, 113.8, 40.0)]:
                self.assertTrue(arm.is_reachable(*target), f"Sollpunkt unerreichbar: {target}")
                self.assertTrue(arm.move_to(*target, speed=0.5), arm.letzter_fehler)
                st = arm.get_state()
                assert st is not None and st.tcp_xyz_mm is not None
                err = math.dist(target, st.tcp_xyz_mm)
                self.assertLess(err, 1.0, f"IK/FK-Abweichung: {err} mm")

            # Jeder Fahrbefehl ist eine Einzelachse mit ganzer Pulsbreite und Tempo 100 µs/s
            for cmd in _pulse_befehle(tr):
                _, achse, us, tempo = cmd.split()
                self.assertIn(achse, "0123")
                self.assertEqual(tempo, "100")
                self.assertEqual(us, str(int(us)))
        finally:
            arm.disconnect()

    def test_axis1_always_raises_from_above(self) -> None:
        """doku/21: Fahren: Achse 1 brummt von unten; ein höheres Ziel wird erst 50 µs darüber angefahren."""
        arm, tr = self._make_arm()
        arm.connect()
        try:
            self.assertTrue(arm.move_pulses(links_us=800.0))
            n = len(_pulse_befehle(tr))
            self.assertTrue(arm.move_pulses(links_us=1100.0))
            self.assertEqual(_pulse_befehle(tr)[n:], ["PULS 1 1150 100", "PULS 1 1100 100"])
            # Senken geht direkt
            self.assertTrue(arm.move_pulses(links_us=900.0))
            self.assertEqual(_pulse_befehle(tr)[-1], "PULS 1 900 100")
        finally:
            arm.disconnect()

    def test_axis2_always_reaches_target_from_below(self) -> None:
        """Umkehrspanne 3,5°: Achse 2 kommt immer steigend an; kleineres Ziel erst 50 µs darunter."""
        arm, tr = self._make_arm()
        arm.connect()
        try:
            # Nach FREIGABE ist die Richtung unbekannt: auch das gleiche Ziel einmal von unten
            self.assertTrue(arm.move_pulses(rechts_us=1500.0))
            self.assertEqual(_pulse_befehle(tr)[-2:], ["PULS 2 1450 100", "PULS 2 1500 100"])
            n = len(_pulse_befehle(tr))
            self.assertTrue(arm.move_pulses(rechts_us=1700.0))  # steigend: direkt
            self.assertEqual(_pulse_befehle(tr)[n:], ["PULS 2 1700 100"])
            n = len(_pulse_befehle(tr))
            self.assertTrue(arm.move_pulses(rechts_us=1600.0))  # fallend: erst darunter
            self.assertEqual(_pulse_befehle(tr)[n:], ["PULS 2 1550 100", "PULS 2 1600 100"])
            n = len(_pulse_befehle(tr))
            self.assertTrue(arm.move_pulses(rechts_us=1600.0))  # schon von unten da: keine Fahrt
            self.assertEqual(_pulse_befehle(tr)[n:], [])
            self.assertTrue(arm.move_pulses(rechts_us=960.0))  # am unteren Anschlag begrenzt
            self.assertEqual(_pulse_befehle(tr)[-2:], ["PULS 2 950 100", "PULS 2 960 100"])
        finally:
            arm.disconnect()

    def test_out_of_range_is_rejected_before_sending(self) -> None:
        """ANF-FW-03: Pulsbreiten jenseits der Endanschläge werden abgelehnt, nicht gekürzt."""
        arm, tr = self._make_arm()
        arm.connect()
        try:
            n = len(tr.command_history)
            self.assertFalse(arm.move_pulses(rechts_us=2400.0))
            self.assertIn("außerhalb", arm.letzter_fehler)
            self.assertEqual(len(tr.command_history), n)
        finally:
            arm.disconnect()

    def test_firmware_limits_override_config(self) -> None:
        """Die Endanschläge aus HILFE gelten (ANF-FW-03); engere Firmware-Grenzen schränken die IK ein."""
        arm, tr = self._make_arm(grenzen_us=((1000.0, 2000.0), (600.0, 1450.0), (950.0, 2325.0), (1200.0, 1800.0)))
        self.assertTrue(arm.is_reachable(136.7, 72.0, Z_GREIF))  # 35°, braucht etwa 982 µs an Achse 0
        arm.connect()
        try:
            self.assertEqual(arm.endanschlaege_us[0], (1000.0, 2000.0))
            self.assertFalse(arm.is_reachable(136.7, 72.0, Z_GREIF))
            self.assertTrue(arm.is_reachable(*RING90, Z_GREIF))
        finally:
            arm.disconnect()

    def test_axis0_always_from_below(self) -> None:
        """Achse 0 kommt immer mit steigendem Puls ans Ziel (Umkehrspanne 1,1°, seit 2026-12-13)."""
        arm, tr = self._make_arm()
        arm.connect()
        try:
            self.assertTrue(arm.move_pulses(dreh_us=1800.0))
            n = len(_pulse_befehle(tr))
            self.assertTrue(arm.move_pulses(dreh_us=1600.0))
            self.assertEqual(_pulse_befehle(tr)[n:], ["PULS 0 1560 100", "PULS 0 1600 100"])
            n = len(_pulse_befehle(tr))
            self.assertTrue(arm.move_pulses(dreh_us=1700.0))
            self.assertEqual(_pulse_befehle(tr)[n:], ["PULS 0 1700 100"])
        finally:
            arm.disconnect()

    def test_gripper_uses_axis3_and_normed_ratio(self) -> None:
        """ANF-SW-04: open_ratio 0 -> 1235 µs (gegriffen), 1 -> 1450 µs (offen zum Anfahren)."""
        arm, tr = self._make_arm()
        arm.connect()
        try:
            arm.set_gripper(0.0)
            arm.set_gripper(1.0)
            self.assertEqual(_pulse_befehle(tr)[-2:], ["PULS 3 1235 100", "PULS 3 1450 100"])
            st = arm.get_state()
            assert st is not None
            self.assertEqual(st.gripper_open_ratio, 1.0)
        finally:
            arm.disconnect()

    def test_silence_halts_motion_and_is_reported(self) -> None:
        """ANF-FW-07: Fragt der Treiber zu selten nach, hält die Firmware die Fahrt mit HALT FUNKSTILLE an."""
        arm, tr = self._make_arm()
        arm.connect()
        try:
            arm.cfg = replace(arm.cfg, firmware=FirmwareConfig(zustand_abfrage_s=0.6))
            self.assertFalse(arm.move_to(*RING90, Z_SAFE))
            self.assertIn("FUNKSTILLE", arm.letzter_fehler)
            self.assertEqual(tr.zustand, "BEREIT")  # Signal bleibt, die Rampe steht
        finally:
            arm.disconnect()

    def test_emergency_stop_blocks_motion_until_reset(self) -> None:
        """Fail-Safe: SPERREN schaltet die Ausgänge ab; Bewegungen blockiert bis reset_emergency_stop()."""
        arm, tr = self._make_arm()
        arm.connect()
        try:
            arm.emergency_stop()
            self.assertEqual(tr.command_history[-1], "SPERREN")
            self.assertTrue(tr.estop)
            self.assertFalse(arm.move_to(*RING90, Z_SAFE))
            arm.reset_emergency_stop()
            self.assertFalse(tr.estop)
            self.assertTrue(arm.move_to(*RING90, Z_SAFE))
        finally:
            arm.disconnect()

    def test_home_retracts_and_ends_axis1_from_above(self) -> None:
        """Ruhestellung aus der Greifstelle: Achse 1 hebt von oben (1450 -> 1400 µs), Achse 0 kommt von unten."""
        arm, tr = self._make_arm()
        arm.connect()
        try:
            self.assertTrue(arm.move_to(*RING90, Z_GREIF))
            arm.set_gripper(0.0)
            n = len(_pulse_befehle(tr))
            arm.home()
            self.assertEqual(
                _pulse_befehle(tr)[n:],
                ["PULS 1 1450 100", "PULS 1 1400 100", "PULS 2 1450 100", "PULS 2 1500 100", "PULS 0 1460 100",
                 "PULS 0 1500 100", "PULS 3 1500 100"],
            )
        finally:
            arm.disconnect()


if __name__ == "__main__":
    unittest.main()
