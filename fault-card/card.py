"""Predict the 12-bit ADC code of a passive jumper card in a 10k divider."""
import argparse
import csv
import math
import sys
from itertools import product

ROWS = {"COLD": 33000, "ROOM": 10000, "CLEAR": 3300, "HOLD": 2700, "HOT": 1800,
        "SHORT": 0, "OPEN": math.inf}
DEMO = "ROOM HOLD HOT HOLD OPEN SHORT CLEAR".split()


def adc(load, pull=10000):
    if not math.isfinite(pull) or pull <= 0 or math.isnan(load) or load < 0:
        raise ValueError("require a positive finite pull-up and nonnegative load")
    if load == math.inf:
        return 4095
    return round(4095 * load / (pull + load))


def bounds(row, tolerance=0.01, error=2):
    """Include both resistor tolerances and an extra signed ADC error in counts."""
    if not 0 <= tolerance < 1 or not isinstance(error, int) or error < 0:
        raise ValueError("invalid tolerance or ADC count allowance")
    factors = [1 - tolerance, 1 + tolerance]
    codes = [adc(ROWS[row] * a, 10000 * b) for a, b in product(factors, repeat=2)]
    return max(0, min(codes) - error), min(4095, max(codes) + error)


def equivalent(code):
    """Nominal B3950 temperature, without rounding to the firmware lookup table."""
    if not 0 < code < 4095:
        return None
    return 1 / (1 / 298.15 + math.log(code / (4095 - code)) / 3950) - 273.15


def report(stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["row", "pins", "ohms", "nominal", "min_code", "max_code", "equiv_C"])
    for idx, (row, ohms) in enumerate(ROWS.items()):
        pins = f"{2*idx+1}-{2*idx+2}" if row != "OPEN" else "none"
        code = adc(ohms)
        temp = equivalent(code)
        writer.writerow([row, pins, ohms, code, *bounds(row),
                         "" if temp is None else f"{temp:.2f}"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", nargs="*", choices=list(ROWS),
                        help="emit only ADC codes, in the requested row order")
    args = parser.parse_args()
    if args.raw is None:
        report(sys.stdout)
    else:
        for name in args.raw or DEMO:
            print(adc(ROWS[name]))
