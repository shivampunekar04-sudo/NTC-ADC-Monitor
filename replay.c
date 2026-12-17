#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include "monitor.h"

int main(void) {
    const char *names[] = {"OK","SHORT_LIKE","OPEN_LIKE","RANGE","BAD_CODE"};
    bool hot = false;
    char line[80];
    puts("adc,status,deci_c,hot");
    while (fgets(line, sizeof line, stdin)) {
        char *end;
        long value = strtol(line, &end, 10);
        if (line == end || value < 0 || value > 65535 ||
            (!strchr(line, '\n') && !feof(stdin))) return 2;
        while (isspace((unsigned char)*end)) ++end;
        if (*end) return 2;
        Reading r = sample((uint16_t)value, hot);
        hot = r.hot;
        printf("%ld,%s,", value, names[r.status]);
        if (r.status == VALID) printf("%d", r.deci_c);
        printf(",%d\n", hot);
    }
    return ferror(stdin) ? 1 : 0;
}
