"""Cornuphon, Horn of the Herd: an upright crested dinosaur, calm and broad. The long hollow crest sweeps back from his brow, rises and curls forward
over his head into an open bell: a war horn bound in turquoise and gold. He wears a woven ivory mantle and carries a hand drum and a beater.

Kit first (soft bodies, paint, motion, shapes; shared with the other dinosaurs), then skeleton, body, crest, head, mantle, drum, effects, clips.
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
m = Figure('cornuphon', 'Cornuphon, Horn of the Herd', deck='Dino', role='small', attribute='WIND', type='Dinosaur', level=4,
           atk=1700, defense=1400, accent='#3fd2c4', range='ranged',
           lore='He has never been seen to run. When he lowers his head and the horn speaks, everything behind him takes one step forward, '
                'and everything before him remembers another road.')
_BONES = m.bones
HIDE, HIDE2, HIDE3 = '#96562f', '#bd7c47', '#643318'
COCOA, SAND, SAND2 = '#43200f', '#efd2a0', '#cc9c66'
TUR, TUR2, TUR3 = '#1fa9a2', '#8cf0e2', '#0f6a70'
IVORY, IVORY2, GOLD, GOLD2, INK, EMB = '#fbeccb', '#e0c090', '#ffc548', '#c9801c', '#150e12', '#d2542a'

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .13, .72), (0, .08, .88), 'root')
m.bone('spine', (0, .08, .88), (0, .02, 1.02), 'hips')
m.bone('chest', (0, .02, 1.02), (0, -.05, 1.18), 'spine')
m.bone('neck1', (0, -.05, 1.18), (0, -.13, 1.31), 'chest')
m.bone('neck2', (0, -.13, 1.31), (0, -.23, 1.42), 'neck1')
m.bone('head', (0, -.23, 1.42), (0, -.62, 1.42), 'neck2')
m.bone('jaw', (0, -.34, 1.385), (0, -.68, 1.345), 'head')
CREST = np.array([(-.50, 1.500), (-.32, 1.560), (-.08, 1.600), (.16, 1.660), (.325, 1.780), (.330, 1.925), (.200, 2.015), (.020, 2.030), (-.150, 1.990)])
m.bone('crest1', (0, -.10, 1.58), (0, .28, 1.75), 'head')
m.bone('crest2', (0, .30, 1.76), (0, .20, 2.01), 'crest1')
m.bone('bell', (0, .05, 2.03), (0, -.15, 1.99), 'crest2')
m.chain('leg', [(.170, .11, .66), (.265, -.10, .425), (.275, .155, .205)], 'hips', '.L')
m.bone('foot.L', (.275, .155, .205), (.275, -.02, .045), 'leg2.L')
m.chain('arm', [(.225, -.05, 1.065), (.365, .05, .870), (.350, -.155, .765)], 'chest', '.L')
m.bone('hand.L', (.350, -.155, .765), (.350, -.26, .765), 'arm2.L')
EYE, ER = V(.099, -.415, 1.468), .034
ED = unit((.88, -.44, .10))
m.bone('lid.L', tuple(EYE), tuple(EYE + V(.03, 0, 0)), 'head')
m.mirror_bones()
TAIL = [(0, .30, .66), (0, .50, .55), (0, .71, .455), (0, .93, .395), (0, 1.15, .375), (0, 1.36, .395), (0, 1.56, .455)]
tail = m.chain('tail', TAIL, 'hips')

# ---------------------------------------------------------------- body: one skin
FR = (0, -1, .15)
trunk = Limb([(0, .17, .63), (0, .13, .77), (0, .06, .93), (0, -.01, 1.07), (0, -.05, 1.17)], [(.215, .19, .19), (.285, .265, .22), (.290, .265, .20), (.235, .200, .165), (.150, .125, .130)], k=.09, bones=['hips', 'spine', 'chest'], up=FR)
neck = Limb([(0, -.01, 1.10), (0, -.075, 1.245), (0, -.165, 1.365), (0, -.27, 1.440)], [(.155, .135, .150), (.118, .108, .115), (.102, .096, .100), (.098, .085, .085)], k=.08, bones=['chest', 'neck1', 'neck2', 'head'], up=(0, .6, .8))
arm = Limb([(.205, -.04, 1.090), (.265, -.01, 1.015), (.345, .035, .900), (.372, .035, .855), (.358, -.075, .800), (.350, -.165, .762)], [(.082, .092), (.080, .085), (.060, .063), (.058, .060), (.050, .052), (.038, .040)], k=.05, bones=['arm1.L', 'arm2.L', 'hand.L'], up=(0, -.5, 1), soft=.6)
leg = Limb([(.150, .12, .68), (.215, .03, .56), (.262, -.075, .445), (.268, -.060, .380), (.275, .060, .290), (.275, .150, .210)], [(.150, .195), (.145, .175), (.105, .112), (.090, .098), (.068, .076), (.052, .056)], k=.07, bones=['leg1.L', 'leg2.L', 'foot.L'], up=FR, soft=1.0)
shank = Limb([(.275, .155, .210), (.275, .125, .130), (.275, .060, .060)], [(.051, .054), (.052, .053), (.066, .054)], k=.035, bones=['foot.L'], up=FR)
toes = [Limb([(.275 + .03 * k, .045, .053), (.275 + .072 * k, -.040, .048), (.275 + .100 * k, -.110 + .022 * abs(k), .036)], [(.052, .046), (.050, .042), (.040, .034)], k=.028, bones=['foot.L']) for k in (-1, 0, 1)]
tl = Limb([(0, .16, .72), *TAIL], [(.205, .19, .19), (.185, .165, .17), (.150, .138, .142), (.118, .108, .112), (.090, .084), (.066, .062), (.047, .045), .030], k=.11, bones=['hips', *tail], up=(0, .3, .95))
# the head: a broad calm bill
skull = Ell((0, -.345, 1.462), (.103, .140, .088), k=.045, bones=['head'])
cheeks = Ell((.060, -.350, 1.412), (.056, .100, .060), k=.045, bones=['head'])
muzzle = Limb([(0, -.38, 1.462), (0, -.50, 1.440), (0, -.61, 1.410), (0, -.695, 1.388), (0, -.745, 1.372)], [(.090, .066, .058), (.074, .054, .046), (.074, .044, .038), (.082, .034, .032), (.056, .024, .026)], k=.04, bones=['head'])
brow = Limb([(.036, -.52, 1.492), (.074, -.455, 1.522), (.098, -.385, 1.526), (.090, -.300, 1.515)], [.013, .022, .024, .014], k=.026, bones=['head'])
root_ = Limb([(0, -.52, 1.468), (0, -.40, 1.515), (0, -.25, 1.545), (0, -.12, 1.560)], [(.036, .030), (.058, .052), (.066, .060), (.050, .045)], k=.045, bones=['head'])      # where the crest grows from
body = Body(trunk, neck, tl, *two(arm, leg, shank, *toes), skull, *two(cheeks), muzzle, *two(brow), root_, *two(Ell(EYE - ED * .010, ER * 1.12, k=.018, bones=['head'])))
skin = body.mesh(.0172 if not DRAFT else .026, relax=26, tau=.045, even=40)


def zig(x, n=1.0):
    return np.arcsin(np.sin(x * 2 * np.pi * n) * .96) / math.asin(.96)


def cuff(c, z, k, at, w=.034, amp=.006):
    d = np.abs(z - at)
    c = lay(c, COCOA, edge(w - d, .0025))
    c = lay(c, SAND, edge(.0040 - np.abs(d - w * .76), .002))
    return lay(c, TUR, edge(.0085 - np.abs(z - at - amp * zig(k)), .002))


def ripple(c, X, Z, on=1.0, w=.005):
    """His sign, the drum: a point, a wave ring round it, a wreath of eight strokes. X, Z in -1..1 of its field."""
    d, a = np.hypot(X, Z), np.arctan2(Z, X)
    c = lay(c, EMB, edge(.17 - d, w * 2) * on)
    c = lay(c, TUR, edge(.055 - np.abs(d - .40 - .055 * np.cos(a * 8)), w * 2) * on)
    return lay(c, HIDE, edge((.17 - np.abs(((a / (2 * np.pi) * 8) % 1) - .5) * .8) * d, w * 2) * edge(.055 - np.abs(d - .625), w * 2) * on)


def call_sign(c, dy, dz, r, on):
    d = np.hypot(dy, dz)
    c = lay(c, IVORY, edge(r - d, .0025) * on)
    c = lay(c, COCOA, edge(.0055 - np.abs(d - r * .90), .002) * on)
    return ripple(c, dy / r * .95, dz / r * .95, on * (d < r * .84), .010)


def skin_paint(p, q):
    n = len(p)
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    x, y, z = a.T
    c = np.tile(rgb(HIDE), (n, 1))
    c = lay(c, HIDE2, smoothstep(z, .5, 1.3) * .5)
    c = lay(c, HIDE3, smoothstep(-z, -.45, -.05) * .8)
    belly = lay(np.tile(rgb(SAND), (n, 1)), SAND2, smoothstep(-z, -1.1, -.55) * .6)
    tt, ta, tr = trunk.coords(p)
    lt, la, lr = tl.coords(p)
    nt, na, nr = neck.coords(p)
    d = np.stack([trunk(p)[0] - .02, neck(p)[0], tl(p)[0], arm(a)[0], leg(a)[0]])
    near = np.argmin(d, 0)
    head = (y < -.27) & (z > 1.32)
    # trunk: a sand front with pale brown bands across it, a cocoa back
    f = near == 0
    w = np.interp(z, [.55, .75, .95, 1.1, 1.2], [.09, .155, .165, .13, .09])
    c1 = lay(c, belly, edge(w - x, .004) * (y < .04))
    c1 = lay(c1, SAND2, edge(.0055 - np.abs(((z - .012 * np.cos(x * 16)) % .058) - .029), .003) * edge(w - .020 - x, .004) * (y < .04) * .8)
    bk = (180 - np.abs(ta)) * rad(1) * np.minimum(tr, .28)
    dep = (.5 + .5 * np.cos(2 * np.pi * tt * 5)) ** 2
    c1 = lay(c1, COCOA, edge(.10 + .15 * dep - bk, .004))
    c1 = lay(c1, SAND, edge(.0055 - np.abs(.10 + .15 * dep - bk + .018), .0025))
    c = np.where(f[:, None], c1, c)
    f = near == 1
    c1 = lay(c, belly, edge(np.abs(na) - 116, 1.6))
    c = np.where((f & ~head)[:, None], c1, c)
    f = near == 2                                                          # tail: cocoa saddles with turquoise lozenges
    s = lt * tl.L
    u = np.abs(la) * rad(1) * np.minimum(lr, .17)
    k = zig(s / .21)
    c1 = lay(c, COCOA, edge(.085 + .045 * k - u, .003) * (y > .22))
    c1 = lay(c1, TUR, edge(.012 + .026 * k - u, .003) * (y > .34))
    c1 = lay(c1, belly, edge((np.abs(la) - 126), 1.6))
    c = np.where(f[:, None], c1, c)
    f = near == 3
    at_, aa, ar = arm.coords(a)
    c = np.where((f & ~head)[:, None], cuff(c, at_ * arm.L, aa / 360 * 6, arm.L * .80, .026, .005), c)
    f = near == 4
    gt, ga, gr = leg.coords(a)
    c0 = c
    for i in range(3):                                                    # three leaning strokes on the front of the thigh
        u_ = np.abs(((ga + 14 + 60 * (gt - .2)) + 180) % 360 - 180) / 52
        c0 = lay(c0, COCOA if i != 1 else TUR, edge(.017 * np.sqrt(np.clip(1 - u_ ** 2, 0, 1)) - np.abs(gt - .17 - .075 * i) * leg.L - 5e-4, .0025))
    c1 = call_sign(c0, y - .035, z - .575, .112, x > .20)
    c1 = np.where(((z < .36) & (z > .175))[:, None], cuff(c1, gt * leg.L, ga / 360 * 7, leg.L * .83), c1)
    c = np.where(f[:, None], c1, c)
    c = lay(c, COCOA, edge(.125 - z, .008) * .6)
    # head
    k = lay(np.tile(rgb(HIDE), (n, 1)), HIDE2, .55 * smoothstep(z, 1.42, 1.52))
    lip = np.interp(-y, [.25, .40, .55, .70], [1.400, 1.400, 1.392, 1.368])
    k = lay(k, belly, edge(lip - .010 - z, .003))
    ey = np.linalg.norm(a - EYE, axis=1)
    k = lay(k, COCOA, edge(ER * 1.45 - ey, .0025))
    st = np.abs(z - 1.466 - .22 * (y + .415))
    k = lay(k, COCOA, edge(.017 - st, .003) * (y < -.27) * edge(y + .60, .003) * (x > .035))
    k = lay(k, TUR, edge(.0075 - st, .0022) * (y < -.29) * edge(y + .585, .003) * (x > .040))
    k = lay(k, '#e9c78f', edge(-y - .635 - .25 * x, .003))                 # the bill
    k = lay(k, COCOA, edge(.0035 - np.abs(-y - .635 - .25 * x), .0015))
    k = lay(k, INK, edge(1 - np.linalg.norm((a - (.034, -.668, 1.422)) / (.010, .020, .008), axis=1), .12))
    return np.where(head[:, None], k, c)


painted(skin, skin_paint)
m.add(skin)
for k_, f_ in enumerate(toes):                                             # broad nails, more hoof than claw
    e, d = f_.path[-1], unit((f_.path[-1] - f_.path[-2]) * (1, 1, 0))
    g = ball((.036, .046, .027), 18, 11).rot(-10, 0, 0).aim(e + d * .020 + V(0, 0, -.006), (0, 0, 1), d)
    m.add(painted(g, lambda p, q: ramp(p[:, 2], (0, '#b58a56'), (.03, '#ead0a0'), (.06, '#fff2d6')), 'bone'), 'foot.L', mirror=True)

# ---------------------------------------------------------------- small hands: fists round a shaft along Z
HS = .43
HO_ = V(.350, -.160, .763)
GR = V(-.085, -.185, 0) * HS
hp = lambda *p: tuple(HO_ + V(*p) * HS)
fing = []
for i, zz in enumerate((.090, .003, -.082)):
    r_ = (.047, .049, .045)[i]
    fing.append(Limb([hp(.005, -.10, zz * .8), hp(.025, -.225, zz), hp(-.050, -.290, zz), hp(-.150, -.255, zz * 1.02), hp(-.170, -.165, zz * 1.02)], [q * HS for q in (.052, r_, r_, r_ * .92, r_ * .74)], k=.022 * HS, bones=['hand.L']))
thumb = Limb([hp(-.01, -.03, .06), hp(-.075, -.045, .125), hp(-.155, -.105, .150), hp(-.165, -.195, .150)], [q * HS for q in (.055, .048, .044, .034)], k=.03 * HS, bones=['hand.L'])
hand = Body(Limb([hp(.0, .06, 0), hp(.0, -.04, 0), hp(.01, -.14, 0)], [(.086 * HS, .092 * HS), (.080 * HS, .100 * HS), (.062 * HS, .120 * HS)], k=.05 * HS, bones=['hand.L']), *fing, thumb)
m.add(painted(hand.mesh(.0125, relax=16), lambda p, q: lay(np.tile(rgb(HIDE), (len(p), 1)), HIDE3, .75 * np.ones(len(p)))), mirror=True)

# ---------------------------------------------------------------- the crest: a hollow horn that ends in an open bell over his head
CP = spline(np.column_stack([0 * CREST[:, 0], CREST]), 14)
cd = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(CP, axis=0), axis=1))]); cs = cd / cd[-1]
crad = lambda s: pchip(np.array([0, .10, .30, .55, .72, .84, .93, 1.0]), np.array([.030, .056, .066, .074, .079, .091, .118, .170]), s)
NS = 40
so = np.concatenate([np.linspace(0, .80, 24), np.linspace(.83, 1, 13)])
rows, Q = [], []
an = np.linspace(0, 2 * np.pi, NS, endpoint=False)


def crest_ring(s, r):
    c = np.array([np.interp(s, cs, CP[:, i]) for i in range(3)])
    T = unit(np.array([np.interp(min(s + .01, 1), cs, CP[:, i]) - np.interp(min(s + .01, 1) - .02, cs, CP[:, i]) for i in range(3)]))
    S = V(1, 0, 0); U_ = np.cross(T, S)
    return c, T, S, U_, c + r * (np.outer(np.cos(an) * (.92 if s < .7 else .92 + .08 * smoothstep(s, .7, .95)), S) + np.outer(np.sin(an), U_))


for s in so:
    rows.append(crest_ring(s, float(crad(s)))[4]); Q.append(np.column_stack([np.full(NS, s), an, np.ones(NS)]))
c1_, T1, *_ = crest_ring(1.0, .1)
for ds, k in ((.010, 1.015), (.016, .985), (.010, .945)):                 # the rolled lip
    rows.append(crest_ring(1.0, float(crad(1.0)) * k)[4] + T1 * ds); Q.append(np.column_stack([np.full(NS, 1.01), an, np.ones(NS)]))
for s in (.985, .96, .93, .90, .86, .82):                                  # and back inside
    rows.append(crest_ring(s, float(crad(s)) - .014)[4]); Q.append(np.column_stack([np.full(NS, s), an, -np.ones(NS)]))
P = np.array(rows)
v = np.vstack([P.reshape(-1, 3), P[0].mean(0)[None], P[-1].mean(0)[None]])
nr_ = len(rows)
f = grid(P, True) + [(nr_ * NS, (j + 1) % NS, j) for j in range(NS)] + [(nr_ * NS + 1, (nr_ - 1) * NS + j, (nr_ - 1) * NS + (j + 1) % NS) for j in range(NS)]
g = outward(Geo(v, f, sharp=180, mat='bone'))
g.p0 = np.vstack(Q + [[[0, 0, 1]], [[.80, 0, -1]]])
round_ = lambda s, a, o: np.stack([np.cos(a) * np.where(o >= 0, 1, .5), s, np.sin(a) * np.where(o >= 0, 1, .5)], 1)      # own coordinates without a seam
flat_ = lambda q: (q[:, 1], np.arctan2(q[:, 2], q[:, 0]), np.where(np.hypot(q[:, 0], q[:, 2]) > .75, 1, -1))


def crest_paint(p, q):
    s, a, o = flat_(q)
    c = ramp(s, (0, HIDE), (.16, '#a8683a'), (.40, '#d9ae72'), (.70, '#f3dcab'), (1, IVORY))
    c = lay(c, HIDE3, smoothstep(np.sin(a), .2, 1.0) * smoothstep(s, .75, .2) * .55)                          # darker along its back
    L_ = s * cd[-1]
    for at, w in ((.235, .030), (.52, .036), (.80, .034)):                                                   # wound bands of turquoise between gold
        d = np.abs(L_ - at * cd[-1])
        c = lay(c, TUR, edge(w - d, .002))
        c = lay(c, TUR3, edge(.0030 - np.abs(((L_ - at * cd[-1] + a / (2 * np.pi) * .015) % .015) - .0075), .0012) * edge(w - .004 - d, .002))
    for at in (.375, .665):                                                                                  # painted rows of peaks
        k = L_ - at * cd[-1]
        c = lay(c, COCOA, edge(.0052 - np.abs(np.abs(k) - .034), .0018))
        c = lay(c, EMB, edge(.026 * (1 - np.abs(((a / (2 * np.pi) * 7) % 1) - .5) * 2) - np.abs(k + .0), .0022))
    k = L_ - .905 * cd[-1]
    c = lay(c, COCOA, edge(.0050 - np.abs(k - .016 * zig(a / (2 * np.pi) * 9)), .0018))
    c = lay(c, GOLD, edge(s - .968, .004))
    ins = ramp(s, (.80, '#fff3c4'), (.88, '#ffd257'), (.93, TUR2), (.985, TUR))
    return np.where((o < 0)[:, None], ins, c)


s_ = g.p0[:, 0].copy()
g.p0 = round_(*g.p0.T)
wh = 1 - smoothstep(s_, .20, .42); w1 = smoothstep(s_, .20, .42) * (1 - smoothstep(s_, .50, .66)); w2 = smoothstep(s_, .50, .66) * (1 - smoothstep(s_, .76, .90)); wb = smoothstep(s_, .76, .90)
g.w = ('fixed', ['head', 'crest1', 'crest2', 'bell'], np.stack([wh, w1, w2, wb], 1))
m.add(painted(g.surface('smooth'), crest_paint, 'bone'))
c, T, *_ = crest_ring(.835, .05)
m.add(ball((.070, .070, .012), 26, 8).aim(c, T).paint('#ffe08a').use('glow:#ffd257'), 'bell')                 # light deep in the bell
for s, bn in ((.185, 'head'), (.283, 'crest1'), (.470, 'crest1'), (.570, 'crest2'), (.752, 'crest2'), (.850, 'bell')):      # rolled gold on both sides of each band
    c, T, *_ = crest_ring(s, .05)
    r = float(crad(s))
    m.add(ring(1, .20, 32, 9, sharp=180).scale(r * .96 + .002, r + .002, .062 * 1.0).aim(c, T, (0, 1, .3) if abs(T[1]) < .8 else (0, 0, 1)).paint(GOLD).use('metal').surface('smooth'), bn)
c, T, *_ = crest_ring(.055, .05)
JP, JN = body.cast(V(0, -.505, 1.70), V(0, 0, -1)); JP, JN = JP[0], unit(JN[0] + V(0, -.5, 0))
m.add(ball((.021, .027, .014), 24, 12).aim(JP + JN * .008, JN, (0, -1, 0)).paint(TUR).tint('#d6fff6', lambda v, n: smoothstep(n @ JN, .75, 1) * .4).use('gem').surface('smooth'), 'head')
m.add(ring(1, .22, 28, 8, sharp=180).scale(.022, .028, .026).aim(JP + JN * .007, JN, (0, -1, 0)).paint(GOLD).use('metal').surface('smooth'), 'head')

# ---------------------------------------------------------------- head
jaw = Body(Limb([(0, -.33, 1.378), (0, -.46, 1.374), (0, -.59, 1.360), (0, -.690, 1.342), (0, -.722, 1.338)], [(.072, .010, .032), (.062, .011, .026), (.064, .010, .022), (.068, .010, .018), (.044, .008, .014)], k=.02, bones=['jaw']))
m.add(painted(jaw.mesh(.0125), lambda p, q: lay(lay(np.tile(rgb(SAND), (len(p), 1)), SAND2, smoothstep(-p[:, 2], -1.36, -1.32)), '#7d2420', edge(p[:, 2] - np.interp(-p[:, 1], [.33, .46, .59, .72], [1.386, 1.383, 1.368, 1.344]), .002))))


def eye_paint(p, q):
    d = unit(q)
    a = np.degrees(np.arccos(np.clip(-d[:, 1], -1, 1)))
    x, z = d[:, 0], d[:, 2]
    c = np.tile(rgb('#24110a'), (len(p), 1))
    c = lay(c, ramp((z + .7) / 1.4, (0, '#ffe38c'), (.5, '#f2a024'), (1, '#a35410')), edge((60 - a) * rad(1) * ER, .0012))
    c = lay(c, INK, edge(1 - np.hypot(x / .44, z / .24), .05))                                               # a level pupil, calm as a goat's
    return lay(c, '#ffffff', edge(1 - np.hypot(x + .26, z - .28) / .11, .06))


SX = unit(np.cross((0, 0, 1), ED))
EU = np.cross(ED, SX)
eb = ball(ER, 28, 18)
eb.v = eb.v[:, [0, 2, 1]] * (1, -1, 1)
eb.p0 = eb.v.copy()
m.add(painted(eb, eye_paint, 'gem').aim(EYE, EU, ED), 'head', mirror=True)


def lid(R, a0, a1, col, tilt, thick=.005):
    b = np.radians(np.linspace(-86, 86, 23))
    s_ = 1 if a1 > a0 else -1
    rows = []
    for al, r in [(a0 + 6 * s_, R - .0008), (a0 + s_, R - .0004), (a0 - s_, R + thick * .45), (a0 + 1.5 * s_, R + thick * .9), (a0 + 7 * s_, R + thick), *[(x, R + thick) for x in np.linspace(a0 + 18 * s_, a1, 10)]]:
        al = math.radians(al)
        rows.append(np.stack([np.sin(b) * r, -np.cos(b) * math.cos(al) * r, np.cos(b) * math.sin(al) * r], 1))
    P = np.array(rows)
    g = Geo(P.reshape(-1, 3), grid(P), sharp=180)
    if (g.normals() * g.v).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col).rot(0, tilt, 0).surface('smooth').aim(EYE, EU, ED)


m.add(lid(ER * 1.03, 25, 176, HIDE3, 19), 'lid.L', mirror=True)
m.add(lid(ER * 1.02, -28, -176, HIDE3, 4, .004), 'head', mirror=True)

# ---------------------------------------------------------------- the mantle: woven, open to the arms, longest behind
MB = Body(trunk, neck, *two(Ell((.222, -.035, 1.065), (.122, .128, .108), k=.06, bones=['chest'])))
NA, NM = 126, 22
aa = np.linspace(0, 2 * np.pi, NA, endpoint=False)
fw, sd = np.cos(aa), np.abs(np.sin(aa))                                    # 1 in front, -1 behind
hemz = .905 + .055 * smoothstep(sd, .55, 1) - .215 * smoothstep(-fw, .05, .95) - .060 * smoothstep(fw, .70, 1)
t_ = np.linspace(0, 1, NM)
rowsO, rowsI = [], []
rad_ = np.zeros(NA)
for t in t_:
    z = 1.275 + (hemz - 1.275) * t
    yc = np.interp(z, [.6, .93, 1.07, 1.17, 1.28], [.17, .06, -.01, -.05, -.09])
    d = np.stack([np.sin(aa), -np.cos(aa), 0 * aa], 1)
    c = np.stack([0 * aa, yc, z], 1)
    p, n = MB.cast(c + d * .75, -d)
    r = ((p - c) * d).sum(1)
    rad_ = np.maximum(r + .016 + .010 * t, rad_ + .001)                    # cloth hangs from the widest place, it does not follow the body back in
    for _ in range(3):
        rad_ = np.maximum(.25 * np.roll(rad_, 1) + .5 * rad_ + .25 * np.roll(rad_, -1), r + .014)
    fold = .017 * np.cos(aa * 11 + .6) * smoothstep(t, .35, 1) + .030 * smoothstep(t, .55, 1) ** 2
    rowsO.append(c + d * (rad_ + fold)[:, None])
    rowsI.append(c + d * (rad_ + fold - .011)[:, None])
lip = rowsO[-1] * .5 + rowsI[-1] * .5 - V(0, 0, .007)
P = np.array(rowsO + [lip] + rowsI[::-1])
g = outward(Geo(P.reshape(-1, 3), grid(P, True), sharp=180, mat='cloth'))
tq = np.concatenate([t_, [1.0], t_[::-1]]); oq = np.concatenate([np.ones(NM), [1], -np.ones(NM)])
g.p0 = np.stack([np.tile(aa, len(tq)), np.repeat(tq, NA), np.repeat(oq, NA)], 1)
MT = m.chain('mant', [(0, .16, 1.12), (0, .24, .92), (0, .30, .70)], 'chest')


def mantle_w(a, t):
    bk = smoothstep(-np.cos(a), .15, .80)
    sdw = smoothstep(np.abs(np.sin(a)), .60, .95) * smoothstep(t, .25, .80) * .55
    nk = (1 - smoothstep(t, .02, .28)) * .75
    b1 = bk * smoothstep(t, .22, .55) * (1 - smoothstep(t, .60, .92)); b2 = bk * smoothstep(t, .60, .92)
    L = sdw * (np.sin(a) > 0) * (1 - bk); R = sdw * (np.sin(a) < 0) * (1 - bk)
    ch = np.clip(1 - nk - b1 - b2 - L - R, 0, 1)
    W = np.stack([nk, ch, b1, b2, L, R], 1)
    return ('fixed', ['neck1', 'chest', *MT, 'arm1.L', 'arm1.R'], W / W.sum(1, keepdims=True))


def mantle_paint(p, q):
    """Ivory wool with woven bands: peaks in chestnut, a turquoise band with diamonds, a gold hem."""
    t, a, o = flat_(q)
    k = a / (2 * np.pi)
    c = ramp(t, (0, '#f7e6c2'), (1, IVORY))
    c = lay(c, IVORY2, edge(.10 - np.abs(((t * 26) % 1) - .5), .05) * .30)                                    # the weave
    c = lay(c, HIDE, edge(.050 - np.abs(t - .235 - .032 * zig(k * 18)), .006))                              # peaks round the shoulders
    c = lay(c, EMB, edge(.013 - np.abs(t - .335 - .032 * zig(k * 18)), .004))
    band_ = np.abs(t - .640)
    c = lay(c, TUR3, edge(.125 - band_, .006))
    c = lay(c, GOLD, edge(.011 - np.abs(band_ - .140), .004))
    u = np.abs(((k * 14) % 1) - .5) * 2
    dia = 1 - (u + band_ / .105)
    c = lay(c, IVORY, edge(dia, .04)); c = lay(c, EMB, edge(dia - .30, .04)); c = lay(c, IVORY, edge(dia - .66, .04))
    c = lay(c, HIDE3, edge(.020 - np.abs(t - .855), .005))
    c = lay(c, HIDE3, edge(t - .925, .005)); c = lay(c, GOLD, edge(t - .962, .005))
    return np.where((o > 0)[:, None], c, rgb('#ecd4a6'))


g.w = mantle_w(g.p0[:, 0], g.p0[:, 1])
g.p0 = round_(g.p0[:, 1], g.p0[:, 0], g.p0[:, 2])
m.add(painted(g.surface('smooth'), mantle_paint, 'cloth'))
hem_ = rowsO[-1]
for j in range(0, NA, 3):                                                  # tassels
    o = hem_[j] * .6 + rowsI[-1][j] * .4
    d = V(math.sin(aa[j]), -math.cos(aa[j]), 0)
    g = tube([o + V(0, 0, .004), o + d * .006 - V(0, 0, .022), o + d * .006 - V(0, 0, .050)], [.0068, .0118, .0050], 8, 3, sharp=180)
    g.paint(SAND).tint(EMB, smoothstep(g.v[:, 2], o[2] - .020, o[2] - .016))
    g.w = mantle_w(np.full(len(g.v), aa[j]), np.ones(len(g.v)))
    m.add(g.use('cloth').surface('smooth'))
col_ = np.array(rowsO[0])                                                  # a rolled collar with gold beads
g = tube(np.vstack([col_[::3], col_[:1]]), .021, 12, 3, cap='none', sharp=180).paint(TUR3)
an_ = np.arctan2(g.v[:, 0], -(g.v[:, 1] + .09))
g.tint(TUR, .5 + .5 * np.sin(an_ * 24))
g.w = mantle_w(an_ % (2 * np.pi), np.zeros(len(g.v)))
m.add(g.use('cloth').surface('smooth'))
bp, bn_ = MB.cast(V(0, -.75, 1.135), V(0, 1, 0)); bp, bn_ = bp[0] + V(0, -.036, 0), unit(bn_[0] + V(0, 0, .1))
m.add(lathe([(0, -.012), (.050, -.012), (.057, 0), (.050, .015), (.036, .023), (0, .026)], 30, 2, 180).aim(bp, bn_, (0, 0, 1)).paint(GOLD).use('metal').surface('smooth'), 'chest')      # the clasp
m.add(ball((.029, .029, .017), 22, 11).aim(bp + bn_ * .024, bn_).paint(TUR).tint('#d6fff6', lambda v, n: smoothstep(n @ bn_, .75, 1) * .4).use('gem').surface('smooth'), 'chest')

# ---------------------------------------------------------------- the drum: a round frame on a handle. Handle along Z, its face looks forward
DO = V(.62, -.55, .80)
m.bone('drum', tuple(DO), tuple(DO + V(0, 0, .2)), 'root')
DC, DR = DO + V(0, 0, .335), .232
g = tube([DO + V(0, 0, z) for z in (-.105, -.05, .0, .05, .115)], [.021, .018, .019, .018, .023], 14, 5, sharp=180)
m.add(painted(g.surface('smooth'), lambda p, q: lay(np.tile(rgb(HIDE3), (len(p), 1)), EMB, edge(.004 - np.abs(((p[:, 2] + np.arctan2(p[:, 1] - DO[1], p[:, 0] - DO[0]) / (2 * np.pi) * .018) % .018) - .009), .0015) * (np.abs(p[:, 2] - DO[2]) < .06)), 'skin'), 'drum')
m.add(ball((.029, .029, .026), 16, 10).move(*(DO + V(0, 0, -.118))).paint(GOLD).use('metal').surface('smooth'), 'drum')
prof = [(0, .062), (DR * .45, .0605), (DR * .80, .057), (DR * .93, .053), (DR * .985, .046), (DR * 1.015, .034), (DR * 1.035, .0), (DR * 1.015, -.034), (DR * .985, -.046), (DR * .93, -.053), (DR * .80, -.057), (DR * .45, -.0605), (0, -.062)]
g = lathe(prof, 56, 2, 180)
g.p0 = g.v.copy()


def drum_paint(p, q):
    x, y, z = q.T
    r, a = np.hypot(x, y) / DR, np.arctan2(y, x)
    side = r > .955
    c = ramp(r, (0, '#fff6de'), (.8, '#f2dcae'), (1, '#d9b27c'))
    c = lay(c, COCOA, edge(.012 - np.abs(r - .84), .005))
    c = lay(c, EMB, edge((.20 - np.abs(((a / (2 * np.pi) * 16) % 1) - .5) * .9) * .5, .02) * edge(r - .72, .006) * edge(.815 - r, .006))
    c = lay(c, COCOA, edge(.010 - np.abs(r - .69), .005))
    c = ripple(c, x / DR / .98, y / DR / .98, (r < .66) * 1.0, .004)
    s = np.tile(rgb(HIDE3), (len(p), 1))
    s = lay(s, TUR, edge(.0105 - np.abs(z - .012 * zig(a / (2 * np.pi) * 18)), .002))
    return np.where(side[:, None], s, c)


m.add(painted(g.aim(DC, (0, -1, 0), (0, 0, 1)).surface('smooth'), drum_paint, 'skin'), 'drum')
for yy in (-.040, .040):
    m.add(ring(DR * 1.018, .0105, 56, 9, sharp=180).aim(DC + V(0, yy, 0), (0, 1, 0)).paint(GOLD).use('metal').surface('smooth'), 'drum')
for q_ in (1, -1):                                                         # two pairs of long beads that swing at its sides
    a_ = rad(-52 * q_ - 90)
    o = DC + V(math.cos(a_) * DR * 1.05, 0, math.sin(a_) * DR * 1.05)
    n_ = m.bone('bead' + ('L' if q_ > 0 else 'R'), tuple(o), tuple(o - V(0, 0, .16)), 'drum')
    m.add(tube([o + V(0, 0, .01), o - V(0, 0, .06)], .0055, 8, 2, sharp=180).paint(COCOA).use('skin').surface('smooth'), n_)
    for z, r, cc, mt in ((-.050, .017, GOLD, 'metal'), (-.082, .022, TUR, 'bone'), (-.112, .015, GOLD, 'metal')):
        m.add(ball((r, r, r * .85), 14, 9).move(*(o + V(0, 0, z))).paint(cc).use(mt).surface('smooth'), n_)
    m.add(tube([o - V(0, 0, .118), o - V(0, 0, .150), o - V(0, 0, .185)], [.007, .014, .005], 9, 3, sharp=180).paint(IVORY).use('cloth').surface('smooth'), n_)

# the beater
BO = V(-.62, -.55, .80)
m.bone('beat', tuple(BO), tuple(BO + V(0, 0, .2)), 'root')
m.add(tube([BO + V(0, 0, z) for z in (-.09, 0, .15, .265)], [.0145, .0130, .0115, .0120], 12, 4, sharp=180).paint(HIDE3).use('skin').surface('smooth'), 'beat')
m.add(painted(ball((.050, .050, .058), 26, 16).move(*(BO + V(0, 0, .300))).surface('smooth'), lambda p, q: lay(np.tile(rgb(IVORY), (len(p), 1)), IVORY2, edge(.10 - np.abs(((p[:, 2] * 60 + np.arctan2(p[:, 1] - BO[1], p[:, 0] - BO[0]) / (2 * np.pi)) % 1) - .5), .05) * .7), 'cloth'), 'beat')
for z, r in ((.245, .021), (-.095, .021)):
    m.add(ball((r, r, r * .7), 16, 9).move(*(BO + V(0, 0, z))).paint(GOLD).use('metal').surface('smooth'), 'beat')

# two streamers of turquoise cloth, tied to the crest: the wind of his own voice moves them
STREAM = []
for q_ in (1, -1):
    c, T, *_ = crest_ring(.470, .05)
    o = c + V(q_ * .070, .02, -.01)
    path = np.array([o, o + V(q_ * .035, .10, -.045), o + V(q_ * .055, .21, -.150), o + V(q_ * .060, .29, -.290), o + V(q_ * .075, .38, -.420)])
    C = m.chain('streamL' if q_ > 0 else 'streamR', path[[0, 1, 2, 4]], 'crest1')
    STREAM.append(C)
    pp = spline(path, 6)
    n = len(pp); t = np.linspace(0, 1, n)
    T_ = unit(np.gradient(pp, axis=0)); S_ = unit(np.cross(T_, V(q_, .15, .25))); N_ = np.cross(S_, T_)
    w = .030 * (.55 + .75 * smoothstep(t, 0, .5)) * np.where(t > .97, .55, 1)
    x = np.linspace(-1, 1, 7)
    rows = [np.concatenate([pp[i] + np.outer(x * w[i], S_[i]) + np.outer(.0045 + .006 * (1 - x ** 2), N_[i]), pp[i] + np.outer(x[::-1] * w[i], S_[i]) - np.outer(.0045 - .006 * (1 - x ** 2), N_[i])]) for i in range(n)]
    g = _kit_stitch(rows)
    g.p0 = np.vstack([np.column_stack([np.concatenate([x, x[::-1]]), np.full(14, t[i]), 0 * np.zeros(14)]) for i in range(n)] + [[[0, 0, 0]], [[0, 1, 0]]])
    f_ = np.clip(g.p0[:, 1], 0, 1)
    a1, a2 = smoothstep(f_, .16, .34), smoothstep(f_, .42, .62)
    g.w = ('fixed', C, np.stack([1 - a1, a1 * (1 - a2), a1 * a2], 1))
    m.add(painted(g.surface('smooth'), lambda p, q: lay(lay(lay(np.tile(rgb(TUR), (len(p), 1)), IVORY, edge(.030 - np.abs(q[:, 1] - .72 - .02 * zig(q[:, 0] * .5)), .006)), GOLD, edge(np.abs(q[:, 0]) - .80, .05)), EMB, edge(q[:, 1] - .86, .006)), 'cloth'))

# ================================================================ motion: the left hand holds the drum, the right one the beater
LEGS = [('L', ('leg1.L', 'leg2.L', 'foot.L')), ('R', ('leg1.R', 'leg2.R', 'foot.R'))]
HOLD = {'L': 'drum', 'R': 'beat'}


class War(Motion):
    slack = 0.0

    def solve(s, c):
        L, W = super().solve(c)
        B = s.m.bones
        for q, sx in (('L', 1), ('R', -1)):
            up, lo, ha = (f'{n}.{q}' for n in ('arm1', 'arm2', 'hand'))
            Ra, G, _ = W[HOLD[q]]
            axis = Ra @ V(0, 0, 1)
            S, Rc = W[up][1], W['chest'][0]
            fw = G - (S + Rc @ V(sx * .14, .10, -.19))
            fw = unit(fw - axis * (fw @ axis))
            r1 = np.stack([fw, axis, np.cross(fw, axis)], 1)
            r0 = np.stack([V(0, -1, 0), V(0, 0, 1), np.cross(V(0, -1, 0), V(0, 0, 1))], 1)
            Rh = r1 @ r0.T
            T = G - Rh @ (GR * (sx, 1, 1))
            P, K, E = B[up][0], B[lo][0], B[ha][0]
            a, b = np.linalg.norm(K - P), np.linalg.norm(E - K)
            d = T - S
            D = np.clip(np.linalg.norm(d), abs(a - b) + 1e-3, (a + b) * .9985)
            War.slack = max(War.slack, abs(np.linalg.norm(d) - D))
            u = unit(d)
            pole = Rc @ unit(V(sx * .60, .50, -.65))
            pole = unit(pole - u * (u @ pole))
            x = (a * a + D * D - b * b) / (2 * D)
            K2, E2 = S + u * x + pole * math.sqrt(max(a * a - x * x, 0)), S + u * D
            nr = np.cross(K - P, E - K); n2 = np.cross(K2 - S, E2 - K2)
            W1 = frame_of(K2 - S, n2) @ frame_of(K - P, nr).T
            W2 = frame_of(E2 - K2, n2) @ frame_of(E - K, nr).T
            pr = Rc
            for n, R in ((up, W1), (lo, W2), (ha, Rh)):
                L[n] = (pr.T @ R, L[n][1], L[n][2]); pr = R
            W = s.fk(L)
        return L, W


def aim_(d):
    """Rotation (degrees) that points a stick (along Z at rest) to d."""
    return tuple(math.degrees(q) for q in Vector((0, 0, 1)).rotation_difference(Vector(unit(d))).to_euler('XYZ'))


DR0, BT0 = ((.440, -.385, .800), (-4, 16, 12)), ((-.340, -.430, .900), aim_((-.10, -.72, .66)))
at0 = lambda o, x: dict(loc=tuple(V(*x[0]) - o), rot=x[1])
base = {'hips': dict(loc=(0, 0, -.015), rot=(3, 0, -5)), 'spine': (2, 0, -2), 'chest': (1, 0, -2), 'neck1': (-3, 0, 4), 'neck2': (1, 0, 4), 'head': (3, 0, 4), 'jaw': (0, 0, 0),
        'footL': dict(loc=(.02, -.07, 0), rot=(0, 0, 12)), 'footR': dict(loc=(-.03, .07, 0), rot=(0, 0, -22)), 'drum': at0(DO, DR0), 'beat': at0(BO, BT0)}
CHAINS = [(tail, 8.0, 4.5, .35), (MT, 5.0, 4.0, .5), (STREAM[0], 5.0, 3.6, .8), (STREAM[1], 5.0, 3.6, .8), (['beadL'], 5.0, 5.0, .5), (['beadR'], 5.0, 5.0, .5)]
mo = War(m, base, legs=[('foot' + n, b) for n, b in LEGS], chains=CHAINS)

# ================================================================ effects
GLOW, WHITE_, DUST, GL2 = '#38d8c8', '#f2fffb', '#dcae78', '#ffc545'
ROOT = lambda n, h, par='root': m.bone(n, tuple(h), tuple(V(*h) + V(0, 0, .1)), par)
RN, DN = 6, 4
for n in (*(f'fx_ring{i}' for i in range(RN)), *(f'fx_dust{i}' for i in range(DN)), *(f'fx_beat{i}' for i in range(3)), 'fx_in', 'fx_in2', 'fx_star', 'fx_hit1', 'fx_hit2', 'fx_swirl', 'fx_floor', 'fx_floor2', 'fx_crown', 'fx_wall', 'fx_lines', 'fx_block', 'fx_blockring'):
    ROOT(n, (0, 0, .05))
mo = War(m, base, legs=[('foot' + n, b) for n, b in LEGS], chains=CHAINS)
P0_ = V(0, 0, .05)


class Keys(dict):
    def at(s, f, **k):
        for n, x in k.items():
            s.setdefault(f, {})[n.replace('__', '.')] = x

    def body(s, f, x=0, y=0, z=0, pitch=0, roll=0, yaw=0, spine=0, chest=0, neck=0, head=0, jaw=0, turn=0):
        """turn: how far chest and head look round, on top of the hips."""
        s.at(f, hips=dict(loc=(x, y, z), rot=(pitch, roll, yaw)), spine=(spine, 0, turn * .4), chest=(chest, 0, turn * .6), neck1=(neck * .5, 0, -turn * .35), neck2=(neck * .5, 0, -turn * .35), head=(head, 0, -turn * .3), jaw=(jaw, 0, 0))

    def prop(s, f, n, pos, rot):
        o, b = dict(drum=(DO, DR0), beat=(BO, BT0))[n]
        s.at(f, **{n: dict(loc=tuple(V(*pos) - V(*b[0])), rot=tuple(V(*rot) - V(*b[1])))})

    def rest(s, f):
        s.prop(f, 'drum', *DR0); s.prop(f, 'beat', *BT0)

    def foot(s, f, leg, x=0, y=0, z=0, pitch=0, yaw=0):
        s.at(f, **{'foot' + leg: dict(loc=(x, y, z), rot=(pitch, 0, yaw))})

    def step(s, f0, f1, leg, a, b, h=.10):
        s.foot(f0, leg, *a); s.foot((f0 + f1) / 2, leg, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h, 22); s.foot(f1, leg, *b)

    def tail(s, f, *a, z=()):
        z = tuple(z) + (0,) * 6
        for i, (b, x) in enumerate(zip(tail, a)):
            s.at(f, **{b: (x, 0, z[i])})

    def bell(s, f, k):
        s.at(f, bell=dict(scale=k))


def lids(a):
    e = Matrix.Rotation(rad(a), 3, Vector(-SX)).to_euler('XYZ')
    return both('lid', *(math.degrees(q) for q in e))


def drum_at(pos, rot):
    """Middle of the drum's face and where it looks."""
    R = rotm(*rot)
    n = R @ V(0, -1, 0)
    return V(*pos) + R @ V(0, 0, .335) + n * .062, n


def beats(K, frames, pos, rot, dirn=(.74, .22, .60)):
    """The beater swings to the face of a drum held at pos and springs back."""
    c, n = drum_at(pos, rot)
    d = unit(dirn)
    for f in frames:
        for df, off, tilt_ in ((-4, .17, .55), (0, .050, 0), (3, .14, .40)):
            h = c + n * off + V(0, 0, .10 * tilt_)
            dd = unit(d + n * tilt_ + V(0, 0, .5 * tilt_))
            K.prop(f + df, 'beat', h - dd * .300, aim_(dd))


PLAY = ((.265, -.330, .735), (-2, 6, -38))                                 # where he holds the drum to play it
at_ = lambda W, b, p: W[b][0] @ (np.asarray(p) - m.bones[b][0]) * W[b][2] + W[b][1]
MOUTH = V(0, -.165, 1.985)

# ================================================================ idle
IL = 90


def idle(f):
    w = 2 * math.pi * f / IL
    o = {'hips': dict(loc=(.006 * math.sin(w), 0, .010 * math.sin(2 * w))), 'spine': (.9 * math.sin(2 * w - .3), 0, 1.0 * math.sin(w)), 'chest': (1.6 * math.sin(2 * w - .6), 0, 1.0 * math.sin(w - .2)), 'neck1': (-1.0 * math.sin(2 * w - .8), 0, 2 * math.sin(w - .3)),
         'neck2': (-.8 * math.sin(2 * w - 1), 0, 2 * math.sin(w - .4)), 'head': (-1.4 * math.sin(2 * w - 1.2), 2 * math.sin(w - .6), 4 * math.sin(w - .5)), 'jaw': (1.2 + 1.2 * math.sin(2 * w - .4), 0, 0),
         'drum': dict(loc=(0, 0, .010 * math.sin(2 * w - .5)), rot=(1.5 * math.sin(2 * w - .6), 2.0 * math.sin(w), 0)), 'beat': dict(loc=(0, 0, .010 * math.sin(2 * w - .7)), rot=(3 * math.sin(2 * w - .8), 0, 0)), 'bell': dict(scale=1 + .010 * math.sin(2 * w))}
    for i, b in enumerate(tail):
        o[b] = (1.4 * math.sin(2 * w - .5 * i), 0, 4.8 * math.sin(w - .5 * i))
    for q, C in zip((1, -1), STREAM):
        for i, b in enumerate(C):
            o[b] = (3 * math.sin(2 * w - .7 * i + q), 0, 5 * math.sin(w - .7 * i + q))
    return o


K = Keys()
for f, a in ((26, 0), (30, 54), (32, 54), (37, 0), (66, 0), (70, 54), (72, 54), (77, 0)):
    K.setdefault(f, {}).update(lids(a))
IDLE = mo.clip('idle', IL, K, live=idle, loop=True)

# ================================================================ attack: two beats, one deep breath, and the horn speaks
K = Keys()
L, HITF, B1_, B2_, BLOW = 82, 40, 8, 15, 30
K.prop(5, 'drum', *PLAY); K.prop(18, 'drum', *PLAY)
beats(K, (B1_, B2_), *PLAY)
K.body(4, 0, 0, -.015, 2, 0, 4, 1, 1, 1, 3, 0, 12); K.body(B1_, 0, 0, -.030, 4, 0, 5, 2, 3, 3, 5, 0, 14); K.body(11, 0, 0, -.005, 1, 0, 5, 0, 0, 0, 1, 0, 14); K.body(B2_, 0, 0, -.034, 4, 0, 5, 2, 3, 3, 5, 0, 14)
K.body(24, 0, .05, .020, -7, 0, 0, -6, -8, -8, -10, 0, 0); K.body(27, 0, .055, .024, -8, 0, 0, -7, -9, -9, -11, 0, 0)      # breathes in
K.prop(25, 'drum', (.430, -.200, .830), (6, 34, 18)); K.prop(25, 'beat', (-.420, -.200, .860), aim_((-.62, -.10, .78)))
K.body(BLOW + 1, 0, -.125, -.070, 10, 0, 0, 6, 2, -6, -11, 13); K.body(BLOW + 6, 0, -.115, -.060, 9, 0, 0, 5, 1, -6, -11, 11); K.body(54, 0, -.115, -.062, 9, 0, 0, 5, 1, -5, -10, 10)
K.prop(BLOW + 2, 'drum', (.500, -.260, .800), (4, 52, 14)); K.prop(BLOW + 2, 'beat', (-.480, -.300, .820), aim_((-.80, -.30, .52)))
K.prop(53, 'drum', (.500, -.270, .805), (4, 50, 14)); K.prop(53, 'beat', (-.480, -.310, .825), aim_((-.78, -.32, .54)))
for f, k in ((20, 1.0), (27, .90), (BLOW + 1, 1.20), (BLOW + 4, 1.10), (HITF - 4, 1.18), (HITF, 1.10), (HITF + 5, 1.17), (HITF + 9, 1.10), (HITF + 13, 1.14), (59, .97), (65, 1.0)):
    K.bell(f, k)
for f, a in ((22, 0), (27, 8), (BLOW + 2, 0), (54, 0), (62, 0)):
    K.at(f, crest1=(a, 0, 0), crest2=(a * .8, 0, 0))
K.foot(24, 'L'); K.step(26, BLOW + 1, 'L', (0, 0, 0), (0, -.15, 0), .09); K.foot(56, 'L', 0, -.15, 0); K.step(56, 63, 'L', (0, -.15, 0), (0, 0, 0), .08)
K.tail(24, -4, -3, -2, -1, 0, 0); K.tail(BLOW + 3, 9, 6, 4, 3, 2, 1); K.tail(54, 7, 5, 3, 2, 1, 1)
K.body(66, 0, 0, -.012, 1, 0, 0, 0, 0, 0, 0, 0)
K.rest(68)
for f, a in ((17, 0), (24, 44), (27, 44), (BLOW + 1, 8), (54, 8), (62, 0)):
    K.setdefault(f, {}).update(lids(a))


def shiver(f):
    """While the horn speaks, streamers fly forward and everything trembles a little."""
    b = float(smoothstep(f, BLOW - 1, BLOW + 2) * (1 - smoothstep(f, 52, 58)))
    if b < 1e-3:
        return {}
    o = {'bell': (.9 * b * math.sin(f * 2.4), 0, 0), 'crest2': (.6 * b * math.sin(f * 2.4 + 1), 0, 0)}
    for q, C in zip((1, -1), STREAM):
        for i, n in enumerate(C):
            o[n] = (b * (9 * math.sin(f * .9 - i * .9)), 0, b * q * 10 * math.sin(f * .8 - i))
    return o


War.slack = 0
WORLD = mo.clip('attack', L, K, live=shiver, hit=HITF)
bm = at_(WORLD[BLOW + 4], 'bell', MOUTH)
print('claw lands: the horn speaks from', bm.round(2), 'slack', round(War.slack, 3))
for i in range(3):
    print('  claw: beater head to drum', i, np.round(at_(WORLD[(B1_, B2_, B2_ + 3)[i]], 'beat', BO + V(0, 0, .30)) - (at_(WORLD[(B1_, B2_, B2_ + 3)[i]], 'drum', DC)), 2))
TARGET = V(0, -6.35, 1.35)


def anchor(name, p):
    m.bones[name] = (V(*p), V(*p) + V(0, 0, .1), m.bones[name][2])


def wavehoop(R, w, amp, k, col, mid, al, seg=96):
    """A ring of sound that stands upright: its line runs in soft waves."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    r = R + amp * np.cos(a * k)
    d = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    P = np.stack([d * (r + q * w)[:, None] for q in (-1, -.45, -.1, 0)])
    return fxgeo(P.reshape(-1, 3), grid(P, True), [col] * seg + [mid] * 2 * seg + [col] * seg, np.repeat([0, al * .85, al, al * .5], seg))


for i in range(RN):                                                        # what the horn says: rings that grow on their way
    big_ = i % 2 == 0
    m.add(wavehoop(.50, .125 if big_ else .080, 0 if big_ else .034, 10, GLOW if i % 3 != 1 else GL2, '#c4fbf2' if i % 3 != 1 else '#ffeeb4', 1).move(*P0_), f'fx_ring{i}')
    if big_:
        m.add(wavehoop(.36, .030, .018, 10, GL2, '#fff6da', .8, 72).move(*P0_), f'fx_ring{i}')
for i in range(DN):                                                        # dust that rolls along the ground before the sound, as a low curling crest
    for j, (R, wd, half, z, al) in enumerate(((1.0, .075, 62, .05, .95), (.84, .055, 48, .10, .75), (.68, .038, 34, .07, .55))):
        for part in range(3):                                              # broken arcs, one behind the other, like sand drawn by a drum
            a0 = -half + 2 * half * part / 3 + 3; a1 = -half + 2 * half * (part + 1) / 3 - 3
            a = np.radians(-90 + (6 if j % 2 else -4) + np.linspace(a0, a1, 12))
            P = np.stack([np.cos(a) * R, np.sin(a) * R, z + .07 * np.sin(np.linspace(0, np.pi, 12))], 1)
            m.add(ribbon(P, wd, (0, 0, 1), '#c08a56', '#f7dfb6', al, (1, 1), 2), f'fx_dust{i}')
for i in range(3):
    m.add(wavehoop(.26, .050, .0, 8, GL2, '#fff6da', .95, 56).move(*P0_), f'fx_beat{i}')
for nm, k0 in (('fx_in', 0), ('fx_in2', 1)):                               # the breath: strands of wind that stream into the bell
    for j in range(5):
        a = 2 * math.pi * (j + .5 * k0) / 5
        d = V(math.cos(a), 0, math.sin(a))
        e = np.cross(d, V(0, -1, 0))
        P = [P0_ + V(0, -1.15, 0) + d * .80, P0_ + V(0, -.78, 0) + d * .58 + e * .16, P0_ + V(0, -.42, 0) + d * .30 + e * .16, P0_ + V(0, -.10, 0) + d * .08]
        m.add(ribbon(P, .040, d, GLOW, WHITE_, .9, (.3, 1), 5), nm)
tilt = lambda g: g.aim((0, 0, 0), (0, .53, .85), (0, -.85, .53))
for n in ('fx_star', 'fx_hit1', 'fx_hit2'):
    anchor(n, TARGET)
anchor('fx_swirl', TARGET * (1, 1, 0) + V(0, 0, .04))
m.add(tilt(star(1.15, .20, 4, 45, '#ffffff', GL2)).move(*TARGET), 'fx_star'); m.add(tilt(star(.80, .20, 4, 0, '#ffffff', GLOW)).move(*(TARGET + V(0, .03, .02))), 'fx_star')
m.add(wavehoop(.85, .17, 0, 1, GLOW, WHITE_, 1).move(*TARGET), 'fx_hit1'); m.add(wavehoop(1.15, .075, .05, 12, GL2, '#fff6da', .95).move(*TARGET), 'fx_hit2')


def curls(name, c, R, n=6, col=GLOW, w=.15, up=.55, turn=1.15, al=.95, mid=WHITE_):
    for j in range(n):
        a = 2 * math.pi * j / n + .3 + np.linspace(0, turn, 9)
        q = R * (.55 + .75 * np.linspace(0, 1, 9) ** 1.2)
        P = np.stack([q * np.cos(a), q * np.sin(a), .02 + R * up * np.linspace(0, 1, 9) ** 2], 1) + V(*c)
        m.add(ribbon(P, R * w, (0, 0, 1), col, mid, al, (.25, 1), 3), name)


curls('fx_swirl', TARGET * (1, 1, 0) + V(0, 0, .04), .95, 7, DUST, .17, .50, .7, .9, '#fbe6c2')
for nm, R, w, cc, mm in (('fx_floor', .95, .12, GLOW, WHITE_), ('fx_floor2', 1.22, .06, GL2, '#fff6da')):
    m.add(hoop(R, w, cc, mm, .95, 72).move(*P0_), nm)
# the crown: the peaks of his mantle, drawn in light, that rise round him and lift the herd
nz = 14
a = np.linspace(0, 2 * np.pi, nz * 8, endpoint=False)
d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
h = .15 * zig(a / (2 * np.pi) * nz)
for z0, w, cc, al in ((.32, .042, GL2, .95), (.18, .030, GLOW, .9)):
    P = np.stack([d * .98 + V(0, 0, 1) * (z0 + h + q * w)[:, None] for q in (-1.3, -.35, .35, 1.3)]) + P0_
    n = len(a)
    m.add(fxgeo(P.reshape(-1, 3), grid(P, True), [cc] * n + ['#ffeeb4' if cc == GL2 else '#c4fbf2'] * 2 * n + [cc] * n, np.repeat([0, al, al, 0], n)), 'fx_crown')
P = np.stack([d * .98 + V(0, 0, 1) * z for z in (0, .16, .34)]) + P0_
m.add(fxgeo(P.reshape(-1, 3), grid(P, True), GLOW, np.repeat([.40, .20, 0], len(a))), 'fx_crown')


def fly(i, f0, src, dst, s0, s1, n=11, rx=0.0):
    """One ring on its way from src to dst in n frames."""
    u = lambda f: float(np.clip((f - f0) / n, 0, 1))
    return dict(bone=f'fx_ring{i}', start=f0 - .5, peak=f0 + 1.5, hold=f0 + n - 1, end=f0 + n + 2, scale=lambda f: s0 + (s1 - s0) * u(f) ** .85, loc=lambda f: tuple(V(*src) + (V(*dst) - V(*src)) * u(f) - P0_), rot=(rx, 0, 0))


fx = [fly(i, BLOW + 3.6 * i, bm + V(0, -.03, 0), TARGET + V(0, .1, 0), .36, 2.15 if i % 2 == 0 else 1.75, 10) for i in range(RN)]
for i in range(DN):
    f0 = BLOW + 1 + 5 * i
    u = lambda f, f0=f0: float(np.clip((f - f0) / 11, 0, 1))
    fx.append(dict(bone=f'fx_dust{i}', start=f0 - .5, peak=f0 + 3, hold=f0 + 9, end=f0 + 14, scale=lambda f, u=u: (.55 + 1.05 * u(f), .75 + .75 * math.sin(math.pi * min(u(f) + .15, 1)), .55 + 1.05 * u(f)), loc=lambda f, u=u: (0, -.30 - 4.9 * u(f), 0)))
for i, f0 in enumerate((B1_, B2_)):
    c, n_ = drum_at(*PLAY)
    fx.append(dict(bone=f'fx_beat{i}', start=f0 - .5, peak=f0 + 5, hold=f0 + 5, end=f0 + 9, scale=lambda f, f0=f0: .7 + .22 * (f - f0), loc=lambda f, f0=f0, c=c, n_=n_: tuple(c + n_ * (.02 + .05 * (f - f0)) - P0_), rot=(0, 0, -38)))
bi = at_(WORLD[24], 'bell', MOUTH)
fx += [dict(bone='fx_in', start=16, peak=20, hold=23, end=28, scale=lambda f: 1.25 - .07 * (f - 16), loc=tuple(bi - P0_), rot=lambda f: (0, 7 * (f - 16), 0)), dict(bone='fx_in2', start=19, peak=23, hold=25, end=29, scale=lambda f: 1.25 - .08 * (f - 19), loc=tuple(bi - P0_), rot=lambda f: (0, 7 * (f - 19), 0)),
       dict(bone='fx_star', start=HITF - 2, peak=HITF, hold=HITF + 2, end=HITF + 8, scale=1.1), dict(bone='fx_hit1', start=HITF - 1, peak=HITF + 6, hold=HITF + 7, end=HITF + 13, scale=1.2), dict(bone='fx_hit2', start=HITF + 1, peak=HITF + 9, hold=HITF + 10, end=HITF + 17, scale=1.15),
       dict(bone='fx_swirl', start=HITF - 1, peak=HITF + 7, hold=HITF + 9, end=HITF + 17, rot=lambda f: (0, 0, 5 * (f - HITF))), dict(bone='fx_floor', start=BLOW - 1, peak=BLOW + 6, hold=BLOW + 8, end=BLOW + 15, scale=1.25), 
       dict(bone='fx_crown', start=BLOW + 6, peak=BLOW + 13, hold=54, end=62, scale=lambda f: (1, 1, 1), loc=lambda f: (0, 0, .014 * max(f - BLOW - 6, 0)), rot=lambda f: (0, 0, 1.5 * f))]
mo.clip('attack', L, K, live=shiver, fx=fx, hit=HITF)

# ================================================================ defend: one beat, and the sound stands round him like a wall
K = Keys()
DL, GA, GB, BD = 70, 14, 50, 8
K.prop(4, 'drum', *PLAY); K.prop(11, 'drum', *PLAY)
beats(K, (BD,), *PLAY)
UPD, UPB = ((.240, -.350, .800), (-6, 4, -8)), ((-.300, -.360, .900), aim_((.30, -.52, .80)))
K.body(4, 0, 0, -.015, 2, 0, 4, 1, 1, 1, 3, 0, 12); K.body(BD, 0, 0, -.045, 5, 0, 5, 3, 3, 4, 6, 0, 14)
for f, y, z, p_ in ((15, .02, -.085, 2), (25, .02, -.085, 2), (29, .085, -.100, -3), (37, .025, -.085, 2), (GB, .02, -.085, 2)):
    K.body(f, 0, y, z, p_, 0, 0, 1, 1, -3 if f != 29 else 2, -4 if f != 29 else 0, 6 if f != GB else 4)
for f in (16, 25, GB):
    K.prop(f, 'drum', *UPD); K.prop(f, 'beat', *UPB)
K.prop(29, 'drum', V(*UPD[0]) + V(0, .05, 0), UPD[1]); K.prop(36, 'drum', *UPD)
for f, k in ((10, 1), (15, 1.16), (19, 1.08), (25, 1.10), (29, 1.20), (34, 1.08), (GB, 1.08), (GB + 8, 1)):
    K.bell(f, k)
K.foot(8, 'R'); K.step(8, 14, 'R', (0, 0, 0), (-.06, .07, 0), .06); K.foot(GB + 3, 'R', -.06, .07, 0); K.step(GB + 3, GB + 10, 'R', (-.06, .07, 0), (0, 0, 0), .06)
K.body(GB + 11, 0, 0, -.006, 0); K.rest(GB + 11)
for f, a in ((5, 0), (13, 20), (26, 20), (29, 46), (35, 20), (GB, 20), (GB + 8, 0)):
    K.setdefault(f, {}).update(lids(a))
War.slack = 0
RW, SQ = 1.02, 1.12                                                        # the wall: a cylinder of thin light with waves that run round it
a = np.linspace(0, 2 * np.pi, 84, endpoint=False)
d = np.stack([np.cos(a), np.sin(a) * SQ, 0 * a], 1)
zs = np.array([0, .25, .8, 1.5, 2.05, 2.30])
P = np.stack([d * (RW * (1 + .05 * math.sin(math.pi * z / 2.3))) + V(0, 0, z) for z in zs]) + V(0, .05, .03)
m.add(fxgeo(P.reshape(-1, 3), grid(P, True), ramp(np.repeat(zs / 2.3, 84), (0, GL2), (.35, GLOW), (1, '#9ff5ea')), np.repeat([.55, .24, .13, .13, .24, 0], 84)), 'fx_wall')
for i, z in enumerate((.46, .98, 1.50, 2.00)):
    amp, w = (.060, .085, .085, .060)[i], .021
    h = z + amp * np.sin(a * 9 + i * math.pi)
    r_ = RW * (1 + .05 * math.sin(math.pi * z / 2.3)) + .012
    P = np.stack([d * r_ + V(0, 0, 1) * (h + q * w)[:, None] for q in (-1.5, -.5, .5, 1.5)]) + V(0, .05, .03)
    m.add(fxgeo(P.reshape(-1, 3), grid(P, True), [GLOW if i % 2 else GL2] * 84 + ['#c4fbf2' if i % 2 else '#ffeeb4'] * 168 + [GLOW if i % 2 else GL2] * 84, np.repeat([0, .8, .8, 0], 84)), 'fx_lines')
BL = V(0, -1.20, 1.25)
anchor('fx_block', BL); anchor('fx_blockring', BL)
m.add(star(.80, .13, 4, 45, '#ffffff', GL2).move(*(BL + V(0, -.06, 0))), 'fx_block'); m.add(star(.55, .13, 4, 0, '#ffffff', GLOW).move(*(BL + V(0, -.07, 0))), 'fx_block')
m.add(wavehoop(.62, .10, 0, 1, GL2, '#ffffff', 1, 64).move(*(BL + V(0, -.05, 0))), 'fx_blockring'); m.add(wavehoop(.40, .045, .02, 10, GLOW, '#ffffff', .9, 64).move(*(BL + V(0, -.05, 0))), 'fx_blockring')
rise_ = lambda f: float(smoothstep(f, 11, 18))
pulse = lambda f: 1 + .06 * math.exp(-((f - 30) / 2.4) ** 2)
c, n_ = drum_at(*PLAY)
fx = [dict(bone='fx_beat0', start=BD - .5, peak=BD + 5, hold=BD + 5, end=BD + 9, scale=lambda f: .7 + .30 * (f - BD), loc=lambda f: tuple(c + n_ * (.02 + .05 * (f - BD)) - P0_), rot=(0, 0, -38)),
      dict(bone='fx_wall', start=9, peak=12, hold=GB - 3, end=GB + 4, scale=lambda f: (pulse(f), max(rise_(f), .02), pulse(f))), dict(bone='fx_lines', start=10, peak=13, hold=GB - 2, end=GB + 5, scale=lambda f: (pulse(f), max(rise_(f), .02), pulse(f)), rot=lambda f: (0, 0, 2.2 * (f - 10))),
      dict(bone='fx_floor', start=8, peak=14, hold=GB - 3, end=GB + 3, scale=lambda f: 1.22 * pulse(f)), dict(bone='fx_floor2', start=11, peak=18, hold=GB - 5, end=GB + 1, scale=lambda f: 1.14 * pulse(f)),
      dict(bone='fx_block', start=26, peak=28, hold=30, end=35), dict(bone='fx_blockring', start=27, peak=33, hold=34, end=40, scale=1.4)]
mo.clip('defend', DL, K, fx=fx, guard=(GA, GB - 1))
print('claw lands: slack in defend', round(War.slack, 3))

# ================================================================ summon: he sits bowed over his drum; three beats, he rises, and the horn calls the herd
def joined(W0, L, n=16):
    """An entrance ends in the first pose of idle: what trails on springs is led there over the last n frames."""
    def fn(f, W):
        out, a = {}, float(smoothstep(f, L - n, L))
        if a > 0:
            for b in [*tail, *MT, *STREAM[0], *STREAM[1], 'beadL', 'beadR']:
                p = m.bones[b][2]
                q0, q1 = (Matrix((w[p][0].T @ w[b][0]).tolist()).to_quaternion() for w in (W, W0))
                out[b] = (np.array(q0.slerp(q1, a).to_matrix()), np.zeros(3), 1.0)
        return out
    return fn


K = Keys()
SL, S1, S2, S3, CALL = 64, 7, 14, 21, 34
LOW = ((.255, -.400, .500), (-6, 6, -38))
MID = ((.255, -.380, .610), (-4, 6, -38))
for f in (0, S1, S2 - 2):
    K.body(f, 0, .06, -.215 - .012 * (f == S1), 12, 0, 4, 9, 9, 12, 10, 0, 12)
    K.prop(f, 'drum', *LOW)
K.body(S2, 0, .055, -.225, 12, 0, 4, 9, 9, 11, 9, 0, 12); K.prop(S2, 'drum', *LOW)
K.body(S3, 0, .03, -.130, 8, 0, 4, 6, 6, 6, 5, 0, 13); K.prop(S3, 'drum', *MID); K.prop(S3 + 3, 'drum', *PLAY)
beats(K, (S1, S2), *LOW); beats(K, (S3,), *MID)
K.prop(0, 'beat', *[(lambda c, n, d: (tuple(c + n * .17 + V(0, 0, .05) - unit(d + n * .5 + V(0, 0, .3)) * .30), aim_(unit(d + n * .5 + V(0, 0, .3)))))(*drum_at(*LOW), unit(V(.74, .22, .60)))][0])
for f in (0, 10):
    K.setdefault(f, {}).update(lids(60))
K.setdefault(S2 + 2, {}).update(lids(20)); K.setdefault(30, {}).update(lids(40)); K.setdefault(CALL + 1, {}).update(lids(12)); K.setdefault(52, {}).update(lids(12)); K.setdefault(60, {}).update(lids(0))
K.tail(0, -5, -2, 0, 2, 2, 2, z=(10, 10, 10, 10, 9, 8)); K.tail(S2, -5, -2, 0, 2, 2, 2, z=(8, 8, 8, 8, 7, 6)); K.tail(CALL, -5, -4, -2, -1, 0, 0); K.tail(48, -4, -3, -2, 0, 0, 0)
K.body(30, 0, .03, -.020, 4, 0, 0, 3, 3, 4, 6, 0, 0)
K.body(CALL + 1, 0, .035, .022, -7, 0, 0, -6, -8, -9, -12, 10, 0); K.body(47, 0, .035, .020, -7, 0, 0, -6, -8, -9, -12, 9, 0)
K.prop(CALL + 1, 'drum', (.470, -.200, .960), (4, 34, 14)); K.prop(CALL + 1, 'beat', (-.450, -.200, .960), aim_((-.55, -.12, .82))); K.prop(47, 'drum', (.470, -.200, .955), (4, 34, 14)); K.prop(47, 'beat', (-.450, -.200, .955), aim_((-.55, -.12, .82)))
for f, k in ((28, 1), (31, .92), (CALL + 1, 1.20), (CALL + 5, 1.10), (CALL + 9, 1.17), (47, 1.10), (54, 1.0)):
    K.bell(f, k)


def trem(f):
    b = float(smoothstep(f, CALL - 1, CALL + 2) * (1 - smoothstep(f, 46, 52)))
    return {'bell': (.9 * b * math.sin(f * 2.4), 0, 0), 'crest2': (.6 * b * math.sin(f * 2.4 + 1), 0, 0)} if b > 1e-3 else {}


War.slack = 0
WS = mo.clip('summon', SL, K, live=trem, settled=True)
print('claw lands: slack in summon', round(War.slack, 3))
bs = at_(WS[CALL + 4], 'bell', MOUTH)
sd_ = unit(WS[CALL + 4]['bell'][0] @ V(0, -1, -.22))
fx = []
for i, (f0, D_) in enumerate(((S1, LOW), (S2, LOW), (S3, MID))):
    c, n_ = drum_at(*D_)
    fx.append(dict(bone=f'fx_beat{i}', start=f0 - .5, peak=f0 + 5, hold=f0 + 5, end=f0 + 9, scale=lambda f, f0=f0: .7 + .24 * (f - f0), loc=lambda f, f0=f0, c=c, n_=n_: tuple(c + n_ * (.02 + .05 * (f - f0)) - P0_), rot=(0, 0, -38)))
fx += [dict(bone='fx_floor', start=S1, peak=S1 + 5, hold=S1 + 6, end=S1 + 10, scale=lambda f: .6 + .06 * (f - S1)), dict(bone='fx_floor2', start=S2, peak=S2 + 5, hold=S2 + 6, end=S2 + 10, scale=lambda f: .7 + .06 * (f - S2)),
       dict(bone='fx_crown', start=S3, peak=CALL, hold=48, end=57, loc=lambda f: (0, 0, .022 * max(f - S3 - 3, 0)), rot=lambda f: (0, 0, 1.8 * f)),
       dict(bone='fx_swirl', start=CALL - 1, peak=CALL + 5, hold=CALL + 7, end=CALL + 14, loc=tuple(-TARGET * (1, 1, 0)), scale=.95, rot=lambda f: (0, 0, 5 * (f - CALL)))]
for i in range(RN):
    fx.append(fly(i, CALL + 2.4 * i, bs, bs + sd_ * 2.3 + V(0, 0, .25), .34, 1.35 if i % 2 == 0 else 1.1, 10, -math.degrees(math.asin(sd_[2]))))
mo.clip('summon', SL, K, live=trem, settled=True, fx=fx, after=joined(IDLE[0], SL))

if __name__ == '__main__':
    m.finish(soft=1, ao=.35, ao_dist=.28, ao_tint='#5a3038', card=dict(clip='idle', frame=0, yaw=28, pitch=-3, zoom=1.24, shift=(-.12, 0)))
