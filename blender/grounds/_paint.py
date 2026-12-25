"""Painted surfaces for the grounds: few large shapes, the detail lies in the colour (blender/decks/_LOOK.md).

  m = paint('name', lambda t: t.mix('#a08060', '#604838', t.line(t.x / 0.6, 0.06)))     a material whose colour is written as a formula of the place
  g = Drawn(); g.tube(...); lay(G, g, m)                                               shapes that know their own length and turn: t.u, t.v, t.seed
t: x y z the place, nx ny nz where the surface looks, u round and v along the shape (0 to 1), seed a number for each shape, rand one for each loose piece.
"""
from ground import *


class Num:
    """A number in a node tree that can be calculated with."""
    def __init__(s, t, k): s.t, s.k = t, k
    def op(s, name, *a): q = s.t.N('ShaderNodeMath'); q.operation = name; [s.t.plug(v, q.inputs[i]) for i, v in enumerate((s, *a))]; return Num(s.t, q.outputs[0])
    def __add__(s, o): return s.op('ADD', o)
    def __sub__(s, o): return s.op('SUBTRACT', o)
    def __mul__(s, o): return s.op('MULTIPLY', o)
    def __truediv__(s, o): return s.op('DIVIDE', o)
    def __neg__(s): return s * -1
    def __rsub__(s, o): return s * -1 + o
    __radd__, __rmul__ = __add__, __mul__
    def floor(s): return s.op('FLOOR')
    def fract(s): return s.op('FRACT')
    def abs(s): return s.op('ABSOLUTE')
    def sin(s): return s.op('SINE')
    def min(s, o): return s.op('MINIMUM', o)
    def max(s, o): return s.op('MAXIMUM', o)
    def pow(s, o): return s.op('POWER', o)
    def sqrt(s): return s.op('SQRT')
    def ease(s, a, b):
        """0 below a, 1 above b, softly between; a may be the larger."""
        q = s.t.N('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; q.inputs['From Min'].default_value, q.inputs['From Max'].default_value = min(a, b), max(a, b); s.t.L(s.k, q.inputs['Value']); r = Num(s.t, q.outputs[0]); return r if b > a else 1 - r


class Paint:
    def __init__(s, m):
        s.nt, s.N, s.L = nodes(m); g = s.N('ShaderNodeNewGeometry'); s.at = g.outputs['Position']; a = s.N('ShaderNodeAttribute'); a.attribute_name = 'pt'
        s.x, s.y, s.z = s.split(s.at); s.nx, s.ny, s.nz = s.split(g.outputs['Normal']); s.u, s.v, s.seed = s.split(a.outputs['Vector']); s.rand = Num(s, g.outputs['Random Per Island'])
        s.r = (s.x * s.x + s.y * s.y).sqrt(); s.angle = s.y.op('ARCTAN2', s.x)
    def split(s, k): q = s.N('ShaderNodeSeparateXYZ'); s.L(k, q.inputs[0]); return [Num(s, o) for o in q.outputs]
    def plug(s, v, i): s.L(v.k, i) if isinstance(v, Num) else setattr(i, 'default_value', v)
    def vec(s, *a): q = s.N('ShaderNodeCombineXYZ'); [s.plug(v, q.inputs[i]) for i, v in enumerate(a)]; return q.outputs[0]
    def noise(s, scale, at=None, detail=2.5, warp=0.0):
        """Clouds of 0 to 1, mostly 0.3 to 0.7."""
        q = s.N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value, q.inputs['Detail'].default_value, q.inputs['Distortion'].default_value = scale, detail, warp; s.L(at or s.at, q.inputs['Vector']); return Num(s, q.outputs['Fac'])
    def dice(s, *a): q = s.N('ShaderNodeTexWhiteNoise'); s.L(s.vec(*a), q.inputs['Vector']); return Num(s, q.outputs['Value'])
    def cells(s, scale, at=None, soft=False):
        """Lumps like leaves or scales: distance from the middle of the cell, and a number for each cell."""
        q = s.N('ShaderNodeTexVoronoi'); q.inputs['Scale'].default_value = scale; q.feature = 'SMOOTH_F1' if soft else 'F1'; s.L(at or s.at, q.inputs['Vector']); c = s.N('ShaderNodeSeparateColor'); s.L(q.outputs['Color'], c.inputs[0]); return Num(s, q.outputs['Distance']), Num(s, c.outputs[0])
    def line(s, k, w, soft=0.5): f = (k.fract() - 0.5).abs(); return f.ease(0.5 - w * (1 + soft), 0.5 - w)  # a soft line at every whole number of k, w wide to each side
    def side(s): return s.x * s.ny.abs().ease(0.4, 0.6) + s.y * s.nx.abs().ease(0.4, 0.6)  # along the wall of a house that stands square
    def mix(s, a, b, k):
        q = s.N('ShaderNodeMix'); q.data_type = 'RGBA'; s.plug(k, q.inputs[0])
        for v, i in ((a, 6), (b, 7)): s.L(v, q.inputs[i]) if not isinstance(v, str) else setattr(q.inputs[i], 'default_value', rgb(v))
        return q.outputs[2]
    def shade(s, c, k):
        """c times the number k."""
        q = s.N('ShaderNodeMix'); q.data_type, q.blend_type, q.inputs[0].default_value = 'RGBA', 'MULTIPLY', 1; g = s.vec(k, k, k); s.L(c, q.inputs[6]) if not isinstance(c, str) else setattr(q.inputs[6], 'default_value', rgb(c)); s.L(g, q.inputs[7]); return q.outputs[2]


def paint(name, f, rough=0.75, glow=0.0, metal=0.0):
    m = bpy.data.materials.new(name); t = Paint(m); p = t.nt.nodes['Principled BSDF']; c = f(t); t.L(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = rough, metal
    if glow: t.L(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow
    return m


class Drawn(Geo):
    """Shapes that remember for every point where it lies on them."""
    def __init__(s): super().__init__(); s.pt, s.n = [], 0
    def grid(s, P, close=(False, False), cap=(False, False), t=None):
        P = np.asarray(P, float); a, b = P.shape[:2]; s.n += 1; u = np.arange(b) / max(b - 1, 1); u = 1 - np.abs(np.arange(b) / b * 2 - 1) if close[1] else u; v = np.arange(a) / max(a - 1, 1); q = (s.n * 0.6180339) % 1
        s.pt += [(u[j], v[i], q) for i in range(a) for j in range(b)]; super().grid(P, close, cap, t)


def lay(G, g, mat, part='prop', **kw):
    o = G.add(g, mat, part, **kw)
    if o is not None: a = o.data.attributes.new('pt', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array(g.pt, np.float32).ravel())
    return o


# ---- surfaces that both gardens and rocks need
def leafy(name, light, mid, deep, size=0.75):
    """Foliage: dabs of the brush as large as a hand is far away, light above, deep below."""
    def f(t):
        d, k = t.cells(1 / size); up = t.nz * 0.5 + 0.5 + (k - 0.5) * 0.5 - d * 0.35; return t.mix(t.mix(deep, mid, up.ease(0.1, 0.42)), light, up.ease(0.52, 0.86))
    return paint(name, f, 0.9)


def puff(name, light, mid, deep, low=-9.0, high=0.0):
    """Clouds: lit above, blue below."""
    return paint(name, lambda t: t.mix(t.mix(deep, mid, (t.nz * 0.5 + 0.5 + t.noise(0.35) * 0.5 - 0.25).ease(0.1, 0.55)), light, (t.nz + t.noise(0.35) * 0.7 - 0.35).ease(0.2, 0.85)), 1.0)


def rock(name, light, mid, deep, top, band=2.6, cover=0.55):
    """Cliffs: broad layers, a lit upper edge, and what grows on every ledge."""
    def f(t):
        h = t.z / band + t.noise(0.16) * 2.2; k = h.fract(); c = t.mix(mid, light, (k + t.noise(0.5) * 0.5 - 0.25).ease(0.35, 0.95)); c = t.mix(c, deep, (t.line(h, 0.07) * 0.55).max(t.line(h * 0.5 + 0.23, 0.035) * 0.8)); c = t.shade(c, t.dice(h.floor(), 0.0, 0.0) * 0.2 + 0.9)
        g = t.shade(top, t.noise(0.45).ease(0.35, 0.62) * 0.4 + 0.72); return t.mix(c, g, (t.nz + t.noise(0.9) * 0.5 - 0.25).ease(cover, cover + 0.1))
    return paint(name, f, 0.9)


def wood(name, light, mid, deep, plank=0.0, along='z'):
    """plank = 0: branches (along their length); otherwise boards of that width on a square house, upright (z) or lying (x)."""
    def f(t):
        if plank:
            s = t.side() if along == 'z' else t.z; q = s / plank; l = t.z if along == 'z' else t.side(); g = t.noise(1.0, t.vec(q * 2.2, l * 0.22, q.floor() * 3.7), 2, 0.6); c = t.mix(mid, light, g.ease(0.35, 0.68)); c = t.shade(c, t.dice(q.floor(), 3.0, 1.0) * 0.26 + 0.86); return t.mix(c, deep, t.line(q, 0.045, 0.8) * 0.85)
        g = t.noise(1.0, t.vec(t.u * 3.2, t.v * 2.4, t.seed * 40), 2, 0.8); c = t.mix(mid, light, g.ease(0.4, 0.62)); c = t.mix(c, deep, g.ease(0.4, 0.27) * 0.8); return t.shade(c, t.seed * 0.45 + 0.75)
    return paint(name, f, 0.8)


def tiles(name, light, mid, deep, size=(1.0, 0.8)):
    """A roof with rounded shingles, painted: rows along the height, each laid over the next."""
    def f(t):
        v = t.z / size[1]; row = v.floor(); u = t.side() / size[0] + row * 0.5; w = (u.fract() - 0.5) * 2; e = v.fract() - w * w * 0.42; k = t.dice(u.floor(), row, 2.0); c = t.mix(mid, light, (e + (k - 0.5) * 0.5).ease(0.1, 0.9)); return t.mix(c, deep, (e.ease(0.12, 0.0)).max(t.line(u, 0.04, 1.0) * v.fract().ease(0.35, 0.5) * 0.6) * 0.75)
    return paint(name, f, 0.6)


def carve(G, mat, shapes, z=0.1, r=1.16):
    """The sign in the middle of the field: outlines on a plain disc that covers the star of the kit."""
    if G.finish_: G.finish_['star'] = 0  # the relief gets this sign instead
    d = Mesh(); d.prism(circle(r, 64), 0.0, 0.07, chamfer=0.01); m = Mesh()
    for P in shapes: m.prism([tuple(p) for p in P], 0.05, z, chamfer=0.012)
    return d, m
