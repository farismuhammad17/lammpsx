"""
Compiles src/lammpsx.c into lammpsx/ for pip. Loaded with ctypes, so one wheel per platform
serves every Python 3.

    CC                  default cc, or clang on Windows (MSVC can't build it)
    CFLAGS, LDFLAGS     added after lammpsx's own
    LAMMPSX_NATIVE=1    -march=native; never for wheels you hand out
    ARCHFLAGS           macOS architectures, such as "-arch arm64 -arch x86_64"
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
SOURCES = ["src/lammpsx.c"]
HEADERS = ["src/lammpsx.h", "src/parse.h", "src/platform.h", "src/pow5.h", "src/scan.h"]
LIBRARY_NAMES = {'darwin': "_lammpsx.dylib", 'win32': "_lammpsx.dll", 'cygwin': "_lammpsx.dll"}

def compile_command(output: Path) -> list[str]:
    windows = sys.platform == "win32"
    command = shlex.split(os.environ.get("CC", "clang" if windows else "cc"))
    command += ["-O3", "-std=c11", "-Wall", "-Wextra", "-ffp-contract=off"]

    if windows:
        command += ["-shared"]
    elif sys.platform == "darwin":
        command += ["-fPIC", "-fvisibility=hidden", "-dynamiclib"]
        command += shlex.split(os.environ.get("ARCHFLAGS", ""))
    else:
        command += ["-fPIC", "-fvisibility=hidden", "-shared"]

    if os.environ.get("LAMMPSX_NATIVE") == "1":
        command += ["-march=native"]
    command += shlex.split(os.environ.get("CFLAGS", ""))
    command += ["-o", str(output)] + [str(ROOT / source) for source in SOURCES]
    command += shlex.split(os.environ.get("LDFLAGS", ""))
    return command

class BuildCore(build_py):
    def run(self) -> None:
        super().run()

        # Editable install: lammpsx imports from the source folder
        folder = ROOT / "lammpsx" if self.editable_mode else Path(self.build_lib) / "lammpsx"
        folder.mkdir(parents=True, exist_ok=True)
        output = folder / LIBRARY_NAMES.get(sys.platform, "_lammpsx.so")

        command = compile_command(output)
        print(" ".join(command))
        subprocess.run(command, check=True)

    def get_outputs(self, include_bytecode: bool = True) -> list[str]:
        library = Path(self.build_lib) / "lammpsx" / LIBRARY_NAMES.get(sys.platform,
                                                                       "_lammpsx.so")
        return super().get_outputs(include_bytecode) + [str(library)]

class PlatformWheel(bdist_wheel):
    "py3-none-<platform>: a compiled library, but no Python extension"
    def finalize_options(self) -> None:
        super().finalize_options()
        self.root_is_pure = False

    def get_tag(self) -> tuple[str, str, str]:
        return ("py3", "none", super().get_tag()[2])

class BinaryDistribution(Distribution):
    def has_ext_modules(self) -> bool:
        return True

setup(
    cmdclass={'build_py': BuildCore, 'bdist_wheel': PlatformWheel},
    distclass=BinaryDistribution,
)
