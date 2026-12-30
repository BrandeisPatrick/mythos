"""Illustrations for spells, traps and deck powers: our own monsters in the middle of a deed, on their own battlegrounds, lit like a film.
  /opt/blender-venv/bin/python blender/art.py <name> [...] [spp=96 w=700 out=folder draft=1]   -> assets/spells/<name>.webp
  ... alone=1   -> build/alone/<name>.png: only the figures, same camera, same light, clear background (alone=2: with the fire and light that belong to them, see front())
A picture is a function decorated with @art in here or in blender/art_*.py. Rules: one deed, one hero, one main colour with one warm or cold
opposite; the light comes from the deed itself; something in front (blurred), the hero in the middle, a place behind it; the lower quarter
stays quiet, the card's name and keyword cover it. Units as in the game: a small monster is about 2 high, a boss 3 to 4. x right, y away, z up.
"""
import glob
import importlib
import json
import math
import os
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from battle import nodes, rgb, setup  # noqa: E402

ROOT = os.path.join(HERE, '..')
ARTS, TAU, rnd = {}, 2 * math.pi, np.random.RandomState(7)
OPT = {'spp': 96, 'w': 700, 'out': '', 'draft': 0, 'alone': 0}
GRADE = {}


def art(f):
    ARTS[f.__name__] = f
    return f


# ------------------------------------------------------------------ place
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def stage(deck=None, sky=1.0, turn=0, at=(0, 0, 0), dark=1.0, keep=('floor', 'land', 'prop')):
    """An empty scene, or the battleground of a deck. sky: how bright; dark: multiplies the ground's own colours."""
    if deck == 'trooper': keep += ('sway',)                       # the cloths of its banners: bare, the poles stand there like crosses
    bpy.ops.wm.read_factory_settings(use_empty=True)
    GRADE.clear()
    GRADE.update(bloom=.38, glow=1.1, vignette=.45, contrast=1.06, sat=1.0, tint=None, lift=0.0, finish=1.0, shadow='#16204a', light='#ffe2b0')
    sc = bpy.context.scene
    sc.world = w = bpy.data.worlds.new('w')
    nt, N, L = nodes(w)
    bg = next((n for n in nt.nodes if n.type == 'BACKGROUND'), None) or N('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = sky
    if deck:
        folder = os.path.join(ROOT, 'assets', 'grounds', deck)
        e, m, t = N('ShaderNodeTexEnvironment'), N('ShaderNodeMapping'), N('ShaderNodeTexCoord')
        e.image = bpy.data.images.load(os.path.abspath(os.path.join(folder, 'sky.webp')))
        m.inputs['Rotation'].default_value[2] = math.radians(turn)
        L(t.outputs['Generated'], m.inputs[0]); L(m.outputs[0], e.inputs[0]); L(e.outputs[0], bg.inputs['Color'])
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(folder, 'ground.glb'))
        for o in set(bpy.data.objects) - before:
            if o.type == 'MESH' and not any(o.name.startswith(k) for k in keep) or o.name.startswith('Icosphere'):
                bpy.data.objects.remove(o)
            elif o.parent is None:
                o.location += Vector(at)
        for mt in bpy.data.materials:
            p = next((n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if mt.node_tree else None
            if p:
                p.inputs['Roughness'].default_value = .62
                tint(mt, dark)
    else:
        bg.inputs['Color'].default_value = rgb('#0b0d1a')
    return bg


def tint(m, k):
    """Darkens (or brightens) whatever feeds a material's colour."""
    if k == 1:
        return
    nt, N, L = nodes(m)
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for s in ('Base Color', 'Emission Color'):
        if p.inputs[s].is_linked:
            src, v = p.inputs[s].links[0].from_socket, N('ShaderNodeVectorMath')
            v.operation = 'MULTIPLY'; v.inputs[1].default_value = (k,) * 3 if np.isscalar(k) else rgb(k)[:3]
            L(src, v.inputs[0]); L(v.outputs[0], p.inputs[s])


def backdrop(low, high, mid=None):
    """A plain painted sky, without a battleground."""
    nt, N, L = nodes(bpy.context.scene.world)
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    t, s, r = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB')
    L(t.outputs['Generated'], s.inputs[0]); L(s.outputs['Z'], r.inputs[0]); L(r.outputs[0], bg.inputs['Color'])
    e = r.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.0, .8, rgb(low), rgb(high)
    if mid:
        x = e.new(.25); x.color = rgb(mid)


# ------------------------------------------------------------------ actors
UNPACK = '''import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dequantize } from '@gltf-transform/functions'; import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }), d = await io.read(process.argv[1]); await d.transform(dequantize());
for (const e of d.getRoot().listExtensionsUsed()) if (/meshopt|quantization/.test(e.extensionName)) e.dispose(); await io.write(process.argv[2], d);'''


def figure(slug):
    """The file of a monster. Many large files (<slug>.glb) in the repository are older than what the game shows, or missing: then the game's own light file
    is unpacked into build/plain and used instead, without the vertex colours (they tell the game how a cloth is woven, they are no paint)."""
    big = os.path.join(ROOT, 'assets', 'monsters', slug, slug + '.glb')
    sys.path.insert(0, os.path.join(HERE, '..', 'tools')); from stale import stale
    if os.path.exists(big) and (os.path.basename(os.path.normpath(ROOT)) in ('plain', 'unpacked') or not stale(slug)): return big
    code = UNPACK.replace('await io.write', "for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) if (p.getAttribute('COLOR_0')) p.setAttribute('COLOR_0', null); await io.write")
    light, out = big[:-4] + '_web.glb', os.path.join(HERE, '..', 'build', 'fresh', slug + '.glb'); os.makedirs(os.path.dirname(out), exist_ok=True)
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(light): subprocess.run(['node', '--input-type=module', '-e', code, os.path.abspath(light), os.path.abspath(out)], check=True, cwd=os.path.abspath(os.path.join(HERE, '..')))
    return out


def hero(slug, clip='idle', t=0.0, at=(0, 0, 0), face=0, size=1.0, fx=False, tilt=(0, 0), ghost=None, dark=1.0, glow=.8, wear=1.0):
    """A monster from the game's own file, held at second t of a clip. face: 0 looks at the viewer (towards -y), 90 to the right.
    ghost: a colour, for a spirit that is seen through. dark: multiplies its colours (for a silhouette in front).
    glow: strength of its shining parts (the spell is the light, not they). wear: how much its surfaces have lived, 0 = factory new."""
    seen_o, seen_a, seen_m = set(bpy.data.objects), set(bpy.data.actions), set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=figure(slug))
    new = [o for o in bpy.data.objects if o not in seen_o]
    acts = {a.name.split('.')[0].split('_')[0]: a for a in bpy.data.actions if a not in seen_a}
    root = link(bpy.data.objects.new(slug, None))
    for o in list(new):
        if o.name.startswith('Icosphere'):
            bpy.data.objects.remove(o); new.remove(o)
        elif o.parent is None:
            o.parent = root
    root.location, root.scale = at, (size,) * 3
    root.rotation_euler = Euler((math.radians(tilt[0]), math.radians(tilt[1]), math.radians(face)))
    rig = next(o for o in new if o.type == 'ARMATURE')
    ad = rig.animation_data
    ad.action = None
    for k in list(ad.nla_tracks):
        ad.nla_tracks.remove(k)
    tr = ad.nla_tracks.new()
    a, f = acts[clip], t * bpy.context.scene.render.fps
    st = tr.strips.new('pose', 0, a)
    st.action_frame_start, st.action_frame_end, st.extrapolation = f, f + 1, 'HOLD'
    body = [o for o in new if o.type == 'MESH' and '_fx' not in o.name]
    for o in new:
        if o.type == 'MESH' and '_fx' in o.name:
            o.visible_shadow = False
            if not fx:
                o.hide_render = True
    for m in set(bpy.data.materials) - seen_m:
        dress(m, ghost, dark, glow, wear * size)
    bpy.context.view_layer.update()
    return {'root': root, 'rig': rig, 'body': body, 'fx': [o for o in new if o.type == 'MESH' and '_fx' in o.name]}


KIND = {'metal': (.95, .22, 0), 'gem': (.1, .06, 1), 'bone': (0, .36, .3), 'skin': (0, .42, .25), 'cloth': (0, .72, 0), 'hair': (0, .38, .1), 'face': (0, .5, 0)}


def dress(m, ghost=None, dark=1.0, glow=.8, wear=1.0):
    nt, N, L = nodes(m)
    p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not p:
        return
    k = m.name.split(':')[0].split('|')[0].split('.')[0]
    if k in KIND:
        for i, v in zip(('Metallic', 'Roughness', 'Coat Weight'), KIND[k]):
            for l in list(p.inputs[i].links):
                nt.links.remove(l)
            p.inputs[i].default_value = v
    if k == 'glow':
        p.inputs['Emission Strength'].default_value = glow
        if not p.inputs['Emission Color'].is_linked and p.inputs['Base Color'].is_linked:
            L(p.inputs['Base Color'].links[0].from_socket, p.inputs['Emission Color'])
    tint(m, dark)
    if wear and k not in ('glow', 'gem', 'fx', 'hair'):
        age(m, p, wear, k)
    m.cycles.emission_sampling = 'NONE'
    if ghost and k != 'fx':
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        lw, e, t, x, r = N('ShaderNodeLayerWeight'), N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeMath')
        lw.inputs[0].default_value = .35
        r.operation = 'POWER'; r.inputs[1].default_value = 3
        e.inputs[0].default_value, e.inputs[1].default_value = rgb(ghost), 1.4
        L(lw.outputs['Facing'], r.inputs[0]); L(r.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs['Surface'])


def age(m, p, k=1.0, kind=''):
    """A surface that has lived: fine bumps, uneven colour and gloss, worn light edges, dark hollows; no lacquer."""
    nt, N, L = nodes(m)
    tc, big, fine = N('ShaderNodeTexCoord'), N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise')
    for n, sc, d in ((big, 2.6, 5), (fine, 26 if kind != 'metal' else 38, 6)):
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = sc, d, .62
        L(tc.outputs['Object'], n.inputs['Vector'])
    geo, edge = N('ShaderNodeNewGeometry'), N('ShaderNodeMapRange')
    edge.inputs['From Min'].default_value, edge.inputs['From Max'].default_value = .44, .56
    edge.inputs['To Min'].default_value, edge.inputs['To Max'].default_value = 1 - .38 * k, 1 + .42 * k
    L(geo.outputs['Pointiness'], edge.inputs['Value'])
    spot = N('ShaderNodeMapRange'); spot.inputs['From Min'].default_value, spot.inputs['From Max'].default_value = .3, .7
    spot.inputs['To Min'].default_value, spot.inputs['To Max'].default_value = 1 - .2 * k, 1 + .14 * k
    L(big.outputs[0], spot.inputs['Value'])
    both = N('ShaderNodeMath'); both.operation = 'MULTIPLY'; L(edge.outputs[0], both.inputs[0]); L(spot.outputs[0], both.inputs[1])
    c = p.inputs['Base Color']; mul = N('ShaderNodeVectorMath'); mul.operation = 'SCALE'
    if c.is_linked:
        L(c.links[0].from_socket, mul.inputs[0])
    else:
        mul.inputs[0].default_value = tuple(c.default_value)[:3]
    L(both.outputs[0], mul.inputs['Scale']); L(mul.outputs[0], c)
    r = p.inputs['Roughness']
    if not r.is_linked:
        g = N('ShaderNodeMapRange'); v = r.default_value
        g.inputs['From Min'].default_value, g.inputs['From Max'].default_value = .3, .7
        g.inputs['To Min'].default_value, g.inputs['To Max'].default_value = max(v - .1 * k, .05), min(v + .2 * k, 1)
        L(fine.outputs[0], g.inputs['Value']); L(g.outputs[0], r)
    b = N('ShaderNodeBump'); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = min(.32 * k, 1) * (.45 if kind == 'metal' else 1), .02
    L(fine.outputs[0], b.inputs['Height'])
    if p.inputs['Normal'].is_linked:
        L(p.inputs['Normal'].links[0].from_socket, b.inputs['Normal'])
    L(b.outputs[0], p.inputs['Normal'])
    p.inputs['Coat Weight'].default_value = 0


def spot_of(h, name):
    """Where a bone of a hero is in the world just now (part of its name is enough)."""
    rig = h['rig']
    bpy.context.view_layer.update()
    e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    b = next(b for b in e.pose.bones if name in b.name)
    return rig.matrix_world @ b.tail


def box_of(h):
    """The lowest and the highest corner of a hero as it stands."""
    dg, lo, hi = bpy.context.evaluated_depsgraph_get(), np.full(3, 1e9), np.full(3, -1e9)
    for o in h['body']:
        e = o.evaluated_get(dg)
        co = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation)
        lo, hi = np.minimum(lo, co.min(0)), np.maximum(hi, co.max(0))
    return Vector(lo), Vector(hi)


# ------------------------------------------------------------------ light, camera, air
def lamp(kind, at, color='#ffffff', power=1.0, to=None, size=1.0, angle=45, blend=.6, shadow=True):
    """kind SUN (power 1 to 6), AREA, SPOT or POINT (power in hundreds of watts)."""
    d = bpy.data.lights.new(kind, kind)
    d.energy, d.color, d.use_shadow = power if kind == 'SUN' else power * 100, rgb(color)[:3], shadow
    if kind == 'AREA':
        d.size = size
    elif kind == 'SUN':
        d.angle = size * .1
    else:
        d.shadow_soft_size = size
    if kind == 'SPOT':
        d.spot_size, d.spot_blend = math.radians(angle), blend
    o = link(bpy.data.objects.new(kind, d))
    o.location = at
    if to is not None:
        o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    return o


def camera(eye, look, lens=32, focus=None, f=2.0, roll=0):
    c = bpy.data.cameras.new('cam')
    o = link(bpy.data.objects.new('cam', c))
    o.location = eye
    o.rotation_euler = ((Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')).to_euler()
    c.lens, c.sensor_width, c.sensor_fit, c.clip_end = lens, 36, 'VERTICAL', 400
    c.sensor_height = 36
    if focus is not None:
        c.dof.use_dof, c.dof.aperture_fstop = True, f * .1  # the scene is small: a wide opening gives a soft front and back
        c.dof.focus_distance = (Vector(focus) - Vector(eye)).length
    bpy.context.scene.camera = o
    return o


def mist(density=.02, color='#ffffff', lo=(-30, -20, 0), hi=(30, 40, 12), glow=None, fade=True):
    """Air one can see: lamps draw rays in it."""
    lo, hi = Vector(lo), Vector(hi)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(lo + hi) / 2)
    o = bpy.context.object
    o.scale = hi - lo
    m = bpy.data.materials.new('mist'); o.data.materials.append(m)
    nt, N, L = nodes(m)
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or N('ShaderNodeOutputMaterial')
    for l in list(out.inputs['Surface'].links):
        nt.links.remove(l)
    v = N('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value, v.inputs['Density'].default_value, v.inputs['Anisotropy'].default_value = rgb(color), density, .35
    if glow:
        v.inputs['Emission Color'].default_value, v.inputs['Emission Strength'].default_value = rgb(glow), density * .5
    if fade:  # thinner with height, uneven
        t, s, r, n, k = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeTexNoise'), N('ShaderNodeMath')
        L(t.outputs['Generated'], s.inputs[0]); L(s.outputs['Z'], r.inputs['Value'])
        r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = density * 2, density * .15
        L(t.outputs['Object'], n.inputs['Vector']); n.inputs['Scale'].default_value = 7
        k.operation = 'MULTIPLY'; L(r.outputs[0], k.inputs[0]); L(n.outputs[0], k.inputs[1]); L(k.outputs[0], v.inputs['Density'])
    L(v.outputs[0], out.inputs['Volume'])
    return o


# ------------------------------------------------------------------ stuff that flies and shines
def shine(color, power=6.0, alpha=1.0, name='shine'):
    m = bpy.data.materials.new(name)
    nt, N, L = nodes(m)
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out, e = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission')
    e.inputs[0].default_value, e.inputs[1].default_value = rgb(color), power
    if alpha < 1:
        t, x = N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader')
        x.inputs[0].default_value = alpha
        L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0])
    else:
        L(e.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


def solid(color, rough=.6, metal=0.0, glow=None, power=2.0):
    m = bpy.data.materials.new('solid')
    nt, N, L = nodes(m)
    p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = rgb(color), rough, metal
    if glow:
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = rgb(glow), power
    return m


def mesh(verts, faces, mat, smooth=True, name='thing'):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.materials.append(mat)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    return link(bpy.data.objects.new(name, me))


def sparks(n, lo, hi, color, size=.009, power=9, stretch=1.0, towards=(0, 0, 1), spread=.4, seed=1, near=3.2):
    """Embers, dust, drops of light in a box; stretch makes streaks along a direction. Call it after camera(): none come nearer than `near`."""
    r = np.random.RandomState(seed)
    P = r.uniform(lo, hi, (n, 3))
    if bpy.context.scene.camera:
        P = P[np.linalg.norm(P - np.array(bpy.context.scene.camera.location), axis=1) > near]
    S = size * np.exp(r.normal(0, .55, n))
    V, F = [], []
    for p, s in zip(P, S):
        d = np.array(towards, float) + r.normal(0, spread, 3); d /= np.linalg.norm(d) + 1e-9
        a = np.cross(d, (.3, .8, .5)); a /= np.linalg.norm(a) + 1e-9
        b, i = np.cross(d, a), len(V)
        V += [p + d * s * stretch, p - d * s * stretch, p + a * s, p - a * s, p + b * s, p - b * s]
        F += [(i + x, i + y, i + z) for x, y, z in ((0, 2, 4), (0, 4, 3), (0, 3, 5), (0, 5, 2), (1, 4, 2), (1, 3, 4), (1, 5, 3), (1, 2, 5))]
    return mesh(V, F, shine(color, power), False, 'sparks')


def tube(path, radius, mat, n=16):
    """radius: a number or one for each point."""
    P = [Vector(p) for p in path]
    R = [radius] * len(P) if np.isscalar(radius) else list(radius)
    V, F = [], []
    up = Vector((.13, .27, .95))
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        a = d.cross(up).normalized(); b = d.cross(a)
        V += [p + (a * math.cos(q) + b * math.sin(q)) * R[i] for q in (TAU * k / n for k in range(n))]
    for i in range(len(P) - 1):
        for k in range(n):
            F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    return mesh(V, F, mat, name='tube')


def beam(a, b, r, color, power=8, core='#ffffff'):
    """A ray with a hot core and a soft hull."""
    a, b = Vector(a), Vector(b)
    tube([a, b], r * .35, shine(core, power))
    for k, al in ((.7, .30), (1.0, .16), (1.5, .07)):
        tube([a, b], r * k, shine(color, power * .55, al))


def bolt(a, b, color, r=.03, power=14, rough=.22, forks=3, seed=1, steps=14):
    g = np.random.RandomState(seed)
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    path = [a + (b - a) * k / steps + (g.normal(0, rough * L / steps * 1.6, 3) if 0 < k < steps else 0) for k in range(steps + 1)]
    tube(path, [r * (1 - .6 * k / steps) for k in range(steps + 1)], shine('#ffffff', power), 6)
    tube(path, [r * 2.4 * (1 - .6 * k / steps) for k in range(steps + 1)], shine(color, power * .6, .35), 8)
    for _ in range(forks):
        k = g.randint(2, steps - 2)
        d = (b - a) / L + g.normal(0, .7, 3)
        bolt(path[k], path[k] + d * L * g.uniform(.15, .32), color, r * .5, power * .8, rough * 1.3, 0, g.randint(1 << 30), 7)


def orb(at, r, color, power=10, core='#ffffff'):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=at, segments=48, ring_count=24)
    o = bpy.context.object
    m = shine(color, power)
    nt, N, L = nodes(m)
    e = next(n for n in nt.nodes if n.type == 'EMISSION')
    lw, x = N('ShaderNodeLayerWeight'), N('ShaderNodeValToRGB')
    L(lw.outputs['Facing'], x.inputs[0]); L(x.outputs[0], e.inputs[0])
    x.color_ramp.elements[0].color, x.color_ramp.elements[1].color = rgb(core), rgb(color)
    x.color_ramp.elements[1].position = .55
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def halo(at, r, color, power=3.0, soft=2.0):
    """A soft round glow that always faces the camera (call it after camera())."""
    cam = bpy.context.scene.camera
    bpy.ops.mesh.primitive_plane_add(size=2 * r, location=at)
    o = bpy.context.object
    o.rotation_euler = cam.rotation_euler
    m = bpy.data.materials.new('halo'); o.data.materials.append(m)
    nt, N, L = nodes(m)
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out, e, t, x, c, v, k = (N('ShaderNode' + s) for s in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'AddShader', 'TexCoord', 'VectorMath', 'Math'))
    v.operation = 'LENGTH'; L(c.outputs['Object'], v.inputs[0])
    mr = N('ShaderNodeMapRange'); L(v.outputs['Value'], mr.inputs['Value'])
    mr.inputs['From Max'].default_value, mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = r, 1, 0
    k.operation = 'POWER'; L(mr.outputs[0], k.inputs[0]); k.inputs[1].default_value = soft
    s = N('ShaderNodeMath'); s.operation = 'MULTIPLY'; L(k.outputs[0], s.inputs[0]); s.inputs[1].default_value = power
    e.inputs[0].default_value = rgb(color)
    L(s.outputs[0], e.inputs[1]); L(t.outputs[0], x.inputs[0]); L(e.outputs[0], x.inputs[1]); L(x.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


def medal(deck, at, size=1.0, face=0, tilt=0, glow=0.0):
    """The deck's emblem as a heavy round medal standing upright; face 0 looks at the viewer. glow lights the emblem from inside."""
    at = Vector(at)
    turn = Euler((math.radians(90 + tilt), 0, math.radians(face)))
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=size * .97, depth=size * .16, location=at, rotation=turn)
    body = bpy.context.object; body.data.materials.append(solid('#8a6a3c', .3, .9))
    b = body.modifiers.new('b', 'BEVEL'); b.width, b.segments = size * .05, 4
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_plane_add(size=2 * size * 1.02, location=at + turn.to_matrix() @ Vector((0, 0, size * .085)), rotation=turn)
    o = bpy.context.object
    m = bpy.data.materials.new('medal'); o.data.materials.append(m)
    nt, N, L = nodes(m)
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    im = N('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath(os.path.join(ROOT, 'assets', 'ui', f'emblem_{deck}.webp')))
    L(im.outputs['Color'], p.inputs['Base Color']); L(im.outputs['Alpha'], p.inputs['Alpha'])
    p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value = .35, .34
    if glow:
        L(im.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow
    return o


def sweep(path, width, color, power=6.0, core=None, seed=1, streak=1.0, alpha=1.0, turn=0.0, n=96):
    """A broad band of light along a few points: soft at its sides, streaked along its length, thin at both ends. The big gesture of a
    spell; two to four are enough. It faces the camera (call camera() first), turn twists it. width: a number or one for each point."""
    P = [Vector(p) for p in path]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    W = [width] * len(P) if np.isscalar(width) else list(width)
    eye = bpy.context.scene.camera.location if bpy.context.scene.camera else Vector((0, -6, 2))
    pts, wid = [], []
    for i in range(n + 1):
        u = i / n * (len(P) - 1); j = min(int(u), len(P) - 2); t = u - j; a, b, c, d = Q[j:j + 4]
        pts.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); wid.append(W[j] * (1 - t) + W[j + 1] * t)
    V, F, UV = [], [], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized(); a = d.cross(eye - p).normalized()
        a = Matrix.Rotation(math.radians(turn), 3, d) @ a
        for k in range(9):
            q = k / 8 * 2 - 1; V.append(p + a * q * wid[i] / 2 + d.cross(a) * (1 - q * q) * wid[i] * .12); UV.append((i / n, k / 8))
    for i in range(n):
        F += [(i * 9 + k, i * 9 + k + 1, i * 9 + k + 10, i * 9 + k + 9) for k in range(8)]
    m = shine(color, power, .5, 'sweep'); nt, N, L = nodes(m)
    e = next(x for x in nt.nodes if x.type == 'EMISSION'); mix = next(x for x in nt.nodes if x.type == 'MIX_SHADER')
    o = mesh(V, F, m, name='sweep'); o.visible_shadow = False
    lay = o.data.uv_layers.new(name='uv')
    for l in o.data.loops:
        lay.data[l.index].uv = UV[l.vertex_index]
    uv, sp, st, ns = N('ShaderNodeUVMap'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapping'), N('ShaderNodeTexNoise')
    uv.uv_map = 'uv'; L(uv.outputs[0], sp.inputs[0]); L(uv.outputs[0], st.inputs[0])
    st.inputs['Location'].default_value, st.inputs['Scale'].default_value = (seed * 3.7, seed * 1.3, 0), (1.6, 9 * streak, 1)
    ns.inputs['Scale'].default_value, ns.inputs['Detail'].default_value = 1, 4; L(st.outputs[0], ns.inputs['Vector'])

    def ramp(src, *pts):
        r = N('ShaderNodeValToRGB'); c = r.color_ramp; c.interpolation = 'EASE'
        for i, (x, v) in enumerate(pts):
            q = c.elements[i] if i < 2 else c.elements.new(x); q.position, q.color = x, (v, v, v, 1)
        L(src, r.inputs[0]); return r.outputs[0]

    def times(a, b):
        r = N('ShaderNodeMath'); r.operation = 'MULTIPLY'; L(a, r.inputs[0])
        if isinstance(b, float):
            r.inputs[1].default_value = b
        else:
            L(b, r.inputs[1])
        return r.outputs[0]
    side = ramp(sp.outputs[1], (0, 0), (1, 0), (.5, 1)); ends = ramp(sp.outputs[0], (0, 0), (1, 0), (.22, 1), (.7, 1)); grain = ramp(ns.outputs[0], (.34, .12), (.66, 1))
    L(times(times(times(side, ends), grain), float(alpha)), mix.inputs[0])
    if core:
        c = N('ShaderNodeMix'); c.data_type = 'RGBA'; c.inputs[6].default_value, c.inputs[7].default_value = rgb(color), rgb(core)
        L(times(ramp(sp.outputs[1], (.3, 0), (.7, 0), (.5, 1)), grain), c.inputs[0]); L(c.outputs[2], e.inputs[0])
    return o


def ringwave(at, r, color, width=.12, power=8, wobble=.0, seed=1, n=160, alpha=.9):
    g = np.random.RandomState(seed)
    ph = g.uniform(0, TAU, 4)
    path = [(at[0] + (r + wobble * sum(math.sin((k + 2) * a + ph[k]) for k in range(4)) / 4) * math.cos(a), at[1] + (r + wobble * sum(math.sin((k + 2) * a + ph[k]) for k in range(4)) / 4) * math.sin(a), at[2]) for a in (TAU * q / n for q in range(n + 1))]
    return tube(path, width, shine(color, power, alpha), 8)


def rocks(n, at, reach, size=.2, up=1.0, mat=None, seed=1, lo=0.0, away=None):
    """Broken stone thrown out from a point: the farther, the smaller. away: a direction it favours."""
    g = np.random.RandomState(seed)
    mat = mat or solid('#4b4038', .85)
    V, F = [], []
    ico = [(-.526, 0, .851), (.526, 0, .851), (-.526, 0, -.851), (.526, 0, -.851), (0, .851, .526), (0, .851, -.526), (0, -.851, .526), (0, -.851, -.526), (.851, .526, 0), (-.851, .526, 0), (.851, -.526, 0), (-.851, -.526, 0)]
    tri = [(0, 4, 1), (0, 9, 4), (9, 5, 4), (4, 5, 8), (4, 8, 1), (8, 10, 1), (8, 3, 10), (5, 3, 8), (5, 2, 3), (2, 7, 3), (7, 10, 3), (7, 6, 10), (7, 11, 6), (11, 0, 6), (0, 1, 6), (6, 1, 10), (9, 0, 11), (9, 11, 2), (9, 2, 5), (7, 2, 11)]
    for _ in range(n):
        d = g.normal(0, 1, 3); d[2] = abs(d[2]) * up
        if away is not None:
            d = d * .7 + np.array(away) * 1.2
        d /= np.linalg.norm(d); q = g.uniform(.12, 1) ** .7
        p = np.array(at) + d * reach * q; p[2] = max(p[2], lo)
        s = size * g.uniform(.35, 1.5) * (1.25 - .7 * q)
        R = np.array(Euler(g.uniform(0, TAU, 3)).to_matrix()); st = g.uniform(.55, 1.35, 3); i = len(V)
        V += [tuple(p + R @ (np.array(c) * st * s * g.uniform(.72, 1.15))) for c in ico]
        F += [tuple(i + k for k in f) for f in tri]
    return mesh(V, F, mat, False, 'rocks')


def flame(at, h, w, color, tip=None, power=7, tongues=9, seed=1):
    """A fire: thin tongues of light behind and through each other."""
    g = np.random.RandomState(seed)
    for k in range(tongues):
        a, q, hh = g.uniform(0, TAU), g.uniform(0, 1) ** .6, h * g.uniform(.45, 1.0)
        x, y, sw = at[0] + math.cos(a) * w * q, at[1] + math.sin(a) * w * q, g.uniform(-.5, .5) * w
        hh *= 1 - .45 * q
        path = [(x + sw * math.sin(3.1 * s + a) * s, y + sw * math.cos(2.3 * s + a) * s * .6, at[2] + hh * s) for s in np.linspace(0, 1, 12)]
        rad = [w * .30 * (1 - q * .35) * math.sin(math.pi * min(1, s * .86 + .14)) ** .8 * (1 - s) ** .35 + .002 for s in np.linspace(0, 1, 12)]
        tube(path, rad, shine(tip if tip and k % 3 == 0 else color, power * g.uniform(.6, 1.2), g.uniform(.35, .7)), 10)


def front(o, k=1):
    """Says that a thing belongs to the figures and not to the place (a pan, a light on a body): it stays when they are rendered alone. k 2: only their fire and light."""
    o['front'] = k; return o


def alone(k):
    """Hides the place from the camera, but not from the light: monsters and what is marked with front() up to k remain."""
    for o in bpy.data.objects:
        if o.type == 'MESH': o.visible_camera = o.visible_camera and (bool(o.find_armature()) or 0 < o.get('front', 0) <= k)
    bpy.context.scene.render.film_transparent = True


# ------------------------------------------------------------------ development
def develop(path, w, clear=False):
    """Linear light to a finished picture: a lens glow in three sizes, a filmic curve, colour, a darker rim."""
    from PIL import Image
    im = bpy.data.images.load(path)
    W, H = im.size
    a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a)
    seen = np.clip(a.reshape(H, W, 4)[::-1, :, 3:], 0, 1); a = np.maximum(a.reshape(H, W, 4)[::-1, :, :3], 0)
    if clear: a = np.where(seen > .004, a / np.maximum(seen, .004), 0)
    bpy.data.images.remove(im)

    def blur(x, s):
        n = int(s * 3); k = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * s * s)); k /= k.sum()
        for ax in (0, 1):
            x = np.apply_along_axis(lambda v: np.convolve(np.pad(v, n, mode='edge'), k, 'valid'), ax, x)
        return x
    lum = a.max(2, keepdims=True)
    hot = a * np.clip((lum - GRADE['glow']) / (lum + 1e-6), 0, 1)
    hot = np.minimum(hot, 12)
    q = 4
    small = hot[:H // q * q, :W // q * q].reshape(H // q, q, W // q, q, 3).mean((1, 3))
    sum_ = sum(blur(small, s * W / 700 / q) * k for s, k in ((7, .5), (24, .35), (70, .3)))
    up = np.stack([np.asarray(Image.fromarray(sum_[..., c].astype(np.float32)).resize((W, H), Image.BICUBIC)) for c in range(3)], 2)
    a = a + np.maximum(up, 0) * GRADE['bloom']
    if GRADE['tint']:
        a = a * np.array(rgb(GRADE['tint'])[:3])
    a = (a * (2.51 * a + .03)) / (a * (2.43 * a + .59) + .14)  # filmic: highlights roll off softly
    a = np.clip(a, 0, 1) ** (1 / 2.2)
    g = a.mean(2, keepdims=True)
    a = g + (a - g) * GRADE['sat']
    a = .5 + (a - .5) * GRADE['contrast'] + GRADE['lift']
    # The finish: clear light and dark at two sizes, calm shadows that are a little cool, lights a little warm, fine grain.
    k, lum3 = GRADE['finish'], np.array((.2126, .7152, .0722))
    if k:
        L = a @ lum3; u = W / 700
        d = .45 * (L - blur(L, 22 * u)) + .5 * (L - blur(L, 1.3 * u))
        a = a * (1 + k * np.clip(d / (L + .12), -.5, .7))[..., None]
        L = np.clip(a @ lum3, 0, 1)[..., None]
        a = L + (a - L) * (1 - k * (.12 - .22 * L))
        for c, q in ((GRADE['shadow'], .45 * (1 - L) ** 4), (GRADE['light'], .35 * L ** 1.5)):
            c = np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]); a = a + k * (c - c @ lum3) * q
        x = np.clip(a, 0, 1); a = x + k * .32 * (x * x * (3 - 2 * x) - x)
        a = a + (k * .02 * blur(np.random.RandomState(1).normal(0, 1, (H, W)), .7) * (1 - np.abs(2 * L[..., 0] - 1)))[..., None]
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
    a *= (1 - GRADE['vignette'] * np.clip((x * x + y * y) / 2, 0, 1) ** 1.3)[..., None]
    if clear: a = np.dstack([a, seen])
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))


def make(name):
    from PIL import Image
    f = ARTS[name]
    f()
    d = int(OPT['draft'])
    setup(18 if d else int(OPT['spp']))
    sc = bpy.context.scene
    sc.cycles.volume_bounces, sc.cycles.volume_step_rate, sc.cycles.max_bounces = 0, 2 if d else 1, 4
    sc.cycles.transparent_max_bounces = 32
    sc.view_settings.view_transform, sc.view_settings.exposure = 'Standard', 0
    r = sc.render
    r.image_settings.file_format, r.image_settings.color_depth = 'OPEN_EXR', '16'
    k = int(OPT['alone'])
    if k: r.image_settings.color_mode = 'RGBA'; alone(k)
    w = 350 if d else int(OPT['w'])
    r.resolution_x, r.resolution_y = w, round(w * 8 / 7)
    tmp = f'/tmp/art_{name}_{os.getpid()}.exr'
    r.filepath = tmp
    bpy.ops.render.render(write_still=True)
    im = develop(tmp, w, bool(k))
    if GRADE.get('flip'):  # a picture may be turned round left to right (only where no sign or letter gives it away)
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    os.remove(tmp)
    out = OPT['out'] or os.path.join(ROOT, *(('build', 'alone') if k else ('assets', 'spells')))
    os.makedirs(out, exist_ok=True)
    if k: im.save(os.path.join(out, name + '.png')); return print(f'{name} alone {im.size} -> {out}', flush=True)
    im.save(os.path.join(out, name + '.webp'), quality=84, method=6)
    print(f'{name} {im.size} -> {out}', flush=True)


# ------------------------------------------------------------------ the pictures
@art
def smite():
    """Star of Ruin: a burning star comes down on the strongest one, who lifts its hammer against it. (The example for sweep(), glow and a figure cut by the frame.)"""
    stage('arena', sky=.10, dark=.5)
    hero('gorrath', 'attack', .72, at=(-.62, .3, 0), face=30, size=1.0, glow=.5)
    camera((-.4, -3.3, .5), (.2, .3, 2.25), lens=30, focus=(-.4, -.2, 2.1), f=5, roll=-6)
    star = Vector((.98, -.15, 2.95)); away = Vector((.50, .30, .80)).normalized()
    orb(star, .42, '#ff9a3a', 7, '#fff3cf'); halo(star, 1.3, '#ff7a24', 1.0, 2.6)
    side = Vector((.8, 0, -.5))
    for k, (q, w, c, h) in enumerate(((0, .95, '#ff7a22', '#fff0c0'), (.4, .55, '#ff4a14', '#ffb45a'), (-.42, .6, '#ff5a18', '#ffc070'), (.12, .36, '#ffd27a', '#ffffff'))):
        sweep([star - away * .5 + side * q * .5, star + away * 1.5 + side * q * 1.0, star + away * 4.4 + side * q * 2.4 + Vector((0, 0, .25 * (k % 2)))], [w * .8, w * 1.1, w * .8], c, 5, h, seed=k + 1)
    lamp('POINT', star - away * .9 + Vector((-.1, -.5, 0)), '#ff9a48', 5, size=.35)
    lamp('AREA', (-4, -2.5, 2.4), '#5a74ff', 1.5, to=(-.5, .3, 2), size=2.5)
    lamp('AREA', (-3, 3.4, 4.4), '#8f7dff', 7, to=(-.5, .3, 2), size=1.5)
    rocks(8, (.9, -1.5, -.2), .9, .22, .5, solid('#1a1522', .9), 5)
    sparks(34, (-2, -1, 1), (3, 3, 4), '#ff9a40', .010, 9, 6, -away, .15, 4, near=2)
    mist(.008, '#8a86b8', hi=(30, 40, 14))


@art
def equip():
    """Oathbound Blade: the knight of the dawn holds up the sword, and the light takes its oath."""
    stage('myth', sky=.42, dark=.75)
    h = hero('solhart', 'attack', .55, at=(0, 0, 0), face=14, size=1.0)
    camera((-.9, -4.7, .85), (-.12, 0, 1.75), lens=39, focus=(-.1, -.4, 1.8), f=2.6, roll=6)
    lamp('SPOT', (1.2, 5.0, 7.5), '#ffd488', 34, to=(0, 0, 1.6), size=.3, angle=40)
    lamp('AREA', (-4.5, -3, 3.2), '#8fb4ff', 4.2, to=(0, 0, 1.6), size=2.5)
    lamp('AREA', (3.6, -3.6, 2.6), '#ffd9a4', 4.6, to=(0, 0, 1.7), size=2)
    sparks(110, (-3, -1, 0), (3, 4, 5), '#ffc861', .010, 10, 2.2, (0, 0, 1), .35, 2)
    mist(.013, '#ffe0b0', hi=(20, 25, 12))


@art
def sign_undead():
    """Grave Dominion: the dead king lifts his sword, and the fallen of both sides rise behind him."""
    stage('undead', sky=.35, dark=.7)
    hero('hollowmere', 'attack', .5, at=(0, 0, 0), face=8, size=1.0)
    for s, c, t, p, f, z in (('mammorth', 'attack', .5, (-2.7, 4.4, -.2), 24, 1.05), ('mortiva', 'attack', .8, (2.4, 3.6, .1), -24, 1.15)):
        hero(s, c, t, at=p, face=f, size=z, ghost='#4dffb4')
    camera((.9, -4.7, .6), (-.05, .3, 1.75), lens=37, focus=(0, -.2, 1.9), f=2.6, roll=-5)
    halo((.4, 7, 3.6), 5.0, '#2fd894', .5, 1.8)
    lamp('SPOT', (.6, 5.5, 6.5), '#7dffd0', 30, to=(0, 0, 1.6), size=.4, angle=46)
    lamp('AREA', (-4, -2.6, 1.4), '#38e0a4', 3.2, to=(0, 0, 1.5), size=2)
    lamp('AREA', (3.8, -3.4, 3.8), '#ffd2a0', 5.0, to=(0, 0, 1.8), size=1.6)
    for k in range(5):
        a = k * 1.35 + .4
        flame((math.cos(a) * 1.8, .9 + math.sin(a) * 1.0, 0), rnd.uniform(.4, .9), .2, '#2fe39b', '#b8ffe0', 2.4, 8, k + 3)
    sparks(110, (-4, -1, 0), (4, 6, 5), '#6affc4', .010, 9, 2, (0, 0, 1), .4, 5)
    mist(.016, '#9affd8', hi=(20, 25, 6))


def main():
    names = [a for a in sys.argv[1:] if '=' not in a]
    OPT.update(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
    sys.modules.setdefault('art', sys.modules[__name__])
    for p in sorted(glob.glob(os.path.join(HERE, 'art_*.py'))):
        importlib.import_module(os.path.basename(p)[:-3])
    for n in names or list(ARTS):
        make(n)


if __name__ == '__main__':
    main()
