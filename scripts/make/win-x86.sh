#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# Windows x64 wheel, cross-compiled with zig
# -o DIR puts it elsewhere than dist/
exec "$(dirname "$0")/wheel.sh" x86_64-windows-gnu win32 \
    win_amd64 "$@"
