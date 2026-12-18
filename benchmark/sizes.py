# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

"""
LAMMPS melt settings for a dump of a given size, for the Makefile.

    python3 sizes.py 5gb            # -var cells 72 -var frames 51 -var every 20
    python3 sizes.py 5gb --describe
"""

from __future__ import annotations

import argparse
import math
import re

UNITS = {"kb": 1e3, "mb": 1e6, "gb": 1e9, "tb": 1e12}

# The original dumps: name -> (cells, frames, every)
FIXED = {
    "10mb":  (10, 40, 100),
    "100mb": (20, 50, 50),
    "1gb":   (40, 62, 20),
}

TARGET_FRAMES = 50      # Frames a new size aims for; the box size makes up the rest
EVERY = 20              # Steps between frames for new sizes
MIN_CELLS = 2           # 32 atoms, the smallest box that still melts sensibly
ATOM_STEPS_PER_SECOND = 1e6  # LAMMPS on one core, roughly, for the time estimate

def parse_size(name: str) -> float:
    match = re.fullmatch(r"(\d+(?:\.\d+)?)(kb|mb|gb|tb)", name.lower())
    if not match:
        raise SystemExit(f"cannot read size {name!r}; use a number and kb, mb, gb or tb, e.g. 5gb")

    return float(match.group(1)) * UNITS[match.group(2)]

def bytes_per_row(atoms: int) -> float:
    "Fitted to the original dumps; about a byte more per digit of the ids"
    return 60.0 + 0.9 * len(str(atoms))

def settings(name: str) -> tuple[int, int, int]:
    "(cells, frames, every): a box sized for about TARGET_FRAMES frames"
    if name in FIXED:
        return FIXED[name]

    size = parse_size(name)
    atoms = size / (bytes_per_row(int(size / 64 / TARGET_FRAMES)) * TARGET_FRAMES)
    cells = max(MIN_CELLS, round((atoms / 4) ** (1 / 3)))

    atoms = 4 * cells ** 3
    frames = max(2, round(size / (bytes_per_row(atoms) * atoms)))

    return cells, frames, EVERY

def describe(name: str) -> str:
    cells, frames, every = settings(name)
    atoms = 4 * cells ** 3
    size = bytes_per_row(atoms) * atoms * frames
    seconds = atoms * (frames - 1) * every / ATOM_STEPS_PER_SECOND

    size_text = f"{size / 1e3:,.0f} KB" if size < 1e6 else f"{size / 1e6:,.0f} MB"
    time_text = f"{math.ceil(seconds)} s" if seconds < 60 else f"{math.ceil(seconds / 60)} min"

    return f"melt_{name}: {atoms:,} atoms ({cells}^3 fcc cells), {frames} frames every {every} " \
           f"steps, about {size_text}, about {time_text} of LAMMPS on one core"

def main() -> None:
    parser = argparse.ArgumentParser(description="LAMMPS melt settings for a dump size")
    parser.add_argument("size", help="e.g. 1mb, 250mb, 5gb")
    parser.add_argument("--describe", action="store_true", help="print a sentence instead")
    args = parser.parse_args()

    if args.describe:
        print(describe(args.size))
        return

    cells, frames, every = settings(args.size)
    print(f"-var cells {cells} -var frames {frames} -var every {every}")

if __name__ == "__main__":
    main()
