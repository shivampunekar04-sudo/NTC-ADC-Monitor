import io
from pathlib import Path
import unittest

import card


class CardTests(unittest.TestCase):
    def test_rails_and_midpoint(self):
        self.assertEqual([card.adc(r) for r in (0, 10000, float("inf"))], [0, 2048, 4095])

    def test_invalid_inputs(self):
        for load, pull in [(-1, 1), (1, 0), (1, float("inf")), (float("nan"), 1)]:
            with self.assertRaises(ValueError):
                card.adc(load, pull)
        for tol, err in [(1, 0), (-0.01, 2), (0, -1), (0, 1.2)]:
            with self.assertRaises(ValueError):
                card.bounds("ROOM", tol, err)

    def test_nonoverlapping_bands(self):
        bands = sorted(card.bounds(row) for row in card.ROWS)
        for (_, high), (low, _) in zip(bands, bands[1:]):
            self.assertLess(high, low)
        self.assertEqual(bands[0], (0, 2))
        self.assertEqual(bands[-1], (4093, 4095))

    def test_interior_tolerances(self):
        for name, load in card.ROWS.items():
            lo, hi = card.bounds(name)
            for r in range(990, 1011):
                for p in range(990, 1011):
                    code = card.adc(load * r / 1000, 10 * p)
                    self.assertLessEqual(lo, max(0, code - 2))
                    self.assertGreaterEqual(hi, min(4095, code + 2))

    def test_hysteresis_margin(self):
        for row, action in zip(list(card.ROWS)[:5], ["clear"] * 3 + ["hold", "set"]):
            lo, hi = card.bounds(row)
            for code in range(lo, hi + 1):
                temp = card.equivalent(code)
                self.assertTrue(-20 < temp < 100)
                state = "clear" if temp <= 55 else "set" if temp >= 60 else "hold"
                self.assertEqual(state, action)

    def test_fixture(self):
        stream = io.StringIO()
        card.report(stream)
        self.assertEqual(stream.getvalue(), Path(__file__).with_name("expected.csv").read_text())


if __name__ == "__main__":
    unittest.main()
