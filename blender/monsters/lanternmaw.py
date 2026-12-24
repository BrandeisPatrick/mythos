"""Lanternmaw, Trench Warden: a floating deep-sea anglerfish in riveted diver's armour.

The flesh (trunk, jaw, cheeks and the inside of the mouth) is one signed distance field, meshed once, so that the skin runs
unbroken over the hinge of the jaw. Everything that sits on it (armour, teeth, warts, barnacles) is placed by ray casting on
the same field, and rides on the skin weights of the spot where it stands.
"""
import hashlib
import os
import sys
import tempfile
import time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *


class Fish(Monster):
    """Monster with one more kind of skinning: ('custom', names, matrix of vertices x names)."""

    def _weights(s, g):
        if g.w[0] == 'custom':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)

    def add(s, g, *a, **k):
        out = super().add(g, *a, **k)
        if '--count' in sys.argv:
            fr = sys._getframe(1)
            n = sum(len(q) - 2 for q in g.f)
            for key in (fr.f_code.co_name, f'{fr.f_code.co_name}:{fr.f_lineno}'):
                COUNT[key] = COUNT.get(key, 0) + n
        return out

    def finish(s, **kw):
        """The script is written in handy units; the monster is K times that size."""
        for n, k in sorted(COUNT.items(), key=lambda q: -q[1])[:60]:
            print(f'{k:7d} {n}')
        for g in s.parts:
            g.v = g.v * K
        s.bones = {n: (h * K, t * K, p) for n, (h, t, p) in s.bones.items()}
        for pose in [s._stance] + [p for c in s.clips.values() for p in c['keys'].values()]:
            for k in pose.values():
                if 'loc' in k:
                    k['loc'] = tuple(K * q for q in k['loc'])
        super().finish(**kw)


K, COUNT = .92, {}
m = Fish('lanternmaw', 'Lanternmaw, Trench Warden', deck='Fish', attribute='WATER', type='Fish', level=5, atk=2200,
         defense=1800, accent='#ffcf5a', range='ranged',
         lore='It ate the ship, then the divers who came looking for the ship, and wears what it could not chew. '
              'Down where the charts stop, a lamp still swings, and something patient is holding it up for you.')

WINE, CHAR, VIOLET, ROSE = '#84304a', '#2c1c38', '#4a2b5c', '#b84a5e'
PALE, PALE_D = '#e3c4b0', '#a86a74'
LIP, GUM, MAW = '#a03a4e', '#d0586a', '#3d0d22'
BRASS, BRASS_L, BRASS_D, VERD = '#c98f3a', '#ffdf8a', '#6e4420', '#3f9c8c'
IRON, IRON_D, RUST, RUST_L = '#6a5a62', '#352b36', '#a4481e', '#e07a34'
GOLD, CORE, CYAN, CYAN_L = '#ffb52e', '#fff3c4', '#1fd6cf', '#c8fff4'
IVORY = '#fff2d6'
rs = np.random.RandomState(11)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
A = lambda *q: np.array(q, float)


def mix(a, b, t):
    """Like the kit's mix, but either colour may also be an array with one colour per vertex."""
    t = np.asarray(t, float)
    t = t[..., None] if t.ndim else t
    return rgb_(a) * (1 - t) + rgb_(b) * t


rgb_ = lambda c: rgb(c) if isinstance(c, str) else np.asarray(c, float)

_tint = Geo.tint
Geo.tint = lambda s, c, mask: _tint(s, c, np.full(len(s.v), float(mask)) if np.isscalar(mask) else mask)

# ---------------------------------------------------------------- the flesh as a distance field
_LAT = np.random.RandomState(3).rand(32, 32, 32) * 2 - 1


def vn(p, s=1.0, seed=0):
    """Smooth value noise, -1..1, for an array of points."""
    q = np.asarray(p, float) * s + seed * 13.37
    i = np.floor(q).astype(int)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * _LAT[(i[:, 0] + dx) & 31, (i[:, 1] + dy) & 31, (i[:, 2] + dz) & 31]
    return out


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
LU = spline([(0, -1.18, 2.17), (.32, -1.14, 2.15), (.62, -.99, 2.05), (.82, -.73, 1.84), (.90, -.46, 1.58), (.87, -.28, 1.38)], 3)
LD = spline([(0, -1.72, 1.52), (.36, -1.66, 1.46), (.70, -1.43, 1.32), (.92, -1.05, 1.20), (.99, -.66, 1.18), (.94, -.40, 1.26), (.87, -.28, 1.38)], 3)
HINGE = A(0, -.16, 1.36)
EYE = A(.50, -1.035, 2.435)
EYE_N = unit((.55, -.82, .16))
GILL = [np.array([(.17 + .135 * i + .10 * math.sin(math.pi * t) + .03 * i * t, 2.00 - .02 * i - (.70 - .05 * i) * t) for t in np.linspace(0, 1, 7)])
        for i in range(4)]                       # side view (y, z)
_open = np.vstack([LU[:, 1:], LD[-2::-1, 1:]])
WARTS = []


def solid(P):
    trunk = ell(P, (0, .02, 1.68), (.86, 1.02, .97))
    hump = ell(P, (0, .17, 2.20), (.60, .80, .70))
    fore = ell(P, (0, -.55, 2.38), (.70, .64, .40))
    tail = pipe(P * (1.45, 1, 1), [(0, .45, 1.72), (0, .92, 1.76), (0, 1.26, 1.84), (0, 1.48, 1.88)], [.62, .40, .21, .14])
    cheek = ell(P, (.66, -.16, 1.48), (.38, .46, .50))
    face = ell(P, (0, -.48, 1.90), (.93, .70, .50))
    d = smin(smin(smin(trunk, hump, .25), face, .15), fore, .16)
    d = smin(smin(d, tail, .22), cheek, .12)
    bowl = smax(ell(P, (0, -.90, 1.08), (.99, .88, .45)), P[:, 2] - 1.24 + .30 * (P[:, 1] + .9), .05)
    chin = ell(P, (0, -1.43, 1.12), (.52, .35, .40))
    return smin(d, smin(bowl, chin, .15), .12)


def cut(P):
    c = smin(ell(P, (0, -.74, 1.70), (.76, .72, .40)), ell(P, (0, -.95, 1.28), (.85, .63, .34)), .10)
    c = smin(c, pipe(P, [(0, -.5, 1.55), (0, -.1, 1.52), (0, .30, 1.50)], [.52, .36, .20]), .12)
    return np.minimum(c, poly2(P[:, 1:], _open))


def F(p, fine=True):
    """The flesh. fine=False leaves out folds and pits, to lay armour on."""
    p = np.asarray(p, float)
    P = p * (1, 1, 1)
    P[:, 0] = np.abs(P[:, 0])
    base = solid(P)
    lips = np.minimum(pipe(P, LU, .078), pipe(P, LD, np.linspace(.105, .085, len(LD)))) - .018 * vn(p, 8) - .012 * vn(p, 17, 2)
    lips = np.minimum(lips, pipe(P, LU * (.985, 1, 1) + (0, .075, .115), .105))      # upper jaw bone behind the lip
    d = smin(smax(base, -cut(P), .05), lips, .06)
    if not fine:
        return d
    x, y, z = P.T
    d = d - .022 * vn(p, 2.6)
    # Second roll of flesh behind each lip
    roll = np.minimum(pipe(P, LU[:-2] * (1.03, .95, 1) + (0, 0, .17), .05), pipe(P, LD[:-3] * (1.02, .97, 1) + (0, .02, -.19), .055))
    d = smin(d, roll, .05)
    # Eyes: a pit, a swollen rim, a heavy brow fold and three bags below
    e = P - EYE
    h = e @ EYE_N
    q = e - h[:, None] * EYE_N
    r = np.linalg.norm(q, axis=1)
    R_ = unit(np.cross((0, 0, 1), EYE_N))
    ang = np.arctan2(q @ np.cross(EYE_N, R_), q @ R_)          # 0 = towards the ear, 90 = up
    near = np.abs(h) < .25
    for rr, w, lo, hi in ((.165, .036, -9, 9), (.235, .030, -3.4, .35), (.300, .028, -3.1, .1), (.365, .024, -2.8, -.3)):
        keep = 1 if lo < -8 else smoothstep(ang, lo, lo + .5) * smoothstep(-ang, -hi, -hi + .5)
        t = np.hypot(r - rr * (1 + .06 * np.sin(3 * ang + rr * 40)), np.minimum(np.abs(d + .0), .2)) - w * keep
        d = np.where(near & (keep > .02 if not np.isscalar(keep) else near), smin(d, t, .03), d)
    d = smax(d, -(np.linalg.norm(e - EYE_N * .045, axis=1) - .125), .03)
    # Gill slits
    for i, g in enumerate(GILL):
        t = pipe(np.column_stack([np.zeros(len(P)), y, z]), np.column_stack([np.zeros(7), g]), .030 * np.sin(np.linspace(.35, 2.8, 7)))
        t = np.where(x > .3, t, 1)
        d = smin(d, np.maximum(np.abs(t - .035) - .02, np.abs(d) - .012), .03)          # puffed rims
        d = smax(d, -np.maximum(t, -base - .10), .025)
    # Pleats under the chin, folds round the trunk
    under = smoothstep(-z, -1.22, -1.0) * smoothstep(-y, -.25, .1)
    d = d + under * .034 * (np.abs(np.sin(np.pi * (x + .02 * vn(p, 5)) / .135)) ** .6 * -1 + .75)
    fold = smoothstep(y, .1, .45) * smoothstep(-z, -2.5, -2.3) * smoothstep(z, .9, 1.4)
    w = np.sin(2 * np.pi * (y + .10 * vn(p, 2.2, 5) + .10 * z) / .19)
    d = d - fold * .016 * w
    for c, r_ in WARTS:
        near = np.abs(p[:, 0] - c[0]) < .15
        if near.any():
            d[near] = smin(d[near], np.linalg.norm(p[near] - c, axis=1) - r_, .035)
    return d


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
BOX = (-1.22, -2.00, .48), (1.22, 1.72, 3.02)
_src = open(os.path.abspath(__file__)).read()                     # meshing the field is slow: keep it while the field is unchanged
_npz = os.path.join(tempfile.gettempdir(), 'lanternmaw_%s.npz' % hashlib.md5(_src[_src.index('_LAT ='):_src.index('class Shell')].encode()).hexdigest()[:12])
if not os.path.exists(_npz):
    np.savez(_npz, *nets(F, *BOX, .027), *nets(lambda p, fine=True: F(p, False), *BOX, .045))
with np.load(_npz) as _z:
    SKIN_V, SKIN_F, *_s = [_z[k] for k in _z.files]
ROUGH = Shell(SKIN_V, SKIN_F)      # the flesh as it is
SLICK = Shell(*_s)                 # without folds and pits, to lay armour on


def cast(o, d, fine=True):
    return (ROUGH if fine else SLICK).cast(o, d)


print(f'field {time.time() - _t:.1f} s, {len(SKIN_F)} quads')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, .10, 1.65), (0, .10, 2.0), 'root')
m.bone('skull', (0, .15, 1.65), (0, -.9, 2.1), 'body')
m.bone('jaw', HINGE, (0, -1.5, 1.15), 'body')
m.bone('puff', (0, .12, 1.55), (0, .12, 1.95), 'body')
TJ = [(0, .68, 1.74), (0, .92, 1.76), (0, 1.14, 1.80), (0, 1.36, 1.86), (0, 1.60, 1.90)]
m.chain('tail', TJ, 'body')
LURE = [(0, -.80, 2.76), (0, -.90, 3.08), (0, -1.13, 3.34), (0, -1.46, 3.47), (0, -1.80, 3.43), (0, -2.06, 3.26), (0, -2.17, 3.04)]
HANG = A(0, -2.17, 3.02)
LURES = m.chain('lure', LURE, 'skull')
m.bone('lantern', HANG, HANG - (0, 0, .5), LURES[-1])
m.bone('flame', HANG - (0, 0, .50), HANG - (0, 0, .30), 'lantern')
m.chain('tongue', [(0, -.42, 1.16), (0, -.82, 1.17), (0, -1.22, 1.24), (0, -1.50, 1.36)], 'jaw')
m.bone('lid.L', EYE, EYE + (.12, .08, 0), 'skull')
# Fins
PEC = [A(.80, .30, 1.06), A(1.14, .20, .90), A(1.38, -.06, 1.00)]
m.chain('pec', PEC, 'body', '.L')
FING = [A(.02, -.66, .46), A(.42, -.68, .46), A(.80, -.40, .34), A(.98, .04, .14), A(.86, .46, -.08), A(.46, .66, -.28)]
for i, q in enumerate(FING):
    m.chain(f'ray{i + 1}_', [PEC[2], PEC[2] + q * .45, PEC[2] + q], 'pec2.L', '.L')
m.chain('pelvic', [(.42, .42, .84), (.62, .66, .64), (.74, .98, .56)], 'body', '.L')
DORS = [(0, .02, 2.86), (0, .30, 2.86), (0, .56, 2.70), (0, .80, 2.44)]
DTIP = [(0, .06, 3.46), (0, .52, 3.40), (0, .92, 3.12), (0, 1.16, 2.74)]
for i, (a, b) in enumerate(zip(DORS, DTIP)):
    m.bone(f'dors{i + 1}', a, b, 'body')
m.bone('soft', (0, 1.06, 2.02), (0, 1.32, 2.36), 'tail2')
m.bone('anal', (0, 1.02, 1.46), (0, 1.30, 1.14), 'tail2')
TT = A(0, 1.56, 1.89)
ROLL = math.sin(math.radians(38)), math.cos(math.radians(38))
m.chain('tfA', [TT, TT + (.38 * ROLL[0], .34, .38 * ROLL[1]), TT + (.95 * ROLL[0], .70, .95 * ROLL[1])], 'tail4')
m.chain('tfB', [TT, TT - (.36 * ROLL[0], -.34, .36 * ROLL[1]), TT - (.90 * ROLL[0], -.64, .90 * ROLL[1])], 'tail4')
# Armour, wreckage
for sd, k in ((1, 'L'), (-1, 'R')):
    m.bone(f'plate1_{k}', (sd * .60, .15, 2.36), (sd * .60, .15, 2.62), 'body')
    m.bone(f'plate2_{k}', (sd * .72, .86, 1.95), (sd * .72, .86, 2.2), 'body')
    m.bone(f'plate3_{k}', (sd * .72, .80, 1.35), (sd * .72, .80, 1.6), 'body')
HOSE_L = [(.88, -.24, 2.40), (1.10, -.30, 2.24), (1.24, -.24, 1.98), (1.25, -.02, 1.74), (1.20, .26, 1.60)]
HOSE_R = [(-.72, -.30, 2.56), (-.96, -.14, 2.62), (-1.10, .12, 2.46), (-1.12, .34, 2.20)]
m.chain('hoseL', HOSE_L, 'skull')
m.chain('hoseR', HOSE_R, 'skull')
m.bone('keys.L', PEC[1] * .28 + PEC[2] * .72 + (0, -.02, -.19), PEC[1] * .28 + PEC[2] * .72 + (0, -.02, -.5), 'pec2.L')
m.bone('needle', (0, 0, 2.7), (0, 0, 2.8), 'skull')            # moved to the gauge below
HOOK = A(.60, -1.60, 1.40)
CHAIN = [HOOK, HOOK + (.03, -.10, -.14), HOOK + (.03, -.10, -.28), HOOK + (.03, -.10, -.42)]
m.chain('chain', CHAIN, 'jaw')
m.bone('anchor', CHAIN[-1], CHAIN[-1] - (0, 0, .5), 'chain3')
ORBIT = lambda q: A(1.86 * math.sin(2 * math.pi * q), -.35 - 2.15 * math.cos(2 * math.pi * q), 2.36 - .64 * math.cos(2 * math.pi * q))
PILOT0 = [.055, .055 + 1 / 3, .055 + 2 / 3]


def heading(q):
    """Which way a pilot fish looks at the point q of the orbit."""
    t = unit(ORBIT(q + .004) - ORBIT(q - .004))
    return Matrix.Rotation(math.atan2(t[0], -t[1]), 3, 'Z') @ Matrix.Rotation(-math.asin(t[2]), 3, 'X')


for i, q in enumerate(PILOT0):
    d = np.array(heading(q) @ Vector((0, 1, 0)))
    m.bone(f'pilot{i + 1}', ORBIT(q), ORBIT(q) + d * .10, 'root')
    m.bone(f'ptail{i + 1}', ORBIT(q) + d * .10, ORBIT(q) + d * .30, f'pilot{i + 1}')
ROPE = [(.66, 1.10, 3.02), (.80, 1.26, 2.80), (.86, 1.38, 2.52), (.84, 1.50, 2.22)]
m.chain('rope', ROPE, 'body')
m.chain('weedA', [(-.62, .98, 3.05), (-.70, 1.08, 2.74), (-.78, 1.24, 2.40)], 'body')
m.chain('weedB', [(-.52, -1.52, .92), (-.54, -1.58, .66), (-.52, -1.56, .38)], 'jaw')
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


def on_dir(d, c=(0, 0, 1.75), fine=True):
    """The point of the skin in direction d from the middle of the body, and its normal."""
    d = unit(d)
    q, n = cast(A(*c) + d * 2.4, -d, fine)
    return q[0], n[0]


def flesh():
    g = Geo(SKIN_V, SKIN_F, sharp=180)
    g.decimate(19500)
    v, n = g.v, g.normals()
    P = v * (1, 1, 1)
    P[:, 0] = np.abs(P[:, 0])
    x, y, z = P.T
    g.paint(WINE)
    back = smoothstep(z + .25 * n[:, 2], 1.55, 2.35)
    g.tint(VIOLET, back * .75).tint(CHAR, smoothstep(z + .3 * n[:, 2] + .16 * vn(v, 3), 2.2, 2.9) * .55)
    g.tint('#7a5a9c', smoothstep(vn(v, 3.2, 15), .1, .5) * smoothstep(n[:, 2], .3, .8) * .45)
    belly = smoothstep(-(z + .25 * n[:, 2]) + .10 * vn(v, 4, 2), -1.30, -.85)
    g.tint(PALE, belly * .92)
    spots = smoothstep(vn(v, 9, 4) + .4 * vn(v, 20, 1), .25, .45)
    g.tint(PALE_D, belly * spots * .8).tint(CHAR, (1 - belly) * smoothstep(vn(v, 6, 8), .15, .4) * .55)
    g.tint(ROSE, (1 - belly) * smoothstep(vn(v, 5, 9), .3, .55) * .35)
    lips = np.minimum(pipe(P, LU, .10), pipe(P, LD, .13))
    lip = smoothstep(-lips, -.05, .0)
    g.tint(LIP, lip * .6 * (.55 + .45 * vn(v, 7, 6))).tint(CHAR, lip * smoothstep(vn(v, 5, 12), .1, .5) * .6)
    c = cut(P)
    inside = smoothstep(-c, -.05, -.01) * smoothstep(lips, .0, .05)
    g.tint(GUM, inside)
    g.tint(MAW, inside * smoothstep(y, -.95, -.35))
    e = np.linalg.norm(P - EYE, axis=1)
    g.tint(CHAR, (1 - smoothstep(e, .12, .30)) * .8).tint('#120a18', (1 - smoothstep(e, .10, .155)))
    m.add(ride(g))


flesh()


# ---------------------------------------------------------------- mouth
def lip_at(C, t, sd=1):
    k = np.clip(t, 0, 1) * (len(C) - 1)
    return np.array([np.interp(k, range(len(C)), C[:, i]) for i in range(3)]) * (sd, 1, 1)


def tooth(o, d, l, r, seed, brass=False, stump=False):
    """A crooked glass needle with a swollen collar of gum."""
    q = np.random.RandomState(seed)
    d = unit(d)
    a = unit(np.cross(d, (.2, 1, .1)))
    b = np.cross(d, a)
    k = q.uniform(-.09, .09, 4)
    p = [o - d * .05, o + d * l * .34 + (a * k[0] + b * k[1]) * l, o + d * l * .68 + (a * k[2] + b * k[3]) * l, o + d * l]
    g = tube(p, [r * 1.15, r * .92, r * .58, 0], sides=6 if l > .24 else 5, res=2 if l > .24 else 1, cap='none', sharp=70)
    if stump:
        g = tube([p[0], o + d * l * .2, o + d * l * .42], [r * 1.15, r, r * .8], sides=6, res=1, cap='flat', sharp=30)
    h = (g.v - o) @ d / l
    g.col[:, :3] = mix(mix('#8a4a2e', '#f1dca8', smoothstep(h, .0, .28)), '#ddfff2', smoothstep(h, .4, .95))
    if stump:
        g.tint('#c9a070', smoothstep(h, .3, .42))
    g.use('bone').surface('growth', .8)
    c = forge._stitch([np.stack([np.cos(q_) * k_ * r, np.sin(q_) * k_ * r, np.full(6, z_)], 1) for k_, z_ in ((2.1, -.03), (1.7, .03), (.8, .05))
                       for q_ in [np.linspace(0, 2 * np.pi, 6, endpoint=False)]], False, 180).aim(o, d)
    c.paint(GUM).tint('#ffa9a0', smoothstep((c.v - o) @ d, .01, .045) * .7)
    g.col[:, :3] *= 1.35                                   # the shading below darkens a crowded mouth
    out = [ride(g, o), ride(c.use('skin'), o)]
    if brass:
        cap = tube([o + d * l * .02, o + d * l * .34 + (a * k[0] + b * k[1]) * l, o + d * l * .46 + (a * k[0] + b * k[1]) * l],
                   [r * 1.35, r * 1.2, r * .95], sides=8, res=2, cap='flat', sharp=30).paint(BRASS).tint(BRASS_L, .3)
        out.append(ride(cap.use('metal'), o))
    return out


def teeth():
    needles, gums, caps = [], [], []
    n = 0

    def put(o, d, l, r, **kw):
        nonlocal n
        n += 1
        q = tooth(o, d, l, r, n * 7 + 1, **kw)
        needles.append(q[0]), gums.append(q[1]), caps.extend(q[2:])
    for sd in (1, -1):
        for i, (t, l) in enumerate(zip((.05, .15, .25, .36, .46, .56, .66, .77, .87), (.33, .47, .28, .43, .25, .36, .22, .25, .15))):
            t += rs.uniform(-.015, .015)
            o = lip_at(LU, t, sd) * (.97, .985, 1) + (0, .02, -.055)
            put(o, (.10 * sd * rs.uniform(-.5, 1), rs.uniform(-.18, .12), -1), l * rs.uniform(.92, 1.08), .021 + .040 * l,
                stump=sd < 0 and i == 4)
        for i, (t, l) in enumerate(zip((.04, .13, .22, .31, .40, .49, .58, .67, .77, .87), (.44, .58, .33, .55, .31, .44, .27, .33, .22, .15))):
            t += rs.uniform(-.012, .012)
            o = lip_at(LD, t, sd) * (.985, .99, 1) + (0, .02, .075)
            put(o, (.20 * sd * t + rs.uniform(-.06, .06), rs.uniform(-.12, .10) - .06, 1), l * rs.uniform(.92, 1.08), .021 + .040 * l,
                brass=sd < 0 and i == 3)
        # Inner rows: shorter, leaning back towards the throat
        for i, t in enumerate(np.linspace(.09, .80, 8)):
            o = lip_at(LU, t, sd) * (.87, .90, 1) + (0, .03, -.03)
            put(o, (-.22 * sd, .30, -1), rs.uniform(.13, .24) * (1.1 - .5 * t), .021)
            o = lip_at(LD, t, sd) * (.86, .92, 1) + (0, .02, .03)
            put(o, (-.25 * sd, .32, 1), rs.uniform(.14, .26) * (1.1 - .5 * t), .021)
        for i, t in enumerate(np.linspace(.12, .60, 4)):
            o = lip_at(LD, t, sd) * (.72, .84, 1) + (0, .02, -.07)
            put(o, (-.2 * sd, .5, 1), rs.uniform(.10, .15), .017)
    m.add(merge(needles))
    m.add(merge(gums))
    m.add(merge(caps, 'metal'))
    # Gum ridges the rows grow from
    out = []
    for C, k, off in ((LU, (.90, .93, 1), (0, .02, .0)), (LD, (.89, .94, 1), (0, .02, .0))):
        pts = np.array([lip_at(C, t) * k + off for t in np.linspace(.0, .90, 12)])
        for sd in (1, -1):
            r = [.062 * (1 + .28 * (-1) ** i) for i in range(12)]
            g = tube(pts * (sd, 1, 1), r, sides=7, res=2, sharp=180).paint(GUM).mottle('#8e2742', 9, .7, 3)
            out.append(ride(g))
    m.add(merge(out))
    # Tongue
    T = [(0, -.28, 1.12), (0, -.50, 1.13), (0, -.82, 1.13), (0, -1.12, 1.17), (0, -1.34, 1.27), (0, -1.47, 1.40), (.02, -1.52, 1.50)]
    a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    sec = np.stack([np.cos(a), np.sin(a) * .9 - .38 * np.exp(-(np.cos(a) / .16) ** 2) * (np.sin(a) > 0)], 1)
    g = tube(T, [(.30, .10), (.36, .115), (.36, .11), (.30, .095), (.22, .075), (.13, .055), (.03, .02)], section=sec, res=4, sharp=180)
    g.grad('#8f2f52', '#ff8e92', 'y', -.55, -1.45).mottle('#7d2348', 11, .5, 2)
    g.displace(.012, 14, 4)
    g.tint('#ff7a1e', smoothstep(g.v[:, 1], -1.15, -.45) * .85).tint(GOLD, smoothstep(g.v[:, 1], -.75, -.30) * .6)
    m.add(g.use('skin'), bones=['tongue1', 'tongue2', 'tongue3'], power=4)
    # Taste buds
    out = []
    for i in range(34):
        y = rs.uniform(-1.36, -.55)
        x = rs.uniform(.05, .26) * rs.choice([-1, 1]) * np.interp(-y, [.5, 1.1, 1.36], [1.1, .95, .6])
        z = np.interp(-y, [.5, .82, 1.12, 1.34, 1.47], [1.225, 1.225, 1.25, 1.33, 1.44]) - .22 * x * x / .1 * .5
        out.append(ball((.019, .019, .016), 6, 4).move(x, y, z).paint('#ffb0a4').skin(['tongue1', 'tongue2', 'tongue3'], 4))
    g = merge(out, 'skin')
    m.add(g, bones=['tongue1', 'tongue2', 'tongue3'], power=4)
    # Gullet: pleated rings that glow brighter the deeper they lie, and a ring of throat teeth
    k = 40
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    pl = 1 + .10 * np.cos(10 * a)
    rings = []
    for y, r, z in ((-.30, .47, 1.52), (-.20, .41, 1.52), (-.16, .43, 1.52), (-.06, .33, 1.51), (-.02, .35, 1.51), (.08, .24, 1.50), (.12, .26, 1.50), (.22, .14, 1.50), (.30, .05, 1.50)):
        rings.append(np.stack([np.cos(a) * r * pl, np.full(k, y), z + np.sin(a) * r * pl], 1))
    g = forge._stitch(rings, False, 180)
    if g.normals()[k // 4][2] > 0:
        g.f = [q[::-1] for q in g.f]
    y = g.v[:, 1]
    bump = np.tile(np.array([.55, .3, 1, .4, 1, .5, 1, .8, 1])[:, None], (1, k)).ravel()
    c = mix(mix(MAW, '#c2331e', smoothstep(y, -.30, -.10)), mix(GOLD, CORE, smoothstep(y, .12, .28)), smoothstep(y, -.12, .10))
    g.col[:, :3] = c * bump[:, None] ** .7
    m.add(ride(g.use('glow:' + GOLD)))
    out = []
    for i in range(11):
        t = 2 * math.pi * (i + .5) / 11
        o = A(math.cos(t) * .40, -.27, 1.52 + math.sin(t) * .40)
        out.append(tooth(o, A(-math.cos(t) * .8, -.55, -math.sin(t) * .8), .17, .020, 300 + i)[0])
    m.add(merge(out))


teeth()


# ---------------------------------------------------------------- eyes
def euler(axis, deg):
    """A turn about any axis as the kit's X, Y, Z degrees."""
    e = Quaternion(Vector(unit(axis)), math.radians(deg)).to_euler('XYZ')
    return tuple(math.degrees(q) for q in e)


LID_AX = unit(np.cross((0, 0, 1), EYE_N))


def eyes():
    for sd in (1, -1):
        f = A(sd, 1, 1)
        look = unit(EYE_N * f + ((.05, 0, -.05) if sd > 0 else (.10, 0, .16)))        # not quite the same way
        c = (EYE - EYE_N * .015) * f
        g = ball(.108, 20, 14)
        a = np.degrees(np.arccos(np.clip(unit(g.v)[:, 2], -1, 1)))
        w = np.arctan2(g.v[:, 1], g.v[:, 0])
        g.col[:, :3] = mix('#fffbe6', '#8ee6cf', smoothstep(a, 30, 85))
        g.tint('#ffd98a', smoothstep(a, 24, 34) * (1 - smoothstep(a, 34, 52)) * (.5 + .4 * np.sin(7 * w)))
        g.tint('#5fb8a8', (1 - smoothstep(a, 15, 25)) * .9).tint('#dffff0', (1 - smoothstep(a, 4, 12)) * .5)
        m.add(g.aim(c, look).use('glow:#e8fff0'), 'skull')
        # Lids: a shell over the top that can close, a fixed one below
        for top in (1, 0):
            g = ball(.128, 20, 14)
            keep = [q for q in g.f if np.mean(g.v[list(q), 2]) > (.066 if top else .070)]
            g = Geo(g.v, keep, sharp=180)
            use = sorted({i for q in keep for i in q})
            ix = {i: j for j, i in enumerate(use)}
            g = Geo(g.v[use], [tuple(ix[i] for i in q) for q in keep], sharp=180).solidify(.022)
            g.paint(WINE).tint(CHAR, smoothstep(g.v[:, 2], .06, .12)).tint(ROSE, smoothstep(-g.v[:, 2], -.055, -.02) * .8)
            up = unit(np.cross(EYE_N, LID_AX)) if 1 else 0
            up = up if up[2] > 0 else -up
            tilt = up * .97 - EYE_N * .22 - A(.50, .22, 0) if top else -up * .95 - EYE_N * .05
            m.add(g.aim(EYE * f - EYE_N * f * .015, tilt * f, EYE_N * f).use('skin'), ('lid.L' if sd > 0 else 'lid.R') if top else 'skull')


eyes()


# ---------------------------------------------------------------- lure and lantern
def lure():
    P = spline(LURE, 5)
    u = np.linspace(0, 1, len(P))
    r = np.interp(u, [0, .06, .3, .7, 1], [.125, .088, .062, .046, .036]) * (1 + .10 * np.sin(u * 58))
    g = tube(P, r, sides=9, res=1, sharp=180)
    g.col[:, :3] = mix(WINE, CHAR, np.clip(.5 + .7 * vn(g.v, 9), 0, 1))
    g.tint(ROSE, smoothstep(g.normals() @ A(0, -.6, -.8), .2, .8) * .6)
    m.add(g.use('skin').surface('leather'), bones=['skull', *LURES], power=6)
    J = np.array(LURE)
    for i in range(1, 6):
        t = unit(J[i + 1] - J[i - 1])
        rr = np.interp(i / 6, [0, .3, 1], [.105, .078, .052])
        if i in (2, 4):                                  # brass knuckle joints with a bolt through them
            b = lathe([(rr * .8, -.075), (rr * 1.12, -.07), (rr * 1.12, -.045), (rr * .95, -.04), (rr * .95, .04), (rr * 1.12, .045),
                       (rr * 1.12, .07), (rr * .8, .075)], 12, sharp=30).aim(J[i], t).paint(BRASS)
            b.tint(BRASS_D, smoothstep(vn(b.v, 14), .1, .5) * .8)
            m.add(b.use('metal'), LURES[i])
            for sd in (1, -1):
                m.add(lathe([(.034, 0), (.034, .018), (.020, .030), (0, .032)], 6, sharp=30).aim(J[i] + (sd * rr * .93, 0, 0), (sd, 0, 0)).paint(BRASS_L).use('metal'), LURES[i])
        else:
            m.add(ball((rr * 1.12, rr * 1.12, rr * .85), 10, 7).aim(J[i], t).grad(WINE, ROSE, (0, -.6, -.8)).use('skin'), LURES[i])
    # Rope wound round the foot of the stalk
    k = np.linspace(0, 1, 40)
    c = np.array([np.interp(.05 + .13 * k, u, P[:, i]) for i in range(3)]).T
    a = k * 2 * np.pi * 4.5
    e1, e2 = A(1, 0, 0), unit(A(0, -.95, .3))
    w = c + (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2) * .098
    m.add(tube(w, .020, sides=5, res=1).paint('#c9a26a').mottle('#7a5530', 20, .7).use('cloth'), 'lure1')
    # Barbs along the back of the stalk and light spots along its front
    for i, t in enumerate((.24, .36, .47, .58, .70, .82, .92)):
        q = np.array([np.interp(t, u, P[:, j]) for j in range(3)])
        d = unit(np.array([np.interp(t + .02, u, P[:, j]) for j in range(3)]) - q)
        nb = unit(np.cross(d, (1, 0, 0)))
        nb = nb if nb[2] - nb[1] * -.2 > 0 else -nb
        bn = LURES[min(int(t * 6), 5)]
        l = .16 * (1.15 - t)
        m.add(tube([q, q + nb * l * .6 + d * -.02, q + nb * l - d * .07], [.030, .018, 0], sides=5, res=2).grad(ROSE, IVORY, tuple(nb), q @ nb, q @ nb + l).use('bone'), bn)
        rr = np.interp(t, u, r)
        for sd in (1, -1):
            o = q - nb * rr * .45 + (sd * rr * .85, 0, 0)
            m.add(ball((.020, .020, .013), 7, 4).aim(o, (sd, 0, 0) - nb * .5).paint(CYAN_L if i % 2 else CYAN).use('glow:' + CYAN), bn)


def lantern():
    L = lambda g, bn='lantern': m.add(g.move(*HANG), bn)
    ok = lambda g: g.paint(BRASS).tint(BRASS_D, smoothstep(vn(g.v + 3, 11), .0, .5) * .75).tint(VERD, smoothstep(vn(g.v + 7, 9), .3, .55) * .55)
    L(ring(.050, .015, 12, 6).rot(90, 0, 90).paint(BRASS_L).use('metal'))
    L(ok(lathe([(0, -.075), (.036, -.08), (.044, -.12), (.088, -.135), (.082, -.158), (.062, -.165), (.062, -.205), (.10, -.225), (.165, -.268),
                (.212, -.275), (.216, -.302), (.17, -.312), (0, -.305)], 18, sharp=28)).use('metal'))
    for i in range(6):
        a = i * 60 + 30
        L(block((.024, .012, .026), bevel=0).move(0, -.062, -.186).rot(0, 0, a).paint('#241310').use('metal'))
        L(lathe([(.017, 0), (.016, .012), (0, .018)], 6).move(0, 0, -.272).move(math.cos(math.radians(a)) * .186, math.sin(math.radians(a)) * .186, 0).paint(BRASS_L).use('metal'))
    b = [(.20, 0, -.30), (.215, 0, -.20), (.15, 0, -.08), (.05, 0, -.035), (0, 0, -.030)]
    L(tube(b + [(-x, y, z) for x, y, z in b[-2::-1]], .014, sides=6, res=3).paint(BRASS).use('metal'))
    for i in range(8):
        a = math.radians(i * 45 + 22)
        c, s_ = math.cos(a), math.sin(a)
        pr = [(.185, -.30), (.222, -.40), (.226, -.50), (.212, -.60), (.182, -.67)]
        pts = [(c * q, s_ * q, z) for q, z in pr]
        if i == 5:                                       # one bar is broken and bent out
            L(tube(pts[:2] + [(c * .28, s_ * .28, -.44)], [.015, .015, .010], sides=5, res=2).paint(BRASS_D).use('metal'))
            pts = pts[3:]
        L(tube(pts, .0155, sides=6, res=2).paint(BRASS).tint(BRASS_L, .25).use('metal'))
    for z, r in ((-.385, .222), (-.575, .220)):
        L(ring(r, .013, 20, 5).move(0, 0, z).paint(BRASS_L).use('metal'))
    L(ok(lathe([(0, -.655), (.165, -.655), (.21, -.665), (.214, -.695), (.17, -.708), (.135, -.745), (.065, -.765), (.030, -.785), (.040, -.815), (.026, -.840), (0, -.862)], 18, sharp=28)).use('metal'))
    # The light organ: a living flame of flesh
    g = lathe([(0, -.325), (.028, -.345), (.052, -.39), (.098, -.45), (.125, -.52), (.105, -.59), (.055, -.64), (0, -.65)], 18, res=2, sharp=180)
    a = np.arctan2(g.v[:, 1], g.v[:, 0])
    g.v[:, :2] *= (1 + .10 * np.sin(5 * a + g.v[:, 2] * 22))[:, None]
    z = g.v[:, 2]
    g.col[:, :3] = mix(mix('#ff7a1e', GOLD, smoothstep(z, -.65, -.56)), CORE, np.exp(-((z + .50) / .075) ** 2))
    g.tint(GOLD, smoothstep(z, -.42, -.34) * .8).tint('#ff8a24', smoothstep(np.sin(5 * a + z * 22), -.5, -.95) * .75)
    L(g.use('glow:' + GOLD), 'flame')
    for i in range(6):
        t = i * math.pi / 3 + .3
        e = A(math.cos(t), math.sin(t), 0)
        p = [A(0, 0, -.60) + e * .07, A(0, 0, -.56) + e * .15, A(0, 0, -.46) + e * .165, A(0, 0, -.39) + e * (.125 if i % 2 else .16)]
        L(tube(p, [.018, .014, .010, .013], sides=5, res=2).grad('#ff7a1e', CORE, 'z').use('glow:' + GOLD), 'flame')


lure()
lantern()


# ---------------------------------------------------------------- diver's armour and wreckage
def dome(r, h=None, k=6):
    h = h or r * .7
    g = lathe([(r, -.01), (r, h * .25), (r * .72, h * .8), (0, h)], k, sharp=50)
    return g


def brass(g, amount=1.0):
    n = g.normals()
    return g.paint(BRASS).tint(BRASS_L, smoothstep(vn(g.v + 5, 6), .0, .6) * .45).tint(BRASS_D, smoothstep(vn(g.v + 1, 10), .0, .45) * .75 * amount) \
        .tint(VERD, smoothstep(vn(g.v + 9, 7) - .3 * n[:, 2], .12, .45) * .75 * amount).use('metal')


def iron(g, seed=0):
    return g.paint(IRON).tint(IRON_D, smoothstep(vn(g.v, 6, seed), -.1, .4) * .7).tint(RUST, smoothstep(vn(g.v, 8, seed + 3), -.05, .30) * .9) \
        .tint(RUST_L, smoothstep(vn(g.v, 15, seed + 5), .15, .5) * .7).use('metal')


class Drape:
    """Lays outlines given on a tangent plane down on the smooth flesh."""

    def __init__(s, c, n, up=(0, 0, 1), depth=.55):
        s.c, s.n = np.asarray(c, float), unit(n)
        s.u = unit(np.cross(up, s.n))
        s.v = np.cross(s.n, s.u)
        s.depth = depth

    def at(s, q, h=0.0):
        q = np.atleast_2d(np.asarray(q, float))
        o = s.c + q[:, :1] * s.u + q[:, 1:] * s.v + s.n * s.depth
        p, n = cast(o, -s.n, False)
        n = unit(n + .6 * s.n)
        return p + n * np.asarray(h).reshape(-1, 1), n

    def plate(s, outline, off=.02, thick=.035, bulge=.03, rings=4, res=1):
        o = np.asarray(outline, float)
        if res > 1:
            o = spline(np.vstack([o, o[:1]]), res)[:-1]
        if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
            o = o[::-1]
        c, k = o.mean(0), len(o)
        rows = [(.80, off - .012), (1.0, off - .012), (1.0, off + thick * .5), (.955, off + thick)]
        rows += [(t, off + thick + bulge * (1 - t * t)) for t in np.linspace(.955, 0, rings + 1)[1:-1]]
        out = [s.at(c + (o - c) * t, np.full(k, h))[0] for t, h in rows]
        out.append(s.at([c], [off + thick + bulge])[0])
        g = forge._stitch(out, False, 35)
        g.p0 = np.vstack([np.column_stack([(o - c) * t, np.full(k, h)])[:, [0, 2, 1]] for t, h in rows] + [[[0, 0, 0]]])
        if g.normals()[-1] @ s.n < 0:
            g.f = [q[::-1] for q in g.f]
        s.top = lambda q: off + thick + bulge * .25
        s.o, s.oc = o, c
        return g

    def put(s, g, q, h=0.0, up=None):
        """Stand a part (its +Z outwards) on the plate at q."""
        p, n = s.at([q], [h])
        return g.aim(p[0], n[0], -(s.v if up is None else np.asarray(up, float)))

    def rivets(s, n, r=.024, inset=.86, h=.05, bone=None):
        o = np.vstack([s.o, s.o[:1]])
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))])
        out = []
        for t in (np.arange(n) + .5) / n:
            q = np.array([np.interp(t * d[-1], d, o[:, i]) for i in (0, 1)])
            out.append(s.put(dome(r), s.oc + (q - s.oc) * inset, h))
        return merge(out, 'metal', 50)


def collar():
    """The broken neck ring of a diving helmet, worn as a brow."""
    C0 = A(0, -.30, 2.28)

    def edge(phi):
        lo = np.interp(phi, [-110, -86, -58, -34, -12, 0, 12, 34, 58, 86, 110], [8, 7, 17, 26, 16.5, 12, 16.5, 26, 17, 7, 9])
        hi = np.interp(phi, [-110, -90, -60, -34, 0, 34, 60, 90, 110], [20, 25, 36, 42, 41, 42, 36, 25, 20])
        return lo, hi

    def at(phi, eps, h):
        a, b = np.radians(phi), np.radians(eps)
        d = np.stack([np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)], -1)
        p, n = cast(C0 + d * 1.5, -d, False)
        n = unit(n + .5 * d)
        return p + n * np.asarray(h).reshape(-1, 1), n
    rnd = np.random.RandomState(4)
    for (a, b), off in zip(((-80, -39), (-41, -3), (-5, 41), (37, 78), (74, 106)), (.035, .02, .038, .02, .036)):
        ph = np.linspace(a, b, int((b - a) / 4) + 1)
        V = np.linspace(0, 1, 6)
        lo, hi = edge(ph)
        if a == -80:                                     # the torn end
            lo, hi = lo + np.where(ph < -70, rnd.uniform(1, 7, len(ph)), 0), hi - np.where(ph < -68, rnd.uniform(2, 10, len(ph)), 0)
        rows = []
        for h, vs in ((lambda v: off + .022 + .030 * np.sin(np.pi * v), V), (lambda v: off - .02 + 0 * v, V[::-1])):
            for v in vs:
                rows.append(at(ph, lo + (hi - lo) * v, np.full(len(ph), h(v)))[0])
        rows.append(rows[0])
        P = np.array(rows).transpose(1, 0, 2)            # phi, round the section
        rings = [q[:-1] for q in P]
        g = forge._stitch(rings, True, 32)
        g.p0 = np.vstack([np.column_stack([np.tile(np.r_[V, V[::-1]] * .4, len(ph)), np.zeros(12 * len(ph)), np.repeat(ph / 60, 12)]), np.zeros((2, 3))])
        m.add(brass(g).surface('engraved', .8), 'skull')
        for e, sg in ((lo, -1), (hi, 1)):
            t = tube(at(ph, e + sg * .3, np.full(len(ph), off + .020))[0], .027, sides=6, res=1, cap='flat', sharp=50)
            m.add(brass(t, .5).tint(BRASS_L, .35), 'skull')
        # Rivets along both rims
        out = []
        for q in np.arange(a + 3, b - 1, 6.5):
            l, h = edge(q)
            for e in (l + 4.2, h - 4.2):
                p, n = at(np.array([q]), np.array([e]), [off + .034])
                out.append(dome(.019).aim(p[0], n[0]))
        m.add(merge(out).paint(BRASS_L).use('metal'), 'skull')
    # Studs with wing nuts
    out = []
    for q in (-62, -22, 22, 58, 90):
        l, h = edge(q)
        p, n = at(np.array([q]), np.array([(l + h) / 2]), [.075])
        for g in (lathe([(.070, -.02), (.070, .012), (.052, .022), (.030, .024), (.030, .085), (.020, .10), (0, .102)], 10, sharp=30),
                  plate([(-.095, .02), (-.075, .075), (-.02, .05), (.02, .05), (.075, .075), (.095, .02), (.02, .015), (-.02, .015)], .022, .006, rings=1).move(0, 0, .025)):
            out.append(brass(g.rot(0, 0, q * 1.7)).tint(BRASS_L, .3).aim(p[0], n[0]))
    m.add(merge(out, 'metal', 30), 'skull')
    # Cracks: black zigzags let into the brass
    for ph, ep in (((-16, -12, -15, -10, -13, -9), (17, 21, 25, 29, 33, 41)), ((-12, -8, -5, -7), (25, 26, 23, 19)), ((47, 50, 48, 53, 51, 54), (22, 25, 28, 31, 35, 39)), ((50, 56, 58), (28, 27, 23))):
        p, n = at(np.array(ph, float), np.array(ep, float), np.full(len(ph), .071))
        c = tube(p, np.linspace(.013, .004, len(ph)), sides=4, res=1, cap='flat').paint('#1c0d10').use('stone')
        m.add(c, 'skull')
    # Foot of the stalk: a brass gland with bolts, and the maker's plate under it
    p, d = A(*LURE[0]), unit(A(*LURE[1]) - A(*LURE[0]))
    m.add(brass(lathe([(.25, -.10), (.25, -.03), (.205, -.015), (.160, .0), (.150, .055), (.175, .062), (.175, .088), (.12, .092)], 14, sharp=30).aim(p, d)), 'skull')
    out = []
    for i in range(7):
        a = 2 * math.pi * i / 7
        e1, e2 = A(1, 0, 0), np.cross(d, (1, 0, 0))
        out.append(dome(.030, .032).aim(p + (e1 * math.cos(a) + e2 * math.sin(a)) * .208 - d * .012, d))
    m.add(merge(out).paint(BRASS_L).use('metal'), 'skull')
    p, n = at(np.array([0.]), np.array([22.]), [.080])
    up = unit(A(0, .4, 1))
    sh = plate([(-.12, .09), (.12, .09), (.135, .02), (.07, -.09), (0, -.13), (-.07, -.09), (-.135, .02)], .03, .02, rings=2).paint(BRASS_L).tint(BRASS, .3)
    m.add(sh.aim(p[0], up, n[0]).use('metal'), 'skull')
    out = [tube([(0, 0, -.075), (0, 0, .055)], .013, 5, 1, 'flat'), ring(.020, .009, 8, 4).rot(90, 0, 0).move(0, 0, .072),
           tube([(-.052, 0, .030), (.052, 0, .030)], .011, 5, 1, 'flat'),
           tube([(-.075, 0, -.015), (-.052, 0, -.058), (0, 0, -.080), (.052, 0, -.058), (.075, 0, -.015)], [.004, .013, .014, .013, .004], 5, 2, 'flat')]
    m.add(merge(out).paint(BRASS_D).use('metal').move(0, -.040, 0).aim(p[0], up, n[0]), 'skull')
    return at


CAT = collar()


def porthole(place, bone, r, glass=None, bars=2, bolts=8, r_in=.70, latch=True):
    """A ship's window; place(part) sets a part whose +Z looks out."""
    a = lambda g: m.add(place(g), bone)
    a(brass(lathe([(r * 1.0, -.05), (r * 1.0, .018), (r * .95, .032), (r * .80, .034), (r * r_in, .012), (r * r_in, -.05)], 20, sharp=30)))
    a(ring(r * .78, .017, 20, 5).move(0, 0, .040).paint(BRASS_L).use('metal'))
    out = [dome(.026 if r > .15 else .020, None, 6).move(r * .89, 0, .030).rot(0, 0, 360 * (i + .5) / bolts) for i in range(bolts)]
    a(merge(out).paint(BRASS_L).use('metal'))
    if latch:
        a(brass(block((.09, .085, .06), bevel=.012, seg=1).move(r * 1.05, 0, .005)))
        a(tube([(r * 1.07, -.05, .035), (r * 1.07, .05, .035)], .022, 6, 1, 'flat').paint(BRASS_D).use('metal'))
        a(brass(lathe([(.022, 0), (.022, .05), (.030, .055), (.030, .085), (0, .092)], 6).move(-r * 1.04, 0, .0)))
    if glass:
        g = lathe([(r * .74, .0), (r * .5, .030), (r * .25, .042), (0, .046)], 18, sharp=180)
        d = np.linalg.norm(g.v[:, :2], axis=1) / r
        g.col[:, :3] = mix(CYAN_L, glass, smoothstep(d, .0, .55))
        g.tint('#0b3f56', smoothstep(d, .5, .76)).tint('#ffffff', np.exp(-(((g.v[:, 0] + r * .3) ** 2 + (g.v[:, 1] - r * .3) ** 2) / (r * .16) ** 2)))
        a(g.use('glow:' + CYAN))
        out = []
        for q in range(4):                               # cracked glass
            t = np.linspace(0, 1, 4)
            an = q * 1.7 + .4 + np.array([0, .3, -.1, .25])
            z = .054 - .040 * t * t
            out.append(tube(np.column_stack([r * .70 * t * np.cos(an) + r * .12, r * .70 * t * np.sin(an) - r * .1, z]), .006, 4, 1, 'flat'))
        a(merge(out).paint('#06303c').use('stone'))
    for q in range(bars):
        x = r * .30 * (1 if q else -1)
        pts = [(x, -r * .78, .045), (x, -r * .3, .075), (x, r * .3, .075), (x, r * .78, .045)]
        if q == 1 and bars == 2:
            pts = [(x, -r * .78, .045), (x, -r * .35, .078), (x + .03, -r * .02, .125)]
        a(tube(pts, .016, 6, 2, 'flat').paint(BRASS).tint(BRASS_D, .3).use('metal'))


def gauge():
    p, n = CAT(np.array([-52.]), np.array([39.]), [.0])
    c = p[0] + A(-.06, -.03, .17)
    look = unit((-.42, -.88, .12))
    up = unit(A(0, 0, 1) - look * look[2])
    m.add(brass(tube([p[0] - (0, 0, .03), p[0] + (-.03, 0, .06), c - (0, 0, .06)], [.045, .034, .036], 8, 2, 'flat')), 'skull')
    pl = lambda g: g.aim(c, look, -up)
    m.add(brass(pl(lathe([(0, -.07), (.10, -.07), (.150, -.045), (.158, .0), (.158, .030), (.140, .045), (.122, .040), (.120, .018), (0, .016)], 22, sharp=30))), 'skull')
    d = lathe([(.121, .017), (.08, .018), (0, .018)], 22, sharp=180).paint('#f6ead0')
    m.add(pl(d).use('glow:#ffe9b8'), 'skull')
    out = [block((.010, .030 if i % 2 == 0 else .018, .010), bevel=0).move(0, .098, .022).rot(0, 0, 130 - i * 26) for i in range(11)]
    m.add(pl(merge(out)).paint('#3a1a14').use('stone'), 'skull')
    m.add(pl(tube([(.103 * math.cos(q), .103 * math.sin(q), .022) for q in np.radians(np.linspace(40, -40, 7))], .010, 4, 1, 'flat')).paint('#d8321e').use('stone'), 'skull')
    h, _, pr = m.bones['needle']
    m.bones['needle'] = (c, c + up * .1, pr)
    m.add(pl(merge([tube([(0, -.03, .034), (0, .05, .034), (0, .092, .030)], [.010, .009, .002], 5, 1), dome(.018).move(0, 0, .026)])).paint('#241018').use('stone'), 'needle')
    m.gauge_look = look
    # its pipe runs back along the collar
    m.add(brass(tube([c + A(-.14, .06, -.02), c + A(-.19, .14, -.04), c + A(-.16, .24, -.14), c + A(-.08, .30, -.28)], .021, 7, 3, 'flat')), 'skull')


def hoses():
    for pts, bn, seed in ((HOSE_L, 'hoseL', 1), (HOSE_R, 'hoseR', 2)):
        n = len(pts) - 1
        c = spline(pts, 9 if n > 3 else 10)
        k = len(c)
        r = .058 * (1 + .20 * (np.arange(k) % 2 * 2 - 1))
        r[-3:] = (.066, .072, .080)
        g = tube(c, r, sides=9, res=1, cap='none', sharp=50)
        g.paint('#3d3440').tint('#7a6a5c', np.repeat(np.arange(k) % 2, 9)[:len(g.v)] * .7).tint(VERD, smoothstep(vn(g.v, 6), .2, .5) * .5)
        names = [f'{bn}{i + 1}' for i in range(n)]
        m.add(g.solidify(.014).use('cloth').surface('leather'), bones=['skull', *names], power=5)
        # Torn end: loose wires
        t = unit(c[-1] - c[-2])
        out = []
        for i in range(5):
            a = i * 1.26
            e1 = unit(np.cross(t, (0, 1, .2)))
            e2 = np.cross(t, e1)
            o = c[-1] + (e1 * math.cos(a) + e2 * math.sin(a)) * .062
            out.append(tube([o - t * .03, o + t * .05, o + t * .09 + (e1 * math.cos(a) + e2 * math.sin(a)) * .06], [.012, .011, .006], 4, 1))
        m.add(merge(out).paint(BRASS).use('metal'), names[-1])
        # Fitting where it leaves the collar
        d = unit(c[1] - c[0])
        m.add(brass(lathe([(.10, -.09), (.10, -.03), (.075, -.02), (.075, .03), (.092, .035), (.092, .075), (.068, .08)], 8, sharp=30).aim(c[0], d)), 'skull')
        m.add(brass(ring(.068, .014, 12, 5).aim(c[k // 2], unit(c[k // 2 + 1] - c[k // 2 - 1]))), names[n // 2])


def plates():
    # Big shoulder plate with a window, left; the same with a patch, right.
    big = [(-.34, .02), (-.27, .23), (-.05, .30), (.20, .27), (.33, .13), (.36, -.12), (.18, -.27), (-.10, -.30), (-.30, -.20)]
    for sd, k in ((1, 'L'), (-1, 'R')):
        q, n = on_side(.12, 2.34, sd, False)
        D = Drape(q, n)
        o = np.array(big) * (-sd, 1)
        g = iron(D.plate(o, .025, .040, .02, 5, 2), 1 + sd)
        m.add(g.surface('metal', 1.2, 1.6), f'plate1_{k}')
        m.add(D.rivets(15, .026, .88, .064).paint(RUST_L).tint(IRON, .4).use('metal'), f'plate1_{k}')
        if sd > 0:
            porthole(lambda g: D.put(g, (0.02, .01), .085), 'plate1_L', .185, '#1fa8b8', bars=1)
        else:
            E = Drape(*on_side(.16, 2.36, sd, False))    # riveted patch, set askew
            g = brass(E.plate(np.array([(-.17, -.10), (-.13, .13), (.15, .15), (.18, -.12), (.02, -.16)]), .075, .025, .01, 3))
            m.add(g, 'plate1_R')
            m.add(E.rivets(9, .020, .82, .100).paint(BRASS_L).use('metal'), 'plate1_R')
        # Flank plates: overlapping, one torn
        q, n = on_side(.90, 2.00, sd, False)
        D = Drape(q, n)
        o = np.array([(-.24, .22), (.0, .27), (.24, .18), (.27, -.10), (.13, -.17), (.09, -.10), (.02, -.24), (-.20, -.22), (-.28, .02)]) * (-sd, 1)
        m.add(iron(D.plate(o, .025, .038, .02, 4), 4 + sd).surface('metal', 1.2, 1.6), f'plate2_{k}')
        m.add(D.rivets(12, .024, .84, .060).paint(RUST_L).tint(IRON, .4).use('metal'), f'plate2_{k}')
        q, n = on_side(.84, 1.42, sd, False)
        D = Drape(q, n)
        o = np.array([(-.24, .16), (.05, .22), (.25, .15), (.22, -.12), (.02, -.20), (-.22, -.13)]) * (-sd, 1)
        m.add(iron(D.plate(o, .02, .036, .02, 4), 7 + sd).surface('metal', 1.2, 1.6), f'plate3_{k}')
        m.add(D.rivets(10, .024, .84, .056).paint(RUST_L).tint(IRON, .4).use('metal'), f'plate3_{k}')
        out = []                                          # stitches of wire over the edge of the lower plate
        for t in (-.12, .0, .12):
            a, _ = D.at([(t, -.10), (t + .015, -.17), (t, -.26)], [.062, .066, .012])
            out.append(tube(a, .012, 5, 2, 'flat'))
        m.add(merge(out).paint(BRASS_L).use('metal'), f'plate3_{k}')
        # Jaw hinge: a strap on the jaw, a strap on the cheek, a great bolt through both
        q, n = on_side(HINGE[1], HINGE[2], sd, False)
        k_, kn = on_side(-.60, .99, sd, False)
        D = Drape(k_, kn + A(0, 0, .15), up=(0, -.42, 1))
        ln = np.array([(-.40, -.09), (-.42, .08), (-.10, .10), (.36, .085), (.47, .0), (.36, -.085), (-.10, -.10)]) * (sd * -1, 1)
        g = brass(D.plate(ln, .018, .034, .012, 3), .9)
        m.add(g.surface('engraved', .7), 'jaw')
        m.add(D.rivets(11, .022, .84, .052).paint(BRASS_L).use('metal'), 'jaw')
        D = Drape(q + A(0, .16, .36), n + A(0, .1, .25), up=(0, .4, 1))
        ln = np.array([(-.10, -.36), (-.085, .20), (0, .30), (.085, .20), (.10, -.36)])
        m.add(brass(D.plate(ln, .018, .034, .012, 3), .9).surface('engraved', .7), 'body')
        m.add(D.rivets(8, .022, .80, .052).paint(BRASS_L).use('metal'), 'body')
        n2 = unit(A(sd, 0, 0) + n * .5)
        c = q + n2 * .055
        m.add(brass(lathe([(.215, -.06), (.215, .0), (.190, .018), (.150, .020), (.135, .045), (.110, .048), (0, .045)], 18, sharp=30).aim(c, n2)), 'body')
        m.add(lathe([(.085, .03), (.085, .095), (.066, .115), (0, .115)], 6, sharp=20).aim(c, n2).paint(IRON).tint(RUST, .5).use('metal'), 'body')
        m.add(merge([dome(.022).move(.172, 0, .015).rot(0, 0, 45 * i) for i in range(8)]).aim(c, n2).paint(BRASS_L).use('metal'), 'body')
    # Skull and back: iron scutes that overlap like the tail of a lobster, trimmed with brass
    for i, (y, wd, off, seed) in enumerate(((-.40, .52, .060, 11), (-.13, .56, .040, 12), (.16, .52, .020, 13))):
        (q,), (n,) = cast((0, y, 3.4), (0, 0, -1), False)
        D = Drape(q, unit(n + A(0, 0, .4)), up=(0, 1, 0))
        o = np.array([(-1, -.02), (-.93, .16), (-.62, .24), (-.22, .20), (0, .25), (.22, .20), (.62, .24), (.93, .16), (1, -.02), (.74, -.17), (.3, -.19), (-.3, -.19), (-.74, -.17)]) * (wd, 1)
        if i == 1:                                       # a bite has been taken out of this one
            o[1:3] = (-.60 * wd, .06), (-.42 * wd, .20)
        g = iron(D.plate(o, off, .036, .012, 4), seed)
        m.add(ride(g.surface('metal', 1.2, 1.6), q))
        m.add(ride(D.rivets(15, .024, .85, off + .036).paint(BRASS_L).use('metal'), q))
        e = o[[1, 2, 3, 4, 5, 6, 7]]
        t = tube(D.at(e, np.full(len(e), off + .026))[0], .023, 6, 2, 'flat')
        m.add(ride(brass(t, .5).tint(BRASS_L, .3), q))
    # Chin guard: two plates riveted askew over the front of the jaw
    for (x, y, z), o, off, sd in (((-.34, -1.70, 1.10), [(-.27, .15), (.05, .19), (.25, .13), (.27, -.08), (.05, -.20), (-.22, -.15)], .02, 3),
                                  ((.06, -1.76, 1.00), [(-.17, .13), (.12, .15), (.19, -.02), (.08, -.16), (-.14, -.13)], .045, 4)):
        d = unit((x * .7, -1, -.12))
        q, n = cast(A(x, y, z) + d * .8, -d, False)
        D = Drape(q[0], n[0])
        m.add(iron(D.plate(o, off, .034, .015, 4), sd).surface('metal', 1.2, 1.6), 'jaw')
        m.add(D.rivets(10 if sd == 3 else 8, .023, .82, off + .034).paint(RUST_L).tint(IRON, .4).use('metal'), 'jaw')


def link(l=.10, w=.062, r=.017):
    a = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    p = np.stack([np.cos(a) * w / 2 * 1.0, 0 * a, np.sin(a) * w / 2 + np.sign(np.sin(a)) * (l - w) / 2 * (np.abs(np.sin(a)) > .1)], 1)
    rings = []
    for i in range(12):
        t = unit(p[(i + 1) % 12] - p[i - 1])
        n = np.cross(t, (0, 1, 0))
        rings.append([p[i] + (n * math.cos(q) + A(0, 1, 0) * math.sin(q)) * r for q in np.linspace(0, 2 * np.pi, 5, endpoint=False)])
    v = np.array(rings).reshape(-1, 3)
    f = [(i * 5 + j, ((i + 1) % 12) * 5 + j, ((i + 1) % 12) * 5 + (j + 1) % 5, i * 5 + (j + 1) % 5) for i in range(12) for j in range(5)]
    g = Geo(v, f, sharp=60)
    if np.sum(g.normals()[:5] * (v[:5] - p[0])) < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def anchor():
    # the ring through the lip
    m.add(iron(ring(.10, .024, 16, 6).rot(0, 90, 0).rot(0, 0, -25).move(*(HOOK + A(.0, -.005, -.02))), 2), 'chain1')
    m.add(ball((.055, .05, .035), 10, 6).move(*(HOOK + A(.0, .07, .055))).paint(GUM).use('skin'), 'jaw')
    J = [np.array(q) for q in CHAIN]
    for i in range(3):
        for t in (.25, .75):
            c = J[i] * (1 - t) + J[i + 1] * t
            if i == 0 and t < .5:
                continue
            g = link(.115, .075, .019).rot(0, 0, 90 * ((2 * i + (t > .5)) % 2) + 20).aim(c, J[i + 1] - J[i], (0, -1, 0))
            m.add(iron(g, i), f'chain{i + 1}')
    a = J[-1]
    G = []
    G.append(ring(.052, .017, 12, 5).rot(90, 0, 0).move(0, 0, -.02))
    G.append(tube([(0, 0, -.06), (0, 0, -.30), (0, 0, -.60)], [(.028, .028), (.034, .034), (.046, .040)], 8, 3, 'flat', sharp=40))
    G.append(tube([(-.21, 0, -.135), (-.10, 0, -.125), (.10, 0, -.125), (.21, 0, -.135)], [.020, .026, .026, .020], 7, 2, 'flat', sharp=40))
    G += [ball(.034, 8, 6).move(q * .22, 0, -.137) for q in (1, -1)]
    G.append(tube([(-.33, 0, -.34), (-.29, 0, -.47), (-.17, 0, -.585), (0, 0, -.63), (.17, 0, -.585), (.29, 0, -.47), (.33, 0, -.34)], [.012, .034, .044, .052, .044, .034, .012], 8, 3, sharp=50))
    for q in (1, -1):
        G.append(plate([(-.085, -.06), (0, .13), (.085, -.06), (0, -.09)], .03, .015, rings=1).aim((q * .30, 0, -.42), (q * .28, 0, .96), (-q * .96, 0, .28)))
    g = merge(G, 'metal', 40).rot(0, 0, 28)
    m.add(iron(g, 5).surface('metal', 1.2, 1.6).move(*a), 'anchor')


def harpoons():
    for o, d, l, bn, rope in ((A(-.26, .40, 2.70), A(-.42, .50, .86), .86, 'body', 0), (A(.42, .66, 2.42), A(.50, .62, .72), .74, 'body', 1), (A(-.70, .30, 2.10), A(-.86, .30, .52), .46, 'body', 2)):
        d = unit(d)
        (q,), (n,) = cast(o + d * .8, -d)
        e = unit(np.cross(d, (0, 0, 1)))
        w = tube([q - d * .08, q + d * l * .5, q + d * l], [.026, .024, .022], 7, 2, 'flat').paint('#8a5a34').mottle('#4b2c22', 12, .8, rope)
        m.add(ride(w.use('stone').surface('growth', .6), q))
        out = [lathe([(.040, -.05), (.036, .02), (.030, .10), (.028, .16)], 7).aim(q, d)]
        for sg in (1, -1):                               # barbs just out of the wound
            out.append(leaf(.17, .07, .016, .010, tip=.25, seg=4).aim(q + e * sg * .02 + d * .03, d * .8 + e * sg * .75, np.cross(d, e)))
        m.add(ride(iron(merge(out, 'metal', 35), rope), q))
        if rope < 2:
            m.add(ride(iron(ring(.045, .014, 10, 5).aim(q + d * (l + .045), e), 3), q))
        else:                                            # snapped off
            out = [tube([q + d * (l - .02) + np.cross(d, e) * x, q + d * (l + h)], [.012, 0], 4, 1) for x, h in ((-.012, .10), (.010, .06), (.0, .13))]
            m.add(ride(merge(out).paint('#c08a52').use('stone'), q))
        m.add(ride(ring(.062, .026, 11, 6).displace(.02, 20, rope).aim(q + n * .008, n).paint(ROSE).tint(CHAR, .3).use('skin'), q))
        k = np.linspace(0, 1, 28)
        c = q + d * l * (.42 + .16 * k)[:, None] + (np.cos(k * 24)[:, None] * e + np.sin(k * 24)[:, None] * np.cross(d, e)) * .034
        m.add(ride(tube(c, .014, 5, 1).paint('#c9a26a').use('cloth'), q))
    k = spline(ROPE, 6)
    r = np.full(len(k), .026)
    g = tube(k, r, 6, 1).paint('#c9a26a').mottle('#6f7a4a', 9, .7).use('cloth')
    m.add(g, bones=['rope1', 'rope2', 'rope3'], power=5)
    out = [tube([k[-1], k[-1] + A(math.cos(a) * .04, math.sin(a) * .04, -.07), k[-1] + A(math.cos(a) * .07, math.sin(a) * .07, -.13)], [.012, .010, .004], 4, 1) for a in np.arange(5) * 1.26]
    m.add(merge(out).paint('#dcbc86').use('cloth'), 'rope3')


gauge()
porthole(lambda g: g.aim(EYE + EYE_N * .075, EYE_N, (0, 0, -1)), 'skull', .215, None, bars=2, bolts=9, r_in=.72)
hoses()
plates()
anchor()
harpoons()


# ---------------------------------------------------------------- fins
def thicken(v, f, th):
    """Closed thin skin from an open one with holes. Returns the Geo and, for every vertex, its number in v."""
    use = np.array(sorted({i for q in f for i in q}))
    ix = {int(i): j for j, i in enumerate(use)}
    f = [tuple(ix[int(i)] for i in q) for q in f]
    n = Geo(v[use], f).normals() * th / 2
    k, edges = len(use), {}
    for q in f:
        for a, b in zip(q, q[1:] + q[:1]):
            edges[a, b] = True
    rim = [(b, a, a + k, b + k) for a, b in edges if (b, a) not in edges]
    return Geo(np.vstack([v[use] + n, v[use] - n]), f + [tuple(i + k for i in q[::-1]) for q in f] + rim, sharp=180), np.tile(use, 2)


def web(paths, reach=.88, scallop=.2, cross=5, res=9, ragged=.14, holes=(), seed=0, sag=(0, 0, 0), th=.012):
    """Torn skin between rays. holes: (place across the rays, place along them, size). -> Geo, along, across."""
    q = np.random.RandomState(seed)
    U = np.linspace(0, 1, res + 1)
    C = []
    for p in paths:
        p = spline(p, 6)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        C.append(lambda u, p=p, d=d: np.stack([np.interp(u * d[-1], d, p[:, k]) for k in range(3)], -1))
    rows, tt = [], []
    N = (len(paths) - 1) * cross
    for j in range(N + 1):
        i, t = min(j // cross, len(paths) - 2), j / cross
        t -= i
        cut_ = 1 - scallop * math.sin(math.pi * t) - (q.uniform(0, ragged) if 0 < t < 1 else 0) * 1.6 * (.4 + math.sin(math.pi * t))
        u = U * reach * cut_
        rows.append(C[i](u) * (1 - t) + C[i + 1](u) * t + np.outer(u * math.sin(math.pi * t), sag))
        tt.append(i + t)
    v = np.array(rows).reshape(-1, 3)
    k = res + 1
    f = []
    for j in range(N):
        for i in range(res):
            c, h = (tt[j] + tt[j + 1]) / 2, (U[i] + U[i + 1]) / 2
            if any(((c - a) / (r * 1.1)) ** 2 + ((h - b) / (r * .95)) ** 2 < 1 for a, b, r in holes):
                continue
            f.append((j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i))
    g, w = thicken(v, f, th)
    return g, np.tile(U, N + 1)[w], np.repeat(tt, k)[w]


def fin_paint(g, u, t, seed=0):
    st = np.abs(np.sin(np.pi * t))
    g.col[:, :3] = mix(mix(CHAR, WINE, smoothstep(u, .0, .45)), '#d4574a', smoothstep(u + .12 * vn(g.v, 6, seed), .55, 1.0))
    g.tint('#ffb08a', smoothstep(u, .84, 1.0) * .7).tint(CHAR, (1 - st) * .35)
    g.tint(CYAN, smoothstep(vn(g.v, 11, seed + 4), .42, .55) * smoothstep(u, .2, .5) * .45)
    return g.use('skin').surface('membrane', .8, 1.2)


def ray_spine(p, r, seed=0, barbs=2, c0=WINE):
    """A bony fin ray with small barbs and a sharp free end."""
    p = np.asarray(p, float)
    n = len(p)
    q = np.random.RandomState(seed)
    g = tube(p, [r * (1 - .70 * i / (n - 1)) for i in range(n - 1)] + [0], sides=5, res=2, sharp=60)
    d = np.linalg.norm(g.v - p[0], axis=1) / np.linalg.norm(p[-1] - p[0])
    g.col[:, :3] = mix(mix(c0, ROSE, smoothstep(d, .0, .5)), IVORY, smoothstep(d, .62, .92))
    out = [g]
    c = spline(p, 8)
    for i in range(barbs):
        k = int((.35 + .5 * (i + q.uniform(0, .6)) / max(barbs, 1)) * len(c))
        k = min(k, len(c) - 2)
        t = unit(c[k + 1] - c[k - 1])
        e = unit(np.cross(t, (q.uniform(-1, 1), .4, q.uniform(-1, 1))))
        b = tube([c[k], c[k] + e * r * 1.6 + t * r * .8, c[k] + e * r * 2.6 + t * r * 2.6], [r * .55, r * .35, 0], sides=5, res=1).paint(IVORY)
        out.append(b)
    return merge(out, 'bone', 60)


def pectorals():
    for sd in (1, -1):
        def add(g, bones=None, bone=None, power=4):
            g = g.copy()
            g.rigid(bone) if bone else g.skin(bones, power)
            m.add(g if sd > 0 else g.mirrored())
        a, b, w = PEC
        arm = tube([a - (.16, .0, -.06), a, a * .45 + b * .55 + (0, 0, .02), b, b * .5 + w * .5 + (0, 0, .01), w, w + (.05, -.02, .04)],
                   [(.24, .22), (.215, .20), (.155, .15), (.135, .13), (.125, .11), (.125, .085), (.06, .05)], sides=12, res=3, sharp=180)
        arm.displace(.030, 9, 3)
        arm.paint(WINE).tint(VIOLET, smoothstep(arm.normals()[:, 2], .1, .8) * .7).tint(PALE, smoothstep(-arm.normals()[:, 2], .35, .9) * .7)
        arm.mottle(CHAR, 8, .6, 2)
        add(arm.use('skin').surface('leather'), ['body', 'pec1.L', 'pec2.L'], power=5)
        paths = []
        for i, q in enumerate(FING):
            t = np.linspace(0, 1, 5)[:, None]
            curl = A(-.06, -.05, .16) * (1 if i < 5 else .4)
            paths.append(w + q * t + curl * (t * t - t) * -1.1 + curl * .45 * t ** 3)
        R_ = [f'ray{i + 1}_{j}.L' for i in range(6) for j in (1, 2)]
        for i, p in enumerate(paths):
            add(ray_spine(p, .046 if i in (0, 1, 2) else .038, 20 + i, 1), ['pec2.L', f'ray{i + 1}_1.L', f'ray{i + 1}_2.L'], power=6)
            add(ball((.062, .062, .055), 8, 6).move(*(p[0] * .82 + p[1] * .18)).grad(WINE, ROSE).use('skin'), bone='pec2.L')
        holes = [(1.45, .60, .20), (3.55, .48, .17), (4.6, .97, .26)] if sd > 0 else [(.5, .66, .20), (2.55, .52, .2), (3.45, .98, .27)]
        g, u, t = web(paths, .92, .15, 5, 8, .045, holes, 5 + sd, A(.0, .0, .05))
        add(fin_paint(g, u, t, sd + 2), ['pec2.L', *R_], power=3)
        # Two thumbs that end in claws
        for d, l in (((-.25, -.75, .45), .24), ((-.15, -.85, -.35), .21)):
            d = unit(d)
            o = w + d * .05
            add(tube([o, o + d * l * .45 + (0, 0, .02), o + d * l * .7], [.052, .045, .040], 8, 2, sharp=180).paint(WINE).tint(ROSE, .3).use('skin'), bone='pec2.L')
            c = o + d * l * .62
            add(tube([c, c + d * .09 + (.0, 0, .01), c + d * .18 + (.03, .0, -.06)], [.042, .030, 0], 6, 2, sharp=60).grad('#5a3040', IVORY, 'y', c[1], c[1] - .16).use('bone'), bone='pec2.L')
        # An iron pauldron over the shoulder of the fin, a brass cap on the elbow
        q = plate([(-.17, -.20), (.17, -.20), (.20, .02), (.10, .22), (0, .27), (-.10, .22), (-.20, .02)], .030, .045, 3).bend_z(.21)
        o, d = a * .62 + b * .38, unit(b - a)
        up = unit(A(.25, -.10, 1) - d * d[2])
        add(iron(q.aim(o + up * .185, d, up), 6).surface('metal', 1.2, 1.6), bone='pec1.L')
        ri = [dome(.022).aim((x, -.062 - .02 * (abs(x) < .1), z), (0, -1, 0), (0, 0, 1)) for x, z in ((-.12, -.15), (0, -.16), (.12, -.15), (.13, .03), (-.13, .03), (0, .19))]
        add(merge(ri).aim(o + up * .185, d, up).paint(RUST_L).tint(IRON, .4).use('metal'), bone='pec1.L')
        q = lathe([(.150, -.075), (.145, -.02), (.105, .035), (.045, .062), (.03, .085), (0, .088)], 10, sharp=35)
        add(brass(q.aim(b + unit(A(.35, .5, .55)) * .075, (.35, .5, .55))), bone='pec2.L')
        if sd > 0:
            k = np.linspace(0, 1, 34)
            c = b + (w - b) * (.42 + .28 * k)[:, None]
            dd = unit(w - b)
            e1 = unit(np.cross(dd, (0, 0, 1)))
            c = c + (np.cos(k * 25)[:, None] * e1 + np.sin(k * 25)[:, None] * np.cross(dd, e1)) * .125
            add(tube(c, .019, 5, 1).paint('#c9a26a').mottle('#7a5530', 20, .7).use('cloth'), bone='pec2.L')
        if sd < 0:                                      # the warden's shackle and keys on its right wrist
            d = unit(w - b)
            o = b * .28 + w * .72
            add(iron(lathe([(.150, -.05), (.165, -.045), (.165, .045), (.150, .05), (.135, .045), (.135, -.045), (.150, -.05)], 14, sharp=30).aim(o, d), 3), bone='pec2.L')
            add(iron(block((.07, .05, .09), bevel=.01, seg=1).aim(o + (0, -.02, -.165), d), 4), bone='pec2.L')
            add(brass(ring(.085, .012, 16, 5).rot(0, 90, 0).rot(0, 0, 30).move(*(o + (0, -.02, -.27)))), bone='keys.L')
            for i, (a_, l) in enumerate(((-24, .24), (4, .30), (30, .22))):
                k = [ring(.036, .012, 10, 5).rot(90, 0, 0).move(0, 0, -.036), tube([(0, 0, -.07), (0, 0, -l)], .014, 6, 1, 'flat'),
                     block((.070, .018, .026), bevel=0).move(.035, 0, -l + .02), block((.050, .018, .022), bevel=0).move(.028, 0, -l + .065)]
                add(brass(merge(k, 'metal', 40).rot(0, 0, 40 * i).rot(a_ * .5, a_, 30).move(*(o + (0, -.02, -.345))), .7), bone='keys.L')


def median_fins():
    # Spiny dorsal: thick crooked spines, rags of skin in between
    ys = np.linspace(.08, .92, 7)
    base = [cast((0, y, 3.6), (0, 0, -1))[0][0] for y in ys]
    ln = [.52, .74, .70, .62, .50, .40, .28]
    paths = []
    for i, (q, l) in enumerate(zip(base, ln)):
        lean = .10 + .13 * i
        d = unit(A(.05 * (-1) ** i, lean, 1))
        paths.append([q - d * .06, q + d * l * .45 + A(.02 * (-1) ** i, -.01, 0), q + d * l * .8 + A(0, .03, 0), q + d * l + A(-.03 * (-1) ** i, .10 * l / .5, -.02)])
        m.add(ray_spine(paths[-1], .050, 40 + i, 1), bones=['body', *[f'dors{j}' for j in range(1, 5)]], power=6)
        m.add(ball((.085, .10, .05), 9, 6).move(*q).displace(.02, 15, i).grad(CHAR, ROSE).use('skin'), 'body')
    g, u, t = web(paths, .84, .20, 5, 7, .07, [(.55, .6, .2), (2.5, .62, .22), (4.4, .98, .3)], 8, (.03, 0, 0))
    m.add(fin_paint(g, u, t, 7), bones=['body', *[f'dors{j}' for j in range(1, 5)]], power=5)
    # Soft fins at the root of the tail
    for name, up, y0, y1, l in (('soft', 1, .98, 1.40, .40), ('anal', -1, .96, 1.36, .38)):
        paths = []
        for i, y in enumerate(np.linspace(y0, y1, 5)):
            q = cast((0, y, 1.8 + up * 1.2), (0, 0, -up))[0][0]
            d = unit(A(0, .75 + .1 * i, up))
            k = l * (1.05 - .30 * abs(i - 1.2) / 2)
            paths.append([q - d * .05, q + d * k * .5 + A(0, -.02, 0), q + d * k])
            m.add(ray_spine(paths[-1], .026, 60 + i, 1), bones=['tail1', 'tail2', 'tail3', name], power=4)
        g, u, t = web(paths, .90, .18, 3, 5, .07, [(1.5, .6, .24)], 12 + up, (.02, 0, 0))
        m.add(fin_paint(g, u, t, 9 + up), bones=['tail1', 'tail2', 'tail3', name], power=4)
    # Forked tail
    ang = [72, 56, 40, 23, 6, -10, -27, -44, -60, -74]
    ln = [1.16, 1.10, .92, .68, .52, .50, .66, .88, 1.04, 1.10]
    paths = []
    B = ['tail4', 'tfA1', 'tfA2', 'tfB1', 'tfB2']
    for i, (a, l) in enumerate(zip(ang, ln)):
        r = math.radians(a)
        d = A(.03 * (-1) ** i + ROLL[0] * math.sin(r), math.cos(r), ROLL[1] * math.sin(r))
        t = np.linspace(0, 1, 5)[:, None]
        paths.append(TT - (0, .10, 0) + A(ROLL[0], 0, ROLL[1]) * math.sin(r) * .10 + d * l * t + A(-.12 * ROLL[0] * math.sin(r), .34 * abs(math.sin(r)), -.12 * ROLL[1] * math.sin(r)) * (t * t) * l)
        m.add(ray_spine(paths[-1], .034 if i in (0, 9) else .026, 80 + i, 2 if i in (0, 1, 8, 9) else 0), bones=B, power=4)
    g, u, t = web(paths, .92, .14, 4, 8, .06, [(.55, .62, .22), (2.5, .98, .3), (6.5, .70, .24), (8.45, .99, .3)], 21, (.03, 0, 0))
    m.add(fin_paint(g, u, t, 3), bones=B, power=4)
    # Pelvic fins
    for sd in (1, -1):
        P = [A(*q) for q in ((.42, .42, .84), (.62, .66, .64), (.74, .98, .56))]
        paths = []
        for i, q in enumerate(((.16, .02, -.36), (.30, .22, -.32), (.36, .44, -.18), (.28, .56, .02))):
            q = A(*q)
            paths.append([P[0] - (0, .06, -.04), P[0] + q * .5 + (.03, 0, 0), P[0] + q])
            g = ray_spine(paths[-1], .030, 90 + i, 1).skin(['body', 'pelvic1.L', 'pelvic2.L'], 4)
            m.add(g if sd > 0 else g.mirrored())
        g, u, t = web(paths, .90, .18, 3, 5, .07, [(1.5, .62, .25)] if sd > 0 else [(.5, .7, .3)], 30 + sd, (.02, 0, 0))
        g = fin_paint(g, u, t, 12).skin(['body', 'pelvic1.L', 'pelvic2.L'], 4)
        m.add(g if sd > 0 else g.mirrored())


pectorals()
median_fins()


# ---------------------------------------------------------------- growths: everything the wreck has grown on its skin
def outside(n, seed, ok=lambda q, nn: True, gap=.1, taken=[]):
    """Random spots on the outer skin that keep clear of each other. -> points, normals"""
    q = np.random.RandomState(seed)
    c = cut(np.abs(SKIN_V) * (1, 0, 0) + SKIN_V * (0, 1, 1))
    out = []
    for i in q.permutation(len(SKIN_V)):
        p, nn = SKIN_V[i], ROUGH.n[i]
        if c[i] > .09 and ok(p, nn) and all(np.linalg.norm(p - r) > gap for r in taken):
            taken.append(p)
            out.append((p, nn))
            if len(out) == n:
                break
    return out


def barnacle(r, h, seed):
    k = 8
    q = np.random.RandomState(seed)
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    lob = 1 + q.uniform(-.14, .14, k)
    rings = [np.stack([np.cos(a) * r * s_ * lob, np.sin(a) * r * s_ * lob, np.full(k, z * h) + (q.uniform(-.1, .1, k) * h if z == 1 else 0)], 1)
             for s_, z in ((1.0, -.15), (.86, .45), (.56, 1), (.40, .92), (.30, .45))] + [np.array([[0, 0, .40 * h]])]
    g = forge._stitch(rings, False, 40)
    z = g.v[:, 2] / h
    g.col[:, :3] = mix('#7a6468', '#f4e2cc', smoothstep(z, .0, .9))
    d = np.linalg.norm(g.v[:, :2], axis=1) / r
    g.tint('#2a1626', (d < .36).astype(float))
    if g.normals()[k + 1] @ g.v[k + 1] < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def barnacles():
    groups = [((.95, -.05, 1.95), 5, 'x'), ((-.62, -.70, 2.55), 4, 'skull'), ((.30, .20, 2.85), 6, 'x'), ((-.80, -1.25, 1.0), 6, 'x'), ((.72, -1.30, .95), 5, 'x'),
              ((-.90, .62, 1.0), 5, 'x'), ((-.98, .0, 1.95), 5, 'x'), ((.35, .95, 2.15), 4, 'x'), ((.2, -1.1, .72), 4, 'x')]
    q = np.random.RandomState(9)
    out = []
    for i, (c, n, b) in enumerate(groups):
        c = A(*c)
        d = unit(c - A(0, np.clip(c[1], -.9, .6), 1.7))
        (p,), (nn,) = cast(c + d * .6, -d)
        e1 = unit(np.cross(nn, (.3, 1, .2)))
        e2 = np.cross(nn, e1)
        for j in range(n):
            a, r = j * 2.4 + q.uniform(-.3, .3), .062 * math.sqrt(j) * 1.25
            o = p + (e1 * math.cos(a) + e2 * math.sin(a)) * r
            (o,), (k,) = cast(o + nn * .3, -nn)
            rr = q.uniform(.036, .064) * (1.1 if j == 0 else 1)
            out.append(ride(barnacle(rr, rr * q.uniform(1.0, 1.5), i * 10 + j).aim(o, unit(k + e1 * q.uniform(-.2, .2)), e1), o))
    m.add(merge(out, 'stone', 40).surface('rock', .5))
    for x, z, r in ((-.02, -.64, .040), (.07, -.60, .030), (-.09, -.59, .032)):   # and three on the anchor
        o = CHAIN[-1] + A(x * .9, -.045, z + .02)
        m.add(barnacle(r, r * 1.2, int(r * 1e4)).aim(o, (0, -1, .1)).use('stone').surface('rock', .5), 'anchor')


def coral(o, n, size, seed, c0, c1):
    """A branching coral growing out of the point o."""
    q = np.random.RandomState(seed)
    out = []

    def grow(p, d, l, r, depth):
        e = unit(d + q.uniform(-.25, .25, 3))
        a, b = p + e * l * .5 + q.uniform(-.1, .1, 3) * l, p + unit(e + A(0, 0, .15)) * l
        g = tube([p - e * r * .5, a, b], [r, r * .82, r * .62], sides=6, res=2, sharp=180)
        g.col[:, :3] = mix(c0, c1, np.clip((np.linalg.norm(g.v - o, axis=1) / (size * 2.3)), 0, 1))
        out.append(g)
        if depth:
            for s_ in ((-1, 1) if depth > 1 or q.rand() < .8 else (1,)):
                ax_ = unit(np.cross(e, (q.uniform(-1, 1), .5, q.uniform(-.3, 1))))
                grow(b, unit(e + ax_ * s_ * q.uniform(.55, .95)), l * q.uniform(.62, .85), r * .66, depth - 1)
        else:
            out.append(ball(r * .85, 6, 4).move(*b).paint(c1))
    e1 = unit(np.cross(n, (0, 1, .2)))
    for k in range(3):
        grow(o + e1 * (k - 1) * size * .25, unit(n + e1 * (k - 1) * .7 + A(0, .15 * (k - 1), .2)), size * (1, 1.2, .9)[k], size * .19, 2 if k != 1 else 3)
    return merge([ride(g, o) for g in out], 'stone', 180).surface('growth', .5, .8)


def growths():
    barnacles()
    (p, p2, p3), (n, n2, n3) = cast([(-.52, .06, 3.4), (.62, .58, 3.2), (.0, 1.25, 3.0)], (0, 0, -1))
    m.add(coral(p, n, .17, 5, '#a8324a', '#ff9a7a'))
    m.add(coral(p2, n2, .12, 8, '#7a3a7e', '#f0b0c8'))
    # Tube worms with glowing crowns
    out, crown = [], []
    q = np.random.RandomState(2)
    for c in ((-.70, .34, 3.0), (.74, .02, 2.9), (-.55, -1.55, .4)):
        up = c[2] > 2
        (p,), (n,) = cast(A(*c), (0, 0, -1) if up else (0, .4, 1))
        for i in range(4):
            o = p + A(*q.uniform(-.09, .09, 2), 0)
            l = q.uniform(.12, .24)
            d = unit(n + q.uniform(-.35, .35, 3))
            g = tube([o - d * .04, o + d * l * .5 + q.uniform(-.02, .02, 3), o + d * l], [.032, .026, .034], sides=7, res=2, cap='flat', sharp=60)
            out.append(ride(g.grad('#6e4a52', '#e8c8a8', tuple(d), o @ d, (o + d * l) @ d), p))
            e = unit(np.cross(d, (0, 1, .1)))
            for k in range(5):
                a = k * 1.257
                w = e * math.cos(a) + np.cross(d, e) * math.sin(a)
                t = o + d * l
                crown.append(ride(tube([t - d * .01, t + d * .035 + w * .028, t + d * .050 + w * .068], [.012, .013, .005], 4, 1).grad(CYAN, CYAN_L, tuple(d)), p))
    m.add(merge(out, 'stone', 60).surface('growth', .5))
    m.add(merge(crown, 'glow:' + CYAN))
    # Starfish
    for (o, d), r, c, s_ in (((A(1.5, -.62, 2.02), A(-1, .25, -.05)), .15, '#ff8a3c', 1), ((A(-1.6, .30, 1.70), A(1, 0, 0)), .17, '#f0605a', 2), ((A(.55, .95, 3.2), A(-.15, -.2, -1)), .13, '#ffb04a', 3)):
        (p,), (n,) = cast(o, d, False)
        D = Drape(p, n, up=(0, math.sin(s_), 1))
        a = np.linspace(0, 2 * np.pi, 20, endpoint=False) + s_
        rr = r * np.interp(np.arange(20) % 4, [0, 1, 2, 3], [1, .66, .40, .66])
        g = D.plate(np.stack([np.cos(a) * rr, np.sin(a) * rr], 1), .012, .022, .035, 3)
        dd = np.linalg.norm(g.v - p, axis=1) / r
        g.col[:, :3] = mix('#ffd9a0', c, smoothstep(dd, .0, .5))
        m.add(ride(g.use('skin').surface('hide', .5, 1.5), p))
        out = [D.put(ball((.013, .013, .010), 6, 4), (math.cos(a[4 * i]) * r * t, math.sin(a[4 * i]) * r * t), .058 - .035 * t) for i in range(5) for t in (.0, .3, .55, .78) if t or i == 0]
        m.add(ride(merge(out, 'skin').paint('#fff0c8'), p))
    # Light spots in dark cups: along the flank, under the lip, on the brow
    lamps, cups = [], []

    def spot(p, n, r, k):
        a = lathe([(r * 1.75, -.012), (r * 1.6, r * .35), (r * 1.05, r * .42), (r * .95, 0)], 9, sharp=50).aim(p, n)
        cups.append(ride(a.paint(CHAR).tint(WINE, .35), p))
        b = lathe([(r * 1.05, 0), (r * .8, r * .55), (0, r * .75)], 8, sharp=180).aim(p, n)
        b.col[:, :3] = mix(CYAN, CYAN_L, smoothstep((b.v - p) @ n, r * .1, r * .7))
        lamps.append(ride(b, p))
    for sd in (1, -1):
        for i, y in enumerate(np.linspace(.34, 1.36, 9)):
            p, n = on_side(y, 1.16 + .30 * smoothstep(y, .5, 1.4), sd)
            spot(p, n, (.036, .024)[i % 2] * (1.1 - .3 * y), i)
        for i, t in enumerate(np.linspace(.07, .82, 11)):
            q = lip_at(LD, t, sd)
            d = unit(A(q[0] * .9, (q[1] + .5) * 1.0, 0))
            (p,), (n,) = cast(A(q[0], q[1], q[2] - .235 - .03 * (i % 2)) + d * .6, -d)
            spot(p, n, (.026, .034)[i % 2], i)
        for i, (x, y, z) in enumerate(((.16, -2.0, 2.33), (.27, -2.0, 2.28), (.72, -2.0, 2.22), (.84, -1.8, 2.08), (.93, -1.6, 1.92))):
            d = unit(A(x * sd * .8, -1, .1))
            (p,), (n,) = cast(A(x * sd, -1.0, z) + d * .8, -d)
            spot(p, n, (.020, .026)[i % 2], i)
    for sd in (1, -1):                                   # two rows down the back, for whoever looks from above
        for i, y in enumerate(np.linspace(-.52, 1.36, 11)):
            x = .60 - .30 * smoothstep(y, .5, 1.4) - .10 * smoothstep(-y, .1, .5)
            (p,), (n,) = cast((x * sd, y, 3.4), (0, 0, -1))
            spot(p, n, (.040, .026)[i % 2] * (1.1 - .25 * max(y, 0)), i)
    m.add(merge(cups, 'skin', 50))
    m.add(merge(lamps, 'glow:' + CYAN))
    # Gills: light deep in the slits
    out = []
    for sd in (1, -1):
        for g in GILL:
            p, n = cast([(2 * sd, y, z) for y, z in g[1:-1]], (-sd, 0, 0), False)
            t = tube(p - n * .062, [.010, .024, .028, .024, .010], sides=6, res=3)
            t.grad(CYAN, CYAN_L, 'z', 1.35, 1.75)
            out.append(ride(t))
    m.add(merge(out, 'glow:' + CYAN))
    # Warts, and rags of skin along the jaw and the flanks
    out = []
    for p, n in outside(120, 5, lambda q, nn: q[1] < 1.35, .115):
        r = rs.uniform(.020, .050)
        g = dome(r, r * .62, 6).aim(p - n * r * .1, n)
        h = (g.v - p) @ n
        g.col[:, :3] = mix(PALE_D if p[2] < 1.2 else WINE, '#f0b8a0' if p[2] < 1.2 else ROSE, smoothstep(h, .0, r * .55))
        out.append(ride(g, p))
    m.add(merge(out, 'skin', 180))
    out = []
    for sd in (1, -1):
        for i, t in enumerate(np.linspace(.03, .86, 17)):
            q = lip_at(LD, t, sd)
            d = unit(A(q[0] * .9, q[1] + .5, 0))
            (p,), (n,) = cast(A(q[0], q[1], q[2] - .165) + d * .6, -d)
            l = rs.uniform(.09, .21) * (1.1 - .3 * t)
            g = leaf(l, l * .42, .014, .012, tip=.35, curve=rs.uniform(-.2, .5), seg=4, sharp=60)
            g.grad(WINE, '#e88a7a', 'z')
            out.append(ride(g.aim(p - n * .02, unit(A(0, 0, -.9) + n * rs.uniform(.35, .9) + A(*rs.uniform(-.3, .3, 3))), n), p))
        for i, y in enumerate(np.linspace(.30, 1.42, 9)):
            p, n = on_side(y, 1.00 + .52 * smoothstep(y, .5, 1.5), sd)
            l = rs.uniform(.10, .22)
            g = leaf(l, l * .40, .014, .012, tip=.35, curve=rs.uniform(-.2, .3), seg=4, sharp=60).grad(WINE, '#e88a7a', 'z')
            out.append(ride(g.aim(p - n * .02, unit(n * .7 + A(0, .7, -.5) + A(*rs.uniform(-.25, .25, 3))), A(0, 0, 1)), p))
    m.add(merge(out, 'skin', 60).surface('leather'))
    # Nostrils: two short tubes over the lip
    for sd in (1, -1):
        d = unit(A(.22 * sd, -1, .25))
        (p,), (n,) = cast(A(.14 * sd, -1.0, 2.33) + d * .8, -d)
        g = lathe([(.050, -.03), (.040, .03), (.042, .065), (.030, .075), (.022, .06), (.018, .02), (0, .02)], 9, sharp=180).aim(p, unit(n + A(.1 * sd, 0, .35)))
        g.paint(WINE).tint(ROSE, smoothstep((g.v - p) @ n, .02, .07) * .7).tint('#0e0612', (np.linalg.norm((g.v - p) - np.outer((g.v - p) @ n, n), axis=1) < .026) * .9)
        m.add(ride(g, p))


def weed(names, pts, blades, seed):
    """Ribbons of kelp that hang along a chain of bones."""
    q = np.random.RandomState(seed)
    c = spline(pts, 6)
    out = []
    for b in range(blades):
        off = q.uniform(-.05, .05, 3)
        n = len(c) - (b % 3)
        t = np.linspace(0, 1, n)
        w = .055 * np.sin(np.pi * np.clip(t * .92 + .10, 0, 1)) ** .6 * q.uniform(.7, 1.1)
        an = q.uniform(0, 3) + t * q.uniform(-2.5, 2.5)
        side = np.stack([np.cos(an), np.sin(an), .3 * np.sin(t * 25 + b)], 1)
        mid = c[:n] + off * (.3 + 2.4 * t[:, None]) + np.stack([.03 * np.sin(t * 9 + b), .03 * np.cos(t * 8 + b), 0 * t], 1)
        v = np.stack([mid - side * w[:, None], mid + side * w[:, None] * .1 + np.cross(side, (0, 0, 1)) * .012, mid + side * w[:, None]], 1).reshape(-1, 3)
        f = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in (0, 1)]
        g, u = thicken(v, f, .010)
        g.col[:, :3] = mix('#1f4a3a', '#8fae4a', smoothstep(t[u // 3], .1, 1))
        g.tint('#c8c86a', (u % 3 == 1) * .35)
        out.append(g)
    g = merge(out, 'skin', 180).surface('membrane', .5)
    m.add(g, bones=names, power=4)


def pilots():
    for i, q in enumerate(PILOT0):
        M = np.array(heading(q))
        o = ORBIT(q)
        G = []
        g = tube([(0, -.150, -.004), (0, -.115, 0), (0, -.045, .004), (0, .04, .003), (0, .115, 0), (0, .16, 0)], [(.012, .014), (.034, .040), (.046, .062), (.040, .052), (.020, .024), (.012, .018)], sides=10, res=3, sharp=180)
        y = g.v[:, 1]
        g.col[:, :3] = mix('#e8fbf4', '#4ac6c0', smoothstep(g.v[:, 2], -.03, .03))
        g.tint('#173a5c', smoothstep(np.sin(y * 62 + .6), .15, .5) * smoothstep(y, -.12, -.09)).tint('#ffcf5a', smoothstep(y, .10, .15) * .8)
        G.append(('b', g.use('skin').surface('scales', .35)))
        fin = lambda p, th=.010: extrude(p, th, 0).rot(0, 0, 90)
        for pts, w in (([(-.11, .015), (-.17, .095), (-.235, .13), (-.19, .02), (-.18, 0), (-.19, -.02), (-.235, -.12), (-.17, -.09), (-.11, -.015)], 't'),
                       ([(.075, .040), (.03, .095), (-.035, .115), (-.09, .075), (-.075, .035)], 'b'), ([(.02, -.045), (-.03, -.098), (-.08, -.070), (-.075, -.025)], 'b')):
            g = fin([(-x, z) for x, z in pts][::1])
            g.v[:, 1] = g.v[:, 1]
            G.append((w, g.grad('#2f9aa8', '#ffcf5a', 'y', .0, .24).use('skin').surface('membrane', .4)))
        for sd in (1, -1):
            g = leaf(.095, .055, .008, .006, tip=.6, seg=3).aim((.040 * sd, -.035, -.012), (.75 * sd, .55, -.25), (0, 0, 1))
            G.append(('b', g.grad('#4ac6c0', '#ffcf5a', 'x', .04 * sd, .11 * sd).use('skin')))
            G.append(('b', ball((.012, .017, .017), 8, 6).move(.031 * sd, -.100, .012).paint('#fff7d8').use('glow:#fff7d8')))
            G.append(('b', ball((.006, .009, .010), 6, 4).move(.042 * sd, -.103, .012).paint('#08121e').use('gem')))
        for w, g in G:
            g.v = g.v * 1.25 @ M.T + o
            m.add(g, f'ptail{i + 1}' if w == 't' else f'pilot{i + 1}')


growths()
weed(['weedA1', 'weedA2'], [(-.62, .98, 3.05), (-.70, 1.08, 2.74), (-.78, 1.24, 2.40)], 5, 3)
weed(['weedB1', 'weedB2'], [(-.52, -1.50, 1.00), (-.54, -1.58, .66), (-.52, -1.56, .34)], 5, 4)
pilots()

# ---------------------------------------------------------------- clips (placeholder)
m.clip('idle', 80, {}, loop=True)
m.clip('attack', 72, {30: {'jaw': (45, 0, 0), 'skull': (-18, 0, 0)}, 40: {'jaw': (-28, 0, 0), 'skull': (0, 0, 0)}}, hit=40)
m.clip('defend', 60, {}, guard=(12, 44))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=32, yaw=35, pitch=6))
