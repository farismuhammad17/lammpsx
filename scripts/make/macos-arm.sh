#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# macOS Apple silicon (11 and later) wheel, cross-compiled with zig
# -o DIR puts it elsewhere than dist/
exec "$(dirname "$0")/wheel.sh" aarch64-macos.11.0 darwin \
    macosx_11_0_arm64 "$@"
