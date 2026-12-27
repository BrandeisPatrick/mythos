#!/bin/bash
# Publish only the committed game checked by the full test chain.
#   bash tools/chain.sh && bash tools/release.sh
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  ""|--github-api) ;;
  *) echo "Usage: bash tools/release.sh [--github-api]" >&2; exit 2 ;;
esac
head=$(git rev-parse HEAD)
short=$(git rev-parse --short HEAD)
branch=bp/confident-ride-y6ram9
if [ ! -f build/chain/result ] || [ "$(cat build/chain/result)" != "$short GREEN" ]; then
  echo "Run tools/chain.sh on this commit first." >&2
  exit 1
fi
if [ -n "$(git status --porcelain --untracked-files=normal)" ]; then
  echo "Commit and retest the changes first." >&2
  exit 1
fi
if [ "$(git ls-remote --exit-code origin "refs/heads/$branch" | cut -f1)" != "$head" ]; then
  echo "The working branch must hold this exact commit." >&2
  exit 1
fi
node tools/site.mjs
index=$(mktemp "$PWD/build/site.index.XXXXXX")
trap 'rm -f "$index"' EXIT
# read-tree starts a clean temporary index. The checkout and its index stay untouched.
export GIT_INDEX_FILE="$index"
git read-tree --empty
git --work-tree="$PWD/build/site" add -A -f .
tree=$(git write-tree)
# Keep the previous page as the parent. A failed fetch never starts a new history.
git fetch -q --depth=1 origin refs/heads/gh-pages
last=$(git rev-parse FETCH_HEAD)
if [ "$(git rev-parse "$last^{tree}")" = "$tree" ]; then
  echo "already online"
  exit 0
fi
if [ "$(git rev-parse HEAD)" != "$head" ]; then
  echo "The checkout moved while building. Retest first." >&2
  exit 1
fi
new=$(printf 'Website %s\n' "$head" | git -c user.name=Mythos -c user.email=mythos@users.noreply.github.com commit-tree "$tree" -p "$last")
if [ "${1:-}" = --github-api ]; then
  node tools/website-api.mjs "$last" "$new" "$head"
else
  git push origin "$new:refs/heads/gh-pages"
fi
