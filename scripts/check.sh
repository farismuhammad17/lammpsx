#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# What a change must pass before it is pushed: the tests and the fuzzers, with gcc and with
# clang, which build the SIMD code differently. Stops at the first failure. Uses .venv's
# Python when there is one.
#
#     scripts/check.sh          # tests and fuzzers, both compilers
#     scripts/check.sh -q       # tests only, both compilers

set -euo pipefail
cd "$(dirname "$0")/.."

fuzz=1
while getopts "qh" opt; do
    case $opt in
        q) fuzz=0 ;;
        h) sed -n '5,11p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) exit 1 ;;
    esac
done

python=python3
[ -x .venv/bin/python ] && python=.venv/bin/python

for cc in gcc clang; do
    echo "== tests, $cc"
    make -B CC="$cc" PYTHON="$python" test
    if [ "$fuzz" = 1 ]; then
        echo "== fuzz, $cc"
        make -B CC="$cc" fuzz
    fi
done

# Leave the default build behind
make -B > /dev/null
echo "all passed"
