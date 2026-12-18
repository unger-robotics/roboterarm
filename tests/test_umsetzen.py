"""SIL-Test für experiments/umsetzen.py (AK-01) mit nachgebildeter Firmware, ohne Hardware."""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

from experiments import umsetzen

ROOT = Path(__file__).resolve().parents[1]
CONFIG = str(ROOT / "config/waveshare_4dof.yaml")


class TestUmsetzen(unittest.TestCase):
    def test_stellen_aus_der_datei_liegen_auf_dem_ring(self) -> None:
        stellen = umsetzen.stellen_laden(ROOT / "doku/messungen/stellen.json")
        self.assertIn("G1", stellen)
        self.assertIn("A1", stellen)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(umsetzen.main(["--config", CONFIG, "--nur-zeigen"]), 0)

    def test_simulation_setzt_hin_und_zurueck(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            pfad = Path(tmp) / "u.csv"
            rc = umsetzen.main(["--config", CONFIG, "--anzahl", "2", "--pause", "0", "--out", str(pfad)])
            self.assertEqual(rc, 0)
            with pfad.open(encoding="utf-8") as datei:
                zeilen = list(csv.DictReader(datei, delimiter=";"))
        self.assertEqual([(z["von"], z["nach"], z["ok"]) for z in zeilen], [("G1", "A1", "ja"), ("A1", "G1", "ja")])
        self.assertTrue(all(len(z["spur"].split()) == 9 for z in zeilen))

    def test_ruhe_faehrt_nur_in_die_ruhestellung(self) -> None:
        ausgabe = io.StringIO()
        with contextlib.redirect_stdout(ausgabe):
            self.assertEqual(umsetzen.main(["--config", CONFIG, "--ruhe"]), 0)
        self.assertIn("Ruhestellung, Pulse 1500 / 1400 / 1500 / 1500 µs", ausgabe.getvalue())

    def test_strecken_faehrt_an_die_oberen_anschlaege(self) -> None:
        ausgabe = io.StringIO()
        with contextlib.redirect_stdout(ausgabe):
            self.assertEqual(umsetzen.main(["--config", CONFIG, "--strecken"]), 0)
        text = ausgabe.getvalue()
        self.assertIn("Ausgestreckt, Pulse 1500 / 1450 / 2325 µs", text)
        self.assertIn("R 208.3 mm", text)

    def test_ruhe_nicht_mit_strecken(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            umsetzen.main(["--config", CONFIG, "--ruhe", "--strecken"])

    def test_ruhe_nicht_mit_zeigen(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            umsetzen.main(["--config", CONFIG, "--ruhe", "--zeigen", "G1"])

    def test_unerreichbare_stelle_wird_abgelehnt(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = umsetzen.main(["--config", CONFIG, "--g1", "0", "120", "--a1", "-87.6", "121.7", "--nur-zeigen"])
        self.assertEqual(rc, 1)  # alte G1 (R ≈ 146 mm) liegt innerhalb des Rings


if __name__ == "__main__":
    unittest.main()
