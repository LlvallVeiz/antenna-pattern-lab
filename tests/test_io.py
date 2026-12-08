"""Tests for scenario IO and CSV/JSON export."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from antenna_pattern_lab import io, models


class TestScenarioLoading(unittest.TestCase):
    def test_single_scenario(self):
        scenario = {"name": "dip", "antenna": {"kind": "dipole", "length_wl": 0.5}}
        pairs = io.scenario_configs(scenario)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0][0], "dip")

    def test_compare_scenario(self):
        scenario = {
            "name": "cmp",
            "compare": [
                {"label": "a", "antenna": {"kind": "hertzian"}},
                {"label": "b", "antenna": {"kind": "monopole", "height_wl": 0.25}},
            ],
        }
        pairs = io.scenario_configs(scenario)
        self.assertEqual([label for label, _ in pairs], ["a", "b"])

    def test_invalid_scenario_rejected(self):
        with self.assertRaises(ValueError):
            io.scenario_configs({"name": "empty"})

    def test_load_scenario_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s.json"
            path.write_text(
                json.dumps({"name": "x", "antenna": {"kind": "hertzian"}}),
                encoding="utf-8",
            )
            scenario = io.load_scenario(path)
            self.assertEqual(scenario["name"], "x")


class TestExports(unittest.TestCase):
    def test_pattern_csv_round_trip(self):
        cut = models.pattern_cut({"kind": "dipole", "length_wl": 0.5}, step_deg=1.0)
        with tempfile.TemporaryDirectory() as tmp:
            path = io.write_pattern_csv(Path(tmp) / "pattern.csv", cut)
            with path.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 181)
        self.assertEqual(rows[90]["angle_deg"], "90.000")
        self.assertAlmostEqual(float(rows[90]["power_normalized"]), 1.0, places=6)

    def test_slugify(self):
        self.assertEqual(io.slugify("Half-Wave Dipole!"), "half-wave-dipole")
        self.assertEqual(io.slugify(""), "antenna")

    def test_comparison_csv(self):
        rows = [
            {
                "label": "a",
                "kind": "dipole",
                "directivity_linear": 1.64,
                "directivity_dbi": 2.15,
                "gain_dbi": None,
                "hpbw_deg": 78.0,
                "fnbw_deg": 180.0,
                "sidelobe_level_db": None,
                "front_to_back_db": 0.0,
                "beam_direction_deg": 90.0,
            }
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = io.write_comparison_csv(Path(tmp) / "comparison.csv", rows)
            text = path.read_text(encoding="utf-8")
        self.assertIn("label,kind,directivity_linear", text)
        self.assertIn("a,dipole,1.64", text)


if __name__ == "__main__":
    unittest.main()
