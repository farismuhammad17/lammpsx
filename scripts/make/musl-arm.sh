#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# Alpine and other musl Linux, ARM64 wheel, cross-compiled with zig
# -o DIR puts it elsewhere than dist/
exec "$(dirname "$0")/wheel.sh" aarch64-linux-musl linux \
    musllinux_1_2_aarch64 "$@"
