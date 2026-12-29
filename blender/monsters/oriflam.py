"""Oriflam, Banner Wyvern: a slender young wyvern that stands upright like a herald. Its arms are banner poles; from each hang three red and gold banners
with long swallow tails, every one on its own chain of bones, so that they stream by themselves. A plume like a knight's, a gold collar with a seal.

Kit first (soft bodies, the same as in scorvane), then skeleton, body, head, trim, banners, effects, moves.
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


m = Figure('oriflam', 'Oriflam, Banner Wyvern', deck='Dragon', role='small', attribute='FIRE', type='Dragon', level=4,
           atk=1600, defense=1400, accent='#ffb03a', range='melee', reach=3.0,
           lore='It was hatched in a chapel among the flags of armies nobody remembers. '
                'When it opens its wings, the living fall silent and the dead look round for their places in the line.')
_BONES = m.bones
D0, D1, D2, D3 = '#5c0c16', '#a81824', '#d8322e', '#f4704a'              # crimson hide, dark to light
CR, CR2, CR0 = '#ffe2a8', '#fff4d8', '#c98a48'                            # cream of the belly
AU0, AU1, AU2, AU3 = '#9a5c12', '#e0a02c', '#ffcf5a', '#fff0b4'           # gold
CL0, CL1, CL2 = '#8c1020', '#c81e2c', '#ea3f36'                           # the red cloth
CY0, CY1, CY2 = '#d88c1c', '#ffc040', '#ffe08a'                           # the gold cloth
CLAW, AMB = '#3a1a16', '#ffc23c'
flip = V(-1, 1, 1)
SIDES = ((1, '.L'), (-1, '.R'))

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('beast', (0, 0, 0), (0, 0, .3), 'root')                           # carries the body; the effects stay on the ground bone
m.bone('hips', (0, .13, .84), (0, .05, 1.00), 'beast')
m.bone('chest', (0, .05, 1.00), (0, -.04, 1.20), 'hips')
NK = [V(0, -.06, 1.22), V(0, -.145, 1.33), V(0, -.135, 1.45), V(0, -.105, 1.56), V(0, -.15, 1.67)]
neck = m.chain('neck', NK, 'chest')
m.bone('head', NK[-1], NK[-1] + V(0, -.28, -.05), neck[-1])
m.bone('jaw', (0, -.20, 1.655), (0, -.42, 1.60), 'head')
TL = [V(0, .20, .80), V(0, .36, .66), V(0, .56, .52), V(0, .79, .42), V(0, 1.03, .39), V(0, 1.26, .45), V(0, 1.44, .60)]
tail = m.chain('tail', TL, 'hips')
HJ, KN, HK, BL = V(.115, .09, .84), V(.185, -.10, .58), V(.185, .13, .315), V(.185, .02, .065)
m.bone('thigh.L', HJ, KN, 'hips'); m.bone('shin.L', KN, HK, 'thigh.L'); m.bone('meta.L', HK, BL, 'shin.L'); m.bone('toes.L', BL, BL + V(0, -.16, -.03), 'meta.L')
SH, EL, WR, PT = V(.135, .0, 1.19), V(.41, .15, 1.33), V(.67, .03, 1.60), V(1.12, .12, 1.93)
m.bone('arm1.L', SH, EL, 'chest'); m.bone('arm2.L', EL, WR, 'arm1.L'); m.bone('pole.L', WR, PT, 'arm2.L')
HANG = unit(V(.05, .30, -1))
NBAN = 6
BAN = {}                                                                 # name: (arm bone, top inner, top outer, length)
aw = lambda a, b, t: a + (b - a) * t
for nm, arm, a, b, L in (('A', 'pole', aw(WR, PT, .10), aw(WR, PT, .92), 1.36), ('B', 'arm2', aw(EL, WR, .10), aw(WR, PT, .20), 1.14), ('C', 'arm1', aw(SH, EL, .30), aw(EL, WR, .28), .80)):
    c = (a + b) / 2
    BAN[nm] = (arm, a, b, L)
    m.chain(f'ban{nm}', [c + HANG * L * t for t in np.linspace(0, 1, NBAN + 1)], arm + '.L', '.L')
CR_ = [V(0, -.10, 1.765), V(0, .04, 1.95), V(0, .24, 2.005), V(0, .42, 1.95), V(0, .58, 1.87)]
crest = m.chain('crest', CR_, 'head')
TH = unit(V(0, .75, .55))
pen = m.chain('pen', [TL[-1] + TH * t for t in np.linspace(.0, .56, 5)], tail[-1])
m.mirror_bones()

# ---------------------------------------------------------------- the soft body
torso = Limb([(0, .20, .78), (0, .10, .92), (0, .01, 1.08), (0, -.05, 1.20), (0, -.07, 1.28)], [(.115, .115), (.125, .115), (.150, .125), (.140, .120), (.095, .085)], k=.06, bones=['hips', 'chest'], up=(0, 1, .3))
breast = Ell((0, -.095, 1.155), (.115, .085, .125), k=.08, bones=['chest'])
throat = Limb([(0, -.02, 1.18), *NK[1:], (0, -.21, 1.70)], [(.105, .100), (.082, .078), (.068, .064), (.058, .056), (.056, .054), (.052, .050)], k=.05, bones=['chest', *neck], up=(0, 1, .2))
tl = Limb([(0, .10, .86), *TL], [(.115, .110), (.100, .095), (.078, .074), (.058, .056), (.044, .042), (.032, .031), (.024, .023), (.017, .017)], k=.07, bones=['hips', *tail])
thigh = Limb([(.095, .10, .86), (.165, -.01, .73), KN], [(.108, .135), (.092, .112), (.055, .062)], k=.05, bones=['thigh.L'], up=(0, -1, .4))
shin = Limb([KN, (.187, .04, .435), HK], [(.050, .056), (.044, .052), (.031, .034)], k=.03, bones=['shin.L'], up=(0, -1, -.6))
meta = Limb([HK, (.185, .07, .18), BL], [(.030, .034), (.026, .028), (.034, .030)], k=.03, bones=['meta.L'], up=(0, -1, 0))
toe = lambda x, y, r: Limb([(.185, .02, .058), (.185 + x * .55, y * .55 + .01, .045), (.185 + x, y, .026)], [r, r * .92, r * .72], k=.022, bones=['toes.L'])
TOES = ((-.075, -.135, .027), (0, -.175, .030), (.078, -.130, .027), (.0, .125, .024))
arm1 = Limb([(.085, .0, 1.18), (.17, .02, 1.205), (.29, .10, 1.26), EL], [(.082, .080), (.066, .064), (.048, .046), (.036, .036)], k=.06, bones=['arm1.L'])
arm2 = Limb([EL, (.53, .10, 1.46), WR], [(.037, .037), (.033, .033), (.026, .026)], k=.03, bones=['arm2.L'])
body = Body(torso, breast, throat, tl, *two(thigh, shin, meta, *[toe(*t) for t in TOES], arm1, arm2))
trunk = Body(torso, breast, throat, tl)
skin = body.mesh(.0185, relax=24, tau=.03)


def shade(p, n):
    """Crimson, lighter on what looks up and out, deep underneath; the feet and the end of the tail darken."""
    t = .46 + .26 * n[:, 2] + .10 * (p[:, 2] - .9) + .10 * n[:, 1]
    t -= .55 * smoothstep(p[:, 2], .34, .04) * (np.abs(p[:, 1]) < .4)
    t += .16 * np.exp(-((p[:, 2] - 1.2) / .16) ** 2) * (np.abs(p[:, 0]) > .1)
    return ramp([(0, D0), (.42, D1), (.72, D2), (1.05, D3)], np.clip(t, 0, 1.05))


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


# ---- belly: one broad ordered row from the throat to the root of the tail
def row(limb, n, t0, t1, wide, th, bones=None, grow=1.0, over=1.45, bd=None):
    e = t0 + (t1 - t0) * np.linspace(0, 1, n + 1) ** grow
    for i in range(n):
        w = wide((i + .5) / n)
        g = band(limb, e[i], e[i] + (e[i + 1] - e[i]) * over, 180 - w, 180 + w, th, (CR0, CR, CR2), rim='#f0b860', bd=bd)
        c = on(limb, (e[i] + e[i + 1]) / 2, 180, 0, bd)[0][0]
        m.add(ride(g, c))


row(throat, 9, .985, .30, lambda q: 40 + 22 * q, .010, over=1.4, bd=trunk)
row(torso, 7, .90, .10, lambda q: 46 + 6 * sin(pi * q) - 14 * q ** 2, .013, over=1.4, bd=trunk)
row(tl, 10, .06, .80, lambda q: 44 - 6 * q, .008, over=1.4, bd=trunk)


def scale_(p, n, d, L, W, th, stops=((0, D0), (.6, D2), (1, D3)), rim=AU1, bend=10, mat='bone', pt=.35, sides=7, nn=6):
    g = petal(p - unit(d) * L * .10, unit(np.asarray(d) - n * (np.asarray(d) @ n)) + n * .16, n, L, W, bend, bud(nn, pt, .72, .45), th, -.30, sides)
    tone(g, list(stops), stops[0][1], rim, .10)
    return ride(g.use(mat), p)


# ---- the back: a keel of pointed plates from the nape to the tail, a softer row on each side
for limb, n, t0, t1, s0, s1 in ((throat, 8, .90, .22, .060, .098), (torso, 5, .92, .30, .105, .110), (tl, 13, .12, .93, .105, .042)):
    for i, t in enumerate(np.linspace(t0, t1, n)):
        L = s0 + (s1 - s0) * i / (n - 1)
        for an, k in ((0, 1.0), (38, .80), (-38, .80)) if limb is not tl or i < 9 else ((0, 1.0),):
            tt = t + (0 if an == 0 else (t1 - t0) / n * .5)
            p, nr = on(limb, np.array([tt, tt + .01 * np.sign(t1 - t0)]), an)
            m.add(scale_(p[0], unit(nr[0] + (UP * .05)), p[1] - p[0], L * 1.35 * k, L * 1.0 * k, .014, ((0, D0), (.55, D1), (1, D2)) if an else ((0, D1), (.5, D2), (1, D3)), AU1 if an == 0 else AU0))
# ---- shoulders and thighs: rows of round scales under one large plate
for limb, bone, sets in ((thigh, 'thigh.L', ((.22, 6, 78, .078), (.37, 7, 82, .076), (.52, 6, 78, .070), (.67, 5, 72, .062), (.81, 4, 62, .054))), (arm1, 'arm1.L', ((.30, 4, 62, .064), (.46, 4, 62, .056), (.62, 3, 56, .048), (.77, 3, 56, .040)))):
    for r, (t, n, sp, L) in enumerate(sets):
        for i in range(n):
            an = (i - (n - 1) / 2) * sp * 2 / n + (-78 if limb is thigh else 20)
            p, nr = on(limb, np.array([t, t + .02]), an)
            m.add(scale_(p[0], nr[0], p[1] - p[0], L * 1.45, L * 1.25, .012, ((0, D0), (.6, D1), (1, D2)), AU0, 8, pt=.15), mirror=True)
for i, t in enumerate(np.linspace(.88, .34, 6)):                          # and along the ribs
    for an in (64, 90, 116):
        tt = t + (.045 if an == 90 else 0)
        p, nr = on(torso, np.array([tt, tt - .02]), an, 0, trunk)
        m.add(scale_(p[0], nr[0], p[1] - p[0], .092 - .004 * i, .070 - .003 * i, .012, ((0, D0), (.6, D1), (1, D2)), AU0, 8, pt=.2), mirror=True)
for lb, bn, t0, t1, W, an in ((shin, 'shin.L', .80, .02, .088, 0),):      # a greave with a gold rim on each shin
    P = np.array([on(lb, t, an, .012)[0][0] for t in np.linspace(t0, t1, 14)]); N_ = np.array([on(lb, t, an)[1][0] for t in np.linspace(t0, t1, 14)])
    k = np.linspace(0, 1, 14)
    g = sweep(P, N_, W / 2 * np.interp(k, [0, .2, .7, .9, 1], [.45, .72, 1, .80, .20]), .008, -.62, 16, .006)
    m.add(tone(g, [(0, D0), (.5, D1), (1, D2)], D0, AU2, .13, AU1, .05).use('bone'), bn, mirror=True)
for q, n in ((1, '.L'),):
    c, d = SH + V(.055, -.005, .062), unit(V(.80, .24, .10))              # a round shoulder plate of gold and red over each arm
    g = petal(c - d * .10, d, UP + V(0, -.25, 0), .235, .20, 52, bud(13, .30, .62, .45), .020, -.36, 16, 8, .010)
    m.add(tone(g, [(0, D1), (.6, D2), (1, D3)], D0, AU2, .13).use('bone'), 'arm1' + n, mirror=True)
    m.add(ball((.030, .030, .018), 18, 10).aim(c + V(.012, -.012, .034), unit(UP + V(.35, -.3, 0)), FRONT).grad(AU0, AU2).use('bone'), 'arm1' + n, mirror=True)

# ---- claws, spurs, gold on the shins and arms
for i, (x, y, r) in enumerate(TOES):
    tip = V(.185 + x, y, .026); d = unit(tip - V(.185, .02, .055)) * [1, 1, 0]
    m.add(rod(np.array([tip - d * .018 + UP * .004, tip + d * .026 + UP * .010, tip + d * .056 - UP * .010, tip + d * .070 - UP * .022]), [r * .80, r * .74, r * .42, .003], 12, 4).grad(CLAW, '#b0764a', tuple(-d)).use('bone'), 'toes.L', mirror=True)


def ringed(limb, t, wd, th, bone, cols=(AU0, AU1, AU2, AU3), n=28, mirror=True, bd=None, bulge=1.0):
    """A gold band round a limb with rolled lips."""
    a = np.linspace(0, 360, n, endpoint=False)
    R = [on(limb, np.full(n, t + dt * wd / limb.L), a, np.full(n, o * th), bd)[0] for dt, o in ((-.5, -.3), (-.52, .7), (-.42, 1.05), (-.32, .62), (0, .62 + .38 * bulge), (.32, .62), (.42, 1.05), (.52, .7), (.5, -.3))]
    g = rings(R)
    g.col[:, :3] = np.repeat([rgb(cols[i]) for i in (0, 1, 3, 1, 2, 1, 3, 1, 0)], n, axis=0)
    m.add(g.use('metal'), bone, mirror=mirror)


ringed(shin, .82, .046, .011, 'shin.L'); ringed(meta, .30, .030, .009, 'meta.L'); ringed(arm2, .50, .070, .011, 'arm2.L'); ringed(tl, .945, .040, .010, tail[-1], mirror=False)

# ================================================================ the head: narrow and noble, a gold chanfron, eyes like slits
skull = Ell((0, -.205, 1.705), (.070, .098, .066), k=.03, bones=['head'])
stem = Limb([(0, -.105, 1.60), (0, -.145, 1.665), (0, -.20, 1.70)], [(.056, .054), (.056, .056), (.05, .05)], k=.04, bones=['head'], up=(0, 1, .2))
muz = Limb([(0, -.24, 1.700), (0, -.33, 1.672), (0, -.415, 1.640), (0, -.468, 1.622)], [(.056, .046, .034), (.043, .036, .026), (.031, .028, .022), (.024, .020, .018)], k=.035, bones=['head'])
cheek = Ell((.045, -.195, 1.668), (.035, .062, .042), rot=(14, 0, 0), k=.03, bones=['head'])
brow = Limb([(.040, -.165, 1.762), (.060, -.240, 1.752), (.050, -.315, 1.716), (.028, -.365, 1.690)], [.016, .021, .014, .008], k=.018, bones=['head'])
nost = Ell((.022, -.452, 1.638), (.008, .013, .007), rot=(-25, 0, 0), k=.010, bones=['head'], cut=True)
sock = Limb([(.058, -.325, 1.688), (.071, -.285, 1.703), (.074, -.235, 1.722)], [.008, .015, .009], k=.012, bones=['head'], cut=True)
hbody = Body(skull, stem, muz, *two(cheek), *two(brow), *two(sock, nost))
hd = hbody.mesh(.0090, relax=16, tau=.02)
N = hd.normals()
t = .52 + .30 * N[:, 2] - .25 * smoothstep(-hd.v[:, 1], .36, .47)
hd.col[:, :3] = ramp([(0, D0), (.42, D1), (.72, D2), (1.05, D3)], np.clip(t, 0, 1.05))
hd.tint('#2a060c', np.exp(-(np.min([np.linalg.norm(hd.v * [f, 1, 1] - c, axis=1) for f in (1, -1) for c in (V(.064, -.305, 1.694), V(.071, -.275, 1.707), V(.073, -.245, 1.718))], 0) / .017) ** 4))
hd.w = None
m.add(hd, 'head')
JL = Limb([(0, -.185, 1.650), (0, -.28, 1.634), (0, -.38, 1.606), (0, -.448, 1.590)], [(.052, .014, .022), (.040, .012, .020), (.028, .010, .016), (.016, .007, .010)], k=.02, bones=['jaw'])
jb = Body(JL); g = jb.mesh(.0085, relax=12); g.w = None
g.col[:, :3] = ramp([(0, CR0), (.5, CR), (1, D2)], np.clip(.55 + .6 * g.normals()[:, 2] + 6 * (np.abs(g.v[:, 0]) - .02), 0, 1))
m.add(g, 'jaw')
for x, y, L, up_ in ((.0195, -.436, .026, -1), (.0290, -.388, .017, -1)):
    z = 1.624 - (y + .436) * .30 + .30 * (y + .436) * 2 * 0 + (.012 if y > -.4 else 0)
    m.add(rod(np.array([(x, y, z), (x * 1.05, y - .003, z + up_ * L * .6), (x * .98, y + .002, z + up_ * L)]), [.0062, .0050, .0012], 8, 3).paint('#fff3dc').use('bone'), 'head' if up_ < 0 else 'jaw', mirror=True)


def eyeline(pts, w, lift):
    p, n = hbody.cast(np.array(pts) + V(.05, 0, .012), V(-1, 0, -.18))
    return p + n * lift, n


for q, n in ((1, '.L'),):
    mid = V(.074, -.278, 1.704)
    m.bone('eye.L', mid, mid + V(0, .010, .05), 'head'); m.bone('eye.R', mid * flip, (mid + V(0, .010, .05)) * flip, 'head')
    P = spline(np.array([(.062, -.322, 1.687), (.071, -.295, 1.6965), (.075, -.262, 1.710), (.074, -.232, 1.724)]), 5)
    k = np.linspace(0, 1, len(P))
    for s_, c_, dx, mt in ((1.0, '#ff9a1c', .003, 'glow:#ff9a1c'), (.50, '#ffdf6a', .0062, 'glow:#ffd860')):
        g = sweep(P + V(dx, 0, 0), V(1, -.25, .15), np.maximum(.0092 * s_ * sin(pi * (.06 + .88 * k)) ** .8, .001), .0035, 0, 10)
        m.add(g.paint(c_).use(mt), 'eye.L', mirror=True)
    m.add(ball((.0030, .0030, .0088), 10, 8).move(.0785, -.2775, 1.7045).paint('#2a0a08').use('bone'), 'eye.L', mirror=True)
# the chanfron: a long gold leaf from the brow to the nose, a stone on the forehead
y_ = np.linspace(-.178, -.442, 18)
cp, cn = hbody.cast(np.stack([0 * y_, y_, 0 * y_ + 1.95], 1), V(0, 0, -1))
k = np.linspace(0, 1, 18)
g = sweep(cp + cn * .006, cn, .037 * np.interp(k, [0, .12, .30, .55, .85, 1], [.25, .80, 1.0, .62, .42, .10]), .0065, -.42, 14, .004)
m.add(tone(g, [(0, AU1), (.45, AU2), (1, AU2)], AU0, AU3, .12, AU0, .05).use('metal'), 'head')
m.add(_g_ := ring(.0205, .0055, 22, 8, sharp=180).scale(1, 1.35, 1).aim(V(0, -.232, 1.7815), unit(V(0, -.24, 1)), V(0, -1, 0)).paint(AU3).use('metal'), 'head')
m.add(ball((.0185, .025, .012), 18, 10).aim(V(0, -.232, 1.7815), unit(V(0, -.24, 1)), V(0, -1, 0)).grad('#8a0f1e', '#ff7a5c', 'y').use('gem'), 'head')
# horns: two long smooth ones, back and up, gold bands at the root
hp = np.array([(.042, -.155, 1.762), (.084, -.080, 1.790), (.132, .030, 1.800), (.168, .145, 1.842), (.170, .235, 1.925)])
g = rod(hp, [.0235, .0215, .0175, .0120, .0045], 16, 8); g.grad(CR0, CR2, (0, .7, .7))
g.col[:, :3] = ramp([(0, '#4a1a16'), (.35, '#a8683c'), (.75, CR), (1, CR2)], smoothstep(g.v @ unit(V(0, .7, .5)), (hp @ unit(V(0, .7, .5))).min(), (hp @ unit(V(0, .7, .5))).max()))
m.add(g.use('bone'), 'head', mirror=True)
for q in (.16, .30):
    f = spline(hp, 10); i = int(q * (len(f) - 1))
    m.add(ring(.0235 - .008 * q, .0055, 22, 8, sharp=180).aim(f[i], f[i + 1] - f[i]).paint(AU2).use('metal'), 'head', mirror=True)
# swept fins behind the cheeks, like small pennons
for k_, (L, W, up1, z) in enumerate(((.200, .070, .42, 1.690), (.160, .058, .02, 1.664), (.115, .046, -.36, 1.644))):
    g = petal(V(.064, -.150 + .006 * k_, z), V(.42, 1, up1), V(1, -.35, .1), L, W, -10, bud(12, .75, .45, .5), .010, -.22, 12, 14, .004)
    m.add(tone(g, [(0, D0), (.5, D2), (1, AU1)], D1, AU2, .14, AU2, .07).use('bone'), 'head', mirror=True)

for z, xs, L in ((1.655, (-.030, .030), .085), (1.690, (0,), .095), (1.722, (-.030, .030), .090), (1.752, (0,), .085)):      # and down the back of the head
    for x in xs:
        p, nr = hbody.cast(V(x, .10, z), V(0, -1, 0))
        g = petal(p[0] - nr[0] * .002, V(x * 1.5, .22, -1), nr[0], L, .060, 4, bud(8, .35, .72, .5), .012, -.30, 8)
        m.add(tone(g, [(0, D0), (.55, D1), (1, D3)], D0, AU1, .10).use('bone'), 'head')
# ---- the ruff of scales where head and neck meet
for i in range(11):
    a_ = -125 + 25 * i
    p, nr = on(throat, np.array([.80, .79]), a_)
    m.add(scale_(p[0] + nr[0] * .004, nr[0], p[1] - p[0], .092, .062, .012, ((0, D0), (.5, D1), (1, D2)), AU1, 4, pt=.45, sides=10, nn=9))


# ================================================================ the plume: long feathers over the crown, red into gold, in two layers
def feather(P, W, nrm, cols, twist=0.0, n=23):
    """One plume along P: a soft blade with a raised shaft and rows of barbs, its end rolled over."""
    P = np.asarray(P, float); f = spline(P, 10); f = f[np.linspace(0, len(f) - 1, n).astype(int)]
    k = np.linspace(0, 1, n)
    w = W / 2 * (.24 + .76 * sin(pi / 2 * np.clip(k / .55, 0, 1)) ** 1.1) * np.maximum(1 - np.maximum(k - .72, 0) / .28, 0) ** .55
    g = sweep(f, nrm, np.maximum(w, .002), .0055, -.36, 14, .008)
    g.col[:, :3] = ramp(cols, g.t)
    barb = np.abs(((g.t * n * .42 - np.abs(g.u) * .9) % 1) - .5) * 2
    g.tint(cols[-1][1],   .16 * smoothstep(barb, .55, .95) * (np.abs(g.u) > .15))
    g.tint(AU3, smoothstep(np.abs(g.u), .14, .04) * g.top * smoothstep(g.t, .95, .7))
    return g.use('hair').surface('smooth')


def hang(g, C, path, first='head'):
    """Weights along a chain."""
    f = spline(np.asarray(path, float), 12); tr = KDTree(len(f))
    for i, v in enumerate(f):
        tr.insert(v, i)
    tr.balance()
    u = np.array([tr.find(v)[1] for v in g.v]) / (len(f) - 1) * len(C)
    w = {first: 1 - smoothstep(u, 0, .6)}
    for i, b in enumerate(C):
        w[b] = (smoothstep(u, 0, .6) if i == 0 else smoothstep(u, i - .5, i + .5)) * (1 - (smoothstep(u, i + .5, i + 1.5) if i < len(C) - 1 else 0))
    g.w = ('map', w, 0)
    return m.add(g)


PLUME = [(0, '#6e0a18'), (.35, D1), (.68, '#f0542c'), (1, AU2)]
for lay_, (n, W, r0) in enumerate(((7, .082, 1.0), (6, .074, .78))):
    for i in range(n):
        x = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        lift = .030 * lay_ - .050 * abs(x) + (.030 if i % 2 else 0)
        P = np.array([(x * .020, -.115 + .012 * abs(x), 1.768), (x * .045, -.045, 1.885 + lift), (x * .085, .09 * r0 + .02, 1.985 + lift * 1.4), (x * .165, .27 * r0, 2.000 + lift * 2.0), (x * .235, .45 * r0, 1.945 - .07 * abs(x) + lift), (x * .275, (.61 - .05 * (i % 2)) * r0, 1.895 - .10 * abs(x) + lift)])
        hang(feather(P, W, V(x * .9, -.15, 1), PLUME), crest, CR_)
m.add(turned_ := lathe([(0, -.02), (.034, -.02), (.040, .0), (.035, .022), (.026, .030), (0, .030)], 24, 2, 180).aim(V(0, -.118, 1.770), unit(V(0, .35, 1)), FRONT).paint(AU2).use('metal'), 'head')

# ================================================================ the collar and the seal
a = np.linspace(0, 360, 44, endpoint=False)
R, prof = [], ((-.055, .000), (-.058, .012), (-.048, .021), (-.036, .013), (-.018, .017), (.010, .018), (.032, .013), (.044, .021), (.054, .012), (.050, .000))
for dz, o in prof:
    R.append(on(throat, .235 + dz * 1.0, a, np.full(44, o + .010))[0] + V(0, 0, 0))
g = rings(R); g.col[:, :3] = np.repeat([rgb(c) for c in (AU0, AU1, AU3, AU1, AU2, AU2, AU1, AU3, AU1, AU0)], 44, axis=0)
m.add(ride(g.use('metal'), on(throat, .235, 180)[0][0]))
for i in range(12):                                                      # small round stones in it
    p, nr = on(throat, .232, 30 * i + 15)
    if abs(30 * i + 15 - 180) > 20:
        m.add(ride(ball((.0125, .0125, .008), 12, 8).aim(p[0] + nr[0] * .029, nr[0], UP).grad('#8a0f1e', '#ff6a4c', 'y').use('gem'), p[0]))
p, nr = on(throat, .175, 180); SO, SNr = p[0] + nr[0] * .040, unit(nr[0] + V(0, -.2, .05))
SUp = unit(UP - SNr * SNr[2]); SX = np.cross(SUp, SNr)
sbone = 'chest'
seal_ = lambda x, y, z=0.0: SO + SX * x + SUp * y + SNr * z
g = lathe([(0, -.014), (.078, -.014), (.086, -.004), (.083, .008), (.073, .012), (.066, .005), (0, .005)], 40, 1, 180)
g.col[:, :3] = rgb(AU2); m.add(g.aim(SO, SNr, UP).use('metal'), sbone)
m.add(lathe([(0, .0035), (.060, .0035), (.0635, .006)], 36, 1, 180).aim(SO + SNr * .003, SNr, UP).paint('#b01626').use('gem'), sbone)
fl = lambda s_: np.array([(0, -.044), (.020, -.040), (.031, -.022), (.027, -.004), (.017, .008), (.019, .024), (.006, .046), (-.006, .026), (-.012, .036), (-.020, .016), (-.030, .000), (-.030, -.022), (-.018, -.039)]) * s_     # a flame of three tongues, stamped in the seal
for s_, z, c_ in ((1.12, .012, AU2),):
    o = fl(s_) + (0, 0 if s_ == 1 else -.012)
    g = extrude(spline(np.vstack([np.column_stack([o, 0 * o[:, 0]]), [*o[0], 0]]), 4)[:-1, :2], .008, .002, 1, 180)
    v = g.v.copy(); g.v = SO + np.outer(v[:, 0], SX) + np.outer(v[:, 2], SUp) - np.outer(v[:, 1], SNr) + SNr * z
    if (g.normals() * (g.v - g.v.mean(0))).sum() < 0:
        g.f = [x[::-1] for x in g.f]
    m.add(g.paint(c_).use('bone'), sbone)

# ================================================================ poles and banners
f = np.array([aw(WR, PT, t) for t in (-.06, .3, .7, .97)])
g = rod(f, [.026, .021, .017, .013], 14, 5); g.col[:, :3] = ramp([(0, D0), (.3, D1), (1, '#7a1220')], smoothstep(g.v @ unit(PT - WR), WR @ unit(PT - WR), PT @ unit(PT - WR)))
m.add(g.use('bone'), 'pole.L', mirror=True)
d = unit(PT - WR)
m.add(lathe([(0, -.03), (.018, -.03), (.024, -.012), (.018, .002), (.013, .012), (.026, .034), (.029, .052), (.020, .082), (.009, .116), (0, .130)], 20, 3, 180).aim(PT - d * .03, d, FRONT).grad(AU1, AU3, 'z').use('metal'), 'pole.L', mirror=True)
m.add(ball((.036, .036, .034), 18, 12).move(*WR).grad(AU1, AU3).use('metal'), 'arm2.L', mirror=True)
for t_, y_ in ((.0, -1), (.0, 1)):                                       # a small thumb of two claws at the wrist
    q = V(.02 * y_, -.03, .0)
    m.add(rod(np.array([WR + q * .5, WR + V(.02 * y_ - .01, -.055, .018), WR + V(.026 * y_ - .012, -.092, .002), WR + V(.026 * y_ - .012, -.108, -.022)]), [.013, .012, .007, .0015], 10, 4).grad('#b0764a', CLAW, 'y').use('bone'), 'arm2.L', mirror=True)

Uc = [1, .90, .888, .815, .805, .770, .760, .64, .51, .38, .255, .13]
Uc = np.array([-x for x in Uc] + [0] + Uc[::-1])
Vr = np.concatenate([np.linspace(0, .80, 17), [.86, .905, .917, 1.0]])
GOLDU = lambda u: (np.abs(u) >= .89) | ((np.abs(u) < .81) & (np.abs(u) > .765))


class Banner:
    """A sheet from the pole edge a..b, hanging along HANG; tail(u) says how far each thread reaches: the swallow tail."""

    def __init__(s, a, b, L, bones, first, seed, cut=.46, narrow=.10, amp=.030, h=HANG):
        s.a, s.b, s.L, s.bones, s.first, s.seed, s.cut, s.nar, s.amp, s.h = a, b, L, bones, first, seed, cut, narrow, amp, h
        s.s = unit(b - a); s.n = unit(np.cross(s.s, h)); s.W = np.linalg.norm(b - a)
        s.n = s.n if s.n[1] < 0 else -s.n                                 # its face looks forward

    def end(s, u):
        return 1 - s.cut * (1 - np.abs(u) ** 1.15) ** 1.0

    def P(s, u, v, o=0.0):
        """u -1..1 across, v 0..1 down (in the longest thread)."""
        u, v, o = np.broadcast_arrays(*(np.asarray(x, float) for x in (u, v, o)))
        c = (s.a + s.b) / 2
        w = s.W / 2 * (1 - s.nar * smoothstep(v, .1, 1) + .05 * sin(pi * v))
        lean = np.sign(u) * .10 * s.W * smoothstep(v, .62, 1.0)           # the two tails part a little
        z = s.amp * (.25 + .75 * smoothstep(v, 0, .5)) * (cos(u * 2.6 * pi + s.seed) * .60 + .8 * sin(v * 5.2 + s.seed)) * smoothstep(v, .0, .12)
        return c + (u * w + lean)[..., None] * s.s + (v * s.L)[..., None] * s.h + (z + o)[..., None] * s.n + ((1 - v) * 0)[..., None] * s.n

    def weights(s, v):
        k = np.clip(np.asarray(v, float), 0, 1) * len(s.bones)
        w = {s.first: 1 - smoothstep(k, 0, .45)}
        for i, b in enumerate(s.bones):
            w[b] = (smoothstep(k, 0, .45) if i == 0 else smoothstep(k, i - .5, i + .5)) * (1 - (smoothstep(k, i + .5, i + 1.5) if i < len(s.bones) - 1 else 0))
        return w

    def put(s, g, v):
        g.w = ('map', s.weights(v), 0)
        m.add(g, mirror=False)
        if '.L' in s.first:
            h = g.mirrored_map() if hasattr(g, 'mirrored_map') else None
            q = g.copy(); q.w = None; q = q.mirrored(); q.w = ('map', {forge_flip(b): x for b, x in g.w[1].items()}, 0); m.add(q)

    def cloth(s, front, back, gf, gb, th=.011):
        """front, back: (dark, middle, light) of the field; gf, gb: the border."""
        n, k = len(Uc), len(Vr)
        rows, cs, vs = [], [], []
        for v in Vr:
            e = v * s.end(Uc)
            rows.append(np.vstack([s.P(Uc, e, th / 2), s.P(Uc[::-1], e[::-1], -th / 2)]))
            fold = .5 + .5 * cos(Uc * 2.6 * pi + s.seed)
            for (c0, c1, c2), gg, uu, ff in ((front, gf, Uc, fold), (back, gb, Uc[::-1], fold[::-1])):
                c = ramp([(0, c0), (.55, c1), (1, c2)], np.clip(.10 + .55 * ff + .45 * (1 - v) * .6 + .20 * v, 0, 1))
                gold = GOLDU(uu) | (v > .91)
                c[gold] = ramp([(0, gg[0]), (.6, gg[1]), (1, gg[2])], np.clip(.25 + .65 * ff, 0, 1))[gold]
                cs.append(c)
            vs.append(np.concatenate([e, e[::-1]]))
        g = rings(rows, False)
        i0, m_ = 0, 2 * n                                                 # close the two ends
        last = (k - 1) * m_
        g.f += [(last + j, last + j + 1, last + m_ - 2 - j, last + m_ - 1 - j) for j in range(n - 1)]
        g.col[:, :3] = np.vstack(cs)
        nn_ = g.normals()
        fr = np.tile(np.concatenate([np.ones(n, bool), np.zeros(n, bool)]), k)
        if (nn_[fr] @ s.n).sum() < 0:
            g.f = [x[::-1] for x in g.f]
        s.put(g.use('cloth'), np.concatenate(vs))

    def inlay(s, cu, cv, hw, col, side=1, lift=.0125, mat='cloth'):
        """An open strip on the cloth: middle line (cu, cv), half width hw in shares of the half width."""
        cu, cv, hw = (np.asarray(x, float) for x in (cu, cv, hw))
        # across the line, in metres
        x, y = cu * s.W / 2, cv * s.L
        T = np.stack([np.gradient(x), np.gradient(y)], 1); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        Nx, Ny = -T[:, 1], T[:, 0]
        rows, vv = [], []
        for q in (-1, 0, 1):
            u_, v_ = cu + q * Nx * hw * s.W / 2 / (s.W / 2), cv + q * Ny * hw * s.W / 2 / s.L
            rows.append(s.P(u_, v_, side * lift)); vv.append(v_)
        n = len(cu)
        f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(2) for i in range(n - 1)]
        g = Geo(np.vstack(rows), f, mat=mat, sharp=180).paint(col)
        if (g.normals() @ (s.n * side)).sum() < 0:
            g.f = [q[::-1] for q in g.f]
        s.put(g, np.concatenate(vv))


from forge import _flip as forge_flip
RED_, GLD_ = (CL0, CL1, CL2), (CY0, CY1, CY2)
GB_, RB_ = (AU1, AU2, AU3), ('#6e0a18', CL0, CL1)


def sign(B, v0, size, flames=3, sun=True):
    """The oriflamme: a sun and three tongues of flame, on both faces."""
    for sd, col, col2 in ((1, AU2, AU3), (-1, CL1, CL0)):
        t = np.linspace(0, 1, 17)
        for i in range(flames):
            x0 = (i - (flames - 1) / 2) * .33
            H = size * (1.22 if i == (flames - 1) / 2 else .92)
            cu = x0 * (1 - .25 * t) + .15 * sin(t * 5.6 + (0 if i == 1 else .6)) * t ** .8 * (1 if i < 2 else -1)
            cv = v0 + size * (.52 if i != (flames - 1) / 2 else .40) - H * t
            hw = .165 * (sin(pi * np.clip(t * .72 + .10, 0, 1)) ** .9) * (1 - t) ** .75
            B.inlay(cu, cv, np.maximum(hw, .004), col, sd)
        if sun:
            a = np.linspace(0, 2 * pi, 25)
            r = .20
            B.inlay(r * cos(a), v0 - size * .78 + r * sin(a) * B.W / 2 / B.L, np.full(25, .040), col, sd)
            for q in range(8):
                b = 2 * pi * q / 8 + pi / 8
                k_ = np.linspace(0, 1, 5)
                B.inlay((r + .09 + .13 * k_) * cos(b), v0 - size * .78 + (r + .09 + .13 * k_) * sin(b) * B.W / 2 / B.L, .036 * (1 - k_) + .004, col, sd)
            B.inlay(np.linspace(-.085, .085, 7), np.full(7, v0 - size * .78), .085 * np.sqrt(np.maximum(1 - np.linspace(-1, 1, 7) ** 2, .02)), col, sd)


for nm, seed, cut, am in (('C', 2.2, .30, .022), ('B', .7, .42, .030), ('A', 3.9, .50, .034)):
    arm, a_, b_, L = BAN[nm]
    off = dict(A=0, B=.012, C=.024)[nm]
    B = Banner(a_ + V(0, off, 0), b_ + V(0, off, 0), L, [f'ban{nm}{i + 1}.L' for i in range(NBAN)], arm + '.L', seed, cut, amp=am)
    B.cloth(RED_, GLD_, GB_, RB_)
    if nm == 'A':
        sign(B, .36, .24)
    elif nm == 'B':
        sign(B, .33, .26)
    else:
        sign(B, .36, .30, 1, False)
    P0 = {'A': (WR, PT), 'B': (EL, WR), 'C': (SH, EL)}[nm]
    for t in np.linspace(.14, .86, 4 if nm == 'A' else 3 if nm == 'B' else 2):                                   # gold rings hold it to the pole
        c = B.P(t * 2 - 1, 0.0)
        ax_ = unit(b_ - a_)
        m.add(ring(.030 if nm == 'A' else .040, .0065, 20, 8, sharp=180).aim(c + V(0, -off, .004), ax_).paint(AU2).use('metal'), arm + '.L', mirror=True)
# the pennon on the tail
B = Banner(TL[-1] + V(-.0, .0, .0) + unit(V(0, -.55, .75)) * -.115 + TH * .02, TL[-1] + unit(V(0, -.55, .75)) * .115 + TH * .02, .56, pen, tail[-1], 1.3, .46, .05, .020, TH)
B.n = V(1, 0, 0)
B.cloth(RED_, GLD_, GB_, RB_)
sign(B, .34, .30, 1, False)


# ---- the head a little larger, as on a young beast: everything that hangs on it grows about the nape
HS, HO = 1.16, NK[-1]
hnames = {'head', 'jaw', 'eye.L', 'eye.R', *crest}
for g in m.parts:
    if set(g.w[1]) <= hnames:
        g.v = HO + (g.v - HO) * HS
for b in hnames:
    h_, t_, p_ = m.bones[b]
    m.bones[b] = (HO + (h_ - HO) * HS, HO + (t_ - HO) * HS, p_)

# ================================================================ light
HITP = V(0, -2.75, 1.02)


def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def helix(y0, y1, r0, r1, turns, ph, w, c0, c1, n=90, al=.95):
    """A band of light wound round the line of the dive; both ends fade."""
    k = np.linspace(0, 1, n)
    a = 2 * pi * turns * k + ph
    r = r0 + (r1 - r0) * k ** 1.2
    C = np.stack([r * cos(a), y0 + (y1 - y0) * k, 1.02 + r * sin(a)], 1)
    O_ = np.stack([cos(a), 0 * a, sin(a)], 1)
    ww = w * sin(pi * np.clip(k * .96 + .02, 0, 1)) ** .6
    v = np.vstack([C - V(0, 1, 0) * (ww * q)[:, None] + O_ * (.03 * (1 - q * q)) for q in (-1, -.35, .35, 1)])
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]
    e = np.minimum(1, np.minimum(k * 5, (1 - k) * 6))
    col = np.vstack([np.column_stack([np.tile(rgb(c), (n, 1)), e * q]) for c, q in ((c1, .25), (c0, al), (c0, al), (c1, .25))])
    return Geo(v, f, col, 'fx', 180)


SPI = []
for i, (c0, c1, w, r0, ph) in enumerate((('#ffd060', '#ff8a20', .085, .95, 0), ('#ff4a30', '#b80f1c', .140, .90, pi), ('#fff4c8', '#ffc24a', .030, 1.06, pi * .55))):
    n = fxb(f'fx_spiral{i}', (0, -.35, 1.02), (0, -1, 0), 1.0); SPI.append(n)
    m.add(helix(-.35, -2.75, r0, .16, 2.6, ph, w, c0, c1), n)


def tongue(L, W, c0, c1, c2, sway=.12, seed=0, n=14):
    """One flame along +Z, seen from every side: two crossed blades."""
    t = np.linspace(0, 1, n)
    x = sway * L * sin(t * 4 + seed) * t
    w = W * sin(pi * np.clip(.12 + .80 * t, 0, 1)) * (1 - t) ** .5
    gs = []
    for turn in (0, 90):
        v, c = [], []
        for q in (-1, -.45, .45, 1):
            v.append(np.stack([x + w * q, 0 * t, t * L], 1))
            col = ramp([(0, c0), (.45, c1), (1, c2)], np.clip(t * .7 + abs(q) * .45, 0, 1))
            c.append(np.column_stack([col, np.clip((1 - t) * 1.6, 0, 1) * (.95 if abs(q) < .9 else .10)]))
        f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]
        gs.append(Geo(np.vstack(v), f, np.vstack(c), 'fx', 180).rot(0, 0, turn))
    return gs[0] + gs[1]


FIRE_ = ('#fff6cc', '#ffb030', '#e02a18')
fxb('fx_star', HITP)
for a_, R_ in ((V(0, 1, .35), 1.25), (V(0, .1, 1), 1.05)):
    m.add(star(R_, 8, .17, '#ffffff', '#ffc24a').aim(HITP, a_, UP if a_[1] > .5 else FRONT), 'fx_star')
for i, (R_, w, c0, c1) in enumerate(((.80, .16, '#fff2c0', '#ff9a28'), (1.02, .07, '#ff6a3a', '#c4161e'))):
    fxb(f'fx_ring{i}', HITP); m.add(disc_ring(R_, w, 56, c0, c1, .95, 0).aim(HITP, V(0, 1, .30 + .5 * i), UP), f'fx_ring{i}')
TON = []
for i in range(11):
    a_ = 2 * pi * i / 11
    d = unit(V(cos(a_), .35 + .25 * (i % 2), sin(a_) * .9 + .15))
    n = fxb(f'fx_flame{i}', HITP, d)
    m.add(tongue(.62 + .16 * (i % 3), .105, *FIRE_, seed=i).aim(HITP + d * .10, d, V(0, -1, .2)), n); TON.append((n, d))
SPK = []
for i in range(12):
    d = unit(V(cos(2.4 * i), .30 + .5 * sin(1.7 * i), .35 + .7 * ((i * 5) % 7) / 7))
    n = fxb(f'fx_spark{i}', HITP); SPK.append((n, d))
    m.add(tongue(.13, .032, *FIRE_, seed=i, n=7).move(*HITP), n)
# the hearth round it when it wraps itself
GP = V(0, -.62, 1.02)
fxb('fx_ward', GP); m.add(disc_ring(.98, .15, 64, '#fff2c0', '#ff8a20', .95, 0).aim(GP, FRONT, UP), 'fx_ward')
fxb('fx_ward2', GP); m.add(disc_ring(1.12, .045, 64, '#ffffff', '#ffd060', .95, .2).aim(GP, FRONT, UP), 'fx_ward2')
for i in range(12):
    a_ = 2 * pi * i / 12
    d = V(sin(a_), 0, cos(a_))
    m.add(tongue(.26 if i % 2 else .36, .055, *FIRE_, seed=i, n=10).aim(GP + d * .94, d, FRONT), 'fx_ward')
fxb('fx_floor', (0, 0, .02))
m.add(disc_ring(.95, .14, 64, '#ffe08a', '#ff7a20', .9, 0, .02), 'fx_floor')
for i in range(16):
    a_ = 2 * pi * i / 16
    m.add(tongue(.20, .045, *FIRE_, seed=i, n=8).aim(V(.90 * cos(a_), .90 * sin(a_), .02), V(cos(a_) * .6, sin(a_) * .6, 1), V(-sin(a_), cos(a_), 0)), 'fx_floor')
# its gift: a card of light that rises out of the seal
CP = V(0, -.50, 1.24)
fxb('fx_card', CP)


def slab(hx, hy, r, c, al, z):
    o = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
        o += [(cx + r * cos(a), cy + r * sin(a)) for a in np.radians(np.linspace(a0, a0 + 90, 5))]
    v = np.array([(0, z, 0)] + [(x, z, y) for x, y in o])
    k = len(o)
    return Geo(v, [(0, 1 + (i + 1) % k, 1 + i) for i in range(k)], mat='fx', sharp=180).paint(c, alpha=al)


for sd in (1, -1):
    for hx, hy, r_, c_, al, z in ((.150, .215, .026, '#ffd060', .98, .003), (.130, .195, .020, '#a81420', .98, .006), (.116, .181, .016, '#d8261f', .98, .008)):
        m.add(slab(hx, hy, r_, c_, al, -sd * z).move(*CP), 'fx_card')
    t = np.linspace(0, 1, 13)
    for i, (x0, H) in enumerate(((-.048, .15), (0, .23), (.048, .15))):
        w = .030 * sin(pi * np.clip(.12 + .8 * t, 0, 1)) * (1 - t) ** .3
        x = x0 + .014 * sin(5 * t) * t * (1 if i < 2 else -1)
        v = np.vstack([np.stack([x + q * w, 0 * t - sd * .011, -.105 + H * t], 1) for q in (-1, 1)])
        m.add(Geo(v, [(j, j + 1, 13 + j + 1, 13 + j) for j in range(12)], mat='fx', sharp=180).paint('#ffe08a', alpha=.98).move(*CP), 'fx_card')
fxb('fx_rays', CP + V(0, .06, 0)); m.add(star(.62, 10, .20, '#fff8dc', '#ffc24a', .85).aim(CP + V(0, .06, 0), FRONT, UP), 'fx_rays')
fxb('fx_halo', CP + V(0, .05, 0)); m.add(disc_ring(.40, .10, 48, '#fff2c0', '#ffb030', .9, 0).aim(CP + V(0, .05, 0), FRONT, UP), 'fx_halo')

# ================================================================ moves: whole poses as numbers, limbs and banners set by true direction
REST1 = {'.L': [unit(EL - SH), unit(WR - EL), unit(PT - WR)]}
REST1['.R'] = [d * flip for d in REST1['.L']]
BD = {}
for nm in 'ABC':
    arm, a_, b_, L = BAN[nm]
    BD[nm] = (arm, unit(b_ - a_), {'A': 2, 'B': 1, 'C': 0}[nm])
BALL = {'.L': BL, '.R': BL * flip}
CEN = Vector((0, 0, 1.02))


def frame_(p, s_):
    """Rotation matrix whose first axis is p, second the part of s_ square to it."""
    p = unit(p); s_ = np.asarray(s_, float); s_ = s_ - p * (s_ @ p)
    s_ = unit(s_) if np.linalg.norm(s_) > 1e-4 else unit(np.cross(p, V(.3, .5, .8)))
    return np.stack([p, s_, np.cross(p, s_)], 1)


def mapq(p0, s0, p1, s1):
    return Matrix((frame_(p1, s1) @ frame_(p0, s0).T).tolist()).to_quaternion()


BASE = dict(root=(0, 0, 0), turn=(0, 0, 0), hips=(0, 0, 0), hrot=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=(-4,), tail=(0, 0),
            a1=(.62, .28, .40), a2=(.52, -.16, .60), a3=(.62, .10, .58), b1=None, b2=None, b3=None,
            fl=(0, 0, 0), fr=(0, 0, 0), free=(0,), lift=(0, 0), hang=(.04, .30, -1), out=(.10,), amp=(1,), stiff=(0,))


def P_(base=None, **k):
    p = dict(base or BASE)
    for a, b in (('a1', 'b1'), ('a2', 'b2'), ('a3', 'b3')):              # the right arm mirrors the left unless told otherwise
        if a in k and b not in k and p.get(b) is not None:
            p[b] = None
    p.update(k)
    return p


def full_(p):
    p = dict(p)
    for a, b in (('a1', 'b1'), ('a2', 'b2'), ('a3', 'b3')):
        if p[b] is None:
            p[b] = tuple(V(*p[a]) * flip)
    return {k: V(*v) for k, v in p.items()}


def move(name, L, poses, keys=None, loop=False, step=2, cycles=1, gain=.55, live2=None, **ev):
    fr = sorted(poses); F_ = {f: full_(poses[f]) for f in fr}
    T = np.arange(L + 1)
    tab = {k: np.stack([np.interp(T, fr, [F_[f][k][i] for f in fr]) if len(fr) < 2 else pchip(np.array(fr), np.array([F_[f][k][i] for f in fr]), T.astype(float)) for i in range(len(F_[fr[0]][k]))], 1) for k in BASE}
    Q = lambda r_: Euler([rad(x) for x in r_], 'XYZ').to_quaternion()

    def live(a, f):
        p = {k: v[f] for k, v in tab.items()}
        w = 2 * pi * f / L
        R = Euler((0, rad(p['turn'][1]), 0)).to_quaternion() @ Euler((rad(p['turn'][0]), 0, rad(p['turn'][2]))).to_quaternion()      # pitch and yaw first, then the roll of the dive
        a._set('beast', R, Vector(p['root']) + CEN - R @ CEN)
        a._set('hips', Q(p['hrot']), Vector(p['hips'])); a._set('chest', Q(p['chest']))
        for b in neck:
            a._set(b, Q(p['neck'] / 4))
        e = a.P.get('jaw'); a._set('jaw', Q((p['jaw'][0], 0, 0))); a._set('head', Q(p['head']))
        for i, b in enumerate(tail):
            a._set(b, Q((p['tail'][0] / 6 + 2.0 * sin(w * cycles - .6 * i), 0, p['tail'][1] / 6 + 4.0 * sin(w * cycles - .7 * i + 1))))
        for i, b in enumerate(pen):
            a._set(b, Q((0, 0, (5 + 4 * i) * sin(2 * w * cycles - 1.0 * i))))
        for i, b in enumerate(crest):
            a._set(b, Q((3.0 * sin(w * cycles * 2 - .8 * i), 0, 2.0 * sin(w * cycles - .7 * i))))
        H = a.d('hips'); hq = H.to_quaternion()
        for n, ky, li in (('.L', 'fl', 0), ('.R', 'fr', 1)):
            sg = 1 if n == '.L' else -1
            lift = Euler((rad(p['lift'][li]), 0, 0)).to_quaternion()
            pl = BALL[n] + p[ky]
            fr_ = float(p['free'][0])
            wq = Quaternion().slerp(hq, fr_)
            ball_ = Vector(pl).lerp(H @ Vector(pl), fr_)
            mt = wq @ (lift @ Vector((HK - BL) * [sg, 1, 1]))
            a.reach('thigh' + n, 'shin' + n, 'meta' + n, ball_ + mt, wq @ Vector((.22 * sg, -1, .15)), wq @ lift)
            a.turn('toes' + n, wq @ Euler((rad(p['lift'][li] * -.35 * fr_), 0, 0)).to_quaternion())
        cq = a.d('chest').to_quaternion()
        rq = np.array(R.to_matrix())
        hv = p['hang'] * (1 - p['stiff'][0]) + (rq @ p['hang']) * p['stiff'][0]
        for n, ks in (('.L', ('a1', 'a2', 'a3')), ('.R', ('b1', 'b2', 'b3'))):
            sg = V(1 if n == '.L' else -1, 1, 1)
            D = [np.array(cq @ Vector(unit(p[k]))) for k in ks]
            h0 = unit(hv * sg)
            for b, d0, d1 in zip(('arm1', 'arm2', 'pole'), REST1[n], D):
                a.turn(b + n, mapq(d0, HANG * sg, d1, h0))
            for q, (nm, (arm, s0, j)) in enumerate(BD.items()):
                nrm = np.cross(D[j], h0); nrm = unit(nrm) if np.linalg.norm(nrm) > 1e-3 else V(0, -1, 0)
                for i in range(NBAN):
                    k_ = (i + 1) / NBAN
                    fl_ = p['amp'][0] * (.05 + .20 * k_) * sin(w * cycles * 2 - .95 * i + 1.7 * q + (.9 if n == '.R' else 0))
                    d_ = unit(h0 + nrm * fl_ + V(sg[0], 0, 0) * p['out'][0] * k_ + V(0, .10 * k_, 0) * p['amp'][0])
                    ln = BAN[nm][3] / NBAN                         # it lies down on the ground, never under it
                    z0 = a.at(f'ban{nm}{i + 1}{n}', a.h[f'ban{nm}{i + 1}{n}']).z
                    floor_ = .05 + .012 * q
                    if z0 + d_[2] * ln < floor_:
                        dz = max(-.9, min(.6, (floor_ - z0) / ln)); xy = d_ * [1, 1, 0] + V(.10 * sg[0], -.25 if d_[1] <= 0 else .25, 0)
                        d_ = unit(xy) * math.sqrt(1 - dz * dz) + V(0, 0, dz)
                    a.turn(f'ban{nm}{i + 1}{n}', mapq(HANG * sg, s0 * sg, d_, D[j]))
        if live2:
            live2(a, f)
    soft = [dict(bones=crest, w=.7, gain=.45, amp=0, most=20), dict(bones=pen, w=.5, gain=.7, amp=0, most=45)]
    if gain:
        soft += [dict(bones=[f'ban{nm}{i + 1}{n}' for i in range(NBAN)], w=.62, z=.42, gain=gain, amp=0, most=38) for nm in 'ABC' for n in ('.L', '.R')]
    m.clip(name, L, Act(m, L, keys or {}, live, soft, loop, step).done(), loop=loop, **ev)


def blink(K, *fr, shut=.10):
    for f in fr:
        for g_, k in ((f - 3, 1), (f, shut), (f + 4, 1)):
            for e in ('eye.L', 'eye.R'):
                K.setdefault(g_, {})[e] = dict(scale=(1, 1, 1) if k == 1 else (1, 1, k))
    return K


READY = P_(hips=(.030, .02, -.035), hrot=(-3, 0, -9), chest=(-6, 3, 3), neck=(8, -3, 10), head=(12, 0, 8), tail=(4, 26), fl=(.02, -.15, 0), fr=(-.02, .10, 0),
           a1=(.66, .22, .42), a2=(.50, -.16, .66), a3=(.50, .06, .72), b1=(-.70, .30, .34), b2=(-.56, -.10, .60), b3=(-.60, .14, .60))
BREATH = P_(READY, hips=(.034, .02, -.052), chest=(-9, 3, 4), neck=(6, -3, 4), head=(14, 0, 2), tail=(-2, 10), a1=(.70, .20, .46), a2=(.52, -.18, .68), a3=(.54, .05, .70), b1=(-.73, .28, .38), b2=(-.58, -.12, .62), b3=(-.64, .13, .58))
move('idle', 90, {0: READY, 45: BREATH, 90: READY}, blink({}, 28, 70), loop=True, step=3, cycles=1, gain=.35)

ATT, HIT = 68, 32
CROUCH = P_(hips=(0, .06, -.20), hrot=(18, 0, 0), chest=(10, 0, 0), neck=(-14, 0, 0), head=(-10, 0, 0), tail=(-30, 0), fl=(.02, -.12, 0), fr=(-.02, .10, 0),
            a1=(.42, -.20, -.10), a2=(.25, -.75, .55), a3=(-.10, -.60, .80), hang=(0, .10, -1), out=(0,), amp=(.6,))
OPEN = P_(hips=(0, .02, .02), hrot=(-10, 0, 0), chest=(-16, 0, 0), neck=(2, 0, 0), head=(-4, 0, 0), jaw=(16,), tail=(16, 0), fl=(.02, -.12, 0), fr=(-.02, .10, 0), lift=(18, 18),
          a1=(.62, .20, .72), a2=(.45, .05, .90), a3=(.55, .10, .82), hang=(.35, .55, -.75), out=(.35,), amp=(1.4,))
BEAT = P_(root=(0, .10, .42), turn=(22, 0, 0), hips=(0, 0, 0), chest=(-6, 0, 0), neck=(-6, 0, 0), head=(-12, 0, 0), jaw=(10,), tail=(-10, 0), free=(1,), lift=(48, 60), fl=(-.03, .06, .10), fr=(.03, .12, .06),
          a1=(.92, -.10, -.05), a2=(.90, -.20, -.30), a3=(.80, -.05, -.50), hang=(.20, .65, .55), out=(.1,), amp=(1.0,))
DIVE = P_(root=(0, -.55, .55), turn=(66, 90, 0), chest=(-4, 0, 0), neck=(-14, 0, 0), head=(-18, 0, 0), jaw=(8,), tail=(8, 0), free=(1,), lift=(70, 80), fl=(-.06, .16, .16), fr=(.06, .20, .10),
          a1=(.62, .10, -.40), a2=(.42, .30, -.80), a3=(.26, .30, -.90), hang=(.0, 1.0, .10), out=(.25,), amp=(1.2,))
STRIKE = P_(DIVE, root=(0, -2.02, .06), turn=(78, 630, 0), a1=(.50, .20, -.60), a2=(.26, .30, -.92), a3=(.14, .28, -.95), jaw=(22,), out=(.15,))
AFTER = P_(DIVE, root=(0, -2.12, .20), turn=(60, 720, 0), a1=(.80, .10, .10), a2=(.80, .05, -.20), a3=(.84, .10, .10), hang=(.0, .85, -.25), jaw=(10,))
BRAKE = P_(OPEN, root=(0, -1.60, .50), turn=(-20, 720, 0), free=(1,), lift=(40, 62), fl=(.0, -.10, .16), fr=(.0, .10, .10), neck=(10, 0, 0), a1=(.70, .10, .66), a2=(.55, .05, .80), a3=(.62, .12, .74), hang=(.15, -.30, -.95), jaw=(-4,))
GLIDE = P_(BRAKE, root=(0, -.72, .52), turn=(20, 720, 0), lift=(52, 70), neck=(-4, 0, 0), a1=(.94, .0, .02), a2=(.90, -.15, -.22), a3=(.84, -.05, -.42), hang=(.15, .35, -.60), amp=(1.2,))
LAND = P_(READY, turn=(0, 720, 0), hips=(.015, .04, -.15), hrot=(8, 0, -6), chest=(4, 1, 2), neck=(-4, 0, 6), a1=(.76, .16, .20), a2=(.66, -.10, .52), a3=(.66, .10, .52), hang=(.04, .12, -1))
END_ = P_(READY, turn=(0, 720, 0))
K = blink({}, 58)
for i, n in enumerate(SPI):
    show(K, n, (17 + i, (.6, .05, .6)), (HIT - 2 + i, (1, 1, 1), (0, 0, 0), (0, 0, 0)), (HIT + 6, (1.12, 1, 1.12), (0, 0, 0), (0, 40, 0)), (HIT + 12, (.05, 1, .05), (0, 0, 0), (0, 70, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, .05))
show(K, 'fx_ring0', (HIT - 1, .2), (HIT + 5, 1.2), (HIT + 10, 1.5), (HIT + 12, .02))
show(K, 'fx_ring1', (HIT + 1, .2), (HIT + 8, 1.3), (HIT + 13, 1.55), (HIT + 15, .02))
for i, (n, d) in enumerate(TON):
    show(K, n, (HIT - 1, .2), (HIT + 3 + i % 3, 1.15, tuple(d * .10)), (HIT + 9 + i % 3, 1.0, tuple(d * .34)), (HIT + 15 + i % 3, .05, tuple(d * .62 + V(0, 0, .15))))
for i, (n, d) in enumerate(SPK):
    show(K, n, (HIT, .4), (HIT + 6, 1.3, tuple(d * .75)), (HIT + 13, 1.0, tuple(d * 1.15 + V(0, 0, .10))), (HIT + 21, .05, tuple(d * 1.35 + V(0, 0, .30))))
show(K, 'fx_floor', (13, .3), (18, 1.05), (24, 1.35), (27, .05))
move('attack', ATT, {0: READY, 8: CROUCH, 10: CROUCH, 14: OPEN, 18: BEAT, 23: DIVE, HIT: STRIKE, HIT + 3: AFTER, HIT + 12: BRAKE, HIT + 20: GLIDE, 58: LAND, ATT: END_}, K, step=1, gain=.5, hit=HIT)

DEF, GA, GB = 64, 13, 46
WRAP = P_(hips=(0, .08, -.15), hrot=(9, 0, 0), chest=(8, 0, 0), neck=(10, 0, 0), head=(6, 0, 0), tail=(-14, 60), fl=(.03, -.14, 0), fr=(-.03, .12, 0),
          a1=(.52, -.74, .52), a2=(.05, -.42, .80), a3=(-.95, -.20, -.02), b1=(-.52, -.60, .56), b2=(-.05, -.18, .92), b3=(.95, -.10, -.08), hang=(0, -.10, -1), out=(-.10,), amp=(.45,))
SHUT = P_(WRAP, hips=(0, .14, -.19), hrot=(5, 0, 0), chest=(3, 0, 0), a1=(.52, -.66, .50), b1=(-.52, -.52, .54), hang=(0, .10, -1))
WIDE = P_(OPEN, lift=(0, 0), hips=(0, .02, -.02), jaw=(6,), a1=(.90, -.10, .40), a2=(.80, -.30, .50), a3=(.80, -.30, .50))
K = blink({}, 29, shut=.2)
show(K, 'fx_ward', (GA - 3, .1), (GA + 4, 1.0, (0, 0, 0), (0, 0, 0)), (26, .95, (0, 0, 0), (0, 25, 0)), (30, 1.12, (0, 0, 0), (0, 32, 0)), (GB, 1.0, (0, 0, 0), (0, 60, 0)), (GB + 7, .05, (0, 0, 0), (0, 80, 0)))
show(K, 'fx_ward2', (26, .7), (30, 1.12), (35, 1.35), (38, .05))
show(K, 'fx_floor', (GA - 2, .3), (GA + 5, 1.0), (GA + 12, 1.12), (GA + 16, .05))
for i, (n, d) in enumerate(SPK):
    o = GP - HITP; d2 = d * V(1, -.8, 1)
    show(K, n, (26, .4, tuple(o + d2 * .5)), (32, 1.3, tuple(o + d2 * 1.0)), (40, .05, tuple(o + d2 * 1.25 + V(0, 0, .2))))
move('defend', DEF, {0: READY, 6: WIDE, GA: WRAP, 25: WRAP, 28: SHUT, 34: WRAP, GB: WRAP, GB + 8: P_(WIDE, jaw=(-4,)), DEF: READY}, K, step=2, gain=.4, guard=(GA, GB))

SUM = 60
FURL = P_(hips=(0, .10, -.40), hrot=(34, 0, 0), chest=(20, 0, 0), neck=(44, 0, 0), head=(30, 0, 0), tail=(-46, 90), fl=(.02, -.18, 0), fr=(-.02, .16, 0), lift=(0, 16),
          a1=(.40, -.72, .10), a2=(-.05, -.60, .50), a3=(-.80, -.30, .20), b1=(-.40, -.60, .12), b2=(.05, -.45, .60), b3=(.80, -.20, .10), hang=(0, .12, -1), out=(-.1,), amp=(.4,))
WAKE = P_(FURL, hips=(0, .08, -.34), neck=(14, 0, 0), head=(-6, 0, 0), chest=(14, 0, 0))
UPR = P_(OPEN, lift=(10, 10), root=(0, 0, 0), jaw=(24,), neck=(-14, 0, 0), head=(-16, 0, 0), hang=(.30, .62, -.70), amp=(1.6,), out=(.4,))
CRY = P_(UPR, lift=(0, 0), hips=(0, .02, -.03), chest=(-12, 0, 0), a1=(.72, .16, .56), a2=(.56, -.02, .78), a3=(.62, .10, .72), hang=(.16, .45, -.9), jaw=(20,), amp=(1.4,))
K = {}
for f, v in ((0, .06), (13, .06), (18, 1)):
    for e in ('eye.L', 'eye.R'):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
show(K, 'fx_floor', (3, .3), (10, .85), (17, .95), (27, 1.45), (31, .05))
show(K, 'fx_card', (24, .1, (0, .10, -.10), (0, 0, 0)), (31, .9, (0, -.10, .20), (0, 0, 180)), (40, 1.0, (0, -.12, .42), (0, 0, 360)), (47, 1.05, (0, -.10, .62), (0, 0, 380)), (53, .05, (0, -.08, 1.0), (0, 0, 520)))
show(K, 'fx_rays', (27, .1, (0, .05, 0)), (34, .9, (0, 0, .30), (0, 30, 0)), (44, 1.05, (0, 0, .54), (0, 60, 0)), (51, .05, (0, 0, .9), (0, 90, 0)))
show(K, 'fx_halo', (30, .2, (0, 0, .1)), (38, 1.0, (0, 0, .40)), (46, 1.3, (0, 0, .60)), (50, .05, (0, 0, .75)))
for i, (n, d) in enumerate(SPK):
    o = V(0, -.1, 1.2) - HITP; d2 = d * V(1.2, 1, 1)
    show(K, n, (22, .4, tuple(o)), (29, 1.4, tuple(o + d2 * .9)), (38, 1.0, tuple(o + d2 * 1.3 + V(0, 0, .15))), (46, .05, tuple(o + d2 * 1.45 + V(0, 0, .40))))
move('summon', SUM, {0: FURL, 9: FURL, 16: WAKE, 24: UPR, 30: CRY, 42: CRY, SUM: READY}, K, step=1, gain=.5)

if __name__ == '__main__':
    n = {}
    for g in m.parts:
        n[g.mat[:5]] = n.get(g.mat[:5], 0) + sum(len(q) - 2 for q in g.f)
    print('triangles', n)
    m.finish(soft=1, card=dict(clip='idle', frame=0, yaw=30, pitch=5, zoom=1.22), ao=0 if '--draft' in sys.argv else .5, ao_tint='#4a1420')
