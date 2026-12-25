"""Stegorin, Ridge Warden: a young stegosaur in chestnut hide. Two rows of tall round plates with painted signs in turquoise and cream,
a woven saddle cloth, a coil painted on each haunch, and a tail with four long, round-ended spikes.

Kit first (soft bodies, paint, motion, shapes; shared with Ankylord and Pipraptor), then skeleton, body, plates, cloth, head, spikes, effects, clips.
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
m = Figure('stegorin', 'Stegorin, Ridge Warden', deck='Dino', role='small', attribute='EARTH', type='Dinosaur', level=3,
           atk=1200, defense=2000, accent='#35c9bd', range='melee', reach=3.0,
           lore='The hill folk painted one sign on his plates for every winter he kept the ridge. '
                'Armies have read them from below, and gone home by the longer road.')
_BONES = m.bones

HIDE, HIDE2, HIDE3 = '#9a5830', '#c07d46', '#673417'
COCOA, SAND, SAND2 = '#43200f', '#efd3a2', '#cd9d66'
TUR, TUR2, TUR3 = '#1fa9a2', '#7fe9dc', '#0d5f66'
IVORY, INK, OCH = '#fff0d2', '#1b1418', '#d98a34'

HP, HK, HO = V(0, -1.00, .70), 1.22, V(0, .02, -.01)                       # the head is drawn at one size, then made larger about its nape
hd = lambda *p: tuple(HP + (V(*p) - HP) * HK + HO)
unhd = lambda p: (p - HO - HP) / HK + HP
big_r = lambda r: tuple(q * HK for q in r) if isinstance(r, tuple) else r * HK
HEll = lambda c, r, k=.05, **kw: Ell(hd(*c), big_r(r), k=k * HK, **kw)
HLimb = lambda path, r, k=.05, **kw: Limb([hd(*p) for p in path], [big_r(q) for q in r], k=k * HK, **kw)

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .52, .78), (0, .10, .80), 'root')
m.bone('chest', (0, .10, .80), (0, -.46, .66), 'hips')
m.bone('neck1', (0, -.52, .64), (0, -.76, .63), 'chest')
m.bone('neck2', (0, -.76, .63), (0, -.98, .69), 'neck1')
m.bone('head', (0, -.98, .70), hd(0, -1.40, .70), 'neck2')
m.bone('jaw', hd(0, -1.10, .672), hd(0, -1.38, .632), 'head')
m.chain('arm', [(.235, -.42, .60), (.325, -.32, .37), (.315, -.42, .13)], 'chest', '.L')
m.bone('hand.L', (.315, -.42, .13), (.315, -.58, .05), 'arm2.L')
m.chain('leg', [(.235, .46, .74), (.355, .28, .47), (.345, .52, .15)], 'hips', '.L')
m.bone('foot.L', (.345, .52, .15), (.345, .32, .05), 'leg2.L')
EYE0 = V(.099, -1.215, .772)
EYE, ER = V(*hd(*EYE0)), .043
ED = unit((.86, -.48, .12))
m.bone('lid.L', tuple(EYE), tuple(EYE + V(.03, 0, 0)), 'head')
m.mirror_bones()
TAIL = [(0, .84, .77), (0, 1.06, .76), (0, 1.28, .78), (0, 1.50, .83), (0, 1.71, .92), (0, 1.90, 1.04), (0, 2.06, 1.18)]
tail = m.chain('tail', TAIL, 'hips')

# ---------------------------------------------------------------- body: one skin, highest over the hips
trunk = Limb([(0, -.56, .62), (0, -.28, .70), (0, .08, .79), (0, .42, .81), (0, .74, .77)], [(.20, .19, .21), (.285, .25, .31), (.350, .30, .365), (.335, .29, .33), (.24, .21, .23)], k=.12, bones=['chest', 'hips'])
trunk.bones = ['chest', 'hips']
neck = Limb([(0, -.44, .66), (0, -.70, .63), (0, -.90, .655), (0, -1.06, .715)], [(.195, .175, .20), (.150, .140, .155), (.128, .122, .130), (.118, .108, .108)], k=.12, bones=['chest', 'neck1', 'neck2', 'head'])
tl = Limb([(0, .62, .78), *TAIL], [(.235, .20, .22), (.185, .165, .175), (.150, .138, .142), (.122, .115), (.099, .095), (.080, .078), (.065, .064), .055], k=.12, bones=['hips', *tail], up=(0, -.3, .95))
arm = Limb([(.205, -.42, .64), (.295, -.36, .50), (.325, -.32, .37), (.316, -.38, .24), (.315, -.42, .12)], [(.125, .145), (.108, .122), (.083, .090), (.070, .074), (.072, .074)], k=.07, bones=['arm1.L', 'arm2.L', 'hand.L'], up=(0, -1, .2), soft=.7)
paw = Ell((.315, -.465, .055), (.088, .108, .055), k=.05, bones=['hand.L'])
leg = Limb([(.190, .45, .78), (.300, .37, .62), (.358, .28, .46), (.350, .42, .30), (.345, .52, .15)], [(.155, .225), (.148, .195), (.100, .112), (.074, .080), (.074, .076)], k=.08, bones=['leg1.L', 'leg2.L', 'foot.L'], up=(0, -1, .2), soft=.7)
foot = Ell((.345, .455, .056), (.092, .125, .056), k=.05, bones=['foot.L'])
skull = HEll((0, -1.12, .755), (.102, .145, .088), k=.05, bones=['head'])
cheeks = HEll((.068, -1.13, .705), (.052, .095, .056), k=.05, bones=['head'])
muzzle = HLimb([(0, -1.16, .745), (0, -1.28, .722), (0, -1.39, .698), (0, -1.455, .672)], [(.088, .066, .055), (.070, .054, .046), (.052, .043, .036), (.034, .030, .028)], k=.05, bones=['head'])
brow = HLimb([(.030, -1.335, .762), (.070, -1.275, .794), (.098, -1.20, .806), (.098, -1.10, .800), (.080, -1.00, .772)], [.014, .024, .027, .024, .014], k=.040, bones=['head'])
body = Body(trunk, neck, tl, *two(arm, paw, leg, foot), skull, *two(cheeks), muzzle, *two(brow), *two(Ell(EYE - ED * .012, ER * 1.12, k=.022, bones=['head'])))
skin = body.mesh(.0190, relax=26, tau=.030)
HAUNCH, SHOULDER = V(.42, .36, .665), V(.33, -.38, .575)


def zig(x, n=1.0):
    return np.arcsin(np.sin(x * 2 * np.pi * n) * .96) / math.asin(.96)


def coil(y, z, r, turns=2.1, w=.013, ph=0.0):
    """How deep a point lies in a painted coil of radius r (metres; positive inside the line)."""
    d, a = np.hypot(y, z), (np.arctan2(z, y) + ph) / (2 * np.pi)
    step = r / turns
    k = d / step - (a % 1)
    return np.where((d < r) & (d > .012), w - np.abs(k - np.round(k)) * step, -1)


def cuff(c, z, k, at, w=.050, amp=.008):
    """A painted ring: cocoa, with a turquoise zigzag between two sand lines. z along the limb, k = angle in turns."""
    d = np.abs(z - at)
    c = lay(c, COCOA, edge(w - d, .003))
    c = lay(c, SAND, edge(.0055 - np.abs(d - w * .76), .0025))
    return lay(c, TUR, edge(.0125 - np.abs(z - at - amp * zig(k)), .0025))


def skin_paint(p, q):
    n = len(p)
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    x, y, z = a.T
    c = np.tile(rgb(HIDE), (n, 1))
    c = lay(c, HIDE2, smoothstep(z, .45, .80) * smoothstep(z, 1.05, .82) * .55)
    c = lay(c, HIDE3, smoothstep(-z, -.40, -.05) * .8)
    # the back: a dark saddle whose edge runs down in long leaning tongues
    tt, ta, tr = tl.coords(p)
    s = tt * tl.L
    trk = (y > -.95) & (y < .80)
    ph = (y + .30 * (z - .75)) / .235
    line = pchip(np.array([-1.0, -.7, -.45, .0, .45, .9]), np.array([.74, .70, .74, .90, .93, .86]), y)
    dep = .5 + .5 * np.cos(2 * np.pi * ph)
    c = lay(c, COCOA, edge(z - line + .175 * dep ** 2.2 * smoothstep(y, -.9, -.4), .004) * trk)
    c = lay(c, SAND, edge(.0065 - np.abs(z - line + .175 * dep ** 2.2 * smoothstep(y, -.9, -.4) + .020), .003) * trk * (y > -.80))
    # sand below: throat, belly, underside of the tail
    belly = lay(np.tile(rgb(SAND), (n, 1)), SAND2, smoothstep(-z, -.62, -.40) * .7)
    under = pchip(np.array([-1.1, -.8, -.5, .0, .5, .75]), np.array([.66, .565, .50, .49, .54, .60]), y)
    c = lay(c, belly, edge(under + .012 * np.cos(y * 26) - z, .004) * (x < .27) * (y < .80) * (y > -1.0) * np.where(np.abs(y + .40) < .16, x < .17, True) * np.where(np.abs(y - .42) < .24, x < .13, True))
    back = y > .80
    b = lay(c, COCOA, edge((62 + 24 * zig(s / .20) - np.abs(ta)) * rad(1) * np.minimum(tr, .2), .004))
    b = lay(b, TUR, edge((14 + 22 * zig(s / .20) - np.abs(ta)) * rad(1) * np.minimum(tr, .2), .004))
    b = lay(b, belly, edge((np.abs(ta) - 122) * rad(1) * np.minimum(tr, .2), .004))
    c = np.where(back[:, None], b, c)
    for l, lo_ in ((arm, .33), (leg, .36)):                                # cuffs above the feet
        t, g, r = l.coords(a)
        near = (x > .19) * (z < lo_) * (np.abs(y - l.c[110][1]) < .30)
        c = np.where(near[:, None], cuff(c, z, g / 360 * 8, .205 if l is arm else .235), c)
    # his sign: a coil on the haunch, a small sun on the shoulder
    on = (x > .25)
    e = np.hypot(y - HAUNCH[1], z - HAUNCH[2])
    c = lay(c, COCOA, edge(.148 - e, .003) * on)
    c = lay(c, SAND, edge(.006 - np.abs(e - .137), .0025) * on)
    c = lay(c, TUR, edge(coil(y - HAUNCH[1], z - HAUNCH[2], .120, 2.0, .0145), .003) * on)
    # head
    h = y < -.93
    w = a
    u = unhd(p)
    ux, uy, uz = np.abs(u[:, 0]), u[:, 1], u[:, 2]
    k = lay(np.tile(rgb(HIDE), (n, 1)), HIDE2, .5 * smoothstep(uz, .70, .80))
    k = lay(k, belly, edge(.693 - .022 * smoothstep(-uy, 1.20, 1.42) - uz, .003))
    crown = edge(uz - .790 - .02 * np.cos((uy + 1.1) * 30), .003) * edge(.070 + .12 * (uy + 1.32) - ux, .003)
    k = lay(k, COCOA, crown)
    k = lay(k, TUR, edge(.020 * smoothstep(-uy, .90, 1.05) - ux, .0025) * (uz > .74) * (uy > -1.36))
    ey = np.linalg.norm(w - EYE, axis=1)
    k = lay(k, COCOA, edge(ER * 1.42 - ey, .003))
    stripe = np.abs(uz - .755 - .10 * (uy + 1.18)) 
    k = lay(k, COCOA, edge(.022 - stripe, .003) * edge(uy + 1.20, .003) * (ux > .05))
    k = lay(k, TUR, edge(.010 - stripe, .0025) * edge(uy + 1.165, .003) * (ux > .05))
    k = lay(k, '#f3dcae', edge(-uy - 1.352 - .35 * ux + .30 * (uz - .70), .003))      # the beak
    k = lay(k, INK, edge(1 - np.linalg.norm((np.column_stack([ux, uy, uz]) - (.030, -1.402, .712)) / (.010, .018, .007), axis=1), .12))
    return np.where(h[:, None], k, c)


painted(skin, skin_paint)
m.add(skin)

# ---------------------------------------------------------------- the plates: two rows, set like the steps of a stair
PLATES = []


def plate_paint(kind):
    def fn(p, q):
        x, t = q[:, 0], q[:, 2]                                            # -1..1 across, 0..1 up
        r = q[:, 1]                                                        # 0 middle .. 1 rim
        c = ramp(t, (0, COCOA), (.28, HIDE), (.75, HIDE2), (1, '#d89a5e'))
        c = lay(c, ramp(t, (0, COCOA), (1, '#6e3418')), edge(.80 - r, .010))    # a dark field, so that the signs read from afar
        c = lay(c, IVORY, edge(.034 - np.abs(r - .80), .010) * (t > .14))
        X, Z = x * .86, (t - .53) * 1.95
        d, a = np.hypot(X, Z), np.arctan2(Z, X)
        if kind == 0:                                                      # the coil
            s_ = d / .27 - ((a + 1.1) / (2 * np.pi)) % 1
            c = lay(c, TUR, edge(.27 * (.25 - np.abs(s_ - np.round(s_))) * (d > .05), .012) * edge(.56 - d, .012))
        elif kind == 1:                                                    # the sun: a disc and eight strokes
            c = lay(c, TUR, edge(.21 - d, .012))
            c = lay(c, IVORY, edge(.075 - d, .012))
            c = lay(c, TUR, edge((.13 - np.abs(((a / (2 * np.pi) * 8) % 1) - .5) * .8) * d, .010) * edge(.53 - d, .012) * edge(d - .30, .012))
        else:                                                              # the ridge: three peaks, one above the other
            for i in range(3):
                l_ = Z + .42 - .36 * i + .80 * np.abs(X)
                c = lay(c, TUR if i != 1 else IVORY, edge(.075 - np.abs(l_), .012) * edge(.60 - np.abs(X), .012) * edge(.66 - d, .012))
        return c
    return fn


def make_plate(side, i, y, x0, H_, W_, tilt, bone):
    p0, n0 = body.cast(V(side * x0, y, 1.9), V(0, 0, -1))
    p0, n0 = p0[0], n0[0]
    d = unit(V(side * math.sin(rad(tilt)), 0, math.cos(rad(tilt))) + n0 * (0, .9, 0))
    al = unit(V(0, 1, 0) - d * d[1])                                       # along the back
    fn_ = np.cross(al, d) * side
    fn_ = fn_ if fn_[0] * side > 0 else -fn_
    o = p0 - d * .035
    n = 42
    ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ot = .5 + .5 * np.sin(ph)
    wid = np.sign(np.cos(ph)) * np.abs(np.cos(ph)) ** .86 * (.60 + .40 * smoothstep(ot, .0, .48)) * (1 - .10 * smoothstep(ot, .75, 1))
    T = .024 + .055 * H_
    ks = [0, .22, .42, .60, .76, .88, .955, .992]
    prof = lambda k: T * (np.sqrt(np.clip(1 - k ** 5, 0, 1)) * .80 + .20 * np.exp(-((k - .90) / .055) ** 2))
    rows, Q = [], []
    for sg in (1, -1):
        for k in (ks if sg > 0 else ks[::-1]):
            if k == 0:
                continue
            xx, tt_ = wid * k, .5 + (ot - .5) * k
            base = 1 - .25 * smoothstep(tt_, .30, 0)
            lean = .10 * tt_ ** 2                                          # the tips lean back a little
            rows.append(o + np.outer(xx * W_ / 2 + lean * H_, al) + np.outer(tt_ * H_, d) + np.outer(sg * prof(k) * base, fn_))
            Q.append(np.column_stack([xx, np.full(n, k), tt_]))
    mid = [o + al * .025 * H_ + d * .5 * H_ + fn_ * sg * T for sg in (1, -1)]
    v = np.vstack(rows + [np.array(mid)])
    N = len(rows)
    f = grid(np.zeros((N, n, 3)), True)
    f += [(N * n, (j + 1) % n, j) for j in range(n)] + [(N * n + 1, (N - 1) * n + j, (N - 1) * n + (j + 1) % n) for j in range(n)]
    g = outward(Geo(v, f, sharp=180, mat='bone'))
    g.p0 = np.vstack(Q + [[[0, 0, .5], [0, 0, .5]]])
    nm = m.bone(f'pl{"L" if side > 0 else "R"}{i}', tuple(o), tuple(o + d * H_ * .5), bone)
    m.add(painted(g.surface('smooth'), plate_paint((i + (side < 0)) % 3), 'bone'), nm)
    PLATES.append(dict(n=nm, o=o, d=d, al=al, fn=fn_, H=H_, W=W_, T=T, wid=wid, ot=ot, y=y, side=side))


YS = np.array([-.80, -.60, -.37, -.10, .20, .51, .80, 1.06, 1.29])
for side in (1, -1):
    for i, y in enumerate(YS):
        y = y + (.0 if side > 0 else .125)
        k = float(pchip(np.array([-1.0, -.6, -.1, .30, .60, .95, 1.45]), np.array([.14, .26, .49, .625, .575, .37, .15]), np.array(y)))
        x0 = float(pchip(np.array([-1.0, -.5, .2, .8, 1.5]), np.array([.045, .070, .115, .085, .030]), np.array(y)))
        bone = 'neck1' if y < -.52 else 'chest' if y < .05 else 'hips' if y < .84 else tail[int(np.clip((y - .84) // .22, 0, 5))]
        make_plate(side, i, y, x0, k, .115 + .53 * k, 5, bone)
PLATES.sort(key=lambda e: e['y'])

# ---------------------------------------------------------------- the saddle cloth
Y0, Y1_ = -.19, .20
AN = np.linspace(-112, 112, 61)
YY = np.linspace(Y0, Y1_, 19)


def cloth_at(an, y, h):
    """Points on the back: an = degrees from the spine."""
    c, _ = trunk.pos(trunk.near(np.column_stack([0 * y, y, 0 * y + .78]))), 0
    d = np.stack([np.sin(np.radians(an)), 0 * an, np.cos(np.radians(an))], 1)
    st = np.column_stack([0 * y, y, c[:, 2]]) + d * .75
    p, n = body.cast(st, -d)
    return p + n * np.asarray(h)[:, None]


Ag, Yg = np.meshgrid(AN, YY)
hem = smoothstep(np.abs(Ag), 60, 112)
fold = .010 * np.cos(Yg * 38 + np.sign(Ag)) * hem
Yf = Yg + (Yg - .005) * .12 * hem
top = cloth_at(Ag.ravel(), Yf.ravel(), (.020 + fold + .012 * hem).ravel()).reshape(19, 61, 3)
low_ = cloth_at(Ag.ravel(), Yf.ravel(), (.004 + fold * .6).ravel()).reshape(19, 61, 3)
N_ = 19 * 61
v = np.vstack([top.reshape(-1, 3), low_.reshape(-1, 3)])
f = grid(top) + [tuple(i + N_ for i in q[::-1]) for q in grid(top)]
rim = [j for j in range(61)] + [i * 61 + 60 for i in range(1, 19)] + [18 * 61 + j for j in range(59, -1, -1)] + [i * 61 for i in range(17, 0, -1)]
for i in range(len(rim)):
    a, b = rim[i], rim[(i + 1) % len(rim)]
    f.append((b, a, a + N_, b + N_))
g = outward(Geo(v, f, sharp=180, mat='cloth'))
g.p0 = np.vstack([np.column_stack([Ag.ravel(), (Yg.ravel() - Y0) / (Y1_ - Y0), 0 * Ag.ravel() + o]) for o in (1, 0)])
g.w = body.weights(g.v)


def cloth_paint(p, q):
    """Woven bands across the back: deep turquoise, a field of sand diamonds, ochre lines."""
    a, y = np.abs(q[:, 0]), q[:, 1]
    c = np.tile(rgb(TUR3), (len(p), 1))
    c = lay(c, '#10757a', smoothstep(a, 20, 95))
    s_ = (a - 40) / 24                                                     # one figure every 24 degrees
    f_ = np.abs((s_ % 1) - .5) * 2
    v_ = np.abs(y - .5) * 2
    dia = 1 - (f_ + v_ / .62)
    c = lay(c, SAND, edge(dia, .03) * (a > 40) * (a < 88))
    c = lay(c, '#8a2f1c', edge(dia - .28, .03) * (a > 40) * (a < 88))
    c = lay(c, SAND, edge(dia - .62, .03) * (a > 40) * (a < 88))
    for at_, w_, cc in ((.80, .035, OCH), (.70, .012, SAND)):
        c = lay(c, cc, edge(w_ - np.abs(v_ - at_), .012))
    c = lay(c, COCOA, edge(v_ - .92, .012))
    c = lay(c, COCOA, edge(a - 99, .4))
    c = lay(c, OCH, edge(1.6 - np.abs(a - 98), .4))
    return c * (.93 + .07 * np.sin(a * 5.2) * np.sin(y * 150))[:, None]


m.add(painted(g.surface('smooth'), cloth_paint))
for q in (1, -1):                                                          # a rolled hem and tassels
    e = top[:, 60 if q > 0 else 0]
    gg = tube(e, .0135, 10, 2, sharp=180).paint(OCH).use('cloth').surface('smooth')
    gg.w = body.weights(gg.v)
    m.add(gg)
    for j in range(1, 18, 2):
        o = e[j]
        t_ = tube([o + V(0, 0, .004), o + V(q * .012, 0, -.028), o + V(q * .014, 0, -.062), o + V(q * .006, 0, -.092)], [.010, .0165, .0150, .007], 9, 3, sharp=180)
        t_.paint(SAND).tint('#8a2f1c', smoothstep(t_.v[:, 2], o[2] - .030, o[2] - .024))
        t_.use('cloth').surface('smooth')
        t_.w = body.weights(np.tile(o, (len(t_.v), 1)))
        m.add(t_)

# ---------------------------------------------------------------- a woven band round the neck with a stone
nb = band(body, neck, .47, .070, .012, 40)


def nb_paint(p, q):
    c = np.tile(rgb(TUR3), (len(p), 1))
    c = lay(c, SAND, edge(.11 - np.abs(q[:, 1] - .20 * zig(q[:, 0] / (2 * np.pi) * 12)), .03))
    return lay(c, OCH, edge(np.abs(q[:, 1]) - .38, .02))


m.add(painted(nb, nb_paint, 'cloth'))
o_, n_ = body.cast(V(0, -.79, .30), V(0, 0, 1))
o_, n_ = o_[0], unit(n_[0] + V(0, -.75, 0))
m.add(ball((.046, .046, .026), 26, 14).aim(o_ + n_ * .020 + V(0, -.012, .004), n_).paint(TUR).tint('#d6fff6', lambda v, n: smoothstep(n @ n_, .6, 1) * .6).use('gem').surface('smooth'), 'neck1')
m.add(ring(.046, .0105, 30, 9, sharp=180).aim(o_ + n_ * .018 + V(0, -.012, .004), n_).paint(IVORY).use('bone').surface('smooth'), 'neck1')

# ---------------------------------------------------------------- head
jaw = Body(HLimb([(0, -1.08, .668), (0, -1.20, .660), (0, -1.32, .643), (0, -1.415, .634)], [(.075, .013, .036), (.066, .013, .030), (.048, .012, .024), (.028, .010, .018)], k=.02, bones=['jaw']))
m.add(painted(jaw.mesh(.0135), lambda p, q: lay(lay(np.tile(rgb(SAND), (len(p), 1)), SAND2, smoothstep(-unhd(p)[:, 2], -.655, -.615)), '#7d2420', edge(unhd(p)[:, 2] - pchip(np.array([1.0, 1.20, 1.32, 1.43]), np.array([.676, .668, .651, .641]), -unhd(p)[:, 1]), .002))))


def eye_paint(p, q):
    d = unit(q)
    a = np.degrees(np.arccos(np.clip(-d[:, 1], -1, 1)))
    x, z = d[:, 0], d[:, 2]
    c = np.tile(rgb('#2a120a'), (len(p), 1))
    c = lay(c, ramp((z + .7) / 1.4, (0, '#ffe08a'), (.5, '#f59a1c'), (1, '#a84e08')), edge((62 - a) * rad(1) * ER, .0015))
    c = lay(c, INK, edge(1 - np.hypot(x / .17, z / .66), .05))
    for cx, cz, r in ((-.24, .22, .13),):
        c = lay(c, '#ffffff', edge(1 - np.hypot(x - cx, z - cz) / r, .06))
    return c


SX = unit(np.cross((0, 0, 1), ED))
EU = np.cross(ED, SX)
eb = ball(ER, 32, 20)
eb.v = eb.v[:, [0, 2, 1]] * (1, -1, 1)
eb.p0 = eb.v.copy()
m.add(painted(eb, eye_paint, 'gem').aim(EYE, EU, ED), 'head', mirror=True)


def lid(R, a0, a1, col, tilt, thick=.006):
    """Half a hollow ball over the eye, from angle a0 (its rolled edge) round to a1."""
    b = np.radians(np.linspace(-86, 86, 25))
    s_ = 1 if a1 > a0 else -1
    rows = []
    for al, r in [(a0 + 6 * s_, R - .0008), (a0 + s_, R - .0004), (a0 - s_, R + thick * .45), (a0 + 1.5 * s_, R + thick * .9), (a0 + 7 * s_, R + thick), *[(x, R + thick) for x in np.linspace(a0 + 18 * s_, a1, 12)]]:
        al = math.radians(al)
        rows.append(np.stack([np.sin(b) * r, -np.cos(b) * math.cos(al) * r, np.cos(b) * math.sin(al) * r], 1))
    P = np.array(rows)
    g = Geo(P.reshape(-1, 3), grid(P), sharp=180)
    if (g.normals() * g.v).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col).rot(0, tilt, 0).surface('smooth').aim(EYE, EU, ED)


m.add(lid(ER * 1.03, 7, 176, HIDE3, 23), 'lid.L', mirror=True)
m.add(lid(ER * 1.02, -30, -176, HIDE3, 6, .005), 'head', mirror=True)

# ---------------------------------------------------------------- nails
for bone, c_, rx, ry, k in (('hand.L', V(.315, -.465, 0), .080, .100, 1.0), ('foot.L', V(.345, .455, 0), .084, .116, 1.08)):
    for a in (-42, 0, 42):
        d = V(math.sin(rad(a)), -math.cos(rad(a)), 0)
        g = ball((.041 * k, .050 * k, .028 * k), 18, 11).rot(-10, 0, 0).aim(c_ + V(0, 0, .030) + d * (rx, ry, 0), (0, 0, 1), d)
        m.add(painted(g, lambda p, q: ramp(p[:, 2], (0, '#c79a62'), (.03, '#f0d6a4'), (.065, '#fff3d8')), 'bone'), bone, mirror=True)

# ---------------------------------------------------------------- the spikes of the tail: long and smooth, with round ends
def horn_c(p, q):
    t = q[:, 2]
    c = ramp(t, (0, '#7c4a26'), (.22, '#c99a63'), (.55, SAND), (1, '#fffaf0'))
    c = lay(c, COCOA, edge(.030 - np.abs(t - .30), .006))
    return lay(c, TUR, edge(.012 - np.abs(t - .30), .006))


def spike(bone, a, d, L, r, bend):
    a, d, bend = V(*a), unit(d), V(*bend)
    m.add(painted(horn([a - d * .05, a + d * L * .35 + bend * .25, a + d * L * .72 + bend * .7, a + d * L + bend], [r, r * .90, r * .60, r * .27], 18, 5), horn_c, 'bone'), bone, mirror=True)
    m.add(ring(r * 1.02, r * .20, 24, 8, sharp=180).aim(a + d * .030, d).paint(COCOA).use('skin').surface('smooth'), bone, mirror=True)


TD = unit(V(*TAIL[-1]) - V(*TAIL[-2]))
spike(tail[-2], V(.045, 1.80, .985), V(.86, .28, .34), .42, .047, V(0, .06, .05))
spike(tail[-1], V(.040, 2.00, 1.130), V(.74, .50, .42), .46, .046, V(0, .05, .08))
m.add(painted(horn([V(*TAIL[-1]) - TD * .06, V(*TAIL[-1]) + TD * .03, V(*TAIL[-1]) + TD * .075], [.056, .052, .030], 18, 4), lambda p, q: ramp(q[:, 2], (0, HIDE3), (1, COCOA)), 'skin'), tail[-1])

# ================================================================ motion
GLOW, WHITE_, SANDL = '#28d8c8', '#eafffb', '#eabf82'
ROOT = lambda n, h, par='root': m.bone(n, tuple(h), tuple(V(*h) + V(0, 0, .1)), par)
LEGS = [('FL', ('arm1.L', 'arm2.L', 'hand.L')), ('FR', ('arm1.R', 'arm2.R', 'hand.R')), ('HL', ('leg1.L', 'leg2.L', 'foot.L')), ('HR', ('leg1.R', 'leg2.R', 'foot.R'))]
ONE, TWO = ('FL', 'HR'), ('FR', 'HL')
for n in ('fx_cut0', 'fx_cut1', 'fx_cut2', 'fx_cut3', 'fx_star', 'fx_wave1', 'fx_wave2', 'fx_guard1', 'fx_guard2', 'fx_block', 'fx_blockring', 'fx_dig', 'fx_arch'):
    ROOT(n, (0, 0, .05))
for i in range(6):
    ROOT(f'fx_step{i}', (0, 0, .03))
for e in PLATES:
    ROOT('fx_' + e['n'], e['o'] + e['d'] * e['H'] * .5, e['n'])

mo = Motion(m, {'neck1': (-3, 0, 0), 'neck2': (-3, 0, 0), 'head': (9, 0, 0), 'jaw': (-3, 0, 0)}, legs=[('foot' + n, b) for n, b in LEGS], chains=[(tail, 9.0, 5.0, .4)])
CB = V(0, .12, .78)


class Keys(dict):
    def at(s, f, **k):
        for n, x in k.items():
            s.setdefault(f, {})[n.replace('__', '.')] = x

    def body(s, f, x=0, y=0, z=0, pitch=0, roll=0, yaw=0, **k):
        """Move the whole trunk: it turns about its middle."""
        h = m.bones['hips'][0]
        s.at(f, hips=dict(loc=tuple(rotm(pitch, roll, yaw) @ (h - CB) + CB + V(x, y, z) - h), rot=(pitch, roll, yaw)), **k)

    def plant(s, f, leg, x=0, y=0, z=0, yaw=0, pitch=0, out=0):
        E = m.bones[dict(LEGS)[leg][2]][0]
        T = rotm(0, 0, yaw) @ ((E - CB) * V(1, 1, 0) * (1 + out)) + CB * V(1, 1, 0) + V(x, y, z)
        s.at(f, **{'foot' + leg: dict(loc=tuple(T - E * V(1, 1, 0)), rot=(pitch, 0, yaw))})

    def tail(s, f, *a, z=()):
        z = tuple(z) + (0,) * 6
        for i, (b, x) in enumerate(zip(tail, a)):
            s.at(f, **{b: (x, 0, z[i])})


def lids(a):
    e = Matrix.Rotation(rad(a), 3, Vector(-SX)).to_euler('XYZ')
    return both('lid', *(math.degrees(q) for q in e))


def fan(e, a):
    """Rotation that lays a plate out to its side by a degrees."""
    return tuple(math.degrees(q) for q in Matrix.Rotation(rad(a * e['side']), 3, Vector(e['al'])).to_euler('XYZ'))


# ================================================================ idle: slow breath; the plates sway one after the other
IL = 90


def idle(f):
    w = 2 * math.pi * f / IL
    o = {'hips': dict(loc=(0, 0, .009 * math.sin(2 * w))), 'chest': (.8 * math.sin(2 * w - .5), 0, 0), 'neck1': (1.6 * math.sin(2 * w - 1), 0, 4 * math.sin(w)), 'neck2': (1.2 * math.sin(2 * w - 1.2), 0, 5 * math.sin(w - .2)),
         'head': (-2.4 * math.sin(2 * w - 1.4), 2.5 * math.sin(w - .6), 7 * math.sin(w - .4)), 'jaw': (1.2 + 1.2 * math.sin(2 * w), 0, 0)}
    for i, b in enumerate(tail):
        o[b] = (1.6 * math.sin(2 * w - .5 * i), 0, 5.0 * math.sin(w - .45 * i))
    for e in PLATES:
        o[e['n']] = fan(e, 2.4 * math.sin(2 * w - e['y'] * 2.2))
    return o


K = Keys()
for f, a in ((26, 0), (30, 58), (31, 58), (35, 0), (66, 0), (70, 58), (71, 58), (75, 0)):
    K.setdefault(f, {}).update(lids(a))
IDLE = mo.clip('idle', IL, K, live=idle, loop=True)

# ================================================================ attack: he coils away, comes in and turns, and the tail goes through the rival like a scythe
K = Keys()
L, HITF, YT = 74, 30, -.95
K.body(6, 0, .10, -.05, 1, -3, -20); K.body(11, 0, .14, -.09, 1, -4, -30)
K.at(11, neck1=(0, 0, 10), neck2=(0, 0, 12), head=(-4, 0, 14), jaw=(10, 0, 0))
K.tail(11, -2, -1, 0, 0, 0, 0, z=(-10, -10, -9, -8, -7, -6))
K.body(16, 0, -.10, .03, -3, 0, 22); K.body(21, 0, YT * .55, -.02, 0, 5, 90); K.body(25, 0, YT * .9, -.05, 0, 7, 138)
K.body(HITF, 0, YT, -.08, 0, 5, 196); K.body(34, 0, YT, -.08, 0, 2, 216); K.body(43, 0, YT, -.07, 0, 0, 222)
K.at(21, neck1=(0, 0, 10), neck2=(0, 0, 14), head=(0, 0, 18), jaw=(4, 0, 0)); K.at(HITF, neck1=(0, 0, 22), neck2=(0, 0, 26), head=(0, 6, 30), jaw=(14, 0, 0)); K.at(43, neck1=(0, 0, 24), neck2=(0, 0, 28), head=(0, 6, 32), jaw=(8, 0, 0))
K.tail(18, -1, 0, 0, 0, 0, 0, z=(-9, -10, -10, -9, -8, -7)); K.tail(25, -5, -4, -3, -2, -2, 0, z=(-15, -14, -12, -10, -8, -6))
K.tail(HITF, -6, -5, -4, -3, -3, -2, z=(5, 6, 6, 5, 5, 4)); K.tail(35, -4, -3, -2, -2, -1, 0, z=(17, 15, 12, 10, 8, 7)); K.tail(43, -2, -2, -1, 0, 0, 0, z=(12, 10, 8, 7, 6, 5))
where = {n: (0, 0) for n, _ in LEGS}


def walk(steps, y0, y1, a0, a1, h=.11):
    for f0, f1, yaw, who in steps:
        t = (yaw - a0) / (a1 - a0)
        y = y0 + (y1 - y0) * min(t, 1)
        for n in who:
            yo, yy = where[n]
            K.plant(f0, n, 0, yy, 0, yo); K.plant((f0 + f1) / 2, n, 0, (yy + y) / 2, h, (yo + yaw) / 2, 14); K.plant(f1, n, 0, y, 0, yaw)
            where[n] = (yaw, y)


walk([(3, 7, -14, ONE), (6, 10, -28, TWO)], 0, .12, 0, -28)
walk([(11, 15, 20, ONE), (14, 18, 64, TWO), (17, 21, 104, ONE), (20, 24, 148, TWO), (23, 28, 200, ONE), (26, 31, 206, TWO)], 0, YT, 0, 190)
walk([(44, 49, 262, ONE), (48, 53, 300, TWO), (52, 57, 338, ONE), (56, 61, 360, TWO), (60, 65, 360, ONE)], YT, 0, 206, 360)
K.body(47, 0, YT, -.04, 0, 0, 230); K.body(54, 0, YT * .5, -.02, 0, 4, 296); K.body(62, 0, -.02, -.04, 0, 0, 354); K.body(67, 0, 0, -.02, 0, 0, 360); K.body(L, 0, 0, 0, 0, 0, 360)
for n, _ in LEGS:
    K.plant(L, n, 0, 0, 0, 360)
K.tail(54, 2, 2, 2, 1, 0, 0, z=(-7, -7, -7, -6, -5, -4)); K.tail(65, 0, 0, 0, 0, 0, 0)
K.at(54, neck1=(0, 0, 6), neck2=(0, 0, 8), head=(0, 0, 10), jaw=(0, 0, 0)); K.at(65, neck1=(0, 0, 0), neck2=(0, 0, 0), head=(0, 0, 0))
for f, a in ((4, 0), (10, 22), (HITF, 24), (44, 22), (52, 0)):
    K.setdefault(f, {}).update(lids(a))


def flare(f):
    """The plates lie back in the turn and spring up at the blow."""
    a = float(pchip(np.array([0, 10, 24, HITF, 34, 44, 60, L]), np.array([0, -6, 14, -8, 4, 0, 0, 0.]), np.array(float(f))))
    return {e['n']: fan(e, a) for e in PLATES}


WORLD = mo.clip('attack', L, K, live=flare, hit=HITF)
TIP = V(0, 2.22, 1.32)                                                     # between the points of the spikes
bone_at = lambda W, b, p: W[b][0] @ (np.asarray(p) - m.bones[b][0]) + W[b][1]
tip_at = lambda f: bone_at(WORLD[f], tail[-1], TIP)
in_at = lambda f: bone_at(WORLD[f], tail[-3], V(0, 1.62, .90))
HIT = tip_at(HITF)
print('claw lands: tail at the blow', HIT.round(2), 'front most', min((tuple(tip_at(f).round(2)) for f in range(20, 45)), key=lambda q: q[1]))


def anchor(name, p):
    m.bones[name] = (V(*p), V(*p) + V(0, 0, .1), m.bones[name][2])


# the sweep: a broad scythe of light along the true path of the spikes, in four pieces that follow each other
F0, F1 = 20, HITF + 3
fr = np.linspace(F0, F1, 65)
smooth_path = lambda at_: np.stack([pchip(np.arange(F0 - 2, F1 + 3).astype(float), np.array([at_(f) for f in range(F0 - 2, F1 + 3)])[:, i], fr) for i in range(3)], 1)
pa, pb = smooth_path(tip_at), smooth_path(in_at)
kk = np.linspace(0, 1, 65)
for i in range(4):
    s_ = slice(16 * i, 16 * i + 17)
    a, b, k = pa[s_], pb[s_], kk[s_][:, None]
    ow = unit(a - b)
    P = np.stack([a + ow * .10, a - ow * .04, a + (b - a) * (.15 + .20 * k), a + (b - a) * (.30 + .75 * k)])
    al = np.minimum(1, k[:, 0] ** .6 * 1.05)
    anchor(f'fx_cut{i}', a.mean(0))
    m.add(fxgeo(P.reshape(-1, 3), grid(P), [GLOW] * 17 + [WHITE_] * 17 + [GLOW] * 17 + ['#0d7f86'] * 17, np.concatenate([al * .55, al, al * .75, al * 0])), f'fx_cut{i}')
tilt = lambda g: g.aim((0, 0, 0), (0, .53, .85), (0, -.85, .53))


def curls(name, c, R, n=6, col=GLOW, w=.15, up=.55, turn=1.15, al=.95):
    for j in range(n):
        a = 2 * math.pi * j / n + .3 + np.linspace(0, turn, 9)
        q = R * (.55 + .75 * np.linspace(0, 1, 9) ** 1.2)
        P = np.stack([q * np.cos(a), q * np.sin(a), .02 + R * up * np.linspace(0, 1, 9) ** 2], 1) + V(*c)
        m.add(ribbon(P, R * w, (0, 0, 1), col, WHITE_, al, (.25, 1), 3), name)


anchor('fx_star', HIT); anchor('fx_wave1', HIT); anchor('fx_wave2', HIT * (1, 1, 0) + V(0, 0, .04))
m.add(tilt(star(.95, .17, 4, 45, '#ffffff', '#ffd48a')).move(*(HIT + V(0, 0, .05))), 'fx_star')
m.add(tilt(star(.66, .17, 4, 0, '#ffffff', GLOW)).move(*(HIT + V(0, -.02, .07))), 'fx_star')
m.add(tilt(hoop(.62, .13, GLOW, WHITE_, 1, 60).rot(90, 0, 0)).move(*HIT), 'fx_wave1')
m.add(hoop(.95, .15, GLOW, WHITE_, .95, 72).move(*(HIT * (1, 1, 0) + V(0, 0, .04))), 'fx_wave2')
for i in range(6):
    curls(f'fx_step{i}', (0, 0, 0), .24, 5, SANDL, .17, .5)
STEP = [(15, 'FL'), (18, 'FR'), (24, 'HL'), (28, 'FL'), (53, 'FR'), (61, 'HL')]
fx = []
for i, (f, lg) in enumerate(STEP):
    p0 = WORLD[f][dict(LEGS)[lg][2]][1]
    fx.append(dict(bone=f'fx_step{i}', start=f - 1, peak=f + 3, hold=f + 4, end=f + 9, loc=(p0[0], p0[1], 0)))
for i in range(4):
    f = F0 + (F1 - F0) * (i + .6) / 4
    fx.append(dict(bone=f'fx_cut{i}', start=f - 1.5, peak=f, hold=HITF + 4 + i, end=HITF + 9 + i, scale=lambda q: 1.0))
fx += [dict(bone='fx_star', start=HITF - 2, peak=HITF, hold=HITF + 2, end=HITF + 7, scale=1.1), dict(bone='fx_wave1', start=HITF - 1, peak=HITF + 5, hold=HITF + 6, end=HITF + 11, scale=1.25),
       dict(bone='fx_wave2', start=HITF - 1, peak=HITF + 6, hold=HITF + 8, end=HITF + 15, scale=1.2)]
mo.clip('attack', L, K, live=flare, fx=fx, hit=HITF)

# ================================================================ defend: he lowers himself, and the plates light up in a row
for e in PLATES:                                                           # the light of a plate: its rim and its field, on both sides
    n = len(e['wid'])
    for sg in (1, -1):
        rows = []
        for k, h in ((1.10, 0), (.99, .30), (.84, 1.06), (.68, 1.04)):
            xx, tt_ = e['wid'] * k, .5 + (e['ot'] - .5) * k
            rows.append(e['o'] + np.outer(xx * e['W'] / 2 + .10 * tt_ ** 2 * e['H'], e['al']) + np.outer(tt_ * e['H'], e['d']) + e['fn'] * sg * (e['T'] * h + .004))
        P = np.array(rows)
        up_ = np.tile(smoothstep(e['ot'], .10, .34), 4)
        m.add(fxgeo(P.reshape(-1, 3), grid(P, True), [GLOW] * 2 * n + ['#b4fff4'] * n + [GLOW] * n, np.repeat([0, 1, .95, 0], n) * up_), 'fx_' + e['n'])
K = Keys()
DL, GA, GB = 68, 13, 48
K.body(5, 0, .02, .03, -2, neck1=(-6, 0, 0), head=(-6, 0, 0), jaw=(10, 0, 0)); K.tail(5, 5, 4, 3, 3, 2, 2)
for f in (11, 16, 25, 37, GB):
    K.body(f, 0, .02 + .01 * (f == 16), -.255 + .02 * (f == 16), 3)
K.body(29, 0, .12, -.26, 0)
for f in (11, GB):
    K.at(f, chest=(2, 0, 0), neck1=(1, 0, 0), neck2=(-1, 0, 0), head=(2, 0, 0), jaw=(0, 0, 0)); K.tail(f, 6, 6, 6, 6, 5, 4)
for lg, o in (('FL', .20), ('FR', .20), ('HL', .15), ('HR', .15)):
    K.plant(5, lg); K.plant(8, lg, z=.05, out=o * .6, pitch=-8); K.plant(11, lg, out=o); K.plant(GB + 2, lg, out=o); K.plant(GB + 6, lg, z=.06, out=o * .5, pitch=8); K.plant(GB + 10, lg)
K.body(GB + 9, 0, 0, .02, -1); K.body(GB + 14, 0, 0, -.01)
K.at(GB + 10, chest=(0, 0, 0), neck1=(-4, 0, 0), neck2=(0, 0, 0), head=(-4, 0, 0), jaw=(6, 0, 0)); K.tail(GB + 10, 3, 3, 2, 2, 0, 0)
for f, a in ((6, 0), (12, 26), (26, 26), (28, 50), (34, 26), (GB, 26), (GB + 8, 0)):
    K.setdefault(f, {}).update(lids(a))
order = {e['n']: (e['y'] + .80) / 2.25 for e in PLATES}


def ridge(f, up=8, down=GB):
    """One plate after the other opens outwards, from the nape to the tail, and stands."""
    o = {}
    for e in PLATES:
        d = order[e['n']] * 9
        a = float(smoothstep(f, up + d - 3, up + d + 2)) * (1 - float(smoothstep(f, down + d * .5, down + 7 + d * .5)))
        hop = math.sin(math.pi * np.clip((f - up - d + 2) / 7, 0, 1)) * (1 if f < down else 0)
        r = f - 28 - order[e['n']] * 7
        hit = 9 * math.sin(r * .95) * math.exp(-r * .26) if r > 0 and down == GB else 0
        o[e['n']] = dict(rot=fan(e, 10 * a + 9 * hop + hit * a), scale=1 + .09 * a + .10 * hop)
    return o


for nm, R, w, k, rev in (('fx_guard1', 1.42, .10, 8, 1), ('fx_guard2', 1.66, .055, 12, -1)):      # rings on the ground, built from even arcs
    for j in range(k):
        a = np.linspace(.10, 2 * math.pi / k - .10, 9) + 2 * math.pi * j / k
        d = np.stack([np.cos(a), np.sin(a) * 1.25, 0 * a], 1)
        P = np.stack([d * q for q in (R - w, R - w * .6, R - w * .3, R)]) + V(0, .1, .04)
        m.add(fxgeo(P.reshape(-1, 3), grid(P), [GLOW] * 9 + [WHITE_] * 18 + [GLOW] * 9, np.repeat([0, 1, 1, .5], 9)), nm)
curls('fx_dig', (0, .1, 0), 1.02, 9, SANDL, .12, .28, .6)
BL = V(0, -1.62, .72)
anchor('fx_block', BL); anchor('fx_blockring', BL)
m.add(tilt(star(.78, .13, 4, 45, '#ffffff', '#ffd48a')).move(*BL), 'fx_block')
m.add(tilt(star(.52, .13, 4, 0, '#ffffff', GLOW)).move(*(BL + V(0, -.02, .02))), 'fx_block')
m.add(tilt(hoop(.62, .11, GLOW, '#ffffff', 1, 60).rot(90, 0, 0)).move(*BL), 'fx_blockring')
# a wall of light that runs along the ridge, high above the plates
anchor('fx_arch', (0, .30, .55))
t = np.linspace(-1, 1, 49)
for x_, al, hh in ((.0, .62, 1.0), (.0, 1, .06)):
    base_ = np.column_stack([0 * t, .28 + 1.52 * t, .52 + 1.42 * np.sqrt(np.clip(1 - np.abs(t) ** 2.4, 0, 1))])
    c_ = V(0, .28, .50)
    P = np.stack([c_ + (base_ - c_) * q for q in ((1.0, .93, .80) if hh == 1 else (1.035, 1.012, .99))])
    n = len(t)
    e_ = smoothstep(1 - np.abs(t), 0, .18)
    m.add(fxgeo(P.reshape(-1, 3), grid(P), [GLOW if hh == 1 else WHITE_] * n + [GLOW] * n + ['#12858a'] * n, np.concatenate([al * e_, al * .45 * e_ if hh == 1 else al * e_, 0 * e_])), 'fx_arch')
fx = [dict(bone='fx_dig', start=9, peak=14, hold=15, end=22)]
for e in PLATES:
    d = order[e['n']] * 9
    fx.append(dict(bone='fx_' + e['n'], start=6 + d, peak=9 + d, hold=GB - 2 + d * .5, end=GB + 4 + d * .5, scale=lambda f, d=d: 1 + .10 * math.exp(-((f - 9 - d) / 2.5) ** 2) + .10 * math.exp(-((f - 30 - d * .7) / 2.5) ** 2)))
fx += [dict(bone='fx_guard1', start=11, peak=16, hold=GB - 3, end=GB + 3, rot=lambda f: (0, 0, 0)), dict(bone='fx_guard2', start=13, peak=19, hold=GB - 5, end=GB + 1),
       dict(bone='fx_arch', start=15, peak=21, hold=GB - 4, end=GB + 3, scale=lambda f: (1, 1, 1 + .05 * math.exp(-((f - 31) / 3) ** 2))),
       dict(bone='fx_block', start=25, peak=27, hold=29, end=34), dict(bone='fx_blockring', start=26, peak=31, hold=31, end=37, scale=1.3)]
WD = mo.clip('defend', DL, K, live=ridge, fx=fx, guard=(GA, GB - 1))

# ================================================================ summon: he lies on the card with folded plates; they rise in a row, he stands up and stamps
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
SL, RISE, STAMP = 64, 10, 40
for f in (0, RISE):
    K.body(f, 0, .04, -.30, 3, chest=(4, 0, 0), neck1=(4, 0, 0), neck2=(1, 0, 0), head=(-1, 0, 0), jaw=(0, 0, 0))
    K.tail(f, -8, -5, -3, -1, 0, 0, z=(9, 9, 9, 8, 7, 6))
    K.setdefault(f, {}).update(lids(62))
for lg, o in (('FL', .24), ('FR', .24), ('HL', .20), ('HR', .20)):
    s0 = 17 + dict(HL=0, HR=3, FL=6, FR=9)[lg]
    K.plant(0, lg, out=o); K.plant(s0, lg, out=o); K.plant(s0 + 3, lg, z=.09, out=o * .5, pitch=10); K.plant(s0 + 6, lg)
K.body(22, 0, .05, -.16, 7, 2); K.body(29, 0, .08, .02, -3, -2)
K.body(35, 0, .15, .10, -17); K.body(37, 0, .15, .10, -17)                 # rears up, both forefeet off the ground
for lg in ('FL', 'FR'):
    K.plant(32, lg); K.plant(36, lg, 0, -.04, .30, 0, 30); K.plant(STAMP, lg)
K.body(STAMP, 0, -.02, -.07, 4); K.body(44, 0, .0, -.05, 3); K.body(54, 0, 0, .008, 0)
K.at(28, chest=(0, 0, 0), neck1=(2, 0, 0), neck2=(2, 0, 0), head=(4, 0, 0)); K.at(36, neck1=(6, 0, 0), neck2=(5, 0, 0), head=(6, 0, 0), jaw=(14, 0, 0))
K.at(STAMP + 2, neck1=(-10, 0, 0), neck2=(-8, 0, 0), head=(-10, 0, 0), jaw=(26, 0, 0)); K.at(STAMP + 9, neck1=(-9, 0, 0), neck2=(-7, 0, 0), head=(-9, 0, 0), jaw=(24, 0, 0)); K.at(59, neck1=(0, 0, 0), neck2=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.tail(28, 6, 6, 5, 4, 3, 2); K.tail(36, -4, 2, 6, 8, 8, 6); K.tail(STAMP + 1, 14, 12, 10, 8, 6, 5); K.tail(52, 2, 2, 1, 0, 0, 0)
for f, a in ((14, 62), (19, 8), (36, 8), (STAMP, 20), (52, 20), (60, 0)):
    K.setdefault(f, {}).update(lids(a))


def unfold(f):
    """Folded flat along his sides, the plates stand up one after the other, from the nape to the tail."""
    o = {}
    for e in PLATES:
        d = RISE + order[e['n']] * 13
        t = np.clip((f - d) / 9, 0, 1)
        a = 58 * (1 - float(smoothstep(t, 0, .62))) - 11 * math.sin(math.pi * np.clip((t - .45) / .55, 0, 1))
        r = f - STAMP - order[e['n']] * 5
        a += 8 * math.sin(r * .95) * math.exp(-r * .24) if r > 0 else 0
        o[e['n']] = dict(rot=fan(e, a * (1 - float(smoothstep(f, SL - 8, SL)))))
    return o


ST = V(0, -.62, .05)
fx = [dict(bone='fx_guard1', start=2, peak=9, hold=20, end=28), dict(bone='fx_dig', start=STAMP - 1, peak=STAMP + 5, hold=STAMP + 6, end=STAMP + 13)]
for e in PLATES:
    d = RISE + order[e['n']] * 13 + 4
    fx.append(dict(bone='fx_' + e['n'], start=d, peak=d + 4, hold=d + 8, end=d + 15))
to = tuple(ST - HIT * (1, 1, 0) - V(0, 0, .02))
fx += [dict(bone='fx_wave2', start=STAMP - 1, peak=STAMP + 6, hold=STAMP + 8, end=STAMP + 14, loc=to, scale=1.35), dict(bone='fx_guard2', start=STAMP, peak=STAMP + 7, hold=STAMP + 8, end=STAMP + 13)]
mo.clip('summon', SL, K, live=unfold, settled=True, fx=fx, after=joined(IDLE[0], SL))

if __name__ == '__main__':
    m.finish(soft=1, ao=.35, ao_dist=.25, ao_tint='#5a3038', card=dict(clip='idle', frame=0, yaw=33, pitch=-2, zoom=1.38, shift=(-.055, 0)))
