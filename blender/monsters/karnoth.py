"""Karnoth, Bone-Mask Hunter: half man, half raptor in his bearing. He runs low and bent forward on long legs wrapped in hide and wears the whole
skeleton of the beast he hunted: its skull over his closed helmet, its spine down his back into a long tail of real vertebrae, its ribs round his chest,
its sickle claws as two hand blades. Embers glow inside the bones.

Kit first (soft bodies, paint, motion, shapes; shared with the other dinosaurs), then skeleton, body, bones, feathers, effects, clips.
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
m = Figure('karnoth', 'Karnoth, Bone-Mask Hunter', deck='Dino', role='small', attribute='EARTH', type='Warrior', level=4, atk=1900, defense=1000,
           accent='#ff7a2a', range='melee', reach=3.4,
           lore='He followed the last raptor of the red hills for nine winters, and came home wearing its face. '
                'The embers in the skull were not his doing; they were still warm when he found it.')
_BONES = m.bones
HIDE, HIDE2, HIDE3, COCOA = '#96532b', '#bd7a45', '#6b3719', '#45210f'
SAND, SAND2 = '#e2bd85', '#b98a55'
IVORY, BONE, BONE2, BONE3 = '#fff3d8', '#f1dfb8', '#cfac78', '#8a6238'
TUR, TUR2, TUR3 = '#1fa9a2', '#8cf0e2', '#0f6a70'
GOLD, INK, EMB, EMB2 = '#ffc548', '#1a0d08', '#ff6a1c', '#ffc46a'

# ---------------------------------------------------------------- skeleton: hips high, back low and long, the head far in front
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .16, 1.08), (0, .06, 1.20), 'root')
m.bone('spine', (0, .06, 1.20), (0, -.08, 1.32), 'hips')
m.bone('chest', (0, -.08, 1.32), (0, -.28, 1.48), 'spine')
m.bone('neck', (0, -.28, 1.48), (0, -.44, 1.585), 'chest')
m.bone('head', (0, -.44, 1.585), (0, -.64, 1.60), 'neck')
m.bone('skull', (0, -.42, 1.66), (0, -.80, 1.68), 'head')
m.bone('jaw', (0, -.44, 1.600), (0, -.80, 1.44), 'skull')
HIP, KNEE, HOCK, TOE = (.125, .13, 1.04), (.225, -.19, .725), (.245, .205, .300), (.250, .030, .072)
m.bone('leg1.L', HIP, KNEE, 'hips'); m.bone('leg2.L', KNEE, HOCK, 'leg1.L'); m.bone('foot.L', HOCK, TOE, 'leg2.L'); m.bone('toe.L', TOE, (.25, -.15, .04), 'foot.L')
SHO, ELB, WRI = (.215, -.20, 1.425), (.385, .03, 1.215), (.365, -.305, 1.115)
m.bone('arm1.L', SHO, ELB, 'chest'); m.bone('arm2.L', ELB, WRI, 'arm1.L'); m.bone('hand.L', WRI, (.365, -.42, 1.10), 'arm2.L')
HS = .42
G0 = V(*WRI) + V(-.085, -.185, 0) * HS                                     # what the fist holds stands along Z here
m.bone('blade.L', tuple(G0), tuple(G0 + V(0, 0, .2)), 'hand.L')
m.bone('fan.L', ELB, tuple(V(*ELB) + V(.05, .25, 0)), 'arm2.L')
m.bone('ember', (0, -.10, 1.30), (0, -.20, 1.38), 'chest')
m.bone('sca.L', (.10, -.06, 1.53), (.24, -.16, 1.50), 'chest')
m.bone('pel.L', (.09, .22, 1.14), (.16, .06, 1.10), 'hips')
TAIL = [(0, .29, 1.090), (0, .47, 1.035), (0, .67, 1.000), (0, .89, 1.000), (0, 1.11, 1.030), (0, 1.32, 1.080), (0, 1.52, 1.155), (0, 1.71, 1.255)]
tail = m.chain('tail', TAIL, 'hips')
NT = len(tail)

m.mirror_bones()

# ---------------------------------------------------------------- body: one skin, a lean man in hide
UPB = (0, .66, .75)                                                        # the way his back looks
trunk = Limb([(0, .22, 1.00), (0, .16, 1.09), (0, .05, 1.21), (0, -.08, 1.33), (0, -.20, 1.425), (0, -.28, 1.475)], [(.140, .115, .115), (.162, .130, .125), (.132, .110, .105), (.172, .125, .150), (.180, .115, .140), (.105, .090, .095)], k=.07, bones=['hips', 'spine', 'chest'], up=UPB)
neck = Limb([(0, -.20, 1.42), (0, -.31, 1.515), (0, -.40, 1.572), (0, -.48, 1.60)], [(.110, .095, .10), (.082, .078, .080), (.074, .072, .072), (.074, .070, .066)], k=.06, bones=['chest', 'neck', 'head'], up=UPB)
delt = Ell((.200, -.190, 1.425), (.092, .098, .092), k=.055, bones=['chest'])
arm = Limb([(.200, -.19, 1.430), (.265, -.12, 1.365), (.355, .000, 1.245), (.390, .025, 1.205), (.383, -.095, 1.175), (.367, -.310, 1.115)], [(.080, .082), (.070, .074), (.052, .055), (.050, .052), (.056, .056), (.034, .036)], k=.05, bones=['arm1.L', 'arm2.L', 'hand.L'], up=(0, -.5, 1), soft=.6)
leg = Limb([(.110, .14, 1.055), (.165, .03, .930), (.213, -.125, .790), (.228, -.182, .720), (.236, -.080, .600), (.243, .080, .425), (.246, .196, .308)], [(.108, .128), (.104, .124), (.078, .088), (.066, .070), (.068, .080), (.052, .058), (.041, .045)], k=.06, bones=['leg1.L', 'leg2.L', 'foot.L'], up=(0, -1, .4), soft=.9)
shank = Limb([(.246, .208, .305), (.248, .150, .210), (.250, .080, .120), (.250, .030, .068)], [(.044, .050), (.044, .048), (.050, .048), (.058, .046)], k=.035, bones=['foot.L', 'toe.L'], up=(0, -1, .4), soft=.8)
toes = [Limb([(.250 - .008 * k, .055, .058), (.250 + .016 * k, -.045, .052), (.250 + .036 * k, -.120, .042)], [(.046, .046), (.047, .042), (.034, .030)], k=.050, bones=['toe.L']) for k in (-1, 1)]
body = Body(trunk, neck, *two(delt, arm, leg, shank, *toes))
skin = body.mesh(.0222 if not DRAFT else .024, relax=26, tau=.040, even=34)


def zig(x, n=1.0):
    return np.arcsin(np.sin(x * 2 * np.pi * n) * .96) / math.asin(.96)


def claw_sign(c, u, w, on, col=TUR):
    """His sign: three slashes that lean, the middle one longer. u along, w across, in metres."""
    for i, h in ((-1, .036), (0, .052), (1, .036)):
        x = w - .026 * i + .22 * u
        c = lay(c, col, edge(.0088 * np.sqrt(np.clip(1 - (u / h) ** 2, 0, 1)) - np.abs(x) - 4e-4, .0022) * on)
    return c


def skin_paint(p, q):
    n = len(p)
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    x, y, z = a.T
    tt, ta, tr = trunk.coords(p)
    gt, ga, gr = leg.coords(a)
    at, aa, ar = arm.coords(a)
    near = np.argmin(np.stack([trunk(p)[0] - .012, neck(p)[0], arm(a)[0], leg(a)[0], np.minimum(shank(a)[0], np.min([t(a)[0] for t in toes], 0))]), 0)
    base_ = lay(np.tile(rgb(HIDE), (n, 1)), HIDE2, smoothstep(z, .9, 1.5) * .45)
    c = base_.copy()
    # the jerkin: warm hide, dark where the ribs lie over it, a seam with stitches down the sides
    f = near == 0
    s = tt * trunk.L
    c1 = lay(base_, COCOA, smoothstep(tt, .40, .52) * .80)
    c1 = lay(c1, COCOA, smoothstep(np.abs(ta), 60, 20) * .55)
    hem = s - .150 - .010 * zig(ta / 360 * 14)
    c1 = lay(c1, SAND, edge(.0065 - np.abs(hem), .002)); c1 = lay(c1, TUR, edge(.0045 - np.abs(hem - .020), .002))
    fr = np.abs((180 - np.abs(ta))) * rad(1) * np.minimum(tr, .16)          # metres from the middle of his front
    c1 = lay(c1, HIDE3, edge(.030 - fr, .002) * (tt > .45)); c1 = lay(c1, SAND, edge(.0035 - np.abs(fr - .031), .0015) * (tt > .45))
    zz = np.abs(((s * 24) % 1) - .5) * 2
    c1 = lay(c1, SAND, edge(.0040 - np.abs(fr - .026 * zz), .0016) * (tt > .45))
    c = np.where(f[:, None], c1, c)
    c = np.where((near == 1)[:, None], lay(lay(base_, COCOA, .72 * np.ones(n)), SAND2, edge(.0035 - np.abs(((neck.coords(p)[0] * neck.L) % .034) - .017), .002) * .8), c)
    # sleeves: a painted cuff over the elbow, his sign on the upper arm
    f = near == 2
    sa = at * arm.L
    c1 = claw_sign(base_, sa - .165, ((aa - 95 + 180) % 360 - 180) * rad(1) * .066, (at < .45) * 1.0)
    c1 = lay(c1, HIDE3, edge(sa - .285, .003) * .9)
    for k_, cc, w in ((.272, SAND, .0055), (.287, TUR, .0045)):
        c1 = lay(c1, cc, edge(w - np.abs(sa - k_ - .006 * zig(aa / 360 * 6)), .002))
    c = np.where(f[:, None], c1, c)
    # trousers of hide: long leaning strokes on the outside of the thigh, ivory between turquoise
    f = near == 3
    sg = gt * leg.L
    c1 = lay(base_, HIDE3, smoothstep(z, .82, .60) * .55)
    side = np.abs(ga) - 90                                                # 0 along the outside and the inside of the leg
    c1 = lay(c1, SAND, edge(.0032 - np.abs(np.abs(side) * rad(1) * np.minimum(gr, .12) - .012), .0014) * (np.abs(((sg * 34) % 1) - .5) < .30))
    c1 = lay(c1, COCOA, edge(.0030 - np.abs(side) * rad(1) * np.minimum(gr, .12), .0014))
    c = np.where(f[:, None], c1, c)
    c = np.where((near == 4)[:, None], lay(lay(np.tile(rgb(HIDE), (n, 1)), SAND, edge(.0050 - np.abs(z - .031), .002)), COCOA, edge(.026 - z, .002)), c)
    return c


painted(skin, skin_paint)
m.add(skin)

# ---------------------------------------------------------------- gloves: fists round a shaft along Z
hp = lambda *p: tuple(V(*WRI) + V(*p) * HS)
fing = []
for i, zz in enumerate((.090, .003, -.082)):
    r_ = (.047, .049, .045)[i]
    fing.append(Limb([hp(.005, -.10, zz * .8), hp(.025, -.225, zz), hp(-.050, -.290, zz), hp(-.150, -.255, zz * 1.02), hp(-.170, -.165, zz * 1.02)], [q * HS for q in (.052, r_, r_, r_ * .92, r_ * .74)], k=.022 * HS, bones=['hand.L']))
thumb = Limb([hp(-.01, -.03, .06), hp(-.075, -.045, .125), hp(-.155, -.105, .150), hp(-.165, -.195, .150)], [q * HS for q in (.055, .048, .044, .034)], k=.03 * HS, bones=['hand.L'])
hand = Body(Limb([hp(.0, .06, 0), hp(.0, -.04, 0), hp(.01, -.14, 0)], [(.086 * HS, .092 * HS), (.080 * HS, .100 * HS), (.062 * HS, .120 * HS)], k=.05 * HS, bones=['hand.L']), *fing, thumb)
m.add(painted(hand.mesh(.0140, relax=16), lambda p, q: lay(np.tile(rgb(HIDE3), (len(p), 1)), COCOA, smoothstep(-p[:, 1], .36, .43) * .7)), mirror=True)

# ---------------------------------------------------------------- strips of hide wound round shin, instep and wrist
def wrap(limb, t, w, h, col, col2, seg=24, tilt_=.010, ph=0.0):
    g = band(body, limb, t, w, h, seg, prof=((-.5, -.5), (-.48, .30), (-.30, .85), (.05, 1.0), (.42, .62), (.5, -.5)), wave=lambda a: tilt_ * np.sin(a + ph))
    m.add(painted(g, lambda p, q: lay(ramp(q[:, 1], (-.5, col2), (-.2, col), (.5, col2)), COCOA, edge(.05 - np.abs(np.abs(q[:, 1]) - .36), .03) * (.5 + .5 * np.sin(q[:, 0] * 14) > .45) * .55), 'skin'), mirror=True)


for i, t in enumerate(np.linspace(.655, .945, 6)):
    wrap(leg, t, .052, .0085 + .001 * (i % 2), (SAND, '#d3a56b')[i % 2], SAND2, tilt_=.012 * (-1) ** i, ph=i)
for i, t in enumerate((.22, .46, .70)):
    wrap(shank, t, .060, .0085 + .001 * (i % 2), ('#d3a56b', SAND)[i % 2], SAND2, 24, .010 * (-1) ** i, i)
for i, t in enumerate((.865, .915)):
    wrap(arm, t, .034, .0075, (SAND, '#d3a56b')[i % 2], SAND2, 24, .004, i)

# ---------------------------------------------------------------- one vertebra: a spool, a tall leaning blade on it, two side arms. Head end = +Z, back = -Y
VB = Body(Limb([(0, .02, -.42), (0, .02, -.20), (0, .02, .0), (0, .02, .20), (0, .02, .42)], [.315, .275, .245, .275, .315], k=.12, cap=.30, up=(0, -1, 0)),
          Limb([(0, -.18, .02), (0, -.45, -.04), (0, -.80, -.16), (0, -1.08, -.30)], [(.115, .23), (.085, .20), (.075, .19), (.095, .16)], k=.14, up=(0, 0, 1)),
          *two(Limb([(.18, -.06, .0), (.45, -.12, -.06), (.74, -.10, -.20)], [(.15, .10), (.12, .085), (.10, .08)], k=.13, up=(0, -1, 0))))
VB2 = Body(Limb([(0, .02, -.42), (0, .02, .0), (0, .02, .42)], [.32, .27, .32], k=.12, cap=.30, up=(0, -1, 0)),
           Limb([(0, -.18, .02), (0, -.50, -.05), (0, -.86, -.18), (0, -1.05, -.27)], [(.17, .23), (.145, .21), (.14, .20), (.13, .17)], k=.14, up=(0, 0, 1)),
           *two(Limb([(.18, -.06, .0), (.45, -.12, -.06), (.72, -.10, -.18)], [(.17, .14), (.15, .13), (.13, .12)], k=.13, up=(0, -1, 0))))
VTX = {0: VB.mesh(.118, relax=16), 1: VB2.mesh(.145, relax=16)}
SPIN = []


def vert_paint(tip):
    def fn(p, q):
        x, y, z = q.T
        c = ramp(-y, (-.35, BONE3), (.05, BONE2), (.40, BONE), (1.1, IVORY))
        c = lay(c, BONE2, smoothstep(np.abs(x), .45, .80) * .5)
        if tip:
            c = lay(c, tip, edge(-y - .80 - .10 * z, .018)); c = lay(c, GOLD, edge(.028 - np.abs(-y - .755 - .10 * z), .014))
        return c
    return fn


def vertebra(p, along, back, s, bone, tip=TUR, lod=0, high=1.0):
    g = VTX[lod].copy()
    u = g.v.copy()
    g.v = g.v * (1, 1, 1)
    k = np.where(u[:, 1] < -.25, 1 + (high - 1) * np.clip((-u[:, 1] - .25) / .8, 0, 1), 1)
    g.v[:, 1] = np.where(u[:, 1] < -.25, -.25 + (u[:, 1] + .25) * k * 1.0, u[:, 1])
    g.v *= s
    g.aim(p, along, back)
    g.p0 = u
    m.add(painted(g, vert_paint(tip), 'bone'), bone)
    e = np.asarray(p) - unit(along) * s * .47                              # an ember sits between it and the next
    m.add(ball((.24 * s, .24 * s, .16 * s), 10, 6).aim(e, along).paint(EMB).tint(EMB2, lambda v, n_: smoothstep(n_ @ unit(back), .2, 1)).use('glow:' + EMB), bone)
    SPIN.append((np.asarray(p, float), bone, s))


# the line of his back, laid on the skin from the nape to the root of the tail, and on along the tail
bk = []
for lb, ts in ((neck, (.86, .52)), (trunk, (.93, .78, .62, .46, .30, .14))):
    for t in ts:
        o = lb.pos(np.array([t * lb.L]))[0]
        T = unit(lb._lin(lb.d, np.array([t * lb.L]))[0]); U_ = unit(V(*UPB) - T * (T @ V(*UPB)))
        pt, nn = body.cast(o + U_ * .4, -U_)
        bk.append(pt[0] * (0, 1, 1) + U_ * .018)
LINE = spline(np.array([*bk, *(V(*q) + V(0, 0, 0) for q in TAIL)]), 24)
ld = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))])
at_line = lambda s: np.array([np.interp(s, ld, LINE[:, i]) for i in range(3)])
sT = ld[np.argmin(np.linalg.norm(LINE - V(*TAIL[0]), axis=1))]             # where the tail begins
m.bone('vb1', tuple(at_line(sT * .92)), tuple(at_line(sT * .75)), 'hips'); m.bone('vb2', tuple(at_line(sT * .66)), tuple(at_line(sT * .5)), 'spine'); m.bone('vb3', tuple(at_line(sT * .42)), tuple(at_line(sT * .25)), 'chest'); m.bone('vb4', tuple(at_line(sT * .14)), tuple(at_line(0)), 'neck')
BACK = ['vb1', 'vb2', 'vb3', 'vb4']
size_ = lambda s: float(np.interp(s, [0, sT * .25, sT * .50, sT * .80, sT, sT + .45, ld[-1]], [.070, .108, .122, .112, .112, .092, .046]))
high_ = lambda s: float(np.interp(s, [0, sT * .3, sT * .55, sT, sT + .5, ld[-1]], [.9, 1.35, 1.5, 1.15, 1.0, .8]))
s_ = .012
i_ = 0
while s_ < ld[-1] - .02:
    k = size_(s_)
    p = at_line(s_); T = unit(at_line(max(s_ - .02, 0)) - at_line(s_ + .02)); B_ = unit(np.cross(T, V(1, 0, 0)))
    B_ = B_ if B_[2] > 0 else -B_
    if s_ < sT:
        bn = BACK[int(np.argmin([abs(s_ - sT * q) for q in (.92, .62, .36, .10)]))]
    else:
        bn = tail[int(np.clip(np.argmin([np.linalg.norm(p - (m.bones[b][0] + m.bones[b][1]) / 2) for b in tail]), 0, NT - 1))]
    vertebra(p, T, B_, k, bn, TUR if i_ % 2 == 0 else None, 0 if s_ < sT + .15 else 1, high_(s_))
    s_ += k * .98; i_ += 1

# ---------------------------------------------------------------- ribs round the chest, each on its own hinge; embers between them
RIBS, NR = [], 5
AX_ = unit(V(0, -.78, .62))                                                # the line of the back at the chest


def round_trunk(t, a, off):
    """A point off the skin of the chest: t along it, a = degrees from the back towards the left side."""
    o = trunk.pos(np.array([t * trunk.L]))[0]; T = unit(trunk._lin(trunk.d, np.array([t * trunk.L]))[0]); U_ = unit(V(*UPB) - T * (T @ V(*UPB)))
    d = U_ * math.cos(rad(a)) + V(1, 0, 0) * math.sin(rad(a))
    r = np.array([0.])
    CH_ = trunk
    for _ in range(40):
        r = np.maximum(r - CH_(o[None] + d[None] * r[:, None])[0] * .8, 0)
    return o + d * (float(r[0]) + off)


rib_t = np.linspace(.80, .37, NR)
for i, t in enumerate(rib_t):
    par = 'chest' if i < 4 else 'spine'
    A_ = np.array([6, 26, 50, 76, 102, 128, 150 - 3 * i])
    P = np.array([round_trunk(t - .115 * smoothstep(a, 10, 150) - .02, a, .010 + .026 * math.sin(rad(min(a * 1.15, 180)))) for a in A_])
    n_ = m.bone(f'rib{i + 1}.L', tuple(P[0]), tuple(P[2]), par); m.bone(f'rib{i + 1}.R', tuple(P[0] * (-1, 1, 1)), tuple(P[2] * (-1, 1, 1)), par)
    RIBS.append(n_)
    g = horn(P, [.013, .0165, .0175, .018, .0175, .0165, .0125], sides=9, res=3, up=AX_, sec=None)
    g.p0[:, 0] = 0
    m.add(painted(g, lambda p, q: lay(ramp(q[:, 2], (0, BONE3), (.10, BONE2), (.30, BONE), (.9, IVORY)), TUR, edge(.022 - np.abs(q[:, 2] - .80), .006)), 'bone'), n_, mirror=True)
for i in range(NR - 1):
    t = (rib_t[i] + rib_t[i + 1]) / 2
    A_ = np.linspace(20, 160, 11)
    P = np.array([round_trunk(t - .115 * smoothstep(a, 10, 150) - .02, a, .001) for a in A_])
    g = tube(P, [.003, .008, .0105, .0115, .012, .0125, .0125, .012, .0105, .008, .003], 6, 2, up=AX_, sharp=180)
    g.paint(EMB).tint(EMB2, lambda v, n__: smoothstep(-v[:, 1], .10, .30) * .8)
    m.add(g.use('glow:' + EMB).surface('smooth'), 'ember', mirror=True)
HEART = round_trunk(.585, 180, .012)
Hn = unit(HEART - trunk.pos(np.array([.585 * trunk.L]))[0])
m.add(ball((.036, .050, .026), 20, 12).aim(HEART, Hn, AX_).paint(EMB).tint('#fff0c0', lambda v, n__: smoothstep(n__ @ Hn, .5, 1)).use('glow:' + EMB), 'ember')
m.add(ring(1, .20, 30, 10, sharp=180).scale(.040, .055, .040).aim(HEART - Hn * .002, Hn, AX_).paint(GOLD).use('metal').surface('smooth'), 'chest')

# ---------------------------------------------------------------- shoulder blades and hip bones: broad smooth shells of bone
def shell(limbs, h, bone, sign=None):
    g = Body(*limbs).mesh(h, relax=18)
    m.add(painted(g, sign, 'bone'), bone, mirror=True)


def sca_paint(p, q):
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    c = ramp(a[:, 0], (.06, BONE2), (.14, BONE), (.30, IVORY))
    t, _, _ = SCA[0].coords(a)
    e = SCA[0]
    T = unit(e._lin(e.d, t * e.L)); U_ = unit(e.up - T * (T @ e.up)[:, None])
    w = ((a - e.pos(t * e.L)) * np.cross(T, U_)).sum(1)
    c = claw_sign(c, w, (t - .55) * e.L, 1.0)
    return lay(c, GOLD, edge(t - .955, .012))


SCA = [Limb([(.060, .030, 1.520), (.135, -.045, 1.555), (.225, -.150, 1.540), (.300, -.215, 1.470), (.325, -.235, 1.400)], [(.036, .023), (.070, .025), (.084, .027), (.072, .026), (.038, .022)], k=.03, up=(.35, .25, 1)),
       Limb([(.085, .010, 1.548), (.180, -.095, 1.578), (.275, -.185, 1.525)], [.014, .020, .014], k=.030)]
shell(SCA, .0155, 'sca.L', sca_paint)
PEL = [Limb([(.075, .285, 1.125), (.140, .200, 1.165), (.178, .080, 1.150), (.176, -.030, 1.075), (.135, -.100, 1.000)], [(.026, .022), (.054, .024), (.058, .024), (.042, .023), (.022, .020)], k=.03, up=(1, 0, .25)),
       Limb([(.180, .120, 1.120), (.198, .130, 1.030), (.190, .180, .950)], [(.032, .022), (.026, .021), (.020, .019)], k=.035, up=(1, 0, 0))]
shell(PEL, .0155, 'pel.L', lambda p, q: lay(lay(ramp(p[:, 2], (.94, BONE2), (1.05, BONE), (1.2, IVORY)), TUR, edge(.0075 - np.abs(PEL[0](np.abs(p) * (1, 0, 0) + p * (0, 1, 1))[1] / PEL[0].L - .50) * PEL[0].L, .002) * (p[:, 2] > 1.08)), TUR, edge(.0045 - np.abs(np.abs(PEL[0](np.abs(p) * (1, 0, 0) + p * (0, 1, 1))[1] / PEL[0].L - .50) * PEL[0].L - .018), .002) * (p[:, 2] > 1.08)))
KP, KN = body.cast(V(.226, -.60, .765), V(0, 1, 0)); KP, KN = KP[0], unit(KN[0])
m.add(painted(ball((.046, .062, .022), 22, 12).aim(KP + KN * .004, KN, (0, 0, 1)).surface('smooth'), lambda p, q: ramp(p[:, 2], (.70, BONE2), (.76, BONE), (.82, IVORY)), 'bone'), 'leg2.L', mirror=True)      # knee caps

# belt and a short painted strip in front
g = band(body, trunk, .375, .050, .014, 48)
m.add(painted(g, lambda p, q: lay(np.tile(rgb(COCOA), (len(p), 1)), GOLD, edge(.05 - np.abs(np.abs(q[:, 1]) - .36), .025))))
bp, bn_ = body.cast(trunk.pos(np.array([.375 * trunk.L]))[0] + V(0, -.45, -.36), unit(V(0, .45, .36))); bp, bn_ = bp[0], unit(bn_[0] * (0, 1, 1))
FL = m.chain('flap', [tuple(bp + bn_ * .012), tuple(bp + V(0, -.020, -.120)), tuple(bp + V(0, -.005, -.235))], 'hips')
pp = spline(np.array([bp + bn_ * .020 + V(0, 0, .015), bp + V(0, -.034, -.075), bp + V(0, -.034, -.150), bp + V(0, -.012, -.235)]), 5)
n = len(pp); t = np.linspace(0, 1, n); x = np.linspace(-1, 1, 9)
w = .066 + .034 * smoothstep(t, 0, .7)
T_ = unit(np.gradient(pp, axis=0)); N_ = unit(np.cross(T_, V(1, 0, 0))); N_ = N_ * np.sign(N_ @ V(0, -1, 0))[:, None]
drop = lambda i: np.outer(-.060 * smoothstep(t[i], .55, 1) * np.abs(x), V(0, 0, -1))      # cut to a wide point
rows = [np.concatenate([drop(i), drop(i)[::-1]]) + np.concatenate([pp[i] + np.outer(x * w[i], V(1, 0, 0)) + np.outer(.006 - .012 * x ** 2, N_[i]), pp[i] + np.outer(x[::-1] * w[i], V(1, 0, 0)) + np.outer(-.006 - .012 * x ** 2, N_[i])]) for i in range(n)]
g = outward(_kit_stitch(rows))
g.p0 = np.vstack([np.column_stack([np.concatenate([x, x[::-1]]), np.full(18, t[i]), np.zeros(18)]) for i in range(n)] + [[[0, 0, 0]], [[0, 1, 0]]])
k = smoothstep(g.p0[:, 1], .30, .65)
g.w = ('fixed', FL, np.stack([1 - k, k], 1))


def flap_paint(p, q):
    u, t = q[:, 0], q[:, 1]
    c = np.tile(rgb(HIDE2), (len(p), 1))
    wd = .066 + .034 * smoothstep(t, 0, .7)
    d = np.minimum((1 - np.abs(u)) * wd, .235 * (1 - t) + 1e-3)
    c = lay(c, TUR3, edge(.022 - d, .002)); c = lay(c, IVORY, edge(.0045 - np.abs(d - .024), .0014)); c = lay(c, IVORY, edge(.0035 - d, .0014))
    return claw_sign(c, (t - .48) * .235, u * wd, 1.0)


m.add(painted(g.surface('smooth'), flap_paint, 'cloth'))
m.add(lathe([(0, -.012), (.040, -.012), (.047, 0), (.041, .013), (.028, .019), (0, .021)], 28, 2, 180).aim(bp + bn_ * .014, bn_, (0, 0, 1)).paint(GOLD).use('metal').surface('smooth'), 'hips')
m.add(ball((.023, .023, .013), 18, 10).aim(bp + bn_ * .034, bn_).paint(TUR).tint('#d6fff6', lambda v, n_: smoothstep(n_ @ bn_, .75, 1) * .4).use('gem').surface('smooth'), 'hips')

# a rolled collar of hide, and two layers of painted hide panels over each hip
g = band(body, neck, .36, .058, .030, 40, prof=((-.5, -.3), (-.5, .30), (-.34, .80), (-.10, 1.0), (.14, 1.0), (.36, .78), (.5, .28), (.5, -.3)))
m.add(painted(g, lambda p, q: lay(ramp(q[:, 1], (-.5, SAND2), (0, SAND), (.5, SAND2)), COCOA, edge(.10 - np.abs(q[:, 1]), .02) * (np.sin(q[:, 0] * 16) > .1) * .75), 'skin'))


def panel(a0, a1, t0, t1, off, bow, sign, col, rim, bone_w=.75, cut=.26):
    """A panel of stiff hide that lies over the leg: a0..a1 degrees round it (0 = front, 90 = outside), t0..t1 along it. Its hem runs to a point."""
    na, nt_ = 15, 11
    A_, T_ = np.linspace(a0, a1, na), np.linspace(0, 1, nt_)
    u = np.linspace(-1, 1, na)
    O, I, q = [], [], []
    for t in T_:
        s_ = (t0 + (t1 - t0) * t * (1 - cut * np.abs(u) ** 1.4)) * leg.L
        c = leg.pos(s_); d_ = unit(leg._lin(leg.d, s_)); U_ = unit(leg.up - d_ * (d_ @ leg.up)[:, None]); S_ = np.cross(d_, U_)
        S_ = S_ * np.sign(S_[:, :1])
        n_ = U_ * np.cos(np.radians(A_))[:, None] + S_ * np.sin(np.radians(A_))[:, None]
        r_ = np.zeros(na)
        for _ in range(30):
            r_ = np.clip(r_ - body.big(c + n_ * r_[:, None]) * .8, 0, .3)
        r_ = np.maximum(r_, .06)
        for _ in range(4):
            r_ = np.maximum(r_, .25 * np.r_[r_[:1], r_[:-1]] + .5 * r_ + .25 * np.r_[r_[1:], r_[-1:]])
        o = c + n_ * (r_ + off + bow * t ** 1.5)[:, None]
        O.append(o); I.append(o - n_ * .013); q.append(np.stack([u, np.full(na, t), np.zeros(na)], 1))
    rows = [np.vstack([O[i], (O[i][-1:] + I[i][-1:]) / 2, I[i][::-1], (O[i][:1] + I[i][:1]) / 2]) for i in range(nt_)]
    qr = [np.vstack([q[i], q[i][-1:], q[i][::-1] - (0, 0, 1), q[i][:1]]) for i in range(nt_)]
    P = np.array([rows[0] * .5 + rows[0].mean(0) * 0 + np.roll(rows[0], 0, 0) * .5, *rows])
    k_ = rows[0].shape[0]
    v = np.vstack(rows)
    f = grid(np.array(rows), True)
    for i, flip in ((0, False), (nt_ - 1, True)):                          # close both ends between outer and inner side
        for j in range(na - 1):
            e_ = (i * k_ + j, i * k_ + j + 1, i * k_ + 2 * na - j - 1, i * k_ + 2 * na - j)
            f.append(e_ if flip else e_[::-1])
    g = outward(Geo(v, f, sharp=180))
    g.p0 = np.vstack(qr)
    k = np.clip(g.p0[:, 1], 0, 1) * bone_w
    g.w = ('fixed', ['hips', 'leg1.L'], np.stack([1 - k, k], 1))
    wd = abs(rad(a1 - a0)) * .13 / 2; ln = (t1 - t0) * leg.L

    def fn(p, q):
        u, t = q[:, 0], q[:, 1]
        d = np.minimum((1 - np.abs(u)) * wd, (1 - t) * ln * (1 - cut * np.abs(u) ** 1.4))
        c = lay(np.tile(rgb(col), (len(p), 1)), HIDE3, smoothstep(t, .35, 0) * .5)
        c = lay(c, rim, edge(.020 - d, .002)); c = lay(c, IVORY, edge(.0038 - np.abs(d - .0225), .0014))
        if sign:
            c = claw_sign(c, (t - .56) * ln * .72, u * wd * .80, 1.0)
        else:                                                             # a row of peaks above the hem
            e_ = (1 - t) * ln - .046 - .010 * zig(u * 6)
            c = lay(c, SAND, edge(.0042 - np.abs(e_), .0014)); c = lay(c, TUR, edge(.0034 - np.abs(e_ - .013), .0014))
        return np.where((q[:, 2] < -.5)[:, None], rgb(HIDE3), c)
    m.add(painted(g.surface('smooth'), fn, 'cloth'), mirror=True)


panel(50, 192, .00, .41, .012, .022, False, HIDE, TUR3, .75, .06)
panel(20, 118, -.02, .33, .026, .016, True, HIDE2, TUR3)

# ---------------------------------------------------------------- feet: claws, and the great sickle on the inner toe
claw_c = lambda p, q: ramp(q[:, 2], (0, BONE3), (.20, BONE2), (.55, BONE), (1, IVORY))
for f_ in toes:                                                            # two blunt claws in front
    e, d = f_.path[-1], unit(f_.path[-1] - f_.path[-2])
    P = [e - d * .012, e + d * .026 + V(0, 0, .010), e + d * .056 + V(0, 0, .0), e + d * .082 + V(0, 0, -.018)]
    m.add(painted(horn(P, [.021, .023, .016, .005], 14, 4), claw_c, 'bone'), 'toe.L', mirror=True)
e = V(.205, -.010, .098)                                                   # the sickle, tied to the inner side of the boot
m.add(painted(horn([e + V(.012, .030, -.012), e, e + V(-.012, -.055, .042), e + V(-.016, -.120, .040), e + V(-.014, -.165, -.010)], [.020, .029, .027, .018, .005], 16, 5), claw_c, 'bone'), 'toe.L', mirror=True)
m.add(ring(1, .24, 24, 8, sharp=180).scale(.030, .030, .034).aim(e + V(-.003, -.010, .006), unit(V(-.012, -.055, .042)), (0, 0, 1)).paint(GOLD).use('metal').surface('smooth'), 'toe.L', mirror=True)

# ---------------------------------------------------------------- the hand blades: its two sickle claws
BP = np.array([(0, .004, -.085), (0, .0, -.04), (0, 0, .045), (0, -.030, .115), (0, -.120, .195), (0, -.250, .205), (0, -.365, .130), (0, -.425, .015), (0, -.440, -.075)])
g = tube(BP[:4] + G0, [.014, .0155, .017, .021], 14, 4, sharp=180)
m.add(painted(g.surface('smooth'), lambda p, q: lay(np.tile(rgb(HIDE3), (len(p), 1)), SAND2, edge(.0035 - np.abs((p[:, 2] % .017) - .0085), .0015))), 'blade.L', mirror=True)
g = horn(BP[3:] + G0, [.040, .046, .041, .032, .021, .005], 18, 7, up=(1, 0, 0))
cx = G0[0]
g.v[:, 0] = cx + (g.v[:, 0] - cx) * .52                                    # flat like a claw, thick on its back
m.add(painted(g, lambda p, q: lay(lay(ramp(q[:, 2], (0, '#7a4a26'), (.10, BONE2), (.32, BONE), (1, IVORY)), TUR, edge(.020 - np.abs(q[:, 2] - .23), .004)), GOLD, edge(.007 - np.abs(np.abs(q[:, 2] - .23) - .032), .003)), 'bone'), 'blade.L', mirror=True)
dT = unit(BP[4] - BP[2])
m.add(ring(1, .24, 28, 10, sharp=180).scale(.027, .043, .045).aim(BP[3] + G0, dT, (0, -1, 0)).paint(GOLD).use('metal').surface('smooth'), 'blade.L', mirror=True)
m.add(ball((.021, .021, .019), 16, 10).move(*(BP[0] + G0)).paint(GOLD).use('metal').surface('smooth'), 'blade.L', mirror=True)
TIP, MID = G0 + BP[-1], G0 + BP[5]

# ---------------------------------------------------------------- feathers: fine rows along the forearms and at the end of the tail
def plume(kind):
    tip, bar, a, b = ((TUR, IVORY, HIDE3, HIDE2), (IVORY, TUR3, COCOA, HIDE), (SAND, COCOA, HIDE3, HIDE2))[kind]

    def fn(p, q):
        u, t = q[:, 0], q[:, 2]
        c = ramp(t, (0, a), (.55, b), (1, b)) * (.92 + .12 * np.sin((t - np.abs(u) * .16) * 95))[:, None]
        k = t + .08 * u ** 2
        c = lay(c, tip, edge(k - .74, .010)); c = lay(c, bar, edge(.028 - np.abs(k - .700), .008))
        return lay(c, SAND2, edge(.075 * (1.1 - t) - np.abs(u), .03) * (t < .9) * .8)
    return fn


PLU = [plume(i) for i in range(3)]


def put_feather(o, d, face, L, w, kind, bone, mirror=False, curve=.10, tk=.010):
    d, face = unit(d), unit(face)
    P = [o, o + d * L * .5 + face * L * curve * .6, o + d * L + face * L * -curve * .2]
    m.add(painted(feather(P, w, tk, face, tip=.26, root=.40, sides=8, rows=9), PLU[kind], 'cloth'), bone, mirror=mirror)


fa, fb = V(*ELB), V(*WRI)
fd = unit(fb - fa)
OUT = unit(V(.92, .08, .38) - fd * (fd @ V(.92, .08, .38)))
for row, (n, L0, wd, kd, ang, lift) in enumerate(((6, .275, .060, 0, 10, .000), (6, .190, .053, 1, 4, .010), (5, .115, .047, 2, 0, .019))):
    for i in range(n):
        u = (i + .5 * (row % 2) + .1) / n
        o = fa + (fb - fa) * (.02 + .80 * u) + OUT * (.044 - .012 * u + lift)
        d = -fd * (.80 - .10 * u) + OUT * (.42 + .10 * u + .06 * row) + V(0, 0, .16 - .52 * (1 - u) * .5)
        put_feather(o, d, np.cross(np.cross(d, OUT), d) + V(0, 0, .0), L0 * (.74 + .36 * math.sin(math.pi * (.25 + .6 * u))), wd, kd, 'fan.L', True)
eT = V(*TAIL[-1]); dT_ = unit(V(*TAIL[-1]) - V(*TAIL[-2])); uT = unit(np.cross(V(1, 0, 0), dT_)); uT = uT if uT[2] > 0 else -uT
for row, (back_, n, L0, wd, spread, kd, h_) in enumerate(((.02, 7, .33, .070, 46, 0, 0.0), (.09, 6, .25, .060, 56, 1, .012), (.16, 7, .18, .052, 66, 2, .022), (.23, 6, .13, .044, 74, 1, .028))):
    for i in range(n):
        a = rad(spread * (2 * i / (n - 1) - 1))
        d = dT_ * math.cos(a) + V(1, 0, 0) * math.sin(a) + uT * .10
        put_feather(eT - dT_ * back_ + uT * h_ + V(math.sin(a) * .016, 0, 0), d, uT, L0 * (1 - .22 * abs(math.sin(a))), wd, kd, tail[-1], False, .12)

# ---------------------------------------------------------------- the closed helmet, and over it the skull with its jaws open
hm = Body(Ell((0, -.520, 1.600), (.088, .108, .100), k=.03), Limb([(0, -.575, 1.565), (0, -.600, 1.530), (0, -.590, 1.505)], [(.060, .050), (.050, .040), (.034, .026)], k=.05, up=(0, -1, 0)),
          Limb([(0, -.45, 1.690), (0, -.59, 1.680), (0, -.638, 1.600), (0, -.632, 1.520)], [.010, .014, .014, .008], k=.018))


def helm_paint(p, q):
    x, z = np.abs(p[:, 0]), p[:, 2]
    c = lay(np.tile(rgb('#5a2c14'), (len(p), 1)), HIDE, smoothstep(z, 1.50, 1.68) * .5)
    v_ = 1.592 + .22 * x                                                    # the slit rises outwards
    c = lay(c, INK, edge(.0165 - np.abs(z - v_), .002) * edge(x - .010, .002) * edge(.074 - x, .003) * (p[:, 1] < -.52))
    c = lay(c, GOLD, edge(.0032 - np.abs(np.abs(z - v_) - .0205), .0012) * edge(x - .010, .002) * edge(.078 - x, .003) * (p[:, 1] < -.52))
    c = lay(c, GOLD, edge(.0065 - x, .0015) * (p[:, 1] < -.5))
    for i in range(3):                                                      # breath holes
        c = lay(c, INK, edge(.0042 - np.hypot((x - .020 - .008 * i), (z - 1.545 + .010 * i)) , .001) * (p[:, 1] < -.55))
    return c


m.add(painted(hm.mesh(.0140, relax=16), helm_paint, 'skin'), 'head')
for xx, r in ((.040, .0165),):
    p_, n_ = hm.cast(V(xx, -.80, 1.592 + .22 * xx), V(0, 1, 0))
    p_, n_ = p_[0], unit(n_[0])
    m.add(ball((.0072, r * 1.6, .0062), 16, 8).aim(p_ + n_ * .0005, n_, V(1, 0, .22)).paint('#ffb65a').use('glow:#ff9a3c'), 'head', mirror=True)

orbit = Ell((.116, -.612, 1.718), (.052, .064, .034), rot=(-20, -14, 14), k=.018, cut=True)
window = Ell((.088, -.752, 1.704), (.036, .044, .020), rot=(-14, 0, 12), k=.016, cut=True)
nose = Ell((.050, -.918, 1.694), (.020, .024, .012), rot=(12, 0, 14), k=.010, cut=True)
temple = Ell((.128, -.450, 1.735), (.036, .042, .034), rot=(0, 0, -12), k=.018, cut=True)
CUTS = [orbit, window, nose, temple]
sk = Body(Ell((0, -.505, 1.695), (.120, .135, .098), k=.05),
          Limb([(0, -.55, 1.722), (0, -.72, 1.700), (0, -.86, 1.676), (0, -.975, 1.654)], [(.106, .086, .054), (.080, .076, .046), (.062, .066, .038), (.050, .054, .034)], k=.06, up=(0, -.1, 1)),
          *two(Limb([(.034, -.84, 1.738), (.066, -.735, 1.757), (.108, -.625, 1.776), (.128, -.51, 1.800), (.126, -.42, 1.803), (.116, -.365, 1.800)], [.012, .021, .030, .027, .022, .017], k=.034),
               Limb([(.048, -.88, 1.654), (.084, -.75, 1.655), (.116, -.60, 1.648), (.128, -.47, 1.655), (.112, -.38, 1.690)], [(.022, .019), (.023, .021), (.024, .024), (.026, .030), (.022, .030)], k=.046)),
          Limb([(0, -.72, 1.760), (0, -.56, 1.800), (0, -.40, 1.800), (0, -.32, 1.770)], [.008, .016, .018, .010], k=.040),
          Ell((0, -.525, 1.588), (.100, .150, .112), k=.014, cut=True), *two(*CUTS))
g = sk.mesh(.0134 if not DRAFT else .015, relax=22)


def skull_paint(p, q):
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    x, y, z = a.T
    c = ramp(z, (1.62, BONE2), (1.68, BONE), (1.78, IVORY))
    c = lay(c, BONE2, smoothstep(y, -.50, -.36) * .7)
    d = np.min([f(a)[0] for f in CUTS], 0)
    # war paint: a turquoise mask that runs from the eye back over the temple, three slashes on the snout
    o_ = orbit(a)[0]
    c = lay(c, TUR, edge(.0165 - o_, .002) * (x > .03))
    c = lay(c, TUR, edge(.017 * (1 - smoothstep(y, -.52, -.37)) - np.abs(z - 1.758 - .10 * (y + .52)), .002) * (y > -.58) * (x > .05))
    for i in range(3):
        c = lay(c, TUR, edge(.0070 - np.abs(y + .870 - .034 * i - .55 * (x - .02) * 1.0), .0018) * edge(.050 - .004 * i - np.abs(x - .0), .003) * (z > 1.69) * edge(x - .004, .001))
    c = lay(c, GOLD, edge(.0048 - x, .0015) * (y > -.70) * (y < -.34) * (z > 1.74))
    return lay(c, INK, edge(.0035 - d, .002))


m.add(painted(g, skull_paint, 'bone'), 'skull')
glo = lambda p_, r, n__=(0, -1, 0): m.add(ball(r, 16, 10).rot(-22, 0, 0).move(*p_).paint(EMB).tint('#ffe2a0', lambda v, n_: smoothstep(n_ @ unit(V(.75, -.6, .1)), .55, 1)).use('glow:' + EMB), 'skull', mirror=True)
glo((.0925, -.612, 1.716), (.026, .036, .0135))
glo((.068, -.752, 1.702), (.017, .027, .0095))
JH = V(0, -.44, 1.600)
JA = lambda f, x, up_: V(x, -.44 - f * .43 * math.cos(rad(29)), 1.600 - f * .43 * math.sin(rad(29)) + up_)
jw = Body(*two(Limb([JA(-.05, .108, .010), JA(.15, .110, -.012), JA(.45, .078, -.004), JA(.75, .045, 0), JA(.98, .012, .0)], [(.013, .034), (.015, .032), (.015, .024), (.016, .021), (.018, .021)], k=.030)), Limb([JA(.86, 0, -.002), JA(1.0, 0, 0)], [(.024, .018), (.026, .018)], k=.03))
m.add(painted(jw.mesh(.0126, relax=18), lambda p, q: lay(ramp(-p[:, 1], (.42, BONE2), (.60, BONE), (.92, IVORY)), TUR, edge(.0065 - np.abs(np.abs(-p[:, 1] - .640) - .014), .002)), 'bone'), 'jaw')
for y_, x_, L, r in ((-1.045, .020, .034, .0085), (-1.005, .037, .052, .0105), (-.955, .044, .040, .0095), (-.900, .050, .056, .0110), (-.845, .058, .042, .0095), (-.790, .066, .050, .0105), (-.735, .076, .036, .0090)):
    y_ = (y_ + .60) * .865 - .60; p_ = V(x_ * 1.12, y_, 1.640 if y_ > -.95 else 1.630)
    m.add(painted(horn([p_, p_ + V(.002, -.002, -L * .55), p_ + V(-.002, .010, -L)], [r, r * .85, r * .22], 7, 2), claw_c, 'bone'), 'skull', mirror=True)
for f_, x_, L, r in ((.97, .018, .030, .008), (.86, .034, .040, .009), (.74, .047, .032, .0085), (.62, .060, .038, .009)):
    p_ = JA(f_, x_, .014)
    m.add(painted(horn([p_, p_ + V(0, -.004, L * .55), p_ + V(-.002, .004, L)], [r, r * .85, r * .22], 7, 2), claw_c, 'bone'), 'jaw', mirror=True)
m.mirror_bones()
# ================================================================ motion
LEGS = [('foot' + q, (f'leg1.{q}', f'leg2.{q}', f'foot.{q}', f'toe.{q}')) for q in 'LR'] + [('hand' + q, (f'arm1.{q}', f'arm2.{q}', f'hand.{q}')) for q in 'LR']
base = {'hips': dict(loc=(0, .02, -.055), rot=(2, 0, -6)), 'spine': (2, 0, -2), 'chest': (1, 0, -4), 'neck': (-4, 0, 6), 'head': (-3, 0, 6), 'jaw': (-9, 0, 0),
        'footL': dict(loc=(.02, -.17, 0), rot=(-4, 0, 8)), 'footR': dict(loc=(-.02, .15, 0), rot=(12, 0, -12)),
        'handL': dict(loc=(.04, -.10, .02), rot=(6, 0, 6)), 'handR': dict(loc=(-.05, .02, -.06), rot=(16, 0, -10))}
CHAINS = [(tail, 7.0, 4.0, .30), (FL, 5.0, 4.0, .4)]

# effect parts, each on its own bone; their true places are set where they are made
ROOT = lambda n, h=(0, 0, .05), par='root': m.bone(n, tuple(h), tuple(V(*h) + V(0, 0, .1)), par)
for n in (*(f'fx_cutL{i}' for i in range(3)), *(f'fx_cutR{i}' for i in range(3)), *(f'fx_leap{i}' for i in range(3)), *(f'fx_land{i}' for i in range(3)), 'fx_star', 'fx_cross', 'fx_ring', 'fx_sparkA', 'fx_sparkB',
          'fx_cageL', 'fx_cageR', 'fx_floor', 'fx_floor2', 'fx_block', 'fx_blockring', *(f'fx_mote{i}' for i in range(4)), 'fx_roar0', 'fx_roar1'):
    ROOT(n)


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
REST = {q: (V(*WRI) * (sx, 1, 1) + V(*base['hand' + q]['loc']), base['hand' + q]['rot']) for q, sx in (('L', 1), ('R', -1))}
at_ = lambda W, b, p: W[b][0] @ (np.asarray(p) - m.bones[b][0]) * W[b][2] + W[b][1]


def turn_(axis, a):
    """Euler angles of a turn by a degrees about an axis."""
    return tuple(math.degrees(q) for q in Matrix.Rotation(rad(a), 3, Vector(tuple(axis))).to_euler('XYZ'))


class Keys(dict):
    def at(s, f, **k):
        for n, x in k.items():
            s.setdefault(f, {})[n.replace('__', '.')] = x

    def body(s, f, o=(0, 0), z=0, pitch=0, roll=0, yaw=0, dy=0, spine=0, chest=0, twist=0, neck=0, head=0, jaw=0):
        """o: where he is on the ground. twist: how far the chest turns on the hips; the head looks the other way, at the rival."""
        s.at(f, hips=dict(loc=(o[0], o[1] + dy, z), rot=(pitch, roll, yaw)), spine=(spine, 0, twist * .4), chest=(chest, 0, twist * .6),
             neck=(neck, 0, -(twist + yaw) * .45), head=(head, 0, -(twist + yaw) * .45), jaw=(jaw, 0, 0))

    def foot(s, f, q, o=(0, 0), x=0, y=0, z=0, pitch=0, yaw=0):
        s.at(f, **{'foot' + q: dict(loc=(o[0] + x, o[1] + y, z), rot=(pitch, 0, yaw))})

    def feet(s, f, o=(0, 0), yaw=0):
        s.foot(f, 'L', o, yaw=yaw); s.foot(f, 'R', o, yaw=yaw)

    def hand(s, f, q, pos, rot, o=(0, 0)):
        """The wrist at a true place with a true rotation, both written for the left side."""
        sx = 1 if q == 'L' else -1
        s.at(f, **{'hand' + q: dict(loc=tuple(V(*pos) * (sx, 1, 1) + V(o[0], o[1], 0) - REST[q][0]), rot=tuple(V(rot[0], rot[1] * sx, rot[2] * sx) - V(*REST[q][1])))})

    def hands(s, f, pos, rot, o=(0, 0)):
        s.hand(f, 'L', pos, rot, o); s.hand(f, 'R', pos, rot, o)

    def home(s, f, o=(0, 0)):
        for q in 'LR':
            s.at(f, **{'hand' + q: dict(loc=(o[0], o[1], 0), rot=(0, 0, 0))})

    def tail(s, f, up_, side=0):
        for i, b in enumerate(tail):
            s.at(f, **{b: (up_ * (1 - .5 * i / NT), 0, side * (1 - .4 * i / NT))})

    def ribs(s, f, a, grow=1.0):
        """Every rib turns on its hinge along the back."""
        for i in range(NR):
            for q, sx in (('L', 1), ('R', -1)):
                s.at(f, **{f'rib{i + 1}.{q}': dict(rot=turn_(AX_, -sx * a * (1 - .07 * i)), scale=grow)})


# ================================================================ idle
IL = 80


def idle(f):
    w = 2 * math.pi * f / IL
    o = {'hips': dict(loc=(.012 * math.sin(w), 0, .012 * math.sin(2 * w)), rot=(0, 0, 1.5 * math.sin(w))), 'spine': (1.2 * math.sin(2 * w - .3), 0, 0), 'chest': (1.6 * math.sin(2 * w - .6), 0, 1.5 * math.sin(w - .3)), 'neck': (-1.6 * math.sin(2 * w - .8), 0, 3 * math.sin(w - .5)),
         'head': (-1.4 * math.sin(2 * w - 1.1), 2.5 * math.sin(w - .8), 5 * math.sin(w - .7)), 'jaw': (3 + 3 * math.sin(2 * w - .5), 0, 0),
         'handL': dict(loc=(.010 * math.sin(w), 0, .016 * math.sin(2 * w - .7)), rot=(4 * math.sin(2 * w - .9), 0, 0)), 'handR': dict(loc=(.010 * math.sin(w), 0, .016 * math.sin(2 * w - 1.0)), rot=(4 * math.sin(2 * w - 1.2), 0, 0)),
         'fan.L': (0, 0, 2 * math.sin(2 * w)), 'fan.R': (0, 0, -2 * math.sin(2 * w))}
    for i in range(NR):                                                    # the ribs breathe
        k = 1.6 + 1.6 * math.sin(2 * w - .6 - .25 * i)
        o[f'rib{i + 1}.L'] = turn_(AX_, -k); o[f'rib{i + 1}.R'] = turn_(AX_, k)
    for i, b in enumerate(tail):
        o[b] = (1.6 * math.sin(2 * w - .5 * i), 0, 5.0 * math.sin(w - .55 * i))
    return o


IDLE = mo.clip('idle', IL, {}, live=idle, loop=True)

# ================================================================ attack: three raptor leaps from side to side, the last one ends in a double cut from above
GLOW, GL2, WHITE_, DUST, RED = '#ff7a24', '#ffc75a', '#fff6dc', '#d9a874', '#d8420f'
K = Keys()
L, HITF = 90, 45
O0, O1, O2, O3 = (0, 0), (.74, -.92), (-.74, -1.80), (0, -2.34)
READYH, TUCKH = ((.42, -.18, 1.02), (24, 0, 12)), ((.46, .02, 1.28), (-14, 0, 26))
K.body(5, O0, -.20, 9, 0, 14, .03, 3, 3, 6, -8, -6, 0); K.feet(8, O0); K.hands(5, (.42, .02, .98), (34, 0, 18), O0); K.tail(5, -5)
mid = lambda a, b, t=.5: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def leap(f0, f1, a, b, h, yaw, roll, near):
    """From a to b between the frames f0 and f1; near: the foot that lands first."""
    fm = (f0 + f1) / 2
    far = 'R' if near == 'L' else 'L'
    c = mid(a, b)
    K.body(f0, mid(a, b, .12), .02, 14, roll * .5, yaw, 0, 2, 0, 0, -8, -8, 6)
    K.body(fm, c, h, 7, roll, yaw, 0, 0, -2, yaw * .2, -6, -6, 16)
    K.body(f1, mid(a, b, .97), -.04, 3, roll * .4, yaw * .7, 0, 2, 2, 0, -4, -4, 4)
    for q, y, z, p_ in ((near, -.02, .34, 14), (far, .28, .40, 46)):
        K.foot(f0, q, a, y=0, pitch=26); K.foot(fm, q, c, y=y, z=h * .8 + z * .62, pitch=p_, yaw=yaw)
    K.foot(f1 - 1, near, b, yaw=yaw * .5); K.foot(f1 + 1, far, b, yaw=yaw * .5)
    K.hands(fm, TUCKH[0], TUCKH[1], (c[0], c[1])) ; K.hands(fm + 2, V(*TUCKH[0]) + V(0, 0, h * .6), TUCKH[1], c)
    K.hands(f1 + 2, *READYH, b)
    K.tail(fm, 9, -yaw * .25); K.tail(f1 + 1, -4, yaw * .2)


leap(8, 17, O0, O1, .34, 34, 15, 'L')
K.body(19, O1, -.21, 8, -4, 4, 0, 3, 3, -6, -8, -6, 2); K.feet(21, O1, 8)
leap(21, 30, O1, O2, .40, -44, -17, 'R')
K.body(32, O2, -.24, 10, 5, -4, 0, 3, 3, 6, -9, -7, 2); K.feet(34, O2, -8); K.hands(33, (.44, .12, .92), (40, 0, 20), O2)
# the last leap: high, both blades far back over his head, and down together
c = mid(O2, O3, .55)
K.body(35, mid(O2, O3, .12), .06, -6, -4, 24, 0, -4, -8, 0, -2, -4, 10); K.body(40, c, .74, -16, 0, 12, 0, -10, -14, 0, 4, 2, 24); K.body(HITF - 2, mid(O2, O3, .92), .34, 6, 0, 2, 0, 6, 8, 0, -6, -4, 24)
K.body(HITF, O3, -.12, 20, 0, 0, 0, 13, 13, 0, -20, -14, 26); K.body(HITF + 3, O3, -.26, 21, 0, 0, 0, 14, 14, 0, -22, -15, 22); K.body(56, O3, -.24, 19, 0, 0, 0, 12, 12, 0, -20, -14, 14)
for q, y, p_ in (('L', -.02, 20), ('R', .30, 52)):
    K.foot(35, q, O2, pitch=26); K.foot(40, q, c, y=y, z=.86 if q == 'L' else .94, pitch=p_)
K.foot(HITF - 1, 'L', O3, y=-.05); K.foot(HITF + 1, 'R', O3, y=.05); K.foot(58, 'L', O3, y=-.05); K.foot(58, 'R', O3, y=.05)
K.hands(37, (.34, .02, 1.62), (-50, 0, 20), mid(O2, O3, .3)); K.hands(41, (.27, -.02, 2.52), (-88, 0, 10), c); K.hands(HITF - 2, (.25, -.42, 2.02), (-20, 0, 4), mid(O2, O3, .92))
K.hands(HITF, (.17, -.80, 1.02), (42, 0, -10), O3); K.hands(HITF + 3, (.24, -.72, .62), (74, 0, -4), O3); K.hands(56, (.27, -.68, .62), (70, 0, 0), O3)
K.tail(40, -9); K.tail(HITF + 1, 12); K.tail(56, 7)
# back home in one long backward leap
K.body(61, O3, -.27, 9, 0, 0, .04, 5, 5, 0, -9, -8, 2); K.hands(61, (.42, .0, .86), (30, 0, 16), O3)
c = mid(O3, O0)
K.body(64, mid(O3, O0, .12), .02, -2, 0, 0, 0, -2, -3, 0, 0, 0, 6); K.body(70, c, .46, -5, 0, 0, 0, -2, -3, 0, 1, 0, 8); K.body(76, mid(O3, O0, .97), -.03, 5, 0, 0, 0, 2, 2, 0, -3, -3, 0)
for q, y, p_ in (('L', -.14, -8), ('R', .06, 10)):
    K.foot(63, q, O3, y=-.05 if q == 'L' else .05); K.foot(70, q, c, y=y, z=.56 if q == 'L' else .62, pitch=p_)
K.foot(77, 'L', O0); K.foot(75, 'R', O0)
K.hands(70, (.47, -.20, 1.45), (2, 0, 26), c); K.tail(70, 8); K.tail(77, -3)
K.body(79, O0, -.13, 4, 0, 0, 0, 2, 2, 0, -4, -3, 0); K.home(80)
K.ribs(36, 0); K.ribs(41, 16); K.ribs(HITF + 1, 0)
WORLD = mo.clip('attack', L, K, hit=HITF)
print('claw lands: tips at the blow', at_(WORLD[HITF], 'blade.L', TIP).round(2), at_(WORLD[HITF], 'blade.R', TIP * (-1, 1, 1)).round(2), 'after', at_(WORLD[HITF + 3], 'blade.L', TIP).round(2))
print('  claw: lowest tip', min(float(at_(w, 'blade.' + q, TIP * (sx, 1, 1))[2]) for w in WORLD for q, sx in (('L', 1), ('R', -1))).__round__(2), 'lowest toe', min(float(at_(w, 'toe.' + q, V(sx * .30, -.18, .03))[2]) for w in WORLD for q, sx in (('L', 1), ('R', -1))).__round__(2))


def anchor(name, p):
    m.bones[name] = (V(*p), V(*p) + V(0, 0, .1), m.bones[name][2])


def flakes(pts, dirs, size, cols, al=.95):
    """Little embers: each a slim bright leaf of light, two of them crossed so that it shows from all sides. All have their own size and lean."""
    v, f, c, a = [], [], [], []
    for i, (p, d) in enumerate(zip(pts, dirs)):
        d = unit(d); e = unit(np.cross(d, (.3, .5, .81))); g_ = np.cross(d, e)
        k = size * (.55 + .75 * ((i * .618) % 1))
        for w in (e, g_):
            n = len(v)
            v += [p - d * k, p + w * k * .22, p + d * k * 1.25, p - w * k * .22, p]
            f += [(n, n + 1, n + 4), (n + 1, n + 2, n + 4), (n + 2, n + 3, n + 4), (n + 3, n, n + 4)]
            q = cols[i % len(cols)]
            c += [q] * 4 + [WHITE_]; a += [0, al * .7, .1, al * .7, al]
    return fxgeo(v, f, c, a)


def trail(names, W, bone, sx, f0, f1):
    """A band of light along the true path of a blade."""
    n_ = len(names)
    fr = np.linspace(f0, f1, 12 * n_ + 1)
    F = np.arange(f0 - 2, f1 + 3)
    E_ = [np.array([at_(W[min(max(f, 0), len(W) - 1)], bone, x * (sx, 1, 1)) for f in F]) for x in (TIP, MID)]
    pa, pb = (np.stack([pchip(F.astype(float), e[:, i], fr) for i in range(3)], 1) for e in E_)
    kk = np.linspace(0, 1, len(fr))
    for i, nm in enumerate(names):
        s_ = slice(12 * i, 12 * i + 13)
        a, b, k = pa[s_], pb[s_], kk[s_][:, None]
        P = np.stack([a + (a - b) * .10, a, a + (b - a) * (.18 + .22 * k), a + (b - a) * (.35 + .95 * k)])
        al = np.minimum(1, k[:, 0] ** .6 * 1.05)
        anchor(nm, a.mean(0))
        m.add(fxgeo(P.reshape(-1, 3), grid(P), [GLOW] * 13 + [WHITE_] * 13 + [GL2] * 13 + [RED] * 13, np.concatenate([al * .5, al, al * .8, al * 0])), nm)


CF = 40
trail([f'fx_cutL{i}' for i in range(3)], WORLD, 'blade.L', 1, CF, HITF + 2); trail([f'fx_cutR{i}' for i in range(3)], WORLD, 'blade.R', -1, CF, HITF + 2)
rnd = np.random.RandomState(4)
LEAPS = ((8, 18), (21, 31), (35, HITF - 1))
for i, (a, b) in enumerate(LEAPS):                                         # what each leap leaves in the air: three strands of ember light and sparks that fall out of them
    F = np.linspace(a, b, 9)
    C_ = np.array([at_(WORLD[int(round(f))], 'chest', V(0, -.10, 1.30)) for f in F])
    anchor(f'fx_leap{i}', C_.mean(0))
    T_ = unit(np.gradient(C_, axis=0)); S_ = unit(np.cross(T_, V(0, 0, 1)))
    for x, z, w, cc in ((.0, .06, .060, GLOW), (.16, -.12, .038, GL2), (-.16, -.16, .038, GLOW)):
        P = C_ + S_ * x + V(0, 0, z) + V(0, 0, 1) * (.05 * np.sin(np.linspace(0, 5, 9) + x * 9))[:, None]
        m.add(ribbon(P, w, (0, 0, 1) if x else S_[4], cc, WHITE_, .95, (.15, 1), 4), f'fx_leap{i}')
        m.add(ribbon(P, w * .6, S_[4] if x else (0, 0, 1), cc, WHITE_, .7, (.15, 1), 3), f'fx_leap{i}')
    t = rnd.uniform(.05, .95, 22)
    P = np.stack([np.interp(t, np.linspace(0, 1, 9), C_[:, j]) for j in range(3)], 1) + rnd.normal(0, .16, (22, 3))
    m.add(flakes(P, rnd.normal(0, .5, (22, 3)) + V(0, 0, 1), .050, (GLOW, GL2, RED)), f'fx_leap{i}')


def curls(name, c, R, n=6, col=DUST, w=.15, up=.30, turn=.8, al=.85, mid='#fbe8c8'):
    """Dust that is thrown outwards: low curling strokes on the ground, never a cloud."""
    for j in range(n):
        a = 2 * math.pi * j / n + .3 + np.linspace(0, turn, 8)
        q = R * (.45 + .75 * np.linspace(0, 1, 8) ** 1.1)
        P = np.stack([q * np.cos(a), q * np.sin(a), .02 + R * up * np.linspace(0, 1, 8) ** 2], 1) + V(*c)
        m.add(ribbon(P, R * w, (0, 0, 1), col, mid, al, (.25, 1), 3), name)


for i, o in enumerate((O1, O2, O3)):
    c = V(o[0], o[1], .03); anchor(f'fx_land{i}', c); curls(f'fx_land{i}', c, .62, 7)
BLOW = V(0, -3.42, .95)
tilt = lambda g: g.aim((0, 0, 0), (0, .45, .89), (0, -.89, .45))
for n in ('fx_star', 'fx_cross', 'fx_ring', 'fx_sparkA', 'fx_sparkB'):
    anchor(n, BLOW)
m.add(tilt(star(1.0, .17, 4, 45, '#ffffff', GL2)).move(*BLOW), 'fx_star'); m.add(tilt(star(.70, .17, 4, 0, '#ffffff', GLOW)).move(*(BLOW + V(0, .03, .02))), 'fx_star')
for sx in (1, -1):                                                         # the two cuts stand crossed in the air for a moment
    P = np.array([(sx * .85, .10, .95), (sx * .38, -.10, .36), (-sx * .14, -.10, -.26), (-sx * .62, .10, -.82)]) + BLOW
    m.add(ribbon(P, .135, (0, -1, 0), GLOW, WHITE_, 1, (.7, 1), 7), 'fx_cross')
m.add(tilt(hoop(.80, .10, GL2, WHITE_, .95, 60)).move(*BLOW), 'fx_ring')
for nm, n, R, sz in (('fx_sparkA', 26, .72, .085), ('fx_sparkB', 22, .95, .060)):
    d = unit(rnd.normal(0, 1, (n, 3)) * (1, .7, 1) + V(0, 0, .25))
    m.add(flakes(BLOW + d * (R * rnd.uniform(.45, 1, n))[:, None], d, sz, (GLOW, GL2, GLOW)), nm)
fx = []
for q in 'LR':
    for i in range(3):
        f = CF + 1.6 + 2.0 * i
        fx.append(dict(bone=f'fx_cut{q}{i}', start=f - 1, peak=f + .5, hold=HITF + 3, end=HITF + 7 + i))
for i, (a, b) in enumerate(LEAPS):
    fx.append(dict(bone=f'fx_leap{i}', start=(a + b) / 2 - 1, peak=b - 1, hold=b + 2, end=b + 11, loc=lambda f, b=b: (0, 0, .012 * max(f - b, 0))))
for i, f in enumerate((17, 30, HITF)):
    fx.append(dict(bone=f'fx_land{i}', start=f - 1, peak=f + 5, hold=f + 6, end=f + 13, scale=1 if i < 2 else 1.5, rot=lambda f_, f=f: (0, 0, 4 * (f_ - f))))
fx += [dict(bone='fx_star', start=HITF - 1.5, peak=HITF, hold=HITF + 2, end=HITF + 8, scale=1.1), dict(bone='fx_cross', start=HITF - 1, peak=HITF + 1, hold=HITF + 5, end=HITF + 11, scale=lambda f: 1.05 + .02 * max(f - HITF, 0)), dict(bone='fx_ring', start=HITF - 1, peak=HITF + 6, hold=HITF + 7, end=HITF + 13, scale=1.35),
       dict(bone='fx_sparkA', start=HITF - 1, peak=HITF + 5, hold=HITF + 6, end=HITF + 13, scale=1.3), dict(bone='fx_sparkB', start=HITF, peak=HITF + 8, hold=HITF + 9, end=HITF + 18, scale=1.35, loc=lambda f: (0, 0, .015 * (f - HITF)))]
mo.clip('attack', L, K, fx=fx, hit=HITF)

# ================================================================ defend: he crouches, his ribs swing open, and a cage of glowing bone closes before him
K = Keys()
DL, GA, GB, BK = 68, 13, 50, 29
LOWH = ((.52, -.34, .80), (30, 0, 34))
K.body(4, z=.02, pitch=-3, spine=-2, chest=-4, neck=2, head=2, jaw=4); K.ribs(5, 0); K.ribs(13, 74, 1.18); K.ribs(GB - 1, 70, 1.18); K.ribs(GB + 8, 0)
for f, y, z in ((13, 0, -.30), (26, 0, -.29), (BK + 1, .10, -.33), (37, .01, -.30), (GB, 0, -.29)):
    K.body(f, z=z, dy=y, pitch=6, spine=2, chest=-2, neck=-8, head=-6, jaw=10 if f == BK + 1 else 4)
for f, dy in ((13, 0), (26, 0), (BK + 1, .06), (GB, 0)):
    K.hands(f, V(*LOWH[0]) + V(0, dy, 0), LOWH[1])
K.foot(5, 'L'); K.foot(5, 'R'); K.foot(9, 'L', x=.05, y=.02, z=.06, pitch=12); K.foot(9, 'R', x=-.05, y=0, z=.05, pitch=12); K.foot(13, 'L', x=.11, y=.04, yaw=10); K.foot(13, 'R', x=-.12, y=-.02, yaw=-10)
K.foot(GB + 2, 'L', x=.11, y=.04, yaw=10); K.foot(GB + 2, 'R', x=-.12, y=-.02, yaw=-10); K.foot(GB + 6, 'L', x=.05, y=.02, z=.05, pitch=10); K.foot(GB + 6, 'R', x=-.05, y=0, z=.05, pitch=10); K.foot(GB + 10, 'L'); K.foot(GB + 10, 'R')
K.tail(13, 10); K.tail(GB, 9); K.body(GB + 11); K.home(GB + 11)
WD = mo.clip('defend', DL, K, guard=(GA, GB - 1))
CG = V(0, -.10, .05)                                                       # hinge line of the two halves, behind his shoulders
for q, sx in (('L', 1), ('R', -1)):
    anchor('fx_cage' + q, V(sx * .16, .16, 1.22))
    for i, (zm, ze, xm, ye) in enumerate(((1.98, 1.72, .74, -.98), (1.62, 1.36, .98, -1.20), (1.20, .98, 1.08, -1.30), (.78, .60, 1.00, -1.24), (.42, .22, .80, -1.06))):
        # five great ribs of light on each side: they leave his back where his own ribs hinge, sweep out and bend down towards each other before his chest
        P = np.array([(sx * .16, .16, 1.30 - .055 * i), (sx * xm * .62, .16, 1.30 + (zm - 1.30) * .62), (sx * xm, -.24, zm), (sx * xm * .86, ye * .66, (zm * .55 + ze * .45)), (sx * .44, ye * .95, ze + .06), (sx * .09, ye, ze - .06)])
        pp = spline(P, 5); kk = np.linspace(0, 1, len(pp))
        T_ = unit(np.gradient(pp, axis=0)); up_ = unit(V(0, 0, 1) - T_ * T_[:, 2:3]); so_ = np.cross(T_, up_)
        wd = (.024 + .032 * np.sin(np.pi * np.clip(kk * .95 + .03, 0, 1)) ** .8) * np.where(kk > .985, .45, 1)
        for S_, w_, al in ((up_, 1.0, 1), (so_, .75, .75)):
            Q = np.stack([pp + S_ * (wd * w_)[:, None] * k for k in (-1.55, -1, -.45, .45, 1, 1.55)])
            aa_ = al * (.55 + .45 * smoothstep(kk, 0, .3))
            m.add(fxgeo(Q.reshape(-1, 3), grid(Q), [GLOW] * len(pp) + [GLOW] * len(pp) + ['#fff0cc'] * 2 * len(pp) + [GLOW] * 2 * len(pp), np.concatenate([aa_ * 0, aa_ * .9, aa_, aa_, aa_ * .9, aa_ * 0])), 'fx_cage' + q)
for nm, R, w, cc in (('fx_floor', 1.05, .10, GLOW), ('fx_floor2', 1.32, .05, GL2)):
    m.add(hoop(R, w, cc, WHITE_, .9, 72).move(*P0_), nm)
BL = V(0, -1.32, 1.08)
anchor('fx_block', BL); anchor('fx_blockring', BL)
m.add(star(.74, .12, 4, 45, '#ffffff', GL2).move(*BL), 'fx_block'); m.add(star(.50, .12, 4, 0, '#ffffff', GLOW).move(*(BL + V(0, -.02, 0))), 'fx_block')
m.add(hoop(.58, .09, GL2, '#ffffff', 1, 56).rot(90, 0, 0).move(*(BL + V(0, .02, 0))), 'fx_blockring')
gate = lambda f: 78 * (1 - float(smoothstep(f, 9, 16))) + 62 * float(smoothstep(f, GB - 1, GB + 7)) + 5 * math.exp(-((f - BK - 1) / 2.2) ** 2)
throb = lambda f: 1 + .012 * math.sin(f * .6)
fx = [dict(bone='fx_cageL', start=8, peak=12, hold=GB - 1, end=GB + 6, scale=throb, rot=lambda f: (0, 0, gate(f))), dict(bone='fx_cageR', start=8, peak=12, hold=GB - 1, end=GB + 6, scale=throb, rot=lambda f: (0, 0, -gate(f))),
      dict(bone='fx_floor', start=7, peak=14, hold=GB - 3, end=GB + 4, scale=1.12), dict(bone='fx_floor2', start=10, peak=18, hold=GB - 5, end=GB + 2, scale=1.05),
      dict(bone='fx_block', start=BK - 2, peak=BK, hold=BK + 2, end=BK + 7), dict(bone='fx_blockring', start=BK - 1, peak=BK + 5, hold=BK + 6, end=BK + 12, scale=1.5), dict(bone='fx_sparkA', start=BK - 1, peak=BK + 5, hold=BK + 6, end=BK + 13, loc=tuple(BL - BLOW), scale=.8)]
mo.clip('defend', DL, K, fx=fx, guard=(GA, GB - 1))

# ================================================================ summon: the skeleton lies in pieces on the card; he rises out of them and it closes round him
SL = 76
FLAT = rotm(0, 88, 0)
PIECE = {}                                                                 # bone: (place on the ground, turn there, frames it flies)
ring_ = lambda a, r, z=.05: V(r * math.sin(rad(a)), -r * math.cos(rad(a)), z)
for i, b in enumerate(tail):
    PIECE[b] = (ring_(150 + 16 * i, .98 - .02 * i + .10 * (i % 2), .10 - .008 * i), rotm(0, 0, 40 * i - 60) @ FLAT, 16 + 1.7 * i, 29 + 1.7 * i)
for i, b in enumerate(BACK):
    PIECE[b] = (ring_(118 - 22 * i, .82 + .1 * (i % 2), .11), rotm(0, 0, 70 * i) @ rotm(0, -84, 0), 17 + 2 * i, 31 + 2 * i)
lie = np.array(Vector(tuple(AX_)).rotation_difference(Vector((0, 0, 1))).to_matrix())
for i in range(NR):
    for q, sx in (('L', 1), ('R', -1)):
        PIECE[f'rib{i + 1}.{q}'] = (ring_(sx * (34 + 27 * i), .66 + .20 * (i % 2), .035 + .02 * i), rotm(0, 0, sx * (55 * i + 20)) @ lie, 25 + 1.6 * i, 40 + 1.6 * i)
for q, sx in (('L', 1), ('R', -1)):
    PIECE['pel.' + q] = (ring_(sx * 128, .62, .07), rotm(0, sx * 70, sx * 30), 20, 35); PIECE['sca.' + q] = (ring_(sx * 78, 1.12, .06), rotm(18, 0, sx * 50), 30, 46)
    PIECE['blade.' + q] = (ring_(sx * 32, .98, .045), rotm(0, 0, sx * 38) @ rotm(0, sx * 90, 0), 34, 47)
PIECE['skull'] = (V(.10, -1.02, .165), rotm(-4, 0, -14), 41, 56)
for b, (G, Rg, f0, f1) in list(PIECE.items()):                             # each lies on the ground by its own true shape, neither sunk nor floating
    if b != 'skull':
        low = min(float((((g.v[w > .5] - m.bones[b][0]) @ Rg.T)[:, 2]).min()) for g in m.parts if not g.fx for n, w in m._weights(g).items() if n == b and (w > .5).any())
        PIECE[b] = (V(G[0], G[1], .006 - low), Rg, f0, f1)
quat = lambda R: Matrix(np.asarray(R).tolist()).to_quaternion()


def gather(f, W):
    """Each piece lies on the ground, wakes, flies in a bow round him and closes where it belongs."""
    out, N = {}, {}
    for b in mo.order:
        if b not in PIECE:
            continue
        G, Rg, f0, f1 = PIECE[b]
        R1, P1, k1 = W[b]
        e = float(smoothstep(f, f0, f1))
        if e < 1:
            u = float(smoothstep(f, f0 - 8, f0)) * .018 * math.sin(f * 2.1 + G[0] * 9)      # it trembles first
            c = V(0, 0, 0)
            turn = rotm(0, 0, (0 if b == 'skull' else 75) * math.sin(math.pi * e) * (1 if G[0] >= 0 else -1))
            P = G * (1 - e) + P1 * e
            P = turn @ (P * (1, 1, 0)) * (1 + .35 * math.sin(math.pi * e)) + V(0, 0, P[2] + (.80 if b == 'skull' else .38) * math.sin(math.pi * e) + abs(u))
            qa, qb = quat(Rg), quat(R1)
            R = np.array(qa.slerp(qb if qa.dot(qb) > 0 else -qb, e).to_matrix())
        else:
            R, P = R1, P1
        N[b] = (R, P, 1.0)
        par = m.bones[b][2]
        Rp, Pp, kp = N.get(par, W[par])
        out[b] = (Rp.T @ R, Rp.T @ (P - Pp) - (m.bones[b][0] - m.bones[par][0]), 1.0)
    a = float(smoothstep(f, SL - 16, SL))
    if a > 0:                                                              # at the end everything hangs exactly as idle begins
        for b in [*tail, *FL]:
            p = m.bones[b][2]
            q0, q1 = (quat(w[p][0].T @ w[b][0]) for w in (W, IDLE[0]))
            out[b] = (np.array(q0.slerp(q1, a).to_matrix()), np.zeros(3), 1.0)
    return out


K = Keys()
for f in (0, 14):
    K.body(f, z=-.50, dy=.10, pitch=16, spine=16, chest=20, neck=14, head=14, jaw=-20)
    K.hands(f, (.27, -.36, .44), (30, 0, -4))
K.at(0, ember=dict(scale=.80)); K.at(14, ember=dict(scale=.80)); K.at(24, ember=dict(scale=1.0)); K.at(44, ember=dict(scale=1.0))
K.body(26, z=-.24, dy=.06, pitch=6, spine=6, chest=8, neck=4, head=2, jaw=-20); K.hands(26, (.44, -.12, .84), (24, 0, 18))
K.body(38, z=.05, dy=.03, pitch=-14, spine=-8, chest=-10, neck=4, head=6, jaw=-20); K.hands(38, (.56, -.02, 1.46), (-20, 0, 40)); K.hands(48, (.55, -.04, 1.44), (-24, 0, 38))
K.body(50, z=.04, dy=.03, pitch=-14, spine=-7, chest=-9, neck=2, head=2, jaw=-14)
K.body(57, z=-.10, dy=0, pitch=2, spine=3, chest=4, neck=2, head=4, jaw=-8)
K.body(62, z=-.10, dy=-.04, pitch=4, spine=0, chest=-4, neck=-8, head=-12, jaw=22); K.body(68, z=-.07, dy=-.03, pitch=3, spine=0, chest=-3, neck=-6, head=-9, jaw=18)
K.hands(58, (.46, .02, 1.00), (22, 0, 24)); K.hands(63, (.54, -.02, 1.02), (12, 0, 40)); K.home(SL)
for q, s_ in (('L', 1), ('R', -1)):
    K.foot(0, q, x=.06 * s_, pitch=10); K.foot(24, q, x=.06 * s_, pitch=10); K.foot(38, q, x=.04 * s_); K.foot(57, q)
K.tail(38, 0); K.tail(62, 9); K.tail(68, 7)
for i in range(4):                                                         # embers that leave the bones and rise round him
    a = 2 * np.pi * (np.arange(9) + .25 * i) / 9
    P = np.stack([(.55 + .16 * i) * np.cos(a), (.55 + .16 * i) * np.sin(a), .12 + .07 * (np.arange(9) % 4)], 1)
    m.add(flakes(P, np.stack([-np.sin(a) * .5, np.cos(a) * .5, 0 * a + 1], 1), .060, (GLOW, GL2, GLOW)), f'fx_mote{i}')
for i in range(2):
    m.add(hoop(.34, .05, GL2 if i else GLOW, WHITE_, .9, 48).rot(90, 0, 0).move(*P0_), f'fx_roar{i}')
WS = mo.clip('summon', SL, K, after=gather)
mw = at_(WS[62], 'skull', V(0, -1.0, 1.60)); sd = unit(WS[62]['skull'][0] @ V(0, -1, -.15))
fx = [dict(bone='fx_floor', start=2, peak=12, hold=30, end=40, scale=lambda f: .98 + .03 * math.sin(f * .5)), dict(bone='fx_floor2', start=8, peak=18, hold=26, end=36),
      dict(bone='fx_land0', start=55, peak=61, hold=62, end=69, scale=1.25, loc=tuple(-V(O1[0], O1[1], 0)), rot=lambda f: (0, 0, 4 * (f - 55))),
      dict(bone='fx_star', start=54, peak=56, hold=57, end=62, scale=.55, loc=tuple(at_(WS[56], 'skull', V(0, -.62, 1.80)) - BLOW))]
for i in range(4):
    f0 = 6 + 7 * i
    fx.append(dict(bone=f'fx_mote{i}', start=f0, peak=f0 + 7, hold=f0 + 16, end=f0 + 26, loc=lambda f, f0=f0: (0, 0, .055 * (f - f0)), rot=lambda f, f0=f0, i=i: (0, 0, (7 if i % 2 else -7) * (f - f0)), scale=lambda f, f0=f0: 1.2 - .012 * (f - f0)))
for i in range(2):
    f0 = 60 + 4 * i
    fx.append(dict(bone=f'fx_roar{i}', start=f0, peak=f0 + 5, hold=f0 + 6, end=f0 + 10, scale=lambda f, f0=f0: .6 + .16 * (f - f0), loc=lambda f, f0=f0: tuple(mw + sd * .13 * (f - f0) - P0_), rot=(-math.degrees(math.asin(sd[2])), 0, 0)))
mo.clip('summon', SL, K, after=gather, fx=fx)
mo.again()

if '--count' in sys.argv:
    from collections import Counter
    C_ = Counter()
    for g in m.parts:
        C_[(g.mat[:9], len(g.v))] += sum(len(f) - 2 for f in g.f)
    print('\n'.join(f'{v:7d} {k}' for k, v in C_.most_common(16)))
    print(sum(C_.values()))
    sys.exit()
if __name__ == '__main__':
    m.finish(soft=1, ao=.35, ao_dist=.28, ao_tint='#5a3038', card=dict(clip='idle', frame=0, yaw=40, pitch=-3, zoom=1.28, shift=(-.048, 0)))
