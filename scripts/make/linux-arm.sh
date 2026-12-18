#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# Linux ARM64 (glibc 2.17 and later) wheel, cross-compiled with zig
# -o DIR puts it elsewhere than dist/
exec "$(dirname "$0")/wheel.sh" aarch64-linux-gnu.2.17 linux \
    manylinux2014_aarch64.manylinux_2_17_aarch64 "$@"
