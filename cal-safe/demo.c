#include "cal.h"
#include <stdio.h>
#include <string.h>

int main(void) {
    uint8_t seed[SIZE], image[SIZE];
    memset(seed, 255, SIZE);
    if (!program(seed, 4, STEPS, -1) || !program(seed, -7, STEPS, -1)) return 1;
    puts("writes,slot,generation,offset_deci_C,display_deci_C");
    for (int i=0; i<=STEPS; ++i) {
        memcpy(image, seed, SIZE);
        Calibration c;
        int display;
        if (!program(image, 12, i, -1) || !recover(image, &c) ||
            !corrected(577, c.offset, &display)) return 1;
        printf("%d,%u,%u,%d,%d\n", i, (unsigned)c.slot,
               (unsigned)c.generation, c.offset, display);
    }
    return 0;
}
