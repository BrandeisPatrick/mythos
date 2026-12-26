"""Lanternmaw, Trench Warden: a floating deep-sea anglerfish in polished diver's armour.

The flesh (trunk, jaw, cheeks and the inside of the mouth) is one signed distance field, meshed once, so that the skin runs
unbroken over the hinge of the jaw. Everything that sits on it (armour, teeth, lights) is placed by ray casting on the same
field. Clips are tables of poses, sampled densely, with pendulums and drag simulated on top.
"""
import hashlib
import os
import sys
import tempfile
import time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

K, COUNT = .92, {}


class Fish(Monster):
    """Monster with one more kind of skinning, ('custom', names, matrix of vertices x names), and an overall size."""

    def _weights(s, g):
        if g.w[0] == 'custom':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)

    def add(s, g, *a, **k):
        out = super().add(g, *a, **k)
        if '--count' in sys.argv:
            name = sys._getframe(1).f_code.co_name
            COUNT[name] = COUNT.get(name, 0) + sum(len(q) - 2 for q in g.f) * (2 if k.get('mirror') else 1)
        return out

    def finish(s, **kw):
        """The script is written in handy units; the monster is K times that size."""
        for n, k in sorted(COUNT.items(), key=lambda q: -q[1]):
            print(f'{k:7d} {n}')
        for g in s.parts:
            g.v = g.v * K
        s.bones = {n: (h * K, t * K, p) for n, (h, t, p) in s.bones.items()}
        for pose in [s._stance] + [p for c in s.clips.values() for p in c['keys'].values()]:
            for k in pose.values():
                if 'loc' in k:
                    k['loc'] = tuple(K * q for q in k['loc'])
        super().finish(**kw)


m = Fish('lanternmaw', 'Lanternmaw, Trench Warden', deck='Fish', attribute='WATER', type='Fish', level=5, atk=2200,
         defense=1800, accent='#ffcf5a', range='ranged',
         lore='Divers once hung a lamp on the edge of the last trench, to warn the world away. '
              'Something came up, admired the lamp, tried on the armour, and has kept the watch ever since.')

NIGHT, VIOLET, WINE, ROSE = '#0d2a66', '#174a9e', '#1f63c4', '#4d9ae8'     # night, deep, ocean and pale blue
PALE, PALE_L = '#bfe0f2', '#eefaff'
LIP, GUM, MAW = '#2f7fdc', '#e8788a', '#4a1030'
COPPER = ('#1c5cb8', '#2f80e0', '#6fb6fa')     # the plates: light ocean enamel in brass hems
BRASS = ('#94591a', '#e8ac34', '#fff1b0')
GOLD, CORE, CYAN, CYAN_L = '#ffb52e', '#fff3c4', '#1fd6cf', '#d4fff6'
IVORY = '#fff4dc'
rgb_ = lambda c: rgb(c) if isinstance(c, str) else np.asarray(c, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
A = lambda *q: np.array(q, float)
_tint = Geo.tint
Geo.tint = lambda s, c, mask: _tint(s, c, np.full(len(s.v), float(mask)) if np.isscalar(mask) else mask)


def mix(a, b, t):
    """Like the kit's mix, but either colour may also be an array with one colour per vertex."""
    t = np.asarray(t, float)
    t = t[..., None] if t.ndim else t
    return rgb_(a) * (1 - t) + rgb_(b) * t


def ramp(t, *stops):
    """Colour along t through (place, colour) stops."""
    c = np.array([rgb(q[1]) for q in stops])
    return np.stack([np.interp(t, [q[0] for q in stops], c[:, i]) for i in range(3)], -1)


def polish(g, tone=BRASS, hi=1.0):
    """Metal: dark below, bright above, one smooth gradient."""
    z = g.normals()[:, 2]
    g.col[:, :3] = mix(mix(tone[0], tone[1], smoothstep(z, -.8, .15)), tone[2], smoothstep(z, .35, 1.0) * .65 * hi)
    return g.use('bone' if tone is COPPER else 'metal', 55).surface('smooth')   # copper shines like enamel: as metal it mirrors grey patches


# ---------------------------------------------------------------- the flesh as a distance field
def ell(p, c, r):
    q = p - np.asarray(c, float)
    k0 = np.linalg.norm(q / r, axis=1)
    return k0 * (k0 - 1) / (np.linalg.norm(q / np.square(r), axis=1) + 1e-9)


def pipe(p, pts, rad):
    """Distance to a polyline with a radius at every point."""
    pts = np.asarray(pts, float)
    rad = np.full(len(pts), rad) if np.isscalar(rad) else np.asarray(rad, float)
    best = np.full(len(p), 9.0)
    for a, b, ra, rb in zip(pts, pts[1:], rad, rad[1:]):
        ab = b - a
        t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t))
    return best


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


smax = lambda a, b, k: -smin(-a, -b, k)


def poly2(q, pg):
    """Signed distance to a closed 2D polygon."""
    d, inside = np.full(len(q), 9.0), np.zeros(len(q), bool)
    for a, b in zip(pg, np.roll(pg, -1, 0)):
        ab, aq = b - a, q - a
        t = np.clip((aq @ ab) / (ab @ ab), 0, 1)
        d = np.minimum(d, np.linalg.norm(aq - t[:, None] * ab, axis=1))
        c = (a[1] > q[:, 1]) != (b[1] > q[:, 1])
        inside ^= c & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / ((b[1] - a[1]) or 1e-9) + a[0])
    return np.where(inside, -d, d)


# Lips, left half, from the middle of the front to the corner of the mouth. The mouth is modelled open.
LU = spline([(0, -1.18, 2.17), (.32, -1.14, 2.15), (.62, -.99, 2.05), (.82, -.73, 1.84), (.90, -.46, 1.58), (.87, -.28, 1.38)], 5)
LD = spline([(0, -1.72, 1.52), (.36, -1.66, 1.46), (.70, -1.43, 1.32), (.92, -1.05, 1.20), (.99, -.66, 1.18), (.94, -.40, 1.26), (.87, -.28, 1.38)], 5)
HINGE = A(0, -.16, 1.36)
EYE = A(.50, -1.02, 2.45)
EYE_N = unit((.56, -.78, .30))
GILL = [np.array([(.24 + .16 * i + .10 * math.sin(math.pi * t), 1.96 - .03 * i - (.66 - .10 * i) * t) for t in np.linspace(0, 1, 9)]) for i in range(3)]
_open = np.vstack([LU[:, 1:], LD[-2::-1, 1:]])


def solid(P):
    trunk = ell(P, (0, .02, 1.68), (.86, 1.02, .97))
    hump = ell(P, (0, .17, 2.20), (.60, .80, .70))
    face = ell(P, (0, -.48, 1.90), (.93, .70, .50))
    fore = ell(P, (0, -.55, 2.38), (.70, .64, .40))
    tail = pipe(P * (1.45, 1, 1), spline([(0, .45, 1.72, .62), (0, .92, 1.76, .40), (0, 1.26, 1.84, .22), (0, 1.48, 1.88, .15)], 5)[:, :3],
                spline([(.62,), (.40,), (.22,), (.15,)], 5)[:, 0])
    cheek = ell(P, (.66, -.16, 1.48), (.38, .46, .50))
    d = smin(smin(smin(trunk, hump, .30), face, .20), fore, .20)
    d = smin(smin(d, tail, .28), cheek, .18)
    bowl = smax(ell(P, (0, -.90, 1.08), (.99, .88, .45)), P[:, 2] - 1.24 + .30 * (P[:, 1] + .9), .05)
    chin = ell(P, (0, -1.43, 1.12), (.52, .35, .40))
    return smin(d, smin(bowl, chin, .22), .20)


def cut(P):
    c = smin(ell(P, (0, -.74, 1.70), (.76, .72, .40)), ell(P, (0, -.95, 1.28), (.85, .63, .34)), .12)
    c = smin(c, pipe(P, [(0, -.5, 1.55), (0, -.1, 1.52), (0, .30, 1.50)], [.52, .36, .20]), .14)
    return np.minimum(c, poly2(P[:, 1:], _open))


def F(p, fine=True):
    """The flesh. fine=False leaves out sockets, folds and gills, to lay armour on."""
    P = np.array(p, float)
    P[:, 0] = np.abs(P[:, 0])
    base = solid(P)
    lips = np.minimum(pipe(P, LU, .082), pipe(P, LD, np.linspace(.108, .088, len(LD))))
    lips = np.minimum(lips, pipe(P, LU * (.985, 1, 1) + (0, .075, .115), .105))      # upper jaw bone behind the lip
    d = smin(smax(base, -cut(P), .05), lips, .07)
    if not fine:
        return d
    x, y, z = P.T
    # One soft fold runs under the lower lip
    d = smin(d, pipe(P, LD[:-4] * (1.02, .97, 1) + (0, .02, -.20), .050), .09)
    # Eyes: a round socket in a smooth cheek
    e = P - EYE
    d = smax(d, -(np.linalg.norm(e - EYE_N * .06, axis=1) - .175), .04)
    # Gills: three slits with smooth raised rims
    for g in GILL:
        t = pipe(np.column_stack([np.zeros(len(P)), y, z]), np.column_stack([np.zeros(9), g]), .036 * np.sin(np.linspace(.85, 2.29, 9)))
        t = np.where(x > .3, t, 1)
        d = smin(d, np.maximum(np.abs(t - .044) - .022, np.abs(d) - .012), .08)
        d = smax(d, -np.maximum(t, -base - .035), .05)
    # Even pleats under the throat
    under = smoothstep(-z, -1.20, -.98) * smoothstep(-y, -.30, .15) * smoothstep(-x, -.72, -.60)
    return d + under * .026 * (.7 - np.abs(np.sin(np.pi * x / .15)) ** .7)


def nets(f, lo, hi, h):
    """Naive surface nets: the zero level of f as quads."""
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
    n = [len(a) for a in ax]
    cx = [np.linspace(a[0], a[-1], len(a) // 3 + 1) for a in ax]
    V = f(np.stack(np.meshgrid(*cx, indexing='ij'), -1).reshape(-1, 3), False).reshape([len(c) for c in cx])
    for i in range(3):                               # coarse first; the real thing only near the skin
        V = np.apply_along_axis(lambda q: np.interp(ax[i], cx[i], q), i, V)
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    k = np.abs(V) < .13
    V[k] = f(G[k])
    I = V < 0
    sl = lambda a, d: a[d[0]:n[0] - 1 + d[0], d[1]:n[1] - 1 + d[1], d[2]:n[2] - 1 + d[2]]
    C = [(i, j, q) for i in (0, 1) for j in (0, 1) for q in (0, 1)]
    pos, cnt = np.zeros([q - 1 for q in n] + [3]), np.zeros([q - 1 for q in n])
    for a in C:
        for ax_ in range(3):
            if a[ax_]:
                continue
            b = tuple(1 if t == ax_ else a[t] for t in range(3))
            va, vb = sl(V, a), sl(V, b)
            x = sl(I, a) != sl(I, b)
            t = np.where(x, va / np.where(x, va - vb, 1), 0)
            pos += (np.array(a, float) + t[..., None] * (np.array(b) - np.array(a))) * x[..., None]
            cnt += x
    act = cnt > 0
    idx = np.full(act.shape, -1)
    idx[act] = np.arange(act.sum())
    v = (np.argwhere(act) + pos[act] / cnt[act][:, None]) * h + np.asarray(lo, float)
    fs = []
    for ax_ in range(3):
        u, w = [(1, 2), (2, 0), (0, 1)][ax_]
        s0 = [slice(1, n[t] - 1) for t in range(3)]
        s0[ax_] = slice(0, n[ax_] - 1)
        s1 = list(s0)
        s1[ax_] = slice(1, n[ax_])
        a, b = I[tuple(s0)], I[tuple(s1)]
        off = np.array([1, 1, 1])
        off[ax_] = 0
        for want, flip in ((a & ~b, False), (~a & b, True)):
            c = np.argwhere(want) + off
            g = []
            for du, dw in ((1, 1), (0, 1), (0, 0), (1, 0)):
                q = c.copy()
                q[:, u] -= du
                q[:, w] -= dw
                g.append(idx[q[:, 0], q[:, 1], q[:, 2]])
            g = np.stack(g, 1)
            fs.append(g[:, ::-1] if flip else g)
    return v, np.vstack(fs)


def meshed(f, h):
    """The zero level of f, relaxed and pulled back onto the true surface so that no steps of the grid remain."""
    v, q = nets(f, (-1.22, -2.00, .48), (1.22, 1.72, 3.02), h)
    e = np.vstack([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]])
    for _ in range(3):
        s, n = np.zeros_like(v), np.zeros(len(v))
        for a, b in ((0, 1), (1, 0)):
            np.add.at(s, e[:, a], v[e[:, b]])
            np.add.at(n, e[:, a], 1)
        v = v * .5 + s / n[:, None] * .5
        g = np.stack([f(v + .004 * k) - f(v - .004 * k) for k in np.eye(3)], 1) / .008
        v = v - np.clip(f(v), -.02, .02)[:, None] * g / np.maximum((g * g).sum(1), .3)[:, None]
    return v, q


class Shell:
    """A mesh of the field to cast rays on, much faster than walking through the field itself."""

    def __init__(s, v, f):
        s.v, s.f = v, f
        s.n = Geo(v, f).normals()
        s.t = BVHTree.FromPolygons([tuple(q) for q in v], [tuple(int(i) for i in q) for q in f])

    def _n(s, p, i):
        k = list(s.f[i])
        w = 1 / (np.linalg.norm(s.v[k] - p, axis=1) + 1e-4)
        return unit((s.n[k] * w[:, None]).sum(0))

    def cast(s, o, d):
        """Points and normals where rays from o along d meet the skin (or the nearest skin, for rays that miss)."""
        o, d = np.broadcast_arrays(np.atleast_2d(np.asarray(o, float)), np.atleast_2d(unit(d)))
        P, N = [], []
        for a, b in zip(o, d):
            h = s.t.ray_cast(Vector(a), Vector(b))
            if h[0] is None:
                h = s.t.find_nearest(Vector(a + b * .5))
            P.append(h[0])
            N.append(s._n(np.array(h[0]), h[2]))
        return np.array(P), np.array(N)


_t = time.time()
_src = open(os.path.abspath(__file__)).read()                     # meshing the field is slow: keep it while the field is unchanged
_npz = os.path.join(tempfile.gettempdir(), 'lanternmaw_%s.npz' % hashlib.md5(_src[_src.index('def ell'):_src.index('class Shell')].encode()).hexdigest()[:12])
if not os.path.exists(_npz):
    np.savez(_npz, *meshed(F, .027), *meshed(lambda p, *_: F(p, False), .045))
with np.load(_npz) as _z:
    SKIN_V, SKIN_F, *_s = [_z[k] for k in _z.files]
ROUGH = Shell(SKIN_V, SKIN_F)      # the flesh as it is
SLICK = Shell(*_s)                 # without sockets and folds, to lay armour on
print(f'field {time.time() - _t:.1f} s, {len(SKIN_F)} quads')


def cast(o, d, fine=True):
    return (ROUGH if fine else SLICK).cast(o, d)


# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, .10, 1.65), (0, .10, 2.0), 'root')
m.bone('skull', (0, .15, 1.65), (0, -.9, 2.1), 'body')
m.bone('jaw', HINGE, (0, -1.5, 1.15), 'body')
m.bone('puff', (0, .12, 1.55), (0, .12, 1.95), 'body')
TJ = [(0, .68, 1.74), (0, .92, 1.76), (0, 1.14, 1.80), (0, 1.36, 1.86), (0, 1.60, 1.90)]
m.chain('tail', TJ, 'body')
LURE = [(0, -.74, 2.76), (0, -.84, 3.08), (0, -1.08, 3.35), (0, -1.42, 3.49), (0, -1.78, 3.46), (0, -2.06, 3.29), (0, -2.19, 3.06)]
HANG = A(0, -2.19, 3.04)
LURES = m.chain('lure', LURE, 'skull')
m.bone('lantern', HANG, HANG - (0, 0, .5), LURES[-1])
m.bone('flame', HANG - (0, 0, .52), HANG - (0, 0, .30), 'lantern')
TONGUE = m.chain('tongue', [(0, -.42, 1.16), (0, -.82, 1.17), (0, -1.22, 1.24), (0, -1.50, 1.36)], 'jaw')
m.bone('lid.L', EYE, EYE + (.12, .08, 0), 'skull')
# Fins
PEC = [A(.80, .30, 1.06), A(1.14, .20, .92), A(1.40, -.04, 1.02)]
m.chain('pec', PEC, 'body', '.L')
FING = [A(.02, -.70, .46), A(.42, -.72, .46), A(.82, -.42, .34), A(1.00, .04, .14), A(.88, .48, -.08), A(.46, .70, -.28)]
for i, q in enumerate(FING):
    m.chain(f'ray{i + 1}_', [PEC[2], PEC[2] + q * .45, PEC[2] + q], 'pec2.L', '.L')
PELV = [(.42, .42, .84), (.62, .66, .64), (.74, .98, .56)]
m.chain('pelvic', PELV, 'body', '.L')
for i, (a, b) in enumerate((((0, .10, 2.86), (0, .16, 3.44)), ((0, .36, 2.82), (0, .58, 3.36)), ((0, .62, 2.64), (0, .98, 3.06)), ((0, .86, 2.36), (0, 1.22, 2.66)))):
    m.bone(f'dors{i + 1}', a, b, 'body')
m.bone('soft', (0, 1.06, 2.02), (0, 1.32, 2.36), 'tail2')
m.bone('anal', (0, 1.02, 1.46), (0, 1.30, 1.14), 'tail2')
TT, ROLL = A(0, 1.56, 1.89), (math.sin(math.radians(40)), math.cos(math.radians(40)))      # the tail fan is rolled, to show its fork from above
m.chain('tfA', [TT, TT + (.38 * ROLL[0], .34, .38 * ROLL[1]), TT + (.95 * ROLL[0], .70, .95 * ROLL[1])], 'tail4')
m.chain('tfB', [TT, TT - (.36 * ROLL[0], -.34, .36 * ROLL[1]), TT - (.90 * ROLL[0], -.64, .90 * ROLL[1])], 'tail4')
# Armour that moves by itself
m.bone('plate1.L', (.66, .12, 2.34), (.66, .12, 2.6), 'body')
m.bone('plate2.L', (.72, .70, 2.05), (.72, .70, 2.3), 'body')
HOSE = [A(.90, -.20, 2.30), A(1.16, -.14, 2.24), A(1.24, .14, 2.06), A(1.12, .42, 1.92), A(.86, .56, 1.90)]
m.bone('hose.L', HOSE[2], HOSE[2] + (0, .2, 0), 'body')
m.bone('needle', (0, 0, 2.7), (0, 0, 2.8), 'skull')            # moved to the gauge below
# Pilot fish swim on their own
ORBIT = lambda q: A(1.95 * math.sin(2 * math.pi * q), -.35 - 2.25 * math.cos(2 * math.pi * q), 2.40 - .64 * math.cos(2 * math.pi * q))
PILOT0 = [.055, .055 + 1 / 3, .055 + 2 / 3]


def heading(q):
    """Which way a pilot fish looks at the point q of the orbit."""
    t = unit(ORBIT(q + .004) - ORBIT(q - .004))
    return Matrix.Rotation(math.atan2(t[0], -t[1]), 3, 'Z') @ Matrix.Rotation(-math.asin(t[2]), 3, 'X')


for i, q in enumerate(PILOT0):
    d = np.array(heading(q) @ Vector((0, 1, 0)))
    m.bone(f'pilot{i + 1}', ORBIT(q), ORBIT(q) + d * .10, 'root')
    m.bone(f'ptail{i + 1}', ORBIT(q) + d * .10, ORBIT(q) + d * .30, f'pilot{i + 1}')
# Effects. The rival stands 7.4 m away; the bite closes 6.3 m in front of the origin.
FXB = {}


def fxb(name, at, d=(0, 0, .3), parent='root'):
    FXB[name] = np.asarray(at, float)
    m.bone('fx_' + name, FXB[name], FXB[name] + d, parent)


MOUTH, JAWS, PREY = A(0, -1.45, 1.75), A(0, -5.35, 1.45), A(0, -6.85, 1.45)
DOME, GAUGE = A(0, .05, 1.45), A(0, -2.10, 2.75)
for q in ('flare', 'halo'):
    fxb(q, HANG - (0, 0, .50), parent='lantern')
fxb('mouth', (0, -.35, 1.55), parent='body')
for q in ('in1', 'in2', 'in3', 'sip', 'exh1', 'exh2'):
    fxb(q, MOUTH)
for q in ('jawU', 'jawL'):
    fxb(q, JAWS)
for q in ('ring2', 'ring3', 'burst', 'bub1', 'bub2'):
    fxb(q, PREY)
fxb('trail', MOUTH, (0, -.3, 0))
fxb('ring1', (0, PREY[1], .10))
for q in ('dome', 'foam', 'dial2', 'up1', 'up2', 'pop'):
    fxb(q, DOME)
fxb('dial1', (0, .05, .14))
fxb('gauge', GAUGE)
fxb('needle', GAUGE, parent='fx_gauge')
for q in ('hit1', 'hit2'):
    fxb(q, (0, -2.45, 1.8))
m.mirror_bones()
SKIN = ['body', 'skull', 'jaw', 'puff', 'tail1', 'tail2', 'tail3', 'tail4']


def skin_w(p):
    """Weights of the flesh at the points p, for the bones in SKIN."""
    x, y, z = np.asarray(p, float).reshape(-1, 3).T
    a = np.degrees(np.arctan2(HINGE[2] - z, HINGE[1] - y))       # 0 straight ahead of the hinge, 90 below it
    r = np.hypot(HINGE[2] - z, HINGE[1] - y)
    hi = 10 - 18 * smoothstep(r, .25, .9)
    jaw = smoothstep((a + 28) / (hi + 28)) * (1 - smoothstep(a, 50, 150))
    sk = (1 - jaw) * smoothstep(-y, -.40, .20) * smoothstep(z, 1.05, 1.5)
    k = np.interp(y, [q[1] for q in TJ], range(5)) - .5
    t = np.stack([np.clip(1 - np.abs(k - i), 0, 1) for i in range(4)], 1)
    ty = smoothstep(y, .52, .90)[:, None]
    t = t / (t.sum(1, keepdims=True) + 1e-9) * ty
    rest = np.clip(1 - jaw - sk, 0, 1) * (1 - ty[:, 0])
    pf = rest * .5 * smoothstep(-y, -.95, -.5)
    w = np.column_stack([rest - pf, sk, jaw, pf, t])
    return w / w.sum(1, keepdims=True)


def ride(g, q=None):
    """Skin a part like the flesh: at the point q for all of it (it moves without bending), or at every vertex."""
    w = skin_w(g.v if q is None else np.tile(q, (len(g.v), 1)))
    use = np.nonzero(w.max(0) > .01)[0]
    w = w[:, use]
    g.w = ('custom', [SKIN[i] for i in use], w / w.sum(1, keepdims=True))
    return g


def merge(items, mat=None, sharp=None):
    """Many small parts -> one, keeping custom weights."""
    items = list(items)
    n, v, f, c, p0 = 0, [], [], [], []
    for g in items:
        v.append(g.v)
        f += [tuple(i + n for i in q) for q in g.f]
        c.append(g.col)
        p0.append(g._p0() + (0, 0, .37 * len(p0)))
        n += len(g.v)
    o = Geo(np.vstack(v), f, np.vstack(c), mat or items[0].mat, items[0].sharp if sharp is None else sharp)
    o.p0, o.surf = np.vstack(p0), items[0].surf
    if all(g.w and g.w[0] in ('custom', 'rigid') for g in items):
        names = sorted({b for g in items for b in g.w[1]})
        w = [np.zeros((len(g.v), len(names))) for g in items]
        for g, a in zip(items, w):
            for i, b in enumerate(g.w[1]):
                a[:, names.index(b)] = 1 if g.w[0] == 'rigid' else g.w[2][:, i]
        o.w = ('custom', names, np.vstack(w))
    return o


# ---------------------------------------------------------------- flesh
def on_side(y, z, sd=1, fine=True):
    """The point of the flank seen from the side at (y, z), and its normal."""
    q, n = cast((2.0, y, z), (-1, 0, 0), fine)
    return q[0] * (sd, 1, 1), n[0] * (sd, 1, 1)


def flesh():
    g = Geo(SKIN_V, SKIN_F, sharp=180)
    g.decimate(17500)
    # Even out the triangles and pull them back onto the true surface: no slivers, no nicks
    e = np.array(sorted({(min(p, q), max(p, q)) for f in g.f for p, q in zip(f, (*f[1:], f[0]))}))
    for _ in range(4):
        s, k = np.zeros_like(g.v), np.zeros(len(g.v))
        for p, q in ((e[:, 0], e[:, 1]), (e[:, 1], e[:, 0])):
            np.add.at(s, p, g.v[q])
            np.add.at(k, p, 1)
        g.v = g.v * .6 + s / np.maximum(k, 1)[:, None] * .4
        d = np.stack([F(g.v + .006 * q) - F(g.v - .006 * q) for q in np.eye(3)], 1) / .012
        g.v = g.v - np.clip(F(g.v), -.015, .015)[:, None] * d / np.maximum((d * d).sum(1), .5)[:, None]
    v, n = g.v, g.normals()
    P = v * (1, 1, 1)
    P[:, 0] = np.abs(P[:, 0])
    x, y, z = P.T
    h = z + .22 * n[:, 2]
    g.col[:, :3] = ramp(h, (1.15, '#2a74d2'), (1.6, WINE), (2.05, '#1a56b2'), (2.45, VIOLET), (2.95, NIGHT))
    # The pale belly has a clear edge that rises towards the tail
    edge = 1.16 + .30 * smoothstep(y, .3, 1.5) - .10 * smoothstep(-y, .6, 1.5)
    belly = smoothstep(edge - z, -.05, .05)
    g.tint(ramp(z, (.6, PALE_L), (1.15, PALE)) if 0 else PALE, belly).tint(PALE_L, belly * smoothstep(-n[:, 2], .3, .95))
    lips = np.minimum(pipe(P, LU, .082), pipe(P, LD, np.linspace(.108, .088, len(LD))))
    lip = smoothstep(-lips, -.055, -.005)
    g.tint(LIP, lip).tint('#86c4ff', lip * smoothstep(n[:, 2], .3, .9) * .55)
    c = cut(P)
    inside = smoothstep(-c, -.05, -.01) * smoothstep(lips, .0, .05)
    g.tint(GUM, inside).tint(MAW, inside * smoothstep(y, -1.05, -.45))
    e = np.linalg.norm(P - EYE - EYE_N * .05, axis=1)
    g.tint(NIGHT, 1 - smoothstep(e, .20, .27)).tint('#081838', 1 - smoothstep(e, .165, .185))
    m.add(ride(g.use('skin').surface('smooth')))


flesh()

# ---------------------------------------------------------------- mouth
def lip_at(C, t, sd=1):
    k = np.clip(t, 0, 1) * (len(C) - 1)
    return np.array([np.interp(k, range(len(C)), C[:, i]) for i in range(3)]) * (sd, 1, 1)


def tooth(o, d, l, r, bend, sides=9, res=2):
    """A clean curved fang with a rounded collar of gum. bend: where the middle is pushed to."""
    d, bend = unit(d), np.asarray(bend, float)
    p = [o - d * .06, o + d * l * .30 + bend * l * .7, o + d * l * .68 + bend * l * .75, o + d * l]
    g = tube(p, [r * 1.12, r, r * .62, 0], sides=sides, res=res, cap='none', sharp=180)
    h = (g.v - o) @ d / l
    g.col[:, :3] = ramp(h, (0, '#e8a868'), (.16, '#ffe3b0'), (.45, IVORY), (.80, '#f2fff8'), (1, '#c8fff2')) * 1.25   # the crowded mouth is shaded below
    a = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    c = forge._stitch([np.stack([np.cos(a) * k * r, np.sin(a) * k * r, np.full(10, z * r / .04)], 1) for k, z in ((2.0, -.02), (1.62, .026), (1.1, .040))] + [np.array([[0, 0, .034 * r / .04]])], False, 180).aim(o, d)
    c.paint(GUM).tint('#ffb4b4', smoothstep((c.v - o) @ d, .0, .030 * r / .04) * .8)
    return ride(g.use('bone').surface('smooth'), o), ride(c.use('skin').surface('smooth'), o)


def mouth():
    fangs, gums = [], []

    def put(*q, **kw):
        a, b = tooth(*q, **kw)
        fangs.append(a), gums.append(b)
    for i, t in enumerate(np.linspace(.065, .84, 7)):               # upper row: even, shrinking towards the corner
        l = .44 * (1 - .62 * t ** 1.2)
        put(lip_at(LU, t) * (.965, .985, 1) + (0, .02, -.052), (.05, -.04, -1), l, .026 + .058 * l, (.05, -.10, 0))
    for i, t in enumerate(np.linspace(.055, .86, 8)):               # lower row: the great curved fangs
        l = .60 * (1 - .66 * t ** 1.1)
        put(lip_at(LD, t) * (.98, .985, 1) + (0, .02, .078), (.14 * t + .02, .02, 1), l, .026 + .058 * l, (.06 * t + .02, -.13, 0))
    for t in np.linspace(.10, .78, 6):                              # second rows
        put(lip_at(LU, t) * (.84, .88, 1) + (0, .03, -.02), (-.15, .22, -1), .22 * (1 - .45 * t), .028, (.02, -.06, 0), sides=8, res=2)
        put(lip_at(LD, t) * (.83, .91, 1) + (0, .02, .01), (-.18, .25, 1), .23 * (1 - .45 * t), .028, (.02, -.06, 0), sides=8, res=2)
    m.add(merge(fangs), mirror=True)
    m.add(merge(gums), mirror=True)
    # The gums the rows stand in
    for C, k in ((LU, (.90, .93, 1)), (LD, (.89, .94, 1))):
        pts = np.array([lip_at(C, t) * k + (0, .02, 0) for t in np.linspace(0, .90, 7)])
        pts = np.vstack([(pts * (-1, 1, 1))[:0:-1], pts])
        m.add(ride(tube(pts, .064, sides=8, res=2, sharp=180).paint(GUM).use('skin').surface('smooth')))
    # Tongue, with one groove; it catches the glow of the throat
    T = [(0, -.28, 1.12), (0, -.50, 1.13), (0, -.82, 1.13), (0, -1.12, 1.17), (0, -1.34, 1.27), (0, -1.47, 1.40), (0, -1.52, 1.50)]
    a = np.linspace(0, 2 * np.pi, 22, endpoint=False)
    sec = np.stack([np.cos(a), np.sin(a) * .9 - .34 * np.exp(-(np.cos(a) / .20) ** 2) * (np.sin(a) > 0)], 1)
    g = tube(T, [(.30, .10), (.36, .115), (.36, .11), (.30, .095), (.22, .075), (.13, .055), (.03, .02)], section=sec, res=3, sharp=180)
    g.col[:, :3] = ramp(-g.v[:, 1], (.30, GOLD), (.62, '#ff8a3a'), (1.0, '#f0607a'), (1.45, '#ff9fa8'))
    m.add(g.use('skin').surface('smooth'), bones=TONGUE, power=4)
    # Gullet: smooth pleated rings that glow brighter the deeper they lie
    k = 50
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    pl = 1 + .035 * np.cos(10 * a)
    prof = [(-.30, .47), (-.20, .42), (-.10, .36), (.0, .29), (.10, .21), (.20, .12), (.26, .0)]
    g = forge._stitch([np.stack([np.cos(a) * r * pl, np.full(k, y), 1.52 + np.sin(a) * r * pl], 1) for y, r in prof], False, 180)
    if g.normals()[k // 4][2] > 0:
        g.f = [q[::-1] for q in g.f]
    c = ramp(g.v[:, 1], (-.30, MAW), (-.16, '#c2331e'), (.0, '#ff7a1e'), (.14, GOLD), (.28, CORE))
    g.col[:, :3] = c * (1 - .22 * np.repeat([1, 1, 1, 1, .8, .4, 0], k) * (.5 - .5 * np.tile(np.cos(10 * a), 7)))[:, None]
    m.add(ride(g.use('glow:' + GOLD)))


mouth()


# ---------------------------------------------------------------- eyes
def euler(axis, deg):
    """A turn about any axis as the kit's X, Y, Z degrees."""
    e = Quaternion(Vector(unit(axis)), math.radians(deg)).to_euler('XYZ')
    return tuple(math.degrees(q) for q in e)


LID_AX = unit(np.cross((0, 0, 1), EYE_N))
LID_UP = unit(np.cross(EYE_N, LID_AX))


def cap(r, ang, seg=26, rings=8, start=0.0):
    """Part of a sphere round +Z, from angle start to ang (degrees)."""
    t = np.radians(np.linspace(start, ang, rings + 1))
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    rs = [np.array([[0, 0, r]]) if q < 1e-6 else np.stack([np.cos(a) * r * math.sin(q), np.sin(a) * r * math.sin(q), np.full(seg, r * math.cos(q))], 1) for q in t]
    g = forge._stitch(rs, False, 180)
    if g.normals()[len(g.v) // 2] @ g.v[len(g.v) // 2] < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def eyes():
    c, look = EYE + EYE_N * .015, unit(EYE_N + A(-.10, -.06, -.02))
    put = lambda g, bone='skull': m.add(g, bone, mirror=True)
    g = cap(.150, 100, 24, 7)
    a = np.degrees(np.arccos(np.clip(unit(g.v)[:, 2], -1, 1)))
    g.col[:, :3] = ramp(a, (0, '#eafff8'), (48, '#c4fbef'), (62, '#3fb4bc'), (85, '#123a5c'))
    put(g.aim(c, look).use('gem').surface('smooth'))
    # The iris burns gold round a clear black pupil, with a highlight on the glass
    g = cap(.1535, 38, 22, 4, 14)
    a = np.degrees(np.arccos(np.clip(unit(g.v)[:, 2], -1, 1)))
    g.col[:, :3] = ramp(a, (14, '#ff8a1e'), (20, GOLD), (31, '#fff0a8'), (38, '#ffffff'))
    put(g.aim(c, look).use('glow:#ffe27a'))
    put(cap(.156, 16, 20, 3).paint('#120a1c').aim(c, look).use('glow:#120a1c'))
    put(cap(.158, 8, 14, 2).paint('#ffffff').aim(c, look + LID_UP * .34 - A(.16, 0, 0)).use('glow:#ffffff'))
    # Lids: the upper one hangs low towards the nose, which gives the glare
    for ang, tilt, bone in ((72, LID_UP * .97 - EYE_N * .06 - A(.50, .24, 0), 'lid.L'), (50, -LID_UP * .95 - EYE_N * .30, 'skull')):
        g = cap(.172, ang, 26, 7)
        e = cap(.156, ang, 26, 2, ang - 8)                          # its inside, seen at the edge
        e.f = [q[::-1] for q in e.f]
        rim = ring(.1665 * math.sin(math.radians(ang)), .016, 26, 6).move(0, 0, .1665 * math.cos(math.radians(ang))).paint(ROSE)
        g.grad(ROSE if bone == 'skull' else WINE, VIOLET if bone != 'skull' else WINE, 'z')
        for q in (g, e.paint(WINE), rim):
            m.add(q.aim(EYE + EYE_N * .005, tilt).use('skin').surface('smooth'), bone, mirror=True)


eyes()


# ---------------------------------------------------------------- the lure: a smooth stalk with brass rings and one fine lantern
def lure():
    J = np.array(LURE)
    P = spline(LURE, 6)
    u = np.linspace(0, 1, len(P))
    r = np.interp(u, [0, .08, .35, .7, 1], [.150, .108, .078, .056, .040])
    g = tube(P, r, sides=14, res=1, sharp=180)
    k = np.argmin(np.linalg.norm(g.v[:, None] - P[None], axis=2), 1) / (len(P) - 1)
    g.col[:, :3] = ramp(k, (0, VIOLET), (.35, WINE), (1, ROSE))
    g.tint(NIGHT, smoothstep(g.normals() @ A(0, .5, .7), .2, .9) * .45)
    m.add(g.use('skin').surface('smooth'), bones=['skull', *LURES], power=6)
    for i in range(1, 7):                                           # rings at the joints, evenly smaller
        t = unit(J[min(i + 1, 6)] - J[i - 1])
        q = np.interp(i / 6, [0, .35, .7, 1], [.125, .084, .061, .046])
        m.add(polish(lathe([(q * .9, -.055), (q * 1.10, -.050), (q * 1.20, -.030), (q * 1.05, -.010), (q * 1.05, .010), (q * 1.20, .030), (q * 1.10, .050), (q * .9, .055)], 18).aim(J[i], t)), LURES[min(i, 5)])
    for i in range(6):                                              # a light on the back of every joint
        t = (i + .5) / 6
        q = np.array([np.interp(t, u, P[:, j]) for j in range(3)])
        d = unit(np.array([np.interp(t + .02, u, P[:, j]) for j in range(3)]) - q)
        nb = np.cross((1, 0, 0), d)
        nb = nb if nb @ A(0, .3, 1) > 0 else -nb
        s_ = .040 - .003 * i
        light(q + nb * (np.interp(t, u, r) - .006), nb, s_, LURES[i])
    # Its foot: a turned brass collar
    d = unit(J[1] - J[0])
    m.add(polish(lathe([(.29, -.12), (.285, -.045), (.25, -.012), (.205, .010), (.185, .045), (.20, .075), (.18, .100), (.13, .104)], 30).aim(J[0], d)), 'skull')


def light(p, n, r, bone=None, mirror=False):
    """One light spot: a clear dome in a polished cup."""
    a = np.linspace(0, 2 * np.pi, 11, endpoint=False)
    rs = lambda prof, k=11: forge._stitch([np.array([[0, 0, z * r]]) if q == 0 else np.stack([np.cos(a) * q * r, np.sin(a) * q * r, np.full(11, z * r)], 1) for q, z in prof], False, 180)
    c = polish(rs(((1.55, -.35), (1.46, .20), (1.22, .34), (1.0, .10))).aim(p, n))
    b = rs(((1.02, .05), (.86, .48), (.48, .76), (0, .86))).aim(p, n)
    b.col[:, :3] = mix('#10b4c0', '#e8fffb', smoothstep((b.v - p) @ n, r * .55, r * .86))
    b.use('glow:' + CYAN)
    for g in (c, b):
        m.add(g, bone, mirror=mirror) if bone else m.add(ride(g, p), mirror=mirror)


def lantern():
    L = lambda g, bn='lantern': m.add(g.move(*HANG), bn)
    S = 24
    L(polish(ring(.055, .016, 20, 10).rot(90, 0, 90)))
    # Roof: a small turned cupola over a shallow bell, so that the light shows from above as well
    L(polish(lathe([(0, -.070), (.030, -.074), (.044, -.098), (.034, -.122), (.060, -.140), (.074, -.160), (.052, -.180), (.052, -.200), (.080, -.216), (.130, -.236), (.158, -.250), (.166, -.268), (.152, -.284), (0, -.280)], S)))
    b = [(.150, 0, -.262), (.200, 0, -.195), (.145, 0, -.085), (.050, 0, -.036), (0, 0, -.030)]
    L(polish(tube(b + [(-x, y, z) for x, y, z in b[-2::-1]], .014, sides=7, res=3)))
    for i in range(8):
        c, s_ = math.cos(math.radians(i * 45 + 22.5)), math.sin(math.radians(i * 45 + 22.5))
        L(polish(tube([(c * q, s_ * q, z) for q, z in ((.140, -.268), (.226, -.340), (.272, -.460), (.256, -.580), (.190, -.680))], .0155, sides=7, res=2), hi=1.2))
    for z, r in ((-.352, .238), (-.590, .252)):
        L(polish(ring(r, .017, 32, 7).move(0, 0, z), hi=1.2))
    L(polish(lathe([(0, -.660), (.170, -.662), (.214, -.672), (.222, -.690), (.206, -.708), (.180, -.716), (.150, -.750), (.085, -.780), (.040, -.796), (.030, -.812), (.046, -.834), (.040, -.862), (0, -.885)], S)))
    # The light organ: a smooth twisted flame
    g = lathe([(0, -.285), (.020, -.312), (.050, -.352), (.105, -.420), (.158, -.500), (.160, -.570), (.105, -.632), (0, -.656)], 28, res=2, sharp=180)
    z = g.v[:, 2]
    g.col[:, :3] = ramp(z, (-.655, '#ff7a14'), (-.59, '#ffa01e'), (-.52, '#ffe08a'), (-.45, '#fffbe8'), (-.37, '#ffe08a'), (-.29, '#ff9a1e'))
    L(g.use('glow:' + GOLD), 'flame')


lure()
lantern()


# ---------------------------------------------------------------- polished diver's armour
class Drape:
    """Lays outlines given on a tangent plane down on the smooth flesh."""

    def __init__(s, c, n, up=(0, 0, 1), depth=.55):
        s.c, s.n = np.asarray(c, float), unit(n)
        s.u = unit(np.cross(up, s.n))
        s.v = np.cross(s.n, s.u)
        s.depth = depth

    def at(s, q, h=0.0):
        q = np.atleast_2d(np.asarray(q, float))
        p, n = cast(s.c + q[:, :1] * s.u + q[:, 1:] * s.v + s.n * s.depth, -s.n, False)
        n = unit(n + .8 * s.n)
        return p + n * np.broadcast_to(h, len(q)).reshape(-1, 1), n

    def plate(s, outline, off=.015, thick=.034, bulge=.025, slope=.0, rings=3, res=3, tone=COPPER):
        """A smooth domed plate with a rounded edge. slope lifts its far (+v) end, to lap over the next plate."""
        o = spline(np.vstack([outline, outline[:1]]), res)[:-1]
        if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
            o = o[::-1]
        c, k = o.mean(0), len(o)
        lo, hi = o[:, 1].min(), o[:, 1].max()
        s.h = lambda q, t=1.0: off + slope * (np.asarray(q)[..., 1] - lo) / (hi - lo)
        rows = [(.985, -.012), (1.0, thick * .30), (.985, thick * .80), (.940, thick)]
        rows += [(t, thick + bulge * (1 - t * t)) for t in np.linspace(.940, 0, rings + 1)[1:-1]]
        out = []
        for t, h in rows:
            q = c + (o - c) * t
            out.append(s.at(q, s.h(q) + h)[0])
        out.append(s.at([c], s.h(c) + thick + bulge)[0])
        g = forge._stitch(out, False, 60)
        g.p0 = np.vstack([np.column_stack([(o - c) * t, np.full(k, h)])[:, [0, 2, 1]] for t, h in rows] + [[[0, 0, 0]]])
        if g.normals()[-1] @ s.n < 0:
            g.f = [q[::-1] for q in g.f]
        s.th = thick
        return polish(g, tone).surface('smooth')

    def line(s, pts, r, lift=.75, res=2, tone=BRASS, taper=False):
        """A smooth bead along a curve on the plate."""
        q = spline(np.asarray(pts, float), res)
        w = np.full(len(q), r) * (np.sin(np.linspace(.12, math.pi - .12, len(q))) ** .5 if taper else 1)
        return polish(tube(s.at(q, s.h(q) + s.th * lift)[0], w, 6, 1, sharp=180), tone, 1.2)

    def put(s, g, q, h=0.0):
        """Stand a part (its +Z outwards) on the plate at q."""
        p, n = s.at([q], [s.h(np.asarray(q, float)) + h])
        return g.aim(p[0], n[0], -s.v)


SCUTE = np.array([(-1, .02), (-.90, .36), (-.66, .66), (-.34, .87), (0, .95), (.34, .87), (.66, .66), (.90, .36), (1, .02), (.80, -.34), (.42, -.55), (0, -.62), (-.42, -.55), (-.80, -.34)])


def stud(r, tone=BRASS, k=12):
    return polish(lathe([(r * 1.25, -.01), (r * 1.22, r * .22), (r * 1.02, r * .34), (r * .92, r * .60), (r * .62, r * .92), (0, r * 1.05)], k), tone, 1.2)


def collar():
    """The neck ring of a diving helmet, worn as a brow: five copper panels between brass rims."""
    C0 = A(0, -.30, 2.28)

    def edge(phi):
        p = np.abs(phi)
        return np.interp(p, [0, 12, 24, 38, 60, 86, 106], [13, 17, 24, 27, 19, 9, 8]), np.interp(p, [0, 34, 60, 90, 106], [41, 42, 37, 27, 22])

    def soft(phi):                                                  # the same edges without corners
        w = np.exp(-.5 * (np.linspace(-14, 14, 15) / 7) ** 2)
        a = np.array([edge(np.asarray(phi, float) + q) for q in np.linspace(-14, 14, 15)])
        return (a * (w / w.sum())[:, None, None]).sum(0)

    def at(phi, eps, h):
        a, b = np.radians(phi), np.radians(eps)
        d = np.stack([np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)], -1)
        p, n = cast(C0 + d * 1.5, -d, False)
        n = unit(n + .7 * d)
        return p + n * np.asarray(h).reshape(-1, 1), n
    V = np.linspace(0, 1, 7)
    for a, b in ((-104, -68), (-66, -28), (-26, 26), (28, 66), (68, 104)):
        ph = np.linspace(a, b, int((b - a) / 4) + 1)
        lo, hi = soft(ph)
        u = np.clip(np.minimum(ph - a, b - ph) / 5, 0, 1)            # panels are pillowed at the ends as well
        puffy = np.sqrt(1 - (1 - u) ** 2)
        rows = [at(ph, lo + (hi - lo) * v, .016 + (.030 + .034 * math.sin(math.pi * v)) * (.25 + .75 * puffy))[0] for v in V]
        rows += [at(ph, lo + (hi - lo) * v, np.full(len(ph), -.012))[0] for v in V[::-2]]
        P = np.array(rows).transpose(1, 0, 2)
        g = forge._stitch(list(P), True, 60)
        m.add(polish(g, COPPER).surface('smooth'), 'skull')
    ph = np.linspace(-106, 106, 54)
    lo, hi = soft(ph)
    for e, r in ((lo - .8, .034), (hi + .8, .034)):
        h = .022 if r > .02 else .070
        m.add(polish(tube(at(ph, e, np.full(len(ph), h))[0], r, sides=8 if r > .02 else 5, res=1, sharp=180), hi=1.2), 'skull')
    for q in (27, 67, 106):                                         # brass bands with one stud over the joints
        l, h = soft(np.array([q, q]))
        e = np.linspace(l[0], h[0], 9)
        t = tube(at(np.full(9, q), e, .040 + .036 * np.sin(np.pi * np.linspace(0, 1, 9)))[0], [(.038, .022)] * 9, sides=8, res=1, up=(0, 0, 1), sharp=180)
        m.add(polish(t), 'skull', mirror=True)
        p, n = at(np.array([q]), np.array([(l[0] + h[0]) / 2]), [.084])
        m.add(stud(.044).aim(p[0], n[0]), 'skull', mirror=True)
    return at, soft


CAT, CEDGE = collar()


def gauge():
    """The depth gauge sits in the middle of the brow, like a jewel."""
    p, n = CAT(np.array([0.]), np.array([24.5]), [.060])
    c, n = p[0], unit(n[0] + A(0, 0, .10))
    up = unit(A(0, 0, 1) - n * n[2])
    pl = lambda g: g.aim(c, n, -up)
    m.add(polish(pl(lathe([(.205, -.05), (.205, .010), (.190, .038), (.166, .050), (.146, .040), (.140, .020)], 32)), hi=1.2), 'skull')
    d = pl(lathe([(.143, .020), (.10, .026), (.05, .030), (0, .031)], 32, sharp=180))
    r = np.linalg.norm(d.v - c, axis=1)
    d.col[:, :3] = ramp(r, (0, '#fffbe6'), (.10, '#ffeebc'), (.143, '#ffd070'))
    m.add(d.use('glow:#ffe9b8'), 'skull')
    out = [block((.012, .034 if i % 2 == 0 else .020, .010), bevel=0).move(0, .112, .030).rot(0, 0, 130 - i * 26) for i in range(11)]
    m.add(pl(merge(out)).paint('#4a1a24').use('stone').surface('smooth'), 'skull')
    h, _, pr = m.bones['needle']
    m.bones['needle'] = (c, c + up * .1, pr)
    nd = [tube([(0, -.035, .042), (0, .04, .042), (0, .108, .038)], [.012, .011, .003], 8, 2), lathe([(.026, .03), (.024, .046), (.012, .054), (0, .055)], 14)]
    m.add(pl(merge(nd, sharp=60)).paint('#d8283a').use('gem').surface('smooth'), 'needle')
    m.gauge_n = n


gauge()


def window(place, bone, r):
    """A round ship's window with light behind the glass."""
    a = lambda g: m.add(place(g), bone, mirror=True)
    a(polish(lathe([(r * 1.04, -.03), (r * 1.04, .018), (r * .99, .038), (r * .88, .046), (r * .78, .040), (r * .74, .020), (r * .74, -.01)], 32), hi=1.2))
    g = lathe([(r * .77, .006), (r * .62, .026), (r * .42, .042), (r * .2, .052), (0, .055)], 24, sharp=180)
    d = np.linalg.norm(g.v[:, :2], axis=1) / r
    g.col[:, :3] = ramp(d, (0, '#e4fffa'), (.35, '#7ff0e6'), (.62, CYAN), (.77, '#0c7f98'))
    g.tint('#ffffff', smoothstep(-np.hypot(g.v[:, 0] + r * .26, (g.v[:, 1] - r * .26) * 1.3), -r * .22, -r * .12))
    a(g.use('glow:' + CYAN))
    for q in range(2):                                              # a clean cross of two bars
        s_ = np.linspace(-1, 1, 9)
        p = np.stack([s_ * r * .78, 0 * s_, .038 + .032 * np.sqrt(np.maximum(1 - s_ ** 2, 0))], 1)
        a(polish(tube(p, .017, 6, 1, sharp=180).rot(0, 0, 45 + 90 * q), hi=1.2))


def plates():
    # Back: six scutes that lap like the tail of a lobster, each with a brass hem and one inlaid rib
    for i, y in enumerate((-.44, -.22, .01, .25, .49, .72)):
        w, l = (.50, .54, .54, .50, .43, .34)[i], (.46, .46, .46, .45, .42, .38)[i]
        (q,), (n,) = cast((0, y, 3.4), (0, 0, -1), False)
        D = Drape(q, unit(n + A(0, 0, .25)), up=(0, 1, 0))
        o = SCUTE * (w, l * .44)
        m.add(ride(D.plate(o, .012, .032, .016, .050, rings=3, res=3), q))
        m.add(ride(D.line(o[0:9] * .985, .021), q))
    # Shoulder: a round copper plate with a window
    q, n = on_side(.10, 2.32, 1, False)
    D = Drape(q, n)
    a = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    m.add(D.plate(np.stack([np.cos(a) * .325, np.sin(a) * .295], 1), .012, .040, .03, rings=3, res=3), 'plate1.L', mirror=True)
    q_ = np.stack([np.cos(np.append(a, a[0])) * .318, np.sin(np.append(a, a[0])) * .288], 1)
    m.add(D.line(q_, .022, .55), 'plate1.L', mirror=True)
    window(lambda g: D.put(g, (0, 0), .058), 'plate1.L', .200)
    # Behind it: a row of scutes that shrinks towards the tail
    for i, (y, z, w, l) in enumerate(((.50, 2.10, .215, .42), (.74, 2.02, .185, .37), (.95, 1.97, .152, .32))):
        q, n = on_side(y, z, 1, False)
        D = Drape(q, n, up=(0, 1, -.22))
        o = SCUTE * (w, l * .5)
        m.add(D.plate(o, .012, .030, .018, .045, rings=2, res=2), 'plate2.L', mirror=True)
        m.add(D.line(o[0:9] * .985, .018), 'plate2.L', mirror=True)
    # Jaw: a pivot of turned brass, a clasp on the cheek, and three lapping guards round the chin
    q, n = on_side(HINGE[1], HINGE[2], 1, False)
    n2 = unit(A(1, 0, 0) + n * .5)
    c = q + n2 * .05
    D = Drape(q + A(0, .10, .25), n + A(0, .1, .25), up=(0, .4, 1))
    m.add(D.plate(np.array([(-.085, -.28), (-.10, -.1), (-.085, .10), (0, .24), (.085, .10), (.10, -.1), (.085, -.28), (0, -.32)]), .012, .034, .012, rings=2, res=3), 'body', mirror=True)
    m.add(polish(lathe([(.235, -.06), (.235, .004), (.215, .030), (.185, .036), (.172, .026)], 28).aim(c, n2), hi=1.2), 'body', mirror=True)
    m.add(polish(lathe([(.178, .022), (.150, .040), (.110, .046), (.098, .040)], 26).aim(c, n2), COPPER), 'body', mirror=True)
    m.add(polish(lathe([(.105, .03), (.100, .066), (.078, .088), (.045, .098), (0, .100)], 20).aim(c, n2), hi=1.2), 'body', mirror=True)
    for x, w, off in ((.46, .30, .012), (0, .33, .040)):
        d = unit((x * .75, -1, -.12))
        (q,), (n,) = cast(A(x, -1.55 + .26 * x, 1.07) + d * .8, -d, False)
        D = Drape(q, n)
        o = np.array([(-1, .42), (-.5, .60), (0, .66), (.5, .60), (1, .42), (.86, -.15), (.45, -.62), (0, -.84), (-.45, -.62), (-.86, -.15)]) * (w, .24)
        g = [D.plate(o, off, .034, .02, rings=3, res=3), D.line(np.vstack([o[4:], o[:1]]) * .985, .020)]
        for q in g:
            m.add(q, 'jaw', mirror=x > 0)


def hoses():
    """An air hose loops from each end of the collar to the shoulder: even ribs, brass couplings."""
    c = spline(HOSE, 11)
    k = len(c)
    r = .066 * (1 + .11 * np.cos(np.arange(k) * math.pi))
    g = tube(c, r, sides=10, res=1, cap='flat', sharp=180)
    g.col[:, :3] = mix('#e8ac34', '#8a5418', np.repeat(np.arange(k) % 2, 10))[np.minimum(np.arange(len(g.v)), 10 * k - 1)]
    u = np.argmin(np.linalg.norm(g.v[:, None] - c[None], axis=2), 1) / (k - 1)
    b = np.sin(np.pi * u) ** 1.5
    s_ = 1 - smoothstep(u, .1, .9)
    g.w = ('custom', ['hose.L', 'skull', 'body'], np.column_stack([b, (1 - b) * s_, (1 - b) * (1 - s_)]))
    m.add(g.use('cloth').surface('smooth'), mirror=True)
    for i, bn, sg in ((0, 'skull', 1), (-1, 'body', -1)):
        d = unit(c[1] - c[0]) if i == 0 else unit(c[-2] - c[-1])
        m.add(polish(lathe([(.105, -.10), (.110, -.03), (.100, -.005), (.086, .010), (.086, .045), (.098, .060), (.094, .085), (.070, .092)], 18).aim(c[i], d), hi=1.2), bn, mirror=True)


plates()
hoses()


# ---------------------------------------------------------------- fins: whole, smooth, with an even edge
def thicken(v, f, th):
    """A closed thin skin from an open one, tapering to nothing at the rim."""
    n = Geo(v, f).normals()
    k, edges = len(v), {}
    for q in f:
        for a, b in zip(q, q[1:] + q[:1]):
            edges[a, b] = True
    rim = [(b, a, a + k, b + k) for a, b in edges if (b, a) not in edges]
    t = np.broadcast_to(th, k)[:, None] / 2
    return Geo(np.vstack([v + n * t, v - n * t]), f + [tuple(i + k for i in q[::-1]) for q in f] + rim, sharp=180)


def web(paths, reach=.985, scallop=.075, cross=5, res=7, sag=(0, 0, 0), th=.022):
    """Skin between fin rays. -> Geo, place along the rays (0..1), place across them."""
    U = np.linspace(0, 1, res + 1)
    C = []
    for p in paths:
        p = spline(p, 8)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        C.append(lambda u, p=p, d=d: np.stack([np.interp(u * d[-1], d, p[:, k]) for k in range(3)], -1))
    rows, tt = [], []
    N = (len(paths) - 1) * cross
    for j in range(N + 1):
        i = min(j // cross, len(paths) - 2)
        t = j / cross - i
        u = U * reach * (1 - scallop * math.sin(math.pi * t) ** .8)
        rows.append(C[i](u) * (1 - t) + C[i + 1](u) * t + np.outer(u * math.sin(math.pi * t), sag))
        tt.append(i + t)
    k = res + 1
    f = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(N) for i in range(res)]
    u = np.tile(U, N + 1)
    g = thicken(np.array(rows).reshape(-1, 3), f, th * (1 - .65 * u))
    return g, np.tile(u, 2), np.tile(np.repeat(tt, k), 2)


def fin_paint(g, u, t):
    """Wine at the root, coral in the middle, then one clear pale hem."""
    g.col[:, :3] = ramp(u, (0, NIGHT), (.18, '#143f8c'), (.50, '#1f63c4'), (.80, '#4aa0ea'), (.875, '#74c0f6'), (.905, '#d2f2ff'), (1, '#f2fdff'))
    g.tint('#0d2a66', (1 - np.abs(np.sin(np.pi * t)) ** .5) * .40 * (1 - smoothstep(u, .82, .90)))
    return g.use('skin').surface('smooth')


def ray(p, r, c0=VIOLET, res=2):
    """A smooth fin ray that runs out in a clean point."""
    p = np.asarray(p, float)
    n = len(p)
    g = tube(p, [r * (1 - .62 * i / (n - 1)) for i in range(n - 1)] + [r * .12], sides=7, res=res, sharp=180)
    d = np.linalg.norm(g.v - p[0], axis=1) / np.linalg.norm(p[-1] - p[0])
    g.col[:, :3] = ramp(d, (0, c0), (.45, '#2f7fdc'), (.78, '#a4dcf8'), (.95, IVORY))
    return g.use('bone').surface('smooth')


def fins():
    # Pectorals: broad open hands, tilted so that they show from above and from the front
    a, b, w = PEC
    arm = tube([a - (.18, .0, -.06), a, a * .45 + b * .55 + (0, 0, .02), b, b * .5 + w * .5 + (0, 0, .01), w, w + (.05, -.02, .04)],
               [(.25, .23), (.22, .205), (.165, .158), (.140, .135), (.130, .115), (.130, .090), (.06, .05)], sides=16, res=3, sharp=180)
    n = arm.normals()[:, 2]
    arm.col[:, :3] = ramp(n, (-1, PALE), (-.35, '#2f7fdc'), (.2, WINE), (.9, VIOLET))
    m.add(arm.use('skin').surface('smooth'), bones=['body', 'pec1.L', 'pec2.L'], power=5, mirror=True)
    paths = []
    for i, q in enumerate(FING):
        t = np.linspace(0, 1, 5)[:, None]
        paths.append(w + q * t + A(-.06, -.05, .16) * ((t - t * t) * 1.1 + .45 * t ** 3) * (1 if i < 5 else .4))
    R_ = [f'ray{i + 1}_{j}.L' for i in range(6) for j in (1, 2)]
    for i, p in enumerate(paths):
        m.add(ray(p, .048 - .002 * i), bones=['pec2.L', f'ray{i + 1}_1.L', f'ray{i + 1}_2.L'], power=6, mirror=True)
    g, u, t = web(paths, sag=(0, 0, .05))
    m.add(fin_paint(g, u, t), bones=['pec2.L', *R_], power=3, mirror=True)
    for d, l in (((-.25, -.75, .45), .24), ((-.15, -.85, -.35), .21)):        # two thumbs that end in claws
        d = unit(d)
        o = w + d * .05
        g = tube([o, o + d * l * .45 + (0, 0, .02), o + d * l * .75, o + d * l * 1.05 + (.01, 0, -.01), o + d * l * 1.42 + (.03, 0, -.06)], [.058, .052, .046, .034, 0], 8, 2, sharp=180)
        g.col[:, :3] = ramp((g.v - o) @ d / l, (0, WINE), (.74, '#2f7fdc'), (.78, '#ffd9a0'), (1.3, IVORY))
        m.add(g.use('bone').surface('smooth'), 'pec2.L', mirror=True)
    # Brass cuff at the wrist, copper pauldron on the shoulder
    m.add(polish(lathe([(.135, -.06), (.150, -.055), (.166, -.035), (.150, -.012), (.150, .012), (.166, .035), (.150, .055), (.135, .06)], 18).aim(b * .30 + w * .70, w - b), hi=1.2), 'pec2.L', mirror=True)
    d = unit(b - a)
    up = unit(A(.25, -.10, 1) - d * d[2])
    for i, (t, s_) in enumerate(((.12, 1.0), (.58, .84))):
        q = plate(SCUTE[::-1] * (.215 * s_, .235 * s_), .030, .030, 2, res=3).bend_z(.225 * s_)
        o = a * (1 - t) + b * t + up * (.205 - .045 * i)
        m.add(polish(q.aim(o, d + up * .10, up), COPPER).surface('smooth'), 'pec1.L', mirror=True)
        c = spline(SCUTE[0:9] * (.215 * s_, .235 * s_) * .985, 3)
        q = tube(np.column_stack([c[:, 0], np.full(len(c), -.008), c[:, 1]]), .017, 6, 1, sharp=180).bend_z(.225 * s_)
        m.add(polish(q.aim(o, d + up * .10, up), hi=1.2), 'pec1.L', mirror=True)
    # Dorsal: seven smooth spines, one tall sail
    D_ = [f'dors{j}' for j in range(1, 5)]
    paths = []
    for i, y in enumerate(np.linspace(.06, 1.00, 7)):
        (q,), _ = cast((0, y, 3.6), (0, 0, -1))
        l = (.60, .80, .78, .68, .55, .41, .28)[i]
        d = unit(A(0, .16 + .12 * i, 1))
        paths.append([q - d * .06, q + d * l * .35 + A(0, -.015, 0), q + d * l * .72 + A(0, .01, 0), q + d * l + A(0, .10 * l, -.02)])
        m.add(ray(paths[-1], .050 - .003 * i), bones=['body', *D_], power=6)
    g, u, t = web(paths, .985, .085)
    m.add(fin_paint(g, u, t), bones=['body', *D_], power=5)
    # Soft fins at the root of the tail
    for name, up, y0, y1, l in (('soft', 1, 1.08, 1.42, .34), ('anal', -1, .96, 1.36, .40)):
        paths = []
        for i, y in enumerate(np.linspace(y0, y1, 5)):
            q = cast((0, y, 1.8 + up * 1.2), (0, 0, -up))[0][0]
            d = unit(A(0, .75 + .1 * i, up))
            k = l * (1.05 - .15 * abs(i - 1.2))
            paths.append([q - d * .05, q + d * k * .5 + A(0, -.02, 0), q + d * k])
            m.add(ray(paths[-1], .028, res=2), bones=['tail1', 'tail2', 'tail3', name], power=4)
        g, u, t = web(paths, .985, .08, 4, 5)
        m.add(fin_paint(g, u, t), bones=['tail1', 'tail2', 'tail3', name], power=4)
    # Forked tail
    ang = [72, 56, 40, 24, 8, -8, -24, -40, -56, -72]
    ln = [1.22, 1.13, .95, .72, .56, .56, .70, .92, 1.08, 1.16]
    paths, B = [], ['tail4', 'tfA1', 'tfA2', 'tfB1', 'tfB2']
    for i, (a_, l) in enumerate(zip(ang, ln)):
        r = math.radians(a_)
        d = A(ROLL[0] * math.sin(r), math.cos(r), ROLL[1] * math.sin(r))
        t = np.linspace(0, 1, 5)[:, None]
        paths.append(TT - (0, .10, 0) + A(ROLL[0], 0, ROLL[1]) * math.sin(r) * .10 + d * l * t
                     + A(-.12 * ROLL[0] * math.sin(r), .34 * abs(math.sin(r)), -.12 * ROLL[1] * math.sin(r)) * (t * t) * l)
        m.add(ray(paths[-1], .040 if i in (0, 9) else .031, res=2), bones=B, power=4)
    g, u, t = web(paths, .985, .05, 3, 8)
    m.add(fin_paint(g, u, t), bones=B, power=4)
    m.add(polish(lathe([(.150, -.065), (.170, -.055), (.186, -.030), (.168, -.008), (.168, .008), (.186, .030), (.170, .055), (.150, .065)], 24).scale(1.0, 1.28, 1).aim((0, 1.44, 1.87), (0, 1, .16), (1, 0, 0)), hi=1.2), 'tail4')
    # Pelvic fins
    P0, paths = A(*PELV[0]), []
    for q in ((.16, .02, -.36), (.30, .22, -.32), (.36, .44, -.18), (.28, .56, .02)):
        q = A(*q)
        paths.append([P0 - (0, .06, -.04), P0 + q * .5 + (.03, 0, 0), P0 + q])
        m.add(ray(paths[-1], .032, res=2), bones=['body', 'pelvic1.L', 'pelvic2.L'], power=4, mirror=True)
    g, u, t = web(paths, .985, .08, 5, 5)
    m.add(fin_paint(g, u, t), bones=['body', 'pelvic1.L', 'pelvic2.L'], power=4, mirror=True)


fins()


# ---------------------------------------------------------------- lights and little friends
def lights():
    """One even line down each side, between the scutes of the back and those of the flank."""
    for i, t in enumerate(np.linspace(0, .74, 8)):
        y = -.30 + 1.66 * t
        x = np.interp(y, [-.3, .1, .5, .9, 1.36], [.66, .62, .56, .40, .20])
        (p,), (n,) = cast((x, y, 3.4), (0, 0, -1))
        light(p - n * .004, n, .046 - .022 * t, mirror=True)
    # Nostrils
    d = unit(A(.22, -1, .25))
    (p,), (n,) = cast(A(.13, -1.0, 2.30) + d * .8, -d)
    m.add(ride(ring(.030, .015, 14, 6).aim(p, n).paint(ROSE).use('skin').surface('smooth'), p), mirror=True)
    m.add(ride(ball((.026, .026, .012), 12, 6).aim(p, n).paint('#1a0a20').use('skin').surface('smooth'), p), mirror=True)


def pilots():
    for i, q in enumerate(PILOT0):
        M_, o = np.array(heading(q)), ORBIT(q)
        G = []
        g = tube([(0, -.155, -.004), (0, -.120, 0), (0, -.045, .004), (0, .04, .003), (0, .115, 0), (0, .16, 0)], [(.010, .012), (.034, .040), (.048, .064), (.041, .053), (.020, .024), (.012, .018)], sides=10, res=4, sharp=180)
        y = g.v[:, 1]
        g.col[:, :3] = mix('#fff8e0', '#ffb52e', smoothstep(g.v[:, 2], -.03, .025))
        g.tint('#c8501a', smoothstep(np.sin(y * 62 + .6), .25, .45) * smoothstep(y, -.12, -.09)).tint('#ffcf5a', smoothstep(y, .10, .13))
        G.append(('b', g.use('skin').surface('smooth')))
        for pts, w in (([(.11, .015), (.17, .095), (.245, .135), (.200, .03), (.185, 0), (.200, -.03), (.245, -.130), (.17, -.090), (.11, -.015)], 't'),
                       ([(-.075, .040), (-.03, .095), (.035, .118), (.09, .075), (.075, .035)], 'b'), ([(-.02, -.045), (.03, -.098), (.08, -.070), (.075, -.025)], 'b')):
            g = extrude(pts, .012, 0, res=2).rot(0, 0, 90)
            G.append((w, g.grad('#ff9a2e', '#ffe08a', 'y', .0, .24).use('skin').surface('smooth')))
        for sd in (1, -1):
            g = leaf(.105, .062, .010, .004, tip=.6, seg=6, sharp=180).aim((.040 * sd, -.035, -.012), (.75 * sd, .55, -.25), (0, 0, 1))
            G.append(('b', g.grad('#ff9a2e', '#ffe08a', 'x', .04 * sd, .11 * sd).use('skin').surface('smooth')))
            G.append(('b', ball((.012, .019, .019), 9, 6).move(.032 * sd, -.102, .012).paint('#fffbe6').use('glow:#fff7d8')))
            G.append(('b', ball((.007, .011, .012), 8, 5).move(.041 * sd, -.105, .012).paint('#08121e').use('gem')))
        for w, g in G:
            g.v = g.v * 1.25 @ M_.T + o
            m.add(g, f'ptail{i + 1}' if w == 't' else f'pilot{i + 1}')


lights()
pilots()


# ---------------------------------------------------------------- effects: flat painted shapes with fading edges
def fx(v, f, c, a, bone):
    v = np.asarray(v, float)
    c = np.tile(rgb_(c), (len(v), 1)) if np.ndim(rgb_(c)) == 1 else np.asarray(c, float)
    m.add(Geo(v, f, np.column_stack([c, np.broadcast_to(a, len(v))]), 'fx'), 'fx_' + bone)


def ribbon(path, w, side, c, a, bone):
    """A streak along a path: solid in the middle, clear at both edges. w and a: one value, or one per point."""
    p = np.asarray(path, float)
    n = len(p)
    side = np.broadcast_to(np.asarray(side, float), p.shape)
    w = np.broadcast_to(w, n)[:, None]
    v = np.stack([p - side * w, p, p + side * w], 1).reshape(-1, 3)
    al = np.stack([np.zeros(n), np.broadcast_to(a, n), np.zeros(n)], 1).ravel()
    f = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in (0, 1)]
    fx(v, f, np.repeat(np.broadcast_to(rgb_(c), (n, 3)), 3, 0), al, bone)


def disc(c, n, radii, alphas, cols, bone, k=20, squash=1.0):
    """Rings of vertices about n, from the inside out: a painted disc, ring or halo."""
    c, n = np.asarray(c, float), unit(n)
    e1 = unit(np.cross(n, (0, 1, .01) if abs(n[1]) < .9 else (1, 0, 0)))
    e2 = np.cross(n, e1)
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    v, al, co, f = [], [], [], []
    for r, q, h in zip(radii, alphas, cols):
        v.append(c + (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2 * squash) * r)
        al += [q] * k
        co += [rgb_(h)] * k
    for i in range(len(radii) - 1):
        f += [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for j in range(k)]
    fx(np.vstack(v), f, np.array(co), al, bone)


TOP = unit(A(0, -.35, 1))


def bubble(c, r, bone, tone=CYAN):
    """A clean bubble, painted for the view from above: a crisp round rim and one highlight."""
    c = np.asarray(c, float)
    disc(c, TOP, (.74 * r, .77 * r, .97 * r, r), (0, 1, 1, 0), (tone, tone, CYAN_L, CYAN_L), bone, 20)
    h = unit(A(-.45, -.45, .80))
    disc(c + h * r * .5, TOP, (.01 * r, .20 * r, .23 * r), (1, 1, 0), ('#ffffff',) * 3, bone, 10)


def rays_(c, n, r0, r1, w, bone, seed, cols=(CORE, GOLD), up=0.0):
    """Even tapering beams of light that point away from c, long and short in turn."""
    c = np.asarray(c, float)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996 + seed
        d = unit(A(math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z + up))
        e = unit(np.cross(d, (.3, .2, 1)))
        l = 1.0 if i % 2 else .68
        for s_ in (e, np.cross(d, e)):
            v = [c + d * r0 * l, c + d * (r0 + (r1 - r0) * .3) * l + s_ * w, c + d * r1 * l, c + d * (r0 + (r1 - r0) * .3) * l - s_ * w]
            fx(v, [(0, 1, 2, 3)], np.array([rgb(cols[1]), rgb(cols[0]), rgb(cols[0]), rgb(cols[0])]), [.0, .95, .75, .95], bone)


def orb(c, shells, bone, a=GOLD, b=CORE):
    for r, al, t in shells:
        g = ball(r, 24, 12)
        fx(g.v + c, g.f, mix(b, a, t), al, bone)


def fx_attack():
    # The lantern flares: a star of light, then a halo of rays
    c = FXB['flare']
    orb(c, ((.42, .50, .3), (.74, .22, .8)), 'flare')
    rays_(c, 16, .30, 1.45, .055, 'flare', 1)
    for d in np.eye(3):
        for sg in (1, -1):
            for sd in np.eye(3):
                if abs(sd @ d) < .5:
                    t = np.linspace(.2, 1, 5)
                    ribbon(c + np.outer(t * 2.1 * sg, d), .11 * (1 - t), sd, CORE, 1 - t * .7, 'flare')
    n = TOP
    disc(c, n, (.98, 1.0, 1.06, 1.08), (0, 1, 1, 0), (GOLD, CORE, CORE, GOLD), 'halo', 56)
    disc(c, n, (1.29, 1.30, 1.34, 1.35), (0, 1, 1, 0), (GOLD,) * 4, 'halo', 56)
    e1, e2 = A(1, 0, 0), np.cross(n, (1, 0, 0))
    for i in range(16):
        a = i * math.pi / 8
        d = e1 * math.cos(a) + e2 * math.sin(a)
        ribbon([c + d * 1.10, c + d * (1.26 if i % 2 else 1.62)], [.035, .004], e1 * -math.sin(a) + e2 * math.cos(a), CORE, [1, .5], 'halo')
    # Fire gathers in the throat
    n = unit(A(0, -.85, .53))
    disc(FXB['mouth'], n, (.0005, .18, .30, .42, .56), (1, .95, .60, .25, 0), ('#ffffff', CORE, '#ffd66a', GOLD, '#ff8a1e'), 'mouth', 32)
    # The breath in: three nested funnels of spiral streaks, and bubbles drawn along
    for k, (n, r0, turn, col) in enumerate(((4, 1.95, .80, GOLD), (4, 1.40, .80, '#a8f4ff'), (3, .85, .80, CORE))):
        for i in range(n):
            t = np.linspace(0, 1, 15)
            a = 2 * np.pi * (i / n + turn * t ** 1.3 * .62) + k
            r = r0 * (1 - t) ** 1.25 + .12
            p = np.stack([np.cos(a) * r, -3.9 * (1 - t) ** .85, np.sin(a) * r * .85], 1)
            tn = unit(np.gradient(p, axis=0))
            side = unit(np.cross(tn, unit(p * (1, 0, 1) + 1e-6)))
            w = (.19 - .035 * k) * np.sin(np.pi * np.clip(t * .95 + .03, 0, 1)) ** .8
            ribbon(MOUTH + p, w, side, col, np.clip(np.sin(np.pi * t) * 1.4, 0, .95), f'in{k + 1}')
    q = np.random.RandomState(6)
    for i in range(14):
        t, a = .1 + .8 * i / 13, i * 2.4
        r = 1.5 * (1 - t) + .15
        bubble(MOUTH + A(math.cos(a) * r, -3.6 * (1 - t), math.sin(a) * r * .8), (.08, .15, .11)[i % 3], 'sip')
    ghost_jaws()
    # The lunge leaves a wake of light towards the bite
    for i in range(7):
        a = i * 2 * math.pi / 7
        t = np.linspace(0, 1, 9)
        p = MOUTH + np.stack([math.cos(a) * (.25 + .9 * t), -3.7 * t, math.sin(a) * (.2 + .7 * t) * .8 - .1 * t], 1)
        ribbon(p, .10 * np.sin(np.pi * np.clip(t + .04, 0, 1)), (-math.sin(a), 0, math.cos(a)), CORE if i % 2 else GOLD, np.sin(np.pi * t) * .95, 'trail')
    # Shock rings: flat on the ground, upright and tilted
    c = FXB['ring1']
    disc(c, (0, 0, 1), (1.40, 1.42, 1.62, 1.64), (0, 1, 1, 0), (GOLD, GOLD, CORE, GOLD), 'ring1', 72)
    disc(c, (0, 0, 1), (2.07, 2.09, 2.16, 2.18), (0, 1, 1, 0), (CYAN, CYAN, CYAN_L, CYAN), 'ring1', 72)
    for i in range(18):
        a = i * math.pi / 9
        d = A(math.cos(a), math.sin(a), 0)
        ribbon([c + d * 1.75, c + d * (2.35 if i % 2 else 2.0)], [.07, .005], (-d[1], d[0], 0), CORE, [.9, .2], 'ring1')
    disc(FXB['ring2'], (0, 1, .15), (1.26, 1.28, 1.42, 1.44), (0, 1, 1, 0), (GOLD, GOLD, CORE, GOLD), 'ring2', 64)
    disc(FXB['ring3'], (.5, .35, 1), (1.46, 1.48, 1.57, 1.59), (0, 1, 1, 0), (CYAN, CYAN, CYAN_L, CYAN), 'ring3', 64)
    rays_(PREY, 24, 1.70, 2.75, .050, 'burst', 3, up=.35)
    for k in (1, 2):
        for i in range(10):
            a, r = i * 2.4 + k, .35 + 1.0 * ((i * 3) % 10) / 9
            bubble(PREY + A(math.cos(a) * r, math.sin(a) * r, q.uniform(-.7, .9)), (.09, .20, .13)[i % 3], f'bub{k}')


def ghost_jaws():
    """The bite itself: a second, far larger mouth of light. Modelled shut; the clip opens it."""
    n = 31
    th = np.radians(np.linspace(-122, 122, n))
    rx, ry, cy = 1.50, 1.42, JAWS[1] - 1.62
    arc_ = lambda k, z: np.stack([np.sin(th) * rx * k, cy - np.cos(th) * ry * k, z], 1)
    for up, bn in ((1, 'jawU'), (-1, 'jawL')):
        z0 = JAWS[2] + up * .26
        arch = up * .16 * np.cos(th) ** 2
        # Gum: a bright roll, fading into the hull behind it
        rows = [arc_(1.0, z0 - up * .10 + arch), arc_(1.05, z0 + arch), arc_(1.07, z0 + up * .15 + arch), arc_(1.0, z0 + up * .42 + arch), arc_(.78, z0 + up * .78 + arch), arc_(.42, z0 + up * 1.02 + arch * .6), arc_(.0, z0 + up * 1.10 + 0 * arch)]
        al, co = (1,) * 7, (GOLD, CORE, GOLD, '#ffa22e', '#f58420', '#dd6416', '#c04c10')
        f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(6) for j in range(n - 1)]
        fx(np.vstack(rows), f, np.repeat([rgb(c) for c in co], n, 0), np.repeat(al, n), bn)
        # Lines of light over the hull, like the folds of a snout
        for a in np.radians((-100, -72, -46, -22, 0, 22, 46, 72, 100)):
            t = np.linspace(0, 1, 8)
            k, z = np.interp(t, [0, .2, .45, .7, 1], [1.06, 1.02, .82, .46, .08]), np.interp(t, [0, .2, .45, .7, 1], [.15, .42, .80, 1.04, 1.13])
            p = np.stack([np.sin(a) * rx * k, cy - np.cos(a) * ry * k, z0 + up * z], 1)
            ribbon(p, .035 * (1.2 - t), (math.cos(a), math.sin(a), 0), CORE, .9 * (1 - t) ** .6, bn)
        # Teeth: long, clean and even, white hot at the tip
        for i, a in enumerate(np.radians(np.linspace(-112, 112, 15 if up < 0 else 14))):
            l = 1.02 * (1 - .40 * abs(a) / 2)
            o = A(math.sin(a) * rx, cy - math.cos(a) * ry, z0 + up * .16 * math.cos(a) ** 2)
            d, e = A(math.sin(a), -math.cos(a), 0), A(math.cos(a), math.sin(a), 0)
            w, k = .06 + .085 * l, 8
            t = np.arange(k) * 2 * np.pi / k
            rg = lambda c, r: [c + (e * math.cos(q) + d * math.sin(q)) * r for q in t]
            T = np.linspace(0, .86, 5)
            v = sum((rg(o - A(0, 0, up * l * q) + d * .10 * math.sin(math.pi * min(q * 1.1, 1)) * (1 - .2 * q), w * float(np.interp(q, [0, .12, .30, .60, .86], [.62, .96, .98, .66, .24]))) for q in T), []) + [o - A(0, 0, up * l) - d * .02]
            n_ = len(T)
            f = [(q * k + j, q * k + (j + 1) % k, (q + 1) * k + (j + 1) % k, (q + 1) * k + j) for q in range(n_ - 1) for j in range(k)] + [((n_ - 1) * k + j, (n_ - 1) * k + (j + 1) % k, n_ * k) for j in range(k)]
            c_ = ramp(np.r_[np.repeat(T, k), 1], (0, '#ff9d2a'), (.35, GOLD), (.75, CORE), (1, '#ffffff'))
            fx(v, f, c_, 1, bn)
    # Eyes, brows and a small lure of its own on the upper half
    for sd in (1, -1):
        c = A(.62 * sd, cy - .72, JAWS[2] + 1.10)
        nn = unit(A(.45 * sd, -.6, .75))
        c = c + nn * .24                                            # clear of the solid hull
        disc(c + nn * .04, nn, (.02, .15, .20, .30), (1, 1, .9, 0), ('#ffffff', '#ffffff', CORE, GOLD), 'jawU', 16, .62)
        ribbon([c + A(.34 * sd, .16, .10), c + A(.04 * sd, -.02, .26), c + A(-.30 * sd, -.24, .06)], [.02, .085, .01], nn, CORE, [.5, 1, .6], 'jawU')
    t = np.linspace(0, 1, 11)
    p = np.stack([0 * t, cy + .1 - 1.75 * t, JAWS[2] + 1.35 + .95 * np.sin(np.pi * t * .80)], 1)
    ribbon(p, .06 * (1.25 - t), (1, 0, 0), GOLD, .85, 'jawU')
    orb(p[-1], ((.13, 1, 0), (.26, .4, 1)), 'jawU')


SEG = dict(zip('abcdefg', (((0, 1), (.55, 1)), ((.55, 1), (.55, .5)), ((.55, .5), (.55, 0)), ((0, 0), (.55, 0)), ((0, 0), (0, .5)), ((0, .5), (0, 1)), ((0, .5), (.55, .5)))))
DIGIT = dict(zip('0123456789', ('abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg')))


def number(txt, o, e1, e2, h, bone, c=CORE):
    """Figures from straight strokes, as on a depth gauge."""
    for i, ch in enumerate(txt):
        for k in DIGIT[ch]:
            P = [o + e1 * h * (x + i * .85 - len(txt) * .42) + e2 * h * y for x, y in SEG[k]]
            s_ = (e2 if abs(unit(P[1] - P[0]) @ e1) > .5 else e1) * h * .10
            fx([P[0] - s_, P[0] + s_, P[1] + s_, P[1] - s_], [(0, 1, 2, 3)], c, .95, bone)


def dial(c, r, bone, ticks, every, w=.03, figures=(), h=.2, col=GOLD, col2=CORE):
    """A graduated ring that lies flat, to be read from above."""
    c = np.asarray(c, float)
    disc(c, (0, 0, 1), (r - w * 1.2, r - w, r + w, r + w * 1.2), (0, 1, 1, 0), (col, col2, col2, col), bone, 48)
    for i in range(ticks):
        a = 2 * math.pi * i / ticks
        d = A(math.cos(a), math.sin(a), 0)
        big = i % every == 0
        l = h * (1.0 if big else .5)
        s_ = A(-d[1], d[0], 0) * (.030 if big else .016)
        o = c + d * (r - w)
        fx([o - s_, o + s_, o - d * l + s_, o - d * l - s_], [(0, 1, 2, 3)], col2 if big else col, .95, bone)
    for i, t in enumerate(figures):
        a = -math.pi / 2 + 2 * math.pi * i / len(figures)
        d = A(math.cos(a), math.sin(a), 0)
        number(t, c + d * (r - w - h * 2.15), A(-d[1], d[0], 0), -d, h * .95, bone, col2)


RD = 2.62


def fx_defend():
    c = DOME
    zmin = -(c[2] - .06) / RD
    # The shell stands on two solid bands of light. Crisp shapes stay clean in the battle pictures; a see-through veil turns grainy.
    disc((c[0], c[1], .07), (0, 0, 1), (RD * .855, RD * .86, RD * .925, RD * .93), (0, 1, 1, 0), ('#16b4b8', '#16b4b8', CYAN, CYAN), 'dome', 72)
    disc((c[0], c[1], .08), (0, 0, 1), (RD * .925, RD * .93, RD * .955, RD * .96), (0, 1, 1, 0), (CYAN_L,) * 4, 'dome', 72)
    # Foam: round cells of three sizes that touch in the shell, largest in front
    spots, q = [], np.random.RandomState(17)
    for r, n in ((.42, 7), (.28, 10)):
        got = 0
        for _ in range(3000):
            z, a = q.uniform(zmin + .16, .52), q.uniform(0, 2 * np.pi)
            d = A(math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)
            if (r < .4 or d[1] < -.05) and all(np.linalg.norm(d - e) * RD > (r + s_) * 1.02 for e, s_ in spots):
                spots.append((d, r))
                got += 1
                if got == n:
                    break
    for d, r in spots:
        o = c + d * (RD + .01)
        disc(o, d, (r * .85, r * .87, r * .98, r), (0, 1, 1, 0), (CYAN, CYAN_L, '#ffffff', CYAN_L), 'foam', 18 if r > .2 else 12)
        e1 = unit(np.cross(d, (.2, .3, 1)))
        e2 = np.cross(d, e1)
        t = np.radians(np.linspace(110, 200, 6))
        ar = np.outer(np.cos(t), e1) + np.outer(np.sin(t), e2)
        ribbon(o + d * .01 + ar * r * .68, .055 * r / .3 * np.sin(np.linspace(.3, 2.8, 6)), ar, '#ffffff', .95, 'foam')
    # Depth gauge: graduated rings at three depths
    dial((0, .05, .14), RD * .99, 'dial1', 72, 6, .034, ('0', '50', '100', '150', '200', '250', '300', '350'), .24)
    dial(DOME, RD * 1.03, 'dial2', 60, 5, .022, (), .20, CYAN, CYAN_L)
    # The gauge itself, tilted up in front of the brow like a shield
    g0, n = GAUGE, GAUGE_N
    e1, e2 = A(1, 0, 0), np.cross(n, (1, 0, 0))
    disc(g0, n, (.02, .70, .72), (1, 1, 0), ('#0b4a68', '#0b5a78', '#0b5a78'), 'gauge', 56)
    disc(g0, n, (.70, .74, .82, .88), (0, 1, 1, 0), (GOLD, CORE, CORE, GOLD), 'gauge', 56)
    for i in range(25):
        a = math.radians(225 - i * 270 / 24)
        d = e1 * math.cos(a) + e2 * math.sin(a)
        s_ = (e1 * -math.sin(a) + e2 * math.cos(a)) * (.022 if i % 4 == 0 else .011)
        o, l = g0 + d * .70 + n * .02, .20 if i % 4 == 0 else .10
        fx([o - s_, o + s_, o - d * l + s_, o - d * l - s_], [(0, 1, 2, 3)], '#ff5a3c' if i >= 18 else CORE, 1, 'gauge')
    for i in range(7):
        a = math.radians(225 - i * 45)
        number(str(i), g0 + (e1 * math.cos(a) + e2 * math.sin(a)) * .42 - e2 * .055 + n * .02, e1, e2, .11, 'gauge', CORE)
    fx([g0 + n * .05 - e2 * .16, g0 + n * .05 + e1 * .045, g0 + n * .05 + e2 * .60, g0 + n * .05 - e1 * .045], [(0, 1, 2, 3)], np.array([rgb('#ff8a5c'), rgb('#ff5a3c'), rgb('#ffffff'), rgb('#ff5a3c')]), 1, 'needle')
    disc(g0 + n * .06, n, (.01, .07, .085), (1, 1, 0), (CORE, GOLD, GOLD), 'needle', 12)
    # Bubbles climbing inside the shell, the jolt, and the long breath out
    for k in (1, 2):
        for i in range(6):
            a, z = i * 2.4 + k * 1.3, -.45 + 1.2 * ((i * 5) % 6) / 5
            r = RD * 1.05 * math.sqrt(max(1 - z * z, .1))
            bubble(c + A(math.cos(a) * r, math.sin(a) * r, z * RD), (.08, .15, .11)[i % 3], f'up{k}')
    h, n = FXB['hit1'], unit(A(0, -1, .55))
    disc(h, n, (.44, .46, .57, .59), (0, 1, 1, 0), (GOLD, GOLD, CORE, GOLD), 'hit1', 48)
    disc(h, n, (.98, 1.0, 1.08, 1.10), (0, 1, 1, 0), (CYAN, CYAN_L, '#ffffff', CYAN), 'hit1', 56)
    rays_(h, 16, .25, 1.0, .05, 'hit1', 9)
    disc(h, n, (1.47, 1.49, 1.56, 1.58), (0, 1, 1, 0), (CYAN, CYAN, CYAN_L, CYAN), 'hit2', 64)
    disc(h, n, (1.86, 1.88, 1.93, 1.95), (0, 1, 1, 0), (CYAN, CYAN, CYAN_L, CYAN), 'hit2', 64)
    for k in (1, 2):
        for i in range(8):
            t, a = (i + .6) / 8, i * 2.4 + k
            r = .10 + .75 * t
            bubble(MOUTH + A(math.cos(a) * r, -.2 - 2.4 * t, math.sin(a) * r * .5 + 1.0 * t * t), .06 + .13 * (.5 + t) * (1, .55, .8)[i % 3], f'exh{k}')
    for i in range(34):                                             # the dome bursts into drops
        z, a = 1 - (i + .5) / 34 * 1.3, i * 2.39996
        d = A(math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)
        s_ = unit(np.cross(d, (.2, .1, 1)))
        for w in (s_, np.cross(d, s_)):
            o = c + d * RD
            fx([o - d * .22, o + w * .045, o + d * .16, o - w * .045], [(0, 1, 2, 3)], np.array([rgb(CYAN), rgb(CYAN_L), rgb('#ffffff'), rgb(CYAN_L)]), [0, .9, 1, .9], 'pop')


GAUGE_N = unit(A(0, -.62, .78))
fx_attack()
fx_defend()


# ---------------------------------------------------------------- animation
# Poses are tables {bone: {'rot' | 'loc' | 'scale': [(frame, value, ease)]}}. They are sampled densely, so that hanging and
# trailing parts can be simulated on top of them.
EASE = dict(s=lambda t: t * t * (3 - 2 * t), i=lambda t: t ** 2.4, o=lambda t: 1 - (1 - t) ** 2.4, l=lambda t: t,
            b=lambda t: 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2)
Z = (0, 0, 0)


def track(keys, f):
    f0, v0 = keys[0][:2]
    for k in keys[1:]:
        if f <= k[0]:
            t = EASE[k[2] if len(k) > 2 else 's'](np.clip((f - f0) / max(k[0] - f0, 1e-6), 0, 1))
            return np.asarray(v0, float) * (1 - t) + np.asarray(k[1], float) * t
        f0, v0 = k[:2]
    return np.asarray(v0, float)


class Act:
    def __init__(s, L, table, loop=False):
        s.L, s.loop, s.extra = L, loop, set()
        s.rot = {b: np.array([track(k['rot'], f) for f in range(L + 1)]) for b, k in table.items() if 'rot' in k}
        s.loc = {b: np.array([track(k['loc'], f) for f in range(L + 1)]) for b, k in table.items() if 'loc' in k}
        s.sc = {b: [track(k['scale'], f) for f in range(L + 1)] for b, k in table.items() if 'scale' in k}
        s.fade = np.ones(L + 1) if loop else 1 - smoothstep(np.arange(L + 1), L - 12, L)      # settle before the end

    def r(s, b):
        return s.rot.setdefault(b, np.zeros((s.L + 1, 3)))

    def path(s, p, chain):
        """Where the point p goes, and the summed pitch, when it hangs on a chain of bones (nearest first)."""
        out, ph = np.zeros((s.L + 1, 3)), np.zeros(s.L + 1)
        for f in range(s.L + 1):
            q = Vector(p)
            for b in chain:
                h = Vector(m.bones[b][0])
                r = s.rot[b][f] if b in s.rot else Z
                q = Euler([math.radians(a) for a in r], 'XYZ').to_matrix() @ (q - h) + h
                if b in s.loc:
                    q += Vector(s.loc[b][f])
                ph[f] += r[0]
            out[f] = q
        return out, ph

    def hang(s, bone, p, chain, hz=1.3, damp=.18, gain=1.0, lim=60):
        """A pendulum at p: it lags behind the body, overshoots and settles upright."""
        P, ph = s.path(p, chain)
        if s.loop:
            v = np.roll(P[:-1], -1, 0) - P[:-1]
            acc = v - np.roll(v, 1, 0)
            acc = np.vstack([acc, acc[:1]])
        else:
            acc = np.vstack([Z, P[2:] - 2 * P[1:-1] + P[:-2], Z])
        acc = np.apply_along_axis(lambda q: np.convolve(np.pad(q, 2, 'wrap' if s.loop else 'edge'), [.1, .2, .4, .2, .1], 'valid'), 0, acc) * 900
        w = 2 * math.pi * hz
        for ax_, sg, col in ((1, -1, 0), (0, 1, 1)):
            x = v = 0.0
            tr = []
            for f in list(range(s.L)) * (4 if s.loop else 1) + [s.L]:
                for _ in range(4):
                    v += (-w * w * x - 2 * damp * w * v + sg * math.degrees(acc[f, ax_]) * gain) / 120
                    x += v / 120
                tr.append(x)
            tr = np.array(tr[-s.L - 1:])
            if s.loop:
                tr[-1] = tr[0]
            s.r(bone)[:, col] += lim * np.tanh(tr / lim) * s.fade
        s.r(bone)[:, 0] -= ph

    def drag(s, bones, axis, src, k, lag=2, lim=30):
        """Fins bend against the speed of the body along one axis (0 x, 1 y, 2 z)."""
        v = np.gradient(s.loc.get('body', np.zeros((s.L + 1, 3)))[:, src]) * 30
        if s.loop:
            v[0] = v[-1] = (v[0] + v[-1]) / 2
        for i, b in enumerate(bones):
            j = np.arange(s.L + 1) - lag * (i + 1)
            u = v[j % s.L] if s.loop else np.where(j >= 0, v[np.maximum(j, 0)], 0)
            s.r(b)[:, axis] += lim * np.tanh(u * k / lim) * s.fade

    def wave(s, bones, axis, amp, cycles, lag=.12, phase=0.0, env=1.0):
        f = np.arange(s.L + 1)
        for i, b in enumerate(bones):
            a = amp[i] if np.ndim(amp) else amp
            s.r(b)[:, 'xyz'.index(axis)] += env * a * np.sin(2 * np.pi * (cycles * f / s.L - lag * i + phase))

    def keys(s, step=2):
        out = {}
        for f in sorted(set(range(0, s.L + 1, step)) | {s.L} | s.extra):
            out[f] = {}
            for b in set(s.rot) | set(s.loc) | set(s.sc):
                k = {}
                if b in s.rot:
                    k['rot'] = tuple(s.rot[b][f])
                if b in s.loc:
                    k['loc'] = tuple(s.loc[b][f])
                if b in s.sc:
                    q = s.sc[b][f]
                    if np.ndim(q):                                  # model axes -> the bone's own (y runs along it)
                        d = np.abs(np.subtract(*m.bones[b][1::-1]))
                        q = np.asarray(q)[[0, 2, 1] if d[2] > d[1] else [0, 1, 2]]
                    k['scale'] = max(float(q), HIDDEN) if np.ndim(q) == 0 else tuple(np.maximum(q, HIDDEN))
                out[f][b] = k
        return out


def mirror_(table):
    """Fill in the right side of every left bone that has no track of its own there."""
    flip = dict(rot=A(1, -1, -1), loc=A(-1, 1, 1))
    for b, k in list(table.items()):
        if b.endswith('.L') and b[:-2] + '.R' not in table:
            table[b[:-2] + '.R'] = {c: [(q[0], tuple(np.asarray(q[1]) * flip[c]) if c in flip else q[1], *q[2:]) for q in v] for c, v in k.items()}
    return table


def common(a):
    """What hangs and trails, in every clip."""
    out = np.array([q - 1 for q in a.sc['puff']])[:, None]          # armour rides outward when the body swells
    for b, d in (('plate1', (.45, 0, .25)), ('plate2', (1.0, 0, .25)), ('hose', (.55, 0, .15))):
        for sd, sg in (('L', 1), ('R', -1)):
            a.loc[f'{b}.{sd}'] = a.loc.get(f'{b}.{sd}', np.zeros((a.L + 1, 3))) + out * A(d[0] * sg, d[1], d[2])
    a.hang('lantern', HANG, LURES[::-1] + ['skull', 'body'], hz=1.05, damp=.15, gain=.45, lim=70)
    a.drag(['dors1', 'dors2', 'dors3', 'dors4'], 0, 1, 4, 1, 18)
    a.drag(['soft', 'anal'], 0, 1, 3, 2, 14)
    for sd, sg in (('L', 1), ('R', -1)):
        a.drag([f'hose.{sd}'], 0, 1, -5, 2, 14)
        for q in (1, 2):
            a.drag([f'ray{i}_{q}.{sd}' for i in range(1, 7)], 1, 2, -9 * sg, 1, 22)


def swim(a, tail=(5, 8, 10, 12), cyc=2, fins=1.0, env=1.0):
    a.wave(['tail1', 'tail2', 'tail3', 'tail4'], 'z', tail, cyc, .11, 0, env)
    a.wave(['tfA1', 'tfA2'], 'z', (9, 12), cyc, .10, -.45, env)
    a.wave(['tfB1', 'tfB2'], 'z', (9, 12), cyc, .10, -.50, env)
    a.wave(['soft', 'anal'], 'z', 9, cyc, .1, -.2, env)
    a.wave(['dors1', 'dors2', 'dors3', 'dors4'], 'y', 5 * fins, cyc, .14, 0, env)
    for sd, sg in (('L', 1), ('R', -1)):
        a.wave([f'pec1.{sd}', f'pec2.{sd}'], 'y', (9 * sg * fins, 11 * sg * fins), cyc, .12, .1, env)
        a.wave([f'pec1.{sd}'], 'z', 7 * sg * fins, cyc, 0, .35, env)
        for q, amp in ((1, 7), (2, 10)):
            a.wave([f'ray{i}_{q}.{sd}' for i in range(1, 7)], 'y', amp * sg * fins, cyc, .07, -.12 * q, env)
        a.wave([f'pelvic1.{sd}', f'pelvic2.{sd}'], 'y', 9 * sg, cyc, .14, .2, env)
        a.wave([f'hose.{sd}'], 'x', 3, 1 if a.loop else cyc, 0, .2, env)
    a.wave(['tongue1', 'tongue2', 'tongue3'], 'x', 3.5, 1 if a.loop else cyc, .16, 0, env)


def shoal(a, way):
    """Pilot fish. way(i, f) -> (place on the orbit, offset from it, extra turn)."""
    for i in range(3):
        b, r0 = f'pilot{i + 1}', heading(PILOT0[i])
        R_, L_ = np.zeros((a.L + 1, 3)), np.zeros((a.L + 1, 3))
        prev = Euler(Z)
        for f in range(a.L + 1):
            q, off, turn = way(i, f)
            prev = (Matrix.Rotation(math.radians(turn), 3, 'Z') @ heading(q) @ r0.inverted()).to_euler('XYZ', prev)
            R_[f] = [math.degrees(x) for x in prev]
            L_[f] = ORBIT(q) + off - ORBIT(PILOT0[i])
        a.rot[b], a.loc[b] = R_, L_
        # a third of a beat ahead of its neighbour: in the idle each takes the place of the next
        a.wave([f'ptail{i + 1}'], 'z', 26, 6 + 1 / 3 if a.loop else 6, 0, i / 3, 1.0 if a.loop else np.sin(np.pi * np.arange(a.L + 1) / a.L))


STANCE = {'tail1': (0, 0, 7), 'tail2': (0, 0, 10), 'tail3': (0, 0, 12), 'tail4': (0, 0, 12), 'jaw': (-3, 0, 0), 'body': (-3, 0, 0),
          **both('pec1', 0, 4, 6), **both('pec2', 0, -8, 0)}
m.stance(STANCE)
lid = lambda d: euler(LID_AX, d)
gauge_turn = lambda d: euler(m.gauge_n, d)


IDLE0 = {}                                                          # where every bone stands when the idle begins


def idle():
    L = 90
    f = np.arange(L + 1)
    w = 2 * np.pi * f / L
    T = mirror_({'lid.L': {'rot': [(0, Z), (38, Z), (41, lid(75)), (45, Z), (90, Z)]}})
    a = Act(L, T, True)
    a.loc['body'] = np.stack([.035 * np.sin(w + .6), .05 * np.sin(w), .075 * np.sin(w + 1.2)], 1)
    a.r('body')[:] = np.stack([1.8 * np.sin(w - .2), 2.6 * np.sin(w + .9), 3.0 * np.sin(w + 2)], 1)
    a.r('jaw')[:, 0] = 3.5 * np.sin(w - .8) + 1.2 * np.sin(2 * w)
    a.r('skull')[:, 0] = -1.6 * np.sin(w - .8)
    a.sc['puff'] = list(1 + .035 * np.sin(w - 1.2))
    a.sc['flame'] = list(1 + .05 * np.sin(5 * w) + .04 * np.sin(8 * w + 1))
    a.rot['needle'] = np.array([gauge_turn(22 * math.sin(t) + 6 * math.sin(4 * t)) for t in w])
    a.wave(LURES, 'x', 1.7, 1, .09, .15)
    a.wave(LURES, 'y', 2.0, 1, .10, .5)
    a.wave(['lantern'], 'y', 7, 1, 0, -.05)
    a.wave(['lantern'], 'x', 5, 1, 0, .35)
    swim(a)
    common(a)
    shoal(a, lambda i, f: (PILOT0[i] + f / L / 3, A(.05 * math.sin(4 * math.pi * f / L), 0, .06 * math.sin(6 * math.pi * f / L)), 0))
    m.clip('idle', L, a.keys(), loop=True)
    IDLE0.update({q: {b: np.array(v[0], float) for b, v in getattr(a, q).items()} for q in ('rot', 'loc', 'sc')})


HIT = 42


def attack():
    L, H = 78, HIT
    spin = lambda f0, f1, *q: [(0, Z), (f0, Z), *[(f, (0, d, 0), 'l') for f, d in q], (f1, (0, 360, 0)), (78, (0, 360, 0))]
    grow = lambda f0, f1, d: {'loc': [(0, (0, 0, -.3)), (f0, (0, 0, -.3)), (f1, (0, 0, d), 'l'), (78, (0, 0, d))]}
    T = mirror_({
        'body': {'rot': [(0, Z), (12, (7, 0, -4)), (20, Z), (32, (-15, 0, 5)), (38, (-19, 0, 6)), (H, (13, 0, -2), 'i'), (48, (15, 0, -2)), (58, (-4, 0, 0)), (68, (1, 0, 0)), (78, Z)],
                 'loc': [(0, Z), (12, (0, -.12, -.10)), (20, (0, .05, .05)), (32, (0, .55, .42)), (38, (0, .66, .48)), (H, (0, -1.60, .05), 'i'), (48, (0, -1.68, .02)), (60, (0, -.25, .14)), (70, (0, .05, .02)), (78, Z)]},
        'skull': {'rot': [(0, Z), (12, (4, 0, 0)), (22, (-6, 0, 0)), (34, (-24, 0, 0)), (38, (-27, 0, 0)), (H, (7, 0, 0), 'i'), (46, (3, 0, 0)), (50, (-6, 0, 0)), (54, (4, 0, 0)), (64, Z), (78, Z)]},
        'jaw': {'rot': [(0, Z), (10, (-16, 0, 0)), (17, (-13, 0, 0)), (27, (22, 0, 0)), (34, (48, 0, 0)), (38, (54, 0, 0)), (H, (-23, 0, 0), 'i'), (45, (-20, 0, 0)), (49, (-4, 0, 0)), (53, (-22, 0, 0), 'i'), (64, (-3, 0, 0)), (78, Z)]},
        'puff': {'scale': [(0, 1), (12, .97), (36, 1.22), (H, .90, 'i'), (52, 1.05), (64, .99), (78, 1)]},
        'flame': {'scale': [(0, 1), (9, .42), (14, .36), (17, 1.25, 'o'), (24, 1.08), (36, 1.12), (H, 1.22), (54, 1.0), (78, 1)]},
        'tongue1': {'rot': [(0, Z), (34, (-14, 0, 0)), (H, (6, 0, 0), 'i'), (56, Z), (78, Z)]},
        'tongue2': {'rot': [(0, Z), (34, (-20, 0, 0)), (H, (4, 0, 0), 'i'), (56, Z), (78, Z)]},
        'tongue3': {'rot': [(0, Z), (34, (-26, 0, 0)), (H, (-8, 0, 0), 'i'), (56, Z), (78, Z)]},
        'lid.L': {'rot': [(0, Z), (9, lid(34)), (15, lid(38)), (18, lid(-24), 'o'), (38, lid(-26)), (H, lid(48)), (50, lid(30)), (64, Z), (78, Z)]},
        'lure1': {'rot': [(0, Z), (12, (13, 0, 0)), (22, (6, 0, 0)), (34, (-20, 0, 0)), (38, (-23, 0, 0)), (H + 1, (16, 0, 0), 'i'), (50, (8, 0, 0)), (62, (-4, 0, 0)), (78, Z)]},
        'lure2': {'rot': [(0, Z), (12, (-7, 0, 0)), (34, (-13, 0, 0)), (38, (-15, 0, 0)), (H + 2, (14, 0, 0), 'i'), (54, (-5, 0, 0)), (78, Z)]},
        'lure3': {'rot': [(0, Z), (12, (-9, 0, 0)), (39, (-12, 0, 0)), (H + 3, (11, 0, 0), 'i'), (56, (-6, 0, 0)), (78, Z)]},
        'lure4': {'rot': [(0, Z), (12, (-9, 0, 0)), (39, (-7, 0, 0)), (H + 4, (9, 0, 0), 'i'), (58, (-5, 0, 0)), (78, Z)]},
        'pec1.L': {'rot': [(0, Z), (12, (0, 10, 18)), (32, (0, -26, 26)), (38, (0, -30, 32)), (H, (0, 6, -46), 'i'), (50, (0, 8, -42)), (62, (0, -4, 6)), (78, Z)]},
        'pec2.L': {'rot': [(0, Z), (12, (0, 12, 8)), (32, (0, -20, 10)), (38, (0, -24, 14)), (H + 1, (0, 10, -30), 'i'), (50, (0, 8, -26)), (64, Z), (78, Z)]},
        'pelvic1.L': {'rot': [(0, Z), (34, (20, -14, 0)), (H, (-24, 0, 0), 'i'), (58, (6, 0, 0)), (78, Z)]},
        'dors1': {'rot': [(0, Z), (34, (-10, 0, 0)), (H + 1, (10, 0, 0)), (60, Z), (78, Z)]},
        'dors2': {'rot': [(0, Z), (34, (-7, 0, 0)), (H + 2, (10, 0, 0)), (60, Z), (78, Z)]},
        **{f'tail{i + 1}': {'rot': [(0, Z), (34 + i, (0, 0, a_)), (H + i, (0, 0, b_)), (52 + 2 * i, (0, 0, c_)), (64 + 2 * i, Z), (78, Z)]} for i, (a_, b_, c_) in enumerate(((14, -16, 9), (16, -20, 11), (16, -24, 12), (14, -24, 12)))},
        **{f'ray{i}_1.L': {'rot': [(0, Z), (34, (0, -8 + i, (3.5 - i) * -5)), (38, (0, -10 + i, (3.5 - i) * -6)), (H + 1, (0, 14, (3.5 - i) * 5 - 8), 'i'), (52, (0, 8, -6)), (66, Z), (78, Z)]} for i in range(1, 7)},
        **{f'ray{i}_2.L': {'rot': [(0, Z), (34, (0, -14, 5)), (H + 2, (0, 22, -16), 'i'), (52, (0, 12, -8)), (66, Z), (78, Z)]} for i in range(1, 7)},
        # effects
        'fx_flare': {'scale': [(0, 0), (14, 0), (18, 1.05, 'o'), (22, .85), (29, 0)]},
        'fx_halo': {'scale': [(0, 0), (15, 0), (21, 1.0, 'o'), (30, 1.45, 'l'), (33, 0)]},
        'fx_mouth': {'scale': [(0, 0), (24, 0), (34, 1.0), (39, 1.35), (H, 0)]},
        'fx_in1': {'scale': [(0, 0), (22, 0), (26, 1.0, 'o'), (32, .80, 'l'), (40, .22, 'l'), (41, 0)], 'rot': spin(22, 60, (31, 130), (41, 290))},
        'fx_in2': {'scale': [(0, 0), (24, 0), (28, 1.05, 'o'), (34, .75, 'l'), (41, .20, 'l'), (42, 0)], 'rot': spin(24, 60, (32, 150), (42, 340))},
        'fx_in3': {'scale': [(0, 0), (26, 0), (30, 1.15, 'o'), (36, .80, 'l'), (41, .25, 'l'), (42, 0)], 'rot': spin(26, 60, (34, 170), (42, 350))},
        'fx_sip': {'scale': [(0, 0), (22, 0), (25, 1.35, 'o'), (40, .12, 'i'), (41, 0)], 'rot': spin(22, 60, (32, 100), (41, 230))},
        'fx_jawU': {'scale': [(0, 0), (30, 0), (36, 1, 'b'), (54, 1), (60, (1.15, 1.15, .02)), (61, 0)], 'rot': [(0, (-20, 0, 0)), (30, (-20, 0, 0)), (37, (-64, 0, 0), 'o'), (39, (-68, 0, 0)), (H, (2, 0, 0), 'i'), (45, (-3, 0, 0)), (48, (-13, 0, 0)), (51, (2, 0, 0), 'i'), (60, Z), (78, Z)]},
        'fx_jawL': {'scale': [(0, 0), (30, 0), (36, 1, 'b'), (54, 1), (60, (1.15, 1.15, .02)), (61, 0)], 'rot': [(0, (6, 0, 0)), (30, (6, 0, 0)), (37, (22, 0, 0), 'o'), (39, (23, 0, 0)), (H, (-2, 0, 0), 'i'), (45, (1, 0, 0)), (48, (6, 0, 0)), (51, (-2, 0, 0), 'i'), (60, Z), (78, Z)]},
        'fx_trail': {'scale': [(0, 0), (38, 0), (H, 1.05, 'o'), (45, 1), (49, (.05, 1.1, .05)), (50, 0)]},
        'fx_ring1': {'scale': [(0, 0), (41, 0), (52, 1.15, 'o'), (56, (1.25, 1.25, 1)), (58, 0)]},
        'fx_ring2': {'scale': [(0, 0), (41, 0), (49, 1.25, 'o'), (51, 0)]},
        'fx_ring3': {'scale': [(0, 0), (43, 0), (52, 1.25, 'o'), (55, 0)], 'rot': [(0, Z), (43, Z), (55, (0, 20, 50)), (78, Z)]},
        'fx_burst': {'scale': [(0, 0), (41, 0), (46, 1.0, 'o'), (52, 1.25), (54, 0)]},
        'fx_bub1': {'scale': [(0, 0), (H, 0), (49, .95, 'o'), (62, 1.05), (68, 0)], **grow(H, 68, 1.0)},
        'fx_bub2': {'scale': [(0, 0), (46, 0), (54, 1.0, 'o'), (66, 1.05), (72, 0)], **grow(46, 72, 1.3)},
    })
    a = Act(L, T)
    a.rot['needle'] = np.array([gauge_turn(float(track([(0, 0), (12, 20), (34, -95), (H, -150, 'i'), (48, -120), (52, -145), (66, 10), (78, 0)], f))) for f in range(L + 1)])
    f = np.arange(L + 1)
    sh = np.exp(-((f - 36) / 2.2) ** 2) * np.sin(f * 2.6)          # a shiver while the jaws are wide open
    a.r('body')[:, 1] += 1.6 * sh
    a.r('jaw')[:, 0] += 2.2 * sh
    swim(a, (2, 3, 4, 5), 3, .4, np.sin(np.pi * f / L))
    common(a)

    def way(i, f):
        """The pilot fish know what is coming: they bolt behind the tail, and creep back."""
        h = float(track([(0, 0), (14, 0), (26, 1), (54, 1), (76, 0), (78, 0)], f))
        hide = A((-1.0, .1, 1.1)[i], 2.35 + .25 * i, (1.5, 2.8, 1.9)[i]) + A(0, .55, .3) * float(track([(0, 0), (30, 1), (H, -.4), (60, 0), (78, 0)], f))
        jit = A(.05 * math.sin(f * .8 + i), .04 * math.sin(f * .6 + 2 * i), .06 * math.sin(f * .5 + i)) * math.sin(math.pi * f / L)
        turn = float(track([(0, 0), (14, 0), (18, (150, 30, 150)[i]), (26, (170, 20, 170)[i]), (32, 0), (78, 0)], f)) * (1, 1, -1)[i]
        return PILOT0[i], (hide - ORBIT(PILOT0[i])) * h + jit, turn
    shoal(a, way)
    a.extra = {15, 17, 39, 41, 43, 45, 47, 49, 51, 61}
    m.clip('attack', L, a.keys(), hit=H)


def defend():
    L, J = 66, 30
    pose = lambda v, back=.15: [(0, Z), (10, v, 'b'), (J - 1, v), (J + 2, tuple(np.asarray(v, float) * (1 + back))), (J + 8, v), (46, v), (58, tuple(np.asarray(v, float) * -.12)), (66, Z)]
    shell = lambda f0, f1: [(0, 0), (f0, 0), (f1, 1, 'b'), (J - 1, 1), (J + 2, (1.05, .90, .95), 'o'), (J + 6, (.98, 1.04, 1.02)), (J + 10, 1), (47, 1), (51, 1.08), (52, 0)]
    T = mirror_({
        'body': {'rot': [(0, Z), (5, (-6, 0, 0)), (11, (9, 0, 0)), (J - 1, (9, 0, 0)), (J + 2, (-7, 0, 5), 'o'), (J + 9, (8, 0, 0)), (47, (7, 0, 0)), (54, (-7, 0, 0)), (62, (1, 0, 0)), (66, Z)],
                 'loc': [(0, Z), (5, (0, -.05, .08)), (11, (0, .12, -.05)), (J - 1, (0, .10, -.02)), (J + 2, (0, .48, .04), 'o'), (J + 10, (0, .14, -.03)), (47, (0, .12, -.04)), (54, (0, .20, .06)), (66, Z)]},
        'skull': {'rot': pose((8, 0, 0))},
        'jaw': {'rot': [(0, Z), (5, (14, 0, 0)), (11, (-19, 0, 0)), (46, (-19, 0, 0)), (50, (10, 0, 0), 'o'), (57, (6, 0, 0)), (66, Z)]},
        'puff': {'scale': [(0, 1), (5, .95), (12, 1.34, 'b'), (J - 1, 1.32), (J + 2, 1.18, 'o'), (J + 7, 1.36), (46, 1.32), (57, .94), (66, 1)]},
        'flame': {'scale': [(0, 1), (10, .75), (J, .75), (J + 2, 1.25), (J + 10, .85), (60, 1), (66, 1)]},
        'lid.L': {'rot': [(0, Z), (9, lid(56)), (J - 2, lid(46)), (J + 1, lid(90)), (J + 9, lid(46)), (50, lid(20)), (62, Z), (66, Z)]},
        'lure1': {'rot': pose((-20, 0, 0))}, 'lure2': {'rot': pose((-10, 0, 0))}, 'lure3': {'rot': pose((3, 0, 0))}, 'lure4': {'rot': pose((9, 0, 0))}, 'lure5': {'rot': pose((9, 0, 0))},
        # The fins come up as two shields beside the jaw
        'pec1.L': {'rot': pose((0, -14, -30), .06), 'loc': pose((.24, -.32, .14), .06)}, 'pec2.L': {'rot': pose((-18, -10, -20), .06)},
        **{f'ray{i}_1.L': {'rot': pose((0, 4, (3.5 - i) * -3))} for i in range(1, 7)},
        **{f'ray{i}_2.L': {'rot': pose((0, 8, -4))} for i in range(1, 7)},
        'pelvic1.L': {'rot': pose((-22, 14, 0))},
        **{f'dors{i + 1}': {'rot': pose((v, 0, 0))} for i, v in enumerate((12, -3, -10, -14))},
        **{f'tail{i + 1}': {'rot': pose((0, 0, v))} for i, v in enumerate((14, 20, 24, 24))},
        # The armour slides forward over the cheeks
        'plate1.L': {'loc': pose((.20, -.34, -.06), .1), 'rot': pose((0, 0, -10), .1)},
        'plate2.L': {'loc': pose((.16, -.30, .02), .1), 'rot': pose((0, 0, -6), .1)},
        'hose.L': {'loc': pose((.10, -.12, .02), .1)},
        # effects
        'fx_dome': {'scale': shell(6, 13)},
        'fx_foam': {'scale': shell(7, 15), 'rot': [(0, (0, 0, -16)), (7, (0, 0, -16)), (52, (0, 0, 16), 'l'), (66, (0, 0, 16))]},
        'fx_dial1': {'scale': [(0, 0), (5, 0), (12, 1, 'b'), (48, 1), (55, (1.12, 1.12, 1)), (56, 0)], 'rot': [(0, (0, 0, -70)), (5, (0, 0, -70)), (20, (0, 0, -10), 'o'), (J - 1, Z), (J + 3, (0, 0, 40), 'o'), (55, (0, 0, 66)), (66, (0, 0, 66))]},
        'fx_dial2': {'scale': [(0, 0), (8, 0), (15, 1, 'b'), (47, 1), (53, (.6, .6, 1)), (54, 0)], 'rot': [(0, (0, 0, 80)), (8, (0, 0, 80)), (24, (0, 0, 10), 'o'), (J - 1, Z), (J + 4, (0, 0, -40), 'o'), (54, (0, 0, -75)), (66, (0, 0, -75))], 'loc': [(0, (0, 0, -1.2)), (8, (0, 0, -1.2)), (17, Z, 'o'), (47, Z), (54, (0, 0, -1.1)), (66, Z)]},
        'fx_gauge': {'scale': [(0, 0), (9, 0), (16, 1, 'b'), (J - 1, 1), (J + 1, 1.22, 'o'), (J + 6, 1), (45, 1), (50, 0)]},
        'fx_up1': {'scale': [(0, 0), (10, 0), (16, 1, 'o'), (44, 1), (50, 0)], 'loc': [(0, (0, 0, -.7)), (10, (0, 0, -.7)), (50, (0, 0, .6), 'l'), (66, (0, 0, .6))], 'rot': [(0, Z), (10, Z), (50, (0, 0, 70), 'l'), (66, (0, 0, 70))]},
        'fx_up2': {'scale': [(0, 0), (16, 0), (22, 1, 'o'), (48, 1), (54, 0)], 'loc': [(0, (0, 0, -.8)), (16, (0, 0, -.8)), (54, (0, 0, .7), 'l'), (66, (0, 0, .7))], 'rot': [(0, Z), (16, Z), (54, (0, 0, -80), 'l'), (66, (0, 0, -80))]},
        'fx_hit1': {'scale': [(0, 0), (J - 1, 0), (J + 5, 1.15, 'o'), (J + 9, 1.35), (J + 10, 0)]},
        'fx_hit2': {'scale': [(0, 0), (J + 1, 0), (J + 9, 1.05, 'o'), (J + 13, 1.2), (J + 14, 0)]},
        'fx_pop': {'scale': [(0, 0), (50, 0), (51, 1.0), (58, 1.35, 'o'), (60, 0)]},
        'fx_exh1': {'scale': [(0, 0), (47, 0), (55, 1.0, 'o'), (60, 1.1), (64, 0)], 'loc': [(0, Z), (47, Z), (64, (0, -.5, .7), 'l'), (66, (0, -.5, .7))]},
        'fx_exh2': {'scale': [(0, 0), (50, 0), (58, 1.0, 'o'), (62, 1.05), (65, 0)], 'loc': [(0, Z), (50, Z), (65, (0, -.3, .9), 'l'), (66, (0, -.3, .9))]},
    })
    a = Act(L, T)
    a.rot['needle'] = np.array([gauge_turn(float(track([(0, 0), (12, -70), (J - 1, -80), (J + 2, -170, 'o'), (J + 8, -120), (J + 12, -140), (46, -90), (60, 8), (66, 0)], f))) for f in range(L + 1)])
    a.rot['fx_needle'] = np.array([euler(GAUGE_N, float(track([(0, 130), (9, 130), (18, 40, 'b'), (J - 1, 20), (J + 2, -110, 'o'), (J + 6, -80), (J + 9, -100), (J + 12, -90), (66, -90)], f))) for f in range(L + 1)])
    a.sc['fx_needle'] = [1.0 if 9 <= f <= 50 else 0.0 for f in range(L + 1)]
    swim(a, (3, 4, 5, 6), 3, .3, np.sin(np.pi * np.arange(L + 1) / L))
    common(a)

    def way(i, f):
        """The little ones huddle inside the dome, close to the lantern."""
        h = float(track([(0, 0), (11, 1), (48, 1), (64, 0), (66, 0)], f))
        c = 2 * math.pi * (i / 3 + f / L)
        hide = A(1.35 * math.sin(c), -.9 - 1.0 * math.cos(c), 2.75 + .2 * math.sin(3 * c))
        h0 = np.array(heading(PILOT0[i]) @ Vector((0, -1, 0)))
        turn = math.degrees(math.atan2(math.cos(c), -math.sin(c)) - math.atan2(h0[0], -h0[1]))
        return PILOT0[i], (hide - ORBIT(PILOT0[i])) * h, ((turn + 180) % 360 - 180) * float(track([(0, 0), (9, 1), (50, 1), (64, 0), (66, 0)], f))
    shoal(a, way)
    a.extra = {J - 1, J + 1, J + 3, J + 5, 7, 9, 11, 13, 51, 53}
    m.clip('defend', L, a.keys(), guard=(13, 47))


def summon():
    """It lies in the dark with its lamp out. The lamp flares, the eyes open, the great mouth roars."""
    L = 60
    P = lambda v0, v1, v2=Z: [(0, v0), (13, v0), (24, v1, 'o'), (38, v1), (52, v2), (L, v2)]
    T = mirror_({
        'body': {'rot': [(0, (15, 0, 6)), (13, (16, 0, 6)), (20, (4, 0, 2)), (27, (-17, 0, -3), 'o'), (38, (-15, 0, 3)), (47, (4, 0, 0)), (L, Z)],
                 'loc': [(0, (0, .25, -.26)), (13, (0, .27, -.28)), (27, (0, .10, .34), 'o'), (38, (0, -.18, .30)), (48, (0, -.05, -.05)), (L, Z)]},
        'skull': {'rot': [(0, (6, 0, 0)), (14, (7, 0, 0)), (26, (-26, 0, 0), 'o'), (38, (-24, 0, 0)), (46, (4, 0, 0), 'i'), (54, Z), (L, Z)]},
        'jaw': {'rot': [(0, (-19, 0, 0)), (14, (-20, 0, 0)), (26, (46, 0, 0), 'o'), (30, (50, 0, 0)), (34, (46, 0, 0)), (38, (49, 0, 0)), (46, (-20, 0, 0), 'i'), (54, (-2, 0, 0)), (L, Z)]},
        'puff': {'scale': [(0, .97), (14, .96), (27, 1.18, 'o'), (38, 1.14), (46, .97), (L, 1)]},
        'flame': {'scale': [(0, .12), (8, .12), (12, 1.35, 'o'), (18, 1.05), (38, 1.15), (L, 1)]},
        'tongue1': {'rot': P(Z, (-14, 0, 0))}, 'tongue2': {'rot': P(Z, (-20, 0, 0))}, 'tongue3': {'rot': P(Z, (-24, 0, 0))},
        'lid.L': {'rot': [(0, lid(88)), (12, lid(88)), (17, lid(-22), 'o'), (38, lid(-20)), (50, Z), (L, Z)]},
        'lure1': {'rot': P((12, 0, 0), (-20, 0, 0))}, 'lure2': {'rot': P((8, 0, 0), (-12, 0, 0))}, 'lure3': {'rot': P((6, 0, 0), (-10, 0, 0))},
        'pec1.L': {'rot': P((0, 16, -34), (0, -26, 24))}, 'pec2.L': {'rot': P((0, 14, -24), (0, -20, 10))},
        'pelvic1.L': {'rot': P((-16, 8, 0), (18, -12, 0))},
        **{f'dors{i + 1}': {'rot': P((v, 0, 0), (-v * .5, 0, 0))} for i, v in enumerate((26, 20, 16, 12))},
        **{f'tail{i + 1}': {'rot': P((0, 0, 12), (0, 0, -12))} for i in range(4)},
        **{f'ray{i}_1.L': {'rot': P((0, 8, (3.5 - i) * 6), (0, -8, (3.5 - i) * -5))} for i in range(1, 7)},
        'fx_flare': {'scale': [(0, 0), (8, 0), (13, 1.05, 'o'), (17, .8), (24, 0)]},
        'fx_halo': {'scale': [(0, 0), (9, 0), (16, 1.0, 'o'), (24, 1.5, 'l'), (28, 0)]},
        'fx_mouth': {'scale': [(0, 0), (18, 0), (26, 1.1), (37, 1.0), (43, 0)]},
    })
    a = Act(L, T)
    a.rot['needle'] = np.array([gauge_turn(float(track([(0, 120), (10, 120), (26, -120, 'o'), (38, -95), (L, 0)], f))) for f in range(L + 1)])
    swim(a, (4, 6, 8, 9), 2, .6, np.sin(np.pi * np.arange(L + 1) / L))
    common(a)
    shoal(a, lambda i, f: (PILOT0[i] - .10 * (1 - float(smoothstep(f, 0, 50))), A(0, 0, -.35) * (1 - float(smoothstep(f, 8, 40))), 0))
    w = smoothstep(np.arange(L + 1), L - 16, L)
    for q, rest in (('rot', Z), ('loc', Z), ('sc', 1.0)):           # land exactly in the first pose of the idle
        D = getattr(a, q)
        for b in set(D) | set(IDLE0[q]):
            if b.startswith('fx_'):
                continue
            v = np.array(D[b], float) if b in D else np.tile(np.asarray(rest, float), (L + 1, 1)) if q != 'sc' else np.ones(L + 1)
            e = IDLE0[q].get(b, np.asarray(rest, float)) - v[L]
            v = v + (w[:, None] * e if v.ndim == 2 else w * e)
            D[b] = v if q != 'sc' else list(v)
    a.extra = {9, 11, 13, 15, 17}
    m.clip('summon', L, a.keys())


idle()
summon()
attack()
defend()

if __name__ == '__main__':
    m.finish(ao=.42, ao_tint='#3a5a90', ao_dist=.4, card=dict(clip='attack', frame=34, yaw=30, pitch=14, zoom=1.27, shift=(-.04, -.05)))
