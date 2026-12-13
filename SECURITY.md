# Security

lammpsx is a C parser that reads files other people wrote, so a malformed file should only ever give an error, never a crash, a hang or a read outside the file. If you find one that does, please report it privately rather than in a public issue.

## Reporting

Use GitHub's private reporting: [report a vulnerability](https://github.com/farismuhammad17/lammpsx/security/advisories/new). Only the maintainer sees it.

Please include:

- the lammpsx version, OS, CPU and Python version;
- the smallest file that shows the problem, or the script that writes it;
- the lines that read it, and what happens (crash, hang, wrong memory access, traceback);
- whether it happens with `LAMMPSX_SIMD=0` too.

You'll get a reply as soon as possible. Once a fix is released, the report is published with credit to you, unless you'd rather not be named.

## In scope

- Crashes, hangs, or reads and writes outside the file or the output arrays, caused by a dump, a data file or a frame index file (`.NAME_lammpsx.idx`), however malformed.
- Anything that lets a file make lammpsx write somewhere other than the arrays it was given and its own index file.

A wrong value read from a valid file is a bug rather than a vulnerability: open a normal issue for that.

## Supported versions

Fixes go into the latest release. Upgrade with `pip install -U lammpsx`.
