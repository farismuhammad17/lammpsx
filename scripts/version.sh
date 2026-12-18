#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# Prints or sets the version everywhere it is written: __version__ in trajet/__init__.py
# (what the release and PyPI use), version and date-released in CITATION.cff, and the first
# line of CHANGELOG.txt. Setting it again refreshes the release date to today.
#
#     scripts/version.sh            # what each file says now
#     scripts/version.sh 1.2.0      # sets 1.2.0, released today

set -euo pipefail
cd "$(dirname "$0")/.."

show() {
    echo "trajet/__init__.py   $(sed -n 's/^__version__ = "\(.*\)"/\1/p' trajet/__init__.py)"
    echo "CITATION.cff         $(sed -n 's/^version: "\(.*\)"/\1/p' CITATION.cff)," \
         "released $(sed -n 's/^date-released: //p' CITATION.cff)"
    echo "CHANGELOG.txt        $(head -n 1 CHANGELOG.txt)"
}

if [ $# -eq 0 ]; then
    show
    exit 0
fi

version=${1#v}
if ! [[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo "a version looks like 1.2.0, not $1" >&2
    exit 1
fi

sed -i.bak "s/^__version__ = \".*\"/__version__ = \"$version\"/" trajet/__init__.py
sed -i.bak -e "s/^version: \".*\"/version: \"$version\"/" \
           -e "s/^date-released: .*/date-released: $(date +%Y-%m-%d)/" CITATION.cff

# A changelog headed by a version gets the new one; one without a heading gets it added
if head -n 1 CHANGELOG.txt | grep -q '^v[0-9]'; then
    sed -i.bak "1s/.*/v$version/" CHANGELOG.txt
else
    printf 'v%s\n\n' "$version" | cat - CHANGELOG.txt > CHANGELOG.txt.new
    mv CHANGELOG.txt.new CHANGELOG.txt
fi
rm -f trajet/__init__.py.bak CITATION.cff.bak CHANGELOG.txt.bak

show
