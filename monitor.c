#include "monitor.h"
#include "table.inc"

Reading sample(uint16_t adc, bool previous_hot) {
    Reading r = {VALID, 0, previous_hot};
    unsigned lo = 0, hi = sizeof codes / sizeof codes[0] - 1;
    if (adc > 4095) r.status = BAD_CODE;
    else if (adc <= 4) r.status = SHORT_LIKE;
    else if (adc >= 4091) r.status = OPEN_LIKE;
    else if (adc < codes[hi] || adc > codes[lo]) r.status = RANGE;
    if (r.status != VALID) return r;

    /* The NTC is the lower leg. Codes decrease with temperature. */
    while (hi - lo > 1) {
        unsigned mid = (hi + lo) / 2;
        if (codes[mid] >= adc) lo = mid;
        else hi = mid;
    }
    int span = codes[lo] - codes[hi];
    int offset = codes[lo] - adc;
    r.deci_c = -200 + 20 * (int)lo + (20 * offset + span / 2) / span;
    if (r.deci_c >= 600) r.hot = true;
    if (r.deci_c <= 550) r.hot = false;
    return r;
}
