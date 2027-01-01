"""Lends the game's resources to the prototype, file by file, and lays the prototype's own pictures over them: python3 tools/links.py
What lies in unity/builds/Prototype/own/Resources (made by tools/cards) wins over the game's file of the same name. own/boxes.json says how far
each card picture reaches over its frame. Nothing is ever written into the game's folders: everything here is a link or a new file."""
import json, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); GAME = '../Mythos/Assets/Mythos/'; OWN = '../builds/Prototype/own/'
LEAVE = {'LastShore.bytes', 'ShoreLight.bytes', 'ShoreProps.bytes', 'Townsfolk.bytes', 'Wayfarer.bytes'} # the campaign's island: 8 MB no street shows
def put(path, data):
    """A new file beside the old one, then in its place: a link that stood here is replaced, never written through."""
    with open(path + '.new', 'wb') as f: f.write(data)
    os.replace(path + '.new', path)
def lend(a, b):
    to = os.path.relpath(a, os.path.dirname(b))
    if os.path.islink(b) and os.readlink(b) == to: return
    os.symlink(to, b + '.new'); os.replace(b + '.new', b)
def lay(src, out, own=None):
    if os.path.islink(out): raise SystemExit(out + ' is a link into the game: take it away by hand first')
    os.makedirs(out, exist_ok=True); mine = set(os.listdir(own)) if own and os.path.isdir(own) else set()
    for n in sorted(os.listdir(src)):
        if n.replace('.meta', '') in LEAVE: continue
        a, b = f'{src}/{n}', f'{out}/{n}'
        if n in mine and os.path.isdir(a): lay(a, b, f'{own}/{n}')
        elif n in mine: put(b, open(f'{own}/{n}', 'rb').read())
        else: lend(a, b)
lay(GAME + 'Resources', 'Assets/Game/Resources'); lay(GAME + 'Generated/Resources', 'Assets/Game/Generated/Resources', OWN + 'Resources')
lend(GAME + 'Generated/Resources.meta', 'Assets/Game/Generated/Resources.meta')
if os.path.exists(OWN + 'boxes.json'):
    d = json.load(open(GAME + 'Resources/mythos-data.json')); d['over'].update(json.load(open(OWN + 'boxes.json')))
    put('Assets/Game/Resources/mythos-data.json', json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode())
print('LINKS', sum(len(f) for _, _, f in os.walk('Assets/Game')), 'own pictures', sum(len(f) for _, _, f in os.walk(OWN + 'Resources')))
