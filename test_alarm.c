/* Check both histories at every input, including values outside the ADC range. */
#include "monitor.h"
#include <assert.h>
#include <stdio.h>

int main(void) {
    unsigned long count = 0;
    bool saw_set = false, saw_clear = false, saw_hold = false;
    for (unsigned long n = 0; n <= UINT16_MAX; ++n) {
        Status expected = n > 4095 ? BAD_CODE : n <= 4 ? SHORT_LIKE :
                          n >= 4091 ? OPEN_LIKE :
                          n < 267 || n > 3740 ? RANGE : VALID;
        Reading cold = sample((uint16_t)n, false);
        Reading hot = sample((uint16_t)n, true);
        count += 2;
        assert(cold.status == expected && hot.status == expected);
        if (expected != VALID) {
            assert(!cold.hot && hot.hot);
            continue;
        }
        assert(cold.deci_c == hot.deci_c);
        assert(cold.hot == (cold.deci_c >= 600));
        assert(hot.hot == (hot.deci_c > 550));
        saw_set |= cold.hot;
        saw_clear |= !hot.hot;
        saw_hold |= cold.hot != hot.hot;
    }
    assert(saw_set && saw_clear && saw_hold);
    printf("%lu input/history pairs passed\n", count);
    return 0;
}
