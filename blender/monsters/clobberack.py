"""Clobberack, Silverback Slugger: a huge gorilla batter, the medium monster of the Sports deck.

The kit is laid on the body: `Cast` drops flat shapes (numbers, letters, badges, eyes) onto a surface along a direction.
Each clip says where hips, feet, hands, bat, ball and mitt are; `solve` finds the limbs and closes the fists round the bat.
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

ORANGE, ORANGE2, ORANGE3 = '#f47b20', '#ff9c45', '#cf5a0e'     # the team's orange: main, light, deep
TRIM, TRIM2 = '#27305a', '#1a2142'                            # the one dark trim
CHALK = '#fff8ec'                                            # pinstripes, letters, numbers
LEAF = '#2fa84a'
GOLD, GOLD2 = '#ffc42b', '#d98a12'
SKIN, SKIN2, SKIN3 = '#94707c', '#c29aa4', '#66495e'         # bare face and hands
FUR, FUR2 = '#2c3040', '#454c62'
SILVER, SILVER2 = '#b7c2d3', '#f6f9fd'
WOOD, WOOD2, WOOD3 = '#a9612a', '#e0a050', '#6b3417'
LEATHER, LEATHER2, LEATHER3 = '#c4692a', '#ea9a4c', '#74340f'
WHITE = '#ffffff'
INK = '#1c1a28'
GUM = '#ff7fb6'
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

m = Monster('clobberack', 'Clobberack, Silverback Slugger', deck='Sports', attribute='EARTH', type='Beast-Warrior', level=6,
            atk=2500, defense=1600, accent='#ffd23d', range='ranged',
            lore='He carved his bat from the oldest tree in the forest, which had asked him politely to stop practising nearby. '
                 'Of the forty-four balls he has struck in earnest, astronomers still follow nine.')

# ================================================================ skeleton

DROP = math.radians(40)                      # how far the arms hang in the pose they are modelled in
AD, AN = V(math.cos(DROP), 0, -math.sin(DROP)), V(math.sin(DROP), 0, math.cos(DROP))   # along the arm, and its upper side
SH = V(.52, .0, 1.66)
UA, FA = .52, .50
W = UA + FA
ap = lambda x, y=0., z=0.: SH + AD * x + V(0, y, 0) + AN * z
HC = V(0, -.27, 2.12)                        # middle of the head
GRIP = ap(W + .135, 0, -.092)                # where a bar lies in the closed fist
APART = dict(bat=V(-3.2, 0, 0), ball=V(3.2, 0, 0), mitt=V(5.0, 0, 0), gum=V(6.2, 0, 0))   # loose gear is modelled off to the side, so that it bakes no shadow

m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .03, .92), (0, .03, 1.08), 'root')
m.bone('waist', (0, .03, 1.08), (0, .02, 1.34), 'hips')
m.bone('chest', (0, .02, 1.34), (0, -.02, 1.78), 'waist')
m.bone('neck', (0, -.06, 1.78), (0, -.18, 1.96), 'chest')
m.bone('head', (0, -.18, 1.96), (0, -.20, 2.40), 'neck')
m.bone('clav.L', (.12, 0, 1.70), tuple(SH), 'chest')
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(W)), 'arm1.L')
m.bone('hand.L', tuple(ap(W)), tuple(ap(W + .13)), 'arm2.L')
m.bone('fing.L', tuple(ap(W + .165, 0, -.01)), tuple(ap(W + .255, 0, -.01)), 'hand.L')
m.bone('tip.L', tuple(ap(W + .255, 0, -.01)), tuple(ap(W + .34, 0, -.01)), 'fing.L')
m.bone('thumb.L', tuple(ap(W + .05, -.085, -.03)), tuple(ap(W + .15, -.15, -.05)), 'hand.L')
m.bone('leg1.L', (.25, .03, .92), (.30, -.02, .52), 'hips')
m.bone('leg2.L', (.30, -.02, .52), (.31, .04, .15), 'leg1.L')
m.bone('foot.L', (.31, .04, .15), (.31, -.26, .06), 'leg2.L')
m.bone('side.L', (.21, -.24, 2.02), (.27, -.24, 1.82), 'head')
m.bone('mane.L', (.17, .02, 2.05), (.26, .20, 1.80), 'head')
m.mirror_bones()
m.bone('mane', (0, .03, 2.06), (0, .24, 1.82), 'head')
m.bone('jaw', (0, -.30, 2.02), (0, -.52, 1.92), 'head')
BAT0 = APART['bat'] + V(0, 0, .30)
BATL = 1.72
m.bone('bat', tuple(BAT0), tuple(BAT0 + V(0, 0, .5)), 'root')
m.bone('sprig', tuple(BAT0 + V(.13, 0, 1.18)), tuple(BAT0 + V(.24, 0, 1.36)), 'bat')
BR = .115
BALL0 = APART['ball'] + V(0, 0, .5)
m.bone('ball', tuple(BALL0), tuple(BALL0 + V(0, 0, .1)), 'root')
GUM0 = APART['gum'] + V(0, 0, .5)
m.bone('gum', tuple(GUM0), tuple(GUM0 + (0, -.1, 0)), 'root')
MITT0 = APART['mitt'] + V(0, 0, .6)
m.bone('mitt', tuple(MITT0), tuple(MITT0 + V(0, 0, .2)), 'root')

FX = ['fx_glint', 'fx_glint2', *[f'fx_sw{i}' for i in range(34, 44)], 'fx_crack', 'fx_crackring', 'fx_comet', 'fx_tail', 'fx_wake', 'fx_wake2',
      'fx_star', 'fx_star2', 'fx_petal', 'fx_ray', 'fx_shock', 'fx_ground', 'fx_dia', 'fx_dia2', 'fx_wall', 'fx_base1', 'fx_base2', 'fx_base3', 'fx_base4',
      'fx_catch', 'fx_catch2', 'fx_pop', 'fx_flip']
# Effects are modelled round P0, far behind the body. The stance brings their bones back to HOME, inside the body.
HOME, P0 = V(0, 0, .9), V(0, 14, .9)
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
    a = np.linspace(0, 2 * np.pi, 6, endpoint=False) + np.pi / 6
    sec = np.stack([np.sign(np.cos(a)) * abs(np.cos(a)) ** .6 * t, np.sign(np.sin(a)) * abs(np.sin(a)) ** .6 * w / 2], 1)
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


def turn2(o, deg, k=1.0, at=(0, 0)):
    """Turn, scale and place a flat outline."""
    q = math.radians(deg)
    o = np.asarray(o, float)
    return np.stack([o[:, 0] * math.cos(q) - o[:, 1] * math.sin(q), o[:, 0] * math.sin(q) + o[:, 1] * math.cos(q)], 1) * k + at


def oak(k=1.0):
    """The team's oak leaf: three even lobes a side and a short stem. About one unit high, centred."""
    r = [(.035, -.60), (.045, -.40), (.17, -.38), (.24, -.27), (.13, -.17), (.27, -.10), (.34, .04), (.17, .11), (.27, .22), (.25, .36), (.10, .36), (.06, .52)]
    r = spline(r, 4)
    return np.vstack([r, (0, .60), (r * (-1, 1))[::-1]]) * k


def star2(n, R, r, phase=90):
    a = np.radians(phase + np.arange(2 * n) * 180 / n)
    q = np.where(np.arange(2 * n) % 2 == 0, R, r)
    return np.stack([q * np.cos(a), q * np.sin(a)], 1)


def mark(S, c, r, badge=TRIM, rim=CHALK, leaf_=CHALK, h=.004, mat='cloth', deg=20):
    """The team mark: an oak leaf on a round badge with a rim."""
    c = V(*c)
    return [patch(circle(r * 1.20, c, 30), S, h, r * .4, col=rim, mat='metal' if rim == GOLD else mat), patch(circle(r, c, 28), S, h + .006, r * .4, col=badge, mat=mat),
            patch(turn2(oak(), deg, r * 1.45, c), S, h + .012, r * .25, col=leaf_, mat=mat)]


FOUR = V((.36, 0), (.57, 0), (.57, .22), (.68, .22), (.68, .41), (.57, .41), (.57, 1), (.31, 1), (0, .43), (0, .22), (.36, .22)) - (.34, .5)
FOUR_H = V((.36, .41), (.36, .74), (.18, .41)) - (.34, .5)


def number44(S, c, H, col=CHALK, edge=TRIM, h=.004, rim=.018, st=.04, gap=.10):
    out = []
    for q in (-1, 1):
        d = V(c[0] + q * (.34 + gap / 2) * H, c[1])
        o, k = FOUR * H + d, FOUR_H * H + d
        out += [patch(grow(o, rim), S, h, st, col=edge, hole=grow(k, -rim * .55)), patch(o, S, h + .007, st, col=col, hole=k)]
    return out


LETTER = dict(C=[[(.55, .82), (.42, 1), (.13, 1), (0, .84), (0, .16), (.13, 0), (.42, 0), (.55, .18)]], L=[[(0, 1), (0, 0), (.50, 0)]],
              O=[[(.28, 0), (.13, 0), (0, .16), (0, .84), (.13, 1), (.43, 1), (.56, .84), (.56, .16), (.43, 0), (.28, 0)]],
              B=[[(0, .5), (.38, .5), (.5, .62), (.5, .88), (.38, 1), (0, 1), (0, 0), (.40, 0), (.54, .13), (.54, .37), (.40, .5)]],
              E=[[(.52, 1), (0, 1), (0, 0), (.52, 0)], [(0, .5), (.42, .5)]], R=[[(0, 0), (0, 1), (.40, 1), (.54, .87), (.54, .62), (.40, .49), (0, .49)], [(.30, .49), (.56, 0)]])


def word(txt, S, c, H, w, step, col, h=.004, arch=0.0):
    """Raised block letters, drawn as flat strokes."""
    wide = [max(a for ln in LETTER[ch] for a, _ in ln) for ch in txt]         # every letter takes its own width, and the open side of an L less air
    air = step / (H * .92) - .54
    left = np.cumsum([0] + [q + air - (.17 if ch == 'L' else 0) for q, ch in zip(wide, txt)])
    mid, out = (left[-2] + wide[-1]) / 2, []
    for i, ch in enumerate(txt):
        x0 = (left[i] - mid + .28) * H * .92
        for ln in LETTER[ch]:
            p = V(*[(x0 + (a - .28) * H * .92, (b - .5) * H) for a, b in ln])
            q = [p[0]]
            for a, b in zip(p, p[1:]):
                k = max(1, int(np.linalg.norm(b - a) / .05))
                q += [a + (b - a) * j / k for j in range(1, k + 1)]
            q = np.array(q) + c
            q[:, 1] -= arch * (q[:, 0] - c[0]) ** 2
            out.append(strap(S(q, h), S(q, h + .03) - S(q, h), w, .007, col))
    return out


def strap(P, N, w, t, col, mat='cloth', closed=False, taper=None):
    """Flat ribbon with bevelled edges through the points P, lying on a surface with normals N."""
    P, N = np.asarray(P, float), np.array([unit(n) for n in N])
    n = len(P)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0)
    T = np.array([unit(x) for x in T])
    v, f = [], []
    prof = [(-.5, -.8), (-.5, .35), (-.34, 1), (.34, 1), (.5, .35), (.5, -.8)]
    for i in range(n):
        s = unit(np.cross(T[i], N[i]))
        ww = w * (taper[i] if taper is not None else 1)
        v += [P[i] + s * a * ww + N[i] * b * t for a, b in prof]
    k = len(prof)
    for i in range(n if closed else n - 1):
        j2 = (i + 1) % n
        f += [(i * k + j, i * k + j + 1, j2 * k + j + 1, j2 * k + j) for j in range(k - 1)]
    if not closed:
        f += [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))]
    g = Geo(np.array(v), f, mat=mat, sharp=50)
    a = g.v[list(f[2])]
    if np.dot(np.cross(a[1] - a[0], a[2] - a[0]), N[0]) < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col).surface('smooth')


def around(C_, y, r=.6, n=40, axis=(0, 0, 1), c=(0, 0, 0), u=(1, 0, 0), h=0.0, a0=0, a1=360):
    """Points and normals of the closed line where the plane at height y (along axis) cuts a surface."""
    axis, u = unit(axis), unit(u)
    w = np.cross(axis, u)
    P, N = [], []
    for a in np.radians(np.linspace(a0, a1, n, endpoint=abs(a1 - a0) < 359)):
        d = u * math.cos(a) + w * math.sin(a)
        o = np.asarray(c, float) + axis * y
        x, k = C_.hit(o + d * r, -d, 2 * r)
        P.append(x + k * h)
        N.append(k)
    return np.array(P), np.array(N)


def band(C_, y, w, t, col, mat='cloth', **kw):
    P, N = around(C_, y, **kw)
    return strap(P, N, w, t, col, mat, closed=abs(kw.get('a1', 360) - kw.get('a0', 0)) >= 359)


def tree(gs):
    v, f, n = [], [], 0
    for g in gs:
        v.append(g.v)
        f += [tuple(i + n for i in q) for q in g.f]
        n += len(g.v)
    return BVHTree.FromPolygons([tuple(p) for p in np.vstack(v)], f)


def cull(g, kill):
    keep = [q for q, k in zip(g.f, kill) if not k]
    ids = sorted({i for q in keep for i in q})
    mp = {i: j for j, i in enumerate(ids)}
    p0 = g._p0()[ids]
    g.v, g.col, g.f = g.v[ids], g.col[ids], [tuple(mp[i] for i in q) for q in keep]
    g.p0 = p0


def declutter(rays=26):
    """Drop faces that parts moving with them enclose on every side: skin under cloth, undersides of badges."""
    k = np.arange(rays) + .5
    ph, th = np.arccos(1 - 2 * k / rays), np.pi * (1 + 5 ** .5) * k
    dirs = [Vector(q) for q in np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)]
    groups, gone = {}, 0
    for g in m.parts:
        if not g.fx:
            groups.setdefault(g.w[1][0] if g.w[0] == 'rigid' else (g.w[0], tuple(g.w[1])), []).append(g)
    for gs in groups.values():
        tr = tree(gs)
        for g in gs:
            kill = []
            for q in g.f:
                p = g.v[list(q)]
                c = p.mean(0)
                n = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                l = np.linalg.norm(n)
                if l < 1e-12:
                    kill.append(True)
                    continue
                n = Vector(n / l)
                kill.append(all(tr.ray_cast(Vector(a) + n * .0015, d, 4)[0] is not None
                                for a in (c, *(c + (p - c) * .75)) for d in dirs if d.dot(n) > .08))
            if any(kill):
                gone += sum(len(q) - 2 for q, z in zip(g.f, kill) if z)
                cull(g, kill)
    m.parts[:] = [g for g in m.parts if len(g.f)]
    print(f'  {gone} hidden triangles left out')


# ================================================================ jersey

BODY = ['hips', 'waist', 'chest', 'clav.L', 'clav.R', 'arm1.L', 'arm1.R']
torso = tube([(0, .03, .93), (0, .02, 1.05), (0, .0, 1.22), (0, .0, 1.42), (0, .02, 1.62), (0, .02, 1.78), (0, -.02, 1.92)],
             [(.37, .30), (.395, .335), (.42, .36), (.475, .365), (.49, .34), (.38, .29), (.20, .19)], sides=48, res=6, cap='flat')
caps = []
for q in (1, -1):
    s = V(q, 1, 1)
    caps.append(tube([V(q * .20, .02, 1.70), s * SH + V(0, 0, .01), s * ap(.14), s * ap(.25)], [.23, .245, .235, .225], sides=36, res=6, cap='flat'))
    caps.append(ball((.25, .15, .19), 28, 18).move(q * .20, -.20, 1.55))        # chest
hump = ball((.40, .24, .30), 36, 22).move(0, .13, 1.62)
jersey = fuse([torso, *caps, hump], voxel=.033, smooth=8, tris=7400)
jersey.grad(ORANGE3, ORANGE, 'z', .95, 1.35).use('cloth').surface('smooth')
J = Cast(jersey)
kit = []
WAIST = .985
# Pinstripes: each runs down the body at its own bearing, and stops short of the collar and the hem. Those that would run into
# a number, the badge or the name end below it, so that these stand on a clean field.
FIELD = ((1, .37, 1.150), (-1, .385, 1.365))                                # behind and before: half width, lower edge
for i in range(26):
    a = 2 * math.pi * (i + .5) / 26
    d = V(math.sin(a), -math.cos(a), 0)
    top = 1.80 if abs(math.sin(a)) < .72 else 1.46
    for sy, hw, z0 in FIELD:
        p = J.hit(V(0, .02, z0 + .06), -d, 2.0)[0]
        if d[1] * sy > 0 and abs(p[0]) < hw and (sy > 0 or abs(p[0]) > .06):
            top = z0
    P, N = zip(*[J.hit(V(0, .02, z), -d, 2.0) for z in np.linspace(1.02, top, 12)])
    kit.append(strap(P, N, .017, .004, CHALK, taper=np.r_[np.ones(11), .8]))
front, back = J.plane((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), J.plane((0, 0, 0), (-1, 0, 0), (0, 0, 1), (0, -1, 0))
kit += number44(back, (0, 1.385), .385, h=.012)
pl = V((-.35, -.082), (.35, -.082), (.37, 0), (.35, .082), (-.35, .082), (-.37, 0))
pback = J.plane((0, 0, 1.70), (-1, 0, 0), (0, .10, 1), (0, -1, -.45))
kit.append(patch(grow(pl, .017), pback, .012, .05, .004, col=CHALK))
kit.append(patch(pl, pback, .020, .035, .004, col=TRIM))
kit += word('CLOBBER', pback, (0, 0), .108, .024, .092, CHALK, h=.030)
# Front: placket with three gold buttons, a small 44 and the badge over the heart.
P, N = zip(*[J.hit((0, 0, z), (0, 1, 0)) for z in np.linspace(1.80, 1.0, 16)])
kit.append(strap(P, N, .070, .013, ORANGE))
for q in (1, -1):
    P, N = zip(*[J.hit((q * .044, 0, z), (0, 1, 0)) for z in np.linspace(1.80, 1.0, 16)])
    kit.append(strap(P, N, .015, .012, CHALK))
for z in (1.60, 1.40, 1.20):
    p, n = J.hit((0, 0, z), (0, 1, 0))
    kit.append(tidy(ball((.026, .012, .026), 14, 8).aim(p + n * .016, (0, 0, 1), n).paint(GOLD).use('metal')))
kit += mark(front, (.245, 1.52), .088, h=.010)
uv = np.stack(np.meshgrid(np.linspace(-.38, -.10, 15), np.linspace(1.38, 1.62, 13)), -1).reshape(-1, 2)     # the 44 lies on a calm curve over the folds of the chest
bowl = lambda q: np.stack([np.ones(len(q)), q[:, 0], q[:, 1], q[:, 0] ** 2, q[:, 0] * q[:, 1], q[:, 1] ** 2], 1)
deep = front(uv)[:, 1]
fit = np.linalg.lstsq(bowl(uv), deep, rcond=None)[0]
off = np.percentile(bowl(uv) @ fit - deep, 97)


def calm(q, h=0.0):
    q = np.atleast_2d(q)
    h = np.broadcast_to(h, len(q))
    y = bowl(q) @ fit - off - h
    return np.stack([q[:, 0], np.where(h < 0, np.maximum(front(q)[:, 1] + .004, y), y), q[:, 1]], 1)


kit += number44(calm, (-.245, 1.50), .18, rim=.012, st=.03, h=.004, gap=.17)
for q in (1, -1):                              # shoulder caps: badge on top, two bands at the sleeve's end
    s = V(q, 1, 1)
    top = J.plane(s * ap(.02), (0, q, 0), tuple(-AD * s), tuple(-AN * s))
    kit += mark(top, (.02, .0), .098, h=.004)
    for x, w, c, t in ((.236, .052, TRIM, .012), (.193, .016, CHALK, .008)):
        P, N = around(J, 0, r=.5, n=40, axis=AD * s, c=s * ap(x), u=(0, 1, 0))
        kit.append(strap(P, N, w, t, c, closed=True))
m.add(jersey, bones=BODY, power=5)
for g in kit:
    m.add(g, bones=BODY, power=5)
# Collar: a thick green roll that lies on the shoulders.
for r, dz, w, t, c in ((1.0, 0, .062, .024, TRIM), (1.17, -.02, .018, .014, CHALK)):
    P, N = [], []
    for a in np.linspace(0, 2 * np.pi, 48, endpoint=False):
        o = V(math.sin(a) * .285 * r, -.045 - math.cos(a) * .245 * r, 1.90 + dz - .10 * math.cos(a))
        p, _, i, _ = J.t.find_nearest(Vector(o))
        P.append(J.near(o))
        N.append(unit(J.near(o, .05) - P[-1]))
    m.add(strap(P, N, w, t, c, closed=True), bones=BODY, power=5)

# ================================================================ trousers, belt

LEGS = ['hips', 'leg1.L', 'leg1.R', 'leg2.L', 'leg2.R']
pel = tube([(0, .03, 1.02), (0, .04, .92), (0, .05, .83), (0, .05, .765)], [(.375, .305), (.40, .33), (.37, .31), (.22, .20)], sides=44, res=6)
lg = [tube([(q * .205, .03, .90), (q * .250, .01, .74), (q * .295, -.01, .58), (q * .306, -.01, .48), (q * .308, .0, .39)], [.205, .212, .192, .172, .158], sides=36, res=6, cap='flat') for q in (1, -1)]
pants = fuse([pel, *lg], voxel=.031, smooth=6, tris=6000).grad(ORANGE3, ORANGE, 'z', .40, .75).use('cloth').surface('smooth')
H = Cast(pants)
trim = []
for q in (1, -1):
    axis = lambda z: V(q * float(np.interp(z, (.39, .48, .58, .74, .90), (.308, .306, .295, .250, .22))), .01, z)
    for a in range(-150, 181, 30):             # pinstripes round each leg; the one outside is the wide team stripe
        d = V(q * math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        if a in (180, 150, -150):
            continue
        hi = .93 if abs(a) < 80 else .86 if abs(a) < 100 else .62
        P, N = zip(*[H.hit(axis(z), -d, 1.2) for z in np.linspace(.415, hi, 12)])
        if a:
            trim.append(strap(P, N, .015, .004, CHALK))
        else:
            trim += [strap(P, N, .088, .005, CHALK), strap(P, N, .064, .011, TRIM)]
    P, N = around(H, .405, r=.215, n=36, c=(q * .308, .0, 0))
    trim.append(strap(P, N, .040, .014, TRIM, closed=True))
m.add(pants, bones=LEGS, power=5)
for g in trim:
    m.add(g, bones=LEGS, power=5)
P, N = around(H, .985, r=.8, n=56, c=(0, .03, 0))
P = P + N * .010
m.add(strap(P, N, .084, .020, TRIM2, 'skin', closed=True), 'hips')
for e in (.036, -.036):
    m.add(strap(P + (0, 0, e) + N * .012, N, .014, .010, GOLD, 'metal', closed=True), 'hips')
for a in (-52, -28, 28, 52, 128, 152, 208, 232):   # belt loops
    i = int(round((a + 270) % 360 / 360 * 56)) % 56
    m.add(strap([P[i] + N[i] * .022 + (0, 0, z) for z in (-.058, 0, .058)], [N[i]] * 3, .040, .012, ORANGE), 'hips')
bk = rounded([(-.105, -.062), (.105, -.062), (.125, 0), (.105, .062), (-.105, .062), (-.125, 0)], 3)
p = P[np.argmin(P[:, 1])]
Sb = lambda uv, h=0.0: np.stack([np.atleast_2d(uv)[:, 0], p[1] - .022 - np.broadcast_to(h, len(np.atleast_2d(uv))) + np.atleast_2d(uv)[:, 0] ** 2 * .9, .985 + np.atleast_2d(uv)[:, 1]], 1)
m.add(patch(bk, Sb, .022, .03, .008, col=GOLD, mat='metal', dome=.008), 'hips')
m.add(patch(grow(bk, -.026), Sb, .034, .03, .005, col=TRIM2, mat='skin', dome=.006), 'hips')
m.add(patch(turn2(oak(), 90, .125), Sb, .040, .02, .004, col=GOLD, mat='metal'), 'hips')
# Back pocket.
Hb = H.plane((0, 0, 0), (-1, 0, 0), (0, 0, 1), (0, -1, 0))
m.add(patch(rounded([(.12, .78), (.30, .78), (.30, .90), (.12, .90)], 2), Hb, .010, .03, .004, col=ORANGE3), 'hips')
m.add(patch(V((.11, .895), (.31, .895), (.31, .922), (.11, .922)), Hb, .014, .03, .004, col=TRIM), 'hips')
p, n = H.hit((-.21, 0, .845), (0, -1, 0))
m.add(tidy(ball((.022, .010, .022), 12, 8).aim(p + n * .014, (0, 0, 1), n).paint(GOLD).use('metal')), 'hips')

# ================================================================ legs: sock and boot

sock = tube([(.304, .0, .43), (.306, .012, .36), (.309, .026, .27), (.310, .036, .19), (.310, .036, .13)], [.140, .148, .138, .112, .112], sides=32, res=5, cap='flat')
m.add(tidy(sock.grad(TRIM2, TRIM, 'z', .14, .34).use('cloth')), 'leg2.L', mirror=True)
SK = Cast(sock)
for z, w, c in ((.330, .032, CHALK), (.278, .032, CHALK), (.304, .014, ORANGE)):
    P, N = around(SK, z, r=.3, n=32, c=(.31, .02, 0))
    m.add(strap(P, N, w, .008, c, closed=True), 'leg2.L', mirror=True)
FX0 = .315
boot = fuse([ball((.125, .130, .105), 24, 16).move(FX0, .055, .125), ball((.145, .19, .098), 24, 16).move(FX0, -.13, .110), ball((.140, .135, .076), 24, 16).move(FX0, -.265, .092),
             tube([(FX0, .035, .225), (FX0, .03, .16), (FX0, -.03, .11)], [.124, .124, .11], sides=28, cap='flat')], voxel=.021, smooth=6, tris=2400)
boot.v[:, 2] = np.maximum(boot.v[:, 2], .055)
m.add(tidy(boot.grad(ORANGE3, ORANGE, 'z', .06, .20).use('bone')), 'foot.L', mirror=True)
B = Cast(boot)
sol = [(.0, .185), (.080, .160), (.118, .07), (.108, -.06), (.142, -.18), (.132, -.31), (.070, -.395), (-.012, -.410), (-.088, -.375), (-.130, -.29), (-.126, -.17), (-.100, -.06), (-.110, .07), (-.076, .16)]
m.add(tidy(extrude(rounded(sol, 3), .046, .012).rot(-90, 0, 0).move(FX0, 0, .052).paint(CHALK).use('bone')), 'foot.L', mirror=True)
for x, y in ((.065, .10), (-.065, .10), (.085, -.17), (-.078, -.17), (.060, -.31), (-.052, -.31)):
    m.add(tidy(tube([(FX0 + x, y, .04), (FX0 + x, y, .0)], [.034, .022], sides=14, cap='flat', sharp=40).paint(GOLD).use('metal')), 'foot.L', mirror=True)
T = B.plane((FX0, 0, 0), (1, 0, 0), (0, -1, 0), (0, 0, -1))
m.add(patch(rounded([(-.050, .06), (.050, .06), (.060, .20), (0, .235), (-.060, .20)], 3), T, .004, .03, .003, col=CHALK), 'foot.L', mirror=True)
for y in (.085, .130, .175):
    q = V((-.075, y - .012), (-.03, y), (.03, y), (.075, y - .012))
    m.add(strap(T(q, .012), T(q, .04) - T(q, .012), .021, .009, TRIM), 'foot.L', mirror=True)
for q in (1, -1):
    S = B.plane((FX0, 0, 0), (0, -1, 0), (0, 0, 1), (-q, 0, 0))
    for a in range(2):
        k = V((-.075 + a * .065, .088), (-.020 + a * .065, .195))
        k = np.array([k[0] + (k[1] - k[0]) * t for t in np.linspace(0, 1, 5)])
        m.add(strap(S(k, .002), S(k, .03) - S(k, .002), .032, .007, TRIM if a else CHALK), 'foot.L', mirror=True)
P, N = around(B, .212, r=.3, n=32, c=(FX0, .035, 0))
m.add(strap(P, N, .036, .014, TRIM, closed=True), 'foot.L', mirror=True)

# ================================================================ arms and hands

ARM = ['arm1.L', 'arm2.L']
arm = tube([ap(.10), ap(.28), ap(.42), ap(UA), ap(.66), ap(.80), ap(.93), ap(1.0)], [.180, .180, .160, .158, .195, .195, .142, .120], sides=36, res=6, cap='flat')
m.add(tidy(arm.paint('#e56a14').use('cloth')), bones=ARM, power=6, mirror=True)
AR = Cast(arm)
for x, w, c in ((.64, .058, CHALK), (.735, .058, CHALK), (.83, .058, CHALK), (.6875, .016, TRIM), (.7825, .016, TRIM)):
    P, N = around(AR, x, r=.4, n=36, axis=AD, c=SH, u=(0, 1, 0))
    m.add(strap(P, N, w, .006, c, closed=True), bones=ARM, power=6, mirror=True)
# Right elbow, the one that faces the pitcher: a batter's guard, one plate over another, with the leaf on it.
gS = AR.plane(ap(.50), (0, 1, 0), tuple(-AD), tuple(-AN))
o8 = lambda w, h, c: V((-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c))
for g in (patch(o8(.128, .135, .05), gS, .020, .04, .010, col=TRIM), patch(o8(.108, .115, .044), gS, .034, .035, .010, col=CHALK, mat='bone', dome=.018),
          patch(turn2(oak(), 0, .125), gS, .052, .025, .004, col=ORANGE, mat='bone')):
    m.add(g.mirrored(), bones=[b[:-1] + 'R' for b in ARM], power=6)
for x in (.43, .575):
    P, N = around(AR, x, r=.4, n=36, axis=AD, c=SH, u=(0, 1, 0))
    m.add(strap(P, N, .040, .014, TRIM, closed=True).mirrored(), bones=[b[:-1] + 'R' for b in ARM], power=6)
# Gloves: green body with a gold knuckle bar, bare thick fingers in half sleeves.
HAND = ['hand.L', 'fing.L', 'tip.L', 'thumb.L']
loc = lambda g: g.warp(lambda v: np.array([ap(*p) for p in v]))
palm = [loc(ball((.115, .118, .068), 28, 18).move(W + .085, 0, 0)), tube([ap(W - .04), ap(W + .05)], [.098, .100], sides=24)]
fingers = []
for y, L, r in ((-.093, .150, .040), (-.031, .178, .042), (.031, .170, .042), (.091, .135, .038)):
    fingers.append(tube([ap(W + .10, y * .9, .0), ap(W + .165, y, .002), ap(W + .165 + L * .5, y * 1.02, -.004), ap(W + .165 + L, y * 1.02, -.020)], [r, r * 1.08, r, r * .86], sides=16, res=5))
th = tube([ap(W + .02, -.060, -.020), ap(W + .065, -.112, -.040), ap(W + .125, -.150, -.055), ap(W + .165, -.165, -.065)], [.044, .046, .042, .034], sides=16, res=5)
hand = fuse([*palm, *fingers, th], voxel=.0135, smooth=5, tris=3400)
hand.paint(SKIN3).tint(SKIN, lambda v, n: smoothstep(-(n @ AN), .1, .6))
hx = lambda v: (v - SH) @ AD - W
on_th = lambda v: smoothstep(-v[:, 1], .10, .12)
crisp(hand, lambda v: np.where(v[:, 1] < -.108, .080, .165) - hx(v), TRIM, .017)
m.add(tidy(hand), bones=HAND, power=7, mirror=True)
HD = Cast(hand)
hS = HD.plane(ap(W), (0, 1, 0), tuple(-AD), tuple(-AN))
m.add(patch(rounded([(-.105, -.165), (.105, -.165), (.100, -.120), (-.100, -.120)], 2), hS, .006, .03, .005, col=GOLD, mat='metal', dome=.010), 'hand.L', mirror=True)
for g in (patch(circle(.052, (0, -.062), 22), hS, .003, .03, .003, col=CHALK), patch(turn2(oak(), 0, .078, (0, -.062)), hS, .008, .02, .002, col=ORANGE)):
    m.add(g, 'hand.L', mirror=True)
P, N = around(HD, W - .012, r=.3, n=30, axis=AD, c=SH, u=(0, 1, 0))
m.add(strap(P, N, .062, .018, ORANGE, closed=True), 'hand.L', mirror=True)
m.add(strap(P + N * .014, N, .022, .010, CHALK, closed=True), 'hand.L', mirror=True)

# ================================================================ head


def hp(x, y, z):
    return HC + V(x, y, z)


neck = tube([(0, .02, 1.70), (0, -.06, 1.86), (0, -.17, 2.02)], [(.25, .22), (.225, .20), (.20, .19)], sides=32, res=5).paint(FUR)
m.add(tidy(neck), bones=['chest', 'neck', 'head'], power=4)
brow = [hp(-.205, -.10, .045), hp(-.12, -.215, .080), hp(0, -.245, .066), hp(.12, -.215, .080), hp(.205, -.10, .045)]
skull = fuse([ball((.225, .24, .22), 40, 26).move(*hp(0, .02, .02)), tube(brow, [.052, .066, .060, .066, .052], sides=20, res=6),
              ball((.165, .150, .100), 36, 22).move(*hp(0, -.215, -.130)), ball((.152, .145, .080), 32, 18).move(*hp(0, -.205, -.190)),
              ball((.095, .10, .085), 24, 16).move(*hp(.12, -.150, -.050)), ball((.095, .10, .085), 24, 16).move(*hp(-.12, -.150, -.050)),
              tube([hp(0, -.22, .03), hp(0, -.275, -.01), hp(0, -.325, -.045)], [(.034, .03), (.040, .034), (.050, .034)], sides=20, res=5),
              ball((.062, .060, .042), 24, 14).move(*hp(.055, -.318, -.052)), ball((.062, .060, .042), 24, 14).move(*hp(-.055, -.318, -.052)),
              ball((.040, .045, .030), 20, 12).move(*hp(0, -.345, -.062))],
             voxel=.0155, smooth=3, tris=9000)
skull.paint(FUR)


def face_line(v):
    """Positive on the bare face: a clean heart shape round brows, cheeks and muzzle."""
    x, y, z = np.abs(v[:, 0]), v[:, 1] - HC[1], v[:, 2] - HC[2]
    return -.118 - y - .10 * np.maximum(x - .13, 0) - .9 * np.maximum(z - .085, 0)


crisp(skull, face_line, SKIN, .012)
bare = face_line(skull.v) > -.001
skull.tint(SKIN2, lambda v, n: bare * smoothstep(-(v[:, 1] - HC[1]), .20, .30) * smoothstep(v[:, 2] - HC[2], -.085, -.115))
skull.tint(SKIN3, lambda v, n: bare * smoothstep(v[:, 2] - HC[2], .035, .075))
m.add(tidy(skull), 'head')
F = Cast(skull)
S = F.plane(HC, (1, 0, 0), (0, 0, 1), (0, 1, 0))
for q in (1, -1):
    E = F.plane(HC + V(q * .098, 0, .010), (q, 0, 0), (0, 0, 1), (-q * .20, 1, .0))
    raw = V((-.060, -.032), (-.016, -.050), (.038, -.042), (.066, -.006), (.068, .036), (.022, .036), (-.032, .022), (-.066, -.004))
    lin = rounded(raw, 4)
    eye = grow(lin, -.010)
    m.add(patch(lin, E, .003, .014, .002, col=INK, mat='skin'), 'head')
    m.add(patch(eye, E, .007, .014, .002, col='#ffffff', mat='bone', dome=.005), 'head')
    ic = (-.002, -.006)
    m.add(patch(clip_to(circle(.031, ic, 26), grow(raw, -.0115)), E, .011, .014, .001, col='#8a4200', mat='bone', dome=.003), 'head')
    m.add(patch(clip_to(circle(.0255, ic, 24), grow(raw, -.013)), E, .0125, .014, .001, col='#ffb520', mat='glow:#ffb520', dome=.003), 'head')
    m.add(patch(clip_to(circle(.0118, ic, 16), grow(raw, -.014)), E, .016, .014, .001, col=INK, mat='bone', dome=.002), 'head')
    m.add(patch(circle(.0085, (ic[0] - q * .012, ic[1] + .010), 12), E, .020, .014, .001, col='#ffffff', mat='glow:#ffffff'), 'head')
    P = E([(-.076, .008), (-.030, .037), (.028, .056), (.082, .058)], .006)
    m.add(lock(P, .044, .026, FUR, FUR, n=(0, -1, .5), prof=(.6, 1, .9, .45), sides=10), 'head')
    p, n = F.hit(hp(q * .050, 0, -.064), (0, 1, 0))
    m.add(tidy(ball((.029, .012, .019), 16, 10).rot(0, q * 24, 0).move(*(p + n * .001)).paint(INK).use('skin')), 'head')
# The mouth: a stubborn underbite. Lips, one clean row of teeth, two fangs from below, one of them gold.
G = F.plane(HC, (1, 0, 0), (0, 0, 1), (0, 1, .0))
up = spline([(-.142, -.160), (-.085, -.134), (0, -.130), (.085, -.134), (.142, -.160)], 6)
lo = spline([(.120, -.180), (.070, -.184), (0, -.186), (-.070, -.184), (-.120, -.180)], 6)
m.add(patch(np.vstack([up, lo]), G, .003, .018, .002, col='#3a0c18', mat='skin'), 'head')
up2 = spline([(-.108, -.158), (-.070, -.150), (0, -.147), (.070, -.150), (.108, -.158)], 6)
lo2 = spline([(.100, -.176), (.060, -.179), (0, -.180), (-.060, -.179), (-.100, -.176)], 6)
m.add(patch(np.vstack([up2, lo2]), G, .010, .018, .002, col='#ffffff', mat='bone'), 'head')
for x, c, mt in ((-.082, GOLD, 'metal'), (.082, '#ffffff', 'bone')):
    p, n = F.hit(hp(x, 0, -.182), (0, 1, 0))
    m.add(tidy(tube([p - n * .006, p + n * .014 + V(0, 0, .028), p + n * .010 + V(0, 0, .072)], [.021, .017, 0], sides=12, res=4).paint(c).use(mt)), 'head')
P = G([(-.120, -.190), (-.060, -.199), (0, -.201), (.060, -.199), (.120, -.190)], .004)
m.add(bead(P, [.008, .017, .018, .017, .008], SKIN2, res=4, sides=10, mat='skin'), 'head')

# Silver: beard, sideburns and a mane that spills from the helmet over the collar.
CK = (FUR, SILVER2, SILVER)
for q in (1, -1):
    for (x, y, z), d, L, w in (((.185, -.09, -.02), (.42, -.05, -1), .27, .125), ((.165, -.15, -.10), (.30, -.18, -1), .23, .115), ((.115, -.20, -.185), (.18, -.22, -1), .17, .105)):
        m.add(lock(curve(hp(q * x, y, z), (q * d[0], d[1], d[2]), (q * .8, -.8, 0), L, .10), w, .060, CK[0], CK[1], mid=CK[2], n=(q * .9, -.8, 0), sides=10, res=4), bones=['head', 'side' + ('.L' if q > 0 else '.R')], power=3)
m.add(lock([hp(0, -.27, -.200), hp(0, -.325, -.235), hp(0, -.34, -.29), hp(0, -.325, -.36)], .150, .070, CK[2], CK[1], n=(0, -1, .1), sides=10, res=5), bones=['head', 'jaw'], power=3)
for a, L, w, z in ((0, .52, .25, .0), (27, .50, .24, -.01), (-27, .50, .24, -.01), (54, .44, .22, -.01), (-54, .44, .22, -.01), (79, .34, .18, .0), (-79, .34, .18, .0)):
    d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0)
    b = 'mane' if abs(a) < 20 else 'mane.L' if a > 0 else 'mane.R'
    P = [hp(0, .02, z) + d * r + V(0, 0, dz) for r, dz in ((.17, .02), (.27, -.035), (.355, -.045 - L * .20), (.43, -.045 - L * .40), (.51, -.045 - L * .62))]
    m.add(lock(P, w, .085, SILVER, SILVER2, n=d + V(0, 0, .3), sides=12, res=4), bones=['head', b], power=3)

# ---------------------------------------------------------------- helmet: one ear guard, on the side that faces the pitcher
HX, HR = hp(0, .035, .055), V(.272, .292, .262)
TILT = math.radians(-19)
RIM = [(-180, 114), (-140, 110), (-105, 92), (-75, 85), (-45, 80), (0, 78), (45, 82), (62, 96), (76, 136), (92, 143), (108, 136), (124, 112), (150, 112), (180, 114)]


def dome(th, ph, up=0.0):
    th, ph = np.radians(th), np.radians(ph)
    over = np.maximum(ph - np.pi / 2, 0)
    s = np.where(over > 0, 1 + .02 * over, np.sin(ph))
    c = np.where(over > 0, -over, np.cos(ph))
    n = np.stack([s * np.sin(th) / HR[0], -s * np.cos(th) / HR[1], np.where(over > 0, 0, c) / HR[2]], -1)
    n /= np.linalg.norm(n, axis=-1)[..., None]
    p = np.stack([s * np.sin(th) * HR[0], -s * np.cos(th) * HR[1], c * HR[2]], -1) + n * np.asarray(up)[..., None]
    ct, st = math.cos(TILT), math.sin(TILT)
    r = np.array([[1, 0, 0], [0, ct, -st], [0, st, ct]])
    return p @ r.T + HX, n @ r.T


RIM = [(-a, b) for a, b in RIM[::-1]]         # he bats left-handed: the guard is on his right


def rim(th):
    t = spline(np.array(RIM, float), 6)
    return np.interp(th, t[:, 0], t[:, 1])


N1, N2 = 60, 15
th_ = np.linspace(-180, 180, N1, endpoint=False)
rings = [dome(V(0.), V(0.), 0.)[0]]
rings += [dome(th_, rim(th_) * t, 0.)[0] for t in np.linspace(0, 1, N2 + 1)[1:]]
rings += [dome(th_, rim(th_) * t, -.022)[0] for t in (1.0, .9, .75)]
hel = _stitch(rings, False, 60).paint(ORANGE)
hel.grad(ORANGE, ORANGE2, 'z', HC[2] + .05, HC[2] + .32)
m.add(hel.use('gem').surface('smooth'), 'head')
HE = Cast(hel)
P, N = dome(th_, rim(th_), .0)
m.add(strap(P, N, .030, .010, TRIM, closed=True), 'head')
for x, w, c, h in ((0, .110, CHALK, .006), (0, .054, TRIM, .011)):       # racing stripe over the crown
    s = np.linspace(-72, 108, 26)
    P, N = dome(np.where(s < 0, 0, 180.), np.abs(s))
    m.add(strap(P, N, w, h, c), 'head')
P, N = dome(V(0.), V(0.))
m.add(tidy(ball((.030, .030, .018), 16, 8).aim(P[0] + N[0] * .016, N[0]).paint(GOLD).use('metal')), 'head')
for q in (1, -1):                              # three vents a side
    for t, a, b in ((46, 38, 62), (64, 34, 62), (82, 38, 62)):
        P, N = dome(np.full(6, float(q * t)), np.linspace(a, b, 6))
        m.add(strap(P, N, .028, .005, TRIM, taper=V(.5, .9, 1, 1, .9, .5)), 'head')
# Brim: a short upturned bill.
t = np.linspace(-58, 58, 23)
a, na = dome(t, rim(t) - 2, .004)
ln = .115 * np.cos(np.radians(t / 58 * 90)) ** .55 + .004
dr = np.stack([np.sin(np.radians(t * .55)), -np.cos(np.radians(t * .55)), np.full(len(t), .10)], 1)
curves = [a + dr * (ln * k)[:, None] + V(0, 0, .022) * (4 * k * (1 - k)) for k in (0, .33, .66, 1)]
m.add(tidy(loft(curves, res=1, cross=3, thick=.022).paint(ORANGE3).use('gem')), 'head')
m.add(bead(curves[-1], .0155, TRIM, res=1, sides=10), 'head')
# The ear guard carries the badge.
eg = lambda uv, h=0.0: dome(-92 + np.atleast_2d(uv)[:, 0] / .285 * 57.3, 112 - np.atleast_2d(uv)[:, 1] / HR[2] * 57.3, np.broadcast_to(h, len(np.atleast_2d(uv))))[0]
for g in mark(eg, (0, -.01), .058, deg=0):
    m.add(g, 'head')
# The free ear.
ear = [tidy(ball((.030, .062, .072), 20, 12).move(*hp(.232, .0, -.055)).paint(SKIN).use('skin')), tidy(ball((.020, .036, .044), 16, 10).move(*hp(.254, -.008, -.055)).paint(SKIN3).use('skin'))]
for g in ear:
    m.add(g, 'head')

# Bubble gum: blown while he waits.
m.add(tidy(ball(.15, 28, 18).move(*GUM0).paint(GUM).use('gem')), 'gum')
m.add(tidy(ball((.036, .012, .024), 14, 8).aim(GUM0 + unit((.45, -.55, .70)) * .147, unit((-.4, .2, .5)), unit((.45, -.55, .70))).paint('#ffffff').use('glow:#ffffff')), 'gum')

# ================================================================ bat: half a tree, sawn clean, bark on the barrel

BO = APART['bat']
bt = lambda *p: tuple(BO + V(*p))


def lathe_at(prof, sides, res, fn=None):
    p = spline(np.array(prof, float), res)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings = []
    for r, z in p:
        k = fn(a, z) if fn else 1
        rings.append(np.stack([np.cos(a) * r * k, np.sin(a) * r * k, np.full(sides, z)], 1) + BO)
    return _stitch(rings, True, 60)


g = lathe_at([(.045, .06), (.043, .30), (.046, .55), (.060, .72), (.095, .92)], 28, 6)
m.add(tidy(g.grad(WOOD, WOOD2, 'z', .55, .92).use('bone')), 'bat')
ridge = lambda a, z: 1 + .055 * np.abs(np.cos(a * 5)) ** .8 * float(smoothstep(z, .92, 1.10)) * (1 if z < 1.69 else .3)
g = lathe_at([(.090, .90), (.112, .95), (.150, 1.10), (.176, 1.30), (.186, 1.50), (.184, 1.66), (.176, 1.70)], 50, 4, ridge)
ang = np.arctan2(g.v[:, 1] - BO[1], g.v[:, 0] - BO[0])
g.col[:, :3] = mix(WOOD3, WOOD, np.abs(np.cos(ang * 5)) ** .7)
m.add(tidy(g.use('bone')), 'bat')
g = lathe_at([(.166, 1.695), (.160, 1.715), (.10, 1.720), (.0001, 1.721)], 44, 1)
m.add(tidy(g.paint(WOOD2).use('bone')), 'bat')
for r in (.135, .100, .066, .032):             # year rings on the sawn end
    m.add(tidy(ring(r, .006, 40, 6).scale(1, 1, .7).move(*bt(0, 0, 1.722)).paint(WOOD).use('bone')), 'bat')
for z, r, w in ((.93, .104, .052), (1.62, .194, .050)):
    P = np.array([(math.cos(a) * r, math.sin(a) * r, z) for a in np.linspace(0, 2 * np.pi, 44, endpoint=False)]) + BO
    N = [(p - BO) * (1, 1, 0) for p in P]
    m.add(strap(P, N, w, .014, GOLD, 'metal', closed=True), 'bat')
m.add(tidy(lathe_at([(.0001, -.012), (.050, -.008), (.076, .020), (.074, .050), (.048, .072)], 28, 4).paint(GOLD).use('metal')), 'bat')
a = np.linspace(0, 2 * np.pi * 9, 170)         # the wrapped grip
P = np.stack([np.cos(a) * .047, np.sin(a) * .047, np.linspace(.085, .60, 170)], 1) + BO
m.add(strap(P, (P - BO) * (1, 1, 0), .062, .010, TRIM), 'bat')
for z in (.085, .605):
    P = np.array([(math.cos(a) * .052, math.sin(a) * .052, z) for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)]) + BO
    m.add(strap(P, (P - BO) * (1, 1, 0), .026, .010, GOLD, 'metal', closed=True), 'bat')
trunk = Cast(g := lathe_at([(.150, 1.10), (.182, 1.30), (.194, 1.50), (.192, 1.60)], 48, 5))
for d in (V(1, 0, 0), V(-1, 0, 0)):            # a smooth window in the bark, branded with the leaf
    s = V(-d[1], d[0], 0)
    tS = trunk.plane(BO + V(0, 0, 1.31), s, (0, 0, 1), -d)
    o = rounded([(-.085, -.17), (0, -.205), (.085, -.17), (.100, 0), (.085, .17), (0, .205), (-.085, .17), (-.100, 0)], 3)
    m.add(patch(grow(o, .013), tS, .006, .04, .003, col=GOLD, mat='metal'), 'bat')
    m.add(patch(o, tS, .012, .04, .003, col=WOOD2, mat='bone'), 'bat')
    m.add(patch(turn2(oak(), 0, .27), tS, .017, .03, .003, col=ORANGE3, mat='bone'), 'bat')
# It is still alive: one twig, two leaves.
m.add(tidy(tube([bt(0, .165, 1.40), bt(0, .215, 1.44), bt(0, .245, 1.51)], [.024, .019, .014], sides=12, res=5).paint(WOOD).use('bone')), 'bat')
m.bones['sprig'] = (BO + V(0, .235, 1.49), BO + V(0, .30, 1.66), 'bat')
for d, L in (((.55, .5, .8), .25), ((-.6, .55, .6), .21)):
    g = plate(turn2(oak(), 0, 1.0), thick=.05, bulge=.05, rings=2).scale(L, L * .55, L).move(0, 0, L * .55)
    g.grad(LEAF, '#8fe04f', 'z')
    m.add(tidy(g.aim(bt(0, .243, 1.50), d, (0, 1, .5)).use('cloth')), 'sprig')

# ================================================================ ball

m.add(tidy(ball(BR, 28, 16).move(*BALL0).paint('#fffaf0').use('bone')), 'ball')
a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
P = np.stack([np.cos(a) + .44 * np.cos(3 * a), np.sin(a) - .44 * np.sin(3 * a), 1.327 * np.sin(2 * a)], 1)
P = P / np.linalg.norm(P, axis=1)[:, None]
m.add(strap(P * BR * 1.0 + BALL0, P, .017, .0045, ORANGE, closed=True), 'ball')
for i in range(0, 72, 4):
    t = unit(P[(i + 1) % 72] - P[i - 1])
    s = np.cross(t, P[i])
    k = np.array([unit(P[i] + s * x * .20 + t * abs(x) * .12) for x in (-1, -.5, 0, .5, 1)])
    m.add(strap(k * BR * 1.004 + BALL0, k, .010, .004, ORANGE), 'ball')

# ================================================================ the mitt, modelled at half its size

MS = .5
LOBES = [(-54, 15.5), (-23.5, 16), (7.5, 16), (37, 14.5)]      # the four fingers: bearing from the top, half width
u = np.radians(np.linspace(0, 360, 120, endpoint=False))


def edge(th):
    """Outline of the mitt: four finger ends above, a thumb on its right, a narrow heel below."""
    d = (np.degrees(th) + 180) % 360 - 180
    r = .47 + .075 * np.cos(np.radians(d)) - .030 * np.exp(-((np.abs(d) - 180) / 40) ** 2)
    lob = np.full_like(d, 0.0)
    for c, w in LOBES + [(85, 21)]:
        lob = np.maximum(lob, np.sqrt(np.maximum(1 - (np.abs((d - c) / w) * 1.0) ** 2.6, 0)))
    zone = smoothstep(d, -82, -62) * smoothstep(d, 124, 100)
    return r + zone * (.125 * lob - .045), lob * zone + (1 - zone)


R, LB = edge(u)
prof = spline(np.array([(0, .085), (.28, .070), (.52, .020), (.68, -.055), (.82, -.125), (.93, -.150), (1.01, -.105), (1.02, -.010), (.93, .070), (.70, .135), (.38, .172), (0, .185)]), 3)
rings, cols = [], []
for i, (q, y) in enumerate(prof):
    bk = i > len(prof) * .58
    if q < 1e-3:
        rings.append(V((0, y, 0)))
        cols.append(mix(LEATHER3 if not bk else LEATHER, LEATHER, V(.0)))
        continue
    gap = np.clip((1 - LB) * 1.3, 0, 1) * float(smoothstep(q, .60, .85))      # between two fingers the leather dips
    yy = y * (1 - .75 * gap)
    rings.append(np.stack([np.sin(u) * R * q, yy, np.cos(u) * R * q], 1))
    c = mix(LEATHER3, LEATHER2, float(smoothstep(q, .30, .92))) if not bk else mix(LEATHER, LEATHER3, float(smoothstep(q, 1.0, .5)) * .35)
    cols.append(np.tile(c, (len(u), 1)) * (1 - .55 * gap[:, None]) + rgb(LEATHER3) * .55 * gap[:, None])
g = _stitch(rings, False, 180)
g.col[:, :3] = np.vstack(cols)
MG = lambda g: (g.scale(MS, MS, MS), g.move(*MITT0))[1]
mitt = g.copy()
m.add(MG(g.use('skin').surface('smooth')), 'mitt')
MT = Cast(mitt)
mS = MT.plane((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))
bS = MT.plane((0, 0, 0), (-1, 0, 0), (0, 0, 1), (0, -1, 0))
for g in mark(bS, (0, -.05), .15, h=.004, deg=0):
    m.add(MG(g), 'mitt')
for c in (124, 152, 180, 208, 236, 264):       # laces along the heel
    a = math.radians(c)
    r = float(edge(V(a))[0][0])
    d = V(math.sin(a), 0, math.cos(a))
    P = [d * r * q + V(0, y, 0) for q, y in ((.76, -.105), (.86, -.158), (.96, -.156), (1.045, -.085), (1.045, .000), (.95, .075))]
    N = [d * x + V(0, y, 0) for x, y in ((-.5, -1), (-.1, -1), (.6, -.9), (1, -.1), (1, .5), (.6, 1))]
    m.add(MG(strap(spline(P, 3), spline(N, 3), .040, .011, CHALK)), 'mitt')
P = [mS((x, z), .006)[0] for x, z in zip(np.linspace(-.40, .335, 14), .30 + .035 * np.cos(np.linspace(-1.6, 1.6, 14)))]    # one lace ties the fingers
m.add(MG(strap(P, [(0, -1, .1)] * 14, .036, .011, CHALK)), 'mitt')
# Web between thumb and first finger: a panel with a gold lattice.
wb = V((.255, .47), (.40, .52), (.52, .36), (.53, .20), (.40, .16), (.27, .28))
wS = lambda uv, h=0.0: np.stack([np.atleast_2d(uv)[:, 0], -.085 - np.broadcast_to(h, len(np.atleast_2d(uv))), np.atleast_2d(uv)[:, 1]], 1)
m.add(MG(patch(rounded(wb, 3), wS, .02, .06, .006, col=LEATHER, mat='skin')), 'mitt')
for p, q in (((.30, .46), (.52, .22)), ((.27, .37), (.45, .18)), ((.29, .28), (.45, .45)), ((.38, .20), (.52, .35))):
    p, q = V(*p), V(*q)
    m.add(MG(strap(wS([p + (q - p) * t for t in (0, .33, .67, 1)], .026), [(0, -1, 0)] * 4, .030, .012, GOLD)), 'mitt')

# ================================================================ posing: joints from goals

HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
TAIL = {b: Vector(t) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}
FLIP = {'.L': V(1, 1, 1), '.R': V(-1, 1, 1)}
GEAR = ('bat', 'ball', 'mitt', 'gum')
SPRING = {'side': (.42, .58, .86), 'mane': (.36, .60, .84), 'jaw': (.42, .58, .88), 'spri': (.30, .68, .62)}
SPR = [b for b in m.bones if b[:4] in SPRING]


class Body:
    """World turn R and place X of every bone, with its turn against its parent q, its shift l and its size sc."""

    def __init__(s):
        s.R, s.X, s.q, s.l, s.sc = {None: Quaternion()}, {None: Vector((0, 0, 0))}, {}, {}, {}
        s.over = 0.0

    def set(s, b, R, loc=(0, 0, 0)):
        p = PAR[b]
        s.R[b], s.q[b], s.l[b] = R, s.R[p].inverted() @ R, Vector(loc)
        s.X[b] = s.X[p] + s.R[p] @ (HEAD[b] - (HEAD[p] if p else Vector((0, 0, 0))) + s.l[b])

    def turn(s, b, q, loc=(0, 0, 0)):
        s.set(b, s.R[PAR[b]] @ q, loc)

    def place(s, b, x, R, size=1.0):
        s.set(b, R, Vector(np.asarray(x, float)) - HEAD[b])
        s.sc[b] = max(size, HIDDEN)

    def at(s, b, p):
        """Where a point of the model goes when it rides on bone b."""
        return np.array(s.X[b] + s.R[b] @ (Vector(p) - HEAD[b]))

    def two(s, a, b, c, T, pole, rest):
        P, T = np.array(s.X[PAR[a]] + s.R[PAR[a]] @ (HEAD[a] - HEAD[PAR[a]])), np.asarray(T, float)
        la, lb = (HEAD[b] - HEAD[a]).length, (HEAD[c] - HEAD[b]).length
        d = T - P
        D = np.linalg.norm(d)
        if D - (la + lb) > s.over:
            s.over, s.who = D - (la + lb), a
        u = d / D
        D = min(max(D, abs(la - lb) + .02), (la + lb) * .998)
        pole = unit(pole - u * (np.asarray(pole) @ u))
        x = (la * la + D * D - lb * lb) / (2 * D)
        K = P + u * x + pole * math.sqrt(max(la * la - x * x, 0))
        E = P + u * D
        ax = np.cross(u, pole)                 # the hinge is the same for both bones, so the joint bends like a joint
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


# The ready pose of a left-handed batter: the bat over his left shoulder, a ball in his right hand.
AZ, EL = 66, 52
BASE = dict(
    hp=(.0, .06, .86), hr=(6, 0, -4),           # hips: place, turn
    cr=(19, 0, -4), er=(-25, 0, 6),              # chest and head turns, in the world
    fl=(.42, .10, .15, 28, 0, 0),             # feet: ankle place, then yaw, pitch, roll
    fr=(-.42, -.10, .15, -24, 0, 0),
    kl=(.45, -1, 0), kr=(-.5, -1, 0),          # where the knees point
    al=(.66, -.40, 1.0), ar=(-.66, -.58, 1.16),        # wrists of the free hands, riding on the chest
    pl=(1, .6, -.5), pr=(-1, .5, -.6),         # where the elbows point
    dl=(-.2, -1, 0), nl=(1, 0, .3),       # free hands: where the fingers point, where the back of the hand looks
    dr=(.25, -1, .15), nr=(-.1, .2, -1),
    cl=(50, 60), cu=(24, 26),                  # finger curl, left and right
    gl=(1,), gr=(0,),                          # hold of the bat, left and right
    sl=(.36,), sr=(.17,),                      # where along the bat
    bc=(.52, -.50, 1.46), bx=(0, 0, 0), bw=(0,), bd=(AZ, EL, 0),     # bat: grip riding on the chest, or in the world; azimuth, elevation, roll
    mp=(.10, -.75, 1.25), mr=(0, 0, 0), mw=(0,), ms=(0,),            # mitt
    gum=(0,))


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


def batq(bd):
    az, el, ro = (math.radians(float(x)) for x in bd)
    return Quaternion((0, 0, 1), az) @ Quaternion((0, 1, 0), math.pi / 2 - el) @ Quaternion((0, 0, 1), ro)


def solve(c, f):
    B = Body()
    B.set('root', Quaternion())
    B.set('hips', quat(c['hr']), np.asarray(c['hp']) - np.array(HEAD['hips']))
    B.set('waist', B.R['hips'].slerp(quat(c['cr']), .5))
    B.set('chest', quat(c['cr']))
    hd = quat(c['er'])
    B.set('neck', B.R['chest'].slerp(hd, .45))
    B.set('head', hd)
    for q in ('.L', '.R'):
        k = q[1].lower()
        x = c['f' + k]
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, x[:3], c['k' + k], V(0, -1, 0))
        B.set('foot' + q, quat((x[4], x[5], x[3])))
    Rb = batq(c['bd'])
    bd = np.array(Rb @ Vector((0, 0, 1)))
    w = float(c['bw'][0])
    grip = B.at('chest', c['bc']) * (1 - w) + c['bx'] * w          # the bat passes through here, .36 from the knob
    onbat = lambda s: grip + bd * (s - .36)
    B.place('bat', onbat(.30), Rb)
    Rm = B.R['chest'].slerp(Quaternion(), .8) @ quat(c['mr'])
    mp_ = B.at('chest', c['mp'])
    ms = float(c['ms'][0])
    B.place('mitt', mp_ if ms > .02 else B.at('chest', (0, 0, 1.5)), Rm, ms / MS)     # hidden inside the chest
    for q in ('.L', '.R'):
        k = q[1].lower()
        g = 1 if q == '.L' else -1
        ad, an, gr = AD * FLIP[q], AN * FLIP[q], GRIP * FLIP[q]
        h0 = np.array(HEAD['hand' + q])
        Rc = B.R['chest']
        sh = np.array(B.X['chest'] + Rc @ (HEAD['arm1' + q] - HEAD['chest']))
        T1 = B.at('chest', c['a' + k])
        R1 = Mq(frame3(np.array(Rc @ Vector(c['d' + k])), np.array(Rc @ Vector(c['n' + k]))) @ frame3(ad, an).T)
        if q == '.R' and c['mw'][0] > 0:
            R2 = Mq(frame3(np.array(Rm @ Vector((.0, .25, 1))), np.array(Rm @ Vector((0, 1, 0)))) @ frame3(ad, an).T)
            T2 = mp_ + np.array(Rm @ Vector((-.02, .17, -.22))) * float(c['ms'][0])
            u = float(np.clip(c['mw'][0], 0, 1))
            T1, R1 = T1 * (1 - u) + T2 * u, R1.slerp(R2, u)
        u = float(np.clip(c['g' + k][0], 0, 1))
        if u > 0:
            Pg = onbat(float(c['s' + k][0]))
            arm_ = Pg - sh
            for _ in range(4):
                R2 = Mq(frame3(bd, arm_) @ frame3((0, -1, 0), ad).T)
                T2 = Pg - np.array(R2 @ Vector(gr - h0))
                el = T2 - sh
                pole = np.array(Rc @ Vector(c['p' + k]))
                ue = unit(el)
                pole = unit(pole - ue * (pole @ ue))
                D = min(np.linalg.norm(el), (UA + FA) * .998)
                x = (UA * UA + D * D - FA * FA) / (2 * D)
                elbow = sh + ue * x + pole * math.sqrt(max(UA * UA - x * x, 0))
                arm_ = T2 - elbow
            T1, R1 = T1 * (1 - u) + T2 * u, R1.slerp(R2, u)
        pole = np.array(Rc @ Vector(c['p' + k]))
        B.set('clav' + q, Rc)
        d = unit(np.array(Rc.inverted() @ Vector(T1 - sh)))
        B.turn('clav' + q, Quaternion().slerp(Vector(ad).rotation_difference(Vector(d)), .20))
        B.two('arm1' + q, 'arm2' + q, 'hand' + q, T1, pole, V(0, 1, 0))
        B.set('hand' + q, R1)
        a, b = c['cl' if g > 0 else 'cu']
        a, b, t = a * (1 - u) + 72 * u, b * (1 - u) + 92 * u, 22 * u
        B.turn('fing' + q, Quaternion((0, 1, 0), math.radians(a * g)))
        B.turn('tip' + q, Quaternion((0, 1, 0), math.radians(b * g)))
        B.turn('thumb' + q, Quaternion(Vector(ad), math.radians(-t * 1.6 * g)) @ Quaternion(Vector(an), math.radians(t * g)))
    for n in SPR:
        if PAR[n] in B.R:
            B.turn(n, Quaternion())
    B.place('ball', B.at('hand.R', ap(W + .150, 0, -.165) * (-1, 1, 1)), Quaternion())
    gu = float(c['gum'][0])
    B.place('gum', B.at('head', HC + V(0, -.392 - .140 * gu if gu > .02 else -.1, -.165)), B.R['head'], gu)
    return B


def aim(B, b, x):
    p = PAR[b]
    base = B.R[p] @ B.q0[b]
    B.set(b, (base @ (TAIL[b] - HEAD[b])).rotation_difference(x) @ base, B.l[b])


def simulate(bodies, L, loop):
    """Mane, beard, leaves and the spare glove follow on springs. A bone's own pose is where its spring pulls to."""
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
            st[b] = (h + d * ln, v)
            aim(B, b, (d * e + u_ * (1 - e)).normalized() if not loop and e < 1 else d)
    if loop:
        bodies[L] = bodies[0]
    return bodies


_e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
ST, FN = None, {}


def make(name, L, keys, extra=None, gear=None, loop=False, fx=None, **ev):
    """Solve every frame, let `gear` place the loose things, run the springs, write the clip."""
    global ST
    fn = FN[name] = controls(keys, L, extra)
    bodies = [solve(fn(f), f) for f in range(L + 1)]
    if gear:
        gear(bodies)
    simulate(bodies, L, loop)
    over = max((b.over, i) for i, b in enumerate(bodies))
    if over[0] > .02:
        print(f'  {name}: {bodies[over[1]].who} is {over[0]:.2f} m too short at frame {over[1]}')
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b]), scale=ST.sc.get(b, 1)) for b in ST.q if b != 'root'} | {b: dict(loc=tuple(HOME - P0)) for b in FX})
    else:                                      # hand over to the idle clip without a jump
        for f in range(L + 1):
            w = max(1 - f / 4, 1 - (L - f) / 6, 0)
            if w > 0:
                for b in SPR:
                    bodies[f].q[b] = bodies[f].q[b].slerp(ST.q[b], float(smoothstep(w)))
    keep = range(0, L + 1, 2 if loop else 1)
    out = {f: {b: dict(rot=_e(bodies[f].q[b] @ ST.q[b].inverted()), loc=tuple(bodies[f].l[b] - ST.l[b]), scale=bodies[f].sc.get(b, 1)) for b in ST.q if b != 'root'} for f in keep}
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
arch = lambda p, q, t, h: np.asarray(p, float) * (1 - t) + np.asarray(q, float) * t + V(0, 0, 4 * h * t * (1 - t))
SWEET = 1.38                                   # the middle of the barrel, measured from the knob
sweet = lambda B: B.at('bat', BO + V(0, 0, SWEET))

# ================================================================ idle: breathes, tosses the ball, blows a bubble

IDLE, UP, DOWN = 90, 26, 46


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u_ = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['hp'] = c['hp'] + V(.018 * s, 0, -.014 * u_)
    c['hr'] = c['hr'] + V(0, 1.2 * s, 2 * s)
    c['cr'] = c['cr'] + V(-2.6 * u_, -1.0 * s, 2.5 * s)
    c['er'] = c['er'] + V(1.5 * u_, 1.5 * s, 4 * math.sin(w + .6))
    c['bc'] = c['bc'] + V(0, 0, .012 * u_)
    c['bd'] = c['bd'] + V(2 * s, 2.5 * u_, 0)
    dip = math.exp(-((f - UP + 5) / 4.5) ** 2) + .7 * math.exp(-((f - DOWN - 2) / 3.2) ** 2)
    c['ar'] = c['ar'] + V(0, 0, -.075 * dip + .06 * math.exp(-((f - UP - 1) / 3.5) ** 2) + .010 * u_)
    # A slow bubble in the second half; it ends with a pop.
    c['gum'] = V(float(np.interp(f, (0, 52, 56, 74, 80, 81, 90), (0, 0, .18, .80, 1.0, 0, 0))))
    return c


def toss(B):
    p, q = np.array(B[UP].X['ball']), np.array(B[DOWN].X['ball'])
    for f in range(len(B)):
        r = quat((0, 0, 0))
        if UP <= f <= DOWN:
            t = (f - UP) / (DOWN - UP)
            B[f].place('ball', arch(p, q, t, .46), quat((-360 * t, 0, 0)) @ quat((0, 0, 0)))


make('idle', IDLE, {}, breathe, toss, loop=True)

# ================================================================ effects

HOT, WARM, COOL = '#fff7c2', '#ffc62e', '#17b45d'
pol = lambda r, a, y=0.: V(r * math.cos(a), y, r * math.sin(a))
flo = lambda r, a, z=0.: V(r * math.cos(a), r * math.sin(a), z)
fxadd = lambda g, b: m.add(g, b, fx=True)


def tongue(path, w, a=(.95, .95, .0), cols=(HOT, WARM, COOL), sides=6, res=3, prof=(0, .8, 1, .62, 0), flat=1.0):
    """One see-through tongue of light along a path, with colour and fade running from root to tip."""
    path = np.asarray(path, float)
    pr = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(prof)), prof) * w
    g = tube(path, [(q, q * flat) for q in pr], sides=sides, res=res, cap='none', sharp=180)
    c = spline(path, 8)
    s = np.array([np.argmin(np.linalg.norm(c - p, axis=1)) for p in g.v]) / (len(c) - 1)
    g.col[:, :3] = np.where((s < .5)[:, None], mix(cols[0], cols[1], smoothstep(s, .05, .5)), mix(cols[1], cols[2], smoothstep(s, .5, .95)))
    g.col[:, 3] = np.interp(s, (0, .5, 1), a)
    g.v += P0
    return g.use('fx', 180)


def sheet(v, f, col, al):
    """Unlit geometry round P0: one colour and alpha for all points, or one for each."""
    v = np.asarray(v, float)
    c = np.ones((len(v), 4))
    c[:, :3] = [rgb(q)[:3] for q in col] if isinstance(col, (list, tuple)) else rgb(col)
    c[:, 3] = al
    return Geo(v + P0, f, c, 'fx', 180)


def halo(rs, cols, als, seg=48, z=0.0, axis='z'):
    """Flat ring made of bands: radius, colour and alpha at each edge."""
    n = len(rs)
    v = [flo(r, t, z) if axis == 'z' else pol(r, t, z) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False) for r in rs]
    f = [(i * n + j, (i + 1) % seg * n + j, (i + 1) % seg * n + j + 1, i * n + j + 1) for i in range(seg) for j in range(n - 1)]
    return sheet(v, f, list(cols) * seg, list(als) * seg)


def flatshape(o, col, al, z=0.0, fn=None):
    """A filled star-shaped outline on the floor plane."""
    o = np.asarray(o, float)
    c = o.mean(0)
    v = [V(x, y, z) for x, y in o] + [V(*c, z)]
    n = len(o)
    v = [fn(p) for p in v] if fn else v
    return sheet(v, [(i, (i + 1) % n, n) for i in range(n)], col, al)


def sparkle(R, r=.13, at=(0, 0, 0), cols=(HOT, HOT, WARM), a=(1, 1, .9), sides=6):
    """A star with six long points: it reads as a star from every side."""
    out = []
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        d = V(*d)
        out.append(tongue([V(*at) + d * R * t for t in (0, .12, .35, 1)], r * R, a, cols, sides, 3, prof=(1, .72, .30, 0)))
    return join(out)


def leaf_fx(at, d, up, L, col=COOL, tip='#b8f06a'):
    """One oak leaf of light."""
    d, up = unit(d), np.asarray(up, float)
    s = unit(np.cross(d, up))
    n = np.cross(s, d)
    o = oak(L)
    k = len(o)
    v = [V(*at) + s * x + d * y + n * (abs(x) * .35) for x, y in o] + [V(*at)]
    t = np.r_[smoothstep(o[:, 1], -.5 * L, .55 * L), .4]
    g = sheet(v, [(i, (i + 1) % k, k) for i in range(k)], col, .97)
    g.col[:, :3] = mix(col, tip, t)
    return g


# -- the called shot: a star on the tip of the bat, and a ring that runs out from it
fxadd(sparkle(.62), 'fx_glint')
fxadd(halo((.42, .425, .475, .48), (WARM, HOT, HOT, WARM), (0, 1, 1, 0), 40), 'fx_glint2')
# -- contact: a hard star and a flat ring
for i in range(12):
    a = 2 * math.pi * i / 12
    L = .95 if i % 3 == 0 else .55 if i % 3 == 1 else .70
    d = unit(V(math.cos(a), .25 * math.sin(i * 2.2) - .2, math.sin(a)))
    fxadd(tongue([d * t * L for t in (.05, .25, .6, 1)], .085, (1, 1, .9), (HOT, HOT, WARM), 6, 3, prof=(.6, 1, .6, 0)), 'fx_crack')
fxadd(ball(.20, 18, 12).paint('#ffffff', alpha=1).use('fx').move(*P0), 'fx_crack')
fxadd(halo((.68, .685, .80, .805), (COOL, WARM, HOT, HOT), (0, .95, 1, 0), 48, axis='y'), 'fx_crackring')
# -- the comet: a hot skin round the ball, tongues that lick back, a long tail
sh = ball(BR * 1.25, 28, 18).paint(WARM, alpha=.60).use('fx')
sh.tint(HOT, lambda v, n: smoothstep(-v[:, 1], -.10, .12))
sh.v += P0
fxadd(sh, 'fx_comet')
for i in range(9):
    a, L = 2 * math.pi * i / 9, (.75 if i % 3 == 0 else .50 if i % 3 == 1 else .62)
    fxadd(tongue([pol(.09, a, -.13), pol(.158, a + .04, -.02), pol(.165, a + .12, .10), pol(.11, a + .24, .12 + L * .45), pol(.03, a + .36, .12 + L)], .062, (.95, .95, .55), sides=8, prof=(0, .7, 1, .6, 0)), 'fx_comet')
fxadd(tongue([(0, t, 0) for t in np.linspace(0, 1, 7)], .165, (.85, .80, .0), (WARM, '#8fd13a', COOL), 18, 4, prof=(.85, 1, .82, .62, .42, .2, 0)), 'fx_tail')
fxadd(tongue([(0, t, 0) for t in np.linspace(0, .8, 7)], .085, (1, 1, .2), (HOT, HOT, WARM), 12, 4, prof=(1, 1, .82, .62, .42, .2, 0)), 'fx_tail')
# -- what it leaves in the air: a ring with leaves torn along
for b, n in (('fx_wake', 7), ('fx_wake2', 6)):
    fxadd(halo((.33, .335, .39, .395), (COOL, COOL, HOT, HOT), (0, .95, 1, 0), 44, axis='y'), b)
    for i in range(n):
        a = 2 * math.pi * (i + .3) / n
        fxadd(leaf_fx(pol(.56, a, .08), pol(1, a + 1.0, .4), pol(1, a), .30), b)
# -- the blow: a flat star that looks up at the camera, thick rays, leaves, a shock ring, a ring on the ground
o = star2(5, 1.0, .46)
fxadd(flatshape(o * 1.16, COOL, 1, .0), 'fx_star')
fxadd(flatshape(o, WARM, 1, .03), 'fx_star')
fxadd(flatshape(o * .70, HOT, 1, .06), 'fx_star')
for i in range(10):
    a, y = 2 * math.pi * i / 10, (.55 if i % 2 else -.15)
    d = unit(V(math.cos(a), math.sin(a), y + .2))
    L = 1.55 if i % 2 == 0 else 1.15
    fxadd(tongue([d * t * L for t in (.10, .35, .7, 1)], .13, (1, 1, .85), (HOT, WARM, COOL), 8, 4, prof=(.5, 1, .62, 0)), 'fx_ray')
for i in range(12):
    a = 2 * math.pi * i / 12 + .2
    z = .55 * math.sin(i * 2.4)
    d = unit(flo(1, a, z + .25))
    if i % 3 == 0:
        fxadd(sparkle(.26, .20, d * 1.15, sides=4), 'fx_petal')
    else:
        fxadd(leaf_fx(d * (1.0 + .25 * (i % 2)), d + flo(.5, a + 1.5), (0, 0, 1), .42), 'fx_petal')
fxadd(halo((.90, .905, .99, .995), (COOL, COOL, HOT, HOT), (0, .9, 1, 0), 56), 'fx_shock')
fxadd(halo((.66, .665, .80, .92, 1.0, 1.005), (COOL, COOL, COOL, WARM, HOT, HOT), (0, .55, .55, .95, 1, 0), 56), 'fx_ground')
for i in range(8):
    a = 2 * math.pi * (i + .5) / 8
    fxadd(tongue([flo(1.02, a, .02), flo(1.05, a, .14), flo(1.10, a, .34)], .07, (.95, .95, .7), (HOT, WARM, COOL), 5, 3, prof=(1, .8, 0)), 'fx_ground')

# -- the diamond, laid on the floor round P0
DR = 1.62
CO = [V(0, -DR, 0), V(DR, 0, 0), V(0, DR, 0), V(-DR, 0, 0)]
sq = lambda k: [c * k for c in CO]


def frame_(k0, k1, col, al, z):
    v = [c * k0 + V(0, 0, z) for c in CO] + [c * k1 + V(0, 0, z) for c in CO]
    return sheet(v, [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], col, al)


fxadd(sheet(sq(.93), [(0, 1, 2, 3)], COOL, .30), 'fx_dia')
fxadd(frame_(.885, 1.005, COOL, .95, .006), 'fx_dia')
fxadd(frame_(.915, .975, HOT, 1, .012), 'fx_dia')
fxadd(frame_(.50, .545, WARM, .95, .010), 'fx_dia2')
for i in range(4):                             # leaves point to the four bases
    a = math.pi / 2 * i - math.pi / 2
    fxadd(leaf_fx(flo(1.12, a, .02), flo(1, a), (0, 0, 1), .30, WARM, HOT), 'fx_dia2')
for i, c in enumerate(CO):                     # bases: thick tiles of light
    n = f'fx_base{i + 1}'
    for k, z0, z1, col in ((.27, 0, .05, WARM), (.20, .05, .075, '#ffffff')):
        q = [V(0, -k, 0), V(k, 0, 0), V(0, k, 0), V(-k, 0, 0)]
        v = [p + V(0, 0, z0) for p in q] + [p + V(0, 0, z1) for p in q]
        fxadd(sheet(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], col, 1), n)
for i in range(4):                             # a fence of light stands on the lines
    a, b = CO[i], CO[(i + 1) % 4]
    for j in range(1, 8):
        p = a + (b - a) * j / 8
        t = unit(b - a) * .052
        hgt = .40 + .22 * math.sin(math.pi * j / 8)
        v = [p - t, p + t, p + t + (0, 0, hgt * .8), p + (0, 0, hgt), p - t + (0, 0, hgt * .8)]
        fxadd(sheet(v, [(0, 1, 2, 3, 4)], [COOL, COOL, WARM, HOT, WARM], [.25, .25, .9, 1, .9]), 'fx_wall')
    for h in (.20, .34):
        v = [a * .985 + b * .0 + (b - a) * .06 + (0, 0, h), a + (b - a) * .94 + (0, 0, h), a + (b - a) * .94 + (0, 0, h + .045), a + (b - a) * .06 + (0, 0, h + .045)]
        fxadd(sheet(v, [(0, 1, 2, 3)], COOL, .75), 'fx_wall')
# -- the catch: a ring round the mitt and a star in its pocket
fxadd(halo((.555, .56, .63, .635), (COOL, WARM, HOT, HOT), (0, 1, 1, 0), 52, axis='y'), 'fx_catch')
for i in range(10):
    a = 2 * math.pi * i / 10
    L = .95 if i % 2 else .74
    fxadd(tongue([pol(.36, a, -.02), pol(.55, a, -.05), pol(L, a, -.02)], .052, (.9, 1, .9), (HOT, HOT, WARM), 6, 3, prof=(0, 1, 0)), 'fx_catch2')
fxadd(sparkle(.42, .16), 'fx_pop')
fxadd(sparkle(.34, .16), 'fx_flip')

# ================================================================ attack: calls his shot, tosses the ball up, one full swing

REL, HIT0, HIT, L_ATT = 25, 36, 43, 78
GOAL = V(0, -6.5, 1.45)
ATT = {
    5: dict(hp=(.02, .08, .79), hr=(10, 0, -10), cr=(24, 0, -14), er=(-10, 0, 0), bc=(.50, -.52, 1.36), bd=(64, 44, 0), ar=(-.68, -.50, 1.08)),
    12: dict(hp=(-.02, .06, .92), hr=(0, 0, 6), cr=(-2, 0, 10), er=(-28, 0, 2), bc=(.84, -.36, 2.02), bd=(84, 106, 0), pl=(1, .2, -.8), ar=(-.76, -.40, 1.02)),
    18: dict(hp=(-.02, .06, .925), hr=(0, 0, 6), cr=(-3, 0, 10), er=(-29, 0, 2), bc=(.84, -.36, 2.06), bd=(84, 101, 0), pl=(1, .2, -.8), ar=(-.76, -.40, 1.02),
             fl=(.42, .10, .15, 28, 0, 0), fr=(-.42, -.10, .15, -24, 0, 0)),
    22: dict(hp=(-.02, .06, .82), hr=(6, 0, 34), cr=(12, 0, 46), er=(-14, 0, 14), fr=(-.18, -.34, .24, 30, 10, 0), bc=(.34, -.50, 1.86), bd=(110, 78, 0), ar=(-.80, -.52, 1.02)),
    REL: dict(hp=(-.03, .08, .80), hr=(6, 0, 66), cr=(12, 0, 72), er=(-14, 0, 14), fl=(.05, .42, .15, 82, 0, 0), fr=(.03, -.42, .15, 66, 0, 0), kl=(1, .5, 0), kr=(1, -.6, 0),
              bc=(.30, -.42, 1.80), bd=(124, 62, 0), pl=(1, .3, -.3), ar=(-.86, -.55, 1.34), dr=(-.7, -.8, .2), gr=(0,)),
    30: dict(hp=(-.05, .19, .84), hr=(2, 0, 88), cr=(8, 0, 104), er=(-14, 0, 24), fl=(.05, .42, .15, 92, 0, 0), fr=(.10, -.24, .50, 70, 24, 0), kr=(1, -.4, .3),
             bc=(.22, -.44, 1.78), bd=(136, 58, 0), gr=(.85,), ar=(-.20, -.62, 1.62)),
    33: dict(hp=(-.05, .02, .78), hr=(4, 0, 58), cr=(12, 0, 92), er=(-8, 0, 16), fr=(.02, -.56, .15, 40, 0, 0), fl=(.05, .42, .15, 90, 0, 0), kr=(.8, -1, 0),
             bc=(.20, -.50, 1.66), bd=(130, 46, 0), gr=(1,), gl=(1,)),
    34: dict(hp=(-.05, -.04, .77), hr=(4, 0, 38), cr=(14, 0, 66), bc=(.16, -.60, 1.56), bd=(92, 24, 0)),
    HIT0: dict(hp=(-.05, -.14, .75), hr=(4, 0, 4), cr=(16, 0, 14), er=(-6, 0, 8), bc=(.02, -.76, 1.56), bd=(-4, 0, 0), gr=(1,), gl=(1,), pl=(1, .1, -.5), pr=(-.6, -.3, -.8),
               fl=(.06, .40, .17, 62, 14, 0), kl=(1, -.3, 0)),
    38: dict(hr=(4, 0, -18), cr=(14, 0, -28), er=(-8, 0, 4), bc=(-.26, -.68, 1.52), bd=(-112, 6, 0)),
    40: dict(hp=(-.04, -.18, .76), hr=(3, 0, -30), cr=(8, 0, -46), er=(-10, 0, 0), bc=(-.28, -.56, 1.64), bd=(-184, 26, 0), fl=(.08, .26, .22, 34, 34, 0), kl=(.7, -1, 0), pr=(-1, .1, -.7)),
    43: dict(hp=(-.04, -.20, .76), hr=(2, 0, -34), cr=(3, 0, -54), er=(-13, 0, -2), bc=(-.29, -.52, 1.70), bd=(-206, 36, 0), gl=(1,), gr=(1,)),
    50: dict(hp=(-.04, -.21, .74), hr=(2, 0, -32), cr=(2, 0, -50), er=(-15, 0, -2), bc=(-.29, -.52, 1.71), bd=(-208, 38, 0), gl=(1,), gr=(1,), fl=(.08, .26, .22, 34, 34, 0), fr=(.02, -.56, .15, 40, 0, 0), ar=(-.72, -.45, 1.30)),
    53: dict(hp=(-.04, -.15, .77), fr=(.01, -.55, .17, 34, 0, 0), bc=(-.34, -.85, 2.28), bd=(-216, 88, 0), gl=(0,), gr=(0,), cr=(4, 0, -30), er=(-20, 0, 0)),
    57: dict(hp=(-.02, .0, .84), hr=(4, 0, -10), cr=(4, 0, -10), er=(-26, 0, 6), bc=(.10, -1.02, 2.86), bd=(-240, 235, 0), al=(.60, -.62, 1.70), dl=(-.3, -.6, 1), nl=(.8, .6, .2), pl=(1, .3, -.6),
             fl=(.36, .20, .15, 28, 0, 0), kl=(.45, -1, 0), fr=(-.12, -.52, .22, 10, 10, 0), gl=(0,), cl=(20, 20)),
    62: dict(hp=(.0, .07, .80), hr=(8, 0, -4), cr=(20, 0, 0), er=(-14, 0, 4), bc=(.56, -.56, 1.52), bd=(-290, 398, 0), gl=(1,), fr=(-.42, -.10, .15, -24, 0, 0), kr=(-.5, -1, 0), al=(.66, -.56, 1.40),
             ar=(-.68, -.62, 1.34)),
    66: dict(bd=(-294, 418, 0), hp=(.0, .06, .83), cr=(17, 0, -4), er=(-28, 0, -6), ar=(-.66, -.60, 1.32), bc=(.52, -.50, 1.50)),
    71: dict(hp=(.0, .06, .84), cr=(21, 0, -5), er=(-10, 0, 0), ar=(-.66, -.56, 1.04), bd=(-294, 411, 0)),
    L_ATT: dict(bd=(AZ - 360, EL + 360, 0)),
}


def pitch(B):
    """The ball: tossed up beside him, struck, gone, and at last back down out of the sky into his hand."""
    a, k, h = np.array(B[REL].X['ball']), sweet(B[HIT0]) + V(0, -.26, .02), np.array(B[70].X['ball'])
    pitch.kick = k
    for f in range(REL, L_ATT + 1):
        if f <= HIT0:
            B[f].place('ball', arch(a, k, (f - REL) / (HIT0 - REL), .95), quat((-40 * (f - REL), 0, 0)))
        elif f <= HIT:
            t = (f - HIT0) / (HIT - HIT0)
            B[f].place('ball', arch(k, GOAL, t, .10), quat((-150 * f % 360, 0, 0)), 1 + .7 * t)
        elif f < 62:
            B[f].place('ball', B[f].at('chest', (0, 0, 1.5)), Quaternion(), 0)
        elif f < 70:
            t = (f - 62) / 8
            B[f].place('ball', h + V(0, 0, 1.9 * (1 - t * t)), quat((40 * f, 0, 0)), min(1, .2 + t * 1.6))


def swoosh(f0, f1, at, n=16):
    """The path of the barrel between two moments, drawn as a crisp blade of light."""
    rows, v, col = (.98, 1.18, 1.36, 1.58, 1.70, 1.76), [], []
    for i, f in enumerate(np.linspace(f0, f1, n)):
        S_ = solve(FN['attack'](f), f)
        t = i / (n - 1)
        for s, c, a in zip(rows, (COOL, COOL, WARM, HOT, '#ffffff', HOT), (0, .45, .75, .95, 1, 0)):
            s = 1.70 - (1.70 - s) * (.15 + .85 * t) if s < 1.7 else s
            v.append(S_.at('bat', BO + V(0, 0, s)) - at)
            col.append((*rgb(c), a * float(smoothstep(t, 0, .35))))
    k = len(rows)
    g = Geo(np.array(v) + P0, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)], np.array(col), 'fx', 180)
    return g


def attack_fx(B):
    pos = lambda f: np.array(B[f].X['ball'])
    tip = lambda f: B[f].at('bat', BO + V(0, 0, 1.78))
    K = pitch.kick
    out = [('fx_glint', 11, 21, lambda f, t: (tip(f), (0, 0, 9 * f), pop(t, .3, .6) * 1.25)),
           ('fx_glint2', 13, 20, lambda f, t: (tip(14), (0, 0, 0), (.5 + 1.3 * t ** .6) if t < 1 else 0))]
    C = np.array(B[HIT0].X['chest'])
    for i in range(34, 44):                    # one blade of light for each frame of the swing
        fxadd(swoosh(max(33, i - (3 if i < 42 else 2)), i, C), f'fx_sw{i}')
        out.append((f'fx_sw{i}', i, i, lambda f, t: (C, (0, 0, 0), 1)))
    out.append(('fx_crack', HIT0, HIT0 + 4, lambda f, t: (K, (0, f * 13, 0), (.75, 1.2, 1.0, .55, .2)[f - HIT0])))
    out.append(('fx_crackring', HIT0, HIT0 + 6, lambda f, t: (K + (0, -.5 * t, 0), (0, 0, 0), (.45 + .65 * t ** .6) * (1 - smoothstep(t, .6, 1)))))
    dirn = lambda f: Vector((0, -1, 0)).rotation_difference(Vector(unit(pos(min(f + 1, HIT)) - pos(min(f + 1, HIT) - 1))))
    out.append(('fx_comet', HIT0 + 1, HIT, lambda f, t: (pos(f), dirn(f) @ Quaternion((0, 1, 0), math.radians(f * 41)), 1.25 + .65 * t)))
    out.append(('fx_tail', HIT0 + 1, HIT, lambda f, t: (pos(f), dirn(f), (1.5 + .3 * t, min(np.linalg.norm(pos(f) - K) * .92, 3.6), 1.5 + .3 * t))))
    for b, f0 in (('fx_wake', HIT0 + 2), ('fx_wake2', HIT0 + 4)):
        out.append((b, f0, f0 + 9, lambda f, t, f0=f0: (pos(f0) + (0, .1 * t, .15 * t), (0, 60 * t, 0), (.75 + 1.0 * t ** .7) * (1 - smoothstep(t, .65, 1)))))
    out.append(('fx_star', HIT, HIT + 11, lambda f, t: (GOAL + (0, 0, .25 * t), (0, 0, 72 * smoothstep(t, 0, .8)), float(np.interp(f - HIT, (0, 1, 3, 7, 11), (.7, 1.25, 1.55, 1.40, .05))))))
    out.append(('fx_ray', HIT, HIT + 7, lambda f, t: (GOAL, (0, 0, 20 * t), float(np.interp(f - HIT, (0, 1, 3, 7), (.6, 1.1, 1.3, .05))))))
    out.append(('fx_petal', HIT + 1, HIT + 15, lambda f, t: (GOAL + (0, 0, .35 * t - 1.0 * t * t), (0, 0, 70 * t), (.55 + 1.15 * t ** .55) * (1 - smoothstep(t, .75, 1)))))
    out.append(('fx_shock', HIT + 1, HIT + 9, lambda f, t: (GOAL, (0, 0, 0), .8 + 1.6 * t ** .6 if t < .98 else 0)))
    out.append(('fx_ground', HIT + 1, HIT + 14, lambda f, t: ((GOAL[0], GOAL[1], .03), (0, 0, 30 * t), (.5 + 1.0 * t ** .5) * (1 - smoothstep(t, .72, 1)))))
    out.append(('fx_flip', 60, 67, lambda f, t: (B[62].at('bat', BO + V(0, 0, 1.78)), (0, 0, 9 * f), pop(t, .3, .5))))
    out.append(('fx_pop', 69, 76, lambda f, t: (pos(f) + (0, 0, .05), (0, 0, 9 * f), pop(t, .3, .5) * .8)))
    return out


make('attack', L_ATT, ATT, gear=pitch, fx=attack_fx, hit=HIT)

# ================================================================ defend: drives the bat into the ground and squats behind an enormous mitt

L_DEF, CATCH, BLOW, BACK = 64, 14, 27, 47
low = dict(fl=(.52, .02, .15, 40, 0, 0), fr=(-.52, .02, .15, -40, 0, 0), kl=(1, -1, .1), kr=(-1, -1, .1), hr=(14, 0, 0), bw=(1,), bx=(1.02, -.12, 1.365), bd=(10, -89, 0),
           mw=(1,), pr=(-1, .1, -.8), pl=(1, .5, -.9), dr=(0, -.3, 1), nr=(0, 1, 0), gl=(1,))
DEF = {
    3: dict(hp=(.0, .08, .78), cr=(24, 0, -4), er=(-10, 0, 0), ar=(-.66, -.56, 1.04), bd=(60, 48, 0)),
    6: dict(hp=(.0, .06, .86), cr=(14, 0, 4), er=(-22, 0, -4), ar=(-.62, -.62, 1.36), bd=(34, 28, 0), bw=(.3,), bx=(1.0, -.2, 1.5), pl=(1, .5, .1), dr=(0, -1, .6), ms=(0,), mw=(0,), fl=(.46, .06, .17, 34, 0, 0), fr=(-.46, -.02, .17, -30, 0, 0)),
    10: dict(hp=(.0, .08, .66), cr=(16, 0, 2), er=(-18, 0, -2), mp=(-.08, -.78, 1.42), ms=(.75,), mr=(-14, 0, 0), **low),
    CATCH: dict(hp=(.0, .12, .50), cr=(20, 0, 0), er=(-6, 0, 0), mp=(-.06, -.80, 1.40), ms=(1.12,), mr=(-12, 0, 0), **low),
    17: dict(hp=(.0, .11, .53), cr=(18, 0, 0), er=(-8, 0, 0), mp=(-.06, -.80, 1.42), ms=(1.0,), mr=(-12, 0, 0), **low),
    25: dict(hp=(.0, .10, .53), cr=(18, 0, 0), er=(-8, 0, 0), mp=(-.06, -.80, 1.42), ms=(1.0,), mr=(-12, 0, 0), **low),
    BLOW + 1: dict(hp=(.0, .22, .50), cr=(8, 0, 0), er=(2, 0, 0), mp=(-.06, -.66, 1.40), ms=(1.10,), mr=(-20, 0, 0), **low),
    35: dict(hp=(.0, .12, .53), cr=(18, 0, 0), er=(-10, 0, 0), mp=(-.06, -.80, 1.42), ms=(1.0,), mr=(-12, 0, 0), **low),
    BACK - 3: dict(hp=(.0, .10, .54), cr=(17, 0, 0), er=(-10, 0, 0), mp=(-.06, -.80, 1.42), ms=(1.0,), mr=(-12, 0, 0), **low),
    52: dict(hp=(.0, .08, .74), hr=(8, 0, 0), cr=(14, 0, 0), er=(-20, 0, -4), mp=(-.36, -.72, 1.40), ms=(0,), mw=(0,), ar=(-.64, -.60, 1.36), dr=(0, -1, .5), bw=(.8,), bx=(1.02, -.2, 1.5), bd=(24, -30, 0), gl=(1,),
             fl=(.46, .08, .15, 32, 0, 0), fr=(-.46, -.06, .15, -30, 0, 0), kl=(.6, -1, 0), kr=(-.6, -1, 0)),
    57: dict(hp=(.0, .06, .85), cr=(17, 0, -3), er=(-20, 0, 0), ar=(-.66, -.58, 1.22), bw=(0,), bd=(64, 60, 0)),
}


def catch(B):
    a = np.array(B[4].X['ball'])
    pocket = lambda f: B[f].at('mitt', MITT0) + np.array(B[f].R['mitt'] @ Vector((0, -.055, -.02))) * B[f].sc['mitt'] * MS + np.array(B[f].R['mitt'] @ Vector((0, -BR * .75, 0)))
    b, z = pocket(BACK), np.array(B[56].X['ball'])
    for f in range(4, 57):
        if f < CATCH:
            B[f].place('ball', arch(a, pocket(CATCH) + V(0, -.05, 0), (f - 4) / (CATCH - 4), .62), quat((-36 * f, 0, 0)))
        elif f <= BACK:
            B[f].place('ball', pocket(f), quat((20, 0, 0)))
        else:
            B[f].place('ball', arch(b, z, (f - BACK) / (56 - BACK), .42), quat((20 + 34 * (f - BACK), 0, 0)))


def defend_fx(B):
    mid = lambda f: np.array(B[f].X['mitt']) + np.array(B[f].R['mitt'] @ Vector((0, -.12, 0)))
    G_, T45 = V(0, -.10, .02), (0, 0, 45)       # turned, so that the battle camera sees it stand on its point
    q45 = lambda c: np.array(quat(T45) @ Vector(c))
    size = lambda f, a, b: float(smoothstep(f, a, a + 5) * (1 - smoothstep(f, b, b + 5)))
    kick = lambda f: 1 + .07 * math.exp(-((f - BLOW - 1) / 2.0) ** 2)
    out = [('fx_dia', 9, 52, lambda f, t: (G_, T45, size(f, 8, 47) * kick(f))),
           ('fx_dia2', 12, 51, lambda f, t: (G_, (0, 0, 90 * float(smoothstep(f, 11, 20)) - 45), size(f, 11, 46) * kick(f))),
           ('fx_wall', 14, 49, lambda f, t: (G_, T45, float(smoothstep(f, 50, 46)) * V(1, 1, size(f, 13, 45) * (1 + .5 * math.exp(-((f - BLOW - 1) / 2.5) ** 2) + .06 * math.sin(f * .7))) * V(kick(f), kick(f), 1))),
           ('fx_catch', CATCH, CATCH + 7, lambda f, t: (mid(f), B[f].R['mitt'], .72 + .45 * t ** .6 if t < 1 else 0)),
           ('fx_catch2', BLOW, BLOW + 7, lambda f, t: (mid(f), B[f].R['mitt'] @ quat((0, 25 * t, 0)), (.9 + .9 * t ** .5) * (1 - smoothstep(t, .6, 1)))),
           ('fx_crackring', BLOW, BLOW + 8, lambda f, t: (mid(f), B[f].R['mitt'], (.7 + .8 * t ** .6) * (1 - smoothstep(t, .6, 1)))),
           ('fx_pop', 7, 13, lambda f, t: (mid(10), (0, 0, 9 * f), pop(t, .3, .5) * 1.6))]
    for i, c in enumerate(CO):
        s = 11 + 2 * i
        out.append((f'fx_base{i + 1}', s, 51, lambda f, t, c=c, s=s: (G_ + q45(c) * .945 * kick(f) * float(smoothstep(f, 53, 46)) + (0, 0, .015 + .5 * max(0, 1 - (f - s) / 4) ** 2), T45, size(f, s - 1, 46))))
    return out


make('defend', L_DEF, DEF, gear=catch, fx=defend_fx, guard=(CATCH, 44))

# ================================================================ summon: rises off one fist, tears the bat out of the ground, shoulders it

L_SUM, STAMP = 62, 43


def fist(keys):
    """Turn each key's `aw`, a wrist in the world, into the wrist on the chest that solve() reads."""
    out = {f: dict(k) for f, k in keys.items()}
    fn = controls({f: {n: v for n, v in k.items() if n != 'aw'} for f, k in out.items()}, L_SUM)
    for f, k in out.items():
        if 'aw' in k:
            B = solve(fn(f), f)
            k['ar'] = tuple(np.array(HEAD['chest'] + B.R['chest'].inverted() @ (Vector(k.pop('aw')) - B.X['chest'])))
    return out


down = dict(fl=(.52, .04, .15, 38, 0, 0), fr=(-.46, .26, .19, -34, 16, 0), kl=(1, -1, .1), kr=(-1, -1, .1), bw=(1,), bx=(.86, -.34, 1.365), bd=(10, -89, 0), gl=(1,), pl=(1, .5, -.9),
            aw=(-.36, -.66, .30), dr=(0, -.25, -1), nr=(0, -1, .25), cu=(80, 95), pr=(-1, .3, .1))
SUM = fist({
    0: dict(hp=(.0, .16, .56), hr=(20, 0, -6), cr=(46, 0, -8), er=(26, 0, -4), **down),
    14: dict(hp=(.0, .16, .55), hr=(20, 0, -6), cr=(47, 0, -8), er=(24, 0, -4), **down),
    23: dict(hp=(.0, .14, .57), hr=(18, 0, -4), cr=(42, 0, -4), er=(-14, 0, 0), **down),
    27: dict(hp=(.0, .14, .55), hr=(20, 0, -2), cr=(44, 0, 0), er=(-18, 0, 0), **down),
    35: dict(hp=(.0, .06, .88), hr=(2, 0, 2), cr=(-4, 0, 8), er=(-24, 0, 2), bw=(0,), bc=(.74, -.52, 1.96), bd=(60, 40, 0), gl=(1,), pl=(1, .2, -.8), ar=(-.86, -.40, 1.06), dr=(0, -.6, -.8), nr=(-1, 0, 0), cu=(74, 90),
             fl=(.46, .02, .15, 34, 0, 0), fr=(-.40, -.10, .34, -24, 14, 0), kr=(-.7, -1, .1)),
    39: dict(hp=(.02, .06, .92), hr=(-2, 0, 4), cr=(-10, 0, 8), er=(-22, 0, 2), bc=(.80, -.34, 2.06), bd=(76, 96, 0), gl=(1,), pl=(1, .2, -.8), ar=(-.92, -.36, 1.10), dr=(0, -.6, -.8), nr=(-1, 0, 0), cu=(74, 90),
             fl=(.44, .06, .15, 30, 0, 0), fr=(-.42, -.24, .42, -24, 10, 0), kr=(-.6, -1, .2)),
    STAMP: dict(hp=(-.02, .04, .76), hr=(8, 0, -2), cr=(20, 0, -2), er=(-20, 0, 3), bc=(.60, -.50, 1.62), bd=(68, 66, 0), ar=(-.86, -.52, 1.04), dr=(0, -.7, -.7), nr=(-1, 0, 0), cu=(74, 90), fl=(.42, .10, .15, 28, 0, 0), fr=(-.44, -.14, .15, -24, 0, 0)),
    51: dict(hp=(.0, .06, .85), cr=(16, 0, -4), er=(-27, 0, 5), ar=(-.68, -.60, 1.24), bd=(65, 48, 0)),
})


def arrive(f, c):
    """The last frames run into the first breath of the idle clip."""
    if f > L_SUM - 12:
        w, c2 = float(smoothstep(f, L_SUM - 12, L_SUM)), breathe(0, {n: np.array(v, float) for n, v in c.items()})
        c = {n: c[n] + (c2[n] - c[n]) * w for n in c}
    return c


def late_ball(B):
    h = lambda f: np.array(B[f].X['ball'])
    for f in range(L_SUM + 1):
        if f < 44:
            B[f].place('ball', B[f].at('chest', (0, 0, 1.5)), Quaternion(), 0)
        elif f < 53:
            t = (f - 44) / 9
            B[f].place('ball', h(53) * (1 - t) + h(f) * t + V(0, 0, 1.9 * (1 - t * t)), quat((40 * (f - 53), 0, 0)), min(1, .2 + t * 1.8))


def summon_fx(B):
    tip = lambda f: B[f].at('bat', BO + V(0, 0, 1.78))
    F_ = V(-.44, -.30, .03)
    up = lambda f, a, b: float(smoothstep(f, a, b))
    return [('fx_dia', 25, 58, lambda f, t: (V(0, -.02, .015), (0, 0, 45 + 90 * (1 - up(f, 25, 36))), .92 * up(f, 24, 34) * (1 - up(f, 51, 58)))),
            ('fx_glint', 36, 44, lambda f, t: (tip(f), (0, 0, 9 * f), pop(t, .3, .6) * 1.25)),
            ('fx_ground', STAMP, STAMP + 13, lambda f, t: (V(0, -.02, .04), (0, 0, 30 * t), (.7 + 1.35 * t ** .5) * (1 - smoothstep(t, .72, 1)))),
            ('fx_petal', STAMP, STAMP + 13, lambda f, t: (F_ + (.44, 0, .25 + .5 * t - .7 * t * t), (0, 0, 60 * t), (.55 + 1.0 * t ** .55) * (1 - smoothstep(t, .7, 1)))),
            ('fx_pop', 52, 58, lambda f, t: (np.array(B[f].X['ball']), (0, 0, 9 * f), pop(t, .3, .5) * .8))]


make('summon', L_SUM, SUM, arrive, late_ball, fx=summon_fx)

declutter()
if '--count' in sys.argv:
    t = {}
    for g in m.parts:
        k = ('fx ' if g.fx else '') + '+'.join(g.w[1][:2])
        t[k] = t.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print(sorted(t.items(), key=lambda x: -x[1])[:45])

CARD = dict(clip='attack', frame=36, yaw=24, pitch=8, zoom=1.36, shift=(.045, .0))

if __name__ == '__main__':
    m.finish(card=CARD)
