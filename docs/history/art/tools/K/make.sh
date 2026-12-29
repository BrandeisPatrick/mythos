#!/bin/bash
# make.sh <picture> [k=1] [spp=40] [from=fig|comp|paint|done]   one picture from its settings to the finished file; heavy steps go through run.sh, one after the other
cd /home/user/mythos/build/lab; Q=build/art/work_K; n=$1; k=1; spp=40; from=fig; for a in "${@:2}"; do export "$a"; eval "$a"; done; B=/opt/blender-venv/bin/python; R="bash build/render/run.sh nice -n 5"; s=$(date +%s); t() { echo "TIME $n $1 $(( $(date +%s) - s ))s"; s=$(date +%s); }
[ $from = fig ] && { $R bash -c "s=\$(date +%s); $B $Q/stagecraft.py $n k=$k spp=$spp; echo WORK $n fig \$(( \$(date +%s) - s ))" 2>&1 | grep -E "^OK|^WORK|Error"; from=comp; }
[ $from = comp ] && { $B $Q/mixer.py comp $n k=$k; from=paint; }
[ $from = paint ] && { rm -f $Q/mix/${n}_done.png; $R bash -c "s=\$(date +%s); /opt/paint-venv/bin/python -I $Q/brushwork.py $Q/mix/$n.json; echo WORK $n paint \$(( \$(date +%s) - s ))"; from=done; }
[ $from = done ] && $B $Q/mixer.py done $n k=$k; t all
