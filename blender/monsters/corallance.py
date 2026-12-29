"""Corallance, Seahorse Squire: an upright seahorse knight who stands on his own coiled tail.

The trunk, arms and head are one smooth distance field; ringed plates ride over it and down the tail. The tail is laid
along a curve on every frame: a spiral on the ground to stand on, a trailing helix when he springs.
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
ROSE, ROSE2, DEEP, WINE = '#256fd0', '#62a9ee', '#184fa6', '#0f3178'
CREAM, CREAM2, SAND = '#9ccbf7', '#74b0ea', '#fff1da'
TEAL, TEAL2, TEAL3 = '#1f63c4', '#74c4f5', '#123f90'
CORAL, CORAL2, CORAL3 = '#f0452f', '#ff9a72', '#a81f2c'
PEARL, PINK = '#b4d8fa', '#4a93e0'
GOLD, GOLD2 = '#e8b24a', '#ffe39a'
FOAM, AQUA, SEA, ABYSS = '#f4feff', '#7fe6f7', '#2fa8ea', '#1666c4'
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


class Knight(Monster):
    """Adds ready-made weights: g.w = ('custom', bone names, one row of weights a vertex)."""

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


m = Knight('corallance', 'Corallance, Seahorse Squire', deck='Fish', attribute='WATER', type='Fish', level=4, atk=1700, defense=1500,
           accent='#5fe6e0', range='melee', reach=3.7,
           lore='He has asked every king of the seven currents for a knighthood, and been told each time to grow. '
                'He has not grown, and there are now five kings.')

# ================================================================ skeleton. The tail is modelled hanging straight down.

DROP = 35
ca, sa = math.cos(math.radians(DROP)), math.sin(math.radians(DROP))
SH = V(.165, .035, 1.10)
UA, FA = .205, .195
WR = UA + FA
K_ = .86                      # size of the hands
GX, GZ = .085 * K_, -.046 * K_


def ap(x, y=0, z=0):
    """A point of the left arm: x along it from the shoulder, y back, z up -> model space."""
    return SH + V(x * ca + z * sa, y, -x * sa + z * ca)


def arm(g, x=0.0):
    """Place a part that was modelled along the arm."""
    g.v = (g.v + V(x, 0, 0)) @ np.array([[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]]) + SH
    return g


HC = V(0, -.055, 1.415)        # middle of the skull
HIP = V(0, .02, .60)
NT, TL = 14, .165             # tail: bones, length of each
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('spin', (0, 0, .5), (0, 0, .8), 'root')
m.bone('hips', tuple(HIP), (0, .0, .74), 'spin')
m.bone('waist', (0, .0, .74), (0, -.035, .90), 'hips')
m.bone('chest', (0, -.035, .90), (0, .01, 1.14), 'waist')
m.bone('neck1', (0, .01, 1.14), (0, .05, 1.25), 'chest')
m.bone('neck2', (0, .05, 1.25), (0, .035, 1.36), 'neck1')
m.bone('head', (0, .035, 1.36), (0, -.25, 1.36), 'neck2')
m.bone('clav.L', (.05, .03, 1.12), tuple(SH), 'chest')
m.bone('pad.L', (.10, .03, 1.15), (.22, .03, 1.16), 'clav.L')
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(WR)), 'arm1.L')
m.bone('hand.L', tuple(ap(WR)), tuple(ap(WR + .09)), 'arm2.L')
m.bone('fg1.L', tuple(ap(WR + .105 * K_, 0, -.004)), tuple(ap(WR + .148 * K_, 0, -.034 * K_)), 'hand.L')
m.bone('fg2.L', tuple(ap(WR + .148 * K_, 0, -.034 * K_)), tuple(ap(WR + .09 * K_, 0, -.092 * K_)), 'fg1.L')
m.bone('th1.L', tuple(ap(WR + .03 * K_, -.042 * K_, -.012)), tuple(ap(WR + .09 * K_, -.055 * K_, -.075 * K_)), 'hand.L')
m.bone('ear.L', (.09, .0, 1.44), (.20, .07, 1.47), 'head')
m.bone('capeS1.L', (.13, .125, 1.13), (.24, .24, .93), 'chest')
m.bone('capeS2.L', (.24, .24, .93), (.32, .33, .72), 'capeS1.L')
m.mirror_bones()
m.bone('capeC1', (0, .15, 1.14), (0, .27, .92), 'chest')
m.bone('capeC2', (0, .27, .92), (0, .37, .70), 'capeC1')
m.bone('capeC3', (0, .37, .70), (0, .44, .50), 'capeC2')
tail = m.chain('tail', [HIP - V(0, 0, TL * i) for i in range(NT + 1)], 'hips')
LO = V(-.40, -.35, .95)
m.bone('lance', tuple(LO), tuple(LO + V(0, -.3, 0)), 'spin')      # pointing to -Y, the hand at its head
SO = V(.34, -.45, .95)
m.bone('shield', tuple(SO), tuple(SO + V(0, 0, .25)), 'spin')     # facing -Y, its middle at the head

# ================================================================ the body as a distance field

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



# trunk: height, half width, half depth, middle. A proud chest, a hollow back.
TR = np.array([(.52, .086, .082, .02), (.60, .100, .094, .02), (.68, .112, .106, .008), (.78, .130, .128, -.012), (.88, .148, .150, -.035), (.98, .156, .158, -.036),
               (1.07, .146, .138, -.010), (1.14, .112, .106, .022), (1.20, .080, .082, .044), (1.27, .070, .074, .052), (1.34, .070, .074, .042), (1.40, .07, .075, .020)])
TRS = spline(TR, 8)


def trunk(p):
    z = np.clip(p[:, 2], TR[0, 0], TR[-1, 0])
    a, b, c = (np.interp(z, TRS[:, 0], TRS[:, k]) for k in (1, 2, 3))
    return np.hypot(np.maximum(oval(p[:, 0], p[:, 1] - c, a, b), 0), p[:, 2] - z) + np.minimum(oval(p[:, 0], p[:, 1] - c, a, b), 0)


def field(p):
    p = np.array(p, float)
    p[:, 0] = np.abs(p[:, 0])
    d = trunk(p)
    d = smin(d, pipe(p, [V(.09, .03, 1.10), ap(0), ap(.09), ap(UA), ap(UA + .08), ap(WR + .03)], [.055, .060, .048, .038, .043, .031]), .045)
    d = smin(d, ell(p, HC + V(0, .01, .0), V(.104, .122, .112)), .05)                                 # skull
    d = smin(d, ell(p, HC + V(.045, -.03, -.045), V(.062, .075, .064)), .035)                          # cheeks
    d = smin(d, pipe(p, [HC + V(0, -.09, -.035), HC + V(0, -.16, -.052), HC + V(0, -.27, -.074), HC + V(0, -.335, -.085), HC + V(0, -.350, -.088)], [.046, .031, .026, .031, .034]), .035)
    e = np.linalg.norm(p - (HC + V(0, -.402, -.098)), axis=1) - .026                                  # the small round mouth
    return smax(d, -e, .010)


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


def cast(o, d, fn=field, far=.6):
    """Where a ray from inside the body leaves it."""
    o, d = np.asarray(o, float), unit(d)
    t = np.linspace(0, far, 400)
    v = fn(o + t[:, None] * d)
    i = np.nonzero(v > 0)[0][0]
    t = np.linspace(t[i - 1], t[i], 30)
    p = o + t[np.argmin(np.abs(fn(o + t[:, None] * d)))] * d
    return p, unit(grad3(fn, p[None])[0])



ES, EN = cast(HC + V(0, -.045, .012), (.86, -.36, .30))
EYE0 = ES - EN * .020
BR = {'hips': .11, 'waist': .13, 'chest': .15, 'neck1': .085, 'neck2': .075, 'head': .12, 'arm1': .052, 'arm2': .038}


def weigh(g, names=None, power=5):
    """Smooth weights: distance to each bone against the thickness of the body there."""
    if names is None:
        names = [b for b in m.bones if b.split('.')[0] in BR]
    d = []
    for n in names:
        a, b, _ = m.bones[n]
        ab = b - a
        t = np.clip((g.v - a) @ ab / (ab @ ab), 0, 1)
        q = np.linalg.norm(g.v - (a + t[:, None] * ab), axis=1) / BR.get(n.split('.')[0], .03) + 1e-4
        if n.endswith(('.L', '.R')):       # a limb never pulls on the other side
            q = q + 30 * np.maximum((-1 if n[-1] == 'L' else 1) * g.v[:, 0] - .01, 0)
        d.append(q)
    d = np.array(d)
    w = (d.min(0) / d) ** power
    w = np.where(w >= np.sort(w, axis=0)[-min(4, len(w))], w, 0)
    w = np.where(w < .03, 0, w)
    g.w = ('custom', names, (w / w.sum(0)).T)
    return g




def paint_skin(g):
    p, n = g.v, unit3(grad3(field, g.v))
    h = p[:, 2]
    g.paint(ROSE).tint(ROSE2, smoothstep(n[:, 2], .2, 1) * .5).tint(DEEP, smoothstep(n[:, 1], .1, .9) * .6)
    A = smoothstep(np.abs(p[:, 0]) * ca - (h - SH[2]) * sa - SH[0] * ca, -.03, .03) * (h < 1.2) * smoothstep(np.abs(p[:, 0]), .12, .18)
    c = np.interp(h, TRS[:, 0], TRS[:, 3])
    th = np.degrees(np.arctan2(np.abs(p[:, 0]), -(p[:, 1] - c)))
    g.tint(CREAM, smoothstep(np.interp(h, [.5, 1.1, 1.25, 1.36], [60, 58, 52, 40]) - th, -4, 4) * (1 - A) * (h < 1.36))
    along = np.abs(p[:, 0]) * ca - (h - SH[2]) * sa - SH[0] * ca
    g.tint(DEEP, A * smoothstep(along, .15, WR) * .8)
    q, hz = p - HC, h - HC[2]
    hd_ = (h > 1.30) * (p[:, 1] < .10)
    line = np.interp(-q[:, 1], [-.10, .0, .10, .2, .33], [-.085, -.070, -.062, -.075, -.11])
    g.tint(CREAM, hd_ * smoothstep(line - hz, -.008, .008) * (q[:, 1] < .07))
    g.tint(ROSE2, hd_ * smoothstep(-q[:, 1], .315, .33) * .9)
    g.tint(WINE, (np.linalg.norm(p - (HC + V(0, -.402, -.098)), axis=1) < .034) * hd_)
    e = np.linalg.norm(np.abs(p) * V(1, 0, 0) + p * V(0, 1, 1) - EYE0, axis=1)
    g.tint(WINE, smoothstep(e, .054, .046))
    return g


for lo, hi, h in ((V(-.60, -.24, .55), V(.60, .21, 1.262), .0165), (V(-.19, -.46, 1.25), V(.19, .17, 1.56), .0112)):
    g = nets(field, lo, hi, h)
    keep = np.abs(g.v[:, 0]) * ca - (g.v[:, 2] - SH[2]) * sa - SH[0] * ca < np.where(np.abs(g.v[:, 0]) > .3, WR + .012, 9)
    ix = np.cumsum(keep) - 1
    g = Geo(g.v[keep], [tuple(ix[list(q)]) for q in g.f if keep[list(q)].all()], sharp=180)
    m.add(weigh(paint_skin(g)).surface('smooth', 1, .4))

# ---------------------------------------------------------------- hands

def hand_field(p):
    d = pipe(p, [V(-.05, 0, 0), V(.0, 0, 0), V(.045, 0, .004), V(.10, 0, .002)], [.034, .035, .037, .034])
    d = smin(d, pipe(p, [V(.03, -.030, .0), V(.10, -.036, -.002)], [.028, .024]), .025)
    d = smin(d, pipe(p, [V(.03, .030, .0), V(.10, .036, -.002)], [.028, .024]), .025)
    for i, y in enumerate((-.045, 0, .045)):
        d = smin(d, pipe(p, [V(.10, y, -.002), V(.142, y, -.018), V(.146, y, -.062), V(.108, y, -.092), V(.072, y, -.084)], [.0225, .0225, .021, .019, .0155]), .010)
    d = smin(d, pipe(p, [V(.012, -.030, -.004), V(.045, -.066, -.030), V(.085, -.070, -.066), V(.112, -.050, -.100)], [.026, .023, .020, .015]), .012)
    return d



g = nets(hand_field, V(-.045, -.11, -.13), V(.18, .08, .05), .0120)
g.paint(DEEP).tint(WINE, smoothstep(g.v[:, 0] - g.v[:, 2] * .8, .10, .19) * .7)
th_ = pipe(g.v, [V(.03, -.05, -.02), V(.045, -.066, -.030), V(.085, -.070, -.066), V(.112, -.050, -.100)], [.02] * 4)
w = np.zeros((len(g.v), 4))
x, z = g.v[:, 0], g.v[:, 2]
t_ = smoothstep(th_, .010, .0) * smoothstep(x, .015, .05) * (g.v[:, 1] < -.03)
a1 = smoothstep(x, .095, .125) * (z > -.045) + (z <= -.045)
a2 = smoothstep(-z, .030, .055)
w[:, 3], w[:, 2], w[:, 1] = t_, (1 - t_) * a1 * a2, (1 - t_) * a1 * (1 - a2)
w[:, 0] = 1 - w[:, 1:].sum(1)
g.scale(K_)
arm(g, WR)
g.w = ('custom', ['hand.L', 'fg1.L', 'fg2.L', 'th1.L'], w)
m.add(g.surface('smooth', 1, .4), mirror=True)

# ================================================================ kit: bands, shells, coral

def band(a, b, r0, r1, h=.009, cols=(PEARL, GOLD, PINK), sides=30, up=(0, 1, 0)):
    """A rounded band round a limb from a to b, with a raised hem on both edges."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.array([0, 0, .06, .16, .24, .32, .5, .68, .76, .84, .94, 1, 1])
    k = np.array([-2.2, .7, 1.25, 1.25, .7, .62, .72, .62, .7, 1.25, 1.25, .7, -2.2])
    L = np.linalg.norm(b - a)
    p = a + np.outer(t * L + np.linspace(0, 1e-5, 13), unit(b - a))
    R = r0 + (r1 - r0) * t + h * k
    g = tube(p, R, sides=sides, res=1, cap='none', sharp=70, up=up)
    lane = np.repeat(np.arange(13), sides)
    g.paint(cols[0]).tint(cols[1], np.isin(lane, (2, 3, 9, 10))).tint(cols[2], np.isin(lane, (4, 5, 7, 8)) * .45)
    return g


def shell(R=.2, spread=68, dome=.06, ribs=7, relief=.011, thick=.013, nv=11, k=6, lip=.0, wide=1.0, rim=None, cols=(PEARL, PINK, ROSE2, GOLD)):
    """A scallop: hinge at the origin, fanning out along -Z, its back towards -Y."""
    nu, rim = ribs * k, R * .055 if rim is None else rim
    a = np.linspace(-1, 1, nu + 1)
    v = np.concatenate([np.linspace(.07, .82, nv - 5), [.86, .885, .92, .965, 1]])            # rows gather at the rim
    A, W = np.meshgrid(a, v)
    wave = np.cos(A * math.pi * ribs)                 # +1 in the grooves at both edges of the fan
    wave = -wave if ribs % 2 == 0 else -wave
    rib = .5 + .5 * -np.cos((A + 1) * math.pi * ribs)
    r = R * W * (.62 + .38 * np.maximum(np.cos(A * math.pi * .5), 0) ** .55 + .022 * (rib - .5) * W)
    th = np.radians(A * spread)
    x, z = r * np.sin(th) * wide, -r * np.cos(th)
    y = -(dome * np.sin(np.pi * (.12 + .74 * W) ** .85) * (1 - .55 * A ** 2) + relief * rib ** .8 * np.sin(np.pi * np.minimum(W * .62, 1)) * smoothstep(W, .885, .82) + rim * smoothstep(W, .86, .895) * smoothstep(W, 1.04, .96) + lip * W ** 4)
    P = np.stack([x, y, z], -1)
    top = P.reshape(-1, 3)
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    N = unit3(np.cross(du, dv).reshape(-1, 3))
    if N[:, 1].mean() > 0:
        N = -N
    V2 = np.vstack([top, top - N * thick])
    n, c = nv, nu + 1
    f1 = [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(n - 1) for j in range(c - 1)]
    o = n * c
    loop = [j for j in range(c)] + [i * c + c - 1 for i in range(1, n)] + [(n - 1) * c + j for j in range(c - 2, -1, -1)] + [i * c for i in range(n - 2, 0, -1)]
    f2 = [tuple(q + o for q in x)[::-1] for x in f1]
    side = [(loop[i], loop[(i + 1) % len(loop)], loop[(i + 1) % len(loop)] + o, loop[i] + o) for i in range(len(loop))]
    g = Geo(V2, f1 + f2 + side, sharp=60)
    nn = g.normals()
    if (nn[:o] * N).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    ww, rr = np.tile(W.ravel(), 2), np.tile(rib.ravel(), 2)
    g.paint(cols[0]).tint(cols[1], (1 - smoothstep(rr, .05, .55)) * smoothstep(ww, 1.0, .5) * .9).tint(cols[2], smoothstep(ww, .42, .08) * .8)
    g.tint('#c9f3ee', smoothstep(np.abs(ww - .66), .075, .03) * .45).tint(cols[3], smoothstep(ww, .855, .89))
    return g.use('bone').surface('smooth', 1, .4)


def pearl(r, c, bone, mirror=False, seg=14):
    g = ball(r, seg, seg * 2 // 3).paint('#fff3ee').tint('#f3c7cf', lambda v, n: smoothstep(-n[:, 2], -.1, .9)).tint('#cfeffc', lambda v, n: smoothstep(n[:, 2], .4, 1) * .5)
    m.add(g.move(*c).use('gem').surface('smooth', 1, .2), bone, mirror=mirror)


def fin(lead, trail, side, th=.03, nu=18, nv=26, c0=TEAL3, c1=TEAL, c2=TEAL2, rays=6, tipw=.72, edge=None, taper=.85):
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




def lame(P, X, Y, prof, n=40, sq=2.5, cols=None, belly=52):
    """One ring of armour round an axis. P(t): middle, X(t), Y(t): half axes at t 0..1; prof: (t, lift, colour index)."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    rr = 1 / (np.abs(c) ** sq + np.abs(s) ** sq) ** (1 / sq)
    rows, col = [], []
    front = np.degrees(np.abs((a - 1.5 * np.pi + np.pi) % (2 * np.pi) - np.pi))          # 0 in front
    for t, lift, k in prof:
        p, x, y = P(t), X(t), Y(t)
        rows.append(p + np.outer(c * rr, x) * (1 + lift / np.linalg.norm(x)) + np.outer(s * rr, y) * (1 + lift / np.linalg.norm(y)))
        base = mix(cols[k], CREAM if k != 2 else PEARL, smoothstep(belly - front, -5, 5))
        base = mix(base, DEEP, smoothstep(front, 120, 175) * (.55 if k != 2 else 0))
        col.append(base)
    g = loft(np.array(rows), sharp=60)
    g.f += [(i * n + n - 1, i * n, (i + 1) * n, (i + 1) * n + n - 1) for i in range(len(rows) - 1)]
    if (g.normals() * (g.v - np.repeat([P(t) for t, *_ in prof], n, 0))).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    g.col[:, :3] = np.vstack(col)
    return g.use('bone').surface('smooth', 1, .3)


PROF = [(0, -.010, 0), (.0, .004, 0), (.35, .010, 0), (.66, .013, 1), (.74, .021, 2), (.90, .023, 2), (1.0, .016, 2), (1.0, -.010, 2)]
COLS = (ROSE, ROSE2, '#f0bd62')


def stud(p, d, r, bone=None, w=None):
    g = ball(r, 10, 7).paint(CORAL).tint(CORAL2, lambda v, n: smoothstep(n @ unit(d), .3, .95)).use('gem').surface('smooth', 1, .2)
    g.move(*p)
    m.add(g, bone)


# trunk: broad lames from the hips to the collar, each over the one below
edges = [.60, .685, .77, .855, .94, 1.02]
for i in range(len(edges) - 1):
    z1, z0 = edges[i + 1] + .012, edges[i]
    f_ = lambda z, k: float(np.interp(z, TRS[:, 0], TRS[:, k]))
    lean = lambda z: (f_(z + .02, 3) - f_(z - .02, 3)) / .04
    P = lambda t: V(0, f_(z1 + (z0 - z1) * t, 3), z1 + (z0 - z1) * t)
    g = lame(P, lambda t: V(f_(z1 + (z0 - z1) * t, 1), 0, 0), lambda t: V(0, f_(z1 + (z0 - z1) * t, 2), 0), PROF, 44, 2.3, COLS)
    m.add(weigh(g, ['hips', 'waist', 'chest'], 4))
# neck: three slim rings
for z0, z1 in ((1.175, 1.225), (1.225, 1.272), (1.272, 1.306)):
    f_ = lambda z, k: float(np.interp(z, TRS[:, 0], TRS[:, k]))
    P = lambda t: V(0, f_(z1 + (z0 - z1) * t, 3), z1 + (z0 - z1) * t)
    g = lame(P, lambda t: V(f_(z1 + (z0 - z1) * t, 1), 0, 0), lambda t: V(0, f_(z1 + (z0 - z1) * t, 2), 0), [(t, l * .7 if i else -.022, k) for i, (t, l, k) in enumerate(PROF)], 32, 2.2, COLS, 48)
    m.add(weigh(g, ['chest', 'neck1', 'neck2', 'head'], 4))

# tail: skin, and rings that shrink evenly to the tip
TLEN = NT * TL
rad = lambda s: .096 * (1 - s / TLEN) ** .62 + .016
zz = np.linspace(-.03, TLEN, 46)
g = tube([HIP - V(0, 0, s) for s in zz], [(rad(max(s, 0)) - .004) * (1 if s < TLEN - .001 else .8) for s in zz], sides=16, res=1, up=(0, 1, 0), sharp=180)
fr_ = np.degrees(np.arctan2(np.abs(g.v[:, 0]), -(g.v[:, 1] - HIP[1])))
g.paint(WINE).tint(CREAM2, smoothstep(62 - fr_, -8, 8))
g.skin(['hips'] + tail, 5)
m.add(g.surface('smooth', 1, .3))
s, NR = .0, 0
while s < TLEN - .05:
    L_ = max(.034, .086 * (1 - s / TLEN) ** .55 + .008)
    s1 = min(s + L_, TLEN - .015)
    P = lambda t: HIP - V(0, 0, s - .006 + (s1 - s + .008) * t)
    ax = lambda t: rad(s + (s1 - s) * t)
    k = .55 + .45 * (1 - s / TLEN)
    g = lame(P, lambda t: V(ax(t), 0, 0), lambda t: V(0, ax(t), 0), [(t, l * k, q) for t, l, q in PROF], 28 if s < 1.0 else 22, 2.7, COLS)
    b = tail[min(int((s + s1) / 2 / TL), NT - 1)]
    m.add(g, bones=[x for x in (['hips'] + tail)[max(0, tail.index(b)):tail.index(b) + 3]], power=6)
    if NR % 2 == 0 and s < 1.75:                         # a turquoise stud on each back corner
        r_ = ax(.5) * 1.02 + .010 * k
        for q in (1, -1):
            stud(P(.5) + V(q * .86 * r_, .86 * r_, 0) * .98, (q, 1, 0), .017 * k + .003, b)
    s, NR = s1, NR + 1
m.add(ball((rad(TLEN) * 1.1,) * 3, 12, 8).move(*(HIP - V(0, 0, TLEN))).paint(TEAL).use('gem').surface('smooth', 1, .2), tail[-1])

# collar: a teal gorget of scallops in front and a mantle behind; shoulder guards; vambraces
SP = V(.085, .028, 1.165)
tealsh = (TEAL2, TEAL, TEAL3, GOLD)
m.add(shell(.200, 80, .056, 5, .011, .018, 11, 6).aim(SP + V(.035, 0, -.012), (-.80, 0, .60), (.55, -.05, .85)), 'pad.L', mirror=True)
m.add(shell(.145, 80, .050, 5, .009, .016, 11, 6, cols=tealsh).aim(SP + V(-.005, 0, .016), (-.92, 0, .40), (.40, -.05, .92)), 'pad.L', mirror=True)
pearl(.022, SP + V(-.006, 0, .030), 'pad.L', True)
m.add(shell(.200, 60, .034, 5, .010, .014, 11, 6).aim(cast(V(0, 0, 1.125), (0, -1, .1))[0] + V(0, -.022, .035), (0, .50, 1), (0, -1, .5)), 'chest')
g = ball((.034, .018, .040), 18, 12).move(*(cast(V(0, 0, 1.125), (0, -1, .1))[0] + V(0, -.040, .016))).paint(TEAL).tint(TEAL2, lambda v, n: smoothstep(n[:, 2], .1, .9))
m.add(g.use('gem').surface('smooth', 1, .2), 'chest')
m.add(arm(ball((.026, .032, .032), 18, 10).move(WR + .004, 0, 0)).paint(DEEP).surface('smooth'), 'arm2.L', mirror=True)
m.add(arm(band((UA + .055, 0, 0), (WR + .012, 0, 0), .046, .034, .009, sides=28)).use('bone').surface('smooth', 1, .3), 'arm2.L', mirror=True)
m.add(arm(shell(.085, 70, .024, 5, .005, .009, 9, 5, cols=tealsh).aim((UA - .03, .040, 0), (-1, .25, 0), (0, 1, 0))), 'arm2.L', mirror=True)

# ================================================================ head

look = unit(EN * .8 + V(.06, -.55, .10))
R = .043
b = ball(R, 24, 15)
a = np.degrees(np.arccos(np.clip(b.v[:, 2] / R, -1, 1)))
b.paint('#0b7f98').tint('#3fd6d2', smoothstep(a, 36, 56)).tint('#0a1838', smoothstep(a, 31, 27)).tint('#fffaf0', smoothstep(a, 60, 64))
m.add(b.use('gem').surface('smooth', 1, .1).aim(EYE0, look), 'head', mirror=True)
m.add(ball(.010, 10, 6).paint('#ffffff').move(*(EYE0 + unit(look + V(.22, 0, .34)) * R)).use('glow:#ffffff'), 'head', mirror=True)
# lids: smooth caps, tilted to a keen look
ax_ = unit(np.cross(look, (0, 0, 1)))
ax_ = -ax_ if ax_[1] > 0 else ax_
up_ = np.cross(ax_, look)
up_ = up_ if up_[2] > 0 else -up_
rows = []
for r_ in (R + .002, R + .010):
    for j in np.linspace(0, 1, 7):
        row = []
        for t in np.linspace(-1, 1, 21):
            az, low = math.radians(100 * t), 40 - 26 * t
            el = math.radians(low + (125 - low) * j)
            row.append(EYE0 + r_ * unit(ax_ * math.sin(az) * math.cos(el * .6) + unit(look * math.cos(el) + up_ * math.sin(el)) * math.cos(az)))
        rows.append(row)
P = np.array(rows).reshape(-1, 3)
n, k = 7, 21
fc = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
g = Geo(P, fc + [tuple(x + n * k for x in q)[::-1] for q in fc] + [(j, j + n * k, j + 1 + n * k, j + 1) for j in range(k - 1)], sharp=60)
if (g.normals()[-k * 4:] * (P[-k * 4:] - EYE0)).sum() < 0:
    g.f = [q[::-1] for q in g.f]
m.add(g.paint(DEEP).tint(CREAM, np.concatenate([np.ones(n * k), np.repeat(np.linspace(1, 0, n) > .8, k)])).surface('smooth', 1, .3), 'head', mirror=True)

# face plate: pearl shell from the brow down the nose, with a gold edge and a gem on the forehead
rows, cl = [], []
for t in np.linspace(0, 1, 26):
    y = .055 - .335 * t
    w_ = np.interp(t, [0, .15, .35, .55, .8, 1], [.046, .070, .064, .032, .022, .010])
    row = []
    for u in np.linspace(-1, 1, 15):
        o = HC + V(0, y, float(np.interp(t, [0, .4, 1], [.0, -.02, -.076])))
        p, n_ = cast(o, V(math.sin(u * w_ / .085), 0, math.cos(u * w_ / .085)), far=.3)
        e = max(abs(u), abs(t * 2 - 1) ** 6)
        row.append(p + n_ * (.013 * (1 - e ** 8) + .004 + .005 * smoothstep(e, .70, .78) * (e < .97)))
        cl.append(smoothstep(e, .68, .74))
    rows.append(row)
g = loft(rows, sharp=180)
if g.normals()[:, 2].mean() < 0:
    g.f = [q[::-1] for q in g.f]
g.paint(PEARL).tint(PINK, smoothstep(-g.v[:, 1], .1, .38) * .5).tint(GOLD, np.array(cl))
m.add(g.use('bone').surface('smooth', 1, .3), 'head')
p, n_ = cast(HC + V(0, -.02, 0), (0, -.35, 1))
m.add(ball((.024, .030, .016), 18, 12).aim(p + n_ * .015, n_, (0, -1, 0)).paint(TEAL).tint(TEAL2, lambda v, n: smoothstep(n[:, 2], .3, 1)).use('gem').surface('smooth', 1, .2), 'head')

# cheek fins: two small fans on each side
finc = (TEAL2, TEAL, TEAL3, CREAM)
m.add(shell(.175, 46, .016, 5, .008, .009, 9, 5, cols=finc, rim=.004).aim(HC + V(.086, .020, -.020), (-.55, -.85, -.22), (.85, -.52, .15)), 'ear.L', mirror=True)
m.add(shell(.115, 46, .012, 4, .006, .008, 8, 5, cols=finc, rim=.003).aim(HC + V(.084, .015, -.050), (-.50, -.70, .60), (.85, -.52, .05)), 'ear.L', mirror=True)


def coral(stems, k=.016):
    """Branching coral with round tips, melted into one smooth piece. stems: (points, radii)."""
    def f(p):
        d = None
        for pts, r in stems:
            e = pipe(p, pts, r, 5)
            d = e if d is None else smin(d, e, k)
        return d
    return f


def sprout(o, d, side, L, r, forks=((.45, .6, 1), (.68, .42, -1)), bend=(0, 0, 0)):
    """A stem from o along d with side branches: (where, how long, which side)."""
    o, d, side, bend = V(*o), unit(d), unit(side), V(*bend)
    at = lambda t: o + d * L * t + bend * t * t
    out = [([at(t) for t in (0, .35, .7, 1)], [r, r * .82, r * .72, r * .80])]
    for t, l, q in forks:
        b = at(t)
        out.append(([b, b + (d * .35 + side * q * .62) * L * l * .5, b + (d * .95 + side * q * .80) * L * l], [r * .62, r * .58, r * .68]))
    return out


# the crest: five coral stems in a row from brow to nape, like the plume of a helmet
stems = []
for i, (y, z, dy, dz, L_, sx) in enumerate(((-.040, .085, -.50, 1, .19, .34), (.005, .098, -.12, 1, .27, -.34), (.050, .092, .30, 1, .295, .34), (.090, .068, .80, .85, .26, -.34), (.112, .025, 1.2, .45, .20, .34))):
    stems += sprout(HC + V(0, y, z - .02), (0, dy, dz), (sx, -dz * .8, dy * .8), L_, .0230, ((.40, .50, 1), (.62, .40, -1)) if i in (1, 2, 3) else ((.5, .45, 1),))
g = nets(coral(stems), HC + V(-.18, -.28, .02), HC + V(.18, .48, .46), .0142)
q = np.linalg.norm(g.v - (HC + V(0, .03, .02)), axis=1)
g.paint(CORAL3).tint(CORAL, smoothstep(q, .06, .14)).tint(CORAL2, smoothstep(q, .20, .31))
m.add(g.surface('smooth', 1, .3), 'head')

# ================================================================ the cape: turquoise fins, a long layer and a short one


def cape(top, wide, length, flare, n_ray, z0, r0, colr, lift, drop=0, nu=91, nv=14, th=.010):
    rows, cl, vv, uu = [], [], [], []
    for v in np.linspace(0, 1, nv):
        row = []
        for u in np.linspace(-1, 1, nu):
            a = u * math.radians(wide)
            ray = .5 + .5 * math.cos(u * math.pi * n_ray)                     # 1 on a ray
            l = length * (1 - .32 * abs(u) ** 1.6) * (1 - .085 * (1 - ray) * v)
            r = r0 + lift + flare * v ** 1.15 * (1 - .25 * abs(u)) + .012 * ray ** 3 * (1 - .4 * v) - .018 * (1 - ray) * v
            row.append((math.sin(a) * r * 1.12, .025 + math.cos(a) * r * .92, z0 - l * v * .97 + .015 * abs(u)))
            cl.append(ray); vv.append(v); uu.append(abs(u))
        rows.append(row)
    g = loft(rows, sharp=180)
    ray, v, u = np.array(cl), np.array(vv), np.array(uu)
    g.paint(colr[0]).tint(colr[1], smoothstep(v, .05, .55)).tint(colr[2], smoothstep(v, .62, .98) * .9)
    g.tint(colr[0], smoothstep(ray, .72, .95) * .75 * smoothstep(v, 1.0, .8)).tint(CREAM, smoothstep(v, .925, .955))
    g.solidify(th)
    return g


CB = ['chest', 'capeC1', 'capeC2', 'capeC3', 'capeS1.L', 'capeS2.L', 'capeS1.R', 'capeS2.R']
g = cape(0, 78, .66, .30, 9, 1.150, .115, (TEAL3, TEAL, TEAL2), .018)
g.skin(CB, 3)
m.add(g.use('cloth').surface('smooth', 1, .3))
g = cape(0, 84, .29, .15, 7, 1.165, .115, (TEAL, TEAL2, CREAM), .048, nu=71, nv=9)
g.skin(['chest', 'capeC1', 'capeS1.L', 'capeS1.R'], 3)
m.add(g.use('cloth').surface('smooth', 1, .3))
# clasp in the middle of the back: a scallop with a pearl
BP = V(0, .178, 1.155)
m.add(shell(.180, 66, .034, 5, .010, .014, 11, 6).aim(BP + V(0, .010, 0), (0, -.45, 1), (0, 1, .45)), 'chest')
g = ring(.030, .008, 24, 8).aim(BP + V(0, .028, .004), (0, 1, .35))
m.add(g.grad(GOLD, GOLD2, 'z').use('metal'), 'chest')
pearl(.025, BP + V(0, .034, .006), 'chest')

# ================================================================ lance: twisted coral (t runs along it to the point)

lp = lambda t, x=0, z=0: LO + V(x, -t, z)
TIP, FOOT, BUTT = 1.36, .15, -.34


def horn():
    n, k = 84, 20
    rings, col = [], []
    for u in np.linspace(0, 1, n):
        r = .046 * (1 - u) ** .72 + .006
        a = np.linspace(0, 2 * np.pi, k, endpoint=False)
        w = np.cos(3 * a - 2 * np.pi * 5.4 * u ** .92)
        rr = r * (1 + .17 * np.abs(w) ** .8 * np.sign(w))
        rings.append(np.stack([rr * np.cos(a), np.full(k, -(FOOT + (TIP - FOOT) * u)), rr * np.sin(a)], 1) + LO)
        c = mix(mix(CORAL, CORAL2, smoothstep(u, .15, .6)), SAND, smoothstep(u, .62, .95))
        gr = smoothstep(-w, .3, .9)[:, None] * (.8 - .35 * u)
        col.append(c * (1 - gr) + mix(CORAL3, '#f3a184', smoothstep(u, .3, .9)) * gr)
    rings.append(lp(TIP + .018)[None])
    col.append(rgb('#ffffff')[None])
    g = forge._stitch(rings, True, 180)
    cc = np.vstack(col)
    g.col[:len(cc), :3] = cc
    g.col[len(cc):, :3] = rgb(CORAL)
    return g.use('bone').surface('smooth', 1, .3)


m.add(horn(), 'lance')
stems = []
for i in range(3):                                        # three small branches at its foot, in an even turn
    a = 2 * math.pi * i / 3 + .5
    d = V(math.cos(a), 0, math.sin(a))
    stems += sprout(lp(FOOT + .06 + .075 * i) + d * .020, d * .75 + V(0, -.75, 0), np.cross(d, (0, 1, 0)), .150 - .02 * i, .0165, ((.45, .5, 1),))
g = nets(coral(stems), lp(FOOT + .40) + V(-.17, 0, -.17), lp(FOOT) + V(.17, 0, .17), .0105)
q = np.hypot(g.v[:, 0] - LO[0], g.v[:, 2] - LO[2])
m.add(g.paint(CORAL).tint(CORAL2, smoothstep(q, .05, .10)).surface('smooth', 1, .3), 'lance')
def turned(pr, cols, mat, seg=32, res=1):
    """A turned part on the lance's axis: [(t, radius)...]; cols one colour or a (from, to) pair along t."""
    g = lathe([(r, t) for t, r in pr], seg, res, sharp=50)
    if isinstance(cols, tuple):
        g.grad(cols[0], cols[1], 'z')
    else:
        g.paint(cols)
    return g.rot(90, 0, 0).move(*LO).use(mat)


pr = []
for i in range(6):
    a, b = -.11 + .22 * i / 6, -.11 + .22 * (i + 1) / 6
    pr += [(a + (b - a) * q, .0175 + .004 * math.sin(math.pi * q) ** .6) for q in (.02, .22, .5, .78, .98)]
g = turned([(-.11, 0)] + pr + [(.11, 0)], TEAL3, 'cloth', 18)
m.add(g.tint(TEAL, smoothstep(np.hypot(g.v[:, 0] - LO[0], g.v[:, 2] - LO[2]), .019, .0215)).surface('smooth', 1, .3), 'lance')
gold = lambda a, b, r: turned([(a, 0), (a, r * .8), (a + (b - a) * .25, r), (a + (b - a) * .75, r), (b, r * .8), (b, 0)], (GOLD, GOLD2), 'metal', 28, 1)
m.add(gold(-.13, -.105, .028), 'lance')
# guard: a smooth pearl cup, gold at the rim
g = turned([(.105, 0), (.105, .030), (.125, .052), (.142, .080), (.150, .104), (.146, .112), (.158, .112), (.166, .100), (.172, .070), (.176, .045), (.180, 0)], PEARL, 'bone', 40)
q = np.hypot(g.v[:, 0] - LO[0], g.v[:, 2] - LO[2])
m.add(g.tint(PINK, smoothstep(q, .085, .03) * .8).tint(GOLD, smoothstep(q, .096, .102)).surface('smooth', 1, .3), 'lance')
m.add(turned([(BUTT, 0), (BUTT, .015), (-.24, .024), (-.13, .019), (-.13, 0)], (CORAL2, CORAL), 'bone', 20, 1).surface('smooth', 1, .3), 'lance')
m.add(gold(BUTT - .012, BUTT + .016, .023), 'lance')
pearl(.027, lp(BUTT - .032), 'lance')

# ================================================================ shield: one great scallop, hinge below, a turquoise rim

g = shell(.60, 66, .085, 9, .018, .024, 15, 6, wide=.86, rim=.020, cols=(SAND, '#f6c9ae', CORAL2, TEAL))
m.add(g.aim(SO + V(0, 0, -.31), (0, 0, -1), (0, -1, 0)), 'shield')
g = shell(.235, 62, .045, 5, .012, .016, 11, 6, cols=(TEAL2, TEAL, TEAL3, GOLD)).aim(SO + V(0, -.075, -.30), (0, 0, -1), (0, -1, 0))
m.add(g, 'shield')
g = ball((.125, .034, .036), 28, 12).move(*(SO + V(0, -.040, -.318)))
m.add(g.paint(GOLD).use('metal'), 'shield')
m.add(ring(.046, .011, 28, 8).aim(SO + V(0, -.138, -.235), (0, -1, 0)).grad(GOLD, GOLD2, 'z').use('metal'), 'shield')
pearl(.040, SO + V(0, -.138, -.235), 'shield', seg=18)
m.add(tube([SO + V(-.075, .012, 0), SO + V(-.05, .058, 0), SO + V(.05, .058, 0), SO + V(.075, .012, 0)], .013, 10, 4).rot(0, 0, 0).paint(TEAL3).use('cloth').surface('smooth'), 'shield')

# ================================================================ motion: where things are -> bones

quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
Mq = lambda a: Matrix([list(r) for r in a]).to_quaternion()
HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}
mir = lambda v: V(-v[0], v[1], v[2])
PALM = {'.L': ap(WR + GX, 0, GZ), '.R': mir(ap(WR + GX, 0, GZ))}
ARM0 = {'.L': V(ca, 0, -sa), '.R': V(-ca, 0, -sa)}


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


STANCE = dict(
    hips=(0, .03, .0, 3, 0, -14), waist=(3, 0, -3), chest=(4, 0, -3), head=(15, 0, 0), spin=(0,), fly=(0,), squash=(0,),
    g=(-.36, -.10, .84), s=(.22, -1, .36), pr=(-.8, .6, -.5), opr=(0,),
    sp=(.42, -.32, .86), sn=(.62, -1, .16), su=(0, 0, 1), pl=(.8, .3, -.7), opl=(0,), wig=(0,))

# the spiral he stands on, from under the hips to the lifted tip
COIL = np.array([(-.06, -.10, .34), (-.19, -.09, .185), (-.265, .06, .108), (-.19, .235, .098), (.02, .315, .092), (.22, .23, .086), (.305, .02, .080), (.235, -.20, .074),
                 (.03, -.315, .068), (-.19, -.31, .060), (-.355, -.17, .056), (-.42, .02, .066), (-.40, .16, .125), (-.36, .20, .205), (-.345, .13, .255), (-.36, .07, .22)])


def lay(curve):
    """Walk along a curve in steps of one tail bone -> the joints."""
    c = spline(curve, 14)
    out, i, p = [c[0]], 0, c[0]
    for _ in range(NT):
        while i < len(c) - 2 and np.linalg.norm(c[i + 1] - p) < TL:
            i += 1
        a, b = c[i], c[i + 1]
        # the point on this piece exactly one bone away
        d, e = b - a, a - p
        A, B_, C_ = d @ d, 2 * d @ e, e @ e - TL * TL
        t = (-B_ + math.sqrt(max(B_ * B_ - 4 * A * C_, 0))) / (2 * A + 1e-12)
        p = a + d * t
        out.append(p)
    return np.array(out)


def lay_tail(B, c):
    H = B.at('hips', HIP)
    down = np.array(B.R['hips'] @ Vector((0, 0, -1)))
    sq = c['squash'][0]
    st = lay(np.vstack([H, H + down * .12 * (1 - .5 * sq), COIL * V(1 + .10 * sq, 1 + .10 * sq, 1) - V(0, 0, 0)]))
    w = float(np.clip(c['fly'][0], 0, 1))
    if w > 0:
        x, y = np.array(B.R['hips'] @ Vector((1, 0, 0))), np.array(B.R['hips'] @ Vector((0, 1, 0)))
        P = [H]
        for i in range(NT):
            a = i * .62 + c['wig'][0]
            k = .30 * min(1, i / 4)
            P.append(P[-1] + unit(down + (x * math.cos(a) + y * math.sin(a)) * k + V(0, 0, .10 * i / NT)) * TL)
        J = st * (1 - w) + np.array(P) * w
        for i in range(NT):
            J[i + 1] = J[i] + unit(J[i + 1] - J[i]) * TL
        J[:, 2] = np.maximum(J[:, 2], np.interp(np.arange(NT + 1), [0, NT], [.10, .045]))
    else:
        J = st
    for i, b in enumerate(tail):
        base = B.R[PAR[b]]
        a = Vector(np.array(base @ Vector((0, 0, -1))))
        B.aim(b, a.rotation_difference(Vector(unit(J[i + 1] - J[i]))) @ base)


def grip(B, q, W0, s, pole, want=None, much=0.0):
    """Bring a hand to a point of the shaft: the shaft lies across the palm, up to 45 degrees aslant."""
    sg = 1 if q == '.L' else -1
    for _ in range(3):
        sh = B.at('clav' + q, HEAD['arm1' + q]) if _ else B.at('chest', HEAD['arm1' + q])
        e = np.array(B.R['arm2' + q] @ Vector(ARM0[q])) if _ else unit(W0 - sh)
        c = np.clip(e @ s, -math.cos(math.radians(48)), math.cos(math.radians(48)))
        p = unit(e - s * (e @ s))
        f = p * math.sqrt(1 - c * c) + s * c
        if much > 0:
            f = unit(f * (1 - much) + unit(want) * much)
        R = Mq(frame3(f, s) @ frame3(ARM0[q], (0, -1, 0)).T)
        W = W0 - np.array(R @ Vector(PALM[q] - np.array(HEAD['hand' + q])))
        reach(B, q, W, pole)
    B.aim('hand' + q, R)
    return W, R


def reach(B, q, W, pole):
    B.set('clav' + q, Quaternion())
    B.two('arm1' + q, 'arm2' + q, 'hand' + q, W, pole, V(0, -1, 0))
    D = B.q['arm1' + q].copy()
    B.set('clav' + q, Quaternion().slerp(D, .18))
    B.two('arm1' + q, 'arm2' + q, 'hand' + q, W, pole, V(0, -1, 0))
    B.set('pad' + q, Quaternion().slerp(B.q['arm1' + q], .38))


def solve(c):
    """One frame of controls -> Body."""
    B = Body()
    B.set('root', Quaternion())
    B.set('spin', Quaternion())
    B.set('hips', quat(c['hips'][3:]), c['hips'][:3])
    B.set('waist', quat(c['waist']))
    B.set('chest', quat(c['chest']))
    H = quat(c['head'])
    B.aim('neck1', B.R['chest'].slerp(H, .30))
    B.aim('neck2', B.R['chest'].slerp(H, .65))
    B.aim('head', H)
    lay_tail(B, c)
    s, G = unit(c['s']), np.asarray(c['g'], float)
    grip(B, '.R', G, s, c['pr'])
    S = Mq(frame3(s, (0, 0, 1)) @ frame3((0, -1, 0), (0, 0, 1)).T)
    B.set('lance', S, tuple(G - LO))
    n, u = unit(c['sn']), c['su']
    S = Mq(frame3(n, u) @ frame3((0, -1, 0), (0, 0, 1)).T)
    C = np.asarray(c['sp'], float)
    B.set('shield', S, tuple(C - SO))
    side = np.array(S @ Vector((-1, 0, 0)))                 # the handle lies across: the fist closes round it
    grip(B, '.L', C - n * .058, -side * 1.0, c['pl'])
    for q, k, sg in (('.L', 'opl', 1), ('.R', 'opr', -1)):
        a = c[k][0] * sg
        ax = Vector((0, 1, 0))
        B.set('fg1' + q, Quaternion(ax, math.radians(-a * .55)))
        B.set('fg2' + q, Quaternion(ax, math.radians(-a * .95)))
        B.set('th1' + q, Quaternion(ax, math.radians(a * .5)))
    if c['spin'][0]:                                        # the whole knight turns round the line of his flight
        A_ = V(0, 0, float(c['axz'])) if 'axz' in c else B.at('chest', V(0, -.03, 1.0))
        q = Quaternion(Vector((0, 1, 0)), math.radians(c['spin'][0]))
        h = np.array(HEAD['spin'])
        order = list(B.q)
        Q, L_ = dict(B.q), dict(B.l)
        B.set('spin', q, tuple(A_ - np.array(q @ Vector(A_)) - h + np.array(q @ Vector(h))))
        for b in order:
            if b not in ('root', 'spin'):
                B.set(b, Q[b], tuple(L_[b]))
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



PARK = V(0, .02, .62)
FAR = [(1.6 * (i - 2), -5, 0) for i in range(5)]      # the hedge is modelled out there, away from the baked shading

SWING = [('ear' + q, .2, .68, 0, 5, .5, 'x') for q in ('.L', '.R')]
SWING += [('capeC1', .17, .70, .10, 2.5, 0, 'x'), ('capeC2', .14, .73, .12, 4, .7, 'x'), ('capeC3', .12, .75, .12, 6, 1.4, 'x')]
SWING += [(b + q, k, d, .10, r, ph, 'x') for q in ('.L', '.R') for b, k, d, r, ph in (('capeS1', .16, .70, 2.5, .3), ('capeS2', .13, .74, 5, 1.0))]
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
                lim = {'e': .85, 'c': .62}[b[0]]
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
    bad = [(f, k, round(float(x), 2)) for f, b in enumerate(bodies) for k, x in b.short.items() if x > .01]
    if bad:
        print(f'  {name}: a limb is too short at', bad[::4])
    simulate(bodies, L, loop, turns)
    for f in range(L + 1 - land, L + 1):                    # settle exactly into the first picture of idle
        e = float(smoothstep(f, L - land, L))
        for b, q in bodies[f].q.items():
            bodies[f].q[b], bodies[f].l[b] = q.slerp(ST.q[b], e), bodies[f].l[b].lerp(ST.l[b], e)
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'} | {f'fx_coral{i + 1}': dict(loc=tuple(PARK - V(*FAR[i]))) for i in range(5)})
    step = 2 if loop else 1
    out = {f: {b: dict(rot=_e(bodies[f].q[b] @ ST.q[b].inverted()), loc=tuple(bodies[f].l[b] - ST.l[b])) for b in ST.q if b != 'root'}
           for f in sorted(set(range(0, L + 1, step)) | {L})}
    for f, p in (fx(bodies) if fx else {}).items():
        out.setdefault(f, {}).update(p)
    m.clip(name, L, out, loop=loop, **ev)
    return bodies



# ================================================================ idle: he sways on his spring

IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u = math.sin(w), (1 - math.cos(w * 2)) / 2
    c['hips'] = c['hips'] + V(.020 * s, .010 * math.sin(w * 2), -.034 * u, 2 * u, 2 * s, 3 * s)
    c['chest'] = c['chest'] + V(-3 * u, -2 * s, 2 * s)
    c['head'] = c['head'] + V(2 * u, 2 * s, -5 * s)
    c['g'] = c['g'] + V(.016 * s, 0, -.022 * u)
    c['s'] = c['s'] + V(.03 * s, 0, .04 * math.sin(w * 2 - .6))
    c['sp'] = c['sp'] + V(.016 * s, 0, -.024 * u)
    return c


make('idle', IDLE, {}, breathe, loop=True)

# ================================================================ water

def strip(P, cols, al, closed=False):
    """See-through sheet. P: rows x lanes x 3; cols: rows x lanes x 3 (or one colour to a lane); al: rows x lanes (or to a lane)."""
    P = np.asarray(P, float)
    n, k = P.shape[:2]
    col = np.zeros((n, k, 4))
    col[..., :3] = np.array([rgb(c) for c in cols])[None] if isinstance(cols[0], str) else np.asarray(cols)
    col[..., 3] = np.broadcast_to(np.asarray(al, float), (n, k))
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n if closed else n - 1) for j in range(k - 1)]
    return Geo(P.reshape(-1, 3), f, col.reshape(-1, 4), 'fx', 180)


def tongue(pts, r, c0=SEA, c1=FOAM, a0=.75, a1=.95, sides=6, res=3, flat=.55):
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
    g = ball(r, 8, 6).paint(col, a)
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


def ripple(R, w, n=48, a=.95, z=0.0):
    """Flat ring on the ground with a crest of foam."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rs = np.array([R - w, R - w * .35, R, R + w * .30, R + w * .6])
    hs = np.array([0, .5, 1, .5, 0]) * w * .5
    P = np.array([[(q * math.cos(x), q * math.sin(x), z + h) for q, h in zip(rs, hs)] for x in t])
    return strip(P, (SEA, AQUA, FOAM, AQUA, SEA), (0, a * .6, a, a * .7, 0), True)


def rings_on(name, at, specs, keys):
    for i, (R, w, f0, f1, s0, s1) in enumerate(specs):
        b = fxb(f'{name}{i + 1}', at)
        m.add(ripple(R, w).move(*at), b)
        play(keys, b, (f0, 0), (f0 + 1, s0), (int(f0 + (f1 - f0) * .6), s0 + (s1 - s0) * .75), (f1, (s1, HIDDEN, s1) if False else 0))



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
        out.append(tongue([at + d * l * .08 + ax * .10 * L, at + d * l * .45 - ax * .03 * L, at + d * l * .82 + ax * back * .3, at + d * l + ax * back], [r * .5, r * (1 if i % 2 == 0 else .74), r * .65, 0], FOAM, AQUA, .98, .88, res=4, flat=.5))
        out.append(bead(at + d * (l + .10) + ax * (back + .04), r * (.5 if i % 2 == 0 else .36), FOAM if i % 4 else AQUA))
    return merge(out)


# ================================================================ attack: off the tail like a spring, a full turn behind the lance

ATT, HIT = 66, 26
A = {
    8: dict(hips=(.02, .08, -.12, -4, 0, -30), waist=(3, 0, -5), chest=(2, 0, -6), head=(10, 0, -4), squash=(.6,), g=(-.36, .10, .84), s=(.14, -1, .10), pr=(-.8, .8, -.1), sp=(.30, -.46, .84), sn=(.20, -1, .1)),
    15: dict(hips=(.02, .12, -.24, -6, 0, -36), waist=(6, 0, -6), chest=(6, 0, -8), head=(8, 0, -4), squash=(1,), g=(-.35, .20, .72), s=(.10, -1, .10), pr=(-.8, .8, .1), sp=(.28, -.46, .70), sn=(.15, -1, .1), fly=(0,)),
    18: dict(hips=(0, -.16, .10, 30, 0, -10), waist=(4, 0, 0), chest=(4, 0, 0), head=(6, 0, 0), squash=(.3,), fly=(.35,), g=(-.27, -.42, .98), s=(.05, -1, .06), sp=(.30, -.60, .98), sn=(.45, -1, 0)),
    22: dict(hips=(0, -.84, .34, 66, 0, 0), waist=(4, 0, 0), chest=(4, 0, 0), head=(12, 0, 0), squash=(0,), fly=(1,), g=(-.16, -1.52, 1.02), s=(.03, -1, .0), sp=(.27, -1.34, .98), sn=(.9, -.7, 0), wig=(-3.0,)),
    26: dict(hips=(0, -1.46, .36, 78, 0, 6), waist=(3, 0, 3), chest=(3, 0, 5), head=(14, 0, 0), fly=(1,), g=(-.09, -2.36, .97), s=(.03, -1, -.01), sp=(.29, -1.86, .92), sn=(1, -.45, 0), pr=(-1, .2, -.3), wig=(-6.0,)),
    33: dict(hips=(0, -1.58, .30, 76, 0, 6), waist=(3, 0, 3), chest=(3, 0, 5), head=(14, 0, 0), fly=(1,), g=(-.09, -2.47, .92), s=(.03, -1, -.01), sp=(.29, -1.97, .87), sn=(1, -.45, 0), pr=(-1, .2, -.3), wig=(-7.4,)),
    42: dict(hips=(0, -.90, .42, 26, 0, -4), waist=(3, 0, 0), chest=(3, 0, 0), head=(12, 0, 0), fly=(.9,), g=(-.33, -1.22, 1.20), s=(.10, -1, .30), sp=(.36, -1.20, 1.22), sn=(.5, -1, .1), wig=(-9.0,)),
    50: dict(hips=(0, -.12, .16, 2, 0, -12), fly=(.30,), squash=(0,), g=(-.36, -.22, 1.00), s=(.20, -1, .36), sp=(.42, -.42, 1.02), wig=(-10,)),
    55: dict(hips=(0, .03, -.13, 5, 0, -14), fly=(0,), squash=(.6,), g=(-.36, -.10, .72), s=(.22, -1, .28), sp=(.42, -.33, .74)),
}


def twirl(f, c):
    t = np.clip((f - 17) / 14, 0, 1)
    c['spin'] = V(-360 * (t * t * (3 - 2 * t)) % 360)
    return c


def attack_fx(bodies):
    K = {}
    hy = lambda f: float(bodies[f].l['hips'][1])
    b = fxb('gather', (0, .03, .03))                                          # water winds in under the spring
    out = []
    for i in range(5):
        a0 = 2 * math.pi * i / 5
        t = np.linspace(0, 1, 7)
        out.append(tongue([((1.08 - .50 * u) * math.cos(a0 + 1.9 * u), (1.08 - .50 * u) * math.sin(a0 + 1.9 * u) + .03, .035 + .09 * u ** 2) for u in t], [0, .035, .055, .065, .060, .045, .02], SEA, FOAM, .7, .95, res=3, flat=.6))
    m.add(merge(out), b)
    play(K, b, (3, 0), (6, 1.0, (0, 0, 40)), (10, .92, (0, 0, 130)), (14, .74, (0, 0, 240)), (17, .55, (0, 0, 340)), (19, 0, (0, 0, 390)))
    b = fxb('kick', (0, .02, .04))                                            # the splash of the leap
    m.add(crown(V(0, .02, .06), (0, 0, 1), 10, .74, .080, .42), b)
    play(K, b, (16, 0), (18, .8), (21, 1.12, (0, 0, 8)), (24, 1.2, (0, 0, 14)), (27, (.9, .45, .9), (0, 0, 17)), (29, 0, (0, 0, 18)))
    rings_on('kr', V(0, .02, .015), [(.60, .15, 16, 28, .6, 1.8), (.42, .12, 19, 33, .6, 1.8)], K)
    # broad ribbons wound round him from the point of the lance to the tail
    AX = V(0, -1.9, 1.0)
    for nm, n, turns, r1, w, c0, c1, a_ in (('twist', 3, 1.15, .56, .200, ABYSS, AQUA, .84), ('twine', 3, -1.0, .40, .065, AQUA, FOAM, .95)):
        b = fxb(nm, AX)
        out = []
        for i in range(n):
            a0 = 2 * math.pi * i / n
            P, C, Al = [], [], []
            for u in np.linspace(0, 1, 30):
                y = -3.62 + 3.0 * u
                r = .045 + r1 * smoothstep(u, 0, .62) ** .8 * (1 + .10 * u)
                a = a0 + turns * 2 * math.pi * u ** .85
                wd = w * math.sin(math.pi * min(.06 + .94 * u, 1)) ** .7 * (1 if u < 1 else 0)
                dr = V(math.cos(a), 0, math.sin(a))
                tn = V(-math.sin(a), 0, math.cos(a)) * (1 if turns > 0 else -1) * .45 + V(0, .9, 0)
                P.append([AX * V(1, 0, 1) + V(0, y, 0) + dr * (r + .03 * (1 - k * k)) + tn * wd * k for k in (-1, -.6, 0, .55, .75, 1)])
                C.append([rgb(c) for c in (FOAM, c0, SEA if c0 == ABYSS else AQUA, c1, FOAM, FOAM)])
                Al.append(np.array([.95, a_, a_, a_, .97, .97]))
            out.append(strip(P, np.array(C), np.array(Al)))
        m.add(merge(out), b)
        q = 1 if nm == 'twist' else -1
        ks = []
        for f, sc in ((18, 0), (20, (.6, .45, .6)), (22, (.85, .8, .85)), (24, 1), (26, 1), (29, 1.02), (32, (1.05, 1, 1.05)), (35, (.75, .9, .75)), (37, 0)):
            sc = sc if np.isscalar(sc) else (sc[0], sc[2], sc[1])            # the bone stands upright: its own z runs along the flight
            ks.append((f, sc, (0, -26 * q * (f - 18), 0), (0, hy(f) - hy(26), 0)))
        play(K, b, *ks)
    rnd = np.random.RandomState(3)
    for i in range(5):                                                        # drops thrown off the twist
        a = 2 * math.pi * i / 5 + .4
        d = V(math.cos(a), 0, math.sin(a))
        at = AX + d * .60 + V(0, .3 * (i - 2), 0)
        b = fxb(f'spray{i + 1}', at)
        m.add(merge([bead(at + d * .10 * j + V(0, .11 * j, 0), .045 - .010 * j, AQUA if j % 2 else FOAM) for j in range(3)]), b)
        f0 = 21 + i
        ks = [(f0, 0)]
        for q in (2, 5, 8, 11):
            ks.append((f0 + q, 1.0 if q < 8 else .75, (0, 0, 0), tuple(d * .055 * q + V(0, .03 * q, -.0045 * q * q))))
        ks.append((f0 + 14, 0, (0, 0, 0), tuple(d * .77 + V(0, .42, -.88))))
        play(K, b, *ks)
    TP = bodies[HIT].at('lance', lp(TIP)) + V(0, .02, 0)
    b = fxb('crown', TP)
    m.add(crown(TP, (0, 1, 0), 10, .66, .066, .22), b)
    play(K, b, (HIT - 1, 0), (HIT + 1, .75), (HIT + 3, 1.10, (0, 8, 0)), (HIT + 7, 1.25, (0, 16, 0), (0, -.04, -.05)), (HIT + 10, 0, (0, 22, 0), (0, -.06, -.2)))
    b = fxb('flash', TP)
    out = [ball(.13, 14, 9).paint(FOAM, .95).move(*TP).use('fx')]
    for i in range(8):
        a = 2 * math.pi * (i + .5) / 8
        d = V(math.cos(a), -.35, math.sin(a))
        out.append(tongue([TP, TP + d * .09, TP + d * (.42 if i % 2 else .27)], [0, .042, 0], FOAM, CORAL2, .95, .5, flat=1))
    m.add(merge(out), b)
    play(K, b, (HIT - 1, 0), (HIT, 1.0), (HIT + 2, 1.15, (0, 10, 0)), (HIT + 5, 0, (0, 20, 0)))
    b = fxb('shock', TP)
    m.add(ripple(.50, .13, 44).rot(90, 0, 0).move(*TP), b)
    play(K, b, (HIT, 0), (HIT + 2, .7), (HIT + 5, 1.35), (HIT + 8, 1.75), (HIT + 10, 0))
    rings_on('land', V(0, .02, .015), [(.60, .14, 53, 64, .7, 1.5)], K)
    return K


bodies_a = make('attack', ATT, A, twirl, fx=attack_fx, turns=1.5, hit=HIT)

# ================================================================ defend: the shield goes down, a hedge of coral stands up

DEF = 62
DN = dict(sp=(.10, -.56, .53), sn=(0, -1, .22), su=(0, 0, 1), pl=(.9, -.1, .3), g=(-.36, .02, .74), s=(.05, -.62, .80), pr=(-.9, .7, -.2))
D = {
    4: dict(hips=(0, .06, .04, -2, 0, -8), sp=(.26, -.50, 1.02), sn=(.2, -1, .2), g=(-.37, -.06, .92), s=(.18, -.9, .5), head=(6, 0, 0)),
    8: dict(DN, hips=(0, .02, -.20, 16, 0, 2), waist=(8, 0, 0), chest=(8, 0, 2), head=(4, 0, 0), squash=(.8,)),
    24: dict(DN, hips=(0, .02, -.21, 16, 0, 2), waist=(8, 0, 0), chest=(8, 0, 2), head=(4, 0, 0), squash=(.8,)),
    27: dict(DN, sp=(.10, -.50, .51), hips=(0, .09, -.25, 12, 0, 3), waist=(9, 0, 0), chest=(9, 0, 2), head=(12, 0, 0), squash=(1,)),
    33: dict(DN, hips=(0, .04, -.22, 15, 0, 2), waist=(8, 0, 0), chest=(8, 0, 2), head=(5, 0, 0), squash=(.8,)),
    45: dict(DN, hips=(0, .02, -.20, 16, 0, 2), waist=(8, 0, 0), chest=(8, 0, 2), head=(6, 0, 0), squash=(.8,)),
    49: dict(sp=(.28, -.44, .72), pl=(.9, 0, -.2)),
    52: dict(hips=(0, .03, .03, 1, 0, -10), squash=(0,)),
}


def hedge():
    """One coral of the hedge, about .85 m tall, spread in the XZ plane."""
    st = []
    for q, L_, tilt in ((0, .86, 0), (1, .74, .34), (-1, .74, -.34)):
        st += sprout((q * .035, 0, -.03), (tilt, 0, 1), (1, .25 * q, 0), L_, .042, ((.40, .36, 1), (.62, .30, -1)))
    g = nets(coral(st, .03), V(-.50, -.16, -.02), V(.50, .16, .98), .0290)
    return g.paint(CORAL3).tint(CORAL, smoothstep(g.v[:, 2], .02, .35)).tint(CORAL2, smoothstep(g.v[:, 2], .50, .88))


def defend_fx(bodies):
    K = {}
    tree = hedge()
    for i in range(5):
        a = math.radians(-58 + 29 * i)
        o = V(math.sin(a) * 1.12, -.06 - math.cos(a) * 1.02, 0)
        b = fxb(f'coral{i + 1}', FAR[i])
        g = tree.copy()
        if i % 2:
            g = g.scale(-1, 1, 1)
        g = g.rot(0, 0, math.degrees(a)).move(*FAR[i])
        m.add(g.use('skin').surface('smooth', 1, .4), b)
        at = ((0, 0, 0), tuple(o - PARK))
        f0 = 8 + 2 * abs(i - 2)
        q = abs(i - 2)
        play(K, b, (1, 0), (2, 0, *at), *[(t, z, *at) for t, z in ((f0, 0), (f0 + 2, (.6, .45, .6)), (f0 + 5, (1.06, 1.12, 1.06)), (f0 + 8, 1), (26, 1), (28, (1.05, .93, 1.05)), (31, (.98, 1.03, .98)), (35, 1), (45 - q, 1), (48 - q, (1, .55, 1)), (51 - q, 0), (59, 0))], (60, 0))
        b = fxb(f'root{i + 1}', o + V(0, 0, .015))
        m.add(ripple(.24, .09, 28).move(*(o + V(0, 0, .015))), b)
        play(K, b, (f0, 0), (f0 + 2, .8), (f0 + 5, 1.5), (f0 + 8, 1.9), (f0 + 10, 0))
    # a great scallop of light water arches up from the hedge and over him
    O = V(0, -.86, .04)
    b = fxb('fan', O)
    P, C, Al = [], [], []
    rs = (.06, .22, .40, .58, .76, .92, .94, .985, 1.0)
    for u in np.linspace(-1, 1, 73):
        rib = .5 + .5 * math.cos(u * math.pi * 9)
        R_ = .78 + .22 * max(math.cos(u * math.pi * .5), 0) ** .55 + .028 * rib
        row = []
        for q in rs:
            e = q * R_ * math.pi / 2 * 1.02
            row.append(O + V(u * 1.12 * math.sin(e) ** .9 * (1 - .12 * q), (1 - math.cos(e)) * .98 * (1 - .35 * u * u) - .02 * rib, math.sin(e) * 1.62 * (1 - .42 * u * u) + .03 * rib))
        P.append(row)
        ln = smoothstep(rib, .82, .95)
        C.append([mix(mix('#18a9c9', '#5fe6e0', q), FOAM, ln * .9) for q in rs[:6]] + [rgb(FOAM)] * 3)
        Al.append([.0] + [.30 + .5 * ln + .10 * q for q in rs[1:6]] + [.95] * 3)
    m.add(strip(P, np.array(C), np.array(Al)), b)
    play(K, b, (10, 0), (13, .6), (16, 1.06), (19, 1), (26, 1), (28, 1.07), (32, 1), (42, 1), (45, .7), (48, 0))
    # the shield strikes the ground
    b = fxb('slam', (0, -.72, .03))
    m.add(crown(V(0, -.72, .05), (0, 0, 1), 8, .46, .050, .26), b)
    play(K, b, (7, 0), (9, .8), (12, 1.15), (15, 1.2, (0, 0, 8)), (17, (.9, .5, .9), (0, 0, 10)), (19, 0, (0, 0, 12)))
    rings_on('set', V(0, -.3, .015), [(.80, .16, 8, 20, .6, 1.7), (.80, .16, 26, 38, .8, 1.8)], K)
    # the blow lands on the hedge
    FP = V(0, -1.26, .66)
    b = fxb('burst', FP)
    m.add(merge([ball(.11, 14, 9).paint(FOAM, .95).move(*FP).use('fx'), crown(FP, (0, -1, .25), 8, .60, .052, .20)]), b)
    play(K, b, (24, 0), (26, .8), (29, 1.15, (0, 8, 0)), (33, 1.25, (0, 14, 0)), (36, 0, (0, 18, 0)))
    b = fxb('pulse', FP)
    m.add(ripple(.45, .12, 40).aim(FP, (0, -1, .25)), b)
    play(K, b, (25, 0), (27, .8), (31, 1.6), (34, 2.0), (36, 0))
    return K


bodies_d = make('defend', DEF, D, fx=defend_fx, turns=1.5, guard=(14, 44))

# ================================================================ summon: coiled behind the shield, up like a spring, the lance raised, a landing in the surf

SUM = 54
LOW = dict(DN, hips=(0, .06, -.27, 20, 0, 4), waist=(12, 0, 0), chest=(12, 0, 2), head=(36, 0, 0), squash=(1,), g=(-.36, .0, .70), s=(-.05, -.30, .95))
U_ = {
    0: dict(LOW),
    11: dict(LOW, hips=(0, .07, -.30, 22, 0, 4), head=(30, 0, 0)),
    18: dict(hips=(0, -.04, .40, 2, 0, -6), waist=(0, 0, 0), chest=(-4, 0, 0), head=(4, 0, 0), squash=(0,), fly=(.7,), g=(-.42, -.22, 1.52), s=(-.05, -.30, 1), pr=(-1, .3, -.2), sp=(.40, -.40, 1.24), sn=(.45, -1, .1), wig=(-2,)),
    25: dict(hips=(0, -.06, .62, -4, 0, -10), waist=(-2, 0, 0), chest=(-6, 0, -4), head=(4, 0, 0), fly=(1,), g=(-.44, -.16, 1.86), s=(-.14, -.10, 1), pr=(-1, .3, -.2), sp=(.50, -.24, 1.42), sn=(.7, -1, .1), wig=(-4,)),
    33: dict(hips=(0, -.02, .20, 0, 0, -12), fly=(.45,), squash=(0,), g=(-.40, -.20, 1.30), s=(.0, -.55, .9), pr=(-1, .3, -.2), sp=(.46, -.32, 1.06), wig=(-5,)),
    38: dict(hips=(0, .04, -.17, 8, 0, -14), fly=(0,), squash=(.8,), head=(18, 0, 0), g=(-.36, -.14, .72), s=(.20, -1, .22), sp=(.40, -.36, .70), wig=(0,)),
    46: dict(hips=(0, .02, .03, 2, 0, -14), squash=(0,), head=(12, 0, 0)),
}


def summon_fx(bodies):
    K = {}
    play(K, 'fx_gather', (1, 0), (4, .9, (0, 0, 30)), (9, .85, (0, 0, 130)), (13, .65, (0, 0, 230)), (16, .5, (0, 0, 310)), (18, 0, (0, 0, 350)))
    play(K, 'fx_kick', (13, 0), (15, .8), (18, 1.15, (0, 0, 8)), (22, 1.3, (0, 0, 14)), (26, (.95, .4, .95), (0, 0, 17)), (28, 0, (0, 0, 18)), (36, 0), (38, .7), (41, 1.0, (0, 0, 8)), (45, (.9, .4, .9), (0, 0, 14)), (47, 0, (0, 0, 16)))
    play(K, 'fx_kr1', (13, 0), (15, .6), (22, 1.5), (27, 0))
    play(K, 'fx_kr2', (36, 0), (38, .7), (44, 1.7), (49, 0))
    play(K, 'fx_land1', (37, 0), (39, .6), (45, 1.3), (51, 0))
    return K


make('summon', SUM, U_, lambda f, c: breathe(0, c), fx=summon_fx, turns=1, land=10)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=18, yaw=38, pitch=8, zoom=1.27, shift=(-.055, .01)), ao=.42, ao_tint='#a3b8d8', ao_dist=.35)
