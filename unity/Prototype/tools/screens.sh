#!/bin/bash
# Pictures of the white screens, all from our own 3D: screens.sh work_dir     (about 6 minutes; work_dir must hold figures/ places/ full/ of tools/cards/all.sh)
# backdrops, signs, large deck boxes and crests go to StreamingAssets/ui and builds/Prototype/own; grounds for the practice table are copies of the game's.
set -e; T="$(cd "$1" && pwd)"; cd "$(dirname "$0")/.."; U=Assets/StreamingAssets/ui; G=Assets/StreamingAssets/Mythos; OWN=../builds/Prototype/own; SRC=../Mythos/Assets/StreamingAssets/Mythos; mkdir -p "$T"/{white,big,figures2,signs,crests} $OWN/detail/lobby $G/detail/lobby $G/grounds
B="${BLENDER:-blender}"; b() { $B -b -t 3 "$@" 2>&1 | grep -E "FAIL|Error|Trace" && exit 1 || true; }
for k in cover:3456 court:3072 plain:3072; do n=${k%%:*}; b --factory-startup -P tools/white.py -- $n "$T/white/$n.png" ${k##*:} 16; sips -s format jpeg -s formatOptions 88 "$T/white/$n.png" --out $U/$n.jpg > /dev/null; done
b --factory-startup -P tools/white.py -- signs "$T/white/signs.png" 1152 32; node tools/icons.mjs "$T/signs"; cp "$T"/signs/i_*.png $U/; node tools/crests.mjs "$T/crests" "$T/white/signs.png"; cp "$T"/crests/crest_*.bytes $OWN/Resources/; cp "$T"/crests/s_*.png $U/
cp "$T"/figures/*.png "$T/figures2/"; cp "$T"/full/{bastigon,torquebull}.png "$T/figures2/" # these two are whole only in the calm pose
b -P tools/cards/boxes.py -- "$T/figures2" "$T/places" "$T/big" 800 1.25; for f in "$T"/big/*.png; do cp "$f" $U/box_$(basename "$f"); done
while read -r deck ace ground; do b -P tools/cards/square.py -- "$T/full/$ace.png" "$T/white/ace.png"; sips -z 1024 1024 "$T/white/ace.png" --out "$T/white/ace2.png" > /dev/null; cp "$T/white/ace2.png" $OWN/detail/lobby/$deck.bytes; cp "$T/white/ace2.png" $G/detail/lobby/$deck.bytes; cp $SRC/grounds/$ground.bytes $G/grounds/; done <<L
dragon ashkarion dragon
topology nodurath topology
racer torquebull racer
starship dawnkeel starship
bird kondorath bird
trooper bastigon trooper
garden sylvagrand garden
magician folianix magician
L
b --factory-startup -P tools/clean.py -- "$PWD/$U" # the four heroes of the start page: hf_*.png without their coloured sticker edge
echo SCREENS DONE
