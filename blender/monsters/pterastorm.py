"""Pterastorm, Cliff Reaver: a pterosaur with a sunset sail on his head and one great painted eye on each wing.

Order: tools, skeleton, the body as one distance field, paint, head, crest, wings, fur collar, gear, motion, attack, defend.
The wing is a sheet between the arm with its long finger and a free edge; `wing_w` gives every point of it its bones.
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

# ================================================================ Pterastorm

TEAL_D, TEAL, TEAL_L, SKY = '#4a2211', '#8d4f2a', '#bb7843', '#dba768'   # chestnut, dark to sandy
JADE = '#17a9a6'
NAVY, CREAM, CREAM_D = '#2a110a', '#fff0cd', '#e9c48d'
YELLOW, ORANGE, CORAL, ROSE, VIOLET = '#ffd84a', '#ff9a2a', '#f7553f', '#d42a6b', '#6d2a86'
GOLD, GOLD_L, GOLD_D, HORN, HORN_L, HORN_D = '#f0a92c', '#ffe08a', '#a85f14', '#e8cf9f', '#fff5da', '#a8764a'

m = Painted('pterastorm', 'Pterastorm, Cliff Reaver', deck='Dino', role='medium', attribute='WIND', type='Winged Beast', level=6, atk=2400, defense=1600,
            accent='#ffb04a', range='ranged',
            lore='Shepherds of the high cliffs learn to count by the eyes upon his wings, for a flock that sees both of them is one sheep short. '
                 'The storm does not carry him; it has simply never dared to arrive first.')

HIP, KNEE, ANK = V(.135, .22, 1.00), V(.215, -.05, .665), V(.215, .16, .235)
FT = V(ANK[0], ANK[1] - .06, 0)
TAIL = [V(0, .36, 1.00), V(0, .54, .90), V(0, .74, .84), V(0, .96, .86)]
WINGP = [V(.17, -.07, 1.46), V(.46, .13, 1.50), V(.82, -.16, 1.60), V(1.24, -.04, 1.66), V(1.64, .14, 1.68), V(1.98, .38, 1.66), V(2.30, .74, 1.60)]
S_, E_, W_ = WINGP[:3]
HC = V(0, -.36, 1.99)

m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .24, 1.04), (0, .10, 1.22), 'root')
m.bone('chest', (0, .10, 1.22), (0, -.12, 1.47), 'hips')
m.bone('neck1', (0, -.12, 1.47), (0, -.26, 1.70), 'chest')
m.bone('neck2', (0, -.26, 1.70), (0, -.33, 1.90), 'neck1')
m.bone('head', (0, -.33, 1.90), (0, -.55, 2.02), 'neck2')
m.bone('jaw', (0, -.36, 1.92), (0, -.80, 1.83), 'head')
m.bone('crest1', (0, -.28, 2.10), (0, -.05, 2.42), 'head')
m.bone('crest2', (0, -.05, 2.42), (0, .60, 2.58), 'crest1')
WB = ['arm1.L', 'arm2.L', 'fa.L', 'fb.L', 'fc.L', 'fd.L']
for i, b in enumerate(WB):
    m.bone(b, WINGP[i], WINGP[i + 1], WB[i - 1] if i else 'chest')
m.bone('leg1.L', HIP, KNEE, 'hips')
m.bone('leg2.L', KNEE, ANK, 'leg1.L')
m.bone('foot.L', ANK, FT + V(0, -.12, .04), 'leg2.L')
tail = m.chain('tail', TAIL, 'hips')
EYE = V(.093, -.425, 2.018)
LOOK = unit(V(.84, -.52, .12))
m.bone('lid.L', EYE, EYE + LOOK * .06, 'head')

# ---- the free edge of the wing, and bones that let it trail
TRAIL = [V(.10, .42, 1.02), V(.36, .60, 1.10), V(.78, .72, 1.27), V(1.22, .88, 1.42), V(1.72, .97, 1.53), V(2.30, .74, 1.60)]
_n = 400


def even(c, n=_n):
    c = spline(c, 60)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    q = np.linspace(0, 1, n) * d[-1]
    return np.stack([np.interp(q, d, c[:, j]) for j in range(3)], 1), d[-1]


LEAD, LEN = even(WINGP)
TRL, _ = even(TRAIL)
JOINT = [np.argmin(np.linalg.norm(LEAD - q, axis=1)) / (_n - 1) for q in WINGP]
lead = lambda s: np.stack([np.interp(s, np.linspace(0, 1, _n), LEAD[:, j]) for j in range(3)], -1)
trail = lambda s: np.stack([np.interp(s, np.linspace(0, 1, _n), TRL[:, j]) for j in range(3)], -1)
MEM = (('ma', .30, 'arm2'), ('mb', .52, 'fa'), ('mc', .74, 'fc'))
for n_, s_, par in MEM:
    a, b = lead(s_), trail(s_)
    m.bone(n_ + '.L', a + (b - a) * .30, a + (b - a) * .98, par + '.L')
m.mirror_bones()

TOES = ((-.080, -.150), (.018, -.200), (.110, -.135))
AXIS = Line([(0, 1.02, .87), (0, .74, .84), (0, .54, .90), (0, .36, 1.00), (0, .20, 1.09), (0, .02, 1.28), (0, -.12, 1.46), (0, -.24, 1.64), (0, -.31, 1.80), (0, -.35, 1.92), (0, -.42, 1.985), (0, -.66, 1.925), (0, -.95, 1.850), (0, -1.20, 1.775)])
BEAKU = ([V(0, -.36, 1.995), V(0, -.52, 1.982), V(0, -.70, 1.942), V(0, -.94, 1.878), V(0, -1.15, 1.812), V(0, -1.20, 1.79)], [.105, .092, .066, .042, .022, .012])


def field(p):
    """The whole skin but the lower beak. Mirror symmetric."""
    p = np.array(p, float)
    p[:, 0] = np.abs(p[:, 0])
    d = pipe(p, [V(0, .40, .98), V(0, .24, 1.07), V(0, .04, 1.27), V(0, -.11, 1.45), V(0, -.23, 1.64), V(0, -.30, 1.80), V(0, -.34, 1.93)],
             [.120, .180, .235, .212, .138, .100, .096])
    d = smin(d, ell(p, V(0, -.155, 1.29), V(.185, .150, .215)), .09)                            # breast
    d = smin(d, ell(p, V(.135, .05, 1.43), V(.120, .14, .14)), .07)                            # shoulder blades
    d = smin(d, pipe(p, [V(0, .28, 1.03)] + TAIL, [.12, .100, .064, .044, .030]), .07)
    d = smin(d, pipe(p, [V(.09, -.04, 1.45), S_, (S_ + E_) / 2 + V(0, .01, .005), E_, (E_ + W_) / 2, W_], [.120, .115, .090, .068, .072, .054]), .055)
    d = smin(d, ell(p, W_ + V(.01, -.01, 0), V(.066, .062, .058)), .03)
    for q in FINGER:
        d = smin(d, pipe(p, [W_, W_ + q * .55 + V(0, 0, .010), W_ + q], [.036, .030, .025]), .014)
    d = smin(d, pipe(p, [HIP + V(-.02, .02, .03), HIP + V(.02, -.05, -.06), (HIP + KNEE) / 2 + V(.0, -.02, 0), KNEE, KNEE + V(0, .09, -.14), ANK], [.130, .148, .116, .072, .068, .046]), .05)
    d = smin(d, pipe(p, [ANK, FT + V(0, .0, .062)], [.042, .046]), .02)
    for x, y in TOES:
        d = smin(d, pipe(p, [FT + V(0, 0, .055), FT + V(x * .55, y * .55, .046), FT + V(x, y, .030)], [.040, .032, .028]), .018)
    d = smin(d, pipe(p, [FT + V(0, 0, .055), FT + V(.0, .115, .030)], [.036, .026]), .018)
    # head: skull, upper beak, brow
    h = ell(p, HC, V(.108, .165, .122))
    h = smin(h, pipe(p, *BEAKU, squash=(0, .80)), .045)
    h = smax(h, -(np.linalg.norm(p - EYE, axis=1) - .054), .014)
    h = smin(h, pipe(p, [V(.052, -.58, 2.035), V(.098, -.47, 2.072), V(.108, -.37, 2.068), V(.088, -.27, 2.045)], [.016, .021, .020, .008]), .016)
    return smax(smin(d, h, .05), .004 - p[:, 2], .01)


FINGER = [V(-.075, -.115, -.020), V(-.010, -.140, -.012), V(.055, -.125, -.006)]


def beaklow(p):
    return pipe(p, [V(0, -.33, 1.945), V(0, -.52, 1.905), V(0, -.74, 1.868), V(0, -.96, 1.815), V(0, -1.09, 1.785)], [.075, .066, .046, .029, .012], squash=(0, .80))


def limbs(p):
    q = np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    leg = np.minimum(seg(q, HIP, KNEE)[0] - .125, seg(q, KNEE, ANK)[0] - .075)
    arm = np.minimum(seg(q, S_, E_)[0] - .10, seg(q, E_, W_)[0] - .08)
    return q, leg, arm


def skin(p, n):
    q, leg, arm = limbs(p)
    x, y, z = q.T
    s, a, _ = AXIS(p)
    top = AXIS.D[-1]
    c = ramp(z, (.0, TEAL_D), (.7, TEAL), (1.6, TEAL), (2.1, TEAL_L))
    c = over(c, TEAL_L, smoothstep(n[:, 2], .35, 1) * .45)
    # cream below, from the chin to the tip of the tail
    lim = np.interp(s, [0, .25, .55, .80, 1.05, 1.30, 1.55, 1.75, 1.90], [70, 74, 66, 58, 60, 62, 74, 84, 84])
    lim = lim * np.where(y < .33, smoothstep(z, .90, 1.10), 1)
    b = edge((lim - a) * .003, .003) * edge(np.minimum(leg - .0, arm)) * edge(z - .72)
    c = over(c, ramp(z, (.8, CREAM_D), (1.3, CREAM), (2, '#fff8e4')), b)
    # a flame down the spine: rose, orange, yellow, with a dark border
    w = np.interp(s, [0, .3, .6, .9, 1.15, 1.35], [48, 44, 34, 30, 24, 0])
    k = w * (1 + .32 * np.cos(s * 2 * np.pi / .19)) - (180 - a)
    f = edge(np.minimum(leg, arm)) * (s < 1.35)
    c = over(c, NAVY, edge((k + 9) * .003, .003) * f)
    c = over(c, ORANGE, edge(k * .003, .003) * f)
    c = over(c, YELLOW, edge((k - 15) * .003, .003) * f)
    # beak: horn with a coral tip; a dark mask from the eye down the neck
    c = over(c, ramp(-y, (.60, '#f6a93c'), (.85, ORANGE), (1.15, CORAL)), edge(-.575 - y - .55 * (z - 1.97), .003) * (z > 1.7))
    e = np.linalg.norm(q - EYE, axis=1)
    msk = np.minimum(.030 - np.abs(z - 2.018 + .9 * np.maximum(y + .425, 0) ** 1.0 + .10 * np.minimum(y + .425, 0)) - .10 * np.maximum(y + .30, 0), -.235 - y)
    c = over(c, NAVY, edge(np.maximum(.058 - e, np.minimum(msk, y + .56)), .003) * (z > 1.75) * (x > .02))
    # dark socks with a cream border
    c = over(c, CREAM, edge(.375 - z) * edge(z - .335))
    c = over(c, NAVY, edge(.335 - z))
    hand = np.linalg.norm(q - W_, axis=1)
    c = over(c, NAVY, edge(.20 - hand) * (x > .6))
    c = over(c, CREAM, edge(.235 - hand) * edge(hand - .20) * (x > .55))
    return c


R0 = dict(hips=.17, chest=.20, neck1=.12, neck2=.10, head=.13, arm1=.085, arm2=.065, fa=.05, leg1=.105, leg2=.058, foot=.05, tail1=.085, tail2=.055, tail3=.04)
g = nets(field, (steps(-.95, .95, (-.95, .020), (-.4, .0195), (-.16, .0145), (.16, .0145), (.4, .0195), (.95, .020)), steps(-1.24, 1.02, (-1.24, .017), (-.6, .0145), (-.2, .016), (0, .0185), (1, .0185)),
                 steps(-.03, 2.16, (0, .0185), (.2, .020), (1.7, .019), (1.88, .0125), (2.2, .0125))))
weigh(g, R0, 4.2)
names, W = g.w[1], g.w[2]
hw = smoothstep(g.v[:, 2] - .5 * np.maximum(g.v[:, 1] + .30, 0), 1.86, 1.94) * (np.abs(g.v[:, 0]) < .3)
W = W * (1 - hw[:, None])
W[:, names.index('head')] += hw
hand = smoothstep(np.linalg.norm(np.column_stack([np.abs(g.v[:, 0]), g.v[:, 1:]]) - W_ - V(-.02, -.08, 0), axis=1), .17, .11)   # hand and claws ride on the forearm
for n_, sg in (('.L', 1), ('.R', -1)):
    k = hand * (g.v[:, 0] * sg > .5)
    W = W * (1 - k[:, None])
    W[:, names.index('arm2' + n_)] += k
    i = names.index('leg1' + n_)                                             # the belly does not follow the legs
    k = W[:, i] * (1 - smoothstep(g.v[:, 0] * sg, .02, .11))
    W[:, i] -= k
    W[:, names.index('hips')] += k
g.w = ('custom', names, W)
print('  skin', sum(len(q) - 2 for q in g.f))
m.add(painted(g, skin))


def low(p, n):
    c = ramp(-p[:, 1], (.45, '#f6a93c'), (.80, ORANGE), (1.05, CORAL))
    c = over(c, TEAL, edge(p[:, 1] + .60 + .3 * (p[:, 2] - 1.9), .003))
    return over(c, '#fff8e4', edge(p[:, 1] + .60 + .3 * (p[:, 2] - 1.9), .003) * edge(1.90 + (p[:, 1] + .5) * .2 - p[:, 2], .003))


g = nets(beaklow, (steps(-.09, .09, (0, .0125)), steps(-1.12, -.24, (0, .0155)), steps(1.75, 2.03, (0, .0125))))
g.w = ('rigid', ['jaw'], 0)
m.add(painted(g, low), 'jaw')

# ================================================================ eyes

R = .044


def iris(p, n):
    s = np.where(p[:, 0] > 0, 1, -1)[:, None] * V(1, 0, 0) + V(0, 1, 1)
    a = np.degrees(np.arccos(np.clip(unit(p * s - EYE) @ unit(LOOK + V(0, -.22, 0)), -1, 1)))
    c = ramp(a, (0, '#ffe95a'), (30, '#ffd21f'), (55, '#ff8d1a'))
    c = over(c, '#2a0f24', edge(a - 56, 1.5))
    return over(c, '#2a0f24', edge(17 - a, 1.5))


m.add(painted(ball(R, 28, 18).move(*EYE).use('gem', 180), iris), 'head', mirror=True)
m.add(ball(.0095, 12, 8).paint('#ffffff').move(*(EYE + unit(LOOK + V(.05, -.35, .42)) * (R + .001))).use('glow:#ffffff'), 'head', mirror=True)
g = lid(EYE, LOOK, R, 16, -13, .008, 24, 9, side=(0, 1, 0)).paint(TEAL).tint(NAVY, lambda v, n: smoothstep(v[:, 2], EYE[2] + .026, EYE[2] + .012))
m.add(g.surface('smooth'), 'lid.L', mirror=True)

# ================================================================ the sail on his head

CL = [(0, -.72, 1.955), (0, -.70, 2.12), (0, -.60, 2.34), (0, -.39, 2.55), (0, -.09, 2.68), (0, .26, 2.70), (0, .60, 2.60), (0, .90, 2.48)]
CT = [(0, -.19, 2.00), (0, -.13, 2.08), (0, -.03, 2.16), (0, .08, 2.245), (0, .23, 2.33), (0, .44, 2.41), (0, .68, 2.44), (0, .895, 2.47)]
CLs, CTs = spline(CL, 20), spline(CT, 20)


def nearest(p, line):
    d, at = np.full(len(p), 9.0), np.zeros(len(p))
    for i in range(len(line) - 1):
        e, t = seg(p, line[i], line[i + 1])
        at = np.where(e < d, (i + t) / (len(line) - 1), at)
        d = np.minimum(d, e)
    return d, at


def sail(p, n):
    """Bands of a sunset that follow the curve of the leading edge."""
    q = p * V(0, 1, 1)
    d1, a1 = nearest(q, CLs)
    d2, a2 = nearest(q, CTs)
    t = d1 / (d1 + d2 + 1e-6)                                 # 0 at the leading edge, 1 at the trailing one
    v = np.clip((a1 + a2) / 2, 0, 1)
    c = ramp(t, (0, VIOLET), (1, VIOLET))
    for lo, col in ((.13, ROSE), (.34, CORAL), (.55, ORANGE), (.77, YELLOW)):
        c = over(c, col, edge((t - lo - .05 * np.sin(v * 9)) * .3, .003))
    c = over(c, CREAM, smoothstep(t, .6, 1) * .18)
    c = over(c, VIOLET, edge(v - .90 + .06 * t, .004))        # dark point
    c = over(c, NAVY, edge(.012 - d1, .002))
    return c


g = fin(CL, CT, .034, 22, 34, hem=.30)
t = nearest(g.v * V(0, 1, 1), CTs)[1]
k1, k2 = smoothstep(t, .16, .40), smoothstep(t, .50, .80)
g.w = ('custom', ['head', 'crest1', 'crest2'], np.stack([1 - k1, k1 - k2, k2], 1))
m.add(painted(g, sail, np.zeros(len(g.v)) + (g.v[:, 0] > 0)))

# ================================================================ wings

WN = ['chest', 'hips'] + WB + [q[0] + '.L' for q in MEM]


def wing_w(s, t):
    """Bones for the place s along the arm (0 shoulder, 1 wing tip) and t across the skin (0 arm, 1 free edge)."""
    s, t = np.broadcast_arrays(np.atleast_1d(np.asarray(s, float)), np.asarray(t, float))
    w = np.zeros((len(s), len(WN)))
    prev = np.ones(len(s))
    for i in range(6):                                        # along the arm, soft at every joint
        r = .060 + .03 * t
        nxt = smoothstep((s - JOINT[i + 1]) / r, -1, 1) if i < 5 else np.zeros(len(s))
        w[:, 2 + i] = prev - nxt
        prev = nxt
    k = smoothstep(t, .22, .95) * smoothstep(s, .10, .30) * smoothstep(s, .97, .84)
    c = [q[1] for q in MEM]
    m_ = np.stack([np.interp(s, c, np.eye(3)[i]) for i in range(3)], 1)
    w = w * (1 - k[:, None])
    w[:, 8:] += m_ * k[:, None]
    b = smoothstep(s, .20, .0)                                # at the flank the skin belongs to the body
    w = w * (1 - b[:, None])
    h = smoothstep(t, .25, .85)
    w[:, 0] += b * (1 - h)
    w[:, 1] += b * h
    w = np.where(w >= np.sort(w, axis=1)[:, -4:-3], w, 0)      # four bones a point
    return w / w.sum(1, keepdims=True)


def wing_at(s, t):
    s, t = np.broadcast_arrays(np.atleast_1d(np.asarray(s, float)), np.asarray(t, float))
    a, b = lead(s), trail(s)
    p = a + (b - a) * t[:, None]
    p[:, 2] += (.085 * np.sin(np.pi * np.clip(t, 0, 1)) ** .9 * np.sin(np.pi * np.clip(s * 1.02, 0, 1)) ** .7)      # it fills with wind
    return p


EC, ER = V(1.27, .43), V(.270, .245)                         # the painted eye


def wingskin(p, n):
    q = np.column_stack([np.abs(p[:, 0]), p[:, 1]])
    x, y = q.T
    dt, _ = nearest(np.column_stack([q, q[:, 0] * 0]), np.column_stack([TRL[::8, :2], np.zeros(len(TRL[::8]))]))
    dl, _ = nearest(np.column_stack([q, q[:, 0] * 0]), np.column_stack([LEAD[::8, :2], np.zeros(len(LEAD[::8]))]))
    c = ramp(x, (.1, TEAL_D), (.55, TEAL), (1.3, TEAL_L), (2.0, SKY))
    c = over(c, TEAL_D, smoothstep(dl, .14, .0) * .35)
    # three bold bars near the body, a sunset hem along the free edge
    e = np.hypot((q[:, 0] - EC[0]) / ER[0], (q[:, 1] - EC[1]) / ER[1])
    c = over(c, NAVY, edge(.168 - dt, .003))
    c = over(c, CORAL, edge(.150 - dt, .003))
    c = over(c, ORANGE, edge(.098 - dt, .003))
    c = over(c, YELLOW, edge(.050 - dt, .003))
    for lim, col in ((1.16, NAVY), (1.06, CREAM), (.86, ORANGE), (.70, JADE), (.48, NAVY)):
        c = over(c, col, edge((lim - e) * .25, .003))
    g_ = np.hypot(q[:, 0] - EC[0] - .045, q[:, 1] - EC[1] + .050) - .042
    return over(c, '#ffffff', edge(-g_, .003))


NS, NT = 60, 18
ss = np.linspace(0, .992, NS)
tt = 1 - (1 - np.linspace(0, 1, NT) ** 1.0) ** 1.15
P = np.array([wing_at(np.full(NT, s), tt) for s in ss])
Wt = np.array([wing_w(np.full(NT, s), tt) for s in ss])
g0 = Geo(P.reshape(-1, 3), [(i * NT + j, i * NT + j + 1, (i + 1) * NT + j + 1, (i + 1) * NT + j) for i in range(NS - 1) for j in range(NT - 1)])
N_ = g0.normals()
N_ = N_ * np.sign(N_[:, 2:].mean())
th = .0085
rows = []
for i in range(NS):                                           # each rib of the sheet: over the top, round the hem, back below
    a, n_ = P[i], N_.reshape(NS, NT, 3)[i]
    out = unit(a[-1] - a[-2])
    rows.append(np.vstack([a + n_ * th, [a[-1] + out * th], (a - n_ * th)[::-1]]))
k = 2 * NT + 1
g = Geo(np.array(rows).reshape(-1, 3), [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(NS - 1) for j in range(k - 1)], sharp=180)
if (g.normals()[k * 28 + 3] @ V(0, 0, 1)) < 0:
    g.f = [q[::-1] for q in g.f]
Wr = np.concatenate([Wt, Wt[:, -1:], Wt[:, ::-1]], 1).reshape(-1, len(WN))
g.w = ('custom', WN, Wr)
m.add(painted(g, wingskin, np.tile((np.arange(k) > NT).astype(float), NS)), mirror=True)

# the small skin in front of the elbow
FRONT = spline([V(.085, -.215, 1.545), V(.30, -.215, 1.545), V(.56, -.215, 1.575), V(.80, -.20, 1.602)], 12)
n1, n2 = 30, 8
s1 = np.linspace(.0, JOINT[2] * .985, n1)
P = np.zeros((n1, n2, 3)); Wt = np.zeros((n1, n2, len(WN)))
fr = np.stack([np.interp(np.linspace(0, 1, n1), np.linspace(0, 1, len(FRONT)), FRONT[:, j]) for j in range(3)], 1)
for j, t in enumerate(np.linspace(0, 1, n2)):
    P[:, j] = lead(s1) * (1 - t) + fr * t + V(0, 0, .03) * math.sin(math.pi * t)
    Wt[:, j] = wing_w(s1, 0)
top_ = np.concatenate([P + V(0, 0, .008), P[:, -1:] + V(0, -.008, 0), P[:, ::-1] - V(0, 0, .008)], 1)
k = 2 * n2 + 1
g = Geo(top_.reshape(-1, 3), [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n1 - 1) for j in range(k - 1)], sharp=180)
if g.normals()[k * 15 + 3][2] < 0:
    g.f = [q[::-1] for q in g.f]
g.w = ('custom', WN, np.concatenate([Wt, Wt[:, -1:], Wt[:, ::-1]], 1).reshape(-1, len(WN)))
g.paint(TEAL)
g.tint(ORANGE, np.tile(smoothstep(np.abs(np.arange(k) - n2), 2.2, 1.2), n1))
m.add(g.surface('smooth'), mirror=True)

# the long finger that carries the wing
sq = np.linspace(JOINT[2] - .012, 1.0, 66)
rad_ = np.interp(sq, [JOINT[2], .6, .8, 1.0], [.046, .040, .031, .012])
for j in JOINT[3:6]:
    rad_ = rad_ * (1 + .13 * np.exp(-((sq - j) / .026) ** 2))
g = tube(lead(sq), rad_, sides=14, res=1, sharp=180)
at = nearest(g.v, LEAD[::4])[1]
g.col[:, :3] = ramp(at, (JOINT[2], NAVY), (JOINT[3] + .02, NAVY), (.72, TEAL_D), (.90, TEAL), (.95, CORAL), (1, ORANGE))
g.w = ('custom', WN, wing_w(at, 0))
m.add(g.surface('smooth'), mirror=True)
for q in FINGER:
    a, d = W_ + q, unit(q)
    g = tube([a + d * .0, a + d * .035, a + d * .068 + V(0, 0, -.012), a + d * .088 + V(0, 0, -.034)], [.0235, .021, .015, .0085], 14, 4, sharp=180)
    m.add(g.grad(HORN_D, HORN_L, d).use('bone').surface('smooth'), 'arm2.L', mirror=True)
for x, y in TOES + ((0, .115),):
    a, d = FT + V(x, y, .030), unit(V(x * .6, y, 0))
    g = tube([a - d * .004, a + d * .035, a + d * .070 + V(0, 0, .004), a + d * .100 + V(0, 0, -.018)], [.0265, .024, .017, .009], 14, 4, sharp=180)
    m.add(g.grad(HORN_D, HORN_L, d).use('bone').surface('smooth'), 'foot.L', mirror=True)

# vane at the end of the tail
g = fin([TAIL[-1] + V(0, -.20, 0), TAIL[-1] + V(.075, -.10, .01), TAIL[-1] + V(.125, .06, .02), TAIL[-1] + V(.07, .24, .05), TAIL[-1] + V(.004, .36, .08)],
        [TAIL[-1] + V(0, -.20, .0), TAIL[-1] + V(-.075, -.10, .01), TAIL[-1] + V(-.125, .06, .02), TAIL[-1] + V(-.07, .24, .05), TAIL[-1] + V(-.004, .36, .08)], .022, 18, 24, side=(0, -.1, 1))


def vane(p, n):
    c = ramp(p[:, 1], (.75, CORAL), (1.3, CORAL))
    w = np.interp(p[:, 1], [.76, .86, 1.02, 1.20, 1.32], [.0, .075, .125, .07, .0]) - np.abs(p[:, 0])
    c = over(c, ORANGE, edge(w - .026, .002))
    c = over(c, YELLOW, edge(w - .058, .002))
    return over(c, NAVY, edge(.008 - w, .002))


m.add(painted(g, vane), 'tail3')

# ================================================================ a short collar of thick fur: two even rows of locks

CA, CB = V(0, -.245, 1.665), V(0, -.105, 1.475)                 # axis of the neck here
ax = unit(CB - CA)


def lock(c, out_, down, ln, w, th_, col):
    """One plump lock that hugs the body and lifts a little at its point."""
    side = unit(np.cross(down, out_))
    t = np.linspace(0, 1, 12)
    pts = [c + down * ln * u + out_ * (.030 * math.sin(math.pi * min(u * 1.15, 1)) + .030 * u ** 3) for u in t]
    wd = w * np.array([.55, .78, .92, .99, 1.0, .97, .90, .79, .64, .46, .26, .03])
    g = tube(pts, np.stack([wd, np.minimum(wd, th_ * (1 - .55 * t))], 1), 11, 1, sharp=180, up=out_)
    s = g._p0()[:, 2] / ln
    g.col[:, :3] = ramp(s, (0, col[0]), (.55, col[1]), (.80, col[2]), (1, col[3]))
    return g


gs = []
for row, (n_, u, ln, w) in enumerate(((16, 1.02, .235, .074), (15, .52, .215, .066), (13, .08, .17, .056))):
    for i in range(n_):
        a = 2 * math.pi * (i + .5 * (row % 2)) / n_
        side, fwd = V(1, 0, 0), unit(np.cross(ax, V(1, 0, 0)))
        d = side * math.sin(a) + fwd * math.cos(a)
        c0 = CA + (CB - CA) * u
        p_, no = cast(field, c0, d, .5)
        dn = unit(ax - no * (ax @ no) + V(0, 0, -.25) + d * .10)
        dn = unit(dn - no * (dn @ no) * .8)
        q_, n2_ = cast(field, c0 + ax * ln * .8, d, .6)
        dn = unit(q_ + n2_ * .015 - p_) if np.linalg.norm(q_ - p_) < .45 else dn
        gs.append(lock(p_ - no * .012, unit(no + d * .3), dn, ln, w, .042, ('#d99a55', CREAM_D, CREAM, '#ffffff') if row < 2 else (CREAM_D, CREAM, '#fff8e4', '#ffffff')))
g = merge(gs)
g.w = None
m.add(g.surface('smooth'), bones=['chest', 'neck1'], power=3)

# ================================================================ gear: gold bands

for bone, a, b, at, r in (('arm2.L', E_, W_, .34, .066), ('arm2.L', E_, W_, .47, .063), ('leg2.L', KNEE, ANK, .42, .063), ('leg2.L', KNEE, ANK, .54, .057)):
    m.add(band(a, b, at, r, .034, (GOLD_D, GOLD_L), n=34).use('metal'), bone, mirror=True)
g = lathe([(0, .030), (.018, .028), (.030, .018), (.034, 0), (.030, -.012), (0, -.012)], 24, 2, sharp=180).paint(CORAL)
p_, no = cast(field, V(0, -.10, 1.36), V(0, -1, .12), .5)

# ================================================================ motion

STANCE = dict(hips=(0, .02, -.05, 4, 0, 0), chest=(2, 0, 0), neck=(-4, 0, 0), head=(6, 0, 0), jaw=(0,), lid=(0,), tail=(8, 0),
              wl=(10, 12, 0), wr=(10, 12, 0), el=(14, -6, 0), er=(14, -6, 0), gl=(-7, 9, 0), gr=(-7, 9, 0),       # shoulder, elbow, finger: up, back, twist
              fl=(.225, .06, 0, 12, 0, 0), fr=(-.225, .06, 0, -12, 0, 0), hang=(0,))
SWING = [('tail1', .20, .66, 0, 4, 0, 'x', 0, 30), ('tail2', .17, .70, 0, 6, .7, 'x', 6, 34), ('tail3', .15, .72, 0, 9, 1.4, 'x', 10, 36),
         ('crest1', .45, .50, 0, .6, 0, 'x', 0, 8), ('crest2', .30, .60, 0, 1.6, .8, 'x', 0, 14)] + \
        [(b + q, .24, .64, 0, 4, ph, 'z' if 0 else 'y', 0, 24) for q in ('.L', '.R') for b, ph in (('ma', .3), ('mb', .9), ('mc', 1.5))]
LIDAX = unit(V(0, -1, 0) - LOOK * -LOOK[1])
HANG = V(.17, .42, .42)                                                    # where a foot hangs in the air, from the hips' own place


def solve(c):
    B = Body()
    B.set('root')
    B.set('hips', quat(c['hips'][3:]), c['hips'][:3])
    B.set('chest', quat(c['chest']))
    H = quat(c['head'])
    N = B.R['chest'] @ quat(c['neck'])
    B.aim('neck1', B.R['chest'].slerp(N, .6))
    B.aim('neck2', N.slerp(H, .45))
    B.aim('head', H)
    B.set('jaw', quat((c['jaw'][0], 0, 0)))
    for q, sg, w, e, g_, f in (('.L', 1, 'wl', 'el', 'gl', 'fl'), ('.R', -1, 'wr', 'er', 'gr', 'fr')):
        E3 = lambda r: quat((r[2], -sg * r[0], sg * r[1]))
        B.set('arm1' + q, E3(c[w]))
        B.set('arm2' + q, E3(c[e]))
        for b, k in (('fa', 1.0), ('fb', .8), ('fc', .8), ('fd', .7)):
            B.set(b + q, E3(c[g_] * k))
        B.set('lid' + q, turn((LIDAX[0], sg * LIDAX[1], sg * LIDAX[2]), sg * c['lid'][0]))
        x, y, z, yaw, pitch, roll = c[f]
        F = quat((pitch, roll, yaw))
        t = V(x, y, z) + V(0, .06, ANK[2])
        t = t + np.array(quat((0, 0, yaw)) @ Vector((0, -.10, -ANK[2]))) - np.array(F @ Vector((0, -.10, -ANK[2]))) + V(0, 0, 0)
        h = float(np.clip(c['hang'][0], 0, 1))
        if h > 0:
            th_ = B.at('hips', V(sg * HANG[0], HANG[1], HANG[2]))
            t, F = t * (1 - h) + th_ * h, F.slerp(B.R['hips'] @ quat((48, 0, 0)), h)
        kd = quat((0, 0, yaw)) @ Vector((sg * .30, -1, 0))
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, t, np.array(kd), V(0, 1, 0))
        B.aim('foot' + q, F)
    for i in range(1, 4):
        B.set(f'tail{i}', quat((c['tail'][0], 0, c['tail'][1])))
    for b in ('crest1', 'crest2'):
        B.set(b)
    for q in ('.L', '.R'):
        for b in ('ma', 'mb', 'mc'):
            B.set(b + q)
    return B


IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u = math.sin(w), (1 - math.cos(w)) / 2
    c['hips'] = c['hips'] + V(0, .006 * s, -.022 * u, 1.2 * u, 0, 0)
    c['chest'] = c['chest'] + V(-2.2 * u, 0, 0)
    c['neck'] = c['neck'] + V(2.5 * math.sin(w - .4), 0, 2 * s)
    c['head'] = c['head'] + V(1.5 * math.sin(w - .8), 0, 5 * math.sin(w - .5))
    for k in ('wl', 'wr'):
        c[k] = c[k] + V(6.5 * math.sin(w - .3), 0, 0)
    for k in ('el', 'er'):
        c[k] = c[k] + V(4 * math.sin(w - .8), 0, 0)
    for k in ('gl', 'gr'):
        c[k] = c[k] + V(2.6 * math.sin(w - 1.4), 0, 0)
    c['lid'] = c['lid'] + 55 * max(0, 1 - abs(f - 46) / 4)
    return c


make('idle', IDLE, {}, breathe, loop=True)

# ================================================================ effects: wind

WHITE, MINT, AQUA, WIND, DEEP = '#ffffff', '#c8fff0', '#6fe8e0', '#2fb6cf', '#177aa8'
TARGET = V(0, -6.25, 1.45)


def crescent(R_, w, a=74, n=44, cols=(WIND, AQUA, MINT, WHITE, WHITE), al=(0, .45, .8, 1, 1), lift=.10):
    """A blade of wind that flies towards -Y: white along the cutting edge, clear at the back. Pointed at both ends."""
    rows = []
    for t in np.linspace(-1, 1, n):
        q = math.radians(a) * t
        wd = w * (1 - abs(t) ** 2.4) ** .75 + .004
        d = V(math.sin(q), -math.cos(q), 0)
        rows.append([d * R_ + V(0, R_, 0) - d * wd * (1 - k) + V(0, 0, lift * k * (1 - t * t)) for k in (0, .35, .65, .88, 1)])
    return strip(rows, cols, al)


def slash_x(at, ln, w):
    """The cross that the two blades leave behind, seen from above."""
    gs = []
    for sg in (1, -1):
        d = unit(V(sg, -.62, .0))
        for k, c0, c1, al, h in ((1.0, WIND, AQUA, .75, 0), (.92, MINT, WHITE, 1, .02), (.80, WHITE, WHITE, 1, .04)):
            q = V(0, 0, h + .012 * (sg + 1))
            gs.append(tongue([at - d * ln * k + q, at - d * ln * .3 * k + q, at + d * ln * .3 * k + q, at + d * ln * k + q], [0, w * (k - .72) * 3.2, w * (k - .72) * 3.2, 0], c0, c1, al, al, flat=.35, sides=10))
    return merge(gs)


ATT, HIT, BEAT = 72, 42, 33
UPW = dict(wl=(43, 26, 0), wr=(43, 26, 0), el=(4, 10, 0), er=(4, 10, 0), gl=(-3, 13, 0), gr=(-3, 13, 0))
DNW = dict(wl=(-34, -16, -8), wr=(-34, -16, -8), el=(-10, -8, 0), er=(-10, -8, 0), gl=(-10, -2, 0), gr=(-10, -2, 0))
A = {
    7: dict(hips=(0, .10, -.24, 14, 0, 0), chest=(6, 0, 0), neck=(-8, 0, 0), head=(12, 0, 0), wl=(36, 20, 0), wr=(36, 20, 0), el=(8, 4, 0), er=(8, 4, 0), gl=(-3, 10, 0), gr=(-3, 10, 0), hang=(0,)),
    10: dict(hips=(0, .08, -.25, 14, 0, 0), **UPW, hang=(0,)),
    14: dict(hips=(0, .02, .30, 4, 0, 0), chest=(0, 0, 0), neck=(-10, 0, 0), head=(-4, 0, 0), **DNW, hang=(.75,), tail=(30, 0)),
    17: dict(hips=(0, .02, .72, 2, 0, 0), wl=(-28, -8, 0), wr=(-28, -8, 0), hang=(1,)),
    22: dict(hips=(0, .06, 1.02, -4, 0, 0), chest=(-6, 0, 0), head=(-2, 0, 0), **UPW, hang=(1,), tail=(16, 0)),
    # he folds: wings high and closed, head low, coiled
    28: dict(hips=(0, .20, 1.34, -16, 0, 0), chest=(-14, 0, 0), neck=(8, 0, 0), head=(16, 0, 0), jaw=(0,), wl=(44, 46, 0), wr=(44, 46, 0), el=(2, 10, 0), er=(2, 10, 0), gl=(-4, 20, 0), gr=(-4, 20, 0), hang=(1,), tail=(22, 0)),
    30: dict(hips=(0, .22, 1.36, -18, 0, 0), chest=(-15, 0, 0), neck=(8, 0, 0), head=(16, 0, 0), wl=(47, 45, 0), wr=(47, 45, 0), el=(3, 9, 0), er=(3, 9, 0), gl=(-4, 20, 0), gr=(-4, 20, 0), hang=(1,)),
    BEAT: dict(hips=(0, -.16, 1.24, 24, 0, 0), chest=(16, 0, 0), neck=(-6, 0, 0), head=(-10, 0, 0), jaw=(22,), wl=(4, -34, -14), wr=(4, -34, -14), el=(4, -10, 0), er=(4, -10, 0), gl=(12, 0, 0), gr=(12, 0, 0), hang=(1,), tail=(-6, 0)),
    36: dict(hips=(0, -.30, 1.16, 30, 0, 0), chest=(18, 0, 0), neck=(-14, 0, 0), head=(-10, 0, 0), jaw=(26,), wl=(-36, -44, -18), wr=(-36, -44, -18), el=(-12, -14, 0), er=(-12, -14, 0), gl=(-12, -5, 0), gr=(-12, -5, 0), hang=(1,), tail=(-14, 0)),
    43: dict(hips=(0, -.26, 1.12, 26, 0, 0), chest=(16, 0, 0), neck=(-12, 0, 0), head=(-10, 0, 0), jaw=(20,), wl=(-30, -38, -14), wr=(-30, -38, -14), el=(-10, -12, 0), er=(-10, -12, 0), gl=(-10, -3, 0), gr=(-10, -3, 0), hang=(1,), tail=(-4, 0)),
    50: dict(hips=(0, -.04, .94, 6, 0, 0), chest=(2, 0, 0), neck=(-6, 0, 0), head=(4, 0, 0), jaw=(0,), wl=(34, 14, 0), wr=(34, 14, 0), el=(12, 0, 0), er=(12, 0, 0), gl=(5, 10, 0), gr=(5, 10, 0), hang=(1,), tail=(14, 0)),
    56: dict(hips=(0, .02, .38, 0, 0, 0), chest=(-4, 0, 0), wl=(26, 10, 0), wr=(26, 10, 0), el=(12, -2, 0), er=(12, -2, 0), gl=(8, 10, 0), gr=(8, 10, 0), hang=(.55,)),
    60: dict(hips=(0, .04, -.04, 6, 0, 0), wl=(30, 14, 0), wr=(30, 14, 0), hang=(0,)),
    63: dict(hips=(0, .06, -.19, 11, 0, 0), chest=(6, 0, 0), head=(9, 0, 0), wl=(22, 16, 0), wr=(22, 16, 0), hang=(0,)),
}


def gusts(K, name, at, f0, spread, n=6, r=.9, w=.075):
    """Air pushed aside: short curved streaks that run out over the ground."""
    b = fxb(name, at)
    gs = []
    for i in range(n):
        a0 = 2 * math.pi * i / n
        pts = [at + V(q * math.cos(a0 + u), q * math.sin(a0 + u), .03 + .10 * u) for q, u in ((r * .45, 0), (r * .72, .28), (r * .95, .62), (r * 1.08, 1.0))]
        gs.append(tongue(pts, [0, w, w * .8, 0], AQUA, WHITE, .7, 1, flat=.5))
    m.add(merge(gs), b)
    play(K, b, (f0, 0, (0, 0, 0)), (f0 + 2, .7, (0, 0, 14)), (f0 + 5, spread * .85, (0, 0, 34)), (f0 + 8, spread, (0, 0, 50)), (f0 + 11, 0, (0, 0, 64)))


def attack_fx(B):
    K = {}
    gusts(K, 'lift1', V(0, .05, .02), 11, 1.5)
    gusts(K, 'lift2', V(0, .05, .05), 15, 1.15, 5, .8, .06)
    # air gathers above him while he folds
    c0 = B[29].at('chest', V(0, .1, 2.3))
    b = fxb('gather', c0)
    gs = []
    for i in range(5):
        a0 = 2 * math.pi * i / 5
        t = np.linspace(0, 1, 7)
        gs.append(tongue([c0 + V(q * math.cos(a0 + 2.0 * u), q * math.sin(a0 + 2.0 * u), .25 * (1 - u)) for q, u in zip(1.45 - 1.05 * t, t)], [0, .03, .05, .06, .055, .035, 0], AQUA, WHITE, .45, 1, flat=.5))
    m.add(merge(gs), b)
    play(K, b, (22, 0), (25, 1.0, (0, 0, 60)), (28, .85, (0, 0, 150)), (30, .6, (0, 0, 230)), (32, 0, (0, 0, 290)))
    # two blades leave the wings and cross on the target
    for sg, nm in ((1, 'L'), (-1, 'R')):
        p0 = V(sg * 1.55, -1.05, 2.0)
        aim_ = TARGET + V(-sg * .22, 0, .04 * sg)
        d = unit(aim_ - p0)
        yaw = math.degrees(math.atan2(d[0], -d[1]))
        dn = math.degrees(math.asin(-d[2]))
        o = V(0, 0, 0)
        b = fxb('blade' + nm, p0)
        g = merge([crescent(1.10, .52), *[tongue([V(sx * x, y, .02), V(sx * (x + .06), y + .5, .02), V(sx * (x + .02), y + 1.25, .03)], [0, w, 0], WHITE, AQUA, 1, .2, flat=.6)
                                          for sx in (1, -1) for x, y, w in ((1.02, .95, .055),)]])
        g.move(*p0)
        m.add(g, b)
        R_ = lambda roll: euler(quat((0, 0, yaw)) @ quat((dn, 0, 0)) @ quat((0, roll, 0)))
        ks = [(BEAT - 1, 0, R_(sg * 38), (0, .5, .35))]
        for f, s in ((BEAT + 1, .72), (BEAT + 3, .95), (BEAT + 6, 1.12), (HIT, 1.22)):
            u = (f - BEAT) / (HIT - BEAT)
            ks.append((f, s, R_(sg * (38 - 14 * u)), tuple((aim_ - p0) * u)))
        ks.append((HIT + 1, 0, R_(sg * 24), tuple((aim_ - p0) * 1.04)))
        play(K, b, *ks)
    # the cut
    T_ = TARGET + V(0, 0, .05)
    b = fxb('cross', T_)
    m.add(slash_x(T_, 1.75, .27), b)
    play(K, b, (HIT - 1, 0), (HIT, (.75, .75, 1)), (HIT + 2, 1.08), (HIT + 5, (1.16, 1.16, .8)), (HIT + 7, (1.0, 1.0, .5)), (HIT + 9, 0))
    lanes, al = (WIND, AQUA, MINT, WHITE, WHITE), (0, .6, .9, 1, .95)
    shock(K, 'ringa', T_ - V(0, 0, .1), (0, 0, 1), HIT, HIT + 12, .5, 1.75, .30, .08, lanes, al, .05)
    shock(K, 'ringb', V(0, TARGET[1], .05), (0, 0, 1), HIT + 3, HIT + 15, .6, 2.1, .24, .07, (DEEP, WIND, AQUA, WHITE, WHITE), al, .05)
    b = fxb('swirl', T_)
    gs = []
    for i in range(8):
        a0 = 2 * math.pi * i / 8
        t = np.linspace(0, 1, 6)
        gs.append(tongue([T_ + V((.35 + .95 * u) * math.cos(a0 + 1.3 * u), (.35 + .95 * u) * math.sin(a0 + 1.3 * u), .35 * u) for u in t], [0, .05, .075, .07, .045, 0], AQUA, WHITE, .8, 1, flat=.5))
    m.add(merge(gs), b)
    play(K, b, (HIT, 0), (HIT + 2, .8, (0, 0, 20)), (HIT + 5, 1.15, (0, 0, 60)), (HIT + 9, 1.3, (0, 0, 95)), (HIT + 12, 0, (0, 0, 115)))
    for i in range(6):                                        # leaf-shaped scraps of wind whirl away
        a = 2 * math.pi * i / 6 + .3
        d = V(math.cos(a), math.sin(a), .55 + .25 * (i % 2))
        b = fxb(f'scrap{i}', T_)
        m.add(tongue([T_ + V(-.16, 0, 0), T_ + V(0, .04, .02), T_ + V(.18, 0, 0)], [0, .062, 0], SUN[i % 3], CREAM, 1, 1, flat=.4), b)
        ks = [(HIT, 0)]
        for f in (2, 5, 9, 13):
            p = d * (1.9 * (1 - math.exp(-f / 6))) + V(0, 0, -.005 * f * f)
            ks.append((HIT + f, 1.0 if f < 12 else .7, (14 * f, 9 * f, 30 * f), tuple(p)))
        ks.append((HIT + 16, 0, (224, 144, 480), tuple(d * 1.8 + V(0, 0, -1.2))))
        play(K, b, *ks)
    gusts(K, 'land', V(0, .05, .02), 59, 1.3, 6, .8, .065)
    return K


SUN = (YELLOW, ORANGE, CORAL)
make('attack', ATT, A, fx=attack_fx, turns=1.5, hit=HIT)

DEF = 66
WRAP = dict(hips=(0, .06, -.12, 4, 0, 0), chest=(4, 0, 0), neck=(16, 0, 0), head=(26, 0, 0), wl=(24, -50, -50), wr=(24, -50, -50), el=(-32, -14, 0), er=(-32, -14, 0), gl=(-26, -8, 0), gr=(-26, -8, 0), tail=(-10, 0), lid=(10,))
SHUT = dict(WRAP, hips=(0, .11, -.18, 6, 0, 0), wl=(24, -55, -52), wr=(24, -55, -52), lid=(40,))
D = {
    5: dict(hips=(0, .02, -.02, 0, 0, 0), wl=(28, 6, 0), wr=(28, 6, 0), el=(10, -4, 0), er=(10, -4, 0), gl=(-2, 8, 0), gr=(-2, 8, 0)),
    12: WRAP, 19: WRAP, 22: SHUT, 28: WRAP, 34: WRAP, 37: SHUT, 43: WRAP, 47: WRAP,
    53: dict(hips=(0, -.02, .03, 0, 0, 0), chest=(-8, 0, 0), neck=(-8, 0, 0), head=(-6, 0, 0), jaw=(18,), wl=(34, 6, 0), wr=(34, 6, 0), el=(14, 0, 0), er=(14, 0, 0), gl=(6, 9, 0), gr=(6, 9, 0), tail=(20, 0), lid=(0,)),
    58: dict(jaw=(0,)),
}


def ribbon(a0, turns_, r0, r1, z0, z1, w, cols, al, n=46):
    """A band of wind that climbs round him, pointed at both ends."""
    rows = []
    for t in np.linspace(0, 1, n):
        a, r, z = a0 + turns_ * 2 * math.pi * t, r0 + (r1 - r0) * t ** .8, z0 + (z1 - z0) * t
        wd = w * math.sin(math.pi * min(max(t, .004), .996)) ** .7
        d = V(math.cos(a), math.sin(a), 0)
        rows.append([d * (r + .30 * k * wd) + V(0, .04, z + k * wd) for k in (-1, -.45, .1, .6, 1)])
    return strip(rows, cols, al)


def defend_fx(B):
    K = {}
    o = V(0, .04, .02)
    lanes, al = (DEEP, WIND, AQUA, WHITE, WHITE), (0, .45, .75, 1, .9)
    grow = lambda lag: [(8 + lag, (.6, .6, .05)), (11 + lag, (1.05, 1.05, .75)), (14 + lag, (1, 1, 1.03)), (20, 1), (22, (.93, .93, .97)), (25, (1.08, 1.08, 1.02)), (29, 1), (35, 1), (37, (.92, .92, .97)), (40, (1.09, 1.09, 1.03)), (45, 1), (48, (1.10, 1.10, 1.05)), (50, (1.3, 1.3, .9)), (52, 0)]
    for nm, lag, rate, specs in (('helixa', 0, 15, [(0, .80, .72, 1.18, .10, 2.05, .20), (2.09, .80, .72, 1.18, .10, 2.05, .20), (4.19, .80, .72, 1.18, .10, 2.05, .20)]),
                                 ('helixb', 2, 22, [(1.0, .60, 1.05, 1.42, .45, 1.60, .13), (1.0 + math.pi, .60, 1.05, 1.42, .45, 1.60, .13)])):
        b = fxb(nm, o)
        m.add(merge([ribbon(q[0], q[1], *q[2:6], q[6], lanes, al) for q in specs]), b)
        play(K, b, (7 + lag, 0), *[(f, s, (0, 0, rate * (f - 8))) for f, s in grow(lag)])
    b = fxb('foot', o)                                        # the foot of the whirlwind
    gs = [tongue([o + V(q * math.cos(a0 + 1.9 * u), q * math.sin(a0 + 1.9 * u), .05 + .08 * u) for q, u in zip(1.30 - .75 * np.linspace(0, 1, 7), np.linspace(0, 1, 7))], [0, .045, .075, .085, .07, .04, 0], AQUA, WHITE, .6, 1, flat=.5) for a0 in np.arange(6) * math.pi / 3]
    m.add(merge(gs), b)
    play(K, b, (7, 0), *[(f, s if np.isscalar(s) else (s[0], s[1], 1), (0, 0, 13 * (f - 8))) for f, s in grow(0)[:-1]], (52, 0))
    for i in range(6):                                        # scraps of sunset ride on the wind
        a, z, r = 2 * math.pi * i / 6, .5 + .28 * i, 1.28 + .05 * (i % 2)
        p = V(r * math.cos(a), r * math.sin(a), z)
        t_ = V(-math.sin(a), math.cos(a), .15)
        b = fxb(f'leaf{i}', V(0, .04, z))
        m.add(tongue([p - t_ * .17 - V(p[0], p[1], 0) * .012, p + V(0, 0, .02), p + t_ * .19 - V(p[0], p[1], 0) * .012], [0, .062, 0], SUN[i % 3], CREAM, 1, 1, flat=.45), b)
        play(K, b, (9 + i % 3, 0), (13 + i % 3, 1, (0, 0, 18 * 5)), *[(f, 1, (0, 0, 18 * (f - 8)), (0, 0, .10 * math.sin(f * .3 + i))) for f in range(18, 48, 6)], (50, 0, (0, 0, 18 * 42)))
    # two blows break on the whirlwind: they bend round it and rings run out
    for i, (f0, sg) in enumerate(((21, 1), (36, -1))):
        p = V(sg * .18, -1.12, 1.25)
        b = fxb(f'blow{i}', p)
        m.add(tongue([p + V(sg * .05, -1.5, .5), p + V(0, -.7, .22), p], [0, .060, 0], CORAL, WHITE, .3, 1, flat=.8), b)
        play(K, b, (f0 - 4, 0, (0, 0, 0), (0, -1.6, .5)), (f0 - 2, 1, (0, 0, 0), (0, -.8, .25)), (f0, .9), (f0 + 2, 0))
        b = fxb(f'bend{i}', p)
        gs = []
        for s2 in (1, -1):
            a = np.linspace(0, 1.75, 7)
            gs.append(tongue([V(s2 * 1.42 * math.sin(q) + p[0] * (1 - q / 1.75), .04 - 1.30 * math.cos(q), 1.25 + .16 * s2 * q) for q in a], [0, .06, .085, .08, .06, .035, 0], WHITE, AQUA, 1, .6, flat=.6))
        m.add(merge(gs), b)
        play(K, b, (f0, 0), (f0 + 2, .85), (f0 + 5, 1.1), (f0 + 7, 1.12), (f0 + 9, 0))
        n_ = unit(V(0, -.62, .78))
        shock(K, f'hit{i}r', p + V(0, -.12, .1), n_, f0, f0 + 9, .15, .85, .16, .05, (WIND, AQUA, WHITE, WHITE, WHITE), (0, .7, 1, 1, 1), .02, 44)
        b = fxb(f'gleam{i}', p + V(0, -.12, .1))
        c = p + V(0, -.12, .1)
        side, upv = V(1, 0, 0), np.cross(n_, V(1, 0, 0))
        gs = [tongue([c, c + q * .10, c + q * (.46 if j % 2 == 0 else .32)], [0, .055, 0], WHITE, MINT, 1, 1, flat=1) for j in range(4) for q in [side * math.cos(j * math.pi / 2 + .4) + upv * math.sin(j * math.pi / 2 + .4)]]
        m.add(merge(gs + [ball(.09, 16, 10).paint(WHITE, 1).move(*c).use('fx')]), b)
        play(K, b, (f0 - 1, 0), (f0 + 1, 1.1), (f0 + 4, .9, euler(turn(n_, 20))), (f0 + 6, 0, euler(turn(n_, 40))))
    gusts(K, 'burst', V(0, .05, .05), 49, 1.75, 7, .95, .075)
    return K


make('defend', DEF, D, fx=defend_fx, turns=1.5, guard=(12, 48))

# ================================================================ summon: the cloak opens, and it was wings

SUM = 62
S = {
    0: SHUT, 12: dict(SHUT, lid=(8,)),
    16: dict(SHUT, hips=(0, .10, -.21, 8, 0, 0), lid=(0,)),
    25: dict(hips=(0, .0, .02, -8, 0, 0), chest=(-10, 0, 0), neck=(-14, 0, 0), head=(-18, 0, 0), jaw=(24,), wl=(24, -2, 0), wr=(24, -2, 0), el=(10, -10, 0), er=(10, -10, 0), gl=(1, -2, 0), gr=(1, -2, 0), tail=(20, 0), lid=(0,)),
    33: dict(hips=(0, .0, .01, -9, 0, 0), chest=(-11, 0, 0), neck=(-15, 0, 0), head=(-20, 0, 8), jaw=(28,), wl=(30, 4, 0), wr=(30, 4, 0), el=(13, -8, 0), er=(13, -8, 0), gl=(3, 0, 0), gr=(3, 0, 0), tail=(16, 0)),
    42: dict(hips=(0, .0, -.0, -7, 0, 0), chest=(-9, 0, 0), neck=(-12, 0, 0), head=(-14, 0, -6), jaw=(24,), wl=(24, 2, 0), wr=(24, 2, 0), el=(12, -8, 0), er=(12, -8, 0), gl=(0, 2, 0), gr=(0, 2, 0), tail=(12, 0)),
    52: dict(hips=(0, .03, -.09, 6, 0, 0), chest=(3, 0, 0), neck=(-4, 0, 0), head=(8, 0, 0), jaw=(2,), wl=(5, 12, 0), wr=(5, 12, 0), tail=(6, 0)),
}


def summon_fx(B):
    K = {}
    replay(K, 'burst', 20 - 49)
    replay(K, 'lift2', 26 - 15)
    return K


make('summon', SUM, S, fx=summon_fx, turns=1.5)

if __name__ == '__main__':
    m.finish(ao=.22, card=dict(clip='attack', frame=34, yaw=38, pitch=12, zoom=1.2, shift=(-.05, -.075)))
