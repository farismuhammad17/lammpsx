# trajet

[![PyPI](https://img.shields.io/pypi/v/trajet)](https://pypi.org/project/trajet/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25157403.svg)](https://doi.org/10.5281/zenodo.25157403)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://github.com/farismuhammad17/trajet/blob/main/LICENSE)
[![wheels](https://github.com/farismuhammad17/trajet/actions/workflows/wheels.yml/badge.svg)](https://github.com/farismuhammad17/trajet/actions/workflows/wheels.yml)

trajet is the fastest of every LAMMPS dump reader we've benchmarked, including MDAnalysis, OVITO, ASE, and mdapy, with bit-identical output.

```python
import trajet

u = trajet.Universe("run.lammpstrj")
xyz = u.trajectory.timeseries()         # (frames, atoms, 3) float64, sorted by atom id
```

Coming from MDAnalysis, ASE, OVITO or a hand-written reader? See [Porting](https://github.com/farismuhammad17/trajet/tree/main/Porting). We also provide [instructions](https://github.com/farismuhammad17/trajet/tree/main/Porting/INTEGRATION.md) on how you can integrate trajet into your codebase without having to lose the features of the libraries you currently use.

## Benchmark

![Read time of trajet, MDAnalysis, ASE, OVITO and mdapy](https://raw.githubusercontent.com/farismuhammad17/trajet/main/benchmark/results/time.png)

<img src="https://raw.githubusercontent.com/farismuhammad17/trajet/main/benchmark/results/throughput.png" alt="Read speed in MB/s of each reader" width="49%"> <img src="https://raw.githubusercontent.com/farismuhammad17/trajet/main/benchmark/results/memory.png" alt="Peak memory of each reader" width="49%">

Every atom position of every frame of a LAMMPS melt dump, read into one array, warm page cache. Every reader's array is checked against trajet's. How it is measured, and how to run it yourself, is in [benchmark/README.md](https://github.com/farismuhammad17/trajet/blob/main/benchmark/README.md); the raw numbers are in [benchmark/results](https://github.com/farismuhammad17/trajet/tree/main/benchmark/results). This table is copied from `benchmark/results/benchmark.md` whenever the benchmark runs:

<!-- benchmark:start -->

aarch64, 8 cores, Linux-6.18.33.2-microsoft-standard-WSL2-aarch64-with-glibc2.43, Python 3.14.4. 1 untimed warm-up round, then 5 timed runs each in rotating order, warm page cache, median shown.

| library | version | file | read, median s (min-max) | MB/s | import (s) | import + read (s) | first run (s) | cores used | peak memory (MB) | of which imports (MB) | max abs diff vs first library |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| trajet | 1.2.0 | 10mb | 0.042 (0.036-0.061) | 245.0 | 0.007 | 0.053 | 0.055 | 1.8 | 58 | 36 | 0.00e+00 |
| trajet, 1 thread | 1.2.0 | 10mb | 0.031 (0.028-0.050) | 325.9 | 0.008 | 0.041 | 0.039 | 1.1 | 56 | 36 | 0.00e+00 |
| MDAnalysis | 2.11.0 | 10mb | 0.570 (0.548-0.649) | 17.9 | 0.351 | 0.921 | 1.247 | 1.0 | 94 | 89 | 9.52e-07 |
| ASE | 3.30.0 | 10mb | 0.218 (0.216-0.247) | 46.8 | 0.351 | 0.577 | 0.750 | 1.0 | 102 | 86 | 0.00e+00 |
| OVITO | 3.18.0 | 10mb | 0.123 (0.116-0.129) | 82.7 | 0.127 | 0.255 | 0.538 | 1.0 | 105 | 87 | 0.00e+00 |
| mdapy | 2.2.1 | 10mb | 0.110 (0.098-0.117) | 93.2 | 0.209 | 0.319 | 0.614 | 1.0 | 117 | 86 | 0.00e+00 |
| trajet | 1.2.0 | 50mb | 0.075 (0.054-0.096) | 662.1 | 0.010 | 0.081 | 0.075 | 2.9 | 89 | 36 | 0.00e+00 |
| trajet, 1 thread | 1.2.0 | 50mb | 0.108 (0.097-0.167) | 457.5 | 0.007 | 0.115 | 0.126 | 1.1 | 61 | 36 | 0.00e+00 |
| MDAnalysis | 2.11.0 | 50mb | 2.511 (2.467-2.524) | 19.7 | 0.310 | 2.820 | 2.827 | 1.0 | 110 | 89 | 9.52e-07 |
| ASE | 3.30.0 | 50mb | 1.000 (0.948-1.039) | 49.5 | 0.304 | 1.306 | 1.381 | 1.0 | 162 | 86 | 0.00e+00 |
| OVITO | 3.18.0 | 50mb | 0.453 (0.406-0.475) | 109.1 | 0.127 | 0.585 | 0.599 | 1.0 | 136 | 87 | 0.00e+00 |
| mdapy | 2.2.1 | 50mb | 0.330 (0.310-0.381) | 149.7 | 0.184 | 0.524 | 0.528 | 1.0 | 174 | 86 | 0.00e+00 |
| trajet | 1.2.0 | 100mb | 0.103 (0.093-0.130) | 1001.8 | 0.010 | 0.114 | 0.097 | 4.1 | 129 | 36 | 0.00e+00 |
| trajet, 1 thread | 1.2.0 | 100mb | 0.210 (0.204-0.257) | 492.7 | 0.009 | 0.224 | 0.279 | 1.0 | 129 | 36 | 0.00e+00 |
| MDAnalysis | 2.11.0 | 100mb | 5.212 (5.172-5.240) | 19.8 | 0.320 | 5.531 | 5.674 | 1.0 | 131 | 87 | 1.90e-06 |
| ASE | 3.30.0 | 100mb | 2.237 (2.198-2.346) | 46.2 | 0.309 | 2.546 | 2.504 | 1.0 | 245 | 86 | 0.00e+00 |
| OVITO | 3.18.0 | 100mb | 0.901 (0.854-0.913) | 114.6 | 0.132 | 1.021 | 0.973 | 1.0 | 181 | 87 | 0.00e+00 |
| mdapy | 2.2.1 | 100mb | 0.639 (0.588-0.656) | 161.6 | 0.179 | 0.816 | 0.878 | 1.0 | 249 | 86 | 0.00e+00 |
| trajet | 1.2.0 | 500mb | 0.376 (0.350-0.444) | 1333.2 | 0.008 | 0.384 | 0.361 | 5.1 | 422 | 36 | 0.00e+00 |
| trajet, 1 thread | 1.2.0 | 500mb | 1.013 (0.949-1.054) | 495.0 | 0.008 | 1.021 | 0.962 | 1.0 | 422 | 36 | 0.00e+00 |
| MDAnalysis | 2.11.0 | 500mb | 26.152 (24.712-27.700) | 19.2 | 0.380 | 26.532 | 25.595 | 1.0 | 422 | 89 | 1.90e-06 |
| ASE | 3.30.0 | 500mb | 11.046 (10.606-14.272) | 45.4 | 0.348 | 11.394 | 10.840 | 1.0 | 835 | 86 | 0.00e+00 |
| OVITO | 3.18.0 | 500mb | 4.170 (3.915-4.296) | 120.3 | 0.127 | 4.309 | 4.172 | 1.0 | 507 | 87 | 0.00e+00 |
| mdapy | 2.2.1 | 500mb | 2.904 (2.829-3.124) | 172.7 | 0.205 | 3.084 | 3.039 | 1.0 | 815 | 86 | 0.00e+00 |
| trajet | 1.2.0 | 1gb | 0.761 (0.619-1.140) | 1362.4 | 0.007 | 0.772 | 1.041 | 5.2 | 585 | 36 | 0.00e+00 |
| trajet, 1 thread | 1.2.0 | 1gb | 2.142 (1.940-2.656) | 484.3 | 0.007 | 2.152 | 2.207 | 1.1 | 805 | 36 | 0.00e+00 |
| MDAnalysis | 2.11.0 | 1gb | 52.476 (50.388-53.388) | 19.8 | 0.347 | 52.823 | 54.199 | 1.0 | 805 | 87 | 3.81e-06 |
| ASE | 3.30.0 | 1gb | 23.955 (23.262-35.663) | 43.3 | 0.364 | 24.298 | 30.183 | 1.0 | 1624 | 86 | 0.00e+00 |
| OVITO | 3.18.0 | 1gb | 9.008 (8.984-9.167) | 115.2 | 0.135 | 9.144 | 9.600 | 1.0 | 907 | 87 | 0.00e+00 |
| mdapy | 2.2.1 | 1gb | 5.949 (5.790-6.641) | 174.4 | 0.183 | 6.129 | 15.580 | 1.0 | 1565 | 86 | 0.00e+00 |

read: the read alone, ranked and plotted. import: the library's own imports on top of numpy, median. import + read: what a script waits for, median. first run: the untimed warm-up run, import + read, the first time the library's files load after the previous size or library; for information, it changes from run to run.

<!-- benchmark:end -->

## Install

```bash
pip install trajet
```

```bash
conda install -c conda-forge trajet
```

Until 1.1.0 trajet was called lammpsx; the API is the same under the new name.

The only dependency is numpy. Extras install the libraries trajet is compared and used with: `trajet[mdanalysis]`, `trajet[benchmark]` (MDAnalysis, ASE, OVITO, mdapy, matplotlib) and `trajet[all]` (all of those, LAMMPS's Python package and `build`).

Wheels are built for a CPU's baseline (SSE2 on x86-64, NEON on arm64), so they run on any machine of their kind. To build for your own CPU instead (`-march=native`):

```bash
TRAJET_NATIVE=1 pip install --no-binary trajet trajet
```

From a clone:

```bash
pip install -e ".[all]"     # or: make, then use the folder as it is
```

## Use

The API is MDAnalysis's: a `Universe` holds the atoms, and its `trajectory` moves between frames.

```python
u = trajet.Universe("run.lammpstrj")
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
trajet.Universe("run.lammpstrj")                     # atoms and frames from one dump
trajet.Universe("system.data", "run.lammpstrj")      # topology from a data file
trajet.Universe("system.data", "a.lammpstrj", "b.lammpstrj")     # frames of both, in order
trajet.Universe("system.data")                       # the data file's one frame
trajet.Universe("dump.*.lammpstrj")                  # one file per timestep
trajet.Universe("dump.%.lammpstrj")                  # per-processor files
trajet.Universe(["a.lammpstrj", "b.lammpstrj"])      # a list, in the order given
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

- `timeseries` uses `threads=`, else `TRAJET_NUM_THREADS`, else every core the process may use; opening a dump uses as many to index it. Set `TRAJET_NUM_THREADS=1` when you run your own multiprocessing.
- `timeseries(atomgroup)` parses only that group's rows: the rest are skipped as soon as their id is read.
- `timeseries(out=...)` fills your own array, such as a `.npy` memmap that spills to disk:

```python
shape = (len(u.trajectory), u.atoms.n_atoms, 3)
out = np.lib.format.open_memmap("xyz.npy", mode="w+", dtype=np.float64, shape=shape)
u.trajectory.timeseries(out=out)
```

- Each frame's pages are given back to the system once parsed, so dumps larger than memory read with memory for the output only.

### Reopening

The frame index is saved next to the dump (`.NAME_trajet.idx`), like MDAnalysis's offsets, and reused while the dump's size and modification time are unchanged. A dump changed in the last 2 seconds is not cached, so one still being written never is. `cache_index=False` turns it off.

### Windows

A dump trajet has open is memory-mapped, and Windows does not let a mapped file be overwritten or truncated (LAMMPS appending to it is fine). It is let go as soon as nothing refers to the Universe any more, or at once with `u.trajectory.close()`.

### What it reads

trajet reads LAMMPS text dumps from `dump atom` and `dump custom`. Other dump styles (`local`, `grid`, `xyz`, `yaml`, `cfg`), binary dumps and compressed dumps (`.gz`, `.zst`) are not read.

- Any columns named in `ITEM: ATOMS`, numbers or text; orthogonal and triclinic boxes (`xy xz yz`)
- Atom counts that change between frames, ids that are not 1..N
- `ITEM: UNITS` and `ITEM: TIME`, CRLF line endings, no final newline
- A truncated last frame (dropped, and counted in `trajectory.truncated_frames`)
- `nan`, `inf`, `.5`, `5.`, `1E+300`, subnormals, 17-digit output, in any locale
- Bad rows, reported with their frame and line

General triclinic boxes (`ITEM: BOX BOUNDS abc origin`, from `dump_modify triclinic/general yes`) are refused with an error, not read: their atoms are in a rotated frame. A box line with more numbers than its header says is an error too.

## Why it is so fast

Reading a dump is turning text into numbers. trajet does that in C, straight from the file's mapped bytes into the output array, and never runs Python per atom or per frame.

1. **The file is mapped, not read.** `mmap` (`MapViewOfFile` on Windows) gives the parser the page cache's own bytes: no copying into buffers, and no line objects.
2. **Frames are indexed once, on every core.** Opening reads only frame headers. The newlines between them are counted on every core, in 64 KB blocks with vector adds, and atom rows are jumped over by those counts, searching only the block where a frame ends; the frames found are exactly those of a one-thread pass. The index is saved next to the dump, so reopening costs nothing.
3. **Rows are split with SIMD.** 64 bytes at a time become a bitmask of separators and one of newlines, and every value's start and end are read off the bits, so each byte is looked at once. It is plain C with vector extensions, which compile to SSE2 on x86-64 and NEON on arm64, plus one instruction per CPU to gather a bitmask (SSE2's movemask, NEON's pairwise adds): no CPU checks at run time.
4. **Digits are read 8 at a time.** Eight bytes are loaded as one 64-bit word, checked for digits and combined into a number in a few multiplies (SWAR), never reading past the end of the file.
5. **Floats take the shortest exact path.** Up to 15 digits with a small exponent, which is what LAMMPS writes, take Clinger's path: one exactly rounded multiply. Up to 19 digits with any exponent take Eisel–Lemire: one 128-bit multiply by a tabulated power of five. Only longer numbers fall back to `strtod`.
6. **Only what is asked for is parsed.** Each read plans the columns it needs and skips the rest. `timeseries(group)` drops a row as soon as its id says it is not wanted.
7. **Rows go straight to their place.** When ids are 1..N, as LAMMPS writes them, each row is written at its final index while parsing, so there is no sort; other ids are sorted after.
8. **Conversions happen while parsing.** Scaled coordinates, image unwrapping and the origin shift are done on each row in C, as it is parsed.
9. **Frames are parsed in parallel.** `timeseries` hands frames to every core; the C core releases the GIL and a file can be read by many threads at once.

None of this changes a value. Every fast path has a slow reference it must equal, bit for bit: the SIMD scanner against the scalar one, the parser against `strtod`, the conversions against LAMMPS's formulas. `make fuzz` checks hundreds of millions of cases, and the tests read every case with the SIMD and the scalar scanner.

## How it is built

The C core (`src/`) is compiled into a plain shared library, `trajet/_trajet.so` (`.dylib` on macOS, `.dll` on Windows), which `trajet/_lib.py` loads with ctypes. It links against no Python, so one wheel per platform (`py3-none-<platform>`) serves every Python 3.10+.

- **Flags**: `-O3 -std=c11`, plus `-ffp-contract=off` always: a fused multiply-add rounds differently from LAMMPS's multiply then add, so it is never allowed.
- **Portable by default**: no `-march=native`, so a library runs on any CPU of its kind. SIMD still works, as the baselines (SSE2, NEON) have it.
- **Compilers**: GCC or Clang. On Windows, Clang (the C uses GCC/Clang vector extensions, which MSVC lacks); `setup.py` uses `clang` there unless `CC` says otherwise.
- **pip** runs `setup.py`, which compiles the core with those flags into the package; `CC`, `CFLAGS`, `LDFLAGS`, `ARCHFLAGS` and `TRAJET_NATIVE=1` are honoured.
- **conda**: `conda/recipe.yaml` is the conda-forge recipe, built from the PyPI sdist; `rattler-build build --recipe conda/` builds it locally.
- **CI** (`.github/workflows/`): `wheels.yml` builds a wheel for Linux (x86-64 and arm64, glibc and musl), Windows and macOS, installs each into a clean environment and runs the whole test suite with both row scanners. It calls `fuzz.yml`, which fuzzes the C core on x86-64 and arm64 with GCC and with Clang, since the SIMD code is different machine code on each.
- **Releasing**: push to `main` a commit whose message starts with `v`. Once everything above passed, CI makes a draft GitHub release of `__version__` with every wheel and the sdist attached. Publishing the draft (Latest or not, your choice there) creates the tag and uploads exactly those files to PyPI. The scripts do the steps: `scripts/version.sh 1.2.0` sets the version in every file, `scripts/wheels.sh` runs CI on the work branch, and `scripts/release.sh BRANCH` puts the branch on `main` as one commit whose message is `CHANGELOG.txt`. [scripts/README.md](https://github.com/farismuhammad17/trajet/blob/main/scripts/README.md) explains them.

For working on trajet:

```bash
make                # the portable library, into trajet/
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

`src/trajet.h`. Every read returns `TJ_OK` (0) or an error code, with `tj_strerror` for its message and, for a bad row, its line in `error_line`. A file can be read by several threads at once.

| function | does |
| --- | --- |
| `tj_open(path, &err)` | maps the file and indexes every frame |
| `tj_open_cached(path, index_path, &err)` | the same, reusing or saving the frame index at `index_path` |
| `tj_open_threads(path, index_path, threads, &err)` | the same, the index built on up to `threads` threads; `tj_open` and `tj_open_cached` use one |
| `tj_close(file)` | unmaps and frees |
| `tj_nframes`, `tj_ntruncated` | complete frames, and truncated ones dropped at the end |
| `tj_frame_info(file, i, ...)` | timestep, atom count, box (lo, hi, tilt rows), triclinic flag |
| `tj_frame_columns(file, i, buf, cap)` | the column names after `ITEM: ATOMS` |
| `tj_read(file, i, cols, n_cols, sort, out, rows, &line)` | columns as float64, by id if `sort` |
| `tj_read_int(...)` | the same as exact int64 |
| `tj_read_ids(file, i, cols, n_cols, ids, n_ids, out, &line)` | only the atoms with these ascending ids |
| `tj_read_positions(file, i, cols, n_cols, flags, ids, n_ids, out, rows, &line)` | real positions, converted while parsing; `flags`: `TJ_SCALED`, `TJ_SHIFT` (subtract the box origin); `ids` NULL for every atom |
| `tj_read_text(file, i, col, sort, out, width, rows, &longest, &line)` | one column as text, `width` bytes per row (a multiple of 8), NUL-padded; `TJ_EWIDTH` and the longest length when it does not fit |
| `tj_parse_f64(text, n, &value)` | parses one number the way atom values are parsed; 1 if it is one |
| `tj_simd(enable)` | SIMD scanner on (1) or off (0); -1 asks |
| `tj_error_line(file)` | the line of a malformed header found while indexing |

## Layout

    src/trajet.c          index pass and frame parser
    src/trajet.h          C API
    src/parse.h           float and integer parsers: SWAR digits, Clinger, Eisel–Lemire
    src/scan.h            row scanners: SIMD, and the scalar reference
    src/platform.h        file mapping and files, for POSIX and Windows
    src/pow5.h, pow5.py   128-bit powers of five for Eisel–Lemire, and their generator
    trajet/               the Python package: Universe, readers, data files, many files
    tests/                tests, dump generator, fuzzers; tests/lammps holds files LAMMPS wrote
    benchmark/            benchmark against MDAnalysis, ASE, OVITO and mdapy
    Porting/              moving from MDAnalysis, ASE, OVITO or a hand-written reader
    examples/             MSD, RDF and temperature from a dump
    scripts/              version bump, local checks, CI on a branch, release, zig wheels
    conda/                conda recipe
    setup.py              builds the C core for pip

## Citing

If trajet helps your research, please cite it: see [CITATION.cff](https://github.com/farismuhammad17/trajet/blob/main/CITATION.cff), or GitHub's "Cite this repository".

---

*This project is licensed under the MIT license. See [LICENSE](https://github.com/farismuhammad17/trajet/blob/main/LICENSE) for more information.*
