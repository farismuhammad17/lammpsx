# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

"""
Mean squared displacement and diffusion coefficient of the melted LJ liquid. The dump has
wrapped positions and image flags, so unwrap_images=True gives continuous paths. In
MDAnalysis this is msd.EinsteinMSD(u, select="all", msd_type="xyz").

    python3 examples/msd.py [10mb | 50mb | 100mb | 500mb | 1gb]
"""

import sys
from pathlib import Path

import numpy as np

import trajet

SIZE = sys.argv[1] if len(sys.argv) > 1 else "10mb"
DUMP = Path(__file__).resolve().parent.parent / "benchmark" / "data" / f"melt_{SIZE}.lammpstrj"
TIMESTEP = 0.005    # LAMMPS default for LJ units, in tau

if not DUMP.exists():
    sys.exit(f"{DUMP} not found; run `make {SIZE}` in benchmark/ first")

def einstein_msd(positions: np.ndarray) -> np.ndarray:
    "MSD at every lag, averaged over atoms and time origins; entry 0 is lag 0"
    n_frames = len(positions)
    msd = np.zeros(n_frames)
    for lag in range(1, n_frames):
        total = 0.0
        for origin in range(n_frames - lag):
            displacement = positions[origin + lag] - positions[origin]
            total += np.mean(np.sum(displacement ** 2, axis=1))
        msd[lag] = total / (n_frames - lag)

    return msd

u = trajet.Universe(DUMP, dt=TIMESTEP, unwrap_images=True)
positions = u.trajectory.timeseries()

frame_time = u.trajectory[1].time - u.trajectory[0].time
lag_times = np.arange(len(positions)) * frame_time
msd = einstein_msd(positions)

print(f"{'lag time':>10}  {'MSD':>10}")
for t, value in zip(lag_times[::5], msd[::5]):
    print(f"{t:10.3f}  {value:10.5f}")

# MSD = 6 D t, fitted over the second half, where it is linear
half = len(lag_times) // 2
slope = np.polyfit(lag_times[half:], msd[half:], 1)[0]
print(f"diffusion coefficient D = {slope / 6:.4f} sigma^2 / tau")
