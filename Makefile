CFLAGS = -std=c11 -Wall -Wextra -Werror -pedantic -O2
replay: replay.c monitor.c monitor.h table.inc
	$(CC) $(CFLAGS) monitor.c replay.c -o replay
.PHONY: test clean
test: replay
	python3 verify.py
clean:
	rm -f replay
