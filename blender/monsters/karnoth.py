"""Karnoth, Bone-Mask Hunter: a lean, crouching hunter of the red hills who wears the beast he hunted: its skull as a closed mask with embers in it,
its feathers as a collar and crest, its striped hide and tail behind him. A sickle claw as long as an arm on his spear, a painted shell on the forearm.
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

    def _weights(s, g):
        return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])} if g.w[0] == 'fixed' else super()._weights(g)

    def finish(s, **kw):
        s.final = '--draft' not in sys.argv
        super().finish(**kw)

    def add(s, geo, *a, **k):
        if geo.mat == 'metal':                                           # no metal on him: every edge is raw hide or bone
            geo.mat = 'bone'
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


def grid(P, closed=False):
    n, k = P.shape[:2]
    return [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]


def outward(g):
    v = g.v - g.v.mean(0)
    if sum(np.dot(v[q[0]], np.cross(v[q[j]], v[q[j + 1]])) for q in g.f for j in range(1, len(q) - 1)) < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def feather(path, w, t, face, tip=.30, root=.35, sides=12, rows=11):
    """A broad smooth feather with a round end. q = (across -1..1, side, along 0..1)."""
    c = spline(path, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    d /= d[-1]
    s = np.concatenate([np.linspace(0, 1 - tip, rows - 5, endpoint=False), 1 - tip + tip * np.sin(np.linspace(0, np.pi / 2, 6))])
    k = np.where(s < 1 - tip, root + (1 - root) * np.sin(np.pi / 2 * np.clip(s / (1 - tip), 0, 1)) ** .9, np.sqrt(np.clip(1 - ((s - 1 + tip) / tip) ** 2, 0, 1)))
    c = np.stack([np.interp(s, d, c[:, j]) for j in range(3)], 1)
    T, S, F = frame_along(c, face)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    x, y = np.cos(a), np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8
    v, q = [], []
    for i in range(len(s) - 1):
        v.append(c[i] + np.outer(x, S[i]) * w / 2 * k[i] + np.outer(y - .9 * x * x, F[i]) * t / 2 * min(1, .3 + k[i]))
        q.append(np.stack([x * k[i], y, np.full(sides, s[i])], 1))
    n = len(v)
    v, q = np.vstack(v + [c[-1:], c[:1]]), np.vstack(q + [[[0, 0, 1]], [[0, 0, 0]]])
    f = grid(np.zeros((n, sides, 3)), True) + [((n - 1) * sides + j, (n - 1) * sides + (j + 1) % sides, n * sides) for j in range(sides)]
    f += [((j + 1) % sides, j, n * sides + 1) for j in range(sides)]
    g = outward(Geo(v, f, sharp=180))
    g.p0 = q
    g.t = q[:, 2]
    return g


# ================================================================ the hunter
m = Hunter('karnoth', 'Karnoth, Bone-Mask Hunter', H=1.95, build='m', deck='Dino', role='small', attribute='EARTH', type='Warrior', level=4, atk=1900, defense=1000,
           accent='#ff7a2a', range='melee', reach=3.4,
           lore='He followed the last raptor of the red hills for nine winters, and came home wearing its face. '
                'The embers in the skull were not his doing; they were still warm when he found it.')
U = m.U
C0, C1, C2, C3 = '#3a1c0d', '#663417', '#8d4f2a', '#bd7f48'             # chestnut, dark to light
B0, B1, B2, B3 = '#7a5a38', '#c9a878', '#ecd8b0', '#fff5df'             # bone
EM, EM2, VER, INK = '#ff5a12', '#ffc06a', '#c23a16', '#2a1a12'
CORD = '#dcbf8c'                                                        # rolled edges of raw hide

m.hands(left=125, right=150)
m.suit(INK)
HC = m.HC

# ================================================================ the mask: a raptor skull, closed over the face
SKS = .95
P_ = lambda *p: tuple(HC + A(*p) * U * SKS)
big = lambda r: tuple(q * SKS * U for q in r) if isinstance(r, tuple) else r * SKS * U
SE = lambda c, r, k=.10, **kw: Ell(P_(*c), big(r), k=k * U, **kw)
SL = lambda path, r, k=.10, **kw: Limb([P_(*p) for p in path], [big(q) for q in r], k=k * U, **kw)
orbit = [SE((.300, -.520, .050), (.170, .235, .150), .06, rot=(8, -12, 24), cut=True)]
window = [SE((.225, -.930, -.055), (.110, .150, .072), .05, rot=(16, 0, 10), cut=True)]
nose = [SE((.120, -1.270, -.150), (.065, .075, .042), .04, rot=(18, 0, 12), cut=True)]
skull = Sculpt(
    SE((0, .10, .11), (.460, .540, .415)),
    SL([(0, -.22, .10), (0, -.64, .030), (0, -1.03, -.085), (0, -1.40, -.205)], [(.410, .310, .250), (.270, .215, .185), (.190, .160, .140), (.125, .125, .105)], .16, up=(0, -.25, .97)),
    *two(SL([(.085, -.96, .045), (.215, -.74, .165), (.375, -.47, .225), (.465, -.12, .275), (.475, .20, .320), (.450, .50, .375)], [.045, .080, .108, .100, .080, .045], .08)),
    *two(SL([(.140, -1.12, -.200), (.280, -.72, -.190), (.425, -.32, -.180), (.480, .10, -.120)], [(.060, .055), (.075, .070), (.085, .085), (.075, .100)], .10)),
    *two(SE((.44, .30, .00), (.10, .20, .24), .10)),
    *two(*orbit, *window, *nose))
g = skull.mesh(.0135, relax=26)
cuts = two(*orbit, *window, *nose)


def skull_paint(p, q):
    v = (p - HC) / U / SKS
    ax_, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
    c = ramp([(0, B1), (.45, B2), (1, B3)], np.clip((z + .30) / .80, 0, 1))
    c = lay(c, B1, smoothstep(y, -.05, .55) * .7)
    c = lay(c, B0, smoothstep(-z, .02, .30) * smoothstep(y, -1.1, -.4) * .45)
    # one broad stroke of red earth from the brow to the nose, a fork on the crown: his sign
    w = .060 * smoothstep(y, -1.42, -1.0) * (1 - .3 * smoothstep(y, -.6, -.2))
    c = lay(c, VER, edge(np.where((y > -1.34) & (y < -.18), w, 0) - ax_ - 1e-3, .006) * (z > -.15))
    for x0, y0, y1, r in ((.0, -.08, .44, .046), (.155, .00, .50, .040), (.300, .10, .52, .032)):
        t = np.clip((y - y0) / (y1 - y0), 0, 1)
        c = lay(c, VER, edge(r * np.sqrt(np.clip(4 * t * (1 - t), 0, 1)) - np.abs(ax_ - x0 * (1 + .15 * t)) - 1e-3, .006) * (z > .20))
    d = np.min([f(p)[0] for f in cuts], 0)
    c = lay(c, C1, edge(.040 * U - np.min([f(p)[0] for f in cuts[:2]], 0), .002) * (y < -.2))
    return lay(c, '#120502', edge(.005 * U - d, .0025))


m.add(painted(g, skull_paint).use('bone'), 'head')
void = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .010 * U) for e in np.linspace(-1.35, 1.35, 20)], True)
void.v = HC + (void.v - HC) * [.86, .80, .74] - UP * .07 * U
m.add(void.paint('#140804').use('cloth').surface('smooth', 0, 0), 'head')
m.eyes('#ff7a1e', x=.235, z=.045, w=.085, h=.050, slant=.40, lift=.085)
m.add(ball(big((.040, .105, .050)), 14, 9).move(*P_(.128, -.930, -.055)).paint(EM).use('glow:' + EM), 'head', mirror=True)      # embers behind the windows
jaw = Sculpt(*two(SL([(.455, .10, -.25), (.42, -.12, -.36), (.315, -.52, -.420), (.195, -.95, -.450), (.045, -1.28, -.455)], [(.055, .120), (.065, .110), (.064, .080), (.060, .066), (.070, .064)], .08)),
             SL([(0, -1.20, -.455), (0, -1.34, -.445)], [.078, .062], .09))
g = jaw.mesh(.0140, relax=22)
v = (g.v - HC) / U / SKS
g.col[:, :3] = ramp([(0, B1), (.6, B2), (1, B3)], np.clip((v[:, 2] + .55) / .36, 0, 1))
m.add(g.use('bone'), 'head')
g = Sculpt(SL([(0, .12, -.32), (0, -.40, -.35), (0, -.82, -.33), (0, -1.12, -.30)], [(.40, .15), (.285, .12), (.165, .085), (.08, .05)], .1)).mesh(.02)
v = (g.v - HC) / U / SKS
g.col[:, :3] = ramp([(0, '#3a0f04'), (1, '#ff5a12')], smoothstep(-v[:, 1], .30, .95))
m.add(g.use('glow:#ff5a12'), 'head')                                     # the glow between the teeth


def tone_rod(P, r, c0, c1, sides=9, res=3):
    g = rod(P, r, sides, res)
    q = np.asarray(P, float)
    d = q[-1] - q[0]
    g.col[:, :3] = ramp([(0, c0), (.5, c1), (1, c1)], np.clip((g.v - q[0]) @ d / (d @ d), 0, 1))
    return g.use('bone')


def tooth(p, d, L, r):
    p, d = np.asarray(p, float), unit(d)
    m.add(tone_rod(np.array([P_(*(p - d * .05)), P_(*(p + d * L * .5 + A(0, .012, 0))), P_(*(p + d * L + A(0, .05, 0)))]), [big(r), big(r * .86), big(r * .25)], B1, B3), 'head', mirror=True)


for p, L, r in (((.050, -1.50, -.275), .12, .036), ((.120, -1.38, -.275), .19, .046), ((.165, -1.18, -.245), .13, .038), ((.200, -.96, -.215), .20, .048), ((.245, -.79, -.215), .14, .040), ((.290, -.62, -.225), .17, .044), ((.335, -.45, -.235), .11, .034)):
    tooth(p, (.04, 0, -1), L, r)
for p, L, r in (((.080, -1.28, -.43), .12, .034), ((.150, -1.08, -.42), .13, .036), ((.205, -.88, -.41), .11, .034), ((.255, -.70, -.40), .12, .034)):
    tooth(p, (.03, -.05, 1), L, r)


# ---------------------------------------------------------------- feathers
def plume(tip=VER, bar=.66, base=(C0, C2)):
    def fn(p, q):
        u, t = q[:, 0], q[:, 2]
        barb = .5 + .5 * sin((t * 1.0 - np.abs(u) * .10) * 55)
        c = ramp([(0, base[0]), (.55, base[1]), (1, base[1])], t) * (.90 + .14 * barb)[:, None]
        k = t + .06 * np.abs(u) ** 2
        c = lay(c, tip, edge(k - bar - .075, .006))
        c = lay(c, B2, edge(.036 - np.abs(k - bar - .038), .005))
        c = lay(c, C0, edge(k - .985, .006) * .5)
        c = lay(c, C3, edge(.045 * (1.1 - t) - np.abs(u) - .001, .012) * (t < .92) * .8)
        return c * (.62 + .38 * edge(q[:, 1], .2))[:, None]
    return fn


PL, PLD = plume(), plume('#e9d3a6', .72, (C0, C1))
crest = m.chain('crest', [HC + A(0, .30, .42) * U, HC + A(0, .75, .62) * U, HC + A(0, 1.25, .60) * U], 'head')
m.soft.append(dict(bones=crest, w=.55, gain=.55, amp=1.5, phase=.4, most=22))
for i, (x, up_, L) in enumerate(((0, .95, 1.25), (.10, .62, 1.38), (-.10, .62, 1.38), (.20, .26, 1.30), (-.20, .26, 1.30), (.27, -.10, 1.12), (-.27, -.10, 1.12))):
    o = HC + A(x * 1.05, .34 + .05 * (1 - abs(up_)), .40 - abs(x) * .60) * U
    d = unit(A(x * 1.5, 1, up_))
    f = np.cross(d, A(1, 0, 0)); f = unit(f if f[2] > 0 else -f)
    f = unit(f + A(np.sign(x) * .9 if x else 0, 0, 0))
    b = unit(d - UP * .55)
    g = feather([o, o + d * .45 * L * U, o + (d * .72 + b * .28) * L * U], .30 * U, .030 * U, f)
    m.add(painted(g, PL).use('cloth'), bones=['head', *crest], power=5)
# the band of hide that holds the crest
m.add(ball((.30 * U, .10 * U, .25 * U), 20, 12).move(*(HC + A(0, .44, .26) * U)).paint(C1).use('skin'), 'head')
rnd = np.random.default_rng(4)
NY = m.P['neck'][1]
for j, (n, z, r0, L, W, dn, span) in enumerate(((15, 134.0, .60, 1.18, .37, .52, 2.25), (13, 137.0, .46, .86, .34, .22, 2.35), (9, 139.4, .34, .56, .29, -.12, 2.05))):
    for i in range(n):
        a = pi + (i - (n - 1) / 2) / ((n - 1) / 2) * span
        s_ = abs(sin(a))
        r_ = A(sin(a), -cos(a), 0)
        fr = float(smoothstep(-r_[1], .1, .8))                          # shorter in front
        l_ = L * (1 - .45 * fr) * (1 + .12 * float(smoothstep(r_[1], .3, 1))) * rnd.uniform(.96, 1.04)
        o = A(sin(a) * r0 * (1 + .45 * s_) * U, NY + .04 * U - cos(a) * r0 * .82 * U, m.M(A(0, 0, z / 100))[2] - .05 * s_ * U)
        d = unit(r_ - UP * (dn + .5 * fr))
        nr = unit(np.cross(np.cross(d, UP), d))
        P = [o - d * .10 * U, o + d * .5 * l_ * U + nr * .05 * U, o + (d - UP * .34) * l_ * U]
        g = feather(P, W * U, .034 * U, nr)
        m.add(painted(g, PLD if j == 1 else PL).use('cloth'), 'chest')

# ================================================================ hide and leather, layer on layer
leather = lambda a, b, f: (lambda c: ramp([(0, a), (1, b)], np.clip(f(c), 0, 1)))
bust = lambda c: 131.5 - c.z - .15 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 91, bust(c), c.trunk + 1), .020, leather(C1, C0, lambda c: (c.z - 90) / 30), None, mat='skin')
m.shell(lambda c: lo(bust(c) - 1.0, c.z - 110.0 + .22 * np.maximum(12 - c.ax, 0) - .10 * c.x * (c.y < 0), c.trunk + .5), .050, leather(C1, C2, lambda c: (c.z - 106) / 20), CORD, mat='bone', double=True, relax=12, trim_r=.012)
for k in range(2):                                                    # two bands of hide round the waist
    m.shell(lambda c, k=k: lo(c.z - (95.0 + 6.0 * k) + .10 * np.maximum(9 - c.ax, 0), (103.0 + 6.0 * k) - c.z - .10 * np.maximum(9 - c.ax, 0), c.trunk + 2), .036 + .008 * k, leather(C2, C1, lambda c: .5 + c.y / 26), CORD, mat='skin', trim_r=.008, relax=8)
m.gorget((C0, C1), 2, trim=CORD, high=139.8, point=2.0, wide=.86)
a = np.linspace(0, 2 * pi, 40, endpoint=False)                          # a rolled scarf of hide closes the neck under the mask
for z_, r_n, r_t in ((140.6, .300, .115), (138.4, .365, .120)):
    P = np.stack([r_n * U * sin(a), NY + .03 * U - r_n * .95 * U * cos(a), m.M(np.stack([0 * a, 0 * a, (z_ + .5 * sin(a * 2 + z_)) / 100], 1))[:, 2]], 1)
    c = cord(P, np.stack([sin(a), -cos(a), 0 * a], 1), r_t * U * (1 + .10 * sin(a * 3 + z_)), 1, True, None, C3, 14, 'cloth')
    c.grad(C2, C3, 'z')
    m.add(c, bones=['neck', 'chest'], power=2)
aa = np.linspace(-1.0, 1.0, 34)                                        # a string of claws on the breast
NZ = lambda a: 129.5 - 6.4 * cos(np.clip(a, -1, 1) * pi / 2) ** .9
P = m.torso(aa, NZ(aa), np.full(34, .085 * U))
m.add(cord(P, P * [1, 1, 0] - A(0, m.P['chest'][1], 0), .018 * U, 1, False, None, C0, 6, 'skin'), 'chest')
le = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
for a in np.interp(np.linspace(.12, .88, 7) * le[-1], le, aa):
    o = m.torso(np.array([a]), NZ(a), np.array([.100 * U]))[0]
    r_ = A(sin(a), -cos(a), 0)
    L_ = .34 * (1 - .45 * abs(a)) * U
    m.add(rod(np.array([o + UP * .03 * U, o - UP * L_ * .5 + r_ * .055 * U, o - UP * L_ + r_ * .005 * U]), [.050 * U, .044 * U, .010 * U], 10, 4).grad(B3, B1, 'z').use('bone'), 'chest')
    m.add(ball((.050 * U, .050 * U, .034 * U), 12, 7).move(*(o + UP * .035 * U + r_ * .012 * U)).paint(VER).use('bone'), 'chest')
P = np.array([m.torso(np.array([a]), 128.0 - 22.0 * (x ** 1.0), np.array([.082 * U]))[0] for x, a in zip(np.linspace(0, 1, 22), np.linspace(-.95, 1.25, 22))])
g = sweep(P, P * [1, 1, 0] - A(0, m.P['chest'][1], 0), .085 * U, .022 * U, 0, 12)      # the strap across
g.tint(CORD, smoothstep(np.abs(g.u), .70, .82))
g.col[np.abs(g.u) < .7, :3] = rgb(C0)
m.fit(g.use('skin'))
for k in range(3):                                                    # three claw strokes of red earth on the breast
    m.draw([(-9.5 + 2.4 * k, 117.0 - .5 * k), (-8.3 + 2.4 * k, 113.5 - .5 * k), (-8.5 + 2.2 * k, 109.5 - .2 * k)], off=.052, r=.026, col=VER, mat='skin')
for k in range(5):                                                    # the spine of the hide runs down his back
    o = m.torso(np.array([pi]), 119.0 - 5.0 * k, np.array([.075 * U]))[0]
    m.fit(ball((.125 * U * (1 - .07 * k), .080 * U, .085 * U), 16, 10).move(*o).grad(B1, B3, 'z').use('bone'))
# ---- arms
m.shell(lambda c: lo((c.up - .42) * 29, (.90 - c.up) * 29, c.arm + 1.5), .032, leather(C2, C0, lambda c: c.up), CORD, mat='bone', double=True)
m.shell(lambda c: lo((c.fo - .12) * 24, (1.00 - c.fo) * 24, c.arm), .030, leather(C1, C0, lambda c: c.fo), CORD, mat='skin', lift=lambda c: .050 * smoothstep(c.fo, .50, .12) + .010 * np.abs(sin(c.fo * 19)))
m.shell(lambda c: lo((c.fo - .24) * 24, (.80 - c.fo) * 24, c.arm, 40. * (c.x < 0) - 20), .070, leather(C3, C1, lambda c: c.fo), CORD, mat='bone', double=True)
# ---- legs
m.shell(lambda c: lo((c.th - .14) * 40, (.86 - c.th) * 40, c.leg + 3), .034, leather(C2, C0, lambda c: c.th), CORD, mat='bone', double=True, trim_r=.012)
m.shoes(C1, '#1c0f08', shaft=.10, trim=CORD)
m.shell(lambda c: lo((c.sh - .05) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.80 - c.sh) * 37, c.leg), .056, leather(C2, C0, lambda c: c.sh * 1.1), CORD, mat='bone', double=True, trim_r=.012)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.09]), np.array([0.]), np.array([.080 * U]))[0]
    m.add(ball((.150 * U, .080 * U, .185 * U), 22, 14).move(*o).grad(B1, B3, 'z').use('bone'), 'shin' + n_)
    for k in range(2):                                                  # straps round the shin
        t0 = .42 + .24 * k
        a = np.linspace(0, 2 * pi, 30, endpoint=False)
        P = m.limb('shin' + n_, np.full(30, t0), a, np.full(30, .078 * U))
        m.add(cord(P, P - P.mean(0), .034 * U, .55, True, None, C0, 6, 'skin'), 'shin' + n_)
an, to = m.P['ankle'], m.P['toe']
fd = unit((to - an) * [1, 1, 0]); fs = np.cross(UP, fd); FL = np.linalg.norm((to - an)[:2])
for k in (-1, 0, 1):                                                   # the claws of the beast on his boots
    b_ = an * [1, 1, 0] + fd * FL * (1.18 - .10 * abs(k)) + fs * k * .095 * U
    m.add(tone_rod(np.array([b_ + UP * .10 * U, b_ + fd * .10 * U + UP * .115 * U, b_ + fd * .20 * U + UP * .07 * U, b_ + fd * .25 * U + UP * .025 * U]), [.040 * U, .042 * U, .028 * U, .009 * U], B1, B3, 12, 4), 'foot.L', mirror=True)
# ---- below the belt: a split coat of striped hide, a front panel, the tail


def coat_paint(p, q):
    """Stripes of the beast that lean down from the spine and end in points at the flanks. q = (angle from the back, 0..1 down, outer side)"""
    x, t = np.abs(q[:, 0]), q[:, 1]
    c = ramp([(0, C2), (.45, C2), (1, C1)], t)
    f = (t * 4.0 - .45 * x) % 1
    w = .21 * np.sqrt(np.clip(1 - ((x - .95) / .95) ** 2, 0, 1)) * smoothstep(t, .04, .16) * smoothstep(t, .97, .86)
    c = lay(c, '#2c130a', edge((w - np.abs(f - .5)) * .3, .004))
    c = lay(c, VER, edge((.045 - np.abs(np.abs(f - .5) - w - .085)) * .3, .004) * (w > .10))
    return lay(c, '#6b3f1e', edge(-q[:, 2], .3))


n0 = len(m.parts)
m.skirt(100.0, 2.10, .30, gap=1.75, pleats=5, col=(C1, C2), trim=CORD, inside='#6b3f1e', off=.07, deep=.060, nb=12, seg=96, thick=.03, mat='skin', line=False,
        hem=lambda a: .66 + .34 * float(smoothstep(abs(a), .8, 2.5)) - .10 * abs(sin(a * 3.0)))
hide_ = max(m.parts[n0:], key=lambda g: len(g.v))                        # the stripes are dark, not the colour of the trim
own = np.array([[x - pi, k, o] for k, o in [(k, 1) for k in np.linspace(0, 1, 13)] + [(1, 0)] + [(k, -1) for k in np.linspace(1, 0, 13)] for x in np.linspace(1.75 / 2, 2 * pi - 1.75 / 2, 96)])
assert len(own) == len(hide_.v)
hide_.p0 = own
painted(hide_, coat_paint)
m.panel(0, 99.5, 1.75, .56, (C2, C1), trim=CORD, inside=C3, off=.14, tip=.9, mat='skin', thick=.035, prefix='tab',
        emblem=lambda u, q: sum(smoothstep(np.abs(np.abs(u) * .55 + (q - .34 - .13 * k) * 2.2), .085, .055) * (np.abs(u) < .62) for k in range(3)))
m.belt(101.2, .13, .075, '#2e160b', trim=CORD, thick=.045)
f_ = m.torso(np.zeros(1), 101.2, np.array([.135 * U]))[0]
m.add(lathe([(0, -.04 * U), (.165 * U, -.04 * U), (.185 * U, 0), (.160 * U, .045 * U), (.10 * U, .075 * U), (0, .085 * U)], 28, 2, 180).aim(f_, FRONT, UP).grad(B1, B3, 'z').use('bone'), 'hips')
m.add(ball((.075 * U, .075 * U, .045 * U), 16, 9).aim(f_ + FRONT * .075 * U, FRONT, UP).paint(EM).use('glow:' + EM), 'hips')

tb = m.torso(np.array([pi]), 99.0, np.array([.06 * U]))[0]
TP = np.array([tb + A(0, *q) * U for q in ((-.02, .02), (.34, -.26), (.60, -.86), (.80, -1.52), (1.12, -2.10), (1.62, -2.42), (2.20, -2.36))])
tail = m.chain('tail', TP[[0, 1, 2, 3, 4, 5, 6]], 'hips')
m.soft.append(dict(bones=tail, w=.42, gain=.75, amp=2.4, phase=.2, lag=.8, most=34, axis=(0, 0, 1)))
_BONES.update(m.bones)
T_ = Limb(TP, [(.200 * U, .165 * U), (.235 * U, .190 * U), (.205 * U, .165 * U), (.160 * U, .135 * U), (.115 * U, .100 * U), (.075 * U, .070 * U), (.040 * U, .040 * U)], k=.05 * U, bones=tail)
g = Sculpt(T_).mesh(.0200, relax=16)


def tail_paint(p, q):
    t, a, _ = T_.coords(p)
    aa = np.abs(a) / 180                                               # 0 = upper side
    c = ramp([(0, C2), (.5, C2), (1, C1)], t)
    c = lay(c, C3, smoothstep(aa, .50, .75))
    f = (t * 8.5 + .55 * aa) % 1
    w = .24 * np.sqrt(np.clip(1 - aa / .62, 0, 1))
    c = lay(c, '#2c130a', edge((w - np.abs(f - .5)) * .1, .003) * (t > .05))
    return lay(c, VER, edge((.050 - np.abs(np.abs(f - .5) - w - .095)) * .1, .003) * (w > .08) * (t > .05))


m.add(painted(g, tail_paint).use('skin'))
E_ = unit(TP[-1] - TP[-2])
for i, x in enumerate((-.62, .62, -.32, .32, 0)):
    d = unit(E_ + A(x, 0, .10 - .1 * abs(x)))
    o = TP[-1] - E_ * .22 * U
    m.add(painted(feather([o, o + d * .42 * U, o + (d + UP * .16) * .88 * U], .27 * U, .026 * U, UP), PL).use('cloth'), tail[-1])
m.add(lathe([(.055 * U, -.05 * U), (.095 * U, -.04 * U), (.10 * U, 0), (.095 * U, .04 * U), (.055 * U, .05 * U)], 18, 1, 180).aim(TP[-1] - E_ * .16 * U, E_).paint(CORD).use('bone'), tail[-1])

# ---- the shell on the left forearm
fw, fe = m.P['wrist'], m.P['elbow']
fdir = unit(fe - fw)
SN = unit(np.cross(fdir, FRONT)); SN = SN if SN @ A(1, 0, .6) > 0 else -SN
SC = fw + (fe - fw) * .52 + SN * .16 * U
m.bone('shell', SC, SC + SN * .25 * U, 'fore.L')
g = lathe([(0, -.075), (.40, -.075), (.475, -.050), (.50, .0), (.475, .045), (.42, .085), (.30, .165), (.15, .215), (0, .230)], 44, 3, 180)
g.scale(.86, 1.42, 1.0)
own = g.v.copy()
g.scale(U)


def shell_paint(p, q):
    x, y = q[:, 0] / .43, q[:, 1] / .71
    r, a = np.hypot(x, y), np.arctan2(y, x)
    c = ramp([(0, C3), (.75, C2), (1, C0)], r)
    c = lay(c, C0, edge(.018 - np.abs(((a / (2 * pi) * 9) % 1) - .5) * r * .7, .006) * (r > .60) * (r < .87))
    c = lay(c, B2, edge(.022 - np.abs(r - .60), .006))
    rr = .50 * (1 - np.clip(((a - 1.0) % (2 * pi)) / (2 * pi), 0, 1) * .5)
    sp = np.min([np.abs(r - .50 + .25 * (((a - 1.0) % (2 * pi)) / (2 * pi) + k)) for k in (0, 1)], 0)
    c = lay(c, B2, edge(.034 - sp, .006) * (r < .53) * (r > .05))
    c = lay(c, CORD, edge(r - .89, .006))
    return lay(c, C0, q[:, 2] < -.03)


g.p0 = own
m.add(painted(g.aim(SC, SN, fdir), shell_paint).use('bone'), 'shell')
for k in (-1, 1):
    o = SC + fdir * k * .30 * U
    a = np.linspace(0, 2 * pi, 26, endpoint=False)
    c_ = fw + (fe - fw) * (.52 + .24 * k)
    P = c_ + (np.outer(cos(a), SN) + np.outer(sin(a), np.cross(SN, fdir))) * .185 * U
    m.add(cord(P, P - c_, .040 * U, .5, True, None, '#2e160b', 6, 'skin'), 'fore.L')

# ================================================================ the spear, built along the grip; the claw looks forward
g_, ax, pn = m.grip[-1]
sd = -np.cross(ax, pn)
B = lambda x, y, z: g_ + pn * x * U + sd * y * U + ax * z * U
F_ = lambda *q: np.array([B(*x) for x in q])
m.bone('spear', B(0, 0, 0), B(0, 0, 1.0), 'hand.R')
q = np.linspace(0, 1, 34)
Z0, Z1 = -2.75, 3.25
bow_ = lambda z: .030 * sin((z - Z0) * 1.3)
SH = np.array([B(0, bow_(z), z) for z in Z0 + (Z1 - Z0) * q])
g = tube(SH, U * (.052 + .008 * cos(q * 2 * pi * 4)), 14, 1, sharp=180)
g.col[:, :3] = ramp([(0, C0), (.5, C1), (1, C0)], np.clip((g.v - B(0, 0, Z0)) @ ax / ((Z1 - Z0) * U), 0, 1))
m.add(g.use('skin'), 'spear')
for z0, z1, tn, col in ((-.62, .62, 12, C2), (2.45, 3.15, 7, VER), (-2.45, -2.0, 5, C2)):
    h = np.linspace(0, 1, 14 * tn)
    cn = np.array([B(0, bow_(z0 + (z1 - z0) * k), z0 + (z1 - z0) * k) for k in h])
    d = np.outer(cos(h * tn * 2 * pi), sd) + np.outer(sin(h * tn * 2 * pi), pn)
    m.add(cord(cn + d * .060 * U, d, .040 * U, .55, False, None, col, 6, 'skin'), 'spear')
for z in (-1.92, -.72, .72, 2.36, 3.24):
    m.add(lathe([(.055 * U, -.055 * U), (.088 * U, -.05 * U), (.098 * U, 0), (.088 * U, .05 * U), (.055 * U, .055 * U)], 18, 1, 180).aim(B(0, bow_(z), z), ax).paint(B2).use('bone'), 'spear')
m.add(tone_rod(F_((0, 0, -2.60), (0, 0, -2.95), (0, 0, -3.22)), [.078 * U, .055 * U, .014 * U], B1, B3, 14), 'spear')
CL = spline(np.array([(-.06, 3.02), (-.12, 3.45), (.02, 3.98), (.36, 4.48), (.88, 4.82), (1.48, 4.92), (2.02, 4.74)]), 8)       # (forward, up)
P = np.array([B(0, a, b) for a, b in CL])
t = np.linspace(0, 1, len(P))
w = U * np.interp(t, [0, .10, .24, .42, .60, .78, .92, 1], [.150, .205, .285, .275, .225, .150, .070, .016])
w = np.convolve(np.pad(w, 3, 'edge'), np.ones(7) / 7, 'valid')
w[-1] = .012 * U
th = U * np.interp(t, [0, .2, .7, 1], [.135, .125, .070, .012])
g = sweep(P, pn, w, th, 0, 24, 0, True, 1.0)
T_c, S_c, N_c = frame_along(P, pn)
inner = 1 if S_c[len(P) // 2] @ (-ax + sd * .2) > 0 else -1
e = g.u * inner                                                         # +1 = the cutting side
g.col[:, :3] = ramp([(0, '#231008'), (.35, '#4a2412'), (.62, C3), (.80, B2), (1, '#ffffff')], np.clip(.42 + .45 * e + .30 * (g.t - .45), 0, 1))
g.tint('#231008', smoothstep(g.t, .16, .02) * .9)
g.keep = True
m.add(g.use('bone'), 'spear')
for s_ in (1, -1):                                                       # an ember line in the groove on both sides
    k = slice(9, len(P) - 9)
    off = -.22 * inner
    m.add(cord(P[k] + S_c[k] * (w[k] * off)[:, None] + N_c[k] * (s_ * th[k] * .965)[:, None], N_c[k] * s_, U * .026 * np.sin(np.linspace(.12, .96, len(P[k])) * pi) ** .7, .6, False, None, EM, 6, 'glow:' + EM), 'spear')
o = B(0, -.08, 3.30)
m.add(lathe([(.10 * U, -.16 * U), (.165 * U, -.14 * U), (.190 * U, 0), (.180 * U, .13 * U), (.12 * U, .16 * U)], 22, 2, 180).scale(.88, 1.15, 1).aim(o, unit(P[8] - P[3]), sd).paint(C2).use('skin'), 'spear')
for s_ in (1, -1):
    m.add(ring(.165 * U, .020 * U, 24, 8).scale(.9, 1.15, 1).aim(o + unit(P[8] - P[3]) * s_ * .13 * U, unit(P[8] - P[3]), sd).paint(CORD).use('bone'), 'spear')
    m.add(ball((.070 * U, .070 * U, .04 * U), 14, 8).aim(o + pn * s_ * .165 * U, pn * s_, ax).paint(EM).use('glow:' + EM), 'spear')
sf = m.chain('plume', [B(0, -.10, 2.42), B(0, -.32, 2.05), B(0, -.40, 1.45)], 'spear')
m.soft.append(dict(bones=sf, w=.5, gain=.8, amp=3, phase=1.0, most=45))
for x, L in ((-.12, .95), (.12, .82), (0, 1.12)):
    m.add(painted(feather(F_((x * .4, -.08, 2.42), (x, -.26, 2.42 - L * .5), (x * 1.3, -.30, 2.42 - L)), .24 * U, .024 * U, -sd + pn * x * 3), PL).use('cloth'), bones=sf)
TIPS = [P[-1], B(0, 0, 2.5)]


# ================================================================ posture
def ready(p, at, along, palm=(1, 0, 0), left=None, lp=(.9, .45, -.6), pole=(-.9, .7, -.5), W=None):
    m.hold(p, -1, A(*at), along, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lp, W)
    return p


def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


READY = ready(m.fight(1, 1.06, 1.22, 36, 31), (-.43, -.24, .80), (.0, -.64, .72), (1, -.1, 0), (.25, -.68, 1.03))
m.stance(READY)
BREATH = ready(m.fight(1, .98, 1.22, 36, 28), (-.43, -.245, .825), (.0, -.60, .75), (1, -.1, 0), (.26, -.69, 1.065))
BREATH['head'] = (BREATH['head'][0] - 2, 2, BREATH['head'][2] + 5)

# ================================================================ attack: he runs low, leaps, and the claw comes down
HIT, L = 32, 76


def air(up, y, tuck, turn=20, lean=10):
    """In the leap: the body off the ground, one knee drawn up, the other leg trailing."""
    p = m.fight(1, .30, 1.0, turn, lean, (0, y))
    p['hips']['loc'] = (0, (.05 + y) * U, up * U)
    z = m.P['hips'][2] + up * U
    m.place(p, 'leg.L', (.10, y * U - (.42 - .1 * tuck) , z - .50 + .10 * tuck), (.3, -1, .4), quat((-10, 0, 6)))
    m.place(p, 'leg.R', (-.14, y * U + .46, z - .46), (-.3, -1, -.3), quat((62, 0, -8)))
    return p


COIL = ready(m.fight(1, 1.05, 1.15, 52, 30, (0, .35)), (-.50, .10, .78), (-.25, -.55, .55), (1, -.2, .2), (.20, -.52, .98))
RUN1 = ready(m.fight(-1, .95, 1.55, 24, 44, (0, -1.0)), (-.44, -.05, .74), (-.30, -.86, .12), (1, -.2, .1), (.34, -.30, .84))
RUN2 = ready(m.fight(1, 1.0, 1.55, 30, 42, (0, -2.6)), (-.46, -.42, .80), (-.30, -.70, .40), (1, -.2, .2), (.30, -.98, .95))
LEAP = ready(air(1.35, -3.7, 1, 34, -16), (-.26, -.72, 2.02), (-.05, .62, .78), (1, .1, 0), (.34, -1.52, 1.75), (.8, .5, -.4), (-1, .2, .3))
FALL = ready(air(1.00, -4.6, .3, 4, 10), (-.14, -1.42, 1.98), (.02, -.35, .95), (1, 0, 0), (.36, -1.35, 1.40), (.8, .6, -.4), (-1, .2, .1))
STRIKE = ready(m.fight(1, 1.05, 1.45, -10, 40, (0, -5.4)), (-.06, -1.98, .98), (.06, -.90, -.30), (1, 0, 0), (.44, -1.22, .82), (.7, .8, .2), (-1, .3, .2))
HOLD = ready(m.fight(1, 1.10, 1.45, -14, 43, (0, -5.45)), (-.05, -2.00, .93), (.08, -.88, -.35), (1, 0, 0), (.46, -1.18, .80), (.7, .8, .2), (-1, .3, .2))
LIFT = ready(m.fight(1, .85, 1.25, 24, 22, (0, -4.6)), (-.38, -1.34, .98), (-.10, -.66, .62), (1, -.1, 0), (.28, -1.72, 1.10))
HOP = ready(air(.10, -2.3, .4, 30, 14), (-.40, -.74, 1.18), (-.05, -.55, .80), (1, -.1, 0), (.30, -1.16, 1.36))
LAND = ready(m.fight(1, 1.0, 1.2, 36, 28, (0, -.1)), (-.43, -.16, .80), (0, -.66, .68), (1, -.1, 0), (.25, -.62, 1.02))
MOVE = {8: COIL, 11: COIL, 17: RUN1, 22: RUN2, 27: LEAP, 30: FALL, HIT: STRIKE, HIT + 9: HOLD, 50: LIFT, 57: HOP, 64: LAND}
REC = {}


def rec(a, f):
    REC[f] = np.array([a.at('spear', x) for x in TIPS])


m.play('attack', L, MOVE, {}, rec, hit=HIT)
print('  the claw lands at', REC[HIT][0].round(2), 'lowest', min(v[0][2] for v in REC.values()).round(2))


def trail(name, R, f0, f1, parts=3, cols=('#ff4a08', '#ff7a1c', '#ffc460'), al=1.0):
    """A band of fire along the true path of the claw, in pieces that light up one after the other."""
    fr = np.linspace(f0, f1, 16 * parts + 1)
    T_ = np.array([[pchip(sorted(R), [R[f][j][i] for f in sorted(R)], fr) for i in range(3)] for j in (0, 1)])      # tip, heel: 3 x n
    a, b = T_[0].T, T_[1].T
    k = np.linspace(0, 1, len(fr))
    b = a + (b - a) * (.10 + .75 * k)[:, None]
    out = []
    for i in range(parts):
        s_ = slice(16 * i, 16 * i + 17)
        rows = [a[s_] * (1 - x) + b[s_] * x for x in (-.04, .10, .45, 1)]
        n = 17
        c = np.vstack([np.tile(np.append(rgb(cc), 1), (n, 1)) for cc in (cols[0], cols[2], cols[1], cols[0])])
        c[:, 3] = np.concatenate([k[s_] ** .5 * q for q in (.6, 1, .85, 0)]) * al
        f = [(j * n + i_, j * n + i_ + 1, (j + 1) * n + i_ + 1, (j + 1) * n + i_) for j in range(3) for i_ in range(n - 1)]
        nm = fxb(f'{name}{i}', a[s_].mean(0))
        m.add(Geo(np.vstack(rows), f, c, mat='fx', sharp=180), nm)
        out.append(nm)
    return out


ARC = trail('fx_arc', REC, 26, HIT + .6)
HP = REC[HIT][0] * [1, 1, 0] + UP * .04
fxb('fx_star', HP + UP * .25)
m.add(star(.95, 5, .13, '#ffffff', EM2).aim(HP + UP * .25, (0, .45, .9), (0, 1, 0)), 'fx_star')
for i, (R, w_, c0, c1) in enumerate(((.85, .20, EM2, EM), (1.15, .09, '#fff2d6', EM))):
    n = fxb(f'fx_ring{i}', HP)
    m.add(disc_ring(R, w_, 64, c0, c1, 1, 0).move(*HP), n)
for k in (-1, 0, 1):                                                     # three burning claw marks in the ground
    n = fxb(f'fx_slash{k + 1}', HP + A(k * .26, .45, 0), FRONT)
    y = np.linspace(0, 1, 20)
    c_ = HP + np.stack([k * .26 + .05 * k * sin(pi * y), .55 - (1.35 - .25 * abs(k)) * y, 0 * y + .012], 1)
    w_ = .070 * sin(pi * y ** .8) ** .8 + .002
    for j, (kw, cc) in enumerate(((1, EM), (.5, '#fff0c8'))):
        v = np.vstack([c_ - A(1, 0, 0) * (w_ * kw)[:, None], c_ + A(1, 0, 0) * (w_ * kw)[:, None]]) + UP * .012 * j
        m.add(Geo(v, [(i, i + 1, 21 + i, 20 + i) for i in range(19)], mat='fx', sharp=180).paint(cc, 1.0), n)


def flame(o, h, w, lean, seed):
    """One tongue of fire: a smooth drop with a bright heart."""
    o, lean = np.asarray(o, float), np.asarray(lean, float)
    s_ = 1 if seed % 2 else -1
    path = [o, o + UP * h * .30 + lean * .25 + A(s_ * .05 * h, 0, 0), o + UP * h * .65 + lean * .6 - A(s_ * .07 * h, 0, 0), o + UP * h + lean + A(s_ * .05 * h, 0, 0)]
    out = []
    for kw, cols, al in ((1, (EM2, EM, '#c22a08'), .80), (.52, ('#fff6dc', '#ffd98a', EM2), .95)):
        p_ = np.array(path) * [1, 1, 1]
        p_[1:] = o + (p_[1:] - o) * (1 if kw == 1 else .68)
        g = rod(p_, np.array([.10, .20, .12, .004]) * w * kw * 2.2, 12, 5)
        t = np.clip((g.v[:, 2] - o[2]) / (h * (1 if kw == 1 else .68)), 0, 1)
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], t)
        g.col[:, 3] = al * (1 - .75 * t ** 1.5) * smoothstep(t, -.05, .10)
        out.append(g.use('fx'))
    return out


FL = []
for i in range(7):
    a = 2 * pi * i / 7 + .3
    d = A(cos(a), sin(a) * .8, 0)
    n = fxb(f'fx_flame{i}', HP + d * .34)
    for g in flame(HP + d * .34, .62 + .20 * (i % 3), .50, d * .30, i):
        m.add(g, n)
    FL.append((n, d))
DUST = []
for i, (x, y) in enumerate(((-.12, -.10), (.12, -.52), (.10, -1.40))):    # sand thrown up by the running feet
    n = fxb(f'fx_dust{i}', (x, y, .05))
    m.add(disc_ring(.34, .20, 40, '#f0d2a4', '#d9a06a', .75, 0).move(x, y, .035), n)
    for k in range(4):                                                   # and a few low wisps that stream back
        a = -.75 + .5 * k
        o = A(x + .16 * sin(a), y + .06, .05)
        g = rod(np.array([o, o + A(.16 * sin(a), .22, .10), o + A(.26 * sin(a), .46, .10 + .05 * (k % 2))]), [.012, .050, .004], 10, 5)
        t = np.clip((g.v[:, 1] - o[1]) / .46, 0, 1)
        g.col[:, :3] = ramp([(0, '#d9a06a'), (1, '#f6dfba')], t); g.col[:, 3] = .75 * (1 - t) ** .7
        m.add(g.use('fx'), n)
    DUST.append(n)
SPK = []
for i in range(9):
    a = 2 * pi * i / 9
    d = unit(A(cos(a), sin(a) * .8, .9 + .3 * (i % 3)))
    n = fxb(f'fx_spark{i}', HP)
    m.add(rod(np.array([HP - d * .07, HP, HP + d * .09]), [.006, .022, .004], 8, 3).paint(EM2).use('glow:' + EM2), n)
    SPK.append((n, d))


def burst(K, f, at=None, k=1.0):
    o = np.zeros(3) if at is None else np.asarray(at, float) - HP
    for i, (n, d) in enumerate(SPK):
        u_ = (.8 + .22 * (i % 3)) * k
        show(K, n, (f, .3, tuple(o), (0, 0, 0)), (f + 5, 1.3, tuple(o + d * .75 * u_)), (f + 11, 1.0, tuple(o + d * 1.10 * u_ - UP * .08)), (f + 17, 0, tuple(o + d * 1.30 * u_ - UP * .42)))


K = {}
for i, n in enumerate(ARC):
    f = 27.4 + 1.9 * i
    show(K, n, (int(f), 0), (int(f) + 1, 1), (HIT + 4, 1), (HIT + 7, (0, 1, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 1, 1.1), (HIT + 4, .9), (HIT + 7, 0))
show(K, 'fx_ring0', (HIT - 1, .15), (HIT + 5, 1.15), (HIT + 9, 1.3), (HIT + 12, 0)); show(K, 'fx_ring1', (HIT, .15), (HIT + 7, 1.15), (HIT + 11, 1.3), (HIT + 14, 0))
for k in range(3):
    show(K, f'fx_slash{k}', (HIT - 1, (1, .1, 1)), (HIT + 2, 1), (HIT + 17, 1), (HIT + 23, (.05, 1, .05)))
for i, (n, d) in enumerate(FL):
    s0 = HIT + (i % 3)
    show(K, n, (s0, (.4, .1, .4), (0, 0, 0)), (s0 + 4, (1.1, 1.25, 1.1), tuple(d * .10)), (s0 + 9, (.95, .95, .95), tuple(d * .16)), (s0 + 13, (.9, 1.12, .9), tuple(d * .20)), (s0 + 20, (.05, .5, .05), tuple(d * .24 + UP * .3)))
burst(K, HIT)
for n, f in zip(DUST, (12, 17, 23)):
    show(K, n, (f, .3, (0, 0, 0)), (f + 4, 1.1, (0, .10, .04)), (f + 9, 1.35, (0, .22, .10)), (f + 13, 0, (0, .30, .16)))
for f_, v in ((0, 1), (9, .55), (24, .8), (HIT - 1, 1.5), (HIT + 10, 1.3), (52, 1)):     # the embers narrow, then flare
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
m.play('attack', L, MOVE, K, None, hit=HIT)
m.play('idle', 84, {0: READY, 42: BREATH}, m.blink({}, 30, 68, shut=.25), loop=True, step=3)

# ================================================================ defend: spear and shell crossed before him, the painted coil lights up
DL, GA, GB = 66, 13, 45
CC = A(.02, -.86, 1.12)
CROSS = ready(m.fight(1, .92, 1.15, 14, 12, (0, .10)), (-.20, -.50, .92), (.62, -.16, .76), (.5, -.8, .1), (.06, -.62, 1.20), (.9, .3, -.7), (-.9, .5, -.4), quat((0, 0, 0)))
BRACE = ready(m.fight(1, 1.05, 1.20, 12, 15, (0, .32)), (-.20, -.42, .88), (.62, -.12, .78), (.5, -.8, .1), (.06, -.53, 1.14), (.9, .3, -.7), (-.9, .5, -.4), quat((0, 0, 0)))
GUARD_N = unit(A(.12, -1, .12))


def shield(a, f):
    """The shell turns on its strap until it looks at the rival."""
    w = float(pchip([0, 5, 12, GB, GB + 12, DL], [0, 0, 1, 1, 0, 0], np.array([float(f)]))[0])
    if w > 1e-3:
        F0 = Matrix([list(SN), list(fdir), list(np.cross(SN, fdir))]).transposed()
        up_ = unit(A(-.62, 0, .78) - GUARD_N * (A(-.62, 0, .78) @ GUARD_N))
        W1 = (Matrix([list(GUARD_N), list(up_), list(np.cross(GUARD_N, up_))]).transposed() @ F0.transposed()).to_quaternion()
        q0 = a.d('shell').to_quaternion()
        p_ = a.at('shell', SC)
        a.put('shell', p_ + Vector(GUARD_N * .10 * w), q0.slerp(W1 if q0.dot(W1) > 0 else -W1, w), 1 + .30 * w)


fxb('fx_coil', CC, FRONT)
t = np.linspace(0, 1, 90)                                                 # the coil of the shell, drawn in light
an_, rr = 2 * pi * 2.0 * t + 1.0, .72 * (1 - .86 * t)
SP = CC + np.outer(rr * cos(an_), A(1, 0, 0)) + np.outer(rr * sin(an_) * 1.12, UP) - FRONT * .10 * (rr / .72)[:, None] ** 2
for w_, cc, al, dy in ((.060, EM, .75, 0), (.024, '#fff2d6', 1, .008)):
    d_ = np.stack([cos(an_), 0 * an_, sin(an_)], 1) * (w_ * (1 - .5 * t) * np.minimum(1, 8 * np.minimum(t, 1 - t) + .1))[:, None]
    v = np.vstack([SP - d_, SP + d_]) + FRONT * dy
    m.add(Geo(v, [(i, i + 1, 91 + i, 90 + i) for i in range(89)], mat='fx', sharp=180).paint(cc, al), 'fx_coil')
for i, (R, w_, al) in enumerate(((.94, .10, .95), (1.04, .035, .9))):
    n = fxb(f'fx_rim{i}', CC, FRONT)
    m.add(disc_ring(R, w_, 72, EM2, EM, al, .1).scale(1, 1.12, 1).aim(CC, FRONT, UP), n)
fxb('fx_dome', CC, FRONT)
g = lathe([(.92, 0), (.84, .10), (.62, .20), (.34, .26), (0, .28)], 48, 2, 180).scale(1, 1.12, 1)
r_ = np.hypot(g.v[:, 0], g.v[:, 1] / 1.12) / .92
g.f = [q for q in g.f if min(np.hypot(g.v[i, 0], g.v[i, 1] / 1.12) for i in q) > .02 or len(q) == 3]
g.paint(EM); g.col[:, 3] = .05 + .30 * np.clip(r_, 0, 1) ** 3
m.add(g.aim(CC - FRONT * .22, FRONT, UP).use('fx'), 'fx_dome')
fxb('fx_floor', (0, .05, .03)); m.add(disc_ring(.98, .12, 64, EM2, EM, .95, 0).move(0, .05, .03), 'fx_floor')
fxb('fx_clash', CC + FRONT * .12)
m.add(star(.70, 5, .13, '#ffffff', EM2).aim(CC + FRONT * .12, FRONT, UP), 'fx_clash')
K = m.blink({}, 58, shut=.3)
show(K, 'fx_coil', (GA - 4, .1, (0, 0, 0), (0, -150, 0)), (GA + 3, 1.05, (0, 0, 0), (0, -10, 0)), (GA + 6, 1, (0, 0, 0), (0, 0, 0)), (26, 1, (0, 0, 0), (0, 20, 0)), (29, 1.14, (0, .06, 0), (0, 24, 0)), (35, 1, (0, 0, 0), (0, 32, 0)), (GB, 1, (0, 0, 0), (0, 50, 0)), (GB + 7, 0, (0, 0, 0), (0, 110, 0)))
for i in range(2):
    show(K, f'fx_rim{i}', (GA - 2 + i, .2), (GA + 4 + i, 1.05), (GA + 7 + i, 1), (26, 1), (29 + i, 1.16 + .1 * i), (36, 1), (GB, 1), (GB + 6 + i, 0))
show(K, 'fx_dome', (GA - 2, .2), (GA + 4, 1.04), (26, 1), (29, 1.12), (36, 1), (GB, 1), (GB + 6, 0))
show(K, 'fx_floor', (GA - 5, .2), (GA + 3, 1.05), (27, 1), (31, 1.25), (36, 1.1), (GB, 1.05), (GB + 7, 0))
show(K, 'fx_clash', (26, .2), (29, 1.15), (32, .9), (35, 0))
burst(K, 27, CC + FRONT * .1, .7)
m.play('defend', DL, {6: ready(m.fight(1, .60, 1.12, 24, 12), (-.32, -.34, 1.02), (.30, -.42, .84), (.8, -.5, 0), (.20, -.62, 1.20)), 12: CROSS, 25: CROSS, 29: BRACE, 36: CROSS, GB: CROSS}, K, shield, guard=(GA, GB))

# ================================================================ summon: a heap of feathers and bone; the embers wake, he rises and cuts the air
SL_, WAKE, CUT = 62, 14, 34


def crouched(k=1.0):
    p = m.fight(1, 1.0 + .22 * k, .95, 30, 34, (0, .1))
    p['spine'] = (18 * k + 8, 0, 4); p['chest'] = (20 * k + 6, 0, 6); p['neck'] = (16 * k - 6, 0, 0); p['head'] = (12 * k - 10, 0, 8)
    return ready(p, (-.40, -.34, .60), (.55, -.80, .10), (.6, .4, -.6), (.10, -.50, .52), (1, .2, .2), (-1, .4, .2))


HIGH = ready(m.fight(1, .25, 1.0, 46, -12, (0, .1)), (-.52, .02, 1.72), (-.60, .50, .62), (.8, .6, 0), (.36, -.58, 1.38), (.9, .3, -.6), (-.9, .5, .2))
SWEPT = ready(m.fight(1, .95, 1.25, -6, 24, (0, -.1)), (-.12, -.74, 1.00), (.52, -.84, .05), (.5, .3, -.8), (.44, -.10, 1.05), (.8, .7, -.2), (-.9, .4, .3))
SMOVE = {0: crouched(), WAKE: crouched(), 21: crouched(.35), 28: HIGH, 31: HIGH, CUT + 1: SWEPT, 43: SWEPT, SL_: READY}
REC2 = {}
m.play('summon', SL_, SMOVE, {}, lambda a, f: REC2.__setitem__(f, np.array([a.at('spear', x) for x in TIPS])))
ARC2 = trail('fx_cut', REC2, 31.8, CUT + 1.4)
MOTE = []
for i in range(8):
    a = 2 * pi * i / 8
    n = fxb(f'fx_mote{i}', (.72 * cos(a), .72 * sin(a), .10))
    m.add(rod(np.array([(.72 * cos(a), .72 * sin(a), z) for z in (.04, .10, .20)]), [.006, .026, .004], 8, 3).paint(EM2).use('glow:' + EM2), n)
    MOTE.append((n, a))
K = {}
for f_, v in ((0, .02), (WAKE - 4, .02), (WAKE + 3, 1.6), (26, 1.2), (CUT, 1.5), (SL_, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_floor', (WAKE - 6, .1), (WAKE + 4, 1.0), (26, 1.0), (CUT, 1.35), (CUT + 6, 0))
for i, (n, a) in enumerate(MOTE):
    f = WAKE - 2 + (i * 3) % 8
    at_ = lambda t, z: (.72 * (cos(a + t) - cos(a)) * (1 - .25 * t), .72 * (sin(a + t) - sin(a)) * (1 - .25 * t), z)
    show(K, n, (f, .2, at_(0, 0)), (f + 6, 1.2, at_(.6, .45)), (f + 13, 1.0, at_(1.3, 1.05)), (f + 19, 0, at_(1.8, 1.6)))
for i, n in enumerate(ARC2):
    f = 32 + i
    show(K, n, (f, 0), (f + 1, 1), (CUT + 3, 1), (CUT + 6, (0, 1, 0)))
burst(K, CUT, REC2[CUT][0], .6)
m.play('summon', SL_, SMOVE, K)
to_, by_ = (m.clips[n]['keys'] for n in ('idle', 'summon'))                # feathers and tail hang at the end exactly as idle begins
for f, p in by_.items():
    t = float(smoothstep(f, SL_ - 14, SL_))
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
        m.finish(soft=1, card=dict(clip='idle', frame=0, yaw=30, pitch=0, zoom=1.30, shift=(-.035, 0)), ao_tint='#5a3a2a', ao=0 if '--draft' in sys.argv else .5)
