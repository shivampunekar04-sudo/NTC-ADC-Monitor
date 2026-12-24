#include "cal.h"

enum { COMMITTED = 0xa5, FORMAT = 1 };

static bool decode(const uint8_t *p, uint8_t slot, Calibration *out) {
    if (p[0] != COMMITTED || p[1] != FORMAT || p[3] > 100 ||
        (p[1] ^ p[2] ^ p[3]) != p[4]) return false;
    *out = (Calibration){slot, p[2], (int)p[3]-50};
    return true;
}

bool recover(const uint8_t image[SIZE], Calibration *out) {
    Calibration a, b;
    bool left = decode(image, 0, &a);
    bool right = decode(image+SLOT, 1, &b);
    if (!left && !right) return false;
    if (left && right) {
        /* Only adjacent generations can result from serialized updates. */
        uint8_t gap = (uint8_t)(b.generation-a.generation);
        if (gap != 1 && gap != 255) return false;
        *out = gap == 1 ? b : a;
    } else *out = left ? a : b;
    return true;
}

bool plan(const uint8_t image[SIZE], int offset, Write ops[STEPS]) {
    if (offset < -50 || offset > 50) return false;
    Calibration prev, temp;
    bool ok = recover(image, &prev);
    if (!ok && decode(image, 0, &temp)) return false; /* ambiguous pair */
    uint8_t base = ok && prev.slot == 0 ? SLOT : 0;
    uint8_t gen = ok ? (uint8_t)(prev.generation+1) : 0;
    uint8_t value = (uint8_t)(offset+50);
    Write sequence[STEPS] = {
        {base, 0}, {base+1, FORMAT}, {base+2, gen}, {base+3, value},
        {base+4, FORMAT ^ gen ^ value}, {base, COMMITTED}
    };
    for (int i=0; i<STEPS; ++i) ops[i] = sequence[i];
    return true;
}
