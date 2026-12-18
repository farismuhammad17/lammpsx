# Using trajet With Your Existing Analysis Stack

Since trajet is a high-speed reader focussed only on solving the file parsing bottleneck, it does not come with all the extra tooling MDAnalysis or similar libraries offer. This does not mean you have to give up the analysis tools, Einstein MSD routines, RDF calculators, or GUI modifiers you already rely on. Parse the trajectory once with trajet, then pass the NumPy arrays directly into your existing library in memory.

The following is a list of examples of how to integrate trajet with your existing analysis stack.

## 1. MDAnalysis

Keep your entire MDAnalysis.analysis pipeline (EinsteinMSD, InterRDF, HydrogenBondAnalysis, complex selections) while bypassing MDAnalysis's text parser by passing the output of trajet to MDAnalysis via MemoryReader.

```py
import trajet
import MDAnalysis as mda
from MDAnalysis.coordinates.memory import MemoryReader

# Parse in trajet
fast_u = trajet.Universe("system.data", "run.lammpstrj")
xyz = fast_u.trajectory.timeseries()
dims = [ts.dimensions.copy() for ts in fast_u.trajectory]

# Wrap in memory with zero text-parsing overhead
u = mda.Universe("system.data", xyz, format=MemoryReader, dimensions=dims)

# Run any standard MDAnalysis routine as usual:
# from MDAnalysis.analysis.msd import EinsteinMSD
# msd = EinsteinMSD(u, select="type 2", msd_type="xyz", fft=True).run()
```

*For trajectories larger than RAM, pass a disk-backed np.lib.format.open_memmap array to timeseries(out=...) and pass that memmap straight into MemoryReader.*

## 2. OVITO

Feed trajet coordinates and cell vectors directly into OVITO's Python modifiers (Common Neighbor Analysis, Wigner–Seitz defect analysis, Voronoi, DXA):

```py
import numpy as np
import trajet
from ovito.data import DataCollection, SimulationCell, Particles
from ovito.modifiers import CommonNeighborAnalysisModifier

u = trajet.Universe("run.lammpstrj")
ts = u.trajectory[0]

data = DataCollection()
particles = data.create_particles(count=u.atoms.n_atoms)
particles.create_property("Position", data=ts.positions)
particles.create_property("Particle Type", data=u.atoms.types)

lx, ly, lz, _, _, _ = ts.dimensions
cell = SimulationCell(pbc=(True, True, True))
cell[:, :3] = np.diag([lx, ly, lz])
data.objects.append(cell)

data.apply(CommonNeighborAnalysisModifier())
```

## 3. ASE 

Construct ase.Atoms objects directly from trajet frames for neighbor lists, RDFs, or ML-potential evaluation:

```py
import trajet
from ase import Atoms

u = trajet.Universe("run.lammpstrj")
traj = [
    Atoms(
        numbers=u.atoms.types,
        positions=ts.positions,
        cell=ts.dimensions[:3],
        pbc=True,
    )
    for ts in u.trajectory
]
```

## 4. mdapy

Pass parsed coordinates and simulation box bounds directly into mdapy.System to use its spatial analysis and descriptor functions:

```py
import numpy as np
import trajet
import mdapy as mp

u = trajet.Universe("run.lammpstrj")
ts = u.trajectory[0]
lx, ly, lz, _, _, _ = ts.dimensions
box = np.array([[0.0, lx], [0.0, ly], [0.0, lz]])

system = mp.System(pos=ts.positions, box=box, type_list=u.atoms.types)
```
