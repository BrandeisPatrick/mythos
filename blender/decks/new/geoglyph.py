"""Stills for the deck idea "geoglyph": giant drawings in the ground that stand up. Deep black stone, lines of aquamarine light cut into it.
Every figure is our own drawing: a goat whose horns are spirals, a ray that swims through the earth, a mountain beast with antlers like a river delta.
  /opt/blender-venv/bin/python blender/decks/new/geoglyph.py small medium ace entrance [draft]
Only black stone, painted lines and glow: the game can show all of it."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corked import *                                                       # noqa: E402  the studio: put, pbr, shine, studio, light, shoot, mat
from corked import V3, out_, DRAFT, ROOT_, HERE                            # noqa: E402

AQ, CORE = '#00f0c8', '#c8fff2'


# ------------------------------------------------------------------ drawing
def far(mask):
    """Distance of every pixel inside a mask to its edge."""
    n, m = mask.shape; f = np.where(mask, 1e9, 0.).astype(np.float32); i = np.arange(n, dtype=np.float32); D = (i[:, None] - i[None]) ** 2; a = np.empty_like(f)
    for k in range(0, m, 32): a[:, k:k + 32] = (f[None, :, k:k + 32] + D[:, :, None]).min(1)
    j = np.arange(m, dtype=np.float32); E = (j[:, None] - j[None]) ** 2; b = np.empty_like(f)
    for k in range(0, n, 32): b[k:k + 32] = (a[k:k + 32, None, :] + E[None]).min(2)
    return np.sqrt(b)


class Sheet:
    """A drawing seen along one axis of the body: contour lines that follow its outline, and strokes laid into it."""
    def __init__(s, g, ax, px=640):
        s.ax = ax; q = g.v[:, ax]; s.lo = q.min(0) - .25; s.size = float((q.max(0) + .25 - s.lo).max()); s.n = px
        from PIL import Image, ImageDraw
        im = Image.new('L', (px, px)); d = ImageDraw.Draw(im); P = (q - s.lo) / s.size * px
        for f in g.f: d.polygon([tuple(P[i]) for i in f], fill=255)
        s.mask = np.asarray(im) > 0; s.d = far(s.mask) * s.size / px; s.ink = np.zeros((px, px), np.float32); s.hush = np.zeros((px, px), np.float32)

    def contour(s, at, w):
        for a in at: s.ink = np.maximum(s.ink, np.clip((w / 2 - np.abs(s.d - a)) / (s.size / s.n) + .5, 0, 1) * (1 - s.hush))
        return s

    def stroke(s, pts, w, soft=True, clear=0.):
        """A line through points (in metres); clear: black room it keeps free around itself."""
        from PIL import Image, ImageDraw
        p = (np.asarray(spline(pts, 10) if soft and len(pts) > 2 else pts, float) - s.lo) / s.size * s.n * 4; a = []
        for k in ([w + clear * 2] if clear else []) + [w]:
            im = Image.new('L', (s.n * 4,) * 2); d = ImageDraw.Draw(im); q = k / s.size * s.n * 4; d.line([tuple(x) for x in p], fill=255, width=max(1, round(q)), joint='curve')
            for x in (p[0], p[-1]): d.ellipse([x[0] - q / 2, x[1] - q / 2, x[0] + q / 2, x[1] + q / 2], fill=255)
            a.append(np.asarray(im.resize((s.n, s.n), Image.BOX), np.float32) / 255)
        if clear: s.ink *= 1 - a[0]; s.hush = np.maximum(s.hush, a[0])
        s.ink = np.maximum(s.ink, a[-1]); return s

    def spiral(s, c, r, turns, w, start=0., way=1, clear=.0, inner=.06):
        t = np.linspace(0, 1, 90); a = math.radians(start) + way * t * turns * 2 * math.pi; q = r - (r - inner) * t
        return s.stroke(np.column_stack([c[0] + q * np.cos(a), c[1] + q * np.sin(a)]), w, False, clear)

    def image(s, name, ink=None):
        k = s.ink if ink is None else ink; im = bpy.data.images.new(name, s.n, s.n, float_buffer=False, is_data=True); a = np.ones((s.n, s.n, 4), np.float32); a[..., :3] = k[..., None]; im.pixels.foreach_set(a.ravel()); im.pack(); return im


def rock(sheets, power=5., color='#050709', rough=.42, extra=None):
    """Black stone with the drawings laid on from their three sides; the lines are cut in and lit from below."""
    m, nt, N, L = mat('glyph'); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value = (*rgb(color)[:3], 1), rough
    c, g, vt, sp, sn = N('ShaderNodeTexCoord'), N('ShaderNodeNewGeometry'), N('ShaderNodeVectorTransform'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeSeparateXYZ')
    vt.vector_type, vt.convert_from, vt.convert_to = 'NORMAL', 'WORLD', 'OBJECT'; L(g.outputs['Normal'], vt.inputs[0]); L(vt.outputs[0], sn.inputs[0]); L(c.outputs['Object'], sp.inputs[0]); tot = None
    for s in sheets:
        o = 3 - sum(s.ax); cb, im, ab, mr, mu = N('ShaderNodeCombineXYZ'), N('ShaderNodeTexImage'), N('ShaderNodeMath'), N('ShaderNodeMapRange'), N('ShaderNodeMath'); im.image, im.extension = s.image('glyph'), 'CLIP'
        for k in (0, 1): a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value, a.inputs[2].default_value = 1 / s.size, -float(s.lo[k]) / s.size; L(sp.outputs[s.ax[k]], a.inputs[0]); L(a.outputs[0], cb.inputs[k])
        L(cb.outputs[0], im.inputs['Vector']); ab.operation = 'ABSOLUTE'; L(sn.outputs[o], ab.inputs[0]); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = getattr(s, 'edge', (.50, .64)); L(ab.outputs[0], mr.inputs[0]); mu.operation = 'MULTIPLY'; L(im.outputs['Color'], mu.inputs[0]); L(mr.outputs[0], mu.inputs[1])
        if tot: x = N('ShaderNodeMath'); x.operation = 'MAXIMUM'; L(tot.outputs[0], x.inputs[0]); L(mu.outputs[0], x.inputs[1]); tot = x
        else: tot = mu
    st, cr = N('ShaderNodeMath'), N('ShaderNodeValToRGB'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = power; L(tot.outputs[0], st.inputs[0]); L(st.outputs[0], p.inputs['Emission Strength']); L(tot.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements; e[0].color, e[1].color = (*rgb('#00806a')[:3], 1), (*rgb(AQ)[:3], 1); L(cr.outputs[0], p.inputs['Emission Color'])
    n, v, ad, b = N('ShaderNodeTexNoise'), N('ShaderNodeTexVoronoi'), N('ShaderNodeMath'), N('ShaderNodeBump'); L(c.outputs['Object'], n.inputs['Vector']); L(c.outputs['Object'], v.inputs['Vector']); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, v.inputs['Scale'].default_value = 5, 9, 1.6; ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .55; L(v.outputs['Distance'], ad.inputs[0]); L(n.outputs['Fac'], ad.inputs[2])
    sb = N('ShaderNodeMath'); sb.operation = 'MULTIPLY_ADD'; sb.inputs[1].default_value = -.9; L(tot.outputs[0], sb.inputs[0]); L(ad.outputs[0], sb.inputs[2]); L(sb.outputs[0], b.inputs['Height']); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .55, .07; L(b.outputs[0], p.inputs['Normal']); return m


def earth(color='#4a3a2c', dark='#1a1310'):
    """Dry desert ground, cracked."""
    m, nt, N, L = mat('earth'); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = .95; c, n, v, r, b, mx = N('ShaderNodeTexCoord'), N('ShaderNodeTexNoise'), N('ShaderNodeTexVoronoi'), N('ShaderNodeValToRGB'), N('ShaderNodeBump'), N('ShaderNodeMath')
    for q in (n, v): L(c.outputs['Object'], q.inputs['Vector'])
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, v.inputs['Scale'].default_value, v.feature = 2.2, 10, 2.4, 'DISTANCE_TO_EDGE'; L(n.outputs['Fac'], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .32, .70, (*rgb(dark)[:3], 1), (*rgb(color)[:3], 1); L(r.outputs[0], p.inputs['Base Color'])
    k = N('ShaderNodeMapRange'); k.inputs['From Max'].default_value = .05; L(v.outputs['Distance'], k.inputs[0]); mx.operation = 'ADD'; L(k.outputs[0], mx.inputs[0]); L(n.outputs['Fac'], mx.inputs[1]); L(mx.outputs[0], b.inputs['Height']); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .7, .05; L(b.outputs[0], p.inputs['Normal']); return m


def slab(w, d, h, seed, m_top):
    """A broken plate of the ground."""
    q = np.random.RandomState(seed); k = 7; a = np.sort(q.uniform(0, 2 * np.pi, k)); a = np.linspace(0, 2 * np.pi, k, endpoint=False) + q.uniform(-.3, .3, k); o = np.column_stack([w * np.cos(a) * q.uniform(.7, 1.1, k), d * np.sin(a) * q.uniform(.7, 1.1, k)]); return extrude(o, h, h * .15).rot(90)


def line3(path, r, power=5): return put(tube(path, r, 8, 6), shine(AQ, power), sharp=None)


def night(c, s, warm='#ffd8b0'):
    """Low sun behind, cool sky in front."""
    p = lambda *q: tuple(np.array(c) + np.array(q) * s); k = s * s
    light(p(-3.4, -4.4, 3.2), c, 2.4 * s, 300 * k, '#dfe9ff', 2.6 * s).visible_glossy = True; light(p(4.4, 1.6, 2.6), c, 1.2 * s, 620 * k, warm, 4 * s); light(p(-4.4, 2.4, 1.6), c, .8 * s, 520 * k, '#a8fff0', 4 * s); light(p(.4, 4.2, 4.2), c, 2.6 * s, 420 * k, '#e8f4ff')


# ------------------------------------------------------------------ small: a goat, its horns two spirals
def small():
    studio((-1.6, -8.6, .9), (.10, 0, 1.55), 50); night((0, 0, 1.4), 1.25)
    leg = lambda y, *p: tube([(x, y * k, z) for (x, z), k in zip(p, (.7, 1, 1.05, 1.0, 1.0))], [.33, .185, .085, .068, .10], 14, 5)
    parts = [tube([(1.22, 0, 1.18), (.72, 0, 1.34), (.05, 0, 1.52), (-.55, 0, 1.86), (-.92, 0, 2.18)], [(.24, .28), (.37, .43), (.35, .40), (.42, .52), (.27, .36)], 22, 6), tube([(-.80, 0, 2.06), (-1.12, 0, 2.48), (-1.30, 0, 2.74)], [(.25, .36), (.17, .24), (.15, .18)], 16, 5),
             leg(.26, (-.62, 1.82), (-1.02, 1.42), (-1.42, 1.62), (-1.62, 1.30), (-1.74, 1.10)), leg(-.26, (-.62, 1.82), (-1.20, 1.72), (-1.66, 1.98), (-1.96, 1.72), (-2.10, 1.54)), leg(.27, (.92, 1.18), (1.02, .66), (1.52, .42), (1.72, .02), (1.86, -.18)), leg(-.27, (.96, 1.20), (1.32, .80), (1.86, .74), (2.16, .42), (2.32, .26)),
             tube([(1.30, 0, 1.30), (1.52, 0, 1.52), (1.60, 0, 1.78)], [.13, .09, .02], 10, 4)]
    body = fuse(parts, voxel=.035 if not DRAFT else .05, smooth=3, tris=26000)
    hd = skull([(.20, .13, .15, .0, -.15, 2, 2), (.02, .165, .17, .02, -.17, 2.4, 2.2), (-.22, .125, .11, .0, -.15, 2.6, 2.2), (-.46, .085, .05, -.02, -.12, 2.4, 2.2), (-.58, .055, .01, -.04, -.10, 2, 2)], 24, 4).rot(38, 0, 0).rot(0, 0, -90).move(-1.36, 0, 2.78)
    s = Sheet(body, (0, 2)); s.contour((.105,), .040); s.spiral((-.52, 1.88), .30, 2.2, .042, 200, 1, .05); s.spiral((.86, 1.28), .28, 2.0, .042, -20, -1, .05)
    for k in range(4): x = -.10 + .20 * k; s.stroke([(x - .06, 1.86 - .13 * k), (x + .02, 1.62 - .11 * k), (x - .05, 1.38 - .09 * k)], .036)
    s.stroke([(-.80, 2.08), (-1.02, 2.40), (-1.24, 2.68)], .040); f = Sheet(body, (1, 2)); f.edge = (.62, .75)
    st = rock([s], 4.5); put(body, st, sharp=None); h_ = Sheet(hd, (0, 2)); h_.contour((.055,), .026); put(hd, rock([h_], 4.5), sharp=None)
    for sd in (1, -1):
        t = np.linspace(0, 1, 60); a = math.radians(172) - t * math.radians(560); r = 1.06 * (1 - t) ** .72 + .16; c = np.array((-.36, 3.10)); P = np.column_stack([c[0] + r * np.cos(a) * .98, sd * (.09 + .44 * t ** .8), c[1] + r * np.sin(a) * .98]); P[:, 2] += (2.92 - P[0, 2]) * (1 - t) ** 3; P[:, 0] += (-1.24 - P[0, 0]) * (1 - t) ** 3
        w = .150 * (1 - t) ** .55 + .030; g = tube(P, np.column_stack([w * .72, w]), 12, 1, up=(0, 1, 0)); put(g, pbr('#050709', .40, bump=.4, scale=9), sharp=None)
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); line3((P + np.array((0, -1, 0)) * w[:, None] * 1.0)[2:-2], .024); line3((P + np.array((0, 1, 0)) * w[:, None] * 1.0)[2:-2], .024)
        e = np.array((-1.46, sd * .150, 2.80)); put(tube([e + (.10, 0, .02), e, e - (.10, sd * .015, .045)], [.004, .026, .004], 8, 4), shine(CORE, 9))
    # what still hangs on it of the ground it lay in
    q = np.random.RandomState(3); et = earth()
    for i in range(11): x = q.uniform(-1.4, 2.2); k = q.uniform(.07, .20); put(slab(k, k * .8, k * .5, i, et).rot(*q.uniform(-50, 50, 3)).move(x, q.uniform(-.5, .5), .05 + .28 * abs(x - .2) * q.uniform(.3, 1) - .1), et, False)
    shoot('small', 200, 'geoglyph')


# ------------------------------------------------------------------ medium: a ray that swims through the earth
def ray_mesh():
    H = np.array([(0, -1.62), (.24, -1.62), (.46, -1.50), (.95, -1.18), (1.7, -.86), (2.6, -.42), (3.45, .28), (4.05, 1.05), (3.25, .82), (2.3, .72), (1.45, .88), (.80, 1.26), (.34, 1.62), (0, 1.72)]); half = spline(H, 6); full = np.vstack([half, (half * (-1, 1))[::-1][1:-1]]); c = np.array((0, .1)); n = len(full); rows_ = 15; v, f = [], []
    lift = lambda x, y: .30 * (np.abs(x) / 2.2) ** 2.1 - .10 * np.abs(x)
    for sg in (1, -1):
        b = len(v)
        for i in range(rows_):
            u = i / (rows_ - 1); q = c + (full - c) * u; ax = np.abs(q[:, 0]); th = np.sqrt(np.clip(1 - u ** 2.2, 0, 1)) * (.42 * np.exp(-(ax / .78) ** 2) + .15 * np.exp(-(ax / 2.4) ** 2)); v += [(x, y, z) for x, y, z in zip(q[:, 0], q[:, 1], lift(q[:, 0], q[:, 1]) + sg * th * (1 if sg > 0 else .55))]
        for i in range(rows_ - 1):
            for j in range(n): a = (b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j); f.append(a if sg > 0 else a[::-1])
    return Geo(np.array(v), f)


def medium():
    studio((-1.2, -12.4, -1.4), (-.35, 0, .85), 50); night((0, 0, .8), 1.75)
    g = ray_mesh(); s = Sheet(g, (0, 1), 900); s.edge = (.12, .3); w = .060; s.contour((.13,), w)
    for sd in (1, -1):
        for k in range(8):                                                     # the fans of the wings
            t = k / 7; a = np.array((sd * (.62 + .10 * k), -.62 + .20 * k)); b = np.array((sd * (1.55 + 1.75 * math.sin(math.pi * (.12 + .62 * t))), -.60 + 1.28 * t)); m_ = (a + b) / 2 + (0, -.10 - .06 * k); s.stroke([a, m_, b], w * .85)
        s.spiral((sd * .34, -.98), .20, 1.9, w * .7, 90 - sd * 90, sd, .05, .03)
    for k in range(5): r = .30 - .035 * k; s.stroke([(-r, -.30 + .32 * k), (0, -.14 + .32 * k), (r, -.30 + .32 * k)], w * .85, True, .03)
    T = lambda q: q.rot(-58, 0, 0).rot(0, -15, 0).rot(0, 0, 18).move(0, 0, .95); o = put(g, rock([s], 4.5), sharp=None); M = (Matrix.Translation((0, 0, .95)) @ Euler((0, 0, math.radians(18))).to_matrix().to_4x4() @ Euler((0, math.radians(-15), 0)).to_matrix().to_4x4() @ Euler((math.radians(-58), 0, 0)).to_matrix().to_4x4()); o.matrix_world = M
    st = pbr('#050709', .40, bump=.4, scale=7)
    for sd in (1, -1): h = [(sd * .30, -1.45, .02), (sd * .46, -1.86, .02), (sd * .42, -2.24, .06), (sd * .24, -2.48, .12)]; x = put(tube(h, [(.17, .10), (.14, .08), (.09, .06), (0, 0)], 12, 6), st, sharp=None); x.matrix_world = M; x = line3([(a, b, c + .085) for a, b, c in h[:3]] + [(h[3][0], h[3][1], h[3][2] + .02)], .022); x.matrix_world = M
    tl = [(0, 1.45, .05), (.02, 2.2, .06), (.18, 3.0, .20), (.62, 3.7, .60), (1.25, 4.15, 1.15), (1.6, 4.9, 1.6)]; x = put(tube(tl, [.20, .13, .095, .07, .045, 0], 12, 8), st, sharp=None); x.matrix_world = M; x = line3([(a, b, c + r) for (a, b, c), r in zip(tl[:-1], (.20, .13, .095, .07, .05))], .020); x.matrix_world = M
    q = np.random.RandomState(5); et = earth()
    for i in range(16): a = q.uniform(-2.6, 2.6); k = q.uniform(.10, .34); put(slab(k, k * .8, k * .45, i + 20, et).rot(*q.uniform(-60, 60, 3)).move(a, q.uniform(-.8, .6), -1.55 + .5 * q.uniform(0, 1) - .06 * a * a), et, False)
    shoot('medium', 200, 'geoglyph')


# ------------------------------------------------------------------ ace: the mountain beast, antlers like a river delta
def beast(step=1.):
    """-> [(shape, drawing sheets)], antlers as paths [(points, radii)]; it looks towards -x."""
    leg = lambda y, dx, dz, *p: tube([(x + dx * k, y * j, z + dz * k) for (x, z), k, j in zip(p, (0, .55, 1, 1, 1), (.78, 1, 1.08, 1.08, 1.08))], [1.02, .66, .44, .42, .52], 18, 5)
    hind = lambda y, dx, dz, *p: tube([(x + dx * k, y * j, z + dz * k) for (x, z), k, j in zip(p, (0, .55, 1, 1, 1), (.78, 1, 1.05, 1.05, 1.05))], [.92, .62, .34, .32, .48], 18, 5)
    F_, H_ = [(-1.25, 3.05), (-1.50, 1.95), (-1.20, 1.02), (-1.24, .52), (-1.36, .10)], [(2.15, 2.75), (1.80, 1.75), (2.42, .98), (2.30, .48), (2.20, .08)]
    parts = [tube([(3.05, 0, 2.75), (2.35, 0, 3.15), (1.15, 0, 3.55), (-.30, 0, 4.22), (-1.45, 0, 3.95), (-2.25, 0, 3.35)], [(.45, .55), (.92, 1.02), (1.08, 1.22), (1.30, 1.62), (1.18, 1.38), (.80, .95)], 28, 6), tube([(-1.9, 0, 3.55), (-2.65, 0, 3.05), (-3.15, 0, 2.75)], [(.78, 1.0), (.58, .74), (.42, .50)], 20, 5),
             leg(1.02, -.95 * step, .55 * step, *F_), leg(-1.02, .55 * step, 0, *F_), hind(.92, .45 * step, 0, *H_), hind(-.92, -.55 * step, .0, *H_), tube([(3.0, 0, 3.0), (3.42, 0, 2.5), (3.52, 0, 1.9), (3.40, 0, 1.45)], [.30, .17, .12, 0], 12, 5)]
    body = fuse(parts, voxel=.075 if not DRAFT else .10, smooth=3, tris=42000)
    hd = skull([(.55, .34, .36, .02, -.40, 2.2, 2.2), (.15, .46, .46, .06, -.48, 2.6, 2.4), (-.35, .40, .34, .04, -.46, 3.0, 2.6), (-.95, .28, .18, -.02, -.40, 3.0, 2.8), (-1.45, .25, .08, -.06, -.36, 2.8, 2.6), (-1.70, .15, .0, -.10, -.28, 2.2, 2.2)], 30, 4).rot(30, 0, 0).rot(0, 0, -90).move(-3.25, 0, 2.72)
    claws = []
    for x, y, z, k in ((-1.36 - .95 * step, 1.10, .10 + .55 * step, 1), (-1.36 + .55 * step, -1.10, .10, 1), (2.20 + .45 * step, .97, .08, .85), (2.20 - .55 * step, -.97, .08, .85)):
        for j in (-1, 0, 1): claws.append(tube([(x - .22 * k, y + .24 * j * k, z + .16), (x - .66 * k, y + .33 * j * k, z + .14), (x - 1.02 * k, y + .38 * j * k, z - .12)], [.20 * k, .14 * k, 0], 10, 4))
    v = body.v = np.array(body.v, float); up = (v[:, 1] > .2) & (v[:, 0] < -1.0) & (v[:, 2] < 1.4); v[:, 2] = np.maximum(v[:, 2], np.where(up, .55 * step - .10, -.10))      # flat soles
    body = join([body] + claws)
    an = []
    for sd in (1, -1):
        B = [(-2.98, .30, 3.15), (-2.70, .95, 3.80), (-2.42, 1.85, 4.55), (-2.45, 2.62, 5.50), (-2.78, 2.95, 6.55), (-3.20, 2.85, 7.40)]; an.append(([(x, sd * y, z) for x, y, z in B], [.32, .29, .25, .20, .135, 0]))
        for a, b, c, r in (((-2.70, .95, 3.80), (-3.25, 1.35, 4.35), (-3.95, 1.45, 4.75), .150), ((-2.42, 1.85, 4.55), (-2.95, 2.55, 4.75), (-3.55, 3.15, 5.25), .145), ((-2.43, 2.30, 5.10), (-2.05, 2.15, 6.05), (-2.00, 1.75, 7.05), .135), ((-2.45, 2.62, 5.50), (-2.75, 3.45, 5.90), (-3.05, 4.05, 6.60), .125), ((-2.65, 2.85, 6.15), (-2.35, 2.75, 6.95), (-2.35, 2.35, 7.75), .085)):
            a, b, c = ((p[0], sd * p[1], p[2]) for p in (a, b, c)); an.append(([a, b, c], [r * 1.3, r * 1.02, 0]))
    return body, hd, an


def draw_beast(body, hd, w=.082):
    s = Sheet(body, (0, 2), 900); s.edge = (.42, .58); s.contour((.20,), w)
    s.spiral((-1.12, 3.52), .72, 2.6, w, 250, 1, .10, .08); s.spiral((2.02, 3.02), .56, 2.2, w, -60, -1, .10, .08)                     # shoulder and haunch
    for k in range(5): x = -.02 + .34 * k; s.stroke([(x - .10, 4.95 - .24 * k), (x + .10, 4.10 - .17 * k), (x + .02, 3.25 - .08 * k), (x - .16, 2.78 - .02 * k)], w * .85, True, .05)      # rivers run down the flank
    s.stroke([(-1.75, 4.45), (-2.30, 3.82), (-2.95, 3.12)], w * .9); s.stroke([(-1.72, 4.02), (-2.25, 3.48), (-2.80, 2.95)], w * .9)
    f = Sheet(body, (1, 2), 700); f.edge = (.66, .78); f.contour((.24,), w); h = Sheet(hd, (0, 2), 500); h.edge = (.35, .5); h.contour((.115,), w * .62)
    s.stroke([(-1.12, 3.52), (-1.121, 3.521)], w * 2.6, False); return s, f, h


def raise_beast(M=None, power=4.6, step=1., quiet=False):
    body, hd, an = beast(step); s, f, h = draw_beast(body, hd); O = [put(body, rock([s, f], power), sharp=None), put(hd, rock([h], power), sharp=None)]; st = pbr('#050709', .42, bump=.5, scale=5)
    for P, R in an:
        O.append(put(tube(P, R, 14, 7), st, sharp=None)); q = spline(P, 9); r = spline(np.array(R, float)[:, None], 9)[:, 0]; k = np.arange(len(q)) < len(q) * .93
        for off in ((-.95, 0, .10), (.95, 0, .10)): O.append(line3((q + np.array(off) * r[:, None])[k], np.interp(np.arange(k.sum()), [0, k.sum()], [.052, .020]), power))
    for sd in (1, -1): e = np.array((-3.62, sd * .43, 2.72)); O.append(put(tube([e + (.24, sd * .02, .16), e, e - (.26, sd * .06, .10)], [.01, .062, .01], 8, 5), shine(CORE, 10)))
    if M is not None:
        for o in O: o.matrix_world = M @ o.matrix_world
    return O, (body, hd, an, s)


def crust(seed=2, n=15, et=None):
    """Plates of the desert still lie on its back and slide off."""
    q = np.random.RandomState(seed); et = et or earth('#6a5440', '#2a2019')
    for i in range(n):
        x = q.uniform(-1.6, 2.6); y = q.uniform(-.75, .75); z = np.interp(x, [-1.8, -.3, 1.15, 2.6], [5.10, 5.72, 4.72, 4.05]) - .42 * y * y; k = q.uniform(.24, .52); put(slab(k, k * .85, .13, i + 60, et).rot(y * -38 + q.uniform(-10, 10), q.uniform(6, 22) if x > -.3 else -18, q.uniform(0, 360)).move(x, y, z + .04), et, False)
    for i in range(12): x = q.uniform(-2.0, 3.0); k = q.uniform(.10, .30); put(slab(k, k * .8, k * .5, i + 90, et).rot(*q.uniform(-70, 70, 3)).move(x, q.choice((-1, 1)) * q.uniform(1.5, 2.2), q.uniform(.9, 3.6)), et, False)


def ace():
    studio((-9.2, -11.6, .35), (-.75, -.1, 3.75), 38); night((0, 0, 3.4), 3.5); raise_beast(); crust(); shoot('ace', 220, 'geoglyph')


# ------------------------------------------------------------------ the entrance: drawn, torn loose, there
def plain(ink=None, s=None, y0=0., upto=1., power=6.):
    """The desert at night, with the drawing in it: on the ground, x stays x and what is height becomes depth."""
    m = earth('#2c2420', '#0c0a0b'); nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if ink is not None:
        c, sp, cb, im = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeCombineXYZ'), N('ShaderNodeTexImage'); L(c.outputs['Object'], sp.inputs[0]); im.image, im.extension = s.image('ground', ink), 'CLIP'
        for k, o in ((0, 0.), (1, y0)): a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value, a.inputs[2].default_value = 1 / s.size, (-float(s.lo[k]) - o) / s.size; L(sp.outputs[k], a.inputs[0]); L(a.outputs[0], cb.inputs[k])
        L(cb.outputs[0], im.inputs['Vector']); e = N('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = power; L(im.outputs['Color'], e.inputs[0]); L(e.outputs[0], p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value = (*rgb(AQ)[:3], 1)
    X, Y = np.meshgrid(np.linspace(-40, 40, 160), np.linspace(-16, 60, 150)); g = np.random.RandomState(1); Z = .05 * np.sin(X * .7 + np.sin(Y * .4)) * np.sin(Y * .5) + np.clip((Y - 26) / 20, 0, 1) ** 1.5 * (2.2 + 1.6 * np.sin(X * .16) + 1.0 * np.sin(X * .37 + 1)); v = np.stack([X, Y, Z], -1).reshape(-1, 3); n = 160
    return put(Geo(v, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(149) for j in range(n - 1)]), m, sharp=None)


def flat_ink(s, an, fill=0., part=1., w=.10):
    """The whole beast as a line drawing: its outline, its inner lines, its antlers; part: how much of it has been drawn, from the tail to the antlers."""
    from PIL import Image, ImageDraw
    k = 4; im = Image.new('L', (s.n * k,) * 2); d = ImageDraw.Draw(im); P = lambda q: [tuple((np.array((x, z)) - s.lo) / s.size * s.n * k) for x, z in q]
    for a, r in an:
        if a[0][1] < 0 or a[1][1] < 0: continue
        q = spline(a, 8); d.line(P([(p[0] - .25 * (p[1] - .3), p[2]) for p in q]), fill=255, width=int(w / s.size * s.n * k), joint='curve')
    t = np.asarray(im.resize((s.n, s.n), Image.BOX), np.float32) / 255; X = np.linspace(s.lo[0], s.lo[0] + s.size, s.n)[None]; x0 = s.lo[0] + s.size
    ink = np.maximum(np.maximum(s.ink, np.clip((w / 2 - np.abs(s.d - w / 2)) / (s.size / s.n) + .5, 0, 1) * (s.d > 0)), t); edge = 3.7 - 8.2 * part; return ink * np.clip((X - edge) / .10, 0, 1), edge


def entrance():
    from PIL import Image
    pics = []
    for i in range(3):
        studio(((-2.6, -7.6, 10.2), (-7.4, -12.6, 3.6), (-8.4, -13.0, .9))[i], ((-.55, 3.2, 0), (-.1, .9, 1.7), (-.6, 0, 3.9))[i], 34); bpy.context.scene.camera.data.sensor_fit = 'VERTICAL'; bpy.context.scene.camera.data.sensor_height, bpy.context.scene.camera.data.lens = 24, (28, 29, 31)[i]
        light((14, 16, 12), (0, 0, 2), 6, 5200, '#ffcf9c'); light((-14, -10, 9), (0, 0, 2), 7, 1700, '#9fb8ff'); light((-10, 14, 6), (0, 0, 3), 4, 2600, '#a8fff0', 9)
        body, hd, an = beast(1.); s, f, h = draw_beast(body, hd); et = earth('#4a3a2e', '#17110f'); q = np.random.RandomState(4)
        lo, sz = np.array((-4.6, -.4)), 9.0; g_ = Geo(np.vstack([body.v, hd.v]), body.f + [tuple(j + len(body.v) for j in t) for t in hd.f]); a_ = Sheet(g_, (0, 2), 900)
        big = Geo(np.vstack([g_.v, [(-5.2, 0, -.4), (-5.2, 0, 8.4), (3.8, 0, 8.4)]]), g_.f); S_ = Sheet(big, (0, 2), 1100); S_.contour((.22,), .085); S_.spiral((-1.12, 3.52), .72, 2.6, .09, 250, 1, .10, .08); S_.spiral((2.02, 3.02), .56, 2.2, .09, -60, -1, .10, .08)
        for k in range(5): x = -.02 + .34 * k; S_.stroke([(x - .10, 4.95 - .24 * k), (x + .10, 4.10 - .17 * k), (x + .02, 3.25 - .08 * k), (x - .16, 2.78 - .02 * k)], .075, True, .05)
        if i == 0:
            ink, ed = flat_ink(S_, an, part=.86); plain(ink, S_, 0.); l = bpy.data.lights.new('p', 'POINT'); l.energy, l.color, l.shadow_soft_size = 260, rgb(AQ)[:3], .3; o = bpy.data.objects.new('p', l); bpy.context.scene.collection.objects.link(o); col = np.abs(np.linspace(S_.lo[0], S_.lo[0] + S_.size, S_.n) - (ed + .12)).argmin(); zz = np.nonzero(flat_ink(S_, an, part=1.)[0][:, col] > .5)[0]
            for z in sorted({int(v) // 60 * 60 for v in zz}): yy = S_.lo[1] + (zz[np.abs(zz - z).argmin()]) / S_.n * S_.size; put(ball(.10, 14, 8).move(ed + .10, yy, .08), shine(CORE, 14))
            o.location = (ed, 4, 1.2)
        if i == 1:
            ink, _ = flat_ink(S_, an); plain(ink * .55, S_, 0., power=3.)
            M = Matrix.Translation((.9, 1.0, -1.55)) @ Euler((math.radians(-26), math.radians(24), 0)).to_matrix().to_4x4(); raise_beast(M, 5.2)
            for j in range(46): a = q.uniform(0, 2 * math.pi); r = q.uniform(2.5, 4.4); k = q.uniform(.25, .85); put(slab(k, k * .8, k * .28, j, et).rot(q.uniform(-50, 50), q.uniform(-50, 50), q.uniform(0, 360)).move(.4 + r * 1.05 * math.cos(a), 1.0 + r * .72 * math.sin(a), q.uniform(-.05, .35) + (q.uniform(0, 2.4) if j % 4 == 0 else 0)), et, False)
        if i == 2:
            plain(); raise_beast(None, 5.0); crust(et=et)
            for j in range(30): a = q.uniform(0, 2 * math.pi); r = q.uniform(2.6, 5.4); k = q.uniform(.18, .55); put(slab(k, k * .8, k * .3, j, et).rot(q.uniform(-16, 16), q.uniform(-16, 16), q.uniform(0, 360)).move(.2 + r * math.cos(a), r * .8 * math.sin(a), .04), et, False)
        shoot(f'part{i}', 130, 'geoglyph', (533, 640))
        p = os.path.join(ROOT_, 'build', 'new') if DRAFT else HERE; q_ = os.path.join(p, f'geoglyph_part{i}.' + ('png' if DRAFT else 'webp')); pics.append(Image.open(q_).convert('RGB').copy()); os.remove(q_)
    W, H = (800, 320) if DRAFT else (1600, 640); o = Image.new('RGB', (W, H), '#05070a'); k = (W - 2 * 6) // 3
    for i, a in enumerate(pics): o.paste(a.resize((k, H), Image.LANCZOS), (i * (k + 6), 0))
    p = os.path.join(ROOT_, 'build', 'new') if DRAFT else HERE; o.save(os.path.join(p, 'geoglyph_entrance.webp'), quality=90, method=6); print('entrance', o.size)


if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if a != 'draft'] or ['small', 'medium', 'ace', 'entrance']:
        globals()[n]()
