"""dino - what all dinosaurs of the deck share: bodies that are sculpted from smooth volumes, one way to paint hide, the same wet eye with a slit,
teeth in gums, horn-coloured claws, legs that carry weight, and quiet dust. See dino.md for the idea of the deck.

Kit 1 lays one skin over a sum of volumes (Limb, Ell, Body; Body.skin is finer where detail sits). Kit 2 paints hide (Hide). Kit 3 builds the parts
every species needs. Kit 4 solves the motion (Motion, Keys)."""
import hashlib
import math
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
import forge
from forge import *

DRAFT = '--draft' in sys.argv
V = lambda *a: np.array(a, float)
rad = math.radians
KIT, _POOL = 5, ThreadPoolExecutor(4)  # KIT: raise it when the way skins are laid changes

# ================================================================ the family's colours
UMBER, BARK, CHESTNUT, TAWNY, SAND, CREAM = '#2c150c', '#532611', '#8d4f2a', '#bd7f47', '#e6c691', '#f6e6c3'
BRICK, OCHRE = '#a8321c', '#e09a35'                      # the display colours: crest, frill, sail, wattle
HORN, HORN2, GUM, MOUTH, TONGUE = '#3a2820', '#cdb48a', '#8c3b3a', '#5a1a22', '#b85a58'


COAT = [UMBER, BARK, CHESTNUT, TAWNY]


def coat(spine, back, flank, low):
    """The one back colour an animal has for its own, from the spine down to the edge of the belly: from above it is told apart by it.
    -> (BARK, CHESTNUT, TAWNY) for the rest of its script."""
    global BARK
    COAT[:] = [spine, back, flank, low]
    BARK = back
    return back, flank, low


# ================================================================ kit 1: soft bodies

def unit(a):
    a = np.asarray(a, float)
    return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)


COAT = [UMBER, BARK, CHESTNUT, TAWNY]


def coat(spine, back, flank, low):
    """The one back colour an animal has for its own, from the spine down to the edge of the belly: from above it is told apart by it.
    -> (BARK, CHESTNUT, TAWNY) for the rest of its script."""
    global BARK
    COAT[:] = [spine, back, flank, low]
    BARK = back
    return back, flank, low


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

    def lay(s, h=.02, relax=14, tau=.03, mat='skin', even=12, box=None):
        key = [h, relax, tau, even, KIT, str(box)] + [(q.k, q.cut, q.bones, q.c.tobytes(), q.r.tobytes(), q.M.tobytes() if isinstance(q, Ell) else (q.up.tobytes(), q.cap, q.soft)) for q in s.p]
        key += [_BONES[b][0].tobytes() for q in s.p for b in q.bones or []]
        keep = os.path.join(tempfile.gettempdir(), 'skin_' + hashlib.sha1(repr(key).encode()).hexdigest() + '.npz')
        if os.path.exists(keep):  # an unchanged body need not be laid again
            z = np.load(keep)
            g = Geo(z['v'], z['f'], mat=mat, sharp=180).surface('smooth')
            if len(z['n']):
                g.w = ('fixed', [str(n) for n in z['n']], z['w'])
            g.chart = z['c']
            g.w0 = g.w
            return g
        lo = np.min([(q.c - q.r.max()) if isinstance(q, Ell) else (q.c - q.r.max(1)[:, None]).min(0) for q in s.p if not q.cut], 0) - .05
        hi = np.max([(q.c + q.r.max()) if isinstance(q, Ell) else (q.c + q.r.max(1)[:, None]).max(0) for q in s.p if not q.cut], 0) + .05
        if box:
            lo, hi = np.maximum(lo, box[0]), np.minimum(hi, box[1])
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


# ================================================================ kit 3: motion
# Each clip says where the hips, feet and the rest are (`keys`, offsets on the base pose); every frame is solved here:
# legs reach their feet, tails and other loose ends trail on springs.
rotm = lambda x=0, y=0, z=0: np.array(Euler((rad(x), rad(y), rad(z)), 'XYZ').to_matrix())


def frame_of(a, b):
    """Rotation whose first column is a and whose second is b made square to a."""
    a = unit(a)
    b = unit(np.asarray(b, float) - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


def swing(a, b):
    """The shortest turn from direction a to b."""
    a, b = unit(a), unit(b)
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())


class Motion:
    def __init__(s, m, base, legs=(), chains=(), park=(0, 0, .6), damp=.55):
        """legs: (control, (hip bone, shin, foot[, toe])); chains: (bones, stiffness at root, at tip, drag); damp: 1 = a loose end never swings past."""
        s.m, s.base, s.legs, s.chains, s.park, s.damp = m, base, legs, chains, V(*park), damp
        s.order = [b for b in m.bones if not b.startswith('fx')]
        s.fxb = [b for b in m.bones if b.startswith('fx')]
        s.rest, _ = s.solve({})
        s.st = s.rest
        m.stance({**{b: dict(rot=s.euler(R), loc=tuple(l), scale=k) for b, (R, l, k) in s.rest.items()}})

    euler = staticmethod(lambda R: tuple(math.degrees(a) for a in Matrix(R.tolist()).to_euler('XYZ')))

    def fk(s, L):
        W = {}
        for b in s.order:
            h, _, p = s.m.bones[b]
            R, l, k = L[b]
            if p is None:
                W[b] = (R, h + l, k)
            else:
                Rp, Pp, kp = W[p]
                W[b] = (Rp @ R, Pp + kp * (Rp @ (h - s.m.bones[p][0] + l)), kp * k)
        return W

    def val(s, c, n):
        """Base pose plus the clip's offset, as (rot, loc, scale)."""
        b, o = s.base.get(n, {}), c.get(n, {})
        g = lambda d, k: np.zeros(3) if isinstance(d, dict) and k not in d else np.asarray(d[k] if isinstance(d, dict) else (d if k == 'rot' else (0, 0, 0)), float)
        sc = lambda d: d.get('scale', 1.0) if isinstance(d, dict) else 1.0
        return g(b, 'rot') + g(o, 'rot'), g(b, 'loc') + g(o, 'loc'), float(sc(b)) * float(sc(o))

    def solve(s, c):
        L = {}
        for b in s.order:
            r, l, k = s.val(c, b)
            L[b] = (rotm(*r), l, k)
        W = s.fk(L)
        for ctl, names in s.legs:
            (r, l, _), B = s.val(c, ctl), s.m.bones
            free = float(np.asarray(c.get(ctl + '.free', {}).get('loc', (0, 0, 0)) if isinstance(c.get(ctl + '.free'), dict) else (0, 0, 0))[0])
            if free > .999:
                continue
            P, K, E = (B[n][0] for n in names[:3])
            end = B[names[3]][0] if len(names) > 3 else E
            Rf = rotm(*r)                                    # how the foot is turned in the world
            T = end + l + Rf @ (E - end)                     # so the ankle must be here
            p1 = W[names[0]][1]
            par = W[B[names[0]][2]][0]
            a, b_ = np.linalg.norm(K - P), np.linalg.norm(E - K)
            d = T - p1
            D = np.clip(np.linalg.norm(d), abs(a - b_) + 1e-4, (a + b_) * .9985)
            u = unit(d)
            bend = (K - P) - (E - P) * np.dot(K - P, E - P) / np.dot(E - P, E - P)
            pole = par @ unit(bend)
            pole = unit(pole - u * np.dot(u, pole))
            x = (a * a + D * D - b_ * b_) / (2 * D)
            K2 = p1 + u * x + pole * math.sqrt(max(a * a - x * x, 0))
            E2 = p1 + u * D
            nr = np.cross(E - P, unit(bend))
            n2 = np.cross(u, pole)
            W1 = frame_of(K2 - p1, n2) @ frame_of(K - P, nr).T
            W2 = frame_of(E2 - K2, n2) @ frame_of(E - K, nr).T
            Wn = [W1, W2, Rf] + ([rotm(0, 0, r[2])] if len(names) > 3 else [])
            if len(names) > 3:
                tr = s.val(c, ctl + '.toe')[0]
                Wn[3] = rotm(tr[0], tr[1], r[2] + tr[2])
            up = par
            for n, R in zip(names, Wn):
                loc = up.T @ R
                if free > 0:
                    q0 = Matrix(L[n][0].tolist()).to_quaternion()
                    loc = np.array(Matrix(loc.tolist()).to_quaternion().slerp(q0, free).to_matrix())
                L[n] = (loc, L[n][1], L[n][2])
                up = up @ loc
            W = s.fk(L)
        return L, W

    def clip(s, name, length, keys, live=None, fx=(), loop=False, after=None, settle=10, loose=None, **ev):
        """keys: {frame: {bone or control: rot or dict(rot, loc, scale)}}. live(f) -> extra offsets for that frame.
        fx: list of dicts, see fxkeys. after(f, W) may return more bone poses once the body is solved.
        loose(f): how much the springs of the chains count on that frame, 1 to 0 (0: the tail does exactly what the keys say, for a tail that strikes or is tucked in)."""
        tr = {}
        for f, pose in keys.items():
            for n, k in pose.items():
                k = k if isinstance(k, dict) else dict(rot=k)
                for w, x in k.items():
                    tr.setdefault((n, w), {})[f] = np.atleast_1d(np.asarray(x, float))
        for (n, w), t in tr.items():
            for f in (0, length):
                t.setdefault(f, np.ones(1) if w == 'scale' else np.zeros(3))
        ctl, still = [], live(0) if live else {}  # what moves by itself starts and ends in the stance
        for f in range(length + 1):
            c = {}
            for (n, w), t in tr.items():
                fr = sorted(t)
                x = pchip(fr, np.array([t[q] for q in fr]), np.array(float(f)))
                c.setdefault(n, {})[w] = float(x[0]) if w == 'scale' else x
            if live:
                for n, k in live(f).items():
                    k = k if isinstance(k, dict) else dict(rot=k)
                    for w, x in k.items():
                        o = c.setdefault(n, {})
                        z = still.get(n, {})
                        z = np.asarray(z.get(w, (0, 0, 0)) if isinstance(z, dict) else z, float)
                        o[w] = o.get(w, 1.0) * x if w == 'scale' else np.asarray(o.get(w, (0, 0, 0)), float) + x - z
            ctl.append(c)
        poses = [s.solve(c)[0] for c in ctl]
        for bones, k0, k1, drag in s.chains:
            s.trail(poses, bones, k0, k1, drag, loop, settle, loose)
        W = [s.fk(L) for L in poses]
        if after:
            for f in range(length + 1):
                add = after(f, W[f])
                if add:
                    poses[f].update(add)
                    W[f] = s.fk(poses[f])
        out = {f: {} for f in range(length + 1)}
        for b in s.order:
            R0, l0, k0 = s.st[b]
            same = all(np.abs(L[b][0] - R0).max() < 1e-6 and np.abs(L[b][1] - l0).max() < 1e-6 and abs(L[b][2] - k0) < 1e-6 for L in poses)
            if same:
                continue
            for f, L in enumerate(poses):
                R, l, k = L[b]
                out[f][b] = dict(rot=s.euler(R @ R0.T), loc=tuple(l - l0), scale=k)
        s.fxkeys(out, fx, length, W)
        s.m.clip(name, length, {f: p for f, p in out.items() if p}, loop=loop, **ev)
        s.m.clips[name]['world'] = W
        return W

    def fxkeys(s, out, fx, length, W):
        """fx: dict(bone, start, peak, hold, end, scale, loc, rot, on). loc and rot: a value or fn(f) (offset in metres and
        degrees). on: a bone the effect rides on. While it is off, an effect waits as a speck inside the body."""
        for n in s.fxb:
            h, _, par = s.m.bones[n]
            ev = [e for e in fx if e['bone'] == n]
            for f in range(length + 1):
                k, loc, rot = 0, None, (0, 0, 0)
                for e in ev:
                    a, p, z = e['start'], e['peak'], e['end']
                    q = e.get('hold', p)
                    if a < f < z:
                        k = smoothstep(f, a, p) if f < p else 1 if f <= q else 1 - smoothstep(f, q, z)
                        g = lambda w: e[w](f) if callable(e.get(w)) else e.get(w, (0, 0, 0))
                        sc = e.get('scale', 1)
                        sc = sc(f) if callable(sc) else sc
                        loc, rot = g('loc'), g('rot')
                        k = float(k) * np.asarray(sc, float)
                if loc is None:
                    if par is None or par == 'root':
                        hw = W[f]['hips'][1] if 'hips' in W[f] else s.park
                        loc = tuple(np.asarray(hw) - h)
                    else:
                        loc = (0, 0, 0)
                    k = HIDDEN
                k = np.maximum(k, HIDDEN)
                out[f][n] = dict(loc=tuple(float(x) for x in loc), rot=tuple(float(x) for x in rot),
                                 scale=float(k) if np.ndim(k) == 0 else tuple(float(x) for x in k))

    def trail(s, poses, bones, k0, k1, drag, loop, settle, loose=None):
        """Loose ends: each bone of the chain follows where the pose wants it on a spring, softer towards the tip."""
        n, B = len(poses), s.m.bones
        base = [s.fk(L) for L in poses]
        ax = [unit(B[b][1] - B[b][0]) for b in bones]
        want = np.array([[W[b][0] @ a for b, a in zip(bones, ax)] for W in base])
        pos = np.array([[W[b][1] for b in bones] for W in base])
        got = want.copy()
        for i in range(len(bones)):
            fr = k0 + (k1 - k0) * i / max(len(bones) - 1, 1)
            w = 2 * math.pi * fr / 30 / 4
            x, v = want[0, i].copy(), np.zeros(3)
            for lap in range(3 if loop else 1):
                for f in range(n):
                    g = (f - 1) % (n - 1) if loop else max(f - 1, 0)
                    vel = pos[f, i] - pos[g, i]
                    goal = want[f, i] - vel * drag * (i + 1) / len(bones)
                    for _ in range(4):
                        v += (goal - x) * w * w - v * 2 * s.damp * w
                        x = x + v
                    e = 1 if loop else 1 - smoothstep(f, n - 1 - settle, n - 1)
                    if loose:
                        e *= loose(f)
                    got[f, i] = unit(unit(x) * e + want[f, i] * (1 - e))
                    if loose and loose(f) <= 0:
                        x, v = want[f, i].copy(), np.zeros(3)
        for f, L in enumerate(poses):
            p = B[bones[0]][2]
            up = base[f][p][0]
            for i, b in enumerate(bones):
                old = base[f][b][0]
                new = swing(want[f, i], got[f, i]) @ old
                L[b] = (up.T @ new, L[b][1], L[b][2])
                up = new

    def bake(s, W, parts=None):
        """The solid model posed as in W, as (points, faces) for each part."""
        out = []
        for g in parts or [p for p in s.m.parts if not p.fx]:
            v = np.zeros_like(g.v)
            for b, w in s.m._weights(g).items():
                R, P, k = W[b]
                v += w[:, None] * ((g.v - s.m.bones[b][0]) @ R.T * k + P)
            out.append(Geo(v, g.f))
        return out


# ================================================================ kit 4: shapes
def seen(x, H, beat, P=None):
    """The frame of an attack that the game shows at the share x (0 to 1) of the time before the blow; the same sum as shown() in game/motion.js. H: frame of the blow, beat: seconds from the tap to the blow."""
    h, p = H / 30, (H - 13) / 30 if P is None else P / 30
    d = min(h - p, max(.12 * h / beat, (h - p) * .55)); s, t = h - d, x * h
    return 30 * (p * (1 - (1 - t / s) ** 1.35) if t < s else p + (h - p) * ((t - s) / d) ** 1.45)


def fxgeo(v, f, col, al, mat='fx'):
    c = np.ones((len(v), 4))
    c[:, :3] = rgb(col) if isinstance(col, str) else np.array([rgb(q) for q in col]) if isinstance(col[0], str) else col
    c[:, 3] = al
    return Geo(v, f, c, mat=mat)


def grid(P, closed=False, flip=False):
    """Faces for rows x columns of points."""
    n, k = P.shape[:2]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    return [q[::-1] for q in f] if flip else f


def outward(g):
    v = g.v - g.v.mean(0)
    vol = sum(np.dot(v[q[0]], np.cross(v[q[j]], v[q[j + 1]])) for q in g.f for j in range(1, len(q) - 1))
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def horn(path, r, sides=20, res=8, up=(0, 0, 1), sec=None):
    """A smooth pointed tube; q = (angle, 0, place along it 0..1). The point is a small round cap, never a needle."""
    g = tube(path, r, sides=sides, res=res, up=up, section=sec, sharp=180)
    L = g.p0[:, 2].max()
    g.p0 = np.stack([np.arctan2(g.p0[:, 1], g.p0[:, 0]), 0 * L + g.p0[:, 1], g.p0[:, 2] / L], 1)
    return g.surface('smooth')


def hoop(R, w, col, mid='#ffffff', al=.95, seg=64, soft=.0, flat=True):
    """A flat ring of light, bright in the middle of its band."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    P = np.stack([d * q for q in (R - w, R - w * .55, R - w * .3, R)])
    return fxgeo(P.reshape(-1, 3), grid(P, True), [col] * seg + [col] * seg + [mid] * seg + [col] * seg,
                 np.repeat([soft, al * .7, al, al * .55], seg))


def ribbon(path, w, side, col, mid='#ffffff', al=1.0, fade=(0, 1), res=6, heart=.35):
    """A band of light along a path, thin at both ends. side: the way its width lies."""
    p = spline(path, res)
    n = len(p)
    t = np.linspace(0, 1, n)
    k = np.sin(np.pi * np.clip(t, .02, .98)) ** .7
    s = unit(np.cross(np.gradient(p, axis=0), side)) if np.ndim(side) == 1 and len(side) == 3 else np.asarray(side)
    ww = (np.asarray(w) if np.ndim(w) else w * k)[:, None]
    P = np.stack([p + s * ww * q for q in (-1, -heart, heart, 1)])
    a = al * (fade[0] + (fade[1] - fade[0]) * smoothstep(t, 0, .6))
    return fxgeo(P.reshape(-1, 3), grid(P), [col] * n + [mid] * 2 * n + [col] * n, np.concatenate([a * .55, a, a, a * .55]))



# ================================================================ a skin that is finer where detail sits
def _only(g, on):
    """The part of a mesh whose faces are on."""
    f = np.array(g.f)[on]
    used = np.unique(f)
    new = -np.ones(len(g.v), int)
    new[used] = np.arange(len(used))
    o = Geo(g.v[used], new[f], mat=g.mat, sharp=180).surface('smooth')
    o.w = (g.w[0], g.w[1], g.w[2][used]) if g.w else None
    o.chart, o.grain = g.chart[on], g.grain
    return o


def skin(body, h, fine=(), tau=.03, relax=16, rigid=(), even=12):
    """One skin in pieces -> [Geo]. fine: (size of the quads, box lo, box hi) or (size, box lo, box hi, fn(points) -> above 0 inside).
    rigid: (bone, fn(points) -> 0..1), skin that follows one bone alone, as over a skull."""
    whole = body.lay(h, relax, tau, even=even)
    mid = lambda g: g.v[np.array(g.f)].mean(1)

    def inside(q, p):
        lo, hi = V(*q[1]), V(*q[2])
        p = np.column_stack([np.abs(p[:, 0]), p[:, 1:]]) if lo[0] >= 0 else p
        d = np.minimum(p - lo, hi - p).min(1)
        return np.minimum(d, q[3](p)) if len(q) > 3 else d
    out, c = [], mid(whole)
    out.append(_only(whole, np.all([inside(q, c) < h * .45 for q in fine], 0) if fine else np.ones(len(c), bool)))
    for q in fine:
        lo, hi = V(*q[1]), V(*q[2])
        for sg in ((1, -1) if lo[0] >= 0 else (1,)):
            a, b = (lo, hi) if sg > 0 else (V(-hi[0], *lo[1:]), V(-lo[0], *hi[1:]))
            g = body.lay(q[0], relax, tau, even=even, box=(a - 6 * q[0], b + 6 * q[0]))
            g = _only(g, inside(q, mid(g)) > -h * .45)
            g.fine = h / q[0]
            out.append(g)
    from mathutils.kdtree import KDTree
    kd = KDTree(len(whole.v))
    for i, p in enumerate(whole.v):
        kd.insert(p, i)
    kd.balance()
    for g in out[1:]:                                    # the same pull of the bones on both sides of a seam
        n = [kd.find_n(p, 6) for p in g.v]
        i = np.array([[k for _, k, _ in r] for r in n])
        w = 1 / (np.array([[d for _, _, d in r] for r in n]) + h * .3) ** 2
        W = (whole.w[2][i] * w[:, :, None]).sum(1)
        W[W < np.sort(W, 1)[:, [-min(4, W.shape[1])]]] = 0
        g.w = ('fixed', whole.w[1], W / W.sum(1, keepdims=True))
    for g in out:
        k, names, W = g.w
        for bone, fn in rigid:
            t = np.clip(fn(g.v), 0, 1)[:, None]
            if bone not in names:
                names, W = names + [bone], np.column_stack([W, np.zeros(len(W))])
            W = W * (1 - t)
            W[:, names.index(bone)] += t[:, 0]
        W[W < np.sort(W, 1)[:, [-min(4, W.shape[1])]]] = 0
        g.w = (k, names, W / W.sum(1, keepdims=True))
    return out


class Dino(Monster):
    """A monster of the deck. dense: how much more room than the body a part gets in the texture."""

    def __init__(s, slug, name, **info):
        super().__init__(slug, name, deck='Dino', type='Dinosaur', **info)
        global _BONES
        _BONES = s.bones

    def hide(s, parts, paint):
        for g in parts:
            s.add(g.brush(paint)) if g.w else None
        return parts

    def add(s, geo, *a, **k):
        n = len(s.parts)
        g = super().add(geo, *a, **k) if a or k.get('bone') or k.get('bones') or not geo.w else s._keep(geo, k)
        for h in s.parts[n:]:
            h.dense = getattr(geo, 'dense', None) or min(getattr(geo, 'fine', 1.0), 2.2)
            h.chart = getattr(geo, 'chart', None)
        return g

    def _keep(s, geo, k):
        g = geo.copy()
        g.fx = False
        s.parts.append(g)
        return g

    def _weights(s, g):
        if g.w[0] == 'fixed':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)

    def _make_object(s, name, parts):
        if name.endswith('_body'):
            for i, g in enumerate(parts):
                if DRAFT and g.art:                      # the draft shows the paint at the corners of the mesh
                    import brush
                    t = brush.Tex(g._p0().astype(np.float32), g.v.astype(np.float32), g.normals().astype(np.float32), g.col[:, :3].astype(np.float32), np.zeros(len(g.v), np.float32), .012)
                    g.art(t)
                    g.col[:, :3] = np.clip(t.col, 0, 1)
            s._dense = np.concatenate([np.full(len(g.f), getattr(g, 'dense', 1.0)) for g in parts])
        ob = super()._make_object(name, parts)
        if name.endswith('_body'):                       # the texture is cut between limb and trunk, so that no fold lies on another
            me, at, group = ob.data, 0, np.zeros(len(ob.data.polygons), int)
            for i, g in enumerate(parts):
                c = getattr(g, 'chart', None)
                group[at:at + len(g.f)] = i * 10000 + (c if c is not None else 0)
                at += len(g.f)
            seen = {}
            for q in me.polygons:
                for k in q.edge_keys:
                    seen.setdefault(k, set()).add(group[q.index])
            for e in me.edges:
                e.use_seam = len(seen.get(e.key, ())) > 1
        return ob

    def _apart(s, me):
        """Faces of one piece of the texture that lie upon each other are moved to pieces of their own."""
        import bmesh
        bm = bmesh.from_edit_mesh(me)
        lay_, moved = bm.loops.layers.uv.active, 0
        bm.faces.ensure_lookup_table()
        F_ = len(bm.faces)
        uv = [np.array([l[lay_].uv[:] for l in f.loops]) for f in bm.faces]
        near = {}
        isl = -np.ones(F_, int)
        n = 0
        for f0 in bm.faces:                              # pieces: neighbours that share their corners in the picture
            if isl[f0.index] >= 0:
                continue
            isl[f0.index], todo = n, [f0]
            while todo:
                f = todo.pop()
                for l in f.loops:
                    o = l.link_loop_radial_next
                    if o.face.index != f.index and isl[o.face.index] < 0:
                        if (l[lay_].uv - o.link_loop_next[lay_].uv).length < 1e-6 and (l.link_loop_next[lay_].uv - o[lay_].uv).length < 1e-6:
                            isl[o.face.index] = n
                            todo.append(o.face)
            n += 1
        for i in range(F_):
            q = uv[i]
            a, b = q[1] - q[0], q[2] - q[0]
            near.setdefault(isl[i], []).append((i, q.mean(0), np.sqrt(abs(a[0] * b[1] - a[1] * b[0])), math.copysign(1, a[0] * b[1] - a[1] * b[0])))
        def within(p, q):
            """The middle of one face lies well inside the other."""
            s_ = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for a, b in zip(q, np.roll(q, -1, 0))]
            return min(s_) > 0 or max(s_) < 0
        shift = 10.
        for k, L in near.items():
            if len(L) < 3:
                continue
            c, r, sg = np.array([x[1] for x in L]), np.array([x[2] for x in L]), np.array([x[3] for x in L])
            h = max(np.median(r), 1e-9)
            cell = {}
            for j, p in enumerate(np.floor(c / h).astype(int)):
                cell.setdefault(tuple(p), []).append(j)
            flip = sg != (1 if (sg > 0).sum() * 2 >= len(sg) else -1)
            out = np.zeros(len(L), bool)
            for (x, y), J in cell.items():
                near_ = [j for a in (-1, 0, 1) for b in (-1, 0, 1) for j in cell.get((x + a, y + b), ())]
                for j in J:
                    for o in near_:
                        if o > j and not (out[o] or out[j]) and abs(c[o] - c[j]).max() < 1.1 * max(r[o], r[j]) and (within(c[o], uv[L[j][0]]) or within(c[j], uv[L[o][0]])):
                            out[o if flip[o] or not flip[j] else j] = True
            for j in np.nonzero(out)[0]:
                for l in bm.faces[L[j][0]].loops:        # each on its own: few, and small
                    l[lay_].uv.x += shift
                shift += 2.
                moved += 1
        bmesh.update_edit_mesh(me)
        print(f'  texture: {n} pieces, {moved} folded faces laid apart')

    def _textures(s, body, size, tint, relief):
        """As in forge, but heads, feet and eyes get more room in the texture than the back."""
        real, dense = bpy.ops.uv.smart_project, s._dense

        def project(**k):
            real(**k)
            bpy.ops.object.mode_set(mode='OBJECT')
            me = body.data
            uv = np.empty(len(me.loops) * 2, np.float32)
            me.uv_layers[0].data.foreach_get('uv', uv)
            n = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get('loop_total', n)
            uv = uv.reshape(-1, 2) * np.repeat(dense, n)[:, None].astype(np.float32)
            me.uv_layers[0].data.foreach_set('uv', uv.ravel())
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.select_all(action='SELECT')
            s._apart(me)
            bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=1.5 / size, shape_method='CONVEX')

        class Uv:
            __getattr__ = lambda q, a: project if a == 'smart_project' else getattr(bpy.ops.uv, a)

        class Ops:
            __getattr__ = lambda q, a: Uv() if a == 'uv' else getattr(bpy.ops, a)

        class Bpy:
            __getattr__ = lambda q, a: Ops() if a == 'ops' else getattr(bpy, a)
        forge.bpy = Bpy()
        try:
            super()._textures(body, size, tint, relief)
        finally:
            forge.bpy = bpy


# ================================================================ kit 2: hide
def _many(fn, *a):
    """fn over long arrays in pieces, on all cores."""
    n = max(1, len(a[0]) // 60000)
    got = list(_POOL.map(lambda q: fn(*q), zip(*[np.array_split(x, n) for x in a])))
    return [np.concatenate(q) for q in zip(*got)] if isinstance(got[0], tuple) else np.concatenate(got)


class Hide:
    """Where a point of the skin lies on the animal. s: metres along the spine line (from the nose), a: degrees round it (0 back, 180 belly),
    r: metres from it, limb: 1 on arms and legs, b: from the back 0 to the belly 1, also on the limbs, where the inner side is the light one."""

    def __init__(h, t, spine, trunk, limbs, soft=.09):
        h.t, h.x = t, np.abs(t.wx)
        p = np.stack([h.x, t.wy, t.wz], 1).astype(float)
        def fn(q):
            s, a, r = spine.coords(q)
            tr = np.min([k(q)[0] for k in trunk], 0)
            li = np.min([k(q)[0] for k in limbs], 0) if limbs else tr + 9
            return s * spine.L, np.abs(a), r, tr, li
        h.s, h.a, h.r, tr, li = (q.astype(np.float32) for q in _many(fn, p))
        h.limb = smoothstep(tr - li, -soft * .6, soft * 1.4).astype(np.float32)
        n = t.n
        side = np.clip(.49 - .28 * n[:, 2] - .20 * n[:, 0] * np.sign(t.wx) - .14 * np.minimum(n[:, 0] * np.sign(t.wx), 0), 0, 1)
        h.b = (h.a / 180 * (1 - h.limb) + side * h.limb).astype(np.float32)

    def base(h, line=.60, soft=.10, belly=SAND, wave=.03):
        """Countershading in the animal's own colours (see coat): dark back, warmer flank, sand belly."""
        t, (spine_, back, flank, low) = h.t, COAT
        b = h.b + t.noise(.5, 3, 2, 'w') * wave
        t.paint(t.ramp(b, [(0, spine_), (line * .20, spine_), (line * .40, back), (line * .62, flank), (line * .86, low), (line + soft * .6, belly), (line + soft * 1.6, CREAM), (1, '#fff4da')]))
        tall = float(np.percentile(t.wz, 97))                                    # darker towards the feet: the eye goes up to the head
        t.shade(.34, 1 - smoothstep(t.wz, .04 * tall, .55 * tall), '#4a1c0c')
        t.shade(.35, smoothstep(t.hollow, .25, .8), '#5a2418')
        return h

    def stripes(h, every, reach=120, width=.5, colour=UMBER, seed=0, lean=.0, wobble=.05, on=1., fork=.35, start=0, amount=.92, limbs=0.):
        """Tiger stripes that hang from the back and run out to a point, each to its own depth."""
        t = h.t
        u = (h.s + lean * h.a / 90 + t.noise(.35, seed, 2, 'w') * wobble) / every
        k = np.floor(u).astype(np.int64)
        import brush
        long = reach * (.72 + .42 * brush._hash(k, k * 0, k * 0, seed))
        q = np.clip((h.a - start) / (long - start), 0, 1)
        half = width / 2 * np.clip(1 - q ** 1.6, 0, 1) ** .8 * (.80 + .20 * smoothstep(q, 0, .3))
        d = half - np.abs(u % 1 - .5)
        split = np.sin(np.pi * np.clip((q - .22) / .62, 0, 1)) * fork * width * .5 * (np.floor(h.s * 0 + k) % 2 == 0)   # a stripe opens in the middle as a tiger's does
        m = t.soft(d * every, .006) * (1 - t.soft((split - np.abs(u % 1 - .5) - .02) * every, .006) * (split > .03))
        m = m * on * (1 - h.limb * (1 - limbs)) * (h.a >= start)
        t.paint(colour, m * amount)
        return m

    def rings(h, limb, every, width=.45, colour=UMBER, lo=0., hi=1., on=1., seed=4, amount=.85):
        """Bars round a leg or the tip of a tail, open at the inner side."""
        t = h.t
        p = np.stack([h.x, t.wy, t.wz], 1).astype(float)
        s, a, d = _many(lambda q: (*limb.coords(q)[:2], limb(q)[0]), p)
        u = (s * limb.L + t.noise(.2, seed, 1, 'w') * .02) / every
        out = smoothstep(t.n[:, 0] * np.sign(t.wx), -.45, .25)
        m = t.soft((width / 2 * out - np.abs(u % 1 - .5)) * every, .005) * t.soft(.03 - d, .02) * smoothstep(s, lo, lo + .08) * (1 - smoothstep(s, hi - .06, hi)) * on
        t.paint(colour, m * amount)
        return m

    def scatter(h, every, seed=0, jitter=.6):
        """Points strewn evenly over the trunk -> (metres to the nearest, a number for each)."""
        import brush
        u, v = h.s / every, np.radians(h.a) * h.r / every
        i, j = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64)
        best, num = np.full(len(u), 9, np.float32), np.zeros(len(u), np.float32)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                x, y = i + a, j + b
                ox, oy = brush._hash(x, y, x * 0, seed + 1), brush._hash(x, y, x * 0, seed + 2)
                d = np.hypot(x + .5 + (ox - .5) * jitter + .5 * (y % 2) - .25 - u, y + .5 + (oy - .5) * jitter - v)
                near = d < best
                num = np.where(near, brush._hash(x, y, x * 0, seed + 3), num)
                best = np.where(near, d, best)
        return best * every, num

    def dapples(h, every, size, colour=SAND, seed=1, lo=8, hi=95, on=1., amount=.85, vary=.35, ring=None):
        """Fawn spots over back and flank."""
        t = h.t
        d, k = h.scatter(every, seed)
        size_ = size * (1 + (k - .5) * 2 * vary)
        m = t.soft(size_ - d, .006)
        m = m * smoothstep(h.a, lo, lo + 10) * (1 - smoothstep(h.a, hi - 15, hi)) * on
        if ring is not None:
            t.paint(ring, t.soft(size_ * 1.45 - d, .01) * .7 * smoothstep(h.a, lo, lo + 10) * (1 - smoothstep(h.a, hi - 15, hi)) * on)
        t.paint(colour, m * amount)
        return m

    def pebbles(h, size=.04, on=1., depth=.002, seed=0, rim=.45, tone=.14):
        """The small scales that do not overlap: a paving of round pebbles."""
        t = h.t
        mid, edge_, k = t.cells(size, seed, 'w', .55)
        dome = smoothstep(edge_, .0, .55).astype(np.float32)
        t.shade(rim, (1 - smoothstep(edge_, .02, .22)) * on, '#4a1c12')
        t.light(tone, smoothstep(k, .6, 1) * on * dome, SAND)
        t.shade(tone * 1.3, smoothstep(k, .4, 0) * on * dome)
        t.raise_(depth * .55, smoothstep(edge_, 0, .8) * on)
        return h

    def bosses(h, rows, colour=TAWNY, seed=0, depth=.014, on=1., shadow=.55, jitter=.12):
        """Large feature scales in rows along the body: (angle from the back, distance, size) each. Each is a low cone with a pale peak."""
        import brush
        t, all_ = h.t, 0
        for i, (ang, every, size) in enumerate(rows):
            u = h.s / every + .5 * (i % 2)
            k = np.floor(u).astype(np.int64)
            z = brush._hash(k, k * 0 + i, k * 0, seed)
            d = np.hypot((u % 1 - .5 + (z - .5) * jitter) * every, np.radians(h.a - ang) * h.r) / (size * (.50 + .75 * z))
            m = t.soft((1 - d) * size, .004) * (1 - h.limb) * on
            rim = np.clip(1 - np.abs(d - 1.08) / .22, 0, 1) * (1 - h.limb) * on
            t.shade(shadow, rim, '#3a140c')
            t.paint(colour, m * .8).light(.45, np.clip(1 - d * 1.6, 0, 1) * m, CREAM)
            t.raise_(depth, np.clip(1 - d, 0, 1) ** .7 * m)
            all_ = np.maximum(all_, m)
        return all_

    def plumage(h, size=.05, on=1., depth=.004, long=1.7, shade=.55):
        """Rows of small feathers that lie along the body, from the nose to the tail."""
        t = h.t
        up = np.where(h.limb > .5, t.wz, -h.s)
        u = np.where(h.limb > .5, (t.wy * np.abs(t.n[:, 0]) + t.wx * np.abs(t.n[:, 1])), np.radians(h.a) * h.r)
        r, rim, k = t.scales(u, up, size, long)
        t.shade(shade, rim * on, '#3a140c').light(.20, smoothstep(r, .6, .95) * on, SAND).shade(.16, k * on)
        t.raise_(depth, r * on)
        return k

    def belly(h, every=.09, at=140, on=1., colour=SAND):
        """Broad quiet folds across throat and belly."""
        t = h.t
        m = smoothstep(h.a, at, at + 14) * (1 - h.limb) * on
        f = np.abs((h.s / every) % 1 - .5) * 2
        t.shade(.30, smoothstep(f, .80, 1) * m, '#8a4a2a').raise_(.006, (1 - f ** 4) * m)
        return h

    def light(h, amount=.16, at=52, width=26):
        """The soft band of light on the shoulder of the form."""
        h.t.light(amount, np.exp(-((h.a - at) / width) ** 2) * (1 - h.limb), '#ffd9a0')
        return h

    def mask(h, eye, nose, back, width=.05, colour=UMBER, line=CREAM):
        """The sign of the family: a dark stripe from the nostril through the eye to the neck, with a pale line under it."""
        t = h.t
        path = [(p[1], p[2]) for p in (nose, eye, back)]
        for w, dz, c, a in ((width * .55, -width * .72, line, .9), (width, 0, colour, .92)):
            pts = [(path[0][0], path[0][1] + dz * .4), ((path[0][0] + path[1][0]) / 2, (path[0][1] + path[1][1]) / 2 + dz * .8), (path[1][0], path[1][1] + dz), ((path[1][0] + path[2][0]) / 2, (path[1][1] + path[2][1]) / 2 + dz * 1.1), (path[2][0], path[2][1] + dz)]
            d, k = t._way(t.wy, t.wz, np.array(pts), False, 6)
            half = w * np.clip(np.sin(np.pi * np.clip(k * .86 + .10, 0, 1)), 0, 1) ** .7
            t.paint(c, t.soft(half - d, .004) * a * smoothstep(np.abs(t.n[:, 0]) + np.clip(t.n[:, 2], 0, 1) * 0, .10, .35))
        return h


# ================================================================ kit 3: parts every species needs
def frame3(d, up=(0, 0, 1)):
    """Columns: side, up, out."""
    d = unit(d)
    u = unit(V(*up) - d * np.dot(V(*up), d))
    return np.stack([np.cross(u, d), u, d], 1)


class Eye:
    """A wet eye with a slit, set in a swollen lid with an almond opening."""

    def __init__(e, m, at, look, R, brow=.0, wide=.98, high=.56, turn=0, iris=('#ffcf52', '#e0801e', '#7a2c0c'), bone='head', lid='lid.L'):
        e.m, e.at, e.R, e.iris, e.bone = m, V(*at), R, iris, bone
        e.F = frame3(look)
        c, s = math.cos(rad(turn)), math.sin(rad(turn))   # turn: the front corner of the eye sinks
        e.F = e.F @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        e.wide, e.high = wide, high
        m.bone(lid, e.at, e.at + e.F[:, 0] * R, bone)
        e.lid = lid

    def _ell(e, off, r, k, cut=False):
        q = Ell(e.at + e.F @ V(*off) * e.R, tuple(x * e.R for x in r), k=k * e.R, bones=[e.bone], cut=cut)
        q.M = e.F
        return q

    def flesh(e):
        return [e._ell((0, .04, .0), (1.55, 1.34, 1.24), .9)]

    def hole(e):
        return [e._ell((0, -.13, .95), (e.wide, e.high, .82), .32, True)]

    def add(e, paint=None):
        g = ball(1, 26, 18, sharp=180)
        g.p0 = g.v.copy()
        g.v = g.v @ (e.F.T * e.R) + e.at
        a0, a1, a2 = e.iris

        def eye(t):
            x, y = t.x, t.y
            q = np.hypot(x, y)
            q = np.where(t.z > 0, q, 2 - q)
            th = np.arctan2(y, x)
            t.paint('#2a120a')
            f = .5 + .5 * np.sin(th * 23 + 3 * np.sin(th * 5)) * np.sin(th * 9 + 1)
            t.paint(t.ramp(q + f * .08, [(.12, a0), (.45, a1), (.86, a2)]), t.soft(.84 - q, .02))
            t.shade(.6, np.exp(-((q - .84) / .07) ** 2), '#200a06')
            t.shade(.45, smoothstep(y, .1, .62), '#3a1206')                 # the shade of the lid
            t.paint('#0c0605', t.soft(.17 * np.sqrt(np.clip(1 - (y / .72) ** 2, 0, 1)) - np.abs(x), .02) * (np.abs(y) < .72))
            for _ in (0,):
                t.paint('#fff6e4', t.soft(.13 - np.hypot(x + .24, y - .24), .02) * .95)
                t.paint('#ffe2a8', t.soft(.07 - np.hypot(x - .26, y + .26), .03) * .5)
        g.dense = 3.0
        e.m.add(g.paint('#ffffff').use('gem').surface('smooth').brush(eye), e.bone, mirror=True)
        # the upper lid waits inside the brow and slides over the eye
        n, k = 14, 6
        th, ph = np.linspace(.10, math.pi - .10, n), np.linspace(rad(44), rad(150), k)
        P = np.array([[(math.cos(a), math.sin(a) * math.sin(b), -math.sin(a) * -math.cos(b)) for a in th] for b in ph])
        P = P[..., [0, 1, 2]] * 1.045
        lid = Geo((P.reshape(-1, 3) * V(1, 1, 1)) @ (e.F.T * e.R) + e.at, grid(P), sharp=180)
        nn = lid.normals()
        if (nn * (lid.v - e.at)).sum() < 0:
            lid.f = [q[::-1] for q in lid.f]
        lid.dense = 1.5
        e.m.add(lid.paint(BARK).surface('smooth'), e.lid, mirror=True)

    def shut(e, amount):
        """Pose of both lids, amount 0..1."""
        R = np.array(Matrix.Rotation(rad(88 * amount), 3, Vector(e.F[:, 0])))
        x = [math.degrees(q) for q in Matrix(R.tolist()).to_euler('XYZ')]
        return both(e.lid[:-2], *x)


def teeth(m, bone, line, n, long, r, down, lean=.15, inwards=.12, first=.02, last=.98, gum=.35, sides=9):
    """Conical teeth along a line (points from the front to the back of one side), with their roots in the gum. long: fn(0..1) -> metres."""
    c = spline(line, 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    out = None
    for i, u in enumerate(np.linspace(first, last, n)):
        o = np.array([np.interp(u * d[-1], d, c[:, j]) for j in range(3)])
        L = long(u) * (1 if i % 2 == 0 else .80)
        q = V(0, 0, -1 if down else 1)
        back, side = V(0, 1, 0), V(-1, 0, 0)
        tip = o + q * L + back * L * lean * 1.6 + side * L * inwards
        g = horn([o - q * L * gum, o + q * L * .30, o + q * L * .70 + back * L * lean * .5 + side * L * inwards * .4, tip], [r * L * .9, r * L, r * L * .62, r * L * .08], sides=sides, res=2)
        out = g if out is None else out + g

    def ivory(t):
        t.paint(t.ramp(t.z, [(0, '#8a5a3a'), (.32, '#c89a62'), (.5, '#f0dcae'), (1, '#fff8e6')]))
    out.dense = 1.8
    m.add(out.paint('#ffffff').use('bone').brush(ivory), bone, mirror=True)


def claw(path, r, tone=(HORN, '#6a4a34', HORN2), sides=14, res=5):
    """A curved claw or horn, dark at the root and pale at its worn point."""
    r = [q if np.ndim(q) else (q, q) for q in r] if any(np.ndim(q) for q in r) else r
    g = horn(path, r, sides=sides, res=res)

    def paint(t):
        t.paint(t.ramp(t.z, [(0, tone[0]), (.55, tone[1]), (1, tone[2])]))
        t.shade(.35, smoothstep(np.sin(t.x * 5 + 1), .55, .95) * (1 - t.z) * .7)
        t.light(.25, smoothstep(np.cos(t.x - 1.2), .7, 1) * .8, CREAM)
    g.dense = 1.6
    return g.paint('#ffffff').use('bone').brush(paint)


class Leg:
    """A hind leg that stands on its toes: thigh, shin, a long foot and three toes with claws. All points for the left side."""

    def __init__(q, m, name, parent, hip, knee, ankle, ball_, r, toes, toe_r, claw_len, k=.12, bones=('leg1', 'leg2', 'foot', 'toe'), hallux=None, thigh_top=None, pad=1.0, claw_r=1.0, blunt=False):
        q.m, q.claws = m, []
        B = [b + '.L' for b in bones]
        q.bones = B
        hip, knee, ankle, ball_ = (V(*p) for p in (hip, knee, ankle, ball_))
        mid = np.mean([V(*t) for t in toes], 0)
        m.bone(B[0], hip, knee, parent); m.bone(B[1], knee, ankle, B[0]); m.bone(B[2], ankle, ball_, B[1]); m.bone(B[3], ball_, (mid + ball_) / 2, B[2])
        h1, h2, h3, kn, c1, c2, an, mt, bl = r                # thigh at top, middle and low; knee; calf; ankle; foot; ball
        top = V(*thigh_top) if thigh_top is not None else hip + (hip - knee) * .10
        a1, a2 = hip + (knee - hip) * .42, hip + (knee - hip) * .80
        c_ = knee + (ankle - knee) * .30
        fwd = unit(knee - hip)
        q.thigh = Limb([top, a1 + V(.0, .02, 0), a2, knee, c_ + V(0, .03, 0), knee + (ankle - knee) * .68, ankle, (ankle + ball_) / 2, ball_], [h1, h2, h3, kn, c1, c2, an, mt, bl], k=k * 1.6, bones=B[:3], up=(0, -1, 0))
        q.prims, q.toes = [q.thigh], []
        toes = [V(*t) for t in toes] + ([V(*hallux)] if hallux is not None else [])
        for i, tip in enumerate(toes):
            d = tip - ball_
            tr = toe_r * (1 if i < 3 else .7) * (1.12 if i == 1 else 1)
            L = np.linalg.norm(d)
            z = tr * .92
            pts = [ball_ + V(0, .0, -.01), ball_ + d * .35 + V(0, 0, max(L * .10, 0) + z * .25), ball_ + d * .70 + V(0, 0, z * .15), V(tip[0], tip[1], z * .95)]
            limb = Limb(pts, [tr * 1.05, tr, tr * .92, tr * .86], k=toe_r * .7, bones=[B[3]])
            q.prims.append(limb)
            q.toes.append(limb)
            u = unit(V(d[0], d[1], 0))
            cl = claw_len * (1 if i < 3 else .75) * (1.12 if i == 1 else 1)
            o = V(tip[0], tip[1], z * 1.15)
            if blunt:                                    # a broad nail, as on a hoofed foot
                q.claws.append(claw([o - u * tr * .4, o + u * cl * .3, o + u * cl * .8 - V(0, 0, z * .3), o + u * cl * 1.05 - V(0, 0, z * .55)], [(tr * claw_r, tr * .85), (tr * claw_r, tr * .80), (tr * .85 * claw_r, tr * .52), (tr * .50 * claw_r, tr * .22)], sides=16))
                continue
            q.claws.append(claw([o - u * tr * .3, o + u * cl * .35 + V(0, 0, z * .22), o + u * cl * .75 + V(0, 0, -z * .15), o + u * cl + V(0, 0, -z * .98)], [tr * .60 * claw_r, tr * .60 * claw_r, tr * .36 * claw_r, tr * .05]))
        q.prims.append(Ell(ball_ + V(0, -.02, -ball_[2] + toe_r * .95), (toe_r * 1.9 * pad, toe_r * 2.0 * pad, toe_r * .95), k=toe_r, bones=[B[3]]))

    def add(q):
        for g in q.claws:
            q.m.add(g, q.bones[3], mirror=True)


def shield(center, normal, R, dish_, thick=.05, nr=16, nt=120, power=1.6, mat='skin'):
    """A bony frill: a dished disc with a soft rim. R: fn(angle, degrees from the right over the top) -> metres; dish_: fn(r 0..1, angle) -> metres
    along the normal. Painted in its own coordinates: t.x, t.y metres in the disc, t.z +1 on the front, -1 on the back."""
    n = unit(V(*normal))
    x = V(1, 0, 0)
    u = np.cross(n, x)
    u = u if u[2] > 0 else -u
    a = np.linspace(0, 360, nt, endpoint=False)
    Rr = np.array([R(q) for q in a])
    r_ = np.linspace(0, 1, nr) ** .8
    rows = [(r, 1) for r in r_[1:]] + [(r, -1) for r in r_[1:][::-1]]
    v, p = [], []
    for r, s in rows:
        c, q = np.cos(np.radians(a)) * Rr * r, np.sin(np.radians(a)) * Rr * r
        h = thick / 2 * (1 - r ** 6) ** .5
        d = np.array([dish_(r, z) for z in a]) + s * (h + .002)
        v.append(V(*center) + np.outer(c, x) + np.outer(q, u) + np.outer(d, n))
        p.append(np.column_stack([c, q, np.full(nt, float(s))]))
    k = len(rows)
    v = np.vstack(v + [(V(*center) + n * (dish_(0, 0) + thick / 2))[None], (V(*center) + n * (dish_(0, 0) - thick / 2))[None]])
    f = grid(np.zeros((k, nt, 3)), True) + [((j + 1) % nt, j, k * nt) for j in range(nt)] + [((k - 1) * nt + j, (k - 1) * nt + (j + 1) % nt, k * nt + 1) for j in range(nt)]
    g = outward(Geo(v, f, sharp=180, mat=mat))
    g.p0 = np.vstack(p + [[[0, 0, 1]], [[0, 0, -1]]])
    g.dense = 1.5
    return g.paint('#ffffff').surface('smooth')


# ---------------------------------------------------------------- amber: the element of the deck. What the display form of each species is made of
AMBER = ('#5e1e06', '#b5430a', '#ea7a10', '#ffab2a', '#ffd772')


PALE = ('#8a5a22', '#d59a45', '#f0c878', '#fae3ae', '#fff3d4')                 # old, clear amber
EMBER = ('#2a0603', '#8c1507', '#d2300c', '#f5581a', '#ffa040')                # the red kind, as if it still burned


def amber(t, heart, x, y, size, seed=0, inside=None, bubbles=.10, tone=AMBER):
    """Old resin with light in it. heart: 1 where it glows, 0 at the dark rim; x, y: metres over its face; size: how wide the face is.
    inside: a mask 0..1 of the thing that was caught in it; it gets a halo and lies deep."""
    on = [x, y, x * 0]
    flow = t.noise(size * .55, seed, 2, on, (1.6, .7, 1))                        # slow bands, as the resin ran
    k = np.clip(heart + flow * .13, 0, 1)
    t.paint(t.ramp(k, [(0, tone[0]), (.25, tone[1]), (.55, tone[2]), (.82, tone[3]), (1, tone[4])]))
    b = t.noise(size * .20, seed + 5, 1, on, (2.5, .5, 1))
    t.light(.22, smoothstep(b, .45, .8) * k, '#ffe08a').shade(.25, smoothstep(-b, .45, .8), '#7a2404')
    if bubbles:
        for i, (every, r) in enumerate(((size * .55, size * .030), (size * .8, size * .055))):
            d, _, n = t.cells(every, seed + 11 + i, on, .8)
            q = d * every
            m = (n > .35)
            t.light(.75, t.soft(r - q, .003) * m * (q > r * .55), '#fff0b8').shade(.25, t.soft(r * .55 - q, .003) * m, '#8a3206')
    if inside is not None:
        t.light(.30, smoothstep(inside, .02, .5) * (1 - smoothstep(inside, .5, .9)), '#ffe08a')
        t.paint('#33120a', smoothstep(inside, .45, .75) * .90)
    return t


def cut_in(d, halo):
    """A distance (above 0 inside) as the mask amber() wants: 1 inside, falling off over halo metres."""
    return np.clip(.62 + d / halo * .6, 0, 1) * (d > -halo)


def fern(x, y, long, wide):
    """A frond that stands at (0, 0) and grows along y. -> distance inside, in metres"""
    u = y / long
    w = wide * np.sin(np.pi * np.clip(u * .86 + .12, 0, 1)) ** .7 * (1 - .55 * np.clip(u, 0, 1))
    every = long / 9
    s = y - np.abs(x) * .75
    leaf_ = (.34 - .16 * np.abs(x) / np.maximum(w, 1e-4) - np.abs((s / every) % 1 - .5)) * every
    leaf_ = np.minimum(leaf_, w - np.abs(x))
    stem = long * .016 * (1.3 - u) - np.abs(x)
    return np.where((u > .0) & (u < 1), np.maximum(leaf_, stem), -.05)


def dragonfly(x, y, size):
    """Seen from above, its head towards +y."""
    X = np.abs(x) / size
    Y = y / size
    b = np.maximum(.045 - np.hypot(X, np.maximum(np.abs(Y + .22) - .34, 0)), .085 - np.hypot(X, Y - .24))
    b = np.maximum(b, .07 - np.hypot(X, Y - .38))
    for a, c, l in ((.20, .28, .52), (-.28, .16, .47)):
        ca, sa = math.cos(a), math.sin(a)
        p, q = (X - .04) * ca + (Y - c) * sa, -(X - .04) * sa + (Y - c) * ca
        wing = 1 - np.hypot((p - l / 2) / (l / 2), q / (.085 + .03 * p))
        vein = np.abs(q) - .012
        b = np.maximum(b, np.minimum(wing * .08, np.where(wing > .22, np.maximum(-vein, .02 - np.abs((p * 9) % 1 - .5) * .10), .05)))
    return b * size


def ammonite(x, y, R):
    """A coiled shell with ribs."""
    d, a = np.hypot(x, y) / R, np.arctan2(y, x)
    turn = (np.log(np.maximum(d, .02)) / math.log(1.95) - a / (2 * np.pi)) % 1
    wall = np.minimum(turn, 1 - turn)
    rib = np.abs((a / (2 * np.pi) * 26 + turn * 1.5) % 1 - .5)
    m = np.where(wall < .085, -.4, np.where(rib < .13, -.12, .2))
    return np.minimum(m * .10, 1 - d) * R


def fish(x, y, L):
    """A little fossil fish swimming towards -x: outline, eye, back bone and ribs."""
    X, Y = x / L, y / L
    h = .19 * np.sin(np.pi * np.clip(X + .5, 0, 1) ** .75) ** .8
    body = np.where(np.abs(X) < .5, h - np.abs(Y), -.3)
    tl = np.where((X > .34) & (X < .66), (X - .34) * .62 - np.abs(Y), -.3)
    tl = np.minimum(tl, .66 - .18 * (1 - np.abs(Y) / .2) - X)
    fin = np.where((X > -.12) & (X < .22), .30 - .5 * np.abs(X - .02) - np.abs(Y - .04), -.3)
    d = np.maximum(np.maximum(body, tl), np.minimum(fin, .2))
    bone = np.minimum(np.abs(Y) - .014, np.where(np.abs(Y) < h * .72, np.abs((X * 11 - np.abs(Y) * 2.2) % 1 - .5) * .09 - .012, .05))
    d = np.where((X > -.24) & (X < .42) & (bone < 0), -.02, d)
    eye = .030 - np.hypot(X + .36, Y - .035)
    return np.where(eye > 0, -.02, d) * L


def bones_in(x, y, segs):
    """Bones drawn as tapering strokes: segs [(x0, y0, r0, x1, y1, r1)] -> distance inside, in metres."""
    d = np.full(len(x), -9., np.float32)
    for x0, y0, r0, x1, y1, r1 in segs:
        ex, ey = x1 - x0, y1 - y0
        k = np.clip(((x - x0) * ex + (y - y0) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
        knob = 1.35 * (r0 + (r1 - r0) * k) * (.72 + .45 * np.abs(2 * k - 1) ** 3)
        d = np.maximum(d, knob - np.hypot(x - x0 - ex * k, y - y0 - ey * k))
    return d


def skeleton(x, y, L):
    """A whole small dinosaur, as it lay down: skull at x = 0, tail towards +x, L long, its back up. -> distance inside, in metres."""
    X, Y = x / L, y / L
    u = np.linspace(.13, .97, 34)
    back_ = np.interp(u, [.13, .24, .40, .55, .75, .97], [.150, .118, .150, .140, .105, .085])
    segs = []
    for i in range(len(u) - 1):                                                # vertebrae, each a small knuckle
        r = float(np.interp(u[i], [.13, .4, .55, .97], [.0085, .0135, .0135, .0035]))
        segs.append((u[i] + .003, back_[i], r, u[i + 1] - .003, back_[i + 1], r))
        if .22 < u[i] < .72:
            h = .026 * math.sin(math.pi * (u[i] - .20) / .54) + .006
            segs.append((u[i] + .010, back_[i] + .008, .0042, u[i] + .020, back_[i] + .012 + h, .0030))
    for i in range(9):                                                         # ribs
        s = .270 + i * .026
        t = .105 * math.sin(math.pi * (i + 2.2) / 12)
        b = float(np.interp(s, u, back_))
        segs += [(s, b - .006, .0050, s + .016, b - t * .55, .0045), (s + .016, b - t * .55, .0045, s + .004, b - t, .0030)]
    hip, sh = (.535, .128), (.285, .100)
    segs += [(hip[0] - .035, hip[1] + .012, .014, hip[0] + .035, hip[1] + .010, .012), (hip[0], hip[1], .012, .490, .070, .010), (.490, .070, .010, .545, .036, .0075), (.545, .036, .0075, .505, .012, .0065), (.505, .012, .0065, .465, .010, .0045),
             (hip[0], hip[1], .012, .585, .075, .010), (.585, .075, .010, .625, .040, .0075), (.625, .040, .0075, .600, .014, .0065), (.600, .014, .0065, .562, .010, .0045),
             (sh[0], sh[1], .009, .262, .062, .0070), (.262, .062, .0070, .222, .040, .0055), (.222, .040, .0055, .196, .034, .0040), (.300, .098, .008, .305, .055, .0065), (.305, .055, .0065, .270, .030, .0050)]
    d = bones_in(X, Y, segs)
    skull = np.maximum(1 - np.hypot((X - .098) / .040, (Y - .158) / .030), np.where((X > .012) & (X < .10), .9 - np.abs(Y - .150 - (X - .055) * .05) / (.008 + .20 * (X - .005)), -1)) * .024
    jaw_ = np.where((X > .022) & (X < .105), .0062 - np.abs(Y - .112 - (X - .02) * .22), -.02)
    holes = np.maximum(.0105 - np.hypot(X - .092, Y - .163), .0068 - np.hypot((X - .062) * .8, Y - .155))
    return np.maximum(np.maximum(d, np.where(holes > 0, -.004, skull)), jaw_) * L


def eyespot(t, x, y, at, R, seed=0):
    """The great false eye: dark rim, cream, brick, dark middle with a crescent of light. x, y, at in metres."""
    d = np.hypot(x - at[0], y - at[1]) / R + t.noise(.2, seed, 1, 'w') * .02
    s = .03
    t.light(.35, t.soft((1.25 - d) * R, .02), '#ffe08a')
    for r, c in ((1.0, UMBER), (.82, CREAM), (.68, OCHRE), (.56, BRICK), (.34, UMBER)):
        t.paint(c, t.soft((r - d) * R, .005))
    c = np.hypot(x - at[0] + .05 * R, y - at[1] - .10 * R) / R
    t.paint(CREAM, t.soft((.25 - d) * R, .004) * t.soft((c - .22) * R, .004))
    t.raise_(.006, t.soft((1.0 - d) * R, .02))


def blade(outline, thick, middle=.4, nr=7, nt=36, mat='bone'):
    """A thin plate with a soft rim, standing in the plane of y and z. outline: [(y, z), ...] in metres, seen from its middle (0, middle).
    Painted in t.x (y), t.y (z above the root)."""
    o = spline(np.vstack([outline, outline[:1]]), 8)[:-1] - V(0, middle)
    a = np.degrees(np.arctan2(o[:, 1], o[:, 0])) % 360
    i = np.argsort(a)
    a, d = a[i], np.hypot(o[i, 0], o[i, 1])
    R = lambda q: float(np.interp(q % 360, np.r_[a[-1] - 360, a, a[0] + 360], np.r_[d[-1], d, d[0]]))
    g = shield((0, 0, 0), (0, -1, 0), R, lambda r, q: 0, thick, nr, nt, mat=mat)
    g.p0 = np.column_stack([g.p0[:, 0], g.p0[:, 1] + middle, g.p0[:, 2]])
    g.v = np.column_stack([-g.v[:, 1], g.v[:, 0], g.v[:, 2] + middle])
    return outward(g)


def vane(length, width, bend=.12, rows=9, thick=.010):
    """One broad feather along +z, its face to -y, bent back at the tip: t.x across -1..1, t.z along in metres, t.y 0..1 along."""
    u = np.r_[np.linspace(0, .72, rows - 4), .72 + .28 * np.sin(np.linspace(0, np.pi / 2, 5))[1:]]
    w = np.where(u < .72, .30 + .70 * np.sin(np.pi / 2 * np.clip(u / .72, 0, 1)) ** .8, np.sqrt(np.clip(1 - ((u - .72) / .285) ** 2, 0, 1))) * width / 2
    a = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    P = np.array([np.column_stack([np.cos(a) * k, np.sin(a) * thick / 2 * min(1, .3 + 2 * k / width) + bend * length * q * q + .25 * k * np.cos(a) ** 2, np.full(10, q * length)]) for q, k in zip(u, w)])
    n = len(u)
    v = np.vstack([P.reshape(-1, 3), P[0].mean(0)[None], P[-1].mean(0)[None]])
    f = grid(P, True) + [((j + 1) % 10, j, n * 10) for j in range(10)] + [((n - 1) * 10 + j, (n - 1) * 10 + (j + 1) % 10, n * 10 + 1) for j in range(10)]
    g = outward(Geo(v, f, sharp=180))
    q = np.array([np.column_stack([np.cos(a), np.full(10, k), np.full(10, k * length)]) for k in u]).reshape(-1, 3)
    g.p0 = np.vstack([q, [[0, 0, 0]], [[0, 1, length]]])
    return g


def barred(dark=UMBER, pale=TAWNY, tip=CREAM, every=.075, drop=True):
    """The paint of a wing or tail feather: bars that bow towards the tip, a shaft, a pale end."""
    def fn(t):
        t.paint(t.ramp(t.y, [(0, BARK), (.35, CHESTNUT), (.8, pale)]))
        s = t.z - np.abs(t.x) * .020
        t.paint(dark, t.soft((np.abs((s / every) % 1 - .5) * 2 - .52) * every / 2, .004) * smoothstep(t.y, .12, .25) * .92)
        t.paint(tip, t.edge(t.y - .02 * np.abs(t.x), .925, .008))
        if not drop:
            t.paint(dark, t.band(t.y, .90, .05, .01))
        q = np.hypot(t.x / .62, (t.y - .80) / .085) + (0 if drop else 9)                              # a drop of amber near the tip
        t.paint(dark, t.soft((1.30 - q) * .02, .003)).paint(t.ramp(q, [(0, AMBER[4]), (.5, AMBER[3]), (1, AMBER[2])]), t.soft((1 - q) * .02, .002))
        b = np.sin((t.z * 1.0 + np.abs(t.x) * .05) * 2 * np.pi / .030)
        t.shade(.14, smoothstep(b, .2, 1), '#3a140c').raise_(.0015, b)
        t.paint('#e9cfa0', t.soft(.07 - np.abs(t.x), .03) * .8 * (t.y < .70)).raise_(.004, t.soft(.10 - np.abs(t.x), .08))
    return fn


def cling(parts, points):
    """The weights of the nearest skin: what stands on the hide moves with it."""
    from mathutils.kdtree import KDTree
    names = sorted({n for g in parts for n in g.w[1]})
    v, w = np.vstack([g.v for g in parts]), np.vstack([np.stack([g.w[2][:, g.w[1].index(n)] if n in g.w[1] else np.zeros(len(g.v)) for n in names], 1) for g in parts])
    kd = KDTree(len(v))
    for i, p in enumerate(v):
        kd.insert(p, i)
    kd.balance()
    W = np.array([np.mean([w[k] for _, k, _ in kd.find_n(p, 8)], 0) for p in points])
    W[W < np.sort(W, 1)[:, [-min(4, W.shape[1])]]] = 0
    return ('fixed', names, W / W.sum(1, keepdims=True))


def sheet(body, foot, top, thick=.05, rows=9, rib=.0, every=.15, mat='skin'):
    """A sail or fin that stands on a line of the back. foot, top: the same number of points. It bends with the body under its foot.
    Painted in t.x (metres along the foot), t.y (0 at the foot, 1 at the free edge), t.z the side."""
    a, b = spline(foot, 6), spline(top, 6)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]
    u = np.linspace(0, 1, rows) ** .9
    v, q, w = [], [], []
    ends = np.sqrt(np.clip(np.minimum(np.arange(len(a)), np.arange(len(a))[::-1]) / 3, 0, 1))
    for s in (1, -1):
        for k in (u if s > 0 else u[::-1]):
            p = a + (b - a) * k
            h = thick / 2 * (1 - .75 * k ** 3) * (0 if k == 1 else 1) * ends * (1 + rib * np.cos(L / every * 2 * np.pi))
            v.append(p + V(1, 0, 0) * (s * (h + .003))[:, None])
            q.append(np.column_stack([L, np.full(len(a), k), np.full(len(a), float(s))]))
            w.append(a)
    P = np.array(v)
    g = outward(Geo(P.reshape(-1, 3), grid(P), sharp=180, mat=mat))
    g.p0 = np.vstack(q)
    k, names, W = body.weights(np.vstack(w) - V(0, 0, .05), .05)
    g.w = (k, names, W)
    g.dense = 1.3
    return g.paint('#ffffff').surface('smooth')


def hinge_paint(t, x, h, at, eye, nostril, size):
    """What every head ends with: black nostrils and a dark rim round the eye."""
    t.shade(.92, 1 - smoothstep(np.linalg.norm((x - V(*nostril).astype(np.float32)) / np.asarray(size, np.float32), axis=1), .8, 1.25), '#120604')
    e = np.linalg.norm(x - eye.at.astype(np.float32), axis=1) / eye.R
    t.paint(UMBER, (1 - smoothstep(e, 1.0, 1.25)) * at)


# ================================================================ kit 4b: the clips' keys and quiet effects
class Keys(dict):
    def __init__(s, m, middle):
        s.m, s.c = m, V(*middle)

    def at(s, f, **k):
        for n, x in k.items():
            s.setdefault(int(f), {})[n.replace('__', '.')] = x
        return s

    def put(s, f, pose):
        s.setdefault(int(f), {}).update(pose)
        return s

    def body(s, f, x=0, y=0, z=0, pitch=0, roll=0, yaw=0, **k):
        """Move the whole trunk: it turns about its own middle."""
        h = s.m.bones['hips'][0]
        return s.at(f, hips=dict(loc=tuple(rotm(pitch, roll, yaw) @ (h - s.c) + s.c + V(x, y, z) - h), rot=(pitch, roll, yaw)), **k)

    def plant(s, f, leg, y=0, z=0, x=0, pitch=0, toe=0, yaw=0):
        """Where a foot is: x outwards. leg: 'L', 'R' (hind) or 'FL', 'FR' (fore)."""
        sg = 1 if leg[-1] == 'L' else -1
        return s.put(f, {'foot' + leg: dict(loc=(x * sg, y, z), rot=(pitch, 0, yaw * sg)), 'foot' + leg + '.toe': (toe, 0, 0)})

    def step(s, f0, f1, leg, y0, y1, lift=.2, pitch=24, x0=0, x1=0):
        """One heavy step: the heel comes up first, the toes hang, and the sole lands flat."""
        n = f1 - f0
        s.plant(f0, leg, y0, 0, x0); s.plant(f0 + n * .25, leg, y0 + (y1 - y0) * .10, lift * .35, x0, pitch, -pitch * .5)
        s.plant(f0 + n * .6, leg, y0 + (y1 - y0) * .62, lift, (x0 + x1) / 2, pitch * .5, pitch * .7); s.plant(f0 + n * .85, leg, y1 - (y1 - y0) * .06, lift * .35, x1, -pitch * .35, pitch * .15)
        s.plant(f1, leg, y1, 0, x1)
        return s

    def turned(s, f, leg, yaw=0, x=0, y=0, lift=0, pitch=0, toe=0, wide=0):
        """A foot under a body that has turned by yaw about its middle and moved by x, y."""
        bone = {'L': 'toe.L', 'R': 'toe.R', 'FL': 'fing.L', 'FR': 'fing.R'}[leg]
        p = s.m.bones[bone][0] + V((1 if leg[-1] == 'L' else -1) * wide, 0, 0)
        o = rotm(0, 0, yaw) @ (p - s.c) + s.c + V(x, y, 0) - s.m.bones[bone][0]
        return s.put(f, {'foot' + leg: dict(loc=(o[0], o[1], lift), rot=(pitch, 0, yaw)), 'foot' + leg + '.toe': (toe, 0, 0)})

    def wheel(s, f0, f1, leg, a, b, lift=.15, pitch=12):
        """A step from one stand to another; a, b: (yaw, x, y[, wide])."""
        s.turned(f0, leg, *a[:3], wide=(a + (0,))[3]); s.turned(f1, leg, *b[:3], wide=(b + (0,))[3])
        m = [(p + q) / 2 for p, q in zip((a + (0,))[:4], (b + (0,))[:4])]
        return s.turned((f0 + f1) / 2, leg, m[0], m[1], m[2], lift, pitch, pitch, m[3])

    def chain(s, f, bones, xs, zs=None):
        for i, b in enumerate(bones):
            s.put(f, {b: (xs[i] if np.ndim(xs) else xs, 0, (zs[i] if np.ndim(zs) else zs) if zs is not None else 0)})
        return s


def dust(m, name, R=.5, n=6, col='#c9a274', at=(0, 0, 0), high=.22, al=.5, w=.30, turn=1.0):
    """Soft curls of dust that roll outwards over the ground."""
    if name not in m.bones:
        m.bone(name, at, V(*at) + V(0, 0, .3), 'root')
    for j in range(n):
        u = np.linspace(0, 1, 9)
        a = 2 * math.pi * j / n + .3 + u * turn
        q = R * (.45 + .75 * u)
        P = np.stack([q * np.cos(a), q * np.sin(a), .05 + R * high * u ** 1.6], 1) + V(*at)
        m.add(ribbon(P, R * w, (0, 0, 1), col, '#ecd6ac', al, (.35, 1), 3), name)


def torn(m, name, R=.7, n=5, col='#c9a274', at=(0, 0, 0), high=.55, al=.62, ahead=0., seed=0):
    """Dust that a heavy foot or a blow throws up: a few long torn ribbons of unequal length that shoot outwards and curl over. ahead: how much more of it flies forward (-y)."""
    if name not in m.bones:
        m.bone(name, at, V(*at) + V(0, 0, .3), 'root')
    rs = np.random.RandomState(seed + n)
    for j in range(n):
        a = 2 * math.pi * (j + rs.uniform(-.25, .25)) / n; d = unit(V(math.cos(a), math.sin(a) - ahead, 0)); L = R * rs.uniform(.7, 1.35); h = R * high * rs.uniform(.5, 1.3); s = V(-d[1], d[0], 0) * rs.uniform(-.25, .25)
        u = np.linspace(0, 1, 4)[:, None]
        P = V(*at) + d * (.18 * R + L * u) + s * L * u ** 2 + V(0, 0, 1) * (.04 + h * np.sin(np.pi * np.minimum(u * .72, 1)) ** 1.2)
        k = np.linspace(0, 1, 7); w = R * .15 * np.sin(np.pi * np.clip(k, .03, .97)) ** .6 * (1 + .45 * np.sin(k * 17 + j))
        m.add(ribbon(P, w, unit(d * .5 + V(0, 0, 1)), col, '#ecd6ac', al, (1, .15), 2), name)


def sweep(m, name, at, r0, r1, a0, a1, col=SAND, al=.75, rot=(0, 0, 0), parent='root'):
    """A soft crescent of air behind a bite or a tail blow."""
    if name not in m.bones:
        m.bone(name, at, V(*at) + V(0, 0, .3), parent)
    g = arc(r0, r1, a0, a1, 30)
    g.col[:, :3] = rgb(col)
    g.col[:, 3] *= al
    m.add(g.rot(*rot).move(*at), name)


def settle(m, chain, W0, L, n=16):
    """An entrance ends in the first pose of idle: what trails on springs is led there over the last n frames."""
    def fn(f, W):
        out, a = {}, float(smoothstep(f, L - n, L))
        if a > 0:
            for b in chain:
                p = m.bones[b][2]
                q0, q1 = (Matrix((w[p][0].T @ w[b][0]).tolist()).to_quaternion() for w in (W, W0))
                out[b] = (np.array(q0.slerp(q1, a).to_matrix()), np.zeros(3), 1.0)
        return out
    return fn


# ================================================================ kit 4c: standing and going
# The tail of a dinosaur is the counterweight of its head. It is carried, long and nearly straight; it never wags for itself. It answers the hip and the head, late, from the root to the tip.

def stand(mo, m, tail, L, eye=None, blinks=(.2, .7), sway=.02, tip=.9, heave=.010, breath=1.5, answer=1.0, look=20, swing=3.0, late=.018, when=(.20, .27, .46, .56), arms=False, jaw=1.5, ribs=.028, wave=4.0, foot=.08, fore=.0):
    """The clip idle. He breathes: ribs and belly widen, the shoulders rise. The weight goes over to the left hip, the free right foot is lifted and set anew; it goes over to the right, and back. Twice he looks round, and the tail swings the other way; once a round a wave runs through it from the root to the tip.
    sway: metres the hips go aside, tip: degrees the free side of them sinks, answer and swing: degrees for each joint of the tail (to the hip, to the look), wave: degrees of the wave, late: how much later each joint is (share of the clip), ribs: how much the chest widens, foot: metres the free foot is set forward, fore: how high a fore foot is lifted (four-legged)."""
    s_ = lambda x, a, b: float(smoothstep(x, a, b))

    def weight(x):
        return s_(x, .03, .13) - 1.9 * s_(x, .41, .54) + 1.6 * s_(x, .71, .80) - .7 * s_(x, .90, .99)

    def gaze(x):
        return s_(x, when[0], when[1]) - s_(x, when[2], when[3]) - .6 * (s_(x, .60, .66) - s_(x, .78, .86))

    def run(x):                                                               # the wave: one bend to one side, one to the other
        q = (x - .60) / .22
        return math.sin(2 * math.pi * q) * math.sin(math.pi * q) if 0 < q < 1 else 0.

    def live(f):
        x, w = f / L, 4 * math.pi * f / L                                     # two breaths
        a, g, n = weight(x), gaze(x), len(tail)
        b = math.sin(w - .4)
        wide = 1 + ribs * (.5 + .5 * math.sin(w - math.pi / 2))               # from empty to full
        d = {'hips': dict(loc=(sway * a, 0, heave * math.sin(w - .2) - .3 * sway * abs(a)), rot=(.25 * breath * math.sin(w), -tip * a, .8 * tip * a)), 'chest': dict(rot=(-breath * .6 * b, tip * .8 * a, .12 * look * g - .8 * tip * a), scale=wide), 'neck': dict(rot=(breath * math.sin(w - .9), 0, .33 * look * g), scale=1 / wide),
             'head': (-breath * math.sin(w - 1.2) - 2 * abs(g), .12 * look * g, .55 * look * g), 'jaw': (jaw * math.sin(w - .3), 0, 0)}
        for i, q in enumerate(tail):
            d[q] = (.45 * breath * math.sin(w - .6 - .3 * i), 0, answer * weight(x - late * (i + 1)) + swing * gaze(x - late * (i + 1) - .01) + wave * (.6 + .15 * i) * run(x - .030 * i))
        if arms:
            d.update({**both('arm1', 4 * math.sin(w - .8)), **both('arm2', -4 * math.sin(w - 1.1))})
        for q in ('arm1.L', 'arm1.R'):
            if q in m.bones:
                r = d.get(q, (0, 0, 0))
                d[q] = dict(rot=r['rot'] if isinstance(r, dict) else r, scale=1 / wide)
        return d
    K = Keys(m, (0, 0, 0))
    a = lambda q: round(q * L)
    K.plant(a(.16), 'R'); K.step(a(.16), a(.16) + max(8, a(.07)), 'R', 0, -foot, .55 * foot + .03, 12, 0, .25 * foot); K.plant(a(.82), 'R', -foot, 0, .25 * foot); K.step(a(.82), a(.82) + max(8, a(.07)), 'R', -foot, 0, .55 * foot + .03, 10, .25 * foot, 0)
    if fore:                                                                  # a fore foot is lifted while the weight lies on the other side, and put back
        f = a(.57)
        K.plant(f, 'FL'); K.plant(f + 5, 'FL', .02, fore, 0, 16, 18); K.plant(f + 10, 'FL', -.03, fore * .7, 0, 4, 6); K.plant(f + 15, 'FL'); K.plant(L, 'FL')
    if eye:
        for q in blinks:
            f = round(q * L)
            for a, c in ((-3, 0), (0, 1), (1, 1), (5, 0)):
                K.put(f + a, eye.shut(c))
    return mo.clip('idle', L, K, live=live, loop=True, loose=lambda f: 0)


BIPED, FOUR = dict(L=0., R=.5), dict(L=0., FL=.25, R=.5, FR=.75)               # four beats: hind left, fore left, hind right, fore right


def tread(p, stride, duty, lift, heel):
    """One foot at the share p of its round -> (y, z, heel, toes), seen from the body: first it carries and goes back, then it swings forward."""
    p %= 1
    half = stride * duty / 2
    if p < duty:
        return stride * p - half, 0., heel * float(smoothstep(p / duty, .62, 1.05)), 0.
    q, v = (p - duty) / (1 - duty), stride * (1 - duty)
    turn = float(pchip(np.array([0, .3, .7, .9, 1.]), np.array([heel * .97, heel * 1.25, heel * .1, -heel * .28, 0.]), np.array(q)))
    hang = float(pchip(np.array([0, .3, .6, .88, 1.]), np.array([0., heel * .9, heel * .5, -heel * .25, 0.]), np.array(q)))
    y = half * (2 * q ** 3 - 3 * q ** 2 + 1) + v * (q ** 3 - 2 * q ** 2 + q) - half * (3 * q ** 2 - 2 * q ** 3) + v * (q ** 3 - q ** 2)
    return y, lift * float(np.sin(np.pi * q ** .85) ** 1.4), turn, hang


def rushed(H, D, beat, run, early=0., even=False):
    """metres the game has carried him at a frame of his attack: he stands while he gathers himself, then runs, ever faster, and arrives with the blow (fight() in game/world.js). D: the whole way in metres of the model, beat: seconds from the tap to the blow, run: how many of them he runs, early: how many he stands there before it falls; even: the clip is shown at an even pace (paces in game/acts.js)."""
    x = np.linspace(0, 1, 400)
    f = x * H if even else np.array([seen(q, H, beat) for q in x])

    def way(k):
        q = float(np.clip((np.interp(k, f, x) * beat - (beat - run - early)) / (run * .92), 0, 1))
        return D * max(0., 1.13 * q ** 2.1 - .13 * q)
    return way


def legs_go(K, f0, f1, way, poses, tail, stride, legs, duty=.45, lift=.2, heel=40, centre=(0., 0.), narrow=0., end=0., bob=.02, yaw=5., answer=2.5, late=.07, begin=3, carried=False):
    """He runs or walks from frame f0 to f1. way(f): metres he has gone; the feet follow it, so they stand still on the ground. poses: (frame, y, z, pitch) of the body.
    end: where in the round the hind left foot is at f1. begin: over so many frames the first step grows out of the stand. carried: his own clip carries him (y is his place), not the game."""
    F, P = [q[0] for q in poses], np.array([q[1:] for q in poses], float)
    last = {}
    for f in range(f0, f1 + 1):
        y, z, pitch = pchip(F, P, np.array(float(f)))
        t = end + (way(f) - way(f1)) / stride
        g = float(smoothstep(f, f0, f0 + begin)) if begin else 1.
        c_ = lambda x: math.cos(2 * math.pi * x)
        h = -yaw * g * c_(t)
        K.body(f, 0, y, z + bob * g * -c_(2 * (t - duty / 2)), pitch, 0, h)
        K.put(f, {'chest': (0, 0, -h)})
        for i, b in enumerate(tail):
            o = K.setdefault(f, {}).get(b, (0, 0, 0))
            K.put(f, {b: (o[0], 0, (-h * .6 if i == 0 else 0) + g * answer * c_(t - late * (i + 1)))})
        for l, p in legs.items():
            a, up, r, toe = tread(t - p, stride, duty, lift, heel)
            last[l] = (y if carried else 0) + g * (a + centre[1 if l[0] == 'F' else 0])
            K.plant(f, l, last[l], up * g, -narrow * g, r * g, toe * g)
    return last


def curve_go(K, f0, f1, way, D, end, tail, stride, legs, duty=.45, lift=.2, heel=36, phase=0., height=-.05, bob=.02, answer=2., late=.08, lean=4., flows=False):
    """He runs from frame f0 to f1, and the last steps curve, so that he comes to stand broadside. way(f): metres the game has carried him straight ahead, D of them in all. end: (x, y, yaw) where he stands then, seen from the place the game gives him.
    Every foot stands on one spot of the ground while it carries, turned as the body is just then, and swings over to the next. phase: where in its round the hind left foot is at f1. flows: the turn does not end with the run, it goes over into the next one.
    -> {leg: (yaw, x, y)}: where the feet are at f1, for K.wheel."""
    q = np.linspace(0, 1, 300)
    a = np.where(q < .3, q * q / .6, q - .15); a = a if flows else np.where(q > .8, a[np.searchsorted(q, .8)] + (q - .8) - (q - .8) ** 2 / .4, a); a = a / a[-1] * end[2]      # the way he turns: softly into the curve, evenly round, softly out
    sx, sy = np.concatenate([[0], np.cumsum(np.sin(np.radians(a)))[:-1]]) / 300, np.concatenate([[0], np.cumsum(np.cos(np.radians(a)))[:-1]]) / 300
    Lc = end[0] / sx[-1]; Ls = max(D - end[1] - Lc * sy[-1], .05)             # so long is the curve, so long the straight way before it
    S = np.concatenate([[0], Ls + q * Lc]); Y = np.concatenate([[0], a]); C = np.column_stack([np.concatenate([[0], sx * Lc]), np.concatenate([[0], -Ls - sy * Lc]), 0 * S])
    L = S[-1]
    # as fast as the game carries him, only that he brakes in the curve
    gone = np.array([way(f) for f in range(f0, f1 + 1)]) / D
    q = np.linspace(0, 1, f1 - f0 + 1); go_ = np.maximum.accumulate(L * (.15 * gone + .85 * ((.8 if flows else .5) * q + (.2 if flows else .5) * smoothstep(q, 0, 1))))
    print('curve: turns at most', round(float(np.abs(np.diff(np.interp(go_, S, Y))).max()), 1), 'degrees a frame, goes', np.round(np.diff(go_)[::3], 2))
    at = lambda s: tuple(float(np.interp(np.clip(s, 0, L), S, x)) for x in (Y, C[:, 0], C[:, 1]))
    c_ = lambda x: math.cos(2 * math.pi * x)
    last = {}
    for i, f in enumerate(range(f0, f1 + 1)):
        s = go_[i]; yaw, x, y = at(s); t = phase + (s - L) / stride
        g = float(smoothstep(f, f0, f0 + 3)) * (1 - .6 * float(smoothstep(f, f1 - 4, f1)))
        turn = (at(s + .15)[0] - at(s - .15)[0]) / .3                          # degrees a metre: he leans into the curve, the tail stays outside
        K.body(f, x, y + way(f), height - bob * g * c_(2 * (t - duty / 2)), 0, -lean * min(1, turn / 40), yaw)
        for j, b in enumerate(tail):
            o = K.setdefault(f, {}).get(b, (0, 0, 0))
            K.put(f, {b: (o[0], 0, g * answer * c_(t - late * (j + 1)) - 3.2 * min(1., turn / 40))})
        for l, p in legs.items():
            ph = t - p; n = math.floor(ph); r = ph - n
            stand_ = lambda k: at(L + (k + duty / 2 + p - phase) * stride)
            z, h, toe = tread(ph, stride, duty, lift, heel)[1:]
            A, B = stand_(n), stand_(n + 1); w = 0. if r < duty else float(smoothstep((r - duty) / (1 - duty), 0, 1))
            pose = [a + (b - a) * w for a, b in zip(A, B)]
            K.turned(f, l, pose[0], pose[1], pose[2] + way(f), z * g, h * g, toe * g)
            last[l] = (pose[0], pose[1], pose[2] + D)
    return last


def fall(mo, m, middle, tail, eye, L, depth, legs, roll=6, spread=.12, tail_x=(-8, -7, -4, 0, 3, 4), head=(12, -4), side=1, dust_=None, fore=.0, more=None):
    """The clip defeat: a last step, the hind legs give way, then the rest of him; the head goes down, he breathes out, and the tail lies down last. depth: how far the trunk sinks (metres), fore: how much earlier the shoulders are down."""
    K = Keys(m, middle)
    a = lambda q: round(q * L)
    K.body(a(.12), 0, .06, .02, -4); K.body(a(.34), 0, .04, -.42 * depth, -5 + fore, side * .3 * roll); K.body(a(.58), 0, .02, -depth, 1, side * .9 * roll); K.body(a(.68), 0, .02, -.965 * depth, 1, side * .8 * roll); K.body(L, 0, .02, -depth, 1, side * roll)
    if more:
        K.put(a(.45), {b: (0, 0, 0) for b in more}); K.put(a(.72), more); K.put(L, more)
    for i, l in enumerate(legs):
        s = a(.10 + .05 * i); y = (-.6 if i % 2 else .8) * spread
        K.plant(s, l); K.plant(s + a(.07), l, y * .6, .4 * spread, .5 * spread, 10, 10); K.plant(s + a(.14), l, y, 0, spread); K.plant(L, l, y, 0, spread)
    n, h = head
    K.at(a(.14), neck=(-8, 0, 0), head=(-6, 0, 0), jaw=(12, 0, 0)); K.at(a(.40), neck=(-2, 0, side * 3), head=(0, 0, side * 3), jaw=(7, 0, 0)); K.at(a(.70), neck=(n * 1.08, 0, side * 7), head=(h, side * 5, side * 6), jaw=(0, 0, 0)); K.at(L, neck=(n, 0, side * 7), head=(h, side * 6, side * 6), jaw=(0, 0, 0))
    lift_tail(K, tail, {0: 0, a(.36): (6, 5, 3, 1, 0, 0), a(.62): (3, 3, 2, 1, 0, 0), a(.84): tail_x, a(.90): tuple(.9 * x for x in tail_x), L: tail_x})
    bend_tail(K, tail, {0: 0, a(.5): 0, a(.88): side * 3, L: side * 3.4})
    for f, c in ((a(.2), 0), (a(.5), .5), (a(.8), 1), (L, 1)):
        K.put(f, eye.shut(c))
    W = mo.clip('defeat', L, K)
    deep = {}
    for g, q in zip([p for p in m.parts if not p.fx], mo.bake(W[L])):
        i = int(q.v[:, 2].argmin()); w = m._weights(g); n = max(w, key=lambda b: w[b][i]); deep[n] = min(deep.get(n, 9), round(float(q.v[i, 2]), 2))
    print('defeat: lowest points', sorted(deep.items(), key=lambda x: x[1])[:4])
    return mo.clip('defeat', L, K, fx=[dict(bone=dust_[0], start=a(.54), peak=a(.66), hold=a(.70), end=a(.94), scale=dust_[1])])


def lift_tail(K, tail, keys):
    """The tail up and down: {frame: degrees for each joint}, laid under what legs_go says about its way from side to side. Call it first."""
    F = sorted(keys)
    A = np.array([keys[f][:len(tail)] if np.ndim(keys[f]) else (keys[f],) * len(tail) for f in F], float)
    for f in range(F[0], F[-1] + 1):
        for b, a in zip(tail, pchip(F, A, np.array(float(f)))):
            K.put(f, {b: (float(a), 0, 0)})


def bend_tail(K, tail, keys):
    """The tail from side to side: {frame: degrees for each joint}, on every frame between the first and the last; its height stays."""
    F = sorted(keys)
    A = np.array([keys[f][:len(tail)] if np.ndim(keys[f]) else (keys[f],) * len(tail) for f in F], float)
    for f in range(F[0], F[-1] + 1):
        for b, a in zip(tail, pchip(F, A, np.array(float(f)))):
            o = K.setdefault(f, {}).get(b, (0, 0, 0))
            K.put(f, {b: (o[0], 0, float(a))})


def go(mo, m, middle, tail, L, stride, legs, duty=.6, lift=.2, heel=34, narrow=.0, base=0., bob=.03, run=False, sway=.02, tip=2., yaw=5., lean=5., tail_x=0., answer=5., late=.07, nod=2., arms=0., centre=(0., 0.), jaw=0., name='walk', back=False, look=(0., 0.), surge=0., puff=0.):
    """The clip walk: one round of the steps on the spot. A foot on the ground goes back exactly as fast as the body would go on, so nothing slides when the game moves him by stride metres a round.
    duty: share of the round a foot carries. narrow: how far the feet come in under the body. centre: where the middle of a step lies, (hind, fore), metres back. yaw: how far the hip turns with the step; answer: how far each joint of the tail turns against it, late: how much later than the joint before it (share of a round).
    back: he goes backwards (clip back): the same round the other way, the toes come down first, the heel after them. look: degrees that neck and head are lower than at rest. surge: metres the trunk runs ahead of the even way and falls behind it, twice a round: he pushes off, and waits over the standing foot. puff: how large the dust under each foot is."""
    K = Keys(m, middle)
    if back:
        name, late = 'back', -late
    c_ = lambda x: math.cos(2 * math.pi * x)
    fore = 'FL' in legs

    for f in range(L + 1):
        t = (-f if back else f) / L
        mid = duty / 2                                                        # the left foot carries most at this phase
        a = c_(t - mid)                                                        # +1: all weight on the left hind foot
        z = bob * (-c_(2 * (t - mid)) if run else c_(2 * (t - mid))) + base
        h = -yaw * c_(t)                                                       # the hip goes on with its leg
        K.body(f, sway * a, surge * math.sin(4 * math.pi * f / L), z, lean + nod * .5 * c_(2 * (t - mid) - .15), -tip * a, h)
        if fore:
            b = c_(t - mid - .25)                                              # the shoulders go with the fore legs, a beat after the hips
            K.at(f, chest=(0, tip * a - tip * .7 * b, -h - yaw * .5 * c_(t - .25)))
            K.at(f, neck=(look[0] - lean * .5 + nod * c_(2 * (t - mid) - .3), 0, yaw * .3 * c_(t - .25)), head=(look[1] - lean * .5 - nod * .6 * c_(2 * (t - mid) - .4), 0, yaw * .2 * c_(t - .25)), jaw=(jaw, 0, 0))
        else:
            K.at(f, chest=(0, tip * a * .7, -h * .8), neck=(look[0] - lean * .5 + nod * c_(2 * (t - mid) - .25), 0, -h * .2), head=(look[1] - lean * .5 - nod * c_(2 * (t - mid) - .25), tip * a * .3, 0), jaw=(jaw, 0, 0))
        for i, q in enumerate(tail):
            K.put(f, {q: (tail_x * (1 if i < 2 else .4) + nod * .4 * c_(2 * (t - mid - late * (i + 1))), 0, (-h if i == 0 else 0) * .6 + answer * c_(t - late * (i + 1)))})
        if arms:
            K.put(f, {**both('arm1', arms * .4 * c_(2 * t) + arms), **both('arm2', -arms * .8)})
        for l, p in legs.items():
            y, z, r, toe = tread(t - p, stride, duty, lift, heel)
            K.plant(f, l, y + centre[1 if l[0] == 'F' else 0], z, -narrow, r, toe)
    fx = []
    for i, (l, p) in enumerate(legs.items() if puff else ()):                    # where a foot comes down; the ground, and the dust on it, stays behind while he goes on
        b, f = {'L': 'toe.L', 'R': 'toe.R', 'FL': 'fing.L', 'FR': 'fing.R'}[l], L * ((-p - duty) % 1)
        for g in (f - L, f):
            h = m.bones[b][0]
            fx.append(dict(bone=f'fx_dust{i}', start=g - 1, peak=g + 4, hold=g + 5, end=g + 12, scale=puff, loc=lambda q, g=g, h=h, l=l: (h[0], h[1] + stride * duty / 2 - (q - g) * stride / L + centre[1 if l[0] == 'F' else 0], 0)))
    W = mo.clip(name, L, K, loop=True, loose=lambda f: 0, fx=fx, stride=stride * 30)
    worst, far = 0, 0
    for l, p in legs.items():
        b = {'L': 'toe.L', 'R': 'toe.R', 'FL': 'fing.L', 'FR': 'fing.R'}[l]
        for f in range(L + 1):
            y = W[f][b][1][1] - m.bones[b][0][1]
            u = (((-f if back else f) / L - p) % 1)
            if u < duty:
                e = abs(y - (centre[1 if l[0] == 'F' else 0] + stride * u - stride * duty / 2))
                worst, far = max(worst, e), max(far, abs(W[f][b][1][2] - m.bones[b][0][2]))
    print(f'{name}: {stride} m in {L / 30:.2f} s = {stride * 30 / L:.1f} m/s; a carrying foot is at most {worst * 100:.1f} cm from its place along the way, {far * 100:.1f} cm off the ground')
    return W


def finish(m, **card):
    m.finish(ao=.38, ao_dist=.4, ao_tint='#5a2a22', card=card)
