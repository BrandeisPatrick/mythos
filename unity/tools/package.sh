#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
[[ -z $(git status --porcelain) ]] || { echo 'Commit and retest before packaging.'; exit 1; }
node unity/tools/web.mjs
node unity/tools/verify-players.mjs
if [[ "$(uname -s)" == Darwin ]]; then bash unity/tools/check-mac.sh; fi
out="$PWD/build/release"
mkdir -p "$out"
test -s unity/builds/Web/index.html
test -s unity/builds/Windows/Mythos.exe
test -x unity/builds/Mac/Mythos.app/Contents/MacOS/Mythos
for target in Windows Mac Web; do
  file="$out/Mythos-$target.zip"
  tmp=$(mktemp -d "$out/package.XXXXXX")
  case "$target" in
    Web) (cd unity/builds/Web && zip -q -1 -r "$tmp/pack.zip" index.html manifest.webmanifest *.png *.webp *.woff2 Build StreamingAssets) ;;
    Mac) (cd unity/builds/Mac && zip -q -1 -yr "$tmp/pack.zip" Mythos.app) ;;
    Windows) (cd unity/builds/Windows && zip -q -1 -r "$tmp/pack.zip" . -x '*BackUpThisFolder*' '*BurstDebugInformation*' '*.pdb' '*.DS_Store') ;;
  esac
  unzip -tq "$tmp/pack.zip"
  mv "$tmp/pack.zip" "$file"
  rmdir "$tmp"
done
git rev-parse HEAD >"$out/revision.txt"
(cd "$out" && shasum -a 256 Mythos-*.zip >SHA256SUMS)
cat >"$out/notes.md" <<'NOTES'
[Play on the web or a phone](https://brandeispatrick.github.io/mythos/unity/) · [Browser edition and friends](https://brandeispatrick.github.io/mythos/)

Play in landscape. Choose **Summon practice** and **First duel** for a guided F Summon and attack. **All 23 decks** opens a practice hand for every deck. **Story mode** opens The Last Shore. Select a name under **Map** to walk to a region or landmark.

The updated duel includes 114 new monster abilities, distinct monster and spell frames, four rarity finishes and clearer action costs. [Design and playtest notes](https://github.com/BrandeisPatrick/mythos/blob/main/docs/DESIGN-CHECKS.md).

These are direct desktop builds, outside app stores. Extract the full Windows folder before running Mythos.exe. The Mac app is for Apple silicon. Neither desktop download is notarized or signed with a distribution certificate. The Web archive requires an HTTP server.
NOTES
