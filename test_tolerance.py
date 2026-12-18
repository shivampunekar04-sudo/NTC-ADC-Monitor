import unittest
from generate import code
from tolerance import bounds, corners


class CornerTests(unittest.TestCase):
    def test_nominal(self):
        for t in range(-20, 101):
            self.assertEqual(list(corners(t, 0)), [code(t)] * 8)

    def test_beta_cancels_at_25(self):
        self.assertEqual(set(corners(25)), {2027, 2048, 2068})

    def test_firmware(self):
        self.assertEqual(bounds(25, 0), (25, 25, 0))
        low, high, missing = bounds(60)
        self.assertLess(low, 60)
        self.assertGreater(high, 60)
        self.assertEqual(missing, 0)
        for t in [-20, 100]:
            self.assertGreater(bounds(t)[2], 0)

    def test_invalid(self):
        for args in [(101, 0), (-21, 1), (55, -1), (25, 100)]:
            with self.assertRaises(ValueError):
                list(corners(*args))
