"""Regression tests for the published trial table."""
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from review_trials import DEFAULT, Trial, read_trials, summary


class TrialTests(unittest.TestCase):
    def test_recorded_counts(self):
        rows = read_trials(DEFAULT)
        self.assertEqual(summary(rows), dict(inside_initial=5, inside_revised=2,
                                             changed=3, retracted=3))
        self.assertEqual([r.trial for r in rows if r.stage == "retracted"], ["H1", "H2", "H4"])

    def test_inclusive_boundary(self):
        t = Trial("a", 30, 30.001, "descent_stop")
        self.assertEqual(t.membership(), (True, False))

    def test_radius_cannot_change_recorded_outcome(self):
        rows = read_trials(DEFAULT)
        self.assertEqual(summary(rows, 32)["changed"], 0)
        self.assertEqual(summary(rows, 32)["retracted"], 3)

    def test_bad_values(self):
        for value in (math.nan, math.inf, -0.1):
            with self.assertRaises(ValueError):
                Trial("b", value, 2, "retracted")
        with self.assertRaises(ValueError):
            Trial("c", 1, 2, "unrecorded")
        with self.assertRaises(ValueError):
            Trial("d", 1, 2, "retracted").membership(0)

    def test_duplicate_run(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.csv"
            path.write_text("trial,initial_mm,revised_mm,stage\n" +
                            "T,1,2,retracted\n" * 2, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Repeated"):
                read_trials(path)


if __name__ == "__main__":
    unittest.main()
