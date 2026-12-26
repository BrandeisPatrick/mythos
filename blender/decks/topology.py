"""The shared parts and painters of the deck Topology: dragons whose body is one shape of mathematics.

* Way      a curve with frames, by arc length. s = 0 is the skull, s = L the tip of the tail; it runs on before and behind, so that a body can glide
           along it. T points on towards larger s (to the tail), N out of the back, B = the left side.
* sweep    a skin around a Way. Its own coordinates are the two directions of the surface: t.z = metres along, atan2(t.y, t.x) = round.
* sheet    any surface x(u, v) with own coordinates (u, v): Enneper, helicoid, bottle.
* Topo     Monster with skinning by numbers, and clips written as poses of the Way.
* skin     the painter: violet black above, a white stream that winds once or more round the shape, the net of lines, nodes where they cross.
* head     one head for all, in three sizes; the mark of the family is on its brow.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

NIGHT, VIOLET, IRIS, LILAC, WHITE, MINT, DEEP = '#150d2e', '#2a1f4f', '#4b3a92', '#b3a4ec', '#f6f3ff', '#3dffc0', '#0b0719'
PI, TAU = math.pi, 2 * math.pi
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def turn(x=0, y=0, z=0):
    return np.array(Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_matrix())


def about(axis, deg):
    return np.array(Matrix.Rotation(math.radians(deg), 3, Vector(axis)))


def hermite(p0, t0, p1, t1, n=60):
    """A soft bridge from p0 (leaving along t0) to p1 (arriving along t1). The lengths of t0 and t1 say how far it holds its course."""
    t = np.linspace(0, 1, n)[:, None]
    p0, t0, p1, t1 = (np.asarray(q, float) for q in (p0, t0, p1, t1))
    return (2 * t ** 3 - 3 * t ** 2 + 1) * p0 + (t ** 3 - 2 * t ** 2 + t) * t0 + (3 * t ** 2 - 2 * t ** 3) * p1 + (t ** 3 - t ** 2) * t1


class Way:
    def __init__(w, ahead, body, behind=None, up=(0, 0, 1), step=.01, smooth=0, normals=None, end=None, bends=(), reach=.42):
        """ahead: points that lead on from the skull (first = farthest), body: skull to tail, behind: on from the tail. All run the same way.
        bends: points where neck or tail joins the shape; the way is rounded there, `reach` metres to each side, and stays exact elsewhere.
        end: the way the back looks at the tail; the frames turn towards it evenly."""
        P = [np.asarray(q, float) for q in (ahead, body, behind) if q is not None and len(q)]
        P = [P[0]] + [q[1:] if np.linalg.norm(q[0] - p[-1]) < 1e-6 else q for p, q in zip(P, P[1:])]
        cut = np.asarray(body, float)[0]
        p = np.vstack(P)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        n = int(d[-1] / step) + 1
        at = np.linspace(0, d[-1], n)
        q = np.stack([np.interp(at, d, p[:, k]) for k in range(3)], 1)
        if smooth:
            for _ in range(smooth):
                q[1:-1] = q[1:-1] * .5 + (q[2:] + q[:-2]) * .25
        for b in bends:
            i = np.argmin(np.linalg.norm(q - np.asarray(b, float), axis=1))
            near = (np.exp(-((np.arange(n) - i) * step / reach) ** 2))[1:-1, None]
            for _ in range(900):
                q[1:-1] += near * ((q[2:] + q[:-2]) * .5 - q[1:-1]) * .9
        w.P = q
        w.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        i0 = int(np.argmin(np.linalg.norm(q - cut, axis=1)))
        last = np.asarray(body, float)[-1]
        i1 = i0 + int(np.argmin(np.linalg.norm(q[i0 + n // 10:] - last, axis=1))) + n // 10 if behind is not None and len(behind) else n - 1
        w.s -= w.s[i0]
        w.L = float(w.s[i1])
        w.T = unit(np.gradient(q, axis=0))
        N = np.zeros_like(q)
        if normals is not None:
            N = unit(normals(q, w.T))
        else:
            u = np.asarray(up, float)
            N[i0] = unit(u - w.T[i0] * (u @ w.T[i0]))
            for rng, st in ((range(i0 + 1, n), -1), (range(i0 - 1, -1, -1), 1)):
                for i in rng:
                    a = N[i + st] - w.T[i] * (N[i + st] @ w.T[i])
                    N[i] = a / np.linalg.norm(a)
        if end is not None:
            a = np.asarray(end, float) - w.T[i1] * (np.asarray(end, float) @ w.T[i1])
            g = math.atan2(np.dot(np.cross(N[i1], a), w.T[i1]), N[i1] @ a)
            g = (g + PI / 2) % PI - PI / 2                                     # a band looks the same turned half round
            h = smoothstep(w.s, 0, w.L)[:, None] * g
            N = N * np.cos(h) + np.cross(w.T, N) * np.sin(h)
        w.N, w.B = N, np.cross(w.T, N)
        w.period = None

    def at(w, s):
        """-> points, frames (.., 3, 3) with columns B, T, N."""
        s = np.asarray(s, float)
        if w.period:
            s = np.mod(s, w.period)
        g = lambda a: np.stack([np.interp(s, w.s, a[:, k]) for k in range(3)], -1)
        P, T, N = g(w.P), unit(g(w.T)), g(w.N)
        N = unit(N - T * np.sum(N * T, -1, keepdims=True))
        return P, np.stack([np.cross(T, N), T, N], -1)


def sweep(way, radius, s0, s1, n=200, sides=28, section=None, nose=0, tail=0):
    """Skin round the way from s0 to s1. radius(s) -> (n,) or (n, 2) for side and back. section(a) -> (side, back) of a unit outline.
    nose, tail: metres over which an end is rounded off."""
    s = np.linspace(s0, s1, n)
    P, F = way.at(s)
    r = np.asarray(radius(s), float)
    r = np.stack([r, r], 1) if r.ndim == 1 else r
    if nose:
        r = r * np.sqrt(np.clip(1 - (1 - np.clip((s - s0) / nose, 0, 1)) ** 2, 1e-6, 1))[:, None]
    if tail:
        r = r * np.sqrt(np.clip(1 - (1 - np.clip((s1 - s) / tail, 0, 1)) ** 2, 1e-6, 1))[:, None]
    a = np.linspace(0, TAU, sides, endpoint=False)
    sec = np.stack([np.sin(a), np.cos(a)], 1) if section is None else section(a)
    v = P[:, None] + F[:, None, :, 0] * (sec[None, :, :1] * r[:, None, :1]) + F[:, None, :, 2] * (sec[None, :, 1:] * r[:, None, 1:])
    own = np.stack([np.broadcast_to(.3 * np.sin(a), (n, sides)), np.broadcast_to(.3 * np.cos(a), (n, sides)), np.broadcast_to(s[:, None], (n, sides))], -1)
    f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
    g = Geo(v.reshape(-1, 3), f, mat='bone', sharp=180)
    g.p0 = own.reshape(-1, 3)
    g.way_s = np.repeat(s, sides)
    c = v.mean(1)
    k = n // 2
    if np.dot(np.cross(v[k, 1] - v[k, 0], v[k + 1, 0] - v[k, 0]), v[k, 0] - c[k]) < 0:
        g.f = [q[::-1] for q in g.f]
    return cut(g.surface('smooth').tile('leather', plain=True), v, True)


def sheet(fn, u, v, own=1., thick=.0, wrap=False, mat='skin'):
    """The surface fn(U, V) -> (.., 3) over the values u, v. Own coordinates: (u, v) * own. thick: a number or fn(U, V) in metres (then two skins that close
    at the rim where it is 0)."""
    U, V = np.meshgrid(u, v, indexing='ij')
    X = np.asarray(fn(U, V), float)
    n, k = U.shape
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)[::-1] for i in range(n - 1) for j in range(k if wrap else k - 1)]
    p0 = np.stack([U * own, V * own, 0 * U], -1).reshape(-1, 3)
    if not callable(thick) and not thick:
        g = Geo(X.reshape(-1, 3), f, mat=mat, sharp=180)
        g.p0 = p0
        return cut(g.surface('smooth'), X, wrap)
    du, dv = np.gradient(X, axis=0), np.gradient(X, axis=1)
    nn = unit(np.cross(du, dv))
    t = (thick(U, V) if callable(thick) else np.full(U.shape, thick))[..., None] / 2
    a, b = X + nn * t, X - nn * t
    m = n * k
    rim = [i * k for i in range(n)] + [(n - 1) * k + j for j in range(1, k)] + [i * k + k - 1 for i in range(n - 2, -1, -1)] + [j for j in range(k - 2, 0, -1)]
    side = [(rim[i], rim[i - 1], rim[i - 1] + m, rim[i] + m) for i in range(len(rim))]
    g = Geo(np.vstack([a.reshape(-1, 3), b.reshape(-1, 3)]), f + [tuple(i + m for i in q[::-1]) for q in f] + side, mat=mat, sharp=180)
    g.p0 = np.vstack([p0, p0 + (0, 0, .001)])
    return cut(g.surface('smooth'), X, wrap, twice=True)


# ---------------------------------------------------------------- pictures: a long body that crosses itself needs its own cut
# The kit unwraps by the direction of the faces; a knot then lies upon itself in the picture. So every part that comes as a grid of points brings its
# own cut: pieces of the grid laid flat, true in length. All the rest is unwrapped by the kit as always.

def cut(g, X, wrapped, piece=.9, wide=1.6, twice=False):
    """Notes on the part g, whose faces are the squares of the grid X (n, k, 3) in order, where they lie in the picture (metres)."""
    n, k = X.shape[:2]
    Y = np.concatenate([X, X[:, :1]], 1) if wrapped else X
    a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=2).mean(1))])
    b = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(Y, axis=1), axis=2), 1)], 1)
    m = Y.shape[1] - 1
    ca, cb = max(1, round(a[-1] / piece)), max(1, round(b[:, -1].max() / wide))
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij')
    pa, pb = np.minimum(i * ca // (n - 1), ca - 1), np.minimum(j * cb // m, cb - 1)
    b = b - b[:, -1:] / 2
    uv = np.stack([np.stack([a[p] + pa * 1., b[p, q] + pb * 1.], -1) for p, q in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))], 2).reshape(-1, 4, 2)
    corner = np.stack([np.stack([p, q % k], -1) for p, q in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))], 2).reshape(-1, 4, 2)
    g.cut = [{int(c[0]) * k + int(c[1]): tuple(w) for c, w in zip(cs, ws)} for cs, ws in zip(corner, uv)]
    if twice:
        g.cut += [{q + n * k: (w[0], w[1] + 40) for q, w in d.items()} for d in g.cut]
    return g


class _Ops:
    """Stands in for bpy inside the kit for a moment and answers one call itself."""

    def __init__(s, real, way, fn):
        s.real, s.way, s.fn = real, way, fn

    def __getattr__(s, n):
        if s.way and n == s.way[0]:
            return s.fn if len(s.way) == 1 else _Ops(getattr(s.real, n), s.way[1:], s.fn)
        return getattr(s.real, n)


def unwrap(parts, body, args):
    bpy.ops.object.mode_set(mode='OBJECT')
    me = body.data
    mine, at, uv, first = np.zeros(len(me.polygons), bool), 0, {}, 0
    for pi, g in enumerate(parts):
        for q, d in enumerate(getattr(g, 'cut', None) or ()):
            mine[at + q] = True
            uv[at + q] = {v + first: (w[0], w[1] + 100 * pi) for v, w in d.items()}
        at, first = at + len(g.f), first + len(g.v)
    me.polygons.foreach_set('select', ~mine)
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.smart_project(**args)
    bpy.ops.object.mode_set(mode='OBJECT')
    lay = me.uv_layers.active.data
    for p, d in uv.items():
        for l in me.polygons[p].loop_indices:
            w = d.get(me.loops[l].vertex_index)
            lay[l].uv = w if w is not None else next(iter(d.values()))
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=args['island_margin'] * 1.5)


# ---------------------------------------------------------------- painters

def wrap(a):
    return (a + PI) % TAU - PI


STYLE = dict(line=.014)                                         # metres; Topo sets it by the rank of the monster (0.8 percent of its height)


def dice(i, j):
    """A number 0..1 for each crossing, always the same."""
    return np.abs(np.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1


def nodes(i, j, far, size, room, on=1.):
    """The lit crossings: every fifth, a third of them left out, and none like its neighbour (1 to 3 in size).
    room: metres to the next middle of a line, where the halo has to end. -> (mask, halo)"""
    h = dice(i, j)
    big = ((i * 2 + j) % 5 == 0) * (h > .3) * on
    size = np.asarray(size) * (.5 + 1.1 * ((h - .3) / .7) ** 2)
    return smoothstep(size - far, -.004, .004) * big, np.clip(1 - far / np.minimum(size * 3.2, room), 0, 1) ** 1.6 * big


def beads(t, a, da, sa, border, size, room, on=1.):
    """Lit nodes strung along the bank of the stream, one where every line of a crosses it. -> (mask, halo)"""
    far = np.hypot((a / da - np.round(a / da)) * da * sa, border)
    return t.soft(size - far, .004) * on, np.clip(1 - far / np.minimum(size * 2.6, room), 0, 1) ** 1.6 * on


def net(t, a, b, da, db, width=None, sa=1., sb=1.):
    """Lines where a / da and b / db are whole numbers. sa, sb: metres of one unit of a and b, so that all lines have one width.
    -> (mask of the lines, number of the line a, number of the line b, metres to the crossing)"""
    width = width or STYLE['line']
    x, y = a / da, b / db
    i, j = np.round(x), np.round(y)
    dx, dy = np.abs(x - i) * da * sa, np.abs(y - j) * db * sb
    return np.maximum(t.soft(width / 2 - dx, .003), t.soft(width / 2 - dy, .003)), i.astype(int), j.astype(int), np.hypot(dx, dy)


def lay(t, white, lines, node, border, tone=0., halo=None, focus=1.):
    """The one colouring of the family. white 0..1: the stream; border: metres from its bank (inside the white above 0); tone 0..1 lightens the dark side.
    focus 0..1: where the net is drawn in full."""
    d = np.clip(-border / .30, 0, 1)
    dark = t.ramp(d * .8 + (1 - np.clip(tone, 0, 1)) * .2, [(0, '#4d3a99'), (.30, '#372870'), (.65, VIOLET), (1, NIGHT)])
    pale = t.ramp(np.clip(border / .16, 0, 1), [(0, '#a898ea'), (.45, '#ddd4ff'), (1, WHITE)])
    t.paint(dark).paint(pale, white)
    t.shade(.55, t.hollow, '#2a0f5a')
    foot = 1 - smoothstep(t.wz, .35, 1.5)                                      # calmer and deeper towards the ground
    t.shade(.20, foot, '#3a2a8a')
    lines = lines * (.22 + .78 * focus) * (1 - .30 * foot)     # the net gathers at the bank; the heart of each colour rests
    t.paint('#7d68dc', lines * (1 - white) * .62).paint('#6a55c4', lines * white * .55)
    t.raise_(-.004, lines * (1 - (halo > .25) if halo is not None else 1.))
    q = STYLE['line'] * .62
    bank = t.soft(q - np.abs(border), .003)
    t.paint(MINT, bank).raise_(.006, t.soft(q * 1.5 - np.abs(border), .010))
    if halo is not None:
        t.paint('#1f9f92', halo * (1 - white) * .6).paint('#7fe9cf', halo * white * .6)
    t.paint('#c9ffec', node).raise_(.007, node)
    return t


def skin(radius, L, turns=1., phase=PI, half=1.2, every=.26, around=6, start=0., full=None):
    """Painter for a sweep(). The white stream is `half` (radians) wide to each side and winds `turns` times round the body from s = start to L."""
    def fn(t):
        s, v = t.z, np.arctan2(t.x, t.y)
        r = np.asarray(radius(np.clip(s, 0, L)), float)
        r = np.maximum(r.mean(1) if r.ndim == 2 else r, .02)
        c = phase + TAU * turns * smoothstep((s - start) / (L - start), 0, 1) if turns else phase
        d = wrap(v - c)
        slope = r * TAU * turns / (L - start) if turns else 0
        border = (half - np.abs(d)) * r / np.sqrt(1 + slope * slope)
        white = t.soft(border, .004)
        lines, i, j, far = net(t, s, d, every, TAU / around, None, 1., r)
        head = 1 - smoothstep(s, 0, L)                                         # the nodes grow towards the head, the net is full near it
        node, halo = beads(t, s, every, 1., border, r * (.06 + .16 * head), every * .48, (r > .07) * (d > 0))
        lines = lines * (r > .05)
        front = 1 - smoothstep(s, .30 * (full or L), .62 * (full or L))        # matt scales, not skin: they fade away behind the chest
        lay(t, white, lines, node, border, tone=np.cos(v) * .5 + .5, halo=halo, focus=1 - smoothstep(s, .24 * (full or L), .40 * (full or L)))
        if not STYLE.get('scales'):
            t.light(.16, np.clip(np.cos(v - .5), 0, 1) ** 6 * (1 - white), '#8f7cff')
            return
        z_ = STYLE['line'] * 4.4
        rel, rim, k_ = t.scales(v * r, s, z_)
        dk = (1 - white) * front * t.soft(-border - .03, .02) * (r > .06)
        t.shade(.16, k_ * dk, '#0b0719').shade(.55, rim * dk, '#0b0719').light(.12, smoothstep(rel, .55, .95) * dk, '#9a86f0').raise_(.007, rel * dk)
        t.light(.16, np.clip(np.cos(v - .5), 0, 1) ** 6 * (1 - white), '#8f7cff')
    return fn


def mark(t, x, y, at, size, colour=MINT, seen=1., base=None):
    """The sign of the family: a circle, a point at rest in its middle, and two lines of the net that cross there and bend away."""
    u, v = (x - at[0]) / size, (y - at[1]) / size
    w = lambda d, wide: t.soft((wide - d) * size, .003)
    rr = np.hypot(u, v)
    ring = w(np.abs(rr - .72), .085)
    arcs = np.maximum(w(np.abs(u - .42 * v * v * np.sign(v)), .06), w(np.abs(v + .42 * u * u * np.sign(u)), .06)) * (rr < .72) * (rr > .30)
    long = np.maximum(w(np.abs(u - .42 * v * v * np.sign(v)), .06 * np.clip(1.6 - rr, 0, 1)), 0) * (rr > .72) * (rr < 1.5)
    dot = w(rr, .20)
    m = np.clip(np.maximum.reduce([ring, arcs, dot, long]), 0, 1) * seen
    if base is not None:
        t.paint(base, w(rr, .80) * seen)
    t.paint(colour, m).raise_(.006, m)
    return m


# ---------------------------------------------------------------- the head: a slim wedge with a hard brow, nothing round on it

# y, keel, brow (half width, height), cheek (half width, height), lip (half width, height), underside. k = 1: about 1.35 long
SKULL = np.array([
    (.24, .200, .165, .130, .205, .000, .150, -.120, -.170), (.10, .245, .190, .180, .245, .015, .175, -.105, -.130), (-.08, .262, .212, .200, .262, .030, .192, -.085, -.085),
    (-.26, .245, .212, .188, .225, .035, .186, -.070, -.070), (-.42, .205, .180, .155, .178, .030, .166, -.062, -.062), (-.60, .160, .125, .122, .142, .022, .138, -.060, -.060),
    (-.80, .122, .085, .092, .112, .010, .112, -.066, -.062), (-.98, .100, .062, .070, .088, -.005, .088, -.080, -.066), (-1.10, .060, .042, .035, .060, -.030, .058, -.112, -.080), (-1.17, .000, .014, -.020, .022, -.060, .020, -.135, -.110)])
JAW = np.array([  # y, half width, top, half width low, bottom
    (.16, .050, -.112, .020, -.150), (.08, .146, -.112, .050, -.215), (-.06, .172, -.100, .058, -.232), (-.26, .166, -.082, .052, -.196), (-.46, .146, -.074, .046, -.172),
    (-.68, .118, -.074, .040, -.162), (-.88, .092, -.080, .036, -.180), (-1.00, .067, -.092, .028, -.232), (-1.06, .024, -.104, .012, -.222)])
JAW1 = np.array([  # y, half width, top, half width low, bottom
    (.16, .060, -.110, .030, -.150), (.08, .150, -.112, .080, -.225), (-.06, .176, -.100, .092, -.245), (-.26, .170, -.082, .080, -.205), (-.46, .148, -.074, .066, -.172),
    (-.68, .118, -.074, .052, -.155), (-.88, .092, -.080, .042, -.165), (-1.00, .066, -.092, .030, -.195), (-1.06, .024, -.104, .012, -.180)])
at_y = lambda t, c: (lambda y: np.interp(-np.asarray(y), -t[:, 0], t[:, c]))


def wedge(half, table, res=4):
    """A form through cross-sections with corners: half(row) -> the points of one half, from the keel down. Faces stay plain, corners are slightly rounded."""
    rows = spline(table, res)
    out = []
    for q in rows:
        h = np.array(half(q), float)
        ring_ = np.vstack([h, (h * (-1, 1))[-2:0:-1]])
        nxt = np.roll(ring_, -1, 0)
        pts = np.stack([ring_ + (nxt - ring_) * a for a in (.10, .5, .90)], 1).reshape(-1, 2)
        out.append(np.column_stack([pts[:, 0], np.full(len(pts), q[0]), pts[:, 1]]))
    g = forge._stitch(out, True, 180)
    g.p0 = g.v.copy()
    return g.use('bone', 180).surface('smooth')


def blade_paint(k, long, wide0, pale=True):
    """Horn and cheek blade: dark at the root, white, mint at the point, a lit line along the middle."""
    def fn(t):
        w = np.clip(t.z / (long * k), 0, 1)
        t.paint(t.ramp(w, [(0, NIGHT), (.10, VIOLET), (.20, '#8d7ade'), (.32, '#eae4ff'), (.80, WHITE), (1, '#8dffdc')] if pale else [(0, NIGHT), (.35, VIOLET), (.75, '#6d5ac4'), (1, '#d9d0ff')]))
        wide = np.maximum(wide0 * k * (1 - w * .8), .004)
        t.paint(MINT, t.soft(.011 * k - np.abs(t.x), .003) * smoothstep(w, .10, .20) * smoothstep(w, .97, .80)).raise_(-.004, t.soft(.011 * k - np.abs(t.x), .003))
        t.shade(.35, np.clip(np.abs(t.x) / wide - .45, 0, 1), '#2a0f5a').shade(.4, t.hollow, '#2a0f5a')
    return fn


ROOT = [(.080, -.66, .100), (.140, -.52, .142), (.196, -.38, .182), (.226, -.20, .212)]
HORNS = dict(                                                                  # how the horns go on behind the brow: each says what the body is
    swept=[(.262, .06, .275), (.300, .42, .355), (.300, .84, .420), (.250, 1.26, .420)],
    ring=[(.300, .06, .285), (.420, .36, .360), (.450, .74, .450), (.330, 1.10, .540), (.110, 1.32, .610)],                     # two sickles that all but close to a ring
    link=[(.250, .06, .300), (.190, .34, .450), (-.020, .64, .520), (-.250, .98, .500), (-.380, 1.36, .420)],               # crossed, each over the other
    wide=[(.310, .02, .240), (.440, .28, .320), (.580, .64, .470), (.620, 1.06, .720)],                                    # out and up, like the wings
    loop=[(.310, .06, .300), (.450, .32, .420), (.620, .64, .510), (.700, 1.00, .490), (.600, 1.34, .380)],                     # two wide sickles, the lying eight cut open
    back=[(.290, .10, .360), (.380, .42, .470), (.400, .74, .360), (.310, .90, .120), (.150, .80, -.020)])                  # back into the neck it comes from
WEARS = dict(swept='swept', three='swept', crown='swept', ribbon='swept', ring='ring', link='link', saddle='wide', eight='loop', back='back')


def horn_parts(k, kind, thin=1., grown=1.):
    way_ = np.array(ROOT + HORNS[WEARS[kind]])
    way_[4:] = way_[3] + (way_[4:] - way_[3]) * grown                          # the young have short horns
    n = len(way_)
    r = np.interp(np.linspace(0, 1, n), (0, .15, .32, .45, .72, 1), (.012, .036, .050, .056, .042, .0))
    if kind == 'back':
        r[-3:] = (.048, .040, .034)
    rr = np.stack([r * 1.25, r * .85], 1) * thin                               # broad and flat, with an edge
    if kind == 'ribbon':
        rr = np.stack([r * 1.9, r * .45], 1)
    out = []
    section = [(1, 0), (.55, .62), (0, 1), (-.55, .62), (-1, 0), (-.55, -.62), (0, -1), (.55, -.62)]
    for side in (1, -1) if kind == 'link' else (1,):
        w = way_ * (side, 1, 1) + (np.outer(smoothstep(np.arange(n), 4, 5.5) * (side < 0), (0, .02, .150)) if kind == 'link' else 0)
        g = tube(w, rr, 8, 6, section=section, twist=200 if kind == 'ribbon' else 0)
        out.append((g.use('bone', 180).surface('smooth').brush(blade_paint(k, g.p0[:, 2].max(), np.abs(g.p0[:, 0]).max())), 'head!' if kind == 'link' else 'head'))
    if kind in ('three', 'crown'):
        mid = {'three': [(0, -.36, .205), (0, -.10, .335), (0, .28, .500), (0, .72, .610), (0, 1.14, .620)],
               'crown': [(.085, -.16, .220), (.150, .06, .430), (.250, .34, .680), (.310, .70, .880), (.290, 1.10, .990)]}[kind]
        g = tube(mid, np.array([(.058, .070), (.050, .062), (.040, .050), (.026, .034), (0, 0)]) * thin, 8, 6, section=section)
        out.append((g.use('bone', 180).surface('smooth').brush(blade_paint(k, g.p0[:, 2].max(), np.abs(g.p0[:, 0]).max())), 'head'))
    return out


def head_parts(k=1., rank='medium', pale=False, wears='swept', keen=False, grown=1.):
    """The head at size k (about 1.35 k long), looking to -Y, neck joint at the origin. -> [(geo, 'head', 'jaw' or 'ear.L')]
    rank: small = shorter snout; boss = broader, longer cheek blades. pale: a white helm from the nose to the crown. wears: see HORNS.
    keen: longer eyes in a black socket, a stronger jaw with a full row below. Off for nodurath and trefyrn, which the owner chose without it."""
    J_ = JAW if keen else JAW1
    half = lambda q: [(0, q[1]), (q[2] * .52, q[1] - (q[1] - q[3]) * .30), (q[2], q[3]), (q[2] * .90, q[3] - .030), (q[4], q[5]), (q[6], q[7]), (q[6] * .72, q[8]), (0, q[8])]
    skull = wedge(half, SKULL)
    for sx in (1, -1):                                                         # the eye lies deep under the brow
        q = skull.v - (sx * .200, -.385, .085)
        w = np.exp(-((q[:, 1] / .13) ** 2 + (q[:, 2] / .055) ** 2)) * (np.sign(skull.v[:, 0]) == sx) * .034
        skull.v[:, 0] -= sx * w
    brow, lipz, lipx = at_y(SKULL, 3), at_y(SKULL, 7), at_y(SKULL, 6)

    def face(t):
        x, y, z = t.x / k, t.y / k, t.z / k
        ax = np.abs(x)
        up = (z - brow(y) + .012) * k                                          # above 0: the helm; below: the face in shade
        helm_ = t.soft(up, .003)
        t.paint(t.ramp(smoothstep(-y, -.2, 1.1), [(0, DEEP), (.5, '#1a1138'), (1, VIOLET)]))
        top = t.ramp(smoothstep(-y, -.2, 1.15), [(0, '#a99bea'), (.35, WHITE), (.8, WHITE), (1, '#c9bdf8')]) if pale else t.ramp(smoothstep(-y, -.2, 1.15), [(0, NIGHT), (.4, VIOLET), (1, '#6a56b8')])
        t.paint(top, helm_)
        t.shade(.30 if pale else .35, helm_ * smoothstep(ax, .02, .16) * .8, '#4b3a92')     # the keel catches the light, the flanks fall off
        t.light(.35, helm_ * np.exp(-(x / .022) ** 2), '#ffffff' if pale else '#a594ff')
        line = STYLE['line'] * .55
        t.paint(MINT, t.soft(line * .75 - np.abs(up), .003) * smoothstep(-y, -.18, -.05)).raise_(.004, t.soft(line - np.abs(up), .006))
        low = (z - lipz(y) - .018) * k
        t.paint('#1fae8c', t.soft(line * .5 - np.abs(low), .003) * (ax > .02) * smoothstep(-y, .0, .15))     # the closed mouth, a quiet line
        t.paint('#07040f', t.soft((lipz(y) + .004 - z) * k, .003) * (np.abs(t.n[:, 2]) > .5))
        e = np.hypot((y + .375) / .20 if keen else 99. + 0 * y, (z - .108 - (y + .375) * .33) / .060)       # black round the eye, and its light on the rim of the socket
        t.paint('#040208', t.soft((1 - e) * .05 * k, .012 * k) * (ax > .08) * (1 - helm_))
        t.paint('#1fae8c', np.exp(-((e - 1.02) / .16) ** 2) * (ax > .08) * (1 - helm_) * .55)
        n = np.hypot((y + 1.035) / .042, (z - .022 + (y + 1.035) * .5) / .012)  # nostrils: slits
        t.paint(DEEP, t.soft((1 - n) * .012 * k, .003) * (ax > .03))
        cheek = t.soft((.020 - np.abs(z - .004 - .20 * (y + .05))) * k, .003) * smoothstep(-y, -.12, -.04) * smoothstep(-y, .30, .14) * (ax > .1)
        t.paint('#8a77e4', cheek * .8)                                         # one stroke of light over the cheek
        t.shade(.5, t.hollow, '#1a0a3a')
        hem = t.soft((.016 - np.abs(y - .205)) * k, .003)
        t.paint(MINT, hem).raise_(.005, t.soft((.024 - np.abs(y - .205)) * k, .006))
        if not pale:
            mark(t, x, y, (0, -.03), .100, MINT, (t.n[:, 2] > .3).astype(np.float32), base='#0b0719')
        else:
            mark(t, x, y, (0, -.03), .100, VIOLET, (t.n[:, 2] > .3).astype(np.float32))
    skull.brush(face)
    jaw = wedge(lambda q: [(0, q[2]), (q[1], q[2]), (q[1] * .96, q[2] - (q[2] - q[4]) * .45), (q[3], q[4]), (0, q[4] - .012)], J_)

    def chin(t):
        y, z = t.y / k, t.z / k
        t.paint(t.ramp(smoothstep(-y, -.15, 1.05), [(0, VIOLET), (.45, '#4b3a92'), (1, '#8d7ade')] if pale else [(0, '#8d7ade'), (.4, '#e4dcff'), (1, WHITE)]))
        t.shade(.5, smoothstep(z, -.17, -.10), '#1a0a3a').shade(.5, t.hollow, '#1a0a3a')
        t.paint('#2a0716' if keen else '#1c0618', t.soft((t.n[:, 2] - .6) * .05, .01))
    jaw.brush(chin)
    teeth = None
    for y, h in ((-1.045, .100), (-.955, .050), (-.865, .082), (-.775, .056), (-.690, .044), (-.605, .034)):     # one row, three sizes, hooked back
        x0, z0 = float(lipx(y)) * .93, float(lipz(y)) + .012
        c = tube([(x0, y, z0), (x0 + .006, y - .004, z0 - h * .55), (x0 - .004, y + .022, z0 - h)], [h * .24 + .004, h * .17, 0], 6, 2)
        teeth = c if teeth is None else teeth + c
    low = tube([(.066, -.985, -.10), (.078, -.992, -.045), (.074, -.972, .012)], [.018, .013, 0], 6, 2)
    for y, h in ((-.86, .060), (-.76, .042), (-.66, .034)) if keen else ():
        x0 = float(at_y(JAW, 1)(y)) * .84
        low = low + tube([(x0, y, -.095), (x0 + .004, y - .004, -.075 + h * .5), (x0, y + .014, -.075 + h)], [h * .24 + .004, h * .17, 0], 6, 2)
    ivory = lambda t: t.paint(t.ramp(t.z / max(t.z.max(), 1e-6), [(0, LILAC), (.5, WHITE), (1, WHITE)]))
    teeth.use('bone').surface('smooth').tile('plain').paint(WHITE)
    low.use('bone').surface('smooth').tile('plain').paint(WHITE)
    if keen:
        eye = tube([(.222, -.255, .146), (.202, -.335, .118), (.182, -.420, .092), (.148, -.505, .064)], [(0, 0), (.015, .025), (.015, .021), (0, 0)], 10, 5, up=(0, 0, 1))
        eye.use('glow:#2dffb8', 180).paint('#5dffc9')
    else:
        eye = tube([(.212, -.290, .134), (.196, -.350, .112), (.178, -.415, .092), (.152, -.480, .070)], [(0, 0), (.012, .020), (.012, .017), (0, 0)], 10, 5, up=(0, 0, 1))
        eye.use('glow:#7dffd6', 180).paint('#c8fff0')
    v = np.array([(.050, 0, 0), (-.050, 0, 0), (0, .095, 0), (0, -.120, 0), (0, 0, .040), (0, 0, -.03)])
    gem = Geo(v, [(4, 0, 2), (4, 2, 1), (4, 1, 3), (4, 3, 0), (5, 2, 0), (5, 1, 2), (5, 3, 1), (5, 0, 3)], mat='glow:' + MINT, sharp=5).paint(MINT)
    gem.tint('#d8fff2', lambda p, n: (p[:, 2] > .02) * 1.).rot(-14).move(0, -.27, .240)
    out = [(skull, 'head'), (jaw, 'jaw'), (teeth, 'head'), (low, 'jaw'), (eye, 'head'), (gem, 'head!')] + horn_parts(k, wears, (1.15 if rank == 'boss' else 1.) * min(1, .55 + .45 * grown), grown)
    long = dict(small=.72, medium=1., boss=1.12)[rank] * (.35 + .65 * min(grown, 1.))                         # cheek blades instead of ears
    for pts, chord, up, pal in ((((.200, -.06, -.02), (.290, .10, -.01), (.370, .32, .03), (.415, .60, .09), (.420, .90, .17)), (.050, .092, .088, .054, 0), (1, -.3, .2), pale),
                                (((.165, -.04, -.14), (.235, .10, -.18), (.290, .28, -.21), (.315, .48, -.21), (.300, .70, -.18)), (.045, .072, .062, .036, 0), (1, -.3, -.2), False)):
        p = np.array(pts)
        p = p[0] + (p - p[0]) * long
        g = tube(p, [(c, .016 if c else 0) for c in chord], 10, 5, up=up)
        out.append((g.use('bone', 180).surface('smooth').brush(blade_paint(k, g.p0[:, 2].max(), np.abs(g.p0[:, 0]).max(), pal)), 'ear.L'))
    if wears == 'saddle':                                                      # and a collar that bends up one way and down the other
        rho, th = np.linspace(.30, 1, 7), np.linspace(0, TAU, 40, endpoint=False)
        f = lambda q, b: np.stack([.56 * q * np.cos(b), .24 + .34 * (q * np.cos(b)) ** 2 - .14 * (q * np.sin(b)) ** 2, .02 + .50 * q * np.sin(b)], -1)
        g = sheet(f, rho, th, wrap=True, mat='skin')
        n = len(g.v)
        nn = g.normals() * (.014 * np.sqrt(np.clip(1.02 - ((g.p0[:, 0] - .30) / .70) ** 4, 0, 1)))[:, None]
        rim = [(n - 40 + j, n - 40 + (j + 1) % 40, 2 * n - 40 + (j + 1) % 40, 2 * n - 40 + j) for j in range(40)]
        h = Geo(np.vstack([g.v + nn, g.v - nn]), g.f + [tuple(i + n for i in q[::-1]) for q in g.f] + rim, mat='skin', sharp=180).surface('smooth')
        h.p0 = np.vstack([np.stack([g.p0[:, 0] * np.sin(g.p0[:, 1]), g.p0[:, 0] * np.cos(g.p0[:, 1]), 0 * g.p0[:, 0]], 1)] * 2)

        def frill(t):
            q, b = np.hypot(t.x, t.y), np.arctan2(t.x, t.y)
            t.paint(t.ramp(q, [(.3, NIGHT), (.55, VIOLET), (.75, '#6d5ac4'), (.88, '#c4b7f6'), (1, WHITE)]))
            ray = t.soft(.012 - np.abs((b / (TAU / 12)) % 1 - .5) * TAU / 12 * q * .5, .004)
            t.paint('#8a77e4', ray * (q < .85) * .6).paint(MINT, t.soft((q - .955) * .5, .004))
        out.append((h.brush(frill), 'head!'))
    full = []
    for g, b in out:
        y = g.v[:, 1]                                                          # the young have a shorter snout
        g.v[:, 1] = np.where(y < -.45, -.45 + (y + .45) * ((.54 if keen else .62) if rank == 'small' else .82), y)
        if rank == 'boss':
            g.v = g.v * (1.12, 1, 1.05)
        if wears == 'saddle':
            g.v = g.v * (1.16, 1, .86)
        full.append((g, b.strip('!')))
        if b[-1] != '!' and abs(g.v[:, 0].mean()) > .02:                       # what stands in the middle has no twin
            q = g.mirrored()
            q.p0 = g._p0().copy()
            full.append((q, b.replace('.L', '.R')))
    for g, _ in full:
        g.v, g.p0 = g.v * k, g._p0() * k
    return full


# ---------------------------------------------------------------- the first head: bitorvane, sellaphyr, strophane and torulon wear it, liked as they are

def rings(rows, sides=30, res=4):
    """A form through cross-sections: rows of (y, half width, middle z, height above, height below, squareness)."""
    q = spline(np.asarray(rows, float), res)
    a = np.linspace(0, TAU, sides, endpoint=False)
    out = []
    for y, w, zc, up, dn, p in q:
        c, s = np.sin(a), np.cos(a)
        e = 2 / max(p, 1.2)
        out.append(np.stack([w * np.sign(c) * np.abs(c) ** e, np.full(sides, y), zc + np.where(s > 0, max(up, .002), max(dn, .002)) * np.sign(s) * np.abs(s) ** e], 1))
    g = forge._stitch(out, True, 180)
    g.p0 = g.v.copy()
    return g.use('bone', 180).surface('smooth')


EYE = (.205, -.395, .085)


def crest_parts(kind):
    """What each one wears on its head says what its body is. Sizes for k = 1; -> parts painted from violet to white to mint along their length."""
    def ivory(g, long, dark=.10):
        return g.use('bone').surface('smooth').brush(lambda t: t.paint(t.ramp(t.z / t.z.max(), [(0, VIOLET), (dark, '#8d7ade'), (dark + .14, '#eae4ff'), (.72, WHITE), (1, '#8dffdc')])))

    def round_(pts, r, rim=MINT, sides=12):                                    # a closed ring of its own
        g = tube(np.vstack([pts, pts[:1]]), r, sides, 1, cap='none').use('bone', 180).surface('smooth')
        return g.brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#b5a7ee'), (.2, WHITE)]) if rim == MINT else t.ramp(t.n[:, 2], [(-1, NIGHT), (.4, IRIS)])))
    a = np.linspace(0, TAU, 48, endpoint=False)
    if kind == 'ring':                                                         # the horns close: a ring, as the body is one
        p = np.stack([.30 * np.sin(a), .13 + .16 * (1 - np.cos(a)) / 2, .40 - .30 * np.cos(a)], 1)
        return [round_(p, .050)]
    if kind == 'link':                                                         # two rings, each through the other
        p = np.stack([-.13 + .25 * np.cos(a), .10 + .06 * np.sin(a), .46 + .25 * np.sin(a)], 1)
        q = np.stack([.12 + .25 * np.cos(a), .10 + .23 * np.sin(a), .46 - .12 * np.sin(a)], 1)
        return [round_(p, .050), round_(q, .050, IRIS)]
    if kind == 'ribbon':                                                       # one ribbon with half a twist, from the brow back over the neck
        pts = [(0, -.30, .24), (0, -.12, .42), (0, .14, .58), (0, .44, .62), (0, .74, .52), (0, .98, .34)]
        g = tube(pts, [(.055, .024), (.12, .026), (.135, .026), (.125, .024), (.09, .020), (.012, .012)], 16, 7, twist=180)
        return [ivory(g, 1.4)]
    if kind == 'eight':                                                        # a crest with two holes
        d = 1 + np.sin(a) ** 2
        x, z = .46 * np.cos(a) / d, .60 * np.sin(a) * np.cos(a) / d
        return [round_(np.stack([x, .12 + .5 * x * x, .45 + z + .28 * x * x], 1), .056)]
    if kind == 'three':                                                        # a third horn, for the third lobe
        return [ivory(tube([(0, -.20, .22), (0, -.10, .38), (0, .06, .56), (0, .28, .70), (0, .52, .74)], [.064, .060, .048, .032, 0], 14, 5), .9)]
    if kind == 'back':                                                         # horns that go back into the head they come from
        pts = [(.20, -.05, .20), (.28, .02, .40), (.36, .20, .56), (.42, .42, .50), (.40, .46, .28), (.30, .34, .12), (.18, .20, .06)]
        return [ivory(tube(pts, [.075, .070, .062, .056, .050, .046, .042], 14, 5), 1.4)]
    if kind == 'saddle':                                                       # a collar that bends up one way and down the other
        rho, th = np.linspace(.30, 1, 7), np.linspace(0, TAU, 40, endpoint=False)
        f = lambda q, b: np.stack([.56 * q * np.cos(b), .20 + .34 * (q * np.cos(b)) ** 2 - .14 * (q * np.sin(b)) ** 2, .02 + .50 * q * np.sin(b)], -1)
        g = sheet(f, rho, th, wrap=True, mat='skin')
        n = len(g.v)
        nn = g.normals() * (.014 * np.sqrt(np.clip(1.02 - ((g.p0[:, 0] - .30) / .70) ** 4, 0, 1)))[:, None]
        rim = [(n - 40 + j, n - 40 + (j + 1) % 40, 2 * n - 40 + (j + 1) % 40, 2 * n - 40 + j) for j in range(40)]
        h = Geo(np.vstack([g.v + nn, g.v - nn]), g.f + [tuple(i + n for i in q[::-1]) for q in g.f] + rim, mat='skin', sharp=180).surface('smooth')
        h.p0 = np.vstack([np.stack([rho_ * np.sin(b_), rho_ * np.cos(b_), 0 * b_], 1) for rho_, b_ in [(g.p0[:, 0], g.p0[:, 1])] * 2])

        def paint_(t):
            q, b = np.hypot(t.x, t.y), np.arctan2(t.x, t.y)
            t.paint(t.ramp(q, [(.3, NIGHT), (.55, VIOLET), (.75, '#6d5ac4'), (.88, '#c4b7f6'), (1, WHITE)]))
            ray = t.soft(.010 - np.abs((b / (TAU / 16)) % 1 - .5) * TAU / 16 * q * .5, .004)
            t.paint('#8a77e4', ray * (q < .85) * .6).paint(MINT, t.soft((q - .955) * .5, .004))
        return [h.brush(paint_)]
    return []


def first_head(k=1., horns=1.0, rank='medium', pale=False, sides=28, crest=None, flat=False):
    """The head at size k (its skull is about 1.1 k long), looking to -Y, neck joint at the origin. -> [(geo, 'head' or 'jaw')]
    crest: see crest_parts; the brows then end short of a horn. flat: like a manta.
    rank: small = young, short snout, buds of horns, large eyes; medium = fan ears; boss = broad, two pairs of horns. pale: a white crown on the skull."""
    crown, fins = rank == 'boss', dict(small=.85, medium=1.75, boss=1.1)[rank]
    skull = rings([(.27, .195, .015, .195, .185, 2), (.255, .236, .015, .232, .215, 2), (.17, .243, .02, .235, .205, 2.05), (.06, .243, .025, .232, .185, 2.1), (-.08, .262, .03, .245, .165, 2.3), (-.24, .268, .03, .245, .150, 2.5),
                   (-.40, .218, .02, .205, .115, 2.5), (-.56, .165, .00, .150, .080, 2.5), (-.72, .142, -.02, .122, .058, 2.5), (-.86, .130, -.03, .118, .048, 2.4),
                   (-.95, .100, -.035, .090, .040, 2.2), (-.99, .040, -.04, .040, .022, 2)], sides)
    for sx in (1, -1):                                                         # sockets, and a soft furrow from them to the nostrils
        for c, r, d in (((sx * EYE[0], EYE[1], EYE[2]), .115, .050), ((sx * .15, -.62, .05), .10, .014)):
            q = skull.v - c
            w = np.exp(-(q ** 2).sum(1) / (r * r) * 1.4) * d
            skull.v -= np.stack([np.full(len(w), sx * .9), w * 0 - .25, w * 0 + .25], 1) * w[:, None]

    def face(t):
        x, y, z = t.x / k, t.y / k, t.z / k
        ax = np.abs(x)
        low = z - (.045 - .20 * smoothstep(-y, .30, -.10) + .05 * smoothstep(-y, .45, .85) - .10 * np.exp(-((y + .30) / .16) ** 2))   # above: night, below: white
        border = -low * k
        white = t.soft(border, .004)
        dark = t.ramp(smoothstep(-y, -.2, .95), [(0, NIGHT), (.45, VIOLET), (1, '#51409e')])
        t.paint(dark).paint(t.ramp(np.clip(border / (.14 * k), 0, 1), [(0, '#b5a7ee'), (.5, '#e4dcff'), (1, WHITE)]), white)
        if pale:                                                               # white crown; the eyes keep their dark mask
            top = t.soft((z - .125 - .10 * smoothstep(-y, .30, .52) + .06 * smoothstep(y, -.1, .2)) * k, .006) * (y < .19)
            t.paint(t.ramp(smoothstep(z, .12, .24), [(0, '#b5a7ee'), (1, WHITE)]), top)
        t.shade(.5, t.hollow, '#2a0f5a')
        q = np.arctan2(x, z + .10)
        lines, i, j, far = net(t, y, q, .125, PI / 8, None, k, .27 * k)
        rest = smoothstep(-y, .62, .30) * smoothstep(-y, .02, .12) * smoothstep(np.abs(q), .30, .55)
        t.paint('#7d68dc', lines * rest * (1 - white) * (0. if pale else .6))
        t.paint(MINT, t.soft(STYLE['line'] * .5 - np.abs(border), .003) * smoothstep(-y, -.12, .0)).raise_(.005, t.soft(.014 - np.abs(border), .008))
        e = np.hypot((y - EYE[1]) / 1.45, z - EYE[2])                          # dark round the eye, so that it shines
        t.paint(DEEP, t.soft((.082 - e) * k, .012 * k) * (ax > .1))
        t.light(.30, np.exp(-(x / .035) ** 2) * smoothstep(-y, .42, .6) * smoothstep(-y, .97, .85), '#a594ff')     # light on the bridge of the nose
        n = np.hypot((ax - .062) / .030, (y + .905) / .020 + (ax - .062) * 14)  # nostrils
        t.paint(DEEP, t.soft((1 - n) * .02 * k, .004) * (z > .0)).raise_(-.006, t.soft((1.2 - n) * .02 * k, .01) * (z > .0))
        lip = z + .078 + .012 * np.sin(y * 9)
        under = np.maximum(t.soft(-(z + .060 + .03 * smoothstep(-y, .7, .1)) * k, .004) * (t.n[:, 2] < -.55) * (y < -.06), 0)
        t.paint('#4a1450', under).shade(.5, under * smoothstep(-y, .7, .1), '#12021c')
        hem = t.soft((.022 - np.abs(y - .215)) * k, .003)                       # a rim where the skull sits on the neck
        t.paint(MINT, hem).raise_(.006, t.soft((.03 - np.abs(y - .215)) * k, .008))
        mark(t, x, y, (0, -.225), .115, MINT, (t.n[:, 2] > .3).astype(np.float32), base='#0f0824')
    skull.brush(face)

    jaw = rings([(.10, .030, -.120, .012, .016, 2), (.07, .120, -.130, .024, .045, 2), (.0, .172, -.152, .032, .064, 2.2), (-.10, .196, -.160, .040, .075, 2.4), (-.26, .200, -.155, .042, .082, 2.4), (-.44, .160, -.140, .035, .070, 2.4),
                 (-.62, .128, -.125, .030, .058, 2.4), (-.78, .112, -.118, .032, .052, 2.3), (-.89, .080, -.110, .036, .046, 2.2), (-.94, .030, -.105, .022, .030, 2)], 24)

    def chin(t):
        x, y, z = t.x / k, t.y / k, t.z / k
        t.paint(t.ramp(smoothstep(-y, 0, .95), [(0, '#b5a7ee'), (.5, '#e4dcff'), (1, WHITE)])).shade(.45, t.hollow, '#2a0f5a')
        t.paint(VIOLET, t.soft((np.abs(x) - .02 - .10 * smoothstep(-y, .75, .05)) * -k, .004) * (t.n[:, 2] < 0) * smoothstep(-y, .80, .74))
        inn = t.soft((t.n[:, 2] - .55) * .05, .01)
        t.paint('#4a1450', inn).paint('#b04a86', inn * t.soft((.062 - np.abs(x)) * k, .01) * smoothstep(-y, .84, .70))
    jaw.brush(chin)
    jaw.rot(0)
    out = [(skull, 'head'), (jaw, 'jaw')]

    # brow and horn are one form: it rises on the bridge of the nose, shades the eye and runs out behind the skull
    h = horns * (.30 if rank == 'small' else 1)
    thin = .62 if rank == 'small' else 1.15 if rank == 'boss' else 1
    P = np.array([(.060, -.600, .128), (.130, -.500, .178), (.205, -.385, .200), (.245, -.250, .215), (.255, -.09, .260), (.275, .12, .345),
                  (.30, .12 + .26 * h, .345 + .13 * h), (.285, .12 + .56 * h, .345 + .19 * h), (.215, .12 + .86 * h, .345 + .13 * h)])
    if crest not in (None, 'three'):                                           # only the brow is left
        P = np.vstack([P[:4], [(.250, -.10, .235), (.240, .02, .235)]])
    horn = tube(P, np.array([(.012, .012), (.042, .030), (.062, .038), (.062, .050), (.064, .062), (.060, .060), (.048, .048), (.030, .030), (0, 0)])[[0, 1, 2, 3, 2, 8] if len(P) == 6 else slice(None)] * thin, 14, 5)

    def bone(t):
        w = t.z / k
        if len(P) == 6:
            t.paint(t.ramp(w, [(0, VIOLET), (.7, IRIS)]))
            return
        t.paint(t.ramp(w, [(0, VIOLET), (.36, '#3d2e7c'), (.52, '#8d7ade'), (.68, '#eae4ff'), (1.1, WHITE), (.72 + .86 * h, '#8dffdc')]))
        for i in range(3):                                                     # three rings where the horn begins
            c = t.soft(.011 * k - np.abs(w - .60 - i * .075) * k, .003)
            t.paint(IRIS, c).raise_(-.006, c)
        t.shade(.4, t.hollow, '#2a0f5a')
    horn.use('bone').surface('smooth').brush(bone)
    eye = ball((.040, .082, .052), 16, 10)

    def iris(t):
        y, z = t.y / k, t.z / k
        t.paint(t.ramp(z, [(-.045, '#0fbf8c'), (.0, '#4dffc6'), (.045, '#c8fff0')]))
        t.paint('#04241d', t.soft((.0105 - np.abs(y + .012) - .10 * z * z / .05) * k, .003))
        t.paint(DEEP, t.soft((np.hypot(y / .074, z / .046) - 1) * .05 * k, .004))
    eye.use('glow:#46ffc2', 180).brush(iris)
    eye.p0 = eye.v.copy()
    if rank == 'small':
        eye.v *= 1.28
    eye.rot(0, 10, 9).move(*EYE).move(-.036, 0, -.004)
    fang = tube([(.088, -.80, -.055), (.090, -.812, -.115), (.082, -.795, -.170)], [.024, .018, 0], 8, 3).paint(WHITE).use('bone').surface('smooth').tile('plain')
    out += [(horn, 'head'), (eye, 'head')] + ([] if rank == 'small' else [(fang, 'head')])
    if fins:                                                                   # the ear: one thin fin that carries the net
        c = [.055, .115, .125, .085, .0]
        ear = tube([(.20, -.02, -.02), (.33, .10, .00), (.45, .27, .03), (.53, .46, .07), (.565, .66, .11)], [(.055 * fins, .022), (.11 * fins, .018), (.12 * fins, .014), (.08 * fins, .010), (0, 0)], 14, 5, up=(1, -.5, .3))
        ear.use('skin').surface('smooth').brush(fin_paint(k, .78, chord=np.array([.055, .11, .12, .08, .0]) * fins))
        out.append((ear, 'ear.L'))
    out += [(g, 'head' if crest == 'back' else 'head!') for g in crest_parts(crest)]      # !: stands in the middle, no twin
    if crown and crest is None:                                                                  # bosses wear a second pair
        P2 = np.array([(.10, -.10, .20), (.19, .02, .38), (.33, .16, .60), (.46, .36, .84), (.50, .64, 1.06)])
        h2 = tube(P2, [.066, .064, .052, .034, 0], 12, 5).use('bone').surface('smooth')
        h2.brush(lambda t: t.paint(t.ramp(t.z / k, [(0, VIOLET), (.2, '#8d7ade'), (.4, WHITE), (1.25, '#8dffdc')])))
        out.append((h2, 'head'))
    for g, b in out:                                                           # the paint keeps the coordinates from before
        if rank == 'small':
            y = g.v[:, 1]
            g.v[:, 1] = np.where(y < -.42, -.42 + (y + .42) * .56, y)
        if rank == 'boss':
            g.v = g.v * (1.16, 1, 1.05)
        if flat:
            g.v = g.v * (1.22, 1, .80)
    full = []
    for g, b in out:
        full.append((g, b.strip('!')))
        if abs(g.v[:, 0].mean()) > .02 and b[-1] != '!':
            q = g.mirrored()
            q.p0 = g._p0().copy()
            full.append((q, b.replace('.L', '.R')))
    for g, _ in full:
        g.v, g.p0 = g.v * k, g._p0() * k
    return full


# ---------------------------------------------------------------- light and armour on the body

def seam(m, way, radius, L, turns, phase, half, s0=.2, s1=None, start=0., name='s', sides=(1, -1), wide=None, bow=None):
    """The bank of the white stream as a thin inlay that is really lit. The numbers are those of skin()."""
    s = np.linspace(s0, L * .93 if s1 is None else s1, int(((L * .93 if s1 is None else s1) - s0) / .055) + 2)
    P, F = way.at(s)
    r = np.asarray(radius(s), float)
    c = phase + TAU * turns * smoothstep((s - start) / (L - start), 0, 1)
    w = (wide or STYLE['line'] * .42) * np.minimum(1, r / .12) * smoothstep(s, s[0], s[0] + .25)
    for sd in sides:
        a = c + sd * half
        rows = []
        for q, h in ((-1, -.004), (0, .007), (1, -.004)):
            b = a + q * w / np.maximum(r, .03)
            rows.append(P + F[:, :, 0] * (np.sin(b) * (r + h))[:, None] + F[:, :, 2] * (np.cos(b) * (r + h))[:, None])
        X = np.stack(rows, 1)
        n = len(s)
        f = [(i * 3 + j, i * 3 + j + 1, (i + 1) * 3 + j + 1, (i + 1) * 3 + j) for i in range(n - 1) for j in (0, 1)]
        g = Geo(X.reshape(-1, 3), f, mat='glow:' + MINT, sharp=180).paint(MINT)
        nn = g.normals()
        if np.mean(np.sum(nn * (g.v - np.repeat(P, 3, 0)), 1)) < 0:
            g.f = [q[::-1] for q in g.f]
        g.way_s = np.repeat(s, 3)
        m.along(cut(g, X, False, piece=2.), name)


def lames(m, way, radius, first=.10, n=3, long=.34, name='s', size=1.):
    """The gorget: overlapping plates of white lacquer over the back of the neck, each ending in a point. The second layer of the deck."""
    for i in range(n):
        s0, ln = first + i * long * .62, long * (1 - .10 * i)
        u, v = np.linspace(0, 1, 9), np.linspace(-1, 1, 23)

        def f(U, V):
            s = s0 + ln * U * (.42 + .58 * (1 - np.abs(V)) ** .8 * 1.35)
            P, F = way.at(s.ravel())
            r = (np.asarray(radius(s.ravel()), float) * (1.03 + .05 * U.ravel()) + .012 + .050 * size * U.ravel() ** 1.6)
            a = V.ravel() * math.radians(112)
            return (P + F[:, :, 0] * (np.sin(a) * r)[:, None] + F[:, :, 2] * (np.cos(a) * r)[:, None]).reshape(*U.shape, 3)
        g = sheet(f, u, v, thick=.020 * size, mat='bone')
        U = np.tile(np.repeat(u, 23), 2)
        V = np.tile(np.tile(v, 9), 2)
        g.way_s = s0 + ln * U * (.42 + .58 * (1 - np.abs(V)) ** .8 * 1.35)

        def paint(t, i=i):
            q, e = t.x, np.abs(t.y)
            t.paint(t.ramp(q, [(0, IRIS), (.35, LILAC), (.75, WHITE)])).shade(.45, smoothstep(e, .45, 1.) * .8, '#4b3a92')
            t.light(.5, np.exp(-(t.y / .05) ** 2), '#ffffff')
            t.paint(MINT, np.maximum(t.soft((q - .93) * ln, .004), t.soft((e - .955) * .3, .004))).shade(.4, t.hollow, '#2a0f5a')
        m.along(g.brush(paint), name)


def fin_paint(k, long, lines=5, chord=None):
    """For flat tubes: rays along the fin, light at the rim, a mint edge. chord: half widths at its points."""
    half = np.maximum(spline(np.stack([chord, np.asarray(chord) * 0], 1), 8)[:, 0], 0)
    at = np.linspace(0, 1, len(half))

    def fn(t):
        w, x = np.clip(t.z / (long * k), 0, 1), t.x
        t.paint(t.ramp(w, [(0, NIGHT), (.25, VIOLET), (.55, '#5a47ad'), (.8, '#c4b7f6'), (1, WHITE)]))
        wide = np.maximum(np.interp(w, at, half) * k, 1e-3)
        q = x / wide
        ray = t.soft((.5 - np.abs((q * lines / 2) % 1 - .5) - .42) * wide * 2 / lines, .003) * smoothstep(w, .02, .12)
        cross = t.soft(.005 - np.abs((t.z / (.11 * max(k, .6))) % 1 - .5) * .11 * max(k, .6), .003)
        t.paint('#8a77e4', np.maximum(ray, cross * .7) * (1 - smoothstep(w, .5, .8)) * .75).paint(IRIS, np.maximum(ray, cross * .7) * smoothstep(w, .5, .8) * .6)
        t.raise_(-.003, ray)
        t.paint(MINT, t.soft((np.abs(q) - .90) * wide, .004) * smoothstep(w, .05, .2) * (q > 0))
        t.shade(.4, t.hollow, '#2a0f5a')
    return fn


def fin(pts, chord, thick=.02, up=(0, 0, 1), k=1., res=5, sides=16):
    """A fin from its root to its tip, flat like a wing: chord = half widths, one for each point."""
    n = len(pts)
    pts = np.asarray(pts, float)
    long = np.linalg.norm(np.diff(spline(pts, res), axis=0), axis=1).sum()     # the points should lie at even distances
    g = tube(pts, [(c, thick * (1 - .75 * i / (n - 1)) if c else 0) for i, c in enumerate(chord)], sides, res, up=up)
    return g.use('skin').surface('smooth').brush(fin_paint(1., long, chord=chord))


# ---------------------------------------------------------------- effects (calm: rings and arcs, no flash)

def hoop(R=1., r=.035, colour=MINT, seg=48, alpha=.85):
    """A ring of light about Y, brightest in its core."""
    g = ring(R, r, seg, 6).rot(90).paint(colour, alpha).use('fx:' + colour)
    return g


def veil(R=1., inner=.6, colour=MINT, seg=56, alpha=.4):
    """A flat ring about Y that fades to the inside."""
    a = np.linspace(0, TAU, seg, endpoint=False)
    v, col, f = [], [], []
    for r, al in ((R, alpha), (R * (1 + inner) / 2, alpha * .4), (R * inner, 0)):
        v += [(r * math.cos(x), 0, r * math.sin(x)) for x in a]
        col += [(*rgb(colour), al)] * seg
    for q in range(2):
        f += [(q * seg + i, q * seg + (i + 1) % seg, (q + 1) * seg + (i + 1) % seg, (q + 1) * seg + i) for i in range(seg)]
    return Geo(v, f, col, mat='fx:' + colour, sharp=180)


def torus_net(R=1., r=.3, nu=18, nv=6, w=.012, colour=MINT, alpha=.8):
    """The net of a ring alone, as light: thin hoops round it and along it."""
    out = None
    for i in range(nu):
        a = TAU * i / nu
        g = ring(r, w, 12, 3).rot(90).move(R).rot(0, 0, math.degrees(a))
        out = g if out is None else out + g
    for j in range(nv):
        b = TAU * j / nv
        out = out + ring(R + r * math.cos(b), w, 40, 3).move(0, 0, r * math.sin(b))
    return out.rot(90).paint(colour, alpha).use('fx:' + colour)


# ---------------------------------------------------------------- the monster and its poses

class Topo(Monster):
    def __init__(s, slug, name, **info):
        info = dict(deck='Topology', accent=MINT, type='Dragon') | info
        super().__init__(slug, name, **info)
        STYLE['line'] = {3: .022, 4: .022, 5: .028, 6: .030, 7: .036, 8: .040}[info['level']]
        s.budget = 70000
        s.bone('root', (0, 0, 0), (0, 0, .25))
        s.spines = {}

    def _weights(s, g):
        if g.w[0] == 'given':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)

    def clip(s, name, length, keys, **kw):
        low = -s._stance.get('jaw', {}).get('rot', (0, 0, 0))[0]               # a closed mouth stays closed: the jaw never goes through the skull
        for pose in keys.values():
            for b in pose:
                if b.endswith('jaw'):
                    q = pose[b]
                    rot = q.get('rot', (0, 0, 0)) if isinstance(q, dict) else q
                    pose[b] = dict(rot=(max(rot[0], low), *rot[1:]))
        super().clip(name, length, keys, **kw)

    def add(s, geo, *a, **kw):
        g = super().add(geo, *a, **kw)
        g.cut, g.way_s = getattr(geo, 'cut', None), None
        return g

    def _textures(s, body, *a):
        parts = [p for p in s.parts if not p.fx]
        forge.bpy = _Ops(bpy, ('ops', 'uv', 'smart_project'), lambda **kw: unwrap(parts, body, kw))
        try:
            super()._textures(body, *a)
        finally:
            forge.bpy = bpy

    # -- bones along a way
    def spine(s, way, n, s0=0., s1=None, name='s', parent='body'):
        at = np.linspace(s0, way.L if s1 is None else s1, n)
        P, F = way.at(at)
        for i in range(n):
            s.bone(f'{name}{i}', P[i], P[i] + F[i][:, 1] * .12, parent)
        s.spines[name] = (way, at, P, F)
        return at

    def along(s, g, name='s', where=None):
        """Skins a part to the row of bones by its place along the way."""
        at = s.spines[name][1]
        w = g.way_s if where is None else where
        x = np.clip(np.interp(w, at, np.arange(len(at))), 0, len(at) - 1)
        i = np.minimum(x.astype(int), len(at) - 2)
        f = x - i
        W = np.zeros((len(w), len(at)))
        W[np.arange(len(w)), i], W[np.arange(len(w)), i + 1] = 1 - f, f
        use = W.any(0)
        g.w = ('given', [f'{name}{q}' for q in np.nonzero(use)[0]], W[:, use])
        return s.add(g)

    def near(s, name, at):
        return f'{name}{int(np.argmin(np.abs(s.spines[name][1] - at)))}'

    def put_head(s, P, F, parent, k=1., pre='', jaw=(0, 0, 0), **kw):
        kw.setdefault('rank', {3: 'small', 4: 'small', 7: 'boss', 8: 'boss'}.get(s.info['level'], 'medium'))
        """The head at point P with the frame F (columns left, to the neck, up)."""
        P, F = np.asarray(P, float), np.asarray(F, float)
        on = lambda q: np.asarray(q, float) * k @ F.T + P
        s.bone(pre + 'head', P, on((0, -.5, 0)), parent)
        jaw = np.asarray(jaw, float)                                           # a boss that swallows has its lower jaw further off
        s.bone(pre + 'jaw', on(jaw + (0, -.02, -.12)), on(jaw + (0, -.5, -.15)), pre + 'head')
        for sx, e in ((1, '.L'), (-1, '.R')):
            s.bone(pre + 'ear' + e, on((sx * .2, -.02, -.02)), on((sx * .4, .2, .02)), pre + 'head')
        new = 'wears' in kw                                                    # the old look is the default, the new one an option
        STYLE['scales'] = new
        for g, b in head_parts(k * .92, **kw) if new else first_head(k, **kw):
            g.v = (g.v + (jaw * k if b == 'jaw' else 0)) @ F.T + P
            if np.linalg.det(F) < 0:
                g.f = [q[::-1] for q in g.f]
            s.add(g, pre + b)
        s.headF = F

    def lay_spine(s, name, sigma, off=None, scale=None, way=None):
        """Keys that move the row of bones to the places sigma on its way (rest: its own `at`). off: extra metres (n, 3) in the monster's axes."""
        w, at, P0, F0 = s.spines[name]
        way = way or w
        sigma = np.asarray(sigma, float)
        P, F = way.at(sigma)
        if off is not None:
            P = P + off
            T = unit(np.gradient(P, axis=0)) if len(P) > 2 else F[:, :, 1]
            for i in range(len(P)):                                           # lean the frame with the bent curve
                q = np.array(Vector(F[i][:, 1]).rotation_difference(Vector(T[i])).to_matrix())
                F[i] = q @ F[i]
        out = {}
        for i in range(len(at)):
            R = F[i] @ F0[i].T
            e = Matrix(R.tolist()).to_euler('XYZ')
            k = dict(rot=tuple(math.degrees(a) for a in e), loc=tuple(P[i] - P0[i]))
            if scale is not None:
                k['scale'] = (float(scale[i]), 1., float(scale[i]))
            out[f'{name}{i}'] = k
        return out

    def light(s, name, g, at):
        """An effect, modelled about the origin, that grows from the point `at`."""
        at = np.asarray(at, float)
        s.bone(name, at, at + (0, 0, .3), 'root')
        s.add(g.move(*at), name)

    def rigid_key(s, bone, P, F, F0):
        """Key for a bone that hangs on `body`: its head goes to P, its frame from F0 to F."""
        e = Matrix((F @ F0.T).tolist()).to_euler('XYZ')
        return {bone: dict(rot=tuple(math.degrees(a) for a in e), loc=tuple(P - s.bones[bone][0]))}

    def bake(s, name, fn, L, step=2, extra=(), **kw):
        fr = sorted(set(range(0, L + 1, step)) | {L} | set(extra))
        s.clip(name, L, {f: fn(f) for f in fr}, **kw)


def kf(f, *keys, ease=smoothstep):
    """Value at frame f from (frame, value) keys, eased between them."""
    if f <= keys[0][0]:
        return np.asarray(keys[0][1], float) * 1.
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if f <= b:
            t = float(ease((f - a) / (b - a)))
            return np.asarray(va, float) * (1 - t) + np.asarray(vb, float) * t
    return np.asarray(keys[-1][1], float) * 1.


def twist(k, bone, rot):
    """Turns a key (made by lay_spine or rigid_key) further, in degrees about the rest axes."""
    a = dict(k.get(bone, {}))
    a = a if isinstance(a, dict) else dict(rot=a)
    R0 = turn(*a.get('rot', (0, 0, 0)))
    a['rot'] = tuple(math.degrees(q) for q in Matrix((R0 @ turn(*rot)).tolist()).to_euler('XYZ'))
    k[bone] = a
    return k


def pair_fins(m, way, at, size, r, spine='s', name='fin', thick=.024, raise_=.3, frame=None, chord=(.10, .16, .16, .10), rows=((.22, .05, .10), (.46, .17, .17), (.68, .36, .17), (.80, .58, .08))):
    """Two fins on the way at `at` metres; r: radius of the body there."""
    p, f = way.at(at)
    f = f if frame is None else frame
    b = m.near(spine, at)
    for sx, e in ((1, '.L'), (-1, '.R')):
        o = f[:, 0] * (sx if f[0, 0] > 0 else -sx)
        root = p + (o * .8 + f[:, 2] * raise_) * r
        q = lambda a, c, h: root + size * (o * a + f[:, 1] * c + f[:, 2] * h)
        m.bone(name + e, root, q(.4, .1, .05), b)
        m.add(fin([root] + [q(*c) for c in rows], [c * size for c in chord] + [0], thick, up=f[:, 2]), name + e)


def blade(m, way, s, size, spine='s', name='blade', flat=0):
    """The tail ends in a leaf that stands upright (flat=0) or lies (flat=2)."""
    p, f = way.at(s)
    m.bone(name, p, p + f[:, 1] * .3, m.near(spine, s))
    m.add(fin([p + size * (f[:, 1] * q + f[:, 2] * h) for q, h in ((-.12, 0), (.10, .04), (.32, .07), (.56, .02), (.78, -.10))],
              [c * size for c in (.03, .17, .19, .10, 0)], .022, up=f[:, flat]), name)
