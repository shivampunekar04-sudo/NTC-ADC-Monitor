#ifndef MONITOR_H
#define MONITOR_H
#include <stdint.h>
#include <stdbool.h>
typedef enum { VALID, SHORT_LIKE, OPEN_LIKE, RANGE, BAD_CODE } Status;
typedef struct {
    Status status;
    int16_t deci_c; /* valid only for VALID samples */
    bool hot;
} Reading;
Reading sample(uint16_t adc, bool previous_hot);
#endif
