"""Boundra, Sky Dunker: a springy kangaroo basketball player, a small monster of the Sports deck.

Flat shapes (numbers, stripes, eyes) are dropped onto the body with `Cast`. Each clip says where hips, feet, hands and
ball are; `solve` finds the limbs, and tail, ears and headband trail on springs. The boots' toes stay down when a heel lifts.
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

FUR, FUR2, FUR3 = '#dfae78', '#fad9ac', '#a8713f'            # warm sand, paler than the kit
CREAM = '#fff2dc'
PAW, PAW2 = '#5b3626', '#87553b'
SKY, SKY2, SKY3 = '#22a4f4', '#7fd0ff', '#0f6ec2'
WHITE, WHITE2 = '#f8fafc', '#cfdbe8'
ORANGE, ORANGE2, ORANGE3 = '#f47b20', '#ffa552', '#c9540b'      # the colour of the whole Sports deck
NAVY, NAVY2 = '#16254d', '#2c4380'
AIR = 'glow:#8df0ff'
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

HOOP = V(0, -3.5, 2.02)                      # the hoop of light: where the dunk lands
m = Monster('boundra', 'Boundra, Sky Dunker', deck='Sports', attribute='WIND', type='Beast', level=4,
            atk=1800, defense=1000, accent='#4fc3ff', range='melee', reach=3.5,
            lore='It left the ground in the final second of a match played before the walls of the old city were built. '
                 'The clock still waits for it to come down.')

# ================================================================ skeleton

DROP = math.radians(40)                      # how far the arms hang in the pose they are modelled in
AD, AN = V(math.cos(DROP), 0, -math.sin(DROP)), V(math.sin(DROP), 0, math.cos(DROP))   # along the arm, and its upper side
SH = V(.158, .0, 1.165)
UA, FA = .215, .215
ap = lambda x, y=0., z=0.: SH + AD * x + V(0, y, 0) + AN * z
HC = V(0, -.055, 1.445)
HIP, KNEE, ANK = V(.112, 0, .800), V(.122, -.020, .462), V(.122, .020, .150)
BR = .150                                    # the ball
BALL0 = V(-.43, -.17, 1.50)

m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .80), (0, 0, .91), 'root')
m.bone('waist', (0, 0, .91), (0, 0, 1.02), 'hips')
m.bone('chest', (0, 0, 1.02), (0, 0, 1.22), 'waist')
m.bone('neck', (0, .0, 1.22), (0, -.02, 1.33), 'chest')
m.bone('head', (0, -.02, 1.33), (0, -.02, 1.60), 'neck')
m.bone('clav.L', (.05, 0, 1.165), tuple(SH), 'chest')
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(UA + FA)), 'arm1.L')
m.bone('hand.L', tuple(ap(UA + FA)), tuple(ap(UA + FA + .08)), 'arm2.L')
m.bone('fing.L', tuple(ap(UA + FA + .085)), tuple(ap(UA + FA + .17)), 'hand.L')
m.bone('idx.L', tuple(ap(UA + FA + .085, -.036)), tuple(ap(UA + FA + .18, -.036)), 'hand.L')
m.bone('leg1.L', tuple(HIP), tuple(KNEE), 'hips')
m.bone('leg2.L', tuple(KNEE), tuple(ANK), 'leg1.L')
m.bone('foot.L', tuple(ANK), (.122, -.175, .055), 'leg2.L')
m.bone('toe.L', (.122, -.175, .055), (.122, -.345, .050), 'foot.L')
m.bone('ear1.L', (.082, .0, 1.545), (.115, .01, 1.68), 'head')
m.bone('ear2.L', (.115, .01, 1.68), (.150, .02, 1.84), 'ear1.L')
m.bone('band1.L', (.030, .115, 1.50), (.075, .215, 1.455), 'head')
m.bone('band2.L', (.075, .215, 1.455), (.100, .315, 1.39), 'band1.L')
m.mirror_bones()
m.bone('tuft', (0, -.08, 1.57), (0, .0, 1.68), 'head')
m.bone('ball', tuple(BALL0), tuple(BALL0 + V(0, 0, .15)), 'root')

# One long heavy tail, modelled well behind the body so that neither shades the other; the pose brings it home.
APART = V(0, .9, 0)
TP = np.array([(0, .06, .765), (0, .22, .715), (0, .42, .62), (0, .64, .50), (0, .86, .42), (0, 1.07, .43), (0, 1.25, .52)]) + APART
TR = V(.098, .102, .092, .074, .058, .044, .030)
TAIL_B = m.chain('tail', [tuple(p) for p in TP], 'hips')

# Effects are modelled round P0, far behind the body, or they would throw shadow on it while the textures bake.
# The stance brings their bones back to HOME, inside the body.
HOME, P0 = V(0, 0, .5), V(0, 9, .5)
FX = ['fx_fire', 'fx_hoop', 'fx_net', 'fx_shock', 'fx_burst', 'fx_burst2', 'fx_spark', 'fx_crown', 'fx_gust', 'fx_gust2',
      'fx_tap', 'fx_board', 'fx_goal', 'fx_wave', 'fx_star', *[f'fx_arc{i}' for i in range(6)]]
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


ZERO = V((0, .15), (.13, 0), (.45, 0), (.58, .15), (.58, .85), (.45, 1), (.13, 1), (0, .85)) - (.29, .5)
ZERO_H = V((.21, .24), (.24, .20), (.34, .20), (.37, .24), (.37, .76), (.34, .80), (.24, .80), (.21, .76)) - (.29, .5)
FOUR = V((.34, 0), (.55, 0), (.55, .19), (.66, .19), (.66, .37), (.55, .37), (.55, 1), (.30, 1), (0, .37), (0, .19), (.34, .19)) - (.33, .5)
FOUR_H = V((.34, .37), (.34, .70), (.18, .37)) - (.33, .5)


def number(S, c, H, col=WHITE, edge=NAVY, h=.004, rim=.010, st=.03):
    """04, each figure on its own dark rim."""
    out = []
    for o, q, dx in ((ZERO, ZERO_H, -.36), (FOUR, FOUR_H, .36)):
        o, q = o * H + c + (dx * H, 0), q * H + c + (dx * H, 0)
        out += [patch(grow(o, rim), S, h, st, col=edge, hole=grow(q, -rim)), patch(o, S, h + .004, st, col=col, hole=q)]
    return out


def gust(w, h):
    """One clean streak of wind lying along +u: round at its head, S-curved, thin at its tail."""
    o = turned(flame2(h, w), 90)
    return o - o.min(0)


# ================================================================ jersey: sleeveless

BODY = ['hips', 'waist', 'chest', 'clav.L', 'clav.R']
torso = tube([(0, .010, .738), (0, .012, .79), (0, .008, .86), (0, .002, .95), (0, 0, 1.05), (0, 0, 1.14), (0, 0, 1.205), (0, 0, 1.245)],
              [(.192, .178), (.182, .167), (.162, .145), (.145, .124), (.150, .122), (.146, .110), (.112, .090), (.078, .072)], sides=56, res=5, cap='flat')
strap = [tube([V(q * .05, 0, 1.150), V(q, 1, 1) * ap(-.02), V(q, 1, 1) * ap(.020)], [.080, .084, .087], sides=26, res=4, cap='flat') for q in (1, -1)]
jersey = fuse([torso, *strap], voxel=.0150, smooth=5, tris=14000)
jersey.tint(NAVY, lambda v, n: smoothstep(np.abs(n @ AD), .93, .99) * (np.abs(v[:, 0]) > .14))
jersey.grad(ORANGE3, ORANGE, 'z', .68, .84).use('cloth').surface('smooth')
SIDE = lambda z: .118 + .022 * np.clip((.95 - z) / .25, 0, 1)
crisp(jersey, lambda v: np.where(v[:, 2] < 1.10, np.abs(v[:, 0]) - SIDE(v[:, 2]), -.05), WHITE, .006)
J = Cast(jersey)
front, back = J.plane((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), J.plane((0, 0, 0), (-1, 0, 0), (0, 0, 1), (0, -1, 0))
kit = []
for sy in (-1, 1):                             # orange piping down both sides
    for q in (1, -1):
        P = [J.hit((q * SIDE(z), 0, z), (0, -sy, 0)) for z in np.linspace(1.085, .755, 9)]
        kit.append(bead([p + n * .002 for p, n in P], .0085, NAVY))
kit += number(back, (0, 1.045), .164, rim=.010)
kit += number(front, (0, 1.045), .105, rim=.007, st=.022)
kit.append(patch(rounded([(-.125, 1.150), (0, 1.140), (.125, 1.150), (.100, 1.200), (0, 1.190), (-.100, 1.200)], 3), back, .004, .025, col=WHITE))
P = [(math.sin(a) * .194, .010 + math.cos(a) * .180, .742) for a in np.linspace(0, 2 * np.pi, 30, endpoint=False)]
kit.append(hoop(P, .030, .009, NAVY))
# The pouch: a front pocket with a spare ball looking out of it.
po = rounded([(-.105, .905), (0, .893), (.105, .905), (.098, .815), (.055, .765), (0, .755), (-.055, .765), (-.098, .815)], 3)
kit.append(patch(grow(po, .007), front, .012, .025, .004, col=NAVY))
kit.append(patch(po, front, .020, .025, .005, col=ORANGE2, dome=.022))
P = front([(-.108, .908), (-.055, .899), (0, .896), (.055, .899), (.108, .908)], .030)
kit.append(bead(P, .0125, WHITE))
for g in kit:
    m.add(g, bones=BODY, power=5)
m.add(jersey, bones=BODY, power=5)


def basketball(r, seam):
    g = tidy(ball(r, 30, 20).paint('#dc5f14')).use('bone', 180)
    g.tint(ORANGE, lambda v, n: smoothstep(n[:, 2], .2, 1) * .5)
    out = [g]
    a = np.linspace(0, 2 * np.pi, 30, endpoint=False)
    for P in (np.stack([np.cos(a), np.sin(a), a * 0], 1), np.stack([a * 0, np.cos(a), np.sin(a)], 1)):
        out.append(P)
    for s in (1, -1):
        out.append(np.array([unit((s * (.52 + .20 * math.cos(2 * t)), math.cos(t), math.sin(t))) for t in a]))
    sm = []
    for P in out[1:]:
        q = np.vstack([P, P[:2]]) * r * .997
        sm.append(tube(q, seam, sides=6, res=1, cap='none', sharp=180).paint(NAVY))
    return g, tidy(join(sm)).use('bone', 180)


for g in basketball(.062, .0045):
    m.add(g.rot(20, 30, 0).move(.018, -.150, .925), bones=['waist'])
# V-neck: cream fluff, one broad lock over two.
neckline = [(math.sin(a) * .100, -math.cos(a) * .088 + .0, 1.222 - .024 * max(math.cos(a), 0)) for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
m.add(hoop(neckline, .026, .010, NAVY), 'chest')
for x, L, w in ((.040, .075, .070), (0, .105, .085)):
    for q in ((1, -1) if x else (1,)):
        m.add(lock([(q * x * .7, -.045, 1.262), (q * x, -.092, 1.240), (q * x * 1.1, -.118, 1.240 - L * .4), (q * x, -.128, 1.240 - L * .75), (q * x * .8, -.122, 1.240 - L)],
                   w, .036, CREAM, CREAM, n=(q * x * 4, -1, 0)), 'chest')

# ================================================================ shorts: long, wide and swinging

LEGS = ['hips', 'leg1.L', 'leg1.R']
pel = tube([(0, .012, .800), (0, .014, .745), (0, .012, .67), (0, .008, .61)], [(.128, .118), (.146, .136), (.172, .160), (.12, .13)], sides=40, res=5)
lg = [tube([(q * .098, .004, .72), (q * .114, .0, .62), (q * .124, -.008, .53), (q * .130, -.014, .455)], [.118, .124, .126, .130], sides=34, res=5, cap='flat') for q in (1, -1)]
shorts = fuse([pel, *lg], voxel=.0165, smooth=5, tris=7000).grad(ORANGE3, ORANGE, 'z', .44, .58).use('cloth').surface('smooth')
shorts.tint(NAVY, lambda v, n: smoothstep(n[:, 2], -.7, -.95))
H = Cast(shorts)
trim = []
for q in (1, -1):
    P = [(q * .130 + math.cos(a) * .131, -.014 + math.sin(a) * .131, .468) for a in np.linspace(0, 2 * np.pi, 28, endpoint=False)]
    trim.append(hoop(P, .034, .008, WHITE))
    trim.append(hoop([(x, y, .494) for x, y, _ in P], .012, .010, NAVY))
    S = H.plane((0, .0, 0), (0, -1, 0), (0, 0, 1), (-q, 0, 0))
    trim.append(patch(rounded([(-.052, .505), (.056, .505), (.040, .60), (.020, .700), (-.014, .700), (-.036, .60)], 3), S, .004, .025, col=WHITE))
    for k, (w, h, x, z) in enumerate(((.105, .046, -.052, .512), (.082, .040, -.040, .566), (.058, .032, -.028, .616))):
        trim.append(patch(gust(w, h) + (x, z), S, .008, .02, col=(ORANGE, ORANGE, SKY)[k]))
for g in trim:
    m.add(g, bones=LEGS, power=7)
m.add(shorts, bones=LEGS, power=7)

# ================================================================ legs and boots

thigh = tube([tuple(HIP + (0, 0, -.16)), (.118, -.012, .58), tuple(KNEE + (0, .004, .03)), tuple(KNEE + (0, .012, -.04)), (.122, .012, .34), (.122, .020, .26)],
             [.075, .088, .070, .066, .060, .052], sides=22, res=4)
m.add(tidy(thigh.grad(FUR, FUR2, 'z', .30, .55)), bones=['leg1.L', 'leg2.L'], power=5, mirror=True)
FX0 = float(ANK[0])
# High boot: shaft, foot, toe cap. The shaft turns with the shin, the rest with foot and toe.
shaft = tube([(FX0, .022, .118), (FX0, .022, .17), (FX0, .020, .24), (FX0, .016, .315)], [(.066, .072), (.061, .067), (.064, .068), (.074, .078)], sides=28, res=5, cap='flat')
shaft.grad(ORANGE3, ORANGE, 'z', .10, .24).use('bone').surface('smooth')
m.add(shaft, bones=['leg2.L'], mirror=True)
P = lambda z, r, ry=None, y=.018: [(FX0 + math.cos(a) * r, y + math.sin(a) * (ry or r * 1.06), z) for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)]
m.add(hoop(P(.312, .078, .082, .016), .034, .012, WHITE), 'leg2.L', mirror=True)
m.add(hoop(P(.232, .0665), .034, .009, NAVY, 'bone'), 'leg2.L', mirror=True)          # ankle strap
m.add(hoop(P(.281, .072), .010, .006, SKY), 'leg2.L', mirror=True)
foot = fuse([ball((.062, .066, .062)).move(FX0, .040, .100), ball((.064, .105, .058)).move(FX0, -.050, .098), ball((.074, .092, .048)).move(FX0, -.185, .080),
             ball((.072, .080, .044)).move(FX0, -.265, .076), tube([(FX0, .020, .165), (FX0, .005, .12), (FX0, -.04, .10)], [.040, .044, .050], sides=20)],
            voxel=.0115, smooth=5, tris=3400)
foot.v[:, 2] = np.maximum(foot.v[:, 2], .050)
foot.grad(ORANGE3, ORANGE, 'z', .05, .12).use('bone').surface('smooth')
crisp(foot, lambda v: -.262 - v[:, 1] - 2.2 * (v[:, 0] - FX0) ** 2, WHITE, .010)
FT = ['foot.L', 'toe.L']
m.add(foot, bones=FT, power=5, mirror=True)
B = Cast(foot)
T = B.plane((FX0, 0, 0), (1, 0, 0), (0, -1, 0), (0, 0, -1))
for y in (.078, .112, .146, .180):
    m.add(bead(T([(-.040, y), (-.016, y + .005), (.016, y + .005), (.040, y)], .005), .0085, WHITE), bones=FT, power=5, mirror=True)
for q in (1, -1):
    S = B.plane((FX0, 0, 0), (0, -1, 0), (0, 0, 1), (-q, 0, 0))
    m.add(patch(gust(.205, .046) + (-.085, .070), S, .004, .02, .002, col=WHITE, mat='bone'), bones=FT, power=5, mirror=True)
    m.add(patch(gust(.125, .034) + (-.080, .118), S, .004, .02, .002, col=SKY, mat='bone'), bones=FT, power=5, mirror=True)
sol = np.array([(.0, .110), (.044, .094), (.064, .04), (.058, -.03), (.066, -.10), (.082, -.18), (.080, -.27), (.052, -.335), (0, -.356), (-.052, -.335), (-.078, -.27), (-.078, -.18),
                (-.062, -.10), (-.056, -.03), (-.062, .04), (-.044, .094)])


def sole(o, z, t, col, mat='bone', seg=1):
    """One layer of the sole, cut in slices so that it bends with the toe."""
    o = rounded(o, 3)
    c = np.array([0, -.12])
    rings = []
    for k, zz in ((.0, z - t / 2), (.90, z - t / 2), (1.0, z - t * .30), (1.0, z + t * .30), (.90, z + t / 2), (.0, z + t / 2)):
        q = c + (o - c) * max(k, .02)
        rings.append(np.stack([q[:, 0] + FX0, q[:, 1], np.full(len(q), zz)], 1))
    g = _stitch(rings, False, 60)
    return tidy(g.paint(col).use(mat))


m.add(sole(sol * (1.02, 1.01), .047, .020, WHITE), bones=FT, power=5, mirror=True)
m.add(sole(sol * (.90, .97), .030, .022, '#59e2ff', AIR), bones=FT, power=5, mirror=True)
m.add(sole(sol * (1.02, 1.01), .010, .020, WHITE), bones=FT, power=5, mirror=True)
so = dense(rounded(sol, 4), .012)                      # pillars of the air cushion, evenly spaced round the edge
d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(so, axis=0), axis=1))])
for t in np.linspace(0, d[-1], 18, endpoint=False):
    x, y = np.interp(t, d, so[:, 0]) * .95, np.interp(t, d, so[:, 1]) * .985
    m.add(tidy(tube([(FX0 + x, y, .016), (FX0 + x, y, .042)], .0105, sides=8, res=1, cap='none').paint(NAVY).use('bone')), bones=FT, power=5, mirror=True)

# ================================================================ arms and hands

arm = tube([ap(-.02, 0, -.01), ap(.03), ap(.11), ap(UA), ap(.30), ap(.39), ap(.44)], [.066, .070, .060, .048, .052, .042, .041], sides=22, res=5)
ax = (arm.v - SH) @ AD
arm.col[:, :3] = mix(FUR2, FUR, smoothstep(ax, .0, .30))
arm.tint(CREAM, lambda v, n: smoothstep(-(n @ AN), .55, .85) * smoothstep((v - SH) @ AD, .10, .16) * .8)
m.add(tidy(arm), bones=['clav.L', 'arm1.L', 'arm2.L'], power=5, mirror=True)
AP = lambda x, r, c=(0, 0): [ap(x, c[0] + math.cos(a) * r, c[1] + math.sin(a) * r) for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)]
hole = [ap(.018, math.cos(a) * .087, math.sin(a) * .087) for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
m.add(hoop(hole, .024, .009, WHITE), bones=['clav.L', 'chest'], power=3, mirror=True)
F = V(-1, 1, 1)
W = UA + FA
# Right arm: the shooting sleeve. Left: a wristband.
slv = tube([ap(.095), ap(.15), ap(UA), ap(.30), ap(.385)], [.0665, .0595, .0545, .0580, .0500], sides=24, res=5, cap='none').paint(ORANGE).use('cloth')
slv.grad(ORANGE3, ORANGE, tuple(AN), None, None)
A2 = dict(bones=['arm1.R', 'arm2.R'], power=5)
for g in [slv] + [hoop(AP(x, r), w, .006, c) for x, r, w, c in ((.100, .0675, .026, NAVY), (.140, .0625, .018, WHITE), (.172, .0590, .018, WHITE), (.300, .0600, .018, WHITE), (.332, .0570, .018, WHITE), (.383, .0520, .024, NAVY))]:
    m.add(tidy(g).mirrored(), **A2)
m.add(hoop(AP(.372, .0470), .056, .011, ORANGE), 'arm2.L')
m.add(hoop(AP(.372, .0480), .016, .014, WHITE), 'arm2.L')

palm = fuse([ball((.056, .052, .036), 20, 14), tube([(-.06, 0, 0), (.0, 0, 0)], [.038, .042], sides=16)], voxel=.0095, smooth=4, tris=1400)
palm.v = np.array([ap(W + .046 + p[0], p[1], p[2]) for p in palm.v])
hands = [(palm, 'hand')]
for j, (y, L, sp, bn) in enumerate(((-.036, .096, -.004, 'idx'), (.0, .096, .002, 'fing'), (.035, .082, .010, 'fing'))):
    hands.append((tube([ap(W + .055, y), ap(W + .09, y + sp * .6, .003), ap(W + .09 + L * .5, y + sp, .0), ap(W + .09 + L, y + sp * 1.3, -.010)], [.022, .0235, .0225, .018], sides=12, res=4), bn))
hands.append((tube([ap(W + .020, -.034, -.006), ap(W + .046, -.066, -.014), ap(W + .080, -.084, -.026)], [.022, .021, .017], sides=12, res=4), 'hand'))
for g, bn in hands:
    g.paint(PAW).tint(PAW2, lambda v, n: smoothstep(n @ AN, .2, 1) * .8)
    g.tint('#e59a86', lambda v, n: smoothstep(-(n @ AN), .75, .9) * smoothstep(np.abs((v - SH) @ AD - W - .05), .036, .028) * (np.abs(v[:, 1]) < .03))
    m.add(tidy(g), bn + '.L', mirror=True)

# ================================================================ head


def hp(x, y, z):
    return HC + V(x, y, z)


neck = tube([(0, .0, 1.18), (0, -.004, 1.26), (0, -.020, 1.33), hp(0, .03, -.03)], [.074, .068, .072, .10], sides=22, res=4).paint(FUR)
crisp(neck, lambda v: -(v[:, 1] + .035), CREAM, .006)
m.add(tidy(neck), bones=['chest', 'neck', 'head'], power=4)
skull = fuse([ball((.142, .152, .138), 36, 24).move(*hp(0, .020, .012)),
              ball((.085, .100, .082), 24, 16).move(*hp(.066, -.055, -.042)), ball((.085, .100, .082), 24, 16).move(*hp(-.066, -.055, -.042)),
              tube([hp(0, -.06, -.030), hp(0, -.17, -.050), hp(0, -.255, -.056), hp(0, -.300, -.052)], [(.105, .092), (.080, .070), (.074, .060), (.052, .046)], sides=30, res=6),
              tube([hp(0, -.05, -.100), hp(0, -.16, -.100), hp(0, -.225, -.096)], [.066, .050, .036], sides=20, res=5)],
             voxel=.0112, smooth=8, tris=17000)


def face_line(v):
    """Positive on the cream mask: lower muzzle, cheeks and throat."""
    x, y, z = np.abs(v[:, 0]), v[:, 1] - HC[1], v[:, 2] - HC[2]
    top = -.040 + .10 * np.clip(x - .05, 0, .1) - .95 * np.clip(y + .045, 0, 1)
    return top + .012 * smoothstep(-y, .12, .24) - z


skull.grad(FUR, FUR2, 'z', HC[2] - .05, HC[2] + .15)
skull.tint(FUR3, lambda v, n: smoothstep(.034 + .05 * np.clip(HC[1] - .06 - v[:, 1], 0, .2) - np.abs(v[:, 0]), -.004, .006) * smoothstep(HC[1] - v[:, 1], .02, .08) * smoothstep(n[:, 2], .1, .4) * .75)
crisp(skull, face_line, CREAM, .0065)
m.add(tidy(skull), 'head')
F_ = Cast(skull)
nose = ball((.046, .024, .030), 22, 14).move(*hp(0, -.334, -.022)).paint(NAVY).use('gem').surface('smooth')
nose.v[:, 0] *= 1 + (nose.v[:, 2] - HC[2] + .022) * 7
m.add(nose, 'head')
for q in (1, -1):
    E = F_.plane(HC + V(q * .080, 0, .016), (q, 0, 0), (0, 0, 1), (-q * .50, 1, 0))
    eye = rounded([(-.032, -.026), (-.004, -.040), (.026, -.032), (.042, -.004), (.040, .024), (.010, .027), (-.024, .018), (-.037, .000)], 4)
    lin = rounded([(-.038, -.032), (-.004, -.048), (.031, -.040), (.051, -.006), (.070, .040), (.042, .043), (.010, .043), (-.030, .032), (-.046, .004)], 4)
    m.add(patch(lin, E, .003, .012, .002, col=NAVY, mat='skin'), 'head')
    m.add(patch(eye, E, .006, .012, .002, col='#ffffff', mat='bone', dome=.004), 'head')
    ic = (-.004, .000)
    m.add(patch(clip_to(circle(.0290, ic, 24, .034), grow(eye, -.0015)), E, .0095, .012, .001, col='#07406e', mat='bone', dome=.003), 'head')
    m.add(patch(clip_to(circle(.0240, ic, 22, .0290), grow(eye, -.004)), E, .0110, .012, .001, col='#2fb4ff', mat='glow:#2fb4ff', dome=.003), 'head')
    m.add(patch(clip_to(circle(.0130, ic, 16, .020), grow(eye, -.004)), E, .0145, .012, .001, col='#081426', mat='bone', dome=.002), 'head')
    m.add(patch(circle(.0082, (ic[0] - q * .010, ic[1] + .012), 12), E, .0185, .012, .001, col='#ffffff', mat='glow:#ffffff'), 'head')
# A big smile across the broad muzzle: dark mouth, one row of teeth, a tongue.
G = F_.plane(HC + V(0, 0, .014), (1, 0, 0), (0, 0, 1), (0, 1, .10))
mo = np.vstack([spline([(-.108, -.050), (-.062, -.080), (0, -.090), (.062, -.080), (.108, -.050)], 5), spline([(.094, -.082), (.052, -.120), (0, -.132), (-.052, -.120), (-.094, -.082)], 5)])
m.add(patch(mo, G, .003, .012, .002, col='#4a0d1c', mat='skin'), 'head')
te = np.vstack([spline([(-.096, -.058), (-.058, -.084), (0, -.094), (.058, -.084), (.096, -.058)], 5), spline([(.088, -.074), (.050, -.102), (0, -.112), (-.050, -.102), (-.088, -.074)], 5)])
m.add(patch(te, G, .006, .012, .002, col='#ffffff', mat='bone'), 'head')
to = rounded([(-.030, -.120), (0, -.113), (.030, -.120), (.020, -.127), (0, -.129), (-.020, -.127)], 3)
m.add(patch(to, G, .006, .010, .001, col='#ff7f86', mat='skin'), 'head')
for q in (1, -1):
    m.add(bead(G([(q * .104, -.054), (q * .109, -.050), (q * .114, -.043)], .003), [.007, .007, .004], '#4a0d1c', mat='skin'), 'head')

# Ears: long, rounded and turned a little outwards.
u = np.linspace(-1, 1, 15)
sec = np.vstack([np.stack([u, .62 * (1 - u ** 2) + .10 * (1 - u ** 4)], 1), np.stack([u[::-1][1:-1], (.62 * (1 - u ** 2) - .14)[::-1][1:-1]], 1)])
inner = np.arange(len(sec)) >= 15
rings, cols, EL = [], [], .335
for t in np.linspace(0, 1, 21):
    w = .060 * (np.interp(t, [0, .42], [.62, 1]) if t < .42 else math.cos(math.pi / 2 * ((t - .42) / .58) ** 1.7))
    if t == 1:
        rings.append(np.array([[0, -.030, EL]]))
        cols.append(mix(PAW, PAW, V(0)))
        continue
    rings.append(np.stack([sec[:, 0] * w, sec[:, 1] * w - .030 * t * t, np.full(len(sec), t * EL)], 1))
    c = np.tile(mix(FUR, PAW, smoothstep(t, .74, .82)), (len(sec), 1))
    ins = inner & (np.abs(sec[:, 0]) < .84) & (t < .90)
    c[ins] = mix('#ffe3cf', '#f5a58c', smoothstep(t, .1, .8))
    cols.append(c)
ear = _stitch(rings, True, 180)
ear.col[:sum(len(r) for r in rings), :3] = np.vstack(cols)
m.add(tidy(ear.aim(hp(.080, .005, .100), (.27, .06, 1), (.55, -1, 0))), bones=['ear1.L', 'ear2.L'], power=4, mirror=True)

# Headband, its knot and two streaming ends.
hb = [F_.near(hp(math.sin(a) * .16, .015 - math.cos(a) * .17, .098 + .010 * math.cos(a)), .003) for a in np.linspace(0, 2 * np.pi, 34, endpoint=False)]
m.add(hoop(hb, .046, .009, ORANGE), 'head')
m.add(hoop(hb, .016, .012, WHITE), 'head')
m.add(tidy(ball((.030, .022, .026), 14, 10).move(*hp(0, .165, .085)).paint(ORANGE).use('cloth')), 'head')
for q, L in ((1, 0), (-1, .02)):
    a = [V(q * .010, .100, 1.530), V(q * .045, .165, 1.512), V(q * .082, .200, 1.492), V(q * .112, .228, 1.468 - L), V(q * .138, .250, 1.442 - L)]
    g = tube(a, [(.012, .0055), (.022, .0055), (.027, .0055), (.031, .0055), (.034, .005)], section=[(-1, -.6), (-.8, -1), (.8, -1), (1, -.6), (1, .6), (.8, 1), (-.8, 1), (-1, .6)], res=4, cap='flat', up=(0, .4, 1))
    s = 'L' if q > 0 else 'R'
    g.grad(ORANGE, ORANGE, 'y').tint(WHITE, lambda v, n: smoothstep(v[:, 1], .226, .230))
    m.add(tidy(g.use('cloth')), bones=[f'band1.{s}', f'band2.{s}'], power=4)
# A quiff of three broad locks over the band.
for x, y, L, w, li, si in ((0, -.085, .20, .105, -.70, .10), (.052, -.050, .165, .085, -.62, 0), (-.052, -.050, .165, .085, -.62, 0)):
    m.add(lock(curve(hp(x, y, .118), (x * 3, .25, 1), (0, -1, .3), L, li, si, k=6), w, .058, FUR3, FUR2, n=(0, -1, .5), mid=FUR, sides=10, res=4), bones=['head', 'tuft'], power=3)

# ================================================================ tail

tl = tube(TP, TR, sides=30, res=6)
s = np.array([np.argmin(np.linalg.norm(spline(TP, 10) - p, axis=1)) for p in tl.v]) / (10 * (len(TP) - 1))
tl.grad(FUR, FUR2, 'z', -.08, .0)
tl.col[:, :3] = mix(FUR, FUR2, smoothstep(tl.normals()[:, 2], .1, 1) * .7)
tl.tint(CREAM, lambda v, n: smoothstep(-n[:, 2], .62, .74) * smoothstep(s, .02, .08) * .9)
tl.tint(PAW, smoothstep(s, .885, .895))
m.add(tidy(tl), bones=TAIL_B, power=4)
T_ = Cast(tl)
CP = spline(TP, 10)
CT = np.gradient(CP, axis=0)


def tail_ring(x, lift, w, t, col, mat='cloth'):
    i = x * (len(CP) - 1)
    c = V(*[np.interp(i, range(len(CP)), CP[:, k]) for k in range(3)])
    d = unit([np.interp(i, range(len(CP)), CT[:, k]) for k in range(3)])
    e = unit(np.cross(d, (1, 0, 0)))
    r = np.interp(i, np.arange(len(TR)) * 10, TR) + lift
    return hoop([c + (e * math.cos(a) + np.cross(d, e) * math.sin(a)) * r for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)], w, t, col, mat)


# A striped tail sleeve, wide band and two thin ones; stripes down the back lead to it.
for x, w, c in ((.560, .110, ORANGE), (.500, .022, NAVY), (.622, .022, NAVY), (.560, .030, WHITE)):
    m.add(tail_ring(x, .004 if c != WHITE else .009, w, .009, c), bones=TAIL_B, power=4)
for x, w, c in ((.800, .030, WHITE), (.850, .018, ORANGE)):
    m.add(tail_ring(x, .003, w, .008, c), bones=TAIL_B, power=4)
top = T_.plane((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, -1))
for i in range(5):                             # chevrons that shrink evenly along the back of the tail
    y, w = APART[1] + .20 + .088 * i, .064 - .006 * i
    o = [(-w, y - .012), (0, y + .034), (w, y - .012), (w, y + .016), (0, y + .062), (-w, y + .016)]
    m.add(patch(o, top, .003, .02, .002, col=FUR3, mat='skin'), bones=TAIL_B, power=4)

for g in basketball(BR, .0068):
    m.add(g.move(*BALL0), 'ball')

# ================================================================ effects

HOT, WARM, COOL = '#fff3a0', '#ff9d1c', '#ff3a0c'
ICE, SKYF, DEEP = '#eafcff', '#5fd2ff', '#1f8dff'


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

# The burning ball: a hot skin and short flames that lick back over it.
shell = ball(BR * 1.17, 28, 18).paint(WARM, alpha=.50).use('fx')
shell.tint(HOT, lambda v, n: smoothstep(-v[:, 1], -.10, .12))
shell.v += P0
fxadd(shell, 'fx_fire')
for i in range(8):
    a, L = 2 * math.pi * i / 8, (.52 if i % 2 else .36)
    fxadd(tongue([pol(.130, a, -.08), pol(.176, a + .04, .01), pol(.158, a + .12, .14), pol(.095, a + .22, .14 + L * .45), pol(.02, a + .3, .14 + L)], .060, (.8, .92, .3), sides=14, res=5, prof=(0, .6, 1, .6, 0)), 'fx_fire')

# The hoop of light: a solid rim, a crisp net of eight crossing strings, a bracket of rays. It lies flat, open upwards.
RIM = .34


def flat_ring(R, r, col, alpha, seg=44, sides=8):
    g = ring(R, r, seg, sides, sharp=180).paint(col, alpha=alpha).use('fx')
    g.v += P0
    return g


fxadd(flat_ring(RIM, .026, ORANGE2, 1.0), 'fx_hoop')
fxadd(flat_ring(RIM, .011, '#ffffff', 1.0).move(0, 0, .024), 'fx_hoop')
fxadd(flat_ring(RIM + .10, .008, SKYF, .85), 'fx_hoop')
for i in range(8):
    a = 2 * math.pi * i / 8
    d = V(math.cos(a), math.sin(a), 0)
    fxadd(tongue([d * (RIM + .12), d * (RIM + .17), d * (RIM + .25 + .06 * (i % 2))], .018, (.9, .9, .4), (ICE, SKYF, DEEP), 6, 2, prof=(.3, 1, 0)), 'fx_hoop')
NR = lambda t: RIM * (1 - .42 * t ** .8)
for i in range(10):
    for sg in (1, -1):
        a0 = 2 * math.pi * i / 10
        q = [V(math.cos(a0 + sg * t * .95) * NR(t), math.sin(a0 + sg * t * .95) * NR(t), -.42 * t) for t in np.linspace(0, 1, 6)]
        g = tube(q, .0075, sides=5, res=2, cap='none', sharp=180).paint(ICE, alpha=.95).use('fx')
        g.v += P0
        fxadd(g, 'fx_net')

# Impact: a crown of flame round the spot, a shock ring on the ground, a star, sparks.
for k, (R, w, al, c) in enumerate(((1.0, .036, .95, HOT), (1.10, .016, .85, WARM))):
    fxadd(flat_ring(R, w, c, al, 52, 6).warp(lambda v: np.where([True, True, False], v, P0[2] + (v - P0[2]) * .35)), 'fx_shock')
for i in range(12):
    a = 2 * math.pi * i / 12
    d, e, k = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0), (1.0 if i % 2 else .70)
    fxadd(tongue([d * .30, d * .52 + (0, 0, .16 * k), d * .74 + e * .08 + (0, 0, .46 * k), d * .84 + e * .16 + (0, 0, .92 * k)], .135, (.95, .95, .5), sides=8, res=4), 'fx_crown')
for i in range(9):
    a = 2 * math.pi * i / 9 + math.pi / 2
    k = 1.0 if i % 2 == 0 else .74
    fxadd(tongue([pol(.05, a), pol(.30, a + .04, -.08), pol(.66 * k, a + .12, -.06), pol(1.15 * k, a + .16, .10)], .155, (1, .96, .55), (HOT, WARM, COOL), 8, 4, flat=.75), 'fx_burst')
    a += math.pi / 9
    fxadd(tongue([pol(.03, a, -.10), pol(.22, a, -.20), pol(.44, a + .08, -.20), pol(.74, a + .10, -.10)], .10, (1, 1, .7), ('#ffffff', HOT, WARM), 7, 3), 'fx_burst2')
fxadd(ball(.24, 18, 12).paint(HOT, alpha=.9).use('fx').move(*P0), 'fx_burst2')
for i in range(14):
    a, y = 2 * math.pi * i * .382 + .3, math.sin(i * 2.4) * .9
    d = unit(pol(1, a, y))
    q = .75 + .45 * ((i * .618) % 1)
    fxadd(tongue([d * (q - .15), d * (q - .03), d * (q + .10)], .040, (.4, 1, 1), (COOL, WARM, HOT), 6, 3, prof=(0, 1, 0)), 'fx_spark')


def swirl(b, n, R0, R1, h, w, cols, turn=1.3):
    """Curls of wind that wind outwards over the ground: take-off and landing."""
    for i in range(n):
        a0 = 2 * math.pi * i / n
        q = [V(math.cos(a0 + t * turn), math.sin(a0 + t * turn), 0) * (R0 + (R1 - R0) * t) + V(0, 0, h * math.sin(t * 2.4) * .8 + .03) for t in np.linspace(0, 1, 7)]
        fxadd(tongue(q, w, (.95, .95, .3), cols, 6, 3, flat=.7), b)


swirl('fx_gust', 6, .22, .78, .26, .060, (ICE, SKYF, DEEP))
swirl('fx_gust2', 6, .20, .66, .18, .050, (ICE, SKYF, DEEP), -1.3)
fxadd(flat_ring(.30, .016, ORANGE2, .9, 32, 5), 'fx_tap')
fxadd(flat_ring(.42, .010, SKYF, .8, 32, 5), 'fx_tap')

# The leap leaves six arcs of wind behind it, each on its own bone, laid along the way the ball takes.
ARCS = []

# The backboard of light: frame, glass, aiming square, corner plates; and a small hoop below it.
BW, BH = .80, .50


def bar(p, q, w, col, al, y=0.0, t=.022):
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = unit(q - p)
    n = V(-d[1], d[0])
    v = [V(*(c + n * s_ * w / 2), 0) for c in (p - d * w / 2, q + d * w / 2) for s_ in (-1, 1)]
    v = [V(a_[0], y + yy, a_[1]) for yy in (-t / 2, t / 2) for a_ in v]
    g = Geo(np.array(v) + P0, [(0, 1, 3, 2), (6, 7, 5, 4), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)], sharp=30).paint(col, alpha=al).use('fx')
    return g


def frame_(w, h, t, col, al, y=0.0, c=(0, 0)):
    P_ = [V(-w, -h) + c, V(w, -h) + c, V(w, h) + c, V(-w, h) + c]
    return [bar(P_[i], P_[(i + 1) % 4], t, col, al, y) for i in range(4)]


g = Geo(np.array([(-BW, 0, -BH), (BW, 0, -BH), (BW, 0, BH), (-BW, 0, BH), (0, 0, 0)]) + P0, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat='fx', sharp=180).paint(SKYF, alpha=.42)
g.col[4] = (*rgb(ICE), .20)
fxadd(g, 'fx_board')
for g in frame_(BW, BH, .060, '#ffffff', 1.0) + frame_(BW + .055, BH + .055, .022, SKYF, .95) + frame_(.27, .19, .040, ORANGE, 1.0, -.012, (0, -.12)):
    fxadd(g, 'fx_board')
for sx in (-1, 1):
    for sz in (-1, 1):
        fxadd(bar((sx * (BW - .20), sz * (BH - .085)), (sx * (BW - .085), sz * (BH - .085)), .030, ORANGE2, 1.0, -.012), 'fx_board')
        fxadd(bar((sx * (BW - .085), sz * (BH - .20)), (sx * (BW - .085), sz * (BH - .085)), .030, ORANGE2, 1.0, -.012), 'fx_board')
for g, y in ((ring(.24, .022, 36, 7, sharp=180).paint(ORANGE2, alpha=1.0), 0), (ring(.24, .009, 36, 5, sharp=180).paint('#ffffff', alpha=1.0), .02)):
    g.use('fx').v += P0 + (0, -.27, -.33 + y)
    fxadd(g, 'fx_goal')
for i in range(8):
    for sg in (1, -1):
        a0 = 2 * math.pi * i / 8
        q = [V(math.cos(a0 + sg * t) * .24 * (1 - .4 * t), math.sin(a0 + sg * t) * .24 * (1 - .4 * t) - .27, -.33 - .28 * t) for t in np.linspace(0, 1, 5)]
        g = tube(q, .006, sides=5, res=1, cap='none', sharp=180).paint(ICE, alpha=.9).use('fx')
        g.v += P0
        fxadd(g, 'fx_goal')
for R, w, c in ((.30, .024, '#ffffff'), (.46, .016, SKYF), (.60, .011, SKYF)):      # the blow runs through the glass in rings
    fxadd(halo(R, w, c, .95, 40, 6), 'fx_wave')
for i in range(10):
    a = 2 * math.pi * i / 10
    fxadd(tongue([pol(.08, a), pol(.20, a, -.05), pol(.34 if i % 2 else .50, a, -.04)], .040, (1, 1, .6), ('#ffffff', ICE, SKYF), 6, 3, prof=(.2, 1, 0)), 'fx_star')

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



# The ready pose: low on its springs, leaning forward, the ball spinning on one fingertip.
BASE = dict(
    hp=(.0, .10, .560), hr=(20, 0, 4),         # hips: place, turn
    cr=(17, 0, -5), er=(-13, 3, 4),            # chest and head turns, in the world
    fl=(.165, .000, .150, 12, 0, 0),           # feet: ankle place, then yaw, pitch, roll
    fr=(-.165, .110, .150, -14, 0, 0),
    kl=(.32, -1, 0), kr=(-.32, -1, 0),         # where the knees point
    al=(.300, -.215, 1.000), ar=(-.36, -.20, 1.10),        # hands, riding on the chest
    pl=(.9, .7, -.5), pr=(-.6, .5, -.9),       # where the elbows point
    tl=(0, 20, 0), tr=(0, 0, 0),               # hands: twist, bend, swing
    fg=(70, 85), ix=(70, 0),                   # finger curl: left, right; and the two index fingers
    ta=(-14, 0, 7),                            # tail: lift, swing, curl
    ball=tuple(BALL0), spin=(0, 0), ea=(0,),   # ball: place; roll forwards and turn about the upright
    bc=(-.30, -.10, 1.60), bw=(0,),            # a place for the ball that rides on the chest, and how much it counts
    g1=(0,), ho=(0, .2, 1), g2=(1,),           # right hand holds the ball from the side ho; or balances it on a finger
    rw=(0, 0, 1), rg=(0,), sp=(0,))            # right hand holds on to a point of the world
GRIP = .045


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


SPRING = {'tail': (.34, .60, .60), 'ear1': (.42, .60, .75), 'ear2': (.32, .66, .55), 'band': (.26, .70, .20), 'tuft': (.40, .60, .75)}
SWAY = lambda f, k: math.sin(2 * math.pi * f / 40 - k * .6)


def solve(c, f):
    B = Body()
    B.set('root', Quaternion())
    S = quat((float(c['sp'][0]), 0, 0))        # a somersault about the hips
    piv = np.asarray(c['hp'], float)
    W_ = lambda p: piv + np.array(S @ Vector(np.asarray(p, float) - piv))
    D = lambda d: np.array(S @ Vector(d))
    B.set('hips', S @ quat(c['hr']), piv - V(0, 0, .80))
    B.set('waist', B.R['hips'].slerp(S @ quat(c['cr']), .5))
    B.set('chest', S @ quat(c['cr']))
    hd = S @ quat(c['er'])
    B.set('neck', B.R['chest'].slerp(hd, .45))
    B.set('head', hd)
    for q in ('.L', '.R'):
        k = q[1].lower()
        x = c['f' + k]
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, W_(x[:3]), D(c['k' + k]), V(0, -1, 0))
        B.set('foot' + q, S @ quat((x[4], x[5], x[3])))
        near_ground = float(1 - smoothstep(x[2], .30, .42))
        B.turn('toe' + q, quat((-max(float(x[4]), 0) * near_ground, 0, 0)))
    ball_ = c['ball'] * (1 - c['bw'][0]) + B.at('chest', c['bc']) * c['bw'][0]
    c['ball'] = ball_
    for q in ('.L', '.R'):
        k = q[1].lower()
        g = 1 if q == '.L' else -1
        ad, up = AD * FLIP[q], AN * FLIP[q]
        T, pole = B.at('chest', c['a' + k]), np.array(B.R['chest'] @ Vector(c['p' + k]))
        RH = None
        if q == '.R':
            g1, g2, rg = (float(np.clip(c[n][0], 0, 1)) for n in ('g1', 'g2', 'rg'))
            if g1 + g2 > 0:
                rest = frame3(ad, up)
                sh = B.at('chest', HEAD['arm1.R'])
                ho = unit(c['ho'])
                fd = unit((ball_ - sh) - ho * ((ball_ - sh) @ ho))
                R1, T1 = Mq(frame3(fd, ho) @ rest.T), ball_ + ho * (BR + GRIP) - fd * .075
                fw = np.array(B.R['chest'] @ Vector((-.3, .9, .2)))
                R2, T2 = Mq(frame3((0, 0, 1), fw) @ rest.T), ball_ - V(0, 0, BR + .196) + unit(fw * (1, 1, 0)) * .0 + V(.036, 0, 0)
                a = max(g1, g2)
                T = T * (1 - a) + (T1 * g1 + T2 * g2) / (g1 + g2) * a
                RH = (R1.slerp(R2, g2 / (g1 + g2)), a)
            if rg > 0:
                T = T * (1 - rg) + np.asarray(c['rw']) * rg
        B.set('clav' + q, B.R['chest'])
        d = unit(np.array(B.R['chest'].inverted() @ Vector(T - np.array(B.X['clav' + q]))))
        B.turn('clav' + q, Quaternion().slerp(Vector(ad).rotation_difference(Vector(d)), .20))
        B.two('arm1' + q, 'arm2' + q, 'hand' + q, T, pole, V(0, 1, 0))
        tw, be, sw = c['t' + k] * (1, 1, 1 if q == '.L' else -1)
        own = B.R['arm2' + q] @ Quaternion(Vector(ad), math.radians(tw * g)) @ Quaternion(Vector((0, 1, 0)), math.radians(be * g)) @ Quaternion(Vector(up), math.radians(sw * g))
        B.set('hand' + q, own.slerp(RH[0], RH[1]) if RH else own)
        i = 0 if g > 0 else 1
        B.turn('fing' + q, Quaternion(Vector((0, 1, 0)), math.radians(c['fg'][i] * g)))
        B.turn('idx' + q, Quaternion(Vector((0, 1, 0)), math.radians(c['ix'][i] * g)))
        for n in ('ear1', 'ear2'):
            B.turn(n + q, quat((float(c['ea'][0]), 0, 0)))
        B.turn('band1' + q, Quaternion())
        B.turn('band2' + q, quat((0, 0, 6 * SWAY(f, 1 + g))))
    B.turn('tuft', Quaternion())
    up_, sw_, cu = c['ta']
    B.turn('tail1', quat((up_ + 1.5 * SWAY(f, 0), 0, sw_ + 2 * SWAY(f + 10, 0))), -APART)
    for k in range(2, 7):
        B.turn(f'tail{k}', quat((cu + 1.5 * SWAY(f, k), 0, sw_ * .4 + 2.4 * SWAY(f + 10, k))))
    B.set('ball', Quaternion(Vector((0, 0, 1)), math.radians(float(c['spin'][1]))) @ quat((float(c['spin'][0]), 0, 0)), ball_ - BALL0)
    return B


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


def tip(x, y, yaw, pitch):
    """Ankle goal for a foot whose heel is lifted by `pitch` while its toes stay where they are when it stands at x, y."""
    d = Vector((0, -.175, -.150))
    a = V(x, y, .150) + np.array(quat((0, 0, yaw)) @ d) - np.array(quat((pitch, 0, yaw)) @ d)
    return (*a, yaw, pitch, 0)


def air(hp, fl, fr):
    """Foot goals in the air, given from the hips."""
    return dict(hp=hp, fl=(*(np.add(hp, fl[:3])), *fl[3:]), fr=(*(np.add(hp, fr[:3])), *fr[3:]))


def drop(t, a, b, h):
    """A bounce from height a to height b in t = 0..1 with its top h above the line between them."""
    return a + (b - a) * t + 4 * h * t * (1 - t)


# ================================================================ idle

IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u_ = math.sin(2 * w), (1 - math.cos(2 * w)) / 2          # two soft bounces on the springs
    c['hp'] = c['hp'] + V(.010 * math.sin(w), 0, .030 * u_)
    c['cr'] = c['cr'] + V(-3 * u_, 0, 2 * math.sin(w))
    c['er'] = c['er'] + V(1.5 * u_, 3 * math.sin(w), 5 * math.sin(w + .5))
    c['fl'] = V(*tip(.165, .000, 12, 9 * u_))
    c['fr'] = V(*tip(-.165, .110, -14, 9 * u_))
    c['ball'] = c['ball'] + V(.006 * math.sin(w), 0, .026 * u_)
    c['spin'] = c['spin'] + V(0, 360 * 3 * f / IDLE)
    c['al'] = c['al'] + V(0, .012 * s, .010 * u_)
    return c


make('idle', IDLE, {}, breathe, loop=True)

# ================================================================ attack: dribble, coil, leap, dunk, hang from the rim

DUNK, HIT = 35, 36
low = dict(kl=(.35, -1, 0), kr=(-.35, -1, 0))
ATT = {
    4: dict(ball=(-.36, -.27, 1.10), g2=(0,), g1=(1,), ho=(-.1, .35, 1), ix=(70, 5), fg=(70, 10), hp=(0, .10, .575), er=(4, 4, -4)),
    8: dict(g1=(0,), ho=(0, .2, 1), ar=(-.33, -.24, .88), hp=(0, .10, .525), cr=(24, 0, -10), er=(6, 4, -4), tr=(0, 15, 0)),
    11: dict(g1=(1,), hp=(0, .10, .575), cr=(20, 0, -8)),
    14: dict(g1=(0,), hp=(0, .09, .505), cr=(27, 0, -12), er=(0, 3, 0), ar=(-.33, -.24, .86)),
    17: dict(g1=(1,), ho=(-.35, .4, 1), hp=(0, .09, .520), ball=(-.34, -.30, .72)),
    20: dict(hp=(0, .10, .405), hr=(40, 0, 0), cr=(48, 0, -10), er=(-6, 0, 2), ho=(-.6, .8, .5), bw=(1,), bc=(-.27, -.13, .92), al=(.34, .16, .88), pl=(.6, .9, 0), fg=(20, 5), ix=(20, 0),
             fl=tip(.165, 0, 10, 8), fr=tip(-.165, .06, -10, 8), ta=(-12, 0, -6), ea=(16,), **low),
    23: dict(**air((0, -.20, .800), (.150, .20, -.58, 6, 48, 0), (-.150, .26, -.58, -6, 48, 0)), hr=(18, 0, 0), cr=(8, 0, 0), er=(-26, 0, 0), al=(.26, -.30, 1.35), pl=(1, .2, -.4), ta=(-6, 0, 4), ea=(-12,)),
    27: dict(**air((0, -1.15, 1.72), (.150, .22, -.36, 4, 62, 0), (-.150, .34, -.42, -4, 70, 0)), hr=(26, 0, 0), cr=(-4, 0, -26), er=(-6, 0, 0), bw=(1,), bc=(-.36, -.10, 1.50), ho=(-.35, .85, -.35), al=(.24, -.36, 1.28), ta=(4, 0, 8)),
    33: dict(bw=(1,), bc=(-.26, -.12, 1.63), ho=(-.15, .75, .1)),
    31: dict(**air((0, -2.15, 2.02), (.160, .05, -.36, 4, 40, 0), (-.150, .30, -.36, -4, 66, 0)), hr=(16, 0, 0), cr=(-16, 0, -30), er=(14, 0, 0), bw=(1,), bc=(-.31, .02, 1.63), ho=(-.25, .75, -.55), al=(.26, -.34, 1.18), ta=(8, 0, 8), ea=(-8,)),
    DUNK: dict(**air((0, -2.80, 1.63), (.170, -.12, -.44, 8, 14, 0), (-.160, .10, -.48, -8, 34, 0)), hr=(20, 0, 0), cr=(38, 0, 26), er=(8, 0, 0), bw=(0,), ball=(0, -3.50, 2.10), ho=(.0, .3, 1), al=(.34, .16, 1.12), ta=(-6, 0, -6), ea=(14,)),
    HIT: dict(g1=(1,), ball=(0, -3.50, 1.62)),
    37: dict(g1=(0,), rg=(.4,), rw=(0, -3.20, 2.08), fg=(40, 60), ix=(40, 60), tr=(0, 40, 0)),
    39: dict(**air((.02, -2.92, 1.36), (.150, -.34, -.38, 8, -20, 0), (-.140, -.30, -.44, -8, -14, 0)), rg=(1,), rw=(0, -3.18, 2.08), hr=(-22, 0, 0), cr=(-10, 0, 14), er=(20, 0, 0), al=(.40, -.10, 1.10), ta=(-20, 0, -8), pr=(-.6, .5, -.9)),
    44: dict(**air((.02, -2.74, 1.38), (.150, .16, -.54, 8, 34, 0), (-.140, .22, -.52, -8, 38, 0)), rg=(1,), hr=(16, 0, 0), cr=(4, 0, 8), er=(16, 0, 0), al=(.42, -.02, 1.22), ta=(8, 0, 6)),
    47: dict(**air((0, -2.62, 1.02), (.165, .02, -.58, 10, 26, 0), (-.165, .06, -.58, -10, 26, 0)), rg=(0,), hr=(8, 0, 0), cr=(4, 0, 0), er=(10, 0, 0), ar=(-.38, -.10, 1.22), tr=(0, 0, 0), fg=(20, 20), ix=(20, 20)),
    50: dict(hp=(0, -2.52, .440), fl=(.165, -2.62, .150, 10, 0, 0), fr=(-.165, -2.56, .150, -10, 0, 0), hr=(32, 0, 0), cr=(36, 0, 0), er=(-6, 0, 0), al=(.42, .10, .98), ar=(-.42, .10, .98), ta=(-10, 0, -4), ea=(14,), **low),
    53: dict(**air((0, -2.30, .800), (.160, -.12, -.56, 8, 40, 0), (-.160, -.08, -.56, -8, 40, 0)), hr=(4, 0, 0), cr=(-4, 0, 0), er=(4, 0, 0), al=(.40, -.20, 1.22), ar=(-.40, -.20, 1.22), ta=(6, 0, 4)),
    57: dict(**air((0, -1.15, 1.28), (.160, -.18, -.34, 8, 0, 0), (-.160, -.14, -.34, -8, 0, 0)), hr=(-6, 0, 0), cr=(-2, 0, -6), er=(8, 0, -6), ta=(-10, 0, -4)),
    61: dict(**air((0, -.10, .800), (.165, -.08, -.60, 10, 10, 0), (-.165, .04, -.60, -12, 10, 0)), hr=(8, 0, 0), cr=(8, 0, -4), er=(2, 0, -2), ar=(-.36, -.22, 1.12), ta=(2, 0, 4), fg=(40, 60), ix=(40, 0)),
    64: dict(hp=(0, .10, .470), hr=(28, 0, 4), cr=(28, 0, -5), er=(-10, 2, 2), fl=(.165, 0, .150, 12, 0, 0), fr=(-.165, .11, .150, -14, 0, 0), ta=(-4, 0, -4), ea=(10,), g2=(0,), **low),
    68: dict(hp=(0, .10, .590), hr=(17, 0, 4), cr=(13, 0, -5), g2=(1,), ea=(-4,)),
}
ATT[62] = dict(g2=(0,))


def ball_attack(f, c):
    x0, x1 = V(-.36, -.27, 0), V(-.34, -.30, 0)
    sc = 0.0
    if 4 <= f <= 17:                           # two hard dribbles
        k = [(4, 1.10), (8, BR), (11, .82), (14, BR), (17, .72)]
        for (a, za), (b, zb) in zip(k, k[1:]):
            if a <= f <= b:
                t = (f - a) / (b - a)
                c['ball'] = x0 + (x1 - x0) * (f - 4) / 13 + V(0, 0, drop(t, za, zb, .05 if zb == BR else .06))
        sc = -(f - 4) * 9
    if HIT < f <= 68:                          # through the net, off the ground, and home with its owner
        k = [(HIT, V(0, -3.50, 1.62), 0), (38, V(0, -3.48, BR), 0), (50, V(-.30, -2.75, BR), 1.05), (61, V(-.42, -.95, BR), .95), (68, BALL0, .28)]
        for (a, p, _), (b, q, h) in zip(k, k[1:]):
            if a <= f <= b:
                t = (f - a) / (b - a)
                c['ball'] = p + (q - p) * t
                c['ball'][2] = drop(t, p[2], q[2], h)
        sc = 720 * (68 - f) / 30
    c['spin'] = V(sc, 360 * 3 * max(f - 66, 0) / IDLE)
    if f <= 4:
        c['spin'] = V(0, 360 * 3 * f / IDLE)
    if f == 76:
        c['spin'] = V(0, 0)
    return c


ez = lambda t, a, b: float(smoothstep(t, a, b))


def attack_fx(B):
    pos = lambda f: np.array(B[f].X['ball'])
    out = []

    def fire(f, t):
        d = pos(min(f + 1, HIT)) - pos(min(f + 1, HIT) - 1)
        return pos(f), Vector((0, -1, 0)).rotation_difference(Vector(unit(d))) @ Quaternion(Vector((0, 1, 0)), math.radians(f * 41)), (.6 + .32 * ez(f, 20, 26)) * ez(f, 18, 22)
    out.append(('fx_fire', 19, HIT, fire))
    size = lambda f: ez(f, 16, 21) * (1 - ez(f, 45, 49)) * (1 + .14 * math.exp(-((f - DUNK - 1) / 1.6) ** 2))
    dip = lambda f: V(0, 0, -.05 * math.exp(-((f - DUNK - 1) / 1.5) ** 2) - .025 * ez(f, 37, 39) * (1 - ez(f, 44, 46)))
    out.append(('fx_hoop', 16, 48, lambda f, t: (HOOP + dip(f), (0, 0, f * 4), size(f))))
    out.append(('fx_net', 16, 48, lambda f, t: (HOOP + dip(f), (0, 0, 9 * math.sin(f * .5)), size(f) * V(1 + .10 * math.exp(-((f - 36) / 1.2) ** 2), 1 + .10 * math.exp(-((f - 36) / 1.2) ** 2), 1 + .45 * math.exp(-((f - 37) / 1.6) ** 2)))))
    HP = V(0, -3.50, 1.05)
    out.append(('fx_burst', HIT, HIT + 11, lambda f, t: (HP, (0, 26 * t, 0), float(np.interp(f - HIT, (0, 1, 3, 6, 11), (.5, 1.0, 1.22, 1.05, .03))))))
    out.append(('fx_burst2', HIT, HIT + 8, lambda f, t: (HP + (0, .06, 0), (0, -28 * t, 0), float(np.interp(f - HIT, (0, 1, 3, 8), (.8, 1.3, 1.1, .03))))))
    out.append(('fx_crown', HIT, HIT + 13, lambda f, t: (V(0, -3.5, .02), (0, 0, 34 * t), float(np.interp(f - HIT, (0, 2, 5, 9, 13), (.35, .95, 1.08, .8, .03))) * V(1, 1, 1))))
    out.append(('fx_shock', HIT, HIT + 9, lambda f, t: (V(0, -3.5, .03), (0, 0, 0), (.4 + .95 * t ** .6) * (1 - ez(t, .65, 1)))))
    out.append(('fx_spark', HIT + 1, HIT + 14, lambda f, t: (HP + (0, 0, .25 * t - .6 * t * t), (0, 22 * t, 0), (.6 + 1.1 * t ** .6) * (1 - ez(t, .75, 1)))))
    out.append(('fx_gust', 22, 31, lambda f, t: (V(0, .02, .02), (0, 0, 60 * t), (.5 + .75 * t ** .5) * (1 - ez(t, .6, .98)) * (t < .92))))
    out.append(('fx_gust2', 49, 57, lambda f, t: (V(0, -2.56, .02), (0, 0, -60 * t), (.5 + .7 * t ** .5) * (1 - ez(t, .6, .98)) * (t < .92))))
    for n, a, y in (('fx_tap', 8, -.29),):
        out.append((n, a, a + 4, lambda f, t: (V(-.38, -.29, .02), (0, 0, 0), (.5 + .8 * t) * (1 - ez(t, .6, 1.0)))))
    for i, (a, b, bn, mid) in enumerate(ARCS):
        out.append((bn, b, b + 7, lambda f, t, mid=mid: (mid, (0, 0, 0), (1 - ez(t, .25, .85)) * (t < .7))))
    return out


def lay_arcs(B):
    """Six comet-shaped pieces of wind along the ball's way from the coil to the rim."""
    pos = lambda f: np.array(B[f].X['ball'])
    for i in range(6):
        a, b = 21 + 2 * i, 24 + 2 * i
        q = [pos(f) for f in range(a, min(b, DUNK) + 1)]
        mid = np.mean(q, 0)
        q = np.array(q)[::-1] - mid            # hot end at the ball
        for sx, w, z in ((0, .085, 0), (.13, .032, .06), (-.13, .032, -.05)):
            fxadd(tongue([p_ + (sx, 0, z) for p_ in q], w, (.92, .9, .0), (HOT, WARM, SKYF) if sx == 0 else (ICE, SKYF, DEEP), 10, 5, prof=(.2, .9, 1, .6, 0)), f'fx_arc{i}')
        ARCS.append((a, b, f'fx_arc{i}', mid))


def attack_effects(B):
    lay_arcs(B)
    return attack_fx(B)


make('attack', 76, ATT, ball_attack, fx=attack_effects, hit=HIT)

# ================================================================ defend: jump, and a backboard of light comes up

BRD = V(0, -.86, 1.34)
wall = dict(al=(.27, -.34, 1.42), ar=(-.27, -.34, 1.42), pl=(1, .2, -.4), pr=(-1, .2, -.4), tl=(0, -62, 0), tr=(0, -62, 0), fg=(-8, -8), ix=(-8, -8))
stand = dict(fl=(.20, -.06, .150, 14, 0, 0), fr=(-.20, .16, .150, -20, 0, 0), **low)
DEF = {
    3: dict(hp=(0, .10, .440), hr=(34, 0, 0), cr=(36, 0, 0), er=(-14, 0, 0), ball=(-.52, -.12, 1.50), g2=(0,), al=(.36, .12, .94), ar=(-.38, .06, .98), ta=(-8, 0, -4), ea=(12,), fg=(20, 20), ix=(20, 20)),
    6: dict(**air((0, .06, .800), (.160, .08, -.60, 8, 42, 0), (-.160, .14, -.60, -8, 42, 0)), hr=(6, 0, 0), cr=(0, 0, 0), er=(-12, 0, 0), al=(.26, -.20, 1.46), ar=(-.26, -.20, 1.46), pl=(1, .2, -.4), pr=(-1, .2, -.4), tl=(0, -40, 0), tr=(0, -40, 0), ta=(-8, 0, 7)),
    10: dict(**air((0, .02, 1.06), (.170, .14, -.42, 8, 40, 0), (-.170, .22, -.42, -8, 46, 0)), hr=(8, 0, 0), cr=(4, 0, 0), er=(-6, 0, 0), ea=(-10,), **wall),
    14: dict(**air((0, .04, .820), (.190, -.02, -.60, 12, 18, 0), (-.190, .14, -.60, -16, 18, 0)), hr=(8, 0, 0), cr=(6, 0, 0), er=(-8, 0, 0), **wall),
    17: dict(hp=(0, .10, .500), hr=(22, 0, 0), cr=(14, 0, 0), er=(-12, 0, 0), ta=(-10, 0, 7), ea=(6,), **stand, **wall),
    22: dict(hp=(0, .08, .560), hr=(16, 0, 0), cr=(10, 0, 0), er=(-8, 0, 0), ta=(-8, 0, 7), **stand, **wall),
    25: dict(hp=(0, .19, .470), hr=(12, 0, 0), cr=(-4, 0, 0), er=(4, 0, 0), ta=(14, 0, 8), ea=(24,), **stand, **wall),
    28: dict(hp=(0, .10, .540), hr=(18, 0, -14), cr=(10, 0, -34), er=(-6, 0, -4), ta=(6, 12, 4), ea=(4,), **stand, **{**wall, 'ar': (-.38, .02, 1.44), 'pr': (-.8, .8, 0)}),
    31: dict(hp=(0, .02, .560), hr=(24, 0, 16), cr=(20, 0, 34), er=(-10, 0, 4), ta=(4, -14, 2), ea=(-8,), **stand, **{**wall, 'ar': (-.02, -.40, 1.36), 'pr': (-1, .1, .2)}),
    37: dict(hp=(0, .07, .560), hr=(18, 0, 4), cr=(12, 0, 6), er=(-8, 0, 0), ta=(-8, 0, 7), **stand, **wall),
    43: dict(hp=(0, .08, .565), hr=(18, 0, 0), cr=(12, 0, 0), er=(-6, 0, 0), ta=(-8, 0, 7), **stand, **wall),
    49: dict(hp=(0, .10, .540), cr=(18, 0, -6), er=(4, 6, -10), al=(.30, -.18, 1.02), ar=(-.36, -.20, 1.02), pr=(-.6, .5, -.9), tl=(0, 10, 0), tr=(0, 0, 0), g2=(0,), fg=(50, 70), ix=(50, 0)),
    54: dict(g2=(1,), hp=(0, .10, .545)),
}


def ball_defend(f, c):
    """Let go, it bounces by itself beside its owner until the finger is free again."""
    k = [(3, V(-.52, -.12, 1.50), 0), (10, V(-.66, -.02, BR), .12), (24, V(-.72, .06, BR), .95), (36, V(-.68, .02, BR), .70), (45, V(-.60, -.06, BR), .42), (54, BALL0, .32)]
    for (a, p, _), (b, q, h) in zip(k, k[1:]):
        if a <= f <= b:
            t = (f - a) / (b - a)
            c['ball'] = p + (q - p) * t
            c['ball'][2] = drop(t, p[2], q[2], h)
    c['spin'] = V(0, 360 * 3 * (f if f <= 40 else f + 18) / IDLE)
    if f == 62:
        c['spin'] = V(0, 0)
    return c


def defend_fx(B):
    kick = lambda f: math.exp(-((f - 25.5) / 1.6) ** 2)
    size = lambda f, a, b: ez(f, a, a + 4) * (1 - ez(f, b, b + 5))
    back = lambda f: V(0, .13 * kick(f) - .10 * math.exp(-((f - 31) / 2) ** 2), 0)
    return [('fx_board', 8, 47, lambda f, t: (BRD + back(f), (-5 - 5 * kick(f), 0, 0), size(f, 7, 42) * V(1, 1, 1) * (1 + .05 * kick(f)) * V(1, 1, .3 + .7 * ez(f, 8, 12)))),
            ('fx_goal', 11, 46, lambda f, t: (BRD + back(f), (-5 - 5 * kick(f), 0, 0), size(f, 10, 41))),
            ('fx_star', 24, 28, lambda f, t: (BRD + (0, -.10, .05), (0, 0, 0), (.7, 1.3, 1.15, .8, .3)[f - 24])),
            ('fx_wave', 24, 33, lambda f, t: (BRD + back(f) + (0, -.05, .05), (0, 0, 0), (.35 + .85 * t) * (1 - ez(t, .7, 1)))),
            ('fx_spark', 25, 35, lambda f, t: (BRD + (0, -.15, .05 - .3 * t * t), (0, 20 * t, 0), (.4 + .55 * t ** .6) * (1 - ez(t, .7, 1)))),
            ('fx_gust', 5, 13, lambda f, t: (V(0, .06, .02), (0, 0, 60 * t), (.45 + .6 * t ** .5) * (1 - ez(t, .6, .98)) * (t < .92))),
            ('fx_gust2', 16, 23, lambda f, t: (V(0, .06, .02), (0, 0, -60 * t), (.45 + .55 * t ** .5) * (1 - ez(t, .6, .98)) * (t < .92)))]


make('defend', 62, DEF, ball_defend, fx=defend_fx, guard=(12, 42))

# ================================================================ summon: bowed over the ball; then the springs let go, and the ball is driven into the ground

SLAM, SPT = 38, V(-.16, -.74, 0)
bowed = dict(hp=(0, .10, .400), hr=(40, 0, 0), cr=(50, 0, -8), er=(44, 0, 0), g2=(0,), g1=(1,), ho=(-.6, .8, .5), bw=(1,), bc=(-.27, -.13, .92), al=(.34, .16, .88), pl=(.6, .9, 0), fg=(20, 5), ix=(20, 0),
             fl=tip(.165, 0, 10, 8), fr=tip(-.165, .06, -10, 8), ta=(-12, 0, -6), ea=(24,), **low)
SUM = {
    0: bowed,
    11: {**bowed, 'hp': (0, .10, .415)},
    17: {**bowed, 'er': (-10, 0, 0), 'ea': (-10,), 'hp': (0, .10, .420)},
    21: {**bowed, 'er': (-8, 0, 0), 'ea': (12,), 'hp': (0, .10, .370)},
    25: dict(**air((0, .06, .920), (.150, .16, -.60, 6, 52, 0), (-.150, .22, -.60, -6, 52, 0)), hr=(10, 0, 0), cr=(0, 0, 0), er=(-20, 0, 0), al=(.26, -.30, 1.35), pl=(1, .2, -.4), ta=(-6, 0, 4), ea=(-14,)),
    31: dict(**air((0, .04, 1.50), (.160, .18, -.36, 4, 60, 0), (-.150, .34, -.40, -4, 70, 0)), hr=(12, 0, 0), cr=(-16, 0, -28), er=(12, 0, 0), bc=(-.31, .02, 1.63), ho=(-.25, .75, -.55), bw=(1,), g1=(1,), al=(.26, -.34, 1.18), ta=(8, 0, 8), ea=(-8,)),
    35: dict(**air((0, .06, 1.08), (.170, -.06, -.50, 8, 20, 0), (-.160, .12, -.54, -8, 34, 0)), hr=(18, 0, 0), cr=(30, 0, 22), er=(2, 0, 0), bw=(0,), ball=(-.14, -.62, 1.46), ho=(0, .3, 1), g1=(1,), al=(.36, .16, 1.12), ta=(-6, 0, -6), ea=(14,)),
    36: dict(g1=(0,)),
    39: dict(hp=(0, .10, .420), hr=(34, 0, 0), cr=(38, 0, 6), er=(-22, 0, 0), fl=(.165, 0, .150, 12, 0, 0), fr=(-.165, .11, .150, -14, 0, 0), al=(.42, .10, .98), ar=(-.44, -.10, .84), tr=(0, 30, 0), ta=(-10, 0, -4), ea=(16,), fg=(20, 20), ix=(20, 20), **low),
    45: dict(hp=(0, .10, .590), hr=(14, 0, 4), cr=(6, 0, -5), er=(-14, 0, 2), al=(.36, -.10, 1.02), ar=(-.38, -.20, 1.04), tr=(0, 0, 0), g2=(0,), ea=(-10,), ta=(-6, 0, 6)),
    51: dict(hp=(0, .10, .535), hr=(22, 0, 4), cr=(19, 0, -5), er=(-10, 2, 3), g2=(1,), g1=(0,), bw=(0,), ho=(0, .2, 1), ea=(4,)),
}


def ball_summon(f, c):
    k = [(35, V(-.14, -.62, 1.46), 0), (SLAM, SPT + V(0, 0, BR), 0), (51, BALL0, .42)]
    for (a, p, _), (b, q, h) in zip(k, k[1:]):
        if a <= f <= b:
            t = (f - a) / (b - a)
            c['ball'] = p + (q - p) * t
            c['ball'][2] = drop(t, p[2], q[2], h)
    c['spin'] = V(720 * max(51 - max(f, 35), 0) / 16, 360 * 3 * min(f - 60, 0) / IDLE)
    return c


def summon_fx(B):
    return [('fx_gust', 22, 31, lambda f, t: (V(0, .08, .02), (0, 0, 60 * t), (.55 + .85 * t ** .5) * (1 - ez(t, .6, .98)) * (t < .92))),
            ('fx_crown', SLAM, SLAM + 13, lambda f, t: (SPT + V(0, 0, .02), (0, 0, 34 * t), float(np.interp(f - SLAM, (0, 2, 5, 9, 13), (.30, .80, .92, .65, .03))))),
            ('fx_shock', SLAM, SLAM + 9, lambda f, t: (SPT + V(0, 0, .03), (0, 0, 0), (.4 + 1.05 * t ** .6) * (1 - ez(t, .65, 1)))),
            ('fx_spark', SLAM + 1, SLAM + 14, lambda f, t: (SPT + V(0, 0, .35 + .3 * t - .5 * t * t), (0, 22 * t, 0), (.5 + .7 * t ** .6) * (1 - ez(t, .75, 1)))),
            ('fx_gust2', SLAM, SLAM + 8, lambda f, t: (V(0, .06, .02), (0, 0, -60 * t), (.5 + .7 * t ** .5) * (1 - ez(t, .6, .98)) * (t < .92)))]


def settle(f, c, L):
    """The last frames run into the first breath of the idle clip, so that nothing jumps."""
    b, w = breathe(0, dict(c)), float(smoothstep(f, L - 10, L))
    return {k: c[k] + (np.asarray(b[k], float) - c[k]) * w for k in c}


make('summon', 60, SUM, lambda f, c: settle(f, ball_summon(f, c), 60), fx=summon_fx)

CARD = dict(clip='attack', frame=32, yaw=-28, pitch=-14, zoom=.86, shift=(.125, .0))

if __name__ == '__main__':
    m.finish(card=CARD)
