"""Pipraptor, Egg Runner: a lean chestnut raptor painted in turquoise and coral who still wears half of his spotted egg.

Kit first (soft bodies, paint, motion, shapes), then skeleton, body, paint, head, egg, feathers and gear, effects, clips.
The body is one continuous skin with an exact smooth surface; every pattern is painted into the texture by a function.
"""
import hashlib
import math
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree
import forge
from forge import *

DRAFT = '--draft' in sys.argv
V = lambda *a: np.array(a, float)
rad = math.radians
KIT, _POOL = 3, ThreadPoolExecutor(4)  # KIT: raise it when the way skins are laid changes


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


# ================================================================ kit 2: paint
# A part may carry paint(p, q): colours for points p (metres, rest pose) with own coordinates q. The final texture calls it
# for every texel, so borders between colours are crisp whatever the mesh; the draft calls it for the vertices.

def edge(d, w=.0035):
    """1 where d > 0, with a border as thin as the texture allows."""
    return smoothstep(d, -w, w)


def lay(col, c, t):
    t = np.clip(t, 0, 1)[:, None]
    return col * (1 - t) + (rgb(c) if isinstance(c, (str, tuple)) else c) * t


def ramp(t, *stops):
    """Colours along t; stops: (place, colour)."""
    x, c = [q[0] for q in stops], np.array([rgb(q[1]) for q in stops])
    return pchip(x, c, np.clip(t, x[0], x[-1]))


def painted(g, fn, mat=None):
    g.brush = fn
    if mat:
        g.use(mat)
    return g.surface('smooth')


class Figure(Monster):
    """Monster with soft bodies ('fixed' weights), stiff parts that ride on soft skin ('at'), and painted textures."""

    def add(s, geo, *a, **k):
        n = len(s.parts)
        g = super().add(geo, *a, **k)
        for h in s.parts[n:]:
            h.chart = getattr(geo, 'chart', None)
        br = getattr(geo, 'brush', None)
        if br:
            g.brush = br
            for h in s.parts[n + 1:]:
                h.brush = lambda p, q, br=br: br(p * (-1, 1, 1), q)
        return g

    def _weights(s, g):
        if g.w[0] == 'fixed':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)

    def _make_object(s, name, parts):
        if name.endswith('_body'):
            s.painted = {}
            for i, g in enumerate(parts):
                br = getattr(g, 'brush', None)
                if br:
                    q = g._p0().copy()
                    s.painted[i + 1] = (br, V(0, (i * 0.6180339) % 1 * 7, 0))
                    g.col[:, :3] = br(g.v, q) if DRAFT else 1.0
                g.col[:, 3] = (i + 1) / 512
        ob = super()._make_object(name, parts)
        if name.endswith('_body'):
            me = ob.data
            a = np.empty(len(me.vertices) * 4, np.float32)
            me.color_attributes['Color'].data.foreach_get('color', a)
            pid = np.round(a[3::4] * 512).astype(int)
            group = np.zeros(len(me.polygons), int)
            fp = np.array([pid[q.vertices[0]] for q in me.polygons])
            for i, g in enumerate(parts):
                if getattr(g, 'chart', None) is not None:
                    group[fp == i + 1] = g.chart
            seen = {}
            for q in me.polygons:
                for k in q.edge_keys:
                    seen.setdefault(k, set()).add(group[q.index])
            for e in me.edges:
                if len(seen.get(e.key, ())) > 1:
                    e.use_seam = True
        return ob

    def _textures(s, body, size, tint, relief):
        super()._textures(body, size, tint, relief)
        me, sc = body.data, bpy.context.scene
        body.modifiers['rig'].show_render = body.modifiers['rig'].show_viewport = False
        real, got = list(me.materials), []
        img = bpy.data.images.new('where', size, size, float_buffer=True)
        img.colorspace_settings.name = 'Non-Color'
        for what in ('POS', 'P0', 'ID'):
            mt = bpy.data.materials.new('where')
            mt.use_nodes = True
            nt = mt.node_tree
            nt.nodes.clear()
            N, L = nt.nodes.new, nt.links.new
            out, em, im = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeTexImage')
            im.image = img
            nt.nodes.active = im
            if what == 'ID':
                a = N('ShaderNodeAttribute')
                a.attribute_name = 'Color'
                L(a.outputs['Alpha'], em.inputs['Color'])
            else:
                if what == 'POS':
                    a = N('ShaderNodeNewGeometry').outputs['Position']
                else:
                    a = N('ShaderNodeAttribute')
                    a.attribute_name = 'P0'
                    a = a.outputs['Vector']
                x = N('ShaderNodeVectorMath')
                x.operation = 'MULTIPLY_ADD'
                L(a, x.inputs[0])
                x.inputs[1].default_value, x.inputs[2].default_value = (.02,) * 3, (.5,) * 3
                L(x.outputs[0], em.inputs['Color'])
            L(em.outputs[0], out.inputs['Surface'])
            for i in range(len(real)):
                me.materials[i] = mt
            sc.cycles.samples = 1
            bpy.ops.object.bake(type='EMIT')
            px = np.empty(size * size * 4, np.float32)
            img.pixels.foreach_get(px)
            got.append(px.reshape(-1, 4)[:, :3].copy())
        for i, q in enumerate(real):
            me.materials[i] = q
        # every face must find its own place in the texture
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers[0].data.foreach_get('uv', uv)
        uv, bad = uv.reshape(-1, 2), 0
        for q in me.polygons:
            x, y = np.clip((uv[list(q.loop_indices)].mean(0) * size).astype(int), 0, size - 1)
            bad += np.linalg.norm((got[0][y * size + x] - .5) / .02 - np.array(q.center)) > .03
        print(f'  texture check: {bad} of {len(me.polygons)} faces misplaced')
        if bad > len(me.polygons) * .001:
            print('WARNING texture islands overlap')
        col = bpy.data.images[s.slug + '_color']
        px = np.empty(size * size * 4, np.float32)
        col.pixels.foreach_get(px)
        px = px.reshape(-1, 4)
        pid = np.round(got[2][:, 0] * 512).astype(int)
        pos, p0 = (got[0].astype(float) - .5) / .02, (got[1].astype(float) - .5) / .02
        for i, (br, off) in s.painted.items():
            k = np.nonzero(pid == i)[0]
            for w in np.array_split(k, max(1, len(k) // 200000)):
                if len(w):
                    a = px[w, :3].astype(float)
                    a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) * br(pos[w], p0[w] - off)
                    a = np.clip(a, 0, 1)
                    px[w, :3] = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
        col.pixels.foreach_set(px.ravel())
        col.update()
        col.pack()
        body.modifiers['rig'].show_render = body.modifiers['rig'].show_viewport = True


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
    def __init__(s, m, base, legs=(), chains=(), park=(0, 0, .6)):
        """legs: (control, (hip bone, shin, foot[, toe])); chains: (bones, stiffness at root, at tip, drag)."""
        s.m, s.base, s.legs, s.chains, s.park = m, base, legs, chains, V(*park)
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
            yaw = rotm(0, 0, r[2] * .5)
            pole = yaw @ (par @ unit(bend))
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

    def clip(s, name, length, keys, live=None, fx=(), loop=False, after=None, settle=10, **ev):
        """keys: {frame: {bone or control: rot or dict(rot, loc, scale)}}. live(f) -> extra offsets for that frame.
        fx: list of dicts, see fxkeys. after(f, W) may return more bone poses once the body is solved."""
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
            s.trail(poses, bones, k0, k1, drag, loop, settle)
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

    def trail(s, poses, bones, k0, k1, drag, loop, settle):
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
                        v += (goal - x) * w * w - v * 2 * .55 * w
                        x = x + v
                    e = 1 if loop else 1 - smoothstep(f, n - 1 - settle, n - 1)
                    got[f, i] = unit(unit(x) * e + want[f, i] * (1 - e))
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


def star(R, r, n=4, turn=0, mid='#ffffff', tip='#ffffff', a=(1, .8, .1)):
    """A flat star in the XZ plane with a bright heart."""
    v, al, cc = [(0, 0, 0)], [a[0]], [mid]
    for i in range(2 * n):
        t = rad(turn + 180 * i / n)
        q = R if i % 2 == 0 else r
        v.append((q * math.cos(t), 0, q * math.sin(t)))
        al.append(a[2] if i % 2 == 0 else a[1])
        cc.append(tip if i % 2 == 0 else mid)
    return fxgeo(v, [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)], cc, al)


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


def band(body, limb, t, w, h=.012, seg=48, prof=((-.5, -.3), (-.5, .35), (-.40, .85), (-.2, 1), (0, 1.05), (.2, 1), (.40, .85), (.5, .35), (.5, -.3)), wave=None):
    """A strap round a limb that lies on the skin: t = place along the limb, w wide, h thick. q = (angle, across, 0)."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    P, Q = [], []
    for x, y in prof:
        tt = np.full(seg, t * limb.L + x * w) + (wave(a) if wave else 0)
        c, T = limb.pos(tt), unit(limb._lin(limb.d, tt))
        U = unit(limb.up - T * (T @ limb.up)[:, None])
        d = np.cross(T, U) * np.sin(a)[:, None] + U * np.cos(a)[:, None]
        r = np.zeros(seg)
        for _ in range(40):  # walk out from the centre line to the skin
            f = body.big(c + d * r[:, None])
            r = np.clip(r - f * .8, 0, None)
        P.append(c + d * (r + h * y)[:, None])
        Q.append(np.stack([a, np.full(seg, x), np.full(seg, y)], 1))
    P = np.array(P)
    g = outward(Geo(P.reshape(-1, 3), grid(P, True), sharp=180))
    g.p0 = np.array(Q).reshape(-1, 3)
    g.w = body.weights(g.v)
    return g.surface('smooth')


def feather(path, w, t, face, tip=.30, root=.35, sides=18, rows=12):
    """A broad smooth feather or petal with a round end. q = (across -1..1, side, along 0..1)."""
    c = spline(path, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    d /= d[-1]
    s = np.concatenate([np.linspace(0, 1 - tip, rows - 5, endpoint=False), 1 - tip + tip * np.sin(np.linspace(0, np.pi / 2, 7))])
    k = np.where(s < 1 - tip, root + (1 - root) * np.sin(np.pi / 2 * np.clip(s / (1 - tip), 0, 1)) ** .9, np.sqrt(np.clip(1 - ((s - 1 + tip) / tip) ** 2, 0, 1)))
    c = np.stack([np.interp(s, d, c[:, j]) for j in range(3)], 1)
    T = unit(np.gradient(c, axis=0))
    F = unit(np.asarray(face, float) - T * (T @ np.asarray(face, float))[:, None])
    S = np.cross(T, F)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    x, y = np.cos(a), np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8
    v, q = [], []
    for i in range(len(s) - 1):
        v.append(c[i] + np.outer(x, S[i]) * w / 2 * k[i] + np.outer(y, F[i]) * t / 2 * min(1, .3 + k[i]))
        q.append(np.stack([x * k[i], y, np.full(sides, s[i])], 1))
    n = len(v)
    v, q = np.vstack(v + [c[-1:], c[:1]]), np.vstack(q + [[[0, 0, 1]], [[0, 0, 0]]])
    f = grid(np.zeros((n, sides, 3)), True) + [((n - 1) * sides + j, (n - 1) * sides + (j + 1) % sides, n * sides) for j in range(sides)]
    f += [((j + 1) % sides, j, n * sides + 1) for j in range(sides)]
    g = outward(Geo(v, f, sharp=180))
    g.p0 = q
    return g.surface('smooth')


# ================================================================ the monster
m = Figure('pipraptor', 'Pipraptor, Egg Runner', deck='Dino', role='small', attribute='WIND', type='Dinosaur', level=4,
           atk=1800, defense=900, accent='#ff7a5c', range='melee', reach=3.3,
           lore='He broke his shell in a hurry and has not found the time to take off the other half. '
                'The herd that tried to teach him to walk is still some way behind.')
_BONES = m.bones

HIDE, HIDE2, HIDE3 = '#a85e30', '#cf8a4e', '#743a1b'          # chestnut, the colour of the whole deck
COCOA = '#5c2c16'
CORAL, CORAL3 = '#ff6a4d', '#e04a3c'
TEAL, TEAL2, TEAL3 = '#12b5ad', '#4fe0cf', '#08727f'
CREAM, CREAM2 = '#fbe3b8', '#e8bd84'
DARK = '#3a170c'
INK, GOLD, GOLD2 = '#1c2036', '#ffc23d', '#d98a1c'

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .10, .73), (0, -.06, .75), 'root')
m.bone('belly', (0, -.06, .75), (0, -.20, .79), 'hips')
m.bone('chest', (0, -.20, .79), (0, -.34, .86), 'belly')
m.bone('neck1', (0, -.34, .86), (0, -.405, .97), 'chest')
m.bone('neck2', (0, -.405, .97), (0, -.43, 1.09), 'neck1')
m.bone('head', (0, -.43, 1.11), (0, -.80, 1.16), 'neck2')
m.bone('jaw', (0, -.50, 1.135), (0, -.84, 1.09), 'head')
EYE, ER = V(.098, -.690, 1.222), .054
ED = unit((.80, -.60, .08))
m.bone('lid.L', tuple(EYE), tuple(EYE + V(.06, 0, 0)), 'head')
m.bone('eye.L', tuple(EYE), tuple(EYE + ED * .05), 'head')
m.chain('arm', [(.115, -.30, .80), (.245, -.17, .67), (.257, -.35, .575)], 'chest', '.L')
m.bone('hand.L', (.257, -.35, .575), (.257, -.46, .555), 'arm2.L')
m.chain('leg', [(.13, .09, .70), (.185, -.115, .47), (.19, .135, .235)], 'hips', '.L')
m.bone('foot.L', (.19, .135, .235), (.19, .03, .055), 'leg2.L')
m.bone('toe.L', (.19, .03, .055), (.19, -.14, .03), 'foot.L')
m.mirror_bones()
TAIL = [(0, .22, .74), (0, .42, .745), (0, .62, .76), (0, .82, .80), (0, 1.02, .87), (0, 1.21, .97), (0, 1.38, 1.10)]
tail = m.chain('tail', TAIL, 'hips')
HC = V(0, -.468, 1.236)                    # middle of the egg on his head
m.bone('helm', tuple(HC), tuple(HC + V(0, 0, .2)), 'head')

# ---------------------------------------------------------------- body
spine = Limb([(0, -.45, 1.17), (0, -.425, 1.07), (0, -.40, .97), (0, -.32, .86), (0, -.20, .79), (0, -.04, .75), (0, .12, .735), *TAIL[1:-1], (0, 1.36, 1.085)],
             [.076, .066, .070, (.106, .100), (.128, .118, .140), (.116, .104, .122), (.122, .108, .112), (.080, .080, .082), (.060, .062), (.049, .051), (.040, .042), (.031, .034), .020],
             bones=['head', 'neck2', 'neck1', 'chest', 'belly', 'hips', *tail], up=(0, .6, .8))
leg = Limb([(.115, .10, .72), (.165, .03, .60), (.188, -.085, .475), (.19, .03, .34), (.19, .125, .235), (.19, .085, .135), (.19, .03, .060)],
           [(.080, .118), (.094, .142), (.066, .084), (.046, .060), (.033, .037), (.031, .032), (.040, .041)], k=.075, bones=['leg1.L', 'leg2.L', 'foot.L'], up=(0, -1, .3), soft=.7)
toes = [Limb([(.19, .035, .062), (.19 + a * .5, -.045, .058), (.19 + a, -.125 + abs(a) * .5, .036)], [.036, .036, .027], k=.030, bones=['foot.L', 'toe.L'], soft=.6) for a in (.062, -.012)]
spur = Limb([(.185, .03, .085), (.135, -.01, .095), (.118, -.045, .115)], [.030, .030, .026], k=.03, bones=['toe.L'])
arm = Limb([(.10, -.29, .80), (.182, -.235, .738), (.245, -.17, .675), (.254, -.26, .617), (.257, -.35, .577), (.257, -.40, .565)],
           [.052, .048, .041, .042, .033, .034], k=.035, bones=['arm1.L', 'arm2.L', 'hand.L'], up=(1, 0, .2), soft=.8)
fing = [Limb([(.257 + a * .4, -.39, .565), (.257 + a, -.45, .563 - abs(a) * .2), (.257 + a * 1.25, -.485, .540)], [.022, .021, .017], k=.022, bones=['hand.L']) for a in (.034, 0, -.034)]
skull = Ell((0, -.51, 1.222), (.140, .19, .128), k=.06, bones=['head'])
snout = Limb([(0, -.56, 1.210), (0, -.70, 1.184), (0, -.82, 1.164), (0, -.905, 1.152)], [(.124, .100, .055), (.100, .080, .050), (.076, .060, .042), (.054, .040, .032)], k=.07, bones=['head'])
mound = Ell(EYE - ED * .016, ER * 1.12, k=.035, bones=['head'])
brow = Limb([(.104, -.600, 1.276), (.122, -.668, 1.272), (.104, -.738, 1.246), (.064, -.800, 1.218)], [.020, .025, .021, .012], k=.020, bones=['head'])  # a hard ridge that shades the eye
cheek = Ell((.088, -.60, 1.150), (.050, .080, .042), k=.05, bones=['head'])
nose = Ell((.030, -.890, 1.178), (.020, .030, .017), k=.03, bones=['head'])
body = Body(spine, *two(leg, *toes, spur, arm, *fing), skull, snout, *two(mound, brow, nose, cheek))
skin = body.mesh(.0148, tau=.05)


def zig(x, n=1.0):
    """A soft triangle wave, -1..1."""
    return np.arcsin(np.sin(x * 2 * np.pi * n) * .96) / math.asin(.96)


def skin_paint(p, q):
    n, ax = len(p), np.abs(p[:, 0])
    m_ = np.column_stack([ax, p[:, 1], p[:, 2]])
    t, a, r = spine.coords(p)
    s = t * spine.L
    ds, da, dl = spine(p)[0], np.minimum(arm(m_)[0], np.min([f(m_)[0] for f in fing], 0)), leg(m_)[0]
    onarm = edge(np.minimum(ds - da - .012, .165 - np.abs(p[:, 1] + .30)) if 0 else ds - da - .012) * (p[:, 1] < -.05) * (p[:, 1] > -.52) * (p[:, 2] < 1.0)
    onleg = edge(ds - dl - .010) * (p[:, 1] > -.25) * (p[:, 2] < .80)
    head = (p[:, 1] < -.52) & (p[:, 2] > 1.0)
    base = np.tile(rgb(HIDE), (n, 1))
    base = lay(base, HIDE2, smoothstep(p[:, 2], .60, 1.25) * .55)
    base = lay(base, HIDE3, smoothstep(-p[:, 2], -.42, -.05) * .8)
    col = base.copy()
    # cream from the throat to the tip of the tail
    wide = pchip(np.array([0, .10, .35, .7, 1.1, 1.9]), np.array([66., 64, 60, 56, 50, 40]), s)
    cream = lay(np.tile(rgb(CREAM), (n, 1)), CREAM2, smoothstep(-p[:, 2], -.95, -.55) * .5)
    col = lay(col, cream, edge((np.abs(a) - (180 - wide)) * rad(1) * np.minimum(r, .15)))
    # back: a dark mantle whose edge runs in even tongues, with a row of turquoise diamonds
    reach = pchip(np.array([0, .2, .5, .9, 1.4, 1.95]), np.array([50., 56, 62, 66, 80, 100]), s)
    k = rad(1) * np.minimum(r, .13)
    d = reach + 25 * zig((s - .02) / .165) - np.abs(a)
    col = lay(col, COCOA, edge(d * k))
    col = lay(col, TEAL, edge((d - 40) * k))
    col = lay(col, TEAL2, edge((d - 62) * k))
    # thigh: three tongues that come round from behind; the shin wears a turquoise stocking edge
    lt, la, lr = leg.coords(m_)
    z = lt * leg.L
    thigh = base
    for z0, w0 in ((.085, .020), (.155, .019), (.222, .016)):
        side = np.abs(la + 128) / 78                      # behind and outside
        thigh = lay(thigh, TEAL, edge(w0 * (1 - np.clip(side, 0, 1.5) ** 2) - np.abs(z - z0 - .02 * side)))
    col = lay(col, thigh, onleg)
    col = lay(col, base, onarm)
    # head: cream lips and cheeks, a turquoise blaze from egg to nose, a dark ring round the eye
    hc = lay(base, CREAM, edge(1.166 - .030 * smoothstep(-p[:, 1], .66, .90) - p[:, 2]))
    hc = lay(hc, TEAL, edge(.046 * smoothstep(-p[:, 1], .915, .62) - .004 - ax) * (p[:, 2] > 1.17))
    e = np.linalg.norm((m_ - EYE - ED * .03) @ frame_of(ED, (0, 0, 1)) * (0, 1, 1), axis=1)
    u = -p[:, 1] - .69                                    # war paint: a dark band through the eye, back under the shell and down to the lip
    hc = lay(hc, DARK, edge(.040 - .020 * smoothstep(np.abs(u), .03, .13) - np.abs(p[:, 2] - 1.222 + .30 * u * (u > 0) + .10 * u * (u < 0))) * edge(.125 - u) * (ax > .045))
    hc = lay(hc, DARK, edge(ER * 1.20 - e) * (np.linalg.norm(m_ - EYE, axis=1) < ER * 1.6))
    hc = lay(hc, INK, edge(1 - np.linalg.norm((m_ - (.036, -.918, 1.182)) / (.010, .022, .007), axis=1), .15))
    return np.where(head[:, None], hc, col)


painted(skin, skin_paint)
m.add(skin)

# ---------------------------------------------------------------- mouth
jaw = Body(Limb([(0, -.49, 1.130), (0, -.62, 1.116), (0, -.76, 1.102), (0, -.872, 1.098)], [(.098, .018, .050), (.092, .018, .048), (.070, .015, .038), (.048, .012, .026)], k=.03, bones=['jaw']))
jg = jaw.mesh(.0125)
m.add(painted(jg, lambda p, q: lay(np.tile(rgb(CREAM), (len(p), 1)), '#c8324a', edge(p[:, 2] - pchip(np.array([.49, .62, .76, .89]), np.array([1.134, 1.122, 1.107, 1.102]), -p[:, 1])))))
tongue = ball((.042, .13, .013), 20, 12).rot(5, 0, 0).move(0, -.68, 1.122)
m.add(tongue.paint('#ff8f8f').surface('smooth'), 'jaw')

# ---------------------------------------------------------------- eyes
SLANT = -16                                # how fierce the lids fall towards the nose


def eye_paint(p, q):
    d = unit(q)
    a = np.degrees(np.arccos(np.clip(-d[:, 1], -1, 1)))
    x, z = d[:, 0], d[:, 2]
    col = np.tile(rgb('#2a0f08'), (len(p), 1))
    col = lay(col, '#8a3608', edge((68 - a) * rad(1) * ER, .002))
    col = lay(col, ramp((z + .55) / 1.1, (0, '#ffe27a'), (.55, '#ffab24'), (1, '#d8600f')), edge((62 - a) * rad(1) * ER, .002))
    col = lay(col, INK, edge(1 - np.hypot(x / .15, z / .70), .05))
    for cx, cz, r in ((-.26, .16, .11),):
        col = lay(col, '#ffffff', edge(1 - np.hypot(x - cx, z - cz) / r, .05))
    return col


eb = ball(ER, 40, 24)
eb.v = eb.v[:, [0, 2, 1]] * (1, -1, 1)      # poles front and back: even rows round the iris
eb.p0 = eb.v.copy()
m.add(painted(eb, eye_paint, 'gem').aim(EYE, (0, 0, 1) if 0 else unit(np.cross(ED, unit(np.cross((0, 0, 1), ED)))), ED), 'eye.L', mirror=True)


def lid(c, d, R, a0, col, line, thick=.012, tilt=0.0):
    """Half a hollow ball that slides over the eye; its lower edge is rolled."""
    b = np.radians(np.linspace(-86, 86, 25))
    rows = []
    for al, r in [(a0 + 6, R - .002), (a0 + 1, R - .001), (a0 - 1, R + thick * .45), (a0 + 1.5, R + thick * .9), (a0 + 6, R + thick), *[(x, R + thick) for x in np.linspace(a0 + 16, 178, 14)]]:
        al = np.radians(al)
        rows.append(np.stack([np.sin(b) * r, -np.cos(b) * math.cos(al) * r, np.cos(b) * math.sin(al) * r], 1))
    P = np.array(rows)
    g = Geo(P.reshape(-1, 3), grid(P), sharp=180)
    n = g.normals()
    if (n * g.v).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    g.paint(col)
    g.rot(0, tilt, 0)
    S = unit(np.cross((0, 0, 1), d))
    return g.surface('smooth').aim(c, np.cross(d, S), d)


m.add(lid(EYE, ED, ER * 1.04, 24, HIDE3, INK, .009, tilt=SLANT), 'lid.L', mirror=True)
g = lid(V(0, 0, 0), V(0, -1, 0), ER * 1.035, 40, HIDE3, INK, .008)       # the lower lid, still
g.v = g.v * (-1, 1, -1)
g = g.rot(0, SLANT, 0)
m.add(g.aim(EYE, np.cross(ED, unit(np.cross((0, 0, 1), ED))), ED), 'head', mirror=True)

# ---------------------------------------------------------------- the egg
ER0, TOP, LOW, TILT = .205, 1.16, 1.04, -22.0
TEETH = 9


def rim(th):
    """Where the egg broke: angle down from the top, in even soft teeth."""
    return 97 + 11.5 * zig(th / (2 * np.pi), TEETH) - 5 * np.cos(th + np.pi / 2) * 0


def egg_at(th, ph, r=1.0):
    ph = np.radians(ph)
    z = np.cos(ph)
    return np.stack([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), z * np.where(z > 0, TOP, LOW)], -1) * ER0 * r


SPOTS = [(-90, 47, .115, 1), (-20, 30, .075, 0), (35, 62, .12, 1), (95, 34, .105, 1), (150, 68, .10, 1), (205, 40, .085, 0), (242, 78, .06, 0), (-52, 78, .065, 0), (70, 84, .055, 0),
         (118, 88, .06, 0), (-10, 80, .07, 1), (188, 82, .06, 1), (-90, 8, .075, 1),
         (-60, 120, .11, 1), (10, 135, .10, 1), (60, 118, .07, 0), (110, 128, .12, 1), (170, 122, .08, 0), (215, 135, .11, 1), (-105, 140, .06, 0), (-20, 113, .055, 0), (140, 155, .08, 1)]


def egg_paint(p, q):
    d = unit(q / (1, 1, 1.1))
    col = lay(np.tile(rgb('#ecd3a2'), (len(p), 1)), '#b57f45', smoothstep(-q[:, 2] / ER0, -.3, .9) * .55)
    for th, ph, r, big in SPOTS:
        c = unit(egg_at(np.array(rad(th)), np.array(float(ph))) / (1, 1, 1.1))
        a = np.arccos(np.clip(d @ c, -1, 1))
        rr = r * 2.35
        col = lay(col, TEAL3 if big else '#a8382a', edge((rr - a) * ER0))
        if big:
            col = lay(col, TEAL, edge((rr * .55 - a) * ER0))
    th, ph = np.arctan2(d[:, 1], d[:, 0]), np.degrees(np.arccos(np.clip(d[:, 2], -1, 1)))
    for t0, top, amp in ((-1.92, 34, .10), (-.60, 52, .07), (.85, 40, .09), (2.55, 48, .08), (3.9, 60, .06)):   # old cracks that run up from the broken rim
        off = (th - t0 - amp * zig((ph - top) / 26) + np.pi) % (2 * np.pi) - np.pi
        col = lay(col, '#5a3216', edge(ER0 * (.020 * smoothstep(ph, top, 100) + .004 - np.abs(off) * np.sin(np.radians(ph))), .0015) * edge((ph - top) * .01, .01) * (ph < 112))
    e = q[:, 0] ** 2 + q[:, 1] ** 2 + (q[:, 2] / np.where(q[:, 2] > 0, TOP, LOW)) ** 2
    return lay(col, '#ffdca6', edge(ER0 * .985 - np.sqrt(e), .001))


def shell(up=True, seg=108, rows=16, t=.016):
    th = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    R = rim(th)
    a, b = (0, R) if up else (180, R)
    P = []
    for k in np.linspace(.03, 1, rows):
        P.append(egg_at(th, a + (b - a) * k))
    u = 1.0 if up else -1.0
    P.append(egg_at(th, R + u * 1.4, 1 - t / ER0 * .22))
    P.append(egg_at(th, R + u * 1.4, 1 - t / ER0 * .78))
    for k in np.linspace(1, .03, rows - 4):
        P.append(egg_at(th, a + (b - a) * k, 1 - t / ER0))
    P = np.array(P)
    v = np.vstack([P.reshape(-1, 3), egg_at(np.array(0.), np.array(float(a))), egg_at(np.array(0.), np.array(float(a)), 1 - t / ER0)])
    n, k = len(P), seg
    f = grid(P, True) + [(n * k, j, (j + 1) % k)[::-1] for j in range(k)] + [((n - 1) * k + j, (n - 1) * k + (j + 1) % k, n * k + 1) for j in range(k)]
    g = outward(Geo(v, f, sharp=180, mat='bone'))
    return painted(g, egg_paint)


hat = shell(True).rot(TILT, 0, 0).move(*HC)
m.add(hat, 'helm')
HALF = V(0, 3.5, 1.0)                      # the lower half waits beside him, as small as a pea inside his body
m.bone('half', tuple(HALF), tuple(HALF + V(0, 0, .2)), 'hips')
m.add(shell(False).move(*HALF), 'half')

# ---------------------------------------------------------------- claws, teeth
claw_c = lambda p, q: ramp(q[:, 2], (0, '#ffe7b8'), (.45, '#ffd58a'), (1, '#c97a35'))


def claw(bone, path, r):
    m.add(painted(horn(path, r, 18, 6, up=(1, 0, 0)), claw_c, 'bone'), bone, mirror=True)


for a in (.062, -.012):
    x, y = .19 + a, -.125 + abs(a) * .5
    claw('toe.L', [(x, y + .012, .040), (x + a * .12, y - .040, .040), (x + a * .2, y - .085, .012)], [(.021, .021), (.017, .018), (0, 0)])
claw('toe.L', [(.119, -.035, .114), (.112, -.085, .150), (.108, -.140, .140), (.107, -.172, .088)], [(.024, .024), (.022, .026), (.014, .019), (0, 0)])  # the great claw
for a in (.034, 0, -.034):
    x = .257 + a * 1.25
    claw('hand.L', [(x, -.478, .543), (x + a * .2, -.512, .533), (x + a * .3, -.538, .505)], [(.0135, .0135), (.011, .012), (0, 0)])
for i, l in enumerate((.022, .027, .021, .026, .019, .022, .015)):   # an even row of small fangs along the lip, and the lower ones between them
    y = -.900 + .040 * i
    x = float(pchip(np.array([.60, .70, .82, .905]), np.array([.098, .086, .062, .036]), np.array([-y]))[0])
    m.add(horn([(x, y, 1.142 - .02 * i / 6), (x * 1.02, y, 1.126 - .012 * i / 6), (x * .99, y + .006, 1.120 - l - .008 * i / 6)], [(.0100, .0115), (.0085, .010), (0, 0)], 12, 4, up=(1, 0, 0)).paint('#fff4dc').use('bone'), 'head', mirror=True)
for i, l in enumerate((.020, .015, .018, .014)):
    y = -.862 + .052 * i
    x = float(pchip(np.array([.60, .76, .872]), np.array([.076, .058, .034]), np.array([-y]))[0])
    m.add(horn([(x, y, 1.098 + .006 * i), (x, y, 1.110 + .006 * i), (x * .98, y + .004, 1.114 + l + .006 * i)], [(.0090, .0100), (.0075, .009), (0, 0)], 12, 4, up=(1, 0, 0)).paint('#fff4dc').use('bone'), 'jaw', mirror=True)


# ---------------------------------------------------------------- feathers and gear
def plume(p, q):
    x, z = np.abs(q[:, 0]), q[:, 2]
    c = lay(np.tile(rgb(HIDE), (len(p), 1)), COCOA, smoothstep(z, .35, 0) * .8)
    c = lay(c, TEAL, edge(z - .58 + .07 * x ** 2, .008))
    c = lay(c, CORAL, edge(z - .76 + .07 * x ** 2, .008))
    return lay(c, HIDE2, edge(.075 * (1 - z) + .01 - x, .03) * edge(.54 - z, .01))


for i in range(5):                                         # broad quills along the forearm, longer towards the wrist
    f = i / 4
    b = V(.248 + .009 * f, -.185 - .165 * f, .662 - .083 * f) + V(.022, 0, .012)
    d = unit(V(.62 - .10 * f, .85 - .28 * f, .10 - .42 * f))
    L = .185 + .085 * f
    pts = [b, b + d * L * .5 + V(.018, 0, .022), b + d * L + V(.012, 0, -.004)]
    m.add(painted(feather(pts, .078 + .012 * f, .014, unit(V(.45, .25, .85)) + V(0, 0, .0)), plume), 'arm2.L', mirror=True)
for i, (b, bone, L) in enumerate((((0, -.330, 1.050), 'neck1', .150), ((0, -.268, .965), 'neck1', .185), ((0, -.170, .915), 'chest', .190), ((0, -.060, .880), 'chest', .165))):
    for q in ((0,) if i in (0, 3) else (-1, 1)):            # a wild mane of quills down the nape
        d = unit(V(q * .42, .86, .52 - .10 * i))
        b_ = V(*b) + V(q * .030, 0, -.012)
        m.add(painted(feather([b_ - d * .03, b_ + d * L * .5 + V(0, 0, .014), b_ + d * L], .058, .013, unit(np.cross(V(1, 0, 0), d)) + V(q * .3, 0, 0)), plume), bone)
te, td = V(*TAIL[-1]), unit(V(*TAIL[-1]) - V(*TAIL[-2]))
for i, a in enumerate((-50, 50, -25, 25, 0)):              # a fan at the end of the tail
    s0, u0 = V(math.sin(rad(a)), 0, 0), td * math.cos(rad(a))
    d = s0 + u0
    b = te - td * .05 + d * .01 + np.cross(V(1, 0, 0), td) * -.004 * (2 - i // 2)
    L = .30 - .0022 * abs(a)
    m.add(painted(feather([b, b + d * L * .5 + V(0, .0, .008), b + d * L + V(0, .02, .03)], .095, .014, np.cross(V(1, 0, 0), td)), plume), tail[-1])


def strap(p, q):
    x = np.abs(q[:, 1])
    c = np.tile(rgb(CORAL3), (len(p), 1))
    z = zig(q[:, 0] / (2 * np.pi), 12) * .16
    c = lay(c, CREAM, edge(.10 - np.abs(q[:, 1] - z), .02))
    return lay(c, GOLD, edge(x - .36, .015))


m.add(painted(band(body, spine, .172, .070, .015, 64), strap))
m.add(painted(band(body, leg, .845, .050, .012, 36), strap), mirror=True)
m.add(painted(band(body, arm, .80, .040, .011, 32), strap), mirror=True)
# an amber drop on the breast
c, nr = body.cast(V(0, -.80, .770), V(0, 1, .12))
c, nr = c[0] + nr[0] * .006, nr[0]
m.add(lathe([(0, -.01), (.050, -.01), (.054, .006), (.050, .018), (.040, .020)], 36, sharp=180).aim(c, nr).paint(GOLD).use('metal').surface('smooth'), 'chest')
m.add(ball((.040, .040, .024), 28, 14).aim(c + nr * .014, nr).paint('#ff8a1e').tint('#ffd36a', lambda v, n: smoothstep(n[:, 2], -.2, 1)).use('gem').surface('smooth'), 'chest')


# ================================================================ effects
AIR, AIR2, SUN = '#38e0d4', '#e9fffb', '#ff9a72'
ROOT = lambda n, h: m.bone(n, tuple(h), tuple(V(*h) + V(0, 0, .1)), 'root')
HIT = V(0, -3.30, .92)

# after-images: a light copy of him, posed as he was when he passed
GHOSTS = [15, 19, 23, 28]
light_skin = body.mesh(.042, 6)
light_hat = shell(True, 36, 7).rot(TILT, 0, 0).move(*HC)
light_hat.w = ('rigid', ['helm'], 0)
for i, f in enumerate(GHOSTS):
    ROOT(f'fx_ghost{i}', (0, 0, .5))
for i in range(3):
    ROOT(f'fx_dash{i}', (0, 0, .5))
for i in range(4):
    ROOT(f'fx_puff{i}', (0, 0, .03))
for n in ('fx_kick1', 'fx_kick2', 'fx_star', 'fx_ring1', 'fx_ring2', 'fx_burst'):
    ROOT(n, HIT)
for n in ('fx_shut', 'fx_flash', 'fx_wind1', 'fx_wind2', 'fx_dust'):
    ROOT(n, (0, 0, .5))
mo = Motion(m, {'half': dict(loc=(0, -3.4, -.27), scale=.002), 'neck2': (-4, 0, 0), 'head': (-7, 0, 0)},
            legs=[('footL', ('leg1.L', 'leg2.L', 'foot.L', 'toe.L')), ('footR', ('leg1.R', 'leg2.R', 'foot.R', 'toe.R'))],
            chains=[(tail, 4.2, 2.0, 1.1)])


# ================================================================ idle
def idle(f):
    w = 2 * math.pi * f / 90
    o = {'hips': dict(loc=(0, 0, -.012 + .012 * math.cos(2 * w)), rot=(1.0 * math.sin(2 * w), 0, 0)), 'chest': (1.6 * math.sin(2 * w - .6), 0, 0),
         'neck1': (-2 * math.sin(2 * w - .9), 0, 0)}
    for i, b in enumerate(tail):
        o[b] = (1.2 * math.sin(2 * w - .5 * i), 0, 5.0 * math.sin(w - .45 * i))
    for q in 'LR':
        o['arm1.' + q] = (2.5 * math.sin(2 * w - .4), 0, 0)
        o['arm2.' + q] = (-3 * math.sin(2 * w - .9), 0, 0)
    return o


BLINK = lambda f, k=1: {f - 3: both('lid', 0), f: {'lid.L': (0, 0, 0)}, f + 3: both('lid', 0)}
S_L = unit(np.cross((0, 0, 1), ED))


def lids(a):
    """Close the lids by a degrees: they turn about the axis across each eye."""
    e = Matrix.Rotation(rad(-a), 3, Vector(np.cross(ED, unit(np.cross(ED, S_L))))).to_euler('XYZ')
    x, y, z = (math.degrees(q) for q in e)
    return both('lid', x, y, z)


look = lambda a, b: both('eye', 0, 0, 0)
idle_keys = {
    14: {'head': (0, 0, 0), 'neck2': (0, 0, 0)}, 24: {'head': (-3, 9, 12), 'neck2': (0, 0, 8)}, 36: {'head': (-3, 9, 12), 'neck2': (0, 0, 8)},
    42: {'head': (3, 0, 0), 'neck2': (2, 0, 0)}, 47: {'head': (5, -7, -13), 'neck2': (4, 0, -8), 'jaw': (0, 0, 0)}, 53: {'head': (4, -7, -13), 'neck2': (4, 0, -8), 'jaw': (13, 0, 0)},
    58: {'head': (5, -6, -11), 'neck2': (4, 0, -7), 'jaw': (0, 0, 0)}, 70: {'head': (0, 0, 0), 'neck2': (0, 0, 0)},
}
for f, a in ((7, 0), (10, 74), (11, 74), (14, 0), (44, 0), (49, 10), (57, 10), (61, 0), (74, 0), (77, 74), (78, 74), (81, 0)):
    idle_keys.setdefault(f, {}).update(lids(a))
IDLE = mo.clip('idle', 90, idle_keys, live=idle, loop=True)

# ================================================================ attack: three cuts from side to side, then both feet
kp = {}


def at(f, **k):
    for n, x in k.items():
        kp.setdefault(f, {})[n.replace('__', '.')] = x


def hips(f, x, y, z, rx=0, ry=0, rz=0):
    at(f, hips=dict(loc=(x, y, z), rot=(rx, ry, rz)))


def foot(f, q, x, y, z, pitch=0, yaw=0, toe=0):
    at(f, **{'foot' + q: dict(loc=(x, y, z), rot=(pitch, 0, yaw)), 'foot' + q + '.toe': dict(rot=(toe, 0, 0))})


def tails(f, *a, z=0):
    for b, x in zip(tail, a):
        at(f, **{b: (x, 0, z)})


def arms(f, x, y=0, z=0, el=0):
    kp.setdefault(f, {}).update({**both('arm1', x, y, z), **both('arm2', el, 0, 0)})


# wind up
hips(7, 0, .10, -.15, 13)
at(7, chest=(8, 0, 0), neck1=(10, 0, 0), neck2=(-6, 0, 0), head=(-14, 0, 0), jaw=(0, 0, 0)); arms(7, 34, 0, 0, 10); tails(7, 8, 6, 5, 4, 3, 2)
foot(4, 'R', 0, 0, 0); foot(7, 'R', 0, .16, .05, 25); foot(9, 'R', 0, .06, 0); foot(9, 'L', 0, 0, 0)
# cut one, to his left
hips(12, .22, -.35, -.10, 16, -14, 14)
hips(15, .52, -.78, -.16, 14, 16, -8)
hips(17, .46, -.98, -.13, 15, 20, -26)
foot(11, 'L', .15, -.25, .14, 20); foot(14, 'L', .62, -.78, 0, 0, 10); foot(18, 'L', .62, -.78, 0, 24, 10); foot(20, 'L', .35, -1.15, .22, 50)
foot(12, 'R', 0, .06, 0, 30); foot(15, 'R', .12, -.40, .18, 45); foot(19, 'R', -.30, -1.30, .10, 5, -10)
# cut two, to his right
hips(22, -.52, -1.52, -.16, 14, -16, 8)
hips(24, -.44, -1.72, -.13, 15, -20, 24)
foot(21, 'R', -.62, -1.50, 0, 0, -10); foot(25, 'R', -.62, -1.50, 0, 26, -10); foot(28, 'R', -.02, -2.10, 0, 0)
foot(24, 'L', -.10, -1.62, .16, 25); foot(28, 'L', .02, -2.10, 0, 0)
at(15, chest=(6, 0, -10), neck1=(8, 0, 0), neck2=(-4, 0, 0), head=(-12, 0, 10), jaw=(6, 0, 0)); at(22, chest=(6, 0, 10), neck1=(8, 0, 0), neck2=(-4, 0, 0), head=(-12, 0, -10), jaw=(6, 0, 0))
arms(15, 50, 0, 18, 6); arms(22, 50, 0, 18, 6)
tails(15, 0, 0, 0, 0, 0, 0, z=8); tails(22, 0, 0, 0, 0, 0, 0, z=-8)
# coil and leap
hips(28, 0, -2.02, -.24, 12)
at(28, chest=(12, 0, 0), neck1=(10, 0, 0), neck2=(0, 0, 0), head=(-18, 0, 0), jaw=(0, 0, 0)); arms(28, 46, 0, 0, 20); tails(28, 14, 10, 8, 6, 4, 2)
foot(30, 'L', .02, -2.10, 0, 30); foot(30, 'R', -.02, -2.10, 0, 30)
hips(32, 0, -2.20, .22, -18); hips(35, 0, -2.42, .50, -40); hips(37, 0, -2.52, .46, -52); hips(41, 0, -2.56, .30, -48)
for q, s_ in (('L', -.07), ('R', .07)):
    foot(33, q, s_, -2.32, .42, -30, 0, -20)
    foot(35, q, s_, -2.62, .76, -62, 0, -40)
    foot(37, q, s_, -3.42, .90, -84, 0, -80)
    foot(40, q, s_, -3.40, .84, -84, 0, -80)
    foot(43, q, s_ * .5, -3.05, .45, -40, 0, -30)
    foot(46, q, 0, -2.70, .02, 0, 0, 0)
    foot(51, q, 0, -2.70, 0, 0)
at(33, chest=(12, 0, 0), neck1=(6, 0, 0), neck2=(8, 0, 0), head=(2, 0, 0), jaw=(8, 0, 0)); at(37, chest=(16, 0, 0), neck1=(16, 0, 0), neck2=(16, 0, 0), head=(12, 0, 0), jaw=(24, 0, 0)); at(41, chest=(14, 0, 0), neck1=(14, 0, 0), neck2=(14, 0, 0), head=(12, 0, 0), jaw=(20, 0, 0))
arms(33, -20, 0, -10, -10); arms(37, -26, 0, -36, -10); arms(41, -22, 0, -32, -8)
tails(33, -6, -4, 0, 0, 0, 0); tails(37, 12, 10, 8, 6, 4, 0); tails(41, 14, 12, 8, 6, 4, 0)
hips(47, 0, -2.62, -.20, 10); hips(51, 0, -2.62, -.16, 10)
at(47, chest=(8, 0, 0), neck1=(8, 0, 0), neck2=(-4, 0, 0), head=(-12, 0, 0), jaw=(4, 0, 0)); at(52, chest=(8, 0, 0), neck1=(6, 0, 0), neck2=(-2, 0, 0), head=(-10, 0, 0), jaw=(0, 0, 0))
arms(47, -14, 0, 0, 0); arms(52, 30, 0, 0, 0); tails(47, 10, 6, 4, 2, 0, 0); tails(52, 6, 4, 2, 0, 0, 0)
# two springs back home
hips(56, 0, -1.90, .16, 4); hips(60, 0, -1.25, -.14, 10); hips(65, 0, -.48, .16, 2); hips(69, 0, .04, -.12, 9)
for q, d in (('L', 0), ('R', 1)):
    foot(56 + d, q, 0, -1.95, .26, 40); foot(60, q, 0, -1.25, 0, 0); foot(61 + d, q, 0, -1.25, 0, 14); foot(65 + d, q, 0, -.55, .24, 40); foot(69, q, 0, 0, 0)
at(60, chest=(6, 0, 0), head=(-10, 0, 0)); at(69, chest=(6, 0, 0), head=(-8, 0, 0), neck1=(4, 0, 0)); arms(60, 26); arms(69, 14)
for f, a in ((26, 0), (29, 12), (41, 12), (46, 0), (54, 0), (56, 74), (58, 0)):
    kp.setdefault(f, {}).update(lids(a))
for f, x in ((44, 0), (47, 4), (52, 0)):
    at(f, helm=(x, 0, 0))

keys = kp
first = mo.solve  # the ghosts need the finished motion, so it is solved once without effects
WORLD = mo.clip('attack', 78, keys, hit=37)


def anchor(name, p):
    """An effect shrinks towards its bone: put that bone where it should end."""
    m.bones[name] = (V(*p), V(*p) + V(0, 0, .1), 'root')


def ghost(W, name, c0, c1, al):
    a, b = (mo.bake(W, [g])[0] for g in (light_skin, light_hat))
    g = a + b
    z = g.v[:, 2]
    n = g.normals()
    k = smoothstep(z, z.min(), z.max())
    g.col = np.column_stack([mix(c0, c1, k), al * (.35 + .65 * k)])
    g.mat = 'fx'
    m.add(g, name)


for i, f in enumerate(GHOSTS):
    anchor(f'fx_ghost{i}', WORLD[f]['hips'][1])
    ghost(WORLD[f], f'fx_ghost{i}', TEAL, '#7ff3e6', .40)
path = [WORLD[f]['belly'][1] for f in range(8, 34)]
for i, (a, b) in enumerate(((9, 16), (15, 23), (22, 29))):  # ribbons of wind along each cut
    p = np.array([WORLD[f]['belly'][1] for f in range(a, b + 1, 2)])
    anchor(f'fx_dash{i}', WORLD[b]['hips'][1])
    for dz, w, al in ((.0, .13, .85), (.26, .055, .7), (-.30, .065, .7)):
        m.add(ribbon(p + V(0, .25, dz), w, (.25, 0, 1), AIR, AIR2, al, (.05, 1), 5), f'fx_dash{i}')
PLANT = [(.80, -.78, 14), (-.80, -1.50, 21), (0, -2.05, 30), (0, -2.66, 46)]


def puffs(name, x, y, R, n=6):
    """A crown of wind curls that sweeps outwards over the ground."""
    for j in range(n):
        a = 2 * math.pi * j / n + .3 + np.linspace(0, 1.15, 8)
        q = R * (.55 + .85 * np.linspace(0, 1, 8) ** 1.2)
        p = np.stack([x + q * np.cos(a), y + q * np.sin(a), .04 + R * .75 * np.linspace(0, 1, 8) ** 2], 1)
        m.add(ribbon(p, R * .15, (.0, 0, 1), AIR, AIR2, .95, (.25, 1), 3), name)


for i, (x, y, f) in enumerate(PLANT):
    puffs(f'fx_puff{i}', 0, 0, .32 + .06 * (i > 1))
    m.add(hoop(.42 + .1 * (i > 1), .10, AIR, AIR2, .9, 40).move(0, 0, .035), f'fx_puff{i}')
# the blow: two crescents, one for each foot, a star, rings, wind petals
for n, sg in (('fx_kick1', 1), ('fx_kick2', -1)):
    for R, w, al in ((.98, .36, 1), (.74, .12, .8)):
        a = np.linspace(rad(-62), rad(62), 26)
        k = np.sin(np.linspace(0, np.pi, 26)) ** .8
        P = np.stack([np.stack([sg * (.10 + .16 * np.cos(a)) + 0 * a, -r_ * np.cos(a) * .62 + .35, r_ * np.sin(a)], 1) for r_ in (R - w * k, R - w * .55 * k, R - w * .25 * k, R + 0 * k)])
        g = fxgeo(P.reshape(-1, 3), grid(P), [AIR] * 26 + [AIR] * 26 + [AIR2] * 26 + [AIR] * 26, np.concatenate([0 * k, .5 * k, k, .8 * k]) * al)
        m.add(g.rot(0, sg * 24, 0).move(*HIT), n)
tilt = lambda g: g.aim((0, 0, 0), (0, .53, .85), (0, -.85, .53))
m.add(tilt(star(.80, .15, 4, 45, '#ffffff', SUN)).move(*HIT), 'fx_star')
m.add(tilt(star(.52, .15, 4, 0, '#ffffff', AIR)).move(*(HIT + V(0, -.01, .01))), 'fx_star')
for n, R, w in (('fx_ring1', .62, .16), ('fx_ring2', .92, .10)):
    m.add(tilt(hoop(R, w, SUN if n[-1] == '1' else AIR, '#ffffff', .95).rot(90, 0, 0)).move(*HIT), n)
for j in range(8):
    a = 2 * math.pi * j / 8 + .2
    d = V(math.cos(a), 0, math.sin(a))
    g = ribbon([d * .42, d * .75 + V(-d[2], 0, d[0]) * .09, d * 1.12 + V(-d[2], 0, d[0]) * .02], .075, (0, 1, 0), AIR if j % 2 else SUN, '#ffffff', .95, (.6, 1), 6)
    m.add(tilt(g).move(*HIT), 'fx_burst')

def drawn(name, a, b):
    """From where it was left, back into the body that runs ahead."""
    h = m.bones[name][0]
    return lambda f: tuple((WORLD[min(int(f), 78)]['hips'][1] - h) * float(smoothstep(f, a, b)))


fx = []
for i, f in enumerate(GHOSTS):
    fx.append(dict(bone=f'fx_ghost{i}', start=f, peak=f + 1, hold=f + 4, end=f + 9, loc=drawn(f'fx_ghost{i}', f + 3, f + 9)))
for i, (a, b) in enumerate(((9, 16), (15, 23), (22, 29))):
    fx.append(dict(bone=f'fx_dash{i}', start=a + 1, peak=b - 2, hold=b, end=b + 5, loc=lambda f, i=i, a=a, b=b: tuple((WORLD[min(int(f), 78)]['hips'][1] - m.bones[f'fx_dash{i}'][0]) * (1 - float(smoothstep(f, a + 1, b - 2) * (1 - smoothstep(f, b, b + 5)))))))
for i, (x, y, f) in enumerate(PLANT):
    fx.append(dict(bone=f'fx_puff{i}', start=f - 1, peak=f + 4, hold=f + 5, end=f + 11, loc=(x, y, 0)))
fx += [dict(bone='fx_kick1', start=33, peak=37, hold=39, end=44, rot=lambda f: (-40 + 40 * float(smoothstep(f, 33, 37)), 0, 0)),
       dict(bone='fx_kick2', start=34, peak=38, hold=40, end=45, rot=lambda f: (-40 + 40 * float(smoothstep(f, 34, 38)), 0, 0)),
       dict(bone='fx_star', start=35, peak=37, hold=39, end=43, scale=1.15), dict(bone='fx_ring1', start=36, peak=40, hold=40, end=45, scale=1.2),
       dict(bone='fx_ring2', start=37, peak=43, hold=43, end=49, scale=1.25), dict(bone='fx_burst', start=36, peak=41, hold=42, end=48, rot=lambda f: (0, 0, 0), scale=1.2)]
mo.clip('attack', 78, keys, fx=fx, hit=37)

# ================================================================ defend: into the egg
kp = {}
KE = .474 / ER0                                     # the closed egg against the half he wears
CZ = LOW * ER0 * KE + .01
SHUT, OPEN = 14, 47


def rock(f):
    """How far the closed egg leans, degrees: to his side, and back."""
    a = 11 * math.sin((f - SHUT) * .52) * math.exp(-(f - SHUT) * .09) if f >= SHUT else 0
    b = 24 * math.sin((f - 26) * .50) * math.exp(-(f - 26) * .11) if f >= 26 else 0
    e = 1 - smoothstep(f, OPEN - 5, OPEN)
    return -a * e, b * e


def egg_pose(f):
    y, x = rock(f)
    R = rotm(-x, y, 0)
    r = ER0 * KE
    return R, V(rad(y) * r, rad(x) * r, CZ)


def inside(f, W):
    """The two halves: from his head and from the ground, to one egg, and back."""
    s = float(smoothstep(f, 8, SHUT) * (1 - smoothstep(f, OPEN, OPEN + 8)))
    R, P = egg_pose(f)
    Rh, Ph, kh = W['helm']
    hop = V(0, 0, .34) * (math.sin(math.pi * s) if s < 1 else 0)
    qa, qb = Matrix(Rh.tolist()).to_quaternion(), Matrix((R @ rotm(-TILT, 0, 0)).tolist()).to_quaternion()
    Rn = np.array(qa.slerp(qb, s).to_matrix())
    Pn, kn = Ph * (1 - s) + P * s + hop, kh * (1 - s) + KE * s if f < SHUT + 1 else 1 * (1 - s) + KE * s
    kn = (1 - s) + KE * s
    Rp, Pp, kp_ = W['head']
    h, hp = m.bones['helm'][0], m.bones['head'][0]
    out = {'helm': (Rp.T @ Rn, Rp.T @ (Pn - Pp) / kp_ - (h - hp), kn / kp_)}
    s2 = float(smoothstep(f, 7, 12) * (1 - smoothstep(f, OPEN + 1, OPEN + 8)))
    if s2 > .001:
        Rp, Pp, kp_ = W['hips']
        out['half'] = (Rp.T @ R, Rp.T @ (P * V(1, 1, s2) - Pp) / kp_ - (HALF - m.bones['hips'][0]), KE * s2 / kp_)
    return out


hips(5, 0, .06, -.14, 8); hips(9, 0, .10, .06, 4); hips(13, 0, .02, -.27, 0); hips(SHUT + 30, 0, .02, -.27, 0); hips(OPEN, 0, .02, -.27, 0); hips(53, 0, .04, .10, 2); hips(58, 0, .02, -.12, 8)
SM = .30
for f, k in ((8, 1), (13, SM), (OPEN + 1, SM), (54, 1)):
    kp.setdefault(f, {}).setdefault('hips', {})
    kp[f]['hips'] = {**kp[f]['hips'], 'scale': k}
at(5, chest=(4, 0, 0), neck1=(-4, 0, 0), head=(-8, 0, 0), jaw=(14, 0, 0)); at(12, chest=(20, 0, 0), neck1=(30, 0, 0), neck2=(30, 0, 0), head=(20, 0, 0), jaw=(0, 0, 0)); at(OPEN + 1, chest=(20, 0, 0), neck1=(30, 0, 0), neck2=(30, 0, 0), head=(20, 0, 0)); at(54, chest=(0, 0, 0), neck1=(-6, 0, 0), neck2=(-4, 0, 0), head=(-6, 0, 0), jaw=(12, 0, 0)); at(60, chest=(4, 0, 0), neck1=(4, 0, 0), neck2=(0, 0, 0), head=(-2, 0, 0), jaw=(0, 0, 0))
arms(5, -30, 0, -20, -20); arms(12, 10, 0, 0, -10); arms(OPEN, 10, 0, 0, -10); arms(54, -36, 0, -20, 0); arms(60, 0)
tails(5, 8, 6, 4, 2, 0, 0); tails(12, 0, 30, 45, 50, 50, 50); tails(OPEN + 1, 0, 30, 45, 50, 50, 50); tails(54, 0, 0, 0, 0, 0, 0)
for q in 'LR':
    for f, x in ((8, 0), (10, 1), (52, 1), (56, 0)):
        at(f, **{'foot' + q + '.free': dict(loc=(x, 0, 0))})
    foot(8, q, 0, 0, 0); foot(9, q, 0, 0, .10, 20); foot(54, q, 0, 0, .12, 20); foot(57, q, 0, 0, 0)
fold = {**both('leg1', -62, 0, 0), **both('leg2', 60, 0, 0), **both('foot', -40, 0, 0)}
for f in (12, OPEN + 1):
    kp[f].update(fold)
for f in (8, 55):
    kp.setdefault(f, {}).update({b: (0, 0, 0) for b in fold})
for f, a in ((3, 0), (6, 0), (10, 70), (OPEN, 70), (52, 0)):
    kp.setdefault(f, {}).update(lids(a))

RE = ER0 * KE
m.add(hoop(RE * 1.10, .055, SUN, '#ffffff', 1, 72), 'fx_shut')                      # light runs round the seam as it closes
m.add(hoop(RE * 1.45, .09, AIR, AIR2, .8, 72), 'fx_shut')
for n, tl, R in (('fx_wind1', 16, 1.55), ('fx_wind2', -20, 1.78)):                   # wind that keeps circling
    for j in range(3):
        a = np.linspace(0, 1.7, 14) + 2 * math.pi * j / 3
        p = np.stack([RE * R * np.cos(a), RE * R * np.sin(a), .10 * np.sin(a * 2)], 1)
        m.add(ribbon(p, .085 if n[-1] == '1' else .055, (0, 0, 1), AIR, AIR2, .95, (.1, 1), 3).rot(tl, tl * .4, 0), n)
FL = V(0, -RE * .86, .62) - V(0, 0, .5)
m.add(tilt(star(.62, .11, 4, 45, '#ffffff', SUN)).move(*(FL + V(0, 0, .5))), 'fx_flash')
m.add(tilt(hoop(.46, .10, SUN, '#ffffff', .95, 48).rot(90, 0, 0)).move(*(FL + V(0, 0, .5))), 'fx_flash')
for g in [p for p in m.parts if p.w[1][0] in ('fx_shut', 'fx_wind1', 'fx_wind2')]:
    g.v += V(0, 0, .5)
puffs('fx_dust', 0, 0, .62, 8)
for g in m.parts:
    if g.w[1][0] == 'fx_dust':
        g.v += V(0, 0, .47)
spin = lambda k: (lambda f: (0, 0, k * (f - 10)))
fx = [dict(bone='fx_shut', start=12, peak=16, hold=17, end=22, loc=(0, 0, CZ - .5), scale=1.05), dict(bone='fx_dust', start=12, peak=17, hold=17, end=23, loc=(0, 0, -.47)),
      dict(bone='fx_wind1', start=12, peak=18, hold=42, end=49, loc=(0, 0, CZ - .5), rot=spin(12)), dict(bone='fx_wind2', start=14, peak=20, hold=42, end=48, loc=(0, 0, CZ - .5), rot=spin(-9)),
      dict(bone='fx_flash', start=25, peak=27, hold=29, end=34, scale=1.1), dict(bone='fx_dust', start=OPEN, peak=52, hold=52, end=58, loc=(0, 0, -.47), scale=.9)]
mo.clip('defend', 68, kp, fx=fx, after=inside, guard=(SHUT, OPEN - 2))

# ================================================================ summon: the egg stands there and shakes; it flies open and he is out, low and dangerous
def joined(W0, L, n=16, more=None):
    """An entrance ends in the first pose of idle: what trails on springs is led there over the last n frames."""
    def fn(f, W):
        out, a = dict(more(f, W) or {}) if more else {}, float(smoothstep(f, L - n, L))
        if a > 0:
            for b in tail:
                p = m.bones[b][2]
                q0, q1 = (Matrix((w[p][0].T @ w[b][0]).tolist()).to_quaternion() for w in (W, W0))
                out[b] = (np.array(q0.slerp(q1, a).to_matrix()), np.zeros(3), 1.0)
        return out
    return fn


kp = {}
BO = 18                                                                 # the frame in which the egg opens
SL = 62
low = dict(chest=(20, 0, 0), neck1=(30, 0, 0), neck2=(30, 0, 0), head=(20, 0, 0), jaw=(0, 0, 0))
for f in (0, BO + 1):
    hips(f, 0, .02, -.27)
    kp[f]['hips']['scale'] = SM
    at(f, **low); arms(f, 10, 0, 0, -10); tails(f, 0, 30, 45, 50, 50, 50)
    kp[f].update(fold); kp[f].update(lids(70))
# out with a leap, wide open; he lands deep, and screams from below
hips(26, 0, -.10, .42, -10); hips(33, 0, -.16, -.20, 14); hips(37, 0, -.16, -.25, 16); hips(43, 0, -.12, -.12, 2); hips(50, 0, -.12, -.10, 0); hips(56, 0, 0, -.03, 1)
kp[26]['hips']['scale'] = 1.0
at(26, chest=(-6, 0, 0), neck1=(-6, 0, 0), neck2=(-4, 0, 0), head=(-4, 0, 0), jaw=(8, 0, 0)); arms(26, -44, 0, -26, -6); tails(26, -8, -6, -2, 2, 4, 6)
at(35, chest=(12, 0, 0), neck1=(14, 0, 0), neck2=(4, 0, 0), head=(-16, 0, 0), jaw=(0, 0, 0)); arms(35, 30, 0, 0, 10); tails(35, 14, 10, 6, 2, 0, 0)
at(42, chest=(2, 0, 0), neck1=(10, 0, 0), neck2=(8, 0, 0), head=(-12, 0, 0), jaw=(30, 0, 0)); arms(42, -34, 0, -34, -14); tails(42, 10, 8, 4, 0, -2, -4)
at(47, head=(-10, 6, 8)); at(50, chest=(3, 0, 0), neck1=(9, 0, 0), neck2=(6, 0, 0), head=(-10, -4, -6), jaw=(26, 0, 0)); arms(50, -30, 0, -30, -12)
at(56, head=(-2, 0, 0), jaw=(0, 0, 0)); arms(57, 2)
for q, x, d in (('L', .10, 0), ('R', -.10, 0)):
    for f, k in ((0, 1), (BO + 3, 1), (BO + 7, 0)):
        at(f, **{'foot' + q + '.free': dict(loc=(k, 0, 0))})
    foot(BO + 2, q, 0, 0, .12, 20); foot(26, q, x * .6, -.04, .40, 34, 0, 20); foot(31, q, x, -.10 if q == 'L' else .08, 0); foot(51 + 3 * (q == 'R'), q, x, -.10 if q == 'L' else .08, 0)
    foot(54 + 3 * (q == 'R'), q, x * .5, 0, .07, 14); foot(57 + 3 * (q == 'R'), q, 0, 0, 0)
kp.setdefault(27, {}).update({b: (0, 0, 0) for b in fold})
for f, a in ((BO + 5, 14), (52, 16), (58, 0)):
    kp.setdefault(f, {}).update(lids(a))
hatch = lambda f, W: inside(f + OPEN - BO, W)
fx = [dict(bone='fx_wind1', start=1, peak=6, hold=BO - 2, end=BO + 7, loc=(0, 0, CZ - .5), rot=spin(12)), dict(bone='fx_wind2', start=3, peak=9, hold=BO, end=BO + 9, loc=(0, 0, CZ - .5), rot=spin(-9), scale=1.1),
      dict(bone='fx_shut', start=BO - 2, peak=BO + 4, hold=BO + 5, end=BO + 11, loc=(0, 0, CZ - .5), scale=1.3),
      dict(bone='fx_dust', start=30, peak=36, hold=37, end=44, loc=(0, -.1, -.47), scale=1.25), dict(bone='fx_puff0', start=30, peak=36, hold=36, end=42, loc=(0, -.1, 0), scale=1.5)]
mo.clip('summon', SL, kp, fx=fx, after=joined(IDLE[0], SL, 14, hatch))

if __name__ == '__main__':
    m.finish(soft=1, ao=.35, ao_dist=.3, ao_tint='#6a3a40', card=dict(clip='summon', frame=46, yaw=36, pitch=-3, zoom=1.5, shift=(-.085, 0)))
