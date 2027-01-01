"""Paints the duel monsters in the colours of their faction: blender -b -P coats.py -- in_dir out_dir [name ...]
Takes the game's packed monsters (gzipped GLB), paints the islands of their picture by the rules in looks.py and leaves shape, bones and
movement as they are. Parts are found by the bone that holds them, as on the unit pages. in_dir is the game's folder and is only read."""
import bpy, sys, os, gzip, json, struct
from tempfile import TemporaryDirectory
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks, hue
from units import coverage
SRC, OUT, *NAMES = sys.argv[sys.argv.index('--') + 1:]; assert os.path.realpath(SRC) != os.path.realpath(OUT); os.makedirs(OUT, exist_ok=True)
TYPE = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def look_of(name): return looks.DRAGON['ivory'] if name == 'ashkarion' else looks.BY[name][1]['new']
def paint(name):
    raw = gzip.decompress(open(f'{SRC}/{name}.bytes', 'rb').read()); n = struct.unpack('<I', raw[12:16])[0]; h = json.loads(raw[20:20 + n]); data = raw[28 + n:]; bv = h['bufferViews']; look = look_of(name); regions = look.get('regions', []); rules = look['rules']
    def read(i):
        a = h['accessors'][i]; v = bv[a['bufferView']]; t = np.dtype(TYPE[a['componentType']]); w = WIDE[a['type']]; s = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or t.itemsize * w
        x = np.lib.stride_tricks.as_strided(np.frombuffer(data, 'u1')[s:], (a['count'], t.itemsize * w), (st, 1)).copy().view(t).reshape(-1, w).astype('f8')
        return x / np.iinfo(t).max if a.get('normalized') else x
    groups = {}
    for node in h['nodes']:
        if 'mesh' not in node: continue
        joints = [h['nodes'][j].get('name', '') for j in h['skins'][node['skin']]['joints']] if 'skin' in node else []; which = np.array([next((k for k, (_, test) in enumerate(regions) if test(b)), -1) for b in joints] + [-1])
        for p in h['meshes'][node['mesh']]['primitives']:
            m = h['materials'][p['material']]; t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture'); kind = m['name'].split(':')[0].split('.')[0]
            if not t or kind == 'fx' or 'TEXCOORD_0' not in p['attributes']: continue
            uv = read(p['attributes']['TEXCOORD_0'])[:, :2]; f = read(p['indices']).astype(int).reshape(-1, 3) if 'indices' in p else np.arange(len(uv)).reshape(-1, 3); part = np.full(len(f), -1)
            if 'JOINTS_0' in p['attributes'] and regions: j, w = read(p['attributes']['JOINTS_0']).astype(int), read(p['attributes']['WEIGHTS_0']); part = which[j[np.arange(len(j)), w.argmax(1)]][f[:, 0]]
            image = h['textures'][t['index']]['source']
            for r in np.unique(part): key = kind + ('@' + regions[r][0] if r >= 0 else ''); groups.setdefault(image, {}).setdefault(key, []).append(uv[f[part == r]])
    fresh = {}
    for image, parts in groups.items():
        v = bv[h['images'][image]['bufferView']]; old = data[v.get('byteOffset', 0):][:v['byteLength']]; png = old[:4] == b'\x89PNG'
        with TemporaryDirectory() as d:
            open(d + '/a', 'wb').write(old); im = bpy.data.images.load(d + '/a'); im.colorspace_settings.name = 'sRGB'; size = im.size[0]; assert im.size[1] == size; src = hue.pixels(im); lab = hue.lab(src[:, :, :3]); labels = np.full((size, size), -1, 'i'); order = sorted(parts, key=lambda k: -sum(len(t) for t in parts[k])); area = []
            for k, key in enumerate(order):
                t = np.concatenate(parts[key]); t = t - np.floor(t.min(1, keepdims=True)); t[:, :, 1] = 1 - t[:, :, 1]; area.append(t.reshape(-1, 2)); labels[coverage(t * 65535, size)] = k # a GLB counts pictures from the top
            for _ in range(5):
                wide = labels.copy()
                for s in (-1, 1):
                    for axis in (0, 1): np.copyto(wide, np.roll(labels, s, axis), where=wide < 0)
                labels = wide
            new = src.copy()
            for k, key in enumerate(order):
                rule = rules.get(key, rules.get(key.split('@')[0], [])); used = labels == k
                if rule and used.any(): new[used, :3] = hue.convert(lab, rule, hue.uv_mask(area[k] % 1, size), used)
            pic = bpy.data.images.new('coat', size, size, alpha=False); pic.pixels.foreach_set(new.astype('f').ravel()); S = bpy.context.scene; S.view_settings.view_transform = 'Standard'; r = S.render.image_settings; r.file_format = 'PNG' if png else 'JPEG'; r.color_mode = 'RGB'; r.quality = 90
            pic.save_render(d + '/b', scene=S); f = d + '/b' if os.path.exists(d + '/b') else next(d + '/' + x for x in os.listdir(d) if x.startswith('b')); fresh[h['images'][image]['bufferView']] = open(f, 'rb').read(); print('  ', name, size, {k: len(a) for k, a in zip(order, area)}, len(old), '->', len(fresh[h['images'][image]['bufferView']]))
    if 'glow' in rules or any(k.startswith('glow') for k in rules):
        for m in h['materials']:
            if m['name'].startswith('glow:#'): m['name'] = 'glow:' + look.get('fx', '#ffffff')
    out = bytearray()
    for i, v in enumerate(bv): b = fresh.get(i) or data[v.get('byteOffset', 0):][:v['byteLength']]; out += b'\0' * (-len(out) % 4); v['byteOffset'] = len(out); v['byteLength'] = len(b); out += b
    out += b'\0' * (-len(out) % 4); h['buffers'][0]['byteLength'] = len(out); head = json.dumps(h, separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4)
    glb = struct.pack('<4sII', b'glTF', 2, 28 + len(head) + len(out)) + struct.pack('<I4s', len(head), b'JSON') + head + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out); open(f'{OUT}/{name}.bytes', 'wb').write(gzip.compress(glb, 9))
for name in NAMES or [n for n in looks.BY if os.path.exists(f'{SRC}/{n}.bytes')]: paint(name)
print('COATS done')
