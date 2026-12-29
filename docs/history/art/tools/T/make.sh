# One picture from start to end is one job: the passes, then the drawing.   bash make.sh <picture> [more shots it needs]      (through build/render/run.sh)
cd /home/user/mythos/build/lab; W=build/art/work_T; s=$(date +%s)
/opt/blender-venv/bin/python $W/shoot.py "$@" k=1.5 spp=6 2>&1 | grep "SHOT\|FIT\|Err"
/opt/ink-venv/bin/python $W/pictures.py $1; echo "MADE $1 $(( $(date +%s) - s )) s"
