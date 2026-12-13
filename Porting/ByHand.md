# Porting from a hand-written reader

Scripts often read dumps with `numpy.loadtxt`, pandas or a loop over lines, skipping the 9 header lines of each frame. lammpsx does the same job in one call, sorted by id, and checks every frame.

```python
# before: one frame, fixed header, rows in file order
rows = np.loadtxt("run.lammpstrj", skiprows=9, max_rows=n_atoms)
xyz = rows[np.argsort(rows[:, 0]), 2:5]

# after: every frame
import lammpsx
u = lammpsx.Universe("run.lammpstrj", absolute_coordinates=True)
xyz = u.trajectory.timeseries()                     # (frames, atoms, 3)
table = u.trajectory.read_columns(0, ["id", "type", "x", "y", "z", "c_pe"])
ids = u.trajectory.read_columns(0, ["id"], dtype=np.int64)
```

- `read_columns(frame, names)` gives any columns of a frame as float64, sorted by id; `dtype=np.int64` reads integer columns exactly.
- `u.trajectory.read_text(frame, name)` reads a text column (`element`, type labels).
- lammpsx finds each frame's header itself, so atom counts may change between frames and `ITEM: UNITS` or `ITEM: TIME` lines need no special handling.
- Numbers are exactly what `strtod` gives, the same as `float()` or `numpy.loadtxt`.
- `absolute_coordinates=True` keeps positions as written; without it they are shifted so the box starts at 0, as in MDAnalysis.
