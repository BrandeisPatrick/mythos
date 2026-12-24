#!/bin/bash
# Puts the current game on the public website: builds build/site and pushes it as the branch gh-pages.
#   tools/release.sh        run the tests first
set -e
cd "$(dirname "$0")/.."
node tools/site.mjs
export GIT_INDEX_FILE="$PWD/build/site.index"; rm -f "$GIT_INDEX_FILE"
git --work-tree=build/site add -A -f .
tree=$(git write-tree); git fetch -q origin gh-pages 2>/dev/null && last=$(git rev-parse FETCH_HEAD) || last=
[ -n "$last" ] && [ "$(git rev-parse "$last^{tree}")" = "$tree" ] && { echo "already online"; exit 0; }
new=$(printf 'Website\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01UAJizFFkUNfjfYkRYJgxsX\n' | git commit-tree "$tree" ${last:+-p "$last"})
git push origin "$new:refs/heads/gh-pages"
