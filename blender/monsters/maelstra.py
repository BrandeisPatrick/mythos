"""Maelstra, Abyssal Leviathan: a rearing, coiled sea serpent.

The whole body hangs on one long spine curve that runs from the tail tip, round the ground coil and up to the skull.
Everything on the body (hide, scales, belly scutes, sail, light spots) is placed by its distance `s` along that curve,
and skinned by the same distance, so neighbouring loops of the coil can never pull on each other.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *


K = .82


class Serpent(Monster):
    """Monster with one more kind of skinning: ('custom', names, matrix of vertices x names)."""

    def _weights(s, g):
        if g.w[0] == 'custom':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)

    def finish(s, **kw):
        """The script is written in handy units; the monster is K times that size."""
        for g in s.parts:
            g.v = g.v * K
        s.bones = {n: (h * K, t * K, p) for n, (h, t, p) in s.bones.items()}
        super().finish(**kw)


m = Serpent('maelstra', 'Maelstra, Abyssal Leviathan', attribute='WATER', type='Sea Serpent', level=7,
            atk=2500, defense=2400, accent='#2fe6e0',
            lore='The tide does not turn by the moon, sailors say, but by the slow breathing of Maelstra. '
                 'She opens her crown of fins only once for each ship: first as a sunrise, then as a grave.')

NAVY, DEEP, TEAL, AQUA, PALE = '#12295e', '#0a1536', '#138a9c', '#3fd0c4', '#d9f7ec'
CORAL, PINK, VIOLET, PLUM = '#ff5f7c', '#ff9fb0', '#6b34c4', '#33145f'
NACRE, NACRE_D, IVORY = '#f6eef6', '#a78fcb', '#fff4dc'
GLOW, CORE = '#22e9f2', '#c4ffff'
rs_ = np.random.RandomState(7)
col3 = lambda c: rgb(c) if isinstance(c, str) else np.asarray(c, float)


def mix(a, b, t):
    """Like the kit's mix, but either colour may also be an array with one colour per vertex."""
    t = np.asarray(t, float)
    t = t[..., None] if t.ndim else t
    return col3(a) * (1 - t) + col3(b) * t


unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


# ---------------------------------------------------------------- the spine curve
# x, y, z, radius sideways, radius up, dorsal hint. From the tail tip to the skull.
def _o(x, y, k=.28):  # on the ground: back up, tipped a little inwards so that the pale belly edge shows outside
    r = math.hypot(x, y)
    return (-k * x / r, -k * y / r, 1)


CTRL = [
    (1.50, 1.22, 1.72, .045, .05, (.35, 1, .1)),
    (1.64, 1.16, 1.32, .075, .08, (.4, 1, .1)),
    (1.66, 1.00, .90, .105, .11, (.6, .9, .3)),
    (1.55, .74, .50, .135, .14, (.5, .5, .8)),
    (1.38, .36, .22, .165, .17, _o(1.3, .4)),
    (1.16, -.12, .18, .195, .195, _o(1.1, -.1)),
    (.85, -.60, .21, .225, .22, _o(.85, -.6)),
    (.36, -.95, .245, .255, .245, _o(.36, -.95)),
    (-.24, -1.02, .27, .28, .27, _o(-.24, -1)),
    (-.76, -.74, .295, .305, .295, _o(-.76, -.74)),
    (-1.03, -.22, .315, .325, .315, _o(-1, -.2)),
    (-.98, .36, .33, .335, .325, _o(-.95, .35)),
    (-.62, .82, .36, .34, .33, _o(-.6, .8, .2)),
    (-.05, .98, .46, .34, .325, (0, 0, 1)),
    (.42, .74, .63, .33, .315, (0, .1, 1)),
    (.52, .28, .87, .32, .30, (.1, .4, 1)),
    (.33, -.08, 1.15, .315, .29, (.1, .8, .6)),
    (.08, -.16, 1.48, .375, .30, (0, 1, .2)),
    (.0, -.04, 1.82, .345, .275, (0, 1, 0)),
    (.0, .06, 2.14, .245, .235, (0, 1, .1)),
    (.0, .01, 2.43, .215, .22, (0, 1, .4)),
    (.0, -.20, 2.64, .20, .20, (0, .7, .8)),
]


def _smooth(a, sig):
    k = np.arange(-4 * sig, 4 * sig + 1)
    w = np.exp(-.5 * (k / sig) ** 2)
    n = len(k) // 2
    pad = np.vstack([2 * a[0] - a[n:0:-1], a, 2 * a[-1] - a[-2:-n - 2:-1]])
    return np.stack([np.convolve(pad[:, i], w / w.sum(), 'valid') for i in range(a.shape[1])], 1)


class Curve:
    """The spine as arrays over arc length s, with frames: T towards the head, N the back, B the creature's left."""

    def __init__(c, ctrl, ds=.02):
        raw = spline(np.array([(*q[:5], *q[5]) for q in ctrl], float), 24)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(raw[:, :3], axis=0), axis=1))])
        g = np.linspace(0, d[-1], int(d[-1] / ds) + 1)
        a = _smooth(np.stack([np.interp(g, d, raw[:, i]) for i in range(8)], 1), 6)
        c.P = a[:, :3]
        c.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c.P, axis=0), axis=1))])
        c.L = c.s[-1]
        c.R = a[:, 3:5]
        c.T = unit(np.gradient(c.P, axis=0))
        c.N = unit(a[:, 5:] - c.T * np.sum(a[:, 5:] * c.T, 1, keepdims=True))
        c.B = np.cross(c.N, c.T)

    def at(c, name, s):
        a = getattr(c, name)
        v = np.stack([np.interp(s, c.s, a[:, i]) for i in range(a.shape[1])], -1)
        return unit(v) if name in 'TNB' else v

    def skin(c, s, a, off=0.0):
        """Points on the hide at arc s and angle a (degrees, 90 = back, -90 = belly) and their outward normals."""
        s, a = np.broadcast_arrays(np.asarray(s, float), np.radians(np.asarray(a, float)))
        ca, sa = np.cos(a), np.sin(a)
        r, P, N, B = c.at('R', s), c.at('P', s), c.at('N', s), c.at('B', s)
        k = 1 + .07 * np.maximum(sa, 0) ** 6 - .09 * np.maximum(-sa, 0) ** 4 + .05 * np.abs(np.sin(2 * a)) ** 2
        n = unit(B * (ca / r[..., 0])[..., None] + N * (sa / r[..., 1])[..., None])
        p = P + B * (ca * r[..., 0] * k)[..., None] + N * (sa * r[..., 1] * k)[..., None]
        return p + n * np.asarray(off)[..., None], n


C = Curve(CTRL)
near = lambda x, y, z: C.s[np.argmin(np.linalg.norm(C.P - (x, y, z), axis=1))]
S_TAIL = near(1.38, .36, .22)       # where the tail leaves the ground
S_RISE = near(-.05, .98, .46)       # where the body starts to climb
S_ARM = near(.03, -.12, 1.62)       # the shoulders

# ---------------------------------------------------------------- skeleton
NT, NC, NN = 6, 11, 11
m.bone('root', (0, 0, 0), (0, 0, .25))
EDGE = np.concatenate([np.linspace(0, S_TAIL, NT + 1)[:-1], np.linspace(S_TAIL, S_RISE, NC + 1)[:-1],
                       np.linspace(S_RISE, C.L, NN + 1)])
J = C.at('P', EDGE)
SPINE = [f'tail{i}' for i in range(NT, 0, -1)] + [f'coil{i + 1}' for i in range(NC)] + [f'neck{i + 1}' for i in range(NN)]
# Coil bones all hang on the root: the ground loop stays put whatever the rest does.
for i in range(NC):
    m.bone(f'coil{i + 1}', J[NT + i], J[NT + i + 1], 'root')
# Tail bones run outwards from the coil to the fluke; neck bones run up to the skull.
for i in range(NT):
    m.bone(f'tail{i + 1}', J[NT - i], J[NT - i - 1], f'tail{i}' if i else 'coil1')
for i in range(NN):
    m.bone(f'neck{i + 1}', J[NT + NC + i], J[NT + NC + i + 1], f'neck{i}' if i else 'root')
NECK = [f'neck{i + 1}' for i in range(NN)]
CHAIN = SPINE + ['head']


def spine_w(s):
    """Quadratic B-spline weights along the chain: three neighbouring bones at most, never another loop."""
    s = np.asarray(s, float).ravel()
    k = np.interp(s, EDGE, np.arange(len(EDGE))) - .5   # bone i is centred on k = i
    w = np.zeros((len(s), len(CHAIN)))
    for i in range(len(CHAIN)):
        d = np.abs(k - i)
        w[:, i] = np.where(d < .5, .75 - d * d, np.where(d < 1.5, .5 * (1.5 - d) ** 2, 0))
    w[:, 0] += np.maximum(1 - w.sum(1), 0) * (k < 1)
    return w / w.sum(1, keepdims=True)


def on_spine(g, s):
    w = spine_w(s)
    use = np.nonzero(w.max(0) > 0)[0]
    g.w = ('custom', [CHAIN[i] for i in use], w[:, use])
    return g


# Head space: skull joint at the origin, facing -Y, level; hs() and hp() put it on the end of the neck.
HS, PITCH, HEAD = 1.2, 16, C.P[-1] + np.array([0, .02, .0])
_hr = np.array(Euler((math.radians(PITCH), 0, 0)).to_matrix())
hp = lambda p: (np.asarray(p, float) * HS) @ _hr.T + HEAD
hs = lambda g: g.scale(HS).rot(PITCH).move(*HEAD)
hv = lambda v: np.asarray(v, float) @ _hr.T

m.bone('head', hp((0, 0, 0)), hp((0, -.5, .05)), NECK[-1])
HINGE = np.array((0, .05, -.09))
JAW0 = 15   # the jaw is modelled shut and hangs this far open at rest
_jr = np.array(Euler((math.radians(JAW0), 0, 0)).to_matrix())
jp = lambda p: (np.asarray(p, float) - HINGE) @ _jr.T + HINGE
jaw_g = lambda g: g.warp(jp)
m.bone('jaw', hp(HINGE), hp(jp((0, -.78, -.12))), 'head')

# Frill: one centre rib and FR ribs a side, two bones each, in between them ribs that share two neighbours.
FC = np.array((0, .13, -.01))
FR = [(66, .80), (40, .93), (14, .96), (-12, .88), (-38, .72)]     # angle above the horizontal, length
BACK = 34


def rib_path(ang, length, back=BACK, n=9):
    a, b = math.radians(ang), math.radians(back)
    rad = np.array((math.cos(a), 0, math.sin(a)))
    t = np.linspace(0, 1, n)[:, None]
    root = FC + rad * (.17, 0, .17)
    return root + length * (rad * (math.cos(b) * t + .10 * t ** 2) + np.array((0, 1, 0)) * (math.sin(b) * t - .22 * t ** 2))


RIBS = [(90, .74)] + FR
FRILL = []
for i, (a, l) in enumerate(RIBS):
    p = hp(rib_path(a, l))
    FRILL.append(m.chain(f'frill{i}_', [p[0], p[4], p[-1]], 'head', '.L' if i else ''))

# Fore-fins
SH = C.at('P', S_ARM)
ARM = [np.array(q, float) for q in ((.28, -.15, 1.66), (.68, -.04, 1.40), (1.04, -.36, 1.50))]
m.chain('arm', ARM, NECK[np.searchsorted(EDGE, S_ARM) - NT - NC - 1], '.L')
W = ARM[2]
m.bone('hand.L', W, W + (.1, -.06, .12), 'arm2.L')
FING = [np.array(q, float) for q in ((.02, -.10, .92), (.44, -.02, .94), (.82, .06, .60), (.92, .12, .10), (.66, .14, -.38))]
for i, q in enumerate(FING):
    m.bone(f'fin{i + 1}.L', W, W + q, 'hand.L')

# Barbels, from the corners of the snout
BARB = np.array([(.09, -.74, -.02), (.22, -.76, -.05), (.36, -.66, -.20), (.48, -.46, -.36), (.62, -.24, -.36), (.76, -.10, -.18)])
m.chain('barb', hp(BARB[[0, 2, 3, 5]]), 'head', '.L')
m.bone('tongue', hp((0, -.02, -.12)), hp((0, -.42, -.12)), 'jaw')

# Fluke at the tail tip
TIP, TD = C.P[0], -C.T[0]
TS = unit(np.cross(TD, (.25, -1, 0)))
m.bone('flukeA', TIP, TIP + unit(TD + TS) * .5, f'tail{NT}')
m.bone('flukeB', TIP, TIP + unit(TD - TS) * .5, f'tail{NT}')
m.mirror_bones()

# ---------------------------------------------------------------- body parts


def merge(items, mat='skin', sharp=40):
    """Many small (verts, faces, colours) pieces -> one Geo."""
    v, f, c, n = [], [], [], 0
    for a, q, k in items:
        v.append(a)
        f += [tuple(i + n for i in x) for x in q]
        c.append(k)
        n += len(a)
    c = np.vstack(c)
    return Geo(np.vstack(v), f, np.hstack([c, np.ones((len(c), 1))]) if c.shape[1] == 3 else c, mat, sharp)


def sheet(P, thick=.012):
    """Thin closed skin over a grid of points [n, k, 3]. Vertices: the front grid, then the back grid."""
    n, k = P.shape[:2]
    g = Geo(P.reshape(-1, 3), [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)
                               for i in range(n - 1) for j in range(k - 1)])
    nn = g.normals() * thick / 2
    q, f = n * k, list(g.f)
    f += [tuple(i + q for i in x[::-1]) for x in g.f]
    rim = [j for j in range(k)] + [i * k + k - 1 for i in range(1, n)] + [(n - 1) * k + j for j in range(k - 2, -1, -1)] \
        + [i * k for i in range(n - 2, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        f.append((b, a, a + q, b + q))
    return Geo(np.vstack([g.v + nn, g.v - nn]), f, sharp=180)


# The hide under the scales
NS = 14
SG = np.concatenate([np.arange(0, S_TAIL, .09), np.arange(S_TAIL, S_RISE, .13), np.arange(S_RISE, C.L, .09), [C.L]])
AN = np.linspace(-180, 180, NS, endpoint=False)
rings = [C.skin(np.full(NS, s), AN)[0] for s in SG]
hide = forge._stitch([C.P[:1] + C.T[0] * -.03, *rings], True, 180)
ss = np.concatenate([[0], np.repeat(SG, NS), [C.L]])
aa = np.concatenate([[0], np.tile(AN, len(SG)), [0]])
hide.paint(DEEP).tint(TEAL, smoothstep(-np.sin(np.radians(aa)), -.35, .35) * .75)
hide.tint(AQUA, smoothstep(-np.sin(np.radians(aa)), .5, .8) * .6)
m.add(on_spine(hide, ss))


def scales():
    out, sv = [], []
    row, s = 0, .12
    while s < C.L - .02:
        r = C.at('R', s).mean()
        w = min(.055 + .30 * r, .135)
        half = 104                                          # degrees of hide covered either side of the back
        n = max(3, int(round(2 * math.radians(half) * r * 1.02 / w)))
        ln = w * 1.62
        for j in range(n):
            a = 90 + (j + .5 * (row % 2) - (n - 1) / 2 - .25) * 2 * half / n
            q, nr = C.skin(s, a)
            d = -C.at('T', s)
            d = unit(d - nr * d.dot(nr))
            e = np.cross(d, nr)
            back = math.sin(math.radians(a))
            big = 1 + .12 * back
            wi, l = w * .62 * big * 2 * math.radians(half) * r / (n * w), ln * big
            up = lambda t: nr * (.004 + .045 * t * l / .2)
            v = np.array([q - e * wi * .62 + up(0), q + e * wi * .62 + up(0),
                          q - e * wi + d * l * .45 + up(.45), q + e * wi + d * l * .45 + up(.45),
                          q + d * l + up(1), q + nr * .022, q + d * l * .5 + up(.5) + nr * (.10 * w + .008)])
            f = [(0, 5, 6, 2), (5, 1, 3, 6), (2, 6, 4), (6, 3, 4), (1, 0, 2, 3), (3, 2, 4)]
            band = .5 + .5 * math.sin(s * 2 * math.pi / .92 + .5 * abs(j - (n - 1) / 2))
            dark = smoothstep(back, -.1, .75) * .8 + .2 * band
            base = mix(TEAL, NAVY, np.clip(dark, 0, 1))
            tip = mix(AQUA, '#2f6fc0', np.clip(dark * 1.05, 0, 1))
            c = np.array([base * .55, base * .55, base * .9, base * .9, tip, base * .7, base * .5 + tip * .5])
            out.append((v, f, c))
            sv += [s] * 7
        s += ln * .60
        row += 1
    # Faces must look outwards.
    g = merge(out, 'skin', 28)
    m.add(on_spine(g, np.array(sv)))
    print('scales', len(out), 'tris', len(out) * 9)


def scutes():
    """Overlapping belly plates, each a shallow V whose free edge points to the tail."""
    out, sv, k = [], [], 0
    s = .30
    while s < C.L + .01:
        r = C.at('R', s).mean()
        ln = .06 + .30 * r
        A = np.linspace(-62, 62, 9 if s > S_RISE else 7)
        x = np.abs(A) / 62
        rows = []
        for t, off in ((-.75, .012), (.0, .030), (.62, .046), (1.0, .046), (.97, .006)):
            st = s - ln * .5 * t - ln * .42 * (1 - x ** 1.5) * max(t, 0)
            p, _ = C.skin(np.clip(st, 0, C.L), -90 + A * (1 - .05 * (t > .9)), off * (r / .25 * .5 + .5) * (1 - .55 * x ** 3))
            rows.append((p, st, t))
        v = np.vstack([p for p, _, _ in rows])
        n = len(A)
        f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(4) for j in range(n - 1)]
        c = []
        for (p, st, t), sh in zip(rows, (.35, .72, 1, 1.0, .45)):
            col = mix(mix(TEAL, PALE, sh), TEAL, smoothstep(x, .72, 1.0) * .75)
            c.append(col * (1 if t < .9 else 1.05))
        out.append((v, f, np.clip(np.vstack(c), 0, 1)))
        sv += [np.concatenate([st for _, st, _ in rows])]
        s += ln * .98
        k += 1
    g = merge(out, 'skin', 50)
    g.f = [q[::-1] for q in g.f] if _inward(g) else g.f
    m.add(on_spine(g, np.concatenate(sv)))
    print('scutes', k)


def _inward(g):
    n = g.normals()
    i = np.argmin(g.v[:, 1])
    return n[i, 1] > 0


scales()
scutes()


# Lights along the flanks: a big one and small ones, set in dark rims on the seam between scales and scutes
def spots():
    out, sv, rim, rv = [], [], [], []
    s, k = 1.0, 0
    a8 = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    while s < C.L - .35:
        r = C.at('R', s).mean()
        rad = (.058 if k % 3 == 0 else .034) * (r / .3) ** .6
        for side in (1, -1):
            a = -21 if side > 0 else -159
            q, nr = C.skin(s, a, .038)
            d = C.at('T', s)
            e = np.cross(d, nr)
            circ = lambda k_, h: q + (np.outer(np.cos(a8), d) * 1.6 + np.outer(np.sin(a8), e)) * rad * k_ + nr * h
            f = [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12) for i in range(6)]
            v = np.vstack([circ(1, -.02), circ(.72, .022), [q + nr * .034]])
            out.append((v, f, np.vstack([np.tile(rgb('#0fa9c9'), (6, 1)), np.tile(rgb(GLOW), (6, 1)), [rgb(CORE)]])))
            sv += [s] * 13
            v = np.vstack([circ(1.7, -.045), circ(1.25, .012)])
            f = [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(6, 12))]
            rim.append((v, f, np.tile(rgb(NAVY), (12, 1))))
            rv += [s] * 12
        s += .19
        k += 1
    for o, v, mat in ((out, sv, 'glow:' + GLOW), (rim, rv, 'skin')):
        g = merge(o, mat, 60)
        m.add(on_spine(g, np.array(v)))


spots()


# Dorsal sail
def sail_h(s):
    """Height of the sail along the body: tall on the raised back, low on the ground loop, up again on the tail."""
    pts = [(.25, .10), (.9, .20), (S_TAIL, .17), (S_TAIL + 1.5, .13), (S_RISE - 1.2, .15), (S_RISE, .22),
           (S_RISE + 1.0, .42), (S_ARM, .52), (C.L - .62, .36), (C.L - .40, .20)]
    return np.interp(s, [p[0] for p in pts], [p[1] for p in pts])


def sail():
    st = [.25]
    while st[-1] < C.L - .42:
        st.append(st[-1] + .10 + .16 * sail_h(st[-1]) / .4)
    st = np.array(st)
    U = np.linspace(0, 1, 4)
    base, ax = [], []
    for s in st:
        q, nr = C.skin(s, 90)
        d = unit(C.at('N', s) * .80 - C.at('T', s) * .60)
        base.append(q - nr * .03)
        ax.append(d)
    pt = lambda i, u: base[i] + ax[i] * (sail_h(st[i]) + .03) * u - C.at('T', st[i]) * .22 * sail_h(st[i]) * u ** 2
    rows, sv, uu = [], [], []
    for i in range(len(st) - 1):
        for t in (0, .5):
            sc = 1 - .26 * math.sin(math.pi * t)
            rows.append([pt(i, u * .86 * sc) * (1 - t) + pt(i + 1, u * .86 * sc) * t for u in U])
            sv += [st[i] * (1 - t) + st[i + 1] * t] * len(U)
            uu += list(U)
    rows.append([pt(len(st) - 1, u * .86) for u in U])
    sv += [st[-1]] * len(U)
    uu += list(U)
    g = sheet(np.array(rows), .012)
    uu, sv = np.tile(uu, 2), np.tile(sv, 2)
    g.col[:, :3] = mix(mix(VIOLET, CORAL, smoothstep(uu, .1, .75)), PINK, smoothstep(uu, .7, 1))
    m.add(on_spine(g, sv))
    out, sp = [], []
    for i, s in enumerate(st):
        us = (0, .5, 1.0)
        h = sail_h(s)
        T, B = C.at('T', s), C.at('B', s)
        v, c = [], []
        for u in us[:2]:
            r = (.017 + .018 * h) * (1 - .55 * u)
            for a in range(5):
                an = 2 * math.pi * a / 5
                v.append(pt(i, u) + (T * math.cos(an) + B * math.sin(an)) * r)
                c.append(mix(PLUM, CORAL, u))
        v.append(pt(i, 1.06))
        c.append(rgb(IVORY))
        f = [(j, (j + 1) % 5, 5 + (j + 1) % 5, 5 + j) for j in range(5)] + [(5 + j, 5 + (j + 1) % 5, 10) for j in range(5)]
        out.append((np.array(v), f, np.array(c)))
        sp += [s] * 11
    m.add(on_spine(merge(out, 'bone', 60), np.array(sp)))
    print('sail spines', len(st))


sail()


# ---------------------------------------------------------------- tail fluke
def fan(paths, weights, scallop=.22, cross=4, res=6, thick=.014, reach=.9, sag=None):
    """Skin over ribs given as point lists. weights: per rib a list of {bone: w} for u = 0..1 steps. Returns Geo, u, t."""
    U = np.linspace(0, 1, res + 1)
    P = []
    for p in paths:
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        P.append(lambda u, p=p, d=d: np.stack([np.interp(u * d[-1], d, p[:, k]) for k in range(3)], -1))
    names = sorted({b for w in weights for b in w(0.0)} | {b for w in weights for b in w(1.0)})
    rows, W, uu, tt = [], [], [], []
    n = len(paths)
    for i in range(n - 1):
        for t in (np.linspace(0, 1, cross, endpoint=False) if i < n - 2 else np.linspace(0, 1, cross + 1)):
            u = U * reach * (1 - scallop * math.sin(math.pi * t))
            q = P[i](u) * (1 - t) + P[i + 1](u) * t
            if sag is not None:
                q = q + np.outer(np.sin(math.pi * t) * u, sag)
            rows.append(q)
            for x in u:
                a, b = weights[i](x), weights[i + 1](x)
                W.append([a.get(k, 0) * (1 - t) + b.get(k, 0) * t for k in names])
            uu += list(U)
            tt += [i + t] * len(U)
    g = sheet(np.array(rows), thick)
    g.w = ('custom', names, np.tile(np.array(W), (2, 1)))
    return g, np.tile(uu, 2), np.tile(tt, 2)


def rib(path, r, weight, sides=6, c0=PLUM, c1=IVORY, mat='bone'):
    """A tapering spine whose skin weights are weight(u)."""
    n = len(path)
    u = np.linspace(0, 1, n)
    g = tube(path, [r * (1 - .72 * x) for x in u[:-1]] + [0], sides=sides, res=1, cap='flat', sharp=60)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    # Project every vertex on the path to find its u.
    q = np.argmin(np.linalg.norm(g.v[:, None] - path[None], axis=2), axis=1)
    uv = d[q] / d[-1]
    names = sorted(set(weight(0.0)) | set(weight(1.0)) | set(weight(.5)))
    g.w = ('custom', names, np.array([[weight(x).get(k, 0) for k in names] for x in uv]))
    g.col[:, :3] = mix(mix(c0, CORAL, smoothstep(uv, 0, .6)), c1, smoothstep(uv, .7, .95))
    return g.use(mat)


def fluke():
    ang = [-78, -55, -32, -10, 10, 32, 55, 78]
    ln = [.80, .74, .60, .44, .44, .60, .74, .80]
    paths, ws = [], []
    for a, l in zip(ang, ln):
        t = np.linspace(0, 1, 7)[:, None]
        r = math.radians(a)
        d = TD * math.cos(r) + TS * math.sin(r)
        paths.append(TIP - TD * .05 + l * (d * t + TD * (.30 * abs(math.sin(r))) * t ** 2) - np.array((0, 1, 0)) * .10 * t ** 2 * l)
        f = smoothstep(math.sin(r), -.5, .5)
        ws.append(lambda u, f=float(f): {f'tail{NT}': (1 - min(u * 2.2, 1)), 'flukeA': min(u * 2.2, 1) * f,
                                         'flukeB': min(u * 2.2, 1) * (1 - f)})
    g, u, t = fan(paths, ws, scallop=.20, cross=3)
    g.col[:, :3] = mix(mix(TEAL, VIOLET, smoothstep(u, .05, .4)), CORAL, smoothstep(u, .45, .95))
    m.add(g)
    for p, w in zip(paths, ws):
        m.add(rib(p, .026, w, sides=5))


fluke()

# ---------------------------------------------------------------- frill
def frill():
    def wt(i, side):
        a, b = FRILL[i]
        if side < 0 and i:
            a, b = forge._flip(a), forge._flip(b)
        return lambda u: {a: float(1 - smoothstep(u, .25, .7)), b: float(smoothstep(u, .25, .7)), 'head': 0.0}

    def half(w1, w2):
        def f(u):
            x, y = w1(u), w2(u)
            return {k: .5 * (x.get(k, 0) + y.get(k, 0)) for k in set(x) | set(y)}
        return f
    # Ribs from the bottom right, over the crown, to the bottom left, with a shorter one between each pair.
    seq = [(i, -1) for i in range(len(RIBS) - 1, 0, -1)] + [(0, 1)] + [(i, 1) for i in range(1, len(RIBS))]
    paths, ws, main = [], [], []
    for k, (i, sd) in enumerate(seq):
        a, l = RIBS[i]
        ang = a if sd > 0 else 180 - a
        paths.append(hp(rib_path(ang, l)))
        ws.append(wt(i, sd))
        main.append(True)
        if k < len(seq) - 1:
            j, s2 = seq[k + 1]
            a2 = RIBS[j][0] if s2 > 0 else 180 - RIBS[j][0]
            paths.append(hp(rib_path((ang + a2) / 2, (l + RIBS[j][1]) / 2 * .90)))
            ws.append(half(wt(i, sd), wt(j, s2)))
            main.append(False)
    g, u, t = fan(paths, ws, scallop=.13, cross=3, res=7, reach=.90)
    stripe = .5 + .5 * np.cos(2 * np.pi * t)
    c = mix(PLUM, VIOLET, smoothstep(u, .05, .35))
    c = c * (1 - smoothstep(u, .35, .75)[:, None]) + rgb(CORAL) * smoothstep(u, .35, .75)[:, None]
    c = c * (1 - (smoothstep(u, .78, 1) * .8)[:, None]) + rgb('#ffc2b0') * (smoothstep(u, .78, 1) * .8)[:, None]
    g.col[:, :3] = c * (.78 + .22 * stripe)[:, None]
    m.add(g)
    for p, w, big in zip(paths, ws, main):
        m.add(rib(p, .034 if big else .022, w, sides=6 if big else 5))


frill()

# ---------------------------------------------------------------- head
#        y     top   roof          brow          socket       cheek         lip            gum           palate
SKULL = [(.24, .13, (.08, .125), (.14, .08), (.17, .03), (.185, -.03), (.15, -.12), (.10, -.13), -.13),
         (.08, .21, (.10, .20), (.18, .15), (.21, .08), (.255, .00), (.215, -.10), (.16, -.10), -.10),
         (-.08, .235, (.10, .23), (.20, .175), (.20, .10), (.262, .01), (.23, -.085), (.18, -.07), -.05),
         (-.20, .205, (.095, .20), (.195, .155), (.140, .09), (.235, .015), (.215, -.070), (.17, -.050), -.03),
         (-.32, .15, (.072, .15), (.140, .115), (.108, .07), (.172, .012), (.172, -.055), (.14, -.035), -.02),
         (-.46, .100, (.046, .098), (.082, .072), (.088, .042), (.122, -.002), (.130, -.045), (.105, -.030), -.015),
         (-.60, .078, (.038, .076), (.068, .055), (.076, .028), (.098, -.006), (.106, -.046), (.082, -.034), -.018),
         (-.73, .098, (.040, .092), (.078, .062), (.080, .022), (.094, -.016), (.098, -.058), (.07, -.046), -.03),
         (-.83, .070, (.030, .062), (.056, .036), (.062, .00), (.068, -.035), (.064, -.086), (.045, -.07), -.055),
         (-.91, -.035, (.012, -.040), (.020, -.050), (.024, -.065), (.024, -.085), (.022, -.125), (.012, -.12), -.12)]
#        y    rim out       side          corner       bottom  rim in      floor
JAW = [(.12, (.19, -.13), (.20, -.17), (.12, -.235), -.245, (.15, -.13), -.15),
       (-.08, (.215, -.10), (.215, -.165), (.12, -.225), -.235, (.17, -.10), -.16),
       (-.25, (.19, -.085), (.19, -.145), (.10, -.195), -.205, (.15, -.085), -.14),
       (-.42, (.140, -.070), (.143, -.120), (.075, -.160), -.172, (.105, -.070), -.12),
       (-.58, (.110, -.062), (.115, -.107), (.065, -.145), -.158, (.080, -.062), -.11),
       (-.74, (.100, -.062), (.108, -.118), (.070, -.175), -.200, (.070, -.062), -.11),
       (-.86, (.078, -.045), (.084, -.105), (.054, -.170), -.190, (.052, -.050), -.10),
       (-.93, (.028, -.040), (.032, -.075), (.020, -.115), -.125, (.016, -.045), -.07)]


def sections(tab, res=3):
    """Rows of (y, half outline) -> dense rings of a left-right symmetric solid."""
    rows = []
    for q in tab:
        y, h = q[0], [(0, p) if np.isscalar(p) else p for p in q[1:]]
        rows.append([(x, y, z) for x, z in h] + [(-x, y, z) for x, z in h[-2:0:-1]])
    a = np.array(rows)
    d = np.stack([spline(a[:, j], res) for j in range(a.shape[1])], 1)
    return forge._stitch(list(d), True, 24)


def skull_at(y, u):
    """A point on the left of the skull and its outward normal; u counts along the half outline (0 top ... 7 palate)."""
    tab = [[(0, p) if np.isscalar(p) else p for p in q[1:]] for q in SKULL]

    def pt(y, u):
        h = np.array([[np.interp(-y, [-q[0] for q in SKULL], [t[k][c] for t in tab]) for c in (0, 1)] for k in range(8)])
        return np.array((np.interp(u, range(8), h[:, 0]), y, np.interp(u, range(8), h[:, 1])))
    p = pt(y, u)
    return p, unit(np.cross(pt(y, u + .2) - pt(y, u - .2), pt(y - .02, u) - pt(y + .02, u)))


def cones(rows):
    """Needle teeth from (root, middle, tip, radius)."""
    out, a5 = [], np.linspace(0, 2 * np.pi, 5, endpoint=False)
    for b, p1, p2, r in rows:
        t = unit(p2 - b)
        x = unit(np.cross(t, (0, 1, .01)))
        y = np.cross(t, x)
        rg = lambda c, q: c + np.outer(np.cos(a5) * q, x) + np.outer(np.sin(a5) * q, y)
        f = [(q, (q + 1) % 5, 5 + (q + 1) % 5, 5 + q) for q in range(5)] + [(5 + q, 5 + (q + 1) % 5, 10) for q in range(5)]
        out.append((np.vstack([rg(b, r), rg(p1, r * .62), [p2]]), f,
                    np.vstack([np.tile(rgb('#e6c08e'), (5, 1)), np.tile(rgb(IVORY), (5, 1)), [rgb('#ffffff')]])))
    return merge(out, 'bone', 60)


def head():
    g = sections(SKULL)
    v, n = g.v, g.normals()
    g.paint(NAVY)
    g.tint(TEAL, smoothstep(-v[:, 2], -.10, .03) * .9)
    g.tint('#2f6fc0', smoothstep(n[:, 2], .7, .95) * .5)
    g.tint(AQUA, smoothstep(-v[:, 2], .015, .06) * smoothstep(-v[:, 1], -.05, .2) * .55)
    g.tint('#050a1e', np.exp(-((np.abs(v[:, 0]) - .14) ** 2 / .004 + (v[:, 1] + .25) ** 2 / .010 + (v[:, 2] - .085) ** 2 / .0022)))
    g.tint('#8e1746', smoothstep(-n[:, 2], .3, .6) * (np.abs(v[:, 0]) < .2) * (v[:, 2] < -.0) * (v[:, 1] < .1))
    m.add(hs(g), 'head')
    j = sections([(q[0], q[6], q[5], q[1], q[2], q[3], q[4]) for q in JAW])
    v, n = j.v, j.normals()
    j.paint(TEAL).tint(PALE, smoothstep(-v[:, 2], .13, .18)).tint(NAVY, smoothstep(v[:, 2], -.13, -.08) * .8)
    j.tint('#8e1746', smoothstep(n[:, 2], .3, .6) * (np.abs(v[:, 0]) < .16) * (v[:, 2] < -.075))
    m.add(hs(jaw_g(j)), 'jaw')
    # Throat: a dark lining behind the tongue so an open mouth is never hollow.
    m.add(hs(ball((.17, .10, .10), 12, 8).move(0, .06, -.09).paint('#4a0c34')), 'head')
    t = tube([(0, .0, -.14), (0, -.2, -.115), (0, -.38, -.12), (0, -.56, -.095)], [(.075, .03), (.07, .025), (.05, .02), (0, 0)],
             sides=8, res=3).grad('#c22a5e', '#ff8fa0', 'y', -.1, -.5)
    m.add(hs(jaw_g(t)), 'tongue')

    lip = lambda tab, k, y: np.array([np.interp(-y, [-q[0] for q in tab], [q[k][i] for q in tab]) for i in (0, 1)])
    # Lips: a hard rim that the teeth grow from
    for tab, k, bn, c0 in ((SKULL, 6, 'head', NAVY), (JAW, 1, 'jaw', NAVY)):
        ys = np.linspace(-.86 if bn == 'head' else -.90, .04, 9)
        pts = np.array([(lip(tab, k, y)[0] * .97, y, lip(tab, k, y)[1]) for y in ys])
        t = tube(pts, [.014, .017, .017, .017, .018, .020, .022, .022, .010], sides=5, res=1, sharp=70).paint(mix(c0, TEAL, .35))
        m.add(hs(t if bn == 'head' else jaw_g(t)), bn, mirror=True)
    # Needle teeth: short rows, and a few viperfish fangs that stand outside the lips when the mouth is shut
    up, lo = [], []
    for i, y in enumerate(np.linspace(-.80, -.10, 12)):
        for sd in (1, -1):
            x, z = lip(SKULL, 6, y)
            h = .058 * {0: 1.5, 2: 1.9, 5: 1.5}.get(i, 1 if i % 2 else .8)
            b = np.array((x * .90 * sd, y, z - .004))
            up.append((b, b + (.012 * sd, -.006, -h * .55), b + (.004 * sd, .014, -h), .012 + .07 * h))
    for i, y in enumerate(np.linspace(-.89, -.14, 12)):
        for sd in (1, -1):
            x, z = lip(JAW, 1, y)
            h = .052 * {0: 2.3, 2: 3.0, 4: 1.7}.get(i, 1 if i % 2 else .8)
            out = .022 if h > .1 else .004
            b = np.array((x * .95 * sd, y, z - .006))
            lo.append((b, b + ((.010 + out) * sd, -.012, h * .55), b + ((out + .006) * sd, .022, h), .011 + .07 * h))
    m.add(hs(cones(up)), 'head')
    m.add(hs(jaw_g(cones(lo))), 'jaw')

    # Eyes: burning almonds deep under the brow, with a slit
    eye = ball((.036, .074, .036), 14, 8).warp(lambda v: v + np.stack([0 * v[:, 0], 0 * v[:, 0], v[:, 1] * -.42], 1))
    place = lambda g: g.rot(0, 0, 20).move(.136, -.268, .090)
    c = eye.v.copy()
    eye.paint(GLOW).tint(CORE, np.exp(-((c[:, 1] + .012) ** 2 / .0009 + (c[:, 2] - .002) ** 2 / .0005)))
    m.add(hs(place(eye.use('glow:' + GLOW))), 'head', mirror=True)
    slit = ball((.006, .004, .026), 6, 4).move(.036, -.012, .004)
    m.add(hs(place(slit.paint('#04101f').use('gem'))), 'head', mirror=True)

    # Nacre brow blades, from beside the snout, over the eye, to a spike behind the skull
    sec = [(1, 0), (.35, .8), (-.6, .7), (-1, 0), (-.5, -.6), (.6, -.55)]
    b = tube([(.045, -.50, .108), (.105, -.37, .132), (.165, -.25, .150), (.225, -.10, .190), (.30, .08, .27), (.42, .26, .39)],
             [(.010, .010), (.036, .024), (.056, .030), (.060, .034), (.040, .026), (0, 0)], section=sec, res=3, sharp=35)
    m.add(hs(nacre(b)), 'head', mirror=True)
    # Snout ridge: overlapping plates, the last one with a horn on the nose
    for (y, z, w, l, tl) in ((-.72, .108, .070, .17, 8), (-.57, .092, .078, .19, -4), (-.42, .128, .098, .20, -16),
                             (-.27, .186, .125, .23, -22), (-.10, .245, .150, .27, -6)):
        p = plate([(-w * .5, -l * .1), (-w * .32, l * .42), (0, l * .55), (w * .32, l * .42), (w * .5, -l * .1), (0, -l * .55)],
                  thick=.016, bulge=.026, rings=2)
        m.add(hs(nacre(p.aim((0, y, z), (0, 1, -math.tan(math.radians(tl))), (0, 0, 1)))), 'head')
    m.add(hs(nacre(leaf(.15, .055, .035, .012, tip=.25, seg=4).aim((0, -.70, .115), (0, .75, 1), (0, -1, 0)))), 'head')
    # Abyss pearl on the brow
    m.add(hs(ball((.030, .044, .026), 10, 6).move(0, -.250, .232).paint(GLOW).grad(CORE, GLOW, 'z', .262, .235).use('glow:' + GLOW)), 'head')
    # Gill covers: three nacre blades sweeping back from the hinge of the jaw
    for (o, d, l, w) in (((.225, -.12, .035), (.62, .80, .30), .34, .13), ((.235, -.11, -.035), (.70, .85, -.05), .36, .14),
                         ((.215, -.08, -.10), (.60, .80, -.42), .30, .12)):
        lf = leaf(l, w, .03, .03, tip=.35, seg=5)
        m.add(hs(nacre(lf.aim(o, d, (.8, -.75, .2)))), 'head', mirror=True)
    # Scales over the cheeks and temples
    out = []
    for y, us in ((-.30, (4.2, 5.2)), (-.22, (4.0, 4.8)), (-.15, (3.3, 4.3, 5.2)), (-.07, (2.9, 3.8, 4.8)), (.01, (3.3, 4.3, 5.2)),
                  (.02, (1.0, 1.9)), (.09, (1.4, 2.4))):
        for u in us:
            q, nr = skull_at(y, u)
            nr = nr if nr @ q > 0 else -nr
            for sd in (1, -1):
                f = np.array((sd, 1, 1))
                out.append(kite(q * f, unit((0, 1, -.12)), nr * f, .050, .115, NAVY if u < 4 else TEAL, '#2f6fc0' if u < 4 else AQUA, .10, sd))
    m.add(hs(merge(out, 'skin', 28)), 'head')
    # Nostrils
    m.add(hs(ball((.008, .020, .010), 8, 4).move(.066, -.80, .030).paint('#050a1c')), 'head', mirror=True)
    # Chin spikes
    for y, l in ((-.80, .20), (-.64, .15), (-.48, .12)):
        lf = leaf(l, .08, .02, .015, tip=.3, seg=4).grad(TEAL, CORAL).use('skin')
        m.add(hs(jaw_g(lf.aim((0, y, -.16), (0, .75, -1), (1, 0, 0)))), 'jaw')

    # Horns: a swept stem that opens into three prongs, like a trident
    def horn(pts, r, c0, c1, axis, l0, l1, sides=7):
        return tube(pts, r, sides=sides, res=3, sharp=50).grad(c0, c1, axis, l0, l1).use('bone')
    A, D = np.array((.13, .04, .19)), unit((.42, .62, .66))
    E = unit(np.array((.8, -.1, -.45)) - D * D.dot((.8, -.1, -.45)))
    F = np.array((.40, .40, .56))
    k0 = float(A @ D)
    m.add(hs(horn([A, A + (.09, .09, .12), F - D * .16, F], [.066, .054, .044, .040], '#4a3a86', NACRE, tuple(D), k0, k0 + .45)), 'head', mirror=True)
    up_ = np.array((-.02, -.10, .10))
    m.add(hs(horn([F - D * .05, F + D * .20, F + D * .42 + up_ * .5, F + D * .60 + up_ * 1.4], [.040, .036, .026, 0], NACRE, '#ffffff', tuple(D), .5, 1)), 'head', mirror=True)
    for sg in (1, -1):
        e = E * sg
        m.add(hs(horn([F - D * .04, F + e * .10 + D * .01, F + e * .155 + D * .13, F + e * .150 + D * .28 + up_ * .4, F + e * .125 + D * .43 + up_],
                      [.034, .034, .031, .022, 0], NACRE, '#ffffff', tuple(D), .5, 1, 6)), 'head', mirror=True)
    for o, d, r in ((F - D * .07, D, .050), (A + (.055, .055, .08), (.45, .5, .7), .066)):
        m.add(hs(ring(r, .016, 10, 5).aim(o, d).paint('#ffcf6b').use('metal')), 'head', mirror=True)

    # Barbels: thin whips with a lure of light at the tip
    r = np.interp(np.linspace(0, 1, len(BARB)), [0, 1], [.017, .006]) * HS
    b = tube(hp(BARB), r, sides=5, res=3).grad(VIOLET, PINK, 'y', hp(BARB[1])[1], hp(BARB[-1])[1])
    m.add(b, bones=['head', 'barb1.L', 'barb2.L', 'barb3.L'], power=4, mirror=True)
    m.add(ball(np.array((.022, .030, .022)) * HS, 8, 6).move(*hp(BARB[-1])).paint(GLOW).use('glow:' + GLOW), 'barb3.L', mirror=True)


def kite(q, d, nr, wi, l, c0, c1, tilt=.2, flip=1):
    """One pointed, ridged scale at q, pointing along d, with outward normal nr. -> verts, faces, colours."""
    d = unit(d - nr * nr.dot(d))
    e = np.cross(d, nr)
    up = lambda t: nr * (.004 + tilt * t * l)
    v = np.array([q - e * wi * .62 + up(0), q + e * wi * .62 + up(0), q - e * wi + d * l * .45 + up(.45),
                  q + e * wi + d * l * .45 + up(.45), q + d * l + up(1), q + nr * .022,
                  q + d * l * .5 + up(.5) + nr * (.16 * wi + .008)])
    f = [(0, 5, 6, 2), (5, 1, 3, 6), (2, 6, 4), (6, 3, 4), (1, 0, 2, 3), (3, 2, 4)]
    a, b = col3(c0), col3(c1)
    return v, f, np.array([a * .55, a * .55, a * .9, a * .9, b, a * .7, a * .5 + b * .5])


def nacre(g):
    """Mother of pearl: lilac in the hollows, white on the crests, a breath of aqua and pink."""
    w = .5 + .5 * np.sin(g.v @ np.array([17, 23, 19]))
    g.col[:, :3] = mix(mix('#cfe9f2', '#f7d5e4', w), '#ffffff', .35)
    lo_, hi_ = g.v[:, 1].min(), g.v[:, 1].max()
    g.tint(NACRE_D, smoothstep(g.v[:, 1], lo_ + (hi_ - lo_) * .35, hi_) * .75)
    return g.use('bone')


head()


# Nape plates: nacre, overlapping from the back of the skull down the neck
def nape():
    for i, (s, w, l, bn) in enumerate(((C.L + .05, .33, .40, 'head'), (C.L - .14, .33, .38, 0), (C.L - .34, .34, .38, 0),
                                       (C.L - .53, .33, .38, 0), (C.L - .72, .28, .36, 0))):
        q, nr = C.skin(min(s, C.L), 90, .040)
        T = C.at('T', min(s, C.L))
        q = q + T * (s - min(s, C.L))
        p = plate([(-w * .5, l * .15), (-w * .36, l * .5), (0, l * .55), (w * .36, l * .5), (w * .5, l * .15), (w * .22, -l * .28), (0, -l * .62), (-w * .22, -l * .28)],
                  thick=.02, bulge=.03, rings=3).bend_z(.23)
        p.aim(q, unit(T - nr * .16), nr)
        p.col[:, :3] = mix('#ffffff', NACRE_D, smoothstep((p.v - q) @ -T, -.12, .22))
        m.add(p.use('bone'), 'head') if bn else m.add(on_spine(p.use('bone'), np.full(len(p.v), s)))


nape()


# ---------------------------------------------------------------- fore-fins
def forefin():
    shoulder = NECK[np.searchsorted(EDGE, S_ARM) - NT - NC - 1]
    a, b, w = ARM
    arm = tube([a - (.10, -.04, -.01), a + (.06, .0, -.03), a * .5 + b * .5, b, b * .55 + w * .45 + (0, 0, .015), w, w + (.05, -.03, .06)],
               [(.15, .14), (.165, .15), (.125, .118), (.092, .09), (.108, .10), (.070, .07), (.045, .05)], sides=12, res=4)
    arm.paint(TEAL).tint(NAVY, lambda v, n: smoothstep(n[:, 1] + .5 * n[:, 2], -.1, .7)).tint(PALE, lambda v, n: smoothstep(-n[:, 2] - n[:, 1] * .3, .5, .9) * .6)
    m.add(arm, bones=[shoulder, 'arm1.L', 'arm2.L', 'hand.L'], power=5, mirror=True)
    # Scales down the outside of the arm
    for (p0, p1, bn, n, wd) in ((a, b, 'arm1.L', 4, .17), (b, w, 'arm2.L', 5, .14)):
        d = unit(p1 - p0)
        out = unit(np.array((.25, .55, .8)) - d * d.dot((.25, .55, .8)))
        side = np.cross(d, out)
        for i in range(n):
            t = i / n
            for j in (-1, 0, 1):
                nn = unit(out + side * j * .85)
                o = p0 + (p1 - p0) * (t + .04 + (.06 if j else 0)) + nn * (.115 - .035 * t if bn[3] == '1' else .082 - .022 * t)
                lf = leaf(wd * 1.35, wd, .02, .018, tip=.4, seg=4, sharp=30).grad(NAVY, AQUA if j else '#2f6fc0')
                m.add(lf.aim(o, d + nn * .16, nn), bn, mirror=True)
    # Shoulder armour: three nacre plates
    for i, (o, l, wd) in enumerate((((.32, -.11, 1.86), .40, .38), ((.42, -.09, 1.78), .37, .33), ((.52, -.07, 1.68), .32, .27))):
        lf = plate([(-wd * .5, 0), (-wd * .4, l * .35), (0, l), (wd * .4, l * .35), (wd * .5, 0), (0, -l * .22)], .022, .055, rings=3)
        lf.aim(o, (.75, .12, -.42 - .12 * i), (.45, -.25, .85))
        c = (lf.v - np.array(o)) @ unit((.75, .12, -.5))
        lf.col[:, :3] = mix('#ffffff', NACRE_D, smoothstep(c, l * .2, l))
        m.add(lf.use('bone'), 'arm1.L', mirror=True)
    # Elbow spike
    m.add(leaf(.30, .11, .03, .03, tip=.3, seg=5).aim(b - (.0, .02, .0), (.25, .8, -.35), (0, 0, 1)).grad(NACRE_D, IVORY, 'y').use('bone'), 'arm2.L', mirror=True)
    # Fingers and web, and the trailing web back to the elbow
    paths, ws = [], []
    for i, q in enumerate(FING):
        t = np.linspace(0, 1, 8)[:, None]
        paths.append(W + q * t + np.array((.04, .10, 0)) * (t - t * t) + np.array((0, -.10, 0)) * t ** 3)
        ws.append(lambda u, k=i + 1: {'hand.L': float(1 - smoothstep(u, .0, .25)), f'fin{k}.L': float(smoothstep(u, .0, .25)), 'arm2.L': 0.0})
    e = b + (.02, .04, -.02)
    t = np.linspace(0, 1, 8)[:, None]
    paths.append(W + (e - W) * t + np.array((.10, .02, -.16)) * (t - t * t) * 1.6)
    ws.append(lambda u: {'hand.L': float(1 - smoothstep(u, .0, .3)), 'arm2.L': float(smoothstep(u, .0, .3)), 'fin5.L': 0.0})
    g, u, t = fan(paths, ws, scallop=.20, cross=4, res=6, reach=.90, sag=np.array((0, .05, 0)))
    st = .5 + .5 * np.cos(2 * np.pi * t)
    g.col[:, :3] = mix(mix(PLUM, VIOLET, smoothstep(u, 0, .3)), CORAL, smoothstep(u, .35, .8)) * (.78 + .22 * st)[:, None]
    g.tint('#ffc2b0', smoothstep(u, .8, 1) * .75)
    m.add(g, mirror=True)
    for i, (p, w_) in enumerate(zip(paths[:-1], ws)):
        m.add(rib(p, .034, w_, sides=6), mirror=True)
    # Two hooked claws at the wrist
    for d, l in (((-.35, -1, .1), .20), ((.0, -1, -.45), .18)):
        d = unit(d)
        o = W + d * .02
        c = tube([o, o + d * l * .5 + (0, 0, .015), o + d * l + (0, 0, -.05)], [.034, .024, 0], sides=6, res=3).grad(CORAL, IVORY, 'y', o[1], o[1] - l)
        m.add(c.use('bone'), 'hand.L', mirror=True)


forefin()

# ---------------------------------------------------------------- clips (placeholder)
m.clip('idle', 80, {}, loop=True)
m.clip('attack', 70, {}, hit=30)
m.clip('defend', 60, {}, guard=(12, 44))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=32, yaw=35, pitch=6))
