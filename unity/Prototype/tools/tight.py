"""Packs lands, units and figures to about a third, without any loss: blender -b -P tight.py -- in_dir out_dir
Numbers of one sort are stored side by side, as steps from their neighbour or from the frame before. Pack.Open in the prototype puts the
file back together byte for byte; the sources stay in the plain form (MYL1, MYF1, MYU1), which the other tools read."""
import sys, os, gzip, struct, json, zlib
import numpy as np
SRC, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(OUT, exist_ok=True)
RAW, U16, U8, PLAIN, INDEX, U32 = range(6)
def zig(d, t): d = d.astype({2: 'i2', 1: 'i1', 4: 'i4'}[t]); b = t * 8 - 1; return ((d << 1) ^ (d >> b)).astype({2: '<u2', 1: 'u1', 4: '<u4'}[t])
def planes(z, t): return z.view('u1').reshape(-1, t).T.ravel().tobytes()
def column(a, start, stride, n, t): return np.lib.stride_tricks.as_strided(a[start:], (n, t), (stride, 1)).copy().view({1: 'u1', 2: '<u2', 4: '<u4'}[t]).ravel().astype('i8')
def steps(a, start, stride, n, t, back):
    v = column(a, start, stride, n, t)
    if back: v = v - column(a, start - back, stride, n, t)
    return planes(zig(np.diff(v, prepend=0), t), t)
def tight(raw):
    a = np.frombuffer(raw, 'u1'); hn = struct.unpack('<I', raw[4:8])[0]; h = json.loads(raw[8:8 + hn]); at = 8 + hn; runs = []
    def run(op, start, stride, n, back=0):
        if n == 0: return
        if op == RAW: d = raw[start:start + n]
        elif op == PLAIN: d = column(a, start, stride, n, 1).astype('u1').tobytes()
        elif op == INDEX:
            f = column(a, start, 2, n, 2); top = np.maximum.accumulate(np.concatenate([[-1], f[:-1]])) + 1 - f
            if top.min() < 0: return run(U16, start, 2, n)
            d = planes(top.astype('<u2'), 2)
        else: d = steps(a, start, stride, n, {U16: 2, U8: 1, U32: 4}[op], back)
        runs.append(struct.pack('<BBIII', op, stride, start, n, back) + d)
    if raw[:4] == b'MYL1':
        for q in h['mesh']:
            nv, vo, ni, io, uv = q[1], at + q[2], q[3], at + q[4], q[5]; s = 24 if uv else 16
            for o in (0, 2, 4): run(U16, vo + o, s, nv)
            for o in (8, 9, 10): run(PLAIN, vo + o, s, nv)
            for o in (12, 13, 14, 15): run(U8, vo + o, s, nv)
            if uv:
                for o in range(16, 24): run(PLAIN, vo + o, s, nv)
            run(INDEX, io, 2, ni)
    elif raw[:4] in (b'MYF1', b'MYU1') and 'frames' in h:
        nv, ni, nf, off = h['nv'], h['ni'], h['frames'], [at + x for x in h['off']]; run(U32, off[0], 4, ni); unit = raw[:4] == b'MYU1'; k = 3 if unit else 2
        if unit: run(U16, off[1], 4, nv); run(U16, off[1] + 2, 4, nv); run(U8, off[2], 1, nv)
        else:
            for o in range(4): run(U8, off[1] + o, 4, nv)
        for j in range(nf):
            p, n, s = off[k + j * 3:k + 3 + j * 3]; b = [0, 0, 0] if j == 0 else [p - off[k + j * 3 - 3], n - off[k + j * 3 - 2], s - off[k + j * 3 - 1]]
            for o in (0, 2, 4): run(U16, p + o, 8, nv, b[0])
            for o in (0, 1, 2): run(U8, n + o, 4, nv, b[1])
            for o in (0, 1, 2): run(U8, s + o, 4, nv, b[2])
    else: return None
    return b'MYZ1' + struct.pack('<III', len(raw), at, len(runs)) + raw[:at] + b''.join(runs)
def loose(z):
    n, head, runs = struct.unpack('<III', z[4:16]); a = np.zeros(n, 'u1'); a[:head] = np.frombuffer(z, 'u1', head, 16); i = 16 + head
    for _ in range(runs):
        op, stride, start, c, back = struct.unpack('<BBIII', z[i:i + 14]); i += 14; t = {RAW: 1, U16: 2, U8: 1, PLAIN: 1, INDEX: 2, U32: 4}[op]; b = np.frombuffer(z, 'u1', c * t, i); i += c * t
        if op == RAW: a[start:start + c] = b; continue
        v = b.reshape(t, -1).T.copy().view({1: 'u1', 2: '<u2', 4: '<u4'}[t]).ravel().astype('i8')
        if op == INDEX:
            f = np.empty(c, 'i8'); top = -1
            for j, x in enumerate(v.tolist()): y = top + 1 - x; f[j] = y; top = y if y > top else top
            v = f
        elif op != PLAIN:
            v = np.cumsum((v >> 1) ^ -(v & 1))
            if back: v = v + column(a, start - back, stride, c, t)
        w = np.lib.stride_tricks.as_strided(a[start:], (c, t), (stride, 1)); w[:] = (v & ((1 << 8 * t) - 1)).astype({1: 'u1', 2: '<u2', 4: '<u4'}[t]).view('u1').reshape(-1, t)
    return a.tobytes()
was = now = 0
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.bytes'): continue
    b = open(f'{SRC}/{f}', 'rb').read(); raw = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; z = tight(raw) if raw[:3] == b'MYL' or raw[:3] in (b'MYF', b'MYU') else None
    if z is None: o = b
    else: assert loose(z) == raw, f; o = gzip.compress(z, 9)
    if len(o) > len(b): o = b
    open(f'{OUT}/{f}', 'wb').write(o); was += len(b); now += len(o); print('%-26s %7.2f -> %6.2f MB' % (f, len(b) / 1e6, len(o) / 1e6), flush=True)
print('TIGHT %.1f -> %.1f MB' % (was / 1e6, now / 1e6))
