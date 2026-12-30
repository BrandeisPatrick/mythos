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
  # On APFS, the local QA site can share the large art and mesh files.
  # Compare every file with the release ZIP before sharing its storage.
  store=StreamingAssets/Mythos
  archive="$out/Mythos-Web.zip"
  if [[ $(uname -s) == Darwin && -d unity/builds/Web/$store ]] &&
    python3 - "$archive" "$store" <<'PY'
from pathlib import Path
from zipfile import ZipFile
import sys

root = Path("unity/builds/Web")
folder = root / sys.argv[2]
with ZipFile(sys.argv[1]) as archive:
    expected = {name for name in archive.namelist() if name.startswith(sys.argv[2] + "/") and not name.endswith("/")}
    actual = {str(p.relative_to(root)) for p in folder.rglob("*") if not p.is_dir() or p.is_symlink()}
    if expected != actual or any((root / n).is_symlink() or archive.read(n) != (root / n).read_bytes() for n in actual):
        sys.exit(1)
PY
  then
    unzip -q "$archive" -d "$site/unity" -x "$store/*"
    mkdir -p "$site/unity/StreamingAssets"
    cp -cR "unity/builds/Web/$store" "$site/unity/StreamingAssets/"
    echo "Reused verified Unity files for local site testing"
  else
    unzip -q "$archive" -d "$site/unity"
  fi
  cp "$out/revision.txt" "$site/revision.txt"
  copy=(cp)
  if [[ $(uname -s) == Darwin ]]; then copy+=(-c); fi
  "${copy[@]}" index.html sw.js docs/pictures/{card-play,duel,duel-fusion,market-street,ticket,effects,steering,rival-payments,clockwork}.mp4 "$site/"
  "${copy[@]}" docs/pictures/{spell-frames-phone,spell-frames-before-after-phone}.webp "$site/"
  node - "$site" <<'JS'
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const pictures = fs.readFileSync('docs/qa/illustrations.tsv', 'utf8').trimEnd().split('\n').slice(1);
const {sign} = JSON.parse(fs.readFileSync('assets/look3/look.json','utf8'));
const {emblem} = require('./game/identity.js');
const badges = 'docs/pictures/mythos-deck-emblems.zip';
const decks = new Map(pictures.map(row => row.split('\t').slice(0,2)));
decks.delete('Shared');
assert.equal(decks.size,23);
assert.equal(execFileSync('unzip',['-Z1',badges],{encoding:'utf8'}).trim().split('\n').length,decks.size);
for(const [deck,title] of decks) {
  const svg=execFileSync('unzip',['-p',badges,title+'.svg'],{encoding:'utf8'});
  assert.equal(svg.trim(),emblem(deck,sign).trim(),title+' emblem in the SVG download');
}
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
[Play Mythos on the web or a phone](https://brandeispatrick.github.io/mythos/) · [Fitted spell paintings](https://brandeispatrick.github.io/mythos/spell-frames-phone.webp) · [Four rival Fusion payments](https://brandeispatrick.github.io/mythos/rival-payments.mp4) · [Kitchen fuses and attacks in 33 seconds](https://brandeispatrick.github.io/mythos/duel-fusion.mp4) · [The Dragon rematch](https://brandeispatrick.github.io/mythos/duel.mp4) · [Walk to Market Street](https://brandeispatrick.github.io/mythos/market-street.mp4) · [Four practice summons](https://brandeispatrick.github.io/mythos/card-play.mp4) · [Mirror and traps](https://brandeispatrick.github.io/mythos/effects.mp4) · [Take a ticket to the baker](https://brandeispatrick.github.io/mythos/ticket.mp4) · [Browse the illustrations](https://brandeispatrick.github.io/mythos/art/)

**Clockwork** now shows how each monster changes the clock before you spend it. At 8, a Level 4 summons Campanorex. A Level 5 wraps to 1. Tap **Wind** even when locked to see why. [Watch a 27-second play](https://brandeispatrick.github.io/mythos/clockwork.mp4).

The Web lobby’s **Download** button opens both desktop releases. All 70 round spell paintings have individual framing. A permanent spell leaves its object in the slot where it landed.

Play in landscape. Hold a card and slide across the hand to read. Drag up from the first card to aim. For F Summon, tap another copy to swap it in and check the exact cost before you commit.

Open **Island** and drag in the lower left or use WASD or the arrow keys. The thumbstick fades at rest and stays hidden during keyboard play. Use **?** or **H** to see control labels. [See touch and keyboard movement](https://brandeispatrick.github.io/mythos/steering.mp4).

Choose **Practice** and **First duel** for a guided F Summon and attack. **All 23 decks** opens a practice hand for each deck. Open **Island → Map → Duel station** to take a rival to Market Street while the city is safe. A chance encounter on the island can also become a fight on the spot.

The same Unity game runs on the web, Windows and Mac. Inspect a printed deck box, change individual card counts and play from a choice of 23 decks. The camera holds still through summons and attacks. Each card lands before its figure rises. During the rival’s turn, press a hand card to read it. Tap a piece to see its legal moves or drag to aim. A faded hand card has no legal move. Tap to read why. [Design and playtest notes](https://github.com/BrandeisPatrick/mythos/blob/main/docs/DESIGN-CHECKS.md).

These are direct desktop builds, outside app stores. Extract the full Windows folder before running Mythos.exe. The Mac app is for Apple silicon. Neither desktop download is notarized or signed with a distribution certificate. The Web archive requires an HTTP server.
NOTES
printf '\nAll three players use Unity source `%s` at [this revision](https://github.com/BrandeisPatrick/mythos/commit/%s).\n' \
  "$(cat unity/Mythos/Assets/Mythos/Generated/Resources/mythos-source.bytes)" "$head" >>"$out/notes.md"
