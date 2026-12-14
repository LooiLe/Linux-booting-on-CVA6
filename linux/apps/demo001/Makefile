CC ?= cc
OUT ?= ../../../build/demo-001b
CFLAGS ?= -O2
WARN := -std=c11 -Wall -Wextra -Wpedantic -Werror
SOURCES := main.c ipc.c service.c prime.c

.PHONY: all test
all:
	mkdir -p "$(OUT)"
	$(CC) $(CPPFLAGS) $(CFLAGS) $(WARN) -pthread $(SOURCES) $(LDFLAGS) $(LDLIBS) -o "$(OUT)/demo001"

test: all
	$(CC) $(CPPFLAGS) $(CFLAGS) $(WARN) -pthread test.c ipc.c service.c prime.c $(LDFLAGS) $(LDLIBS) -o "$(OUT)/host-test"
	timeout 15s "$(OUT)/host-test"
	timeout 15s "$(OUT)/demo001" --demo
