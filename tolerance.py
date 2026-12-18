"""Send divider tolerance corners through the compiled monitor, one temperature at a time."""
import csv
from itertools import product
from math import exp
from pathlib import Path
import subprocess
import sys


def corners(temp_c, percent=1):
    if not (-20 <= temp_c <= 100 and 0 <= percent < 100):
        raise ValueError("Expect -20..100 C and 0 <= tolerance < 100 percent")
    delta = 1/(temp_c + 273.15) - 1/298.15
    f = percent / 100
    for pull, ntc, beta in product((-1, 1), repeat=3):
        lower = (1 + ntc*f) * exp(3950 * (1 + beta*f) * delta)
        yield round(4095 * lower / (lower + 1 + pull*f))


def evaluate(codes):
    binary = Path(__file__).resolve().with_name("replay")
    text = ''.join(f'{n}\n' for n in codes)
    result = subprocess.run([str(binary)], input=text, capture_output=True,
                            text=True, check=True)
    return list(csv.DictReader(result.stdout.splitlines()))


def bounds(temp_c, percent=1):
    rows = evaluate(corners(temp_c, percent))
    valid = [int(r['deci_c'])/10 for r in rows if r['status'] == 'OK']
    return min(valid, default=None), max(valid, default=None), len(rows)-len(valid)


if __name__ == '__main__':
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['actual_C', 'min_valid_C', 'max_valid_C', 'invalid_corners'])
    for temp in range(-20, 101, 5):
        out.writerow([temp, *bounds(temp)])
