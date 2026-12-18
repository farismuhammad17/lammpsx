#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# Cross-compiles one wheel with zig, from any OS; the scripts beside it name the target.
# Needs ziglang and build: pip install -e ".[dev]"
#
#     scripts/make/wheel.sh ZIG_TARGET PLATFORM WHEEL_TAG [-o DIR]
#     scripts/make/win-arm.sh                       # the same, for one target, into dist/
#     scripts/make/win-arm.sh -o dist/zig           # into another folder
#
# PLATFORM is the target's sys.platform (linux, darwin or win32). Wheels are untested until
# installed on their own OS; CI's wheels are still the ones that get released.

set -euo pipefail

usage() {
    sed -n '5,13p' "$0" | sed 's/^# \{0,1\}//'
    exit "${1:-0}"
}

[ "${1:-}" = "-h" ] && usage
[ $# -ge 3 ] || usage 1
target=$1
platform=$2
tag=$3
shift 3

root=$(cd "$(dirname "$0")/../.." && pwd)
out=$root/dist

while getopts "o:h" opt; do
    case $opt in
        o) out=$(mkdir -p "$OPTARG" && cd "$OPTARG" && pwd) ;;
        h) usage ;;
        *) usage 1 ;;
    esac
done

fail() {
    echo "$1" >&2
    exit 1
}

python=""
for candidate in "$root/.venv/bin/python" "$root/.venv/Scripts/python.exe" python3 python; do
    if command -v "$candidate" > /dev/null; then
        python=$candidate
        break
    fi
done
[ -n "$python" ] || fail "no Python found"
"$python" -c "import ziglang, build" 2> /dev/null ||
    fail "needs ziglang and build in $python: pip install -e \".[dev]\""

# The path the build's own Python can run, on Windows too
python=$("$python" -c "import sys; print(sys.executable)")

# A build folder left by another target would be packed into this wheel
rm -rf -- "${root:?}/build"

echo "== $tag ($target)"
cd "$root"
CC="'$python' -m ziglang cc -target $target" \
TRAJET_PLATFORM=$platform \
TRAJET_WHEEL_TAG=$tag \
    "$python" -m build --wheel --outdir "$out"

rm -rf -- "${root:?}/build"
