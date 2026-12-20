"""Export sampling errors and optional raw inputs for the C temperature monitor."""
import argparse
import csv
import sys

from acquisition import Channel, LEVELS, TEMPS


def code(channel, cycles, previous):
    fraction = channel.target + channel.error(cycles, previous) / LEVELS
    return round((LEVELS - 1) * fraction)


def rows(cap_pf, cycles, previous):
    for t in TEMPS:
        ch = Channel(t, cap_pf * 1e-12)
        yield (t, round(4095 * ch.target), code(ch, cycles, previous),
               f"{ch.error(cycles, previous):.6f}", ch.minimum())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pf", type=float, default=1000, help="pin capacitance in pF")
    parser.add_argument("--cycles", type=int, default=16)
    parser.add_argument("--previous", type=float, default=0, help="previous voltage / Vref")
    parser.add_argument("--raw", action="store_true", help="one ADC code per line")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    try:
        samples = list(rows(args.pf, args.cycles, args.previous))
    except ValueError as exc:
        parser.error(str(exc))
    if not args.raw:
        writer.writerow(["temp_C", "settled_code", "sampled_code", "error_LSB", "min_cycles_either_rail"])
    for row in samples:
        writer.writerow([row[2]] if args.raw else row)


if __name__ == "__main__":
    main()
