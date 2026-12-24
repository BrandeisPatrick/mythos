"""Slapshot Yeti, Goalkeeper of the Glacier: a shaggy ice hockey goalkeeper.

Fur is built from hundreds of tapered locks that carry their own weights: the root follows the body, the tip follows a
fur bone. Limbs are not posed joint by joint: each clip says where the hips, skates, stick and catching glove are, and
`solve` finds the rest. Fur, belt, medal and laces then trail behind on springs.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.geometry import delaunay_2d_cdt
from forge import *

ICE, GLOW = '#4fd8ff', 'glow:#4fd8ff'
NAVY, NAVY2, NAVY3 = '#1b2f6e', '#2c4aa0', '#0f1a42'
ORANGE, ORANGE2, ORANGE3 = '#f2731c', '#ffa03c', '#b8430c'
WHITE, WHITE2, CREAM = '#dfe8ee', '#a9bccb', '#e6d6b4'
SKIN, SKIN2, SKIN3 = '#3d86bd', '#74b8df', '#1d4b7e'
FUR = [('#2f6496', '#8fc0dd', '#dceef6'), ('#2a598c', '#a5cbe2', '#eaf5fa'), ('#34609a', '#8db2dc', '#cfe2f4'),
       ('#264f80', '#74aed2', '#bfe0ef'), ('#3a6f9f', '#b4d6e8', '#f3fafc')]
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
m.bone('jaw', (0, -.30, 2.22), (0, -.62, 2.13), 'head')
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


def patch(o, S, t=.008, dens=.07, deep=.008, bev=.005, col=WHITE, mat='cloth', holes=(), sharp=40):
    """A flat shape laid on a curved surface. o: outline [(u, v)...]; S(uv, h) -> points, h above the surface."""
    o = ccw(o)
    q = []
    for a, b in zip(o, np.roll(o, -1, 0)):
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / dens)))
        q += [a + (b - a) * j / k for j in range(k)]
    o = np.array(q)
    k = len(o)
    e = np.roll(o, -1, 0) - np.roll(o, 1, 0)
    n = np.stack([-e[:, 1], e[:, 0]], 1) / (np.linalg.norm(e, axis=1)[:, None] + 1e-9)
    i_ = o + n * bev
    lo, hi = o.min(0), o.max(0)
    g = np.stack(np.meshgrid(np.arange(lo[0] + dens / 2, hi[0], dens), np.arange(lo[1] + dens / 2, hi[1], dens)), -1).reshape(-1, 2)
    if len(g):
        g = g[inside(g, i_)]
        if len(g):
            g = g[np.linalg.norm(g[:, None] - i_[None], axis=2).min(1) > dens * .4]
    P = np.vstack([i_, g]) if len(g) else i_
    vo, _, fo, ids, _, _ = delaunay_2d_cdt([Vector(x) for x in P], [(j, (j + 1) % k) for j in range(k)], [], 1, 1e-6, True)
    v2 = np.array([tuple(x) for x in vo])
    where = {j: q for q, i in enumerate(ids) for j in i}
    nv = len(v2)
    v = np.vstack([S(v2, t), S(o, t * .35), S(o, -deep)])
    f = [tuple(x) for x in fo]
    r = [where[j] for j in range(k)]
    for j in range(k):
        j2 = (j + 1) % k
        f.append((r[j], nv + j, nv + j2, r[j2]))
        f.append((nv + j, nv + k + j, nv + k + j2, nv + j2))
    gg = Geo(v, f, mat=mat, sharp=sharp)
    up = S(v2, t + .02) - S(v2, t)
    s = sum(np.dot(np.cross(v[x[1]] - v[x[0]], v[x[2]] - v[x[0]]), up[x[0]]) for x in f[:len(fo)])
    x = f[len(fo)]
    c = v2.mean(0)
    s2 = np.dot(np.cross(v[x[1]] - v[x[0]], v[x[2]] - v[x[0]]), S(o[:1], t)[0] - S(i_[:1], t)[0])
    f1, f2 = f[:len(fo)], f[len(fo):]
    gg.f = ([x[::-1] for x in f1] if s < 0 else f1) + ([x[::-1] for x in f2] if s2 < 0 else f2)
    uv = np.vstack([v2, o, o])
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


def dashes(pts, nrm, L=.026, W=.009, H=.007, gap=.022, col=CREAM):
    """Stitches along a line of points; nrm: surface normal at each point (or one for all)."""
    pts = np.asarray(pts, float)
    nrm = np.broadcast_to(np.asarray(nrm, float), pts.shape)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    n = max(1, int(d[-1] / (L + gap)))
    out = []
    at = lambda s, a: np.array([np.interp(s, d, a[:, k]) for k in range(3)])
    for i in range(n):
        s = (i + .5) * d[-1] / n
        a, b, nn = at(s - L / 2, pts), at(s + L / 2, pts), unit(at(s, nrm))
        t = unit(b - a)
        w = np.cross(t, nn) * W / 2
        v = [a - t * .003, a + w + nn * H * .6, a - w + nn * H * .6, b + t * .003, b + w + nn * H * .6, b - w + nn * H * .6,
             (a + b) / 2 + nn * H * 1.5]
        out.append(Geo(v, [(0, 2, 6), (0, 6, 1), (3, 6, 5), (3, 4, 6), (1, 6, 4), (2, 5, 6)], sharp=180))
    return join(out).paint(col).use('cloth').surface('smooth')


def lace(path, r=.011, col=CREAM, sides=5, res=3):
    return tube(path, r, sides=sides, res=res).paint(col).use('cloth').surface('smooth')


class Fur:
    """Collects locks and turns them into one part with its own weights."""

    def __init__(s, seed=0):
        s.g, s.w, s.rs = [], [], np.random.RandomState(seed)

    def lock(s, base, d, n, L, W, body, fur=None, tone=None, curl=None, sway=None, T=.42, give=.9, slim=1.0, pal=None):
        """base point, direction it grows, outward normal, length, width. body: {bone: weight} at the root."""
        rs = s.rs
        curl = rs.uniform(-.05, .28) if curl is None else curl
        sway = rs.uniform(-.14, .14) if sway is None else sway
        t = np.array([0, .16, .42, .72, 1.0])
        w = np.array([.62, 1.0, .92 * slim, .52 * slim, 0]) * W / 2
        th = np.array([.7, 1.0, .85, .5, 0]) * W * T
        sec = np.array([(-1, .1), (-.42, -.95), (.22, -.62), (1, .1), (.1, .75)])
        if rs.rand() < .5:
            sec = sec * (-1, 1)
            sec = sec[::-1]
        v, tt = [], []
        for ti, wi, hi in zip(t, w, th):
            c = V(sway * L * math.sin(ti * 2.6), -curl * L * ti ** 2, ti * L)
            if wi == 0:
                v.append(c)
                tt.append(ti)
            else:
                v += [c + V(x * wi, y * hi, 0) for x, y in sec]
                tt += [ti] * 5
        k, f = 5, []
        for i in range(3):
            f += [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for j in range(k)]
        f += [(3 * k + j, 3 * k + (j + 1) % k, 4 * k) for j in range(k)]
        g = Geo(v, f, sharp=180)
        if np.dot(np.cross(g.v[f[0][1]] - g.v[f[0][0]], g.v[f[0][2]] - g.v[f[0][0]]), g.v[0] * (1, 1, 0) + g.v[1] * (1, 1, 0)) < 0:
            g.f = [q[::-1] for q in g.f]
        tt = np.array(tt)
        c0, c1, c2 = (pal or FUR)[rs.randint(len(pal or FUR)) if tone is None else tone]
        b = rs.uniform(.86, 1.08)
        g.col[:, :3] = np.where((tt < .42)[:, None], mix(c0, c1, smoothstep(tt, .0, .42)), mix(c1, c2, smoothstep(tt, .42, .85))) * b
        # Each strand is stretched along its own length in the baked pattern, so the relief reads as hair.
        o = rs.uniform(-5, 5, 3)
        g.p0 = g.v * (1.5, 1.5, .10) + o
        g.aim(base, d, n)
        s.g.append(g)
        s.w.append((body, fur, np.clip(tt * 1.25, 0, 1) * give if fur else tt * 0))
        return g

    def geo(s, mat='skin', surf=('growth', 1.0, 1.0)):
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

JZ = np.array([.96, 1.06, 1.16, 1.25, 1.40, 1.58, 1.76, 1.90, 2.00, 2.07, 2.13])
JA = np.array([.56, .53, .49, .465, .52, .58, .62, .60, .52, .40, .29])     # half width
JF = np.array([.47, .44, .40, .385, .45, .47, .45, .40, .33, .27, .23])     # depth in front
JB = np.array([.44, .41, .37, .35, .38, .43, .49, .50, .46, .40, .30])      # depth behind


def J(uv, h=0.0):
    """Jersey: u metres round from the middle of the chest to his left, v height -> points."""
    uv = np.asarray(uv, float)
    ph, z = uv[:, 0] / .55, uv[:, 1]
    a, f, b = (np.interp(z, JZ, spline_fit(q)) for q in (JA, JF, JB))
    s, c = np.sin(ph), np.cos(ph)
    e = 2 / 2.5
    x = np.sign(s) * np.abs(s) ** e
    y = -np.sign(c) * np.abs(c) ** e
    d = np.where(y < 0, f, b)
    # Pulled folds: from the belt upwards and from the armpits to the chest.
    fold = (np.sin(ph * 9 + z * 5) * .5 + np.sin(ph * 15 - z * 11 + 1) * .3) * .012 * smoothstep(z, 1.62, 1.30) * smoothstep(z, 1.12, 1.24)
    fold += np.sin(ph * 11 + .6) * .03 * smoothstep(z, 1.20, 1.0)
    fold += np.sin((z * 26 + np.abs(ph) * 4)) * .006 * smoothstep(np.abs(np.abs(ph) - 1.0), .55, .1) * smoothstep(z, 1.4, 1.7)
    r = 1 + (fold + h) / .5
    return np.stack([x * a * r, .03 + y * d * r, z], 1)


spline_fit = lambda q: q
_z = np.linspace(JZ[0], JZ[-1], 60)


def _smooth_profiles():
    """Resample the profile finely through a spline, so that the jersey is round between the listed heights."""
    global JZ, JA, JF, JB
    s = spline(np.stack([JZ, JA, JF, JB], 1), 6)
    JZ, JA, JF, JB = s.T


_smooth_profiles()

rs = np.random.RandomState(3)
NU = 60
us = np.linspace(-math.pi, math.pi, NU, endpoint=False) * .55
rows = [0, .05, 1.10, 1.17, 1.25, 1.31, 1.34, 1.40, 1.47, 1.55, 1.63, 1.71, 1.79, 1.86, 1.92, 1.97, 2.02, 2.07, 2.11]
hem = .98 + .05 * np.sin(np.arange(NU) * 1.7) + np.where(np.arange(NU) % 3 == 0, -.06, .02) + rs.uniform(-.02, .02, NU)
hem[[8, 9, 41]] += .12  # torn away
P, UV = np.zeros((len(rows), NU, 3)), np.zeros((len(rows), NU, 2))
for i, z in enumerate(rows):
    zz = hem if i == 0 else hem * .4 + 1.06 * .6 if i == 1 else np.full(NU, z)
    UV[i] = np.stack([us, zz], 1)
    P[i] = J(UV[i])
band = np.zeros((len(rows) - 1, NU), int)
for i in range(len(rows) - 1):
    z = (UV[i, :, 1] + UV[i + 1, :, 1]) / 2
    band[i] = 1 if i == 2 else 2 if i == 3 else 1 if i == 5 else 2 if i == 6 else 1 if i == 7 else 0
    if rows[i] >= 1.92:
        band[i] = 1
jersey = grid(P, UV, band, (NAVY2, ORANGE, WHITE), closed=True).surface('weave', 1.4)
TB = ['hips', 'waist', 'chest', 'clav.L', 'clav.R', 'leg1.L', 'leg1.R']
m.add(jersey, bones=TB, power=4)


# ---------------------------------------------------------------- sleeves and arms


def tubegrid(cx, r, ang=32, fold=0.0, seed=0, torn=0.0):
    """Points of a sleeve in the arm's own axes: cx positions along x, r (up, side) radii at each."""
    rs = np.random.RandomState(seed)
    a = np.linspace(0, 2 * np.pi, ang, endpoint=False)
    P, UV = np.zeros((len(cx), ang, 3)), np.zeros((len(cx), ang, 2))
    edge = rs.uniform(-1, 1, ang) * torn + np.where(np.arange(ang) % 4 == 1, torn * 1.3, 0)
    for i, (x, (ru, rv)) in enumerate(zip(cx, r)):
        k = 1 + fold * (np.sin(a * 5 + x * 9) * .6 + np.sin(a * 3 - x * 21) * .5)
        xx = x + (edge if i == len(cx) - 1 else 0)
        P[i] = np.stack([np.full(ang, 1.0) * xx, -np.sin(a) * rv * k, np.cos(a) * ru * k], 1)
        UV[i] = np.stack([a * .24, np.full(ang, x)], 1)
    return P, UV


cx = [-.20, -.08, .0, .08, .13, .19, .22, .28, .31, .37, .42]
rr = [(.20, .22), (.245, .26), (.265, .275), (.262, .27), (.25, .26), (.238, .25), (.235, .245), (.23, .24), (.232, .242), (.24, .25), (.262, .272)]
P, UV = tubegrid(cx, rr, 32, .03, 5, .03)
band = np.repeat(np.array([1, 1, 1, 0, 2, 0, 3, 0, 2, 0])[:, None], 32, 1)
sl = grid(P, UV, band, (NAVY2, ORANGE, WHITE, ORANGE), closed=True).surface('weave', 1.4)
sl.f = [q[::-1] for q in sl.f]
m.add(arm(sl), bones=['chest', 'clav.L', 'arm1.L'], power=3, mirror=True)
# Seam piping round the armhole, elbow pad, and the bare arm under the fur.
for x, r0, c in ((.105, .262, WHITE),):
    g = ring(r0, .012, 32, 6).rot(0, 90, 0).move(x, 0, 0).paint(c).use('cloth')
    m.add(arm(g), 'arm1.L', mirror=True)
up = tube([(-.05, 0, 0), (.25, 0, -.01), (.50, 0, 0)], [(.17, .17), (.17, .18), (.15, .15)], sides=14, res=3).paint(SKIN3)
lo = tube([(.46, 0, 0), (.62, 0, -.01), (.80, 0, 0), (.99, 0, 0)], [(.15, .15), (.17, .18), (.14, .145), (.10, .10)], sides=14, res=3).paint(SKIN3)
m.add(arm(up), 'arm1.L', mirror=True)
m.add(arm(lo), 'arm2.L', mirror=True)

# ---------------------------------------------------------------- legs, trousers

for a, b, r in ((('leg1.L'), (.30, .02, 1.0), .17),):
    pass
th = tube([(.24, .04, 1.14), (.31, .0, .86), (.34, -.02, .62)], [.20, .19, .15], sides=14, res=4).paint(SKIN3)
sh = tube([(.34, -.02, .70), (.35, .03, .46), (.36, .03, .22)], [.145, .15, .11], sides=14, res=4).paint(SKIN3)
m.add(th, 'leg1.L', mirror=True)
m.add(sh, 'leg2.L', mirror=True)
seat = fuse([ball((.40, .34, .24), 20, 10).move(0, .03, 1.10), tube([(.2, .03, 1.1), (.30, .0, .86)], [.25, .26], sides=16),
             tube([(-.2, .03, 1.1), (-.30, .0, .86)], [.25, .26], sides=16)], voxel=.045, smooth=4, tris=1200).paint(NAVY3).use('cloth')
m.add(seat, bones=['hips', 'leg1.L', 'leg1.R'], power=4)


def pants(ph, z, h=0.0):
    """Left trouser leg: ph angle from the front towards the outside, z height."""
    c = np.stack([np.interp(z, [.62, 1.14], [.335, .22]), np.interp(z, [.62, 1.14], [-.01, .03])], -1)
    r = np.interp(z, [.66, .74, .90, 1.05, 1.14], [.262, .275, .285, .29, .27]) + h
    puff = .016 * np.abs(np.sin(ph * 4)) ** .5
    r = r + puff
    return np.stack([c[..., 0] + np.sin(ph) * r, c[..., 1] - np.cos(ph) * r * 1.04, z], -1)


na = 40
a = np.linspace(-np.pi, np.pi, na, endpoint=False)
zs = [1.14, 1.04, .94, .86, .80, .755, .72, .69]
P = np.stack([pants(a, np.full(na, z), .012 if k == 6 else 0) for k, z in enumerate(zs)])
UV = np.stack([np.stack([a * .28, np.full(na, z)], 1) for z in zs])
cell = np.zeros((len(zs) - 1, na), int)
am = (a + np.pi / na)
cell[:, np.abs(am - 1.35) < .30] = 1
cell[:, np.abs(am - 1.35) < .12] = 2
cell[5:, :] = 1
pt = grid(P, UV, cell, (NAVY, ORANGE, WHITE), closed=True).surface('weave', 1.2)
m.add(pt, bones=['hips', 'leg1.L'], power=3, mirror=True)

# ================================================================ motion: where things are -> bones

quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
Mq = lambda a: Matrix([list(r) for r in a]).to_quaternion()
HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}
GRIP = V(1.13, .075, 0)      # where the shaft crosses the hand, in the arm's own axes
mir = lambda v: V(-v[0], v[1], v[2])
G0 = mir(ap(*GRIP))
SD0, ST0 = V(sa, 0, -ca), V(math.cos(math.radians(15)), 0, math.sin(math.radians(15)))   # shaft down, blade toe
HEEL = .95                   # from the grip to the heel of the blade
PALM = ap(1.20, -.02, 0)     # middle of the catching glove's pocket


class Body:
    """Forward kinematics on rotations about the monster's axes, as the kit defines them."""

    def __init__(s):
        s.q, s.l, s.R, s.T = {}, {}, {}, {}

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
        s.over = max(getattr(s, 'over', 0), np.linalg.norm(d) - (a + b) * .998)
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
    hips=(0, .12, -.13, 9, 0, 0), waist=(6, 0, 0), chest=(4, 0, 0), head=(3, 0, 0), jaw=(4,),
    heel=(-.20, -.86, .05), sd=(.42, -.30, -.90), st=(1, -.06, 0), hn=(-.30, -1, .12), flex=(0,), pr=(-1, .5, -.1),
    gl=(1.00, -.50, 1.34), pn=(-.12, -1, .05), fd=(.62, -.1, .8), pl=(.7, .4, -1), hold=(0,), close=(0,),
    fl=(.50, -.02, 0, 16, 0, 0), fr=(-.50, .02, 0, -16, 0, 0), kl=(.30, -1, 0), kr=(-.30, -1, 0), pad=(.5,),
    skl=(0, 0, 0), skr=(0, 0, 0))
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
    B.set('jaw', quat((-c['jaw'][0], 0, 0)))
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
        B.aim('foot' + q, F)
    # Stick, then the hand that holds it.
    s, t, n = unit(c['sd']), c['st'], c['hn']
    G = np.asarray(c['heel'], float) - s * HEEL
    RS = Mq(frame3(s, t) @ frame3(SD0, ST0).T)
    RH = Mq(frame3(s, n) @ frame3(SD0, (0, -1, 0)).T)
    W = G - np.array(RH @ Vector(G0 - HEAD['hand.R']))
    reach(B, '.R', W, c['pr'])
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
    B.set('clav' + q, Quaternion().slerp(D, .22))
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
                if np.dot(unit(x - h), d) < .45:          # never swings further than about 60 degrees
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
    over = max(b.over for b in bodies)
    if over > .02:
        print(f'  {name}: a limb is {over:.2f} m too short')
    simulate(bodies, L, loop, turns)
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'})
    keep = sorted(set(range(0, L + 1, 2)) | set(fine) | {L})
    out = {f: {b: dict(rot=_e(bodies[f].q[b] @ ST.q[b].inverted()), loc=tuple(bodies[f].l[b] - ST.l[b])) for b in ST.q if b != 'root'}
           for f in keep}
    for f, p in (fx(bodies) if fx else {}).items():
        out.setdefault(f, {}).update(p)
    m.clip(name, L, out, loop=loop, **ev)
    return bodies


# ================================================================ idle

IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, up_ = math.sin(w), (1 - math.cos(w * 2)) / 2
    c['hips'] = c['hips'] + V(.05 * s, 0, -.022 * up_, 0, 1.5 * s, 2 * s)
    c['chest'] = c['chest'] + V(-2.2 * up_, -1.2 * s, 0)
    c['head'] = c['head'] + V(0, -1 * s, -3 * s)
    return c


make('idle', IDLE, {}, breathe, loop=True)
for n in ('attack', 'defend'):
    make(n, 60, {30: {}}, hit=30, guard=(10, 40))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=30, yaw=35, pitch=6), ao=.5, ao_tint='#2f3f86')
