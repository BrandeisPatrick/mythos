"""Domelet, Gate Breaker: a stocky dome-headed dinosaur whose skull is a polished marble boulder with a painted star.

Order: tools, skeleton, the body as one distance field, paint, dome and horn beads, eyes, gear, motion, attack, defend.
The skin is one smooth net of quads; its pattern is painted straight into the texture (`painted`), so borders are crisp.
"""
import hashlib
import os
import sys
import tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

V = lambda *a: np.array(a, float)
DRAFT = '--draft' in sys.argv


# ================================================================ tools: small maths

def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def frame3(a, b):
    """Matrix whose first column is a and whose second is b made square to a."""
    a = unit(a)
    b = np.asarray(b, float)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


def ramp(t, *stops):
    """Colours along t: (place, colour) pairs."""
    x, c = [q[0] for q in stops], np.array([rgb(q[1]) for q in stops])
    return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)


def over(col, c, mask):
    """Paint colour c (or a row of colours) over col where mask is 1."""
    c = rgb(c) if isinstance(c, str) else np.asarray(c, float)
    m_ = np.clip(np.asarray(mask, float), 0, 1)[:, None]
    return col * (1 - m_) + c * m_


edge = lambda d, w=.004: smoothstep(d, -w, w)                 # crisp border at d = 0, 1 where d > 0


# ================================================================ tools: paint that is as sharp as the texture

PAINT = [None]


def painted(g, fn, zone=None):
    """Colour the part with fn(points, normals) -> linear rgb, worked out for every pixel of the texture, so that a
    painted border is crisp however large the faces are. zone: a number for each vertex; every zone is unwrapped on its
    own (by default the bone that pulls hardest), else an arm and the belly behind it share a place on the texture."""
    if fn not in PAINT:
        PAINT.append(fn)
    if zone is None:
        zone = np.argmax(g.w[2], axis=1) if g.w and g.w[0] == 'custom' else np.zeros(len(g.v))
    g.p0 = np.column_stack([np.full(len(g.v), PAINT.index(fn)), np.zeros(len(g.v)), zone])
    g.col[:, :3] = fn(g.v, g.normals()) if DRAFT else 1.0
    return g.surface('smooth')


def unwrap(**kw):
    """Smart projection zone by zone, then everything packed together."""
    me = bpy.context.object.data
    bpy.ops.object.mode_set(mode='OBJECT')
    n = len(me.vertices)
    a = np.empty(n * 3, np.float32)
    me.attributes['P0'].data.foreach_get('vector', a)
    a = a.reshape(-1, 3)
    z = np.where(a[:, 0] > .5, np.round(a[:, 2]) + 1, 0).astype(int)
    first = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('loop_start', first)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', vi)
    z = z[vi[first]]
    for q in np.unique(z):
        bpy.ops.object.mode_set(mode='OBJECT')
        me.vertices.foreach_set('select', np.zeros(n, bool))
        me.edges.foreach_set('select', np.zeros(len(me.edges), bool))
        me.polygons.foreach_set('select', z == q)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_mode(type='FACE')
        REAL.ops.uv.smart_project(**kw)
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin=kw['island_margin'], margin_method='ADD', shape_method='AABB')


class Through:
    """The Blender module with one operator exchanged."""

    def __init__(s, real, **swap):
        s.real, s.swap = real, swap

    def __getattr__(s, k):
        return s.swap[k] if k in s.swap else getattr(s.real, k)


REAL = bpy
forge.bpy = Through(bpy, ops=Through(bpy.ops, uv=Through(bpy.ops.uv, smart_project=unwrap)))


class Painted(Monster):
    """Custom weights ('custom', names, rows) and texture paint."""

    def _weights(s, g):
        if g.w[0] != 'custom':
            return super()._weights(g)
        out = {}
        for i, n in enumerate(g.w[1]):
            out[n] = out.get(n, 0) + g.w[2][:, i]
        return out

    def _textures(s, body, size, tint, relief):
        super()._textures(body, size, tint, relief)
        sc, me = bpy.context.scene, body.data
        body.modifiers['rig'].show_render = body.modifiers['rig'].show_viewport = False
        keep = list(me.materials)
        tex = keep[0].node_tree.nodes['color'].image
        t = bpy.data.materials.new('where')
        t.use_nodes = True
        nt = t.node_tree
        nt.nodes.clear()
        N, L = nt.nodes.new, nt.links.new
        out, em, geo, at, im = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeNewGeometry'), N('ShaderNodeAttribute'), N('ShaderNodeTexImage')
        add = N('ShaderNodeVectorMath')
        add.inputs[1].default_value = (20, 20, 20)
        at.attribute_name = 'P0'
        L(add.outputs[0], em.inputs['Color'])
        L(em.outputs[0], out.inputs['Surface'])
        nt.nodes.active = im
        for i in range(len(keep)):
            me.materials[i] = t
        sc.cycles.samples = 1
        got = []
        for k, src in enumerate((geo.outputs['Position'], geo.outputs['Normal'], at.outputs['Vector'])):
            L(src, add.inputs[0])
            q = bpy.data.images.new(f'where{k}', size, size, float_buffer=True)
            q.colorspace_settings.name = 'Non-Color'
            im.image = q
            bpy.ops.object.bake(type='EMIT')
            a = np.empty(size * size * 4, np.float32)
            q.pixels.foreach_get(a)
            got.append(a.reshape(-1, 4)[:, :3].astype(float) - 20)
            bpy.data.images.remove(q)
        px = np.empty(size * size * 4, np.float32)
        tex.pixels.foreach_get(px)
        px = px.reshape(-1, 4)
        ids = np.round(got[2][:, 0]).astype(int)
        for i in range(1, len(PAINT)):
            w = np.nonzero(ids == i)[0]
            for part in np.array_split(w, len(w) // 300000 + 1):
                if len(part):
                    base = px[part, :3].astype(float)                      # the soft shade that the kit baked on white
                    base = np.where(base <= .04045, base / 12.92, ((base + .055) / 1.055) ** 2.4)
                    c = np.clip(PAINT[i](got[0][part], unit(got[1][part])) * base, 0, 1)
                    px[part, :3] = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
        tex.pixels.foreach_set(px.ravel())
        tex.update()
        tex.pack()
        for i, q in enumerate(keep):
            me.materials[i] = q
        bpy.data.materials.remove(t)
        body.modifiers['rig'].show_render = body.modifiers['rig'].show_viewport = True


# ================================================================ tools: bodies as distance fields

def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


smax = lambda a, b, k: -smin(-a, -b, k)


def pipe(p, pts, r, res=6, squash=None):
    """Distance to a smooth tapering limb. squash: optional (axis, factor) to flatten it."""
    pts = np.asarray(pts, float)
    if squash:
        ax, k = squash
        p, pts = p.copy(), pts.copy()
        p[:, ax] /= k
        pts[:, ax] /= k
    c = spline(np.column_stack([pts, r]), res)
    lo, hi = (c[:, :3] - c[:, 3:]).min(0) - .25, (c[:, :3] + c[:, 3:]).max(0) + .25
    d = np.linalg.norm(np.maximum(np.maximum(lo - p, p - hi), 0), axis=1) + .25     # far away there is no need to be exact
    w = np.nonzero(d <= .25)[0]
    if len(w):
        q, e = p[w], np.full(len(w), 9.0)
        for a, b in zip(c[:-1], c[1:]):
            ab = b[:3] - a[:3]
            t = np.clip((q - a[:3]) @ ab / (ab @ ab), 0, 1)
            e = np.minimum(e, np.linalg.norm(q - a[:3] - t[:, None] * ab, axis=1) - a[3] - (b[3] - a[3]) * t)
        d[w] = e
    return d


def ell(p, c, r):
    q, r = p - np.asarray(c, float), np.asarray(r, float)
    k0, k1 = np.linalg.norm(q / r, axis=1), np.linalg.norm(q / r ** 2, axis=1) + 1e-9
    return np.where(k0 < 1e-3, -r.min(), k0 * (k0 - 1) / k1)


def grad3(fn, p, e=1e-3):
    return np.stack([fn(p + V(*(e * (k == i) for k in range(3)))) - fn(p - V(*(e * (k == i) for k in range(3)))) for i in range(3)], 1) / (2 * e)


def steps(a, b, *marks):
    """Grid lines from a to b whose spacing follows (place, spacing) marks."""
    x, out = a, [a]
    while x < b:
        x += float(np.interp(x, [q[0] for q in marks], [q[1] for q in marks]))
        out.append(x)
    return np.array(out)


def nets(fn, ax):
    """An even net of quads on the surface fn = 0, drawn from the grid lines ax = (x, y, z). Kept in the temp folder until the
    shape changes: a hash of the grid and of the field at 20,000 of its points tells."""
    n = [len(a) for a in ax]
    rs = np.random.RandomState(1)
    probe = np.stack([a[0] + (a[-1] - a[0]) * rs.rand(20000) for a in ax], 1)
    key = hashlib.sha1(b'2' + b''.join(a.tobytes() for a in ax) + np.round(fn(probe), 7).tobytes()).hexdigest()[:16]
    store = os.path.join(tempfile.gettempdir(), f'dinonet_{key}.npz')
    if os.path.exists(store):
        z = np.load(store)
        return Geo(z['v'], z['f'], sharp=180)
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    D = np.concatenate([fn(q) for q in np.array_split(P, max(1, len(P) // 200000))]).reshape(n)
    S = D < 0
    C = sum(S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k].astype(int) for i in (0, 1) for j in (0, 1) for k in (0, 1))
    cell = np.argwhere((C > 0) & (C < 8))
    idx = np.full([q - 1 for q in n], -1)
    idx[tuple(cell.T)] = np.arange(len(cell))
    v = np.stack([(ax[k][cell[:, k]] + ax[k][cell[:, k] + 1]) / 2 for k in range(3)], 1)
    f = []
    for k in range(3):
        a, b = (k + 1) % 3, (k + 2) % 3
        s0, s1 = [slice(None)] * 3, [slice(None)] * 3
        s0[k], s1[k] = slice(0, -1), slice(1, None)
        A_, B_ = S[tuple(s0)], S[tuple(s1)]
        e = np.argwhere(A_ != B_)
        e = e[(e[:, a] > 0) & (e[:, b] > 0) & (e[:, a] < n[a] - 1) & (e[:, b] < n[b] - 1)]
        up = A_[tuple(e.T)]
        q = []
        for da, db in ((1, 1), (0, 1), (0, 0), (1, 0)):
            c = e.copy()
            c[:, a] -= da
            c[:, b] -= db
            q.append(idx[tuple(c.T)])
        q = np.stack(q, 1)
        f.append(np.where(up[:, None], q, q[:, ::-1]))
    f = np.vstack(f)

    def around(w=None):
        s, c = np.zeros_like(v), np.zeros(len(v))
        for i in range(4):
            np.add.at(s, f[:, i], v[f[:, (i + 1) % 4]] + v[f[:, i - 1]])
            np.add.at(c, f[:, i], 2)
        return s / np.maximum(c, 1)[:, None], c > 5
    for it in range(8):
        g = grad3(fn, v)
        st = g * (fn(v) / np.maximum((g * g).sum(1), .2))[:, None]
        v = v - st * np.minimum(1, .05 / (np.linalg.norm(st, axis=1) + 1e-9))[:, None]
        if it < 7:                                                        # relax along the surface, so that the quads are even
            t, inner = around()
            t = t - v
            g = unit(g)
            v = v + (t - g * (t * g).sum(1)[:, None]) * (.55 * inner)[:, None]
    for _ in range(6):                                                    # iron out the few quads that folded over
        a, b, c, d = (v[f[:, i]] for i in range(4))
        g = grad3(fn, (a + b + c + d) / 4)
        bad = np.unique(f[(unit(np.cross(c - a, d - b)) * unit(g)).sum(1) < .5])
        if not len(bad):
            break
        v[bad] = around()[0][bad]
        for _k in range(2):
            g = grad3(fn, v[bad])
            v[bad] -= g * (fn(v[bad]) / np.maximum((g * g).sum(1), .2))[:, None]
    np.savez(store, v=v, f=f)
    return Geo(v, f, sharp=180)


def trim(g, keep):
    """Drop the faces whose corners are not all in keep (a mask)."""
    f = [q for q in g.f if keep[list(q)].all()]
    used = np.zeros(len(g.v), bool)
    used[[i for q in f for i in q]] = True
    ix = np.cumsum(used) - 1
    h = Geo(g.v[used], [tuple(ix[list(q)]) for q in f], g.col[used], g.mat, g.sharp)
    if g.w and g.w[0] == 'custom':
        h.w = (g.w[0], g.w[1], g.w[2][used])
    return h


def cast(fn, o, d, far=1.5):
    """Where a ray from inside the body leaves it -> point, normal."""
    o, d = np.asarray(o, float), unit(d)
    t = np.linspace(0, far, 600)
    q = fn(o + t[:, None] * d)
    hit = np.nonzero(q > 0)[0]
    i = max(hit[0], 1) if len(hit) else 1
    t = np.linspace(t[i - 1], t[i], 30)
    p = o + t[np.argmin(np.abs(fn(o + t[:, None] * d)))] * d
    return p, unit(grad3(fn, p[None])[0])


def merge(gs):
    """Join parts of one material."""
    gs = list(gs)
    vs, fs, n = [], [], 0
    for g in gs:
        vs.append(g.v)
        fs += [tuple(i + n for i in q) for q in g.f]
        n += len(g.v)
    out = Geo(np.vstack(vs), fs, np.vstack([g.col for g in gs]), gs[0].mat, gs[0].sharp)
    out.p0, out.surf = np.vstack([g._p0() for g in gs]), gs[0].surf
    if all(g.w and g.w[0] == 'custom' and g.w[1] == gs[0].w[1] for g in gs):
        out.w = ('custom', gs[0].w[1], np.vstack([g.w[2] for g in gs]))
    return out


def weigh(g, radii, power=5, names=None):
    """Smooth weights: distance to each bone against the thickness of the body there (radii by bone name)."""
    names = names or [b for b in m.bones if b.split('.')[0] in radii]
    d = []
    for n in names:
        a, b, _ = m.bones[n]
        ab = b - a
        t = np.clip((g.v - a) @ ab / (ab @ ab), 0, 1)
        q = np.linalg.norm(g.v - (a + t[:, None] * ab), axis=1) / radii[n.split('.')[0]] + 1e-4
        if n.endswith(('.L', '.R')):       # a limb never pulls on the other side
            q = q + 30 * np.maximum((-1 if n[-1] == 'L' else 1) * g.v[:, 0] - .01, 0)
        d.append(q)
    d = np.array(d)
    w = (d.min(0) / d) ** power
    w = np.where(w >= np.sort(w, axis=0)[-min(4, len(w))], w, 0)
    w = np.where(w < .03, 0, w)
    g.w = ('custom', names, (w / w.sum(0)).T)
    return g


# ================================================================ tools: motion, from where things are to bones

quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
Mq = lambda a: Matrix([list(r) for r in a]).to_quaternion()
turn = lambda axis, deg: Quaternion(Vector(axis), math.radians(deg))
euler = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))


class Body:
    """Forward kinematics on rotations about the monster's axes, as the kit defines them."""

    def __init__(s):
        s.q, s.l, s.R, s.T, s.s, s.short = {}, {}, {}, {}, {}, {}

    def set(s, b, q=None, loc=(0, 0, 0), scale=1):
        q = Quaternion() if q is None else q
        h, p = Vector(m.bones[b][0]), m.bones[b][2]
        R0, T0 = (s.R[p], s.T[p]) if p else (Quaternion(), Vector())
        s.q[b], s.l[b], s.s[b] = q, Vector(loc), scale
        s.R[b] = R0 @ q
        s.T[b] = T0 + R0 @ (h + Vector(loc)) - s.R[b] @ h

    def aim(s, b, R, loc=(0, 0, 0)):
        p = m.bones[b][2]
        s.set(b, (s.R[p].inverted() if p else Quaternion()) @ R, loc)

    def at(s, b, x):
        return np.array(s.R[b] @ Vector(x) + s.T[b])

    def head(s, b):
        return s.at(m.bones[b][2], m.bones[b][0])

    def two(s, up, low, end, target, pole, flex0):
        """Two-bone reach. pole: where the knee points; flex0: which way the lower part folds at rest."""
        P = s.head(up)
        H = lambda b: m.bones[b][0]
        u0, f0 = H(low) - H(up), H(end) - H(low)
        a, b = np.linalg.norm(u0), np.linalg.norm(f0)
        d = np.asarray(target, float) - P
        s.short[up] = np.linalg.norm(d) - (a + b) * .998
        D = np.clip(np.linalg.norm(d), abs(a - b) + .02, (a + b) * .998)
        u = unit(d)
        k = unit(np.asarray(pole, float) - u * np.dot(pole, u))
        x = (a * a + D * D - b * b) / (2 * D)
        K = P + u * x + k * math.sqrt(max(a * a - x * x, 0))
        E = P + u * D
        h, h0 = np.cross(u, -k), np.cross(u0, flex0)
        s.aim(up, Mq(frame3(K - P, h) @ frame3(u0, h0).T))
        s.aim(low, Mq(frame3(E - K, h) @ frame3(f0, h0).T))


def pchip(x, y, q):
    """Monotone cubic through the keys: no overshoot, and a held value stays held."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h, dl = np.diff(x), np.diff(y, axis=0) / np.diff(x)[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = dl[i - 1] * dl[i] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            g[i] = np.where(ok, (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i]), 0)
    i = int(np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2))
    t = (q - x[i]) / h[i]
    return (y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t)
            + g[i + 1] * h[i] * t * t * (t - 1))


def controls(keys, L, extra=None):
    """keys {frame: {control: value}} -> fn(frame) -> controls. Starts and ends in STANCE."""
    tr = {}
    for k, v in STANCE.items():
        t = {0: v, L: v}
        t.update({f: p[k] for f, p in keys.items() if k in p})
        fr = sorted(t)
        tr[k] = (fr, [np.atleast_1d(np.asarray(t[f], float)) for f in fr])
    bad = {k for p in keys.values() for k in p} - set(STANCE)
    if bad:
        raise KeyError(bad)

    def fn(f):
        c = {k: pchip(fr, v, f) for k, (fr, v) in tr.items()}
        return extra(f, c) if extra else c
    return fn


def simulate(bodies, L, loop, turns, swing, floor=.1):
    """Springs for tails, crests and cords. swing: rows of (bone, spring, damping, weight, ripple in degrees, phase, ripple
    axis, lift in degrees, largest bend). They trail behind the body and settle into its pose."""
    st = {}
    phase = [2 * math.pi * turns * (f / L if loop else float(smoothstep(f, 0, L))) for f in range(L + 1)]
    for run in range(3 if loop else 1):
        for f, B in enumerate(bodies):
            for b, k, c, grav, rip, ph, ax, lift, lim in swing:
                p = m.bones[b][2]
                h, d0 = B.head(b), m.bones[b][1] - m.bones[b][0]
                ln = np.linalg.norm(d0)
                d = np.array(B.R[p] @ (quat((lift, 0, 0)) @ Vector(d0))) / ln
                d = unit(d * (1 - grav) + V(0, 0, -1) * grav)
                side = np.array(B.R[p] @ Vector((1, 0, 0) if ax == 'x' else (0, 1, 0) if ax == 'y' else (0, 0, 1)))
                d = unit(d + side * math.radians(rip) * math.sin(phase[f] - ph))
                goal = h + d * ln
                x, v = st.get(b, (goal.copy(), V(0, 0, 0)))
                for _ in range(2):
                    v = (v + (goal - x) * k) * c
                    x = x + v
                x = h + unit(x - h) * ln
                cl = math.cos(math.radians(lim))
                if unit(x - h) @ d < cl:
                    u = unit(x - h)
                    x = h + (d * cl + unit(u - d * (u @ d)) * math.sqrt(1 - cl * cl)) * ln
                x[2] = max(x[2], floor)
                st[b] = (x, v)
                e = 1.0 if loop else float(smoothstep(f, L, L - 12))
                now = unit(unit(x - h) * e + d * (1 - e))
                base = B.R[p]
                a = base @ Vector(unit(d0))
                B.aim(b, a.rotation_difference(Vector(now)) @ base)
    return bodies


def make(name, L, keys, extra=None, loop=False, turns=2, fx=None, **ev):
    """Solve every frame, run the springs, write the clip."""
    global ST
    fn = controls(keys, L, extra)
    bodies = [solve(fn(f)) for f in range(L + 1)]
    bad = [(f, k, round(float(x), 2)) for f, b in enumerate(bodies) for k, x in b.short.items() if x > .01]
    if bad:
        print(f'  {name}: a limb is too short at', bad[::3])
    simulate(bodies, L, loop, turns, SWING)
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=euler(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'})
    if not loop:                                                          # begin and end exactly where the idle clip begins
        for f, B in enumerate(bodies):
            w = float(smoothstep(L - f, 0, 12)) * (1 if 0 in keys else float(smoothstep(f, 0, 5)))
            for b in B.q:
                B.q[b], B.l[b] = ST.q[b].slerp(B.q[b], w), ST.l[b].lerp(B.l[b], w)
    step = 2 if loop else 1
    out = {f: {b: dict(rot=euler(bodies[f].q[b] @ ST.q[b].inverted()), loc=tuple(bodies[f].l[b] - ST.l[b]), scale=bodies[f].s[b]) for b in ST.q if b != 'root'}
           for f in sorted(set(range(0, L + 1, step)) | {L})}
    for f, p in (fx(bodies) if fx else {}).items():
        out.setdefault(f, {}).update(p)
    m.clip(name, L, out, loop=loop, **ev)
    return bodies


# ================================================================ tools: effects

def fxb(name, head, parent='root'):
    head = np.asarray(head, float)
    m.bone('fx_' + name, head, head + V(0, 0, .25), parent)
    return 'fx_' + name


PLAYS = {}


def replay(keys, start, shift, off=(0, 0, 0), size=1.0):
    """Show effects of an earlier clip again: every bone whose name begins with `start`, shifted in time and place."""
    for b in [b for b in PLAYS if b.startswith('fx_' + start)]:
        old = PLAYS[b]
        play(keys, b, *[(f + shift, sc * size if np.isscalar(sc) else tuple(size * q for q in sc), r[0] if r else (0, 0, 0),
                         tuple(np.array(r[1] if len(r) > 1 else (0, 0, 0)) * size + np.asarray(off, float))) for f, sc, *r in old])
        PLAYS[b] = old


def play(keys, bone, *k):
    """k: (frame, scale[, rot[, loc]]). The effect is hidden outside its first and last key."""
    PLAYS[bone] = k
    for f, sc, *rest in k:
        d = keys.setdefault(int(f), {}).setdefault(bone, {})
        d['scale'] = tuple(max(x, HIDDEN) for x in sc) if not np.isscalar(sc) else max(sc, HIDDEN)
        d['rot'] = tuple(rest[0]) if rest else (0, 0, 0)
        d['loc'] = tuple(rest[1]) if len(rest) > 1 else (0, 0, 0)


def strip(P, cols, al, closed=False):
    """See-through sheet. P: rows x lanes x 3; cols: rows x lanes x 3 (or one colour to a lane); al: rows x lanes (or to a lane)."""
    P = np.asarray(P, float)
    n, k = P.shape[:2]
    col = np.zeros((n, k, 4))
    col[..., :3] = np.array([rgb(c) for c in cols])[None] if isinstance(cols[0], str) else np.asarray(cols)
    col[..., 3] = np.broadcast_to(np.asarray(al, float), (n, k))
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n if closed else n - 1) for j in range(k - 1)]
    return Geo(P.reshape(-1, 3), f, col.reshape(-1, 4), 'fx', 180)


def tongue(pts, r, c0, c1, a0=.75, a1=.95, sides=8, res=4, flat=.55, up=(0, 0, 1)):
    """A drawn-out drop along a curve, with a sharp end where r is 0."""
    r = np.asarray(r, float)
    g = tube(pts, np.stack([r, r * flat], 1), sides, res, sharp=180, up=up)
    t = g._p0()[:, 2]
    t = smoothstep(t, t.min(), t.max())
    g.col[:, :3] = mix(c0, c1, t)
    g.col[:, 3] = a0 + (a1 - a0) * t
    return g.use('fx')


def hoop(R, w, cols, al, n=48, h=0.0, squash=1.0):
    """Flat ring about Z with lanes from the inside to the outside; h lifts its middle."""
    k = len(cols)
    rs, hs = np.linspace(R - w, R, k), h * np.sin(np.linspace(0, np.pi, k))
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return strip(np.array([[(q * math.cos(x), q * math.sin(x) * squash, z) for q, z in zip(rs, hs)] for x in t]), cols, al, True)


def puff(at, r, c0, c1, n=6, flat=.8, seed=0):
    """A round cartoon cloud: one big ball and a ring of smaller ones."""
    at, gs = np.asarray(at, float), []
    for i in range(n + 1):
        a = 2 * math.pi * (i + seed * .37) / n
        q, o = (r * .66, V(0, 0, r * .22)) if i == n else (r * (.44 + .08 * (i % 2)), V(math.cos(a), math.sin(a), 0) * r * .62)
        g = ball(q, 12, 7)
        g.v[:, 2] *= flat
        g.move(*o)
        gs.append(g)
    g = merge(gs)
    g.col[:, :3] = mix(c0, c1, smoothstep(g.v[:, 2] + .25 * g.v[:, 0], -.35 * r, .65 * r))
    g.col[:, 3] = 1
    return g.move(*at).use('fx')


def shock(keys, name, at, axis, f0, f1, r0, r1, w0, w1, cols, al, h=.0, n=52):
    """A ring of force that runs out and grows thinner: one bone for every three frames, each with a slimmer ring."""
    at, k = np.asarray(at, float), max(1, math.ceil((f1 - f0) / 3))
    for i in range(k):
        a, b = f0 + 3 * i, min(f0 + 3 * i + 3, f1)
        t0, t1 = [1 - (1 - (q - f0) / (f1 - f0)) ** 1.8 for q in (a, b)]
        ra, rb, w = r0 + (r1 - r0) * t0, r0 + (r1 - r0) * t1, w0 + (w1 - w0) * (i / max(k - 1, 1))
        bn = fxb(f'{name}{i + 1}', at)
        m.add(hoop(rb, w, cols, al, n, h).aim(at, axis, (0, -1, 0) if abs(unit(axis)[1]) < .9 else (0, 0, 1)), bn)
        play(keys, bn, (a, 0), (a + 1, ra / rb + (1 - ra / rb) / 3), (b, 1), (b + 1, 0))

# ================================================================ Domelet

PLUM_D, PLUM, PLUM_L, SAND, SAND_L, SAND_D = '#46210f', '#8d4f2a', '#b8733e', '#f0d09a', '#ffefcd', '#d6a566'   # chestnut hide, sand below
MARBLE, VEIN, STAR, STAR_L, STAR_D = '#fbf3e6', '#d8bfa6', '#ffae1f', '#ffd75e', '#d9620f'
TEAL, TEAL_L, TEAL_D, HORN, HORN_L, HORN_D = '#1fa7a0', '#7fe3d2', '#0f6470', '#e6cfa4', '#fff6e0', '#b88a5c'

m = Painted('domelet', 'Domelet, Gate Breaker', deck='Dino', role='small', attribute='EARTH', type='Dinosaur', level=4, atk=1700, defense=1400,
            accent='#ffc04a', range='melee', reach=3.6,
            lore='The masons of the old kingdom polished his skull for a year and set a star upon it, so that the gates would know who came. '
                 'Not one of them was ever closed again.')

HIP, KNEE, ANK = V(.185, .06, .47), V(.225, -.045, .285), V(.225, .045, .105)
SH, ELB, WR = V(.215, -.075, .80), V(.335, -.075, .705), V(.415, -.165, .635)
TAIL = [V(0, .20, .50), V(0, .40, .44), V(0, .60, .41), V(0, .79, .43), V(0, .97, .50)]
HC = V(0, -.10, 1.04)                                       # middle of the lower skull
DC, DR = V(0, -.055, 1.215), V(.335, .37, .355)             # the dome

m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .06, .48), (0, .03, .62), 'root')
m.bone('chest', (0, .03, .62), (0, -.01, .86), 'hips')
m.bone('neck', (0, .0, .86), (0, -.04, .98), 'chest')
m.bone('head', (0, -.04, .98), (0, -.10, 1.3), 'neck')
m.bone('jaw', (0, -.12, .96), (0, -.42, .90), 'head')
m.bone('arm1.L', SH, ELB, 'chest')
m.bone('arm2.L', ELB, WR, 'arm1.L')
m.bone('hand.L', WR, WR + V(.05, -.085, -.06), 'arm2.L')
m.bone('leg1.L', HIP, KNEE, 'hips')
m.bone('leg2.L', KNEE, ANK, 'leg1.L')
m.bone('foot.L', ANK, (.235, -.12, .05), 'leg2.L')
tail = m.chain('tail', TAIL, 'hips')
EYE = V(.205, -.315, 1.045)
LOOK = unit(V(.52, -.86, .10))
m.bone('lid.L', EYE, EYE + LOOK * .08, 'head')
m.mirror_bones()

FT = V(ANK[0], ANK[1], 0)
TOES = ((-.075, -.185), (.012, -.225), (.095, -.175))
FINGER = [V(-.012, -.075, -.045), V(.034, -.068, -.052), V(-.045, -.035, -.055)]
zmouth = lambda y: np.interp(-y, [.20, .30, .40, .50, .56], [.955, .943, .936, .934, .925])


def skullpart(p):
    d = ell(p, HC + V(0, .0, .03), V(.300, .325, .215))
    d = smin(d, ell(p, V(0, .03, 1.10), V(.325, .335, .20)), .06)                         # nape, under the crown of beads
    d = smin(d, pipe(p, [HC + V(0, -.14, -.04), HC + V(0, -.27, -.055), HC + V(0, -.385, -.06)], [.200, .165, .128], squash=(2, .82)), .09)
    d = smin(d, ell(p, V(.165, -.27, .975), V(.10, .12, .075)), .06)                      # cheeks
    brow = [V(.085, -.415, 1.115), V(.165, -.385, 1.145), V(.255, -.30, 1.165), V(.300, -.19, 1.165)]
    d = smin(d, pipe(p, brow, [.040, .050, .048, .030]), .035)
    d = smax(d, -(np.linalg.norm(p - EYE, axis=1) - .082), .022)                          # sockets
    d = smin(d, pipe(p, brow, [.026, .038, .036, .022]), .02)
    d = smax(d, -ell(p, V(.062, -.500, 1.030), V(.017, .024, .014)), .012)                # nostrils
    m_ = np.exp(-((p[:, 2] - zmouth(p[:, 1])) / .013) ** 2) * smoothstep(-p[:, 1], .215, .27)   # a firm, straight mouth
    d = d + .017 * m_
    return d


def field(p):
    """The whole skin. Mirror symmetric."""
    p = np.array(p, float)
    p[:, 0] = np.abs(p[:, 0])
    d = ell(p, V(0, .035, .555), V(.300, .285, .265))
    d = smin(d, ell(p, V(0, -.01, .76), V(.235, .205, .19)), .12)
    d = smin(d, ell(p, V(0, -.095, .565), V(.225, .20, .20)), .10)                         # round belly
    d = smin(d, pipe(p, [V(0, -.0, .82), V(0, -.04, .95)], [.185, .20]), .08)
    d = smin(d, pipe(p, [V(0, .10, .52)] + TAIL, [.23, .195, .150, .112, .080, .048]), .10)
    d = smin(d, pipe(p, [HIP + V(-.03, .0, .02), HIP + V(.015, -.03, -.07), KNEE, ANK + V(0, .01, .06), ANK], [.155, .158, .118, .088, .082]), .05)
    d = smin(d, pipe(p, [FT + V(0, .02, .075), FT + V(0, -.06, .062)], [.084, .080]), .03)
    for x, y in TOES:
        d = smin(d, pipe(p, [FT + V(x * .5, y * .45, .058), FT + V(x, y, .046)], [.060, .046]), .022)
    d = smin(d, pipe(p, [SH + V(-.05, .02, 0), SH, ELB, WR], [.085, .083, .062, .052]), .05)
    d = smin(d, ell(p, WR + V(.012, -.030, -.012), V(.055, .060, .048)), .025)
    for q in FINGER:
        d = smin(d, pipe(p, [WR + q * .45, WR + q], [.032, .026]), .012)
    d = smin(d, skullpart(p), .045)
    return smax(d, .004 - p[:, 2], .012)                                                   # flat soles


def spine_y(z):
    return np.interp(z, [.3, .5, .6, .8, .95], [.05, .05, .03, 0, -.04])


BACK = spline([(0, .13, .98), (0, .20, .84), (0, .265, .70), (0, .36, .58), (0, .52, .515), (0, .70, .495), (0, .86, .53), (0, 1.02, .59)], 8)
BD = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(BACK, axis=0), axis=1))])


def along(p):
    """How far down the line of the back a point lies, and how far from it."""
    best, s = np.full(len(p), 9.0), np.zeros(len(p))
    for i in range(len(BACK) - 1):
        ab = BACK[i + 1] - BACK[i]
        t = np.clip((p - BACK[i]) @ ab / (ab @ ab), 0, 1)
        d = np.linalg.norm(p - BACK[i] - t[:, None] * ab, axis=1)
        s = np.where(d < best, BD[i] + t * (BD[i + 1] - BD[i]), s)
        best = np.minimum(best, d)
    return s, best


def skin(p, n):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    c = ramp(z, (.05, PLUM_D), (.35, PLUM), (.95, PLUM), (1.2, PLUM_L))
    c = over(c, PLUM_L, smoothstep(n[:, 2], .3, 1) * .35)
    # sand below: throat, chest, belly and the underside of the tail, with one flowing border
    th = np.degrees(np.arctan2(x, -(y - spine_y(z))))
    trunk = (z > .26) & (z < .99) & (x < .34)
    lim = np.interp(z, [.26, .33, .40, .48, .58, .70, .84, .92, .99], [18, 28, 40, 54, 60, 53, 46, 62, 80])
    leg = pipe(np.stack([x, y, z], 1), [HIP + V(.03, -.02, .02), KNEE, ANK], [.152, .118, .09]) - .004
    arm = pipe(np.stack([x, y, z], 1), [SH + V(.02, 0, 0), ELB, WR], [.088, .07, .07]) - .004
    b = edge((lim - th) * .005) * trunk * edge(arm + .004, .005)
    tz = np.interp(y, [q[1] for q in TAIL], [q[2] for q in TAIL])
    under = edge(tz - .045 + .03 * smoothstep(y, .3, .9) - z) * (y > .22) * edge(leg, .005)
    zl = np.interp(-y, [-.05, .10, .22, .34, .45, .56], [.90, .925, .955, .972, .980, .982])      # jaw and lower lip
    chin = edge(zl - z) * (z > .86) * edge(-.02 - y, .01)
    b = np.maximum(np.maximum(b, under), chin)
    c = over(c, ramp(z, (.25, SAND_D), (.6, SAND), (1.0, SAND_L)), b)
    # three broad belly bands, one shade deeper
    bands = np.max([edge(.016 - np.abs(z - q - .10 * x * x), .003) for q in (.44, .545, .65)], 0) * edge(26 - th, 2) * (y < 0)
    c = over(c, SAND_D, bands * .75 * (z < .72))
    # back: bold chevrons that grow and shrink evenly from the nape to the tip of the tail
    s, off = along(np.stack([x * 0, y, z], 1))
    wid = np.interp(s, [.0, .12, .42, .62, 1.0, 1.35], [.10, .15, .235, .20, .115, .06])
    k = (s + x * .62) / .150 + .10
    fr = np.abs(k - np.floor(k) - .5)
    half = .235 * np.sqrt(np.clip(1 - (x / wid) ** 3, 0, 1))                                      # rounded ends
    chev = edge((half - fr) * .150) * (x < wid) * (y > spine_y(z) + .02) * (off < .19) * edge(leg - .004, .004) * (1 - b) * (s > .15)
    c = over(c, SAND, chev)
    c = over(c, PLUM_D, edge(s - BD[-1] + .20))                                                  # dark tip of the tail
    # sand toes and fingers, dark knees left plain
    c = over(c, PLUM_D, edge(.135 - z, .004) * edge(-.02 - y + .05, .004) * (x > .08) * 0)
    # face: a mask line round the eyes, dark mouth line
    e = np.linalg.norm(np.stack([x, y, z], 1) - EYE, axis=1)
    c = over(c, PLUM_D, edge(.093 - e, .003))
    mo = edge(.0085 - np.abs(z - zmouth(y)), .002) * edge(-.225 - y, .004) * (z > .9) * (z < 1)
    c = over(c, '#35130c', mo)
    c = over(c, '#35130c', edge(.021 - np.linalg.norm((np.stack([x, y, z], 1) - V(.062, -.500, 1.030)) / V(1, 1.4, .85), axis=1), .003))
    return c


R0 = dict(hips=.24, chest=.20, neck=.15, head=.26, arm1=.075, arm2=.055, hand=.05, leg1=.13, leg2=.085, foot=.07, tail1=.18, tail2=.14, tail3=.10, tail4=.07)
g = nets(field, (steps(-.52, .52, (0, .0165)), steps(-.62, 1.08, (-.62, .0135), (-.2, .0155), (.2, .018), (1.1, .018)),
                 steps(-.03, 1.32, (0, .0165), (.8, .0165), (.9, .0135), (1.3, .0135))))
g = trim(g, np.sum(((g.v - DC) / (DR * .90)) ** 2, axis=1) > 1)                              # the dome covers this
weigh(g, R0, 3.6)
# the head is one stiff piece, and so is the neck below its chin
hw = smoothstep(g.v[:, 2] + (g.v[:, 1] + .1) * -.10, .90, 1.0) * (np.abs(g.v[:, 0]) < .34)
names = g.w[1]
W = g.w[2] * (1 - hw[:, None])
W[:, names.index('head')] += hw
for n_, sg in (('leg1.L', 1), ('leg1.R', -1)):                                              # the belly does not follow the legs
    i = names.index(n_)
    k = W[:, i] * (1 - smoothstep(g.v[:, 0] * sg, .05, .19))
    W[:, i] -= k
    W[:, names.index('hips')] += k
g.w = ('custom', names, W)
print('  skin', sum(len(q) - 2 for q in g.f))
ZONE = np.argmax(g.w[2], axis=1) + 40 * ((g.v[:, 2] > zmouth(g.v[:, 1])) & (g.v[:, 1] < -.2))
m.add(painted(g, skin, ZONE))

# ================================================================ the dome: a marble boulder with a star

TILT = math.radians(12)                                      # the star leans towards the enemy


def star5(x, y, r, rf=.46):
    """Distance to a five-pointed star, one point towards +y (negative inside)."""
    k1, k2 = V(.809016994375, -.587785252292), V(-.809016994375, -.587785252292)
    x = np.abs(x)
    for k in (k1, k2):
        d = 2 * np.maximum(k[0] * x + k[1] * y, 0)
        x, y = x - d * k[0], y - d * k[1]
    x, y = np.abs(x), y - r
    ba = rf * V(.587785252292, .809016994375) - V(0, 1)
    h = np.clip((x * ba[0] + y * ba[1]) / (ba @ ba), 0, r)
    return np.hypot(x - ba[0] * h, y - ba[1] * h) * np.sign(y * ba[0] - x * ba[1])


def dome_uv(p):
    """Place on the dome as seen from above along its leaning axis."""
    q = (p - DC) / DR
    q = unit(q)
    c, s = math.cos(TILT), math.sin(TILT)
    x, y, z = q[:, 0], q[:, 1] * c + q[:, 2] * s, -q[:, 1] * s + q[:, 2] * c
    a = np.arccos(np.clip(z, -1, 1))
    k = a / np.maximum(np.hypot(x, y), 1e-6) * .35
    return x * k, y * k, a


def marble(p, n):
    u, v, a = dome_uv(p)
    c = ramp(a, (0, '#fffaf0'), (1.2, MARBLE), (1.9, '#ecd9cf'))
    for i, (ax, ay, off, w) in enumerate(((.8, .6, .19, .0060), (.5, -.85, .24, .0050), (-.95, .3, .25, .0055), (.15, 1.0, -.27, .0050), (.9, -.2, -.31, .0055))):
        t = u * ay - v * ax
        d = u * ax + v * ay - off + .030 * np.sin(t * 13 + i * 2) + .012 * np.sin(t * 31 + i)
        wd = w * (1 + .7 * np.sin(t * 9 + i * 1.7))
        c = over(c, VEIN, edge(wd - np.abs(d), .003) * .8)
        c = over(c, VEIN, edge(.032 - np.abs(d + .02), .03) * .22)
    d = star5(u, -v, .205) - .022                            # rounded points
    c = over(c, PLUM, edge(.030 - d, .0025))
    c = over(c, SAND_L, edge(.016 - d, .0025))
    c = over(c, ramp(-d, (0, STAR), (.05, STAR), (.10, STAR_L)), edge(-d, .0025))
    c = over(c, '#fff2b0', edge(-(star5(u, -v, .085) - .010), .0025))
    return c


g = ball(1.0, 72, 44)
g.v = g.v * DR + DC
g = trim(g, (g.v[:, 2] > 1.06))
m.add(painted(g.use('gem', 180), marble), 'head')

# a crown of horn beads round the foot of the dome, larger towards the back
N = 13
for i in range(N):
    t = i / (N - 1)
    a = math.radians(-20 + 220 * t)                          # from the left temple round the back to the right one
    d = V(math.cos(a), math.sin(a), 0)
    big = .040 + .030 * math.sin(math.pi * t) ** 1.2
    z = 1.175 - .055 * math.sin(math.pi * t)
    e = math.sqrt(max(1 - ((z - DC[2]) / DR[2]) ** 2, .1))
    c = V(DC[0] + d[0] * DR[0] * e, DC[1] + d[1] * DR[1] * e, z)
    out = unit(d + V(0, 0, .12))
    g = lathe([(0, big * 1.05), (big * .34, big * 1.0), (big * .68, big * .74), (big * .90, big * .34), (big * .96, -.1 * big), (big * .86, -.7 * big)], 20, 2, sharp=180)
    g.grad(HORN_D, HORN_L, 'z', -.3 * big, big * .8).aim(c + out * big * .25, out)
    m.add(g.use('bone').surface('smooth'), 'head')

# ================================================================ eyes

R = .066


def iris(p, n):
    s = np.where(p[:, 0] > 0, 1, -1)[:, None] * V(1, 0, 0) + V(0, 1, 1)
    q = p * s - EYE
    a = np.degrees(np.arccos(np.clip(unit(q) @ unit(LOOK * .8 + V(-.05, -.35, .0)), -1, 1)))
    c = ramp(a, (0, '#ffd23f'), (22, '#ffc02a'), (40, '#ef7f12'))
    c = over(np.tile(rgb('#fff8ea'), (len(p), 1)), c, edge(43 - a, 1.2))
    c = over(c, '#2c120c', edge(3.2 - np.abs(a - 43), 1.2))
    return over(c, '#1c0b0a', edge(21 - a, 1.2))


m.add(painted(ball(R, 32, 20).move(*EYE).use('gem', 180), iris), 'head', mirror=True)
m.add(ball(.013, 12, 8).paint('#ffffff').move(*(EYE + unit(LOOK + V(.18, -.2, .38)) * (R + .001))).use('glow:#ffffff'), 'head', mirror=True)


def lid(c, look, r, cut, slant, t=.011, n=28, k=12, side=(1, 0, 0)):
    """Upper eyelid: a smooth shell over the ball. cut: height of its edge in degrees, slant: how much lower towards the nose."""
    look = unit(look)
    sx = unit(np.asarray(side, float) - look * (np.asarray(side, float) @ look))
    up = np.cross(sx, look)
    up = up if up[2] > 0 else -up
    rows = []
    for rad_, rev in ((r + .002, 0), (r + .002 + t * .6, 0), (r + .002 + t, 0)):
        for j in np.linspace(0, 1, k):
            row = []
            for az in np.radians(np.linspace(-108, 108, n)):
                lo = cut + slant * math.sin(az)
                el = math.radians(lo + (88 - lo) * j + (2.2 if rev == 0 and rad_ > r + .003 + t * .7 and j == 0 else 0))
                row.append(c + rad_ * (math.cos(el) * (look * math.cos(az) + sx * math.sin(az)) + up * math.sin(el)))
            rows.append(row)
    P = np.array(rows).reshape(3, k, n, 3)
    # inner sheet, rolled edge, outer sheet: one strip of quads
    lane = np.concatenate([P[0, ::-1], P[1, :1], P[2]], 0)
    q = lane.reshape(-1, 3)
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(lane) - 1) for j in range(n - 1)]
    g = Geo(q, f, sharp=70)
    o = g.normals()[-n * k // 2]
    if o @ (q[-n * k // 2] - c) < 0:
        g.f = [x[::-1] for x in g.f]
    return g


g = lid(EYE, LOOK, R, 19, 15).paint(PLUM).tint(PLUM_D, lambda v, n: smoothstep(v[:, 2], EYE[2] + .040, EYE[2] + .018))
m.add(g.surface('smooth'), 'lid.L', mirror=True)
g = lid(EYE, LOOK, R - .001, 14, -6, .008)                                        # lower lid: the same shell, upside down
g.v = EYE + (g.v - EYE) - 2 * np.outer((g.v - EYE) @ unit(V(0, 0, 1) - LOOK * LOOK[2]), unit(V(0, 0, 1) - LOOK * LOOK[2]))
g.f = [q[::-1] for q in g.f]
rot = np.array(turn(unit(np.cross(LOOK, (0, 0, 1))), -20).to_matrix())
g.v = EYE + (g.v - EYE) @ rot.T
m.add(g.paint(PLUM).surface('smooth'), 'head', mirror=True)

# ================================================================ nails

for x, y in TOES:
    a, d = FT + V(x, y, .044), unit(V(x * .55, y, -.03))
    g = tube([a + d * .012, a + d * .040, a + d * .066 + V(0, 0, -.006), a + d * .084 + V(0, 0, -.016)], [(.034, .030), (.031, .026), (.021, .017), (.012, .010)], 16, 4, sharp=180)
    m.add(g.grad(HORN_D, HORN_L, d).use('bone').surface('smooth'), 'foot.L', mirror=True)
for q in FINGER:
    a, d = WR + q, unit(q + V(0, 0, -.02))
    g = tube([a + d * .004, a + d * .024, a + d * .044 + V(0, 0, -.005), a + d * .058 + V(0, 0, -.013)], [.0215, .019, .013, .0075], 14, 4, sharp=180)
    m.add(g.grad(HORN_D, HORN_L, d).use('bone').surface('smooth'), 'hand.L', mirror=True)

# ================================================================ gear: a collar of big beads, wrist bands


def bead(c, d, r, col, l=.9, bone='chest', mirror=False, stripe=None):
    g = lathe([(0, -l * r), (r * .45, -l * r), (r * .82, -l * r * .62), (r, 0), (r * .82, l * r * .62), (r * .45, l * r), (0, l * r)], 20, 2, sharp=180)
    h = g.v[:, 2] / (l * r)
    g.col[:, :3] = ramp(np.hypot(g.v[:, 0], g.v[:, 1]) / r, (0, col[0]), (.7, col[1]), (1, col[2]))
    if stripe:
        g.tint(stripe, edge(.24 - np.abs(h), .05))
    m.add(g.aim(c, d).use('bone').surface('smooth'), bone, mirror=mirror)


NB = 16
loop = []
for i in range(NB * 4):
    a = 2 * math.pi * i / (NB * 4)
    o = V(0, -.012, .855 + .032 * math.cos(a - math.pi / 2 + math.pi / 2 + math.pi / 2) * 0)
    d = V(math.sin(a), -math.cos(a), 0)
    c = o + V(0, 0, .035 * -math.cos(a))
    p, n_ = cast(field, c, d + V(0, 0, 0), .5)
    loop.append((p, n_))
P = np.array([q[0] for q in loop])
for _ in range(8):
    P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
Nn = unit(P - V(0, -.012, .855))
T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))])
for i in range(NB):
    s = dist[-1] * i / NB
    at = lambda arr: np.array([np.interp(s, dist, np.append(arr[:, k], arr[0, k])) for k in range(3)])
    p, n_, t = at(P), unit(at(Nn)), unit(at(T))
    r = dist[-1] / NB / 2 / .93
    kind = ((TEAL_L, TEAL, TEAL_D), (HORN_L, HORN, HORN_D))[i % 2]
    bead(p + n_ * r * .42, t, r, kind, .93)

for bone, a, b, r0, r1, col in (('arm2.L', ELB, WR, .064, .060, (TEAL, TEAL_L)), ('leg2.L', KNEE, ANK, .108, .097, (TEAL, TEAL_L))):
    d = unit(b - a)
    c = a + (b - a) * (.70 if 'arm' in bone else .60)
    h = .020 if 'arm' in bone else .026
    for k, (off, cc) in enumerate(((-1, (HORN_D, HORN_L)), (0, col), (1, (HORN_D, HORN_L)))):
        r = r0 + (r1 - r0) * (k / 2) + (.012 if k == 1 else .002)
        g = ring(r, h * .62, 34, 10, section=[(h * .62 * math.cos(q), h * (.72 if k == 1 else .5) * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 10, endpoint=False)], sharp=180)
        g.grad(cc[0], cc[1], 'z').aim(c + d * off * h * 1.05, d if d[2] > 0 else -d)
        m.add(g.use('bone').surface('smooth'), bone, mirror=True)

# ================================================================ motion

STANCE = dict(hips=(0, .02, -.035, 5, 0, 0), chest=(3, 0, 0), head=(-9, 0, 0), jaw=(0,), lid=(0,), tail=(0, 0),
              al=(18, 0, -10), ar=(18, 0, -10), bl=(-30, 0, 0), br=(-30, 0, 0),
              fl=(.235, .0, 0, 14, 0, 0), fr=(-.235, .0, 0, -14, 0, 0), pop=(1, 1, 1))
SWING = [('tail1', .20, .66, 0, 5, 0, 'z', 2, 30), ('tail2', .17, .70, 0, 8, .7, 'z', 5, 34), ('tail3', .15, .72, 0, 11, 1.4, 'z', 7, 36), ('tail4', .14, .74, 0, 13, 2.1, 'z', 8, 38)]
LIDAX = np.cross(LOOK, unit(V(1, 0, 0) - LOOK * LOOK[0]))
LIDAX = unit(V(1, 0, 0) - LOOK * LOOK[0])


def solve(c):
    B = Body()
    B.set('root')
    B.set('hips', quat(c['hips'][3:]), (c['hips'][0], c['hips'][1], max(c['hips'][2], -.14)))     # the belly stays off the ground
    B.set('chest', quat(c['chest']))
    H = quat(c['head'])
    B.aim('neck', B.R['chest'].slerp(H, .5))
    B.aim('head', H)
    B.set('jaw', quat((-c['jaw'][0], 0, 0)))
    for q, sg, a, b, f in (('.L', 1, 'al', 'bl', 'fl'), ('.R', -1, 'ar', 'br', 'fr')):
        sx = lambda r: (r[0], sg * r[1], sg * r[2])
        B.set('arm1' + q, quat(sx(c[a])))
        B.set('arm2' + q, quat(sx(c[b])))
        B.set('hand' + q)
        B.set('lid' + q, turn((LIDAX[0], sg * LIDAX[1], sg * LIDAX[2]), c['lid'][0]))
        x, y, z, yaw, pitch, roll = c[f]
        F = quat((pitch, roll, yaw))
        t = V(x, y, z + ANK[2])
        if pitch:                                                          # roll over the toes, or over the heel
            piv = V(0, -.24 if pitch > 0 else .06, -ANK[2])
            t = t + np.array(quat((0, 0, yaw)) @ Vector(piv)) - np.array(F @ Vector(piv))
        kd = quat((0, 0, yaw)) @ Vector((sg * .25, -1, 0))
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, t, np.array(kd), V(0, 1, 0))
        B.aim('foot' + q, F)
    for i in range(1, 5):
        B.set(f'tail{i}', quat((c['tail'][0], 0, c['tail'][1])))
    return B


IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['hips'] = c['hips'] + V(.014 * s, 0, -.016 * u, 1.0 * u, 2.0 * s, 0)
    c['chest'] = c['chest'] + V(-2.5 * u, -1.5 * s, 0)
    c['head'] = c['head'] + V(1.6 * u, 3.0 * math.sin(w - .5), -5 * math.sin(w - .3))
    c['al'] = c['al'] + V(5 * u, 4 * u, 0)
    c['ar'] = c['ar'] + V(5 * u, 4 * u, 0)
    c['lid'] = c['lid'] + 62 * max(0, 1 - abs(f - 50) / 4)
    return c


make('idle', IDLE, {}, breathe, loop=True)

# ================================================================ effects

CREAM, WHITE, DUST, DUST_L = '#ffe9a8', '#fffdf2', '#c79a68', '#f6dcae'


def starshape(r, thick, c0, c1, c2, rf=.5, hole=0.0):
    """A plump five-pointed star in the XZ plane, light in the middle. hole: 0..1 leaves an open frame."""
    n = 50 if r > .2 else 40
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rs = np.linspace(.15, 1.35, 400) * r
    o = []
    for q in a:                                                                # its outline, found along rays
        d = star5(rs * math.sin(q), rs * math.cos(q), r * .86, rf) - r * .10
        o.append(rs[np.nonzero(d > 0)[0][0]])
    o = np.array(o)
    u = np.stack([np.sin(a), np.zeros(n), np.cos(a)], 1)
    lv = [(.0, 1), (.35, .92), (.70, .62), (.90, .28), (1, 0)] if not hole else [(hole, 0), (hole + (1 - hole) * .3, .8), (hole + (1 - hole) * .7, .8), (1, 0)]
    P = np.array([[u[i] * o[i] * max(k, 1e-3) + V(0, -thick * h, 0) for k, h in lv] for i in range(n)])
    cc = np.stack([mix(c0, c1, smoothstep(k, 0, .6)) if k < .75 else rgb(c2) for k, _ in lv])
    front = strip(P, np.tile(cc[None], (n, 1, 1)), 1.0, True)
    back = strip(P * V(1, -1, 1), np.tile(cc[None], (n, 1, 1)), 1.0, True)
    return merge([front, back]) if r > .2 else front


def follow(f, bodies, k=1.0):
    return tuple(np.array(bodies[f].l['hips']) * V(1, k, 0))


ATT, HIT = 66, 36
FL, FR = STANCE['fl'], STANCE['fr']
A = {
    5: dict(hips=(0, .06, -.075, 12, 0, 6), chest=(8, 0, 0), head=(10, 0, 4), fr=(-.235, -.13, .07, -14, 12, 0), lid=(4,), al=(30, -20, 0), ar=(30, -20, 0)),
    9: dict(hips=(0, .05, -.085, 15, 0, -4), head=(16, 0, 0), fr=(-.235, .23, .0, -14, 22, 0)),
    12: dict(hips=(0, .06, -.07, 12, 0, 6), head=(12, 0, 4), fr=(-.235, -.12, .08, -14, 12, 0)),
    16: dict(hips=(0, .08, -.10, 17, 0, -4), chest=(8, 0, 0), head=(20, 0, 0), fr=(-.235, .25, .0, -14, 24, 0), lid=(4,)),
    21: dict(hips=(0, .13, -.15, 20, 0, 0), chest=(10, 0, 0), head=(36, 0, 0), fl=(.235, -.02, 0, 8, 0, 0), fr=(-.235, .25, .0, -10, 22, 0), al=(60, -10, 0), ar=(60, -10, 0), lid=(12,)),
    25: dict(hips=(0, -.22, -.09, 28, 0, 0), chest=(10, 0, 5), head=(46, 0, 0), fl=(.20, -.45, .13, 4, -10, 0), fr=(-.21, .27, .0, -6, 38, 0), al=(95, 0, 0), ar=(40, 0, 0)),
    28: dict(hips=(0, -.78, -.07, 30, 0, 0), chest=(10, 0, 0), head=(52, 0, 0), fl=(.19, -.92, .0, 0, 0, 0), fr=(-.20, -.30, .19, 0, 40, 0)),
    31: dict(hips=(0, -1.38, -.06, 32, 0, 0), chest=(10, 0, -5), head=(60, 0, 0), fl=(.19, -.84, .05, 0, 48, 0), fr=(-.19, -1.52, .08, 0, -10, 0), al=(40, 0, 0), ar=(95, 0, 0)),
    34: dict(hips=(0, -1.95, -.07, 34, 0, 0), chest=(12, 0, 0), head=(72, 0, 0), fl=(.20, -1.72, .15, 0, 25, 0), fr=(-.19, -1.62, .0, 0, 25, 0), jaw=(0,)),
    36: dict(hips=(0, -2.26, -.13, 36, 0, 0), chest=(14, 0, 0), head=(82, 0, 0), fl=(.21, -2.40, .0, 4, 0, 0), fr=(-.20, -1.80, .0, 0, 40, 0), al=(110, 10, 0), ar=(110, 10, 0), lid=(45,), tail=(10, 0)),
    38: dict(hips=(0, -2.30, -.15, 35, 0, 0), chest=(14, 0, 0), head=(80, 0, 0), tail=(16, 0)),
    43: dict(hips=(0, -2.20, -.11, 28, 0, 0), chest=(10, 0, 0), head=(62, 0, 0), fl=(.21, -2.40, .0, 4, 0, 0), fr=(-.20, -1.80, .0, 0, 34, 0), al=(90, 5, 0), ar=(90, 5, 0), lid=(45,), tail=(4, 0)),
    47: dict(hips=(0, -1.72, -.03, 4, 0, 0), chest=(0, 0, 0), head=(0, 0, 16), fl=(.22, -1.95, .14, 8, -14, 0), fr=(-.21, -1.62, .0, -6, 0, 0), al=(20, -20, 0), ar=(20, -20, 0), lid=(70,), tail=(0, 0)),
    50: dict(hips=(0, -1.24, -.02, 3, 0, 0), head=(-4, 8, -18), fl=(.225, -1.05, .02, 10, -8, 0), fr=(-.215, -1.40, .10, -10, -8, 0), lid=(70,)),
    53: dict(hips=(0, -.76, -.05, 5, 0, 0), head=(-2, -6, 12), fl=(.23, -.96, .0, 12, 0, 0), fr=(-.22, -.42, .02, -12, 0, 0), lid=(20,)),
    57: dict(hips=(0, -.26, -.03, 5, 0, 0), head=(-4, 0, -4), fl=(.235, -.34, .10, 14, -8, 0), fr=(-.235, -.30, .0, -14, 0, 0), lid=(0,)),
    61: dict(hips=(0, .02, -.06, 6, 0, 0), head=(0, 0, 0), fl=(.235, 0, 0, 14, 0, 0), fr=(-.235, -.06, .06, -14, -6, 0)),
}


def attack_fx(B):
    K = {}
    # 1. the scraping foot throws up two rounds of dust
    for i, f0 in enumerate((7, 14)):
        for j, (dx, dy, r) in enumerate(((-.02, .30, .13), (-.15, .42, .10), (.10, .47, .085))):
            at = V(-.235 + dx, dy, .06)
            b = fxb(f'dust{i}{j}', at)
            m.add(puff(at, r, DUST, DUST_L, 6, .8, j), b)
            v = V(dx * .5, .16 + .05 * j, .07 + .03 * j)
            play(K, b, (f0, 0, (0, 0, 0), (0, -.12, 0)), (f0 + 2, .8, (0, 0, 10), tuple(v * .5)), (f0 + 5, 1.15, (0, 0, 20), tuple(v)), (f0 + 8, .7, (0, 0, 30), tuple(v * 1.3)), (f0 + 10, 0, (0, 0, 40), tuple(v * 1.4)))
    # 2. the charge: a bow of light before the dome, long clean streaks beside him, a puff at every step
    cb = V(0, -.75, .80)
    b = fxb('bow', cb)
    rows = []
    for t in np.linspace(-1, 1, 33):
        a = math.radians(118) * t
        w = .17 * (1 - abs(t) ** 2.2) ** .8 + .002
        d = V(math.sin(a) * .62, -math.cos(a) * .55, 0)
        n_ = unit(V(math.sin(a), -math.cos(a), 0))
        tl = lambda q, z: cb + d + n_ * q * w + V(0, 0, z * w + .30 * -math.cos(a) * 0)
        rows.append([tl(-1, .35), tl(-.45, .30), tl(.25, .15), tl(.8, 0), tl(1, -.1)])
    m.add(strip(rows, (STAR_D, STAR, STAR_L, WHITE, WHITE), (0, .55, .85, .95, .9)), b)
    ks = [(24, 0), (26, .75), (29, .95), (33, 1.0), (35, 1.08), (37, 0)]
    play(K, b, *[(f, s, (0, 0, 0), (0, B[f].l['hips'][1] - .12, -.10)) for f, s in ks])
    for i, (x, z, ln, w) in enumerate(((.42, .95, 1.5, .040), (.54, .55, 1.15, .034), (.30, 1.28, 1.2, .034))):
        for sg in (1, -1):
            at = V(sg * x, .1, z * .82)
            b = fxb(f'streak{i}{"LR"[sg < 0]}', at)
            m.add(tongue([at + V(0, -.35, 0), at + V(sg * .03, ln * .35 - .3, .0), at + V(sg * .05, ln - .3, .02)], [0, w, 0], WHITE, STAR, .95, .15, flat=.7), b)
            f0 = 25 + i
            play(K, b, *[(f, s, (0, 0, 0), (0, B[f].l['hips'][1], 0)) for f, s in ((f0, 0), (f0 + 2, .8), (32, (1, 1, 1.0)), (35, 1.0), (37, 0))])
    for i, (x, y, f0) in enumerate(((-.21, .30, 24), (.19, -.80, 29), (-.19, -1.50, 33))):
        at = V(x, y + .06, .06)
        b = fxb(f'step{i}', at)
        m.add(puff(at, .13, DUST, DUST_L, 6, .8, i), b)
        play(K, b, (f0, 0), (f0 + 2, .9, (0, 0, 10), (0, .05, .03)), (f0 + 5, 1.2, (0, 0, 20), (0, .12, .07)), (f0 + 8, .7, (0, 0, 30), (0, .16, .10)), (f0 + 10, 0, (0, 0, 40), (0, .18, .12)))
    # 3. the blow: his own star flashes at the point of contact, rings of shock run out
    top = B[HIT].at('head', DC + V(0, 0, DR[2]))
    IM = top + V(0, -.10, .0)
    print('  the blow lands at', np.round(IM, 2))
    UPF = unit(V(0, -.42, .9))
    b = fxb('star', IM)
    m.add(starshape(.62, .05, WHITE, STAR_L, STAR).aim(IM, (0, -.9, -.42), UPF), b)
    ax = lambda q: euler(turn(UPF, q))
    play(K, b, (HIT - 1, 0), (HIT, .7, ax(-14)), (HIT + 2, 1.12, ax(0)), (HIT + 5, 1.0, ax(8)), (HIT + 8, .55, ax(24)), (HIT + 10, 0, ax(40)))
    ring_c, ring_a = (STAR_D, STAR, STAR_L, WHITE, WHITE), (0, .75, .95, 1, .95)
    shock(K, 'ringa', IM + V(0, 0, .12), unit(V(0, -.27, .96)), HIT, HIT + 9, .45, 1.55, .30, .10, ring_c, ring_a, .05)
    shock(K, 'ringb', IM + V(0, .05, .05), unit(V(0, -.27, .96)), HIT + 3, HIT + 14, .40, 1.45, .20, .06, (TEAL, TEAL_L, WHITE, WHITE, TEAL_L), (0, .7, .95, 1, .95), .04)
    shock(K, 'ground', V(0, IM[1] + .25, .03), (0, 0, 1), HIT + 1, HIT + 13, .5, 1.9, .34, .10, (DUST, DUST_L, WHITE, WHITE, CREAM), (0, .5, .85, 1, .9), .05)
    for i in range(8):
        a = 2 * math.pi * (i + .5) / 8
        d = V(math.cos(a), -.25, math.sin(a) * .75 + .15)
        b = fxb(f'chip{i}', IM)
        m.add(starshape(.105 if i % 2 else .075, .02, WHITE, STAR_L if i % 2 else TEAL_L, STAR if i % 2 else TEAL).aim(IM, (0, -.9, -.42), UPF), b)
        ks = [(HIT, 0, (0, 0, 0), (0, 0, 0))]
        for f in (2, 5, 9, 13):
            p = d * (1.35 * (1 - math.exp(-f / 5.5))) + V(0, 0, -.0045 * f * f)
            ks.append((HIT + f, 1.0 if f < 12 else .8, ax(16 * f * (-1) ** i), tuple(p)))
        ks.append((HIT + 16, 0, ax(200 * (-1) ** i), tuple(d * 1.35 + V(0, 0, -.0045 * 256))))
        play(K, b, *ks)
    for i in range(6):
        a = math.pi * (i + .5) / 6 + math.pi
        at = V(.35 * math.cos(a), IM[1] + .25 + .25 * math.sin(a), .07)
        b = fxb(f'cloud{i}', at)
        m.add(puff(at, .15 + .03 * (i % 2), DUST, DUST_L, 6, .8, i), b)
        v = V(math.cos(a) * .75, math.sin(a) * .55, .12)
        play(K, b, (HIT, 0), (HIT + 2, .8, (0, 0, 10), tuple(v * .45)), (HIT + 6, 1.15, (0, 0, 25), tuple(v * .85)), (HIT + 11, .8, (0, 0, 40), tuple(v * 1.05)), (HIT + 15, 0, (0, 0, 55), tuple(v * 1.15)))
    return K


make('attack', ATT, A, fx=attack_fx, turns=1, hit=HIT)

DEF = 62
G0 = dict(chest=(12, 0, 0), head=(64, 0, 0), fl=(.29, -.10, 0, 20, 0, 0), fr=(-.29, .10, 0, -26, 0, 0), al=(40, -34, 20), ar=(40, -34, 20), bl=(-45, 0, 0), br=(-45, 0, 0), lid=(20,))
BLOWS = ((16, -1), (26, 1), (36, 0))
D = {
    5: dict(hips=(0, .05, -.05, 4, 0, 0), head=(-10, 0, 0), chest=(0, 0, 0), fl=(.27, -.06, .06, 18, 0, 0), al=(20, -30, 0), ar=(20, -30, 0)),
    9: dict(G0, hips=(0, -.05, -.17, 26, 0, 0)),
    12: dict(G0, hips=(0, -.03, -.16, 24, 0, 0)),
    15: dict(G0, hips=(0, -.05, -.17, 25, 0, 0)),
    18: dict(G0, hips=(.02, .06, -.19, 22, 3, 0), head=(58, 0, 9)),
    23: dict(G0, hips=(0, -.03, -.16, 24, 0, 0)),
    25: dict(G0, hips=(0, -.05, -.17, 25, 0, 0)),
    28: dict(G0, hips=(-.02, .06, -.19, 22, -3, 0), head=(58, 0, -9)),
    33: dict(G0, hips=(0, -.03, -.16, 24, 0, 0)),
    35: dict(G0, hips=(0, -.06, -.17, 26, 0, 0)),
    38: dict(G0, hips=(0, .09, -.21, 20, 0, 0), head=(56, 0, 0), lid=(45,)),
    46: dict(G0, hips=(0, -.02, -.15, 20, 0, 0), head=(58, 0, 0)),
    53: dict(hips=(0, .03, -.02, 0, 0, 0), chest=(-4, 0, 0), head=(-12, 0, 0), fl=(.26, -.05, .05, 17, 0, 0), fr=(-.26, .05, 0, -20, 0, 0), al=(10, -10, 0), ar=(10, -10, 0), lid=(30,)),
}


def defend_fx(B):
    K = {}
    c0 = B[12].at('head', DC)
    N0 = unit(V(0, -.66, .75))
    WC = c0 + N0 * .56
    side = V(1, 0, 0)
    upv = np.cross(side, N0)
    upv = upv if upv[2] > 0 else -upv
    ax = lambda q: euler(turn(N0, q))
    size = [(8, 0), (10, .7), (12, 1.06), (15, 1.0), (17, .92), (19, 1.08), (22, 1.0), (25, 1.0), (27, .92), (29, 1.08), (32, 1.0), (35, 1.0), (37, .88), (39, 1.12), (43, 1.0), (46, .8), (48, 0)]
    # a painted star turns before the dome, held in two rings
    b = fxb('ward', WC)
    m.add(starshape(.50, .022, WHITE, STAR_L, STAR, hole=.80).aim(WC, upv, N0), b)
    play(K, b, *[(f, s, ax(2.2 * (f - 8))) for f, s in size])
    b = fxb('hoops', WC)
    m.add(merge([hoop(.72, .075, (STAR_D, STAR, WHITE, STAR_L, STAR), (.2, .85, .95, .9, .3), 72, .02).aim(WC, N0, -upv),
                 *[g for i in range(10) for g in [ball((.034, .034, .02), 14, 8).aim(WC + (side * math.cos(i * math.pi / 5) + upv * math.sin(i * math.pi / 5)) * .80, N0, -upv).paint(TEAL_L if i % 2 else CREAM, 1).use('fx')]]]), b)
    play(K, b, *[(f, s, ax(-1.6 * (f - 8))) for f, s in size])
    b = fxb('veil', WC)
    t = np.linspace(0, 2 * np.pi, 56, endpoint=False)
    rs = np.array([.02, .25, .45, .60, .66])
    m.add(strip([[WC + (side * math.cos(a) + upv * math.sin(a)) * r + N0 * .10 * (1 - (r / .66) ** 2) - N0 * .03 for r in rs] for a in t], (STAR_L, STAR_L, STAR_L, STAR, STAR), (.05, .10, .18, .30, .42), True), b)
    play(K, b, *[(f, s * .99) for f, s in size])
    # three blows glance off: a streak comes in, a longer one leaves to the side, a gleam and rings mark the spot
    for i, (f0, sg) in enumerate(BLOWS):
        p = WC + N0 * .08 + side * .18 * sg + upv * (.05 if sg else .10)
        src = V(-.35 * sg, -1.0, .55)
        dst = V(sg * 1.0, .25, .55) if sg else V(0, .15, 1.25)
        b = fxb(f'in{i}', p)
        m.add(tongue([p, p + src * .45, p + src * 1.25], [0, .050, 0], WHITE, TEAL_L, 1, .3, flat=.8), b)
        play(K, b, (f0 - 4, 0, (0, 0, 0), tuple(src * 1.3)), (f0 - 2, 1, (0, 0, 0), tuple(src * .55)), (f0, .8), (f0 + 2, 0))
        b = fxb(f'out{i}', p)
        d = unit(dst)
        m.add(merge([tongue([p + d * .1, p + d * .55 + V(0, 0, .04), p + d * 1.15], [0, .055, 0], TEAL_L, WHITE, .5, 1, flat=.8),
                     tongue([p + d * .1 + upv * .06, p + d * .4 + upv * .15, p + d * .75 + upv * .26], [0, .032, 0], STAR, WHITE, .5, 1, flat=.8),
                     tongue([p + d * .1 - upv * .06, p + d * .4 - upv * .13, p + d * .70 - upv * .22], [0, .032, 0], STAR, WHITE, .5, 1, flat=.8)]), b)
        play(K, b, (f0, 0), (f0 + 2, .85, (0, 0, 0), tuple(d * .05)), (f0 + 5, 1.1, (0, 0, 0), tuple(d * .45)), (f0 + 8, 0, (0, 0, 0), tuple(d * .95)))
        b = fxb(f'gleam{i}', p)
        g = []
        for j in range(4):
            a = math.pi / 2 * j + math.pi / 4 * (i % 2)
            q = side * math.cos(a) + upv * math.sin(a)
            g.append(tongue([p - q * .02, p + q * .09, p + q * (.42 if j % 2 == 0 else .30)], [.0, .055, 0], WHITE, STAR_L, 1, .9, flat=1))
        g.append(ball(.095, 18, 12).paint(WHITE, 1).move(*p).use('fx'))
        m.add(merge(g), b)
        play(K, b, (f0 - 1, 0), (f0 + 1, 1.1, ax(0)), (f0 + 4, .9, ax(18)), (f0 + 7, 0, ax(40)))
        shock(K, f'hit{i}r', p, N0, f0, f0 + 8, .15, .75 + .2 * (i == 2), .12, .05, (STAR, STAR_L, WHITE, WHITE, STAR_L), (0, .8, 1, 1, .4), .02, 48)
    # his feet dig in
    for i, (x, y) in enumerate(((.33, .10), (-.33, .28), (.18, .24), (-.18, .40))):
        at = V(x, y, .055)
        b = fxb(f'dig{i}', at)
        m.add(puff(at, .10, DUST, DUST_L, 6, .8, i), b)
        v = V(np.sign(x) * .10, .12, .05)
        play(K, b, (37, 0), (39, .8, (0, 0, 10), tuple(v * .5)), (43, 1.2, (0, 0, 20), tuple(v)), (47, .7, (0, 0, 30), tuple(v * 1.3)), (50, 0, (0, 0, 40), tuple(v * 1.4)))
    return K


make('defend', DEF, D, fx=defend_fx, turns=1, guard=(10, 46))

# ================================================================ summon: a boulder that turns out to be alive

SUM, STOMP = 60, 35
STILL = dict(hips=(0, .06, -.19, 26, 0, 0), chest=(12, 0, 0), head=(56, 0, 0), al=(46, 8, 24), ar=(46, 8, 24), bl=(-70, 0, 0), br=(-70, 0, 0), lid=(70,), tail=(0, 0),
             fl=(.27, -.04, 0, 18, 0, 0), fr=(-.27, .06, 0, -20, 0, 0))
S = {
    0: STILL, 11: STILL,
    17: dict(STILL, hips=(0, .06, -.16, 22, 0, 0), head=(38, 0, 0), lid=(6,)),
    26: dict(hips=(.03, .05, .0, -7, 0, 0), chest=(-8, 0, 0), head=(-24, 0, 6), al=(-20, -34, 0), ar=(-20, -34, 0), bl=(-20, 0, 0), br=(-20, 0, 0), fr=(-.25, -.12, .20, -16, 16, 0), lid=(0,)),
    STOMP: dict(hips=(0, -.02, -.16, 16, 0, 0), chest=(10, 0, 0), head=(16, 0, 0), al=(34, -30, 10), ar=(34, -30, 10), fr=(-.25, -.08, 0, -16, 0, 0), lid=(14,)),
    42: dict(hips=(0, -.02, -.15, 15, 0, 0), chest=(10, 0, 0), head=(10, 0, -4), al=(34, -28, 10), ar=(34, -28, 10), fr=(-.25, -.08, 0, -16, 0, 0), lid=(16,)),
    52: dict(hips=(0, .01, -.05, 6, 0, 0), chest=(1, 0, 0), head=(-14, 0, 2), fr=(-.24, -.03, .03, -14, 0, 0), lid=(4,)),
}


def summon_fx(B):
    K = {}
    replay(K, 'ground', STOMP - HIT - 1, (0, 3.05, 0), .8)
    replay(K, 'cloud', STOMP - HIT, (0, 3.0, 0), .9)
    return K


make('summon', SUM, S, fx=summon_fx, turns=1)

if __name__ == '__main__':
    m.finish(ao=.22, card=dict(clip='attack', frame=12, yaw=33, pitch=17, zoom=1.22, shift=(-.065, -.045)))
