"""Uppercroc, Undisputed Champion: a towering crocodile boxer, an ace of the Sports deck.

The robe is one sheet in its own coordinates (angle round the neck, way down the cloth): colours, trim and the crest on
its back are drawn there, and it hangs on four chains of bones. Each clip says where hips, feet and gloves are; `solve`
finds the limbs, and robe and tail trail on springs.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy  # noqa: F401  (first: it provides mathutils)
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from forge import *
from forge import _stitch

EMER, EMER2, EMER3 = '#1b7552', '#3f9f74', '#0d4634'         # calm, dark skin
LIME, LIME2 = '#efe6bd', '#bfc28a'
ORG, ORG2, ORG3 = '#f47b20', '#ffa552', '#bf4d08'            # the colour of the whole Sports deck
GOLD, GOLD2, GOLD3 = '#ffc531', '#ffe68a', '#c57f0c'
WHITE, WHITE2 = '#f8f6fb', '#d2cbe4'
INK = '#2a1440'
V = lambda *a: np.array(a, float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def frame3(a, b):
    """Matrix whose first column is a and whose second is b made square to a."""
    a, b = unit(a), np.asarray(b, float)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


Mq = lambda M: Matrix([list(r) for r in M]).to_quaternion()
quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()


class Croc(Monster):
    """Adds ready-made weights: g.w = ('custom', bone names, one row of weights a vertex)."""

    def _weights(s, g):
        if g.w[0] != 'custom':
            return super()._weights(g)
        return {n: g.w[2][:, i] for i, n in enumerate(g.w[1]) if g.w[2][:, i].max() > 0}


m = Croc('uppercroc', 'Uppercroc, Undisputed Champion', deck='Sports', attribute='WATER', type='Beast-Warrior', level=8,
         atk=2900, defense=2400, accent='#3dffb0', range='melee', reach=3.0,
         lore='Three hundred challengers have entered his ring, and the bell has never been rung a second time. '
              'The belt was made for a giant, who sent it back and moved to another country.')

# ================================================================ skeleton

DROP = math.radians(40)                      # how far the arms hang in the pose they are modelled in
AD, AN = V(math.cos(DROP), 0, -math.sin(DROP)), V(math.sin(DROP), 0, math.cos(DROP))
SH = V(.500, .0, 2.110)
UA, FA = .440, .400
ap = lambda x, y=0., z=0.: SH + AD * x + V(0, y, 0) + AN * z
HC = V(0, -.27, 2.690)
HIP, KNEE, ANK = V(.260, .02, 1.260), V(.300, -.040, .720), V(.300, .050, .215)

m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .02, 1.26), (0, .02, 1.48), 'root')
m.bone('waist', (0, .02, 1.48), (0, .01, 1.74), 'hips')
m.bone('chest', (0, .01, 1.74), (0, .0, 2.24), 'waist')
m.bone('neck', (0, .0, 2.28), (0, -.16, 2.56), 'chest')
m.bone('head', (0, -.16, 2.56), (0, -.16, 3.0), 'neck')
m.bone('jaw', (0, -.14, 2.58), (0, -.90, 2.52), 'head')
m.bone('clav.L', (.12, 0, 2.13), tuple(SH), 'chest')
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(UA + FA)), 'arm1.L')
m.bone('hand.L', tuple(ap(UA + FA)), tuple(ap(UA + FA + .30)), 'arm2.L')
m.bone('leg1.L', tuple(HIP), tuple(KNEE), 'hips')
m.bone('leg2.L', tuple(KNEE), tuple(ANK), 'leg1.L')
m.bone('foot.L', tuple(ANK), (.300, -.19, .07), 'leg2.L')
m.bone('toe.L', (.300, -.19, .07), (.300, -.42, .06), 'foot.L')
# The robe hangs on four chains, at these angles from the middle of the back.
COLS, ROW = (-50, -17, 17, 50), .30


def robe_pt(th, w):
    """Point of the robe. th: degrees round the neck from the middle of the back (left is positive).
    w: 0 at the neck, 1 at the edge of the shoulders, then one more for each metre the cloth hangs down."""
    a = np.radians(np.asarray(th, float))
    w = np.asarray(w, float)
    f, d = np.clip(w, 0, 1) * np.pi / 2, np.maximum(w - 1, 0)
    rx = .30 + .60 * np.sin(f) - .20 * smoothstep(d, 0, .7) + .10 * np.clip(d - .5, 0, 1)
    ry = .29 + .29 * np.sin(f) + .17 * d
    fold = .034 * np.sin(np.degrees(a) / 16.5 * np.pi) * smoothstep(d, .15, 1.0)
    z = 2.10 + .37 * np.cos(f) - d
    return np.stack([np.sin(a) * (rx + fold), .035 + np.cos(a) * (ry + fold), z], -1)


for i, th in enumerate(COLS):
    m.chain(f'robe{i}_', [tuple(robe_pt(th, 1 + ROW * k)) for k in range(5)], 'chest')
m.mirror_bones()
# The tail is modelled well behind the body so that neither shades the other; the pose brings it home.
APART = V(0, 1.6, 0)
TP = np.array([(0, .20, 1.25), (0, .46, 1.10), (0, .82, .86), (0, 1.20, .62), (0, 1.58, .44), (0, 1.95, .36), (0, 2.30, .40), (0, 2.62, .54)]) + APART
TR = V(.230, .265, .240, .200, .160, .122, .084, .040)
TAIL_B = m.chain('tail', [tuple(p) for p in TP], 'hips')
HOME, P0 = V(0, 0, .5), V(0, 12, .5)
FX = ['fx_shrug', 'fx_jab', 'fx_jab2', 'fx_coil', 'fx_burst', 'fx_burst2', 'fx_shock', 'fx_crown', 'fx_spark', 'fx_star', 'fx_gleam',
      'fx_post', 'fx_back', 'fx_rope', 'fx_give', 'fx_wave', 'fx_hit', 'fx_mat', *[f'fx_drake{i}' for i in range(7)]]
for n in FX:
    m.bone(n, tuple(P0), tuple(P0 + (0, -1, 0)), 'root')

# ================================================================ modelling helpers


def join(parts):
    out = parts[0].copy()
    for g in parts[1:]:
        out = out + g
    return out


def inside(p, o):
    x, y = p[:, 0][:, None], p[:, 1][:, None]
    a, b = o, np.roll(o, -1, 0)
    with np.errstate(divide='ignore', invalid='ignore'):
        c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1]) + a[:, 0])
    return c.sum(1) % 2 == 1


def ccw(o):
    o = np.asarray(o, float)
    return o if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) > 0 else o[::-1]


def rounded(o, res=5):
    o = np.asarray(o, float)
    return spline(np.vstack([o[-1:], o, o[:2]]), res)[res:-res - 0 or None][:len(o) * res]


def grow(o, d):
    """Move every edge of a closed outline outwards by d."""
    o = ccw(o)
    a, b = o - np.roll(o, 1, 0), np.roll(o, -1, 0) - o
    n1 = np.stack([a[:, 1], -a[:, 0]], 1) / (np.linalg.norm(a, axis=1)[:, None] + 1e-12)
    n2 = np.stack([b[:, 1], -b[:, 0]], 1) / (np.linalg.norm(b, axis=1)[:, None] + 1e-12)
    n = n1 + n2
    n /= np.maximum((n * n1).sum(1), .5)[:, None]
    return o + n * d


def clip_to(o, c):
    """The part of outline o inside the convex outline c."""
    o, c = [tuple(p) for p in ccw(o)], ccw(c)
    for a, b in zip(c, np.roll(c, -1, 0)):
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        out = []
        for p, q in zip(o, o[1:] + o[:1]):
            sp, sq = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if sp * sq < 0:
                t = sp / (sp - sq)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        o = out
    q = [o[0]]
    for p in o[1:]:
        if math.dist(p, q[-1]) > 1e-4:
            q.append(p)
    return np.array(q)


def circle(r, c=(0, 0), n=20, ry=None):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.stack([c[0] + r * np.cos(a), c[1] + (ry or r) * np.sin(a)], 1)


def dense(o, step):
    q = []
    for a, b in zip(o, np.roll(o, -1, 0)):
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
        q += [a + (b - a) * j / k for j in range(k)]
    return np.array(q)


def patch(o, S, h=.005, step=.02, bev=.0025, col=WHITE, mat='cloth', hole=None, dome=0.0):
    """A flat shape laid on a surface, with a soft rim that sinks into it. S(uv, h) -> points."""
    o = dense(ccw(o), step)
    k = len(o)
    inn = grow(o, -bev)
    E = [(j, (j + 1) % k) for j in range(k)]
    P = inn
    if hole is not None:
        ho = dense(ccw(hole), step)
        hin = grow(ho, bev)
        E += [(k + j, k + (j + 1) % len(ho)) for j in range(len(ho))]
        P = np.vstack([P, hin])
    lo, hi = o.min(0), o.max(0)
    g = np.stack(np.meshgrid(np.arange(lo[0] + step / 2, hi[0], step), np.arange(lo[1] + step / 2, hi[1], step)), -1).reshape(-1, 2)
    if len(g):
        g = g[inside(g, inn)]
    if len(g) and hole is not None:
        g = g[~inside(g, hin)]
    if len(g):
        g = g[np.linalg.norm(g[:, None] - P[None], axis=2).min(1) > step * .45]
    P2 = np.vstack([P, g]) if len(g) else P
    vo, _, fo, ids, _, _ = delaunay_2d_cdt([Vector(x) for x in P2], E, [], 1, 1e-7, True)
    v2 = np.array([tuple(x) for x in vo])
    if hole is not None:
        mid = np.array([v2[list(x)].mean(0) for x in fo])
        fo = [x for x, w in zip(fo, inside(mid, hin)) if not w]
    where = {j: q for q, i in enumerate(ids) for j in i}
    top = np.full(len(v2), h)
    if dome:
        c, R = o.mean(0), np.linalg.norm(o - o.mean(0), axis=1).max()
        top = h + dome * np.clip(1 - (np.linalg.norm(v2 - c, axis=1) / R) ** 2, 0, 1)
    v, f = [S(v2, top)], [tuple(x) for x in fo]
    n0 = len(v2)
    uv = [v2]
    for loop, first in ((o, 0),) + (((ho, k),) if hole is not None else ()):
        kk = len(loop)
        v += [S(loop, h * .45), S(loop, -.006)]
        uv += [loop, loop]
        for j in range(kk):
            j2 = (j + 1) % kk
            a, b = where[first + j], where[first + j2]
            q = [(a, n0 + j, n0 + j2, b), (n0 + j, n0 + kk + j, n0 + kk + j2, n0 + j2)]
            f += [x[::-1] for x in q] if first else q
        n0 += 2 * kk
    g = Geo(np.vstack(v), f, mat=mat, sharp=50)
    # Face outwards, whichever way S lays the plane.
    t = f[0]
    if np.dot(np.cross(g.v[t[1]] - g.v[t[0]], g.v[t[2]] - g.v[t[0]]), (S(v2[list(t)], .05) - S(v2[list(t)], 0)).mean(0)) < 0:
        g.f = [x[::-1] for x in g.f]
    uv = np.vstack(uv)
    g.p0 = np.stack([uv[:, 0], np.zeros(len(uv)), uv[:, 1]], 1)
    return g.paint(col).surface('smooth')


class Cast:
    """Drops points onto a mesh along a direction, and lifts them by h along its smooth normal."""

    def __init__(s, g):
        s.v, s.f, s.n = g.v.copy(), list(g.f), g.normals()
        s.t = BVHTree.FromPolygons([tuple(p) for p in s.v], s.f)

    def hit(s, p, d, far=3.0):
        p, d = np.asarray(p, float), unit(d)
        loc, no, i, _ = s.t.ray_cast(Vector(p - d * far * .5), Vector(d), far)
        if loc is None:
            loc, no, i, _ = s.t.find_nearest(Vector(p))
        q = list(s.f[i])
        w = 1 / (np.linalg.norm(s.v[q] - np.array(loc), axis=1) + 1e-5)
        return np.array(loc), unit((s.n[q] * w[:, None]).sum(0))

    def near(s, p, h=0.0):
        loc, no, i, _ = s.t.find_nearest(Vector(p))
        q = list(s.f[i])
        w = 1 / (np.linalg.norm(s.v[q] - np.array(loc), axis=1) + 1e-5)
        return np.array(loc) + unit((s.n[q] * w[:, None]).sum(0)) * h

    def plane(s, o, u, v, d):
        """S(uv, h) for a flat drawing at o with axes u and v, thrown along d."""
        o, u, v = (np.asarray(x, float) for x in (o, u, v))

        def S(uv, h=0.0):
            uv = np.atleast_2d(uv)
            h = np.broadcast_to(h, len(uv))
            out = []
            for (a, b), q in zip(uv, h):
                x, n = s.hit(o + u * a + v * b, d)
                out.append(x + n * q)
            return np.array(out)
        return S


def crisp(g, fn, c, soft=.0065):
    """Paint c where fn(v) > 0 with a clean border: vertices beside it slide onto the line, and the faces part there."""
    f = fn(g.v)
    e = 1e-4
    gr = np.stack([(fn(g.v + d) - fn(g.v - d)) / (2 * e) for d in np.eye(3) * e], 1)
    n = g.normals()
    gr -= n * (gr * n).sum(1)[:, None]
    st = f / np.maximum((gr ** 2).sum(1), .05)
    near = np.linalg.norm(gr * st[:, None], axis=1) < soft
    g.v[near] -= (gr * st[:, None])[near]
    f = np.where(near, 0, f)
    on = [f[list(q)].sum() > 0 for q in g.f]
    ids, extra = {}, []
    for k, q in enumerate(g.f):
        if on[k]:
            for i in q:
                if i not in ids:
                    ids[i] = len(g.v) + len(extra)
                    extra.append(i)
    base = {i for k, q in enumerate(g.f) if not on[k] for i in q}
    keep = np.array(sorted(base))
    p0 = g._p0()
    remap = {i: j for j, i in enumerate(keep)}
    ex = {i: len(keep) + j for j, i in enumerate(extra)}
    col = np.vstack([g.col[keep], np.tile([*rgb(c), 1], (len(extra), 1))])
    g.f = [tuple((ex if on[k] else remap)[i] for i in q) for k, q in enumerate(g.f)]
    g.p0 = np.vstack([p0[keep], p0[extra]])
    g.v = np.vstack([g.v[keep], g.v[extra]])
    g.col = col
    g.sharp = 180
    return g


def tidy(g):
    return g.surface('smooth')


def bead(path, r, col, res=3, sides=7, mat='cloth'):
    return tidy(tube(path, r, sides=sides, res=res, sharp=180).paint(col).use(mat))


def hoop(path, w, t, col, mat='cloth', res=1):
    """Closed band through the points, w wide (up) and t thick, with rounded edges."""
    p = rounded3(path, res)
    n = len(p)
    c = p.mean(0)
    a = np.linspace(0, 2 * np.pi, 8, endpoint=False) + np.pi / 8
    sec = np.stack([np.sign(np.cos(a)) * abs(np.cos(a)) ** .7 * t, np.sign(np.sin(a)) * abs(np.sin(a)) ** .5 * w / 2], 1)
    tt = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    ax = unit(sum(np.cross(p[i] - c, p[(i + 1) % n] - c) for i in range(n)))
    v, f, k = [], [], len(sec)
    for i in range(n):
        o = unit(np.cross(unit(tt[i]), ax))
        v += [p[i] + o * x + ax * y for x, y in sec]
    for i in range(n):
        for j in range(k):
            f.append((i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k))
    g = Geo(np.array(v), f, sharp=60)
    vol = sum(np.dot(g.v[q[0]] - c, np.cross(g.v[q[1]] - c, g.v[q[2]] - c) + np.cross(g.v[q[2]] - c, g.v[q[3]] - c)) for q in f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return tidy(g.paint(col).use(mat))


def rounded3(o, res):
    o = np.asarray(o, float)
    n = len(o)
    return o if res < 2 else spline(np.vstack([o[-2:], o, o[:3]]), res)[2 * res:(2 + n) * res]


def lock(path, w, t, c0, c1, n=(0, 0, 1), mid=None, sides=8, res=3, prof=(.55, 1, .92, .6, 0), mat='skin'):
    """One sculpted tuft: a smooth lens-shaped lock along the path, sharp at the end. n: its upper side."""
    path = np.asarray(path, float)
    pr = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(prof)), prof)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    sec = np.stack([np.cos(a), np.where(np.sin(a) > 0, 1.0, .7) * np.sin(a) * (1 - .25 * np.abs(np.cos(a)))], 1)
    g = tube(path, [(w / 2 * q, t / 2 * q) for q in pr], section=sec, res=res, up=n, sharp=180)
    s = np.array([np.argmin(np.linalg.norm(spline(path, 8) - p, axis=1)) for p in g.v]) / (8 * (len(path) - 1))
    if mid:
        g.col[:, :3] = np.where((s < .5)[:, None], mix(c0, mid, smoothstep(s, 0, .5)), mix(mid, c1, smoothstep(s, .5, 1)))
    else:
        g.col[:, :3] = mix(c0, c1, smoothstep(s, .05, .95))
    return tidy(g.use(mat, 180))


def curve(p, d, n, L, lift=0.0, side=0.0, k=5):
    """Points of a lock: from p along d, bending away along n by lift and sideways."""
    d, n = unit(d), unit(n)
    s = np.cross(d, n)
    t = np.linspace(0, 1, k)[:, None]
    return np.asarray(p, float) + d * L * t + n * lift * L * t ** 2 + s * side * L * t ** 2


def flame2(w, h, bend=0.0):
    """Outline of one clean flame tongue: round foot, S-curve, sharp tip."""
    l = [(-.0, 0), (-.36, .08), (-.5, .30), (-.40, .55), (-.12, .80), (.10 + bend, 1.0)]
    r = [(.22, .74), (.40, .48), (.46, .26), (.32, .07)]
    a = spline(l, 5)
    b = spline([l[-1]] + r + [l[0]], 5)[1:-1]
    return np.vstack([a, b]) * (w, h)



def turned(o, deg, at=(0, 0)):
    q = math.radians(deg)
    o = np.asarray(o, float)
    return np.stack([o[:, 0] * math.cos(q) - o[:, 1] * math.sin(q), o[:, 0] * math.sin(q) + o[:, 1] * math.cos(q)], 1) + at






def scute(p, t, n, L, W, H, col=EMER3, top=EMER2, mat='skin'):
    """One keeled back plate at p: long axis t, standing up along n, its point swept backwards."""
    p, n = np.asarray(p, float), unit(n)
    t = unit(np.asarray(t, float) - n * np.dot(t, n))
    s = np.cross(n, t)
    a = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    rings = []
    for f in (-.25, 0, .3, .66):
        k = (1 - max(f, 0)) ** .85
        rings.append(np.array([p + t * (math.cos(x) * L / 2 * k + max(f, 0) * L * .34) + s * math.sin(x) * W / 2 * k ** 1.5 + n * f * H for x in a]))
    rings.append((p + t * L * .44 + n * H)[None])
    g = _stitch(rings, True, 180)
    h = np.clip((g.v - p) @ n / H, 0, 1)
    g.col[:, :3] = mix(col, top, smoothstep(h, .1, 1))
    return tidy(g.use(mat, 180))


CROWN = V((-.50, 0), (.50, 0), (.60, .62), (.30, .34), (0, .78), (-.30, .34), (-.60, .62))
ONE = V((-.30, 0), (.30, 0), (.30, .17), (.12, .17), (.12, 1), (-.08, 1), (-.32, .80), (-.32, .62), (-.10, .72), (-.10, .17), (-.30, .17)) - (0, .5)


def laurel(S, c, R, n, size, a0, a1, h, col, step, side):
    """Even leaves along an arc, each turned along it and shrinking towards the ends."""
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        k = size * (1 - .35 * i / (n - 1))
        for q in (1, -1):
            o = flame2(.50 * k, k)
            o = turned(o, math.degrees(a) + (0 if a1 > a0 else 180) + q * 30)
            o = o + c + V(math.cos(a), math.sin(a)) * (R + q * .09 * k)
            out.append(patch(o, S, h, step, col=col, mat='metal'))
    return out


# ================================================================ body

TORSO = ['hips', 'waist', 'chest', 'clav.L', 'clav.R', 'neck']
body = fuse([tube([(0, .02, 1.27), (0, .02, 1.36), (0, .01, 1.55), (0, -.02, 1.80), (0, -.02, 2.02), (0, .0, 2.20), (0, .0, 2.34)],
                  [(.37, .31), (.42, .36), (.45, .39), (.52, .435), (.55, .43), (.44, .36), (.30, .28)], sides=40, res=5, cap='flat'),
             *[ball((.27, .25, .25), 24, 16).move(q * .47, 0, 2.10) for q in (1, -1)],
             tube([(0, .02, 2.12), (0, -.03, 2.32), (0, -.14, 2.50), (0, -.20, 2.62)], [.34, .305, .275, .24], sides=28, res=5)],
            voxel=.026, smooth=7, tris=4800)
body.grad(EMER3, EMER, 'z', 1.2, 1.9)
body.tint(EMER2, lambda v, n: smoothstep(n[:, 2], .3, 1) * .5)
BELLY = lambda v: np.where(v[:, 1] < .02, .30 + .05 * np.clip(v[:, 2] - 1.5, 0, .5) - 1.1 * np.clip(v[:, 2] - 2.12, 0, 1) - np.abs(v[:, 0]), -.05)
crisp(body, BELLY, LIME2, .016)
m.add(body, bones=TORSO, power=4)
BD = Cast(body)
bf = BD.plane((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))
for i in range(9):                             # broad belly plates, each lapping over the one below
    z0 = 1.44 + .098 * i
    w = .285 + .048 * math.sin(math.pi * min(i / 7, 1)) - .10 * max(i - 6, 0) ** 1.2 * .5
    o = rounded([(-w, z0 + .022), (0, z0 - .012), (w, z0 + .022), (w * .97, z0 + .104), (0, z0 + .078), (-w * .97, z0 + .104)], 4)
    m.add(patch(o, bf, .010 + .002 * (i % 2), .10, .006, col=LIME, mat='skin', dome=.012), bones=TORSO, power=4)

# ================================================================ arms, tape and gloves

arm = tube([ap(-.06), ap(.04), ap(.20), ap(.34), ap(UA), ap(.56), ap(.74), ap(UA + FA)], [.20, .225, .200, .165, .148, .172, .138, .112], sides=28, res=5)
arm.grad(EMER3, EMER, tuple(AN), None, None)
arm.tint(LIME2, lambda v, n: smoothstep(-(n @ AN), .60, .72) * smoothstep((v - SH) @ AD, .10, .16) * .9)
m.add(tidy(arm), bones=['clav.L', 'arm1.L', 'arm2.L'], power=5, mirror=True)
AC = Cast(arm)
for x, k in ((.27, .95), (.36, .8), (.52, .8), (.63, .75)):          # a row of plates down the outside of each arm
    p, n = AC.hit(ap(x, .02, 0), -AN)
    m.add(scute(p - n * .006, AD, n, .125 * k, .095 * k, .060 * k), 'arm1.L' if x < UA else 'arm2.L', mirror=True)
W = UA + FA
AP = lambda x, r, n=24: [ap(x, math.cos(a) * r, math.sin(a) * r) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
m.add(tidy(tube([ap(W - .13), ap(W - .05), ap(W + .02)], [.136, .126, .122], sides=26, res=3).paint(WHITE).use('cloth')), 'arm2.L', mirror=True)
for x, r in ((W - .125, .140), (W - .085, .135)):
    m.add(hoop(AP(x, r), .018, .007, WHITE2), 'arm2.L', mirror=True)
G0 = W + .02
cuff = tube([ap(G0 - .055), ap(G0), ap(G0 + .07), ap(G0 + .12)], [.176, .166, .160, .17], sides=32, res=4, cap='flat')
glove = fuse([ball((.245, .245, .250), 30, 20), ball((.170, .230, .215), 26, 18).move(.120, 0, -.030),
              tube([(-.10, -.02, -.02), (0, 0, 0)], [.165, .19], sides=24),
              tube([(-.03, -.170, -.085), (.08, -.255, -.110), (.195, -.245, -.120), (.270, -.170, -.120)], [.072, .080, .078, .066], sides=18, res=5)],
             voxel=.020, smooth=6, tris=2600)
gl = lambda p: np.array([ap(G0 + .29 + x, y, z) for x, y, z in p])
glove.v = gl(glove.v)
glove.paint(ORG).tint(ORG2, lambda v, n: smoothstep(n @ AN, .35, 1) * .6)
glove.tint(ORG3, lambda v, n: smoothstep(-(n @ AN), .5, 1) * .6)
glove.use('gem', 180).surface('smooth')
m.add(glove, 'hand.L', mirror=True)
m.add(tidy(cuff.paint(INK).use('cloth')), 'hand.L', mirror=True)
m.add(hoop(AP(G0 + .012, .176, 30), .105, .014, GOLD, 'metal'), 'hand.L', mirror=True)
m.add(hoop(AP(G0 - .048, .182, 30), .028, .017, WHITE), 'hand.L', mirror=True)
GC = Cast(glove)
gT = GC.plane(ap(G0 + .29), tuple(AD), (0, 1, 0), tuple(-AN))
star = np.array([V(math.cos(a), math.sin(a)) * (1 if i % 2 == 0 else .46) for i, a in enumerate(np.linspace(0, 2 * np.pi, 10, endpoint=False))])
m.add(patch(star * .118 + (-.015, .02), gT, .007, .03, .004, col=WHITE), 'hand.L', mirror=True)
gF = GC.plane(ap(G0 + .29), (0, 1, 0), tuple(AN), tuple(-AD))
for i in range(4):                             # knuckle pads, evenly spaced over the fist
    y = -.125 + .088 * i
    m.add(patch(rounded([(y - .034, -.03), (y + .034, -.03), (y + .036, .07), (y, .10), (y - .036, .07)], 3), gF, .009, .03, .005, col=GOLD if i % 2 else GOLD2, mat='metal'), 'hand.L', mirror=True)

# ================================================================ trunks and the belt

LEGS = ['hips', 'leg1.L', 'leg1.R']
lg = [tube([(q * .215, .02, 1.14), (q * .262, .01, 1.00), (q * .292, -.012, .86), (q * .305, -.025, .745)], [.232, .240, .250, .262], sides=36, res=5, cap='flat') for q in (1, -1)]
shorts = fuse([tube([(0, .02, 1.36), (0, .025, 1.24), (0, .02, 1.10), (0, .015, 1.00)], [(.40, .35), (.425, .375), (.44, .37), (.28, .28)], sides=40, res=5), *lg], voxel=.030, smooth=4, tris=4800)
shorts.paint(ORG).use('cloth').surface('smooth')
H = Cast(shorts)
trim = []
for q in (1, -1):
    P = [(q * .305 + math.cos(a) * .264, -.025 + math.sin(a) * .264, .765) for a in np.linspace(0, 2 * np.pi, 34, endpoint=False)]
    trim += [hoop(P, .062, .013, WHITE), hoop([(x, y, .806) for x, y, _ in P], .016, .016, INK)]


def round_leg(q):
    """u: metres round the leg from its front, outwards; v: the height."""
    def S(uv, h=0.0):
        uv = np.atleast_2d(uv)
        h = np.broadcast_to(h, len(uv))
        out = []
        for (u_, z), k in zip(uv, h):
            d = V(q * math.sin(u_ / .25), -math.cos(u_ / .25), 0)
            x, n = H.hit(V(q * .275, -.005, z) + d * .8, -d, 1.6)
            out.append(x + n * k)
        return np.array(out)
    return S


for q in (1, -1):                              # broad white stripes with clean edges
    for deg in (12, 66, 120, 172):
        u0 = math.radians(deg) * .25
        trim.append(patch(rounded([(u0 - .062, .80), (u0 + .062, .80), (u0 + .056, 1.0), (u0 + .044, 1.22), (u0 - .044, 1.22), (u0 - .056, 1.0)], 3), round_leg(q), .009, .055, .006, col=WHITE))
for g in trim:
    m.add(g, bones=LEGS, power=6)
m.add(shorts, bones=LEGS, power=6)

belt = [(math.sin(a) * .462, .015 - math.cos(a) * .402, 1.360 + .02 * math.cos(a)) for a in np.linspace(0, 2 * np.pi, 40, endpoint=False)]
bone_b = dict(bones=['hips', 'waist'], power=3)
m.add(hoop(belt, .250, .026, INK, 'cloth'), **bone_b)
for dz in (.112, -.112):
    m.add(hoop([(x, y, z + dz) for x, y, z in belt], .026, .034, GOLD, 'metal'), **bone_b)


def on_belt(uv, h=0.0):
    """u: metres round the belt from its middle, v: height above its middle line."""
    uv = np.atleast_2d(uv)
    h = np.broadcast_to(h, len(uv))
    a = uv[:, 0] / .44
    return np.stack([np.sin(a) * (.486 + h), .015 - np.cos(a) * (.426 + h), 1.372 + uv[:, 1]], 1)


def medal(c, w, h, layers, step=.09):
    """A stepped oval plate: every layer a little smaller, higher and lighter."""
    out = []
    for i, (k, lift, col, mat) in enumerate(layers):
        o = np.array(
            [(math.copysign(abs(math.cos(t)) ** .8, math.cos(t)) * w * k + c[0], math.copysign(abs(math.sin(t)) ** .8, math.sin(t)) * h * k + c[1]) for t in np.linspace(0, 2 * np.pi, 26, endpoint=False)])
        out.append(patch(o, on_belt, lift, step, .006, col=col, mat=mat))
    return out


gold3 = ((1, .016, GOLD3, 'metal'), (.93, .030, GOLD, 'metal'), (.78, .036, INK, 'gem'))
plates = medal((0, .02), .300, .245, gold3)
for i in range(14):                            # round studs about the great plate
    a = 2 * math.pi * i / 14
    plates.append(patch(circle(.027, (.304 * math.cos(a), .02 + .249 * math.sin(a)), 12), on_belt, .030, .04, .005, col=GOLD2, mat='metal', dome=.012))
plates.append(patch(CROWN * (.270, .200) + (0, .030), on_belt, .056, .03, .005, col=GOLD2, mat='metal'))
plates.append(patch(circle(.040, (0, .078), 14), on_belt, .070, .02, .004, col='#22ffa0', mat='glow:#22ffa0', dome=.02))
for x in (-.162, 0, .162):
    plates.append(patch(circle(.026, (x, .030 + .200 * (.70 if x else .86)), 12), on_belt, .066, .03, .004, col=GOLD, mat='metal', dome=.014))
plates += laurel(on_belt, V(0, .055), .180, 3, .125, 290, 345, .050, GOLD2, .06, 1) + laurel(on_belt, V(0, .055), .180, 3, .125, 250, 195, .050, GOLD2, .06, 1)
for q in (1, -1):
    for x, w, h in ((.445, .105, .150), (.660, .088, .125)):
        plates += medal((q * x, 0), w, h, gold3, .09)
        plates.append(patch(star * .058 * (w / .105) + (q * x, 0), on_belt, .052, .03, .003, col=GOLD2, mat='metal'))
for g in plates:
    m.add(g, **bone_b)

# ================================================================ legs and boots

thigh = tube([(.268, .0, 1.02), (.290, -.02, .86), tuple(KNEE + (0, 0, .03)), tuple(KNEE + (0, .03, -.06)), (.300, .050, .56), (.300, .050, .44)], [.185, .182, .160, .150, .158, .13], sides=26, res=4)
m.add(tidy(thigh.grad(EMER3, EMER, 'z', .5, .95)), bones=['leg1.L', 'leg2.L'], power=5, mirror=True)
kn = Cast(thigh)
p, n = kn.hit((.300, 0, .705), (0, 1, 0))
m.add(scute(p - n * .01, (0, .2, 1), n, .20, .17, .055), 'leg2.L', mirror=True)
FX0 = float(ANK[0])
shaft = tube([(FX0, .050, .17), (FX0, .052, .28), (FX0, .050, .42), (FX0, .045, .555)], [(.120, .135), (.116, .126), (.140, .148), (.160, .168)], sides=32, res=5, cap='flat')
m.add(tidy(shaft.grad(WHITE2, WHITE, 'z', .15, .35).use('bone')), 'leg2.L', mirror=True)
ringz = lambda z, r, ry=None, y=.05: [(FX0 + math.cos(a) * r, y + math.sin(a) * (ry or r * 1.06), z) for a in np.linspace(0, 2 * np.pi, 30, endpoint=False)]
m.add(hoop(ringz(.548, .166, .174, .045), .060, .016, ORG), 'leg2.L', mirror=True)
m.add(hoop(ringz(.500, .158, .166, .046), .018, .012, GOLD), 'leg2.L', mirror=True)
foot = fuse([ball((.125, .135, .110)).move(FX0, .085, .140), ball((.128, .190, .110)).move(FX0, -.050, .140), ball((.150, .185, .092)).move(FX0, -.260, .112),
             tube([(FX0, .050, .24), (FX0, .02, .18)], [.10, .11], sides=20)], voxel=.020, smooth=5, tris=1700)
foot.v[:, 2] = np.maximum(foot.v[:, 2], .055)
m.add(tidy(foot.grad(WHITE2, WHITE, 'z', .06, .20).use('bone')), bones=['foot.L', 'toe.L'], power=5, mirror=True)
FT = dict(bones=['foot.L', 'toe.L'], power=5, mirror=True)
BC_ = Cast(foot)
BT = BC_.plane((FX0, 0, 0), (1, 0, 0), (0, -1, 0), (0, 0, -1))
SF = Cast(shaft).plane((FX0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))
m.add(patch(rounded([(-.056, .20), (.056, .20), (.066, .53), (-.066, .53)], 3), SF, .006, .05, .004, col=ORG, mat='cloth'), 'leg2.L', mirror=True)
for i in range(5):                             # crossed laces up the shin
    z = .235 + .062 * i
    m.add(bead(SF([(-.060, z), (0, z + .014), (.060, z)], .014), .0125, WHITE), 'leg2.L', mirror=True)
for y in (.13, .19, .25):
    m.add(bead(BT([(-.066, y), (0, y + .008), (.066, y)], .008), .0135, ORG), **FT)
for q in (1, -1):
    S = BC_.plane((FX0, 0, 0), (0, -1, 0), (0, 0, 1), (-q, 0, 0))
    m.add(patch(rounded([(-.16, .085), (.10, .085), (.02, .15), (-.10, .215), (-.18, .20)], 3), S, .006, .04, .004, col=ORG, mat='bone'), **FT)
sol = np.array([(.0, .225), (.085, .195), (.125, .09), (.118, -.05), (.140, -.18), (.158, -.30), (.120, -.420), (0, -.455), (-.120, -.420), (-.150, -.30), (-.132, -.18), (-.112, -.05), (-.122, .09), (-.085, .195)])
o = rounded(sol, 3)
rings = []
for k, zz in ((.02, .0), (.93, .0), (1.0, .018), (1.0, .052), (.93, .070), (.02, .070)):
    q = V(0, -.12) + (o - V(0, -.12)) * k
    rings.append(np.stack([q[:, 0] + FX0, q[:, 1], np.full(len(q), zz)], 1))
m.add(tidy(_stitch(rings, False, 60).paint(GOLD).use('bone')), **FT)

# ================================================================ head: a long clean jaw, gold teeth, a crown


def hp(x, y, z):
    return HC + V(x, y, z)


upper = fuse([ball((.255, .27, .185), 34, 22).move(*hp(0, .05, .035)),
              tube([hp(0, -.02, .015), hp(0, -.24, .000), hp(0, -.46, -.020), hp(0, -.66, -.028), hp(0, -.78, -.030)], [(.235, .135), (.190, .108), (.150, .086), (.158, .084), (.130, .070)], sides=34, res=6),
              ball((.115, .085, .062), 22, 14).move(*hp(0, -.745, .040)),
              *[ball((.105, .125, .105), 22, 14).move(*hp(q * .148, -.075, .150)) for q in (1, -1)],
              *[ball((.135, .165, .120), 22, 14).move(*hp(q * .165, .070, -.035)) for q in (1, -1)]], voxel=.0215, smooth=6, tris=7000)
upper.v[:, 2] = np.where(upper.v[:, 1] < HC[1] + .02, np.maximum(upper.v[:, 2], HC[2] - .088), upper.v[:, 2])
upper.grad(EMER, EMER2, 'z', HC[2] - .06, HC[2] + .24)
upper.tint(EMER3, lambda v, n: smoothstep(.035 - np.abs(v[:, 0]), -.006, .010) * smoothstep(n[:, 2], .5, .8) * smoothstep(HC[1] - v[:, 1], .12, .2) * .55)
upper.tint('#7c1430', lambda v, n: smoothstep(-n[:, 2], .8, .95) * (v[:, 1] < HC[1] - .02))
LIP = lambda v: np.where(v[:, 1] < HC[1] + .16, HC[2] - .040 - .10 * np.clip(v[:, 1] - HC[1] + .1, 0, 1) - v[:, 2], -.05)
m.add(tidy(upper), 'head')
jaw = fuse([tube([hp(0, .10, -.150), hp(0, -.10, -.150), hp(0, -.32, -.140), hp(0, -.54, -.132), hp(0, -.735, -.128)], [(.215, .100), (.200, .088), (.158, .072), (.128, .062), (.108, .050)], sides=32, res=6),
            *[ball((.09, .13, .09), 18, 12).move(*hp(q * .150, .06, -.13)) for q in (1, -1)]], voxel=.0215, smooth=5, tris=2400)
jaw.v[:, 2] = np.where(jaw.v[:, 1] < HC[1] + .02, np.minimum(jaw.v[:, 2], HC[2] - .100), jaw.v[:, 2])
jaw.grad(LIME2, LIME, 'z', HC[2] - .24, HC[2] - .12)
jaw.tint('#7c1430', lambda v, n: smoothstep(n[:, 2], .8, .95) * (v[:, 1] < HC[1] - .02))
m.add(tidy(jaw), 'jaw')
F_, FJ = Cast(upper), Cast(jaw)
tongue_ = tube([hp(0, -.10, -.100), hp(0, -.35, -.088), hp(0, -.56, -.092)], [(.10, .022), (.085, .026), (.05, .018)], sides=16, res=4).paint('#ff7f9c')
m.add(tidy(tongue_), 'jaw')


def tooth(cast, y, z, q, L, r, up):
    p, n = cast.hit(hp(q * .5, y, z), (-q, 0, 0), 2)
    d = V(0, 0, up)
    p = p - n * r * .55
    return tidy(tube([p - d * .03, p + d * L * .35 + n * r * .5, p + d * L], [r, r * .85, 0], sides=10, res=3).paint(GOLD).tint(GOLD2, lambda v, n_: smoothstep(n_[:, 2], 0, 1) * .6).use('metal'))


for i, y in enumerate(np.linspace(-.20, -.70, 6)):
    k = (1.0, .8, 1.15, .8, 1.25, .9)[i]
    for q in (1, -1):
        m.add(tooth(F_, y, -.070, q, .092 * k, .031, -1), 'head')
for i, y in enumerate(np.linspace(-.25, -.65, 5)):
    for q in (1, -1):
        m.add(tooth(FJ, y, -.120, q, .078 * (1.15 if i % 2 else .9), .027, 1), 'jaw')
for q in (1, -1):
    for x, L in ((.040, .085), (.092, .10)):
        p = hp(q * x, -.838 + x * .35, -.080)
        m.add(tidy(tube([p + (0, 0, .03), p + (0, -.012, -.03), p + (0, 0, -L)], [.026, .022, 0], sides=12, res=4).paint(GOLD).use('metal')), 'head')
    # Nostrils, eyes, lids and brows.
    p, n = F_.hit(hp(q * .055, -.770, .20), (q * -.1, .35, -1))
    m.add(tidy(ball((.022, .030, .012), 14, 8).aim(tuple(p + n * .001), tuple(n)).paint(INK)), 'head')
    E = F_.plane(hp(q * .172, -.10, .160), (q * .86, .50, 0), (0, 0, 1), (-q * .50, .86, -.06))
    eye = rounded([(-.066, -.018), (-.030, -.052), (.030, -.052), (.066, -.014), (.060, .030), (.010, .024), (-.050, .008)], 4)
    lin = rounded([(-.080, -.022), (-.034, -.068), (.036, -.068), (.082, -.018), (.090, .052), (.010, .042), (-.066, .022)], 4)
    m.add(patch(lin, E, .005, .022, .003, col=INK, mat='skin'), 'head')
    m.add(patch(eye, E, .010, .022, .003, col='#fff6c8', mat='bone', dome=.006), 'head')
    m.add(patch(clip_to(circle(.043, (0, -.012), 26), grow(eye, -.003)), E, .016, .02, .002, col='#ff9d0a', mat='glow:#ffb61e', dome=.004), 'head')
    m.add(patch(clip_to(circle(.0105, (0, -.012), 14, .036), grow(eye, -.004)), E, .0215, .02, .001, col='#170a1c', mat='bone', dome=.002), 'head')
    m.add(patch(circle(.0105, (-q * .018, .006), 12), E, .0260, .02, .001, col='#ffffff', mat='glow:#ffffff'), 'head')
    Q = E([(-.086, .018), (-.040, .046), (.020, .066), (.074, .082), (.120, .088)], .012)
    m.add(lock(Q, .058, .044, EMER3, EMER3, n=(0, -.6, 1), prof=(.5, 1, 1, .7, 0), sides=12, res=4), 'head')
    m.add(patch(rounded([(-.10, -.030), (.05, -.034), (.13, -.010), (.06, .012), (-.09, .006)], 3), F_.plane(hp(q * .2, .02, -.02), (0, 1, 0), (0, 0, 1), (-q, 0, 0)), .004, .03, .003, col=EMER2, mat='skin'), 'head')
# Plates over the back of the skull and the neck, in three rows.
SK = Cast(upper)
for y, zz in ((.17, .1), (.26, .0)):
    for x, k in ((0, 1.1), (.105, .85), (-.105, .85)):
        p, n = SK.hit(hp(x, y, .5), (0, -.35 - (y - .17) * 5, -1))
        m.add(scute(p - n * .008, (0, 1, -.4), n, .125 * k, .100 * k, .075 * k), 'head')

# The crown sits a little crooked.
cr = []
nC, zt = 40, []
for i in range(nC):
    t = (i / nC * 5) % 1
    zt.append(.070 + .125 * (1 - abs(2 * t - 1)) ** 1.35)
a = np.linspace(0, 2 * np.pi, nC, endpoint=False)
prof = [(.142, 0.0), (.150, .5), (.168, 1.0)]
outr = [np.stack([np.cos(a) * r, np.sin(a) * r, np.array(zt) * h], 1) for r, h in prof]
inr = [np.stack([np.cos(a) * (r - .016), np.sin(a) * (r - .016), np.array(zt) * h], 1) for r, h in prof[::-1]]
g = _stitch(outr + inr, False, 60)
f = [(j, (j + 1) % nC, 5 * nC + (j + 1) % nC, 5 * nC + j) for j in range(nC)]
g.f += [q[::-1] for q in f]
cr.append(tidy(g.paint(GOLD).use('metal')))
cr.append(hoop([(math.cos(t) * .150, math.sin(t) * .150, .018) for t in a[::2]], .040, .012, GOLD2, 'metal'))
for i in range(5):
    t = 2 * math.pi * (i + .5) / 5
    cr.append(tidy(ball(.024, 12, 8).move(math.cos(t) * .170, math.sin(t) * .170, .204).paint(GOLD2).use('metal')))
    cr.append(tidy(ball((.016, .016, .024), 12, 8).move(math.cos(t) * .158, math.sin(t) * .158, .075).paint('#22ffa0').use('glow:#22ffa0')))
cr.append(tidy(ball((.134, .134, .110), 24, 12).move(0, 0, .035).paint(ORG).use('cloth')))
for g in cr:
    m.add(g.rot(4, 9, 18).move(*hp(.015, .060, .190)), 'head')

# ================================================================ tail

tl = tube(TP, TR, sides=22, res=4)
s_ = np.array([np.argmin(np.linalg.norm(spline(TP, 10) - p, axis=1)) for p in tl.v]) / (10 * (len(TP) - 1))
tl.paint(EMER).tint(EMER2, lambda v, n: smoothstep(n[:, 2], .2, 1) * .5)
tl.tint(LIME2, lambda v, n: smoothstep(-n[:, 2], .55, .68) * .95)
m.add(tidy(tl), bones=TAIL_B, power=4)
CP = spline(TP, 10)
CT = np.gradient(CP, axis=0)


def on_tail(x):
    i = x * (len(CP) - 1)
    g = lambda q: V(*[np.interp(i, range(len(CP)), q[:, k]) for k in range(3)])
    d = unit(g(CT))
    return g(CP), d, unit(np.cross((1, 0, 0), d) * (1 if np.cross((1, 0, 0), d)[2] > 0 else -1)), float(np.interp(i, np.arange(len(TR)) * 10, TR))


for i in range(12):                            # two rows of plates that join into one tall crest towards the tip
    x = .10 + .070 * i
    c, d, up, r = on_tail(x)
    k = 1 - .45 * i / 11
    if i < 6:
        for q in (1, -1):
            n = unit(up + V(q * (.62 - .07 * i), 0, 0))
            m.add(scute(c + n * (r - .012), d, n, .190 * k, .130 * k, .120 * k), bones=TAIL_B, power=4)
    else:
        m.add(scute(c + up * (r - .012), d, up, .190 * k, .105 * k, .185 * k), bones=TAIL_B, power=4)
for x, w, col in ((.905, .060, GOLD), (.868, .020, ORG), (.942, .020, ORG)):
    c, d, up, r = on_tail(x)
    m.add(hoop([c + (up * math.cos(t) + np.cross(d, up) * math.sin(t)) * (r + .006) for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)], w, .012, col, 'metal' if col == GOLD else 'cloth'), bones=TAIL_B, power=4)

# ================================================================ the robe


def hem(th):
    """How far down the cloth goes at each angle: long at the back with a vent for the tail, short over the arms."""
    t = np.abs(np.asarray(th, float))
    return 1 + 1.16 * (1 - smoothstep(t, 56, 84)) + .03 - .05 * smoothstep(t, 100, 138) - .62 * np.exp(-(t / 7.5) ** 2)


RB = ['chest', 'clav.L', 'clav.R', *[f'robe{i}_{k}' for i in range(4) for k in range(1, 5)]]


def robe_w(th, w):
    th, w = np.asarray(th, float), np.asarray(w, float)
    W_ = np.zeros((len(th), len(RB)))
    s = np.sin(np.radians(th))
    side = .95 * smoothstep(np.abs(s), .55, .95) * smoothstep(w, .2, .9)
    d = np.maximum(w - 1, 0)
    hang = smoothstep(d, 0, ROW * .8)
    W_[:, 0] = (1 - hang) * (1 - side)
    W_[:, 1] = (1 - hang) * side * (s > 0)
    W_[:, 2] = (1 - hang) * side * (s <= 0)
    c = np.clip((th - COLS[0]) / (COLS[-1] - COLS[0]) * 3, 0, 3)
    r = np.clip(d / ROW - .5, 0, 3)
    for i in range(4):
        for k in range(4):
            W_[:, 3 + i * 4 + k] = hang * np.maximum(1 - np.abs(c - i), 0) * np.maximum(1 - np.abs(r - k), 0)
    return W_


def robe_n(th, w):
    e = 1e-3
    a, b = robe_pt(np.asarray(th) + .1, w) - robe_pt(np.asarray(th) - .1, w), robe_pt(th, np.asarray(w) + e) - robe_pt(th, np.maximum(np.asarray(w) - e, 0))
    n = np.cross(a, b)
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)


def robe(g, th, w):
    g.w = ('custom', RB, robe_w(th, w))
    m.add(g)


m_add = m.add
TH = np.concatenate([np.linspace(-138, -84, 9), np.linspace(-79, 79, 45), np.linspace(84, 138, 9)])
VV = np.concatenate([np.linspace(0, .93, 19), [.955, .97, 1.0]])
tt, vv = np.meshgrid(TH, VV)
ww = vv * hem(tt)
for h, cols, band in ((.0, (ORG, WHITE), True), (-.016, (INK, INK), False)):     # satin outside, gold lining inside
    P = robe_pt(tt.ravel(), ww.ravel()) + robe_n(tt.ravel(), ww.ravel()) * h
    r, c = tt.shape
    n_out = len(P)
    f1, f2 = [], []
    for i in range(r - 1):
        for j in range(c - 1):
            q = (i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j)
            (f2 if (i >= 18 and i < 20) or j == 1 or j == c - 3 else f1).append(q)
    for fs, col in ((f1, cols[0]), (f2, cols[1])):
        ids = sorted({i for q in fs for i in q})
        re = {a_: b_ for b_, a_ in enumerate(ids)}
        g = Geo(P[ids], [tuple(re[i] for i in q) for q in fs], mat='cloth', sharp=180).paint(col)
        n = g.normals()
        if np.mean(np.sum(n * robe_n(tt.ravel()[ids], ww.ravel()[ids]), 1)) * (1 if band else -1) < 0:
            g.f = [q[::-1] for q in g.f]
        if col == ORG:                         # satin: light on the ridges of the folds, deep in the valleys
            t_ = tt.ravel()[ids]
            k = np.sin(t_ / 16.5 * np.pi) * smoothstep(ww.ravel()[ids], 1.1, 1.7)
            g.tint(ORG2, smoothstep(k, .1, 1) * .55).tint(ORG3, smoothstep(-k, .1, 1) * .60)
        g.p0 = np.stack([tt.ravel()[ids] * .01, np.zeros(len(ids)), ww.ravel()[ids]], 1)
        robe(g.surface('smooth'), tt.ravel()[ids], ww.ravel()[ids])
# A round golden edge all the way about the open cloth.
et = np.concatenate([TH, np.full(8, 138.), TH[::-1], np.full(8, -138.)])
ev = np.concatenate([np.ones(len(TH)), np.linspace(.94, .06, 8), np.zeros(len(TH)), np.linspace(.06, .94, 8)])
k0 = len(TH) + 8
et2, ev2 = np.concatenate([[-138.] * 7, TH, [138.] * 7]), np.concatenate([np.linspace(0, .94, 7), np.ones(len(TH)), np.linspace(.94, 0, 7)])
E = robe_pt(et2, ev2 * hem(et2))
g = tube(E, .021, sides=8, res=1, cap='round', sharp=180).paint(INK).use('cloth')
near_ = np.array([np.argmin(np.linalg.norm(E - p, axis=1)) for p in g.v])
robe(tidy(g), et2[near_], (ev2 * hem(et2))[near_])


UP = .20                                       # the crest sits high, where the tail does not hide it


def back_uv(x, z):
    """Drawing on the back, seen from behind (x to the right) -> the robe's own coordinates."""
    z = z + UP
    return np.degrees(-x / .56), np.where(z > 2.10, 1 - (z - 2.10) / .60, 1 + (2.10 - z))


def on_back(uv, h=0.0):
    uv = np.atleast_2d(uv)
    th, w = back_uv(uv[:, 0], uv[:, 1])
    return robe_pt(th, w) + robe_n(th, w) * np.broadcast_to(h, len(uv))[:, None]


def crest(g):
    robe(g, *back_uv(g.p0[:, 0], g.p0[:, 2]))


for g in ([patch(grow(CROWN * (.56, .34) + (0, 1.80), .022), on_back, .020, .06, .006, col=INK), patch(CROWN * (.56, .34) + (0, 1.80), on_back, .034, .06, .008, col=GOLD, mat='metal'),
           patch(grow(ONE * (.60, .46) + (0, 1.545), .022), on_back, .020, .06, .006, col=INK), patch(ONE * (.60, .46) + (0, 1.545), on_back, .034, .06, .008, col=WHITE)]
          + [patch(circle(.034, (x, 1.80 + .34 * z), 14), on_back, .046, .03, .006, col=GOLD2, mat='metal', dome=.012) for x, z in ((-.336, .64), (0, .81), (.336, .64))]
          + [patch(circle(.026, (x, 1.855), 12), on_back, .046, .03, .004, col='#22ffa0', mat='glow:#22ffa0', dome=.010) for x in (-.12, 0, .12)]):
    crest(g)

# High collar: stands up and leans out, open at the front.
CT_ = np.linspace(-142, 142, 44)
HV = np.linspace(0, 1, 6)


def collar_pt(th, v, h=0.0):
    a = np.radians(th)
    hgt = .20 + .15 * np.exp(-((np.abs(th) - 88) / 42) ** 2) - .06 * smoothstep(np.abs(th), 110, 142)
    r = .300 + .13 * v ** 1.6 + h
    return np.stack([np.sin(a) * r, .035 + np.cos(a) * (r - .01), 2.42 + hgt * v], -1)


tc, vc = np.meshgrid(CT_, HV)
for h, col, sgn in ((.012, ORG, 1), (-.012, INK, -1)):
    P = collar_pt(tc.ravel(), vc.ravel(), h)
    r, c = tc.shape
    fs = [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(r - 1) for j in range(c - 1)]
    g = Geo(P, fs, mat='cloth', sharp=180).paint(col)
    out = np.stack([np.sin(np.radians(tc.ravel())), np.cos(np.radians(tc.ravel())), 0 * tc.ravel()], 1)
    if np.mean(np.sum(g.normals() * out, 1)) * sgn < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(tidy(g), 'chest')
ce, cv = np.concatenate([[-142.] * 6, CT_, [142.] * 6]), np.concatenate([np.linspace(0, .9, 6), np.ones(len(CT_)), np.linspace(.9, 0, 6)])
m.add(bead(collar_pt(ce, cv), .024, WHITE, res=1, sides=8), 'chest')
for q in (1, -1):                              # two gold clasps and a chain hold the robe across the chest
    c = collar_pt(V(q * 141.), V(.05))[0] + V(0, -.02, -.01)
    m.add(tidy(ball((.058, .030, .058), 14, 8).move(*c).paint(GOLD).use('metal')), 'chest')
    m.add(tidy(ball((.030, .036, .030), 14, 10).move(*(c + (0, -.012, 0))).paint('#22ffa0').use('glow:#22ffa0')), 'chest')
c1 = collar_pt(V(141.), V(.05))[0] + V(0, -.03, -.03)
for i in range(9):
    t = (i + .5) / 9 * 2 - 1
    x = c1[0] * t
    z = c1[2] - .13 * (1 - t * t)
    p = BD.hit((x, 0, z), (0, 1, 0))[0]
    p[1] = min(p[1], c1[1]) - .016
    m.add(tidy(ball((.030, .016, .022), 8, 6).move(*p).paint(GOLD if i % 2 else GOLD2).use('metal')), 'chest')

# ================================================================ effects: light with a crisp edge, sea-green and white

HOT, WARM, COOL = '#f2fff2', '#3dffb0', '#0aa86f'
AQUA, VIO, VIO2 = '#59e8ff', '#ffa552', '#f47b20'


def tongue(path, w, a=(.95, .95, .0), cols=(HOT, WARM, COOL), sides=6, res=3, prof=(0, .8, 1, .62, 0), flat=1.0):
    """One see-through tongue of fire along a path, with colour and fade running from root to tip."""
    path = np.asarray(path, float)
    pr = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(prof)), prof) * w
    g = tube(path, [(q, q * flat) for q in pr], sides=sides, res=res, cap='none', sharp=180)
    c = spline(path, 8)
    s = np.array([np.argmin(np.linalg.norm(c - p, axis=1)) for p in g.v]) / (len(c) - 1)
    g.col[:, :3] = np.where((s < .5)[:, None], mix(cols[0], cols[1], smoothstep(s, .05, .5)), mix(cols[1], cols[2], smoothstep(s, .5, .95)))
    g.col[:, 3] = np.interp(s, (0, .5, 1), a)
    g.v += P0
    return g.use('fx', 180)


def halo(R, r, col, alpha, seg=40, sides=7):
    """A glowing ring round the Y axis."""
    g = ring(R, r, seg, sides, sharp=180).rot(90, 0, 0).paint(col, alpha=alpha).use('fx')
    g.v += P0
    return g


pol = lambda r, a, y=0.: V(r * math.cos(a), y, r * math.sin(a))
fxadd = lambda g, b: m.add(g, b, fx=True)


def flat_ring(R, r, col, alpha, seg=44, sides=8):
    g = ring(R, r, seg, sides, sharp=180).paint(col, alpha=alpha).use('fx')
    g.v += P0
    return g


def swirl(b, n, R0, R1, h, w, cols, turn=1.3):
    """Curls of wind that wind outwards over the ground: take-off and landing."""
    for i in range(n):
        a0 = 2 * math.pi * i / n
        q = [V(math.cos(a0 + t * turn), math.sin(a0 + t * turn), 0) * (R0 + (R1 - R0) * t) + V(0, 0, h * math.sin(t * 2.4) * .8 + .03) for t in np.linspace(0, 1, 7)]
        fxadd(tongue(q, w, (.95, .95, .3), cols, 6, 3, flat=.7), b)


fxadd(flat_ring(1.0, .040, GOLD2, 1.0, 40, 5), 'fx_shrug')
fxadd(flat_ring(1.12, .016, VIO, .95, 40, 4), 'fx_shrug')
swirl('fx_coil', 6, .55, 1.35, .42, .10, (HOT, WARM, COOL), 1.5)
# Jabs: a cone of speed lines round the glove and a ring where it stops.
for b, c in (('fx_jab', (HOT, AQUA, VIO)), ('fx_jab2', (HOT, WARM, COOL))):
    for i in range(8):
        a = 2 * math.pi * i / 8
        fxadd(tongue([pol(.30, a, -.10), pol(.36, a, .10), pol(.34, a, .42), pol(.28, a, .85 if i % 2 else 1.15)], .050, (.95, .9, 0), c, 6, 3, prof=(.2, 1, .7, 0)), b)
    fxadd(halo(.44, .030, c[0], 1.0, 36, 6).move(0, -.16, 0), b)
    for i in range(8):
        a = 2 * math.pi * (i + .5) / 8
        fxadd(tongue([pol(.10, a, -.20), pol(.30, a, -.24), pol(.62 if i % 2 else .44, a, -.20)], .055, (1, 1, .7), (c[0], c[0], c[1]), 6, 2, prof=(.2, 1, 0)), b)

# The blow: petals of light, a hot heart, a crown of water, rings and drops.
for i in range(9):
    a = 2 * math.pi * i / 9 + math.pi / 2
    k = 1.0 if i % 2 == 0 else .76
    fxadd(tongue([pol(.06, a), pol(.38, a + .04, -.10), pol(.85 * k, a + .12, -.08), pol(1.50 * k, a + .16, .10)], .20, (1, .96, .7), (HOT, WARM, COOL), 8, 4, flat=.7), 'fx_burst')
    a += math.pi / 9
    fxadd(tongue([pol(.04, a, -.12), pol(.30, a, -.24), pol(.60, a + .08, -.24), pol(1.0, a + .10, -.12)], .13, (1, 1, .8), ('#ffffff', HOT, GOLD2), 7, 3), 'fx_burst2')
fxadd(ball(.32, 18, 12).paint('#ffffff', alpha=.95).use('fx').move(*P0), 'fx_burst2')
fxadd(flat_ring(1.0, .040, HOT, 1.0, 56, 6), 'fx_shock')
fxadd(flat_ring(1.10, .018, WARM, .95, 56, 5), 'fx_shock')
for i in range(13):
    a = 2 * math.pi * i / 13
    d, e, k = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0), (1.0 if i % 2 else .68)
    fxadd(tongue([d * .50, d * .74 + (0, 0, .22 * k), d * .96 + e * .06 + (0, 0, .66 * k), d * 1.16 + e * .12 + (0, 0, 1.16 * k)], .16, (.95, .95, .75), (COOL, WARM, HOT), 6, 3, prof=(.5, 1, .7, 0)), 'fx_crown')
for i in range(14):
    a, y = 2 * math.pi * i * .382 + .3, math.sin(i * 2.4) * .9
    d = unit(pol(1, a, y))
    q = .75 + .45 * ((i * .618) % 1)
    fxadd(tongue([d * (q - .15), d * (q - .02), d * (q + .10)], .052, (.6, 1, 1), (COOL, WARM, HOT), 6, 3, prof=(0, 1, 0)), 'fx_spark')
for b, L, c in (('fx_star', .75, HOT), ('fx_gleam', .42, '#ffffff')):       # four-pointed gleams
    for i in range(8):
        a = math.pi / 4 * i
        fxadd(tongue([pol(.0, a), pol(.10, a, -.03), pol(L if i % 2 == 0 else L * .42, a)], .060 if i % 2 == 0 else .04, (1, 1, .8), (c, c, GOLD2), 6, 3, prof=(.5, 1, 0)), b)

# Defend: a boxing ring of light. Posts, three ropes a side; the front ropes give where the blow lands.
RX, RY, RZ = 1.42, 1.30, (.50, 1.02, 1.54)
for sx in (-1, 1):
    for sy in (-1, 1):
        c = V(sx * RX, sy * RY, 0)
        for r0, c0, z0, z1 in ((.060, VIO2, 0, 1.70), (.075, GOLD, 1.66, 1.78), (.085, GOLD, 0, .08)):
            g = tube([c + (0, 0, z0), c + (0, 0, z1)], r0, sides=8, res=1, cap='flat', sharp=40).paint(c0, alpha=1).use('fx')
            g.v += P0
            fxadd(g, 'fx_post')
        g = ball(.095, 12, 7).move(*(c + (0, 0, 1.85))).paint(HOT, alpha=1).use('fx')
        g.v += P0
        fxadd(g, 'fx_post')
        for z in RZ:
            g = ball((.085, .085, .055), 8, 5).move(*(c + (0, 0, z))).paint(GOLD2, alpha=1).use('fx')
            g.v += P0
            fxadd(g, 'fx_post')
GIVE = lambda x: np.maximum(np.cos(np.clip(x / RX, -1, 1) * np.pi / 2), 0) ** 1.3
for z, c in zip(RZ, (WARM, '#ffffff', AQUA)):
    for y0, y1, x0, x1 in ((RY, RY, -RX, RX), (-RY, RY, -RX, -RX), (-RY, RY, RX, RX)):
        g = tube([(x0, y0, z), (x1, y1, z)], .032, sides=8, res=2, cap='none', sharp=180).paint(c, alpha=1).use('fx')
        g.v += P0
        fxadd(g, 'fx_back')
    g = tube([(x, -RY, z) for x in np.linspace(-RX, RX, 21)], .036, sides=8, res=1, cap='none', sharp=180).paint(c, alpha=1).use('fx')
    k = GIVE(g.v[:, 0])
    g.v += P0
    g.w = ('custom', ['fx_rope', 'fx_give'], np.stack([1 - k, k], 1))
    m.add(g, fx=True)
for k, w, c in ((1.10, .050, VIO2), (1.17, .020, AQUA)):          # the square on the floor
    for a_, b_ in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        p_, q_ = V(a_[0] * RX * k, a_[1] * RY * k, .02), V(b_[0] * RX * k, b_[1] * RY * k, .02)
        g = tube([p_, q_], (w, .012), sides=6, res=1, cap='flat', sharp=40).paint(c, alpha=.95).use('fx')
        g.v += P0
        fxadd(g, 'fx_mat')
for i in range(12):
    a = 2 * math.pi * i / 12
    fxadd(tongue([pol(.10, a), pol(.28, a, -.06), pol(.80 if i % 2 else .52, a, -.05)], .070, (1, 1, .7), ('#ffffff', HOT, WARM), 6, 3, prof=(.2, 1, 0)), 'fx_hit')
for R, w, c in ((.42, .034, '#ffffff'), (.62, .020, WARM)):
    fxadd(halo(R, w, c, .95, 44, 6), 'fx_wave')
DRAKE = []

# ================================================================ posing: joints from goals

HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
TAIL = {b: Vector(t) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}
FLIP = {'.L': V(1, 1, 1), '.R': V(-1, 1, 1)}


class Body:
    """World turn R and place X of every bone, with its turn against its parent q and its shift l."""

    def __init__(s):
        s.R, s.X, s.q, s.l = {None: Quaternion()}, {None: Vector((0, 0, 0))}, {}, {}
        s.over = 0.0

    def set(s, b, R, loc=(0, 0, 0)):
        p = PAR[b]
        s.R[b], s.q[b], s.l[b] = R, s.R[p].inverted() @ R, Vector(loc)
        s.X[b] = s.X[p] + s.R[p] @ (HEAD[b] - (HEAD[p] if p else Vector((0, 0, 0))) + s.l[b])

    def turn(s, b, q, loc=(0, 0, 0)):
        s.set(b, s.R[PAR[b]] @ q, loc)

    def at(s, b, p):
        """Where a point of the model goes when it rides on bone b."""
        return np.array(s.X[b] + s.R[b] @ (Vector(p) - HEAD[b]))

    def two(s, a, b, c, T, pole, rest):
        P, T = np.array(s.X[PAR[a]] + s.R[PAR[a]] @ (HEAD[a] - HEAD[PAR[a]])), np.asarray(T, float)
        la, lb = (HEAD[b] - HEAD[a]).length, (HEAD[c] - HEAD[b]).length
        d = T - P
        D = np.linalg.norm(d)
        s.over = max(s.over, D - (la + lb))
        u = d / D
        D = min(max(D, abs(la - lb) + .02), (la + lb) * .998)
        pole = unit(pole - u * (np.asarray(pole) @ u))
        x = (la * la + D * D - lb * lb) / (2 * D)
        K = P + u * x + pole * math.sqrt(max(la * la - x * x, 0))
        E = P + u * D
        # The hinge axis is the same for both bones, so the joint bends like a joint.
        ax = np.cross(u, pole)
        for n, d_, r_ in ((a, K - P, HEAD[b] - HEAD[a]), (b, E - K, HEAD[c] - HEAD[b])):
            rx = np.cross(unit(r_), rest)
            s.set(n, Mq(frame3(d_, ax) @ frame3(r_, rx).T))
        return E


def pchip(x, y, q):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) == 1:
        return y[0]
    h = np.diff(x)
    dl = np.diff(y, axis=0) / h[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = dl[i - 1] * dl[i] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            g[i] = np.where(ok, (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i]), 0)
    i = int(np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2))
    t = (q - x[i]) / h[i]
    return (y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + g[i + 1] * h[i] * t * t * (t - 1))




# The ready pose: a boxer's stance, broad and at ease, both gloves up beside the long jaw.
BASE = dict(
    hp=(.0, .06, 1.115), hr=(4, 0, -16),       # hips: place, turn
    cr=(8, 0, -14), er=(3, 0, 6),              # chest and head turns, in the world
    fl=(.36, -.26, .215, 8, 0, 0),             # feet: ankle place, then yaw, pitch, roll
    fr=(-.38, .30, .215, -30, 0, 0),
    kl=(.35, -1, 0), kr=(-.45, -1, 0),         # where the knees point
    al=(.60, -.50, 1.84), ar=(-.58, -.40, 1.86),           # wrists, riding on the chest
    pl=(.7, .3, -1), pr=(-.7, .3, -1),         # where the elbows point
    tl=(0, 0, 0), tr=(0, 0, 0),                # gloves: twist, bend, swing
    ta=(-4, 0, 3), ja=(5,), ro=(0,), sg=(0, 0))            # tail: lift, swing, curl; jaw; robe flare; shoulders up, back
fist = lambda B, q, x=.36: B.at('hand' + q, ap(G0 + x) * FLIP[q])


def controls(keys, L, extra=None):
    tr = {}
    for n, b in BASE.items():
        t = {0: b, L: b}
        for f, k in keys.items():
            if n in k:
                t[f] = k[n]
        fr = sorted(t)
        tr[n] = (fr, [np.atleast_1d(np.asarray(t[f], float)) for f in fr])

    def fn(f):
        c = {n: pchip(a, b, f) for n, (a, b) in tr.items()}
        return extra(f, c) if extra else c
    return fn




SPRING = {'tail': (.26, .62, .55), 'robe': (.24, .66, .10)}
SWAY = lambda f, k: math.sin(2 * math.pi * f / 45 - k * .6)
OUT = {f'robe{i}_{k}': Vector((math.sin(math.radians(th)), math.cos(math.radians(th)), 0)) for i, th in enumerate(COLS) for k in range(1, 5)}


def solve(c, f):
    B = Body()
    B.set('root', Quaternion())
    B.set('hips', quat(c['hr']), np.asarray(c['hp'], float) - V(0, 0, 1.26))
    B.set('waist', B.R['hips'].slerp(quat(c['cr']), .5))
    B.set('chest', quat(c['cr']))
    hd = quat(c['er'])
    B.set('neck', B.R['chest'].slerp(hd, .5))
    B.set('head', hd)
    B.turn('jaw', quat((float(c['ja'][0]), 0, 0)))
    for q in ('.L', '.R'):
        k = q[1].lower()
        g = 1 if q == '.L' else -1
        x = c['f' + k]
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, x[:3], c['k' + k], V(0, -1, 0))
        B.set('foot' + q, quat((x[4], x[5], x[3])))
        B.turn('toe' + q, quat((-max(float(x[4]), 0) * float(1 - smoothstep(x[2], .40, .60)), 0, 0)))
        ad, up = AD * FLIP[q], AN * FLIP[q]
        T, pole = B.at('chest', c['a' + k]), np.array(B.R['chest'] @ Vector(c['p' + k]))
        B.set('clav' + q, B.R['chest'])
        d = unit(np.array(B.R['chest'].inverted() @ Vector(T - np.array(B.X['clav' + q]))))
        B.turn('clav' + q, quat((0, -float(c['sg'][0]) * g, float(c['sg'][1]) * g)) @ Quaternion().slerp(Vector(ad).rotation_difference(Vector(d)), .14))
        B.two('arm1' + q, 'arm2' + q, 'hand' + q, T, pole, V(0, 1, 0))
        tw, be, sw = c['t' + k] * (1, 1, g)
        B.turn('hand' + q, Quaternion(Vector(ad), math.radians(tw * g)) @ Quaternion(Vector((0, 1, 0)), math.radians(be * g)) @ Quaternion(Vector(up), math.radians(sw * g)))
    up_, sw_, cu = c['ta']
    B.turn('tail1', quat((up_ + 1.5 * SWAY(f, 0), 0, sw_ + 3 * SWAY(f + 11, 0))), -APART)
    for k in range(2, 8):
        B.turn(f'tail{k}', quat((cu + 1.2 * SWAY(f, k), 0, sw_ * .4 + 3.2 * SWAY(f + 11, k))))
    for i, th in enumerate(COLS):
        ax = Vector((math.cos(math.radians(th)), -math.sin(math.radians(th)), 0))      # lifting about this turns the cloth outwards
        for k in range(1, 5):
            B.turn(f'robe{i}_{k}', Quaternion(ax, math.radians(float(c['ro'][0]) * (1 if k == 1 else .10) + 1.6 * SWAY(f + 7 * i, k))))
    return B


def hang(B, b, r):
    """Cloth: heavy, so it turns towards the ground, but only away from the body, never into it."""
    ln = r.length
    o = B.R['chest'] @ OUT[b]
    g = Vector((0, 0, -1)) - r / ln
    g -= o * min(g.dot(o), 0)
    return (r / ln + g * .75).normalized() * ln


SPR = [b for b in m.bones if b[:4] in SPRING]


def aim(B, b, x):
    p = PAR[b]
    base = B.R[p] @ B.q0[b]
    B.set(b, (base @ (TAIL[b] - HEAD[b])).rotation_difference(x) @ base, B.l[b])


FLOOR = {b: .85 * float(TR[k + 1]) + .01 for k, b in enumerate(TAIL_B)}


def simulate(bodies, L, loop):
    """Tails, ears, hair and fluff follow on springs. A bone's own pose is where its spring pulls to."""
    st = {}
    for B in bodies:
        B.q0 = {b: B.q[b].copy() for b in SPR}
    seq = (list(range(L)) * 3 if loop else [0] * 25 + list(range(L + 1)))
    for n, f in enumerate(seq):
        B = bodies[f]
        e = 1.0 if loop else float(smoothstep(f, L, L - 14))
        for b in SPR:
            k, damp, lim = SPRING[b[:4]]
            p = PAR[b]
            h = B.X[p] + B.R[p] @ (HEAD[b] - HEAD[p] + B.l[b])
            r = B.R[p] @ B.q0[b] @ (TAIL[b] - HEAD[b])
            if b[:4] == 'robe':
                r = hang(B, b, r)
            ln = r.length
            tgt = h + r
            x, v = st.get(b, (tgt, Vector((0, 0, 0))))
            for _ in range(2):
                v = (v + (tgt - x) * k) * damp
                x = x + v
            d = (x - h).normalized()
            u_ = r / ln
            if d.dot(u_) < lim:                # never swings further than its limit
                side = (d - u_ * d.dot(u_)).normalized()
                d = u_ * lim + side * math.sqrt(1 - lim * lim)
            if not loop and e < 1:
                d = (d * e + u_ * (1 - e)).normalized()
            if b[:4] == 'tail' and h.z + d.z * ln < FLOOR[b]:      # the ground is solid: the tail slides along it
                up = min((FLOOR[b] - h.z) / ln, .95)
                flat = Vector((d.x, d.y, 0)).normalized() * math.sqrt(1 - up * up)
                d = Vector((flat.x, flat.y, up))
                v = Vector((v.x, v.y, max(v.z, 0)))
            x = h + d * ln
            st[b] = (x, v)
            aim(B, b, d)
    if loop:
        bodies[L] = bodies[0]
    return bodies


_e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
ST = None


def make(name, L, keys, extra=None, loop=False, fx=None, **ev):
    """Solve every frame, run the springs, write the clip."""
    global ST
    fn = controls(keys, L, extra)
    bodies = simulate([solve(fn(f), f) for f in range(L + 1)], L, loop)
    over = max((b.over, i) for i, b in enumerate(bodies))
    if over[0] > .02:
        print(f'  {name}: a limb is {over[0]:.2f} m too short at frame {over[1]}')
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'} | {b: dict(loc=tuple(HOME - P0)) for b in FX})
    else:                                      # hand over to the idle clip without a jump
        for f in range(L + 1):
            w = max(1 - f / 4, 1 - (L - f) / 6, 0)
            if w > 0:
                for b in SPR:
                    bodies[f].q[b] = bodies[f].q[b].slerp(ST.q[b], float(smoothstep(w)))
    keep = range(0, L + 1, 2 if loop else 1)
    out = {f: {b: dict(rot=_e(bodies[f].q[b] @ ST.q[b].inverted()), loc=tuple(bodies[f].l[b] - ST.l[b])) for b in ST.q if b != 'root'} for f in keep}
    for b, a0, a1, g in (fx(bodies) if fx else ()):
        for f in range(a0, a1 + 1):
            p, r, s = g(f, (f - a0) / max(a1 - a0, 1))
            q = r if isinstance(r, Quaternion) else quat(r)
            out[f][b] = dict(rot=_e(q), loc=tuple(np.asarray(p, float) - HOME), scale=tuple(max(x, HIDDEN) for x in s) if not np.isscalar(s) else max(s, HIDDEN))
        for f in (a0 - 1, a1 + 1):
            out[f].setdefault(b, dict(rot=(0, 0, 0), scale=HIDDEN))
    m.clip(name, L, out, loop=loop, **ev)
    return bodies


pop = lambda t, a=.25, b=.7: float(smoothstep(t, 0, a) * (1 - smoothstep(t, b, 1)))      # grow, hold, vanish
ez = lambda t, a, b: float(smoothstep(t, a, b))


def tip(x, y, yaw, pitch):
    """Ankle goal for a foot whose heel is lifted by `pitch` while its toes stay where they are when it stands at x, y."""
    d = Vector((0, -.24, -.215))
    a = V(x, y, .215) + np.array(quat((0, 0, yaw)) @ d) - np.array(quat((pitch, 0, yaw)) @ d)
    return (*a, yaw, pitch, 0)


# ================================================================ idle

IDLE = 90


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u_ = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['hp'] = c['hp'] + V(.045 * s, -.02 * math.sin(2 * w), -.030 * u_)
    c['hr'] = c['hr'] + V(0, 1.2 * s, 2 * s)
    c['cr'] = c['cr'] + V(-2.5 * u_, 1.5 * s, 3 * math.sin(w - .4))
    c['er'] = c['er'] + V(2 * u_, -2 * s, -4 * math.sin(w - .8))
    c['al'] = c['al'] + V(0, .035 * math.sin(2 * w), .030 * math.sin(2 * w + .8))
    c['ar'] = c['ar'] + V(0, -.035 * math.sin(2 * w), -.030 * math.sin(2 * w + .8))
    c['sg'] = c['sg'] + V(2.5 * u_, 0)
    c['ja'] = c['ja'] + 5 * max(math.sin(w - .6), 0) ** 2
    return c


make('idle', IDLE, {}, breathe, loop=True)

# ================================================================ attack: shrug, jab, cross, coil, uppercut

JAB, CROSS, HIT = 17, 22, 36
SPOT = V(0, -3.0, 1.95)                      # where the blow lands
at = lambda x, y, z=0.: (x, y, .215 + z)
ATT = {
    5: dict(hp=(0, .10, 1.06), cr=(16, 0, -6), er=(10, 0, 2), al=(.62, -.34, 1.66), ar=(-.62, -.28, 1.66), sg=(12, -8), ja=(4,), ta=(-8, 0, 0)),
    10: dict(hp=(0, .10, 1.18), hr=(-4, 0, -4), cr=(-12, 0, 0), er=(-10, 0, 0), al=(.80, -.10, 1.62), ar=(-.80, -.10, 1.62), pl=(.8, .5, -.4), pr=(-.8, .5, -.4), sg=(10, 12), ro=(62,), ja=(24,), ta=(4, 0, 6)),
    13: dict(hp=(0, .02, 1.08), hr=(4, 0, -20), cr=(8, 0, -26), er=(2, 0, 4), al=(.46, -.34, 1.90), ar=(-.50, -.34, 1.90), sg=(4, 4), ro=(50,), ja=(6,)),
    JAB: dict(hp=(.02, -.42, 1.02), hr=(8, 0, -30), cr=(14, 0, -40), er=(4, 0, 0), al=(.56, -.80, 2.04), pl=(.8, .1, -.7), ar=(-.44, -.36, 1.96), fl=at(.34, -.95) + (6, 0, 0), sg=(4, -8), ro=(30,), ta=(-6, -6, 2)),
    19: dict(hp=(.02, -.52, 1.02), hr=(8, 0, -8), cr=(14, 0, -6), al=(.50, -.46, 1.96)),
    CROSS: dict(hp=(.04, -.72, .98), hr=(10, 0, 26), cr=(18, 0, 42), er=(4, 0, 4), ar=(-.56, -.80, 2.02), pr=(-.8, .1, -.7), al=(.42, -.34, 1.96), fr=tip(-.36, .06, -14, 34), fl=at(.34, -.95) + (6, 0, 0), sg=(4, -8), ro=(24,), ta=(-6, 8, 2)),
    29: dict(hp=(-.06, -.86, .720), hr=(16, -6, -34), cr=(38, -16, -62), er=(-6, -4, -6), ar=(-.62, -.10, 1.44), pr=(-.4, 1, -.3), al=(.40, -.50, 2.02), pl=(.7, .3, -1), tr=(0, 0, 0), fr=tip(-.40, -.36, -30, 12), fl=at(.36, -1.12) + (4, 0, 0), kl=(.55, -1, 0), kr=(-.6, -1, 0),
             sg=(0, 0), ro=(6,), ja=(2,), ta=(-10, -12, -2)),
    33: dict(hp=(0, -1.40, 1.10), hr=(-2, 0, 10), cr=(6, 6, 12), er=(-6, 0, 4), ar=(-.30, -.66, 1.96), pr=(-.6, .3, -1), al=(.52, -.20, 1.80), fr=tip(-.34, -.95, -10, 40), fl=tip(.34, -1.45, 6, 18), ta=(-12, 6, -2)),
    HIT: dict(hp=(.04, -1.78, 1.62), hr=(-10, 4, 34), cr=(-14, 14, 44), er=(-22, 6, 14), ar=(-.16, -.44, 2.86), pr=(-1, -.2, .1), al=(.66, -.10, 1.62), pl=(.8, .5, -.4), fr=(-.26, -1.44, .72, -6, 46, 0), fl=(.32, -1.62, .56, 8, 34, 0), kl=(.4, -1, 0), kr=(-.3, -1, .1),
              sg=(8, 0), ro=(18,), ja=(20,), ta=(-16, 10, -5)),
    42: dict(hp=(.06, -1.92, 1.84), hr=(-10, 4, 50), cr=(-14, 16, 60), er=(-20, 6, 26), ar=(-.14, -.32, 2.90), al=(.70, -.08, 1.60), fr=(-.26, -1.52, .86, 0, 52, 0), fl=(.34, -1.80, .78, 10, 44, 0), ro=(44,), ja=(26,), ta=(-8, 12, -2)),
    48: dict(hp=(.02, -1.92, .860), hr=(14, 0, 14), cr=(24, 0, 12), er=(-8, 0, 6), ar=(-.70, -.30, 2.10), pr=(-.8, .3, -.6), al=(.74, -.20, 1.86), pl=(.8, .3, -.6), fr=at(-.42, -1.66) + (-24, 0, 0), fl=at(.44, -2.10) + (12, 0, 0), kl=(.6, -1, 0), kr=(-.7, -1, 0), ro=(20,), ja=(4,), ta=(2, 0, 4), sg=(0, 0)),
    55: dict(hp=(0, -1.86, 1.17), hr=(-4, 0, 0), cr=(-12, 0, 2), er=(-16, 0, 0), ar=(-.78, -.06, 2.68), pr=(-1, .3, -.2), al=(.78, -.06, 2.68), pl=(1, .3, -.2), fr=at(-.42, -1.66) + (-24, 0, 0), fl=at(.44, -2.10) + (12, 0, 0), sg=(14, 0), ro=(14,), ja=(26,), ta=(2, 0, 6)),
    62: dict(hp=(0, -1.70, 1.04), hr=(8, 0, -6), cr=(12, 0, -6), er=(4, 0, 2), al=(.60, -.46, 1.92), ar=(-.58, -.40, 1.92), fr=at(-.42, -1.66) + (-24, 0, 0), fl=at(.44, -2.10) + (12, 0, 0), sg=(0, 0), ro=(4,), ja=(6,)),
    64: dict(hp=(0, -1.55, .98), hr=(14, 0, -6), cr=(18, 0, -10), fr=at(-.42, -1.66) + (-24, 0, 0), fl=at(.44, -2.10) + (12, 0, 0), ta=(-8, 0, 0)),
    68: dict(hp=(0, -.80, 1.24), hr=(0, 0, -12), cr=(4, 0, -14), fr=(-.38, -.55, .42, -28, 24, 0), fl=(.38, -1.05, .44, 9, 20, 0), ta=(2, 0, 6), ro=(10,)),
    72: dict(hp=(0, .02, .98), hr=(12, 0, -16), cr=(16, 0, -14), fr=at(-.38, .30) + (-30, 0, 0), fl=at(.36, -.26) + (8, 0, 0), ta=(-6, 0, 0), ro=(16,)),
    76: dict(hp=(0, .02, 1.07), fl=at(.36, -.26) + (8, 0, 0), fr=at(-.38, .30) + (-30, 0, 0), cr=(11, 0, -14)),
}


def lay_drake(B):
    """The dragon's tail of light: it winds up off the ground behind the blow, thicker and brighter towards the glove, with a
    crest of fins. Seven pieces, each on its own bone, that light up one after the other."""
    top = fist(B[HIT], '.R')
    q = [V(-.70, 1.35, .12), V(-1.50, .80, .22), V(-2.00, -.05, .42), V(-2.20, -.90, .76), V(-2.25, -1.60, 1.30), V(-2.02, -1.95, 1.98), V(-1.42, -1.90, 2.66),
         top + V(-.14, .04, .10), top + V(.30, .10, .50), top + V(.82, .02, .58), top + V(1.12, -.22, .26)]
    path = spline(np.array(q), 14)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    at_ = lambda s: V(*[np.interp(s * d[-1], d, path[:, k]) for k in range(3)])
    wid = lambda s: float(np.interp(s, (0, .15, .45, .74, .88, 1), (.012, .06, .14, .19, .13, .0)))
    ax = V(-.3, -1.0, 1.0)
    n = 7
    for i in range(n):
        s0, s1 = i / n, min((i + 1.0) / n, 1)
        ss = np.linspace(s0, s1, 7)
        P = np.array([at_(s) for s in ss])
        mid = P.mean(0)
        for k_, cols, al, off in ((1.0, (WARM, WARM, WARM), .80, 0), (.50, (HOT, HOT, HOT), 1.0, .004)):
            g = tongue(P - mid, 1.0, (al, al, al), cols, 16 if off == 0 else 8, 2, prof=[max(wid(s) * k_, .001) for s in ss])
            fxadd(g, f'fx_drake{i}')
        for s in np.linspace(s0, s1, 5)[:4] if i < n - 1 else []:
            p, t = at_(s), unit(at_(min(s + .01, 1)) - at_(max(s - .01, 0)))
            o = p - ax
            o = unit(o - t * (o @ t))
            w = wid(s)
            fxadd(tongue([p - mid + o * w * .6 + t * w * .4, p - mid + o * w * 1.35 + t * w * .1, p - mid + o * w * 2.3 - t * w * 1.1], w * .42, (1, 1, .9), (WARM, HOT, GOLD2), 6, 2, prof=(.9, .8, 0)), f'fx_drake{i}')
        DRAKE.append(mid)


def attack_fx(B):
    lay_drake(B)
    out = [('fx_shrug', 9, 18, lambda f, t: (V(0, .05, 1.0 + .5 * t), (0, 0, 0), (.85 + .75 * t ** .6) * (1 - ez(t, .55, .98)) * (t < .95)))]
    for b, a, q in (('fx_jab', JAB - 1, '.L'), ('fx_jab2', CROSS - 1, '.R')):
        def g(f, t, q=q, a=a):
            F = min(f, a + 2)
            d = unit(fist(B[F], q) - B[F].at('arm2' + q, HEAD['arm2' + q]))
            return fist(B[F], q, .34), Vector((0, -1, 0)).rotation_difference(Vector(d)) @ quat((0, 25 * t, 0)), (.55, 1.1, 1.18, .95, .55, .2, 0)[f - a]
        out.append((b, a, a + 6, g))
    out.append(('fx_coil', 25, 35, lambda f, t: (V(-.05, -.90, .04), (0, 0, 130 * t), (.55 + .6 * t) * (1 - ez(t, .62, .98)) * (t < .95))))
    for i in range(7):
        a = 29 + i
        out.append((f'fx_drake{i}', a, a + 15, lambda f, t, i=i, a=a: (DRAKE[i], (0, 0, 0), min((f - a + 1) / 2, 1) * (1 - ez(t, .62, .97)) * (t < .95))))
    out.append(('fx_burst', HIT, HIT + 12, lambda f, t: (SPOT, (0, 22 * t, 0), float(np.interp(f - HIT, (0, 1, 3, 7, 11, 12), (.55, 1.0, 1.2, 1.0, .2, 0))))))
    out.append(('fx_burst2', HIT, HIT + 9, lambda f, t: (SPOT + (0, -.05, 0), (0, -24 * t, 0), float(np.interp(f - HIT, (0, 1, 3, 8, 9), (.85, 1.3, 1.1, .15, 0))))))
    out.append(('fx_star', HIT, HIT + 5, lambda f, t: (SPOT + (0, .35, .1), (0, 12 * t, 0), (1.3, 1.9, 1.5, .9, .35, 0)[f - HIT])))
    out.append(('fx_shock', HIT, HIT + 10, lambda f, t: (V(0, -2.7, .03), (0, 0, 0), (.5 + 1.15 * t ** .6) * (1 - ez(t, .6, .98)) * (t < .95))))
    out.append(('fx_crown', HIT, HIT + 13, lambda f, t: (V(0, -2.7, .02), (0, 0, 24 * t), float(np.interp(f - HIT, (0, 2, 5, 9, 12, 13), (.4, 1.0, 1.12, .85, .2, 0))) * V(1, 1, float(np.interp(f - HIT, (0, 3, 13), (.6, 1.2, .5)))))))
    out.append(('fx_spark', HIT + 1, HIT + 15, lambda f, t: (SPOT + (0, 0, .4 * t - 1.0 * t * t), (0, 20 * t, 0), (.8 + 1.0 * t ** .6) * (1 - ez(t, .7, .98)) * (t < .95))))
    out.append(('fx_gleam', 54, 60, lambda f, t: (B[f].at('hips', V(.12, -.50, 1.50)), (0, 20 * t, 0), (.4, 1.0, 1.15, .9, .5, .2, 0)[f - 54])))
    return out


make('attack', 84, ATT, fx=attack_fx, hit=HIT)

# ================================================================ defend: high guard inside a ring of light

high = dict(al=(.235, -.520, 2.180), ar=(-.235, -.520, 2.180), pl=(.35, -.35, -1), pr=(-.35, -.35, -1), sg=(10, -14))
feet = dict(fl=at(.46, -.20) + (12, 0, 0), fr=at(-.46, .22) + (-22, 0, 0), kl=(.5, -1, 0), kr=(-.55, -1, 0))
DEF = {
    5: dict(hp=(0, .06, 1.16), cr=(-4, 0, -4), er=(-4, 0, 2), al=(.78, -.22, 2.10), ar=(-.78, -.22, 2.10), ro=(16,), sg=(8, 8), ja=(10,)),
    11: dict(hp=(0, .10, .93), hr=(12, 0, 0), cr=(20, 0, 0), er=(6, 0, 0), ro=(4,), ja=(1,), ta=(-2, 0, 5), **feet, **high),
    23: dict(hp=(0, .10, .95), hr=(12, 0, 0), cr=(19, 0, 0), er=(6, 0, 0), ro=(4,), ja=(1,), ta=(0, 0, 5), **feet, **high),
    27: dict(hp=(0, .28, .88), hr=(6, 0, 0), cr=(8, 0, 0), er=(12, 0, 0), ro=(16,), ja=(3,), ta=(-10, 0, 2), **feet, **high),
    33: dict(hp=(0, .06, .96), hr=(12, 0, 0), cr=(20, 0, 0), er=(4, 0, 0), ro=(6,), ja=(1,), ta=(0, 0, 5), **feet, **high),
    44: dict(hp=(0, .09, .96), hr=(12, 0, 0), cr=(18, 0, 0), er=(4, 0, 0), ro=(4,), ja=(2,), ta=(0, 0, 4), **feet, **high),
    51: dict(hp=(0, .07, 1.12), hr=(2, 0, -10), cr=(2, 0, -10), er=(-4, 0, 6), al=(.80, -.34, 1.86), ar=(-.78, -.30, 1.86), ro=(8,), ja=(14,), fl=at(.36, -.26) + (8, 0, 0), fr=at(-.38, .30) + (-30, 0, 0)),
}
BLOW = 26


def defend_fx(B):
    up = lambda f, a: ez(f, a, a + 5) * (1 - ez(f, 46, 51)) * (f < 51)
    osc = lambda f: 0 if f < BLOW - 1 else math.exp(-(f - BLOW) / 6.5) * math.cos((f - BLOW) * .95) * .52
    z = lambda k: V(1, 1, max(k, 1e-5)) * (1 if k > 0 else 0)
    return [('fx_mat', 6, 51, lambda f, t: (V(0, 0, .0), (0, 0, 0), ez(f, 5, 9) * (1 - ez(f, 46, 51)) * (f < 51))),
            ('fx_post', 7, 51, lambda f, t: (V(0, 0, 0), (0, 0, 0), z(up(f, 6)))),
            ('fx_back', 9, 51, lambda f, t: (V(0, 0, 0), (0, 0, 0), z(up(f, 8)))),
            ('fx_rope', 9, 51, lambda f, t: (V(0, 0, 0), (0, 0, 0), z(up(f, 8)))),
            ('fx_give', 9, 51, lambda f, t: (V(0, osc(f), 0), (0, 0, 0), z(up(f, 8)))),
            ('fx_hit', BLOW, BLOW + 6, lambda f, t: (V(0, -1.36, 1.25), (0, 15 * t, 0), (.8, 1.35, 1.2, .9, .5, .2, 0)[f - BLOW])),
            ('fx_wave', BLOW, BLOW + 9, lambda f, t: (V(0, -1.40, 1.25), (0, 0, 0), (.5 + 1.2 * t ** .7) * (1 - ez(t, .6, .98)) * (t < .95))),
            ('fx_spark', BLOW + 1, BLOW + 12, lambda f, t: (V(0, -1.45, 1.25 + .2 * t - .7 * t * t), (0, 20 * t, 0), (.6 + .6 * t ** .6) * (1 - ez(t, .7, .98)) * (t < .95))),
            ('fx_shock', BLOW, BLOW + 9, lambda f, t: (V(0, 0, .03), (0, 0, 0), (1.2 + .7 * t) * (1 - ez(t, .6, .98)) * (t < .95)))]


make('defend', 66, DEF, fx=defend_fx, guard=(12, 45))

# ================================================================ summon: head bowed in his robe; then he rises, throws it open, roars, and strikes his gloves together

RISE, CLAP = 26, 45
bow = dict(hp=(0, .10, .80), hr=(14, 0, -6), cr=(36, 0, -4), er=(40, 0, 0), al=(.235, -.50, 1.86), ar=(-.235, -.50, 1.86), pl=(.6, -.1, -1), pr=(-.6, -.1, -1), kl=(.5, -1, 0), kr=(-.6, -1, 0), sg=(6, -12), ja=(0,), ro=(0,), ta=(-8, 0, 0))
SUM = {
    0: bow,
    13: {**bow, 'hp': (0, .10, .82)},
    19: {**bow, 'er': (8, 0, 0), 'hp': (0, .10, .80), 'ja': (3,)},
    RISE: dict(hp=(0, .06, 1.18), hr=(-4, 0, -8), cr=(-10, 0, -4), er=(-12, 0, 2), al=(.80, -.16, 1.80), ar=(-.80, -.16, 1.80), pl=(.9, .4, -.5), pr=(-.9, .4, -.5), sg=(12, 10), ro=(60,), ja=(24,), ta=(2, 0, 6), kl=(.35, -1, 0), kr=(-.45, -1, 0)),
    34: dict(hp=(0, .08, 1.15), hr=(-4, 0, -8), cr=(-13, 0, -4), er=(-15, 0, 4), al=(.84, -.12, 1.84), ar=(-.84, -.12, 1.84), pl=(.9, .4, -.5), pr=(-.9, .4, -.5), sg=(13, 10), ro=(40,), ja=(28,), ta=(2, 0, 6)),
    40: dict(hp=(0, .08, 1.14), cr=(-8, 0, -6), er=(-8, 0, 4), al=(.86, -.20, 1.90), ar=(-.86, -.20, 1.90), sg=(8, 8), ro=(26,), ja=(16,)),
    CLAP: dict(hp=(0, .04, 1.03), hr=(8, 0, -8), cr=(16, 0, -6), er=(2, 0, 2), al=(.27, -.60, 1.92), ar=(-.27, -.60, 1.92), pl=(.8, .1, -.8), pr=(-.8, .1, -.8), sg=(4, -14), ro=(20,), ja=(5,), ta=(-6, 0, 2)),
    49: dict(hp=(0, .05, 1.05), cr=(13, 0, -8), al=(.33, -.58, 1.90), ar=(-.33, -.58, 1.90), ro=(8,), ja=(4,)),
}


def summon_fx(B):
    mid = (fist(B[CLAP], '.L') + fist(B[CLAP], '.R')) / 2
    return [('fx_shrug', RISE - 2, RISE + 8, lambda f, t: (V(0, .05, 1.0 + .5 * t), (0, 0, 0), (.85 + .85 * t ** .6) * (1 - ez(t, .55, .98)) * (t < .95))),
            ('fx_shock', RISE - 1, RISE + 9, lambda f, t: (V(0, 0, .03), (0, 0, 0), (.6 + 1.0 * t ** .6) * (1 - ez(t, .6, .98)) * (t < .95))),
            ('fx_star', CLAP, CLAP + 5, lambda f, t: (mid + V(0, -.10, 0), (0, 12 * t, 0), (.7, 1.1, .9, .55, .2, 0)[f - CLAP])),
            ('fx_wave', CLAP, CLAP + 9, lambda f, t: (mid + V(0, -.06, 0), (0, 0, 0), (.4 + 1.0 * t ** .7) * (1 - ez(t, .6, .98)) * (t < .95))),
            ('fx_spark', CLAP + 1, CLAP + 12, lambda f, t: (mid + V(0, -.1, .2 * t - .7 * t * t), (0, 20 * t, 0), (.5 + .6 * t ** .6) * (1 - ez(t, .7, .98)) * (t < .95)))]


def settle(f, c, L):
    """The last frames run into the first breath of the idle clip, so that nothing jumps."""
    b, w = breathe(0, dict(c)), float(smoothstep(f, L - 10, L))
    return {k: c[k] + (np.asarray(b[k], float) - c[k]) * w for k in c}


make('summon', 62, SUM, lambda f, c: settle(f, c, 62), fx=summon_fx)

CARD = dict(clip='attack', frame=36, yaw=38, pitch=-6, zoom=.86, shift=(-.05, .03))

if __name__ == '__main__':
    m.finish(card=CARD)
