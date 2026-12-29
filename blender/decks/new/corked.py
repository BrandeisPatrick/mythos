"""Stills for the deck idea "corked": a disaster shut in glass. Dark glass, black wax, a poison-green storm inside.
  /opt/blender-venv/bin/python blender/decks/new/corked.py small medium ace [draft]     -> corked_<name>.webp beside this file (draft: build/new)"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
from cake import *                                                         # noqa: E402  the shapes only: tube, lathe, loft, skull, fangs, drape
import bmesh                                                               # noqa: E402  (exists only after bpy)

ROOT_ = os.path.join(HERE, '..', '..', '..')
DRAFT = 'draft' in sys.argv
G, HOT = '#1fe05a', '#c8ffb0'
V3 = Vector


# ------------------------------------------------------------------ materials
def mat(name='m'):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes.new, m.node_tree.links.new


def pbr(color, rough=.4, metal=0., coat=0., glow=None, power=1., bump=0., scale=8., vary=0.):
    m, nt, N, L = mat(); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value, p.inputs['Coat Weight'].default_value = (*rgb(color)[:3], 1), rough, metal, coat
    if glow: p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (*rgb(glow)[:3], 1), power
    if bump or vary:
        c, n = N('ShaderNodeTexCoord'), N('ShaderNodeTexNoise'); L(c.outputs['Object'], n.inputs['Vector']); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, 8
        if bump: b = N('ShaderNodeBump'); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = bump, .03; L(n.outputs['Fac'], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
        if vary: r = N('ShaderNodeMapRange'); r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = max(rough - vary, .03), rough + vary; L(n.outputs['Fac'], r.inputs[0]); L(r.outputs[0], p.inputs['Roughness'])
    return m


def glass(color='#8fd0a4', rough=.02, bump=.05):
    """Old bottle glass: tinted at every wall, a little wavy."""
    m = pbr(color, rough, bump=bump, scale=2.2); p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Transmission Weight'].default_value, p.inputs['IOR'].default_value = 1, 1.46
    return m


def shine(color, power):
    m, nt, N, L = mat(); nt.nodes.clear(); o, e = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'); e.inputs[0].default_value, e.inputs[1].default_value = (*rgb(color)[:3], 1), power; L(e.outputs[0], o.inputs[0])
    return m


def storm(density=9., power=5., scale=1.6, twist=2.4, axis='z', at=(0, 0, 0), seed=0., thin=.44):
    """Weather in a bottle: dark cloud wound round an axis, green fire where it is torn open."""
    m, nt, N, L = mat('storm'); nt.nodes.clear(); o, v = N('ShaderNodeOutputMaterial'), N('ShaderNodeVolumePrincipled'); L(v.outputs[0], o.inputs['Volume'])
    g, s, r = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'), N('ShaderNodeVectorRotate'); s.operation = 'SUBTRACT'; s.inputs[1].default_value = at; L(g.outputs['Position'], s.inputs[0]); L(s.outputs[0], r.inputs['Vector'])
    r.rotation_type = {'x': 'X_AXIS', 'y': 'Y_AXIS', 'z': 'Z_AXIS'}[axis]
    x, a = N('ShaderNodeVectorMath'), N('ShaderNodeMath'); x.operation = 'LENGTH'; L(s.outputs[0], x.inputs[0]); a.operation = 'MULTIPLY'; a.inputs[1].default_value = twist * 2.2; L(x.outputs['Value'], a.inputs[0]); L(a.outputs[0], r.inputs['Angle'])
    q = N('ShaderNodeMapping'); q.inputs['Location'].default_value = (seed, seed * .7, 0); q.inputs['Scale'].default_value = tuple(.55 if k == axis else 1. for k in 'xyz') ; L(r.outputs[0], q.inputs[0])
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Distortion'].default_value = scale * 1.6, 7, .9; L(q.outputs[0], n.inputs['Vector'])
    d, e = N('ShaderNodeMapRange'), N('ShaderNodeMapRange')
    for k, a0, a1, b0, b1 in ((d, thin, thin + .22, .15, density), (e, thin + .10, thin - .14, 0., power)):
        k.interpolation_type = 'SMOOTHSTEP'; k.inputs['From Min'].default_value, k.inputs['From Max'].default_value, k.inputs['To Min'].default_value, k.inputs['To Max'].default_value = a0, a1, b0, b1; L(n.outputs['Fac'], k.inputs[0])
    L(d.outputs[0], v.inputs['Density']); L(e.outputs[0], v.inputs['Emission Strength']); v.inputs['Color'].default_value, v.inputs['Emission Color'].default_value = (*rgb('#0e3a24')[:3], 1), (*rgb(G)[:3], 1)
    return m


# ------------------------------------------------------------------ things
def put(g, m, smooth=True, sharp=40):
    me = bpy.data.meshes.new('g'); me.from_pydata([tuple(v) for v in g.v], [], [tuple(f) for f in g.f]); me.materials.append(m)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.update()
    if smooth and sharp: me.set_sharp_from_angle(angle=math.radians(sharp))
    o = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(o); return o


def out_(g):
    """Faces outwards."""
    bm = bmesh.new(); me = bpy.data.meshes.new('t'); me.from_pydata([tuple(v) for v in g.v], [], [tuple(f) for f in g.f]); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    q = Geo(np.array([tuple(v.co) for v in me.vertices]), [tuple(p.vertices) for p in me.polygons]); bpy.data.meshes.remove(me); return q


def vessel(path, r, wall, m, fill=None, sides=64, res=10):
    """A blown body along a path: two skins of glass, and what is shut in between."""
    r = np.asarray(r, float); a = out_(tube(path, r, sides, res)); b = out_(tube(path, np.maximum(r - wall, .004), sides, res)); b.f = [f[::-1] for f in b.f]
    put(a + b, m, sharp=None)
    if fill: put(out_(tube(path, np.maximum(r - wall - .012, .003), sides, res)), fill, sharp=None)


def bolt(a, b, r=.012, rough=.16, seed=1, power=60, forks=3, n=13, color='#d8ffd0'):
    q = np.random.RandomState(seed); a, b = np.array(a, float), np.array(b, float); L_ = np.linalg.norm(b - a); P = [a + (b - a) * k / n + (q.normal(0, rough * L_ / 4, 3) * (1, .6, 1) if 0 < k < n else 0) for k in range(n + 1)]
    put(tube(P, [r * (1 - .75 * k / n) for k in range(n + 1)], 6, 1), shine(color, power))
    for _ in range(forks): k = q.randint(1, n - 3); d = (b - a) / L_ + q.normal(0, .7, 3); bolt(P[k], P[k] + d * L_ * q.uniform(.15, .35), r * .55, rough * 1.4, q.randint(1 << 30), power * .7, 0, 7, color)


def shard(w, h, t, seed=0, tip=.0):
    """A splinter of glass: a crooked long polygon with ground edges, foot at 0, point along +z."""
    q = np.random.RandomState(seed); o = [(-w * q.uniform(.25, .5), 0), (w * q.uniform(.25, .5), 0), (w * q.uniform(.42, .55), h * q.uniform(.25, .45)), (w * q.uniform(.12, .30), h * q.uniform(.68, .8)), (w * tip, h), (-w * q.uniform(.12, .32), h * q.uniform(.6, .75)), (-w * q.uniform(.42, .55), h * q.uniform(.2, .42))]
    return extrude(o, t, t * .3)


def wax(at, axis, r, h, drops, seed=2, face=(0, -1, 0)):
    """Black sealing wax over cork and lip, run down in long drops."""
    m = pbr('#0b0a0c', .30, coat=.7, bump=.10, scale=5)
    g = drape([(0, h), (r * .7, h), (r * .98, h * .93), (r * 1.05, h * .72), (r * 1.02, h * .3), (r * 1.0, 0), (r * .98, -h), (r * .98, -h * 3)], drips(7, r + h * .62, drops, .22, seed), 96, 16, r * .16)
    b = out_(lathe([(0, -.02), (r * .97, -.02), (r * 1.0, h * .5), (r * .95, h * .92), (0, h * .97)], 48, 2)); put(b.aim(at, axis, face), m, sharp=None)
    o = put(g.aim(at, axis, face), m, sharp=None); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = -r * .10
    return m


# ------------------------------------------------------------------ the studio
def studio(eye, look, lens=50):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes.new, nt.links.new
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); t, s, r = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'); L(t.outputs['Generated'], s.inputs[0]); L(s.outputs['Z'], r.inputs[0]); L(r.outputs[0], bg.inputs['Color'])
    e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .0, (*rgb('#0a1512')[:3], 1), .9, (*rgb('#8fa8a4')[:3], 1); bg.inputs['Strength'].default_value = .20
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; o.location = eye; o.rotation_euler = (V3(look) - V3(eye)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens
    return o


def light(at, to, size, power, color='#ffffff', tall=None):
    d = bpy.data.lights.new('a', 'AREA'); d.energy, d.size, d.color = power, size, rgb(color)[:3]
    if tall: d.shape, d.size_y = 'RECTANGLE', tall
    o = bpy.data.objects.new('a', d); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = (V3(to) - V3(at)).to_track_quat('-Z', 'Y').to_euler(); return o


def lights(c=(0, 0, 0), s=1.):
    p = lambda *q: tuple(np.array(c) + np.array(q) * s); k = s * s
    light(p(-3.2, -4, 3.6), c, 1.6 * s, 430 * k, '#fff2e0', 2.6 * s).visible_glossy = False; light(p(-2.6, -3.4, 3.4), c, .35 * s, 60 * k, '#ffffff', 2.4 * s); light(p(4.2, .5, 2.4), c, .7 * s, 420 * k, '#d8fff0', 4 * s); light(p(-4.2, 1.8, .8), c, .6 * s, 260 * k, '#a8ffd0', 4 * s); light(p(.6, 4.0, 3.8), c, 2.4 * s, 360 * k, '#e8fff0'); light(p(2.6, -4.2, -1.4), c, 2 * s, 60 * k, '#8fe0b0')


def shoot(name, spp=220, deck='corked', wide=None):
    """wide = (w, h): a whole picture with its ground, nothing cut away."""
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.device, cy.samples, cy.use_denoising, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', 40 if DRAFT else spp, True, True, .02
    cy.max_bounces, cy.transmission_bounces, cy.transparent_max_bounces, cy.volume_bounces, cy.glossy_bounces, cy.caustics_refractive, cy.caustics_reflective = 18, 16, 16, 0, 6, False, False; cy.sample_clamp_indirect = 8
    try: cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    r.film_transparent = not wide; r.resolution_x, r.resolution_y = [q // (2 if DRAFT else 1) for q in wide] if wide else (520, 520) if DRAFT else (1200, 1200); sc.view_settings.view_transform = 'Standard'
    r.image_settings.file_format, r.image_settings.color_depth, r.image_settings.color_mode = 'OPEN_EXR', '16', 'RGBA'; tmp = f'/tmp/{deck}_{name}.exr'; r.filepath = tmp; bpy.ops.render.render(write_still=True)
    from PIL import Image, ImageFilter
    im = bpy.data.images.load(tmp); W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)[::-1]; os.remove(tmp); al = np.clip(a[..., 3], 0, 1); c = np.maximum(a[..., :3], 0)
    q = 4; hot = np.minimum(np.maximum(c - 1.0, 0), 6)[:H // q * q, :W // q * q].reshape(H // q, q, W // q, q, 3).mean((1, 3)); bl = 0
    for s, k in ((W / 90, .5), (W / 30, .35)):
        x = hot
        n = int(s / q * 3) + 1; kk = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * (s / q) ** 2)); kk /= kk.sum()
        for ax in (0, 1): x = np.apply_along_axis(lambda v: np.convolve(np.pad(v, n), kk, 'valid'), ax, x)
        bl = bl + x * k
    bl = np.stack([np.asarray(Image.fromarray(bl[..., i].astype(np.float32)).resize((W, H), Image.BICUBIC)) for i in range(3)], 2); c = c + np.maximum(bl, 0) * .34
    c = (c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14); c = np.clip(c, 0, 1) ** (1 / 2.2); g_ = c.mean(2, keepdims=True); c = np.clip(g_ + (c - g_) * 1.12, 0, 1)
    if wide: p = os.path.join(ROOT_, 'build', 'new') if DRAFT else HERE; Image.fromarray((c * 255 + .5).astype(np.uint8)).save(os.path.join(p, f'{deck}_{name}.png' if DRAFT else f'{deck}_{name}.webp'), **({} if DRAFT else dict(quality=90, method=6))); print(name, (W, H)); return
    ga = np.clip(bl.max(2) * .7, 0, .6) * (1 - al); A = al + ga                                                                 # the glow stands on clear ground too
    rgb8 = Image.fromarray((np.dstack([c, A]) * 255 + .5).astype(np.uint8), 'RGBA'); m_ = Image.fromarray((al * 255).astype(np.uint8)); k = max(3, W // 240) | 1
    line = m_.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(W / 1400)); base = Image.new('RGBA', (W, H), (6, 16, 12, 0)); base.putalpha(line); base = Image.alpha_composite(base, rgb8)
    b = base.getchannel('A').point(lambda v: 255 if v > 14 else 0).getbbox(); print(name, 'box', b, (W, H)); base = base.crop(b); k = (450 if DRAFT else 900) / max(base.size); base = base.resize((round(base.width * k), round(base.height * k)), Image.LANCZOS)
    p = os.path.join(ROOT_, 'build', 'new') if DRAFT else HERE; os.makedirs(p, exist_ok=True); base.save(os.path.join(p, f'{deck}_{name}.webp'), quality=90, method=6); print(name, base.size)


# ------------------------------------------------------------------ small: a retort that strikes like a sting
def small():
    studio((.35, -7.4, .1), (.42, 0, .12), 52); lights((.3, 0, 0), 1.1)
    P = [(-1.10, 0, -.68), (-1.00, 0, -.48), (-.80, 0, -.10), (-.58, 0, .28), (-.22, 0, .74), (.32, 0, 1.06), (.92, 0, 1.02), (1.42, 0, .66), (1.76, 0, .12), (1.93, 0, -.46), (1.96, 0, -.98)]
    R = [.06, .40, .66, .50, .27, .205, .175, .140, .100, .062, .022]
    vessel(P, R, .045, glass('#7fc096'), storm(22, 3.0, 1.9, 2.4, 'y', (-.80, 0, -.10), 0., .47))
    for a, b, s in (((-1.25, -.05, -.3), (-.35, -.1, .35), 3), ((-.9, -.2, .35), (-.55, -.2, -.45), 8), ((-.3, -.05, .62), (.75, -.05, 1.05), 5), ((.9, 0, 1.02), (1.72, 0, .2), 11)): bolt(a, b, .009, .13, s, 12, 3)
    # the stopper on the shoulder, sealed
    ax = np.array((-.62, -.10, .78)); ax /= np.linalg.norm(ax); s = np.array((-.80, 0, -.10)) + ax * .58
    put(out_(lathe([(.0, 0), (.20, 0), (.165, .10), (.16, .24), (.215, .27), (.215, .34), (0, .34)], 48, 3)).aim(s, ax, (0, -1, 0)), glass('#6fb88a')); wax(s + ax * .27, ax, .215, .24, (.05, .50), 4)
    # iron rings where the neck bends
    iron = pbr('#15171a', .38, .9, vary=.15, bump=.2, scale=14)
    for i, r in ((4, .30), (7, .165)):
        d = np.array(P[i + 1]) - np.array(P[i - 1]); d /= np.linalg.norm(d); put(ring(r, .03, 48, 10).scale(1, 1, 1.6).aim(P[i], d, (0, -1, 0)), iron)
    # the acid it throws: a sickle of green, and drops
    acid = pbr('#0fae44', .04, coat=1, glow='#0fc046', power=.42); q = np.array([(1.96, 0, -.96), (1.93, -.05, -1.22), (1.74, -.12, -1.46), (1.36, -.2, -1.62), (.86, -.25, -1.62), (.36, -.25, -1.46)]); put(tube(q, [.026, .062, .105, .100, .060, 0], 24, 10, up=(0, 1, 0)), acid, sharp=None)
    g = np.random.RandomState(5)
    for k in range(17): t = g.uniform(.2, 1.15); i = min(int(t * 5), 4); p = q[i] + (q[i + 1] - q[i]) * (t * 5 - i) + g.normal(0, (.10, .08, .12)) - (0, 0, .10); put(ball(g.uniform(.018, .055), 16, 10).move(*p), acid, sharp=None)
    shoot('small')


# ------------------------------------------------------------------ medium: the bottle is the warship
def sail(y, z0, z1, w0, w1, x0, x1, bulge, seed):
    """A black sail full of storm: w0, x0 at its foot, w1, x1 at the yard; its foot is in rags."""
    q = np.random.RandomState(seed); n, k = 33, 12; rag = np.interp(np.arange(n), np.arange(0, n, 2), q.uniform(-.02, .20, 17)); rows = []
    for i in range(k + 1):
        v = i / k; u = np.linspace(-1, 1, n); w = w0 * (1 - v) + w1 * v; z = z0 * (1 - v) + z1 * v - rag * (1 - v) ** 3 * (z1 - z0) + .06 * (z1 - z0) * (u * u) * (1 - v) * -1
        rows.append(np.column_stack([x0 * (1 - v) + x1 * v + bulge * np.sin(math.pi * (.12 + .80 * (1 - v))) * (1 - .55 * u * u) + .015 * np.sin(u * 14 + v * 5), y + u * w, z]))
    return loft(rows, thick=.012, sharp=180)


def medium():
    studio((5.6, -7.6, 1.9), (.30, -.25, .62), 50); lights((.1, 0, .6), 1.35)
    P = [(-1.86, 0, 0), (-1.80, 0, 0), (-1.55, 0, 0), (-.6, 0, 0), (.45, 0, 0), (.98, 0, 0), (1.34, 0, 0), (1.75, 0, 0), (2.16, 0, 0)]; R = [.30, .50, .665, .70, .665, .50, .25, .175, .165]
    vessel(P, R, .045, glass('#b4dcc2'))
    # the sea that is shut in: a storm wave, lit from within
    X, Y = np.linspace(-1.70, 1.15, 90), np.linspace(-1, 1, 30); rr = np.interp(X, [p[0] for p in P], R) - .07; q = np.random.RandomState(1)
    H = lambda x, y: -.26 + .075 * np.sin(x * 6 + y * 3) + .05 * np.sin(x * 11 - y * 7 + 1) + .03 * np.sin(y * 16 + x * 5)
    rows = []
    for x, r in zip(X, rr):
        h = H(x, Y * r); half = np.sqrt(np.maximum(r * r - h * h, 1e-4)); rows.append(np.column_stack([np.full(30, x), Y * half * .985, H(x, Y * half)]))
    top = loft(rows, sharp=180); low = [np.column_stack([np.full(30, x), Y * np.sqrt(max(r * r - .26 ** 2, 1e-4)) * .985, -np.sqrt(np.maximum(r * r - (Y * np.sqrt(max(r * r - .26 ** 2, 1e-4))) ** 2, 0))]) for x, r in zip(X, rr)]
    put(out_(top + loft(low, sharp=180)), pbr('#064a22', .06, coat=1, glow='#0ca03c', power=.45, bump=.5, scale=9), sharp=None)
    # the ship: black timber, a lantern in every port
    timber = pbr('#3a2a20', .55, bump=.5, scale=18, vary=.15); iron = pbr('#15171a', .36, .9, vary=.15, bump=.2, scale=14)
    hull = skull([(-1.22, .20, .50, .10, -.30, 9, 2.0), (-.95, .29, .40, .08, -.38, 10, 1.9), (-.4, .34, .18, .04, -.42, 12, 1.8), (.25, .31, .15, .04, -.40, 12, 1.7), (.70, .18, .24, .08, -.32, 10, 1.6), (.98, .03, .36, .20, -.05, 4, 1.4)], 40, 5).rot(0, 0, -90)
    put(hull, timber); lit = shine('#4cf080', 3)
    for x in np.linspace(-.95, .63, 5):
        for sd in (-1, 1):
            put(block((.13, .03, .11), bevel=.01).move(x, sd * (.345 if abs(x) < .5 else .315), .0), lit)
            bar = lathe([(0, 0), (.062, 0), (.070, .03), (.060, .10), (.054, .40), (.050, .60), (.066, .64), (.070, .70), (.040, .705), (.036, .62), (0, .60)], 24); d = np.array((.10, sd * 1.0, .06)); d /= np.linalg.norm(d); a = np.array((x, sd * .30, -.01)); put(bar.scale(1.30, 1.30, 1.62).aim(a, d, (0, 0, 1)), iron)
            if abs(x) < .95 or 1: rg = np.interp(x, [p[0] for p in P], R); put(ring(.095, .026, 24, 8).aim(a + d * (rg - .30) * 1.0, d, (0, 0, 1)), pbr('#0b0a0c', .3, coat=.7))
            if sd < 0 and round((x + .95) / .395) in (1, 3, 4):                # the broadside: three have just fired
                m = a + d * 1.13; g = np.random.RandomState(int(x * 100) + 200); big = (1.0, .72, 1.12, .8, 1.0)[int(round((x + .95) / .395))]
                for j in range(12): e = d + g.normal(0, .26, 3) * (j > 0); L_ = big * (1.05 if j == 0 else g.uniform(.30, .62)); put(tube([m, m + e * L_ * .22, m + e * L_ * .55, m + e * L_], [.035, .075 if j == 0 else .040, .040 if j == 0 else .020, 0], 10, 5), shine('#90ffa8' if j == 0 else ('#18d050', '#0c9038')[j % 2], 1.7 if j == 0 else 1.1))
                l_ = bpy.data.lights.new('p', 'POINT'); l_.energy, l_.color, l_.shadow_soft_size = 6 * big, rgb('#4cff80')[:3], .1; o = bpy.data.objects.new('p', l_); bpy.context.scene.collection.objects.link(o); o.location = m + d * .2; o.visible_camera = o.visible_glossy = o.visible_transmission = False
    for x in (-1.0, -.1, .75): l_ = bpy.data.lights.new('p', 'POINT'); l_.energy, l_.color, l_.shadow_soft_size = 7, rgb('#9affb0')[:3], .15; o = bpy.data.objects.new('p', l_); bpy.context.scene.collection.objects.link(o); o.location = (x, -.50, .30); o.visible_camera = o.visible_glossy = o.visible_transmission = False
    # three masts have gone through the glass; the wind in the sails is its own
    m, nt, N, L = mat('sail'); p_ = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); p_.inputs['Base Color'].default_value, p_.inputs['Roughness'].default_value = (*rgb('#17211c')[:3], 1), .85
    c, n, r_, g_ = N('ShaderNodeNewGeometry'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'), N('ShaderNodeSeparateXYZ'); L(c.outputs['Position'], n.inputs['Vector']); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Distortion'].default_value = 2.2, 8, 1.2; L(n.outputs['Fac'], r_.inputs[0]); r_.inputs['From Min'].default_value, r_.inputs['From Max'].default_value, r_.inputs['To Max'].default_value = .54, .86, .75
    L(r_.outputs[0], p_.inputs['Emission Strength']); p_.inputs['Emission Color'].default_value = (*rgb('#12b848')[:3], 1)
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .35, .03; L(n.outputs['Fac'], bp.inputs['Height']); L(bp.outputs[0], p_.inputs['Normal'])
    tips = []
    for x, h, w, se in ((-.92, 2.02, .72, 3), (-.18, 2.62, .92, 5), (.50, 2.06, .70, 8)):
        rk = -.22; f = lambda z: x + rk * z; put(tube([(f(-.1), 0, -.1), (f(h * .5), 0, h * .5), (f(h), 0, h)], [.052, .042, .014], 14, 4), timber); tips.append((f(h), 0, h)); rg = np.interp(x, [p[0] for p in P], R)
        put(ring(.085, .040, 28, 8).move(f(rg), 0, rg - .005), pbr('#0b0a0c', .3, coat=.7))
        z = [rg + .13, rg + (h - rg) * .52, rg + (h - rg) * .56, h * .955]
        for a, b, w0, w1, bu in ((z[0], z[1], w, w * .82, .34), (z[2], z[3], w * .74, w * .46, .24)):
            put(sail(0, a, b, w0, w1, f(a) + .03, f(b) + .03, bu, se), m, sharp=None); put(tube([(f(b) + .02, -w1 * 1.10, b - .02), (f(b) + .03, 0, b + .01), (f(b) + .02, w1 * 1.10, b - .02)], [.010, .024, .010], 10, 4), timber); se += 1
    rope_ = pbr('#0d0f0e', .8)
    for a, b in ((tips[2], (2.12, 0, .16)), (tips[1], (tips[2][0], 0, tips[2][2])), (tips[0], (tips[1][0] + .1, 0, 2.2)), (tips[0], (-1.72, 0, .55))): a, b = np.array(a), np.array(b); put(tube([a, (a + b) / 2 - (0, 0, .05), b], .007, 6, 6), rope_)
    for k, t in enumerate(tips): bolt(t, np.array(t) + ((-.42, .1, .30), (-.55, 0, .22), (.35, -.1, .32))[k], .011, .28, 30 + k, 9, 2, 8)
    # the neck: sealed, and through the wax a ram of iron
    put(ring(.185, .035, 40, 10).aim((2.10, 0, 0), (1, 0, 0), (0, 0, 1)), glass('#6fb88a')); wax((2.02, 0, 0), (1, 0, 0), .20, .22, (.05, .40), 5, (0, 0, 1))
    put(lathe([(0, 0), (.13, 0), (.14, .06), (.075, .12), (.055, .40), (0, 1.02)], 8, 1).aim((2.20, 0, 0), (1, 0, .03), (0, 0, 1)), iron, False)
    shoot('medium')


# ------------------------------------------------------------------ ace: it is out
def ace():
    studio((.4, -11.9, .7), (.10, 0, 1.36), 50); lights((0, 0, 1.4), 1.85)
    dark, clear = glass('#3f8a5c', .05), glass('#8fd0a4')
    pane = pbr('#1c5a38', .10, coat=.6, glow='#0c9a3c', power=.16, bump=.25, scale=3); pp = next(n for n in pane.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); pp.inputs['Transmission Weight'].default_value, pp.inputs['IOR'].default_value = .55, 1.46
    pale = pbr('#4fa878', .06, coat=.6, glow='#16c850', power=.42, bump=.25, scale=3); pp = next(n for n in pale.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); pp.inputs['Transmission Weight'].default_value, pp.inputs['IOR'].default_value = .65, 1.46
    cloud = storm(16, 4.2, 1.35, 1.1, 'z', (.1, 0, 0), 3., .47)
    # what is left of the bottle: heavy foot, torn rim
    n, A = 96, np.linspace(0, 2 * np.pi, 97)[:-1]; q = np.random.RandomState(7); H = np.interp(A, np.linspace(0, 2 * np.pi, 15), np.append(q.uniform(.0, 1.05, 14), 0)); H = H + .10 * np.abs(((A * 9 / np.pi) % 2) - 1); H[-1] = H[0]
    prof = [(.30, -1.70), (.80, -1.72), (.92, -1.60), (.95, -1.30), (.95, -.95)]; rows = [[(r * math.cos(a), r * math.sin(a), z) for a in A] for r, z in prof]; rows += [[(.95 * math.cos(a), .95 * math.sin(a), -.95 + h * t) for a, h in zip(A, H)] for t in (.4, .8, 1.)] + [[(.86 * math.cos(a), .86 * math.sin(a), -.95 + h * t) for a, h in zip(A, H)] for t in (.97, .5, 0)]
    rows += [[(r * math.cos(a), r * math.sin(a), z) for a in A] for r, z in ((.86, -1.3), (.80, -1.48), (.30, -1.42))]; v = np.array(rows).reshape(-1, 3); k = len(rows); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((k - 1) * n + j for j in range(n))]
    T = lambda g: g.rot(0, -9, 0).move(-.55, 0, 0); put(T(out_(Geo(v, f))), clear, sharp=35); put(T(lathe([(0, -1.40), (.78, -1.44), (.845, -1.2), (.845, -.98), (.5, -.90), (0, -.86)], 48, 2)), storm(18, 4, 1.6, 2.4, 'z', (-.4, 0, -1.), 1.))
    put(T(lathe([(.955, -1.36), (.985, -1.33), (.985, -1.20), (.955, -1.17)], 64)), pbr('#15171a', .36, .9, vary=.15, bump=.2, scale=14))
    # the body: storm, and the splinters it has taken along as scales
    W_ = [(-.42, 0, -1.25), (-.36, 0, -.65), (.02, .05, -.05), (.62, .15, .42), (.86, .18, 1.05), (.50, .10, 1.62), (-.10, -.05, 2.02), (-.52, -.25, 2.48), (-.48, -.52, 3.02), (-.72, -.80, 3.34)]; RR = [.62, .52, .45, .45, .47, .46, .38, .28, .225, .20]
    put(out_(tube(W_, RR, 36, 8)), cloud, sharp=None); C = spline(W_, 24); Cr = spline(np.array(RR)[:, None], 24)[:, 0]; S_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); at = lambda s: np.array([np.interp(s, S_, C[:, i]) for i in range(3)]); ra = lambda s: float(np.interp(s, S_, Cr))
    s, row, g = S_[-1] * .20, 0, np.random.RandomState(3)
    while s < S_[-1] * .985:
        r, c = ra(s), at(s); t = at(s + .02) - at(s - .02); t /= np.linalg.norm(t); a0 = np.cross(t, (0, 1, 0)); a0 /= np.linalg.norm(a0); b0 = np.cross(t, a0); m_ = 8; loose = max(0, .55 - (s / S_[-1])) * 1.5
        for j in range(m_):
            if g.uniform() < loose * .8: continue
            a = 2 * math.pi * (j + .5 * (row % 2)) / m_ + g.normal(0, .06); o = a0 * math.cos(a) + b0 * math.sin(a); d = -t + o * (.24 + loose * .5); h = r * g.uniform(1.15, 1.55); w = 2 * math.pi * r / m_ * 1.12
            put(shard(w, h, .035, g.randint(1 << 30), g.uniform(-.2, .2)).aim(c + o * (r * (1.0 + loose * .35)), d, o), dark if g.uniform() < .8 else clear, False)
        s += r * .62; row += 1
    for i in range(7): u = .10 + i * .125; bolt(at(S_[-1] * u) + g.normal(0, .12, 3) - (0, ra(S_[-1] * u), 0), at(S_[-1] * (u + .16)) + g.normal(0, .10, 3) - (0, ra(S_[-1] * (u + .16)), 0), .012, .22, 60 + i, 9, 3)
    # crest: the longest splinters stand along the back
    for u in np.linspace(.42, .93, 9): s = S_[-1] * u; r, c = ra(s), at(s); t = at(s + .02) - at(s - .02); t /= np.linalg.norm(t); o = np.cross((0, 1, 0), t); o = -o if o @ (c - np.array((-.2, 0, 1.2))) < 0 else o; o /= np.linalg.norm(o); put(shard(.20, .62 * (1 - abs(u - .7)), .04, int(u * 1000), -.1).aim(c + o * r * .8, o - t * .9, (0, -1, 0)), clear, False)
    # wings: nothing but broken glass, held together by lightning
    for sd, root, elb, tips in ((1, (.45, .22, 1.72), (1.35, .42, 2.75), [(1.75, .62, 4.35), (3.05, .75, 3.95), (3.65, .72, 2.85), (3.25, .60, 1.72), (2.25, .45, 1.02)]), (-1, (-.22, .20, 2.02), (-1.25, .50, 2.72), [(-1.95, .80, 4.25), (-3.05, .95, 3.62), (-3.42, .90, 2.45), (-2.85, .70, 1.35), (-1.85, .50, .82)])):
        root, elb, tp = np.array(root), np.array(elb), [np.array(t) for t in tips]; ends = tp + [np.array((.62 if sd > 0 else .12, .35, 1.05))]
        put(tube([root - (elb - root) * .15, root * .5 + elb * .5 + (0, .05, .10), elb], [.15, .105, .10], 8, 5), dark, False)
        for i in range(len(ends) - 1):
            a, b = ends[i] - elb, ends[i + 1] - elb; cut = [.13, .40, .68, 1.0]
            for c0, c1 in zip(cut[:-1], cut[1:]):
                for u0, u1 in (((0, 1),) if c0 < .2 else ((0, .5), (.5, 1))):
                    j = lambda: g.uniform(-.035, .035); pt = lambda c, u, dp=0: elb + (a * (1 - u) + b * u) * (c * (1 - dp * math.sin(math.pi * u)))
                    o = np.array([pt(c0 + j(), u0), pt(c0 + j(), u1), pt(c1 + j() * (c1 < 1), u1, .24 * (c1 == 1)), pt(c1 * (1.0 + j()), (u0 + u1) / 2 + j() * 3, .24 * (c1 == 1)), pt(c1 + j() * (c1 < 1), u0, .24 * (c1 == 1))]); m0 = o.mean(0); o = m0 + (o - m0) * .90
                    e1 = o[1] - o[0]; e1 /= np.linalg.norm(e1); nn = np.cross(e1, o[2] - o[0]); nn /= np.linalg.norm(nn); nn = nn if nn[1] < 0 else -nn; e2 = np.cross(nn, e1); p2 = np.column_stack([(o - m0) @ e1, (o - m0) @ e2]); q_ = extrude(p2, .045, .012); q_.v = m0 + q_.v[:, :1] * e1 + q_.v[:, 2:3] * e2 - q_.v[:, 1:2] * nn + nn * g.uniform(-.03, .03); put(out_(q_), pane if g.uniform() < .72 else pale, False)
        for i, t in enumerate(tp): bolt(elb, elb + (t - elb) * 1.04, .014, .06, 90 + i + 10 * sd, 7, 1, 12)
        bolt(root, elb, .016, .08, 77 + sd, 8, 1, 7)
        for c in (.40, .68):
            for i in range(len(ends) - 1): bolt(elb + (ends[i] - elb) * c, elb + (ends[i + 1] - elb) * c, .006, .06, int(c * 100) + i, 5, 0, 6)
    # the head: black glass, storm in the throat
    M = lambda g_, z=1.: g_.scale(1.02).rot(8, 0, 0).rot(0, 0, -52).move(-.74, -.86, 3.40); blk = pbr('#0a120e', .10, coat=1, bump=.12, scale=5, vary=.05)
    sk = skull([(.34, .17, .16, .02, -.10, 2, 2), (.14, .26, .26, .04, -.10, 2.2, 3), (-.10, .27, .28, .04, -.06, 2.4, 5), (-.38, .205, .20, .02, -.05, 2.6, 6), (-.70, .145, .125, .01, -.05, 2.6, 6), (-1.0, .11, .10, .01, -.05, 2.4, 6), (-1.18, .05, .05, .0, -.045, 2, 4)], 30, 4); jw = skull([(.16, .17, -.02, -.10, -.19, 5, 2), (-.05, .21, -.02, -.10, -.22, 6, 2.2), (-.36, .165, -.02, -.07, -.16, 6, 2.2), (-.68, .115, -.02, -.06, -.125, 6, 2.2), (-.96, .085, -.02, -.055, -.115, 5, 2), (-1.08, .04, -.02, -.05, -.09, 3, 2)], 26, 4)
    J = lambda g_: M(g_.rot(27, 0, 0).move(0, .02, -.06)); put(M(sk), blk, sharp=None); put(J(jw), blk, sharp=None)
    arch = lambda w, z: [(w * a, b, z) for a, b in ((1, .0), (.96, -.2), (.76, -.46), (.56, -.72), (.42, -.96), (.18, -1.10), (0, -1.13), (-.18, -1.10), (-.42, -.96), (-.56, -.72), (-.76, -.46), (-.96, -.2), (-1, 0))]; tooth = pbr('#d8f0dc', .12, coat=1)
    put(M(fangs(arch(.215, -.035), 17, lambda k: .10 + .11 * math.exp(-((abs(k - .5) - .14) / .05) ** 2), .055, True, (0, .18, 0))), tooth); put(J(fangs(arch(.175, -.035), 15, lambda k: .08 + .08 * math.exp(-((abs(k - .5) - .14) / .05) ** 2), .05, False, (0, .12, 0))), tooth)
    put(M(ball((.12, .34, .06), 20, 12).move(0, -.18, -.12)), shine(G, 1.6)); eye = shine('#eaffd8', 7)
    for sd in (1, -1):
        o = np.array([(-1, .1), (-.3, .45), (.5, .6), (1.1, .5), (.5, -.2), (-.2, -.4)]) * (.095, .045); put(M(plate(o * (1, 1), .02, .012, 2, 3).rot(0, -16, 0).aim((sd * .232, -.30, .115), (0, 0, 1), (sd * .86, -.48, .15)) if sd > 0 else plate(o * (-1, 1), .02, .012, 2, 3).rot(0, 16, 0).aim((sd * .232, -.30, .115), (0, 0, 1), (sd * .86, -.48, .15))), eye)
        put(M(tube([(sd * .07, -.62, .12), (sd * .17, -.36, .225), (sd * .25, -.06, .27), (sd * .38, .34, .36)], [(.02, .02), (.045, .04), (.055, .055), (0, 0)], 10, 5)), blk)
        for x, y, z, h, w, lx, seed in ((.12, .10, .22, 1.15, .20, .20, 1), (.21, .12, .10, .80, .17, .55, 2), (.22, .12, -.04, .55, .14, .85, 3)): put(M(shard(w, h, .05, seed + (sd > 0) * 7, -.1).aim((sd * x, y, z), (sd * lx, 1.0, .62 if seed == 1 else .28), (sd * .8, 0, .6))), clear, False)
    # splinters in the air, and the neck with its seal, which held for three hundred years
    for i in range(34): a = g.uniform(0, 2 * math.pi); d = np.array((math.cos(a) * g.uniform(1.0, 2.1) - .3, g.uniform(-.7, .5), g.uniform(-1.3, .9))); k_ = g.uniform(.07, .24); put(shard(k_ * .7, k_ * 1.6, .025, i + 400).rot(*g.uniform(0, 360, 3)).move(*d), clear if i % 2 else dark, False)
    ax = np.array((.55, -.28, .80)); ax /= np.linalg.norm(ax); b0 = np.array((1.75, -.45, -.95)); nk = [(.27, 0), (.225, .20), (.20, .50), (.20, .85), (.25, .88), (.25, .98), (.16, .98), (.155, .5), (.18, .2), (.22, .02)]; gk = lathe(nk, 60); ph = np.arctan2(gk.v[:, 1], gk.v[:, 0]); gk.v[:, 2] += (gk.v[:, 2] < .1) * (.12 * np.sin(ph * 5) + .08 * np.sin(ph * 9 + 1)); put(out_(gk).aim(b0, ax, (0, -1, 0)), clear, sharp=35); wax(b0 + ax * .90, ax, .25, .22, (.08, .50), 9)
    shoot('ace', 260)


if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if a != 'draft'] or ['small', 'medium', 'ace']:
        globals()[n]()
