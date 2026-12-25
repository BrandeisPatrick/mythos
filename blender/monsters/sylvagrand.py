"""Sylvagrand, Heart of the Old Forest: the oldest tree, risen. A giant of twisted roots and layered bark with moss like fur on his shoulders, a
stern carved face behind a parted beard of wisteria, a golden heart in the hollow of his chest, and a crown of branches with leaves, blossoms, lanterns
and birds. His right arm is an oak trunk, his left one is woven of vines. The roots he calls are one set: they cage the rival, and they are his wall.

Kit first (soft bodies, paint, motion, shapes; shared with the dinosaurs), then skeleton, body, face, bark, moss, beard, crown, roots, effects, clips.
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
m = Figure('sylvagrand', 'Sylvagrand, Heart of the Old Forest', deck='Garden', role='ace', attribute='EARTH', type='Plant', level=8,
           atk=2800, defense=2900, accent='#ffc83a', range='ranged',
           lore='The old forest had one heart, and in the year of the axes it stood up and walked. '
                'Where it slept there are villages now, and none of them owns a saw.')
_BONES = m.bones
rnd = np.random.default_rng(11)
G0, G1, G2, G3 = '#25381a', '#465c28', '#6d8b3e', '#b3c976'                # bark, dark to light
L0, L1, L2, L3 = '#1f6b2a', '#3fa03a', '#7ccb48', '#d2ee7c'                # leaves
M0, M1, M2 = '#3d7a24', '#83b93a', '#cfe77a'                               # moss
W0, W1, W2 = '#4b2a8c', '#8a63d8', '#d9c4ff'                               # wisteria
WOOD, WOOD2, CREAM = '#5a3a1e', '#a97b45', '#f0dcae'
GOLD, HEART, EYEC, PINK, PINK2 = '#ffc548', '#ffcf3f', '#8dff5a', '#ffd9e8', '#f27fae'

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .08, 1.18), (0, .06, 1.50), 'root')
m.bone('spine', (0, .06, 1.50), (0, .04, 1.90), 'hips')
m.bone('chest', (0, .04, 1.90), (0, -.02, 2.40), 'spine')
m.bone('neck', (0, -.18, 2.42), (0, -.34, 2.52), 'chest')
m.bone('head', (0, -.34, 2.52), (0, -.70, 2.62), 'neck')
m.chain('leg', [(.36, .08, 1.18), (.50, -.10, .74), (.55, .06, .30)], 'hips', '.L')
m.bone('foot.L', (.55, .06, .30), (.55, -.24, .08), 'leg2.L')
m.chain('arm', [(.80, -.02, 2.30), (1.20, .10, 1.72), (1.25, -.20, 1.16)], 'chest', '.L')
m.bone('hand.L', (1.25, -.20, 1.16), (1.25, -.30, .86), 'arm2.L')
m.bone('eye.L', (.128, -.74, 2.662), (.128, -.74, 2.722), 'head')
m.mirror_bones()
m.bone('crownL', (.10, -.38, 2.90), (.45, -.34, 3.35), 'head'); m.bone('crownR', (-.10, -.38, 2.90), (-.45, -.34, 3.35), 'head')
m.bone('backL', (.30, .26, 2.52), (.75, .46, 3.05), 'chest'); m.bone('backR', (-.30, .26, 2.52), (-.75, .46, 3.05), 'chest'); m.bone('backM', (0, .32, 2.55), (0, .62, 3.10), 'chest')

# ---------------------------------------------------------------- body: a core, and strands of root that wind round it
FR = (0, -1, .15)
core = Limb([(0, .08, 1.02), (0, .07, 1.38), (0, .05, 1.78), (0, .01, 2.12), (0, -.02, 2.38), (0, -.02, 2.52)], [(.40, .30, .30), (.36, .28, .29), (.44, .33, .36), (.60, .37, .42), (.64, .34, .38), (.40, .24, .26)], k=.10, bones=['hips', 'spine', 'chest'], up=FR)


def on_core(z, a, h):
    """A point beside the core at height z, a = angle from the front (+ to his left), h out from its skin."""
    t = np.interp(z, core.c[:, 2], core.t)
    c, r = core.pos(np.array([t]))[0], core._lin(core.r, np.array([t]))[0]
    f = r[1] if math.cos(a) > 0 else r[2]
    d = V(math.sin(a) * r[0], -math.cos(a) * f, 0)
    return c + d * (1 + h / np.linalg.norm(d))


STR = []                                                                    # the strands: they start in the legs, turn as they climb, and run out on the shoulders
for i, (a0, tw, r, z1) in enumerate(((.55, 1.15, .100, 2.42), (1.25, 1.10, .115, 2.48), (2.05, 1.05, .105, 2.45), (2.80, 1.05, .120, 2.44), (3.60, 1.05, .105, 2.46), (4.35, 1.10, .118, 2.48), (5.05, 1.15, .100, 2.45), (5.75, 1.20, .095, 2.38))):
    zz = np.linspace(1.00, z1, 7)
    P = [on_core(z, a0 + tw * (z - 1.0) / 1.45 - .5, .022 + .012 * math.sin(z * 5 + i)) for z in zz]
    STR.append(Limb(P, [r * q for q in (1.05, .95, .90, .95, 1.05, 1.0, .75)], k=.030, bones=['hips', 'spine', 'chest']))
yoke = Limb([(0, .08, 2.42), (.36, .06, 2.46), (.66, .02, 2.44), (.90, .0, 2.34)], [(.26, .22), (.27, .23), (.27, .24), (.22, .20)], k=.10, bones=['chest'])
hump = Ell((0, .20, 2.40), (.46, .27, .26), k=.12, bones=['chest'])
leg = Limb([(.27, .08, 1.30), (.40, .00, 1.02), (.50, -.09, .76), (.54, .01, .50), (.55, .06, .28)], [(.27, .30), (.25, .27), (.195, .205), (.165, .175), (.185, .19)], k=.09, bones=['leg1.L', 'leg2.L', 'foot.L'], up=FR, soft=.8)


def wind(L, a0, turns, r, h, t0=.04, t1=.96, n=9, k=.028, bones=None):
    """A strand that winds round a limb."""
    t = np.linspace(t0, t1, n) * L.L
    c, T = L.pos(t), unit(L._lin(L.d, t))
    U = unit(L.up - T * (T @ L.up)[:, None]); S = np.cross(T, U)
    a = a0 + 2 * np.pi * turns * np.linspace(0, 1, n)
    rr = L._lin(L.r, t)
    ru = np.where(np.cos(a) > 0, rr[:, 1], rr[:, 2])
    P = c + U * (np.cos(a) * (ru + h))[:, None] + S * (np.sin(a) * (rr[:, 0] + h))[:, None]
    return Limb(P, [r * (.75 + .35 * math.sin(math.pi * q)) for q in np.linspace(.1, .9, n)], k=k, bones=bones or L.bones)


legs_ = [leg] + [wind(leg, a0, .42, r, .012) for a0, r in ((.4, .075), (1.9, .085), (3.3, .080), (4.8, .078))]
toes = []
for i, (a, R, r) in enumerate(((-90, .47, .105), (-48, .46, .095), (-132, .43, .092), (-4, .40, .085), (184, .33, .078), (62, .37, .085), (118, .36, .080))):
    d = V(math.cos(rad(a)), math.sin(rad(a)), 0); s_ = V(-d[1], d[0], 0) * (.06 if i % 2 else -.06)
    c = V(.55, .04, 0)
    toes.append(Limb([c + d * .05 + V(0, 0, .30), c + d * .19 + V(0, 0, .17), c + d * R * .70 + s_ + V(0, 0, .085), c + d * R + V(0, 0, .040)], [r * 1.05, r, r * .72, r * .34], k=.045, bones=['foot.L']))
# the oak arm (his right): a trunk that grows wider towards the fist
oak = Limb([(-.84, -.01, 2.36), (-1.04, .05, 2.04), (-1.20, .09, 1.74), (-1.245, -.02, 1.46), (-1.255, -.18, 1.18)], [(.215, .225), (.185, .195), (.190, .195), (.245, .25), (.270, .275)], k=.08, bones=['arm1.R', 'arm2.R', 'hand.R'], up=(0, -1, .1), soft=.55)
oaks = [oak] + [wind(oak, a0, .30, r, .010, .16, .98, 8, .026) for a0, r in ((.3, .070), (1.7, .078), (3.0, .072), (4.4, .076), (5.4, .064))]
OC = V(-1.255, -.24, .985)
fist = [Ell(OC, (.265, .275, .235), k=.07, bones=['hand.R'])]
for i, x in enumerate((-.175, -.060, .060, .172)):                        # four thick roots bent into a fist, a thumb across them
    fist.append(Limb([OC + V(x, -.10, .10), OC + V(x * 1.10, -.275, .035), OC + V(x * 1.10, -.290, -.135), OC + V(x, -.120, -.225), OC + V(x * .9, .03, -.20)], [.075, .086, .083, .076, .058], k=.024, bones=['hand.R']))
fist.append(Limb([OC + V(.215, .02, .08), OC + V(.300, -.14, .02), OC + V(.200, -.315, -.03), OC + V(.02, -.365, -.05)], [.080, .080, .070, .050], k=.024, bones=['hand.R']))
# the shoulder of the vine arm
stump = Limb([(.70, .0, 2.40), (.88, .0, 2.26), (1.00, .04, 2.06)], [.215, .195, .120], k=.07, bones=['arm1.L'])
HOL = V(0, -.36, 1.735)
hollow = Ell(HOL, (.215, .26, .300), k=.045, cut=True)
bodyP = [core, *STR, *two(yoke), hump, *two(*legs_), *two(*toes), *oaks, *fist, stump]
body = Body(*bodyP, hollow)
skin = body.mesh(.0530 if not DRAFT else .055, relax=20, tau=.05, even=16)


def grain(c, a, s, n, dark, lite, tw=0.0, w=.10, amp=.07):
    """Carved lines that follow the wood: a = turns round it, s = metres along it."""
    k = (a * n + tw * s + amp * np.sin(s * 6)) % 1
    c = lay(c, dark, edge(w - np.abs(k - .5), .06) * .70)
    return lay(c, lite, edge(w * .55 - np.abs(k - .5 - w * 1.7), .05) * .35)


def skin_paint(p, q):
    n = len(p)
    D = np.stack([f(p)[0] for f in bodyP])
    o = np.argsort(D, 0)[:2]
    near = o[0]
    gap = np.take_along_axis(D, o[1:2], 0)[0] - np.take_along_axis(D, o[:1], 0)[0]      # small in the grooves between two strands
    c = ramp(p[:, 2], (.0, G1), (.9, G2), (2.6, '#839f4a'))
    for i, L in enumerate(bodyP):
        k = np.nonzero(near == i)[0]
        if not len(k):
            continue
        if isinstance(L, Limb):
            t, a, r = L.coords(p[k])
            big_ = L.r[:, 0].max() > .16
            c[k] = grain(c[k], a / 360, t * L.L, 8 if big_ else 4, G1, G3, 1.2, .120)
            if not big_:
                c[k] = lay(c[k], G3, .30 * smoothstep(np.cos(np.radians(a - 20)), .2, 1))
    c = lay(c, G0, edge(.026 - gap, .018) * .75)
    c = lay(c, G0, smoothstep(-p[:, 2], -.16, .0) * .5)
    e = np.linalg.norm((p - HOL) / (.215, .26, .300), axis=1)               # the hollow: warm wood, lit from inside
    c = lay(c, WOOD, edge(1.22 - e, .05) * (p[:, 1] < -.05))
    c = lay(c, CREAM, edge(.05 - np.abs(e - 1.20), .03) * (p[:, 1] < -.12) * .8)
    c = lay(c, '#e08a1e', edge(1.03 - e, .04) * (p[:, 1] < .2)); c = lay(c, '#ffd45e', smoothstep(1.02 - e, 0, .10) * smoothstep(p[:, 1], -.30, -.12) * (p[:, 1] < .2))
    return c


painted(skin, skin_paint)
m.add(skin)


# ================================================================ small things in great number: leaves, petals, moss, scales of bark
class Heap:
    """Many small sheets as one part. bone: a name, or None for the weights of the skin below."""

    def __init__(s, mat='cloth'):
        s.v, s.f, s.c, s.at, s.n, s.mat = [], [], [], [], 0, mat

    def put(s, V_, F_, C_, at=None):
        s.v.append(V_); s.c.append(C_); s.f += [tuple(i + s.n for i in q) for q in F_]; s.n += len(V_)
        s.at.append(np.tile(V_[0] if at is None else at, (len(V_), 1)))

    def done(s, bone=None, body_=None, w=None):
        if not s.n:
            return
        g = Geo(np.vstack(s.v), s.f, np.column_stack([np.vstack(s.c), np.ones(s.n)]), s.mat, 180).surface('smooth')
        if bone:
            return m.add(g, bone)
        g.w = w(np.vstack(s.at)) if w else (body_ or body).weights(np.vstack(s.at))
        m.add(g)


def frame3(d, nr):
    d = unit(d); nr = np.asarray(nr, float); nr = unit(nr - d * (nr @ d))
    return d, nr, np.cross(d, nr)


def flake(o, d, nr, L, W, cols, bend=.25, cup=.25, rows=3, wide=.42, tip=.0, base=.25):
    """A leaf or petal as one creased sheet: rows of three points, coloured from root to tip."""
    d, nr, s = frame3(d, nr)
    t = np.linspace(0, 1, rows + 1)
    w = np.where(t < wide, base + (1 - base) * np.sin(np.pi / 2 * t / wide), np.maximum(np.cos(np.pi / 2 * (t - wide) / (1 - wide)), tip) ** .85) * W / 2
    V_, C_, F_ = [], [], []
    ce, cm = ramp(t, *cols), ramp(np.clip(t * .8 + .22, 0, 1), *cols)
    for i in range(rows + 1):
        c = o + d * (t[i] * L) - nr * (bend * L * t[i] ** 2)
        V_ += [c - s * w[i] + nr * cup * w[i], c, c + s * w[i] + nr * cup * w[i]]; C_ += [ce[i] * .92, cm[i], ce[i] * .92]
    for i in range(rows):
        a = 3 * i
        for j in (0, 1):
            F_.append((a + j, a + j + 1, a + j + 4, a + j + 3))
    return np.array(V_), F_, np.array(C_)


LEAFC = [((0, L1), (.5, '#5dbb42'), (1, '#9add55')), ((0, L1), (.5, '#6cc648'), (1, '#c0ec70')), ((0, L0), (.5, '#3f9f3a'), (1, '#74cc50')), ((0, L1), (.55, L2), (1, L3))]

# ---- moss: thick short fur that lies over shoulders, back, thighs and the oak arm
nrm = skin.normals()
wd_ = smoothstep(nrm[:, 2], .20, .75)
zone = np.zeros(len(skin.v))
sv = skin.v
zone = np.maximum(zone, wd_ * (sv[:, 2] > 2.22) * (np.linalg.norm(sv[:, :2], axis=1) < 1.05))
zone = np.maximum(zone, .8 * (sv[:, 1] > .10) * (sv[:, 2] > 1.95) * smoothstep(sv[:, 2], 1.95, 2.25))
zone = np.maximum(zone, .9 * smoothstep(nrm[:, 2], .10, .6) * (sv[:, 0] < -1.0) * (sv[:, 2] < 1.80) * (sv[:, 2] > 1.05))
zone = np.maximum(zone, .8 * smoothstep(nrm[:, 2], .25, .7) * (np.abs(sv[:, 0]) > .25) * (sv[:, 2] > .55) * (sv[:, 2] < 1.15) * (np.abs(sv[:, 0]) < .85))
pick = np.nonzero(rnd.random(len(sv)) < zone * .50)[0]
hp_, kept = Heap(), []
cell_ = {}
for i in pick[np.argsort(-sv[pick, 2])]:                                    # evenly spread
    key = tuple(np.floor(sv[i] / .068).astype(int))
    if key in cell_:
        continue
    cell_[key] = 1; kept.append(i)
for i in kept:
    n_ = nrm[i]
    dn = V(0, 0, -1) + V(rnd.normal(0, .22), rnd.normal(0, .22), 0) + unit(sv[i] * (1, 1, 0) + 1e-6) * .45
    d = unit(dn - n_ * (dn @ n_) + n_ * .62)
    k = rnd.uniform(.85, 1.25)
    cc = ((0, M0), (.45, M1), (1, M2)) if rnd.random() < .7 else ((0, '#2f6a22'), (.5, '#6aa534'), (1, '#b4d75e'))
    for j in range(2):
        s_ = np.cross(d, n_)
        hp_.put(*flake(sv[i] - n_ * .012 + s_ * (.022 * (j - .5) * 2), unit(d + s_ * (.28 * (j - .5) * 2)), n_, .142 * k, .054, cc, .55, .5, 2, .35, .0, .8), at=sv[i])
hp_.done()
print('claw moss blades', len(kept) * 2)


# ---- bark in layers: long smooth shields that overlap down the strands
def shield(B_, c, n, along, l1, l2, H_, bone=None, cols=(G1, G2, G3), seg=14, off=.004, line=True):
    c, n = V(*c), unit(n)
    e1 = unit(V(*along) - n * (V(*along) @ n)); e2 = np.cross(n, e1)
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    sx = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .9
    sy = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .8 * (1 - .22 * sx)
    rows, Q = [], []
    RH_ = ((.94, -.5), (1, .10), (.95, .60), (.66, .92), (.30, 1.0))
    all_ = B_.cast(np.vstack([c + np.outer(sx * l1 * rr, e1) + np.outer(sy * l2 * rr, e2) for rr, _ in RH_]) + n * .22, -n)[0].reshape(5, seg, 3)
    for (rr, h), b_ in zip(RH_, all_):
        lift = off + .028 * np.clip(sx, 0, 1) ** 2 * (1 if h > 0 else .5)                                      # the lower end stands off
        rows.append(b_ + n * (h * H_ + lift)[:, None]); Q.append(np.column_stack([np.full(seg, rr), sy * rr, sx * rr]))
    far = np.abs((np.vstack(rows) - c) @ n).max()
    if far > .20:                                                            # it would bridge a gap to another limb
        print('claw: a shield left out', c.round(2), round(float(far), 2))
        return
    v = np.vstack(rows + [rows[-1].mean(0)[None] + n * .002])
    k = len(rows)
    g = Geo(v, grid(np.array(rows), True) + [((k - 1) * seg + i, (k - 1) * seg + (i + 1) % seg, k * seg) for i in range(seg)], sharp=180, mat='bone')
    if np.cross(v[g.f[-1][1]] - v[g.f[-1][0]], v[g.f[-1][2]] - v[g.f[-1][0]]) @ n < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.vstack(Q + [[[0, 0, 0]]])

    def paint(p, q):
        r, y, x = q.T
        cc = ramp(x * .5 + .5, (0, cols[0]), (.45, cols[1]), (1, cols[2]))
        cc = lay(cc, cols[0], edge(.13 - np.abs(((y * 1.5 + .06 * np.sin(x * 5)) % 1) - .5), .06) * smoothstep(r, .92, .80) * .60)
        return lay(cc, cols[2], edge(r - .88, .03) * smoothstep(x, -.4, .4))
    painted(g.surface('smooth'), paint, 'bone')
    if bone:
        m.add(g, bone)
    else:
        g.w = B_.weights(g.v)
        m.add(g)


solid = Body(*bodyP)
for i, L in enumerate(STR):
    for j, t in enumerate((.18, .40, .62, .82)):
        c, T = L.pos(np.array([t * L.L]))[0], unit(L._lin(L.d, np.array([t * L.L])))[0]
        n_ = unit((c - V(0, .04, c[2])) * (1, 1.3, 0))
        if np.linalg.norm((c + n_ * .08 - HOL) / (.30, .5, .40)) < 1 or (c[1] < -.1 and abs(c[0]) < .34 and c[2] > 1.62):
            continue                                                         # leave the hollow and the place of the beard free
        r = float(L._lin(L.r, np.array([t * L.L]))[0][0])
        shield(solid, c + n_ * r, n_, -T, .205 + .02 * ((i + j) % 3), .088, .020, cols=('#3c4a20', '#748a3c', '#bccb78') if (i + j) % 3 else ('#4a3f22', '#85733c', '#c9b878'))
for q in (1, -1):
    for t, a in ((.25, -.5), (.42, .75), (.58, -.35), (.74, .55), (.35, 2.2), (.62, 3.0), (.50, -1.7)):
        L = leg if q > 0 else leg.mirrored()
        tt = np.array([t * L.L])
        c, T = L.pos(tt)[0], unit(L._lin(L.d, tt))[0]
        n_ = unit(V(q * math.sin(a), -math.cos(a), 0) - T * (V(q * math.sin(a), -math.cos(a), 0) @ T))
        shield(solid, c + n_ * .22, n_, T, .165, .085, .020)
for t, a in ((.44, 1.9), (.56, .5), (.60, -1.0), (.62, 3.0), (.74, 1.4), (.76, -.2), (.78, -2.0), (.86, .8), (.88, 2.5), (.89, -1.2)):      # the oak: greyer, heavier plates
    tt = np.array([t * oak.L])
    c, T = oak.pos(tt)[0], unit(oak._lin(oak.d, tt))[0]
    dd = V(-math.sin(a), -math.cos(a), 0)
    n_ = unit(dd - T * (dd @ T))
    shield(solid, c + n_ * .26, n_, T, .175, .100, .030, cols=('#3a3d22', '#6d7a3c', '#b8bd72'))

# ================================================================ the face: carved, stern, older than kings
FB = ['head']
fE = lambda c, r, k=.05, **kw: Ell(c, r, k=k, bones=FB, **kw)
fL = lambda p, r, k=.04, **kw: Limb(p, r, k=k, bones=FB, **kw)
sock = [fE((.130, -.800, 2.652), (.088, .105, .046), .030, rot=(0, -14, 14), cut=True)]
face = Body(fE((0, -.46, 2.68), (.265, .275, .300)), fE((0, -.36, 2.55), (.24, .26, .24), .10),
            *two(fL([(.018, -.775, 2.690), (.085, -.800, 2.722), (.185, -.745, 2.778), (.275, -.620, 2.850), (.325, -.470, 2.945)], [.040, .058, .062, .050, .026], .030)),      # brows like two roots, low in the middle
            *two(fL([(.035, -.770, 2.745), (.110, -.745, 2.835), (.170, -.640, 2.935), (.180, -.500, 3.010)], [.026, .040, .038, .022], .026)),
            fL([(0, -.750, 2.800), (0, -.800, 2.690), (0, -.862, 2.575), (0, -.878, 2.500)], [(.030, .030), (.040, .042), (.054, .050), (.062, .046)], .035), *two(fE((.055, -.835, 2.492), (.045, .050, .036), .030)),
            *two(fL([(.070, -.790, 2.572), (.160, -.765, 2.535), (.245, -.655, 2.500), (.300, -.480, 2.500)], [.034, .060, .056, .034], .032)),                                     # cheekbones
            *two(fL([(.255, -.560, 2.480), (.215, -.660, 2.390), (.110, -.740, 2.335)], [.050, .055, .050], .040)), fE((0, -.660, 2.330), (.135, .125, .095), .05),
            fL([(0, -.71, 2.86), (0, -.60, 2.99), (0, -.44, 3.06)], [.030, .038, .024], .026), *two(fL([(.23, -.50, 2.86), (.22, -.36, 3.00), (.14, -.22, 3.06)], [.05, .06, .04], .04)),
            *two(*sock), Ell((0, -.830, 2.395), (.105, .070, .016), k=.018, cut=True))
fg = face.mesh(.0275, relax=20)
cuts = two(*sock)
FP = [q for q in face.p if not q.cut]


def face_paint(p, q):
    D = np.stack([f(p)[0] for f in FP])
    o = np.argsort(D, 0)[:2]
    gap = np.take_along_axis(D, o[1:2], 0)[0] - np.take_along_axis(D, o[:1], 0)[0]
    c = ramp(p[:, 2], (2.25, '#5f7a36'), (2.6, '#869f4e'), (2.95, '#a6b965'))
    for i, L in enumerate(FP):
        k = np.nonzero(o[0] == i)[0]
        if len(k) and isinstance(L, Limb):
            t, a, r = L.coords(p[k])
            c[k] = grain(lay(c[k], '#b9c47a', .45 * smoothstep(np.cos(np.radians(a)), .0, 1)), a / 360, t * L.L, 4, G1, '#d6dc9c', 1.2, .13)
        elif len(k):
            c[k] = grain(c[k], np.arctan2(p[k, 0], -(p[k, 1] + .4)) / (2 * np.pi), p[k, 2], 20, G1, G3, .4, .13, .10)
    c = lay(c, G0, edge(.016 - gap, .014) * .75)
    d = np.min([f(p)[0] for f in cuts], 0)
    c = lay(c, '#0f2413', edge(.012 - d, .008))
    c = lay(c, '#5fd044', edge(.005 - d, .004) * smoothstep(-p[:, 1], .735, .70) * .7)
    return lay(c, '#0f2413', edge(1 - np.linalg.norm((p - (0, -.83, 2.395)) / (.112, .10, .022), axis=1), .10))


m.add(painted(fg, face_paint))
for q in (1, -1):                                                           # green light in the eyes
    c = V(q * .130, -.742, 2.655)
    n_ = unit(V(q * .30, -1, .02))
    for k, cc, l, mt in ((1.0, '#2f9e2f', 0, 'glow:#4fd63a'), (.74, '#9dff62', .012, 'glow:#8dff5a'), (.34, '#f4ffd8', .022, 'glow:#e9ffc0')):
        g = ball((.066 * k, .030 * k, .012), 18, 7)
        g.v[:, 1] += -.22 * q * 0 + .30 * np.abs(g.v[:, 0]) * 0
        g.rot(0, 0, 14 * q)
        m.add(g.aim(c + n_ * l, n_, (0, 0, 1)).paint(cc).use(mt), 'eye.L' if q > 0 else 'eye.R')

# ---- the heart in the hollow
hb = Body(Ell((.034, -.262, 1.790), (.082, .068, .100), rot=(0, 16, 0), k=.05, bones=['spine']), Ell((-.046, -.262, 1.768), (.076, .064, .088), rot=(0, -22, 0), k=.05, bones=['spine']), Limb([(0, -.262, 1.76), (-.010, -.268, 1.675), (.016, -.275, 1.585)], [(.098, .066), (.066, .050), (.015, .015)], k=.04, bones=['spine'], up=(0, -1, 0)))
m.bone('heart', (0, -.265, 1.735), (0, -.265, 1.835), 'spine')
hg = hb.mesh(.0250, relax=14)
hg.w = None
for P in ([(-.020, -.262, 1.905), (-.012, -.336, 1.850), (.004, -.342, 1.770), (-.018, -.334, 1.690), (.006, -.298, 1.610)], [(.105, -.270, 1.860), (.070, -.326, 1.810), (.018, -.340, 1.745)], [(-.112, -.268, 1.800), (-.076, -.322, 1.770), (-.016, -.336, 1.705)]):
    g = tube(P, [.010, .0125, .0115, .010, .005][:len(P)] if len(P) == 5 else [.009, .0115, .007], 7, 4, sharp=180)
    m.add(g.paint('#7a4a1a').use('bone').surface('smooth'), 'heart')
hg.grad('#ff9d1e', '#ffe98a', 'z')
m.add(hg.use('glow:#ffc83a'), 'heart')
for q in (1, -1):                                                           # roots that hold it, and frame the hollow
    for P, r in (([(q * .05, -.33, 2.07), (q * .195, -.41, 1.94), (q * .245, -.41, 1.74), (q * .185, -.37, 1.50), (q * .04, -.33, 1.39)], .036), ([(q * .12, -.36, 1.455), (q * .20, -.43, 1.60), (q * .275, -.43, 1.78), (q * .255, -.40, 1.95), (q * .30, -.36, 2.06)], .022)):
        g = tube(P, [r * .7, r, r * 1.05, r, r * .6][:len(P)] if len(P) == 5 else [r * .7, r, r, r * .7], 9, 5, sharp=180)
        g.grad(G1, '#a9cf6a', (0, -1, .3))
        g.w = body.weights(g.v)
        m.add(g.use('bone').surface('smooth'))

# ================================================================ the vine arm (his left): five vines woven round each other
arm = Limb([(.86, .0, 2.32), (1.06, .07, 2.02), (1.20, .10, 1.72), (1.245, -.04, 1.42), (1.25, -.20, 1.14)], [.120, .095, .092, .098, .075], bones=['arm1.L', 'arm2.L', 'hand.L'], up=(0, -1, .1), soft=.6)
VB = Body(arm)


def vine(P, r, cols, W=None, sides=9, res=3):
    g = tube(P, r, sides, res, sharp=180)
    L_ = g.p0[:, 2] / g.p0[:, 2].max()
    a = np.arctan2(g.p0[:, 1], g.p0[:, 0])
    g.col[:, :3] = ramp(np.clip(.55 + .45 * np.cos(a + L_ * 6), 0, 1), (0, cols[0]), (.6, cols[1]), (1, cols[2]))
    g.w = W(g.v) if W else VB.weights(g.v)
    return g.use('bone').surface('smooth')


HL = V(1.25, -.24, 1.02)
for i in range(5):
    n = 17
    t = np.linspace(-.02, 1.0, n)
    a = 2 * np.pi * (i / 5 + 1.15 * t * (1 if i % 2 else 1))
    c, T = arm.pos(np.clip(t, 0, 1) * arm.L), unit(arm._lin(arm.d, np.clip(t, 0, 1) * arm.L))
    U_ = unit(arm.up - T * (T @ arm.up)[:, None]); S_ = np.cross(T, U_)
    R_ = np.interp(t, [0, .25, .5, .75, 1], [.125, .098, .100, .112, .070]) * (1 + .16 * np.sin(2 * np.pi * 2.5 * t + i * 2.4))
    P = c + U_ * (np.cos(a) * R_)[:, None] + S_ * (np.sin(a) * R_)[:, None]
    m.add(vine(P, np.interp(t, [0, .3, .7, 1], [.076, .060, .066, .046]), [(G1, '#4f9a3c', '#a5d566'), ('#1c4d28', '#3a8538', '#7cc053'), ('#4a5a24', '#7f9a3c', '#c3cf74')][i % 3], None, 10, 2))
m.add(ball((.105, .100, .110), 16, 10).move(*(HL + V(0, 0, .02))).grad(G1, '#5c9d40', 'z').use('bone').surface('smooth'), 'hand.L')
HV = []
for i, (x, y, sp) in enumerate(((.085, -.045, .10), (.045, -.100, .03), (-.030, -.105, -.03), (-.090, -.055, -.10), (-.05, .085, -.06))):       # fingers of vine, long and slender
    o = HL + V(x, y, -.01)
    L_ = .30 if i < 4 else .22
    P = [HL + V(x * .5, y * .5, .07), o, o + V(sp * .5, -.045, -.13), o + V(sp * .7, -.035, -.13 - L_ * .45), o + V(sp * .5, .045, -.13 - L_ * .80), o + V(sp * .2, .105, -.13 - L_ * .82)]
    b1 = m.bone(f'vf{i}a', tuple(P[1]), tuple(P[3]), 'hand.L'); b2 = m.bone(f'vf{i}b', tuple(P[3]), tuple(P[5]), b1)
    f_ = Limb(P, [.05] * 6, bones=['hand.L', b1, b2])
    HV.append((b1, b2))
    m.add(vine(P, [.040, .046, .038, .032, .022, .008], [(G1, '#4f9a3c', '#a5d566'), ('#1c4d28', '#3a8538', '#7cc053')][i % 2], Body(f_).weights, 9, 4))

# ================================================================ the beard: wisteria that falls to both sides of the heart
bd = Heap()
BEARD = []
strands = []
for q in (1, -1):
    for i, (x, y, z, L_, out, ch) in enumerate(((.030, -.780, 2.300, .20, .03, 0), (.080, -.785, 2.310, .27, .08, 0), (.128, -.765, 2.330, .56, .22, 1), (.170, -.725, 2.360, .80, .24, 1), (.208, -.675, 2.395, .96, .23, 1), (.242, -.615, 2.430, .88, .21, 1),
                                                (.268, -.545, 2.480, .68, .18, 1), (.055, -.735, 2.270, .20, .05, 0), (.190, -.640, 2.330, .78, .17, 1))):
        strands.append((q, i, x, y, z, L_, out, ch))
for q in (1, -1):
    for ch, top_ in ((0, (.07, -.76, 2.31)), (1, (.20, -.67, 2.38))):
        L_ = .26 if ch == 0 else .92
        BEARD.append(m.chain(f'beard{"L" if q > 0 else "R"}{ch}', [V(*top_) * (q, 1, 1) + V(q * (.21 if ch else .05) * k, .02 * k, -L_ * k) for k in (0, .34, .68, 1.0)], 'head'))


def beard_w(q, ch, k):
    C = BEARD[(0 if q > 0 else 2) + ch]
    a0, a1, a2 = smoothstep(k, .02, .22), smoothstep(k, .28, .46), smoothstep(k, .60, .78)
    return ['head', *C], np.stack([1 - a0, a0 * (1 - a1), a1 * (1 - a2), a1 * a2], 1)


for q, i, x, y, z, L_, out, ch in strands:
    H_ = Heap()
    o = V(q * x, y, z)
    n = 9
    t = np.linspace(0, 1, n)
    P = o + np.stack([q * out * t ** .8 + .014 * np.sin(t * 7 + i * 2.1), -.030 * np.sin(np.pi * t) + .03 * t, -L_ * t], 1)
    r = .036 * (.55 + .75 * np.sin(np.pi * np.clip(t * .72 + .12, 0, 1))) * np.where(t > .95, .35, 1)
    g = tube(P, r * .80, 7, 2, sharp=180)
    tz = np.clip((z - g.v[:, 2]) / L_, 0, 1)
    g.col[:, :3] = ramp(tz, (0, '#4a7a35'), (.10, W0), (.7, W1), (1, W2))
    nm_, w_ = beard_w(q, ch, tz)
    g.w = ('fixed', nm_, w_)
    m.add(g.use('cloth').surface('smooth'))
    nw = int(round(L_ / .068))
    ks = []
    for j in range(nw):                                                      # florets in whorls, each a small cupped petal pair
        k = (j + .6) / nw
        c = np.array([np.interp(k, t, P[:, d]) for d in range(3)])
        rr = float(np.interp(k, t, r))
        for e in range(5):
            a = 2 * np.pi * (e / 5 + .1 * j * (1 if j % 2 else 1.6)) + i
            d = V(math.cos(a), math.sin(a), 0)
            if d[1] > .35:
                continue
            cc = ramp(np.array([0, .5, 1.]), (0, W0), (.5, W1), (1, W2))
            f0 = np.clip(k * .55, 0, 1)
            col = ((0, tuple(mix(W0, W1, f0))), (.5, tuple(mix(W1, W2, f0 * .8))), (1, tuple(mix(W2, '#ffffff', f0 * .5))))
            H_.put(*flake(c + d * rr * .55, unit(d * .85 + V(0, 0, -.62)), unit(d * .5 + V(0, 0, .8)), .060 * (1.12 - .55 * k), .050 * (1.12 - .5 * k), col, .35, -.45, 2, .55, .45, .5)); ks.append(np.full(9, k))
    g = Geo(np.vstack(H_.v), H_.f, np.column_stack([np.vstack(H_.c), np.ones(H_.n)]), 'cloth', 180).surface('smooth')
    nm_, w_ = beard_w(q, ch, np.concatenate(ks))
    g.w = ('fixed', nm_, w_)
    m.add(g)
for q in (1, -1):                                                           # a moustache of two roots that turn up at the ends, with a few leaves
    P = [(q * .012, -.905, 2.468), (q * .085, -.905, 2.440), (q * .175, -.850, 2.375), (q * .250, -.765, 2.260), (q * .305, -.705, 2.110), (q * .365, -.690, 1.990)]
    m.add(vine(P, [.030, .048, .046, .038, .026, .008], ('#4a4a22', '#94a050', '#dcdfa0'), lambda v: ('fixed', ['head'], np.ones((len(v), 1))), 9, 4))

# ================================================================ the crown
BR = []                                                                     # (bone, path, root radius)
for q, h in ((1, 'crownL'), (-1, 'crownR')):
    j = .03 * (q < 0)
    BR += [(h, [(q * .11, -.42, 2.86), (q * .27, -.42, 3.10), (q * .55, -.40, 3.28 + j), (q * .86, -.44, 3.52 + j), (q * 1.05, -.50, 3.80)], .085),
           (h, [(q * .06, -.40, 2.92), (q * .13, -.33, 3.24), (q * .29, -.30, 3.55), (q * .34, -.36, 3.92 + j)], .075)]
    b = 'backL' if q > 0 else 'backR'
    BR += [(b, [(q * .34, .20, 2.48), (q * .60, .38, 2.80), (q * .98, .46, 3.04), (q * 1.34, .40, 3.26)], .100), (b, [(q * .20, .26, 2.52), (q * .36, .50, 2.96), (q * .62, .66, 3.36), (q * .78, .70, 3.68)], .090)]
BR.append(('backM', [(0, .28, 2.52), (-.04, .50, 2.98), (.03, .62, 3.42), (0, .60, 3.88)], .095))
LV = {b: Heap() for b in ('crownL', 'crownR', 'backL', 'backR', 'backM')}
FLW = {b: Heap() for b in LV}
TIPS = []
nleaf = 0


def blossom(H_, c, n, R):
    d0, nr, s = frame3(np.cross(n, V(.3, .2, 1)), n)
    a0 = rnd.uniform(0, 1)
    for j in range(5):
        a = 2 * np.pi * (j / 5 + a0)
        d = d0 * math.cos(a) + s * math.sin(a)
        H_.put(*flake(c, unit(d + nr * .35), nr, R, R * .95, ((0, PINK2), (.45, PINK), (1, '#fff6fa')), .30, .25, 2, .62, .55, .35))
    for j in range(3):
        a = 2 * np.pi * j / 3
        H_.put(*flake(c + nr * .004, unit(nr + (d0 * math.cos(a) + s * math.sin(a)) * .5), d0, R * .34, R * .16, ((0, '#f2b02e'), (.5, GOLD), (1, '#fff0a8')), 0, 0, 2, .7, .6, .5))


def cluster(b, c, dr, R, n):
    """Leaves on a round cloud about c, all looking out and up."""
    global nleaf
    for _ in range(n):
        z = rnd.uniform(-.45, 1); a = rnd.uniform(0, 2 * np.pi); k = math.sqrt(1 - z * z)
        o = V(k * math.cos(a), k * math.sin(a), z)
        p = c + o * R * (1, 1, .72) * rnd.uniform(.55, 1.0)
        nr = unit(o + V(0, 0, .75))
        d = unit(np.cross(nr, V(rnd.normal(), rnd.normal(), rnd.normal())) + o * .55 - V(0, 0, .25))
        LV[b].put(*flake(p, d, nr, rnd.uniform(.135, .195), rnd.uniform(.074, .098), LEAFC[rnd.integers(4)], .28, .28, 2, .45, 0, .22))
        nleaf += 1


for b, P, r in BR:
    pp = spline(np.array(P, float), 6)
    n = len(pp)
    tt = np.linspace(0, 1, n)
    g = tube(P, [r * k for k in np.interp(np.linspace(0, 1, len(P)), [0, .3, .7, 1], [1.25, .80, .48, .20])], 9, 4, sharp=180)
    g.p0 = np.column_stack([np.cos(np.arctan2(g.p0[:, 1], g.p0[:, 0])), np.sin(np.arctan2(g.p0[:, 1], g.p0[:, 0])), g.p0[:, 2]])
    m.add(painted(g.surface('smooth'), lambda p, q: grain(ramp(p[:, 2], (2.5, G2), (3.2, '#7a9a46'), (4.0, '#a9bf66')), np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi), q[:, 2], 3, G1, '#cfe08c', 1.6, .14), 'bone'), b)
    cluster(b, pp[-1] + V(0, 0, .02), None, .23, 24)
    TIPS.append((b, pp[-1]))
    for i, k in enumerate((.42, .58, .74, .88)):
        o = pp[int(k * (n - 1))]
        T = unit(pp[min(int(k * (n - 1)) + 1, n - 1)] - pp[int(k * (n - 1)) - 1])
        s = unit(np.cross(T, V(0, 0, 1)) + 1e-6) * (1 if i % 2 else -1)
        d = unit(T * .55 + s * .85 + V(0, 0, rnd.uniform(.05, .45)))
        L_ = rnd.uniform(.26, .38) * (1.1 - .25 * k)
        e = o + d * L_ + V(0, 0, .05)
        g = tube([o, o + d * L_ * .5 - V(0, 0, .01), e], [r * .42 * (1.2 - .5 * k), r * .28, .010], 7, 3, sharp=180)
        m.add(g.grad('#6f8f42', '#b3c96e', 'z').use('bone').surface('smooth'), b)
        cluster(b, e, None, .19, 16)
        TIPS.append((b, e))
        if i % 2 == 0 or rnd.random() < .5:
            u = unit(e - o + V(0, 0, .5) + unit(e * (1, 1, 0)) * .6)
            blossom(FLW[b], e + u * .15, u, .078)
for b in LV:
    LV[b].done(b); FLW[b].done(b)
print('claw leaves', nleaf)

# ---- what hangs in it: racemes of blossom, lanterns; what sits in it: birds
HANG = []


def hanger(b, o, L_, name):
    n_ = m.bone(name, tuple(o), tuple(V(*o) - V(0, 0, L_)), b)
    HANG.append(n_)
    return n_


low = sorted(TIPS, key=lambda q: q[1][2])
usedt = []
for b, e in sorted(TIPS, key=lambda q: -abs(q[1][0]) + .3 * q[1][2]):
    if all(np.linalg.norm(e - u) > .42 for u in usedt) and len(usedt) < 11:
        usedt.append(e)
        k = len(usedt) - 1
        o = e - V(0, 0, .04)
        L_ = (.42, .34, .50, .38, .30, .46, .36, .40, .32, .44, .36)[k]
        nb_ = hanger(b, o, L_, f'hang{k}')
        H_ = Heap()
        g = tube([o + V(0, 0, .04), o - V(0, 0, L_ * .5), o - V(0, 0, L_)], [.008, .007, .003], 5, 2, sharp=180)
        m.add(g.paint('#6d9a3e').use('bone').surface('smooth'), nb_)
        nw = int(L_ / .048)
        for j in range(nw):
            z = -L_ * (j + .8) / nw; kk = j / nw
            for q in range(4):
                a = 2 * np.pi * (q / 4 + .13 * j)
                d = V(math.cos(a), math.sin(a), 0)
                H_.put(*flake(o + V(0, 0, z) + d * .010, unit(d + V(0, 0, -.45)), unit(d * .4 + V(0, 0, 1)), .058 * (1.1 - .6 * kk), .046 * (1.1 - .55 * kk), ((0, '#e0458f'), (.4, '#ff8fc2'), (1, '#ffe0ee')) if k % 3 else ((0, '#8a4fe0'), (.4, '#bd95ff'), (1, '#f0e4ff')), .35, -.4, 2, .55, .5, .5))
        H_.done(nb_)


def lantern(name, b, o, L_, s=1.0):
    o = V(*o)
    n_ = hanger(b, o, L_ + .2, name)
    c = o - V(0, 0, L_ + .075 * s)
    m.add(tube([o + V(0, 0, .02), o - V(0, 0, L_)], .006, 6, 1, sharp=180).paint(WOOD).use('skin').surface('smooth'), n_)
    g = lathe([(.020, .070), (.052, .052), (.066, .010), (.060, -.036), (.036, -.066), (.012, -.072)], 18, 2, 180).scale(s).move(*c)
    m.add(g.grad('#ff9f1e', '#fff0a0', 'z').use('glow:#ffc83a'), n_)
    for z, r in ((.070, .030), (-.068, .024)):
        m.add(lathe([(0, .020), (r * .5, .018), (r * 1.15, .004), (r * 1.05, -.012), (0, -.014)], 14, 1, 180).scale(s).move(*(c + V(0, 0, z * s))).paint(GOLD).use('metal').surface('smooth'), n_)
    for j in range(5):                                                      # ribs of bent twig
        a = 2 * np.pi * j / 5
        P = [c + V(math.cos(a) * r, math.sin(a) * r, z) * (1, 1, 1) for r, z in ((.022 * s, .068 * s), (.058 * s, .050 * s), (.071 * s, .008 * s), (.064 * s, -.038 * s), (.022 * s, -.068 * s))]
        m.add(tube(P, .0052 * s, 5, 2, sharp=180).paint(WOOD).use('bone').surface('smooth'), n_)


lantern('lampA', 'crownL', (.70, -.43, 3.34), .20, 1.25); lantern('lampB', 'crownR', (-.78, -.44, 3.42), .30, 1.25)
lantern('lampC', 'backL', (1.12, .42, 3.08), .24, 1.1); lantern('lampD', 'backR', (-1.05, .44, 3.04), .20, 1.1); lantern('lampE', 'backM', (.02, .62, 3.35), .22, 1.0)


def bird(name, b, at, yaw, s=1.0, cols=('#1d8fa8', '#8fe3ea', '#f08a3a')):
    """A small bird on a twig: kingfisher colours."""
    at = V(*at)
    n_ = m.bone(name, tuple(at), tuple(at + V(0, 0, .1)), b)
    R = lambda g: g.scale(s).rot(0, 0, yaw).move(*at)
    g = ball((.036, .056, .040), 16, 10).rot(-24, 0, 0).move(0, 0, .045)
    m.add(R(g.grad(cols[2], cols[0], 'z', .02, .065)).use('bone').surface('smooth'), n_)
    g = ball((.028, .030, .027), 14, 9).move(0, -.042, .092)
    m.add(R(g.grad('#fff4dc', cols[0], 'z', .078, .098)).use('bone').surface('smooth'), n_)
    m.add(R(tube([(0, -.064, .092), (0, -.086, .090), (0, -.108, .086)], [.010, .007, .002], 7, 2, sharp=180).paint('#3a2a1c')).use('bone').surface('smooth'), n_)
    for q in (1, -1):
        m.add(R(ball((.0055, .0055, .0055), 8, 5).move(q * .024, -.052, .098).paint('#120c0a')).use('gem').surface('smooth'), n_)
        w = petal_(V(q * .030, -.015, .062), V(q * .10, 1, -.30), V(q, .1, .35), .092, .046, ((0, cols[0]), (.6, '#2fb4c6'), (1, '#0f5a74')))
        m.add(R(w).use('bone').surface('smooth'), n_)
    m.add(R(petal_(V(0, .035, .038), V(0, 1, -.45), V(0, .3, 1), .095, .034, ((0, cols[0]), (1, '#0f5a74')))).use('bone').surface('smooth'), n_)


def petal_(o, d, nr, L_, W_, cols):
    """A closed thin petal."""
    d, nr, s = frame3(d, nr)
    t = np.linspace(0, 1, 6)
    w = W_ / 2 * np.sin(np.pi * np.clip(.18 + .80 * t, 0, 1)) ** .7
    a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    rows = [o + d * L_ * k + np.outer(np.cos(a) * w[i], s) + np.outer(np.sin(a) * .008, nr) for i, k in enumerate(t)]
    g = _kit_stitch(rows)
    g.col[:, :3] = ramp(np.concatenate([np.repeat(t, 8), [0, 1]]), *cols)
    return g


bird('birdA', 'crownL', (.36, -.41, 3.235), 30, 1.35); bird('birdB', 'crownR', (-.30, -.305, 3.60), -35, 1.25, ('#b8402e', '#f0a090', '#f3d9a0')); bird('birdC', 'backR', (-1.17, .43, 3.185), -60, 1.3)

# ---- leaves and tendrils on arm, hips and knees
gl = Heap()
for L, ts, B_ in ((arm, np.linspace(.10, .92, 15), VB),):
    for i, t in enumerate(ts):
        c, T = L.pos(np.array([t * L.L]))[0], unit(L._lin(L.d, np.array([t * L.L])))[0]
        a = i * 2.4
        d = unit(np.cross(T, V(math.cos(a), math.sin(a), .2)))
        gl.put(*flake(c + d * .125, unit(d + T * .8), d, .19, .095, LEAFC[i % 4], .35, .25, 3, .4, 0, .15), at=c)
gl.done(None, VB)
gl = Heap()
for q in (1, -1):                                                           # a skirt of great leaves round the hips
    pass
for ring_, (z, n, L_, W_, h) in enumerate(((1.20, 15, .44, .185, .06), (1.30, 13, .36, .165, .09))):
    for i in range(n):
        a = 2 * np.pi * (i + .5 * ring_) / n
        o = on_core(z, a, h)
        d = unit(V(math.sin(a), -math.cos(a), 0) * .42 + V(0, 0, -1))
        nr = V(math.sin(a), -math.cos(a), .4)
        g = petal_(o, d, nr, L_ * rnd.uniform(.92, 1.08), W_, ((0, L0), (.5, L1), (1, L2)) if (i + ring_) % 2 else ((0, '#2b6b22'), (.5, '#5fae3a'), (1, '#b7de62')))
        g.v += np.outer(-.10 * ((g.v - o) @ d / L_) ** 2 * 0, nr)
        u = np.abs((g.v - o) @ np.cross(unit(d), unit(nr))) / (W_ / 2)
        g.tint('#d9ef94', smoothstep(u, .16, .06) * .75)
        g.w = ('fixed', ['hips', 'leg1.L', 'leg1.R'], (lambda f, s_: np.column_stack([1 - f, f * (s_ > 0), f * (s_ <= 0)]))(smoothstep((o[2] - g.v[:, 2]) / L_, .15, 1) * .62 * smoothstep(np.abs(np.full(len(g.v), o[0])), .05, .22), np.full(len(g.v), o[0])))
        m.add(g.use('bone').surface('smooth'))
g = tube([on_core(1.335, a, .075) + V(0, 0, .02 * math.sin(3 * a)) for a in np.linspace(0, 2 * np.pi, 19)], .032, 9, 3, cap='none', sharp=180)      # a rope of vine for a belt
g.grad('#4a5a24', '#c9d27c', 'z'); g.w = body.weights(g.v)
m.add(g.use('bone').surface('smooth'))
fl = Heap()
for a in (-.42, .0, .42):
    blossom(fl, on_core(1.335, a, .115), unit(V(math.sin(a), -math.cos(a), .15)), .095 if a else .12)
fl.done()

# ================================================================ motion
LEGS = [('footL', ('leg1.L', 'leg2.L', 'foot.L')), ('footR', ('leg1.R', 'leg2.R', 'foot.R')), ('handL', ('arm1.L', 'arm2.L', 'hand.L')), ('handR', ('arm1.R', 'arm2.R', 'hand.R'))]

# ================================================================ the roots he calls: one set of eight, that stands anywhere he wants it
GLOW, WHITE_, LEAFG, DUST = '#ffc83a', '#fffbe6', '#7be04a', '#b99a62'
ROOT = lambda n, h, par='root': m.bone(n, tuple(h), tuple(V(*h) + V(0, 0, .1)), par)
NRT, RH = 8, 2.5
RP = np.array([(-.10, 0, -.25), (.0, 0, .12), (.05, .03, .55), (.0, -.03, 1.05), (-.04, .02, 1.55), (.0, 0, 2.05), (.07, 0, 2.5)])
for i in range(NRT):
    a_ = ROOT(f'fx_root{i}a', (0, 0, 0)); b_ = m.bone(f'fx_root{i}b', (0, 0, .85), (0, 0, 1.6), a_); c_ = m.bone(f'fx_root{i}c', (0, 0, 1.65), (0, 0, 2.5), b_)
    flip = 1 if i % 2 else -1
    P = RP * (1, flip, 1)
    wz = lambda v, C=(a_, b_, c_): ('fixed', list(C), (lambda z: np.stack([1 - smoothstep(z, .62, 1.08), smoothstep(z, .62, 1.08) * (1 - smoothstep(z, 1.42, 1.88)), smoothstep(z, 1.42, 1.88)], 1))(v[:, 2]))
    m.add(vine(P, [.170, .165, .140, .120, .098, .066, .014], (G1, '#7d9a44', '#c2d17c') if i % 2 else ('#4a3f22', '#8a7a42', '#cfc088'), wz, 10, 3))
    t = np.linspace(0, 1, 13)
    pp = np.array([[np.interp(k, np.linspace(0, 1, 7), P[:, d]) for d in range(3)] for k in t])
    rr = np.interp(t, np.linspace(0, 1, 7), [.170, .165, .140, .120, .098, .066, .014])
    an = 2 * np.pi * 1.9 * t * flip + i
    m.add(vine(pp + np.stack([np.cos(an), np.sin(an), 0 * an], 1) * (rr * .95)[:, None], np.interp(t, [0, .1, .8, 1], [.02, .052, .034, .008]), ('#2f7a30', '#59a942', '#a9e067'), wz, 6, 1))
    H_ = Heap()
    for j in range(9):
        k = .14 + .092 * j
        c = np.array([np.interp(k, t, pp[:, d]) for d in range(3)]); a = 2.4 * j + i
        d = V(math.cos(a), math.sin(a), .55)
        H_.put(*flake(c + unit(d * (1, 1, 0)) * float(np.interp(k, t, rr)) * .9, d, V(-math.cos(a) * .5, -math.sin(a) * .5, 1), .30 * (1.15 - .4 * k), .145 * (1.15 - .4 * k), LEAFC[(i + j) % 4], .45, .22, 3, .42, 0, .15), at=c)
    H_.done(None, None, wz)
FXN = [*(f'fx_seam{i}' for i in range(5)), 'fx_star', 'fx_wave1', 'fx_wave2', 'fx_wave3', 'fx_bloomA', 'fx_bloomB', 'fx_core', 'fx_rays', *(f'fx_fly{i}' for i in range(4)), 'fx_slam', 'fx_guard1', 'fx_guard2', 'fx_shieldA', 'fx_shieldB', 'fx_block', 'fx_blockring', 'fx_pulse0', 'fx_pulse1']
for n_ in FXN:
    ROOT(n_, (0, 0, .05))
base = {'hips': dict(loc=(0, 0, -.05), rot=(4, 0, -3)), 'spine': (3, 0, -2), 'chest': (3, 0, -2), 'neck': (-4, 0, 3), 'head': (-4, 0, 3),
        'footL': dict(loc=(.04, -.12, 0), rot=(0, 0, 10)), 'footR': dict(loc=(-.04, .12, 0), rot=(0, 0, -14)),
        'handL': dict(loc=(.10, -.34, .42), rot=(-72, 0, 14)), 'handR': dict(loc=(-.10, -.18, .08), rot=(-22, 0, -8))}
CHAINS = [(C, 5.0, 3.4, .30) for C in BEARD] + [([h], 3.6, 3.6, .5) for h in HANG]


class Twice(Motion):
    """Remembers the last version of every clip. again() bakes them once more when all effects have found their resting place."""
    calls = {}

    def clip(s, name, *a, **k):
        s.calls[name] = (a, k)
        return super().clip(name, *a, **k)

    def again(s):
        for n, (a, k) in list(s.calls.items()):
            super().clip(n, *a, **k)


mo = Twice(m, base, legs=LEGS, chains=CHAINS)
P0_ = V(0, 0, .05)


class Keys(dict):
    def at(s, f, **k):
        for n, x in k.items():
            s.setdefault(f, {})[n.replace('__', '.')] = x

    def body(s, f, x=0, y=0, z=0, pitch=0, roll=0, yaw=0, spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0)):
        s.at(f, hips=dict(loc=(x, y, z), rot=(pitch, roll, yaw)), spine=spine, chest=chest, neck=neck, head=head)

    def hand(s, f, q, pos, rot):
        """The wrist of hand q at a true place, with a true rotation."""
        b = base['hand' + q]; E = m.bones['hand.' + q][0]
        s.at(f, **{'hand' + q: dict(loc=tuple(V(*pos) - E - V(*b['loc'])), rot=tuple(V(*rot) - V(*b['rot'])))})

    def rest(s, f):
        s.at(f, handL=(0, 0, 0), handR=(0, 0, 0)); s.at(f, handL=dict(loc=(0, 0, 0), rot=(0, 0, 0)), handR=dict(loc=(0, 0, 0), rot=(0, 0, 0)))

    def foot(s, f, q, x=0, y=0, z=0, pitch=0, yaw=0):
        s.at(f, **{'foot' + q: dict(loc=(x, y, z), rot=(pitch, 0, yaw))})

    def fingers(s, f, a, b=None):
        """Bend the vine fingers: a at the root, b in the middle (positive closes)."""
        for i, (u, v) in enumerate(HV):
            k = 1 if i < 4 else -1
            s.at(f, **{u: (a * k, 0, 0), v: ((a if b is None else b) * k, 0, 0)})

    def crown(s, f, open_, back=None, size=1.0):
        """Spread (positive) or fold (negative) the branches."""
        b = open_ if back is None else back
        s.at(f, crownL=dict(rot=(0, open_, 0), scale=size), crownR=dict(rot=(0, -open_, 0), scale=size), backL=dict(rot=(-b * .6, b * .8, 0), scale=size), backR=dict(rot=(-b * .6, -b * .8, 0), scale=size), backM=dict(rot=(-b, 0, 0), scale=size))

    def eyes(s, f, k):
        s.at(f, eye__L=dict(scale=k), eye__R=dict(scale=k))


BIRDS = ('birdA', 'birdB', 'birdC')
at_ = lambda W, b, p: W[b][0] @ ((np.asarray(p) - m.bones[b][0]) * W[b][2]) + W[b][1]

# ================================================================ idle: the wind goes through him; the heart beats
IL = 96


def idle(f):
    w = 2 * math.pi * f / IL
    beat = lambda x: math.exp(-(((f - x) % IL - 0) / 4) ** 2) if (f - x) % IL < 40 else 0
    o = {'hips': dict(loc=(.012 * math.sin(w), 0, .014 * math.sin(2 * w))), 'spine': (.8 * math.sin(2 * w - .4), 0, 1.2 * math.sin(w)), 'chest': (1.3 * math.sin(2 * w - .7), 0, 1.4 * math.sin(w - .2)), 'neck': (-.8 * math.sin(2 * w - .9), 0, 1.6 * math.sin(w - .4)),
         'head': (-1.0 * math.sin(2 * w - 1.2), 1.2 * math.sin(w - .6), 3.0 * math.sin(w - .5)), 'handL': dict(loc=(.02 * math.sin(w), 0, .030 * math.sin(2 * w - .8)), rot=(3 * math.sin(2 * w - 1), 0, 0)), 'handR': dict(loc=(0, 0, .018 * math.sin(2 * w - .9)), rot=(1.5 * math.sin(2 * w - 1.1), 0, 0)),
         'heart': dict(scale=1 + .13 * (beat(8) + .6 * beat(16) + beat(56) + .6 * beat(64)))}
    for i, (b, k) in enumerate((('crownL', 1), ('crownR', -1), ('backL', 1), ('backR', -1), ('backM', 0))):
        o[b] = (1.1 * math.sin(2 * w - .9 * i), 1.5 * math.sin(w - .5 * i), .8 * math.sin(2 * w + i))
    for i, (u, v) in enumerate(HV):
        o[u] = (4 * math.sin(2 * w - .6 * i), 0, 0); o[v] = (6 * math.sin(2 * w - .6 * i - .7), 0, 0)
    for i, b in enumerate(BIRDS):                                            # the birds look about, in quick small turns
        t = pchip(np.array([0, 18, 21, 40, 43, 70, 73, 96.]), np.array([0, 0, 38, 38, -26, -26, 0, 0.]) * (1 if i % 2 else -1), np.array(float((f + 17 * i) % IL)))
        o[b] = (0, 0, float(t))
    return o


K = Keys()
for f, a in ((38, 1), (41, .1), (43, .1), (46, 1), (84, 1), (87, .1), (89, .1), (92, 1)):
    K.setdefault(f, {}).update({'eye.L': dict(scale=a), 'eye.R': dict(scale=a)})
mo.clip('idle', IL, {}, live=idle, loop=True)
IDLE = mo.clip('idle', IL, {}, live=idle, loop=True)

# ================================================================ attack: the oak arm goes into the ground; roots come up round the rival, close, and bloom
K = Keys()
L, SLAM, HITF, BLO = 88, 23, 44, 47
TG = V(0, -6.2, 0)
K.body(6, 0, .04, -.10, 4, 0, 8, (3, 0, 4), (2, 0, 6), (0, 0, -6), (2, 0, -8))
K.hand(6, 'R', (-1.30, .10, 1.30), (-10, 0, -10))
K.body(15, 0, .12, .06, -9, 3, -8, (-7, 0, -6), (-9, 4, -10), (4, 0, 8), (4, 0, 12)); K.body(18, 0, .13, .065, -10, 3, -9, (-7, 0, -6), (-10, 4, -11), (4, 0, 8), (4, 0, 12))
K.hand(15, 'R', (-1.10, -.42, 3.25), (-165, 0, -6)); K.hand(18, 'R', (-1.08, -.36, 3.30), (-172, 0, -6)); K.hand(21, 'R', (-.92, -1.20, 2.10), (-95, 0, 4))
K.hand(15, 'L', (1.34, -.72, 1.86), (-86, 0, 10)); K.hand(18, 'L', (1.36, -.70, 1.90), (-88, 0, 10))
K.body(SLAM, 0, -.22, -.30, 21, 0, 12, (13, 0, 6), (13, 0, 8), (-10, 0, -8), (-16, 0, -10)); K.body(SLAM + 4, 0, -.22, -.33, 22, 0, 12, (13, 0, 6), (14, 0, 8), (-12, 0, -8), (-18, 0, -10)); K.body(HITF, 0, -.20, -.30, 20, 0, 9, (12, 0, 5), (12, 0, 6), (-13, 0, -7), (-18, 0, -8)); K.body(60, 0, -.18, -.28, 19, 0, 8, (11, 0, 4), (11, 0, 5), (-13, 0, -6), (-17, 0, -6))
for f in (SLAM, 60):
    K.hand(f, 'R', (-.66, -1.46, .40), (-8, 0, 4))
K.hand(SLAM, 'L', (1.42, -.10, 1.55), (-40, 0, 20)); K.hand(36, 'L', (1.10, -1.20, 1.85), (-98, 0, 4)); K.hand(HITF, 'L', (1.02, -1.26, 1.80), (-100, 0, 2)); K.hand(60, 'L', (1.06, -1.22, 1.80), (-98, 0, 4))
K.fingers(18, -14); K.fingers(36, -26, -34); K.fingers(HITF - 3, -20, -26); K.fingers(HITF + 1, 34, 46); K.fingers(BLO + 3, 30, 40); K.fingers(BLO + 7, -22, -30); K.fingers(62, -16, -20); K.fingers(76, 0)
K.crown(15, 5); K.crown(SLAM, -5); K.crown(SLAM + 4, 6); K.crown(SLAM + 9, -1); K.crown(BLO + 5, 5); K.crown(66, 0)
K.eyes(10, 1); K.eyes(18, 1.35); K.eyes(HITF, 1.35); K.eyes(62, 1)
for f, k in ((14, 1), (18, 1.28), (24, 1.0), (30, 1.22), (36, 1.0), (HITF, 1.35), (52, 1.05), (64, 1)):
    K.at(f, heart=dict(scale=k))
K.foot(12, 'R'); K.foot(17, 'R', 0, -.14, .14, 16); K.foot(SLAM - 1, 'R', -.02, -.30, 0); K.foot(64, 'R', -.02, -.30, 0); K.foot(70, 'R', 0, -.14, .10, 12); K.foot(76, 'R')
K.body(74, 0, 0, .02, -1); K.rest(76)
K.hand(68, 'R', (-1.08, -.92, 1.02), (-24, 0, 0))
for b, h in zip(BIRDS, (.55, .62, .50)):                                    # the birds fly up when he strikes, and come back
    K.at(SLAM - 2, **{b: dict(loc=(0, 0, 0), rot=(0, 0, 0))}); K.at(SLAM + 6, **{b: dict(loc=(.10, .10, h), rot=(18, 0, 60))}); K.at(SLAM + 16, **{b: dict(loc=(-.16, .06, h * 1.05), rot=(10, 0, 190))}); K.at(SLAM + 28, **{b: dict(loc=(.06, -.10, h * .7), rot=(14, 0, 300))}); K.at(SLAM + 40, **{b: dict(loc=(0, 0, 0), rot=(0, 0, 360))}); K.at(L, **{b: dict(loc=(0, 0, 0), rot=(0, 0, 360))})
WORLD = mo.clip('attack', L, K, hit=HITF)
wr = WORLD[SLAM + 2]['hand.R'][1]
print('claw: wrist at the slam', wr.round(2), 'fist lowest', round(float(at_(WORLD[SLAM + 2], 'hand.R', OC - V(0, 0, .235))[2]), 2), 'at the top', WORLD[18]['hand.R'][1].round(2))
FIST = V(wr[0], wr[1], 0)


def anchor(name, p):
    m.bones[name] = (V(*p), V(*p) + V(0, 0, .1), m.bones[name][2])


def curls(name, c, R, n=6, col=GLOW, w=.15, up=.55, turn=1.15, al=.95, mid=WHITE_):
    for j in range(n):
        a = 2 * math.pi * j / n + .3 + np.linspace(0, turn, 9)
        q = R * (.55 + .75 * np.linspace(0, 1, 9) ** 1.2)
        P = np.stack([q * np.cos(a), q * np.sin(a), .02 + R * up * np.linspace(0, 1, 9) ** 2], 1) + V(*c)
        m.add(ribbon(P, R * w, (0, 0, 1), col, mid, al, (.25, 1), 3), name)


SA, SB = FIST + V(.10, -.30, .035), TG + V(0, 1.25, .035)
for i in range(5):                                                          # a seam of light that runs along the ground from the fist to the rival
    k = np.linspace(i / 5, (i + 1) / 5 + .015, 8)
    e = np.cross(unit(SB - SA), V(0, 0, 1))
    P = SA + np.outer(k, SB - SA) + np.outer(.20 * np.sin(k * 13) * np.sin(np.pi * np.clip(k, 0, 1)) ** .5, e)
    anchor(f'fx_seam{i}', P[0])
    m.add(ribbon(P, np.full(36, .10), (0, 0, 1), LEAFG, WHITE_, 1, (1, 1), 5) if False else ribbon(P, .15, (0, 0, 1), LEAFG, '#f6ffd0', 1, (1, 1), 5), f'fx_seam{i}')
    for sd_ in (1, -1):                                                     # small runners to the sides
        Q = [P[3], P[3] + e * sd_ * .22 + (SB - SA) * .02, P[3] + e * sd_ * .46 + (SB - SA) * .055]
        m.add(ribbon(Q, .055, (0, 0, 1), GLOW, WHITE_, .9, (1, .6), 4), f'fx_seam{i}')
for n_, p_ in (('fx_star', TG + V(0, 0, 1.35)), ('fx_wave1', TG + V(0, 0, .04)), ('fx_wave2', TG + V(0, 0, .05)), ('fx_wave3', FIST + V(0, 0, .04)), ('fx_slam', FIST + V(0, 0, .04)), ('fx_core', TG + V(0, 0, 1.45)), ('fx_rays', TG + V(0, 0, 1.45)), ('fx_bloomA', V(0, 0, 1.30)), ('fx_bloomB', V(0, 0, 1.38))):
    anchor(n_, p_)
tilt = lambda g: g.aim((0, 0, 0), (0, .53, .85), (0, -.85, .53))
m.add(tilt(star(1.7, .26, 4, 45, '#ffffff', GLOW)).move(*(TG + V(0, .1, 1.45))), 'fx_star'); m.add(tilt(star(1.15, .26, 4, 0, '#ffffff', LEAFG)).move(*(TG + V(0, .12, 1.47))), 'fx_star')
m.add(hoop(1.45, .24, LEAFG, '#f6ffd0', 1, 72).move(*(TG + V(0, 0, .04))), 'fx_wave1'); m.add(hoop(2.0, .10, GLOW, WHITE_, .95, 80).move(*(TG + V(0, 0, .05))), 'fx_wave2')
m.add(hoop(1.05, .17, LEAFG, '#f6ffd0', 1, 64).move(*(FIST + V(0, 0, .04))), 'fx_wave3'); curls('fx_slam', FIST + V(0, 0, .04), .80, 8, DUST, .17, .55, .6, .9, '#f0e2b8')
for nm, c_, n, el, L_, W_, cc in (('fx_bloomA', V(0, 0, 1.30), 9, 14, 1.30, .78, ((0, '#c22a70'), (.4, '#f76ba6'), (1, '#ffc9e0'))), ('fx_bloomB', V(0, 0, 1.38), 7, 44, .98, .62, ((0, '#f25c9c'), (.5, '#ff9cc8'), (1, '#ffe2ef')))):
    for j in range(n):                                                      # the great blossom that opens where the roots have closed
        a = 2 * np.pi * (j + (.5 if nm[-1] == 'B' else 0)) / n
        d = V(math.cos(a) * math.cos(rad(el)), math.sin(a) * math.cos(rad(el)), math.sin(rad(el)))
        nr = V(-math.cos(a) * math.sin(rad(el)), -math.sin(a) * math.sin(rad(el)), math.cos(rad(el)))
        t = np.linspace(0, 1, 8); w = W_ / 2 * np.sin(np.pi * np.clip(.10 + .80 * t, 0, 1)) ** .7
        u = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        s_ = np.cross(d, nr)
        rows = [c_ + d * L_ * k + nr * (.30 * L_ * k ** 2) + np.outer(np.cos(u) * w[i], s_) + np.outer(.16 * w[i] * np.cos(u) ** 2 * 1.6 + np.sin(u) * .016, nr) for i, k in enumerate(t)]
        g = _kit_stitch(rows)
        tt_ = np.concatenate([np.repeat(t, 10), [0, 1]]); uu = np.concatenate([np.tile(np.cos(u), 8), [0, 0]])
        g.col[:, :3] = ramp(tt_, *cc); g.tint('#ff9cc4', smoothstep(np.abs(((uu * 2.2) % 1) - .5), .16, .06) * smoothstep(tt_, .85, .2) * .5)
        m.add(g.use('cloth').surface('smooth'), nm)
H_ = Heap()
for j in range(22):                                                         # its golden heart
    a = 2 * np.pi * j / 22; e_ = .55 + .35 * (j % 3)
    d = V(math.cos(a), math.sin(a), e_ * 1.6)
    H_.put(*flake(V(0, 0, 1.44), d, V(-math.cos(a), -math.sin(a), 1), .34, .07, ((0, '#d98a14'), (.6, GOLD), (1, '#fff3b0')), -.2, 0, 2, .8, .7, .4))
H_.done('fx_bloomB')
rs = np.random.default_rng(3)
for i in range(4):                                                          # petals and leaves that fly
    H_ = Heap()
    for j in range(7):
        a = 2 * np.pi * (j + i / 4) / 7; q = rs.uniform(.75, 1.25)
        c = P0_ + V(math.cos(a) * q, math.sin(a) * q, rs.uniform(-.15, .45))
        H_.put(*flake(c, V(-math.sin(a), math.cos(a), rs.uniform(-.4, .6)), V(math.cos(a) * .5, math.sin(a) * .5, 1), .24, .14, ((0, PINK2), (.5, PINK), (1, '#ffffff')) if (i + j) % 2 else LEAFC[j % 4], .5, .3, 2, .5, .25, .3))
    H_.done(f'fx_fly{i}')
for j in range(7):                                                          # rays of light that break out of the blossom
    a = 2 * np.pi * j / 7
    d = V(math.cos(a) * .72, math.sin(a) * .72, 1.0)
    m.add(ribbon([TG + V(0, 0, 1.45) + d * .15, TG + V(0, 0, 1.45) + d * .9, TG + V(0, 0, 1.45) + d * 1.9], .13, np.cross(d, V(0, 0, 1)), GLOW, WHITE_, .8, (1, .1), 5), 'fx_rays')
for n_, R in (('fx_pulse0', .40), ('fx_pulse1', .55)):
    m.add(hoop(R, .07, GLOW, WHITE_, .95, 56).rot(90, 0, 0).move(*P0_), n_)


def root_fx(i, f0, f1, f2, f3, pos, face, height, lean, bendb, bendc, wide=1.0):
    """One root: it comes up between f0 and f1, stands to f2, is gone at f3. face: where it leans to; lean, bendb, bendc: degrees, values or fn(f)."""
    fn = lambda x: x if callable(x) else (lambda f: x)
    le, bb, bc = fn(lean), fn(bendb), fn(bendc)
    grow = lambda f: float(smoothstep(f, f0, f1) * (1 - smoothstep(f, f2, f3)))
    over = lambda f: 1 + .10 * math.exp(-((f - f1) / 2.2) ** 2)
    base_ = dict(start=f0 - .5, peak=f0 + 1, hold=f3 - 1.5, end=f3)
    return [dict(bone=f'fx_root{i}a', **base_, loc=lambda f: tuple(V(*pos) + V(0, 0, -.35 * (1 - grow(f)))), rot=lambda f: (0, le(f), face), scale=lambda f: (wide * (.35 + .65 * grow(f)), height * max(grow(f), .03) * over(f), wide * (.35 + .65 * grow(f)))),
            dict(bone=f'fx_root{i}b', **base_, rot=lambda f: (0, bb(f), 0)), dict(bone=f'fx_root{i}c', **base_, rot=lambda f: (0, bc(f), 0))]


fx = []
for i in range(NRT):                                                        # the cage: roots in a ring that lean out, then close over the rival
    a = 360 * i / NRT + 22.5
    p = TG + V(math.cos(rad(a)), math.sin(rad(a)), 0) * 1.22
    d = (i * 3) % 4 * .8
    shut = lambda f, d=d: float(smoothstep(f, 37 + d * .5, HITF))
    fx += root_fx(i, 31 + d, 38 + d, 64 + d, 73 + d, p, a + 180, .92, lambda f, sh=shut: -16 + 22 * sh(f), lambda f, sh=shut: -14 + 44 * sh(f) - 12 * float(smoothstep(f, BLO, BLO + 6)), lambda f, sh=shut: -18 + 62 * sh(f) - 34 * float(smoothstep(f, BLO, BLO + 6)))
for i in range(5):
    f = SLAM + 1.7 * i
    fx.append(dict(bone=f'fx_seam{i}', start=f - .5, peak=f + 1.5, hold=50 + i, end=58 + i))
fx += [dict(bone='fx_wave3', start=SLAM - 1, peak=SLAM + 5, hold=SLAM + 6, end=SLAM + 13, scale=1.35), dict(bone='fx_slam', start=SLAM - 1, peak=SLAM + 5, hold=SLAM + 7, end=SLAM + 14, scale=1.2),
       dict(bone='fx_wave1', start=HITF - 2, peak=HITF + 5, hold=HITF + 7, end=HITF + 15, scale=1.25), dict(bone='fx_wave2', start=BLO, peak=BLO + 8, hold=BLO + 10, end=BLO + 18, scale=1.2),
       dict(bone='fx_star', start=HITF - 1, peak=HITF + 2, hold=HITF + 4, end=HITF + 10, scale=1.1), dict(bone='fx_rays', start=HITF, peak=BLO + 3, hold=BLO + 8, end=BLO + 16, rot=lambda f: (0, 0, 2.5 * f)),
       dict(bone='fx_bloomA', loc=tuple(TG), start=BLO - 2, peak=BLO + 1, hold=66, end=73, rot=lambda f: (0, 0, 1.2 * (f - BLO)), scale=lambda f: (lambda o: (.18 + .82 * o, 1.35 - .35 * o, .18 + .82 * o))(1.06 * float(smoothstep(f, BLO - 1, BLO + 8)) - .06 * float(smoothstep(f, BLO + 8, BLO + 12)))),
       dict(bone='fx_bloomB', loc=tuple(TG), start=BLO - 1, peak=BLO + 2, hold=65, end=72, rot=lambda f: (0, 0, -1.0 * (f - BLO)), scale=lambda f: (lambda o: (.22 + .78 * o, 1.30 - .30 * o, .22 + .78 * o))(float(smoothstep(f, BLO + 1, BLO + 10))))]
for i in range(4):
    f0 = BLO + 1 + i
    fx.append(dict(bone=f'fx_fly{i}', start=f0, peak=f0 + 4, hold=f0 + 12, end=f0 + 22, loc=lambda f, f0=f0, i=i: tuple(TG + V(0, 0, 1.1 + .075 * (f - f0) - .0022 * (f - f0) ** 2 + .2 * i)), rot=lambda f, f0=f0, i=i: (0, 0, (9 if i % 2 else -8) * (f - f0)), scale=lambda f, f0=f0: .55 + .075 * (f - f0)))
mo.clip('attack', L, K, fx=fx, hit=HITF)

# ================================================================ defend: he lowers himself, his hands call, and the roots stand up as a wall with leaves
K = Keys()
DL, GA, GB = 74, 15, 52
K.body(5, 0, .04, .04, -4, 0, 0, (-3, 0, 0), (-4, 0, 0), (2, 0, 0), (0, 0, 0)); K.hand(6, 'L', (1.30, -.62, .95), (-50, 0, 10)); K.hand(6, 'R', (-1.25, -.55, .95), (-30, 0, -4)); K.fingers(6, -14)
for f, y, z, p_ in ((13, .10, -.20, 8), (26, .10, -.20, 8), (30, .26, -.24, 1), (39, .12, -.20, 8), (GB, .10, -.20, 8)):
    K.body(f, 0, y, z, p_, 0, 0, (5, 0, 0), (5, 0, 0), (-6, 0, 0), (-3 if f != 30 else 6, 0, 0))
for f in (13, 26, GB):
    K.hand(f, 'L', (.98, -1.02, 1.86), (-118, 0, 6)); K.hand(f, 'R', (-.98, -.98, 1.66), (-112, 0, -6))
K.hand(30, 'L', (1.00, -.84, 1.84), (-122, 0, 6)); K.hand(30, 'R', (-1.00, -.80, 1.64), (-116, 0, -6))
K.fingers(13, -24, -30); K.fingers(GB, -22, -28); K.fingers(GB + 14, 0)
K.crown(6, 3); K.crown(14, -5); K.crown(18, 1); K.crown(30, 6); K.crown(35, -3); K.crown(40, 0)
for f, k in ((8, 1), (15, 1.3), (22, 1.05), (30, 1.4), (38, 1.1), (GB, 1.1), (GB + 8, 1)):
    K.at(f, heart=dict(scale=k))
K.eyes(8, 1); K.eyes(14, .6); K.eyes(28, .6); K.eyes(31, 1.3); K.eyes(38, .7); K.eyes(GB, .7); K.eyes(GB + 8, 1)
for q in 'LR':
    K.foot(6, q)
K.body(GB + 12, 0, 0, .01); K.rest(GB + 13)
mo.clip('defend', DL, K, guard=(GA, GB - 1))
SH0, SH_ = V(0, 0, 1.45), V(0, -1.95, 1.45)
anchor('fx_shieldA', SH0); anchor('fx_shieldB', SH0); anchor('fx_block', SH_ + V(0, -.45, 0)); anchor('fx_blockring', SH_ + V(0, -.42, 0))
for nm, n, L_, W_, y, cc in (('fx_shieldA', 9, 1.18, .70, 0, ((0, '#1c6a2a'), (.5, '#3f9f3a'), (1, '#8fd658'))), ('fx_shieldB', 7, .80, .52, -.13, ((0, L1), (.5, '#76cc4c'), (1, '#dcf59a')))):
    for j in range(n):                                                      # great leaves that lie over each other like the scales of a bud
        a = 2 * np.pi * (j + (.5 if y else 0)) / n + math.pi / 2
        d = V(math.cos(a), .10, math.sin(a)); nr = V(-math.cos(a) * .12, -1, -math.sin(a) * .12)
        g = petal_(SH0 + V(0, y - .02 * (j % 2), 0), d, nr, L_, W_, cc)
        d_, nr_, s_ = frame3(d, nr)
        x_ = (g.v - SH0) @ s_ / (W_ / 2); k_ = np.clip((g.v - SH0) @ d_ / L_, 0, 1)
        g.v += np.outer(.10 * k_ ** 2 * L_ - .10 * W_ * x_ ** 2, -nr_)
        g.tint('#e9f8a8', np.maximum(smoothstep(np.abs(x_), .10, .03), .0))
        m.add(g.use('bone').surface('smooth'), nm)
H_ = Heap()
blossom(H_, SH0 + V(0, -.30, 0), V(0, -1, .05), .30); blossom(H_, SH0 + V(0, -.34, 0), V(0, -1, .05), .19)
H_.done('fx_shieldB')
m.add(star(1.15, .19, 4, 45, '#ffffff', GLOW).move(*(SH_ + V(0, -.50, 0))), 'fx_block'); m.add(star(.8, .19, 4, 0, '#ffffff', LEAFG).move(*(SH_ + V(0, -.52, 0))), 'fx_block')
m.add(hoop(1.05, .16, LEAFG, '#ffffff', 1, 64).rot(90, 0, 0).move(*(SH_ + V(0, -.48, 0))), 'fx_blockring')
for nm, R, w, k in (('fx_guard1', 2.05, .13, 8), ('fx_guard2', 2.40, .07, 12)):
    for j in range(k):
        a = np.linspace(.10, 2 * math.pi / k - .10, 9) + 2 * math.pi * j / k
        d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        P = np.stack([d * q for q in (R - w, R - w * .6, R - w * .3, R)]) + P0_
        m.add(fxgeo(P.reshape(-1, 3), grid(P), [LEAFG] * 9 + ['#f6ffd0'] * 18 + [LEAFG] * 9, np.repeat([0, 1, 1, .5], 9)), nm)
fx = []
shove = lambda f: 9 * math.exp(-((f - 31) / 2.6) ** 2)
for i in range(NRT):                                                        # the wall: a shallow arc, every second root leans the other way, so that they cross
    u = (i - 3.5) / 3.5
    p = V(u * 1.75, -1.62 + .42 * u * u, 0)
    s_ = 1 if i % 2 else -1
    d = 3.2 * abs(u)
    fx += root_fx(i, 7 + d, 14 + d, GB + 1 + d * .6, GB + 11 + d * .6, p, 0 if s_ > 0 else 180, 1.10 - .16 * abs(u), lambda f, u=u: 21 + shove(f) * .4, lambda f: -4 + 1.5 * math.sin(f * .14), lambda f: -20 + 2.5 * math.sin(f * .14 + 1), 1.12)
pu = lambda f: 1 + .08 * math.exp(-((f - 30) / 2.4) ** 2)
fx += [dict(bone='fx_shieldA', loc=tuple(SH_ - SH0), start=11, peak=19, hold=GB - 1, end=GB + 7, scale=pu, rot=lambda f: (0, -50 * (1 - float(smoothstep(f, 11, 21))), 0)), dict(bone='fx_shieldB', loc=tuple(SH_ - SH0), start=14, peak=22, hold=GB - 3, end=GB + 5, scale=pu, rot=lambda f: (0, 60 * (1 - float(smoothstep(f, 14, 24))), 0)),
       dict(bone='fx_guard1', start=9, peak=16, hold=GB - 3, end=GB + 4), dict(bone='fx_guard2', start=12, peak=20, hold=GB - 5, end=GB + 2), dict(bone='fx_block', start=27, peak=29, hold=31, end=36), dict(bone='fx_blockring', start=28, peak=34, hold=35, end=41, scale=1.35),
       dict(bone='fx_fly0', start=28, peak=32, hold=38, end=50, loc=lambda f: tuple(V(0, -2.0, .9 + .03 * (f - 28))), rot=lambda f: (0, 0, 7 * (f - 28)), scale=lambda f: .7 + .05 * (f - 28))]
mo.clip('defend', DL, K, fx=fx, guard=(GA, GB - 1))

# ================================================================ summon: an old stump with folded crown; the heart beats twice, he stands up and the crown opens
def joined(W0, L, n=16):
    """An entrance ends in the first pose of idle: what trails on springs is led there over the last n frames."""
    def fn(f, W):
        out, a = {}, float(smoothstep(f, L - n, L))
        if a > 0:
            for b in [x for C in BEARD for x in C] + HANG:
                p = m.bones[b][2]
                q0, q1 = (Matrix((w[p][0].T @ w[b][0]).tolist()).to_quaternion() for w in (W, W0))
                out[b] = (np.array(q0.slerp(q1, a).to_matrix()), np.zeros(3), 1.0)
        return out
    return fn


K = Keys()
SL, B1_, B2_, UPR = 66, 7, 15, 40
for f in (0, B2_ + 2):
    K.body(f, 0, .10, -.46, 17, 0, 0, (15, 0, 0), (17, 0, 0), (12, 0, 0), (20, 0, 0))
    K.hand(f, 'L', (.74, -.98, .66), (-30, 0, -20)); K.hand(f, 'R', (-.70, -.94, .62), (-16, 0, 12))
    K.crown(f, -24, -20, .80); K.eyes(f, .05); K.fingers(f, 24, 40)
K.body(26, 0, .06, -.18, 8, 0, 0, (7, 0, 0), (8, 0, 0), (6, 0, 0), (8, 0, 0)); K.hand(26, 'L', (1.05, -.92, 1.10), (-50, 0, 0)); K.hand(26, 'R', (-1.05, -.86, 1.00), (-30, 0, 0)); K.crown(26, -16, -14, .90)
K.eyes(24, .05); K.eyes(29, 1.4); K.eyes(UPR + 6, 1.3); K.eyes(58, 1)
K.body(36, 0, .06, .05, -8, 0, 0, (-6, 0, 0), (-9, 0, 0), (0, 0, 0), (-6, 0, 0)); K.body(UPR + 8, 0, .06, .045, -8, 0, 0, (-6, 0, 0), (-9, 0, 0), (0, 0, 0), (-7, 0, 0)); K.body(58, 0, 0, -.01, 1)
K.hand(37, 'L', (1.62, -.50, 2.36), (-128, 0, 24)); K.hand(37, 'R', (-1.62, -.46, 2.26), (-120, 0, -22)); K.hand(UPR + 8, 'L', (1.62, -.50, 2.38), (-130, 0, 24)); K.hand(UPR + 8, 'R', (-1.62, -.46, 2.28), (-122, 0, -22)); K.rest(61)
K.fingers(38, -26, -34); K.fingers(UPR + 8, -24, -30); K.fingers(60, 0)
K.crown(36, 12, 11, 1.04); K.crown(41, -3, -3, 1.0); K.crown(46, 3, 3, 1.0); K.crown(52, 0, 0, 1.0)
for f, k in ((0, .7), (B1_ - 2, .7), (B1_ + 1, 1.35), (B1_ + 5, .8), (B2_ - 2, .8), (B2_ + 1, 1.5), (B2_ + 6, 1.0), (34, 1.0), (37, 1.45), (46, 1.05), (56, 1)):
    K.at(f, heart=dict(scale=k))
for b, h, y in zip(BIRDS, (.42, .50, .40), (1, -1, 1)):
    K.at(0, **{b: dict(loc=(0, 0, 0), scale=.002)}); K.at(33, **{b: dict(loc=(.5 * y, -.2, h), rot=(18, 0, -160 * y), scale=.002)}); K.at(37, **{b: dict(loc=(.35 * y, -.25, h * 1.1), rot=(16, 0, -110 * y), scale=1.0)}); K.at(47, **{b: dict(loc=(-.12 * y, -.10, h * .7), rot=(14, 0, -40 * y), scale=1.0)}); K.at(55, **{b: dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0)})
WS = mo.clip('summon', SL, K, settled=True)
fx = []
for i, (n_, f0) in enumerate((('fx_pulse0', B1_), ('fx_pulse1', B2_))):
    h0 = at_(WS[f0], 'heart', V(0, -.36, 1.735))
    fx.append(dict(bone=n_, start=f0 - .5, peak=f0 + 6, hold=f0 + 7, end=f0 + 12, loc=lambda f, f0=f0, h0=h0: tuple(h0 + V(0, -.045 * (f - f0), 0) - P0_), scale=lambda f, f0=f0: .6 + .30 * (f - f0)))
for i in range(NRT):                                                        # roots uncoil from him to all sides and sink back
    a = 360 * i / NRT + 22.5
    p = V(math.cos(rad(a)), math.sin(rad(a)), 0) * 1.05
    d = (i * 3) % 4 * .9
    fx += root_fx(i, 17 + d, 28 + d, 40 + d, 54 + d, p, a, .62, lambda f: 26 + 20 * float(smoothstep(f, 20, 34)), lambda f: 34 - 60 * float(smoothstep(f, 22, 34)), lambda f: 70 - 130 * float(smoothstep(f, 24, 36)), .85)
fx += [dict(bone='fx_guard1', start=B2_ + 1, peak=B2_ + 9, hold=30, end=38), dict(bone='fx_guard2', start=33, peak=40, hold=43, end=50, scale=1.1), dict(bone='fx_slam', start=30, peak=36, hold=38, end=46, loc=tuple(-FIST), scale=1.9)]
for i in range(4):
    f0 = 35 + 1.5 * i
    fx.append(dict(bone=f'fx_fly{i}', start=f0, peak=f0 + 4, hold=f0 + 10, end=f0 + 19, loc=lambda f, f0=f0, i=i: tuple(V(0, .1, 3.25 + .05 * (f - f0) - .0028 * (f - f0) ** 2 - .45 * i)), rot=lambda f, f0=f0, i=i: (0, 0, (8 if i % 2 else -7) * (f - f0)), scale=lambda f, f0=f0: .8 + .06 * (f - f0)))
mo.clip('summon', SL, K, settled=True, fx=fx, after=joined(IDLE[0], SL))

mo.again()

if __name__ == '__main__':
    tot = {}
    for g in m.parts:
        k = f"{g.mat.split(':')[0]} {(list(g.w[1])[0])[:6]}"
        tot[k] = tot.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print('claw', sorted(tot.items(), key=lambda q: -q[1])[:16])
    print('claw largest parts', sorted(((sum(len(q) - 2 for q in g.f), g.mat) for g in m.parts), reverse=True)[:10])
    m.finish(soft=1, ao=.28, ao_dist=.35, ao_tint='#1d3a2a', card=dict(clip='idle', frame=0, yaw=16, pitch=-4, zoom=1.14, shift=(0, .0)))
