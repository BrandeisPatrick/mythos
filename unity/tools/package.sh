#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
head=$(git rev-parse HEAD)
out="$PWD/build/release"

# Keep Unity at its original path so both links open the same saved game.
if [[ ${1:-} == --pages ]]; then
  site=${2:?Specify an empty Pages directory}
  [[ $(cat "$out/revision.txt") == "$head" ]] || { echo "Package this revision first."; exit 1; }
  mkdir -p "$site"
  [[ -z $(ls -A "$site") ]] || { echo "Pages directory must be empty."; exit 1; }
  unzip -q "$out/Mythos-Web.zip" -d "$site/unity"
  cp "$out/revision.txt" "$site/revision.txt"
  cp index.html sw.js docs/pictures/{card-play,duel,market-street}.mp4 "$site/"
  node - "$site" <<'JS'
const fs = require('node:fs');
const assert = require('node:assert/strict');
const pictures = fs.readFileSync('docs/qa/illustrations.tsv', 'utf8').trimEnd().split('\n').slice(1);
process.chdir(process.argv[2]);
const manifest = JSON.parse(fs.readFileSync('unity/manifest.webmanifest'));
manifest.start_url = './unity/';
for (const icon of manifest.icons) icon.src = 'unity/' + icon.src;
const content = 'unity/StreamingAssets/Mythos';
const required = ['unity/index.html', 'unity/sound.js', 'unity/assets/sound/fx/tap.mp3', ...manifest.icons.map(i => i.src)];
for (const row of pictures) {
  const [, , slug, , kind] = row.split('\t');
  required.push(content + '/detail/' + (kind === 'spell' ? 'spells/' : 'cards/') + slug + '.bytes');
}
for (const file of required) assert.ok(fs.statSync(file).size, file);
assert.equal(fs.readdirSync(content + '/monsters').filter(f => f.endsWith('.bytes')).length, 154);
fs.writeFileSync('manifest.webmanifest', JSON.stringify(manifest, null, 2));
JS
  node tools/art-review.mjs "$site/art"
  test -s "$site/art/index.html"
  node tools/website-api.mjs --manifest "$site"
  exit 0
fi

[[ -z $(git status --porcelain) ]] || { echo 'Commit and retest before packaging.'; exit 1; }
node unity/tools/web.mjs
node unity/tools/verify-players.mjs
if [[ "$(uname -s)" == Darwin ]]; then bash unity/tools/check-mac.sh; fi
mkdir -p "$out"
test -s unity/builds/Web/index.html
test -s unity/builds/Windows/Mythos.exe
test -x unity/builds/Mac/Mythos.app/Contents/MacOS/Mythos
for target in Windows Mac Web; do
  file="$out/Mythos-$target.zip"
  tmp=$(mktemp -d "$out/package.XXXXXX")
  case "$target" in
    Web) (cd unity/builds/Web && zip -q -1 -MM -r "$tmp/pack.zip" index.html manifest.webmanifest sound.js assets/sound/fx/*.mp3 *.png *.webp *.woff2 Build StreamingAssets -x '*.DS_Store') ;;
    Mac) (cd unity/builds/Mac && zip -q -1 -yr "$tmp/pack.zip" Mythos.app) ;;
    Windows) (cd unity/builds/Windows && zip -q -1 -r "$tmp/pack.zip" . -x '*BackUpThisFolder*' '*BurstDebugInformation*' '*.pdb' '*.DS_Store') ;;
  esac
  unzip -tq "$tmp/pack.zip"
  mv "$tmp/pack.zip" "$file"
  rmdir "$tmp"
done
[[ $(git rev-parse HEAD) == "$head" && -z $(git status --porcelain) ]] || { echo 'Checkout changed during packaging.'; exit 1; }
echo "$head" >"$out/revision.txt"
(cd "$out" && shasum -a 256 Mythos-{Mac,Web,Windows}.zip >SHA256SUMS)
cat >"$out/notes.md" <<'NOTES'
[Play Mythos on the web or a phone](https://brandeispatrick.github.io/mythos/) · [Watch a duel](https://brandeispatrick.github.io/mythos/duel.mp4) · [Walk to Market Street](https://brandeispatrick.github.io/mythos/market-street.mp4) · [Four practice summons](https://brandeispatrick.github.io/mythos/card-play.mp4) · [Browse the illustrations](https://brandeispatrick.github.io/mythos/art/)

Play in landscape. Choose **Practice** and **First duel** for a guided F Summon and attack. **All 23 decks** opens a practice hand for each deck. Open **Story → Map → Duel station** to take a rival to Market Street while the city is safe. A chance encounter on the island can also become a fight on the spot.

The same Unity game runs on the web, Windows and Mac. Inspect a printed deck box, change individual card counts and play from a choice of 23 decks. Each card lands before its figure rises. Tap a piece to see its legal moves or drag to aim. [Design and playtest notes](https://github.com/BrandeisPatrick/mythos/blob/main/docs/DESIGN-CHECKS.md).

These are direct desktop builds, outside app stores. Extract the full Windows folder before running Mythos.exe. The Mac app is for Apple silicon. Neither desktop download is notarized or signed with a distribution certificate. The Web archive requires an HTTP server.
NOTES
printf '\nAll three players use Unity source `%s` at [this revision](https://github.com/BrandeisPatrick/mythos/commit/%s).\n' \
  "$(cat unity/Mythos/Assets/Mythos/Generated/Resources/mythos-source.bytes)" "$head" >>"$out/notes.md"
