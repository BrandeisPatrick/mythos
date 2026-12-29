"""Mortiva, Bone Weaver: a tall lady with a cracked porcelain mask, a skirt like a wound bobbin, four slim arms and a great spool in an iron yoke.

On top of the kit this script adds:
  reach()   puts any of the four hands at a point, with the needle in it along a direction
  thread()  a tube whose three bones carry Bezier weights: move the bones and it stays one smooth curve, slack or taut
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

m = Figure('mortiva', 'Mortiva, Bone Weaver', attribute='DARK', type='Fiend', level=6, atk=2300, defense=1800,
           accent='#7fe8c4', deck='Undead', role='medium', range='ranged',
           lore='She spins what the dying leave unsaid, and there has never been a shortage of thread. '
                'Kings have sent their finest cloth to buy her favour; she returned it unpicked, with the kings inside.')

BONE0, BONE1, BONE2 = '#d9bf92', '#f6e6c4', '#fffaf0'
JADE0, JADE1, JADE2, SILK = '#15493f', '#45957f', '#82c6b0', '#cdf0e2'
TEAL0, TEAL1, TEAL2 = '#17594b', '#4fcfa6', '#d2fbe9'
BRZ0, BRZ1, BRZ2 = '#7a4a1c', '#b87a34', '#f0c071'
IRON0, IRON1, IRON2 = '#5a8278', '#78a297', '#b0d2c6'
PORC0, PORC1 = '#cfdcd4', '#fbfdf8'
GLOW = 'glow:#5fe6b8'

# The pictures subdivide every surface once more, so the model itself can be lean: same calls, about half the triangles.
_tube, _ball, _lathe, _ring = tube, ball, lathe, ring


def tube(path, r, sides=12, res=5, **kw):
    return _tube(path, r, max(5, round(sides * .64)) if sides > 6 else sides, max(2, round(res * .7)) if res > 1 else 1, **kw)


def ball(r=1.0, seg=20, rings=12, sharp=180):
    return _ball(r, max(10, round(seg * .68)), max(6, round(rings * .68)), sharp)


def lathe(p, seg=24, res=1, sharp=40):
    return _lathe(p, round(seg * .66), 2 if res > 2 else res, sharp)


def ring(R=1.0, r=.05, seg=32, sides=8, **kw):
    return _ring(R, r, round(seg * .75), max(6, round(sides * .65)), **kw)


# ---------------------------------------------------------------- skeleton
HC = A(0, -.015, 2.215)
SP = A(0, .98, 1.62)                          # the spool behind her
HG = A(0, .205, 1.775)                        # the hinge between her shoulder blades that its yoke swings on
SHU, ELU, WRU = A(.185, .0, 1.885), A(.565, .0, 1.885), A(.935, 0, 1.885)
SHL, ELL, WRL = A(.155, .0, 1.665), A(.525, .0, 1.665), A(.885, 0, 1.665)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, 1.08), (0, 0, 1.28), 'root')
m.bone('skirt', (0, 0, .95), (0, 0, .55), 'hips')
m.bone('waist', (0, 0, 1.28), (0, 0, 1.50), 'hips')
m.bone('chest', (0, 0, 1.50), (0, 0, 1.92), 'waist')
m.bone('neck', (0, .01, 1.95), (0, .0, 2.08), 'chest')
m.bone('head', (0, .0, 2.09), (0, 0, 2.4), 'neck')
m.bone('collar', (0, .06, 1.95), (0, .20, 2.2), 'chest')
for s, n in ((A(1, 1, 1), '.L'), (A(-1, 1, 1), '.R')):
    for k, (a, b, c) in (('u', (SHU, ELU, WRU)), ('l', (SHL, ELL, WRL))):
        m.bone(f'{k}arm1{n}', a * s, b * s, 'chest')
        m.bone(f'{k}arm2{n}', b * s, c * s, f'{k}arm1{n}')
        m.bone(f'{k}hand{n}', c * s, (c + A(.12, 0, 0)) * s, f'{k}arm2{n}')
        m.bone(f'{k}needle{n}', (c + A(.092, -.016, 0)) * s, (c + A(.092, -.016, .3)) * s, f'{k}hand{n}')
m.bone('eye', (-.066, -.17, 2.231), (-.066, -.17, 2.26), 'head')
m.bone('yoke', HG, HG + (SP - HG) * .4, 'chest')
m.bone('spool', SP, SP + A(0, 0, .3), 'yoke')
m.bone('reel', SP, SP + A(.3, 0, 0), 'spool')
ang = np.linspace(0, 2 * pi, 96, endpoint=False)

# ---------------------------------------------------------------- the bobbin skirt
_sk = spline([(.20, .800), (.32, .835), (.48, .790), (.64, .680), (.80, .545), (.95, .420), (1.06, .330), (1.13, .285)], 10)
R = lambda z: np.interp(z, _sk[:, 0], _sk[:, 1])


def rolls(fn, n, z0, z1, amp, seg=72, k=4):
    """Even windings of thread: a profile of n round rolls along fn(z) -> radius."""
    pr, ids = [], []
    for i in range(n):
        for t in np.linspace(0, 1, k, endpoint=False):
            z = z0 + (z1 - z0) * (i + t) / n
            pr.append((float(fn(z)) + amp * math.sin(pi * t) ** .7, z))
            ids.append(i)
    pr.append((float(fn(z1)), z1))
    ids.append(n - 1)
    g = turn(pr, seg)
    return g, np.repeat(ids, seg)


NW = 11
g, idx = rolls(R, NW, .205, 1.115, .036)
t = (g.v[:, 2] - .2) / .92
g.col[:, :3] = mix(JADE1, JADE2, smoothstep(t, 0, .55))
g.tint(SILK, smoothstep(t, .55, 1.0) * .75)
m.add(g.use('metal', 80), 'skirt')
for i in (2, 5, 8):                           # three turns of gold thread
    z = .205 + .91 * (i + .5) / NW
    m.add(ring(R(z) + .014, .034, 84, 9).move(0, 0, z).paint(BRZ2).use('metal'), 'skirt')
# Lower flange: a polished bone wheel with a bronze tyre and sixteen lights, on a spindle point.
fl = lathe([(0, .13), (.60, .125), (.88, .118), (.965, .125), (.985, .150), (.965, .176), (.90, .190), (.82, .205), (.60, .21), (0, .21)], 112, 3)
m.add(fl.grad(BONE1, BONE2, 'z', .12, .2).use('bone'), 'skirt')
m.add(ring(.985, .030, 112, 12).move(0, 0, .150).paint(BRZ2).use('metal'), 'skirt')
for i in range(16):
    a = 2 * pi * (i + .5) / 16
    m.add(ball((.030, .030, .018), 20, 8).move(.905 * sin(a), -.905 * cos(a), .192).paint(TEAL1).use(GLOW), 'skirt')
m.add(lathe([(0, .012), (.030, .020), (.060, .050), (.11, .085), (.24, .110), (.46, .125), (.60, .128), (0, .135)], 64, 3).grad(BRZ0, BRZ1, 'z').use('metal'), 'skirt')
# The cage: eight slim ribs of bone over the thread.
for i in range(8):
    a = 2 * pi * i / 8
    z = np.array([1.045, .975, .88, .72, .56, .40, .29, .215])
    r = R(z) + np.array([.006, .034, .050, .050, .050, .050, .050, .046])
    p = np.stack([r * sin(a), -r * cos(a), z], 1)
    rib = tube(p, [(.026, .020), (.027, .021), (.029, .022), (.032, .023), (.036, .024), (.040, .026), (.044, .028), (.046, .030)], 14, 3, up=(sin(a), -cos(a), 0))
    m.add(rib.grad(BONE1, BONE2, 'z', .2, 1.1).use('bone').surface('smooth'), 'skirt')
    m.add(ball((.050, .050, .034), 24, 12).move((R(.215) + .046) * sin(a), -(R(.215) + .046) * cos(a), .212).paint(BRZ2).use('metal'), 'skirt')
# Peplum: two rows of petals over the top of the bobbin.
for row, (n, l, w, z0, r0, tilt, c0, c1) in enumerate(((10, .30, .215, 1.150, .235, 40, JADE0, JADE2), (10, .21, .165, 1.195, .170, 34, BONE1, BONE2))):
    for i in range(n):
        a = 2 * pi * (i + .5 * row) / n
        o = A(sin(a), -cos(a), 0)
        d = o * cos(rad(tilt)) - A(0, 0, 1) * sin(rad(tilt))
        q = plate(closed([(-.30 * w, 0), (.30 * w, 0), (.50 * w, .45 * l), (.36 * w, .80 * l), (0, l), (-.36 * w, .80 * l), (-.50 * w, .45 * l)], 3), .018, .022, 3)
        q.warp(lambda v: v + np.stack([0 * v[:, 0], .55 * v[:, 2] ** 2 / l * (-.45 if row == 0 else .30), 0 * v[:, 0]], 1))
        q.grad(c0, c1, 'z').aim(o * r0 + A(0, 0, z0), d, unit(o * sin(rad(tilt)) + A(0, 0, 1) * cos(rad(tilt))))
        m.add(q.use('cloth' if row == 0 else 'bone').surface('smooth'), 'hips')
m.add(lathe([(.10, 1.165), (.165, 1.170), (.186, 1.190), (.180, 1.215), (.150, 1.232), (.10, 1.235)], 64, 3).grad(BRZ1, BRZ2, 'z').use('metal'), 'hips')
m.add(ball((.052, .026, .052), 32, 12).move(0, -.186, 1.20).paint(BRZ2).use('metal'), 'hips')
m.add(ball((.034, .022, .034), 28, 10).move(0, -.200, 1.20).grad(TEAL1, TEAL2, 'z').use(GLOW), 'hips')

# ---------------------------------------------------------------- torso
_tp = spline([(1.16, .140, .118), (1.27, .110, .096), (1.36, .118, .102), (1.50, .152, .126), (1.64, .176, .142), (1.76, .178, .136), (1.86, .160, .112),
              (1.93, .110, .084), (1.985, .064, .060), (2.05, .052, .052), (2.12, .054, .054)], 6)
TX, TY = (lambda z: np.interp(z, _tp[:, 0], _tp[:, 1])), (lambda z: np.interp(z, _tp[:, 0], _tp[:, 2]))
a48 = ang[::2]


def torso(a, z, off=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    b = .030 * np.exp(-((z - 1.70) / .085) ** 2) * np.exp(-((np.abs(np.arctan2(sin(a), cos(a))) - .52) / .36) ** 2)
    return np.stack([(TX(z) + off + b) * sin(a), -(TY(z) + off + b) * cos(a), z], -1)


zs = np.linspace(1.17, 2.12, 27)
g = rings([torso(ang[::2], z) for z in zs], False, 180).use('skin')
g.col[:, :3] = mix(JADE0, JADE1, smoothstep(g.v[:, 2], 1.2, 1.75))
g.tint('#a4dcc8', smoothstep(g.v[:, 2], 1.90, 2.02))
m.add(g, bones=['hips', 'waist', 'chest', 'neck'], power=5)
TB = ['waist', 'chest']
for i, (zb, zf) in enumerate(((1.36, 1.30), (1.455, 1.385), (1.55, 1.47), (1.645, 1.555))):   # a corset of ribs
    for q in (1, -1):
        a = np.radians(np.linspace(172, 24, 12))
        z = zb + .035 * sin(np.linspace(0, pi, 12)) + (zf - zb) * np.linspace(0, 1, 12) ** 1.6
        p = torso(q * a, z, .012)
        w = .021 * (.55 + .45 * sin(np.linspace(.12, pi - .15, 12)))
        m.add(tube(p, np.stack([w * .72, w * 1.25], 1), 12, 2, up=(0, 0, 1)).grad(BONE1, BONE2, 'z').use('bone').surface('smooth'), bones=TB, power=5)
bk = [torso(pi, z, .014) for z in np.linspace(1.24, 1.92, 9)]                          # spine: nine even beads
for i, p in enumerate(bk):
    m.add(ball((.034, .024, .030), 22, 10).move(*p).paint(BONE2).use('bone').surface('smooth'), bones=['waist', 'chest'], power=5)
busk = plate(closed([(0, -.20), (.036, -.10), (.030, .06), (.056, .15), (0, .19), (-.056, .15), (-.030, .06), (-.036, -.10)], 4), .014, .014, 3)
m.add(busk.grad(BRZ1, BRZ2, 'z').move(0, -.150, 1.47).use('metal').warp(lambda v: np.stack([v[:, 0], v[:, 1] - (TY(v[:, 2]) - .112), v[:, 2]], 1)), bones=TB, power=5)
m.add(ball((.030, .022, .042), 24, 12).move(0, -.196, 1.60).grad(TEAL1, TEAL2, 'z').use(GLOW), 'chest')

# Shoulder shells, a round neck piece, and a web of bone for a collar.
sh_ = lathe([(.092, 1.900), (.150, 1.893), (.186, 1.880), (.196, 1.862), (.182, 1.850), (.12, 1.86)], 72, 3)
sh_.warp(lambda v: v * [1.0, .84, 1])
m.add(sh_.grad(BRZ1, BRZ2, 'z').use('metal'), 'chest')
for i in (0, 6, 1, 5, 2, 4, 3):                # a ruff of seven broad petals, the middle one in front
    b = rad(-93 + 31 * i)
    o = A(sin(b), cos(b), 0)
    l, w = .40 - .035 * abs(i - 3), .230 - .012 * abs(i - 3)
    d = unit(o * .80 + A(0, .06, .72))
    face_ = unit(np.cross(np.cross(d, o), d)) * -1
    face_ = face_ if face_[2] > 0 else -face_
    ol = closed([(-.26 * w, 0), (.26 * w, 0), (.50 * w, .50 * l), (.36 * w, .82 * l), (0, l), (-.36 * w, .82 * l), (-.50 * w, .50 * l)], 4)
    lift = .006 * (3 - abs(i - 3)) * face_
    p0 = A(0, .012, 1.888) + o * [.105, .085, 0] + lift
    bow = lambda v, l=l: v + np.stack([0 * v[:, 0], -.42 * (v[:, 2] / l) ** 2 * .10 + 1.1 * v[:, 0] ** 2, 0 * v[:, 0]], 1)
    m.add(plate(ol, .020, .008, 3).warp(bow).grad(JADE1, BONE2, 'z', .02, .16).aim(p0, d, face_).use('bone').surface('smooth'), 'collar')
    e = bow(np.stack([ol[:, 0], 0 * ol[:, 0], ol[:, 1]], 1))
    e = np.vstack([e[len(e) // 7 * 1 + 1:], e[:0]])
    g = tube(e, .0115, 9, 1).aim(p0, d, face_)
    m.add(g.paint(BRZ2).use('metal'), 'collar')

# ---------------------------------------------------------------- head: a round mask, half moon and half night
RX, RY, RZ = .158, .172, .200


def skull(x, z, off=0.0):
    """Point on the face, x and z in metres along it from the middle of the mask."""
    az, el = np.asarray(x, float) / RX, np.asarray(z, float) / RZ
    k = 1 - .20 * smoothstep(-sin(el), .15, 1)                  # narrows to the chin
    return HC + np.stack([(RX + off) * sin(az) * cos(el) * k, -(RY + off) * cos(az) * cos(el) * (1 - .06 * (1 - k)), (RZ + off) * sin(el)], -1)


hd = ball((1, 1, 1), 48, 28, 180)
d = hd.v.copy()
k = 1 - .20 * smoothstep(-d[:, 2], .15, 1)
hd.v = HC + np.stack([d[:, 0] * RX * k, d[:, 1] * RY, d[:, 2] * RZ], 1)
m.add(hd.paint(JADE0).use('skin'), 'head')
on = lambda off, dx=0, dz=0: (lambda x, z: skull(x + dx, z + dz, off))
MR = .176                                     # mask radius along the face
th = np.linspace(-pi / 2, pi / 2, 29)
moon = np.vstack([np.stack([MR * cos(th), MR * 1.10 * sin(th)], 1), np.stack([-.030 * cos(th[::-1]) * 0 - .034 * cos(th[::-1]), MR * 1.10 * sin(th[::-1])], 1)[1:-1]])


def patch(outline, inner, thick, fn, n=7):
    """A curved piece between two edges given as (x0(z), x1(z)) rows, so that a crescent or a half moon stays even."""
    return onto(flat(outline, thick, .0, n), fn)


def lune(x0, x1, z0, z1, thick, fn, nx=14, nz=26):
    """A sheet between two curves x0(t), x1(t), t from the bottom tip to the top tip; rolled edges, open back."""
    t = (1 - cos(np.linspace(0, pi, nz))) / 2
    s = np.linspace(-1, 1, nx)
    v, f = [], []
    for i, u in enumerate(t):
        for q in s:
            x = x0(u) + (x1(u) - x0(u)) * (q + 1) / 2
            lift = thick * (1 - abs(q) ** 6) * min(1, 4 * math.sin(pi * u) + .15)
            v.append((x, -lift, z0 + (z1 - z0) * u))
    for i in range(nz - 1):
        for j in range(nx - 1):
            a = i * nx + j
            f.append((a, a + 1, a + nx + 1, a + nx))
    return onto(Geo(v, f, sharp=70), fn)


W_ = lambda u: MR * np.sqrt(np.maximum(1 - (2 * u - 1) ** 2, 0))
bump = lambda x, z, cx, cz, rx, rz: np.exp(-((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2)


def relief(x, z):
    """The carving of the mask: a stern brow, a straight nose, hollow sockets, cheekbones and a chin. No mouth."""
    ax = np.abs(x)
    r = .018 * np.exp(-((z - .046 - .34 * ax) / .017) ** 2) * smoothstep(ax, .135, .085)
    r = r + (.011 + .019 * smoothstep(z, .045, -.040)) * np.exp(-(x / .0155) ** 2) * smoothstep(z, -.066, -.046) * smoothstep(z, .095, .045)
    return r - .017 * bump(ax, z, .066, .010, .040, .024) + .012 * bump(ax, z, .088, -.042, .032, .024) + .012 * bump(x, z, 0, -.140, .034, .026) + .004 * bump(x, z, 0, -.090, .045, .020)


porc = lambda off: (lambda x, z: skull(x, z, off + relief(x, z)))
g = lune(lambda u: -W_(u), lambda u: W_(u), -MR * 1.12, MR * 1.12, .017, porc(.0), 37, 40)
x_, z_ = g.p0[:, 0], g.p0[:, 2]
g.col[:, :3] = mix(PORC0, PORC1, smoothstep(z_, -.19, .02))
g.tint('#7fa79a', .75 * bump(np.abs(x_), z_, .066, .010, .032, .018))
m.add(g.use('bone').surface('smooth'), 'head')
c = np.linspace(0, 2 * pi, 65)[:-1]
rim = skull(MR * cos(c), MR * 1.12 * sin(c), .008)
q = [rim + (rim - HC) * 0]
nrm_ = unit_rows = (rim - HC) / np.linalg.norm(rim - HC, axis=1, keepdims=True)
tan = np.roll(rim, -1, 0) - np.roll(rim, 1, 0)
tan /= np.linalg.norm(tan, axis=1, keepdims=True)
bi = np.cross(nrm_, tan)
m.add(rings([rim + .0155 * (cos(s) * nrm_ + sin(s) * bi) for s in np.linspace(0, 2 * pi, 11)]).paint(BRZ2).use('metal'), 'head')
# One socket is open and dark, with a cold light far in; through the other, blind one runs a crack mended with gold.
alm = closed([(-.044, -.012), (-.020, .010), (.016, .021), (.046, .024), (.030, -.004), (-.004, -.018)], 5)
m.add(onto(flat(alm * [-1.18, 1.32], .004, .001, 5), lambda x, z: porc(.0185)(x - .066, z + .014)).paint('#0b2a25').use('cloth'), 'head')
m.add(onto(flat(alm * [-.80, .42], .003, .004, 4), lambda x, z: porc(.0230)(x - .066, z + .015)).paint('#d8fff6').use('glow:#8ff5e0'), 'eye')
for q, r in (([(.034, .188), (.046, .150), (.030, .118), (.052, .080), (.044, .048), (.068, .016), (.058, -.022), (.086, -.060), (.076, -.098), (.092, -.140)], .0052),
             ([(.052, .080), (.082, .094), (.096, .124)], .0036), ([(.068, .016), (.104, .006), (.124, .022), (.150, .012)], .0040),
             ([(.058, -.022), (.030, -.040), (.034, -.070), (.018, -.092)], .0036), ([(.086, -.060), (.112, -.070), (.128, -.058)], .0030)):
    P = np.vstack([np.linspace(a_, b_, 4)[:-1] for a_, b_ in zip(np.array(q)[:-1], np.array(q)[1:])] + [np.array(q)[-1:]])
    m.add(tube(porc(.0175)(*P.T), r * np.linspace(1, .45, len(P)), 9, 1).paint(BRZ2).use('metal'), 'head')

# Hair: wound like thread, in a coil round the head and a great bobbin of a knot.
AX = unit(A(0, .62, .78))


def coil(cen, ax, prof, n, amp, seg, c0, c1, k=4):
    g, idx = rolls(lambda z: np.interp(z, *np.array(prof).T), n, prof[0][0], prof[-1][0], amp, seg, k)
    t = smoothstep(g.v[:, 2], prof[0][0], prof[-1][0])
    g.col[:, :3] = mix(c0, c1, t)
    return g.aim(cen, ax, (0, -1, 0)).use('metal', 80)


hs = spline([(-.075, .186), (-.03, .200), (.03, .200), (.09, .180), (.14, .145), (.18, .095), (.200, .050)], 6)
m.add(coil(HC + A(0, .062, .006), unit(A(0, .80, .60)), hs, 7, .019, 52, JADE1, JADE2), 'head')
KN = HC + A(0, .175, .235)
KA = unit(A(0, .50, .85))
ks = spline([(-.115, .080), (-.10, .125), (-.05, .162), (0, .172), (.05, .162), (.095, .122), (.120, .070), (.128, .02)], 6)
m.add(coil(KN, KA, ks, 6, .020, 52, JADE2, SILK), 'head')
m.add(lathe([(0, .115), (.040, .122), (.030, .140), (.014, .152), (.018, .168), (0, .205)], 24, 3).aim(KN, KA).paint(BRZ2).use('metal'), 'head')
m.add(ring(.118, .018, 56, 12).aim(KN - KA * .105, KA).paint(BRZ2).use('metal'), 'head')
for q in (1, -1):                              # two bone pins through the knot, two loops at the temples
    d = unit(A(q * .82, .10, .50))
    m.add(tube([KN - d * .27, KN, KN + d * .27], [.010, .017, .019], 12, 4).grad(BONE1, BONE2, 'z').use('bone').surface('smooth'), 'head')
    m.add(lathe([(0, .245), (.024, .252), (.030, .275), (.018, .315), (0, .370)], 20, 3).aim(KN, d).grad(JADE1, SILK, 'x').use('bone').surface('smooth'), 'head')
    p = [(q * .150, -.030, 2.29), (q * .200, -.030, 2.19), (q * .200, .010, 2.09), (q * .165, .085, 2.08), (q * .13, .13, 2.17)]
    m.add(tube(p, [.020, .027, .029, .027, .020], 14, 6).grad(JADE1, JADE2, 'z').use('metal'), 'head')
# A crescent of bronze behind the head.
t = np.radians(np.linspace(-222, 42, 25))
cr = np.stack([.305 * cos(t), 0 * t, .305 * sin(t)], 1) @ np.array(Euler((rad(-20), 0, 0)).to_matrix()).T + HC + A(0, .16, .13)
w = sin(np.linspace(0, pi, 25)) ** .7
m.add(tube(cr, np.stack([.004 + .042 * w, .004 + .017 * w], 1), 14, 2, up=(0, 1, 0)).grad(BRZ1, BRZ2, 'z').use('metal'), 'head')

# ---------------------------------------------------------------- four arms and their needles
for k_, (S, E, Wr), big in (('u', (SHU, ELU, WRU), 1.0), ('l', (SHL, ELL, WRL), .92)):
    n1, n2, n3 = (k_ + x + '.L' for x in ('arm1', 'arm2', 'hand'))
    X = A(1, 0, 0)
    up = tube([S - X * .05, S + X * .06, S + X * .20, E - X * .02, E + X * .05], np.array([.050, .056, .047, .040, .038]) * big, 24, 5)
    m.add(up.grad(JADE1, JADE2, 'x').use('skin'), bones=['chest', n1, n2], power=6, mirror=True)
    fo = tube([E - X * .03, E + X * .08, E + X * .22, Wr - X * .02, Wr + X * .03], np.array([.037, .043, .036, .028, .028]) * big, 24, 5)
    m.add(fo.grad(BONE1, BONE2, 'x').use('bone').surface('smooth'), bones=[n1, n2, n3], power=6, mirror=True)
    pd = lathe([(.0, .085), (.045, .080), (.085, .055), (.108, .015), (.112, -.020), (.100, -.040), (.085, -.030)], 40, 4)
    tilt_ = unit(A(.62, -.05, .78)) if k_ == 'u' else unit(A(.80, -.12, .45))
    m.add(pd.scale(1.0 * big, .88 * big, 1.0 * big).grad(BONE1, BONE2, 'z').use('bone').surface('smooth').aim(S + X * .055 + A(0, 0, .010), tilt_), n1, mirror=True)
    m.add(ring(.106 * big, .0125, 40, 10).scale(1, .88, 1).move(0, 0, -.026).aim(S + X * .055 + A(0, 0, .010), tilt_).paint(BRZ2).use('metal'), n1, mirror=True)
    for x, r, w in ((-.012, .046, .016), (.012, .046, .016)):
        m.add(ring(r * big, w, 32, 12).aim(E + X * (x * 1.2), (1, 0, 0)).paint(BRZ2).use('metal'), n2, mirror=True)
    for x in (-.055, -.020):
        m.add(ring(.034 * big, .0115, 28, 10).aim(Wr + X * x, (1, 0, 0)).paint(BRZ2).use('metal'), n2, mirror=True)
    # A closed hand: palm, four fingers round the needle, thumb across.
    G_ = Wr + A(.092, -.016, 0)
    pal = [ball((.056, .030, .050), 24, 14).move(*(Wr + A(.045, .014, 0))), tube([Wr, Wr + A(.05, .008, 0)], [.028, .034], 18, 4)]
    hg = fuse(pal, voxel=.0072, smooth=4, tris=560)
    m.add(hg.paint(BONE2).use('bone').surface('smooth'), n3, mirror=True)
    for j in range(4):
        z = .040 - .0265 * j
        l = (1.0, 1.08, 1.04, .92)[j]
        p = [Wr + A(.076, .020, z), Wr + A(.120 * l, .010, z), Wr + A(.128 * l, -.030, z), Wr + A(.092, -.052, z), Wr + A(.062, -.040, z)]
        m.add(tube(p, [.0145, .0150, .0145, .0135, .0120], 10, 3).paint(BONE2).use('bone').surface('smooth'), n3, mirror=True)
    m.add(tube([Wr + A(.030, -.012, .040), Wr + A(.062, -.040, .056), Wr + A(.100, -.056, .044)], [.016, .0155, .0125], 10, 4).paint(BONE2).use('bone').surface('smooth'), n3, mirror=True)
    # Needle: bone shaft, bronze collars, an open eye with thread wound under it.
    nn = k_ + 'needle.L'
    up_ = A(0, 0, 1)
    m.add(tube([G_ - up_ * .36, G_ - up_ * .18, G_, G_ + up_ * .40, G_ + up_ * .80], [.021, .024, .025, .021, 0], 16, 4).grad(BONE1, BONE2, 'z').use('bone').surface('smooth'), nn, mirror=True)
    ey = [G_ + A(.036 * sin(t), 0, -.425 - .075 * cos(t)) for t in np.linspace(0, 2 * pi, 29)[:-1]]
    ey = np.array(ey)
    tg = np.roll(ey, -1, 0) - np.roll(ey, 1, 0)
    tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    sd = np.cross(tg, A(0, 1, 0))
    m.add(rings([ey + .0145 * (cos(s) * sd + sin(s) * A(0, 1, 0)) for s in np.linspace(0, 2 * pi, 11)]).paint(BRZ2).use('metal'), nn, mirror=True)
    for z in (-.335, -.115):
        m.add(ring(.027, .012, 24, 10).move(*(G_ + up_ * z)).paint(BRZ2).use('metal'), nn, mirror=True)
    w_ = turn([(.026 + .010 * abs(math.sin(pi * t * 7)) ** .7, -.32 + .19 * t) for t in np.linspace(0, 1, 29)], 10).move(*G_)
    m.add(w_.paint(TEAL1).use('metal'), nn, mirror=True)

# ---------------------------------------------------------------- the great spool
for q in (1, -1):
    f_ = lathe([(0, .395), (.10, .392), (.30, .380), (.43, .365), (.468, .350), (.478, .328), (.462, .306), (.42, .300), (.22, .290), (0, .285)], 80, 3)
    f_.grad(BONE1, BONE2, 'z', .29, .39).use('bone').surface('smooth')
    m.add(f_.aim(SP, (q, 0, 0), (0, 0, 1)), 'reel')
    m.add(ring(.474, .026, 80, 12).aim(SP + A(q * .328, 0, 0), (q, 0, 0)).paint(BRZ2).use('metal'), 'reel')
    m.add(lathe([(0, .458), (.040, .452), (.066, .432), (.072, .400), (.095, .392), (.098, .38), (0, .37)], 40, 3).grad(BRZ1, BRZ2, 'z').use('metal').aim(SP, (q, 0, 0), (0, 0, 1)), 'reel')
    m.add(lathe([(.030, .44), (.030, .585), (.052, .592), (.050, .612), (.026, .622), (0, .624)], 28, 2).grad(BRZ1, BRZ2, 'z').use('metal').aim(SP, (q, 0, 0), (0, 0, 1)), 'reel')      # the axle
    m.add(lathe([(.034, .478), (.078, .478), (.092, .490), (.094, .550), (.080, .566), (.034, .566)], 40, 2, 180).grad(IRON1, IRON2, 'z').use('metal').aim(SP, (q, 0, 0), (0, 0, 1)), 'yoke')      # its bearing
    m.add(ring(.080, .010, 40, 10).aim(SP + A(q * .566, 0, 0), (q, 0, 0)).paint(BRZ2).use('metal'), 'yoke')
    for i in range(8):                         # eight petals inlaid round the hub
        a = 2 * pi * i / 8
        o = A(0, cos(a), sin(a))
        p = flat(flame(.105, .235, 0, 9), .012, .006, 2).move(0, 0, .135).aim(SP + A(q * .3835, 0, 0), o * .994 - A(q * .055, 0, 0), (q, 0, 0))
        m.add(p.grad(JADE1, JADE2, o).use('cloth'), 'reel')
g, idx = rolls(lambda z: .335 + .035 * math.cos(z / .30 * pi / 2), 8, -.292, .292, .028, 60)
g.col[:, :3] = mix(TEAL1, TEAL2, .5 + .5 * cos(g.v[:, 2] / .30 * pi))
m.add(g.use('metal', 80).aim(SP, (1, 0, 0), (0, 0, 1)), 'reel')



# The yoke: wrought iron ribs that grow from a hinge between the shoulders and hold the axle on both sides.
def iron(P, w0, w1, up, k=4, bone='yoke', sides=14, mir=True):
    P = spline(P, k)
    t = np.linspace(0, 1, len(P))
    w = w0 + (w1 - w0) * t + .010 * sin(pi * t)
    m.add(tube(P, np.stack([w, w * .62], 1), sides, 1, up=up).grad(IRON0, IRON2, 'z').use('metal').surface('smooth'), bone, mirror=mir)


iron([HG + A(.035, .010, .045), (.17, .27, 1.960), (.39, .40, 2.015), (.52, .62, 1.940), (.540, .84, 1.760), (.525, .955, 1.665)], .038, .032, (1, 0, 0), 3)
iron([HG + A(.035, .010, -.045), (.18, .285, 1.560), (.40, .40, 1.420), (.525, .60, 1.400), (.545, .82, 1.500), (.525, .955, 1.585)], .036, .030, (1, 0, 0), 3)
iron([(.40, .405, 2.012), (.465, .470, 1.86), (.470, .485, 1.72), (.465, .465, 1.56), (.405, .400, 1.425)], .020, .020, (1, 0, 0), 3)            # a stay between the two
iron([(.525, .62, 1.935), (.575, .70, 1.86), (.555, .72, 1.76), (.530, .67, 1.76), (.530, .67, 1.81)], .016, .007, (1, 0, 0), 3)                # and a scroll
iron([(.527, .60, 1.402), (.575, .70, 1.46), (.555, .73, 1.56), (.530, .68, 1.57), (.530, .67, 1.52)], .016, .007, (1, 0, 0), 3)
for z_, y_, x_ in ((2.005, .385, .355), (1.432, .385, .360)):                 # gilded collars where the stay is forged on
    m.add(ring(.040, .012, 24, 10).aim((x_, y_, z_), (.9, .45, 0)).paint(BRZ2).use('metal'), 'yoke', mirror=True)
m.add(tube([HG + A(0, .015, -.085), HG + A(0, .022, 0), HG + A(0, .015, .085)], [(.030, .018), (.058, .026), (.030, .018)], 20, 4, up=(1, 0, 0)).grad(IRON0, IRON2, 'z').use('metal').surface('smooth'), 'yoke')
m.add(tube([HG - A(.135, 0, 0), HG + A(.135, 0, 0)], .024, 18, 4).paint(BRZ2).use('metal'), 'yoke')                                             # the hinge pin
m.add(lathe([(.0, .125), (.040, .130), (.046, .145), (.040, .162), (0, .168)], 28, 2).paint(IRON2).use('metal').aim(HG, (1, 0, 0)), 'chest', mirror=True)
for P in ([HG + A(.145, 0, 0), (.165, .175, 1.86), (.150, .095, 1.925), (.115, .010, 1.925)], [HG + A(.145, 0, 0), (.155, .165, 1.68), (.150, .130, 1.58), (.105, .135, 1.50)]):
    iron(P, .030, .022, (1, 0, 0), 3, 'chest')                               # her side of it: a strap over the shoulder and one down the back

# ---------------------------------------------------------------- threads

def thread(name, P0, P1, P2, r, mt, col, seg=22, sides=8):
    P = [np.asarray(p, float) for p in (P0, P1, P2)]
    t = np.linspace(0, 1, seg + 1)
    c = np.outer((1 - t) ** 2, P[0]) + np.outer(2 * t * (1 - t), P[1]) + np.outer(t * t, P[2])
    g = tube(c, r, sides, 1).paint(col).use(mt)
    near = np.argmin(np.linalg.norm(g.v[:, None] - c[None], axis=2), axis=1)
    u = t[near]
    for j, k in enumerate('abc'):
        m.bone(name + k, P[j], P[j] + A(0, 0, .1), 'root')
    g.w = ('map', {name + 'a': (1 - u) ** 2, name + 'b': 2 * u * (1 - u), name + 'c': u * u}, 0)
    m.add(g)
    REST_T[name] = P


REST_T = {}
thread('threadL', SP + A(.10, -.36, .05), (.55, .55, 1.75), (.66, -.15, 2.1), .0115, GLOW, TEAL1)
thread('threadR', SP + A(-.10, -.36, .05), (-.55, .55, 1.75), (-.66, -.15, 2.1), .0115, GLOW, TEAL1)
thread('cradle', (.5, -.5, 1.4), (0, -.7, 1.2), (-.5, -.5, 1.4), .0115, GLOW, TEAL1)
W0, W1, W2, W3 = '#f4fff9', '#adf7d8', '#4ccf9f', '#1f7f66'
for i in range(4):
    thread(f'fx_line{i}', (0, -1, 1.6), (0, -3.5, 1.4), (0, -6, 1.2), .016, 'fx', W1, 26, 6)

# ---------------------------------------------------------------- effects
HIT = A(0, -6.2, 1.15)
FLOOR = A(0, -6.2, .035)


def egg(c, r, h, a, u):
    """Point on an egg of thread round c: angle a, height u from 0 to 1."""
    a, u = np.broadcast_arrays(np.asarray(a, float), np.asarray(u, float))
    q = r * np.sin(pi * (.10 + .80 * u)) ** .62
    return np.asarray(c) + np.stack([q * sin(a), -q * cos(a), h * (u - .5)], -1)


u = np.linspace(0, 1, 18)
m.bone('fx_net', HIT, HIT + A(0, 0, .3), 'root')
m.bone('fx_net2', HIT, HIT + A(0, 0, .3), 'root')
for i in range(8):
    for q, bn in ((1, 'fx_net'), (-1, 'fx_net2')):
        m.add(tube(egg(HIT, .92, 2.05, 2 * pi * i / 8 + q * 2.0 * u, u), .021, 6, 1).paint(W1 if q > 0 else W0, 1).use('fx'), bn)
for k in (.02, .5, .98):
    m.add(ring(.92 * math.sin(pi * (.10 + .80 * k)) ** .62, .030, 72, 6).move(*(HIT + A(0, 0, 2.05 * (k - .5)))).paint(W0, 1).use('fx'), 'fx_net')
m.bone('fx_star', HIT, HIT + A(0, 0, .3), 'root')
m.bone('fx_star2', HIT, HIT + A(0, 0, .3), 'root')
m.add(fxg(ball(.40, 24, 14).move(*HIT), W0), 'fx_star')
for i in range(18):
    el = (.12, .80, -.5)[0 if i < 8 else 1 if i < 14 else 2]
    a = 2 * pi * (i / 8 if i < 8 else (i - 8 + .5) / 6 if i < 14 else (i - 14 + .5) / 4)
    d = A(cos(el) * cos(a), cos(el) * sin(a), sin(el))
    l = 1.75 if i % 2 else 1.25
    g = tube([HIT + d * .25, HIT + d * .60, HIT + d * l], [.045, .080, 0], 8, 3, cap='none')
    g.col[:, :3] = mix(W0, '#ffd27a' if i % 2 else W2, smoothstep(np.linalg.norm(g.v - HIT, axis=1), .4, l))
    m.add(g.use('fx'), 'fx_star' if i % 2 else 'fx_star2')
for n, R_, w, c_ in (('fx_floor1', 1.0, .24, '#ffd27a'), ('fx_floor2', .66, .14, W0)):
    m.bone(n, FLOOR, FLOOR + A(0, 0, .3), 'root')
    m.add(flatring(R_, w, W3, '#eaa93a' if '1' in n else W2, c_, (0, .85, 1), 88, 'z', FLOOR + A(0, 0, .02 if '2' in n else 0)), n)
sparks = []
for i in range(8):
    b = m.bone(f'fx_spark{i}', HIT, HIT + A(0, 0, .1), 'root')
    m.add(fxg(tube([HIT - A(0, 0, .14), HIT, HIT + A(0, 0, .14)], [0, .055, 0], 8, 2), W0 if i % 2 else '#ffe0a0'), b)
    sparks.append(b)
# Cocoon: broad ribbons of thread wound round her in four storeys.
CC = A(0, 0, 1.42)
CR, CH, TURNS = 1.24, 2.78, 5
storeys = []
for j in range(4):
    b = m.bone(f'fx_coil{j}', CC, CC + A(0, 0, .3), 'root')
    storeys.append(b)
    u = np.linspace(j / 4, (j + 1) / 4, 65)
    a = 2 * pi * TURNS * u
    for k, (dz, w, c_, off) in enumerate(((0, .125, W1, 0), (.125, .018, W0, .012), (-.125, .018, '#ffe0a0', .012))):
        lo, hi_ = egg(CC, CR + off, CH, a, np.clip(u + (dz - w) / CH * 1.0, 0, 1)), egg(CC, CR + off, CH, a, np.clip(u + (dz + w) / CH, 0, 1))
        s = np.linspace(0, 1, 4 if k == 0 else 2)
        v = np.concatenate([(lo * (1 - q) + hi_ * q) + (lo - CC) * [1, 1, 0] * .018 * math.sin(pi * q) for q in s])
        n = len(u)
        f = [(q * n + i, q * n + i + 1, (q + 1) * n + i + 1, (q + 1) * n + i) for q in range(len(s) - 1) for i in range(n - 1)]
        g = Geo(v, f, mat='fx', sharp=180)
        g.col[:, :3] = mix(TEAL1, W2, np.repeat(sin(pi * s), n)) if k == 0 else rgb(W0)
        g.col[:, 3] = .92 if k == 0 else 1
        m.add(g, b)
m.bone('fx_whirl', (0, 0, .04), (0, 0, .3), 'root')
m.add(flatring(1.45, .30, W3, W2, W1, (0, .8, 1), 96, 'z', (0, 0, .04)), 'fx_whirl')

# ---------------------------------------------------------------- moves
LEN = {'u': (np.linalg.norm(ELU - SHU), np.linalg.norm(WRU - ELU)), 'l': (np.linalg.norm(ELL - SHL), np.linalg.norm(WRL - ELL))}
SHO = {'u': SHU, 'l': SHL}
deg = lambda q: tuple(math.degrees(v) for v in q.to_euler('XYZ'))


def frame(d, n):
    d = Vector(d).normalized()
    n = Vector(n)
    n = (n - d * n.dot(d)).normalized()
    return Matrix((d, n, d.cross(n))).transposed()


def reach(p, k, side, target, pole, ndl):
    """Hand k ('u' or 'l') of a side to a point (world), elbow towards pole, needle along ndl. Adds to pose p."""
    s = 1 if side == '.L' else -1
    M = world(p, 'chest')
    Mi = M.inverted()
    T, S = Mi @ Vector(target), Vector(SHO[k] * [s, 1, 1])
    pl = (Mi.to_3x3() @ Vector(pole)).normalized()
    a, b = LEN[k]
    d = T - S
    D = min(max(d.length, .12), (a + b) * .995)
    u = d.normalized()
    n = u.cross(pl).normalized()
    q = n.cross(u)
    if q.dot(pl) < 0:
        q = -q
    x = (a * a + D * D - b * b) / (2 * D)
    K = S + u * x + q * math.sqrt(max(a * a - x * x, 0))
    E = S + u * D
    F0 = frame((s, 0, 0), Vector((s, 0, 0)).cross(Vector((0, 1, 0))))
    R1 = frame(K - S, n) @ F0.transposed()
    R2 = frame(E - K, n) @ F0.transposed()
    N = Mi.to_3x3() @ Vector(ndl)
    N.normalize()
    fx = (E - K).normalized()
    fx = (fx - N * fx.dot(N)).normalized()                  # the hand looks along the forearm
    R3 = frame(N, fx * s) @ frame((0, 0, 1), (1, 0, 0)).transposed()
    p[f'{k}arm1{side}'] = deg(R1.to_quaternion())
    p[f'{k}arm2{side}'] = deg((R1.transposed() @ R2).to_quaternion())
    p[f'{k}hand{side}'] = deg((R2.transposed() @ R3).to_quaternion())


# Hands at rest: (point, needle) for upper left, upper right, lower left, lower right.
HANDS = ('uL', 'uR', 'lL', 'lR')
H0 = {'uL': ((.70, -.20, 2.20), (.62, -.10, .80)), 'uR': ((-.72, -.26, 2.06), (-.70, -.22, .66)),
      'lL': ((.52, -.46, 1.44), (.72, -.62, .10)), 'lR': ((-.48, -.50, 1.52), (-.66, -.66, .22))}
POLE = {'u': (.55, .55, -.62), 'l': (.62, .45, -.65)}
GRIP0 = A(.092, -.016, 0)


def lady(L, ch, loop=False):
    """Channels {name: {frame: value}} -> fn(frame). Hands are given in the space of the resting chest, and ride with it."""
    z3 = {0: (0, 0, 0)}
    T_ = {k: track(L, ch.get(k, z3)) for k in ('loc', 'hips', 'waist', 'chest', 'head', 'spool')}
    spin, reel = track(L, ch.get('spin', {0: 0})), track(L, ch.get('reel', {0: 0}))
    lid = track(L, ch.get('lid', {0: 1}))
    slack = track(L, ch.get('slack', {0: 1}))
    pos, ndl = {}, {}
    for h in HANDS:
        pos[h] = track(L, ch.get(h, {0: H0[h][0]}))
        ndl[h] = track(L, ch.get(h + '_n', {0: H0[h][1]}))
    env = np.ones(L + 1) if loop else np.array([max(min(1, f / 8), 0) * max(min(1, (L - f) / 12), 0) for f in range(L + 1)])
    follow = spring(T_['loc'], .24, .55, loop)
    lean = spring(T_['chest'] + T_['waist'] + T_['hips'], .45, .35, loop)

    def fn(f):
        e = env[f]
        ph = 2 * pi * f / L
        bob = .022 * sin(ph) * (1 if loop else e)
        p = {'hips': dict(loc=tuple(T_['loc'][f] + A(0, 0, bob)), rot=tuple(T_['hips'][f])),
             'skirt': dict(rot=tuple(quat_z(T_['hips'][f], spin[f]))),
             'waist': tuple(T_['waist'][f]), 'chest': tuple(T_['chest'][f]), 'neck': tuple(T_['head'][f] * .35), 'head': tuple(T_['head'][f] * .65),
             'collar': tuple(np.clip((T_['chest'][f] + T_['waist'][f] + T_['hips'][f] - lean[f]) * -.8, -16, 16)),
             'eye': dict(scale=(1, 1, max(.08, lid[f])))}
        C = world(p, 'chest')
        hw = {}
        for i, h in enumerate(HANDS):
            k, s = h[0], '.' + h[1]
            q = 1 if s == '.L' else -1
            sway = A(.012 * sin(ph + i), .010 * cos(ph + 1.7 * i), .022 * sin(ph + 1.3 * i)) * e
            reach(p, k, s, C @ Vector(pos[h][f] + sway), C.to_3x3() @ Vector(np.array(POLE[k]) * [q, 1, 1]), C.to_3x3() @ Vector(ndl[h][f]))
            M = world(p, k + 'hand' + s)
            wr = {'u': WRU, 'l': WRL}[k]
            hw[h] = M @ Vector((wr + GRIP0) * [q, 1, 1])
        so = follow[f] + T_['spool'][f] + A(0, 0, .045 * sin(ph + 1.2) * e)
        to, r0 = np.array(C.inverted() @ Vector(SP + so)) - HG, SP - HG    # the yoke swings on its hinge, so that the heavy spool hangs level behind her
        swing = math.degrees(math.atan2(to[2], to[1]) - math.atan2(r0[2], r0[1]))
        p['yoke'] = (min(max(swing, -34), 34), 0, 0)
        p['reel'] = (reel[f], 0, 0)
        S_ = world(p, 'spool')
        for n, h, s in (('threadL', 'uL', 1), ('threadR', 'uR', -1)):
            a, c = np.array(S_ @ Vector(SP + A(s * .12, -.10, .375))), np.array(hw[h])
            b = (a + c) / 2 + A(s * .16, .12, -.42 * slack[f] + .02)
            move_thread(p, n, a, b, c)
        a, c = np.array(hw['lL']), np.array(hw['lR'])
        move_thread(p, 'cradle', a, (a + c) / 2 + A(0, -.05, -.34 * slack[f]), c)
        p['_hands'] = hw
        return p
    return fn


def quat_z(hip, a):
    """The skirt stays upright under leaning hips and turns by a."""
    q = quat(np.asarray(hip) * .55).inverted() @ quat((0, 0, a))
    return deg(q)


def move_thread(p, n, a, b, c, sc=1.0):
    for k, P, R_ in zip('abc', (a, b, c), REST_T[n]):
        p[n + k] = dict(loc=tuple(np.asarray(P) - R_), scale=sc)


def clean(fn):
    def g(f):
        p = fn(f)
        p.pop('_hands', None)
        return p
    return g


off = lambda h, d: tuple(A(*H0[h][0]) + A(*d))
IDLE = 90
idle = lady(IDLE, dict(
    head={0: (-9, 6, 4), 22: (-6, 4, 12), 45: (-4, -5, 0), 68: (-7, -4, -10), 90: (-9, 6, 4)},
    waist={0: (0, 0, 0), 45: (3, 0, 0), 90: (0, 0, 0)}, chest={0: (-4, 0, 3), 45: (-1, 0, -3), 90: (-4, 0, 3)},
    spin={0: 0, 90: 90}, reel={0: 0, 90: -90},
    lid={0: 1, 56: 1, 60: .08, 64: 1, 90: 1},
    uL={0: H0['uL'][0], 30: off('uL', (-.05, -.10, -.08)), 60: off('uL', (.03, .02, .04)), 90: H0['uL'][0]},
    uR={0: H0['uR'][0], 30: off('uR', (-.02, .04, .10)), 60: off('uR', (.05, -.08, -.05)), 90: H0['uR'][0]},
    lL={0: H0['lL'][0], 22: off('lL', (-.10, -.02, .09)), 45: off('lL', (.03, .02, .0)), 68: off('lL', (-.08, 0, -.05)), 90: H0['lL'][0]},
    lR={0: H0['lR'][0], 22: off('lR', (.09, -.02, -.06)), 45: off('lR', (-.03, .02, .0)), 68: off('lR', (.08, 0, .08)), 90: H0['lR'][0]}), True)
play('idle', IDLE, clean(idle), loop=True)
_st = idle(0)

# Attack: she winds up, four needles fly past the target, the threads go tight and the net closes.
ATT, BANG = 82, 48
THROW = {'uR': 19, 'uL': 23, 'lR': 27, 'lL': 31}
STAKE = {'uR': A(-1.18, -5.50, .62), 'uL': A(1.18, -5.50, .62), 'lR': A(-.98, -7.20, .62), 'lL': A(.98, -7.20, .62)}
BACK = {'uR': 60, 'uL': 62, 'lR': 64, 'lL': 66}      # and they come home


def arm_keys(h):
    s = 1 if h[1] == 'L' else -1
    t, u = THROW[h], h[0] == 'u'
    rest, n0 = H0[h]
    back = (s * .50, .34, 2.34) if u else (s * .66, .22, 1.72)
    front = (s * .16, -.80, 1.96) if u else (s * .18, -.78, 1.62)
    pull = (s * .50, -.02, 2.16) if u else (s * .58, -.04, 1.52)
    p = {0: rest, 6: off(h, (0, .06, -.06)), t - 6: back, t - 3: back, t: front, t + 6: tuple(A(*front) * [.95, .97, 1]), BANG - 7: tuple(A(*front) * [1.3, .97, 1.0]), BANG - 1: pull, BANG + 7: pull,
         BACK[h] - 3: tuple(A(*front) * [2.6, .80, 1.0]), BACK[h] + 2: off(h, (0, .06, .04)), ATT: rest}
    n = {0: n0, 6: n0, t - 6: (s * .10, -.55, .84), t - 3: (s * .05, -.75, .66), t: (0, -1, -.05), BANG - 7: (0, -1, 0), BANG - 1: (s * .4, -.6, .7), BACK[h] - 3: (0, -.9, .4), BACK[h] + 3: n0, ATT: n0}
    return p, n


ch = dict(
    loc={0: (0, 0, 0), 8: (0, .06, -.03), 15: (0, .12, .02), 21: (0, -.14, .03), 31: (0, -.26, .03), 40: (0, -.20, .02), 47: (0, .16, -.02), 55: (0, .13, -.02), 66: (0, .02, .03), ATT: (0, 0, 0)},
    hips={0: (0, 0, 0), 14: (-4, 0, -8), 21: (5, 0, 10), 27: (6, 0, -8), 33: (7, 0, 4), 41: (5, 0, 0), 47: (-7, 0, 0), 55: (-6, 0, 0), 66: (1, 0, 0), ATT: (0, 0, 0)},
    waist={0: (0, 0, 0), 14: (-9, 0, -10), 21: (8, 0, 12), 27: (9, 0, -10), 33: (10, 0, 5), 41: (7, 0, 0), 47: (-8, 0, 0), 55: (-7, 0, 0), 66: (2, 0, 0), ATT: (0, 0, 0)},
    chest={0: (-4, 0, 3), 14: (-12, 0, -14), 21: (8, 0, 16), 27: (9, 0, -14), 33: (10, 0, 6), 41: (6, 0, 0), 47: (-11, 0, 0), 55: (-9, 0, 0), 66: (-2, 0, 0), ATT: (-4, 0, 3)},
    head={0: (-9, 6, 4), 14: (14, 0, 16), 21: (-12, 0, -16), 27: (-12, 0, 12), 33: (-14, 0, -4), 41: (-8, 4, 0), 47: (10, -8, 0), 55: (10, -10, -4), 66: (-4, 4, 4), ATT: (-9, 6, 4)},
    spin={0: 0, 8: -20, 34: 700, 44: 780, 48: 760, 60: 800, ATT: 810}, reel={0: 0, 14: 40, 34: -900, 44: -980, 48: -820, 58: -780, 70: -400, ATT: -360},
    slack={0: 1, 14: .7, 21: .25, 41: .3, 47: -.02, 55: .0, 68: 1.1, ATT: 1},
    lid={0: 1, 12: .55, 17: 1.2, 40: 1.0, 45: .5, 48: 1.3, 58: 1.1, ATT: 1})
for h in HANDS:
    ch[h], ch[h + '_n'] = arm_keys(h)
base = lady(ATT, ch)


def tip_frame(d, roll=0.0):
    return (Vector((0, 0, 1)).rotation_difference(Vector(d).normalized()) @ quat((0, 0, roll))).to_matrix().to_4x4()


def attack(f):
    p = base(f)
    hw = p.pop('_hands')
    for i, h in enumerate(HANDS):
        k, s = h[0], '.' + h[1]
        nb = f'{k}needle{s}'
        g = m.bones[nb][0]
        t0, t1 = THROW[h], THROW[h] + 10
        b0, b1 = BACK[h] - 8, BACK[h]
        St = STAKE[h]
        side = 1 if h[1] == 'L' else -1
        end_dir = unit(A(side * .30, -.42, -.85))
        key = f'fx_line{i}'
        if f > t0 and f < b1:
            H = np.array(hw[h])
            if f <= t1:
                t = (f - t0) / (t1 - t0)
                P = H + (St - H) * t + A(0, 0, .75 * math.sin(pi * t))
                D = unit((St - H) + A(0, 0, .75 * pi * math.cos(pi * t))) * (1 - t ** 4) + end_dir * t ** 4
            elif f <= b0:
                w = math.exp(-(f - t1) / 3) * math.sin((f - t1) * 1.6) * .10
                P, D = St, end_dir + A(w, 0, 0)
                pl = float(smoothstep(f, BANG - 5, BANG))
                P = St + (HIT * [1, 1, 0] + A(0, 0, .62) - St) * .16 * pl
            else:
                t = float(smoothstep(f, b0, b1))
                P = St + (H - St) * t + A(0, 0, .9 * math.sin(pi * t))
                D = unit(end_dir * (1 - t) + A(0, .3, 1) * t)
            W = Matrix.Translation(Vector(P)) @ tip_frame(D, 40 * f) @ Matrix.Translation(-Vector(g))
            place_bone(p, nb, W)
            eye_ = P - unit(D) * .47
            tight = float(smoothstep(f, BANG - 7, BANG - 1))
            sag = (.55 * (1 - tight)) * min(1, (f - t0) / 8)
            move_thread(p, key, H, (H + eye_) / 2 - A(0, 0, sag), eye_, max(HIDDEN, pop(f, t0, t0 + 2, b1 - 5, b1, 1)))
        else:
            move_thread(p, key, *[REST_T[key][0]] * 3, HIDDEN)
    q = pchip(f, {38: 1.55, 43: 1.42, BANG: .86, 51: .92, 58: .88})
    on_ = 0 if f <= 36 or f >= 64 else (min(1, (f - 36) / 5) if f < 58 else 1 - ((f - 58) / 6) ** 1.5)
    p['fx_net'] = dict(scale=max(HIDDEN, q * on_), rot=(0, 0, pchip(f, {36: -90, BANG: 60, 64: 75})))
    p['fx_net2'] = dict(scale=max(HIDDEN, q * on_), rot=(0, 0, pchip(f, {36: 90, BANG: -60, 64: -75})))
    p['fx_star'] = dict(scale=pop(f, 47, 50, 51, 57, 1.05), rot=(0, 0, 3 * (f - 47)))
    p['fx_star2'] = dict(scale=pop(f, 48, 52, 53, 59, 1.2), rot=(0, 0, -3 * (f - 47)))
    p['fx_floor1'] = dict(scale=pop(f, 47, 55, 56, 62, 1.8))
    p['fx_floor2'] = dict(scale=pop(f, 49, 57, 58, 63, 1.6))
    for i, b in enumerate(sparks):
        a = 2 * pi * (i + .3) / 8
        t = np.clip((f - 48) / 14, 0, 1)
        r = 1.8 * (1 - (1 - t) ** 2)
        p[b] = dict(loc=(r * cos(a), r * sin(a), .3 + .8 * t - 1.3 * t * t + .4 * (i % 2)), rot=(0, 0, 90 * t), scale=pop(f, 48, 51, 55, 62, 1))
    return p


play('attack', ATT, attack, hit=BANG)

# Defence: she turns on her spindle and winds herself into a cocoon.
DEF, D0, D1 = 66, 16, 46
up_u = lambda s, r=.40, z=2.52: (s * r, -.16, z)
ch = dict(
    loc={0: (0, 0, 0), 7: (0, .02, -.05), 15: (0, .02, .06), 46: (0, .02, .06), 55: (0, 0, -.03), DEF: (0, 0, 0)},
    waist={0: (0, 0, 0), 8: (8, 0, -8), 16: (-3, 0, 0), 46: (-3, 0, 0), 55: (5, 0, 0), DEF: (0, 0, 0)},
    chest={0: (-4, 0, 3), 8: (4, 0, -12), 16: (-6, 0, 0), 46: (-6, 0, 0), 55: (2, 0, 0), DEF: (-4, 0, 3)},
    head={0: (-9, 6, 4), 8: (12, 0, 12), 16: (-6, 0, 0), 28: (-4, 5, 5), 46: (-6, 0, 0), 55: (8, 0, 0), DEF: (-9, 6, 4)},
    spin={0: 0, 7: -25, 20: 420, 46: 1080, 56: 1200, DEF: 1215}, reel={0: 0, 8: -40, 46: -1080, 58: -1240, DEF: -1260},
    spool={0: (0, 0, 0), 12: (0, .32, .10), 46: (0, .32, .10), 58: (0, 0, 0)}, slack={0: 1, 14: .3, 46: .3, 58: 1},
    lid={0: 1, 10: .3, 18: 1.1, 46: 1, DEF: 1},
    uL={0: H0['uL'][0], 7: (.46, -.30, 1.86), 16: up_u(1), 46: up_u(1), 56: (.66, -.30, 2.02), DEF: H0['uL'][0]},
    uR={0: H0['uR'][0], 7: (-.46, -.36, 1.80), 16: up_u(-1), 46: up_u(-1), 56: (-.66, -.36, 1.98), DEF: H0['uR'][0]},
    uL_n={0: H0['uL'][1], 16: (-.62, -.12, .78), 46: (-.62, -.12, .78), 56: H0['uL'][1]}, uR_n={0: H0['uR'][1], 16: (.62, -.20, .78), 46: (.62, -.20, .78), 56: H0['uR'][1]},
    lL={0: H0['lL'][0], 7: (.34, -.50, 1.34), 16: (.22, -.52, 1.62), 46: (.22, -.52, 1.62), 56: (.60, -.44, 1.40), DEF: H0['lL'][0]},
    lR={0: H0['lR'][0], 7: (-.30, -.54, 1.40), 16: (-.22, -.56, 1.54), 46: (-.22, -.56, 1.54), 56: (-.58, -.44, 1.44), DEF: H0['lR'][0]},
    lL_n={0: H0['lL'][1], 16: (-.70, -.25, .62), 46: (-.70, -.25, .62), 56: H0['lL'][1]}, lR_n={0: H0['lR'][1], 16: (.70, -.35, .58), 46: (.70, -.35, .58), 56: H0['lR'][1]})
baseD = lady(DEF, ch)


def defend(f):
    p = baseD(f)
    p.pop('_hands')
    for j, b in enumerate(storeys):
        a, z = 8 + 2 * j, 46 + 2 * (3 - j)
        k = pop(f, a, a + 6, z, z + 6, 1)
        w = 1 + .05 * math.sin((f - 14) * .55) * (16 < f < 46)
        p[b] = dict(scale=max(HIDDEN, k * w), rot=(0, 0, pchip(f, {8: -200, 20: 40, 46: 300, 60: 420})), loc=(0, 0, -1.0 * (1 - k) * (k > 0)))
    p['fx_whirl'] = dict(scale=pop(f, 9, 17, 46, 54, 1))
    return p


play('defend', DEF, defend, guard=(D0, D1))

# Summon: a cocoon turns on the ground and unwinds from the top; she rises out of it, the needles snap out, one eye lights up.
SUM = 62
baseS = lady(SUM, dict(
    loc={0: (0, 0, -.10), 16: (0, 0, -.10), 34: (0, 0, .08), 44: (0, 0, -.03), SUM: (0, 0, 0)},
    waist={0: (14, 0, 0), 14: (14, 0, 0), 32: (-9, 0, 0), 42: (4, 0, 0), SUM: (0, 0, 0)}, chest={0: (10, 0, 0), 14: (10, 0, 0), 32: (-13, 0, 0), 42: (0, 0, 0), SUM: (-4, 0, 3)},
    head={0: (22, 0, 0), 16: (22, 0, 0), 34: (-16, 0, 0), 44: (-2, 4, 8), SUM: (-9, 6, 4)},
    spin={0: -900, 22: -330, 40: -30, SUM: 0}, reel={0: 720, 30: 180, SUM: 0},
    spool={0: (0, .20, -.20), 20: (0, .20, -.20), 36: (0, .06, .14), SUM: (0, 0, 0)}, slack={0: .3, 24: .3, 36: 1.2, SUM: 1},
    lid={0: .08, 26: .08, 31: 1.3, 44: 1.1, SUM: 1},
    uL={0: (.20, -.34, 1.80), 18: (.20, -.34, 1.80), 32: (.58, -.10, 2.42), 42: off('uL', (.02, 0, -.05)), SUM: H0['uL'][0]},
    uR={0: (-.20, -.38, 1.74), 18: (-.20, -.38, 1.74), 32: (-.58, -.10, 2.42), 42: off('uR', (-.02, 0, -.05)), SUM: H0['uR'][0]},
    uL_n={0: (-.55, -.10, .82), 18: (-.55, -.10, .82), 32: (.30, -.10, .95), SUM: H0['uL'][1]}, uR_n={0: (.55, -.20, .82), 18: (.55, -.20, .82), 32: (-.30, -.10, .95), SUM: H0['uR'][1]},
    lL={0: (.18, -.48, 1.46), 18: (.18, -.48, 1.46), 33: (.74, -.20, 1.62), 43: off('lL', (.02, 0, -.04)), SUM: H0['lL'][0]},
    lR={0: (-.18, -.52, 1.38), 18: (-.18, -.52, 1.38), 33: (-.74, -.20, 1.62), 43: off('lR', (-.02, 0, -.04)), SUM: H0['lR'][0]},
    lL_n={0: (-.70, -.25, .62), 18: (-.70, -.25, .62), 33: (.95, -.20, .25), SUM: H0['lL'][1]}, lR_n={0: (.70, -.35, .58), 18: (.70, -.35, .58), 33: (-.95, -.20, .25), SUM: H0['lR'][1]}))


def summon(f):
    p = idle(0) if f == SUM else baseS(f)
    p.pop('_hands', None)
    if f == SUM:
        return p
    for j, b in enumerate(storeys):                                    # the ribbons fall from the top storey down
        z = 14 + 4 * (3 - j)
        k = 1.0 if f <= z else max(0.0, 1 - ((f - z) / 9) ** 1.5)
        p[b] = dict(scale=max(HIDDEN, k), rot=(0, 0, pchip(f, {0: 0, 14: 160, 40: 620})), loc=(0, 0, -1.0 * (1 - k) * (k > 0)))
    p['fx_whirl'] = dict(scale=pop(f, 0, 6, 22, 38, 1) if f > 0 else HIDDEN)
    return p


play('summon', SUM, summon)

if __name__ == '__main__':
    m.finish(ao=.42, ao_tint='#2f6a60', ao_dist=.30, card=dict(clip='idle', frame=0, yaw=28, pitch=6, zoom=1.2))
