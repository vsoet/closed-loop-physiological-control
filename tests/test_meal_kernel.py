import unittest
from math import exp
from research.meal_kernel import apply_virtual_events, propagate

class MealKernelTest(unittest.TestCase):
    def test_equal_rates_and_zero_gap(self):
        self.assertEqual(propagate((2, 4), 0, 0.1, 0.1), (2, 4))
        x, y = propagate((2, 4), 15, .1, .1)
        self.assertAlmostEqual(x, 2*exp(-1.5), 14)
        self.assertAlmostEqual(y, 7*exp(-1.5), 14)

    def test_irregular_split_invariance_and_delayed_appearance(self):
        k = (.07, .09)
        a = apply_virtual_events((0, 0), 0, 11, [(1.2, 5), (9.1, 4)], *k)
        b = apply_virtual_events((0, 0), 0, 5, [(1.2, 5)], *k)
        c = apply_virtual_events(b, 5, 11, [(9.1, 4)], *k)
        for x, y in zip(a, c):
            self.assertAlmostEqual(x, y, 14)
        early = apply_virtual_events((0, 0), 0, 5, [(1, 4)], *k)
        late = apply_virtual_events((0, 0), 0, 5, [(5, 4)], *k)
        self.assertGreater(early[1], 0)
        self.assertEqual(late, (4, 0))

    def test_near_equal_rates_and_bad_event(self):
        _, y = propagate((2, 4), 15, 0.1, 0.100000000000001)
        self.assertAlmostEqual(y, 7*exp(-1.5), 12)
        with self.assertRaises(ValueError):
            apply_virtual_events((0, 0), 0, 3, [(2, 1), (1, 1)], .1, .2)
