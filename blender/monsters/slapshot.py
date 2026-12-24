"""Slapshot Yeti, Goalkeeper of the Glacier: a shaggy ice hockey goalkeeper.

Fur is built from about a hundred broad, round-tipped locks that carry their own weights: the root follows the body, the tip follows a
fur bone. Limbs are not posed joint by joint: each clip says where the hips, skates, stick and catching glove are, and
`solve` finds the rest. Fur, belt, medal and laces then trail behind on springs.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy  # noqa: F401  (first: it provides mathutils)
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.geometry import delaunay_2d_cdt
from forge import *

ICE, GLOW = '#4fd8ff', 'glow:#4fd8ff'
KIT, KIT2 = '#f47b20', '#e2660f'          # the Sports deck plays in orange
TRIM, TRIM2 = '#22273a', '#141726'        # one dark trim
WHITE, WHITE2, CREAM = '#f3f5f8', '#ccd5df', '#fbe9c4'
SKIN, SKIN2 = '#3f8fd2', '#86c8f0'
GOLD, STEEL = '#ffbe3d', '#dfe9f2'
FUR = [('#a9bccd', '#dfe8f0', '#ffffff'), ('#b7c8d6', '#e9f0f5', '#ffffff'), ('#c4d3df', '#f1f5f9', '#ffffff'), ('#8a9fb3', '#bccbd9', '#e4ecf3')]
V = lambda *a: np.array(a, float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def frame3(a, b):
    """Matrix whose first column is a and whose second is b made square to a."""
    a = unit(a)
    b = np.asarray(b, float)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


class Yeti(Monster):
    """Adds ready-made weights: g.w = ('custom', bone names, one row of weights a vertex)."""

    def _weights(s, g):
        if g.w[0] != 'custom':
            return super()._weights(g)
        out = {}
        for i, n in enumerate(g.w[1]):
            out[n] = out.get(n, 0) + g.w[2][:, i]
        return out


m = Yeti('slapshot', 'Slapshot Yeti, Goalkeeper of the Glacier', deck='Sports', attribute='WATER', type='Beast', level=5,
         atk=1900, defense=2700, accent=ICE, range='ranged',
         lore='The rink is a frozen lake no summer has ever reached, and the crease is his. '
              'He has kept a clean sheet for nine hundred winters, and he returns every shot harder than it came.')

# ================================================================ skeleton

DROP = 35  # how far the arms hang in the pose they are modelled in
SH = V(.56, .03, 1.98)
UA, FA = .50, .48
ca, sa = math.cos(math.radians(DROP)), math.sin(math.radians(DROP))


def ap(x, y=0, z=0):
    """A point of the left arm: x along it from the shoulder, y back, z up -> model space."""
    return SH + V(x * ca + z * sa, y, -x * sa + z * ca)


def arm(g):
    """Place a part that was modelled along the arm."""
    g.v = g.v @ np.array([[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]]) + SH
    return g


HC = V(0, -.36, 2.36)     # middle of the head
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .03, 1.12), (0, .03, 1.30), 'root')
m.bone('waist', (0, .03, 1.30), (0, .04, 1.58), 'hips')
m.bone('chest', (0, .04, 1.58), (0, .05, 2.02), 'waist')
m.bone('neck', (0, -.08, 2.06), (0, -.22, 2.20), 'chest')
m.bone('head', (0, -.22, 2.20), (0, -.22, 2.70), 'neck')
m.bone('jaw', (0, -.24, 2.24), (0, -.62, 2.13), 'head')
m.bone('clav.L', (.16, .04, 2.0), tuple(SH), 'chest')
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(UA + FA)), 'arm1.L')
m.bone('hand.L', tuple(ap(UA + FA)), tuple(ap(UA + FA + .22)), 'arm2.L')
m.bone('leg1.L', (.27, .03, 1.10), (.34, -.03, .66), 'hips')
m.bone('leg2.L', (.34, -.03, .66), (.36, .03, .24), 'leg1.L')
m.bone('foot.L', (.36, .03, .24), (.38, -.26, .16), 'leg2.L')
# Fur, one bone for each clump that swings.
m.bone('furA.L', (.34, -.20, 2.04), (.50, -.42, 1.86), 'chest')      # mantle: front, side, back
m.bone('furB.L', (.60, .00, 2.16), (.92, -.02, 2.02), 'clav.L')
m.bone('furC.L', (.30, .34, 2.06), (.46, .60, 1.86), 'chest')
m.bone('furD.L', tuple(ap(.42, 0, -.14)), tuple(ap(.50, 0, -.42)), 'arm1.L')
m.bone('furE.L', tuple(ap(.66, 0, -.14)), tuple(ap(.78, 0, -.44)), 'arm2.L')
m.bone('furF.L', tuple(ap(.66, 0, .14)), tuple(ap(.90, 0, .30)), 'arm2.L')
m.bone('furG.L', (.38, .16, .56), (.44, .34, .30), 'leg2.L')
m.mirror_bones()
GRIP_W = V(-1, 1, 1) * ap(1.13, .075, 0)
m.bone('stick', tuple(GRIP_W), tuple(GRIP_W + V(-sa, 0, ca) * .3), 'hand.R')
m.bone('stk1', tuple(GRIP_W + V(sa, 0, -ca) * .20), tuple(GRIP_W + V(sa, 0, -ca) * .60), 'stick')
m.bone('stk2', tuple(GRIP_W + V(sa, 0, -ca) * .60), tuple(GRIP_W + V(sa, 0, -ca) * .95), 'stk1')
m.bone('gfing', tuple(ap(1.08, .05, 0)), tuple(ap(1.40, .0, 0)), 'hand.L')
m.bone('gthumb', tuple(ap(1.08, .05, .02)), tuple(ap(1.2, .0, .28)), 'hand.L')
m.bone('furH', (0, .46, 1.98), (0, .66, 1.72), 'chest')
m.bone('beard1', (0, -.52, 2.10), (0, -.60, 1.92), 'jaw')
m.bone('beard2', (0, -.60, 1.92), (0, -.60, 1.70), 'beard1')
m.bone('crest1', (0, -.22, 2.72), (0, -.10, 2.90), 'head')
m.bone('crest2', (0, -.02, 2.56), (0, .22, 2.50), 'head')

# ================================================================ modelling helpers


def join(parts):
    """Join parts that share a material (keeps weights if they are all custom and share bones)."""
    out = parts[0].copy()
    if len(parts) > 1:
        n, V_, F_, C_, P_ = 0, [], [], [], []
        for g in parts:
            V_.append(g.v)
            F_ += [tuple(i + n for i in q) for q in g.f]
            C_.append(g.col)
            P_.append(g._p0())
            n += len(g.v)
        out = Geo(np.vstack(V_), F_, np.vstack(C_), parts[0].mat, parts[0].sharp)
        out.p0, out.surf = np.vstack(P_), parts[0].surf
    return out


def inside(p, o):
    """Are the 2D points p inside the closed outline o?"""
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
    return spline(np.vstack([o, o[:1]]), res)[:-1]


def edge_dist(p, o):
    """Distance from the 2D points p to the closed outline o."""
    a, b = o[None], np.roll(o, -1, 0)[None]
    ab = b - a
    t = np.clip(((p[:, None] - a) * ab).sum(2) / ((ab ** 2).sum(2) + 1e-12), 0, 1)
    return np.linalg.norm(p[:, None] - a - ab * t[..., None], axis=2).min(1)


def resample(o, dens):
    q = []
    for a, b in zip(o, np.roll(o, -1, 0)):
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / dens)))
        q += [a + (b - a) * j / k for j in range(k)]
    return np.array(q)


def patch(o, S, t=.008, dens=.06, deep=.008, bev=.005, col=WHITE, mat='cloth', hole=None, puff=0.0, soft=.05, sharp=40):
    """A flat shape laid on a curved surface. o: outline [(u, v)...]; S(uv, h) -> points, h above the surface.
    puff: extra height in the middle, like a stuffed cushion, rising over `soft` metres from the edge.
    deep=0 leaves the sides off: a painted marking without an ink line."""
    o = resample(ccw(o), dens)
    k = len(o)
    e = np.roll(o, -1, 0) - np.roll(o, 1, 0)
    n = np.stack([-e[:, 1], e[:, 0]], 1) / (np.linalg.norm(e, axis=1)[:, None] + 1e-9)
    i_ = o + n * bev if deep else o
    lo, hi = o.min(0), o.max(0)
    g = np.stack(np.meshgrid(np.arange(lo[0] + dens / 2, hi[0], dens), np.arange(lo[1] + dens / 2, hi[1], dens)), -1).reshape(-1, 2)
    rim = [i_]
    E = [(j, (j + 1) % k) for j in range(k)]
    if puff:                       # one more ring inside the edge, to round the cushion
        rg = o + n * (bev + soft * .35)
        if inside(rg, i_).all() and edge_dist(rg, i_).min() > soft * .15:
            rim.append(rg)
    ho = None
    if hole is not None:
        ho = resample(ccw(hole), dens)
        s = sum(len(x) for x in rim)
        E += [(s + j, s + (j + 1) % len(ho)) for j in range(len(ho))]
        rim.append(ho)
    P = np.vstack(rim)
    if len(g):
        ok = inside(g, i_) & (np.linalg.norm(g[:, None] - P[None], axis=2).min(1) > dens * .45)
        if ho is not None:
            ok &= ~inside(g, ho)
        P = np.vstack([P, g[ok]])
    vo, _, fo, ids, _, _ = delaunay_2d_cdt([Vector(x) for x in P], E, [], 1, 1e-6, True)
    v2 = np.array([tuple(x) for x in vo])
    if ho is not None:
        mid = np.array([v2[list(x)].mean(0) for x in fo])
        fo = [x for x, w in zip(fo, inside(mid, ho)) if not w]
    f = [tuple(x) for x in fo]
    h = t + (puff * np.sin(np.pi / 2 * np.clip(edge_dist(v2, i_) / soft, 0, 1)) if puff else 0)
    top = S(v2, h)
    up = S(v2, t + .02) - S(v2, t)
    v = top
    s = sum(np.dot(np.cross(v[x[1]] - v[x[0]], v[x[2]] - v[x[0]]), up[x[0]]) for x in f)
    f1 = [x[::-1] for x in f] if s < 0 else f
    uv = v2
    if deep:
        where = {j: q for q, i in enumerate(ids) for j in i}
        nv = len(v2)
        v = np.vstack([top, S(o, t * .35), S(o, -deep)])
        r, f2 = [where[j] for j in range(k)], []
        for j in range(k):
            j2 = (j + 1) % k
            f2.append((r[j], nv + j, nv + j2, r[j2]))
            f2.append((nv + j, nv + k + j, nv + k + j2, nv + j2))
        x = f2[0]
        s2 = np.dot(np.cross(v[x[1]] - v[x[0]], v[x[2]] - v[x[0]]), S(o[:1], t)[0] - S(i_[:1], t)[0])
        f1 = f1 + ([x[::-1] for x in f2] if s2 < 0 else f2)
        uv = np.vstack([v2, o, o])
    gg = Geo(v, f1, mat=mat, sharp=sharp)
    gg.p0 = np.stack([uv[:, 0], np.zeros(len(uv)), uv[:, 1]], 1)
    return gg.paint(col)


def grid(P, uv, cell=None, pal=(WHITE,), keep=None, mat='cloth', closed=False, sharp=180):
    """Mesh from an array of points (rows, columns, 3). cell: colour number of each face; colours meet in a clean line."""
    r, c = P.shape[:2]
    cc = c if closed else c - 1
    cell = np.zeros((r - 1, cc), int) if cell is None else cell
    ids, v, col, p0, f = {}, [], [], [], []
    pal = [rgb(x) for x in pal]

    def vid(i, j, k):
        j = j % c
        if (i, j, k) not in ids:
            ids[i, j, k] = len(v)
            v.append(P[i, j])
            col.append((*pal[k], 1))
            p0.append((uv[i, j, 0], 0, uv[i, j, 1]))
        return ids[i, j, k]
    for i in range(r - 1):
        for j in range(cc):
            if keep is None or keep[i, j]:
                k = cell[i, j]
                f.append((vid(i, j, k), vid(i, j + 1, k), vid(i + 1, j + 1, k), vid(i + 1, j, k)))
    g = Geo(np.array(v), f, np.array(col), mat, sharp)
    g.p0 = np.array(p0)
    return g


def strap(p, w, t, c, res=3, up=(0, 0, 1), surf='leather', **kw):
    """A flat band with rounded edges along the points p; w: half width along `up`, t: half thickness."""
    sec = [(-t, -w * .8), (-t * .6, -w), (t * .6, -w), (t, -w * .8), (t, w * .8), (t * .6, w), (-t * .6, w), (-t, w * .8)]
    return tube(p, 1, res=res, section=sec, up=up, cap=kw.pop('cap', 'flat'), sharp=kw.pop('sharp', 50)).paint(c).use('cloth').surface(surf)


def hoop(P, r, sides=8):
    """A closed tube through the points P, without a seam."""
    P = np.asarray(P, float)
    k, t = len(P), np.roll(P, -1, 0) - np.roll(P, 1, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = P - P.mean(0)
    n -= t * (n * t).sum(1)[:, None]
    n /= np.linalg.norm(n, axis=1)[:, None]
    b = np.cross(t, n)
    a = np.arange(sides) * 2 * np.pi / sides
    v = (P[:, None] + (n[:, None] * np.cos(a)[None, :, None] + b[:, None] * np.sin(a)[None, :, None]) * r).reshape(-1, 3)
    f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) % k * sides + (j + 1) % sides, (i + 1) % k * sides + j) for i in range(k) for j in range(sides)]
    a_, c = v[list(f[0])], P[0]
    if np.dot(np.cross(a_[1] - a_[0], a_[2] - a_[0]), a_[0] - c) < 0:
        f = [q[::-1] for q in f]
    return Geo(v, f, sharp=180)


def cord(path, r=.014, col=CREAM, sides=7, res=3, cap='flat'):
    return tube(path, r, sides=sides, res=res, cap=cap).paint(col).use('cloth').surface('smooth')


class Fur:
    """Collects sculpted locks and turns them into one part with its own weights."""
    def __init__(s):
        s.g, s.w = [], []

    def lock(s, base, d, n, L, W, body, fur=None, tone=0, curl=.15, sway=0.0, T=.34, give=.85, sides=10):
        """A smooth, full lock with a round tip. base, direction it grows, outward normal, length, width.
        body: {bone: weight} at the root; fur: the bone its tip follows. curl > 0 lifts the tip; sway bends it sideways."""
        t = np.array([0, .16, .36, .56, .74, .87, .96, 1.0])
        L = L * 1.10
        p = np.stack([sway * L * (2.0 * t ** 2 - .75 * np.sin(np.pi * t) * .7), -curl * L * (t ** 2 - .45 * t), t * L], 1)
        w = np.array([.78, .98, 1.0, .87, .64, .41, .21, 0]) * W / 2
        h = np.array([.60, .90, 1.0, .90, .68, .44, .22, 0]) * W * T
        g = tube(p, np.stack([w, h], 1), sides=sides, res=1, up=(0, 1, 0), cap='none', sharp=180)
        tt = np.clip(g.p0[:, 2] / g.p0[:, 2].max(), 0, 1)
        c0, c1, c2 = FUR[tone]
        g.col[:, :3] = np.where((tt < .45)[:, None], mix(c0, c1, smoothstep(tt, .02, .45)), mix(c1, c2, smoothstep(tt, .42, .85)))
        g.aim(np.asarray(base) - unit(n) * W * .12, d, n)
        s.g.append(g)
        s.w.append((body, fur, smoothstep(tt, .0, .9) * give if fur else tt * 0))
        return g

    def geo(s, mat='skin', surf=('smooth', 1.0, 1.0)):
        names = sorted({n for b, f, _ in s.w for n in (*b, *([f] if f else []))})
        rows = []
        for b, f, t in s.w:
            r = np.zeros((len(t), len(names)))
            tot = sum(b.values())
            for n, x in b.items():
                r[:, names.index(n)] += x / tot * (1 - t)
            if f:
                r[:, names.index(f)] += t
            rows.append(r)
        g = join(s.g).use(mat, 180).surface(*surf)
        g.w = ('custom', names, np.vstack(rows))
        return g


def near(p, bones, power=5):
    """Weights of a point among bones, as the kit's own skinning does it."""
    d = []
    for n in bones:
        a, b, _ = m.bones[n]
        ab = b - a
        t = np.clip(np.dot(p - a, ab) / (ab @ ab), 0, 1)
        d.append(np.linalg.norm(p - a - t * ab) + 1e-3)
    w = (min(d) / np.array(d)) ** power
    w = np.where(w < .06, 0, w)
    k = np.sort(w)[-3] if len(w) > 3 else 0
    return {n: float(x) for n, x in zip(bones, w) if x > 0 and x >= k}


# ================================================================ torso and jersey

_s = spline(np.array([  # height, half width, depth in front, depth behind
    (.95, .555, .475, .455), (1.05, .535, .45, .43), (1.15, .50, .41, .39), (1.25, .475, .395, .37), (1.40, .52, .45, .40), (1.58, .58, .475, .45),
    (1.76, .62, .45, .50), (1.90, .60, .40, .505), (2.00, .52, .33, .46), (2.07, .40, .27, .40), (2.13, .29, .23, .30)]), 6)
JZ, JA, JF, JB = _s.T


def J(uv, h=0.0):
    """Jersey: u metres round from the middle of the chest to his left, v height -> points."""
    uv = np.asarray(uv, float)
    ph, z = uv[:, 0] / .55, uv[:, 1]
    a, f, b = (np.interp(z, JZ, q) for q in (JA, JF, JB))
    s, c = np.sin(ph), np.cos(ph)
    e = 2 / 2.4
    x = np.sign(s) * np.abs(s) ** e
    y = -np.sign(c) * np.abs(c) ** e
    d = np.where(y < 0, f, b)
    # Soft folds: a flared hem, and a few long pulls from the belt up to the armpits.
    fold = np.sin(ph * 8 + .4) * .020 * smoothstep(z, 1.18, .98)
    fold += np.sin(ph * 6 + (z - 1.3) * 5 * np.sign(s)) * .012 * smoothstep(z, 1.26, 1.36) * smoothstep(z, 1.75, 1.45) * smoothstep(np.abs(s), .35, .8)
    r = 1 + (fold + h) / .5
    return np.stack([x * a * r, .03 + y * d * r, z], 1)


NU = 60
us = np.linspace(-math.pi, math.pi, NU, endpoint=False) * .55
rows = [.955, .985, 1.035, 1.085, 1.12, 1.17, 1.25, 1.31, 1.40, 1.49, 1.58, 1.67, 1.76, 1.84, 1.90, 1.915, 1.955, 2.0, 2.04, 2.08, 2.11]
UV = np.stack([np.stack([us, np.full(NU, z)], 1) for z in rows])
P = np.stack([J(q) for q in UV])
band = np.zeros((len(rows) - 1, NU), int)
band[0] = band[3] = 2
band[1:3] = 1
TB = ['hips', 'waist', 'chest', 'clav.L', 'clav.R', 'leg1.L', 'leg1.R']


def worn(g):
    """Weights for everything sewn to the jersey: by height, so that the belt line stays with the hips."""
    x, z = g.v[:, 0], g.v[:, 2]
    up, top = smoothstep(z, 1.27, 1.48), smoothstep(z, 1.50, 1.78)
    cl = smoothstep(z, 1.84, 2.02) * smoothstep(np.abs(x), .18, .50) * .65
    leg = smoothstep(z, 1.18, .96) * smoothstep(np.abs(x), .02, .25) * .45
    W = [(1 - up) * (1 - leg), up * (1 - top), top * (1 - cl), cl * (x > 0), cl * (x <= 0), leg * (1 - up) * (x > 0), leg * (1 - up) * (x <= 0)]
    g = g.copy()
    g.w = ('custom', TB, np.stack(W, 1))
    return m.add(g)


worn(grid(P, UV, band, (KIT, TRIM, WHITE), closed=True).surface('weave', 1.6))
_r = np.vstack([P[0], P[0][:1]])
worn(hoop(_r[:-1], .013, 5).paint(WHITE).use('cloth').surface('smooth'))

# ---------------------------------------------------------------- sleeves and arms


def tubegrid(cx, r, ang=36, fold=0.0):
    """Points of a sleeve in the arm's own axes: cx positions along x, r (up, side) radii at each."""
    a = np.linspace(0, 2 * np.pi, ang, endpoint=False)
    P, UV = np.zeros((len(cx), ang, 3)), np.zeros((len(cx), ang, 2))
    for i, (x, (ru, rv)) in enumerate(zip(cx, r)):
        k = 1 + fold * np.sin(a * 5 + .6) * smoothstep(x, .2, .42)
        P[i] = np.stack([np.full(ang, 1.0) * x, -np.sin(a) * rv * k, np.cos(a) * ru * k], 1)
        UV[i] = np.stack([a * .24, np.full(ang, x)], 1)
    return P, UV


cx = [-.20, -.13, -.06, .0, .06, .12, .18, .235, .26, .30, .34, .365, .40, .425]
rr = [(.20, .22), (.235, .25), (.256, .268), (.265, .275), (.262, .272), (.253, .264), (.243, .256), (.240, .254), (.240, .254), (.244, .258), (.250, .264), (.255, .269), (.262, .276), (.266, .280)]
P, UV = tubegrid(cx, rr, 36, .035)
band = np.repeat(np.array([0, 0, 0, 0, 0, 0, 0, 3, 1, 1, 3, 0, 3])[:, None], 36, 1)
sl = grid(P, UV, band, (KIT, TRIM, TRIM, WHITE), closed=True).surface('weave', 1.6)
sl.f = [q[::-1] for q in sl.f]
m.add(arm(sl), bones=['chest', 'clav.L', 'arm1.L'], power=3, mirror=True)
m.add(arm(hoop(P[-1], .013, 6).paint(WHITE).use('cloth').surface('smooth')), 'arm1.L', mirror=True)
up = tube([(-.05, 0, 0), (.25, 0, -.01), (.50, 0, 0)], [(.17, .17), (.17, .18), (.15, .15)], sides=12, res=3).paint('#cfdbe5')
lo = tube([(.46, 0, 0), (.62, 0, -.01), (.80, 0, 0), (.89, 0, 0)], [(.15, .15), (.17, .18), (.14, .145), (.095, .095)], sides=12, res=3).paint('#cfdbe5')
m.add(arm(up).surface('smooth'), 'arm1.L', mirror=True)
m.add(arm(lo).surface('smooth'), 'arm2.L', mirror=True)

# ---------------------------------------------------------------- legs, trousers

th = tube([(.24, .04, 1.14), (.31, .0, .86), (.34, -.02, .62)], [.20, .19, .15], sides=12, res=3).paint(FUR[0][0])
sh = tube([(.34, -.02, .70), (.35, .03, .46), (.36, .03, .22)], [.145, .15, .11], sides=12, res=3).paint(FUR[0][0])
m.add(th.surface('smooth'), 'leg1.L', mirror=True)
m.add(sh.surface('smooth'), 'leg2.L', mirror=True)
seat = fuse([ball((.40, .34, .24), 20, 10).move(0, .03, 1.10), tube([(.2, .03, 1.1), (.30, .0, .86)], [.25, .26], sides=16),
             tube([(-.2, .03, 1.1), (-.30, .0, .86)], [.25, .26], sides=16)], voxel=.045, smooth=5, tris=700).paint(TRIM).use('cloth')
m.add(seat, bones=['hips', 'leg1.L', 'leg1.R'], power=4)


def pants(ph, z, h=0.0):
    """Left trouser leg: ph angle from the front towards the outside, z height."""
    c = np.stack([np.interp(z, [.62, 1.14], [.335, .22]), np.interp(z, [.62, 1.14], [-.01, .03])], -1)
    r = np.interp(z, [.66, .72, .80, .92, 1.05, 1.14], [.262, .280, .290, .294, .29, .27]) + h
    r = r + .010 * np.abs(np.sin(ph * 3)) ** .6          # long padded panels
    return np.stack([c[..., 0] + np.sin(ph) * r, c[..., 1] - np.cos(ph) * r * 1.04, z], -1)


na = 36
a = np.linspace(-np.pi, np.pi, na, endpoint=False)
zs = [1.14, 1.06, .98, .91, .85, .80, .765, .755, .72, .69, .675]
P = np.stack([pants(a, np.full(na, z)) for z in zs])
UV = np.stack([np.stack([a * .28, np.full(na, z)], 1) for z in zs])
cell = np.zeros((len(zs) - 1, na), int)
am = a + np.pi / na
cell[:, np.abs(am - 1.35) < .34] = 2
cell[:, np.abs(am - 1.35) < .22] = 1
cell[7:, :] = 1
cell[6, :] = 2
m.add(grid(P, UV, cell, (KIT2, TRIM, WHITE), closed=True).surface('weave', 1.4), bones=['hips', 'leg1.L'], power=3, mirror=True)

# the hand, stick and glove meet here
GRIP = V(1.13, .075, 0)      # where the shaft crosses the hand, in the arm's own axes
HEEL = .95                   # from the grip to the heel of the blade

# ---------------------------------------------------------------- leg pads

PC = .355                    # middle of the left shin
_s = spline(np.array([  # height, front, half width
    (.13, -.275, .165), (.20, -.262, .188), (.28, -.235, .190), (.42, -.215, .200), (.58, -.232, .218), (.68, -.248, .228), (.80, -.248, .228), (.95, -.222, .212),
    (1.04, -.195, .182), (1.11, -.150, .110)]), 5)
FZ, FY, FW = _s.T
DEP = .085


def PF(uv, h=0.0):
    """Front of the left pad: u metres outwards from its middle, v height."""
    uv = np.asarray(uv, float)
    y, w = np.interp(uv[:, 1], FZ, FY), np.interp(uv[:, 1], FZ, FW)
    k = np.clip(np.abs(uv[:, 0]) / w, 0, 1)
    dy = DEP * (1 - (1 - k ** 4) ** .25) * .9
    return np.stack([PC + uv[:, 0], y + dy - h, uv[:, 1]], 1)


def pad():
    """The left leg pad: board, knee rolls, painted shin, outer roll, straps and buckles."""
    A = lambda g: m.add(g, 'leg2.L', mirror=True)
    G = 'bone'           # a soft gloss
    na = 24
    zs = np.concatenate([[.13, .145], np.linspace(.18, 1.02, 14), [1.055, 1.085, 1.105, 1.112]])
    a = np.linspace(0, 2 * np.pi, na, endpoint=False)
    P, UV = np.zeros((len(zs), na, 3)), np.zeros((len(zs), na, 2))
    for i, z in enumerate(zs):
        w, y = np.interp(z, FZ, FW), np.interp(z, FZ, FY)
        k = .6 if i in (0, len(zs) - 1) else 1
        c, s = np.cos(a), np.sin(a)
        P[i] = np.stack([PC + np.sign(c) * np.abs(c) ** .5 * w * (.92 if k < 1 else 1), y + DEP + np.sign(s) * np.abs(s) ** .5 * DEP * k, np.full(na, z)], 1)
        UV[i] = np.stack([a * .1, np.full(na, z)], 1)
    b = grid(P, UV, None, (KIT,), closed=True)
    n = len(b.v)
    p0 = b.p0
    b = Geo(np.vstack([b.v, P[0].mean(0), P[-1].mean(0)]), b.f + [((j + 1) % na, j, n) for j in range(na)] + [(n - na + j, n - na + (j + 1) % na, n + 1) for j in range(na)], mat=G, sharp=60)
    b.p0[:n] = p0
    A(b.paint(KIT).surface('smooth'))
    # Knee and thigh rolls: fat glossy bars across the pad, growing towards the knee.
    for z, r, c in ((.528, .044, WHITE), (.612, .047, TRIM), (.702, .050, WHITE), (.795, .047, TRIM), (.878, .043, WHITE)):
        w = np.interp(z, FZ, FW)
        u = np.array([-1, -.95, -.62, 0, .62, .95, 1.0]) * w
        p = PF(np.stack([u, np.full(len(u), z)], 1), .014)
        p[[0, -1], 1] += .045
        rr = np.array([.62, .92, 1.02, 1.05, 1.02, .92, .62]) * r
        g = tube(p, np.stack([rr * .92, rr], 1), sides=10, res=2, sharp=180).paint(c).use(G).surface('smooth')
        A(g.tint({WHITE: WHITE2, TRIM: TRIM2}[c], lambda v, n: smoothstep(-n[:, 2], .35, .95) * .6))
    # Shin: a glacier under an orange sun, painted in clean shapes.
    ed = lambda z: np.interp(z, FZ, FW) * .86
    A(patch([(-ed(.215), .215), (ed(.215), .215), (ed(.30), .30), (0, .315), (-ed(.30), .30)], PF, .004, .045, 0, col=TRIM, mat=G).surface('smooth'))
    A(patch([(-ed(.31), .312), (0, .327), (ed(.31), .312), (ed(.36), .36), (.118, .425), (.080, .375), (.012, .468), (-.050, .375), (-.095, .430), (-ed(.36), .355)], PF, .004, .045, 0, col=WHITE, mat=G).surface('smooth'))
    for x, z, k in ((.118, .425, .8), (.012, .468, 1.2), (-.095, .430, .8)):
        A(patch([(x, z), (x + .040 * k, z - .062 * k), (x + .012 * k, z - .048 * k), (x - .006 * k, z - .085 * k), (x - .016 * k, z - .046 * k)], PF, .0065, .045, 0, col='#6cc4f2', mat=G).surface('smooth'))
    # Boot cuff and the crest of three icicles on the thigh.
    A(patch(rounded([(-.150, .137), (.150, .137), (.172, .172), (.165, .205), (-.165, .205), (-.172, .172)], 3), PF, .008, .05, .01, .008, WHITE, G, puff=.010).surface('smooth'))
    A(patch(rounded([(-.178, .930), (.178, .930), (.166, .995), (.11, 1.058), (0, 1.082), (-.11, 1.058), (-.166, .995)], 4), PF, .010, .045, .01, .008, WHITE, G, puff=.008).surface('smooth'))
    A(patch(rounded([(-.140, .945), (.140, .945), (.130, .995), (.082, 1.040), (0, 1.060), (-.082, 1.040), (-.130, .995)], 4), PF, .0215, .045, 0, col=KIT, mat=G).surface('smooth'))
    for u, l in ((-.068, .062), (0, .090), (.068, .062)):
        A(patch([(u - .024, 1.030 - abs(u) * .35), (u + .024, 1.030 - abs(u) * .35), (u, 1.030 - abs(u) * .35 - l)], PF, .024, .04, 0, col=ICE, mat=GLOW))
    # Outer roll: seven sausages down the outside edge, largest at the knee.
    for i, z in enumerate(np.linspace(.21, 1.0, 7)):
        w, y = np.interp(z, FZ, FW), np.interp(z, FZ, FY)
        k = (.88, .94, 1.0, 1.08, 1.08, 1.0, .88)[i]
        g = tube([(PC + w + .010, y + .075, z - .054), (PC + w + .022, y + .070, z), (PC + w + .010, y + .075, z + .054)], [.036 * k, .046 * k, .036 * k], sides=8, res=2, sharp=180)
        A(g.paint((WHITE, KIT)[i % 2]).use(G).surface('smooth'))
    # Straps round the calf with buckles on the outside.
    for z, by, c in ((.29, .20, TRIM), (.53, .215, TRIM), (.92, .18, TRIM)):
        w, y = np.interp(z, FZ, FW), np.interp(z, FZ, FY) + DEP
        pth = [(PC + w - .01, y - .01, z), (PC + w + .012, y + .09, z), (PC + w * .8, by, z + .012), (PC, by + .055, z + .02), (PC - w * .8, by, z + .012),
               (PC - w - .012, y + .09, z), (PC - w + .01, y - .01, z)]
        A(strap(pth, .028, .010, c, 2))
        A(ring(.036, .009, 4, 6).rot(0, 0, 45).scale(1, 1.15, 1).rot(90, 0, 90).move(PC + w + .030, y + .085, z).paint(GOLD).use('metal', 30))


pad()

# ---------------------------------------------------------------- skates


def skate():
    A = lambda g: m.add(g, 'foot.L', mirror=True)
    x = .37
    bt = fuse([tube([(x, .13, .19), (x, -.05, .18), (x, -.26, .165), (x, -.38, .155)], [(.085, .085), (.088, .085), (.092, .07), (.08, .055)], sides=16),
               tube([(x, .055, .18), (x - .003, .05, .30), (x - .006, .065, .40)], [(.085, .10), (.080, .09), (.092, .10)], sides=16)], voxel=.024, smooth=5, tris=640)
    A(bt.grad(KIT2, KIT, 'z', .10, .36).use('bone').surface('smooth'))
    cap = ball((.094, .118, .068), 18, 10).move(x, -.375, .16)
    cap.v[:, 2] = np.maximum(cap.v[:, 2], .108)
    A(cap.paint(WHITE).use('bone').surface('smooth'))
    A(tube([(x - .090, -.29, .115), (x - .077, -.30, .19), (x, -.305, .234), (x + .077, -.30, .19), (x + .090, -.29, .115)], .014, sides=7, res=3).paint(TRIM).use('bone').surface('smooth'))
    A(tube([(x, .165, .28), (x, .175, .38), (x, .20, .47)], [(.05, .018), (.055, .020), (.030, .014)], sides=10, res=3).paint(TRIM).use('bone').surface('smooth'))
    for i in range(3):
        y, z = -.060 - .072 * i, .304 - .024 * i
        A(cord([(x - .064, y, z - .034), (x, y - .012, z), (x + .064, y, z - .034)], .014, WHITE, 7, 3, 'round'))
    # Holder and steel.
    side = [(.175, .112), (.150, .040), (-.420, .040), (-.462, .062), (-.452, .112), (-.35, .112), (-.30, .078), (-.10, .076), (-.03, .112), (.02, .112), (.07, .078), (.12, .112)]
    A(extrude([(-y, z) for y, z in side], .040, .008).rot(0, 0, 90).move(x, 0, 0).paint(WHITE).use('bone').surface('smooth'))
    st = [(.190, .046), (.205, .022), (.175, .004), (.10, .0), (-.40, .0), (-.462, .012), (-.500, .045), (-.485, .062), (-.45, .048)]
    A(extrude(rounded([(-y, z) for y, z in st], 2), .016, .004).rot(0, 0, 90).move(x, 0, 0).paint('#cfeaff').use('metal', 25))


skate()

# ---------------------------------------------------------------- stick (built along the arm's own axes, blade towards the body, then mirrored)

RB = lambda g, b: m.add(g.mirrored(), b)
gx, gy, _ = GRIP
WOOD, WOOD2 = '#e2a655', '#b87333'
td = V(math.cos(math.radians(200)), 0, math.sin(math.radians(200)))      # heel -> toe
tn = V(-td[2], 0, td[0])                                                 # up the blade
if tn[2] < 0:
    tn = -tn


def stick():
    on = lambda g: g.move(gx, gy, 0)
    sec = [(-1, -.5), (-.86, -.86), (-.6, -1), (.6, -1), (.86, -.86), (1, -.5), (1, .5), (.86, .86), (.6, 1), (-.6, 1), (-.86, .86), (-1, .5)]
    S = lambda g, b='stick': RB(arm(on(g)), b)

    def bar(z0, z1, wx, wy, c, sf='smooth', n=1, mat='bone', cap='flat'):
        g = tube([(0, 0, z) for z in np.linspace(z0, z1, n + 1)], [(wx, wy)] * (n + 1), up=(0, 1, 0), section=sec, cap=cap, res=1, sharp=40)
        return g.paint(c).use(mat).surface(sf)
    S(bar(-.10, .72, .034, .024, WOOD, 'growth', 6).grad(WOOD2, WOOD, 'z', -.1, .3))
    # Butt end and grip: even turns of tape.
    for i, z in enumerate(np.linspace(.60, .86, 7)):
        S(ring(.037 + .012 * (i > 4), .0215, 14, 7).scale(1, .84, 1).move(0, 0, z).paint(WHITE).use('cloth').surface('smooth'))
    S(ball((.052, .044, .030), 14, 8).move(0, 0, .885).paint(TRIM).use('bone').surface('smooth'))
    S(bar(.20, .50, .0365, .0265, KIT))
    S(bar(.18, .21, .041, .031, WHITE))
    S(bar(.49, .52, .041, .031, WHITE))
    # Paddle: a wide lacquered plank with slanting team stripes.
    g = tube([(0, 0, z) for z in (-.09, -.16, -.26, -.40, -.54, -.68, -.82, -.92, -.97)], [(.034, .024), (.066, .029), (.082, .031), (.084, .031), (.084, .031), (.084, .031), (.084, .031), (.076, .029), (.05, .024)],
             up=(0, 1, 0), section=sec, cap='flat', res=2, sharp=40).paint(WHITE).use('bone').surface('smooth')
    flex_part(g, on)
    for q in (1, -1):
        F = lambda uv, h: np.stack([uv[:, 0], np.full(len(uv), -q * .031) - q * h, uv[:, 1]], 1)
        D = lambda o, c, mt='bone': flex_part(patch(o, F, .003, .09, 0, col=c, mat=mt).surface('smooth') if mt == 'bone' else patch(o, F, .003, .09, 0, col=c, mat=mt), on)
        for z, h, c in ((-.33, .10, KIT), (-.37, .022, TRIM), (-.80, .13, TRIM), (-.845, .022, KIT)):
            D([(-.074, z - .035), (.074, z + .035), (.074, z + .035 + h), (-.074, z - .035 + h)], c)
        for k in range(3):       # three ice claws
            x0 = -.044 + .044 * k
            D([(x0 - .015, -.455), (x0 + .015, -.445), (x0 + .008, -.54), (x0 - .012, -.61)], ICE, GLOW)
    # Blade: heel to toe with a hook at the end, wound in even tape.
    hl, L = V(0, 0, -HEEL), .62
    bw = lambda t: np.interp(t, [0, .1, .85, 1], [.082, .094, .092, .066])
    cur = lambda t: -.085 * max(t, 0) ** 2.2            # the blade curls towards the shooter
    at = lambda t: hl + td * (t * L) + V(0, cur(t), 0) + tn * .030
    ts = np.linspace(-.04, 1.0, 9)
    flex_part(tube([at(t) for t in ts], [(bw(t) * .95, .024) for t in ts], up=(0, 1, 0), section=sec, cap='round', res=2, sharp=40).paint(WOOD).use('bone').surface('smooth'), on, True)
    for i in range(7):
        t = .15 + .115 * i
        d = unit(at(t + .02) - at(t - .02))
        w = bw(t) * .985
        g = tube([at(t) - d * .038, at(t) - d * .030, at(t) + d * .030, at(t) + d * .038], [(w, .026), (w + .007, .032), (w + .007, .032), (w, .026)], up=(0, 1, 0), section=sec, cap='flat', res=1, sharp=50)
        flex_part(g.paint(KIT if i % 2 else TRIM).use('cloth').surface('smooth'), on, True)


def flex_part(g, on, blade=False):
    """Weights along the stick, so that it bends."""
    z = -g.v[:, 2] if not blade else np.full(len(g.v), HEEL)
    a, b = smoothstep(z, .15, .50), smoothstep(z, .50, .85)
    g.w = None
    g = arm(on(g))
    g.w = ('custom', ['stick', 'stk1', 'stk2'], np.stack([1 - a, a - b, b], 1))
    m.add(g.mirrored())


stick()

# ---------------------------------------------------------------- blocker (right hand)


def BL(uv, h=0.0):
    uv = np.asarray(uv, float)
    x, z = uv[:, 0], uv[:, 1]
    y = -.150 + .9 * z ** 2 + .9 * np.maximum(x - 1.16, 0) ** 2 * 3 + .35 * np.maximum(.86 - x, 0) ** 2
    return np.stack([x, y - h, z], 1)


def blocker():
    A = lambda g, b='hand.R': RB(arm(g), b)
    o = rounded([(.70, -.17), (.90, -.198), (1.22, -.192), (1.33, -.12), (1.348, 0), (1.33, .12), (1.22, .192), (.90, .198), (.70, .17), (.672, 0)], 4)
    A(patch(o, BL, .0, .06, .055, .014, KIT, 'bone').surface('smooth'))
    c = o.mean(0)
    rim = BL(c + (o - c) * .955, .004)
    A(hoop(rim, .021, 8).paint(WHITE).use('bone').surface('smooth'))
    A(patch(rounded([(.735, -.120), (.82, -.142), (.905, -.148), (.915, 0), (.905, .148), (.82, .142), (.735, .120), (.725, 0)], 3), BL, .008, .05, .01, .01, TRIM, 'bone', puff=.016).surface('smooth'))
    A(patch(rounded([(.945, -.150), (1.08, -.152), (1.20, -.146), (1.283, -.09), (1.297, 0), (1.283, .09), (1.20, .146), (1.08, .152), (.945, .150), (.955, 0)], 3), BL, .008, .05, .01, .01, WHITE, 'bone', puff=.016).surface('smooth'))
    # A chevron and a paw.
    A(patch([(.968, -.118), (1.000, -.118), (1.050, 0), (1.000, .118), (.968, .118), (1.018, 0)], BL, .0275, .045, 0, col=KIT, mat='bone').surface('smooth'))
    A(patch(rounded([(1.112, -.050), (1.160, -.060), (1.178, 0), (1.160, .060), (1.112, .050), (1.095, 0)], 4), BL, .0275, .04, 0, col=TRIM, mat='bone').surface('smooth'))
    k = np.linspace(0, 2 * np.pi, 13)[:-1]
    for x, z in ((1.196, -.076), (1.226, -.027), (1.226, .027), (1.196, .076)):
        A(patch(np.stack([x + np.cos(k) * .024, z + np.sin(k) * .017], 1), BL, .0275, .04, 0, col=TRIM, mat='bone').surface('smooth'))
    # Fist round the shaft, thick padded fingers.
    A(ball((.11, .085, .125), 16, 10).move(1.08, -.03, 0).paint(KIT2).use('bone').surface('smooth'))
    for i, z in enumerate((-.090, -.030, .030, .090)):
        l = (.95, 1.04, 1.04, .98)[3 - i]
        p = [(1.12, -.085, z), (1.215 * l + .04 * (1 - l), -.045, z), (1.235, .05, z), (1.20, .135, z), (1.12, .155, z), (1.075, .115, z)]
        g = tube(p, [(.031, .034), (.034, .036), (.029, .031), (.034, .036), (.028, .031), (.024, .026)], sides=10, res=3).paint(KIT)
        A(g.tint(TRIM, lambda v, n: smoothstep(v[:, 1], .10, .115)).use('bone').surface('smooth'))
    g = tube([(1.02, -.02, .125), (1.08, .02, .165), (1.16, .10, .150), (1.20, .145, .125)], [(.034, .038), (.036, .038), (.032, .034), (.026, .028)], sides=10, res=3)
    A(g.paint(KIT).tint(TRIM, lambda v, n: smoothstep(v[:, 1], .09, .105)).use('bone').surface('smooth'))
    cuff(A, .15)


def cuff(A, r):
    """Flared gauntlet cuff: three swelling bands and a rolled edge."""
    for x0, x1, r0, r1, c in ((.99, .925, r * .86, r * .95, KIT), (.935, .865, r * .99, r * 1.08, WHITE), (.875, .80, r * 1.12, r * 1.24, KIT)):
        g = tube([(x0, 0, 0), ((x0 + x1) / 2, 0, 0), (x1, 0, 0)], [(r0, r0), ((r0 + r1) / 2 + .012,) * 2, (r1, r1)], sides=24, res=3, cap='none', sharp=60)
        A(g.paint(c).use('bone').surface('smooth'))
    A(ring(r * 1.24, .016, 24, 7).rot(0, 90, 0).move(.80, 0, 0).paint(TRIM).use('bone').surface('smooth'))


blocker()

# ---------------------------------------------------------------- catching glove (left hand)

GO = np.array([(1.00, -.150), (1.11, -.225), (1.27, -.262), (1.42, -.222), (1.525, -.110), (1.555, .03), (1.50, .155), (1.40, .245), (1.27, .335),
               (1.13, .375), (1.02, .300), (.970, .170), (.965, .02)])
GC = V(1.235, .035)
_o = rounded(GO, 4)
_t = np.arctan2(_o[:, 1] - GC[1], _o[:, 0] - GC[0])
_k = np.argsort(_t)
_tt, _rr = _t[_k], np.linalg.norm(_o - GC, axis=1)[_k]
_tt, _rr = np.concatenate([_tt - 2 * np.pi, _tt, _tt + 2 * np.pi]), np.tile(_rr, 3)


def GL(uv, h=0.0):
    """Inside of the glove: a deep bowl open towards the shooter."""
    uv = np.asarray(uv, float)
    d = uv - GC
    r = np.linalg.norm(d, axis=1) / np.interp(np.arctan2(d[:, 1], d[:, 0]), _tt, _rr)
    y = .115 - .225 * np.clip(r, 0, 1.1) ** 2.1
    n = np.stack([d[:, 0], d[:, 1]], 1) * (1.6 * np.clip(r, 0, 1) ** 1.1)[:, None]
    return np.stack([uv[:, 0] - n[:, 0] * h * 2.2, y - h, uv[:, 1] - n[:, 1] * h * 2.2], 1)


def glove_w(g):
    """Fingers and thumb fold over the pocket about the slanting line between them."""
    s = (g.v[:, 2] - (g.v[:, 0] - 1.08)) / math.sqrt(2)
    out = smoothstep(g.v[:, 0], .98, 1.10)
    f, t = smoothstep(-s, .0, .17) * out, smoothstep(s, .0, .17)
    g = arm(g)
    g.w = ('custom', ['hand.L', 'gfing', 'gthumb'], np.stack([np.clip(1 - f - t, 0, 1), f, t], 1))
    m.add(g)


def glove():
    G = 'bone'
    NA = 60
    th = np.linspace(-np.pi, np.pi, NA, endpoint=False)
    R = np.interp(th, _tt, _rr)
    rr_ = np.array([.0, .14, .28, .42, .55, .66, .76, .85, .93, 1.0])
    web = (th > math.radians(26)) & (th < math.radians(95))         # the open web between first finger and thumb
    UV = np.stack([GC + np.stack([np.cos(th) * R * r, np.sin(th) * R * r], 1) for r in rr_])
    P = np.stack([GL(q) for q in UV])
    nr = len(rr_) - 1
    keep = np.ones((nr, NA), bool)
    keep[5:, web] = False
    cell = np.zeros((nr, NA), int)
    cell[6, :] = 1
    cell[7:, :] = 2
    glove_w(grid(P, UV, cell, ('#ffa75c', WHITE, KIT), keep, closed=True, sharp=60, mat=G).surface('smooth'))
    n = np.stack([P[..., 0] - GC[0], np.full(P.shape[:2], .30), P[..., 2] - GC[1]], -1)
    n /= np.linalg.norm(n, axis=2)[..., None]
    Q = P + n * np.array([.055, .055, .055, .055, .054, .052, .05, .045, .032, .012])[:, None, None]
    g = grid(Q, UV, None, (KIT,), keep, closed=True, sharp=60, mat=G)
    g.f = [q[::-1] for q in g.f]
    glove_w(g.surface('smooth'))
    # Rim binding, broken at the web, whipped with thick lace.
    i0 = int(np.nonzero(web)[0][-1]) + 1
    a = np.unwrap(np.roll(th, -i0)[:NA - web.sum()])
    uv = GC + np.stack([np.cos(a), np.sin(a)], 1) * np.interp(np.arctan2(np.sin(a), np.cos(a)), _tt, _rr)[:, None]
    p = GL(uv) + V(0, .006, 0)
    glove_w(tube(p, .025, sides=8, res=1).paint(WHITE).use(G).surface('smooth'))
    for i in range(3, len(p) - 2, 4):
        t = unit(p[i + 1] - p[i - 1])
        glove_w(tube([p[i] - t * .013, p[i] + t * .013], .031, sides=10, res=1, cap='flat', sharp=50).paint(TRIM).use(G).surface('smooth'))
    # Web: a T-shaped strap in the middle and an even net either side.
    edge = lambda ang, r: GL((GC + V(math.cos(math.radians(ang)), math.sin(math.radians(ang))) * float(np.interp(math.radians(ang), _tt, _rr)) * r)[None])[0]
    bow = lambda a0, a1, r0, r1, k=6: np.array([edge(a0 + (a1 - a0) * t, r0 + (r1 - r0) * t) for t in np.linspace(0, 1, k)])
    glove_w(strap(bow(60, 60, .62, 1.02, 5), .036, .010, WHITE, 2, up=(1, 0, -.6)))
    glove_w(tube(bow(20, 100, 1.0, 1.0, 11), .027, sides=8, res=1).paint(TRIM).use(G).surface('smooth'))
    for r in (.70, .80, .90):
        glove_w(cord(bow(24, 97, r, r, 9), .012, CREAM, 6, 1))
    for a_ in (33, 46, 74, 87):
        glove_w(cord(bow(a_, a_, .62, 1.0, 4), .012, CREAM, 6, 1))
    # A star of ice in the pocket.
    k = np.linspace(0, 2 * np.pi, 25)[:-1]
    glove_w(patch(GC + V(-.01, -.01) + np.stack([np.cos(k), np.sin(k)], 1) * .112, GL, .004, .045, 0, col=KIT, mat=G).surface('smooth'))
    st = [(math.cos(i * np.pi / 6) * (.090 if i % 2 == 0 else .034), math.sin(i * np.pi / 6) * (.090 if i % 2 == 0 else .034)) for i in range(12)]
    glove_w(patch(GC + V(-.01, -.01) + np.array(st), GL, .008, .045, 0, col=ICE, mat=GLOW))

    # Finger stalls and thumb along the back.
    def back(u, v, h):
        p = GL(np.array([(u, v)]))[0]
        return p + unit(V(p[0] - GC[0], .30, p[2] - GC[1])) * (.05 + h)
    for z0, z1, x1, c in ((.075, .125, 1.475, WHITE), (.005, .010, 1.525, TRIM), (-.065, -.095, 1.500, WHITE), (-.130, -.180, 1.425, TRIM)):
        u = np.linspace(1.06, x1, 5)
        p = [back(a_, z0 + (z1 - z0) * t, .012) for a_, t in zip(u, np.linspace(0, 1, 5))]
        glove_w(tube(p, [.032, .042, .042, .038, .022], sides=10, res=3).paint(c).use(G).surface('smooth'))
    p = [back(a_, b_, .012) for a_, b_ in ((1.02, .09), (1.02, .16), (1.05, .23), (1.085, .295), (1.12, .335))]
    glove_w(tube(p, [.036, .046, .044, .040, .022], sides=10, res=3).paint(WHITE).use(G).surface('smooth'))
    A = lambda g: m.add(arm(g), 'hand.L')
    cuff(A, .165)
    CS = lambda uv, h: np.stack([uv[:, 0], -.175 - h + 1.2 * uv[:, 1] ** 2 - .25 * (1.0 - uv[:, 0]), uv[:, 1]], 1)
    A(patch(rounded([(.76, -.13), (.98, -.15), (1.01, 0), (.98, .17), (.76, .15), (.74, 0)], 4), CS, .0, .05, .035, .010, WHITE, G, puff=.012).surface('smooth'))
    A(patch([(.795, -.122), (.865, -.130), (.865, .148), (.795, .138)], CS, .0145, .045, 0, col=TRIM, mat=G).surface('smooth'))
    A(patch([(.885, -.132), (.955, -.132), (.972, 0), (.955, .150), (.885, .150)], CS, .0145, .045, 0, col=KIT, mat=G).surface('smooth'))


glove()

# ================================================================ head

hp = lambda x, y, z: HC + V(x, y, z)
EYE = V(.110, -.226, .014)
LIP = '#2f6fae'
_n0 = len(m.parts)


def face():
    A = lambda g, mirror=False: m.add(g, 'head', mirror=mirror)
    mv = lambda g: g.move(*HC)
    b = [ball((.245, .235, .27), 20, 14), ball((.165, .115, .085), 18, 12).move(0, -.195, -.085)]
    for q in (1, -1):
        b += [ball((.098, .092, .078), 16, 10).move(q * .165, -.150, -.050), ball((.05, .07, .10), 12, 8).move(q * .235, -.02, -.02),
              tube([(q * .235, -.115, .080), (q * .155, -.215, .102), (q * .075, -.264, .072), (q * .0, -.248, .040)], [.038, .050, .052, .042], sides=12),
              ball((.042, .036, .034), 12, 8).move(q * .058, -.305, -.066),
              tube([(q * .055, -.268, .000), (q * .085, -.272, -.05), (q * .145, -.262, -.110), (q * .170, -.205, -.135)], [.014, .022, .026, .016], sides=10)]
    b += [tube([(0, -.225, .06), (0, -.278, .005), (0, -.314, -.045)], [.038, .042, .050], sides=14), ball((.074, .048, .044), 16, 10).move(0, -.314, -.055)]
    g = fuse(b, voxel=.0155, smooth=9, tris=4600)

    def dent(v):
        for q in (1, -1):
            d = np.linalg.norm((v - EYE * (q, 1, 1)) / (.078, .12, .054), axis=1)
            v[:, 1] += .050 * np.exp(-d ** 2 * 1.3)
            d = np.linalg.norm((v - (q * .038, -.350, -.072)) / (.022, .06, .017), axis=1)       # nostrils
            v[:, 1] += .045 * np.exp(-d ** 2)
            v[:, 2] += .010 * np.exp(-d ** 2)
        return v
    g.warp(dent)
    g.paint(SKIN)
    v, n = g.v, g.normals()
    g.tint(SKIN2, smoothstep(np.linalg.norm((v - (0, -.27, -.095)) / (.17, .12, .075), axis=1), 1.3, .4) * .9)
    g.tint(SKIN2, smoothstep(n[:, 2], .2, .9) * smoothstep(v[:, 1], -.10, -.2) * .6)
    for q in (1, -1):
        g.tint('#123a78', smoothstep(np.linalg.norm((v - EYE * (q, 1, 1)) / (.088, .13, .060), axis=1), 1.1, .5) * .95)
        g.tint('#0e2a5c', smoothstep(np.linalg.norm((v - (q * .038, -.335, -.074)) / (.023, .05, .018), axis=1), 1.2, .6))
    g.tint(LIP, smoothstep(np.linalg.norm((v - (0, -.33, -.045)) / (.095, .06, .05), axis=1), 1.2, .5) * .8)
    A(mv(g).surface('smooth'))
    for q in (1, -1):
        E = lambda g: A(g.rot(0, -q * 17, 0).move(*(EYE * (q, 1, 1) + V(0, .012, 0))).move(*HC))
        E(ball((.068, .030, .046), 18, 10).paint('#0a1a40').use('stone').surface('smooth'))
        o = np.array([(-.056, .004), (-.036, .025), (-.004, .033), (.030, .026), (.062, .007), (.034, -.019), (0, -.028), (-.034, -.019)]) * 1.14
        F = lambda uv, h: np.stack([uv[:, 0], -.0325 - h + 3.2 * (uv[:, 0] ** 2 + uv[:, 1] ** 2), uv[:, 1]], 1)
        E(patch(rounded(o, 5), F, .0, .03, .008, .002, '#22bfff', GLOW))
        E(patch(rounded([(x * .68, z * .72) for x, z in o], 5), F, .004, .03, 0, col='#a6f1ff', mat=GLOW))
        E(patch(rounded([(x * .34, z * .46) for x, z in o], 4), F, .007, .03, 0, col='#ffffff', mat=GLOW))
        E(patch(rounded([(-.008, 0), (0, .020), (.008, 0), (0, -.020)], 3), F, .010, .03, 0, col='#0a2350', mat='stone').surface('smooth'))
        lid = tube([(q * .026, -.264, -.004), (q * .064, -.276, .033), (q * .114, -.270, .056), (q * .178, -.224, .054)], [(.013, .011), (.019, .018), (.020, .018), (.011, .011)], sides=10, res=4)
        A(mv(lid.paint(SKIN2).surface('smooth')))
        low = tube([(q * .046, -.268, -.020), (q * .102, -.272, -.036), (q * .168, -.228, -.014)], [.005, .014, .005], sides=8, res=4)
        A(mv(low.paint(SKIN).surface('smooth')))
        for l, w, a_, z in ((.135, .040, 30, .022), (.090, .030, 4, .004)):      # light streaming from the corner of the eye
            c = leaf(l, w, .010, .003, .30, -.3, 8, sharp=180)
            c.grad('#c9f8ff', '#22a8ff', 'z').use(GLOW)
            t = math.radians(a_)
            A(c.aim(hp(q * .158, -.234, z), (q * math.cos(t), .30, math.sin(t)), (q * .5, -1, 0)))
    A(mv(ball((.150, .135, .050), 16, 10).move(0, -.155, -.165).paint('#4a1230').surface('smooth')))
    lip = tube([(-.180, -.150, -.150), (-.130, -.260, -.142), (-.055, -.312, -.130), (0, -.320, -.124), (.055, -.312, -.130), (.130, -.260, -.142), (.180, -.150, -.150)],
               [.015, .024, .025, .022, .025, .024, .015], sides=12, res=4)
    A(mv(lip.paint(LIP).tint(SKIN2, lambda v, n: smoothstep(n[:, 2], .1, .9) * .7).surface('smooth')))
    for q in (1, -1):
        e = plate([(-.02, -.05), (.05, -.045), (.10, .01), (.135, .10), (.05, .075), (-.015, .045)], .03, .016, 4, 4, sharp=180).paint(SKIN)
        e.tint('#ff9fb4', lambda v, n: smoothstep(np.linalg.norm((v - (.05, 0, .02)) / (.06, 1, .045), axis=1), 1, .4) * .8)
        A(mv(e.scale(q, 1, 1).rot(0, 0, q * 22).move(q * .235, -.055, -.055)).surface('smooth'))


def jaw():
    A = lambda g, mirror=False: m.add(g, 'jaw', mirror=mirror)
    mv = lambda g: g.move(*HC)
    b = [ball((.195, .150, .070), 20, 12).move(0, -.150, -.232), ball((.110, .072, .054), 16, 10).move(0, -.292, -.235)]
    for q in (1, -1):
        b += [ball((.047, .044, .042), 12, 8).move(q * .125, -.285, -.178), tube([(q * .20, -.05, -.17), (q * .195, -.15, -.19)], [.05, .05], sides=12)]
    g = fuse(b, voxel=.0165, smooth=8, tris=2000).paint(SKIN)
    g.tint(SKIN2, lambda v, n: smoothstep(v[:, 1], -.20, -.33) * .7)
    A(mv(g).surface('smooth'))
    lip = tube([(-.182, -.160, -.168), (-.150, -.264, -.170), (-.080, -.340, -.172), (0, -.360, -.170), (.080, -.340, -.172), (.150, -.264, -.170), (.182, -.160, -.168)],
               [.015, .024, .026, .028, .026, .024, .015], sides=12, res=4)
    A(mv(lip.paint(LIP).tint(SKIN2, lambda v, n: smoothstep(n[:, 2], .1, .9) * .85).surface('smooth')))
    gum = tube([(-.145, -.235, -.158), (-.08, -.312, -.158), (0, -.332, -.156), (.08, -.312, -.158), (.145, -.235, -.158)], .019, sides=8, res=3).paint('#d4607f').surface('smooth')
    A(mv(gum))
    bag = ball((.150, .130, .085), 16, 10).move(0, -.105, -.215).paint('#4a1230').surface('smooth')      # closes the throat behind the teeth
    bag.w = ('custom', ['head', 'jaw'], np.full((len(bag.v), 2), .5))
    m.add(mv(bag))
    tg = tube([(0, -.12, -.175), (0, -.22, -.158), (.0, -.285, -.160)], [(.055, .02), (.052, .018), (.030, .010)], sides=12, res=4).paint('#ea7a98')
    A(mv(tg.surface('smooth')))
    # The great tusks, each with a gold ring.
    for q in (1, -1):
        p = [(q * .128, -.296, -.172), (q * .176, -.350, -.135), (q * .232, -.366, -.065), (q * .262, -.340, .035)]
        g = tube(p, [.036, .040, .031, 0], sides=16, res=6, sharp=180)
        g.grad('#e8c98c', '#fffaf0', 'z', -.17, -.05).use('bone').surface('smooth')
        A(mv(g))
        A(mv(ring(.039, .012, 18, 8).aim(p[0] + V(q * .008, -.008, .008), (q * .048, -.052, .037)).paint('#d4607f').surface('smooth')))
        c, d = V(q * .190, -.3560, -.120), unit(V(q * .050, -.012, .055))
        A(mv(tube([c - d * .021, c - d * .015, c + d * .015, c + d * .021], [.0405, .0455, .044, .0385], sides=16, res=1, cap='flat', sharp=50).paint(GOLD).use('metal').surface('smooth')))
    for x, l, w in ((-.074, .040, .016), (-.038, .056, .018), (.0, .042, .016), (.038, .056, .018), (.074, .040, .016)):
        y = -.334 + 4.2 * x * x
        g = tube([(x, y, -.160), (x * 1.04, y - .008, -.160 + l * .55), (x * 1.02, y - .002, -.160 + l)], [(w, w * .8), (w * .85, w * .7), (0, 0)], sides=9, res=3, sharp=180)
        A(mv(g.grad('#e8c98c', '#fffaf0', 'z').use('bone').surface('smooth')))


face()
jaw()

# ---------------------------------------------------------------- goalie mask, pushed up on the brow

TILT, MC = -50, V(0, .030, .165)
LACQ = 'gem'                 # the glossy lacquer of the mask and the shoulder caps


def MS(uv, h=0.0):
    """Mask shell: u metres to his left of the middle, v metres from the front up over the crown."""
    uv = np.asarray(uv, float)
    la, al = uv[:, 0] / .335, uv[:, 1] / .38
    x, y, z = np.sin(la), -np.cos(la) * np.cos(al), np.cos(la) * np.sin(al)
    chin = np.exp(-(la / .55) ** 2 - ((al + .95) / .42) ** 2)
    r = 1 + h / .36 + chin * .16
    p = np.stack([x * .335 * r, y * np.where(y < 0, .395, .365) * r, z * np.where(z > 0, .355, .320) * r], 1)
    t = math.radians(TILT)
    return p @ np.array([[1, 0, 0], [0, math.cos(t), math.sin(t)], [0, -math.sin(t), math.cos(t)]]) + MC + HC


def mask():
    A = lambda g: m.add(g, 'head')
    deg = lambda o: np.radians(np.asarray(o, float)) * (.335, .38)
    sym = lambda o: np.vstack([o, (np.asarray(o, float) * (-1, 1))[::-1]])
    out = rounded(deg(sym([(8, -66), (24, -64), (40, -57), (54, -46), (66, -28), (76, -6), (80, 25), (80, 70), (74, 110), (56, 132), (30, 142), (8, 145)])), 3)
    win = rounded(deg(sym([(8, -19), (21, -17), (31, -9), (34, 4), (31, 18), (21, 27), (8, 29.5)])), 3)
    g = patch(out, MS, .0, .042, .020, .006, KIT, LACQ, hole=win)
    v2 = g.p0[:, [0, 2]]
    A(g.tint(KIT2, smoothstep(v2[:, 1], .15, .75) * .6).surface('smooth'))
    M = lambda o, c, h=.0035, mt=LACQ: A(patch(deg(o), MS, h, .042, 0, col=c, mat=mt) if mt.startswith('glow') else patch(deg(o), MS, h + .004, .042, .014, .004, col=c, mat=mt).surface('smooth'))
    ln = lambda o, k=4: spline(np.asarray(o, float), k)
    # Painted maw round the window: an orange mouth, white fangs.
    gumo = np.vstack([sym(ln([(4, -58), (18, -57), (33, -50), (46, -36), (52, -14), (51, 8), (45, 27), (30, 40), (14, 44), (4, 45)], 3))])
    A(patch(deg(gumo), MS, .0035, .042, 0, col=TRIM, mat=LACQ, hole=win).surface('smooth'))
    A(hoop(MS(deg(gumo), .003), .0085, 6).paint(WHITE).use(LACQ).surface('smooth'))
    for q in (1, -1):
        s = lambda o: [(x * q, a) for x, a in o]
        fang = lambda a, b, tip, bulge=.06: M(s(np.vstack([ln([a, (np.array(a) * .5 + np.array(tip) * .5) + (np.array(a) - np.array(b)) * bulge, tip], 4)[:-1],
                                                            ln([tip, (np.array(b) * .5 + np.array(tip) * .5) + (np.array(b) - np.array(a)) * bulge, b], 4)])), WHITE, .007)
        fang((2.5, -55), (13, -54.5), (8.5, -23))
        fang((18, -53), (28, -48.5), (23.5, -21))
        fang((33.5, -45), (40.5, -38), (33.5, -14))
        fang((45, -30), (48.5, -19.5), (37.5, -4))
        fang((49.5, -12), (49.5, 0), (38, 7))
        fang((49, 8), (46, 18), (36, 16))
        fang((43, 25), (36, 32), (29, 25.5))
        fang((29.5, 37), (20, 40.5), (18, 29.5))
        fang((14, 41.8), (3.5, 42.4), (8, 31))
        # Speed stripes over the cheeks and the crown. No face here: pushed up, this is the back of his head.
        M(s(np.vstack([ln([(56, -36), (61, -12), (60, 15), (55, 40)]), ln([(57.5, 46), (66, 15), (67, -12), (59, -34)])])), TRIM)
        M(s(np.vstack([ln([(15, 52), (17, 80), (22, 104), (26, 134)]), ln([(33, 130), (30, 104), (25, 78), (23, 51)])])), WHITE)
    M(np.vstack([ln([(-8, 52), (-10, 78), (-13, 104), (-12, 141)]), ln([(12, 141), (13, 104), (10, 78), (8, 52)])]), TRIM)
    M([(-3.4, 58), (3.4, 58), (4.6, 90), (5.2, 104), (5.0, 141), (-5.0, 141), (-5.2, 104), (-4.6, 90)], WHITE, .0065)
    # Cage: rim and even bars.
    A(hoop(MS(win, .012), .018, 8).paint(STEEL).use('metal').surface('smooth'))
    bul = lambda uv: MS(uv, .016 + .040 * (1 - np.clip(np.linalg.norm(uv / deg([(34, 26)])[0], axis=1), 0, 1) ** 2))
    for la, a0, a1 in ((-20, -17, 26.5), (0, -18.5, 29), (20, -17, 26.5)):
        k = np.linspace(a0, a1, 9)
        A(tube(bul(deg(np.stack([np.full(9, la), k], 1))), .0125, sides=8, res=1).paint(STEEL).use('metal').surface('smooth'))
    for al, l in ((-7, 31.5), (5, 34), (17, 31.5)):
        k = np.linspace(-l, l, 13)
        A(tube(bul(deg(np.stack([k, np.full(13, al)], 1))) + V(0, 0, .004), .0125, sides=8, res=1).paint(STEEL).use('metal').surface('smooth'))
    A(ball((.285, .325, .30), 20, 12).rot(TILT, 0, 0).move(*(MC + HC)).paint(TRIM).surface('smooth'))
    A(hoop(MS(out, -.006), .017, 7).paint(WHITE).use(LACQ).surface('smooth'))
    # Ear bolts, and the plate behind the head.
    for q in (1, -1):
        c, n = MS(deg([(q * 77, 38)]), .002)[0], V(q, 0, 0)
        for r, h, c_, mt in ((.060, .014, WHITE, LACQ), (.042, .026, TRIM, LACQ), (.021, .038, GOLD, 'metal')):
            A(tube([c - n * .01, c + n * h * .8, c + n * h], [r, r, r * .86], sides=20, res=1, cap='flat', sharp=50).paint(c_).use(mt).surface('smooth'))
    bp = lambda o, h, c: A(patch(rounded(deg(o), 4), MS, h, .045, .02 if c != KIT else 0, .010, c, LACQ, puff=.012 if c != KIT else 0).surface('smooth'))
    bp(sym([(6, 152), (24, 154), (37, 165), (35, 182), (20, 194), (6, 197)]), .026, WHITE)
    fl = []
    for i in range(12):
        t, r = i * np.pi / 6, 15 if i % 2 == 0 else 5
        fl.append((math.sin(t) * r * 1.13, 174 + math.cos(t) * r))
    M(fl, ICE, .042, GLOW)


mask()
HS, HP = 1.15, V(0, -.20, 2.22)        # the head is modelled a little small, then enlarged about the neck
big = lambda v: HP + (np.asarray(v, float) - HP) * HS
for _g in m.parts[_n0:]:
    _g.v = big(_g.v)
for _b in ('beard1', 'beard2', 'crest1', 'crest2', 'jaw'):
    m.bones[_b] = (big(m.bones[_b][0]), big(m.bones[_b][1]), m.bones[_b][2])

# ================================================================ things worn on the body


def outfit():
    A = lambda g, b='chest': m.add(g, b)
    T = worn
    # Number one, front and back: white felt on orange felt.
    one = np.array([(-.115, 0), (.115, 0), (.115, .075), (.052, .075), (.052, .36), (-.018, .36), (-.112, .292), (-.112, .212), (-.045, .245), (-.045, .075), (-.115, .075)])
    grow = np.array([(-.143, -.027), (.143, -.027), (.143, .102), (.079, .102), (.079, .387), (-.027, .387), (-.139, .306), (-.139, .170), (-.072, .203), (-.072, .102), (-.143, .102)])
    for u0, z0, k in ((0, 1.385, 1.0), (math.pi * .55, 1.42, 1.25)):
        T(patch(grow * k + (u0, z0), J, .010, .034, .012, .006, TRIM).surface('smooth'))
        T(patch(one * k + (u0, z0), J, .022, .030, .012, .006, WHITE).surface('smooth'))
    # Laced collar.
    ps = np.linspace(-2.6, 2.6, 37)
    rim = np.stack([ps * .55, 2.085 - .13 * np.exp(-(ps / .30) ** 2)], 1)
    T(tube(J(rim, .010), .026, sides=8, res=1).paint(WHITE).use('cloth').surface('smooth'))
    for i in range(3):
        z, w = 1.930 - .046 * i, .064 - .012 * i
        T(cord(J([(-w, z), (0, z - .014), (w, z - .028)], .024), .014, WHITE, 7, 3, 'round'))
        T(cord(J([(w, z), (0, z - .014), (-w, z - .028)], .030), .014, WHITE, 7, 3, 'round'))
    # Collar plates of the chest protector.
    for q in (1, -1):
        for k, h, c in ((1.0, 0, WHITE), (.70, .030, TRIM)):
            g = plate(np.array([(-.14, -.10), (0, -.125), (.12, -.115), (.165, .02), (.09, .13), (-.10, .115)]) * k, .035, .035 * k, 5, 4, sharp=180).bend_z(.35)
            m.add(g.move(0, -h, 0).aim((q * .30, -.255, 2.045), (q * -.10, .42, .9), (q * .55, -.85, .55)).paint(c).use(LACQ).surface('smooth'), 'chest')
    # Biceps guards.
    B_ = lambda g: m.add(arm(g), 'arm1.L', mirror=True)
    S = lambda uv, h: np.stack([uv[:, 0], -np.cos(uv[:, 1] / .19) * (.215 + h), np.sin(uv[:, 1] / .19) * (.215 + h)], 1)
    B_(patch(rounded([(.36, -.17), (.52, -.19), (.565, .01), (.52, .22), (.36, .20), (.34, .01)], 4), S, .0, .05, .03, .010, WHITE, LACQ, puff=.012).surface('smooth'))
    B_(patch(rounded([(.40, -.12), (.505, -.13), (.535, .01), (.505, .155), (.40, .145), (.39, .01)], 4), S, .0135, .05, 0, col=TRIM, mat=LACQ).surface('smooth'))

    # Elbow guards: a white cup with an orange boss, on the outer corner of the bent arm.
    E_ = lambda g: m.add(arm(g.aim((.50, 0, 0), (.62, .78, 0), (0, 0, 1)).use(LACQ).surface('smooth')), 'arm1.L', mirror=True)
    E_(ball((.150, .150, .085), 18, 10).move(0, 0, .125).paint(WHITE))
    E_(ring(.112, .018, 20, 7).move(0, 0, .182).paint(KIT))
    E_(ball((.072, .072, .042), 14, 8).move(0, 0, .196).paint(TRIM))

    # Shoulder caps: three overlapping lacquered shells. From above these are the monster.
    def SC(uv, h):
        u, v = uv[:, 0] / .30, uv[:, 1] / .31
        return np.stack([.015 + np.sin(u) * (.31 + h), -np.sin(v) * np.cos(u) * (.330 + h), np.cos(v) * np.cos(u) * (.315 + h)], 1)

    def C(g):
        g = arm(g)
        g.w = ('custom', ['clav.L', 'arm1.L'], np.full((len(g.v), 2), .5))
        m.add(g, mirror=True)
    for x0, x1, w0, w1, h, c, e in ((.120, .300, .300, .270, -.004, WHITE, TRIM), (-.175, .165, .215, .310, .028, KIT, WHITE)):
        o = np.vstack([[(x0, -w0)], spline([(x0 + (x1 - x0) * .5, -(w0 + w1) / 2 - .010), (x1 - .018, -w1 * .93), (x1 + .008, -w1 * .5), (x1 + .018, 0), (x1 + .008, w1 * .5), (x1 - .018, w1 * .93), (x0 + (x1 - x0) * .5, (w0 + w1) / 2 + .010)], 4), [(x0, w0)], [(x0 - .012, 0)]])
        C(patch(o, SC, h, .05, .03, .012, c, LACQ).surface('smooth'))
        C(tube(SC(o[2:-3], h + .005), .019, sides=8, res=1, cap='round').paint(e).use(LACQ).surface('smooth'))
    # A snowflake of glowing ice let into the top shell, in a white ring.
    k_ = np.linspace(0, 2 * np.pi, 37)[:-1]
    disc = lambda r: np.stack([np.cos(k_), np.sin(k_)], 1) * r - (.005, 0)
    C(patch(disc(.132), SC, .040, .05, .015, .010, WHITE, LACQ).surface('smooth'))
    C(patch(disc(.112), SC, .044, .05, 0, col=TRIM, mat=LACQ).surface('smooth'))
    for i in range(6):
        a_ = i * np.pi / 3
        R2 = np.array([[math.cos(a_), math.sin(a_)], [-math.sin(a_), math.cos(a_)]])
        C(patch(np.array([(.0, -.011), (.040, -.011), (.056, -.034), (.070, -.028), (.060, -.011), (.080, -.010), (.102, 0), (.080, .010), (.060, .011), (.070, .028), (.056, .034), (.040, .011), (.0, .011)]) @ R2 - (.005, 0),
                SC, .048, .08, 0, col='#7fe6ff', mat=GLOW))
    # The glacier rides on his back: a fan of five great crystals.
    for x, h, r, d in ((0, .66, .092, (0, 1, .42)), (.17, .56, .078, (.50, .9, .40)), (-.17, .56, .078, (-.50, .9, .40)), (.31, .46, .064, (.95, .62, .42)), (-.31, .46, .064, (-.95, .62, .42))):
        g = crystal(r, h, 6, .36, .72, 0)
        t_ = np.linspace(0, 2 * np.pi, 7)[:-1]
        g.v[:6, :2] = np.stack([np.cos(t_), np.sin(t_)], 1) * r * .72         # even facets
        g.v[6:12] = np.column_stack([np.cos(t_) * r, np.sin(t_) * r, np.full(6, h * .40)])
        g.v[12:18] = np.column_stack([np.cos(t_) * r * .9, np.sin(t_) * r * .9, np.full(6, h * .66)])
        g.v[18] = (0, 0, h)
        g.grad('#4aa6e0', '#a5e4fb', 'z').tint('#f2fdff', lambda v, n: smoothstep(v[:, 2], h * .62, h) * .85)
        A(g.aim((x, .36 - abs(x) * .30, 2.13), d, (0, -1, 0)).use('gem').surface('smooth'))

    # Belt, buckle, pucks.
    T = lambda g: m.add(g, 'hips')
    u = np.linspace(-math.pi, math.pi, 49)[:-1] * .55 + .36          # the ends meet under a puck
    p = J(np.stack([u, 1.236 + 0 * u], 1), .020)
    T(strap(np.vstack([p, p[:1]]), .042, .012, TRIM, 1, cap='none'))
    F = lambda uv, h: np.stack([uv[:, 0], J([(0, 1.236)], .034)[0][1] - h + 1.0 * uv[:, 0] ** 2, 1.236 + uv[:, 1]], 1)
    T(patch(rounded([(-.095, -.055), (.095, -.055), (.112, 0), (.095, .055), (-.095, .055), (-.112, 0)], 4), F, .016, .05, .016, .010, GOLD, 'metal').surface('smooth'))
    T(patch(rounded([(-.070, -.036), (.070, -.036), (.084, 0), (.070, .036), (-.070, .036), (-.084, 0)], 4), F, .019, .05, 0, col=KIT, mat=LACQ).surface('smooth'))
    T(patch([(-.050, -.024), (-.018, .006), (0, -.014), (.018, .006), (.050, -.024), (.022, .028), (0, .010), (-.022, .028)], F, .022, .05, 0, col=ICE, mat=GLOW))
    for u0 in (-.60, -.36, .36, .60, 1.16, -1.16):
        c, n = J([(u0, 1.230)], .062)[0], unit(J([(u0, 1.236)], .05)[0] - J([(u0, 1.236)], 0)[0])
        g = lathe([(0, -.030), (.060, -.030), (.070, -.020), (.070, .020), (.060, .030), (.046, .030), (.044, .025), (0, .025)], 16, sharp=40).paint('#171a24').use('bone').surface('smooth')
        T(g.tint(WHITE, lambda v, n_: ((np.linalg.norm(v[:, :2], axis=1) < .045) & (v[:, 2] > .02)) * 1.0).aim(c, n + V(0, 0, .10), (0, 0, -1)))
        t = unit(np.cross((0, 0, 1), n))
        T(strap([c - n * .05 + V(0, 0, .062), c + n * .024 + V(0, 0, .068), c + n * .046 + V(0, 0, .02), c + n * .046 - V(0, 0, .02), c + n * .024 - V(0, 0, .068), c - n * .05 - V(0, 0, .062)], .017, .006, WHITE, 2, up=tuple(t)))
    # Necklace of teeth, and a medal that swings.
    ps = np.linspace(-1.75, 1.75, 21)
    uv = np.stack([ps * .55, 2.065 - .255 * np.cos(ps / 1.75 * np.pi / 2) ** .8], 1)
    p = J(uv, .036)
    A(tube(p, .015, sides=7, res=2).paint(TRIM).use('cloth').surface('smooth'))
    for i in (4, 6, 8, 10, 12, 14, 16):
        n = unit(J(uv[i:i + 1], .1)[0] - J(uv[i:i + 1], 0)[0])
        l = (.075, .095, .115, .135)[min(i, 20 - i) // 2 - 2]
        g = tube([(0, 0, -.010), (0, -.008, l * .5), (0, .008, l)], [.024, .019, 0], sides=8, res=2, sharp=180).grad('#e8c98c', '#fffaf0', 'z').use('bone').surface('smooth')
        A(g.aim(p[i] + n * .010, unit(V(0, 0, -1) + n * .12), n))


outfit()

# ================================================================ fur: sculpted locks in ordered rows

F = Fur()


def mantle():
    """A ruff of great locks from the neck over the shoulders, row over row, even on both sides."""
    BS = ['chest', 'clav.L', 'clav.R', 'neck']
    for row, (n, L, W, tilt, rx, ry, z0, z1, k) in enumerate((
            (5, .47, .36, -1.20, .46, .37, 2.12, .13, .42), (5, .42, .32, -1.0, .38, .31, 2.20, .09, .28), (4, .36, .27, -.75, .29, .24, 2.28, .03, .42))):
        for i in range(n + 1):
            ps = math.pi - (math.pi - k) * (i + .5 * (row % 2)) / n
            if ps < k - .01:
                continue
            for q in (1, -1):
                sx, cy = math.sin(ps), -math.cos(ps)
                if q < 0 and sx < .01:
                    continue
                base = V(q * sx * rx, .05 + cy * ry, z0 + z1 * sx ** 3 - .03 * max(-cy, 0))
                d = V(q * sx, cy, tilt - .3 * max(-cy, 0))
                f = 'furA' if ps < 1.05 else 'furB' if ps < 2.05 else 'furC' if ps < 2.85 else 'furH'
                f += '' if f == 'furH' else '.L' if q > 0 else '.R'
                s = 1 - .22 * (cy > .5) * (row < 2)
                F.lock(base, d, V(q * sx * .8, cy * .8, .65), L * s, W, near(base, BS), f, (0, 1, 2)[row], curl=.18, sway=.16 * q * (1 if cy < .3 else -.6) * (sx > .01))
    for q in (1, -1):          # from under the shoulder caps
        s = '.L' if q > 0 else '.R'
        for i in range(5):
            a = math.radians(-116 + 232 * i / 4)
            o = ap(0)
            p, n = ap(.17 + .04 * math.cos(a), -math.sin(a) * .262, math.cos(a) * .262), ap(0, -math.sin(a), math.cos(a)) - o
            d = ap(1.0, -math.sin(a) * .42, math.cos(a) * .20) - o + V(0, 0, -.45)
            f = V(q, 1, 1)
            F.lock(p * f, d * f, n * f, .36, .29, {'arm1' + s: 1.0}, 'furD' + s, 0, curl=.18, sway=.12 * q * np.sign(math.sin(a) + .01))


def arms():
    for q in (1, -1):
        s, f = '.L' if q > 0 else '.R', V(q, 1, 1)
        for row, (x, k, r, L, W, tone) in enumerate(((.46, 5, .150, .36, .270, 1), (.62, 5, .160, .30, .270, 0))):
            for i in range(k):
                a = 2 * np.pi * (i + .5 * (row % 2)) / k
                n = V(0, -math.sin(a), math.cos(a))
                under = math.sin(a / 2) ** 2
                o = ap(0)
                p, w = ap(x, *(n[1:] * r)), ap(*n) - o
                d = ap(1.0, *(n[1:] * .40)) - o + V(0, 0, -.10 - .75 * under)
                body = {'arm1' + s: .5, 'arm2' + s: .5} if row == 0 else {'arm2' + s: 1.0}
                F.lock(p * f, d * f, w * f, L * (1 + .40 * under * (row < 2)) * (1 - (.12, .40)[row] * max(math.sin(a), 0)), W, body, ('furE' if under > .5 else 'furF') + s, tone, curl=.18, sway=-.12 * np.sign(math.sin(a) + .01))


def legs():
    for q in (1, -1):
        s, f = '.L' if q > 0 else '.R', V(q, 1, 1)
        for row, (z, k, r) in enumerate(((.62, 4, .150), (.46, 4, .155), (.31, 4, .130))):
            for i in range(k):
                a = math.radians((-14 if row != 1 else 8) + (208 if row != 1 else 164) * i / (k - 1))
                n = V(math.cos(a), math.sin(a), 0)
                p = V(.352, .025, z) + n * r
                F.lock(p * f, V(n[0] * .5, n[1] * .5, -1) * f, n * f, .31, .265, {'leg2' + s: 1.0}, 'furG' + s, row % 2, curl=.18, sway=.10 * q * np.sign(math.cos(a) + .01))


def headfur():
    H = {'head': 1.0}
    hf = lambda p, d, n, L, W, b=H, f=None, **k: F.lock(HC + V(*p), V(*d), V(*n), L, W, b, f, **k)
    # Mane out from under the back of the mask.
    for row, (al, n, L, W) in enumerate(((172, 5, .38, .250), (202, 4, .40, .260))):
        for i in range(n):
            la = math.radians(-74 + 148 * i / (n - 1))
            t = math.radians(al + TILT)
            u = V(math.sin(la), -math.cos(la) * math.cos(t), math.cos(la) * math.sin(t))
            hf(u * (.29, .30, .30) + (0, .02, .02), u * (1, 1, .4) + (0, .5, -.75), u, L, W, H, 'crest2', tone=row, curl=.18, sway=.14 * np.sign(la) if abs(la) > .01 else 0)
    # Crest: three locks fanned out of the back of the shell.
    for x, y, z, L, a in ((.105, .315, .305, .36, .55), (-.105, .315, .305, .36, -.55), (0, .335, .335, .44, 0)):
        hf((x, y, z), (a, 1.0, .72 - abs(a) * .35), (a * .3, -.5, .8), L, .200, H, 'crest1', tone=2, curl=.24, sway=.14 * np.sign(a))
    for q in (1, -1):
        # Brows: one heavy stroke each, slanting to a scowl.
        hf((q * .040, -.276, .074), (q, .06, .40), (0, -.8, .5), .27, .098, H, None, tone=2, curl=.06, sway=-.10 * q, T=.42)
        # Cheeks: two rows of three sweeping back and down, larger towards the shoulder.
        for x, y, zs, L, W in ((.226, -.135, (-.010, -.095, -.180), .26, .175), (.250, .000, (-.010, -.115, -.220), .35, .235)):
            for j, z in enumerate(zs):
                hf((q * (x - .012 * j), y, z), (q * .85, .05 - max(-y - .1, 0) * 2, -.40 - .42 * j), (q * .8, -.6, .1), L * (1.10 + .06 * j), W, H, None, tone=(1, 0, 2)[j], curl=.18, sway=-.14 * q)
    # Beard: tiers of smooth locks that grow towards the middle, tipped with ice.
    JW = {'jaw': 1.0}
    for r, (n, w, y, z, L, W) in enumerate(((5, .180, -.235, -.262, .28, .178), (4, .135, -.305, -.258, .26, .166), (3, .080, -.345, -.246, .22, .150))):
        for i in range(n):
            x = -w + 2 * w * i / (n - 1)
            c = 1 - (x / .24) ** 2
            hf(V(x, y + 1.9 * x * x, z + .4 * x * x), (x * 2.0, -.24 - .10 * r, -1), (x * 2, -1, 0), L * (.62 + .50 * c), W, JW, 'beard1' if r < 1 or abs(x) > .11 else 'beard2',
               tone=(0, 1, 2)[r], curl=.12, sway=.8 * x)
    for i in range(4):          # throat, to close the gap between jaw and ruff
        a = math.radians(-66 + 132 * i / 3)
        hf((math.sin(a) * .20, -.13 - math.cos(a) * .04, -.27), (math.sin(a) * .6, -.45 * math.cos(a) - .1, -1), (math.sin(a), -math.cos(a), 0), .30, .27, {'neck': .5, 'head': .5}, None, tone=3, curl=.05)
    for x, z, L in ((-.105, -.365, .17), (0, -.425, .23), (.105, -.365, .17)):
        y = -.470 + 3.0 * x * x + .25 * (z + .425)
        g = tube([(0, .055, -.07), (0, .010, .02), (0, 0, L * .55), (0, .006, L)], [.020, .036, .026, .006], sides=10, res=2, sharp=180)
        m.add(g.grad('#38b2f8', '#e4fbff', 'z').tint('#eaf8ff', lambda v, n: smoothstep(v[:, 2], .05, -.01)).use('gem').surface('smooth').aim(big(HC + V(x, y, z)), (x * 1.4, -.16, -1)), 'beard1')


mantle()
arms()
legs()
_k = len(F.g)
headfur()
for _g in F.g[_k:]:
    _g.v = big(_g.v)
m.add(F.geo('skin', ('smooth', 1.0, 1.0)))
print('locks', len(F.g), 'tris', sum(len(x) - 2 for g in F.g for x in g.f), 'body', sum(len(x) - 2 for g in m.parts for x in g.f))

# ================================================================ motion: where things are -> bones

quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
Mq = lambda a: Matrix([list(r) for r in a]).to_quaternion()
HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}
mir = lambda v: V(-v[0], v[1], v[2])
G0 = mir(ap(*GRIP))
SD0, ST0 = V(sa, 0, -ca), V(math.cos(math.radians(15)), 0, math.sin(math.radians(15)))   # shaft down, blade toe
PALM = ap(1.20, -.02, 0)     # middle of the catching glove's pocket


class Body:
    """Forward kinematics on rotations about the monster's axes, as the kit defines them."""

    def __init__(s):
        s.q, s.l, s.R, s.T, s.over = {}, {}, {}, {}, {}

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
        s.over[up] = np.linalg.norm(d) - (a + b) * .998          # how much the limb is too short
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


STANCE = dict(
    hips=(0, .14, -.17, 10, 0, 0), waist=(6, 0, 0), chest=(5, 0, 0), head=(-6, 0, 0), jaw=(4,),
    heel=(-.20, -.86, .05), sd=(.42, -.30, -.90), st=(1, -.06, 0), hn=(-.30, -1, .12), flex=(0,), pr=(-1, .5, -.1),
    gl=(1.00, -.50, 1.34), pn=(-.12, -1, .05), fd=(.62, -.1, .8), pl=(.7, .4, -1), hold=(0,), close=(0,),
    fl=(.56, -.04, 0, 20, 0, 0), fr=(-.56, .02, 0, -20, 0, 0), kl=(.30, -1, 0), kr=(-.30, -1, 0), pad=(.5,),
    ff=(0,), auto=(0,))
HOLD_AT = .60                # the glove takes the shaft this far above the grip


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
    B.set('jaw', quat((4 + .5 * (c['jaw'][0] - 4), 0, 0)))          # a positive turn drops the chin
    # Legs.
    for q, sg in (('.L', 1), ('.R', -1)):
        x, y, z, yaw, pitch, roll = c['fl' if sg > 0 else 'fr']
        F = quat((pitch, roll, yaw))
        an = V(x, y, z + HEAD['foot.L'].z)
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, an, c['kl' if sg > 0 else 'kr'], V(0, 1, 0))
        ax = np.array(HEAD['foot' + q] - HEAD['leg2' + q])     # turn the shin so that its pad faces the shooter
        R = B.R['leg2' + q]
        ax = unit(R @ Vector(ax))
        n = np.array(R @ Vector((0, -1, 0)))
        a_, b_ = unit(n - ax * (n @ ax)), V(0, -1, 0)
        b_ = unit(b_ - ax * (b_ @ ax))
        an_ = math.atan2(np.dot(np.cross(a_, b_), ax), a_ @ b_) * c['pad'][0]
        B.aim('leg2' + q, Quaternion(Vector(ax), an_) @ R)
        B.aim('foot' + q, F.slerp(B.R['leg2' + q], float(np.clip(c['ff'][0], 0, 1))))      # kneeling, the foot follows the shin
    # Stick, then the hand that holds it.
    s, t, n0 = unit(c['sd']), c['st'], unit(c['hn'])
    G = np.asarray(c['heel'], float) - s * HEEL
    RS = Mq(frame3(s, t) @ frame3(SD0, ST0).T)
    au = float(np.clip(c['auto'][0], 0, 1))
    f = G - B.at('chest', HEAD['arm1.R'])
    for _ in range(5 if au > 0 else 1):          # auto: the hand turns about the shaft to stay in line with the forearm
        n = unit(n0 * (1 - au) + unit(np.cross(unit(f), s) + .2 * n0) * au)
        RH = Mq(frame3(s, n) @ frame3(SD0, (0, -1, 0)).T)
        W = G - np.array(RH @ Vector(G0 - HEAD['hand.R']))
        reach(B, '.R', W, c['pr'])
        f = W - B.at('arm2.R', HEAD['arm2.R'])
    B.aim('hand.R', RH)
    B.aim('stick', RS)
    ax = Vector(np.cross(SD0, ST0))
    B.set('stk1', Quaternion(ax, math.radians(c['flex'][0]) * .5))
    B.set('stk2', Quaternion(ax, math.radians(c['flex'][0]) * .5))
    # Catching glove, free or closed round the top of the shaft.
    RL = Mq(frame3(c['fd'], c['pn']) @ frame3((ca, 0, -sa), (0, -1, 0)).T)
    WL = np.asarray(c['gl'], float)
    w = float(np.clip(c['hold'][0], 0, 1))
    if w > 0:
        top = G - s * HOLD_AT
        sh_ = B.at('chest', HEAD['arm1.L'])
        f = top - sh_
        f = unit(f - s * (f @ s))
        RL2 = Mq(frame3(f, np.cross(f, s)) @ frame3((ca, 0, -sa), (0, -1, 0)).T)
        W2 = top - np.array(RL2 @ Vector(PALM - np.array(HEAD['hand.L'])))
        RL, WL = RL.slerp(RL2, w), WL * (1 - w) + W2 * w
    reach(B, '.L', WL, c['pl'])
    B.aim('hand.L', RL)
    k = c['close'][0] + (75 - c['close'][0]) * w
    ax = Vector(ap(1, 0, 1) - ap(0, 0, 0)).normalized()
    B.set('gfing', Quaternion(ax, math.radians(-k * .55)))
    B.set('gthumb', Quaternion(ax, math.radians(k * .55)))
    return B


def reach(B, q, W, pole):
    B.set('clav' + q, Quaternion())
    B.two('arm1' + q, 'arm2' + q, 'hand' + q, W, pole, V(0, -1, 0))
    D = B.q['arm1' + q].copy()
    B.set('clav' + q, quat((0, -9 if q == '.L' else 9, 0)) @ Quaternion().slerp(D, .22))
    B.two('arm1' + q, 'arm2' + q, 'hand' + q, W, pole, V(0, -1, 0))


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


# ---- things that swing: (bone, spring, damping, how much gravity decides its rest, ripple in degrees, phase)
SWING = [('furA', .16, .72, 0, 4.5, 0), ('furB', .16, .72, 0, 4.5, .8), ('furC', .15, .72, 0, 4.5, 1.6), ('furD', .13, .76, .45, 5, 2.0),
         ('furE', .12, .77, .5, 6, 2.8), ('furF', .15, .74, .15, 5, 2.4), ('furG', .16, .72, .2, 4, 3.4)]
SWING = [(n + q, *r) for n, *r in SWING for q in ('.L', '.R')]
SWING += [('furH', .15, .72, .1, 4, 2.2), ('beard1', .17, .72, .35, 4, .6), ('beard2', .13, .76, .35, 6, 1.5),
          ('crest1', .2, .7, 0, 5, .3), ('crest2', .17, .72, 0, 5, 1.2)]
SWING = [r for r in SWING if r[0] in m.bones]


def static(B, b, grav, ripple, ph, w):
    """Where a swinging part would rest in this pose, with the ripple of the wind on it."""
    p = PAR[b]
    h = B.at(p, HEAD[b])
    d0 = np.array(m.bones[b][1]) - np.array(m.bones[b][0])
    L = np.linalg.norm(d0)
    d = np.array(B.R[p] @ Vector(d0)) / L
    d = unit(d * (1 - grav) + V(0, 0, -1) * grav)
    side = np.array(B.R[p] @ Vector(unit(np.cross(d0, (.3, .2, 1)))))
    d = unit(d + side * math.radians(ripple) * math.sin(w - ph) + V(0, 0, 1) * math.radians(ripple) * .5 * math.sin(w - ph - 1))
    return h, d, L


def simulate(bodies, L, loop, turns):
    """Springs for the swinging parts; adds their rotations to the bodies."""
    st, runs = {}, 3 if loop else 1
    phase = [2 * math.pi * turns * (f / L if loop else float(smoothstep(f, 0, L))) for f in range(L + 1)]
    for run in range(runs):
        for f, B in enumerate(bodies):
            for b, k, c, grav, rip, ph in SWING:
                h, d, ln = static(B, b, grav, rip, ph, phase[f])
                tgt = h + d * ln
                if b not in st:
                    st[b] = [tgt.copy(), V(0, 0, 0), tgt.copy()]
                x, v, old = st[b]
                for _ in range(2):
                    v = (v + (tgt - x) * k) * c
                    x = x + v
                x = h + unit(x - h) * ln
                if np.dot(unit(x - h), d) < (.84 if b.startswith('beard') else .45):          # never swings too far
                    x = h + unit(unit(x - h) + d * .8) * ln
                st[b] = [x, v, tgt]
                e = 1.0 if loop else float(smoothstep(f, L, L - 12))
                now = unit((x - h) * e + d * ln * (1 - e))
                base = B.R[PAR[b]]
                a = Vector(base @ Vector(unit(np.array(m.bones[b][1]) - np.array(m.bones[b][0]))))
                B.aim(b, a.rotation_difference(Vector(now)) @ base)
    return bodies


_e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))


def make(name, L, keys, extra=None, loop=False, fine=(), turns=2, fx=None, **ev):
    """Solve every frame, run the springs, write the clip."""
    global ST
    fn = controls(keys, L, extra)
    bodies = [solve(fn(f)) for f in range(L + 1)]
    over = max(max(b.over.values()) for b in bodies)
    if over > .05:
        print(f'  {name}: a limb is {over:.2f} m too short')
    simulate(bodies, L, loop, turns)
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'} | {b: dict(loc=v) for b, v in SOLID.items()})
    keep = sorted(set(range(0, L + 1, 2)) | set(fine) | {L})
    out = {f: {b: dict(rot=_e(bodies[f].q[b] @ ST.q[b].inverted()), loc=tuple(bodies[f].l[b] - ST.l[b])) for b in ST.q if b != 'root'}
           for f in keep}
    for f, p in (fx(bodies) if fx else {}).items():
        out.setdefault(f, {}).update(p)
    m.clip(name, L, out, loop=loop, **ev)
    return bodies


# ================================================================ effects: shapes

PARK = V(0, .05, 1.2)        # hidden effects wait here, inside his chest
HEAD['root'] = Vector((0, 0, 0))
SOLID = {}                   # solid effects are modelled far out, so that they cast no baked shade on him


def fxbone(name, *geos, parent='root', at=None):
    """A bone for an effect. Its parts are modelled about the origin."""
    solid = any(g.mat.split(':')[0] != 'fx' for g in geos)
    a = PARK if at is None else at
    if solid and at is None:
        i = len(SOLID)
        a = V(9 + 4 * (i % 5), 8 + 4 * (i // 5), 1.5)
        SOLID[name] = tuple(PARK - a)
    m.bone(name, tuple(a), tuple(a + V(0, 0, .2)), parent)
    HEAD[name], PAR[name] = Vector(a), parent
    for g in geos:
        m.add(g.move(*a), name)


def fxg(v, f, c, a):
    v = np.asarray(v, float)
    c = np.tile(rgb(c), (len(v), 1)) if isinstance(c, str) else np.asarray(c, float)
    return Geo(v, f, np.column_stack([c, np.full(len(v), a) if np.isscalar(a) else a]), 'fx')


C0, C1, C2, C3 = '#ffffff', '#bff2ff', ICE, '#1f8fff'
fib = lambda n, k=0: [V(math.cos(t) * math.sin(p), math.sin(t) * math.sin(p), math.cos(p)) for p, t in
                      ((math.acos(1 - 2 * (i + .5) / n), math.pi * (1 + 5 ** .5) * (i + .5) + k) for i in range(n))]


def spikes(dirs, r0, r1, w, c0=C0, c1=C2, a1=0.0):
    """Clean rays: four-sided points along dirs; every other one is shorter."""
    out = []
    for i, d in enumerate(dirs):
        d = unit(d)
        x = unit(np.cross(d, (.31, .22, 1)))
        y, l = np.cross(d, x), r1 * (1 if i % 2 == 0 else .62)
        v = [d * r0] + [d * (r0 + (l - r0) * .22) + (x * math.cos(q) + y * math.sin(q)) * w for q in np.arange(4) * np.pi / 2] + [d * l]
        f = [(0, 2 + (j + 1) % 4 - 1, 1 + j) for j in range(4)] + [(1 + j, 1 + (j + 1) % 4, 5) for j in range(4)]
        out.append(fxg(v, f, [rgb(c0)] + [rgb(c0)] * 4 + [rgb(c1)], [.9, .95, .95, .95, .95, a1]))
    return out


def halo(R, w0, w1, c=C2, a=.9, seg=40, pts=0, amp=0.0, z=0.0):
    """A flat ring on the ground, clear at both edges; pts and amp give it frost points outside."""
    seg = pts * 8 if pts else max(seg, 64)
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    k = 1 + amp * np.abs(np.cos(t * pts / 2)) ** 3 if pts else np.ones(seg)
    rows = [(R - w0, 0, c), (R - w0 * .25, a * .8, C1), (R, a, C0), (R + w1, 0, c)]
    v = np.vstack([np.stack([np.cos(t) * r * (k if i == 3 else 1), np.sin(t) * r * (k if i == 3 else 1), np.full(seg, z)], 1) for i, (r, _, _) in enumerate(rows)])
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(3) for j in range(seg)]
    return fxg(v, f, np.vstack([np.tile(rgb(q), (seg, 1)) for _, _, q in rows]), np.repeat([q for _, q, _ in rows], seg))


def flake(R, c=C1, c1=C2, w=.05, a=.95):
    """A six-armed snowflake lying flat."""
    v, f, col, al = [], [], [], []

    def bar(p, q, w0, w1):
        d = unit(np.append(q - p, 0))
        s = V(-d[1], d[0])
        n = len(v)
        v.extend([p - s * w0, p + s * w0, q + s * w1, q - s * w1, q + d[:2] * w1 * 2.2])
        f.extend([(n, n + 3, n + 2, n + 1), (n + 3, n + 4, n + 2)])
        col.extend([rgb(C0)] * 2 + [rgb(c)] * 2 + [rgb(c1)])
        al.extend([a] * 5)
    for i in range(6):
        t = i * np.pi / 3
        d, s = V(math.cos(t), math.sin(t)), V(-math.sin(t), math.cos(t))
        bar(d * 0, d * R * .92, w * R, w * R * .8)
        for r, l in ((.42, .30), (.66, .22)):
            for q in (1, -1):
                bar(d * R * r, d * R * (r + l * .75) + s * q * R * l, w * R * .85, w * R * .6)
    v = np.array(v)
    return fxg(np.column_stack([v, np.zeros(len(v))]), f, col, al)


def crown(R0, R1, h, n, c0=C0, c1=C2, a=.95, a0=-math.pi, a1=math.pi, lean=0.0, z=0.0):
    """A splash of snow: a ring of pointed tongues that opens upwards."""
    full = a1 - a0 > 6.2
    k = 2 * n + (0 if full else 1)
    t = a0 + (a1 - a0) * np.arange(k) / (2 * n)
    up_ = np.where(np.arange(k) % 2 == 1, np.where(np.arange(k) % 4 == 1, 1.0, .70), .30)
    e = np.ones(k) if full else np.sin(np.pi * np.clip(np.arange(k) / (k - 1), .06, .94)) ** .6
    q, j = np.arange(4 * k if full else 4 * k - 3) / 4, np.arange(k + 1) % k          # round the tongues off
    j0 = np.floor(q).astype(int)
    w = smoothstep(q - j0)
    ease = lambda x: x[j[j0]] * (1 - w) + x[j[np.minimum(j0 + 1, k)]] * w
    tip = ease(np.where(np.arange(k) % 2 == 1, a * .55, 0.0))
    up_, e, t = ease(up_), ease(e), a0 + (a1 - a0) * q / (2 * n)
    k = len(q)
    ring_ = lambda r, zz: np.stack([np.cos(t) * r, np.sin(t) * r - lean * zz, np.broadcast_to(zz, k)], 1)
    v = np.vstack([ring_(R0, np.zeros(k)), ring_(R0 + (R1 - R0) * .45 * up_ * e, h * .55 * up_ * e), ring_(R0 + (R1 - R0) * up_ * e, h * up_ * e)]) + (0, 0, z)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(2) for j in range(k if full else k - 1)]
    al = np.concatenate([np.full(k, a * .75), np.full(k, a), tip])
    return fxg(v, f, np.vstack([np.tile(rgb(c), (k, 1)) for c in (c0, c0, c1)]), al)


def blob(r, at=(0, 0, 0), c=C0, a=.5, seg=10):
    """A soft puff: three discs that fade outwards, crossed."""
    out = []
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    for k in range(3):
        q = np.stack([np.cos(t), np.sin(t), 0 * t], 1)[:, [(0, 1, 2), (0, 2, 1), (2, 0, 1)][k]]
        v = np.vstack([[(0, 0, 0)], q * r * .55, q * r]) + at
        f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)] + [(1 + j, 1 + seg + j, 1 + seg + (j + 1) % seg, 1 + (j + 1) % seg) for j in range(seg)]
        out.append(fxg(v, f, np.vstack([[rgb(C0)], np.tile(rgb(c), (seg, 1)), np.tile(rgb(c), (seg, 1))]), np.concatenate([[a], np.full(seg, a * .62), np.zeros(seg)])))
    return out


def ice(r, h, sides=6, at=(0, 0, 0), d=(0, 0, 1), both=False, tall=False):
    """An even crystal. both: pointed at both ends, about its middle."""
    prof = [(0, -.5), (.72, -.22), (1, .06), (.0, .5)] if both else [(.80, 0), (1, .28), (.80, .62), (0, 1)] if tall else [(.70, 0), (1, .45), (.88, .70), (0, 1)]
    v, f = [], []
    t = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    for q, z in prof:
        v.append(np.array([(0, 0, z * h)]) if q == 0 else np.stack([np.cos(t) * q * r, np.sin(t) * q * r, np.full(sides, z * h)], 1))
    n0 = 0
    for a, b in zip(v, v[1:]):
        n1 = n0 + len(a)
        for j in range(sides):
            j2 = (j + 1) % sides
            f.append((n0, n1 + j2, n1 + j) if len(a) == 1 else (n0 + j, n0 + j2, n1) if len(b) == 1 else (n0 + j, n0 + j2, n1 + j2, n1 + j))
        n0 = n1
    g = Geo(np.vstack(v), f, mat='gem', sharp=20)
    g.grad('#0f6fe0', '#58cfff', 'z').tint('#f2feff', lambda v, n: smoothstep(v[:, 2], v[:, 2].max() * .62, v[:, 2].max()) * .95)
    return g.surface('smooth').aim(at, d, (0, -1, 0) if abs(unit(d)[1]) < .9 else (0, 0, 1))


def puck(k=1.0):
    """A disc of ice with a burning edge."""
    g = lathe([(0, -.055), (.135, -.055), (.160, -.035), (.160, .035), (.135, .055), (.105, .055), (.098, .042), (0, .042)], 16, sharp=35).scale(k)
    g.paint('#58c4ff').tint('#f2feff', lambda v, n: (n[:, 2] > .7) * .8)
    e = ring(.158 * k, .016 * k, 16, 5).paint('#d8fbff').use(GLOW)
    return [g.use('gem').surface('smooth'), e] + [flake(.092 * k, C2, C3, .10, 1.0).move(0, 0, .047 * k)]


def comet(L):
    """The trail of the puck along +Z: broad blue wings of light, a white core and three strands that wind round it."""
    out = []
    t = np.linspace(0, 1, 7)
    for w, c, c1, a, n in ((.40, C2, C3, .60, 3), (.17, C0, C1, .95, 3)):
        for k in range(n):
            q = math.pi * k / n + (.3 if w < .3 else 0)
            s = V(math.cos(q), math.sin(q), 0)
            wd = w * np.clip(np.minimum(t * 9 + .35, 1), 0, 1) * (1 - t) ** .7
            z = V(0, 0, 1) * L * (1 if w > .3 else .7)
            v = np.vstack([s * wd[:, None] + z * t[:, None], 0 * wd[:, None] + z * t[:, None], -s * wd[:, None] + z * t[:, None]])
            f = [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(2) for j in range(6)]
            col = np.array([mix(rgb(c), rgb(c1), x) for x in t])
            out.append(fxg(v, f, np.tile(col, (3, 1)), np.concatenate([0 * t, a * (1 - t ** 1.5), 0 * t])))
    for k in range(3):
        q = np.linspace(0, 1, 34)
        ph = 2 * np.pi * (k / 3 + q * 1.3)
        p = np.stack([np.cos(ph) * (.10 + .22 * q), np.sin(ph) * (.10 + .22 * q), q * L * .92], 1)
        g = tube(p, list(.032 * (1 - q) ** .8 + .002), sides=4, res=1, cap='none')
        x = np.clip(g.v[:, 2] / L, 0, 1)
        out.append(fxg(g.v, g.f, mix(C0, C2, x), .95 * (1 - x)))
    return out


# the ice goal: he turns it round, so that the net swells towards the rival
GY, GW, GH = -1.16, 1.42, 1.86


def net_pt(u, v, h=0.0):
    b = .16 + .34 * (1 - abs(u) ** 3) * math.sin(math.pi * (.12 + .76 * v))
    return V(u * GW * (1 - .03 * math.sin(math.pi * v)), -(b if 0 < v < 1 and abs(u) < 1 else 0) - h, v * GH)


def goal():
    c = .22
    p = [(-GW, 0, -.05), (-GW, 0, GH * .5), (-GW, 0, GH - c), (-GW + c * .3, 0, GH - c * .3), (-GW + c, 0, GH), (0, 0, GH), (GW - c, 0, GH), (GW - c * .3, 0, GH - c * .3), (GW, 0, GH - c), (GW, 0, GH * .5), (GW, 0, -.05)]
    fr = tube(p, .070, sides=8, res=2, sharp=180).grad('#2f9cf0', '#c9f4ff', 'z', 0, GH).use('gem').surface('smooth')
    out = [fr]
    for x, z, up_ in ((-GW, .42, 1), (GW, .42, 1), (-GW, 1.12, 1), (GW, 1.12, 1), (-.72, GH, 0), (.72, GH, 0), (0, GH, 0)):
        d = V(0, 0, .055) if up_ else V(.055, 0, 0)
        out.append(tube([V(x, 0, z) - d, V(x, 0, z) + d], .084, sides=12, res=1, cap='flat', sharp=40).paint(KIT).use('bone').surface('smooth'))
    for q in (1, -1):
        for x, h, r, dx in ((0, .52, .12, 0), (.17, .34, .085, .35), (-.15, .30, .08, -.35)):
            out.append(ice(r, h, 6, (q * (GW + x), -.02, -.04), (q * dx, -.15, 1)))
    return out


def net():
    out = []
    us, vs = np.linspace(-1, 1, 11), np.linspace(0, 1, 7)
    line = lambda pts: tube(pts, .015, sides=3, res=1, cap='none')
    for u in us[1:-1]:
        g = line([net_pt(u, v) for v in vs])
        out.append(fxg(g.v, g.f, '#e9fbff', .85))
    for v in vs[1:-1]:
        g = line([net_pt(u, v) for u in us])
        out.append(fxg(g.v, g.f, '#e9fbff', .85))
    k = len(us)
    P = np.array([net_pt(u, v, .01) for v in vs for u in us])
    f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(vs) - 1) for j in range(k - 1)]
    out.append(fxg(P, f, mix(C2, C0, P[:, 2] / GH), .10))
    return out


up3 = [V(math.cos(t) * .9, math.sin(t) * .9, z) for t, z in zip(np.arange(9) * 2 * np.pi / 9, (.5, 1.1, .3, .9, .5, 1.3, .4, 1.0, .6))]
for n in ('fx_br1', 'fx_br2'):
    fxbone(n, *blob(.15, (0, 0, 0), a=.60), *blob(.12, (.10, -.12, .05), a=.50), *blob(.13, (-.09, -.15, .02), a=.50), *blob(.09, (.02, -.28, .10), a=.40))
fxbone('fx_tap', crown(.10, .30, .20, 7), halo(.24, .10, .10, a=.7, seg=24))
# attack
fxbone('fx_frost', flake(.62), halo(.70, .16, .12, seg=36, pts=12, amp=.10), fxg(*(lambda t: (np.vstack([[(0, 0, -.004)], np.stack([np.cos(t) * .66, np.sin(t) * .66, 0 * t - .004], 1)]), [(0, 1 + j, 1 + (j + 1) % 24) for j in range(24)]))(np.linspace(0, 2 * np.pi, 24, endpoint=False)), C3, np.r_[.55, np.full(24, .05)]))
fxbone('fx_cryA', *[ice(.075, .40, 6, (math.cos(t) * .44, math.sin(t) * .44, -.05), (math.cos(t) * .55, math.sin(t) * .55, 1)) for t in np.arange(6) * np.pi / 3])
fxbone('fx_cryB', *[ice(.055, .27, 6, (math.cos(t) * .56, math.sin(t) * .56, -.04), (math.cos(t) * .9, math.sin(t) * .9, 1)) for t in (np.arange(6) + .5) * np.pi / 3])
fxbone('fx_puck', *puck(1.35))
fxbone('fx_tail', *comet(2.6))
for i in range(4):
    fxbone(f'fx_sh{i + 1}', *[ice(.062 - .008 * k, .30 - .04 * k, 5, V(math.cos(t), math.sin(t), 0) * (.24 + .05 * k), (math.cos(t) * .5, math.sin(t) * .5, 1), True) for k, t in enumerate(np.arange(3) * 2.1 + i)])
for i in range(3):
    fxbone(f'fx_rg{i + 1}', halo(.52, .16, .14, seg=36, pts=6, amp=.16))
fxbone('fx_flash', *spikes(fib(14, .4), .05, .95, .075))
fxbone('fx_sprA', crown(.20, 1.05, .95, 9, a0=math.radians(-165), a1=math.radians(-15)), crown(.14, .70, .62, 7, C0, C1, a0=math.radians(-150), a1=math.radians(-30)))
fxbone('fx_sprB', crown(.22, .72, .40, 11))
fxbone('fx_wave', halo(.60, .22, .16, seg=36, pts=12, amp=.08))
fxbone('fx_bst', *spikes(fib(20, 1.1), .08, 1.45, .10))
fxbone('fx_ice', *[ice(.13 if i % 2 else .16, .80 if i % 2 else 1.12, 6, d * .10, d) for i, d in enumerate(fib(11, .7))])
fxbone('fx_brg', halo(.80, .26, .20, seg=36, pts=12, amp=.12))
fxbone('fx_brh', halo(.80, .20, .16, seg=36))
fxbone('fx_flk', flake(1.25, w=.055))
for i in range(6):
    fxbone(f'fx_bs{i + 1}', ice(.075, .34, 5, both=True))
fxbone('fx_mist', *[g for x, y, z, r in ((0, 0, 0, .55), (.40, .1, .1, .40), (-.38, .15, .05, .42), (.05, -.3, .25, .38)) for g in blob(r, (x, y, z), C1, .42)])
# defence
fxbone('fx_goal', *goal())
fxbone('fx_net', *net())
WALL = [(0, -2.02, 1.0), (.60, -1.95, .90), (-.60, -1.95, .90), (1.18, -1.74, .78), (-1.18, -1.74, .78), (1.68, -1.36, .62), (-1.68, -1.36, .62)]
for i, (x, y, h) in enumerate(WALL):
    q = np.sign(x)
    fxbone(f'fx_w{i + 1}', ice(.120 * h ** .5, .66 * h, 6, (0, 0, 0), (q * .14, .06, 1), tall=True), ice(.086, .42 * h, 6, (.120 * (q or 1), -.02, 0), ((q or 1) * .40, -.05, 1), tall=True), ice(.076, .34 * h, 6, (-.120 * (q or 1), -.02, 0), (-(q or 1) * .32, -.10, 1), tall=True))
for q in 'LR':
    fxbone('fx_sl' + q, crown(.42, 1.0, .55, 13), halo(.62, .20, .20, seg=36))
fxbone('fx_crk', flake(1.5, C1, C2, .045, .85), halo(1.75, .30, .14, seg=56, pts=18, amp=.06, a=.8))
fxbone('fx_inc', *[ice(.12, .62, 6, both=True)], *comet(1.9))
fxbone('fx_hit', *spikes(fib(16, .2), .05, .85, .070))
fxbone('fx_hrg', halo(.50, .18, .16, seg=40, pts=12, amp=.10))
fxbone('fx_cpk', *puck(1.0), *blob(.34, a=.55, c=C2), parent='hand.L', at=PALM + V(0, .165, 0))       # waits between the pocket and the back of the glove
fxbone('fx_shine', *spikes([V(math.cos(t), 0, math.sin(t)) for t in np.arange(8) * np.pi / 4], .10, .62, .035), parent='hand.L', at=PALM + V(0, -.10, 0))


class Track:
    """Keys for the effects. T(bone, (frame, place in the world, size[, turn]), ...); hidden before and after."""

    def __init__(s):
        s.t = {}

    def __call__(s, name, *keys):
        d = s.t.setdefault(name, {})
        for f, p, k, *r in keys:
            k = max(k, .24) if name in SOLID and np.isscalar(k) else k          # an inked speck would look like dirt
            d[f] = dict(loc=(0, 0, 0) if p is None else tuple(np.asarray(p, float) - PARK), scale=k, rot=tuple(r[0]) if r else (0, 0, 0))
        fr = sorted(k[0] for k in keys)
        for f, s_ in ((fr[0], -1), (fr[-1], 1)):
            if f + s_ not in d:
                d[f + s_] = dict(scale=HIDDEN) if name in SOLID else dict(d[f], scale=HIDDEN)      # solid ones go straight home
            if f + 2 * s_ not in d:
                d[f + 2 * s_] = dict(scale=HIDDEN)

    def out(s, L):
        o = {}
        for n, d in s.t.items():
            for f, k in d.items():
                if 0 < f < L:
                    o.setdefault(f, {})[n] = k
        return o


mouth = lambda B: B.at('jaw', big(HC + V(0, -.36, -.16)))


def breath(T, bodies, name, f0, n=18, size=1.0, far=.95):
    """A puff of frost that leaves the mouth, grows, rises and fades."""
    o = mouth(bodies[f0])
    for i in range(0, n + 1, 3):
        t = i / n
        T(name, (f0 + i, o + V(0, -.05 - far * (1 - (1 - t) ** 2), -.10 * t + .22 * t * t), size * (.25 + 1.15 * t ** .7) * (1 - smoothstep(t, .62, 1) * .97) + .002, (0, 0, 40 * t)))


# ================================================================ idle

IDLE = 88


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, k = math.sin(w), (1 - math.cos(2 * w)) / 2
    hump = lambda a, r: math.exp(-(((f - a + IDLE / 2) % IDLE - IDLE / 2) / r) ** 2)
    c['hips'] = c['hips'] + V(.085 * s, .015 * math.cos(w), -.035 * k, 2 * k, 2.2 * s, 5 * s)
    c['waist'] = c['waist'] + V(1.5 * k, -1.2 * s, 0)
    c['chest'] = c['chest'] + V(-3.0 * math.sin(2 * w + .6), -1.6 * s, 2 * s)
    c['head'] = c['head'] + V(2.0 * math.sin(2 * w + .2), 2.5 * s, -7 * s + 9 * hump(66, 9))
    c['jaw'] = c['jaw'] + V(9 * hump(9, 5) + 9 * hump(53, 5))
    tap = hump(35, 4.0) + hump(49, 4.0)
    c['heel'] = c['heel'] + V(.045 * s, .02 * tap, .15 * tap)
    c['sd'] = c['sd'] + V(0, .06 * tap, 0)
    c['gl'] = c['gl'] + V(.05 * s, -.03 * k, .035 * math.sin(2 * w + 1))
    c['close'] = c['close'] + V(16 * hump(70, 5) - 4)
    return c


def idle_fx(bodies):
    T = Track()
    breath(T, bodies, 'fx_br1', 8, 24, 1.25)
    breath(T, bodies, 'fx_br2', 52, 24, 1.25)
    for f in (41, 55):
        p = np.array(bodies[f].at('stk2', HEAD['stk2'] + Vector(V(sa, 0, -ca) * (HEEL - .60)))) * (1, 1, 0) + V(.22, 0, .01)
        T('fx_tap', (f, p, .45), (f + 3, p, 1.0), (f + 8, p, 1.25), (f + 11, p, .02))
    return T.out(IDLE)


make('idle', IDLE, {}, breathe, loop=True, fx=idle_fx, fine=(33, 35, 37, 39, 41, 43, 47, 49, 51, 53, 55))

# ================================================================ attack: the slap shot

AL, SHOT, HIT = 68, 29, 35
P0, P1 = V(-.86, -.62, .10), V(0, -6.2, 1.5)
K = dict
ATTACK = {
    7: K(hips=(.02, .16, -.24, 14, 0, -28), waist=(8, 0, -6), chest=(6, 0, -6), head=(14, 0, -22), jaw=(6,), heel=(-.62, -.80, .16), sd=(.10, -.25, -.95), st=(.35, -1, 0),
         hn=(-.4, -1, .1), gl=(.70, -.72, 1.20), fd=(.2, -.7, .7), pn=(-.5, -.8, 0), hold=(0,), auto=(.3,), fl=(.44, -.30, .03, -8, 0, 0), fr=(-.42, .18, 0, -45, 0, 0), kl=(-.05, -1, 0), kr=(-.8, -.8, 0), pad=(.3,)),
    13: K(hips=(.10, .10, -.24, 13, 0, -62), waist=(9, 0, -6), chest=(8, 0, -4), head=(16, 0, -48), jaw=(8,), heel=(-.80, -.30, .06), sd=(-.30, -.10, -.94), st=(-1, 0, 0), hn=(-.2, -1, 0),
          gl=(-.10, -.62, 1.45), hold=(1,), auto=(1,), pr=(-.4, 1, -.2), pl=(-.2, -1, -.3), fl=(.26, -.52, 0, -42, 0, 0), fr=(.02, .50, 0, -82, 0, 0), kl=(-.9, -.6, 0), kr=(-1, -.1, 0), pad=(0,)),
    22: K(hips=(.10, .26, -.20, -2, 0, -84), waist=(0, -4, -16), chest=(-4, -6, -22), head=(2, 0, -30), jaw=(18,), heel=(-.46, 1.28, 2.62), sd=(-.12, .56, .82), st=(-1, .1, 0), pr=(-.2, .9, -.6),
          pl=(-.6, -.8, .1), fl=(.22, -.62, .06, -36, -10, 0), fr=(.06, .50, 0, -92, 0, 0), kr=(-1, 0, 0)),
    25: K(hips=(.10, .28, -.21, -3, 0, -86), waist=(0, -4, -17), chest=(-5, -7, -25), head=(4, 0, -28), jaw=(22,), heel=(-.42, 1.36, 2.60), sd=(-.10, .62, .78), fl=(.20, -.64, .05, -32, -8, 0), flex=(0,)),
    27: K(hips=(.04, .06, -.30, 10, 0, -66), waist=(6, 0, -6), chest=(8, 0, -8), head=(-4, 0, -30), heel=(-.92, .78, .55), sd=(-.40, .66, -.64), flex=(8,), fl=(.18, -.84, 0, -28, 0, 0)),
    29: K(hips=(-.02, -.14, -.36, 18, 0, -42), waist=(12, 0, 6), chest=(12, 0, 10), head=(-12, 0, -20), jaw=(26,), heel=(-.84, -.50, .06), sd=(-.32, .16, -.93), st=(-1, 0, 0), flex=(26,), hold=(1,), auto=(1,)),
    31: K(hips=(-.04, -.24, -.34, 16, 0, -20), waist=(10, 0, 12), chest=(10, 0, 18), head=(-16, 0, -14), heel=(-.70, -1.42, .32), sd=(-.16, -.66, -.73), st=(-1, 0, .1), flex=(-14,), pr=(-.8, .5, -.4), pl=(.6, -.2, -.8)),
    35: K(hips=(-.04, -.30, -.28, 8, 0, 6), waist=(4, 0, 14), chest=(2, 0, 20), head=(-15, 0, -4), jaw=(30,), heel=(-.26, -1.92, 1.52), sd=(.18, -.90, .26), st=(-.9, 0, .5), flex=(5,), hold=(1,), auto=(1,),
          fl=(.24, -.88, 0, -14, 0, 0), fr=(-.18, .40, .04, -66, 16, 0), kr=(-1, -.4, 0), kl=(-.2, -1, 0), pad=(0,)),
    45: K(hips=(-.04, -.29, -.27, 6, 0, 8), waist=(4, 0, 14), chest=(0, 0, 20), head=(-14, 0, 0), jaw=(24,), heel=(-.24, -1.90, 1.60), sd=(.18, -.88, .30), st=(-.9, 0, .5), flex=(0,), hold=(1,), auto=(1,),
          pr=(-.8, .5, -.4), pl=(.6, -.2, -.8), fl=(.24, -.88, 0, -14, 0, 0), fr=(-.18, .39, .03, -64, 12, 0), kr=(-1, -.4, 0), kl=(-.2, -1, 0), pad=(0,)),
    54: K(hips=(0, -.04, -.24, 10, 0, 2), waist=(6, 0, 4), chest=(5, 0, 6), head=(0, 0, 0), jaw=(8,), heel=(-.16, -1.30, .62), sd=(.34, -.72, -.55), st=(.5, .1, .8), hold=(0,), auto=(.4,), hn=(-.35, -.9, .3),
          gl=(.80, -.82, 1.46), fd=(.5, -.4, .8), pn=(-.2, -1, 0), fl=(.42, -.40, .04, 6, 0, 0), fr=(-.36, .22, .03, -44, 0, 0), kl=(.1, -1, 0), kr=(-.6, -.9, 0), pad=(.3,)),
    61: K(hips=(0, .11, -.19, 10, 0, 0), heel=(-.20, -.90, .10), sd=(.42, -.34, -.86), st=(1, -.1, .1), auto=(0,), close=(0,), pad=(.5,), jaw=(4,))}


def shot(f):
    """The puck on its way: straight and fast, with a slight rise and dip."""
    t = (f - SHOT) / (HIT - SHOT)
    return P0 + (P1 - P0) * t + V(0, 0, .22) * math.sin(math.pi * t)


def attack_fx(bodies):
    T = Track()
    breath(T, bodies, 'fx_br1', 5, 15)
    breath(T, bodies, 'fx_br2', 24, 18, 1.2)
    G = P0 * (1, 1, 0) + V(0, 0, .015)
    # Frost draws a star on the ground, crystals close in on it and leave the puck of ice behind.
    T('fx_frost', (2, G, .1, (0, 0, -60)), (9, G, 1.0, (0, 0, 0)), (12, G, .94), (22, G, 1.0, (0, 0, 14)), (28, G, 1.06, (0, 0, 20)), (33, G, 1.35, (0, 0, 30)), (40, G, .02, (0, 0, 40)))
    T('fx_cryA', (4, G, .1), (8, G, 1.08), (11, G, 1.0), (14, G, 1.02, (0, 0, 20)), (20, G, .30, (0, 0, 120)), (21, G, .02, (0, 0, 130)))
    T('fx_cryB', (6, G, .1), (10, G, 1.08), (13, G, 1.0), (16, G, 1.02, (0, 0, -20)), (22, G, .30, (0, 0, -120)), (23, G, .02, (0, 0, -130)))
    T('fx_puck', (10, P0, .05), (16, P0 + V(0, 0, .30), .80, (12, 0, 160)), (21, P0 + V(0, 0, .26), 1.05, (-8, 0, 300)), (26, P0, 1.0, (0, 0, 360)), (28, P0, 1.0, (0, 0, 360)))
    dr = unit(P1 - P0)
    yaw = math.degrees(math.atan2(-dr[0], dr[1])) + 180       # the comet lies along +Z; tip it over backwards
    for f in range(SHOT, HIT + 1):
        d = unit(shot(f + .5) - shot(f - .5))
        el = math.degrees(math.asin(d[2]))
        T.t['fx_puck'][f] = dict(loc=tuple(shot(f) - PARK), scale=1.0 + .15 * (f > SHOT), rot=(-14, 0, 360 + 70 * (f - SHOT)))
        T('fx_tail', (f, shot(f), (1, min(1, .30 + .28 * (f - SHOT)), 1), (-90 - el, 0, yaw)))
    for k in (1, 2):
        T.t['fx_puck'][HIT + k] = dict(loc=tuple((P1 if k == 1 else PARK) - PARK), scale=HIDDEN)
    T('fx_tail', (HIT, P1, (1, 1, 1), (-90, 0, yaw)), (HIT + 2, P1, (.8, .55, .8), (-90, 0, yaw)), (HIT + 5, P1, (.4, .10, .4), (-90, 0, yaw)))
    for i, f in enumerate((30, 31, 33, 34)):                    # splinters and frost rings left hanging along the path
        p, d = shot(f), -4 * i
        T(f'fx_sh{i + 1}', (f, p, .5, (90, 0, yaw)), (f + 2, p - dr * .35, 1.15, (90, 0, yaw + 60)), (f + 8, p - dr * .55 + V(0, 0, -.12), 1.0, (90, 0, yaw + 120)), (f + 15, p - dr * .65 + V(0, 0, -.50), .02, (90, 0, yaw + 180)))
    for i, (f, k) in enumerate(((30, .85), (32, 1.15), (34, 1.45))):
        p = shot(f)
        T(f'fx_rg{i + 1}', (f, p, .2, (90, 0, yaw)), (f + 2, p, k, (90, 0, yaw)), (f + 6, p, k * 1.4, (90, 0, yaw)), (f + 11, p, (.05, 1, .05), (90, 0, yaw)))
    # The stick meets the ice.
    T('fx_flash', (28, P0, .3), (29, P0, 1.15), (31, P0, .8, (0, 0, 30)), (34, P0, .02, (0, 0, 60)))
    T('fx_sprA', (29, G, .25, (0, 0, 8)), (31, G + V(0, -.2, 0), 1.10, (0, 0, 8)), (35, G + V(0, -.42, 0), 1.45, (0, 0, 8)), (40, G + V(0, -.55, 0), (1.6, .5, 1.6), (0, 0, 8)), (44, G + V(0, -.6, 0), (1.6, .01, 1.6), (0, 0, 8)))
    T('fx_sprB', (29, G, .3), (31, G, 1.2), (34, G, (1.5, 1.2, 1.5)), (38, G, (1.7, .05, 1.7)))
    T('fx_wave', (29, G, .3), (33, G, 1.6), (39, G, 2.4), (44, G, (2.7, .02, 2.7)), (45, G, .02))
    # The shatter: star, crown of crystals, snowflake, two rings, seven splinters, frost.
    up_ = (90, 0, yaw)
    T('fx_bst', (HIT, P1, .5), (HIT + 2, P1, 1.35, (0, 0, 15)), (HIT + 6, P1, 1.05, (0, 0, 30)), (HIT + 11, P1, .02, (0, 0, 45)))
    T('fx_ice', (HIT, P1, .25), (HIT + 2, P1, 1.12, (0, 10, 10)), (HIT + 5, P1, 1.0, (0, 10, 14)), (HIT + 12, P1, .92, (0, 10, 22)), (HIT + 18, P1, .02, (0, 10, 40)))
    T('fx_brg', (HIT, P1, .3, up_), (HIT + 4, P1, 1.7, up_), (HIT + 9, P1, 2.4, up_), (HIT + 14, P1, .02, up_))
    T('fx_brh', (HIT + 1, P1, .3), (HIT + 6, P1, 1.8), (HIT + 12, P1, 2.5), (HIT + 17, P1, .02))
    fl = P1 * (1, 1, 0) + V(0, 0, .02)
    T('fx_flk', (HIT + 1, fl, .2, (0, 0, -30)), (HIT + 6, fl, 1.15), (HIT + 9, fl, 1.08), (HIT + 17, fl, 1.12, (0, 0, 8)), (HIT + 23, fl, .02, (0, 0, 30)))
    for i, d in enumerate(fib(6, .9)):
        d = d * (1, 1, .8) + V(0, 0, .25)
        q = lambda t: P1 + d * 1.9 * (1 - (1 - t) ** 2) + V(0, 0, -1.5) * t * t
        for j in range(0, 19, 3):
            t = j / 18
            T(f'fx_bs{i + 1}', (HIT + 1 + j, q(t), 1.15 * (1 - smoothstep(t, .55, 1) * .97) + .002, (200 * t + 50 * i, 60 * i, 260 * t)))
    T('fx_mist', (HIT + 1, P1, .3), (HIT + 6, P1 - V(0, 0, .2), 1.5, (0, 0, 20)), (HIT + 13, P1 - V(0, 0, .45), 1.9, (0, 0, 35)), (HIT + 21, P1 - V(0, 0, .6), .02, (0, 0, 50)))
    return T.out(AL)


make('attack', AL, ATTACK, fx=attack_fx, fine=range(20, 50), hit=HIT, turns=1)

# ================================================================ defence: the butterfly save

DL, SLAM, CATCH = 68, 11, 28
KNEEL = K(fl=(.86, .22, -.03, 40, 0, 0), fr=(-.86, .22, -.03, -40, 0, 0), kl=(-.55, -1, -.9), kr=(.55, -1, -.9), pad=(1,), ff=(1,))
DEFEND = {
    4: K(hips=(0, .16, -.05, 4, 0, 0), waist=(2, 0, 0), chest=(-4, 0, 0), head=(-4, 0, 0), jaw=(12,), heel=(-.26, -.82, .30), sd=(.38, -.34, -.86), gl=(.96, -.42, 1.12), fd=(.8, -.3, .4), close=(20,),
         fl=STANCE['fl'], fr=STANCE['fr'], kl=STANCE['kl'], kr=STANCE['kr'], pad=(.5,), ff=(0,)),
    11: K(hips=(0, .06, -.56, 14, 0, 0), waist=(8, 0, 0), chest=(6, 0, 0), head=(-2, 0, 4), jaw=(20,), heel=(-.26, -.86, .05), sd=(.52, -.20, -.83), st=(1, -.05, 0), gl=(1.00, -.66, 1.62), fd=(.35, -.12, 1), pn=(-.10, -1, .1), close=(-8,), **KNEEL),
    15: K(hips=(0, .08, -.52, 8, 0, 0), waist=(4, 0, 0), chest=(2, 0, 0), head=(-6, 0, 6), jaw=(10,), gl=(1.02, -.70, 1.72), close=(-10,)),
    25: K(hips=(.03, .07, -.52, 9, 0, 2), waist=(4, 0, 2), chest=(2, 2, 3), head=(-6, 0, 10), jaw=(8,), heel=(-.26, -.86, .05), gl=(.98, -.80, 1.72), fd=(.30, -.1, 1), close=(-12,)),
    28: K(hips=(.05, .15, -.53, 4, 0, 8), waist=(-3, 2, 5), chest=(-9, 3, 8), head=(-4, 4, 20), jaw=(24,), heel=(-.27, -.80, .10), gl=(1.00, -.36, 1.80), fd=(.40, .10, 1), close=(62,)),
    31: K(hips=(.04, .19, -.52, 0, 0, 10), waist=(-4, 2, 6), chest=(-10, 3, 9), head=(-2, 4, 24), jaw=(22,), gl=(1.00, -.26, 1.76), close=(66,)),
    36: K(hips=(0, .10, -.51, 6, 0, 2), waist=(2, 0, 3), chest=(-3, 0, 5), head=(-4, 0, 22), jaw=(6,), heel=(-.26, -.86, .05), sd=(.52, -.20, -.83), gl=(.92, -.52, 1.78), fd=(.30, 0, 1), pn=(-.10, -1, .1), close=(56,)),
    42: K(hips=(0, .10, -.46, 0, 0, -6), waist=(-4, 0, -4), chest=(-8, -4, -6), head=(-10, -8, 26), jaw=(30,), heel=(-.34, -.70, .15), sd=(.44, -.22, -.87), gl=(.78, -.52, 2.26), fd=(.05, -.05, 1), pn=(-.25, -1, 0), close=(-6,)),
    49: K(hips=(0, .10, -.46, 0, 0, -6), waist=(-4, 0, -4), chest=(-8, -4, -6), head=(-10, -8, 22), jaw=(26,), heel=(-.34, -.70, .15), sd=(.44, -.22, -.87), gl=(.78, -.52, 2.26), fd=(.05, -.05, 1), pn=(-.25, -1, 0), close=(-6,), **KNEEL),
    57: K(hips=(.03, .10, -.34, 14, 0, 0), waist=(8, 0, 0), chest=(6, 0, 0), head=(-4, 0, 4), jaw=(8,), heel=(-.24, -.92, .08), sd=(.46, -.26, -.86), gl=(1.02, -.56, 1.40), fd=(.6, -.1, .8), close=(10,),
          fl=(.66, 0, .06, 26, 0, 0), fr=(-.70, .10, -.01, -28, 0, 0), kl=(.1, -1, -.2), kr=(0, -1, -.3), pad=(.7,), ff=(.35,)),
    62: K(hips=(0, .13, -.20, 11, 0, 0), fl=(.57, -.03, .02, 20, 0, 0), fr=(-.58, .03, .03, -20, 0, 0), ff=(0,), kl=STANCE['kl'], kr=STANCE['kr'], pad=(.5,), jaw=(4,), close=(0,))}


def defend_fx(bodies):
    T = Track()
    for q, sg in (('L', 1), ('R', -1)):
        p = V(sg * .62, -.18, .02)
        T('fx_sl' + q, (10, p, .3), (13, p, 1.10), (17, p, 1.35), (22, p, (1.5, .02, 1.5)))
    c = V(0, -.55, .012)
    T('fx_crk', (11, c, .15, (0, 0, -25)), (16, c, 1.06), (19, c, 1.0), (28, c, 1.0), (30, c, 1.08), (34, c, 1.0), (46, c, 1.0), (54, c, .02, (0, 0, 20)))
    g = V(0, GY, 0)
    rise = ((11, (1.02, .02, 1), 0), (14, (1.0, 1.12, 1), 0), (16, (1, .96, 1), 0), (18, (1, 1, 1), 0), (27, (1, 1, 1), 0), (28, (1.02, .97, 1.1), 5), (30, (1, 1.02, 1), -3), (32, (1, 1, 1), 1.5), (35, (1, 1, 1), 0), (47, (1, 1, 1), 0), (50, (1.02, 1.06, 1), 0), (55, (1, .02, 1), 0))
    for f, k, t in rise:
        T.t.setdefault('fx_goal', {})[f] = dict(loc=tuple(g - PARK), scale=k, rot=(-t, 0, 0))
        T.t.setdefault('fx_net', {})[f] = dict(loc=tuple(g - PARK), scale=(k[0], k[1], k[2] * (.55 if f == 28 else 1.35 if f == 30 else 1)), rot=(-t, 0, 0))
    for n in ('fx_goal', 'fx_net'):
        for f, p in ((10, g), (9, PARK), (56, g), (57, PARK)):
            T.t[n][f] = dict(loc=tuple(p - PARK), scale=HIDDEN)
    for i, (x, y, h) in enumerate(WALL):
        a, p = 12 + (i + 1) // 2, V(x, y, -.05)
        T(f'fx_w{i + 1}', (a, p, .2), (a + 3, p, 2.24), (a + 5, p, 1.94), (a + 7, p, 2.0), (27, p, 2.0), (28, p + V(0, .07, 0), 2.04, (-5, 0, 0)), (31, p, 2.0, (2, 0, 0)), (34, p, 2.0),
          (47 + (i + 1) // 2, p, 2.0), (50 + (i + 1) // 2, p, 2.06), (56 + (i + 1) // 2, p, .3))
    # A shard flies in over the wall, into the glove.
    hold = lambda f: bodies[f].at('hand.L', PALM + V(0, -.05, 0))
    E = hold(CATCH)
    S = E + V(.25, -3.6, .35)
    d = unit(E - S)
    yaw, el = math.degrees(math.atan2(-d[0], d[1])) + 180, math.degrees(math.asin(d[2]))
    for f in range(23, 29):
        T('fx_inc', (f, S + (E - S) * (f - 23) / 5, (1, min(1, .4 + .2 * (f - 23)), 1), (-90 - el, 0, yaw)))
    H = E + V(0, -.14, 0)
    T('fx_hit', (27, H, .3), (29, H, 1.25), (32, H, .85, (0, 40, 0)), (36, H, .02, (0, 70, 0)))
    T('fx_hrg', (28, H, .3, (80, 0, yaw)), (31, H, 1.4, (80, 0, yaw)), (35, H, 2.0, (80, 0, yaw)), (39, H, .02, (80, 0, yaw)))
    for i, d in enumerate(fib(6, .3)):
        d = d * (1, .6, .9) + V(0, -.5, .2)
        for j in range(0, 16, 3):
            t = j / 15
            T(f'fx_bs{i + 1}', (28 + j, H + d * 1.15 * (1 - (1 - t) ** 2) + V(0, 0, -1.0) * t * t, .85 * (1 - smoothstep(t, .5, 1) * .97) + .002, (220 * t + 50 * i, 60 * i, 200 * t)))
    T('fx_cpk', (28, None, .4, (78, 0, 0)), (30, None, .75, (78, 0, 0)), (38, None, .75, (78, 20, 0)), (42, None, 1.25, (78, 80, 0)), (45, None, 1.12, (78, 110, 0)), (50, None, 1.15, (78, 150, 0)), (55, None, .3, (78, 200, 0)))
    for k in T.t['fx_cpk'].values():
        k['loc'] = (0, -.215, 0) if k['scale'] != HIDDEN else (0, 0, 0)
    T('fx_shine', (41, None, .1), (44, None, 1.25, (0, 20, 0)), (47, None, .95, (0, 35, 0)), (52, None, .02, (0, 60, 0)))
    breath(T, bodies, 'fx_br1', 13, 15, 1.1)
    breath(T, bodies, 'fx_br2', 41, 18, 1.35, .9)
    return T.out(DL)


make('defend', DL, DEFEND, fx=defend_fx, fine=range(8, 52), hit=CATCH, guard=(13, 47), turns=1)

# ================================================================ summon: he rises from the butterfly, brings the stick down on the ice and roars

SL, SLAP = 57, 27
_st = {k: STANCE[k] for k in ('fl', 'fr', 'kl', 'kr', 'pad', 'ff')}
SUMMON = {
    0: K(hips=(0, .06, -.56, 18, 0, 0), waist=(10, 0, 0), chest=(12, 0, 0), head=(26, 0, 0), heel=(-.26, -.86, .05), sd=(.52, -.20, -.83), st=(1, -.05, 0), gl=(.74, -.74, 1.04), fd=(.1, -.6, .8), pn=(-.6, -.8, 0), close=(40,), **KNEEL),
    9: K(hips=(0, .06, -.56, 16, 0, 0), waist=(9, 0, 0), chest=(10, 0, 0), head=(16, 0, 0), jaw=(6,), heel=(-.26, -.86, .05), sd=(.52, -.20, -.83), st=(1, -.05, 0), gl=(.74, -.74, 1.06), fd=(.1, -.6, .8), pn=(-.6, -.8, 0), close=(40,), **KNEEL),
    19: K(hips=(0, .14, -.20, 2, 0, -8), waist=(0, 0, -4), chest=(-8, 0, -8), head=(-6, 0, 4), jaw=(14,), heel=(-.44, -1.18, 1.36), sd=(.14, -.92, .10), st=(.9, 0, .4), gl=(.96, -.44, 1.52), fd=(.4, -.2, .9), pn=(-.2, -1, 0), close=(10,), **_st),
    22: K(hips=(0, .14, -.19, 1, 0, -9), chest=(-9, 0, -9), heel=(-.44, -1.18, 1.46), sd=(.14, -.92, .18), st=(.9, 0, .4)),
    SLAP: K(hips=(0, .02, -.33, 16, 0, 2), waist=(10, 0, 2), chest=(8, 0, 2), head=(-4, 0, 0), jaw=(10,), heel=(-.24, -.96, .05), sd=(.42, -.34, -.86), st=(1, -.06, 0), gl=(1.02, -.50, 1.30)),
    30: K(hips=(0, .03, -.32, 15, 0, 2), heel=(-.24, -.96, .05), sd=(.42, -.34, -.86), st=(1, -.06, 0)),
    36: K(hips=(0, .16, -.18, 2, 0, 0), waist=(-2, 0, 0), chest=(-10, 0, 0), head=(-18, 0, 0), jaw=(32,), heel=(-.36, -.72, .40), sd=(.28, -.20, -.94), gl=(1.06, -.40, 1.62), fd=(.45, -.1, .9), close=(-8,)),
    45: K(hips=(0, .16, -.18, 2, 0, 0), waist=(-2, 0, 0), chest=(-10, 0, 0), head=(-17, 0, 0), jaw=(28,), heel=(-.36, -.72, .38), sd=(.28, -.20, -.94), gl=(1.06, -.40, 1.60), fd=(.45, -.1, .9), close=(-8,)),
    52: K(jaw=(8,), close=(0,)),
}
_first = breathe(0, {k: np.asarray(v, float) for k, v in STANCE.items()})


def arrive(f, c):
    w = float(smoothstep(f, SL - 12, SL))              # the last pose is the first of idle
    return {k: v + (_first[k] - np.asarray(STANCE[k], float)) * w for k, v in c.items()}


def summon_fx(bodies):
    T = Track()
    G = V(-.10, -1.06, .015)
    T('fx_frost', (SLAP, G, .15, (0, 0, -40)), (SLAP + 5, G, 1.25), (SLAP + 8, G, 1.15), (SLAP + 17, G, 1.2, (0, 0, 8)), (SLAP + 25, G, .02, (0, 0, 24)))
    T('fx_cryA', (SLAP + 1, G, .1), (SLAP + 5, G, 1.12), (SLAP + 8, G, 1.0), (SLAP + 16, G, 1.0), (SLAP + 23, G, .24, (0, 0, 40)))
    T('fx_sprB', (SLAP, G, .3), (SLAP + 2, G, 1.15), (SLAP + 5, G, (1.45, 1.1, 1.45)), (SLAP + 9, G, (1.7, .05, 1.7)))
    T('fx_wave', (SLAP, G, .3), (SLAP + 4, G, 1.6), (SLAP + 10, G, 2.4), (SLAP + 15, G, (2.7, .02, 2.7)), (SLAP + 16, G, .02))
    breath(T, bodies, 'fx_br1', 5, 15)
    breath(T, bodies, 'fx_br2', 35, 18, 1.6, 1.2)
    o = T.out(SL)
    o[SL] = {b: dict(rot=(0, 0, 0), loc=(0, 0, 0)) for b in ST.q if b != 'root'}
    return o


make('summon', SL, SUMMON, arrive, fx=summon_fx, fine=range(0, SL + 1), turns=1)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=31, yaw=-26, pitch=3, zoom=1.3, shift=(-.14, 0)), ao=.36, ao_dist=.28, ao_tint='#8b8fa6')
