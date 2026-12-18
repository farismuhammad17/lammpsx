# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

"""
Radial distribution function g(r) of the LJ liquid over a few frames; the first peak sits
near r = 1.1 sigma. A sample of reference atoms is measured against every atom, with minimum
image distances. In MDAnalysis this is InterRDF(u.atoms, u.atoms, nbins=100, range=(0, 3)).

    python3 examples/rdf.py [10mb | 50mb | 100mb | 500mb | 1gb]
"""

import sys
from pathlib import Path

import numpy as np

import trajet

SIZE = sys.argv[1] if len(sys.argv) > 1 else "10mb"
DUMP = Path(__file__).resolve().parent.parent / "benchmark" / "data" / f"melt_{SIZE}.lammpstrj"

N_BINS = 100
R_MAX = 3.0
N_FRAMES = 5        # spread over the trajectory
N_REFERENCE = 500   # reference atoms per frame
CHUNK = 16          # reference atoms measured at once, to bound memory

if not DUMP.exists():
    sys.exit(f"{DUMP} not found; run `make {SIZE}` in benchmark/ first")

def pair_histogram(reference: np.ndarray, positions: np.ndarray, box: np.ndarray,
                   edges: np.ndarray) -> np.ndarray:
    "Pair counts from each reference atom to every other atom, minimum image"
    counts = np.zeros(len(edges) - 1)
    for start in range(0, len(reference), CHUNK):
        delta = positions[np.newaxis] - reference[start:start + CHUNK, np.newaxis]
        delta -= box * np.round(delta / box)
        distances = np.sqrt(np.sum(delta ** 2, axis=2))
        counts += np.histogram(distances[distances > 0], bins=edges)[0]

    return counts

u = trajet.Universe(DUMP)
rng = np.random.default_rng(0)
edges = np.linspace(0.0, R_MAX, N_BINS + 1)
counts = np.zeros(N_BINS)
density = 0.0

frames = np.linspace(0, len(u.trajectory) - 1, N_FRAMES).astype(int)
for ts in u.trajectory[frames]:
    box = ts.dimensions[:3]
    sample = rng.choice(u.atoms.n_atoms, size=min(N_REFERENCE, u.atoms.n_atoms), replace=False)
    counts += pair_histogram(ts.positions[sample], ts.positions, box, edges)
    density += u.atoms.n_atoms / np.prod(box)

# Against an ideal gas of the same density
density /= len(frames)
shell_volumes = 4.0 / 3.0 * np.pi * (edges[1:] ** 3 - edges[:-1] ** 3)
n_reference = min(N_REFERENCE, u.atoms.n_atoms) * len(frames)
rdf = counts / (n_reference * density * shell_volumes)
bins = 0.5 * (edges[1:] + edges[:-1])

print(f"{'r':>6}  {'g(r)':>8}")
for r, g in zip(bins[::4], rdf[::4]):
    print(f"{r:6.3f}  {g:8.4f}")
print(f"first peak at r = {bins[np.argmax(rdf)]:.3f} sigma")
