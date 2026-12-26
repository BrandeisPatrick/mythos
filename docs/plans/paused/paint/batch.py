# batch.py jobs.json outdir   one after the other, each in its own process, only when there is room in memory
import json, subprocess, sys, os, time
jobs, out = json.load(open(sys.argv[1])), sys.argv[2]; os.makedirs(out, exist_ok=True)
S = "Redraw this {what} as a premium fantasy trading card illustration, painted by a master anime key artist. Keep exactly this {what}: its colours, markings, shapes and proportions. It is shown whole, nothing is cropped. Rich painted detail, sharp clean edges, strong rim light, deep shadows, dramatic depth, no text, no border. "
free = lambda: int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1]) / 1e6
for j in jobs:
    f = f"{out}/{j['name']}.png"
    if os.path.exists(f): continue
    while free() < 10.5: time.sleep(5)
    r = subprocess.run(['bash', '/home/user/mythos/build/lab/build/render/run.sh', '/opt/paint-venv/bin/python', '-I', 'klein.py', f, S.format(what=j.get('what', 'creature')) + j['say'], str(j.get('w', 512)), str(j.get('h', 768)), str(j.get('seed', 1)), '4', j['ref']]); print(j['name'], r.returncode, time.strftime('%T'), flush=True)
