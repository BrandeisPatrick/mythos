"""Slapshot Yeti, Goalkeeper of the Glacier: a shaggy ice hockey goalkeeper.

Fur is built from hundreds of tapered locks that carry their own weights: the root follows the body, the tip follows a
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
NAVY, NAVY2, NAVY3 = '#1b2f6e', '#2c4aa0', '#0f1a42'
ORANGE, ORANGE2, ORANGE3 = '#f2731c', '#ffa03c', '#b8430c'
WHITE, WHITE2, CREAM = '#dfe8ee', '#a9bccb', '#e6d6b4'
SKIN, SKIN2, SKIN3 = '#3d86bd', '#74b8df', '#1d4b7e'
FUR = [('#3c78a8', '#a9d2e8', '#eef7fb'), ('#33689c', '#bcdcec', '#f6fbfd'), ('#4170aa', '#a9c6e6', '#e2eefa'),
       ('#2f6293', '#8fc4e0', '#d6ecf6'), ('#4a80ad', '#cbe3ef', '#fbfdfe')]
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
m.bone('medal', (0, -.42, 1.81), (0, -.43, 1.70), 'chest')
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


def patch(o, S, t=.008, dens=.07, deep=.008, bev=.005, col=WHITE, mat='cloth', hole=None, sharp=40):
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
    E = [(j, (j + 1) % k) for j in range(k)]
    P = i_
    if hole is not None:
        ho = ccw(hole)
        h_ = []
        for a, b in zip(ho, np.roll(ho, -1, 0)):
            n_ = max(1, int(np.ceil(np.linalg.norm(b - a) / dens)))
            h_ += [a + (b - a) * j / n_ for j in range(n_)]
        ho = np.array(h_)
        E += [(k + j, k + (j + 1) % len(ho)) for j in range(len(ho))]
        P = np.vstack([P, ho])
        if len(g):
            g = g[~inside(g, ho)]
            g = g[np.linalg.norm(g[:, None] - ho[None], axis=2).min(1) > dens * .4]
    P = np.vstack([P, g]) if len(g) else P
    vo, _, fo, ids, _, _ = delaunay_2d_cdt([Vector(x) for x in P], E, [], 1, 1e-6, True)
    v2 = np.array([tuple(x) for x in vo])
    if hole is not None:
        mid = np.array([v2[list(x)].mean(0) for x in fo])
        fo = [x for x, w in zip(fo, inside(mid, ho)) if not w]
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

    def lock(s, base, d, n, L, W, body, fur=None, tone=None, curl=None, sway=None, T=.46, give=.9, slim=1.0, pal=None, fork=None, wave=1.0):
        """base point, direction it grows, outward normal, length, width. body: {bone: weight} at the root.
        curl > 0 lifts the tip off the body. fork: chance of a second, thinner tip splitting off."""
        rs = s.rs
        curl = rs.uniform(-.05, .28) if curl is None else curl
        sway = rs.uniform(-.14, .14) if sway is None else sway
        if fork is None:
            fork = .30
        if rs.rand() < fork:
            q = rs.choice([-1, 1])
            side = unit(np.cross(unit(d), unit(n)))
            s.lock(np.asarray(base) + side * q * W * .18, unit(d) + side * q * rs.uniform(.16, .34), n, L * rs.uniform(.60, .82), W * .62, body, fur, tone,
                   curl + .06, -sway, T, give, slim, pal, 0)
        amp, ph = rs.uniform(.03, .065) * wave * rs.choice([-1, 1]), rs.uniform(0, 1.2)
        t = np.array([0, .15, .38, .64, .84, 1.0])
        w = np.array([.62, .92, 1.0 * slim, .72 * slim, .36 * slim, 0]) * W / 2
        th = np.array([.35, .85, .95, .66, .34, 0]) * W * T
        sec = np.array([(-1, .15), (-.55, -.80), (.35, -.90), (1, .10), (.0, .75)])
        if rs.rand() < .5:
            sec = (sec * (-1, 1))[::-1]
        v, tt = [], []
        for ti, wi, hi in zip(t, w, th):
            c = V(sway * L * ti ** 1.5 + amp * L * (math.sin(ti * 5.6 + ph) - math.sin(ph)), -curl * L * ti ** 2 + amp * .5 * L * math.sin(ti * 5 + ph + 1) * ti, ti * L)
            if wi == 0:
                v.append(c)
                tt.append(ti)
            else:
                v += [c + V(x * wi, y * hi, 0) for x, y in sec]
                tt += [ti] * 5
        k, f = 5, []
        for i in range(4):
            f += [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for j in range(k)]
        f += [(4 * k + j, 4 * k + (j + 1) % k, 5 * k) for j in range(k)]
        g = Geo(v, f, sharp=180)
        if np.dot(np.cross(g.v[f[0][1]] - g.v[f[0][0]], g.v[f[0][2]] - g.v[f[0][0]]), g.v[0] * (1, 1, 0) + g.v[1] * (1, 1, 0)) < 0:
            g.f = [q[::-1] for q in g.f]
        tt = np.array(tt)
        c0, c1, c2 = (pal or FUR)[rs.randint(len(pal or FUR)) if tone is None else tone]
        b = rs.uniform(.88, 1.06)
        g.col[:, :3] = np.where((tt < .42)[:, None], mix(c0, c1, smoothstep(tt, .0, .40)), mix(c1, c2, smoothstep(tt, .36, .75))) * b
        # Each strand is stretched along its own length in the baked pattern, so the relief reads as hair.
        o = rs.uniform(-5, 5, 3)
        g.p0 = g.v * (5, 5, .30) + o
        g.aim(np.asarray(base) - unit(n) * W * .10, d, n)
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
    band[i] = 1 if i == 2 else 2 if i == 3 else 0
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
lo = tube([(.46, 0, 0), (.62, 0, -.01), (.80, 0, 0), (.95, 0, 0)], [(.15, .15), (.17, .18), (.14, .145), (.095, .095)], sides=14, res=3).paint(SKIN3)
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

GRIP = V(1.13, .075, 0)      # where the shaft crosses the hand, in the arm's own axes
HEEL = .95                   # from the grip to the heel of the blade

# ---------------------------------------------------------------- leg pads

PC = .355                    # middle of the left shin
FZ = np.array([.13, .20, .28, .42, .58, .68, .80, .95, 1.04, 1.11])
FY = np.array([-.275, -.262, -.235, -.215, -.232, -.248, -.248, -.222, -.195, -.150])
FW = np.array([.165, .188, .190, .200, .218, .228, .228, .212, .182, .110])
_s = spline(np.stack([FZ, FY, FW], 1), 5)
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
    zs = np.array([.13, .15, .20, .28, .36, .44, .52, .60, .68, .76, .84, .92, .99, 1.05, 1.09, 1.11])
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    P, UV = np.zeros((len(zs), 28, 3)), np.zeros((len(zs), 28, 2))
    for i, z in enumerate(zs):
        w, y = np.interp(z, FZ, FW), np.interp(z, FZ, FY)
        k = .6 if i in (0, len(zs) - 1) else 1
        c, s = np.cos(a), np.sin(a)
        P[i] = np.stack([PC + np.sign(c) * np.abs(c) ** .5 * w * (.92 if k < 1 else 1), y + DEP + np.sign(s) * np.abs(s) ** .5 * DEP * k, np.full(28, z)], 1)
        UV[i] = np.stack([a * .1, np.full(28, z)], 1)
    b = grid(P, UV, None, (NAVY,), closed=True)
    n = len(b.v)
    b = Geo(np.vstack([b.v, P[0].mean(0), P[-1].mean(0)]), b.f + [((j + 1) % 28, j, n) for j in range(28)] + [(n - 28 + j, n - 28 + (j + 1) % 28, n + 1) for j in range(28)], mat='cloth', sharp=60)
    b.p0[:n] = np.stack([UV.reshape(-1, 2)[:, 0], np.zeros(n), UV.reshape(-1, 2)[:, 1]], 1)
    A(b.paint(NAVY).surface('leather', 1.2))
    # Knee and thigh rolls: fat quilted bars across the pad, each pinched where it is stitched.
    cols = [(.515, .040, WHITE), (.592, .042, NAVY2), (.672, .043, WHITE), (.752, .043, ORANGE), (.832, .041, WHITE)]
    for i, (z, r, c) in enumerate(cols):
        w = np.interp(z, FZ, FW)
        u = np.array([-1, -.93, -.6, -.31, -.28, 0, .28, .31, .6, .93, 1.0]) * w
        p = PF(np.stack([u, np.full(len(u), z)], 1), .012)
        p[[0, -1], 1] += .045
        rr = np.array([.6, 1, 1.08, .97, .97, 1.1, .97, .97, 1.08, 1, .6]) * r
        g = tube(p, np.stack([rr * .92, rr], 1), sides=8, res=1, sharp=180).paint(c).use('cloth').surface('leather', .9)
        g.tint(NAVY3 if c != WHITE else '#8fa6b8', lambda v, n: smoothstep(-n[:, 2], .3, .9) * .55)
        A(g)
        for k in (-.295, .295):         # the pinch seams
            q = PF(np.stack([np.full(5, k * w), z + np.linspace(-.8, .8, 5) * r], 1), .012)
            q[:, 1] -= np.sqrt(np.clip(1 - np.linspace(-.8, .8, 5) ** 2, 0, 1)) * r * .98
            A(tube(q, .006, sides=4, res=1).paint(ORANGE3 if c != ORANGE else CREAM).use('cloth').surface('smooth'))
    # Shin: navy field, a glacier in white and pale blue, an orange sun stripe, all in stitched layers.
    lo_, hi_ = .215, .470
    A(patch([(-.165, lo_), (.165, lo_), (.178, hi_), (-.178, hi_)], PF, .012, .06, col=NAVY2).surface('leather', 1.0))
    A(patch([(-.150, .232), (.150, .232), (.153, .275), (-.150, .262)], PF, .018, .07, col=ORANGE).surface('leather', 1.0))
    A(patch([(-.152, .278), (.155, .291), (.158, .345), (.118, .392), (.092, .355), (.048, .448), (.018, .392), (-.012, .425), (-.058, .345), (-.092, .402),
             (-.158, .325)], PF, .018, .06, col=WHITE).surface('leather', 1.0))
    A(patch([(.05, .440), (.028, .395), (.045, .37), (.030, .335), (.070, .30), (.088, .35)], PF, .023, .06, col='#8fc4e4').surface('smooth'))
    A(patch([(-.012, .416), (-.030, .385), (-.018, .36), (-.040, .335), (-.006, .32), (.008, .385)], PF, .023, .06, col='#8fc4e4').surface('smooth'))
    A(patch([(-.092, .394), (-.110, .37), (-.098, .35), (-.118, .325), (-.080, .315), (-.070, .35)], PF, .023, .06, col='#8fc4e4').surface('smooth'))
    for u in (-.172, .172):
        z = np.linspace(.225, .465, 9)
        A(dashes(PF(np.stack([u * (1 + (z - .2) * .2), z], 1), .013), (0, -1, 0)))
    u = np.linspace(-.15, .15, 9)
    A(dashes(PF(np.stack([u, u * 0 + .222], 1), .013), (0, -1, 0)))
    # Boot: folded ankle, toe lacing.
    A(patch([(-.150, .137), (.150, .137), (.168, .205), (-.168, .205)], PF, .014, .06, col=WHITE).surface('leather', 1.0))
    A(patch([(-.05, .142), (.05, .142), (.062, .20), (-.062, .20)], PF, .020, .06, col=ORANGE).surface('leather', 1.0))
    for q in (-1, 1):
        A(lace([*PF([(q * .075, .160)], .018), *PF([(q * .045, .172)], .030), *PF([(-q * .045, .185)], .030), *PF([(-q * .075, .195)], .018)], .008))
    # Thigh rise: a crest of three icicles over an orange shield.
    A(patch(rounded([(-.170, .885), (.170, .885), (.165, .98), (.11, 1.055), (0, 1.08), (-.11, 1.055), (-.165, .98)], 3), PF, .014, .06, col=WHITE).surface('leather', 1.0))
    A(patch([(-.125, .905), (.125, .905), (.12, .985), (.07, 1.035), (0, 1.055), (-.07, 1.035), (-.12, .985)], PF, .020, .06, col=NAVY2).surface('leather', 1.0))
    for u, l in ((-.062, .085), (0, .125), (.062, .085)):
        A(patch([(u - .026, 1.022 - abs(u) * .35), (u + .026, 1.022 - abs(u) * .35), (u + .012, .99 - l * .45), (u, 1.03 - l)], PF, .026, .05, col='#9fe6ff').surface('gem', .5))
    th = np.linspace(-.150, .150, 11)
    A(dashes(PF(np.stack([th, .893 + th * 0], 1), .015), (0, -1, 0)))
    # Outer roll: six short sausages down the outside edge.
    for i, z in enumerate(np.linspace(.21, .99, 7)):
        w = np.interp(z, FZ, FW)
        y = np.interp(z, FZ, FY)
        g = tube([(PC + w + .012, y + .075, z - .052), (PC + w + .022, y + .070, z), (PC + w + .012, y + .075, z + .052)], [.034, .044, .034], sides=8, res=2, sharp=180)
        A(g.paint((WHITE, NAVY2, WHITE, ORANGE)[i % 4]).use('cloth').surface('leather', .9))
        if i < 6:
            A(dashes([(PC + w + .062, y + .02, z + .065), (PC + w + .062, y + .12, z + .065)], (1, 0, 0), .03, .010))
    # Straps round the calf with buckles on the outside.
    for z, by, c in ((.27, .20, NAVY3), (.43, .215, ORANGE3), (.60, .20, NAVY3), (.93, .18, ORANGE3)):
        w = np.interp(z, FZ, FW)
        y = np.interp(z, FZ, FY) + DEP
        pth = [(PC + w - .01, y - .01, z), (PC + w + .012, y + .09, z), (PC + w * .8, by, z + .012), (PC, by + .055, z + .02), (PC - w * .8, by, z + .012),
               (PC - w - .012, y + .09, z), (PC - w + .01, y - .01, z)]
        g = tube(pth, 1, sides=4, res=3, section=[(-.008, -.022), (.008, -.022), (.008, .022), (-.008, .022)], cap='flat', sharp=30)
        A(g.paint(c).use('cloth').surface('leather', .8))
        bk = ring(.030, .006, 4, 5).rot(0, 0, 45).scale(1, 1.15, 1).rot(90, 0, 90).move(PC + w + .030, y + .085, z)
        A(bk.paint('#d8dfe6').use('metal', 30))
        A(tube([(PC + w + .024, y + .05, z), (PC + w + .042, y + .09, z), (PC + w + .032, y + .118, z)], .006, sides=4, res=1).paint('#d8dfe6').use('metal'))
        A(tube([(PC + w + .020, y + .115, z), (PC + w + .045, y + .15, z - .012), (PC + w + .032, y + .185, z - .045)], 1, sides=4, res=2,
               section=[(-.006, -.018), (.006, -.018), (.006, .018), (-.006, .018)], cap='flat', sharp=30).paint(c).use('cloth').surface('leather', .8))
    # Battle damage: puck marks, a mended tear.
    for u, z, r, k in ((.09, .515, .030, 1), (-.115, .672, .036, 2), (.12, .672, .022, 3), (-.03, .832, .026, 4)):
        q = np.random.RandomState(k)
        an = np.linspace(0, 2 * np.pi, 9, endpoint=False)
        o = np.stack([u + np.cos(an) * r * q.uniform(.6, 1.3, 9) * 1.5, z + np.sin(an) * r * q.uniform(.35, .7, 9)], 1)
        A(patch(o, lambda uv, h: PF(uv, h + .047), .004, .05, .02, .003, '#4c5a78').surface('smooth'))


pad()

# ---------------------------------------------------------------- skates


def skate():
    A = lambda g: m.add(g, 'foot.L', mirror=True)
    x = .37
    bt = fuse([tube([(x, .13, .19), (x, -.05, .18), (x, -.26, .165), (x, -.38, .155)], [(.085, .085), (.088, .085), (.092, .07), (.08, .055)], sides=14),
               tube([(x, .055, .18), (x - .003, .05, .30), (x - .006, .065, .40)], [(.085, .10), (.080, .09), (.092, .10)], sides=14)], voxel=.026, smooth=3, tris=760)
    bt.paint(NAVY).grad(NAVY3, NAVY2, 'z', .10, .36).use('cloth').surface('leather', .8)
    A(bt)
    cap = ball((.092, .115, .066), 14, 8).move(x, -.375, .16)
    cap.v[:, 2] = np.maximum(cap.v[:, 2], .108)
    A(cap.paint(WHITE).use('cloth').surface('leather', .8))
    A(tube([(x - .088, -.29, .115), (x - .075, -.30, .19), (x, -.305, .232), (x + .075, -.30, .19), (x + .088, -.29, .115)], (.010), sides=5, res=2).paint(ORANGE).use('cloth').surface('smooth'))
    A(tube([(x, .165, .28), (x, .175, .38), (x, .20, .47)], [(.05, .015), (.055, .016), (.03, .012)], sides=8, res=2).paint(ORANGE).use('cloth').surface('leather', .8))
    so = tube([(x, .155, .108), (x, -.10, .104), (x, -.45, .108)], [(.075, .014), (.078, .014), (.066, .014)], sides=10, res=2).paint('#e9eef2').use('cloth').surface('smooth')
    A(so)
    # Tongue and laces.
    A(tube([(x, -.02, .30), (x, -.12, .262), (x, -.24, .238)], [(.05, .02), (.05, .02), (.04, .016)], sides=8, res=2).paint(ORANGE).use('cloth').surface('leather', .8))
    for i in range(4):
        y, z = -.045 - .055 * i, .300 - .018 * i
        A(lace([(x - .058, y, z - .025), (x - .02, y - .012, z), (x + .02, y - .030, z), (x + .058, y - .045, z - .035)], .009, WHITE, 4, 2))
        A(lace([(x + .058, y, z - .025), (x + .02, y - .012, z + .004), (x - .02, y - .030, z + .004), (x - .058, y - .045, z - .035)], .009, WHITE, 4, 2))
    # Holder and steel.
    side = [(.175, .105), (.150, .040), (-.420, .040), (-.462, .062), (-.452, .105), (-.37, .098), (-.31, .072), (-.10, .070), (-.04, .098), (.04, .098), (.09, .072), (.13, .098)]
    A(extrude([(-y, z) for y, z in side], .034, .005).rot(0, 0, 90).move(x, 0, 0).paint(WHITE2).use('bone').surface('smooth'))
    st = [(.190, .046), (.205, .022), (.175, .004), (.10, .0), (-.40, .0), (-.462, .012), (-.500, .045), (-.485, .062), (-.45, .048)]
    A(extrude([(-y, z) for y, z in st], .014, .003).rot(0, 0, 90).move(x, 0, 0).paint('#cfe4f2').use('metal', 25))
    for y in (.12, -.02, -.34):
        A(ball(.011, 6, 4).move(x + .019, y, .083).paint('#e8f2f8').use('metal'))
        A(ball(.011, 6, 4).move(x - .019, y, .083).paint('#e8f2f8').use('metal'))
    # Frost growing on the steel.
    q = np.random.RandomState(4)
    for y, k in ((-.44, 1), (-.40, -1), (-.20, 1), (.02, 1), (.14, -1), (.17, 1), (-.02, -1), (-.27, -1)):
        g = crystal(q.uniform(.012, .02), q.uniform(.05, .10), 5, .5, .8, int(q.randint(99)))
        A(g.aim((x + k * .012, y, .045), (k * q.uniform(.5, 1.1), q.uniform(-.5, .5), q.uniform(.3, 1))).paint('#aeeaff').use('gem'))


skate()

# ---------------------------------------------------------------- stick (built along the arm's own axes, blade towards the body, then mirrored)

RB = lambda g, b: m.add(g.mirrored(), b)
gx, gy, _ = GRIP
WOOD, WOOD2 = '#d79a4e', '#9c5f28'
td = V(math.cos(math.radians(200)), 0, math.sin(math.radians(200)))      # heel -> toe
tn = V(-td[2], 0, td[0])                                                 # up the blade
if tn[2] < 0:
    tn = -tn


def stick():
    on = lambda g: g.move(gx, gy, 0)
    sec = [(-1, -.55), (-.7, -1), (.7, -1), (1, -.55), (1, .55), (.7, 1), (-.7, 1), (-1, .55)]
    S = lambda g, b='stick': RB(arm(on(g)), b)

    def bar(z0, z1, wx, wy, c, sf='growth', n=2, sharp=30):
        """A length of shaft; wx, wy: half width and half thickness at both ends."""
        g = tube([(0, 0, z) for z in np.linspace(z0, z1, n + 1)], [(a, b) for a, b in zip(np.linspace(wx[0], wx[1], n + 1), np.linspace(wy[0], wy[1], n + 1))],
                 up=(0, 1, 0), section=sec, cap='flat', res=1, sharp=sharp)
        return g.paint(c).use('cloth').surface(sf, .7)
    S(bar(-.10, .78, (.032, .032), (.022, .022), WOOD, n=6).tint(WOOD2, lambda v, n: smoothstep(np.sin(v[:, 2] * 23), .2, .9) * .4))
    # Butt end: a fat knob of tape, and tape spiralled down the shaft.
    for i, z in enumerate(np.linspace(.70, .86, 6)):
        r = .036 + .013 * (i > 3)
        S(ring(r, .0135, 10, 5).scale(1, .82, 1).rot(6, 4, 0).move(0, 0, z).paint(WHITE if i % 2 else '#f2f6f8').use('cloth').surface('weave', .6))
    S(ball((.04, .034, .022), 10, 6).move(0, 0, .875).paint('#f2f6f8').use('cloth').surface('weave', .6))
    p = [(.036 * math.cos(t), .028 * math.sin(t), .30 + t * .0135) for t in np.linspace(0, 6 * np.pi, 37)]
    S(tube(p, 1, sides=4, res=1, section=[(-.004, -.012), (.004, -.012), (.004, .012), (-.004, .012)], cap='flat', sharp=60).paint(ORANGE).use('cloth').surface('weave', .6))
    S(bar(.16, .28, (.0335, .0335), (.0235, .0235), NAVY2, 'smooth', 1))
    S(bar(.19, .205, (.035, .035), (.025, .025), WHITE, 'smooth', 1))
    S(bar(.235, .25, (.035, .035), (.025, .025), ORANGE, 'smooth', 1))
    # Paddle: a wide painted plank, chipped to the wood.
    g = tube([(0, 0, z) for z in (-.09, -.17, -.30, -.45, -.60, -.75, -.90, -.97)], [(.032, .022), (.070, .026), (.078, .027), (.078, .027), (.078, .027), (.078, .027), (.074, .026), (.05, .022)],
             up=(0, 1, 0), section=sec, cap='flat', res=1, sharp=30).paint(WHITE).use('cloth').surface('smooth', .7)
    flex_part(g, on)
    face = lambda q: (lambda uv, h: np.stack([uv[:, 0], np.full(len(uv), -q * .027) - q * h, uv[:, 1]], 1))
    for q in (1, -1):
        F = face(q)
        D = lambda o, c, t=.005, sf='smooth', mt='cloth': flex_part(patch(o, F, t, .1, .006, .003, c, mt).surface(sf, .7), on)
        D([(-.070, -.86), (.070, -.80), (.070, -.70), (-.070, -.76)], ORANGE)
        D([(-.070, -.74), (.070, -.68), (.070, -.655), (-.070, -.715)], NAVY2)
        D([(-.070, -.26), (.070, -.20), (.070, -.30), (-.070, -.36)], NAVY2)
        D([(-.070, -.385), (.070, -.325), (.070, -.35), (-.070, -.41)], ORANGE)
        # Claw stripes, original to this team.
        for k in range(3):
            x0 = -.040 + .040 * k
            D([(x0 - .010, -.61), (x0 + .006, -.62), (x0 + .022, -.50), (x0 + .016, -.45), (x0 + .004, -.52)], NAVY)
    # Chips and splits along the edges.
    q = np.random.RandomState(8)
    for z, s in ((-.21, 1), (-.33, -1), (-.44, 1), (-.52, -1), (-.63, 1), (-.79, -1), (-.86, 1)):
        a = np.linspace(-1, 1, 6)
        o = [(s * .083, z - .045), *[(s * (.076 - .032 * (1 - abs(t) ** 1.5) * q.uniform(.5, 1.2)), z + t * .038) for t in a], (s * .083, z + .045)]
        for f_ in (1, -1):
            flex_part(patch(o, lambda uv, h: np.stack([uv[:, 0], np.full(len(uv), -f_ * .027) - f_ * h, uv[:, 1]], 1), .004, .1, .006, .002, WOOD).surface('growth', .5), on)
        sp = tube([(s * .075, 0, z - .03), (s * .092, 0, z + .008), (s * .100, 0, z + .045)], [.012, .008, 0], sides=4, res=1).paint(WOOD2).use('cloth').surface('growth', .5)
        flex_part(sp, on)
    ck = lambda pts, w: np.vstack([np.array(pts) + (w, 0), (np.array(pts) - (w, 0))[::-1]])
    for f_ in (1, -1):
        flex_part(patch(ck([(.07, -.575), (.035, -.555), (.02, -.585), (-.015, -.56), (-.03, -.575)], .004) , face(f_), .0065, .1, .004, .001, '#26356a').surface('smooth'), on)
    # Blade: heel to toe with a hook at the end, wound in overlapping tape.
    hl = V(0, 0, -HEEL)
    L = .60
    bw = lambda t: np.interp(t, [0, .1, .85, 1], [.080, .092, .088, .050])
    cur = lambda t: -.075 * t ** 2.2            # the blade curls towards the shooter
    pts = [(t, bw(t)) for t in np.linspace(-.04, 1.0, 9)]
    C = [hl + td * (t * L) + V(0, cur(max(t, 0)), 0) + tn * (.028 - .0 * t) for t, _ in pts]
    g = tube(C, [(w * .95, .021) for _, w in pts], up=(0, 1, 0), section=sec, cap='round', res=1, sharp=35)
    flex_part(g.paint(WOOD).use('cloth').surface('growth', .7), on, True)
    for i, t in enumerate(np.linspace(.10, .92, 11)):
        c = hl + td * (t * L) + V(0, cur(t), 0) + tn * .028
        dr = unit(td + V(0, -.075 * 2.2 * t ** 1.2 / L, 0) + tn * .16)
        w = bw(t)
        g = tube([c - dr * .030, c + dr * .030], [(w * .985 + .004, .0255), (w * .985 + .0065, .0285)], up=(0, 1, 0), section=sec, cap='flat', res=1, sharp=35)
        flex_part(g.paint(NAVY3 if i % 2 else NAVY).use('cloth').surface('weave', .6), on, True)
    e = hl + td * (.95 * L) + V(0, cur(.95), 0)
    flex_part(tube([e + tn * .05, e + tn * .09 + td * .03, e + tn * .10 + td * .075 + V(0, .02, 0)], [.012, .009, .004], sides=4, res=2).paint(NAVY).use('cloth').surface('weave', .6), on, True)
    q = np.random.RandomState(12)
    for i in range(9):
        t = q.uniform(.05, .98)
        c = hl + td * (t * L) + V(0, cur(t) + q.choice([-.022, .022]), 0) + tn * q.uniform(-.045, -.02)
        g = crystal(q.uniform(.012, .022), q.uniform(.04, .085), 5, .5, .8, i)
        flex_part(g.aim(c, tn * -.4 + V(q.uniform(-.6, .6), np.sign(c[1] - cur(t)) * 1.0, q.uniform(-.2, .6))).paint('#aeeaff').use('gem'), on, True)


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
    o = rounded([(.70, -.17), (.90, -.195), (1.22, -.19), (1.33, -.12), (1.345, 0), (1.33, .12), (1.22, .19), (.90, .195), (.70, .17), (.675, 0)], 3)
    A(patch(o, BL, .0, .07, .055, .012, NAVY).surface('leather', 1.0))
    c = o.mean(0)
    rim = BL(c + (o - c) * .955, .004)
    A(tube(np.vstack([rim, rim[:1]]), .017, sides=6, res=1, cap='none').paint(WHITE).use('cloth').surface('leather', .8))
    A(patch([(.735, -.125), (.90, -.145), (.90, .145), (.735, .125)], BL, .012, .07, col=ORANGE).surface('leather', 1.0))
    A(patch([(.925, -.148), (1.20, -.145), (1.285, -.09), (1.295, 0), (1.285, .09), (1.20, .145), (.925, .148)], BL, .012, .07, col=WHITE).surface('leather', 1.0))
    # Chevrons and a paw print.
    for x, c_, w in ((.955, NAVY2, .030), (1.005, ORANGE, .020)):
        A(patch([(x, -.125), (x + w, -.125), (x + w + .055, 0), (x + w, .125), (x, .125), (x + .055, 0)], BL, .018, .07, col=c_).surface('leather', 1.0))
    A(patch(rounded([(1.115, -.045), (1.165, -.055), (1.180, 0), (1.165, .055), (1.115, .045), (1.10, 0)], 3), BL, .018, .06, col=NAVY).surface('smooth'))
    for x, z in ((1.195, -.072), (1.222, -.027), (1.222, .027), (1.195, .072)):
        A(patch([(x - .017, z - .015), (x + .010, z - .013), (x + .034, z), (x + .010, z + .013), (x - .017, z + .015)], BL, .018, .06, col=NAVY).surface('smooth'))
    for z in (-.13, .13):
        x = np.linspace(.745, .895, 5)
        A(dashes(BL(np.stack([x, z + 0 * x], 1) * (1, .87), .013), (0, -1, 0)))
    x = np.linspace(.94, 1.19, 8)
    for s in (-1, 1):
        A(dashes(BL(np.stack([x, 0 * x + s * .138], 1), .013), (0, -1, 0), col=ORANGE))
    for z in (-.09, 0, .09):
        A(tube(BL([(.752, z), (.82, z), (.885, z)], .016), [(.016, .010)] * 3, sides=6, res=2).paint(ORANGE2).use('cloth').surface('leather', .8))
    # Fist round the shaft, thick padded fingers.
    A(ball((.11, .085, .125), 14, 9).move(1.08, -.03, 0).paint(NAVY).use('cloth').surface('leather', .8))
    for i, z in enumerate((-.088, -.030, .030, .088)):
        l = (.95, 1.04, 1.04, .98)[3 - i]
        p = [(1.12, -.085, z), (1.215 * l + .04 * (1 - l), -.045, z), (1.235, .05, z), (1.20, .135, z), (1.12, .155, z), (1.075, .115, z)]
        g = tube(p, [(.030, .034), (.033, .036), (.027, .029), (.033, .035), (.026, .029), (.022, .024)], sides=8, res=3)
        g.paint(NAVY2).tint(ORANGE, lambda v, n: smoothstep(v[:, 1], .10, .125))
        A(g.use('cloth').surface('leather', .8))
        A(tube([(1.165, -.092, z - .02), (1.175, -.098, z), (1.165, -.092, z + .02)], .012, sides=5, res=1).paint(WHITE).use('cloth').surface('leather', .8))
    g = tube([(1.02, -.02, .125), (1.08, .02, .165), (1.16, .10, .150), (1.20, .145, .125)], [(.034, .038), (.036, .038), (.032, .034), (.026, .028)], sides=8, res=3)
    A(g.paint(NAVY2).tint(ORANGE, lambda v, n: smoothstep(v[:, 1], .09, .12)).use('cloth').surface('leather', .8))
    cuff(A, .15)


def cuff(A, r):
    """Flared gauntlet cuff: ribbed bands, edge, strap with buckle."""
    for i, (x0, x1, r0, r1, c) in enumerate(((.99, .93, r * .86, r * .95, NAVY2), (.945, .885, r * .98, r * 1.06, WHITE), (.90, .84, r * 1.08, r * 1.14, NAVY2), (.855, .80, r * 1.17, r * 1.24, ORANGE))):
        g = tube([(x0, 0, 0), ((x0 + x1) / 2, 0, 0), (x1, 0, 0)], [(r0, r0), ((r0 + r1) / 2 + .008,) * 2, (r1, r1)], sides=18, res=2, cap='none', sharp=60)
        A(g.paint(c).use('cloth').surface('leather', .8))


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
    s = ((g.v[:, 2] - 0) - (g.v[:, 0] - 1.08)) / math.sqrt(2)
    out = smoothstep(g.v[:, 0], .98, 1.10) * 1.0
    f, t = smoothstep(-s, .0, .17) * out, smoothstep(s, .0, .17)
    g = arm(g)
    g.w = ('custom', ['hand.L', 'gfing', 'gthumb'], np.stack([np.clip(1 - f - t, 0, 1), f, t], 1))
    m.add(g)


def glove():
    th = np.linspace(-np.pi, np.pi, 48, endpoint=False)
    R = np.interp(th, _tt, _rr)
    rr_ = np.array([.0, .16, .32, .48, .62, .74, .84, .92, 1.0])
    web = (th > math.radians(26)) & (th < math.radians(95))         # the open web between first finger and thumb
    P, UV = [], []
    for r in rr_:
        uv = GC + np.stack([np.cos(th) * R * r, np.sin(th) * R * r], 1)
        UV.append(uv)
        P.append(GL(uv))
    P, UV = np.array(P), np.array(UV)
    keep = np.ones((8, 48), bool)
    keep[4:, web] = False
    cell = np.zeros((8, 48), int)
    cell[3:, :] = 1
    cell[5:, :] = 0
    cell[7:, :] = 2
    g = grid(P, UV, cell, (ORANGE, ORANGE3, WHITE), keep, closed=True, sharp=60)
    glove_w(g.surface('leather', 1.1))
    Q = P.copy()
    n = np.stack([P[..., 0] - GC[0], np.full(P.shape[:2], .30), P[..., 2] - GC[1]], -1)
    n /= np.linalg.norm(n, axis=2)[..., None]
    Q = P + n * np.array([.055, .055, .055, .055, .052, .05, .045, .035, .012])[:, None, None]
    g = grid(Q, UV, np.zeros((8, 48), int), (NAVY,), keep, closed=True, sharp=60)
    g.f = [q[::-1] for q in g.f]
    glove_w(g.surface('leather', 1.1))
    # Rim binding, broken at the web.
    a = th[~web]
    i0 = int(np.nonzero(web)[0][-1]) + 1
    a = np.roll(th, -i0)[:48 - web.sum()]
    a = np.unwrap(a)
    uv = GC + np.stack([np.cos(a), np.sin(a)], 1) * np.interp(np.arctan2(np.sin(a), np.cos(a)), _tt, _rr)[:, None]
    p = GL(uv) + V(0, .006, 0)
    glove_w(tube(p, .021, sides=6, res=1).paint(NAVY2).use('cloth').surface('leather', .8))
    for i in range(2, len(p) - 2, 2):       # whipped lacing round the rim
        c, t = p[i], unit(p[i + 1] - p[i - 1])
        out = unit(np.cross(t, V(0, 1, 0)))
        q = [c + out * .022 * math.cos(x) + V(0, 1, 0) * .024 * math.sin(x) + t * .014 * (x / 3.4) for x in (-.9 * 2, -.9, 0, .9, 1.8)]
        glove_w(lace(q, .007, CREAM, 4, 1))
    # Web: a T-shaped strap in the middle and a net of rawhide either side.
    edge = lambda ang, r: GL((GC + V(math.cos(math.radians(ang)), math.sin(math.radians(ang))) * float(np.interp(math.radians(ang), _tt, _rr)) * r)[None])[0]
    bow = lambda a0, a1, r0, r1, k=6: np.array([edge(a0 + (a1 - a0) * t, r0 + (r1 - r0) * t) for t in np.linspace(0, 1, k)])
    glove_w(tube(bow(60, 60, .56, 1.02, 5), 1, sides=4, res=2, section=[(-.036, -.008), (.036, -.008), (.036, .008), (-.036, .008)], up=(0, 1, 0), cap='flat', sharp=40).paint(NAVY2).use('cloth').surface('leather', .8))
    glove_w(tube(bow(22, 98, 1.0, 1.0, 9), [(.018, .024)] * 9, sides=6, res=1).paint(ORANGE).use('cloth').surface('leather', .8))
    for r in (.66, .76, .86):
        glove_w(lace(bow(24, 97, r, r, 8), .009, CREAM, 4, 1))
    for a0, a1 in ((30, 38), (38, 46), (46, 54), (68, 75), (76, 83), (84, 92)):
        glove_w(lace(bow(a0, a1, .60, 1.0, 5), .008, CREAM, 4, 1))
        glove_w(lace(bow(a1, a0, .60, 1.0, 5), .008, CREAM, 4, 1))
    # Pocket: seams, a palm patch, the black kiss of a thousand pucks.
    for ang in (-160, -128, -96, -64, -32, 0, 125, 155):
        glove_w(dashes(bow(ang, ang, .50, .90, 5), (0, -1, 0), .028, .010))
    k = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    glove_w(patch(GC + V(-.01, -.01) + np.stack([np.cos(k) * .095, np.sin(k) * .085], 1), GL, .008, .06, .01, .006, NAVY2).surface('leather', .9))
    q = np.random.RandomState(5)
    for c, r in (((1.19, -.10), .032), ((1.33, .02), .028), ((1.12, .10), .026)):
        glove_w(patch(V(*c) + np.stack([np.cos(k) * r * q.uniform(.7, 1.25, 12) * 1.3, np.sin(k) * r * q.uniform(.6, 1.2, 12)], 1), GL, .004, .06, .01, .003, '#6b2c10').surface('smooth'))
    # Finger stalls and thumb along the back.
    def back(u, v, h):
        p = GL(np.array([(u, v)]))[0]
        n = unit(V(p[0] - GC[0], .30, p[2] - GC[1]))
        return p + n * (.05 + h)
    for i, (z0, z1, x1, c) in enumerate(((.075, .125, 1.475, WHITE), (.005, .010, 1.525, NAVY2), (-.065, -.095, 1.500, WHITE), (-.130, -.180, 1.425, NAVY2))):
        u = np.linspace(1.06, x1, 7)
        p = [back(a_, z0 + (z1 - z0) * t, .012) for a_, t in zip(u, np.linspace(0, 1, 7))]
        glove_w(tube(p, [.030, .040, .034, .041, .034, .038, .020], sides=7, res=2).paint(c).use('cloth').surface('leather', .8))
        for t in (2, 4):
            glove_w(ring(.036, .007, 10, 4).aim(p[t], np.array(p[t + 1]) - p[t - 1]).paint(ORANGE).use('cloth').surface('smooth'))
    p = [back(a_, b_, .012) for a_, b_ in ((1.02, .09), (1.02, .16), (1.05, .23), (1.085, .295), (1.12, .335))]
    glove_w(tube(p, [.034, .044, .038, .042, .020], sides=7, res=2).paint(WHITE).use('cloth').surface('leather', .8))
    A = lambda g: m.add(arm(g), 'hand.L')
    cuff(A, .165)
    # Cuff shield with a stripe.
    CS = lambda uv, h: np.stack([uv[:, 0], -.175 - h + 1.2 * uv[:, 1] ** 2 - .25 * (1.0 - uv[:, 0]), uv[:, 1]], 1)
    A(patch(rounded([(.76, -.13), (.98, -.15), (1.01, 0), (.98, .17), (.76, .15), (.74, 0)], 3), CS, .0, .07, .035, .008, WHITE).surface('leather', 1.0))
    A(patch([(.785, -.12), (.835, -.13), (.835, .145), (.785, .135)], CS, .008, .07, col=ORANGE).surface('leather', 1.0))
    A(patch([(.865, -.135), (.965, -.135), (.985, 0), (.965, .15), (.865, .15)], CS, .008, .07, col=NAVY2).surface('leather', 1.0))
    A(dashes(CS(np.stack([np.full(8, .85), np.linspace(-.12, .135, 8)], 1), .004), (0, -1, 0)))


glove()

# ================================================================ head

hp = lambda x, y, z: HC + V(x, y, z)
EYE = V(.108, -.226, .014)


def face():
    A = lambda g, mirror=False: m.add(g, 'head', mirror=mirror)
    mv = lambda g: g.move(*HC)
    b = [ball((.245, .235, .27), 18, 12), ball((.165, .115, .085), 16, 10).move(0, -.195, -.085)]
    for q in (1, -1):
        b += [ball((.095, .09, .075), 14, 8).move(q * .165, -.150, -.045), ball((.05, .07, .10), 10, 8).move(q * .235, -.02, -.02),
              tube([(q * .235, -.115, .075), (q * .155, -.215, .098), (q * .075, -.262, .070), (q * .0, -.245, .040)], [.036, .048, .050, .040], sides=10),
              ball((.040, .034, .032), 10, 8).move(q * .058, -.305, -.066),
              tube([(q * .05, -.262, .012), (q * .075, -.268, -.04), (q * .135, -.262, -.105), (q * .165, -.205, -.135)], [.012, .018, .022, .014], sides=8),
              tube([(q * .055, -.262, -.02), (q * .115, -.250, -.045), (q * .175, -.215, -.030)], [.008, .013, .008], sides=7),
              tube([(q * .06, -.262, -.040), (q * .115, -.262, -.075), (q * .180, -.215, -.070)], [.008, .013, .008], sides=7)]
    b += [tube([(0, -.225, .06), (0, -.275, .005), (0, -.310, -.045)], [.036, .040, .048], sides=12), ball((.072, .046, .042), 14, 8).move(0, -.312, -.055)]
    for z in (.028, .004, -.020):
        b.append(tube([(-.040, -.270 - (.03 - z) * .5, z + .010), (0, -.292 - (.03 - z) * .55, z), (.040, -.270 - (.03 - z) * .5, z + .010)], [.007, .012, .007], sides=7))
    g = fuse(b, voxel=.0155, smooth=3, tris=3900)

    def dent(v):
        for q in (1, -1):
            d = np.linalg.norm((v - EYE * (q, 1, 1)) / (.075, .12, .052), axis=1)
            v[:, 1] += .050 * np.exp(-d ** 2 * 1.3)
            d = np.linalg.norm((v - (q * .036, -.350, -.072)) / (.020, .06, .015), axis=1)       # nostrils
            v[:, 1] += .045 * np.exp(-d ** 2)
            v[:, 2] += .010 * np.exp(-d ** 2)
        return v
    g.warp(dent)
    g.paint(SKIN)
    v, n = g.v, g.normals()
    g.tint(SKIN2, smoothstep(np.linalg.norm((v - (0, -.27, -.095)) / (.17, .12, .075), axis=1), 1.25, .5) * .85)
    g.tint(SKIN2, smoothstep(n[:, 2], .35, .85) * smoothstep(v[:, 1], -.12, -.2) * .55)
    for q in (1, -1):
        g.tint('#0e2550', smoothstep(np.linalg.norm((v - EYE * (q, 1, 1)) / (.085, .13, .058), axis=1), 1.05, .55) * .95)
        g.tint('#0b1c40', smoothstep(np.linalg.norm((v - (q * .036, -.335, -.074)) / (.021, .05, .016), axis=1), 1.2, .6))
    g.tint('#2a5f97', smoothstep(np.linalg.norm((v - (0, -.33, -.045)) / (.095, .06, .05), axis=1), 1.1, .6) * .8)
    g.tint(SKIN3, smoothstep(n[:, 2], -.35, -.8) * .6)
    g.mottle(SKIN3, 26, .28, 3)
    A(mv(g).surface('hide', .55, 1.2))
    # Eyes: dark socket, glowing almond, white core, slit; heavy lids cut across the top to scowl.
    for q in (1, -1):
        E = lambda g: A(g.rot(0, -q * 17, 0).move(*(EYE * (q, 1, 1) + V(0, .012, 0))).move(*HC))
        E(ball((.066, .030, .044), 14, 8).paint('#081433').use('stone').surface('smooth'))
        o = [(-.054, .004), (-.036, .024), (-.004, .031), (.030, .024), (.058, .006), (.034, -.018), (0, -.026), (-.034, -.018)]
        F = lambda uv, h: np.stack([uv[:, 0], -.0325 - h + 3.2 * (uv[:, 0] ** 2 + uv[:, 1] ** 2), uv[:, 1]], 1)
        E(patch(rounded(o, 3), F, .0, .03, .008, .002, '#27c3ff', GLOW))
        E(patch(rounded([(x * .66, z * .70) for x, z in o], 3), F, .005, .03, .008, .002, '#a6f1ff', GLOW))
        E(patch(rounded([(x * .30 , z * .42) for x, z in o], 3), F, .009, .03, .008, .002, '#ffffff', GLOW))
        E(patch([(-.0065, 0), (0, .017), (.0065, 0), (0, -.017)], F, .013, .03, .008, .001, '#07204a', 'stone').surface('smooth'))
        lid = tube([(q * .028, -.262, -.006), (q * .062, -.272, .030), (q * .110, -.266, .052), (q * .172, -.222, .052)], [(.012, .010), (.017, .016), (.018, .016), (.010, .010)], sides=8, res=4)
        A(mv(lid.paint(SKIN).tint(SKIN2, lambda v, n: smoothstep(n[:, 2], .2, .8) * .7).surface('hide', .5)))
        for k, (dz, r) in enumerate(((-.030, .010), (-.046, .008))):
            low = tube([(q * .050, -.268, dz + .008), (q * .100, -.268 + k * .004, dz - .004), (q * .160, -.228, dz + .014)], [.004, r, .003], sides=6, res=4)
            A(mv(low.paint(SKIN).tint(SKIN2, .4 * np.ones(len(low.v))).surface('hide', .5)))
        for k, (l, w, a_) in enumerate(((.115, .026, 28), (.080, .020, 6), (.055, .015, -16))):      # light spilling from the corner of the eye
            c = leaf(l, w, .006, .003, .25, -.3, 4).paint('#5fe0ff')
            c.grad('#c9f8ff', '#27b5ff', 'z').use(GLOW)
            t = math.radians(a_)
            A(c.aim(hp(q * .160, -.232, .016 - .008 * k), (q * math.cos(t), .30, math.sin(t)), (q * .5, -1, 0)))
    # Mouth: dark hollow, gums, upper lip and upper teeth.
    A(mv(ball((.150, .135, .050), 14, 8).move(0, -.155, -.165).paint('#3a0f24').surface('smooth')))
    lip = tube([(-.178, -.150, -.150), (-.130, -.258, -.142), (-.055, -.310, -.130), (0, -.318, -.124), (.055, -.310, -.130), (.130, -.258, -.142), (.178, -.150, -.150)],
               [.014, .022, .023, .020, .023, .022, .014], sides=9, res=3)
    A(mv(lip.paint('#2a6198').tint(SKIN2, lambda v, n: smoothstep(n[:, 2], .1, .8) * .7).surface('hide', .5)))
    gum = tube([(-.13, -.215, -.158), (-.06, -.280, -.150), (0, -.290, -.148), (.06, -.280, -.150), (.13, -.215, -.158)], .016, sides=7, res=2).paint('#b0486a').surface('smooth')
    A(mv(gum))
    for x, l in ((-.112, .036), (-.078, .046), (-.034, .034), (.002, .030), (.036, .036), (.108, .046)):
        y = -.292 + 4.6 * x * x
        g = tube([(x, y, -.150), (x * 1.02, y - .006, -.150 - l * .55), (x * 1.0, y + .004, -.150 - l)], [(.014, .010), (.012, .009), 0 * V(1, 1)], sides=7, res=2)
        A(mv(g.grad('#fff6dc', '#d9c493', 'z').use('bone').surface('growth', .5)))
    # Ears, tucked under the straps.
    for q in (1, -1):
        e = plate([(-.02, -.05), (.05, -.045), (.10, .01), (.135, .10), (.05, .075), (-.015, .045)], .02, .012, 3).paint(SKIN)
        e.tint('#e08aa0', lambda v, n: smoothstep(np.linalg.norm((v - (.05, 0, .02)) / (.06, 1, .045), axis=1), 1, .3) * .7)
        A(mv(e.warp(lambda v: v * (q, 1, 1)).rot(0, 0, q * 22).move(q * .235, -.055, -.055)).surface('hide', .5))


def jaw():
    A = lambda g, mirror=False: m.add(g, 'jaw', mirror=mirror)
    mv = lambda g: g.move(*HC)
    b = [ball((.195, .150, .070), 18, 10).move(0, -.150, -.232), ball((.105, .070, .052), 14, 8).move(0, -.292, -.235), ball((.055, .032, .030), 10, 6).move(0, -.345, -.232)]
    for q in (1, -1):
        b += [ball((.045, .042, .040), 10, 7).move(q * .125, -.285, -.178), tube([(q * .05, -.335, -.205), (q * .12, -.310, -.215), (q * .185, -.215, -.200)], [.008, .014, .010], sides=7),
              tube([(q * .20, -.05, -.17), (q * .195, -.15, -.19)], [.05, .05], sides=10)]
    g = fuse(b, voxel=.0165, smooth=3, tris=1900).paint(SKIN)
    g.tint(SKIN2, lambda v, n: smoothstep(v[:, 1], -.20, -.33) * .6)
    g.tint(SKIN3, lambda v, n: smoothstep(n[:, 2], -.2, -.8) * .7)
    g.mottle(SKIN3, 26, .28, 5)
    A(mv(g).surface('hide', .55, 1.2))
    lip = tube([(-.180, -.160, -.168), (-.150, -.262, -.170), (-.080, -.338, -.172), (0, -.358, -.170), (.080, -.338, -.172), (.150, -.262, -.170), (.180, -.160, -.168)],
               [.014, .022, .024, .025, .024, .022, .014], sides=9, res=3)
    A(mv(lip.paint('#2a6198').tint(SKIN2, lambda v, n: smoothstep(n[:, 2], .1, .8) * .8).surface('hide', .5)))
    gum = tube([(-.145, -.235, -.158), (-.08, -.312, -.158), (0, -.332, -.156), (.08, -.312, -.158), (.145, -.235, -.158)], .017, sides=7, res=2).paint('#b0486a').surface('smooth')
    A(mv(gum))
    tg = tube([(0, -.12, -.175), (0, -.22, -.158), (.004, -.285, -.160)], [(.055, .02), (.052, .018), (.030, .010)], sides=10, res=3).paint('#c8557a')
    A(mv(tg.surface('hide', .4)))
    # The great tusks: ringed at the root, one chipped and banded with steel.
    for q in (1, -1):
        p = [(q * .118, -.298, -.172), (q * .152, -.345, -.120), (q * .190, -.352, -.045), (q * .212, -.320, .042 if q > 0 else .012)]
        g = tube(p, [.034, .036, .027, 0 if q > 0 else .012], sides=12, res=5, cap='round' if q > 0 else 'flat', sharp=50)
        g.grad('#c9a566', '#fff8e4', 'z', -.17, -.04).use('bone').surface('growth', .8, 1.3)
        g.tint('#bfeaff', lambda v, n: smoothstep(v[:, 2], .02, .06) * .6)
        A(mv(g))
        A(mv(ring(.036, .010, 14, 6).aim(p[0] + V(q * .004, -.006, .012), (q * .034, -.045, .055)).paint('#b0486a').surface('smooth')))
        if q < 0:
            c = V(q * .172, -.352, -.082)
            d = V(q * .040, -.005, .078)
            A(mv(tube([c - unit(d) * .016, c + unit(d) * .016], [.0355, .0325], sides=12, res=1, cap='flat', sharp=40).paint('#cfd9e2').use('metal')))
            for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
                u, w = unit(np.cross(d, (0, 0, 1))), unit(np.cross(d, np.cross(d, (0, 0, 1))))
                A(mv(ball(.0062, 5, 4).move(*(c + (u * math.cos(a) + w * math.sin(a)) * .036)).paint('#ffb04a').use('metal')))
    for x, l, w in ((-.070, .044, .013), (-.036, .058, .015), (.004, .040, .013), (.040, .052, .015), (.074, .038, .012)):
        y = -.334 + 4.2 * x * x
        g = tube([(x, y, -.160), (x * 1.04, y - .008, -.160 + l * .55), (x * 1.02, y - .002, -.160 + l)], [(w, w * .8), (w * .85, w * .7), (0, 0)], sides=7, res=2)
        A(mv(g.grad('#d9c493', '#fff6dc', 'z').use('bone').surface('growth', .5)))


_n0 = len(m.parts)
face()
jaw()

# ---------------------------------------------------------------- goalie mask, pushed up on the brow

TILT, MC = -50, V(0, .030, .165)


def MS(uv, h=0.0):
    """Mask shell: u metres to his left of the middle, v metres from the front up over the crown."""
    uv = np.asarray(uv, float)
    la, al = uv[:, 0] / .335, uv[:, 1] / .38
    x, y, z = np.sin(la), -np.cos(la) * np.cos(al), np.cos(la) * np.sin(al)
    chin = np.exp(-(la / .55) ** 2 - ((al + .95) / .42) ** 2)
    ridge = np.exp(-(la / .16) ** 2) * smoothstep(al, .5, .8) * .012
    r = 1 + (h + ridge) / .36 + chin * .16
    p = np.stack([x * .335 * r, y * np.where(y < 0, .395, .365) * r, z * np.where(z > 0, .355, .320) * r], 1)
    t = math.radians(TILT)
    p = p @ np.array([[1, 0, 0], [0, math.cos(t), math.sin(t)], [0, -math.sin(t), math.cos(t)]]) + MC + HC
    return p


def mask():
    A = lambda g: m.add(g, 'head')
    deg = lambda o: np.radians(np.asarray(o, float)) * (.335, .38)
    sym = lambda o: np.vstack([o, (np.asarray(o, float) * (-1, 1))[::-1]])
    # Shell, cut from one sheet with a window for the cage.
    out = deg(sym([(3, -66), (20, -65), (38, -58), (54, -46), (66, -28), (76, -6), (80, 25), (80, 70), (74, 110), (56, 132), (30, 142), (3, 145)]))
    win = deg(sym([(3, -19), (20, -18), (31, -10), (34, 4), (31, 19), (20, 27), (3, 29)]))
    g = patch(out, MS, .0, .055, .018, .004, NAVY2, hole=win)
    v2 = g.p0[:, [0, 2]]
    g.tint(NAVY, smoothstep(v2[:, 1], .05, .45) * .7)
    g.tint(NAVY3, smoothstep(np.abs(v2[:, 0]), .25, .45) * .7)
    A(g.use('bone').surface('smooth'))
    M = lambda o, c, h=.004, mt='bone', d=.06, sf='smooth': A(patch(deg(o), MS, h, d, .007, .003, c, mt).surface(sf))
    rnd = lambda o, k=3: rounded(o, k)
    # Painted maw round the window: orange gums, white fangs, a black line of lip.
    gumo = [(3, -58), (18, -57), (33, -50), (46, -36), (52, -14), (51, 8), (45, 27), (30, 40), (14, 44), (3, 45)]
    ring_ = np.vstack([sym(gumo)])
    A(patch(deg(ring_), MS, .004, .055, .008, .003, ORANGE, 'bone', hole=deg(sym([(3, -21), (21, -20), (33, -11), (36, 4), (33, 20), (21, 29), (3, 31)]))).surface('smooth'))
    for q in (1, -1):
        s = lambda o: [(x * q, a) for x, a in o]
        # lower fangs, on the chin: these are what the shooter sees
        for o in ([(1.5, -54), (12.5, -53.5), (8, -37), (6.5, -23)], [(15, -53), (28, -48.5), (25, -36), (25.5, -21)], [(30.5, -47), (39, -39), (36, -28), (34.5, -15)]):
            M(s(o), '#f4f7f2', .009)
            M(s([(o[0][0] + 1.2, o[0][1] + 1.5), ((o[0][0] + o[1][0]) / 2, (o[0][1] + o[1][1]) / 2 + 1), ((o[2][0] + o[0][0]) / 2, -40), (o[0][0] * .6 + o[3][0] * .4, o[3][1] - 12)]), '#9fc0d6', .012)
        for o in ([(41, -36), (48, -22), (45, -12), (37, -7)], [(49, -18), (50.5, 0), (46, 4), (37.5, 5)], [(50, 4), (46, 22), (43, 20), (36.5, 14)], [(44, 26), (33, 36), (31, 33), (32, 23)],
                  [(29, 38), (16, 42), (17, 36), (22, 29)], [(13, 42.5), (2, 43.5), (3, 38), (7.5, 31)]):
            M(s(o), '#f4f7f2', .009)
        # Painted eyes on the forehead, and war stripes over the cheeks.
        M(s([(10, 48.5), (22, 55), (36, 54), (47.5, 43), (39, 69), (24, 72.5), (11.5, 64.5)]), NAVY3, .005)
        M(s([(14, 54), (23, 59), (36, 58.5), (43, 51), (36, 66), (24, 68.5), (15, 61.5)]), '#36cfff', .008, GLOW)
        M(s([(24, 59.5), (27, 59.5), (28, 63.5), (26, 67.5), (23.5, 63.5)]), NAVY3, .011)
        M(s([(56, -36), (62, -26), (60, 6), (55, 38), (53, 38), (56, 4)]), ORANGE, .005)
        M(s([(65, -20), (70, -8), (70, 24), (64, 60), (62, 60), (66.5, 22)]), WHITE, .005)
    # Centre stripe over the crown.
    M([(-9, 66), (9, 66), (12, 100), (11, 138), (-11, 138), (-12, 100)], WHITE, .005)
    M([(-5, 64), (5, 64), (7, 100), (6.5, 139), (-6.5, 139), (-7, 100)], ORANGE, .009)
    # Cage: rim, bars, and one bar torn loose.
    rim = MS(np.vstack([rounded(win, 3), rounded(win, 3)[:1]]), .012)
    steel = '#d5dee6'
    A(tube(rim, .013, sides=6, res=1, cap='none').paint(steel).use('metal'))
    bul = lambda uv: MS(uv, .016 + .036 * (1 - np.clip(np.linalg.norm(uv / deg([(34, 26)])[0], axis=1), 0, 1) ** 2))
    for la, a0, a1 in ((-22, -17, 25.5), (-10.5, -18.5, 28), (10.5, -18.5, 28), (22, -17, 25.5)):
        k = np.linspace(a0, a1, 7)
        A(tube(bul(deg(np.stack([np.full(7, la), k], 1))), .0095, sides=5, res=1).paint(steel).use('metal'))
    for al, l in ((-9, 31), (3.5, 33.5), (16, 31.5)):
        k = np.linspace(-l, l, 11)
        if al == 16:
            k = np.linspace(-l, 9, 8)
        p = bul(deg(np.stack([k, np.full(len(k), al)], 1))) + V(0, 0, .004)
        if al == 16:            # bent outwards by a shot
            p = np.vstack([p, p[-1] + V(.02, -.035, .035), p[-1] + V(.03, -.075, .04)])
        A(tube(p, .0095, sides=5, res=1).paint(steel).use('metal'))
    for la, al in ((0, 34), (26, 27.5), (-26, 27.5), (30, -15), (-30, -15), (0, -23)):
        c = MS(deg([(la, al)]), .010)[0]
        n = unit(MS(deg([(la, al)]), .05)[0] - c)
        A(tube([c, c + n * .010], [.017, .014], sides=8, res=1, cap='flat', sharp=30).paint(steel).use('metal'))
    # Dark liner behind the bars.
    g = ball((.285, .325, .30), 16, 10).rot(TILT, 0, 0).move(*(MC + HC)).paint('#16305c')
    A(g.surface('hide', .8))
    # Edge roll of foam round the shell and the ear bolts with their straps.
    e = MS(np.vstack([rounded(out, 2), rounded(out, 2)[:1]]), -.010)
    A(tube(e, .013, sides=5, res=1, cap='none').paint('#0c1433').use('cloth').surface('leather', .6))
    for q in (1, -1):
        c = MS(deg([(q * 77, 38)]), .002)[0]
        n = V(q, 0, 0)
        for r, h, c_, mt in ((.052, .012, WHITE, 'bone'), (.036, .022, ORANGE, 'bone'), (.018, .030, steel, 'metal')):
            A(tube([c - n * .01, c + n * h], [r, r * .92], sides=14, res=1, cap='flat', sharp=30).paint(c_).use(mt).surface('smooth' if mt == 'bone' else 'metal'))
        for a in range(5):
            t = a * 2 * np.pi / 5
            A(ball(.0062, 5, 4).move(*(c + n * .013 + V(0, math.cos(t), math.sin(t)) * .044)).paint(steel).use('metal'))
        st = lambda p: tube(p, 1, sides=4, res=3, section=[(-.004, -.016), (.004, -.016), (.004, .016), (-.004, .016)], cap='flat', sharp=40).paint(NAVY3).use('cloth').surface('weave', .6)
        A(st([c + n * .004, c + V(-q * .005, .12, -.05), c + V(-q * .09, .26, -.09), c + V(-q * .22, .33, -.10)]))
        A(st([c + n * .004, c + V(-q * .012, .02, -.14), c + V(-q * .055, -.03, -.27)]))
        bk = ring(.024, .0045, 4, 4).rot(0, 0, 45).rot(90, 0, 90).move(*(c + V(q * .006, .012, -.115)))
        A(bk.paint(steel).use('metal'))
    # Cracks: jagged gouges down to the pale shell, with splinters.
    q = np.random.RandomState(6)
    for path in ([(31, 48), (36, 44), (39, 48), (47, 42), (52, 45), (60, 38)], [(44, 44), (46, 52), (51, 57), (50, 64)], [(-20, 76), (-27, 82), (-26, 90), (-36, 96), (-40, 108)], [(-28, 87), (-38, 84), (-44, 78)],
                 [(-14, -62), (-16, -52), (-12, -46), (-17, -38)]):
        o = np.array(path, float)
        w = np.linspace(2.0, .3, len(o))[:, None]
        d = np.gradient(o, axis=0)
        nrm = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
        M(np.vstack([o + nrm * (w + .9), (o - nrm * (w + .9))[::-1]]), '#bcd3e4', .0125, d=.09)
        M(np.vstack([o + nrm * w * .55, (o - nrm * w * .55)[::-1]]), '#060a1c', .0155, d=.09)
    # Stickers.
    k = np.linspace(0, 2 * np.pi, 15)[:-1]
    disc = lambda x, a, r: np.stack([x + np.cos(k) * r * 1.13, a + np.sin(k) * r], 1)
    M(disc(-54, 52, 9), WHITE, .008)
    M(disc(-54, 52, 7.6), '#2f8fd0', .011)
    fl = []
    for i in range(12):
        t = i * np.pi / 6
        r = 6.6 if i % 2 == 0 else 1.7
        fl.append((-54 + math.cos(t) * r * 1.13, 52 + math.sin(t) * r))
    M(fl, WHITE, .014)
    star = [(52 + math.sin(i * np.pi / 5) * (8.5 if i % 2 == 0 else 3.6) * 1.13, 78 + math.cos(i * np.pi / 5) * (8.5 if i % 2 == 0 else 3.6)) for i in range(10)]
    M(star, ORANGE2, .009)
    M([(28, 84), (36, 80), (33, 87), (40, 86), (27, 99), (30, 91), (24, 92)], '#7fe9ff', .009)
    M([(-46, 14 - 6), (-52, 12), (-50, 24), (-44, 22)], CREAM, .010)
    M([(-47.2, 14), (-49.2, 15), (-48.4, 20), (-46.6, 19.3)], '#d23c2a', .013)
    # Air vents, a seam with rivets across the crown, and the plate behind the head.
    for q in (1, -1):
        for i in range(3):
            M([(q * (17 + i * 7), 104 + i * 1), (q * (21 + i * 7), 104 + i * 1), (q * (20.5 + i * 7), 124 - i * 5), (q * (16.8 + i * 7), 124 - i * 5)], WHITE, .006)
            M([(q * (18 + i * 7), 106 + i * 1), (q * (20 + i * 7), 106 + i * 1), (q * (19.6 + i * 7), 122 - i * 5), (q * (17.8 + i * 7), 122 - i * 5)], '#050818', .009)
        for la, al in ((14, 98), (28, 96), (42, 91), (56, 82), (68, 66)):
            c = MS(deg([(q * la, al)]), .002)[0]
            A(ball(.0095, 6, 4).move(*c).paint(steel).use('metal'))
    sm = np.array([(la, 100 - .0072 * la * la) for la in np.linspace(-70, 70, 15)])
    A(tube(MS(deg(sm), .001), .0055, sides=4, res=1).paint('#0a1030').use('cloth').surface('smooth'))
    bp = lambda o, h, c: A(patch(rounded(deg(o), 3), MS, h, .06, .03, .008, c, 'bone').surface('leather', .8))
    bp(sym([(3, 152), (24, 153), (36, 164), (34, 182), (20, 194), (3, 197)]), .030, WHITE)
    bp(sym([(3, 158), (19, 159), (27, 167), (25, 180), (15, 188), (3, 190)]), .038, NAVY2)
    for q in (1, -1):
        for al, a2 in ((160, 128), (184, 122)):
            k = np.linspace(0, 1, 6)[:, None]
            o = np.array([(q * 28, al)]) * (1 - k) + np.array([(q * 66, a2)]) * k
            A(tube(MS(deg(o), .034), 1, sides=4, res=1, section=[(-.017, -.004), (.017, -.004), (.017, .004), (-.017, .004)], up=(0, .6, -.8), cap='flat', sharp=40).paint(ORANGE).use('cloth').surface('weave', .6))
    M([(-3.2, 163), (3.2, 163), (3.2, 166.5), (1.6, 166.5), (1.6, 184), (-1.0, 184), (-3.6, 180), (-3.6, 177), (-1.4, 178), (-1.4, 166.5), (-3.2, 166.5)], WHITE, .046)
    # Claw scratches.
    for i in range(3):
        o = np.array([(14 + i * 5, 74), (12 + i * 5, 86), (15.5 + i * 5, 98), (15 + i * 5, 86)], float)
        M(o, '#93b4d2', .008, d=.1)


mask()
HS, HP = 1.15, V(0, -.20, 2.22)        # the head is modelled a little small, then enlarged about the neck
big = lambda v: HP + (np.asarray(v, float) - HP) * HS
for _g in m.parts[_n0:]:
    _g.v = big(_g.v)
for _b in ('beard1', 'beard2', 'crest1', 'crest2', 'jaw'):
    m.bones[_b] = (big(m.bones[_b][0]), big(m.bones[_b][1]), m.bones[_b][2])

# ================================================================ things worn on the body

def outfit():
    TBX = ['hips', 'waist', 'chest']
    A = lambda g, b='chest': m.add(g, b)
    T = lambda g: m.add(g, bones=TBX, power=6)
    # Number one, front and back: white felt on an orange felt, sewn down.
    one = [(-.115, 0), (.115, 0), (.115, .072), (.050, .072), (.050, .36), (-.012, .36), (-.112, .292), (-.112, .222), (-.045, .245), (-.045, .072), (-.115, .072)]
    one = np.array(one)
    grow = [(-.140, -.024), (.140, -.024), (.140, .096), (.074, .096), (.074, .384), (-.022, .384), (-.136, .306), (-.136, .188), (-.069, .212), (-.069, .096), (-.140, .096)]
    for u0, z0, k, flip in ((0, 1.385, 1.0, 1), (math.pi * .55, 1.44, 1.22, 1)):
        P1 = lambda o: np.array(o, float) * k + (u0, z0)
        T(patch(P1(grow), J, .008, .07, .01, .004, ORANGE).surface('weave', .8))
        T(patch(P1(one), J, .019, .07, .010, .005, WHITE).surface('weave', .8))
        c = P1(one * (.80, .90) + (0, .018))
        for a, b in ((0, 1), (3, 4), (5, 6), (8, 9)):
            t = np.linspace(.12, .88, 7)[:, None]
            q = c[a] * (1 - t) + c[b] * t
            n = J(q, .05) - J(q, 0)
            T(dashes(J(q, .020), n, .022, .008, .005, .020, '#8fa3b8'))
    T(patch(np.array([(-.24, 0), (.24, 0), (.235, .062), (-.235, .062)]) + (math.pi * .55, 1.945), J, .008, .07, .01, .004, WHITE).surface('weave', .8))
    for i in range(6):         # scratched tally marks in place of a name
        x = -.19 + .055 * i + (.03 if i > 3 else 0)
        o = np.array([(x, .012), (x + .013, .010), (x + .018, .050), (x + .006, .052)]) if i != 4 else np.array([(-.205, .022), (-.200, .012), (-.015, .040), (-.018, .050)])
        T(patch(o + (math.pi * .55, 1.945), J, .013, .07, .01, .002, NAVY).surface('weave', .8))
    # Shoulder seam, side seams.
    for z in (1.918,):
        u = np.linspace(-.5, .5, 21)
        q = np.stack([u, z + 0 * u], 1)
        T(tube(J(q, .004), .008, sides=5, res=1).paint(WHITE).use('cloth').surface('smooth'))
    for q in (1, -1):
        z = np.linspace(1.36, 1.72, 9)
        uv = np.stack([q * (.62 + 0 * z), z], 1)
        T(dashes(J(uv, .002), J(uv, .05) - J(uv, 0), .026, .009, .006, .022, ORANGE2))
    # Claw slashes: padding and fur show through, edges curl.
    for i, (u, z, l) in enumerate(((.30, 1.80, .24), (.355, 1.77, .30), (.415, 1.72, .22))):
        o = [(u, z), (u + .022, z - l * .35), (u + .010, z - l * .7), (u - .045, z - l), (u - .034, z - l * .62), (u - .026, z - l * .3)]
        T(patch(o, J, .003, .07, .012, .002, '#0b1233').surface('weave', .6))
        o2 = [(u - .002, z - .02), (u + .010, z - l * .38), (u - .002, z - l * .68), (u - .034, z - l * .88), (u - .024, z - l * .60), (u - .015, z - l * .3)]
        T(patch(o2, J, .008, .07, .012, .002, CREAM).surface('leather', .6))
        for s in (0, 1):
            e = np.array(o[:4] if s == 0 else [o[0], o[5], o[4], o[3]])
            T(tube(J(e, .006), [.004, .010, .009, .003], sides=5, res=2).paint(NAVY2).use('cloth').surface('weave', .6))
    # Mended hole with a patch, low on the right.
    o = np.array([(-.44, 1.52), (-.31, 1.505), (-.295, 1.63), (-.43, 1.645)])
    T(patch(o, J, .009, .07, .01, .004, ORANGE).surface('weave', 1.0))
    for a, b in zip(o, np.roll(o, -1, 0)):
        for t in (.2, .5, .8):
            p = a + (b - a) * t
            n = unit(np.array([-(b - a)[1], (b - a)[0]]))
            q = np.array([p - n * .022, p + n * .022])
            T(dashes(J(q, .010), J(q, .05) - J(q, 0), .040, .010, .008, .002, CREAM))
    # Laced collar with the hard edge of the chest protector standing out of it.
    ps = np.linspace(-2.6, 2.6, 25)
    rim = np.stack([ps * .55, 2.085 + .0 * ps - .13 * np.exp(-(ps / .30) ** 2)], 1)
    T(tube(J(rim, .010), .022, sides=7, res=1).paint(ORANGE).use('cloth').surface('weave', .6))
    T(tube(J(rim + (0, -.034), .008), .010, sides=5, res=1).paint(WHITE).use('cloth').surface('weave', .6))
    for i in range(4):
        z, w = 1.935 - .038 * i, .062 - .010 * i
        a, b, c_ = J([(-w, z), (0, z - .012), (w, z - .024)], .022)
        T(lace([a, b + V(0, -.006, 0), c_], .009, WHITE, 5, 3))
        a, b, c_ = J([(w, z), (0, z - .012), (-w, z - .024)], .026)
        T(lace([a, b + V(0, -.012, 0), c_], .009, WHITE, 5, 3))
        for q in (1, -1):
            c = J([(q * (w + .010), z)], .010)[0]
            T(ring(.013, .005, 8, 4).aim(c, J([(q * (w + .010), z)], .05)[0] - c).paint('#d8dfe6').use('metal'))
    # Collar plates and biceps guards of the protector.
    for q in (1, -1):
        g = plate([(-.13, -.10), (.11, -.12), (.16, .02), (.08, .13), (-.10, .11)], .035, .035, 4, 2).bend_z(.35)
        m.add(g.aim((q * .30, -.255, 2.045), (q * -.10, .42, .9), (q * .55, -.85, .55)).paint(WHITE).use('cloth').surface('leather', 1.0), 'chest')
        g = plate([(-.09, -.06), (.075, -.075), (.11, .015), (.055, .085), (-.07, .07)], .03, .025, 3, 2).bend_z(.35)
        m.add(g.aim((q * .305, -.293, 2.055), (q * -.10, .42, .9), (q * .55, -.85, .55)).paint(ORANGE).use('cloth').surface('leather', 1.0), 'chest')
    for sgn, b in ((1, 'arm1.L'),):
        B_ = lambda g: m.add(arm(g), b, mirror=True)
        S = lambda uv, h: np.stack([uv[:, 0], -np.cos(uv[:, 1] / .19) * (.205 + h), np.sin(uv[:, 1] / .19) * (.205 + h)], 1)
        B_(patch(rounded([(.33, -.17), (.52, -.19), (.565, 0), (.52, .22), (.33, .20), (.30, 0)], 3), S, .0, .07, .03, .008, WHITE).surface('leather', 1.0))
        B_(patch([(.40, -.17), (.44, -.175), (.445, .20), (.40, .19)], S, .008, .07, col=ORANGE).surface('leather', 1.0))
        B_(patch(rounded([(.465, -.10), (.52, -.10), (.54, .01), (.52, .12), (.465, .12)], 3), S, .012, .07, col=NAVY2).surface('leather', 1.0))
        w = np.linspace(-.15, .18, 9)
        B_(dashes(S(np.stack([w * 0 + .455, w], 1), .009), S(np.stack([w * 0 + .455, w], 1), .05) - S(np.stack([w * 0 + .455, w], 1), 0), col=NAVY))
    # Shoulder caps: three overlapping shells burst out of the torn jersey. From above these are the monster.
    def SC(uv, h):
        u, v = uv[:, 0] / .30, uv[:, 1] / .31
        return np.stack([.015 + np.sin(u) * (.30 + h), -np.sin(v) * np.cos(u) * (.315 + h), np.cos(v) * np.cos(u) * (.300 + h)], 1)

    def C(g):
        g = arm(g)
        g.w = ('custom', ['clav.L', 'arm1.L'], np.full((len(g.v), 2), .5))
        m.add(g, mirror=True)
    P_ = lambda o, h, c, sf='leather', mt='bone', d=.075, bev=.008, deep=.02, k=1: patch(rounded(o, k) if k > 1 else o, SC, h, d, deep, bev, c, mt).surface(sf, .9)
    # the torn edge of the jersey round the hole
    t_ = np.linspace(0, 2 * np.pi, 25)[:-1]
    rag = np.stack([.05 + np.cos(t_) * .235 * (1 + .16 * (np.arange(24) % 2)), np.sin(t_) * .33 * (1 + .14 * (np.arange(24) % 3 == 0))], 1)
    C(P_(rag, -.018, NAVY3, 'weave', 'cloth', .09, .004))
    for k_, (x0, x1, w0, w1, h, c, e) in enumerate(((.205, .335, .235, .215, -.012, NAVY2, WHITE), (.105, .245, .275, .25, .006, WHITE, ORANGE), (-.165, .150, .20, .285, .026, NAVY2, ORANGE))):
        o = [(x0, -w0), ((x0 + x1) / 2, -(w0 + w1) / 2 - .014), (x1 - .02, -w1), (x1 + .012, -w1 * .5), (x1 + .022, 0), (x1 + .012, w1 * .5), (x1 - .02, w1), ((x0 + x1) / 2, (w0 + w1) / 2 + .014), (x0, w0), (x0 - .01, 0)]
        C(P_(o, h, c, 'leather', 'bone', .08, .010, .03))
        o_ = np.array(o)
        ed = np.vstack([o_[1:8]])
        C(tube(SC(ed, h + .006), .0145, sides=6, res=2, cap='flat').paint(e).use('cloth').surface('leather', .8))
        q_ = o_[2:7] * (1, .93) - (.030, 0)
        q_ = spline(q_, 4)
        C(dashes(SC(q_, h + .001), SC(q_, .1) - SC(q_, 0), .026, .009, .006, .024, CREAM if c != WHITE else NAVY))
        for y_ in (-.86, .86):
            c_ = np.array([((x0 + x1) / 2, y_ * (w0 + w1) / 2)])
            a_, b_ = SC(c_, h)[0], SC(c_, h + .013)[0]
            C(tube([a_, b_], [.017, .012], sides=8, res=1, cap='flat', sharp=30).paint('#d5dee6').use('metal'))
    # a snowflake of glowing ice let into the top shell
    k_ = np.linspace(0, 2 * np.pi, 25)[:-1]
    fc = V(-.005, .0)
    C(P_(fc + np.stack([np.cos(k_), np.sin(k_)], 1) * .118, .031, WHITE, 'smooth', 'bone', .06, .006, .012))
    C(P_(fc + np.stack([np.cos(k_), np.sin(k_)], 1) * .100, .036, NAVY3, 'smooth', 'bone', .06, .004, .012))
    for i in range(6):
        a_ = i * np.pi / 3
        R2 = np.array([[math.cos(a_), math.sin(a_)], [-math.sin(a_), math.cos(a_)]])
        C(patch(np.array([(.004, -.008), (.036, -.008), (.050, -.026), (.058, -.022), (.050, -.008), (.068, -.008), (.090, 0), (.068, .008), (.050, .008), (.058, .022), (.050, .026), (.036, .008), (.004, .008)]) @ R2 + fc,
                SC, .041, .08, .008, .003, '#7fe6ff', GLOW))
    # gouges
    for o in ([(-.10, .15), (-.06, .19), (.02, .235), (.06, .235), (.01, .205), (-.05, .165)], [(-.12, .19), (-.08, .225), (-.02, .255), (-.055, .215)], [(-.13, -.13), (-.09, -.19), (-.02, -.225), (-.075, -.155)]):
        C(P_(o, .029, '#a9bfe0', 'smooth', 'bone', .08, .002, .01))
    # strap from the cap to the collar
    m.add(tube([(.50, .10, 2.26), (.40, .12, 2.27), (.28, .13, 2.22)], 1, sides=4, res=3, section=[(-.024, -.006), (.024, -.006), (.024, .006), (-.024, .006)], cap='flat', sharp=40).paint(ORANGE).use('cloth').surface('leather', .8),
          'clav.L', mirror=True)
    # Ice has settled on his back: he has not left the crease in a long time.
    q = np.random.RandomState(11)
    for x, y, z, n, k_ in ((.0, .40, 2.09, 5, 1.0), (.27, .36, 2.12, 5, 1.15), (-.27, .36, 2.12, 5, 1.0)):
        for i in range(n):
            a_ = i * 2 * np.pi / (n - 1)
            of = V(math.cos(a_), math.sin(a_) * .6, 0) * (.055 if i else 0)
            h = (.40 if i == 0 else q.uniform(.17, .27)) * k_
            g = crystal((.052 if i == 0 else q.uniform(.026, .038)) * k_, h, 6, .42, .7, int(q.randint(99)))
            g.grad('#2f95d8', '#dffaff', 'z').tint('#ffffff', lambda v, n: smoothstep(v[:, 2], h * .75, h) * .7)
            A(g.aim(V(x, y, z) + of, V(x * .8, .75, .85) + of * 7, (0, -1, 0)).use('gem').surface('gem', .9))
    # Quilted hem of the protector, hanging out where the jersey is torn.
    # Belt, buckle, pucks.
    H = lambda g, b='hips': m.add(g, bones=TB, power=4)
    u = np.linspace(-math.pi, math.pi, 41)[:-1] * .55
    p = J(np.stack([u, 1.252 + 0 * u], 1), .016)
    H(tube(np.vstack([p, p[:1]]), 1, sides=4, res=1, cap='none', section=[(-.010, -.034), (.010, -.034), (.010, .034), (-.010, .034)], sharp=40).paint('#6b3c22').use('cloth').surface('leather', .9))
    for dz in (-.024, .024):
        H(dashes(J(np.stack([u, 1.252 + dz + 0 * u], 1), .028), J(np.stack([u, 1.252 + 0 * u], 1), .08) - J(np.stack([u, 1.252 + 0 * u], 1), 0), .024, .007, .005, .034, CREAM))
    F = lambda uv, h: np.stack([uv[:, 0], J([(0, 1.252)], .030)[0][1] - h + 1.0 * uv[:, 0] ** 2, 1.252 + uv[:, 1]], 1)
    H(patch(rounded([(-.085, -.05), (.085, -.05), (.10, 0), (.085, .05), (-.085, .05), (-.10, 0)], 3), F, .016, .06, .016, .006, '#ffb43a', 'metal').surface('engraved', .8))
    H(patch(rounded([(-.055, -.030), (.055, -.030), (.066, 0), (.055, .030), (-.055, .030), (-.066, 0)], 3), F, .021, .06, .006, .004, NAVY, 'metal').surface('smooth'))
    H(patch([(-.034, -.020), (-.010, .004), (0, -.014), (.012, .006), (.036, -.020), (.016, .024), (0, .010), (-.016, .024)], F, .026, .05, .006, .002, '#9fe6ff', 'gem').surface('smooth'))
    for i, u0 in enumerate((-.62, -.44, -.27, .27, .44, .62)):
        c, n = J([(u0, 1.246)], .055)[0], unit(J([(u0, 1.252)], .05)[0] - J([(u0, 1.252)], 0)[0])
        H(puck().aim(c + n * .002, n + V(0, 0, .10), (0, 0, -1)))
        t = unit(np.cross((0, 0, 1), n))
        for s in (-1, 1):
            H(tube([c - n * .04 + t * s * .022 + V(0, 0, .045), c + n * .018 + t * s * .022 + V(0, 0, .050), c + n * .034 + t * s * .022, c + n * .018 + t * s * .022 - V(0, 0, .058), c - n * .04 + t * s * .022 - V(0, 0, .055)],
                   1, sides=4, res=2, section=[(-.010, -.004), (.010, -.004), (.010, .004), (-.010, .004)], up=tuple(t), cap='flat', sharp=40).paint('#6b3c22').use('cloth').surface('leather', .8))
    # Necklace of teeth, and a medal that swings.
    ps = np.linspace(-1.75, 1.75, 19)
    uv = np.stack([ps * .55, 2.065 - .255 * np.cos(ps / 1.75 * np.pi / 2) ** .8], 1)
    p = J(uv, .034)
    A(tube(p, .010, sides=5, res=2).paint('#8a4a2a').use('cloth').surface('weave', .5))
    q = np.random.RandomState(2)
    for i in range(3, 16):
        if i == 9:
            continue
        n = unit(J(uv[i:i + 1], .1)[0] - J(uv[i:i + 1], 0)[0])
        l = (.085, .060)[i % 2] * q.uniform(.9, 1.15)
        d = unit(V(0, 0, -1) + n * .12)
        g = tube([(0, 0, 0), (0, -.006, l * .5), (0, .008, l)], [.017, .013, 0], sides=7, res=2).grad('#c9a566', '#fff8e4', 'z').use('bone').surface('growth', .5)
        A(g.aim(p[i] + n * .010, d, n))
        A(ball(.013, 7, 5).move(*(p[i] + n * .010)).paint((ORANGE, '#7fdcff')[i % 2]).use('gem').surface('smooth'))
    c = p[9]
    M = lambda g: m.add(g, 'medal')
    M(tube([c + V(-.022, -.004, 0), c + V(0, -.012, -.03), c + V(.022, -.004, 0)], .006, sides=5, res=2).paint('#ffb43a').use('metal'))
    M(lathe([(0, -.012), (.050, -.012), (.056, -.006), (.056, .006), (.050, .012), (.044, .008), (0, .008)], 20).rot(90, 0, 0).move(*(c + V(0, -.014, -.080))).paint('#ffb43a').use('metal', 25))
    Q = lambda uv, h: c + np.stack([uv[:, 0], np.full(len(uv), -.022) - h, uv[:, 1] - .080], 1)
    M(patch([(-.010, -.028), (.010, -.028), (.010, .028), (-.002, .028), (-.018, .014), (-.010, .010)], Q, .006, .05, .004, .002, '#fff0b0', 'metal').surface('smooth'))
    # Tufts of tape on the sleeves' ends are left to the fur.


def puck(ice=False):
    c = [(0, -.022), (.052, -.022), (.057, -.016), (.057, .016), (.052, .022), (.040, .022), (.038, .018), (0, .018)]
    g = lathe(c, 18, sharp=30).paint('#1a2036').use('cloth').surface('leather', .5)
    g.tint('#f4f7f2', lambda v, n: (np.linalg.norm(v[:, :2], axis=1) < .039) * (v[:, 2] > .01) * 1.0)
    g.tint('#4b587c', lambda v, n: (np.abs(np.linalg.norm(v[:, :2], axis=1) - .057) < .002) * 1.0)
    return g


outfit()

# ================================================================ fur

F = Fur(7)
icicles = []


def mantle():
    """A ruff of long locks from the neck over the shoulders."""
    rs = F.rs
    for row, (n, L, W, tilt) in enumerate(((17, .34, .125, -1.05), (15, .33, .125, -.85), (13, .30, .115, -.60), (12, .32, .115, -.55))):
        for i in range(n):
            for q in (1, -1):
                ps = (i + .5 + .5 * (row % 2)) / n * math.pi
                if ps > math.pi or ps < (.58, .48, .40, 1.0)[row]:
                    continue
                ps += rs.uniform(-.06, .06)
                sx, cy = math.sin(ps), -math.cos(ps)
                rx, ry = ((.50, .40), (.43, .34), (.34, .27), (.25, .19))[row]
                z = (2.10 + .13 * sx ** 3, 2.17 + .09 * sx, 2.24, 2.33)[row] - .03 * max(-cy, 0)
                base = V(q * sx * rx, .05 + cy * ry, z)
                d = V(q * sx * 1.0, cy * 1.0, tilt - .3 * max(-cy, 0)) + rs.uniform(-.2, .2, 3)
                nr = V(q * sx * .8, cy * .8, .65)
                f = 'furA' if ps < 1.05 else 'furB' if ps < 2.05 else 'furC' if ps < 2.75 else 'furH'
                f += '' if f == 'furH' else '.L' if q > 0 else '.R'
                k = rs.uniform(.75, 1.25)
                F.lock(base, d, nr, L * k, W * rs.uniform(.75, 1.15), near(base, ['chest', 'clav.L', 'clav.R', 'neck']), f, curl=rs.uniform(-.24, .06), fork=.6)
    # From under the shoulder caps.
    for q in (1, -1):
        s = '.L' if q > 0 else '.R'
        for i in range(13):
            a = math.radians(-128 + 256 * (i + rs.uniform(-.2, .2)) / 12)
            p, o = ap(.10 + .05 * math.cos(a), -math.sin(a) * .262, math.cos(a) * .262), ap(0)
            n = ap(0, -math.sin(a), math.cos(a)) - o
            d = ap(1.0, -math.sin(a) * .45, math.cos(a) * .22) - o + V(0, 0, -.45) + rs.uniform(-.15, .15, 3)
            f = V(q, 1, 1)
            F.lock(p * f, d * f, n * f, rs.uniform(.24, .36), rs.uniform(.10, .135), {'arm1' + s: 1.0}, 'furD' + s, curl=rs.uniform(-.1, .2), fork=.6)


def arms():
    rs = F.rs
    for q in (1, -1):
        s = '.L' if q > 0 else '.R'

        def put(x, a, r, L, W, lean, fur, droop=.5, **kw):
            """a: angle round the arm, 0 on top, 90 in front, 180 below."""
            a = math.radians(a)
            n = V(0, -math.sin(a), math.cos(a))
            p = ap(x, *(n[1:] * r))
            o = ap(0, 0, 0)
            d = ap(*(V(1, 0, 0) * lean + n * .55 + V(0, 0, -1) * droop * (.4 + .6 * abs(math.sin(a / 2))) + rs.uniform(-.14, .14, 3))) - o
            w = ap(*n) - o
            f = V(q, 1, 1)
            body = {('arm1' if x < .50 else 'arm2') + s: 1.0} if abs(x - .50) > .04 else {'arm1' + s: .5, 'arm2' + s: .5}
            F.lock(p * f, d * f, w * f, L * rs.uniform(.8, 1.2), W * rs.uniform(.85, 1.15), body, fur + s, **kw)
        # Bursting from the torn sleeve.
        for i in range(11):
            a = 360 * (i + rs.uniform(-.2, .2)) / 11
            put(.38, a, .19, .24, .110, 1.0, 'furD', .35)
        for x, k, r in ((.50, 11, .150), (.585, 11, .168), (.67, 11, .160), (.755, 10, .142)):
            for i in range(k):
                a = 360 * (i + .5 * (round(x * 12) % 2) + rs.uniform(-.2, .2)) / k
                under = math.sin(math.radians(a / 2)) ** 2
                put(x, a, r, .20 + .14 * under, .100, .95, 'furE' if under > .5 else 'furF', .3 + .55 * under)
        for i in range(6):          # the long curtain under the forearm
            put(.50 + .055 * i, 180 + rs.uniform(-22, 22), .13, .36 - .025 * i, .10, .45, 'furE', 1.1)


def legs():
    rs = F.rs
    for q in (1, -1):
        s = '.L' if q > 0 else '.R'
        for z, k, r in ((.66, 8, .150), (.55, 8, .160), (.44, 8, .155), (.335, 8, .130)):
            for i in range(k):
                a = math.radians(-40 + 260 * (i + rs.uniform(-.2, .2)) / (k - 1) + 0)      # from the inside round the back to the outside
                n = V(math.cos(a), math.sin(a), 0)
                p = V(.352, .025, z) + n * V(r, r, 0)
                if p[1] < -.075:
                    continue
                F.lock(p * V(q, 1, 1), V(q * n[0] * .6, n[1] * .6, -1) + rs.uniform(-.12, .12, 3), n * V(q, 1, 1), rs.uniform(.17, .25), rs.uniform(.085, .115), {'leg2' + s: 1.0}, 'furG' + s)


def headfur():
    rs = F.rs
    H = {'head': 1.0}
    hf = lambda p, d, n, L, W, b=H, f=None, **k: F.lock(HC + V(*p), V(*d) + rs.uniform(-.1, .1, 3), V(*n), L * rs.uniform(.85, 1.2), W * rs.uniform(.85, 1.15), b, f, **k)
    # Mane out of the back of the mask and down the neck.
    for row, (al, n, L) in enumerate(((158, 9, .28), (182, 9, .32), (206, 8, .34))):
        for i in range(n):
            la = math.radians(-78 + 156 * (i + .5 * (row % 2)) / (n - 1 + .5 * (row % 2)))
            t = math.radians(al + TILT)
            u = V(math.sin(la), -math.cos(la) * math.cos(t), math.cos(la) * math.sin(t))
            hf(u * (.29, .30, .30) + (0, .02, .02), u * (1, 1, .4) + (0, .5, -.75), u, L, .115, H, 'crest2')
    # A wild crest through the top of the shell and a forelock through the bars.
    for i, (x, y, z, L, c) in enumerate(((0, .13, .485, .26, .3), (-.05, .15, .47, .22, .2), (.05, .15, .47, .23, .2), (0, .20, .455, .24, .2), (-.04, .24, .42, .22, .1), (.04, .24, .42, .22, .1))):
        hf((x, y, z - .03), (x * 6, .75, .75), (0, -.7, .7), L, .10, H, 'crest1', curl=-.10)
    for x, y, z, L in ((-.13, -.215, .36, .13), (-.02, -.235, .385, .16), (.09, -.225, .37, .14), (.16, -.20, .33, .10), (.02, -.265, .325, .13), (-.09, -.265, .30, .10)):
        hf((x, y, z), (x * 1.5, -.75, .45), (0, -.6, .8), L, .062, H, None, curl=-.35)
    # Brows: heavy white brushes under the mask, slanting to a scowl.
    for q in (1, -1):
        for x, z, L, a in ((.040, .052, .085, .25), (.075, .073, .11, .40), (.115, .090, .13, .50), (.155, .098, .14, .55), (.190, .092, .13, .4)):
            hf((q * x, -.262 + 1.2 * max(x - .1, 0) ** 1.2, z), (q * 1.0, -.50 + x * 1.5, a), (0, -.8, .5), L, .046, H, None, curl=.18, tone=4, slim=.9)
        # Cheeks: rows sweeping back and down beside the mouth.
        for x, y, z, L, dz in ((.205, -.170, -.010, .17, -.35), (.215, -.165, -.065, .20, -.65), (.200, -.185, -.115, .22, -1.0), (.235, -.105, -.030, .22, -.5), (.240, -.105, -.100, .26, -.9),
                               (.225, -.120, -.160, .28, -1.3), (.250, -.030, -.050, .28, -.6), (.255, -.030, -.130, .32, -1.1), (.235, -.050, -.200, .34, -1.6), (.245, .05, -.110, .32, -.9), (.235, .05, -.200, .36, -1.6)):
            hf((q * x, y, z), (q * .85, .05 - max(-y - .1, 0) * 2, dz), (q * .8, -.6, .1), L, .078, H, None, curl=.12)
    # Beard, in tiers under the jaw; frozen at the ends.
    JW = {'jaw': 1.0}
    for r, (n, w, y, z, L, W) in enumerate(((9, .185, -.235, -.262, .20, .085), (9, .165, -.300, -.258, .22, .085), (7, .125, -.340, -.250, .22, .080), (6, .085, -.362, -.238, .18, .070))):
        for i in range(n):
            x = -w + 2 * w * (i + rs.uniform(-.15, .15)) / (n - 1)
            c = 1 - (x / .24) ** 2
            l = L * (.72 + .55 * c)
            p = V(x, y + 1.9 * x * x, z + .4 * x * x)
            g = hf(p, (x * 2.2, -.22 - .10 * r, -1), (x * 2, -1, 0), l, W, JW, 'beard1' if r < 1 or abs(x) > .11 else 'beard2', curl=rs.uniform(.0, .22), tone=(4, 1, 0, 4, 2)[(i + r) % 5])
            if (i + r) % 2 == 0:
                icicles.append((g.v[-1].copy(), 'beard1' if r < 1 or abs(x) > .11 else 'beard2', .10 + .11 * c))
    # Throat, to close the gap between jaw and ruff.
    for i in range(9):
        a = math.radians(-80 + 160 * i / 8)
        hf((math.sin(a) * .20, -.13 - math.cos(a) * .04, -.27), (math.sin(a) * .6, -.45 * math.cos(a) - .1, -1), (math.sin(a), -math.cos(a), 0), .28, .11, {'neck': .5, 'head': .5}, None)


def tears():
    """Fur pushing out of the slashes and over the belt line."""
    rs = F.rs
    for u, z, L in ((.310, 1.71, .11), (.300, 1.655, .12), (.352, 1.66, .13), (.345, 1.59, .13), (.335, 1.53, .12), (.405, 1.62, .12), (.392, 1.565, .11)):
        p, n = J([(u, z)], .004)[0], J([(u, z)], .05)[0] - J([(u, z)], 0)[0]
        F.lock(p, unit(n) * .8 + V(rs.uniform(-.3, .3), 0, -.9), n, L, .05, near(p, ['waist', 'chest']), None, curl=-.1, tone=4)
    for i in range(20):         # below the torn hem at the back and sides
        ps = math.radians(48 + 264 * (i + rs.uniform(-.2, .2)) / 19)
        p = J([((ps if ps < math.pi else ps - 2 * math.pi) * .55, 1.06)], -.05)[0]
        F.lock(p, V(math.sin(ps) * .35, -math.cos(ps) * .35, -1), V(math.sin(ps), -math.cos(ps), 0), rs.uniform(.26, .36), .085, {'hips': 1.0}, None, fork=.7)


mantle()
arms()
legs()
_n0 = len(F.g)
headfur()
for _g in F.g[_n0:]:
    _g.v = big(_g.v)
icicles = [(big(p), b, L) for p, b, L in icicles]
tears()
m.add(F.geo('skin', ('growth', 1.0, 1.0)))
q = np.random.RandomState(9)
for p, b, L in icicles:
    r = q.uniform(.015, .024)
    g = tube([(0, 0, -.035), (0, 0, 0), (q.uniform(-.01, .01), 0, L * .5), (q.uniform(-.01, .01), .01, L)], [r * .7, r, r * .62, 0], sides=6, res=1, sharp=25)
    m.add(g.grad('#e9fbff', '#58c8f5', 'z').use('gem').surface('gem', .5).aim(p + V(0, .004, .02), (q.uniform(-.1, .1), -.05, -1)), b)
_c = {}
for _g in m.parts:
    _c[str(_g.w[1][:3]) + _g.mat[:5]] = _c.get(str(_g.w[1][:3]) + _g.mat[:5], 0) + sum(len(x) - 2 for x in _g.f)
print(sorted(_c.items(), key=lambda x: -x[1])[:22])
print('locks', len(F.g), 'tris', sum(len(x.f) * 2 for x in F.g))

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
    hips=(0, .14, -.17, 10, 0, 0), waist=(6, 0, 0), chest=(5, 0, 0), head=(-6, 0, 0), jaw=(4,),
    heel=(-.20, -.86, .05), sd=(.42, -.30, -.90), st=(1, -.06, 0), hn=(-.30, -1, .12), flex=(0,), pr=(-1, .5, -.1),
    gl=(1.00, -.50, 1.34), pn=(-.12, -1, .05), fd=(.62, -.1, .8), pl=(.7, .4, -1), hold=(0,), close=(0,),
    fl=(.56, -.04, 0, 20, 0, 0), fr=(-.56, .02, 0, -20, 0, 0), kl=(.30, -1, 0), kr=(-.30, -1, 0), pad=(.5,),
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
          ('medal', .10, .84, .9, 5, .4), ('crest1', .2, .7, 0, 5, .3), ('crest2', .17, .72, 0, 5, 1.2)]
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
