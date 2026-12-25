"""Karnarok, Wrath of the First Age: Tarrok and Spinarok in one body. An upright saurian warlord in chestnut hide and turquoise paint, the river
tyrant's sail on his back, the hunter's bones as armour, both hands on a stone axe of two halves bound in gold. A ring of gold light stands behind
his shoulders; the sail has broken it into two halves.

Kit first (soft bodies, paint, motion, shapes; shared with the other dinosaurs), then skeleton, body, sail, head, armour, ring, axe, effects, clips.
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
m = Figure('karnarok', 'Karnarok, Wrath of the First Age', deck='Dino', role='fusion', attribute='EARTH', type='Dinosaur', level=7,
           atk=3200, defense=1800, accent='#ffc23a', range='melee', reach=4.0,
           lore='The hunter dug for the last king, and the river gave him up. Since that night neither of them has been seen, '
                'and something that remembers both their names is walking inland.')
_BONES = m.bones
HIDE, HIDE2, HIDE3 = '#96532b', '#bd7941', '#5f2f15'
COCOA, SAND, SAND2 = '#3a1b0d', '#ecca94', '#c08f58'
TUR, TUR2, TUR3 = '#1ea69f', '#86ecdf', '#0c555c'
B0, B1, B2, B3 = '#7a5a38', '#cbab7a', '#efdcb4', '#fff7e4'                 # bone
GOLD, GOLD2, INK, EMB = '#ffc548', '#c9801c', '#140d10', '#f0641c'

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .16, 1.58), (0, .08, 1.92), 'root')
m.bone('spine', (0, .08, 1.92), (0, .02, 2.26), 'hips')
m.bone('chest', (0, .02, 2.26), (0, -.04, 2.72), 'spine')
m.bone('neck', (0, -.12, 2.74), (0, -.44, 3.02), 'chest')
m.bone('head', (0, -.44, 3.02), (0, -1.10, 2.98), 'neck')
m.bone('jaw', (0, -.60, 2.93), (0, -1.20, 2.80), 'head')
m.chain('leg', [(.34, .12, 1.56), (.52, -.28, 1.02), (.54, .30, .47)], 'hips', '.L')
m.bone('foot.L', (.54, .30, .47), (.54, -.10, .10), 'leg2.L')
m.chain('arm', [(.60, -.06, 2.50), (.98, .16, 2.08), (.94, -.38, 1.84)], 'chest', '.L')
m.bone('hand.L', (.94, -.38, 1.84), (.94, -.62, 1.84), 'arm2.L')
EYE, ER = V(.206, -.800, 3.115), .059
ED = unit((.84, -.52, .10))
m.bone('lid.L', tuple(EYE), tuple(EYE + V(.04, 0, 0)), 'head')
m.mirror_bones()
TAIL = [(0, .52, 1.50), (0, .90, 1.32), (0, 1.28, 1.13), (0, 1.66, .98), (0, 2.04, .90), (0, 2.42, .90), (0, 2.78, 1.00)]
tail = m.chain('tail', TAIL, 'hips')

# ---------------------------------------------------------------- body: one skin
FR = (0, -1, .15)                                                          # the front counts as 'up' on standing limbs
trunk = Limb([(0, .20, 1.44), (0, .14, 1.66), (0, .07, 1.96), (0, .01, 2.28), (0, -.03, 2.56), (0, -.05, 2.76)],
             [(.33, .24, .25), (.39, .28, .30), (.355, .28, .29), (.50, .37, .37), (.52, .33, .37), (.36, .23, .27)], k=.16, bones=['hips', 'spine', 'chest'], up=FR)
pecs = Ell((.225, -.235, 2.47), (.245, .150, .20), rot=(8, 0, 12), k=.09, bones=['chest'])
trap = Limb([(0, .10, 2.80), (.28, .06, 2.72), (.58, .00, 2.60)], [.20, .21, .19], k=.14, bones=['chest'])
neck = Limb([(0, .04, 2.62), (0, -.14, 2.82), (0, -.34, 2.98), (0, -.54, 3.06)], [(.30, .24, .28), (.245, .22, .24), (.205, .195, .205), (.195, .165, .17)], k=.16, bones=['chest', 'neck', 'head'], up=(0, .6, .8))
arm = Limb([(.56, -.03, 2.54), (.70, .02, 2.44), (.87, .11, 2.24), (.985, .15, 2.08), (.975, -.08, 1.985), (.945, -.30, 1.875), (.94, -.40, 1.835)],
           [(.200, .215), (.225, .235), (.165, .180), (.135, .140), (.165, .160), (.115, .118), (.098, .095)], k=.10, bones=['arm1.L', 'arm2.L', 'hand.L'], up=(0, -.5, 1), soft=.6)
leg = Limb([(.28, .15, 1.60), (.40, .02, 1.36), (.50, -.20, 1.08), (.525, -.20, .92), (.54, .06, .70), (.54, .27, .49)],
           [(.27, .34), (.265, .31), (.200, .205), (.175, .190), (.140, .165), (.092, .100)], k=.14, bones=['leg1.L', 'leg2.L', 'foot.L'], up=FR, soft=.6)
shank = Limb([(.54, .30, .48), (.54, .24, .30), (.54, .10, .13)], [(.092, .098), (.090, .092), (.115, .095)], k=.07, bones=['foot.L'], up=FR)
toes = [Limb([(.54 + .05 * k, .08, .11), (.54 + .13 * k, -.10, .10), (.54 + .19 * k, -.27 + .05 * abs(k), .070)], [(.090, .085), (.085, .078), (.066, .060)], k=.05, bones=['foot.L']) for k in (-1, 0, 1)]
tl = Limb([(0, .20, 1.56), *TAIL], [(.33, .30, .30), (.285, .26, .27), (.235, .215, .22), (.19, .175, .18), (.150, .140), (.112, .106), (.080, .076), .045], k=.18, bones=['hips', *tail], up=(0, .3, .95))
# the head: a long river jaw under a heavy brow
skull = Ell((0, -.66, 3.075), (.205, .26, .165), k=.08, bones=['head'])
cheeks = Ell((.135, -.60, 2.99), (.095, .19, .12), k=.08, bones=['head'])
muzzle = Limb([(0, -.72, 3.07), (0, -.96, 3.035), (0, -1.20, 2.995), (0, -1.42, 2.955), (0, -1.53, 2.930)], [(.180, .115, .095), (.135, .092, .075), (.106, .078, .066), (.112, .076, .068), (.075, .052, .050)], k=.08, bones=['head'])
brow = Limb([(.075, -1.08, 3.085), (.150, -.94, 3.150), (.205, -.80, 3.185), (.215, -.62, 3.185), (.17, -.46, 3.15)], [.030, .044, .052, .048, .034], k=.05, bones=['head'])
nost = Ell((.058, -1.46, 3.005), (.040, .055, .030), k=.03, bones=['head'])
body = Body(trunk, *two(pecs, trap, arm, leg, shank, *toes), neck, tl, skull, *two(cheeks), muzzle, *two(brow, nost), *two(Ell(EYE - ED * .014, ER * 1.12, k=.03, bones=['head'])))
skin = body.mesh(.0450 if not DRAFT else .05, relax=26, tau=.05)


def zig(x, n=1.0):
    return np.arcsin(np.sin(x * 2 * np.pi * n) * .96) / math.asin(.96)


def coil(y, z, r, turns=2.1, w=.013, ph=0.0):
    d, a = np.hypot(y, z), (np.arctan2(z, y) + ph) / (2 * np.pi)
    step = r / turns
    k = d / step - (a % 1)
    return np.where((d < r) & (d > .02), w - np.abs(k - np.round(k)) * step, -1)


def stroke(p, q, x, y, z, w):
    pass


def tongues(c, dist, t, n, reach, lo_=0.0, hi_=1.0):
    """Dark tongues of paint that come down from the back; dist = metres from the middle of the back round the limb, t = 0..1 along."""
    dep = (.5 + .5 * np.cos(2 * np.pi * t * n)) ** 2.0
    env = smoothstep(t, lo_, lo_ + .08) * smoothstep(t, hi_, hi_ - .08)
    d = reach * (.34 + .66 * dep) * env - dist
    on = (t > lo_) & (t < hi_)
    c = lay(c, COCOA, edge(d, .006) * on)
    return lay(c, TUR, edge(.012 - np.abs(d + .040), .005) * on * (dep > .10) * (dist > .02))


def skin_paint(p, q):
    n = len(p)
    a = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    x, y, z = a.T
    c = np.tile(rgb(HIDE), (n, 1))
    c = lay(c, HIDE2, smoothstep(z, 1.4, 2.8) * .45)
    c = lay(c, HIDE3, smoothstep(-z, -.95, -.10) * .85)
    belly = lay(np.tile(rgb(SAND), (n, 1)), SAND2, smoothstep(-z, -2.5, -1.5) * .7)
    tt, ta, tr = trunk.coords(p)
    nt, na, nr = neck.coords(p)
    lt, la, lr = tl.coords(p)
    d_arm, d_leg = arm(a)[0], leg(a)[0]
    d_tr, d_nk, d_tl = trunk(p)[0], neck(p)[0], tl(p)[0]
    near = np.argmin(np.stack([d_tr - .05, d_nk, d_tl, d_arm, d_leg]), 0)
    head = (y < -.52) & (z > 2.75)
    # the trunk: sand in front, dark tongues from the spine
    f = near == 0
    w = np.interp(tt, [0, .25, .5, .8, 1], [.12, .19, .20, .24, .16])
    c1 = lay(c, belly, edge(w + .012 * np.cos(z * 24) - x, .006) * (y < .05))
    c1 = tongues(c1, (180 - np.abs(ta)) * rad(1) * np.minimum(tr, .45), tt, 5, .52, .02, 1.02)
    c = np.where(f[:, None], c1, c)
    f = near == 1
    c1 = lay(c, belly, edge(np.abs(na) - 118, 1.6))
    c1 = lay(c1, COCOA, edge((52 + 20 * zig(nt * 3.2) - np.abs(na)), 1.6))
    c = np.where((f & ~head)[:, None], c1, c)
    f = near == 2
    c1 = tongues(c, np.abs(la) * rad(1) * np.minimum(lr, .4), lt, 9, .30, .04, 1.05)
    c1 = lay(c1, belly, edge((np.abs(la) - 128), 1.6))
    c = np.where(f[:, None], c1, c)
    f = near == 3
    at_, aa, ar = arm.coords(a)
    c1 = c
    for i, s_ in enumerate((.30, .37, .44)):                                # three bars round the upper arm
        c1 = lay(c1, COCOA if i % 2 == 0 else TUR, edge(.021 - np.abs(at_ - s_ - .012 * zig(aa / 360, 6)) * arm.L * .45, .004))
    c = np.where((f & ~head)[:, None], c1, c)
    f = near == 4
    gt, ga, gr = leg.coords(a)
    c1 = tongues(c, (180 - np.abs(ga)) * rad(1) * np.minimum(gr, .3), gt, 4, .30, .18, .80)
    HA = V(.62, .02, 1.33)                                                 # the coil of the red hills on his thigh
    e = np.hypot(y - HA[1], z - HA[2])
    on = x > .40
    c1 = lay(c1, COCOA, edge(.215 - e, .004) * on)
    c1 = lay(c1, SAND, edge(.009 - np.abs(e - .198), .004) * on)
    c1 = lay(c1, TUR, edge(coil(y - HA[1], z - HA[2], .172, 2.0, .021), .004) * on)
    c = np.where(f[:, None], c1, c)
    c = lay(c, COCOA, edge(.30 - z, .02) * .75)                            # dark feet
    # the head
    k = lay(np.tile(rgb(HIDE), (n, 1)), HIDE2, .4 * smoothstep(z, 3.0, 3.2))
    lip = 2.985 + .06 * smoothstep(y, -.95, -.55) - .035 * smoothstep(-y, 1.05, 1.5)
    k = lay(k, belly, edge(lip - .045 - z, .005))
    ey = np.linalg.norm(a - EYE, axis=1)
    k = lay(k, COCOA, edge(ER * 1.55 - ey, .004))
    s_ = np.abs(z - 3.085 - .16 * (y + .80))
    k = lay(k, COCOA, edge(.042 - s_, .005) * edge(-.55 - np.abs(y + 1.02) - .0 + .90, .005) * (x > .06))
    k = lay(k, TUR, edge(.017 - s_, .004) * edge(.33 - np.abs(y + 1.02), .005) * (x > .06) * (y < -.86))
    k = lay(k, TUR, edge(.017 - np.abs(z - 3.10 - .22 * (y + .62)), .004) * (y > -.74) * (y < -.44) * (x > .10))
    k = lay(k, INK, edge(1 - np.linalg.norm((a - (.090, -1.475, 3.008)) / (.026, .040, .016), axis=1), .12))
    return np.where(head[:, None], k, c)


painted(skin, skin_paint)
m.add(skin)

# ---------------------------------------------------------------- hands: fists made to hold a shaft that runs along Z
HO_ = V(.94, -.40, 1.84)                                                   # the wrist
GR = V(-.085, -.185, 0)                                                    # from the wrist to the middle of the shaft
hp = lambda *p: tuple(HO_ + V(*p))
fing = []
for i, zz in enumerate((.090, .003, -.082)):
    r_ = (.047, .049, .045)[i]
    fing.append(Limb([hp(.005, -.10, zz * .8), hp(.025, -.225, zz), hp(-.050, -.290, zz), hp(-.150, -.255, zz * 1.02), hp(-.170, -.165, zz * 1.02)], [.052, r_, r_, r_ * .92, r_ * .80], k=.022, bones=['hand.L'], up=(0, 0, 1)))
thumb = Limb([hp(-.01, -.03, .06), hp(-.075, -.045, .125), hp(-.155, -.105, .150), hp(-.165, -.195, .150)], [.055, .048, .044, .036], k=.03, bones=['hand.L'], up=(0, 0, 1))
hand = Body(Limb([hp(.0, .06, 0), hp(.0, -.04, 0), hp(.01, -.14, 0)], [(.090, .098), (.080, .100), (.062, .120)], k=.05, bones=['hand.L'], up=(0, 0, 1)), *fing, thumb)
hg = painted(hand.mesh(.0305, relax=16), lambda p, q: lay(np.tile(rgb(HIDE3), (len(p), 1)), COCOA, .6 * np.ones(len(p))))
m.add(hg, mirror=True)


def bone_c(p, q):
    return ramp(q[:, 2], (0, B0), (.22, B1), (.55, B2), (1, B3))


def spike(bone, a, d, L, r, bend, collar=True, mirror=True, col=bone_c, sides=16):
    a, d, bend = V(*a), unit(d), V(*bend)
    m.add(painted(horn([a - d * r * .5, a + d * L * .35 + bend * .25, a + d * L * .72 + bend * .7, a + d * L + bend], [r, r * .90, r * .58, r * .18], sides, 5), col, 'bone'), bone, mirror=mirror)
    if collar:
        m.add(ring(r * 1.04, r * .20, 24, 8, sharp=180).aim(a + d * r * .15, d + bend * .3).paint(GOLD).use('metal').surface('smooth'), bone, mirror=mirror)


for i, f_ in enumerate(fing):                                              # claws on fingers and toes
    e, d = f_.path[-1], unit(f_.path[-1] - f_.path[-2])
    spike('hand.L', e - d * .01, d + V(.1, .1, 0), .10, .030, (.02, .015, 0), False, sides=10)
for i, f_ in enumerate(toes):
    e, d = f_.path[-1], unit((f_.path[-1] - f_.path[-2]) * (1, 1, 0))
    spike('foot.L', e + d * .010 + V(0, 0, .008), d + V(0, 0, .10), .17, .054, (0, 0, -.060), False, sides=14)

# ---------------------------------------------------------------- the sail: from the nape to the root of the tail
SB = np.array([(-.02, 2.90), (.22, 2.84), (.37, 2.62), (.37, 2.32), (.34, 2.02), (.42, 1.76), (.62, 1.58), (.92, 1.42)])      # its foot, (y, z)
SD = np.radians([62, 48, 36, 26, 20, 22, 32, 44])                          # its rays, degrees above the horizontal
SH = np.array([.18, .86, 1.20, 1.28, 1.16, .92, .60, .20])
NU, NV = 50, 12
su = np.linspace(0, 1, NU)
ks = np.linspace(0, 1, len(SB))
sb = spline(SB, 24); sb = np.stack([np.interp(su, np.linspace(0, 1, len(sb)), sb[:, i]) for i in range(2)], 1)
sang, sh = pchip(ks, SD, su), pchip(ks, SH, su)
NR = 7                                                                     # rays that stand out as smooth ribs
rib = np.abs(np.cos(np.pi * NR * su)) ** 6
sh = sh * (1 - .075 * (1 - np.cos(np.pi * NR * su) ** 2))         # the hem hangs a little between the ribs
sv = np.linspace(0, 1, NV) ** .9


def sail_at(i, v):
    """Middle of the sail at column i, height v (0..1)."""
    an = sang[i] + .30 * v ** 2 * (1 - su[i] * 1.2)
    d = V(0, math.cos(an), math.sin(an))
    return V(0, sb[i, 0], sb[i, 1]) - V(0, math.cos(sang[i]), math.sin(sang[i])) * .07 + d * (sh[i] + .07) * v


mid = np.array([[sail_at(i, v) for i in range(NU)] for v in sv])
thk = (.012 + .030 * (1 - sv[:, None]) ** 2) + rib[None] * (.030 * (1 - .75 * sv[:, None]))
wave = .020 * np.sin(2 * np.pi * NR * su)[None] * sv[:, None] * 0
P_, Q_ = [], []
for sg in (1, -1):
    P_.append(mid + np.stack([sg * thk + wave, 0 * thk, 0 * thk], -1))
    Q_.append(np.stack([np.tile(su, (NV, 1)), np.tile(sv[:, None], (1, NU)), np.full((NV, NU), sg)], -1))
v = np.concatenate([P_[0].reshape(-1, 3), P_[1].reshape(-1, 3)])
N_ = NU * NV
f = grid(P_[0]) + [tuple(i + N_ for i in q[::-1]) for q in grid(P_[0])]
for j in range(NU - 1):
    t0 = (NV - 1) * NU + j
    f.append((t0, t0 + 1, t0 + 1 + N_, t0 + N_))
for i in range(NV - 1):
    for j, fl in ((0, 0), (NU - 1, 1)):
        q = (i * NU + j, (i + 1) * NU + j, (i + 1) * NU + j + N_, i * NU + j + N_)
        f.append(q[::-1] if fl else q)
g = Geo(v, f, sharp=180, mat='skin')
nn = g.normals()
if (nn[:N_, 0]).mean() < 0:
    g.f = [q[::-1] for q in g.f]
g.p0 = np.concatenate([Q_[0].reshape(-1, 3), Q_[1].reshape(-1, 3)])
wb = body.weights(np.array([(0, y, z) for y, z in sb]))
g.w = ('fixed', wb[1], np.tile(np.tile(wb[2], (NV, 1)), (2, 1)))


def sail_paint(p, q):
    """A storm sky in three clean bands: chestnut at the foot, deep turquoise, a cream line, an ember hem; ribs of bone colour."""
    u, v = q[:, 0], q[:, 1]
    s_ = np.abs(np.cos(np.pi * NR * u))
    arch = .055 * (1 - s_)
    c = ramp(v, (0, HIDE3), (.30, '#a4541f'), (.55, '#d9772a'))
    c = lay(c, ramp(v, (.40, '#0c5a62'), (.66, TUR), (.90, '#58d6c8')), edge(v - .42 + arch * 2.2, .006))
    c = lay(c, SAND, edge(.014 - np.abs(v - .42 + arch * 2.2), .005))
    c = lay(c, COCOA, edge(v - .885 + arch, .006))
    c = lay(c, SAND, edge(.011 - np.abs(v - .885 + arch), .004))
    k = ((u * NR + .5) % 1) - .5
    d = np.hypot(k * .60, (v - .655) * 1.55)                                  # one painted eye of the river between two ribs
    k2 = ((u * NR) % 1) - .5
    d2 = np.hypot(k2 * .60, (v - .655) * 1.75)
    c = lay(c, COCOA, edge(.150 - d2, .008) * (u > .10) * (u < .90))
    c = lay(c, SAND, edge(.115 - d2, .008) * (u > .10) * (u < .90))
    c = lay(c, EMB, edge(.080 - d2, .008) * (u > .10) * (u < .90))
    w = .040 * (1 - .65 * v)
    return lay(c, ramp(v, (0, HIDE3), (.35, B1), (1, B2)), edge((w - np.abs(k)) * .4, .003))


m.add(painted(g.surface('smooth'), sail_paint))

# ---------------------------------------------------------------- head: jaw, teeth, eyes, the bone crown
jaw = Body(Limb([(0, -.56, 2.900), (0, -.80, 2.880), (0, -1.05, 2.862), (0, -1.30, 2.842), (0, -1.47, 2.832)], [(.150, .030, .070), (.125, .028, .056), (.092, .026, .046), (.090, .026, .044), (.055, .020, .032)], k=.05, bones=['jaw']))
m.add(painted(jaw.mesh(.0290), lambda p, q: lay(lay(np.tile(rgb(SAND), (len(p), 1)), SAND2, smoothstep(-p[:, 2], -2.85, -2.78)), '#8f2a26', edge(p[:, 2] - np.interp(-p[:, 1], [.5, .8, 1.05, 1.3, 1.5], [2.912, 2.895, 2.876, 2.856, 2.842]), .003))))
roof = body
for i, (y, L, r) in enumerate(((-1.50, .085, .021), (-1.42, .125, .026), (-1.32, .090, .022), (-1.21, .080, .020), (-1.10, .105, .023), (-.99, .080, .020), (-.88, .070, .018))):
    x = np.interp(-y, [.8, .96, 1.2, 1.42, 1.53], [.145, .118, .090, .094, .052])
    z0 = np.interp(-y, [.8, .96, 1.2, 1.42, 1.53], [2.995, 2.975, 2.945, 2.905, 2.895])
    spike('head', (x, y, z0 + .012), (.10, .02, -1), L, r, (0, .018, 0), False, sides=9)
for i, (y, L, r) in enumerate(((-1.455, .080, .019), (-1.36, .100, .022), (-1.25, .070, .018), (-1.13, .080, .019), (-1.02, .065, .017))):
    x = np.interp(-y, [.8, 1.05, 1.3, 1.47], [.105, .078, .076, .040])
    z0 = np.interp(-y, [.8, 1.05, 1.3, 1.47], [2.895, 2.876, 2.856, 2.842])
    spike('jaw', (x, y, z0 - .010), (.12, -.02, 1), L, r, (0, .012, 0), False, sides=9)


def eye_paint(p, q):
    d = unit(q)
    a = np.degrees(np.arccos(np.clip(-d[:, 1], -1, 1)))
    x, z = d[:, 0], d[:, 2]
    c = np.tile(rgb('#2a120a'), (len(p), 1))
    c = lay(c, ramp((z + .7) / 1.4, (0, '#fff0a8'), (.5, '#ffc02a'), (1, '#f07a10')), edge((64 - a) * rad(1) * ER, .0015))
    return lay(c, INK, edge(1 - np.hypot(x / .15, z / .70), .05))


SX = unit(np.cross((0, 0, 1), ED))
EU = np.cross(ED, SX)
eb = ball(ER, 28, 18)
eb.v = eb.v[:, [0, 2, 1]] * (1, -1, 1)
eb.p0 = eb.v.copy()
m.add(painted(eb, eye_paint, 'gem').aim(EYE, EU, ED), 'head', mirror=True)


def lid(R, a0, a1, col, tilt, thick=.007):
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


m.add(lid(ER * 1.03, 11, 176, COCOA, 24), 'lid.L', mirror=True)
m.add(lid(ER * 1.02, -30, -176, COCOA, 8, .006), 'head', mirror=True)


def pad(c, n, along, l1, l2, H_, bone=None, paint=None, sq=.80, seg=36, taper=0.0, tail_=0.0, off=0.0, mirror=False, body_=None, mat='bone', fit=True):
    """A smooth shield laid on the body: middle c, outward n, long axis `along`, half sizes l1 (along) and l2 (across), H_ thick in the middle.
    taper narrows the far end. q = (rim 0..1, across -1..1, along -1..1)."""
    B_ = body_ or body
    c, n = V(*c), unit(n)
    e1 = unit(V(*along) - n * (V(*along) @ n)); e2 = np.cross(n, e1)
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    sx, sy = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** sq, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** sq
    wd = 1 - taper * (sx * .5 + .5)
    rows, Q = [], []
    for rr, h in ((.95, -.30), (1, .06), (.985, .34), (.92, .52), (.78, .70), (.58, .87), (.36, .96), (.15, 1)):
        fl = c + np.outer(sx * l1 * rr, e1) + np.outer(sy * l2 * rr * wd, e2)
        if fit:
            b_, n_ = B_.cast(fl + n * .35, -n)
        else:
            b_, n_ = fl, np.tile(n, (seg, 1))
        rows.append(b_ + n * (h * H_ + off))
        Q.append(np.column_stack([np.full(seg, rr), sy * rr, sx * rr]))
    top = rows[-1].mean(0) + n * .01 * H_
    v = np.vstack(rows + [top[None]])
    k = len(rows)
    f = grid(np.array(rows), True) + [((k - 1) * seg + i, (k - 1) * seg + (i + 1) % seg, k * seg) for i in range(seg)]
    g = Geo(v, f, sharp=180, mat=mat)
    if np.cross(v[f[-1][1]] - v[f[-1][0]], v[f[-1][2]] - v[f[-1][0]]) @ n < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.vstack(Q + [[[0, 0, 0]]])
    if paint:
        painted(g.surface('smooth'), paint, mat)
    if bone:
        m.add(g, bone, mirror=mirror)
    else:
        g.w = B_.weights(g.v)
        m.add(g, mirror=mirror)
    return top, n


def bone_plate(sign=None, rim=GOLD):
    def fn(p, q):
        r, x, y = q.T
        c = ramp(1 - r, (0, B1), (.35, B2), (1, B3))
        if sign:
            c = sign(c, r, x, y)
        return lay(c, rim, edge(r - .90, .012)) if rim else c
    return fn


def crown_sign(c, r, x, y):
    """Three strokes of turquoise that run back over the skull, an ember line between them."""
    for x0, w, cc in ((0, .10, TUR), (.42, .075, COCOA)):
        t = np.clip((y + .72) / 1.40, 0, 1)
        c = lay(c, cc, edge(w * np.sqrt(np.clip(4 * t * (1 - t), 0, 1)) - np.abs(np.abs(x) - x0 * (1 - .25 * t)), .02) * (r < .86))
    return c


pad((0, -.74, 3.25), (0, -.18, 1), (0, 1, 0), .40, .135, .055, 'head', bone_plate(crown_sign), taper=-.18, sq=.86)
for d_ in ((.62, .70, .34),):                                              # two long horns, swept back
    spike('head', (.165, -.50, 3.20), d_, .66, .082, (.06, .10, .24))
spike('head', (.215, -.52, 3.02), (.80, .62, -.05), .32, .055, (.02, .06, .05))
m.add(ball((.060, .085, .040), 24, 12).aim((0, -.985, 3.170), unit((0, -.28, 1)), (0, -1, 0)).paint(EMB).tint('#ffd9a0', lambda v, n: smoothstep(n[:, 2], .75, 1) * .4).use('gem').surface('smooth'), 'head')
m.add(ring(1, .15, 32, 8, sharp=180).scale(.064, .089, .09).aim((0, -.985, 3.170), unit((0, -.28, 1)), (0, -1, 0)).paint(GOLD).use('metal').surface('smooth'), 'head')

# ---------------------------------------------------------------- armour of bone
def along_trunk(a, z, h):
    """Points round the trunk: a = angle from the front (+ to his left), z, h = metres above the skin."""
    a, z, h = np.broadcast_arrays(*(np.asarray(q, float) for q in (a, z, h)))
    yc = np.interp(z, [1.44, 1.96, 2.28, 2.56, 2.76], [.20, .07, .01, -.03, -.05])
    d = np.stack([np.sin(a), -np.cos(a), 0 * a], -1)
    c = np.stack([0 * a, yc, z], -1)
    p, n = TR.cast(c + d * .9, -d)
    return p + n * h[..., None], n


TR = Body(trunk, *two(pecs))
for q in (1, -1):                                                          # four pairs of ribs that close over the breast
    for k in range(4):
        a = np.linspace(2.05, .20, 15)
        t = np.linspace(0, 1, 15)
        z = 2.545 - .145 * k - .15 * np.sin(np.pi * t) ** 1.0 + .03 * t
        p, n = along_trunk(q * a, z, .052)
        r = .060 * (1 - .07 * k) * (.55 + .60 * np.sin(np.pi * np.linspace(.10, .86, 15)))
        g = tube(p, np.stack([r, r * .78], 1), 12, 2, up=(0, 0, 1), sharp=180)
        g.p0 = np.column_stack([0 * g.v[:, 0], 0 * g.v[:, 0], np.clip(1 - np.abs(np.arctan2(g.v[:, 0], -g.v[:, 1])) / 2.2, 0, 1)])
        m.add(painted(g.surface('smooth'), lambda p, q: ramp(q[:, 2], (0, B0), (.35, B1), (.7, B2), (1, B3)), 'bone'), 'chest' if k < 3 else 'spine')
sp, sn = along_trunk(np.zeros(9), np.linspace(2.60, 2.00, 9), .055)
g = tube(sp, np.stack([np.array([.095, .092, .080, .066, .060, .056, .050, .040, .022]), np.full(9, .042)], 1), 16, 3, up=(0, 0, 1), sharp=180)
m.add(g.grad(B1, B3, 'z').use('bone').surface('smooth'), 'chest')
JC = sp[1] + V(0, -.050, -.02)
JN = unit(V(0, -1, .22))
m.add(ball((.092, .092, .050), 28, 14).aim(JC, JN, (0, 0, 1)).paint(TUR).tint('#d6fff6', lambda v, n: smoothstep(n @ JN, .75, 1) * .4).use('gem').surface('smooth'), 'chest')
for q in (1, -1):                                                          # the broken ring in small: two halves of gold round the stone
    a = np.radians(np.linspace(14, 166, 17)) * q
    e1, e2 = np.cross(JN, V(1, 0, 0)), V(1, 0, 0)
    p = JC + np.outer(np.cos(a) * .135, e1) + np.outer(np.sin(a) * .135, e2) + JN * .004
    m.add(tube(p, .020 * (.6 + .4 * np.sin(np.linspace(0, np.pi, 17))), 10, 1, sharp=180).paint(GOLD).use('metal').surface('smooth'), 'chest')
# shoulders: a great smooth shell of bone over a smaller one, a gold rim, a horn
def dome(c, n, up_, rx, ry, H_, bone, paint, mirror=True):
    prof = [(.0, 1), (.30, .965), (.55, .86), (.76, .66), (.90, .40), (.975, .15), (1.0, -.02), (.985, -.12), (.94, -.15), (.88, -.08), (.80, .06), (.0, .55)]
    g = lathe(prof, 40, 1, 180)
    r = np.hypot(g.v[:, 0], g.v[:, 1])
    g.p0 = np.column_stack([np.where(g.v[:, 2] > r * .0 - .2, r, r), g.v[:, 0], g.v[:, 1]])
    g.scale(1, 1, 1)
    q = g.p0.copy()
    g.v *= (rx, ry, H_)
    g.p0 = q
    m.add(painted(g.aim(c, n, up_).surface('smooth'), paint, 'bone'), bone, mirror=mirror)


def shoulder_paint(p, q):
    r, x, y = q.T
    c = ramp(1 - r, (0, B1), (.3, B2), (1, B3))
    a = np.arctan2(y, x)
    c = lay(c, TUR, edge(.030 - np.abs(r - .66), .008))
    c = lay(c, COCOA, edge((.17 - np.abs(((a / (2 * np.pi) * 12) % 1) - .5) * .8) * r * .55, .008) * (r > .72) * (r < .86))
    return lay(c, GOLD, edge(r - .925, .008))


SHN = unit(V(.66, -.02, .75))
dome(V(.80, -.02, 2.52), unit(V(.90, -.02, .42)), (0, 0, 1), .275, .290, .20, 'arm1.L', bone_plate(None))
dome(V(.67, -.02, 2.66), SHN, (0, -1, .2), .315, .330, .235, 'arm1.L', shoulder_paint)
spike('arm1.L', V(.67, -.02, 2.66) + SHN * .215, unit(V(.55, .12, .82)), .40, .088, (.10, .04, .10))
# forearms: a bone bracer with two spurs
def cuffs(limb, t0, t1, h0, h1, bone, paint, seg=30, rows=9):
    """A closed shell round a limb from t0 to t1."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    prof = [(0, -.4), (0, .75), (.03, 1.0)] + [(x, 1.0) for x in np.linspace(.12, .88, rows - 6)] + [(.97, 1.0), (1, .75), (1, -.4)]
    P, Q = [], []
    for x, y in prof:
        tt = np.full(seg, (t0 + (t1 - t0) * x) * limb.L)
        c, T = limb.pos(tt), unit(limb._lin(limb.d, tt))
        U_ = unit(limb.up - T * (T @ limb.up)[:, None])
        r = limb._lin(limb.r, tt)
        S = np.cross(T, U_)
        h = (h0 + (h1 - h0) * x) * y
        ru = np.where(np.cos(a) > 0, r[:, 1], r[:, 2])
        P.append(c + U_ * (np.cos(a) * (ru + h))[:, None] + S * (np.sin(a) * (r[:, 0] + h))[:, None])
        Q.append(np.stack([a, np.full(seg, x), np.full(seg, y)], 1))
    P = np.array(P)
    g = outward(Geo(P.reshape(-1, 3), grid(P, True), sharp=180))
    g.p0 = np.array(Q).reshape(-1, 3)
    m.add(painted(g.surface('smooth'), paint, 'bone'), bone, mirror=True)


def bracer(p, q):
    a, x, _ = q.T
    c = ramp(x, (0, B2), (.5, B3), (1, B1))
    c = lay(c, TUR, edge(.055 - np.abs(x - .5 - .085 * zig(a / (2 * np.pi) * 7)), .012))
    c = lay(c, COCOA, edge(.020 - np.abs(np.abs(x - .5) - .235), .008))
    return lay(c, GOLD, edge(np.abs(x - .5) - .415, .008))


cuffs(arm, .615, .930, .040, .030, 'arm2.L', bracer)
for t_ in (.66, .78):
    c, T = arm.pos(np.array([t_ * arm.L]))[0], unit(arm._lin(arm.d, np.array([t_ * arm.L])))[0]
    o_ = unit(V(.95, .10, .10) - T * (V(.95, .10, .10) @ T))
    spike('arm2.L', c + o_ * .165, o_ - T * .55, .24 if t_ < .7 else .19, .048, tuple(-T * .07), True, sides=12)
# greaves and knees
def greave(p, q):
    a, x, _ = q.T
    c = ramp(x, (0, B2), (.5, B3), (1, B1))
    c = lay(c, TUR, edge(.045 - np.abs(x - .5), .010))
    c = lay(c, COCOA, edge(.060 * (1 - np.abs(((a / (2 * np.pi) * 10) % 1) - .5) * 2) - np.abs(x - .5) * .0 - np.abs(np.abs(x - .5) - .19), .010))
    return lay(c, GOLD, edge(np.abs(x - .5) - .425, .008))


cuffs(leg, .745, .955, .030, .026, 'leg2.L', greave)
kc = V(.53, -.42, 1.03)
kt, kn = pad((.53, -.30, 1.04), (.08, -1, .10), (0, 0, -1), .185, .145, .060, 'leg2.L', bone_plate(lambda c, r, x, y: lay(c, TUR, edge(.05 - np.abs(r - .52), .012))), taper=.35, mirror=True)
spike('leg2.L', kt - kn * .012, kn + V(0, 0, .35), .16, .050, (0, -.01, .05), True, sides=12)

# ---------------------------------------------------------------- belt, loincloth, tail rings
WB = Body(trunk, tl, *two(leg))
def ringband(z0, tilt, w, h, seg, paint, mat, bones=None, B_=None):
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    P, Q = [], []
    for x, y in ((-.5, -.3), (-.5, .5), (-.42, .95), (-.2, 1.05), (.2, 1.05), (.42, .95), (.5, .5), (.5, -.3)):
        z = z0 + x * w - tilt * np.cos(a)
        d = np.stack([np.sin(a), -np.cos(a), 0 * a], 1)
        c = np.stack([0 * a, np.interp(z, [1.44, 1.96, 2.28], [.20, .07, .01]), z], 1)
        p, n = (B_ or TR).cast(c + d * .9, -d)
        P.append(p + d * h * y); Q.append(np.stack([a, np.full(seg, x), np.full(seg, y)], 1))
    P = np.array(P)
    g = outward(Geo(P.reshape(-1, 3), grid(P, True), sharp=180))
    g.p0 = np.array(Q).reshape(-1, 3)
    g.w = body.weights(g.v)
    m.add(painted(g.surface('smooth'), paint, mat))


ringband(1.80, .02, .15, .035, 56, lambda p, q: lay(lay(np.tile(rgb(TUR3), (len(p), 1)), SAND, edge(.09 - np.abs(np.abs(((q[:, 0] / (2 * np.pi) * 18) % 1) - .5) * 1.1 - .28 + q[:, 1] * .5), .02)), GOLD, edge(np.abs(q[:, 1]) - .36, .015)), 'cloth')


def cloth_strip(name, x0, y0, z0, L, w0, w1, dirn, bow, parent, paint):
    """A hanging strip of painted hide on two bones."""
    n, k = 15, 13
    t = np.linspace(0, 1, n)
    c = np.stack([x0 + 0 * t, y0 + dirn * (.10 * t + bow * np.sin(np.pi * t * .8)), z0 - L * t], 1)
    s = np.linspace(-1, 1, k)
    w = (w0 + (w1 - w0) * t) / 2
    end = np.sqrt(np.clip(1 - np.maximum(t - .82, 0) ** 2 / .0324 * .85, 0, 1))
    P, Q = [], []
    for sg in (1, -1):
        rows = np.array([[c[i] + V(s_ * w[i] * end[i], -dirn * (.05 * s_ ** 2 * w[i] * 4 * .5 + .010 * math.cos(s_ * 7) * t[i]) + dirn * sg * .012, -.05 * L * (1 - s_ ** 2) * smoothstep(t[i], .7, 1)) for s_ in s] for i in range(n)])
        P.append(rows); Q.append(np.stack([np.tile(s, (n, 1)), np.tile(t[:, None], (1, k)), np.full((n, k), sg)], -1))
    v = np.concatenate([P[0].reshape(-1, 3), P[1].reshape(-1, 3)])
    N = n * k
    f = grid(P[0]) + [tuple(i + N for i in q[::-1]) for q in grid(P[0])]
    rim = [j for j in range(k)] + [i * k + k - 1 for i in range(1, n)] + [(n - 1) * k + j for j in range(k - 2, -1, -1)] + [i * k for i in range(n - 2, 0, -1)]
    for i in range(len(rim)):
        a_, b_ = rim[i], rim[(i + 1) % len(rim)]
        f.append((b_, a_, a_ + N, b_ + N))
    g = outward(Geo(v, f, sharp=180, mat='cloth'))
    g.p0 = np.concatenate([q.reshape(-1, 3) for q in Q])
    C = m.chain(name, [c[0], c[n // 2], c[-1]], parent)
    f_ = g.p0[:, 1]
    w1_ = smoothstep(f_, .02, .28); w2_ = smoothstep(f_, .38, .70)
    g.w = ('fixed', [parent, *C], np.stack([1 - w1_, w1_ * (1 - w2_), w1_ * w2_], 1))
    m.add(painted(g.surface('smooth'), paint, 'cloth'))
    return C


def loin(p, q):
    x, t = np.abs(q[:, 0]), q[:, 1]
    c = ramp(t, (0, '#7d2413'), (1, '#a93a1a'))
    for i in range(4):
        c = lay(c, SAND if i % 2 else TUR, edge(.030 - np.abs(t - .26 - .15 * i - .13 * x), .006) * (x < .66))
    c = lay(c, SAND, edge(.02 - np.abs(x - .77), .012))
    c = lay(c, GOLD, edge(np.maximum(x - .87, t - .955), .010))
    return np.where((q[:, 2] > 0)[:, None], c, rgb('#5a2412'))


FRONT_ = cloth_strip('loin', 0, -.255, 1.80, .88, .40, .50, -1, .05, 'hips', loin)
f_b = V(0, -.300, 1.80)
m.add(lathe([(0, -.03), (.125, -.03), (.140, 0), (.125, .040), (.085, .062), (0, .070)], 30, 2, 180).aim(f_b, (0, -1, .05), (0, 0, 1)).paint(GOLD).use('metal').surface('smooth'), 'hips')
m.add(ball((.066, .066, .035), 22, 11).aim(f_b + V(0, -.062, 0), (0, -1, .05)).paint(EMB).tint('#ffd9a0', lambda v, n: smoothstep(-n[:, 1], .75, 1) * .4).use('gem').surface('smooth'), 'hips')
for t_, r_ in ((.50, 1), (.80, 1)):                                        # gold rings on the tail, bone spikes behind them
    c, T = tl.pos(np.array([t_ * tl.L]))[0], unit(tl._lin(tl.d, np.array([t_ * tl.L])))[0]
    r0 = tl._lin(tl.r, np.array([t_ * tl.L]))[0]
    b_ = tail[int(np.argmin([np.linalg.norm((m.bones[q][0] + m.bones[q][1]) / 2 - c) for q in tail]))]
    for dd, k in ((-.050, 1.03), (.050, 1.0)):
        m.add(ring(1, .16, 36, 9, sharp=180).scale(r0[0] * k + .012, r0[1] * k + .012, .16).aim(c + T * dd, T, (0, 0, 1)).paint(GOLD).use('metal').surface('smooth'), b_)
for i, t_ in enumerate((.60, .68, .76, .87, .94)):
    c, T = tl.pos(np.array([t_ * tl.L]))[0], unit(tl._lin(tl.d, np.array([t_ * tl.L])))[0]
    r0 = tl._lin(tl.r, np.array([t_ * tl.L]))[0]
    U_ = unit(V(0, 0, 1) - T * T[2])
    b_ = tail[int(np.argmin([np.linalg.norm((m.bones[q][0] + m.bones[q][1]) / 2 - c) for q in tail]))]
    spike(b_, c + U_ * r0[1] * .90, U_ + T * .55, .24 - .028 * i, .060 - .006 * i, tuple(T * .05), False, mirror=False, sides=12)

# ---------------------------------------------------------------- the ring of the fused: gold light, broken by the sail into two halves
RC, RR = V(0, .44, 2.80), 1.04
for q, n_ in ((1, 'ringL'), (-1, 'ringR')):
    m.bone(n_, tuple(RC), tuple(RC + V(0, 0, .3)), 'chest')
    a = np.radians(np.linspace(15, 165, 49)) * q
    d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    t = np.linspace(0, 1, 49)
    e_ = np.sqrt(np.clip(np.minimum(t, 1 - t) / .04, .05, 1))
    m.add(tube(RC + d[1:-1:2] * RR, .032, 10, 2, sharp=180).paint('#ffd257').use('glow:#ffcc45').surface('smooth'), n_)
    for dr in (-.075, .075):                                               # two rails of gold that hold the light
        m.add(tube(RC + d[1:-1:2] * (RR + dr), .018, 8, 2, sharp=180).paint(GOLD).use('metal').surface('smooth'), n_)
    for j in range(5):                                                     # clasps
        i = (1, 12, 24, 36, 47)[j]
        o = RC + d[i] * RR
        m.add(ball((.046, .042, .118) if j % 4 else (.050, .048, .112), 14, 8).aim(o, d[i], (0, -1, 0)).paint(GOLD).use('metal').surface('smooth'), n_)
        if j == 2:                                                         # one rounded tooth of bone at the widest place
            spike(n_, o + d[i] * .10, d[i], .24, .052, (0, 0, .04), False, mirror=False, sides=14)

# ---------------------------------------------------------------- the axe: two halves of one stone, bound in gold. Its shaft runs along Z, the blades look along Y
AO = V(0, -.95, 1.75)
m.bone('axe', tuple(AO), tuple(AO + V(0, 0, .4)), 'root')
ax = lambda *p: AO + V(*p)
Z0, Z1 = -1.25, 1.62
t = np.linspace(0, 1, 23)
sh_ = tube([ax(0, .018 * math.sin(k * 7), Z0 + (Z1 - Z0) * k) for k in t], .052 + .006 * np.cos(t * 2 * np.pi * 4), 14, 1, sharp=180)
sh_.p0 = sh_.v - AO
m.add(painted(sh_.surface('smooth'), lambda p, q: lay(ramp(.5 + .5 * np.sin(q[:, 2] * 5), (0, '#3a1b0d'), (1, '#6b3518')), '#8a3318', edge(.03 - np.abs(((q[:, 2] + np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi) * .11) % .11) - .055), .004) * ((np.abs(q[:, 2] + .62) < .24) | (np.abs(q[:, 2] - .18) < .24))), 'skin'), 'axe')
for z in (-1.16, -.88, -.36, -.08, .44, .72):
    m.add(lathe([(.050, -.035), (.074, -.030), (.080, 0), (.074, .030), (.050, .035)], 20, 1, 180).aim(ax(0, 0, z), (0, 0, 1)).paint(GOLD).use('metal').surface('smooth'), 'axe')
spike('axe', ax(0, 0, Z0 + .03), (0, 0, -1), .26, .066, (0, 0, 0), True, mirror=False)
# one half of the head: a thick lens of stone with a round rolled edge
EC = spline(np.array([(.16, 1.60), (.42, 1.76), (.74, 1.72), (.90, 1.40), (.935, 1.10), (.90, .80), (.74, .48), (.42, .44), (.16, .60)]), 5)
RT = np.stack([np.full(len(EC), .075), np.linspace(1.46, .74, len(EC))], 1)
ne = len(EC)
sv_ = np.array([0, .12, .26, .40, .54, .68, .80, .90, .965, 1.0])


def half(s_, i, sg):
    y, z = RT[i] * (1 - s_) + EC[i] * s_
    k = min(1, 2.2 * min(i, ne - 1 - i) / (ne - 1) + .42)
    th = (.150 * (1 - s_) ** 1.1 + .058 + .018 * math.exp(-((s_ - .80) / .07) ** 2)) * math.sqrt(max(1 - max(s_ - .86, 0) ** 2 / .0197, 0)) * k
    return V(sg * th, y, z)


rows, Q = [], []
for sg, ss in ((1, sv_), (-1, sv_[::-1][1:])):
    for s_ in ss:
        rows.append(np.array([half(s_, i, sg) for i in range(ne)])); Q.append(np.column_stack([np.full(ne, s_), np.linspace(0, 1, ne), np.full(ne, sg)]))
P = np.array(rows)
nr_ = len(rows)
v = P.reshape(-1, 3)
f = grid(P)
for e_ in (0, ne - 1):
    for j in range(nr_ // 2):
        k = nr_ - 1 - j
        q4 = tuple(dict.fromkeys((j * ne + e_, (j + 1) * ne + e_, (k - 1) * ne + e_, k * ne + e_)))
        if len(q4) > 2:
            f.append(q4 if e_ == 0 else q4[::-1])


def stone_paint(p, q):
    s_, t = q[:, 0], q[:, 1]
    loc = np.column_stack([p[:, 1] - AO[1], p[:, 2] - AO[2] - 1.10])
    y, z = np.abs(loc[:, 0]), loc[:, 1]
    c = ramp(s_, (0, '#4a2f20'), (.45, '#80583c'), (.80, '#b48a62'), (.84, '#e2d2ba'), (1, '#fff8ea'))
    c = lay(c, GOLD, edge(.012 - np.abs(s_ - .815), .004) * (t > .03) * (t < .97))
    d = np.hypot(y - .47, z)
    c = lay(c, '#3c2a22', edge(.215 - d, .005))
    c = lay(c, TUR, edge(coil(y - .47, z, .175, 2.0, .023), .005))
    c = lay(c, GOLD, edge(.010 - np.abs(d - .205), .004))
    return c


for q, n_ in ((1, 'axeF'), (-1, 'axeB')):
    m.bone(n_, tuple(ax(0, 0, 1.1)), tuple(ax(0, -.3 * q, 1.1)), 'axe')
    g = Geo(v * (1, -q, 1) + AO, [x[::-1] for x in f] if q > 0 else f, mat='bone', sharp=180)
    vol = sum(np.dot(g.v[x[0]] - AO, np.cross(g.v[x[1]] - AO, g.v[x[2]] - AO)) for x in g.f)
    if vol < 0:
        g.f = [x[::-1] for x in g.f]
    g.p0 = np.vstack(Q)
    m.add(painted(g.surface('smooth'), stone_paint, 'bone'), n_)
    # the seam of light where the two halves meet
m.add(tube([ax(0, 0, .56), ax(0, 0, .85), ax(0, 0, 1.35), ax(0, 0, 1.66)], [.060, .078, .078, .050], 14, 4, sharp=180).paint('#ffd257').use('glow:#ffcc45').surface('smooth'), 'axe')
for z, w_ in ((1.42, .165), (.78, .165)):                                  # two broad bands of gold bind them
    s_ = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    sq_ = np.stack([np.sign(np.cos(s_)) * np.abs(np.cos(s_)) ** .7 * .215, np.sign(np.sin(s_)) * np.abs(np.sin(s_)) ** .7 * .265], 1)
    rows = [np.column_stack([sq_ * (1 + k), np.full(36, z + dz)]) + AO for k, dz in ((-.16, -.055), (.0, -.058), (.05, -.035), (.06, 0), (.05, .035), (.0, .058), (-.16, .055))]
    P = np.array(rows)
    m.add(outward(Geo(P.reshape(-1, 3), grid(P, True), sharp=180)).paint(GOLD).use('metal').surface('smooth'), 'axe')
    for q in (1, -1):
        m.add(ball((.050, .050, .026), 18, 9).aim(ax(q * .222, 0, z), (q, 0, 0)).paint(TUR).tint('#d6fff6', lambda v, n: smoothstep(np.abs(n[:, 0]), .75, 1) * .4).use('gem').surface('smooth'), 'axe')
spike('axe', ax(0, 0, 1.60), (0, 0, 1), .30, .070, (0, 0, 0), True, mirror=False)

# ================================================================ motion: both hands hold the axe, wherever it goes
LEGS = [('L', ('leg1.L', 'leg2.L', 'foot.L')), ('R', ('leg1.R', 'leg2.R', 'foot.R'))]
GRIP = {'R': .20, 'L': -.62}                                               # places on the shaft (z) for the hands


class War(Motion):
    slack = 0.0

    def solve(s, c):
        L, W = super().solve(c)
        B = s.m.bones
        Ra, Pa, _ = W['axe']
        for q, sx in (('L', 1), ('R', -1)):
            up, lo, ha = (f'{n}.{q}' for n in ('arm1', 'arm2', 'hand'))
            slide = s.val(c, 'grip' + q)[1]                               # loc z: slides along the shaft; loc x: 0 holds, 1 lets go
            G = Pa + Ra @ V(0, 0, GRIP[q] + slide[2])
            axis = Ra @ V(0, 0, 1)
            S = W[up][1]
            Rc = W['chest'][0]
            elbow = S + Rc @ V(sx * .34, .20, -.40)
            fw = G - elbow
            fw = unit(fw - axis * (fw @ axis))
            r0 = np.stack([V(0, -1, 0), V(0, 0, 1), np.cross(V(0, -1, 0), V(0, 0, 1))], 1)
            r1 = np.stack([fw, axis, np.cross(fw, axis)], 1)
            Rh = r1 @ r0.T
            T = G - Rh @ (GR * (sx, 1, 1))
            free = float(slide[0])
            if free > 0:                                                    # an open pose of its own for this hand: loc of 'hand<q>'
                ro, lo_, _ = s.val(c, 'reach' + q)
                T = T * (1 - free) + lo_ * free
            P, K, E = B[up][0], B[lo][0], B[ha][0]
            a, b = np.linalg.norm(K - P), np.linalg.norm(E - K)
            d = T - S
            D = np.clip(np.linalg.norm(d), abs(a - b) + 1e-3, (a + b) * .9985)
            if free <= 0:
                War.slack = max(War.slack, np.linalg.norm(d) - D)
            u = unit(d)
            pole = Rc @ unit(V(sx * .75, .55, -.55))
            pole = unit(pole - u * (u @ pole))
            x = (a * a + D * D - b * b) / (2 * D)
            K2 = S + u * x + pole * math.sqrt(max(a * a - x * x, 0))
            E2 = S + u * D
            nr = np.cross(K - P, E - K); n2 = np.cross(K2 - S, E2 - K2)
            W1 = frame_of(K2 - S, n2) @ frame_of(K - P, nr).T
            W2 = frame_of(E2 - K2, n2) @ frame_of(E - K, nr).T
            pr = Rc
            for n, R in ((up, W1), (lo, W2), (ha, Rh)):
                L[n] = (pr.T @ R, L[n][1], L[n][2]); pr = R
            W = s.fk(L)
        return L, W


base = {'hips': dict(loc=(0, .02, -.05), rot=(5, 0, -7)), 'spine': (1, 0, -3), 'chest': (-1, 0, -4), 'neck': (-3, 0, 7), 'head': (-3, 0, 7), 'jaw': (10, 0, 0),
        'footL': dict(loc=(.08, -.22, 0), rot=(0, 0, 10)), 'footR': dict(loc=(-.10, .22, 0), rot=(0, 0, -26)),
        'axe': dict(loc=(-.20, .06, .13), rot=(14, -46, 0))}
mo = War(m, base, legs=[('foot' + n, b) for n, b in LEGS], chains=[(tail, 8.0, 4.5, .35), (FRONT_, 6.0, 4.5, .5)])
print('claw lands: slack in the ready pose', round(War.slack, 3))

# ================================================================ effects
GLOW, WHITE_, DUST, TG = '#ffc23a', '#fff8df', '#e3b37c', '#2fd6c8'
ROOT = lambda n, h, par='root': m.bone(n, tuple(h), tuple(V(*h) + V(0, 0, .1)), par)
for n in (*(f'fx_cut{i}' for i in range(4)), 'fx_star', 'fx_wave1', 'fx_wave2', 'fx_crack', 'fx_roar0', 'fx_roar1', 'fx_roar2', 'fx_shield', 'fx_coil', 'fx_guard1', 'fx_guard2', 'fx_block', 'fx_blockring',
          'fx_burst', 'fx_burst2', 'fx_sun', *(f'fx_dust{i}' for i in range(4)), *(f'fx_flame{i}' for i in range(6))):
    ROOT(n, (0, 0, .05))
CHIPS = [f'chip{i}' for i in range(7)]
for i, n in enumerate(CHIPS):                                              # pieces of the ground that the blow throws up; they wait inside the body
    h = V(-3 + i, 7.0, 1.0)
    m.bone(n, tuple(h), tuple(h + V(0, 0, .2)), 'chest')
    k = (1.3, .9, 1.15, .8, 1.25, .95, 1.05)[i]
    g = Body(Ell(h, (.17 * k, .15 * k, .13 * k), k=.07), Ell(h + V(.08, .03, .03) * k, (.11 * k, .12 * k, .11 * k), k=.07)).mesh(.075)
    m.add(painted(g, lambda p, q: ramp((p[:, 2] - .85) / .30, (0, '#5b3119'), (.6, '#9a5c30'), (1, '#dba368')), 'bone'), n)
mo = War(m, {**base, **{n: dict(loc=tuple(V(0, .1, 2.3) - m.bones[n][0]), scale=.002) for n in CHIPS}}, legs=[('foot' + n, b) for n, b in LEGS], chains=[(tail, 8.0, 4.5, .35), (FRONT_, 6.0, 4.5, .5)])


def free(W, name, P, R=np.eye(3), k=1.0):
    """A bone that leaves its parent: placed at P in the world."""
    par = m.bones[name][2]
    Rp, Pp, kp = W[par]
    return Rp.T @ R, Rp.T @ (np.asarray(P) - Pp) / kp - (m.bones[name][0] - m.bones[par][0]), k / kp


AX0 = base['axe']


class Keys(dict):
    def at(s, f, **k):
        for n, x in k.items():
            s.setdefault(f, {})[n.replace('__', '.')] = x

    def body(s, f, x=0, y=0, z=0, pitch=0, roll=0, yaw=0, spine=(0, 0, 0), chest=(0, 0, 0), neck=None, head=None, jaw=None):
        s.at(f, hips=dict(loc=(x, y, z), rot=(pitch, roll, yaw)), spine=spine, chest=chest)
        for n, v in dict(neck=neck, head=head, jaw=jaw).items():
            if v is not None:
                s.at(f, **{n: (v, 0, 0) if np.isscalar(v) else v})

    def axe(s, f, pos, rot):
        """The axe at a true place with a true rotation."""
        s.at(f, axe=dict(loc=tuple(V(*pos) - AO - V(*AX0['loc'])), rot=tuple(V(*rot) - V(*AX0['rot']))))

    def foot(s, f, leg, x=0, y=0, z=0, pitch=0, yaw=0):
        s.at(f, **{'foot' + leg: dict(loc=(x, y, z), rot=(pitch, 0, yaw))})

    def step(s, f0, f1, leg, a, b, h=.22):
        s.foot(f0, leg, *a); s.foot((f0 + f1) / 2, leg, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h, 26); s.foot(f1, leg, *b)

    def tail(s, f, *a, z=()):
        z = tuple(z) + (0,) * 6
        for i, (b, x) in enumerate(zip(tail, a)):
            s.at(f, **{b: (x, 0, z[i])})


def lids(a):
    e = Matrix.Rotation(rad(a), 3, Vector(-SX)).to_euler('XYZ')
    return both('lid', *(math.degrees(q) for q in e))


REST_AXE = (tuple(AO + V(*AX0['loc'])), AX0['rot'])
RING = {'ringL': 1, 'ringR': -1}


def rings(W, f, w, P, k=1.0, spin=0.0, side=.9, tip=0.0):
    """The two halves leave his back (w = 0) and close round P (w = 1), each going round its own side of him."""
    out = {}
    Rc, Pc, _ = W['chest']
    home = Rc @ (RC - m.bones['chest'][0]) + Pc
    qa = Matrix(Rc.tolist()).to_quaternion()
    for n, sx in RING.items():
        R1 = rotm(tip, spin, 0)
        q = np.array(qa.slerp(Matrix(R1.tolist()).to_quaternion(), w).to_matrix())
        p = home * (1 - w) + V(*P) * w + V(sx * side * math.sin(math.pi * w), 0, 0)
        out[n] = free(W, n, p, q, 1 + (k - 1) * w)
    return out


away = lambda W: {n: free(W, n, W['chest'][1], k=.002) for n in CHIPS}

# ================================================================ idle: he breathes like a forge; the ring hangs in the air behind him
IL = 90


def idle(f):
    w = 2 * math.pi * f / IL
    o = {'hips': dict(loc=(0, 0, .018 * math.sin(2 * w))), 'spine': (1.0 * math.sin(2 * w - .3), 0, 1.0 * math.sin(w)), 'chest': (1.8 * math.sin(2 * w - .6), 0, 1.4 * math.sin(w - .2)), 'neck': (-1.4 * math.sin(2 * w - .8), 0, 3 * math.sin(w - .3)),
         'head': (-1.4 * math.sin(2 * w - 1.0), 2 * math.sin(w - .6), 5 * math.sin(w - .5)), 'jaw': (3 + 3 * math.sin(2 * w - .4), 0, 0), 'axe': dict(loc=(0, 0, .022 * math.sin(2 * w - .5)), rot=(1.2 * math.sin(2 * w - .6), 1.0 * math.sin(w), 0)),
         'ringL': dict(loc=(.012 * math.sin(2 * w), 0, .022 * math.sin(2 * w - 1.2)), rot=(0, 1.2 * math.sin(2 * w), 0)), 'ringR': dict(loc=(-.012 * math.sin(2 * w), 0, .022 * math.sin(2 * w - 1.2)), rot=(0, -1.2 * math.sin(2 * w), 0))}
    for i, b in enumerate(tail):
        o[b] = (1.4 * math.sin(2 * w - .5 * i), 0, 4.6 * math.sin(w - .5 * i))
    return o


K = Keys()
for f, a in ((28, 0), (32, 60), (33, 60), (37, 0), (70, 0), (74, 60), (75, 60), (79, 0)):
    K.setdefault(f, {}).update(lids(a))
IDLE = mo.clip('idle', IL, K, live=idle, loop=True)

# ================================================================ attack: he roars, and the axe comes down with the whole body
K = Keys()
L, HITF = 84, 38
O_ = (0, 0)
K.body(7, 0, .06, -.12, 6, 0, -8, (6, 0, -4), (5, 0, -6), 10, 8, -6)
K.axe(7, (-.05, -.74, 1.62), (30, -52, 0))
K.body(13, 0, .10, .04, -10, 0, 0, (-8, 0, 0), (-10, 0, 0), -6, -10, 26); K.body(19, 0, .12, .05, -11, 0, 0, (-9, 0, 0), (-11, 0, 0), -6, -12, 28)
K.axe(13, (-.10, -.66, 1.98), (6, -58, 0)); K.axe(18, (-.08, -.62, 2.10), (-4, -50, 0))
K.tail(13, -4, -4, -3, -2, 0, 0); K.tail(19, -5, -5, -3, -2, 0, 0)
K.body(25, 0, -.10, -.22, 2, 0, -10, (-2, 0, -6), (-8, 0, -8), -2, 0, 8)
K.axe(25, (-.12, -.62, 2.92), (-48, -20, 0))
K.body(31, 0, -.95, .34, -6, 0, 0, (-10, 0, 0), (-16, 0, 0), 4, 8, 14)
K.axe(31, (0, -1.22, 3.52), (-66, 0, 0))
K.axe(35, (0, -2.10, 2.95), (28, 0, 0))
K.body(HITF, 0, -1.72, -.42, 24, 0, 0, (14, 0, 0), (16, 0, 0), -20, -14, 24); K.body(41, 0, -1.74, -.47, 26, 0, 0, (15, 0, 0), (17, 0, 0), -20, -14, 20); K.body(50, 0, -1.72, -.44, 25, 0, 0, (14, 0, 0), (16, 0, 0), -22, -15, 10)
K.axe(HITF, (0, -2.62, 1.22), (121, 0, 0)); K.axe(41, (0, -2.62, 1.17), (123, 0, 0)); K.axe(50, (0, -2.60, 1.18), (122, 0, 0))
K.tail(28, 8, 6, 4, 2, 0, 0); K.tail(35, 14, 10, 8, 6, 4, 2); K.tail(HITF + 3, -8, -5, -3, -1, 0, 0); K.tail(50, -6, -4, -3, -1, 0, 0)
FL_, FR_ = (0, -1.95, 0), (0, -1.55, 0)
K.foot(24, 'L'); K.foot(26, 'R'); K.foot(31, 'L', 0, -1.25, .55, 34); K.foot(32, 'R', 0, -.85, .50, 44); K.foot(HITF - 1, 'L', *FL_); K.foot(HITF, 'R', *FR_)
K.foot(54, 'L', *FL_); K.foot(52, 'R', *FR_)
K.step(52, 60, 'R', FR_, (0, -.35, 0)); K.step(57, 66, 'L', FL_, (0, -.55, 0)); K.step(64, 71, 'R', (0, -.35, 0), (0, 0, 0)); K.step(69, 76, 'L', (0, -.55, 0), (0, 0, 0))
K.body(56, 0, -1.30, -.18, 10, 0, 0, (6, 0, 0), (4, 0, 0), -6, -4, 4); K.body(66, 0, -.42, -.10, 4, 0, 0, (2, 0, 0), (2, 0, 0), 0, 0, 0); K.body(76, 0, 0, -.05, 2)
K.axe(56, (-.02, -2.02, 1.62), (78, -12, 0)); K.axe(66, (-.06, -1.34, 1.84), (30, -42, 0)); K.axe(76, tuple(V(*REST_AXE[0]) + V(0, 0, -.05)), REST_AXE[1])
K.tail(60, 4, 3, 2, 1, 0, 0)
for f, a in ((5, 0), (12, 26), (30, 24), (50, 24), (58, 0)):
    K.setdefault(f, {}).update(lids(a))
BLOW = V(0, -3.55, .04)
CH = [(rad(-90 + a), v, u) for a, v, u in ((-150, .8, 3.0), (-100, 1.1, 3.6), (-52, .9, 4.2), (0, 1.2, 3.4), (50, .95, 4.0), (104, 1.1, 3.2), (155, .8, 3.7))]


def chips(f, W):
    out = away(W)
    t = (f - HITF) / 30
    if 0 < t < .80:
        for (a, v, u), n in zip(CH, CHIPS):
            k = min(1, t * 9) * (1 - float(smoothstep(t, .64, .79)))
            p = BLOW + V(math.cos(a), math.sin(a), 0) * (.35 + v * min(t, .66) * 1.8)
            z = max(u * t - 5.6 * t * t, 0) if t < u / 5.6 else .10 * abs(math.sin((t - u / 5.6) * 14)) * max(0, 1 - (t - u / 5.6) * 5)
            out[n] = free(W, n, p * V(1, 1, 0) + V(0, 0, .12 + z), rotm(200 * min(t, .62) * v, 0, 90 * min(t, .6)), max(k, .002))
    return out


War.slack = 0
WORLD = mo.clip('attack', L, K, after=chips, hit=HITF)
at_ = lambda W, b, p: W[b][0] @ (np.asarray(p) - m.bones[b][0]) + W[b][1]
EDGE, NECK = ax(0, -.90, 1.10), ax(0, -.10, 1.10)
print('claw lands: the edge at the blow', at_(WORLD[HITF], 'axeF', EDGE).round(2), 'lowest', min(float(at_(w, 'axeF', EDGE)[2]) for w in WORLD).__round__(2), 'slack', round(War.slack, 3))


def anchor(name, p):
    m.bones[name] = (V(*p), V(*p) + V(0, 0, .1), m.bones[name][2])


def trail(names, W, f0, f1, cols=(GLOW, WHITE_, '#ff9a2a', '#c4541a'), pin=NECK):
    """A band of light along the true path of the blade."""
    n_ = len(names)
    fr = np.linspace(f0, f1, 14 * n_ + 1)
    F = np.arange(f0 - 2, f1 + 3)
    E_ = [np.array([at_(W[min(max(f, 0), len(W) - 1)], 'axeF', x) for f in F]) for x in (EDGE, pin)]
    pa, pb = (np.stack([pchip(F.astype(float), e[:, i], fr) for i in range(3)], 1) for e in E_)
    kk = np.linspace(0, 1, len(fr))
    for i, nm in enumerate(names):
        s_ = slice(14 * i, 14 * i + 15)
        a, b, k = pa[s_], pb[s_], kk[s_][:, None]
        P = np.stack([a + (a - b) * .10, a, a + (b - a) * (.20 + .25 * k), a + (b - a) * (.40 + .80 * k)])
        al = np.minimum(1, k[:, 0] ** .6 * 1.05)
        anchor(nm, a.mean(0))
        m.add(fxgeo(P.reshape(-1, 3), grid(P), [cols[0]] * 15 + ['#ffe9a8'] * 15 + [cols[2]] * 15 + [cols[3]] * 15, np.concatenate([al * .5, al, al * .8, al * 0])), nm)


trail([f'fx_cut{i}' for i in range(4)], WORLD, 29, HITF)
tilt = lambda g: g.aim((0, 0, 0), (0, .53, .85), (0, -.85, .53))


def curls(name, c, R, n=6, col=GLOW, w=.15, up=.55, turn=1.15, al=.95, mid=WHITE_):
    for j in range(n):
        a = 2 * math.pi * j / n + .3 + np.linspace(0, turn, 9)
        q = R * (.55 + .75 * np.linspace(0, 1, 9) ** 1.2)
        P = np.stack([q * np.cos(a), q * np.sin(a), .02 + R * up * np.linspace(0, 1, 9) ** 2], 1) + V(*c)
        m.add(ribbon(P, R * w, (0, 0, 1), col, mid, al, (.25, 1), 3), name)


for n in ('fx_star', 'fx_wave1', 'fx_wave2', 'fx_crack'):
    anchor(n, BLOW)
m.add(tilt(star(1.70, .28, 4, 45, '#ffffff', GLOW)).move(*(BLOW + V(0, 0, .4))), 'fx_star')
m.add(tilt(star(1.15, .28, 4, 0, '#ffffff', TG)).move(*(BLOW + V(0, -.02, .42))), 'fx_star')
m.add(hoop(1.30, .30, GLOW, WHITE_, 1, 64).move(*BLOW), 'fx_wave1')
m.add(hoop(1.95, .15, TG, '#eafffb', .95, 72).move(*(BLOW + V(0, 0, .01))), 'fx_wave2')
for j in range(7):                                                         # seams of gold light that open in the ground
    a = 2 * math.pi * j / 7 - math.pi / 2
    d, s_ = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
    k = 1.25 if j == 0 else 1.0
    P = [BLOW + d * .30 * k, BLOW + d * .85 * k + s_ * .13, BLOW + d * 1.40 * k - s_ * .09, BLOW + d * 2.0 * k + s_ * .10]
    m.add(ribbon(P, .095, (0, 0, 1), GLOW, WHITE_, 1, (1, .9), 5), 'fx_crack')
for i in range(6):                                                         # tongues of gold fire round the blow
    a = 2 * math.pi * i / 6 + .3
    o = BLOW + V(math.cos(a), math.sin(a), 0) * .72
    anchor(f'fx_flame{i}', o)
    h = 1.05 + .25 * (i % 2)
    s_ = 1 if i % 2 else -1
    for kw, cols, al in ((1, ('#ffe08a', '#ffab2a', '#d8501a'), .8), (.5, ('#fffaf0', '#fff0b8', '#ffd257'), .95)):
        hh = h * (1 if kw == 1 else .66)
        g = tube([o, o + V(s_ * .10, 0, .30 * hh), o + V(-s_ * .08, 0, .66 * hh), o + V(s_ * .06, 0, hh)], np.array([.10, .20, .12, .004]) * kw * 1.15, 10, 4, sharp=180)
        t = np.clip((g.v[:, 2] - o[2]) / hh, 0, 1)
        g.col[:, :3] = ramp(t, (0, cols[0]), (.5, cols[1]), (1, cols[2])); g.col[:, 3] = al * (1 - .75 * t ** 1.5)
        m.add(g.use('fx'), f'fx_flame{i}')
for i in range(3):                                                         # the roar: rings that widen before his jaws
    m.add(hoop(.42, .055, GLOW if i != 1 else TG, WHITE_, .9, 48).rot(90, 0, 0).move(0, 0, .05), f'fx_roar{i}')
for i in range(4):
    curls(f'fx_dust{i}', (0, 0, 0), .55, 6, DUST, .16, .42, .7, .85, '#fff0d8')
mouth = lambda f: at_(WORLD[f], 'head', V(0, -1.60, 2.90))
feet = lambda f, q: WORLD[f][f'foot.{q}'][1] * V(1, 1, 0) + V(0, -.25, 0)
fx = []
for i in range(3):
    f0, p0 = 12 + 3 * i, mouth(16)
    fx.append(dict(bone=f'fx_roar{i}', start=f0, peak=f0 + 8, hold=f0 + 8, end=f0 + 12, scale=lambda f, f0=f0: .6 + .16 * (f - f0), loc=lambda f, f0=f0, p0=p0: tuple(p0 + V(0, -.12 * (f - f0), .02 * (f - f0)) - V(0, 0, .05))))
for i, (f, q) in enumerate(((26, 'L'), (HITF, 'L'), (HITF, 'R'), (66, 'L'))):
    p0 = feet(f, q)
    fx.append(dict(bone=f'fx_dust{i}', start=f - 1, peak=f + 5, hold=f + 6, end=f + 12, loc=tuple(p0)))
for i in range(4):
    f = 29 + (HITF - 29) * (i + .5) / 4
    fx.append(dict(bone=f'fx_cut{i}', start=f - 1.5, peak=f, hold=HITF + 3 + i * .7, end=HITF + 8 + i * .7))
fx += [dict(bone='fx_star', start=HITF - 2, peak=HITF, hold=HITF + 2, end=HITF + 8, scale=1.1), dict(bone='fx_wave1', start=HITF - 1, peak=HITF + 5, hold=HITF + 6, end=HITF + 13, scale=1.2),
       dict(bone='fx_wave2', start=HITF, peak=HITF + 8, hold=HITF + 9, end=HITF + 17, scale=1.15), dict(bone='fx_crack', start=HITF - 1, peak=HITF + 4, hold=HITF + 14, end=HITF + 22)]
for i in range(6):
    s0 = HITF + (i % 3)
    fx.append(dict(bone=f'fx_flame{i}', start=s0 - 1, peak=s0 + 4, hold=s0 + 9, end=s0 + 17, scale=lambda f, i=i: (1, 1, 1 + .14 * math.sin(f * 1.1 + i))))
mo.clip('attack', L, K, after=chips, fx=fx, hit=HITF)

# ================================================================ defend: the axe across his body, and the two halves of the ring close before it
K = Keys()
DL, GA, GB = 70, 14, 50
SP = V(0, -1.42, 2.02)
CROSS = ((.06, -.84, 2.02), (90, 0, -90))
K.body(5, 0, .02, -.04, 2, 0, -4, (2, 0, 0), (2, 0, 0), -4, -4, 10)
K.axe(6, (.0, -.82, 1.98), (52, -26, -44))
K.body(12, 0, .10, -.30, 4, 0, 6, (4, 0, 2), (4, 0, 4), 2, 0, -8); K.body(25, 0, .10, -.29, 4, 0, 6, (4, 0, 2), (4, 0, 4), 2, 0, -8)
K.body(29, 0, .30, -.36, -2, 0, 6, (2, 0, 2), (1, 0, 4), 4, 2, 6); K.body(38, 0, .12, -.30, 4, 0, 6, (4, 0, 2), (4, 0, 4), 2, 0, -6); K.body(GB, 0, .10, -.29, 4, 0, 6, (4, 0, 2), (4, 0, 4), 2, 0, -8)
for f, dy in ((12, 0), (25, 0), (29, .19), (38, .02), (GB, 0)):
    K.axe(f, V(*CROSS[0]) + V(0, dy, -.02 * (dy > .1)), CROSS[1])
K.foot(5, 'R'); K.step(5, 11, 'R', (0, 0, 0), (-.10, .18, 0), .12); K.foot(GB + 3, 'R', -.10, .18, 0); K.step(GB + 3, GB + 10, 'R', (-.10, .18, 0), (0, 0, 0), .12)
K.body(GB + 10, 0, .02, -.02, 0, 0, 0, (0, 0, 0), (0, 0, 0), 0, 0, 4)
K.axe(GB + 7, (-.02, -.86, 1.92), (50, -26, -40))
for f, a in ((5, 0), (12, 24), (26, 24), (29, 46), (35, 24), (GB, 24), (GB + 8, 0)):
    K.setdefault(f, {}).update(lids(a))
rw = lambda f: float(pchip(np.array([0, 3, 14, GB, GB + 13, DL]), np.array([0, 0, 1, 1, 0, 0.]), np.array(float(f))))


def shut(f, W):
    hit = math.exp(-((f - 29) / 3) ** 2) if f >= 26 else 0
    return {**away(W), **rings(W, f, rw(f), SP + V(0, .16 * hit, 0), 1.10 + .05 * hit, 0)}


War.slack = 0
for n in ('fx_shield', 'fx_coil', 'fx_block', 'fx_blockring'):
    anchor(n, SP)
Rr = RR * 1.10
g = lathe([(Rr * .97, 0), (Rr * .88, .10), (Rr * .66, .22), (Rr * .36, .30), (0, .33)], 52, 2, 180)                 # a shallow dome of amber light in the ring
r_ = np.hypot(g.v[:, 0], g.v[:, 1]) / Rr
c_ = ramp(r_, (0, TG), (.55, '#1aa6a0'), (.85, '#ffb52e'), (1, '#ffd257'))
g.f = [q for q in g.f if g.v[list(q), 2].mean() > .02 or r_[list(q)].mean() > .9]
g.col[:, :3] = c_; g.col[:, 3] = .10 + .42 * np.clip(r_, 0, 1) ** 2.6
m.add(g.aim(SP, (0, -1, 0), (0, 0, 1)).use('fx'), 'fx_shield')
t = np.linspace(0, 1, 84)                                                  # the coil of the red hills, drawn in light
an, rr = 2 * np.pi * 2.0 * t + 1.0, Rr * .72 * (1 - .87 * t)
cp = SP + np.stack([rr * np.cos(an), -.34 + .30 * (rr / Rr) ** 2, rr * np.sin(an)], 1)
dd = np.stack([np.cos(an), 0 * an, np.sin(an)], 1)
for w, cc, al, dy in ((.085, TG, .75, 0), (.036, '#f2fffb', 1, -.008)):
    k = (w * (1 - .5 * t) * np.minimum(1, 8 * np.minimum(t, 1 - t) + .1))[:, None]
    P = np.stack([cp - dd * k, cp + dd * k]) + V(0, dy, 0)
    m.add(fxgeo(P.reshape(-1, 3), grid(P), cc, al), 'fx_coil')
for nm, R, w, k in (('fx_guard1', 1.75, .11, 8), ('fx_guard2', 2.05, .06, 12)):
    for j in range(k):
        a = np.linspace(.10, 2 * math.pi / k - .10, 9) + 2 * math.pi * j / k
        d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        P = np.stack([d * q for q in (R - w, R - w * .6, R - w * .3, R)]) + V(0, .05, .05)
        m.add(fxgeo(P.reshape(-1, 3), grid(P), [GLOW] * 9 + [WHITE_] * 18 + [GLOW] * 9, np.repeat([0, 1, 1, .5], 9)), nm)
m.add(star(1.25, .20, 4, 45, '#ffffff', GLOW).move(*(SP + V(0, -.40, 0))), 'fx_block'); m.add(star(.85, .20, 4, 0, '#ffffff', TG).move(*(SP + V(0, -.42, 0))), 'fx_block')
m.add(hoop(1.05, .16, GLOW, '#ffffff', 1, 60).rot(90, 0, 0).move(*(SP + V(0, -.38, 0))), 'fx_blockring')
pulse = lambda f: 1 + .07 * math.exp(-((f - 30) / 2.5) ** 2)
fx = [dict(bone='fx_shield', start=12, peak=17, hold=GB - 2, end=GB + 4, scale=pulse), dict(bone='fx_coil', start=13, peak=19, hold=GB - 3, end=GB + 4, rot=lambda f: (0, -170 * (1 - float(smoothstep(f, 13, 20))) + .8 * (f - 20), 0), scale=pulse),
      dict(bone='fx_guard1', start=10, peak=16, hold=GB - 3, end=GB + 3), dict(bone='fx_guard2', start=12, peak=19, hold=GB - 5, end=GB + 1), dict(bone='fx_dust0', start=9, peak=14, hold=15, end=21, scale=1.3, loc=(-.60, .45, 0)),
      dict(bone='fx_block', start=26, peak=28, hold=30, end=35), dict(bone='fx_blockring', start=27, peak=33, hold=34, end=39, scale=1.35)]
mo.clip('defend', DL, K, after=shut, fx=fx, guard=(GA, GB - 1))
print('claw lands: slack in defend', round(War.slack, 3))

# ================================================================ summon: curled round the ring of light; he rises, the sail breaks the ring in two, and he roars
def joined(W0, L, n, more):
    """An entrance ends in the first pose of idle: what trails on springs is led there over the last n frames."""
    def fn(f, W):
        out, a = dict(more(f, W)), float(smoothstep(f, L - n, L))
        if a > 0:
            for b in [*tail, *FRONT_]:
                p = m.bones[b][2]
                q0, q1 = (Matrix((w[p][0].T @ w[b][0]).tolist()).to_quaternion() for w in (W, W0))
                out[b] = (np.array(q0.slerp(q1, a).to_matrix()), np.zeros(3), 1.0)
        return out
    return fn


K = Keys()
SL, UPR, BRK = 64, 14, 31
for f in (0, UPR - 4):
    K.body(f, 0, .16, -.62, 24, 0, 6, (24, 0, 2), (24, 0, 4), 3, -5, -8)
    K.axe(f, (.05, -1.02, .92), (90, 0, -90))
    K.tail(f, 2, 2, 2, 2, 0, 0, z=(12, 12, 12, 12, 11, 10))
    K.setdefault(f, {}).update(lids(62))
K.body(UPR + 5, 0, .10, -.38, 14, 0, 4, (12, 0, 0), (12, 0, 0), 8, 6, -6); K.axe(UPR + 5, (.04, -1.02, 1.40), (90, 0, -90))
K.setdefault(UPR + 4, {}).update(lids(8))
K.body(27, 0, .02, .02, -6, 0, 0, (-4, 0, 0), (-8, 0, 0), 0, 0, 0); K.axe(27, (.05, -.80, 2.78), (90, 0, -90))
K.body(32, 0, .06, .06, -12, 0, 0, (-9, 0, 0), (-12, 0, 0), -4, -8, 26); K.axe(32, (.05, -.64, 3.22), (90, 0, -90))
K.body(41, 0, .08, .05, -13, 0, 0, (-9, 0, 0), (-12, 0, 0), -5, -10, 28); K.axe(41, (.05, -.64, 3.24), (90, 0, -90))
K.body(51, 0, .0, -.10, 4, 0, 0, (2, 0, 0), (2, 0, 0), 0, 0, 0); K.axe(51, (-.02, -.90, 1.98), (52, -26, -42))
K.tail(34, -5, -4, -3, -2, 0, 0); K.tail(42, -5, -4, -3, -2, 0, 0)
for f, a in ((36, 22), (44, 22), (56, 0)):
    K.setdefault(f, {}).update(lids(a))
for q, x in (('L', .06), ('R', -.06)):
    K.foot(0, q, x, 0, 0); K.foot(24, q, x, 0, 0)


def rise(f, W):
    """The closed ring turns between his arms, climbs over his head and falls behind him; there the sail cuts it."""
    w = 1 - float(smoothstep(f, 18, BRK))
    out = away(W)
    Rc, Pc, _ = W['chest']
    home = Rc @ (RC - m.bones['chest'][0]) + Pc
    P0 = V(0, -1.16, 1.32)
    for n, sx in RING.items():
        t = 1 - w
        p = P0 * w + home * t + V(0, -.10, 1.30) * math.sin(math.pi * t)
        k = (.66 + .03 * math.sin(f * .5)) * w + t
        spin = 7 * f * w
        jolt = .16 * math.exp(-((f - BRK - 2) / 3) ** 2) * (f > BRK - 1)
        qa, qb = (Matrix(R.tolist()).to_quaternion() for R in (rotm(12 * w, spin, 0), Rc))
        R = np.array(qa.slerp(qb, float(smoothstep(t, .55, 1))).to_matrix())
        out[n] = free(W, n, p + V(sx * jolt, 0, 0), R, k)
    return out


for n in ('fx_burst', 'fx_burst2', 'fx_sun'):
    anchor(n, (0, 0, .05))
m.add(star(1.55, .16, 6, 30, '#ffffff', GLOW).move(0, 0, .05), 'fx_burst')
m.add(hoop(1.20, .14, GLOW, WHITE_, .95, 64).rot(90, 0, 0).move(0, 0, .05), 'fx_burst2')
g = lathe([(.50, 0), (.30, .0), (.0, .0)], 40, 1, 180)
r_ = np.hypot(g.v[:, 0], g.v[:, 1]) / .5
g.col[:, :3] = ramp(r_, (0, '#fffbe8'), (.5, '#ffe08a'), (1, GLOW)); g.col[:, 3] = .85 * (1 - np.clip(r_, 0, 1)) ** 1.2
g.f = g.f[:len(g.f)]
m.add(g.aim((0, 0, .05), (0, -1, .1), (0, 0, 1)).use('fx'), 'fx_sun')
War.slack = 0
WS = mo.clip('summon', SL, K, after=rise)
hb = at_(WS[BRK], 'chest', RC) + V(0, .02, 0)
mw = at_(WS[36], 'head', V(0, -1.60, 2.90))
fx = [dict(bone='fx_guard1', start=1, peak=8, hold=22, end=30), dict(bone='fx_guard2', start=4, peak=12, hold=18, end=26), dict(bone='fx_sun', start=0, peak=5, hold=15, end=22, loc=(0, -1.16, 1.27), scale=lambda f: 1 + .10 * math.sin(f * .7)),
      dict(bone='fx_burst', start=BRK - 2, peak=BRK + 1, hold=BRK + 3, end=BRK + 9, loc=tuple(hb - V(0, 0, .05)), scale=1.2), dict(bone='fx_burst2', start=BRK - 1, peak=BRK + 6, hold=BRK + 7, end=BRK + 12, loc=tuple(hb - V(0, 0, .05)), scale=1.45),
      dict(bone='fx_wave2', start=BRK, peak=BRK + 8, hold=BRK + 9, end=BRK + 15, loc=tuple(V(0, 0, .05) - BLOW)), dict(bone='fx_dust1', start=BRK - 5, peak=BRK + 1, hold=BRK + 2, end=BRK + 8, scale=1.9, loc=(0, 0, 0))]
for i in range(3):
    f0 = BRK + 2 + 3 * i
    fx.append(dict(bone=f'fx_roar{i}', start=f0, peak=f0 + 8, hold=f0 + 8, end=f0 + 12, scale=lambda f, f0=f0: .6 + .16 * (f - f0), loc=lambda f, f0=f0: tuple(mw + V(0, -.12 * (f - f0), .02 * (f - f0)) - V(0, 0, .05))))
for i in range(6):
    a = 2 * math.pi * i / 6 + .3
    to = V(math.cos(a) * 1.25, math.sin(a) * 1.25 + .05, .03) - np.array(m.bones[f'fx_flame{i}'][0])
    fx.append(dict(bone=f'fx_flame{i}', start=6 + i, peak=12 + i, hold=20 + i, end=28 + i, loc=tuple(to), scale=.62))
mo.clip('summon', SL, K, after=joined(IDLE[0], SL, 16, rise), fx=fx)
print('claw lands: slack in summon', round(War.slack, 3))

if __name__ == '__main__':
    m.finish(soft=1, ao=.35, ao_dist=.5, ao_tint='#5a3038', card=dict(clip='idle', frame=0, yaw=34, pitch=-5, zoom=1.24, shift=(-.10, 0)))
