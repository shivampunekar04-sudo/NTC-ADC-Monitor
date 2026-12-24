CFLAGS = -std=c11 -O2 -Wall -Wextra -pedantic -Werror
CORE = journal.c display.c sim.c
.PHONY: test clean sanitize
demo test_fault test_unit: %: %.c $(CORE) cal.h
	$(CC) $(CFLAGS) $(CORE) $< -o $@
test: demo test_unit test_fault
	./test_unit
	./test_fault
	./demo > actual.csv
	diff -u example.csv actual.csv
sanitize:
	$(MAKE) clean
	$(MAKE) CFLAGS="$(CFLAGS) -fsanitize=address,undefined -fno-sanitize-recover=all -no-pie" test
clean:
	rm -f test_monitor demo test_unit test_fault actual.csv

MONITOR ?= ..
.PHONY: integration
integration:
	$(CC) $(CFLAGS) -I$(MONITOR) $(CORE) test_monitor.c $(MONITOR)/monitor.c -o test_monitor
	./test_monitor
