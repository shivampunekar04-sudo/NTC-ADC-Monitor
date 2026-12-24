# NTC ADC Monitor

Convert 12-bit ADC samples to temperature with integer arithmetic on the target. A two-threshold alarm avoids rapid switching near a limit. The same conversion function runs on a PC with simulated readings.

## Run in a terminal

Use Linux, macOS or WSL with a C11 compiler, Make and Python 3.8+.

```sh
make test
./replay < demo.txt
printf '2048\n700\n870\n950\n' | ./replay
```

The last command prints the following CSV. Divide deci_c by ten for degrees Celsius.

```csv
adc,status,deci_c,hot
2048,OK,250,0
700,OK,654,1
870,OK,577,1
950,OK,546,0
```

Try feeding 870 as the first sample. At 57.7 °C the output depends on the preceding state. The alarm sets at 60 °C and clears at 55 °C. In between it remembers its last state. See demo.txt and example.csv for the same experiment with two simulated faults.

## Circuit assumptions

A 10 kΩ fixed resistor connects the reference supply to the ADC node. A 10 kΩ NTC at 25 °C with beta 3950 K connects the node to ground. The ADC uses the same supply as its reference. Heating the NTC lowers its resistance, pulling the code down. At 25 °C both resistances match and the code is approximately 2048.

The model uses code = round(4095 × Rntc / (10000 + Rntc)). The generator evaluates the exponential beta equation every 2 °C from −20 through 100 °C. The firmware binary-searches 61 descending codes (122 bytes on an 8-bit-byte system) and linearly interpolates between adjacent points. Only the offline generator and reference test need floating point.

## Firmware integration

Compile monitor.c with monitor.h and table.inc. Initialize a bool called hot to false. Pass each raw ADC sample and hot into sample(), then retain the returned hot for the next call. Each channel needs its own state. Always check status before consuming deci_c.

| ADC code | Status | Interpretation |
| --- | --- | --- |
| 0–4 | SHORT_LIKE | Node near ground |
| 5–266 or 3741–4090 | RANGE | Outside the modeled temperature interval |
| 267–3740 | VALID (CSV OK) | Temperature available |
| 4091–4095 | OPEN_LIKE | Node near supply |
| 4096–65535 | BAD_CODE | Outside 12-bit input |

Invalid inputs preserve the last alarm state and return a blank temperature in CSV. Rail values are clues, not proof of a wiring fault. Handle invalid readings separately in any application.

## Verification

make test regenerates the table in memory, checks all 4096 ADC codes, replays the alarm sequence and exercises malformed input. The reference inverts the divider and beta equations independently for each in-range code. The test requires monotonic readings and maximum deviation below 0.15 °C.

The host run measured 0.0952 °C peak deviation across 3474 valid codes. This excludes ADC nonlinearity, thermistor tolerance, self-heating and wiring error. No physical board or sensor was tested.

## ADC acquisition experiment

The [ADC Acquisition Lab](acquisition/) models what happens before a code reaches the firmware. A previous channel at ground and a 1 nF pin capacitor can make the simulated −20 °C input read −17.2 °C at 16 acquisition cycles. Compare the result at 373 cycles with the same C monitor.

```sh
make test
python3 acquisition/sweep.py --cycles 16 --raw | ./replay
python3 acquisition/sweep.py --cycles 373 --raw | ./replay
```

The lab includes the circuit, a timing sweep and an optional ngspice cross-check. The firmware build has no new dependencies.

## Test the alarm with a jumper card

The [NTC Fault Card](fault-card/) includes a routed KiCad PCB, schematic and a software model for five resistance values plus open and short faults. To see hysteresis without a board, replay the card from the repository root.

```sh
make replay
python3 fault-card/card.py --raw ROOM HOLD HOT HOLD CLEAR | ./replay
python3 fault-card/verify_monitor.py
```

Both HOLD samples read 57.7 °C. The second retains the alarm set by HOT. The [jumper guide](fault-card/guide.svg) shows each position and its predicted range.


## What if power fails during calibration?

[Cal Safe](cal-safe/) simulates a two-slot EEPROM journal. Replay a 57.7 °C reading across six interrupted write boundaries. The lab keeps display correction separate from alarm logic.
