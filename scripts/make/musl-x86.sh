#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# Alpine and other musl Linux, x86-64 wheel, cross-compiled with zig
# -o DIR puts it elsewhere than dist/
exec "$(dirname "$0")/wheel.sh" x86_64-linux-musl linux \
    musllinux_1_2_x86_64 "$@"
