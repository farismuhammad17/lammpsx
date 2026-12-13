CC      ?= gcc
CFLAGS  ?= -O3 -Wall -Wextra -std=c11 -fPIC -fvisibility=hidden
# A fused multiply-add would round differently from LAMMPS
override CFLAGS += -ffp-contract=off
ifeq ($(NATIVE),1)
	override CFLAGS += -march=native
endif

PYTHON       ?= python3
PROFILE_SIZE ?= 1gb
PROFILE_LIB  ?= lammpsx-1
PROFILE_DUMP := benchmark/data/melt_$(PROFILE_SIZE).lammpstrj
PROFILE_DIR  := benchmark/profile
PROFILE_OUT  := /tmp/lammpsx_profile.npy

UNAME   := $(shell uname)

ifeq ($(UNAME),Darwin)
	LIB     := lammpsx/_lammpsx.dylib
	LDFLAGS := -dynamiclib
else ifneq ($(filter MINGW% MSYS% CYGWIN%,$(UNAME)),)
	LIB     := lammpsx/_lammpsx.dll
	LDFLAGS := -shared
else
	LIB     := lammpsx/_lammpsx.so
	LDFLAGS := -shared
endif

all: $(LIB)

$(LIB): src/lammpsx.c src/lammpsx.h src/parse.h src/platform.h src/pow5.h src/scan.h
	$(CC) $(CFLAGS) $(LDFLAGS) -o $@ src/lammpsx.c

# This CPU only; make -B goes back to portable
native:
	$(MAKE) -B NATIVE=1 $(LIB)

# Needs pip install build
dist:
	$(PYTHON) -m build

fuzz: tests/fuzz_parse tests/fuzz_scan
	tests/fuzz_scan 2000000
	tests/fuzz_parse 10000000 $(wildcard benchmark/data/*.lammpstrj)

tests/fuzz_parse: tests/fuzz_parse.c src/parse.h src/pow5.h
	$(CC) $(CFLAGS) -D_GNU_SOURCE -o $@ tests/fuzz_parse.c -lm

tests/fuzz_scan: tests/fuzz_scan.c src/scan.h
	$(CC) $(CFLAGS) -o $@ tests/fuzz_scan.c

test: $(LIB)
	$(PYTHON) tests/run_tests.py

benchmark: $(LIB)
	$(PYTHON) benchmark/benchmark.py

profile:
	@mkdir -p $(PROFILE_DIR)
	$(CC) $(CFLAGS) -g -fno-inline -fno-omit-frame-pointer $(LDFLAGS) -o $(LIB) src/lammpsx.c
	perf record -g -o $(PROFILE_DIR)/perf.data -- \
		$(PYTHON) benchmark/benchmark.py --worker $(PROFILE_LIB) $(PROFILE_DUMP) $(PROFILE_OUT)
	perf report -i $(PROFILE_DIR)/perf.data --no-children -g none --stdio --percent-limit 0.5 \
		> $(PROFILE_DIR)/profile.txt
	rm -f $(PROFILE_OUT)
	$(MAKE) -B $(LIB)
	@echo "wrote $(PROFILE_DIR)/profile.txt"

clean:
	rm -f lammpsx/_lammpsx.so lammpsx/_lammpsx.dylib lammpsx/_lammpsx.dll
	rm -f tests/fuzz_parse tests/fuzz_scan
	rm -rf build dist *.egg-info

.PHONY: all native dist test fuzz benchmark clean profile
