"""Tests for the CLI subcommands."""

import io as stdlib_io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from antenna_pattern_lab import cli


def run_cli(argv):
    buffer = stdlib_io.StringIO()
    with redirect_stdout(buffer), redirect_stderr(stdlib_io.StringIO()):
        code = cli.main(argv)
    return code, buffer.getvalue()


class TestCli(unittest.TestCase):
    def test_pattern_subcommand(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run_cli(
                ["pattern", "--kind", "half-wave", "--efficiency", "0.95", "--outdir", tmp]
            )
            self.assertEqual(code, 0)
            self.assertIn("directivity", output)
            metrics = json.loads((Path(tmp) / "metrics.json").read_text(encoding="utf-8"))
            self.assertAlmostEqual(
                metrics["element-antenna"]["directivity_dbi"], 2.15, delta=0.05
            )

    def test_array_subcommand(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run_cli(
                [
                    "array",
                    "--elements",
                    "8",
                    "--steer-deg",
                    "30",
                    "--taper",
                    "hann",
                    "--outdir",
                    tmp,
                ]
            )
            self.assertEqual(code, 0)
            self.assertIn("beam direction", output)
            metrics = json.loads((Path(tmp) / "metrics.json").read_text(encoding="utf-8"))
            self.assertAlmostEqual(
                metrics["linear-array"]["beam_direction_deg"], 30.0, delta=0.5
            )

    def test_report_and_compare_subcommands(self):
        scenario = {
            "name": "cmp",
            "compare": [
                {"label": "u", "antenna": {"kind": "array", "elements": 4, "taper": "uniform"}},
                {"label": "h", "antenna": {"kind": "array", "elements": 4, "taper": "hann"}},
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            scenario_path = Path(tmp) / "scenario.json"
            scenario_path.write_text(json.dumps(scenario), encoding="utf-8")
            code, _ = run_cli(
                ["report", "--scenario", str(scenario_path), "--outdir", str(Path(tmp) / "r")]
            )
            self.assertEqual(code, 0)
            self.assertTrue((Path(tmp) / "r" / "report.md").exists())
            code, output = run_cli(
                ["compare", "--scenario", str(scenario_path), "--outdir", str(Path(tmp) / "c")]
            )
            self.assertEqual(code, 0)
            self.assertIn("comparison table", output)
            self.assertTrue((Path(tmp) / "c" / "comparison.csv").exists())

    def test_validate_subcommand(self):
        code, output = run_cli(["validate"])
        self.assertEqual(code, 0)
        self.assertIn("textbook checks passed", output)

    def test_invalid_config_returns_error_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _ = run_cli(
                ["array", "--elements", "2", "--taper", "hann", "--outdir", tmp]
            )
            self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
