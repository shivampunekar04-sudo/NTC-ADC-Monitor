#include "cal.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static unsigned long trials, adopted;

static void sweep(const uint8_t seed[SIZE], int gen, int old, int next) {
    for (int cut=0; cut<6; ++cut) {
        for (int byte=0; byte<256; ++byte) {
            uint8_t m[SIZE];
            memcpy(m, seed, SIZE);
            assert(program(m, next, cut, byte));
            Calibration c;
            bool valid = recover(m, &c);
            bool committed = cut==5 && byte==0xa5;
            if (committed) {
                assert(valid && c.generation==(gen+1)%256 && c.offset==next);
                ++adopted;
            } else if (gen < 0) {
                assert(!valid);
            } else {
                assert(valid && c.generation==gen%256 && c.offset==old);
            }
            /* A clean retry after every torn write must succeed. */
            assert(program(m, next, 6, -1));
            assert(recover(m, &c) && c.offset==next);
            assert(c.generation==(gen+1+committed)%256);
            ++trials;
        }
    }
}

int main(void) {
    uint8_t seed[SIZE];
    memset(seed, 255, SIZE);
    sweep(seed, -1, 0, -50);
    for (int i=0; i<=256; ++i) {
        int old = i%101-50;
        assert(program(seed, old, 6, -1));
        sweep(seed, i, old, 50-i%101);
    }
    assert(trials == 396288 && adopted == 258);
    printf("%lu interruptions and retries passed, %lu committed before retry\n",
           trials, adopted);
}
