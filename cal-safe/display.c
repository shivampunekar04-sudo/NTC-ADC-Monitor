#include "cal.h"

bool corrected(int raw, int offset, int *display) {
    if (raw < -200 || raw > 1000 || offset < -50 || offset > 50)
        return false;
    *display = raw + offset;
    return true;
}
