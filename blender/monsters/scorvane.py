"""Scorvane, Cliff Drake: a low, broad, wingless drake that carries a tower shield of layered red horn over head and neck, amber fire in its cracks.

Kit first (soft bodies, paint, motion, shapes; the same as in ankylord), then skeleton, body, crest, head, tail, effects, clips.
The crest is three plates (`tier`), each on its own bone, drawn on one curved sheet `C(x, b)`: x metres across, b from the brow (0) to the top (1).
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
m = Figure('scorvane', 'Scorvane, Cliff Drake', deck='Dragon', role='small', attribute='EARTH', type='Dragon', level=3,
           atk=1200, defense=1900, accent='#ffb02e', range='melee', reach=3.3,
           lore='The masons counted it as part of the cliff and built the gatehouse against its brow. '
                'It let them finish the roof before it stood up.')
_BONES = m.bones
RED, RED2, RED3 = '#a81f27', '#c8302c', '#5e0f1c'              # crimson hide
HORN, HORN2, HORN3 = '#a01a22', '#cc3329', '#430a14'           # the red horn of crest and plates
RIM, RIM2 = '#cf9248', '#7a3420'                               # worn horn at the edges
BELLY, BELLY2 = '#d99a78', '#a85a4a'
AMB, AMB2, AMB3 = '#ffa51e', '#ffe08a', '#e0560f'
CLAW, CLAW2, INK = '#4a2a2c', '#e8cdb4', '#1c0b10'

# ---------------------------------------------------------------- skeleton
HP, HK = V(0, -1.10, .98), 1.22                               # the head is drawn at one size and made larger about its nape
hd = lambda *p: tuple(HP + (V(*p) - HP) * HK)
unhd = lambda p: (p - HP) / HK + HP
hr = lambda r: tuple(q * HK for q in r) if isinstance(r, tuple) else r * HK
HEll = lambda c, r, k=.1: Ell(hd(*c), hr(r), k=k * HK, bones=['head'])
HLimb = lambda path, r, k=.1, b='head': Limb([hd(*q) for q in path], [hr(q) for q in r], k=k * HK, bones=[b])
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .70, .90), (0, .10, .98), 'root')
m.bone('chest', (0, .10, .98), (0, -.65, 1.0), 'hips')
m.bone('neck', (0, -.72, 1.0), (0, -1.08, 1.0), 'chest')
m.bone('head', (0, -1.08, 1.0), hd(0, -1.75, .88), 'neck')
m.bone('jaw', hd(0, -1.20, .90), hd(0, -1.72, .78), 'head')
m.chain('arm', [(.62, -.48, .98), (.90, -.36, .56), (.87, -.52, .20)], 'chest', '.L')
m.bone('hand.L', (.87, -.52, .20), (.87, -.84, .07), 'arm2.L')
m.chain('leg', [(.52, .74, .86), (.77, .56, .50), (.75, .84, .20)], 'hips', '.L')
m.bone('foot.L', (.75, .84, .20), (.75, .54, .07), 'leg2.L')
EYE, ER = V(*hd(.205, -1.475, .985)), .080
ED = unit((.62, -.78, .06))
m.bone('lid.L', tuple(EYE), tuple(EYE + V(.05, 0, 0)), 'head')
m.mirror_bones()
TAIL = [(0, 1.10, .82), (0, 1.38, .70), (0, 1.67, .59), (0, 1.95, .51), (0, 2.21, .47), (0, 2.45, .48)]
tail = m.chain('tail', TAIL, 'hips')
TIP = V(0, 2.78, .54)
m.bone('club', TAIL[-1], tuple(TIP), tail[-1])

# ---------------------------------------------------------------- body: one skin
torso = Ell((0, -.10, .90), (.72, .92, .45), k=.2, bones=['chest'])
hump = Ell((0, -.46, 1.02), (.66, .50, .30), k=.22, bones=['chest'])
rump = Ell((0, .66, .85), (.58, .66, .39), k=.25, bones=['hips'])
neck = Limb([(0, -.55, 1.0), (0, -.85, 1.0), (0, -1.10, 1.0), (0, -1.30, 1.0)], [(.50, .30, .37), (.41, .27, .32), (.36, .25, .27), (.31, .20, .20)], k=.18, bones=['chest', 'neck', 'head'])
stem = Limb([(0, -1.12, 1.04), (0, -1.36, 1.28), (0, -1.45, 1.58), (0, -1.36, 1.82)], [(.33, .24), (.30, .20), (.25, .15), (.17, .09)], k=.20, bones=['head'], up=(0, -1, .3))
tl = Limb([(0, .85, .86), *TAIL, tuple(TIP)], [(.50, .35, .36), (.42, .31, .32), (.35, .27, .28), (.29, .235, .24), (.24, .20), (.20, .175), (.175, .155), .14], k=.2, bones=['hips', *tail, 'club'], up=(0, .2, .95))
arm = Limb([(.54, -.52, 1.0), (.77, -.46, .82), (.905, -.37, .58), (.885, -.46, .34), (.87, -.55, .20)], [(.28, .32), (.27, .30), (.225, .235), (.190, .20), (.195, .195)], k=.12, bones=['arm1.L', 'arm2.L', 'hand.L'], up=(0, -1, .2), soft=.7)
paw = Ell((.87, -.65, .10), (.215, .245, .10), k=.09, bones=['hand.L'])
leg = Limb([(.44, .74, .88), (.65, .62, .70), (.775, .57, .50), (.755, .72, .34), (.75, .82, .20)], [(.27, .37), (.26, .34), (.205, .23), (.170, .18), (.175, .18)], k=.12, bones=['leg1.L', 'leg2.L', 'foot.L'], up=(0, -1, .2), soft=.7)
foot = Ell((.75, .71, .095), (.20, .235, .095), k=.09, bones=['foot.L'])
skull = HEll((0, -1.30, 1.00), (.255, .27, .175))
cheeks = HEll((.185, -1.24, .935), (.13, .19, .125))
muzzle = HLimb([(0, -1.34, .965), (0, -1.54, .930), (0, -1.72, .900), (0, -1.85, .855)], [(.215, .145, .09), (.180, .120, .075), (.140, .098, .065), (.085, .062, .06)])
brow = HLimb([(.07, -1.62, 1.040), (.165, -1.555, 1.085), (.250, -1.43, 1.080), (.270, -1.30, 1.04)], [.034, .046, .048, .034], .05)
body = Body(torso, hump, rump, neck, stem, tl, *two(arm, paw, leg, foot), skull, *two(cheeks), muzzle, *two(brow), *two(Ell(EYE - ED * .02, ER * 1.12, k=.04, bones=['head'])))
skin = body.mesh(.034, relax=30, tau=.06)


def scales(u, v):
    """Round scales in shifted rows, u along the body, v round it, both in scale widths -> (0 rim .. 1 middle, near the free end)."""
    best, end = np.zeros(len(u)), np.zeros(len(u))
    for k in (0, 1):                                            # the scale of this row, and the one of the row before that covers it
        r = np.floor(u) - k
        fu, fv = u - r, (v + .5 * (r % 2)) % 1 - .5
        d = np.hypot((fu - .55) / 1.0, fv / .62)
        on = d < .95
        best = np.where(on, np.clip((.95 - d) / .30, 0, 1), best); end = np.where(on, fu / 1.5, end)
    return best, end


def skin_paint(p, q):
    n = len(p)
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    c = ramp(p[:, 2], (.0, RED3), (.50, RED), (1.30, RED2))
    tt, ta, tr = tl.coords(p)
    # scales: soft, large, in even rows; they run along the back, round the flanks and down the tail
    ang = np.where(p[:, 1] > 1.0, np.radians(ta), np.arctan2(p[:, 0], p[:, 2] - .72))
    wide = np.interp(p[:, 1], [-1.0, 0, 1.0, 2.6], [16, 18, 16, 14])
    sc, en = scales(p[:, 1] / np.interp(p[:, 1], [-1, 0, 1.2, 2.6], [.105, .115, .105, .075]), ang / (2 * np.pi) * np.round(wide))
    sc2, en2 = scales(-p[:, 2] / .085, np.arctan2(a[:, 0] - .82, -(p[:, 1] - np.where(p[:, 1] < .1, -.45, .70))) / (2 * np.pi) * 11)
    limb_ = (a[:, 0] > .62) & (p[:, 2] < .78)
    sc, en = np.where(limb_, sc2, sc), np.where(limb_, en2, en)
    calm = smoothstep(-p[:, 1], -1.30 - .3, 1.05) * 0 + (p[:, 1] > -1.12) * smoothstep(p[:, 2], .16, .30)
    c = lay(c, RED3, .70 * (1 - sc) * calm)
    c = lay(c, '#f2705a', .30 * sc * np.clip(en - .25, 0, 1) * calm)
    belly = ramp(p[:, 2], (.35, BELLY2), (.95, BELLY))
    low = edge(.62 + .12 * smoothstep(-p[:, 1], .2, .9) - p[:, 2], .008) * (a[:, 0] < .50) * (p[:, 1] < 1.0) * (p[:, 1] > -.95)
    throat = edge(.845 - p[:, 2], .006) * (p[:, 1] < -.85) * (a[:, 0] < .30)
    under = edge((np.abs(ta) - 128) * rad(1) * np.minimum(tr, .3), .008) * (p[:, 1] >= .98)
    low = np.maximum(np.maximum(low, throat), under)
    c = lay(c, belly, low)
    c = lay(c, BELLY2, .75 * edge(.035 - np.abs((p[:, 1] / .17 % 1) - .5), .02) * low)
    c = lay(c, RED3, .70 * (a[:, 0] > .50) * smoothstep(-p[:, 2], -.40, -.10))
    # head: dark mask round the eyes, dark beak
    e = np.linalg.norm((a - EYE) @ frame_of(ED, (0, 0, 1)) * (0, 1, 1), axis=1)
    h = p[:, 1] < -1.18
    c = lay(c, INK, edge(ER * 1.28 - e, .010) * (np.linalg.norm(a - EYE, axis=1) < .19) * h)
    p = unhd(p)
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    bk = smoothstep(-p[:, 1] + .55 * (.93 - p[:, 2]), 1.62, 1.76)
    c = lay(c, ramp(-p[:, 1], (1.6, RED3), (1.85, CLAW)), bk * h)
    c = lay(c, INK, edge(1 - np.linalg.norm((a - (.055, -1.775, .925)) / (.018, .036, .013), axis=1), .14) * h)
    return c


painted(skin, skin_paint)
m.add(skin)


# ---------------------------------------------------------------- horn plates that lie on the skin, one over the other along the back
def horn_paint(crack=None, r0=.80):
    """Red horn: dark in the middle of its root, bright towards the worn pale rim, two growth lines. q = (rr, v, side)."""
    def fn(p, q):
        r = q[:, 0]
        c = ramp(r, (0, HORN), (.55, HORN), (.80, HORN2), (1, HORN2))
        c = lay(c, HORN3, .85 * smoothstep(-q[:, 1], .15, 1.0))
        for x in (.62, .74):
            c = lay(c, HORN3, .75 * edge(.011 - np.abs(r - x), .006))
        c = lay(c, ramp(r, (.935, RIM2), (.965, RIM), (1, '#e6b468')), edge(r - .945, .005))
        if crack:                                               # the inner side: calm wine red, ribs that fan out from the neck
            i = ramp(r, (0, '#a8282e'), (.8, '#c83c3a'), (.95, RIM2), (1, RIM))
            f = p[:, 0] / (.42 + .30 * np.clip(q[:, 1], -1, 1))
            for x in (-.72, -.36, 0, .36, .72):
                i = lay(i, '#ec7058', edge(.030 - np.abs(f - x), .012) * edge(.88 - r, .02))
            c = np.where((q[:, 2] < 0)[:, None], i, c)
        return c
    return fn


def ridges(x, w):
    """Three soft ridges that run along a horn plate of half width w."""
    return sum(np.exp(-((x - q * .44 * w) / (.085 * w)) ** 2) * (1.0 if q == 0 else .75) for q in (-1, 0, 1))


def saddle(y, w, l, h=.055, lift=.02, seams=()):
    """A broad plate across the back at y, half width w, half length l, with ridges and seams of light [(across, along) ...] on it."""
    c0, n0 = body.cast(V(0, y, 2.2), V(0, 0, -1))
    n0 = unit(n0[0] * (0, 1, 1))
    e1, e2 = V(1, 0, 0), np.cross(n0, V(1, 0, 0))                # e2 looks to the tail
    e2 = e2 * np.sign(e2[1])
    rb = max(.30, w * .86)

    def at(u, v, hh):
        """u, v from -1 to 1 across and along; hh over the skin."""
        ang = np.clip(u * w / rb, -1.2, 1.2)
        d = -(np.outer(np.cos(ang), n0) + np.outer(np.sin(ang), e1))
        x = c0[0] - n0 * rb + np.outer(v * l, e2) - d * (rb + .25)
        for _ in range(50):
            x = x + d * (body.big(x)[:, None] * .7)
        rr = np.clip(np.maximum(np.abs(u), np.abs(v)), 0, 1)
        return x - d * (hh * (h / .055) + lift + .050 * (v + 1) / 2 + .026 * ridges(u * w, w) * (1 - rr ** 4) * (hh > .02))[:, None], -d
    N = 72
    t = np.linspace(0, 2 * np.pi, N, endpoint=False)
    sx, sy = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .72, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .72
    rows, Q = [], []
    top_h = lambda r: .052 + .037 * (1 - r ** 2)
    for rr, hh in ((.98, -.03), (1, .010), (.985, .030), (.95, .044), *[(r, top_h(r)) for r in (.87, .77, .66, .54, .42, .30, .18, .08)]):
        rows.append(at(sx * rr * (1 + .10 * sy * rr), sy * rr * (1 + .16 * (1 - np.abs(sx)) ** 1.5 * (sy > 0)), np.full(N, hh))[0])
        Q.append(np.stack([np.full(N, rr), -sy * rr, np.ones(N)], 1))
    v = np.vstack(rows + [rows[-1].mean(0)[None]])
    k = len(rows)
    f = grid(np.array(rows), True) + [((k - 1) * N + i, (k - 1) * N + (i + 1) % N, k * N) for i in range(N)]
    g = Geo(v, f, sharp=180, mat='bone')
    if np.cross(v[f[-1][1]] - v[f[-1][0]], v[f[-1][2]] - v[f[-1][0]]) @ n0 < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.vstack(Q + [[[0, 0, 1]]])
    kd, names, w_ = body.weights(c0)
    hang = lambda g: (kd, names, np.repeat(w_, len(g.v), 0))
    g.w = hang(g)
    m.add(painted(g, horn_paint()))
    for wd, pts in seams:
        p = spline(np.array([(a, b, 0) for a, b in pts], float), 5)
        P, Nn = at(p[:, 0], p[:, 1], top_h(np.maximum(np.abs(p[:, 0]), np.abs(p[:, 1]))) + .004)
        for g in seam_(P, Nn, wd):
            g.w = hang(g)
            m.add(g)


def seam_(P, N, w):
    """A seam of amber light along points on the horn, thick in the middle, ending in a point -> [its dark bed, the light]."""
    T = unit(np.gradient(P, axis=0)); S = np.cross(T, N)
    q = np.linspace(0, 1, len(P)); ww = w * np.maximum(np.sin(np.pi * np.clip(q, .0, 1) ** .8), .06)
    out = []
    for kk, lift, col, mat in ((1.75, -.004, '#3a0a10', 'bone'), (1.0, .004, AMB, 'glow:' + AMB)):
        R = np.stack([P + S * (ww * kk * a)[:, None] + N * (lift + (ww * .55 * (1 - a * a)))[:, None] for a in (-1, -.5, 0, .5, 1)], 1)
        g = Geo(R.reshape(-1, 3), grid(R), sharp=180, mat=mat)
        if (g.normals()[len(P) // 2 * 5 + 2] @ N[len(P) // 2]) < 0:
            g.f = [f_[::-1] for f_ in g.f]
        g.paint(col)
        if mat != 'bone':
            g.tint(AMB2, np.tile([0, .5, 1, .5, 0], len(P)) * .8)
        out.append(g.surface('smooth'))
    return out


saddle(.70, .50, .40, .07, seams=[(.017, [(.02, -.72), (-.07, -.38), (.05, -.02), (-.05, .34), (.02, .74)]), (.012, [(.05, -.02), (.24, .12), (.32, .40)]), (.012, [(-.06, -.30), (-.27, -.18), (-.36, .10)])])
saddle(-.30, .66, .50, .08, seams=[(.020, [(-.02, -.74), (.06, -.40), (-.05, -.05), (.05, .34), (-.01, .78)]), (.014, [(.06, -.40), (.26, -.28), (.33, .02), (.50, .20)]), (.014, [(-.05, -.05), (-.24, .10), (-.30, .38), (-.46, .52)])])

# ---------------------------------------------------------------- the crest
MID = spline(np.array([(0, -1.70, 1.09), (0, -1.69, 1.42), (0, -1.58, 1.76), (0, -1.36, 2.06), (0, -1.06, 2.28)]), 30)
_d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(MID, axis=0), axis=1))]); CL = _d[-1]
_T = unit(np.gradient(MID, axis=0)); _N = np.cross(_T, V(1, 0, 0)); _N = _N * np.sign(_N[:, 1:2] * -1)      # out: forwards and up


def C(x, b, h=0.0):
    """Point and outward normal of the crest sheet, raised by h."""
    x, b = np.broadcast_arrays(np.asarray(x, float), np.asarray(b, float))
    s = np.clip(b, 0, 1) * CL
    g = lambda a: np.stack([np.interp(s, _d, a[:, j]) for j in range(3)], -1)
    M, T, N = g(MID) + ((b - np.clip(b, 0, 1)) * CL)[..., None] * g(_T), g(_T), g(_N)
    k = .80                                                     # how far the wings of the shield sweep back
    p = M + x[..., None] * V(1, 0, 0) - N * (k * x * x)[..., None]
    n = unit(N + (2 * k * x)[..., None] * V(1, 0, 0))
    return p + n * np.asarray(h, float)[..., None], n


CR = []


def tier(name, b0, b1, w0, w1, off, bulge, th=.050, n=80, ex=.46, keel=.034):
    """One plate of the shield from b0 to b1, half width w0 below and w1 above, off metres in front of the sheet."""
    t = np.linspace(0, 2 * np.pi, 4001)
    su, sv = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** ex, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** ex
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(su) * w1, np.diff(sv) * (b1 - b0) / 2 * CL))])      # even steps along the rim
    su, sv = (np.interp(np.linspace(0, d[-1], n, endpoint=False), d, a) for a in (su, sv))

    def at(rr, h, s_=1):
        v = sv * rr
        wd = w0 + (w1 - w0) * smoothstep(v, -1, .35)
        peak = .075 * (1 - np.abs(su * rr) ** 1.4) * v
        x = su * rr * wd                                         # three soft ridges run up the horn
        h = h + keel * (1 - rr ** 4) * sum(np.exp(-((x - q * (.24 + .06 * v)) / .050) ** 2) * (1.0 if q == 0 else .7) for q in (-1, 0, 1)) * (1 if s_ > 0 else -.6)
        return C(x, (b0 + b1) / 2 + v * (b1 - b0) / 2 + peak, off + h)[0]
    rows, Q = [], []
    prof = [(x, bulge * (1 - x * x) + th * .5, 1) for x in (.06, .16, .27, .38, .49, .60, .70, .79, .87)] + [(.945, th * .50 + bulge * .07, 1), (.985, th * .30, 1), (1.0, 0, 1), (.985, -th * .32, -1), (.94, -th * .5, -1)]
    prof += [(x, bulge * .8 * (1 - x * x) - th * .5, -1) for x in (.80, .55, .28, .10)]
    for rr, h, s in prof:
        rows.append(at(rr, h, s)); Q.append(np.stack([np.full(n, rr), sv * rr, np.full(n, s)], 1))
    k = len(rows)
    v = np.vstack(rows + [rows[0].mean(0)[None], rows[-1].mean(0)[None]])
    f = grid(np.array(rows), True) + [((i + 1) % n, i, k * n) for i in range(n)] + [((k - 1) * n + i, (k - 1) * n + (i + 1) % n, k * n + 1) for i in range(n)]
    g = outward(Geo(v, f, sharp=180, mat='bone'))
    g.p0 = np.vstack(Q + [[[0, 0, 1]], [[0, 0, -1]]])
    o = C(0, (b0 + b1) / 2, off)[0]
    m.bone(name, tuple(o), tuple(o + C(0, .5)[1] * .2), 'head')
    m.add(painted(g, horn_paint(True)), name)
    CR.append((name, b0, b1, w0, w1, off, bulge))
    return g


tier('tier0', .0, .60, .24, .35, .140, .022)                     # nested like the year rings of one great horn
tier('tier1', .02, .80, .36, .49, .070, .022)
tier('tier2', .05, 1.0, .46, .63, .0, .030)


def crack(name, pts, w, k, back=False):
    """A seam of amber light in plate k: pts = (x, b); it lies on the horn, thick in the middle, ending in a point."""
    _, b0, b1, w0, w1, off, bulge = CR[k]
    p = spline(np.array([(x, b, 0) for x, b in pts], float), 5)
    x, b = p[:, 0], p[:, 1]
    v = (b - (b0 + b1) / 2) / ((b1 - b0) / 2); wd = w0 + (w1 - w0) * smoothstep(v, -1, .35)
    rr = np.clip(np.maximum(np.abs(x / wd), np.abs(v)), 0, 1)
    P, N = C(x, b, off + bulge * (1 - rr ** 2) + .029 + .030 * (1 - rr ** 4) * sum(np.exp(-((x - q * (.24 + .06 * v)) / .050) ** 2) * (1.0 if q == 0 else .7) for q in (-1, 0, 1)))
    if back:
        P, N = C(x, b, off + bulge * .8 * (1 - rr ** 2) - .029 - .021 * (1 - rr ** 4) * sum(np.exp(-((x - q * (.24 + .06 * v)) / .050) ** 2) * (1.0 if q == 0 else .7) for q in (-1, 0, 1)))
        N = -N
    for g in seam_(P, N, w):
        m.add(g, name)


crack('tier0', [(.01, .06), (-.05, .15), (.04, .25), (-.03, .37), (.05, .50)], .020, 0)      # one fire behind all three plates: the seams run on from one to the next
crack('tier0', [(.04, .25), (.13, .30), (.18, .39), (.27, .43)], .014, 0)
crack('tier0', [(-.04, .17), (-.12, .22), (-.15, .31), (-.25, .35)], .014, 0)
crack('tier1', [(.375, .42), (.41, .50), (.40, .58), (.44, .64)], .014, 1)
crack('tier1', [(-.355, .33), (-.39, .41), (-.38, .50)], .014, 1)
crack('tier2', [(.52, .62), (.555, .70), (.535, .79), (.56, .85)], .014, 2)
crack('tier2', [(-.505, .48), (-.545, .56), (-.53, .66), (-.56, .72)], .014, 2)

for q in (1, -1):                                                # and it shines through behind
    crack('tier2', [(q * .17, .50), (q * .30, .60), (q * .23, .72), (q * .33, .82), (q * .29, .93)], .019, 2, True)

horn_c = lambda p, q: ramp(q[:, 2], (0, HORN3), (.30, HORN), (.58, HORN2), (.80, '#e0a45c'), (1, '#fbe9cc'))
dark_c = lambda p, q: ramp(q[:, 2], (0, RED3), (.35, CLAW), (.8, RIM2), (1, RIM))


def spike(bone, path, r, col=horn_c, sides=16, res=5):
    m.add(painted(horn(path, r, sides, res), col, 'bone'), bone, mirror=True)


spike('head', [(.24, -1.20, .97), (.52, -1.20, .90), (.76, -1.42, .86), (.80, -1.78, .90), (.68, -2.08, 1.04)], [.15, .145, .125, .080, 0], sides=18)      # ram horns
spike('head', [(.24, -1.18, .84), (.42, -1.14, .76), (.52, -1.24, .69), (.53, -1.40, .66)], [.095, .085, .056, 0], dark_c)
a = C(.50, .92, -.0)[0]                                          # blunt horns on the upper corners of the shield
spike('tier2', [a - V(.05, .02, .08), a + V(.07, .04, .08), a + V(.17, .10, .20), a + V(.19, .20, .37)], [.080, .082, .058, 0])
g = horn([hd(0, -1.70, .95), hd(0, -1.77, 1.02), hd(0, -1.78, 1.13)], [.080, .062, 0], 14, 6)
m.add(painted(g, horn_c, 'bone'), 'head')
for i, (y, L, r) in enumerate(((-.02, .20, .075), (.24, .24, .085), (.98, .24, .085), (1.22, .23, .080), (1.46, .21, .074), (1.70, .185, .066), (1.93, .16, .058), (2.14, .135, .050))):
    if y < .3:                                                    # the ridge: blunt horns that lean back, from the shoulders to the tail
        continue
    c0, n0 = body.cast(V(0, y, 2.0), V(0, 0, -1)); c0, n0 = c0[0], n0[0]
    g = horn([c0 - n0 * .05, c0 + n0 * L * .45 + V(0, L * .18, 0), c0 + n0 * L * .8 + V(0, L * .55, 0), c0 + n0 * L * .95 + V(0, L * 1.0, 0)], [(r * .75, r * 1.5), (r * .66, r * 1.15), (r * .45, r * .7), (0, 0)], 14, 4, up=(0, 1, 0))
    k_, names, w_ = body.weights(c0[None]); g.w = (k_, names, np.repeat(w_, len(g.v), 0))
    m.add(painted(g, horn_c, 'bone'))

# ---------------------------------------------------------------- jaw, eyes
JL = HLimb([(0, -1.18, .855), (0, -1.40, .835), (0, -1.60, .808), (0, -1.76, .798)], [(.225, .035, .085), (.185, .032, .070), (.135, .028, .055), (.075, .022, .040)], .05, 'jaw')
jaw = Body(JL)
m.add(painted(jaw.mesh(.030), lambda p, q: lay(ramp(-unhd(p)[:, 1], (1.2, RED), (1.55, RED3), (1.75, CLAW)), BELLY, edge(.795 - unhd(p)[:, 2] - .03 * smoothstep(-unhd(p)[:, 1], 1.4, 1.7), .008))))
for y, L in ((-1.72, .075), (-1.62, .055), (-1.52, .045)):       # a few teeth under the edge of the beak
    x = float(np.interp(-y, [1.5, 1.62, 1.72], [.150, .125, .088]))
    m.add(painted(horn([hd(x, y, .865), hd(x * 1.02, y - .005, .835), hd(x, y - .012, .845 - L)], [.028, .024, 0], 9, 4), lambda p, q: ramp(q[:, 2], (0, RIM2), (.4, RIM), (1, '#fff1dc')), 'bone'), 'head', mirror=True)
SX = unit(np.cross((0, 0, 1), ED)); EU = np.cross(ED, SX)
eb = ball(ER, 26, 16)
eb.v = eb.v[:, [0, 2, 1]] * (1, -1, 1)
x, z = eb.v[:, 0] / ER, eb.v[:, 2] / ER
eb.col[:, :3] = ramp(np.hypot(x, z), (0, AMB2), (.45, AMB), (.8, AMB3), (1, '#7a1c08'))
m.add(eb.use('glow:' + AMB).surface('smooth').aim(EYE, EU, ED), 'head', mirror=True)
sl = ball((ER * .16, ER * .10, ER * .60), 12, 10).move(0, -ER * .97, 0).paint(INK).use('bone').surface('smooth')
m.add(sl.aim(EYE, EU, ED), 'head', mirror=True)


def lid(R, a0, a1, col, tilt, thick=.012):
    """Half a hollow ball over the eye, from angle a0 (its rolled edge) round to a1."""
    b = np.radians(np.linspace(-86, 86, 19))
    s_ = 1 if a1 > a0 else -1
    rows = []
    for al, r in [(a0 + 6 * s_, R - .002), (a0 + s_, R - .001), (a0 - s_, R + thick * .45), (a0 + 1.5 * s_, R + thick * .9), (a0 + 7 * s_, R + thick), *[(x, R + thick) for x in np.linspace(a0 + 18 * s_, a1, 9)]]:
        al = math.radians(al)
        rows.append(np.stack([np.sin(b) * r, -np.cos(b) * math.cos(al) * r, np.cos(b) * math.sin(al) * r], 1))
    P = np.array(rows)
    g = Geo(P.reshape(-1, 3), grid(P), sharp=180)
    if (g.normals() * g.v).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col).rot(0, tilt, 0).surface('smooth').aim(EYE, EU, ED)


m.add(lid(ER * 1.04, 5, 176, RED3, 26), 'lid.L', mirror=True)
m.add(lid(ER * 1.03, -34, -176, RED3, 8, .010), 'head', mirror=True)

# ---------------------------------------------------------------- claws, elbow plates, tail end
for bone, x0, y in (('hand.L', .87, -.65), ('foot.L', .75, .71)):
    for a in (-38, 0, 38):
        d = V(math.sin(rad(a)), -math.cos(rad(a)), 0)
        o = V(x0, y, .075) + d * (.180, .215, 0)
        spike(bone, [o - d * .06 + V(0, 0, .01), o + d * .05 + V(0, 0, .02), o + d * .12 + V(0, 0, -.015), o + d * .165 + V(0, 0, -.060)], [.070, .068, .042, 0], dark_c, 12, 4)


def boss(prim_at, d, w, l, bone, up=(0, 0, 1)):
    """One smooth oval plate on the skin, seen from direction d."""
    d = unit(d)
    c0, n0 = body.cast(V(*prim_at) + d * .9, -d)
    c0, n0 = c0[0], n0[0]
    e2 = unit(V(*up) - n0 * (V(*up) @ n0)); e1 = np.cross(e2, n0)
    t = np.linspace(0, 2 * np.pi, 34, endpoint=False)
    sx, sy = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .85, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .85
    rows, Q = [], []
    for rr, h in ((.98, -.03), (1, .010), (.98, .028), (.93, .038), (.80, .052), (.58, .068), (.34, .078), (.14, .081)):
        fl = c0 + np.outer(sx * w * rr * (1 + .18 * sy * rr), e1) + np.outer(sy * l * rr, e2)
        x, _ = body.cast(fl + n0 * .25, -n0)
        rows.append(x + n0 * h); Q.append(np.stack([np.full(34, rr), sy * rr, np.ones(34)], 1))
    top = rows[-1].mean(0) + n0 * .002
    v = np.vstack(rows + [top[None]]); k = len(rows)
    f = grid(np.array(rows), True) + [((k - 1) * 34 + i, (k - 1) * 34 + (i + 1) % 34, k * 34) for i in range(34)]
    g = Geo(v, f, sharp=180, mat='bone')
    if np.cross(v[f[-1][1]] - v[f[-1][0]], v[f[-1][2]] - v[f[-1][0]]) @ n0 < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.vstack(Q + [[[0, 0, 1]]])
    m.add(painted(g, horn_paint()), bone, mirror=True)


boss((.70, -.44, .84), (.93, -.20, .32), .23, .28, 'arm1.L')
boss((.64, .64, .74), (.95, .05, .28), .21, .26, 'leg1.L')
# the tail ends in one heavy hammer of horn: a broad wedge with three soft ridges and blunt corners
TD = unit(TIP - V(*TAIL[-1])); TU = np.cross(V(1, 0, 0), TD)
TO = V(*TAIL[-1]) + TD * .16
ham = Body(Ell(TO, (.25, .20, .20), k=.12, bones=['club']), Ell(TO + TD * .20, (.30, .24, .225), k=.14, bones=['club']), Ell(TO + TD * .36, (.22, .14, .17), k=.12, bones=['club']))


def ham_paint(p, q):
    r = p - TO
    y, x, z = r @ TD, np.abs(r[:, 0]), r @ TU
    c = ramp(y, (-.18, HORN3), (.05, HORN), (.30, HORN2), (.50, RIM2))
    for k in (.06, .16, .26, .35):
        c = lay(c, HORN3, .75 * edge(.011 - np.abs(y + .10 * np.cos(x * 9) - .1 - k), .006))
    return c


m.add(painted(ham.mesh(.036), ham_paint, 'bone'))
o = TO + TD * .16
spike('club', [o + V(.16, 0, 0), o + V(.33, 0, 0) + TD * .02, o + V(.45, 0, 0) + TD * .14 + TU * .02, o + V(.47, 0, 0) + TD * .33 + TU * .08], [.135, .125, .085, 0])      # blunt horns: two at the sides, one on top
spike('club', [o + V(.12, 0, 0) + TD * .20, o + V(.19, 0, 0) + TD * .30, o + V(.23, 0, 0) + TD * .42 + TU * .03, o + V(.20, 0, 0) + TD * .54 + TU * .09], [.095, .088, .060, 0])
m.add(painted(horn([o + TU * .10, o + TU * .25 + TD * .06, o + TU * .33 + TD * .18, o + TU * .37 + TD * .34], [(.085, .14), (.075, .11), (.05, .07), (0, 0)], 14, 5), horn_c, 'bone'), 'club')

if DRAFT:
    print('triangles', sum(sum(len(q) - 2 for q in g.f) for g in m.parts), 'skin', sum(len(q) - 2 for q in skin.f))

# ================================================================ effects
WHITE_, DUST = '#fffbe8', '#d9a47c'
ROOT = lambda n, h, par='root': m.bone(n, tuple(h), tuple(V(*h) + V(0, 0, .1)), par)
HIT = V(0, -3.55, 1.05)
GR = V(0, 0, .05)
for n in ('fx_star', 'fx_star2', 'fx_burst'):
    ROOT(n, HIT)
for n in ('fx_ground', 'fx_ground2', 'fx_seams', 'fx_curls'):
    ROOT(n, GR)
for i in range(6):
    ROOT(f'fx_step{i}', GR)
for n in ('fx_sheath', 'fx_shield', 'fx_shield2'):
    ROOT(n, C(0., .5)[0], 'head')
for q, n in ((1, '.L'), (-1, '.R')):
    ROOT('fx_eye' + n, (EYE + ED * .10) * (q, 1, 1), 'head')
for q, n in ((1, '.L'), (-1, '.R')):
    ROOT('fx_slit' + n, C(q * .155, .415, .16)[0], 'tier0')
ROCKS = [f'fx_rock{i}' for i in range(7)]
for n in ROCKS:
    ROOT(n, HIT)
for i in range(8):
    ROOT(f'fx_flame{i}', GR)

m.add(star(1.5, .24, 4, 45, WHITE_, AMB, (1, .95, .35)).move(*HIT), 'fx_star')
m.add(star(1.0, .24, 4, 0, WHITE_, AMB, (1, .95, .35)).move(*(HIT - V(0, .02, 0))), 'fx_star2')
m.add(hoop(1.05, .20, AMB, WHITE_, 1, 64).rot(72, 0, 0).move(*HIT), 'fx_burst')
for j in range(8):                                               # splinters of light round the blow
    a = 2 * math.pi * (j + .5) / 8
    d = V(math.cos(a), .15, math.sin(a))
    m.add(ribbon([HIT + d * .45, HIT + d * .8, HIT + d * (1.5 if j % 2 else 1.2)], .09, (0, 1, .2), AMB, WHITE_, 1, (1, .8), 5), 'fx_burst')
m.add(hoop(1.45, .26, AMB3, AMB2, 1, 72).move(*GR), 'fx_ground')
m.add(hoop(1.80, .12, AMB, WHITE_, .95, 80).move(*(GR + V(0, 0, .01))), 'fx_ground2')
for j in range(7):                                               # burning seams that run through the ground
    a = 2 * math.pi * j / 7 + .22
    d, s_ = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
    k = 1 if j % 2 else -1
    P = [GR + d * .55, GR + d * .85 + s_ * .12 * k, GR + d * 1.15 - s_ * .06 * k, GR + d * 1.55 + s_ * .10 * k, GR + d * (1.95 + .2 * k)]
    m.add(ribbon(P, .080, (0, 0, 1), AMB3, AMB2, 1, (1, .9), 6), 'fx_seams')
    m.add(ribbon([P[2], P[2] + d * .20 + s_ * .24 * k, P[2] + d * .52 + s_ * .30 * k], .050, (0, 0, 1), AMB3, AMB2, 1, (1, .8), 5), 'fx_seams')


def curls(name, c, R, n=6, col=DUST, w=.15, up=.55, turn=1.15, al=.95):
    for j in range(n):
        a = 2 * math.pi * j / n + .3 + np.linspace(0, turn, 9)
        q = R * (.55 + .75 * np.linspace(0, 1, 9) ** 1.2)
        P = np.stack([q * np.cos(a), q * np.sin(a), .04 + R * up * np.linspace(0, 1, 9) ** 2], 1) + V(*c)
        m.add(ribbon(P, R * w, (0, 0, 1), col, '#fff0dc', al, (.25, 1), 3), name)


curls('fx_curls', (0, 0, 0), 1.45, 9, DUST, .12, .30, .6)
for i in range(6):
    curls(f'fx_step{i}', (0, 0, 0), .46, 5, DUST, .17, .5)
# light that lies on the shield: a hot sheet in the charge, a burning outline in the guard
X_, B_ = np.meshgrid(np.linspace(-1, 1, 23), np.linspace(0, 1.06, 15), indexing='ij')
wd = .50 + .22 * smoothstep(B_, 0, .6)
P = C(X_ * wd, B_, .30 - .10 * X_ ** 2)[0]
al = (1 - np.abs(X_) ** 3) * smoothstep(B_, 1.06, .55) * smoothstep(B_, -.02, .12) * .80
cc = ramp(np.clip(1.15 - np.hypot(X_ * .9, (B_ - .30) * 1.3), 0, 1).ravel(), (0, AMB3), (.5, AMB), (1, WHITE_))
m.add(fxgeo(P.reshape(-1, 3), grid(P), cc, al.ravel()), 'fx_sheath')
t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
su, sv = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .5, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .5
for nm, k, wdt, h in (('fx_shield', 1.12, .13, .30), ('fx_shield2', 1.32, .06, .20)):
    rows = []
    for r in (k - wdt, k - wdt * .6, k - wdt * .3, k):
        v = sv * r
        rows.append(C(su * r * (.47 + .17 * smoothstep(v, -1, .35)), .53 + v * .50, h)[0])
    P = np.array(rows)
    m.add(fxgeo(P.reshape(-1, 3), grid(P, True), [AMB3] * 72 + [AMB] * 72 + [WHITE_] * 72 + [AMB] * 72, np.repeat([0, .8, 1, .5], 72)), nm)
for q, n in ((1, '.L'), (-1, '.R')):                             # the eyes flare
    o = (EYE + ED * .10) * (q, 1, 1)
    m.add(fxgeo(*(lambda g: (g.v, g.f, AMB, .30))(ball(.115, 14, 10).move(*o))), 'fx_eye' + n)
    for R_, r_, turn, col in ((.50, .070, 0, AMB), (.26, .055, 45, AMB)):
        m.add(star(R_, r_, 2, turn, WHITE_, col, (1, .95, .1)).scale(1, 1, .55 if turn == 0 else 1).aim(o, (0, 0, 1), ED * (q, 1, 1)), 'fx_eye' + n)
for q, n in ((1, '.L'), (-1, '.R')):                             # in the guard they burn through the shield: two slanted lights on the horn
    for k, h, cols, a_ in ((1.55, .205, (AMB3, AMB), (0, .55)), (1.0, .220, (AMB, AMB2), (.9, 1)), (.5, .232, (AMB2, WHITE_), (1, 1))):
        u = np.linspace(-1, 1, 17)
        rows = []
        for vv in (-1, -.45, 0, .45, 1):
            half = .052 * k * np.sqrt(np.maximum(1 - u ** 2, 0)) * (1 - .35 * u)
            rows.append(C(q * (.155 + .105 * min(k, 1.25) * u), .415 + .050 * u + half * vv * (1.0 if vv < 0 else .7), h)[0])
        P = np.array(rows)
        e = np.repeat([0, 1, 1, 1, 0], 17)
        m.add(fxgeo(P.reshape(-1, 3), grid(P), np.array([rgb(cols[int(x)]) for x in e]), np.where(e > 0, a_[1], a_[0])), 'fx_slit' + n)
rng = np.random.RandomState(3)
RK = []
for i, n in enumerate(ROCKS):                                    # smooth stones from the cliff
    k = (1.2, .85, 1.05, .8, 1.15, .9, 1.0)[i]
    g = Body(Ell(HIT, (.15 * k, .12 * k, .11 * k), k=.06), Ell(HIT + V(.07, .02, .03) * k, (.10 * k, .11 * k, .10 * k), k=.06)).mesh(.055)
    g.col[:, :3] = ramp(np.clip((g.v[:, 2] - HIT[2] + .13) / .26, 0, 1), (0, '#4a2226'), (.6, '#8f4a42'), (1, '#d69a80'))
    m.add(g.use('stone').surface('smooth'), n)
    a = -math.pi / 2 + (i - 3) * .52
    RK.append(V(math.cos(a) * (.9 + .25 * (i % 2)), math.sin(a) * .55 - .2, 1.5 + .45 * (i % 3)))


def flame(L, W, lean=.35, seed=0):
    """A tongue of amber fire standing on the origin."""
    q = np.linspace(0, 1, 11)
    P_ = np.stack([W * 1.15 * np.sin(q * 5.2 + seed) * q, lean * L * q ** 1.8, L * q], 1)
    r = W * np.maximum(np.sin(np.pi * np.minimum(q ** .48, 1)), .02) ** 1.1 * (1 - .30 * q) + .002
    g = tube(P_, r, sides=8, res=1, sharp=180)
    k = np.clip(g.v[:, 2] / L, 0, 1)
    g.col[:, :3] = ramp(k, (0, WHITE_), (.30, AMB2), (.62, AMB), (1, AMB3))
    g.col[:, 3] = np.clip(1.25 - 1.15 * k ** 1.5, 0, 1) * smoothstep(k, -.02, .24)
    return g.use('fx')


FL = []
for i in range(8):
    a = 2 * math.pi * (i + .5) / 8
    d = V(math.sin(a), -math.cos(a), 0)
    m.add(flame((.80, .52, .66)[i % 3], (.115, .085, .10)[i % 3], -.12, i * 1.7).rot(0, 0, math.degrees(a) + 180).move(*GR), f'fx_flame{i}')
    FL.append(d)

# ================================================================ moves
LEGS = [('FL', ('arm1.L', 'arm2.L', 'hand.L')), ('FR', ('arm1.R', 'arm2.R', 'hand.R')), ('HL', ('leg1.L', 'leg2.L', 'foot.L')), ('HR', ('leg1.R', 'leg2.R', 'foot.R'))]
mo = Motion(m, {'neck': (-3, 0, 0), 'head': (4, 0, 0)}, legs=[('foot' + n, b) for n, b in LEGS], chains=[(tail, 9.0, 6.0, .4)])
CB = V(0, .05, .95)
tier_dir = {n: C(0., (b0 + b1) / 2.)[1] for n, b0, b1, *_ in CR}


class Keys(dict):
    def at(s, f, **k):
        for n, x in k.items():
            s.setdefault(f, {})[n.replace('__', '.')] = x

    def body(s, f, x=0, y=0, z=0, pitch=0, roll=0, yaw=0, **k):
        """Move the whole trunk: it turns about its middle."""
        h = m.bones['hips'][0]
        s.at(f, hips=dict(loc=tuple(rotm(pitch, roll, yaw) @ (h - CB) + CB + V(x, y, z) - h), rot=(pitch, roll, yaw)), **k)

    def face(s, f, neck, head, jaw=0, nz=0, hz=0, chest=0):
        s.at(f, neck=(neck, 0, nz), head=(head, 0, hz), jaw=(jaw, 0, 0), chest=(chest, 0, 0))

    def plant(s, f, leg, x=0, y=0, z=0, pitch=0, out=0):
        E = m.bones[dict(LEGS)[leg][2]][0]
        s.at(f, **{'foot' + leg: dict(loc=(x + E[0] * out, y + (E[1] - CB[1]) * out, z), rot=(pitch, 0, 0))})

    def step(s, f0, f1, legs, y0, y1, up=.16):
        for l in legs.split():
            s.plant(f0, l, y=y0); s.plant((f0 + f1) / 2, l, y=(y0 + y1) / 2, z=up, pitch=16 if y1 < y0 else -10); s.plant(f1, l, y=y1)

    def tail(s, f, *a, z=0):
        for b, x in zip(tail, a):
            s.at(f, **{b: (x, 0, z)})

    def lids(s, f, a):
        e = Matrix.Rotation(rad(a), 3, Vector(-SX)).to_euler('XYZ')
        s.setdefault(f, {}).update(both('lid', *(math.degrees(q) for q in e)))

    def fan(s, f, k):
        """The three plates of the shield slide apart (k 1) or sit close (0)."""
        for (n, d), o, u in zip(tier_dir.items(), (.05, .0, -.03), (-.02, .07, .16)):
            up = unit(np.cross(V(1, 0, 0), d)); up = up * np.sign(up[2])
            s.at(f, **{n: dict(loc=tuple((d * o + up * u) * k), scale=1 + .07 * k)})


def ground(W, f, leg):
    p = W[f][dict(LEGS)[leg][2]][1]
    return (p[0], p[1], 0)


# ---- idle
def idle(f):
    w = 2 * math.pi * f / 90
    o = {'hips': dict(loc=(0, 0, .014 * math.sin(2 * w))), 'chest': (.8 * math.sin(2 * w - .5), 0, 0), 'neck': (1.8 * math.sin(2 * w - 1), 0, 3.5 * math.sin(w)),
         'head': (-1.6 * math.sin(2 * w - 1.4), 2.5 * math.sin(w - .6), 5 * math.sin(w - .3)), 'jaw': (2.0 + 2.0 * math.sin(2 * w), 0, 0)}
    for i, b in enumerate(tail):
        o[b] = (1.5 * math.sin(2 * w - .5 * i), 0, 5.0 * math.sin(w - .45 * i))
    for i, (n, d) in enumerate(tier_dir.items()):
        o[n] = dict(loc=tuple(d * .010 * math.sin(2 * w - .8 * i)))
    return o


K = Keys()
for f, a in ((26, 0), (30, 64), (31, 64), (35, 0), (66, 0), (70, 64), (71, 64), (75, 0)):
    K.lids(f, a)
IDLE = mo.clip('idle', 90, K, live=idle, loop=True)

# ---- attack: he scrapes the ground, drops the shield and runs into it with all his weight
K = Keys()
L, HITF, FAR = 74, 38, -1.75
K.body(6, 0, .14, .02, -5); K.face(6, -12, -14, 26); K.tail(6, 5, 5, 4, 3, 2, 2)                      # he roars and leans back
K.body(11, 0, .26, -.07, -2); K.face(11, 6, 14, 6); K.tail(11, -4, -3, -2, 0, 2, 3)
K.body(17, 0, .34, -.13, 2); K.face(17, 12, 22, 0, chest=3); K.tail(17, 8, 7, 6, 5, 4, 3)
K.plant(8, 'FL'); K.plant(11, 'FL', y=-.16, z=.12, pitch=10); K.plant(14, 'FL', y=.18, z=.02, pitch=-14); K.plant(18, 'FL', y=.18)
for l in ('FR', 'HL', 'HR'):
    K.plant(18, l)
A_ = -.62
K.plant(19, 'FL', y=.18); K.plant(22, 'FL', y=-.3, z=.20, pitch=16); K.plant(25, 'FL', y=A_ - .15)
K.step(18, 24, 'FR', 0, A_ - .05, .20); K.step(21, 28, 'HL', 0, A_ - .1, .20); K.step(22, 29, 'HR', 0, A_, .20)
K.step(28, 34, 'FL', A_ - .15, FAR - .05, .20); K.step(27, 33, 'FR', A_ - .05, FAR + .10, .20); K.step(31, 37, 'HL', A_ - .1, FAR + .10, .22); K.step(32, HITF, 'HR', A_, FAR + .25, .22)
K.body(22, 0, .05, .02, -5); K.body(27, 0, -.62, -.06, 5); K.body(32, 0, -1.25, .02, -4); K.body(36, 0, -1.72, -.06, 3)
K.face(26, 16, 26, 0, chest=3); K.face(34, 18, 30, 0, chest=5)
K.body(HITF, 0, -1.98, -.05, 1); K.face(HITF, 4, 14, 14, chest=0)                                     # the shield comes up into the blow
K.body(HITF + 2, 0, -1.88, .03, -5); K.face(HITF + 3, -6, 2, 22, chest=-3); K.body(HITF + 5, 0, -1.84, -.04, -2); K.face(HITF + 9, 0, 8, 10)
K.tail(27, -6, -5, -4, -2, 0, 0); K.tail(HITF, 12, 10, 8, 6, 4, 3); K.tail(HITF + 5, -5, -4, -3, -2, -1, 0); K.tail(HITF + 12, 2, 1, 0, 0, 0, 0)
K.fan(16, 0); K.fan(HITF - 1, 0); K.fan(HITF + 2, .7); K.fan(HITF + 7, .15); K.fan(HITF + 12, 0)
B0, B1, B2 = 48, 58, 69
K.body(B0, 0, -1.80, -.04, 0)
K.step(B0 - 1, B0 + 5, 'FL HR', FAR + .1, FAR * .5, .13); K.step(B0 + 4, B0 + 10, 'FR HL', FAR + .1, FAR * .5, .13)
K.plant(B0 - 2, 'FL', y=FAR - .05); K.plant(B0 - 2, 'HR', y=FAR + .25)
K.step(B0 + 9, B0 + 15, 'FL HR', FAR * .5, 0, .13); K.step(B0 + 14, B0 + 20, 'FR HL', FAR * .5, 0, .13)
K.body(B1, 0, -.85, -.02, 0, 1.5); K.body(B2, 0, -.02, -.02, 0, 0)
K.face(B1, 2, 4, 2, 3, 4); K.face(L, 0, 0, 0)
for f, a in ((8, 0), (14, 26), (HITF, 30), (HITF + 8, 26), (B1, 0)):
    K.lids(f, a)
W = mo.clip('attack', L, K, hit=HITF)
tip = lambda f: W[f]['head'][0] @ (C(0., .45, .2)[0] - m.bones['head'][0]) + W[f]['head'][1]
print('the shield at the blow', np.round(tip(HITF), 2))
go = V(0, tip(HITF)[1] - .10, tip(HITF)[2]) - HIT
G1 = (0, float(tip(HITF)[1]) + .1, 0)
fx = [dict(bone='fx_step0', start=12, peak=15, hold=16, end=21, loc=ground(W, 14, 'FL'))]
for i, (f, l) in enumerate(((25, 'FL'), (28, 'HL'), (33, 'FR'), (37, 'HL'))):
    fx.append(dict(bone=f'fx_step{i + 1}', start=f - 1, peak=f + 3, hold=f + 4, end=f + 9, loc=ground(W, f, l), scale=1.1))
fx += [dict(bone='fx_sheath', start=20, peak=29, hold=HITF, end=HITF + 4, scale=lambda f: 1 + .03 * math.sin(f * 2.1)),
       dict(bone='fx_star', start=HITF - 1, peak=HITF + 1, hold=HITF + 3, end=HITF + 8, loc=tuple(go), scale=1.1), dict(bone='fx_star2', start=HITF - 1, peak=HITF + 2, hold=HITF + 3, end=HITF + 7, loc=tuple(go)),
       dict(bone='fx_burst', start=HITF - 1, peak=HITF + 4, hold=HITF + 5, end=HITF + 10, loc=tuple(go), scale=1.15),
       dict(bone='fx_ground', start=HITF, peak=HITF + 5, hold=HITF + 6, end=HITF + 12, loc=G1), dict(bone='fx_ground2', start=HITF + 1, peak=HITF + 8, hold=HITF + 9, end=HITF + 15, loc=G1),
       dict(bone='fx_seams', start=HITF - 1, peak=HITF + 4, hold=HITF + 12, end=HITF + 19, loc=G1)]
for i, n in enumerate(ROCKS):
    fly = lambda f, i=i: tuple(go + V(0, 0, -.55) + RK[i] * V(1, 1, 0) * min(f - HITF + 1, 20) / 14 + V(0, 0, max(RK[i][2] * (f - HITF + 1) / 11 - 4.0 * ((f - HITF + 1) / 24) ** 2 * 1.35, -.42)))
    fx.append(dict(bone=n, start=HITF - 1, peak=HITF + 2, hold=HITF + 13, end=HITF + 20, loc=fly, rot=lambda f, i=i: (11 * min(f - HITF, 14) * (1 if i % 2 else -1), 0, 9 * min(f - HITF, 14))))
for i, d in enumerate(FL):
    fx.append(dict(bone=f'fx_flame{i}', start=HITF - 1 + i % 3, peak=HITF + 4 + i % 3, hold=HITF + 9, end=HITF + 17 + i % 3, loc=tuple(V(*G1) + d * .95), scale=(1.15, 1.15, 1.35)))
mo.clip('attack', L, K, fx=fx, hit=HITF)

# ---- defend: he drops behind the shield, the plates slide apart, only the eyes burn
K = Keys()
SHUT, OPEN = 12, 46
K.body(4, 0, -.04, .05, -3); K.face(4, -8, -6, 12)
K.body(10, 0, .20, -.36, 1); K.body(13, 0, .20, -.33, 1)
for f in (17, 24, OPEN):
    K.body(f, 0, .20, -.35, 1)
K.body(27, 0, .40, -.36, -3); K.body(35, 0, .22, -.35, 1)
for f in (11, 24, OPEN):
    K.face(f, 10, 17, 0, chest=2); K.fan(f, 1)
K.face(27, 6, 10, 0); K.face(33, 11, 18, 0, chest=2); K.fan(27, 1.5); K.fan(33, .95); K.fan(5, 0); K.fan(OPEN + 9, 0)
K.tail(5, 5, 5, 4, 3, 2, 2)
for f in (12, OPEN):
    K.tail(f, 9, 5, 2, 0, -1, -1, z=9)
K.tail(OPEN + 10, 2, 2, 1, 0, 0, 0)
for l, o in (('FL', .16), ('FR', .16), ('HL', .14), ('HR', .14)):
    K.plant(3, l); K.plant(6, l, z=.07, out=o * .6, pitch=-8); K.plant(9, l, out=o); K.plant(OPEN + 1, l, out=o); K.plant(OPEN + 5, l, z=.09, out=o * .5, pitch=8); K.plant(OPEN + 9, l)
K.body(OPEN + 8, 0, 0, .03, -1); K.face(OPEN + 9, -5, -5, 12); K.body(OPEN + 13, 0, 0, -.02)
for f, a in ((5, 0), (12, 34), (25, 34), (28, 50), (33, 30), (OPEN, 30), (OPEN + 8, 0)):
    K.lids(f, a)
W = mo.clip('defend', 62, K)
fx = [dict(bone='fx_curls', start=7, peak=12, hold=13, end=20), dict(bone='fx_eye.L', start=11, peak=16, hold=OPEN - 3, end=OPEN + 2, scale=lambda f: 1 + .14 * math.sin(f * .7) + .5 * math.exp(-((f - 28) / 3) ** 2)),
      dict(bone='fx_eye.R', start=11, peak=16, hold=OPEN - 3, end=OPEN + 2, scale=lambda f: 1 + .14 * math.sin(f * .7) + .5 * math.exp(-((f - 28) / 3) ** 2)),
      dict(bone='fx_shield', start=10, peak=15, hold=OPEN - 2, end=OPEN + 4, scale=lambda f: 1 + .10 * math.exp(-((f - 28) / 2.5) ** 2)), dict(bone='fx_shield2', start=24, peak=29, hold=30, end=36, scale=1.15),
      dict(bone='fx_ground', start=9, peak=15, hold=OPEN - 2, end=OPEN + 4, scale=1.15), dict(bone='fx_seams', start=25, peak=29, hold=36, end=44)]
fx += [dict(bone=n, start=12, peak=18, hold=OPEN - 3, end=OPEN + 3, scale=lambda f: (1 + .06 * math.sin(f * .7) + .35 * math.exp(-((f - 28) / 3) ** 2))) for n in ('fx_slit.L', 'fx_slit.R')]
SP = tuple(np.array(W[27]['head'][0] @ (C(0., .45, .35)[0] - m.bones['head'][0]) + W[27]['head'][1]) - HIT)
fx += [dict(bone='fx_star', start=25, peak=27, hold=28, end=33, loc=SP, scale=.65), dict(bone='fx_burst', start=26, peak=30, hold=31, end=36, loc=SP, scale=.8)]
mo.clip('defend', 62, K, fx=fx, guard=(SHUT, OPEN))


# ---- summon: a slab of rock on the card. Two eyes open under it; he heaves himself up, throws the plates open and stamps
def joined(W0, L, n=16):
    """An entrance ends in the first pose of idle: what trails on springs is led there over the last n frames."""
    def fn(f, W):
        out, a = {}, float(smoothstep(f, L - n, L))
        if a > 0:
            for b in tail:
                p = m.bones[b][2]
                q0, q1 = (Matrix((w[p][0].T @ w[b][0]).tolist()).to_quaternion() for w in (W, W0))
                out[b] = (np.array(q0.slerp(q1, a).to_matrix()), np.zeros(3), 1.0)
        return out
    return fn


K = Keys()
SL, UP_, ST = 64, 17, 42
for f in (0, UP_):
    K.body(f, 0, .20, -.40, 1); K.face(f, 13, 24, 0, chest=3); K.tail(f, 10, 6, 2, 0, -1, -1, z=12); K.fan(f, 0)
for l, o in (('FL', .16), ('FR', .16), ('HL', .14), ('HR', .14)):
    s0 = UP_ + dict(FL=3, HR=5, FR=8, HL=10)[l]
    K.plant(0, l, out=o); K.plant(s0, l, out=o); K.plant(s0 + 3, l, z=.12, out=o * .5, pitch=10); K.plant(s0 + 6, l)
K.lids(0, 88); K.lids(8, 88); K.lids(12, 34); K.lids(UP_ + 8, 24); K.lids(ST + 6, 20); K.lids(58, 0)
K.body(24, 0, .12, -.22, -3, 3); K.body(29, 0, .06, -.02, -1, -2)
for l in ('FL', 'FR'):                                           # he rears, and both fore feet come down together
    K.plant(33, l); K.plant(38, l, y=.02, z=.36, pitch=-24); K.plant(ST, l); K.plant(ST + 6, l)
K.body(33, 0, .12, -.08, 2); K.body(38, 0, .20, .16, -15); K.body(ST, 0, .02, -.10, 3); K.body(ST + 3, 0, .02, -.06, 1); K.body(54, 0, 0, .01, 0)
K.face(26, 4, 10, 0, 6, 6); K.face(33, 6, 12, 0); K.face(38, -10, -4, 10); K.face(ST, 2, 4, 20); K.face(ST + 4, -10, -13, 30); K.face(ST + 11, -9, -11, 26); K.face(59, 0, 0, 0)
K.fan(33, 0); K.fan(39, 1.2); K.fan(ST, .3); K.fan(ST + 4, 1.1); K.fan(ST + 11, .9); K.fan(59, 0)
K.tail(28, 5, 5, 4, 3, 2, 2); K.tail(38, -8, -6, -4, 0, 2, 3); K.tail(ST, 12, 10, 8, 6, 4, 3); K.tail(ST + 5, 2, 2, 1, 0, 0, 0)
G2 = (0, -.75, 0)
fx = [dict(bone='fx_seams', start=1, peak=9, hold=UP_ + 2, end=UP_ + 10, scale=.95), dict(bone='fx_curls', start=UP_ + 2, peak=UP_ + 9, hold=UP_ + 10, end=UP_ + 18),
      dict(bone='fx_ground', start=ST - 1, peak=ST + 5, hold=ST + 6, end=ST + 12, loc=G2, scale=1.1), dict(bone='fx_ground2', start=ST, peak=ST + 7, hold=ST + 8, end=ST + 14, loc=G2, scale=1.05)]
fx += [dict(bone=n, start=8, peak=13, hold=UP_ + 6, end=UP_ + 14, scale=lambda f: 1.15 + .15 * math.sin(f * .8)) for n in ('fx_eye.L', 'fx_eye.R')]
fx += [dict(bone='fx_shield', start=ST, peak=ST + 5, hold=ST + 9, end=ST + 15)]
for i, d in enumerate(FL):
    fx.append(dict(bone=f'fx_flame{i}', start=ST - 1 + i % 3, peak=ST + 4 + i % 3, hold=ST + 7, end=ST + 14 + i % 2, loc=tuple(V(*G2) + d * 1.35), scale=(1.1, 1.1, 1.4)))
mo.clip('summon', SL, K, settled=True, fx=fx, after=joined(IDLE[0], SL))

if __name__ == '__main__':
    m.finish(ao=.35, ao_dist=.4, ao_tint='#5a3038', card=dict(clip='summon', frame=35, yaw=30, pitch=4, zoom=1.38, shift=(-.115, .01)))
