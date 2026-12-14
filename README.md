# lammpsx

[![PyPI](https://img.shields.io/pypi/v/lammpsx)](https://pypi.org/project/lammpsx/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25157403.svg)](https://doi.org/10.5281/zenodo.25157403)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://github.com/farismuhammad17/lammpsx/blob/main/LICENSE)
[![wheels](https://github.com/farismuhammad17/lammpsx/actions/workflows/wheels.yml/badge.svg)](https://github.com/farismuhammad17/lammpsx/actions/workflows/wheels.yml)

lammpsx is the fastest of every LAMMPS dump reader we've benchmarked, including MDAnalysis, OVITO, ASE, and mdapy, with bit-identical output.

```python
import lammpsx

u = lammpsx.Universe("run.lammpstrj")
xyz = u.trajectory.timeseries()         # (frames, atoms, 3) float64, sorted by atom id
```

Coming from MDAnalysis, ASE, OVITO or a hand-written reader? See [Porting](https://github.com/farismuhammad17/lammpsx/tree/main/Porting): for MDAnalysis it is usually a change of import.

## Benchmark

![Read time of lammpsx, MDAnalysis, ASE, OVITO and mdapy](https://raw.githubusercontent.com/farismuhammad17/lammpsx/main/benchmark/results/time.png)

<img src="https://raw.githubusercontent.com/farismuhammad17/lammpsx/main/benchmark/results/throughput.png" alt="Read speed in MB/s of each reader" width="49%"> <img src="https://raw.githubusercontent.com/farismuhammad17/lammpsx/main/benchmark/results/memory.png" alt="Peak memory of each reader" width="49%">

Every atom position of every frame of a LAMMPS melt dump, read into one array, warm page cache. Every reader's array is checked against lammpsx's. How it is measured, and how to run it yourself, is in [benchmark/README.md](https://github.com/farismuhammad17/lammpsx/blob/main/benchmark/README.md); the raw numbers are in [benchmark/results](https://github.com/farismuhammad17/lammpsx/tree/main/benchmark/results). This table is copied from `benchmark/results/benchmark.md` whenever the benchmark runs:

<!-- benchmark:start -->

aarch64, 8 cores, Linux-6.18.33.2-microsoft-standard-WSL2-aarch64-with-glibc2.43, Python 3.14.4. 1 untimed warm-up round, then 5 timed runs each in rotating order, warm page cache, median shown.

| library | version | file | read, median s (min-max) | MB/s | import (s) | import + read (s) | first run (s) | cores used | peak memory (MB) | of which imports (MB) | max abs diff vs first library |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lammpsx | 1.1.0 | 10mb | 0.035 (0.031-0.094) | 289.6 | 0.008 | 0.043 | 0.054 | 1.8 | 62 | 36 | 0.00e+00 |
| lammpsx, 1 thread | 1.1.0 | 10mb | 0.066 (0.040-0.094) | 155.5 | 0.013 | 0.083 | 0.059 | 1.0 | 56 | 36 | 0.00e+00 |
| MDAnalysis | 2.11.0 | 10mb | 0.593 (0.570-0.773) | 17.2 | 0.337 | 0.932 | 1.245 | 1.0 | 92 | 87 | 9.52e-07 |
| ASE | 3.30.0 | 10mb | 0.247 (0.222-0.340) | 41.4 | 0.321 | 0.567 | 1.102 | 1.0 | 102 | 86 | 0.00e+00 |
| OVITO | 3.18.0 | 10mb | 0.306 (0.162-0.315) | 33.4 | 0.151 | 0.453 | 1.030 | 1.0 | 105 | 87 | 0.00e+00 |
| mdapy | 2.2.1 | 10mb | 0.191 (0.111-0.277) | 53.5 | 0.214 | 0.405 | 0.603 | 1.0 | 119 | 88 | 0.00e+00 |
| lammpsx | 1.1.0 | 50mb | 0.105 (0.057-0.124) | 469.9 | 0.008 | 0.114 | 0.118 | 2.6 | 90 | 36 | 0.00e+00 |
| lammpsx, 1 thread | 1.1.0 | 50mb | 0.179 (0.147-0.187) | 276.1 | 0.009 | 0.189 | 0.186 | 1.0 | 89 | 36 | 0.00e+00 |
| MDAnalysis | 2.11.0 | 50mb | 2.931 (2.837-3.051) | 16.9 | 0.349 | 3.280 | 3.199 | 1.0 | 109 | 87 | 9.52e-07 |
| ASE | 3.30.0 | 50mb | 1.416 (1.147-1.447) | 34.9 | 0.337 | 1.735 | 1.610 | 1.0 | 162 | 86 | 0.00e+00 |
| OVITO | 3.18.0 | 50mb | 0.516 (0.454-0.727) | 95.9 | 0.144 | 0.688 | 0.764 | 1.0 | 136 | 87 | 0.00e+00 |
| mdapy | 2.2.1 | 50mb | 0.566 (0.367-0.648) | 87.4 | 0.207 | 0.791 | 0.788 | 1.0 | 176 | 88 | 0.00e+00 |
| lammpsx | 1.1.0 | 100mb | 0.163 (0.118-0.223) | 634.6 | 0.009 | 0.171 | 0.218 | 2.5 | 129 | 36 | 0.00e+00 |
| lammpsx, 1 thread | 1.1.0 | 100mb | 0.296 (0.228-0.354) | 348.7 | 0.009 | 0.303 | 0.288 | 1.0 | 129 | 36 | 0.00e+00 |
| MDAnalysis | 2.11.0 | 100mb | 6.338 (5.999-6.595) | 16.3 | 0.368 | 6.698 | 6.719 | 1.0 | 131 | 87 | 1.90e-06 |
| ASE | 3.30.0 | 100mb | 2.544 (2.445-2.710) | 40.6 | 0.340 | 2.934 | 2.832 | 1.0 | 245 | 86 | 0.00e+00 |
| OVITO | 3.18.0 | 100mb | 1.270 (0.972-1.422) | 81.3 | 0.147 | 1.415 | 1.127 | 1.0 | 181 | 87 | 0.00e+00 |
| mdapy | 2.2.1 | 100mb | 0.760 (0.671-1.107) | 135.9 | 0.220 | 1.018 | 0.943 | 1.0 | 251 | 88 | 0.00e+00 |
| lammpsx | 1.1.0 | 500mb | 0.509 (0.428-0.513) | 984.3 | 0.010 | 0.520 | 0.494 | 3.6 | 335 | 36 | 0.00e+00 |
| lammpsx, 1 thread | 1.1.0 | 500mb | 1.366 (1.280-1.561) | 367.0 | 0.009 | 1.374 | 1.401 | 1.0 | 422 | 36 | 0.00e+00 |
| MDAnalysis | 2.11.0 | 500mb | 28.883 (28.196-29.714) | 17.4 | 0.382 | 29.321 | 30.474 | 1.0 | 422 | 87 | 1.90e-06 |
| ASE | 3.30.0 | 500mb | 12.942 (12.323-13.583) | 38.7 | 0.352 | 13.292 | 12.976 | 1.0 | 837 | 86 | 0.00e+00 |
| OVITO | 3.18.0 | 500mb | 4.876 (4.827-5.209) | 102.8 | 0.152 | 5.033 | 4.765 | 1.0 | 507 | 87 | 0.00e+00 |
| mdapy | 2.2.1 | 500mb | 3.200 (3.072-3.431) | 156.7 | 0.267 | 3.438 | 5.403 | 1.0 | 818 | 88 | 0.00e+00 |
| lammpsx | 1.1.0 | 1gb | 0.969 (0.903-1.133) | 1070.4 | 0.010 | 0.982 | 0.991 | 3.5 | 814 | 36 | 0.00e+00 |
| lammpsx, 1 thread | 1.1.0 | 1gb | 2.696 (2.591-2.922) | 384.8 | 0.010 | 2.706 | 2.647 | 1.0 | 814 | 36 | 0.00e+00 |
| MDAnalysis | 2.11.0 | 1gb | 60.510 (59.281-61.341) | 17.1 | 0.448 | 60.968 | 62.433 | 1.0 | 814 | 87 | 3.81e-06 |
| ASE | 3.30.0 | 1gb | 28.728 (26.640-29.258) | 36.1 | 0.388 | 29.116 | 32.003 | 1.0 | 1624 | 86 | 0.00e+00 |
| OVITO | 3.18.0 | 1gb | 10.314 (10.104-10.673) | 100.6 | 0.159 | 10.514 | 9.972 | 1.0 | 907 | 87 | 0.00e+00 |
| mdapy | 2.2.1 | 1gb | 7.069 (6.664-7.313) | 146.7 | 0.270 | 7.368 | 8.632 | 1.0 | 1564 | 88 | 0.00e+00 |

read: the read alone, ranked and plotted. import: the library's own imports on top of numpy, median. import + read: what a script waits for, median. first run: the untimed warm-up run, import + read, the first time the library's files load after the previous size or library; for information, it changes from run to run.

<!-- benchmark:end -->

## Install

```bash
pip install lammpsx
```

```bash
conda install -c conda-forge lammpsx
```

The only dependency is numpy. Extras install the libraries lammpsx is compared and used with: `lammpsx[mdanalysis]`, `lammpsx[benchmark]` (MDAnalysis, ASE, OVITO, mdapy, matplotlib) and `lammpsx[all]` (all of those, LAMMPS's Python package and `build`).

Wheels are built for a CPU's baseline (SSE2 on x86-64, NEON on arm64), so they run on any machine of their kind. To build for your own CPU instead (`-march=native`):

```bash
LAMMPSX_NATIVE=1 pip install --no-binary lammpsx lammpsx
```

From a clone:

```bash
pip install -e ".[all]"     # or: make, then use the folder as it is
```

## Use

The API is MDAnalysis's: a `Universe` holds the atoms, and its `trajectory` moves between frames.

```python
u = lammpsx.Universe("run.lammpstrj")
u.atoms.ids, u.atoms.types
len(u.trajectory)

for ts in u.trajectory[::10]:
    ts.frame, ts.time, ts.data["step"]
    ts.positions, ts.velocities, ts.forces
    ts.dimensions                       # [lx, ly, lz, alpha, beta, gamma]

u.trajectory[500]
u.atoms[:100].positions                 # follows the current frame
xyz = u.trajectory.timeseries()         # (frames, atoms, 3), parsed on every core

oxygen = u.select_atoms("type 2")       # also "id 1:100", "index 0:9", "bynum 1-10", "all"
u.trajectory.timeseries(oxygen, start=100, step=10)
```

Rows are sorted by `id`, values are float64, and ids are exact int64s. The Timestep is refilled in place on every frame, so copy an array to keep it. Other columns go in `ts.data` with `additional_columns=["c_pe"]`, or `True` for every column MDAnalysis does not read itself.

### Opening files

```python
lammpsx.Universe("run.lammpstrj")                    # atoms and frames from one dump
lammpsx.Universe("system.data", "run.lammpstrj")     # topology from a data file
lammpsx.Universe("system.data", "a.lammpstrj", "b.lammpstrj")    # frames of both, in order
lammpsx.Universe("system.data")                      # the data file's one frame
lammpsx.Universe("dump.*.lammpstrj")                 # one file per timestep
lammpsx.Universe("dump.%.lammpstrj")                 # per-processor files
lammpsx.Universe(["a.lammpstrj", "b.lammpstrj"])     # a list, in the order given
```

- **Data files** give `atoms.resids`, `atoms.charges`, `atoms.masses`, `atoms.types`, and `u.bonds`, `u.angles`, `u.dihedrals`, `u.impropers` (`.indices` and `.types`). The Atoms columns come from `atom_style` (`"full"`, or MDAnalysis's `"id resid type charge x y z"`), else from the `Atoms # full` comment LAMMPS writes, else from the field count.
- **Patterns**: `*` stands for the timestep and `%` for the processor, as in LAMMPS dump names. Frames are ordered by the timestep inside them, and a timestep found twice is an error. A list keeps its order.
- **Per-processor files** are merged into one frame per timestep, and must agree on timestep, columns and box.

### Positions

`lammps_coordinate_convention` picks the columns, as in MDAnalysis: `"unscaled"` (`x y z`), `"scaled"` (`xs ys zs`), `"unwrapped"` (`xu yu zu`), `"scaled_unwrapped"` (`xsu ysu zsu`), or `"auto"`. `unwrap_images=True` adds the `ix iy iz` images. Scaling and unwrapping use LAMMPS's own formula in LAMMPS's order, so they round as LAMMPS does. As in MDAnalysis, positions are shifted so the box starts at 0; `absolute_coordinates=True` keeps LAMMPS's own.

### Text columns

`element` and type labels are read as text: `ts.data["element"]` is a `str` array, and `u.atoms.types` and `u.atoms.elements` are strings, so `select_atoms("type C")` works with labels. `u.trajectory.read_text(frame, name)` reads any column as text.

### Raw columns

```python
u.trajectory.read_columns(frame, ["x", "c_pe"])                     # float64, sorted by id
u.trajectory.read_columns(frame, ["id", "type", "ix"], dtype=np.int64)  # exact integers
```

### Threads, subsets and memory

- `timeseries` uses `threads=`, else `LAMMPSX_NUM_THREADS`, else every core the process may use. Set `LAMMPSX_NUM_THREADS=1` when you run your own multiprocessing.
- `timeseries(atomgroup)` parses only that group's rows: the rest are skipped as soon as their id is read.
- `timeseries(out=...)` fills your own array, such as a `.npy` memmap that spills to disk:

```python
shape = (len(u.trajectory), u.atoms.n_atoms, 3)
out = np.lib.format.open_memmap("xyz.npy", mode="w+", dtype=np.float64, shape=shape)
u.trajectory.timeseries(out=out)
```

- Each frame's pages are given back to the system once parsed, so dumps larger than memory read with memory for the output only.

### Reopening

The frame index is saved next to the dump (`.NAME_lammpsx.idx`), like MDAnalysis's offsets, and reused while the dump's size and modification time are unchanged. A dump changed in the last 2 seconds is not cached, so one still being written never is. `cache_index=False` turns it off.

### Windows

A dump lammpsx has open is memory-mapped, and Windows does not let a mapped file be overwritten or truncated (LAMMPS appending to it is fine). It is let go as soon as nothing refers to the Universe any more, or at once with `u.trajectory.close()`.

### What it reads

lammpsx reads LAMMPS text dumps from `dump atom` and `dump custom`. Other dump styles (`local`, `grid`, `xyz`, `yaml`, `cfg`), binary dumps and compressed dumps (`.gz`, `.zst`) are not read.

- Any columns named in `ITEM: ATOMS`, numbers or text; orthogonal and triclinic boxes (`xy xz yz`)
- Atom counts that change between frames, ids that are not 1..N
- `ITEM: UNITS` and `ITEM: TIME`, CRLF line endings, no final newline
- A truncated last frame (dropped, and counted in `trajectory.truncated_frames`)
- `nan`, `inf`, `.5`, `5.`, `1E+300`, subnormals, 17-digit output, in any locale
- Bad rows, reported with their frame and line

General triclinic boxes (`ITEM: BOX BOUNDS abc origin`, from `dump_modify triclinic/general yes`) are refused with an error, not read: their atoms are in a rotated frame. A box line with more numbers than its header says is an error too.

## Why it is so fast

Reading a dump is turning text into numbers. lammpsx does that in C, straight from the file's mapped bytes into the output array, and never runs Python per atom or per frame.

1. **The file is mapped, not read.** `mmap` (`MapViewOfFile` on Windows) gives the parser the page cache's own bytes: no copying into buffers, and no line objects.
2. **Frames are indexed once.** Opening reads only frame headers and jumps over atom rows by counting newlines 64 bytes at a time. The index is saved next to the dump, so reopening costs nothing.
3. **Rows are split with SIMD.** 64 bytes at a time become a bitmask of separators and one of newlines, and every value's start and end are read off the bits, so each byte is looked at once. It is plain C with vector extensions, which compile to SSE2 on x86-64 and NEON on arm64: no CPU checks and no hand-written intrinsics.
4. **Digits are read 8 at a time.** Eight bytes are loaded as one 64-bit word, checked for digits and combined into a number in a few multiplies (SWAR), never reading past the end of the file.
5. **Floats take the shortest exact path.** Up to 15 digits with a small exponent, which is what LAMMPS writes, take Clinger's path: one exactly rounded multiply. Up to 19 digits with any exponent take Eisel–Lemire: one 128-bit multiply by a tabulated power of five. Only longer numbers fall back to `strtod`.
6. **Only what is asked for is parsed.** Each read plans the columns it needs and skips the rest. `timeseries(group)` drops a row as soon as its id says it is not wanted.
7. **Rows go straight to their place.** When ids are 1..N, as LAMMPS writes them, each row is written at its final index while parsing, so there is no sort; other ids are sorted after.
8. **Conversions happen while parsing.** Scaled coordinates, image unwrapping and the origin shift are done on each row in C, as it is parsed.
9. **Frames are parsed in parallel.** `timeseries` hands frames to every core; the C core releases the GIL and a file can be read by many threads at once.

None of this changes a value. Every fast path has a slow reference it must equal, bit for bit: the SIMD scanner against the scalar one, the parser against `strtod`, the conversions against LAMMPS's formulas. `make fuzz` checks hundreds of millions of cases, and the tests read every case with the SIMD and the scalar scanner.

## How it is built

The C core (`src/`) is compiled into a plain shared library, `lammpsx/_lammpsx.so` (`.dylib` on macOS, `.dll` on Windows), which `lammpsx/_lib.py` loads with ctypes. It links against no Python, so one wheel per platform (`py3-none-<platform>`) serves every Python 3.10+.

- **Flags**: `-O3 -std=c11`, plus `-ffp-contract=off` always: a fused multiply-add rounds differently from LAMMPS's multiply then add, so it is never allowed.
- **Portable by default**: no `-march=native`, so a library runs on any CPU of its kind. SIMD still works, as the baselines (SSE2, NEON) have it.
- **Compilers**: GCC or Clang. On Windows, Clang (the C uses GCC/Clang vector extensions, which MSVC lacks); `setup.py` uses `clang` there unless `CC` says otherwise.
- **pip** runs `setup.py`, which compiles the core with those flags into the package; `CC`, `CFLAGS`, `LDFLAGS`, `ARCHFLAGS` and `LAMMPSX_NATIVE=1` are honoured.
- **conda**: `conda/recipe.yaml` is the conda-forge recipe, built from the PyPI sdist; `rattler-build build --recipe conda/` builds it locally.
- **CI** (`.github/workflows/`): `wheels.yml` builds a wheel for Linux (x86-64 and arm64, glibc and musl), Windows and macOS, installs each into a clean environment and runs the whole test suite with both row scanners. It calls `fuzz.yml`, which fuzzes the C core on x86-64 and arm64 with GCC and with Clang, since the SIMD code is different machine code on each.
- **Releasing**: push to `main` a commit whose message starts with `v`. Once everything above passed, CI makes a draft GitHub release of `__version__` with every wheel and the sdist attached. Publishing the draft (Latest or not, your choice there) creates the tag and uploads exactly those files to PyPI.

For working on lammpsx:

```bash
make                # the portable library, into lammpsx/
make native         # the same, tuned for this CPU (-march=native); make -B undoes it
make test           # every test, with the SIMD scanner and then the scalar one
make fuzz           # SIMD scanner against scalar; parser against strtod and benchmark/data
make benchmark      # benchmark/benchmark.py; see benchmark/README.md
make profile        # perf profile of one read, into benchmark/profile/profile.txt
make dist           # the sdist and wheel pip would build, into dist/
make clean
```

`make profile` builds with `-fno-inline` so every function shows on its own, which makes small helpers look bigger than they are: use it to see where time goes, and the benchmark to see how fast it is. `make -C benchmark 5gb` writes a melt dump of any size. `python3 src/pow5.py > src/pow5.h` regenerates the Eisel–Lemire table.

## C API

`src/lammpsx.h`. Every read returns `LX_OK` (0) or an error code, with `lx_strerror` for its message and, for a bad row, its line in `error_line`. A file can be read by several threads at once.

| function | does |
| --- | --- |
| `lx_open(path, &err)` | maps the file and indexes every frame |
| `lx_open_cached(path, index_path, &err)` | the same, reusing or saving the frame index at `index_path` |
| `lx_close(file)` | unmaps and frees |
| `lx_nframes`, `lx_ntruncated` | complete frames, and truncated ones dropped at the end |
| `lx_frame_info(file, i, ...)` | timestep, atom count, box (lo, hi, tilt rows), triclinic flag |
| `lx_frame_columns(file, i, buf, cap)` | the column names after `ITEM: ATOMS` |
| `lx_read(file, i, cols, n_cols, sort, out, rows, &line)` | columns as float64, by id if `sort` |
| `lx_read_int(...)` | the same as exact int64 |
| `lx_read_ids(file, i, cols, n_cols, ids, n_ids, out, &line)` | only the atoms with these ascending ids |
| `lx_read_positions(file, i, cols, n_cols, flags, ids, n_ids, out, rows, &line)` | real positions, converted while parsing; `flags`: `LX_SCALED`, `LX_SHIFT` (subtract the box origin); `ids` NULL for every atom |
| `lx_read_text(file, i, col, sort, out, width, rows, &longest, &line)` | one column as text, `width` bytes per row (a multiple of 8), NUL-padded; `LX_EWIDTH` and the longest length when it does not fit |
| `lx_parse_f64(text, n, &value)` | parses one number the way atom values are parsed; 1 if it is one |
| `lx_simd(enable)` | SIMD scanner on (1) or off (0); -1 asks |
| `lx_error_line(file)` | the line of a malformed header found while indexing |

## Layout

    src/lammpsx.c         index pass and frame parser
    src/lammpsx.h         C API
    src/parse.h           float and integer parsers: SWAR digits, Clinger, Eisel–Lemire
    src/scan.h            row scanners: SIMD, and the scalar reference
    src/platform.h        file mapping and files, for POSIX and Windows
    src/pow5.h, pow5.py   128-bit powers of five for Eisel–Lemire, and their generator
    lammpsx/              the Python package: Universe, readers, data files, many files
    tests/                tests, dump generator, fuzzers; tests/lammps holds files LAMMPS wrote
    benchmark/            benchmark against MDAnalysis, ASE, OVITO and mdapy
    Porting/              moving from MDAnalysis, ASE, OVITO or a hand-written reader
    conda/                conda recipe
    setup.py              builds the C core for pip
    ROADMAP.md            what is done and what is next

## Citing

If lammpsx helps your research, please cite it: see [CITATION.cff](https://github.com/farismuhammad17/lammpsx/blob/main/CITATION.cff), or GitHub's "Cite this repository".

---

*This project is licensed under the MIT license. See [LICENSE](https://github.com/farismuhammad17/lammpsx/blob/main/LICENSE) for more information.*
