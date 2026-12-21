"""Exercise the real C alarm for every code in each jumper band, from both states."""
import argparse
import csv
import io
from pathlib import Path
import subprocess
import tempfile

from card import ROWS, adc, bounds, DEMO


def replay(program, codes):
    raw = "".join(f"{n}\n" for n in codes)
    proc = subprocess.run([str(program)], input=raw, text=True, check=True,
                          capture_output=True, timeout=10)
    result = list(csv.DictReader(io.StringIO(proc.stdout)))
    if [int(row["adc"]) for row in result] != codes:
        raise AssertionError("replay lost or reordered a sample")
    return result


def verify(program):
    cases = []
    for row in ROWS:
        low, high = bounds(row)
        for code in range(low, high + 1):
            for start in (0, 1):
                status = {"OPEN": "OPEN_LIKE", "SHORT": "SHORT_LIKE"}.get(row, "OK")
                end = start if row in ("OPEN", "SHORT", "HOLD") else int(row == "HOT")
                cases.append((row, start, code, status, end))
    # Seed the C state before each individual test. ROOM clears and HOT sets.
    codes = [n for _, start, code, _, _ in cases
             for n in (adc(ROWS["HOT" if start else "ROOM"]), code)]
    records = replay(program, codes)
    for i, (row, start, code, status, end) in enumerate(cases):
        seed, actual = records[2*i:2*i+2]
        if (seed["status"], int(seed["hot"])) != ("OK", start):
            raise AssertionError(("seed failed", seed))
        if (actual["status"], int(actual["hot"])) != (status, end):
            raise AssertionError((row, start, code, actual))
        if bool(actual["deci_c"]) != (status == "OK"):
            raise AssertionError(("unexpected temperature field", actual))
    demo = replay(program, [adc(ROWS[name]) for name in DEMO])
    if [int(r["hot"]) for r in demo] != [0, 0, 1, 1, 1, 1, 0]:
        raise AssertionError(demo)
    print(f"{len(cases)} code/state cases passed plus a {len(demo)}-step replay")
    for name, record in zip(DEMO, demo):
        print(name, *record.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("monitor", nargs="?", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "replay"
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-pedantic",
                        "monitor.c", "replay.c", "-o", str(binary)], cwd=args.monitor, check=True)
        verify(binary)
