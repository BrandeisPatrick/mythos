#!/bin/bash
# Exercise the Unity release in serial. Only a clean, unchanged checkout can pass.
set -euo pipefail
cd "$(dirname "$0")/.."
head=$(git rev-parse HEAD)
log=build/chain
mkdir -p "$log"
rm -f "$log/result"
trap 'echo "$head RED" > "$log/result"' EXIT
clean() {
  [[ "$head" == "$(git rev-parse HEAD)" && -z "$(git status --porcelain)" ]] ||
    { echo "Commit changes before testing a release."; exit 1; }
}
check() {
  local name=$1
  shift
  if [[ -n "${MYTHOS_GATE:-}" ]]; then "$MYTHOS_GATE"; fi
  echo "Testing $name"
  if ! command timeout -k 10 1200 "$@" > "$log/$name.log" 2>&1; then
    tail -25 "$log/$name.log"
    exit 1
  fi
  tail -1 "$log/$name.log"
}
clean
check rules npm test
tests=$(awk '/^# tests / {print $3}' "$log/rules.log")
[[ $tests -ge 510 ]] && grep -qx "# pass $tests" "$log/rules.log" ||
  { echo 'Some rules were skipped or failed.'; exit 1; }
check cards node tools/check-illustrations.mjs
check export node unity/tools/export-data.mjs --check
check replays node unity/tools/golden.mjs --check jobs=2
check csharp npm run unity:test
check island python3 unity/tools/check-map.py
check avatar python3 unity/tools/check-avatar.py
check edges node unity/tools/check-cutouts.mjs
check players node unity/tools/verify-players.mjs Web Mac Windows
if [[ $(uname -s) == Darwin ]]; then
  check mac unity/builds/Mac/Mythos.app/Contents/MacOS/Mythos -batchmode -nographics -job-worker-count 2 -mythosVerify -logFile "$PWD/$log/mac-player.log"
  grep 'Mythos verified 23 decks' "$log/mac-player.log"
fi
check summons env MYTHOS_LEARN=1 MYTHOS_PRACTICE=FSXR MYTHOS_COMBAT=FR MYTHOS_STORY=night MYTHOS_TIMING=1 node unity/tools/play-web.mjs phone "$log/summons"
check continuity node unity/tools/play-continuity.mjs phone "$log/continuity"
check motion node unity/tools/play-motion.mjs phone "$log/plays"
check tempo node unity/tools/play-tempo.mjs phone "$log/tempo"
check reading node unity/tools/play-reading.mjs phone "$log/reading"
check needle node unity/tools/play-needle.mjs phone "$log/needle"
for flow in touch fan gap aim drag targets tribute clock late swipe; do
  check "$flow-play" node "unity/tools/play-$flow.mjs" phone "$log/$flow-play"
done
check wide-fan node unity/tools/play-fan.mjs wide "$log/wide-fan"
check wide-aim node unity/tools/play-aim.mjs wide "$log/wide-aim"
check wide-gap node unity/tools/play-gap.mjs wide "$log/wide-gap"
check wide-targets node unity/tools/play-targets.mjs wide "$log/wide-targets"
check wide-drag node unity/tools/play-drag.mjs wide "$log/wide-drag"
check kitchen node unity/tools/play-kitchen.mjs phone "$log/kitchen"
check covered node unity/tools/play-kitchen.mjs phone "$log/covered" --covered
check boxes env MYTHOS_BOXES_ALL=1 node unity/tools/play-boxes.mjs phone "$log/boxes"
check street node unity/tools/play-route.mjs phone "$log/street" --wheel
check abandon node unity/tools/play-route.mjs wide "$log/abandon" --duel
check destination node unity/tools/play-route.mjs tablet "$log/destination" --layers --visits
check campaign env MYTHOS_ALBUM=1 MYTHOS_SIGHTS=1 MYTHOS_STORY=encounter node unity/tools/play-web.mjs wide "$log/campaign"
check safari node unity/tools/play-web.mjs webkit "$log/touch"
check browser-bars env MYTHOS_DPI=2 node unity/tools/play-resize.mjs webkit "$log/browser-bars"
check tablet node unity/tools/play-web.mjs tablet "$log/touch"
check lobby node unity/tools/lobby.mjs phone "$log/lobby"
check download-menu node unity/tools/play-downloads.mjs wide "$log/download-menu"
check download-touch node unity/tools/play-downloads.mjs phone "$log/download-touch"
check editor-touch node unity/tools/edit-deck.mjs phone "$log/editor-touch"
check editor-wide node unity/tools/edit-deck.mjs wide "$log/editor-wide"
check practice node unity/tools/lessons.mjs phone "$log/practice"
check pacing node unity/tools/smoothness.mjs phone "$log/pacing"
clean
check package bash unity/tools/package.sh
site=$(mktemp -d "$log/site.XXXXXX")
check pages bash unity/tools/package.sh --pages "$site"
check links node tools/test-unity-links.mjs "$site"
check gallery node tools/test-art-review.mjs "$site/art" "$log/gallery"
clean
printf '%s\n' "$site" >"$log/site-path"
trap - EXIT
echo "$head GREEN" | tee "$log/result"
