"Runs test_lammpsx.py with the SIMD scanner, then with LAMMPSX_SIMD=0."
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

TESTS = Path(__file__).with_name("test_lammpsx.py")

def main() -> int:
    for simd in ("1", "0"):
        print(f"== row scanner: {'SIMD' if simd == '1' else 'scalar'}", flush=True)
        env = dict(os.environ, LAMMPSX_SIMD=simd)
        code = subprocess.run([sys.executable, str(TESTS)], env=env).returncode
        if code:
            return code
    return 0

if __name__ == "__main__":
    sys.exit(main())
