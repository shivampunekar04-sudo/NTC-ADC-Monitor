#include "cal.h"

bool program(uint8_t image[SIZE], int offset, int n, int torn) {
    Write ops[STEPS];
    if (n < 0 || n > STEPS || torn < -1 || torn > 255 ||
        (n == STEPS && torn != -1) || !plan(image, offset, ops)) return false;
    for (int i=0; i<n; ++i) image[ops[i].address] = ops[i].value;
    if (torn >= 0) image[ops[n].address] = (uint8_t)torn;
    return true;
}
