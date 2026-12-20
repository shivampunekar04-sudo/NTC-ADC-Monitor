# ADC Acquisition Lab

A 12-bit ADC reads a thermistor at −20 °C just after sampling ground. With a 1 nF capacitor on the input and a 2 µs acquisition window, the C monitor reports **−17.2 °C**. Extend the window to 46.625 µs and it reports **−20.0 °C**. This experiment isolates the charge left on the ADC's sampling capacitor.

![Divider schematic and logarithmic settling curves at minus 20 degrees Celsius](settling.svg)

## Run the lab

Use Python 3.9+ in this folder. The analytical model and tests use only the standard library. For the independent circuit check, install ngspice (on Debian or Ubuntu, run `sudo apt install ngspice`). Tested with Python 3.12 and ngspice 44.2 on Linux.

```sh
python3 acquisition.py
python3 sweep.py --pf 1000 --cycles 16 --previous 0
python3 -m unittest -v
python3 spice_check.py --save circuits
ngspice -b circuits/T-20_C1000pF_rail0.cir
```

The sweep starts with these two lines. The signed error is measured before rounding. The last column gives the minimum clock count that works for both previous rails at that temperature.

```csv
temp_C,settled_code,sampled_code,error_LSB,min_cycles_either_rail
-20,3740,3681,-59.431510,373
```

[Full example CSV](cold_to_hot.csv) · [Timing model](acquisition.py) · [Circuit generator](spice_check.py)

## Reproduce the temperature error

For this optional step, use the [NTC monitor](https://github.com/shivampunekar04-sudo/NTC-ADC-Monitor) with Make and a C11 compiler. In the repository's acquisition folder the monitor is one directory up. For the standalone download, set NTC_DIR to the path of a local clone instead.

```sh
export NTC_DIR=..
make -C "$NTC_DIR" test
python3 -m unittest -v
python3 sweep.py --cycles 16 --raw | "$NTC_DIR/replay"
python3 sweep.py --cycles 373 --raw | "$NTC_DIR/replay"
```

The first data row changes from `3681,OK,-172,0` to `3740,OK,-200,0`. The third field is in tenths of a degree Celsius. Each sample starts from an independently settled divider and a hold capacitor precharged by the other channel. The rows represent different sensor conditions, not a continuously warming sensor.

## What sets the acquisition time?

The upper resistor is 10 kΩ. The lower NTC is 10 kΩ at 25 °C with beta 3950 K. The ADC reference and supply are both 3.3 V. At time zero, a 1 kΩ sampling switch connects the input pin to a 20 pF hold capacitor. The optional pin capacitor starts at the divider voltage. The previous channel sets the initial hold voltage.

With no pin capacitor, the time constant is `(Rsource + Rswitch) × Chold`, where Rsource is the two divider resistors in parallel. Adding a capacitor at the pin introduces a second state. Charge first redistributes between the two capacitors. The divider then replenishes the lost charge. A small initial voltage dip can take a long time to disappear.

For a pin capacitor, define a = 1/(Rsource × Cpin), b = 1/(Rswitch × Chold), c = 1/(Rswitch × Cpin). For deviations p and h from the settled voltage, the circuit equations are

```text
dp/dt = -(a + c)p + ch
dh/dt = bp - bh
```

The two positive decay rates have sum a + b + c and product ab. The initial conditions p(0) = 0 and h'(0) = −b h(0) determine the weights of the two exponentials. The program searches for the earliest integer clock count where the larger absolute error from either previous rail is at most 0.5 LSB. Linearity makes the two rails sufficient to bound every intermediate previous voltage.

## Results at 8 MHz

Each row covers 61 temperatures from −20 to 100 °C in 2 °C steps. The cold end limits timing. Acquisition excludes conversion time.

| Pin capacitance | Minimum cycles across sweep | Acquisition time | Peak error at 16 cycles |
| ---: | ---: | ---: | ---: |
| None | 15 | 1.875 µs | 0.194 LSB |
| 100 pF | 63 | 7.875 µs | 104.236 LSB |
| 1 nF | 373 | 46.625 µs | 59.432 LSB |
| 10 nF | 1980 | 247.500 µs | 7.309 LSB |
| 100 nF | 2945 | 368.125 µs | 0.746 LSB |

A half-LSB budget limits analog settling error. A voltage already near a rounding boundary can still cross it. For compatibility with the C lookup table, the sweep rounds the voltage fraction times 4095, while analog error uses a 3.3 V / 4096 LSB. At 373 cycles with 1 nF and a previous input of zero, three of the 61 codes differ by one count from the settled result.

## Verification and limits

- Eleven standalone tests cover initial conditions, decay, invalid inputs, integer timing boundaries for 305 combinations, the example CSV and quantization. Two additional tests check all 61 calibration points and two C replay streams when the monitor and binary are present.
- ngspice solves the original divider directly. Thirty decks cover three temperatures, five capacitances and two previous rails. Measurements at cycles 1, 16 and either side of the timing threshold give 118 distinct comparisons after duplicate times are merged. Maximum absolute discrepancy was 0.000616 LSB against a 0.005 LSB limit.
- Simulation only. No board or MCU was measured. The model omits leakage, switch charge injection, noise, tolerances, parasitics and incomplete recovery between samples. Timing choices on a particular MCU depend on its available sampling intervals and electrical specifications.

**Try it.** Keep 1 nF and 16 cycles. Change `--previous 0` to `--previous 1`. Predict whether the first ADC code will rise or fall relative to 3740, then check the CSV. Explain the sign using the charge left on the hold capacitor.
