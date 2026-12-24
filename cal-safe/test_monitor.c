/* Optional integration with the adjacent NTC monitor. */
#include "monitor.h"
#include "cal.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    uint8_t m[SIZE];
    memset(m, 255, SIZE);
    Calibration c;
    assert(program(m, 30, STEPS, -1) && recover(m, &c));
    for (int state=0; state<2; ++state) {
        Reading r = sample(870, state);
        int display;
        assert(r.status == VALID && r.deci_c == 577);
        assert(corrected(r.deci_c, c.offset, &display));
        assert(display == 607 && r.hot == state);
    }
    assert(sample(0, false).status == SHORT_LIKE);
    assert(sample(4095, false).status == OPEN_LIKE);
    puts("ADC 870 displays 60.7 C with both prior alarm states preserved");
}
