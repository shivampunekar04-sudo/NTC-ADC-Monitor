#ifndef CAL_H
#define CAL_H
#include <stdbool.h>
#include <stdint.h>

enum { SLOT = 5, SIZE = SLOT*2, STEPS = 6 };
typedef struct { uint8_t address, value; } Write;
typedef struct { uint8_t slot, generation; int offset; } Calibration;

/* Offset units are tenths of a degree Celsius. A failed read leaves out alone. */
bool recover(const uint8_t image[SIZE], Calibration *out);
bool plan(const uint8_t image[SIZE], int offset, Write ops[STEPS]);

/* Display correction only. Do not feed an invalid sensor value to this API. */
bool corrected(int raw, int offset, int *display);
/* Simulated EEPROM. Finish n ordered writes, then optionally tear the next. */
bool program(uint8_t image[SIZE], int offset, int n, int torn);
#endif
