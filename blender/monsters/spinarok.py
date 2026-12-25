"""Spinarok, Tide Tyrant: a towering river dinosaur with a sail as high as he is, painted like a storm at sunset.

Order: tools, skeleton, the body as one distance field, paint, jaws, eyes, sail, claws, gear, motion, attack, defend.
The sail has its own coordinates: u from the neck to the tail, v from the back to the rim (`sail_uv` finds them for a point).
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
SIZE = 1.0                                                    # `grow` sets it: everything is designed at 1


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
                    c = np.clip(PAINT[i](got[0][part] / SIZE, unit(got[1][part])) * base, 0, 1)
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


def grow(k):
    """The finished monster, bones, clips and effects, k times as large as it was designed."""
    global SIZE
    SIZE = k
    for b, (h, t, p) in list(m.bones.items()):
        m.bones[b] = (h * k, t * k, p)
    for g in m.parts:
        g.v = g.v * k
    for pose in [m._stance] + [q for c in m.clips.values() for q in c['keys'].values()]:
        for key in pose.values():
            if 'loc' in key:
                key['loc'] = tuple(k * x for x in key['loc'])


# ================================================================ tools: effects

UPRIGHT = set()                                               # effect bones that stand upright: their scale is given as (x, y, z)


def fxb(name, head, parent='root'):
    head = np.asarray(head, float)
    m.bone('fx_' + name, head, head + V(0, 0, .25), parent)
    UPRIGHT.add('fx_' + name)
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
        if not np.isscalar(sc) and bone in UPRIGHT:
            sc = (sc[0], sc[2], sc[1])                            # the kit counts y along the bone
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


def tongue(pts, r, c0, c1, a0=.75, a1=.95, sides=8, res=3, flat=.55, up=(0, 0, 1)):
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


# ================================================================ tools: things the bigger dinosaurs share

class Line:
    """A smooth line through the body, in the plane x = 0: how far along it a point lies, and at what angle round it."""

    def __init__(s, pts, res=8):
        s.P = spline(pts, res)
        s.D = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))])

    def __call__(s, p):
        """-> place along the line in metres, angle in degrees (0 = belly side, 180 = back), distance"""
        q = p[:, 1:]
        best, at, sd = np.full(len(p), 9e9), np.zeros(len(p)), np.zeros(len(p))
        for i in range(len(s.P) - 1):
            a, ab = s.P[i, 1:], s.P[i + 1, 1:] - s.P[i, 1:]
            t = np.clip((q - a) @ ab / (ab @ ab), 0, 1)
            r = q - a - t[:, None] * ab
            d = (r ** 2).sum(1)
            side = (ab[0] * r[:, 1] - ab[1] * r[:, 0]) / np.linalg.norm(ab)
            k = d < best
            at, sd = np.where(k, s.D[i] + t * (s.D[i + 1] - s.D[i]), at), np.where(k, side, sd)
            best = np.minimum(best, d)
        return at, np.degrees(np.arctan2(np.abs(p[:, 0]), sd)), np.sqrt(best + p[:, 0] ** 2)


def seg(p, a, b):
    """-> distance to a straight line from a to b, place along it 0..1"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1), t


def lid(c, look, r, cut, slant, t=.011, n=28, k=12, side=(1, 0, 0)):
    """Upper eyelid: a smooth shell over the ball. cut: height of its edge in degrees, slant: how much lower towards the nose."""
    look = unit(look)
    sx = unit(np.asarray(side, float) - look * (np.asarray(side, float) @ look))
    up = np.cross(sx, look)
    up = up if up[2] > 0 else -up
    P = np.zeros((2, k, n, 3))
    for a, rad_ in enumerate((r + .002, r + .002 + t)):
        for b, j in enumerate(np.linspace(0, 1, k)):
            for d, az in enumerate(np.radians(np.linspace(-108, 108, n))):
                lo = cut + slant * math.sin(az)
                el = math.radians(lo + (88 - lo) * j)
                P[a, b, d] = c + rad_ * (math.cos(el) * (look * math.cos(az) + sx * math.sin(az)) + up * math.sin(el))
    lane = np.concatenate([P[0, ::-1], P[1]], 0)
    q = lane.reshape(-1, 3)
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(lane) - 1) for j in range(n - 1)]
    g = Geo(q, f, sharp=70)
    i = len(q) - n // 2
    if g.normals()[i] @ (q[i] - c) < 0:
        g.f = [x[::-1] for x in g.f]
    return g


def band(a, b, at, r, h, cols, squash=1.0, n=40, sides=10, lift=.0):
    """A smooth ring round the limb a-b: at 0..1 along it, inner radius r, height h, cols from the lower to the upper edge."""
    d = unit(np.asarray(b, float) - a)
    d = d if d[2] > 0 else -d
    sec = [(h * .42 * math.cos(q) + h * .2 + lift, h * .5 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, sides, endpoint=False)]
    g = ring(r, h, n, sides, section=sec, sharp=180)
    g.grad(cols[0], cols[1], 'z')
    g.v[:, 1] *= squash
    return g.aim(np.asarray(a, float) + (np.asarray(b, float) - a) * at, d).surface('smooth')


def fin(lead, trail, th, nu=20, nv=28, side=(1, 0, 0), hem=.35):
    """A clean blade between its leading and trailing edge (points from root to tip), th thick at the root."""
    L_, T_ = (spline(np.asarray(q, float), 24) for q in (lead, trail))

    def even(c):
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        q = np.linspace(0, 1, nv) * d[-1]
        return np.stack([np.interp(q, d, c[:, j]) for j in range(3)], 1)
    L_, T_, side = even(L_), even(T_), unit(side)
    s = (1 - np.cos(np.linspace(0, np.pi, nu))) / 2
    pr = np.sin(np.pi * s) ** .5 * (.75 + .25 * np.cos(np.pi * s))
    rings = []
    for i in range(nv):
        v = i / (nv - 1)
        t = th * (1 - v ** 1.6 * (1 - hem)) * pr * min(1, np.linalg.norm(T_[i] - L_[i]) / (3.2 * th) + .02)
        c = L_[i] + np.outer(s, T_[i] - L_[i])
        rings.append(np.vstack([c + np.outer(t, side), (c - np.outer(t, side))[-2:0:-1]]))
    return forge._stitch(rings, True, 180)

# ================================================================ Spinarok

NIGHT, BLUE_D, BLUE, BLUE_L, SKY = '#2a120a', '#5c2d16', '#8d4f2a', '#b8733e', '#e9c594'   # chestnut hide, night to sand
TIDE_D, TIDE, TIDE_L, SAND = '#0f3f9e', '#1c67d2', '#54b0f4', '#f2d5a2'                 # the blue is kept for the sail
WHITE, PEARL, PEARL_D = '#ffffff', '#fbeccb', '#dcb987'
ORANGE, ORANGE_L, ORANGE_D = '#ff7a1a', '#ffb13d', '#d9480f'
GOLD_D, GOLD, GOLD_L, HORN_D, HORN, HORN_L = '#a85f14', '#f0a92c', '#ffe08a', '#a8764a', '#ecd6a8', '#fff7e0'

m = Painted('spinarok', 'Spinarok, Tide Tyrant', deck='Dino', role='ace', attribute='WATER', type='Dinosaur', level=8, atk=3100, defense=1900,
            accent='#ff9a3a', range='melee', reach=5.1,
            lore='When his sail stands above the flood, the river halts to learn which way it is to run. '
                 'Seven kingdoms were built upon his banks, and he remembers each of them by its taste.')

HIP, KNEE, ANK = V(.33, .42, 1.46), V(.47, -.10, .94), V(.47, .36, .40)
FT = V(ANK[0], .22, 0)
SH, ELB, WR = V(.40, -.44, 1.86), V(.70, -.30, 1.54), V(.80, -.70, 1.34)
TAIL = [V(0, .92, 1.50), V(0, 1.36, 1.36), V(0, 1.80, 1.26), V(0, 2.22, 1.24), V(0, 2.62, 1.32)]
SPINE = [(0, 2.62, 1.32), (0, 2.22, 1.24), (0, 1.80, 1.26), (0, 1.36, 1.36), (0, .92, 1.50), (0, .45, 1.58), (0, .02, 1.72), (0, -.36, 1.94), (0, -.62, 2.20), (0, -.80, 2.48), (0, -.96, 2.72), (0, -1.2, 2.78), (0, -2.1, 2.58)]
HC = V(0, -1.03, 2.80)

m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hips', (0, .52, 1.55), (0, .10, 1.68), 'root')
m.bone('chest', (0, .10, 1.68), (0, -.40, 1.96), 'hips')
m.bone('neck1', (0, -.40, 1.96), (0, -.65, 2.24), 'chest')
m.bone('neck2', (0, -.65, 2.24), (0, -.88, 2.62), 'neck1')
m.bone('head', (0, -.88, 2.62), (0, -1.30, 2.84), 'neck2')
m.bone('jaw', (0, -.98, 2.68), (0, -1.70, 2.55), 'head')
m.bone('arm1.L', SH, ELB, 'chest')
m.bone('arm2.L', ELB, WR, 'arm1.L')
m.bone('hand.L', WR, WR + V(.02, -.18, -.10), 'arm2.L')
m.bone('leg1.L', HIP, KNEE, 'hips')
m.bone('leg2.L', KNEE, ANK, 'leg1.L')
m.bone('foot.L', ANK, FT + V(0, -.20, .08), 'leg2.L')
tail = m.chain('tail', TAIL, 'hips')
EYE = V(.148, -1.165, 2.872)
LOOK = unit(V(.86, -.48, .14))
m.bone('lid.L', EYE, EYE + LOOK * .1, 'head')
SB = (('sail1', .20, 'chest'), ('sail2', .52, 'hips'), ('sail3', .82, 'hips'))

# ---- the sail: feet of its ribs along the back, and the rim
BASE = spline([V(0, -.52, 2.14), V(0, -.20, 1.98), V(0, .20, 1.80), V(0, .60, 1.69), V(0, 1.00, 1.58), V(0, 1.38, 1.44)], 40)
RIM = spline([V(0, -.66, 2.42), V(0, -.52, 2.98), V(0, -.16, 3.46), V(0, .32, 3.70), V(0, .84, 3.56), V(0, 1.28, 3.02), V(0, 1.52, 2.28), V(0, 1.56, 1.62)], 40)
NR = 10


def even(c, n=600):
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    q = np.linspace(0, 1, n) * d[-1]
    return np.stack([np.interp(q, d, c[:, j]) for j in range(3)], 1)


BASE, RIM = even(BASE), even(RIM)
on = lambda c, u: np.stack([np.interp(u, np.linspace(0, 1, 600), c[:, j]) for j in range(3)], -1)
wave_ = lambda u: 1 - .042 * np.sin(np.pi * np.asarray(u) * NR) ** 2          # the rim dips between the ribs


def sail_at(u, v):
    b, r = on(BASE, u), on(RIM, u)
    return b + (r - b) * (np.asarray(v) * wave_(u))[..., None]


def sail_uv(p):
    lo, hi = np.zeros(len(p)), np.ones(len(p))
    for _ in range(18):
        u = (lo + hi) / 2
        b, r = on(BASE, u), on(RIM, u)
        s = (r - b)[:, 2] * (p - b)[:, 1] - (r - b)[:, 1] * (p - b)[:, 2]
        lo, hi = np.where(s > 0, u, lo), np.where(s > 0, hi, u)
    b, r = on(BASE, u), on(RIM, u)
    return u, ((p - b) * (r - b)).sum(1) / ((r - b) ** 2).sum(1) / wave_(u)


for n_, u_, par in SB:
    m.bone(n_, on(BASE, u_), sail_at(np.array([u_]), np.array([.9]))[0], par)
m.mirror_bones()

TOES = ((-.16, -.36), (.02, -.44), (.20, -.33))
FINGER = [V(-.105, -.150, -.075), V(-.005, -.185, -.100), V(.095, -.150, -.095)]
AXIS = Line(SPINE)
ZL = spline([(0, .98, 2.690), (0, 1.15, 2.672), (0, 1.40, 2.632), (0, 1.62, 2.585), (0, 1.78, 2.578), (0, 1.92, 2.540), (0, 2.12, 2.520)], 12)
zlip = lambda y: np.interp(-y, ZL[:, 1], ZL[:, 2])


def field(p):
    """The whole skin but the lower jaw. Mirror symmetric."""
    p = np.array(p, float)
    p[:, 0] = np.abs(p[:, 0])
    d = pipe(p, [V(0, .95, 1.48), V(0, .55, 1.50), V(0, .10, 1.60), V(0, -.30, 1.84), V(0, -.58, 2.14), V(0, -.76, 2.42), V(0, -.90, 2.64)],
             [.27, .40, .475, .42, .285, .215, .195])
    d = smin(d, ell(p, V(0, -.42, 1.76), V(.34, .28, .34)), .18)                                 # breast
    d = smin(d, ell(p, V(.27, -.22, 1.97), V(.24, .32, .26)), .14)                               # shoulders
    d = smin(d, pipe(p, [V(0, .75, 1.52)] + TAIL, [.32, .275, .205, .148, .100, .058]), .16)
    d = smin(d, pipe(p, [HIP + V(-.06, .06, .06), HIP + V(.05, -.10, -.10), (HIP + KNEE) / 2 + V(.02, -.04, 0), KNEE, KNEE + V(0, .17, -.18), ANK, FT + V(0, .06, .16)],
                         [.31, .345, .285, .185, .165, .108, .110]), .11)
    d = smin(d, pipe(p, [FT + V(0, .06, .15), FT + V(0, -.06, .115)], [.120, .115]), .05)
    for x, y in TOES:
        d = smin(d, pipe(p, [FT + V(x * .3, y * .25, .115), FT + V(x * .7, y * .65, .100), FT + V(x, y, .074)], [.100, .085, .068]), .035)
    d = smin(d, pipe(p, [SH + V(-.12, .04, .02), SH, (SH + ELB) / 2, ELB, ELB * .62 + WR * .38 + V(.015, 0, .02), WR], [.20, .195, .165, .125, .152, .098]), .10)
    d = smin(d, ell(p, WR + V(0, -.05, -.03), V(.105, .110, .085)), .05)
    for q in FINGER:
        d = smin(d, pipe(p, [WR + V(q[0] * .5, -.05, -.03), WR + q * .72 + V(0, 0, .015), WR + q], [.060, .056, .046]), .02)
    # head: skull, long snout with a round tip, cut flat along the lip
    h = ell(p, HC, V(.195, .280, .185))
    h = smin(h, pipe(p, [V(0, -1.10, 2.775), V(0, -1.35, 2.735), V(0, -1.62, 2.675), V(0, -1.82, 2.635), V(0, -2.00, 2.600)], [.165, .128, .102, .092, .100], squash=(0, .88)), .07)
    h = smin(h, ell(p, V(.115, -1.02, 2.71), V(.10, .15, .10)), .05)                             # cheeks
    h = smax(h, -(np.linalg.norm(p - EYE, axis=1) - .080), .02)
    h = smin(h, pipe(p, [V(.058, -1.50, 2.795), V(.105, -1.34, 2.860), V(.158, -1.20, 2.945), V(.168, -1.05, 2.950), V(.135, -.90, 2.900)], [.022, .036, .044, .040, .022]), .03)
    h = smax(h, -ell(p, V(.062, -1.885, 2.695), V(.020, .040, .018)), .014)                      # nostrils
    h = np.where(p[:, 1] < -.95, smax(h, np.where(p[:, 1] < -.95, zlip(p[:, 1]) - p[:, 2], -1), .014), h)
    return smax(smin(d, h, .07), .006 - p[:, 2], .015)


def jawbone(p):
    d = pipe(p, [V(0, -.90, 2.640), V(0, -1.12, 2.600), V(0, -1.40, 2.555), V(0, -1.70, 2.505), V(0, -1.94, 2.480)], [.130, .118, .092, .076, .084], squash=(0, .90))
    return smax(d, p[:, 2] - (zlip(np.minimum(p[:, 1], -.98)) - .014), .014)


def limbs(p):
    q = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    leg = np.minimum(seg(q, HIP + V(.03, 0, 0), KNEE)[0] - .32, seg(q, KNEE, ANK)[0] - .20)
    arm = np.minimum(seg(q, SH, ELB)[0] - .19, seg(q, ELB, WR)[0] - .20)
    return q, leg, arm


def stripe(k, across, wide):
    """Tapering stripes: k runs across them (one a unit), across 0..1 from the thick end to the point. -> signed depth"""
    fr = np.abs(k - np.floor(k) - .5)
    return wide * np.sqrt(np.clip(1 - across, 0, 1)) * (1 - .25 * across) - fr


def skin(p, n):
    q, leg, arm = limbs(p)
    x, y, z = q.T
    s, a, _ = AXIS(p)
    L_ = AXIS.D[-1]
    c = ramp(z, (.0, NIGHT), (.9, BLUE_D), (1.7, BLUE), (2.8, BLUE))
    c = over(c, BLUE_L, smoothstep(n[:, 2], .3, 1) * .40)
    free = edge(np.minimum(leg, arm), .006)
    # stripes run down from the back: white rim, orange heart, points towards the belly
    st = stripe(s / .335, np.clip((180 - a) / 88, 0, 1) ** 1.3, .27) * .335
    zone = free * (s > .82) * (s < 3.45) * (a > 90)
    c = over(c, NIGHT, edge(st + .030, .004) * zone)
    c = over(c, SAND, edge(st + .008, .004) * zone)
    c = over(c, ramp(a, (100, BLUE_D), (170, NIGHT)), edge(st - .018, .004) * zone)
    # pearl belly from the chin to the tail
    lim = np.interp(s, [0, .5, 1.1, 1.7, 2.1, 2.5, 2.9, 3.2, 3.5, 3.8, 4.4], [70, 66, 60, 50, 43, 42, 50, 64, 78, 84, 84])
    b = edge((lim - a) * .006, .005) * edge(np.minimum(leg, arm) + .01, .006) * (1 - smoothstep(-y, 1.0, 1.1))
    rim = edge((lim + 7 - a) * .006, .005) * free * (z < 2.02)
    c = over(c, NIGHT, rim)
    c = over(c, ramp(z, (1.1, PEARL_D), (1.6, PEARL), (2.6, WHITE)), b)
    k = np.abs(((s / .20) % 1) - .5) * .20                                    # broad belly plates, one quiet line between them
    c = over(c, PEARL_D, edge(.0075 - k, .003) * b * edge((lim - 9 - a) * .006, .005) * (s > 1.2) * (s < 3.4))
    # thighs and arms: two broad stripes each
    for a_, b_, at, w in ((HIP, KNEE, .30, .055), (HIP, KNEE, .62, .045), (SH, ELB, .55, .040)):
        dl, t = seg(q, a_ + V(0, 0, 0), b_)
        ax_ = unit(b_ - a_)
        al_ = (q - a_) @ ax_ / np.linalg.norm(b_ - a_)
        out = smoothstep((q - a_ - np.outer(al_ * np.linalg.norm(b_ - a_), ax_))[:, 0] / np.maximum(dl, .02), .0, .85)
        e = (w * out - np.abs(al_ - at) * np.linalg.norm(b_ - a_)) * (dl < .42)
        ok = (dl < .42) * (np.minimum(leg, 9) < .06 if a_ is HIP else arm < .06) * (z < 1.62 if a_ is HIP else 1) * (out > .02)
        c = over(c, SAND, edge(e, .004) * ok)
        c = over(c, NIGHT, edge(e - .018, .004) * ok)
    # dark socks and gloves with a white edge
    ft = edge(.40 - z + .10 * (y - .3), .005) * (x > .1)
    c = over(c, PEARL, edge(.435 - z + .10 * (y - .3), .005) * (x > .1))
    c = over(c, NIGHT, ft)
    gl = (q - ELB) @ unit(WR - ELB) - np.linalg.norm(WR - ELB) * .80
    c = over(c, PEARL, edge(gl + .035, .004) * (arm < .08) * (x > .5) * (y < -.35))
    c = over(c, NIGHT, edge(gl, .004) * (arm < .30) * (x > .5) * (y < -.35) * (z < 1.6))
    # face: a night mask through the eye, white lip, orange nose stripe
    e = np.linalg.norm(q - EYE, axis=1)
    hd = edge(-1.0 - y, .004)
    c = over(c, PEARL, hd * edge(zlip(y) + .050 - z, .003))
    msk = np.minimum(.050 + .06 * np.maximum(-1.165 - y, 0) - np.abs(z - 2.868 + .235 * (-1.165 - y)), np.minimum(-.86 - y, y + 1.98))
    c = over(c, NIGHT, edge(np.maximum(.090 - e, np.minimum(msk, x - .03 + .05 * smoothstep(-y, 1.5, 1.2))), .003) * (z > zlip(y) + .055))
    c = over(c, '#7d1626', edge(zlip(y) + .010 - z, .003) * (n[:, 2] < -.5) * (y < -1.02))                 # the roof of the mouth
    c = over(c, NIGHT, edge(1.28 - np.linalg.norm((q - V(.062, -1.885, 2.695)) / V(.020, .040, .018), axis=1), .08))
    return c


R0 = dict(hips=.40, chest=.42, neck1=.27, neck2=.20, head=.21, arm1=.17, arm2=.14, hand=.09, leg1=.30, leg2=.15, foot=.12, tail1=.26, tail2=.19, tail3=.14, tail4=.09)
g = nets(field, (steps(-1.02, 1.02, (-1.0, .034), (-.40, .039), (-.22, .0262), (.22, .0262), (.40, .039), (1.0, .034)),
                 steps(-2.14, 2.74, (-2.1, .026), (-1.0, .024), (-.75, .037), (2.7, .044)),
                 steps(-.05, 3.04, (0, .035), (.2, .040), (2.3, .041), (2.5, .0215), (3.0, .0215))))
weigh(g, R0, 3.8)
names, W = g.w[1], g.w[2]
hw = smoothstep(-g.v[:, 1] + .55 * (g.v[:, 2] - 2.7), .92, 1.05) * (np.abs(g.v[:, 0]) < .32) * (g.v[:, 2] > 2.3)
W = W * (1 - hw[:, None])
W[:, names.index('head')] += hw
for n_, sg in (('.L', 1), ('.R', -1)):
    i = names.index('leg1' + n_)                                             # the belly does not follow the legs
    k = W[:, i] * (1 - smoothstep(g.v[:, 0] * sg, .06, .32))
    W[:, i] -= k
    W[:, names.index('hips')] += k
g.w = ('custom', names, W)
print('  skin', sum(len(q) - 2 for q in g.f))
zone = np.argmax(W, axis=1) + 40 * ((g.v[:, 1] < -1.0) & (np.abs(g.v[:, 2] - zlip(g.v[:, 1])) < .012))
m.add(painted(g, skin, zone))


def low(p, n):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    c = ramp(z, (2.40, PEARL_D), (2.50, PEARL), (2.6, WHITE))
    c = over(c, BLUE, edge(z - zlip(y) + .075 - .05 * smoothstep(-y, 1.4, 1.9), .003) * edge(y + 1.98, .003))
    c = over(c, PEARL, edge(z - zlip(y) + .040, .003))
    return over(c, '#7d1626', edge(z - zlip(y) + .022, .002) * (n[:, 2] > .55))


g = nets(jawbone, (steps(-.15, .15, (0, .019)), steps(-2.06, -.76, (0, .026)), steps(2.36, 2.74, (0, .018))))
g.w = ('rigid', ['jaw'], 0)
m.add(painted(g, low, (g.v[:, 2] > zlip(g.v[:, 1]) - .022).astype(float)), 'jaw')
g = tube([(0, -1.04, 2.61), (0, -1.30, 2.60), (0, -1.55, 2.560), (0, -1.76, 2.530)], [(.05, .03), (.058, .034), (.05, .028), (.022, .012)], 18, 5, sharp=180).paint('#e0526a')
m.add(g.surface('smooth'), 'jaw')


def tooth(o, d, r, ln):
    """A smooth cone, a little curved."""
    d = unit(d)
    back = V(0, 1, 0)
    g = tube([o - d * .018, o + d * ln * .35, o + d * ln * .75 + back * ln * .06, o + d * ln + back * ln * .17], [r, r * .92, r * .56, r * .28], 9, 2, sharp=180)
    return g.grad(HORN, WHITE, d).use('bone').surface('smooth')


ups, lows = [], []
for sg in (1, -1):
    for i, y in enumerate((-1.23, -1.35, -1.47, -1.59, -1.72, -1.90, -2.015)):
        w = float(np.interp(-y, [1.1, 1.35, 1.62, 1.82, 1.95, 2.03, 2.07], [.120, .098, .076, .067, .066, .045, .02]))
        ups.append(tooth(V(sg * w, y, zlip(y) + .010), V(sg * .16, -.05, -1), .021 + .004 * (i in (1, 2, 5)), .075 + .030 * (i in (1, 2, 5))))
    for i, y in enumerate((-1.29, -1.41, -1.53, -1.655, -1.82, -1.95)):
        w = float(np.interp(-y, [1.1, 1.4, 1.7, 1.94, 2.01], [.088, .068, .054, .052, .03]))
        lows.append(tooth(V(sg * w, y, zlip(y) - .028), V(sg * .14, -.05, 1), .018 + .004 * (i >= 4), .062 + .024 * (i >= 4)))
m.add(merge(ups), 'head')
m.add(merge(lows), 'jaw')

# ================================================================ eyes, and a low crest before them

R = .066


def iris(p, n):
    s = np.where(p[:, 0] > 0, 1, -1)[:, None] * V(1, 0, 0) + V(0, 1, 1)
    q = unit(p * s - EYE)
    f = unit(LOOK + V(0, -.25, .02))
    a = np.degrees(np.arccos(np.clip(q @ f, -1, 1)))
    c = ramp(a, (0, '#fff27a'), (28, '#ffc21f'), (54, '#ff6d12'))
    c = over(c, '#1b0a24', edge(a - 56, 1.5))
    side = np.abs(q @ unit(np.cross(f, (0, 0, 1))))                          # upright pupil
    up = np.abs(q[:, 2] - f[2])
    return over(c, '#1b0a24', edge(1 - np.hypot(side / .15, up / .52), .06))


m.add(painted(ball(R, 26, 16).move(*EYE).use('gem', 180), iris), 'head', mirror=True)
m.add(ball(.013, 12, 8).paint('#ffffff').move(*(EYE + unit(LOOK + V(.05, -.40, .40)) * (R + .001))).use('glow:#ffffff'), 'head', mirror=True)
g = lid(EYE, LOOK, R, 17, -15, .012, 24, 8, side=(0, 1, 0)).paint(BLUE).tint(NIGHT, lambda v, n: smoothstep(v[:, 2], EYE[2] + .038, EYE[2] + .018))
m.add(g.surface('smooth'), 'lid.L', mirror=True)
g = fin([(0, -1.60, 2.735), (0, -1.50, 2.90), (0, -1.32, 3.02), (0, -1.10, 3.07)], [(0, -1.06, 2.90), (0, -1.03, 2.95), (0, -1.035, 3.01), (0, -1.09, 3.068)], .034, 18, 16)


def crest(p, n):
    d, t = seg(p * V(0, 1, 1), V(0, -1.60, 2.735), V(0, -1.10, 3.07))
    c = ramp(p[:, 2], (2.75, ORANGE_D), (2.95, ORANGE), (3.06, ORANGE_L))
    r = np.min([seg(p * V(0, 1, 1), a, b)[0] for a, b in zip(CR[:-1], CR[1:])], 0)
    return over(c, PEARL, edge(.030 - r, .003))


CR = spline([(0, -1.60, 2.735), (0, -1.50, 2.90), (0, -1.32, 3.02), (0, -1.10, 3.07)], 6)
m.add(painted(g, crest, (g.v[:, 0] > 0).astype(float)), 'head')

# ================================================================ the sail


def sailskin(p, n):
    u, v = sail_uv(p * V(0, 1, 1))
    k = u * NR
    c = ramp(v, (.0, BLUE), (.35, BLUE_D), (.75, NIGHT), (1, NIGHT))
    # one flame in every second pair of panels, from the rim down to the back
    for off, reach_, wide in ((.0, .16, .42), (1.0, .55, .26)):
        kk = (k + 1.0 + off) / 2
        fr = np.abs(kk - np.floor(kk) - .5) * 2                               # 0 at the middle of the flame, in panels
        t = (v - reach_) / (1 - reach_)
        d = (np.where(t > 0, wide * 1.55 * np.abs(t) ** .75, t * 3) - fr) * .20
        ok = 1.0
        c = over(c, WHITE, edge(d + .012, .004) * ok)
        c = over(c, ramp(v, (.2, TIDE_L), (.6, TIDE), (1, TIDE_D)), edge(d - .012, .004) * ok)
    c = over(c, NIGHT, edge(v - .905, .004))                                  # a dark border, a white hem
    c = over(c, WHITE, edge(v - .955, .004))
    return over(c, BLUE, edge(.055 - v, .010))


NU, NV_ = 81, 18
uu, vv = np.linspace(0, 1, NU), 1 - (1 - np.linspace(0, 1, NV_)) ** 1.1
rows = []
for u in uu:
    p = sail_at(np.full(NV_, u), vv * 1.0)
    p = np.vstack([p[0] + (p[0] - p[1]) * 1.6 + V(0, 0, -.03), p])
    vv2 = np.concatenate([[-.06], vv])
    rib = .5 + .5 * math.cos(2 * math.pi * u * NR)
    endw = min(1, min(u, 1 - u) / .03 + .25)
    t = (.020 + .030 * (1 - vv2.clip(0, 1)) ** 1.5 + .017 * rib ** 2 * (1 - vv2.clip(0, 1) * .55)) * endw * np.sqrt(np.clip(1 - vv2.clip(0, 1) ** 9, .06, 1))
    rows.append(np.vstack([p + np.outer(t, (1, 0, 0)), [p[-1] + unit(p[-1] - p[-2]) * .012], (p - np.outer(t, (1, 0, 0)))[::-1]]))
k = len(rows[0])
g = Geo(np.array(rows).reshape(-1, 3), [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(NU - 1) for j in range(k - 1)]
        + [tuple(range(k)), tuple(range((NU - 1) * k, NU * k))[::-1]], sharp=180)
if (g.normals()[k * 40 + 8] @ V(1, 0, 0)) < 0:
    g.f = [q[::-1] for q in g.f]


def sail_w(u, v):
    """The foot follows the back, the rest its own three bones."""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    w = np.stack([np.interp(u, [q[1] for q in SB], np.eye(3)[i]) for i in range(3)], 1)
    k = smoothstep(v, .0, .22)[:, None]
    h = smoothstep(u, .22, .42)[:, None]
    return np.hstack([(1 - k) * (1 - h), (1 - k) * h, w * k])


SN = ['chest', 'hips', 'sail1', 'sail2', 'sail3']
vs = np.concatenate([[0], vv, [1], vv[::-1], [0]])
g.w = ('custom', SN, np.vstack([sail_w(np.full(k, u), vs) for u in uu]))
W4 = g.w[2]
W4 = np.where(W4 >= np.sort(W4, axis=1)[:, -4:-3], W4, 0)
g.w = ('custom', SN, W4 / W4.sum(1, keepdims=True))
m.add(painted(g, sailskin, np.tile((np.arange(k) > NV_ + 1).astype(float), NU)))

# a low fin along the end of the tail
g = fin([(0, 1.72, 1.36), (0, 1.90, 1.60), (0, 2.20, 1.76), (0, 2.55, 1.84), (0, 2.96, 1.84)], [(0, 2.62, 1.30), (0, 2.64, 1.40), (0, 2.70, 1.53), (0, 2.80, 1.68), (0, 2.955, 1.835)], .040, 18, 22)
TF = spline([(0, 1.72, 1.36), (0, 1.90, 1.60), (0, 2.20, 1.76), (0, 2.55, 1.84), (0, 2.96, 1.84)], 6)


def tailfin(p, n):
    r = np.min([seg(p * V(0, 1, 1), a, b)[0] for a, b in zip(TF[:-1], TF[1:])], 0)
    c = ramp(p[:, 2], (1.3, BLUE), (1.7, BLUE_D))
    c = over(c, SAND, edge(.150 - r, .004))
    c = over(c, BLUE_D, edge(.128 - r, .004))
    c = over(c, NIGHT, edge(.062 - r, .004))
    return over(c, SAND, edge(.030 - r, .004))


g.skin(['tail3', 'tail4'], 3)
m.add(painted(g, tailfin, (g.v[:, 0] > 0).astype(float)))

# ================================================================ claws


def claw(o, d, r, ln, bone, hook=.45):
    d = unit(d)
    dn = V(0, 0, -1)
    g = tube([o - d * .02, o + d * ln * .35 + dn * ln * .02 * hook, o + d * ln * .72 + dn * ln * .30 * hook, o + d * ln * .95 + dn * ln * .85 * hook], [r, r * .93, r * .62, r * .27], 12, 4, sharp=180)
    m.add(g.grad(HORN_D, HORN_L, unit(d + dn * hook)).use('bone').surface('smooth'), bone, mirror=True)


for x, y in TOES:
    claw(FT + V(x, y, .076), V(x * .45, y, 0), .058, .17, 'foot.L', .35)
for i, q in enumerate(FINGER):
    claw(WR + q, q + V(0, -.03, .035), .041 + .006 * (i == 0), .20 + .05 * (i == 0), 'hand.L', .80)

# ================================================================ gear: gold bands, a collar of horn plates with one gem

for bone, a, b, at, r, h in (('arm2.L', ELB, WR, .54, .148, .050), ('arm2.L', ELB, WR, .68, .134, .050), ('leg2.L', KNEE, ANK, .80, .125, .056), ('leg2.L', KNEE, ANK, .93, .112, .056)):
    m.add(band(a, b, at, r, h, (GOLD_D, GOLD_L), n=34, sides=8).use('metal'), bone, mirror=True)
for bone, i, at, r in (('tail3', 2, .10, .150), ('tail3', 2, .27, .142)):
    m.add(band(TAIL[i], TAIL[i + 1], at, r, .055, (GOLD_D, GOLD_L), n=36, sides=8).use('metal'), bone)

CA, CB = V(0, -.60, 2.16), V(0, -.44, 1.98)
ax = unit(CB - CA)


def hoop_on(u, n, off=0.0):
    """Even points round the neck: point, outward normal."""
    P, N_ = [], []
    c = CA + (CB - CA) * u
    f = unit(np.cross(ax, V(1, 0, 0)))
    for i in range(n):
        a = 2 * math.pi * (i + off) / n
        p_, no = cast(field, c, V(1, 0, 0) * math.sin(a) + f * math.cos(a), .9)
        P.append(p_)
        N_.append(no)
    return np.array(P), np.array(N_)


P, N_ = hoop_on(0, 34)
g = tube(np.vstack([P + N_ * .012, (P + N_ * .012)[:1]]), (.044, .044), sides=12, res=2, cap='none', sharp=180) if False else None
Q = P + N_ * .010
T_ = unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0))
S_ = unit(np.cross(T_, N_))
ang = np.linspace(0, 2 * np.pi, 12, endpoint=False)
v = np.array([[Q[i] + N_[i] * .040 * math.cos(a) + S_[i] * .046 * math.sin(a) for a in ang] for i in range(34)]).reshape(-1, 3)
g = Geo(v, [(i * 12 + j, ((i + 1) % 34) * 12 + j, ((i + 1) % 34) * 12 + (j + 1) % 12, i * 12 + (j + 1) % 12) for i in range(34) for j in range(12)], sharp=180)
if (g.normals()[0] @ (g.v[0] - Q[0])) < 0:
    g.f = [q[::-1] for q in g.f]
g.grad(GOLD_D, GOLD_L, 'z')
m.add(g.use('metal').surface('smooth'), bones=['chest', 'neck1', 'neck2'], power=4)
gs = []
NP = 14
P, N_ = hoop_on(.12, NP)
P2, N2 = hoop_on(1.25, NP)
for i in range(NP):
    dn = unit(P2[i] + N2[i] * .02 - P[i])
    big = 1.18 if i == 0 else 1.0
    ln, w = .27 * big, .078 * big
    t = np.linspace(0, 1, 12)
    pts = [P[i] + N_[i] * .008 + dn * ln * x + N_[i] * (.022 * math.sin(math.pi * x) + .012 * x) for x in t]
    wd = w * np.array([.62, .80, .92, .99, 1.0, .97, .90, .79, .65, .48, .28, .04])
    g = tube(pts, np.stack([wd, np.minimum(wd, .030)], 1), 11, 1, sharp=180, up=N_[i])
    s = g._p0()[:, 2] / ln
    g.col[:, :3] = ramp(s, (0, HORN_D), (.35, HORN), (.75, HORN_L), (1, WHITE)) if i % 2 == 0 else ramp(s, (0, BLUE_D), (.4, BLUE), (.8, BLUE_L), (1, SKY))
    gs.append(g.use('bone'))
m.add(merge(gs).surface('smooth'), bones=['chest', 'neck1'], power=4)
c, no = P[0] + N_[0] * .055 + ax * .02, unit(N_[0] + V(0, 0, .15))
g = lathe([(0, .02), (.078, .02), (.098, .012), (.104, -.004), (.098, -.022), (0, -.022)], 32, 2, sharp=180).grad(GOLD_D, GOLD_L, 'z').aim(c, no)
m.add(g.use('metal').surface('smooth'), bones=['chest', 'neck1', 'neck2'], power=4)
g = ball((.070, .070, .040), 28, 14)
g.col[:, :3] = ramp(np.hypot(g.v[:, 0] - .02, g.v[:, 1] + .02) / .09, (0, '#d8fbff'), (.5, '#45d4ff'), (1, '#0f6fd6'))
m.add(g.aim(c + no * .018, no).use('gem', 180).surface('smooth'), bones=['chest', 'neck1', 'neck2'], power=4)

# ================================================================ motion

STANCE = dict(hips=(0, .02, -.07, -4, 0, 0), chest=(-5, 0, 0), neck=(-13, 0, 0), head=(1, 0, 0), jaw=(9,), lid=(0,), tail=(-2, 0), sail=(0, 0),
              al=(-6, -8, -8), ar=(-6, -8, -8), bl=(-16, 0, 0), br=(-16, 0, 0), hl=(4, 0, 0), hr=(4, 0, 0),
              fl=(.50, .06, 0, 10, 0, 0), fr=(-.50, .34, 0, -14, 0, 0))
SWING = [('tail1', .20, .66, 0, 4, 0, 'z', 0, 26), ('tail2', .17, .70, 0, 6, .7, 'z', 2, 30), ('tail3', .15, .72, 0, 8, 1.4, 'z', 4, 32), ('tail4', .14, .74, 0, 10, 2.1, 'z', 6, 34),
         ('sail1', .40, .52, 0, 1.0, .0, 'y', 0, 12), ('sail2', .34, .55, 0, 1.6, .6, 'y', 0, 14), ('sail3', .28, .58, 0, 2.4, 1.2, 'y', 0, 16)]
SWING = [(b, k, c, g_, r, ph, 'x' if b[0] in 'st' else ax_, lf, lm) for b, k, c, g_, r, ph, ax_, lf, lm in SWING]      # sideways ripple
LIDAX = unit(V(0, -1, 0) - LOOK * -LOOK[1])


def solve(c):
    B = Body()
    B.set('root')
    B.set('hips', quat(c['hips'][3:]), c['hips'][:3])
    B.set('chest', quat(c['chest']))
    H = quat(c['head'])
    N = B.R['chest'] @ quat(c['neck'])
    M_ = N.slerp(H, .5)
    B.aim('neck1', B.R['chest'].slerp(M_, .5))
    B.aim('neck2', M_.slerp(H, .35))
    B.aim('head', H)
    B.set('jaw', quat((c['jaw'][0], 0, 0)))
    for b in ('sail1', 'sail2', 'sail3'):
        B.set(b, quat((c['sail'][1], c['sail'][0], 0)))
    for q, sg, a, b, h, f in (('.L', 1, 'al', 'bl', 'hl', 'fl'), ('.R', -1, 'ar', 'br', 'hr', 'fr')):
        sx = lambda r: (r[0], sg * r[1], sg * r[2])
        B.set('arm1' + q, quat(sx(c[a])))
        B.set('arm2' + q, quat(sx(c[b])))
        B.set('hand' + q, quat(sx(c[h])))
        B.set('lid' + q, turn((LIDAX[0], sg * LIDAX[1], sg * LIDAX[2]), sg * c['lid'][0]))
        x, y, z, yaw, pitch, roll = c[f]
        F, Y = quat((pitch, roll, yaw)), quat((0, 0, yaw))
        o = V(0, ANK[1] - FT[1], ANK[2])                                      # the ankle from the middle of the foot
        piv = V(0, -.50 if pitch > 0 else .12, 0)
        t = V(x, y, z) + np.array(Y @ Vector(piv)) + np.array(F @ Vector(o - piv))
        kd = Y @ Vector((sg * .22, -1, 0))
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, t, np.array(kd), V(0, 1, 0))
        B.aim('foot' + q, F)
    for i in range(1, 5):
        B.set(f'tail{i}', quat((c['tail'][0], 0, c['tail'][1])))
    return B


IDLE = 90


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['hips'] = c['hips'] + V(.025 * s, 0, -.022 * u, .8 * u, 1.0 * s, 0)
    c['chest'] = c['chest'] + V(-1.8 * u, 0, 1.5 * s)
    c['neck'] = c['neck'] + V(2.2 * math.sin(2 * w - .6), 0, 2 * s)
    c['head'] = c['head'] + V(1.5 * math.sin(2 * w - 1), 0, 7 * math.sin(w - .4))
    c['jaw'] = c['jaw'] + 4 * u
    for k in ('al', 'ar'):
        c[k] = c[k] + V(4 * u, 2 * u, 0)
    for k in ('hl', 'hr'):
        c[k] = c[k] + V(7 * math.sin(2 * w - .8), 0, 0)
    c['lid'] = c['lid'] + 55 * max(0, 1 - abs(f - 60) / 4)
    return c


make('idle', IDLE, {}, breathe, loop=True)

# ================================================================ effects: water and storm light

FOAM, AQUA, SEA, ABYSS = '#f6ffff', '#7fe3f8', '#2c9fe8', '#1559b8'
SPARK, SPARK_L = '#ff9a2e', '#fff0b0'
ATT, HIT = 76, 40
TURN_ = (45, 72)
A = {
    7: dict(hips=(0, .10, -.12, -10, 0, 0), chest=(-8, 0, 0), neck=(-14, 0, 0), head=(-20, 0, 0), jaw=(6,), al=(20, -26, 10), ar=(20, -26, 10), hl=(-20, 0, 0), hr=(-20, 0, 0), sail=(0, 0)),
    12: dict(hips=(0, .10, -.10, -13, 0, 0), chest=(-10, 0, 0), neck=(-16, 0, 0), head=(-26, 0, 0), jaw=(34,), al=(26, -36, 14), ar=(26, -36, 14), hl=(-30, 0, 0), hr=(-30, 0, 0)),
    20: dict(hips=(0, .10, -.12, -12, 0, 0), chest=(-10, 0, 0), neck=(-15, 0, 0), head=(-24, 0, 0), jaw=(36,), al=(24, -34, 14), ar=(24, -34, 14)),
    27: dict(hips=(0, .24, -.34, 6, 0, 0), chest=(4, 0, 0), neck=(6, 0, 0), head=(12, 0, 0), jaw=(4,), al=(34, -10, 0), ar=(34, -10, 0), bl=(-40, 0, 0), br=(-40, 0, 0), fl=(.50, .06, 0, 10, 0, 0), fr=(-.50, .34, 0, -14, 0, 0), lid=(14,)),
    31: dict(hips=(0, -.30, -.26, 14, 0, -4), chest=(6, 0, 0), neck=(-4, 0, 0), head=(0, 0, 0), jaw=(26,), fr=(-.46, -.46, .26, -6, 18, 0), fl=(.50, .06, 0, 8, 14, 0), al=(-20, -20, -10), ar=(20, -12, 0)),
    35: dict(hips=(0, -1.00, -.24, 18, 0, 5), chest=(8, 0, 0), neck=(-4, 0, 0), head=(-6, 0, 0), jaw=(48,), fr=(-.46, -1.18, 0, -4, 0, 0), fl=(.48, -.34, .28, 4, 34, 0), al=(-34, -26, -16), ar=(-34, -26, -16)),
    38: dict(hips=(0, -1.62, -.30, 24, 0, 0), chest=(10, 0, 0), neck=(4, 0, 0), head=(4, 0, 0), jaw=(50,), fr=(-.46, -1.18, 0, -4, 16, 0), fl=(.48, -1.62, .10, 4, 0, 0), al=(-40, -30, -20), ar=(-40, -30, -20)),
    HIT: dict(hips=(0, -1.86, -.38, 27, 0, 0), chest=(12, 0, 0), neck=(8, 0, 0), head=(12, 0, 0), jaw=(0,), fr=(-.46, -1.18, 0, -4, 24, 0), fl=(.48, -1.92, 0, 4, 0, 0), al=(10, -14, 10), ar=(10, -14, 10), bl=(-46, 0, 0), br=(-46, 0, 0), lid=(35,), tail=(8, 0)),
    45: dict(hips=(0, -1.88, -.36, 26, 0, 0), chest=(11, 0, 0), neck=(6, 0, 0), head=(12, 0, 7), jaw=(1,), fr=(-.46, -1.18, 0, -4, 24, 0), fl=(.48, -1.92, 0, 4, 0, 0), al=(10, -14, 10), ar=(10, -14, 10), bl=(-46, 0, 0), br=(-46, 0, 0), lid=(35,), tail=(4, 0)),
    49: dict(hips=(0, -1.80, -.30, 20, 0, 0), chest=(6, 0, 0), neck=(0, 0, 0), head=(8, 0, -6), jaw=(3,), fr=(-.46, -1.18, 0, -4, 10, 0), fl=(.48, -1.92, 0, 4, 0, 0), lid=(10,), tail=(0, 0)),
    55: dict(hips=(0, -1.16, -.12, 4, 0, 0), chest=(0, 0, 0), neck=(-4, 0, 0), head=(2, 0, 0), jaw=(8,), fr=(-.48, -.98, 0, -8, 0, 0), fl=(.49, -1.42, .22, 6, 14, 0), lid=(0,)),
    60: dict(hips=(0, -.62, -.10, 0, 0, 0), fl=(.50, -.42, 0, 8, 0, 0), fr=(-.49, -.80, .06, -10, 18, 0)),
    65: dict(hips=(0, -.20, -.09, -3, 0, 0), fl=(.50, -.36, 0, 9, 0, 0), fr=(-.50, .10, .14, -12, 0, 0)),
    70: dict(hips=(0, 0, -.09, -4, 0, 0), fl=(.50, -.04, .08, 10, 0, 0), fr=(-.50, .34, 0, -14, 0, 0)),
}


def ribs(K, f_on, f_off, order=None, lag=1.6, big=1.0):
    """The ribs of the sail light up one after the other, each growing from the back to the rim."""
    for i in range(NR + 1):
        if i in (0, NR):
            continue
        u = i / NR
        b = f'fx_rib{i}'
        if b not in m.bones:
            par = SB[int(np.argmin([abs(u - q[1]) for q in SB]))][0]
            a = sail_at(np.array([u]), np.array([.02]))[0]
            e = sail_at(np.array([u]), np.array([.985]))[0]
            m.bone(b, a, e, par)
            pts = [a + (e - a) * t for t in (0, .3, .7, 1)]
            m.add(tube(pts, [(.040, .088), (.038, .066), (.032, .048), (.016, .024)], sides=8, res=3, sharp=180, up=(1, 0, 0)).grad('#6cc8ff', '#f2fdff', 'z').use('fx'), b)
            for sg in (1, -1):                                             # and the panels beside it glow with it
                U_, V_ = np.linspace(u - .47 / NR, u + .47 / NR, 5), np.linspace(.06, .93, 7)
                P = np.array([sail_at(U_, np.full(5, q)) + np.array([[sg * (.030 + .055 * (1 - q)), 0, 0]]) for q in V_])
                k_ = 1 - np.abs(np.linspace(-1, 1, 5))
                C = np.array([[mix('#1f7df0', '#e6fbff', k * (.35 + .65 * q)) for k in k_] for q in V_])
                m.add(strip(P, C, np.array([[(.30 + .55 * k) * (.35 + .65 * q) for k in k_] for q in V_])), b)
        s = f_on + lag * (i - 1)
        play(K, b, (s, (1, 0, 1)), (s + 3, (1.15, 1.02, 1.15)), (s + 6, (1, 1, 1)), (f_off, (big, 1, big)), (f_off + 3, (0, 1, 0)))
        K[int(f_off + 3)][b]['scale'] = (HIDDEN,) * 3


def water_wall(L, H, thick=1.0, n=35, curl=1.0):
    """A breaking wave. It runs along Y, its hollow side looks towards -X, and it thins out to both ends."""
    pr = spline([(.80, .0), (.56, .06), (.40, .24), (.27, .50), (.15, .76), (-.02, .95), (-.24, 1.0), (-.42, .90), (-.48, .74), (-.40, .64), (-.30, .70)], 3)
    pr = pr * V(curl, 1)
    k = len(pr)
    q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))])
    q /= q[-1]
    P, C, Al = np.zeros((n, k, 3)), np.zeros((n, k, 3)), np.zeros((n, k))
    for i, t in enumerate(np.linspace(-1, 1, n)):
        h = (1 - abs(t) ** 2.2) ** .85 + .004
        ripple_ = .5 + .5 * math.cos(t * math.pi * 7)
        rad_ = pr[:, 0] * (.10 + .90 * h ** .7) * thick + .05 * ripple_ * smoothstep(q, .62, .85) * h
        P[i] = np.stack([rad_ * H, np.full(k, t * L / 2), pr[:, 1] * H * h * (1 + .035 * ripple_) + .01], 1)
        c = ramp(q, (0, ABYSS), (.18, ABYSS), (.42, SEA), (.60, AQUA), (.70, AQUA), (.86, SEA), (1, ABYSS))
        band_ = smoothstep(ripple_, .72, .86) * smoothstep(q, .10, .2) * smoothstep(q, .66, .52)
        c = over(c, AQUA, band_ * .75)
        lip = np.maximum(smoothstep(q, .645 - .05 * ripple_, .70 - .05 * ripple_) * smoothstep(q, .90, .86), smoothstep(q, .055, .040))
        C[i] = over(c, FOAM, lip)
        Al[i] = .90 + .10 * lip
    return strip(P, C, Al)


def jet_(c, d, ln, w, up=.4):
    """One tongue of a splash, with a drop above its point."""
    e = c + d * ln
    return [tongue([c + d * .06, c + d * ln * .42 + V(0, 0, up * ln * .30), c + d * ln * .80 + V(0, 0, up * ln * .22), e], [w * .5, w, w * .62, 0], FOAM, AQUA, 1, .95, flat=.6, sides=6),
            drop_(e + d * ln * .16, w * .42, d)]


def drop_(c, r, d=(0, 0, 1)):
    """A flung drop: round below, drawn out to a point above."""
    g = lathe([(0, -1), (.62, -.80), (.98, -.15), (.78, .60), (.34, 1.45), (0, 2.3)], 8, 1, sharp=180)
    g.v *= r * .82
    g.col[:, :3] = mix(SEA, FOAM, smoothstep(g.v[:, 2], -.7 * r, 1.0 * r))
    g.col[:, 3] = .96
    return g.aim(c, d).use('fx')


CREST = spline([(.62, .0), (.30, .05), (.12, .18), (.0, .40), (-.03, .62), (.06, .82), (.24, .955), (.46, 1.0), (.66, .955), (.79, .85), (.82, .72)], 2)


def surge(H=3.25, R_=3.0, cy=1.0, wide=64, n=112):
    """The wave that shields him: a curved wall about 2 m before his chest. It breaks towards the enemy: clear water drawn
    upwards in long streaks, a white crest line, a blue lip that falls over and ends in fingers of foam."""
    q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(CREST, axis=0), axis=1))])
    q /= q[-1]
    k = len(q)
    P, C, Al = np.zeros((n, k, 3)), np.zeros((n, k, 3)), np.zeros((n, k))
    for i, t in enumerate(np.linspace(-1, 1, n)):
        a = math.radians(wide) * t
        h = (1 - abs(t) ** 2.3) ** .85
        f1, f2 = .5 + .5 * math.cos(t * math.pi * 13 + .8 * math.sin(t * 5)), .5 + .5 * math.cos(t * math.pi * 4 + 1.1)
        finger = .62 * f1 ** 1.6 + .38 * f2
        fwd = CREST[:, 0] * H * .44 * (.12 + .88 * h ** .8) * (1 + .26 * finger * smoothstep(q, .72, 1))
        z = CREST[:, 1] * H * (h * (1 + .05 * f2) + .003) - .26 * H * h * finger * smoothstep(q, .80, 1)
        d = V(math.sin(a), -math.cos(a), 0)
        P[i] = V(0, cy, .015) + d * (R_ + fwd)[:, None] + np.outer(z, (0, 0, 1))
        c = ramp(q, (0, '#0a3f97'), (.12, '#0f58b6'), (.34, '#2389d8'), (.52, '#3fb0e8'), (.64, '#8fe0f8'), (.72, '#62c4ef'), (.86, '#2f98e0'), (1, '#8fe0f8'))
        streak = smoothstep(.5 + .5 * math.cos(t * math.pi * 14 + 1.5 * math.sin(t * 7)), .55, .95)
        c = over(c, '#8fe6fb', streak * smoothstep(q, .06, .16) * smoothstep(q, .66, .50) * .60)
        fall = smoothstep(.5 + .5 * math.cos(t * math.pi * 26 + 2.0 * math.sin(t * 9)), .60, .98)              # white threads run down the lip
        c = over(c, FOAM, fall * smoothstep(q, .66, .74) * .75)
        edge_ = .945 - .085 * f1
        foam = smoothstep(q, edge_ - .035, edge_ + .02)
        crest_ = smoothstep(np.abs(q - (.665 + .018 * f2)), .045 + .02 * f1, .012)
        foot = smoothstep(q, .060, .030)
        C[i] = over(c, FOAM, np.maximum(np.maximum(foam, crest_ * .92), foot))
        Al[i] = np.clip(ramp_(q, (0, .92), (.15, .74), (.45, .52), (.62, .70), (.72, .80), (.90, .90), (1, 1)) + .15 * streak + .2 * np.maximum(crest_, fall * (q > .7)), 0, 1)
    return strip(P, C, Al)


def ramp_(x, *stops):
    return np.interp(x, [s[0] for s in stops], [s[1] for s in stops])


def lace(R_, cy, wide, w0, n=70, al=.95):
    """Foam that runs out over the ground before the wave: a thin sheet with a scalloped edge and clear eyes in it."""
    P, C, Al = [], [], []
    for t in np.linspace(-1, 1, n):
        a = math.radians(wide) * t
        s_ = abs(math.cos(t * math.pi * 6.5))
        w = w0 * (1 - abs(t) ** 3) ** .7 * (.62 + .38 * s_) + .004
        d = V(math.sin(a), -math.cos(a), 0)
        P.append([V(0, cy, .02 + .012 * k) + d * (R_ + w * u) for k, u in enumerate((0, .30, .62, .88, 1))])
        C.append([rgb(AQUA), rgb('#c9f6fd'), rgb(AQUA), rgb(FOAM), rgb(FOAM)])
        Al.append([.85 * al, .60 * al, (.20 + .30 * (1 - s_)) * al, al, al * .9])
    return strip(P, np.array(C), np.array(Al))


def splash(K, name, at, f0, size=1.0, n=10, end=13):
    at = np.asarray(at, float)
    b = fxb(name + 'a', at)
    gs = []
    for i in range(n):
        a = 2 * math.pi * i / n
        lean = .95 if i % 2 else .55
        gs += jet_(at, unit(V(math.cos(a) * lean, math.sin(a) * lean, 1.0)), size * (1.0 if i % 2 else 1.25), .105 * size)
    m.add(merge(gs), b)
    play(K, b, (f0 - 1, 0), (f0 + 1, .60, (0, 0, 0)), (f0 + 3, 1.0, (0, 0, 5)), (f0 + 6, 1.18, (0, 0, 10)), (f0 + 9, (1.30, 1.30, .80), (0, 0, 15)), (f0 + end, 0, (0, 0, 20)))
    b = fxb(name + 'b', at)
    gs = []
    for i in range(7):
        a = 2 * math.pi * (i + .5) / 7
        q = V(math.cos(a), math.sin(a), .9 + .35 * (i % 3))
        gs.append(drop_(at + q * size * .72, size * (.062 - .012 * (i % 3)), q))
    m.add(merge(gs), b)
    play(K, b, (f0, 0), (f0 + 2, .7), (f0 + 5, 1.35), (f0 + 9, 1.75, (0, 0, 8), (0, 0, -.15)), (f0 + 13, 1.95, (0, 0, 12), (0, 0, -.75)), (f0 + 15, 0, (0, 0, 14), (0, 0, -1.1)))


WCOL, WAL = (ABYSS, SEA, AQUA, FOAM, FOAM), (0, .65, .92, 1, .95)


def attack_fx(B):
    K = {}
    ribs(K, 8, 40)
    # the roar: rings of storm light leave his jaws
    mo = B[14].at('head', V(0, -1.95, 2.56))
    d = unit(V(0, -1, .50))
    global ROAR, RING0
    ROAR = mo
    for i, f0 in enumerate((12, 16, 20)):
        shock(K, f'roar{i}', mo + d * .15, d, f0, f0 + 7, .15, .75, .14, .05, (SPARK, SPARK, SPARK_L, WHITE, WHITE), (0, .7, 1, 1, 1), .03, 32)
    # water gathers and rises in two walls beside his way
    bite = B[HIT].at('head', V(0, -2.02, 2.56))
    bite = V(0, bite[1], bite[2])
    print('  the bite lands at', np.round(bite, 2))
    cy = bite[1] - .95
    for sg, nm in ((1, 'L'), (-1, 'R')):
        g = water_wall(3.3, 2.05)
        if sg < 0:
            g = g.mirrored()
            g.mat = 'fx'
        at = V(sg * 2.05, cy, 0)
        b = fxb('wall' + nm, at)
        m.add(g.move(*at), b)
        X_ = lambda x: (sg * (x - 2.05), 0, 0)
        play(K, b, (23, 0), (24, (.8, .7, .06), (0, 0, 0), X_(2.55)), (28, (1.0, .95, .55), (0, 0, 0), X_(2.45)), (32, (1, 1, .95), (0, 0, 0), X_(2.15)), (36, (1, 1, 1.05), (0, 0, 0), X_(1.35)),
             (HIT, (1, 1, 1.0), (0, 0, 0), X_(.52)), (HIT + 2, (1.1, 1.05, .78), (0, 0, 0), X_(.60)), (HIT + 5, (1.35, 1.12, .32), (0, 0, 0), X_(.95)), (HIT + 8, (1.5, 1.15, .08), (0, 0, 0), X_(1.25)), (HIT + 9, 0, (0, 0, 0), X_(1.3)))
    # the bite: a flash, a cross of storm light, the walls crash
    n_ = unit(V(0, -.35, .94))
    side, upv = V(1, 0, 0), np.cross(n_, V(1, 0, 0))
    F_ = bite + V(0, -.10, .12)
    b = fxb('flash', F_)
    gs = []
    for j in range(8):
        a = j * math.pi / 4 + math.pi / 8
        q = side * math.cos(a) + upv * math.sin(a)
        gs.append(tongue([F_ + q * .02, F_ + q * .26, F_ + q * (1.15 if j % 2 == 0 else .72)], [0, .15, 0], WHITE, SPARK, 1, 1, flat=.8, up=n_))
    m.add(merge(gs + [ball(.27, 22, 14).paint(WHITE, 1).move(*F_).use('fx')]), b)
    ax_ = lambda q: euler(turn(n_, q))
    play(K, b, (HIT - 1, 0), (HIT, .9), (HIT + 2, 1.15, ax_(8)), (HIT + 4, .85, ax_(18)), (HIT + 6, 0, ax_(34)))
    splash(K, 'crash', V(0, cy + .45, .25), HIT + 1, 1.45, 8, 14)
    for i, (x, y) in enumerate(((1.15, .1), (-1.15, .1))):
        splash(K, f'side{i}', V(x, cy + y, .05), HIT + 3 + i % 2, .62, 6, 11)
    g0 = V(0, cy + .35, .05)
    RING0 = .1 - g0[1]
    shock(K, 'ringa', g0, (0, 0, 1), HIT, HIT + 13, .7, 2.75, .46, .12, WCOL, WAL, .10, 46)
    shock(K, 'ringb', g0 + V(0, 0, .02), (0, 0, 1), HIT + 5, HIT + 20, .5, 2.4, .32, .09, WCOL, WAL, .07, 46)
    shock(K, 'light', F_, n_, HIT, HIT + 8, .4, 1.5, .24, .07, (SPARK, SPARK, SPARK_L, WHITE, WHITE), (0, .7, 1, 1, 1), .04, 44)
    for i, f in enumerate((29, 34, 38)):                       # his steps throw up water
        ft = B[f + 1].at('foot.R' if i == 1 else 'foot.L', V(-.47 if i == 1 else .47, .10, .02))
        splash(K, f'step{i}', V(ft[0], ft[1], .03), f, .42, 5, 9)
    return K


make('attack', ATT, A, fx=attack_fx, turns=1, hit=HIT)

DEF = 72
SIDE = dict(hips=(-.42, -.04, -.16, 3, 0, 74), chest=(0, 0, -8), neck=(0, 0, -30), head=(6, 0, 14), jaw=(14,), sail=(-9, 0), tail=(2, -9), fl=(.06, .52, 0, 66, 0, 0), fr=(-.33, -.42, 0, 76, 0, 0),
            al=(16, -18, 0), ar=(-10, -34, -6), bl=(-20, 0, 0), br=(-20, 0, 0))
PUSH = dict(SIDE, hips=(-.42, .10, -.25, 3, 7, 74), sail=(4, 0), head=(2, 0, 12), jaw=(4,), lid=(40,))
D = {
    4: dict(hips=(0, .06, -.14, -2, 0, 18), head=(4, 0, 0), fr=(-.46, .10, .16, 20, 0, 0), jaw=(4,)),
    8: dict(hips=(-.22, .02, -.12, 0, 0, 48), chest=(0, 0, -4), neck=(0, 0, -16), head=(6, 0, 8), fr=(-.33, -.42, .06, 60, 0, 0), fl=(.36, .30, .14, 36, 0, 0), sail=(6, 0)),
    12: SIDE, 21: SIDE, 24: PUSH, 30: SIDE, 37: SIDE, 40: PUSH, 46: SIDE, 52: SIDE,
    57: dict(hips=(-.24, .02, -.12, 0, 0, 44), chest=(0, 0, -2), neck=(-4, 0, -14), head=(0, 0, 6), jaw=(26,), fl=(.34, .26, .14, 34, 0, 0), fr=(-.36, -.30, 0, 60, 0, 0), sail=(0, 0)),
    62: dict(hips=(-.04, .02, -.10, -4, 0, 10), chest=(-4, 0, 0), neck=(-8, 0, 0), head=(-8, 0, 0), jaw=(28,), fl=(.50, .06, 0, 10, 0, 0), fr=(-.46, .06, .16, 8, 0, 0)),
    67: dict(jaw=(12,), fl=(.50, .06, 0, 10, 0, 0), fr=(-.50, .34, 0, -14, 0, 0)),
}


def defend_fx(B):
    K = {}
    ribs(K, 10, 52, lag=.7)
    # the river stands up between him and the enemy
    at = V(0, -2.0, 0)
    b = fxb('surge', at)
    m.add(surge(), b)
    size = [(8, 0), (9, (.55, .8, .03)), (12, (.88, .95, .55)), (15, (1, 1, 1.03)), (18, (1, 1, 1.0)), (22, (1, 1, .99)), (25, (1.02, .96, .93)), (28, (1, 1, 1.05)), (32, (1, 1, 1.0)), (38, (1, 1, .99)), (41, (1.02, .96, .92)), (44, (1, 1, 1.05)), (50, (1, 1, 1.0)),
            (53, (1.03, 1.08, .72)), (56, (1.07, 1.2, .30)), (58, (1.10, 1.3, .05)), (59, 0)]
    back = {25: .16, 41: .18, 53: -.12, 56: -.38, 58: -.55}
    play(K, b, *[(f, s, (0, 0, 0), (0, back.get(f, 0), 0)) for f, s in size])
    b = fxb('lace', V(0, 1.0, .02))
    m.add(lace(3.75, 1.0, 58, .60), b)
    play(K, b, (9, 0), (12, (.72, .72, 1)), (16, 1), (22, (1.02, 1.02, 1)), (26, (1.07, 1.07, 1)), (32, 1), (38, (1.02, 1.02, 1)), (42, (1.07, 1.07, 1)), (50, 1), (56, (1.14, 1.14, 1)), (60, (1.24, 1.24, 1)), (63, 0))
    b = fxb('spray', at + V(0, 0, 3.1))
    gs = []
    for i in range(12):
        a = math.radians(-46 + 92 * i / 11)
        d = V(math.sin(a), -math.cos(a), 0)
        up = 3.36 + .26 * (i % 3) - 1.1 * abs(a) ** 2.2
        gs.append(drop_(V(0, 1.0, up) + d * (4.25 + .16 * (i % 2)), .050 + .020 * (i % 2), unit(d * .6 + V(0, 0, 1))))
    m.add(merge(gs), b)
    for f0 in (14, 26, 42):
        play(K, b, (f0, 0, (0, 0, 0), (0, .3, -.45)), (f0 + 3, 1, (0, 0, 0), (0, 0, .05)), (f0 + 6, 1, (0, 0, 0), (0, -.14, .10)), (f0 + 9, .9, (0, 0, 0), (0, -.28, -.25)), (f0 + 11, 0, (0, 0, 0), (0, -.34, -.6)))
    # two blows break on it: light, a ring through the water, a splash
    for i, (f0, sg) in enumerate(((23, 1), (39, -1))):
        p = V(.55 * sg, -2.05, 1.75)
        src = V(.22 * sg, -1.0, .25)
        b = fxb(f'blow{i}', p)
        m.add(tongue([p + src * 2.0, p + src * .8, p], [0, .095, 0], ORANGE_L, WHITE, .35, 1, flat=.8), b)
        play(K, b, (f0 - 5, 0, (0, 0, 0), tuple(src * 2.2)), (f0 - 2, 1, (0, 0, 0), tuple(src * .8)), (f0, .9), (f0 + 2, 0))
        n_ = unit(V(.12 * sg, -1, .22))
        shock(K, f'hit{i}r', p + n_ * .10, n_, f0, f0 + 10, .25, 1.35, .22, .07, (SEA, AQUA, FOAM, WHITE, WHITE), (0, .7, 1, 1, 1), .03, 44)
        b = fxb(f'gleam{i}', p)
        c = p + n_ * .14
        side = unit(np.cross((0, 0, 1), n_))
        upv = np.cross(n_, side)
        gs = [tongue([c, c + q * .16, c + q * (.78 if j % 2 == 0 else .50)], [0, .090, 0], WHITE, AQUA, 1, 1, flat=.5, up=n_) for j in range(6) for q in [side * math.cos(j * math.pi / 3 + .4) + upv * math.sin(j * math.pi / 3 + .4)]]
        m.add(merge(gs), b)
        play(K, b, (f0 - 1, 0), (f0 + 1, 1.1), (f0 + 4, .9, euler(turn(n_, 16))), (f0 + 6, 0, euler(turn(n_, 34))))
        splash(K, f'up{i}', V(p[0] * 1.2, -2.9, .05), f0 + 1, .80, 8, 12)
    shock(K, 'out', V(0, .1, .04), (0, 0, 1), 53, 66, 1.2, 2.9, .40, .10, WCOL, WAL, .09, 46)
    return K


make('defend', DEF, D, fx=defend_fx, turns=1, guard=(12, 52))

# ================================================================ summon: he rises from the flood, and the sail takes fire

SUM = 66
LOW = dict(hips=(0, .16, -.46, 15, 0, 0), chest=(9, 0, 0), neck=(12, 0, 0), head=(26, 0, 0), jaw=(0,), al=(26, -4, 6), ar=(26, -4, 6), bl=(-50, 0, 0), br=(-50, 0, 0), lid=(60,), tail=(4, 0))
S = {
    0: LOW, 11: LOW,
    17: dict(LOW, head=(12, 0, 0), lid=(6,), hips=(0, .16, -.42, 12, 0, 0)),
    29: dict(hips=(0, .06, -.03, -12, 0, 0), chest=(-10, 0, 0), neck=(-14, 0, 0), head=(-22, 0, 0), jaw=(30,), al=(22, -34, 14), ar=(22, -34, 14), hl=(-28, 0, 0), hr=(-28, 0, 0), lid=(0,), tail=(-4, 0)),
    36: dict(hips=(0, .06, -.04, -13, 0, 0), chest=(-10, 0, 0), neck=(-15, 0, 0), head=(-26, 0, 9), jaw=(38,), al=(26, -38, 14), ar=(26, -38, 14), hl=(-30, 0, 0), hr=(-30, 0, 0)),
    46: dict(hips=(0, .06, -.06, -11, 0, 0), chest=(-9, 0, 0), neck=(-13, 0, 0), head=(-20, 0, -8), jaw=(36,), al=(24, -34, 14), ar=(24, -34, 14), hl=(-26, 0, 0), hr=(-26, 0, 0)),
    56: dict(hips=(0, .0, -.12, 1, 0, 0), chest=(1, 0, 0), neck=(-4, 0, 0), head=(9, 0, 0), jaw=(5,), lid=(8,), tail=(0, 0)),
}


def summon_fx(B):
    K = {}
    ribs(K, 16, 54, lag=1.5)
    d = B[36].at('head', V(0, -1.95, 2.56)) - ROAR
    for i, f in enumerate((29, 34, 39)):
        replay(K, f'roar{i}', f - (12, 16, 20)[i], d)
    replay(K, 'ringb', 18 - HIT - 5, (0, RING0, 0), .9)
    return K


make('summon', SUM, S, fx=summon_fx, turns=1)

# ================================================================ the card: he roars, the river stands up behind his sail


def card(s, body, fx, path, **k):
    """As the kit's, but the wave of his defence is set behind him, and the light comes from there."""
    import battle
    s.pose(k.pop('clip'), k.pop('frame'))
    s.arm.animation_data.action = None                                      # keep this pose, so that parts of it can be moved
    for b, (sc, loc, yaw) in CARD.items():
        pb = s.arm.pose.bones[b]
        B = pb.bone.matrix_local.to_quaternion()
        pb.location, pb.scale = B.inverted() @ (Vector(loc) * SIZE), Vector((sc[0], sc[2], sc[1])) if not np.isscalar(sc) else Vector((sc,) * 3)
        pb.rotation_quaternion = B.inverted() @ quat((0, 0, yaw)) @ B
    bpy.context.view_layer.update()
    real = battle.setup

    def lamps(*a, **q):
        real(*a, **q)
        for o in bpy.data.objects:
            if o.type == 'LIGHT':
                o.data.energy = {'key': 3.0, 'rim': 8.5, 'fill': .8}.get(o.name.split('.')[0], o.data.energy)
    battle.setup = lamps
    battle.portrait(body, fx, path, k.get('yaw', 30), k.get('pitch', 8), k.get('zoom', 1), k.get('shift', (0, 0)), k.get('fov', 32), 1100, s.info['accent'])


CARD = {'fx_surge': ((1.25, 1.0, 1.30), (-2.6, 4.4, 0), 48), 'fx_spray': ((1.1, 1.0, 1.1), (-2.6, 4.4, .7), 48),
        **{b: (HIDDEN, (0, 0, 0), 0) for b in m.bones if b.startswith('fx_roar')}}
forge._card = card
grow(1.12)

if __name__ == '__main__':
    m.finish(ao=.22, soft=1, card=dict(clip='attack', frame=20, yaw=48, pitch=-5, zoom=1.22, shift=(.01, .015)))
