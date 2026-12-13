# Porting to lammpsx

How to move a script that reads LAMMPS dumps with another library over to lammpsx, and where the numbers come out different. Every claim here was checked by reading the same files with both libraries.

| From | Guide | In short |
| --- | --- | --- |
| MDAnalysis | [MDAnalysis.md](MDAnalysis.md) | Same API: change the import. Values are float64 and exact |
| ASE | [ASE.md](ASE.md) | One `Universe` in place of a list of `Atoms`; velocities stay in LAMMPS units |
| OVITO | [OVITO.md](OVITO.md) | Arrays in place of a pipeline; pass `absolute_coordinates=True` for OVITO's positions |
| By hand (`numpy.loadtxt`, pandas, your own loop) | [ByHand.md](ByHand.md) | One call per array, sorted by id |

lammpsx only reads. Where a script analyses as well as reads, the guides show how to keep the analysis in the old library and give it lammpsx's arrays.
