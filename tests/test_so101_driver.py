"""Unit- & SIL-Tests für drivers/so101_follower.py (ohne physische Hardware ausführbar)."""

import math
import struct
import unittest

from drivers.so101_follower import (
    SO101BusConfig,
    SO101Config,
    SO101FollowerArm,
    SO101TelemetryConfig,
    STSInst,
    STSReg,
    SimulatedST3215Bus,
    build_sts_packet,
)


class TestSO101FollowerDriver(unittest.TestCase):
    def _make_arm(self) -> tuple[SO101FollowerArm, SimulatedST3215Bus]:
        bus = SimulatedST3215Bus([1, 2, 3, 4, 5, 6])
        cfg = SO101Config(
            bus=SO101BusConfig(post_init_delay_s=0.0, simulated_bus=True),
            telemetry=SO101TelemetryConfig(peephole_enabled=True, peephole_period_cycles=1, log_csv_path=None),
        )
        return SO101FollowerArm(cfg, transport=bus), bus

    def test_packet_framing_and_checksum(self) -> None:
        pkt = build_sts_packet(1, STSInst.PING)
        self.assertEqual(pkt, bytes([0xFF, 0xFF, 0x01, 0x02, 0x01, 0xFB]))

    def test_torque_limit_written_before_torque_enable(self) -> None:
        """Kramp (2024): Schutzlimit (Addr 48) MUSS vor Torque Enable (Addr 40 = 1) gesetzt werden."""
        arm, bus = self._make_arm()
        arm.connect()
        try:
            for sid in range(1, 7):
                writes_for_sid = [(idx, addr, data) for idx, (s, addr, data) in enumerate(bus.write_history) if s == sid]
                limit_indices = [idx for idx, addr, _ in writes_for_sid if addr == STSReg.TORQUE_LIMIT]
                enable_indices = [
                    idx for idx, addr, data in writes_for_sid if addr == STSReg.TORQUE_ENABLE and data == bytes([1])
                ]
                self.assertTrue(limit_indices, f"Kein TORQUE_LIMIT für Servo {sid} geschrieben")
                self.assertTrue(enable_indices, f"Kein TORQUE_ENABLE=1 für Servo {sid} geschrieben")
                self.assertLess(max(limit_indices), min(enable_indices))
            # Greifer (ID 6) muss auf 35 % (350) begrenzt sein
            grip_limit = struct.unpack_from("<H", bus.regs[6], STSReg.TORQUE_LIMIT)[0]
            self.assertEqual(grip_limit, 350)
        finally:
            arm.disconnect()

    def test_block_read_and_peephole_temperature_round_robin(self) -> None:
        """Kramp (6-Byte-Block-Read) + Thiele (genau 1 Servo pro Zyklus im Peephole)."""
        arm, bus = self._make_arm()
        arm.connect()
        try:
            bus.read_history.clear()
            state = arm.get_state()
            self.assertIsNotNone(state)
            assert state is not None
            self.assertEqual(len(state.joint_angles_deg), 6)
            self.assertEqual(len(state.joint_loads or ()), 6)
            self.assertEqual(len(state.temperatures_c or ()), 6)

            fast_reads = [r for r in bus.read_history if r[1] == STSReg.PRESENT_POSITION and r[2] == 6]
            peephole_reads = [r for r in bus.read_history if r[1] == STSReg.PRESENT_VOLTAGE and r[2] == 2]
            self.assertEqual(len(fast_reads), 6, "Erwartet 6 schnelle 6-Byte-Block-Reads")
            self.assertEqual(len(peephole_reads), 1, "Erwartet exakt 1 Peephole-Read pro Zyklus")

            polled_ids = [peephole_reads[0][0]]
            for _ in range(5):
                bus.read_history.clear()
                arm.get_state()
                p = [r[0] for r in bus.read_history if r[1] == STSReg.PRESENT_VOLTAGE]
                self.assertEqual(len(p), 1)
                polled_ids.append(p[0])
            self.assertEqual(sorted(polled_ids), [1, 2, 3, 4, 5, 6])
        finally:
            arm.disconnect()

    def test_ik_fk_consistency_and_table_safety(self) -> None:
        """Prüft IK/FK-Umkehrbarkeit und harte Tischgrenze z_min (HAZOP/STPA)."""
        arm, _ = self._make_arm()
        arm.connect()
        try:
            self.assertFalse(arm.is_reachable(0.0, 180.0, 2.0))
            self.assertFalse(arm.move_to(0.0, 180.0, 2.0))

            target = (40.0, 170.0, 20.0)
            self.assertTrue(arm.is_reachable(*target))
            self.assertTrue(arm.move_to(*target, speed=0.6))
            state = arm.get_state()
            assert state is not None and state.tcp_xyz_mm is not None
            err = math.dist(target, state.tcp_xyz_mm)
            self.assertLess(err, 1.0, f"IK/FK-Abweichung zu groß: {err:.3f} mm")
        finally:
            arm.disconnect()

    def test_overtemperature_triggers_emergency_stop(self) -> None:
        """Fail-Safe-Test: Übertemperatur im Peephole löst sofortigen E-Stop aus."""
        arm, bus = self._make_arm()
        arm.connect()
        try:
            for sid in range(1, 7):
                bus.regs[sid][STSReg.PRESENT_TEMPERATURE] = 70
            arm.get_state()
            self.assertTrue(arm._estop_active)
            for sid in range(1, 7):
                self.assertEqual(bus.regs[sid][STSReg.TORQUE_ENABLE], 0)
        finally:
            arm.disconnect()


if __name__ == "__main__":
    unittest.main()
