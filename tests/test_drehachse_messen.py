"""Tests für experiments/drehachse_messen.py: Kreis durch die Orte von Marker 10 (ohne Hardware)."""

import math
import unittest

import numpy as np

from experiments.drehachse_messen import kreis_anpassen


class TestKreisAnpassen(unittest.TestCase):
    def test_drei_punkte_genau(self) -> None:
        punkte = [(1.0 + 5.0 * math.cos(w), 2.0 + 5.0 * math.sin(w)) for w in (0.1, 1.0, 2.5)]
        cx, cy, r, rest = kreis_anpassen(punkte)
        self.assertAlmostEqual(cx, 1.0, places=6)
        self.assertAlmostEqual(cy, 2.0, places=6)
        self.assertAlmostEqual(r, 5.0, places=6)
        self.assertLess(rest, 1e-6)

    def test_bogen_mit_rauschen_wie_am_arm(self) -> None:
        """Bogen 10°..160° mit Radius 131 mm und 0,3 mm Rauschen, wie bei der Messung am 2026-12-13."""
        zufall = np.random.default_rng(7)
        punkte = [(-2.6 + 131.0 * math.cos(math.radians(w)) + zufall.normal(0.0, 0.3),
                   -25.5 + 131.0 * math.sin(math.radians(w)) + zufall.normal(0.0, 0.3)) for w in range(10, 170, 10)]
        cx, cy, r, rest = kreis_anpassen(punkte)
        self.assertAlmostEqual(cx, -2.6, delta=0.5)
        self.assertAlmostEqual(cy, -25.5, delta=0.5)
        self.assertAlmostEqual(r, 131.0, delta=0.5)
        self.assertLess(rest, 0.5)

    def test_zu_wenige_punkte(self) -> None:
        with self.assertRaises(ValueError):
            kreis_anpassen([(0.0, 0.0), (1.0, 1.0)])


if __name__ == "__main__":
    unittest.main()
