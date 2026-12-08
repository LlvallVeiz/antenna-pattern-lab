"""Dedicated tests for the uniform linear array factor."""

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from antenna_pattern_lab import metrics, models


class TestClosedForm(unittest.TestCase):
    def test_matches_geometric_series_closed_form(self):
        cfg = {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 0.0}
        theta = np.radians(np.linspace(-80.0, 80.0, 161))
        psi = math.pi * np.sin(theta)  # kd = pi for d = lambda/2
        with np.errstate(divide="ignore", invalid="ignore"):
            closed = np.abs(np.sin(8 * psi / 2.0) / (8.0 * np.sin(psi / 2.0)))
        closed = np.where(np.abs(psi) < 1e-12, 1.0, closed)
        np.testing.assert_allclose(models.array_field(theta, cfg), closed, atol=1e-9)

    def test_first_null_position_broadside(self):
        # First null at sin(theta) = 1/(N * d/lambda) = 1/4 for N=8, d=lambda/2.
        cfg = {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 0.0}
        m = metrics.compute_metrics(cfg)
        expected_fnbw = 2.0 * math.degrees(math.asin(0.25))
        self.assertAlmostEqual(m["fnbw_deg"], expected_fnbw, delta=0.5)


class TestGratingLobes(unittest.TestCase):
    def test_wide_spacing_creates_grating_lobe(self):
        # d = lambda steered to 30 deg puts a grating lobe at sin(theta) = -0.5.
        cfg = {"kind": "array", "elements": 8, "spacing_wl": 1.0, "steer_deg": 30.0}
        cut = models.pattern_cut(cfg, step_deg=0.05)
        near_grating = np.abs(cut["angle_deg"] + 30.0) < 1.0
        self.assertGreater(float(cut["power"][near_grating].max()), 0.99)

    def test_half_wave_spacing_has_no_grating_lobe(self):
        cfg = {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 30.0}
        m = metrics.compute_metrics(cfg)
        self.assertLess(m["sidelobe_level_db"], -10.0)


class TestTaperWeightsEffect(unittest.TestCase):
    def test_hann_reduces_directivity_slightly(self):
        uniform = metrics.compute_metrics(
            {"kind": "array", "elements": 16, "spacing_wl": 0.5, "taper": "uniform"}
        )
        hann = metrics.compute_metrics(
            {"kind": "array", "elements": 16, "spacing_wl": 0.5, "taper": "hann"}
        )
        self.assertLess(hann["directivity_linear"], uniform["directivity_linear"])
        self.assertLess(hann["sidelobe_level_db"], -28.0)


if __name__ == "__main__":
    unittest.main()
