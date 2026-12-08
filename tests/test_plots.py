"""Tests for SVG plot generation."""

import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from antenna_pattern_lab import models, plots


class TestPolarSvg(unittest.TestCase):
    def test_valid_svg_with_pattern(self):
        circle = models.pattern_full_circle({"kind": "dipole", "length_wl": 0.5})
        svg = plots.polar_svg(circle["angle_deg"], circle["power_db"], "test polar")
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertIn("test polar", svg)
        self.assertIn("<polyline", svg)
        self.assertIn("-40 dB", svg)

    def test_title_is_escaped(self):
        circle = models.pattern_full_circle({"kind": "hertzian"})
        svg = plots.polar_svg(circle["angle_deg"], circle["power_db"], "a < b & c")
        self.assertIn("a &lt; b &amp; c", svg)


class TestCartesianSvg(unittest.TestCase):
    def test_valid_svg_with_axes(self):
        cut = models.pattern_cut(
            {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 20.0}
        )
        svg = plots.cartesian_svg(
            cut["angle_deg"], cut["power_db"], "array cut", "angle from broadside (deg)"
        )
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertIn("angle from broadside (deg)", svg)
        self.assertIn("normalised power (dB)", svg)
        self.assertIn("<polyline", svg)


if __name__ == "__main__":
    unittest.main()
