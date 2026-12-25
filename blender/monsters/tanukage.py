"""Tanukage, Leaf Trickster: a round raccoon-dog ninja, the small ranged monster of the Shadow deck.

Order: helpers, skeleton, body and drum, limbs, head, hat, scarf, tail, stone lantern, effects, posing, clips.
Smoke, bombs, leaves and lantern are solid parts on fx_ bones, so that they shade like the figure itself.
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

FUR, FUR2, FUR3 = '#66649c', '#8e8cc0', '#474480'          # main, light, deep
CREAM, CREAM2 = '#fff2da', '#f2d3a4'
DUSK, DUSK2 = '#232050', '#4d4a94'                          # the dark mask and paws
INDIGO, INDIGO2, INDIGO3 = '#322f70', '#4f4c9c', '#262356'
VERM, VERM2, VERM3 = '#ee4023', '#ff6a3c', '#bf2614'
PAPER, PAPER2 = '#fffaf0', '#ded8f0'
STRAW, STRAW2, STRAW3 = '#615ea8', '#3b387e', '#282558'      # the hat is straw, dyed indigo
SOLE = '#e8c27a'
LEAFG, LEAFG2, LEAFG3 = '#58c22e', '#a4ea5a', '#2f8f2e'
GOLD, GOLD2 = '#ffcf45', '#dc9420'
INK = '#241b45'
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


def patch(o, S, h=.005, step=.02, bev=.0025, col="#ffffff", mat='cloth', hole=None, dome=0.0):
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


def sweep(path, r, cols, cuts=(), n=22, sides=24, up=(0, 0, 1), section=None, mat='cloth', eps=.006, round_ends=True):
    """A smooth tube in even colour bands: cols[i] lies between cuts[i-1] and cuts[i] (0..1 along the length). A colour may be a pair
    (from, to). Two close rows stand at every border, so that it is crisp without a break in the shading."""
    path = np.asarray(path, float)
    rr = np.asarray(r, float)
    rr = np.stack([rr, rr], 1) if rr.ndim == 1 else rr
    P, R = spline(path, 24), np.maximum(spline(rr, 24), 0)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    L, d = d[-1], d / d[-1]
    e = eps / L
    cuts = list(cuts)
    ts = [t for t in np.linspace(0, 1, n) if all(abs(t - c) > .35 / n for c in cuts)]
    ts = np.array(sorted(ts + [c + s * e for c in cuts for s in (-1, 1)]))
    at = lambda Q: np.stack([np.interp(ts, d, Q[:, j]) for j in range(Q.shape[1])], 1)
    p, q = at(P), at(R)
    q[q.max(1) < 1e-4] = 0
    g = tube(p, q, sides=sides, res=1, up=up, section=section, cap='round' if round_ends else 'flat', sharp=180 if round_ends else 50)
    k = sides if section is None else len(section)
    tip = q.max(1) < 1e-4
    row = []
    if round_ends and not tip[0]:
        row += [0] * (3 * k)
    for i in range(len(ts)):
        row += [i] * (1 if tip[i] else k)
    if round_ends and not tip[-1]:
        row += [len(ts) - 1] * (3 * k)
    row += [0] * (0 if tip[0] else 1) + [len(ts) - 1] * (0 if tip[-1] else 1)
    row = np.array(row)
    b = [0, *cuts, 1]
    c = []
    for t in ts:
        i = int(np.searchsorted(cuts, t))
        q_ = cols[i]
        c.append(rgb(q_) if isinstance(q_, str) else mix(q_[0], q_[1], np.clip((t - b[i]) / (b[i + 1] - b[i]), 0, 1)))
    g.col[:, :3] = np.array(c)[row]
    g.t = ts[row]                              # where along the length every vertex lies
    return tidy(g.use(mat))


def band(w, t, k=4):
    """Section of a ribbon: w wide, t thick, with round edges. (side, up) as tube() wants it."""
    a = np.linspace(-np.pi / 2, np.pi / 2, k)
    x = np.linspace(-1, 1, 5)[1:-1]
    r = np.stack([w / 2 - t / 2 + np.cos(a) * t / 2, np.sin(a) * t / 2], 1)
    return np.vstack([r, np.stack([-x * (w / 2 - t / 2), np.full(3, t / 2)], 1), -r, np.stack([x * (w / 2 - t / 2), np.full(3, -t / 2)], 1)])


def loop3(c, a, b, n=32):
    """Points of an ellipse round c with half axes a and b."""
    return np.array([np.asarray(c, float) + np.asarray(a, float) * math.cos(t) + np.asarray(b, float) * math.sin(t) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)])


def girdle(C, c, a, b, w, t, col, n=44, lift=0.0, mat='cloth'):
    """A closed band that hugs a body: rays from outside towards c in the plane of a and b."""
    P = []
    for q in np.linspace(0, 2 * np.pi, n, endpoint=False):
        d = unit(a) * math.cos(q) + unit(b) * math.sin(q)
        x, _ = C.hit(np.asarray(c, float), -d, 2.4)
        P.append(x + d * lift)
    P = np.array(P)
    for _ in range(3):
        P = P * .5 + (np.roll(P, 1, 0) + np.roll(P, -1, 0)) * .25
    return hoop(P, w, t, col, mat=mat)


def cloud(balls, c0, c1, n=1500):
    """One round puff of smoke, melted from balls, light on top. Solid, so that it shades like the figure itself."""
    g = fuse([ball(r, 24, 16).move(*p) for p, r in balls], voxel=max(r for _, r in balls) * .13, smooth=3, tris=n)
    return tidy(g.grad(c0, c1, 'z').use('cloth'))
m = Monster('tanukage', 'Tanukage, Leaf Trickster', deck='Shadow', role='small', attribute='EARTH', type='Beast', level=4,
            atk=1600, defense=1500, accent='#ffb14a', range='ranged',
            lore='He has been buried three times, and each time the coffin held nothing but a leaf. '
                 'Travellers who hear a drum on a moonless road are advised to count the stone lanterns, and then to count them again.')

# ================================================================ skeleton

DROP = math.radians(12)                      # how far the arms hang in the pose they are modelled in
AD, AN = V(math.cos(DROP), 0, -math.sin(DROP)), V(math.sin(DROP), 0, math.cos(DROP))   # along the arm, and its upper side
SH = V(.25, -.05, .86)
UA, FA = .20, .20
ap = lambda x, y=0., z=0.: SH + AD * x + V(0, y, 0) + AN * z
HC = V(0, -.03, 1.15)
hp = lambda x, y, z: HC + V(x, y, z)
LX = .175

m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .36), (0, 0, .52), 'root')
m.bone('belly', (0, 0, .52), (0, 0, .74), 'hips')
m.bone('chest', (0, 0, .74), (0, 0, .94), 'belly')
m.bone('neck', (0, 0, .94), (0, -.01, 1.02), 'chest')
m.bone('head', (0, -.01, 1.02), (0, -.01, 1.32), 'neck')
m.bone('clav.L', (.08, -.02, .87), tuple(SH), 'chest')
m.bone('side.L', (.21, 0, .44), (.22, 0, .74), 'belly')           # keeps the flank still when the arm goes up
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(UA + FA)), 'arm1.L')
m.bone('hand.L', tuple(ap(UA + FA)), tuple(ap(UA + FA + .09)), 'arm2.L')
m.bone('leg1.L', (.15, 0, .37), (LX, -.03, .235), 'hips')
m.bone('leg2.L', (LX, -.03, .235), (LX, .01, .10), 'leg1.L')
m.bone('foot.L', (LX, .01, .10), (LX, -.16, .05), 'leg2.L')
m.bone('ear.L', (.165, .02, 1.29), (.225, .02, 1.45), 'head')
m.bone('ruff.L', (.20, -.03, 1.08), (.36, .0, 1.03), 'head')
m.mirror_bones()
m.bone('leafb', (0, .05, 1.345), (0, -.18, 1.40), 'head')
m.bone('drum', (0, -.20, .60), (0, -.42, .66), 'belly')
m.bone('hat', (0, .27, .82), (0, .36, .86), 'chest')
TP = np.array([(.02, .22, .42), (.12, .40, .34), (.30, .55, .33), (.47, .60, .46), (.55, .56, .68), (.53, .47, .90), (.47, .40, 1.08)])
TR = V(.075, .115, .150, .165, .160, .125, .04)
TAIL_ = m.chain('tail', [tuple(p) for p in TP], 'hips')
SCP = [np.array([(-.10, .16, .985), (-.24, .27, .99), (-.40, .36, .95), (-.55, .42, .86), (-.68, .50, .80)]),
       np.array([(-.09, .17, .955), (-.20, .27, .90), (-.31, .35, .80), (-.41, .41, .68), (-.49, .49, .56)])]
SCARF = [m.chain(f'scarf{i}_', [tuple(p) for p in q], 'chest') for i, q in enumerate(SCP)]

# Effects are modelled far from the body and from each other, so that they bake no shadow on anything. The stance brings
# their bones to HOME, inside the body, where they wait as a point.
HOME = V(0, 0, .5)
FXP = {}


def fxbone(n):
    i = len(FXP)
    FXP[n] = V((i % 8 - 3.5) * 3.2, 9 + 3.2 * (i // 8), .5)
    m.bone(n, tuple(FXP[n]), tuple(FXP[n] + (0, -1, 0)), 'root')
    return n


BOMB = [fxbone(f'fx_bomb{i}') for i in range(3)]
PUFF = [fxbone(f'fx_puff{i}') for i in range(6)]
for n in ('fx_smallA', 'fx_smallB', 'fx_leafA', 'fx_leafB', 'fx_leafC', 'fx_leafD', 'fx_beat', 'fx_beat2', 'fx_star', 'fx_shock', 'fx_shock2', 'fx_guard', 'fx_guard2',
          'fx_lantern', 'fx_ltail', 'fx_ltail2', 'fx_lscarf'):
    fxbone(n)

# ================================================================ body: one pear in an indigo jacket

BODY = ['side.L', 'side.R', 'hips', 'belly', 'chest', 'clav.L', 'clav.R', 'arm1.L', 'arm1.R', 'leg1.L', 'leg1.R']
parts = [tube([(0, .01, .30), (0, .015, .42), (0, .015, .56), (0, .01, .70), (0, 0, .83), (0, -.005, .93), (0, -.01, .99)],
              [(.17, .15), (.238, .205), (.252, .220), (.272, .232), (.268, .212), (.185, .16), (.12, .12)], sides=44, res=6)]
for q in (1, -1):
    parts.append(tube([V(q * .10, -.02, .86), V(q, 1, 1) * SH, V(q, 1, 1) * ap(.10), V(q, 1, 1) * ap(.16)], [.085, .096, .086, .086], sides=28, res=5, cap='flat'))
    parts.append(tube([(q * .14, 0, .42), (q * .165, -.01, .30), (q * LX, -.02, .23)], [.112, .108, .098], sides=26, res=5))
body = fuse(parts, voxel=.0175, smooth=6, tris=7200)
HEM = lambda v: .435 + .10 * smoothstep(-v[:, 1], .05, .30)     # the jacket rises towards the drum
body.paint(FUR).grad(FUR3, FUR, 'z', .24, .40).use('cloth')
crisp(body, lambda v: v[:, 2] - HEM(v), INDIGO, .011)
up_ = body.v[:, 2] > HEM(body.v) - .002
on = (np.abs(body.col[:, :3] - rgb(INDIGO)).sum(1) < 1e-3)
body.col[on, :3] = mix(INDIGO3, INDIGO2, smoothstep(body.v[on, 2], .42, .95))
m.add(tidy(body), bones=BODY, power=5)
C = Cast(body)
By = C.plane((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))
m.add(patch(circle(.165, (0, .405), 36, .125), By, .004, .03, .003, col=CREAM), bones=BODY, power=5)
P = []
for a in np.linspace(0, 2 * np.pi, 48, endpoint=False):
    d = V(math.sin(a), -math.cos(a), 0)
    z = float(HEM(V(0, -math.cos(a) * .31, 0)[None])[0])
    x, _ = C.hit((0, .01, z), -d, 1.6)
    P.append(x + d * .002)
m.add(hoop(P, .036, .011, PAPER), bones=['hips', 'belly'], power=5)
m.add(hoop([p + V(0, 0, .034) for p in P], .013, .010, VERM), bones=['hips', 'belly'], power=5)
for q in (1, -1):                              # sleeve cuffs
    m.add(hoop([V(q, 1, 1) * p for p in loop3(ap(.163), V(0, .092, 0), AN * .092, 28)], .034, .010, PAPER), bones=BODY, power=5)
for i, (r, w_) in enumerate(((.165, .118),)):       # one round lacquer plate on each shoulder, with a pale rim
    for k, (gr, c, h_) in enumerate(((1.0, PAPER, 0), (.84, INDIGO2, .014))):
        o = np.array([(-w_, -r * .55), (w_, -r * .55), (w_ * 1.05, r * .15), (w_ * .55, r * .62), (-w_ * .55, r * .62), (-w_ * 1.05, r * .15)]) * gr
        g = plate(o, .020, .030, 3, 3, 180).bend_z(.17)
        m.add(tidy(g.aim(ap(.070) + AN * (.108 + .020 * i + h_), -AD * .9 + AN * .28, AN).paint(c).use('bone')), bone='arm1.L', mirror=True)
# The jacket's crossed collar.
for q, l in ((-1, .004), (1, .012)):
    X = [(q * .12, -.02, .955), (q * .105, -.10, .93), (q * .06, -.16, .89), (0, -.18, .84), (-q * .06, -.2, .80)]
    Q = []
    for p in X:
        x, n = C.hit(p, (-V(p[0], p[1], 0)), 1.2)
        Q.append(x + n * l)
    m.add(sweep(Q, [.03] * 5, [PAPER], n=18, section=band(1.6, .5), up=(0, -1, .4), sides=8), bones=['chest', 'belly'], power=5)

# ================================================================ the belly drum

DA = unit((0, -1, .30))                        # the drum looks forward and a little up
DU = unit(np.cross((1, 0, 0), DA)) * -1
DU = DU if DU[2] > 0 else -DU
DC = V(0, -.345, .640)                         # middle of its skin
DR = .245


def to_drum(g):
    return tidy(g.aim(DC, DA, DU))


shell_ = lathe([(0, -.20), (.18, -.20), (.225, -.18), (.262, -.13), (.274, -.08), (.262, -.035), (.250, -.015), (.244, -.004), (.20, -.004), (0, -.004)], 48, 2, sharp=180)
shell_.paint(INDIGO).tint(INDIGO2, lambda v, n: smoothstep(v[:, 2], -.16, -.06) * .6).tint(INDIGO3, lambda v, n: smoothstep(v[:, 2], -.12, -.18))
m.add(to_drum(shell_.use('bone')), 'drum')
skin_ = lathe([(0, .012), (.10, .0115), (.20, .008), (.232, .001), (.240, -.010), (.20, -.016), (0, -.016)], 48, 1, sharp=180).paint(PAPER)
m.add(to_drum(skin_.use('bone')), 'drum')
for z, r, w, c, mt in ((-.004, .247, .017, VERM, 'cloth'), (-.150, .252, .014, GOLD, 'metal')):
    m.add(to_drum(ring(r, w, 56, 10, sharp=180).move(0, 0, z).paint(c).use(mt)), 'drum')
for i in range(16):                            # one even row of gold studs
    a = 2 * math.pi * i / 16
    m.add(to_drum(ball((.018, .018, .013), 10, 6).rot(0, 90, math.degrees(a)).move(math.cos(a) * .268, math.sin(a) * .268, -.050).paint(GOLD).use('metal')), 'drum')


def leaf_shape(L, w, k=9):
    """Outline of one plump leaf, tip up, middle of its foot at the origin."""
    t = np.linspace(0, 1, k + 1)
    x = np.sin(np.pi * t ** .80) ** .85 * (1 - .25 * t) * w / 2
    a = np.stack([x, t * L], 1)
    return np.vstack([a, (a * (-1, 1))[::-1][1:-1]])


def crest(S, c, r, col, bg=None, h=.003, mat='cloth', st=.02):
    """The Shadow mark of this trickster: three leaves in a wheel."""
    out = []
    for i in range(3):
        a = math.radians(120 * i)
        o = rounded(leaf_shape(r * .86, r * .74, 5), 3) + (0, r * .10)
        o = np.stack([o[:, 0] * math.cos(a) - o[:, 1] * math.sin(a), o[:, 0] * math.sin(a) + o[:, 1] * math.cos(a)], 1) + c
        out.append(patch(o, S, h, st, .002, col=col, mat=mat))
    return out


Sd = lambda uv, h=0.0: (lambda q, k: DC + q[:, :1] * V(1, 0, 0) + q[:, 1:2] * DU + (.0125 - .11 * (q ** 2).sum(1)[:, None] + k[:, None]) * DA)(np.atleast_2d(uv), np.broadcast_to(h, len(np.atleast_2d(uv))))
m.add(patch(circle(.172, n=44), Sd, .002, .035, .002, col=VERM, hole=circle(.155, n=40)), 'drum')
for g in crest(Sd, (0, 0), .135, INDIGO):
    m.add(g, 'drum')
# Its strap runs round the body: a vermilion rope.
m.add(girdle(C, (0, .01, .60), (1, 0, 0), (0, 1, .16), .042, .013, VERM, lift=.004), bones=['belly', 'hips', 'chest'], power=5)
m.add(girdle(C, (0, .01, .60), (1, 0, 0), (0, 1, .16), .012, .017, GOLD, lift=.006), bones=['belly', 'hips', 'chest'], power=5)

# ================================================================ legs

leg = sweep([(.16, -.005, .30), (LX, -.02, .24), (LX, -.005, .16), (LX, .005, .085)], [.080, .086, .078, .070], [FUR3, INDIGO, PAPER, INDIGO, PAPER, INDIGO], (.30, .47, .57, .74, .84), n=18, sides=20, up=(0, 1, 0))
m.add(leg, bones=['leg1.L', 'leg2.L'], power=5, mirror=True)
foot = fuse([ball((.082, .10, .062)).move(LX, -.01, .075), ball((.088, .10, .055)).move(LX, -.10, .068),
             ball((.042, .055, .042)).move(LX - .046, -.175, .060), ball((.050, .060, .044)).move(LX + .032, -.178, .062)], voxel=.013, smooth=4, tris=1500)
foot.v[:, 2] = np.maximum(foot.v[:, 2], .030)
m.add(tidy(foot.grad(INDIGO3, INDIGO2, 'z', .03, .13).use('cloth')), 'foot.L', mirror=True)
sol = rounded([(0, .10), (.062, .075), (.078, .0), (.092, -.10), (.082, -.19), (.03, -.235), (-.04, -.228), (-.082, -.17), (-.086, -.09), (-.074, .0), (-.058, .075)], 4)
s_ = extrude(sol, .030, .009, sharp=180).rot(-90, 0, 0).move(LX, 0, .017).paint(SOLE).use('cloth')
m.add(tidy(s_), 'foot.L', mirror=True)
FC = Cast(foot)
for q in (1, -1):
    Q = [FC.hit((LX + q * x, y, .3), (0, 0, -1), 1)[0] + V(0, 0, .004) for x, y in ((.004, -.150), (.025, -.105), (.052, -.055))]
    Q.append(V(LX + q * .084, -.02, .040))
    m.add(bead(Q, .0125, VERM, 4, 10), 'foot.L', mirror=True)

# ================================================================ arms and hands

arm = sweep([ap(.10), ap(UA), ap(.30), ap(.405)], [(.062, .062), (.060, .060), (.062, .062), (.052, .052)],
            [FUR, INDIGO, PAPER, INDIGO, PAPER, INDIGO, PAPER], (.40, .50, .59, .70, .79, .90), n=18, sides=20)
m.add(arm, bones=['arm1.L', 'arm2.L'], power=6, mirror=True)
W = UA + FA


def paw(fingers, thumb):
    """A round paw. fingers: (y, spread, length, bend); it is modelled palm down."""
    h = [ball((.068, .064, .044), 24, 16)]
    h[0].v = np.array([ap(W + .052 + p[0], p[1], p[2]) for p in h[0].v])
    h.append(tube([ap(W - .01), ap(W + .04)], [.046, .050], sides=20))
    for y, sp, L, b in fingers:
        h.append(tube([ap(W + .07, y, 0), ap(W + .10 + L * .3, y + sp * .5, -b * .25), ap(W + .10 + L * .7, y + sp, -b * .7), ap(W + .09 + L, y + sp, -b * 1.3)], [.027, .029, .028, .025], sides=16))
    h.append(tube([ap(W + .03, -.040, -.004), ap(W + .06, -.075, -.010), ap(W + .095, -.092, -.018)] if thumb else [ap(W + .03, -.03, -.02), ap(W + .07, -.045, -.04), ap(W + .11, -.02, -.055)],
                  [.026, .026, .022], sides=16))
    g = fuse(h, voxel=.0095, smooth=4, tris=1500)
    g.paint(DUSK).tint(DUSK2, lambda v, n: smoothstep(n @ AN, .2, 1) * .9)
    g.tint('#ffb6a0', lambda v, n: smoothstep(-(n @ AN), .78, .9) * smoothstep(np.abs((v - SH) @ AD - W - .055), .046, .038) * (np.abs(v[:, 1]) < .04))
    return tidy(g)


m.add(paw([(-.036, -.014, .062, .010), (.004, .0, .070, .010), (.042, .014, .058, .010)], True), 'hand.L')
# The right hand makes the ninja's sign: two fingers up, one tucked in.
m.add(paw([(-.028, -.002, .100, .0), (.014, .002, .098, .0), (.050, .0, .012, .040)], False).mirrored(), 'hand.R')

# ================================================================ head

HEADB = ['neck', 'head']
neck = tube([(0, 0, .88), (0, -.005, .96), (0, -.02, 1.06)], [.125, .13, .15], sides=28, res=5).paint(FUR)
m.add(tidy(neck), bones=['chest', 'neck', 'head'], power=4)
skull = fuse([ball((.268, .222, .205), 44, 28).move(*hp(0, .02, .02)),
              ball((.140, .130, .112), 28, 18).move(*hp(.135, -.060, -.065)), ball((.140, .130, .112), 28, 18).move(*hp(-.135, -.060, -.065)),
              tube([hp(0, -.10, -.062), hp(0, -.20, -.066), hp(0, -.265, -.060), hp(0, -.295, -.056)], [(.135, .092), (.098, .070), (.066, .052), (.040, .036)], sides=28, res=6)],
             voxel=.0135, smooth=6, tris=6600)
skull.grad(FUR, FUR2, 'z', HC[2] - .02, HC[2] + .20)


def cream_line(v):
    """Muzzle and lower cheeks."""
    x, y, z = np.abs(v[:, 0]), v[:, 1] - HC[1], v[:, 2] - HC[2]
    low = -.052 + .50 * np.clip(x - .15, 0, .2) - 1.3 * np.clip(y + .02, 0, 1) - z
    muz = (1 - ((x / .122) ** 2 + ((z + .052) / .080) ** 2) ** .5) * .09 - 2 * np.clip(y + .09, 0, 1)
    k = .012                                   # a soft union, so that no notch is left between cheek and muzzle
    return k * np.logaddexp(low / k, muz / k)


crisp(skull, cream_line, CREAM, .0145)
m.add(tidy(skull), 'head')
F = Cast(skull)
nose = ball((.044, .030, .030), 22, 14).move(*hp(0, -.318, -.036)).paint(INK).use('gem').surface('smooth')
nose.v[:, 0] *= 1 + (nose.v[:, 2] - HC[2] + .036) * 7
m.add(nose, 'head')
for q in (1, -1):
    E = F.plane(HC + V(q * .112, 0, .024), (q, 0, 0), (0, 0, 1), (-q * .30, 1, 0))
    # War paint: a dark mask swept back in two points, a pale slash over it, vermilion slashes under it.
    o = spline(np.array([(-.076, -.024), (-.056, .040), (.030, .066), (.100, .090), (.148, .112), (.134, .050), (.158, .004), (.104, -.020), (.112, -.086), (.045, -.056), (-.034, -.058), (-.076, -.024)]), 4)[:-1]
    m.add(patch(o, E, .0045, .020, .004, col=DUSK, mat='skin'), 'head')
    o = spline(np.array([(-.084, .046), (-.024, .094), (.060, .130), (.122, .168), (.066, .104), (-.020, .070), (-.084, .046)]), 4)[:-1]
    m.add(patch(o, E, .0050, .020, .004, col=PAPER, mat='skin'), 'head')
    for k in (0, 1):
        o = spline(np.array([(.018, -.070), (.066, -.082), (.128, -.128), (.062, -.104), (.018, -.070)]) + (-.034 * k, -.030 * k), 4)[:-1]
        m.add(patch(o, E, .0060, .018, .003, col=VERM, mat='skin'), 'head')
    eye = spline(np.array([(-.052, -.020), (-.010, -.027), (.036, -.010), (.066, .024), (.024, .018), (-.018, .004), (-.052, -.020)]), 5)[:-1]
    m.add(patch(grow(eye, .009), E, .010, .012, .003, col=INK, mat='skin'), 'head')
    m.add(patch(eye, E, .0145, .012, .002, col='#ff8a1e', mat='glow:#ff8a1e', dome=.004), 'head')
    m.add(patch(clip_to(circle(.0085, (.006, -.004), 12, .022), grow(eye, -.001)), E, .0205, .010, .001, col=INK, mat='bone'), 'head')
    P = E([(-.070, -.004), (-.030, .018), (.024, .036), (.078, .058)], .010)
    m.add(lock(P, .040, .040, DUSK, DUSK2, n=(q * .2, -.7, .7), prof=(.5, 1, 1, .7, 0), sides=10), 'head')
G = F.plane(HC, (1, 0, 0), (0, 0, 1), (0, 1, .0))
o = np.array([(0, .066), (.017, .108), (.010, .176), (0, .205), (-.010, .176), (-.017, .108)])
m.add(patch(rounded(o, 4), F.plane(HC + V(0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, -.35)), .005, .018, .003, col=VERM, mat='skin'), 'head')
# A snarl: the corners pulled down, one row of teeth and four fangs.
mo = np.vstack([spline([(-.098, -.112), (-.052, -.084), (0, -.078), (.052, -.084), (.098, -.112)], 6),
                spline([(.084, -.126), (.046, -.128), (0, -.126), (-.046, -.128), (-.084, -.126)], 6)])
m.add(patch(mo, G, .003, .012, .002, col='#4a0c26', mat='skin'), 'head')
for q in (1, -1):
    for x, z, w, h in ((.052, -.088, .011, -.034), (.030, -.127, .008, .022), (.028, -.083, .007, -.014), (.011, -.081, .007, -.012)):
        m.add(patch([(q * x - w, z), (q * x + w, z), (q * x, z + h)], G, .007, .012, .002, col='#ffffff', mat='bone'), 'head')
m.add(bead(G([(0, -.050), (0, -.066), (0, -.080)], .002), .0055, '#4a0c26', 4, 8, 'skin'), 'head')

# Cheek ruff: two plump locks a side, dusk over fur.
for (x, y, z), d, L, w, c0, c1 in (((.185, -.045, .010), (.95, .36, -.10), .165, .105, DUSK, DUSK2), ((.175, -.060, -.055), (1, .26, -.42), .175, .115, FUR, FUR2)):
    m.add(lock(curve(hp(x, y, z), d, (0, -.3, 1), L, .20), w, .070, c0, c1, n=(0, -1, .35), sides=10, res=3), bones=['head', 'ruff.L'], power=3, mirror=True)

# Round ears, dusk rims and cream inside.
u = np.linspace(-1, 1, 17)
sec = np.vstack([np.stack([u, .60 * (1 - u ** 2) + .10 * (1 - u ** 4)], 1), np.stack([u[::-1][1:-1], (.55 * (1 - u ** 2) - .16)[::-1][1:-1]], 1)])
inner = np.arange(len(sec)) >= 17
rings_, cols_ = [], []
EL = .198
for t in np.linspace(0, 1, 17):
    w = .080 * math.sqrt(max(1 - max((t - .35) / .65, 0) ** 2.2, 0)) * np.interp(t, [0, .35], [.86, 1])
    if t == 1:
        rings_.append(np.array([[0, -.02, EL]]))
        cols_.append(mix(DUSK, DUSK, V(0)))
        continue
    rings_.append(np.stack([sec[:, 0] * w, sec[:, 1] * w * .9 - .02 * t * t, np.full(len(sec), t * EL)], 1))
    c = np.tile(mix(DUSK2, DUSK, smoothstep(t, .1, .7)), (len(sec), 1))
    c[inner & (np.abs(sec[:, 0]) < .80) & (t < .80)] = mix(CREAM, '#ffc59a', V(smoothstep(t, .1, .8)))[0]
    cols_.append(c)
ear = _stitch(rings_, True, 180)
ear.col[:sum(len(r) for r in rings_), :3] = np.vstack(cols_)
m.add(tidy(ear.aim(hp(.165, .025, .135), (.42, .02, 1), (.30, -1, .1))), 'ear.L', mirror=True)


# ================================================================ leaves

def leafy(L, w, c0, c1, vein=None, curve_=.18, cup=.10, k=16, thick=.012, nu=11):
    """A plump solid leaf that grows along +Z, its upper side towards -Y, with a raised light vein."""
    t = np.linspace(0, 1, k + 1)
    hw = np.sin(np.pi * np.clip(t, 0, 1) ** .78) ** .80 * (1 - .22 * t) * w / 2
    us = np.linspace(-1, 1, nu)
    top, bot = [], []
    for a, b in zip(t, hw):
        y = -curve_ * L * math.sin(a * math.pi * .9) * .6
        top.append(np.stack([us * b, y + cup * np.abs(us) ** 1.6 * b * -1.2 + -thick / 2 * (1 - us ** 4), np.full(nu, a * L)], 1))
        bot.append(np.stack([us * b, y + cup * np.abs(us) ** 1.6 * b * -1.2 + thick / 2 * (1 - us ** 4), np.full(nu, a * L)], 1))
    rs = [np.vstack([a, b[::-1][1:-1]]) for a, b in zip(top, bot)]
    rs[0], rs[-1] = rs[0].mean(0)[None], rs[-1].mean(0)[None]
    g = _stitch(rs, False, 180)
    s = np.abs(g.v[:, 0]) / (w / 2)
    g.col[:, :3] = mix(c0, c1, smoothstep(g.v[:, 2] / L + s * .3, .15, 1.1))
    out = [tidy(g.use('bone'))]
    if vein:
        z = np.linspace(-.04, .90, 9)
        y = -curve_ * L * np.sin(np.clip(z, 0, 1) * math.pi * .9) * .6 - thick / 2
        out.append(tidy(tube(np.stack([z * 0, y, z * L], 1), [.022 * w * r for r in (2.2, 2.2, 2, 1.8, 1.6, 1.4, 1.2, 1, .5)], sides=8 if k > 9 else 5, res=1, sharp=180).paint(vein).use('bone')))
        for q in (1, -1):
            for a in ((.26, .46, .64) if k > 6 else (.34,)):
                b = np.interp(a + .16, t, hw) * .66
                yy = lambda s_, x: -curve_ * L * math.sin(s_ * math.pi * .9) * .6 - thick / 2 - cup * (x / max(np.interp(s_, t, hw), 1e-3)) ** 1.6 * np.interp(s_, t, hw) * 1.2
                pts = [(q * b * r, yy(a + .16 * r, b * r) + .000, (a + .16 * r) * L) for r in (0, .5, 1)]
                out.append(tidy(tube(pts, [.026 * w, .022 * w, .010 * w], sides=6 if k > 9 else 4, res=2 if k > 9 else 1, sharp=180).paint(vein).use('bone')))
    return join(out)


LF = leafy(.40, .29, LEAFG3, LEAFG2, '#eaffb0', .16, .10, 14, .018)
stem = tidy(tube([(0, -.004, .02), (0, .008, -.05), (0, -.03, -.11)], [.013, .012, .017], sides=10, res=5, sharp=180).paint(LEAFG3).use('bone'))
top_ = F.hit(hp(0, .06, .5), (0, 0, -1))[0]
lf = (LF + stem).aim(top_ + V(.03, .13, .000), (-.16, -1, .10), (0, .10, 1))
m.add(lf, 'leafb')

HK, HP = .84, V(0, -.02, 1.035)                # a smaller head on a leaner body
_on = ('head', 'leafb', 'ear.L', 'ear.R')
for g in m.parts:
    if g.w[1][0] in _on:
        g.v = HP + (g.v - HP) * HK
for b in ('leafb', 'ear.L', 'ear.R', 'ruff.L', 'ruff.R'):
    h, t, p = m.bones[b]
    m.bones[b] = (HP + (h - HP) * HK, HP + (t - HP) * HK, p)

# ================================================================ straw hat on the back

HA = unit((0, 1, .62))                         # it looks back and up, where the player sees it
HU = unit(V(0, 0, 1) - HA * HA[2])
HO, HR = V(0, .275, .790), .345
N = 7
hz = lambda r: .150 * (1 - (r / HR) ** 1.25)
rows = [(0, hz(0) + .004)]
cols_ = [STRAW2]
for i in range(N):                             # even rounded rows of plaited straw
    r0, r1 = HR * (i / N), HR * ((i + 1) / N)
    for s, h in ((.10, .002), (.35, .010), (.65, .010), (.90, .002)):
        r = r0 + (r1 - r0) * s
        rows.append((r, hz(r) + h))
        cols_.append((STRAW, STRAW, STRAW, STRAW2)[(0, .35, .65, .90).index(s) if s in (0, .35, .65, .90) else 3])
for r, h in ((HR * 1.01, -.012), (HR * .99, -.026), (HR * .80, .012), (HR * .4, .068), (0, .095)):
    rows.append((r, h))
    cols_.append(STRAW3)
hat = lathe(rows, 56, 1, sharp=180)
q = 0
for (r, z), c in zip(rows, cols_):
    k = 1 if r < 1e-5 else 56
    hat.col[q:q + k, :3] = rgb(c)
    q += k
HF = lambda g: tidy(g.aim(HO, HA, -HU))
hat = HF(hat.use('cloth'))
m.add(hat, 'hat')
m.add(HF(ring(HR * 1.0, .0155, 56, 8, sharp=180).move(0, 0, -.008).paint(VERM).use('cloth')), 'hat')
BD = .172                                      # a badge sits over the point of the hat
m.add(HF(lathe([(0, .172), (BD * .5, .164), (BD * .86, .140), (BD * .97, .126), (BD, .110), (BD * .9, .090), (0, .090)], 48, 2, sharp=180).paint(PAPER).use('bone')), 'hat')


def Hs(uv, h=0.0):
    uv = np.atleast_2d(uv)
    r = np.hypot(uv[:, 0], uv[:, 1])
    z = .172 - .032 * (r / (BD * .86)) ** 2 + np.broadcast_to(h, len(uv))
    return HO + uv[:, :1] * V(-1, 0, 0) + uv[:, 1:2] * HU + z[:, None] * HA


m.add(patch(circle(.140, n=40), Hs, .008, .03, .004, col=INDIGO), 'hat')
for g in crest(Hs, (0, 0), .118, PAPER, h=.013):
    m.add(g, 'hat')
for q in (1, -1):                              # its cord comes over the shoulders to a knot on the chest
    Q = []
    for p in ((.17, .17, .97), (.165, .06, .98), (.155, -.05, .95), (.11, -.15, .905), (.03, -.20, .855)):
        x, n = C.hit(p, -unit(V(p[0], p[1], .25 * (1 if p[1] < 0 else 1.2))) if abs(p[1]) > .08 else (0, 0, -1), 1.0)
        Q.append((x + n * .018) * (q, 1, 1))
    m.add(bead([V(q * .175, .205, .955)] + Q, .0125, VERM, 4, 10), bones=['chest', 'clav.L', 'clav.R', 'belly'], power=4)

# ================================================================ scarf

for k, (z, rr, r, c0) in enumerate(((.965, .165, .056, 0), (1.012, .150, .050, 1))):
    P = loop3((0, -.012, z), (rr, 0, 0), (0, rr * .92, -.022 + .03 * k), 24)
    n = 24
    path = np.vstack([P, P[:1]])
    cuts = [(i + 1) / 12 for i in range(11)]
    g = sweep(path, [(r, r * .80)] * len(path), [(VERM, PAPER)[(i + c0) % 2] for i in range(12)], cuts, n=36, sides=10, round_ends=False)
    m.add(g, bones=['chest', 'neck'], power=3)
for i, q in enumerate(SCP):
    w = (.150, .135)[i]
    path = np.vstack([q[0] + (q[0] - q[1]) * .45, q])
    g = sweep(path, [(.35, .8), (.55, 1), (.80, 1), (1, 1), (1.12, 1), (1.2, .9)], [VERM, PAPER, VERM, PAPER, VERM, PAPER, VERM, PAPER], [.18, .31, .44, .57, .70, .83, .94], n=22,
              section=band(w, .030), up=(.35, -.2, 1), round_ends=False)
    m.add(g, bones=['chest'] + SCARF[i], power=4)

# ================================================================ tail: big, round and striped

g = sweep(np.vstack([[(0, .10, .47)], TP]), np.concatenate([[.06], TR]), [(FUR3, FUR), DUSK, FUR2, DUSK, FUR2, DUSK, CREAM], [.24, .35, .46, .57, .68, .79], n=34, sides=28, mat='skin', eps=.008)
m.add(g, bones=['hips'] + TAIL_, power=4)

# ================================================================ the stone lantern he turns into

LG = FXP['fx_lantern']
ST0, ST1, ST2 = '#8d86bd', '#cdc8e6', '#f4f1fb'


def hexed(g, k=1.0, lift=0.0, R=1.0):
    """Turn a lathed form into a rounded hexagon; lift raises its corners like a temple roof."""
    a = np.arctan2(g.v[:, 1], g.v[:, 0])
    r = np.hypot(g.v[:, 0], g.v[:, 1])
    b = (a + np.pi / 6) % (np.pi / 3) - np.pi / 6
    f = 1 + k * (math.cos(math.pi / 6) / np.cos(b) * 1.08 - 1) * .85
    g.v[:, :2] *= f[:, None]
    g.v[:, 2] += lift * (np.abs(b) / (np.pi / 6)) ** 2.2 * np.clip(r / R, 0, 1) ** 3
    return g


def stone_(prof, k=1.0, res=2, lift=0.0, R=1.0, c0=ST0, c1=ST2):
    g = lathe(prof, 42, res, sharp=180)
    hexed(g, k, lift, R)
    return tidy(g.grad(c0, c1, 'z').use('bone'))


L_ = [stone_([(0, 0), (.36, 0), (.385, .03), (.385, .085), (.35, .115), (0, .115)], 1, 1),
      stone_([(0, .10), (.30, .10), (.31, .14), (.25, .185), (.16, .215), (.125, .26), (.112, .36), (.112, .44), (.13, .50), (.20, .54), (.29, .565), (.31, .60), (.31, .635), (.28, .655), (0, .655)], .8),
      stone_([(0, .64), (.235, .64), (.245, .665), (.245, .975), (.235, .99), (0, .99)], 1, 1),
      stone_([(0, .96), (.26, .965), (.395, .990), (.425, 1.012), (.412, 1.045), (.33, 1.085), (.25, 1.135), (.18, 1.195), (.13, 1.245), (0, 1.25)], 1, 2, .085, .42),
      stone_([(0, 1.22), (.115, 1.225), (.15, 1.255), (.115, 1.285), (.075, 1.30), (.105, 1.345), (.112, 1.385), (.08, 1.435), (.03, 1.475), (0, 1.50)], 0)]
RF = Cast(L_[3])
for i in range(6):                             # vermilion ridges run down the roof
    a = math.radians(60 * i + 30)
    Q = [RF.hit((math.cos(a) * r, math.sin(a) * r, 1.4), (0, 0, -1), 1.5)[0] + V(0, 0, .002) for r in np.linspace(.15, .435, 7)]
    m.add(bead([LG + p for p in Q], [.014, .016, .016, .016, .017, .019, .021], VERM, 2, 10, 'bone'), 'fx_lantern')
for g in L_:
    m.add(g.move(*(LG)), 'fx_lantern')
for i in range(6):                             # six paper windows; from two of them somebody looks out
    a = math.radians(60 * i - 90)
    n_, t_ = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
    Sw = lambda uv, h=0.0, n_=n_, t_=t_: LG + V(0, 0, .822) + n_ * (.2315 + np.broadcast_to(h, len(np.atleast_2d(uv)))[:, None]) + np.atleast_2d(uv)[:, :1] * t_ + np.atleast_2d(uv)[:, 1:2] * V(0, 0, 1)
    sq = lambda x, z, r=.03: rounded([(-x + r, -z), (x - r, -z), (x, -z + r), (x, z - r), (x - r, z), (-x + r, z), (-x, z - r), (-x, -z + r)], 3)
    m.add(patch(sq(.106, .136), Sw, .006, .05, .003, col=VERM, hole=sq(.084, .114, .024), mat='bone'), 'fx_lantern')
    m.add(patch(sq(.087, .117, .024), Sw, .002, .06, .002, col='#ffd98a', mat='glow:#ffc860'), 'fx_lantern')
    if i % 3 == 0:
        for q in (1, -1):
            o = np.vstack([spline([(-.030, .010), (0, .020), (.030, .010)], 5), spline([(.022, -.016), (0, -.026), (-.022, -.016)], 5)])
            m.add(patch(o + (q * .038, .004), Sw, .006, .012, .002, col=INK, mat='bone'), 'fx_lantern')
            m.add(patch(circle(.0095, (q * .038 + .004, .002), 12), Sw, .011, .012, .001, col='#ffffff', mat='glow:#ffffff'), 'fx_lantern')
    else:
        for g in crest(Sw, (0, 0), .055, VERM, h=.006, st=.02):
            m.add(g, 'fx_lantern')
LL = leafy(.40, .29, LEAFG3, LEAFG2, '#eaffb0', .16, .10, 10, .018, 7) + stem
m.add(LL.aim(LG + V(.05, .14, 1.512), (-.22, -1, .06), (0, .06, 1)), 'fx_lantern')
P = loop3(LG + V(0, 0, .515), (.150, 0, 0), (0, .150, 0), 24)
g = sweep(np.vstack([P, P[:1]]), [(.048, .040)] * 25, [(VERM, PAPER)[i % 2] for i in range(12)], [(i + 1) / 12 for i in range(11)], n=48, sides=12, round_ends=False)
m.add(g, 'fx_lantern')
for q0, w in ((((-.12, -.06, .52), (-.21, -.12, .49), (-.26, -.16, .38), (-.25, -.18, .24)), .12), (((-.10, -.10, .50), (-.15, -.19, .45), (-.16, -.24, .36), (-.13, -.25, .27)), .105)):
    g = sweep([LG + V(*p) for p in q0], [(.6, 1), (1, 1), (1.05, 1), (1.1, .9)], [VERM, PAPER, VERM, PAPER, VERM], [.28, .48, .68, .86], n=22, section=band(w, .028), up=(-.6, -.6, .5), round_ends=False)
    m.add(g, 'fx_lantern')
tp = (TP - TP[0]) * (1, 1, 1)
g = sweep(tp + FXP['fx_ltail'], TR, [(FUR3, FUR), DUSK, FUR2, DUSK, FUR2, DUSK, CREAM], [.16, .28, .41, .53, .66, .78], n=30, sides=22, mat='skin', eps=.008)
m.add(g, 'fx_ltail')

# ================================================================ bombs, smoke, leaves, light

for n in BOMB:
    p = FXP[n]
    b = ball(.135, 26, 16).paint(INDIGO).tint(INDIGO2, lambda v, n_: smoothstep(v[:, 2], .0, .12)).use('gem').surface('smooth')
    m.add(b.move(*p), n)
    m.add(tidy(ring(.128, .020, 32, 8, sharp=180).move(*(p + (0, 0, -.01))).paint(PAPER).use('cloth')), n)
    m.add(tidy(lathe([(0, .10), (.052, .10), (.060, .118), (.052, .150), (.02, .158), (0, .158)], 24, 3, sharp=180).move(*p).paint(GOLD).use('metal')), n)
    m.add(bead([p + (0, 0, .15), p + (.01, .02, .20), p + (.05, .03, .235)], .012, VERM, 4, 8), n)
    m.add(ball(.032, 14, 10).move(*(p + (.058, .032, .245))).paint('#ffe27a').use('glow:#ffb52a'), n)

SMOKE0, SMOKE1 = '#a99ddb', '#fbf8ff'


def smoke_sheet(n, P, nu, nv, a, loop=False):
    """One thin see-through sheet of smoke on bone n over P(u, v), light in the middle, fading to nothing at its free edges."""
    us, vs = np.linspace(0, 1, nu + 1)[:nu if loop else None], np.linspace(0, 1, nv + 1)
    k = nv + 1
    v = np.array([P(x, y) for x in us for y in vs])
    f = [(i * k + j, (i + 1) % len(us) * k + j, (i + 1) % len(us) * k + j + 1, i * k + j + 1) for i in range(nu) for j in range(nv)]
    g = Geo(v, f, mat='fx', sharp=180)
    e = np.array([(1 if loop else math.sin(math.pi * x) ** 1.3) * math.sin(math.pi * y) ** 1.35 for x in us for y in vs])
    g.col[:, :3] = mix(SMOKE0, SMOKE1, smoothstep(e, .15, .95))
    g.col[:, 3] = a * np.clip(e, 0, 1)
    m.add(g.move(*FXP[n]), n, fx=True)


def smoke_ring(n, R, r, ph=0.0, a=.46):
    """A loose ring that lies like a shallow dish and breaks up along its length, so that it never closes to a hard tyre."""
    def P(u, v):
        t = 2 * math.pi * u
        w = r * (1 + .30 * math.sin(3 * t + ph))
        x = R * (1 + .08 * math.sin(2 * t + ph)) + w * (2 * v - 1)
        return V(math.cos(t) * x, math.sin(t) * x, w * .55 * (2 * v - 1) ** 2 + .07 * math.sin(3 * t + ph))
    smoke_sheet(n, P, 36, 6, a, True)
    g = m.parts[-1]
    t = np.arctan2(*(g.v - FXP[n])[:, [1, 0]].T)
    g.col[:, 3] *= .55 + .45 * np.sin(2 * t + ph)


def smoke_curl(n, R, H, turn=0.0, ph=0.0, a=.80, z=0.0, w=.21):
    """A ribbon of smoke that winds outward and upward like a brush stroke, leaning away from the middle."""
    def P(u, v):
        t = math.radians(turn + 235 * u)
        x = R * (.50 + .85 * u ** .8) + w * (.75 + .5 * math.sin(math.pi * u)) * (2 * v - 1) * .88
        q = w * (.75 + .5 * math.sin(math.pi * u)) * (2 * v - 1) * .42
        return V(math.cos(t) * x, math.sin(t) * x, z + H * (u - .5) + q + .05 * math.sin(7 * u + ph))
    smoke_sheet(n, P, 26, 6, a)


# Six pieces make one puff: two rolled rings and four curls that stand round the middle.
smoke_ring(PUFF[0], .60, .26, 0)
smoke_ring(PUFF[1], .42, .22, 2)
for i in range(4):
    smoke_curl(PUFF[2 + i], .56, (.95, .75)[i % 2], 90 * i, i * 1.7, w=(.27, .22)[i % 2])


for n, ph in (('fx_smallA', 0), ('fx_smallB', 2)):           # and a small one for the lesser bombs
    smoke_ring(n, .50, .24, ph)
    smoke_curl(n, .48, .62, 0, ph, z=.34)
    smoke_curl(n, .48, .62, 180, ph + 1, z=.42)


def puff(a0, L, at=(0, 0, 0), k=1.0, tall=1.0):
    """The puff over L frames from a0: it opens at once, then its sheets drift apart, turn and thin out."""
    out, at = [], np.asarray(at, float)
    grow = lambda t: 1 - (1 - t) ** 2.6
    for i in (0, 1):
        z = (.20, .92)[i] * tall
        out.append((PUFF[i], a0, a0 + L, lambda f, t, i=i, z=z: (at + V(0, 0, z + (.10, .45)[i] * t) * k, (4 * math.sin(3 * t), 0, (70, -90)[i] * t),
                                                               k * (.45 + (1.15, .95)[i] * grow(t)) * V(1, 1, 1) * V(1, 1, float(np.interp(t, (0, .55, 1), (1.1, .8, .04)))))))
    for i in range(4):
        a = math.radians(90 * i + 40)
        d = V(math.cos(a), math.sin(a), 0)
        z = (.62, .92)[i % 2] * tall
        out.append((PUFF[2 + i], a0, a0 + L, lambda f, t, d=d, i=i, z=z: (at + (d * (.02 + .34 * grow(t)) + V(0, 0, z + .38 * t)) * k, (0, 0, (75, -60)[i % 2] * t),
                                                                         k * float(np.interp(t, (0, .14, .6, 1), (.55, 1.05, 1.30, 1.55))) * V(1, 1, 1) * V(1, 1, float(np.interp(t, (0, .55, 1), (1, .9, .04)))) )))
    return out


TINT = ((LEAFG3, LEAFG2, '#eaffb0'), (VERM3, VERM2, '#ffe0a8'), (GOLD2, '#ffe680', '#fff8d8'))
for j, (n, k) in enumerate((('fx_leafA', 7), ('fx_leafB', 7), ('fx_leafC', 9), ('fx_leafD', 8))):
    for i in range(k):
        a = 2 * math.pi * i / k + j * .4
        e = (.15, .75, -.25)[i % 3] + .1 * j
        d = unit((math.cos(a), math.sin(a), e))
        t = unit((-math.sin(a), math.cos(a), .35)) * (1 if j % 2 == 0 else -1)
        c = TINT[(i + j) % 3]
        g = leafy(.34 if j > 1 else .30, .25 if j > 1 else .22, *c, .22, .10, 6, .016, 5)
        m.add(g.aim(FXP[n] + d * (.80 + .16 * (i % 2)) - t * .15, t, d + V(0, 0, .5)), n)

HOT, WARM = '#fff6cf', '#ffb43a'
fxadd = lambda g, b: m.add(g, b, fx=True)


def halo(n, R, r, col, alpha, seg=48, sides=6, flat=1.0, ground=False):
    """A ring of light round the Y axis, or lying on the ground."""
    g = ring(R, r, seg, sides, sharp=180).scale(1, 1, flat)
    g = (g if ground else g.rot(90, 0, 0)).paint(col, alpha=alpha).use('fx', 180)
    fxadd(g.move(*FXP[n]), n)


def ray_(n, p, q, w, c0, c1, a0=.95, a1=.2):
    p, q = np.asarray(p, float), np.asarray(q, float)
    g = tube([p, p * .6 + q * .4, q], [w * .3, w, 0], sides=6, res=2, cap='none', sharp=180)
    t = np.clip((g.v - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)
    g.col[:, :3], g.col[:, 3] = mix(c0, c1, t), a0 + (a1 - a0) * t
    fxadd(g.use('fx', 180).move(*FXP[n]), n)


for n, c in (('fx_beat', WARM), ('fx_beat2', '#ff6a3c')):       # the sound of the drum
    halo(n, .30, .020, HOT, .95)
    halo(n, .40, .013, c, .85)
    for i in range(12):
        if i == 3:                             # none across his grin
            continue
        a = 2 * math.pi * i / 12
        d = V(math.cos(a), 0, math.sin(a))
        ray_(n, d * .46, d * (.66 if i % 2 else .58), .020, HOT, c)
for i in range(10):
    a = 2 * math.pi * i / 10
    d = V(math.cos(a), 0, math.sin(a))
    ray_('fx_star', d * .02, d * (1.0 if i % 2 else .62), .085, '#ffffff', WARM, 1, .7)
for n in ('fx_shock', 'fx_shock2'):
    halo(n, 1.0, .030, WARM, .85, 56, 6, .4, True)
    halo(n, .88, .018, HOT, .9, 56, 6, .5, True)
halo('fx_guard', .92, .024, WARM, .9, 56, 6, .5, True)
halo('fx_guard', .66, .012, HOT, .9, 56, 6, .5, True)
for i in range(9):                             # a ring of leaves of light lies round the lantern
    a = 2 * math.pi * i / 9
    o = rounded(leaf_shape(.20, .13, 5), 3) + (0, .69)
    v = np.stack([o[:, 0] * math.cos(a) - o[:, 1] * math.sin(a), o[:, 0] * math.sin(a) + o[:, 1] * math.cos(a), np.zeros(len(o))], 1)
    c = v.mean(0)
    g = Geo(np.vstack([v, c + (0, 0, .012)]), [(k, (k + 1) % len(o), len(o)) for k in range(len(o))], mat='fx', sharp=180).paint(WARM if i % 3 else '#ff6a3c', alpha=.85)
    fxadd(g.move(*FXP['fx_guard']), 'fx_guard')
halo('fx_guard2', .62, .020, HOT, .95, 56, 6)
halo('fx_guard2', .74, .012, WARM, .8, 56, 6)
for i in range(16):
    a = 2 * math.pi * i / 16
    d = V(math.cos(a), 0, math.sin(a))
    ray_('fx_guard2', d * .80, d * (1.06 if i % 2 else .94), .026, HOT, WARM)

# ================================================================ posing: joints from goals

HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
TAIL = {b: Vector(t) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}
FLIP = {'.L': V(1, 1, 1), '.R': V(-1, 1, 1)}
FXK = {}


def shrink(k):
    """Solid effects are stored small, so that they take little room in the texture; the clips scale them back."""
    for g in m.parts:
        b = g.w[1][0]
        if b in k:
            c = np.array(HEAD[b])
            g.v = c + (g.v - c) * k[b]
    FXK.update(k)


FXB = [b for b in m.bones if b.startswith('fx')]


class Body:
    """World turn R and place X of every bone, with its turn against its parent q, its shift l and its size s."""

    def __init__(s):
        s.R, s.X, s.q, s.l, s.s = {None: Quaternion()}, {None: Vector((0, 0, 0))}, {}, {}, {}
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
        ax = np.cross(u, pole)                 # one hinge axis for both bones, so the joint bends like a joint
        for n, d_, r_ in ((a, K - P, HEAD[b] - HEAD[a]), (b, E - K, HEAD[c] - HEAD[b])):
            rx = np.cross(unit(r_), rest)
            s.set(n, Mq(frame3(d_, ax) @ frame3(r_, rx).T))
        return E


def pchip(x, y, q):
    """Smooth keys without overshoot."""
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
    t = (min(max(q, x[0]), x[-1]) - x[i]) / h[i]
    return (y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + g[i + 1] * h[i] * t * t * (t - 1))



def key(d):
    fr = sorted(d)
    y = [np.atleast_1d(np.asarray(d[f], float)) for f in fr]
    return lambda f: (lambda r: float(r[0]) if len(r) == 1 else r)(pchip(fr, y, f))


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
        return (extra(f, c) or c) if extra else c
    return fn


def aim(B, b, x):
    p = PAR[b]
    base = B.R[p] @ B.q0[b]
    B.set(b, (base @ (TAIL[b] - HEAD[b])).rotation_difference(x) @ base, B.l[b])


def simulate(bodies, L, loop):
    """Tails, ears and cloth follow on springs. A bone's own pose is where its spring pulls to."""
    st = {}
    for B in bodies:
        B.q0 = {b: B.q[b].copy() for b in SPR}
    seq = (list(range(L)) * 3 if loop else [0] * 25 + list(range(L + 1)))
    for f in seq:
        B = bodies[f]
        e = 1.0 if loop else float(smoothstep(f, L, L - 14))
        for b in SPR:
            k, damp, lim = SPR[b]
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
    bodies = simulate([solve(fn(f), f, name, L) for f in range(L + 1)], L, loop)
    over = max((b.over, i) for i, b in enumerate(bodies))
    if over[0] > .02:
        print(f'  {name}: a limb is {over[0]:.2f} m too short at frame {over[1]}')
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'} | {b: dict(loc=tuple(HOME - np.array(HEAD[b]))) for b in FXB})
    else:                                      # hand over to the idle clip without a jump
        for f in range(L + 1):
            w = max(0 if name == 'summon' else 1 - f / 4, 1 - (L - f) / 6, 0)
            if w > 0:                          # every bone starts and ends in the first pose of idle; an entrance only ends there
                w = float(smoothstep(w))
                for b in ST.q:
                    bodies[f].q[b] = bodies[f].q[b].slerp(ST.q[b], w)
                    bodies[f].l[b] = bodies[f].l[b].lerp(ST.l[b], w)
    keep = range(0, L + 1, 2 if loop else 1)
    out = {f: {b: dict(rot=_e(bodies[f].q[b] @ ST.q[b].inverted()), loc=tuple(bodies[f].l[b] - ST.l[b])) for b in ST.q if b != 'root'} for f in keep}
    for f in keep:
        for b, s in bodies[f].s.items():
            out[f][b]['scale'] = tuple(max(x, 1e-3) for x in s) if not np.isscalar(s) else max(s, 1e-3)
    for b, a0, a1, g in (fx(bodies) if fx else ()):
        for f in range(a0, min(a1, L - 1) + 1):
            p, r, s = g(f, (f - a0) / max(a1 - a0, 1))
            q = r if isinstance(r, Quaternion) else quat(r)
            s = np.asarray(s, float) / FXK.get(b, 1) if not np.isscalar(s) else s / FXK.get(b, 1)
            out[f][b] = dict(rot=_e(q), loc=tuple(np.asarray(p, float) - HOME), scale=tuple(max(x, HIDDEN) for x in s) if not np.isscalar(s) else max(s, HIDDEN))
        for f in (a0 - 1, a1 + 1):
            if 0 <= f <= L:
                out[f].setdefault(b, dict(rot=(0, 0, 0), scale=HIDDEN))
    m.clip(name, L, out, loop=loop, **ev)
    return bodies


pop = lambda t, a=.25, b=.7: float(smoothstep(t, 0, a) * (1 - smoothstep(t, b, 1)))      # grow, hold, vanish

shrink({'fx_leafA': .5, 'fx_leafB': .5, 'fx_leafC': .5, 'fx_leafD': .5, 'fx_lantern': .7, 'fx_ltail': .7, **{n: .7 for n in BOMB}})

# The ready pose: one paw on the drum, the other making the ninja's sign.
BASE = dict(
    hp=(0, .01, .322), hr=(3, 0, 5), cr=(9, 0, 8), er=(-11, 0, -6),
    fl=(.245, -.07, .10, 20, 0, 0), fr=(-.245, .08, .10, -34, 0, 0), kl=(.35, -1, 0), kr=(-.35, -1, 0),
    al=(.33, -.33, .80), ar=(-.50, -.16, 1.04), pl=(1, .5, -.3), pr=(-1, .4, -.5),        # wrists ride on the chest; where the elbows point
    dl=(-.62, -.62, -.10), dr=(-.10, -.45, 1), nl=(.15, -.35, 1), nr=(-.35, .85, .35),      # where fingers and backs of the paws point
    ta=(0, 0, 0), sz=(1, 1, 1), lf=(0,))

SPR = {b: (.34, .62, .62) for b in TAIL_} | {b: (.30, .64, .45) for s in SCARF for b in s}
SPR |= {b: (.42, .60, .80) for b in ('ear.L', 'ear.R', 'ruff.L', 'ruff.R')} | {'leafb': (.38, .60, .70), 'hat': (.45, .55, .97)}


def solve(c, f, clip, L):
    B = Body()
    B.set('root', Quaternion())
    B.set('hips', quat(c['hr']), np.asarray(c['hp']) - V(0, 0, .36))
    ch = quat(c['cr'])
    B.set('belly', B.R['hips'].slerp(ch, .5))
    B.set('chest', ch)
    hd = quat(c['er'])
    B.set('neck', ch.slerp(hd, .5))
    B.set('head', hd)
    B.turn('drum', Quaternion())
    B.turn('hat', Quaternion())
    w = 2 * math.pi * f / 80
    for q in ('.L', '.R'):
        k, g = q[1].lower(), 1 if q == '.L' else -1
        x = c['f' + k]
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, x[:3], c['k' + k], V(0, -1, 0))
        B.set('foot' + q, quat((x[4], x[5], x[3])))
        T, pole = B.at('chest', c['a' + k]), np.array(ch @ Vector(c['p' + k]))
        ad, an = AD * FLIP[q], AN * FLIP[q]
        B.set('clav' + q, ch)
        d = unit(np.array(ch.inverted() @ Vector(T - np.array(B.X['clav' + q]))))
        B.turn('clav' + q, Quaternion().slerp(Vector(ad).rotation_difference(Vector(d)), .14))
        B.two('arm1' + q, 'arm2' + q, 'hand' + q, T, pole, V(0, 1, 0))
        B.set('hand' + q, ch @ Mq(frame3(c['d' + k], c['n' + k]) @ frame3(ad, an).T))
        B.turn('ear' + q, quat((0, 0, 0)))
        B.turn('ruff' + q, Quaternion())
    B.turn('leafb', quat((float(c['lf'][0]) + 5 * math.sin(2 * w), 0, 3 * math.sin(w))))
    lift, sw, cu = c['ta']
    for i, b in enumerate(TAIL_):
        B.turn(b, quat((lift * (i == 0) + cu * .3, (3 + i) * .55 * math.sin(w * 2 - i * .7), sw * (.5 if i == 0 else .25) + (2 + i) * 1.1 * math.sin(w - i * .7))))
    for j, s in enumerate(SCARF):
        for i, b in enumerate(s):
            B.turn(b, quat((0, (4 + 3 * i) * math.sin(w * 2 - i * .9 + j * 1.6), (3 + 2.5 * i) * math.sin(w * 2 - i * .8 + j * 1.6 + 1))))
    if tuple(c['sz']) != (1, 1, 1):
        B.s['hips'] = tuple(c['sz'])
    return B


# ================================================================ idle


def breathe(f, c):
    w = 2 * math.pi * f / 80
    s, u_ = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['hp'] = c['hp'] + V(.012 * s, 0, -.012 * u_)
    c['hr'] = c['hr'] + V(0, 2.0 * s, 2 * s)
    c['cr'] = c['cr'] + V(-2.5 * u_, -1.5 * s, 3 * s)
    c['er'] = c['er'] + V(2.0 * u_, 4 * s, 7 * math.sin(w + .5))
    t = max(0, math.sin(2 * w - .8)) ** 3      # two soft taps on the drum
    c['al'] = c['al'] + V(.02 * t, 0, .05 * t)
    c['dl'] = c['dl'] + V(0, 0, .45 * t)
    c['ar'] = c['ar'] + V(0, -.004 * s, .012 * u_)


make('idle', 80, {}, breathe, loop=True)

# ================================================================ attack: three beats of the drum, three bombs

HIT = 42
SPAWN = V(0, -.62, .70)
LAND = (V(-.85, -5.35, .16), V(.90, -5.75, .16), V(0, -6.25, .16))
FLY = ((13, 37), (21, 39), (30, HIT))
up = lambda q, w=0: dict([('a' + 'lr'[q < 0], (q * .50, -.17, 1.03 + w)), ('d' + 'lr'[q < 0], (q * .25, -.35, 1)), ('n' + 'lr'[q < 0], (q * .5, .8, .3)), ('p' + 'lr'[q < 0], (q, .3, -.5))])
slap = lambda q, x=.215: dict([('a' + 'lr'[q < 0], (q * x, -.44, .735)), ('d' + 'lr'[q < 0], (-q * .85, -.25, -.30)), ('n' + 'lr'[q < 0], (q * .15, -1, .40)), ('p' + 'lr'[q < 0], (q, .1, -.1))])
rest_ = lambda q: dict([('a' + 'lr'[q < 0], (q * .36, -.36, .86)), ('d' + 'lr'[q < 0], (-q * .3, -.8, .4)), ('n' + 'lr'[q < 0], (q * .5, -.1, 1)), ('p' + 'lr'[q < 0], (q, .3, -.4))])
ATT = {
    6: dict(hp=(.015, .06, .325), hr=(-4, -4, -10), cr=(-10, -6, -16), er=(-4, -4, -6), **up(-1), **rest_(1)),
    9: dict(hp=(.015, .06, .335), cr=(-12, -6, -20), er=(-4, -4, -6), **up(-1, .03), **rest_(1), ta=(4, 0, 0)),
    12: dict(hp=(-.01, -.03, .325), hr=(4, 3, 6), cr=(12, 4, 12), er=(-4, 6, 4), **slap(-1), **rest_(1), lf=(12,)),
    14: dict(hp=(-.01, -.02, .335), cr=(8, 4, 10), er=(-6, 6, 4), **slap(-1), **rest_(1)),
    17: dict(hp=(-.015, .05, .335), hr=(-4, 4, 10), cr=(-10, 6, 18), er=(-6, 4, 6), **up(1, .03), **rest_(-1)),
    20: dict(hp=(.01, -.03, .325), hr=(4, -3, -6), cr=(12, -4, -12), er=(-4, -6, -4), **slap(1), **rest_(-1), lf=(12,)),
    22: dict(hp=(.01, -.02, .335), cr=(8, -4, -10), er=(-6, -6, -4), **slap(1), **rest_(-1)),
    26: dict(hp=(0, .06, .42), hr=(-8, 0, 0), cr=(-18, 0, 0), er=(-14, 0, 0), fl=(.21, .06, .17, 16, 24, 0), fr=(-.21, .03, .17, -16, 24, 0), **up(-1, .06), **up(1, .06), ta=(-10, 0, 4), lf=(-10,)),
    29: dict(hp=(0, -.06, .295), hr=(10, 0, 0), cr=(16, 0, 0), er=(-10, 0, 0), fl=(.225, .0, .10, 20, 0, 0), fr=(-.225, -.03, .10, -20, 0, 0), **slap(1), **slap(-1), ta=(10, 0, -4), lf=(18,)),
    33: dict(hp=(0, -.05, .310), hr=(8, 0, 0), cr=(13, 0, 0), er=(-14, 0, 0), fl=(.225, .0, .10, 20, 0, 0), fr=(-.225, -.03, .10, -20, 0, 0), **slap(1, .235), **slap(-1, .235)),
    39: dict(hp=(0, .01, .335), cr=(2, 0, 0), er=(-10, 0, 0), fl=(.225, .0, .10, 20, 0, 0), fr=(-.225, -.03, .10, -20, 0, 0), **rest_(1), **rest_(-1)),
    45: dict(hp=(0, .03, .330), hr=(-6, 0, 0), cr=(-13, 0, 0), er=(-20, 5, 0), fl=(.225, .0, .10, 20, 0, 0), fr=(-.225, -.03, .10, -20, 0, 0), al=(.37, -.24, .72), ar=(-.37, -.24, .72), dl=(-.7, -.7, -.1), dr=(.7, -.7, -.1), nl=(.7, -.6, .3), nr=(-.7, -.6, .3)),
    50: dict(hp=(0, .035, .318), cr=(-10, 0, 0), er=(-13, -5, 0), al=(.37, -.24, .74), ar=(-.37, -.24, .74), dl=(-.7, -.7, -.1), dr=(.7, -.7, -.1), nl=(.7, -.6, .3), nr=(-.7, -.6, .3)),
    55: dict(hp=(0, .03, .332), cr=(-13, 0, 0), er=(-18, 4, 0), al=(.37, -.24, .72), ar=(-.37, -.24, .72), dl=(-.7, -.7, -.1), dr=(.7, -.7, -.1), nl=(.7, -.6, .3), nr=(-.7, -.6, .3)),
}


def bomb_at(i, f):
    """Three hops to the target, each lower and quicker than the last."""
    a, b = FLY[i]
    t = min(max((f - a) / (b - a), 0), 1)
    p = SPAWN * (1 - t) + LAND[i] * t
    p = p + V((-.5, .5, 0)[i] * math.sin(math.pi * t), 0, 0)
    ks, hs = (0, .36, .70, 1), (.75, .80, .55)
    if i == 2:
        ks, hs = (0, .48, 1), (1.05, 1.0)
    for k0, k1, h in zip(ks, ks[1:], hs):
        if k0 <= t <= k1:
            u_ = (t - k0) / (k1 - k0)
            z0 = SPAWN[2] if k0 == 0 else .16
            p[2] = z0 * (1 - u_) + .16 * u_ + 4 * h * u_ * (1 - u_)
            sq = 1 - .28 * max(0, 1 - min(u_, 1 - u_) / .10) * (0 if (k0 == 0 and u_ < .5) else 1)
    return p, sq


RAMP = lambda f, *k: float(np.interp(f, [a for a, _ in k], [b for _, b in k]))


def attack_fx(B):
    out = []
    dr = lambda f: B[f].at('drum', DC + DA * .04)
    for i, (n, (a, b)) in enumerate(zip(BOMB, FLY)):
        k = (1.25, 1.25, 1.75)[i]
        out.append((n, a - 1, b - 1, lambda f, t, i=i, a=a, k=k: (bomb_at(i, f)[0], (-(f - a) * 21, 0, (12, -12, 0)[i]), k * RAMP(f, (a - 1, .35), (a + 2, 1)) * V(1, 1, 1) * (1 if bomb_at(i, f)[1] > .99 else bomb_at(i, f)[1]))))
    hq = Vector((0, -1, 0)).rotation_difference(Vector(DA))
    out.append(('fx_beat', 11, 17, lambda f, t: (dr(f) - V(0, .10 * t, 0), B[f].R['belly'] @ hq, .45 + 1.0 * t ** .6 if t < 1 else 0)))
    out.append(('fx_beat2', 19, 25, lambda f, t: (dr(f) - V(0, .10 * t, 0), B[f].R['belly'] @ hq, .45 + 1.0 * t ** .6 if t < 1 else 0)))
    # The third beat is the big one: both rings again.
    out.append(('fx_beat', 28, 36, lambda f, t: (dr(f) - V(0, .2 * t, 0), B[f].R['belly'] @ hq, .6 + 1.7 * t ** .6 if t < 1 else 0)))
    out.append(('fx_beat2', 29, 37, lambda f, t: (dr(f) - V(0, .05 * t, 0), B[f].R['belly'] @ hq @ quat((0, 15, 0)), .4 + 1.2 * t ** .6 if t < 1 else 0)))
    up_ = V(0, 0, .55)
    for n, i, s in (('fx_smallA', 0, 1.25), ('fx_smallB', 1, 1.25)):
        b = FLY[i][1]
        out.append((n, b, b + 17, lambda f, t, i=i, b=b, s=s: (LAND[i] + V(0, 0, .15 + .45 * t), (0, 0, 80 * t), s * RAMP(f - b, (0, .5), (2, .95), (6, 1.15), (17, 1.35)) * V(1, 1, RAMP(f - b, (0, 1), (8, .9), (17, .03))))))
        out.append((('fx_leafA', 'fx_leafB')[i], b, b + 20, lambda f, t, i=i: (LAND[i] + V(0, 0, .5 + .55 * t), (8 * math.sin(6 * t), 0, (150 if i else -150) * t ** .7), RAMP(t, (0, .25), (.2, .95), (.7, 1.2), (.85, 1.0), (1, .02)))))
    C_ = LAND[2]
    out += puff(HIT, 21, C_, 1.45)
    out.append(('fx_leafC', HIT, HIT + 26, lambda f, t: (C_ + V(0, 0, .65 + .9 * t), (6 * math.sin(7 * t), 0, 210 * t ** .7), RAMP(t, (0, .4), (.15, 1.35), (.6, 1.8), (.82, 1.5), (1, .02)))))
    out.append(('fx_leafD', HIT, HIT + 24, lambda f, t: (C_ + V(0, 0, 1.0 + .7 * t), (0, 8 * math.sin(6 * t), -190 * t ** .7), RAMP(t, (0, .3), (.18, 1.0), (.6, 1.35), (.82, 1.15), (1, .02)))))
    out.append(('fx_star', HIT, HIT + 4, lambda f, t: (C_ + V(0, .6, .75), (58 - 90, 0, 0), (1.2, 2.0, 1.7, 1.0, .4)[f - HIT])))
    out.append(('fx_shock', HIT, HIT + 11, lambda f, t: (C_ + V(0, 0, -.10), (0, 0, 0), .5 + 1.5 * t ** .55 if t < 1 else 0)))
    out.append(('fx_shock2', FLY[0][1], FLY[0][1] + 8, lambda f, t: (LAND[0] + V(0, 0, -.10), (0, 0, 0), .3 + .8 * t ** .55 if t < 1 else 0)))
    return out


make('attack', 72, ATT, fx=attack_fx, hit=HIT)

# ================================================================ defend: just a stone lantern, nothing to see here

both_sign = dict(al=(.075, -.40, .90), ar=(-.075, -.40, .90), dl=(-.18, -.10, 1), dr=(.18, -.10, 1), nl=(1, -.3, .1), nr=(-1, -.3, .1), pl=(1, .2, -.8), pr=(-1, .2, -.8))
GONE, BACK_ = 11, 47
DEF = {
    5: dict(hp=(0, .02, .300), hr=(6, 0, 0), cr=(10, 0, 0), er=(6, 0, 0), sz=(1, 1, 1), **both_sign),
    8: dict(hp=(0, .02, .320), cr=(4, 0, 0), er=(-6, 0, 0), sz=(1.04, 1.08, 1.04), ta=(-8, 0, 0), **both_sign),
    GONE - 1: dict(sz=(1.04, 1.06, 1.04), **both_sign),
    GONE: dict(sz=(.001, .001, .001), **both_sign),
    BACK_ - 1: dict(hp=(0, .02, .320), sz=(.001, .001, .001), **both_sign),
    BACK_: dict(sz=(.92, .84, .92), **both_sign),
    BACK_ + 1: dict(sz=(1, .97, 1), hp=(0, .02, .300), cr=(8, 0, 0), er=(0, 0, 0), **both_sign),
    BACK_ + 4: dict(sz=(1, 1, 1), hp=(0, .0, .355), cr=(-8, 0, 0), er=(-14, 0, 0), **up(1), **up(-1)),
    BACK_ + 8: dict(hp=(0, 0, .335), cr=(4, 0, 0), er=(-4, 0, 0), sz=(1, 1, 1)),
}
KNOCK = 27


def defend_fx(B):
    out = []
    rock = lambda f: 0 if f < KNOCK else 13 * math.exp(-(f - KNOCK) / 5.5) * math.sin((f - KNOCK + 1) * 1.15)
    sq = lambda f: V(1, 1, 1) * V(RAMP(f, (9, .7), (12, 1.10), (14, .97), (16, 1), (45, 1), (46, 1.05), (48, .5)), 1, 1)

    def body_(f, t):
        x = RAMP(f, (10, .85), (13, 1.07), (16, .98), (18, 1), (44, 1), (46, 1.04))
        z = RAMP(f, (10, .70), (13, 1.10), (16, .95), (18, 1.0), (44, 1), (46, .94))
        # The bone lies along -Y, so its own axes are x, y (along) and z.
        return V(0, .03 * (rock(f) != 0), 0), (-rock(f), 0, 0), V(x, x, z)
    out.append(('fx_lantern', 11, BACK_ - 1, body_))

    def tail_(f, t):
        x = RAMP(f, (10, .05), (15, .05), (18, 1.08), (20, 1), (44, 1), (47, .05))
        wag = 9 * math.sin(f * .42) + (26 * math.exp(-(f - KNOCK) / 6) * math.sin((f - KNOCK) * 1.0) if f > KNOCK else 0)
        return V(.10, .28, .16) + V(0, .02 * abs(rock(f)) * .1, 0), (0, 0, wag), x * .92
    out.append(('fx_ltail', 10, BACK_, tail_))
    for a0, k in ((7, 1.0), (BACK_ - 3, .92)):
        out += puff(a0, 14, (0, 0, 0), k)
        out.append((('fx_leafA', 'fx_leafB')[a0 > 20], a0 + 1, a0 + 17, lambda f, t, a0=a0: (V(0, 0, .75 + .3 * t), (0, 0, (170 if a0 < 20 else -170) * t ** .7), RAMP(t, (0, .3), (.25, 1.05), (.7, 1.25), (1, .02)))))
    size = lambda f, a, b: float(smoothstep(f, a, a + 5) * (1 - smoothstep(f, b, b + 5)))
    out.append(('fx_guard', 14, 46, lambda f, t: ((0, 0, .03), (0, 0, f * 3.2), size(f, 13, 41) * (1 + .12 * math.exp(-((f - KNOCK) / 2.5) ** 2)))))
    out.append(('fx_guard2', KNOCK - 1, KNOCK + 7, lambda f, t: ((0, -.42, .85), (0, 0, 0), .4 + .75 * t ** .55 if t < 1 else 0)))
    out.append(('fx_shock', KNOCK, KNOCK + 8, lambda f, t: ((0, 0, .04), (0, 0, 0), 1.0 + .75 * t ** .6 if t < 1 else 0)))
    return out


make('defend', 60, DEF, fx=defend_fx, guard=(13, 44))

# ================================================================ summon: a kneeling ninja's sign, a whirl of leaves, one great beat

wide = dict(fl=(.225, .0, .10, 20, 0, 0), fr=(-.225, -.03, .10, -20, 0, 0))
SUM = {
    0: dict(hp=(0, .02, .270), hr=(10, 0, 0), cr=(24, 0, 0), er=(22, 0, 0), ta=(10, 0, 5), **both_sign, **wide),
    12: dict(hp=(0, .02, .268), hr=(10, 0, 0), cr=(25, 0, 0), er=(24, 0, 0), ta=(10, 0, 5), **both_sign, **wide),
    18: dict(hp=(0, .06, .350), hr=(-6, 0, 0), cr=(-14, 0, 0), er=(-10, 0, 0), **up(-1, .05), **up(1, .05), ta=(-10, 0, 2), lf=(-10,), **wide),
    22: dict(hp=(0, -.05, .295), hr=(10, 0, 0), cr=(15, 0, 0), er=(-10, 0, 0), **slap(1), **slap(-1), ta=(10, 0, -4), lf=(18,), **wide),
    27: dict(hp=(0, -.04, .305), hr=(8, 0, 0), cr=(12, 0, 0), er=(-14, 0, 0), **slap(1, .235), **slap(-1, .235), **wide),
    34: dict(hp=(0, .01, .345), cr=(-5, 0, -6), er=(-15, 0, 6), **rest_(1), **up(-1, -.02), **wide),
    42: dict(hp=(0, .0, .338), cr=(3, 0, 2), er=(-12, 0, -2)),
}


def summon_fx(B):
    dr = lambda f: B[f].at('drum', DC + DA * .04)
    hq = Vector((0, -1, 0)).rotation_difference(Vector(DA))
    return [('fx_leafC', 2, 34, lambda f, t: (V(0, 0, .30 + .75 * t), (0, 0, 330 * t), RAMP(t, (0, .1), (.25, .85), (.6, .95), (.75, 1.45), (1, .02)))),
            ('fx_leafD', 5, 34, lambda f, t: (V(0, 0, .75 + .45 * t), (0, 0, -300 * t), RAMP(t, (0, .1), (.25, .65), (.6, .75), (.75, 1.25), (1, .02)))),
            ('fx_beat', 22, 30, lambda f, t: (dr(f) - V(0, .2 * t, 0), B[f].R['belly'] @ hq, .6 + 1.7 * t ** .6 if t < 1 else 0)),
            ('fx_beat2', 23, 31, lambda f, t: (dr(f) - V(0, .05 * t, 0), B[f].R['belly'] @ hq @ quat((0, 15, 0)), .4 + 1.2 * t ** .6 if t < 1 else 0)),
            ('fx_shock', 22, 31, lambda f, t: ((0, 0, .04), (0, 0, 0), .5 + 1.0 * t ** .55 if t < 1 else 0))]


make('summon', 54, SUM, fx=summon_fx)

CARD = dict(clip='attack', frame=12, yaw=-25, pitch=13, zoom=1.14, shift=(.01, -.012))

if '--count' in sys.argv:
    from collections import Counter
    n = Counter()
    for g in m.parts:
        n[g.w[1][0] + ' ' + g.mat] += sum(len(q) - 2 for q in g.f)
    print(sum(n.values()), n.most_common(40))
    sys.exit()
if __name__ == '__main__':
    m.finish(card=CARD)
