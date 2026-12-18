# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

"""
Open a dump, look at the atoms, walk through the frames. Swap trajet.Universe for
mda.Universe and the same lines run in MDAnalysis.

    python3 examples/quickstart.py [10mb | 50mb | 100mb | 500mb | 1gb]
"""

import sys
from pathlib import Path

import trajet

SIZE = sys.argv[1] if len(sys.argv) > 1 else "10mb"
DUMP = Path(__file__).resolve().parent.parent / "benchmark" / "data" / f"melt_{SIZE}.lammpstrj"

if not DUMP.exists():
    sys.exit(f"{DUMP} not found; run `make {SIZE}` in benchmark/ first")

u = trajet.Universe(DUMP)
print(u)
print(u.trajectory)

# Atoms come from the first frame, sorted by id
print(f"{u.atoms.n_atoms} atoms, ids {u.atoms.ids[0]}..{u.atoms.ids[-1]}")
print(f"types: {sorted(set(u.atoms.types))}")

first_ten = u.atoms[:10]
type_1 = u.atoms[u.atoms.types == "1"]
print(f"{type_1.n_atoms} atoms of type 1")

# Groups follow the current frame
for ts in u.trajectory[::10]:
    lx, ly, lz = ts.dimensions[:3]
    centre = first_ten.positions.mean(axis=0)
    print(f"frame {ts.frame:3d}  step {ts.data['step']:6d}  box {lx:.3f} x {ly:.3f} x {lz:.3f}  "
          f"first ten centred at {centre.round(3)}")

ts = u.trajectory[-1]
print(f"last frame: {ts}, has velocities: {ts.has_velocities}")
print(u.atoms[:3].positions)
