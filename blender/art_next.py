"""Card pictures of the newer decks: field_ (the home ground), way_ (the power), sign_ (the signature card) of Topology and Starship.
  /opt/blender-venv/bin/python blender/art.py field_topology [...] [draft=1 out=build/art]
Fresh and bright: the places keep their own light, the deed is one big shape. The heroes need their full <slug>.glb, which blender/monsters/<slug>.py makes.
"""
import math
import os
import shutil
import subprocess

import art as kit
import art_ways
import emblems
from art import *
from art import GRADE, TAU  # noqa: F401
from art_fields import bare, disc, shape, stand, trim
from art_signs import at_view, paint, facing, math_, uv_of, ribbon, smoke, curve
from art_ways import coin, frame, freeze

V3 = Vector
VICTIM, POSE, TURN = 'hoplyon', .1, 40
BRIGHT = dict(finish=.55, vignette=.22, contrast=1.04, bloom=.30)


UNPACK = '''import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dequantize } from '@gltf-transform/functions'; import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }), d = await io.read(process.argv[1]); await d.transform(dequantize());
for (const e of d.getRoot().listExtensionsUsed()) if (/meshopt|quantization/.test(e.extensionName)) e.dispose(); await io.write(process.argv[2], d);'''


def scene(deck, **k):
    """stage() for the packed grounds: Blender cannot read their compression everywhere, so an unpacked copy is made in build/ first."""
    root = os.path.abspath(kit.ROOT); a, b = (os.path.join(root, *q, 'assets/grounds', deck) for q in ((), ('build/unpacked',))); os.makedirs(b, exist_ok=True); f, g = os.path.join(a, 'ground.glb'), os.path.join(b, 'ground.glb')
    if not os.path.exists(g) or os.path.getmtime(g) < os.path.getmtime(f): t = f'{g}.{os.getpid()}.glb'; subprocess.run(['node', '--input-type=module', '-e', UNPACK, f, t], check=True, cwd=root); os.replace(t, g); shutil.copy(os.path.join(a, 'sky.webp'), b)
    kit.ROOT = os.path.join(root, 'build/unpacked')
    try: return stage(deck, **k)
    finally: kit.ROOT = root


def badge(deck, *a, **k):
    """coin() of art_ways for a crest that lives in emblems.py."""
    old = art_ways.ui.medal; art_ways.ui.DECKS.setdefault(deck, emblems.CRESTS[deck][0]); art_ways.ui.medal = lambda *q: emblems.crest(deck)
    try: return coin(deck, *a, **k)
    finally: art_ways.ui.medal = old


def halve(h, at, normal, edge=None, power=4.0, width=.05):
    """Only that part of a body is seen that lies on the side of a plane where normal points; edge: a colour that lights the cut."""
    n0 = V3(normal).normalized(); off = n0.dot(V3(at))
    for m in {s.material for o in h['body'] for s in o.material_slots if s.material}:
        nt, N, L = nodes(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket
        g, d, s, t, x = (N('ShaderNode' + k) for k in ('NewGeometry', 'VectorMath', 'Math', 'BsdfTransparent', 'MixShader')); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = n0; L(g.outputs['Position'], d.inputs[0]); s.operation = 'GREATER_THAN'; s.inputs[1].default_value = off; L(d.outputs['Value'], s.inputs[0])
        if edge:
            r, e, ad = N('ShaderNodeMapRange'), N('ShaderNodeEmission'), N('ShaderNodeAddShader'); r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = off, off + width, power, 0
            L(d.outputs['Value'], r.inputs['Value']); L(r.outputs[0], e.inputs[1]); e.inputs[0].default_value = rgb(edge); L(src, ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); src = ad.outputs[0]
        L(s.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(src, x.inputs[2]); L(x.outputs[0], out.inputs[0])


def own(h):
    """Gives a body materials of its own: two copies of one hero share them otherwise."""
    for o in h['body']:
        o.data = o.data.copy()
        for q in o.material_slots:
            if q.material: q.material = q.material.copy()
    return h


def veil(h, color, k=.5, power=1.0):
    """A body far away in glowing air: its own colours, mixed with the colour of the air."""
    own(h)
    for m in {q.material for o in h['body'] for q in o.material_slots if q.material}:
        nt, N, L = nodes(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket; e, x = N('ShaderNodeEmission'), N('ShaderNodeMixShader'); e.inputs[0].default_value, e.inputs[1].default_value = rgb(color), power; x.inputs[0].default_value = k; L(src, x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'
    for o in h['body']: bare(o)
    return h


def turned_out(h, deep='#2c1a66', mid='#8f74f0', light='#f4efff', net='#7dffd8'):
    """The inside of a body: its light and dark change places, and the net of the deck shines through."""
    for m in {s.material for o in h['body'] for s in o.material_slots if s.material}:
        nt, N, L = nodes(m); p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        bw, r, e, lw, ad, g, w = (N('ShaderNode' + k) for k in ('RGBToBW', 'ValToRGB', 'Emission', 'LayerWeight', 'MixShader', 'NewGeometry', 'Math'))
        if p and p.inputs['Base Color'].is_linked: L(p.inputs['Base Color'].links[0].from_socket, bw.inputs[0])
        el = r.color_ramp.elements; el[0].position, el[0].color, el[1].position, el[1].color = 0, rgb(light), .42, rgb(deep); q = el.new(.10); q.color = rgb(mid); L(bw.outputs[0], r.inputs[0])
        d = N('ShaderNodeBsdfPrincipled'); L(r.outputs[0], d.inputs['Base Color']); d.inputs['Roughness'].default_value = .35; L(r.outputs[0], d.inputs['Emission Color']); d.inputs['Emission Strength'].default_value = .35
        lw.inputs[0].default_value = .35; w.operation = 'POWER'; w.inputs[1].default_value = 2.5; L(lw.outputs['Facing'], w.inputs[0]); e.inputs[0].default_value, e.inputs[1].default_value = rgb(net), 1.6; L(w.outputs[0], ad.inputs[0]); L(d.outputs[0], ad.inputs[1]); L(e.outputs[0], ad.inputs[2]); L(ad.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'


def loop(at, r, wide, thick, face=0, tilt=0, halves=1, mat=None, squash=1.0, phase=0.0, n=160):
    """A band with one side, hung round a place; tilt: how far its plane leans from lying flat."""
    R = Euler((math.radians(tilt), 0, math.radians(face))).to_matrix(); V, F = [], []; m = 12
    for i in range(n + 1):
        a = TAU * i / n; c = V3((math.cos(a), math.sin(a) * squash, 0)); b = phase + halves * math.pi * i / n; out, up = c.normalized(), V3((0, 0, 1)); u, v = up * math.cos(b) + out * math.sin(b), out * math.cos(b) - up * math.sin(b)
        for k in range(m): q = TAU * k / m; V.append(V3(at) + R @ (c * r + u * math.copysign(abs(math.cos(q)) ** .5, math.cos(q)) * wide / 2 + v * math.sin(q) * thick / 2))
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n) for k in range(m)]
    o = mesh(V, F, mat or solid('#f6f2ff', .25), name='loop'); return o


def netted(main='#f7f3ff', line='#8c74e8', along=.34, glow=None, power=1.0, rough=.25):
    """Pearl with broad lines, by the place in the world: for bands and rings."""
    m = solid(main, rough); nt, N, L = nodes(m); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); lw, x = N('ShaderNodeLayerWeight'), N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value, x.inputs[7].default_value = rgb(main), rgb(line); lw.inputs[0].default_value = along; L(lw.outputs['Facing'], x.inputs[0]); L(x.outputs[2], p.inputs['Base Color'])
    if glow: p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = rgb(glow), power
    return m


def bubble(at, r, color='#6cc4ff', rim='#e6f8ff', power=1.5, seg=96, squash=1.0, body=.05):
    """A shield: clear in the middle, bright where one looks along it."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=at, segments=seg, ring_count=seg // 2); o = bpy.context.object; o.scale[2] = squash; bpy.ops.object.shade_smooth(); m = shine(color, power); o.data.materials.append(m); nt, N, L = nodes(m); e, out = next(n for n in nt.nodes if n.type == 'EMISSION'), next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lw, q, k, t, x, c = (N('ShaderNode' + s) for s in ('LayerWeight', 'Math', 'Math', 'BsdfTransparent', 'MixShader', 'Mix')); lw.inputs[0].default_value = .5; q.operation = 'POWER'; q.inputs[1].default_value = 3.2; L(lw.outputs['Facing'], q.inputs[0]); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value, k.inputs[2].default_value = .85, body; L(q.outputs[0], k.inputs[0])
    c.data_type = 'RGBA'; c.inputs[6].default_value, c.inputs[7].default_value = rgb(color), rgb(rim); L(q.outputs[0], c.inputs[0]); L(c.outputs[2], e.inputs[0]); L(k.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0]); return bare(o)


def bar(a, b, r, color, core='#ffffff', power=5.0):
    """One heavy ray of a broadside: a hot core, a coloured hull, soft at its side."""
    for k, c, p, al in ((.34, core, power, 1), (.62, color, power * .55, .55), (1.0, color, power * .35, .22)): bare(tube([a, b], r * k, shine(c, p, al), 20))


# ------------------------------------------------------------------ Topology
@art
def field_topology():
    """Hallowed Ground: small Torulon stands in the white hall; the violet air itself is knotted into the great dragon."""
    scene('topology', sky=.95, dark=1.05); GRADE.update(BRIGHT)
    h = hero('torulon', 'attack', .55, face=62, size=1.5, glow=.6); camera((-.6, -9.2, 1.1), (.3, 0, 4.0), lens=27, focus=(-1.6, -4.4, 1.4), f=9); stand(h, -1.35, -4.3, .25)
    b = hero('nodurath', 'attack', .9, face=26, size=4.5); shape(b, '#8168e0', '#ffffff', eyes='#b8fff0', eye_power=3, p=1.5, power=.9, alpha=.80); stand(b, 2.9, 20, 3.0)
    lamp('SUN', (-6, -11, 12), '#fff4f4', 2.6, to=(0, 0, 0)); lamp('AREA', (-5, -8, 5), '#ffffff', 5, to=(-1.7, -4.3, 1.4), size=2); lamp('AREA', (1.5, -2, 3.5), '#b8a0ff', 4, to=(-1.7, -4.3, 1.4), size=1)
    frame(.05)


@art
def way_topology():
    """Unbroken Line: they stand side by side, and one line of light runs through all of them and through the crest between."""
    scene('topology', sky=.8, dark=.85, at=(4, 6, -1.4)); GRADE.update(BRIGHT); camera((-.9, -6.4, 1.35), (.15, 0, 1.95), lens=37, focus=(0, -.2, 1.8), f=6)
    c = badge('topology', (.12, -.75, 1.50), .86, face=-10, tilt=-4, spin=0, glow=.12)
    for x, y, t, f in ((-1.62, .35, .35, 52), (1.72, .55, .5, 46)): h = hero('torulon', 'attack', t, face=f, size=1.28, glow=.5); stand(h, x, y, 1.10 + .22 * (x + 1.7))
    p = curve([(-4.4, -.4, 1.75), (-1.65, .40, 2.15), (-.8, .0, 2.12), (.1, -.30, 2.15), (.9, .05, 2.45), (1.75, .60, 2.80), (4.6, 1.6, 3.6)], 90)
    for r, cc, pw, al in ((.055, '#eafffa', 4, 1), (.13, '#3dffc0', 2.6, .75), (.24, '#3de0c8', 1.6, .30)): bare(tube(p, r, shine(cc, pw, al), 14))
    lamp('SUN', (-6, -11, 12), '#fff4f4', 2.0, to=(0, 0, 0)); lamp('AREA', (-3.5, -5, 4.6), '#ffffff', 4.2, to=(0, 0, 1.7), size=2); lamp('AREA', (3, 4, 4), '#a890ff', 5, to=(.5, 0, 1.8), size=1.6); [lamp('POINT', q, '#a8ffe6', .5, size=.3) for q in ((-1.6, -1.5, 1.9), (2.2, .4, 2.3))]
    frame(.10)


@art
def sign_topology():
    """Inside Out: the band with one side sinks over the rival's knight; what it has passed is turned inside out, light is dark, front is back."""
    # The two halves are never exactly alike in size: rays would skip the one behind the other.
    scene('topology', sky=.7, dark=.7, at=(-3, 8, -1.2)); GRADE.update(BRIGHT); camera((.6, -5.0, 1.15), (.12, 0, 1.75), lens=38, focus=(0, -.2, 1.9), f=6, roll=4)
    at, n = V3((.0, 0, 1.62)), Euler((math.radians(25), 0, math.radians(-42))).to_matrix() @ V3((0, 0, 1)); a, b = (hero(VICTIM, 'attack', POSE, face=TURN, size=k, glow=.3, dark=1.1) for k in (1.72, 1.738)); own(a); own(b); [stand(q, .0, .0, -.25) for q in (a, b)]; halve(a, at, -n, '#d8c6ff', 3.0); turned_out(b); halve(b, at, n, '#ffffff', 5.0)
    loop(at, 1.50, .30, .07, face=-42, tilt=25, mat=netted('#b49cf8', '#ffffff', .5, glow='#8a68f0', power=.30)); lamp('POINT', at + V3((0, -1.2, .1)), '#d8c8ff', .6, size=.5)
    t = hero('trefyrn', 'attack', .8, face=-12, size=1.25, glow=.15, dark=.8); stand(t, 1.9, 4.6, 1.2)
    lamp('SUN', (-6, -11, 12), '#fff4f4', 1.6, to=(0, 0, 0)); lamp('AREA', (-3.5, -4.5, 4.0), '#fff6ea', 4.0, to=(0, 0, 1.6), size=1.6); lamp('AREA', (2.5, 2.5, 4), '#a890ff', 7, to=(0, 0, 1.9), size=1.4)
    frame(.08)


# ------------------------------------------------------------------ Starship
@art
def field_starship():
    """Hallowed Ground: little Vigilette over the flight deck, and in the burning gas behind the runway the flagship of the fleet."""
    scene('starship', sky=1.0, dark=1.0); GRADE.update(BRIGHT); trim(lambda x, y, z: not (z > 2.5 and y > 16)); camera((1.2, -9.4, 1.0), (.2, 0, 3.9), lens=27, focus=(-1.4, -4.6, 1.6), f=9)
    h = hero('vigilette', 'idle', .6, face=30, size=1.45, glow=.9); stand(h, -.75, -4.4, .75)
    b = hero('dawnkeel', 'attack', .7, face=-34, size=8.6, glow=1.2, tilt=(24, 0)); veil(b, '#f0823a', .42, .9); stand(b, 6.0, 38, 11.6); lamp('AREA', (-12, 14, 26), '#fff0d8', 90, to=(4.6, 38, 14), size=8)
    lamp('SUN', (-6, -11, 12), '#fff2e2', 2.8, to=(0, 0, 0)); lamp('AREA', (-5, -8, 5), '#ffffff', 4, to=(-1.7, -4.3, 1.4), size=2); lamp('AREA', (1.5, -1.5, 3.5), '#ffa050', 5, to=(-1.7, -4.3, 1.6), size=1)
    frame(.05)


@art
def way_starship():
    """Full Broadside: two ships lie side by side and fire at once; the rays pass on both sides of the crest and come at us."""
    scene('starship', sky=.85, dark=.8, at=(0, 8, -3.5), turn=150); GRADE.update(BRIGHT); trim(lambda x, y, z: False); camera((-.9, -6.2, 1.2), (.25, 0, 2.1), lens=36, focus=(0, -.4, 2.1), f=7, roll=-5)
    c = badge('starship', (-.42, -1.3, 1.70), .80, face=-14, tilt=-4, spin=0)
    for s, x, y, z, f, k in (('corvantis', 1.55, 1.2, 2.75, -28, 1.1), ('bombarque', 2.7, 1.0, .95, -34, .95)): h = hero(s, 'attack', .5, face=f, size=k, glow=.7); stand(h, x, y, z)
    for a, b, r, cc in (((.95, -.2, 3.15), (-3.1, -5.2, 1.35), .20, '#ff9a3c'), ((1.85, -.6, 1.35), (-1.6, -5.4, .55), .18, '#5ab8ff')): bar(a, b, r, cc)
    lamp('AREA', (-4, -4.5, 5), '#ffffff', 5.0, to=(.5, 0, 2.2), size=2); lamp('AREA', (4, 3, 5), '#ffa050', 8, to=(1, 1, 2.4), size=1.6); lamp('POINT', (.0, -1.9, 2.8), '#ffb060', .5, size=.3)
    frame(.09)


@art
def sign_starship():
    """Shields Up: the blow of the rival bursts on the blue shell, and under it nobody even blinks."""
    scene('starship', sky=.75, dark=.7, at=(0, 6, -3.2), turn=20); GRADE.update(BRIGHT); trim(lambda x, y, z: z < 1.5 and y < 30); camera((-1.0, -7.2, .9), (.1, 0, 1.95), lens=36, focus=(0, -.6, 1.6), f=7, roll=5)
    h = hero('dawnkeel', 'defend', .9, face=-30, size=.86, glow=.8); stand(h, -.15, .1, .75); v = hero('vigilette', 'defend', .7, face=-26, size=.62, glow=.8); stand(v, .85, -1.0, .45); mid, r = V3((-.2, 0, 1.55)), 2.25; bubble(mid, r)
    d = V3((.60, -.66, .52)).normalized(); hit = mid + d * r; q = d.to_track_quat('Z', 'Y').to_matrix()
    for k, (a, w, pw, al) in enumerate(((.24, .05, 2.4, .8), (.46, .04, 1.4, .5), (.72, .03, .9, .3))): bare(tube([mid + q @ V3((math.sin(a) * math.cos(t), math.sin(a) * math.sin(t), math.cos(a))) * (r + .01) for t in np.linspace(0, TAU, 80)], w, shine('#d6f4ff', pw, al), 8))
    far = hit + V3((2.6, 1.0, 2.5)); sweep([far, hit + (far - hit) * .5, hit + d * .08], [1.5, 1.0, .5], '#ff6a1e', 3.2, '#ffe0a0', seed=3, streak=.12); sweep([hit + d * .1, hit + V3((-.7, -.2, .85)), hit + V3((-1.9, .1, .95))], [.3, .7, .5], '#ff8a3c', 2.2, '#ffe8c0', seed=5, streak=.12); sweep([hit + d * .1, hit + V3((.55, .1, -.9)), hit + V3((.45, .5, -2.0))], [.3, .6, .4], '#ff8a3c', 2.2, '#ffe8c0', seed=6, streak=.12)
    rocks(22, hit + d * .25, 1.5, .11, mat=solid('#4a3a44', .8), seed=4, lo=-9, away=d * 1.4 + V3((0, 0, .2))); halo(hit + d * .1, 1.25, '#ffa050', 1.7, 1.8)
    lamp('AREA', (-4, -5, 5), '#ffffff', 5.0, to=(0, 0, 1.4), size=2); lamp('AREA', (3.5, 3.5, 4.5), '#7cc4ff', 7, to=(0, 0, 1.7), size=1.6); lamp('POINT', hit + d * .5, '#ff9a50', 1.0, size=.3)
    frame(.08, -.05)
