"""Briarlop, Bramble Scout: a wild scout of the hedge, half man, half hare in his bearing. He crouches on tiptoe on long hind legs, in a hood and a short coat
of layered leaves over woven bramble. His face is a closed mask of carved dark wood with two narrow amber lights; long torn ears sweep back like blades.
In his hand hangs a coiled whip of bramble with white flowers and thorns; blackberries hang at the belt.

Kit first (soft bodies, paint, motion, shapes), then skeleton, body, hood and mask, coat, whip, effects, clips.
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

from forge import _stitch
_kit_stitch = lambda rows: _stitch([np.asarray(q, float) for q in rows], True, 180)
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

    def clip(s, name, length, keys, live=None, fx=(), loop=False, after=None, settle=10, settled=False, **ev):
        """keys: {frame: {bone or control: rot or dict(rot, loc, scale)}}. live(f) -> extra offsets for that frame.
        fx: list of dicts, see fxkeys. after(f, W) may return more bone poses once the body is solved.
        settled: live() ends at nothing by itself, it is taken as it is."""
        tr = {}
        for f, pose in keys.items():
            for n, k in pose.items():
                k = k if isinstance(k, dict) else dict(rot=k)
                for w, x in k.items():
                    tr.setdefault((n, w), {})[f] = np.atleast_1d(np.asarray(x, float))
        for (n, w), t in tr.items():
            for f in (0, length):
                t.setdefault(f, np.ones(1) if w == 'scale' else np.zeros(3))
        ctl, still = [], live(0) if live and not settled else {}  # what moves by itself starts and ends in the stance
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
m = Figure('bramblit', 'Briarlop, Bramble Scout', deck='Garden', role='small', attribute='EARTH', type='Plant', level=3, atk=1400, defense=2000, accent='#ff5f86', range='melee', reach=3.6,
           lore='When hunters came to the edge of the garden, it grew a pair of ears and sent them ahead to listen. '
                'The hunters were found at dusk, bound in bramble, and quite unable to describe him.')
_BONES = m.bones
G0_, G1, G2, G3, G4 = '#1f4a22', '#2b662a', '#3d8a33', '#5fae42', '#b9dd74'
WOOD, WOOD2, WOOD3 = '#3a2318', '#6b4327', '#96673c'
VIO, VIO2, VIO3 = '#4a2458', '#7a3f8c', '#b27cc2'
ROSE, ROSE2, ROSE3 = '#b44a66', '#e58a9e', '#f6c3cc'
CREAM, GOLD, INK, AMB, AMB2 = '#fbf4dc', '#ffc548', '#140d0a', '#ff9a1e', '#ffe09a'

# ---------------------------------------------------------------- skeleton: a man's back on a hare's hind legs
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('turn', (0, 0, 0), (0, 0, .2), 'root')                               # turns, lifts and grows all of him
m.bone('hips', (0, .10, .77), (0, .07, .89), 'turn')
m.bone('spine', (0, .07, .89), (0, .02, 1.02), 'hips')
m.bone('chest', (0, .02, 1.02), (0, -.06, 1.18), 'spine')
m.bone('neck', (0, -.06, 1.18), (0, -.105, 1.28), 'chest')
m.bone('head', (0, -.105, 1.28), (0, -.30, 1.34), 'neck')
HIP, KNEE, HOCK, TOE = (.095, .08, .75), (.185, -.195, .575), (.195, .205, .305), (.200, .000, .055)
m.bone('leg1.L', HIP, KNEE, 'hips'); m.bone('leg2.L', KNEE, HOCK, 'leg1.L'); m.bone('foot.L', HOCK, TOE, 'leg2.L'); m.bone('toe.L', TOE, (.20, -.16, .035), 'foot.L')
SHO, ELB, WRI = (.160, -.030, 1.130), (.275, .075, .950), (.265, -.145, .865)
m.bone('arm1.L', SHO, ELB, 'chest'); m.bone('arm2.L', ELB, WRI, 'arm1.L'); m.bone('hand.L', WRI, (.265, -.24, .85), 'arm2.L')
m.bone('coatF.L', (.10, -.02, .92), (.17, -.12, .66), 'hips'); m.bone('coatB.L', (.10, .16, .92), (.16, .30, .66), 'hips')
EAR = {q: np.array([(sx * .050, -.105, 1.475), (sx * .088, .020, 1.570), (sx * .134, .185, 1.640), (sx * .176, .365, 1.665), (sx * .208, .525, 1.640)]) for q, sx in (('L', 1), ('R', -1))}
EB = {q: m.chain('ear' + q, EAR[q][[0, 1, 2, 4]], 'head') for q in 'LR'}
m.bone('tail', (0, .20, .80), (0, .32, .84), 'hips')
m.bone('berry', (.200, -.045, .870), (.225, -.06, .74), 'hips')
HS = .36
HG = V(-.085, -.185, 0) * HS
GR = V(*WRI) * (-1, 1, 1) + HG * (-1, 1, 1)                                 # his right fist holds the whip here, the handle stands along Z
m.mirror_bones()
m.bone('coil', tuple(GR + V(0, 0, -.03)), tuple(GR + V(0, 0, -.3)), 'hand.R')
NW, WL = 18, 3.3                                                            # the whip in use: its own chain in the world, away while it is coiled
WTURN, WRISE = 2 * math.pi * 1.8, 1.3                                       # at rest it is a wide coil: a straight one would lose the triangles it needs to bend in the light model
WRAD = math.sqrt(WL ** 2 - WRISE ** 2) / WTURN
wline = lambda k: np.stack([WRAD * np.cos(WTURN * np.asarray(k, float)), WRAD * np.sin(WTURN * np.asarray(k, float)), .3 + WRISE * np.asarray(k, float)], -1)
WJ = wline(np.linspace(0, 1, NW + 1))
WH = [m.bone(f'whip{j}', tuple(WJ[j]), tuple(WJ[j + 1]), 'root') for j in range(NW)]

# ---------------------------------------------------------------- body: lean, in a suit of moss and dark bast
UPB = (0, 1, .15)
trunk = Limb([(0, .125, .72), (0, .105, .80), (0, .065, .91), (0, .020, 1.03), (0, -.030, 1.125), (0, -.060, 1.180)], [(.110, .095, .095), (.128, .105, .100), (.104, .085, .088), (.132, .098, .112), (.140, .090, .102), (.085, .072, .078)], k=.06, bones=['hips', 'spine', 'chest'], up=UPB)
neck = Limb([(0, -.030, 1.14), (0, -.075, 1.22), (0, -.115, 1.31)], [(.080, .070, .074), (.060, .057, .060), (.058, .055, .055)], k=.05, bones=['chest', 'neck', 'head'], up=UPB)
delt = Ell((.150, -.030, 1.125), (.070, .072, .070), k=.045, bones=['chest'])
arm = Limb([(.148, -.03, 1.135), (.200, .015, 1.065), (.260, .062, .975), (.279, .070, .940), (.274, -.030, .905), (.266, -.150, .863)], [(.060, .062), (.052, .055), (.041, .043), (.041, .042), (.045, .045), (.029, .031)], k=.04, bones=['arm1.L', 'arm2.L', 'hand.L'], up=(0, -.5, 1), soft=.6)
leg = Limb([(.085, .095, .755), (.135, -.040, .690), (.176, -.160, .605), (.188, -.190, .562), (.192, -.080, .490), (.195, .075, .385), (.196, .195, .310)], [(.090, .108), (.086, .107), (.064, .075), (.054, .058), (.052, .064), (.036, .043), (.031, .034)], k=.05, bones=['leg1.L', 'leg2.L', 'foot.L'], up=(0, -1, .4), soft=.9)
shank = Limb([(.196, .207, .308), (.198, .145, .225), (.200, .070, .125), (.200, .000, .056)], [(.033, .038), (.030, .034), (.034, .036), (.044, .040)], k=.028, bones=['foot.L', 'toe.L'], up=(0, -1, .4), soft=.8)
toes = [Limb([(.200 + .010 * k, .020, .048), (.200 + .030 * k, -.075, .044), (.200 + .040 * k, -.150 + .018 * abs(k), .032)], [(.036, .036), (.033, .031), (.025, .024)], k=.022, bones=['toe.L']) for k in (-1, 0, 1)]
body = Body(trunk, neck, *two(delt, arm, leg, shank, *toes))
skin = body.mesh(.0180 if not DRAFT else .020, relax=26, tau=.032, even=30)


def zig(x, n=1.0):
    return np.arcsin(np.sin(x * 2 * np.pi * n) * .96) / math.asin(.96)


def weave(c, u, v, col, dark, w=.42):
    """Woven bast: strands u over v, each round in its light. u, v in strands."""
    iu, iv = np.floor(u), np.floor(v)
    over = (iu + iv) % 2 < 1
    a, b = np.abs(u - iu - .5) * 2, np.abs(v - iv - .5) * 2
    t = np.where(over, a, b)
    lit = np.clip(1 - t ** 2, 0, 1)
    x = lay(np.tile(rgb(dark), (len(c), 1)), col, .25 + .75 * lit)
    return lay(x, dark, edge(t - .86, .08))


def skin_paint(p, q):
    n = len(p)
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    x, y, z = a.T
    tt, ta, tr = trunk.coords(p); gt, ga, gr = leg.coords(a); at, aa, ar = arm.coords(a); st, sa, sr = shank.coords(a)
    near = np.argmin(np.stack([trunk(p)[0] - .010, neck(p)[0], arm(a)[0], leg(a)[0], np.minimum(shank(a)[0], np.min([t(a)[0] for t in toes], 0))]), 0)
    base_ = lay(np.tile(rgb(G1), (n, 1)), G2, smoothstep(z, .5, 1.2) * .5)
    c = base_.copy()
    c1 = weave(c, ta / 360 * 22, tt * trunk.L / .020, WOOD2, WOOD)          # the jacket of woven bramble
    c = np.where(((near == 0) & (tt > .285))[:, None], c1, c)
    c = np.where((near == 1)[:, None], weave(c, neck.coords(p)[1] / 360 * 14, neck.coords(p)[0] * neck.L / .018, G1, G0_), c)
    sg = at * arm.L
    c1 = lay(base_, G0_, smoothstep(np.abs(aa), 120, 170) * .5)
    c1 = lay(c1, ROSE, edge(.0045 - np.abs(sg - .185 - .006 * zig(aa / 360 * 6)), .0018)); c1 = lay(c1, G4, edge(.0030 - np.abs(sg - .197 - .006 * zig(aa / 360 * 6)), .0014))
    c = np.where((near == 2)[:, None], c1, c)
    sg = gt * leg.L
    c1 = base_
    for i in range(5):                                                      # long lanceolate strokes down the outside of the thigh, like grass
        d_ = (np.abs(ga) - 90 - 26 * (i - 2)) * rad(1) * .095
        t_ = np.clip((sg - .045) / (.26 - .030 * abs(i - 2)), 0, 1)
        c1 = lay(c1, (G3, G4)[i % 2], edge(.0085 * np.sin(np.pi * t_) ** .8 - np.abs(d_) - 4e-4, .0018) * (t_ < 1) * .9)
    c1 = lay(c1, WOOD2, edge(gt - .60 - .012 * zig(ga / 360 * 9), .008))    # brown fur from under the knee, in short strokes
    f_ = .5 + .5 * np.sin(ga / 360 * 2 * np.pi * 26 + 3 * np.sin(sg * 60))
    c1 = lay(c1, WOOD3, (f_ > .72) * edge(gt - .64, .01) * .55)
    c = np.where((near == 3)[:, None], c1, c)
    f_ = .5 + .5 * np.sin(sa / 360 * 2 * np.pi * 22 + 3 * np.sin(st * 14))
    c1 = lay(lay(np.tile(rgb(WOOD2), (n, 1)), WOOD3, (f_ > .72) * .55), WOOD, smoothstep(z, .11, .03) * .75)
    c1 = lay(c1, ROSE, edge(.016 - z, .003) * (y < .02))
    return np.where((near == 4)[:, None], c1, c)


painted(skin, skin_paint)
m.add(skin)

# ---------------------------------------------------------------- shapes that repeat: leaves, thorns, small flowers, strands of bramble
def leaf(path, w, face, t=.007, fold=.16, rows=9, sides=8, wave=0.0):
    """A leaf with thickness, so that it has a true back; pointed but round at the tip, folded along its rib. q = (across, side, along)."""
    c = spline(path, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); d /= d[-1]
    s = np.array([0, .09, .23, .42, .62, .80, .93, .985])
    k = np.interp(s, [0, .07, .17, .30, .44, .58, .72, .85, .94, .985, 1], [.16, .34, .66, .92, 1.0, .93, .74, .46, .23, .10, .0])
    c = np.stack([np.interp(s, d, c[:, j]) for j in range(3)], 1)
    T = unit(np.gradient(c, axis=0)); F = unit(np.asarray(face, float) - T * (T @ np.asarray(face, float))[:, None]); S = np.cross(T, F)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    x, y = np.cos(a), np.sin(a)
    v, q = [], []
    for i in range(len(s)):
        v.append(c[i] + np.outer(x, S[i]) * w / 2 * k[i] + np.outer(y * t / 2 * (.35 + .65 * k[i]) + np.abs(x) * fold * w / 2 * k[i] + wave * w * np.sin(s[i] * 9 + x * 1.5) * np.abs(x) * k[i], F[i]))
        q.append(np.stack([x, y, np.full(sides, s[i])], 1))
    n = len(v); e = c[-1] + T[-1] * w * .035
    v, q = np.vstack(v + [e[None], c[:1]]), np.vstack(q + [[[0, 0, 1]], [[0, 0, 0]]])
    f = grid(np.zeros((n, sides, 3)), True) + [((n - 1) * sides + j, (n - 1) * sides + (j + 1) % sides, n * sides) for j in range(sides)] + [((j + 1) % sides, j, n * sides + 1) for j in range(sides)]
    g = outward(Geo(v, f, sharp=180)); g.p0 = q
    return g.surface('smooth')


def leaf_paint(a, b, rim=None):
    def fn(p, q):
        u, t = q[:, 0], q[:, 2]
        c = ramp(t, (0, a), (.55, b), (1, b))
        v = (t - np.abs(u) * .20) * 7
        c = lay(c, G4, edge(.055 - np.abs(v - np.floor(v) - .5), .03) * (np.abs(u) < .86) * (t < .9) * .55)
        c = lay(c, G4, edge(.085 * (1.05 - t) - np.abs(u), .03) * .95)
        c = lay(c, a, edge(np.abs(u) - .88, .03) * .6)
        if rim:
            c = lay(c, rim, edge(t + .10 * u ** 2 - .86, .015))
        return lay(c, G4, (q[:, 1] < -.2) * .28)                            # the underside is paler, never dark
    return fn


LP = [leaf_paint(G1, G2), leaf_paint(G2, G3), leaf_paint(G0_, G1), leaf_paint(G2, G3, ROSE)]
bark = lambda c0=WOOD, c1=WOOD2: lambda p, q: lay(ramp(.5 + .5 * np.sin(np.arctan2(q[:, 1], q[:, 0]) * 3 + q[:, 2] * 30), (0, c0), (1, c1)), VIO, .28 * np.ones(len(p)))
thorn_c = lambda p, q: ramp(q[:, 2], (0, WOOD2), (.35, ROSE), (1, ROSE3))


def thorn(p, n, along, L, bone=None, w=None, mirror=False, r=None):
    p, n, along = np.asarray(p, float), unit(n), unit(along)
    r = r or L * .30
    g = painted(horn([p - n * r * .5, p + n * L * .5 + along * L * .10, p + n * L * .95 + along * L * .55], [r, r * .62, r * .18], 6, 2), thorn_c, 'bone')
    if w:
        g.w = w(g.v)
    m.add(g, bone, mirror=mirror)


def bloom(p, n, r, bone=None, w=None, mirror=False):
    """A small white flower of the bramble: five round petals in one skin, a golden heart."""
    k, rr = 25, np.array([.0, .25, .65, 1.0, .90, .5])
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    lob = .52 + .48 * np.abs(np.cos(a * 2.5)) ** .75
    h = np.array([.10, .10, .20, .40, .32, -.02])
    P = np.stack([np.stack([np.cos(a) * x * (1 + (lob - 1) * min(1, x * 1.2)), np.sin(a) * x * (1 + (lob - 1) * min(1, x * 1.2)), np.full(k, y)], 1) for x, y in zip(np.maximum(rr, .02), h)])
    g = outward(Geo(P.reshape(-1, 3) * r, grid(P, True) + [tuple(range(k))[::-1], tuple(5 * k + j for j in range(k))], sharp=180))
    g.p0 = P.reshape(-1, 3).copy()
    g.aim(p, n, (0, 0, 1) if abs(unit(n)[2]) < .9 else (0, -1, 0)); g.p0 = P.reshape(-1, 3).copy()
    def fn(p_, q):
        d, a_ = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 1], q[:, 0])
        c = ramp(d, (0, '#e9f0b8'), (.35, CREAM), (1, '#ffffff'))
        c = lay(c, ROSE2, edge(.10 - np.abs(np.sin(a_ * 2.5)), .05) * edge(d - .3, .05) * .6)
        return lay(c, GOLD, edge(.26 + .04 * np.cos(a_ * 9) - d, .02))
    painted(g, fn, 'cloth')
    if w:
        g.w = w(g.v)
    m.add(g, bone, mirror=mirror)


def strand(P, r, bone=None, w=None, sides=7, res=4, mirror=False, paint=None):
    g = tube(P, r, sides, res, sharp=180)
    g.surface('smooth')
    painted(g, paint or bark())
    if w:
        g.w = w(g.v)
    m.add(g, bone, mirror=mirror)


# ---------------------------------------------------------------- hands: the left one open and watchful, the right one closed round the whip
def hand(sx, open_):
    hp = lambda *p: tuple(V(*WRI) + V(*p) * HS)
    f = []
    for i, zz in enumerate((.090, .003, -.082)):
        r_ = (.047, .049, .045)[i]
        P = [hp(.005, -.10, zz * .8), hp(.025, -.225, zz * 1.25), hp(-.015, -.335, zz * 1.7), hp(-.085, -.410, zz * 2.0)] if open_ else [hp(.005, -.10, zz * .8), hp(.025, -.225, zz), hp(-.050, -.290, zz), hp(-.150, -.255, zz * 1.02), hp(-.170, -.165, zz * 1.02)]
        f.append(Limb(P, [q * HS for q in ((.052, r_, r_ * .9, r_ * .62) if open_ else (.052, r_, r_, r_ * .92, r_ * .74))], k=.022 * HS, bones=['hand.L']))
    th = Limb([hp(-.01, -.03, .06), hp(-.075, -.045, .125), hp(-.155, -.105, .150), hp(-.165, -.195, .150)] if not open_ else [hp(-.01, -.03, .06), hp(-.085, -.055, .130), hp(-.165, -.140, .165), hp(-.200, -.235, .165)], [q * HS for q in (.055, .048, .044, .034)], k=.03 * HS, bones=['hand.L'])
    B = Body(Limb([hp(.0, .06, 0), hp(.0, -.04, 0), hp(.01, -.14, 0)], [(.086 * HS, .092 * HS), (.080 * HS, .100 * HS), (.062 * HS, .120 * HS)], k=.05 * HS, bones=['hand.L']), *f, th)
    g = B.mesh(.0112, relax=16)
    if sx < 0:
        g = g.mirrored()
    m.add(painted(g, lambda p, q: lay(np.tile(rgb(WOOD2), (len(p), 1)), WOOD, smoothstep(-p[:, 1], .16, .26) * .6)))


hand(1, True); hand(-1, False)

# ---------------------------------------------------------------- vambraces and greaves: bramble wound round the limb, with thorns
def wound(limb, t0, t1, turns, r, off, col, n_th, L_th, two_way=False, sides=7):
    for s_ in ((1, -1) if two_way else (1,)):
        n = int(turns * 9) + 1
        t = np.linspace(t0, t1, n); a = np.linspace(0, turns * 360, n) * s_
        c = limb.pos(t * limb.L); T = unit(limb._lin(limb.d, t * limb.L)); U_ = unit(limb.up - T * (T @ limb.up)[:, None]); S_ = np.cross(T, U_)
        d = U_ * np.cos(np.radians(a))[:, None] + S_ * np.sin(np.radians(a))[:, None]
        q = np.zeros(n)
        for _ in range(30):
            q = np.clip(q - body.big(c + d * q[:, None]) * .8, 0, .2)
        P = c + d * (q + off)[:, None]
        W_ = lambda v: body.weights(v)
        strand(P, [r * (.55 if i in (0, n - 1) else 1) for i in range(n)], w=W_, sides=sides, res=2, mirror=True, paint=bark(*col))
        for i in range(n_th):
            j = int((i + .5) / n_th * n)
            thorn(P[j] + d[j] * r * .5, d[j], T[j] * -1, L_th, w=W_, mirror=True)


wound(arm, .66, .93, 3.2, .0098, .006, (WOOD, WOOD2), 5, .034)
wound(arm, .67, .92, 2.4, .0085, .010, (VIO, VIO2), 3, .030, sides=6)
wound(leg, .64, .97, 3.0, .0090, .005, (WOOD, '#7d5232'), 4, .028)
wound(shank, .10, .52, 2.0, .0085, .005, (VIO, VIO2), 2, .026)

# ---------------------------------------------------------------- the hood: woven bramble under leaves, open in front
HC = V(0, -.125, 1.385)
hoodB = Body(Ell(HC, (.108, .118, .126), k=.05), Limb([(0, -.02, 1.44), (0, .055, 1.43), (0, .095, 1.385)], [.080, .052, .020], k=.06), Limb([(0, -.085, 1.30), (0, -.060, 1.22), (0, -.045, 1.165)], [(.100, .090), (.108, .100), (.128, .110)], k=.06, up=UPB),
             Ell(HC + V(0, -.110, -.012), (.082, .110, .108), k=.025, cut=True))
hw = lambda v: ('fixed', ['head', 'neck', 'chest'], (lambda a, b: np.stack([a, (1 - a) * b, (1 - a) * (1 - b)], 1))(smoothstep(v[:, 2], 1.255, 1.33), smoothstep(v[:, 2], 1.165, 1.235)))
g = hoodB.mesh(.0135, relax=18)


def hood_paint(p, q):
    d = p - HC
    a, e = np.arctan2(d[:, 0], d[:, 1]), d[:, 2]
    c = weave(np.zeros((len(p), 3)), a / (2 * np.pi) * 26, e / .019, G1, G0_)
    ins = Ell(HC + V(0, -.110, -.012), (.082, .110, .108))(p)[0]
    c = lay(c, INK, edge(.004 - ins, .003))
    c = lay(c, WOOD3, edge(.0055 - np.abs(ins - .012), .002))
    return c


g.w = hw(g.v)
m.add(painted(g, hood_paint, 'cloth'))

# ---------------------------------------------------------------- the mask: a hare's face, carved in dark wood
slit = Ell((.0410, -.232, 1.4020), (.0310, .040, .0078), rot=(0, -20, 14), k=.006, cut=True)
nostr = Ell((.0140, -.304, 1.3520), (.0050, .012, .0040), rot=(0, 30, 0), k=.003, cut=True)
mk = Body(Ell((0, -.165, 1.378), (.080, .068, .104), k=.03), Limb([(0, -.190, 1.385), (0, -.245, 1.366), (0, -.288, 1.344)], [(.054, .056, .050), (.040, .036, .040), (.027, .022, .028)], k=.045, up=(0, 0, 1)),
          *two(Limb([(.010, -.238, 1.412), (.038, -.233, 1.424), (.068, -.200, 1.444), (.082, -.160, 1.470)], [.010, .013, .013, .006], k=.016),     # brows that rise to the ears
               Limb([(.022, -.262, 1.352), (.052, -.215, 1.350), (.076, -.160, 1.372)], [.014, .017, .010], k=.022)),                                 # cheek bones
          Limb([(0, -.270, 1.322), (0, -.235, 1.303), (0, -.190, 1.295)], [(.024, .020), (.036, .026), (.046, .032)], k=.030), *two(slit, nostr))
g = mk.mesh(.0072, relax=18)


def mask_paint(p, q):
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]]); x, y, z = a.T
    gr = np.sin((z * 190 + 5 * np.sin(x * 38) + 3 * np.sin(y * 40)))        # the grain of the wood
    c = lay(np.tile(rgb('#54331f'), (len(p), 1)), WOOD3, .35 * smoothstep(gr, .35, 1)); c = lay(c, WOOD, .35 * smoothstep(-gr, .5, 1))
    c = lay(c, WOOD3, smoothstep(-y, .27, .33) * .5)
    s_ = slit(a)[0]
    c = lay(c, GOLD, edge(.0022 - np.abs(s_ - .0085), .0010))
    e = np.abs(z - 1.3400 + 1.6 * (x - .034) ** 2 * 6)                       # carved lines: the parted lip, three whisker cuts on each cheek, a leaf on the brow
    c = lay(c, INK, edge(.0020 - x, .0009) * (z < 1.340) * (z > 1.300) * (y < -.25))
    c = lay(c, INK, edge(.0016 - np.abs(z - 1.316 + .35 * x), .0008) * (x < .036) * (y < -.21))
    for i in range(3):
        c = lay(c, ROSE2, edge(.0021 - np.abs(z - 1.362 + .015 * i - .34 * (x - .040)), .0009) * (x > .036 + .002 * i) * (x < .068 - .003 * i) * (y < -.12))
    h = z - 1.452
    c = lay(c, ROSE, edge(.011 * np.sqrt(np.clip(1 - (h / .030) ** 2, 0, 1)) - x - 2e-4, .0012) * (y < -.12)); c = lay(c, ROSE3, edge(.0014 - x, .0007) * (np.abs(h) < .026) * (y < -.12))
    c = lay(c, ROSE, edge(1 - np.linalg.norm((a - (0, -.314, 1.357)) / (.015, .014, .009), axis=1), .12))
    return lay(c, INK, edge(.0022 - np.minimum(s_, nostr(a)[0]), .0012))


m.add(painted(g, mask_paint, 'bone'), 'head')
m.add(ball((.0270, .012, .0052), 16, 8).rot(0, -20, 14).move(.0400, -.2185, 1.4015).paint(AMB).tint(AMB2, lambda v, n: smoothstep(-n[:, 1], .6, 1)).use('glow:' + AMB), 'head', mirror=True)

# ---------------------------------------------------------------- ears like blades, the inside dusky rose, one of them torn
def ear(q, sx, torn):
    P = EAR[q]
    c = spline(P, 10); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); d /= d[-1]
    n, k = 34, 15
    s = np.linspace(0, 1, n) ** .95
    c = np.stack([np.interp(s, d, c[:, j]) for j in range(3)], 1)
    T = unit(np.gradient(c, axis=0)); F0 = unit(V(sx * .62, -.30, .72)); F = unit(F0 - T * (T @ F0)[:, None]); S = np.cross(T, F)      # F: the way the open side looks
    w = .072 * np.interp(s, [0, .10, .25, .45, .65, .82, .94, 1], [.42, .62, .90, 1.0, .88, .60, .28, .06])
    x = np.linspace(-1, 1, k)
    cut = np.zeros((n, 2))
    if torn:
        for at, dp, wd in ((.50, .52, .035), (.70, .34, .025)):             # two old tears in the outer edge
            cut[:, 1] = np.maximum(cut[:, 1], dp * np.clip(1 - np.abs(s - at) / wd, 0, 1) ** .7)
    rows, qs = [], []
    for i in range(n):
        lo, hi = -1 + cut[i, 0], 1 - cut[i, 1]
        xx = lo + (hi - lo) * (x + 1) / 2
        base_ = c[i] + np.outer(xx * w[i], S[i]) + np.outer(.60 * w[i] * np.abs(xx) ** 2.0, F[i])      # hollow like a spoon
        th = .0085 * (1 - .55 * np.abs(x) ** 3) * (.35 + .65 * min(1, w[i] / .04))
        rows.append(np.vstack([base_ + np.outer(th * .5, F[i]), (base_ - np.outer(th * .5, F[i]))[::-1]]))
        qs.append(np.vstack([np.column_stack([xx, np.ones(k), np.full(k, s[i])]), np.column_stack([xx[::-1], -np.ones(k), np.full(k, s[i])])]))
    v = np.vstack(rows + [rows[0].mean(0)[None], rows[-1].mean(0)[None]])
    K2 = 2 * k
    f = grid(np.array(rows), True) + [((j + 1) % K2, j, n * K2) for j in range(K2)] + [((n - 1) * K2 + j, (n - 1) * K2 + (j + 1) % K2, n * K2 + 1) for j in range(K2)]
    g = outward(Geo(v, f, sharp=180)); g.p0 = np.vstack(qs + [[[0, 1, 0]], [[0, 1, 1]]])
    t = np.clip(g.p0[:, 2], 0, 1); a1, a2 = smoothstep(t, .14, .38), smoothstep(t, .42, .68)
    g.w = ('fixed', EB[q], np.stack([1 - a1, a1 * (1 - a2), a1 * a2], 1))

    def fn(p, q_):
        u, sd, t = q_.T
        i_ = ramp(t, (0, '#8e3a55'), (.35, ROSE), (.8, ROSE2), (1, ROSE2))
        v_ = (t - np.abs(u) * .16) * 11
        i_ = lay(i_, ROSE3, edge(.07 - np.abs(v_ - np.floor(v_) - .5), .04) * (np.abs(u) < .75) * .5); i_ = lay(i_, ROSE3, edge(.045 * (1.1 - t) - np.abs(u), .02) * .8)
        i_ = lay(i_, WOOD2, edge(np.abs(u) - .84, .03))
        o_ = ramp(t, (0, G1), (.5, G2), (.80, G1), (1, WOOD))
        o_ = lay(o_, G3, (np.sin(u * 16 + np.sin(t * 40) * .8) > .55) * .45)
        o_ = lay(o_, G4, edge(.05 * (1.1 - t) - np.abs(u), .02) * .7); o_ = lay(o_, WOOD, edge(t - .86 - .02 * zig(u * 1.5), .01))
        return np.where((sd > 0)[:, None], i_, o_)
    m.add(painted(g.surface('smooth'), fn, 'cloth'))


ear('L', 1, False); ear('R', -1, True)
for q, sx in (('L', 1), ('R', -1)):                                         # wound bramble where they grow out of the hood
    o, d = EAR[q][0], unit(EAR[q][1] - EAR[q][0])
    m.add(painted(ring(1, .26, 22, 8, sharp=180).scale(.036, .036, .036).aim(o + d * .012, d).surface('smooth'), bark(WOOD, WOOD2)), EB[q][0])
    m.add(ring(1, .16, 22, 7, sharp=180).scale(.036, .036, .036).aim(o + d * .030, d).paint(GOLD).use('metal').surface('smooth'), EB[q][0])

# ---------------------------------------------------------------- leaves: hood and coat, from the hem upwards
def put_leaf(o, d, face, L, w, kind, weights=None, bone=None, mirror=True, droop=.10, t=.007):
    d, face = unit(d), unit(face)
    P = [o, o + d * L * .5 + face * L * droop, o + d * L - face * L * droop * .3]
    g = painted(leaf(P, w, face, t), LP[kind], 'cloth')
    if weights:
        g.w = weights(g.v, np.asarray(o, float))
    m.add(g, bone, mirror=mirror)


coatB_ = Body(trunk, *two(delt))


def on(z, a, B=coatB_, yc=None):
    """Place and normal on the coat; a = 0 in front, 90 at his left side, 180 behind."""
    c = V(0, np.interp(z, [.72, .80, .91, 1.03, 1.125, 1.18], [.125, .105, .065, .02, -.03, -.06]) if yc is None else yc, z)
    d = V(math.sin(rad(a)), -math.cos(rad(a)), 0)
    p, n = B.cast(c + d * .4, -d)
    return p[0], unit(n[0])


def coat_w(v, o):
    """The skirt of the coat: hangs from the hips, swings on two bones at each side."""
    s_ = np.clip((o[2] - v[:, 2]) / .30, 0, 1); k = smoothstep(s_, .05, .75) * .9
    b = smoothstep(v[:, 1], -.04, .16)
    return ('fixed', ['hips', 'coatF.L', 'coatB.L'], np.stack([1 - k, k * (1 - b), k * b], 1))


still = lambda B: lambda v, o: (lambda w: ('fixed', w[1], np.repeat(w[2], len(v), 0)))(B.weights(o[None]))
for z, As, L, w, out, kinds, fn in ((.835, (34, 60, 86, 112, 138), .315, .135, .42, (2, 0, 2, 0, 2), coat_w), (.895, (24, 48, 74, 100, 126, 152), .265, .125, .36, (0, 3, 0, 1, 3, 0), coat_w),
                                    (.965, (30, 58, 86, 114, 142, 167), .185, .108, .30, (2, 0, 1, 0, 1, 0), still(coatB_)), (1.045, (26, 54, 82, 110, 138, 166), .180, .108, .34, (0, 1, 0, 1, 0, 1), still(coatB_))):
    for i, a in enumerate(As):
        p, n = on(z, a)
        n = unit(n * (1, 1, .2))
        side = np.cross(n, V(0, 0, 1))
        lean = -.18 * math.cos(rad(a)) if fn is coat_w else 0               # the skirt opens towards front and back
        put_leaf(p + n * .006, V(0, 0, -1) + n * out + side * lean, n + V(0, 0, .25), L * (1 + .06 * ((i * 7) % 3 - 1)), w, kinds[i % len(kinds)], fn)
sh_ = Body(*two(delt, Ell((.11, -.03, 1.15), (.10, .085, .055), k=.05, bones=['chest'])), trunk)
for z, As, L, w, out, kinds in ((1.128, (28, 54, 80, 106, 132, 158), .185, .112, .75, (3, 0, 3, 1, 3, 0)), (1.165, (18, 46, 76, 106, 136, 166), .135, .092, .80, (1, 0, 1, 0, 1, 0))):
    for i, a in enumerate(As):
        p, n = on(z, a, sh_, -.03)
        n = unit(n * (1, 1, .5))
        side_ = smoothstep(math.sin(rad(a)), .6, 1) * .35
        def w_(v, o, k=side_, sx=1):
            return ('fixed', ['chest', 'arm1.L'], np.stack([np.full(len(v), 1 - k), np.full(len(v), k)], 1))
        put_leaf(p + n * .010, V(0, 0, -.8) + n * out, n + V(0, 0, .6), L, w, kinds[i], w_)
for t_, As, L, w, kinds in ((.42, (-70, -10, 50, 110), .125, .082, (0, 2, 0, 2)), (.24, (-100, -45, 10, 65, 120), .145, .092, (1, 3, 1, 3, 1)), (.09, (-75, -20, 35, 90), .150, .096, (0, 1, 0, 1))):      # pauldrons of leaves
    for i, a in enumerate(As):
        s0 = np.array([t_ * arm.L]); c_ = arm.pos(s0)[0]; T = unit(arm._lin(arm.d, s0)[0]); U_ = unit(V(.65, .15, .75) - T * (T @ V(.65, .15, .75))); d_ = U_ * math.cos(rad(a)) + np.cross(T, U_) * math.sin(rad(a))
        p, n = body.cast(c_ + d_ * .16, -d_); p, n = p[0], unit(n[0])
        put_leaf(p + n * .004, T + n * .34, n, L, w, kinds[i], lambda v, o, k=float(smoothstep(t_, .02, .30)): ('fixed', ['chest', 'arm1.L'], np.stack([np.full(len(v), .35 * (1 - k)), np.full(len(v), 1 - .35 * (1 - k))], 1)))
p, n = on(.872, 0)
for dx, L, w, kd in ((0, .235, .125, 0), (0, .165, .100, 3)):
    put_leaf(p + V(0, -.006 - (L < .2) * .010, 0), V(0, -.16, -1), V(0, -1, .1), L, w, kd, None, 'hips', False)
for row, (e, As, L, w, kinds) in enumerate(((-38, (62, 92, 122, 150, 174), .125, .092, (0, 1, 0, 1, 0)), (-4, (68, 98, 128, 156, 176), .125, .090, (2, 0, 2, 0, 1)), (30, (72, 104, 136, 166), .120, .088, (1, 0, 1, 0)), (58, (60, 105, 150), .115, .086, (0, 1, 2)))):
    for i, a in enumerate(As):
        d = V(math.sin(rad(a)) * math.cos(rad(e)), -math.cos(rad(a)) * math.cos(rad(e)), math.sin(rad(e)))
        p, n = hoodB.cast(HC + V(0, .02, 0) + d * .34, -d); p, n = p[0], unit(n[0])
        back_ = V(0, .55, -.80); dd = unit(back_ - n * (n @ back_)) + n * .20
        put_leaf(p + n * .003, dd, n, L, w, kinds[i], lambda v, o: (lambda q: ('fixed', q[1], np.repeat(q[2], len(v), 0)))(hw(o[None])), droop=.12)
for z_, x_, L in ((1.515, 0, .16), (1.455, 0, .15)):       # the row down the middle of the hood
    p, n = hoodB.cast(V(0, .6 if z_ < 1.5 else .10, z_ if z_ < 1.5 else 1.8), V(0, -1, 0) if z_ < 1.5 else V(0, 0, -1)); p, n = p[0], unit(n[0])
    dd = V(0, .5, -.75); dd = unit(dd - n * (n @ dd)) + n * .10
    put_leaf(p + n * .006, dd, n, L, .092, 3, None, 'head', False)

# ---------------------------------------------------------------- belt with blackberries, collar of bramble, tail
g = band(body, trunk, .285, .036, .012, 44)
m.add(painted(g, lambda p, q: lay(weave(np.zeros((len(p), 3)), q[:, 0] / (2 * np.pi) * 34, q[:, 1] * 3 + .5, VIO2, VIO), GOLD, edge(.05 - np.abs(np.abs(q[:, 1]) - .40), .02))))
bp, bn_ = on(.868, 0)
m.add(lathe([(0, -.008), (.026, -.008), (.031, 0), (.026, .009), (0, .013)], 26, 2, 180).aim(bp + bn_ * .016, bn_, (0, 0, 1)).paint(GOLD).use('metal').surface('smooth'), 'hips')
bloom(bp + bn_ * .030, bn_, .026, 'hips')


def berry(p, r, d, bone):
    """A blackberry: many small shining drops in one skin."""
    g = ball((r, r, r * 1.22), 22, 16)
    n = unit(g.v)
    i = np.arange(34); zf = 1 - 2 * (i + .5) / 34; af = i * 2.39996
    F_ = np.stack([np.sqrt(1 - zf ** 2) * np.cos(af), np.sqrt(1 - zf ** 2) * np.sin(af), zf], 1)
    k = (n @ F_.T).max(1)
    g.v *= (1 + .16 * np.sqrt(np.clip((k - .93) / .07, 0, 1)))[:, None]
    g.paint(VIO).tint(VIO2, lambda v, nn: np.clip((k - .955) / .045, 0, 1) * .85).tint(VIO3, lambda v, nn: np.clip((k - .988) / .012, 0, 1) * (n[:, 2] > .1) * .7)
    m.add(g.aim(p, d).use('gem').surface('smooth'), bone)


o = V(*m.bones['berry'][0]) + V(.022, -.034, -.004)
for i, (x, y, z, r) in enumerate(((0, -.012, -.070, .0225), (.030, -.004, -.092, .0205), (-.026, -.012, -.100, .0205), (.008, -.022, -.128, .0215), (.030, .004, -.140, .0175))):
    berry(o + V(x, y, z), r, V(x * 4, y, 1), 'berry')
    strand([o, o + V(x * .4, y * .5, z * .45), o + V(x, y, z + r)], .0035, 'berry', sides=6, res=2, paint=bark(G1, G2))
for a in (-40, 30):
    put_leaf(o + V(0, -.004, -.02), V(math.sin(rad(a)), -.35, -.6), V(0, -1, .3), .085, .058, 1, None, 'berry', False)
CB = Body(neck, trunk, *two(delt))
a = np.linspace(0, 2 * np.pi, 41)
for k_, (z, off, r, ph) in enumerate(((1.206, .040, .0105, 0), (1.196, .046, .0095, 2.1))):
    P = []
    for t in a:
        d = V(math.sin(t), -math.cos(t), 0); zz = z + .010 * math.sin(t * 5 + ph) - .018 * math.cos(t)
        q, _ = hoodB.cast(V(0, -.05, zz) + d * .35, -d)
        P.append(V(0, -.05, zz) + d * (abs((q[0] - V(0, -.05, zz)) @ d) + .010 + .006 * math.cos(t * 5 + ph)))
    strand(P, r, w=lambda v: hw(v * (1, 1, 0) + V(0, 0, 1.19)), sides=7, res=2, paint=bark(*((WOOD, WOOD2), (VIO, VIO2))[k_]))
    for j in range(2 + 4 * k_, 40, 8):
        n = unit((P[j] - V(0, -.05, P[j][2])) * (1, 1, 0) + V(0, 0, .5))
        thorn(P[j], n, V(0, 0, 1), .036, w=lambda v: hw(v * (1, 1, 0) + V(0, 0, 1.19)))
for a, r in ((-32, .032), (38, .026)):
    d = V(math.sin(rad(a)), -math.cos(rad(a)), .25)
    bloom(V(0, -.05, 1.20) + unit(d) * .146, d, r, w=lambda v: hw(v * (1, 1, 0) + V(0, 0, 1.19)))
for i, (up_, xs, L, w) in enumerate(((.05, (-52, -18, 18, 52), .135, .070), (.32, (-34, 0, 34), .130, .066), (.70, (-18, 18), .110, .058), (-.25, (-30, 0, 30), .110, .062))):      # the scut: a small tuft of rose and cream leaves
    for x in xs:
        d = V(math.sin(rad(x)) * .8, math.cos(rad(x)), up_ + .25)
        P0 = V(0, .195, .815); P = [P0, P0 + unit(d) * L * .72, P0 + unit(d) * L * 1.35 + V(0, 0, .035)]
        m.add(painted(leaf(P, w * 1.25, np.cross(np.cross(d, V(0, 0, 1)), d) + V(0, 0, .01), .010, .10), lambda p, q: lay(ramp(q[:, 2], (0, ROSE), (.55, '#f0a0b2'), (1, '#ffe3e6')), ROSE2, edge(.06 - np.abs(q[:, 0]), .03) * .6), 'cloth'), 'tail')

# ---------------------------------------------------------------- the whip: coiled in his right hand, and the same whip in use
gripc = lambda p, q: lay(np.tile(rgb(WOOD), (len(p), 1)), ROSE, edge(.0032 - np.abs((p[:, 2] % .015) - .0075), .0014))
m.add(painted(tube([GR + V(0, 0, z) for z in (-.055, -.02, .03, .095, .112)], [.0125, .0118, .0118, .0145, .012], 12, 3, sharp=180).surface('smooth'), gripc), 'hand.R')
m.add(ball((.019, .019, .017), 16, 10).move(*(GR + V(0, 0, .116))).paint(GOLD).use('metal').surface('smooth'), 'hand.R')
C0_ = GR + V(-.012, .0, -.050)
n = 4 * 16 + 1
t = np.linspace(0, 1, n); a = 2 * np.pi * 4 * t
Rk = .150 + .020 * np.sin(np.floor(t * 4 - 1e-6) * 2.2)
CP_ = C0_ + np.stack([-.012 + .040 * (t - .5) + .008 * np.sin(a * 1.0 + 1), Rk * .82 * np.sin(a), -Rk + Rk * np.cos(a)], 1)
strand(CP_, np.interp(t, [0, .8, 1], [.0135, .0100, .0050]).tolist(), 'coil', sides=7, res=1)
for j in range(5, n - 2, 5):
    c_ = C0_ + V(0, 0, -.15); d = unit((CP_[j] - c_) * (0, 1, 1) + V(-.05 * (1 if j % 2 else -1), 0, 0))
    thorn(CP_[j] + d * .004, d, CP_[j + 1] - CP_[j], .032, 'coil')
for j in (13, 24, 40, 55):
    bloom(CP_[j] + V(-.012, 0, 0) + unit((CP_[j] - C0_ - V(0, 0, -.15)) * (0, 1, 1)) * .008, V(-1, 0, .2) + unit((CP_[j] - C0_ - V(0, 0, -.15)) * (0, 1, 1)) * .6, .030, 'coil')
for j, s_ in ((19, 1), (47, -1)):
    put_leaf(CP_[j], unit((CP_[j] - C0_ - V(0, 0, -.15)) * (0, 1, 1)) + V(-.5, 0, 0), V(-1, 0, .4), .085, .050, 1, None, 'coil', False)


def whip_w(v):
    kk = np.linspace(0, 1, 721); x = np.clip(kk[np.argmin(((v[:, None] - wline(kk)[None]) ** 2).sum(2), 1)] * NW - .5, 0, NW - 1 - 1e-6)
    i = x.astype(int); u = smoothstep(x - i, 0, 1); W = np.zeros((len(v), NW)); r_ = np.arange(len(v))
    W[r_, i] = 1 - u; W[r_, np.minimum(i + 1, NW - 1)] += u
    return ('fixed', WH, W)


strand(wline(np.linspace(0, 1, 46)), np.interp(np.linspace(0, 1, 46), [0, .8, 1], [.024, .017, .007]).tolist(), w=whip_w, sides=7, res=1)


def around(k, a):
    """A direction off the resting whip at place k, and the way it runs there."""
    T = unit(wline(k + .004) - wline(k - .004)); S = unit(np.cross(T, V(0, 0, 1)))
    return S * math.cos(a) + np.cross(S, T) * math.sin(a), T


for j in range(26):
    k = (j + .6) / 26.5; d, T = around(k, j * 2.4)
    thorn(wline(k) + d * .010, d, T, .060 * (1.1 - .45 * k), w=whip_w)
for j, k in enumerate((.16, .33, .47, .62, .78, .90)):
    d, _ = around(k, j * 1.9 + .8)
    bloom(wline(k) + d * .022, d, .050, w=whip_w)

# ================================================================ motion
LEGS = [('foot' + q, (f'leg1.{q}', f'leg2.{q}', f'foot.{q}', f'toe.{q}')) for q in 'LR'] + [('hand' + q, (f'arm1.{q}', f'arm2.{q}', f'hand.{q}')) for q in 'LR']
base = {'hips': dict(loc=(0, .01, -.050), rot=(6, 0, -10)), 'spine': (4, 0, -2), 'chest': (4, 0, -4), 'neck': (-4, 0, 8), 'head': (-5, 0, 8),
        'footL': dict(loc=(.03, -.15, 0), rot=(4, 0, 12)), 'footR': dict(loc=(-.03, .11, 0), rot=(10, 0, -16)),
        'handL': dict(loc=(.03, -.13, .10), rot=(-14, 0, 14)), 'handR': dict(loc=(-.10, .02, -.02), rot=(0, 0, -8))}
ROOT = lambda n, h=(0, 0, .05): m.bone(n, tuple(h), tuple(V(*h) + V(0, 0, .1)), 'root')
for n in (*(f'fx_sweep{i}' for i in range(5)), *(f'fx_hop{i}' for i in range(3)), 'fx_star', 'fx_ring', 'fx_thornA', 'fx_petalA', 'fx_petalB', 'fx_wrap', *(f'fx_arch{i}' for i in range(4)), 'fx_floor', 'fx_block', 'fx_blockring', 'fx_hole', 'fx_rim', 'fx_swirl', 'fx_stamp'):
    ROOT(n)
P0_ = V(0, 0, .05)
CHAINS = [(EB['L'], 7.0, 4.5, .35), (EB['R'], 7.0, 4.5, .35), (['coil'], 4.5, 4.5, .5), (['berry'], 5.0, 5.0, .5), *(([b + '.' + q], 5.0, 5.0, .45) for b in ('coatF', 'coatB') for q in 'LR')]


class Twice(Motion):
    """Remembers the last version of every clip. again() bakes them once more when all effects have found their resting place."""
    calls = {}

    def clip(s, name, *a, **k):
        s.calls[name] = (a, k)
        return super().clip(name, *a, **k)

    def again(s):
        for n, (a, k) in list(s.calls.items()):
            super().clip(n, *a, **k)


probe = Motion(m, base, legs=LEGS)
at_ = lambda W, b, p: W[b][0] @ (np.asarray(p) - m.bones[b][0]) * W[b][2] + W[b][1]
GH = at_(probe.rest[0] if isinstance(probe.rest, tuple) else probe.fk(probe.rest), 'hand.R', GR)
base.update({b: dict(loc=tuple(GH - m.bones[b][0]), scale=.002) for b in WH})
mo = Twice(m, base, legs=LEGS, chains=CHAINS)
REST = {q: (V(*WRI) * (sx, 1, 1) + V(*base['hand' + q]['loc']), base['hand' + q]['rot']) for q, sx in (('L', 1), ('R', -1))}


def tuck(W, T=None):
    """The unused whip lies, too small to see, in his hand."""
    p = at_(W, 'hand.R', GR)
    if T:
        p = T[0] @ p * T[2] + T[1]
    return {b: (np.eye(3), p - m.bones[b][0], .002) for b in WH}


class Keys(dict):
    def at(s, f, **k):
        for n, x in k.items():
            s.setdefault(f, {})[n.replace('__', '.')] = x

    def body(s, f, o=(0, 0), z=0, pitch=0, roll=0, yaw=0, dy=0, spine=0, chest=0, twist=0, neck=0, head=0):
        """o: where he is on the ground. twist: how far the chest turns on the hips; the head looks the other way, at the rival."""
        s.at(f, hips=dict(loc=(o[0], o[1] + dy, z), rot=(pitch, roll, yaw)), spine=(spine, 0, twist * .4), chest=(chest, 0, twist * .6), neck=(neck, 0, -(twist + yaw) * .45), head=(head, 0, -(twist + yaw) * .45))

    def foot(s, f, q, o=(0, 0), x=0, y=0, z=0, pitch=0, yaw=0):
        s.at(f, **{'foot' + q: dict(loc=(o[0] + x, o[1] + y, z), rot=(pitch, 0, yaw))})

    def feet(s, f, o=(0, 0), yaw=0):
        s.foot(f, 'L', o, yaw=yaw); s.foot(f, 'R', o, yaw=yaw)

    def hand(s, f, q, pos, rot, o=(0, 0)):
        """The wrist at a true place with a true rotation, both written for the left side."""
        sx = 1 if q == 'L' else -1
        s.at(f, **{'hand' + q: dict(loc=tuple(V(*pos) * (sx, 1, 1) + V(o[0], o[1], 0) - REST[q][0]), rot=tuple(V(rot[0], rot[1] * sx, rot[2] * sx) - V(*REST[q][1])))})

    def home(s, f, o=(0, 0)):
        for q in 'LR':
            s.at(f, **{'hand' + q: dict(loc=(o[0], o[1], 0), rot=(0, 0, 0))})

    def ears(s, f, up_, out=0, tip=0):
        """up_: positive raises them, negative lays them back; out: spread; tip: how the ends bend."""
        for q, sx in (('L', 1), ('R', -1)):
            for b, k, tp in zip(EB[q], (.6, .25, .15), (0, .5, .5)):
                s.at(f, **{b: (up_ * k + tip * tp, sx * out * k, 0)})


# ================================================================ idle: he listens
IL = 90


def idle(f):
    w = 2 * math.pi * f / IL
    pk = lambda c, d: math.exp(-(((f - c) % IL if (f - c) % IL < IL / 2 else (f - c) % IL - IL) / d) ** 2)
    o = {'hips': dict(loc=(.008 * math.sin(w), 0, .009 * math.sin(2 * w)), rot=(0, 0, 1.5 * math.sin(w))), 'spine': (1.0 * math.sin(2 * w - .3), 0, 0), 'chest': (1.5 * math.sin(2 * w - .6), 0, 1.5 * math.sin(w - .3)), 'neck': (-1.4 * math.sin(2 * w - .8), 0, 5 * math.sin(w - .5)),
         'head': (-1.2 * math.sin(2 * w - 1.1), 3 * math.sin(w - .8), 8 * math.sin(w - .7)), 'tail': (6 * pk(30, 2.2) + 6 * pk(36, 2.2), 0, 0),
         'handL': dict(loc=(.006 * math.sin(w), 0, .012 * math.sin(2 * w - .7)), rot=(4 * math.sin(2 * w - .9), 0, 0)), 'handR': dict(loc=(0, 0, .010 * math.sin(2 * w - 1.0)), rot=(2 * math.sin(2 * w - 1.2), 0, 0)),
         'coil': (3 * math.sin(2 * w - 1.4), 2 * math.sin(w), 0), 'berry': (2.5 * math.sin(2 * w - 1.2), 2.5 * math.sin(w - .6), 0)}
    for q, sx, c in (('L', 1, 22), ('R', -1, 64)):                          # one ear turns, then the other
        for i, b in enumerate(EB[q]):
            o[b] = (1.6 * math.sin(2 * w - .5 * i) + (12, 5, 3)[i] * pk(c, 5), 0, sx * (10, 4, 2)[i] * pk(c + 2, 5))
    for b, p in (('coatF', 0), ('coatB', 1)):
        for q, sx in (('L', 1), ('R', -1)):
            o[f'{b}.{q}'] = (1.5 * math.sin(2 * w - 1 - p), sx * 1.5 * math.sin(2 * w - .5 - p), 0)
    return o


IDLE = mo.clip('idle', IL, {}, live=idle, loop=True, after=lambda f, W: tuck(W))
CH_ALL = [b for c in CHAINS for b in c[0]]
quat = lambda R: Matrix(np.asarray(R).tolist()).to_quaternion()


def join(f, W, L, out, n=12):
    """What trails on springs is led to the first pose of idle over the last n frames."""
    a = float(smoothstep(f, L - n, L))
    if a > 0:
        for b in CH_ALL:
            p = m.bones[b][2]
            q0, q1 = (quat(w[p][0].T @ w[b][0]) for w in (W, IDLE[0]))
            out[b] = (np.array(q0.slerp(q1, a).to_matrix()), np.zeros(3), out[b][2] if b in out else 1.0)
    return out


def anchor(name, p):
    m.bones[name] = (V(*p), V(*p) + V(0, 0, .1), m.bones[name][2])


# ================================================================ the whip as a curve: points from the hand to the tip
ss = np.linspace(0, 1, NW + 1)


def frames(J):
    """One rotation for each piece of a line; each turns as little as it can against the one before."""
    out, R = [], np.eye(3)
    for a, b in zip(J[:-1], J[1:]):
        R = swing(R @ V(0, 0, 1), b - a) @ R
        out.append(R)
    return out


def lash(J, k=1.0):
    """Bone poses that lay the whip along the points J."""
    A_, B_ = frames(WJ), frames(J)
    return {b: (B_[j] @ A_[j].T, J[j] - m.bones[b][0], k) for j, b in enumerate(WH)}


def flung(H, az, lag, length, drop):
    """Swung round: every piece trails behind the one before it. az in degrees, 0 = in front of him, 90 = to his left."""
    a = np.radians(az - lag * ss ** 1.25)
    d = np.stack([np.sin(a), -np.cos(a), np.full(NW + 1, 0.)], 1)
    P = np.vstack([[0, 0, 0], np.cumsum(d[:-1] * length / NW, 0)])
    return H + P + V(0, 0, 1) * (drop * ss ** 1.3)[:, None]


def wrapped(H, T, R0, turns, z0, z1):
    """From the hand to the enemy and round it."""
    e = T + V(-R0, 0, 0); tan = np.array([T[0] - R0, T[1], z0])
    n1 = 7
    a = H + (tan - H) * np.linspace(0, 1, n1)[:, None] + V(-.10, 0, -.05) * np.sin(np.pi * np.linspace(0, 1, n1))[:, None]
    t = np.linspace(0, 1, NW + 1 - n1 + 1)[1:]
    th = np.pi + 2 * np.pi * turns * t                                      # leaves from his right, runs behind the enemy and round to the front
    r = R0 * (1 + .05 * np.sin(th * 3))
    b = np.stack([T[0] + r * np.cos(th), T[1] - r * np.sin(th) * -1 * -1, z0 + (z1 - z0) * t], 1)
    return np.vstack([a, b])


def pulled(H, length):
    """Dragged home along the ground."""
    t = ss
    P = H + np.stack([.10 * np.sin(t * 7) * t, -length * t ** .9, 0 * t], 1)
    P[:, 2] = np.maximum(H[2] * (1 - t * min(1.6, 1.0 + length)) ** 2 * (t < .99) + .04, .04) if length > .3 else H[2] - .9 * length * t
    return P


# ================================================================ attack: two zigzag leaps, a great circle, and the whip closes round the enemy
GLOW, GL2, WHITE_, PETAL, LEAFC, DUST = '#ff5f86', '#ffb3c6', '#fffaf2', '#ffd9e2', '#8fe05a', '#c9b58a'
K = Keys()
L, HITF = 76, 33
O0, O1, O2 = (0, 0), (.56, -.62), (-.40, -1.30)
mid = lambda a, b, t=.5: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
RH0 = tuple(REST['R'][0] * (-1, 1, 1)); LH0 = tuple(REST['L'][0])


def leap(f0, f1, a, b, h, yaw, roll):
    fm, c = (f0 + f1) / 2, mid(a, b)
    K.body(f0, mid(a, b, .10), .03, 16, roll * .4, yaw, 0, 4, 2, 0, -10, -8); K.body(fm, c, h, 10, roll, yaw, 0, 2, 0, yaw * .2, -8, -6); K.body(f1, mid(a, b, .97), -.05, 8, roll * .3, yaw * .6, 0, 4, 4, 0, -8, -6)
    for q, y, z, p_ in (('L', -.05, .24, 6), ('R', .20, .30, 34)):
        K.foot(f0, q, a, pitch=22); K.foot(fm, q, c, y=y, z=h * .8 + z * .6, pitch=p_, yaw=yaw * .6)
    K.foot(f1 - 1, 'L', b, yaw=yaw * .3); K.foot(f1 + .0, 'R', b, yaw=yaw * .3)
    K.ears(fm, 4, 6, -10); K.ears(f1, -12, 2, 8)
    K.hand(fm, 'L', (.38, -.10, 1.02 + h * .5), (-10, 0, 30), c); K.hand(fm, 'R', (.36, .05, .92 + h * .5), (0, 0, 10), c)


K.body(3, O0, -.13, 12, 0, 16, .02, 6, 5, 6, -10, -9); K.feet(4, O0); K.ears(3, -14, 0, 6); K.hand(3, 'L', (.33, -.12, .86), (8, 0, 24)); K.hand(3, 'R', (.33, .06, .80), (0, 0, 10))
leap(5, 12, O0, O1, .32, 38, 14)
K.body(13, O1, -.15, 12, -3, 0, 0, 6, 5, -8, -10, -8); K.feet(15, O1)
leap(15, 21, O1, O2, .30, -46, -16)
# down on both feet, the arm goes up and draws the circle
K.body(23, O2, -.12, 6, 0, -14, 0, 2, 0, -26, -2, -2); K.feet(24, O2); K.hand(23, 'R', (.36, .16, 1.30), (-60, 0, 30), O2); K.hand(23, 'L', (.36, -.28, 1.00), (-16, 0, 10), O2)
K.body(26, O2, .02, -4, 0, 0, 0, -4, -8, -10, 2, 2); K.hand(26, 'R', (.26, -.12, 1.60), (-80, 0, 0), O2); K.hand(28, 'R', (.16, -.14, 1.62), (-84, 0, -20), O2)
K.body(29, O2, .03, -4, 0, 4, 0, -4, -8, 22, 2, 2); K.hand(30, 'R', (.32, -.04, 1.56), (-70, 0, 10), O2); K.hand(29, 'L', (.42, -.08, 1.00), (-10, 0, 40), O2)
K.body(HITF, O2, -.12, 15, 0, 14, -.06, 8, 8, 26, -14, -10); K.hand(HITF, 'R', (.10, -.56, 1.02), (8, 0, -6), O2); K.body(36, O2, -.14, 12, 0, 8, .02, 6, 6, 14, -12, -9); K.hand(36, 'R', (.20, -.42, .96), (0, 0, -4), O2)
K.body(40, O2, -.16, 2, 0, -8, .12, 2, -2, -14, -4, -4); K.hand(40, 'R', (.32, -.12, .96), (-6, 0, 6), O2); K.body(45, O2, -.15, 2, 0, -8, .13, 2, -2, -16, -4, -4); K.hand(45, 'R', (.34, -.06, .98), (-10, 0, 8), O2)
K.foot(HITF - 4, 'L', O2); K.foot(HITF - 2, 'L', O2, y=-.10, z=.10, pitch=12); K.foot(HITF, 'L', O2, y=-.20); K.foot(52, 'L', O2, y=-.20); K.foot(52, 'R', O2)
K.ears(24, -6, 8, 0); K.ears(30, 2, 12, -6); K.ears(HITF + 1, -16, 0, 14); K.ears(44, -8, 4, 4)
K.body(50, O2, -.13, 6, 0, 0, .04, 3, 2, 0, -7, -5); K.hand(50, 'R', (.36, .02, .98), (-8, 0, 10), O2); K.hand(50, 'L', (.34, -.18, .92), (0, 0, 20), O2)
c = mid(O2, O0)
K.body(54, mid(O2, O0, .10), .02, 0, 0, 0, 0, 0, -2, 0, 0, 0); K.body(59, c, .36, -2, 0, 0, 0, 0, -2, 0, 0, 0); K.body(64, mid(O2, O0, .97), -.03, 7, 0, 0, 0, 3, 3, 0, -6, -5)
K.foot(54, 'L', O2, y=-.10, pitch=8); K.foot(54, 'R', O2, pitch=8); K.foot(59, 'L', c, y=-.10, z=.42, pitch=0); K.foot(59, 'R', c, y=.06, z=.46, pitch=14); K.feet(64.5, O0)
K.hand(59, 'L', (.40, -.14, 1.20), (-10, 0, 30), c); K.hand(59, 'R', (.38, .0, 1.12), (0, 0, 10), c); K.ears(59, 6, 4, -8); K.ears(65, -10, 0, 6)
K.body(67, O0, -.11, 6, 0, 0, 0, 3, 3, 0, -6, -5); K.home(68)
T_ = V(0, -3.55, .95)


def curve(f, H):
    """Where the whip is at frame f, seen from his hand."""
    az = float(np.interp(f, [20, 23, 26, 29, 31, HITF], [-400, -372, -262, -122, -40, 6]))
    grow = float(smoothstep(f, 19, 25))
    A_ = flung(H, az, 115 - 60 * float(smoothstep(f, 30, HITF)), WL * (.30 + .55 * grow), -.18 * grow)
    sq = .40 - .05 * float(smoothstep(f, 36, 42)) + .012 * math.sin(f * 2.2) * float(smoothstep(f, 38, 40) * (1 - smoothstep(f, 45, 46)))
    B_ = wrapped(H, T_, sq, 1.45, 1.30, .72)
    b = float(smoothstep(f, 30.5, HITF))
    J = A_ * (1 - b) + B_ * b
    e = float(smoothstep(f, 45, 50))
    if e > 0:
        J = J * (1 - e) + pulled(H, 2.6 * (1 - float(smoothstep(f, 46, 57)))) * e
    return J


def with_whip(f, W):
    H = at_(W, 'hand.R', GR + V(0, 0, .10))
    on_ = float(smoothstep(f, 19, 23) * (1 - smoothstep(f, 54, 58)))
    out = tuck(W) if on_ < .01 else lash(curve(f, H), max(on_, .002))
    c_ = 1 - float(smoothstep(f, 18, 22) * (1 - smoothstep(f, 53, 58)))
    R, l, k = W['hand.R'][0].T @ W['coil'][0], np.zeros(3), 1.0
    out['coil'] = (R, l, max(c_, .01))
    return join(f, W, L, out)


WORLD = mo.clip('attack', L, K, after=with_whip, hit=HITF)
tips = {f: curve(f, at_(WORLD[f], 'hand.R', GR + V(0, 0, .10))) for f in range(18, 60)}
print('claw: hand at the hit', at_(WORLD[HITF], 'hand.R', GR).round(2), 'stretch', max(np.linalg.norm(np.diff(t, axis=0), axis=1).max() / (WL / NW) for f, t in tips.items() if f < 46).__round__(2))


def flakes(pts, dirs, size, cols, al=.95, fat=.45, heart=WHITE_):
    """Petals and thorns of light: slim or round leaves, two crossed so that they show from all sides."""
    v, f, c, a = [], [], [], []
    for i, (p, d) in enumerate(zip(pts, dirs)):
        d = unit(d); e = unit(np.cross(d, (.3, .5, .81))); g_ = np.cross(d, e)
        k = size * (.6 + .7 * ((i * .618) % 1))
        for w in (e, g_):
            n = len(v)
            v += [p - d * k * .9, p - d * k * .2 + w * k * fat, p + d * k * .6 + w * k * fat * .7, p + d * k * 1.1, p + d * k * .6 - w * k * fat * .7, p - d * k * .2 - w * k * fat, p]
            f += [(n + j, n + (j + 1) % 6, n + 6) for j in range(6)]
            c += [cols[i % len(cols)]] * 6 + [heart]; a += [al * .8] * 6 + [al]
    return fxgeo(v, f, c, a)


rnd = np.random.RandomState(7)
NS = 5
fr = np.linspace(22.5, HITF - .3, 14 * NS + 1); F = np.arange(20, HITF + 1)
E_ = [np.array([tips[f][j] for f in F]) for j in (NW, 12)]
pa, pb = (np.stack([pchip(F.astype(float), e[:, i], fr) for i in range(3)], 1) for e in E_)
for i in range(NS):                                                         # the circle: a band of light on the true path of the tip, with petals and thorns that fly off it
    s_ = slice(14 * i, 14 * i + 15); a, b = pa[s_], pb[s_]; k = np.linspace(0, 1, len(fr))[s_][:, None]
    P = np.stack([a + (a - b) * .06, a, a + (b - a) * (.12 + .10 * k), a + (b - a) * (.30 + .40 * k)])
    al = np.minimum(1, .25 + k[:, 0])
    anchor(f'fx_sweep{i}', a.mean(0))
    m.add(fxgeo(P.reshape(-1, 3), grid(P), [GLOW] * 15 + [WHITE_] * 15 + [LEAFC] * 15 + ['#3f9a3a'] * 15, np.concatenate([al * .4, al, al * .7, al * 0])), f'fx_sweep{i}')
    j = rnd.randint(0, 15, 16); Q = a[j] + (b[j] - a[j]) * rnd.uniform(-.15, .5, 16)[:, None] + rnd.normal(0, .07, (16, 3))
    tan = np.gradient(a, axis=0)[j]
    m.add(flakes(Q, tan + rnd.normal(0, .3, (16, 3)) * np.linalg.norm(tan, axis=1)[:, None], .060, (PETAL, WHITE_, GL2)), f'fx_sweep{i}')
    Q = a[j[:8]] + rnd.normal(0, .10, (8, 3))
    m.add(flakes(Q, tan[:8], .085, (LEAFC, GLOW), .95, .16), f'fx_sweep{i}')


def curls(name, c, R, n=6, col=DUST, w=.15, up=.30, turn=.8, al=.85, mid_='#fbf3dc'):
    """Dust and grass thrown outwards: low curling strokes on the ground, never a cloud."""
    for j in range(n):
        a = 2 * math.pi * j / n + .3 + np.linspace(0, turn, 8)
        q = R * (.45 + .75 * np.linspace(0, 1, 8) ** 1.1)
        P = np.stack([q * np.cos(a), q * np.sin(a), .02 + R * up * np.linspace(0, 1, 8) ** 2], 1) + V(*c)
        m.add(ribbon(P, R * w, (0, 0, 1), col, mid_, al, (.25, 1), 3), name)


for i, o in enumerate((O1, O2, O0)):
    c = V(o[0], o[1], .03); anchor(f'fx_hop{i}', c); curls(f'fx_hop{i}', c, .48, 6)
BLOW = V(0, -3.45, 1.0)
tilt = lambda g: g.aim((0, 0, 0), (0, .45, .89), (0, -.89, .45))
for n in ('fx_star', 'fx_ring', 'fx_thornA', 'fx_petalA', 'fx_petalB'):
    anchor(n, BLOW)
anchor('fx_wrap', T_)
m.add(tilt(star(.90, .15, 4, 45, '#ffffff', GL2)).move(*BLOW), 'fx_star'); m.add(tilt(star(.62, .15, 4, 0, '#ffffff', LEAFC)).move(*(BLOW + V(0, .03, .02))), 'fx_star')
m.add(tilt(hoop(.75, .09, GLOW, WHITE_, .95, 60)).move(*BLOW), 'fx_ring')
for nm, n, R, sz, cc, ft in (('fx_thornA', 16, .75, .13, (LEAFC, GLOW), .15), ('fx_petalA', 26, .80, .080, (PETAL, WHITE_, GL2), .5), ('fx_petalB', 22, 1.0, .065, (WHITE_, PETAL), .5)):
    d = unit(rnd.normal(0, 1, (n, 3)) * (1, .7, 1) + V(0, 0, .25))
    m.add(flakes(BLOW + d * (R * rnd.uniform(.5, 1, n))[:, None], d if ft < .3 else rnd.normal(0, 1, (n, 3)), sz, cc, .95, ft), nm)
for q, (r0, col) in enumerate(((.52, LEAFC), (.58, GLOW))):                 # two bands of light that wind round with the whip
    th = np.linspace(0, 2 * np.pi * 1.2, 30) + q * np.pi
    m.add(ribbon(np.stack([r0 * np.cos(th), r0 * np.sin(th), np.linspace(.42, -.32, 30)], 1) + T_, .050, (0, 0, 1), col, WHITE_, .95, (.4, 1), 2), 'fx_wrap')
fx = []
for i in range(NS):
    f = float(fr[14 * i + 10])
    fx.append(dict(bone=f'fx_sweep{i}', start=f - 1, peak=f + .6, hold=f + 4 + .3 * i, end=f + 10))
for i, f in enumerate((12, 21, 64)):
    fx.append(dict(bone=f'fx_hop{i}', start=f - 1, peak=f + 4, hold=f + 5, end=f + 11, rot=lambda f_, f=f: (0, 0, 4 * (f_ - f))))
fx += [dict(bone='fx_star', start=HITF - 1.5, peak=HITF, hold=HITF + 2, end=HITF + 8, scale=1.1), dict(bone='fx_ring', start=HITF - 1, peak=HITF + 6, hold=HITF + 7, end=HITF + 12, scale=1.4), dict(bone='fx_wrap', start=HITF - 1, peak=HITF + 3, hold=43, end=48, rot=lambda f: (0, 0, 16 * (f - HITF)), scale=lambda f: 1.06 - .008 * (f - HITF)),
       dict(bone='fx_thornA', start=HITF - 1, peak=HITF + 4, hold=HITF + 5, end=HITF + 11, scale=1.25), dict(bone='fx_petalA', start=HITF, peak=HITF + 7, hold=HITF + 9, end=HITF + 18, scale=1.2, loc=lambda f: (0, 0, -.012 * (f - HITF)), rot=lambda f: (0, 0, 2 * (f - HITF))),
       dict(bone='fx_petalB', start=HITF + 6, peak=HITF + 12, hold=HITF + 14, end=HITF + 23, scale=1.15, loc=lambda f: (0, 0, -.010 * (f - HITF)), rot=lambda f: (0, 0, -2 * (f - HITF)))]
mo.clip('attack', L, K, after=with_whip, fx=fx, hit=HITF)

# ================================================================ defend: he stamps, and a thicket of bramble springs up in an arch before him
K = Keys()
DL, GA, GB, BK, ST = 62, 13, 43, 27, 8
K.body(4, z=.03, pitch=-2, roll=4, chest=-4, neck=2, head=2); K.foot(2, 'R'); K.foot(5, 'R', y=-.06, z=.30, pitch=16); K.foot(ST, 'R', x=-.05, y=-.02); K.foot(GB + 4, 'R', x=-.05, y=-.02); K.foot(GB + 7, 'R', x=-.02, z=.06, pitch=8); K.foot(GB + 10, 'R')
K.ears(4, 10, 4, -8); K.ears(ST + 1, -16, 0, 10); K.ears(16, 2, 8, 0); K.ears(BK + 1, -18, -2, 10); K.ears(36, 0, 8, 0); K.ears(GB, 0, 6, 0)
for f, y, z in ((ST + 1, .02, -.14), (16, .05, -.13), (BK - 1, .05, -.13), (BK + 2, .12, -.17), (36, .05, -.13), (GB, .05, -.13)):
    K.body(f, z=z, dy=y, pitch=8, yaw=6, spine=5, chest=4, twist=8, neck=-8, head=-8)
for f in (ST + 1, 16, GB):
    K.hand(f, 'L', (.24, -.36, .98), (-34, 0, 4)); K.hand(f, 'R', (.36, .06, .84), (0, 0, 12))
K.body(GB + 11); K.home(GB + 11)
AY = -.66


def arch(i, a0, a1, h, y, r, lean, seed, skew=1.0, y1=None):
    """One long shoot that leaves the ground, bows over and roots again, with thorns, leaves and flowers."""
    n_ = f'fx_arch{i}'
    t = np.linspace(0, 1, 23); w = np.sin(np.pi * t)
    w = np.sin(np.pi * t ** skew); y1 = y if y1 is None else y1
    P = np.stack([a0 + (a1 - a0) * (.5 - .5 * np.cos(np.pi * t)) + .075 * np.sin(t * 13 + seed) * w ** .5, y + (y1 - y) * t + lean * w + .060 * np.cos(t * 11 + seed) * w ** .5, -.05 + h * w ** .92 + .045 * np.sin(t * 19 + seed) * w], 1)
    c_ = spline(P, 4); u_ = np.linspace(0, 1, len(c_)); q_ = u_ * 2 * np.pi * 6.5 + seed      # a thin runner climbs round it
    tt_ = unit(np.gradient(c_, axis=0)); s1 = unit(np.cross(tt_, V(0, 1, .01))); s2 = np.cross(s1, tt_)
    k_ = u_ < (.72, .60, .85, .5)[i % 4]
    Q = c_ + (s1 * np.cos(q_)[:, None] + s2 * np.sin(q_)[:, None]) * (r * 1.05 + .012 + .030 * np.sin(u_ * 23 + seed)[:, None] ** 2)
    strand(Q[k_], np.interp(np.linspace(0, 1, k_.sum()), [0, .85, 1], [.0125, .0095, .004]).tolist(), n_, sides=6, res=1, paint=bark(*((VIO, VIO2), ('#33502a', G3), (WOOD, WOOD3), ('#33502a', G3))[i % 4]))
    strand(P, np.interp(t, [0, .06, .5, 1], [r * 1.30, r * 1.05, r * .72, r * 1.20]).tolist(), n_, sides=8, res=1, paint=bark(*(((WOOD, WOOD2), (VIO, VIO2), ('#33502a', G2), (WOOD, WOOD2))[i % 4])))
    T = unit(np.gradient(P, axis=0)); g0 = np.cumsum(np.full(23, 2.4)) + seed
    S_ = unit(np.cross(T, V(0, 1, 0))); U_ = np.cross(S_, T)
    d = S_ * np.cos(g0)[:, None] + U_ * np.sin(g0)[:, None]
    for j in range(1, 22):
        if j % 4 == 2:
            put_leaf(P[j] + d[j] * r * .5, d[j] + T[j] * .5, V(0, -1, .5), .20, .115, (0, 1, 3)[j % 3], None, n_, False)
        elif j % 4 == 0:
            o = unit(d[j] * (1, .3, 1) + V(0, -.9, 0)); bloom(P[j] + o * r * 1.1, o, .062, n_)
        else:
            thorn(P[j] + d[j] * r * .5, d[j], T[j], .075, n_)


for i in range(4):
    anchor(f'fx_arch{i}', (0, AY, 0))
arch(0, -.92, .80, 1.70, AY, .033, -.05, 0, .86, AY - .16); arch(1, -.62, 1.02, 1.62, AY - .16, .029, .06, 2.2, 1.22, AY + .04)
arch(2, -1.04, .66, .98, AY + .02, .028, -.12, 4, .80, AY - .10); arch(3, -.40, .94, .74, AY - .14, .026, -.04, 6.4, 1.25, AY - .02)
curls('fx_stamp', P0_, .75, 8, LEAFC, .12, .22, .7, .9, '#f2ffd8')
for nm, R, w, cc in (('fx_floor', 1.02, .09, LEAFC),):
    m.add(hoop(R, w, cc, WHITE_, .85, 72).move(*P0_), nm)
BL = V(0, -1.05, 1.0)
anchor('fx_block', BL); anchor('fx_blockring', BL)
m.add(star(.70, .12, 4, 45, '#ffffff', GL2).move(*BL), 'fx_block'); m.add(star(.48, .12, 4, 0, '#ffffff', LEAFC).move(*(BL + V(0, -.02, 0))), 'fx_block')
m.add(hoop(.55, .08, GLOW, '#ffffff', 1, 56).rot(90, 0, 0).move(*(BL + V(0, .02, 0))), 'fx_blockring')


def sprout(i):
    f0, f1 = 7.5 + 1.2 * i, 13 + 1.1 * i
    z = lambda f: float(smoothstep(f, f0, f1) * (1 - smoothstep(f, GB - 1 + i, GB + 6 + i))) + .10 * math.sin(math.pi * min(max((f - f1) / 6, 0), 1)) * math.exp(-max(f - f1, 0) / 5)
    k = lambda f: math.exp(-max(f - BK, 0) / 4) * math.sin(max(f - BK, 0) * 1.5)
    return dict(bone=f'fx_arch{i}', start=7, peak=7.2, hold=GB + 7 + i, end=GB + 7.5 + i, scale=lambda f: (.45 + .55 * min(z(f) * 1.2, 1), .6 + .4 * min(z(f), 1), max(z(f), .001)), rot=lambda f: (-6 * k(f) * (1 + .3 * i), 2 * k(f), 0))


fx = [sprout(i) for i in range(4)] + [dict(bone='fx_stamp', start=ST - 1, peak=ST + 5, hold=ST + 6, end=ST + 12, scale=1.2, rot=lambda f: (0, 0, 4 * (f - ST))), dict(bone='fx_floor', start=ST - 1, peak=ST + 6, hold=ST + 7, end=ST + 14, scale=1.1),
      dict(bone='fx_block', start=BK - 2, peak=BK, hold=BK + 2, end=BK + 7), dict(bone='fx_blockring', start=BK - 1, peak=BK + 5, hold=BK + 6, end=BK + 12, scale=1.4), dict(bone='fx_petalA', start=BK - 1, peak=BK + 6, hold=BK + 8, end=BK + 17, loc=lambda f: tuple(BL - BLOW - V(0, 0, .02 * (f - BK))), scale=.85)]
mo.clip('defend', DL, K, fx=fx, after=lambda f, W: join(f, W, DL, tuck(W)), guard=(GA, GB))

# ================================================================ summon: a burrow opens, first the ears, then a leap with a full turn, down on tiptoe
SL, UP0, UP1, OFF, LAND = 58, 4, 10, 17, 35
n = 40                                                                      # the burrow: turned earth round a dark mouth, with grass at its edge
a = np.linspace(0, 2 * np.pi, n, endpoint=False)
rows = []
for r_, z_ in ((.26, .012), (.29, .055), (.34, .110), (.41, .125), (.49, .085), (.56, .035), (.60, .004)):
    w_ = 1 + .05 * np.sin(a * 5 + r_ * 20) + .03 * np.sin(a * 9)
    rows.append(np.stack([r_ * w_ * np.cos(a), r_ * w_ * np.sin(a), z_ * (1 + .28 * np.sin(a * 7 + r_ * 9)) + .002], 1))
P = np.array(rows)
g = Geo(P.reshape(-1, 3), grid(P, True), sharp=180)
if (g.normals()[:, 2].sum()) < 0:
    g.f = [q[::-1] for q in g.f]
m.bones['fx_rim'] = (V(0, 0, 0), V(0, 0, .1), 'root'); m.bones['fx_hole'] = (V(0, 0, 0), V(0, 0, .1), 'root')
m.add(painted(g.surface('smooth'), lambda p, q: lay(lay(ramp(p[:, 2], (0, WOOD), (.07, WOOD2), (.14, WOOD3)), WOOD, (np.sin(p[:, 0] * 70 + np.sin(p[:, 1] * 50)) * np.sin(p[:, 1] * 64) > .45) * .5), INK, smoothstep(-np.hypot(p[:, 0], p[:, 1]), -.33, -.27)), 'cloth'), 'fx_rim')
m.add(lathe([(.30, 0), (.15, 0), (0, 0)], 32, 1, 180).move(0, 0, .010).paint(INK).use('cloth'), 'fx_rim')
for i in range(20):
    b = 2 * np.pi * (i + .3 * (i % 3)) / 20; d = V(math.cos(b), math.sin(b), 0)
    put_leaf(d * (.40 + .05 * (i % 2)) + V(0, 0, .09), d * .8 + V(0, 0, .75 - .3 * (i % 2)), V(0, 0, 1) - d * .4, .20 + .05 * (i % 3), .085, (0, 1, 2)[i % 3], None, 'fx_rim', False, droop=.06)
for i in range(5):
    b = 2 * np.pi * (i + .5) / 5; bloom(V(math.cos(b) * .47, math.sin(b) * .47, .13), V(math.cos(b) * .4, math.sin(b) * .4, 1), .045, 'fx_rim')
for j in range(5):                                                          # wind of the turn: rising strands
    b = 2 * np.pi * j / 5 + np.linspace(0, 2.4, 10)
    m.add(ribbon(np.stack([.62 * np.cos(b), .62 * np.sin(b), np.linspace(.1, 1.3, 10)], 1), .035, (0, 0, 1), (LEAFC, GL2)[j % 2], WHITE_, .9, (.2, 1), 3), 'fx_swirl')
    m.add(flakes(np.stack([.66 * np.cos(b[2:9:2]), .66 * np.sin(b[2:9:2]), np.linspace(.25, 1.2, 4)], 1), rnd.normal(0, 1, (4, 3)), .060, (PETAL, LEAFC), .95, .4), 'fx_swirl')


def rise(f):
    """(turn, place, size) of all of him."""
    s0 = .02 + .30 * float(smoothstep(f, UP0, UP1)); s_ = s0 + (1 - s0) * float(smoothstep(f, OFF - 1, OFF + 7))
    t = np.clip((f - OFF) / (LAND - OFF), 0, 1)
    return rotm(0, 0, -360 * (1 - float(smoothstep(t, .02, .96)))), V(0, 0, 4 * t * (1 - t) * .95 + .02), s_


K = Keys()
for f in (0, OFF - 1):
    K.body(f, z=-.22, pitch=14, spine=10, chest=10, neck=-8, head=-6); K.hand(f, 'L', (.22, -.26, .74), (0, 0, 0)); K.hand(f, 'R', (.24, -.10, .76), (0, 0, 0))
for f, u, t_ in ((0, 46, 10), (UP1, 46, 10), (12, 40, 0), (14, 48, 12), (OFF, 44, 8), (OFF + 7, -8, 6), (LAND - 4, 14, -10), (LAND + 2, -14, 12), (46, 6, 0)):
    K.ears(f, u, 4, t_)
for f, k in ((0, 2.1), (OFF - 1, 2.1), (OFF + 6, 1)):
    for q in 'LR':
        K.at(f, **{EB[q][0]: dict(scale=k)})
K.body(OFF + 3, z=.02, pitch=4, spine=0, chest=-4); c_ = (OFF + LAND) / 2
K.body(c_, z=0, pitch=8, spine=6, chest=4, neck=-6, head=-6); K.hand(c_, 'L', (.44, -.06, 1.06), (-10, 0, 50)); K.hand(c_, 'R', (.42, .04, 1.00), (0, 0, 20))
K.foot(OFF, 'L'); K.foot(OFF, 'R'); K.foot(c_, 'L', y=.02, z=.26, pitch=20); K.foot(c_, 'R', y=.10, z=.34, pitch=40); K.foot(LAND - 2, 'L', z=.02, pitch=24); K.foot(LAND - 2, 'R', z=.03, pitch=24); K.foot(LAND + 3, 'L'); K.foot(LAND + 3, 'R')
K.body(LAND, z=.02, pitch=2, chest=-2); K.body(LAND + 4, z=-.15, pitch=10, spine=5, chest=5, neck=-8, head=-6); K.hand(LAND + 4, 'L', (.36, -.26, .86), (4, 0, 26)); K.hand(LAND + 4, 'R', (.38, .06, .84), (0, 0, 14))
K.body(LAND + 13, z=.01); K.home(LAND + 14)


def appear(f, W):
    R, p, k = rise(f)
    out = join(f, W, SL, tuck(W, (R, p * (f < LAND) , k)))
    if f < LAND:
        out['turn'] = (R, p, k)
    return out


fx = [dict(bone='fx_rim', start=0, peak=4, hold=25, end=33, scale=lambda f: (1, 1, 1)), dict(bone='fx_swirl', start=OFF, peak=OFF + 5, hold=LAND - 7, end=LAND, rot=lambda f: (0, 0, 17 * (f - OFF)), loc=(0, 0, .15)),
      dict(bone='fx_stamp', start=OFF - 1, peak=OFF + 5, hold=OFF + 6, end=OFF + 12, scale=1.05, rot=lambda f: (0, 0, 4 * (f - OFF))), dict(bone='fx_hop2', start=LAND - 1, peak=LAND + 5, hold=LAND + 6, end=LAND + 12, scale=1.3, rot=lambda f: (0, 0, 4 * (f - LAND))),
      dict(bone='fx_petalB', start=LAND - 9, peak=LAND - 1, hold=LAND + 3, end=LAND + 14, scale=.9, loc=lambda f: tuple(V(0, 0, 1.1 - .018 * (f - LAND + 9)) - BLOW), rot=lambda f: (0, 0, 2 * f))]
mo.clip('summon', SL, K, fx=fx, after=appear)
mo.again()

if '--count' in sys.argv:
    from collections import Counter
    C_ = Counter()
    for g in m.parts:
        C_[(g.mat[:9], len(g.v))] += sum(len(f) - 2 for f in g.f)
    print('\n'.join(f'{v:7d} {k}' for k, v in C_.most_common(18)), '\n', sum(C_.values()), 'fx', sum(sum(len(f) - 2 for f in g.f) for g in m.parts if g.fx))
    sys.exit()
if __name__ == '__main__':
    m.finish(soft=1, ao=.35, ao_dist=.20, ao_tint='#2a3a30', card=dict(clip='idle', frame=0, yaw=36, pitch=-3, zoom=1.06, shift=(-.01, -.045)))
