"""Which large models (<slug>.glb) in the repository are older than the figure the game shows? Compares triangles and bones with <slug>.json.
  python3 tools/stale.py          -> one line; art.py must not be fed with these: rebuild them, or read <slug>_web.glb"""
import glob, json, os, struct
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/monsters')
def stale(slug):
    p, j = f'{R}/{slug}/{slug}.glb', f'{R}/{slug}/{slug}.json'
    if not (os.path.exists(p) and os.path.exists(j)): return False
    with open(p, 'rb') as f: f.seek(12); n = struct.unpack('<I', f.read(4))[0]; f.read(4); g = json.loads(f.read(n))
    c, a = json.load(open(j)), g['accessors']; tris = sum(a[q['indices']]['count'] // 3 for m in g['meshes'] for q in m['primitives'] if 'indices' in q); bones = max([len(s['joints']) for s in g.get('skins', [])] or [0])
    return tris != c.get('tris', tris) or bones != c.get('bones', bones)
if __name__ == '__main__':
    l = [s for s in sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(f'{R}/*/*.json') if os.path.basename(p)[:-5] == os.path.basename(os.path.dirname(p))) if stale(s)]; print(len(l), ' '.join(l))
