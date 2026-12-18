#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# Windows on ARM64 wheel, cross-compiled with zig
# -o DIR puts it elsewhere than dist/
exec "$(dirname "$0")/wheel.sh" aarch64-windows-gnu win32 \
    win_arm64 "$@"
