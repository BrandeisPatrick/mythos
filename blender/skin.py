"""Painted shapes for battlegrounds: a big smooth form that carries its own picture (lines, windows, bands), so that detail costs no triangle.

  mat = skin('hull', f, (1024, 512))        f(u, v) -> colour (h, w, 3) in linear light, and how much each point glows (h, w) or None
  g = Skin(); g.sheet(P, (False, True)); put(G, g, mat)      P: (rows, cols, 3) points; u runs along the rows, v along the columns
The bake of ground.py turns all of it into the one picture of the props.
"""
from ground import *  # noqa: F401,F403
from ground import Geo, T, ease, lin, mix, nodes, np, bpy, bmesh, math


def paint(u, c): return np.broadcast_to(lin(c) if isinstance(c, str) else np.asarray(c, np.float32), u.shape + (3,)).astype(np.float32).copy()
def lay(p, c, a): return mix(p, lin(c) if isinstance(c, str) else c, np.clip(a, 0, 1)[..., None].astype(np.float32))
def stroke(d, w, soft=0.35): return 1 - ease(np.abs(d), w * (1 - soft), w * (1 + soft))
def every(x, n): return (x * n + 0.5) % 1 / n - 0.5 / n  # distance to the nearest of n lines


def skin(name, f, px=(1024, 512), rough=0.4, metal=0.0, glow=1.0):
    v, u = np.meshgrid((np.arange(px[1]) + 0.5) / px[1], (np.arange(px[0]) + 0.5) / px[0], indexing='ij'); c, e = f(u, v); e = np.zeros(u.shape) if e is None else e
    im = bpy.data.images.new(name, *px, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.concatenate([c, e[..., None]], -1).astype(np.float32).ravel())
    m = bpy.data.materials.new(name); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; a, t, k = N('ShaderNodeAttribute'), N('ShaderNodeTexImage'), N('ShaderNodeMath'); a.attribute_name = 'puv'; t.image = im; L(a.outputs['Vector'], t.inputs['Vector']); L(t.outputs[0], p.inputs['Base Color'])
    L(t.outputs[0], p.inputs['Emission Color']); k.operation = 'MULTIPLY'; k.inputs[1].default_value = glow; L(t.outputs[1], k.inputs[0]); L(k.outputs[0], p.inputs['Emission Strength']); p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = rough, metal; return m


class Skin(Geo):
    def __init__(s): super().__init__(); s.q = []

    def sheet(s, P, close=(False, False), cap=(False, False), u=(0, 1), v=(0, 1), us=None):
        P = np.asarray(P, float); a, b = P.shape[:2]; s.q += [[0, 0]] * (sum(map(len, s.f)) - len(s.q)); s.grid(P, close, cap); A, B = a - (not close[0]), b - (not close[1]); us = np.linspace(*u, A + 1) if us is None else np.asarray(us, float); vs = np.linspace(*v, B + 1)
        for i in range(A):
            for j in range(B): s.q += [(us[i], vs[j]), (us[i], vs[j + 1]), (us[i + 1], vs[j + 1]), (us[i + 1], vs[j])]
        for c, w in ((cap[0], us[0]), (cap[1], us[-1])): s.q += [(w, v[0])] * (b if c else 0)


def put(G, g, mat, sharp=50, turn=True, **kw):
    if not g.v: return
    g.q += [[0, 0]] * (sum(map(len, g.f)) - len(g.q)); ob = G.add(g, mat, turn=False, **kw); me = ob.data; q = np.array(g.q, np.float32); at = me.attributes.new('puv', 'FLOAT_VECTOR', 'CORNER'); at.data.foreach_set('vector', np.c_[q, q[:, 0] * 0].astype(np.float32).ravel())
    if turn: b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp)); return ob


def curve(P, n):
    """A smooth closed line through P with n points at even distances."""
    p = np.asarray(P, float); m = len(p); t = np.linspace(0, m, n * 6, endpoint=False); i = t.astype(int); f = (t - i)[:, None]; g = lambda k: p[(i + k) % m]
    q = 0.5 * (2 * g(0) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f ** 2 + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * f ** 3); q = np.r_[q, q[:1]]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; w = np.linspace(0, l[-1], n, endpoint=False)
    return np.stack([np.interp(w, l, q[:, k]) for k in range(3)], -1), l[-1]


def frames(p, halves=0, phase=0.0):
    """Two directions across a closed line that turn as little as possible, and halves times half a turn more until the line meets itself."""
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0); d /= np.linalg.norm(d, axis=1, keepdims=True); u = np.cross(d[0], (0, 0, 1) if abs(d[0][2]) < 0.9 else (1, 0, 0)); U = []
    for q in np.r_[d, d[:1]]: u = u - q * (u @ q); u = u / np.linalg.norm(u); U.append(u)
    w0 = np.cross(d[0], U[0]); off = math.atan2(U[-1] @ w0, U[-1] @ U[0]); U = np.array(U[:-1]); W = np.cross(d, U); n = len(p); a = phase + (halves * math.pi - off) * np.arange(n) / n; c, s = np.cos(a)[:, None], np.sin(a)[:, None]
    return U * c + W * s, W * c - U * s


def ribbon(g, P, wide, thick, n=300, m=14, halves=1, phase=0.0, power=0.5, u=(0, 1)):
    """A closed band with rounded edges; an odd number of halves gives it only one side. Returns its line and its length."""
    p, l = curve(P, n); A, B = frames(p, halves, phase); a = np.arange(m) * T / m; x, y = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** power * wide / 2, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.8 * thick / 2
    rows = p[:, None] + x[None, :, None] * A[:, None] + y[None, :, None] * B[:, None]; end = np.roll(rows[0], -(m // 2) * (halves % 2), 0); g.sheet(np.r_[rows, end[None]], (False, True), u=u); return p, l


def rod(g, p, r, m=12, u=(0, 1), v=(0, 1)):
    """A closed round tube along points that are already dense."""
    A, B = frames(np.asarray(p, float)); a = np.arange(m) * T / m; r = np.broadcast_to(r, (len(p),)); g.sheet(p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None]), (True, True), u=u, v=v)


def moved(g, k, at, turn=0.0, tilt=0.0, scale=1.0, axis=0):
    """Tilts, turns and moves the points from number k on."""
    v = np.array(g.v[k:]) * scale; c, s = math.cos(tilt), math.sin(tilt); i, j = ((1, 2), (0, 2))[axis]; a, b = v[:, i].copy(), v[:, j].copy(); v[:, i], v[:, j] = a * c - b * s, a * s + b * c
    c, s = math.cos(turn), math.sin(turn); x, y = v[:, 0].copy(), v[:, 1].copy(); v[:, 0], v[:, 1] = x * c - y * s, x * s + y * c; g.v[k:] = [tuple(q) for q in v + np.array(at)]


def spin(g, prof, at=(0, 0, 0), n=32, squash=(1, 1), turn=0.0, cap=True):
    """A turned shape whose picture runs from the first point of its outline (u = 0) to the last (u = 1)."""
    pr = np.array(prof, float); a = np.arange(n) * T / n; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; x, y = np.cos(a) * squash[0], np.sin(a) * squash[1]; c, s = math.cos(turn), math.sin(turn)
    g.sheet([np.stack([at[0] + r * (x * c - y * s), at[1] + r * (x * s + y * c), a * 0 + at[2] + h], -1) for r, h in pr], (False, True), (cap and pr[0][0] > 0.01, cap and pr[-1][0] > 0.01), us=l / l[-1])


def studs(G, metal, glow, spots, col, power=40, r=0.36, z=0.0):
    """Low lights let into the floor: a flat ring with a small dome."""
    q, l = Geo(), Geo()
    for x, y in spots: q.lathe([(r * 1.5, 0), (r * 1.42, 0.09), (r * 1.1, 0.14), (r * 0.98, 0.08)], (x, y, z), 20); l.lathe([(r, 0.06), (r * 0.9, r * 0.38), (r * 0.55, r * 0.66), (0.02, r * 0.76)], (x, y, z), 16); G.lamp((x * 0.97, y * 0.97, z + 0.9), col, power)
    G.add(q, metal); G.add(l, glow)
