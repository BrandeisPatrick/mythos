"""Anubrax, Weigher of Hearts: a giant jackal judge with a pair of scales for a staff, the ace of the Myth deck.

Clothing is made of thin shells that follow a surface (`shell`), feathers of `quill`. Each clip says where hips, feet, hands and
staff are; `solve` finds the limbs, the scale pans swing like pendulums, and kilt, apron, ears and tail trail on springs.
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

BLACK, BLACK2, BLACK3 = '#30365f', '#5b66a4', '#191c38'      # obsidian: main, sheen, deep
GOLD, GOLD2, GOLD3 = '#f2b52c', '#cf8c18', '#ffd257'
HONEY, HONEY2 = '#e6a321', '#ffe49a'                          # enamel of the deck's gold: feathers, collar, kilt
BRONZE = '#8f4f14'
TURQ, TURQ2, TURQ3 = '#12c4bd', '#5ff0df', '#0a7f8c'
LAPIS, LAPIS2, LAPIS3 = '#2148d8', '#4f7dff', '#142a86'
IVORY, IVORY2 = '#fffaf0', '#cfc6d8'
RUBY = '#ff2f4a'
INK, WHITE = '#0e0f1c', '#ffffff'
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



m = Monster('anubrax', 'Anubrax, Weigher of Hearts', deck='Myth', attribute='DARK', type='Beast-Warrior', level=8,
            atk=2800, defense=2600, accent='#3fe6d8', range='ranged',
            lore='Every king who raised a pyramid did so in the hope of being overlooked by him. '
                 'He has never once touched the scales with his thumb, and he remembers each of those who suggested it.')

# ================================================================ skeleton

DROP = math.radians(40)                      # how far the arms hang in the pose they are modelled in
AD, AN = V(math.cos(DROP), 0, -math.sin(DROP)), V(math.sin(DROP), 0, math.cos(DROP))   # along the arm, and its upper side
SH = V(.45, .02, 2.56)
UA, FA = .54, .52
W = UA + FA
HS = .86                                     # hands, against the pattern they are drawn to
ap = lambda x, y=0., z=0.: SH + AD * x + V(0, y, 0) + AN * z
hq = lambda x, y=0., z=0.: ap(W + x * HS, y * HS, z * HS)
GRIP = hq(.135, 0, -.082)                    # where a bar lies in the closed fist
HC, HK = V(0, -.085, 3.06), 1.22             # middle of the head, and its scale
APART = dict(staff=V(-4, 0, 0), panL=V(-5.6, 0, 0), panR=V(-7.0, 0, 0), heart=V(-8.2, 0, 0))    # loose gear bakes off to the side

m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .02, 1.70), (0, .02, 1.86), 'root')
m.bone('waist', (0, .02, 1.86), (0, .02, 2.16), 'hips')
m.bone('chest', (0, .02, 2.16), (0, .0, 2.62), 'waist')
m.bone('neck', (0, .01, 2.66), (0, -.05, 2.88), 'chest')
m.bone('head', (0, -.05, 2.88), (0, -.06, 3.24), 'neck')
m.bone('jaw', (0, -.13, 2.985), (0, -.50, 2.90), 'head')
m.bone('clav.L', (.12, .02, 2.62), tuple(SH), 'chest')
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(W)), 'arm1.L')
m.bone('hand.L', tuple(ap(W)), tuple(hq(.13)), 'arm2.L')
m.bone('fing.L', tuple(hq(.165, 0, -.01)), tuple(hq(.255, 0, -.01)), 'hand.L')
m.bone('tip.L', tuple(hq(.255, 0, -.01)), tuple(hq(.37, 0, -.01)), 'fing.L')
m.bone('thumb.L', tuple(hq(.05, -.085, -.03)), tuple(hq(.17, -.15, -.05)), 'hand.L')
m.bone('leg1.L', (.17, .02, 1.70), (.20, -.02, .93), 'hips')
m.bone('leg2.L', (.20, -.02, .93), (.21, .04, .17), 'leg1.L')
m.bone('foot.L', (.21, .04, .17), (.21, -.26, .06), 'leg2.L')
hp = lambda x, y, z: HC + V(x, y, z) * HK
m.bone('ear1.L', tuple(hp(.085, .03, .115)), tuple(hp(.115, .045, .32)), 'head')
m.bone('ear2.L', tuple(hp(.115, .045, .32)), tuple(hp(.125, .05, .60)), 'ear1.L')
m.bone('lap.L', tuple(hp(.135, -.01, -.05)), tuple(hp(.165, -.16, -.40)), 'head')

# Falcon wings: a gold arm that rises from the shoulder blade, and eleven long feathers that hang from it like a mantle.
ARM_ = np.array([(.15, .27, 2.46), (.27, .37, 2.78), (.48, .44, 3.04), (.76, .47, 3.12), (.98, .48, 3.00)])
NF = 11
FL = [.86, .96, 1.06, 1.16, 1.25, 1.32, 1.36, 1.36, 1.30, 1.16, .94]
FA_ = [3, 11, 20, 29, 39, 49, 60, 71, 83, 95, 108]
arc_ = spline(ARM_, 20)
m.bone('wing.L', tuple(ARM_[0]), tuple(ARM_[2]), 'chest')
QUILLS = []
for i in range(NF):
    u = .16 + .84 * (i / (NF - 1)) ** .92
    o = arc_[int(round(u * (len(arc_) - 1)))]
    a = math.radians(FA_[i])
    d = unit(V(math.sin(a), .30 * math.cos(a) + .05, -math.cos(a)))
    QUILLS.append((o, d, FL[i]))
    m.bone(f'quill{i}.L', tuple(o), tuple(o + d * FL[i] * .5), 'wing.L')
# Kilt: eight pairs of bones round the legs.
KA = [22.5 + 45 * i for i in range(8)]
KR = lambda z: float(np.interp(z, (.78, 1.20, 1.55, 1.74), (.60, .475, .375, .305)))
for i, a in enumerate(KA):
    a = math.radians(a)
    p = [V(math.sin(a) * KR(z), .02 - math.cos(a) * KR(z) * .88, z) for z in (1.70, 1.26, .80)]
    m.bone(f'kilt{i}a', tuple(p[0]), tuple(p[1]), 'hips')
    m.bone(f'kilt{i}b', tuple(p[1]), tuple(p[2]), f'kilt{i}a')
m.mirror_bones()
m.bone('nem', tuple(hp(0, .15, -.06)), tuple(hp(0, .24, -.36)), 'head')
APR = m.chain('apron', [(0, -.315, 1.76), (0, -.42, 1.40), (0, -.515, 1.04), (0, -.57, .70)], 'hips')
TP = [(0, .28, 1.74), (0, .52, 1.60), (0, .74, 1.28), (0, .86, .92), (0, .98, .58), (0, 1.22, .38)]
TAILB = m.chain('tail', TP, 'hips')
STL, BEAMZ, GZ = 3.69, 3.30, 2.02           # staff: length, height of the beam, where the right hand holds it
SO = APART['staff']
m.bone('staff', tuple(SO + V(0, 0, GZ)), tuple(SO + V(0, 0, GZ + .5)), 'root')
m.bone('beam', tuple(SO + V(0, 0, BEAMZ)), tuple(SO + V(0, 0, BEAMZ + .2)), 'staff')
for n in ('panL', 'panR'):
    m.bone(n, tuple(APART[n] + V(0, 0, 1)), tuple(APART[n] + V(0, 0, 1.2)), 'root')
HEART0 = APART['heart'] + V(0, 0, 1)
m.bone('heart', tuple(HEART0), tuple(HEART0 + V(0, 0, .2)), 'root')

FX = ['fx_door', 'fx_leafL', 'fx_leafR', 'fx_glow', 'fx_sun', 'fx_sill', 'fx_beat', 'fx_beat2', 'fx_verdict', 'fx_tip', 'fx_grit', 'fx_col', 'fx_twist', 'fx_twist2',
      'fx_blast', 'fx_blast2', 'fx_ray', 'fx_shock', 'fx_ground', 'fx_grain', 'fx_seal', 'fx_pyr1', 'fx_pyr2', 'fx_pyr3', 'fx_cap', 'fx_base', 'fx_eye', 'fx_puls']
# Effects are modelled round P0, far behind the body. The stance brings their bones back to HOME, inside the body.
HOME, P0 = V(0, 0, 1.8), V(0, 16, 1.8)
REST = {n: P0 for n in FX} | {'fx_door': P0 + (0, 4, 0), 'fx_leafL': P0 + (2, 4, 0), 'fx_leafR': P0 + (-2, 4, 0)}      # the stone gate stands clear, so that nothing shades it
for n in FX:
    m.bone(n, tuple(REST[n]), tuple(REST[n] + (0, -1, 0)), 'root')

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


def star2(n, R, r, phase=90):
    a = np.radians(phase + np.arange(2 * n) * 180 / n)
    q = np.where(np.arange(2 * n) % 2 == 0, R, r)
    return np.stack([q * np.cos(a), q * np.sin(a)], 1)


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



INWARD = []


def shell(fn, u0, u1, v0, v1, nu, nv, col, mat='cloth', lift=.008, sink=.006, bev=.004, col2=None, sharp=50, wrap=False):
    """A thin plate that follows the surface fn(u, v) -> points, between two values of u and of v, with a bevelled rim.
    Surfaces listed in INWARD run the other way round, so their outside is flipped."""
    side = -1 if fn in INWARD else 1
    def pts(us, vs, h):
        U, Q = np.meshgrid(us, vs, indexing='ij')
        U, Q = U.ravel(), Q.ravel()
        p, e = fn(U, Q), 1e-3
        n = np.cross(fn(U + e, Q) - fn(U - e, Q), fn(U, Q + e) - fn(U, Q - e))
        n *= side / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
        return p + n * np.asarray(h).ravel()[:, None], n
    # size of a step, so that the bevel is even
    c = fn(V((u0 + u1) / 2, u0, u1, (u0 + u1) / 2, (u0 + u1) / 2), V((v0 + v1) / 2, (v0 + v1) / 2, (v0 + v1) / 2, v0, v1))
    lu, lv = np.linalg.norm(c[1] - c[0]) + np.linalg.norm(c[2] - c[0]), np.linalg.norm(c[3] - c[0]) + np.linalg.norm(c[4] - c[0])
    bu, bv = min(bev / lu, .3), min(bev / lv, .3)
    us = np.linspace(0, 1, nu + 1) if wrap else np.r_[0, 0, np.linspace(bu, 1 - bu, nu + 1), 1, 1]
    vs = np.r_[0, 0, np.linspace(bv, 1 - bv, nv + 1), 1, 1]
    hu = np.ones(nu + 1) if wrap else np.r_[-1, .45, np.ones(nu + 1), .45, -1]
    hv = np.r_[-1, .45, np.ones(nv + 1), .45, -1]
    H = np.minimum.outer(hu, hv)
    H = np.where(H < 0, -sink, H * lift)
    if wrap:
        us, H = us[:-1], H[:-1]
    p, n = pts(u0 + (u1 - u0) * us, v0 + (v1 - v0) * vs, H)
    a, b = len(us), len(vs)
    f = [(i * b + j, ((i + 1) % a) * b + j, ((i + 1) % a) * b + j + 1, i * b + j + 1) for i in range(a if wrap else a - 1) for j in range(b - 1)]
    q = f[(a // 2) * (b - 1) + b // 2]
    k = np.cross(p[q[2]] - p[q[0]], p[q[3]] - p[q[1]])
    if k @ n[q[0]] < 0:
        f = [x[::-1] for x in f]
    g = Geo(p, f, mat=mat, sharp=sharp)
    U, Q = np.meshgrid(us, vs, indexing='ij')
    g.p0 = np.stack([U.ravel() * lu, np.zeros(a * b), Q.ravel() * lv], 1)
    g.paint(col)
    if col2 is not None:
        g.col[:, :3] = mix(col, col2, Q.ravel())
    return g.surface('smooth')


def quill(L, w, col, col2, back=True, front=True, rim=GOLD, t=.012):
    """A smooth enamelled feather along +Z, one closed lens-shaped solid with a round end. Its outside looks towards +Y."""
    r = w / 2
    xs = V(-1, -.86, -.77, 0, .77, .86, 1)
    bow = .04 + 1.30 * np.sqrt(1 - xs ** 2)       # how far each lengthwise line runs on into the round end
    st = [(0, .42, 0, 1, 1), (L * .20, .88, 0, 1, 1), (L - r, 1, 0, 1, 1), (L - r, 1, .72, .92, 1), (L - r, 1, .84, .82, 0), (L - r, 1, 1, .12, 0)]
    rings, cols = [], []
    for z, k, q, th, on in st:
        y, zz = np.maximum(np.sqrt(1 - xs ** 2), .16) * t * th * (.6 + .4 * k), z + bow * r * q
        rings.append(np.vstack([np.stack([xs * r * k, -y, zz], 1), np.stack([xs * r * k, y, zz], 1)[::-1]]))
        c, e = np.tile(rgb(rim), (14, 1)), mix(col, col2, float(smoothstep((z + r * q) / L, .25, .95)))
        if on and front:
            c[2:5] = e
        if on and back:
            c[9:12] = e
        cols.append(c)
    g = _stitch(rings, True, 180)
    g.col[:len(st) * 14, :3] = np.vstack(cols)
    g.col[len(st) * 14:, :3] = rgb(rim)
    return [('q', g.use('bone', 180).surface('smooth'))]


def gem_(p, n, r, col=TURQ, glow=TURQ2, bones='chest', rim=GOLD, flat=.55, up=(0, 0, 1), mirror=False, stretch=1.0):
    """A round cabochon in a gold setting, on the surface at p with normal n."""
    n = unit(n)
    for g in (tidy(lathe([(r * 1.30, -.02), (r * 1.34, r * .18), (r * 1.16, r * .36), (r * .98, r * .30), (r * .9, 0)], 18, 1).paint(rim).use('metal')),
              tidy(ball((r, r, r * flat), 18, 9).move(0, 0, r * .16).grad(col, glow, 'z', 0, r * .7).use('glow:' + glow if glow else 'gem'))):
        g.v[:, 1] *= stretch
        m.add(g.aim(p, n, -np.asarray(up, float)), bones, mirror=mirror)


# ================================================================ body: polished obsidian

BODY = ['hips', 'waist', 'chest', 'neck', 'clav.L', 'clav.R', 'arm1.L', 'arm1.R', 'arm2.L', 'arm2.R']
parts = [tube([(0, .02, 1.62), (0, .02, 1.74), (0, .02, 1.92), (0, .015, 2.10), (0, .02, 2.30), (0, .03, 2.48), (0, .03, 2.62), (0, .0, 2.74)],
              [(.25, .20), (.262, .205), (.215, .165), (.225, .17), (.295, .205), (.345, .21), (.29, .18), (.13, .12)], sides=44, res=6),
         tube([(0, .01, 2.58), (0, -.01, 2.74), (0, -.045, 2.90), (0, -.06, 3.02)], [(.155, .15), (.115, .118), (.105, .112), (.10, .11)], sides=30, res=5)]
for q in (1, -1):
    s = V(q, 1, 1)
    parts += [ball((.165, .095, .125), 28, 18).move(q * .150, -.135, 2.44), ball((.17, .10, .22), 26, 16).move(q * .175, .145, 2.42),
              tube([(q * .05, .05, 2.74), (q * .22, .045, 2.685), s * SH + V(0, 0, .03)], [.085, .095, .11], sides=22, res=5),
              ball((.150, .145, .150), 28, 18).move(*(s * SH + V(q * .015, 0, -.005))),
              tube([s * SH, s * ap(.14), s * ap(.28), s * ap(.40), s * ap(UA), s * ap(.64), s * ap(.74), s * ap(.90), s * ap(1.04)],
                   [.135, .130, .118, .092, .082, .100, .102, .078, .064], sides=28, res=6)]
    for z, r in ((2.17, .062), (2.045, .058), (1.925, .054)):
        parts.append(ball((.072, .045, r), 18, 12).move(q * .070, -.118 - .012 * (z < 2.0), z))
body = fuse(parts, voxel=.0185, smooth=5, tris=5700).use('skin').surface('smooth')


def sheen(g):
    """Light gathers on what faces the sky, deep blue on what faces the ground."""
    g.paint(BLACK)
    n = g.normals()
    g.tint(BLACK2, .75 * smoothstep(n[:, 2], .15, .95)).tint(BLACK3, .8 * smoothstep(-n[:, 2], .2, .9))
    return g


m.add(sheen(body), bones=BODY, power=6)
BC = Cast(body)
LEGB = ['leg1.L', 'leg2.L']
leg = tube([(.165, .02, 1.72), (.180, .01, 1.45), (.192, -.005, 1.15), (.200, -.02, .95), (.204, .015, .72), (.208, .035, .50), (.21, .04, .30), (.21, .04, .15)],
           [(.105, .120), (.135, .15), (.130, .135), (.098, .105), (.108, .118), (.090, .098), (.066, .070), (.064, .068)], sides=24, res=5)
m.add(sheen(leg.use('skin').surface('smooth')), bones=LEGB + ['hips'], power=6, mirror=True)
FX0 = .21
foot = [ball((.075, .080, .070), 20, 14).move(FX0, .06, .085), tube([(FX0, .03, .15), (FX0, -.06, .11), (FX0, -.20, .072)], [(.066, .07), (.070, .058), (.078, .040)], sides=20, res=5)]
for x, y, r in ((-.055, -.315, .034), (-.012, -.325, .029), (.026, -.312, .027), (.060, -.290, .026)):
    foot.append(tube([(FX0 + x * .8, -.18, .062), (FX0 + x, y + .05, .060), (FX0 + x, y, .050)], [r, r * 1.05, r * .85], sides=14, res=4))
foot = fuse(foot, voxel=.0135, smooth=4, tris=1100)
foot.v[:, 2] = np.maximum(foot.v[:, 2], .030)
m.add(sheen(foot.use('skin').surface('smooth')), 'foot.L', mirror=True)
FT = Cast(foot)
sole = rounded([(.0, .150), (.070, .115), (.078, .02), (.082, -.10), (.105, -.24), (.080, -.345), (.0, -.375), (-.075, -.36), (-.092, -.24), (-.072, -.08), (-.070, .06)], 3)
m.add(tidy(extrude(sole, .034, .008).rot(-90, 0, 0).move(FX0, 0, .018).paint(GOLD).use('metal')), 'foot.L', mirror=True)
for y in (-.10, -.20):
    P, N = around(FT, y, r=.2, n=14, axis=(0, 1, 0), c=(FX0, 0, .04), u=(1, 0, .0), a0=-10, a1=-170)
    m.add(strap(P, N, .040, .010, GOLD if y > -.15 else TURQ, 'metal'), 'foot.L', mirror=True)
ank = lambda u, v: np.stack([.21 + np.sin(u) * np.interp(v, (.17, .24, .34), (.082, .078, .086)), .04 - np.cos(u) * np.interp(v, (.17, .24, .34), (.086, .082, .090)), v], -1)
for a, b, c, h in ((.165, .200, GOLD, .014), (.206, .290, BRONZE, .008), (.296, .335, GOLD, .014)):
    m.add(shell(ank, 0, 2 * math.pi, a, b, 22, 1, c, 'metal', h, wrap=True), 'leg2.L', mirror=True)
for i in range(8):
    a = 2 * math.pi * i / 8
    p = ank(V(a), V(.248))[0]
    m.add(tidy(ball((.018, .018, .008), 10, 6).aim(p + V(math.sin(a), -math.cos(a), 0) * .010, (math.sin(a), -math.cos(a), 0)).paint(GOLD).use('metal')), 'leg2.L', mirror=True)

# ---------------------------------------------------------------- hands with gold claws
HAND = ['hand.L', 'fing.L', 'tip.L', 'thumb.L']
pm = ball((.105 * HS, .108 * HS, .058 * HS), 26, 16)
pm.v = np.array([hq(.085, 0, 0) + AD * p[0] + V(0, p[1], 0) + AN * p[2] for p in pm.v])
gs = [pm, tube([ap(W - .06), ap(W - .01), hq(.05)], [.062, .062, .070], sides=22)]
claws = []
for y, L, r in ((-.088, .190, .036), (-.030, .225, .037), (.030, .215, .036), (.086, .170, .034)):
    r *= HS
    pts = [hq(.10, y * .9, .0), hq(.165, y, .002), hq(.165 + L * .5, y * 1.02, -.004), hq(.165 + L, y * 1.02, -.018)]
    gs.append(tube(pts, [r, r * 1.08, r * .98, r * .80], sides=14, res=5))
    claws.append((pts[-1], unit(pts[-1] - pts[-2]), r * .86, 'tip.L'))
pts = [hq(.02, -.060, -.020), hq(.065, -.112, -.040), hq(.125, -.150, -.055), hq(.175, -.170, -.067)]
gs.append(tube(pts, [.040 * HS, .042 * HS, .038 * HS, .031 * HS], sides=14, res=5))
claws.append((pts[-1], unit(pts[-1] - pts[-2]), .031 * HS, 'thumb.L'))
hand = fuse(gs, voxel=.0112, smooth=5, tris=1700)
m.add(sheen(hand.use('skin').surface('smooth')), bones=HAND, power=7, mirror=True)
for p, d, r, b in claws:
    m.add(tidy(tube([p - d * .020, p + d * .022, p + d * .055 - AN * .008, p + d * .092 - AN * .022], [r * 1.12, r * 1.05, r * .65, 0], sides=12, res=4).paint(GOLD).use('metal')), b, mirror=True)
HD = Cast(hand)
hS = HD.plane(ap(W), (0, 1, 0), tuple(-AD), tuple(-AN))
m.add(patch(rounded([(0, .010), (.040, -.045), (0, -.105), (-.040, -.045)], 4), hS, .008, .02, .003, col=GOLD, mat='metal', dome=.006), 'hand.L', mirror=True)
m.add(patch(rounded([(0, -.010), (.024, -.045), (0, -.085), (-.024, -.045)], 4), hS, .017, .02, .003, col=TURQ, mat='gem', dome=.006), 'hand.L', mirror=True)

# ---------------------------------------------------------------- bracers and arm rings
frame_a = (V(0, 1, 0), AN)
brc = lambda r: (lambda u, v: SH + np.outer(v, AD) + np.outer(np.cos(u) * r(v), frame_a[0]) + np.outer(np.sin(u) * r(v), frame_a[1]))
fr_ = brc(lambda v: np.interp(v, (.70, .78, .90, 1.02), (.112, .108, .090, .080)))
for a, b, c, h in ((.710, .745, GOLD, .014), (.752, .800, HONEY, .006), (.807, .825, GOLD, .012), (.832, .905, TURQ, .006), (.912, .930, GOLD, .012), (.937, .975, HONEY, .006), (.982, 1.015, GOLD, .014)):
    m.add(shell(fr_, 0, 2 * math.pi, a, b, 22, 1, c, 'metal', h, wrap=True), 'arm2.L', mirror=True)
for i in range(9):                             # petals in the turquoise band
    a = 2 * math.pi * i / 9
    g = shell(lambda u, v: fr_(u, .868 + (v) * 1.0), a - .14, a + .14, -.026, .026, 2, 2, GOLD, 'metal', .012)
    m.add(g, 'arm2.L', mirror=True)
ur = brc(lambda v: np.interp(v, (.20, .30, .40), (.137, .130, .108)))
for a, b, c, h in ((.235, .262, GOLD, .014), (.268, .318, HONEY, .006), (.324, .351, GOLD, .014)):
    m.add(shell(ur, 0, 2 * math.pi, a, b, 24, 1, c, 'metal', h, wrap=True), 'arm1.L', mirror=True)
p = ur(V(math.pi / 2), V(.293))[0]
gem_(p + AN * .006, AN, .030, RUBY, '#ff6a6a', 'arm1.L', up=AD, mirror=True)

# ================================================================ broad collar: five ordered rows


def collar(u, v):
    """u: bearing from the front, v: 0 at the neck, 1 at the hem."""
    v = np.maximum(v, 0)
    r = .135 + .335 * v
    fr, sd = np.cos(u), np.abs(np.sin(u))
    x = np.sin(u) * r * (1.0 + .30 * smoothstep(v, 0, .8))
    y = .01 - fr * r * np.where(fr > 0, .93, .86)
    z = 2.875 - .075 * v - .10 * v ** 2 - np.maximum(fr, 0) ** 1.5 * (.02 + .30 * v ** 1.3) - np.maximum(-fr, 0) ** 1.5 * .17 * v ** 1.2 - .03 * sd * v ** 3 - np.where(fr > 0, .05, .03) * np.abs(fr)
    return np.stack([x, y, z], -1)


TAU = 2 * math.pi
INWARD.append(collar)
under = Geo(np.vstack([collar(np.linspace(0, TAU, 72, endpoint=False), np.full(72, v)) - (0, 0, .006) for v in (.0, .25, .5, .75, .97)]),
            [(i + 72 * j, (i + 1) % 72 + 72 * j, (i + 1) % 72 + 72 * (j + 1), i + 72 * (j + 1)) for j in range(4) for i in range(72)], mat='metal', sharp=180)
m.add(tidy(under.paint(GOLD2)), 'chest')
for a, b, h in ((.0, .055, .020), (.245, .285, .016), (.485, .525, .016), (.715, .755, .016)):
    m.add(shell(collar, 0, TAU, a, b, 44, 1, GOLD, 'metal', h, wrap=True), 'chest')
for v0, v1, n, c, c2, ph in ((.065, .235, 18, HONEY, HONEY2, 0), (.295, .475, 22, TURQ3, TURQ2, .5), (.535, .705, 28, HONEY, HONEY2, 0)):
    w = TAU / n
    for i in range(n):
        a = (i + ph) * w
        m.add(shell(collar, a - w * .42, a + w * .42, v0, v1, 1, 2, c, 'gem', .013, bev=.007, col2=c2), 'chest')
n = 28
for i in range(n):                             # the hem: gold drops, every third one lapis
    a, w = TAU * i / n, TAU / n
    drop_ = lambda u, v, a=a, w=w: collar(a + u * w * .46 * np.sqrt(np.maximum(1 - np.maximum((v - .45) / .55, 0) ** 2, .02)) * np.interp(v, (0, .45, 1), (.55, 1, 1)), .765 + v * .245)
    INWARD.append(drop_)
    m.add(shell(drop_, -1, 1, 0, 1, 1, 4, [GOLD, TURQ, GOLD, BRONZE][i % 4], 'metal' if i % 2 == 0 else 'gem', .013, bev=.006), 'chest')
gem_(collar(V(0.), V(.62))[0] + V(0, -.014, .008), (0, -1, .55), .046, '#b30f2e', RUBY, 'chest')

# ================================================================ kilt: crisp pleats under a jewelled apron


def kilt_r(v):
    z = 1.755 - .955 * v
    return z, np.interp(z, (.78, .95, 1.20, 1.55, 1.70, 1.76), (.605, .555, .475, .375, .305, .275))


NP = 22


def kilt(u, v, off=0.0):
    z, r = kilt_r(v)
    t = (u / TAU * NP) % 1
    saw = np.where(t < .78, t / .78, (1 - t) / .22)               # broad face, narrow fold
    r = r + (saw - .5) * (.012 + .050 * v) + off
    z = z + .055 * v * np.maximum(np.cos(u), 0) ** 4 * 0 - .03 * v * np.maximum(-np.cos(u), 0) ** 2
    return np.stack([np.sin(u) * r, .02 - np.cos(u) * r * .88, z], -1)


VS = np.r_[np.linspace(0, .84, 6), .845, .872, .877, .94, .945, 1.0]
CV = [IVORY] * 6 + [GOLD, GOLD, TURQ, TURQ, GOLD, GOLD]
us = np.concatenate([(np.arange(NP) + k) / NP * TAU for k in (0, .30, .60, .78, .89)])
us.sort()
nu, nv = len(us), len(VS)
v_, c_ = [], []
for j, v in enumerate(VS):
    p = kilt(us, np.full(nu, v))
    v_.append(p)
    t = (us / TAU * NP) % 1
    fold = np.where(t < .70, 0, 1.0)
    base = mix(HONEY2, HONEY, np.clip(.25 + .60 * smoothstep(v, .0, .9) + .5 * fold, 0, 1)) if CV[j] == IVORY else np.tile(rgb(CV[j]), (nu, 1)) * (1 - .35 * fold[:, None])
    c_.append(base)
g = Geo(np.vstack(v_), [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i)[::-1] for j in range(nv - 1) for i in range(nu)], mat='cloth', sharp=40)
g.col[:, :3] = np.vstack(c_)
if g.normals()[nu * 3][1] > 0:
    g.f = [q[::-1] for q in g.f]
KB = [f'kilt{i}{k}' for i in range(8) for k in 'ab']
m.add(g.surface('smooth').solidify(.014), bones=KB + ['hips'], power=5)

# Belt: gold, with inlays and a scarab clasp.
belt = lambda u, v: np.stack([np.sin(u) * (.292 + .012 * np.cos(v * 9)), .02 - np.cos(u) * (.258 + .012 * np.cos(v * 9)), 1.725 + v], -1)
m.add(shell(belt, 0, TAU, -.050, .072, 40, 2, GOLD, 'metal', .016, wrap=True), 'hips')
for i in range(16):
    a = TAU * (i + .5) / 16
    m.add(shell(belt, a - .15, a + .15, -.026, .048, 2, 2, BRONZE if i % 2 else TURQ, 'gem', .026, bev=.006), 'hips')

# Apron: overlapping plates that end in a point; a longer sash behind would hide the tail, so the back keeps two short ones.


def tab(path, wd, back=False):
    c = spline(np.array(path, float), 12)
    L = len(c) - 1

    def fn(u, v):
        x = np.clip(v, 0, 1) * L
        p = np.stack([np.interp(x, range(L + 1), c[:, k]) for k in range(3)], -1)
        w = np.interp(v, *wd)
        return np.stack([p[..., 0] + u * w * (-1 if back else 1), p[..., 1] + (1 if not back else -1) * u ** 2 * .035, p[..., 2]], -1)
    return fn


ap_ = tab([(0, -.300, 1.70), (0, -.42, 1.40), (0, -.555, 1.04), (0, -.665, .66)], ((0, .80, .801, 1.0), (.115, .160, .160, .015)))
INWARD.append(ap_)
m.add(shell(ap_, -1.0, 1.0, .0, 1.0, 6, 20, GOLD, 'metal', .020, sink=.004), bones=APR, power=5)
rows = [(.03, .13, HONEY), (.145, .245, TURQ), (.26, .36, HONEY), (.375, .475, TURQ), (.49, .59, HONEY), (.605, .705, TURQ)]
for a, b, c in rows:
    for u0, u1 in ((-.84, -.31), (-.265, .265), (.31, .84)):
        m.add(shell(ap_, u0, u1, a, b, 2, 2, c, 'gem', .030, bev=.006, col2=HONEY2 if c == HONEY else TURQ2), bones=APR, power=5)
m.add(shell(ap_, -.72, .72, .735, .955, 4, 6, '#c4142f', 'gem', .030, bev=.008), bones=APR, power=5)
p = ap_(V(0.), V(.80))[0]
gem_(p + V(0, -.030, 0), (0, -1, .2), .036, TURQ, TURQ2, 'apron3')
for q in (1, -1):                              # two side sashes with gold ends
    a = math.radians(38 * q)
    pth = [(math.sin(a) * r * 1.03, .02 - math.cos(a) * r * .91, z) for z, r in ((1.70, .315), (1.40, .425), (1.12, .510), (.92, .575))]
    e, dn = V(math.cos(a), math.sin(a) * .88, 0), None
    c = spline(np.array(pth), 12)

    def sash(u, v, c=c, e=e):
        x = np.clip(v, 0, 1) * (len(c) - 1)
        p = np.stack([np.interp(x, range(len(c)), c[:, k]) for k in range(3)], -1)
        return p + np.outer(u * np.interp(v, (0, 1), (.042, .060)), e)
    INWARD.append(sash)
    bn = [f'kilt{i}{k}' for i in ((0, 1) if q > 0 else (7, 6)) for k in 'ab'] + ['hips']
    m.add(shell(sash, -1, 1, 0, .80, 2, 9, BRONZE, 'cloth', .026, bev=.008), bones=bn, power=5)
    for a0, b0, cc in ((.81, .85, GOLD), (.86, .93, TURQ), (.94, 1.0, GOLD)):
        m.add(shell(sash, -1.04, 1.04, a0, b0, 2, 1, cc, 'metal', .032, bev=.008), bones=bn, power=5)

# ================================================================ tail: sleek, ringed with gold

tl = tube(TP, [.060, .056, .054, .062, .056, 0], sides=13, res=6)
m.add(sheen(tl.use('skin').surface('smooth')), bones=TAILB, power=5)
TC = Cast(tl)
cv = spline(np.array(TP), 10)
for i, w, c in ((13, .05, GOLD), (27, .034, TURQ), (30, .05, GOLD), (39, .034, GOLD)):
    t = unit(cv[i + 1] - cv[i - 1])
    P, N = around(TC, 0, r=.12, n=20, axis=t, c=cv[i], u=(1, 0, 0))
    m.add(strap(P, N, w, .012, c, 'metal', closed=True), bones=TAILB, power=5)

# ================================================================ armour: smooth gold plates over the dark body

pau = lambda u, v: SH + V(.012, 0, .0) + np.outer(np.sin(v) * np.cos(u) * .172, (0, 1, 0)) + np.outer(np.sin(v) * np.sin(u) * .172, AD) + np.outer(np.cos(v) * .172, unit(AN + V(.35, 0, 0)))
for a, b, c, h in ((.02, .62, GOLD, .020), (.66, 1.02, HONEY, .010), (1.06, 1.30, GOLD, .018)):     # shoulder caps in three rings
    m.add(shell(pau, 0, TAU, a, b, 24, 3 if a < .1 else 1, c, 'metal', h, wrap=True), 'arm1.L', mirror=True)
gem_(pau(V(0.), V(.02))[0] + unit(AN + V(.35, 0, 0)) * .016, unit(AN + V(.35, 0, 0)), .036, TURQ, TURQ2, 'arm1.L', up=(0, 1, 0), mirror=True)


def corset(u, v):
    """Follows the waist: u bearing from the front, v height."""
    d = np.stack([np.sin(u), -np.cos(u)], 1)
    a, b = np.interp(v, (1.76, 1.92, 2.10, 2.30), (.272, .234, .244, .312)), np.interp(v, (1.76, 1.92, 2.10, 2.30), (.232, .190, .196, .232))
    return np.stack([d[:, 0] * a, .015 + d[:, 1] * b, v], -1)


for a, b, c, h in ((1.800, 1.885, GOLD, .022), (1.893, 1.975, HONEY, .017), (1.983, 2.065, GOLD, .022), (2.073, 2.155, HONEY, .017), (2.163, 2.245, GOLD, .022)):
    m.add(shell(corset, 0, TAU, a, b, 40, 1, c, 'metal', h, wrap=True, bev=.010), bones=['hips', 'waist', 'chest'], power=6)
gre = lambda u, v: np.stack([.206 + np.sin(u) * np.interp(v, (.34, .55, .80, .98), (.078, .104, .122, .112)), np.interp(v, (.34, .55, .80, .98), (.04, .035, .012, -.012)) - np.cos(u) * np.interp(v, (.34, .55, .80, .98), (.084, .112, .130, .118)), v], -1)
m.add(shell(gre, -1.75, 1.75, .355, .93, 10, 5, GOLD, 'metal', .014, bev=.010), 'leg2.L', mirror=True)
m.add(shell(gre, -.55, .55, .42, .86, 4, 4, HONEY, 'metal', .026, bev=.010, col2=HONEY2), 'leg2.L', mirror=True)

# ================================================================ head

K = HK
parts = [ball((.128 * K, .165 * K, .128 * K), 34, 22).move(*hp(0, .03, .035)),
         tube([hp(0, -.06, .0), hp(0, -.17, -.030), hp(0, -.30, -.055), hp(0, -.42, -.068), hp(0, -.480, -.070)], np.array([(.100, .092), (.074, .066), (.052, .046), (.041, .035), (.030, .028)]) * K, sides=30, res=7),
         tube([hp(0, -.10, .075), hp(0, -.20, .020), hp(0, -.32, -.022)], np.array([.038, .032, .022]) * K, sides=18, res=5)]
for q in (1, -1):
    parts += [tube([hp(q * .040, -.170, .045), hp(q * .085, -.125, .072), hp(q * .122, -.03, .068)], np.array([.024, .032, .026]) * K, sides=16, res=5),
              ball((.055 * K, .085 * K, .050 * K), 20, 14).move(*hp(q * .082, -.075, -.045))]
skull = fuse(parts, voxel=.0128, smooth=4, tris=5000).use('skin').surface('smooth')
m.add(sheen(skull), 'head')
F = Cast(skull)
jaw = tube([hp(0, .0, -.090), hp(0, -.12, -.108), hp(0, -.27, -.118), hp(0, -.400, -.116), hp(0, -.440, -.110)], np.array([(.066, .034), (.060, .032), (.042, .024), (.028, .018), (.018, .013)]) * K, sides=24, res=6)
m.add(sheen(jaw.use('skin').surface('smooth')), 'jaw')
m.add(tidy(ball((.036 * K, .030 * K, .026 * K), 18, 12).move(*hp(0, -.492, -.052)).paint(INK).use('gem')), 'head')
for q in (1, -1):
    S = F.plane(HC + V(0, 0, 0), (0, -q, 0), (0, 0, 1), (-q, .55, 0))
    E_ = F.plane(hp(q * .070, -.135, .028), (q * .55, 1.0 * .85, 0) if q > 0 else (q * .55, .85, 0), (0, 0, 1), (-q * .85, .55, 0))
    raw = V((-.052, -.020), (-.018, -.030), (.024, -.020), (.054, .010), (.020, .026), (-.022, .014)) * K
    lin = rounded(raw, 4)
    tail_ = np.vstack([spline([(.035, -.026), (.090, -.030), (.150, -.012)], 4), spline([(.144, -.024), (.090, -.047), (.030, -.046)], 4)]) * K
    m.add(patch(grow(lin, .010), E_, .004, .012, .002, col=GOLD, mat='metal'), 'head')
    m.add(patch(tail_, E_, .004, .012, .002, col=GOLD, mat='metal'), 'head')
    m.add(patch(lin, E_, .009, .012, .002, col=INK, mat='skin'), 'head')
    m.add(patch(grow(lin, -.009), E_, .013, .012, .002, col=TURQ2, mat='glow:' + TURQ2, dome=.004), 'head')
    m.add(patch(clip_to(circle(.0088 * K, (.002, .001), 14, .020 * K), grow(raw, -.010)), E_, .019, .012, .001, col=INK, mat='skin'), 'head')
    P = E_(V((-.066, .010), (-.026, .034), (.020, .050), (.066, .038), (.105, .012)) * K, .004)
    m.add(bead(P, V(.006, .011, .013, .011, .004) * K, GOLD, res=4, sides=10, mat='metal'), 'head')
    # mouth line and one long fang
    P = [F.near(hp(q * x, y, z), .001) for x, y, z in ((.034, -.455, -.098), (.046, -.36, -.096), (.062, -.25, -.086), (.078, -.15, -.072))]
    m.add(bead(P, .0055, GOLD2, res=4, sides=8, mat='metal'), 'head')
    m.add(tidy(tube([hp(q * .034, -.425, -.085), hp(q * .037, -.428, -.112), hp(q * .034, -.420, -.142)], V(.011, .009, 0) * K, sides=10, res=4).paint(IVORY).use('bone')), 'head')
# Ears: one crescent section swept to a tall point, gold lined with lapis inside.
u = np.linspace(-1, 1, 15)
sec = np.vstack([np.stack([u, .55 * (1 - u ** 2) + .10 * (1 - u ** 4)], 1), np.stack([u[::-1][1:-1], (.55 * (1 - u ** 2) - .16)[::-1][1:-1]], 1)])
inner = np.arange(len(sec)) >= 15
rings, cols = [], []
EL = .60 * K
for t in np.linspace(0, 1, 23):
    w = .080 * K * (np.interp(t, [0, .30], [.72, 1]) if t < .30 else math.cos(math.pi / 2 * ((t - .30) / .70) ** 1.25))
    if t == 1:
        rings.append(np.array([[0, -.03, EL]]))
        cols.append(mix(BLACK, BLACK, V(0)))
        continue
    rings.append(np.stack([sec[:, 0] * w, sec[:, 1] * w - .03 * t * t, np.full(len(sec), t * EL)], 1))
    c = np.tile(mix(BLACK, BLACK2, .4 * smoothstep(t, .2, 1)), (len(sec), 1))
    ins = inner & (np.abs(sec[:, 0]) < .80) & (t < .84)
    c[ins] = mix(LAPIS, TURQ2, smoothstep(t, .15, .85))
    cols.append(c)
ear = _stitch(rings, True, 180)
ear.col[:sum(len(r) for r in rings), :3] = np.vstack(cols)
E0, E1 = m.bones['ear1.L'][0], m.bones['ear2.L'][1]
ear = tidy(ear.aim(E0 - (0, 0, .02), E1 - E0, (.38, -1, 0))).use('skin')
m.add(ear, bones=['ear1.L', 'ear2.L'], power=4, mirror=True)
EC = Cast(ear)
for t, w in ((.17, .050), (.30, .026)):
    c = E0 + (E1 - E0) * t + V(0, -.004, 0)
    P, N = around(EC, 0, r=.16, n=26, axis=unit(E1 - E0), c=c, u=(1, 0, 0))
    m.add(strap(P, N, w, .009, GOLD, 'metal', closed=True), 'ear1.L', mirror=True)

# ---------------------------------------------------------------- headdress: striped cloth over the skull, lappets in front, a tail behind


def cap(u, v):
    """u: bearing from the front, v: polar angle from the crown."""
    s, c = np.sin(v), np.cos(v)
    r = V(.150, .188, .150) * K
    x, y, z = np.sin(u) * s * r[0], -np.cos(u) * s * r[1], c * r[2]
    y = y + .030 * K
    # flares behind the jaw, like cloth held by the ears
    fl = smoothstep(v, 1.35, 2.2)
    x = x * (1 + .32 * fl)
    return np.stack([x, y, z + .045 * K], -1) + HC


edge = lambda u: np.interp(np.abs(np.degrees((np.asarray(u) + math.pi) % TAU - math.pi)), (0, 35, 60, 80, 100, 180), (58, 62, 78, 118, 132, 128)) * math.pi / 180
capf = lambda u, v: cap(u, v * edge(u))
INWARD += [capf]
NS = 7                                         # stripes run back from the brow band, ring after ring
for i in range(NS):
    a, b = .0 if i == 0 else i / NS, (i + 1) / NS
    lo = max(a, .02)
    m.add(shell(capf, 0, TAU, lo, b, 40, 1, BRONZE if i % 2 else GOLD, 'cloth' if i % 2 else 'metal', .012 if i % 2 else .019, sink=.010, wrap=True), 'head')
bandf = lambda u, v: cap(u, edge(u) * (.985 + v))
INWARD.append(bandf)
m.add(shell(bandf, 0, TAU, -.025, .035, 60, 1, GOLD, 'metal', .030, sink=.012, wrap=True), 'head')
# Sun disc over the brow, held by two horns of gold.
p = capf(V(0.), V(.86))[0]
gem_(p + V(0, -.034, .012), (0, -1, .75), .044 * K, '#c4142f', RUBY, 'head', flat=.5)
for q in (1, -1):
    m.add(tidy(tube([p + V(q * .045, -.030, -.020), p + V(q * .085, -.050, .030), p + V(q * .078, -.046, .090), p + V(q * .046, -.030, .135)], [.013, .016, .012, 0], sides=12, res=5).paint(GOLD).use('metal')), 'head')
lp = [hp(.155, .0, -.030), hp(.185, -.050, -.150), hp(.178, -.135, -.260), hp(.160, -.190, -.400)]


def lap(u, v):
    c = spline(np.array(lp), 10)
    x = np.clip(v, 0, 1) * (len(c) - 1)
    p = np.stack([np.interp(x, range(len(c)), c[:, k]) for k in range(3)], -1)
    w = np.interp(v, (0, .5, 1), (.070, .082, .090)) * K
    return p + np.outer(u * w, unit((.86, -.42, 0))) + np.outer(-(u ** 2) * .022, unit((.42, .86, 0))) * -1


INWARD.append(lap)
for i in range(9):
    a, b = i / 9 + .004, (i + 1) / 9 - .004
    m.add(shell(lap, -1, 1, a, b, 5, 1, BRONZE if i % 2 else GOLD, 'cloth' if i % 2 else 'metal', .016 if i % 2 else .022, sink=.014, bev=.006), bones=['head', 'lap.L'], power=4, mirror=True)
m.add(shell(lap, -1.06, 1.06, 1.0, 1.10, 5, 1, TURQ, 'gem', .026, sink=.016, bev=.006), 'lap.L', mirror=True)
nq = tube([hp(0, .185, -.070), hp(0, .225, -.16), hp(0, .245, -.26), hp(0, .250, -.40)], np.array([(.075, .040), (.060, .034), (.066, .034), (.080, .030)]) * K, sides=18, res=5, cap='flat')
NC = Cast(nq)
m.add(tidy(nq.paint(BRONZE).use('cloth')), bones=['head', 'nem'], power=4)
for k, w in ((-.105, .044), (-.175, .030), (-.225, .030), (-.275, .030), (-.325, .030), (-.385, .046)):
    c = hp(0, float(np.interp(-k, (.07, .16, .26, .40), (.185, .225, .245, .250))), k)
    P, N = around(NC, 0, r=.2, n=28, axis=(0, 0, 1), c=c, u=(1, 0, 0))
    m.add(strap(P, N, w, .009, GOLD, 'metal', closed=True), bones=['head', 'nem'], power=4)

# ================================================================ falcon wings

wt = tube(ARM_, [.050, .062, .066, .058, .030], sides=16, res=5)
m.add(tidy(wt.paint(GOLD).use('metal')), 'wing.L', mirror=True)
WC = Cast(wt)
ac = spline(ARM_, 10)
for i, w, c in ((6, .045, TURQ), (14, .05, BRONZE), (21, .045, TURQ), (28, .05, BRONZE), (34, .045, TURQ)):
    t = unit(ac[i + 1] - ac[i - 1])
    P, N = around(WC, 0, r=.12, n=20, axis=t, c=ac[i], u=(0, 1, 0))
    m.add(strap(P, N, w, .010, c, 'gem', closed=True), 'wing.L', mirror=True)
for i, (o, d, L) in enumerate(QUILLS):
    n = V(0, 1, 0) - d * d[1]
    n = unit(n)                                # the outside of the feather
    lay = lambda gs, off, sc=1.0: [g.aim(o + n * off - d * .035, d, -n) for _, g in gs]
    w = .185 if i < 9 else .165
    k = .010 * (i % 2)
    for g in lay(quill(L, w, HONEY, GOLD3, rim=BRONZE), -.004 * i + k):
        m.add(g, f'quill{i}.L', mirror=True)
    tip = quill(.13, w * .62, TURQ, TURQ2, front=False, rim=TURQ)[0][1]          # a turquoise eye near the end
    m.add(tip.move(0, .008, L - .185).aim(o + n * (-.004 * i + k) - d * .035, d, -n), f'quill{i}.L', mirror=True)
    for g in lay(quill(L * .60, w * .97, HONEY, HONEY2, front=False, rim=BRONZE), .026 - .004 * i + k):
        m.add(g, f'quill{i}.L', mirror=True)
    for g in lay(quill(L * .31, w * .92, TURQ3, TURQ2, front=False), .050 - .004 * i + k):
        m.add(g, f'quill{i}.L', mirror=True)
gem_(ARM_[3] + V(.0, .03, .035), (0, .8, .7), .062, TURQ, TURQ2, 'wing.L', up=(0, 0, 1), mirror=True)
gem_(ARM_[3] + V(.0, -.04, .030), (0, -.9, .5), .050, TURQ, TURQ2, 'wing.L', up=(0, 0, 1), mirror=True)

# ================================================================ scarab between the wings: the centre of his back

SB = V(0, .285, 2.36)
sc = lambda g: g.aim(SB, (0, .10, 1), (0, 1, 0))      # drawn upright, looking backwards (+Y)
bd_ = plate([(0, .20), (.085, .16), (.125, .06), (.130, -.06), (.095, -.17), (0, -.215), (-.095, -.17), (-.130, -.06), (-.125, .06), (-.085, .16)], .05, .085, 6, 4)
m.add(sc(tidy(bd_.paint(GOLD).use('metal'))), 'chest')
for q in (1, -1):
    wc = plate([(q * .010, .045), (q * .100, .045), (q * .112, -.05), (q * .080, -.150), (q * .012, -.195)], .03, .055, 5, 4).move(0, -.062, 0)
    m.add(sc(tidy(wc.grad(TURQ3, TURQ2).use('gem'))), 'chest')
    for a, b, c_ in (((.09, .12), (.19, .19), (.165, .29)), ((.12, .0), (.22, -.01), (.25, -.10)), ((.10, -.12), (.18, -.19), (.17, -.28))):
        m.add(sc(tidy(tube([(q * a[0], .0, a[1]), (q * b[0], -.02, b[1]), (q * c_[0], .0, c_[1])], [.024, .021, .010], sides=12, res=5).paint(GOLD).use('metal'))), 'chest')
hd = plate([(-.075, .060), (.075, .060), (.055, .145), (0, .175), (-.055, .145)], .03, .055, 5, 4).move(0, -.055, 0)
m.add(sc(tidy(hd.grad(TURQ3, TURQ2).use('gem'))), 'chest')
gem_(SB + V(0, .055, .285), (0, 1, .25), .070, '#c4142f', RUBY, 'chest')

# ================================================================ the staff that is a pair of scales

sf = lambda *p: tuple(SO + V(*p))
sfg = lambda g: g.move(*SO)
pole = lathe([(.0001, 0), (.040, .01), (.060, .06), (.040, .14), (.030, .20), (.030, .24)], 24, 4)
m.add(sfg(tidy(pole.paint(GOLD).use('metal'))), 'staff')
m.add(sfg(tidy(lathe([(.029, .22), (.029, 3.16)], 20, 1).paint('#c98a1c').use('gem'))), 'staff')
for z, w in ((.42, .05), (.98, .05), (1.62, .05), (2.42, .05), (2.84, .07)):
    m.add(sfg(tidy(lathe([(.028, z - w), (.043, z - w * .7), (.046, z), (.043, z + w * .7), (.028, z + w)], 12, 2).paint(GOLD).use('metal'))), 'staff')
a = np.linspace(0, TAU * 5, 60)               # a gold line winds up the lower pole; the grip is bound in turquoise
P = np.stack([np.cos(a) * .029, np.sin(a) * .029, np.linspace(.47, 1.55, 60)], 1) + SO
m.add(strap(P, (P - SO) * (1, 1, 0), .022, .006, GOLD, 'metal'), 'staff')
m.add(sfg(tidy(lathe([(.030, 1.68), (.036, 1.70), (.036, 2.34), (.030, 2.36)], 22, 1).paint(TURQ).use('gem'))), 'staff')
# Crown of the pole: an open lotus that holds the beam, and the sun above it.
for i in range(7):
    a = TAU * i / 7
    d = V(math.cos(a), math.sin(a), 0)
    g = quill(.19, .080, TURQ3, TURQ2, front=False)
    for _, x in g:
        m.add(x.aim(SO + d * .030 + V(0, 0, 2.94), d * .42 + V(0, 0, 1), -d), 'staff')
m.add(sfg(tidy(ball(.052, 22, 14).move(0, 0, BEAMZ).paint(GOLD).use('metal'))), 'staff')
m.add(sfg(tidy(lathe([(.026, 3.09), (.026, 3.26), (.040, 3.34), (.022, 3.40)], 20, 2).paint(GOLD).use('metal'))), 'staff')
SUNZ = 3.525
m.add(sfg(tidy(ball((.105, .050, .105), 30, 18).move(0, 0, SUNZ).grad('#ff9a1c', '#ffe066').use('glow:#ffc638'))), 'staff')
m.add(sfg(tidy(ring(.112, .017, 40, 10).rot(90).move(0, 0, SUNZ).paint(GOLD).use('metal'))), 'staff')
for q in (1, -1):                              # small wings on the sun
    for i, (a, L) in enumerate(((78, .30), (96, .26), (115, .20))):
        a = math.radians(a)
        d = V(q * math.sin(a), 0, math.cos(a))
        for _, x in quill(L, .072, (HONEY, TURQ, HONEY)[i], (HONEY2, TURQ2, HONEY2)[i]):
            m.add(x.aim(SO + V(q * .10, .010 * i, SUNZ + .035 - .035 * i), d, (0, -1, 0)), 'staff')
# Beam
BH = .60
bm = tube([sf(-BH, 0, BEAMZ + .025), sf(-BH * .72, 0, BEAMZ - .012), sf(-BH * .3, 0, BEAMZ + .028), sf(0, 0, BEAMZ), sf(BH * .3, 0, BEAMZ + .028), sf(BH * .72, 0, BEAMZ - .012), sf(BH, 0, BEAMZ + .025)],
          [.018, .024, .030, .036, .030, .024, .018], sides=12, res=4)
m.add(tidy(bm.paint(GOLD).use('metal')), 'beam')
for q in (1, -1):
    m.add(sfg(tidy(ball(.036, 18, 12).move(q * BH, 0, BEAMZ + .025).grad(TURQ3, TURQ2).use('gem'))), 'beam')
    m.add(sfg(tidy(lathe([(.020, -.03), (.034, -.018), (.034, .018), (.020, .03)], 18, 2).rot(0, 90).move(q * BH * .5, 0, BEAMZ + .010).paint(BRONZE).use('gem'))), 'beam')
# Pans hang from z = 1 in their own yard: three rods, a bowl
HANG = .62
for n in ('panL', 'panR'):
    o = APART[n] + V(0, 0, 1)
    pg = lambda g: g.move(*o)
    m.add(pg(tidy(ball(.026, 14, 10).paint(GOLD).use('metal'))), n)
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2
        e = V(math.cos(a) * .225, math.sin(a) * .225, -HANG)
        m.add(pg(tidy(tube([(0, 0, -.01), e * .5 + V(0, 0, .0), e], .0095, sides=8, res=1).paint(GOLD).use('metal'))), n)
        m.add(pg(tidy(ball(.020, 12, 8).move(*e).paint(TURQ).use('gem'))), n)
    bowl = lathe([(.0001, -.105), (.09, -.098), (.175, -.062), (.232, .0), (.246, .010), (.240, .022), (.222, .014), (.165, -.040), (.08, -.070), (.0001, -.076)], 28, 2)
    m.add(pg(tidy(bowl.move(0, 0, -HANG).paint(GOLD).use('metal'))), n)
    lz = lambda u, v: np.stack([np.sin(u) * np.interp(v, (-.062, 0), (.180, .233)), -np.cos(u) * np.interp(v, (-.062, 0), (.180, .233)), v - HANG], -1)
    for i in range(8):
        a = TAU * i / 8
        m.add(pg(shell(lz, a - .31, a + .31, -.052, -.010, 2, 1, BRONZE if i % 2 else TURQ, 'gem', .010, bev=.006)), n)
# The feather of truth, upright in the left pan.
o = APART['panL'] + V(0, 0, 1 - HANG - .06)
for _, g in quill(.44, .155, '#e8fbff', TURQ2, rim='#ffffff'):
    g.v[:, 0] += .10 * np.maximum(g.v[:, 2] / .44, 0) ** 2.2
    m.add(g.move(*o).use('glow:#c8fff6'), 'panL')
m.add(tidy(tube([o + V(0, 0, 0), o + V(.012, -.012, .2), o + V(.06, -.012, .36)], [.012, .010, .005], sides=8, res=4).paint(GOLD).use('metal')), 'panL')
# The heart: smooth, ruby, with a gold crown
t = np.linspace(0, TAU, 40, endpoint=False)
hx = 16 * np.sin(t) ** 3 / 17
hz = (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 17
rings = [V((0, -.36, .1))] + [np.stack([hx * k, np.full(40, y), (hz - .1) * k + .1], 1) for k, y in ((.35, -.345), (.62, -.29), (.82, -.20), (.95, -.09), (1, 0), (.95, .09), (.82, .20), (.62, .29), (.35, .345))] + [V((0, .36, .1))]
ht = _stitch(rings, False, 180).scale(.165)
m.add(tidy(ht.move(*HEART0).grad('#b00f35', '#ff5a6a', 'z').use('glow:#ff3a55')), 'heart')
P = np.stack([hx, np.zeros(40), hz], 1) * .165        # set in gold, like a jewel
C_ = V(0, 0, .02)
m.add(strap(P + HEART0, P - C_, .050, .012, GOLD, 'metal', closed=True), 'heart')

# ================================================================ posing: joints from goals

HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
TAIL = {b: Vector(t) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}
FLIP = {'.L': V(1, 1, 1), '.R': V(-1, 1, 1)}
SPRING = {'kilt': (.40, .58, .80), 'apro': (.36, .60, .80), 'tail': (.34, .62, .62), 'lap.': (.42, .58, .92), 'nem': (.42, .58, .90), 'ear1': (.50, .52, .95), 'ear2': (.42, .58, .92),
          'quil': (.46, .52, .93)}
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



# The ready pose: the scales planted at his right, the left hand held out for the heart.
BASE = dict(
    hp=(.0, .02, 1.635), hr=(0, 0, -5),        # hips: place, turn
    cr=(2, 0, -6), er=(-14, 0, 9),              # chest and head turns, in the world
    fl=(.29, -.14, .17, 14, 0, 0),             # feet: ankle place, then yaw, pitch, roll
    fr=(-.30, .14, .17, -26, 0, 0),
    kl=(.30, -1, 0), kr=(-.42, -1, 0),         # where the knees point
    al=(.84, -.70, 2.20), ar=(-.70, -.5, 2.0),         # wrists of the free hands, riding on the chest
    pl=(1, .5, -.9), pr=(-1, .5, -.7),         # where the elbows point
    dl=(.05, -1, .22), nl=(.15, .25, -1),      # free hands: where the fingers point, where the back of the hand looks
    dr=(0, -1, .2), nr=(-.2, .2, 1),
    cl=(9, 12), cu=(30, 30),                  # finger curl, left and right
    gl=(0,), gr=(1,), sl=(1.8,), sr=(GZ,),     # hold of the staff, and where along it
    sg=(-1.14, -.40, GZ), st=(0, 0, 12),       # staff: the point in the right hand, in the world; its turn
    bt=(-5,),                                  # tilt of the beam
    wr=(0, 0, 0), wf=(0,), jw=(0,), hb=(1,), ea=(0,),  # wings: turn, fan; jaw; size of the heart; ears
    tl=(0, 0))                                 # tail: lift, swing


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


def solve(c, f):
    B = Body()
    B.set('root', Quaternion())
    B.set('hips', quat(c['hr']), np.asarray(c['hp']) - np.array(HEAD['hips']))
    B.set('waist', B.R['hips'].slerp(quat(c['cr']), .5))
    B.set('chest', quat(c['cr']))
    hd = quat(c['er'])
    B.set('neck', B.R['chest'].slerp(hd, .45))
    B.set('head', hd)
    B.turn('jaw', quat((float(c['jw'][0]), 0, 0)))
    for q in ('.L', '.R'):
        k = q[1].lower()
        x = c['f' + k]
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, x[:3], c['k' + k], V(0, -1, 0))
        B.set('foot' + q, quat((x[4], x[5], x[3])))
    Rs = quat(c['st'])
    up = np.array(Rs @ Vector((0, 0, 1)))
    onpole = lambda z: np.asarray(c['sg']) + up * (z - float(c['sr'][0]))
    B.place('staff', onpole(GZ), Rs)
    B.turn('beam', quat((0, float(c['bt'][0]), 0)))
    for q in ('.L', '.R'):
        k = q[1].lower()
        g = 1 if q == '.L' else -1
        ad, an, gr = AD * FLIP[q], AN * FLIP[q], GRIP * FLIP[q]
        h0 = np.array(HEAD['hand' + q])
        Rc = B.R['chest']
        sh = np.array(B.X['chest'] + Rc @ (HEAD['arm1' + q] - HEAD['chest']))
        T1 = B.at('chest', c['a' + k])
        R1 = Mq(frame3(np.array(Rc @ Vector(c['d' + k])), np.array(Rc @ Vector(c['n' + k]))) @ frame3(ad, an).T)
        u = float(np.clip(c['g' + k][0], 0, 1))
        if u > 0:
            Pg = onpole(float(c['s' + k][0]))
            arm_ = Pg - sh
            for _ in range(4):
                R2 = Mq(frame3(up, arm_) @ frame3((0, -1, 0), ad).T)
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
        B.turn('clav' + q, Quaternion().slerp(Vector(ad).rotation_difference(Vector(d)), .14))
        B.two('arm1' + q, 'arm2' + q, 'hand' + q, T1, pole, V(0, 1, 0))
        B.set('hand' + q, R1)
        a, b = c['cl' if g > 0 else 'cu']
        a, b, t = a * (1 - u) + 74 * u, b * (1 - u) + 96 * u, 22 * u
        B.turn('fing' + q, Quaternion((0, 1, 0), math.radians(a * g)))
        B.turn('tip' + q, Quaternion((0, 1, 0), math.radians(b * g)))
        B.turn('thumb' + q, Quaternion(Vector(ad), math.radians(-t * 1.6 * g)) @ Quaternion(Vector(an), math.radians(t * g)))
        x = c['wr']
        B.turn('wing' + q, quat((x[0], x[1] * g, x[2] * g)))
        for i in range(NF):
            B.turn(f'quill{i}{q}', Quaternion((0, 1, 0), math.radians(-g * float(c['wf'][0]) * (i / (NF - 1) - .15))))
        B.turn('ear1' + q, quat((float(c['ea'][0]), 0, 0)))
        B.turn('ear2' + q, quat((float(c['ea'][0]) * .6, 0, 0)))
        B.turn('lap' + q, Quaternion())
    B.turn('nem', Quaternion())
    for i, a in enumerate(KA):                 # the kilt goes with the thigh on its side
        q = '.L' if math.sin(math.radians(a)) > 0 else '.R'
        w = .62 * abs(math.sin(math.radians(a))) ** .7
        leg = B.R['hips'].inverted() @ B.R['leg1' + q]
        B.turn(f'kilt{i}a', Quaternion().slerp(leg, w))
        B.turn(f'kilt{i}b', Quaternion())
    for n in APR:
        B.turn(n, Quaternion())
    for i, n in enumerate(TAILB):
        w = 2 * math.pi * f / 90
        B.turn(n, quat((float(c['tl'][0]) * (1 if i == 0 else .35), 0, float(c['tl'][1]) * (.5 + .2 * i) + (2 + 1.6 * i) * math.sin(w - .8 * i))))
    B.hb = float(c['hb'][0])
    B.place('panL', B.at('beam', SO + V(BH, 0, BEAMZ + .025)), Quaternion())
    B.place('panR', B.at('beam', SO + V(-BH, 0, BEAMZ + .025)), Quaternion())
    B.place('heart', (0, 0, 1), Quaternion())
    return B


def pendulum(bodies, L, loop):
    """The pans swing under the beam; the heart rides in its pan."""
    for n in ('panL', 'panR'):
        pin = [np.array(b.X[n]) for b in bodies]
        yaw = [Quaternion((0, 0, 1), b.R['staff'].to_euler('XYZ').z) for b in bodies]
        x, v = pin[0] - V(0, 0, HANG), V(0, 0, 0)
        ang = {}
        for f in (list(range(L)) * 4 if loop else [0] * 40 + list(range(L + 1))):
            for k in range(6):
                v = (v + V(0, 0, -30.) / 180 ** 2 * 1.0) * .985
                x = x + v
                d = x - pin[f]
                nx = pin[f] + d / np.linalg.norm(d) * HANG
                v, x = v + (nx - x), nx
            ang[f] = unit(x - pin[f])
        for f, b in enumerate(bodies):
            d = ang[f if f in ang else 0]
            if not loop:
                e = float(smoothstep(f, L, L - 12))
                d = unit(d * e + V(0, 0, -1) * (1 - e))
            b.place(n, pin[f], Vector((0, 0, -1)).rotation_difference(Vector(d)) @ yaw[f])
    for f, b in enumerate(bodies):
        b.place('heart', b.at('panR', APART['panR'] + V(0, 0, 1 - HANG + .118)), b.R['panR'], b.hb)


def aim(B, b, x):
    p = PAR[b]
    base = B.R[p] @ B.q0[b]
    B.set(b, (base @ (TAIL[b] - HEAD[b])).rotation_difference(x) @ base, B.l[b])


def simulate(bodies, L, loop):
    """Kilt, apron, ears, headdress, tail and feathers follow on springs. A bone's own pose is where its spring pulls to."""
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
    pendulum(bodies, L, loop)
    if gear:
        gear(bodies)
    simulate(bodies, L, loop)
    over = max((b.over, i) for i, b in enumerate(bodies))
    if over[0] > .02:
        print(f'  {name}: {bodies[over[1]].who} is {over[0]:.2f} m too short at frame {over[1]}')
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b]), scale=ST.sc.get(b, 1)) for b in ST.q if b != 'root'} | {b: dict(loc=tuple(HOME - REST[b])) for b in FX})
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

# ================================================================ idle: weighs, breathes, listens

IDLE = 90


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u_ = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['hp'] = c['hp'] + V(.012 * s, 0, -.010 * u_)
    c['hr'] = c['hr'] + V(0, .8 * s, 1.5 * s)
    c['cr'] = c['cr'] + V(-1.8 * u_, -.8 * s, 1.5 * s)
    c['er'] = c['er'] + V(1.5 * u_, 0, 5 * math.sin(w + .5))
    c['al'] = c['al'] + V(0, -.01 * s, .030 * math.sin(w - .4))
    c['cl'] = c['cl'] + V(5 * s, 7 * s)
    c['bt'] = c['bt'] + 7 * math.sin(w)
    c['wf'] = c['wf'] + 5 * u_
    c['wr'] = c['wr'] + V(1.5 * u_, -2.0 * u_, 0)
    beat = sum(math.exp(-((f - x) / 2.2) ** 2) for x in (12, 18, 57, 63))
    c['hb'] = c['hb'] + .16 * beat
    c['ea'] = c['ea'] + (-9 * math.exp(-((f - 36) / 2.0) ** 2) - 7 * math.exp(-((f - 42) / 2.0) ** 2))
    return c


make('idle', IDLE, {}, breathe, loop=True)

# ================================================================ effects

HOT, WARM, COOL = '#fff6c4', '#ffc22e', '#d9780f'
SAND, SAND2, SAND3 = '#f0b445', '#ffe7a0', '#a85c14'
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



def lit(g, dark=SAND3, mid=SAND, light=SAND2, d=(-.35, -.45, .8), al=1.0):
    """Paint light and shade into an unlit effect, so that sand and stone of light have form. Drawn round the origin."""
    k = g.normals() @ unit(d)
    g.col[:, :3] = np.where((k < .15)[:, None], mix(dark, mid, smoothstep(k, -.75, .15)), mix(mid, light, smoothstep(k, .15, .85)))
    g.col[:, 3] = al
    g.v += P0
    return g.use('fx', 55)


def slab(p, q, w, d, k=1.0):
    """A beam of light with square section from p to q; k tapers the far end."""
    p, q = V(*p), V(*q)
    t = unit(q - p)
    s = unit(np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0)))
    n = np.cross(s, t)
    v = [c + s * a * w / 2 * j + n * b * d / 2 * j for c, j in ((p, 1), (q, k)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return Geo(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], sharp=20)


# -- the verdict: rings and a star where the heart lies
fxadd(halo((.30, .305, .37, .375), (RUBY, RUBY, '#ffd0d0', '#ffd0d0'), (0, .95, 1, 0), 40), 'fx_beat')
fxadd(halo((.30, .305, .36, .365), (RUBY, RUBY, '#ffd0d0', '#ffd0d0'), (0, .95, 1, 0), 40, axis='y'), 'fx_beat2')
fxadd(sparkle(.55, .14), 'fx_verdict')

# -- the gate of the west: two worked pylons, a lintel with the winged sun, two leaves, darkness and stars inside.
# Its foot is the origin and both faces are worked. It is modelled at half size and stands at full size in the clip.
GK, DW, DH = .5, .44, 1.04                     # modelling scale, half width and height of the opening
MARB, MARB2, MARB3 = '#e9b04a', '#ffe0a0', '#a8641c'


def stand(g, b):
    g = g.scale(GK)
    g.v += REST[b]
    m.add(g.surface('smooth'), b)


def rr(x0, x1, y, z, g=0.0, r=.05, n=4):
    """A level ring: rectangle with round corners, grown by g."""
    x0, x1, y = x0 - g, x1 + g, y + g
    o = [(cx + r * math.cos(a + t), cy + r * math.sin(a + t), z) for cx, cy, a in ((x1 - r, y - r, 0), (x0 + r, y - r, math.pi / 2), (x0 + r, r - y, math.pi), (x1 - r, r - y, 1.5 * math.pi)) for t in np.linspace(0, math.pi / 2, n)]
    q = []
    for i, a in enumerate(o):                  # the long sides carry points as well, for the veins of the marble
        b = o[(i + 1) % len(o)]
        q += [V(*a) + (V(*b) - V(*a)) * k / 2 for k in range(2)] if i % n == n - 1 else [V(*a)]
    return np.array(q)


def shown(g, d):
    """Without the faces that lie against the wall; d is the way out, one for all or a function of the place."""
    n = g.normals()
    c = np.array([g.v[list(q)].mean(0) for q in g.f])
    fn = np.array([np.cross(g.v[q[1]] - g.v[q[0]], g.v[q[2]] - g.v[q[0]]) for q in g.f])
    o = np.array([d(p) for p in c]) if callable(d) else np.asarray(d, float)[None]
    k = (fn * o).sum(1) > -.25 * np.linalg.norm(fn, axis=1)
    g.f = [q for q, w in zip(g.f, k) if w]
    return g


def marble(g, seed=0):
    x = g.v @ V(3.1, 2.3, 4.7) + seed
    w = np.sin(x * 1.7 + 1.3 * np.sin(g.v @ V(6, -4, 3) + seed)) * .5 + .5
    g.col[:, :3] = mix(MARB, MARB2, .85 * w ** 1.5)
    k = np.exp(-((w - .28) / .07) ** 2)[:, None]
    g.col[:, :3] = g.col[:, :3] * (1 - .30 * k) + .30 * k * rgb(MARB3)[:3]
    return g.use('stone', 45)


PO, PI_, PY, PZ = 1.18, .45, .42, 1.24         # pylon: outer foot, inner side, half depth, height below the cornice
lean = lambda z: .11 * z / PZ
pyl = lambda z, g=0.0: rr(PI_, PO - lean(z), PY - .8 * lean(z), z, g)
cav = lambda t: .115 * (1 - math.cos(t * math.pi / 2))                       # the hollow of an Egyptian cornice
face = lambda x, z, h=0.0: V(x, -(PY - .8 * lean(z)) - h, z)


def boss(o, h, col, col2=None, mat='gem', dome=.012):
    """Smooth relief on the front of a pylon from an outline in x and z."""
    o, c = np.asarray(o, float), np.mean(o, 0)
    ring_ = lambda k, d: [face(*(c + (q - c) * k), d) for q in o]
    g = _stitch([ring_(1, -.006), ring_(1, h * .6), ring_(.93, h), ring_(.45, h + dome), [face(*c, h + dome * 1.15)]], False, 50)
    if (g.normals()[-1] @ V(0, -1, 0)) < 0:
        g.f = [q[::-1] for q in g.f]
    g.paint(col)
    if col2:
        k = smoothstep(g.v[:, 2], o[:, 1].min(), o[:, 1].max())[:, None] if np.ndim(g.v) else 0
        g.col[:, :3] = mix(col, col2, k[:, 0])
    return g.use(mat, 50)


cord_ = lambda pts, r, col=GOLD, sides=6, res=2, closed=False: tube(np.vstack([pts, pts[:1]]) if closed else pts, r, sides=sides, res=res if not closed else 1, cap='none' if closed else 'round', sharp=180).paint(col).use('metal', 180)


def flipped(g):
    g = g.copy()
    g.v[:, 0] *= -1
    g.f = [q[::-1] for q in g.f]
    return g


half = []                                      # the pylon on his left; the other is its mirror image
half.append(marble(_stitch([pyl(0, .07), pyl(.09, .07), pyl(.115, .045), pyl(.13, 0)] + [pyl(z) for z in np.linspace(.42, PZ, 4)] + [pyl(PZ + .04 + .19 * t, cav(t)) for t in (0, .45, .78, 1)], False, 45)))
half.append(_stitch([pyl(PZ + .23, .10), pyl(PZ + .235, .135), pyl(PZ + .285, .135), pyl(PZ + .30, .12), pyl(PZ + .30, .04), pyl(PZ + .285, .03)], False, 40).paint(GOLD).use('metal', 40))
half.append(marble(_stitch([pyl(PZ + .285, .03), pyl(PZ + .285, -.10)], True, 40), 5))
half.append(_stitch([pyl(PZ + .28, -.09), pyl(PZ + .30, -.10), pyl(PZ + .305, -.13)], True, 40).paint(LAPIS).use('gem', 40))
half.append(shown(cord_(pyl(PZ + .02, .012), .028, closed=True), lambda p: V(p[0] - .8, p[1], 0)))
half.append(shown(cord_(pyl(.145, .008), .018, closed=True, sides=5), lambda p: V(p[0] - .8, p[1], 0)))
xm = (PI_ + PO - .07) / 2
pan_ = lambda g=0.0: np.array([(xm + (w + g) * a, z + g * b) for a, b, w, z in ((-1, -1, .20, .27), (1, -1, .20, .27), (1, 1, .165, 1.09), (-1, 1, .165, 1.09))])
for back in (0, 1):
    fr = []
    o = dense(np.array(pan_()), .45)
    fr.append(boss(o, .008, LAPIS3, LAPIS, dome=.002))
    fr.append(shown(cord_(np.array([face(*q, .006) for q in dense(np.array(pan_(.012)), .45)]), .016, closed=True), (0, -1, 0)))
    # the feather he weighs hearts against, in gold on lapis
    ts = np.linspace(0, 1, 9)
    qx = lambda t: xm - .05 + .02 * t + .06 * smoothstep(t, .55, 1)
    zz = .36 + .64 * ts
    wl, wr_ = np.interp(ts, (0, .10, .45, .80, 1), (.015, .050, .078, .085, .050)), np.interp(ts, (0, .10, .45, .80, 1), (.015, .060, .098, .080, -.005))
    drop__ = .07 * smoothstep(ts, .7, 1)
    fr.append(boss([(qx(t) + w, z - k) for t, w, z, k in zip(ts, wr_, zz, drop__)] + [(qx(t) - w, z) for t, w, z in list(zip(ts, wl, zz))[::-1]], .030, HONEY, HONEY2, 'metal', .004))
    fr.append(shown(cord_(np.array([face(qx(t) - .008, z, .036) for t, z in zip(np.linspace(-.12, .95, 6), np.linspace(.29, .965, 6))]), np.linspace(.015, .007, 6), LAPIS3, 5), (0, -1, 0)))
    for i in range(4 if back else 5):          # the vanes, cut slantwise
        for q in (1, -1):
            t = .20 + .15 * i
            z = .36 + .64 * t
            fr.append(shown(cord_(np.array([face(qx(t) - .008, z, .034), face(qx(t) + q * (.060 if q > 0 else .062), z + .050, .030)]), [.006, .003], LAPIS3, 4, 1), (0, -1, 0)))
    for i in range(7):                         # reeds in the hollow of the cornice
        x0 = PI_ + .06 + (PO - lean(PZ) - PI_ - .12) * i / 6
        e = (i / 6 - .5) * .17
        fr.append(tube([V(x0 + e * cav(t) / .115, -(PY - .8 * lean(PZ + .19 * t)) - cav(t) - .004, PZ + .04 + .19 * t) for t in (0, .55, 1)], [.014, .020, .028], sides=5, res=1, cap='none', sharp=180).paint(TURQ if i % 2 else LAPIS).use('gem', 180))
    for g in fr:
        if back:
            g.v[:, 1] *= -1
            g.f = [q[::-1] for q in g.f]
        half.append(g)
gate = half + [flipped(g) for g in half]
LY = .34
gate.append(marble(_stitch([rr(-.47, .47, LY, z, g, .03) for z, g in ((DH, -.10), (DH, 0), (DH + .10, 0), (DH + .20, 0))] + [rr(-.47, .47, LY + cav(t) * .8, DH + .23 + .13 * t, 0, .03) for t in (0, .5, 1)], False, 45), 2))
gate.append(_stitch([rr(-.47, .47, LY + g, DH + z, 0, .02) for z, g in ((.36, .08), (.36, .115), (.41, .115), (.42, .10))], True, 40).paint(GOLD).use('metal', 40))
gate.append(marble(_stitch([rr(-w, w, d, z, 0, .03) for w, d, z in ((.62, .78, 0), (.62, .78, .045), (.60, .76, .055), (.60, .62, .055), (.60, .62, .095), (.58, .60, .105))], True, 45), 4))
for y in (-1, 1):                              # the winged sun, standing free of the lintel on both faces
    A = lambda x, h, z: V(x * -y, y * (.455 + h), z)
    sz = DH + .19
    su = lathe([(.0001, .085), (.07, .076), (.125, .045), (.150, 0)], 16, 1, 180).paint('#ff8a1e')
    su.grad('#e8380f', '#ffc23a', 'y', -.15, .15)
    sn = [su.use('gem', 180), tube(np.array([flo(.160, t) for t in np.linspace(0, TAU, 21)]), .026, sides=6, res=1, cap='none', sharp=180).paint(GOLD).use('metal', 180)]
    for g in sn:
        w_ = g.v.copy()
        g.v = np.array([A(q[0], q[2], sz + q[1]) for q in w_])
        if np.linalg.det(np.stack([A(1, 0, 0) - A(0, 0, 0), V(0, 0, 1), A(0, 1, 0) - A(0, 0, 0)], 1)) < 0:
            g.f = [q[::-1] for q in g.f]
        gate.append(g)
    for q in (1, -1):
        gate.append(shown(cord_(np.array([A(q * x, h, sz + z) for x, h, z in ((.13, .02, .03), (.32, .055, .085), (.60, .06, .085), (.90, .035, .02))]), [.036, .044, .034, .008], GOLD, 7, 2), (0, y, 0)))
        for n, x0, x1, L, col, c2, h in ((8, .20, .80, .27, LAPIS, LAPIS2, .012), (6, .20, .66, .155, TURQ, TURQ2, .036)):
            for i in range(n):
                t = i / (n - 1)
                a = math.radians(-78 + 62 * t ** 1.3)
                r0, d = V(q * (x0 + (x1 - x0) * t), 0, .075 - .06 * t ** 2), V(q * math.cos(a), 0, math.sin(a))
                l = L * (.72 + .28 * math.sin(math.pi * min(t * .8 + .2, 1)))
                g = ball((l / 2, .017, .046 if n == 8 else .044), 7, 4)
                g.col[:, :3] = mix(col, c2, smoothstep(g.v[:, 0], -l * .4, l * .1))
                g.col[:, :3] = np.where((g.v[:, 0] > l * .30)[:, None], rgb(HONEY2)[:3], g.col[:, :3])
                c_ = r0 + d * l * .5
                s_ = V(-d[2], 0, d[0])
                g.v = np.array([A((c_ + d * p_[0] + s_ * p_[2])[0], h + p_[1] + .010 * (i % 2), sz + (c_ + d * p_[0] + s_ * p_[2])[2]) for p_ in g.v])
                k = 0 if (g.normals() * (g.v - g.v.mean(0))).sum() > 0 else 1
                g.f = [f_[::-1] for f_ in g.f] if k else g.f
                gate.append(shown(g.use('gem', 180), (0, y, .3)))
for g in gate:
    stand(g, 'fx_door')
for b, q in (('fx_leafL', 1), ('fx_leafR', -1)):          # drawn from the hinge inwards
    lw = DW - .012
    box = lambda x0, x1, z0, z1, y, bv: [V(-q * x, y, z) for x, z in ((x0 + bv, z0 + bv), (x1 - bv, z0 + bv), (x1 - bv, z1 - bv), (x0 + bv, z1 - bv))]
    stand(_stitch([box(.0, lw, .11, DH - .01, y, bv) for y, bv in ((-.026, .012), (-.018, 0), (.018, 0), (.026, .012))], True, 40).paint(HONEY).use('metal', 40), b)
    for y in (-1, 1):
        for z0, z1 in ((.17, .53), (.61, .97)):
            g = _stitch([box(.055, lw - .05, z0, z1, y * h, bv) for h, bv in ((.02, 0), (.030, .006), (.036, .035))], True, 40).paint(LAPIS)
            stand(g.use('gem', 40), b)
            stand(cord_(np.array(box(.045, lw - .04, z0 - .01, z1 + .01, y * .028, 0)), .011, closed=True, sides=5), b)
            g = ball((.045, .018, .045), 10, 5).move(-q * lw / 2, y * .040, (z0 + z1) / 2).paint(TURQ2)
            if y < 0:
                stand(g.use('gem', 180), b)
# -- night inside: a dark mouth with a deep blue heart and stars at several depths
for y, sg_ in ((-.06, 1), (.06, -1)):
    n = 20
    o = [V(q[0], y, q[1]) for q in dense(np.array([(-DW - .02, .08), (DW + .02, .08), (DW + .02, DH + .01), (-DW - .02, DH + .01)]), .22)]
    c = V(0, y, .60)
    mid_ = [c + (p_ - c) * .5 for p_ in o]
    n = len(o)
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
    fxadd(sheet(o + mid_ + [c], f if sg_ > 0 else [q[::-1] for q in f], ['#04040d'] * n + ['#120f3c'] * n + ['#3a2c9a'], 1), 'fx_glow')
    rs = np.random.RandomState(7)
    for i in range(26):
        x, z = rs.uniform(-.40, .40), rs.uniform(.13, .98)
        r = (.012, .012, .020, .012, .036)[i % 5]
        yy_ = y - sg_ * (.02 + .16 * ((i * .73) % 1))
        o4 = [V(x + r * k * math.cos(a), yy_, z + r * k * math.sin(a)) for a, k in ((TAU * j / 8, 1 if j % 2 == 0 else .26) for j in range(8))]
        fxadd(sheet(o4 + [V(x, yy_, z)], [(j, (j + 1) % 8, 8) for j in range(8)], [(HOT, TURQ2, '#ffffff')[i % 3]] * 8 + ['#ffffff'], 1), 'fx_glow')
fxadd(sheet([(-.42, 0, 0), (.42, 0, 0), (.95, -1.3, 0), (-.95, -1.3, 0)], [(0, 1, 2, 3)], [HOT, HOT, WARM, WARM], [.6, .6, 0, 0]), 'fx_sill')

# -- a flat winged sun, for the moment he arrives
su = ball((.20, .10, .20), 18, 9)
fxadd(lit(su, '#ff7a1c', '#ffd23a', '#fffbe0'), 'fx_sun')
for q in (1, -1):
    for i, (a, L) in enumerate(((74, .86), (88, .78), (102, .66), (117, .50))):
        a = math.radians(a)
        d = V(q * math.sin(a), 0, math.cos(a))
        s = V(math.cos(a), 0, -math.sin(a) * q) * .062
        p, e = d * .20, d * L
        for y in (-.02 - .008 * i, .02 + .008 * i):
            o = [p - s * .7, e - d * .06 - s, e, e - d * .06 + s, p + s * .7]
            c1, c2 = ((LAPIS, LAPIS2) if i % 2 else (TURQ, TURQ2))
            fxadd(sheet([x * (1, 0, 1) + (0, y * 1.0, 0) for x in o], [(0, 1, 2, 3, 4)], [c1, c2, HOT, c2, c1], 1), 'fx_sun')

# -- the beam, one metre long from its tip at the origin back along +Y; the clip stretches it. A thin white core,
#    two see-through sleeves, ribbons of sand wound about it and grains that ride along.
BL = 3.4                                       # its length at the blow: what is round must be drawn shorter by this
for R, c, al, sd in ((.055, '#ffffff', .95, 10), (.125, HOT, .42, 14), (.23, WARM, .20, 18)):
    yy = np.array([0, .03, .10, .5, .93, 1.0])
    k = np.array([.15, .7, 1, 1, .9, .7])
    g = _stitch([np.stack([np.cos(t_ := np.linspace(0, TAU, sd, endpoint=False)) * R * w, np.full(sd, y), np.sin(t_) * R * w], 1) for y, w in zip(yy, k)], False, 180)
    g.paint(c)
    g.col[:, 3] = al
    g.v += P0
    fxadd(g.use('fx', 180), 'fx_col')
for b, n, R, w, c in (('fx_twist', 3, .21, .032, (HOT, WARM, SAND)), ('fx_twist2', 2, .30, .015, (TURQ2, TURQ2, TURQ))):
    for i in range(n):
        fxadd(tongue([pol((R + .05 * math.sin(t * 5)) * min(1, .3 + 5 * t), TAU * i / n + t * TAU * 1.5, t) for t in np.linspace(0, 1, 22)], w, (.65, .5, 0), c, 3, 1, prof=(0, 1, 1, 1, .8, .6, 0)), b)
for i in range(26):
    t, a = (i + .5) / 26, i * 2.4
    g = lathe([(.0001, -.05), (.015, 0), (.0001, .05)], 3, 1, 5).rot(90, 0, 0)
    g.v[:, 1] /= BL
    g.v += pol(.13 + .30 * ((i * .618) % 1) * (.6 + .4 * t), a, t)
    fxadd(lit(g, SAND3, WARM, '#fffbe0'), 'fx_grit')
fxadd(sparkle(.50, .13, sides=4), 'fx_tip')
fxadd(halo((.16, .17, .20, .30), (HOT, HOT, WARM, WARM), (0, .9, .5, 0), 24, axis='y'), 'fx_tip')
# -- the blow: sand stands up like a crown, a sun looks up at the camera, rings and grains
for b, n, R, H_, w, c in (('fx_blast', 9, 1.45, 1.25, .30, ('#fff0bd', SAND2, SAND)), ('fx_blast2', 7, .80, 1.75, .24, (HOT, WARM, SAND))):
    for i in range(n):
        a = TAU * i / n + (.2 if b == 'fx_blast2' else 0)
        k = 1 if i % 2 else .82
        fxadd(tongue([flo(.10, a, -.2), flo(R * .45, a + .06, H_ * .45 * k), flo(R * .82, a + .14, H_ * .9 * k), flo(R * 1.12, a + .22, H_ * .95 * k), flo(R * 1.32, a + .28, H_ * .62 * k)], w * .62, (.45, .28, .0), c, 6, 1, prof=(.5, 1, .85, .5, 0)), b)
for i in range(16):
    a = TAU * i / 16
    o = [flo(.62, a - .11), flo(1.42 if i % 2 == 0 else 1.10, a), flo(.62, a + .11)]
    fxadd(sheet(o, [(0, 1, 2)], [WARM, HOT if i % 2 else TURQ2, WARM], [.55, .9, .55]), 'fx_ray')
fxadd(halo((.0, .30, .305, .52, .525, .60), (HOT, HOT, WARM, WARM, TURQ, TURQ2), (.7, .1, .55, .15, .9, .9), 40, z=.02), 'fx_ray')
fxadd(halo((.90, .905, .985, .99), (TURQ, TURQ, HOT, HOT), (0, .95, 1, 0), 56), 'fx_shock')
fxadd(halo((.62, .625, .70, .705), (WARM, WARM, HOT, HOT), (0, 1, 1, 0), 56), 'fx_ground')
fxadd(halo((.90, .905, 1.0, 1.005), (COOL, COOL, WARM, WARM), (0, 1, 1, 0), 56), 'fx_ground')
for i in range(12):                            # twelve hours round the seal
    a = TAU * i / 12
    o = [flo(.735, a - .10, .004), flo(.735, a + .10, .004), flo(.87, a, .004)]
    fxadd(sheet(o, [(0, 1, 2)], TURQ2 if i % 3 == 0 else HOT, 1), 'fx_ground')
for i in range(18):
    a, z = TAU * i * .382, math.sin(i * 2.4)
    d = unit(flo(1, a, .5 * z + .35))
    r = .95 + .5 * ((i * .618) % 1)
    g = lathe([(.0001, -.085), (.052, 0), (.0001, .085)], 4, 1, 5).rot(30 * i, 47 * i, 0)
    g.v += d * r
    fxadd(lit(g, *((TURQ3, TURQ, '#d8fffa') if i % 3 == 0 else (SAND3, WARM, '#fffbe0'))), 'fx_grain')

# -- the pyramid: stone courses of light round P0, foot at the origin
PB, PH = 2.40, 5.30                            # half base and height
CN = [V(-1, -1, 0), V(1, -1, 0), V(1, 1, 0), V(-1, 1, 0)]
half = lambda z: PB * (1 - z / PH)
cr_ = lambda i, z: CN[i % 4] * half(z) + V(0, 0, z)
TIER = [(0, 1.45), (1.45, 2.85), (2.85, 4.16)]
for k, (z0, z1) in enumerate(TIER):
    b = f'fx_pyr{k + 1}'
    for i in range(4):
        fxadd(sheet([cr_(i, z0), cr_(i + 1, z0), cr_(i + 1, z1), cr_(i, z1)], [(0, 1, 2, 3)], [TURQ, TURQ, TURQ2, TURQ2], [.20, .20, .10, .10]), b)
        g = slab(cr_(i, z0) * 1.0, cr_(i, z1), .085 - .014 * k, .085 - .014 * k, .85)
        fxadd(lit(g, '#d9860f', '#ffd040', '#fff8d0'), b)
        fxadd(lit(slab(cr_(i, z1), cr_(i + 1, z1), .055, .055), '#d9860f', '#ffd040', '#fff8d0'), b)
        zm = (z0 + z1) / 2
        rows = ((zm, 1),)
        for z, _ in rows:                      # one joint line across the course, uprights in a running bond
            p, q = cr_(i, z), cr_(i + 1, z)
            up = unit(cr_(i, z1) + cr_(i + 1, z1) - cr_(i, z0) - cr_(i + 1, z0)) * .014
            fxadd(sheet([p - up, q - up, q + up, p + up], [(0, 1, 2, 3)], HOT, .75), b)
            n = 3 - k
            for j in range(n):
                for za, zb, sh_ in ((z0, z, 0), (z, z1, .5)):
                    t = (j + .5 + sh_) / n if j + .5 + sh_ < n else None
                    if t is None:
                        continue
                    a0, a1 = cr_(i, za) * (1 - t) + cr_(i + 1, za) * t, cr_(i, zb) * (1 - t) + cr_(i + 1, zb) * t
                    e = unit(CN[(i + 1) % 4] - CN[i]) * .012
                    fxadd(sheet([a0 - e, a0 + e, a1 + e, a1 - e], [(0, 1, 2, 3)], HOT, .6), b)
z = TIER[-1][1]
cap_ = Geo([*(CN[i] * half(z) for i in range(4)), V(0, 0, PH - z)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], sharp=10)
fxadd(lit(cap_, '#e08a10', '#ffd23a', '#fffbe0'), 'fx_cap')
for w, c, zz in ((1.10, WARM, .0), (1.045, HOT, .006)):
    k0 = 1.0 if w > 1.05 else 1.025
    v = [c_ * PB * k0 + V(0, 0, zz) for c_ in CN] + [c_ * PB * w + V(0, 0, zz) for c_ in CN]
    fxadd(sheet(v, [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], c, 1), 'fx_base')
for i in range(4):                             # triangles of light point outwards along the foot
    for j in range(7):
        t = (j + .5) / 7
        p = (CN[i] * (1 - t) + CN[(i + 1) % 4] * t) * PB * 1.14
        e, o = unit(CN[(i + 1) % 4] - CN[i]) * .10, unit(CN[(i + 1) % 4] + CN[i]) * .20
        fxadd(sheet([p - e, p + e, p + o], [(0, 1, 2)], [TURQ, TURQ, TURQ2], 1), 'fx_base')
# A winged sun on each face, at the height of his chest.
for i in range(4):
    n = unit(cr_(i, 0) + cr_(i + 1, 0)) * 1.0
    s = unit(CN[(i + 1) % 4] - CN[i])
    up = unit(V(0, 0, PH) - n * PB)
    c = n * half(2.12) + V(0, 0, 2.12) + np.cross(s, up) * .04
    pt = lambda a, b, l=0.0: c + s * a + up * b + np.cross(s, up) * l
    ci = np.linspace(0, TAU, 20, endpoint=False)
    for r, cl_, l in ((.27, WARM, 0), (.20, RUBY, .012)):
        fxadd(sheet([pt(math.cos(t) * r, math.sin(t) * r, l) for t in ci] + [pt(0, 0, l + .02)], [(j, (j + 1) % 20, 20) for j in range(20)], cl_, 1), 'fx_eye')
    for q in (1, -1):
        for j, (a, L) in enumerate(((8, .98), (-8, .86), (-25, .68))):
            a = math.radians(a)
            d, e = V(math.cos(a) * q, math.sin(a)), V(-math.sin(a) * q, math.cos(a)) * .055
            o = [d * .31 - e, d * (L - .06) - e, d * L, d * (L - .06) + e, d * .31 + e]
            fxadd(sheet([pt(*x) for x in o], [(0, 1, 2, 3, 4)], [WARM, HOT, HOT, HOT, WARM] if j % 2 == 0 else [TURQ, TURQ2, TURQ2, TURQ2, TURQ], 1), 'fx_eye')
# A square ripple that runs up the faces when the blow lands.
v = [c_ * PB * k + V(0, 0, zz) for k, zz in ((1.02, 0), (1.02 - .10, .10 * PH)) for c_ in CN]
fxadd(sheet(v, [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], [HOT] * 4 + [TURQ2] * 4, .95), 'fx_puls')

# ================================================================ attack: weighs the heart, finds it wanting, opens the door

HIT, L_ATT = 48, 88
DOOR = V(0, -3.0, 0)
GOAL = V(0, -6.35, 1.45)
ATT = {
    5: dict(hp=(.0, .03, 1.59), hr=(3, 0, -8), cr=(7, 0, -12), er=(0, 0, 0), sg=(-1.10, -.42, GZ), al=(.66, -.56, 1.98), wf=(-6,)),
    13: dict(hp=(-.02, .04, 1.66), hr=(-2, 0, 2), cr=(-6, 0, 2), er=(-14, 0, -14), sg=(-1.02, -.52, 2.62), st=(-4, 0, 14), wr=(-4, -10, 4), wf=(14,), bt=(4,), al=(.60, -.50, 2.05), tl=(8, 4)),
    22: dict(hp=(-.02, .04, 1.665), cr=(-6, 0, 3), er=(-12, 0, -22), sg=(-1.02, -.54, 2.64), st=(-4, 0, 14), wr=(-5, -11, 4), wf=(16,), bt=(-24,), ea=(-8,)),
    27: dict(hp=(-.01, .05, 1.655), cr=(-7, 0, -4), er=(-9, 0, -8), sg=(-1.02, -.52, 2.62), bt=(-21,), al=(.52, -.40, 2.72), dl=(0, -.35, 1), nl=(.1, .9, .4), cl=(4, 6), pl=(1, .5, -.5), wr=(-7, -14, 8), wf=(22,)),
    32: dict(hp=(.02, .14, 1.59), hr=(-4, 0, -14), cr=(-12, 0, -24), er=(-6, 0, 2), sg=(-1.06, -.10, 2.60), st=(-8, 0, 6), bt=(-20,), al=(.62, -.10, 2.78), wr=(-10, -14, 16), wf=(26,), ea=(10,),
             fl=(.29, -.14, .17, 14, 0, 0), kl=(.3, -1, 0)),
    36: dict(hp=(-.02, -.20, 1.50), hr=(8, 0, 12), cr=(16, 0, 14), er=(-6, 0, 4), sg=(-1.02, -.86, 2.10), st=(10, 0, 14), bt=(-26,), al=(.26, -1.02, 2.46), dl=(-.1, -.25, 1), nl=(0, 1, .25), cl=(-4, -2), pl=(1, .2, -.5),
             wr=(6, 6, -14), wf=(8,), jw=(16,), fl=(.27, -.52, .17, 8, 0, 0), kl=(.25, -1, 0), tl=(-10, -6), ea=(16,)),
    HIT: dict(hp=(-.02, -.22, 1.49), hr=(8, 0, 14), cr=(17, 0, 16), er=(-8, 0, 4), sg=(-1.02, -.88, 2.09), st=(10, 0, 14), bt=(-18,), al=(.26, -1.03, 2.46), dl=(-.1, -.25, 1), nl=(0, 1, .25), cl=(-4, -2), pl=(1, .2, -.5),
              wr=(4, 4, -10), wf=(12,), jw=(17,), fl=(.27, -.52, .17, 8, 0, 0), kl=(.25, -1, 0), ea=(14,)),
    58: dict(hp=(-.02, -.19, 1.51), hr=(6, 0, 10), cr=(12, 0, 10), er=(-8, 0, 4), sg=(-1.04, -.80, 2.10), st=(8, 0, 14), bt=(-10,), al=(.32, -.98, 2.40), dl=(-.1, -.4, 1), nl=(0, 1, .3), cl=(6, 8), jw=(4,), fl=(.27, -.52, .17, 8, 0, 0), kl=(.25, -1, 0), wr=(2, 0, -4), wf=(8,)),
    65: dict(hp=(.0, -.10, 1.60), cr=(4, 0, 2), er=(-9, 0, 6), sg=(-1.10, -.55, 2.22), st=(2, 0, 12), fl=(.28, -.34, .27, 10, 10, 0), al=(.58, -.84, 2.24), dl=(0, -.9, .6), nl=(.1, .6, -.6), bt=(4,), jw=(0,)),
    72: dict(hp=(.0, .02, 1.60), hr=(1, 0, -5), cr=(5, 0, -6), er=(-4, 0, 9), sg=(-1.14, -.40, GZ), fl=(.29, -.14, .17, 14, 0, 0), bt=(-10,)),
    79: dict(hp=(.0, .02, 1.64), cr=(1, 0, -6), bt=(-2,)),
}


def attack_fx(B):
    pan = lambda f: np.array(B[f].X['heart']) + V(0, 0, .02)
    up = lambda f, a, b: float(smoothstep(f, a, b))
    out = [('fx_beat', 14, 21, lambda f, t: (pan(f), (0, 0, 0), .7 + 1.0 * t if t < 1 else 0)),
           ('fx_beat2', 20, 28, lambda f, t: (pan(f), (0, 0, 0), (.7 + 1.5 * t ** .7) * (1 - smoothstep(t, .6, 1)))),
           ('fx_verdict', 20, 28, lambda f, t: (pan(f), (0, 0, 8 * f), pop(t, .3, .5) * 1.4))]
    # the gate rises out of the ground, opens, and sinks back
    gz = lambda f: V(1, 1, max(up(f, 17, 26) * (1 - up(f, 62, 69)), .001)) * (1 if f < 69 else 0)
    ga = lambda f: V(up(f, 16, 21), up(f, 16, 21), 1)
    turn = lambda f: 108 * up(f, 27, 34) * (1 - up(f, 56, 62))
    LY_ = V(0, -.30, 0)
    out.append(('fx_door', 17, 69, lambda f, t: (DOOR, (0, 0, 0), gz(f) * ga(f) / GK)))
    out.append(('fx_glow', 17, 69, lambda f, t: (DOOR, (0, 0, 0), gz(f) * ga(f))))
    for b, q in (('fx_leafL', 1), ('fx_leafR', -1)):
        out.append((b, 17, 69, lambda f, t, q=q: (DOOR + LY_ + (q * DW, 0, 0) * ga(f), (0, 0, -q * turn(f)), gz(f) * ga(f) / GK)))
    out.append(('fx_sill', 28, 62, lambda f, t: (DOOR + (0, -.78, .02), (0, 0, 0), V(1, 1, 1) * up(f, 28, 35) * (1 - up(f, 56, 62)))))
    # the beam
    S0 = DOOR + V(0, -.10, .60)
    trk = lambda f: S0 + (GOAL - S0) * float(np.interp(f, (35, 37, 41, 45, HIT), (.02, .08, .36, .76, 1.0)))
    ahead = Vector((0, -1, 0)).rotation_difference(Vector(unit(GOAL - S0)))
    out.append(('fx_tip', 35, 58, lambda f, t: (trk(min(f, HIT)), ahead @ quat((0, 24 * f, 0)), float(np.interp(f, (35, 38, 47, 49, 52, 58), (.2, .8, 1.0, 1.9, 1.3, 0))))))

    def beam(f, w=1.0, spin=0.0):
        a, b = trk(min(f, HIT)), S0
        b = b + (a - b) * up(f, 53, 60)        # at the end it runs out of the gate and into the target
        d = b - a
        return a, Vector((0, 1, 0)).rotation_difference(Vector(unit(d))) @ Quaternion((0, 1, 0), math.radians(spin * f)), V(1, 0, 1) * w * (1 + .06 * math.sin(f * 2.1)) * float(np.interp(f, (35, 39, 47, 49, 54, 60), (.35, .85, 1.0, 1.3, 1.0, .15))) + V(0, max(np.linalg.norm(d), .01), 0)
    out.append(('fx_col', 36, 60, lambda f, t: beam(f, 1, 11)))
    out.append(('fx_twist', 36, 60, lambda f, t: beam(f, 1, 24)))
    out.append(('fx_twist2', 37, 59, lambda f, t: beam(f, 1, -19)))
    out.append(('fx_grit', 36, 60, lambda f, t: beam(f, 1.1, 15)))
    # the blow
    G0 = V(GOAL[0], GOAL[1], .9)
    out.append(('fx_blast', HIT, 64, lambda f, t: (G0 - (0, 0, .25 * t), (0, 0, 26 * t), V(1, 1, 1) * float(np.interp(f - HIT, (0, 2, 5, 10, 16), (.45, 1.0, 1.18, 1.05, .04))))))
    out.append(('fx_blast2', HIT, 60, lambda f, t: (G0, (0, 0, -40 * t), float(np.interp(f - HIT, (0, 2, 4, 12), (.5, 1.15, 1.2, .04))))))
    out.append(('fx_ray', HIT, 62, lambda f, t: (GOAL + (0, 0, .85), (0, 0, 60 * t), float(np.interp(f - HIT, (0, 2, 4, 9, 14), (.4, 1.05, 1.15, 1.0, .04))))))
    out.append(('fx_shock', HIT + 1, 58, lambda f, t: (GOAL + (0, 0, .1), (0, 0, 0), (.6 + 1.6 * t ** .6) * (1 - smoothstep(t, .75, 1)))))
    out.append(('fx_ground', HIT, 67, lambda f, t: (V(GOAL[0], GOAL[1], .025), (0, 0, 75 * t), 1.75 * up(f, HIT - 1, HIT + 5) * (1 - up(f, 61, 67)))))
    out.append(('fx_grain', HIT + 1, 66, lambda f, t: (GOAL + (0, 0, .9 * t - 1.6 * t * t), (0, 0, 50 * t), (.5 + 1.2 * t ** .55) * (1 - smoothstep(t, .75, 1)))))
    return out


make('attack', L_ATT, ATT, fx=attack_fx, hit=HIT)

# ================================================================ defend: raises the scales, and a pyramid of light rises round him

L_DEF, BLOW = 70, 32
hold = dict(fl=(.36, -.26, .17, 18, 0, 0), fr=(-.34, .24, .17, -34, 0, 0), kl=(.4, -1, 0), kr=(-.55, -1, 0), st=(0, 9, -32), dl=(0, -.12, 1), nl=(0, 1, .12), cl=(-2, 0), pl=(1, .3, -.6))
DEF = {
    5: dict(hp=(.0, .04, 1.56), hr=(4, 0, -8), cr=(9, 0, -12), er=(2, 0, 4), wf=(-8,), al=(.60, -.56, 2.0), sg=(-1.10, -.42, GZ + .02)),
    13: dict(hp=(.0, .06, 1.50), hr=(2, 0, -4), cr=(-2, 0, -2), er=(-10, 0, 2), sg=(-.74, -.62, 2.06), al=(.36, -.92, 2.44), wr=(2, 22, -20), wf=(-52,), bt=(6,), ea=(6,), **hold),
    22: dict(hp=(.0, .06, 1.49), hr=(2, 0, -4), cr=(0, 0, -2), er=(-9, 0, 2), sg=(-.74, -.62, 2.05), al=(.36, -.92, 2.43), wr=(3, 24, -22), wf=(-60,), bt=(-3,), ea=(6,), **hold),
    BLOW - 1: dict(hp=(.0, .06, 1.49), hr=(2, 0, -4), cr=(0, 0, -2), er=(-9, 0, 2), sg=(-.74, -.62, 2.05), al=(.36, -.92, 2.43), wr=(3, 24, -22), wf=(-60,), bt=(3,), ea=(6,), **hold),
    BLOW + 2: dict(hp=(.0, .13, 1.45), hr=(0, 0, -6), cr=(-7, 0, -6), er=(-3, 0, 4), sg=(-.74, -.55, 2.03), al=(.36, -.80, 2.42), wr=(4, 30, -28), wf=(-66,), bt=(12,), ea=(18,), **hold),
    42: dict(hp=(.0, .06, 1.50), hr=(2, 0, -4), cr=(1, 0, -2), er=(-10, 0, 2), sg=(-.74, -.62, 2.05), al=(.36, -.92, 2.43), wr=(3, 24, -22), wf=(-60,), bt=(-6,), ea=(6,), **hold),
    52: dict(hp=(.0, .05, 1.52), hr=(2, 0, -4), cr=(0, 0, -3), er=(-10, 0, 3), sg=(-.80, -.60, 2.08), al=(.40, -.90, 2.40), wr=(2, 14, -14), wf=(-36,), bt=(3,), ea=(2,), **hold),
    60: dict(hp=(.0, .03, 1.60), hr=(0, 0, -5), cr=(4, 0, -6), er=(-4, 0, 7), sg=(-1.14, -.40, GZ), wr=(0, -4, 4), wf=(6,), bt=(-10,), al=(.66, -.74, 2.20), dl=(.05, -1, .5), nl=(.15, .5, -.8)),
}


def defend_fx(B):
    G_ = V(0, -.05, .02)
    up = lambda f, a, b: float(smoothstep(f, a, b))
    kick = lambda f: 1 + .035 * math.exp(-((f - BLOW - 1) / 1.8) ** 2)
    out = [('fx_base', 6, 61, lambda f, t: (G_, (0, 0, 90 * (1 - up(f, 5, 13))), V(1, 1, 1) * up(f, 5, 12) * (1 - up(f, 55, 61)) * (2 - kick(f)) ** -1))]
    for k, (z0, z1) in enumerate(TIER):        # each course slides up out of the one below, the capstone lands last
        a, z = 8 + 4 * k, 58 - 3 * k
        out.append((f'fx_pyr{k + 1}', a, z, lambda f, t, a=a, z=z, z0=z0, z1=z1: (G_ + V(0, 0, -(z1 - z0) * .8 * (1 - up(f, a - 1, a + 5)) * (z0 > 0)), (0, 0, 0), V(kick(f), kick(f), max(up(f, a - 1, a + 5 if z0 == 0 else a + 1) * (1 - up(f, z - 5, z)), .001)) * (1 if f < z else 0))))
    ztop = TIER[-1][1]
    out.append(('fx_cap', 18, 49, lambda f, t: (G_ + V(0, 0, ztop + .9 * (1 - up(f, 17, 24)) ** 2 + .25 * up(f, 44, 50)), (0, 0, 90 * (1 - up(f, 17, 24))), up(f, 17, 21) * (1 - up(f, 44, 49)) * kick(f))))
    out.append(('fx_eye', 21, 50, lambda f, t: (G_, (0, 0, 0), V(1, 1, 1) * (kick(f) * 1.0 if 21 <= f < 48 else .001))))
    out.append(('fx_puls', BLOW, BLOW + 10, lambda f, t: (G_ + V(0, 0, PH * .86 * t), (0, 0, 0), max(1 - .86 * t, .01) * (1.015 if t < 1 else 0))))
    out.append(('fx_verdict', 21, 28, lambda f, t: (G_ + V(0, 0, PH - .1), (0, 0, 9 * f), pop(t, .3, .5) * 1.3)))
    out.append(('fx_grain', BLOW + 1, BLOW + 12, lambda f, t: (V(0, -1.55, 1.6 - 1.1 * t * t), (0, 0, 40 * t), (.35 + .75 * t ** .6) * (1 - smoothstep(t, .7, 1)))))
    return out


make('defend', L_DEF, DEF, fx=defend_fx, guard=(20, 46))

# ================================================================ summon: kneels inside his own wings, throws them open, plants the scales

L_SUM, PLANT = 64, 46
kneel = dict(fl=(.30, -.46, .17, 12, 0, 0), fr=(-.32, .52, .27, -20, 38, 0), kl=(.35, -1, 0), kr=(-.45, -1, -.1), sg=(-.74, -.62, 1.80), st=(0, 0, 0),
             al=(.30, -.86, 2.10), dl=(-.6, -.6, .5), nl=(.3, -1, .1), cl=(20, 24), pl=(1, .3, -.6), wr=(3, 26, -24), wf=(-62,), hb=(0,))
SUM = {
    0: dict(hp=(.0, .06, 1.16), hr=(10, 0, -4), cr=(26, 0, -6), er=(30, 0, -4), ea=(24,), **kneel),
    16: dict(hp=(.0, .06, 1.15), hr=(10, 0, -4), cr=(27, 0, -6), er=(29, 0, -4), ea=(24,), **kneel),
    25: dict(hp=(.0, .06, 1.18), hr=(8, 0, -4), cr=(22, 0, -5), er=(-6, 0, 0), ea=(0,), **kneel),
    38: dict(hp=(-.01, .03, 1.655), hr=(-2, 0, 0), cr=(-9, 0, 0), er=(-16, 0, 3), sg=(-1.02, -.52, 2.62), st=(-4, 0, 10), al=(.92, -.36, 2.30), dl=(.5, -.7, .4), nl=(.2, .3, -1), wr=(-10, -20, 10), wf=(26,), ea=(-10,), hb=(0,),
             fl=(.29, -.16, .17, 14, 0, 0), fr=(-.30, .16, .17, -26, 0, 0)),
    41: dict(hp=(-.01, .03, 1.66), cr=(-9, 0, 0), er=(-15, 0, 4), sg=(-1.02, -.52, 2.64), st=(-4, 0, 10), al=(.92, -.38, 2.30), wr=(-11, -21, 11), wf=(28,), hb=(0,)),
    PLANT: dict(hp=(.0, .02, 1.57), hr=(4, 0, -5), cr=(9, 0, -7), er=(-10, 0, 7), sg=(-1.14, -.40, GZ), bt=(12,), wr=(3, 8, -4), wf=(6,), hb=(.3,)),
    52: dict(hp=(.0, .02, 1.64), cr=(1, 0, -6), bt=(-14,), wr=(-2, -4, 2), wf=(6,), hb=(1.25,)),
    57: dict(bt=(0,), hb=(1,)),
}


def arrive(f, c):
    """The last frames run into the first breath of the idle clip."""
    if f > L_SUM - 12:
        w, c2 = float(smoothstep(f, L_SUM - 12, L_SUM)), breathe(0, {n: np.array(v, float) for n, v in c.items()})
        c = {n: c[n] + (c2[n] - c[n]) * w for n in c}
    return c


def summon_fx(B):
    up = lambda f, a, b: float(smoothstep(f, a, b))
    pan = lambda f: np.array(B[f].X['heart']) + V(0, 0, .02)
    foot = V(-1.14, -.40, .04)
    crown = lambda f: V(0, .55, 3.95 + .20 * up(f, 26, 40))
    return [('fx_ground', 14, 61, lambda f, t: (V(0, -.02, .02), (0, 0, 70 * t), 1.75 * up(f, 13, 26) * (1 - up(f, 54, 61)))),
            ('fx_sun', 27, 56, lambda f, t: (crown(f), (0, 0, 0), 1.25 * up(f, 26, 36) * (1 - up(f, 49, 56)))),
            ('fx_shock', PLANT, PLANT + 10, lambda f, t: (foot, (0, 0, 0), (.4 + 1.5 * t ** .6) * (1 - smoothstep(t, .75, 1)))),
            ('fx_grain', PLANT, PLANT + 13, lambda f, t: (foot + (0, 0, .3 + .5 * t - .9 * t * t), (0, 0, 50 * t), (.3 + .75 * t ** .55) * (1 - smoothstep(t, .7, 1)))),
            ('fx_beat2', 50, 58, lambda f, t: (pan(f), (0, 0, 0), (.5 + 1.1 * t ** .7) * (1 - smoothstep(t, .6, 1))))]


make('summon', L_SUM, SUM, arrive, fx=summon_fx)

declutter()
if '--count' in sys.argv:
    t = {}
    for g in m.parts:
        k = ('fx ' if g.fx else '') + '+'.join(g.w[1][:2])
        t[k] = t.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print(sorted(t.items(), key=lambda x: -x[1])[:45])

CARD = dict(clip='attack', frame=13, yaw=16, pitch=5, zoom=1.17, shift=(0, -.018))

if __name__ == '__main__':
    m.finish(card=CARD)
