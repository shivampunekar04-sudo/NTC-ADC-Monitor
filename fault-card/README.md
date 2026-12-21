# NTC Fault Card

A jumper-selectable PCB for testing a thermistor input without heating a sensor. Five fixed resistors emulate temperatures. A sixth jumper position shorts the input to its return, and removing the jumper emulates a broken sensor wire.

**The same ADC code can give two different alarm outputs.** Select HOLD after ROOM and the alarm stays off. Select HOLD after HOT and it stays on. The host C test reproduces this sequence without hardware.

![PCB layout and predicted ADC readings for the seven states](guide.svg)

## Run without a board

From the folder containing `card.py`, use Python 3.9 or later. No third-party Python packages are required.

```sh
python3 card.py
python3 card.py --raw ROOM HOLD HOT HOLD CLEAR
python3 -m unittest -v
```

The first command reproduces [expected.csv](expected.csv). The second prints 2048, 871, 625, 871 and 1016 on separate lines. The numbers are simulated 12-bit ADC samples.

### Check against the real monitor code

Install a C11 compiler called `cc`. Inside the [NTC ADC Monitor](https://github.com/shivampunekar04-sudo/NTC-ADC-Monitor) repository, run `python3 verify_monitor.py` from the fault-card folder. For the standalone download, pass the path to a clone containing monitor.c, monitor.h, table.inc and replay.c.

```sh
git clone https://github.com/shivampunekar04-sudo/NTC-ADC-Monitor.git
python3 verify_monitor.py ./NTC-ADC-Monitor
```

The script builds a temporary host executable and checks the firmware response for each code in every expected interval from both possible initial alarm states. It then replays the following sequence.

| Position | ADC | Reported °C or fault | Alarm |
| --- | ---: | ---: | --- |
| ROOM | 2048 | 25.0 | Off |
| HOLD | 871 | 57.7 | Off |
| HOT | 625 | 69.3 | On |
| HOLD | 871 | 57.7 | On |
| OPEN | 4095 | OPEN_LIKE | On |
| SHORT | 0 | SHORT_LIKE | On |
| CLEAR | 1016 | 52.3 | Off |

The monitor sets the alarm at 60 °C and clears it at 55 °C. Input faults preserve its previous state. In a physical jumper change, a momentary open could also appear between two valid readings.

## PCB and assembly

Open [card.kicad_sch](card.kicad_sch) and [card.kicad_pcb](card.kicad_pcb) in KiCad 10. The 35 × 26 mm board uses 0.40 mm front copper tracks and no vias. The guide is a recolored front-layer plot with simulated acceptance limits.

| Reference | Part | J2 pins |
| --- | --- | --- |
| J1 | 1 × 2 vertical 2.54 mm header, pin 1 ADC, pin 2 GND | — |
| J2 | 2 × 6 vertical 2.54 mm header, one removable shunt | — |
| R1 | 33 kΩ, 1%, 0805 | 1–2 |
| R2 | 10 kΩ, 1%, 0805 | 3–4 |
| R3 | 3.3 kΩ, 1%, 0805 | 5–6 |
| R4 | 2.7 kΩ, 1%, 0805 | 7–8 |
| R5 | 1.8 kΩ, 1%, 0805 | 9–10 |
| Copper link | Direct return, no resistor | 11–12 |

**J1 is a passive sensor replacement. Never put it across a supply or a driven output.** The intended host has a 10 kΩ pull-up from the ADC reference to a high-impedance ADC input. Disconnect the NTC before substituting the card. Bridge only one horizontal pair. Two links can put resistors in parallel.

Before connecting to a host, check the disconnected card with an ohmmeter across J1. Expect an open with no jumper, the marked resistance for each resistor row and approximately the lead resistance for SHORT. These are proposed checks. The board has not been fabricated or measured.

## How the limits were calculated

The model rounds 4095 × Rselected / (Rpull + Rselected) to the nearest count. It evaluates the four extreme combinations of independent ±1% resistors, adds ±2 counts for ADC error and clips to 0–4095. Since the divider ratio increases with the selected resistance and decreases with pull-up resistance, these corners bound the ideal static divider.

The equivalent temperature uses the 10 kΩ, B3950 equation. The C monitor interpolates a lookup table and reports tenths of a degree, so small differences are expected. Wiring resistance, contact bounce, ADC settling, leakage and thermal drift are outside this DC model.

## Recheck the design

Install KiCad 10 with its standard symbol and footprint libraries, initialize the default library tables and put kicad-cli on PATH. Run `python3 verify_cad.py`. It runs ERC, DRC and schematic parity checks, then exports XML and compares the physical pin assignments and resistor values to the model. A missing library table can trigger library warnings even when a board opens.

Verified with KiCad 10.0.8 and Python 3.12. All six unit tests passed. The C monitor passed 358 code/state cases and the seven-step replay. KiCad reported zero ERC or DRC violations, unconnected pads or parity issues. The netlist matched seven nets, 24 pins and five resistor values. The project uses standard KiCad library symbols and footprints.
