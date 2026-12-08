"""Tests for report generation."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from antenna_pattern_lab import report


class TestBuildReport(unittest.TestCase):
    def test_single_antenna_bundle(self):
        scenario = {
            "name": "half-wave-dipole",
            "antenna": {"kind": "dipole", "length_wl": 0.5, "efficiency": 0.95},
        }
        with tempfile.TemporaryDirectory() as tmp:
            result = report.build_report(scenario, tmp)
            out = Path(tmp)
            for name in (
                "half-wave-dipole_pattern.csv",
                "half-wave-dipole_polar.svg",
                "half-wave-dipole_cartesian.svg",
                "metrics.json",
                "report.md",
                "report.html",
            ):
                self.assertTrue((out / name).exists(), name)
            metrics = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
            self.assertAlmostEqual(
                metrics["half-wave-dipole"]["directivity_linear"], 1.64, delta=0.02
            )
            md = (out / "report.md").read_text(encoding="utf-8")
            self.assertIn("half-wave-dipole_polar.svg", md)
            html = (out / "report.html").read_text(encoding="utf-8")
            self.assertIn("<table>", html)
            self.assertEqual(len(result["analyses"]), 1)

    def test_comparison_bundle(self):
        scenario = {
            "name": "uniform-vs-hann",
            "compare": [
                {
                    "label": "uniform-8",
                    "antenna": {"kind": "array", "elements": 8, "taper": "uniform"},
                },
                {
                    "label": "hann-8",
                    "antenna": {"kind": "array", "elements": 8, "taper": "hann"},
                },
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            report.build_report(scenario, tmp)
            out = Path(tmp)
            self.assertTrue((out / "comparison.csv").exists())
            self.assertTrue((out / "uniform-8_polar.svg").exists())
            self.assertTrue((out / "hann-8_cartesian.svg").exists())
            metrics = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
            self.assertLess(
                metrics["hann-8"]["sidelobe_level_db"],
                metrics["uniform-8"]["sidelobe_level_db"],
            )


if __name__ == "__main__":
    unittest.main()
