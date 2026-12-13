from __future__ import annotations

import ctypes
import sys
from pathlib import Path

import numpy as np

LIBRARY_NAMES = {'darwin': "_lammpsx.dylib", 'win32': "_lammpsx.dll", 'cygwin': "_lammpsx.dll"}

class LammpsxError(Exception):
    "Errors the C core reports"

def load_library() -> ctypes.CDLL:
    "Loads the core next to this file and declares its functions"
    path = Path(__file__).with_name(LIBRARY_NAMES.get(sys.platform, "_lammpsx.so"))
    if not path.exists():
        raise ImportError(f"lammpsx's C core is not built ({path} is missing): run make in the "
                          "source folder, or install with pip")
    lib = ctypes.CDLL(str(path))

    c_i64p = ctypes.POINTER(ctypes.c_int64)

    lib.lx_open.restype = ctypes.c_void_p
    lib.lx_open.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_int)]

    lib.lx_open_cached.restype = ctypes.c_void_p
    lib.lx_open_cached.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_int)]

    lib.lx_close.argtypes = [ctypes.c_void_p]

    lib.lx_nframes.restype = ctypes.c_int64
    lib.lx_nframes.argtypes = [ctypes.c_void_p]

    lib.lx_ntruncated.restype = ctypes.c_int64
    lib.lx_ntruncated.argtypes = [ctypes.c_void_p]

    lib.lx_frame_info.restype = ctypes.c_int
    lib.lx_frame_info.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int64,
        c_i64p,
        c_i64p,
        np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS"),
        ctypes.POINTER(ctypes.c_int),
    ]

    lib.lx_frame_columns.restype = ctypes.c_int64
    lib.lx_frame_columns.argtypes = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_char_p,
                                     ctypes.c_int64]

    lib.lx_read.restype = ctypes.c_int
    lib.lx_read.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int64,
        np.ctypeslib.ndpointer(np.int32, flags="C_CONTIGUOUS"),
        ctypes.c_int32,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_int64,
        c_i64p,
    ]

    lib.lx_read_int.restype = ctypes.c_int
    lib.lx_read_int.argtypes = lib.lx_read.argtypes

    lib.lx_read_ids.restype = ctypes.c_int
    lib.lx_read_ids.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int64,
        np.ctypeslib.ndpointer(np.int32, flags="C_CONTIGUOUS"),
        ctypes.c_int32,
        np.ctypeslib.ndpointer(np.int64, flags="C_CONTIGUOUS"),
        ctypes.c_int64,
        ctypes.c_void_p,
        c_i64p,
    ]

    lib.lx_read_positions.restype = ctypes.c_int
    lib.lx_read_positions.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int64,
        np.ctypeslib.ndpointer(np.int32, flags="C_CONTIGUOUS"),
        ctypes.c_int32,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_int64,
        ctypes.c_void_p,
        ctypes.c_int64,
        c_i64p,
    ]

    lib.lx_read_text.restype = ctypes.c_int
    lib.lx_read_text.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int64,
        ctypes.c_int32,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_int32,
        ctypes.c_int64,
        c_i64p,
        c_i64p,
    ]

    lib.lx_parse_f64.restype = ctypes.c_int
    lib.lx_parse_f64.argtypes = [ctypes.c_char_p, ctypes.c_int64, ctypes.POINTER(ctypes.c_double)]

    lib.lx_simd.restype = ctypes.c_int
    lib.lx_simd.argtypes = [ctypes.c_int]

    lib.lx_strerror.restype = ctypes.c_char_p
    lib.lx_strerror.argtypes = [ctypes.c_int]

    return lib

lib = load_library()

def check(code: int, where: str = "") -> None:
    if code != 0:
        message = lib.lx_strerror(code).decode()
        raise LammpsxError(f"{message}{where}")
