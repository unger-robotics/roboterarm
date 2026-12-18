"""Unit-Tests für experiments/workspace_heatmap.py (AK-02 CSV-Zuordnung)."""

import unittest

from experiments.workspace_heatmap import resolve_compare_csv_pair


class TestWorkspaceHeatmapHelpers(unittest.TestCase):
    def test_compare_csv_order_when_running_stage0(self) -> None:
        c0, c1 = resolve_compare_csv_pair("waveshare_4dof", "data/m3_4dof.csv", "data/m3_so101.csv")
        self.assertEqual((c0, c1), ("data/m3_4dof.csv", "data/m3_so101.csv"))

    def test_compare_csv_order_when_running_stage1(self) -> None:
        c0, c1 = resolve_compare_csv_pair("so101_follower", "data/m3_so101.csv", "data/m3_4dof.csv")
        self.assertEqual((c0, c1), ("data/m3_4dof.csv", "data/m3_so101.csv"))

    def test_compare_csv_order_for_mock_drivers(self) -> None:
        self.assertEqual(
            resolve_compare_csv_pair("mock_so101", "so101.csv", "4dof.csv"),
            ("4dof.csv", "so101.csv"),
        )
        self.assertEqual(
            resolve_compare_csv_pair("mock_4dof", "4dof.csv", "so101.csv"),
            ("4dof.csv", "so101.csv"),
        )


if __name__ == "__main__":
    unittest.main()
