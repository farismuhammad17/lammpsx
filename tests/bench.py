from __future__ import annotations

import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import lammpsx

N_ATOMS = int(sys.argv[1]) if len(sys.argv) > 1 else 50_000
N_FRAMES = int(sys.argv[2]) if len(sys.argv) > 2 else 10
PATH = f"/tmp/bench_{N_ATOMS}_{N_FRAMES}.lammpstrj"

def make(path: str) -> None:
    rng = np.random.default_rng(0)
    with open(path, "w") as f:
        for frame in range(N_FRAMES):
            f.write(f"ITEM: TIMESTEP\n{frame * 100}\nITEM: NUMBER OF ATOMS\n{N_ATOMS}\n")
            f.write("ITEM: BOX BOUNDS pp pp pp\n0 100\n0 100\n0 100\n")
            f.write("ITEM: ATOMS id type x y z vx vy vz\n")

            ids = rng.permutation(N_ATOMS) + 1
            types = rng.integers(1, 3, N_ATOMS)
            positions = rng.uniform(0, 100, (N_ATOMS, 3))
            velocities = rng.normal(0, 1, (N_ATOMS, 3))

            table = np.column_stack([ids, types, positions, velocities])
            np.savetxt(f, table, fmt=["%d", "%d"] + ["%.8g"] * 6)

if not os.path.exists(PATH):
    make(PATH)

size_mb = os.path.getsize(PATH) / 1e6
print(f"file: {size_mb:.1f} MB, {N_FRAMES} frames x {N_ATOMS} atoms, 8 columns")

def timeit(label: str, fn, repeat: int = 3) -> tuple:
    "Best of repeat runs"
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        result = fn()
        best = min(best, time.perf_counter() - start)

    print(f"{label:<34} {best:8.3f} s   {size_mb / best:8.1f} MB/s")
    return result, best

def lx_timeseries():
    return lammpsx.Universe(PATH).trajectory.timeseries()

def lx_timeseries_one_thread():
    return lammpsx.Universe(PATH).trajectory.timeseries(threads=1)

def lx_iterate():
    u = lammpsx.Universe(PATH)
    for ts in u.trajectory:
        ts.positions
    return len(u.trajectory)

def lx_all():
    reader = lammpsx.Universe(PATH).trajectory
    columns = reader.columns(0)
    return [reader.read_columns(i, columns) for i in range(len(reader))]

def lx_index():
    return len(lammpsx.Universe(PATH).trajectory)

def lx_last_frame():
    return lammpsx.Universe(PATH).trajectory[-1].positions

timeit("lammpsx open (index + frame 0)", lx_index)
timeit("lammpsx timeseries, 1 thread", lx_timeseries_one_thread)
xyz, t_lx = timeit(f"lammpsx timeseries, {os.cpu_count()} threads", lx_timeseries)
timeit("lammpsx iterate trajectory", lx_iterate)
timeit("lammpsx read all 8 columns", lx_all)
timeit("lammpsx open + last frame only", lx_last_frame)

if "--no-ase" not in sys.argv:
    from ase.io import read

    def ase_all():
        return read(PATH, index=":", format="lammps-dump-text")

    frames, t_ase = timeit("ASE read all frames", ase_all, repeat=1)
    ase_positions = np.stack([atoms.get_positions() for atoms in frames])
    print(f"max |lammpsx - ASE| positions: {np.abs(ase_positions - xyz).max():.2e}")
    print(f"speedup vs ASE (x,y,z): {t_ase / t_lx:.1f}x")
