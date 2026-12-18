# From ADC codes to sensor uncertainty

Run from the project root using the same compiler, Make and Python as the main demo.

```sh
make test
cc -std=c11 -Wall -Wextra -Werror -pedantic monitor.c test_alarm.c -o alarm
./alarm
python3 -m unittest -v test_tolerance
python3 tolerance.py > corners.csv
python3 substitution.py
```

The C test checks 65,536 input values with both prior alarm states. Only 4096 are physical 12-bit ADC codes. Values above 4095 exercise the software boundary. Leave assertions enabled.

## Component variation

The original interpolation test assumes ideal components. The corner sweep varies the pull-up resistance, NTC resistance at 25 °C and beta independently by ±1%. It runs the actual compiled C converter at eight combinations per temperature. This is an illustrative tolerance budget. Substitute values from your own parts before making design decisions.

| Input | Minimum valid reading | Maximum valid reading | Rejected cases |
|---|---:|---:|---:|
| −20 °C | −20.0 °C | −19.3 °C | 4/8 |
| 25 °C | 24.5 °C | 25.5 °C | 0/8 |
| 60 °C | 59.0 °C | 61.0 °C | 0/8 |
| 100 °C | 98.4 °C | 99.7 °C | 4/8 |

Near the endpoints some codes fall outside the table. The bounds exclude those readings, so check the rejection count. At 60 °C the component spread alone can move a reading across the alarm threshold. This model excludes ADC nonlinearity, resistor drift and self-heating.

## Resistor substitution exercise

The substitution script selects fixed E24 resistors to emulate the lower leg of the 10 kΩ divider. It feeds the resulting codes into one continuous replay. The equivalent temperature is computed from the nominal beta equation. No physical sensor measurements are included.

Try the sequence 10 kΩ, 2.7 kΩ, 2 kΩ, 2.7 kΩ, 3.6 kΩ. The expected alarm history is 0, 0, 1, 1, 0. The two 2.7 kΩ samples both yield ADC code 871. The first approaches from below the set threshold and the second follows a hot sample. That difference is the purpose of hysteresis.
