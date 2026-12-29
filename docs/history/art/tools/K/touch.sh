#!/bin/bash
# touch.sh <picture>   the repairs under 'retouch' in pics.py, then the finish (run it through run.sh)
cd /home/user/mythos/build/lab; Q=build/art/work_K; s=$(date +%s); /opt/blender-venv/bin/python $Q/retouch.py prep $1 && /opt/paint-venv/bin/python -I $Q/brushwork.py $Q/mix/$1_touch.json && /opt/blender-venv/bin/python $Q/retouch.py paste $1 && /opt/blender-venv/bin/python $Q/mixer.py done $1; echo "$1 touch $(($(date +%s)-s))s" | tee -a $Q/log/_time.txt
