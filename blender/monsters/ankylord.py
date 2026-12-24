"""Ankylord, Siege Tail: a low fortress of a dinosaur in chestnut hide, polished shell plates, gold rims and jade.

Kit first (soft bodies, paint, motion, shapes), then skeleton, body, shell, head, mace, effects, clips.
The shell is a dome in five bands of five plates; every plate has its own bone, so that they can rise and lock in a wave.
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
m = Figure('ankylord', 'Ankylord, Siege Tail', deck='Dino', role='medium', attribute='EARTH', type='Dinosaur', level=5,
           atk=2000, defense=2700, accent='#3fd6a0', range='melee', reach=3.5,
           lore='Three kings laid siege to the hill before one of them noticed that it was breathing. '
                'It bears them no grudge, but it has not forgotten which way they came.')
_BONES = m.bones

HIDE, HIDE2, HIDE3 = '#a5602f', '#cd8c50', '#6f3a1c'          # chestnut, the colour of the whole deck
COCOA, SAND, SAND2 = '#54290f', '#f0cf98', '#d9a765'
JADE, JADE2, JADE3 = '#1fb487', '#7df0c4', '#0b6a55'
GOLD, GOLD2, IVORY, INK = '#ffc548', '#d98f22', '#fff0d0', '#1d1a24'

# The head is drawn at one size and then made larger about its nape.
HP, HK, HO = V(0, -1.42, .96), 1.30, V(0, -.05, .07)
hd = lambda *p: tuple(HP + (V(*p) - HP) * HK + HO)
unhd = lambda p: (p - HO - HP) / HK + HP


def big_r(r):
    return tuple(q * HK for q in r) if isinstance(r, tuple) else r * HK


HEll = lambda c, r, k=.1, **kw: Ell(hd(*c), big_r(r), k=k * HK, **kw)
HLimb = lambda path, r, k=.1, **kw: Limb([hd(*p) for p in path], [big_r(q) for q in r], k=k * HK, **kw)

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .75, 1.0), (0, .15, 1.05), 'root')
m.bone('chest', (0, .15, 1.05), (0, -.85, 1.0), 'hips')
m.bone('shell', (0, .12, 1.05), (0, .12, 1.45), 'chest')
m.bone('neck', (0, -1.05, .96), (0, -1.45, .98), 'chest')
m.bone('head', (0, -1.45, 1.0), hd(0, -2.0, .92), 'neck')
m.bone('jaw', hd(0, -1.55, .84), hd(0, -2.0, .76), 'head')
m.chain('arm', [(.66, -.62, .98), (.80, -.52, .56), (.80, -.66, .20)], 'chest', '.L')
m.bone('hand.L', (.80, -.66, .20), (.80, -.92, .08), 'arm2.L')
m.chain('leg', [(.62, .92, .98), (.80, .74, .56), (.80, 1.02, .22)], 'hips', '.L')
m.bone('foot.L', (.80, 1.02, .22), (.80, .74, .08), 'leg2.L')
EYE0 = V(.262, -1.745, 1.080)
EYE, ER = V(*hd(*EYE0)), .135
ED = unit((.80, -.55, .20))
m.bone('lid.L', tuple(EYE), tuple(EYE + V(.06, 0, 0)), 'head')
m.mirror_bones()
TAIL = [(0, 1.30, .98), (0, 1.58, .97), (0, 1.86, 1.00), (0, 2.13, 1.07), (0, 2.38, 1.19), (0, 2.60, 1.35)]
tail = m.chain('tail', TAIL, 'hips')
MC, MD = V(0, 2.80, 1.54), unit(V(0, .20, .185))                 # middle of the mace, and the way the tail points there
m.bone('mace', TAIL[-1], tuple(MC), tail[-1])

# ---------------------------------------------------------------- body: one skin
torso = Ell((0, .12, 1.0), (.93, 1.34, .60), k=.2, bones=['chest'])
rump = Ell((0, .72, 1.0), (.80, .80, .55), k=.25, bones=['hips'])
neck = Limb([(0, -.85, .98), (0, -1.15, .97), (0, -1.45, 1.02), (0, -1.62, 1.04)], [(.50, .36, .40), (.38, .30, .34), (.36, .29, .31), (.32, .25, .25)], k=.18, bones=['chest', 'neck', 'head'])
tl = Limb([(0, 1.05, .98), *TAIL, tuple(MC)], [(.52, .36, .38), (.40, .30, .32), (.30, .25, .26), (.235, .205), (.185, .17), (.15, .145), (.14, .14), .13], k=.2, bones=['hips', *tail, 'mace'], up=(0, -.3, .95))
arm = Limb([(.58, -.66, 1.02), (.74, -.58, .76), (.81, -.53, .56), (.80, -.62, .32), (.80, -.70, .21)], [(.30, .32), (.27, .29), (.225, .235), (.200, .208), (.198, .200)], k=.13, bones=['arm1.L', 'arm2.L', 'hand.L'], up=(0, -1, .2), soft=.7)
paw = Ell((.80, -.76, .105), (.215, .235, .105), k=.10, bones=['hand.L'])
leg = Limb([(.54, .92, 1.02), (.72, .80, .78), (.81, .75, .56), (.80, .92, .34), (.80, .98, .21)], [(.33, .40), (.31, .36), (.240, .25), (.200, .212), (.198, .204)], k=.13, bones=['leg1.L', 'leg2.L', 'foot.L'], up=(0, -1, .2), soft=.7)
foot = Ell((.80, .88, .105), (.215, .245, .105), k=.10, bones=['foot.L'])
# the head: broad cheeks that taper to a beak
skull = HEll((0, -1.66, 1.02), (.335, .33, .215), k=.10, bones=['head'])
cheeks = HEll((.24, -1.60, .955), (.15, .20, .135), k=.12, bones=['head'])
muzzle = HLimb([(0, -1.70, .985), (0, -1.92, .955), (0, -2.10, .925), (0, -2.20, .895)], [(.285, .185, .12), (.235, .150, .10), (.175, .115, .085), (.110, .070, .065)], k=.12, bones=['head'])
brow = HLimb([(.10, -1.86, 1.135), (.235, -1.80, 1.185), (.325, -1.66, 1.160), (.345, -1.52, 1.11)], [.050, .060, .060, .045], k=.06, bones=['head'])
body = Body(torso, rump, neck, tl, *two(arm, paw, leg, foot), skull, *two(cheeks), muzzle, *two(brow), *two(Ell(EYE - ED * .035, ER * 1.10, k=.06, bones=['head'])))
skin = body.mesh(.0475, relax=30, tau=.07)


def zig(x, n=1.0):
    return np.arcsin(np.sin(x * 2 * np.pi * n) * .96) / math.asin(.96)


def bands(c, z, k, at, w=.115, amp=.018):
    """A painted ring: cocoa, with a jade zigzag between two sand lines. z along the limb, k = angle in turns."""
    d = np.abs(z - at)
    c = lay(c, COCOA, edge(w - d, .006))
    c = lay(c, SAND, edge(.012 - np.abs(d - w * .74), .005))
    return lay(c, JADE, edge(.026 - np.abs(z - at - amp * zig(k)), .005))


def skin_paint(p, q):
    n = len(p)
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    c = np.tile(rgb(HIDE), (n, 1))
    c = lay(c, HIDE2, smoothstep(p[:, 2], .75, 1.25) * .6)
    c = lay(c, HIDE3, smoothstep(-p[:, 2], -.50, -.05) * .8)
    # sand below: throat, belly, underside of the tail
    tt, ta, tr = tl.coords(p)
    under = np.where(p[:, 1] > 1.15, 180 - np.abs(ta) < 62, False)
    low = edge(.70 + .05 * np.cos(p[:, 1] * 9) - p[:, 2], .006) * (a[:, 0] < .52) * (np.abs(p[:, 1] - .1) < 1.25)
    throat = edge(.905 - .02 * zig(p[:, 1] * 6) - p[:, 2], .006) * (p[:, 1] < -1.0) * (a[:, 0] < .30)
    belly = lay(np.tile(rgb(SAND), (n, 1)), SAND2, smoothstep(-p[:, 2], -1.0, -.45) * .6)
    c = lay(c, belly, np.maximum(low, throat))
    # tail: broad cocoa saddles with jade diamonds down the back
    s = tt * tl.L
    back = p[:, 1] > 1.2
    on = edge((58 + 30 * zig((s - .10) / .29) - np.abs(ta)) * rad(1) * np.minimum(tr, .3), .006) * back
    c = lay(c, COCOA, on)
    c = lay(c, JADE, edge((14 + 30 * zig((s - .10) / .29) - np.abs(ta)) * rad(1) * np.minimum(tr, .3), .006) * back)
    c = lay(c, belly, edge((np.abs(ta) - 118) * rad(1) * np.minimum(tr, .3), .006) * back)
    for l, i in ((arm, 0), (leg, 1)):
        t, g, r = l.coords(a)
        z = t * l.L
        near = (a[:, 0] > .52) * (p[:, 2] < .72) * (np.abs(p[:, 1] - l.c[80][1]) < .5)
        b = bands(c, z, g / 360 * 10, l.L * .655, .10)
        c = np.where(near[:, None], b, c)
    # head: sand beak and jaw line, a dark mask that runs back from the eyes, jade war stripes on the cheeks
    h = p[:, 1] < -1.50
    w = p
    p = unhd(p)
    a0, a = a, np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    e = np.linalg.norm((a0 - EYE) @ frame_of(ED, (0, 0, 1)) * (0, 1, 1), axis=1)
    k = lay(c, HIDE2, .35 * np.ones(n))
    k = lay(k, belly, edge(.905 - .03 * smoothstep(-p[:, 1], 1.8, 2.15) - p[:, 2], .006))
    k = lay(k, '#ffe3ab', edge(-p[:, 1] - 2.075 - .25 * a[:, 0] + .30 * (p[:, 2] - .93), .006))
    k = lay(k, COCOA, edge(ER * 1.24 - e, .006) * (np.linalg.norm(a0 - EYE, axis=1) < .25))
    for i in range(2):
        k = lay(k, JADE, edge(.018 - np.abs(a[:, 1] + 1.70 - .085 * i + .55 * (p[:, 2] - .95)), .005) * edge(p[:, 2] - .925, .005) * edge(1.035 - .02 * i - p[:, 2], .005) * (a[:, 0] > .18))
    k = lay(k, INK, edge(1 - np.linalg.norm((a - (.060, -2.165, .965)) / (.020, .040, .016), axis=1), .12))
    return np.where(h[:, None], k, c)


def cull(g, gone):
    """Leave out faces nobody will ever see. gone(centres) -> bool"""
    c = np.array([g.v[list(q)].mean(0) for q in g.f])
    keep = ~gone(c)
    f = [q for q, k in zip(g.f, keep) if k]
    use = np.unique([i for q in f for i in q])
    new = np.full(len(g.v), -1)
    new[use] = np.arange(len(use))
    g.p0 = g._p0()[use]
    g.v, g.col = g.v[use], g.col[use]
    g.f = [tuple(new[i] for i in q) for q in f]
    g.w = (g.w[0], g.w[1], g.w[2][use])
    g.chart = g.chart[keep]
    return g


cull(skin, lambda c: (((np.abs(c - (0, .12, 1.02)) / (1.15, 1.50, .95)) ** 2.25).sum(1) < .80) & (c[:, 2] > 1.12) & (c[:, 1] > -.95) & (c[:, 1] < 1.15))
painted(skin, skin_paint)
m.add(skin)

# ---------------------------------------------------------------- shell
SC, SR, SP = V(0, .12, 1.02), V(1.15, 1.50, .95), 2.25


def onto(d, h=0.0):
    """The dome along directions d from its middle, raised by h along the normal."""
    d = np.asarray(d, float)
    k = (np.abs(d / SR) ** SP).sum(-1, keepdims=True) ** (-1 / SP)
    p = d * k
    n = unit(np.sign(p) * np.abs(p / SR) ** (SP - 1) / SR)
    return SC + p + n * np.asarray(h, float)[..., None], n


def cell(a, b):
    """Direction for a (degrees across the back) and b (degrees along it, head end negative)."""
    a, b = np.radians(a), np.radians(b)
    return np.stack([np.sin(a) * np.cos(b) * SR[0], np.sin(b) * SR[1], np.cos(a) * np.cos(b) * SR[2]], -1)


# the hull under the plates
U, W_ = np.linspace(-101, 101, 43), np.linspace(-89, 89, 31)
P = np.array([onto(cell(U, np.full(len(U), w)), np.zeros(len(U)))[0] for w in W_])
Pi = np.array([onto(cell(U, np.full(len(U), w)), np.full(len(U), -.07))[0] for w in W_])
nu = len(U)
v = np.vstack([P.reshape(-1, 3), Pi.reshape(-1, 3)])
N_ = len(W_) * nu
f = grid(P) + [tuple(i + N_ for i in q[::-1]) for q in grid(P)]
for i in range(len(W_) - 1):
    for j, fl in ((0, False), (nu - 1, True)):
        q = (i * nu + j, (i + 1) * nu + j, (i + 1) * nu + j + N_, i * nu + j + N_)
        f.append(q[::-1] if fl else q)
for i, fl in ((0, True), (len(W_) - 1, False)):
    for j in range(nu - 1):
        q = (i * nu + j, i * nu + j + 1, i * nu + j + 1 + N_, i * nu + j + N_)
        f.append(q[::-1] if fl else q)
m.add(outward(Geo(v, f, sharp=180, mat='bone')).paint(COCOA).tint(HIDE3, lambda v, n: smoothstep(v[:, 2], 1.0, 1.5) * .6).surface('smooth'), 'shell')
for q in (1, -1):                                                # a rolled gold hem along each side
    e = onto(cell(np.full(31, q * 101.), W_), np.full(31, -.03))[0]
    m.add(tube(e[1:-1], .040, 12, 2, sharp=180).paint(GOLD).use('metal').surface('smooth'), 'shell')

BE = [-70, -45, -17, 13, 43, 70]
AE = [0, 21, 56, 93]
plates = []


def plate_paint(boss):
    def fn(p, q):
        r = q[:, 0]
        c = ramp(r, (0, '#c98242'), (.55, HIDE), (1, '#7d4320'))
        c = lay(c, JADE3, edge((.60 if boss else .56) - r, .012))
        c = lay(c, ramp(r, (0, JADE2), (.55, JADE)), edge((.55 if boss else .50) - r, .012))
        return lay(c, GOLD, edge(.022 - np.abs(r - .72), .008)) if boss else c
    return fn


for i in range(5):
    for j in range(3):
        for q in ((1,) if j == 0 else (1, -1)):
            b0, b1 = BE[i], BE[i + 1]
            a0, a1 = (-AE[1], AE[1]) if j == 0 else (AE[j], AE[j + 1])
            cb, ca, hb = (b0 + b1) / 2, (a0 + a1) / 2, (b1 - b0) / 2
            cosb = math.cos(rad(cb))
            # even gaps in metres
            ga, gb = math.degrees(.030 / (1.05 * max(cosb, .35))), math.degrees(.030 / 1.45)
            ha, hb = (a1 - a0) / 2 - ga, hb - gb
            n = 32
            t = np.linspace(0, 2 * np.pi, n, endpoint=False)
            ex = .58
            ou, ov = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** ex * ha, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** ex * hb
            size = min(ha * 1.05 * cosb, hb * 1.45) * rad(1)
            hi = size * (.42 if j == 0 else .34)
            rows, Q = [], []
            for rr, h in ((.97, -.02), (1.0, .025), (.985, .055), (.95, .075), *[(x, .080 + hi * (1 - x * x) ** .9) for x in (.85, .70, .52, .34, .16)]):
                rows.append(onto(cell(q * (ca + ou * rr), cb + ov * rr), np.full(n, h))[0])
                Q.append(np.full(n, rr))
            top, nr = onto(cell(np.array(q * ca * 1.), np.array(cb * 1.)), np.array(.080 + hi))
            v = np.vstack(rows + [top[None]])
            k = len(rows)
            f = grid(np.array(rows), True) + [((k - 1) * n + x, (k - 1) * n + (x + 1) % n, k * n) for x in range(n)]
            g = Geo(v, f, sharp=180, mat='bone')
            fn = np.cross(v[f[-1][1]] - v[f[-1][0]], v[f[-1][2]] - v[f[-1][0]])
            if fn @ nr < 0:
                g.f = [x[::-1] for x in g.f]
            g.p0 = np.column_stack([np.append(np.concatenate(Q), 0), np.zeros(len(v)), np.zeros(len(v))])
            name = f'plate{i}{j}' + ('' if j == 0 else '.L' if q > 0 else '.R')
            base = onto(cell(np.array(q * ca * 1.), np.array(cb * 1.)))[0]
            m.bone(name, tuple(base), tuple(base + nr * .2), 'shell')
            m.add(painted(g, plate_paint(j == 0)), name)
            e = onto(cell(q * (ca + ou * .965), cb + ov * .965), np.full(n, .062))[0]   # gold rim
            ax, sec = np.linspace(0, 2 * np.pi, 6, endpoint=False), []
            T = unit(np.roll(e, -1, 0) - np.roll(e, 1, 0))
            S_ = np.cross(T, nr)
            rr = .020
            R_ = np.array([e + (S_ * math.cos(x) + nr * math.sin(x)) * rr for x in ax])
            m.add(outward(Geo(R_.transpose(1, 0, 2).reshape(-1, 3), [(x * 6 + y, ((x + 1) % n) * 6 + y, ((x + 1) % n) * 6 + (y + 1) % 6, x * 6 + (y + 1) % 6) for x in range(n) for y in range(6)], sharp=180)).paint(GOLD).use('metal').surface('smooth'), name)
            if j == 0:                                             # a jade stone on every plate of the spine
                m.add(ball((size * .42, size * .42, size * .26), 26, 10).aim(top - nr * size * .03, nr).paint(JADE).tint('#c8ffe8', lambda v, n: smoothstep(n[:, 2], .2, 1) * .6).use('gem').surface('smooth'), name)
                m.add(ring(size * .43, size * .045, 36, 10, sharp=180).aim(top - nr * size * .015, nr).paint(GOLD).use('metal').surface('smooth'), name)
            plates.append((name, cb, q * ca, top, nr))

horn_c = lambda p, q: ramp(q[:, 2], (0, '#8a4c24'), (.35, '#d59a5c'), (.8, '#ffe6b4'), (1, '#fff3d6'))


def spike(bone, a, d, L, r, bend, collar=True, mirror=True):
    """A smooth rounded horn with a gold collar."""
    a, d, bend = V(*a), unit(d), V(*bend)
    m.add(painted(horn([a - d * .05, a + d * L * .4 + bend * .35, a + d * L * .78 + bend * .8, a + d * L + bend], [r, r * .86, r * .48, 0], 16, 4), horn_c, 'bone'), bone, mirror=mirror)
    if collar:
        m.add(ring(r * 1.02, r * .16, 22, 7, sharp=180).aim(a + d * .02, d + bend * .3).paint(GOLD).use('metal').surface('smooth'), bone, mirror=mirror)


for i, b in enumerate((-56, -34, -10, 14, 38, 60)):               # a row of side horns, largest in the middle
    k = math.cos(rad(b - 2)) ** .7
    p_, n_ = onto(cell(np.array(97.), np.array(float(b))), np.array(-.02))
    spike('shell', p_, n_ * (1, 1, 0) + V(0, .10, .10), .44 * k, .135 * k, V(0, .05, .13) * k)

# ---------------------------------------------------------------- head
jaw = Body(HLimb([(0, -1.50, .835), (0, -1.75, .815), (0, -1.98, .795), (0, -2.12, .795)], [(.27, .035, .10), (.235, .035, .085), (.165, .03, .065), (.10, .025, .045)], k=.05, bones=['jaw']))
m.add(painted(jaw.mesh(.042), lambda p, q: lay(lay(np.tile(rgb(SAND), (len(p), 1)), SAND2, smoothstep(-unhd(p)[:, 2], -.80, -.70)), '#b5303c', edge(unhd(p)[:, 2] - pchip(np.array([1.5, 1.75, 1.98, 2.15]), np.array([.852, .834, .814, .810]), -unhd(p)[:, 1]), .004))))


def eye_paint(p, q):
    d = unit(q)
    a = np.degrees(np.arccos(np.clip(-d[:, 1], -1, 1)))
    x, z = d[:, 0], d[:, 2]
    c = np.tile(rgb('#fff6e0'), (len(p), 1))
    c = lay(c, '#0c4a3c', edge((56 - a) * rad(1) * ER, .003))
    c = lay(c, ramp((z + .6) / 1.2, (0, '#c9ffe4'), (.55, '#33d69c'), (1, '#0d8a66')), edge((50 - a) * rad(1) * ER, .003))
    c = lay(c, INK, edge(1 - np.hypot(x / .26, z / .56), .04))
    for cx, cz, r in ((-.26, .16, .15), (.18, -.26, .08)):
        c = lay(c, '#ffffff', edge(1 - np.hypot(x - cx, z - cz) / r, .06))
    return c


SX = unit(np.cross((0, 0, 1), ED))
EU = np.cross(ED, SX)
eb = ball(ER, 36, 22)
eb.v = eb.v[:, [0, 2, 1]] * (1, -1, 1)
eb.p0 = eb.v.copy()
m.add(painted(eb, eye_paint, 'gem').aim(EYE, EU, ED), 'head', mirror=True)


def lid(R, a0, a1, col, tilt, thick=.018):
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


m.add(lid(ER * 1.03, 24, 176, HIDE3, 14), 'lid.L', mirror=True)
m.add(lid(ER * 1.02, -44, -176, HIDE3, 0, .012), 'head', mirror=True)
# a crown of three smooth shields on the skull, the middle one with a jade stone
for x, y, w, l, tw in ((.165, -1.56, .125, .17, -10), (0, -1.66, .155, .24, 0)):
    x, w, l = x * HK, w * HK, l * HK
    y = hd(0, y, 0)[1]
    c0, n0 = body.cast(V(x, y, 1.8), V(0, 0, -1))
    n0 = n0[0]
    t = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    sx, sy = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .72, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .72
    e1 = unit(np.cross(V(0, 1, 0), n0)); e2 = np.cross(n0, e1)
    e1, e2 = e1 * math.cos(rad(tw)) + e2 * math.sin(rad(tw)), e2 * math.cos(rad(tw)) - e1 * math.sin(rad(tw))
    rows, Q = [], []
    for rr, h in ((.98, -.02), (1, .012), (.97, .034), (.90, .046), (.75, .062), (.55, .076), (.35, .085), (.15, .089)):
        fl = c0[0] + np.outer(sx * w * rr, e1) + np.outer(sy * l * rr, e2)
        b_, n_ = body.cast(fl + n0 * .2, -n0)
        rows.append(b_ + n0 * h * HK)
        Q.append(np.full(40, rr))
    top = c0[0] + n0 * .090 * HK
    v = np.vstack(rows + [top[None]])
    f = grid(np.array(rows), True) + [(7 * 40 + i, 7 * 40 + (i + 1) % 40, 320) for i in range(40)]
    g = Geo(v, f, sharp=180, mat='bone')
    if np.cross(v[f[-1][1]] - v[f[-1][0]], v[f[-1][2]] - v[f[-1][0]]) @ n0 < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.column_stack([np.append(np.concatenate(Q), 0)] + [np.zeros(321)] * 2)
    def cp(p, q, mid=x == 0):
        c = ramp(q[:, 0], (0, '#c98242'), (.6, HIDE), (1, '#7d4320'))
        c = lay(c, GOLD, edge(q[:, 0] - .90, .01))
        return c if mid else lay(c, JADE, edge(.45 - q[:, 0], .015))
    m.add(painted(g, cp), 'head', mirror=x > 0)
    if x == 0:
        m.add(ball((.080, .124, .052), 28, 14).aim(top - n0 * .006, n0).paint(JADE).tint('#c8ffe8', lambda v, n: smoothstep(n[:, 2], .2, 1) * .6).use('gem').surface('smooth'), 'head')
        m.add(ring(1, .11, 40, 10, sharp=180).scale(.086, .130, .13).aim(top - n0 * .004, n0).paint(GOLD).use('metal').surface('smooth'), 'head')
spike('head', hd(.335, -1.50, 1.09), (.78, .56, .34), .46, .125, (.0, .04, .10))
spike('head', hd(.345, -1.56, .93), (.90, .36, -.10), .32, .100, (.0, .03, .02))

# ---------------------------------------------------------------- nails
for bone, y in (('hand.L', -.76), ('foot.L', .88)):
    for a in (-52, -18, 18, 52):
        d = V(math.sin(rad(a)), -math.cos(rad(a)), 0)
        p_ = V(.80, y, .062) + d * (.205, .225, 0)
        g = ball((.066, .060, .058), 20, 12).move(0, 0, 0).aim(p_, (0, 0, 1), d)
        m.add(painted(g, lambda p, q: ramp(-q[:, 1], (-.05, '#c08a50'), (.02, '#ffe9bd'), (.06, '#fff6de')), 'bone'), bone, mirror=True)

# ---------------------------------------------------------------- mace: a polished boulder of two lobes in a gold band
MX = np.cross(V(1, 0, 0), MD)
lobe = lambda q: Ell(MC + V(q * .20, 0, 0) + MD * .02, (.33, .36, .33), k=.12, bones=['mace'])
mb = Body(lobe(1), lobe(-1), Ell(MC + MD * .10, (.30, .34, .34), k=.12, bones=['mace']))
stone = mb.mesh(.056)


def stone_paint(p, q):
    r = p - MC
    a, u, z = np.abs(r[:, 0]), r @ MD, r @ MX
    c = ramp((z + .35) / .7, (0, '#5f3218'), (.6, HIDE), (1, '#c98a4f'))
    c = lay(c, COCOA, edge(.125 - a, .006))
    for y0, z0, R in ((.18, .20, .10),):
        pass
    return c


m.add(painted(stone, stone_paint, 'bone'))


def round_band(w, h, off, col, mat):
    """A smooth band round the waist of the boulder."""
    t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    rows = []
    for x, y in ((-.5, -.4), (-.5, .4), (-.42, .85), (-.2, 1), (.2, 1), (.42, .85), (.5, .4), (.5, -.4)):
        o = MC + V(x * w + off, 0, 0) + MD * .02
        d = np.outer(np.cos(t), MD) + np.outer(np.sin(t), MX)
        r = np.zeros(72)
        for _ in range(40):
            r = r - mb.big(o + d * r[:, None]) * .8
        rows.append(o + d * (r + h * y)[:, None])
    P = np.array(rows)
    g = outward(Geo(P.reshape(-1, 3), grid(P, True), sharp=180))
    return g.paint(col).use(mat).surface('smooth')


m.add(round_band(.155, .034, 0, GOLD, 'metal'), 'mace')
m.add(round_band(.070, .046, 0, JADE, 'gem'), 'mace')
for q in (1, -1):                                                 # blunt bosses: one big at each side, four round it
    for d, s in ((V(q, 0, 0), 1.0), (V(q * .62, 0, 0) + MD * .55 + MX * .55, .72), (V(q * .62, 0, 0) + MD * .55 - MX * .55, .72), (V(q * .62, 0, 0) - MD * .50 + MX * .62, .72), (V(q * .62, 0, 0) - MD * .5 - MX * .62, .72)):
        d = unit(d)
        o = MC + V(q * .20, 0, 0) + MD * .02
        x = o.copy()
        for _ in range(60):
            x = x - d * mb.field(x[None])[0] * .9
        spike('mace', x - d * .03, d, .24 * s, .125 * s, (0, 0, 0), mirror=False)

if DRAFT:
    print('triangles', {k: sum(sum(len(q) - 2 for q in g.f) for g in m.parts if g.w[1][0].startswith(k)) for k in ('chest', 'plate', 'shell', 'head', 'mace')}, 'all', sum(sum(len(q) - 2 for q in g.f) for g in m.parts))

# ================================================================ loose stones that the blow throws up
rng = np.random.RandomState(3)
ROCKS = []
for i in range(7):
    h = V(-3 + i, 6.0, 1.0)
    n = f'rock{i}'
    m.bone(n, tuple(h), tuple(h + V(0, 0, .2)), 'chest')
    k = (1.35, 1.0, 1.2, .9, 1.3, 1.0, 1.1)[i]
    g = Body(Ell(h, (.20 * k, .17 * k, .15 * k), k=.08), Ell(h + V(.09, .03, .03) * k, (.13 * k, .14 * k, .13 * k), k=.08)).mesh(.075)
    m.add(painted(g, lambda p, q: ramp((p[:, 2] - .82) / .36, (0, '#5f3218'), (.6, '#a5602f'), (1, '#dda468')), 'bone'), n)
    ROCKS.append(n)
HIDE_AT = V(0, .2, 1.0)

# ================================================================ effects
GLOW, WHITE_, AMBER = '#2fe0a0', '#ecfff6', '#ffc65a'
ROOT = lambda n, h, par='root': m.bone(n, tuple(h), tuple(V(*h) + V(0, 0, .1)), par)
HIT = V(0, -3.42, .10)
for n in ('fx_slam', 'fx_wave1', 'fx_wave2', 'fx_petals', 'fx_beam'):
    ROOT(n, HIT)
for n in ('fx_trail', 'fx_trail2'):
    ROOT(n, HIT)
for i in range(6):
    ROOT(f'fx_step{i}', (0, 0, .03))
for n in ('fx_charge', 'fx_charge2'):
    ROOT(n, MC, 'mace')
for i in range(5):
    top, _ = onto(cell(np.array(0.), np.array((BE[i] + BE[i + 1]) / 2.)))
    ROOT(f'fx_line{i}', top - V(0, 0, .25), 'shell')
for n in ('fx_dig', 'fx_guard1', 'fx_guard2', 'fx_block', 'fx_blockring'):
    ROOT(n, (0, 0, .05))

LEGS = [('FL', ('arm1.L', 'arm2.L', 'hand.L')), ('FR', ('arm1.R', 'arm2.R', 'hand.R')), ('HL', ('leg1.L', 'leg2.L', 'foot.L')), ('HR', ('leg1.R', 'leg2.R', 'foot.R'))]
base = {n: dict(loc=tuple(HIDE_AT - m.bones[n][0]), scale=.002) for n in ROCKS}
mo = Motion(m, {**base, 'neck': (-5, 0, 0), 'head': (3, 0, 0)}, legs=[('foot' + n, b) for n, b in LEGS], chains=[(tail, 9.0, 6.0, .4)])
CB = V(0, .12, 1.0)
plate_dir = {n: (cb, a, nr) for n, cb, a, _, nr in plates}


def free(W, name, P, R=np.eye(3), k=1.0):
    """A bone that leaves its parent: placed at P in the world."""
    par = m.bones[name][2]
    Rp, Pp, kp = W[par]
    return Rp.T @ R, Rp.T @ (np.asarray(P) - Pp) / kp - (m.bones[name][0] - m.bones[par][0]), k / kp


class Keys(dict):
    def at(s, f, **k):
        for n, x in k.items():
            s.setdefault(f, {})[n.replace('__', '.')] = x

    def body(s, f, x=0, y=0, z=0, pitch=0, roll=0, yaw=0, **k):
        """Move the whole trunk: it turns about the middle of the shell."""
        h = m.bones['hips'][0]
        s.at(f, hips=dict(loc=tuple(rotm(pitch, roll, yaw) @ (h - CB) + CB + V(x, y, z) - h), rot=(pitch, roll, yaw)), **k)

    def plant(s, f, leg, x=0, y=0, z=0, yaw=0, pitch=0, out=0):
        E = m.bones[dict(LEGS)[leg][2]][0]
        e = E - CB
        e = e * V(1, 1, 0) * (1 + out)
        T = rotm(0, 0, yaw) @ e + CB * V(1, 1, 0) + V(x, y, z)
        s.at(f, **{'foot' + leg: dict(loc=tuple(T - E * V(1, 1, 0)), rot=(pitch, 0, yaw))})

    def tail(s, f, *a, z=0):
        for b, x in zip(tail, a):
            s.at(f, **{b: (x, 0, z)})


S_L = SX


def lids(a):
    e = Matrix.Rotation(rad(a), 3, Vector(-SX)).to_euler('XYZ')
    return both('lid', *(math.degrees(q) for q in e))


# ================================================================ idle
def idle(f):
    w = 2 * math.pi * f / 90
    o = {'hips': dict(loc=(0, 0, .016 * math.sin(2 * w))), 'chest': (.8 * math.sin(2 * w - .5), 0, 0), 'neck': (2.2 * math.sin(2 * w - 1), 0, 3 * math.sin(w)),
         'head': (-2 * math.sin(2 * w - 1.4), 2.5 * math.sin(w - .6), 5 * math.sin(w - .3)), 'jaw': (1.5 * math.sin(2 * w), 0, 0)}
    for i, b in enumerate(tail):
        o[b] = (1.6 * math.sin(2 * w - .5 * i), 0, 5.5 * math.sin(w - .45 * i))
    for n, (cb, a, nr) in plate_dir.items():             # the plates breathe, one band after the other
        o[n] = dict(loc=tuple(nr * .016 * math.sin(2 * w - cb / 70 * 1.2)))
    return o


K = Keys()
for f, a in ((26, 0), (30, 62), (31, 62), (35, 0), (66, 0), (70, 62), (71, 62), (75, 0)):
    K.setdefault(f, {}).update(lids(a))
IDLE = mo.clip('idle', 90, K, live=idle, loop=True)

# ================================================================ attack: about turn, wind up, and over the top
K = Keys()
L, HITF = 80, 43
Y1 = -.72                                                 # how far he moves in while he turns
K.body(6, 0, .05, -.10, -3, chest=(-2, 0, 0), neck=(-8, 0, 0), head=(-6, 0, 0), jaw=(16, 0, 0))
K.tail(6, 3, 3, 3, 3, 3, 3)
K.body(10, 0, 0, -.06, 0, 4, 14)
K.body(17, 0, Y1 * .5, -.03, 0, 5, 92); K.body(25, 0, Y1, -.05, 0, 0, 176)
for f, z in ((10, 9), (17, 12), (24, 4), (29, 0)):
    K.tail(f, 0, 0, 0, 0, 0, 0, z=-z)
turn = [(8, 12, 45, 'FL', 'HR'), (12, 16, 90, 'FR', 'HL'), (16, 20, 135, 'FL', 'HR'), (20, 24, 180, 'FR', 'HL'), (24, 28, 180, 'FL', 'HR')]
where = {n: (0, 0) for n, _ in LEGS}


def walk(steps, y0, y1, a0, a1, out=0):
    for f0, f1, yaw, *who in steps:
        t = (yaw - a0) / (a1 - a0)
        y = y0 + (y1 - y0) * t
        for n in who:
            yo, yy = where[n]
            K.plant(f0, n, 0, yy, 0, yo)
            K.plant((f0 + f1) / 2, n, 0, (yy + y) / 2, .17, (yo + yaw) / 2, 14)
            K.plant(f1, n, 0, y, 0, yaw)
            where[n] = (yaw, y)


walk(turn, 0, Y1, 0, 180)
K.at(17, chest=(0, 0, 4), neck=(0, 0, 14), head=(0, 0, 16), jaw=(4, 0, 0)); K.at(27, chest=(0, 0, 0), neck=(-4, 0, 26), head=(0, 6, 30))
# the tail climbs over his own back, he sinks on his haunches
K.body(34, 0, Y1 + .24, -.20, -7, 0, 180); K.body(37, 0, Y1 + .26, -.22, -8, 0, 180)
K.at(37, neck=(-8, 0, 28), head=(0, 8, 32), jaw=(0, 0, 0))
K.tail(33, 38, 24, 14, 8, 5, 3); K.tail(37, 48, 32, 19, 12, 7, 5)
# release: the hind end kicks up, the mace comes over the top
K.body(40, 0, Y1 + .02, .10, 9, 0, 180); K.body(HITF, 0, Y1 - .10, -.05, 2, 0, 180); K.body(50, 0, Y1 - .10, -.10, 1, 0, 180)
K.tail(40, 10, 16, 20, 20, 16, 12); K.tail(HITF - 1, -18, -15, -11, -9, -7, -6); K.tail(45, -12, -10, -9, -8, -6, -6); K.tail(47, -14, -12, -9, -8, -7, -7); K.tail(52, -14, -11, -9, -8, -7, -7)
K.at(HITF, neck=(8, 0, 20), head=(4, 6, 26), jaw=(20, 0, 0)); K.at(51, neck=(0, 0, 24), head=(0, 8, 30), jaw=(8, 0, 0))
# and round again to face the front
walk([(52, 56, 225, 'FL', 'HR'), (56, 60, 270, 'FR', 'HL'), (60, 64, 315, 'FL', 'HR'), (64, 68, 360, 'FR', 'HL'), (68, 72, 360, 'FL', 'HR')], Y1, 0, 180, 360)
K.body(54, 0, Y1, -.04, 0, 0, 188); K.body(61, 0, Y1 * .5, -.03, 0, 5, 272); K.body(69, 0, 0, -.05, 0, 0, 354); K.body(73, 0, 0, -.03, 0, 0, 360); K.body(L, 0, 0, 0, 0, 0, 360)
for n, _ in LEGS:
    K.plant(L, n, 0, 0, 0, 360)
for f, z in ((56, 0), (61, 12), (68, 5)):
    K.tail(f, 6, 5, 4, 3, 2, 0, z=-z)
K.at(61, neck=(0, 0, 12), head=(0, 0, 14), jaw=(0, 0, 0)); K.at(72, neck=(0, 0, 0), head=(0, 0, 0))
for f, a in ((30, 0), (36, 22), (HITF, 34), (47, 34), (53, 0)):
    K.setdefault(f, {}).update(lids(a))
RK = [(rad(-90 + a), v, u) for a, v, u in ((-150, .85, 2.3), (-100, 1.1, 2.9), (-52, .9, 3.4), (0, 1.2, 2.7), (50, .95, 3.2), (104, 1.1, 2.5), (155, .8, 3.0))]


def stones(f, W):
    out = {}
    t = (f - HITF) / 30
    if 0 < t < .75:
        for (a, v, u), n in zip(RK, ROCKS):
            k = min(1, t * 9) * (1 - float(smoothstep(t, .60, .74)))
            p = HIT + V(math.cos(a), math.sin(a), 0) * (.35 + v * min(t, .62) * 1.6)
            z = max(u * t - 4.9 * t * t, 0) if t < u / 4.9 else .10 * abs(math.sin((t - u / 4.9) * 14)) * max(0, 1 - (t - u / 4.9) * 5)
            out[n] = free(W, n, p * V(1, 1, 0) + V(0, 0, .13 + z), rotm(200 * min(t, .62) * v, 0, 90 * min(t, .6)), max(k, .002))
    for n in ROCKS:
        if n not in out:
            out[n] = free(W, n, W['chest'][1], k=.002)
    return out


WORLD = mo.clip('attack', L, K, after=stones, hit=HITF)
mace_at = lambda f: WORLD[f]['mace'][0] @ (MC - m.bones['mace'][0]) + WORLD[f]['mace'][1]
print([tuple(np.round(mace_at(f)[1:], 2)) for f in range(36, 52)])
print('mace at the blow', np.round(mace_at(HITF), 2), 'highest', np.round(max((mace_at(f) for f in range(30, 44)), key=lambda q: q[2]), 2))


def anchor(name, p):
    m.bones[name] = (V(*p), V(*p) + V(0, 0, .1), m.bones[name][2])


# the swing: a broad crescent through the path of the mace
p = np.array([mace_at(f) for f in range(36, HITF + 1)])
p = spline(p, 5)
n = len(p)
t = np.linspace(0, 1, n)
mid = V(0, Y1 - .8, .7)
rad_ = unit(p - mid)
for nm, w, sx, al in (('fx_trail', .52, 0, 1.0), ('fx_trail2', .20, .30, .85), ('fx_trail2', .20, -.30, .85)):
    k = (t ** 1.2)[:, None]
    P = np.stack([p + rad_ * (.34 - w * k * q) + V(sx, 0, 0) for q in (0, .22, .6, 1)])
    al_ = al * smoothstep(t, .02, .8)
    m.add(fxgeo(P.reshape(-1, 3), grid(P), [GLOW] * n + [WHITE_] * n + [GLOW] * n + [GLOW] * n, np.concatenate([al_ * .8, al_, al_ * .5, 0 * al_])), nm)
    if sx == 0:                                           # and one lying across, for the view from above
        ww = V(.36, 0, 0) * k
        P = np.stack([p + rad_ * .36 + ww * q for q in (-1, -.55, .55, 1)])
        m.add(fxgeo(P.reshape(-1, 3), grid(P), [GLOW] * n + [WHITE_] * 2 * n + [GLOW] * n, np.concatenate([al_ * 0, al_ * .75, al_ * .75, al_ * 0])), nm)
tilt = lambda g: g.aim((0, 0, 0), (0, .53, .85), (0, -.85, .53))


def curls(name, c, R, n=6, col=GLOW, w=.15, up=.55, turn=1.15, al=.95):
    for j in range(n):
        a = 2 * math.pi * j / n + .3 + np.linspace(0, turn, 9)
        q = R * (.55 + .75 * np.linspace(0, 1, 9) ** 1.2)
        P = np.stack([q * np.cos(a), q * np.sin(a), .04 + R * up * np.linspace(0, 1, 9) ** 2], 1) + V(*c)
        m.add(ribbon(P, R * w, (0, 0, 1), col, WHITE_, al, (.25, 1), 3), name)


m.add(tilt(star(1.55, .27, 4, 45, '#ffffff', AMBER)).move(*(HIT + V(0, 0, .35))), 'fx_slam')
m.add(tilt(star(1.05, .27, 4, 0, '#ffffff', GLOW)).move(*(HIT + V(0, -.02, .37))), 'fx_slam')
m.add(hoop(1.15, .30, GLOW, WHITE_, 1, 72).move(*HIT), 'fx_wave1')
m.add(hoop(1.75, .17, AMBER, '#fffbe8', .95, 84).move(*(HIT + V(0, 0, .01))), 'fx_wave2')
curls('fx_petals', HIT, .95, 8, w=.17, up=.75, turn=.55)
for j in range(6):                                        # seams of light that open in the ground
    a = 2 * math.pi * j / 6 + .26
    d, s_ = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
    P = [HIT + d * .4 - V(0, 0, .05), HIT + d * .85 + s_ * .10 - V(0, 0, .05), HIT + d * 1.35 - s_ * .06 - V(0, 0, .05), HIT + d * 1.95 + s_ * .10 - V(0, 0, .05)]
    m.add(ribbon(P, .085, (0, 0, 1), AMBER, '#fffbe8', 1, (1, .9), 6), 'fx_beam')
for i in range(6):
    curls(f'fx_step{i}', (0, 0, 0), .42, 5, '#e8b679', .17, .5)
for n_, R, w, rx in (('fx_charge', .66, .10, 20), ('fx_charge2', .82, .07, -35)):
    m.add(hoop(R, w, GLOW, WHITE_, 1, 56).rot(rx, 0, 0).move(*MC), n_)
    for j in range(3):
        a = np.linspace(0, 1.5, 10) + 2 * math.pi * j / 3
        q = np.stack([(R + .16) * np.cos(a), (R + .16) * np.sin(a), .25 * np.sin(a * 2)], 1)
        m.add(ribbon(q, .07, (0, 0, 1), GLOW, WHITE_, .9, (.1, 1), 3).rot(rx, 40, 0).move(*MC), n_)

ft = [(12, 'FL'), (16, 'FR'), (20, 'FL'), (24, 'FR'), (56, 'FL'), (64, 'FL')]
fx = []
for i, (f, lg) in enumerate(ft):
    b = dict(LEGS)[lg][2]
    p0 = WORLD[f][b][1]
    fx.append(dict(bone=f'fx_step{i}', start=f - 1, peak=f + 3, hold=f + 4, end=f + 9, loc=(p0[0], p0[1], 0)))
spin = lambda k, ax=2: (lambda f: tuple(k * f if i == ax else 0 for i in range(3)))
fx += [dict(bone='fx_charge', start=27, peak=33, hold=38, end=43, rot=spin(14)), dict(bone='fx_charge2', start=30, peak=35, hold=38, end=43, rot=spin(-11)),
       dict(bone='fx_trail', start=41, peak=43, hold=46, end=51), dict(bone='fx_trail2', start=41, peak=43, hold=45, end=50),
       dict(bone='fx_slam', start=HITF - 2, peak=HITF, hold=HITF + 2, end=HITF + 7, scale=1.1), dict(bone='fx_wave1', start=HITF - 1, peak=HITF + 4, hold=HITF + 5, end=HITF + 11, scale=1.15),
       dict(bone='fx_wave2', start=HITF, peak=HITF + 7, hold=HITF + 8, end=HITF + 15, scale=1.15), dict(bone='fx_petals', start=HITF - 1, peak=HITF + 3, hold=HITF + 6, end=HITF + 12),
       dict(bone='fx_beam', start=HITF - 1, peak=HITF + 4, hold=HITF + 12, end=HITF + 19)]
mo.clip('attack', L, K, after=stones, fx=fx, hit=HITF)

# ================================================================ defend: he digs in, and the shell locks
K = Keys()
SHUT, OPEN = 14, 50
K.body(5, 0, .04, .05, -3, jaw=(12, 0, 0), neck=(-10, 0, 0), head=(-8, 0, 0))
K.tail(5, 6, 6, 5, 4, 3, 2)
low = dict(z=-.42)
K.body(11, 0, .02, -.40, 3); K.body(14, 0, .02, -.37, 2)
for f in (17, 26, OPEN):
    K.body(f, 0, .02, -.40, 2)
K.body(28, 0, .15, -.41, -2); K.body(36, 0, .04, -.40, 2)
for f in (11, OPEN):
    K.at(f, chest=(3, 0, 0), neck=(16, 0, 0), head=(-6, 0, 0), jaw=(0, 0, 0))
    K.tail(f, -20, -12, -6, -2, 0, 0)
for lg, o in (('FL', .20), ('FR', .20), ('HL', .16), ('HR', .16)):
    K.plant(5, lg); K.plant(8, lg, z=.07, out=o * .6, pitch=-8); K.plant(11, lg, out=o); K.plant(OPEN + 2, lg, out=o); K.plant(OPEN + 6, lg, z=.09, out=o * .5, pitch=8); K.plant(OPEN + 10, lg)
K.body(OPEN + 9, 0, 0, .03, -1); K.body(OPEN + 14, 0, 0, -.02)
K.at(OPEN + 10, chest=(0, 0, 0), neck=(-6, 0, 0), head=(-5, 0, 0), jaw=(10, 0, 0)); K.tail(OPEN + 10, 4, 4, 3, 2, 0, 0)
for f, a in ((6, 0), (12, 46), (26, 46), (28, 62), (34, 46), (OPEN, 46), (OPEN + 8, 0)):
    K.setdefault(f, {}).update(lids(a))


def lock(f):
    """The plates lift, one band after the other from head to tail, and snap together."""
    o = {}
    for n, (cb, a, nr) in plate_dir.items():
        d = (cb + 60) / 120 * 5 + abs(a) / 75 * 2
        s0, s1 = 5 + d, 9 + d
        up = math.sin(math.pi * np.clip((f - s0) / (s1 - s0), 0, 1)) + .75 * math.sin(math.pi * np.clip((f - OPEN - d * .6) / 7, 0, 1))
        shut = float(smoothstep(f, s0 + 2, s1) * (1 - smoothstep(f, OPEN + d * .6, OPEN + 5 + d * .6)))
        r = f - 27 - math.hypot(cb + 45, a * .7) / 22
        hit = .07 * math.sin(r * .9) * math.exp(-r * .28) if r > 0 else 0
        o[n] = dict(loc=tuple(nr * (.15 * up - .012 * shut + hit * shut)), scale=1 + .05 * shut)
    return o


for i in range(5):                                        # lines of light in the joints, band by band
    b0, b1 = BE[i], BE[i + 1]
    paths = [[(a, b) for b in np.linspace(b0, b1, 9)] for a in (-AE[2], -AE[1], AE[1], AE[2])]
    if i:
        paths.append([(a, b0) for a in np.linspace(-92, 92, 41)])
    for q in paths:
        q = np.array(q, float)
        pt, nr = onto(cell(q[:, 0], q[:, 1]), np.full(len(q), .098))
        S_ = unit(np.cross(np.gradient(pt, axis=0), nr))
        nn = len(pt)
        P = np.stack([pt + S_ * w - nr * abs(w) * .3 for w in (-.080, -.030, 0, .030, .080)])
        m.add(fxgeo(P.reshape(-1, 3), grid(P), [GLOW] * nn + [WHITE_] * 3 * nn + [GLOW] * nn, np.repeat([0, 1, 1, 1, 0], nn)), f'fx_line{i}')
curls('fx_dig', (0, .1, 0), 1.55, 9, '#e8b679', .12, .30, .6)
for nm, R, w, k in (('fx_guard1', 2.05, .13, 8), ('fx_guard2', 2.42, .08, 12)):   # rings on the ground, built from even arcs
    for j in range(k):
        a = np.linspace(.10, 2 * math.pi / k - .10, 9) + 2 * math.pi * j / k
        d = np.stack([np.cos(a), np.sin(a) * 1.22, 0 * a], 1)
        P = np.stack([d * q for q in (R - w, R - w * .6, R - w * .3, R)]) + V(0, .1, .05)
        m.add(fxgeo(P.reshape(-1, 3), grid(P), [GLOW] * 9 + [WHITE_] * 18 + [GLOW] * 9, np.repeat([0, 1, 1, .5], 9)), nm)
BL = V(0, -1.45, 1.05)
anchor('fx_block', BL); anchor('fx_blockring', BL)
m.add(tilt(star(1.05, .18, 4, 45, '#ffffff', AMBER)).move(*BL), 'fx_block')
m.add(tilt(star(.70, .18, 4, 0, '#ffffff', GLOW)).move(*(BL + V(0, -.02, .02))), 'fx_block')
m.add(tilt(hoop(.85, .15, GLOW, '#ffffff', 1, 64).rot(90, 0, 0)).move(*BL), 'fx_blockring')
WD = mo.clip('defend', 70, K, live=lock)
print('mace on the ground', np.round(WD[30]['mace'][0] @ (MC - m.bones['mace'][0]) + WD[30]['mace'][1], 2))
fx = [dict(bone='fx_dig', start=9, peak=14, hold=15, end=22)]
for i in range(5):
    s0 = 9 + i
    fx.append(dict(bone=f'fx_line{i}', start=s0, peak=s0 + 3, hold=OPEN - 3 + i, end=OPEN + i))
fx += [dict(bone='fx_guard1', start=11, peak=16, hold=46, end=52, rot=lambda f: (0, 0, 0)), dict(bone='fx_guard2', start=13, peak=19, hold=44, end=50),
       dict(bone='fx_block', start=25, peak=27, hold=29, end=34), dict(bone='fx_blockring', start=26, peak=31, hold=31, end=37, scale=1.3)]
mo.clip('defend', 70, K, live=lock, after=(lambda f, W: {n: free(W, n, W['chest'][1], k=.002) for n in ROCKS}), fx=fx, guard=(SHUT, OPEN - 2))

# ================================================================ summon: a hill of stone lies on the card; the locks open, he stands up and the mace calls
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
SL, UP_, MC_ = 65, 17, 43                                               # length, the locks open, the mace strikes the ground
for f, z in ((0, -.42), (8, -.42), (UP_, -.40)):
    K.body(f, 0, .02, z, 2)
for f in (0, UP_):
    K.at(f, chest=(3, 0, 0), neck=(16, 0, 0), head=(-4, 0, 0), jaw=(0, 0, 0))
    K.tail(f, -20, -12, -6, -2, 0, 0)
    K.setdefault(f, {}).update(lids(66))
for lg, o in (('FL', .20), ('FR', .20), ('HL', .16), ('HR', .16)):
    s0 = UP_ + dict(FL=3, HR=5, FR=9, HL=11)[lg]                          # one leg after the other
    K.plant(0, lg, out=o); K.plant(s0, lg, out=o); K.plant(s0 + 4, lg, z=.14, out=o * .5, pitch=10); K.plant(s0 + 7, lg)
K.body(24, 0, .06, -.26, -5, 3); K.body(31, 0, .06, .04, -4, -3); K.body(37, 0, .08, .06, -3)
K.body(MC_, 0, .02, -.06, 2); K.body(MC_ + 4, 0, .02, -.08, 1); K.body(56, 0, 0, .01, 0)
# the tail rises like a gate and falls
K.tail(27, 4, 6, 6, 5, 4, 3); K.tail(37, 30, 20, 13, 9, 6, 4); K.tail(MC_ - 3, 20, 18, 14, 10, 8, 6); K.tail(MC_, -22, -15, -11, -8, -6, -6); K.tail(MC_ + 2, -17, -12, -9, -7, -6, -6); K.tail(MC_ + 5, -20, -15, -11, -8, -6, -6)
K.at(28, chest=(0, 0, 0), neck=(2, 0, 0), head=(6, 0, 0)); K.at(37, neck=(10, 0, 0), head=(12, 0, 0), jaw=(0, 0, 0))
K.at(MC_ + 2, neck=(-14, 0, 0), head=(-14, 0, 0), jaw=(26, 0, 0)); K.at(MC_ + 9, neck=(-12, 0, 0), head=(-12, 0, 0), jaw=(24, 0, 0)); K.at(60, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
for f, a in ((UP_ + 6, 66), (UP_ + 12, 16), (56, 20), (62, 0)):
    K.setdefault(f, {}).update(lids(a))
unlock = lambda f: lock(f + OPEN - UP_)
away = lambda f, W: {n: free(W, n, W['chest'][1], k=.002) for n in ROCKS}
WS = mo.clip('summon', SL, K, live=unlock, settled=True)
mw = WS[MC_]['mace'][0] @ (MC - m.bones['mace'][0]) + WS[MC_]['mace'][1]
print('summon: mace on the ground', np.round(mw, 2))
to = tuple(V(mw[0], mw[1], .06) - HIT * V(1, 1, 0) - V(0, 0, HIT[2]))
fx = [dict(bone=f'fx_line{i}', start=0, peak=2 + i, hold=UP_ - 2 + i, end=UP_ + 4 + i) for i in range(5)]
fx += [dict(bone='fx_guard1', start=2, peak=9, hold=UP_, end=UP_ + 8), dict(bone='fx_dig', start=UP_ + 1, peak=UP_ + 8, hold=UP_ + 9, end=UP_ + 16, scale=1.05),
       dict(bone='fx_wave1', start=MC_ - 1, peak=MC_ + 5, hold=MC_ + 6, end=MC_ + 12, loc=to, scale=1.1), dict(bone='fx_wave2', start=MC_, peak=MC_ + 7, hold=MC_ + 8, end=MC_ + 14, loc=to, scale=1.0),
       dict(bone='fx_petals', start=MC_ - 1, peak=MC_ + 3, hold=MC_ + 5, end=MC_ + 11, loc=to, scale=.9), dict(bone='fx_beam', start=MC_ - 1, peak=MC_ + 4, hold=MC_ + 8, end=MC_ + 15, loc=to, scale=.9)]
mo.clip('summon', SL, K, live=unlock, settled=True, fx=fx, after=joined(IDLE[0], SL, 16, away))

if __name__ == '__main__':
    m.finish(ao=.35, ao_dist=.4, ao_tint='#5a3038', card=dict(clip='idle', frame=0, yaw=34, pitch=16, zoom=1.32, shift=(-.055, -.065)))
