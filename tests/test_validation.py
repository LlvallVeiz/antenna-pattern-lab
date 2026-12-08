"""Tests for the textbook validation module."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from antenna_pattern_lab import validation


class TestValidation(unittest.TestCase):
    def test_all_textbook_checks_pass(self):
        checks = validation.run_validation()
        self.assertGreaterEqual(len(checks), 10)
        failures = [c for c in checks if not c["passed"]]
        self.assertEqual(failures, [])

    def test_check_structure(self):
        for check in validation.run_validation():
            self.assertIn("name", check)
            self.assertIn("computed", check)
            self.assertIn("expected", check)
            self.assertIn("tolerance", check)
            self.assertIsInstance(check["passed"], bool)


if __name__ == "__main__":
    unittest.main()
