#!/usr/bin/env bash
# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

# Runs the wheels workflow (every wheel, the sdist and fuzz) on a branch. Only a push to main
# starting with "v" makes a release, so this never does. Needs gh, logged in.
#
#     scripts/wheels.sh                             # the current branch, and wait for it
#     scripts/wheels.sh -b wip-1.2.0                # another branch
#     scripts/wheels.sh -d dist/ci                  # then download every wheel into dist/ci
#     scripts/wheels.sh -d dist/ci -a wheels-windows-11-arm    # only that one
#     scripts/wheels.sh -n                          # start it and return

set -euo pipefail

branch=$(git branch --show-current)
dir=""
artifact=""
wait=1

usage() {
    sed -n '5,13p' "$0" | sed 's/^# \{0,1\}//'
    exit "${1:-0}"
}

while getopts "b:d:a:nh" opt; do
    case $opt in
        b) branch=$OPTARG ;;
        d) dir=$OPTARG ;;
        a) artifact=$OPTARG ;;
        n) wait=0 ;;
        h) usage ;;
        *) usage 1 ;;
    esac
done

fail() {
    echo "$1" >&2
    exit 1
}

[ -n "$branch" ] || fail "not on a branch; name one with -b"
command -v gh > /dev/null || fail "needs the GitHub CLI, gh"
[ -z "$artifact" ] || [ -n "$dir" ] || fail "-a picks what -d downloads; give -d too"
[ "$wait" = 1 ] || [ -z "$dir" ] || fail "-d waits for the run to finish; leave out -n"

# The run builds what GitHub has, not this checkout
git fetch -q origin "$branch" 2> /dev/null || fail "origin has no branch $branch; push it first"
remote=$(git rev-parse "origin/$branch")
if [ "$(git rev-parse -q --verify "refs/heads/$branch" || true)" != "$remote" ]; then
    echo "note: $branch here differs from origin's, which is what the run builds" \
         "($(git rev-parse --short "$remote"))"
fi
if [ "$branch" = "$(git branch --show-current)" ] && [ -n "$(git status --porcelain)" ]; then
    echo "note: uncommitted changes are not in the run"
fi

# The newest manual run since just before now is ours; 30 s of slack for a drifting clock (WSL)
since=$(date -u -d "-30 seconds" +%Y-%m-%dT%H:%M:%SZ 2> /dev/null \
        || date -u -v-30S +%Y-%m-%dT%H:%M:%SZ)
gh workflow run wheels.yml --ref "$branch"

id=""
for _ in $(seq 30); do
    sleep 2
    id=$(gh run list --workflow wheels.yml --branch "$branch" --event workflow_dispatch --limit 1 \
         --json databaseId,createdAt --jq ".[] | select(.createdAt >= \"$since\") | .databaseId")
    [ -n "$id" ] && break
done
[ -n "$id" ] || fail "started, but the run did not show up within a minute; see gh run list"

url=$(gh run view "$id" --json url --jq .url)
echo "run $id on $branch: $url"
[ "$wait" = 1 ] || exit 0

gh run watch "$id" --exit-status > /dev/null || fail "failed: $url"
echo "passed"

if [ -n "$dir" ]; then
    mkdir -p "$dir"
    gh run download "$id" -D "$dir" ${artifact:+-n "$artifact"}
    find "$dir" -name "*.whl" -o -name "*.tar.gz"
fi
