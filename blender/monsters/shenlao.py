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


class SkyDragon(Monster):
    """Monster with one more kind of skinning: ('custom', names, matrix of vertices x names)."""

    def _weights(s, g):
        if g.w[0] == 'custom':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)


m = SkyDragon('shenlao', 'Shenlao, Storm Coil Dragon', deck='Dragon', attribute='WIND', type='Dragon', level=6,
              atk=2400, defense=2000, accent='#ffe14d', range='ranged',
              lore='Farmers beat their drums for rain and Shenlao beats back. Whatever the pearl in its claw has '
                   'counted, one spark for every dry field, falls in a single stroke.')

JADE_D, JADE, JADE_L, MINT, PEARL = '#063a30', '#0f7d57', '#2fb37c', '#9fe6c0', '#f3fbf0'
CRIM_D, CRIM, RED, FLAME, GOLDEN = '#5e0a1c', '#b3142b', '#ea3a2c', '#ff8a2b', '#ffd45e'
GOLD_D, GOLD, GOLD_L = '#8a5210', '#eeb02c', '#ffe08a'
CREAM, TAN, IVORY = '#fff1d2', '#d59a5c', '#fff6e0'
INK, SLATE, SKY, WHITE = '#26315e', '#7488ba', '#c3d6f0', '#ffffff'
BOLT, EDGE_V, NIGHT = '#ffe14d', '#6a5cff', '#2a2550'
rnd = np.random.RandomState(11)
DRAFT = '--draft' in sys.argv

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
    (1.74, 1.08, 2.25, .100, .100, (-.9, -.45, -.3)),
    (1.52, 1.24, 2.62, .074, .076, (-.8, -.5, -.3)),
    (1.45, 1.30, 2.94, .050, .052, (-.9, -.4, 0)),
    (1.58, 1.24, 3.20, .030, .032, (-1, -.3, .2)),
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
S_ARM, S_LEG, S_COLLAR = near(-.02, -.52, 1.75), near(.40, 1.26, 1.38), near(.12, -.46, 2.36)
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


owner = lambda items: np.repeat(np.arange(len(items)), [len(q[0]) for q in items])


def outward(v, f):
    """Turn a closed piece's faces outwards."""
    vol = 0
    for q in f:
        for j in range(1, len(q) - 1):
            vol += np.dot(v[q[0]], np.cross(v[q[j]], v[q[j + 1]]))
    return [q[::-1] for q in f] if vol < 0 else f


# A scale: a gold rim round a jade shield. Points are (across, along), along = 1 at the free tip.
_RIM = np.array([(-.40, -.22), (-.50, .22), (-.40, .62), (0, 1.0), (.40, .62), (.50, .22), (.40, -.22)])
_INN = np.array([(-.31, -.20), (-.385, .20), (-.29, .53), (0, .80), (.29, .53), (.385, .20), (.31, -.20)])
_FR = [(7 + i, 8 + i, i + 1, i) for i in range(6)] + [(21, 15 + i, 14 + i) for i in range(6)]


def scale(q, nr, d, w, l, base, tip, rim=GOLD, lift=.16, dome=.10, sd=1):
    """One overlapping scale at q: nr outwards, d towards its free tip."""
    d = unit(d - nr * np.dot(d, nr))
    e = np.cross(d, nr)
    up = lambda b: lift * l * np.clip(b + .2, 0, None) ** 1.3 + .003
    pt = lambda p, h: q + np.outer(p[:, 0] * w, e) + np.outer(p[:, 1] * l, d) + np.outer(up(p[:, 1]) + h * w, nr)
    c0 = np.array([[0, .28]])
    v = np.vstack([pt(_RIM, 0), pt(_INN, .055), pt(_INN, .03), pt(c0, .055 + dome)])
    t = np.clip(_INN[:, 1] + .2, 0, 1)
    r = col3(rim)
    c = np.vstack([np.outer(np.interp(_RIM[:, 1], [-.22, .3], [.55, 1]), r), np.outer(np.interp(_INN[:, 1], [-.2, .3], [.5, .9]), r),
                   mix(base, tip, t), [mix(base, tip, .55)]])
    return v, _FR, np.clip(c, 0, 1)


_SEC = np.array([(1, 0), (.42, .95), (-.35, .8), (-1, 0), (-.35, -.8), (.42, -.95)])


def lock(path, width, thick, flat, cols, K=6, base=.55, peak=.34, sec=_SEC, edge=.35):
    """A flame-shaped lock of mane. flat: the direction across its thin side. cols: colour stops along it.
    Returns verts, faces, colours and each vertex's place 0..1 along the lock."""
    p = spline(path, 6)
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


MANE = [(0, CRIM_D), (.25, CRIM), (.55, RED), (.8, FLAME), (1, GOLDEN)]


# ---------------------------------------------------------------- body
def body_hide():
    n = 12
    sg = np.append(np.arange(0, C.L, .10), C.L)
    an = np.linspace(-180, 180, n, endpoint=False)
    g = forge._stitch([C.skin(np.full(n, s), an, -.006)[0] for s in sg] + [C.P[-1:] - C.T[-1:] * .02], True, 180)
    ss = np.concatenate([np.repeat(sg, n), [C.L], [0.0]])[:len(g.v)]
    sn = np.sin(np.radians(np.concatenate([np.tile(an, len(sg)), [0, 0]])))[:len(g.v)]
    g.paint(JADE_D).tint(TAN, smoothstep(-sn, .3, .7))
    m.add(on_spine(g.surface('hide', .8), ss))


def body_scales():
    """Rows of overlapping shields, gold at the rim: deep jade on the back, paler down the flank, pearl patches."""
    out, sv = [], []
    row, s = 0, .10
    while s < C.L - .05:
        r = C.at('R', s).mean()
        w = np.clip(.034 + .235 * r, .040, .092)
        half = 128
        n = max(4, int(round(2 * math.radians(half) * r / w)))
        w = 2 * math.radians(half) * r / n
        l = w * 1.55
        for j in range(n):
            a = 90 + (j + .5 + .5 * (row % 2) - n / 2 - .25) * 2 * half / n
            q, nr = C.skin(s, a)
            back = math.sin(math.radians(a))
            tone = rnd.uniform(.86, 1.14)
            wave = .5 + .5 * math.sin(s * 2 * math.pi / 1.05 + (1 if math.cos(math.radians(a)) > 0 else -1) * back * 1.6)
            deep = float(np.clip(smoothstep(back, -.35, .8) * .85 + .15 * (1 - wave), 0, 1))
            base = mix(JADE, JADE_D, deep) * tone
            tip = mix(mix(MINT, JADE_L, smoothstep(back, -.4, .1)), JADE, deep * .9) * tone
            pearl = float(smoothstep(wave, .80, .97) * bell(back, .12, .34))
            pearl = max(pearl, .9 if rnd.rand() < .03 else 0)
            base, tip = mix(base, MINT, pearl * .75), mix(tip, PEARL, pearl)
            big = 1 + .10 * back
            out.append(scale(q - nr * .004, nr, -C.at('T', s) + np.cross(nr, C.at('T', s)) * rnd.uniform(-.06, .06), w * 1.16 * big, l * big,
                             np.clip(base, 0, 1), np.clip(tip, 0, 1), mix(GOLD, GOLD_D, deep * .55), lift=rnd.uniform(.13, .20)))
            sv.append(s)
        s += l * .60
        row += 1
    g = merge(out, 'bone', 32).surface('smooth', .7)
    m.add(on_spine(g, np.array(sv)[owner(out)]))
    print('scales', len(out), 'tris', len(out) * 18)


def body_scutes():
    """Belly plates like a stack of shells: rolled edge, dark groove, a rib down the middle."""
    out, sv = [], []
    s = .16
    A = np.linspace(-54, 54, 11)
    x = np.abs(A) / 54
    while s < C.L - .06:
        r = C.at('R', s).mean()
        ln = .034 + .26 * r
        prof = ((-.70, .004, .35), (-.20, .020, .75), (.42, .034, 1.0), (.62, .046, 1.06), (.92, .044, .98), (1.0, .002, .30))
        rows = []
        for t, off, sh in prof:
            st = np.clip(s + ln * (.5 * t + .34 * (1 - x ** 1.6) * max(t, 0)), 0, C.L)
            mid = .014 * bell(A, 0, 10) * (sh > .7)
            p, _ = C.skin(st, -90 + A * (1 - .06 * max(t, 0)), (off + mid) * (r / .24 * .6 + .4) * (1 - .6 * x ** 3))
            col = mix(mix(TAN, CREAM, np.clip(sh, 0, 1)), GOLD, smoothstep(x, .80, .92) * .75 + .55 * (abs(t - .62) < .01))
            rows.append((p, st, np.clip(col * (1 if sh > .4 else .62), 0, 1)))
        n = len(A)
        v = np.vstack([q[0] for q in rows])
        f = [((i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1, i * n + j) for i in range(len(rows) - 1) for j in range(n - 1)]
        out.append((v, f, np.vstack([q[2] for q in rows])))
        sv.append(np.concatenate([q[1] for q in rows]))
        s += ln * .92
    g = merge(out, 'skin', 45).surface('hide', .6, .6)
    # The first plate decides which way the faces point.
    nr = Geo(out[3][0], out[3][1]).normals()
    k = len(out[3][0]) // 2
    if nr[k] @ (out[3][0][k] - C.at('P', sv[3][k])) < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(on_spine(g, np.concatenate(sv)))
    print('scutes', len(out), 'tris', len(out) * 100)


# ---------------------------------------------------------------- mane along the back
NM = 9
S_M = np.linspace(.35, C.L - .25, NM)
for i, s in enumerate(S_M):
    p, _ = C.skin(s, 90)
    m.bone(f'mane{i + 1}', p, p + C.at('N', s) * .15 - C.at('T', s) * .12, at_s(s))


def mane_w(s, u, k0=.12):
    """Rooted in the spine, tips on the mane bones."""
    s, u = np.asarray(s, float), np.asarray(u, float)
    W = np.zeros((len(s), NS + 1 + NM))
    k = smoothstep(u, k0, 1) * .85
    W[:, :NS + 1] = spine_w(s) * (1 - k)[:, None]
    q = np.interp(s, S_M, np.arange(NM))
    i = np.clip(np.floor(q).astype(int), 0, NM - 2)
    fr = q - i
    r = np.arange(len(s))
    W[r, NS + 1 + i] += k * (1 - fr)
    W[r, NS + 2 + i] += k * fr
    # The exporter keeps four bones a vertex: drop the smallest here, so that nothing is lost there.
    cut = np.sort(W, axis=1)[:, -4][:, None]
    W = np.where(W >= cut, W, 0)
    return W / W.sum(1, keepdims=True)


def mane_h(s):
    return np.interp(s, [0, .5, 1.6, 3.5, 6.5, 8.6, C.L], [.40, .38, .33, .30, .27, .20, .13])


def body_mane():
    out, sv = [], []
    s, k = .16, 0
    while s < C.L - .10:
        h = mane_h(s)
        T, N, B = C.at('T', s), C.at('N', s), C.at('B', s)
        for a, z, lean in ((90, 1.0 if k % 2 else .82, 0), (66 if k % 2 else 114, .72, .55 if k % 2 else -.55), (108 if k % 2 else 72, .56, -.35 if k % 2 else .35)):
            q, nr = C.skin(s + rnd.uniform(-.02, .02), a, -.02)
            L_ = h * z * rnd.uniform(.9, 1.12)
            up = unit(nr + B * lean * .5)
            curl = rnd.uniform(.10, .30)
            pts = [q, q + up * L_ * .34 - T * L_ * .10, q + up * L_ * .56 - T * L_ * .46,
                   q + up * L_ * .56 - T * L_ * .88, q + up * L_ * (.60 + curl) - T * L_ * 1.26]
            flat = unit(B + nr * lean * .3)
            out.append(lock(pts, L_ * .36, L_ * .15, flat, MANE, K=5 if z > .6 else 4))
            sv.append(s)
        s += .10 + .06 * h / .3
        k += 1
    g = merge(out, 'cloth', 50).surface('feather', .8, .6)
    u = np.concatenate([q[3] for q in out])
    m.add(custom(g, mane_w(np.array(sv)[owner(out)], u), CHAIN + [f'mane{i + 1}' for i in range(NM)]))
    print('mane locks', len(out), 'tris', sum(len(q) - 2 for q in g.f))


body_hide()
body_scales()
body_scutes()
body_mane()

if __name__ == '__main__':
    for n in ('idle', 'attack', 'defend'):
        m.clip(n, 60, {}, loop=n == 'idle', **({'hit': 30} if n == 'attack' else {'guard': (12, 46)} if n == 'defend' else {}))
    m.finish(card=dict(clip='attack', frame=20, yaw=35, pitch=6))
