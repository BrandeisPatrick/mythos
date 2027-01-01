#!/bin/bash
# Card pictures, deck boxes and the screens around a duel, all from our own 3D: all.sh work_dir     (about 5 minutes; needs the Mac player for the places)
# They go to unity/builds/Prototype/own; tools/links.py lays them over the game's pictures, in the prototype only.
set -e; mkdir -p "$1"/{figures,places,wide,full,boxes,tmp}; T="$(cd "$1" && pwd)"; cd "$(dirname "$0")/../.."; C=tools/cards; OWN=../builds/Prototype/own; G=Assets/StreamingAssets/Mythos; mkdir -p $OWN/Resources/{cards,over,boxes,lobby} $OWN/detail/cards
b() { blender -b -P "$@" 2>&1 | grep -E "FAIL|Error|Trace|File" && exit 1 || true; }
# 1 places: low, tilted views without anybody's hero in them; the wide ones for the screen after a duel
SIZE=768x1020 bash shots.sh "curtain:s=40,alone=1,high=.5,pitch=-16,roll=6,fov=66;curtain:s=62,alone=1,high=.4,pitch=-20,roll=-7,fov=70;curtain:s=22,alone=1,high=.5,pitch=-14,yaw=14,roll=-6,fov=70;curtain:s=84,alone=1,high=.4,pitch=-22,yaw=-12,roll=6,fov=72;opera:s=34,alone=1,high=.5,pitch=-16,roll=6,fov=70;opera:s=12,alone=1,high=.5,pitch=-14,yaw=10,roll=-6,fov=72;gate:s=20,alone=1,high=.4,pitch=-18,roll=-6,fov=72;camp:s=40,alone=1,high=.4,pitch=-18,roll=6,fov=70;camp:s=70,alone=1,high=.4,pitch=-16,roll=-6,fov=70;lane:s=40,alone=1,high=.4,pitch=-14,roll=6,fov=72;lane:s=70,alone=1,high=.4,pitch=-14,roll=-6,fov=72;park:s=40,alone=1,high=.4,pitch=-18,roll=6,fov=72;city:s=120,alone=1,high=.5,pitch=-14,roll=12,fov=76;city:s=420,alone=1,high=6,pitch=-6,roll=-12,fov=76;city:s=260,alone=1,high=3,pitch=-10,roll=10,fov=76;city:s=640,alone=1,high=9,pitch=-4,roll=-10,fov=78;street:s=44,alone=1,high=.4,pitch=-18,roll=8,fov=72;street:s=80,alone=1,high=.4,pitch=-20,roll=-8,fov=72;isle:s=70,alone=1,high=.4,pitch=-16,roll=6,fov=72;isle:s=14,alone=1,high=.4,pitch=-14,roll=-6,fov=72;isle:s=50,alone=1,high=.5,pitch=-12,yaw=24,roll=6,fov=72;isle:s=92,alone=1,high=.5,pitch=-14,yaw=-20,roll=-6,fov=72" "$T/places"
SIZE=1280x720 bash shots.sh "curtain:s=40,alone=1,high=1.2,pitch=-9,fov=52;opera:s=34,alone=1,high=1.2,pitch=-9,fov=52;city:s=120,alone=1,high=2.2,pitch=-6,fov=60;street:s=44,alone=1,high=1.2,pitch=-10,fov=56;camp:s=70,alone=1,high=1,pitch=-10,fov=54;lane:s=40,alone=1,high=1,pitch=-8,fov=56;isle:s=50,alone=1,high=1.1,pitch=-8,fov=54;isle:s=70,alone=1,high=1.1,pitch=-9,fov=50" "$T/wide"
# 2 figures, 3 prints, 4 boxes
b $C/figures.py -- "$T/figures" 6 $(python3 $C/jobs.py figures); b $C/figures.py -- "$T/full" 4.4 $(python3 $C/jobs.py full)
b $C/prints.py -- "$T/figures" "$T/places" "$T/prints" $(python3 $C/jobs.py prints); cp "$T"/prints/cards/*.bytes $OWN/Resources/cards/; cp "$T"/prints/over/*.bytes $OWN/Resources/over/; cp "$T"/prints/detail/*.bytes $OWN/detail/cards/; cp "$T/prints/boxes.json" $OWN/; cp $OWN/detail/cards/*.bytes $G/detail/cards/
b $C/boxes.py -- "$T/figures" "$T/places" "$T/boxes"
while read -r deck ace place; do
  b $C/square.py -- "$T/full/$ace.png" "$T/tmp/$deck.png"; sips -z 480 480 "$T/tmp/$deck.png" --out "$T/tmp/full_$deck.png" >/dev/null; cp "$T/tmp/full_$deck.png" $OWN/Resources/lobby/$deck.bytes
  sips -z 440 316 "$T/boxes/$deck.png" --out "$T/tmp/box_$deck.png" >/dev/null; cp "$T/tmp/box_$deck.png" $OWN/Resources/boxes/$deck.bytes
  sips -z 514 914 -s format jpeg -s formatOptions 84 "$T/wide/$place.png" --out "$T/tmp/lit_$deck.jpg" >/dev/null; cp "$T/tmp/lit_$deck.jpg" $OWN/Resources/lit_$deck.bytes
  sips -s format jpeg -s formatOptions 74 "$T/wide/$place.png" --out "$T/tmp/big_$deck.jpg" >/dev/null; cp "$T/tmp/big_$deck.jpg" $OWN/detail/lit_$deck.bytes; cp "$T/tmp/big_$deck.jpg" $G/detail/lit_$deck.bytes
done <<L
dragon ashkarion curtain_00
topology nodurath opera_01
racer torquebull city_02
starship dawnkeel street_03
bird kondorath camp_04
trooper bastigon lane_05
garden sylvagrand isle_07
magician folianix isle_06
L
echo CARDS DONE
