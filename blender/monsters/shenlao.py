"""Shenlao, Storm Coil Dragon: a wingless sky dragon that swims in loops above the ground.

How it is built
* One long path runs from the skull to the tail tip. Hide, scales, scutes and mane are placed by their distance `s`
  along it and skinned by the same distance, so a loop can never pull on its neighbour.
* The spine bones are not chained to each other: they all hang on `body`. Every clip works out where the whole path is
  (a pose is a path; the wave travels along it) and lays the bones on it, so the body keeps its length in any coil.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *


K = .87


class SkyDragon(Monster):
    """Monster with one more kind of skinning: ('custom', names, matrix of vertices x names)."""

    def _basis(s, b, key):
        return super()._basis(b, (key[0], tuple(np.asarray(key[1], float) * K), key[2]))

    def finish(s, **kw):
        """The script is written in handy units; the monster is K times that size."""
        for g in s.parts:
            g.v, g.p0 = g.v * K, g._p0() * K
        s.bones = {n: (h * K, t * K, p) for n, (h, t, p) in s.bones.items()}
        super().finish(**kw)

    def _weights(s, g):
        if g.w[0] == 'custom':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)


m = SkyDragon('shenlao', 'Shenlao, Storm Coil Dragon', deck='Dragon', attribute='WIND', type='Dragon', level=6,
              atk=2400, defense=2000, accent='#ffe14d', range='ranged',
              lore='Farmers beat their drums for rain and Shenlao beats back. Whatever the pearl in its claw has '
                   'counted, one spark for every dry field, falls in a single stroke.')

HIDE_D, HIDE, HIDE_L, ROSE, PEARL = '#5c0814', '#a81420', '#cc2a28', '#e4583c', '#ffd9a8'     # crimson: the main colour of the Dragon deck
JADE_D, JADE, JADE_L = '#063a30', '#0f7d57', '#3cc48a'                                       # his accent
CRIM_D, CRIM, RED, FLAME, GOLDEN = '#5e0a1c', '#b3142b', '#ea3a2c', '#ff8a2b', '#ffd45e'
GOLD_D, GOLD, GOLD_L = '#8a5210', '#eeb02c', '#ffe08a'
CREAM, TAN, IVORY = '#fff1d2', '#d59a5c', '#fff6e0'
INK, SLATE, SKY, WHITE = '#26315e', '#7488ba', '#c3d6f0', '#ffffff'
BOLT, EDGE_V, NIGHT = '#ffe14d', '#6a5cff', '#2a2550'

unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
col3 = lambda c: rgb(c) if isinstance(c, str) else np.asarray(c, float)


def mix(a, b, t):
    """Like the kit's mix, but either colour may also be an array with one colour per vertex."""
    t = np.asarray(t, float)
    t = t[..., None] if t.ndim else t
    return col3(a) * (1 - t) + col3(b) * t


def ramp(stops, t):
    """Colours along t from [(position, colour), ...]."""
    x, c = [q[0] for q in stops], np.array([col3(q[1]) for q in stops])
    return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)


bell = lambda x, c, w: np.exp(-((np.asarray(x, float) - c) / w) ** 2)


# ---------------------------------------------------------------- the path of the body
# x, y, z, radius sideways, radius up, which way the back points. From the skull to the tail tip.
CTRL = [
    (.00, -1.30, 2.66, .150, .155, (0, .35, 1)),
    (.03, -1.03, 2.80, .158, .165, (0, .4, 1)),
    (.09, -.73, 2.79, .172, .180, (0, .8, .8)),
    (.14, -.50, 2.52, .190, .195, (0, 1, .35)),
    (.08, -.45, 2.12, .215, .215, (0, 1, 0)),
    (-.04, -.53, 1.71, .245, .235, (0, 1, -.1)),
    (-.26, -.60, 1.29, .245, .240, (.1, .95, -.4)),
    (-.63, -.50, .95, .245, .242, (0, .75, -.75)),
    (-1.10, -.24, .84, .245, .242, (-.25, .5, -.9)),
    (-1.54, .10, 1.07, .242, .240, (-.8, .3, -.45)),
    (-1.72, .40, 1.58, .238, .236, (-1, .15, .1)),
    (-1.49, .66, 2.06, .232, .230, (-.7, .05, .7)),
    (-.98, .88, 2.24, .225, .222, (-.1, 0, 1)),
    (-.42, 1.10, 2.02, .215, .212, (.25, 0, 1)),
    (.12, 1.24, 1.58, .204, .202, (.4, 0, 1)),
    (.66, 1.26, 1.18, .190, .188, (.2, -.05, 1)),
    (1.20, 1.14, 1.04, .172, .172, (-.25, -.15, 1)),
    (1.64, .98, 1.30, .150, .150, (-.8, -.25, .6)),
    (1.84, .94, 1.78, .126, .126, (-1, -.35, .1)),
    (1.76, 1.08, 2.18, .102, .102, (-.9, -.45, -.3)),
    (1.57, 1.22, 2.48, .080, .082, (-.8, -.5, -.3)),
    (1.50, 1.28, 2.74, .060, .062, (-.9, -.4, 0)),
    (1.60, 1.24, 2.96, .042, .044, (-1, -.3, .2)),
]


def _smooth(a, sig):
    k = np.arange(-4 * sig, 4 * sig + 1)
    w = np.exp(-.5 * (k / sig) ** 2)
    n = len(k) // 2
    pad = np.vstack([2 * a[0] - a[n:0:-1], a, 2 * a[-1] - a[-2:-n - 2:-1]])
    return np.stack([np.convolve(pad[:, i], w / w.sum(), 'valid') for i in range(a.shape[1])], 1)


def dense(rows, ds=.02, sig=6):
    """Control rows -> smooth samples about ds apart, all columns together."""
    raw = spline(np.array(rows, float), 24)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(raw[:, :3], axis=0), axis=1))])
    g = np.linspace(0, d[-1], int(d[-1] / ds) + 1)
    return _smooth(np.stack([np.interp(g, d, raw[:, i]) for i in range(raw.shape[1])], 1), sig)


arclen = lambda P: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


class Path:
    """Points with frames by arc length s. T points to the head, N out of the back, B to the creature's left."""

    def __init__(c, P, H, R=None):
        c.P, c.s, c.R = P, arclen(P), R
        c.L = c.s[-1]
        c.T = -unit(np.gradient(P, axis=0))
        c.N = unit(H - c.T * np.sum(H * c.T, 1, keepdims=True))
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
        k = 1 + .10 * np.maximum(sa, 0) ** 8 - .08 * np.maximum(-sa, 0) ** 4
        n = unit(B * (ca / r[..., 0])[..., None] + N * (sa / r[..., 1])[..., None])
        p = P + B * (ca * r[..., 0] * k)[..., None] + N * (sa * r[..., 1] * k)[..., None]
        return p + n * np.asarray(off)[..., None], n


_d = dense([(*q[:5], *q[5]) for q in CTRL])
C = Path(_d[:, :3], _d[:, 5:], _d[:, 3:5])
near = lambda x, y, z: C.s[np.argmin(np.linalg.norm(C.P - (x, y, z), axis=1))]
S_ARM, S_LEG, S_COLLAR = near(-.02, -.52, 1.75), near(.40, 1.26, 1.38), near(.05, -.47, 2.02)
print(f'body {C.L:.2f} m, arms at {S_ARM:.2f}, legs at {S_LEG:.2f}, collar at {S_COLLAR:.2f}')

# ---------------------------------------------------------------- skeleton
NS = 24
EDGE = np.linspace(0, C.L, NS + 1)
MID = (EDGE[1:] + EDGE[:-1]) / 2
J = C.at('P', EDGE)
SP = [f'sp{i + 1}' for i in range(NS)]
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, .3, 1.5), (0, .3, 1.8), 'root')
for i, n in enumerate(SP):
    m.bone(n, J[i], J[i + 1], 'body')
at_s = lambda s: SP[int(np.clip(np.searchsorted(EDGE, s, 'right') - 1, 0, NS - 1))]
CHAIN = ['head'] + SP


def spine_w(s):
    """Quadratic B-spline weights along the body: three neighbouring bones at most, never another loop."""
    s = np.asarray(s, float).ravel()
    k = np.interp(s, EDGE, np.arange(NS + 1)) + .5      # sp(i) is centred on k = i, the head on k = 0
    w = np.zeros((len(s), NS + 1))
    for i in range(NS + 1):
        d = np.abs(k - i)
        w[:, i] = np.where(d < .5, .75 - d * d, np.where(d < 1.5, .5 * (1.5 - d) ** 2, 0))
    return w / w.sum(1, keepdims=True)


def custom(g, W, names):
    use = np.nonzero(W.max(0) > 0)[0]
    g.w = ('custom', [names[i] for i in use], W[:, use])
    return g


on_spine = lambda g, s: custom(g, spine_w(s), CHAIN)

# Head space: skull joint at the origin, facing -Y, level. hs() and hp() put it on the end of the neck.
HS, PITCH, HEAD = 1.22, 9, C.P[0] + np.array([0, .02, .0])
_hr = np.array(Euler((math.radians(PITCH), 0, 0)).to_matrix())
hp = lambda p: (np.asarray(p, float) * HS) @ _hr.T + HEAD
hs = lambda g: g.scale(HS).rot(PITCH).move(*HEAD)
hv = lambda v: np.asarray(v, float) @ _hr.T
HINGE, JAW0 = np.array((0, -.02, -.062)), 21      # the jaw is modelled shut and hangs this far open at rest
_jr = np.array(Euler((math.radians(JAW0), 0, 0)).to_matrix())
jp = lambda p: (np.asarray(p, float) - HINGE) @ _jr.T + HINGE
jaw_g = lambda g: g.warp(jp)
m.bone('head', hp((0, 0, 0)), hp((0, -.5, .05)), 'body')
m.bone('jaw', hp(HINGE), hp(jp((0, -.6, -.09))), 'head')
m.bone('tongue', hp(jp((0, -.12, -.07))), hp(jp((0, -.45, -.06))), 'jaw')

WHISK = np.array([(.092, -.630, .040), (.20, -.715, .075), (.37, -.735, .030), (.54, -.630, -.060), (.70, -.450, -.060),
                  (.85, -.290, .060), (.96, -.210, .210), (1.05, -.20, .370)])
_wk = spline(WHISK, 10)
_wk = np.stack([np.interp(np.linspace(0, 1, 6), arclen(_wk) / arclen(_wk)[-1], _wk[:, i]) for i in range(3)], 1)
for sd, x in (('.L', 1), ('.R', -1)):
    f = np.array((x, 1, 1))
    m.chain('whisk', hp(_wk * f), 'head', sd)
    m.bone('ear' + sd, hp(np.array((.150, .010, .100)) * f), hp(np.array((.34, .06, .16)) * f), 'head')
    m.bone('brow' + sd, hp(np.array((.170, -.17, .19)) * f), hp(np.array((.27, -.06, .30)) * f), 'head')
    m.chain('crest', hp(np.array([(.10, .04, .15), (.20, .24, .28), (.28, .46, .36)]) * f), 'head', sd)
    m.chain('ruff', hp(np.array([(.15, .03, -.03), (.27, .20, -.08), (.38, .40, -.12)]) * f), 'head', sd)
    m.bone('tuft' + sd, hp(jp(np.array((.120, -.20, -.13)) * f)), hp(jp(np.array((.17, -.10, -.32)) * f)), 'jaw')
m.chain('beard', hp(jp(np.array([(0, -.56, -.13), (0, -.57, -.26), (0, -.53, -.38), (0, -.45, -.50)]))), 'jaw')


# ---------------------------------------------------------------- small parts, merged into big ones
def merge(items, mat='skin', sharp=40):
    """Many small (verts, faces, colours, ...) pieces -> one Geo."""
    v, f, c, n = [], [], [], 0
    for a, q, k, *_ in items:
        v.append(a)
        f += [tuple(i + n for i in x) for x in q]
        c.append(k)
        n += len(a)
    c = np.vstack(c)
    return Geo(np.vstack(v), f, np.hstack([c, np.ones((len(c), 1))]) if c.shape[1] == 3 else c, mat, sharp)


def count(fn, *a):
    n = len(m.parts)
    r = fn(*a)
    print(f'  {fn.__name__:16s} {sum(len(q) - 2 for p in m.parts[n:] for q in p.f):6d} tris')
    return r


owner = lambda items: np.repeat(np.arange(len(items)), [len(q[0]) for q in items])


def clean(g):
    """Drop the doubled faces that decimation sometimes leaves behind."""
    me = forge._to_mesh(g)
    me.validate()
    return forge._from_mesh(me, g)


def outward(v, f):
    """Turn a closed piece's faces outwards."""
    vol = 0
    for q in f:
        for j in range(1, len(q) - 1):
            vol += np.dot(v[q[0]], np.cross(v[q[j]], v[q[j + 1]]))
    return [q[::-1] for q in f] if vol < 0 else f


# A scale: a gold rim round a smooth crimson shield. Points are (across, along), along = 1 at the free tip.
_OUT9 = np.array([(-.40, -.22), (-.51, .12), (-.50, .44), (-.32, .78), (0, 1.0), (.32, .78), (.50, .44), (.51, .12), (.40, -.22)])
_OUT7 = np.array([(-.42, -.22), (-.52, .24), (-.38, .70), (0, 1.0), (.38, .70), (.52, .24), (.42, -.22)])


def scale(q, nr, d, w, l, base, tip, rim=GOLD, lift=.15, dome=.10, lite=False):
    """One overlapping scale at q: nr outwards, d towards its free tip. 25 triangles, or 19 for a lite one.
    The shield is closed at its root: seen between the two scales above it, an open root is a dark notch."""
    d = unit(d - nr * np.dot(d, nr))
    e = np.cross(d, nr)
    o = _OUT7 if lite else _OUT9
    i = np.column_stack([o[:, 0] * .76, np.where(o[:, 1] < 0, o[:, 1], .30 + (o[:, 1] - .30) * .74)])
    n = len(o)
    up = lambda b: lift * l * np.clip(b + .2, 0, None) ** 1.3 + .003
    pt = lambda p, h: q + np.outer(p[:, 0] * w, e) + np.outer(p[:, 1] * l, d) + np.outer(up(p[:, 1]) + h * w, nr)
    v = np.vstack([pt(o, 0), pt(i, .055), pt(i, .03), pt(np.array([[0, .30]]), .045 + dome)])
    r = col3(rim)
    c = np.vstack([np.outer(np.interp(o[:, 1], [-.22, .2], [.7, 1]), r), np.outer(np.interp(i[:, 1], [-.2, .2], [.65, .95]), r),
                   mix(base, tip, np.clip(i[:, 1] + .15, 0, 1)), [mix(base, tip, .5)]])
    f = [(n + j, n + j + 1, j + 1, j) for j in range(n - 1)] + [(3 * n, 2 * n + (j + 1) % n, 2 * n + j) for j in range(n)]
    return v, f, np.clip(c, 0, 1)


_SEC6 = np.array([(math.cos(a), math.sin(a)) for a in np.radians((0, 60, 120, 180, 240, 300))])  # a plain oval, for plump locks
_SEC = np.array([(1, 0), (.42, .95), (-.35, .8), (-1, 0), (-.35, -.8), (.42, -.95)])


def lock(path, width, thick, flat, cols, K=8, base=.55, peak=.34, sec=_SEC, edge=.35):
    """A flame-shaped lock of mane. flat: the direction across its thin side. cols: colour stops along it.
    Returns verts, faces, colours and each vertex's place 0..1 along the lock."""
    p = spline(path, 8)
    s = arclen(p)
    x = np.linspace(0, 1, K + 1)
    c = np.stack([np.interp(x * s[-1], s, p[:, i]) for i in range(3)], 1)
    t = unit(np.gradient(c, axis=0))
    n = unit(np.asarray(flat, float) - t * (t @ np.asarray(flat, float))[:, None])
    u = np.cross(n, t)
    w = np.where(x < peak, base + (1 - base) * np.sin(np.pi / 2 * x / peak), np.clip(1 - (x - peak) / (1 - peak), 0, 1) ** .8)
    k = len(sec)
    v, vx = [], []
    for i in range(K):
        v.append(c[i] + np.outer(sec[:, 0] * w[i] * width / 2, u[i]) + np.outer(sec[:, 1] * w[i] ** .7 * thick / 2, n[i]))
        vx += [x[i]] * k
    v = np.vstack(v + [c[-1:]])
    vx = np.array(vx + [1.0])
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(K - 1) for j in range(k)]
    f += [((K - 1) * k + j, (K - 1) * k + (j + 1) % k, K * k) for j in range(k)] + [tuple(range(k))[::-1]]
    col = ramp(cols, vx)
    e = np.append(np.tile((np.abs(sec[:, 0]) > .9) * 1.0, K), 0)
    col = col * (1 - .22 * (1 - e))[:, None]
    col = mix(col, ramp(cols, np.clip(vx + .3, 0, 1)), e * edge)
    return v, outward(v, f), np.clip(col, 0, 1), vx


MANE = [(0, CRIM_D), (.30, CRIM), (.72, RED), (.9, FLAME), (1, GOLDEN)]        # crimson fire with golden tips
GILT = [(0, JADE_D), (.35, JADE), (.75, JADE_L), (1, '#c8f5b0')]               # every third lock is jade


# ---------------------------------------------------------------- body
def body_hide():
    n = 12
    sg = np.append(np.arange(0, C.L, .135), C.L)
    an = np.linspace(-180, 180, n, endpoint=False)
    g = forge._stitch([C.skin(np.full(n, s), an, -.006)[0] for s in sg] + [C.P[-1:] - C.T[-1:] * .02], True, 180)
    ss = np.concatenate([np.repeat(sg, n), [C.L], [0.0]])[:len(g.v)]
    sn = np.sin(np.radians(np.concatenate([np.tile(an, len(sg)), [0, 0]])))[:len(g.v)]
    g.paint(HIDE).tint(TAN, smoothstep(-sn, .3, .7))
    m.add(on_spine(g.surface('smooth'), ss))


S_CUFF = float(C.s[np.nonzero(C.R.mean(1) > .118)[0][-1]])      # where a gold cuff marks the start of the tail


def body_scales():
    """Even rows of shields that shrink with the body: deep crimson on the back, rose low on the flank, a pearl row
    along the belly and a pearl diamond on each flank every sixth row."""
    out, sv = [], []
    row, s = 0, .08
    half = 126
    while s < C.L - .06:
        r = C.at('R', s).mean()
        n = (8 if s < S_CUFF else 6) - row % 2
        w = 2 * math.radians(half) * r / (8 if s < S_CUFF else 6)
        l = w * 1.42
        for j in range(n):
            k = j - (n - 1) / 2                       # 0 on the back, counts outwards to both sides
            a = 90 + k * 2 * half / (8 if s < S_CUFF else 6)
            q, nr = C.skin(s, a)
            t = abs(k) / ((n - 1) / 2)
            base = ramp([(0, HIDE_D), (.45, HIDE), (1, HIDE_L)], t)
            tip = ramp([(0, HIDE), (.45, HIDE_L), (1, ROSE)], t)
            if n % 2 == 0 and abs(k) == (n - 1) / 2:                  # the row beside the belly
                base, tip = mix(ROSE, PEARL, .3), rgb(PEARL)
            elif n % 2 and abs(k) == 2 and row % 6 == 1:              # the flank diamonds
                base, tip = mix(ROSE, PEARL, .5), rgb(WHITE)
            elif n % 2 == 0 and abs(k) in (1.5, 2.5) and row % 6 in (0, 2):
                base, tip = mix(HIDE_L, ROSE, .5), mix(ROSE, PEARL, .5)
            out.append(scale(q - nr * .004, nr, -C.at('T', s), w * 1.12, l, base, tip, mix(GOLD_D, GOLD, .45 + .55 * t), lite=r < .205))
            sv.append(s)
        s += l * .66
        row += 1
    g = merge(out, 'bone', 32).surface('smooth', .7, .3)
    m.add(on_spine(g, np.array(sv)[owner(out)]))



def body_scutes():
    """Belly plates like a stack of shells: rolled edge, dark groove, a rib down the middle."""
    out, sv = [], []
    s = .18
    A = np.linspace(-56, 56, 9)
    x = np.abs(A) / 56
    while s < C.L - .06:
        r = C.at('R', s).mean()
        ln = .040 + .34 * r
        prof = ((-.70, .004, .35), (.40, .032, 1.0), (.62, .046, 1.06), (.94, .044, .98), (1.0, .002, .30))
        rows = []
        for t, off, sh in prof:
            st = np.clip(s + ln * (.5 * t + .34 * (1 - x ** 1.6) * max(t, 0)), 0, C.L)
            mid = .010 * bell(A, 0, 10) * (sh > .7)
            p, _ = C.skin(st, -90 + A * (1 - .06 * max(t, 0)), (off + mid) * (r / .24 * .6 + .4) * (1 - .6 * x ** 3))
            col = mix(mix(TAN, CREAM, np.clip(sh, 0, 1)), GOLD, smoothstep(x, .80, .95) * .8 + .55 * (abs(t - .62) < .01))
            rows.append((p, st, np.clip(col * (1 if sh > .4 else .62), 0, 1)))
        n = len(A)
        v = np.vstack([q[0] for q in rows])
        f = [((i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1, i * n + j) for i in range(len(rows) - 1) for j in range(n - 1)]
        out.append((v, f, np.vstack([q[2] for q in rows])))
        sv.append(np.concatenate([q[1] for q in rows]))
        s += ln * 1.04
    g = merge(out, 'skin', 45).surface('smooth', 1, .3)
    # The first plate decides which way the faces point.
    nr = Geo(out[3][0], out[3][1]).normals()
    k = len(out[3][0]) // 2
    if nr[k] @ (out[3][0][k] - C.at('P', sv[3][k])) < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(on_spine(g, np.concatenate(sv)))


# ---------------------------------------------------------------- mane along the back
NM = 16
S_M = np.linspace(.35, C.L - .25, NM)
for i, s in enumerate(S_M):
    p, _ = C.skin(s, 90)
    m.bone(f'mane{i + 1}', p, p + C.at('N', s) * .15 - C.at('T', s) * .12, at_s(s))


def mane_w(s, u, k0=.12):
    """Rooted in the spine, tips on the nearest mane bone. Its reach is short, so that the locks stay on a tight coil."""
    s, u = np.asarray(s, float), np.asarray(u, float)
    W = np.zeros((len(s), NS + 1 + NM))
    k = smoothstep(u, k0, 1) * .85
    d = np.abs(s[:, None] - S_M[None])
    i, r = d.argmin(1), np.arange(len(s))
    b = k * np.clip(1 - (d[r, i] / .40) ** 2, 0, 1)
    W[r, NS + 1 + i] = b
    W[:, :NS + 1] = spine_w(s) * (1 - b)[:, None]
    # The exporter keeps four bones a vertex: drop the smallest here, so that nothing is lost there.
    cut = np.sort(W, axis=1)[:, -4][:, None]
    W = np.where(W >= cut, W, 0)
    return W / W.sum(1, keepdims=True)


def mane_h(s):
    return np.interp(s, [0, .5, 1.6, 3.5, 6.5, 8.6, C.L], [.42, .42, .38, .35, .32, .20, .12])


def body_mane():
    """Tufts of three plump locks, over and over, shrinking evenly to the tail: a tall one and two that lie close beside it.
    Their roots are narrow and sunk between the scales, so that they grow out of the back."""
    out, sv = [], []
    s, k = .20, 0
    while s < C.L - .12:
        h = mane_h(s)
        T, N, B = C.at('T', s), C.at('N', s), C.at('B', s)
        for a, z, lean in ((90, 1.06, 0), (72, .84, 1), (108, .84, -1)):
            q, nr = C.skin(s + (.10 * h / .3 if lean else 0), a, -.03)
            L_ = h * z
            up = unit(nr + B * lean * .30) * (.80 if lean else 1)
            pts = [q, q + up * L_ * .34 - T * L_ * .10, q + up * L_ * .56 - T * L_ * .48,
                   q + up * L_ * .56 - T * L_ * .92, q + up * L_ * .80 - T * L_ * 1.32]
            flat = B if lean == 0 else unit(nr + B * lean * .3)
            out.append(lock(pts, L_ * (.50 if lean == 0 else .52), L_ * (.36 if lean == 0 else .24), flat, GILT if lean and k % 3 == 1 else MANE,
                            K=6, base=.38, peak=.40, sec=_SEC6))
            sv.append(s)
        s += .262 * h / .3
        k += 1
    g = merge(out, 'cloth', 180).surface('smooth')
    u = np.concatenate([q[3] for q in out])
    m.add(custom(g, mane_w(np.array(sv)[owner(out)], u), CHAIN + [f'mane{i + 1}' for i in range(NM)]))


# ---------------------------------------------------------------- head
def side(p, q):
    return np.asarray(p, float) * (q, 1, 1)


def head_flesh():
    """Skull and jaw, sculpted from overlapping lumps that melt together, then creased and painted."""
    T = lambda pts, r, q=1, **k: tube([side(p, q) for p in pts], r, sides=k.pop('sides', 12), res=k.pop('res', 4), **k)
    up = [ball((.140, .175, .125), 20, 14).move(0, -.045, .050),
          tube([(0, .10, .02), (0, .0, .04), (0, -.1, .05)], [(.12, .115), (.14, .12), (.12, .10)], sides=16),
          tube([(0, -.14, .046), (0, -.30, .040), (0, -.46, .044), (0, -.60, .046)],
               [(.125, .088), (.090, .064), (.084, .056), (.080, .050)], sides=16, res=4),
          ball((.066, .072, .040), 14, 10).move(0, -.615, .092),
          tube([(0, -.30, .098), (0, -.42, .104), (0, -.54, .110)], [.030, .024, .032], sides=10)]
    for q in (1, -1):
        up += [ball((.066, .080, .066), 14, 10).move(.056 * q, -.160, .142),                             # bulbous brow
               T([(.030, -.345, .122), (.088, -.300, .150), (.150, -.225, .172), (.196, -.120, .178), (.205, -.03, .165)],
                 [.020, .036, .042, .036, .012], q),                                                     # brow ridge
               T([(.080, -.40, .030), (.140, -.29, .016), (.182, -.18, .006), (.176, -.05, -.010), (.12, .06, -.02)],
                 [.026, .040, .050, .052, .04], q),                                                      # cheekbone
               T([(.048, -.685, .004), (.100, -.610, -.014), (.112, -.48, -.010), (.128, -.36, -.022), (.160, -.22, -.044), (.176, -.10, -.066)],
                 [.026, .032, .029, .028, .029, .022], q),                                               # rolled upper lip
               ball((.044, .062, .040), 14, 10).move(.072 * q, -.618, .086),                             # nostril wing
               T([(.030, -.55, .115), (.060, -.50, .098), (.088, -.44, .060)], [.018, .016, .012], q),   # wrinkle folds
               T([(.030, -.485, .110), (.064, -.44, .088), (.094, -.385, .048)], [.016, .015, .011], q),
               T([(.030, -.425, .106), (.066, -.385, .082), (.100, -.335, .046)], [.015, .014, .010], q),
               ball((.052, .095, .090), 14, 10).move(.150 * q, -.015, -.030)]                            # jaw muscle
    up.append(T([(-.055, -.683, .002), (0, -.705, .020), (.055, -.683, .002)], [.027, .031, .027]))
    g = fuse(up, voxel=.0080, smooth=14, tris=6000)
    g = clean(g)
    v, n = g.v.copy(), g.normals()
    x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
    dent = .026 * np.exp(-((x - .118) ** 2 / .0009 + (y + .278) ** 2 / .0016 + (z - .086) ** 2 / .0008))      # eye socket
    dent += .030 * np.exp(-((x - .090) ** 2 / .0007 + (y + .652) ** 2 / .0006 + (z - .088) ** 2 / .0003))     # nostril
    dent += .010 * np.exp(-(v[:, 0] / .012) ** 2) * smoothstep(z, .12, .16) * smoothstep(-y, .06, .12)        # parting of the brow
    g.v = v - n * dent[:, None]
    n = g.normals()
    g.paint(HIDE)
    g.tint(HIDE_D, smoothstep(z, .10, .20) * smoothstep(-y, -.05, .2) * .75)
    g.tint(HIDE_L, smoothstep(-y, .30, .55) * smoothstep(z, .02, .09) * .55)
    g.tint(ROSE, bell(z, -.005, .035) * smoothstep(x, .09, .15) * .8)
    g.tint(PEARL, bell(y, -.20, .10) * bell(z, .0, .035) * smoothstep(x, .14, .18) * .8)
    lip = smoothstep(-z, .002 - .02, .028) * smoothstep(-y, .02, .12)
    g.tint(CRIM, lip * .9)
    g.tint(FLAME, lip * bell(n[:, 2], .0, .25) * .35)
    g.tint('#1a0408', np.exp(-((x - .118) ** 2 / .0016 + (y + .280) ** 2 / .0026 + (z - .088) ** 2 / .0012)))
    g.tint('#2a0510', np.exp(-((x - .088) ** 2 / .0005 + (y + .654) ** 2 / .0006 + (z - .088) ** 2 / .0004)))
    g.tint('#7d1030', smoothstep(-n[:, 2], .35, .7) * (x < .125) * (z < .02) * (y < .04))
    raw = g.copy()
    m.add(hs(g.surface('smooth')), 'head')

    dn = [tube([(0, .02, -.105), (0, -.18, -.112), (0, -.36, -.106), (0, -.53, -.092)], [(.12, .034), (.098, .030), (.070, .026), (.050, .024)], sides=14),
          ball((.058, .056, .044), 14, 10).move(0, -.560, -.108)]
    for q in (1, -1):
        dn += [T([(.158, -.02, -.088), (.142, -.18, -.098), (.110, -.35, -.082), (.078, -.50, -.070), (.036, -.590, -.062)],
                 [.040, .040, .032, .030, .027], q),
               T([(.130, .02, -.125), (.110, -.16, -.145), (.070, -.34, -.135)], [.040, .038, .024], q)]
    dn.append(T([(-.04, -.588, -.062), (0, -.602, -.060), (.04, -.588, -.062)], [.026, .028, .026]))
    j = clean(fuse(dn, voxel=.0080, smooth=7, tris=2300))
    v, n = j.v, j.normals()
    x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
    j.paint(HIDE).tint(CREAM, smoothstep(-z, .100, .140))
    j.tint(CRIM, bell(z, -.062, .022) * smoothstep(-y, .05, .12))
    j.tint('#7d1030', smoothstep(n[:, 2], .35, .7) * (x < .11) * (y < .02))
    m.add(hs(jaw_g(j.surface('smooth'))), 'jaw')
    th = tube([(0, -.30, -.128), (0, -.16, -.150), (0, .0, -.150), (0, .14, -.115)], [(.060, .030), (.105, .050), (.125, .070), (.115, .070)], sides=14, res=5)
    th.paint(CREAM).tint(HIDE, lambda v, n: smoothstep(np.abs(v[:, 0]), .07, .11))
    m.add(hs(th.surface('hide', .5)), bones=['jaw', 'head'], power=2)
    m.add(hs(ball((.125, .10, .075), 14, 8).move(0, .015, -.068).paint('#3c0618')), 'head')          # throat lining
    return raw


def teeth():
    """Curved fangs from (root, middle, tip, radius), each with a cuff of gum."""
    def fang(b, p1, p2, r):
        v = tube([b, p1, p2], [r, r * .74, 0], sides=6, res=2, cap='none', sharp=60)
        x = np.clip(np.linalg.norm(v.v - b, axis=1) / (np.linalg.norm(p2 - b) + 1e-9), 0, 1)
        return v.v, v.f, ramp([(0, '#d8a45e'), (.25, '#f5dfb0'), (1, '#ffffff')], x)

    lipu = np.array([(.040, -.684, -.022), (.086, -.622, -.038), (.100, -.48, -.034), (.116, -.36, -.044), (.146, -.22, -.066), (.158, -.13, -.082)])
    lipd = np.array([(.030, -.586, -.044), (.070, -.500, -.048), (.102, -.35, -.056), (.132, -.19, -.066), (.146, -.09, -.066)])
    cu, cd = spline(lipu, 10), spline(lipd, 10)
    pick = lambda c, t: np.array([np.interp(t, np.linspace(0, 1, len(c)), c[:, i]) for i in range(3)])
    up, lo = [], []
    for q in (1, -1):
        for c, dz, jaw in ((cu, .004, 0), (cd, -.004, 1)):
            g = tube(np.array([side(pick(c, t), q) * (.96, 1, 1) + (0, 0, dz) for t in np.linspace(0, .92, 9)]), [.012] + [.016] * 7 + [.010], sides=6, res=2, sharp=180).paint('#cf3a5c')
            m.add(hs(jaw_g(g) if jaw else g), 'jaw' if jaw else 'head')
    for t, h in ((.035, .060), (.215, .150), (.36, .066), (.48, .062), (.60, .056), (.71, .050), (.82, .044)):
        for q in (1, -1):
            b = side(pick(cu, t), q) * (.97, 1, 1) + (0, 0, .010)
            r = .010 + .085 * h
            up.append(fang(b, b + (.10 * h * q, -.10 * h, -h * .55), b + (.02 * h * q, .16 * h, -h), r))
    for t, h in ((.04, .050), (.15, .130), (.31, .062), (.43, .058), (.55, .054), (.67, .050), (.79, .044)):
        for q in (1, -1):
            b = side(pick(cd, t), q) * (.97, 1, 1) + (0, 0, -.010)
            r = .010 + .085 * h
            lo.append(fang(b, b + (.14 * h * q, -.12 * h, h * .55), b + (.08 * h * q, .12 * h, h), r))
    m.add(hs(merge(up, 'bone', 60).surface('smooth')), 'head')
    m.add(hs(jaw_g(merge(lo, 'bone', 60).surface('smooth'))), 'jaw')
    # Ridged palate and a long curling tongue
    for i, y in enumerate(np.linspace(-.22, -.54, 5)):
        w = np.interp(y, [-.56, -.2], [.050, .092])
        r = tube([(-w, y + .02, -.020), (0, y - .012, -.012), (w, y + .02, -.020)], [.006, .013, .006], sides=7, res=4).paint('#a5264a')
        m.add(hs(r), 'head')
    t = tube([(0, -.04, -.088), (0, -.20, -.066), (0, -.36, -.056), (.008, -.50, -.050), (.020, -.62, -.066), (.030, -.70, -.040), (.034, -.735, .004)],
             [(.050, .020), (.056, .018), (.050, .016), (.040, .014), (.030, .011), (.018, .008), (0, 0)], sides=12, res=4)
    t.warp(lambda v: v - np.outer(np.exp(-((v[:, 0] - np.interp(-v[:, 1], [0, .5, .74], [0, .008, .034])) / .010) ** 2), (0, 0, .008)))
    t.grad('#a81d45', '#ff7d8c', 'y', -.1, -.70).tint('#7d1030', lambda v, n: smoothstep(-n[:, 2], .1, .6) * .6)
    m.add(hs(jaw_g(t.use('gem').surface('hide', .5, .5))), bones=['jaw', 'tongue'], power=3)


def eyes():
    e = np.array((.80, -.55, .10)) / np.linalg.norm((.80, -.55, .10))
    o = np.array((.116, -.276, .086))
    place = lambda g: g.aim(o, e, (0, 0, -1))        # local +Z looks out of the eye, local -Y is down
    b = ball((.047, .034, .030), 18, 10)
    r2 = np.hypot(b.v[:, 0] / .047, b.v[:, 1] / .034)
    b.col[:, :3] = ramp([(0, '#fff6a8'), (.35, '#ffe14d'), (.62, '#ffb01e'), (.80, '#d9480f'), (1, '#5a0d10')], r2)
    both_head(place(b.use('glow:' + BOLT)))
    both_head(place(ball((.0075, .026, .006), 10, 8).move(0, 0, .0265).paint('#160408').use('gem').surface('smooth')))
    both_head(place(ball((.006, .006, .004), 6, 4).move(-.013, .012, .0275).paint('#ffffff').use('glow:#ffffff')))
    # Lids: a heavy one that slants down to the nose, a thinner one below, and a gold liner that runs back
    lid = tube([(-.056, .006, .010), (-.034, .030, .024), (.0, .036, .030), (.034, .028, .024), (.066, .020, .004)],
               [.006, .012, .014, .012, .005], sides=7, res=4).paint(HIDE_D).tint(HIDE_L, lambda v, n: smoothstep(n[:, 1], .2, .8) * .8)
    low = tube([(-.054, .000, .010), (-.030, -.026, .020), (.004, -.034, .024), (.038, -.022, .018), (.070, .012, .002)],
               [.004, .008, .009, .008, .004], sides=6, res=4).paint(CRIM).tint(FLAME, lambda v, n: smoothstep(n[:, 2], .3, .9) * .5)
    bag = tube([(-.050, -.016, .000), (-.024, -.044, .008), (.012, -.052, .010), (.050, -.036, .004), (.082, -.004, -.012)],
               [.003, .007, .008, .007, .003], sides=6, res=4).paint(HIDE).tint(ROSE, lambda v, n: smoothstep(n[:, 2], .3, .9) * .7)
    for g in (lid, low, bag):
        both_head(place(g.surface('smooth')))
    for a, l in ((6, .100),):                                              # a gold stroke behind the eye
        t = leaf(l, .030, .012, .008, tip=.3, seg=8).rot(0, 90 - a, 0).grad(GOLD, GOLD_L, 'x')
        both_head(place(t.rot(90, 0, 0).rot(0, 0, 0).move(.066, .012 - a * -.0006, -.004)).use('metal'))


def both_head(g, bone='head'):
    """Head-space part of the left side -> placed on both sides."""
    l = hs(g.copy())
    r = g.copy()
    r.v[:, 0] *= -1
    r.f = [q[::-1] for q in r.f]
    lb = bone if bone + '.L' not in m.bones else bone + '.L'
    rb = bone if bone + '.R' not in m.bones else bone + '.R'
    m.add(l, lb)
    m.add(hs(r), rb)


def head_scales(raw):
    """Small shields over brow, nose and cheeks, laid on the sculpted skin."""
    bvh = BVHTree.FromPolygons([tuple(p) for p in raw.v], raw.f)
    out = []

    def lay(y, ang, w, d, base, tip, rim=GOLD, lift=.12):
        a = math.radians(ang)
        c = np.array((0, y, .035))
        r = np.array((math.cos(a), 0, math.sin(a)))
        hit = bvh.ray_cast(Vector(c + r * .6), Vector(-r))
        if hit[0] is None:
            return
        for q in (1, -1) if abs(ang - 90) > 1 else (1,):
            f = np.array((q, 1, 1))
            out.append(scale(np.array(hit[0]) * f, np.array(hit[1]) * f, np.array(d) * f, w, w * 1.35, base, tip, rim, lift=lift, lite=w < .06))
    for i, y in enumerate(np.linspace(-.11, .08, 4)):                         # crown
        for k in range(3 - i % 2):
            kk = k + .5 * (i % 2)
            lay(y, 90 - kk * 27, .096, (0, 1, 0), mix(HIDE_D, HIDE, .3 + kk / 3), mix(HIDE, HIDE_L, .3 + kk / 3), mix(GOLD_D, GOLD, .6), .13)
    for i, y in enumerate(np.linspace(-.52, -.38, 4)):                        # four plates down the nose
        lay(y, 90, .050 + .008 * i, (0, 1, .15), HIDE, ROSE, GOLD, .10)
    for i, y in enumerate(np.linspace(-.145, .030, 4)):                       # cheeks
        for k in range(3 - i % 2):
            kk = k + .5 * (i % 2)
            lay(y, 18 - kk * 24, .080, (0, 1, -.10), mix(HIDE_L, ROSE, kk / 3), mix(ROSE, PEARL, .3 + .7 * kk / 3), GOLD, .13)
    m.add(hs(merge(out, 'bone', 32).surface('smooth', .5)), 'head')



def ladder(names, u, at):
    """Weights that hand over from bone to bone along u: names[0] up to at[0], names[1] from at[1], and so on."""
    W = np.zeros((len(u), len(names)))
    prev = np.ones(len(u))
    for i in range(len(names) - 1):
        k = smoothstep(u, at[i][0], at[i][1])
        W[:, i] = prev * (1 - k)
        prev = prev * k
    W[:, -1] = prev
    return W


def hair(items, chains, at, mat='cloth', surf=('smooth',)):
    """Locks in head space, each with a chain of bones: [(lock, chain index), ...]."""
    names = sorted({b for c in chains for b in c})
    g = merge([q for q, _ in items], mat, 60).surface(*surf)
    W, k = np.zeros((len(g.v), len(names))), 0
    for q, c in items:
        w = ladder(chains[c], q[3], at)
        for i, b in enumerate(chains[c]):
            W[k:k + len(w), names.index(b)] += w[:, i]
        k += len(w)
    m.add(custom(hs(g), W, names))




def head_hair():
    # The ruff behind cheeks and crown: three even layers, long at the back. Every third lock is jade.
    it = []
    ch = [['head', 'crest1.L', 'crest2.L'], ['head', 'ruff1.L', 'ruff2.L'], ['head', 'crest1.R', 'crest2.R'], ['head', 'ruff1.R', 'ruff2.R']]
    for layer, (y0, l0, wd, angs) in enumerate(((.015, .27, .105, (70, 42, 14, -14, -40)), (.060, .42, .130, (82, 56, 28, 0, -27)),
                                               (.105, .58, .140, (70, 42, 14, -14, -40)))):
        for i, a in enumerate(angs):
            for q in (1, -1):
                a_ = math.radians(a)
                r = np.array((math.cos(a_) * q, 0, math.sin(a_)))
                b = np.array((0, y0, .015)) + r * np.array((.158, 0, .140))
                L_ = l0 * (1 + .12 * math.sin(a_))
                fl = .78 - .14 * layer
                up = np.array((0, 0, 1.0))
                sag = .20 * math.sin(a_) - .05
                pts = [b - r * .03, b + L_ * (r * fl * .42 + (0, .20, 0)), b + L_ * (r * fl * .80 + (0, .50, 0) + up * sag * .2),
                       b + L_ * (r * fl * .92 + (0, .82, 0) + up * sag * .7), b + L_ * (r * fl * 1.18 + (0, 1.04, 0) + up * (sag + .16))]
                flat = np.cross(r, (0, 1, 0)) * .55 + r * .85
                it.append((lock(pts, wd, .055, flat, GILT if (i + layer) % 3 == 1 else MANE, K=9), (0 if a > 10 else 1) + (0 if q > 0 else 2)))
    hair(it, ch, [(.10, .45), (.45, .95)])
    # Eyebrows: bushy flames swept up from the brow ridge
    it = []
    for i, (p, l, a) in enumerate((((.088, -.315, .168), .15, 62), ((.126, -.278, .188), .22, 54), ((.164, -.228, .202), .28, 44), ((.192, -.170, .204), .29, 32), ((.204, -.110, .190), .21, 18))):
        for q in (1, -1):
            a_ = math.radians(a)
            d = np.array((.62 * q, .62, 0)) * math.cos(a_) + np.array((0, 0, 1)) * math.sin(a_)
            b = side(p, q)
            pts = [b, b + d * l * .45 + (0, -.02, .0), b + d * l * .8 + (0, .05 * l, .02), b + d * l * 1.05 + (.12 * l * q, .22 * l, .16 * l)]
            it.append((lock(pts, .072, .040, (-.75 * q, .65, .1), GILT if i in (0, 4) else MANE, K=8, base=.7), 0 if q > 0 else 1))
    hair(it, [['head', 'brow.L'], ['head', 'brow.R']], [(.15, .8)])
    # Beard: a flame under the chin, tufts along the jaw
    it = []
    for x, l, w, y, gold in ((0, .48, .100, -.575, 0), (.036, .36, .080, -.545, 1), (-.036, .36, .080, -.545, 1), (.058, .27, .066, -.500, 0), (-.058, .27, .066, -.500, 0)):
        q = np.sign(x)
        b = np.array((x, y, -.118))
        pts = [b, b + l * np.array((q * .14, -.10, -.34)), b + l * np.array((q * .30, -.04, -.66)), b + l * np.array((q * .24 + .06 * (q == 0), .06, -.92)), b + l * np.array((q * .56 + .16 * (q == 0), .02, -1.16))]
        it.append((lock([jp(p) for p in pts], w, .046, (0, -1, .2), GILT if gold else MANE, K=9, base=.7), 0))
    hair(it, [['jaw', 'beard1', 'beard2', 'beard3']], [(.0, .22), (.28, .55), (.6, .9)])
    it = []
    for i, (y, l) in enumerate(((-.36, .18), (-.25, .24), (-.14, .30), (-.03, .30))):
        for q in (1, -1):
            x = np.interp(-y, [0, .2, .4], [.158, .140, .098])
            b = np.array((x * q, y, -.120))
            pts = [jp(b + l * np.array(k)) for k in ((0, 0, .06), (.26 * q, .12, -.32), (.34 * q, .40, -.62), (.30 * q, .74, -.80), (.50 * q, 1.0, -.86))]
            it.append((lock(pts, .086, .042, (.8 * q, -.2, .4), GILT if i == 1 else MANE, K=8), 0 if q > 0 else 1))
    hair(it, [['jaw', 'tuft.L'], ['jaw', 'tuft.R']], [(.12, .9)])


def whiskers():
    p = spline(WHISK, 6)
    x = arclen(p) / arclen(p)[-1]
    r = .020 * (1 - .62 * x)
    r[-1] = 0
    g = tube(p, list(r), sides=8, res=1, cap='flat', sharp=180)
    x = np.array([x[i] for i in np.argmin(np.linalg.norm(g.v[:, None] - p[None], axis=2), axis=1)])
    g.col[:, :3] = ramp([(0, CRIM), (.12, RED), (.35, FLAME), (.7, GOLDEN), (1, '#fff6c8')], x)
    g.use('bone').surface('smooth')
    for h, sd in ((g, '.L'), (g.mirrored(), '.R')):
        m.add(hs(h.copy()), bones=[f'whisk{i + 1}{sd}' for i in range(5)], power=5)
    d = unit((1, -.6, .1))
    both_head(ring(.027, .010, 18, 6).aim(WHISK[0] + d * .012, d).paint(GOLD).use('metal').surface('smooth'))
    both_head(ball(.026, 14, 8).move(*WHISK[0]).paint(CRIM).surface('smooth'))


def nostrils(raw):
    bvh = BVHTree.FromPolygons([tuple(p) for p in raw.v], raw.f)
    c, d = Vector((.050, -.600, .088)), Vector((.62, -.74, .26)).normalized()
    p, n, *_ = bvh.ray_cast(c + d * .3, -d)
    p, n = np.array(p), unit(np.array(n) * .6 + np.array(d) * .4)
    pl = lambda g: g.aim(p - n * .002, n, (0, 0, -1))
    both_head(pl(ball((.027, .019, .007), 12, 6).paint('#16020a').use('gem').surface('smooth')))
    a = np.linspace(-.5, 2 * np.pi - 1.0, 16)
    rm = tube(np.stack([np.cos(a) * (.031 + .004 * np.cos(a)), np.sin(a) * .023, .004 + .010 * np.sin(a) + 0 * a], 1),
              list(.0115 * (1 + .25 * np.sin(a))), sides=7, res=1, cap='flat', sharp=180).paint(HIDE).tint(ROSE, lambda v, k: smoothstep(k[:, 2], .3, .9))
    both_head(pl(rm.surface('smooth')))


def antlers():
    """Stag antlers: a burred base in a gold ring, a swept beam and three tines, dark at the root, gold-ivory at the tips."""
    beam = np.array([(.078, -.030, .150), (.112, .020, .250), (.185, .100, .370), (.262, .150, .510), (.300, .150, .670), (.275, .100, .820), (.205, .030, .950)])
    cols = [(0, '#4a1f14'), (.28, '#9a5a2a'), (.62, '#e9bd72'), (1, '#fffbe8')]

    def horn(pts, r, lo, hi, sides=9):
        p = spline(pts, 5)
        x = arclen(p) / arclen(p)[-1]
        rr = np.interp(x, np.linspace(0, 1, len(r)), r) 
        rr[-1] = 0 if r[-1] == 0 else rr[-1]
        g = tube(p, list(rr), sides=sides, res=1, cap='flat', sharp=180)
        i = np.argmin(np.linalg.norm(g.v[:, None] - p[None], axis=2), axis=1)
        g.col[:, :3] = ramp(cols, lo + (hi - lo) * x[i])
        both_head(g.use('bone').surface('smooth'))
    horn(beam, [.040, .038, .035, .031, .027, .020, 0], 0, 1)
    horn([(.126, .040, .285), (.158, -.050, .345), (.178, -.140, .430), (.165, -.200, .550)], [.025, .024, .017, 0], .25, .95, 8)
    horn([(.235, .135, .455), (.335, .130, .520), (.415, .090, .615), (.440, .035, .735)], [.026, .024, .017, 0], .40, 1, 8)
    horn([(.296, .152, .620), (.315, .245, .690), (.305, .320, .790), (.260, .350, .900)], [.024, .021, .014, 0], .55, 1, 8)
    burr = ring(.042, .014, 18, 6).aim(beam[0] + (.012, .018, .036), beam[1] - beam[0]).paint('#5a2a18').tint('#b9783c', lambda v, n: smoothstep(n[:, 2], .2, .9))
    both_head(burr.use('bone').surface('smooth'))
    # Gold: a broad engraved cuff above the first tine, a thin ring above the second
    for k, (t, r, h) in enumerate(((.36, .044, .054), (.60, .034, .024))):
        p = spline(beam, 10)
        i = int(t * (len(p) - 1))
        c, d = p[i], p[i + 1] - p[i]
        sec = [(-.002, -h / 2), (.006, -h / 2), (.007, -h * .36), (.002, -h * .28), (.002, h * .28), (.007, h * .36), (.006, h / 2), (-.002, h / 2)]
        both_head(ring(r, 0, 20, section=sec, sharp=30).aim(c, d).paint(GOLD).use('metal').surface('smooth'))
        for a in (-90, 90) if k == 0 else (-90,):                             # a stone in front, one behind
            both_head(ball((.009, .016, .016), 12, 8).move(r + .006, 0, 0).rot(0, 0, a).aim(c, d).paint('#d42338').use('gem').surface('smooth'))


def ears_and_spikes():
    e = np.array((.150, .010, .100))
    d = np.array((.80, .42, .30))
    out = [lock([e, e + d * .10, e + d * .22 + (0, .01, .01), e + d * .33 + (0, .03, -.03)], .115, .030, (0, -1, .25), [(0, JADE_D), (.4, JADE), (1, JADE_L)], K=7, base=.45, peak=.42),
           lock([e + d * .035 + (0, -.013, 0), e + d * .13 + (0, -.016, .002), e + d * .27 + (0, -.006, -.010)], .066, .016, (0, -1, .25), [(0, CRIM_D), (.6, CRIM), (1, RED)], K=6, base=.45, peak=.42)]
    for q, sd in ((1, '.L'), (-1, '.R')):
        g = merge(out, 'skin', 60).surface('smooth')
        m.add(hs(g if q > 0 else g.mirrored()), 'ear' + sd)
    # Horn spikes sweep back from cheek and jaw, gold at the root
    sp = []
    for b, d, l, w in (((.176, -.100, .035), (.72, .62, .22), .150, .050), ((.186, -.080, -.012), (.80, .60, -.04), .175, .054),
                       ((.176, -.060, -.062), (.74, .62, -.30), .145, .048)):
        b, d = np.array(b), unit(np.array(d))
        sp.append(lock([b - d * .02, b + d * l * .5 + (.008, -.006, 0), b + d * l + (-.012, .02, .012)], w, w * .55, (.4, -.6, .6),
                       [(0, GOLD_D), (.16, GOLD), (.24, '#c98a4a'), (.6, '#f1d9a4'), (1, '#ffffff')], K=6, base=.95, peak=.2))
    g = merge(sp, 'bone', 60).surface('smooth')
    m.add(hs(g.copy()), 'head')
    m.add(hs(g.mirrored()), 'head')


def brow_jewel():
    o, d = np.array((0, -.232, .196)), np.array((0, -.80, .60))
    pl = lambda g: g.aim(o, d, (0, -.6, -.8))
    m.add(hs(pl(ball((.024, .034, .019), 18, 10).move(0, 0, .010).grad('#2a1fd0', '#b9c2ff', 'y', .03, -.03).use('gem').surface('gem', .4))), 'head')
    m.add(hs(pl(ball((.006, .008, .004), 6, 4).move(-.006, .010, .024).paint('#ffffff').use('glow:#ffffff'))), 'head')
    m.add(hs(pl(ring(.028, .008, 24, 8).scale(1, 1.32, 1).move(0, 0, .008).paint(GOLD).use('metal'))), 'head')
    for a, l, w in ((90, .100, .042), (40, .070, .034), (140, .070, .034), (-90, .084, .036)):
        q = leaf(l, w, .010, .010, tip=.34, seg=8).rot(-90, 0, 0).rot(0, 0, a - 90).warp(lambda v: v - np.outer(np.hypot(v[:, 0], v[:, 1]) ** 2 * 3.0, (0, 0, 1)))
        q.move(math.cos(math.radians(a)) * .024, -math.sin(math.radians(a)) * .030 * -1, .004)
        m.add(hs(pl(q.grad(GOLD_D, GOLD_L, (math.cos(math.radians(a)), math.sin(math.radians(a)), 0)).use('metal'))), 'head')


head_raw = count(head_flesh)
count(teeth)
count(eyes)
count(head_scales, head_raw)
count(nostrils, head_raw)
count(antlers)
count(ears_and_spikes)
count(brow_jewel)
count(whiskers)
count(head_hair)


# ---------------------------------------------------------------- legs
def leg(name, s0, pts, r, palm, flame, grip=None):
    """One short, strong leg: shoulder, elbow, wrist, palm, then the way the toes point.
    palm: out of the palm. grip: (centre, radius) of a ball the claws close on."""
    SH, EL, WR, PC = (np.array(q, float) for q in pts[:4])
    fd, palm = unit(pts[4]), unit(palm)
    palm = unit(palm - fd * (palm @ fd))
    sidev = np.cross(fd, palm)
    sp = at_s(s0)
    B = [m.bone(name + '1', SH, EL, sp), m.bone(name + '2', EL, WR, name + '1'), m.bone(name + '3', WR, PC, name + '2'),
         m.bone(name + '4', PC, PC + fd * .16, name + '3'), m.bone(name + '5', EL, EL + unit(flame) * .2, name + '1')]
    axis = spline([SH, SH * .5 + EL * .5 + unit(SH - EL).dot([0, 0, 1]) * 0, EL, EL * .5 + WR * .5, WR, PC], 8)
    ss = arclen(axis)
    j1, j2, j3 = (ss[np.argmin(np.linalg.norm(axis - q, axis=1))] for q in (EL, WR, PC))
    up_l, lo_l = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
    m1 = SH * .45 + EL * .55 - unit(np.cross(EL - SH, WR - EL)) * 0
    bulge = unit(SH + WR - 2 * EL)
    flesh = [ball((.155 * r, .155 * r, .175 * r), 16, 10).aim(SH + (EL - SH) * .10, EL - SH),
             tube([SH, m1 - bulge * .012, EL], [(.125 * r, .125 * r), (.125 * r, .120 * r), (.080 * r, .085 * r)], sides=14),
             tube([SH * .8 + EL * .2 + bulge * .05, SH * .4 + EL * .6 + bulge * .055, EL], [.07 * r, .085 * r, .05 * r], sides=10),
             ball(.088 * r, 12, 8).move(*(EL - bulge * .018)),
             tube([EL, EL * .62 + WR * .38 - bulge * .02, EL * .25 + WR * .75, WR], [.085 * r, .098 * r, .070 * r, .062 * r], sides=14),
             tube([WR, WR * .5 + PC * .5, PC], [.062 * r, .072 * r, .078 * r], sides=12),
             ball((.092 * r, .044 * r, .085 * r), 14, 8).aim(PC, fd, palm)]
    g = clean(fuse(flesh, voxel=.0115, smooth=9, tris=1000))

    def along(v):
        d = np.linalg.norm(v[:, None] - axis[None], axis=2)
        return ss[np.argmin(d, axis=1)]

    def limb_w(u):
        c, h = np.array([.05 * r, j1, j2, 9]), (.10 * r, .07 * r, .045 * r, 1)
        W, prev = np.zeros((len(u), 4)), np.ones(len(u))
        for i in range(3):
            k = smoothstep(u, c[i] - h[i], c[i] + h[i])
            W[:, i] = prev * (1 - k)
            prev = prev * k
        W[:, 3] = prev
        return W
    names = [sp] + B[:3]
    inner = unit(C.at('P', s0) - SH)
    outer = unit(-inner - palm * .5 + np.array((0, 0, .35)))          # where the plates run: the side one sees
    g.paint(HIDE).tint(ROSE, lambda v, n: smoothstep(-n @ outer, .1, .9) * .8).tint(HIDE_L, lambda v, n: bell(n @ outer, 0, .45) * .5)
    raw = g.copy()
    m.add(custom(g.surface('smooth'), limb_w(along(g.v)), names))
    bvh = BVHTree.FromPolygons([tuple(p) for p in raw.v], raw.f)
    d0 = unit(SH - EL)

    def hit(u, ang):
        c = np.array([np.interp(u, ss, axis[:, i]) for i in range(3)]) + d0 * max(-u, 0)
        t = unit(np.array([np.interp(u + .03, ss, axis[:, i]) - np.interp(max(u, 0) - .03, ss, axis[:, i]) for i in range(3)])) if u > .03 else -d0
        x = unit(outer - t * (outer @ t))
        y = np.cross(t, x)
        d = x * math.cos(ang) + y * math.sin(ang)
        q = bvh.ray_cast(Vector(c + d * .5), Vector(-d))
        return (None if q[0] is None else (np.array(q[0]), np.array(q[1]), t, c))
    # Ordered plates over shoulder, forearm and back of the foot: four and three across, large to small
    out, us = [], []
    u, row = -.115 * r, 0
    band = j1 + (j2 - j1) * .70
    while u < j3 + .01:
        q = hit(u, 0)
        if q is None:
            u += .03
            continue
        rad = np.linalg.norm(q[0] - q[3])
        w = (.056 + .70 * rad) * min(1, (u + .24 * r) / (.20 * r))
        for k in ((-1.5, -.5, .5, 1.5) if row % 2 else (-1, 0, 1)):
            q = hit(u, k * w * .84 / rad)
            if q is None or -.055 * r < u - band < .012 * r:
                continue
            i = np.argmin(np.linalg.norm(C.P - q[0], axis=1))
            if np.linalg.norm(C.P[i] - q[0]) < C.R[i].mean() * .98:
                continue
            f = abs(k) / 1.5
            out.append(scale(q[0] - q[1] * .003, q[1], q[2], w, w * 1.35, mix(HIDE_D, HIDE, f), mix(HIDE, ROSE, f), GOLD, lift=.15, lite=w < .115))
            us.append(max(u, 0))
        u += w * .94
        row += 1
    g = merge(out, 'bone', 32).surface('smooth', .5, .3)
    m.add(custom(g, limb_w(np.array(us))[owner(out)], names))

    # Engraved band with rims, studs and a stone
    q = hit(band, 0)
    c, t = q[3], q[2]
    rad = np.mean([np.linalg.norm(h_[0] - c) for h_ in (hit(band, a) for a in np.linspace(0, 6.28, 9)) if h_]) + .007
    h = .036 * r
    sec = [(-.004, -h), (.010, -h), (.012, -h * .72), (.004, -h * .60), (.004, h * .60), (.012, h * .72), (.010, h), (-.004, h)]
    m.add(ring(rad, 0, 24, section=sec, sharp=30).aim(c, t, palm).paint(GOLD).tint(GOLD_D, lambda v, n: smoothstep(-(n @ (0, 0, 1)), .2, 1) * .4).use('metal').surface('smooth'), B[1])
    o_ = unit(outer - t * (outer @ t))
    for a in (0, 90, -90):
        d = o_ * math.cos(math.radians(a)) + np.cross(t, o_) * math.sin(math.radians(a))
        k = 1.25 if a == 0 else .85
        m.add(ball((.020 * k, .027 * k, .012), 10, 6).aim(c + d * (rad + .010), d, t).paint('#d42338' if a == 0 else '#3a2fe0').use('gem').surface('smooth'), B[1])

    # Toes: knuckled, plated, with hooked claws set in red cuticles
    toes, plates, claws = [], [], []
    for k in range(5):
        thumb = k == 4
        if grip is not None:
            O, Rp = grip
            pole = unit(PC - O)
            ax = unit(sidev - pole * (sidev @ pole))
            ay = np.cross(pole, ax)
            ph = math.radians((-62, -20, 22, 64)[k] if not thumb else 180)
            ph += math.atan2(fd @ ay, fd @ ax)
            rim = ax * math.cos(ph) + ay * math.sin(ph)
            at_ = lambda th, ex: O + (Rp + ex) * (pole * math.cos(math.radians(th)) + rim * math.sin(math.radians(th)))
            P = [at_(14, .020 * r), at_(40, .034 * r), at_(62, .040 * r), at_(82, .030 * r)]
            K = [at_(80, .026 * r), at_(98, .042 * r), at_(118, .032 * r), at_(134, .002 * r)]
            top = lambda x: unit(x - O)
        else:
            x = (-1.5, -.5, .5, 1.5)[k] if not thumb else 0
            if thumb:
                b0, d0 = PC - fd * .055 * r + sidev * .055 * r, unit(-fd * .55 + sidev * .75 + palm * .25)
            else:
                b0, d0 = PC + fd * .050 * r + sidev * x * .042 * r, unit(fd + sidev * x * .34)
            L_ = (.155 if not thumb else .11) * r * (1.08 if k in (1, 2) else .96)
            arch = -palm
            P = [b0, b0 + d0 * L_ * .40 + arch * .030 * r, b0 + d0 * L_ * .75 + arch * .022 * r, b0 + d0 * L_ * 1.05 - arch * .006 * r]
            K = [P[3] - d0 * .02 * r, P[3] + d0 * .055 * r + arch * .012 * r, P[3] + d0 * .115 * r - arch * .012 * r, P[3] + d0 * .150 * r - arch * .055 * r]
            top = lambda x: arch
        tr = np.array([.038, .042, .033, .037, .029, .033, .025]) * r
        c = spline(P, 3)
        g = tube(c, list(np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, 7), tr)), sides=7, res=1, cap='flat', sharp=180)
        i = np.argmin(np.linalg.norm(g.v[:, None] - c[None], axis=2), axis=1)
        under = np.array([-top(c[j]) @ unit(v - c[j] + 1e-6) for v, j in zip(g.v, i)])
        toes.append((g.v, g.f, mix(HIDE, ROSE, smoothstep(under, -.1, .8))))
        c = spline(P, 8)
        for i in (4, 13):
            d1 = unit(c[min(i + 1, len(c) - 1)] - c[i - 1])
            n1 = unit(top(c[i]) - d1 * (top(c[i]) @ d1))
            plates.append(scale(c[i] + n1 * np.interp(i, np.linspace(0, 24, 7), tr) * .90, n1, d1, .078 * r, .098 * r, HIDE_D, HIDE_L, GOLD, lift=.12, lite=True))
        cl = tube(K, [.026 * r, .029 * r, .019 * r, 0], sides=8, res=3, cap='none', sharp=180)
        x = np.clip(np.linalg.norm(cl.v - K[0], axis=1) / np.linalg.norm(K[3] - K[0]), 0, 1)
        claws.append((cl.v, cl.f, ramp([(0, CRIM), (.17, CRIM), (.20, GOLD), (.30, '#f3cd86'), (.65, '#fff0cc'), (1, '#ffffff')], x)))
    w3 = lambda it: np.repeat(np.array([[.0, 1.0]] * 4 + [[1.0, .0]]), [len(q[0]) for q in it], axis=0)
    for it, mat, sh, sf in ((toes, 'skin', 180, ('smooth',)), (claws, 'bone', 180, ('smooth',))):
        g = merge(it, mat, sh).surface(*sf)
        W = w3(it)
        if it is toes:
            k = smoothstep(np.linalg.norm(g.v - PC, axis=1), .03 * r, .10 * r)
            W[:, 1] *= k
            W[:, 0] = 1 - W[:, 1]
        m.add(custom(g, W, B[2:4]))
    g = merge(plates, 'bone', 32).surface('smooth', .5)
    m.add(custom(g, np.repeat(np.array([[.0, 1.0]] * 4 + [[1.0, .0]]), 2 * len(plates[0][0]), axis=0), B[2:4]))

    # Flames at the elbow, a small tuft over the heel
    it = []
    f0 = unit(flame)
    e1 = unit(np.cross(f0, EL - SH))
    e2 = np.cross(e1, f0)
    for i, (a, b, l, w) in enumerate(((0, 0, .44, .130), (.46, .05, .34, .112), (-.46, .05, .34, .112))):
        d = unit(f0 + e1 * a + e2 * b)
        b0 = EL + f0 * .035 * r + (e1 * a + e2 * b) * .06 * r
        l, w = l * r, w * r
        q = [b0, b0 + d * l * .42, b0 + d * l * .76 + (0, 0, .05 * l), b0 + d * l + (0, 0, .26 * l)]
        it.append(lock(q, w, w * .46, e1 + e2 * .3 * a, MANE, K=8, sec=_SEC6))
    g = merge(it, 'cloth', 180).surface('smooth')
    k = smoothstep(np.concatenate([q[3] for q in it]), .08, .7)
    m.add(custom(g, np.stack([1 - k, k], 1), [B[0], B[4]]))


PEARL_AT, PEARL_R = np.array((-.86, -1.22, 1.87)), .165
PEARL_FAR = np.array((-9.0, 6.0, 1.5))     # it rests far away, or it would bake its shade onto the claws; every frame puts it in the hand


def legs():
    side_ = lambda s, q, k: C.at('P', s) + C.at('B', s) * q * k * C.at('R', s)[..., :1] - C.at('N', s) * .06
    a, b = side_(S_ARM, -1, .92), side_(S_ARM + .05, 1, .92)
    # The right claw lifts the pearl beside the head, the left one reaches out, open.
    pc = PEARL_AT + np.array((.02, .06, -.205))
    leg('armR', S_ARM, [a, (-.66, -.44, 1.50), (-.90, -.86, 1.50), pc, (.0, -1, .25)], 1.05, (0, .05, 1), (-.35, 1, -.05), grip=(PEARL_AT, PEARL_R))
    leg('armL', S_ARM + .05, [b, (.62, -.40, 1.44), (.86, -.82, 1.60), (.93, -.95, 1.66), (.28, -.92, .20)], 1.08, (-.05, -.35, -1), (.45, 1, -.15))
    c, d = side_(S_LEG, 1, .90), side_(S_LEG + .10, -1, .90)
    leg('legL', S_LEG, [c, (.62, .78, 1.04), (.36, .56, .84), (.27, .43, .77), (-.45, -.85, -.25)], 1.16, (-.1, .1, -1), (.75, .35, -.10))
    leg('legR', S_LEG + .10, [d, (.74, 1.66, 1.00), (.50, 1.84, .77), (.38, 1.90, .70), (-.95, .20, -.30)], 1.16, (-.1, .1, -1), (.75, .45, -.10))


# ---------------------------------------------------------------- pearl, tail plume, collar
def zigzag(a, b, n, jit, seed, taper=True):
    """A jagged line from a to b, as points."""
    rs = np.random.RandomState(seed)
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    L_ = np.linalg.norm(d)
    x = unit(np.cross(d, (0, .3, 1)))
    y = np.cross(unit(d), x)
    t = np.linspace(0, 1, n + 1)
    t[1:-1] += rs.uniform(-.3, .3, n - 1) / n
    P = a + np.outer(t, d)
    for i in range(1, n):
        an = rs.uniform(0, 2 * np.pi) if i % 2 else an + np.pi + rs.uniform(-.6, .6)
        P[i] += (x * math.cos(an) + y * math.sin(an)) * jit * L_ * rs.uniform(.6, 1.1)
    return P


def spark(P, r0, r1, sides=4):
    """Solid zigzag bolt: straight segments, thick in the middle, sharp at both ends."""
    n = len(P)
    r = r0 * np.sin(np.linspace(.12, 1, n) * np.pi) ** .5 + r1
    r[-1] = 0
    return tube(P, list(r), sides=sides, res=1, cap='flat', sharp=20)


def pearl():
    m.bone('pearl', PEARL_FAR, PEARL_FAR + (0, 0, .15), 'armR3')
    m.bone('aura', PEARL_FAR, PEARL_FAR + (0, .15, 0), 'pearl')
    g = ball(PEARL_R, 40, 26)
    p = g.v / PEARL_R
    a = np.arctan2(p[:, 2], p[:, 0])
    q = np.arccos(np.clip(-p[:, 1], -1, 1))
    sw = .5 + .5 * np.sin(2 * a + q * 3.6)                      # two broad arms wind out from its heart
    c = ramp([(0, '#fffef0'), (.12, '#fff0a0'), (.30, '#ffe14d'), (.65, '#ffc02e'), (1, '#ff8a24')], q / np.pi)
    g.col[:, :3] = mix(c, '#5b46f0', smoothstep(sw, .45, .95) * smoothstep(q, .22, .75))
    m.add(g.move(*PEARL_FAR).use('glow:' + BOLT), 'pearl')
    # Three tongues of cold fire lick up from it
    it = []
    for i, (a, l) in enumerate(((90, .34), (52, .24), (128, .24), (20, .15), (160, .15))):
        a = math.radians(a)
        d = np.array((math.cos(a), .25, math.sin(a)))
        b = PEARL_FAR + d * PEARL_R * .93
        it.append(lock([b, b + d * l * .4, b + d * l * .7 + (.10 * l, 0, .1 * l), b + d * l * .9 + (-.06 * l, 0, .36 * l)], .105 if i < 3 else .07, .04, (0, 1, 0),
                       [(0, '#fff6a8'), (.4, '#ffe14d'), (.8, '#ff9d2e'), (1, '#ff6a2a')], K=8))
    m.add(merge(it, 'glow:#ffb52e', 60), 'aura')


def plume():
    """The tail ends in a flame of long locks, fanned in the plane of the back."""
    o, d = C.P[-1], -C.T[-1]
    N, B = C.at('N', C.L), C.at('B', C.L)
    sp = SP[-1]
    names = [sp]
    for k, a in (('A', 0), ('B', 40), ('C', -40)):
        x = d * math.cos(math.radians(a)) + N * math.sin(math.radians(a))
        names += m.chain('plume' + k, [o, o + x * .28, o + x * .55], sp)
    it, ch = [], []
    for i, (a, l, w, off) in enumerate(((0, .80, .150, 0), (24, .70, .125, .010), (-24, .72, .125, -.010), (50, .56, .105, .020), (-50, .58, .105, -.020), (84, .36, .090, .012), (-84, .38, .090, -.012))):
        r_ = math.radians(a)
        x = d * math.cos(r_) + N * math.sin(r_)
        y = -d * math.sin(r_) + N * math.cos(r_)
        c = 1 if a >= 0 else -1
        b = o - d * .06 + B * off
        pts = [b, b + x * l * .30 + y * c * l * .05, b + x * l * .60 + y * c * l * .10 + B * off, b + x * l * .82 - y * c * l * .02, b + x * l * 1.02 - y * c * l * .20 + d * .06 * l]
        it.append(lock(pts, w, w * .32, B + y * off * 6, GILT if i in (0, 5, 6) else MANE, K=10, peak=.42))
        ch.append(float(np.clip(a / 40, -1, 1)))
    g = merge(it, 'cloth', 60).surface('smooth')
    u = np.concatenate([q[3] for q in it])
    a = np.array(ch)[owner(it)]
    W = np.zeros((len(u), 7))
    k1, k2 = smoothstep(u, .02, .35), smoothstep(u, .40, .90)
    W[:, 0] = 1 - k1
    for j, f in ((1, 1 - np.abs(a)), (3, np.maximum(a, 0)), (5, np.maximum(-a, 0))):
        W[:, j], W[:, j + 1] = k1 * (1 - k2) * f, k1 * k2 * f
    cut = np.sort(W, axis=1)[:, -4][:, None]
    W = np.where(W >= cut, W, 0)
    m.add(custom(g, W / W.sum(1, keepdims=True), names))
    # A gold cuff where the flame starts
    for s1 in (S_CUFF, C.L - .14):
        r = C.at('R', s1).mean() * 1.06 + .012
        g = ring(r, 0, 24, section=[(-.004, -.026), (.010, -.026), (.012, -.016), (.005, -.012), (.005, .012), (.012, .016), (.010, .026), (-.004, .026)], sharp=30)
        m.add(on_spine(g.aim(C.at('P', s1), C.at('T', s1), C.at('N', s1)).paint(GOLD).use('metal').surface('smooth'), np.full(len(g.v), s1)))


def bell_shape(r):
    """A round sleigh bell with a waist band, a slit and a loop, hanging from the origin."""
    g = lathe([(0, 0), (r * .22, -.02 * r), (r * .55, -.30 * r), (r * .92, -.80 * r), (r * 1.0, -1.08 * r), (r * 1.10, -1.12 * r), (r * 1.10, -1.26 * r),
               (r * 1.0, -1.30 * r), (r * .84, -1.72 * r), (r * .45, -2.02 * r), (0, -2.12 * r)], 14, sharp=35).paint(GOLD)
    g.tint(GOLD_L, lambda v, n: bell(v[:, 2], -1.19 * r, .12 * r) * .7).tint(GOLD_D, lambda v, n: smoothstep(-v[:, 2], 1.6 * r, 2.1 * r) * .6)
    return [g.use('metal'), block((r * 1.3, r * .16, r * .10), bevel=0).move(0, 0, -2.05 * r).paint('#2a1206').use('metal').surface('smooth'),
            ring(r * .24, r * .10, 12, 6).rot(90, 0, 0).move(0, 0, r * .14).paint(GOLD_L).use('metal')]


def tassel(l, r):
    out = [ball((r * .62, r * .62, r * .55), 9, 6).move(0, 0, -r * .5).paint(GOLD).use('metal'),
           lathe([(0, -r * .7), (r * .55, -r * .8), (r * .95, -r * 1.7), (r * .80, -r * 1.75), (0, -r * 1.7)], 12, sharp=35).paint(GOLD).use('metal').surface('smooth')]
    it = []
    for i in range(8):
        a = 2 * math.pi * i / 8
        d = np.array((math.cos(a), math.sin(a), 0))
        k = .80
        it.append(lock([d * r * .4 * k + (0, 0, -r * 1.6), d * r * 1.0 * k + (0, 0, -r * 1.6 - l * .4), d * r * 1.15 * k + (0, 0, -r * 1.6 - l * .8), d * r * 1.3 * k + (0, 0, -r * 1.6 - l)],
                       r * .95, r * .42, d, [(0, CRIM_D), (.3, CRIM), (.8, RED), (1, '#ff6a4a')], K=6, base=.8))
    out.append(merge(it, 'cloth', 50).surface('smooth'))
    return out


def collar():
    s = S_COLLAR
    P, T, N, B = (C.at(k, s) for k in 'PTNB')
    R = C.at('R', s).mean()
    put = lambda g: on_spine(g.aim(P, T, -N), np.full(len(g.v), s))
    h = .046
    for z, sec, col, sf in ((0, [(-.01, -h), (.022, -h), (.027, -h * .74), (.017, -h * .64), (.017, h * .64), (.027, h * .74), (.022, h), (-.01, h)], GOLD, ('smooth',)),
                            (.074, [(-.01, -.013), (.018, -.013), (.026, 0), (.018, .013), (-.01, .013)], CRIM, ('smooth',)),
                            (-.074, [(-.01, -.013), (.018, -.013), (.026, 0), (.018, .013), (-.01, .013)], CRIM, ('smooth',))):
        g = ring(R + .030, 0, 28, section=sec, sharp=30).move(0, 0, z).paint(col).use('metal' if z == 0 else 'cloth').surface(*sf)
        m.add(put(g))
    for k in range(8):
        a = 360 * k / 8
        stud = ball((.027, .021, .013), 12, 6).rot(0, 90, 0).paint('#3a2fe0' if k % 2 else '#d42338').use('gem')
        m.add(put(stud.move(R + .050, 0, 0).rot(0, 0, a)))
        m.add(put(ring(.025, .0075, 12, 5).scale(1, 1.25, 1).rot(0, 90, 0).move(R + .050, 0, 0).rot(0, 0, a).paint(GOLD_L).use('metal')))
    # Bells and tassels hang straight down from the front edge
    for n, a, kind in (('bellC', 0, .070), ('bellL', 40, .050), ('bellR', -40, .050), ('tassL', 74, 0), ('tassR', -74, 0)):
        d = -N * math.cos(math.radians(a)) + B * math.sin(math.radians(a))
        o = P + d * (R + .064) - T * .052
        m.bone(n, o, o + (0, 0, -.12), at_s(s))
        out = d * (1, 1, 0)
        for g in (bell_shape(kind) if kind else tassel(.26, .044)):
            m.add(g.rot(0, 0, math.degrees(math.atan2(out[0], -out[1]))).move(*(o + (0, 0, -.012))), n)


# ---------------------------------------------------------------- clouds
CLOUD_W = dict(hi=WHITE, mid='#dbe7f8', lo='#8ea3cf', ink='#3d4f8e')
CLOUD_S = dict(hi='#8f86c8', mid='#4b4788', lo='#231f4d', ink='#ffe14d')


def scroll(R, turn=1, tail=2.2, r=.36, turns=1.30, K=30, sides=6, ink=(-1,), pal=CLOUD_W, squash=.8):
    """One curl of a painted cloud in the XZ plane: a stream comes in low, swells, and rolls up on itself."""
    P, rr = [], []
    for x in np.linspace(tail, 0, 5, endpoint=False):
        P.append((-x * R, .10 * R * x, -R + .10 * R * x ** 1.5))
        rr.append(r * R * np.interp(x, [0, tail], [1, .0]) ** .8)
    for th in 2 * math.pi * turns * np.linspace(0, 1, K) ** 1.25:
        k = th / (2 * math.pi * turns)
        q = R * (1 - .80 * k ** .9)
        P.append((q * math.sin(th), 0, -q * math.cos(th)))
        rr.append(r * R * (1 - .52 * k))
    P, rr = np.array(P), np.array(rr)
    rr[0] = 0
    g = tube(P, [(a, a * squash) for a in rr], sides=sides, res=1, sharp=180)
    i = np.argmin(np.linalg.norm(g.v[:, None] - P[None], axis=2), axis=1)
    n = g.normals()
    t = np.clip(np.arange(len(P)) / len(P), 0, 1)[i]
    c = mix(mix(pal['hi'], pal['mid'], smoothstep(t, .5, 1)), pal['lo'], np.clip(smoothstep(-n[:, 2], -.15, .85) * .85, 0, 1))
    items = [(g.v, g.f, c)]
    core = ball((R * .74, R * .13, R * .74), 12, 4)
    n = core.normals()
    items.append((core.v, core.f, mix(pal['mid'], pal['lo'], smoothstep(-n[:, 2], -.6, .7))))
    out = [merge(items, 'skin', 180).surface('smooth', 1.5)]
    if ink:                                             # the ink swirl: a raised brush line along the curl, on the side one sees
        for sg in ink:
            Q = P + np.stack([0 * rr, sg * rr * squash * .96, 0 * rr], 1)
            lo = 5
            w = .10 * R * np.sin(np.linspace(0, 1, len(P) - lo) * np.pi) ** .6
            q = tube(Q[lo:], list(np.maximum(w, .0005)), sides=3, res=1, cap='none', sharp=180).paint(pal['ink'])
            out.append(q.use('skin' if pal is CLOUD_W else 'glow:' + BOLT).surface('smooth') if pal is CLOUD_W else q.use('glow:' + BOLT))
    if turn < 0:
        for g in out:
            g.scale(-1, 1, 1)
    return out


def cloud(spec, yaw, at, size, pal=CLOUD_W, pitch=0):
    """spec: rows of (x, z, R, turn, y). Returns placed parts."""
    out = []
    for x, z, R, turn, y, *k in spec:
        for g in scroll(R, turn, pal=pal, **(k[0] if k else {})):
            out.append(g.move(x, y, z).scale(size).rot(pitch, 0, yaw).move(*at))
    return out


BIG = [(.0, .10, .36, 1, 0), (.62, -.06, .26, -1, .10)]
MIDL = [(.0, .04, .32, 1, 0), (.50, -.06, .21, -1, .08)]
SMALL = [(.0, .0, .28, 1, 0)]
CLOUDS = [  # bone, spec, yaw, centre, size
    ('cloud1', BIG, 18, (.42, -.95, .42), .95), ('cloud2', BIG, -30, (-1.45, -.30, .43), 1.0), ('cloud3', MIDL, 40, (1.45, .85, .44), 1.0),
    ('cloud4', MIDL, 60, (.10, 1.40, .52), .95), ('cloud5', SMALL, -24, (-2.10, .34, 2.30), .95), ('cloud6', SMALL, 30, (1.98, .78, 2.10), .85),
    ('cloud7', SMALL, -10, (-.92, .42, 1.42), .85)]
LEAN = -48          # they lie back, so that the battle camera above sees the curls


def clouds():
    for n, spec, yaw, at, size in CLOUDS:
        m.bone(n, at, np.array(at) + (0, 0, .25), 'root')
        for g in cloud(spec, yaw, at, size, pitch=LEAN):
            m.add(g, n)
    # Small arcs jump between cloud and coil
    for i, ((a, b), n) in enumerate(((((-1.45, -.30, .16), (-.94, .36, 1.22)), 'cloud2'), (((1.45, .85, .24), (1.90, .74, 1.90)), 'cloud3'),
                                     (((.42, -.95, .24), (.90, -1.0, 1.40)), 'cloud1'))):
        nm = f'arc{i + 1}'
        a, b = np.array(a), np.array(b)
        m.bone(nm, a, a + (0, 0, .2), n)
        P = zigzag(a, b, 9, .075, 40 + i)
        m.add(spark(P, .016, .006, 6).paint('#fffbe0').use('glow:#fffbe0'), nm)


count(body_hide)
count(body_scales)
count(body_scutes)
count(body_mane)
count(legs)
count(pearl)
count(plume)
count(collar)
count(clouds)


# ---------------------------------------------------------------- effects
# Those made of see-through layers are drawn in the order they are added: wide and dim first, white core last.
LV, LY, LW = (EDGE_V, .42), (BOLT, .85), ('#ffffff', 1.0)
IN_BODY = 13        # solid effects hide inside this spine bone, where even their ink outline cannot be seen
SOLID = {}          # solid effects and their places in the rest model: far out, so that they cast no baked shade on the dragon


def fx_solid(name, parts):
    """The kit's effects mesh drops the colours of solid materials, so clouds and drums live in the body mesh, inked."""
    i = len(SOLID)
    SOLID[name] = at = np.array((9.0 + 2.5 * (i % 4), 6.0 + 2.5 * (i // 4), 1.5))
    m.bone(name, at, at + (0, 0, .2), SP[IN_BODY])
    for g in parts:
        m.add(g.move(*at), name)


def fxg(v, f, c, a):
    c = np.tile(rgb(c), (len(v), 1)) if isinstance(c, str) else c
    a = np.full(len(v), a) if np.isscalar(a) else a
    return Geo(v, f, np.column_stack([c, a]), 'fx')


def glow_bolt(P, r, layers=(LV, LY, LW), k=(1, .56, .24), sides=5, tip=True):
    """One jagged line as nested tubes."""
    n = len(P)
    t = np.linspace(0, 1, n)
    prof = (.55 + .45 * np.sin(np.clip(t * 1.4 + .12, 0, 1) * np.pi)) * (1 - .35 * t)
    if tip:
        prof[-1] = 0
    out = []
    for (c, a), w in zip(layers, k):
        g = tube(P, list(np.maximum(r * prof * w, 0)), sides=sides, res=1, cap='flat')
        out.append(fxg(g.v, g.f, c, a))
    return out


def fx_ring(R0, w, seg=36, dy=.10, c0='#ffffff', c1=EDGE_V, a=.9):
    """A soft band that opens forwards (-Y): bright in the middle, clear at both edges."""
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    rows = [np.stack([np.cos(t) * q, np.full(seg, y), np.sin(t) * q], 1) for q, y in ((R0 - w, dy), (R0 - w * .3, dy * .35), (R0 + w * .15, 0), (R0 + w, -dy * .7))]
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(3) for j in range(seg)]
    col = np.vstack([np.tile(rgb(c), (seg, 1)) for c in (c1, BOLT, c0, c1)])
    return fxg(np.vstack(rows), f, col, np.repeat([0, a * .7, a, 0], seg))


def star(R_, n=10, seed=0, flat=.0, r=.09):
    """Spikes in all directions: long and short in turn, white at the heart, violet at the points."""
    out = []
    k = np.arange(n) + .5
    ph, th = np.arccos(1 - 2 * k / n), np.pi * (1 + 5 ** .5) * k + seed
    for i in range(n):
        d = np.array((np.cos(th[i]) * np.sin(ph[i]), np.sin(th[i]) * np.sin(ph[i]) * (1 - flat), np.cos(ph[i])))
        L_ = R_ * (1 if i % 2 else .62)
        x = unit(np.cross(d, (.3, .2, 1)))
        y = np.cross(d, x)
        rr = R_ * r
        ringv = [x * rr * math.cos(q) + y * rr * math.sin(q) + d * rr for q in np.arange(4) * np.pi / 2]
        v = np.array([(0, 0, 0)] + ringv + [d * L_])
        f = [(0, 1 + (j + 1) % 4, 1 + j) for j in range(4)] + [(1 + j, 1 + (j + 1) % 4, 5) for j in range(4)]
        out.append(fxg(v, f, np.vstack([rgb('#ffffff')] + [rgb(BOLT)] * 4 + [rgb(EDGE_V)]), np.array([1, .95, .95, .95, .95, 0])))
    return out


def shards(n, R0, R1, seed, cone=None, size=.10):
    """Bright drops flying apart. cone: a direction they keep to."""
    rs, out = np.random.RandomState(seed), []
    for i in range(n):
        d = unit(rs.normal(size=3))
        if cone is not None:
            d = unit(np.array(cone, float) * 1.5 + d)
        c, L_ = d * np.interp(i, [0, n - 1], [R0, R1]), size * (1.25 if i % 2 else .8)
        x = unit(np.cross(d, (.2, .3, 1)))
        y = np.cross(d, x)
        w = L_ * .30
        v = np.array([c - d * L_, c + x * w, c + y * w, c - x * w, c - y * w, c + d * L_ * .7])
        f = [(0, 1 + (j + 1) % 4, 1 + j) for j in range(4)] + [(5, 1 + j, 1 + (j + 1) % 4) for j in range(4)]
        out.append(fxg(v, f, np.vstack([rgb(BOLT)] + [rgb('#fffbe0')] * 4 + [rgb('#ffffff')]), np.array([0, 1, 1, 1, 1, 1])))
    return out


FX_REST = np.array((-14.0, 9.0, 1.5))   # effects rest far off too: whatever stands near the dragon while its textures bake leaves a shade on it


def fx(name, parts, along=(0, 0, .2)):
    """Parts built round the origin on their own bone. The clips put them in place with Pose.place()."""
    m.bone(name, FX_REST, FX_REST + along, 'root')
    for g in parts:
        m.add(g.move(*FX_REST), name, fx=True)


FAR = 4.75          # length of the big bolt


def attack_fx():
    for i in (1, 2):                                    # lightning that runs into the pearl
        parts = []
        for k in range(5):
            a, b = 2 * np.pi * (k + .5 * i) / 5, (.5, -.35, .15, -.1, .4)[k] * (1 if i == 1 else -1)
            d = unit((math.cos(a), b, math.sin(a)))
            parts += glow_bolt(zigzag(d * 1.25, d * .24, 5, .07, 20 * i + k), .050, (LV, LW), (1, .42), 4)
        fx(f'fx_gather{i}', parts)
    orb = []
    for r, c, a in ((.40, EDGE_V, .22), (.32, BOLT, .40), (.23, '#ffffff', .85)):
        g = ball(r, 16, 10)
        orb.append(fxg(g.v, g.f, c, a))
    fx('fx_orb', orb + [fx_ring(.52, .08, 28, .02)])
    for i in (1, 2):                                    # two versions of the big bolt take turns
        P = zigzag((0, 0, 0), (0, -FAR, 0), 11, .034, 100 + i)
        Q = zigzag((.03, -.1, .02), (0, -FAR * .97, 0), 14, .046, 120 + i)
        parts = glow_bolt(Q, .080, (LV, LY), (1, .45), 4) + glow_bolt(P, .215, sides=6)
        for k, j in enumerate((2, 4, 6, 7, 9)):         # forks
            a = 2.4 * k + 1.1 * i
            d = np.array((math.cos(a), -1.15, .75 * math.sin(a) + .15))
            parts += glow_bolt(zigzag(P[j], P[j] + d * (1.05 - .12 * k), 4, .09, 140 + 10 * i + k), .085, sides=4)
        fx(f'fx_bolt{i}', parts, along=(0, -.2, 0))
    fx('fx_flash', star(.95, 14, 1))
    for i in (1, 2, 3):
        fx(f'fx_ring{i}', [fx_ring(.62, .15)])
    fx('fx_hit', star(1.15, 18, 2) + [fx_ring(.95, .16)])
    fx('fx_spark1', shards(9, .5, 1.2, 5, size=.21))
    fx('fx_spark2', shards(9, .5, 1.3, 6, size=.21))


def storm_fx():
    """Dark thunderheads, solid like the white clouds. They gather in both the attack and the defence."""
    for i, spec in enumerate((BIG, BIG, MIDL, MIDL)):
        fx_solid(f'fx_storm{i + 1}', cloud([(*q, dict(K=26, sides=6)) for q in spec], 0, (0, 0, 0), 1.0, CLOUD_S, pitch=LEAN))


def drum():
    """A thunder drum: a red lacquer barrel in gold, a pale skin with a coiled bolt inlaid. The skin faces up (+Z)."""
    g = lathe([(0, -.075), (.215, -.075), (.225, -.055), (.262, 0), (.225, .055), (.215, .075), (0, .075)], 24, sharp=35)
    z, q = g.v[:, 2], np.hypot(g.v[:, 0], g.v[:, 1])
    g.paint(RED).tint(CREAM, (np.abs(z) > .07) * 1.0)
    out = [g.use('skin').surface('smooth')]
    for h, k in ((.066, 6), (-.066, 4)):
        out.append(ring(.224, .021, 24, k).move(0, 0, h).paint(GOLD).use('metal').surface('smooth'))
    th = np.linspace(.6, 2 * np.pi * 1.35, 22)
    sp = np.stack([np.cos(th) * (.030 + .0145 * th), np.sin(th) * (.030 + .0145 * th), np.full(22, .076)], 1)
    out.append(tube(sp, list(.017 * np.sin(np.linspace(.25, .9, 22) * np.pi) + .002), sides=4, res=1, sharp=180).paint('#3a2fe0').surface('smooth'))
    for a in (90, 210, 330):
        l = leaf(.13, .085, .02, .012, tip=.4, seg=4).rot(-90, 0, 0).rot(0, 0, 180).move(0, .235, 0).rot(0, 0, a - 90)
        out.append(l.grad(GOLD, '#fff0a8', (math.cos(math.radians(a)), math.sin(math.radians(a)), 0)).use('metal').surface('smooth'))
    return out


def defend_fx():
    for i in range(6):
        fx_solid(f'fx_drum{i + 1}', drum())
    P = []
    for k in range(6):                                  # a ring of lightning from drum to drum
        a, b = (math.radians(q) for q in (60 * k, 60 * k + 60))
        q = zigzag((math.cos(a), math.sin(a), 0), (math.cos(b), math.sin(b), 0), 4, .09, 200 + k)
        P.append(q[:-1])
    P = np.vstack(P + [P[0][:1]]) * 1.67
    fx('fx_link', glow_bolt(P, .075, (LV, LW), (1, .40), 5, tip=False))
    fx('fx_jolt', star(1.0, 14, 3) + [fx_ring(.8, .15)])
    fx('fx_ripple', [fx_ring(1.0, .16)])


count(attack_fx)
count(storm_fx)
count(defend_fx)

# ---------------------------------------------------------------- motion: small tools
I3 = np.eye(3)


def rotm(axis, deg):
    return np.array(Quaternion(Vector(axis), math.radians(deg)).to_matrix())


def eul(x=0, y=0, z=0):
    return np.array(Euler([math.radians(q) for q in (x, y, z)], 'XYZ').to_matrix())


def between(a, b):
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())


def kf(f, *keys, ease=smoothstep):
    """Value at frame f from (frame, value) keys, eased between them."""
    fr = [k[0] for k in keys]
    if f <= fr[0]:
        return np.asarray(keys[0][1], float)
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if f <= b:
            t = float(ease((f - a) / (b - a)))
            return np.asarray(va, float) * (1 - t) + np.asarray(vb, float) * t
    return np.asarray(keys[-1][1], float)


HEADS = {n: b[0] for n, b in m.bones.items()}


class Pose:
    """One frame. D[bone] = (A, t) moves a point p of the rest model to A p + t; `out` collects the kit's keys."""

    def __init__(s):
        s.D, s.out = {}, {}

    def of(s, n):
        while n and n not in s.D:
            n = m.bones[n][2]
        return s.D[n] if n else (I3, np.zeros(3))

    def set(s, n, rot=I3, loc=(0, 0, 0), scale=1.0):
        A, t = s.of(m.bones[n][2])
        h, loc = HEADS[n], np.asarray(loc, float)
        sc = scale if np.isscalar(scale) else 1.0
        s.D[n] = (A @ rot * sc, A @ (h + loc - rot @ h * sc) + t)
        s.out[n] = dict(rot=tuple(math.degrees(q) for q in Matrix(rot).to_euler('XYZ')), loc=tuple(loc), scale=scale)

    def place(s, n, at, rot=I3, scale=1.0):
        """Put a bone's head at a point of the world, whatever its parent does."""
        A, t = s.of(m.bones[n][2])
        s.set(n, A.T @ rot, A.T @ (np.asarray(at, float) - t) - HEADS[n], scale)

    def point(s, n, p):
        A, t = s.of(n)
        return A @ np.asarray(p, float) + t

    def limb(s, n, wrist, hand):
        """Reach: the wrist goes to a point of the world and the hand takes a rotation there."""
        S0, E0, W0 = (HEADS[n + k] for k in '123')
        A, t = s.of(m.bones[n + '1'][2])
        S = A @ S0 + t
        a, b = np.linalg.norm(E0 - S0), np.linalg.norm(W0 - E0)
        d = np.asarray(wrist, float) - S
        D = float(np.clip(np.linalg.norm(d), abs(a - b) + .05, (a + b) * .985))
        u = unit(d)
        pole = A @ (E0 - (S0 + W0) / 2)
        pole = unit(pole - u * (pole @ u))
        x = (a * a + D * D - b * b) / (2 * D)
        E = S + u * x + pole * math.sqrt(max(a * a - x * x, 0))
        W = S + u * D
        n0, n1 = unit(np.cross(E0 - S0, W0 - E0)), unit(np.cross(E - S, W - E))       # the plane it bends in carries the twist
        fr_ = lambda d, n: np.stack([unit(d), n, np.cross(unit(d), n)], 1)
        R1 = fr_(E - S, n1) @ fr_(E0 - S0, n0).T
        R2 = fr_(W - E, n1) @ fr_(W0 - E0, n0).T
        s.set(n + '1', A.T @ R1)
        s.set(n + '2', R1.T @ R2)
        s.set(n + '3', R2.T @ hand)


# ---------------------------------------------------------------- motion: the body as a path
MN = 161
SN = np.linspace(0, C.L, MN)


def path_pose(rows):
    """Control rows (x, y, z, back x, y, z), skull to tail -> node arrays at the body's true length."""
    d = dense([(*q[:3], *(q[3] if len(q) == 4 else q[5])) for q in rows])
    q = Path(d[:, :3], d[:, 3:])
    if q.L < C.L:
        n = int((C.L - q.L) / .02) + 2
        P = np.vstack([q.P, q.P[-1] - q.T[-1] * .02 * np.arange(1, n)[:, None]])
        q = Path(P, np.vstack([q.N, np.tile(q.N[-1], (n - 1, 1))]))
    return dict(P=q.at('P', SN), T=q.at('T', SN), N=q.at('N', SN))


REST = path_pose(CTRL)
_g = np.exp(-.5 * ((SN[:, None] - SN[None]) / .55) ** 2)
_g /= _g.sum(1, keepdims=True)


def spin(v, axis, a):
    """Turn rows of v about rows of axis by angles a (radians)."""
    c, k = np.cos(a)[:, None], np.sin(a)[:, None]
    return v * c + np.cross(axis, v) * k + axis * np.sum(axis * v, 1, keepdims=True) * (1 - c)


_turn = {}


def turn_of(a, b):
    """How each piece of path a turns into path b: axis and angle of the bend, then the twist, unwound along the body."""
    k = (id(a), id(b))
    if k not in _turn:
        x = np.cross(a['T'], b['T'])
        ang = np.arctan2(np.linalg.norm(x, axis=1), np.sum(a['T'] * b['T'], 1))
        x = unit(x + 1e-9)
        n = spin(a['N'], x, ang)
        _turn[k] = x, ang, np.unwrap(np.arctan2(np.sum(np.cross(n, b['N']) * b['T'], 1), np.sum(n * b['N'], 1)))
    return _turn[k]


def path_at(f, keys, lag=0.0):
    """keys: (frame, pose). The head leads, the tail follows `lag` frames later. The path turns from pose to pose instead of
    cutting corners, so its length holds."""
    fr = [k[0] for k in keys]
    x = f - lag * SN / C.L * min(1, max(fr[-1] - f, 0) / 14)
    seg = np.clip(np.searchsorted(fr, x, 'right') - 1, 0, len(fr) - 2)
    P, T, N = np.zeros((MN, 3)), np.zeros((MN, 3)), np.zeros((MN, 3))
    for i in np.unique(seg):
        a, b = keys[i][1], keys[i + 1][1]
        w = smoothstep((x - fr[i]) / (fr[i + 1] - fr[i]))
        ax, ang, tw = turn_of(a, b)
        t = spin(a['T'], ax, w * ang)
        o = seg == i
        P[o] = (a['P'] * (1 - w)[:, None] + b['P'] * w[:, None])[o]
        T[o], N[o] = t[o], spin(spin(a['N'], ax, w * ang), t, w * tw)[o]
    ds = C.L / (MN - 1)
    Q = P[0] - np.vstack([np.zeros(3), np.cumsum((T[1:] + T[:-1]) / 2 * ds, axis=0)])
    Q = Q + _g @ (P - Q)
    return Q + (P[0] - Q[0]) * np.exp(-SN / .8)[:, None], N


def swim(P, N, phase, amp=1.0):
    """A wave that runs from head to tail, sideways and up and down, a quarter turn apart."""
    T = -unit(np.gradient(P, axis=0))
    N = unit(N - T * np.sum(N * T, 1, keepdims=True))
    B = np.cross(N, T)
    e = amp * (.012 + .088 * smoothstep(SN, .3, 2.4) - .02 * smoothstep(SN, 8, C.L))
    a = 2 * np.pi * (SN / 3.4 - phase)
    return P + B * (e * np.sin(a))[:, None] + N * (e * .7 * np.cos(a))[:, None] - np.array((0, 0, .0)), N


def lay(ps, P, H, head=(0, 0, 0), dz=0.0):
    """Lay spine bones and head on a path."""
    P = P + np.array((0, 0, dz))
    q = Path(P, H)
    for i, n in enumerate(SP):
        c = MID[i]
        F0 = np.stack([C.at(k, c) for k in 'BTN'], 1)
        F1 = np.stack([np.array([np.interp(c, SN, getattr(q, k)[:, j]) for j in range(3)]) for k in 'BTN'], 1)
        F1 = np.stack([unit(F1[:, k]) for k in range(3)], 1)
        U, _, V = np.linalg.svd(F1 @ F0.T)
        A = U @ V
        p1 = np.array([np.interp(c, SN, P[:, j]) for j in range(3)])
        ps.set(n, A, p1 - J[i] - A @ (C.at('P', c) - J[i]))
    ps.set('head', eul(*head), P[0] - C.P[0])


# ---------------------------------------------------------------- motion: hair, whiskers, bells, clouds
_dir = lambda n: unit(m.bones[n][1] - m.bones[n][0])
SWAY = []       # bone, axis 1, axis 2, amplitude, lag, turn that a gust from the front gives it


def _sway(names, amp, lag=.12, gust=0.0, ph=0.0, grow=1.0):
    for i, n in enumerate(names):
        d = _dir(n)
        ax = np.cross(d, (0, 1, 0))                 # turning about this swings the bone back, to +Y
        ax = unit(ax) if np.linalg.norm(ax) > .2 else np.array((1.0, 0, 0))
        SWAY.append((n, ax, unit(np.cross(ax, d)), amp * grow ** i, ph + lag * i, gust))


for k, sd in enumerate(('.L', '.R')):
    _sway([f'whisk{i + 1}{sd}' for i in range(5)], 6.5, .13, 9, .1 * k)
    _sway(['crest1' + sd, 'crest2' + sd], 5, .16, 5, .05 + .08 * k, 1.5)
    _sway(['ruff1' + sd, 'ruff2' + sd], 5, .16, 6, .25 + .08 * k, 1.5)
    _sway(['tuft' + sd], 7, .1, 12, .4 + .1 * k)
    _sway(['brow' + sd], 3, .1, 6, .5)
    _sway(['ear' + sd], 5, .1, 10, .15 + .3 * k)
_sway(['beard1', 'beard2', 'beard3'], 7, .14, 14, .3, 1.2)
for k, a in enumerate('ABC'):
    _sway([f'plume{a}1', f'plume{a}2'], 10, .16, 8, .45 + .07 * k, 1.5)
for k, n in enumerate(('bellC', 'bellL', 'bellR', 'tassL', 'tassR')):
    _sway([n], 9, .1, 16, .17 * k)
for i in range(NM):
    SWAY.append((f'mane{i + 1}', C.at('B', S_M[i]), C.at('T', S_M[i]), 9, .35 + .065 * i, -10))
for k, n in enumerate(('armR5', 'armL5', 'legL5', 'legR5')):
    _sway([n], 8, .1, 8, .2 * k)


def secondary(ps, x, cycles=2, gust=0.0, amp=1.0):
    """x: 0..1 through the clip. gust: 1 = blown back hard, -1 = swinging forward."""
    for n, a1, a2, amp_, ph, g in SWAY:
        w = 2 * math.pi * (cycles * x - ph)
        ps.set(n, rotm(a1, amp * amp_ * math.sin(w) + gust * g) @ rotm(a2, amp * amp_ * .7 * math.cos(w * 1 + .6)))


CL = [q[0] for q in CLOUDS]


def drift(ps, x, i, amp=1.0):
    a = 2 * math.pi * (x + i * .29)
    return amp * np.array((.07 * math.sin(a), .05 * math.cos(a), .045 * math.sin(a + 1.2))), eul(3 * amp * math.sin(a + .5), 0, 6 * amp * math.cos(a))


def flicker(ps, f, i, on):
    """Small arcs snap on for a few frames at a time."""
    if on:
        ps.set(f'arc{i + 1}', eul(0, 0, 40 * (f // 4 % 3)))
    else:
        ps.place(f'arc{i + 1}', ps.point(SP[IN_BODY], J[IN_BODY]), scale=HIDDEN)


# ---------------------------------------------------------------- idle: swimming on the spot
def feet(ps, x, give=1.0, tuck=0.0):
    """Hind legs paddle softly with the wave. tuck draws them up beside the body."""
    for n, ph in (('legL', .0), ('legR', .4)):
        w = 2 * math.pi * (x - ph)
        W0 = HEADS[n + '3']
        A, _ = ps.of(m.bones[n + '1'][2])
        W = ps.point(m.bones[n + '1'][2], W0) + give * np.array((.03 * math.sin(w), .05 * math.cos(w), .05 * math.sin(w)))
        hand = A @ rotm((1, 0, 0), give * 8 * math.sin(w + .8))
        S = ps.point(m.bones[n + '1'][2], HEADS[n + '1'])
        W = S + (W - S) * (1 - .38 * tuck)
        ps.limb(n, W, hand)
        ps.set(n + '4', rotm(np.cross(_dir(n + '4'), (0, 0, 1)), give * 9 * math.sin(w + 1.4)))


GRIP0 = HEADS['armR3'] - PEARL_AT       # wrist seen from the pearl


def act(x, P=None, H=None, wave=1.0, turn=(0, 0, 0), jaw=0.0, pearl=(0, 0, 0), at=None, palm=I3, left=(0, 0, 0), claw=I3,
        gust=0.0, stir=1.0, glow=1.0, halo=1.0, squash=1.0, tuck=0.0):
    """One frame of the whole animal at 0..1 through its breath. Every clip starts and ends on act(0)."""
    ps = Pose()
    P, H = swim(REST['P'] if P is None else P, REST['N'] if H is None else H, x, wave)
    if squash != 1:
        P = (P - (0, 0, .4)) * (2 - squash, 2 - squash, squash) + (0, 0, .4)
    s1, c1 = math.sin(2 * math.pi * x), math.cos(2 * math.pi * x)
    lay(ps, P, H, head=(2.2 * s1 + turn[0], 1.5 * c1 + turn[1], 3.0 * s1 + turn[2]), dz=.05 * c1)
    ps.set('jaw', eul(-3 - 3 * c1 + jaw))
    ps.set('tongue', eul(4 * s1 - jaw * .3, 0, 4 * c1))
    q = (PEARL_AT if at is None else np.asarray(at, float)) + (.02 * s1, .02 * c1, .05 * c1) + np.asarray(pearl, float)
    ps.limb('armR', q + palm @ GRIP0, palm)
    ps.set('armR4')
    a = m.bones['armL1'][2]
    ps.limb('armL', ps.point(a, HEADS['armL3']) + (.02 * c1, .04 * s1, .05 * s1) + np.asarray(left, float), eul(6 * s1, 0, 4 * c1) @ claw)
    ps.set('armL4', rotm(np.cross(_dir('armL4'), (0, 0, 1)), 8 * math.sin(2 * math.pi * x + 1)))
    feet(ps, x, 1, tuck)
    ps.place('pearl', ps.point('armR3', PEARL_AT), ps.of('armR3')[0], glow * (1 + .055 * math.sin(4 * math.pi * x)))
    ps.set('aura', eul(0, 8 * s1, 0), scale=halo * (1 + .16 * math.sin(4 * math.pi * x + .7)))
    secondary(ps, x, 2, gust, stir)
    return ps


LEANR = eul(LEAN)


def curl(ps, n, at, yaw, roll=0.0, scale=1.0, yaw0=0.0, sway=I3):
    """Put a cloud somewhere: yaw is the way it faces, roll turns it round its own eye."""
    ps.place(n, at, sway @ eul(0, 0, yaw) @ LEANR @ eul(0, roll, 0) @ (eul(0, 0, yaw0) @ LEANR).T, scale)


def idle(f, L=90):
    x = f / L
    ps = act(x)
    for i, n in enumerate(CL):
        l, r = drift(ps, x, i)
        ps.set(n, r, l)
    for i, w in enumerate((((8, 13), (52, 56)), ((30, 36), (76, 80)), ((20, 24), (62, 68)))):
        flicker(ps, f, i, any(a <= f < b for a, b in w))
    return tuck(ps)


# ---------------------------------------------------------------- attack: the pearl lets go
def front(rows, move=(0, 0, 0), wide=1.0, tall=1.0, i=8):
    """New rows for head, neck and chest; the loops behind them are pulled along and squeezed or stretched."""
    out = []
    for k, r in enumerate(CTRL[i:]):
        q = np.array(r[:3]) * (wide, 1, 1) + np.array(move, float) * min(1, (k + 1) / 3)
        q[2] = .84 + (q[2] - .84) * tall
        out.append((*q, r[5]))
    return path_pose(rows + out)


WIND = front([
    (.00, -.54, 2.86, (0, .35, 1)), (.04, -.28, 3.00, (0, .4, 1)), (.12, .00, 2.96, (0, .8, .8)), (.20, .14, 2.66, (0, 1, .35)),
    (.18, .02, 2.28, (0, 1, 0)), (.05, -.16, 1.88, (0, 1, -.1)), (-.20, -.36, 1.44, (.1, .95, -.4)), (-.60, -.34, 1.02, (0, .75, -.75))], (0, .28, .02), .90, 1.10)
STRIKE = front([
    (.00, -2.20, 2.26, (0, .2, 1)), (.03, -1.92, 2.34, (0, .1, 1)), (.08, -1.58, 2.34, (0, .3, 1)), (.12, -1.22, 2.18, (0, .7, .8)),
    (.08, -.98, 1.86, (0, 1, .2)), (-.04, -.88, 1.52, (0, 1, -.1)), (-.28, -.80, 1.20, (.1, .95, -.4)), (-.66, -.66, .94, (0, .75, -.75))], (0, -.34, .0), 1.04, .90)
KICK = front([
    (.00, -1.72, 2.44, (0, .3, 1)), (.03, -1.44, 2.56, (0, .3, 1)), (.08, -1.12, 2.55, (0, .6, .9)), (.13, -.82, 2.34, (0, .9, .5)),
    (.08, -.68, 1.98, (0, 1, 0)), (-.04, -.66, 1.60, (0, 1, -.1)), (-.26, -.64, 1.24, (.1, .95, -.4)), (-.63, -.50, .94, (0, .75, -.75))], (0, .05, .0), 1.0, 1.03)
AIM = np.array((0, -6.95, 1.60))
fast = lambda t: np.clip(t, 0, 1) ** 2.2


def attack(f, L=66):
    x = f / L
    P, H = path_at(f, [(0, REST), (19, WIND), (24, WIND), (29, STRIKE), (32, STRIKE), (40, KICK), (66, REST)], lag=4)
    shake = .03 * math.sin(f * 2.6) * kf(f, (12, 0), (22, 1), (25, 1), (26, 0))
    pearl = kf(f, (0, PEARL_AT), (18, (-.62, -.98, 2.06)), (25, (-.60, -.94, 2.08)), (29, (-.34, -1.98, 1.74)), (33, (-.34, -1.98, 1.76)), (40, (-.52, -1.62, 1.86)), (62, PEARL_AT))
    pearl = pearl + (shake, 0, shake * .6)
    tilt = kf(f, (0, 0), (18, -14), (25, -16), (29, 48), (34, 44), (44, 10), (60, 0))
    ps = act(x, P, H, wave=float(kf(f, (0, 1), (14, .5), (28, .35), (40, .7), (66, 1))),
             turn=(float(kf(f, (0, 0), (18, 16), (25, 18), (29, -6), (33, -9), (42, 4), (60, 0))) + shake * 40, float(kf(f, (0, 0), (18, 7), (25, 7), (29, 0))), 0),
             jaw=float(kf(f, (0, 0), (16, -11), (24, -12), (28, 18), (36, 20), (46, 0))), at=pearl, palm=eul(tilt),
             left=kf(f, (0, (0, 0, 0)), (18, (.10, .30, .22)), (25, (.12, .34, .26)), (29, (.05, -.12, .04)), (36, (.05, -.05, .04)), (56, (0, 0, 0))),
             claw=eul(float(kf(f, (0, 0), (20, 30), (25, 34), (29, -24), (36, -18), (54, 0)))),
             gust=float(kf(f, (0, 0), (16, -.6), (25, -.9), (29, 2.2), (34, 1.6), (44, -.5), (58, 0))),
             stir=float(kf(f, (0, 1), (20, 1.5), (30, 1.6), (50, 1.2), (66, 1))),
             glow=float(kf(f, (0, 1), (10, 1), (25, 1.35), (29, 1.5), (34, 1.0), (40, .86), (56, 1))),
             halo=float(kf(f, (0, 1), (10, 1), (25, 1.35), (28, 1.2), (31, .35), (40, .4), (56, 1))))
    # The clouds go dark and wheel once round the dragon
    th = float(kf(f, (0, 0), (30, 215), (62, 360)))
    wide = float(kf(f, (0, 1), (14, 1.42), (44, 1.48), (62, 1)))
    dark = float(kf(f, (4, 0), (10, 1), (44, 1), (52, 0)))
    for i, (n, spec, yaw, at, size) in enumerate(CLOUDS):
        l, r = drift(ps, x, i)
        if i < 4:
            c = np.array((0, .2, 0))
            q = eul(0, 0, th) @ ((np.array(at) - c) * (wide, wide, 1)) + c + l + (0, 0, .62 * dark)
            curl(ps, f'fx_storm{i + 1}', q, yaw + th, -th * 1.0 * dark, max(size * 1.16 * dark, HIDDEN))
            w = float(kf(f, (5, 1), (9, 0), (46, 0), (52, 1)))
            ps.place(n, q, eul(0, 0, th) @ r, max(w, HIDDEN))
        else:
            w = float(kf(f, (3, 1), (9, 0), (50, 0), (60, 1)))
            ps.set(n, r, l + (J[IN_BODY] - np.array(at)) * (1 - w), max(w, HIDDEN))
    for i in range(3):
        flicker(ps, f, i, False)
    # Lightning runs into the pearl, which swells
    pc = ps.point('armR3', PEARL_AT)
    for i in (1, 2):
        k = (f - 5 + 3 * (i - 1)) / 6
        on = 5 <= f <= 25
        ps.place(f'fx_gather{i}', pc, eul(0, 47 * math.floor(k), 61 * math.floor(k)), float(np.interp(k % 1, (0, .8, 1), (1.35, .45, .2))) if on else HIDDEN)
    ps.place('fx_orb', pc, eul(20 * math.sin(f), f * 14, 0), float(kf(f, (7, HIDDEN), (20, .85), (25, 1.05), (27, .7), (30, 1.35), (34, .8), (39, HIDDEN))))
    # The stroke: two jagged shapes take turns while it burns, then it thins out
    d = unit(AIM - pc)
    aim = between((0, -1, 0), d)
    long = float(np.interp(f, (27, 28, 29, 30), (0, .30, .78, 1)))
    thick = float(np.interp(f, (28, 30, 31, 36, 40), (.7, 1.45, 1.1, .9, 0)))
    for i in (1, 2):
        on = 28 <= f < 40 and (f // 2 + i) % 2 == 0
        ps.place(f'fx_bolt{i}', pc + d * .1, aim @ eul(0, 70 * (f // 2), 0), (thick, max(long, HIDDEN), thick) if on else HIDDEN)
    ps.place('fx_flash', pc + d * .12, eul(f * 31, f * 17, 0), float(np.interp(f, (27, 28, 30, 33, 36), (HIDDEN, .8, 1.25, .8, HIDDEN))))
    for i in (1, 2, 3):
        t = (f - 28 - 1.5 * (i - 1)) / 9
        ps.place(f'fx_ring{i}', pc + d * (.35 + (1.2 * i + .6) * float(np.clip(t, 0, 1)) ** .7), aim, (.5 + 1.35 * t ** .6 if t < .75 else 1.65 * (1 - t) / .25) if 0 <= t < 1 else HIDDEN)
    end = pc + d * (.1 + FAR)
    ps.place('fx_hit', end, aim @ eul(0, f * 23, 0), float(np.interp(f, (28, 29, 31, 35, 40), (HIDDEN, .6, 1.25, .95, HIDDEN))))
    for i in (1, 2):
        t = (f - 29 - i) / 13
        ps.place(f'fx_spark{i}', end + np.array((0, .5 * t, .3 * t - .9 * t * t)) if t > 0 else end, eul(0, 50 * i + 40 * t, 30 * i), .5 + 1.5 * t ** .6 if 0 <= t < .62 else max(1.63 * (1 - t) / .38, HIDDEN) if 0 < t < 1 else HIDDEN)
    return tuck(ps)


# ---------------------------------------------------------------- defend: a ball of coils in a wall of cloud
def _coil():
    """Head on top looking out over the front, then two turns that widen downwards, seen from above like a rose."""
    rows = [(.00, -.70, 2.46, (0, .3, 1)), (.03, -.43, 2.62, (0, .3, 1)), (.10, -.14, 2.64, (0, .6, 1)), (.27, .08, 2.46, (.4, .8, .6))]
    for t in np.linspace(0, 1, 26):
        a = math.radians(-112 + 770 * t)
        r = np.interp(t, (0, .10, .5, .9, 1), (.36, .50, .84, 1.06, 1.42))
        z = np.interp(t, (0, .12, .5, .86, 1), (2.24, 1.96, 1.40, .90, 1.16))
        o = np.array((-math.sin(a), -math.cos(a)))
        rows.append((o[0] * r, .16 + o[1] * r, z, (o[0] * .75, o[1] * .75, .75)))
    return path_pose(rows)


COIL = _coil()
WALL = [22, -54, 94, 160, -92, 58, -16]       # where each white cloud stands in the wall, degrees from the front
GATE = [3, -37, 41, -76]                     # the dark ones in front of them
HITS = 29


def defend(f, L=62):
    x = f / L
    P, H = path_at(f, [(0, REST), (11, COIL), (46, COIL), (62, REST)], lag=3)
    on = float(kf(f, (0, 0), (12, 1), (46, 1), (60, 0)))
    jolt = float(np.interp(f, (HITS - 1, HITS + 1, HITS + 4, HITS + 10), (0, 1, .55, 0)))
    P = P + np.array((0, .24, -.05)) * jolt
    ps0 = Pose()
    lay(ps0, P, H)
    sh = ps0.point(m.bones['armR1'][2], HEADS['armR1'])
    guard_ = sh + unit(np.array((-.75, -.95, .05))) * .80
    at = PEARL_AT * (1 - on) + guard_ * on
    ps = act(x, P, H, wave=1 - .75 * on, turn=(14 * on - 16 * jolt, 0, 0), jaw=float(kf(f, (0, 0), (10, -10), (27, -10), (31, 16), (38, -8), (52, 0))),
             at=at, gust=float(kf(f, (0, 0), (6, 1.2), (14, .1), (28, 0), (31, 1.5), (40, 0), (52, -.7), (62, 0))),
             stir=1 + .4 * on, glow=1 + .2 * on + .3 * jolt, halo=1 + .12 * on + .15 * jolt, squash=1 - .09 * jolt, tuck=on)
    turn = 1.1 * (f - 12) * on
    for i, (n, spec, yaw, at0, size) in enumerate(CLOUDS):
        l, r = drift(ps, x, i)
        a = yaw * (1 - on) + (WALL[i] + .35 * turn) * on
        w = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)) * (2.16 + .16 * jolt) + (0, .16 + .2 * jolt, 1.10 + .12 * math.sin(i * 2.1 + f * .12))
        u = float(smoothstep(on))
        q = (np.array(at0) + l) * (1 - u) + w * u + (0, 0, .5 * math.sin(math.pi * u))
        curl(ps, n, q, a, 360 * float(kf(f, (0, 0), (62, 1))), 1 + (.28 if i > 3 else .05) * u, yaw, drift(ps, x, i, 1 - u)[1])
        if i < 4:                                       # the storm rolls in from below, in front of the white wall
            a = GATE[i] - .3 * turn
            k = float(kf(f, (3, 0), (13, 1), (45, 1), (55, 0)))
            q = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)) * (2.42 + .16 * jolt) * (.5 + .5 * k) + (0, .16 + .2 * jolt, .30 + .60 * k)
            curl(ps, f'fx_storm{i + 1}', q, a, -7 * f, max(k * .98, HIDDEN))
    for i in range(3):
        flicker(ps, f, i, False)
    mid = np.array((0, .16 + .2 * jolt, 1.58))
    for i in range(6):                                  # drums fly out of the coil one after another
        k = float(kf(f, (4 + i, 0), (12 + i, 1), (44 + i * .6, 1), (52 + i * .6, 0)))
        a = 60 * i + 2.6 * f + 40 * (1 - k)
        o = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        beat = 1 + .18 * max(0, math.sin((f - 10 * (i % 3) / 3) * .63)) * k + .25 * jolt
        ps.place(f'fx_drum{i + 1}', mid + o * (1.72 + .12 * jolt) * k + (0, 0, .10 * math.sin(f * .2 + i) - .5 * (1 - k)), eul(0, 0, a) @ eul(34) @ eul(0, 0, 4 * f),
                 max(1.12 * k * beat, HIDDEN))
    lit = f in (14, 15, 17, 18, 22, 23) or HITS <= f <= HITS + 8 and f % 3 != 2 or f in (41, 42)
    ps.place('fx_link', mid, eul(0, 0, 2.6 * f), (1.04 + .1 * jolt) if lit else HIDDEN)
    hit = np.array((0, -2.25, 1.62))
    ps.place('fx_jolt', hit, eul(0, f * 29, 0), float(np.interp(f, (HITS - 1, HITS, HITS + 2, HITS + 5, HITS + 9), (HIDDEN, .7, 1.2, .85, HIDDEN))))
    t = (f - HITS) / 9
    ps.place('fx_ripple', hit + (0, .25 * max(t, 0), 0), eul(-25), .5 + 1.4 * t ** .6 if 0 <= t < .7 else 1.62 * (1 - t) / .3 if 0 < t < 1 else HIDDEN)
    for i in (1, 2):
        t = (f - HITS - i + 1) / 12
        ps.place(f'fx_spark{i}', hit + np.array((0, -.3 * t, .5 * t - 1.0 * t * t)), eul(0, 60 * i, 40 * i), .6 + 1.3 * t ** .6 if 0 <= t < .62 else max(1.58 * (1 - t) / .38, HIDDEN) if 0 < t < 1 else HIDDEN)
    return tuck(ps)


def tuck(ps):
    """Solid effects that a frame does not show go inside the body."""
    for n in SOLID:
        if n not in ps.out or np.isscalar(ps.out[n]['scale']) and ps.out[n]['scale'] < .02:
            ps.place(n, ps.point(SP[IN_BODY], J[IN_BODY]), scale=HIDDEN)
    return ps.out


def bake(name, fn, L, frames, **kw):
    """Work out every frame in `frames`; effect bones, which snap on and off, are keyed on every frame."""
    keys = {}
    for f in range(L + 1):
        o = fn(f, L)
        keys[f] = o if f in frames or f in (0, L) else {b: k for b, k in o.items() if b.startswith(('fx', 'arc'))}
    m.clip(name, L, keys, **kw)


bake('idle', idle, 90, set(range(0, 91, 3)), loop=True)
bake('attack', attack, 66, set(range(0, 67, 2)) | set(range(24, 42)), hit=30)
bake('defend', defend, 62, set(range(0, 63, 2)) | set(range(27, 41)), guard=(12, 46))
# ---------------------------------------------------------------- summon: the storm ball opens and the dragon unrolls out of it
def summon(f, L=66):
    x = f / L
    P, H = path_at(f, [(0, COIL), (12, COIL), (33, WIND), (41, WIND), (66, REST)], lag=5)
    on = float(kf(f, (0, 1), (13, 1), (31, 0)))
    ps0 = Pose()
    lay(ps0, P, H)
    guard_ = ps0.point(m.bones['armR1'][2], HEADS['armR1']) + unit(np.array((-.75, -.95, .05))) * .80
    high = kf(f, (24, PEARL_AT), (35, (-.92, -.96, 2.34)), (43, (-.92, -.96, 2.36)), (62, PEARL_AT))
    roar = float(kf(f, (24, 0), (32, 1), (45, 1), (55, 0)))
    ps = act(x, P, H, wave=float(kf(f, (0, .2), (14, .25), (40, .6), (66, 1))),
             turn=(12 * on - 13 * roar, 0, 5 * roar * math.sin(f * .55)), jaw=float(kf(f, (0, -9), (22, -9), (32, 20), (44, 19), (55, 0))),
             at=high * (1 - on) + guard_ * on, left=kf(f, (24, (0, 0, 0)), (36, (.12, -.05, .20)), (45, (.12, -.05, .20)), (60, (0, 0, 0))),
             gust=float(kf(f, (0, 0), (14, 0), (24, 1.5), (34, -.4), (40, .9), (54, -.3), (66, 0))), stir=float(kf(f, (0, .6), (30, 1.7), (46, 1.5), (66, 1))),
             glow=1 + .25 * on + .35 * roar, halo=1 + .5 * roar, tuck=on)
    for i, (n, spec, yaw, at0, size) in enumerate(CLOUDS):              # the white wall wheels open and settles under him
        l, r = drift(ps, x, i)
        u = float(smoothstep(kf(f, (0, 1), (10, 1), (40, 0))))
        a = yaw * (1 - u) + (WALL[i] + 2.4 * f) * u
        w = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)) * (1.75 + .5 * math.sin(math.pi * u)) + (0, .16, 1.10 + .12 * math.sin(i * 2.1 + f * .12))
        q = (np.array(at0) + l) * (1 - u) + w * u + (0, 0, .4 * math.sin(math.pi * u))
        curl(ps, n, q, a, 360 * float(kf(f, (0, -1), (44, 0))), 1 + (.28 if i > 3 else .05) * u, yaw, drift(ps, x, i, 1 - u)[1])
        if i < 4:                                                       # the dark ones are torn away by the roar
            a = GATE[i] + 90 * i + 5 * f
            k = float(kf(f, (0, .95), (18, 1), (33, 0)))
            curl(ps, f'fx_storm{i + 1}', np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)) * (2.2 + .9 * (1 - k)) + (0, .16, .7 + .5 * (1 - k)), a, -8 * f, max(k * .95, HIDDEN))
    for i, w in enumerate(((48, 53), (52, 57), (44, 48))):
        flicker(ps, f, i, w[0] <= f < w[1])
    ps.place('fx_link', np.array((0, .16, 1.3)), eul(0, 0, 3 * f), (.95 + .012 * f) if f in (6, 7, 9, 10, 15, 16, 18, 19) else HIDDEN)
    pc = ps.point('armR3', PEARL_AT)
    for i in (1, 2):                                                    # lightning runs into the raised pearl
        k = (f - 24 + 3 * (i - 1)) / 6
        ps.place(f'fx_gather{i}', pc, eul(0, 47 * math.floor(k), 61 * math.floor(k)), float(np.interp(k % 1, (0, .8, 1), (1.2, .45, .2))) if 24 <= f <= 41 else HIDDEN)
    ps.place('fx_flash', pc, eul(f * 31, f * 17, 0), float(np.interp(f, (31, 33, 36, 40, 44), (HIDDEN, .9, 1.1, .6, HIDDEN))))
    t = (f - 33) / 13
    ps.place('fx_ripple', ps.point('head', C.P[0]) + (0, -.5 - .6 * max(t, 0), 0), eul(-10), .35 + 1.3 * t ** .6 if 0 <= t < .7 else 1.40 * (1 - t) / .3 if 0 < t < 1 else HIDDEN)
    return tuck(ps)


bake('summon', summon, 66, set(range(0, 67, 2)))

if __name__ == '__main__':
    m.finish(ao=.42, card=dict(clip='idle', frame=66, yaw=-25, pitch=10, zoom=1.42))
