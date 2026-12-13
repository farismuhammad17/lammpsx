# Porting from ASE

ASE reads a dump into one `Atoms` per frame. lammpsx gives a `Universe` whose trajectory moves between frames, and whole-trajectory arrays in one call.

```python
from ase.io import read                                       # before
frames = read("run.lammpstrj", index=":", format="lammps-dump-text")
xyz = np.stack([atoms.get_positions() for atoms in frames])

import lammpsx                                                # after
u = lammpsx.Universe("run.lammpstrj", absolute_coordinates=True)
xyz = u.trajectory.timeseries()                               # (frames, atoms, 3)
```

| ASE | lammpsx |
| --- | --- |
| `read(path, index=":", format="lammps-dump-text")` | `u = lammpsx.Universe(path)`, then `u.trajectory` |
| `atoms = frames[i]` | `ts = u.trajectory[i]` |
| `atoms.get_positions()` | `ts.positions` (see Positions below) |
| `atoms.get_velocities()` | `ts.velocities`, in the dump's units (see Units) |
| `atoms.get_forces()` | `ts.forces` |
| `atoms.cell.cellpar()` | `ts.dimensions` |
| `atoms.get_celldisp()` | the box origin: `xlo ylo zlo` |
| `atoms.info["timestep"]` | `ts.data["step"]` |
| `atoms.arrays["type"]`, `atoms.numbers` | `u.atoms.types` (strings, as in MDAnalysis) |
| `atoms.get_initial_charges()` | `ts.data["q"]` with `additional_columns=["q"]` |

Both sort atoms by id.

## Positions

For `x y z` columns ASE keeps LAMMPS's positions, and for `xs ys zs` it measures from the box corner. lammpsx shifts both so the box starts at 0, as MDAnalysis does; `absolute_coordinates=True` gives LAMMPS's positions for every column type, which equals ASE's for `x y z`. ASE ignores image flags; `unwrap_images=True` unwraps with LAMMPS's own formula.

## Units

ASE converts velocities from the dump's units (`metal` unless told otherwise) into its own; lammpsx keeps the numbers in the file. For a `metal` dump:

```python
import ase.units
atoms.get_velocities() * 1000 * ase.units.fs      # == ts.velocities, in A/ps
```

Positions and forces are the same in both.

## Keeping ASE for analysis

Build an `Atoms` from a lammpsx frame when you need ASE's tools:

```python
from ase import Atoms

ts = u.trajectory[10]
atoms = Atoms(numbers=u.atoms.types.astype(int), positions=ts.positions,
              cell=ts.dimensions, pbc=True)
```
