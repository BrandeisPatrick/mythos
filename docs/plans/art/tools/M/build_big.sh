#!/bin/bash
# the monster itself in full: 2048 px paint (T=4096 for a monster whose head fills the whole picture) and every triangle, for pictures only -> build/art/work_M/big/<slug>.{glb,blend}
cd /home/user/mythos/build/lab; o=build/art/work_M/big; mkdir -p $o
for s in "$@"; do f=$(ls blender/monsters/$s.py blender/decks/new/$s.py 2>/dev/null | head -1); [ -n "$f" ] && /opt/blender-venv/bin/python $f --nocard --texture=${T:-2048} --out=$o 2>&1 | tail -4 | cut -c1-400; done
