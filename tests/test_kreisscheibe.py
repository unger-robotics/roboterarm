"""SIL-Test für experiments/kreisscheibe.py: Polarraster um die Drehachse mit simulierter Firmware."""

import contextlib
import csv
import io
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from drivers.waveshare_4dof import SerialConfig, Waveshare4DOFArm, Waveshare4DOFConfig
from experiments import kreisscheibe

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/waveshare_4dof.yaml"


def _arm() -> Waveshare4DOFArm:
    return Waveshare4DOFArm(replace(Waveshare4DOFConfig.from_yaml(CONFIG), serial=SerialConfig(simulated_serial=True)))


class TestKreisscheibe(unittest.TestCase):
    def test_raster_greifhoehe_liegt_auf_dem_ring(self):
        punkte, bereiche = kreisscheibe.plane_raster(_arm(), [60.0, 90.0, 120.0], 16.0, 12.0)
        for b in bereiche.values():  # seit 2026-12-13 (MG996R, r0 2,7 mm, h0 85 mm, z 16 mm) etwa 154,5 bis 176 mm
            self.assertAlmostEqual(b[0], 154.6, delta=0.5)
            self.assertAlmostEqual(b[1], 175.9, delta=0.5)
        # Schlangenlinie: 60° nach außen, 90° nach innen, 120° nach außen
        radien = [round(p.radius_mm) for p in punkte]
        self.assertEqual(len(radien), 6)  # Ring 21 mm breit, Schritt 12 mm: zwei Radien je Winkel
        self.assertLess(radien[0], radien[1])
        self.assertGreater(radien[2], radien[3])
        self.assertLess(radien[4], radien[5])

    def test_transithoehe_ist_breiter(self):
        _punkte, bereiche = kreisscheibe.plane_raster(_arm(), [90.0], 55.0, 10.0)
        r0, r1 = bereiche[90.0]
        self.assertLess(r0, 140.0)  # seit 2026-12-13 (h0 85 mm, r0 2,7 mm) etwa 133,5 bis 202,5 mm
        self.assertGreater(r1, 200.0)

    def test_simulation_faehrt_alle_punkte(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            stamm = Path(tmp) / "ks"
            rc = kreisscheibe.main(["--config", str(CONFIG), "--fahren", "--pause", "0", "--direkt", "--dr", "12",
                                    "--winkel", "75", "105", "--out", str(stamm), "--kein-plot"])
            self.assertEqual(rc, 0)
            with stamm.with_suffix(".csv").open(encoding="utf-8") as datei:
                zeilen = list(csv.DictReader(datei, delimiter=";"))
        self.assertEqual(len(zeilen), 4)
        self.assertTrue(all(z["gefahren"] == "ja" and z["bemerkung"] == "" for z in zeilen))

    def test_kamera_nur_am_arm(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            kreisscheibe.main(["--kamera", "--fahren"])


if __name__ == "__main__":
    unittest.main()
