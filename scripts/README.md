# scripts

Helpers for working on trajet and releasing it. Run them from anywhere in the repository; each prints its options with `-h`. `wheels.sh` and `release.sh` need the GitHub CLI, `gh`, logged in.

## version.sh

```bash
scripts/version.sh            # what each file says now
scripts/version.sh 1.2.0      # sets 1.2.0, released today
```

The version is written in three places, and this sets all of them: `__version__` in `trajet/__init__.py` (what `pyproject.toml`, the release and PyPI use), `version` and `date-released` in `CITATION.cff` (what Zenodo reads), and the first line of `CHANGELOG.txt`. A changelog with no version heading gets one added. Setting the same version again only moves the release date to today.

`conda/recipe.yaml` is left alone: conda-forge keeps its own copy of the recipe, and its bot follows PyPI.

## check.sh

```bash
scripts/check.sh              # tests and fuzzers, with gcc and with clang
scripts/check.sh -q           # tests only
```

What a change must pass before it is pushed: `make test` (with the SIMD and the scalar scanner) and `make fuzz`, once with gcc and once with clang, which build the SIMD code differently. It stops at the first failure, uses `.venv`'s Python when there is one, and leaves the default build behind.

Both compilers here build for Linux. clang in WSL is not a Windows build; only `wheels.sh` shows what Windows gets.

## wheels.sh

```bash
scripts/wheels.sh                                       # the current branch, and wait for it
scripts/wheels.sh -b wip-1.2.0                          # another branch
scripts/wheels.sh -d dist/ci                            # then download every wheel into dist/ci
scripts/wheels.sh -d dist/ci -a wheels-windows-11-arm   # only that one
scripts/wheels.sh -n                                    # start it and return
```

Runs the wheels workflow on a pushed branch: every wheel built and tested on Linux, macOS and Windows (x64 and ARM64), the sdist, and the fuzzers on x86-64 and arm64. It never makes a release; only a push to `main` starting with "v" does. It builds what GitHub has, so it says when your branch differs from origin's or has uncommitted changes. It prints the run's link, then `passed` or `failed`.

To try a Windows wheel, download it straight into a Windows folder, such as `-d /mnt/c/Users/NAME/trajet-test` from WSL, and install it with pip in a Python of the same architecture (`python -VV` ends in `(ARM64)` or `(AMD64)`).

## make/

```bash
scripts/make/win-arm.sh                 # one wheel, into dist/
scripts/make/win-arm.sh -o dist/zig     # into another folder
scripts/make/all.sh                     # all eight
```

Builds wheels for other systems on your own machine, in seconds, with [zig](https://ziglang.org) as a cross-compiler: `pip install -e ".[dev]"` brings it in, as the `ziglang` package. One script per wheel CI makes:

| script | wheel |
|---|---|
| `linux-x86.sh`, `linux-arm.sh` | Linux with glibc 2.17 or later (manylinux2014), x86-64 and ARM64 |
| `musl-x86.sh`, `musl-arm.sh` | Alpine and other musl Linux (musllinux_1_2) |
| `win-x86.sh`, `win-arm.sh` | Windows x64 and ARM64 |
| `macos-x86.sh`, `macos-arm.sh` | macOS Intel (10.13 or later) and Apple silicon (11 or later) |

Each passes its zig target, `sys.platform` and wheel tag to `make/wheel.sh`, which builds with `python -m build` and `CC` set to zig. A wheel is only tested once it's installed and `tests/run_tests.py` passes on its own system, so for a release CI's wheels are still the ones that go out; these are for trying a build quickly, or on a system CI doesn't have.

Two differences from CI's wheels, with the same compiler underneath (clang): the Windows DLLs use the MinGW runtime headers against the system's UCRT, and the musl libraries name their C library `libc.so`, which musl's loader maps to itself.

## release.sh

```bash
scripts/release.sh wip-1.2.0
scripts/release.sh -f wip-1.2.0     # without the CI check
```

Puts a tested branch on `main` as one commit whose message is `CHANGELOG.txt`. That message starts with the version, such as `v1.2.0`, so pushing it makes the draft release. First it checks that:

- your working tree has no uncommitted changes;
- the branch is pushed, and the same here as on origin;
- the branch's last CI run passed, on exactly that commit (`-f` skips this);
- the changelog's first line is the version in `__version__`;
- that version isn't released yet.

It sets today as the release date and commits, but doesn't push. Then:

1. `git push`: CI builds everything again and makes the draft release with every wheel and the sdist.
2. On GitHub, open the draft, paste in `CHANGELOG.txt` if you like, and publish it. Publishing uploads to PyPI, and Zenodo archives it.
3. Delete the branch: `git branch -D BRANCH && git push origin --delete BRANCH`.
