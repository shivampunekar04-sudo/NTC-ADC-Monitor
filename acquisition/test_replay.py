"""Test the CSV fixture and, when available, the host-built monitor."""
import csv
import io
import os
from pathlib import Path
import re
import subprocess
import unittest

from sweep import rows

HERE = Path(__file__).resolve().parent
MONITOR = Path(os.getenv("NTC_DIR", HERE.parent)).resolve()


class SweepTests(unittest.TestCase):
    def test_fixture(self):
        with (HERE / "cold_to_hot.csv").open() as f:
            reader = csv.reader(f)
            next(reader)
            self.assertEqual(list(reader), [list(map(str, r)) for r in rows(1000, 16, 0)])

    def test_half_lsb_is_not_code_identity(self):
        data = list(rows(1000, 373, 0))
        self.assertLess(max(abs(float(row[3])) for row in data), 0.5)
        self.assertEqual(sum(row[1] != row[2] for row in data), 3)

    @unittest.skipUnless((MONITOR / "table.inc").exists(), "optional NTC table")
    def test_calibration(self):
        table = (MONITOR / "table.inc").read_text()
        values = list(map(int, re.findall(r"^\s*(\d+),", table, re.M)))
        self.assertEqual([r[1] for r in rows(1000, 16, 0)], values)

    @unittest.skipUnless((MONITOR / "replay").is_file(), "optional C replay binary")
    def test_temperature_bias(self):
        for cycles, expected in [(16, "-172"), (373, "-200")]:
            data = list(rows(1000, cycles, 0))
            raw = "".join(f"{r[2]}\n" for r in data)
            result = subprocess.run([str(MONITOR / "replay")], input=raw, text=True,
                                    check=True, capture_output=True, timeout=5)
            samples = list(csv.DictReader(io.StringIO(result.stdout)))
            self.assertEqual([int(s["adc"]) for s in samples], [r[2] for r in data])
            self.assertTrue(all(s["status"] == "OK" for s in samples))
            self.assertEqual(samples[0]["deci_c"], expected)


if __name__ == "__main__":
    unittest.main()
