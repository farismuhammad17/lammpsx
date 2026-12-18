#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# macOS Intel (10.13 and later) wheel, cross-compiled with zig
# -o DIR puts it elsewhere than dist/
exec "$(dirname "$0")/wheel.sh" x86_64-macos.10.13 darwin \
    macosx_10_13_x86_64 "$@"
