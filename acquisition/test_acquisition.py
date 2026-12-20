import math
import unittest

from acquisition import CAPS, CLOCK, TEMPS, Channel


class SettlingTests(unittest.TestCase):
    def test_midpoint(self):
        ch = Channel(25)
        self.assertEqual(ch.target, 0.5)
        self.assertAlmostEqual(ch.remaining(120e-9), 1 / math.e)

    def test_step_direction(self):
        for cap in CAPS:
            ch = Channel(25, cap)
            self.assertEqual(ch.error(0, 0), -2048)
            self.assertEqual(ch.error(0, 1), 2048)
            self.assertEqual(ch.error(7, 0.5), 0)
            self.assertAlmostEqual(ch.error(3, 0), -ch.error(3, 1))

    def test_minimal_for_either_rail(self):
        for temp in TEMPS:
            for cap in CAPS:
                ch = Channel(temp, cap)
                n = ch.minimum()
                peak = lambda ticks: max(abs(ch.error(ticks, rail)) for rail in (0, 1))
                with self.subTest(temp=temp, cap=cap):
                    self.assertLessEqual(peak(n), 0.5)
                    self.assertGreater(peak(n - 1), 0.5)

    def test_monotone_decay(self):
        for cap in CAPS:
            for t in (-20, 25, 100):
                ch = Channel(t, cap)
                values = [ch.remaining(2**k / CLOCK) for k in range(-8, 20)]
                self.assertEqual(sorted(values, reverse=True), values)
                self.assertGreaterEqual(min(values), 0)
                self.assertLessEqual(max(values), 1)

    def test_near_zero_pin_cap(self):
        for tick in (1, 4, 12):
            self.assertAlmostEqual(Channel(25, 1e-17).worst(tick),
                                   Channel(25).worst(tick), delta=0.001)

    def test_double_hold_doubles_single_pole_time(self):
        self.assertAlmostEqual(Channel(25, hold=40e-12).worst(8), Channel(25).worst(4))

    def test_previous_voltage_bounds(self):
        for v in (-0.1, 1.1, math.nan):
            with self.assertRaises(ValueError):
                Channel(25).error(1, v)

    def test_invalid_inputs(self):
        for args in [(-21,), (101,), (25, -1), (25, 0, 0), (25, 0, 1, 0), (math.inf,)]:
            with self.assertRaises(ValueError):
                Channel(*args)
        with self.assertRaises(ValueError):
            Channel(25).error(-1, 0)

    def test_cold_start_regression(self):
        self.assertEqual([Channel(-20, cap).minimum() for cap in CAPS],
                         [15, 63, 373, 1980, 2945])


if __name__ == "__main__":
    unittest.main()
