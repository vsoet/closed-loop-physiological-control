import math
import unittest

from research.smoke import make_tape, summary

class MetricsTest(unittest.TestCase):
    def test_thresholds_exact(self):
        s = summary([53.9, 54, 69.9, 70, 180, 180.1, 90, 100])
        self.assertEqual(s["tir_70_180_pct"], 50)
        self.assertEqual(s["tbr_lt70_pct"], 37.5)
        self.assertEqual(s["tbr_lt54_pct"], 12.5)
        self.assertEqual(s["tar_gt180_pct"], 12.5)

    def test_reject_unscorable_data(self):
        for data in ([], [0], [math.nan], [math.inf]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                summary(data)

    def test_fixed_tapes(self):
        t = make_tape(123, 14 * 1440, 3)
        self.assertEqual(len(t), 42)
        self.assertTrue(all(k % 3 == 0 for k in t))
        self.assertEqual(t, make_tape(123, 14 * 1440, 3))
        self.assertNotEqual(t, make_tape(124, 14 * 1440, 3))
