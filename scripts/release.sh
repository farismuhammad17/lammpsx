#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# Puts a branch on main as one commit whose message is CHANGELOG.txt: it starts with "v1.2.0",
# so pushing it makes the draft release. First checks that the branch is pushed, that its last
# CI run passed on exactly that commit, that the changelog's first line is the version, and
# that the version isn't released yet. Sets today as the release date. Doesn't push.
#
#     scripts/release.sh wip-1.2.0
#     scripts/release.sh -f wip-1.2.0     # without the CI check

set -euo pipefail
cd "$(dirname "$0")/.."

force=0
while getopts "fh" opt; do
    case $opt in
        f) force=1 ;;
        h) sed -n '5,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) exit 1 ;;
    esac
done
shift $((OPTIND - 1))

fail() {
    echo "$1" >&2
    exit 1
}

branch=${1:-}
[ -n "$branch" ] || fail "which branch? scripts/release.sh BRANCH"
[ "$branch" != main ] || fail "the branch to release, not main"
[ -z "$(git status --porcelain --untracked-files=no)" ] || fail "commit or stash your changes first"

git fetch -q origin main "$branch" 2> /dev/null || fail "origin has no branch $branch"
sha=$(git rev-parse "origin/$branch")
[ "$(git rev-parse -q --verify "refs/heads/$branch" || true)" = "$sha" ] \
    || fail "$branch here differs from origin's; push it (or pull) first"

version=$(git show "$sha:trajet/__init__.py" | sed -n 's/^__version__ = "\(.*\)"/\1/p')
heading=$(git show "$sha:CHANGELOG.txt" | head -n 1)
[ "$heading" = "v$version" ] \
    || fail "CHANGELOG.txt starts with \"$heading\", __version__ is $version; scripts/version.sh"
[ -z "$(git ls-remote --tags origin "v$version")" ] || fail "v$version is already released"

if [ "$force" = 0 ]; then
    run=$(gh run list --workflow wheels.yml --branch "$branch" --limit 20 \
          --json headSha,status,conclusion \
          --jq "first(.[] | select(.headSha == \"$sha\")) | \"\(.status) \(.conclusion)\"")
    case $run in
        "completed success") ;;
        "") fail "no CI run on $branch at ${sha:0:7}; scripts/wheels.sh -b $branch" ;;
        *) fail "CI on $branch at ${sha:0:7} is: $run" ;;
    esac
fi

git checkout -q main
git merge -q --ff-only origin/main
if ! git merge --squash "$branch" > /dev/null; then
    fail "conflicts with main: fix them, then scripts/version.sh $version && git add -A" \
         "&& git commit -F CHANGELOG.txt"
fi

# The date is the day it is released, not the day the version was set
scripts/version.sh "$version" > /dev/null
git add trajet/__init__.py CITATION.cff CHANGELOG.txt
git commit -q -F CHANGELOG.txt

git log --oneline -1
echo
echo "next: git push, then publish the draft release v$version on GitHub; after that:"
echo "    git branch -D $branch && git push origin --delete $branch"
