# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

from __future__ import annotations

import numpy as np

def write_dump(
    path,
    n_frames=3,
    n_atoms=100,
    columns=("id", "type", "x", "y", "z"),
    triclinic=False,
    shuffle=True,
    id_gaps=False,
    varying_atoms=False,
    extra_items=False,
    crlf=False,
    truncate_last=False,
    no_final_newline=False,
    seed=0,
) -> list[dict]:
    "Writes a synthetic dump with the asked-for quirks; returns what a reader must get back"
    rng = np.random.default_rng(seed)
    nl = "\r\n" if crlf else "\n"
    truth = []
    out = []

    for frame in range(n_frames):
        n = n_atoms + (rng.integers(-5, 6) if varying_atoms else 0)
        ids = np.arange(1, n + 1)
        if id_gaps:
            ids = np.sort(rng.choice(np.arange(1, 5 * n), size=n, replace=False))

        data = {}
        for column in columns:
            if column == "id":
                data[column] = ids.astype(float)
            elif column == "type":
                data[column] = rng.integers(1, 4, size=n).astype(float)
            elif column in ("ix", "iy", "iz"):
                data[column] = rng.integers(-3, 4, size=n).astype(float)
            else:
                data[column] = np.round(rng.uniform(-50, 50, size=n), 6)

        table = np.column_stack([data[column] for column in columns])
        truth.append({
            'timestep': frame * 1000,
            'n_atoms': n,
            'table': table,
            'columns': list(columns)
        })

        order = rng.permutation(n) if shuffle else np.arange(n)
        if extra_items:
            out.append(f"ITEM: UNITS{nl}metal{nl}ITEM: TIME{nl}{frame * 0.5}{nl}")
        out.append(f"ITEM: TIMESTEP{nl}{frame * 1000}{nl}ITEM: NUMBER OF ATOMS{nl}{n}{nl}")

        if triclinic:
            out.append(f"ITEM: BOX BOUNDS xy xz yz pp pp pp{nl}")
            for lo, hi, tilt in [(-1.5, 51.5, 0.25), (-2.0, 52.0, -0.5), (0.0, 50.0, 0.125)]:
                out.append(f"{lo} {hi} {tilt}{nl}")
        else:
            out.append(f"ITEM: BOX BOUNDS pp pp pp{nl}")
            for lo, hi in [(0.0, 50.0), (0.0, 50.0), (-25.0, 25.0)]:
                out.append(f"{lo:.16e} {hi:.16e}{nl}")

        out.append("ITEM: ATOMS " + " ".join(columns) + " " + nl)
        for row in order:
            values = []
            for column, value in zip(columns, table[row]):
                is_int = column in ("id", "type", "ix", "iy", "iz")
                values.append(str(int(value)) if is_int else repr(float(value)))
            out.append(" ".join(values) + nl)

    text = "".join(out)
    if truncate_last:
        text = text[: len(text) - 40]
        truth = truth[:-1]
    if no_final_newline:
        text = text.rstrip("\r\n")

    with open(path, "w", newline="") as f:
        f.write(text)

    return truth
