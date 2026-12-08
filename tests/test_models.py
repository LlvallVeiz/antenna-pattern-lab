"""Tests for antenna pattern models."""

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from antenna_pattern_lab import models


class TestNormalizeConfig(unittest.TestCase):
    def test_half_wave_alias(self):
        cfg = models.normalize_config({"kind": "half-wave"})
        self.assertEqual(cfg["kind"], "dipole")
        self.assertEqual(cfg["length_wl"], 0.5)

    def test_unknown_kind_rejected(self):
        with self.assertRaises(ValueError):
            models.normalize_config({"kind": "yagi"})

    def test_bad_efficiency_rejected(self):
        with self.assertRaises(ValueError):
            models.normalize_config({"kind": "dipole", "efficiency": 1.5})

    def test_hann_needs_three_elements(self):
        with self.assertRaises(ValueError):
            models.normalize_config({"kind": "array", "elements": 2, "taper": "hann"})


class TestDipoleField(unittest.TestCase):
    def test_hertzian_is_sine(self):
        theta = np.array([0.0, math.pi / 6, math.pi / 2, math.pi])
        np.testing.assert_allclose(models.hertzian_field(theta), np.sin(theta))

    def test_dipole_nulls_on_axis(self):
        field = models.dipole_field(np.array([0.0, math.pi]), 0.5)
        np.testing.assert_allclose(field, [0.0, 0.0], atol=1e-12)

    def test_half_wave_broadside_maximum(self):
        cut = models.pattern_cut({"kind": "dipole", "length_wl": 0.5})
        peak_angle = cut["angle_deg"][int(np.argmax(cut["power"]))]
        self.assertAlmostEqual(float(peak_angle), 90.0, delta=0.1)
        self.assertAlmostEqual(float(cut["power"].max()), 1.0, places=12)

    def test_longer_dipole_pattern_changes(self):
        short = models.pattern_cut({"kind": "dipole", "length_wl": 0.5})
        long = models.pattern_cut({"kind": "dipole", "length_wl": 1.5})
        self.assertFalse(np.allclose(short["power"], long["power"]))


class TestMonopole(unittest.TestCase):
    def test_zero_below_ground_plane(self):
        theta = np.radians(np.array([30.0, 90.0, 120.0, 180.0]))
        field = models.monopole_field(theta, 0.25)
        self.assertGreater(field[0], 0.0)
        self.assertGreater(field[1], 0.0)
        self.assertEqual(field[2], 0.0)
        self.assertEqual(field[3], 0.0)

    def test_matches_equivalent_dipole_above_ground(self):
        theta = np.radians(np.linspace(0.0, 90.0, 19))
        np.testing.assert_allclose(
            models.monopole_field(theta, 0.25), models.dipole_field(theta, 0.5)
        )


class TestArrayFactor(unittest.TestCase):
    def test_weights(self):
        np.testing.assert_allclose(models.taper_weights(4, "uniform"), [1, 1, 1, 1])
        hann = models.taper_weights(8, "hann")
        self.assertAlmostEqual(float(hann[0]), 0.0)
        np.testing.assert_allclose(hann, hann[::-1])

    def test_broadside_peak_at_zero(self):
        cut = models.pattern_cut(
            {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 0.0}
        )
        peak_angle = cut["angle_deg"][int(np.argmax(cut["power"]))]
        self.assertAlmostEqual(float(peak_angle), 0.0, delta=0.1)

    def test_steering_moves_peak(self):
        cut = models.pattern_cut(
            {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": -25.0}
        )
        peak_angle = cut["angle_deg"][int(np.argmax(cut["power"]))]
        self.assertAlmostEqual(float(peak_angle), -25.0, delta=0.1)

    def test_progressive_phase_for_30_degrees(self):
        beta = models.progressive_phase_rad(
            {"kind": "array", "elements": 4, "spacing_wl": 0.5, "steer_deg": 30.0}
        )
        self.assertAlmostEqual(math.degrees(beta), -90.0, places=9)


class TestFullCircle(unittest.TestCase):
    def test_dipole_circle_symmetric(self):
        circle = models.pattern_full_circle({"kind": "dipole", "length_wl": 0.5})
        power = circle["power"]
        self.assertAlmostEqual(float(power.max()), 1.0, places=12)
        # Broadside directions (90 and 270 deg) both peak.
        idx90 = int(np.argmin(np.abs(circle["angle_deg"] - 90.0)))
        idx270 = int(np.argmin(np.abs(circle["angle_deg"] - 270.0)))
        self.assertAlmostEqual(float(power[idx90]), 1.0, delta=1e-6)
        self.assertAlmostEqual(float(power[idx270]), 1.0, delta=1e-6)

    def test_monopole_circle_zero_below_horizon(self):
        circle = models.pattern_full_circle({"kind": "monopole", "height_wl": 0.25})
        below = (circle["angle_deg"] > 90.0) & (circle["angle_deg"] < 270.0)
        self.assertTrue(np.all(circle["power"][below] == 0.0))


if __name__ == "__main__":
    unittest.main()
