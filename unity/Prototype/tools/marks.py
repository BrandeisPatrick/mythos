"""Clears the floor of a duel station for the real board, or lists what lies on it: blender -b -P marks.py -- list|cut land.bytes out.bytes [materials] [metres kept along the middle]
The land keeps its baked light: only the thin painted marks between floor and ankle inside the ring are taken out."""
import sys, gzip, struct, json, collections
import numpy as np
mode, src = sys.argv[sys.argv.index('--') + 1:][:2]; more = sys.argv[sys.argv.index('--') + 3:]; out = (more or [src])[0]; names = [x.split(':')[0] for x in more[1].split(',')] if len(more) > 1 else None; HOLD = dict(x.split(':') for x in more[1].split(',') if ':' in x) if names else {}; mid = float(more[2]) if len(more) > 2 else 0
raw = bytearray(gzip.open(src).read()); n = struct.unpack('<I', raw[4:8])[0]; h = json.loads(raw[8:8 + n]); at = 8 + n; du = h['duel']; c = np.array([du[0], du[2], du[1]]); a = -du[3]
WIDE, DEEP, LOW, TOP = 6.9, 5.9, .002, .075

def near(name, x, z, y):   # name:frame cuts only along the outlines of the six old lanes, name:lane what lies in them, name:up what lies in them above 1.5 mm
    how = HOLD.get(name)
    if not how: return np.ones(len(x), bool)
    dx = np.abs(x - np.clip(np.round(x / 3.6), -1, 1) * 3.6); dz = np.abs(np.abs(z) - 2.3); r = np.sqrt((dx / 1.7) ** 2 + (dz / 1.4) ** 2); b = np.maximum(dx / 1.65, dz / 1.35)
    return (b < 1.16) & (r > .72) if how == 'frame' else (b < 1.2) & (y > .0015) if how == 'up' else b < 1.16
mats = h['mats']; seen = collections.defaultdict(lambda: [0, 0, 9, -9]); cut = 0
for q in h['mesh']:
    nv, vo, ni, io, uv = q[1], q[2], q[3], q[4], q[5]; st = 24 if uv else 16; lo = np.array(q[6:9]); sz = np.array(q[9:12])
    if len(q) > 12 and q[12] >= 0: continue
    if (lo > c + 9).any() or (lo + sz < c - 9).any(): continue
    v = np.frombuffer(raw, np.uint8, nv * st, at + vo).reshape(nv, st); p = v[:, :8].copy().view('<u2')[:, :3] / 65535. * sz + lo; d = p - c; x = d[:, 0] * np.cos(a) - d[:, 2] * np.sin(a); z = d[:, 0] * np.sin(a) + d[:, 2] * np.cos(a)
    f = np.frombuffer(raw, '<u2', ni, at + io).reshape(-1, 3); inn = (np.abs(x) < WIDE) & (np.abs(z) < DEEP) & (np.abs(d[:, 1]) < TOP); t = inn[f].all(1); nm = mats[q[0]]['name'] + '/' + mats[q[0]]['kind']
    y = d[:, 1]; hi = y[f].max(1); e = np.linalg.norm(np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), axis=1) / 2
    if t.any(): s = seen[nm]; s[0] += int(t.sum()); s[1] += float(e[t].sum()); s[2] = min(s[2], float(y[f][t].min())); s[3] = max(s[3], float(hi[t].max()))
    k = t & (hi > LOW) if names is None else t & (mats[q[0]]['name'] in names) & (np.abs(z[f]).max(1) > mid) & near(mats[q[0]]['name'], x[f].mean(1), z[f].mean(1), hi)
    if mode == 'cut' and k.any():
        g = f.copy(); g[k] = g[k][:, :1]; raw[at + io:at + io + ni * 2] = g.astype('<u2').tobytes(); cut += int(k.sum())
def mend():
    """Floor that lay under a mark was baked in its shade: it takes the light of the open floor around it."""
    P, C, W = [], [], []
    for q in h['mesh']:
        nv, vo, uv = q[1], q[2], q[5]; st = 24 if uv else 16; lo = np.array(q[6:9]); sz = np.array(q[9:12])
        if len(q) > 12 and q[12] >= 0 or (lo > c + 9).any() or (lo + sz < c - 9).any(): continue
        v = np.frombuffer(raw, np.uint8, nv * st, at + vo).reshape(nv, st); d = v[:, :8].copy().view('<u2')[:, :3] / 65535. * sz + lo - c; x = d[:, 0] * np.cos(a) - d[:, 2] * np.sin(a); z = d[:, 0] * np.sin(a) + d[:, 2] * np.cos(a)
        up = v[:, 9].view('i1') > 110; i = np.flatnonzero(up & (np.abs(x) < WIDE) & (np.abs(z) < DEEP) & (np.abs(d[:, 1]) < .03))
        P.append(np.stack([x[i], z[i]], 1)); C.append(v[i, 12:15].astype(float)); W.append(at + vo + i * st + 12)
    P, C, W = np.concatenate(P), np.concatenate(C), np.concatenate(W); L = C @ [.3, .6, .1]; n = 0
    for i in range(len(P)):
        m = np.abs(P - P[i]).max(1) < 1.9; top = np.percentile(L[m], 75)
        if L[i] < .86 * top:
            g = m & (L >= .95 * np.percentile(L[m], 60)); w = 1 / (.3 + np.linalg.norm(P[g] - P[i], axis=1)); raw[W[i]:W[i] + 3] = np.clip((C[g] * w[:, None]).sum(0) / w.sum(), 0, 255).astype(np.uint8).tobytes(); n += 1
    print('MENDED', n, 'of', len(P), 'floor corners')
if mode == 'cut': mend()
for k, s in sorted(seen.items(), key=lambda q: -q[1][1]): print('  %-34s %6d faces %8.2f m2  y %.3f..%.3f' % (k, s[0], s[1], s[2], s[3]))
if mode == 'cut': open(out, 'wb').write(gzip.compress(bytes(raw), 6)); print('CUT', cut, out)
