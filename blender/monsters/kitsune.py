"""Kitsune Nine, Wildfire Forward: a nimble fox football striker, the small monster of the Sports deck.

The kit is laid on the body: `Cast` drops flat shapes (numbers, flames, crests, eyes) onto a surface along a direction.
Each clip says where hips, feet, hands and ball are; `solve` finds the limbs, and tails, ears and hair trail on springs.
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

FUR, FUR2, FUR3 = '#f68a24', '#ffa844', '#d2540e'          # main, light, deep
CREAM, CREAM2 = '#fff1d8', '#f3cf9c'
SOCK, SOCK2 = '#4a1d1c', '#74302a'                           # the fox's own dark paws and ear tips
KIT, KIT2, KIT3 = '#f0660e', '#ff9234', '#b8450a'            # the team orange: every Sports kit is orange, white and one dark trim
WHITE, WHITE2 = '#f7f6f4', '#cfd4e2'
INK, INK2 = '#221a2e', '#3d3350'
GOLD, GOLD2 = '#ffc72e', '#e0900f'
FIRE = 'glow:#ff9a2a'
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

m = Monster('kitsune', 'Kitsune Nine, Wildfire Forward', deck='Sports', attribute='FIRE', type='Beast-Warrior', level=4,
            atk=1700, defense=1200, accent='#ff8a2a', range='ranged',
            lore='It has worn the number nine for three hundred seasons, one for every tail it means to earn. '
                 'No goalkeeper has ever saved its volley, and only a few have been found.')

# ================================================================ skeleton

DROP = math.radians(40)                      # how far the arms hang in the pose they are modelled in
AD, AN = V(math.cos(DROP), 0, -math.sin(DROP)), V(math.sin(DROP), 0, math.cos(DROP))   # along the arm, and its upper side
SH = V(.165, .0, 1.055)
UA, FA = .205, .195
ap = lambda x, y=0., z=0.: SH + AD * x + V(0, y, 0) + AN * z
HC = V(0, -.02, 1.375)
BR = .15                                     # the ball
BALL0 = V(-.15, -.31, BR)

m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .66), (0, 0, .77), 'root')
m.bone('waist', (0, 0, .77), (0, 0, .90), 'hips')
m.bone('chest', (0, 0, .90), (0, 0, 1.10), 'waist')
m.bone('neck', (0, .0, 1.10), (0, -.01, 1.18), 'chest')
m.bone('head', (0, -.01, 1.18), (0, -.01, 1.5), 'neck')
m.bone('clav.L', (.05, 0, 1.055), tuple(SH), 'chest')
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(UA + FA)), 'arm1.L')
m.bone('hand.L', tuple(ap(UA + FA)), tuple(ap(UA + FA + .075)), 'arm2.L')
m.bone('fing.L', tuple(ap(UA + FA + .085)), tuple(ap(UA + FA + .17)), 'hand.L')
m.bone('leg1.L', (.095, 0, .66), (.105, -.012, .39), 'hips')
m.bone('leg2.L', (.105, -.012, .39), (.105, .01, .125), 'leg1.L')
m.bone('foot.L', (.105, .01, .125), (.105, -.17, .05), 'leg2.L')
m.bone('ear1.L', (.115, .0, 1.50), (.165, .01, 1.64), 'head')
m.bone('ear2.L', (.165, .01, 1.64), (.215, .01, 1.82), 'ear1.L')
m.bone('cheek.L', (.16, -.02, 1.33), (.30, .02, 1.28), 'head')
m.mirror_bones()
m.bone('hair1', (0, -.12, 1.54), (0, -.02, 1.64), 'head')
m.bone('hair2', (0, -.02, 1.64), (0, .16, 1.68), 'hair1')
m.bone('nape', (0, .17, 1.40), (0, .27, 1.22), 'head')
m.bone('bib', (0, -.10, 1.10), (0, -.15, .98), 'chest')
m.bone('ball', tuple(BALL0), tuple(BALL0 + V(0, 0, .15)), 'root')

# The three tails share one curve; the outer two lean out like a fan.
TP = np.array([(0, .06, .73), (0, .20, .69), (0, .40, .72), (0, .57, .88), (0, .65, 1.10), (0, .66, 1.32), (0, .74, 1.52)])
TR = V(.036, .048, .088, .130, .135, .105, .055)
TAILS = []


def lean(p, a):
    """Swing the tail curve about the line that runs back from its root."""
    q, a = p - TP[0], math.radians(a)
    c, s = math.cos(a), math.sin(a)
    k = 1 + .0 * abs(s)
    return TP[0] + np.stack([q[:, 0] * c + q[:, 2] * s, q[:, 1] * k, -q[:, 0] * s + q[:, 2] * c + abs(s) * .10 * q[:, 1]], 1)


# Each is modelled apart, so that they bake no shadow on each other; the pose brings their roots back to the body.
APART = [V(0, 1.0, .5), V(1.0, .5, 0), V(-1.0, .5, 0)]
for i, a in enumerate((0, 62, -62)):
    pts = lean(TP * (1, 1, 1), a)
    pts = pts + APART[i]
    TAILS.append((pts, m.chain(f'tail{i}_', [tuple(p) for p in pts], 'hips')))

FX = ['fx_fire', 'fx_trail', 'fx_trail2', 'fx_swirl', 'fx_kick', 'fx_flash', 'fx_burst', 'fx_burst2', 'fx_shock', 'fx_ember',
      'fx_ring', 'fx_ring2', 'fx_petal', 'fx_ground', 'fx_pop']
# Effects are modelled round P0, far behind the body, or they would throw shadow on it while the textures bake.
# The stance brings their bones back to HOME, inside the body.
HOME, P0 = V(0, 0, .5), V(0, 9, .5)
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


def pelt(at, s0, cut, points, depth, col, rows=12, sides=40, lift=.10, turn=0.0):
    """One smooth coat of fur round a limb or tail, from s0 to an even border of `points` flame points at `cut`.
    The rows of the mesh follow the border, so its edge is one clean line; its lip stands a little proud.
    at(s, angle, k) -> point at k times the radius; col(s) -> colours."""
    an = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    b = cut + depth * (1 - 2 * np.abs(np.sin((an + turn) * points / 2)) ** .85)
    rows_, cols = [], []

    def row(q, k):
        rows_.append(np.array([at(x, a, k) for x, a in zip(q, an)]))
        cols.append(col(q))
    for u in np.linspace(0, 1, rows) ** .85:
        row(s0 + (b - s0) * u, 1 + lift * float(smoothstep(u, .25, .85)) * (1 - .45 * float(smoothstep(u, .88, 1))))
    d = (cut - s0) * .012
    row(b + d * .3, 1 + lift * .1)
    row(b - d * 3, .90)
    g = _stitch(rows_, False, 180)
    vol = sum(np.dot(g.v[q[0]] - g.v.mean(0), np.cross(g.v[q[1]] - g.v[q[0]], g.v[q[2]] - g.v[q[0]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    g.col[:, :3] = np.vstack(cols)
    return tidy(g)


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


def mark(S, c, r, badge=KIT, rim=WHITE, fl=WHITE, h=.004, mat='cloth'):
    """The team mark: a ball with a flame for a tail, flying across a round badge."""
    c = V(*c)
    out = [patch(circle(r * 1.18, c, 22), S, h, .03, col=rim, mat=mat), patch(circle(r, c, 22), S, h + .003, .03, col=badge, mat=mat)]
    o = flame2(1.0 * r, 1.45 * r) + (0, -.70 * r)
    q = math.radians(-38)
    o = np.stack([o[:, 0] * math.cos(q) - o[:, 1] * math.sin(q), o[:, 0] * math.sin(q) + o[:, 1] * math.cos(q)], 1)
    out.append(patch(o + c, S, h + .006, .02, col=fl, mat=mat))
    b = V(math.sin(-q), -math.cos(q)) * (.26 * r) * (-1, 1)
    out.append(patch(circle(.24 * r, c + b, 12), S, h + .009, .02, col=badge, mat=mat))
    return out


NINE = V((.02, .25), (.02, .13), (.14, 0), (.51, 0), (.65, .14), (.65, .86), (.51, 1), (.14, 1), (0, .86), (0, .50), (.13, .37),
         (.41, .37), (.41, .23), (.38, .20), (.26, .20), (.23, .25)) - (.325, .5)
NINE_H = V((.24, .60), (.24, .77), (.27, .80), (.38, .80), (.41, .77), (.41, .60), (.38, .57), (.27, .57)) - (.325, .5)


def nine(S, c, H, col=KIT, edge=INK, h=.004, rim=.010, st=.030):
    o, q = NINE * H + c, NINE_H * H + c
    return [patch(grow(o, rim), S, h, st, col=edge, hole=grow(q, -rim)), patch(o, S, h + .004, st, col=col, hole=q)]


# ================================================================ jersey

BODY = ['hips', 'waist', 'chest', 'clav.L', 'clav.R', 'arm1.L', 'arm1.R']
torso = tube([(0, .0, .665), (0, 0, .72), (0, 0, .80), (0, 0, .90), (0, .0, 1.0), (0, .0, 1.075), (0, 0, 1.125)],
             [(.168, .135), (.155, .126), (.136, .110), (.146, .116), (.162, .122), (.140, .105), (.085, .08)], sides=40, res=5, cap='flat')
sl = [tube([V(q * .06, 0, 1.05), V(q, 1, 1) * SH, V(q, 1, 1) * ap(.075), V(q, 1, 1) * ap(.135)], [.075, .083, .083, .092], sides=28, res=5, cap='flat')
      for q in (1, -1)]
jersey = fuse([torso, *sl], voxel=.0168, smooth=6, tris=12000)
RAG = lambda z: .062 + (1.125 - z) * .60       # the seam between white body and orange sleeves


def jersey_col(v, n):
    d = np.abs(v[:, 0]) - RAG(v[:, 2])
    return smoothstep(d, -.005, .005) * (v[:, 2] > .9)


jersey.grad(WHITE2, WHITE, 'z', .62, .86).use('cloth').surface('smooth')
jersey.tint(KIT3, lambda v, n: smoothstep(n[:, 2], -.75, -.95) * .6)
jersey.tint(KIT, lambda v, n: smoothstep(v[:, 2], .708, .696))
crisp(jersey, lambda v: np.abs(v[:, 0]) - RAG(v[:, 2]), KIT, .012)
J = Cast(jersey)
kit = []
for sy in (-1, 1):                             # piping on the raglan seams
    for q in (1, -1):
        P = [J.hit((q * RAG(z), 0, z), (0, -sy, 0)) for z in np.linspace(1.118, .952, 7)]
        kit.append(bead([p + n * .002 for p, n in P], .0085, INK))
for q in (1, -1):                              # sleeve cuffs
    for x, w, c in ((.139, .030, WHITE), (.112, .012, WHITE)):
        P = [ap(x) + (V(0, 1, 0) * math.cos(a) + AN * math.sin(a)) * .06 for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
        P = [J.near(p, 0.0) for p in P] if x < .13 else [ap(x) + (V(0, 1, 0) * math.cos(a) + AN * math.sin(a)) * .090 for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
        g = hoop(np.array(P) * (q, 1, 1), w, .007, c)
        kit.append(g)
P = [(math.sin(a) * .170, math.cos(a) * .137, .668) for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
kit.append(hoop(P, .024, .008, KIT))


def wrap(uv, h=0.0):
    """Around the waist: u is the distance along the hem from the middle of the front, v the height."""
    uv = np.atleast_2d(uv)
    h = np.broadcast_to(h, len(uv))
    out = []
    for (a, z), q in zip(uv, h):
        d = V(math.sin(a / .15), -math.cos(a / .15), 0)
        x, n = J.hit(V(0, 0, z) + d * .0, -d, .8)
        out.append(x + n * q)
    return np.array(out)


C = 2 * math.pi * .15
for i in range(9):                             # nine flames lick up from the hem
    big = i % 3 == 0
    o = flame2(C / 9 * 1.36, .150 if big else .115 if i % 3 == 1 else .098) + (C / 9 * i + .004, .672)
    kit.append(patch(o, wrap, .0035 + .0008 * (i % 3), .032, col=KIT))
front, back = J.plane((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), J.plane((0, 0, 0), (-1, 0, 0), (0, 0, 1), (0, -1, 0))
kit += nine(back, (0, .945), .232)
kit += nine(front, (0, .905), .125, rim=.007)
kit += mark(front, (.082, 1.005), .027)
for q in (1, -1):                              # and a nine on each shoulder, for the view from above
    sl_ = J.plane(ap(.052) * (q, 1, 1), (0, q, 0), tuple(-AD * (q, 1, 1)), tuple(-AN * (q, 1, 1)))
    kit += nine(sl_, (0, -.004), .092, col=WHITE, edge=KIT3, rim=.007, st=.022)
P = [(math.sin(a) * .094, -math.cos(a) * .088, 1.124 - .012 * math.cos(a)) for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
kit.append(hoop(P, .034, .011, WHITE))
kit.append(hoop([(x * 1.06, y * 1.06, z - .02) for x, y, z in P], .010, .009, INK))
m.add(jersey, bones=BODY, power=5)
for g in kit:
    m.add(g, bones=BODY, power=5)

# Captain's armband, on the left sleeve's end where it can be seen from above.
P = [ap(.172) + (V(0, 1, 0) * math.cos(a) + AN * math.sin(a)) * .064 for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
band = hoop(P, .046, .010, GOLD)
m.add(band, 'arm1.L')
for d in (.025, -.025):
    m.add(hoop([p + AD * d for p in P], .008, .012, INK), 'arm1.L')
BD = Cast(band)
bS = BD.plane(ap(.172), (0, 1, 0), tuple(-AD), tuple(-AN))
o = [(math.cos(a) * .015, math.sin(a) * .015) for a in np.radians(np.linspace(50, 310, 12))]
cc = np.vstack([o, np.array(o)[::-1] * .5])
m.add(patch(cc, bS, .003, .01, .001, col=INK), 'arm1.L')

# ================================================================ shorts

LEGS = ['hips', 'leg1.L', 'leg1.R']
pel = tube([(0, 0, .755), (0, 0, .69), (0, 0, .62), (0, 0, .575)], [(.128, .104), (.142, .115), (.148, .120), (.10, .10)], sides=36, res=5)
lg = [tube([(q * .080, 0, .66), (q * .092, -.004, .58), (q * .102, -.008, .50), (q * .106, -.010, .462)], [.088, .094, .100, .105], sides=30, res=5, cap='flat') for q in (1, -1)]
shorts = fuse([pel, *lg], voxel=.0185, smooth=4, tris=6000).grad(KIT3, KIT, 'z', .46, .60).use('cloth').surface('smooth')
shorts.tint('#6e2a06', lambda v, n: smoothstep(n[:, 2], -.7, -.95))
H = Cast(shorts)
trim = []
for q in (1, -1):
    P = [(q * .106 + math.cos(a) * .106, -.010 + math.sin(a) * .106, .470) for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
    trim.append(hoop(P, .024, .007, WHITE))
    S = H.plane((0, 0, 0), (0, -1, 0), (0, 0, 1), (-q, 0, 0))
    trim.append(patch(rounded([(-.030, .482), (.036, .482), (.030, .56), (.016, .64), (-.012, .64), (-.026, .56)], 3), S, .004, .02, col=WHITE))
    trim.append(patch(flame2(.040, .115, .0) + (.002, .490), S, .008, .02, col=KIT))
trim += mark(H.plane((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), (-.110, .545), .027, badge=WHITE, rim=INK, fl=KIT)
m.add(shorts, bones=LEGS, power=5)
for g in trim:
    m.add(g, bones=LEGS, power=5)

# ================================================================ legs: fur, sock, shin guard, boot

thigh = tube([(.098, -.004, .56), (.105, -.012, .46), (.106, -.016, .39), (.106, -.004, .33)], [.070, .062, .056, .056], sides=18, res=4)
m.add(tidy(thigh.grad(FUR2, FUR, 'z', .36, .46)), bones=['leg1.L', 'leg2.L'], power=5, mirror=True)
sock = tube([(.106, -.004, .345), (.107, .004, .29), (.107, .010, .22), (.106, .010, .15), (.105, .005, .10)], [.062, .066, .060, .050, .052], sides=22, res=4, cap='round')
sock.grad(KIT3, KIT, 'z', .12, .30).use('cloth').surface('smooth')
m.add(sock, 'leg2.L', mirror=True)
SK = Cast(sock)
for z, w, r, c in ((.338, .036, .066, WHITE), (.292, .013, .0672, WHITE), (.150, .013, .0515, WHITE)):
    P = [(.106 + math.cos(a) * r, (.006 if z < .3 else 0) + math.sin(a) * r, z) for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
    m.add(hoop(P, w, .008, c), 'leg2.L', mirror=True)


def guard(uv, h=0.0):
    """Shin guard: u in degrees round the shin from the front, v the height."""
    uv = np.atleast_2d(uv)
    h = np.broadcast_to(h, len(uv))
    r = .070 + .010 * np.sin(np.pi * np.clip((uv[:, 1] - .145) / .165, 0, 1)) + h
    a = np.radians(uv[:, 0] * 1000)
    return np.stack([.107 + np.sin(a) * r, .004 - np.cos(a) * r * 1.06, uv[:, 1]], 1)


go = rounded([(-.056, .285), (0, .312), (.056, .285), (.060, .22), (.040, .165), (0, .148), (-.040, .165), (-.060, .22)], 3)
m.add(patch(grow(go, .006), guard, .004, .035, .003, col=GOLD, mat='metal'), 'leg2.L', mirror=True)
m.add(patch(go, guard, .011, .02, .004, col=WHITE, mat='bone'), 'leg2.L', mirror=True)
m.add(patch(flame2(.052, .105) + (0, .168), guard, .015, .02, .002, col=KIT), 'leg2.L', mirror=True)
m.add(patch(flame2(.026, .058) + (.001, .176), guard, .018, .02, .002, col=GOLD), 'leg2.L', mirror=True)

FX0 = .106
boot = fuse([ball((.054, .058, .050)).move(FX0, .030, .080), ball((.060, .085, .046)).move(FX0, -.075, .070), ball((.055, .062, .036)).move(FX0, -.140, .062),
             tube([(FX0, .012, .155), (FX0, .008, .11), (FX0, -.02, .075)], [.059, .057, .05], sides=24, cap='flat')], voxel=.011, smooth=5, tris=2300)
boot.v[:, 2] = np.maximum(boot.v[:, 2], .036)
boot.grad(INK, INK2, 'z', .04, .13).use('bone').surface('smooth')
m.add(boot, 'foot.L', mirror=True)
B = Cast(boot)
for q in (1, -1):
    S = B.plane((FX0, 0, 0), (0, -1, 0), (0, 0, 1), (-q, 0, 0))
    for a, (x, w, h) in enumerate(((.004, .048, .088), (.060, .044, .062))):
        o = flame2(w, h) * (1, 1)
        o = np.stack([o[:, 0] - o[:, 1] * .55, o[:, 1]], 1)
        m.add(patch(o + (x, .046), S, .003 + a * .001, .02, .002, col=(GOLD, '#ff8a1c', KIT2)[a], mat='bone'), 'foot.L', mirror=True)
sol = np.array([(.0, .092), (.036, .078), (.050, .03), (.044, -.03), (.060, -.085), (.056, -.150), (.028, -.200), (-.004, -.208), (-.036, -.192), (-.054, -.140), (-.052, -.08),
                (-.042, -.03), (-.050, .03), (-.036, .078)])
sol = ccw(rounded(sol, 3))
sole = _stitch([np.column_stack([grow(sol, d), np.full(len(sol), z)]) for d, z in ((-.022, -.011), (-.006, -.011), (.001, -.006), (.002, .003), (-.003, .010), (-.014, .012))], True, 180)
sole = tidy(sole.move(FX0, 0, .036).paint(WHITE).use('bone'))
m.add(sole, 'foot.L', mirror=True)
for x, y in ((.026, .055), (-.026, .055), (.036, -.085), (-.032, -.085), (.026, -.150), (-.024, -.150)):
    m.add(tidy(tube([(FX0 + x, y, .03), (FX0 + x, y, .0)], [.015, .010], sides=12, cap='flat', sharp=40).paint(GOLD).use('metal')), 'foot.L', mirror=True)
T = B.plane((FX0, 0, 0), (1, 0, 0), (0, -1, 0), (0, 0, -1))
for y in (.052, .078, .104):
    P = T([(-.030, y), (-.012, y + .004), (.012, y + .004), (.030, y)], .004)
    m.add(bead(P, .0078, WHITE), 'foot.L', mirror=True)
P = [(FX0 + math.cos(a) * .059, .010 + math.sin(a) * .059, .155) for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
m.add(hoop(P, .018, .008, GOLD), 'foot.L', mirror=True)

# ================================================================ arms and hands

arm = tube([ap(.05), ap(.14), ap(UA), ap(.30), ap(.375)], [.050, .050, .047, .049, .042], sides=18, res=4)
ax = (arm.v - SH) @ AD
arm.col[:, :3] = mix(FUR2, FUR, smoothstep(ax, .12, .30))
m.add(tidy(arm), bones=['arm1.L', 'arm2.L'], power=5, mirror=True)
# Dark glove of fur: a cuff of locks pointing up the arm.
arm_r = lambda x: np.interp(x, (.20, .26, .30, .34, .385, .43), (.0485, .0510, .0525, .0530, .0480, .0420))
glove = pelt(lambda x, a, k: ap(x) + (V(0, 1, 0) * math.cos(a) + AN * math.sin(a)) * arm_r(x) * k, .43, .268, 4, -.030,
             lambda q: np.tile(rgb(SOCK)[:3], (len(q), 1)), 10, 32, .09, math.pi / 2)
m.add(glove, 'arm2.L', mirror=True)
W = UA + FA
hand = [ball((.052, .046, .034), 20, 14)]
hand[0].v = np.array([ap(W + .045 + p[0], p[1], p[2]) for p in hand[0].v])
hand.append(tube([ap(W - .01), ap(W + .04)], [.038, .040], sides=16))
for j, (y, L, sp) in enumerate(((-.031, .072, -.010), (.0, .082, 0), (.030, .070, .010))):
    hand.append(tube([ap(W + .06, y, 0), ap(W + .09, y + sp * .6, .002), ap(W + .09 + L * .5, y + sp, -.006), ap(W + .09 + L, y + sp * 1.2, -.022)], [.021, .022, .021, .017], sides=14))
hand.append(tube([ap(W + .025, -.030, -.004), ap(W + .050, -.060, -.012), ap(W + .085, -.076, -.022)], [.021, .020, .016], sides=14))
hand = fuse(hand, voxel=.0085, smooth=5, tris=2000)
hand.paint(SOCK).tint(SOCK2, lambda v, n: smoothstep(n @ AN, .3, 1) * .8)
hand.tint('#e08a78', lambda v, n: smoothstep(-(n @ AN), .75, .9) * smoothstep(np.abs((v - SH) @ AD - W - .05), .036, .028) * (np.abs(v[:, 1]) < .03))
m.add(tidy(hand), bones=['hand.L', 'fing.L'], power=6, mirror=True)

# ================================================================ head


def hp(x, y, z):
    return HC + V(x, y, z)


neck = tube([(0, .0, 1.06), (0, -.002, 1.14), (0, -.01, 1.24)], [.066, .064, .080], sides=20, res=5).paint(FUR)
neck.tint(CREAM, lambda v, n: smoothstep(-n[:, 1], .1, .4))
m.add(tidy(neck), bones=['chest', 'neck', 'head'], power=4)
skull = fuse([ball((.205, .200, .182), 40, 26).move(*hp(0, .015, .02)),
              ball((.115, .125, .100), 28, 18).move(*hp(.105, -.055, -.062)), ball((.115, .125, .100), 28, 18).move(*hp(-.105, -.055, -.062)),
              tube([hp(0, -.08, -.050), hp(0, -.20, -.062), hp(0, -.275, -.056), hp(0, -.305, -.054)], [(.125, .095), (.084, .066), (.052, .046), (.032, .031)], sides=28, res=6),
              tube([hp(0, -.08, -.115), hp(0, -.20, -.108), hp(0, -.255, -.100)], [.07, .046, .028], sides=20, res=5)],
             voxel=.0138, smooth=6, tris=17000)


def face_line(v):
    """Positive on the cream mask: cheeks, muzzle sides and chin; the orange runs down the bridge of the nose."""
    x, y, z = np.abs(v[:, 0]), v[:, 1] - HC[1], v[:, 2] - HC[2]
    top = -.034 + .30 * np.clip(x - .07, 0, .1) - .9 * np.clip(y + .05, 0, 1)
    fr = smoothstep(-y, .165, .235)
    w = .040 - .06 * np.clip(-y - .17, 0, .2)
    top = top + fr * (.09 * smoothstep(x - w, -.012, .012) - .035)
    return np.maximum(top, np.where(y < -.2, -.046, -1)) - z


skull.grad(FUR, FUR2, 'z', HC[2] - .05, HC[2] + .2)
crisp(skull, face_line, CREAM, .010)
m.add(tidy(skull), 'head')
F = Cast(skull)
S = F.plane(HC, (1, 0, 0), (0, 0, 1), (0, 1, 0))
nose = ball((.034, .026, .024), 20, 14).move(*hp(0, -.322, -.036)).paint(INK).use('gem').surface('smooth')
nose.v[:, 0] *= 1 + (nose.v[:, 2] - HC[2] + .036) * 9
m.add(nose, 'head')

for q in (1, -1):
    E = F.plane(HC + V(q * .092, 0, .026), (q, 0, 0), (0, 0, 1), (-q * .25, 1, 0))
    eye = rounded([(-.036, -.022), (-.008, -.042), (.026, -.036), (.044, -.006), (.050, .032), (.020, .024), (-.014, .012), (-.044, .002)], 4)
    lin = rounded([(-.042, -.028), (-.008, -.050), (.032, -.044), (.052, -.010), (.078, .054), (.048, .050), (.016, .042), (-.018, .028), (-.058, .010)], 4)
    m.add(patch(lin, E, .003, .012, .002, col=INK, mat='skin'), 'head')
    m.add(patch(eye, E, .006, .012, .002, col='#ffffff', mat='bone', dome=.004), 'head')
    ic = (-.002, .000)
    m.add(patch(clip_to(circle(.0315, ic, 26, .036), grow(eye, -.0015)), E, .0095, .012, .001, col='#07503f', mat='bone', dome=.003), 'head')
    m.add(patch(clip_to(circle(.0262, ic, 24, .0305), grow(eye, -.004)), E, .0110, .012, .001, col='#25d98a', mat='glow:#25d98a', dome=.003), 'head')
    m.add(patch(clip_to(circle(.0120, ic, 16, .022), grow(eye, -.004)), E, .0145, .012, .001, col='#0a1a1c', mat='bone', dome=.002), 'head')
    m.add(patch(circle(.0082, (ic[0] - q * .012, ic[1] + .006), 12), E, .0185, .012, .001, col='#ffffff', mat='glow:#ffffff'), 'head')
    lift = .016 if q > 0 else 0
    P = E([(-.054, .030 + lift * .3), (-.022, .047 + lift), (.020, .070 + lift), (.066, .082 + lift)], .007)
    m.add(lock(P, .032, .022, SOCK, SOCK, n=(0, -1, .5), prof=(.55, 1, .8, .0)), 'head')

# The grin: dark mouth, one clean row of teeth, two fangs, tucked under the nose and pulled up on its left.
G = F.plane(HC, (1, 0, 0), (0, 0, 1), (0, 1, .0))
mo = np.vstack([spline([(-.084, -.076), (-.045, -.094), (0, -.098), (.050, -.092), (.100, -.058)], 5),
                spline([(.092, -.086), (.050, -.122), (0, -.132), (-.040, -.120), (-.076, -.092)], 5)])
m.add(patch(mo, G, .003, .012, .002, col='#4a0a14', mat='skin'), 'head')
te = np.vstack([spline([(-.074, -.081), (-.043, -.098), (0, -.102), (.049, -.096), (.090, -.066)], 5),
                spline([(.080, -.084), (.048, -.112), (0, -.118), (-.040, -.110), (-.068, -.091)], 5)])
m.add(patch(te, G, .006, .012, .002, col='#ffffff', mat='bone'), 'head')
for x, z in ((-.046, -.098), (.056, -.092)):
    p, n = F.hit(hp(x, 0, z), (0, 1, 0))
    m.add(tidy(tube([p + n * .004, p + n * .009 + V(0, 0, -.014), p + n * .006 + V(0, 0, -.028)], [.009, .007, 0], sides=8, res=4).paint('#ffffff').use('bone')), 'head')
for a, b in (((-.084, -.076), (-.098, -.060)), ((.100, -.058), (.112, -.036))):
    m.add(bead(G([a, ((a[0] + b[0]) / 2 * 1.02, (a[1] + b[1]) / 2 - .003), b], .003), [.007, .007, .004], '#4a0a14', mat='skin'), 'head')

# Cheek ruff: four clean locks a side.
for (x, y, z), d, L, w, c0, c1 in (((.150, -.035, .010), (.95, .40, .10), .150, .085, FUR, FUR2), ((.150, -.050, -.040), (1, .30, -.22), .175, .095, CREAM, CREAM),
                                   ((.130, -.060, -.085), (.85, .20, -.62), .150, .085, CREAM, CREAM), ((.090, -.070, -.120), (.55, .05, -.9), .115, .070, CREAM, CREAM)):
    m.add(lock(curve(hp(x, y, z), d, (0, -.4, 1), L, .22), w, .052, c0, c1, n=(0, -1, .35)), bones=['head', 'cheek.L'], power=3, mirror=True)
# Nape locks lie over the collar.
for x, L, w in ((0, .10, .150), (.115, .09, .130)):
    for q in ((1, -1) if x else (1,)):
        g = lock([hp(q * x, .165 - x * .35, .02), hp(q * x * 1.15, .215 - x * .4, -.06), hp(q * x * 1.25, .215 - x * .35, -.06 - L * .5), hp(q * x * 1.3, .245 - x * .3, -.06 - L)],
                 w, .05, FUR, FUR3, n=(q * x * 4, 1, 0))
        m.add(g, bones=['head', 'nape'], power=3)

# Ears: one crescent section swept to a point.
u = np.linspace(-1, 1, 15)
sec = np.vstack([np.stack([u, .62 * (1 - u ** 2) + .10 * (1 - u ** 4)], 1), np.stack([u[::-1][1:-1], (.62 * (1 - u ** 2) - .14)[::-1][1:-1]], 1)])
inner = np.arange(len(sec)) >= 15
rings, cols = [], []
EL = .36
for t in np.linspace(0, 1, 21):
    w = .094 * (np.interp(t, [0, .28], [.80, 1]) if t < .28 else math.cos(math.pi / 2 * ((t - .28) / .72) ** 1.15))
    if t == 1:
        rings.append(np.array([[0, -.035, EL]]))
        cols.append(mix(SOCK, SOCK, V(0)))
        continue
    rings.append(np.stack([sec[:, 0] * w, sec[:, 1] * w * .95 - .035 * t * t, np.full(len(sec), t * EL)], 1))
    base = mix(FUR, FUR2, .5) if t < .62 else rgb(SOCK)
    c = np.tile(mix(FUR, SOCK, smoothstep(t, .60, .70)), (len(sec), 1))
    ins = inner & (np.abs(sec[:, 0]) < .86) & (t < .86)
    c[ins] = mix('#ffe0bd', '#ff9f78', smoothstep(t, .2, .8))
    cols.append(c)
ear = _stitch(rings, True, 180)
ear.col[:sum(len(r) for r in rings), :3] = np.vstack(cols)
ear = tidy(ear.aim(hp(.112, .010, .135), (.34, .02, 1), (.42, -1, 0)))
m.add(ear, bones=['ear1.L', 'ear2.L'], power=4, mirror=True)
for x, L in ((.022, .19),):
    m.add(lock(curve(hp(.118 + x, -.006, .135), (.34, .03, 1), (.3, -1, 0), L, .04), .088, .030, CREAM, CREAM, n=(.3, -1, 0)), 'ear1.L', mirror=True)

# Forelock: a small bonfire of hair swept back between the ears.
HAIR = (FUR3, GOLD, '#ff6a14')
for x, y, z, d, L, w, li in ((0, -.140, .150, (0, .18, 1), .30, .150, -.85), (.066, -.105, .150, (.10, .36, 1), .25, .108, -.75), (-.066, -.105, .150, (-.10, .36, 1), .25, .108, -.75),
                             (0, -.02, .185, (.02, 1, .58), .25, .150, -.45)):
    m.add(lock(curve(hp(x, y, z), d, (0, -1, .3), L, li, k=6), w, .075, HAIR[0], HAIR[1], n=(0, -1, .5), mid=HAIR[2], sides=10, res=4), bones=['hair1', 'hair2'], power=3)

# Chest fluff spills over the collar.
for x, L, w, z in ((.078, .085, .062, 1.128), (.045, .115, .070, 1.130), (0, .150, .080, 1.132)):
    for q in ((1, -1) if x else (1,)):
        y = -.088 + x * .35
        m.add(lock([(q * x * .7, y + .03, z + .03), (q * x, y - .018, z + .012), (q * x * 1.1, y - .034, z - L * .35), (q * x * 1.0, y - .040, z - L * .7), (q * x * .85, y - .036, z - L)],
                   w, .036, CREAM, CREAM, n=(q * x * 4, -1, 0)), 'bib')

# ================================================================ tails


class Sweep:
    """The tail's own coordinates: s along it (0..1), a angle round it."""

    def __init__(s, pts):
        s.p, s.r = spline(pts, 10), spline(TR[:, None], 10)[:, 0]
        t = np.gradient(s.p, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        e = np.cross(t[0], (1, 0, 0))
        E = []
        for x in t:
            e = unit(e - x * (e @ x))
            E.append(e)
        s.t, s.e = t, np.array(E)

    def at(s, x, a, lift=0.0, k=1.0):
        i = np.clip(x, 0, 1) * (len(s.p) - 1)
        g = lambda q: np.array([np.interp(i, range(len(q)), q[:, j]) for j in range(3)])
        t, e = unit(g(s.t)), unit(g(s.e))
        n = e * math.cos(a) + np.cross(t, e) * math.sin(a)
        r = np.interp(i, range(len(s.r)), s.r) * k + lift
        return g(s.p) + t * max(x - 1, 0) * 1.25 + n * r, n


def tail(i):
    pts, bones = TAILS[i]
    W = Sweep(pts)
    n = len(pts)
    A = lambda g: m.add(g, bones=bones, power=4)
    # Two coats: orange fur closes over the cream in five points, cream fur closes over the flame.
    at = lambda x, a, k: W.at(x, a, 0, k)[0]
    A(pelt(at, 0.0, .665, 5, .075, lambda q: mix(FUR3, FUR, smoothstep(q, .02, .35)), 18, 40, .13))
    A(pelt(at, .56, .985, 5, .055, lambda q: np.tile(rgb(CREAM)[:3], (len(q), 1)), 10, 40, .10, math.pi / 5))
    # The flame itself.
    p, t, e = W.p[-1], W.t[-1], W.e[-1]
    m.add(tidy(ball((.066, .066, .10), 16, 10).aim(at(.935, 0, 0), t).paint('#ffe76a').use(FIRE)), bones[-1])  # its glowing foot fills the fur
    f = np.cross(t, e)
    for a, L, w, o, b in ((0, .34, .115, 0, .10), (30, .25, .095, .034, .25), (150, .22, .090, .034, .25), (270, .20, .090, .034, .25)):
        n_ = e * math.cos(math.radians(a)) + f * math.sin(math.radians(a))
        sd = np.cross(t, n_)
        P = [p - t * .05 + n_ * o * .6, p + t * L * .22 + n_ * o * 1.25, p + t * L * .5 + n_ * o * 1.3 + sd * .022, p + t * L * .78 + n_ * (o + .02 * b) - sd * .006, p + t * L + n_ * (o + L * b * .6) + sd * .02]
        g = tube(P, [w * .40, w * .54, w * .42, w * .2, 0], sides=10, res=3, sharp=180)
        x = np.clip((g.v - p) @ t / L, 0, 1)
        g.col[:, :3] = np.where((x < .5)[:, None], mix('#ffe76a', '#ffa51f', smoothstep(x, .05, .5)), mix('#ffa51f', '#ff4310', smoothstep(x, .5, .95)))
        m.add(g.use(FIRE), bones[-1])


for i in range(3):
    tail(i)

# ================================================================ the ball


def football(r=BR):
    """Twelve orange pentagons and twenty white hexagons, each its own cushioned panel."""
    ph = (1 + 5 ** .5) / 2
    P = np.array([unit(p) for a in (-1, 1) for b in (-ph, ph) for p in ((0, a, b), (a, b, 0), (b, 0, a))])
    e = min(np.linalg.norm(P[0] - q) for q in P[1:]) * 1.01
    nb = lambda i: [j for j in range(12) if j != i and np.linalg.norm(P[i] - P[j]) < e]
    faces = [('p', [P[i] * 2 / 3 + P[j] / 3 for j in nb(i)]) for i in range(12)]
    for i in range(12):
        for j in nb(i):
            for k in nb(j):
                if i < j < k and k in nb(i):
                    a, b, c = P[i], P[j], P[k]
                    faces.append(('h', [x * 2 / 3 + y / 3 for x, y in ((a, b), (b, a), (b, c), (c, b), (c, a), (a, c))]))
    out = {}
    for kind, q in faces:
        q = np.array(q)
        c = q.mean(0)
        n = unit(c)
        u_ = unit(q[0] - c)
        w_ = np.cross(n, u_)
        q = q[np.argsort([math.atan2((x - c) @ w_, (x - c) @ u_) for x in q])]
        ed = np.array([a + (b - a) * t for a, b in zip(q, np.roll(q, -1, 0)) for t in (0, .33, .67)])
        rings = [np.array([unit(c + (x - c) * s) * r * h for x in ed]) for s, h in ((1.0, .955), (.95, .99), (.80, 1.005), (.42, 1.01))]
        rings.append((n * r * 1.01)[None])
        g = _stitch(rings, False, 60)
        if np.dot(np.cross(g.v[g.f[-1][1]] - g.v[g.f[-1][0]], g.v[g.f[-1][2]] - g.v[g.f[-1][0]]), n) < 0:
            g.f = [x[::-1] for x in g.f]
        g.paint(KIT if kind == 'p' else WHITE)
        g.col[:len(ed), :3] = rgb(INK)
        out.setdefault(kind, []).append(g)
    return [join(v) for v in out.values()]


for g in football():
    m.add(tidy(g.move(*BALL0).use('bone', 60)), 'ball')


# ================================================================ effects

# Every part is modelled round P0, moving towards -Y.
HOT, WARM, COOL = '#fff3a0', '#ff9d1c', '#ff3a0c'


def tongue(path, w, a=(.95, .95, .0), cols=(HOT, WARM, COOL), sides=9, res=4, prof=(0, .8, 1, .62, 0), flat=1.0):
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

# The ball on fire: a hot skin, and tongues that lick back over it.
shell = ball(BR * 1.18, 28, 18).paint(WARM, alpha=.55).use('fx')
shell.tint(HOT, lambda v, n: smoothstep(-v[:, 1], -.10, .12))
shell.v += P0
fxadd(shell, 'fx_fire')
for i in range(8):
    a, L = 2 * math.pi * i / 8, (.62 if i % 2 else .46)
    fxadd(tongue([pol(.135, a, -.08), pol(.178, a + .04, .01), pol(.160, a + .12, .15), pol(.095, a + .22, .15 + L * .45), pol(.02, a + .3, .15 + L)], .062, (.75, .9, .2), sides=16, res=5, prof=(0, .6, 1, .6, 0)), 'fx_fire')
# Its trail, one metre long; the clip stretches it: a hot core in a smooth cone, both running out to a point.
fxadd(tongue([(0, t, 0) for t in np.linspace(0, 1, 7)], .150, (.75, .65, 0), (WARM, WARM, COOL), 16, 4, prof=(.9, 1, .80, .60, .40, .20, 0)), 'fx_trail')
fxadd(tongue([(0, t, 0) for t in np.linspace(0, .72, 7)], .085, (.95, .9, 0), (HOT, HOT, WARM), 12, 4, prof=(1, 1, .82, .62, .42, .2, 0)), 'fx_trail')
# Rings of fire that the shot leaves in the air.
fxadd(halo(.30, .022, HOT, .95, 40), 'fx_trail2')
for i in range(9):
    a = 2 * math.pi * i / 9
    fxadd(tongue([pol(.28, a), pol(.34, a + .10, .02), pol(.40, a + .28, .05), pol(.43, a + .5, .10)], .036, (.95, .9, .2)), 'fx_trail2')
# Three ribbons of flame wind round the spinning striker.
for i in range(3):
    a0 = 2 * math.pi * i / 3
    q = [V(math.cos(a0 - t * 2.3) * (.72 - .10 * t), math.sin(a0 - t * 2.3) * (.72 - .10 * t), .10 * i - .12 - .16 * t) for t in np.linspace(0, 1, 9)]
    fxadd(tongue(q, .062, (.95, .8, 0), flat=.8, prof=(0, .9, 1, .6, 0)), 'fx_swirl')
    fxadd(tongue([p * (1.13, 1.13, 1) + (0, 0, .09) for p in q[1:7]], .026, (.9, .8, 0), (HOT, HOT, WARM), 8, 4), 'fx_swirl')
# The sweep of the boot: a flat crescent, hot at its outer edge, that ends at the ball.
for r0, r1, a0, c, z in ((.42, .74, -245, WARM, 0), (.60, .76, -225, HOT, .012)):
    g = arc(r0, r1, a0, -86, 48).rot(-90, 0, 0)
    g.v[:, 1] *= -1
    g.f = [f[::-1] for f in g.f]
    g.col[:, :3] = rgb(c)
    g.v += P0 + (0, 0, z)
    fxadd(g, 'fx_kick')
# Contact: a star and a ring.
for i in range(9):
    a = 2 * math.pi * i / 9
    L = .46 if i % 2 else .62
    fxadd(tongue([pol(.03, a), pol(.16, a, -.02), pol(.32, a, -.02), pol(L, a, 0)], .040, (1, .95, .3), (HOT, HOT, WARM), 9, 4), 'fx_flash')
fxadd(ball(.13, 22, 12).paint('#ffffff', alpha=.95).use('fx').move(*P0), 'fx_flash')
# Impact: nine great petals, nine hot ones inside them, a shock ring and embers.
for i in range(9):
    a = 2 * math.pi * i / 9 + math.pi / 2
    k = 1.0 if i % 2 == 0 else .82
    fxadd(tongue([pol(.05, a, .05), pol(.34, a + .05, -.12), pol(.70 * k, a + .20, -.10), pol(1.02 * k, a + .30, .06), pol(1.38 * k, a + .22, .28)], .20, (.95, .92, .55), (HOT, WARM, COOL), 12, 5, flat=.75), 'fx_burst')
    a += math.pi / 9
    fxadd(tongue([pol(.03, a, -.10), pol(.24, a, -.24), pol(.48, a + .12, -.26), pol(.80, a + .16, -.12)], .13, (1, .95, .6), ('#ffffff', HOT, WARM), 10, 4), 'fx_burst2')
fxadd(ball(.30, 20, 12).paint(HOT, alpha=.85).use('fx').move(*P0), 'fx_burst2')
fxadd(halo(1.0, .035, HOT, .9, 48, 6), 'fx_shock')
fxadd(halo(1.10, .018, WARM, .7, 40, 4), 'fx_shock')
for i in range(15):
    a, y = 2 * math.pi * i * .382 + .3, math.sin(i * 2.4) * 1.1
    d = unit(pol(1, a, y))
    q = .75 + .45 * ((i * .618) % 1)
    fxadd(tongue([d * (q - .16), d * (q - .04), d * (q + .10)], .040, (.2, 1, 1), (COOL, WARM, HOT), 6, 4, prof=(0, 1, 0)), 'fx_ember')
g = ring(1.0, .05, 44, 6).scale(1, 1, .3).paint(WARM, alpha=.6).use('fx')
g.v += P0
fxadd(g, 'fx_ground')
for i in range(9):
    a = 2 * math.pi * i / 9
    d = V(math.cos(a), math.sin(a), 0)
    e = V(-d[1], d[0], 0)
    fxadd(tongue([d * .97 - e * .05, d * 1.0 + (0, 0, .16), d * 1.05 + e * .13 + (0, 0, .36), d * .98 + e * .08 + (0, 0, .66)], .13, (.9, .9, .3), res=4), 'fx_ground')
# The ball catches fire.
for i in range(7):
    a = 2 * math.pi * i / 7
    fxadd(tongue([pol(.14, a), pol(.22, a + .1), pol(.30, a + .35), pol(.40, a + .5)], .045, (.9, .95, .3)), 'fx_pop')

# Defend: a wheel of fire. Its flames all lean one way, so that it reads as spinning.
RR = .62
fxadd(halo(RR, .045, HOT, .95, 52, 8), 'fx_ring')
fxadd(halo(RR, .082, WARM, .45, 52, 8), 'fx_ring')
for i in range(18):
    a = 2 * math.pi * i / 18
    b = i % 2 == 0
    k = 1.0 if b else .72
    s = .02 if b else -.02
    fxadd(tongue([pol(RR - .02, a, s), pol(RR + .07 * k, a - .10, s * 2), pol(RR + .15 * k, a - .27, s * 2), pol(RR + .21 * k, a - .50, s)], .066 * k, (.95, .92, .35)), 'fx_ring')
for i in range(9):
    a = 2 * math.pi * i / 9
    fxadd(tongue([pol(RR - .02, a), pol(RR - .10, a - .16, -.02), pol(RR - .20, a - .45, -.03), pol(RR - .26, a - .85, 0)], .050, (.95, .85, .2), (HOT, WARM, COOL)), 'fx_ring2')
fxadd(halo(RR * .46, .016, HOT, .75, 44, 6), 'fx_ring2')
for i in range(9):                             # nine faint petals fill the wheel
    a = 2 * math.pi * i / 9
    o = flame2(.36, .56)
    n = len(o)
    d, e = pol(1, a), pol(1, a + math.pi / 2)
    c = o.mean(0)
    v = [e * x + d * (z + .03) for x, z in o] + [e * c[0] + d * (c[1] + .03) + V(0, -.05, 0)]
    g = Geo(np.array(v) + P0, [(j, (j + 1) % n, n) for j in range(n)], mat='fx', sharp=180).paint(WARM, alpha=.50)
    g.col[n] = (*rgb(HOT), .10)
    fxadd(g, 'fx_petal')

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


# The ready pose: a foot on the ball, a fist on the hip, the other hand saying "come on, then".
BASE = dict(
    hp=(.045, .03, .612), hr=(2, 3, -8),       # hips: place, turn
    cr=(13, -4, 6), er=(-9, 5, -3),           # chest and head turns, in the world
    fl=(.135, .075, .125, 24, 0, 0),           # feet: ankle place, then yaw, pitch, roll
    fr=(-.15, -.245, .418, -6, 9, 0),
    kl=(.25, -1, 0), kr=(-.30, -1, .25),       # where the knees point
    al=(.205, -.045, .775), ar=(-.385, -.215, .985),       # hands, riding on the chest
    pl=(1, .55, .1), pr=(-.45, .65, -.9),      # where the elbows point
    tl=(-60, 20, -30), tr=(150, 0, 20),        # hands: twist, bend, swing
    fg=(75, 15),                               # finger curl
    ta=(4, 8, -3),                             # tails: lift, spread, curl
    ball=tuple(BALL0), roll=(0,), sp=(0,), ea=(0,))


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


SWAY = lambda f, i, k: math.sin(2 * math.pi * f / 80 * 2 - k * .75 + i * 2.1)
SPRING = {'tail': (.36, .60, .62), 'ear1': (.42, .60, .75), 'ear2': (.34, .64, .55), 'hair': (.40, .60, .70), 'nape': (.32, .66, .55),
          'bib': (.36, .60, .80), 'chee': (.45, .55, .85)}


def solve(c, f):
    B = Body()
    B.set('root', Quaternion())
    S = quat((0, 0, float(c['sp'][0])))
    hp_ = c['hp']
    piv = V(hp_[0], hp_[1], 0)
    W = lambda p: piv + np.array(S @ Vector(np.asarray(p, float) - piv))
    D = lambda d: np.array(S @ Vector(d))
    B.set('hips', S @ quat(c['hr']), np.asarray(hp_) - V(0, 0, .66))
    B.set('waist', B.R['hips'].slerp(S @ quat(c['cr']), .5))
    B.set('chest', S @ quat(c['cr']))
    hd = S @ quat(c['er'])
    B.set('neck', B.R['chest'].slerp(hd, .45))
    B.set('head', hd)
    for q in ('.L', '.R'):
        k = q[1].lower()
        x = c['f' + k]
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, W(x[:3]), D(c['k' + k]), V(0, -1, 0))
        B.set('foot' + q, S @ quat((x[4], x[5], x[3])))
    for q in ('.L', '.R'):
        k = q[1].lower()
        T, pole = B.at('chest', c['a' + k]), np.array(B.R['chest'] @ Vector(c['p' + k]))
        ad = AD * FLIP[q]
        B.set('clav' + q, B.R['chest'])
        # The shoulder gives a little towards the hand.
        d = unit(np.array(B.R['chest'].inverted() @ Vector(T - np.array(B.X['clav' + q]))))
        B.turn('clav' + q, Quaternion().slerp(Vector(ad).rotation_difference(Vector(d)), .16))
        B.two('arm1' + q, 'arm2' + q, 'hand' + q, T, pole, V(0, 1, 0))
        tw, be, sw = c['t' + k] * (1, 1, 1 if q == '.L' else -1)
        g = 1 if q == '.L' else -1
        up = AN * FLIP[q]
        B.turn('hand' + q, Quaternion(Vector(ad), math.radians(tw * g)) @ Quaternion(Vector((0, 1, 0)), math.radians(be * g)) @ Quaternion(Vector(up), math.radians(sw * g)))
        B.turn('fing' + q, Quaternion(Vector((0, 1, 0)), math.radians(c['fg'][0 if g > 0 else 1] * g)))
        for n in ('ear1', 'ear2'):
            B.turn(n + q, quat((float(c['ea'][0]), 0, 0)))
        B.turn('cheek' + q, Quaternion())
    for n in ('hair1', 'hair2', 'nape', 'bib'):
        B.turn(n, Quaternion())
    up, sp, cu = c['ta']
    for i, (g, ph) in enumerate(((0, 0), (1, 1), (-1, 2))):
        B.turn(f'tail{i}_1', quat((up - (0 if i else 12) + 3 * SWAY(f, i, 0), sp * g, 4 * SWAY(f, i, .5))), -APART[i])
        for k in range(2, 7):
            B.turn(f'tail{i}_{k}', quat((cu - (0 if i else 5) + (2.0 + .5 * k) * SWAY(f, i, k), sp * g * .12, (1.4 + .5 * k) * SWAY(f + 9, i, k))))
    B.set('ball', quat((float(c['roll'][0]), 0, 0)), c['ball'] - BALL0)
    return B


SPR = [b for b in m.bones if b[:4] in SPRING]


def aim(B, b, x):
    p = PAR[b]
    base = B.R[p] @ B.q0[b]
    B.set(b, (base @ (TAIL[b] - HEAD[b])).rotation_difference(x) @ base, B.l[b])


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
            x = h + d * ln
            st[b] = (x, v)
            aim(B, b, (d * e + u_ * (1 - e)).normalized() if not loop and e < 1 else d)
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
            w = max(0 if name == 'summon' else 1 - f / 4, 1 - (L - f) / 6, 0)   # the entrance starts in a pose of its own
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

# ================================================================ idle

IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u_ = math.sin(w), (1 - math.cos(2 * w)) / 2
    r = .045 * s                               # the ball rolls to and fro under the boot
    c['hp'] = c['hp'] + V(.008 * s, 0, -.010 * u_)
    c['hr'] = c['hr'] + V(0, 1.5 * s, 2 * s)
    c['cr'] = c['cr'] + V(-2.5 * u_, -1.5 * s, 3 * s)
    c['er'] = c['er'] + V(1.5 * u_, 3 * s, 5 * math.sin(w + .6))
    c['ball'] = c['ball'] + V(0, -r, 0)
    c['roll'] = c['roll'] + math.degrees(r / BR)
    c['fr'] = c['fr'] + V(0, -r * 1.3, -.004 * abs(s), 0, r * 60, 0)
    c['ar'] = c['ar'] + V(0, -.012 * s, .020 * u_)
    c['al'] = c['al'] + V(0, 0, .006 * u_)
    b = max(0, math.sin(2 * w - 1.2)) ** 2     # the fingers beckon, twice
    c['fg'] = c['fg'] + V(0, 55 * b)
    return c


make('idle', IDLE, {}, breathe, loop=True)

# ================================================================ attack: flick, spin, volley

HIT0, HIT = 28, 36                             # the boot meets the ball; the ball meets the rival
KICK, GOAL = V(-.06, -.74, 1.12), V(0, -6.55, 1.45)
ATT = {
    4: dict(hp=(.05, .07, .575), hr=(6, 2, -10), cr=(10, -2, 4), er=(6, 4, -4), ball=(-.15, -.20, BR), roll=(-42,), fr=(-.15, -.135, .415, -6, 6, 0), fg=(75, 50), ea=(8,)),
    7: dict(hp=(.05, .07, .585), ball=(-.15, -.30, BR), roll=(0,), fr=(-.15, -.115, .150, -4, 8, 0), kr=(-.2, -1, .2), cr=(12, -2, 2), er=(12, 0, -4)),
    10: dict(hp=(.06, .05, .632), hr=(-4, 4, -8), ball=(-.14, -.44, .52), roll=(-40,), fr=(-.15, -.34, .330, 0, -20, 0), cr=(-6, 0, 6), er=(-8, 0, -2),
             al=(.36, .05, .95), pl=(.6, .8, -.3), ar=(-.36, -.10, .92), fg=(30, 30), ta=(4, 9, -2), ea=(-6,)),
    15: dict(hp=(.02, .04, .455), hr=(16, 0, -48), ball=(-.10, -.60, 1.55), roll=(-150,), fl=(.15, .02, .125, 10, 0, 0), fr=(-.17, .12, .125, -50, 0, 0), kl=(.35, -1, 0), kr=(-.7, -.8, 0),
             cr=(20, 4, -78), er=(-34, 0, -12), al=(.16, -.34, 1.02), ar=(-.34, .22, .90), pl=(.6, .1, -1), pr=(-.6, .8, -.2), tl=(0, 0, 0), tr=(0, 0, 0), ta=(-14, -6, -4), fg=(35, 35), sp=(0,)),
    18: dict(hp=(.02, -.02, .64), hr=(6, 0, -20), ball=(-.09, -.66, 1.95), roll=(-260,), fl=(.13, .02, .16, 10, 30, 0), fr=(-.12, .10, .17, -30, 34, 0), cr=(4, 0, -24), er=(-30, 0, -5), sp=(14,), ea=(10,)),
    21: dict(hp=(.02, -.05, .93), hr=(-4, 0, 0), ball=(-.08, -.70, 1.99), roll=(-400,), fl=(.12, .06, .52, 0, 35, 0), fr=(-.12, .16, .60, 0, 40, 0), kl=(.2, -1, 0), kr=(-.2, -1, 0), sp=(110,),
             al=(.12, -.24, 1.02), ar=(-.12, -.22, 1.02), pl=(1, 0, -.4), pr=(-1, 0, -.4), cr=(0, 0, 14), er=(-14, 0, 30), ta=(4, 10, 6), fg=(70, 70)),
    25: dict(hp=(.04, -.07, 1.03), hr=(-6, 14, 20), ball=(-.07, -.73, 1.62), roll=(-560,), fl=(.12, .10, .60, 0, 35, 0), fr=(-.36, .22, .92, -30, 25, -30), kr=(-.6, -.6, .6), sp=(268,),
             cr=(-4, 14, 34), er=(-8, 4, 40)),
    HIT0: dict(hp=(.08, -.10, .985), hr=(-8, 42, 58), ball=tuple(KICK), roll=(-680,), fl=(.20, .10, .52, 40, 30, 0), fr=(-.045, -.575, 1.085, 0, -8, 40), kl=(.6, -.6, 0), kr=(-.4, -.2, 1), sp=(360,),
               cr=(-12, 50, 46), er=(-8, 20, 10), al=(.38, -.02, 1.10), ar=(-.33, .20, .98), pl=(.3, .8, -.5), pr=(-.4, .9, -.2), ta=(0, 4, -4), fg=(20, 20), ea=(-14,)),
    31: dict(hp=(.08, -.10, .915), hr=(-8, 38, 78), fr=(.16, -.555, 1.12, 24, -14, 46), kr=(-.3, -.1, 1), cr=(-10, 44, 62), er=(-8, 18, 12), fl=(.18, .06, .40, 40, 26, 0), sp=(360,)),
    35: dict(hp=(.06, -.07, .69), hr=(0, 12, 56), fr=(.10, -.42, .60, 20, 10, 10), kr=(-.3, -1, .4), fl=(.15, .06, .135, 34, 6, 0), kl=(.4, -1, 0), cr=(-2, 14, 40), er=(-6, 0, 6), al=(.38, .04, 1.0), ar=(-.36, .10, 1.0)),
    39: dict(hp=(.02, -.04, .490), hr=(14, 0, 26), fr=(-.15, -.30, .125, -8, 0, 0), kr=(-.35, -1, 0), fl=(.16, .075, .125, 24, 0, 0), kl=(.35, -1, 0), cr=(18, 0, 14), er=(-20, 0, 2), ta=(-4, 12, -2), al=(.40, -.04, .92), ar=(-.38, .02, .95),
             fg=(20, 20), ea=(8,)),
    45: dict(hp=(.04, .0, .615), hr=(-2, 2, 4), cr=(-10, 0, -4), er=(-16, 4, 0), fr=(-.15, -.27, .125, -8, 0, 0), ar=(-.32, -.10, 1.38), pr=(-1, .3, -.5), al=(.22, -.16, .98), pl=(1, .3, -.5), tr=(0, 0, 0), tl=(0, 0, 0), fg=(85, 95), ta=(-4, 8, -2), ea=(-4,)),
    49: dict(hp=(.03, .02, .575), cr=(4, 0, 14), er=(-8, 4, 0), ar=(-.26, -.30, 1.10), pr=(-.9, .3, -.7), al=(.24, .02, .90), fg=(85, 95)),
    54: dict(hp=(.04, .02, .610), cr=(-6, 0, 6), er=(-6, 2, -4), ar=(-.33, -.24, 1.05), fr=(-.15, -.25, .125, -8, 0, 0), fg=(80, 60)),
    58: dict(hp=(.05, .04, .605), hr=(2, 3, -6), fr=(-.15, -.30, .46, -6, -12, 0), cr=(2, -2, 8), er=(8, 3, -4), sp=(360,)),
    62: dict(fr=(-.15, -.275, .430, -6, 6, 0), er=(4, 4, -4), sp=(360,)),
    72: dict(sp=(360,)),
}
BACK = {HIT0: KICK, HIT: GOAL, 38: GOAL + (-.02, .30, .35), 42: V(-.05, -4.9, 1.30), 46: V(-.08, -3.55, BR), 50: V(-.11, -2.35, .78), 54: V(-.13, -1.30, BR), 57: V(-.145, -.68, .30), 59: V(-.15, -.42, BR), 62: V(-.15, -.33, BR)}


def flight(f, c):
    """The ball's own path: a flat shot, then it bounces home in clean arcs."""
    if HIT0 <= f <= HIT:
        t = (f - HIT0) / (HIT - HIT0)
        c['ball'] = KICK + (GOAL - KICK) * t + V(-.35, 0, .35) * math.sin(math.pi * t)
        c['roll'] = V(-680 - 900 * t)
    elif HIT < f < 62:
        k = sorted(BACK)
        c['ball'] = np.array([np.interp(f, k, [BACK[q][j] for q in k]) for j in range(3)])
        for a, b, z in ((46, 54, .72), (54, 59, .26)):
            if a <= f <= b:
                t = (f - a) / (b - a)
                c['ball'][2] = BR + 4 * z * t * (1 - t)
        if f < 46:
            t = (f - HIT) / 10
            c['ball'][2] = GOAL[2] + 1.55 * t - (GOAL[2] - BR + 1.55) * t * t
        c['roll'] = V(720 * (62 - f) / 26 * .8)
    return c


def attack_fx(B):
    pos = lambda f: np.array(B[f].X['ball'])
    out = []

    def fire(f, t):
        d = pos(min(f + 1, HIT)) - pos(min(f + 1, HIT) - 1) if f >= HIT0 else V(0, 0, -1)
        r = Vector((0, -1, 0)).rotation_difference(Vector(unit(d))) if f >= HIT0 else quat((-70, 0, 0))
        tw = Quaternion(Vector((0, 1, 0)), math.radians(f * 47))
        return pos(f), r @ tw, (.55 + .25 * smoothstep(f, 19, 24)) if f < HIT0 else (1.0 + .45 * smoothstep(f, HIT0, HIT0 + 5)) * V(1, .30 + .70 * min((f - HIT0) / 3, 1), 1)
    out.append(('fx_fire', 18, HIT, fire))

    def trail(f, t):
        d = pos(f) - pos(f - 1)
        L = np.linalg.norm(pos(f) - KICK)
        r = Vector((0, -1, 0)).rotation_difference(Vector(unit(pos(f) - pos(max(f - 2, HIT0)))))
        return pos(f), r @ Quaternion(Vector((0, 1, 0)), math.radians(f * 31)), (1.5, min(L, 4.2), 1.5)
    out.append(('fx_trail', HIT0 + 1, HIT, trail))
    out.append(('fx_trail2', HIT0 + 3, HIT + 5, lambda f, t: (pos(HIT0 + 3), (4, 0, f * 0), (1.1 + 1.3 * t) * (1 - smoothstep(t, .5, 1)))))
    out.append(('fx_pop', 16, 22, lambda f, t: (pos(f), quat((-60, 0, 0)) @ quat((0, f * 20, 0)), .7 + .8 * t if t < .8 else .5)))
    out.append(('fx_swirl', 18, 31, lambda f, t: (np.array(B[f].X['hips']) + (0, 0, .10), (0, 0, float(np.interp(f, (18, 21, 25, 28, 31), (20, 130, 290, 385, 450)))), pop(t, .35, .65) * V(1, 1, 1) + V(0, 0, 0))))
    out.append(('fx_kick', 26, 33, lambda f, t: (np.array(B[HIT0].X['hips']) + (-.08, .03, .10), (6, 0, float(np.interp(f, (26, 28, 33), (-75, 0, 38)))), .55 + .45 * smoothstep(t, 0, .3) if t < .75 else (1 - t) * 4 * .95)))
    out.append(('fx_flash', HIT0, HIT0 + 4, lambda f, t: (KICK, (0, f * 11, 0), (.45, 1.10, .95, .6, .25)[f - HIT0])))
    out.append(('fx_burst', HIT, HIT + 13, lambda f, t: (GOAL + (0, .0, .1 * t), (0, 9 * t * 3, 0), float(np.interp(f - HIT, (0, 1, 3, 7, 13), (.55, 1.0, 1.28, 1.2, .05))))))
    out.append(('fx_burst2', HIT, HIT + 9, lambda f, t: (GOAL + (0, .1, 0), (0, -30 * t, 0), float(np.interp(f - HIT, (0, 1, 3, 9), (.9, 1.35, 1.2, .05))))))
    out.append(('fx_shock', HIT + 1, HIT + 9, lambda f, t: (GOAL, (0, 0, 0), (.5 + 1.35 * t ** .6) * V(1, 1, 1) if t < 1 else 0)))
    out.append(('fx_ember', HIT + 1, HIT + 15, lambda f, t: (GOAL + (0, .15, .15 * t - .5 * t * t), (0, 25 * t, 0), .6 + 1.5 * t ** .6 if t < .97 else 0)))
    out.append(('fx_ground', HIT + 1, HIT + 15, lambda f, t: ((GOAL[0], GOAL[1], .02), (0, 0, 40 * t), (.35 + .85 * t ** .5) * (1 - smoothstep(t, .7, 1)))))
    return out


make('attack', 72, ATT, flight, fx=attack_fx, hit=HIT)

# ================================================================ defend: a ring of fire

MID = V(0, -.74, .86)
ORB = {9: 0, 14: 1.05, 20: 3.2, 30: 6.9, 40: 10.4, 46: 12.0}      # quarter turns that the ball has made
hold = dict(hr=(12, 0, -14), kl=(.35, -1, 0), kr=(-.6, -1, 0), fl=(.17, -.13, .125, 10, 0, 0), fr=(-.17, .20, .125, -36, 0, 0),
            pl=(.9, .3, -.7), pr=(-.9, .3, -.7), al=(.17, -.335, 1.06), ar=(-.17, -.335, 1.06), tl=(0, -70, 0), tr=(0, -70, 0), fg=(-6, -6))
DEF = {
    3: dict(hp=(.05, .06, .585), ball=(-.15, -.22, BR), roll=(-36,), fr=(-.15, -.150, .415, -6, 6, 0), cr=(8, -2, 4), er=(4, 4, -4)),
    5: dict(ball=(-.15, -.31, BR), roll=(0,), fr=(-.15, -.120, .150, -4, 8, 0), kr=(-.2, -1, .2), cr=(8, -2, 2), er=(6, 0, -4)),
    8: dict(hp=(.05, .06, .625), ball=(-.10, -.52, .62), roll=(-60,), fr=(-.15, -.33, .34, 0, -20, 0), cr=(-4, 0, 6), er=(-4, 0, -2), al=(.34, -.10, .95), pl=(.8, .6, -.5), ar=(-.34, -.18, .98), fg=(20, 20), ta=(4, 9, -2)),
    13: dict(hp=(.0, .08, .515), cr=(16, 0, -4), er=(-4, 0, 0), ta=(4, 15, -2), ea=(10,), **hold),
    22: dict(hp=(.0, .10, .500), cr=(17, 0, -4), er=(-4, 0, 0), ta=(4, 17, -2), ea=(12,), **hold),
    25: dict(hp=(.0, .17, .465), cr=(8, 0, -4), er=(6, 0, 0), ta=(0, 20, 0), ea=(26,), **hold),
    33: dict(hp=(.0, .12, .495), cr=(16, 0, -4), er=(-6, 0, 0), ta=(4, 17, -2), ea=(12,), **hold),
    43: dict(hp=(.0, .09, .515), cr=(15, 0, -4), er=(-6, 0, 0), ta=(4, 13, -2), ea=(8,), **hold),
    50: dict(hp=(.04, .05, .600), hr=(0, 3, -6), cr=(-4, -2, 4), er=(8, 2, -2), fl=(.135, .075, .125, 24, 0, 0), fr=(-.15, -.05, .16, -8, 6, 0), kr=(-.3, -1, .1), fg=(30, 30), al=(.30, -.12, .92), ar=(-.36, -.20, .96)),
    54: dict(fr=(-.15, -.27, .47, -6, -8, 0), er=(8, 3, -3)),
    57: dict(fr=(-.15, -.250, .425, -6, 8, 0)),
}


def orbit(f, c):
    k = sorted(ORB)
    if 8 < f <= 46:
        a = float(pchip(k, [[ORB[q]] for q in k], f)[0]) * math.pi / 2
        r = RR * float(smoothstep(f, 8, 14) * (1 - smoothstep(f, 41, 47) * .55))
        o = MID + pol(r, -math.pi / 2 - a)
        w = float(smoothstep(f, 8, 12))
        c['ball'] = c['ball'] * (1 - w) + o * w if f < 12 else o
        c['roll'] = V(-70 * f)
    elif f > 46:
        a = V(*orbit(46, dict(ball=V(0, 0, 0), roll=V(0)))['ball'])
        t = min((f - 46) / 7, 1)
        b = V(-.15, -.31, BR)
        c['ball'] = a * (1 - t) + b * t
        c['ball'][2] = a[2] + (b[2] - a[2]) * t ** 2 if t < 1 else BR
        c['roll'] = V(720 - 0 * f) * (1 - t)
    return c


def defend_fx(B):
    pos = lambda f: np.array(B[f].X['ball'])
    k = sorted(ORB)
    ang = lambda f: math.degrees(float(pchip(k, [[ORB[q]] for q in k], min(max(f, 9), 46))[0]) * math.pi / 2)

    def fire(f, t):
        d = pos(min(f + 1, 46)) - pos(min(f + 1, 46) - 1)
        return pos(f), Vector((0, -1, 0)).rotation_difference(Vector(unit(d))) @ Quaternion(Vector((0, 1, 0)), math.radians(f * 47)), pop(t, .12, .9) * .85
    kick = lambda f: 1 + .10 * math.exp(-((f - 25) / 2.2) ** 2)
    size = lambda f, a, b: float(smoothstep(f, a, a + 5) * (1 - smoothstep(f, b, b + 6)))
    return [('fx_fire', 9, 46, fire),
            ('fx_ring', 11, 47, lambda f, t: (MID, (0, ang(f) * .8, 0), size(f, 10, 42) * kick(f))),
            ('fx_ring2', 13, 46, lambda f, t: (MID + (0, .02, 0), (0, -ang(f) * .45, 0), size(f, 12, 40) * kick(f))),
            ('fx_petal', 13, 46, lambda f, t: (MID + (0, .03, 0), (0, ang(f) * .30, 0), size(f, 12, 41) * kick(f))),
            ('fx_shock', 24, 32, lambda f, t: (MID + (0, -.06, 0), (0, 0, 0), .55 + .45 * t if t < 1 else 0)),
            ('fx_ember', 24, 34, lambda f, t: (MID + (0, -.08, -.3 * t * t), (0, 30 * t, 0), .45 + .7 * t ** .6 if t < 1 else 0))]


make('defend', 62, DEF, orbit, fx=defend_fx, guard=(14, 43))

# ================================================================ summon: curled behind its tails, it springs up in a whirl of fire and pins the ball

low_ = dict(hp=(.02, .10, .36), hr=(24, 0, -10), cr=(44, 0, -6), er=(34, 0, 4), fl=(.17, .02, .125, 24, 0, 0), fr=(-.16, .16, .165, -20, 34, 0), kl=(.5, -1, 0), kr=(-.5, -1, 0),
            al=(.19, -.42, .84), ar=(-.19, -.42, .84), pl=(1, .2, .2), pr=(-1, .2, .2), tl=(0, -40, 0), tr=(0, -40, 0), fg=(15, 15), ta=(-26, -16, -14), ball=(-.15, -.62, BR), ea=(26,))
SUM = {
    0: low_, 9: low_,
    14: {**low_, 'er': (-16, 0, 2), 'ea': (-12,), 'ta': (-20, -12, -12)},
    18: {**low_, 'hp': (.02, .08, .33), 'er': (-22, 0, 2), 'cr': (38, 0, -14), 'ta': (-24, -14, -8)},
    21: dict(hp=(.02, .02, .66), hr=(4, 0, 0), cr=(2, 0, 10), er=(-16, 0, 14), fl=(.12, .04, .17, 10, 30, 0), fr=(-.12, .08, .17, -14, 32, 0), al=(.30, -.10, 1.24), ar=(-.30, -.10, 1.24), pl=(1, .3, -.3), pr=(-1, .3, -.3), tl=(0, 0, 0), tr=(0, 0, 0),
             fg=(20, 20), ta=(10, 6, 4), ball=(-.15, -.56, BR), sp=(30,), ea=(10,)),
    25: dict(hp=(.02, .0, 1.02), hr=(-6, 0, 4), cr=(-10, 0, 12), er=(-16, 0, 20), fl=(.13, .12, .62, 4, 40, 0), fr=(-.14, .02, .78, -8, 24, 0), al=(.20, -.24, 1.05), ar=(-.20, -.24, 1.05), pl=(1, 0, -.4), pr=(-1, 0, -.4), fg=(75, 75), ta=(6, 12, 8),
             ball=(-.15, -.50, BR), roll=(-60,), sp=(190,)),
    30: dict(hp=(.03, .01, .88), hr=(2, 0, 0), cr=(4, 0, 6), er=(-10, 0, 6), fl=(.15, .08, .42, 20, 20, 0), fr=(-.15, -.16, .62, -6, 6, 0), al=(.40, .02, 1.12), ar=(-.40, .02, 1.12), pl=(.4, .9, -.3), pr=(-.4, .9, -.3), fg=(20, 20), ta=(16, 14, 2),
             ball=(-.15, -.40, BR), sp=(345,)),
    34: dict(hp=(.05, .05, .50), hr=(12, 3, -8), cr=(18, -2, 4), er=(4, 2, -2), fl=BASE['fl'], fr=(-.15, -.245, .418, -6, 9, 0), al=(.40, .06, .92), ar=(-.42, -.04, .96), pl=(.6, .8, 0), pr=(-.6, .8, 0), fg=(30, 30), ta=(-4, 15, -4), ball=tuple(BALL0), roll=(-80,), sp=(360,), ea=(14,)),
    41: dict(hp=(.045, .03, .635), hr=(0, 3, -8), cr=(-10, -4, 6), er=(-20, 4, -3), al=(.36, .02, .84), ar=(-.40, -.12, .90), fg=(90, 90), ta=(12, 14, 2), ball=tuple(BALL0), roll=(-80,), sp=(360,), ea=(-14,)),
    47: dict(hp=(.045, .03, .606), cr=(10, -4, 6), er=(-6, 5, -3), sp=(360,), ball=tuple(BALL0), roll=(-80,)),
    56: dict(sp=(360,), roll=(0,)),
}


def summon_fx(B):
    hip = lambda f: np.array(B[f].X['hips'])
    return [('fx_ground', 6, 24, lambda f, t: ((.0, .0, .02), (0, 0, 90 * t), (.20 + .52 * smoothstep(t, 0, .6)) * (1 - smoothstep(t, .75, 1)))),
            ('fx_swirl', 17, 34, lambda f, t: (hip(f) + (0, 0, .06), (0, 0, float(np.interp(f, (17, 21, 25, 30, 34), (0, 110, 260, 420, 500)))), pop(t, .3, .7) * V(1.05, 1.05, 1.2))),
            ('fx_pop', 33, 40, lambda f, t: (BALL0 + (0, 0, .02), quat((90, 0, f * 14)), .7 + 1.0 * t if t < .7 else 1.4 * (1 - t) / .3)),
            ('fx_ember', 34, 46, lambda f, t: (V(0, -.05, .5 + .5 * t), quat((90, 0, 40 * t)), .25 + .75 * t ** .6 if t < .92 else 0))]


make('summon', 56, SUM, fx=summon_fx)

CARD = dict(clip='attack', frame=28, yaw=-52, pitch=12, zoom=1.3, shift=(-.12, -.01))

if __name__ == '__main__':
    m.finish(card=CARD)
