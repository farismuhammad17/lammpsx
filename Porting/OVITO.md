# Porting from OVITO

OVITO reads a dump through a pipeline, evaluated once per frame. lammpsx gives arrays directly, and the whole trajectory in one call parsed on every core.

```python
from ovito.io import import_file                              # before
pipeline = import_file("run.lammpstrj", sort_particles=True)
xyz = np.stack([pipeline.compute(i).particles.positions
                for i in range(pipeline.source.num_frames)])

import lammpsx                                                # after
u = lammpsx.Universe("run.lammpstrj", absolute_coordinates=True)
xyz = u.trajectory.timeseries()
```

| OVITO | lammpsx |
| --- | --- |
| `import_file(path)` | `u = lammpsx.Universe(path)` |
| `pipeline.source.num_frames` | `len(u.trajectory)` |
| `data = pipeline.compute(i)` | `ts = u.trajectory[i]` |
| `data.particles.positions` | `ts.positions` |
| `data.particles["Velocity"]`, `["Force"]` | `ts.velocities`, `ts.forces` |
| `data.particles.identifiers` | `u.atoms.ids` |
| `data.particles["Particle Type"]` | `u.atoms.types` (strings) |
| `data.particles["Periodic Image"]` | `ts.data["ix"]`, `["iy"]`, `["iz"]` with `additional_columns` |
| `data.particles["Charge"]`, any other column | `ts.data["q"]` with `additional_columns=["q"]` |
| `data.cell[:, :3]`, `data.cell[:, 3]` | `ts.dimensions`; the origin is `xlo ylo zlo` |
| `data.attributes["Timestep"]` | `ts.data["step"]` |
| `UnwrapTrajectoriesModifier()` | `unwrap_images=True` (uses the image flags; same result) |
| `import_file("dump.*.lammpstrj")` | `lammpsx.Universe("dump.*.lammpstrj")` |

## Differences

- **Order.** OVITO keeps the file's row order unless `sort_particles=True`; lammpsx always sorts by id.
- **Positions.** OVITO keeps LAMMPS's positions (scaled ones converted to them); lammpsx shifts them so the box starts at 0, as MDAnalysis does. `absolute_coordinates=True` gives OVITO's numbers, bit for bit.
- **Type names.** OVITO numbers types and keeps labels as type names; lammpsx gives `atoms.types` as strings, labels included.
- **Modifiers.** lammpsx has none. Read with lammpsx and analyse with numpy, or keep OVITO's pipeline for analysis.
