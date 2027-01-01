"""Lays the files of the real decks beside the lands: python3 tools/decks.py Dragon Topology Racer Starship Bird Trooper Garden Magician
They are copies (on a Mac they share their space on the disk): what is changed here must never reach the game."""
import json, os, sys, shutil, subprocess
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); game = os.path.join(here, '../Mythos/Assets'); src = game + '/StreamingAssets/Mythos/'; out = here + '/Assets/StreamingAssets/Mythos/'
data = json.load(open(game + '/Mythos/Resources/mythos-data.json')); decks = sys.argv[1:] or ['Dragon', 'Topology', 'Racer', 'Starship', 'Bird', 'Trooper', 'Garden', 'Magician']
shutil.rmtree(out, ignore_errors=True); size = 0
def take(name):
    global size
    a = src + name
    if not os.path.exists(a): return False
    os.makedirs(os.path.dirname(out + name), exist_ok=True); subprocess.run(['cp', '-cp', a, out + name], check=True); size += os.path.getsize(a); return True
for m in data['monsters']:
    if m.get('deck') in decks and not m.get('old') and not take('monsters/' + m['slug'] + '.bytes'): print('NO MODEL', m['slug'])
files = {data['decks'][d]['file'] for d in decks}
for f in files:
    for n in ('graves/%s.bytes', 'props/relic_%s.bytes'): take(n % f) or print('no', n % f)
for n in sorted(os.listdir(src + 'props')):
    if n.startswith('deed_') and n.endswith('.bytes'): take('props/' + n)
for m in data['monsters']:
    if m.get('deck') in decks and not m.get('old'): take('detail/cards/' + m['slug'] + '.bytes') or print('no print', m['slug'])
for f in files: take('detail/lobby/%s.bytes' % f); take('detail/lit_%s.bytes' % f)
own = {f for d in data['decks'].values() for f in [d['file']]} - files
for n in sorted(os.listdir(src + 'detail/spells')):
    if n.endswith('.bytes') and n[:-6].split('_')[-1] not in own | {'puppy'}: take('detail/spells/' + n)
print(round(size / 1e6, 1), 'MB')
