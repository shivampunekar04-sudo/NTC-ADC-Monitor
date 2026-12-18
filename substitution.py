"""Select E24 substitution resistors to exercise a thermistor divider."""
import csv
from math import log
import sys
from tolerance import evaluate

E24 = (10, 11, 12, 13, 15, 16, 18, 20, 22, 24, 27, 30,
       33, 36, 39, 43, 47, 51, 56, 62, 68, 75, 82, 91)


def equivalent(ohms):
    return 1 / (1/298.15 + log(ohms/10000)/3950) - 273.15


def plan(targets):
    pool = [n * 10**d for d in range(1, 5) for n in E24]
    resistors = [min(pool, key=lambda r: abs(equivalent(r)-t)) for t in targets]
    codes = [round(4095*r/(r+10000)) for r in resistors]
    for target, r, row in zip(targets, resistors, evaluate(codes)):
        yield [target, r, round(equivalent(r), 2), row['adc'], row['status'], row['hot']]


if __name__ == '__main__':
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['target_C', 'E24_ohms', 'equivalent_C', 'adc', 'status', 'hot'])
    writer.writerows(plan([25, 57, 65, 57, 50]))
