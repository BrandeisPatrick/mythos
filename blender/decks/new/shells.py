"""Shells: an idea for a new deck, three stills. Empty sea shells that have grown into weapons; nobody lives inside, only the light of a sunset.
    /opt/blender-venv/bin/python blender/decks/new/shells.py [small medium ace] [w=900 spp=128 out=folder]   -> shells_small.webp, shells_medium.webp, shells_ace.webp
Everything is grown from formulas: a surface is a grid of points with a colour and a light of its own on every point. x right, y away, z up."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OPT = dict(w=900, spp=128, out=HERE)
TAU, A = 2 * math.pi, np.array
BLACK, PLUM, SMOKE, PEARL, APRICOT, SUN, HOT = '#07060a', '#1c1420', '#4a3440', '#ffe6d8', '#ffc4b0', '#ff5a1c', '#ffa23c'


def lin(c):
    v = A([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(v < .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def ramp(x, *stops):
    P = [p for p, _ in stops]; C = A([lin(c) for _, c in stops]); return np.stack([np.interp(x, P, C[:, i]) for i in range(3)], -1)


def mix(a, b, k):
    return a + (b - a) * np.asarray(k)[..., None]


def wave(x, y, seed=0):
    """Soft unevenness between -1 and 1."""
    g, s = np.random.RandomState(seed), 0
    for i in range(6):
        k = 1.7 ** i; s = s + np.sin(x * k * g.uniform(.6, 1.3) + y * k * g.uniform(-1, 1) + g.uniform(0, 9)) / 1.4 ** i
    return s / 2.6


# ------------------------------------------------------------------ matter
def nacre():
    if 'nacre' in bpy.data.materials: return bpy.data.materials['nacre']
    m = bpy.data.materials.new('nacre'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; p = nt.nodes['Principled BSDF']
    c, g, f, x, n, b = N('ShaderNodeAttribute'), N('ShaderNodeAttribute'), N('ShaderNodeLayerWeight'), N('ShaderNodeMix'), N('ShaderNodeTexNoise'), N('ShaderNodeBump')
    c.attribute_name, g.attribute_name = 'col', 'glow'; f.inputs[0].default_value = .32; x.data_type = 'RGBA'; x.inputs[7].default_value = (*lin('#c98a86'), 1); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = .55
    L(f.outputs['Fresnel'], k.inputs[0]); L(k.outputs[0], x.inputs[0]); L(c.outputs['Color'], x.inputs[6]); L(x.outputs[2], p.inputs['Base Color'])
    L(c.outputs['Color'], p.inputs['Emission Color']); L(g.outputs['Fac'], p.inputs['Emission Strength'])
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 34, 6; L(n.outputs[0], b.inputs['Height']); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .22, .012; L(b.outputs[0], p.inputs['Normal'])
    p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value, p.inputs['Coat Weight'].default_value, p.inputs['Coat Roughness'].default_value = .25, .30, .5, .14
    p.inputs['Thin Film Thickness'].default_value, p.inputs['Thin Film IOR'].default_value = 480, 1.5
    return m


def skin(P, col, glow=0.0, thick=0.0, close=False, M=None):
    """A grid of points (n, m, 3) as a smooth surface. col (n, m, 3) or a colour, glow (n, m) or a number, close: the second direction is a ring."""
    n, m = P.shape[:2]; V = P.reshape(-1, 3); j = np.arange(m if close else m - 1); i = np.arange(n - 1)[:, None]; q = (j + 1) % m
    F = np.stack([i * m + j, i * m + q, (i + 1) * m + q, (i + 1) * m + j], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('shell'); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F))
    C = np.ones((n * m, 4)); C[:, :3] = (np.broadcast_to(lin(col), (n, m, 3)) if isinstance(col, str) else col).reshape(-1, 3); a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', C.ravel())
    a = me.attributes.new('glow', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.broadcast_to(glow, (n, m)).astype(float).ravel())
    o = bpy.data.objects.new('shell', me); bpy.context.scene.collection.objects.link(o); me.materials.append(nacre())
    if thick: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness, s.offset, s.use_even_offset = thick, 0, False
    if M is not None: o.matrix_world = M
    return o


def pipe(path, r, col, glow=0.0, m=40, sec=None, M=None, thick=0.0):
    """A tube along points: r one radius per point; col, glow: per point (n, 3), (n,) or one value. sec(angle) -> factor of the radius."""
    P = np.asarray(path, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); r = np.broadcast_to(r, n)
    a = np.cross(T[0], (.13, .31, .94)); a /= np.linalg.norm(a); U = []
    for t in T: a = a - t * (a @ t); a /= np.linalg.norm(a); U.append(a)
    U = A(U); W = np.cross(T, U); th = np.arange(m) / m * TAU; k = np.ones(m) if sec is None else sec(th)
    Q = P[:, None] + (U[:, None] * np.cos(th)[None, :, None] + W[:, None] * np.sin(th)[None, :, None]) * (r[:, None] * k)[..., None]
    if not isinstance(col, str): col = np.broadcast_to(col[:, None], (n, m, 3))
    if np.ndim(glow): glow = np.broadcast_to(np.asarray(glow)[:, None], (n, m))
    return skin(Q, col, glow, thick, True, M)


def bow(a, b, c, n=60):
    a, b, c = (A(q, float) for q in (a, b, c)); t = np.linspace(0, 1, n)[:, None]; return a * (1 - t) ** 2 + 2 * b * t * (1 - t) + c * t * t


def spine(a, b, c, r, M=None, tip=PEARL, n=70):
    """A thorn that has grown ring by ring: black at the root, pearl at the point."""
    t = np.linspace(0, 1, n); return pipe(bow(a, b, c, n), r * (1 - t) ** .8 * (1 + .05 * np.sin(t * 60)) + .003, ramp(t, (0, BLACK), (.45, PLUM), (.72, '#a8685c'), (.9, APRICOT), (1, tip)), 0.0, 24, M=M)


def gun(root, d, side, L, r, bend=.18, light=3.0):
    """A hollow thorn, open at its end like a trumpet: the light of the chamber stands in it."""
    root, d, side = (A(q, float) for q in (root, d, side)); t = np.linspace(0, 1, 110); P = root + d * (t * L)[:, None] + side * (bend * L * t ** 2)[:, None]
    ring = np.abs(np.sin(t * 26)) ** 14 * (t < .7); R = r * (1.75 - 1.12 * smooth(t, -.25, .85) + .12 * np.exp(-((t - .74) / .022) ** 2) + .30 * smooth(t, .82, 1) ** 1.3) * (1 + .045 * ring)
    col = ramp(t, (0, BLACK), (.70, BLACK), (.725, APRICOT), (.755, APRICOT), (.78, BLACK), (.92, PLUM), (.965, APRICOT), (1, PEARL)); pipe(P, R, col, 0, 48)
    k = np.linspace(1, .45, 50); In = np.stack([np.interp(k, t, P[:, i]) for i in range(3)], 1); Ri = np.interp(k, t, R) * (.80 + .20 * smooth(k, .985, 1)); pipe(In, Ri, ramp(1 - k, (0, PEARL), (.02, APRICOT), (.06, SUN), (.3, HOT)), light * smooth(1 - k, .0, .05), 48)
    return P[-1]


# ------------------------------------------------------------------ light and camera
def studio():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes.new, nt.links.new
    b, t, s, r = nt.nodes['Background'], N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'); m = N('ShaderNodeMapRange'); m.inputs[1].default_value = -1; L(t.outputs['Generated'], s.inputs[0]); L(s.outputs['Z'], m.inputs[0]); L(m.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs[0]); e = r.color_ramp.elements
    for q, (p, c) in zip((e[0], e[1], e.new(.5), e.new(.56), e.new(.66)), ((0, '#1a1220'), (1, '#43405e'), (.47, '#6a3a3c'), (.54, '#ffb48c'), (.64, '#8a6278'))): q.position, q.color = p, (*lin(c), 1)
    b.inputs[1].default_value = .75


def lamp(at, to, color, power, size=1.5):
    d = bpy.data.lights.new('l', 'AREA'); d.size, d.energy, d.color = size, power, lin(color); o = bpy.data.objects.new('l', d); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return o


def glowlamp(at, color, power, size=.1):
    d = bpy.data.lights.new('p', 'POINT'); d.shadow_soft_size, d.energy, d.color = size, power, lin(color); o = bpy.data.objects.new('p', d); bpy.context.scene.collection.objects.link(o); o.location = at


def shoot(name, eye, look, lens=60):
    from PIL import Image, ImageFilter
    sc = bpy.context.scene; W = int(OPT['w']); S = int(W * 1.25); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = eye; o.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; sc.camera = o; bpy.context.view_layer.update(); I = np.array(o.matrix_world.inverted()); Q = []
    for q in sc.objects:                                            # the whole shell, with a small margin
        if q.type == 'MESH': v = np.empty(len(q.data.vertices) * 3); q.data.vertices.foreach_get('co', v); M = I @ np.array(q.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; Q.append(v[:, :2] / -v[:, 2:])
    Q = np.vstack(Q); lo, hi = Q.min(0), Q.max(0); k = (hi - lo).max() * 1.06; c.lens = c.sensor_width / k; c.shift_x, c.shift_y = (lo + hi) / 2 / k
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(OPT['spp']); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = S
    sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Very High Contrast'; sc.view_settings.exposure = .35; f = os.path.join(OPT['out'], name + '.png'); sc.render.filepath = f; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True)
    im = Image.open(f).convert('RGBA'); os.remove(f); box = im.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox(); print(name, 'fills', box, 'of', S)
    z = W / 900; q = int(14 * z); a = np.zeros((S + 2 * q, S + 2 * q, 4), np.uint8); a[q:-q, q:-q] = np.asarray(im); im = Image.fromarray(a); al = im.getchannel('A')
    edge = al.filter(ImageFilter.MaxFilter(int(3 * z) * 2 + 1)).filter(ImageFilter.GaussianBlur(.8 * z)); base = Image.new('RGBA', im.size, '#120a12'); base.putalpha(edge); base.alpha_composite(im); im = base.crop(base.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox()); im.thumbnail((W - 12, W - 12), Image.LANCZOS)
    out = Image.new('RGBA', (im.width + 12, im.height + 12)); out.paste(im, (6, 6)); out.save(os.path.join(OPT['out'], name + '.webp'), quality=92, method=6)


# ------------------------------------------------------------------ the three
def small():
    """A cone shell that shoots a harpoon."""
    n, m = 420, 420; s, f = np.linspace(0, 1, n)[:, None], np.linspace(0, 1, m)[None]; ph = f * (TAU - .30)                      # s: from the muzzle to the shoulder; ph: round the axis, with a long slit left open
    r0 = lambda s: .15 + .80 * s ** 1.15
    spir = np.sin(s * 150) ** 8 * .006 * (.3 + s); R = r0(s) * (.90 + .12 * f ** 1.6 + .10 * smooth(f, .93, 1)) + spir + .010 * wave(ph * 3, s * 30, 3) * s; x = -1.7 + 3.0 * s + .05 * np.sin(ph * 9) * s ** 8
    tri = np.abs(((ph * 9 / TAU + 2.2 * np.sin(s * 9) * .22) % 1) - .5) * 2; tent = smooth(tri * .55 + (s * 11 % 1) * .6 + .10 * wave(ph * 6, s * 20, 5), .74, .80)
    col = mix(mix(ramp(s + 0 * f, (0, '#3a2228'), (.12, PLUM), (.5, BLACK), (1, BLACK)), ramp(s + 0 * f, (0, APRICOT), (1, '#e59a86')), tent * .92), lin(PEARL), smooth(f, .955, .985))
    P = np.stack([x + 0 * ph, R * np.cos(ph - 2.95), R * np.sin(ph - 2.95)], -1); skin(P, col, .0, .014)
    # the spire: whorl on whorl, each with its crown of thorns
    t, a = np.linspace(0, 1, 900)[:, None], np.linspace(0, 1, 40)[None]; turns = 4.2; th = -2.95 + TAU * turns * t; k = np.exp(-1.02 * t * turns * .62); ro, ri = 1.02 * k, 1.02 * np.exp(-1.02 * (t * turns + 1) * .62)
    q = ro + (ri - ro) * a; hump = .10 * np.sin(math.pi * a) ** .7 * k; X = 1.27 + .62 * (1 - k ** .8) + hump + (.10 * a) * k - .10 * (1 - a) ** 6 * k
    skin(np.stack([X, q * np.cos(th), q * np.sin(th)], -1), mix(ramp(a + 0 * t, (0, SMOKE), (.2, BLACK), (.8, PLUM), (1, '#c07a6c')), lin(APRICOT), smooth(np.sin(th * 9 + a * 3), .86, .95) * .8))
    for i in range(26):
        tt = i / 9 / turns; g = -2.95 + TAU * i / 9 + .2; kk = math.exp(-1.02 * tt * turns * .62); c, e = math.cos(g), math.sin(g); b = 1.30 + .62 * (1 - kk ** .8); rr = 1.0 * kk; h = 1.15 * kk ** .8 * (1 + .12 * (-1) ** i)
        spine((b - .06, rr * .93 * c, rr * .93 * e), (b - .02 + .15 * h, (rr + .62 * h) * c, (rr + .62 * h) * e), (b + 1.05 * h, (rr + .74 * h) * c, (rr + .74 * h) * e), .14 * kk ** .8)
    # the light inside: seen in the long slit and in the muzzle
    s1 = np.linspace(.0, .985, 120)[:, None]; w1 = np.linspace(-.2, .85, 14)[None]; skin(np.stack([-1.7 + 3.0 * s1 + 0 * w1, r0(s1) * .84 * np.cos(w1 - 2.95 - .52), r0(s1) * .84 * np.sin(w1 - 2.95 - .52)], -1), ramp(s1 + 0 * w1, (0, HOT), (.4, SUN), (1, '#ff5a2a')), 1.3)
    u = np.linspace(0, 1, 50); pipe(np.stack([-1.74 + .5 * u, 0 * u, 0 * u], 1), np.interp(u, [0, .06, .2, 1], [.185, .160, .125, .15]), ramp(u, (0, PEARL), (.10, APRICOT), (.3, SUN), (1, HOT)), 1.6 * smooth(u, .04, .4), 40)
    # the harpoon and its cord
    u = np.linspace(0, 1, 160); pipe(np.stack([-1.3 - 1.65 * u, 0 * u, 0 * u], 1), .048 * (1 - .25 * u) * (1 + .10 * np.sin(u * 90) ** 8), ramp(u, (0, SUN), (.2, APRICOT), (.6, PEARL), (1, PEARL)), .15, 20)
    u = np.linspace(0, 1, 80); pipe(np.stack([-2.80 - 1.05 * u, 0 * u, 0 * u], 1), .135 * np.interp(u, [0, .12, .3, 1], [.35, .9, 1, .01]), ramp(u, (0, PLUM), (.35, BLACK), (.7, '#b87a6c'), (1, PEARL)), 0, 5)
    for j, (x0, L) in enumerate(((-3.10, .85), (-2.72, .62))):
        for i in range(3): g = TAU * i / 3 + .5 + j * .5; c, e = math.cos(g), math.sin(g); spine((x0 - .05, .02 * c, .02 * e), (x0 + .10 * L, .52 * L * c, .52 * L * e), (x0 + L, .60 * L * c, .60 * L * e), .078 - .012 * j)
    u = np.linspace(0, 1, 700); g = u * TAU * 3 + 1; w = .07 + .15 * np.sin(math.pi * u) ** 1.2; pipe(np.stack([-1.62 - 1.05 * u, w * np.cos(g), w * np.sin(g)], 1), .022, ramp(u, (0, HOT), (1, SUN)), .9, 12)
    glowlamp((-1.8, -.35, -.2), SUN, 14); T = Matrix.Rotation(math.radians(44), 4, 'Z') @ Matrix.Rotation(math.radians(-24), 4, 'Y')
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']: o.matrix_world = T @ o.matrix_world
    lamp((-3.5, -6, 5), (0, 0, 0), '#ffe2d0', 520, 2.2); lamp((3, 5, 4), (0, 0, 0), '#ff9a6a', 1100, 1.6); lamp((-5, 3, -1), (-1, 0, 0), '#b9a0ff', 200, 2); lamp((3, -5, -3), (.5, 0, 0), '#ffb79a', 120, 3)
    shoot('shells_small', (-1.6, -7.2, .9), (-.5, 0, .1), 72)


def valve(sg, K, M, seed):
    """One half of the clam. sg: which way its folds are shifted, so that the fangs of the two halves pass between each other."""
    n, m = 300, 900; s, a = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]; ang = a * 1.30; F = 4.5; w = np.cos(math.pi * F * a + (0 if sg > 0 else math.pi)); edge = 1 - .55 * np.abs(a) ** 3
    crest = np.clip(w, 0, 1); fang = crest * edge; reach = (1.72 + .10 * np.cos(ang)) * (1 - .16 * np.abs(a) ** 2.2); k = np.minimum(s / .60, 1); over = np.clip((s - .60) / .40, 0, 1)
    rad = reach * k + (.62 * over - .85 * over ** 2) * fang; z = -.82 * np.sin(math.pi * np.clip(k * .93, 0, 1) ** .72) ** .85 * (1 - .25 * np.abs(a) ** 2) - .02
    fold = .17 * w * k ** 1.6 * (1 - over * .3) * edge; scute = .035 * np.clip(1 - ((s * 13 + .25 * np.cos(math.pi * F * a)) % 1) * 1.7, 0, 1) * k * (.5 + .5 * crest) * (1 - over)
    z = z - fold - scute; up = over ** 1.15 * fang * 1.55; pinch = over ** 2.0 * .97                                               # the edge grows up into fangs: each is narrow where it ends
    mid = np.round((a * F - (0 if sg > 0 else 1)) / 2) * 2 + (0 if sg > 0 else 1); am = np.clip(mid / F, -1, 1); aa = a + (am - a) * pinch * (crest > 0); ang = aa * 1.30
    P = np.stack([rad * np.sin(ang) * 1.12 + 1.0 * a * (1 - k) ** 1.5, -rad * np.cos(ang), (z + up) * K], -1); grain = .5 + .5 * wave(a * 60, s * 14, seed)
    out = mix(ramp(k + 0 * a, (0, SMOKE), (.2, PLUM), (.6, BLACK), (1, BLACK)), lin('#8c5450'), np.clip(w, 0, 1) ** 6 * .45 * grain); out = mix(out, lin(APRICOT), smooth(((s * 13 + .25 * np.cos(math.pi * F * a)) % 1), .86, .99) * .35 * k)
    tip = ramp(over * np.maximum(fang, .15) + 0 * a, (0, BLACK), (.35, '#5a3438'), (.6, APRICOT), (1, PEARL)); out = mix(out, tip, smooth(over, .02, .2)); skin(P, out, 0, 0, M=M)
    dz = np.stack([-.03 * np.sin(ang), .03 * np.cos(ang), (.055 * (1 - over) + .014 + 0 * ang) * K], -1); inn = ramp(k + 0 * a, (0, HOT), (.18, SUN), (.42, '#a03418'), (.72, '#5c2420'), (.93, '#c98470'), (1, APRICOT)); inn = mix(inn, ramp(over + 0 * a, (0, APRICOT), (1, PEARL)), smooth(over, 0, .3)); band = .5 + .5 * np.sin(s * 70 + wave(a * 5, s * 3, 4))
    skin(P + dz, inn * (1 - .22 * band[..., None] * (1 - over)[..., None]), 1.0 * (1 - smooth(k, .05, .55)) + .02, 0, M=M)


def medium():
    """A giant clam as a bear trap, a pearl of sunset for bait."""
    T = Matrix.Rotation(math.radians(-24), 4, 'Z') @ Matrix.Rotation(math.radians(-4), 4, 'X')
    valve(1, 1, T, 1); valve(-1, -1, T @ Matrix.Translation((0, 0, .04)) @ Matrix.Rotation(math.radians(-58), 4, 'X'), 2)
    u, v = np.linspace(0, math.pi, 60)[:, None], np.linspace(0, TAU, 90)[None]; r = .36; c = T @ Vector((0, -.92, -.10)); B = np.stack([np.sin(u) * np.cos(v), np.sin(u) * np.sin(v), np.cos(u) + 0 * v], -1) * r; skin(B + A(c), ramp((np.cos(u) + 1) / 2 + 0 * v, (0, '#ff5a20'), (.5, SUN), (1, HOT)), 1.0)
    p = T @ Vector((0, -.95, .35)); glowlamp(p, SUN, 34, .25)
    x = np.linspace(-1, 1, 120); pipe(np.stack([1.05 * x, .04 + .10 * x ** 2, .05 + .10 * x ** 2], 1), .21 * (1 - .8 * np.abs(x) ** 1.6), HOT, .95, 40, M=T)      # the hinge
    lamp((-4, -6, 5), (0, 0, .4), '#ffe2d0', 560, 2.4); lamp((4, 4, 4), (0, 0, .4), '#ff9a6a', 900, 1.8); lamp((-5, 3, 2), (0, 0, .4), '#b9a0ff', 420, 2); lamp((2, -6, -2), (0, 0, -.2), '#ffb79a', 160, 3)
    shoot('shells_medium', (0, -12, 1.5), (0, 0, .35), 74)


def ace():
    """A nautilus: every chamber is a cannon."""
    W, end = 3.0, -96; b = math.log(W) / TAU; Rm = 2.0; TH = TAU * 2.9                                                              # th: angle back from the opening; the whorl grows threefold each turn
    Ro = lambda th: Rm * np.exp(-b * th); psi = lambda th: math.radians(end) + th
    at = lambda th, q, y: np.stack([q * np.cos(psi(th)), y + 0 * q, q * np.sin(psi(th))], -1)

    def whorl(th, f, k=1.0):
        """Point of the wall: f the angle in the section, 0 towards us, pi/2 outwards. k below 1: the inner face."""
        o, i = Ro(th), Ro(th) / W * .93; c, h = (o + i) / 2, (o - i) / 2; return at(th, c + h * k * np.sin(f), -h * .80 * k * np.cos(f))
    n, m = 1500, 260; th, g = np.linspace(TH, 0, n)[:, None], np.linspace(0, 1, m)[None]; cut = math.pi / 2 * smooth(th, 1.55, 2.05); f = cut + (TAU - 2 * cut) * g
    lip = 1 + .16 * np.exp(-th / .14); rib = .010 * np.sin(th * 46) ** 4 + .012 * wave(th * 14, f * 2, 2); P = whorl(th, f, lip + rib)
    stripe = smooth(np.sin(th * 11 + .7 * np.sin(f * 2) + .35 * wave(th * 9, f * 3, 6)), .30, .62) * smooth(np.sin(f), -.35, .35); col = mix(ramp(th / TAU + 0 * f, (0, PLUM), (.12, BLACK), (2.9, BLACK)), ramp(np.sin(f) + 0 * th, (-.3, '#7a4644'), (.6, '#d98c78'), (1, APRICOT)), stripe * .85)
    col = mix(col, lin(PEARL), smooth(-th, -.075, -.02)); near = np.minimum(f - cut, TAU - cut - f); col = mix(col, lin(PEARL), (1 - smooth(near, .02, .05)) * smooth(th, 1.6, 2.0)); skin(P, col)
    Q = whorl(th, f, .90 * lip); deep = smooth(th, .0, .62); inn = mix(ramp(deep + 0 * f, (0, PEARL), (.10, APRICOT), (.38, '#e8551e'), (1, HOT)), ramp(np.sin(f) + 0 * th, (-1, '#ff9a50'), (-.2, '#e8501c'), (.6, '#8a2410'), (1, '#5a160c')), smooth(th, 1.4, 2.0)); skin(Q, inn, np.where(th > 1.8, .45, 1.0 * smooth(th, .04, .6)) + 0 * f)
    # the rim of the cut, and the walls between the chambers
    for g_ in (0, 1): t1 = np.linspace(TH, 1.62, 900)[:, None]; c1 = math.pi / 2 * smooth(t1, 1.55, 2.05); ff = c1 + (TAU - 2 * c1) * g_; r = np.linspace(.90, 1.0, 5)[None]; skin(np.concatenate([whorl(t1, ff, q) for q in r[0]], 1), PEARL, .04)
    chambers = [1.72 + i * .385 for i in range(int((TH - 2.0) / .385))]
    for t0 in chambers:
        q, e = np.linspace(-1, 1, 50)[:, None], np.linspace(0, 1, 26)[None]; o, i = Ro(t0), Ro(t0) / W * .93; h = (o - i) / 2 * .91; c = (o + i) / 2; dish = .30 * (1 - q ** 2) * (1 - .4 * e ** 2); y = h * .80 * np.sqrt(np.clip(1 - q ** 2, 0, 1)) * e
        skin(at(t0 + dish, c + h * q, y), ramp(e + 0 * q, (0, PEARL), (.10, PEARL), (.3, '#e08a70'), (1, '#8a3420')), .05, .030 * h + .006)
    # one cannon for every chamber of the last whorl, all leaning the same way
    for i in range(11):
        t0 = 1.02 + i * .42; o = float(Ro(t0)); p = psi(t0); out, back = A((math.cos(p), 0, math.sin(p))), A((-math.sin(p), 0, math.cos(p))); d = out * .80 + back * .55 + A((0, -.62, 0)); d /= np.linalg.norm(d); gun(out * o * .93, d, back, o * 1.0, o * .118, .46, 1.7)
    c = at(np.zeros((1, 1)) + .5, np.full((1, 1), float(Ro(.5)) * .66), 0)[0, 0]; glowlamp(c, SUN, 40, .25); c = at(np.zeros((1, 1)) - .15, np.full((1, 1), Rm * .72), -.4)[0, 0]; glowlamp(c, SUN, 25, .2)
    T = Matrix.Rotation(math.radians(30), 4, 'Z')
    for o in [o for o in bpy.context.scene.objects if o.type in ('MESH', 'LIGHT')]: o.matrix_world = T @ o.matrix_world
    lamp((-5, -7, 6), (0, 0, .2), '#ffe2d0', 900, 2.6); lamp((5, 5, 5), (0, 0, .4), '#ff9a6a', 1500, 2); lamp((-6, 4, 3), (0, 0, .4), '#b9a0ff', 700, 2.4); lamp((3, -7, -3), (0, 0, -.4), '#ffb79a', 200, 3)
    shoot('shells_ace', (0, -15, .6), (0, 0, .25), 72)


if __name__ == '__main__':
    OPT.update(a.split('=', 1) for a in sys.argv[1:] if '=' in a); os.makedirs(OPT['out'], exist_ok=True)
    for k in [a for a in sys.argv[1:] if '=' not in a] or ['small', 'medium', 'ace']: studio(); globals()[k]()
