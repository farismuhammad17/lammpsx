#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# Every wheel CI makes, cross-compiled with zig; -o DIR puts them elsewhere than dist/
set -euo pipefail
dir=$(dirname "$0")
for target in linux-x86 linux-arm musl-x86 musl-arm win-x86 win-arm macos-x86 macos-arm; do
    "$dir/$target.sh" "$@"
done
