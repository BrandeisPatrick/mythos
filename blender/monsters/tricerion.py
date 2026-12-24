"""Tricerion, Sunfrill King: a massive chestnut three-horned king whose frill is a painted sun.

Kit first (soft bodies, paint, motion, shapes), then skeleton, body, frill, head, horns, saddle cloth, effects, clips.
The frill is one smooth dish; the sun on both its faces is painted by a function, its rounded rays stand round the rim.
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
m = Figure('tricerion', 'Tricerion, Sunfrill King', deck='Dino', role='ace', attribute='FIRE', type='Dinosaur', level=7,
           atk=2700, defense=2500, accent='#ffb238', range='melee', reach=4.3,
           lore='The old tribes set their calendar by the turning of his head. '
                'On the one morning he slept late, the sun waited.')
_BONES = m.bones

HIDE, HIDE2, HIDE3 = '#96542a', '#c4844a', '#61311a'          # chestnut, the colour of the whole deck
COCOA, SAND, SAND2 = '#5a2d15', '#efcd96', '#d3a062'
SUN, SUN2, SUN3 = '#ffb62e', '#ffe28a', '#f0741c'
RED, RED2, GOLD, INK, IVORY = '#b8262b', '#7d1420', '#ffc548', '#1d161c', '#fff0d0'

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .95, 1.40), (0, .30, 1.45), 'root')
m.bone('chest', (0, .30, 1.45), (0, -.70, 1.45), 'hips')
m.bone('neck', (0, -.90, 1.50), (0, -1.45, 1.62), 'chest')
m.bone('head', (0, -1.45, 1.62), (0, -2.40, 1.45), 'neck')
m.bone('frill', (0, -1.50, 1.85), (0, -1.30, 2.60), 'head')
m.bone('jaw', (0, -1.72, 1.27), (0, -2.50, 1.02), 'head')
m.chain('arm', [(.62, -.62, 1.36), (.80, -.48, .76), (.80, -.66, .26)], 'chest', '.L')
m.bone('hand.L', (.80, -.66, .26), (.80, -.98, .10), 'arm2.L')
m.chain('leg', [(.60, 1.05, 1.36), (.78, .90, .78), (.78, 1.18, .30)], 'hips', '.L')
m.bone('foot.L', (.78, 1.18, .30), (.78, .84, .10), 'leg2.L')
EYE, ER = V(.405, -2.02, 1.700), .125
ED = unit((.84, -.46, .22))
m.bone('lid.L', tuple(EYE), tuple(EYE + V(.06, 0, 0)), 'head')
m.mirror_bones()
TAIL = [(0, 1.62, 1.36), (0, 1.98, 1.24), (0, 2.34, 1.12), (0, 2.70, 1.06), (0, 3.04, 1.08), (0, 3.34, 1.18)]
tail = m.chain('tail', TAIL, 'hips')

# ---------------------------------------------------------------- body: one skin
torso = Ell((0, -.15, 1.42), (.80, 1.15, .68), k=.3, bones=['chest'])
rump = Ell((0, .85, 1.42), (.76, .92, .66), k=.35, bones=['hips'])
neck = Limb([(0, -.60, 1.46), (0, -1.05, 1.54), (0, -1.45, 1.62), (0, -1.75, 1.62)], [(.66, .55, .58), (.54, .47, .48), (.47, .41, .42), (.44, .38, .36)], k=.22, bones=['chest', 'neck', 'head'])
tl = Limb([(0, 1.25, 1.42), *TAIL], [(.56, .48, .50), (.44, .38, .40), (.335, .30, .31), (.25, .23), (.18, .17), (.12, .115), .055], k=.25, bones=['hips', *tail], up=(0, .3, .95))
arm = Limb([(.52, -.66, 1.38), (.72, -.56, 1.05), (.81, -.49, .76), (.80, -.62, .46), (.80, -.70, .27)], [(.36, .42), (.32, .36), (.255, .275), (.220, .232), (.225, .232)], k=.16, bones=['arm1.L', 'arm2.L', 'hand.L'], up=(0, -1, .2), soft=.7)
paw = Ell((.80, -.78, .135), (.250, .270, .135), k=.12, bones=['hand.L'])
leg = Limb([(.46, 1.02, 1.40), (.68, .97, 1.06), (.78, .94, .78), (.78, 1.06, .48), (.78, 1.13, .28)], [(.38, .48), (.34, .40), (.275, .295), (.222, .240), (.225, .235)], k=.18, bones=['leg1.L', 'leg2.L', 'foot.L'], up=(0, -1, .2), soft=.7)
foot = Ell((.78, 1.03, .135), (.250, .280, .135), k=.12, bones=['foot.L'])
skull = Ell((0, -1.82, 1.64), (.47, .52, .40), k=.14, bones=['head'])
cheeks = Ell((.40, -1.66, 1.42), (.24, .34, .20), rot=(12, 0, -10), k=.16, bones=['head'])
snout = Limb([(0, -1.95, 1.60), (0, -2.32, 1.46), (0, -2.60, 1.31), (0, -2.79, 1.10)], [(.41, .32, .24), (.315, .27, .19), (.215, .215, .15), (.075, .085, .06)], k=.14, bones=['head'], up=(0, -.3, .95))
brow = Limb([(.20, -2.16, 1.86), (.36, -2.02, 1.93), (.45, -1.84, 1.86)], [.075, .100, .075], k=.09, bones=['head'])
body = Body(torso, rump, neck, tl, *two(arm, paw, leg, foot), skull, *two(cheeks), snout, *two(brow), *two(Ell(EYE - ED * .045, ER * 1.10, k=.07, bones=['head'])))
skin = body.mesh(.047, relax=30, tau=.09)
zig = lambda x, n=1.0: np.arcsin(np.sin(x * 2 * np.pi * n) * .96) / math.asin(.96)


def ring_band(c, z, k, at, w):
    d = np.abs(z - at)
    c = lay(c, COCOA, edge(w - d, .006))
    c = lay(c, SUN, edge(.014 - np.abs(d - w * .72), .005))
    return lay(c, SUN3, edge(.030 - np.abs(z - at - .020 * zig(k)), .005))


def skin_paint(p, q):
    n = len(p)
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    c = np.tile(rgb(HIDE), (n, 1))
    c = lay(c, HIDE2, smoothstep(p[:, 2], 1.0, 2.05) * .7)
    c = lay(c, HIDE3, smoothstep(-p[:, 2], -.70, -.05) * .85)
    # bold cocoa stripes that taper from the spine down over ribs, hips and tail, each with a bright edge
    s = p[:, 1]
    foot_ = pchip(np.array([-1.3, -.7, .2, 1.2, 2.0, 3.3]), np.array([1.50, 1.30, 1.22, 1.20, .98, .98]), s)
    high = pchip(np.array([-1.3, -.7, .2, 1.2, 2.0, 3.3]), np.array([2.05, 2.10, 2.08, 2.05, 1.55, 1.22]), s)
    d = (.62 * np.sqrt(np.clip((p[:, 2] - foot_) / (high - foot_), 0, 1)) - np.abs(zig((s + .02) / .94))) * .235
    on = (s > -1.2) * (s < 3.02) * (p[:, 2] > foot_)
    c = lay(c, SUN3, edge(d + .030, .005) * on)
    c = lay(c, COCOA, edge(d, .005) * on)
    belly = lay(np.tile(rgb(SAND), (n, 1)), SAND2, smoothstep(-p[:, 2], -1.3, -.75) * .6)
    lim = np.min([l(a)[0] for l in (arm, leg, paw, foot)], 0)
    c = lay(c, belly, edge(.98 + .10 * smoothstep(s, 1.6, 2.6) - .10 * smoothstep(s, 2.6, 3.4) * 0 + .02 * np.cos(s * 9) - p[:, 2], .006) * (lim > .035) * (a[:, 0] < .62) * (s > -1.5) * (s < 3.3))
    for l in (arm, leg):
        t, g, r = l.coords(a)
        near = (a[:, 0] > .50) * (p[:, 2] < 1.08) * (np.abs(s - l.c[90][1]) < .60)
        c = np.where(near[:, None], ring_band(c, p[:, 2], g / 360 * 12, .62, .115), c)
    # head: ivory beak, sand lips, a dark mask round the eyes and one bright stripe to the nose
    h = s < -1.60
    e = np.linalg.norm((a - EYE) @ frame_of(ED, (0, 0, 1)) * (0, 1, 1), axis=1)
    k = lay(c * 0 + rgb(HIDE), HIDE2, smoothstep(p[:, 2], 1.3, 1.95) * .75)
    k = lay(k, belly, edge(1.30 - .17 * smoothstep(-s, 2.0, 2.6) - p[:, 2], .006))
    k = lay(k, COCOA, edge(ER * 1.26 - e, .006) * (np.linalg.norm(a - EYE, axis=1) < .24))
    k = lay(k, SUN3, edge(.085 * smoothstep(-s, 2.46, 2.02) - a[:, 0], .006) * (p[:, 2] > 1.5) * (s < -1.95))
    for i in range(2):
        k = lay(k, SUN3, edge(.024 - np.abs(s + 1.93 - .12 * i + .5 * (p[:, 2] - 1.45)), .005) * edge(p[:, 2] - 1.39, .005) * edge(1.545 - .03 * i - p[:, 2], .005) * (a[:, 0] > .30))
    k = lay(k, '#ffe2ab', edge(-s - 2.50 - .35 * a[:, 0] + .10 * (p[:, 2] - 1.3), .006))
    k = lay(k, INK, edge(1 - np.linalg.norm((a - (.115, -2.545, 1.45)) / (.045, .055, .032), axis=1), .10))
    return np.where(h[:, None], k, c)


painted(skin, skin_paint)
m.add(skin)

# ---------------------------------------------------------------- the frill: a dish with the sun on it
FC, FN = V(0, -1.46, 1.95), unit(V(0, -.86, .51))
FU = np.cross(FN, V(1, 0, 0)) * -1
FU = FU if FU[2] > 0 else -FU
FR = 1.10


def frill_r(th):
    return FR * (1 - .24 * smoothstep(-np.sin(th), .25, .95))


def dish(r, th, h=0.0):
    """Point on the frill: r = 0..1 from the middle to the rim, h in front of it."""
    r, th, h = np.broadcast_arrays(np.asarray(r, float), np.asarray(th, float), np.asarray(h, float))
    R = frill_r(th) * r
    d = -.34 * r ** 2 + .10 * r ** 6
    return FC + np.outer((R * np.cos(th)).ravel(), V(1, 0, 0)) + np.outer((R * np.sin(th)).ravel(), FU) + np.outer((d + h).ravel(), FN)


def rays(r, th, n, r0, r1, w, off=0.0):
    """Distance inside a wreath of n rounded rays that run from r0 to r1."""
    a = (th / (2 * np.pi) * n + off) % 1 - .5
    x = a * 2 * np.pi / n * r                             # sideways, in units of the radius
    t = np.clip((r - r0) / (r1 - r0), 0, 1)
    half = w * (1 - .45 * t)
    tip = r1 - half
    return np.where(r < tip, half - np.abs(x), half - np.hypot(x, r - tip)) * (r > r0 - .02) + (r <= r0 - .02) * -1


def frill_paint(p, q):
    r, th, side = q[:, 0], np.arctan2(q[:, 2], q[:, 1]), q[:, 2] * 0
    front = ((p - FC) @ FN) > (-.34 * r ** 2 + .10 * r ** 6)
    n = len(p)
    c = ramp(r, (0, HIDE), (.7, '#a9612f'), (1, HIDE2))
    f = lay(c, COCOA, edge(.905 - r, .004))
    f = lay(f, SUN3, edge(rays(r, th, 16, .40, .87, .098), .004))
    f = lay(f, ramp(r, (.45, SUN3), (.62, SUN), (.86, SUN2)), edge(rays(r, th, 16, .40, .85, .078), .004))
    f = lay(f, RED, edge(rays(r, th, 16, .40, .66, .040, .5), .004))
    f = lay(f, RED, edge(.405 - r, .004))
    f = lay(f, SUN, edge(.016 - np.abs(r - .37), .004))
    f = lay(f, SUN, edge(.018 - np.abs(r - .945), .004))
    b = lay(c, COCOA, edge(.86 - r, .004))
    b = lay(b, SUN3, edge(rays(r, th, 12, .48, .81, .105), .004))
    b = lay(b, SUN, edge(rays(r, th, 12, .48, .78, .080), .004))
    b = lay(b, RED, edge(.50 - r, .004))
    b = lay(b, SUN, edge(.022 - np.abs(r - .43), .004))
    b = lay(b, SUN, edge(.018 - np.abs(r - .915), .004))
    return np.where(front[:, None], f, b)


nth = 96
th = np.linspace(0, 2 * np.pi, nth, endpoint=False)
T_ = .040
prof = [(r, T_) for r in (.02, .12, .24, .36, .48, .60, .72, .83, .92)] + [(.975, .034), (.995, .018), (1.0, 0), (.995, -.018), (.975, -.034)] + [(r, -T_) for r in (.92, .83, .72, .60, .48, .36, .24, .12, .02)]
P = np.array([dish(np.full(nth, r), th, h) for r, h in prof])
v = np.vstack([P.reshape(-1, 3), dish(0., 0., T_), dish(0., 0., -T_)])
k = len(prof)
f = grid(P, True) + [((j + 1) % nth, j, k * nth) for j in range(nth)] + [((k - 1) * nth + j, (k - 1) * nth + (j + 1) % nth, k * nth + 1) for j in range(nth)]
g = outward(Geo(v, f, sharp=180, mat='bone'))
Q = np.array([np.column_stack([np.full(nth, r), r * np.cos(th), r * np.sin(th)]) for r, _ in prof]).reshape(-1, 3)
g.p0 = np.vstack([Q, np.zeros((2, 3))])
m.add(painted(g, frill_paint), 'frill')


def rim_line(r, h, rad_, col, mat):
    e = dish(np.full(120, r), np.linspace(0, 2 * np.pi, 120, endpoint=False), h)
    c = e - e.mean(0)
    t = unit(np.roll(e, -1, 0) - np.roll(e, 1, 0))
    s = unit(np.cross(t, FN))
    a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    P = np.array([e + (s * math.cos(x) + FN * math.sin(x)) * rad_ for x in a]).transpose(1, 0, 2)
    f = [(i * 8 + j, ((i + 1) % 120) * 8 + j, ((i + 1) % 120) * 8 + (j + 1) % 8, i * 8 + (j + 1) % 8) for i in range(120) for j in range(8)]
    return outward(Geo(P.reshape(-1, 3), f, sharp=180)).paint(col).use(mat).surface('smooth')


m.add(rim_line(1.0, 0, .036, GOLD, 'metal'), 'frill')
RAYS = np.radians(np.linspace(-33, 213, 17))
for i, t in enumerate(RAYS):                                # the sun's rounded rays round the rim
    o = dish(1.0, t)[0]
    d = unit(math.cos(t) * V(1, 0, 0) + math.sin(t) * FU - FN * .10)
    big = i % 2 == 0
    L, w = (.300, .118) if big else (.200, .098)
    s = np.cross(d, FN)
    path = [o - d * .05, o + d * L * .5, o + d * L]
    a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    u = np.concatenate([np.linspace(0, .55, 4), .55 + .45 * np.sin(np.linspace(0, np.pi / 2, 6))[1:]])
    rows = []
    for x in u[:-1]:
        kx = (1 - .30 * x / .55) if x < .55 else .70 * math.sqrt(1 - ((x - .55) / .45) ** 2)
        rows.append(o + d * (-.05 + (L + .05) * x) + np.outer(np.cos(a), s) * w * kx + np.outer(np.sin(a), FN) * .062 * min(1, kx + .15))
    v = np.vstack(rows + [(o + d * L)[None]])
    kr = len(rows)
    f = grid(np.array(rows), True) + [((kr - 1) * 16 + j, (kr - 1) * 16 + (j + 1) % 16, kr * 16) for j in range(16)]
    g = outward(Geo(v, f, sharp=180, mat='bone'))
    g.p0 = np.column_stack([np.append(np.repeat(u[:-1], 16), 1), np.zeros((len(v), 2))])
    m.add(painted(g, (lambda p, q: ramp(q[:, 0], (0, SUN3), (.45, SUN), (1, SUN2))) if big else (lambda p, q: ramp(q[:, 0], (0, HIDE3), (.4, HIDE), (1, HIDE2)))), 'frill')

# ---------------------------------------------------------------- horns with gold caps
horn_c = lambda p, q: ramp(q[:, 2], (0, '#7a4423'), (.22, '#c98d54'), (.6, '#f6dcaa'), (1, IVORY))


def king_horn(path, r, cap=.62, mirror=False, up=(1, 0, 0)):
    c, rr = spline(path, 10), pchip(np.linspace(0, 1, len(r)), np.array(r, float), np.linspace(0, 1, (len(path) - 1) * 10 + 1))
    t = np.linspace(0, 1, len(c))
    m.add(painted(tube(c, rr, 24, 1, up=up, sharp=180), lambda p, q: horn_c(p, np.column_stack([q[:, :2], q[:, 2] / q[:, 2].max()])), 'bone'), 'head', mirror=mirror)
    k = t >= cap
    cr = np.maximum(rr[k] * 1.10 + .008, 0)
    cr[-1] = 0
    m.add(tube(c[k], cr, 24, 1, up=up, sharp=180).paint(GOLD).use('metal').surface('smooth'), 'head', mirror=mirror)
    for x, kk in ((cap, .22), (cap - .10, .14), (.07, .20)):
        i = int(np.argmin(np.abs(t - x)))
        d = c[min(i + 1, len(c) - 1)] - c[i - 1]
        m.add(ring(rr[i] * 1.04, rr[i] * kk, 30, 10, sharp=180).aim(c[i], d).paint(GOLD).use('metal').surface('smooth'), 'head', mirror=mirror)


king_horn([(.31, -1.95, 1.90), (.40, -2.12, 2.16), (.52, -2.48, 2.42), (.58, -2.92, 2.55), (.56, -3.34, 2.62)], [.150, .132, .105, .068, 0], mirror=True)
king_horn([(0, -2.38, 1.60), (0, -2.47, 1.78), (0, -2.60, 1.95), (0, -2.78, 2.08)], [.115, .095, .062, 0], cap=.60)
for i, (x, y, z) in enumerate(((.60, -1.62, 1.34),)):        # cheek points
    d = unit(V(.90, .25, -.28))
    m.add(painted(horn([(x - .05, y, z + .02), (x + .09, y + .03, z - .02), (x + .20, y + .08, z - .07)], [.095, .075, 0], 18, 5), horn_c, 'bone'), 'head', mirror=True)

# ---------------------------------------------------------------- jaw, eyes
jaw = Body(Limb([(0, -1.66, 1.215), (0, -2.05, 1.145), (0, -2.38, 1.065), (0, -2.58, 1.035)], [(.36, .085, .14), (.29, .080, .12), (.18, .070, .085), (.090, .050, .05)], k=.05, bones=['jaw']))
m.add(painted(jaw.mesh(.036, relax=30), lambda p, q: lay(lay(np.tile(rgb(SAND), (len(p), 1)), SAND2, smoothstep(-p[:, 2], -1.15, -.95)), '#8f2430', edge(p[:, 2] - pchip(np.array([1.66, 2.05, 2.38, 2.62]), np.array([1.262, 1.188, 1.100, 1.058]), -p[:, 1]), .004))))


def eye_paint(p, q):
    d = unit(q)
    a = np.degrees(np.arccos(np.clip(-d[:, 1], -1, 1)))
    x, z = d[:, 0], d[:, 2]
    c = np.tile(rgb('#fff4dc'), (len(p), 1))
    c = lay(c, '#6b2408', edge((54 - a) * rad(1) * ER, .003))
    c = lay(c, ramp((z + .6) / 1.2, (0, SUN2), (.5, SUN), (1, '#d9600f')), edge((49 - a) * rad(1) * ER, .003))
    c = lay(c, INK, edge(1 - np.hypot(x / .38, z / .38), .04))
    for cx, cz, r in ((-.24, .15, .15), (.17, -.22, .08)):
        c = lay(c, '#ffffff', edge(1 - np.hypot(x - cx, z - cz) / r, .06))
    return c


SX = unit(np.cross((0, 0, 1), ED))
EU = np.cross(ED, SX)
eb = ball(ER, 40, 24)
eb.v = eb.v[:, [0, 2, 1]] * (1, -1, 1)
eb.p0 = eb.v.copy()
m.add(painted(eb, eye_paint, 'gem').aim(EYE, EU, ED), 'head', mirror=True)


def lid(R, a0, a1, col, tilt, thick=.020):
    """Half a hollow ball over the eye, from angle a0 (its rolled edge) round to a1."""
    b = np.radians(np.linspace(-86, 86, 25))
    s_ = 1 if a1 > a0 else -1
    rows = []
    for al, r in [(a0 + 6 * s_, R - .002), (a0 + s_, R - .001), (a0 - s_, R + thick * .45), (a0 + 1.5 * s_, R + thick * .9), (a0 + 7 * s_, R + thick), *[(x, R + thick) for x in np.linspace(a0 + 18 * s_, a1, 12)]]:
        al = math.radians(al)
        rows.append(np.stack([np.sin(b) * r, -np.cos(b) * math.cos(al) * r, np.cos(b) * math.sin(al) * r], 1))
    P = np.array(rows)
    g = Geo(P.reshape(-1, 3), grid(P), sharp=180)
    if (g.normals() * g.v).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col).rot(0, tilt, 0).surface('smooth').aim(EYE, EU, ED)


m.add(lid(ER * 1.03, 22, 176, HIDE3, 10), 'lid.L', mirror=True)
m.add(lid(ER * 1.02, -38, -176, HIDE3, 0, .014), 'head', mirror=True)

# ---------------------------------------------------------------- saddle cloth: woven, with a sun in the middle of the back
CY, CL, CA = .30, .66, 86.0                                 # middle, half length, how far it hangs (degrees)
ax_z = 1.38
na, ny = 57, 33


def drape(a, y, h):
    """The cloth lies on the body along rays from its axis. a in degrees across the back."""
    a, y, h = (np.asarray(x, float).ravel() for x in np.broadcast_arrays(a, y, h))
    d = np.stack([np.sin(np.radians(a)), 0 * a, np.cos(np.radians(a))], 1)
    o = np.stack([0 * a, y, np.full(len(a), ax_z)], 1)
    r = np.zeros(len(a))
    trunk = Body(torso, rump, neck, tl)
    for _ in range(50):
        r = np.clip(r - trunk.big(o + d * r[:, None]) * .8, 0, None)
    r = r + h + .05 * smoothstep(np.abs(a), 55, 90)          # hangs a little free at the hem
    return o + d * r[:, None]


A_, Y_ = np.meshgrid(np.linspace(-CA, CA, na), np.linspace(-CL, CL, ny))
half = lambda a: CL * (1 - .10 * smoothstep(np.abs(a), 40, 88))
Yy = CY + Y_ / CL * half(A_)
top = drape(A_, Yy, .050).reshape(ny, na, 3)
low = drape(A_, Yy, .012).reshape(ny, na, 3)
N_ = na * ny
f = grid(top) + [tuple(i + N_ for i in q[::-1]) for q in grid(low)]
idx = np.arange(N_).reshape(ny, na)
loop = np.concatenate([idx[0, :-1], idx[:-1, -1], idx[-1, :0:-1], idx[:0:-1, 0]])
f += [(loop[i], loop[(i + 1) % len(loop)], loop[(i + 1) % len(loop)] + N_, loop[i] + N_)[::-1] for i in range(len(loop))]
g = outward(Geo(np.vstack([top.reshape(-1, 3), low.reshape(-1, 3)]), f, sharp=50, mat='cloth'))
uv = np.column_stack([A_.ravel() / CA, Y_.ravel() / CL, 0 * A_.ravel()])
g.p0 = np.vstack([uv, uv])


def cloth_paint(p, q):
    u, w = q[:, 0], q[:, 1]
    x, y = u * 1.32, w * CL                                  # about metres
    c = np.tile(rgb(RED), (len(p), 1))
    dx, dy = 1.32 - np.abs(x), CL - np.abs(y)
    d = np.minimum(dx, dy)
    c = lay(c, RED2, edge(.235 - d, .004))
    along = np.where(dx < dy, y, x)
    c = lay(c, SUN, edge(.030 - np.abs(d - .135 - .040 * zig(along / .165)), .004))
    c = lay(c, IVORY, edge(.012 - np.abs(d - .235), .004))
    c = lay(c, GOLD, edge(.052 - d, .004))
    r, th = np.hypot(x, y) / .42, np.arctan2(y, x)
    c = lay(c, SUN3, edge(rays(r, th, 12, .50, 1.0, .125) * .42, .004))
    c = lay(c, SUN, edge(rays(r, th, 12, .50, .95, .095) * .42, .004))
    c = lay(c, RED2, edge((.56 - r) * .42, .004))
    c = lay(c, SUN2, edge((.48 - r) * .42, .004))
    c = lay(c, SUN3, edge((.045 - np.abs(r - .30)) * .42, .004))
    for sx in (-1, 1):                                       # two woven diamonds down each flank
        for x0, k in ((.68, .17), (.95, .11)):
            e = k - np.abs(x * sx - x0) - np.abs(y) * .62
            c = lay(c, IVORY, edge(e, .004)); c = lay(c, RED2, edge(e - .035, .004)); c = lay(c, SUN, edge(e - .075, .004))
    return c


g.w = Body(torso, rump).weights(g.v, .12)
m.add(painted(g, cloth_paint))
for sx in (1, -1):                                           # a row of gold drops along the hem
    for i in range(7):
        y = np.array(-.84 + .28 * i)
        c = drape(np.array(sx * (CA - .3)), CY + y * half(np.array(CA)), .030)[0]
        b = lathe([(0, .03), (.030, .02), (.034, -.01), (.052, -.075), (.044, -.125), (0, -.150)], 16, 3, sharp=180).move(*(c + V(sx * .008, 0, -.018)))
        b.w = Body(torso, rump).weights(np.array([c]), .12)
        b.w = ('fixed', b.w[1], np.repeat(b.w[2], len(b.v), 0))
        m.add(b.paint(GOLD).use('metal').surface('smooth'))


def strap(p, q):
    x = np.abs(q[:, 1])
    c = lay(np.tile(rgb(RED), (len(p), 1)), IVORY, edge(.09 - np.abs(q[:, 1] - zig(q[:, 0] / (2 * np.pi), 22) * .15), .015))
    return lay(c, GOLD, edge(x - .37, .012))


collar = band(Body(torso, neck), neck, .30, .16, .035, 84)
m.add(painted(collar, strap, 'cloth'))
c, nr = body.cast(V(0, -2.0, 1.02), V(0, 1, .08))
c, nr = c[0] + nr[0] * .035, nr[0]
m.add(lathe([(0, -.03), (.150, -.03), (.165, .015), (.150, .045), (.118, .050)], 44, sharp=180).aim(c, nr).paint(GOLD).use('metal').surface('smooth'), 'chest')
m.add(ball((.120, .120, .065), 36, 16).aim(c + nr * .035, nr).paint(SUN3).tint(SUN2, lambda v, n: smoothstep(n[:, 2], -.2, 1)).use('gem').surface('smooth'), 'chest')

# ---------------------------------------------------------------- hooves
for bone, x, y in (('hand.L', .80, -.78), ('foot.L', .78, 1.03)):
    for a in (-46, 0, 46):
        d = V(math.sin(rad(a)), -math.cos(rad(a)), 0)
        g = ball((.100, .080, .085), 22, 13).aim(V(x, y, .085) + d * (.225, .235, 0), (0, 0, 1), d)
        m.add(painted(g, lambda p, q: ramp(-q[:, 1], (-.06, '#a8713c'), (.02, '#f6d9a4'), (.08, IVORY)), 'bone'), bone, mirror=True)
if DRAFT:
    print('triangles', {k: sum(sum(len(q) - 2 for q in g.f) for g in m.parts if g.w[1][0].startswith(k)) for k in ('chest', 'hips', 'frill', 'head', 'hand', 'foot')}, 'all', sum(sum(len(q) - 2 for q in g.f) for g in m.parts))

# ================================================================ effects
FIRE, HOT, LIGHT = '#ff8a24', '#ffd45e', '#fff8e0'
ROOT = lambda n, h, par='root': m.bone(n, tuple(h), tuple(V(*h) + V(0, 0, .1)), par)
for i in range(8):
    ROOT(f'fx_ray{i}', FC + FN * .1, 'frill')
ROOT('fx_halo', FC + FN * .1, 'frill')
for n in ('fx_comet', 'fx_comet2', 'fx_tail'):
    ROOT(n, (0, -.4, 1.4))
for n in ('fx_star', 'fx_ring1', 'fx_ring2', 'fx_burst', 'fx_ground'):
    ROOT(n, (0, -4.3, 1.6))
for i in range(6):
    ROOT(f'fx_step{i}', (0, 0, .03))
SC, SN = V(0, -2.05, 2.05), unit(V(0, -.50, .86))            # the turning sun of light; it leans so that both sides of the ring see it
for n in ('fx_sun', 'fx_sun2', 'fx_sunrim'):
    ROOT(n, SC)
for n in ('fx_block', 'fx_blockring', 'fx_plant'):
    ROOT(n, (0, -3.2, 1.6))

LEGS = [('FL', ('arm1.L', 'arm2.L', 'hand.L')), ('FR', ('arm1.R', 'arm2.R', 'hand.R')), ('HL', ('leg1.L', 'leg2.L', 'foot.L')), ('HR', ('leg1.R', 'leg2.R', 'foot.R'))]
mo = Motion(m, {}, legs=[('foot' + n, b) for n, b in LEGS], chains=[(tail, 4.0, 2.4, .6)])
CB = V(0, .1, 1.4)


class Keys(dict):
    def at(s, f, **k):
        for n, x in k.items():
            s.setdefault(f, {})[n.replace('__', '.')] = x

    def body(s, f, x=0, y=0, z=0, pitch=0, roll=0, yaw=0, **k):
        """Move the whole trunk: it turns about its own middle."""
        h = m.bones['hips'][0]
        s.at(f, hips=dict(loc=tuple(rotm(pitch, roll, yaw) @ (h - CB) + CB + V(x, y, z) - h), rot=(pitch, roll, yaw)), **k)

    def plant(s, f, leg, y=0, z=0, x=0, pitch=0):
        sg = 1 if leg[1] == 'L' else -1
        s.at(f, **{'foot' + leg: dict(loc=(x * sg, y, z), rot=(pitch, 0, 0))})

    def tail(s, f, *a, z=0):
        for b, x in zip(tail, a):
            s.at(f, **{b: (x, 0, z)})


def lids(a):
    e = Matrix.Rotation(rad(a), 3, Vector(-SX)).to_euler('XYZ')
    return both('lid', *(math.degrees(q) for q in e))


# ================================================================ idle: slow breath, the head swings like a pendulum
def idle(f):
    w = 2 * math.pi * f / 90
    o = {'hips': dict(loc=(0, 0, .018 * math.sin(2 * w))), 'chest': (1.0 * math.sin(2 * w - .5), 0, 0), 'neck': (1.8 * math.sin(2 * w - 1), 0, 3 * math.sin(w)),
         'head': (-1.8 * math.sin(2 * w - 1.4), 3 * math.sin(w - .5), 4 * math.sin(w - .3)), 'jaw': (1.2 * math.sin(2 * w), 0, 0), 'frill': (1.6 * math.sin(2 * w - 1.8), 0, 0)}
    for i, b in enumerate(tail):
        o[b] = (1.5 * math.sin(2 * w - .5 * i), 0, 6 * math.sin(w - .45 * i))
    return o


K = Keys()
for f, a in ((22, 0), (27, 66), (29, 66), (35, 0), (64, 0), (68, 66), (69, 66), (74, 0)):
    K.setdefault(f, {}).update(lids(a))
IDLE = mo.clip('idle', 90, K, live=idle, loop=True)

# ================================================================ attack: the sun fills, he scrapes, he comes
K = Keys()
L, HITF = 76, 38
K.body(8, 0, .10, .02, -3); K.at(8, neck=(-8, 0, 0), head=(-12, 0, 0), frill=(-4, 0, 0), jaw=(8, 0, 0))
for f, y in ((13, .20), (18, .26), (23, .38)):
    K.body(f, 0, y, -.08 - .04 * (f > 20), 4)
K.at(14, neck=(8, 0, 4), head=(12, 3, 4), frill=(4, 0, 0), jaw=(0, 0, 0)); K.at(23, neck=(14, 0, 0), head=(16, 0, 0), frill=(6, 0, 0))
K.plant(8, 'FR'); K.plant(10, 'FR', -.12, .20, pitch=-12); K.plant(12, 'FR', -.10, 0); K.plant(15, 'FR', .30, 0, pitch=14); K.plant(17, 'FR', -.10, .20, pitch=-12); K.plant(19, 'FR', -.10, 0); K.plant(22, 'FR', .28, 0, pitch=14)
# two great bounds
K.body(27, 0, -.15, .16, -7); K.body(31, 0, -.85, -.04, 7); K.body(34, 0, -1.35, .16, -5); K.body(HITF, 0, -1.85, .02, -3); K.body(46, 0, -1.88, -.02, -2)
for q, d in (('FL', 0), ('FR', 1)):
    K.plant(23 + 0 * d, q, K.get(22, {}).get('footFR', dict(loc=(0, 0, 0)))['loc'][1] if q == 'FR' else 0, 0)
    K.plant(26 + d, q, -.45, .42, pitch=-20); K.plant(29 + d, q, -1.05, 0); K.plant(31 + d, q, -1.05, 0); K.plant(34, q, -1.65, .36, pitch=-18); K.plant(37, q, -2.05, 0); K.plant(48 + 3 * d, q, -2.05, 0)
for q, d in (('HL', 0), ('HR', 1)):
    K.plant(24, q); K.plant(26 + d, q, .05, 0, pitch=20); K.plant(29 + d, q, -.50, .34, pitch=24); K.plant(32, q, -.95, 0); K.plant(33 + d, q, -.95, 0, pitch=16); K.plant(36, q, -1.35, .28, pitch=20); K.plant(39, q, -1.62, 0); K.plant(51 - 3 * d, q, -1.62, 0)
K.at(30, neck=(18, 0, 0), head=(18, 0, 0)); K.at(35, neck=(20, 0, 0), head=(20, 0, 0), jaw=(0, 0, 0), frill=(4, 0, 0))
K.at(36, neck=(18, 0, 0), head=(17, 0, 0))
K.at(HITF, neck=(4, 0, 0), head=(-4, 0, 0), frill=(-4, 0, 0), jaw=(16, 0, 0)); K.at(41, neck=(-13, 0, 0), head=(-19, 0, 0)); K.at(47, neck=(-10, 0, 0), head=(-16, 0, 0), jaw=(14, 0, 0)); K.at(54, neck=(-2, 0, 0), head=(-4, 0, 0), frill=(0, 0, 0), jaw=(0, 0, 0))
K.tail(8, -4, -3, 0, 2, 3, 4); K.tail(23, 10, 8, 6, 5, 4, 3); K.tail(31, 14, 10, 6, 4, 2, 0); K.tail(HITF, -8, -6, -2, 0, 4, 6); K.tail(48, 4, 3, 2, 0, 0, 0)
# back to his place, a step at a time
for (f, y) in ((54, -1.35), (61, -.60), (68, -.02)):
    K.body(f, 0, y, .02 if f < 68 else -.03, 1)
for q, y0, f0 in (('FL', -2.05, 48), ('HR', -1.62, 48), ('FR', -2.05, 51), ('HL', -1.62, 51)):
    K.plant(f0 + 4, q, y0 * .78, .15, pitch=10); K.plant(f0 + 7, q, y0 * .52, 0); K.plant(f0 + 10, q, y0 * .52, 0); K.plant(f0 + 14, q, y0 * .22, .15, pitch=10); K.plant(f0 + 18, q, 0, 0)
for f, a in ((10, 0), (16, 20), (35, 26), (46, 26), (54, 0), (62, 0), (65, 66), (69, 0)):
    K.setdefault(f, {}).update(lids(a))
WORLD = mo.clip('attack', L, K, hit=HITF)
go = lambda b, p, f: WORLD[min(max(int(f), 0), L)][b][0] @ (V(*p) - m.bones[b][0]) + WORLD[min(max(int(f), 0), L)][b][1]
TIP = V(0, -3.34, 2.62)
HIT = go('head', TIP, HITF)
print('horns at the blow', np.round(HIT, 2), 'before', [tuple(np.round(go('head', TIP, f)[1:], 2)) for f in (30, 34, 36, 37)])
HIT = V(0, HIT[1] + .35, 1.75)


def anchor(name, p):
    m.bones[name] = (V(*p), V(*p) + V(0, 0, .1), m.bones[name][2])


for n in ('fx_star', 'fx_ring1', 'fx_ring2', 'fx_burst'):
    anchor(n, HIT)
anchor('fx_ground', (0, HIT[1], .05))


def petal(r0, r1, w, n=12):
    """One rounded ray in the plane of x and z, along +z: (points, faces, along, across)."""
    t = np.concatenate([np.linspace(0, .7, 5), .7 + .3 * np.sin(np.linspace(0, np.pi / 2, 7))[1:]])
    k = np.where(t < .7, .55 + .45 * np.sin(np.pi / 2 * t / .7), np.sqrt(np.clip(1 - ((t - .7) / .3) ** 2, 0, 1)))
    P = np.stack([np.stack([x * w * k, 0 * t, r0 + (r1 - r0) * t], 1) for x in (-1, -.55, .55, 1)])
    return P, t


def ray_geo(r0, r1, w, rot_, col=FIRE, mid=LIGHT, al=1.0):
    P, t = petal(r0, r1, w)
    n = len(t)
    g = fxgeo(P.reshape(-1, 3), grid(P), [col] * n + [HOT] * n * 2 + [col] * n, np.concatenate([.75 + 0 * t, 1 + 0 * t, 1 + 0 * t, .75 + 0 * t]) * al)
    P2, _ = petal(r0 + (r1 - r0) * .10, r1 - (r1 - r0) * .14, w * .45)
    g = g + fxgeo(P2.reshape(-1, 3) - (0, .012, 0), grid(P2), mid, al)
    return g.rot(0, rot_, 0)


# each painted ray of the frill has a twin of light that lies just over it
for i in range(8):
    for sg in (1, -1):
        t = rad(-78.75 + 22.5 * i)
        t = t if sg > 0 else math.pi - t
        u = np.concatenate([np.linspace(.42, .74, 7), .74 + .11 * np.sin(np.linspace(0, np.pi / 2, 7))[1:]])
        hw = np.where(u < .77, .082 * (1 - .45 * (u - .40) / .45), 0)
        hw = np.maximum(hw, .046 * np.sqrt(np.clip(1 - ((u - .765) / .088).clip(0) ** 2, 0, 1)) * (u >= .74))
        P = np.stack([dish(u, t + x * hw / u, .075) for x in (-1, -.5, .5, 1)])
        nn = len(u)
        m.add(fxgeo(P.reshape(-1, 3), grid(P), [HOT] * nn + [LIGHT] * 2 * nn + [HOT] * nn, np.concatenate([.5 + 0 * u, 1 + 0 * u, 1 + 0 * u, .5 + 0 * u])), f'fx_ray{i}')
a = np.linspace(0, 2 * np.pi, 96, endpoint=False)
P = np.stack([dish(np.full(96, r_), a, .09) for r_ in (.89, .925, .965, 1.0)])
m.add(fxgeo(P.reshape(-1, 3), grid(P, True), [FIRE] * 96 + [LIGHT] * 192 + [FIRE] * 96, np.repeat([0, 1, 1, .2], 96)), 'fx_halo')

# the comet: bands of light that part at his horns and close behind him
mixed = '#ffb347'
A0 = V(0, -3.85, 1.42)
for ring_, (n0, R, Ln, w, al) in enumerate(((8, 1.62, 5.2, .40, .80), (6, 1.98, 6.0, .20, .85))):
    for j in range(n0):
        ph = rad(-24 + 62 * (j // 2) / (n0 // 2 - 1))      # they part to both sides, so that he stays in sight
        ph = ph if j % 2 else math.pi - ph
        u, tw = np.linspace(0, 1, 22), .30 if j % 2 else -.30
        Ru = R * np.sin(np.pi * np.clip(u * .80, 0, 1)) ** .62
        p = np.stack([Ru * np.cos(ph + tw * u), Ln * u ** 1.25, Ru * np.sin(ph + tw * u) * .92], 1) + A0
        p[:, 2] = np.maximum(p[:, 2], .06)
        nrm = unit(np.stack([np.cos(ph + tw * u), 0 * u - .1, np.sin(ph + tw * u)], 1))
        S_ = unit(np.cross(np.gradient(p, axis=0), nrm))
        k = np.sin(np.pi * np.clip(u * .96 + .02, 0, 1)) ** .8 * w * (.55 + .8 * u)
        P = np.stack([p + S_ * (k * x)[:, None] for x in (-1, -.4, .4, 1)])
        fade = al * np.clip(1.25 - 1.15 * u, 0, 1)
        m.add(fxgeo(P.reshape(-1, 3), grid(P), [FIRE] * 22 + [mixed] * 44 + [FIRE] * 22, np.concatenate([0 * u, fade, fade, 0 * u])), 'fx_comet' if ring_ == 0 else 'fx_comet2')
for j, (R, y, al) in enumerate(((.55, -3.50, .95), (1.0, -3.05, .7))):   # bow waves before the horns
    m.add(hoop(R, .20, FIRE, LIGHT, al, 56).rot(90, 0, 0).move(0, y, 1.5), 'fx_comet')

tilt = lambda g: g.aim((0, 0, 0), (0, .95, .32), (0, -.32, .95))
m.add(tilt(star(1.75, .30, 4, 45, '#ffffff', FIRE)).move(*HIT), 'fx_star')
m.add(tilt(star(1.25, .32, 4, 0, '#ffffff', HOT)).move(*(HIT + V(0, -.02, .02))), 'fx_star')
for n, R, w, c in (('fx_ring1', 1.15, .26, FIRE), ('fx_ring2', 1.85, .15, HOT)):
    m.add(tilt(hoop(R, w, c, LIGHT, 1, 84).rot(90, 0, 0)).move(*HIT), n)
for j in range(14):
    g = ray_geo(.62, 1.62 if j % 2 == 0 else 1.28, .125 if j % 2 == 0 else .095, 360 / 14 * j, FIRE if j % 2 == 0 else '#e8452a')
    m.add(tilt(g).move(*HIT), 'fx_burst')
m.add(hoop(1.9, .26, FIRE, HOT, .95, 84).move(0, HIT[1], .05), 'fx_ground')


def curls(name, c, R, n=6, col=FIRE, w=.15, up=.55, turn=1.15, al=.95):
    for j in range(n):
        a = 2 * math.pi * j / n + .3 + np.linspace(0, turn, 9)
        q = R * (.55 + .75 * np.linspace(0, 1, 9) ** 1.2)
        P = np.stack([q * np.cos(a), q * np.sin(a), .04 + R * up * np.linspace(0, 1, 9) ** 2], 1) + V(*c)
        m.add(ribbon(P, R * w, (0, 0, 1), col, LIGHT, al, (.25, 1), 3), name)


curls('fx_ground', (0, HIT[1], 0), 1.35, 8, FIRE, .16, .55, .6)
for i in range(6):
    curls(f'fx_step{i}', (0, 0, 0), .55, 6, '#e8b679', .16, .5)
fx = [dict(bone=f'fx_ray{i}', start=2 + int(2.5 * i), peak=5 + int(2.5 * i), hold=44, end=51) for i in range(8)]
follow = lambda f: tuple(go('chest', (0, -.4, 1.4), f) - V(0, -.4, 1.4) + V(0, 0, .0))
fx += [dict(bone='fx_halo', start=21, peak=25, hold=44, end=51), dict(bone='fx_comet', start=24, peak=30, hold=37, end=43, loc=follow), dict(bone='fx_comet2', start=26, peak=32, hold=36, end=42, loc=follow)]
steps = [(12, 'FR'), (19, 'FR'), (24, 'HL'), (30, 'FL'), (33, 'HR'), (37, 'FR')]
for i, (f, lg) in enumerate(steps):
    p0 = WORLD[f][dict(LEGS)[lg][2]][1]
    fx.append(dict(bone=f'fx_step{i}', start=f - 1, peak=f + 3, hold=f + 4, end=f + 9, loc=(p0[0], p0[1], 0)))
fx += [dict(bone='fx_star', start=HITF - 2, peak=HITF, hold=HITF + 2, end=HITF + 7, scale=1.1), dict(bone='fx_ring1', start=HITF - 1, peak=HITF + 4, hold=HITF + 5, end=HITF + 11, scale=1.15),
       dict(bone='fx_ring2', start=HITF, peak=HITF + 6, hold=HITF + 7, end=HITF + 14, scale=1.15), dict(bone='fx_burst', start=HITF - 1, peak=HITF + 4, hold=HITF + 7, end=HITF + 13, scale=1.15),
       dict(bone='fx_ground', start=HITF - 1, peak=HITF + 5, hold=HITF + 7, end=HITF + 13)]
mo.clip('attack', L, K, fx=fx, hit=HITF)

# ================================================================ defend: he plants the frill, and the sun turns before it
K = Keys()
SHUT, OPEN = 14, 50
K.body(6, 0, .12, .10, -8); K.at(6, neck=(-12, 0, 0), head=(-12, 0, 0), jaw=(14, 0, 0), frill=(-5, 0, 0))
for q in ('FL', 'FR'):
    K.plant(3, q); K.plant(7, q, -.10, .26, .04, -16); K.plant(11, q, -.22, 0, .14); K.plant(OPEN + 2, q, -.22, 0, .14); K.plant(OPEN + 6, q, -.10, .14, .06, 8); K.plant(OPEN + 10, q)
for q in ('HL', 'HR'):
    K.plant(6, q); K.plant(9, q, .08, .08, .04); K.plant(12, q, .14, 0, .08); K.plant(OPEN + 5, q, .14, 0, .08); K.plant(OPEN + 9, q, .06, .10, .04); K.plant(OPEN + 13, q)
K.body(12, 0, 0, -.30, 6)
for f, y, z in ((15, .02, -.26), (25, .02, -.27), (28, .22, -.30), (36, .05, -.26), (OPEN, .02, -.27)):
    K.body(f, 0, y, z, 5)
for f in (12, OPEN):
    K.at(f, neck=(6, 0, 0), head=(14, 0, 0), jaw=(0, 0, 0), frill=(5, 0, 0))
K.at(28, head=(9, 0, 0), frill=(-3, 0, 0)); K.at(34, head=(15, 0, 0), frill=(6, 0, 0))
K.tail(6, 6, 5, 3, 2, 0, 0); K.tail(12, -8, -5, 0, 4, 6, 6); K.tail(OPEN, -8, -5, 0, 4, 6, 6)
K.body(OPEN + 8, 0, 0, .04, -3); K.at(OPEN + 8, neck=(-7, 0, 0), head=(-9, 0, 0), jaw=(8, 0, 0), frill=(0, 0, 0)); K.body(OPEN + 14, 0, 0, -.02, 0)
for f, a in ((6, 0), (12, 30), (26, 30), (28, 58), (34, 30), (OPEN, 30), (OPEN + 8, 0)):
    K.setdefault(f, {}).update(lids(a))
face = lambda g: g.aim(SC, np.cross(V(1, 0, 0), SN) * (1 if np.cross(V(1, 0, 0), SN)[2] > 0 else -1), SN)
for j in range(12):
    m.add(face(ray_geo(1.31, 2.02, .200, 30 * j)), 'fx_sun')
    m.add(face(ray_geo(1.31, 1.66, .125, 30 * j + 15, '#e8452a')), 'fx_sun2')
m.add(face(hoop(1.27, .13, FIRE, LIGHT, 1, 96).rot(90, 0, 0)), 'fx_sunrim')
a = np.linspace(0, 2 * np.pi, 96, endpoint=False)
P = np.stack([np.stack([q * np.cos(a), 0 * a + .03, q * np.sin(a)], 1) for q in (1.22, 2.12)])
m.add(face(fxgeo(P.reshape(-1, 3), grid(P, True), [FIRE] * 192, np.repeat([.42, .10], 96))), 'fx_sunrim')
m.add(face(hoop(2.16, .10, HOT, LIGHT, .95, 96).rot(90, 0, 0)), 'fx_sunrim')
BL = V(0, -3.05, 1.95)
anchor('fx_block', BL); anchor('fx_blockring', BL); anchor('fx_plant', (0, -.95, .04))
m.add(tilt(star(1.45, .24, 4, 45, '#ffffff', FIRE)).move(*BL), 'fx_block')
m.add(tilt(star(1.0, .24, 4, 0, '#ffffff', HOT)).move(*(BL + V(0, -.02, .02))), 'fx_block')
m.add(tilt(hoop(1.05, .18, HOT, '#ffffff', 1, 64).rot(90, 0, 0)).move(*BL), 'fx_blockring')
curls('fx_plant', (0, -.95, 0), 1.25, 9, '#e8b679', .13, .35, .6)


def turning(k):
    """The sun turns about its own middle, faster just after the blow."""
    def fn(f):
        a = k * (f - 10) + k * 9 * float(smoothstep(f, 27, 40))
        return mo.euler(np.array(Matrix.Rotation(rad(a), 3, Vector(SN))))
    return fn


back = lambda f: (0, .15 * math.exp(-(f - 28) * .25) * float(f >= 28) , 0)
fx = [dict(bone=f'fx_ray{i}', start=9 + i // 2, peak=12 + i // 2, hold=OPEN - 4, end=OPEN + 3) for i in range(8)]
fx += [dict(bone='fx_halo', start=12, peak=16, hold=OPEN - 4, end=OPEN + 3), dict(bone='fx_plant', start=10, peak=15, hold=16, end=23),
       dict(bone='fx_sunrim', start=11, peak=16, hold=OPEN - 3, end=OPEN + 4, loc=back), dict(bone='fx_sun', start=12, peak=18, hold=OPEN - 4, end=OPEN + 3, rot=turning(3.2), loc=back),
       dict(bone='fx_sun2', start=13, peak=19, hold=OPEN - 5, end=OPEN + 2, rot=turning(3.2), loc=back),
       dict(bone='fx_block', start=26, peak=28, hold=30, end=35), dict(bone='fx_blockring', start=27, peak=32, hold=32, end=38, scale=1.35)]
mo.clip('defend', 70, K, fx=fx, guard=(SHUT, OPEN - 2))

# ================================================================ summon: he bows, the sun climbs his frill ray by ray, he rears and the ground answers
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


K = Keys()
SL, DOWN = 65, 41
for f, z in ((0, -.30), (10, -.32), (19, -.26)):
    K.body(f, 0, .06, z, 7)
for f in (0, 19):
    K.at(f, neck=(12, 0, 0), head=(20, 0, 0), jaw=(0, 0, 0), frill=(7, 0, 0))
    K.setdefault(f, {}).update(lids(66 if f == 0 else 30))
    K.tail(f, -8, -5, 0, 4, 6, 6)
# up on the hind legs
K.body(27, 0, .26, .22, -15); K.body(33, 0, .34, .40, -24); K.body(36, 0, .32, .38, -23); K.body(DOWN, 0, -.04, -.16, 6); K.body(47, 0, -.02, -.12, 4); K.body(57, 0, 0, .01, 0)
K.at(27, neck=(-6, 0, 0), head=(-4, 0, 0), frill=(-4, 0, 0)); K.at(34, neck=(-4, 0, 0), head=(-6, 5, 5), frill=(-6, 0, 0), jaw=(26, 0, 0)); K.at(37, neck=(0, 0, 0), head=(0, 0, 0), jaw=(22, 0, 0))
K.at(DOWN, neck=(10, 0, 0), head=(10, 0, 0), frill=(6, 0, 0), jaw=(4, 0, 0)); K.at(47, neck=(8, 0, 0), head=(8, 0, 0), frill=(-2, 0, 0), jaw=(0, 0, 0)); K.at(59, neck=(0, 0, 0), head=(0, 0, 0), frill=(0, 0, 0))
K.tail(33, -12, -10, -4, 2, 6, 8); K.tail(DOWN, 10, 8, 5, 2, 0, -2); K.tail(50, 3, 2, 0, 0, 0, 0)
for q, d in (('FL', 0), ('FR', 2)):
    K.plant(0, q); K.plant(21 + d, q); K.plant(29 + d, q, -.30, .95, .02, -34); K.plant(35, q, -.42, 1.12 - .12 * d, .02, -38); K.plant(DOWN, q, -.16, 0, .08); K.plant(50 + 2 * d, q, -.16, 0, .08); K.plant(54 + 2 * d, q, -.06, .12, .03, 8); K.plant(58 + 2 * d, q)
for q in ('HL', 'HR'):
    K.plant(0, q); K.plant(SL, q)
for f, a in ((26, 6), (34, 22), (DOWN, 26), (52, 22), (60, 0)):
    K.setdefault(f, {}).update(lids(a))
WS = mo.clip('summon', SL, K)
fy = float(np.mean([WS[DOWN][b][1][1] for b in ('hand.L', 'hand.R')]))
print('summon: fore feet land at', round(fy, 2), 'highest', round(float(WS[35]['hand.L'][1][2]), 2))
gl = (0, fy - m.bones['fx_ground'][0][1], 0)
fx = [dict(bone=f'fx_ray{i}', start=3 + int(2.2 * i), peak=6 + int(2.2 * i), hold=50, end=59) for i in range(8)]
fx += [dict(bone='fx_halo', start=20, peak=25, hold=50, end=59), dict(bone='fx_ground', start=DOWN - 1, peak=DOWN + 6, hold=DOWN + 8, end=DOWN + 15, loc=gl, scale=1.05),
       dict(bone='fx_plant', start=DOWN - 1, peak=DOWN + 5, hold=DOWN + 6, end=DOWN + 13, loc=(0, fy + .95, 0), scale=1.15)]
mo.clip('summon', SL, K, fx=fx, after=joined(IDLE[0], SL))

if __name__ == '__main__':
    m.finish(ao=.35, ao_dist=.4, ao_tint='#6a3a34', card=dict(clip='attack', frame=8, yaw=33, pitch=8, zoom=1.34, shift=(-.115, -.035)))
