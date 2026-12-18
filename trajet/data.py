# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

from __future__ import annotations

import numpy as np

# Atoms columns per style, in MDAnalysis's names
ATOM_STYLES = {
    "atomic":    "id type x y z",
    "charge":    "id type charge x y z",
    "bond":      "id resid type x y z",
    "angle":     "id resid type x y z",
    "molecular": "id resid type x y z",
    "full":      "id resid type charge x y z",
    "sphere":    "id type diameter density x y z",
    "ellipsoid": "id type ellipsoidflag density x y z",
    "body":      "id type bodyflag mass x y z",
    "peri":      "id type volume density x y z",
    "dipole":    "id type charge x y z mux muy muz",
}

CONNECTIONS = {"Bonds": 2, "Angles": 3, "Dihedrals": 4, "Impropers": 4}

def style_fields(atom_style: str | None, comment: str | None, n_fields: int) -> list[str]:
    "Atoms columns: atom_style, else the Atoms # style comment, else the field count"
    if atom_style:
        fields = ATOM_STYLES.get(atom_style.strip(), atom_style).split()
        missing = [name for name in ("id", "type", "x", "y", "z") if name not in fields]
        if missing:
            raise ValueError(f"atom_style string missing required field(s): {', '.join(missing)}")
        return fields

    if comment:
        if comment not in ATOM_STYLES:
            raise ValueError(f"atom style {comment!r} is not one trajet knows; give its columns "
                             f"with atom_style, e.g. atom_style='id resid type charge x y z'")
        return ATOM_STYLES[comment].split()

    if n_fields in (5, 8):
        return ATOM_STYLES["atomic"].split()
    if n_fields in (7, 10):
        return ATOM_STYLES["full"].split()
    return ATOM_STYLES["molecular"].split()

def sections_of(path: str) -> tuple[dict, dict, dict]:
    "(header, sections, section comments), comments removed"
    header, sections, comments = {}, {}, {}
    current = None
    with open(path) as f:
        f.readline()
        for line in f:
            text, _, comment = line.partition("#")
            fields = text.split()
            if not fields:
                continue

            if fields[0][0].isalpha():
                current = " ".join(fields)
                sections[current] = []
                comments[current] = comment.strip() or None
                continue
            if current is None:
                words = [word for word in fields if word[0].isalpha()]
                numbers = fields[:len(fields) - len(words)]
                header[" ".join(words)] = numbers
                continue
            sections[current].append(fields)

    return header, sections, comments

def read_data(path: str, atom_style: str | None = None) -> dict:
    "Topology and the one frame of a data file, sorted by id, as a dict"
    header, sections, comments = sections_of(path)
    if "Atoms" not in sections:
        raise ValueError(f"data file {path} has no Atoms section")
    rows = sections["Atoms"]
    if not rows:
        raise ValueError(f"data file {path} has no atoms")

    fields = style_fields(atom_style, comments["Atoms"], len(rows[0]))
    width = len(fields)
    if any(len(row) not in (width, width + 3) for row in rows):
        raise ValueError(f"Atoms rows of {path} do not all have {width} values (or {width + 3} "
                         f"with image flags) for atom style {' '.join(fields)!r}; give "
                         f"atom_style to say which columns there are")

    table = np.array([row[:width] for row in rows], dtype=object)
    column = lambda name: table[:, fields.index(name)]
    ids = np.array([int(v) for v in column("id")], dtype=np.int64)
    order = np.argsort(ids, kind="stable")
    if len(np.unique(ids)) != len(ids):
        raise ValueError(f"data file {path} repeats an atom id")

    data = {'ids': ids[order], 'types': column("type").astype(str)[order]}
    data['resids'] = None
    if "resid" in fields:
        data['resids'] = np.array([int(v) for v in column("resid")], dtype=np.int64)[order]
    data['charges'] = None
    if "charge" in fields:
        data['charges'] = np.array([float(v) for v in column("charge")])[order]
    positions = np.array([[float(row[fields.index(c)]) for c in "xyz"] for row in rows])
    data['positions'] = positions[order]
    data['images'] = None
    if all(len(row) == width + 3 for row in rows):
        data['images'] = np.array([[int(v) for v in row[width:]] for row in rows],
                                  dtype=np.int64)[order]

    data['masses'] = masses_by_type(sections, data['types'], path)
    data['velocities'] = None
    if "Velocities" in sections:
        velocities = {int(row[0]): [float(v) for v in row[1:4]] for row in sections["Velocities"]}
        if set(velocities) != set(data['ids'].tolist()):
            raise ValueError(f"the Velocities of {path} are not for exactly its atoms")
        data['velocities'] = np.array([velocities[i] for i in data['ids'].tolist()])

    data['box'], data['triclinic'] = box_of(header, path)

    index_of = {atom_id: k for k, atom_id in enumerate(data['ids'].tolist())}
    for name, size in CONNECTIONS.items():
        entries = sections.get(name, [])
        try:
            indices = np.array([[index_of[int(v)] for v in row[2:2 + size]] for row in entries],
                               dtype=np.int64).reshape(-1, size)
        except KeyError as e:
            raise ValueError(f"{name} of {path} name atom {e.args[0]}, which is not in Atoms")
        types = np.array([row[1] for row in entries], dtype=str)
        data[name.lower()] = (indices, types)

    return data

def masses_by_type(sections: dict, types: np.ndarray, path: str) -> np.ndarray | None:
    if "Masses" not in sections:
        return None

    masses = {row[0]: float(row[1]) for row in sections["Masses"]}
    labels = {row[0]: row[1] for row in sections.get("Atom Type Labels", [])}
    masses.update({labels[t]: m for t, m in list(masses.items()) if t in labels})

    missing = sorted(set(types) - set(masses))
    if missing:
        raise ValueError(f"data file {path} gives no mass for atom type {missing[0]}")
    return np.array([masses[t] for t in types])

def box_of(header: dict, path: str) -> tuple[np.ndarray, bool]:
    box = np.zeros((3, 3))
    for row, key in enumerate(("xlo xhi", "ylo yhi", "zlo zhi")):
        if key not in header:
            raise ValueError(f"data file {path} has no {key} line")
        box[row, :2] = [float(v) for v in header[key]]

    triclinic = "xy xz yz" in header
    if triclinic:
        box[:, 2] = [float(v) for v in header["xy xz yz"]]
    return box, triclinic
