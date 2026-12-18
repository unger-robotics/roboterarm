"""SIL-Test für experiments/ring_test.py: Ring-Arbeitsraum von Stufe 0 mit simulierter Firmware."""

import csv
import tempfile
import unittest
from pathlib import Path

from experiments import ring_test

ROOT = Path(__file__).resolve().parents[1]


class TestRingTest(unittest.TestCase):
    def _lauf(self, *zusatz: str) -> list[dict[str, str]]:
        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "ring.csv"
            rc = ring_test.main(["--config", str(ROOT / "config/waveshare_4dof.yaml"),
                                 "--out-csv", str(pfad), *zusatz])
            self.assertEqual(rc, 0)
            with pfad.open(encoding="utf-8") as datei:
                return list(csv.DictReader(datei, delimiter=";"))

    RADIEN = ("--radien", "150", "156", "170", "174", "180")

    def test_rechnung_ring_und_begrenzende_achsen(self):
        # Ring in Greifhöhe seit 2026-12-13 (MG996R, r0 2,7 mm, h0 85 mm, z 16 mm): etwa 154,5 bis 176 mm
        zeilen = {float(z["radius_mm"]): z for z in self._lauf(*self.RADIEN)}
        for r in (156.0, 170.0, 174.0):
            self.assertEqual(zeilen[r]["ergebnis"], "OK", r)
            self.assertEqual(zeilen[r]["gefahren"], "nein")
        self.assertIn("Achse 1 < 600", zeilen[150.0]["begrenzung"])
        self.assertIn("Achse 2 > 2325", zeilen[180.0]["begrenzung"])

    def test_simulation_faehrt_nur_ringpunkte(self):
        zeilen = self._lauf("--driver", "mock_4dof", "--fahren", "--winkel", "90", "115", *self.RADIEN)
        gefahren = sorted(float(z["radius_mm"]) for z in zeilen if z["gefahren"] == "ja")
        self.assertEqual(gefahren, [156.0, 156.0, 170.0, 170.0, 174.0, 174.0])
        self.assertTrue(all(z["bemerkung"] == "" for z in zeilen))

    def test_hoehe_mit_einheit_und_komma(self):
        # Am Arm 2026-12-13 eingegeben als „15 mm“; das wurde nicht als Zahl erkannt
        for text, wert in (("15", 15.0), ("15 mm", 15.0), ("15mm", 15.0), ("15,5 MM", 15.5), (" 14.0 ", 14.0)):
            self.assertEqual(ring_test.lies_hoehe(text), wert, text)
        for text in ("", "etwa 15", "15 cm", "q"):
            self.assertIsNone(ring_test.lies_hoehe(text), text)


if __name__ == "__main__":
    unittest.main()
