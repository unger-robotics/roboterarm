"""Tests zur gemessenen Stufe-0-Kinematik (drivers/kinematik_4dof.py) und zur YAML.

G1 und A1 sind am Arm angelernt (2026-12-10, zehn von zehn Umsetzungen im Umsetztest AK-01), die Orte stehen in
doku/messungen/stellen.json. Sie gelten für den Stand mit MG90S an Achse 1 und der damaligen Drehachse;
die Tests dazu prüfen deshalb die Armmaße und die Kopplung mit `KIN_MG90S`, nicht die aktuelle Tabelle.
"""

import json
from pathlib import Path
import unittest

from drivers.kinematik_4dof import (
    Kinematik4DOF,
    Kinematik4DOFConfig,
    KinematikFehler,
    Ort,
    Pulse,
    umgekehrt,
    zwischen,
)
from drivers.rc_servo_protokoll import zerlege_hilfe, zerlege_zustand
from drivers.waveshare_4dof import Waveshare4DOFConfig

ROOT = Path(__file__).resolve().parents[1]
G1_US = Pulse(1545.0, 500.0, 2180.0)  # [gemessen 2026-12-10] angelernte Greifstelle
A1_US = Pulse(1900.0, 500.0, 2180.0)  # [gemessen 2026-12-10] angelernte Ablage
KEGEL_G1 = Ort(0.0, 120.0, 15.0)
KEGEL_A1 = Ort(-81.5, 98.0, 15.0)
# Stand bis 2026-12-12: Achse 1 mit MG90S, Drehachse (-3,1 | -30,6) mm, Versatz -0,4°, r0 11,4 mm, h0 80 mm
# [gemessen 2026-12-09 bis 2026-12-11, Messblatt Teil C]
KIN_MG90S = Kinematik4DOFConfig(
    h0_mm=80.0,
    r0_mm=11.4,
    drehachse_mm=(-3.1, -30.6),
    achse0_versatz_grad=-0.4,
    achse1_tabelle=((500.0, -79.4), (600.0, -65.6), (800.0, -50.6), (1000.0, -34.0), (1100.0, -27.0),
                    (1200.0, -18.6), (1300.0, -10.1), (1400.0, -1.6), (1450.0, 0.0)),
)
TOLERANZ_US = 5.0  # PULS sendet ganze µs; 5 µs sind unter 0,5° an jeder Achse
TOLERANZ_MM = 1.0  # weit unter dem Spiel des Greifers (6 bis 8 mm, doku/21: Greifer)


class TestStuetzstellen(unittest.TestCase):
    def test_beispiele(self) -> None:
        self.assertAlmostEqual(zwischen(((0.0, 0.0), (10.0, 5.0)), 4.0), 2.0)
        self.assertAlmostEqual(umgekehrt(((0.0, 10.0), (10.0, 0.0)), 4.0), 6.0)
        self.assertIsNone(zwischen(((0.0, 0.0), (10.0, 5.0)), 11.0))

    def test_tabellen_reichen_genau_bis_zu_den_endanschlaegen(self) -> None:
        cfg = Kinematik4DOFConfig()
        self.assertEqual(cfg.puls_bereich(0), (575.0, 2500.0))
        self.assertEqual(cfg.puls_bereich(1), (600.0, 1450.0))
        self.assertEqual(cfg.puls_bereich(2), (950.0, 2325.0))

    def test_nicht_monotone_tabelle_wird_abgelehnt(self) -> None:
        with self.assertRaises(ValueError):
            Kinematik4DOFConfig(achse1_tabelle=((500.0, -10.0), (600.0, -20.0), (700.0, -15.0)))

    def test_yaml_entspricht_den_messwerten_im_code(self) -> None:
        """config/waveshare_4dof.yaml und die Vorgabewerte dürfen nicht auseinanderlaufen."""
        aus_yaml = Waveshare4DOFConfig.from_yaml(ROOT / "config" / "waveshare_4dof.yaml")
        vorgabe = Waveshare4DOFConfig()
        self.assertEqual(aus_yaml.kinematics, vorgabe.kinematics)
        self.assertEqual(aus_yaml.achsen, vorgabe.achsen)
        self.assertEqual(aus_yaml.safety, vorgabe.safety)
        self.assertEqual((aus_yaml.gripper_closed_us, aus_yaml.gripper_open_us), (1235.0, 1450.0))


class TestUmrechnung(unittest.TestCase):
    def setUp(self) -> None:
        self.kin = Kinematik4DOF()

    def assertPulseNahe(self, pulse: Pulse | None, soll: Pulse) -> None:
        assert pulse is not None
        self.assertAlmostEqual(pulse.dreh_us, soll.dreh_us, delta=TOLERANZ_US)
        self.assertAlmostEqual(pulse.links_us, soll.links_us, delta=TOLERANZ_US)
        self.assertAlmostEqual(pulse.rechts_us, soll.rechts_us, delta=TOLERANZ_US)

    def test_g1_und_a1_geben_die_angelernten_pulse(self) -> None:
        kin = Kinematik4DOF(KIN_MG90S)
        for ort, soll in ((KEGEL_G1, G1_US), (KEGEL_A1, A1_US)):
            fehler, pulse = kin.rueckwaerts(ort)
            self.assertEqual(fehler, KinematikFehler.OK)
            self.assertPulseNahe(pulse, soll)

    def test_vorwaerts_trifft_den_kegel_an_g1(self) -> None:
        ort = Kinematik4DOF(KIN_MG90S).vorwaerts(G1_US)
        assert ort is not None
        self.assertAlmostEqual(ort.x_mm, KEGEL_G1.x_mm, delta=TOLERANZ_MM)
        self.assertAlmostEqual(ort.y_mm, KEGEL_G1.y_mm, delta=TOLERANZ_MM)
        self.assertAlmostEqual(ort.z_mm, KEGEL_G1.z_mm, delta=TOLERANZ_MM)

    def test_hin_und_zurueck_im_ganzen_bereich(self) -> None:
        for pulse in (Pulse(1500, 1400, 1500), Pulse(1200, 900, 1800), Pulse(2100, 1100, 2100), Pulse(900, 700, 1500)):
            ort = self.kin.vorwaerts(pulse)
            assert ort is not None
            fehler, zurueck = self.kin.rueckwaerts(ort)
            self.assertEqual(fehler, KinematikFehler.OK, pulse)
            self.assertPulseNahe(zurueck, pulse)

    def test_aktuelle_tabelle_g1_liegt_innerhalb_des_rings(self) -> None:
        """Seit 2026-12-13 (MG996R, Achse 1 ab 600 µs) liegt G1 (R ≈ 146 mm) innerhalb des Rings."""
        self.assertEqual(self.kin.rueckwaerts(KEGEL_G1), (KinematikFehler.AUSSER_ENDANSCHLAG, None))

    def test_tisch_nur_auf_dem_ring_erreichbar(self) -> None:
        self.assertEqual(self.kin.rueckwaerts(Ort(0.0, 60.0, 15.0)), (KinematikFehler.AUSSER_ENDANSCHLAG, None))
        self.assertEqual(self.kin.rueckwaerts(Ort(0.0, 118.0, 15.0)), (KinematikFehler.AUSSER_ENDANSCHLAG, None))
        self.assertEqual(self.kin.rueckwaerts(Ort(0.0, 300.0, 15.0)), (KinematikFehler.AUSSER_REICHWEITE, None))
        self.assertIsNone(self.kin.vorwaerts(Pulse(1500, 400, 1500)))

    def test_stellendatei_in_doku(self) -> None:
        daten = json.loads((ROOT / "doku" / "messungen" / "stellen.json").read_text(encoding="utf-8"))
        z = float(daten["frueher"]["_greifhoehe_mm"])  # Stand bis 2026-12-12: 15 mm
        kin = Kinematik4DOF(KIN_MG90S)
        for name, soll in (("G1", G1_US), ("A1", A1_US)):
            stelle = daten["frueher"][name]  # Stand bis 2026-12-12
            fehler, pulse = kin.rueckwaerts(Ort(float(stelle["x_mm"]), float(stelle["y_mm"]), z))
            self.assertEqual(fehler, KinematikFehler.OK, name)
            self.assertPulseNahe(pulse, soll)


class TestProtokoll(unittest.TestCase):
    def test_zustandszeile(self) -> None:
        z = zerlege_zustand("ZUSTAND BEREIT W 90.0 - - - P 1500.0 - - - FEHLER KEINER HALT ZIEL")
        assert z is not None
        self.assertEqual((z.zustand, z.fehler, z.halt), ("BEREIT", "KEINER", "ZIEL"))
        self.assertEqual(z.puls_us, (1500.0, None, None, None))
        self.assertIsNone(zerlege_zustand("OK"))

    def test_hilfe_mit_endanschlaegen(self) -> None:
        zeile = ("HILFE FREIGABE SPERREN STOPP ZUSTAND HILFE FAHRE <achse> <grad> <grad/s> PULS <achse> <us> <us/s> "
                 "GRENZEN 6.8 180.0 9.0 85.5 40.5 164.2 63.0 117.0 PULS 575 2500 600 1450 950 2325 1200 1800")
        self.assertEqual(zerlege_hilfe(zeile), ((575.0, 2500.0), (600.0, 1450.0), (950.0, 2325.0), (1200.0, 1800.0)))
        self.assertIsNone(zerlege_hilfe("HILFE (alt)"))


if __name__ == "__main__":
    unittest.main()
