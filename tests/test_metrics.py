"""Tests for pattern metrics against textbook values."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from antenna_pattern_lab import metrics


class TestTextbookValues(unittest.TestCase):
    def test_hertzian_directivity_and_hpbw(self):
        m = metrics.compute_metrics({"kind": "hertzian"})
        self.assertAlmostEqual(m["directivity_linear"], 1.5, delta=0.01)
        self.assertAlmostEqual(m["hpbw_deg"], 90.0, delta=1.0)

    def test_half_wave_dipole(self):
        m = metrics.compute_metrics({"kind": "dipole", "length_wl": 0.5})
        self.assertAlmostEqual(m["directivity_linear"], 1.64, delta=0.02)
        self.assertAlmostEqual(m["directivity_dbi"], 2.15, delta=0.05)
        self.assertAlmostEqual(m["hpbw_deg"], 78.0, delta=1.5)
        self.assertAlmostEqual(m["beam_direction_deg"], 90.0, delta=0.1)

    def test_quarter_wave_monopole_directivity_doubles(self):
        dipole = metrics.compute_metrics({"kind": "dipole", "length_wl": 0.5})
        monopole = metrics.compute_metrics({"kind": "monopole", "height_wl": 0.25})
        self.assertAlmostEqual(monopole["directivity_linear"], 3.28, delta=0.05)
        self.assertAlmostEqual(
            monopole["directivity_linear"], 2.0 * dipole["directivity_linear"], delta=0.02
        )

    def test_dipole_has_no_sidelobes_and_unity_front_to_back(self):
        m = metrics.compute_metrics({"kind": "dipole", "length_wl": 0.5})
        self.assertIsNone(m["sidelobe_level_db"])
        self.assertAlmostEqual(m["front_to_back_db"], 0.0, delta=0.01)
        self.assertAlmostEqual(m["fnbw_deg"], 180.0, delta=0.1)


class TestGain(unittest.TestCase):
    def test_gain_includes_efficiency(self):
        m = metrics.compute_metrics(
            {"kind": "dipole", "length_wl": 0.5, "efficiency": 0.5}
        )
        expected = m["directivity_dbi"] + 10.0 * math.log10(0.5)
        self.assertAlmostEqual(m["gain_dbi"], expected, places=9)

    def test_gain_absent_without_efficiency(self):
        m = metrics.compute_metrics({"kind": "dipole", "length_wl": 0.5})
        self.assertIsNone(m["gain_dbi"])


class TestArrayMetrics(unittest.TestCase):
    def test_broadside_hpbw_approximation(self):
        m = metrics.compute_metrics(
            {"kind": "array", "elements": 8, "spacing_wl": 0.5, "taper": "uniform"}
        )
        expected = math.degrees(0.886 / (8 * 0.5))
        self.assertAlmostEqual(m["hpbw_deg"], expected, delta=1.0)

    def test_broadside_directivity_approx_n(self):
        m = metrics.compute_metrics(
            {"kind": "array", "elements": 8, "spacing_wl": 0.5, "taper": "uniform"}
        )
        self.assertAlmostEqual(m["directivity_linear"], 8.0, delta=0.4)

    def test_uniform_sidelobe_level(self):
        m = metrics.compute_metrics(
            {"kind": "array", "elements": 16, "spacing_wl": 0.5, "taper": "uniform"}
        )
        self.assertAlmostEqual(m["sidelobe_level_db"], -13.2, delta=1.0)

    def test_steered_beam_direction(self):
        m = metrics.compute_metrics(
            {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 30.0}
        )
        self.assertAlmostEqual(m["beam_direction_deg"], 30.0, delta=0.5)

    def test_hann_taper_lowers_sidelobes_and_widens_beam(self):
        uniform = metrics.compute_metrics(
            {"kind": "array", "elements": 8, "spacing_wl": 0.5, "taper": "uniform"}
        )
        hann = metrics.compute_metrics(
            {"kind": "array", "elements": 8, "spacing_wl": 0.5, "taper": "hann"}
        )
        self.assertLess(hann["sidelobe_level_db"], uniform["sidelobe_level_db"] - 10.0)
        self.assertGreater(hann["hpbw_deg"], uniform["hpbw_deg"])

    def test_steering_widens_beam(self):
        broadside = metrics.compute_metrics(
            {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 0.0}
        )
        steered = metrics.compute_metrics(
            {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 45.0}
        )
        self.assertGreater(steered["hpbw_deg"], broadside["hpbw_deg"])


if __name__ == "__main__":
    unittest.main()
