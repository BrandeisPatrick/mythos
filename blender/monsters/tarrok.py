"""Tarrok, Fossil Hunter: a giant of a tracker sealed in chestnut leather and bone. The skull of a hunting dinosaur is his closed helmet, two
amber lights burn in its sockets, a braided mane falls from under it. Ribs of bone over the cuirass, a striped hide cape with a fur collar, and a
long axe whose blade is a carved shoulder bone.
"""
import hashlib
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _modify


# ================================================================ sculpting: smooth volumes that flow into one skin of even quads
KIT, _POOL, _BONES = 3, ThreadPoolExecutor(4), {}


def _un(a):
    a = np.asarray(a, float)
    return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)


def _sm(x, y, q):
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
        s.k, s.bones, s.up, s.cap, s.cut, s.soft = k, bones, _un(up), cap, cut, soft
        p = np.asarray(path, float)
        r = np.array([(q, q, q) if np.isscalar(q) else (q[0], q[1], q[-1]) for q in r], float)
        s.path, s.rad = p, r
        c = spline(p, 40)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        n = 160
        s.L, s.t = d[-1], np.linspace(0, d[-1], n)
        c = np.stack([np.interp(s.t, d, c[:, j]) for j in range(3)], 1)
        rr = _sm(d[::40], r, s.t)
        g = np.exp(-.5 * (np.arange(-20, 21) / 8) ** 2)
        g /= g.sum()

        def soften(a):  # evens out changes of curvature
            e = np.vstack([2 * a[0] - a[20:0:-1], a, 2 * a[-1] - a[-2:-22:-1]])
            return np.stack([np.convolve(e[:, j], g, 'valid') for j in range(a.shape[1])], 1)
        s.c, s.r = soften(c), np.maximum(soften(rr), .003)
        s.g = np.gradient(s.c, s.t[1], axis=0)
        s.d = _un(s.g)

    def mirrored(s):
        o = Limb.__new__(Limb)
        o.__dict__.update(s.__dict__)
        f = A(-1, 1, 1)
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
        c, T, r = s.pos(t), _un(s._lin(s.d, t)), s._lin(s.r, t)
        U = _un(s.up - T * (T @ s.up)[:, None])
        S = np.cross(T, U)
        q = x - c
        a, b, w = (q * S).sum(1), (q * U).sum(1), (q * T).sum(1)
        rb = np.where(b > 0, r[:, 1], r[:, 2])
        rw = np.minimum(r[:, 0], np.minimum(r[:, 1], r[:, 2])) * s.cap
        return _ell(q, a / r[:, 0], b / rb, w / rw, r.min(1)), t

    def coords(s, x):
        """-> place along the curve (0..1), angle round it (0 = up side, 90 = +side), distance from the centre line"""
        t = s.near(x)
        T = _un(s._lin(s.d, t))
        U = _un(s.up - T * (T @ s.up)[:, None])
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
        s.c, s.r, s.k, s.bones, s.cut = A(*c), A(*((r,) * 3 if np.isscalar(r) else r)), k, bones, cut
        s.M = np.array(Euler([math.radians(a) for a in rot], 'XYZ').to_matrix())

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


class Sculpt:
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
        return v, _un(g)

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
        p, d = np.atleast_2d(np.asarray(p, float)), _un(d)
        x = p.copy()
        for _ in range(60):
            x = x + d * (s.field(x)[:, None] * .7)
        return s.pull(x, 1)


def two(*prims):
    """The parts and their mirror images."""
    return [x for q in prims for x in (q, q.mirrored())]


def edge(d, w=.004):
    """1 where d > 0, with a crisp border."""
    return smoothstep(d, -w, w)


def lay(col, c, t):
    t = np.clip(t, 0, 1)[:, None]
    return col * (1 - t) + rgb(c) * t


def painted(g, fn):
    """The part's colours come from fn(points, own coordinates), called for every texel: painted signs stay crisp."""
    g.brush = fn
    return g.surface('smooth')


class Hunter(Human):
    """The kit's figure, with painted patterns."""
    final = False

    def _dress(s):
        """When all is made, thin every plain part a little: flat stretches need fewer triangles than bends."""
        super()._dress()
        if getattr(s, 'thin', False):
            return
        s.thin = True
        for g in s.parts:
            n = sum(len(f) - 2 for f in g.f)
            if g.fx or getattr(g, 'keep', None) or getattr(g, 'brush', None) or n < 260 or g.mat == 'gem':
                continue
            old, w = g.v.copy(), g.w
            _modify(g, 'DECIMATE', ratio=.495)
            g.chart = None
            if w[0] == 'map':
                kd = KDTree(len(old))
                for i, v in enumerate(old):
                    kd.insert(v, i)
                kd.balance()
                near = np.array([kd.find(v)[1] for v in g.v])
                g.w = ('map', {b: np.asarray(x)[near] for b, x in w[1].items()}, 0)

    def finish(s, **kw):
        s.final = '--draft' not in sys.argv
        super().finish(**kw)

    def add(s, geo, *a, **k):
        g = super().add(geo, *a, **k)
        for n in ('brush', 'chart', 'keep'):
            if getattr(geo, n, None) is not None:
                setattr(g, n, getattr(geo, n))
        return g

    def _make_object(s, name, parts):
        if name.endswith('_body'):
            s.painted = {}
            for i, g in enumerate(parts):
                br = getattr(g, 'brush', None)
                if br:
                    q = g._p0().copy()
                    s.painted[i + 1] = (br, A(0, (i * 0.6180339) % 1 * 7, 0))
                    g.col[:, :3] = br(g.v, q) if not s.final else 1.0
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


# ================================================================ the hunter
m = Hunter('tarrok', 'Tarrok, Fossil Hunter', H=2.6, build='big', deck='Dino', role='medium', attribute='EARTH', type='Warrior', level=5, atk=2200, defense=1700,
          accent='#ffb03a', range='melee', reach=3.6,
          lore='He digs for the kings of an older world, and wears the one that woke. '
               'His axe has left his hand a thousand times and has never yet asked the way back.')
U = m.U
C0, C1, C2, C3 = '#331709', '#5f2e14', '#8d4f2a', '#b87840'             # chestnut leather, dark to light
B0, B1, B2, B3 = '#7a5a38', '#c9a878', '#ecd8b0', '#fff5df'             # bone
GO, AMB, AMB2, INK = '#eda52e', '#e85f00', '#ffd27a', '#17100c'
HAIR = ('#2a0f07', '#7a3214', '#d9783a')
FUR = ('#2c170c', '#6b3d20', '#b98352')
OCH = '#b5401c'

m.hands(left=70, right=150)
m.suit(INK)
bone = lambda g, lo_=None, hi_=None: g.use('bone')

# ================================================================ the helmet: a skull, closed over his face
HC = m.HC
SKS = 1.12                                                             # the skull is worn over the head, so it is larger
P_ = lambda *p: tuple(HC + A(*p) * U * SKS)
R_ = lambda r: tuple(q * U for q in r) if isinstance(r, tuple) else r * U
big = lambda r: tuple(q * SKS for q in r) if isinstance(r, tuple) else r * SKS
SE = lambda c, r, k=.10, **kw: Ell(P_(*c), R_(big(r)), k=k * U, **kw)
SL = lambda path, r, k=.10, **kw: Limb([P_(*p) for p in path], [R_(big(q)) for q in r], k=k * U, **kw)
orbit = [SE((.265, -.60, .105), (.165, .330, .120), .05, rot=(0, -14, 16), cut=True)]
window = [SE((.300, -.985, -.035), (.13, .150, .080), .05, rot=(-14, 0, 8), cut=True), SE((.330, -.735, -.110), (.12, .070, .055), .04, cut=True)]
nose = [SE((.150, -1.400, -.165), (.075, .085, .050), .04, rot=(-20, 0, 10), cut=True)]
skull = Sculpt(
    SE((0, .06, .12), (.500, .560, .470)),
    SL([(0, -.30, .10), (0, -.72, .015), (0, -1.10, -.110), (0, -1.44, -.255)], [(.440, .340, .260), (.345, .270, .205), (.265, .215, .160), (.165, .140, .120)], .16, up=(0, -.3, .95)),
    *two(SL([(.10, -.80, .185), (.27, -.68, .290), (.43, -.42, .365), (.53, -.05, .400), (.63, .30, .500), (.68, .58, .660)], [.065, .100, .115, .110, .085, .045], .09)),   # brow, running out as a horn
    SL([(0, .45, .52), (0, .05, .600), (0, -.35, .480), (0, -.75, .275), (0, -1.15, .085), (0, -1.45, -.120)], [.060, .085, .080, .070, .065, .055], .09),                       # the keel
    *two(SL([(.22, -1.02, -.215), (.37, -.62, -.215), (.485, -.25, -.200), (.530, .12, -.150)], [(.080, .075), (.095, .090), (.105, .100), (.090, .110)], .10)),            # cheek bone
    *two(SE((.47, .32, .02), (.12, .20, .26), .10)),
    *two(*orbit, *window, *nose))
g = skull.mesh(.0160, relax=26)
cuts = two(*orbit, *window, *nose)


def skull_paint(p, q):
    v = (p - HC) / U / SKS
    ax_ = np.abs(v[:, 0])
    c = ramp([(0, B1), (.45, B2), (1, B3)], np.clip((v[:, 2] + .35) / .95, 0, 1))
    c = lay(c, B0, smoothstep(v[:, 1], -.10, .55) * .55)
    c = lay(c, B0, smoothstep(-v[:, 2], .02, .34) * smoothstep(v[:, 1], -1.2, -.5) * .5)
    for y0, w in ((-.84, .034), (-1.00, .030), (-1.15, .026)):         # war paint: three bars across the snout
        c = lay(c, OCH, edge(w - np.abs(v[:, 1] - y0 + .34 * ax_), .006) * (v[:, 2] > -.13 - .30 * (-v[:, 1] - .8)))
    for x0, y0, y1 in ((.105, -.12, .50), (.215, -.02, .40), (.320, .08, .30)):      # long strokes that run back over the crown
        t = np.clip((v[:, 1] - y0) / (y1 - y0), 0, 1)
        c = lay(c, C1, edge(.030 * np.sqrt(np.clip(4 * t * (1 - t), 0, 1)) - np.abs(ax_ - x0 * (1 - .25 * t)) - 1e-3, .006) * (v[:, 2] > .20))
    d = np.min([f(p)[0] for f in cuts], 0)
    c = lay(c, OCH, edge(.052 * U - np.min([f(p)[0] for f in cuts[:2]], 0), .002) * (v[:, 1] < -.2) * .9)      # red round the sockets
    return lay(c, '#070403', edge(.006 * U - d, .0025))


m.add(painted(g, skull_paint).use('bone'), 'head')
void = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .012 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
m.add(void.paint('#080504').use('cloth').surface('smooth', 0, 0), 'head')
m.eyes('#ffa51f', x=.243, z=.098, w=.112, h=.058, slant=.50, lift=.160)
# lower jaw: closes over the chin like a bevor
jaw = Sculpt(*two(SL([(.50, .16, -.30), (.47, -.12, -.44), (.36, -.55, -.520), (.23, -.95, -.545), (.05, -1.21, -.530)], [(.060, .130), (.070, .125), (.072, .100), (.072, .085), (.085, .085)], .08)),
             SL([(0, -1.12, -.535), (0, -1.27, -.520)], [.095, .080], .09))
g = jaw.mesh(.0165, relax=22)
v = (g.v - HC) / U / SKS
g.col[:, :3] = ramp([(0, B1), (.6, B2), (1, B3)], np.clip((v[:, 2] + .66) / .42, 0, 1))
m.add(g.use('bone'), 'head')
g = Sculpt(SL([(0, .10, -.36), (0, -.40, -.44), (0, -.82, -.47)], [(.40, .16), (.31, .13), (.18, .09)], .1)).mesh(.02)   # dark leather behind the teeth
m.add(g.paint(INK).use('skin'), 'head')


def tooth(p, d, L, r):
    p, d = np.asarray(p, float), unit(d)
    m.add(tone_rod(np.array([P_(*(p - d * .05)), P_(*(p + d * L * .45 + A(0, .02, 0))), P_(*(p + d * L + A(0, .06, 0)))]), [r * U * SKS, r * .88 * U * SKS, r * .25 * U * SKS], B1, B3), 'head', mirror=True)


def tone_rod(P, r, c0, c1, sides=9, res=3):
    sides = min(sides, 11)
    g = rod(P, r, sides, res)
    q = np.asarray(P, float)
    d = q[-1] - q[0]
    g.col[:, :3] = ramp([(0, c0), (.5, c1), (1, c1)], np.clip((g.v - q[0]) @ d / (d @ d), 0, 1))
    return g.use('bone')


top = np.array([(.075, -1.475, -.330), (.165, -1.36, -.325), (.215, -1.20, -.300), (.255, -1.04, -.285), (.295, -.88, -.285), (.330, -.72, -.285), (.365, -.57, -.280)])
for i, p in enumerate(top):
    tooth(p, (.04, .0, -1), (.19, .25, .17, .27, .18, .22, .15)[i], (.044, .054, .044, .056, .044, .048, .036)[i])
for i, p in enumerate(((.06, -1.30, -.46), (.155, -1.16, -.47), (.220, -1.00, -.465), (.265, -.83, -.455), (.310, -.66, -.445))):
    tooth(p, (.03, -.05, 1), (.15, .19, .13, .17, .12)[i], (.040, .046, .040, .042, .034)[i])


# an amber stone in the brow, gold lines down the keel, gold rings on the horns
def on_skull(x, y, lift=0.0, S=skull):
    p = np.array([P_(x, y, 1.0)])
    q, n = S.cast(p, (0, 0, -1))
    return q[0] + n[0] * lift * U, n[0]


for dx in (.055, .105):                                               # two gold lines that run down the keel to the nose
    a = [on_skull(dx * (1 - .35 * t), -.30 - .98 * t, .004) for t in np.linspace(0, 1, 16)]
    for s_ in (1, -1):
        m.add(cord(np.array([q[0] for q in a]) * [s_, 1, 1], np.array([q[1] for q in a]) * [s_, 1, 1], np.linspace(.013, .006, 16) * U, .8, False, None, GO), 'head')
q, n = on_skull(0, -.515, .022)
m.jewel((q, unit(n + A(0, -.4, 0)), None), .085, AMB, GO, 8, 1.25, 'head')
for s_ in (1, -1):
    for a, b in (((.585, .18, .455), (.605, .24, .475)), ((.655, .46, .580), (.672, .53, .620))):
        a, b = A(*P_(*(A(*a) * [s_, 1, 1]))), A(*P_(*(A(*b) * [s_, 1, 1])))
        m.add(lathe([(.110 * U, -.03 * U), (.138 * U, -.02 * U), (.146 * U, .012 * U), (.134 * U, .038 * U), (.108 * U, .045 * U)], 20, 1, 180).scale(*((1,) * 3 if a[1] < HC[1] + .4 * U else (.72, .72, 1))).aim(a, b - a).paint(GO).use('metal'), 'head')

# ---- the mane: loose locks under the skull, five braids with gold rings
for i, x in enumerate((-.36, .36, 0)):
    p = [HC + A(x, .44 - .3 * abs(x), -.10) * U, HC + A(x * 1.25, .70, -.32) * U, HC + A(x * 1.7, .86, -.85) * U, HC + A(x * 1.9, .90, -1.50) * U, HC + A(x * 1.7, .98, -2.15 - .25 * (i > 1)) * U, HC + A(x * 1.6, 1.10, -2.75 - .35 * (i > 1)) * U]
    f_ = spline(p, 10)
    C = m.chain(f'mane{i}_', [f_[0], f_[13], f_[30], f_[-1]], 'head')
    m.soft.append(dict(bones=C, w=.42, amp=1.6, phase=i * .9))
    for g in braid(spline(p, 5), A(0, 1, .2), (.15 + .03 * (i > 1)) * U, HAIR, i + 2, 4, 2, .15):
        m._hang(g, C, p)
    for k in (17, 44):
        m._hang(lathe([(.125 * U, -.05 * U), (.165 * U, -.045 * U), (.172 * U, 0), (.165 * U, .045 * U), (.125 * U, .05 * U)], 20, 1, 180).aim(f_[k], f_[k + 1] - f_[k - 1]).paint(GO).use('metal'), C, p)
rnd = np.random.default_rng(4)
for i in range(17):
    a = (i - 8) / 8 * 2.15
    d = A(sin(a), cos(a), 0)
    o = HC + A(.40 * d[0], .10 + .40 * d[1], -.18) * U
    L = rnd.uniform(.62, .86)
    P = np.array([o, o + d * .16 * U + UP * .02 * U, o + (d * .30 - UP * .30 * L) * U, o + (d * .36 - UP * .72 * L) * U, o + (d * .33 - UP * 1.05 * L) * U])
    m.add(lock(spline(P, 4), d + UP * .4, .24 * U, .060 * U, HAIR, 3, 60 + i, .3, .5, .6), 'head')

# ================================================================ armour, layer on layer
leather = lambda a, b, f: (lambda c: ramp([(0, a), (1, b)], np.clip(f(c), 0, 1)))
bust = lambda c: 131.5 - c.z - .15 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 92, bust(c), c.trunk + 1), .022, leather(C0, C1, lambda c: (c.z - 92) / 36), GO, mat='skin')
m.shell(lambda c: lo(bust(c) - 1.4, c.z - 112.5 + .10 * np.maximum(10 - c.ax, 0) ** 1.2, c.trunk + .5), .058, leather(C1, C2, lambda c: (c.z - 110) / 20), GO, mat='bone', double=True, relax=12, trim_r=.013)
for k in range(3):                                                    # plates over the belly
    m.shell(lambda c, k=k: lo(c.z - (93.0 + 5.6 * k) + .16 * np.maximum(9 - c.ax, 0), (100.6 + 5.6 * k) - c.z - .16 * np.maximum(9 - c.ax, 0), c.trunk + 2, 14.5 - c.ax + 30 * (c.y > 2)), .040 + .009 * k,
            leather(C2, C0, lambda c: .5 + c.y / 26), GO, mat='bone', trim_r=.009, relax=8)
m.gorget((C0, C2), 2, trim=GO, high=140.6, point=2.2)
# ribs of bone that close over the breast from the spine
for q in (1, -1):
    for k in range(4):
        z0 = 122.0 - 4.7 * k
        a = np.linspace(2.35, .30 + .05 * k, 26)
        P = m.torso(q * a, z0 - 6.0 * sin(np.clip((2.35 - a) / 2.05, 0, 1) * pi * .5) + 1.6 * smoothstep(.9 - a, 0, .6), np.full(26, .118 * U))
        for _ in range(8):
            P[1:-1] += (P[:-2] + P[2:] - 2 * P[1:-1]) * .35
        r = .078 * U * (.62 + .55 * sin(pi * np.linspace(.12, .86, 26))) * (1 - .07 * k)
        N_ = P - (P * [0, 0, 1] + A(0, m.P['chest'][1], 0))
        g = sweep(P, N_, r, r * .62, 0, 14)
        g.col[:, :3] = ramp([(0, B1), (.5, B2), (1, B3)], .25 + .75 * (g.v @ A(0, -1, .5) - (g.v @ A(0, -1, .5)).min()) / np.ptp(g.v @ A(0, -1, .5)))
        m.add(g.use('bone'), 'chest')
        m.add(ball(.052 * U * (1 - .06 * k), 16, 10).scale(1, .8, 1).move(*P[-1]).paint(GO).use('metal'), 'chest')
st = np.array([m.torso(np.zeros(1), z, np.array([.10 * U]))[0] for z in np.linspace(124, 106, 9)])
g = sweep(st, FRONT, U * np.array([.085, .078, .062, .056, .054, .052, .050, .044, .020]), .034 * U, 0, 16, .012 * U)
m.add(tone(g, [(0, B3), (1, B1)], B0).use('bone'), 'chest')
p, n, w = m.spot(0, 122.0)
m.jewel((p + n * .135 * U, unit(n + A(0, 0, .15)), None), .100, AMB, GO, 10, 1.2, 'chest')
sp = np.array([m.torso(np.full(1, pi), z, np.array([.10 * U]))[0] for z in np.linspace(128, 98, 7)])
for i, o in enumerate(sp[:-1]):                                        # back: a row of vertebrae
    m.fit(ball((.115 * U, .085 * U, .080 * U), 18, 12).move(*o).paint(B2).use('bone'))
    m.fit(tone_rod(np.array([o, o + A(0, .16, .05) * U, o + A(0, .26, .00) * U]), [.050 * U, .040 * U, .014 * U], B1, B3))

# ---- arms: plates, bracers with claws
m.shell(lambda c: lo((c.up - .40) * 29, (.88 - c.up) * 29, c.arm + 1.5), .034, leather(C2, C0, lambda c: c.up), GO, mat='bone', double=True)
m.shell(lambda c: lo((c.fo - .14) * 24, (1.00 - c.fo) * 24, c.arm), .030, leather(C1, C0, lambda c: c.fo), GO, mat='skin', lift=lambda c: .050 * smoothstep(c.fo, .55, .15))
m.shell(lambda c: lo((c.fo - .26) * 24, (.86 - c.fo) * 24, c.arm, (c.x * c.q - 17) * .0 + 3), .078, leather(C3, C1, lambda c: c.fo), GO, mat='bone', double=True)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    for k in range(3):
        o = m.limb('fore' + n_, np.array([.72 - .20 * k]), np.array([1.5]), np.array([.10 * U]))[0]
        e = m.limb('fore' + n_, np.array([.10 - .10 * k]), np.array([1.5]), np.array([.30 * U]))[0]
        nr = unit(o - (m.P['wrist'] * [q, 1, 1] * .5 + m.P['elbow'] * [q, 1, 1] * .5))
        d = unit(e - o)
        m.add(tone_rod(np.array([o - d * .03 * U, o + d * .16 * U + nr * .06 * U, o + d * .30 * U + nr * .15 * U, o + d * .38 * U + nr * .26 * U]), [.056 * U, .052 * U, .036 * U, .011 * U], B1, B3, 14), 'fore' + n_)
        m.add(ring(.062 * U, .013 * U, 22, 8).aim(o + d * .02 * U, d).paint(GO).use('metal'), 'fore' + n_)
# ---- legs
m.shell(lambda c: lo((c.th - .16) * 40, (.84 - c.th) * 40, c.leg + 3), .034, leather(C2, C0, lambda c: c.th), GO, mat='bone', double=True, trim_r=.014)
for k in range(2):                                                    # overlapping bands down the thigh
    m.shell(lambda c, k=k: lo((c.th - (.30 + .22 * k)) * 40 - 2.2 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), ((.50 + .22 * k) - c.th) * 40 + 2.2 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), c.leg + 3), .056 + .012 * k, leather(C1, C2, lambda c, k=k: (c.th - .3 - .22 * k) * 4), GO, mat='bone', trim_r=.010)
m.shoes(C1, '#1c0f08', shaft=.16, trim=GO)
m.shell(lambda c: lo((c.sh - .05) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.80 - c.sh) * 37, c.leg), .060, leather(C2, C0, lambda c: c.sh * 1.1), GO, mat='bone', double=True, trim_r=.015)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.10]), np.array([0.]), np.array([.085 * U]))[0]
    g = ball((.165 * U, .080 * U, .190 * U), 26, 16).move(*o)
    m.add(g.grad(B1, B3, 'z').use('bone'), 'shin' + n_)
    m.add(ring(1, .10, 34, 8, sharp=180).scale(.172 * U, .200 * U, .30 * U).aim(o + FRONT * -.012 * U, FRONT, UP).paint(GO).use('metal'), 'shin' + n_)
    m.jewel((o + FRONT * .076 * U, FRONT, None), .052, AMB, GO, bone='shin' + n_)
    for k in range(3):                                                 # ribs of bone down the greave
        t0 = .30 + .15 * k
        P = m.limb('shin' + n_, t0 + .035 * np.cos(np.linspace(-1, 1, 13) * pi), np.linspace(-1.15, 1.15, 13), np.full(13, .085 * U))
        g = sweep(P, P - (m.P['knee'] * (1 - t0) + m.P['ankle'] * t0) * [q, 1, 1], .044 * U * (1 - .12 * k) * (.35 + .65 * sin(np.linspace(.08, .92, 13) * pi)), .034 * U, 0, 10)
        m.add(g.paint(B2).use('bone'), 'shin' + n_)
    for k in (-1, 1):
        m.add(tone_rod(np.array([o + A(k * .10, .0, .10) * U, o + A(k * .20, -.05, .22) * U, o + A(k * .22, -.04, .38) * U]), [.050 * U, .038 * U, .011 * U], B1, B3), 'shin' + n_)
    for j, (t0, nl) in enumerate(((.86, 11),)):                         # fur round the ankle of the boot
        for i in range(nl):
            a = 2 * pi * i / nl
            c = m.limb('shin' + n_, np.array([.80]), np.array([a]), np.array([.055 * U]))[0]
            e = c - UP * .30 * U + unit((c - m.P['ankle'] * [q, 1, 1]) * [1, 1, 0]) * .12 * U
            nr = unit((c - m.P['ankle'] * [q, 1, 1]) * [1, 1, 0])
            m.add(lock(spline(np.array([c + UP * .05 * U, (c + e) / 2 + nr * .07 * U, e]), 6), nr, .23 * U, .06 * U, FUR, 3, i + 40 * j + (7 if q > 0 else 0), .3, .45, .7), 'shin' + n_)

# ---- shoulders: heavy domes, horns on the left one
for q, r in ((1, .60), (-1, .50)):
    n_ = '.L' if q > 0 else '.R'
    m.pauldron(q, r, (C0, C3), 2, GO, gem=AMB)
    c = m.P['shoulder'] * [q, 1, 1]
    for k, a in enumerate((-.95, -.32, .32, .95) if q > 0 else (-.6, 0, .6)):
        d = unit(A(q * (.78 + .1 * cos(a)), sin(a) * .85, .30))
        o = c + A(q * .02, 0, -.06) * U + d * (r * .93) * U
        m.add(tone_rod(np.array([o - d * .06 * U, o + d * .16 * U + UP * .03 * U, o + d * .30 * U + UP * .13 * U, o + d * .36 * U + UP * .27 * U]), np.array([.088, .078, .050, .014]) * U * (1 if q > 0 else .8), B1, B3, 16), 'upper' + n_)
        m.add(ring(.092 * U * (1 if q > 0 else .8), .018 * U, 26, 8).aim(o + d * .015 * U, d + UP * .1).paint(GO).use('metal'), 'upper' + n_)

# ---- hides below the belt
m.skirt(100.5, 2.75, .85, gap=1.5, pleats=6, col=(C0, C2), trim=GO, inside='#c79a63', off=.08, deep=.05, nb=12, seg=80, thick=.03, mat='skin',
        hem=lambda a: .80 + .20 * float(smoothstep(abs(a), .8, 2.4)) - .05 * abs(sin(a * 5)))
m.panel(0, 99.5, 2.25, .78, (C1, C2), trim=GO, inside=C3, off=.15, tip=.75, mat='skin', thick=.035, prefix='tab')
c_ = (A(*m.bones['tab0b'][0]) + A(*m.bones['tab0'][0]) * .55) / 1.55      # his sign: a coiled shell, in gold on the hide
t = np.linspace(0, 1, 60)
rr = .215 * U * (1 - .90 * t)
an = 2 * pi * 2.1 * t + .6
sg = c_ + np.outer(rr * cos(an), A(1, 0, 0)) + np.outer(rr * sin(an) * 1.1, UP) + np.outer(rr * sin(an) * .10, FRONT) * -1 + FRONT * .030 * U
m.add(cord(sg, FRONT, .024 * U * (1 - .5 * t), .7, False, None, GO), 'tab0')
for i, (aa, L) in enumerate(((-.92, .66), (.92, .66), (-1.55, .78), (1.55, .78), (-2.25, .70), (2.25, .70))):
    o = m.torso(np.array([aa]), 101.0, np.array([.15 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    m.add(tone(petal(o, -UP + r_ * .34, r_, L * U, .56 * U, 8, bud(13, .35, .55, .62), .040 * U, -.20, 14, 14, .022), [(0, C3), (.5, C2), (1, C0)], C0, GO, .09).use('bone'), b)
    m.jewel((o - UP * .13 * U + r_ * .085 * U, unit(r_ + UP * .3), None), .042, AMB, GO, bone=b)
m.belt(101.2, .15, .085, '#2e160b', trim=GO, thick=.045)
f_ = m.torso(np.zeros(1), 101.2, np.array([.155 * U]))[0]
m.add(lathe([(0, -.04 * U), (.215 * U, -.04 * U), (.235 * U, 0), (.215 * U, .035 * U), (.185 * U, .040 * U), (.180 * U, .020 * U), (0, .015 * U)], 32, 1, 180).aim(f_, FRONT, UP).paint(GO).use('metal'), 'hips')
t = np.linspace(0, 1, 70)                                               # the buckle: a coiled shell in stone
an = 2 * pi * 2.35 * t
rr = .150 * U * (1 - t) ** .85 + .012 * U
g = sweep(f_ + np.outer(rr * cos(an), A(1, 0, 0)) + np.outer(rr * sin(an), UP) + FRONT * (.050 * U) + np.outer(.05 * U * t, FRONT), FRONT, .040 * U * (1 - .72 * t), .036 * U * (1 - .6 * t), 0, 12)
rib = .5 + .5 * cos(an * 9)
g.col[:, :3] = ramp([(0, B1), (1, B3)], np.concatenate([np.repeat(rib, 12), [0, 0]]))
m.add(g.use('bone'), 'hips')
# ---- a necklace of smooth teeth
aa = np.linspace(-1.12, 1.12, 40)
NZ = lambda a: 131.5 - 5.2 * cos(np.clip(a / 1.12, -1, 1) * pi / 2) ** .9
P = m.torso(aa, NZ(aa), np.full(40, .125 * U))
m.add(cord(P, P - A(0, m.P['chest'][1], 0) * 1 - P * [0, 0, 1], .017 * U, 1, False, None, '#2a140a', 8, 'skin'), 'chest')
for i, a in enumerate(np.linspace(-.98, .98, 11)):
    o = m.torso(np.array([a]), NZ(a), np.array([.140 * U]))[0]
    r_ = A(sin(a), -cos(a), 0)
    L = .25 * (1 - .35 * abs(a)) * U
    m.add(tone_rod(np.array([o, o - UP * L * .5 + r_ * .035 * U, o - UP * L + r_ * .010 * U]), [.044 * U, .040 * U, .013 * U], B1, B3), 'chest')
    m.add(ball(.034 * U, 8, 5).move(*(o + r_ * .012 * U + UP * .02 * U)).paint(GO).use('metal'), 'chest')

# ---- the hide: a striped cape, a deep fur collar over it
n0 = len(m.parts)
CL_, CW_, CF_ = 4.15, 1.35, 1.05
m.cape((C1, C2), CL_, CW_, CF_, 4, GO, 132, inside='#a8733f', hem=lambda u: 1 - .06 * abs(sin(u * pi * 2.5)) - .10 * abs(u) ** 2, off=.30)
hide_ = max(m.parts[n0:], key=lambda g: len(g.v))


def cape_paint(p, q):
    """Dark stripes that lean down from the spine, as on a hunting beast; the inside stays plain."""
    u, t = q[:, 0], q[:, 1]
    au = np.abs(u)
    c = ramp([(0, C2), (.6, C2), (1, C1)], t)
    c = lay(c, C1, .5 + .5 * -cos(u * 4 * pi) * .8)
    f = (t * 5.6 - .95 * au ** 1.15) % 1
    w = .26 * np.sqrt(np.clip((au - .05) / .30, 0, 1)) * np.sqrt(np.clip((1.0 - au) / .35, 0, 1))
    c = lay(c, '#24100a', edge((w - np.abs(f - .5)) * .5, .006) * (t > .06) * (t < .90))
    c = lay(c, OCH, edge((.045 - np.abs(np.abs(f - .5) - w - .085)) * .5, .006) * (w > .10) * (t > .06) * (t < .90))
    return lay(c, '#a8733f', edge(-q[:, 2], .05))


u73, q28 = np.linspace(-1, 1, 73), np.linspace(0, 1, 28)
own = np.vstack([np.column_stack([np.concatenate([u73, [1], u73[::-1], [-1]]), np.full(148, x), np.concatenate([np.ones(73), [0], -np.ones(73), [0]])]) for x in q28] + [[[0, 0, 1], [0, 1, 1]]])
assert len(own) == len(hide_.v)
hide_.p0 = own
painted(hide_, cape_paint)
for j, (n, z, off, L, W, up) in enumerate(((19, 131.0, .10, .66, .36, .02), (17, 133.0, .10, .60, .34, .10), (13, 135.0, .06, .50, .32, .16))):
    for i in range(n):
        a = pi + (i - (n - 1) / 2) / ((n - 1) / 2) * (2.15 - .1 * j)
        r_ = A(sin(a), -cos(a), 0)
        wd = 1 + .55 * abs(sin(a)) ** 2
        o = A(sin(a) * (.62 + .10 * (2 - j)) * wd * U, m.P['neck'][1] + .06 * U - cos(a) * (.46 + .08 * (2 - j)) * U, m.M(A(0, 0, (z + 3.4) / 100))[2])
        ln = L * rnd.uniform(.88, 1.14)
        P = np.array([o - r_ * .12 * U + UP * .02 * U, o + r_ * .10 * U + UP * (.06 + up * .3) * U, o + r_ * (.24 + .12 * ln) * U - UP * .22 * ln * U, o + r_ * (.30 + .10 * ln) * U - UP * .72 * ln * U])
        m.add(lock(spline(P, 5), r_ + UP * .8, W * U, .075 * U, FUR, 3, 200 + 40 * j + i, .35, .45, .7), 'chest')

# ================================================================ the axe, built along the grip
g_, ax, pn = m.grip[-1]
sd = np.cross(ax, pn)
B = lambda x, y, z: g_ + sd * x * U - pn * y * U + ax * z * U            # y: where the blade looks, z: up the shaft
F_ = lambda *q: np.array([B(*x) for x in q])
m.bone('axe', B(0, 0, 0), B(0, 0, 1.2), 'hand.R')
q = np.linspace(0, 1, 40)
SH = np.array([B(0, .035 * sin(z * 3.0), -3.75 + 7.55 * z) for z in q])
g = tube(SH, U * (.060 + .012 * cos(q * 2 * pi * 3)), 16, 1, sharp=180)
g.col[:, :3] = ramp([(0, C1), (.5, C0), (1, C1)], np.clip((g.v - B(0, 0, -3.75)) @ ax / (7.55 * U), 0, 1))
m.add(g.use('skin'), 'axe')
for z0, z1, tn in ((-.75, .75, 13), (1.75, 2.30, 6), (-2.9, -2.3, 6)):     # wrappings
    h = np.linspace(0, 1, 16 * tn)
    cn = np.array([B(0, .035 * sin((z0 + (z1 - z0) * k + 3.75) / 7.55 * 3.0), z0 + (z1 - z0) * k) for k in h])
    d = np.outer(cos(h * tn * 2 * pi), sd) + np.outer(sin(h * tn * 2 * pi), pn)
    m.add(cord(cn + d * .070 * U, d, .040 * U, .55, False, None, C2 if z0 < 1 else GO, 6, 'skin' if z0 < 1 else 'metal'), 'axe')
for z in (-3.60, -1.0, 1.0, 1.62, 2.45):
    m.add(lathe([(.065 * U, -.06 * U), (.100 * U, -.055 * U), (.112 * U, 0), (.100 * U, .055 * U), (.065 * U, .06 * U)], 20, 1, 180).aim(B(0, .035 * sin((z + 3.75) / 7.55 * 3.0), z), ax).paint(GO).use('metal'), 'axe')
m.add(tone_rod(F_((0, 0, -3.62), (0, 0, -3.95), (0, 0, -4.12)), [.085 * U, .055 * U, .018 * U], B1, B3, 16), 'axe')
# the blade: a shoulder bone cut to a crescent, one smooth lens from the socket to a rolled edge
edge_ = spline(np.array([(.30, 4.72), (.86, 4.30), (1.24, 3.72), (1.34, 3.14), (1.20, 2.56), (.82, 2.02), (.30, 1.66)]), 7)
root_ = np.stack([np.full(len(edge_), .02), np.linspace(3.80, 2.66, len(edge_))], 1)
nt = len(edge_)
tt = np.linspace(0, 1, nt)
sv = np.concatenate([np.linspace(0, .86, 13), [.92, .96, .985]])


def on_blade(s_, i, sg):
    """Point of the blade: s_ = 0 socket .. 1 edge, i = place along it, sg = side."""
    s_ = np.asarray(s_, float)
    pull = .16 * sin(pi * s_) * np.abs(2 * tt[i] - 1) ** 2 * np.sign(tt[i] - .5) * -1      # both horns of the crescent curve in at the neck
    y = root_[i, 0] * (1 - s_) + edge_[i, 0] * s_
    z = root_[i, 1] * (1 - s_) + edge_[i, 1] * s_ - pull * 1.1
    th = (.125 * (1 - s_) ** 1.2 + .040 + .030 * np.exp(-((s_ - .80) / .07) ** 2)) * np.sqrt(np.clip(1 - np.maximum(s_ - .93, 0) ** 2 / .0049, 0, 1)) * (.55 + .45 * sin(pi * np.clip(tt[i], .04, .96)) ** .5)
    return g_ + (-pn * (y * U)[..., None] if np.ndim(y) else -pn * y * U) + ax * (z * U)[..., None] + sd * (sg * th * U)[..., None]


I_ = np.arange(nt)
rows = [np.array([on_blade(np.array(x), i, 1.) for i in I_]) for x in sv] + [np.array([on_blade(np.array(1.0), i, 0.) for i in I_])] + [np.array([on_blade(np.array(x), i, -1.) for i in I_]) for x in sv[::-1]]
R_n = len(rows)
v = np.vstack(rows)
f = [(j * nt + i, j * nt + i + 1, (j + 1) * nt + i + 1, (j + 1) * nt + i) for j in range(R_n - 1) for i in range(nt - 1)]
for e_ in (0, nt - 1):                                                   # close the two rims
    for j in range(R_n // 2):
        k = R_n - 1 - j
        q4 = (j * nt + e_, (j + 1) * nt + e_, (k - 1) * nt + e_, k * nt + e_)
        q4 = tuple(dict.fromkeys(q4))
        if len(q4) > 2:
            f.append(q4 if e_ == 0 else q4[::-1])
g = Geo(v, f, mat='bone', sharp=180)
mid = v.mean(0)
if sum(np.dot(v[x[0]] - mid, np.cross(v[x[1]] - mid, v[x[2]] - mid)) for x in f) < 0:
    g.f = [x[::-1] for x in g.f]
ss = np.concatenate([np.repeat(np.concatenate([sv, [1], sv[::-1]]), nt)])
g.col[:, :3] = ramp([(0, B0), (.30, B1), (.62, B2), (.84, B2), (.86, B3), (1, '#ffffff')], ss)
g.keep = True
m.add(g, 'axe')
for sg in (1, -1):                                                       # carved lines filled with gold, that follow the edge
    for x, a0, rr in ((.70, 3, .020), (.60, 6, .011)):
        P = np.array([on_blade(np.array(x), i, float(sg)) for i in range(a0, nt - a0)])
        m.add(cord(P + sd * sg * .004 * U, np.tile(sd * sg, (len(P), 1)), rr * U, .8, False, None, GO), 'axe')
    for k in range(5):                                                   # a row of small suns between them and the socket
        i = int(round(nt * (.22 + .14 * k)))
        P = on_blade(np.array(.36), i, float(sg))
        m.add(ball((.050 * U, .050 * U, .022 * U), 12, 7).aim(P, sd * sg).paint(GO).use('metal'), 'axe')
    m.jewel((B(0, .06, 3.22) + sd * sg * .165 * U, sd * sg, None), .150, AMB, GO, 10, 1.0, 'axe')
m.add(tone_rod(F_((0, .05, 3.24), (0, -.35, 3.32), (0, -.72, 3.62), (0, -.92, 4.10), (0, -.90, 4.42)), np.array([.22, .19, .135, .075, .022]) * U, B0, B3, 11, 5), 'axe')
for i, z in enumerate((2.62, 3.86)):
    m.add(lathe([(.13 * U, -.10 * U), (.175 * U, -.09 * U), (.190 * U, 0), (.175 * U, .09 * U), (.13 * U, .10 * U)], 20, 1, 180).aim(B(0, .02, z), ax).paint(GO).use('metal'), 'axe')
for i, (dx, L) in enumerate(((-.07, .95), (.07, .80), (0, 1.1))):         # a tail of hide strips below the head
    p = F_((dx, -.10, 2.42), (dx * 1.8, -.20, 2.20), (dx * 2.4, -.24, 2.42 - L * .6), (dx * 2.2, -.20, 2.42 - L))
    m.add(tone(sweep(spline(p, 6), -pn * -1 + sd * dx, U * np.linspace(.055, .075, 19), .010 * U, 0, 10), [(0, C1), (.7, C2), (.72, GO), (.80, GO), (.82, OCH), (1, OCH)]).use('skin'), 'axe')
    m.add(tone_rod(np.array([p[-1] + ax * .02 * U, p[-1] - ax * .10 * U, p[-1] - ax * .20 * U]), [.034 * U, .030 * U, .010 * U], B1, B3), 'axe')

for g in m.parts:                                                        # amber, not rose: deep honey below, light above
    if g.mat == 'gem':
        l_ = g.col[:, :3].sum(1)
        g.col[:, :3] = ramp([(0, '#6a2400'), (.5, '#f07800'), (1, '#ffb52e')], (l_ - l_.min()) / (np.ptp(l_) + 1e-9))

# ================================================================ effects
AMBER, HOTT, PALE = '#ff9a1c', '#ffd27a', '#fff4d8'


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


REL, HIT, CAT = 21, 32, 45                                             # let go, blow, catch
Q0, Q4 = A(-.55, -1.05, 1.75), A(-.72, -.62, 1.62)
PATH = np.array([Q0, (-1.35, -1.85, 1.62), (-.95, -3.05, 1.45), (.10, -3.55, 1.38), (1.10, -2.95, 1.50), (1.30, -1.75, 1.70), Q4])
PT = [REL, 25, 29, HIT, 36, 40, CAT]
fly = lambda f: np.array([pchip(PT, PATH[:, i], np.array([float(f)]))[0] for i in range(3)])
HP = A(.05, -3.62, 1.30)
tr = np.array([fly(f) for f in np.linspace(REL, CAT, 61)])
for i, (a, b) in enumerate(((0, 30), (30, 60))):                         # the way out and the way home, a flat band of light each
    p = tr[a:b + 1]
    q = np.linspace(0, 1, len(p))
    T = np.gradient(p, axis=0); T = T / np.linalg.norm(T, axis=1, keepdims=True)
    S_ = np.cross(T, UP); S_ /= np.linalg.norm(S_, axis=1, keepdims=True)
    for w, dz, al in ((.42, 0, .85), (.13, .22, .8)):
        k = w * np.maximum(q, .02) ** .7 * np.sqrt(np.clip((1.0 - q) / .22, .0004, 1))
        rows = [p + S_ * (k * x)[:, None] + UP * dz for x in (-1, -.45, .45, 1)]
        n = len(p)
        v = np.vstack(rows)
        c = np.vstack([np.tile(np.append(rgb(cc), 1), (n, 1)) for cc in (AMBER, HOTT, HOTT, AMBER)])
        c[:, 3] = np.concatenate([0 * q, al * q, al * q, 0 * q])
        f = [(j * n + i_, j * n + i_ + 1, (j + 1) * n + i_ + 1, (j + 1) * n + i_) for j in range(3) for i_ in range(n - 1)]
        if f'fx_band{i}' not in m.bones:
            fxb(f'fx_band{i}', p[-1])
        m.add(Geo(v, f, c, mat='fx', sharp=180), f'fx_band{i}')
fxb('fx_whirl', tr[0])
for R, w, c0, c1 in ((1.02, .34, HOTT, AMBER), (.62, .14, PALE, AMBER)):
    m.add(disc_ring(R, w, 60, c0, c1, .85, 0).move(*tr[0]), 'fx_whirl')
fxb('fx_star', HP)
m.add(star(1.35, 5, .13, '#ffffff', HOTT).aim(HP, (0, -.3, .95), (0, 1, .3)), 'fx_star')
fxb('fx_ring', HP); m.add(disc_ring(1.05, .24, 72, PALE, AMBER, 1, 0).aim(HP, (0, -.3, .95), (0, 1, .3)), 'fx_ring')
fxb('fx_ring2', HP * [1, 1, 0] + UP * .05); m.add(disc_ring(1.45, .20, 80, HOTT, AMBER, .95, 0).move(*(HP * [1, 1, 0] + UP * .05)), 'fx_ring2')
CHIP = []
for i in range(9):                                                      # smooth splinters of old bone and amber
    a = 2 * pi * i / 9
    d = unit(A(cos(a), sin(a) * .8 - .1, .55 + .25 * (i % 3)))
    n = fxb(f'fx_chip{i}', HP)
    g = ball((.055, .055, .13), 10, 7).aim(HP, d)
    m.add((g.paint(B2).use('bone') if i % 3 else g.paint(AMBER).use('glow:' + AMBER)), n, fx=not i % 3)
    CHIP.append(d)
# the guard: a rib cage of light that shuts round him, a sternum, a ring on the ground
RIBS = []
for k in range(6):
    z = .55 + .40 * k
    s_ = (.86, 1.0, 1.08, 1.08, .98, .78)[k]
    a = np.linspace(pi, .10, 26)
    for q in (1, -1):
        P = np.stack([q * 1.22 * s_ * sin(a), -.18 - 1.16 * s_ * cos(a) , z + .26 * sin(a * .5 + pi / 2 * 0) - .30 * (1 - a / pi) ** 2], 1)
        n = fxb(f'fx_rib{k}{"L" if q > 0 else "R"}', P[0])
        t = np.linspace(0, 1, 26)
        g = tube(P, .058 * (1.05 - .62 * t) * (.7 + .5 * sin(pi * t)), 7, 1, sharp=180)
        g.col[:, :3] = ramp([(0, AMBER), (.6, HOTT), (1, PALE)], np.clip(-(g.v[:, 1] - .9) / 2.2, 0, 1))
        m.add(g.use('glow:' + HOTT), n, fx=True)
        N_ = P - A(0, -.18, 0) - P * [0, 0, 1]; N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
        up_ = np.outer(sin(pi * np.clip(t, .03, .97)) ** .5, UP)
        v = np.vstack([P - up_ * .16, P, P + up_ * .16])
        c = np.tile(np.append(rgb(AMBER), 0.), (78, 1)); c[26:52, 3] = .42
        f = [(j * 26 + i, j * 26 + i + 1, (j + 1) * 26 + i + 1, (j + 1) * 26 + i) for j in (0, 1) for i in range(25)]
        m.add(Geo(v, f, c, mat='fx', sharp=180), n)
        RIBS.append((n, q, k))
fxb('fx_spine', (0, 1.0, .3))
for k in range(9):
    z = .42 + .29 * k
    m.add(ball((.085, .075, .10), 12, 8).move(0, 1.0 - .02 * k, z).paint(HOTT).use('glow:' + HOTT), 'fx_spine', fx=True)
fxb('fx_stern', (0, -1.36, 1.75))
m.add(sweep(np.array([(0, -1.34, z) for z in np.linspace(2.45, .95, 9)]), FRONT, np.array([.10, .10, .075, .07, .07, .065, .06, .05, .02]), .035, 0, 14).paint(PALE).use('glow:' + HOTT), 'fx_stern', fx=True)
fxb('fx_floor', (0, -.15, .04)); m.add(disc_ring(1.62, .20, 80, HOTT, AMBER, 1, 0).move(0, -.15, .04), 'fx_floor')
fxb('fx_floor2', (0, -.15, .05)); m.add(disc_ring(1.95, .09, 80, PALE, AMBER, .9, .1).move(0, -.15, .05), 'fx_floor2')
BL = A(0, -1.50, 1.75)
fxb('fx_spark', BL); m.add(star(1.0, 5, .13, '#ffffff', HOTT).aim(BL, (0, -.5, .86), (0, .86, .5)), 'fx_spark')


# ================================================================ posture and moves
def ready(p, at, along=(-.06, -.05, 1), palm=(1, .1, 0), left=None, lp=(1, .55, -.3), pole=(-.9, .6, -.7), W=None):
    m.hold(p, -1, A(*at), along, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lp, W)
    return p


READY = ready(m.stand(1, 8, 1.30, -10), (-.86, -.56, 1.42), left=(.60, -.10, 1.30))
m.stance(READY)
BREATH = ready(m.stand(1, 9, 1.30, 4), (-.86, -.56, 1.42), left=(.62, -.11, 1.325))
BREATH['hips']['loc'] = (.11 * U, 0, -.045 * U); BREATH['chest'] = (-2, 5, 6); BREATH['head'] = (-1, -2, 8)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 74), loop=True, step=3)

L = 74
WIND = ready(m.fight(1, .35, 1.0, 62, -4, (0, .35)), (-.95, .62, 2.02), (-.10, .55, .85), (.7, .6, -.3), (.42, -.85, 1.80), (.9, .1, -.6), (-.6, .9, .2))
THROW = ready(m.fight(1, .72, 1.25, -18, 16, (0, -.45)), (-.42, -1.18, 1.78), (-.95, -.10, .28), (.1, .2, -1), (.78, .22, 1.52), (.5, .9, -.4), (-.9, .4, -.5))
FOLLOW = ready(m.fight(1, .80, 1.25, -40, 18, (0, -.55)), (.10, -1.18, 1.42), (-.9, -.35, .2), (0, .4, -.9), (.82, .34, 1.45), (.4, .9, -.4), (-.9, .2, -.6))
WAIT = ready(m.fight(1, .55, 1.15, 10, 8, (0, -.20)), (-.72, -.72, 1.72), (-.3, -.1, 1), (.75, .1, -.4), (.66, -.62, 1.45), (.9, .4, -.6))
CATCH = ready(m.fight(1, .62, 1.15, 40, 2, (0, .10)), (-.98, -.05, 1.70), (-.22, .30, 1), (.9, .2, 0), (.60, -.66, 1.50), (.9, .4, -.6))
COM = B(0, .3, 2.0)                                                     # it turns about a point below its head
R0 = Matrix([list(ax), list(-pn), list(np.cross(ax, -pn))]).transposed()


def flight(a, f):
    """The axe leaves the hand, spins flat over the ground and comes home."""
    if not REL <= f <= CAT:
        return
    H_ = a.d('hand.R')
    qh, ph = H_.to_quaternion(), H_ @ Vector(B(0, 0, 0))
    ch = H_ @ Vector(COM)
    phi = math.radians(200 - 52 * (f - REL))
    s_ = Vector((cos(phi), sin(phi), .06)).normalized()
    b_ = Vector((sin(phi), -cos(phi), 0)).normalized()
    W1 = (Matrix([list(s_), list(b_), list(s_.cross(b_))]).transposed() @ R0.transposed()).to_quaternion()
    w = curve(f, {REL: 0, REL + 3: 1, CAT - 3: 1, CAT: 0})
    Wq = qh.slerp(W1 if qh.dot(W1) > 0 else -W1, w)
    c = ch.lerp(Vector(fly(f)), curve(f, {REL: 0, REL + 4: 1, CAT - 4: 1, CAT: 0}))
    a.put('axe', c - Wq @ Vector(COM - B(0, 0, 0)), Wq)


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], np.array([float(f)]))[0])


K = m.blink({}, 60)
for f in range(REL + 1, CAT + 1):
    d = fly(f) - tr[0]
    s_ = min(1, (f - REL) / 4) * min(1, (CAT - f) / 4)
    K.setdefault(f, {})['fx_whirl'] = dict(scale=max(s_, HIDDEN), loc=tuple(d))
K.setdefault(REL, {})['fx_whirl'] = dict(scale=HIDDEN, loc=(0, 0, 0))
show(K, 'fx_band0', (REL + 1, .0), (HIT - 2, .96), (HIT + 2, 1), (HIT + 8, 0)); show(K, 'fx_band1', (HIT, 0), (CAT - 4, .96), (CAT - 1, 1), (CAT + 4, 0))
show(K, 'fx_star', (HIT - 2, .2), (HIT + 1, 1.1), (HIT + 4, 1.0), (HIT + 8, 0))
show(K, 'fx_ring', (HIT - 1, .2), (HIT + 5, 1.3), (HIT + 8, 1.4), (HIT + 11, 0)); show(K, 'fx_ring2', (HIT - 1, .1), (HIT + 6, 1.15), (HIT + 9, 1.2), (HIT + 13, 0))
for i, d in enumerate(CHIP):
    k = .9 + .2 * (i % 3)
    show(K, f'fx_chip{i}', (HIT - 1, 0, (0, 0, 0), (0, 0, 0)), (HIT + 3, 1.3, tuple(d * .7 * k), (120, 0, 60)), (HIT + 9, 1.2, tuple(d * 1.25 * k), (260, 0, 150)), (HIT + 15, 0, tuple(d * 1.5 * k - UP * .55), (380, 0, 220)))
m.play('attack', L, {11: WIND, 14: WIND, REL: THROW, 27: FOLLOW, 38: WAIT, CAT: WAIT, CAT + 5: CATCH, 60: ready(m.stand(1, 10, 1.30, -8), (-.90, -.36, 1.55), left=(.60, -.16, 1.32))}, K, flight, hit=HIT)

DL, GA, GB = 70, 15, 48
LIFT = ready(m.fight(1, .10, .95, 14, -4, (0, .05)), (-.24, -.86, 1.95), (0, -.05, 1), (1, .3, 0), (.20, -.84, 1.62), (1, .2, -.5))
PLANT = ready(m.fight(1, .42, 1.10, 14, 10, (0, .10)), (-.06, -.92, 1.43), (0, -.02, 1), (1, .35, 0), (.17, -.86, 1.62), (1, .2, -.5))
SHOVE = ready(m.fight(1, .55, 1.10, 14, 14, (0, .28)), (-.06, -.86, 1.43), (0, .03, 1), (1, .35, 0), (.17, -.80, 1.60), (1, .2, -.5))
K = m.blink({}, 29, 60, shut=.35)
for n, q, k in RIBS:
    s0 = 9 + abs(k - 2)
    sh = lambda a: (0, 0, -q * a)
    show(K, n, (s0, .30, (0, 0, 0), sh(-85)), (s0 + 4, 1.0, (0, 0, 0), sh(-70)), (s0 + 8, 1.0, (0, 0, 0), sh(5)), (s0 + 10, 1, (0, 0, 0), sh(0)), (27, 1, (0, 0, 0), sh(0)), (30, 1.0, (0, 0, 0), sh(-9)), (35, 1, (0, 0, 0), sh(0)),
         (GB - 1, 1, (0, 0, 0), sh(0)), (GB + 5 + k % 3, .7, (0, 0, 0), sh(-60)), (GB + 9 + k % 3, 0, (0, 0, 0), sh(-80)))
show(K, 'fx_spine', (7, .0), (12, 1), (GB, 1), (GB + 8, 0)); show(K, 'fx_stern', (16, 0), (20, 1.08), (22, 1), (27, 1), (30, 1.12), (35, 1), (GB - 2, 1), (GB + 3, 0))
show(K, 'fx_floor', (9, .2), (16, 1.05), (19, 1), (GB, 1), (GB + 8, 0)); show(K, 'fx_floor2', (12, .3), (20, 1), (28, 1), (32, 1.15), (GB - 2, 1), (GB + 5, 0))
show(K, 'fx_spark', (26, .2), (29, 1.15), (32, 1), (36, 0))
m.play('defend', DL, {7: LIFT, 13: PLANT, 26: PLANT, 30: SHOVE, 36: PLANT, GB: PLANT}, K, guard=(GA, GB))

# ================================================================ summon: he kneels among old bones of light; they fall open, the eyes wake, he stands up and strikes the ground with the shaft
SL, RISE, KNOCK = 64, 17, 42


def kneel(lift=0.0, bow=1.0):
    """One knee on the ground, both hands on the planted axe."""
    p = m.stand(1, -8, 1, 0, .4)
    p['hips'] = dict(rot=(8, 0, -10), loc=(0, .10 * k_, -(1.80 - lift) * U))
    p['spine'] = (9 * bow, 0, 3); p['chest'] = (10 * bow, 0, 4); p['neck'] = (13 * bow, 0, 0); p['head'] = (17 * bow, 0, 3)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.24 * k_, -.40 * k_, an), (.30, -1, .3), 8)
    m.place(p, 'leg.R', (-.20 * k_, .62 * k_, an + .18 * k_), (-.2, -1, -.8), quat((58, 0, -6)))
    return ready(p, (-.16, -.84, 1.43), (0, -.02, 1), (1, .35, 0), (.12, -.78, 1.60), (1, .2, -.5))


k_ = 2.6 / 2.5
KN = kneel()
HIGH = ready(m.stand(1, 6, 1.35, 0), (-.62, -.62, 2.06), (-.10, -.12, 1), (1, .2, 0), (.70, -.40, 1.30), (.9, .4, -.6))
HIGH['chest'] = (-6, *HIGH['chest'][1:]); HIGH['head'] = (-9, 0, HIGH['head'][2])
STRUCK = ready(m.stand(1, 8, 1.35, 0), (-.72, -.72, 1.40), (-.02, -.02, 1), (1, .2, 0), (.74, -.34, 1.26), (.9, .4, -.6))
STRUCK['hips'] = dict(STRUCK['hips'], loc=(*STRUCK['hips']['loc'][:2], -.075 * U)); STRUCK['chest'] = (6, *STRUCK['chest'][1:]); STRUCK['head'] = (3, 0, STRUCK['head'][2])
K = {}
for f_, v in ((0, .06), (RISE - 3, .06), (RISE + 3, 1.25), (34, 1.05), (KNOCK - 2, 1), (KNOCK + 2, 1.3), (KNOCK + 12, 1), (SL, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
for n, q, k in RIBS:                                                    # they stand shut round him, and fall open from the top
    sh = lambda a: (0, 0, -q * a)
    s0 = RISE - 3 + (5 - k)
    show(K, n, (0, .92, (0, 0, 0), sh(0)), (s0, 1, (0, 0, 0), sh(0)), (s0 + 8, .95, (0, 0, 0), sh(-60)), (s0 + 13, 0, (0, 0, 0), sh(-80)))
show(K, 'fx_spine', (0, .95), (RISE, 1), (RISE + 13, 0))
show(K, 'fx_floor2', (0, .75), (RISE, 1), (RISE + 9, 0))
bt = A(-.74, -.72, 0)
at_ = lambda n, z=.05: tuple(bt * [1, 1, 0] + UP * z - np.asarray(m.bones[n][0]))
show(K, 'fx_ring2', (KNOCK - 1, .1, at_('fx_ring2')), (KNOCK + 6, .95, at_('fx_ring2')), (KNOCK + 9, 1.05, at_('fx_ring2')), (KNOCK + 14, 0, at_('fx_ring2')))
for i, d in enumerate(CHIP):
    c0 = np.array(at_(f'fx_chip{i}', .10))
    r_ = d * [1, 1, 0]
    show(K, f'fx_chip{i}', (KNOCK - 1, 0, tuple(c0), (0, 0, 0)), (KNOCK + 3, 1.0, tuple(c0 + r_ * .45 + UP * .42), (120, 0, 60)), (KNOCK + 7, .95, tuple(c0 + r_ * .75 + UP * .40), (240, 0, 130)), (KNOCK + 12, 0, tuple(c0 + r_ * 1.0), (330, 0, 190)))
m.play('summon', SL, {0: KN, RISE - 4: KN, RISE + 5: kneel(.35, .35), 34: HIGH, 38: HIGH, KNOCK: STRUCK, KNOCK + 6: STRUCK, SL: READY}, K)
to_, by_ = (m.clips[n]['keys'] for n in ('idle', 'summon'))                # cape, braids and tassels hang at the end exactly as idle begins
for f, p in by_.items():
    t = float(smoothstep(f, SL - 16, SL))
    for b, k in p.items():
        if t > 0 and b in to_[0] and not b.startswith('fx'):
            e = to_[0][b]
            q0, q1 = (quat(x.get('rot', (0, 0, 0))) for x in (k, e))
            k['rot'] = deg(q0.slerp(q1 if q0.dot(q1) > 0 else -q1, t))
            k['loc'] = tuple(A(*k.get('loc', (0, 0, 0))) * (1 - t) + A(*e.get('loc', (0, 0, 0))) * t)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 4), ('body', 160, 8), ('head', 28, 0), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 800)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=-4, zoom=1.14, shift=(-.02, 0)), ao_tint='#5a3a2a', ao=0 if '--draft' in sys.argv else .5)
