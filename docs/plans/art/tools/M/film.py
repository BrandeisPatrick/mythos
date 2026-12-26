"""Film stills of our monsters: a real place built of a few big shapes, one light with a reason, a pose out of the attack, seen from a daring place.
  /opt/blender-venv/bin/python build/art/work_M/film.py <picture> [w=960] [spp=72] [out=folder] [any setting of shots.json as a.b.c=value]   -> build/art/work_M/<out>/<picture>.png
  thumbnail: w=240 spp=14 out=thumb.   Everything that makes a picture stands in shots.json; places.py builds the places; sky.py paints the far skies.

A shot is directed on the picture itself: every lamp, stone and cloud is placed by (u, v, d): u from the left edge (0) to the right (1), v from the top (0) to the bottom (1), d how far away, 1 = as far as the monster.
hero:  slug clip t face (0 looks at us, 90 to the right) tilt [forward, sideways] fit (length of its longest side in this small world) glow wear dark
cam:   el (where the eye stands: -20 from below, 30 from above) lens roll fill (how much of the height it takes, by='w': of the width) pin (a bone) at [u, v] (where that bone, or the middle, stands) f (4 soft front and back, 16 sharp) sharp (bone in focus)
place: name and its own settings.  sky: style, sun [u, v], and every number of sky.STYLE
light: list of [kind, [u, v, d], colour, stops, size] and optional target [u, v, d]; stops: strength at the target, 1 = normal
grade: look of the developed picture."""
import sys, os, math, json, time
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE_, '..', '..', '..', 'blender'), HERE_]
from art import *
from art import ROOT
from battle import setup, nodes as nodes_
import sky
from sky import Noise, lin, smooth

MON = {q['slug']: q for q in json.load(open(os.path.join(ROOT, 'assets/monsters/index.json')))}
LOOK = dict(exposure=1.0, bloom=.10, wide=.05, contrast=1.10, sat=1.04, shadow='#1c2a3c', light='#fff0dc', tone=.30, black=.012, vignette=.34, clear=.30, sharp=.45, grain=.008, rich=.55)


# ------------------------------------------------------------------ the monster
class Hex(tuple):
    """A colour that the kit's tint() takes for one: it asks for h[1:3], h[3:5], h[5:7]."""
    def __new__(c, h): return super().__new__(c, h)
    def __getitem__(s, k): return ''.join(tuple.__getitem__(s, k)) if isinstance(k, slice) else tuple.__getitem__(s, k)


def points(h, step=5):
    dg, l = bpy.context.evaluated_depsgraph_get(), []
    for o in h['body']:
        e = o.evaluated_get(dg); co = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', co); l.append(co.reshape(-1, 3)[::step] @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation))
    return np.concatenate(l)


BIG = os.path.join(HERE_, 'big')


def whole(slug, clip, t, face=0, size=1.0, fx=False, glow=.8, wear=1.0, dark=1.0, ghost=None, soft_=1):
    """The monster as its maker built it, before it was made light for the game: every surface, 4096 px of paint, edges rounded (build_big.sh writes it)."""
    from battle import soften, lit
    with bpy.data.libraries.load(os.path.join(BIG, slug + '.blend')) as (src, dst): dst.objects, dst.actions = src.objects, src.actions
    root = link(bpy.data.objects.new(slug, None)); acts = {a.name.split('.')[0].split('_')[0]: a for a in dst.actions if a}; body, fxs, rig = [], [], None
    for o in dst.objects:
        if o.type not in ('MESH', 'ARMATURE'): continue
        link(o)
        if o.parent is None: o.parent = root
        if o.type == 'ARMATURE': rig = o
        elif '_fx' in o.name: fxs.append(o); o.visible_shadow = False; o.hide_render = not fx
        else: body.append(o)
    ad = rig.animation_data; ad.action = None
    for k in list(ad.nla_tracks): ad.nla_tracks.remove(k)
    a = acts[clip]; st = ad.nla_tracks.new().strips.new('pose', 0, a); f = a.frame_range[0] + t * 30; st.action_frame_start, st.action_frame_end, st.extrapolation = f, f + 1, 'HOLD'
    for o in body:
        if soft_: soften(o, soft_)
    for m in {q.material for o in body + fxs for q in o.material_slots if q.material}:
        lit(m); nt = m.node_tree; k = m.name.split(':')[0].split('|')[0].split('.')[0]; p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED' and any(l.to_node.type in ('OUTPUT_MATERIAL', 'MIX_SHADER', 'ADD_SHADER') for l in n.outputs[0].links)), None)
        if k == 'glow':
            for n in nt.nodes:
                if n.type == 'EMISSION': n.inputs['Strength'].default_value = glow
        for n in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED' and n != p]: nt.nodes.remove(n)
        if p: tint(m, dark); (age(m, p, wear * size, k) if wear and k not in ('glow', 'gem', 'fx', 'hair') else None)
        m.cycles.emission_sampling = 'NONE'
    root.scale = (size,) * 3; root.rotation_euler = Euler((0, 0, math.radians(face))); bpy.context.view_layer.update(); return {'root': root, 'rig': rig, 'body': body, 'fx': fxs}


def actor(c, dist=None):
    """One monster from its settings; turned about its own middle, so that a tilt does not throw it out of the picture."""
    s = c.get('fit', 3.0) / max(MON[c['slug']]['size']) if 'size' not in c else c['size']; before = set(bpy.data.actions)
    make = whole if os.path.exists(os.path.join(BIG, c['slug'] + '.blend')) and c.get('whole', 1) else hero; h = make(c['slug'], c.get('clip', 'attack'), c.get('t', .5), face=c.get('face', 20), size=s, glow=c.get('glow', .8), wear=c.get('wear', .7), dark=1.0 if isinstance(c.get('dark'), str) else c.get('dark', 1.0), ghost=c.get('ghost'), fx=c.get('fx', False))
    r = h['root']; q = r.rotation_euler.to_matrix(); t = c.get('tilt', (0, 0)); r.rotation_euler = (Matrix.Rotation(math.radians(t[0]), 3, 'X') @ Matrix.Rotation(math.radians(t[1]), 3, 'Y') @ q).to_euler()
    bpy.context.view_layer.update(); lo, hi = box_of(h); r.location -= (lo + hi) / 2; r.location += Vector(c.get('pos', (0, 0, 0))); bpy.context.view_layer.update()
    h['slug'], h['s'] = c['slug'], s
    for m in {q.material for o in h['body'] for q in o.material_slots if q.material}: finish(m, c)
    if isinstance(c.get('dark'), str): [tint(m, Hex(c['dark'])) for m in {q.material for o in h['body'] for q in o.material_slots if q.material} if any(n.type == 'BSDF_PRINCIPLED' for n in m.node_tree.nodes)]
    if c.get('ink', 1): ink(h, c.get('ink', 1))
    return h


def finish(m, c):
    """Skins get a soft gloss for the edge light, metals and stone a broken one; what glows stays quiet unless it is asked for."""
    nt, N, L = nodes(m); p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None); k = m.name.split(':')[0].split('|')[0].split('.')[0]
    if not p: return
    if k == 'skin' and not p.inputs['Roughness'].is_linked: p.inputs['Roughness'].default_value = c.get('rough', .5)
    if c.get('metal') is not None and k == 'metal': p.inputs['Metallic'].default_value = c['metal']
    if c.get('rough') is not None and k in ('skin', 'cloth', 'metal'):
        for l in list(p.inputs['Roughness'].links): nt.links.remove(l)
        p.inputs['Roughness'].default_value = c['rough']


def ink(h, k):
    """A fine dark line round the body and where one part of it lies before another: a second skin turned inside out."""
    m = bpy.data.materials.new('ink'); nt, N, L = nodes(m); [nt.nodes.remove(n) for n in list(nt.nodes)]
    out, g, lp, a, t, x, e = (N('ShaderNode' + q) for q in ('OutputMaterial', 'NewGeometry', 'LightPath', 'Math', 'BsdfTransparent', 'MixShader', 'BsdfDiffuse')); e.inputs[0].default_value = (.004, .004, .008, 1)
    a.operation = 'SUBTRACT'; a.use_clamp = True; L(lp.outputs['Is Camera Ray'], a.inputs[0]); L(g.outputs['Backfacing'], a.inputs[1]); L(a.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0])
    for o in h['body']:
        o.data = o.data.copy(); o.data.materials.append(m)
        if not any(q.type == 'SUBSURF' for q in o.modifiers): w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .0004 / max(h['s'], .1)
        s = o.modifiers.new('ink', 'SOLIDIFY'); s.thickness, s.offset, s.use_flip_normals, s.use_rim, s.material_offset, s.use_quality_normals = .0034 * k / h['s'], 1, True, False, 200, False


# ------------------------------------------------------------------ the eye
class Eye:
    """The camera, and the way from a place on the picture to a place in the world."""
    def __init__(s, h, c, ar):
        s.ar, s.lens, s.h = ar, c.get('lens', 35), h; el, az = math.radians(c.get('el', -8)), math.radians(c.get('az', 0)); s.dir = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); P = points(h)
        lo, hi = P.min(0), P.max(0); aim = Vector((lo + hi) / 2); s.R = float(np.linalg.norm(hi - lo)) / 2; dist = s.R * 2; k = s.lens / 36; pin = c.get('pin'); u0, v0 = c.get('at', (.5, .46)); target = Vector(spot_of(h, pin)) if pin else None
        q = (s.dir.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(math.radians(c.get('roll', 0)), 3, 'Z')); Qn = np.array(q); by, fill, over = c.get('by', 'h'), c.get('fill', .9), c.get('over', 1.3)

        def look(dist, aim, n=12):
            """Turns and shifts the eye until the figure stands where it should. -> aim, how much of the picture it takes, how near its nearest point is"""
            for _ in range(n):
                eye = aim + s.dir * dist; X = (P - np.array(eye)) @ Qn; z = np.maximum(-X[:, 2], .02 * s.R); x, y = X[:, 0] / z * k, X[:, 1] / z * k; x0, x1, y0, y1 = np.percentile(x, .4), np.percentile(x, 99.6), np.percentile(y, .4), np.percentile(y, 99.6)
                if pin: w = (np.array(target - eye)) @ Qn; mx, my, zz = w[0] / -w[2] * k, w[1] / -w[2] * k, -w[2]
                else: mx, my, zz = (x0 + x1) / 2, (y0 + y1) / 2, dist
                aim = aim + q @ Vector(((mx - (u0 - .5) * ar) * zz / k, (my - (.5 - v0)) * zz / k, 0)) * .55
            return aim, max((y1 - y0) / (fill if by == 'h' else over), (x1 - x0) / ar / (fill if by == 'w' else over)), float(np.percentile(-X[:, 2], .1))
        if 'dist' in c: dist = c['dist'] * s.R; aim, *_ = look(dist, aim, 8)
        else:                                                       # from far away nearer and nearer, until it is large enough or too near
            dist = 9 * s.R; good = None
            while True:
                a2, have, near = look(dist, aim)
                if have >= 1 or near < c.get('nearest', .45) * s.R: break
                good, aim = dist, a2; dist *= .95
            dist = good or dist
            aim, have, near = look(dist, aim, 40)
        X = (P - np.array(aim + s.dir * dist)) @ Qn; z = np.maximum(-X[:, 2], .02 * s.R); print('frame', 'dist/R', round(dist / s.R, 2), 'x', np.round(np.percentile(X[:, 0] / z * k / ar + .5, (0, .4, 99.6, 100)), 2), 'y', np.round(.5 - np.percentile(X[:, 1] / z * k, (100, 99.6, .4, 0)), 2), 'near', round(float(z.min() / s.R), 2))
        s.eye = aim + s.dir * dist; s.q, s.D = q, dist
        o = camera(s.eye, aim, lens=s.lens); o.rotation_euler = q.to_euler(); o.data.clip_start, o.data.clip_end = .02, 4000; s.cam = o; sharp = c.get('sharp', pin); sharp = sharp if sharp and any(sharp in b.name for b in h['rig'].pose.bones) else None; foc = Vector(spot_of(h, sharp)) if sharp else aim - s.dir * -.25 * s.R
        o.data.dof.use_dof = True; o.data.dof.aperture_fstop = c.get('f', 8) * .1 * 3 / dist; o.data.dof.focus_distance = max(.1, -((q.transposed() @ (foc - s.eye)).z) * c.get('near', 1.0)); bpy.context.view_layer.update()

    def at(s, u, v, d=1.0):
        z = d * s.D; k = 36 / s.lens * z; return s.eye + s.q @ Vector(((u - .5) * s.ar * k, (.5 - v) * k, -z))

    def tall(s, d=1.0): return d * s.D * 36 / s.lens                                       # height of the picture there

    def where(s, p):
        x = s.q.transposed() @ (Vector(p) - s.eye); k = s.lens / 36; return (x.x / -x.z * k / s.ar + .5, .5 - x.y / -x.z * k, -x.z / s.D)


# ------------------------------------------------------------------ painted light: pictures that hang in the air
def picture(a, name='pic'):
    H, W = a.shape[:2]; im = bpy.data.images.new(name, W, H, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.alpha_mode = 'CHANNEL_PACKED'
    if a.shape[2] == 3: a = np.concatenate([a, np.ones((H, W, 1), np.float32)], 2)
    im.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); im.update(); im.pack(); return im


def sheet(E, a, d, add=False, span=1.0, mid=(.5, .5), power=1.0, glossy=False, mirror=False):
    """A picture that fills the frame (or a part of it) at the depth d. With four channels the last one covers; add: it only adds light."""
    k = E.tall(d) * span; q = 3 if mirror else 1; o = mesh([E.at(mid[0], mid[1], d) + E.q @ Vector((x * E.ar * k / 2 * q, y * k / 2 * q, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], shine('#ffffff', power), name='sheet')
    m = o.data.materials[0]; nt, N, L = nodes(m); uv = o.data.uv_layers.new(name='uv'); z = (q - 1) / 2
    for i, p in enumerate(((-z, -z), (1 + z, -z), (1 + z, 1 + z), (-z, 1 + z))): uv.data[i].uv = p
    t = N('ShaderNodeTexImage'); t.image = picture(a); t.extension = 'MIRROR' if mirror else 'EXTEND'; e = next(n for n in nt.nodes if n.type == 'EMISSION'); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); L(t.outputs[0], e.inputs[0])
    if add or a.shape[2] == 4:
        b, x = N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader' if add else 'ShaderNodeMixShader')
        if add: L(b.outputs[0], x.inputs[0]); L(e.outputs[0], x.inputs[1])
        else: L(t.outputs[1], x.inputs[0]); L(b.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2])
        L(x.outputs[0], out.inputs[0])
    o.visible_shadow = o.visible_diffuse = False; o.visible_glossy = glossy; o.visible_volume_scatter = False; m.cycles.emission_sampling = 'NONE'; return o


def grid(E, h=720): return np.mgrid[0:1:h * 1j, 0:E.ar:round(h * E.ar) * 1j].astype(np.float32)


def rays(E, sun, color, d=1.3, power=.5, seed=1, n=9, spread=(0, 360), long=1.2, sharp=2.0, start=.05):
    """Shafts of light out of one point of the picture."""
    y, x = grid(E); dx, dy = x - sun[0] * E.ar, y - sun[1]; r = np.hypot(dx, dy); a = np.degrees(np.arctan2(dy, dx)) % 360; N = Noise(seed); q = np.clip(N.fbm(a / 360 * n * 2 + 3, r * .25 + seed, 4, .6) * 1.6 + .25, 0, 1) ** sharp
    lo, hi = spread; m = 1.0 if hi - lo >= 360 else smooth(lo, lo + 14, a) * (1 - smooth(hi - 14, hi, a)); q = q * np.exp(-r / long) * smooth(start, start + .12, r) * m; return sheet(E, (q[..., None] * lin(color)).astype(np.float32), d, True, power=power)


def smoke(E, mid, size, d, dark, lit, alpha=.9, seed=1, scale=2.2, sun=(-.5, -1), flat=1.0, edge=.55, puff=.7, h=420, power=1.0, stretch=0, veil=False):
    """One soft heap of smoke, mist or spray, lit from a side (sun: direction on the picture). mid, size: on the picture."""
    A = size[0] * E.ar / size[1]; y, x = np.mgrid[-1:1:h * 1j, -1:1:round(h * min(A, 3)) * 1j].astype(np.float32); N = Noise(seed); u, v = x * scale * A * .5, y * scale * .5 * flat
    if stretch: c, s = math.cos(math.radians(stretch)), math.sin(math.radians(stretch)); u, v = (u * c + v * s) * .35, (v * c - u * s) * 1.3
    a, b = N.fbm(u + 3, v, 3), N.fbm(u + 9, v + 5, 3); f = lambda u, v: (1 - puff) * N.fbm(u + a * .5, v + b * .5, 6, .55) + puff * N.fbm(u + a * .5 + 11, v + b * .5, 7, .52, True) * .8
    q = lambda x, y: np.clip(1 - (np.abs(x) ** 2.2 + np.abs(y) ** 2.2), 0, 1) ** edge * 1.25 - .55; k = .09; l = np.hypot(*sun); sx, sy = sun[0] / l * k, sun[1] / l * k; D = f(u, v) * .9 + q(x, y); D2 = f(u + sx * scale * A * .5, v + sy * scale * .5 * flat) * .9 + q(x + sx, y + sy)
    al = (np.clip(np.exp(-2.6 * (x * x + y * y)) * (.75 + 1.5 * f(u, v)), 0, 1) if veil else smooth(0, .55, D)) * alpha * smooth(1, .8, np.maximum(np.abs(x), np.abs(y))); s = np.clip(.5 + (D - D2) * 2.6, 0, 1)[..., None]; c = lin(dark) * (1 - s) + lin(lit) * s
    o = sheet(E, np.concatenate([c, al[..., None]], 2).astype(np.float32), d, span=size[1], mid=mid, power=power); k = size[0] / size[1]
    me = o.data; c0 = sum((v.co for v in me.vertices), Vector()) / 4; ex = E.q @ Vector((1, 0, 0))
    for v in me.vertices: r = v.co - c0; v.co = c0 + r + ex * r.dot(ex) * (k - 1)
    return o


FIRE = ((0, '#000000', 0), (.18, '#5a0f04', .5), (.42, '#e2400a', 1.6), (.66, '#ff9a2a', 3.4), (1, '#fff2c0', 7))
ICE = ((0, '#000000', 0), (.2, '#0b2a5a', .5), (.45, '#2f8fe0', 1.6), (.7, '#9fe0ff', 3.2), (1, '#ffffff', 6))


def ramp(t, table): xs = [q[0] for q in table]; C = np.array([lin(q[1]) * q[2] for q in table]); return np.stack([np.interp(t, xs, C[:, i]) for i in range(3)], -1)


def jet(E, path, width, d, table=FIRE, seed=1, power=1.0, rough=1.0, flow=2.6, h=900, tail=.75):
    """Fire that is blown along a line on the picture; path: [(u, v), ...], width: at each point, in heights of the picture."""
    y, x = grid(E, h); P = np.array([(u * E.ar, v) for u, v in path], float); n = 60; T = np.linspace(0, len(P) - 1, n); Q = np.stack([np.interp(T, range(len(P)), P[:, i]) for i in (0, 1)], 1); W = np.interp(T, range(len(P)), width)
    for _ in range(6): Q[1:-1] = (Q[:-2] + Q[1:-1] * 2 + Q[2:]) / 4
    best, along, side, wide = np.full(x.shape, 1e9, np.float32), np.zeros_like(x), np.zeros_like(x), np.ones_like(x); S = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
    for i in range(n - 1):
        a, b = Q[i], Q[i + 1]; ab = b - a; l = np.hypot(*ab) + 1e-9; t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / l / l, 0, 1); dx, dy = x - a[0] - t * ab[0], y - a[1] - t * ab[1]; r = np.hypot(dx, dy); w = W[i] * (1 - t) + W[i + 1] * t; m = r / w < best
        best = np.where(m, r / w, best); along = np.where(m, S[i] + t * l, along); side = np.where(m, np.sign(ab[0] * dy - ab[1] * dx) * r, side); wide = np.where(m, w, wide)
    N = Noise(seed); f = flow; a = N.fbm(along * f + 3, side * f * 2.2, 3); b = N.fbm(along * f * .8 + 30, side * f * 2 + 9, 3); q = N.fbm(along * f * 1.6 + a * .9, side * f * 4.2 + b * 1.2, 6, .55) * .75 + N.fbm(along * f * 1.2 + 50, side * f * 3 + a, 6, .5, True) * .5; e = along / S[-1]
    v = 1.12 - best ** 1.25 + q * .95 * rough * (.35 + e) - smooth(tail, 1.05, e) * 1.2; return sheet(E, ramp(np.clip(v, 0, 1), table).astype(np.float32), d, True, power=power)


def bits(E, n, color, d=(.55, 1.5), size=.0025, power=2.4, towards=(.3, -1), stretch=3, spread=.35, seed=1, box=(0, 0, 1, 1), swell=.6):
    """Sparks, drops or dust, thrown over the picture; towards: direction on the picture (right, down)."""
    g = np.random.RandomState(seed); V, F = [], []; X, Y = E.q @ Vector((1, 0, 0)), E.q @ Vector((0, 1, 0))
    for _ in range(n):
        z = g.uniform(*d); p = E.at(g.uniform(box[0], box[2]), g.uniform(box[1], box[3]), z); s = E.tall(1) * size * math.exp(g.normal(0, swell)); v = np.array(towards, float); v = v / (np.hypot(*v) + 1e-9) + g.normal(0, spread, 2); v /= np.hypot(*v) + 1e-9
        a = X * v[0] - Y * v[1]; b = X * v[1] + Y * v[0]; i = len(V); long = max(stretch, 1) if stretch >= 1.6 else 1; w = np.array([g.uniform(.8, 1.2) for _ in range(3)]) if long == 1 else (1, 1, 1)      # a flake, or a drop of fire with a tail
        for j in range(12): q = TAU * j / 12; c = math.cos(q); V.append(p + (a * c * long * (1 if c > 0 or long == 1 else 1.7) * w[0] + b * math.sin(q) * w[1] * (1 if long == 1 else abs(math.sin(q)) ** .4)) * s)
        F.append(tuple(range(i, i + 12)))
    o = mesh(V, F, shine(color, power), False, 'bits'); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o


# ------------------------------------------------------------------ light and air
def lights(E, L):
    for l in L:
        if isinstance(l, dict): pattern(E, **l); continue
        kind, at, col, stops, size = l[:5]; p = E.at(*at); to = E.at(*l[5]) if len(l) > 5 and l[5] else Vector(E.h['mid']); r = (p - to).length
        if kind == 'SUN': o = lamp('SUN', p, col, stops * 3, to=to, size=size)
        else:
            o = lamp(kind, p, col, stops * r * r * {'AREA': .10, 'SPOT': .45, 'POINT': .45}[kind], to=to, size=size * E.R, angle=l[6] if len(l) > 6 else 50)
        o.visible_glossy = kind != 'SUN' and size >= .5 and not (len(l) > 7 and l[7])      # an eighth value true: water and glass do not show this lamp
        if kind == 'AREA': o.visible_camera = False


def pattern(E, at, color, stops, size=1.0, scale=9.0, base=.25, sharp=.10, kind='net', angle=70, to=None, seed=0):
    """A lamp that throws a pattern: 'net' the moving light under water, 'leaf' spots through leaves, 'bars' the shadow of ribs or slats."""
    p = E.at(*at); t = E.at(*to) if to else Vector(E.h['mid']); r = (p - t).length; o = lamp('SPOT', p, color, stops * r * r * .45, to=t, size=.02 * size, angle=angle); d = o.data; d.use_nodes = True; nt = d.node_tree; N, L = nt.nodes.new, nt.links.new; em = next(n for n in nt.nodes if n.type == 'EMISSION'); tc, mp = N('ShaderNodeTexCoord'), N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; mp.inputs['Location'].default_value = (seed, seed * 1.7, 0); L(tc.outputs['Normal'], mp.inputs[0])
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.4; n.inputs['Detail'].default_value = 3; L(mp.outputs[0], n.inputs['Vector']); v = N('ShaderNodeVectorMath'); v.operation = 'ADD'; L(mp.outputs[0], v.inputs[0]); L(n.outputs[1], v.inputs[1]); q = N('ShaderNodeMapRange')
    if kind == 'net': w = N('ShaderNodeTexVoronoi'); w.feature = 'DISTANCE_TO_EDGE'; L(v.outputs[0], w.inputs['Vector']); w.inputs['Scale'].default_value = 1; L(w.outputs[0], q.inputs['Value']); a, b, c, e = 0, sharp * 2, 1, 0
    elif kind == 'leaf': w = N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 1.1; w.inputs['Detail'].default_value = 5; L(v.outputs[0], w.inputs['Vector']); L(w.outputs[0], q.inputs['Value']); a, b, c, e = .5 - sharp, .5 + sharp, 0, 1
    else: w = N('ShaderNodeTexWave'); w.inputs['Scale'].default_value = .5; L(mp.outputs[0], w.inputs['Vector']); L(w.outputs[1], q.inputs['Value']); a, b, c, e = .5 - sharp, .5 + sharp, 0, 1
    for k, x in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, e)): q.inputs[k].default_value = x
    m = N('ShaderNodeMath'); m.operation = 'POWER'; m.inputs[1].default_value = 1.6; L(q.outputs[0], m.inputs[0]); s2 = N('ShaderNodeMath'); s2.operation = 'MULTIPLY_ADD'; s2.inputs[1].default_value = 1 - base; s2.inputs[2].default_value = base; L(m.outputs[0], s2.inputs[0]); L(s2.outputs[0], em.inputs['Strength']); return o


def air(E, density, color='#ffffff', glow=None):
    """The same thin air everywhere: far things pale, lamps draw shafts."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=E.eye); o = bpy.context.object; o.scale = (E.D * 14,) * 3; m = bpy.data.materials.new('air'); o.data.materials.append(m); nt, N, L = nodes(m); [nt.nodes.remove(n) for n in list(nt.nodes)]
    out, v = N('ShaderNodeOutputMaterial'), N('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value, v.inputs['Density'].default_value, v.inputs['Anisotropy'].default_value = rgb(color), density / E.D, .45
    if glow: v.inputs['Emission Color'].default_value, v.inputs['Emission Strength'].default_value = rgb(glow), density / E.D
    L(v.outputs[0], out.inputs['Volume']); return o


def world(low, high, power=.5):
    backdrop(low, high); nt, N, L = nodes(bpy.context.scene.world); next(n for n in nt.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value = power


# ------------------------------------------------------------------ development
def blur(x, s):
    n = max(1, int(s * 3)); k = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * s * s)).astype(np.float32); k /= k.sum()
    for ax in (0, 1): y = np.moveaxis(x, ax, 0); y = np.concatenate([np.repeat(y[:1], n, 0), y, np.repeat(y[-1:], n, 0)]); y = sum(k[i] * y[i:i + x.shape[ax]] for i in range(2 * n + 1)); x = np.moveaxis(y, 0, ax)
    return x


def soft(a, s):
    """A wide blur, made small first."""
    from PIL import Image
    H, W = a.shape[:2]; q = max(1, int(s / 3)); h, w = max(8, H // q), max(8, W // q); r = lambda x, w, h, f: np.stack([np.asarray(Image.fromarray(x[..., c].astype(np.float32)).resize((w, h), f)) for c in range(x.shape[2])], 2); return r(blur(r(a, w, h, Image.BOX), s / q), W, H, Image.BICUBIC)


def film(path, G):
    """From the light of the scene to the picture: a lens that glows a little, a soft shoulder that keeps the colour, cool shadows, warm lights, clear middle tones."""
    from PIL import Image
    im = bpy.data.images.load(path); W, H = im.size; a = np.empty(W * H * im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, im.channels)[::-1]; far_ = np.clip(a[..., 3:4], 0, 1) * 5; a = np.maximum(a[..., :3], 0); bpy.data.images.remove(im); u = H / 1440
    if G.get('haze'): k, c, z0 = G['haze']; m = 1 - np.exp(-k * np.maximum(np.minimum(far_, 5) - z0, 0)); a = a * (1 - m) + lin(c).astype(np.float32) * m      # thin air by distance (in steps of the monster's own), without a grain of noise
    a = np.minimum(a * G['exposure'], 40); a = a * (1 - G['bloom'] - G['wide']) + G['bloom'] * (.6 * soft(a, 9 * u) + .4 * soft(a, 34 * u)) + G['wide'] * soft(a, 130 * u)
    f = lambda x: np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1); w = np.array((.2126, .7152, .0722), np.float32)
    l = (a @ w)[..., None]; m = a.max(2, keepdims=True); k = f(m) / (m + 1e-6); keep = a * k; keep = keep + (1 - keep) * smooth(1.6, 9, m) * .85; a = G['rich'] * keep + (1 - G['rich']) * f(a)   # half with its own colour, half as film would
    a = np.clip(a, 0, 1) ** (1 / 2.2); L = (a @ w)[..., None]; a = L + (a - L) * G['sat']; L = a @ w
    d = G['clear'] * (L - soft(L[..., None], 26 * u)[..., 0]) + G['sharp'] * (L - blur(L[..., None], 1.1 * u)[..., 0]); a = a * (1 + np.clip(d / (L + .15), -.4, .5))[..., None]
    a = np.clip(a, 0, 1); a = a + (G['contrast'] - 1) * 2.2 * (a * a * (3 - 2 * a) - a); L = (a @ w)[..., None]
    for c, q in ((G['shadow'], (1 - L) ** 3), (G['light'], L ** 2)): c = np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]); a = a + G['tone'] * (c - c @ w) * q
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; a = a * (1 - G['vignette'] * np.clip((x * x + y * y) / 2, 0, 1) ** 1.2)[..., None]; g = blur(np.random.RandomState(1).normal(0, 1, (H, W, 1)).astype(np.float32), .8 * u + .2); a = a + g * G['grain'] * min(1, u * 1.2) * (1 - np.abs(2 * L - 1)) * 2; a = G['black'] + a * (1 - G['black'])
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))


def depth(sc, E):
    """How far everything is goes into the fourth channel of the picture; the development lays the air over it."""
    sc.view_layers[0].use_pass_mist = True; w = sc.world.mist_settings; w.start, w.depth, w.falloff = 0, 5 * E.D, 'LINEAR'; g = bpy.data.node_groups.new('far', 'CompositorNodeTree'); sc.compositing_node_group = g; sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); a, b, o = g.nodes.new('CompositorNodeRLayers'), g.nodes.new('CompositorNodeSetAlpha'), g.nodes.new('NodeGroupOutput'); b.inputs['Type'].default_value = 'Replace Alpha' if 'Type' in b.inputs else None; g.links.new(a.outputs['Image'], b.inputs['Image']); g.links.new(a.outputs['Mist'], b.inputs['Alpha']); g.links.new(b.outputs[0], o.inputs[0])


# ------------------------------------------------------------------ one picture
def merge(a, b):
    for k, v in b.items(): a[k] = merge(dict(a[k]), v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return a


def shoot(name, C, w=960, spp=32, out='try', threads=3, ar=2 / 3, tag=''):
    import places
    t0 = time.time(); stage(None); bpy.context.scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .3; ar = C.get('ar', ar); H = round(w / ar)
    H_ = [actor(c) for c in (C['hero'] if isinstance(C['hero'], list) else [C['hero']])]; h = H_[0]; lo, hi = box_of(h); h['mid'], h['lo'], h['hi'] = (lo + hi) / 2, lo, hi; E = Eye(h, C.get('cam', {}), ar); E.all, E.C = H_, C
    s = C.get('sky')
    if s: s = dict(s); E.sun = tuple(s.get('sun', (.7, .3))); hh = min(1100, H); y_ = s.pop('style', 'storm'); a = (places.PAINT[y_] if y_ in places.PAINT else lambda *q, **k: sky.make(y_, *q, **k))(round(hh * ar), hh, s.pop('seed', 1), **{**{k: v for k, v in s.items() if k not in ('far', 'bright')}, 'sun': E.sun}); sheet(E, a, s.pop('far', 60), glossy=True, mirror=True, power=s.pop('bright', 1.0)); E.sky = a
    P = C.get('place'); P = P if isinstance(P, list) else [P] if P else []
    for p in P: p = dict(p); getattr(places, p.pop('name'))(E, **p)
    for c, h2 in zip((C['hero'] if isinstance(C['hero'], list) else [C['hero']])[1:], H_[1:]):    # the second monster is placed on the picture
        if 'on' in c: lo, hi = box_of(h2); h2['root'].location += E.at(*c['on']) - (lo + hi) / 2
    lights(E, C.get('light', [])); q = C.get('air'); G = {**LOOK, **C.get('grade', {})}
    if q: G['haze'] = (q[0], q[1], q[3] if len(q) > 3 else .8)
    if q and len(q) > 4 and q[4]: air(E, q[4], q[1])                       # real air, slow: only where a lamp has to draw a shaft
    if C.get('dry'): return print('dry', name)
    print('scene', round(time.time() - t0, 1), 's  D', round(E.D, 2), 'R', round(E.R, 2)); t1 = time.time()
    setup(spp); sc = bpy.context.scene; c = sc.cycles; c.volume_bounces, c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces, c.adaptive_threshold = 0, 5, 2, 3, 40, .04 if w > 500 else .08; c.sample_clamp_indirect, c.sample_clamp_direct = 3, 24; c.volume_step_rate = 2; c.caustics_reflective = c.caustics_refractive = False
    sc.view_settings.view_transform, sc.view_settings.exposure = 'Standard', 0; r = sc.render; r.image_settings.file_format, r.image_settings.color_depth = 'OPEN_EXR', '16'; r.resolution_x, r.resolution_y, r.resolution_percentage = w, H, 100; r.threads_mode, r.threads = 'FIXED', threads
    depth(sc, E); d = os.path.join(HERE_, out); os.makedirs(d, exist_ok=True); c.time_limit = float(C.get('limit', 0)); r.image_settings.color_mode = 'RGBA'; r.filepath = os.path.join(d, name + tag + '.exr'); bpy.ops.render.render(write_still=True); im = film(r.filepath, G); im.save(os.path.join(d, name + tag + '.png'))
    if w < 500: os.remove(r.filepath)
    print('OK', name + tag, w, 'x', H, 'render', round(time.time() - t1, 1), 's  all', round(time.time() - t0, 1), 's  work', round(time.process_time() / 60, 1), 'min of one core', flush=True); return im


def settings(name, args):
    J = json.load(open(os.path.join(HERE_, 'shots.json')))
    if name not in J: import decks; J[name] = json.loads(json.dumps(decks.first(MON[name])))             # no shot of its own yet: the first shot of its deck
    C = J[name]
    if 'like' in C: C = merge(merge({}, J[C['like']]), {k: v for k, v in C.items() if k != 'like'})
    K = {}
    for a in args:
        k, v = a.split('=', 1)
        try: v = json.loads(v)
        except ValueError: pass
        p = k.split('.')
        if len(p) == 1 and k in ('w', 'spp', 'out', 'threads', 'tag'): K[k] = v; continue
        q = C
        for i, x in enumerate(p[:-1]):
            if isinstance(q, list): q = q[int(x)]
            else: q = q.setdefault(x, {})
        if isinstance(q, list): q[int(p[-1])] = v
        else: q[p[-1]] = v
    return C, K


if __name__ == '__main__':
    sys.modules['film'] = sys.modules['__main__']
    names = [a for a in ARGS if '=' not in a]
    for n in names: C, K = settings(n, [a for a in ARGS if '=' in a]); shoot(n, C, **K)
