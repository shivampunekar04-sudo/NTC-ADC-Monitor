"""Compare the analytic solution to transient simulations of the physical divider."""
import argparse
import math
import re
import subprocess
import tempfile
from pathlib import Path

from acquisition import CAPS, CLOCK, LEVELS, Channel

VREF = 3.3


def netlist(ch, previous, ticks):
    end = max(ticks) / CLOCK
    pin_cap = f"Cpin pin 0 {ch.bucket} ic={ch.target * VREF}" if ch.bucket else ""
    measures = "\n".join(f".meas tran v{n} FIND v(hold) AT={n / CLOCK}" for n in ticks)
    return f"""NTC mux acquisition at {ch.temp} C
Vref ref 0 {VREF}
Rtop ref pin 10k
Rntc pin 0 {ch.ntc}
{pin_cap}
Rswitch pin hold {ch.switch}
Chold hold 0 {ch.hold} ic={previous * VREF}
.options reltol=1e-10 vntol=1e-12 abstol=1e-16 trtol=0.1 method=trap
.tran 1n {end * 1.01} 0 {end / 2000} uic
{measures}
.end
"""


def check(folder):
    discrepancies = []
    for cap in CAPS:
        for temp in (-20, 25, 100):
            ch = Channel(temp, cap)
            n = ch.minimum()
            ticks = sorted({1, 16, n - 1, n})
            for rail in (0, 1):
                path = folder / f"T{temp}_C{cap * 1e12:.0f}pF_rail{rail}.cir"
                path.write_text(netlist(ch, rail, ticks))
                run = subprocess.run(["ngspice", "-n", "-b", str(path)], text=True,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     timeout=30, check=True)
                values = dict(re.findall(r"^v(\d+)\s+=\s+(\S+)", run.stdout, re.M))
                for tick in ticks:
                    if str(tick) not in values:
                        raise RuntimeError(f"missing v{tick} for {path}\n{run.stdout[-500:]}")
                    actual = (float(values[str(tick)]) / VREF - ch.target) * LEVELS
                    expected = ch.error(tick, rail)
                    delta = abs(actual - expected)
                    if not math.isfinite(delta) or delta > 0.005:
                        raise AssertionError((path.name, tick, actual, expected))
                    discrepancies.append(delta)
    print(f"{len(discrepancies)} comparisons passed, max difference "
          f"{max(discrepancies):.6f} LSB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--save", type=Path, help="keep the generated circuit decks here")
    args = parser.parse_args()
    if args.save:
        args.save.mkdir(parents=True, exist_ok=True)
        check(args.save)
    else:
        with tempfile.TemporaryDirectory() as folder:
            check(Path(folder))
