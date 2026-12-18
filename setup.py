# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

"""
Compiles src/trajet.c into trajet/ for pip. Loaded with ctypes, so one wheel per platform
serves every Python 3.

    CC                  default cc, or clang on Windows (MSVC can't build it)
    CFLAGS, LDFLAGS     added after trajet's own
    TRAJET_NATIVE=1     -march=native; never for wheels you hand out
    ARCHFLAGS           macOS architectures, such as "-arch arm64 -arch x86_64"

To cross-compile (scripts/make does, with zig as CC):
    TRAJET_PLATFORM    the target's sys.platform: linux, darwin or win32
    TRAJET_WHEEL_TAG   the target's wheel platform tag, such as win_arm64
"""

from __future__ import annotations

import os
import shlex
import subprocess
import sys
from pathlib import Path

from setuptools import Distribution, setup
from setuptools.command.bdist_wheel import bdist_wheel
from setuptools.command.build_py import build_py

ROOT = Path(__file__).parent
SOURCES = ["src/trajet.c"]
HEADERS = ["src/trajet.h", "src/parse.h", "src/platform.h", "src/pow5.h", "src/scan.h"]
LIBRARY_NAMES = {'darwin': "_trajet.dylib", 'win32': "_trajet.dll", 'cygwin': "_trajet.dll"}
PLATFORM = os.environ.get("TRAJET_PLATFORM") or sys.platform
LIBRARY = LIBRARY_NAMES.get(PLATFORM, "_trajet.so")

def compile_command(output: Path) -> list[str]:
    windows = PLATFORM == "win32"
    command = shlex.split(os.environ.get("CC", "clang" if windows else "cc"))
    command += ["-O3", "-std=c11", "-Wall", "-Wextra", "-ffp-contract=off"]

    if windows:
        command += ["-shared"]
    elif PLATFORM == "darwin":
        command += ["-fPIC", "-fvisibility=hidden", "-pthread", "-dynamiclib"]
        command += shlex.split(os.environ.get("ARCHFLAGS", ""))
    else:
        command += ["-fPIC", "-fvisibility=hidden", "-pthread", "-shared"]

    if os.environ.get("TRAJET_NATIVE") == "1":
        command += ["-march=native"]
    command += shlex.split(os.environ.get("CFLAGS", ""))
    command += ["-o", str(output)] + [str(ROOT / source) for source in SOURCES]
    command += shlex.split(os.environ.get("LDFLAGS", ""))
    return command

class BuildCore(build_py):
    def run(self) -> None:
        super().run()

        # Editable install: trajet imports from the source folder
        folder = ROOT / "trajet" if self.editable_mode else Path(self.build_lib) / "trajet"
        folder.mkdir(parents=True, exist_ok=True)
        output = folder / LIBRARY

        command = compile_command(output)
        print(" ".join(command))
        subprocess.run(command, check=True)

        # The linker's import library and debug file; ctypes needs neither
        for extra in (output.with_suffix(".lib"), output.with_suffix(".exp"),
                      output.with_suffix(".pdb"), folder / "trajet.lib"):
            extra.unlink(missing_ok=True)

    def get_outputs(self, include_bytecode: bool = True) -> list[str]:
        library = Path(self.build_lib) / "trajet" / LIBRARY
        return super().get_outputs(include_bytecode) + [str(library)]

class PlatformWheel(bdist_wheel):
    "py3-none-<platform>: a compiled library, but no Python extension"
    def finalize_options(self) -> None:
        super().finalize_options()
        self.root_is_pure = False

    def get_tag(self) -> tuple[str, str, str]:
        return ("py3", "none", os.environ.get("TRAJET_WHEEL_TAG") or super().get_tag()[2])

class BinaryDistribution(Distribution):
    def has_ext_modules(self) -> bool:
        return True

setup(
    cmdclass={'build_py': BuildCore, 'bdist_wheel': PlatformWheel},
    distclass=BinaryDistribution,
)
