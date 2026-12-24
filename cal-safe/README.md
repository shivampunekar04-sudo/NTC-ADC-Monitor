# Cal Safe

What should a thermometer display if power fails halfway through saving a new offset? This C11 lab keeps the last committed value in a second EEPROM slot and simulates restarting after each byte write.

## Run locally

Use a C11 compiler, Make and diff on Linux or WSL. From the extracted Cal-Safe folder or the repository's cal-safe directory, run

```sh
make test
./demo
make sanitize
```

The optional sanitizer target uses GCC-compatible AddressSanitizer and UndefinedBehaviorSanitizer flags. Run `make integration` inside the repository to test against the parent monitor. For a standalone copy, use `make integration MONITOR=/path/to/NTC-ADC-Monitor` with the [monitor sources](https://github.com/shivampunekar04-sudo/NTC-ADC-Monitor). The core and demo run independently.

## Read the demo

The input stays at 57.7 °C. Slot 1 holds −0.7 °C and the new offset is +1.2 °C. Rows in [example.csv](example.csv) represent independent restarts from the same initial image. Integer temperatures are tenths of a degree.

| Completed writes | Slot selected | Display | Reason |
|---|---|---|---|
| 0 | 1 | 57.0 °C | Old value |
| 1–5 | 1 | 57.0 °C | Destination invalid |
| 6 | 0 | 58.9 °C | New marker present |

Try changing 12 to −15 in the program call in demo.c, then run `make demo && ./demo`. Predict the last row before running. Restore the original value before checking the reference CSV.

## Storage and recovery

Each five-byte slot stores a commit marker (0xA5), format (1), generation, biased offset (0–100 represents −5.0 to +5.0 °C), and XOR of the three payload bytes. [journal.c](journal.c) invalidates the other slot, writes four bytes in order and writes the marker last. A failed first save may leave no calibration. Check recover() before reading its output.

A valid pair must have consecutive generations modulo 256, so generation 0 follows 255. Ambiguous valid pairs block writes. A single valid slot wins. If neither is valid, plan() allows reinitialization. Do not assume that an unreadable device is empty.

Correction applies only to a valid display reading. The optional integration test shows why this distinction matters. ADC code 870 with a +3 °C offset displays 60.7 °C while the alarm still uses 57.7 °C and its prior state. A real instrument needs an explicit policy for which readings control alarms.

## Evidence and boundaries

- [Fault injection](test_fault.c) uses 258 starting conditions including erased storage, first reuse and rollover. Each tests six possible interrupted writes with 256 possible byte outcomes. All 396,288 cases check both recovery and a clean retry. This covers a selected offset sequence, not every possible pair of offsets.
- [Unit tests](test_unit.c) cover 1,024 sequential saves, 80 single-bit flips on a populated image, 121,301 display input pairs, malformed inputs and inconsistent generations.
- The simulator assumes serialized operations, completed bytes retained and only the in-progress byte affected by a power loss. It does not model page erasure, coupled corruption or device wear. XOR can miss coordinated changes. Never apply this write protocol directly to erase-before-write flash.
- No physical EEPROM or MCU was tested. Real hardware needs device-specific write completion checks, power-loss characterization and an endurance budget, particularly for the marker byte.
