"""Mammorth, Bone Titan: a giant skeleton mammoth with a cathedral of ribs round a pale jade fire.

On top of the kit this script adds:
  mantle()  a smooth cape of hair over the hump; every lock is a tapered tube laid along it, in even overlapping rows
  seat()    finds the skin under a point, so that diadem and eye rings sit on the skull
  play()    clips written out frame by frame, with springs for hair, trunk, tail and fire
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *  # noqa: E402,F403
from forge import _stitch  # noqa: E402

A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
sin, cos, pi = np.sin, np.cos, np.pi
rad = math.radians


class Figure(Monster):
    """The kit's monster, plus parts whose weights are given outright: g.w = ('map', {bone: weights}, 0)."""

    def add(s, geo, *a, **kw):
        if geo.mat.startswith('glow'):       # the arena gives glowing parts twice their light: keep the colour below white
            geo = geo.copy()
            geo.col[:, :3] *= .72
        if geo.surf is None and geo.mat.split(':')[0] not in ('fx', 'glow'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        if g.w[0] != 'map':
            return super()._weights(g)
        t = sum(g.w[1].values())
        return {n: w / t for n, w in g.w[1].items() if w.max() > 0}


# ---------------------------------------------------------------- surfaces and ornaments


def rings(rows, close=False, sharp=60):
    """Closed rows of points (n x 3 each) joined into one skin."""
    return _stitch([np.asarray(r, float) for r in rows], close, sharp)


def bands(rows, sharp=60, close=False):
    """rows: [(points, colour)...]. A skin whose colour changes exactly at a row."""
    g = rings([p for p, _ in rows], close, sharp)
    c = np.concatenate([np.tile(rgb(c), (len(p), 1)) if np.ndim(c) < 2 else np.asarray(c) for p, c in rows])
    g.col[:len(c), :3] = c
    return g


def onto(g, fn):
    """Lay a flat part (XZ plane, front -Y) on a surface: fn(x, z) -> points. Its thickness follows the normal."""
    x, y, z = g.v.T
    e = 1e-3
    p = fn(x, z)
    n = np.cross(fn(x + e, z) - fn(x - e, z), fn(x, z + e) - fn(x, z - e))
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    g.p0 = g.v.copy()
    g.v = p + n * -y[:, None]
    return g


def flat(outline, thick=.012, bulge=.006, n=3):
    """A thin domed piece from a star-shaped outline, open at the back."""
    o = np.asarray(outline, float)
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    c, k = o.mean(0), len(o)
    lay = lambda t, y: np.stack([(c + (o - c) * t)[:, 0], np.full(k, y), (c + (o - c) * t)[:, 1]], 1)
    rs = [lay(1, 0), lay(1, -thick * .7), lay(.92, -thick - bulge * .1)]
    rs += [lay(t, -thick - bulge * (1 - t * t)) for t in np.linspace(.92, 0, n + 1)[1:-1]]
    return _stitch(rs + [np.array([[c[0], -thick - bulge, c[1]]])], False, 60)


def closed(o, k=5):
    o = np.asarray(o, float)
    return spline(np.vstack([o, o[:1]]), k)[:-1]


def oval(rx, rz=None, n=28, cx=0, cz=0):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.stack([cx + rx * cos(a), cz + (rz or rx) * sin(a)], 1)


def flame(w, h, lean=0.0, n=9):
    """Outline of one clean flame tongue standing on z = 0."""
    t = np.linspace(0, 1, n) ** 1.6
    half = w / 2 * (sin(pi * np.minimum(t ** .62, 1)) ** .8) * (1 - .25 * t) * 1.12
    mid = lean * w * sin(pi * t * .5) * t ** 1.5 + .22 * w * lean * sin(2 * pi * t)
    return np.vstack([np.stack([mid + half, t * h], 1), np.stack([mid - half, t * h], 1)[-2:0:-1]])


def fxg(g, c, al=1.0):
    return g.paint(c, alpha=al).use('fx')


def flatring(R, w, c0, c1, c2=None, al=(1, 1, 1), seg=72, axis='z', at=(0, 0, 0)):
    """A flat ring with a crisp outer edge: colours and alphas from the inside to the outside."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    c2 = c2 or c1
    v, col, f = [], [], []
    for r, c, q in zip((R - w, R - w * .45, R), (c0, c1, c2), al):
        x, y = r * cos(a), r * sin(a)
        v.append(np.stack([x, y, 0 * a], 1) if axis == 'z' else np.stack([x, 0 * a, y], 1))
        col.append(np.tile([*rgb(c), q], (seg, 1)))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(2):
            f.append((k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i))
    return Geo(np.vstack(v) + np.asarray(at, float), f, np.vstack(col), 'fx', 180)


# ---------------------------------------------------------------- moves: every pose is written out frame by frame


def pchip(f, keys):
    """Smooth through {frame: value} without overshoot, so holds hold."""
    fr = sorted(keys)
    x, y = np.asarray(fr, float), np.asarray([keys[q] for q in fr], float)
    if len(x) == 1 or f <= x[0]:
        return y[0]
    if f >= x[-1]:
        return y[-1]
    h = np.diff(x)
    d = np.diff(y, axis=0) / (h if y.ndim == 1 else h[:, None])
    k = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b, w1, w2 = d[i - 1], d[i], 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        k[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b)), 0)
    i = min(int(np.searchsorted(x, f, 'right')) - 1, len(x) - 2)
    t = (f - x[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * k[i]
            + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * k[i + 1])


def track(L, keys):
    """{frame: value} -> one value for each frame 0..L."""
    return np.array([pchip(f, keys) for f in range(L + 1)], float)


def spring(x, w=.55, z=.32, loop=False):
    """Damped follower of a signal, one value a frame."""
    x = np.asarray(x, float)
    y, v, out = x[0] * 1.0, x[0] * 0.0, np.zeros_like(x)
    for r in range(3 if loop else 1):
        for f in range(len(x)):
            for _ in range(4):
                v = v + (w * w * (x[f] - y) - 2 * z * w * v) / 4
                y = y + v / 4
            out[f] = y
    return out


quat = lambda r: Euler([rad(v) for v in r], 'XYZ').to_quaternion()


def mat(rot=(0, 0, 0), loc=(0, 0, 0), sc=1.0, about=(0, 0, 0)):
    """The 4x4 that turns and scales about a point, then moves."""
    S = Matrix.Diagonal((*((sc,) * 3 if np.isscalar(sc) else sc), 1))
    return Matrix.Translation(Vector(about) + Vector(loc)) @ quat(rot).to_matrix().to_4x4() @ S @ Matrix.Translation(-Vector(about))


def norm(k):
    k = dict(k) if isinstance(k, dict) else {'rot': k}
    return dict(rot=tuple(k.get('rot', (0, 0, 0))), loc=tuple(k.get('loc', (0, 0, 0))), scale=k.get('scale', 1))


def world(pose, bone):
    """Where a pose carries the points of a bone: a 4x4 from rest to posed space."""
    M = Matrix.Identity(4)
    chain = []
    while bone:
        chain.append(bone)
        bone = m.bones[bone][2]
    for b in reversed(chain):
        k = norm(pose.get(b, (0, 0, 0)))
        M = M @ mat(k['rot'], k['loc'], k['scale'], m.bones[b][0])
    return M


def place_bone(pose, bone, W):
    """Give a bone the world matrix W, whatever its parent does. Uniform scales only."""
    par = m.bones[bone][2]
    M = (world(pose, par) if par else Matrix.Identity(4)).inverted() @ W
    h = Vector(m.bones[bone][0])
    l, q, sc = M.decompose()
    pose[bone] = dict(rot=tuple(math.degrees(v) for v in q.to_euler('XYZ')), loc=tuple(M @ h - h), scale=sc[0])


def play(name, L, fn, step=2, extra=(), **kw):
    """Turn fn(frame) -> {bone: absolute pose} into a clip. Frame 0 of the first clip is the stance."""
    if not m._stance:
        m.stance({b: norm(k) for b, k in fn(0).items() if not b.startswith('fx')})
    st = {b: norm(k) for b, k in m._stance.items()}
    frames = sorted({*range(0, L + 1, step), L, *extra})
    poses = [{b: norm(k) for b, k in fn(f).items()} for f in frames]
    off_ = lambda i, b: not 0 <= i < len(poses) or b not in poses[i] or (np.ndim(poses[i][b]['scale']) == 0 and poses[i][b]['scale'] <= 2 * HIDDEN)
    keys = {}
    for i, (f, p) in enumerate(zip(frames, poses)):
        d = {}
        for b in m.bones:                     # an effect that is off waits inside the body, so that it never widens the picture
            if b.startswith('fx') and off_(i, b):
                near = [q for q in (i - 1, i + 1) if not off_(q, b)]
                p[b] = dict(rot=poses[near[0]][b]['rot'], loc=poses[near[0]][b]['loc'], scale=HIDDEN) if near else dict(rot=(0, 0, 0), loc=tuple(A(0, 0, .6) - m.bones[b][0]), scale=HIDDEN)
        for b, k in p.items():
            s0 = st.get(b, norm({}))
            if b.startswith('fx') and not np.ndim(k['scale']):
                k['scale'] = max(float(k['scale']), HIDDEN)
            e = (quat(k['rot']) @ quat(s0['rot']).inverted()).to_euler('XYZ')
            d[b] = dict(rot=tuple(math.degrees(v) for v in e), loc=tuple(np.subtract(k['loc'], s0['loc'])), scale=k['scale'])
        keys[f] = d
    m.clip(name, L, keys, **kw)


def pop(f, a, b, c, d, big=1.0, end=0.0):
    """0 before a, grows to `big` at b, keeps it until c, gone at d."""
    if f <= a or f >= d:
        return 0.0
    if f < b:
        t = (f - a) / (b - a)
        return big * (1 - (1 - t) ** 2.2)
    if f <= c:
        return big
    return big + (end - big) * ((f - c) / (d - c)) ** 1.6


def turn(profile, seg=64, res=1, sharp=70, inside=False):
    """Revolve an open profile (radius, z) about Z without caps."""
    p = spline(profile, res) if res > 1 else np.asarray(profile, float)
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    g = rings([np.stack([r * cos(a), r * sin(a), np.full(seg, z)], 1) if r > 1e-5 else A(0, 0, z)[None] for r, z in p], False, sharp)
    n = g.normals()
    out = (n[:, :2] * g.v[:, :2]).sum() + (n[:, 2] * (g.v[:, 2] - p[:, 1].mean())).sum()
    if (out < 0) != inside:
        g.f = [q[::-1] for q in g.f]
    return g


def trim(fn, prof, c0, c1=None, mt='cloth', sharp=70):
    """A raised border as a piece of its own: fn(u, lift) -> closed row; prof: [(u, lift)...] with both edges sunk in."""
    g = rings([fn(u, o) for u, o in prof], False, sharp)
    k = len(g.v) // len(prof)
    t = np.repeat(np.linspace(0, 1, len(prof)), k)
    g.col[:, :3] = mix(c0, c1 or c0, t)
    return g.use(mt)

m = Figure('mammorth', 'Mammorth, Bone Titan', attribute='WATER', type='Beast', level=7, atk=2800, defense=2100,
           accent='#8ff0d0', deck='Undead', role='ace', range='melee', reach=4.4,
           lore='The last winter buried him standing, and the ice was the first to give way. '
                'Where his heart had been the cold itself took up lodging, and it has kept the fire burning ever since.')

BONE0, BONE1, BONE2 = '#cdb78e', '#f3e4c4', '#fffaf0'
FROST0, FROST1, FROST2, FROST3 = '#1f6353', '#4a9f88', '#93dac1', '#eafbf3'
GOLD0, GOLD1, GOLD2 = '#9a5a18', '#d99a34', '#ffd471'
NIGHT = '#0c2c26'
FIRE = 'glow:#5fe0b4'

# The pictures subdivide every surface once more, so the model itself can be lean.
_tube, _ball, _lathe, _ring = tube, ball, lathe, ring


def tube(path, r, sides=12, res=5, **kw):
    return _tube(path, r, max(6, round(sides * .64)) if sides > 6 else sides, max(2, round(res * .75)) if res > 1 else 1, **kw)


def ball(r=1.0, seg=20, rings=12, sharp=180):
    return _ball(r, max(10, round(seg * .60)), max(6, round(rings * .60)), sharp)


def lathe(p, seg=24, res=1, sharp=40):
    return _lathe(p, round(seg * .64), 2 if res > 2 else res, sharp)


def ring(R=1.0, r=.05, seg=32, sides=8, **kw):
    return _ring(R, r, round(seg * .75), max(6, round(sides * .7)), **kw)


X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
bone_ = lambda g, lo=None, hi=None: g.grad(BONE1, BONE2, 'z', lo, hi).use('bone').surface('smooth')
gold = lambda g: g.grad(GOLD1, GOLD2, 'z').use('metal')

# ---------------------------------------------------------------- skeleton
PELV, MID, CH = A(0, 1.22, 2.02), A(0, .62, 2.38), A(0, -.10, 2.56)
NK, SK = A(0, -.78, 2.62), A(0, -1.08, 2.66)
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('pelvis', PELV, PELV + A(0, .3, 0), 'root')
m.bone('spine', PELV + A(0, -.05, .1), MID, 'pelvis')
m.bone('chest', MID, CH, 'spine')
m.bone('fire', (0, .22, 1.62), (0, .22, 2.0), 'chest')
m.bone('neck', NK, SK, 'chest')
m.bone('skull', SK, SK + A(0, -.5, .1), 'neck')
m.bone('jaw', (0, -1.45, 2.08), (0, -1.75, 1.75), 'skull')
SHF, KNF, ANF = A(.50, -.72, 1.98), A(.575, -.62, 1.12), A(.575, -.74, .34)
SHH, KNH, ANH = A(.40, 1.18, 1.80), A(.50, .98, 1.05), A(.50, 1.20, .34)
for n, a, b, c, par in (('f', SHF, KNF, ANF, 'chest'), ('h', SHH, KNH, ANH, 'pelvis')):
    m.bone(f'{n}leg1.L', a, b, par)
    m.bone(f'{n}leg2.L', b, c, f'{n}leg1.L')
    m.bone(f'{n}foot.L', c, c + A(0, -.28, -.2), f'{n}leg2.L')
TUSK = [(.30, -1.82, 1.98), (.52, -2.14, 1.54), (.92, -2.50, 1.28), (1.32, -2.86, 1.42), (1.52, -3.10, 1.86), (1.46, -3.16, 2.36), (1.22, -3.04, 2.74)]
TR = [.158, .165, .152, .130, .100, .062, 0]
m.bone('tusk.L', TUSK[0], TUSK[2], 'skull')
m.mirror_bones()
TK = [(0, -1.86, 2.18), (0, -2.12, 1.86), (0, -2.24, 1.46), (0, -2.20, 1.06), (0, -2.20, .72), (0, -2.40, .48), (0, -2.66, .52)]
trunk = m.chain('trunk', TK, 'skull')
TL = [(0, 1.48, 2.02), (0, 1.70, 1.84), (0, 1.84, 1.56), (0, 1.90, 1.26), (0, 1.96, .98)]
tail = m.chain('tail', TL, 'pelvis')

# ---------------------------------------------------------------- spine
_sp = spline([(0, 1.42, 2.10), (0, 1.22, 2.24), (0, .80, 2.46), (0, .35, 2.62), (0, -.10, 2.72), (0, -.55, 2.72), (0, -.95, 2.68)], 14)
_sd = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_sp, axis=0), axis=1))])
sp_at = lambda s: np.array([np.interp(s, _sd, _sp[:, k]) for k in range(3)])
sp_y = lambda y: np.interp(-y, -_sp[:, 1], _sp[:, 2])
SB = ['pelvis', 'spine', 'chest', 'neck']


def by_y(g, y=None):
    """Weights along the back: a stiff part takes them from one point."""
    yy = g.v[:, 1] if y is None else np.full(len(g.v), float(y))
    a, b, c = smoothstep(yy, 1.10, .85), smoothstep(yy, .72, .35), smoothstep(yy, -.70, -.95)
    g.w = ('map', {'pelvis': 1 - a, 'spine': a * (1 - b), 'chest': a * b * (1 - c), 'neck': a * b * c}, 0)
    return m.add(g)


by_y(bone_(tube(_sp[::6], [.11] * len(_sp[::6]), 18, 4, up=(1, 0, 0))))
NV = 9
for i in range(NV):                            # vertebrae: a saddle and a blade that leans back, growing towards the hump
    k = i / (NV - 1)
    s = .06 + 1.55 * k
    p, d = sp_at(s), unit(sp_at(s + .03) - sp_at(max(s - .03, 0)))
    up = unit(np.cross(d, X))
    up = up if up[2] > 0 else -up
    z = 1 + .35 * k
    by_y(bone_(ball((.165 * z, .080, .125 * z), 28, 16).aim(p + up * .01, up, d)), p[1])
    q = [p + up * .04, p + up * .13 * z - d * .02, p + up * .22 * z - d * .07, p + up * .27 * z - d * .11]
    by_y(tube(q, [(.052, .090), (.050, .088), (.050, .072), (.036, .048)], 16, 5, up=tuple(np.cross(d, X))).grad(BONE1, FROST3, 'z').use('bone').surface('smooth'), p[1])

# ---------------------------------------------------------------- the cathedral of ribs
NR = 8
for i in range(NR):
    k = i / (NR - 1)
    y = 1.00 - 1.42 * k
    top = sp_y(y) - .02
    big = sin(pi * (.22 + .62 * k)) ** .8
    rx, zc, bot = .50 + .27 * big, 1.92 + .10 * k, 1.42 - .20 * big
    th = np.radians(np.linspace(88, -66, 13))
    up, dn = top - zc, (zc - bot) / sin(rad(66))
    for q in (1, -1):
        p = np.stack([q * rx * cos(th) ** .92, y + .16 * sin(np.linspace(0, pi * .8, 13)), zc + np.where(sin(th) > 0, up, dn) * sin(th)], 1)
        r = np.stack([.058 - .022 * np.linspace(0, 1, 13) ** 2, .046 - .014 * np.linspace(0, 1, 13)], 1) * (1 + .12 * big)
        g = tube(p, r, 14, 3, up=(0, 1, 0)).grad(FROST2, BONE2, 'z', bot - .25, zc - .02).use('bone').surface('smooth')
        by_y(g, y)
keel = tube([(0, -.52, 1.40), (0, -.10, 1.27), (0, .35, 1.25), (0, .72, 1.34)], [(.10, .055), (.125, .062), (.115, .058), (.07, .045)], 20, 6, up=(0, 0, 1))
m.add(keel.grad(FROST2, BONE2, 'z', 1.15, 1.45).use('bone').surface('smooth'), 'chest')

# Pelvis: two broad smooth wings on the end of the spine.
pel = [ball((.17, .20, .15), 28, 18).move(0, 1.32, 2.12)]
for q in (1, -1):
    pel.append(tube([(q * .06, 1.26, 2.18), (q * .24, 1.10, 2.26), (q * .42, 1.06, 2.12), (q * .47, 1.12, 1.92)], [(.12, .11), (.20, .085), (.21, .085), (.14, .10)], 22, 6, up=(0, 1, 0)))
    pel.append(ball(.165, 26, 18).move(q * SHH[0], SHH[1], SHH[2] + .02))
pv = fuse(pel, voxel=.022, smooth=7, tris=3200)
m.add(bone_(pv, 1.6, 2.2), 'pelvis')

# ---------------------------------------------------------------- the cold fire in his chest
FC = A(0, .30, 1.94)
core = ball((.40, .56, .36), 40, 26).move(*FC)
core.warp(lambda v: v + np.stack([0 * v[:, 0], 0 * v[:, 0], .10 * smoothstep(v[:, 2], FC[2], FC[2] + .3) * cos(v[:, 1] * 9)], 1))
t = smoothstep(core.v[:, 2], FC[2] - .30, FC[2] + .34)
core.col[:, :3] = mix('#f0fff8', '#4fd0a2', t)
m.add(core.use(FIRE), 'fire')
flm = []
for i in range(7):
    y = FC[1] - .48 + .96 * i / 6
    for q in ((0,) if i % 2 else (-1, 1)):
        n = m.bone(f'flame{len(flm)}', (q * .16, y, FC[2] + .06), (q * .16, y, FC[2] + .40), 'fire')
        h = (.58 if q == 0 else .46) * (1 - .25 * abs(i - 3) / 3)
        x = q * .21
        p = [(x, y, FC[2] - .05), (x * 1.15, y + .02, FC[2] + h * .40), (x * .90, y + .09, FC[2] + h * .85), (x * 1.0, y + .19, FC[2] + h * 1.25)]
        g = tube(p, [.14, .155, .10, 0], 18, 6, cap='flat')
        g.col[:, :3] = mix('#a6f3d5', '#1f8a6c', smoothstep(g.v[:, 2], FC[2], FC[2] + h * 1.15))
        m.add(g.use(FIRE), n)
        flm.append(n)

# ---------------------------------------------------------------- legs
nailz = [(-.62, .135), (-.21, .15), (.21, .15), (.62, .135)]
for n, S, K, E, k in (('f', SHF, KNF, ANF, 1.0), ('h', SHH, KNH, ANH, .94)):
    b1, b2, b3 = f'{n}leg1.L', f'{n}leg2.L', f'{n}foot.L'
    d1, d2 = unit(K - S), unit(E - K)
    L1, L2 = np.linalg.norm(K - S), np.linalg.norm(E - K)
    m.add(bone_(tube([S, S + d1 * .16, S + d1 * L1 * .5, K - d1 * .16, K], np.array([.165, .150, .108, .130, .155]) * k, 26, 6)), b1, mirror=True)
    m.add(gold(ring(.128 * k, .030, 40, 14).aim(S + d1 * L1 * .60, d1)), b1, mirror=True)
    m.add(ball(.158 * k, 30, 20).move(*K).paint(BONE2).use('bone').surface('smooth'), b2, mirror=True)
    cap_ = plate(closed([(0, -.13), (.085, -.07), (.10, .04), (.055, .13), (-.055, .13), (-.10, .04), (-.085, -.07)], 4), .04, .035, 4)
    m.add(gold(cap_.aim(K + A(0, -.150 * k, .0), (0, -.05, 1), (0, -1, 0))), b2, mirror=True)
    m.add(ball((.036, .022, .046), 20, 12).move(*(K + A(0, -.218 * k, .01))).grad(FROST1, '#c4f7e2', 'z').use(FIRE), b2, mirror=True)
    m.add(tube([K, K + d2 * .14, K + d2 * L2 * .5, E - d2 * .06, E + d2 * .06], np.array([.150, .128, .108, .135, .16]) * k, 26, 6).grad(FROST3, BONE2, 'z').use('bone').surface('smooth'), b2, mirror=True)
    F = E * [1, 1, 0]
    ft = lathe([(0, 0), (.20, .004), (.262, .030), (.270, .085), (.248, .165), (.205, .255), (.165, .330), (.12, .36), (0, .37)], 44, 3)
    ft.warp(lambda v: v * [1, 1.10, 1] + [0, -.05, 0])
    m.add(ft.move(*F).grad(FROST2, BONE2, 'z', -.05, .24).use('bone').surface('smooth'), b3, mirror=True)
    for a, r in nailz:
        p = F + A(.250 * sin(a), -.05 - .282 * cos(a), .070)
        m.add(ball((.070, .060, .078), 20, 14).move(*p).grad(FROST1, FROST2, 'z').use('bone').surface('smooth'), b3, mirror=True)
    # a cuff of soft hair above the foot
    NC = 11
    for i in range(NC):
        a = 2 * pi * i / NC
        o = A(sin(a), -cos(a), 0)
        P0 = F + A(0, 0, .50)
        p = [P0 + o * .10, P0 + o * .175 - Z * .02, P0 + o * .235 - Z * .13, P0 + o * .275 - Z * .25, P0 + o * .325 - Z * .33]
        g = tube(p, [(.040, .030), (.078, .040), (.086, .042), (.056, .030), (0, 0)], 10, 4, up=tuple(o), cap='flat')
        m.add(g.grad(FROST3, FROST1, 'z').use('cloth'), b2, mirror=True)
    m.add(gold(ring(.150, .032, 40, 14).move(*(F + A(0, 0, .515)))), b2, mirror=True)

# ---------------------------------------------------------------- tail
tp = spline(TL, 6)
m.add(bone_(tube(tp[:20:3], np.linspace(.085, .045, 7), 14, 3, up=(1, 0, 0))), bones=['pelvis', *tail], power=5)
for i in range(7):
    p = tp[2 + int(i * 2.6)]
    r = .115 - .008 * i
    q = unit(tp[min(3 + int(i * 2.6), 23)] - p)
    m.add(ball((r, r, r * .62), 22, 12).aim(p, q).paint(BONE2).use('bone').surface('smooth'), tail[min(int((2 + i * 2.6) / 6), 3)])
for i in range(7):
    a = 2 * pi * i / 7
    o = A(cos(a), sin(a) * .8, 0) * (1 if i else 1)
    P0 = A(*TL[3])
    p = [P0 + A(0, 0, .06), P0 + o * .07 + A(0, .02, -.08), P0 + o * .11 + A(0, .06, -.28), P0 + o * .05 + A(0, .12, -.52)]
    m.add(tube(p, [.04, .062, .056, 0], 12, 5, cap='flat').grad(FROST3, FROST1, 'z').use('cloth'), tail[3])
m.add(gold(ring(.066, .026, 28, 12).aim(A(*TL[3]) + A(0, 0, .055), (0, .1, -1))), tail[2])

# ---------------------------------------------------------------- mantle of long soft hair
MC = A(0, -.52, 0)
_mp = spline([(0, .02, 3.09), (.10, .22, 3.07), (.24, .46, 2.97), (.38, .66, 2.78), (.52, .80, 2.50), (.68, .89, 2.12), (.84, .94, 1.76), (1, .97, 1.40), (1.15, .99, 1.06)], 8)
ML = lambda a: .50 + .36 * sin(np.asarray(a)) ** 2 + .02 * cos(a)          # long at the sides, short over neck and back


def mantle(a, t, off=0.0):
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float))
    s = t * ML(a)
    r = np.interp(s, _mp[:, 0], _mp[:, 1]) + off
    z = np.interp(s, _mp[:, 0], _mp[:, 2]) + off * .35
    return MC + np.stack([r * sin(a), -r * cos(a) * .80, z], -1)


NM = 10
for i in range(NM):
    a = 2 * pi * (i + .5) / NM
    m.bone(f'hairA{i}', mantle(a, .42), mantle(a, .75), 'chest')
    m.bone(f'hairB{i}', mantle(a, .75), mantle(a, 1.05), f'hairA{i}')


def hair_w(g, a, t):
    q = ((np.asarray(a) % (2 * pi)) / (2 * pi) * NM - .5) % NM
    k = np.floor(q).astype(int) % NM
    f = smoothstep(q - np.floor(q))
    lo, lb = smoothstep(t, .30, .62), smoothstep(t, .62, .98)
    w = {'chest': 1 - lo}
    for i in range(NM):
        s = (k == i) * (1 - f) + ((k + 1) % NM == i) * f
        w[f'hairA{i}'], w[f'hairB{i}'] = lo * s * (1 - lb), lo * s * lb
    g.w = ('map', w, 0)
    return g


am = np.linspace(0, 2 * pi, 60, endpoint=False)
ts = np.linspace(0, .97, 17)
g = rings([mantle(am, t, -.030) if i else mantle(0, 0, -.02)[None] for i, t in enumerate(ts)], False, 180)
g.col[:, :3] = mix(FROST0, FROST1, smoothstep(np.concatenate([[0], np.repeat(ts[1:], 60)]), .2, 1))
m.add(hair_w(g.use('cloth'), np.concatenate([[0], np.tile(am, 16)]), np.concatenate([[0], np.repeat(ts[1:], 60)])))
ROWS = ((14, .06, .46, .0), (18, .24, .50, .5), (20, .44, .52, .0), (22, .64, .50, .5))
for ri, (n, t0, ln, sh_) in reversed(list(enumerate(ROWS))):
    for i in range(n):
        a0 = 2 * pi * (i + sh_) / n
        u = np.linspace(0, 1, 7)
        side = np.sign(sin(a0)) or 1
        a = a0 + .10 * side * sin(u * pi * .9) * u                # every lock sweeps back a little
        lift = .012 + .044 * sin(pi * np.minimum(u * 1.05, 1)) + .034 * (3 - ri) + .062 * u ** 3
        P = mantle(a, t0 + ln * u, lift)
        half = (mantle(a0 + pi / n, t0 + ln * .5) - mantle(a0 - pi / n, t0 + ln * .5))
        W_ = min(np.linalg.norm(half) * .60, .19)
        out = unit(P[3] - MC - A(0, 0, 2.0))
        tn = unit(P[4] - P[2])
        w = np.array([.45, .86, 1.0, .96, .78, .46, 0]) * W_
        g = tube(P, np.stack([w, w * .42], 1), 13, 3, up=tuple(out), cap='flat')
        # the oval must lie flat on the cape: its wide side runs across the lock
        c = spline(P, 2)
        near = np.argmin(np.linalg.norm(g.v[:, None] - c[None], axis=2), axis=1) / (len(c) - 1)
        g.col[:, :3] = np.where((near < .50)[:, None], mix(FROST0, FROST1, smoothstep(near, 0, .50)), mix(FROST1, FROST2, smoothstep(near, .50, .82)))
        g.tint(FROST3, smoothstep(near, .70, .95) * .9)
        m.add(hair_w(g.use('cloth'), np.full(len(g.v), a0), t0 + ln * near))

# What the player sees from behind: a great clasp on the hump, a chain of gold plates to both shoulders.
TOPC = mantle(0, 0, .150) + A(0, .03, 0)
TN = unit(A(0, .20, .98))
_n = len(m.parts)
m.add(gold(lathe([(0, -.03), (.20, -.03), (.262, -.012), (.275, .018), (.255, .046), (.215, .052), (.198, .040), (.0, .040)], 64, 3).aim(TOPC, TN, (0, -1, 0))), 'chest')
m.add(lathe([(0, .030), (.185, .034), (.180, .060), (.12, .085), (0, .095)], 56, 3).aim(TOPC, TN, (0, -1, 0)).grad(FROST0, FROST1, 'z').use('skin'), 'chest')
sx, sy = X, np.cross(TN, X)
for i in range(6):                             # a snow star of six smooth arms
    a = 2 * pi * i / 6 + pi / 6
    d = sx * cos(a) + sy * sin(a)
    m.add(plate(closed([(-.012, .03), (.012, .03), (.030, .095), (0, .165), (-.030, .095)], 3), .016, .012, 2).aim(TOPC + TN * .088 - TN * .0, d - TN * .16, TN).grad('#c4f7e2', '#ffffff', 'z').use(FIRE), 'chest')
m.add(ball((.046, .046, .026), 28, 14).aim(TOPC + TN * .104, TN).paint('#ffffff').use(FIRE), 'chest')
for g in m.parts[_n:]:                         # the clasp sits where all the locks meet
    g.v = TOPC + (g.v - TOPC) * 1.30
for q in (1, -1):
    for i in range(5):
        a = pi - q * (.52 + .30 * i)
        t = .30 + .012 * i
        p = mantle(a, t, .235)
        o = unit(p - (MC + A(0, 0, 2.05)))
        nx = unit(mantle(a - q * .05, t, .1) - p)
        s = 1 - .06 * i
        pl = plate(closed([(-.105 * s, 0), (0, -.080 * s), (.105 * s, 0), (0, .080 * s)], 4), .034, .026, 3)
        m.add(gold(pl.aim(p, np.cross(nx, o), o)), 'chest')
        m.add(ball((.030, .018, .030), 18, 10).aim(p + o * .042, np.cross(nx, o), o).paint(FROST2).use(FIRE), 'chest')

# ---------------------------------------------------------------- skull
parts = [ball((.44, .46, .44), 44, 30).move(0, -1.28, 2.74),
         tube([(0, -.70, 2.60), (0, -.98, 2.66)], [.20, .24], 22, 4)]
for q in (1, -1):
    parts.append(ball((.30, .36, .34), 36, 24).move(q * .155, -1.27, 2.92))                               # twin domes
    parts.append(tube([(q * .20, -1.40, 2.50), (q * .27, -1.66, 2.20), (q * .30, -1.84, 1.96)], [.25, .215, .195], 28, 6))   # tusk sockets
    parts.append(tube([(q * .34, -1.52, 2.62), (q * .455, -1.42, 2.47), (q * .42, -1.24, 2.50), (q * .28, -1.12, 2.66)], [.085, .078, .075, .07], 18, 6))
    parts.append(tube([(q * .16, -1.68, 2.80), (q * .33, -1.62, 2.82), (q * .47, -1.44, 2.76)], [.085, .105, .075], 18, 6))    # brows
parts.append(tube([(0, -1.50, 2.62), (0, -1.74, 2.36), (0, -1.88, 2.16)], [.30, .235, .20], 28, 6))
sk = fuse(parts, voxel=.021, smooth=7, tris=9000)
sk.grad(BONE1, BONE2, 'z', 1.9, 2.8)
sk.tint(FROST2, lambda v, n: .55 * smoothstep(v[:, 2], 2.12, 1.86))
EYEP = A(.34, -1.56, 2.60)
SKIN = BVHTree.FromPolygons([tuple(p) for p in sk.v], [tuple(q) for q in sk.f])


def seat(p, d):
    """The skull's surface at p, looked at from outside along d: point and normal."""
    d = unit(d)
    h = SKIN.ray_cast(Vector(np.asarray(p, float) + d * 1.5), Vector(-d), 3)
    n = np.array(h[1])
    return np.array(h[0]), n if n.dot(d) > 0 else -n


# Eyes: deep round sockets with a cold light in them, under a heavy brow.
ed = unit(A(.62, -.76, .18))
ep, en = seat(A(.34, -1.50, 2.60), ed)
en = unit(en + ed)
up = unit(Z - en * en[2])
ox = np.cross(up, en)                                                        # towards the temple
SHADE, HOLLOW = '#17443c', '#5f7f70'


def dusk(v, n):
    """Where the skull is hollow it is dark: round the eyes, along the root of the trunk, under brow and diadem, at the temples."""
    x = np.abs(v[:, 0]); w = np.stack([x, v[:, 1], v[:, 2]], 1)
    eye = smoothstep(np.linalg.norm((w - (ep - en * .02)) * [1, 1, 1.12], axis=1), .34, .20)
    front = smoothstep(v[:, 1], -1.42, -1.60)
    groove = np.exp(-((x - (.115 + .10 * (2.62 - v[:, 2]))) / .050) ** 2) * smoothstep(v[:, 2], 2.72, 2.45) * front
    keel = .55 * np.exp(-(v[:, 0] / .060) ** 2) * smoothstep(v[:, 2], 2.86, 2.70) * smoothstep(v[:, 2], 2.16, 2.34) * front
    band = .60 * np.exp(-((v[:, 2] - 2.845 + .10 * x) / .045) ** 2) * front
    temple = .75 * smoothstep(x, .36, .47) * smoothstep(np.abs(v[:, 2] - 2.72), .22, .08) * smoothstep(v[:, 1], -1.42, -1.25)
    return np.clip(np.maximum.reduce([.95 * eye, .85 * groove, keel, band, temple]), 0, 1)


sk.tint(HOLLOW, lambda v, n: np.clip(dusk(v, n) * 1.6, 0, 1) * .85)
sk.tint(SHADE, lambda v, n: smoothstep(dusk(v, n), .45, 1.0) * .92)
m.add(sk.use('bone').surface('smooth'), 'skull')
m.add(ball((.172, .050, .138), 36, 18).aim(ep - en * .004, up, en).paint('#04100e').use('skin'), 'skull', mirror=True)
rim = [ep + en * .022 + ox * .185 * cos(b) + up * (.150 * sin(b) + .030 * cos(b)) for b in np.linspace(0, 2 * pi, 40, endpoint=False)]
m.add(tube([*rim, rim[0]], .026, 10, 1, cap='none', sharp=180).paint(tuple(mix(BONE0, HOLLOW, .45))).use('bone').surface('smooth'), 'skull', mirror=True)
m.add(ball((.060, .022, .030), 26, 14).rot(0, 0, 0).aim(ep + en * .046 - up * .018 - ox * .012, unit(up + ox * -.30), en).paint('#8dffdf').use('glow:#4dffc4'), 'skull', mirror=True)      # a small, slanted, burning eye
m.add(ball((.026, .014, .015), 16, 8).aim(ep + en * .062 - up * .018 - ox * .012, unit(up + ox * -.30), en).paint('#f4fffb').use('glow:#ffffff'), 'skull', mirror=True)
lid = tube([ep + en * e + ox * x + up * z for x, z, e in ((-.250, .020, -.070), (-.17, .062, .020), (-.05, .100, .048), (.08, .124, .040), (.19, .120, -.010), (.27, .080, -.090))], [(.030, .040), (.052, .066), (.062, .074), (.058, .070), (.046, .056), (.024, .034)], 20, 6)      # the brow grows out of the skull and presses down
lid.paint(BONE2).tint(HOLLOW, lambda v, n: .55 * smoothstep(-n @ up, -.1, .8))
m.add(lid.use('bone').surface('smooth'), 'skull', mirror=True)
# Diadem: a gold band over the brow, three plates, one great ice stone.
bd = []
for a in np.radians(np.linspace(-78, 78, 27)):
    d = unit(A(sin(a), -cos(a), .30))
    p, n = seat(A(0, -1.28, 2.93), d)
    bd.append((p, n))
P = np.array([p for p, n in bd])
P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
m.add(gold(tube(P + np.array([n for p, n in bd]) * .008, [(.050, .024)] * 27, 14, 1, up=(0, 0, 1))), 'skull')
for e in (.050, -.050):
    m.add(gold(tube(P + np.array([n for p, n in bd]) * .016 + Z * e, .018, 10, 1)), 'skull')
for k, s in ((13, 1.12),):
    p, n = P[k], bd[k][1]
    u = unit(Z - n * n[2])
    pl = plate(closed([(0, -.21 * s), (.10 * s, -.02 * s), (.085 * s, .12 * s), (0, .24 * s), (-.085 * s, .12 * s), (-.10 * s, -.02 * s)], 4), .05, .032, 4)
    m.add(gold(pl.aim(p + n * .026, u, n)), 'skull')
    st = ball((.052 * s + .008, .034, .082 * s + .008), 24, 14).aim(p + n * .074, u, n).grad('#2fb58c', '#eafff6', 'z').use(FIRE)
    m.add(st, 'skull')
# The crown: young tusks stand up from the band and spread, each bound with gold.
for k, L, R_, out in ((10, .62, .052, .30), (7, .86, .062, .62), (3, .70, .056, .95)):
    p, n = P[k], bd[k][1]
    q = np.sign(p[0]); s = A(q, 0, 0)
    a0 = p + n * .030 - Z * .02
    c = [a0, a0 + (Z * .30 + n * .10 + s * out * .16) * L, a0 + (Z * .66 + n * .12 + s * out * .46) * L, a0 + (Z * .98 + n * .02 + s * out * .56) * L, a0 + (Z * 1.20 - n * .10 + s * out * .42) * L]
    g = tube(c, [R_ * 1.05, R_, R_ * .80, R_ * .48, 0], 16, 6, cap='flat'); f = smoothstep(g.v[:, 2], a0[2] + .55 * L, a0[2] + 1.15 * L)
    g.col[:, :3] = mix(BONE1, BONE2, smoothstep(g.v[:, 2], a0[2], a0[2] + .5 * L)); g.tint(FROST2, f * .8)
    g2 = g.copy(); g2.v[:, 0] *= -1; g2.f = [x[::-1] for x in g2.f]
    pc = spline(c, 10)
    for h in (g, g2):
        m.add(h.use('bone').surface('smooth'), 'skull')
    for j, w in ((2, 1.18), (15, 1.10)):
        o, d = pc[j], unit(pc[j + 1] - pc[j - 1]); r = R_ * (1.0 if j < 5 else .90)
        for y in (1, -1):
            m.add(gold(lathe([(r * .8, -.040), (r + .016, -.034), (r + .024, 0), (r + .016, .034), (r * .8, .040)], 20, 2).aim(o * [y, 1, 1], d * [y, 1, 1])), 'skull')
# Forelock: five even locks between the domes.
for i in range(7):
    a = rad(-54 + 18 * i)
    o = A(sin(a), .45 * cos(a) - .1, 0)
    P0, _ = seat(A(.04 * (i - 3), -1.10, 2.95), Z + A(0, .1, 0))
    p = [P0 - Z * .05, P0 + Z * .10 + o * .06, P0 + Z * .17 + o * .20 + Y * .04, P0 + Z * .12 + o * .38 + Y * .12, P0 - Z * .04 + o * .50 + Y * .20]
    g = tube(p, [.05, .082, .086, .056, 0], 14, 5, cap='flat')
    g.col[:, :3] = mix(FROST1, FROST3, smoothstep(np.linalg.norm(g.v - P0, axis=1), .12, .5))
    m.add(g.use('cloth'), 'skull')
jw = tube([(0, -1.36, 2.12), (0, -1.58, 1.88), (0, -1.76, 1.74), (0, -1.90, 1.70)], [(.21, .11), (.17, .10), (.115, .08), (.06, .05)], 24, 6)
m.add(jw.grad(FROST2, BONE2, 'z', 1.6, 2.1).use('bone').surface('smooth'), 'jaw')

# Trunk: smooth bone cuffs that overlap like armour, a cold light between them.
tk = spline(TK, 10)
td = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(tk, axis=0), axis=1))])
tat = lambda s: np.array([np.interp(s, td, tk[:, k]) for k in range(3)])
TLN = td[-1]
Tr = lambda u: .205 - .125 * u ** .8
m.add(tube(tk[::4], [Tr(u) * .70 for u in np.linspace(0, 1, len(tk[::4]))], 18, 3).paint('#2fb58c').use(FIRE), bones=['skull', *trunk], power=6)
NT = 12
for i in range(NT):
    s = TLN * (i + .35) / NT
    p, d = tat(s), unit(tat(s + .02) - tat(max(s - .02, 0)))
    r, h = Tr(s / TLN), TLN / NT
    cf = lathe([(.80 * r, -.55 * h), (.93 * r, -.46 * h), (1.0 * r, -.10 * h), (1.10 * r, .28 * h), (1.13 * r, .42 * h), (1.05 * r, .50 * h), (.86 * r, .46 * h)], 32, 3)
    q = np.clip(np.interp(s, td[::10], range(7)) - .5, 0, 5)      # a stiff cuff rides between two bones: no kinks
    k_ = min(int(q), 4)
    one_ = lambda g: (setattr(g, 'w', ('map', {trunk[k_]: np.full(len(g.v), 1 - (q - k_)), trunk[k_ + 1]: np.full(len(g.v), q - k_)}, 0)), g)[1]
    if i in (2, 6, 10):
        m.add(one_(gold(cf.aim(p, d))))
    else:
        m.add(one_(cf.aim(p, d).grad(BONE2, FROST3, 'z', 2.2, .5).use('bone').surface('smooth')))
m.add(ball((.088, .088, .07), 24, 16).aim(tk[-1], unit(tk[-1] - tk[-3])).paint(FROST3).use('bone').surface('smooth'), trunk[-1])

# Tusks: one long smooth curl each, three gold rings.
tu = spline(TUSK, 10)
g = tube(TUSK, TR, 30, 12, cap='flat')
s_ = np.linspace(0, 1, len(tu))
near = np.argmin(np.linalg.norm(g.v[:, None] - tu[None], axis=2), axis=1) / (len(tu) - 1)
g.col[:, :3] = mix(BONE1, BONE2, smoothstep(near, 0, .4))
g.tint(FROST2, smoothstep(near, .70, 1) * .8)
m.add(g.use('bone').surface('smooth'), 'tusk.L', mirror=True)
rr = spline(np.array(TR)[:, None], 10)[:, 0]
for k, w in ((5, 1.0), (17, .92), (29, .84)):
    p, d, r = tu[k], unit(tu[k + 1] - tu[k - 1]), rr[k]
    m.add(gold(lathe([(r * .9, -.090 * w), (r + .020, -.088 * w), (r + .042, -.062 * w), (r + .030, -.030 * w), (r + .030, .030 * w), (r + .042, .062 * w), (r + .020, .088 * w), (r * .9, .090 * w)], 44, 3).aim(p, d)), 'tusk.L', mirror=True)
    m.add(ball((.036, .036, .022), 20, 12).aim(p + unit(np.cross(d, np.cross(Z, d))) * (r + .034), unit(np.cross(d, np.cross(Z, d)))).paint(FROST2).use(FIRE), 'tusk.L', mirror=True)

# ---------------------------------------------------------------- effects: ice that grows out of the ground, solid and shining
I0, I1, I2 = '#1d7a78', '#5cc9b8', '#d2f8ee'


def shard(r, h, lean=(0, 0), at=(0, 0, 0), turn_=0.0, tip=.30):
    """A six-sided crystal with broad clean faces."""
    a = np.linspace(0, 2 * pi, 6, endpoint=False) + turn_
    lay = lambda q, z: np.stack([q * r * cos(a), q * r * sin(a), np.full(6, z)], 1)
    g = _stitch([lay(.86, -.12), lay(1.0, h * .30), lay(.92, h * (1 - tip)), A(.10 * r, .06 * r, h)[None]], False, 20)
    g.col[:, :3] = np.where((g.v[:, 2] < h * .5)[:, None], mix(I0, I1, smoothstep(g.v[:, 2], -.1, h * .5)), mix(I1, I2, smoothstep(g.v[:, 2], h * .5, h)))
    d = unit(A(lean[0], lean[1], 1))
    return g.aim(at, d, (0, -1, .001)).use('gem').surface('smooth')


ridge = []
NI = 8
for i in range(NI):
    k = i / (NI - 1)
    y = -2.15 - .56 * i
    c = A(.22 * math.sin(i * 1.9), y, 0)
    b = m.bone(f'fx_ice{i}', c, c + Z * .5, 'root')
    H = .75 + 1.05 * k ** 1.2
    m.add(shard(.22 + .11 * k, H, (.05 * math.sin(i * 2.4), -.22), c, i * .4), b)
    for q in (1, -1):
        m.add(shard(.15 + .07 * k, H * .60, (q * .46, -.20), c + A(q * (.24 + .06 * k), .10, 0), i * .7 + q), b)
    ridge.append(b)
END = A(0, -2.15 - .56 * (NI - 1), 0)
WALLS = []
for i in range(7):                             # the frost wall: seven broad slabs, shoulder to shoulder on a gentle arc
    k = i - 3
    a = k * .190
    c = A(0, 1.15, 0) + A(sin(a), -cos(a), 0) * 5.10
    b = m.bone(f'fx_wall{i}', c, c + Z * .5, 'root')
    o = A(sin(a), -cos(a), 0)
    H = 2.30 - .24 * abs(k)
    g = shard(1.0, H, (0, 0), (0, 0, 0), 0, .22)
    g.v = c + A(cos(a), sin(a), 0) * (g.v[:, :1] * .52) + o * (g.v[:, 1:2] * .27 + g.v[:, 2:] * .14) + Z * g.v[:, 2:]
    g.f = [q[::-1] for q in g.f]               # these three axes mirror the crystal: turn its faces outward again
    m.add(g, b)
    for q in (1, -1):
        cc = c + A(cos(a), sin(a), 0) * q * .46 + o * .24
        m.add(shard(.20, H * .52, (o[0] * .34 + q * cos(a) * .2, o[1] * .34), cc, a), b)
    WALLS.append(b)
C0, C1, C2, C3 = '#f4fffb', '#b2f5df', '#4fcdaa', '#1f7f74'
SL = A(0, -1.95, .035)
for n, c, R, w in (('fx_slam1', SL, 1.0, .24), ('fx_slam2', SL + Z * .02, .66, .14), ('fx_end1', END + Z * .035, 1.0, .24), ('fx_end2', END + Z * .055, .66, .14), ('fx_frost', A(0, 0, .035), 1.0, .14)):
    m.bone(n, c, c + Z * .3, 'root')
    m.add(flatring(R, w, C3, C2, C0 if '2' in n else C1, (0, .8, 1), 96, 'z', c), n)
m.bone('fx_burst', END + Z * .9, END + Z * 1.2, 'root')
m.bone('fx_burst2', END + Z * .9, END + Z * 1.2, 'root')
BC = END + Z * .9
for i in range(18):
    el = (.10, .75, -.35)[0 if i < 8 else 1 if i < 14 else 2]
    a = 2 * pi * (i / 8 if i < 8 else (i - 8 + .5) / 6 if i < 14 else (i - 14 + .5) / 4)
    d = A(cos(el) * cos(a), cos(el) * sin(a), sin(el))
    l = 1.75 if i % 2 else 1.25
    g = tube([BC + d * .30, BC + d * .70, BC + d * l], [.05, .10, 0], 8, 4, cap='flat')
    g.col[:, :3] = mix(C0, C2, smoothstep(np.linalg.norm(g.v - BC, axis=1), .45, l))
    m.add(g.use('fx'), 'fx_burst' if i % 2 else 'fx_burst2')
bits = []
for i in range(10):
    b = m.bone(f'fx_bit{i}', BC, BC + Z * .1, 'root')
    m.add(fxg(tube([BC - Z * .15, BC, BC + Z * .15], [0, .065, 0], 8, 2), C0 if i % 2 else C1), b)
    bits.append(b)
sw = m.bone('fx_sweep', (0, -2.6, 1.6), (0, -2.6, 2.0), 'root')           # the arc the tusks cut
for q in (1, -1):
    a = np.radians(np.linspace(-72, 62, 33))
    t = np.linspace(0, 1, 33)
    c = A(q * .95, -1.75, 1.75)
    lay = lambda R: c + np.stack([0 * a, -R * cos(a), R * sin(a)], 1)
    w = .55 * sin(pi * np.minimum(t * .97 + .03, 1)) ** .8
    v = np.concatenate([lay(1.95 - w), lay(1.95 - w * .4), lay(1.95)])
    f = [(j * 33 + i, j * 33 + i + 1, (j + 1) * 33 + i + 1, (j + 1) * 33 + i) for j in range(2) for i in range(32)]
    col = np.concatenate([np.column_stack([np.tile(rgb(c_), (33, 1)), al * np.minimum(1, .1 + 1.5 * t)]) for c_, al in ((C2, 0), (C2, .85), (C0, 1))])
    m.add(Geo(v, f, col, 'fx', 180), sw)

# ---------------------------------------------------------------- moves
for n in 'fh':
    for s in ('.L', '.R'):
        m.ik(n + s, (f'{n}leg1{s}', f'{n}leg2{s}', f'{n}foot{s}'))
FREE = ('pelvis', 'spine', 'chest', 'neck', 'skull', 'jaw', 'tuskL', 'tuskR', 'trunk', 'curl', 'tail')
STAND = dict(pelvis=(2, 0, 0), chest=(-2, 0, 0), neck=(4, 0, 0), skull=(-2, 0, 0), tuskL=(0, 0, 0), tuskR=(0, 0, 0))


_TS = np.array(TUSK)[1:6]


def off_the_floor(p):
    """Raise the head until the tusks clear the ground, then curl the trunk until it does too."""
    def tusks(x):
        q = {**p, 'skull': (p['skull'][0] - x, *p['skull'][1:])}
        return min(min((world(q, 'tusk' + s) @ Vector(v * [k, 1, 1])).z for v in _TS) for s, k in (('.L', 1), ('.R', -1)))

    def tip(x):
        q = {**p, **{b: (p[b][0] - x * (.35 + .13 * i), *p[b][1:]) for i, b in enumerate(trunk)}}
        return min((world(q, b) @ Vector(TK[i + 1])).z - .02 * (6 - i) for i, b in enumerate(trunk))

    def least(fn, want, hi):
        if fn(0) >= want:
            return 0.0
        lo = 0.0
        for _ in range(9):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if fn(mid) < want else (lo, mid)
        return hi
    x = least(tusks, .20, 60)
    p['skull'] = (p['skull'][0] - x, *p['skull'][1:])
    x = least(tip, .12, 75)
    for i, b in enumerate(trunk):
        p[b] = (p[b][0] - x * (.35 + .13 * i), *p[b][1:])
    return p


def beast(L, ch, loop=False):
    """Channels {name: {frame: (x, y, z)}} over the standing pose; 'loc' moves the body; hair, trunk, tail and fire trail behind."""
    T_ = {k: track(L, ch.get(k, {0: (0, 0, 0)})) + A(*STAND.get(k, (0, 0, 0))) for k in FREE}
    loc = track(L, ch.get('loc', {0: (0, 0, 0)}))
    burn = track(L, ch.get('burn', {0: 1}))
    legs = {k: track(L, v) for k, v in ch.items() if k.startswith(('fleg', 'hleg'))}
    env = np.ones(L + 1) if loop else np.array([max(min(1, f / 8), 0) * max(min(1, (L - f) / 12), 0) for f in range(L + 1)])
    pitch = T_['pelvis'] + T_['spine'] + T_['chest']
    d0 = lambda x: np.vstack([[0, 0, 0], np.diff(x, axis=0)])
    # the hump moves with the body and swings when he pitches or turns about his hips
    hump = loc + np.stack([pitch[:, 2] * .030, 0 * loc[:, 0], -pitch[:, 0] * .030], 1)
    v = spring(d0(hump), .42, .32, loop)
    vr = spring(d0(pitch), .42, .32, loop)
    vs = spring(d0(pitch + T_['neck'] + T_['skull']), .42, .28, loop)
    cl = lambda x, c: float(np.clip(x, -c, c))

    def fn(f):
        e = env[f]
        ph = 2 * pi * f / L
        br = .5 - .5 * cos(ph)
        p = {'pelvis': dict(loc=tuple(loc[f]), rot=tuple(T_['pelvis'][f])), 'spine': tuple(T_['spine'][f]), 'chest': tuple(T_['chest'][f]),
             'neck': tuple(T_['neck'][f]), 'skull': tuple(T_['skull'][f]), 'jaw': tuple(T_['jaw'][f]),
             'tusk.L': tuple(T_['tuskL'][f]), 'tusk.R': tuple(T_['tuskR'][f]),
             'fire': dict(scale=float(burn[f] * (1 + .035 * sin(ph * 2) * (1 if loop else 0))))}
        for k, q in legs.items():
            p[k] = tuple(q[f])
        for i, b in enumerate(flm):
            j = i * 2.1
            p[b] = dict(rot=(cl(-vr[f][0] * 3, 20) + 7 * sin(3 * ph + j) + cl(-v[f][1] * 60, 18), 8 * sin(2 * ph + 1.7 * j), 0), scale=float(1 + .10 * sin(3 * ph + j)) if loop else float(1 + .10 * sin(3 * ph + j)))
        for i in range(NM):
            a = 2 * pi * (i + .5) / NM
            out_ = A(-cos(a), -sin(a), 0)
            for j, b in enumerate(('hairA', 'hairB')):
                g_ = max(f - 3 * j, 0) if not loop else (f - 3 * j) % L
                w, r = v[g_], vr[g_]
                o = cl(-w[2] * 130, 15) + (1.6 + 1.4 * j) * sin(ph - 2 * a - .8 * j) * e
                p[f'{b}{i}'] = tuple(out_ * o + A(cl(-w[1] * 120 - r[0] * .8, 24), cl(w[0] * 120, 20), 0) * (.7 + .3 * j))
        for i, b in enumerate(trunk):
            g_ = max(f - 2 * i, 0) if not loop else (f - 2 * i) % L
            k = .55
            p[b] = (T_['trunk'][f][0] * k + T_['curl'][f][0] * i / 8 + cl(-vs[g_][0] * 2.2, 18) + 2.4 * sin(ph - .55 * i) * e,
                    T_['trunk'][f][1] * k, T_['trunk'][f][2] * k + cl(-vs[g_][2] * 2.2, 18) + 4.0 * sin(ph + .9 - .55 * i) * e)
        for i, b in enumerate(tail):
            g_ = max(f - 2 * i, 0) if not loop else (f - 2 * i) % L
            p[b] = (T_['tail'][f][0] * (.6 + .2 * i) + cl(v[g_][2] * 160, 24), 5 * sin(ph - .6 * i) * e, cl(-vr[g_][2] * 3, 20) + 7 * sin(ph * (1 if loop else 2) - .6 * i) * e)
        if loop:
            q = p['chest']
            p['chest'] = (q[0] - 1.6 * br, q[1], q[2])
            p['pelvis']['loc'] = tuple(A(*p['pelvis']['loc']) - Z * .030 * br)
        return off_the_floor(p)
    return fn


IDLE = 90
idle = beast(IDLE, dict(
    neck={0: (0, 0, 0), 26: (3, 0, 5), 50: (1, 0, 3), 72: (-2, 0, -6), 90: (0, 0, 0)},
    skull={0: (0, 3, 0), 26: (3, 5, 7), 50: (-3, 2, 3), 72: (2, -4, -8), 90: (0, 3, 0)},
    curl={0: (0, 0, 0), 30: (0, 0, 0), 48: (-16, 0, 0), 66: (-4, 0, 0), 90: (0, 0, 0)}), True)
play('idle', IDLE, idle, loop=True)

ATT, SLAM, HITF = 84, 30, 40
base = beast(ATT, dict(
    loc={0: (0, 0, 0), 9: (0, .20, -.16), 20: (0, .16, -.06), 25: (0, .08, -.05), 28: (0, -.62, -.04), SLAM: (0, -.98, -.22), 33: (0, -1.02, -.20), 40: (0, -1.05, -.19), 52: (0, -1.02, -.17), 62: (0, -.55, -.05), 72: (0, -.04, -.05), ATT: (0, 0, 0)},
    pelvis={0: (0, 0, 0), 9: (6, 0, 0), 20: (-34, 0, 0), 25: (-37, 0, 0), 28: (-14, 0, 0), SLAM: (7, 0, 0), 33: (5, 0, 0), 40: (-3, 0, 0), 52: (-2, 0, 0), 62: (2, 0, 0), ATT: (0, 0, 0)},
    chest={0: (0, 0, 0), 9: (4, 0, 0), 20: (-10, 0, 0), 25: (-11, 0, 0), 28: (6, 0, 0), SLAM: (8, 0, 0), 40: (-4, 0, 0), 52: (-3, 0, 0), 64: (2, 0, 0), ATT: (0, 0, 0)},
    neck={0: (0, 0, 0), 9: (10, 0, 0), 20: (-6, 0, 0), 25: (2, 0, 0), SLAM: (22, 0, 0), 33: (22, 0, 0), 38: (-18, 0, 0), 48: (-16, 0, 0), 62: (4, 0, 0), ATT: (0, 0, 0)},
    skull={0: (0, 3, 0), 9: (12, 0, 0), 20: (4, 0, 0), 25: (12, 0, 0), SLAM: (24, 0, 0), 33: (22, 0, 0), 38: (-26, 0, 0), 48: (-23, 0, 0), 62: (4, 0, 0), ATT: (0, 3, 0)},
    jaw={0: (0, 0, 0), 9: (0, 0, 0), 20: (18, 0, 0), 28: (4, 0, 0), 38: (22, 0, 0), 48: (16, 0, 0), 60: (0, 0, 0)},
    trunk={0: (0, 0, 0), 9: (14, 0, 0), 20: (-34, 0, 0), 25: (-38, 0, 0), SLAM: (6, 0, 0), 38: (-46, 0, 0), 48: (-42, 0, 0), 62: (0, 0, 0), ATT: (0, 0, 0)},
    curl={0: (0, 0, 0), 20: (-30, 0, 0), SLAM: (0, 0, 0), 38: (-30, 0, 0), 48: (-26, 0, 0), 62: (0, 0, 0)},
    tail={0: (0, 0, 0), 9: (-10, 0, 0), 22: (34, 0, 0), SLAM: (-6, 0, 0), 40: (16, 0, 0), 62: (0, 0, 0)},
    burn={0: 1, 9: .85, 22: 1.16, SLAM: 1.0, 38: 1.2, 50: 1.1, 70: 1},
    **{'fleg1.L': {0: (0, 0, 0), 8: (0, 0, 0), 12: (-14, 0, 0), 20: (-34, 0, 0), 25: (-46, 0, 0), 28: (-20, 0, 0), SLAM: (0, 0, 0)}, 'fleg2.L': {0: (0, 0, 0), 8: (0, 0, 0), 12: (38, 0, 0), 20: (74, 0, 0), 25: (66, 0, 0), 28: (22, 0, 0), SLAM: (0, 0, 0)},
       'fleg1.R': {0: (0, 0, 0), 8: (0, 0, 0), 12: (-14, 0, 0), 20: (-22, 0, 0), 25: (-40, 0, 0), 28: (-20, 0, 0), SLAM: (0, 0, 0)}, 'fleg2.R': {0: (0, 0, 0), 8: (0, 0, 0), 12: (42, 0, 0), 20: (84, 0, 0), 25: (76, 0, 0), 28: (22, 0, 0), SLAM: (0, 0, 0)}}))


def attack(f):
    p = base(f)
    for i, b in enumerate(ridge):
        a = SLAM + 1 + 1.15 * i
        z = 54 + .9 * i
        k = pop(f, a, a + 3.2, a + 4, a + 200, 1.10) if f < a + 4 else pchip(f, {a + 4: 1.10, a + 7: 1.0, z: 1.0, z + 7: 0})
        p[b] = dict(scale=max(HIDDEN, float(k)))
    p['fx_slam1'] = dict(scale=pop(f, SLAM - 1, SLAM + 6, SLAM + 7, SLAM + 13, 2.1))
    p['fx_slam2'] = dict(scale=pop(f, SLAM, SLAM + 8, SLAM + 9, SLAM + 14, 2.0))
    p['fx_end1'] = dict(scale=pop(f, HITF - 1, HITF + 7, HITF + 8, HITF + 14, 2.0))
    p['fx_end2'] = dict(scale=pop(f, HITF + 1, HITF + 9, HITF + 10, HITF + 15, 1.8))
    p['fx_burst'] = dict(scale=pop(f, HITF - 1, HITF + 3, HITF + 4, HITF + 10, 1.05), rot=(0, 0, 2 * (f - HITF)))
    p['fx_burst2'] = dict(scale=pop(f, HITF, HITF + 4, HITF + 5, HITF + 11, 1.2), rot=(0, 0, -2 * (f - HITF)))
    p['fx_sweep'] = dict(loc=(0, -1.05, 0), scale=pop(f, 33, 37, 39, 44, 1.0))
    for i, b in enumerate(bits):
        a = 2 * pi * (i + .3) / 10
        t = np.clip((f - HITF) / 16, 0, 1)
        r = 2.0 * (1 - (1 - t) ** 2)
        p[b] = dict(loc=(r * cos(a), r * sin(a), 1.5 * t - 2.2 * t * t + .4 * (i % 2)), rot=(0, 80 * t, 90 * t), scale=pop(f, HITF, HITF + 3, HITF + 8, HITF + 16, 1))
    return p


lift = lambda y, z: (0, y, z)
play('attack', ATT, attack, hit=HITF, ik={
    'f.L': {0: 1, 14: 1, 17: 0, 26: 0, SLAM: 1, ATT: 1}, 'f.R': {0: 1, 13: 1, 16: 0, 26: 0, SLAM: 1, ATT: 1},
    'h.L': {0: lift(0, 0)}, 'h.R': {0: lift(0, 0)}})
c_ = m.clips['attack']['ik']                   # the front feet land a long step ahead, the hind feet follow, then all walk home
c_['f.L'].update({24: 0})
STEP = {'f.L': {0: (0, 0, 0), 12: (0, 0, 0), 26: (0, -1.02, .3), SLAM: (0, -1.02, 0), 57: (0, -1.02, 0), 61: (0, -.50, .24), 65: (0, 0, 0), ATT: (0, 0, 0)},
        'f.R': {0: (0, 0, 0), 12: (0, 0, 0), 26: (0, -1.02, .3), SLAM: (0, -1.02, 0), 63: (0, -1.02, 0), 67: (0, -.50, .24), 71: (0, 0, 0), ATT: (0, 0, 0)},
        'h.L': {0: (0, 0, 0), 25: (0, 0, 0), 28: (0, -.40, .16), SLAM + 1: (0, -.84, 0), 60: (0, -.84, 0), 64: (0, -.42, .20), 68: (0, 0, 0), ATT: (0, 0, 0)},
        'h.R': {0: (0, 0, 0), 25: (0, 0, 0), 29: (0, -.40, .16), SLAM + 2: (0, -.84, 0), 66: (0, -.84, 0), 70: (0, -.42, .20), 74: (0, 0, 0), ATT: (0, 0, 0)}}
HOLD = {'f.L': dict(c_['f.L']), 'f.R': dict(c_['f.R'])}

DEF, D0, D1 = 68, 15, 47
baseD = beast(DEF, dict(
    loc={0: (0, 0, 0), 6: (0, .06, -.12), 13: (0, -.06, -.24), 20: (0, 0, -.20), 26: (0, .12, -.22), 32: (0, .0, -.20), 46: (0, 0, -.20), 56: (0, 0, -.06), DEF: (0, 0, 0)},
    pelvis={0: (0, 0, 0), 6: (-3, 0, 0), 13: (5, 0, 0), 46: (4, 0, 0), 56: (-1, 0, 0), DEF: (0, 0, 0)},
    chest={0: (0, 0, 0), 6: (-4, 0, 0), 13: (6, 0, 0), 46: (5, 0, 0), 56: (-2, 0, 0), DEF: (0, 0, 0)},
    neck={0: (0, 0, 0), 6: (-12, 0, 0), 13: (18, 0, 0), 26: (14, 0, 0), 46: (16, 0, 0), 57: (-4, 0, 0), DEF: (0, 0, 0)},
    skull={0: (0, 3, 0), 6: (-14, 0, 0), 13: (20, 0, 0), 26: (15, 0, 0), 46: (18, 0, 0), 57: (-5, 0, 0), DEF: (0, 3, 0)},
    tuskL={0: (0, 0, 0), 6: (0, 0, 7), 13: (-20, 0, -44), 16: (-19, 0, -39), 46: (-19, 0, -40), 55: (0, 0, 3), DEF: (0, 0, 0)},
    tuskR={0: (0, 0, 0), 6: (0, 0, -7), 13: (-7, 0, 44), 16: (-6, 0, 39), 46: (-6, 0, 40), 55: (0, 0, -3), DEF: (0, 0, 0)},
    trunk={0: (0, 0, 0), 6: (-10, 0, 0), 14: (34, 0, 0), 46: (34, 0, 0), 57: (-6, 0, 0), DEF: (0, 0, 0)},
    curl={0: (0, 0, 0), 14: (30, 0, 0), 46: (30, 0, 0), 57: (0, 0, 0)},
    tail={0: (0, 0, 0), 13: (18, 0, 0), 46: (14, 0, 0), 57: (0, 0, 0)},
    burn={0: 1, 13: 1.15, 30: 1.08, 46: 1.12, DEF: 1}))


def defend(f):
    p = baseD(f)
    for i, b in enumerate(WALLS):
        k = abs(i - 3)
        a, z = 9 + 1.5 * k, 47 + 1.5 * (3 - k)
        s = pchip(f, {a: 0, a + 4: 1.10, a + 7: 1.0, 25: 1.0, 27: 1.04, 30: 1.0, z: 1.0, z + 7: 0}) if f > a else 0
        p[b] = dict(scale=max(HIDDEN, float(s)))
    p['fx_frost'] = dict(scale=pop(f, 9, 18, 44, 52, 2.9))
    p['fx_glare'] = dict(scale=pop(f, 24, 27, 28, 34, 1))
    p.pop('fx_glare')
    return p


play('defend', DEF, defend, guard=(D0, D1))


# The kit takes either an offset or a hold for one frame; give the landing both by keying them on neighbouring frames.
for k, st in STEP.items():
    d = dict(st)
    for f, v in HOLD.get(k, {}).items():
        if f not in d:
            d[f] = v
    for f, v in ((SLAM - 1, 1),) if k in HOLD else ():
        d[f] = v
    m.clips['attack']['ik'][k] = d

# Summon: he lies buried to the tusks, the fire no more than an ember; he heaves up, stamps the ground white and trumpets.
SUM, STAMP = 66, 36
baseS = beast(SUM, dict(
    loc={0: (0, .05, -.62), 8: (0, .05, -.60), 20: (0, .10, -.18), 30: (0, .10, .02), STAMP: (0, -.02, -.24), 42: (0, 0, -.10), 54: (0, 0, .0), SUM: (0, 0, 0)},
    pelvis={0: (4, 0, 0), 8: (5, 0, 0), 18: (9, 0, 2), 30: (-13, 0, 0), STAMP: (6, 0, 0), 44: (-3, 0, 0), SUM: (0, 0, 0)},
    chest={0: (6, 0, 0), 10: (6, 0, -4), 18: (2, 0, 5), 30: (-7, 0, 0), STAMP: (6, 0, 0), 45: (-5, 0, 0), 54: (-3, 0, 0), SUM: (0, 0, 0)},
    neck={0: (16, 0, 0), 10: (16, 0, 6), 18: (8, 0, -8), 30: (-6, 0, 0), STAMP: (16, 0, 0), 45: (-17, 0, 0), 54: (-13, 0, 0), SUM: (0, 0, 0)},
    skull={0: (24, 0, 0), 10: (22, 0, 8), 18: (12, 0, -10), 30: (-4, 0, 0), STAMP: (18, 0, 0), 45: (-22, 0, 0), 54: (-16, 0, 0), SUM: (0, 3, 0)},
    jaw={0: (0, 0, 0), STAMP: (0, 0, 0), 45: (22, 0, 0), 54: (12, 0, 0), SUM: (0, 0, 0)},
    trunk={0: (10, 0, 0), 24: (0, 0, 0), STAMP: (4, 0, 0), 45: (-46, 0, 0), 54: (-32, 0, 0), SUM: (0, 0, 0)},
    curl={0: (0, 0, 0), STAMP: (0, 0, 0), 45: (-28, 0, 0), 54: (-18, 0, 0), SUM: (0, 0, 0)},
    tail={0: (-10, 0, 0), 30: (20, 0, 0), STAMP: (-4, 0, 0), 46: (20, 0, 0), SUM: (0, 0, 0)},
    burn={0: .45, 12: .45, 30: .9, STAMP: 1.0, 44: 1.2, 54: 1.12, SUM: 1}))


def summon(f):
    if f in (0, SUM):                          # the feet take their places from the first frame
        return idle(0)
    p = baseS(f)
    p['fx_slam1'] = dict(loc=(0, 1.20, 0), scale=pop(f, STAMP - 1, STAMP + 8, STAMP + 9, STAMP + 16, 2.4))
    p['fx_slam2'] = dict(loc=(0, 1.20, 0), scale=pop(f, STAMP + 1, STAMP + 10, STAMP + 11, STAMP + 17, 2.2))
    p['fx_frost'] = dict(scale=pop(f, 2, 10, 22, 32, 2.3))
    return p


up_ = {0: (0, 0, 0), 22: (0, 0, 0), 31: (0, -.10, .42), STAMP: (0, 0, 0), SUM: (0, 0, 0)}
play('summon', SUM, summon, ik={'f.L': dict(up_), 'f.R': {0: (0, 0, 0), 24: (0, 0, 0), 32: (0, -.10, .34), STAMP: (0, 0, 0), SUM: (0, 0, 0)}})

if __name__ == '__main__':
    m.finish(ao=.42, ao_tint='#2f6a60', ao_dist=.40, card=dict(clip='attack', frame=18, yaw=36, pitch=12, zoom=1.22, shift=(-.115, .035)))
