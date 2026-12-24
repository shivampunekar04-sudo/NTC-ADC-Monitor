#include "cal.h"
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include <limits.h>

int main(void) {
    uint8_t image[SIZE];
    memset(image, 255, SIZE);
    Calibration c;
    assert(!recover(image, &c));
    assert(!program(image, 51, 6, -1));
    assert(!program(image, -51, 6, -1));
    assert(!program(image, 0, 6, 0));
    assert(!program(image, 0, 2, 256));
    assert(!program(image, 0, -1, -1));
    for (int i=0; i<1024; ++i) {
        int value = i%101-50;
        assert(program(image, value, 6, -1));
        assert(recover(image, &c));
        assert(c.slot == i%2 && c.generation == i%256 && c.offset == value);
    }
    for (int bit=0; bit<80; ++bit) {
        image[bit/8] ^= 1u << (bit%8);
        assert(recover(image, &c));
        assert(c.generation == (bit<40 ? 255 : 254));
        image[bit/8] ^= 1u << (bit%8);
    }
    /* Two individually valid slots but an impossible age difference. */
    image[2] ^= 8;
    image[4] ^= 8;
    assert(!recover(image, &c) && !program(image, 0, 6, -1));
    int out = 99;
    assert(!corrected(INT_MAX, 0, &out) && out == 99);
    assert(!corrected(10, INT_MIN, &out) && out == 99);
    for (int raw=-200; raw<=1000; ++raw)
        for (int offset=-50; offset<=50; ++offset)
            assert(corrected(raw, offset, &out) && out == raw+offset);
    puts("1024 saves, 80 bit flips and 121301 display pairs passed");
}
