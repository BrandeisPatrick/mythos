#!/bin/bash
# one.sh <picture> [k=1 spp=36 from=fig|comp|paint|done set=...]   one finished picture from its settings (run it through run.sh): monster, mixing, painter, finish; the time goes to log/_time.txt
cd /home/user/mythos/build/lab; Q=build/art/work_K; n=$1; k=1; spp=24; from=fig; set=; for a in "${@:2}"; do case $a in k=*) k=${a#k=};; spp=*) spp=${a#spp=};; from=*) from=${a#from=};; set=*) set=${a#set=};; esac; done; B=/opt/blender-venv/bin/python; s=$(date +%s); t() { e=$(date +%s); echo "$n $1 $((e-s))s" | tee -a $Q/log/_time.txt; s=$e; }
[ $from = fig ] && { $B $Q/stagecraft.py $n k=$k spp=$spp "set=$set" 2>&1 | grep -E "^OK|Error|error"; t figure; from=comp; }
[ $from = comp ] && { $B $Q/mixer.py comp $n k=$k; t mix; from=paint; }
[ $from = paint ] && { rm -f $Q/mix/${n}_done.png; /opt/paint-venv/bin/python -I $Q/brushwork.py $Q/mix/$n.json; t paint; from=done; }
[ $from = done ] && { $B $Q/mixer.py done $n k=$k; t finish; }
