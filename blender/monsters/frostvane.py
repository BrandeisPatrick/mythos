"""Frostvane, Glacier Wyvern: a noble wyvern of ice. Long arched neck under a mane of fine icicles, a silver mask, horns swept back like a comb;
wings of ruby glass between silver fingers, with frost growing over the panes; breast plates in many layers; a tail that opens as a fan of blades.

Kit first (soft bodies, the same as in scorvane and oriflam), then skeleton, body, head, wings, fan, effects, moves.
Every finger of a wing has three bones; a pane shares the weights of the two fingers beside it, so wings fold, curl and close.
"""
import hashlib
import math
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import Act

V = lambda *a: np.array(a, float)
rad = math.radians
KIT, _POOL = 3, ThreadPoolExecutor(4)
vec = unit


def unit(a):
    a = np.asarray(a, float)
    return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)


# ================================================================ kit 1: soft bodies
# A body is a sum of smooth volumes (limbs along curves, ellipsoids) that flow into each other with a chosen radius.
# Its skin is laid with even quads and pulled exactly onto the surface, so no facet, dent or seam is left.

def pchip(x, y, q):
    """Smooth curve through the points that never overshoots. y: n or n x k."""
    x, y, q = np.asarray(x, float), np.asarray(y, float), np.asarray(q, float)
    if len(x) == 1:
        return np.broadcast_to(y[0], q.shape + y.shape[1:]).copy()
    h = np.diff(x)
    hh = h.reshape((-1,) + (1,) * (y.ndim - 1))
    d = np.diff(y, axis=0) / hh
    s = np.zeros_like(y)
    if len(x) > 2:
        a, b, w1, w2 = d[:-1], d[1:], 2 * hh[1:] + hh[:-1], hh[1:] + 2 * hh[:-1]
        with np.errstate(divide='ignore', invalid='ignore'):
            k = (w1 + w2) / (w1 / a + w2 / b)
        s[1:-1] = np.where(a * b > 0, k, 0)
    s[0], s[-1] = d[0] if len(x) == 2 else 0, d[-1] if len(x) == 2 else 0
    i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2)
    t = np.clip((q - x[i]) / h[i], 0, 1).reshape(q.shape + (1,) * (y.ndim - 1))
    hi = h[i].reshape(q.shape + (1,) * (y.ndim - 1))
    return (y[i] * (1 + 2 * t) * (1 - t) ** 2 + s[i] * hi * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) - s[i + 1] * hi * t * t * (1 - t))


class Limb:
    """A volume along a curve. r for each point: a number, (side, up) or (side, up, down). bones: a chain along it."""

    def __init__(s, path, r, k=.05, bones=None, up=(0, 0, 1), cap=1.0, cut=False, soft=.9):
        s.k, s.bones, s.up, s.cap, s.cut, s.soft = k, bones, unit(up), cap, cut, soft
        p = np.asarray(path, float)
        r = np.array([(q, q, q) if np.isscalar(q) else (q[0], q[1], q[-1]) for q in r], float)
        s.path, s.rad = p, r
        c = spline(p, 40)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        n = 160
        s.L, s.t = d[-1], np.linspace(0, d[-1], n)
        c = np.stack([np.interp(s.t, d, c[:, j]) for j in range(3)], 1)
        rr = pchip(d[::40], r, s.t)
        g = np.exp(-.5 * (np.arange(-20, 21) / 8) ** 2)
        g /= g.sum()

        def soften(a):  # evens out changes of curvature
            e = np.vstack([2 * a[0] - a[20:0:-1], a, 2 * a[-1] - a[-2:-22:-1]])
            return np.stack([np.convolve(e[:, j], g, 'valid') for j in range(a.shape[1])], 1)
        s.c, s.r = soften(c), np.maximum(soften(rr), .003)
        s.g = np.gradient(s.c, s.t[1], axis=0)
        s.d = unit(s.g)

    def mirrored(s):
        o = Limb.__new__(Limb)
        o.__dict__.update(s.__dict__)
        f = V(-1, 1, 1)
        o.path, o.c, o.d, o.g, o.up = s.path * f, s.c * f, s.d * f, s.g * f, s.up * f
        o.bones = [_flip(b) for b in s.bones] if s.bones else None
        return o

    def _lin(s, a, t):
        x = np.clip(t / s.L, 0, 1) * (len(s.t) - 1)
        i = np.minimum(x.astype(int), len(s.t) - 2)
        return a[i] + (a[i + 1] - a[i]) * (x - i)[:, None]

    def pos(s, t):
        """The curve itself, without corners between its samples."""
        h = s.t[1]
        x = np.clip(t / h, 0, len(s.t) - 1)
        i = np.minimum(x.astype(int), len(s.t) - 2)
        u = (x - i)[:, None]
        a, b, p, q = s.c[i], s.c[i + 1], s.g[i] * h, s.g[i + 1] * h
        return a + u * (p + u * (3 * (b - a) - 2 * p - q + u * (2 * (a - b) + p + q)))

    def near(s, x):
        q = s.c[::8]
        t = s.t[::8][np.argmin(((x[:, None] - q[None]) ** 2).sum(2), 1)] if len(x) else np.zeros(0)
        for _ in range(4):
            t = np.clip(t + ((x - s.pos(t)) * s._lin(s.d, t)).sum(1), 0, s.L)
        return t

    def __call__(s, x):
        """-> (distance to the surface, place along the curve)"""
        t = s.near(x)
        c, T, r = s.pos(t), unit(s._lin(s.d, t)), s._lin(s.r, t)
        U = unit(s.up - T * (T @ s.up)[:, None])
        S = np.cross(T, U)
        q = x - c
        a, b, w = (q * S).sum(1), (q * U).sum(1), (q * T).sum(1)
        rb = np.where(b > 0, r[:, 1], r[:, 2])
        rw = np.minimum(r[:, 0], np.minimum(r[:, 1], r[:, 2])) * s.cap
        return _ell(q, a / r[:, 0], b / rb, w / rw, r.min(1)), t

    def coords(s, x):
        """-> place along the curve (0..1), angle round it (0 = up side, 90 = +side), distance from the centre line"""
        t = s.near(x)
        T = unit(s._lin(s.d, t))
        U = unit(s.up - T * (T @ s.up)[:, None])
        q = x - s.pos(t)
        a, b = (q * np.cross(T, U)).sum(1), (q * U).sum(1)
        return t / s.L, np.degrees(np.arctan2(a, b)), np.hypot(a, b)

    def split(s, t):
        """How much each bone of the chain moves the skin at t."""
        B = _BONES
        if len(s.bones) == 1:
            return np.ones((len(t), 1))
        j = s.near(np.array([B[b][0] for b in s.bones[1:]]))
        W = [np.ones(len(t))]
        for tj in j:
            h = max(float(s._lin(s.r, np.array([tj]))[0].mean()) * s.soft, .012)
            W.append(np.minimum(smoothstep(t, tj - h, tj + h), W[-1]))
        W.append(np.zeros(len(t)))
        return np.stack([W[i] - W[i + 1] for i in range(len(s.bones))], 1)


class Ell:
    """An ellipsoid. rot in degrees about x, y, z."""

    def __init__(s, c, r, rot=(0, 0, 0), k=.05, bones=None, cut=False):
        s.c, s.r, s.k, s.bones, s.cut = V(*c), V(*((r,) * 3 if np.isscalar(r) else r)), k, bones, cut
        s.M = np.array(Euler([rad(a) for a in rot], 'XYZ').to_matrix())

    def mirrored(s):
        o = Ell(s.c * (-1, 1, 1), s.r, k=s.k, bones=[_flip(b) for b in s.bones] if s.bones else None, cut=s.cut)
        F = np.diag([-1., 1, 1])
        o.M = F @ s.M @ F
        return o

    def __call__(s, x):
        q = x - s.c
        a = q @ s.M / s.r
        return _ell(q, a[:, 0], a[:, 1], a[:, 2], s.r.min()), np.zeros(len(x))

    def split(s, t):
        return np.ones((len(t), 1))


def _flip(n):
    return n[:-2] + '.R' if n.endswith('.L') else n[:-2] + '.L' if n.endswith('.R') else n


def _ell(q, a, b, c, rmin):
    rho = np.sqrt(a * a + b * b + c * c)
    n = np.linalg.norm(q, axis=1)
    return np.where(rho > .02, (rho - 1) * n / np.maximum(rho, .02), -rmin)


_BONES = {}


class Body:
    def __init__(s, *prims):
        s.p = []
        for q in prims:
            s.p += q if isinstance(q, list) else [q]
        for q in s.p:  # a few points and a radius that surely hold the whole volume
            q.hull = (q.c[None], q.r.max()) if isinstance(q, Ell) else (q.c[::16], q.r.max() + q.L / 19)

    def field(s, x):
        d = s.p[0](x)[0]
        for q in s.p[1:]:
            # leave out the points this volume cannot touch
            low = np.sqrt(((x[:, None] - q.hull[0][None]) ** 2).sum(2).min(1)) - q.hull[1]
            i = np.nonzero(low < (q.k - d if q.cut else d + q.k))[0]
            if not len(i):
                continue
            a, e = d[i], q(x[i])[0]
            if q.cut:
                h = np.maximum(q.k - np.abs(a + e), 0) / q.k
                d[i] = np.maximum(a, -e) + h ** 3 * q.k / 6
            else:
                h = np.maximum(q.k - np.abs(a - e), 0) / q.k
                d[i] = np.minimum(a, e) - h ** 3 * q.k / 6
        return d

    def big(s, x):
        return np.concatenate(list(_POOL.map(s.field, np.array_split(x, max(1, len(x) // 6000)))))

    def pull(s, v, n=1):
        """Move points onto the surface."""
        e = 1e-4
        for _ in range(n):
            f = s.big(np.vstack([v] + [v + d for d in np.eye(3) * e])).reshape(4, -1)
            f, g = f[0], ((f[1:] - f[0]) / e).T
            v = v - g * (f / np.maximum((g * g).sum(1), .15))[:, None].clip(-.05, .05)
        return v, unit(g)

    def mesh(s, h=.02, relax=14, tau=.03, mat='skin', even=12):
        key = [h, relax, tau, even, KIT] + [(q.k, q.cut, q.bones, q.c.tobytes(), q.r.tobytes(), q.M.tobytes() if isinstance(q, Ell) else (q.up.tobytes(), q.cap, q.soft)) for q in s.p]
        key += [_BONES[b][0].tobytes() for q in s.p for b in q.bones or []]
        keep = os.path.join(tempfile.gettempdir(), 'skin_' + hashlib.sha1(repr(key).encode()).hexdigest() + '.npz')
        if os.path.exists(keep):  # an unchanged body need not be laid again
            z = np.load(keep)
            g = Geo(z['v'], z['f'], mat=mat, sharp=180).surface('smooth')
            if len(z['n']):
                g.w = ('fixed', [str(n) for n in z['n']], z['w'])
            g.chart = z['c']
            return g
        lo = np.min([(q.c - q.r.max()) if isinstance(q, Ell) else (q.c - q.r.max(1)[:, None]).min(0) for q in s.p if not q.cut], 0) - .05
        hi = np.max([(q.c + q.r.max()) if isinstance(q, Ell) else (q.c + q.r.max(1)[:, None]).max(0) for q in s.p if not q.cut], 0) + .05
        if abs(lo[0] + hi[0]) < 1e-6:  # keep both sides alike
            hi[0] = h * (math.ceil(hi[0] / h) + .5)
            lo[0] = -hi[0]
        n = [int(math.ceil((b - a) / h / 4)) * 4 + 1 for a, b in zip(lo, hi)]
        ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
        c = np.stack(np.meshgrid(*[a[::4] for a in ax], indexing='ij'), -1)
        D = s.big(c.reshape(-1, 3)).reshape(c.shape[:3])
        near = np.abs(D) < h * 13
        near[:-1] |= near[1:]; near[1:] |= near[:-1]
        near[:, :-1] |= near[:, 1:]; near[:, 1:] |= near[:, :-1]
        near[:, :, :-1] |= near[:, :, 1:]; near[:, :, 1:] |= near[:, :, :-1]
        ix = np.ix_(*[np.minimum(np.round(np.arange(n[j]) / 4).astype(int), D.shape[j] - 1) for j in range(3)])
        F, M = D[ix].copy(), near[ix]
        i = np.argwhere(M)
        F[M] = s.big(lo + i * h)
        In = F < 0
        # one point for each cell the surface passes through, one quad for each grid edge it cuts
        S = sum(In[a:n[0] - 1 + a, b:n[1] - 1 + b, c_:n[2] - 1 + c_].astype(int) for a in (0, 1) for b in (0, 1) for c_ in (0, 1))
        act = (S > 0) & (S < 8)
        idx = -np.ones(act.shape, int)
        idx[act] = np.arange(act.sum())
        v = lo + (np.argwhere(act) + .5) * h
        f = []
        for a in range(3):
            b, c_ = (a + 1) % 3, (a + 2) % 3
            sl = [slice(1, -1)] * 3
            sl[a] = slice(0, -1)
            s2 = [slice(1, -1)] * 3
            s2[a] = slice(1, None)
            A, B = In[tuple(sl)], In[tuple(s2)]
            e = np.argwhere(A != B)
            flip = A[A != B]
            e[:, b] += 1
            e[:, c_] += 1
            ob, oc = np.eye(3, dtype=int)[b], np.eye(3, dtype=int)[c_]
            q = np.stack([idx[tuple((e - o).T)] for o in (ob + oc, oc, 0 * ob, ob)], 1)
            q[~flip] = q[~flip][:, ::-1]
            f.append(q)
        f = np.vstack(f)
        f = f[(f >= 0).all(1)]
        ed = np.vstack([f[:, [j, (j + 1) % 4]] for j in range(4)])
        ed = np.vstack([ed, ed[:, ::-1]])
        deg = np.maximum(np.bincount(ed[:, 0], minlength=len(v)), 1)[:, None]
        v, nr = s.pull(v, 3)
        for _ in range(relax):
            l = np.stack([np.bincount(ed[:, 0], v[ed[:, 1], j], len(v)) for j in range(3)], 1) / deg - v
            v, nr = s.pull(v + .6 * (l - nr * (l * nr).sum(1)[:, None]))
        g = Geo(v, f, mat=mat, sharp=180).surface('smooth')
        if any(q.bones for q in s.p):
            k, names, w = s.weights(v, tau)
            for _ in range(even):  # let the pull of each bone fade evenly over the skin: no creases at the joints
                w = .4 * w + .6 * np.stack([np.bincount(ed[:, 0], w[ed[:, 1], j], len(v)) for j in range(w.shape[1])], 1) / deg
            w[w < np.sort(w, 1)[:, [-min(4, w.shape[1])]]] = 0
            g.w = (k, names, w / w.sum(1, keepdims=True))
        g.chart = s.charts(g)
        np.savez(keep, v=v, f=f, c=g.chart, n=np.array(g.w[1] if g.w else []), w=g.w[2] if g.w else np.zeros(0))
        return g

    def charts(s, g):
        """For each face, which volume and bone it belongs to: the texture is cut between them, so no two parts overlap."""
        c = np.array([g.v[list(q)].mean(0) for q in g.f])
        w = np.argmin([q(c)[0] if not q.cut else np.full(len(c), 9.) for q in s.p], 0) * 100
        return w + s.weights(c)[2].argmax(1) if g.w else w

    def weights(s, x, tau=.03):
        names, D, W = [], [], []
        for q in s.p:
            if q.bones:
                d, t = q(x)
                D.append(d)
                W.append((q.bones, q.split(t)))
                names += [b for b in q.bones if b not in names]
        D = np.array(D)
        I = np.exp(-np.maximum(D - D.min(0), 0) / tau)
        out = np.zeros((len(x), len(names)))
        for i, (b, w) in enumerate(W):
            for j, n in enumerate(b):
                out[:, names.index(n)] += I[i] * w[:, j]
        out /= out.sum(1, keepdims=True)
        if len(names) > 4:
            cut = np.sort(out, 1)[:, -4]
            out[out < cut[:, None]] = 0
        out[out < .02] = 0
        out /= out.sum(1, keepdims=True)
        return ('fixed', names, out)

    def cast(s, p, d, far=1.0):
        """Where a ray meets the surface: (point, normal)."""
        p, d = np.atleast_2d(np.asarray(p, float)), unit(d)
        x = p.copy()
        for _ in range(60):
            x = x + d * (s.field(x)[:, None] * .7)
        return s.pull(x, 1)


def two(*prims):
    """The parts and their mirror images."""
    out = []
    for q in prims:
        out += [q, q.mirrored()]
    return out


# ================================================================ the monster
class Figure(Monster):
    def _weights(s, g):
        if g.w[0] == 'fixed':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        if g.w[0] == 'map':
            return g.w[1]
        return super()._weights(g)

    def add(s, geo, *a, **k):
        geo = geo.copy()
        if geo.surf is None and not geo.mat.startswith(('fx', 'glow')):
            geo.surface('smooth')
        return super().add(geo, *a, **k)


m = Figure('frostvane', 'Frostvane, Glacier Wyvern', deck='Dragon', attribute='WATER', type='Dragon', level=6,
           atk=2300, defense=1900, accent='#8fe8ff', range='ranged',
           lore='Sailors swore the silver vane on the northern cape always pointed towards the coming winter. '
                'They were right to fear the day it turned its head and looked at them.')
_BONES = m.bones
D0, D1, D2, D3 = '#4c0a1a', '#96162e', '#cc2a40', '#ee6a70'              # crimson hide, dark to light
S0, S1, S2, S3 = '#74839f', '#aebcd3', '#dfe8f5', '#ffffff'              # silver
I0, I1, I2 = '#79cbe8', '#c4eefa', '#f6feff'                              # ice
W0, W1, W2, W3 = '#560818', '#a81028', '#d42a42', '#f58c98'              # ruby glass
CLAW, EYE_ = '#5f6d88', '#8fe8ff'
flip = V(-1, 1, 1)

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('beast', (0, 0, 0), (0, 0, .3), 'root')                           # carries the body; the effects stay on the ground bone
m.bone('hips', (0, .30, 1.20), (0, .02, 1.32), 'beast')
m.bone('chest', (0, .02, 1.32), (0, -.32, 1.50), 'hips')
NK = [V(0, -.34, 1.53), V(0, -.60, 1.66), V(0, -.74, 1.87), V(0, -.71, 2.10), V(0, -.69, 2.30), V(0, -.80, 2.46)]
neck = m.chain('neck', NK, 'chest')
HP, HK_ = NK[-1], 1.62
hp = lambda x, y, z: HP + (V(x, y, z) - V(0, -.15, 1.67)) * HK_           # the head is drawn small about its nape
m.bone('head', HP, hp(0, -.43, 1.62), neck[-1])
m.bone('jaw', hp(0, -.20, 1.655), hp(0, -.42, 1.60), 'head')
TL = [V(0, .46, 1.15), V(0, .80, 1.06), V(0, 1.14, 1.02), V(0, 1.47, 1.07), V(0, 1.76, 1.20), V(0, 1.98, 1.40)]
tail = m.chain('tail', TL, 'hips')
HJ, KN, HK, BL = V(.19, .22, 1.18), V(.31, -.14, .84), V(.31, .23, .45), V(.31, .04, .095)
m.bone('thigh.L', HJ, KN, 'hips'); m.bone('shin.L', KN, HK, 'thigh.L'); m.bone('meta.L', HK, BL, 'shin.L'); m.bone('toes.L', BL, BL + V(0, -.24, -.04), 'meta.L')
SH, EL, WR = V(.23, -.20, 1.58), V(.68, .24, 1.95), V(1.04, -.04, 2.40)
m.bone('arm1.L', SH, EL, 'chest'); m.bone('arm2.L', EL, WR, 'arm1.L')
# the wing: a plane through the wrist, five fingers in it like the ribs of a fan
UX = unit(V(.95, .24, .10)); WN = unit(np.cross(UX, V(0, .15, 1))); WN = WN if WN[1] < 0 else -WN      # its front looks forward
UY = np.cross(WN, UX); UY = UY if UY[2] > 0 else -UY
ANG, LEN, DROOP, SEG = [34, 6, -26, -56, -84], [1.36, 1.56, 1.52, 1.36, 1.14], 7.0, 3
fdir = lambda a: UX * cos(rad(a)) + UY * sin(rad(a))
FB = []                                                                  # joints of every finger
for i in range(5):
    p = [WR + fdir(ANG[i]) * .02]
    par = 'arm2.L'
    for k in range(SEG):
        p.append(p[-1] + fdir(ANG[i] - DROOP * k) * LEN[i] / SEG)
        par = m.bone(f'f{i}{k}.L', p[-2], p[-1], par)
    FB.append(np.array(p))
WEB = [EL, EL + unit(V(.10, .42, -.90)) * .48, EL + unit(V(.10, .42, -.90)) * .92]
m.bone('web0.L', WEB[0], WEB[1], 'arm2.L'); m.bone('web1.L', WEB[1], WEB[2], 'web0.L')
FANO, FANU = TL[-1], unit(V(0, .62, .78))
NV = 7
VA = np.linspace(-66, 66, NV); VL = .92 - .0044 * np.abs(VA)
for i in range(NV):
    d = FANU * cos(rad(VA[i])) + V(1, 0, 0) * sin(rad(VA[i]))
    m.bone(f'vane{i}', FANO, FANO + d * VL[i], tail[-1])
m.mirror_bones()

# ---------------------------------------------------------------- the soft body
torso = Limb([(0, .44, 1.13), (0, .20, 1.22), (0, -.08, 1.35), (0, -.29, 1.48), (0, -.42, 1.57)], [(.165, .165), (.200, .185), (.250, .225), (.235, .205), (.155, .145)], k=.09, bones=['hips', 'chest'], up=(0, .3, 1))
keel = Ell((0, -.33, 1.385), (.155, .155, .165), k=.12, bones=['chest'])
throat = Limb([(0, -.26, 1.50), *NK[1:], (0, -.90, 2.50)], [(.175, .165), (.130, .124), (.100, .096), (.086, .083), (.082, .080), (.080, .078), (.074, .07)], k=.07, bones=['chest', *neck], up=(0, 1, .4))
tl = Limb([(0, .30, 1.19), *TL], [(.175, .165), (.150, .140), (.112, .105), (.084, .079), (.062, .058), (.046, .044), (.036, .036)], k=.10, bones=['hips', *tail])
thigh = Limb([(.155, .24, 1.19), (.275, .02, 1.05), KN], [(.150, .200), (.130, .170), (.078, .090)], k=.07, bones=['thigh.L'], up=(0, -1, .4))
shin = Limb([KN, (.312, .08, .635), HK], [(.074, .084), (.066, .080), (.045, .050)], k=.04, bones=['shin.L'], up=(0, -1, -.6))
meta = Limb([HK, (.31, .12, .26), BL], [(.043, .049), (.038, .042), (.050, .044)], k=.04, bones=['meta.L'], up=(0, -1, 0))
toe = lambda x, y, r: Limb([(.31, .04, .085), (.31 + x * .55, y * .55 + .02, .066), (.31 + x, y, .040)], [r, r * .92, r * .72], k=.030, bones=['toes.L'])
TOES = ((-.115, -.205, .040), (0, -.265, .044), (.120, -.195, .040), (.0, .190, .035))
arm1 = Limb([(.13, -.18, 1.55), (.27, -.13, 1.62), (.48, .08, 1.79), EL], [(.130, .125), (.104, .100), (.074, .070), (.054, .054)], k=.09, bones=['arm1.L'])
arm2 = Limb([EL, (.86, .11, 2.17), WR], [(.055, .055), (.050, .050), (.040, .040)], k=.04, bones=['arm2.L'])
body = Body(torso, keel, throat, tl, *two(thigh, shin, meta, *[toe(*t) for t in TOES], arm1, arm2))
trunk = Body(torso, keel, throat, tl)
skin = body.mesh(.031, relax=24, tau=.045)


def shade(p, n):
    t = .44 + .26 * n[:, 2] + .06 * (p[:, 2] - 1.4) + .10 * n[:, 1]
    t -= .55 * smoothstep(p[:, 2], .50, .06) * (np.abs(p[:, 1]) < .6)
    return ramp([(0, D0), (.42, D1), (.74, D2), (1.05, D3)], np.clip(t, 0, 1.05))


skin.col[:, :3] = shade(skin.v, skin.normals())
m.add(skin)


def ride(g, p):
    """A stiff part that goes with the skin at p."""
    k, n, w = body.weights(np.atleast_2d(p))
    g.w = (k, n, np.tile(w[0], (len(g.v), 1)))
    return g


def on(limb, t, a, off=0.0, bd=None):
    """Points on the body round a limb: t 0..1 along it, a degrees round it (0 = its up side). -> points, normals"""
    t, a = np.broadcast_arrays(np.atleast_1d(np.asarray(t, float)), np.asarray(a, float))
    x = t * limb.L
    c, T = limb.pos(x), unit(limb._lin(limb.d, x))
    U = unit(limb.up - T * (T @ limb.up)[:, None]); S = np.cross(T, U)
    d = U * cos(np.radians(a))[:, None] + S * sin(np.radians(a))[:, None]
    r = limb._lin(limb.r, x).max(1)
    q, n = (bd or body).cast(c + d * (r * 1.35)[:, None], -d)
    return q + n * np.asarray(off, float).reshape(-1, 1) if np.ndim(off) else q + n * off, n


def band(limb, t0, t1, a0, a1, th, cols, na=11, taper=.35, mat='bone', bd=None, rim=None, mid=180):
    """One plate of a row, lying across a limb from the angle a0 to a1; its lower edge stands off over the next one."""
    a = np.linspace(a0, a1, na)
    k = np.abs(np.linspace(-1, 1, na))
    rows, c = [], []
    for q, o, col in ((0, .001, cols[0]), (.35, th * .75, cols[1]), (.80, th, cols[2]), (.97, th * .85, rim or cols[2]), (1.0, th * .30, rim or cols[2]), (.80, -.004, cols[0]), (.1, -.004, cols[0])):
        t = t0 + (t1 - t0) * (q * (1 - taper * k ** 2.2) + .12 * taper * k ** 2.2)
        p, n = on(limb, t, a, np.full(na, o) * (1 - .6 * k ** 4), bd)
        rows.append(p); c.append(np.tile(rgb(col), (na, 1)))
    G = np.array(rows).transpose(1, 0, 2)
    g = rings(list(G), True)
    cc = np.array(c).transpose(1, 0, 2).reshape(-1, 3)
    g.col[:len(cc), :3] = cc
    g.col[len(cc):, :3] = rgb(cols[1])
    return g.use(mat)


def scale_(p, n, d, L, W, th, stops=((0, D0), (.6, D2), (1, D3)), rim=S1, bend=10, mat='bone', pt=.35, sides=6, nn=5, tilt=.16, w=None):
    """One plate of a row: root under the plate above, a silver rim, its tip a little off the skin."""
    d = np.asarray(d, float)
    g = petal(p - unit(d) * L * .10, unit(d - n * (d @ n)) + n * tilt, n, L, W, bend, bud(nn, pt, .72, .45), th, -.30, sides)
    tone(g, list(stops), stops[0][1], rim, .10)
    if w:
        g.w = None
        return g.use(mat), w
    return ride(g.use(mat), p)


# ---- the breast: one bright row in the middle, three layers of rimmed plates on each side of it
def row(limb, n, t0, t1, wide, th, over=1.45):
    e = np.linspace(t0, t1, n + 1)
    for i in range(n):
        w = wide((i + .5) / n)
        g = band(limb, e[i], e[i] + (e[i + 1] - e[i]) * over, 180 - w, 180 + w, th, (S0, S2, S3), na=9, rim='#a9c9e6', bd=trunk)
        m.add(ride(g, on(limb, (e[i] + e[i + 1]) / 2, 180, 0, trunk)[0][0]))


row(throat, 13, .965, .20, lambda q: 34 + 10 * q, .014, 1.4)
row(torso, 8, .93, .10, lambda q: 30 + 10 * sin(pi * q) - 6 * q, .020, 1.4)
row(tl, 10, .08, .85, lambda q: 34 - 4 * q, .011, 1.4)
PL_ = ((0, D0), (.45, D1), (.85, D2), (1, D3))
for limb, n, t0, t1, L, sets in ((torso, 8, .95, .14, .185, ((44, 1.0), (72, 1.05), (100, 1.0), (126, .90))), (throat, 11, .93, .20, .135, ((48, .85), (80, .80)))):
    for j, (an, k) in reversed(list(enumerate(sets))):
        for i in range(n):
            t = t0 + (t1 - t0) * (i + .5 * (j % 2)) / n
            kk = k * (1 if limb is torso else .72 + .45 * i / n)
            for q in (1, -1):
                p, nr = on(limb, np.array([t, t - .012]), 180 + q * an, 0, trunk)
                m.add(scale_(p[0], nr[0], p[1] - p[0], L * kk * 1.15, L * kk * .92, .020, PL_, S1 if j else S2, 12, pt=.42))
# ---- along the back: a keel of silver-edged plates and a smaller row on each side, from the withers to the fan
for limb, n, t0, t1, s0, s1 in ((torso, 7, .90, .12, .165, .170), (tl, 14, .10, .95, .165, .065)):
    for i, t in enumerate(np.linspace(t0, t1, n)):
        L = s0 + (s1 - s0) * i / (n - 1)
        for an, k in (((0, 1.0), (40, .78), (-40, .78)) if limb is torso or i < 11 else ((0, 1.0),)):
            tt = t + (0 if an == 0 else (t1 - t0) / n * .5)
            p, nr = on(limb, np.array([tt, tt + .012 * np.sign(t1 - t0)]), an, 0, trunk)
            m.add(scale_(p[0], unit(nr[0]), p[1] - p[0], L * 1.35 * k, L * k, .020, ((0, D0), (.6, D1), (1, D2)) if an else ((0, D1), (.5, D2), (1, D3)), S2 if an == 0 else S0, tilt=.24 if an == 0 else .14, pt=.6 if an == 0 else .35))
# ---- shoulders, arms and thighs
for limb, sets, base, c_ in ((thigh, ((.20, 6, 84, .125), (.36, 7, 88, .120), (.52, 6, 84, .110), (.67, 5, 76, .098), (.81, 4, 66, .084)), -78, PL_), (arm1, ((.30, 5, 74, .110), (.44, 5, 72, .098), (.58, 4, 66, .085), (.72, 4, 62, .072), (.85, 3, 56, .060)), 15, PL_)):
    for t, n, sp, L in sets:
        for i in range(n):
            an = (i - (n - 1) / 2) * sp * 2 / n + base
            p, nr = on(limb, np.array([t, t + .02]), an)
            m.add(scale_(p[0], nr[0], p[1] - p[0], L * 1.45, L * 1.22, .018, c_, S0, 8, pt=.2), mirror=True)
for lay_, (off, L, W, cols) in enumerate(((0, .40, .31, ((0, D0), (.6, D1), (1, D2))), (.030, .29, .235, ((0, S0), (.5, S1), (1, S2))))):      # two great plates on each shoulder: crimson, over it silver
    c, d = SH + V(.06, .02, .115 + off), unit(V(.74, .46, .30))
    g = petal(c - d * .16, d, UP + V(0, -.30, 0), L, W, 46, bud(13, .55, .60, .45), .030, -.36, 16, 8, .012)
    m.add(tone(g, list(cols), cols[0][1], S3 if lay_ == 0 else S0, .11, None if lay_ == 0 else S0, .05).use('bone' if lay_ == 0 else 'metal'), 'arm1.L', mirror=True)


def ringed(limb, t, wd, th, bone, cols=(S0, S1, S2, S3), n=26, mirror=True):
    """A silver band round a limb with rolled lips."""
    a = np.linspace(0, 360, n, endpoint=False)
    R = [on(limb, np.full(n, t + dt * wd / limb.L), a, np.full(n, o * th))[0] for dt, o in ((-.5, -.3), (-.52, .7), (-.42, 1.05), (-.32, .62), (0, 1.0), (.32, .62), (.42, 1.05), (.52, .7), (.5, -.3))]
    g = rings(R)
    g.col[:, :3] = np.repeat([rgb(cols[i]) for i in (0, 1, 3, 1, 2, 1, 3, 1, 0)], n, axis=0)
    m.add(g.use('metal'), bone, mirror=mirror)


ringed(meta, .34, .046, .013, 'meta.L'); ringed(arm2, .52, .110, .015, 'arm2.L'); ringed(tl, .965, .060, .014, tail[-1], mirror=False)
for lb, bn, t0, t1, W in ((shin, 'shin.L', .86, -.02, .145), (meta, 'meta.L', .92, .50, .085)):      # greaves of silver
    P = np.array([on(lb, t, 0, .018)[0][0] for t in np.linspace(max(t0, 0), max(t1, 0), 13)]); N_ = np.array([on(lb, t, 0)[1][0] for t in np.linspace(max(t0, 0), max(t1, 0), 13)])
    k = np.linspace(0, 1, 13)
    if bn == 'shin.L':
        P[-1] += V(0, -.012, .050); P[-2] += V(0, -.010, .012)            # drawn out to a point over the knee
    g = sweep(P, N_, W / 2 * np.interp(k, [0, .2, .65, .88, 1], [.50, .74, 1, .74, .16]), .011, -.62, 16, .010)
    m.add(tone(g, [(0, S0), (.5, S1), (1, S2)], S0, S3, .13, S0, .06).use('metal'), bn, mirror=True)
for x, y, r in TOES:                                                     # talons
    tip = V(.31 + x, y, .040); d = unit(tip - V(.31, .04, .085)) * [1, 1, 0]
    m.add(rod(np.array([tip - d * .028 + UP * .006, tip + d * .040 + UP * .018, tip + d * .092 - UP * .010, tip + d * .118 - UP * .036]), [r * .82, r * .78, r * .42, .003], 12, 4).grad(S1, S3, tuple(-d)).use('metal'), 'toes.L', mirror=True)

# ================================================================ the head: a silver mask over a lean skull, narrow eyes of ice
HE = lambda c, r, **k: Ell(hp(*c), tuple(V(*r) * HK_), k=k.pop('k', .03) * HK_, bones=['head'], **k)
HL = lambda P, r, k=.03, b='head', **q: Limb([hp(*p) for p in P], [tuple(V(*(x if not np.isscalar(x) else (x, x))) * HK_) for x in r], k=k * HK_, bones=[b], **q)
skull = HE((0, -.200, 1.705), (.068, .098, .062))
stem = HL([(0, -.105, 1.60), (0, -.145, 1.665), (0, -.20, 1.70)], [(.052, .052), (.052, .052), (.05, .05)], .04, up=(0, 1, .2))
muz = HL([(0, -.24, 1.700), (0, -.32, 1.678), (0, -.395, 1.650), (0, -.440, 1.630)], [(.056, .046, .036), (.046, .038, .030), (.036, .030, .026), (.028, .020, .022)], .035)
cheek = HE((.046, -.195, 1.664), (.036, .064, .046), rot=(14, 0, 0))
brow = HL([(.042, -.150, 1.760), (.062, -.235, 1.752), (.052, -.310, 1.718), (.030, -.360, 1.694)], [.016, .022, .015, .008], .018)
nost = HE((.022, -.428, 1.648), (.008, .013, .007), rot=(-25, 0, 0), k=.010, cut=True)
sock = HL([(.058, -.325, 1.688), (.071, -.285, 1.703), (.074, -.235, 1.722)], [.008, .015, .009], .012, cut=True)
hbody = Body(skull, stem, muz, *two(cheek), *two(brow), *two(sock, nost))
hd = hbody.mesh(.0150, relax=16, tau=.03)
N = hd.normals()
hd.col[:, :3] = ramp([(0, D0), (.42, D1), (.72, D2), (1.05, D3)], np.clip(.50 + .30 * N[:, 2], 0, 1.05))
hd.tint('#16060f', np.exp(-(np.min([np.linalg.norm(hd.v * [f, 1, 1] - hp(*c), axis=1) for f in (1, -1) for c in ((.064, -.305, 1.694), (.071, -.275, 1.707), (.073, -.245, 1.718))], 0) / (.017 * HK_)) ** 4))
hd.w = None; m.add(hd, 'head')
jb = Body(HL([(0, -.185, 1.648), (0, -.27, 1.634), (0, -.36, 1.612), (0, -.424, 1.598)], [(.054, .014, .024), (.043, .012, .022), (.032, .010, .018), (.020, .007, .012)], .02, 'jaw'))
g = jb.mesh(.0150, relax=12); g.w = None
g.col[:, :3] = ramp([(0, S1), (.5, S2), (1, D2)], np.clip(.55 + .6 * g.normals()[:, 2] + 4 * (np.abs(g.v[:, 0]) - .03), 0, 1))
m.add(g, 'jaw')
for x, y, L in ((.022, -.410, .030), (.031, -.365, .020), (.037, -.325, .015)):
    z = 1.630 - (y + .410) * .35
    m.add(rod(np.array([hp(x, y, z), hp(x * 1.05, y - .003, z - L * .6), hp(x * .98, y + .002, z - L)]), [.0062 * HK_, .0050 * HK_, .0015], 8, 3).paint(I2).use('gem'), 'head', mirror=True)
    m.add(rod(np.array([hp(x * .82, y - .018, 1.604 - (y + .41) * .2), hp(x * .84, y - .019, 1.604 + L * .7 - (y + .41) * .2)]), [.0052 * HK_, .0015], 8, 3).paint(I2).use('gem'), 'jaw', mirror=True)
mid = hp(.074, -.278, 1.704)
m.bone('eye.L', mid, mid + V(0, .016, .08), 'head'); m.bone('eye.R', mid * flip, (mid + V(0, .016, .08)) * flip, 'head')
P = spline(np.array([hp(*p) for p in ((.0625, -.322, 1.687), (.0715, -.295, 1.6965), (.0755, -.262, 1.710), (.0745, -.232, 1.724))]), 5)
k = np.linspace(0, 1, len(P))
for s_, c_, dx, mt in ((1.0, '#4fc9f2', .005, 'glow:#4fc9f2'), (.48, '#e8fcff', .0105, 'glow:#d8f8ff')):
    m.add(sweep(P + V(dx, 0, 0), V(1, -.25, .15), np.maximum(.0088 * HK_ * s_ * sin(pi * (.06 + .88 * k)) ** .8, .001), .0055, 0, 10).paint(c_).use(mt), 'eye.L', mirror=True)


def face_pt(y, a, off):
    """Point over the head: y along it (small drawing), a degrees from the top round to the side."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float))
    zc = np.interp(-y, [.06, .20, .32, .44], [1.695, 1.700, 1.676, 1.634])
    c = np.array([hp(0, q, z) for q, z in zip(y, zc)])
    d = np.stack([sin(np.radians(a)), 0 * a, cos(np.radians(a))], 1)
    p, n = hbody.cast(c + d * .24, -d)
    return p + n * np.asarray(off, float).reshape(-1, 1) if np.ndim(off) else p + n * off, n


# the mask: one shell from the crown to the nose, cut out over the eyes, its rim rolled
Ys = np.linspace(-.105, -.452, 30)
edge_ = np.interp(-Ys, [.105, .15, .20, .24, .285, .33, .37, .41, .452], [58, 64, 56, 47, 44, 60, 92, 98, 84])
A_ = np.array([-1, -.94, -.86, -.62, -.36, -.16, 0, .16, .36, .62, .86, .94, 1])
rows, cs = [], []
for y, e in zip(Ys, edge_):
    p, n = face_pt(np.full(13, y), A_ * e, np.array([.004, .026, .031, .036, .033, .033, .035, .033, .033, .036, .031, .026, .004]))
    q, _ = face_pt(np.full(5, y), np.array([.8, .4, 0, -.4, -.8]) * e, -.004)
    rows.append([p, q])
    t = (-y - .105) / .347
    c = np.vstack([np.tile(rgb(x), (1, 1)) for x in (S0, S3, S1, S1, S2, S1, S3, S1, S2, S1, S1, S3, S0, S0, S0, S0, S0, S0)])
    cs.append(c * (1 - .10 * abs(t - .5)))
MP = np.array([a for a, _ in rows])
for _ in range(5):                                                       # the shell bridges the hollows of the skull
    E_ = MP[:, 1:-1].copy(); M_ = MP.copy()
    M_[1:-1] = (MP[:-2] + MP[2:]) / 2
    M_[:, 1:-1] = .5 * M_[:, 1:-1] + .25 * (MP[:, :-2] + MP[:, 2:])
    MP[:, 1:-1] = E_ + (M_[:, 1:-1] - E_) * .6
from mathutils.bvhtree import BVHTree as BVH_
g = rings([np.vstack([a, b]) for a, (_, b) in zip(MP, rows)], True); c = np.vstack(cs)
MASK = BVH_.FromPolygons([tuple(v) for v in g.v], g.f)


def mask_pt(y, a, off):
    p, n = face_pt(y, a, .20); q, k = [], []
    for x, d in zip(p, n):
        h_, n_, _, _ = MASK.ray_cast(Vector(x), Vector(-d)); n_ = np.array(n_) if h_ is not None else d
        q.append(np.array(h_) if h_ is not None else x - d * .17); k.append(n_ if n_ @ d > 0 else -n_)
    return np.array(q) + np.array(k) * off, np.array(k)


g.col = g.col; g.col[:len(c), :3] = c; g.col[len(c):, :3] = rgb(S1)
m.add(g.use('metal'), 'head')


def open_strip(P, N_, w, col, mat='bone', lift=.004):
    """A flat open strip along P on a surface with normals N_: an engraved line without hidden faces."""
    P, N_ = np.asarray(P, float), np.asarray(N_, float)
    T = np.gradient(P, axis=0); S_ = unit(np.cross(T, N_)); w = np.broadcast_to(np.asarray(w, float), len(P))[:, None]
    n = len(P)
    g = Geo(np.vstack([P - S_ * w + N_ * lift, P + N_ * lift * 1.5, P + S_ * w + N_ * lift]), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(2) for i in range(n - 1)], mat=mat, sharp=180).paint(col)
    if (g.normals()[n:2 * n] * N_).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g


for q in (1, -1):                                                        # engraved scrolls of frost on the mask
    for pts, w in ((((-.13, 20), (-.18, 34), (-.24, 26), (-.30, 24), (-.36, 34), (-.41, 48)), .0042), (((-.18, 34), (-.165, 46), (-.14, 48)), .0032), (((-.30, 24), (-.33, 14), (-.37, 13)), .0030), (((-.36, 34), (-.375, 52), (-.36, 64)), .0030)):
        f = spline(np.array([(y, a * q, 0) for y, a in pts]), 6)
        p, n = mask_pt(f[:, 0], f[:, 1], .003)
        for _ in range(4):
            p[1:-1] += ((p[:-2] + p[2:]) / 2 - p[1:-1]) * .6; n[1:-1] += ((n[:-2] + n[2:]) / 2 - n[1:-1]) * .6
        n = unit(n)
        kk = np.linspace(0, 1, len(p))
        m.add(open_strip(p, n, w * np.minimum(1, .3 + 3 * np.minimum(kk, 1 - kk)), '#5b86ad'), 'head')
p, n = mask_pt(np.array([-.205]), np.array([0.]), .004)
m.add(ring(.030, .008, 24, 8, sharp=180).scale(1, 1.5, 1).aim(p[0], n[0], V(0, -1, 0)).paint(S3).use('metal'), 'head')
m.add(ball((.027, .042, .019), 20, 12).aim(p[0], n[0], V(0, -1, 0)).grad('#1f8fc4', '#dffaff', 'y').use('gem'), 'head')
# the comb: four long horns on each side, one behind the other, all drawn back in the same curve
for i in range(4):
    s_ = 1 - .15 * i
    x0, y0, z0 = .030 + .016 * i, -.176 + .020 * i, 1.770 - .022 * i
    L = .40 * s_
    P = np.array([hp(x0, y0, z0), hp(x0 + .018 + .010 * i, y0 + L * .28, z0 + .060 - .012 * i), hp(x0 + .030 + .022 * i, y0 + L * .62, z0 + .098 - .026 * i), hp(x0 + .034 + .034 * i, y0 + L, z0 + .165 - .040 * i)])
    r = V(.0170, .0150, .0100, .0022) * HK_ * (1 - .10 * i)
    g = rod(P, r, 12, 6); u_ = unit(V(0, .8, .5))
    g.col[:, :3] = ramp([(0, S0), (.35, S1), (.75, S2), (1, I2)], smoothstep(g.v @ u_, (P @ u_).min(), (P @ u_).max()))
    m.add(g.use('metal'), 'head', mirror=True)
    m.add(ring(r[0] * 1.02, .006, 18, 6, sharp=180).aim(P[0] + (P[1] - P[0]) * .22, P[1] - P[0]).paint(D2).use('bone'), 'head', mirror=True)
for k_, (L, W, up1, z) in enumerate(((.130, .044, .34, 1.690), (.112, .040, .0, 1.668), (.086, .034, -.34, 1.650))):       # glass fins behind the jaw
    g = petal(hp(.066, -.150 + .006 * k_, z), V(.46, 1, up1), V(1, -.35, .1), L * HK_, W * HK_, -10, bud(11, .8, .45, .5), .014, -.22, 12, 14, .006)
    m.add(tone(g, [(0, W0), (.5, W1), (1, W3)], W0, S2, .14, S2, .08).use('gem'), 'head', mirror=True)

# ================================================================ the mane: icicles, fine and many, from the crown to the withers
rnd = np.random.default_rng(7)


def icicle(p, d, L, r, bend_, w, sides=6):
    d = unit(d)
    P = np.array([p - d * r * 1.2, p + d * L * .32 + bend_ * L * .02, p + d * L * .70 + bend_ * L * .10, p + d * L + bend_ * L * .22])
    g = tube(P, [r * .95, r, r * .62, .0035], sides, 2, cap='flat', sharp=180)
    g.col[:, :3] = ramp([(0, '#8fd4ee'), (.20, I1), (.5, I2), (1, '#ffffff')], smoothstep((g.v - p) @ d, -.02, L))
    g.use('gem')
    if w is None:
        m.add(ride(g, p))
    else:
        m.add(g, w)


NM = 18
for i in range(NM):
    q = i / (NM - 1)
    t = .97 - .80 * q
    for j, an in enumerate((0, 21, -21, 43, -43)):
        if abs(an) > 40 and i % 3 == 2:
            continue
        p, nr = on(throat, np.array([t - .016 * (j % 3), t - .016 * (j % 3) - .012]), an + rnd.uniform(-4, 4), 0, trunk)
        down = unit(p[1] - p[0])
        L = (.34 - .10 * q + .10 * sin(pi * min(1, q * 1.4))) * (1 - .0075 * abs(an)) * rnd.uniform(.78, 1.12)
        icicle(p[0], nr[0] * (.80 - .25 * q) + down * .75 + V(sin(rad(an)) * .25, .15, 0), L, .0255 * (1 - .004 * abs(an)) * rnd.uniform(.85, 1.1), V(0, .2, -1) + V(rnd.uniform(-.2, .2), 0, 0), None)
for i in range(9):                                                       # a crown of them between the horns
    y = -.150 + .055 * (i % 4) / 3; x = (i - 4) / 4 * .046
    p, n = face_pt(np.array([y]), np.array([math.degrees(math.atan2(x, .07))]), -.004)
    icicle(p[0], V(x * 4.2, 1, .62 - abs(x) * 5), rnd.uniform(.20, .32), .0210, V(0, .2, -.6), 'head')

# ================================================================ the wings of ruby glass
KB = {}


def seg_w(t, names):
    """Weights along a finger, t 0..1."""
    n = len(names); k = np.clip(np.asarray(t, float), 0, 1) * n
    return {b: (1.0 if i == 0 else smoothstep(k, i - .35, i + .35)) * (1 - (smoothstep(k, i + .65, i + 1.35) if i < n - 1 else 0)) * np.ones(np.shape(t)) for i, b in enumerate(names)}


class Line:
    """A rib of the wing: joints, bones."""

    def __init__(s, pts, names):
        s.p, s.n = np.asarray(pts, float), names
        f = spline(s.p, 12); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))])
        s.f, s.d = f, d / d[-1]

    def at(s, t):
        return np.stack([np.interp(t, s.d, s.f[:, c]) for c in range(3)], -1)


FIN = [Line(FB[i], [f'f{i}{k}.L' for k in range(SEG)]) for i in range(5)]
WEBL = Line(np.array(WEB), ['web0.L', 'web1.L'])
FLK = Line(np.array([(.215, -.10, 1.50), (.235, .12, 1.32), (.205, .34, 1.17)]), ['chest', 'hips'])


def both_(g):
    """Add a part with 'map' weights on both sides."""
    m.add(g)
    q = g.copy(); w = g.w[1]; q.w = None; q = q.mirrored(); q.w = ('map', {_flip(b): x for b, x in w.items()}, 0); m.add(q)


class Pane:
    """Glass between two ribs A and B; t0a, t0b: where it starts on them; scal: how deep the free edge is cut in."""

    def __init__(s, A_, B_, t0a, t0b, scal, belly):
        s.A, s.B, s.ta, s.tb, s.sc, s.be = A_, B_, t0a, t0b, scal, belly
        a, b = A_.at(np.array([.2, .9])), B_.at(np.array([.2, .9]))
        n = np.cross(a[1] - a[0], b[1] - a[1]); s.nr = unit(n if n[1] < 0 else -n)

    def tt(s, u, v):
        """Place on the ribs for u across 0..1 and v 0 (root) .. 1 (free edge)."""
        e = 1 - s.sc * 4 * u * (1 - u)
        return s.ta + (e - s.ta) * v, s.tb + (e - s.tb) * v

    def P(s, u, v, o=0.0):
        u, v, o = np.broadcast_arrays(*(np.asarray(x, float) for x in (u, v, o)))
        ta, tb = s.tt(u, v)
        a, b = s.A.at(ta), s.B.at(tb)
        return a * (1 - u)[..., None] + b * u[..., None] + s.nr * (o - s.be * sin(pi * u) * np.sqrt(np.maximum(v, 0)))[..., None]

    def W(s, u, v):
        ta, tb = s.tt(u, v); w = {}
        for L_, t, k in ((s.A, ta, 1 - u), (s.B, tb, u)):
            for b, x in seg_w(t, L_.n).items():
                w[b] = w.get(b, 0) + x * k
        return w

    def glass(s, tone_=0.0, th=.014):
        U_ = np.array([0, .10, .22, .35, .5, .65, .78, .90, 1])
        V_ = np.concatenate([np.linspace(0, .90, 11), [.945, .955, 1.0]])
        rows, cs, uu, vv = [], [], [], []
        for v in V_:
            rows.append(np.vstack([s.P(U_, v, th / 2), s.P(U_[::-1], v, -th / 2)]))
            for uq, face in ((U_, 0), (U_[::-1], 1)):
                k = np.clip(v * .82 + .20 * sin(pi * uq) - .06 + tone_, 0, 1)
                c = ramp([(0, W0), (.38, W1), (.74, W2), (1, W3)], k)
                if v > .95:
                    c = np.tile(rgb(S2), (len(uq), 1))
                cs.append(c); uu.append(uq); vv.append(np.full(len(uq), v))
        g = rings(rows, False)
        n, k = len(U_), len(V_)
        last = (k - 1) * 2 * n
        g.f += [(last + j, last + j + 1, last + 2 * n - 2 - j, last + 2 * n - 1 - j) for j in range(n - 1)]
        g.col[:, :3] = np.vstack(cs)
        fr = np.tile(np.concatenate([np.ones(n, bool), np.zeros(n, bool)]), k)
        if (g.normals()[fr] @ s.nr).sum() < 0:
            g.f = [x[::-1] for x in g.f]
        g.w = ('map', s.W(np.concatenate(uu), np.concatenate(vv)), 0)
        both_(g.use('gem'))

    def line(s, u, v, w, col, side=1, lift=.011, mat='bone'):
        """An open strip on the glass along (u, v), half width w in metres."""
        P = s.P(u, v, side * lift); T = np.gradient(P, axis=0); S_ = unit(np.cross(T, s.nr)); n = len(P)
        w = np.broadcast_to(np.asarray(w, float), n)[:, None]
        g = Geo(np.vstack([P - S_ * w, P + s.nr * side * .002, P + S_ * w]), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(2) for i in range(n - 1)], mat=mat, sharp=180).paint(col)
        if (g.normals() @ (s.nr * side)).sum() < 0:
            g.f = [q[::-1] for q in g.f]
        W = s.W(np.asarray(u, float), np.asarray(v, float)); g.w = ('map', {b: np.tile(x, 3) for b, x in W.items()}, 0)
        both_(g)

    def fern(s, u0, v0, v1, size, side, lean=0.0, pairs=5):
        """Frost on the glass: a stem from the free edge inwards, fronds on both sides that grow shorter."""
        t = np.linspace(0, 1, 7)
        us, vs = u0 + lean * t ** 1.5, v0 + (v1 - v0) * t
        s.line(us, vs, .0072 * (1 - .8 * t), I2, side)
        for k in range(pairs):
            q = (k + .4) / pairs
            uc, vc = u0 + lean * q ** 1.5, v0 + (v1 - v0) * q
            L = size * (1 - q) ** .8 + .02
            for sg in (1, -1):
                r = np.linspace(0, 1, 3)
                s.line(uc + sg * L * r, vc + (v1 - v0) * .42 * L / size * r ** .9, .0054 * (1 - .85 * r), I1 if k % 2 else I2, side)


PN = [Pane(FIN[i], FIN[i + 1], .05, .05, (.10, .12, .13, .12)[i], (.050, .070, .080, .070)[i]) for i in range(4)]
PN.append(Pane(FIN[4], WEBL, .05, .04, .12, .050))
PN.append(Pane(WEBL, FLK, .04, .02, .08, .030))
for i, pn in enumerate(PN):
    pn.glass((0, .03, 0, .03, 0, -.06)[i])
    if i < 5:
        for sd in (1, -1):
            pn.fern(.50, .93, .42, .20, sd, .02, 5)
            pn.fern(.22, .92, .62, .10, sd, .03, 3); pn.fern(.78, .92, .62, .10, sd, -.03, 3)
    if i < 5:                                                            # one fine silver bar across, like the leading of a window
        u = np.linspace(0, 1, 9)
        for sd in (1, -1):
            pn.line(u, .36 + .05 * sin(pi * u), .0068, S1, sd, .0105, 'metal')
for i, F_ in enumerate(FIN):                                             # the silver fingers
    t = np.linspace(0, 1, 15)
    g = tube(F_.at(t), np.stack([.026 * (1 - .66 * t), .030 * (1 - .66 * t)], 1), 10, 1, sharp=180)
    tt = np.array([np.argmin(((F_.f - v) ** 2).sum(1)) for v in g.v]); tt = F_.d[tt]
    g.col[:, :3] = ramp([(0, S0), (.3, S1), (.7, S2), (1, S3)], tt)
    g.w = ('map', seg_w(tt, F_.n), 0); both_(g.use('metal'))
    for k in (1, 2):                                                     # knuckles
        c = F_.p[k]; d = F_.p[k + 1] - F_.p[k - 1]
        q = lathe([(0, -.040), (.018, -.036), (.029, -.014), (.033, 0), (.029, .014), (.018, .036), (0, .040)], 14, 1, 180).scale(1 - .16 * (k - 1)).aim(c, d, FRONT).grad(S1, S3, 'z')
        m.add(q.use('metal'), F_.n[k], mirror=True)
    e = F_.p[-1]; d = unit(F_.p[-1] - F_.p[-2])                            # a spear point of ice at the end
    q = lathe([(0, -.03), (.016, -.025), (.028, .012), (.026, .040), (.012, .110), (0, .150)], 12, 2, 180).aim(e, d, FRONT)
    q.col[:, :3] = ramp([(0, S1), (.35, I0), (1, I2)], smoothstep((q.v - e) @ d, -.03, .15))
    m.add(q.use('gem'), F_.n[-1], mirror=True)
m.add(ball((.066, .060, .066), 20, 14).move(*WR).grad(S0, S3).use('metal'), 'arm2.L', mirror=True)
for a_, L in ((-18, .155), (14, .175), (46, .150)):                       # three hooked claws on the wrist
    d = unit(V(cos(rad(a_)) * .30, -1, sin(rad(a_)) * .9 + .15))
    m.add(rod(np.array([WR + d * .03, WR + d * L * .50 + UP * .022, WR + d * L * .85 - UP * .006, WR + d * L - UP * .050]), [.021, .019, .011, .002], 10, 4).grad(S1, S3, tuple(d)).use('metal'), 'arm2.L', mirror=True)
g = petal(aw_ := EL + (WR - EL) * .06, WR - EL, V(-.35, -1, .25), .46, .125, 0, bud(12, .5, .6, .45), .018, -.5, 14, 0, .010)      # a silver splint on the forearm
g.v += unit(V(-.35, -1, .25)) * .052
m.add(tone(g, [(0, S0), (.5, S1), (1, S2)], S0, S3, .13, S0, .06).use('metal'), 'arm2.L', mirror=True)

# ================================================================ the fan at the end of the tail: seven blades of glass in silver
FNN = unit(np.cross(V(1, 0, 0), FANU))
for i in np.argsort(-np.abs(VA)):
    d = FANU * cos(rad(VA[i])) + V(1, 0, 0) * sin(rad(VA[i]))
    off = FNN * (.012 * (3 - abs(i - 3)))
    g = petal(FANO + off + d * .02, d, FNN, VL[i], .205, 5, bud(17, .82, .16, .60), .022, -.26, 16, -8, .012)
    tone(g, [(0, W0), (.30, W1), (.70, W2), (1, W3)], None, S2, .13, S1, .07)
    m.add(g.use('gem'), f'vane{i}')
g = lathe([(0, -.075), (.050, -.060), (.070, -.010), (.062, .040), (.036, .062), (0, .070)], 26, 2, 180).aim(FANO, FANU, FRONT).grad(S0, S3, 'z')
m.add(g.use('metal'), tail[-1])
m.add(ball((.036, .036, .022), 18, 10).aim(FANO + FNN * .066, FNN, UP).grad('#1f8fc4', '#dffaff', 'y').use('gem'), tail[-1])
# ---- a gorget of silver leaves where neck and breast meet, a stone of ice on it
for lay_, (t, n, L, W) in enumerate(((.235, 13, .150, .092), (.270, 13, .120, .078))):
    for i in range(n):
        an = (i + .5 * lay_) * 360 / n
        if min(an % 360, 360 - an % 360) < 26:
            continue
        p, nr = on(throat, np.array([t, t - .012]), an, 0, trunk)
        m.add(scale_(p[0] + nr[0] * .014 * (1 + lay_), nr[0], p[1] - p[0], L, W, .015, ((0, S0), (.5, S1), (1, S2)), S3, 6, 'metal', .6, 8, 8, .22))
p, nr = on(throat, .262, 180, 0, trunk)
for z, r, c0, c1, mt in ((.050, 1.0, S1, S3, 'metal'),):
    g = lathe([(0, -.02), (.066, -.02), (.074, 0), (.066, .018), (.052, .020), (.046, .008), (0, .008)], 28, 1, 180).scale(1, 1.25, 1).aim(p[0] + nr[0] * z, nr[0], UP); m.add(ride(g.grad(c0, c1).use(mt), p[0]))
m.add(ride(ball((.046, .058, .034), 22, 12).aim(p[0] + nr[0] * .058, nr[0], UP).grad('#1f8fc4', '#dffaff', 'y').use('gem'), p[0]))

# ================================================================ light and ice of the moves
TGT = V(0, -6.2, 1.25)


def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def crystal_(L, r, cols, al=.97, foot=.30, n=6):
    """A long cut crystal along +Z about its middle; every facet one clean tone."""
    a = np.arange(n) * 2 * pi / n
    lv = [(0, 0), (r, foot * L), (r * .86, L * .62), (0, L)]
    v, f, c = [], [], []
    for j in range(n):
        tn = cols[j % len(cols)]
        for i in range(3):
            (r0, z0), (r1, z1) = lv[i], lv[i + 1]
            q = [(r0 * cos(a[j]), r0 * sin(a[j]), z0), (r0 * cos(a[(j + 1) % n]), r0 * sin(a[(j + 1) % n]), z0), (r1 * cos(a[(j + 1) % n]), r1 * sin(a[(j + 1) % n]), z1), (r1 * cos(a[j]), r1 * sin(a[j]), z1)]
            q = q[1:] if r0 == 0 else q[:3] if r1 == 0 else q
            k = len(v); v += q; f.append(tuple(range(k, k + len(q))))
            c += [np.append(mix(tn, '#ffffff', (.0, .10, .45)[i]), al)] * len(q)
    g = Geo(np.array(v) - (0, 0, L * .4), f, np.array(c), 'fx', 5)
    return g


RUBY = ('#e2233f', '#ff6a7c', '#b01030', '#ff93a0', '#d11a38', '#ffc6cc')
ICE_ = ('#8fdcf5', '#d6f6ff', '#5cbfe6', '#eefcff', '#7fd2f0', '#ffffff')


def flake(R, w=.05, col='#e8fbff', col2='#7fd8f6', al=.95, arms=6):
    """A star of frost in the XY plane: six arms with three pairs of barbs."""
    v, f, c = [], [], []

    def bar(p, q, w0, w1, c0, c1):
        p, q = np.array(p, float), np.array(q, float); d = q - p; d /= np.linalg.norm(d); s = np.array([-d[1], d[0]])
        k = len(v)
        for x, y, cc, a in ((p, w0, c0, al), (q, w1, c1, al)):
            v.extend([(*(x - s * y), 0), (*(x + s * y), 0)]); c.extend([np.append(rgb(cc), a)] * 2)
        f.append((k, k + 1, k + 3, k + 2))
    for i in range(arms):
        a = 2 * pi * i / arms + pi / 2; u = np.array([cos(a), sin(a)]); s = np.array([-u[1], u[0]])
        bar(u * R * .06, u * R, w * R, w * R * .25, col, '#ffffff')
        for t, L in ((.34, .20), (.56, .27), (.76, .17)):
            for sg in (1, -1):
                bar(u * R * t, u * R * (t + L * .62) + s * sg * R * L * .80, w * R * .72, w * R * .16, col, col2)
        b = a + pi / arms; h = np.array([cos(b), sin(b)]); e = np.array([cos(a + 2 * pi / arms), sin(a + 2 * pi / arms)])
        bar(u * R * .20, e * R * .20, w * R * .6, w * R * .6, col2, col2)
    return Geo(np.array(v, float), f, np.array(c), 'fx', 180)


# the storm: splinters of ruby that hang in the air before the wings
rs = np.random.default_rng(12)
SHARD = []
for i in range(36):
    g_ = (i * .618034) % 1
    a = 2 * pi * g_; r = math.sqrt((i + .6) / 36)
    H = V(2.55 * r * cos(a), -1.95 - 1.0 * (1 - r) + .28 * ((i * 7) % 5 - 2) / 2, 1.95 + 1.35 * r * sin(a))
    d = unit(TGT - H)
    n = fxb(f'fx_shard{i}', H, d)
    s_ = (1.0, .78, .60)[i % 3] * (1.12 - .3 * r)
    m.add(crystal_(.98 * s_, .115 * s_, RUBY if i % 4 else ICE_).aim(H, d, UP), n)
    SHARD.append((n, H, d, i))
WAKE = []
for i in range(7):                                                       # thin white lines of flight
    k = SHARD[i * 2 + 1]; H, d = k[1], k[2]
    n = fxb(f'fx_wake{i}', H, d, 1.0)
    L = np.linalg.norm(TGT - H)
    s1 = unit(np.cross(d, UP)); s2 = np.cross(d, s1)
    for s_ in (s1, s2):
        m.add(Geo(np.array([H - s_ * .03, H + s_ * .03, H + d * L + s_ * .004, H + d * L - s_ * .004]), [(0, 1, 2, 3)], np.array([[1, .75, .8, 0], [1, .75, .8, 0], [1, 1, 1, .9], [1, 1, 1, .9]], float), 'fx', 180), n)
    WAKE.append(n)
fxb('fx_bloom', TGT + V(0, .3, -.9))                                      # where they meet: a flower of red ice
bo = TGT + V(0, .3, -.9)
for i in range(15):
    a = 2 * pi * i / 15 + .2; k = i % 3
    d = unit(V(cos(a) * (.95, .65, .35)[k], sin(a) * (.95, .65, .35)[k] + .10, (.62, 1.0, 1.4)[k]))
    m.add(crystal_((1.15, 1.45, 1.75)[k], (.13, .15, .17)[k], RUBY if k != 1 else ICE_, .96, .35).aim(bo + d * .52, d, FRONT), 'fx_bloom')
fxb('fx_flake', TGT); m.add(flake(1.55, .045).aim(TGT + V(0, .25, 0), unit(V(0, 1, .35)), UP), 'fx_flake')
fxb('fx_burst', TGT); m.add(star(1.9, 8, .14, '#ffffff', '#ffb6c0').aim(TGT + V(0, .32, 0), unit(V(0, 1, .4)), UP), 'fx_burst')
fxb('fx_ring', TGT); m.add(disc_ring(1.25, .20, 56, '#ffffff', '#8fe0f8', .95, 0).aim(TGT + V(0, .3, 0), unit(V(0, 1, .5)), UP), 'fx_ring')
CHIP = []
for i in range(10):
    d = unit(V(cos(2.4 * i), .55 + .4 * sin(1.7 * i), .25 + .9 * ((i * 5) % 7) / 7))
    n = fxb(f'fx_chip{i}', TGT); CHIP.append((n, d))
    m.add(crystal_(.26, .036, RUBY if i % 2 else ICE_, .97, .3, 5).aim(TGT, d, UP), n)
# the shield of frost before the closed wings
GP = V(0, -1.75, 1.45)
fxb('fx_guard', GP); m.add(flake(1.62, .036).aim(GP, unit(V(0, -1, .08)), UP), 'fx_guard')
m.add(disc_ring(1.70, .10, 72, '#f4feff', '#8fe0f8', .95, .1).aim(GP, unit(V(0, -1, .08)), UP), 'fx_guard')
fxb('fx_pulse', GP); m.add(disc_ring(1.75, .22, 72, '#ffffff', '#8fe0f8', .95, 0).aim(GP + V(0, -.03, 0), unit(V(0, -1, .08)), UP), 'fx_pulse')
SPIKE = []
for i in range(9):                                                       # ice that grows out of the ground round it
    a = rad(-150 + 300 * i / 8) - pi / 2
    p = V(1.55 * cos(a), 1.55 * sin(a) - .25, 0); k = i % 3
    n = fxb(f'fx_spike{i}', p, UP, .4); SPIKE.append(n)
    d = unit(V(cos(a) * .30, sin(a) * .30, 1))
    for q, (dx, s_) in enumerate(((0, 1.0), (.17, .66), (-.16, .54), (.32, .36))):
        o = p + V(-sin(a), cos(a), 0) * dx
        m.add(crystal_((1.05, .72, .88)[k] * s_, .095 * (.6 + .4 * s_), ICE_ if (i + q) % 4 else RUBY, .95, .20).aim(o + d * (1.05, .72, .88)[k] * s_ * .36, unit(d + V(-sin(a), cos(a), 0) * dx * 1.6), FRONT), n)
fxb('fx_floor', (0, 0, .02))
m.add(flake(2.1, .028, '#dff8ff', '#8fe0f8', .9, 12).move(0, 0, .02), 'fx_floor')
m.add(disc_ring(2.15, .16, 72, '#ffffff', '#8fe0f8', .9, 0, .02), 'fx_floor')

# ================================================================ moves: whole poses as numbers, limbs set by true direction
BALL = {'.L': BL, '.R': BL * flip}
CEN = Vector((0, 0, 1.35))
REST = {'arm1': unit(EL - SH), 'arm2': unit(WR - EL)}
RUP = V(-.4, -.2, .9)
YS = 1 if np.cross(WN, UX) @ UY > 0 else -1


def frame_(p, s_):
    """Rotation matrix whose first axis is p, second the part of s_ square to it."""
    p = unit(p); s_ = np.asarray(s_, float); s_ = s_ - p * (s_ @ p)
    s_ = unit(s_) if np.linalg.norm(s_) > 1e-4 else unit(np.cross(p, V(.3, .5, .8)))
    return np.stack([p, s_, np.cross(p, s_)], 1)


def mapq(p0, s0, p1, s1):
    return Matrix((frame_(p1, s1) @ frame_(p0, s0).T).tolist()).to_quaternion()


BASE = dict(root=(0, 0, 0), turn=(0, 0, 0), hips=(0, 0, 0), hrot=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), nk2=(0, 0, 0), head=(0, 0, 0), jaw=(-4,), tail=(0, 0), fan=(1.0,),
            a1=tuple(EL - SH), a2=tuple(WR - EL), u=tuple(UX), n=tuple(WN), sp=(1.0,), cup=(0.,), b1=None, b2=None, v=None, k=None,
            fl=(0, 0, 0), fr=(0, 0, 0), free=(0,), lift=(0, 0), amp=(1.,))
PAIR = (('a1', 'b1'), ('a2', 'b2'), ('u', 'v'), ('n', 'k'))               # the right wing is given as if it were a left one


def P_(base=None, **k):
    p = dict(base or BASE)
    for a, b in PAIR:
        if a in k and b not in k:
            p[b] = None
    p.update(k)
    return p


def full_(p):
    p = dict(p)
    for a, b in PAIR:
        if p[b] is None:
            p[b] = p[a]
    return {k: V(*v) for k, v in p.items()}


def move(name, L, poses, keys=None, loop=False, step=2, cycles=1, gain=.5, **ev):
    fr = sorted(poses); F_ = {f: full_(poses[f]) for f in fr}
    T = np.arange(L + 1).astype(float)
    tab = {k: pchip(np.array(fr), np.array([F_[f][k] for f in fr]), T) for k in BASE}
    Q = lambda r_: Euler([rad(x) for x in r_], 'XYZ').to_quaternion()

    def live(a, f):
        p = {k: v[f] for k, v in tab.items()}
        w = 2 * pi * f / L * cycles
        R = Q(p['turn'])
        a._set('beast', R, Vector(p['root']) + CEN - R @ CEN)
        a._set('hips', Q(p['hrot']), Vector(p['hips'])); a._set('chest', Q(p['chest']))
        for i, b in enumerate(neck):
            a._set(b, Q(p['neck'] / 5 + p['nk2'] * (V(-1, -.5, .3, .8, .4)[i] / 2)))
        a._set('jaw', Q((p['jaw'][0], 0, 0))); a._set('head', Q(p['head']))
        for i, b in enumerate(tail):
            a._set(b, Q((p['tail'][0] / 5 + 1.6 * sin(w - .6 * i), 0, p['tail'][1] / 5 + 3.0 * sin(w - .7 * i + 1))))
        fn = np.array(FNN)
        for i in range(NV):
            q = Quaternion(Vector(-fn), rad(VA[i] * (p['fan'][0] - 1) + 1.5 * sin(w * 2 + i) * p['amp'][0])) if np.cross(FANU, V(1, 0, 0)) @ -fn > 0 else Quaternion(Vector(fn), rad(VA[i] * (p['fan'][0] - 1) + 1.5 * sin(w * 2 + i) * p['amp'][0]))
            a._set(f'vane{i}', q)
        H = a.d('hips'); hq = H.to_quaternion()
        for n, ky, li in (('.L', 'fl', 0), ('.R', 'fr', 1)):
            sg = 1 if n == '.L' else -1
            lift = Q((p['lift'][li], 0, 0)); free = float(p['free'][0])
            pl = BALL[n] + p[ky]
            wq = Quaternion().slerp(hq, free)
            ball_ = Vector(pl).lerp(H @ Vector(pl), free)
            a.reach('thigh' + n, 'shin' + n, 'meta' + n, ball_ + wq @ (lift @ Vector((HK - BL) * [sg, 1, 1])), wq @ Vector((.22 * sg, -1, .15)), wq @ lift)
            a.turn('toes' + n, wq @ Q((p['lift'][li] * -.35 * free, 0, 0)))
        cq = np.array(a.d('chest').to_quaternion().to_matrix())
        for nm, ks in (('.L', ('a1', 'a2', 'u', 'n')), ('.R', ('b1', 'b2', 'v', 'k'))):
            fl = V(1 if nm == '.L' else -1, 1, 1)
            d1, d2, U1, N1 = (unit(p[k]) for k in ks)
            N1 = unit(N1 - U1 * (N1 @ U1)); Y1 = np.cross(N1, U1) * YS
            for b, d in (('arm1', d1), ('arm2', d2)):
                a.turn(b + nm, mapq(REST[b] * fl, RUP * fl, cq @ (d * fl), cq @ (unit(np.cross(np.cross(d, N1), d) * 1e-3 + RUP) * fl)))
            f4 = None
            for i in range(5):
                an = 6 + (ANG[i] - 6) * p['sp'][0]
                for k in range(SEG):
                    e = rad(an - DROOP * k); d = U1 * cos(e) + Y1 * sin(e)
                    c = rad(p['cup'][0] * (k + .4) + p['amp'][0] * 2.2 * sin(w * 2 - .7 * k - .4 * i))
                    dd, nn = d * cos(c) + N1 * sin(c), N1 * cos(c) - d * sin(c)
                    r0 = fdir(ANG[i] - DROOP * k)
                    a.turn(f'f{i}{k}{nm}', mapq(r0 * fl, WN * fl, cq @ (dd * fl), cq @ (nn * fl)))
                    f4 = dd
            el = a.at('arm2' + nm, a.h['arm2' + nm]); hip = H @ Vector(V(.55, .50, .95) * fl)
            dw = unit(.55 * (cq @ (f4 * fl)) + .45 * unit(np.array(hip - el)))
            nw = cq @ (N1 * fl)
            for k in range(2):
                a.turn(f'web{k}{nm}', mapq(unit(WEB[1] - WEB[0]) * fl, WN * fl, dw, nw))
    soft = [dict(bones=[f'f{i}{k}{n}' for k in range(SEG)], w=.85, z=.5, gain=gain, amp=0, most=20) for i in range(5) for n in ('.L', '.R')] if gain else []
    m.clip(name, L, Act(m, L, keys or {}, live, soft, loop, step).done(), loop=loop, **ev)


def blink(K, *fr, shut=.10):
    for f in fr:
        for g_, k in ((f - 3, 1), (f, shut), (f + 4, 1)):
            for e in ('eye.L', 'eye.R'):
                K.setdefault(g_, {})[e] = dict(scale=(1, 1, 1) if k == 1 else (1, 1, k))
    return K


READY = P_(hips=(.03, .05, -.13), hrot=(4, 0, -8), chest=(2, 2, 4), neck=(-2, -4, 16), nk2=(22, 0, 0), head=(12, 0, 10), tail=(10, 34), fan=(1.0,), fl=(.03, -.30, 0), fr=(-.03, .16, 0),
           a1=(.62, .40, .66), a2=(.50, -.34, .80), u=(.88, .20, .40), n=(.16, -.96, .10), b1=(.72, .44, .48), b2=(.62, -.28, .70), v=(.93, .26, .26), k=(.22, -.95, .10))
BREATH = P_(READY, hips=(.03, .05, -.17), chest=(-2, 2, 5), neck=(-6, -4, 6), nk2=(28, 0, 0), head=(14, 0, 4), tail=(2, 14), fan=(1.10,), a1=(.66, .38, .70), a2=(.54, -.36, .80), u=(.90, .18, .36), n=(.16, -.96, .10), b1=(.76, .42, .52), b2=(.66, -.30, .70), v=(.94, .24, .22), k=(.22, -.95, .10))
move('idle', 90, {0: READY, 45: BREATH, 90: READY}, blink({}, 26, 68), loop=True, step=3, gain=.25)

ATT, HIT = 78, 46
RISE = P_(hips=(0, .16, -.02), hrot=(-22, 0, 0), chest=(-14, 0, 0), neck=(-16, 0, 0), nk2=(-6, 0, 0), head=(-6, 0, 0), jaw=(4,), tail=(-26, 0), fan=(1.25,), fl=(.03, -.30, 0), fr=(-.03, .16, 0),
          a1=(.42, .34, .90), a2=(.18, .10, .98), u=(.62, .34, .74), n=(.30, -.92, .24), cup=(-6,))
RISE2 = P_(RISE, hips=(0, .20, .02), a1=(.38, .42, .90), a2=(.14, .22, .98), u=(.56, .46, .74), n=(.34, -.88, .30), cup=(-10,))
SWEEP = P_(hips=(0, -.16, -.16), hrot=(12, 0, 0), chest=(8, 0, 0), neck=(16, 0, 0), nk2=(20, 0, 0), head=(-4, 0, 0), jaw=(20,), tail=(22, 0), fan=(.7,), fl=(.03, -.30, 0), fr=(-.03, .16, 0),
           a1=(.86, -.36, .36), a2=(.62, -.74, .26), u=(.80, -.58, .16), n=(-.52, -.80, .26), cup=(14,))
HANG_ = P_(hips=(0, .02, -.17), hrot=(2, 0, 0), chest=(0, 0, 0), neck=(18, 0, 0), nk2=(34, 0, 0), head=(4, 0, 0), jaw=(-4,), tail=(14, 0), fan=(.85,), fl=(.03, -.30, 0), fr=(-.03, .16, 0),
           a1=(.80, .16, .52), a2=(.72, -.36, .56), u=(.88, -.18, .30), n=(-.10, -.98, .14), cup=(5,), amp=(2.2,))
HANG2 = P_(HANG_, hips=(0, .10, -.20), hrot=(-4, 0, 0), chest=(-4, 0, 0), a1=(.76, .30, .56), a2=(.66, -.16, .70), u=(.86, .02, .44), n=(.06, -.98, .14), cup=(-3,), fan=(1.1,))
LOOSE = P_(SWEEP, hips=(0, -.24, -.20), neck=(34, 0, 0), nk2=(-10, 0, 0), head=(-16, 0, 0), jaw=(30,), a1=(.86, -.24, .46), a2=(.68, -.58, .44), u=(.82, -.44, .36), n=(-.42, -.88, .10), cup=(10,), fan=(1.35,))
LOOSE2 = P_(LOOSE, hips=(0, -.18, -.18), jaw=(14,))
K = blink({}, 66)
for i, (n, H, d, q) in enumerate(SHARD):
    sd = 1 if H[0] >= 0 else -1
    s0 = V(sd * (1.0 + .9 * rs.random()), -.75, 1.5 + 1.5 * rs.random()) - H
    t0 = 17 + i % 5; ph = 40 * i
    bob = lambda f: tuple(V(0, 0, .035 * sin(.35 * f + i)) + V(.02 * cos(.3 * f + 2 * i), 0, 0))
    fly = HIT - 6 + (i % 3)
    tilt = lambda f: (0, 9 * sin(.28 * f + i), 14 * (f - 26) / 14 + ph * 0)
    end = TGT + V(rs.uniform(-.45, .45), .2, rs.uniform(-.45, .45)) - H
    show(K, n, (t0, .15, tuple(s0), (40, 60, ph)), (t0 + 6, 1.10, (0, 0, 0), (0, 0, 0)), (28 + i % 3, 1.0, bob(28), tilt(28)), (33 + i % 3, 1.0, bob(34), tilt(34)), (fly - 2, 1.05, tuple(-d * .22), (0, 0, 0)), (HIT + (i % 3) - 1, (1.0, 1.25, 1.0), tuple(end), (0, 0, 0)))
for i, n in enumerate(WAKE):
    show(K, n, (HIT - 5 + i % 3, (1, .1, 1)), (HIT - 1 + i % 3, (1, 1, 1)), (HIT + 4 + i % 3, (.05, 1, .05)))
show(K, 'fx_floor', (17, .15, (0, -.4, 0)), (24, .85, (0, -.4, 0), (0, 0, 15)), (33, .95, (0, -.4, 0), (0, 0, 24)), (38, .02, (0, -.4, 0), (0, 0, 30)))
show(K, 'fx_burst', (HIT - 1, .2), (HIT + 2, 1.2), (HIT + 8, .04))
show(K, 'fx_flake', (HIT - 1, .15), (HIT + 4, 1.12, (0, 0, 0), (0, 14, 0)), (HIT + 14, 1.0, (0, 0, 0), (0, 26, 0)), (HIT + 20, .04, (0, 0, 0), (0, 34, 0)))
show(K, 'fx_ring', (HIT, .2), (HIT + 6, 1.25), (HIT + 11, 1.6), (HIT + 13, .02))
show(K, 'fx_bloom', (HIT, (.4, .05, .4)), (HIT + 4, (1.08, 1.12, 1.08)), (HIT + 8, 1.0), (HIT + 17, 1.0), (HIT + 23, (.6, .02, .6)))
for i, (n, d) in enumerate(CHIP):
    show(K, n, (HIT, .4), (HIT + 6, 1.4, tuple(d * 1.1), (90, 30 * i, 0)), (HIT + 14, 1.0, tuple(d * 1.7 - V(0, 0, .2)), (200, 30 * i, 80)), (HIT + 21, .05, tuple(d * 1.9 - V(0, 0, .8)), (280, 30 * i, 120)))
SWEEP['tail'] = (22, 0)
move('attack', ATT, {0: READY, 10: RISE, 15: RISE2, 21: SWEEP, 27: HANG_, 37: HANG2, 41: LOOSE, 48: LOOSE2, 60: P_(HANG_, amp=(1,)), ATT: READY}, K, step=1, gain=.45, hit=HIT)

DEF, GA, GB = 66, 14, 47
WRAP = P_(hips=(0, .16, -.24), hrot=(-10, 0, 0), chest=(2, 0, 0), neck=(26, 0, 0), nk2=(46, 0, 0), head=(14, 0, 0), tail=(-20, 90), fan=(.5,), fl=(.02, -.26, 0), fr=(-.02, .20, 0),
          a1=(.70, -.62, .40), a2=(-.02, -.88, .48), u=(-.24, -.24, -.94), n=(.10, -.99, .24), sp=(.66,), cup=(-3,), b1=(.68, -.50, .48), b2=(.02, -.78, .62), v=(-.20, -.14, -.96), k=(.10, -.99, .15), amp=(.2,))
SHUT = P_(WRAP, hips=(0, .28, -.29), hrot=(-15, 0, 0), chest=(-2, 0, 0))
OPEN_ = P_(HANG2, jaw=(10,), sp=(1.08,), amp=(.6,))
K = blink({}, 30, shut=.2)
show(K, 'fx_guard', (GA - 1, .1), (GA + 5, 1.05, (0, 0, 0), (0, 0, 0)), (27, 1.0, (0, 0, 0), (0, 6, 0)), (31, 1.10, (0, .10, 0), (0, 8, 0)), (36, 1.0, (0, 0, 0), (0, 10, 0)), (GB, 1.0, (0, 0, 0), (0, 15, 0)), (GB + 6, .04, (0, 0, 0), (0, 30, 0)))
show(K, 'fx_pulse', (27, .6), (31, 1.05), (36, 1.35), (39, .04))
for i, n in enumerate(SPIKE):
    k = abs(i - 4)
    show(K, n, (GA - 4 + k, (.7, .05, .7)), (GA + 1 + k, (1.05, 1.12, 1.05)), (GA + 4 + k, 1.0), (GB + k // 2, 1.0), (GB + 7 + k // 2, (.8, .03, .8)))
show(K, 'fx_floor', (GA - 5, .2), (GA + 4, .95, (0, 0, 0), (0, 0, 14)), (GA + 14, 1.0, (0, 0, 0), (0, 0, 20)), (GA + 19, .02, (0, 0, 0), (0, 0, 26)))
for i, (n, d) in enumerate(CHIP):
    o = GP - TGT; d2 = d * V(1, -.7, 1)
    show(K, n, (28, .4, tuple(o + d2 * .5)), (34, 1.3, tuple(o + d2 * 1.4), (90, 30 * i, 0)), (43, .05, tuple(o + d2 * 1.8 - V(0, 0, .6)), (220, 30 * i, 60)))
move('defend', DEF, {0: READY, 6: OPEN_, GA: WRAP, 27: WRAP, 30: SHUT, 37: WRAP, GB: WRAP, GB + 9: OPEN_, DEF: READY}, K, step=2, gain=.3, guard=(GA, GB))

SUM = 64
SLEEP = P_(WRAP, hips=(0, .16, -.50), hrot=(6, 0, 0), chest=(10, 0, 0), neck=(40, 0, 0), nk2=(60, 0, 0), head=(26, 0, 0), a1=(.76, -.56, .34), a2=(.12, -.84, .54), u=(-.16, -.66, -.73), n=(.10, -.75, .66), sp=(.6,), amp=(.1,))
STIR = P_(SLEEP, hips=(0, .16, -.42), neck=(26, 0, 0), head=(10, 0, 0), amp=(.6,))
CRY = P_(RISE, hips=(0, .10, .00), hrot=(-16, 0, 0), chest=(-12, 0, 0), neck=(-22, 0, 0), nk2=(-10, 0, 0), head=(-14, 0, 0), jaw=(30,), fan=(1.35,), a1=(.58, .36, .80), a2=(.44, .0, .90), u=(.86, .22, .46), n=(.20, -.96, .16), sp=(1.10,), cup=(-4,), amp=(1.6,))
CRY2 = P_(CRY, hips=(0, .06, -.04), chest=(-8, 0, 0), neck=(-14, 3, 10), a1=(.64, .36, .72), a2=(.50, -.10, .86), u=(.90, .20, .38), n=(.18, -.96, .12))
K = {}
for f, v in ((0, .06), (13, .06), (18, 1)):
    for e in ('eye.L', 'eye.R'):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
show(K, 'fx_floor', (2, .2), (11, .60, (0, 0, 0), (0, 0, 10)), (20, .66, (0, 0, 0), (0, 0, 18)), (28, 1.35, (0, 0, 0), (0, 0, 40)), (36, 1.75, (0, 0, 0), (0, 0, 54)), (42, .02, (0, 0, 0), (0, 0, 60)))
for i, n in enumerate(SPIKE):
    k = abs(i - 4)
    p0 = np.array(m.bones[n][0]); inn = tuple(-p0 * [.22, .22, 0])
    show(K, n, (1, (.9, .9, .9), inn), (17, 1.0, inn), (22, (1.1, 1.15, 1.1), inn), (29 + k // 2, (.9, .9, .9), (0, 0, 0)), (38 + k // 2, (.7, .03, .7), (0, 0, 0)))
o = V(0, -.6, 1.6) - TGT
show(K, 'fx_burst', (20, .1, tuple(o)), (24, .85, tuple(o)), (30, .03, tuple(o)))
for i, (n, d) in enumerate(CHIP):
    d2 = d * V(1.3, 1, 1)
    show(K, n, (20, .5, tuple(o)), (27, 1.6, tuple(o + d2 * 1.5), (90, 30 * i, 0)), (36, 1.1, tuple(o + d2 * 2.2 - V(0, 0, .2)), (200, 30 * i, 80)), (45, .05, tuple(o + d2 * 2.5 - V(0, 0, .9)), (280, 30 * i, 120)))
move('summon', SUM, {0: SLEEP, 10: SLEEP, 17: STIR, 25: CRY, 32: CRY, 43: CRY2, SUM: READY}, K, step=1, gain=.4)

if __name__ == '__main__':
    n = {}
    for g in m.parts:
        n[g.mat[:5]] = n.get(g.mat[:5], 0) + sum(len(q) - 2 for q in g.f)
    print('triangles', n)
    m.finish(soft=1, card=dict(clip='idle', frame=0, yaw=30, pitch=2, zoom=1.38), ao=0 if '--draft' in sys.argv else .5, ao_tint='#3a1030')
