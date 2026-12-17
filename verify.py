"""Compare the C monitor to an inverse beta model for every ADC input."""
from pathlib import Path
import csv
from math import log
import subprocess
import sys
import unittest

def run(data):
    return subprocess.run(["./replay"], input=data, capture_output=True, text=True)

class MonitorTests(unittest.TestCase):
    def test_table(self):
        generated = subprocess.check_output([sys.executable, "generate.py"], text=True)
        self.assertEqual(generated, Path("table.inc").read_text())

    def test_sweep(self):
        output = run("".join(f"{n}\n" for n in range(4096)))
        self.assertEqual(output.returncode, 0)
        rows = list(csv.DictReader(output.stdout.splitlines()))
        self.assertEqual(len(rows), 4096)
        errors = []
        last = 101
        for n, row in enumerate(rows):
            self.assertEqual(int(row["adc"]), n)
            expected = ("SHORT_LIKE" if n <= 4 else "OPEN_LIKE" if n >= 4091
                        else "OK" if 267 <= n <= 3740 else "RANGE")
            self.assertEqual(row["status"], expected)
            if expected != "OK":
                self.assertEqual(row["deci_c"], "")
                continue
            t = int(row["deci_c"]) / 10
            self.assertLessEqual(t, last)
            last = t
            ideal = 1 / (1/298.15 + log(n / (4095-n))/3950) - 273.15
            errors.append(abs(t - ideal))
        print(f"{len(errors)} in range, peak model deviation {max(errors):.4f} C")
        self.assertLess(max(errors), 0.15)

    def test_hysteresis(self):
        result = run(Path("demo.txt").read_text())
        self.assertEqual(result.stdout, Path("example.csv").read_text())
        rows = list(csv.DictReader(result.stdout.splitlines()))
        self.assertEqual([int(r["hot"]) for r in rows], [0,0,1,1,1,1,0])

    def test_bad_inputs(self):
        for data in ["-1","65536","3x","\n","5"*100]:
            self.assertEqual(run(data).returncode, 2)
        for data in ["4096","65535"]:
            self.assertIn("BAD_CODE", run(data).stdout)

if __name__ == "__main__":
    unittest.main(verbosity=2)
