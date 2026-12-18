# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

"""
Kinetic temperature of every frame from the dumped velocities, next to the temperature
LAMMPS logged while it ran. In LJ units T = sum(v^2) / (3N - 3); the two agree to the 6
digits the dump stores velocities with.

    python3 examples/temperature.py [10mb | 50mb | 100mb | 500mb | 1gb]
"""

import sys
from pathlib import Path

import numpy as np

import trajet

SIZE = sys.argv[1] if len(sys.argv) > 1 else "10mb"
DUMP = Path(__file__).resolve().parent.parent / "benchmark" / "data" / f"melt_{SIZE}.lammpstrj"
LOG = DUMP.with_suffix(".log")

if not DUMP.exists():
    sys.exit(f"{DUMP} not found; run `make {SIZE}` in benchmark/ first")

def thermo_temperatures(log: Path) -> dict[int, float]:
    "Temp by Step from the thermo table of a LAMMPS log"
    temps = {}
    columns = None
    for line in log.read_text().splitlines():
        words = line.split()
        if words[:1] == ["Step"]:
            columns = words
        elif columns and words[:1] == ["Loop"]:
            columns = None
        elif columns and len(words) == len(columns):
            temps[int(words[columns.index("Step")])] = float(words[columns.index("Temp")])

    return temps

u = trajet.Universe(DUMP)
logged = thermo_temperatures(LOG)
dof = 3 * u.atoms.n_atoms - 3

print(f"{'step':>6}  {'trajet':>10}  {'LAMMPS log':>10}")
for ts in u.trajectory:
    temperature = np.sum(ts.velocities ** 2) / dof
    step = ts.data['step']
    print(f"{step:6d}  {temperature:10.5f}  {logged.get(step, float('nan')):10.5f}")
