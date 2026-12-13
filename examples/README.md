# Examples

Short analyses of the Lennard-Jones melt dumps the benchmark uses, to show what lammpsx is for. Make a dump first, then run any script with its size (10 MB by default):

```bash
cd benchmark && make 10mb && cd ..
python3 examples/msd.py 10mb
```

| script | what it does |
| --- | --- |
| `quickstart.py` | opens a dump, selects atoms, walks through the frames, MDAnalysis style |
| `msd.py` | mean squared displacement and the diffusion coefficient, from unwrapped positions read with one `timeseries()` call |
| `rdf.py` | radial distribution function g(r), with minimum-image distances |
| `temperature.py` | kinetic temperature of every frame from the velocities, next to what LAMMPS logged |

Each script names its MDAnalysis equivalent at the top. Units are LJ: lengths in sigma, times in tau.
