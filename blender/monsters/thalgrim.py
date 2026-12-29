"""Thalgrim, Kraken Admiral: an octopus lord in a grand admiral's coat, with a battery in his own arms.

Every arm lies along a curve on every frame: from under the coat to the ground, along it, and up to whatever it holds.
The slack of the curve is solved so that the arm keeps its length. Sabre, compass, anchor and guns have bones of their
own and the arms follow them.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy  # noqa: F401  (first: it provides mathutils)
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
import forge
from forge import *

HIDDEN = forge.HIDDEN
SKIN, SKIN2, SKIN3, SKIN4 = '#2c70cc', '#78b2f0', '#173f8f', '#cfe6fb'
NIGHT, NIGHT2, NIGHT3 = '#1a2c68', '#2b4a9c', '#0f1b46'
WINE, WINE2, WINE3 = '#a3203f', '#d2465c', '#5c0f2a'
GOLD, GOLD2, GOLD3 = '#e0a53c', '#ffe08c', '#9a6420'
BRONZE, BRONZE2 = '#b8732e', '#f0b566'
STEEL, STEEL2 = '#8fa6c8', '#eef4ff'
PEARL, PINK = '#fff8f0', '#e9cfe0'
GLOW, GLOW2 = '#35f0b4', '#c8fff0'
FOAM, AQUA, SEA, ABYSS, INK = '#ecfffb', '#7df5dc', '#1fb3a6', '#1a4f8f', '#2a1552'
V = lambda *a: np.array(a, float)


def mix(a, b, t):
    """Like the kit's, but either colour may be a row of colours."""
    q = [c if isinstance(c, np.ndarray) and c.ndim > 1 else rgb(c) for c in (a, b)]
    t = np.asarray(t, float)
    t = t[..., None] if t.ndim else t
    return q[0] * (1 - t) + q[1] * t


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def frame3(a, b):
    """Matrix whose first column is a and whose second is b made square to a."""
    a = unit(a)
    b = np.asarray(b, float)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


def unit3(n):
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


HZ0, HZ, BIG = 1.24, 1.98, 1.12                   # where his hips were drawn, where they are, and how much larger the body is


def high(p):
    return (np.asarray(p, float) - V(0, .04, HZ0)) * BIG + V(0, .04, HZ)


class Admiral(Monster):
    """Adds ready-made weights: g.w = ('custom', bone names, one row of weights a vertex).
    While `up` is set, whatever is added is drawn as if he stood low, and lifted onto his long arms (a little larger too)."""
    up = False

    def add(s, g, *a, **k):
        if s.up:
            g = g.copy()
            g.v = high(g.v)
        return super().add(g, *a, **k)

    def _weights(s, g):
        if g.w[0] != 'custom':
            return super()._weights(g)
        out = {}
        for i, n in enumerate(g.w[1]):
            out[n] = out.get(n, 0) + g.w[2][:, i]
        return out

    def _textures(s, *a):
        """The effects must not throw their shade on the body while it is baked."""
        fx = [o for o in bpy.data.objects if o.name.endswith('_fx')]
        for o in fx:
            o.hide_render = True
        super()._textures(*a)
        for o in fx:
            o.hide_render = False


m = Admiral('thalgrim', 'Thalgrim, Kraken Admiral', deck='Fish', attribute='DARK', type='Fish', level=8, atk=2900, defense=2200,
            accent='#46f2c0', range='ranged',
            lore='He has lost eleven ships, and still commands them. '
                 'The charts mark his harbour with a blank space, and captains sail around the blank.')

# ================================================================ skeleton

N_A, N_B = 8, 10                                  # arms, and bones in each
ALEN = 4.75
AL = ALEN / N_B
ANG = [28, 72, 115, 155, -155, -115, -72, -28]    # where each arm leaves the body: 0 in front, towards his left
CMP, ANC, GUN1, FREE1, FREE2, GUN2, GUN3, SAB = range(8)
HOLD = {CMP: 'compass', ANC: 'anchor', GUN1: 'gun1', GUN2: 'gun2', GUN3: 'gun3', SAB: 'sabre'}
radial = lambda i: V(math.sin(math.radians(ANG[i])), -math.cos(math.radians(ANG[i])), 0)
base0 = lambda i: V(0, .04, HZ + .07) + radial(i) * V(.17, .15, 1)            # close together, so that they grow out of one body

m.bone('root', (0, 0, 0), (0, 0, .4))
up_bone = lambda n, a, b, p: m.bone(n, tuple(high(a)), tuple(high(b)), p)
up_bone('hips', (0, .04, 1.25), (0, .04, 1.52), 'root')
up_bone('waist', (0, .04, 1.52), (0, .04, 1.82), 'hips')
up_bone('chest', (0, .04, 1.82), (0, .04, 2.28), 'waist')
up_bone('neck', (0, .02, 2.28), (0, -.02, 2.44), 'chest')
up_bone('head', (0, -.02, 2.44), (0, -.02, 2.95), 'neck')
up_bone('dome', (0, .14, 2.86), (0, .62, 2.98), 'head')
for i in range(5):                                                       # the beard, and the two ends of the moustache
    x = (-.26, -.13, 0, .13, .26)[i]
    y = (-.21, -.31, -.34, -.31, -.21)[i]
    up_bone(f'beard{i + 1}', (x, y, 2.44), (x * 1.1, y - .10, 2.06), 'head')
CL = [-128, -64, 0, 64, 128]                                             # cloak columns: 0 behind
for i, a in enumerate(CL):
    d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0)
    p = [V(0, .04, z) + d * r * V(1.12, .92, 1) for z, r in ((2.12, .50), (1.62, .66), (1.12, .84))]
    up_bone(f'clk{i + 1}a', tuple(p[0]), tuple(p[1]), 'chest')
    up_bone(f'clk{i + 1}b', tuple(p[1]), tuple(p[2]), f'clk{i + 1}a')
arms = []
for i in range(N_A):
    b = base0(i)
    arms.append(m.chain(f'arm{i + 1}_', [b + radial(i) * AL * k for k in range(N_B + 1)], 'hips'))
REST = {h: V(-5 + 2 * k, -7, 1.5) for k, h in enumerate(('compass', 'anchor', 'gun1', 'gun2', 'gun3', 'sabre'))}
for h, p in REST.items():
    m.bone(h, tuple(p), tuple(p + V(0, -.3, 0)), 'root')                  # held at the head; pointing to -Y

# ================================================================ kit

def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


smax = lambda a, b, k: -smin(-a, -b, k)
def pipe(p, pts, r, res=7):
    """Distance to a smooth tapering limb."""
    c = spline(np.column_stack([pts, r]), res)
    lo, hi = (c[:, :3] - c[:, 3:]).min(0) - .1, (c[:, :3] + c[:, 3:]).max(0) + .1
    far = np.linalg.norm(np.maximum(np.maximum(lo - p, p - hi), 0), axis=1) + .1     # beyond any soft join: no need to be exact
    near = far <= .1
    if not near.all():
        far[near] = pipe(p[near], pts, r, res) if near.any() else 0
        return far
    d = np.full(len(p), 9.0)
    for a, b in zip(c[:-1], c[1:]):
        ab = b[:3] - a[:3]
        t = np.clip((p - a[:3]) @ ab / (ab @ ab), 0, 1)
        d = np.minimum(d, np.linalg.norm(p - a[:3] - t[:, None] * ab, axis=1) - a[3] - (b[3] - a[3]) * t)
    return d


def oval(x, y, a, b):
    """Distance to an ellipse of half axes a, b (arrays)."""
    k0, k1 = np.hypot(x / a, y / b), np.hypot(x / a ** 2, y / b ** 2) + 1e-9
    return np.where(k0 < 1e-3, -np.minimum(a, b), k0 * (k0 - 1) / k1)


def ell(p, c, r):
    q = (p - c) / r
    k0, k1 = np.linalg.norm(q, axis=1), np.linalg.norm(q / r, axis=1) + 1e-9
    return k0 * (k0 - 1) / k1


def grad3(fn, p, e=1e-3):
    return np.stack([fn(p + V(*(e * (k == i) for k in range(3)))) - fn(p - V(*(e * (k == i) for k in range(3)))) for i in range(3)], 1) / (2 * e)


def nets(fn, lo, hi, h):
    """Surface nets on a regular grid, then drawn onto the true surface."""
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
    n = [len(a) for a in ax]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    D = np.concatenate([fn(q) for q in np.array_split(P, max(1, len(P) // 200000))]).reshape(n)
    S = D < 0
    C = sum(S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k].astype(int) for i in (0, 1) for j in (0, 1) for k in (0, 1))
    cell = np.argwhere((C > 0) & (C < 8))
    idx = np.full([q - 1 for q in n], -1)
    idx[tuple(cell.T)] = np.arange(len(cell))
    v = np.stack([ax[k][cell[:, k]] for k in range(3)], 1) + h / 2
    f = []
    for k in range(3):
        a, b = (k + 1) % 3, (k + 2) % 3
        s0, s1 = [slice(None)] * 3, [slice(None)] * 3
        s0[k], s1[k] = slice(0, -1), slice(1, None)
        A, B = S[tuple(s0)], S[tuple(s1)]
        e = np.argwhere(A != B)
        e = e[(e[:, a] > 0) & (e[:, b] > 0) & (e[:, a] < n[a] - 1) & (e[:, b] < n[b] - 1)]
        up = A[tuple(e.T)]
        q = []
        for da, db in ((1, 1), (0, 1), (0, 0), (1, 0)):
            c = e.copy()
            c[:, a] -= da
            c[:, b] -= db
            q.append(idx[tuple(c.T)])
        q = np.stack(q, 1)
        f.append(np.where(up[:, None], q, q[:, ::-1]))
    f = np.vstack(f)
    for _ in range(5):
        g = grad3(fn, v)
        v = v - g * (fn(v) / np.maximum((g * g).sum(1), .2))[:, None]
        # relax along the surface, so that the quads are even
        s, c = np.zeros_like(v), np.zeros(len(v))
        for i in range(4):
            np.add.at(s, f[:, i], v[f[:, (i + 1) % 4]])
            np.add.at(c, f[:, i], 1)
        t = s / np.maximum(c, 1)[:, None] - v
        g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
        inner = c > 3
        if _ < 4:
            v = v + (t - g * (t * g).sum(1)[:, None]) * (.5 * inner)[:, None]
    for _ in range(6):                                                    # iron out the few quads that folded over
        a, b, c, d = (v[f[:, i]] for i in range(4))
        g = grad3(fn, (a + b + c + d) / 4)
        bad = np.unique(f[(unit3(np.cross(c - a, d - b)) * unit3(g)).sum(1) < .5])
        if not len(bad):
            break
        s, c = np.zeros_like(v), np.zeros(len(v))
        for i in range(4):
            np.add.at(s, f[:, i], v[f[:, (i + 1) % 4]] + v[f[:, i - 1]])
            np.add.at(c, f[:, i], 2)
        v[bad] = (s / np.maximum(c, 1)[:, None])[bad]
        for _k in range(2):
            g = grad3(fn, v[bad])
            v[bad] -= g * (fn(v[bad]) / np.maximum((g * g).sum(1), .2))[:, None]
    return Geo(v, f, sharp=180)


def merge(gs):
    """Join parts of one material; keeps custom weights if they share bones."""
    out = gs[0].copy()
    if len(gs) > 1:
        n, vs, fs, cs, ps = 0, [], [], [], []
        for g in gs:
            vs.append(g.v); cs.append(g.col); ps.append(g._p0())
            fs += [tuple(i + n for i in q) for q in g.f]
            n += len(g.v)
        out = Geo(np.vstack(vs), fs, np.vstack(cs), gs[0].mat, gs[0].sharp)
        out.p0, out.surf = np.vstack(ps), gs[0].surf
    return out


def cast(o, d, fn=None, far=.6):
    """Where a ray from inside the body leaves it."""
    o, d = np.asarray(o, float), unit(d)
    t = np.linspace(0, far, 400)
    v = fn(o + t[:, None] * d)
    i = np.nonzero(v > 0)[0][0]
    t = np.linspace(t[i - 1], t[i], 30)
    p = o + t[np.argmin(np.abs(fn(o + t[:, None] * d)))] * d
    return p, unit(grad3(fn, p[None])[0])


def fin(lead, trail, side, th=.03, nu=18, nv=26, c0=STEEL, c1=STEEL, c2=STEEL2, rays=6, tipw=.72, edge=None, taper=.85):
    """A clean blade of a fin between its leading and trailing edge (points from root to tip)."""
    L, T = (spline(np.asarray(q, float), 24) for q in (lead, trail))

    def even(c):
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        q = np.linspace(0, 1, nv) * d[-1]
        return np.stack([np.interp(q, d, c[:, j]) for j in range(3)], 1)
    L, T, side = even(L), even(T), unit(side)
    s = (1 - np.cos(np.linspace(0, np.pi, nu))) / 2
    pr = 1.75 * np.sqrt(s) * (1 - s) ** .9 * 1.35
    rings, col = [], []
    for i in range(nv):
        v = i / (nv - 1)
        rib = 1 - .16 * smoothstep(s, .18, .4) * (.5 + .5 * np.cos(s * rays * 2 * np.pi)) * (1 - v) ** .5
        t = th * (1 - taper * v ** 1.2) * pr * rib
        c = L[i] + np.outer(s, T[i] - L[i])
        rings.append(np.vstack([c + np.outer(t, side), (c - np.outer(t, side))[-2:0:-1]]))
        a = mix(mix(c0, c1, smoothstep(v, .0, .6)), c2, smoothstep(v + .10 * s, tipw - .02, tipw + .03))
        ray = smoothstep(np.cos(s * rays * 2 * np.pi), .55, .95) * smoothstep(s, .2, .4) * (v < tipw - .06) * (1 - v)
        a = np.broadcast_to(a, (nu, 3)) * (1 - ray[:, None] * .55) + rgb(c0) * ray[:, None] * .55
        col.append(np.vstack([a, a[-2:0:-1]]))
    g = forge._stitch(rings, True, 60)
    c = np.ones((len(g.v), 4))
    cc = np.vstack(col)
    c[:len(cc), :3] = cc
    c[len(cc), :3], c[len(cc) + 1, :3] = cc[0], cc[-1]
    g.col = c
    return g.use('skin').surface('smooth', 1, .3)




def pearl(p, r, bone, seg=9):
    g = ball(r, seg, seg * 2 // 3).paint(PEARL).tint(PINK, lambda v, n: smoothstep(-n[:, 2], -.1, .9)).tint('#cfeffc', lambda v, n: smoothstep(n[:, 2], .4, 1) * .5)
    g = g.move(*p).use('gem').surface('smooth', 1, .2)
    if bone:
        m.add(g, bone)
    return g


def rope(pts, r, cols=(GOLD, GOLD2), sides=6, res=3, mat='metal', closed=False, flat=1.0):
    """A rounded trim along a line. Thin trims need five sides at most: the web model then keeps its triangles for the arms."""
    sides = min(sides, 5)
    res = min(res, 3)
    P = np.asarray(pts, float)
    if closed:
        P = np.vstack([P, P[:1]])
    g = tube(P, [(r, r * flat)] * len(P), sides, res, sharp=180)
    n = g.normals()
    return g.paint(cols[0]).tint(cols[1], smoothstep(n[:, 2] - n[:, 1] * .3, .2, .9)).use(mat)


def turned(o, d, pr, cols, mat, seg=20, face=(0, -1, 0)):
    """A turned part: profile [(t, radius)...] along d from o; cols (from, to)."""
    g = lathe([(r, t) for t, r in pr], min(seg, 26), 1, sharp=50).grad(cols[0], cols[1], 'z')
    return g.aim(o, d, face).use(mat)


def shell_of(fn, us, vs, thick, col, lining=None, mat='cloth', sharp=180):
    """A sheet of cloth from fn(u, v) -> point, with its own lining colour. col: fn(u, v) -> colour rows, or one colour."""
    P = np.array([[fn(u, v) for u in us] for v in vs])
    n, k = P.shape[:2]
    p = P.reshape(-1, 3)
    N = unit3(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)).reshape(-1, 3))
    if (N * (p - V(0, .04, 0)) * V(1, 1, 0)).sum() < 0:
        N = -N
    f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
    lp_ = list(range(k)) + [i * k + k - 1 for i in range(1, n)] + [(n - 1) * k + j for j in range(k - 2, -1, -1)] + [i * k for i in range(n - 2, 0, -1)]
    o = n * k
    fs = [(lp_[i], lp_[(i + 1) % len(lp_)], lp_[(i + 1) % len(lp_)] + o, lp_[i] + o) for i in range(len(lp_))]
    g = Geo(np.vstack([p, p - N * thick]), f + [tuple(x + o for x in q)[::-1] for q in f] + fs, sharp=sharp)
    if (g.normals()[:o] * N).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    c = np.ones((2 * o, 4))
    c[:, :3] = rgb(col) if isinstance(col, str) else 1
    if not isinstance(col, str):
        c[:o, :3] = np.array([[col(u, v) for u in us] for v in vs]).reshape(-1, 3)
        c[o:, :3] = c[:o, :3]
    if lining:
        c[o:, :3] = rgb(lining)
    g.col = c
    return g.use(mat).surface('smooth', 1, .3)


# ================================================================ head
m.up = True

EC, ER = V(.215, -.225, 2.63), .092


def field(p):
    p = np.array(p, float)
    p[:, 0] = np.abs(p[:, 0])
    d = ell(p, V(0, -.05, 2.56), V(.30, .29, .26))
    d = smin(d, pipe(p, [V(0, .02, 2.70), V(0, .16, 2.90), V(0, .40, 3.02), V(0, .66, 2.95), V(0, .80, 2.80)], [.31, .345, .335, .25, .12]), .10)
    d = smin(d, pipe(p, [V(.05, -.30, 2.74), V(.17, -.31, 2.76), V(.29, -.20, 2.79), V(.34, -.05, 2.77)], [.035, .058, .060, .035]), .05)     # brow
    d = smin(d, ell(p, V(.18, -.24, 2.50), V(.13, .10, .09)), .06)                                                                             # cheek
    d = smin(d, pipe(p, [V(0, .02, 2.20), V(0, .0, 2.45)], [.20, .22]), .08)
    e = np.linalg.norm(p - EC, axis=1) - ER * 1.02
    return smax(d, -e, .015)


g = nets(field, V(-.48, -.44, 2.26), V(.48, .98, 3.42), .0412)
p, n = g.v, unit3(grad3(field, g.v))
g.paint(SKIN).tint(SKIN2, smoothstep(n[:, 2], .1, 1) * .65).tint(SKIN3, smoothstep(-n[:, 2], .0, .9) * .6)
g.tint(SKIN4, smoothstep(2.60 - p[:, 2] + p[:, 1] * -.12, .0, .12) * smoothstep(-n[:, 1], .1, .6) * .75)
e = np.linalg.norm(np.abs(p) * V(1, 0, 0) + p * V(0, 1, 1) - EC, axis=1)
g.tint('#0c1c44', smoothstep(e, ER * 1.34, ER * 1.12))
m.add(g.skin(['neck', 'head', 'dome'], 4).surface('smooth', 1, .4))

for k in range(4):                                       # an even row of pale ovals down each side of the dome
    P_, N_ = cast(V(0, .10 + .165 * k, 2.90), (1, 0, .62 - .06 * k), field)
    m.add(ball((.050 - .006 * k, .085 - .009 * k, .012), 10, 4).aim(P_, N_, (0, 0, 1)).paint(SKIN4).surface('smooth', 1, .2), 'dome', mirror=True)
look = unit(V(.42, -.88, -.05))
b = ball(ER, 18, 10)
q = b.v / ER
b.paint('#0c8f78').tint('#35e0b4', smoothstep(np.hypot(q[:, 0], q[:, 1]), .30, .62))
m.add(ball((.050, .020, .012), 18, 8).aim(EC + look * (ER - .001), look).paint('#04110f').use('gem').surface('smooth', 1, .1), 'head', mirror=True)
b.tint('#07231f', smoothstep(np.degrees(np.arccos(np.clip(q[:, 2], -1, 1))), 66, 72))
m.add(b.aim(EC, look).use('glow:#46f2c0'), 'head', mirror=True)
m.add(ball(.016, 10, 6).paint('#ffffff').move(*(EC + unit(look + V(.22, 0, .34)) * ER)).use('glow:#ffffff'), 'head', mirror=True)
# lids
ax_ = unit(np.cross(look, (0, 0, 1)))
ax_ = -ax_ if ax_[1] > 0 else ax_
up_ = np.cross(ax_, look)
up_ = up_ if up_[2] > 0 else -up_
rows = []
for r_ in (ER + .004, ER + .020):
    for j in np.linspace(0, 1, 7):
        row = []
        for t in np.linspace(-1, 1, 23):
            az, low = math.radians(100 * t), 26 - 22 * t
            el = math.radians(low + (125 - low) * j)
            row.append(EC + r_ * unit(ax_ * math.sin(az) * math.cos(el * .6) + unit(look * math.cos(el) + up_ * math.sin(el)) * math.cos(az)))
        rows.append(row)
P = np.array(rows).reshape(-1, 3)
n, k = 7, 23
fc = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
g = Geo(P, fc + [tuple(x + n * k for x in q)[::-1] for q in fc] + [(j, j + n * k, j + 1 + n * k, j + 1) for j in range(k - 1)], sharp=60)
if (g.normals()[-k * 4:] * (P[-k * 4:] - EC)).sum() < 0:
    g.f = [q[::-1] for q in g.f]
m.add(g.paint(SKIN3).surface('smooth', 1, .3), 'head', mirror=True)

# beard: nine short arms, longest in the middle; and a moustache with curled ends
for i in range(9):
    a = math.radians(-66 + 16.5 * i)
    d = V(math.sin(a), -math.cos(a), 0)
    o = V(0, -.05, 2.455) + d * V(.235, .235, 0)
    L_ = .50 - .16 * abs(math.sin(a)) ** 1.5
    sg = 1 if i % 2 else -1
    pts = [o - d * .03 + V(0, 0, .02), o + d * .055 + V(0, 0, -.06), o + d * .075 + V(0, 0, -L_ * .55), o + d * .115 + V(sg * .02, 0, -L_ * .85), o + d * .185 + V(sg * .035, 0, -L_ * .93), o + d * .205 + V(sg * .03, 0, -L_ * .80)]
    g = tube(pts, [.050, .052, .040, .028, .020, .010], 8, 2, sharp=180)
    t = smoothstep(2.46 - g.v[:, 2], 0, L_)
    g.col[:, :3] = mix(SKIN, SKIN4, t) if i % 2 == 0 else mix(SKIN3, SKIN2, t)
    nm = [f'beard{j + 1}' for j in range(5)]
    g.skin(['head', nm[min(4, int(i / 1.8))]], 3)
    m.add(g.surface('smooth', 1, .3))
g = tube([V(.045, -.335, 2.505), V(.13, -.375, 2.48), V(.25, -.36, 2.455), V(.36, -.30, 2.50), V(.405, -.27, 2.585), V(.36, -.265, 2.635), V(.325, -.275, 2.60)], [.030, .052, .046, .034, .024, .017, .009], 8, 3, sharp=180)
g.paint(SKIN2).tint(SKIN4, smoothstep(np.abs(g.v[:, 0]), .15, .40))
m.add(g.surface('smooth', 1, .3), 'head', mirror=True)

# ---------------------------------------------------------------- the two-pointed hat
HT = lambda p: (np.asarray(p, float) @ np.array(Euler((math.radians(-6), 0, 0)).to_matrix()).T) + V(0, .06, 3.075)


def leaf_(s, lift=0.0):
    def fn(u, v):
        w = max(1 - abs(u) ** 2.3, 0)
        y = s * (.265 * w ** .75 * (1 - .20 * v) + .012 + lift)
        return HT((u * .70, y, -.06 * w - .075 * abs(u) ** 3 + v * (.40 * w ** .8 + .055)))
    return fn


us, vs = np.linspace(-1, 1, 33), np.linspace(0, 1, 6)
for s, hh in ((-1, 1), (1, 1)):
    g = shell_of(leaf_(s), us, vs, .030, lambda u, v: mix(NIGHT3, NIGHT, .3 + .7 * v), None)
    m.add(g, 'head')
    f_ = leaf_(s, .004)
    m.add(rope([f_(u, 1.0) for u in np.linspace(-1, 1, 25)], .021, sides=7, res=1), 'head')
    m.add(rope([f_(u, .80) + V(0, s * .008, 0) for u in np.linspace(-.90, .90, 23)], .010, sides=5, res=1), 'head')
g = ball((.40, .235, .22), 24, 10)
m.add(g.move(0, 0, .05).warp(HT).paint(NIGHT3).tint(NIGHT, smoothstep(g.v[:, 2], 3.10, 3.3)).use('cloth').surface('smooth', 1, .3), 'head')
for q in (1, -1):
    pearl(HT((q * .715, 0, -.035)), .040, 'head')
# cockade on the front leaf: a pleated rosette and a glowing pearl; an anchor on the back leaf
o = leaf_(-1, .02)(.0, .46)
a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
rs = [np.array([[0, 0, .035]])] + [np.stack([r * np.cos(a), r * np.sin(a), h + .010 * np.cos(12 * a) * (r > .05)], 1) for r, h in ((.05, .036), (.085, .030), (.118, .018), (.120, .0))]
g = forge._stitch(rs, True, 60)
rr = np.hypot(g.v[:, 0], g.v[:, 1])
g.paint(WINE).tint(WINE2, smoothstep(rr, .06, .09)).tint(GOLD2, smoothstep(rr, .106, .112))
m.add(g.aim(o, (0, -1, -.05)).use('cloth').surface('smooth'), 'head')
m.add(ball(.036, 14, 9).move(*(o + V(0, -.042, 0))).paint(GLOW).tint(GLOW2, lambda v, n: smoothstep(n[:, 2], .2, .9)).use('glow:#46f2c0'), 'head')


def anchor_badge(P, x, y, n, k, bone, r=.011):
    """A small flat anchor of trim: P middle, axes x and y, scale k."""
    at = lambda a, b: P + x * a * k + y * b * k + n * .006
    m.add(rope([at(0, .78), at(0, -.80)], r * 1.25, sides=8, res=3), bone)
    m.add(rope([at(-.36, .48), at(.36, .48)], r, sides=8, res=3), bone)
    m.add(rope([at(-.62, -.22), at(-.52, -.58), at(0, -.84), at(.52, -.58), at(.62, -.22)], r * 1.25, sides=8, res=5), bone)
    a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    m.add(rope([at(.17 * math.sin(t), .95 + .17 * math.cos(t)) for t in a], r * .9, sides=6, res=2, closed=True), bone)
    for s in (1, -1):
        g = tube([at(s * .62, -.02), at(s * .64, -.20), at(s * .50, -.38)], [0, r * 2.6, 0], 8, 4, sharp=180)
        m.add(g.paint(GOLD2).use('metal'), bone)


fb = leaf_(1, .016)
anchor_badge(fb(0, .48), V(-1, 0, 0), unit(fb(0, .7) - fb(0, .3)), V(0, 1, 0), .115, 'head', .009)

# ================================================================ coat

TR = np.array([(.98, .60, .54), (1.10, .55, .50), (1.25, .47, .42), (1.40, .40, .355), (1.54, .365, .315), (1.70, .375, .315), (1.88, .425, .335), (2.05, .465, .335), (2.18, .43, .295), (2.28, .30, .235), (2.34, .235, .215)])
TRS = spline(TR, 8)


def T(a, z, lift=0.0, fold=0.0):
    """Point on the coat: angle a (0 in front, towards his left), height z."""
    x, y = (float(np.interp(z, TRS[:, 0], TRS[:, k])) for k in (1, 2))
    f = 1 + fold * math.cos(9 * a) * smoothstep(z, 1.45, 1.0)
    return V(math.sin(a) * (x * f + lift), .04 - math.cos(a) * (y * f + lift), z)


us = np.linspace(-math.pi, math.pi, 73)
# body: a wine waistcoat under a midnight coat that opens in front
open_ = lambda z: float(np.interp(z, [.98, 1.25, 1.54, 1.80, 2.10, 2.30], [.95, .66, .30, .42, .52, .42]))
g = shell_of(lambda u, v: T(u, 1.10 + (2.30 - 1.10) * v), np.linspace(-1.1, 1.1, 17), np.linspace(0, 1, 14), .03, lambda u, v: mix(WINE3, WINE, smoothstep(v, 0, .6)))
m.add(g.skin(['hips', 'waist', 'chest'], 4))


def coat(u, v):
    z = .98 + (2.30 - .98) * v
    o = open_(z)
    return T(math.pi + u * (math.pi - o), z, .030, .055)


us, vs = np.sin(np.linspace(-1, 1, 35) * math.pi / 2), np.linspace(0, 1, 13)
g = shell_of(coat, us, vs, .028, lambda u, v: mix(mix(NIGHT, NIGHT2, smoothstep(v, .2, .9) * .5), NIGHT3, smoothstep(.35, 0, v) * .5), WINE)
CB = ['hips', 'waist', 'chest']
m.add(g.skin(CB, 4))
lift = lambda p, d: p + unit((p - V(0, .04, p[2])) * V(1, 1, 0)) * d
for q in (1, -1):                                        # broad gold braid down both front edges, and round the hem
    pts = [lift(coat(q * .985, v), .012) for v in np.linspace(0, 1, 18)]
    m.add(rope(pts, .024, sides=6, res=2).skin(CB, 4))
    pts = [lift(coat(q * .93, v), .008) for v in np.linspace(.035, .55, 14)]
    m.add(rope(pts, .010, (GOLD3, GOLD), sides=6, res=2).skin(CB, 4))
m.add(rope([lift(coat(u, .0), .010) for u in np.linspace(-1, 1, 49)], .026, sides=6, res=1).skin(CB, 4))
# lapels: turned-back wine fronts on the chest, edged with gold
for q in (1, -1):
    def lap(u, v, q=q):
        z = 1.62 + (2.25 - 1.62) * v
        o = open_(z)
        return T(q * (o + u * (.10 + .34 * math.sin(math.pi * min(v * .86 + .06, 1)) ** .8)), z, .050 + .014 * math.sin(math.pi * u))
    g = shell_of(lap, np.linspace(0, 1, 6), np.linspace(0, 1, 11), .018, lambda u, v: mix(WINE, WINE2, .25 + .5 * u))
    m.add(g.skin(['waist', 'chest'], 4))
    m.add(rope([lift(lap(1, v), .006) for v in np.linspace(0, 1, 18)], .013, sides=6, res=2).skin(['waist', 'chest'], 4))
    for j in range(4):                                   # brass buttons in two rows
        z = 1.72 + .135 * j
        p = T(q * (.16 + .035 * j), z, .012)
        d = unit((p - V(0, .04, z)) * V(1, 1, 0))
        m.add(turned(p, d, [(0, 0), (0, .034), (.012, .036), (.020, .026), (.030, .016), (.034, 0)], (GOLD, GOLD2), 'metal', 16), 'chest' if z > 1.82 else 'waist')
for j in range(4):                                       # frogging between them
    z = 1.72 + .135 * j
    m.add(rope([T(t * (.13 + .035 * j), z - .012 * (1 - t * t), .016) for t in np.linspace(-1, 1, 9)], .0105, sides=6, res=2), 'chest' if z > 1.82 else 'waist')
# sash and buckle
rows = [[T(a, 1.535 + dz + .015 * math.cos(a), .042 + off) for a in np.linspace(-math.pi, math.pi, 41)[:-1]] for dz, off in ((-.075, -.02), (-.078, .004), (-.045, .014), (-.01, .008), (.01, .008), (.045, .014), (.078, .004), (.075, -.02))]
g = loft(np.array(rows), sharp=60)
g.f += [(i * 40 + 39, i * 40, (i + 1) * 40, (i + 1) * 40 + 39) for i in range(len(rows) - 1)]
if (g.normals() * (g.v - V(0, .04, 1.535))).sum() < 0:
    g.f = [q[::-1] for q in g.f]
m.add(g.paint(WINE).tint(WINE2, np.isin(np.repeat(np.arange(8), 40), (2, 5))).use('cloth').surface('smooth'), 'waist')
o = T(0, 1.55, .068)
g = ring(.082, .017, 32, 8).scale(1.12, 1, 1).aim(o, (0, -1, 0)).grad(GOLD, GOLD2, 'z').use('metal')
m.add(g, 'waist')
m.add(ball((.066, .026, .058), 20, 12).move(*o).paint('#0fae8e').tint(GLOW2, lambda v, n: smoothstep(n[:, 2], .1, .9)).use('glow:#46f2c0'), 'waist')
# high collar
def coll(u, v):
    a = math.pi + u * (math.pi - .50)
    r = .262 + .085 * v ** 1.4
    return V(math.sin(a) * r * 1.08, .035 - math.cos(a) * r, 2.265 + (.255 - .10 * abs(u) ** 3) * v)


g = shell_of(coll, np.linspace(-1, 1, 33), np.linspace(0, 1, 5), .022, lambda u, v: mix(NIGHT, NIGHT2, v * .6), WINE)
m.add(g, 'chest')
m.add(rope([coll(u, 1.0) for u in np.linspace(-1, 1, 31)], .018, sides=8, res=2), 'chest')

# ================================================================ cloak: the greatcoat worn over the shoulders

CZ = np.array([(0, .245, 2.325), (.08, .37, 2.285), (.18, .50, 2.20), (.30, .575, 2.05), (.50, .665, 1.78), (.75, .80, 1.44), (1.0, .94, 1.12)])
CZS = spline(CZ, 8)


def cloak(u, v, lift=0.0):
    """u -1..1 round the back from his right front edge to his left one, v 0..1 from collar to hem."""
    a = math.radians(142) * u
    r, z = (float(np.interp(v, CZS[:, 0], CZS[:, k])) for k in (1, 2))
    fold = .050 * smoothstep(v, .25, 1) * math.cos(u * math.pi * 7)
    r = r * (1 + fold) + lift
    return V(math.sin(a) * r * 1.14, .04 + math.cos(a) * r * .90, z + .02 * abs(u) ** 4)


us, vs = np.linspace(-1, 1, 64), np.linspace(0, 1, 12)
g = shell_of(cloak, us, vs, .026, lambda u, v: mix(mix(NIGHT2, NIGHT, smoothstep(v, .05, .5)), NIGHT3, smoothstep(v, .55, 1.0) * .55), WINE)
KB = ['chest'] + [f'clk{i + 1}{q}' for i in range(5) for q in 'ab']
m.add(g.skin(KB, 4))
for pts, r_, c in (([cloak(u, 1.0, .006) for u in np.linspace(-1, 1, 64)], .028, (GOLD, GOLD2)), ([cloak(u, .925, .010) for u in np.linspace(-.955, .955, 61)], .012, (GOLD3, GOLD)),
                   ([cloak(-1, v, .004) for v in np.linspace(.03, 1, 20)], .024, (GOLD, GOLD2)), ([cloak(1, v, .004) for v in np.linspace(.03, 1, 20)], .024, (GOLD, GOLD2))):
    m.add(rope(pts, r_, c, sides=6, res=1).skin(KB, 4))
# short shoulder cape over it, with a scalloped gold edge
def cape(u, v, lift=0.0):
    w = v * (.40 - .030 * (.5 - .5 * math.cos(u * math.pi * 9)))
    return cloak(u * .97, w, .030 + .012 * v + lift)


g = shell_of(cape, np.linspace(-1, 1, 73), np.linspace(0, 1, 6), .020, lambda u, v: mix(NIGHT2, '#1f63c4', smoothstep(v, .1, .8)), WINE)
m.add(g.skin(KB, 4))
m.add(rope([cape(u, 1.0, .004) for u in np.linspace(-1, 1, 73)], .017, sides=6, res=1).skin(KB, 4))
# the badge in the middle of the back: a gold ring of rope, an anchor and a glowing stone
BC = cloak(0, .645, .030)
n_ = unit(np.cross(cloak(.05, .645) - cloak(-.05, .645), cloak(0, .55) - cloak(0, .74)))
n_ = n_ if n_[1] > 0 else -n_
y_ = unit(cloak(0, .55) - cloak(0, .74))
x_ = np.cross(y_, n_)
a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
bb = 'clk3a'
m.add(rope([BC + (x_ * math.cos(t) + y_ * math.sin(t)) * .235 for t in a], .020, sides=8, res=2, closed=True), bb)
for i in range(12):
    t = 2 * math.pi * i / 12
    pearl(BC + (x_ * math.cos(t) + y_ * math.sin(t)) * .235 + n_ * .018, .022, bb, 8)
g = turned(BC - n_ * .018, n_, [(0, 0), (0, .222), (.012, .222), (.020, .10), (.022, 0)], (WINE, WINE2), 'cloth', 36, (0, 0, 1))
m.add(g.surface('smooth'), bb)
anchor_badge(BC + n_ * .016, x_, y_, n_, .165, bb, .014)

# epaulettes: a gold board, a rolled rim and an even fringe of pearls
for q in (1, -1):
    o = V(q * .50, .03, 2.262)
    d = unit(V(q * .42, 0, 1))
    g = turned(o, d, [(0, 0), (-.01, .185), (.012, .200), (.034, .192), (.044, .150), (.052, .08), (.054, 0)], (GOLD, GOLD2), 'metal', 24)
    m.add(g, 'chest')
    m.add(ring(.196, .022, 28, 6).aim(o + d * .008, d).grad(GOLD3, GOLD2, 'z').use('metal'), 'chest')
    m.add(ring(.115, .010, 24, 5).aim(o + d * .050, d).paint(GOLD2).use('metal'), 'chest')
    m.add(ball((.048, .048, .030), 12, 6).aim(o + d * .056, d).paint(GLOW).tint(GLOW2, lambda v, n: smoothstep(n[:, 2], .3, 1)).use('glow:#46f2c0'), 'chest')
    for i in range(11):
        t = math.radians(-110 + 22 * i)
        r = V(math.cos(t) * q, math.sin(t), 0)
        r = unit(r - d * (r @ d))
        for j, (s_, h) in enumerate(((.034, .0), (.028, .064))):
            pearl(o + r * (.205 + .010 * j) + V(0, 0, -.020 - h), s_, 'chest', 6)

# ================================================================ arms
m.up = False

arad = lambda s: .205 * (1 - s / ALEN) ** .74 + .046
tail_n = 62
for i in range(N_A):
    b, d = base0(i), radial(i)
    sv = np.concatenate([[-.16, -.08], np.linspace(0, ALEN - .02, tail_n)])
    if i in HOLD:
        rr = [arad(max(s, 0)) for s in sv]
    else:
        rr = [arad(max(s, 0)) * (1 if s < ALEN - .5 else max(.25, (ALEN - s) / .5) ** .7) for s in sv]
    g = tube([b + d * s for s in sv], rr, 14, 1, up=(0, 0, 1), sharp=180)
    sg = (g.v - b) @ d
    side = np.cross(d, (0, 0, 1))
    w, z = (g.v - b) @ side, g.v[:, 2] - b[2]
    ra = np.array([arad(max(s, 0)) for s in np.clip(sg, 0, ALEN)])
    g.paint(SKIN).tint(SKIN2, smoothstep(z / ra, .1, .95) * .5).tint(SKIN4, smoothstep(-z / ra, .25, .55) * .9)
    g.tint(SKIN3, smoothstep(np.abs(z / ra + .10), .34, .12) * .55)
    band_ = np.cos(sg / ALEN * 2 * np.pi * 15)
    g.tint(SKIN3, smoothstep(band_, .55, .9) * smoothstep(z / ra, .15, .45) * .55)
    m.add(g.skin(['hips'] + arms[i], 3).surface('smooth', 1, .4))
    # two ordered rows of suckers that shrink to the tip
    s = .50
    k = 0
    while s < ALEN - .22:
        r = arad(s)
        q = r * .46
        for sd in (1, -1):
            u = unit(side * sd * .56 + V(0, 0, -1))
            o = b + d * (s + (q * .5 if sd > 0 else -q * .5)) + u * r * .955
            bone = arms[i][min(int(s / AL), N_B - 1)]
            t = np.arange(7) * 2 * math.pi / 7
            small = r < .115                                    # near the tips one ring is enough
            g = Geo(np.vstack([np.stack([w_ * q * np.cos(t), w_ * q * np.sin(t), np.full(7, h_)], 1) for w_, h_ in (((1.05, -.012), (.70, q * .40)) if small else ((1.05, -.012), (1.0, q * .34), (.66, q * .40)))]),
                    [(7 * a_ + e_, 7 * a_ + (e_ + 1) % 7, 7 * a_ + 7 + (e_ + 1) % 7, 7 * a_ + 7 + e_) for a_ in ((0,) if small else (0, 1)) for e_ in range(7)], sharp=60)
            m.add(g.aim(o, u, d).paint(SKIN4).surface('smooth', 1, .2), bone)
            g = Geo([(q * .68 * math.cos(t), q * .68 * math.sin(t), q * .42) for t in np.arange(7) * 2 * math.pi / 7], [tuple(range(7))], sharp=60)
            m.add(g.aim(o, u, d).paint(GLOW).use('glow:#46f2c0'), bone)
        s += q * 2.9
        k += 1


def grip_coil(h, r, x0, x1, turns=2.2, r0=.052, axis=1):
    """The tip of an arm wound round a handle that lies along the item's own axis."""
    o = REST[h]
    pts, rr = [], []
    for u in np.linspace(0, 1, int(14 * turns)):
        a = 2 * math.pi * turns * u
        c = V(math.cos(a), 0, math.sin(a)) * (r + r0 * (1 - .55 * u) * .85)
        pts.append(o + V(0, -(x0 + (x1 - x0) * u), 0) + c)
        rr.append(r0 * (1 - .62 * u))
    g = tube(pts, rr, 8, 1, sharp=180)
    m.add(g.paint(SKIN).tint(SKIN2, lambda v, n: smoothstep(n[:, 2], .1, .9) * .6).surface('smooth', 1, .3), h)


# ================================================================ what he carries (each points to -Y from its head)

IT = lambda h, t, x=0, z=0: REST[h] + V(x, -t, z)
F_ = V(0, -1, 0)

# sabre: a broad curved blade, a shell guard and a knuckle bow
h = 'sabre'
g = fin([IT(h, .16, 0, .055), IT(h, .60, 0, .075), IT(h, 1.10, 0, .19), IT(h, 1.62, 0, .46)], [IT(h, .16, 0, -.060), IT(h, .60, 0, -.055), IT(h, 1.14, 0, .045), IT(h, 1.63, 0, .445)], (1, 0, 0), .017, 12, 24, c0=STEEL, c1='#c3d2ea', c2=STEEL2, rays=0, tipw=.55, taper=.5)
m.add(g.use('metal').surface('metal', 1, .3), h)
m.add(rope([IT(h, .20, 0, .012), IT(h, .60, 0, .025), IT(h, 1.02, 0, .115), IT(h, 1.34, 0, .25)], .0125, (GLOW, GLOW2), 6, 6, 'glow:#46f2c0', flat=1.9), h)
m.add(turned(IT(h, -.24), F_, [(0, 0), (0, .036), (.02, .040), (.05, .030), (.09, .034), (.14, .030), (.19, .034), (.24, .030), (.29, .034), (.36, .030), (.36, 0)], (WINE3, WINE), 'cloth', 20).surface('smooth'), h)
m.add(turned(IT(h, .10), F_, [(0, 0), (0, .05), (.012, .115), (.028, .122), (.040, .10), (.062, .062), (.075, .0)], (GOLD, GOLD2), 'metal', 32), h)
m.add(rope([IT(h, .125, 0, -.105), IT(h, .02, 0, -.150), IT(h, -.14, 0, -.135), IT(h, -.24, 0, -.030)], .017, sides=8, res=6), h)
pearl(IT(h, -.275), .046, h, 14)
grip_coil(h, .034, -.20, .07)

# compass: an open case with a pearl dial and a needle of light
h = 'compass'
Cc = REST[h] + V(0, -.20, 0)
up = V(0, 0, 1)
m.add(turned(Cc - up * .055, up, [(0, 0), (0, .16), (.02, .225), (.06, .245), (.095, .245), (.105, .228), (.082, .215)], (GOLD3, GOLD2), 'metal', 40), h)
m.add(turned(Cc + up * .012, up, [(0, 0), (0, .214), (.014, .214), (.018, .12), (.018, 0)], (PEARL, PEARL), 'bone', 36).surface('smooth', 1, .1), h)
m.add(ring(.150, .006, 32, 6).aim(Cc + up * .030, up).paint(NIGHT).use('metal'), h)
for k in range(8):
    a = math.pi * k / 4
    d = V(math.sin(a), -math.cos(a), 0)
    L_ = .185 if k % 2 == 0 else .12
    w = np.cross(d, up) * (.030 if k % 2 == 0 else .020)
    q = Cc + up * .030
    g = Geo([q, q + d * L_ * .22 + w, q + d * L_, q + d * L_ * .22 - w, q + d * L_ * .3 + up * .010], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], sharp=20).paint(NIGHT if k % 2 == 0 else WINE)
    m.add(g.use('metal'), h)
d = unit(V(.35, -1, 0))
w = np.cross(d, up) * .024
q = Cc + up * .052
g = Geo([q + w, q + d * .20, q - w, q - d * .20, q + up * .016, q - up * .008], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], sharp=20).paint(GLOW)
m.add(g.tint(GLOW2, smoothstep((g.v - q) @ d, 0, .2)).use('glow:#46f2c0'), h)
LD = unit(V(0, -.62, .80))                                     # the lid stands open at the far side
Lc = Cc + V(0, -.245, .045) + LD * .235
nl = unit(np.cross(LD, (1, 0, 0)))
nl = nl if nl[1] > 0 else -nl
m.add(turned(Lc - nl * .03, nl, [(0, 0), (.004, .12), (.018, .215), (.036, .240), (.052, .235), (.040, .20), (.024, .10), (.020, 0)], (GOLD, GOLD2), 'metal', 40, (0, 0, 1)), h)
m.add(ring(.150, .010, 32, 6).aim(Lc - nl * .012, nl, (0, 0, 1)).paint(GOLD2).use('metal'), h)
m.add(ball((.05, .05, .02), 14, 8).aim(Lc - nl * .020, nl, (0, 0, 1)).paint(GLOW).use('glow:#46f2c0'), h)
m.add(turned(REST[h] + V(0, .10, 0), F_, [(0, 0), (0, .030), (.10, .034), (.13, .028), (.13, 0)], (GOLD3, GOLD), 'metal', 16), h)
grip_coil(h, .032, -.11, .02, 1.4, .044)

# anchor: held by the shank below the stock, flukes down (-Y here is down)
h = 'anchor'
m.add(turned(IT(h, -.36), F_, [(0, 0), (0, .046), (.03, .056), (.10, .050), (.60, .046), (1.02, .062), (1.10, .058), (1.12, 0)], ('#5a6f9c', '#8ba2cc'), 'metal', 18), h)
for q in (1, -1):
    pts = [IT(h, .74, 0, 0), IT(h, .72, q * .20, 0), IT(h, .60, q * .40, 0), IT(h, .40, q * .53, 0), IT(h, .26, q * .57, 0)]
    m.add(tube(pts, [(.066, .060), (.062, .052), (.054, .044), (.042, .034), (.0, .0)], 10, 4, up=(0, 0, 1), sharp=180).paint('#6c82b0').tint('#a9bfe4', lambda v, n: smoothstep(n[:, 1], .1, .9)).use('metal'), h)
    g = fin([IT(h, .60, q * .30, 0), IT(h, .42, q * .36, 0), IT(h, .20, q * .575, 0)], [IT(h, .56, q * .56, 0), IT(h, .40, q * .64, 0), IT(h, .205, q * .58, 0)], (0, 0, 1), .034, 14, 14, c0=GOLD3, c1=GOLD, c2=GOLD2, rays=0, tipw=.6)
    m.add(g.use('metal'), h)
m.add(turned(IT(h, -.24, -.36), (1, 0, 0), [(0, 0), (0, .040), (.05, .046), (.10, .034), (.32, .044), (.40, .044), (.62, .034), (.67, .046), (.72, .040), (.72, 0)], (WINE, WINE2), 'cloth', 18, (0, 0, 1)).surface('smooth'), h)
for q in (1, -1):
    m.add(ball(.052, 14, 9).move(*IT(h, -.24, q * .385)).paint(GOLD).tint(GOLD2, lambda v, n: smoothstep(n[:, 1], .1, .9)).use('metal'), h)
m.add(ring(.105, .020, 28, 8).rot(0, 0, 0).move(*IT(h, -.47)).grad(GOLD3, GOLD2, 'y').use('metal'), h)
g = ball((.052, .052, .052), 16, 10).move(*IT(h, .74)).paint(GLOW).tint(GLOW2, lambda v, n: smoothstep(n[:, 2], .2, .9)).use('glow:#46f2c0')
m.add(g.scale(1, 1, 1), h)
grip_coil(h, .050, -.13, .14, 2.0, .056)

# three short guns
for h in ('gun1', 'gun2', 'gun3'):
    pr = [(-.36, 0), (-.36, .030), (-.335, .046), (-.31, .030), (-.285, .070), (-.262, .150), (-.225, .172), (-.19, .176), (-.175, .160), (-.05, .152), (-.045, .170), (-.015, .170), (-.010, .148), (.20, .128), (.205, .146), (.235, .146),
          (.24, .124), (.40, .114), (.44, .132), (.475, .165), (.505, .170), (.515, .150), (.510, .100), (.36, .088), (.34, 0)]
    g = lathe([(r, t) for t, r in pr], 18, 1, sharp=50).aim(REST[h], F_)
    t = REST[h][1] - g.v[:, 1]
    r = np.hypot(g.v[:, 0] - REST[h][0], g.v[:, 2] - REST[h][2])
    g.paint(BRONZE).tint(BRONZE2, smoothstep(g.v[:, 2] - REST[h][2], .02, .16) * .7)
    hoop = ((t > -.23) & (t < -.18)) | ((t > -.047) & (t < -.013)) | ((t > .203) & (t < .237)) | ((t > .47) & (r > .12))
    g.tint(GOLD2, hoop * .9).tint('#0b2a2a', ((t > .33) & (r < .102)) * 1.0)
    m.add(g.use('metal'), h)
    m.add(ball((.082, .012, .082), 12, 4).move(*IT(h, .368)).paint(GLOW).use('glow:#46f2c0'), h)
    for q in (1, -1):                                          # dolphin handles on top
        m.add(rope([IT(h, -.03, q * .055, .135), IT(h, .02, q * .060, .205), IT(h, .12, q * .058, .200), IT(h, .18, q * .050, .120)], .016, sides=8, res=4), h)
        m.add(turned(IT(h, .08, q * .11), (q, 0, 0), [(0, 0), (0, .040), (.09, .040), (.10, .030), (.10, 0)], (GOLD, GOLD2), 'metal', 16, (0, 0, 1)), h)
    grip_coil(h, .150, -.13, .10, 1.5, .060)

# ================================================================ motion: where things are -> bones

quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
Mq = lambda a: Matrix([list(r) for r in a]).to_quaternion()
HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}


class Body:
    """Forward kinematics on rotations about the monster's axes, as the kit defines them."""

    def __init__(s):
        s.q, s.l, s.R, s.T, s.short = {}, {}, {}, {}, {}

    def set(s, b, q, loc=(0, 0, 0)):
        p = PAR[b]
        R0, T0 = (s.R[p], s.T[p]) if p else (Quaternion(), Vector())
        s.q[b], s.l[b] = q, Vector(loc)
        s.R[b] = R0 @ q
        s.T[b] = T0 + R0 @ (HEAD[b] + Vector(loc)) - s.R[b] @ HEAD[b]

    def aim(s, b, R):
        p = PAR[b]
        s.set(b, (s.R[p].inverted() if p else Quaternion()) @ R)

    def at(s, b, x):
        return np.array(s.R[b] @ Vector(x) + s.T[b])

    def two(s, up, low, end, target, pole, flex0):
        """Two-bone reach. pole: where the elbow or knee points; flex0: which way the lower part folds at rest."""
        P = s.at(PAR[up], HEAD[up])
        u0, f0 = np.array(HEAD[low] - HEAD[up]), np.array(HEAD[end] - HEAD[low])
        a, b = np.linalg.norm(u0), np.linalg.norm(f0)
        d = np.asarray(target, float) - P
        s.short[up] = np.linalg.norm(d) - (a + b) * .998
        D = np.clip(np.linalg.norm(d), abs(a - b) + .02, (a + b) * .998)
        u = unit(d)
        k = unit(np.asarray(pole, float) - u * np.dot(pole, u))
        x = (a * a + D * D - b * b) / (2 * D)
        K = P + u * x + k * math.sqrt(max(a * a - x * x, 0))
        E = P + u * D
        h, h0 = np.cross(u, -k), np.cross(u0, flex0)
        s.aim(up, Mq(frame3(K - P, h) @ frame3(u0, h0).T))
        s.aim(low, Mq(frame3(E - K, h) @ frame3(f0, h0).T))
        return unit(E - K)


# An arm: where its tip is, which way it comes in, and where it lies on the ground.
def hand(p):
    """A place in reach of the low figure -> the same place on the tall one, drawn in at the sides."""
    x, y, z = p
    k = float(smoothstep(z, .7, 1.5))
    return V(x * .86, y * (.90 if y > 0 else 1), z + k * (HZ - HZ0 + .12 * (z - HZ0)))


def arm_(px, py, pz, dx, dy, dz, gx, gy):
    return (*hand((px, py, pz)), *unit((dx, dy, dz)), gx * .92, gy)


STANCE = dict(
    hips=(0, .0, .0, 0, 0, 0), waist=(2, 0, 0), chest=(2, 0, 0), head=(3, 0, 0), dome=(0, 0, 0),
    a1=arm_(.78, -1.30, 1.62, .1, -.4, .9, .72, -1.0), a2=arm_(1.62, -.42, 1.62, .2, -.3, 1, 1.25, -.12), a3=arm_(1.36, .55, 2.28, .1, -.4, .9, 1.20, .62),
    a4=arm_(1.72, 2.42, .60, -.3, -.4, .8, .85, 1.10), a5=arm_(-1.72, 2.42, .60, .3, -.4, .8, -.85, 1.10),
    a6=arm_(-1.02, .85, 2.70, .1, -.4, .9, -1.12, .72), a7=arm_(-1.62, .12, 1.98, -.1, -.5, .9, -1.25, -.05), a8=arm_(-1.05, -1.18, 1.72, -.2, -.5, .9, -.80, -.92),
    compass=(.10, -1, .10, 0, .35, 1), anchor=(.12, -.10, -1, .35, -1, 0), gun1=(.02, -1, .10, 0, 0, 1), gun2=(.03, -1, .16, 0, 0, 1), gun3=(-.04, -1, .06, 0, 0, 1), sabre=(-.30, -.62, .74, .2, .8, .6))
KEYS = ['a%d' % (i + 1) for i in range(N_A)]
_t = np.linspace(0, 1, 9)[:-1]
_B = np.stack([np.stack([-t + 2 * t * t - t ** 3, 2 - 5 * t * t + 3 * t ** 3, t + 4 * t * t - 3 * t ** 3, -t * t + t ** 3]) * .5 for t in _t])


def curve(p):
    """A smooth curve through the points, quickly."""
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    w = np.stack([q[i:i + 4] for i in range(len(p) - 1)])
    return np.vstack([np.einsum('tk,skx->stx', _B, w).reshape(-1, 3), p[-1:]])


def lay_arm(b, dn, c, sway):
    """Joints of one arm from its base b (leaving along dn) to the tip, over the ground, at its full length."""
    P, d, G = V(*c[:3]), V(*c[3:6]), V(c[6], c[7], .275)
    out = unit(G * V(1, 1, 0) - b * V(1, 1, 0))
    tip_low = P[2] < .7
    fw = P - G

    def pts(k):
        G0 = b * V(1, 1, 0) + (G - b * V(1, 1, 0)) * V(1, 1, 0) * .62 + V(0, 0, .16)
        if tip_low:
            bow = V(-out[1], out[0], 0) * (.5 * k * (1 if G[0] > 0 else -1))
            q = P - G
            return np.stack([b, b + dn * .30, G0, G, G + q * V(.45, .45, 0) + bow + V(0, 0, -.06), G + q * V(.92, .92, 0) + bow * .8 + V(0, 0, .00), G + q * V(1.12, 1.12, .55) + bow * .2, P])
        turn = G + out * (.42 + .30 * k) + V(0, 0, .14 + .05 * k) + sway * .4
        rise = turn * .45 + P * .55 + out * (.06 + .62 * k) + sway
        return np.stack([b, b + dn * .30, G0, G + out * .08, turn, rise, P - d * .26, P])
    lo, hi = -.75, 2.6
    for _ in range(13):
        k = (lo + hi) / 2
        c_ = curve(pts(k))
        if np.linalg.norm(np.diff(c_, axis=0), axis=1).sum() < ALEN * 1.012:
            lo = k
        else:
            hi = k
    c_ = curve(pts(k))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))])
    q = np.linspace(0, 1, N_B + 1) * s[-1]
    J = np.stack([np.interp(q, s, c_[:, i]) for i in range(3)], 1)
    for _ in range(12):                                         # keep every bone at its length, both ends held
        for r in (range(N_B), range(N_B - 1, -1, -1)):
            for i in r:
                e = J[i + 1] - J[i]
                l = np.linalg.norm(e)
                e *= (l - AL) / l
                if i == 0:
                    J[1] -= e
                elif i == N_B - 1:
                    J[i] += e
                else:
                    J[i] += e / 2
                    J[i + 1] -= e / 2
    J[1:, 2] = np.maximum(J[1:, 2], [arad(AL * (i + 1)) * 1.22 + .012 for i in range(N_B)])
    return J


def solve(c):
    """One frame of controls -> Body."""
    B = Body()
    B.set('root', Quaternion())
    B.set('hips', quat(c['hips'][3:]), c['hips'][:3])
    B.set('waist', quat(c['waist']))
    B.set('chest', quat(c['chest']))
    H = quat(c['head'])
    B.aim('neck', B.R['chest'].slerp(H, .5))
    B.aim('head', H)
    B.set('dome', quat(c['dome']))
    B.short = {}
    for i, k in enumerate(KEYS):
        b = B.at('hips', base0(i))
        dn = np.array(B.R['hips'] @ Vector(unit(radial(i) + V(0, 0, -.75))))
        w = c.get('sway', 0.0)
        sw = V(math.sin(w + i * 1.3), math.cos(w * 1 + i * .9), 0) * .045 if 'sway' in c else V(0, 0, 0)
        J = lay_arm(b, dn, c[k], sw)
        e = np.linalg.norm(J[-1] - V(*c[k][:3]))
        B.short[k] = e
        for j, bn in enumerate(arms[i]):
            base = B.R[PAR[bn]]
            a = Vector(np.array(base @ Vector(radial(i))))
            B.aim(bn, a.rotation_difference(Vector(unit(J[j + 1] - J[j]))) @ base)
        if i in HOLD:
            h = HOLD[i]
            q = c[h]
            S = Mq(frame3(q[:3], q[3:6]) @ frame3((0, -1, 0), (0, 0, 1)).T)
            T_ = B.at(arms[i][-1], base0(i) + radial(i) * ALEN) + (np.asarray(c['kick_' + h], float) if 'kick_' + h in c else 0)
            B.set(h, S, tuple(T_ - REST[h]))
    return B


def pchip(x, y, q):
    """Monotone cubic through the keys: no overshoot, and a held value stays held."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h, dl = np.diff(x), np.diff(y, axis=0) / np.diff(x)[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = dl[i - 1] * dl[i] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            g[i] = np.where(ok, (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i]), 0)
    i = int(np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2))
    t = (q - x[i]) / h[i]
    return (y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t)
            + g[i + 1] * h[i] * t * t * (t - 1))


def controls(keys, L, extra=None):
    """keys {frame: {control: value}} -> fn(frame) -> controls. Starts and ends in the stance."""
    tr = {}
    for k, v in STANCE.items():
        t = {0: v, L: v}
        t.update({f: p[k] for f, p in keys.items() if k in p})
        fr = sorted(t)
        tr[k] = (fr, [np.asarray(t[f], float) for f in fr])

    def fn(f):
        c = {k: pchip(fr, v, f) for k, (fr, v) in tr.items()}
        return extra(f, c) if extra else c
    return fn



SWING = [('dome', .24, .66, 0, 1.6, .6, 'x')] if False else []
SWING += [(f'beard{i + 1}', .17, .72, .25, 4, .5 * i, 'x' if i != 2 else 'y') for i in range(5)]
SWING += [(f'clk{i + 1}{q}', k, d, .06, r, ph + .5 * i, 'y' if i in (1, 2, 3) else 'x') for i in range(5) for q, k, d, r, ph in (('a', .17, .70, 1.4, .2), ('b', .13, .74, 3.4, .9))]
LIFT = {}


def static(B, b, grav, ripple, ph, ax, w):
    p = PAR[b]
    h = B.at(p, HEAD[b])
    d0 = np.array(m.bones[b][1]) - np.array(m.bones[b][0])
    L = np.linalg.norm(d0)
    d0 = np.array(quat((LIFT.get(b, 0), 0, 0)) @ Vector(d0))
    d = np.array(B.R[p] @ Vector(d0)) / L
    d = unit(d * (1 - grav) + V(0, 0, -1) * grav)
    side = np.array(B.R[p] @ Vector((1, 0, 0) if ax == 'x' else (0, 1, 0)))
    return h, unit(d + side * math.radians(ripple) * math.sin(w - ph)), L


def simulate(bodies, L, loop, turns):
    """Springs for the swinging parts; adds their rotations to the bodies."""
    st, runs = {}, 3 if loop else 1
    phase = [2 * math.pi * turns * (f / L if loop else float(smoothstep(f, 0, L))) for f in range(L + 1)]
    for run in range(runs):
        for f, B in enumerate(bodies):
            for b, k, c, grav, rip, ph, ax in SWING:
                h, d, ln = static(B, b, grav, rip, ph, ax, phase[f])
                tgt = h + d * ln
                if b not in st:
                    st[b] = [tgt.copy(), V(0, 0, 0)]
                x, v = st[b]
                for _ in range(2):
                    v = (v + (tgt - x) * k) * c
                    x = x + v
                x = h + unit(x - h) * ln
                lim = {'b': .70, 'c': .88}[b[0]]
                if np.dot(unit(x - h), d) < lim:
                    u = unit(x - h)
                    s_ = unit(u - d * (u @ d))
                    x = h + (d * lim + s_ * math.sqrt(1 - lim * lim)) * ln
                st[b] = [x, v]
                e = 1.0 if loop else float(smoothstep(f, L, L - 12))
                now = unit((x - h) * e + d * ln * (1 - e))
                base = B.R[PAR[b]]
                a = Vector(base @ Vector(unit(np.array(m.bones[b][1]) - np.array(m.bones[b][0]))))
                B.aim(b, a.rotation_difference(Vector(now)) @ base)
    return bodies


_e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))


def make(name, L, keys, extra=None, loop=False, turns=2, fx=None, land=0, **ev):
    """Solve every frame, run the springs, write the clip."""
    global ST
    fn = controls(keys, L, extra)
    bodies = [solve(fn(f)) for f in range(L + 1)]
    bad = [(f, k, round(float(x), 2)) for f, b in enumerate(bodies) for k, x in b.short.items() if x > .03]
    if bad:
        print(f'  {name}: a limb is too short at', bad[::4])
    simulate(bodies, L, loop, turns)
    for f in range(L + 1 - land, L + 1):                    # settle exactly into the first picture of idle
        e = float(smoothstep(f, L - land, L))
        for b, q in bodies[f].q.items():
            bodies[f].q[b], bodies[f].l[b] = q.slerp(ST.q[b], e), bodies[f].l[b].lerp(ST.l[b], e)
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'})
    step = 2 if loop else 1
    out = {f: {b: dict(rot=_e(bodies[f].q[b] @ ST.q[b].inverted()), loc=tuple(bodies[f].l[b] - ST.l[b])) for b in ST.q if b != 'root'}
           for f in sorted(set(range(0, L + 1, step)) | {L})}
    for f, p in (fx(bodies) if fx else {}).items():
        out.setdefault(f, {}).update(p)
    m.clip(name, L, out, loop=loop, **ev)
    return bodies



# ================================================================ idle: the arms never quite rest

IDLE = 90


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u = math.sin(w), (1 - math.cos(w * 2)) / 2
    c['sway'] = w
    c['hips'] = c['hips'] + V(.015 * s, 0, -.030 * u, 0, 1.0 * s, 1.5 * s)
    c['chest'] = c['chest'] + V(-2 * u, 0, 1.5 * s)
    c['head'] = c['head'] + V(1.5 * u, 1.5 * s, -5 * s)
    c['dome'] = c['dome'] + V(3 * math.sin(w * 2 - .8), 0, 3 * math.sin(w - .8))
    for i, k in enumerate(KEYS):
        q = c[k].copy()
        a = w + i * 1.7
        amp = .045 if i in HOLD else .09
        q[:3] += V(.6 * math.sin(a), .5 * math.cos(a), math.sin(a * 1 + .9)) * amp
        c[k] = q
    c['sabre'] = c['sabre'] + V(.04 * s, 0, .03 * math.sin(w - .5), 0, 0, 0)
    c['anchor'] = c['anchor'] + V(.05 * math.sin(w - .4), .04 * math.sin(w + .8), 0, 0, 0, 0)
    return c


make('idle', IDLE, {}, breathe, loop=True)

# ================================================================ water, ink and gunfire

def strip(P, cols, al, closed=False):
    """See-through sheet. P: rows x lanes x 3; cols: rows x lanes x 3 (or one colour to a lane); al: rows x lanes (or to a lane)."""
    P = np.asarray(P, float)
    n, k = P.shape[:2]
    col = np.zeros((n, k, 4))
    col[..., :3] = np.array([rgb(c) for c in cols])[None] if isinstance(cols[0], str) else np.asarray(cols)
    col[..., 3] = np.broadcast_to(np.asarray(al, float), (n, k))
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n if closed else n - 1) for j in range(k - 1)]
    return Geo(P.reshape(-1, 3), f, col.reshape(-1, 4), 'fx', 180)


def tongue(pts, r, c0=SEA, c1=FOAM, a0=.75, a1=.95, sides=5, res=2, flat=.55):
    """A drawn-out drop of water along a curve, with a rounded head and a sharp end where r is 0."""
    r = np.asarray(r, float)
    g = tube(pts, np.stack([r, r * flat], 1), sides, res, sharp=180)
    n = len(g.v)
    t = g._p0()[:, 2]
    t = smoothstep(t, t.min(), t.max())
    g.col[:, :3] = mix(c0, c1, t)
    g.col[:, 3] = a0 + (a1 - a0) * t
    return g.use('fx')


def bead(c, r, col=AQUA, a=.9):
    """A round drop with a white glint."""
    g = ball(r, 6, 4).paint(col, a)
    g.tint(FOAM, lambda v, n: smoothstep(n[:, 2] - n[:, 1] * .4, .55, .75))
    return g.move(*c).use('fx')


def fxb(name, head, parent='root'):
    head = np.asarray(head, float)
    m.bone('fx_' + name, head, head + V(0, 0, .25), parent)
    return 'fx_' + name


def play(keys, bone, *k):
    """k: (frame, scale[, rot[, loc]]). The effect is hidden outside its first and last key."""
    for f, sc, *rest in k:
        d = keys.setdefault(int(f), {}).setdefault(bone, {})
        d['scale'] = tuple(max(x, HIDDEN) for x in sc) if not np.isscalar(sc) else max(sc, HIDDEN)
        d['rot'] = tuple(rest[0]) if rest else (0, 0, 0)
        d['loc'] = tuple(rest[1]) if len(rest) > 1 else (0, 0, 0)


def ripple(R, w, n=40, a=.95, z=0.0):
    """Flat ring on the ground with a crest of foam."""
    n = min(n, 40)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rs = np.array([R - w, R - w * .35, R, R + w * .30, R + w * .6])
    hs = np.array([0, .5, 1, .5, 0]) * w * .5
    P = np.array([[(q * math.cos(x), q * math.sin(x), z + h) for q, h in zip(rs, hs)] for x in t])
    return strip(P, (SEA, AQUA, FOAM, AQUA, SEA), (0, a * .6, a, a * .7, 0), True)


def veil(at, ax, R, n, seed):
    """Gun smoke: thin curling sheets round an axis, soft at every edge, never a ball."""
    ax = unit(ax)
    x = unit(np.cross(ax, (0, 0, 1)))
    y = np.cross(x, ax)
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        a0, turn, w = 2 * math.pi * i / n + rng.uniform(-.4, .4), rng.uniform(2.6, 3.8), R * rng.uniform(.30, .52)
        far = rng.uniform(-.5, .5)
        P, Al = [], []
        for u in np.linspace(0, 1, 17):
            a = a0 + turn * u
            r = R * (1.10 - .70 * u ** 1.3 + .09 * math.sin(u * 8 + i * 2))   # rolls inwards like a drawn-out curl
            e = x * math.cos(a) + y * math.sin(a)
            c = at + e * r + ax * R * (1.5 * (u - .5) + far + .12 * math.sin(u * 6 + seed + i))
            wd = w * (.35 + .65 * math.sin(math.pi * u)) * (1 + .22 * math.sin(u * 11 + i))
            P.append([c + (e * .55 * k + ax * k * .8 - e * .35 * k * k) * wd for k in (-1, -.5, 0, .5, 1)])
            Al.append(np.array([0, .16, .27, .16, 0]) * smoothstep(u, 0, .38) * smoothstep(u, 1, .55))
        out.append(strip(P, ('#7f9fce', '#a5c0e2', '#dcebf9', '#c0d6ee', '#a5c0e2'), np.array(Al)))
    return merge(out)


def crown(at, ax, n, L, r, back=.2):
    """Tongues of water bursting out round an axis, with a drop beyond each."""
    ax = unit(ax)
    x = unit(np.cross(ax, (.13, .2, 1)))
    y = np.cross(ax, x)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = x * math.cos(a) + y * math.sin(a)
        l = L * (1 if i % 2 == 0 else .68)
        out.append(tongue([at + d * l * .08 + ax * .10 * L, at + d * l * .45 - ax * .03 * L, at + d * l * .82 + ax * back * .3, at + d * l + ax * back], [r * .5, r * (1 if i % 2 == 0 else .74), r * .65, 0], FOAM, AQUA, .98, .88, res=2, flat=.5, sides=5))
        if i % 2 == 0:
            out.append(bead(at + d * (l + .10) + ax * (back + .04), r * (.5 if i % 2 == 0 else .36), FOAM if i % 4 else AQUA))
    return merge(out)



def swirl(at, ax, n, R, w, turns, cols, a=.92, r0=.10, dome=.0, seg=14):
    """Arms of water winding out from the middle of a disc: crisp crescents with a bright outer edge."""
    ax = unit(ax)
    x = unit(np.cross(ax, (.13, .2, 1)))
    y = np.cross(ax, x)
    on = lambda r, t: at + (x * math.cos(t) + y * math.sin(t)) * r + ax * dome * (1 - (r / R) ** 2)
    out = []
    for i in range(n):
        a0 = 2 * math.pi * i / n
        P, Al = [], []
        for u in np.linspace(0, 1, seg):
            r, t = r0 + (R - r0) * u ** .9, a0 - turns * 2 * math.pi * u ** .8
            wd = w * math.sin(math.pi * min(u * .93 + .05, 1)) ** .8 * (.45 + .8 * u)
            P.append([on(r + k * wd * .75, t + k * wd * .55 / max(r, .05)) + ax * (.05 + .30 * wd * (k + 1)) for k in (-1, -.4, .3, .70, .78, 1)])      # each arm lies over the next, like a shingle
            Al.append(np.array([a, a, a, a, .97, .97]) * smoothstep(u, 0, .06))
        out.append(strip(P, cols, np.array(Al)))
    return merge(out)


# ================================================================ attack: sabre down, three guns, and a whirlpool for a shot

ATT, HIT = 84, 47
FIRE = {'gun3': 20, 'gun1': 28, 'gun2': 38}
AIM = {'gun3': V(-1.72, -.42, 1.98), 'gun1': V(1.42, .05, 2.42), 'gun2': V(-.98, .42, 2.98)}
TGT = V(0, -6.2, 1.45)
fwd = lambda h: tuple(unit(TGT + V(0, 0, .1) - hand(AIM[h])))
A = {
    8: dict(hips=(0, .16, -.05, -5, 0, -8), waist=(-3, 0, -4), chest=(-4, 0, -6), head=(-4, 0, 6),
            a8=arm_(-.92, -.72, 2.30, -.1, .2, 1, -.80, -.92), sabre=(-.15, .25, 1, 0, .9, -.2),
            a1=arm_(.92, -1.10, 1.50, .1, -.4, .9, .72, -1.0)),
    13: dict(hips=(0, .20, -.07, -6, 0, -10), waist=(-3, 0, -4), chest=(-4, 0, -8), head=(-3, 0, 8),
             a8=arm_(-.95, -.62, 2.36, -.1, .2, 1, -.80, -.92), sabre=(-.10, .40, 1, 0, .9, -.3),
             a3=arm_(*AIM['gun1'], .05, -.5, .85, 1.20, .62), gun1=(*fwd('gun1'), 0, 0, 1), a6=arm_(*AIM['gun2'], .05, -.5, .85, -1.12, .72), gun2=(*fwd('gun2'), 0, 0, 1),
             a7=arm_(*AIM['gun3'], -.05, -.6, .8, -1.25, -.05), gun3=(*fwd('gun3'), 0, 0, 1)),
    18: dict(hips=(0, -.16, -.04, 7, 0, 6), waist=(4, 0, 4), chest=(5, 0, 8), head=(0, 0, -8),
             a8=arm_(-.72, -1.98, 1.88, .05, -.9, .3, -.80, -.92), sabre=(.10, -1, .04, 0, .1, 1), a1=arm_(1.02, -1.05, 1.42, .1, -.4, .9, .72, -1.0)),
    36: dict(hips=(0, -.12, -.05, 5, 0, 5), waist=(4, 0, 4), chest=(4, 0, 7), head=(0, 0, -7),
             a8=arm_(-.70, -2.02, 1.84, .05, -.9, .3, -.80, -.92), sabre=(.10, -1, .02, 0, .1, 1)),
    41: dict(hips=(0, .20, -.10, -5, 0, 2), waist=(-3, 0, 2), chest=(-4, 0, 3), head=(4, 0, -3),
             a8=arm_(-.76, -1.86, 1.96, .05, -.9, .4, -.80, -.92), sabre=(.10, -1, .12, 0, .2, 1)),
    49: dict(hips=(0, .02, -.03, 1, 0, 4), waist=(2, 0, 3), chest=(2, 0, 5), head=(1, 0, -5),
             a8=arm_(-.72, -1.96, 1.90, .05, -.9, .3, -.80, -.92), sabre=(.10, -1, .06, 0, .1, 1),
             a3=arm_(*AIM['gun1'], .05, -.5, .85, 1.20, .62), gun1=(*fwd('gun1'), 0, 0, 1), a6=arm_(*AIM['gun2'], .05, -.5, .85, -1.12, .72), gun2=(*fwd('gun2'), 0, 0, 1),
             a7=arm_(*AIM['gun3'], -.05, -.6, .8, -1.25, -.05), gun3=(*fwd('gun3'), 0, 0, 1)),
    60: dict(hips=(0, .0, -.01, 0, 0, 2), a8=arm_(-.86, -1.60, 1.96, 0, -.6, .8, -.80, -.92), sabre=(-.05, -1, .35, .1, .4, .9)),
}


def kicks(f, c):
    """Each gun jumps back as it fires and settles again."""
    c['sway'] = 2 * math.pi * f / ATT
    for h, f0 in FIRE.items():
        i = {'gun1': 'a3', 'gun2': 'a6', 'gun3': 'a7'}[h]
        t = f - f0
        if t < 0:
            continue
        big = 1.45 if h == 'gun2' else 1
        k = big * (min(t / 1.5, 1) if t < 3 else math.exp(-(t - 3) / 3.2) * math.cos((t - 3) * .30))
        if k < .004:
            continue
        q = c[i].copy()
        q[:3] += V(0, .40, .12) * k
        c[i] = q
        g = c[h].copy()
        g[2] += .34 * k
        c[h] = g
    return c


def attack_fx(bodies):
    K = {}
    muzzle = lambda h, f: bodies[f].at(h, REST[h] + V(0, -.52, 0))
    GOAL = {'gun3': V(-.42, -5.9, 1.15), 'gun1': V(.50, -6.1, 1.75), 'gun2': TGT}
    b = fxb('gather', (0, .05, .03))                                       # tide drawn in under him
    m.add(swirl(V(0, .05, .05), (0, 0, 1), 6, 2.05, .26, .42, (ABYSS, SEA, AQUA, FOAM, FOAM, FOAM), .85, .7, seg=12), b)
    play(K, b, (3, 0), (7, 1.0, (0, 0, 30)), (12, .96, (0, 0, 90)), (17, .85, (0, 0, 150)), (21, .7, (0, 0, 200)), (24, 0, (0, 0, 230)))
    for n, (h, f0) in enumerate(FIRE.items()):
        big = h == 'gun2'
        M = muzzle(h, f0 - 1)
        G = GOAL[h]
        d = unit(G - M)
        k = 1.5 if big else 1.0
        b = fxb(f'flash{n + 1}', M)                                        # tongues of light at the muzzle
        x = unit(np.cross(d, (0, 0, 1)))
        y = np.cross(x, d)
        out = [tongue([M - d * .05, M + d * .30 * k, M + d * .85 * k], [.03, .15 * k, 0], FOAM, AQUA, .97, .9, flat=1)]
        for i in range(6):
            a = 2 * math.pi * i / 6
            e = unit(x * math.cos(a) + y * math.sin(a) + d * .55)
            out.append(tongue([M, M + e * .20 * k, M + e * (.55 if i % 2 else .38) * k], [.02, .075 * k, 0], FOAM, SEA, .97, .9, flat=.8))
        m.add(merge(out), b)
        play(K, b, (f0 - 1, 0), (f0, 1), (f0 + 2, 1.2), (f0 + 5, 0))
        out_ = unit(V(1.0 * np.sign(M[0]), -.25, .35))                        # smoke: torn veils that roll off to his side, away from the face
        for q in range(2):
            o = M + d * (.34 + .26 * q) * k + out_ * .14 * k
            b = fxb(f'smoke{n + 1}{"ab"[q]}', o)
            m.add(veil(o, d, (.32 + .10 * q) * k, 5, 7 * n + 3 * q), b)
            go = d * (.45 + .30 * q) * k + out_ * (.75 + .35 * q) * k
            play(K, b, (f0 - 1 + q, 0), (f0 + 2 + q, .55, (0, 0, 0), tuple(go * .15)), (f0 + 6 + q, 1.0, (0, 14, 0), tuple(go * .5)), (f0 + 11 + q, 1.35, (0, 26, 0), tuple(go * .8)), (f0 + 16 + q, (1.6, 1.6, .5), (0, 36, 0), tuple(go)), (f0 + 19 + q, 0, (0, 40, 0), tuple(go * 1.05)))
        # the shot, with its wake behind it
        b = fxb(f'ball{n + 1}', M)
        R = .30 if big else .135
        out = [ball(R * .80, 12, 7).paint(INK, .97).tint(ABYSS, lambda v, nn: smoothstep(nn[:, 2], -.2, .7)).move(*M).use('fx')]
        for i in range(4 if big else 3):
            a0 = 2 * math.pi * i / (4 if big else 3)
            t = np.linspace(0, 1, 17 if big else 12)
            pts = [M + d * R * (1.15 - (6.6 if big else 6.2) * u) + (x * math.cos(a0 + 4.2 * u) + y * math.sin(a0 + 4.2 * u)) * R * (1.28 * math.sin(math.pi * min(.12 + u * 1.05, 1)) ** .7 + .05) for u in t]
            out.append(tongue(pts, R * .42 * np.sin(np.pi * np.clip(.08 + .92 * t, 0, 1)) ** .6 * (1 - .4 * t), FOAM, SEA, .97, .85, sides=5, res=1, flat=.45))
        m.add(merge(out), b)
        f1 = HIT if big else f0 + 7
        ks = [(f0 - 1, 0)]
        for f in range(f0, f1 + 1):
            u = (f - f0) / (f1 - f0)
            ks.append((f, .7 + .3 * min(1, u * 3), _e(Quaternion(Vector(d), math.radians((34 if big else 30) * (f - f0)))), tuple((G - M) * u + V(0, 0, (.45 if big else .25) * math.sin(math.pi * u)))))
        ks.append((f1 + 1, 0, (0, 0, 0), tuple(G - M)))
        play(K, b, *ks)
        if not big:                                                        # first two: quick bursts
            b = fxb(f'burst{n + 1}', G)
            m.add(merge([crown(G, (0, .5, .85), 7, .72, .080, .25), ball(.14, 8, 5).paint(FOAM, .97).move(*G).use('fx')]), b)
            play(K, b, (f1 - 1, 0), (f1 + 1, .85), (f1 + 4, 1.15, (0, 10, 0)), (f1 + 7, 1.2, (0, 16, 0)), (f1 + 10, 0, (0, 20, 0)))
    # the last one opens into a whirlpool
    ax = unit(V(0, .45, 1))
    b = fxb('whirl', TGT)
    m.add(swirl(TGT, ax, 7, 1.55, .36, .60, (INK, ABYSS, SEA, AQUA, FOAM, FOAM), .92, .10, -.45, 18), b)
    spin = lambda q: _e(Quaternion(Vector(ax), math.radians(q)))
    play(K, b, (HIT - 1, 0), (HIT + 1, .55, spin(0)), (HIT + 4, 1.0, spin(-70)), (HIT + 8, 1.12, spin(-160)), (HIT + 12, 1.10, spin(-250)), (HIT + 16, 1.0, spin(-340)), (HIT + 20, .72, spin(-440)), (HIT + 23, 0, spin(-520)))
    b = fxb('eye', TGT)
    m.add(swirl(TGT + ax * .30, ax, 5, .95, .17, -.75, (SEA, AQUA, FOAM, FOAM, FOAM, FOAM), .95, .06, -.30, 13), b)
    play(K, b, (HIT, 0), (HIT + 2, .7, spin(0)), (HIT + 5, 1.05, spin(110)), (HIT + 9, 1.1, spin(230)), (HIT + 13, 1.0, spin(350)), (HIT + 18, .7, spin(490)), (HIT + 21, 0, spin(570)))
    b = fxb('crown', TGT)
    m.add(crown(TGT, ax, 10, 1.55, .15, .55), b)
    play(K, b, (HIT - 1, 0), (HIT + 1, .55), (HIT + 4, 1.0, spin(8)), (HIT + 7, 1.12, spin(14)), (HIT + 10, .8, spin(20)), (HIT + 12, 0, spin(24)))
    b = fxb('blast', TGT)
    out = [ball(.34, 12, 7).paint(FOAM, .97).move(*TGT).use('fx')]
    m.add(merge(out), b)
    play(K, b, (HIT - 1, 0), (HIT, 1), (HIT + 2, 1.3), (HIT + 5, 0))
    b = fxb('shock', TGT)
    m.add(ripple(.90, .20, 48).aim(TGT, ax), b)
    play(K, b, (HIT, 0), (HIT + 2, .7), (HIT + 5, 1.4), (HIT + 9, 2.0), (HIT + 12, 0))
    b = fxb('floor', TGT * V(1, 1, 0) + V(0, 0, .02))
    m.add(merge([ripple(.95, .20, 48).move(*(TGT * V(1, 1, 0) + V(0, 0, .02))), ripple(.60, .14, 40).move(*(TGT * V(1, 1, 0) + V(0, 0, .02)))]), b)
    play(K, b, (HIT + 1, 0), (HIT + 4, .8), (HIT + 10, 1.6), (HIT + 17, 2.0), (HIT + 20, 0))
    return K


bodies_a = make('attack', ATT, A, kicks, fx=attack_fx, turns=2, hit=HIT)

# ================================================================ defend: arms crossed, the anchor in the middle, a wall of ink and water

DEF = 68
X = dict(hips=(0, .16, -.10, -2, 0, 0), waist=(2, 0, 0), chest=(3, 0, 0), head=(7, 0, 0),
         a2=arm_(.10, -1.34, 1.82, -.7, -.3, .6, 1.10, -.55), anchor=(0, .10, -1, .0, -1, -.1),
         a1=arm_(-.62, -1.22, 2.00, -.75, .0, .6, .72, -1.0), compass=(-.6, -.6, .3, 0, -.75, .66),
         a8=arm_(.62, -1.18, 1.72, .8, -.1, .6, -.80, -.92), sabre=(.72, -.18, .72, -.5, 0, .5),
         a7=arm_(-1.28, -.72, 1.72, .2, -.6, .8, -1.25, -.05), gun3=(.05, -1, .35, 0, .3, 1),
         a3=arm_(1.30, -.42, 2.22, -.2, -.6, .8, 1.20, .62), gun1=(-.05, -1, .25, 0, .3, 1), a6=arm_(-1.05, .10, 2.78, .2, -.5, .8, -1.12, .72), gun2=(.05, -1, .15, 0, .3, 1))
D = {
    5: dict(hips=(0, .02, .03, 1, 0, 0), a2=arm_(.95, -.95, 1.95, -.2, -.4, .9, 1.25, -.12), a8=arm_(-.55, -1.30, 1.85, .3, -.4, .8, -.80, -.92)),
    12: dict(X),
    27: dict(X),
    30: dict(X, hips=(0, .32, -.16, -6, 0, 0), chest=(-1, 0, 0), head=(12, 0, 0), a2=arm_(.10, -1.18, 1.78, -.7, -.3, .6, 1.10, -.55)),
    37: dict(X, hips=(0, .20, -.12, -3, 0, 0)),
    50: dict(X),
}


def swayed(f, c):
    c['sway'] = 2 * math.pi * f / DEF
    return c


def wall(R, H, span, flip, cols, a0, folds, lean, curl):
    """A standing wave round his front: dark at the foot, a crisp crest that curls outwards."""
    prof_ = spline([(.0, .0), (.05, .22), (.04, .48), (-.02, .72), (-.02, .88), (.09, .985), (.23, .985), (.30, .90), (.27, .83)], 3)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof_, axis=0), axis=1))])
    q = d / d[-1]
    n, k = len(prof_), 29
    P, C, Al = np.zeros((k, n, 3)), np.zeros((k, n, 3)), np.zeros((k, n))
    for j, t in enumerate(np.linspace(-1, 1, k)):
        a = math.radians(span) * t
        h = H * (1 - .42 * abs(t) ** 2.4) * (1 + .045 * math.cos(t * math.pi * folds))
        r = R + prof_[:, 0] * curl * H * (1 - .3 * abs(t)) + lean * prof_[:, 1]
        P[j] = np.stack([math.sin(a) * r * flip, .05 - math.cos(a) * r, prof_[:, 1] * h + .01], 1)
        c = mix(cols[0], cols[1], smoothstep(q, .16, .24))
        c = mix(c, cols[2], smoothstep(q, .40, .48))
        fl = smoothstep(np.cos(t * math.pi * folds * 2 + q * 2.2), .80, .92) * smoothstep(q, .10, .2) * smoothstep(q, .66, .55)
        c = c * (1 - .6 * fl[:, None]) + rgb(cols[3]) * .6 * fl[:, None]
        e = .80 + .025 * math.cos(t * math.pi * folds)
        lip = np.maximum(smoothstep(q, e, e + .03), smoothstep(abs(t), .965, .985))
        C[j] = c * (1 - lip[:, None]) + rgb(FOAM) * lip[:, None]
        Al[j] = np.maximum(a0 + .25 * fl, .96 * lip)
    return strip(P, C, Al)


def defend_fx(bodies):
    K = {}
    O = V(0, -.6, .02)
    grow = [(9, 0), (12, (.85, .45, .85)), (15, (1.02, 1.12, 1.02)), (18, 1), (27, 1), (29, (1.03, .92, 1.03)), (32, (1, 1.05, 1)), (36, 1), (50, 1), (53, (1.03, .6, 1.03)), (56, 0)]
    for nm, g, late, sw in (('ink', wall(2.02, 2.60, 74, 1, (INK, '#2f2a86', ABYSS, '#6a59d8'), .60, 3, .10, .62), 0, 1), ('wave', wall(2.38, 1.60, 66, -1, (ABYSS, SEA, AQUA, FOAM), .62, 4, .12, .80), 2, -1)):
        b = fxb(nm, O)
        m.add(g, b)
        play(K, b, *[(f + late, sc, (0, 0, sw * 3.5 * math.sin(f * .28))) for f, sc in grow])
    b = fxb('ring', V(0, 0, .02))
    m.add(merge([ripple(1.5, .24, 56).move(0, 0, .02), ripple(1.05, .16, 48).move(0, 0, .02)]), b)
    play(K, b, (7, 0), (10, .6), (16, 1.35), (22, 1.7), (25, 0))
    b = fxb('ring2', V(0, 0, .02))
    m.add(ripple(1.9, .26, 56).move(0, 0, .02), b)
    play(K, b, (28, 0), (30, .7), (35, 1.2), (40, 1.4), (43, 0))
    # a circle of runes of light turns behind the wall, round the anchor
    C_ = V(0, -1.72, 2.05)
    nx = unit((0, -1, .20))
    b = fxb('seal', C_)
    out = [ripple(.92, .09, 48).aim(C_, nx), ripple(.60, .06, 40).aim(C_, nx)]
    x, y = V(1, 0, 0), np.cross(nx, V(1, 0, 0))
    for i in range(8):
        a = math.pi * i / 4
        d = x * math.cos(a) + y * math.sin(a)
        out.append(tongue([C_ + d * .62, C_ + d * .74, C_ + d * (1.16 if i % 2 == 0 else .90)], [.012, .050, 0], FOAM, GLOW, .97, .95, flat=.4))
    m.add(merge(out), b)
    sp = lambda q: _e(Quaternion(Vector(nx), math.radians(q)))
    play(K, b, (12, 0), (15, 1.1, sp(0)), (18, 1, sp(20)), (27, 1, sp(80)), (29, 1.15, sp(94)), (33, 1, sp(120)), (49, 1, sp(226)), (52, .7, sp(246)), (54, 0, sp(260)))
    FP = V(0, -2.62, 1.95)
    b = fxb('strike', FP)
    m.add(merge([ball(.20, 10, 6).paint(FOAM, .97).move(*FP).use('fx'), crown(FP, (0, -1, .2), 8, 1.05, .090, .35)]), b)
    play(K, b, (26, 0), (28, .8), (31, 1.15, (0, 8, 0)), (35, 1.25, (0, 14, 0)), (38, 0, (0, 18, 0)))
    b = fxb('pulse', FP)
    m.add(ripple(.8, .18, 44).aim(FP, (0, -1, .2)), b)
    play(K, b, (27, 0), (29, .8), (33, 1.6), (37, 2.0), (39, 0))
    return K


bodies_d = make('defend', DEF, D, swayed, fx=defend_fx, turns=1.5, guard=(15, 49))

# ================================================================ summon: a dark knot of arms on the sea bed bursts open, sabre to the sky

SUM = 62
KNOT = dict(X, hips=(0, .10, -.34, 12, 0, 0), waist=(9, 0, 0), chest=(11, 0, 0), head=(26, 0, 0), dome=(8, 0, 0))
U_ = {
    0: dict(KNOT),
    14: dict(KNOT, hips=(0, .10, -.30, 9, 0, 0), head=(20, 0, 0)),
    19: dict(KNOT, hips=(0, .12, -.38, 13, 0, 0), dome=(10, 0, 0)),
    30: dict(hips=(0, -.02, .14, -5, 0, 0), waist=(-3, 0, 0), chest=(-6, 0, 0), head=(-5, 0, 0), dome=(-8, 0, 0),
             a1=arm_(1.05, -1.45, 1.75, .3, -.4, .9, .72, -1.0), a2=arm_(1.95, -.35, 1.95, .5, -.2, .9, 1.25, -.12), a3=arm_(1.60, .45, 2.75, .3, -.3, .9, 1.20, .62),
             a6=arm_(-1.15, .75, 3.10, -.1, -.3, .9, -1.12, .72), a7=arm_(-2.00, .10, 2.35, -.4, -.3, .9, -1.25, -.05), a8=arm_(-.95, -1.10, 2.55, -.1, -.2, 1, -.80, -.92),
             gun1=(.45, -.7, .60, 0, .4, 1), gun2=(-.10, -.6, .80, 0, .6, .8), gun3=(-.55, -.7, .45, 0, .3, 1), sabre=(.08, -.12, 1, 0, 1, .1)),
    39: dict(hips=(0, .02, .05, -2, 0, 0), chest=(-2, 0, 0), head=(0, 0, 0), dome=(4, 0, 0), a8=arm_(-.95, -1.08, 2.48, -.1, -.2, 1, -.80, -.92), sabre=(.04, -.10, 1, 0, 1, .1)),
    50: dict(hips=(0, 0, -.05, 2, 0, 0), a8=arm_(-1.02, -1.45, 1.80, -.1, -.6, .8, -.80, -.92), sabre=(-.10, -1, .45, .1, .6, .9)),
}


def landed(f, c):
    c = breathe(0, c)
    c['sway'] = 2 * math.pi * f / SUM
    return c


def summon_fx(bodies):
    K = {}
    play(K, 'fx_gather', (1, 0), (5, 1.0, (0, 0, 20)), (12, .95, (0, 0, 90)), (19, .72, (0, 0, 170)), (23, 1.15, (0, 0, 205)), (28, 0, (0, 0, 230)))
    play(K, 'fx_ring', (20, 0), (23, .6), (30, 1.35), (36, 1.7), (40, 0))
    play(K, 'fx_ring2', (23, 0), (26, .6), (34, 1.2), (41, 1.4), (45, 0))
    return K


make('summon', SUM, U_, landed, fx=summon_fx, turns=1, land=10)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=18, yaw=30, pitch=8, zoom=1.38), ao=.42, ao_tint='#92a7cb', ao_dist=.4)
