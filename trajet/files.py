# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

from __future__ import annotations

import ctypes
import glob
import os
import re
import warnings
from pathlib import Path

import numpy as np

from trajet._lib import TrajetError, check, lib

TJ_EROW = 7
TJ_EID = 8
TJ_EMISSING = 10
TJ_EWIDTH = 11

def default_threads() -> int:
    "TRAJET_NUM_THREADS, else the cores this process may use"
    value = os.environ.get("TRAJET_NUM_THREADS")
    if value:
        if not value.isdigit() or int(value) < 1:
            raise ValueError(f"TRAJET_NUM_THREADS must be a whole number >= 1, not {value!r}")
        return int(value)

    if hasattr(os, "process_cpu_count"):
        return os.process_cpu_count() or 1
    if hasattr(os, "sched_getaffinity"):
        return len(os.sched_getaffinity(0)) or 1
    return os.cpu_count() or 1

def index_path(filename: str) -> str:
    "Hidden index file next to the dump"
    path = Path(filename)
    return str(path.with_name(f".{path.name}_trajet.idx"))

def natural_key(path: str) -> list:
    "dump.2 before dump.10"
    return [int(piece) if piece.isdigit() else piece for piece in re.split(r"(\d+)", path)]

def is_pattern(path: str) -> bool:
    return not os.path.exists(path) and ("*" in path or "%" in path)

class DumpFiles:
    """
    One trajectory from a file, a list of files, or a pattern (* timestep, % processor).
    Each frame is a list of parts, (file number, frame in that file): several when it is
    spread over processor files.
    """

    def __init__(self, spec, cache_index: bool):
        self.filenames = []
        self.frames = []
        self.truncated = 0
        self._handles = []
        self._cache_index = cache_index

        items = list(spec) if isinstance(spec, (list, tuple)) else [spec]
        if not items:
            raise ValueError("no dump files given")
        try:
            for item in items:
                self.frames += self._expand(os.fspath(item))
        except BaseException:
            self.close()
            raise

        if len(items) > 1:
            self._warn_repeats()

    def close(self) -> None:
        for handle in self._handles:
            if handle:
                lib.tj_close(handle)
        self._handles = []

    @property
    def multiple(self) -> bool:
        return len(self.filenames) > 1

    def single(self, index: int) -> tuple | None:
        "(handle, local frame) if the frame is in one file"
        parts = self.frames[index]
        if len(parts) != 1:
            return None
        file, local = parts[0]
        return self._handles[file], local

    def where(self, index: int, file: int | None = None, line: int = 0) -> str:
        name = f"{self.filenames[file]}, " if file is not None and self.multiple else ""
        at = f", line {line}" if line else ""
        return f" ({name}frame {index}{at})"

    def columns(self, index: int) -> list[str]:
        file, local = self.frames[index][0]
        return self._columns(file, local)

    def info(self, index: int) -> tuple:
        parts = self.frames[index]
        step, n_atoms, box, triclinic = self._info(*parts[0], index)
        for file, local in parts[1:]:
            n_atoms += self._info(file, local, index)[1]
        return step, n_atoms, box.reshape(3, 3), triclinic

    def read(self, index: int, cols: np.ndarray, dtype: np.dtype, out: np.ndarray) -> np.ndarray:
        "Columns of a frame, sorted by id"
        one = self.single(index)
        if one:
            self._read_part(*one, self.frames[index][0][0], index, cols, dtype, 1, out)
            return out

        values, _ = self._gather(index, lambda file, local, n: self._read_part(
            self._handles[file], local, file, index, cols, dtype, 0,
            np.empty((n, len(cols)), dtype=dtype)))
        out[:] = values
        return out

    def read_ids(self, index: int, cols: np.ndarray, ids: np.ndarray,
                 out: np.ndarray) -> np.ndarray:
        "Columns of only these atoms; ids ascending"
        one = self.single(index)
        if one:
            handle, local = one
            error_line = ctypes.c_int64()
            code = lib.tj_read_ids(handle, local, cols, len(cols), ids, len(ids), out.ctypes.data,
                                   error_line)
            check(code, self.where(index, self.frames[index][0][0], error_line.value))
            return out

        values, all_ids = self.read_merged(index, cols)
        at = np.searchsorted(all_ids, ids)
        found = at < len(all_ids)
        found[found] = all_ids[at[found]] == ids[found]
        if not np.all(found):
            check(TJ_EMISSING, self.where(index))
        repeated = (at + 1 < len(all_ids)) & (all_ids[np.minimum(at + 1, len(all_ids) - 1)] == ids)
        if np.any(repeated):
            check(TJ_EID, self.where(index))

        out[:] = values[at]
        return out

    def read_merged(self, index: int, cols: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        columns = self.columns(index)
        if "id" not in columns:
            raise TrajetError(lib.tj_strerror(TJ_EMISSING).decode() + self.where(index))

        return self._gather(index, lambda file, local, n: self._read_part(
            self._handles[file], local, file, index, cols, np.dtype(np.float64), 0,
            np.empty((n, len(cols)), dtype=np.float64)))

    def read_text(self, index: int, col: int) -> np.ndarray:
        one = self.single(index)
        if one:
            raw = self._read_text_part(*one, self.frames[index][0][0], index, col, 1)
        else:
            raw, _ = self._gather(index, lambda file, local, n: self._read_text_part(
                self._handles[file], local, file, index, col, 0))

        return np.char.decode(raw, "utf-8")

    def _read_part(self, handle, local: int, file: int, index: int, cols: np.ndarray,
                   dtype: np.dtype, sort: int, out: np.ndarray) -> np.ndarray:
        read = lib.tj_read_int if dtype == np.int64 else lib.tj_read
        error_line = ctypes.c_int64()
        code = read(handle, local, cols, len(cols), sort, out.ctypes.data, out.shape[0],
                    error_line)
        check(code, self.where(index, file, error_line.value))
        return out

    def _read_text_part(self, handle, local: int, file: int, index: int, col: int,
                        sort: int) -> np.ndarray:
        n_atoms = self._info(file, local, index)[1]
        width = 16
        while True:     # widened until the longest value fits
            out = np.zeros(max(n_atoms, 1), dtype=f"S{width}")
            longest = ctypes.c_int64()
            error_line = ctypes.c_int64()
            code = lib.tj_read_text(handle, local, col, sort, out.ctypes.data, width, n_atoms,
                                    longest, error_line)
            if code == TJ_EWIDTH and longest.value > width:
                width = (longest.value + 7) // 8 * 8
                continue

            check(code, self.where(index, file, error_line.value))
            return out[:n_atoms]

    def _gather(self, index: int, read_part) -> tuple[np.ndarray, np.ndarray | None]:
        "Reads every part and sorts the rows by id"
        columns = self.columns(index)
        id_col = np.array([columns.index("id")], dtype=np.int32) if "id" in columns else None
        values, ids = [], []
        for file, local in self.frames[index]:
            n_atoms = self._info(file, local, index)[1]
            values.append(read_part(file, local, n_atoms))
            if id_col is not None:
                part_ids = np.empty((n_atoms, 1), dtype=np.int64)
                self._read_part(self._handles[file], local, file, index, id_col,
                                np.dtype(np.int64), 0, part_ids)
                ids.append(part_ids[:, 0])

        values = np.concatenate(values)
        if id_col is None:
            return values, None

        ids = np.concatenate(ids)
        order = np.argsort(ids, kind="stable")
        return values[order], ids[order]

    def _open(self, path: str) -> int:
        err = ctypes.c_int()
        cache = os.fsencode(index_path(path)) if self._cache_index else None
        handle = lib.tj_open_threads(os.fsencode(path), cache, default_threads(),
                                     ctypes.byref(err))
        if not handle:
            check(err.value or 1, f" ({path})")

        self._handles.append(handle)
        self.filenames.append(path)
        self.truncated += lib.tj_ntruncated(handle)
        return len(self._handles) - 1

    def _info(self, file: int, local: int, index: int | None = None) -> tuple:
        timestep = ctypes.c_int64()
        n_atoms = ctypes.c_int64()
        box = np.zeros(9, dtype=np.float64)
        triclinic = ctypes.c_int()
        check(lib.tj_frame_info(self._handles[file], local, timestep, n_atoms, box, triclinic),
              self.where(index, file) if index is not None else f" ({self.filenames[file]})")
        return timestep.value, n_atoms.value, box, bool(triclinic.value)

    def _columns(self, file: int, local: int) -> list[str]:
        handle = self._handles[file]
        need = lib.tj_frame_columns(handle, local, None, 0)
        if need < 0:
            check(-need)

        buf = ctypes.create_string_buffer(int(need))
        lib.tj_frame_columns(handle, local, buf, need)
        return buf.value.decode().split()

    def _expand(self, path: str) -> list[list[tuple[int, int]]]:
        if not is_pattern(path):
            file = self._open(path)
            return [[(file, local)] for local in range(lib.tj_nframes(self._handles[file]))]

        streams = []
        for proc, paths in sorted(self._match(path).items()):
            frames = []
            for name in paths:
                file = self._open(name)
                for local in range(lib.tj_nframes(self._handles[file])):
                    frames.append((self._info(file, local)[0], file, local))

            frames.sort(key=lambda frame: frame[0])
            for a, b in zip(frames, frames[1:]):
                if a[0] == b[0]:
                    raise TrajetError(f"timestep {a[0]} is in {self.filenames[a[1]]} and "
                                       f"{self.filenames[b[1]]}: a pattern must give each "
                                       f"timestep once; pass a list of files to choose")
            streams.append([(file, local) for _, file, local in frames])

        if len(streams) == 1:
            return [[part] for part in streams[0]]
        return self._merge(path, streams)

    def _match(self, path: str) -> dict[int, list[str]]:
        "Matching files by processor number"
        names = sorted(glob.glob(path.replace("%", "*")), key=natural_key)
        if not names:
            raise TrajetError(f"no files match {path}")
        if "%" not in path:
            return {0: names}

        regex = "".join(r"(\d+)" if c == "%" else ".*" if c == "*" else re.escape(c) for c in path)
        groups = {}
        for name in names:
            match = re.fullmatch(regex, name)
            if match:
                groups.setdefault(int(match.group(1)), []).append(name)
        if not groups:
            raise TrajetError(f"no files match {path}")
        return groups

    def _merge(self, path: str, streams: list) -> list[list[tuple[int, int]]]:
        "Frame k is the k-th frame of every processor file; a missing last frame is dropped"
        n_frames = min(len(stream) for stream in streams)
        longest = max(len(stream) for stream in streams)
        if n_frames != longest:
            if self.truncated == 0:
                raise TrajetError(f"the files of {path} hold different numbers of frames "
                                   f"({n_frames} to {longest}): the set is incomplete")
            self.truncated += longest - n_frames

        frames = []
        for k in range(n_frames):
            parts = [stream[k] for stream in streams]
            first = parts[0]
            step, _, box, triclinic = self._info(*first)
            columns = self._columns(*first)
            for part in parts[1:]:
                other_step, _, other_box, other_triclinic = self._info(*part)
                problem = None
                if other_step != step:
                    problem = f"timestep {other_step}, not {step}"
                elif self._columns(*part) != columns:
                    problem = "other columns"
                elif other_box.tobytes() != box.tobytes() or other_triclinic != triclinic:
                    problem = "another box"
                if problem:
                    raise TrajetError(f"frame {k} of {self.filenames[part[0]]} has {problem} "
                                       f"than {self.filenames[first[0]]}: processor files "
                                       f"must match frame by frame")
            frames.append(parts)
        return frames

    def _warn_repeats(self) -> None:
        seen = {}
        for parts in self.frames:
            file, local = parts[0]
            step = self._info(file, local)[0]
            if step in seen:
                warnings.warn(f"timestep {step} is in both {self.filenames[seen[step]]} and "
                              f"{self.filenames[file]}; both frames are kept, in the order given")
            else:
                seen[step] = file
