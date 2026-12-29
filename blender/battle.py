"""Top-down battles, rendered with Cycles: the arena, the card board, and every monster's moves as image strips.

The camera looks down from the south, without perspective, so a strip can be placed anywhere on the arena. You stand at
the lower left and face the upper right; the rival is opposite. Run with /opt/blender-venv/bin/python blender/battle.py ...
  strips <slug> [ppm= spp=4 only=you_attack]       every clip from both sides -> assets/monsters/<slug>/battle/
  plate arena | board [w=2000 h=2000 spp=48]        the two backgrounds -> assets/board/
  look <you> <clip> <frame> <foe> <clip> <frame> [w=1280 h=720 width=13 spp=12 out=file]    a still, to judge a scene
"""
import fcntl
import json
import math
import os
import random
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.environ.get('FORGE_ROOT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ROUND = int(os.environ.get('ROUND', 1))  # how often every surface is subdivided for the picture
PITCH, FOV, SPOT = 58, 24, 2.616  # degrees down, lens, and how far from the middle each side stands along x and y
FACE = {'you': 135, 'foe': -45}


def rgb(h):
    s = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return tuple(np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)) + (1,)


# ------------------------------------------------------------------ materials
def nodes(m):
    m.use_nodes = True
    nt = m.node_tree
    return nt, nt.nodes.new, nt.links.new


def lit(m):
    """A monster's flat material becomes a real surface: metal reflects, gems shine, glow gives light."""
    nt, N, L = nodes(m)
    kind = m.name.partition(':')[0].partition('|')[0]
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    ca = next((n for n in nt.nodes if n.type == 'VERTEX_COLOR'), None) or nt.nodes.get('color')
    nm = next((n for n in nt.nodes if n.type == 'NORMAL_MAP'), None)
    if ca is None:
        return
    if kind in ('glow', 'fx'):
        m.cycles.emission_sampling = 'NONE'  # thousands of glowing triangles are too many lamps; they still shine on what is near
        e = N('ShaderNodeEmission')
        L(ca.outputs['Color'], e.inputs['Color'])
        e.inputs['Strength'].default_value = 2.2 if kind == 'glow' else 1.25
        if kind == 'glow':
            L(e.outputs[0], out.inputs['Surface'])
            return
        t, x, at = N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeAttribute')
        at.attribute_name = 'Color'
        L(at.outputs['Alpha'], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs['Surface'])
        return
    if kind in ('face', 'hair'):  # drawn like an animation: soft even light with one clean step into the shade
        d, e, x = N('ShaderNodeBsdfToon' if kind == 'face' else 'ShaderNodeBsdfPrincipled'), N('ShaderNodeEmission'), N('ShaderNodeAddShader')
        half = N('ShaderNodeVectorMath'); half.operation = 'MULTIPLY'
        k = (.62, .60, .60) if kind == 'face' else (.80, .80, .80)
        L(ca.outputs['Color'], half.inputs[0]); half.inputs[1].default_value = k
        L(half.outputs[0], d.inputs['Color' if kind == 'face' else 'Base Color'])
        if kind == 'face':
            d.inputs['Size'].default_value, d.inputs['Smooth'].default_value = .78, .22
        else:
            d.inputs['Roughness'].default_value = .36
            if nm:
                L(nm.outputs[0], d.inputs['Normal'])
        L(ca.outputs['Color'], e.inputs['Color'])
        e.inputs['Strength'].default_value = .40 if kind == 'face' else .14
        m.cycles.emission_sampling = 'NONE'
        L(d.outputs[0], x.inputs[0]); L(e.outputs[0], x.inputs[1]); L(x.outputs[0], out.inputs['Surface'])
        return
    p = N('ShaderNodeBsdfPrincipled')
    metal, rough, coat, soft = {'metal': (0.9, 0.24, 0, 0), 'gem': (0.1, 0.06, 1, 0), 'bone': (0, 0.36, 0.3, 0.05), 'skin': (0, 0.42, 0.25, 0.08),
                                'cloth': (0, 0.7, 0, 0.04)}.get(kind, (0, 0.5, 0.1, 0))
    for k, v in (('Metallic', metal), ('Roughness', rough), ('Coat Weight', coat), ('Coat Roughness', 0.15)):
        p.inputs[k].default_value = v
    L(ca.outputs['Color'], p.inputs['Base Color'])
    if nm:
        L(nm.outputs[0], p.inputs['Normal'])
    L(p.outputs[0], out.inputs['Surface'])


def soften(o, levels=1, edge=0.35):
    """Round the model for the picture: every surface is subdivided, and hard edges become narrow soft ones. The game file
    keeps its own triangle count. Plain subdivision shrinks a shape; the points are moved out first, so that the round
    surface passes through the modelled ones and nothing underneath shows through."""
    me = o.data
    n, ne = len(me.vertices), len(me.edges)
    sh = me.attributes.get('sharp_edge')
    if sh is not None:
        s = np.zeros(ne, bool)
        sh.data.foreach_get('value', s)
        hard = np.zeros(n, bool)  # crystals and lamps keep their facets
        for q in me.polygons:
            if me.materials[q.material_index].name.startswith(('gem', 'glow')):
                hard[list(q.vertices)] = True
        ed = np.empty(ne * 2, np.int32)
        me.edges.foreach_get('vertices', ed)
        cr = me.attributes.get('crease_edge') or me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
        cr.data.foreach_set('value', np.where(s, np.where(hard[ed[::2]], 1.0, edge), 0).astype(np.float32))
        k = np.zeros(ne, bool) if not hard.any() else s & hard[ed[::2]]
        sh.data.foreach_set('value', k)
    tmp = bpy.data.objects.new('tmp', me)
    bpy.context.scene.collection.objects.link(tmp)
    for q in (tmp, o):
        md = q.modifiers.new('round', 'SUBSURF')
        md.levels, md.render_levels, md.use_limit_surface = levels, levels, False
        md.boundary_smooth = 'PRESERVE_CORNERS'
    v0 = np.empty(n * 3, np.float32)
    me.vertices.foreach_get('co', v0)
    v = v0.copy()
    for _ in range(3):
        bpy.context.view_layer.update()
        e = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        q = np.empty(len(e.vertices) * 3, np.float32)
        e.vertices.foreach_get('co', q)
        v += (v0 - q[:n * 3]) * 0.8
        me.vertices.foreach_set('co', v)
        me.update()
    bpy.data.objects.remove(tmp)


def stone(name, a, b, rough=0.8, scale=3.0, bump=0.35, moss=0.0, cracks=0.6):
    m = bpy.data.materials.new(name)
    nt, N, L = nodes(m)
    p, g, co = nt.nodes['Principled BSDF'], N('ShaderNodeNewGeometry'), N('ShaderNodeNewGeometry')
    big, fine, vor = N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise'), N('ShaderNodeTexVoronoi')
    for n, s, d in ((big, scale * 0.6, 6), (fine, scale * 7, 8)):
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = s, d
        L(co.outputs['Position'], n.inputs['Vector'])
    vor.feature, vor.inputs['Scale'].default_value = 'DISTANCE_TO_EDGE', scale * 0.3
    warp = N('ShaderNodeVectorMath'); warp.operation = 'ADD'
    L(co.outputs['Position'], warp.inputs[0]); L(big.outputs['Color'], warp.inputs[1]); L(warp.outputs[0], vor.inputs['Vector'])
    mix, var, crack, cm = N('ShaderNodeMix'), N('ShaderNodeMix'), N('ShaderNodeMapRange'), N('ShaderNodeMix')
    for x in (mix, var, cm):
        x.data_type = 'RGBA'
    mix.inputs[6].default_value, mix.inputs[7].default_value = rgb(a), rgb(b)
    L(big.outputs['Fac'], mix.inputs[0])
    var.blend_type, var.inputs[0].default_value = 'MULTIPLY', 0.55  # every slab its own shade
    ramp = N('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.74, 0.72, 0.74, 1); ramp.color_ramp.elements[1].color = (1.12, 1.1, 1.05, 1)
    L(g.outputs['Random Per Island'], ramp.inputs[0]); L(mix.outputs[2], var.inputs[6]); L(ramp.outputs[0], var.inputs[7])
    crack.inputs['From Max'].default_value = 0.022
    crack.inputs['To Min'].default_value = 1 - cracks
    L(vor.outputs['Distance'], crack.inputs['Value'])
    cm.inputs[6].default_value = (0.02, 0.016, 0.018, 1)
    L(crack.outputs[0], cm.inputs[0]); L(var.outputs[2], cm.inputs[7])
    last = cm.outputs[2]
    if moss:
        mo, mn, mr = N('ShaderNodeMix'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange')
        mo.data_type = 'RGBA'; mo.inputs[7].default_value = rgb('#4d6b22')
        mn.inputs['Scale'].default_value, mn.inputs['Detail'].default_value = 0.9, 10
        L(co.outputs['Position'], mn.inputs['Vector']); L(mn.outputs['Fac'], mr.inputs['Value'])
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.62 - moss, 0.7 - moss * 0.6
        L(mr.outputs[0], mo.inputs[0]); L(last, mo.inputs[6]); last = mo.outputs[2]
    L(last, p.inputs['Base Color'])
    add, bp = N('ShaderNodeMath'), N('ShaderNodeBump')
    add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 0.15
    L(fine.outputs['Fac'], add.inputs[0]); L(crack.outputs[0], add.inputs[2])
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = bump, 0.05
    L(add.outputs[0], bp.inputs['Height']); L(bp.outputs[0], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = rough
    return m


def plain(name, col, metal=0.0, rough=0.5, glow=0.0, bump=0.0):
    m = bpy.data.materials.new(name)
    nt, N, L = nodes(m)
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value, p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value = rgb(col), metal, rough
    if glow:
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = rgb(col), glow
    if bump:
        n, b, g = N('ShaderNodeTexNoise'), N('ShaderNodeBump'), N('ShaderNodeNewGeometry')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 14, 6
        L(g.outputs['Position'], n.inputs['Vector']); L(n.outputs['Fac'], b.inputs['Height'])
        b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = bump, 0.03
        L(b.outputs[0], p.inputs['Normal'])
    return m


def soft(name, dark, mid, light, kind='stone', rough=0.6, scale=1.0, bump=0.35, edge=0.05, shade=0.85, foot=None):
    """The calm surface of a renewed battleground: three neighbouring tones, a fine even grain with real relief, edges that look rounded, and shade in every joint.
    kind: stone, marble (clouds and a few soft veins), sand (worn layers), metal (brushed), bone, plain. foot: (height, height), the shape grows darker from the second down to the first."""
    m = bpy.data.materials.new(name); nt, N, L = nodes(m); p, g = nt.nodes['Principled BSDF'], N('ShaderNodeNewGeometry')
    def num(op, a, b=None, c=None):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    def cloud(k, detail, stretch=(1, 1, 1), warp=0.0):
        t, n = N('ShaderNodeVectorMath'), N('ShaderNodeTexNoise'); t.operation = 'MULTIPLY'; t.inputs[1].default_value = stretch; L(g.outputs['Position'], t.inputs[0]); L(t.outputs[0], n.inputs['Vector'])
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Distortion'].default_value = k * scale, detail, warp; return num('SUBTRACT', n.outputs['Fac'], 0.5)
    big, fine = cloud(0.45, 3), cloud(9 if kind != 'metal' else 14, 2, (1, 1, 1) if kind != 'metal' else (1, 1, 0.06)); tone = num('ADD', num('MULTIPLY', big, 0.9), num('MULTIPLY', fine, 0.22)); high = num('MULTIPLY', fine, 0.02)
    if kind == 'marble': v = cloud(0.5, 3, (1, 1, 0.6), 1.2); vein = num('SMOOTH_MIN', num('MULTIPLY', num('ABSOLUTE', v), 14), 1.0, 0.3); tone = num('ADD', tone, num('MULTIPLY', num('SUBTRACT', 1.0, vein), 0.3)); high = num('MULTIPLY', high, 0.4)
    if kind == 'sand': v = cloud(1.0, 3, (0.1, 0.1, 1.5), 0.3); tone = num('ADD', tone, num('MULTIPLY', v, 1.1)); high = num('ADD', high, num('MULTIPLY', v, 0.12))
    if kind == 'bone': v = cloud(2.2, 3, (1, 1, 0.5)); tone = num('ADD', tone, num('MULTIPLY', v, 0.4)); high = num('ADD', high, num('MULTIPLY', v, 0.05))
    tone = num('ADD', tone, num('MULTIPLY', num('SUBTRACT', g.outputs['Random Per Island'], 0.5), 0.16)); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = 0.1, rgb(dark), 0.9, rgb(light); q = e.new(0.5); q.color = rgb(mid)
    if foot: h, x = N('ShaderNodeMapRange'), N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], x.inputs[0]); L(x.outputs[2], h.inputs['Value']); h.interpolation_type = 'SMOOTHSTEP'; h.inputs['From Min'].default_value, h.inputs['From Max'].default_value, h.inputs['To Min'].default_value, h.inputs['To Max'].default_value = *foot, -0.4, 0.0; tone = num('ADD', tone, h.outputs[0])
    L(num('ADD', tone, 0.5), r.inputs[0]); ao, mul = N('ShaderNodeAmbientOcclusion'), N('ShaderNodeMix'); ao.samples = 6; ao.inputs['Distance'].default_value = 1.1; mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = shade
    k = N('ShaderNodeMapRange'); k.inputs['From Min'].default_value, k.inputs['From Max'].default_value, k.inputs['To Min'].default_value, k.inputs['To Max'].default_value = 0.1, 0.85, 0.25, 1.0; L(ao.outputs['AO'], k.inputs['Value']); L(r.outputs[0], mul.inputs[6]); L(k.outputs[0], mul.inputs[7]); L(mul.outputs[2], p.inputs['Base Color'])
    b = N('ShaderNodeBump'); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = bump, 1.0; L(high, b.inputs['Height'])
    if edge: v = N('ShaderNodeBevel'); v.samples = 4; v.inputs['Radius'].default_value = edge; L(v.outputs[0], b.inputs['Normal'])
    L(b.outputs[0], p.inputs['Normal']); p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = rough, 0.55 if kind == 'metal' else 0.0
    return m


# ------------------------------------------------------------------ building
class Mesh:
    """Collects solid prisms into one object, so that a floor of hundreds of slabs stays quick."""
    def __init__(s):
        s.v, s.f = [], []

    def prism(s, poly, z0, z1, tilt=(0, 0), inset=0.0, chamfer=0.045):
        n, k = len(poly), len(s.v)
        c = np.mean(poly, 0)
        for x, y in poly:
            s.v.append((x, y, z0))
        # Two rings on top give every slab a chamfered edge that catches the light.
        P = np.array([(c[0] + (x - c[0]) * (1 - inset), c[1] + (y - c[1]) * (1 - inset)) for x, y in poly])
        e0, e1 = P - np.roll(P, 1, 0), np.roll(P, -1, 0) - P
        u = [e / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-9) for e in (e0, e1)]
        nrm = np.stack([-(u[0] + u[1])[:, 1], (u[0] + u[1])[:, 0]], 1)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 0.5)
        ch = min(chamfer, 0.2 * min(np.ptp(P[:, 0]), np.ptp(P[:, 1])))
        for Q, dz in ((P, ch), (P + nrm * ch, 0)):
            for x, y in Q:
                s.v.append((x, y, z1 - dz + (x - c[0]) * tilt[0] + (y - c[1]) * tilt[1]))
        s.f.append(tuple(k + 2 * n + i for i in range(n)))
        for q in (0, n):
            s.f += [(k + q + i, k + q + (i + 1) % n, k + q + n + (i + 1) % n, k + q + n + i) for i in range(n)]

    def sector(s, r0, r1, a0, a1, z0, z1, gap=0.03, **kw):
        n = max(2, int((a1 - a0) * r1 / 0.35) + 1)
        g0, g1 = gap / 2 / max(r0, 0.3), gap / 2 / r1
        r0, r1 = r0 + gap / 2, r1 - gap / 2
        out = [(r1 * math.cos(a), r1 * math.sin(a)) for a in np.linspace(a0 + g1, a1 - g1, n)]
        inn = [(r0 * math.cos(a), r0 * math.sin(a)) for a in np.linspace(a1 - g0, a0 + g0, n)]
        s.prism(out + inn, z0, z1, **kw)

    def rock(s, x, y, r, z, rnd):
        k = rnd.randint(5, 8)
        s.prism([(x + r * rnd.uniform(0.7, 1.1) * math.cos(t), y + r * rnd.uniform(0.7, 1.1) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, k, endpoint=False)],
                z - 0.3, z + r * rnd.uniform(0.4, 0.9), tilt=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3)), inset=0.3)

    def done(s, name, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(map(float, v)) for v in s.v], [], s.f)
        me.materials.append(mat)
        if name in ('bowls', 'fire'):
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def glyph(m, x, y, a, size, rnd, z):
    """A carved letter: one stem and a few branches."""
    u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    def stroke(p, q, w=0.028):
        p, q = [np.array([x, y]) + (u * k[0] + v * k[1]) * size for k in (p, q)]
        d = (q - p) / (np.linalg.norm(q - p) + 1e-9) * w
        n = np.array([-d[1], d[0]]) * 0.8
        m.prism([tuple(k) for k in (p - n, q - n, q + d * 0.6, q + n, p + n, p - d * 0.6)], z - 0.1, z, chamfer=0.006)
    stroke((-1, 0), (1, 0))
    for _ in range(rnd.randint(2, 3)):
        h, side, up = rnd.uniform(-0.8, 0.7), rnd.choice((-1, 1)), rnd.choice((-0.45, 0, 0.45))
        stroke((h, 0), (h + up, 0.6 * side))


def bowl(x, y, z, r, metal, fire):
    """A gold lamp with a glowing globe that lights the stones."""
    def turn(m, prof, k=28):
        n = len(m.v)
        m.v += [(x + r * q * math.cos(t), y + r * q * math.sin(t), z + r * h) for q, h in prof for t in np.linspace(0, 2 * math.pi, k, endpoint=False)]
        m.f += [(n + a * k + i, n + a * k + (i + 1) % k, n + (a + 1) * k + (i + 1) % k, n + (a + 1) * k + i) for a in range(len(prof) - 1) for i in range(k)]
    turn(metal, [(0.95, -0.4), (0.95, -0.1), (0.8, 0.0), (0.42, 0.12), (0.42, 0.3), (0.78, 0.5), (0.86, 0.62), (0.78, 0.66), (0.5, 0.62)])
    turn(fire, [(0.62 * math.sin(a), 1.02 - 0.62 * math.cos(a)) for a in np.linspace(0.05, math.pi - 0.02, 12)])
    li = bpy.data.objects.new('flame', bpy.data.lights.new('flame', 'POINT'))
    li.data.energy, li.data.color, li.data.shadow_soft_size, li.location = 130 * r, (1, 0.55, 0.22), 0.25, (x, y, z + 2.2 * r)
    bpy.context.scene.collection.objects.link(li)


def mats():
    """Clean, polished materials: even colour, crisp edges, warm gold on deep teal."""
    return dict(slab=stone('slab', '#b9ab93', '#9f8f7c', rough=0.5, bump=0.06, cracks=0.0), dark=stone('dark', '#1d4a55', '#153a47', rough=0.28, bump=0.03, cracks=0.0),
                wall=stone('wall', '#c9bb9f', '#a8977f', rough=0.6, bump=0.08, cracks=0.0), gold=plain('gold', '#f0b040', 1, 0.22), rune=plain('rune', '#ffb04a', glow=1.6),
                bronze=plain('bronze', '#b07a3a', 1, 0.28), fire=plain('fire', '#ffc070', glow=2.2), water=plain('water', '#0c5560', 0, 0.05, bump=0.2))


def around(M, rnd, inside, reach=16):
    """Water, rubble, broken wall and columns outside the floor. inside(x, y) is true on the floor."""
    walls = Mesh()
    n = 0
    while n < 60:
        x, y = rnd.uniform(-reach, reach), rnd.uniform(-reach, reach)
        if not inside(x, y):
            walls.rock(x, y, rnd.choice((0.12, 0.2, 0.3, 0.5, 0.8)) * rnd.uniform(0.7, 1.2), -0.95, rnd)
            n += 1
    walls.done('walls', M['wall'])
    w = Mesh(); w.prism([(-60, -60), (60, -60), (60, 60), (-60, 60)], -1.1, -0.82); w.done('water', M['water'])


def column(m, x, y, z, h, rnd, r=0.62):
    m.prism([(x + sx * r * 1.45, y + sy * r * 1.45) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z - 1, z + 0.28)
    k, last = 32, int(h / 0.6)
    for j in range(last + 1):
        q = [(x + (r * 0.9 if i % 2 else r) * math.cos(i * 6.2832 / k), y + (r * 0.9 if i % 2 else r) * math.sin(i * 6.2832 / k)) for i in range(k)]
        m.prism(q, z + 0.28 + j * 0.6, z + 0.86 + j * 0.6, tilt=(0, 0) if j < last else (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.3, 0.3)), chamfer=0.02)


def arena():
    rnd, M, T = random.Random(7), mats(), 2 * math.pi
    floor, inner, ring, runes, walls, metal, fire = [Mesh() for _ in range(7)]
    for r0, r1, n, m in ((0.0, 0.95, 1, inner), (1.12, 2.1, 12, floor), (2.1, 3.0, 18, floor), (3.2, 4.3, 24, inner), (4.45, 5.35, 28, floor), (5.35, 6.1, 34, floor)):
        off = rnd.random()
        for i in range(n):
            lift = 0 if m is inner else rnd.uniform(-0.04, 0.03)
            m.sector(r0, r1, (i + off) * T / n, (i + 1 + off) * T / n, -0.9, lift, tilt=(rnd.uniform(-0.014, 0.014), rnd.uniform(-0.014, 0.014)))
    for r, w, h, n in ((1.035, 0.07, 0.035, 24), (3.1, 0.085, 0.045, 48), (4.375, 0.065, 0.035, 60)):
        for i in range(n):
            ring.sector(r - w, r + w, i * T / n, (i + 1) * T / n, -0.3, h, gap=0.012, chamfer=0.02)
        for i in range(n // 2):  # studs
            a = (i + 0.5) * T / (n // 2)
            ring.prism([(r * math.cos(a) + w * 0.6 * math.cos(t), r * math.sin(a) + w * 0.6 * math.sin(t)) for t in np.linspace(0, T, 10, endpoint=False)], 0, h + 0.03, chamfer=0.02)
    for i in range(16):
        a, long, w = i * T / 16 + T / 8, (0.86, 0.34, 0.56, 0.34)[i % 4], (0.12, 0.05, 0.09, 0.05)[i % 4]
        c, q = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        ring.prism([tuple(p) for p in (c * 0.1 - q * w, c * long, c * 0.1 + q * w)], -0.1, 0.03, chamfer=0.02)
    for i in range(24):
        a = (i + 0.5) * T / 24
        glyph(runes, 3.75 * math.cos(a), 3.75 * math.sin(a), a, 0.24, rnd, 0.012)
    # A pool round the stage, a bridge behind each fighter, and a lamp-lit rim with paving beyond.
    for i in range(48):
        ring.sector(6.12, 6.24, i * T / 48, (i + 1) * T / 48, -0.6, 0.03, gap=0.0, chamfer=0.02)
        ring.sector(8.52, 8.62, i * T / 48, (i + 1) * T / 48, -0.6, 0.03, gap=0.0, chamfer=0.02)
    for a in (T / 8, 5 * T / 8):
        for i in range(5):
            r = 6.26 + i * 0.45
            floor.sector(r, r + 0.45, a - 0.8 / r, a + 0.8 / r, -1, -0.02, gap=0.02)
        for sgn in (-1, 1):
            for i in range(6):
                r = 6.24 + i * 0.38
                q = a + sgn * 0.87 / r
                ring.sector(r, r + 0.38, q - 0.05 / r, q + 0.05 / r, -0.6, 0.05, gap=0.0, chamfer=0.02)
    for r0, r1, n, m in ((8.64, 9.5, 40, inner), (9.55, 10.5, 44, floor), (10.5, 11.5, 48, floor), (11.5, 12.6, 52, floor), (12.6, 13.8, 56, floor), (13.8, 15.2, 60, floor), (15.2, 17, 64, floor)):
        off = rnd.random()
        for i in range(n):
            m.sector(r0, r1, (i + off) * T / n, (i + 1 + off) * T / n, -1.2, 0.0 if m is inner else rnd.uniform(-0.02, 0.02), gap=0.03)
    for i in range(12):
        a = (i + 0.5) * T / 12
        if i % 2:
            column(walls, 11.2 * math.cos(a), 11.2 * math.sin(a), 0, 0.5 if math.sin(a) < 0 else 1.6, rnd, r=0.6)
        else:
            bowl(9.07 * math.cos(a), 9.07 * math.sin(a), 0.14, 0.36, metal, fire)
    for m, nm, mt in ((floor, 'floor', 'slab'), (inner, 'inner', 'dark'), (ring, 'ring', 'gold'), (runes, 'runes', 'rune'), (walls, 'pillars', 'wall'), (metal, 'bowls', 'bronze'), (fire, 'fire', 'fire')):
        m.done(nm, M[mt])
    bed = Mesh(); bed.prism([(5.3 * math.cos(t), 5.3 * math.sin(t)) for t in np.linspace(0, T, 64, endpoint=False)], -1, -0.12); bed.done('bed', stone('bed', '#3a2c26', '#241a18'))
    w = Mesh(); w.prism([(8.8 * math.cos(t), 8.8 * math.sin(t)) for t in np.linspace(0, T, 64, endpoint=False)], -0.6, -0.3); w.done('water', M['water'])
    b = Mesh(); b.prism([(-60, -60), (60, -60), (60, 60), (-60, 60)], -1.6, -1.3); b.done('base', M['dark'])


# The card board. One slot is 1 wide; the page lays its cards over these numbers.
GRID = dict(w=1.0, gap=0.08, mon=1.458, back=0.5, mid=0.36)


def board():
    """Ten monster slots and ten spell slots cut into a stone table."""
    rnd, M = random.Random(3), mats()
    k = 1 / math.sin(math.radians(PITCH))  # the camera leans: make the ground longer so that slots come out card shaped
    w, g = GRID['w'], GRID['gap']
    floor, inner, ring, runes, metal, fire, walls = [Mesh() for _ in range(7)]
    box = lambda x0, y0, x1, y1: [(x0, y0 * k), (x1, y0 * k), (x1, y1 * k), (x0, y1 * k)]
    half = (5 * w + 4 * g) / 2
    y0 = GRID['mid'] / 2 + g
    rows = [(y0, y0 + GRID['mon']), (y0 + GRID['mon'] + g, y0 + GRID['mon'] + g + GRID['back'])]
    top = rows[1][1]
    for s in (-1, 1):
        for a, b in rows:
            for c in range(5):
                x = -half + c * (w + g)
                lo, hi = sorted((a * s, b * s))
                inner.prism(box(x + 0.035, lo + 0.03, x + w - 0.035, hi - 0.03), -0.4, -0.05, chamfer=0.01)
                t = 0.022
                for q in (box(x, lo, x + w, lo + t), box(x, hi - t, x + w, hi), box(x, lo, x + t, hi), box(x + w - t, lo, x + w, hi)):
                    ring.prism(q, -0.3, 0.012, chamfer=0.008)
                if b - a > 1:  # a small star in every monster slot
                    cx, cy = x + w / 2, (lo + hi) / 2 * k
                    for i in range(8):
                        an, lg = i * math.pi / 4, (0.26, 0.13)[i % 2]
                        u, v = np.array([math.cos(an), math.sin(an)]), np.array([-math.sin(an), math.cos(an)])
                        ring.prism([tuple(np.array([cx, cy]) + p) for p in (u * 0.03 - v * 0.03, u * lg, u * 0.03 + v * 0.03)], -0.1, -0.035, chamfer=0.006)
    # The band between the sides.
    m = GRID['mid'] / 2
    for i in range(12):
        x = -half - 0.05 + i * (2 * half + 0.1) / 12
        inner.prism(box(x + 0.01, -m + 0.05, x + (2 * half + 0.1) / 12 - 0.01, m - 0.05), -0.4, -0.01, chamfer=0.012)
        glyph(runes, x + (2 * half + 0.1) / 24, 0, math.pi / 2, 0.13, rnd, 0.0)
    for s in (-1, 1):
        ring.prism(box(-half - 0.05, s * m - 0.03, half + 0.05, s * m + 0.03), -0.3, 0.03, chamfer=0.015)
    # Slabs between and around the slots: thin strips inside the grid, big flags outside.
    floor.prism(box(-half - 0.02, m + 0.03, half + 0.02, top + 0.02), -0.6, -0.12); floor.prism(box(-half - 0.02, -top - 0.02, half + 0.02, -m - 0.03), -0.6, -0.12)
    for s in (-1, 1):  # a gold frame round each side
        lo, hi = sorted((s * (m + 0.03), s * (top + 0.05)))
        for q in (box(-half - 0.08, lo, -half - 0.03, hi), box(half + 0.03, lo, half + 0.08, hi), box(-half - 0.08, *(hi, half + 0.08, hi + 0.05) if s > 0 else (lo - 0.05, half + 0.08, lo))):
            ring.prism(q, -0.3, 0.03, chamfer=0.012)
    X, Y = half + 4.4, top + 2.6
    y = -Y
    while y < Y:
        h, x = rnd.uniform(0.5, 0.8), -X + rnd.uniform(-0.4, 0)
        while x < X:
            l = rnd.uniform(0.6, 1.3)
            c0, c1 = x, x + l
            if not (y + h > -top - 0.05 and y < top + 0.05 and c1 > -half - 0.05 and c0 < half + 0.05):
                if True:
                    floor.prism(box(c0 + 0.012, y + 0.012, c1 - 0.012, y + h - 0.012), -0.9, rnd.uniform(-0.02, 0.045), tilt=(rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02)), chamfer=0.03)
            else:  # trim flags that would run under the grid
                for a, b in ((c0, min(c1, -half - 0.05)), (max(c0, half + 0.05), c1)):
                    if b - a > 0.08:
                        floor.prism(box(a + 0.012, y + 0.012, b - 0.012, y + h - 0.012), -0.9, rnd.uniform(-0.02, 0.045), chamfer=0.03)
                lo, hi = max(y, top + 0.05), y + h
                a, b = max(c0, -half - 0.05), min(c1, half + 0.05)
                if hi - lo > 0.08 and b - a > 0.08:
                    floor.prism(box(a + 0.012, lo + 0.012, b - 0.012, hi - 0.012), -0.9, 0.02, chamfer=0.03)
                lo, hi = y, min(y + h, -top - 0.05)
                if hi - lo > 0.08 and b - a > 0.08:
                    floor.prism(box(a + 0.012, lo + 0.012, b - 0.012, hi - 0.012), -0.9, 0.02, chamfer=0.03)
            x += l
        y += h
    for sx in (-1, 1):
        for sy in (-1, 1):
            bowl(sx * (half + 0.75), sy * (top - 0.4) * k, 0.12, 0.3, metal, fire)
        for yy in (-Y + 0.4, 0, Y - 0.4):
            column(walls, sx * (X - 0.5), yy * k, 0, 0.4 if yy < 0 else 0.9, rnd, r=0.36)
    for q, nm, mt in ((floor, 'floor', 'slab'), (inner, 'inner', 'dark'), (ring, 'ring', 'gold'), (runes, 'runes', 'rune'), (walls, 'pillars', 'wall'), (metal, 'bowls', 'bronze'), (fire, 'fire', 'fire')):
        q.done(nm, M[mt])
    bed = Mesh(); bed.prism([(-X, -Y * k), (X, -Y * k), (X, Y * k), (-X, Y * k)], -1, -0.14); bed.done('bed', stone('bed', '#3a2c26', '#241a18'))
    around(M, rnd, lambda x, y: abs(x) < X + 0.4 and abs(y) < Y * k + 0.4, 12)


def monster(slug, side, at=None, scale=1.0):
    """Bring a monster in from its own file, on its side of the ring. Returns (rig, meshes, actions)."""
    path = os.path.join(ROOT, 'assets', 'monsters', slug, slug + '.blend')
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects, dst.actions = src.objects, src.actions
    root = bpy.data.objects.new(slug + side, None)
    bpy.context.scene.collection.objects.link(root)
    k = SPOT if side == 'foe' else -SPOT
    root.matrix_world = Matrix.LocRotScale(Vector(at or (k, k, 0)), Matrix.Rotation(math.radians(FACE[side]), 3, 'Z').to_quaternion(), Vector((scale,) * 3))
    acts, mats, rig, meshes = {a.name.split('.')[0]: a for a in dst.actions if a}, set(), None, []
    for o in dst.objects:
        if o.type not in ('MESH', 'ARMATURE'):
            continue
        bpy.context.scene.collection.objects.link(o)
        if o.parent is None:
            o.parent = root
        if o.type == 'ARMATURE':
            rig = o
            for t in o.animation_data.nla_tracks:
                t.mute = True
        else:
            meshes.append(o)
            if ROUND and '_fx' not in o.name:
                soften(o, ROUND)
            mats |= {m for m in o.data.materials if m}
            if '_fx' in o.name:
                o.visible_shadow = False
    for m in mats:
        lit(m)
    rig['root'] = root.name
    return rig, meshes, acts


def pose(rig, act, frame):
    """Hold one frame of a clip, whatever the scene's own clock says."""
    rig.animation_data.action = None
    for t in [t for t in rig.animation_data.nla_tracks if t.name == 'pose']:
        rig.animation_data.nla_tracks.remove(t)
    t = rig.animation_data.nla_tracks.new()
    t.name = 'pose'
    st = t.strips.new('pose', 0, act)
    st.action_frame_start, st.action_frame_end, st.extrapolation = frame, frame + 1, 'HOLD'


def light():
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('w')
    sc.world = w
    nt, N, L = nodes(w)
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    # Cool sky above, warm horizon: the metals need something to reflect.
    tc, sp, r = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB')
    L(tc.outputs['Generated'], sp.inputs[0]); L(sp.outputs['Z'], r.inputs[0]); L(r.outputs[0], bg.inputs['Color'])
    e = r.color_ramp.elements
    e[0].color, e[1].color = rgb('#ff9a5a'), rgb('#7fa4e8')
    e[1].position = 0.75
    x = e.new(0.25); x.color = rgb('#ffc9a0')
    bg.inputs['Strength'].default_value = 0.75
    for nm, en, d, col, ang in (('sun', 4.6, (0.75, -0.55, -0.95), (1, 0.82, 0.62), 0.03), ('back', 1.1, (-0.6, -0.8, -0.5), (0.65, 0.78, 1), 0.2)):
        li = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'SUN'))
        li.data.energy, li.data.color, li.data.angle = en, col, ang
        li.data.use_shadow = nm == 'sun'  # one clean shadow each
        li.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(li)


VIEW = (Vector((1, 0, 0)), Vector((0, math.sin(math.radians(PITCH)), math.cos(math.radians(PITCH)))),
        Vector((0, -math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH)))))  # right, up, towards the camera


def camera(width=13, at=(0, 0, 0)):
    sc = bpy.context.scene
    cam = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type, cam.data.ortho_scale, cam.data.sensor_fit, cam.data.clip_end = 'ORTHO', width, 'HORIZONTAL', 200
    cam.location = Vector(at) + VIEW[2] * 40
    cam.rotation_euler = (-VIEW[2]).to_track_quat('-Z', 'Y').to_euler()
    return cam


def setup(spp, clear=False):
    import addon_utils
    addon_utils.enable('cycles')
    sc = bpy.context.scene
    r, c = sc.render, sc.cycles
    r.engine = 'CYCLES'
    c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = 'CPU', spp, True, 0.04
    c.use_denoising, c.denoiser = True, 'OPENIMAGEDENOISE'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 3, 2, 2, 24
    c.sample_clamp_indirect = 4
    sc.view_settings.view_transform = 'Khronos PBR Neutral'  # keeps clean colours clean
    sc.view_settings.exposure = 0.1
    r.film_transparent, r.use_persistent_data = clear, True
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.compression = 'PNG', 'RGBA' if clear else 'RGB', 15


def render(path, w, h):
    r = bpy.context.scene.render
    r.resolution_x, r.resolution_y, r.filepath = w, h, path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    return time.time() - t


def portrait(body, fx, path, yaw, pitch, zoom, shift, fov, size, accent):
    """The card picture: a polished figure in soft studio light on a clear background, with one clean line around it."""
    from PIL import Image, ImageFilter
    sc = bpy.context.scene
    for m in list(bpy.data.materials):
        lit(m)
    dg = bpy.context.evaluated_depsgraph_get()
    e = body.evaluated_get(dg)
    co = np.empty(len(e.data.vertices) * 3)
    e.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    cen, rad = (co.min(0) + co.max(0)) / 2, np.linalg.norm(co.max(0) - co.min(0)) / 2
    soften(body, 1)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.angle = math.radians(fov)
    y, p = math.radians(yaw), math.radians(pitch)
    d = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
    cam.location = Vector(cen) + d * (rad / math.sin(math.radians(fov) / 2) / zoom * 0.92)
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.shift_x, cam.data.shift_y = shift
    light()
    for nm in ('sun', 'back'):
        bpy.data.objects.remove(bpy.data.objects[nm])
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
    ramp = next(n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements
    for q, c in zip(ramp, ('#8f86a8', '#d9cfe0', '#b9cdf5')):  # a grey-violet room with a cool ceiling: shadows stay clean
        q.color = rgb(c)
    glow = tuple(0.45 + 0.55 * c for c in rgb(accent)[:3])
    turn = Matrix.Rotation(y, 3, 'Z')  # the lights follow the camera, so that every card is lit the same way
    for nm, en, dr, col, ang in (('key', 3.6, (0.6, 0.75, -0.85), (1, 0.95, 0.88), 0.35), ('rim', 4.2, (-0.75, -0.8, -0.3), glow, 0.2),
                                 ('fill', 0.7, (-0.8, 0.6, -0.1), (0.75, 0.85, 1), 0.6)):
        li = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'SUN'))
        li.data.energy, li.data.angle, li.data.color = en, ang, col
        li.rotation_euler = (turn @ Vector(dr)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(li)
    setup(48, clear=True)
    render(path, size, size)
    im = Image.open(path).convert('RGBA')
    if fx:
        fx.hide_render = True
    setup(8, clear=True)
    render(path, size, size)
    a = Image.open(path).convert('RGBA').getchannel('A')
    w = size // 200
    a = a.filter(ImageFilter.MaxFilter(2 * w + 1)).filter(ImageFilter.GaussianBlur(w * 0.45)).point(lambda v: max(0, min(255, round((v - 90) * 3))))
    line = Image.new('RGBA', im.size, '#1b0f1e')
    line.putalpha(a)
    line.alpha_composite(im)
    line.save(path)


STEP = {'idle': 5, 'attack': 2, 'defend': 2}  # one picture for so many frames of 1/30 s


def density(info):
    """Pixels per metre. The game shows large monsters smaller, so they need fewer; a phone has to hold all of it unpacked."""
    span = 5 if info['level'] >= 7 else 3.7 if info['level'] >= 5 else 2.7  # as in viewer/topdown.js
    k = min(max(span / max(info['size']), 0.5), 1 if info.get('range') == 'ranged' else 1.25)
    return round(min(max(106 * k, 90), 130))


def pack(out, slug, side, clip, shots, ppm, fps):
    """One WebP with every picture of a move, and its places in strips.json."""
    import tempfile

    from PIL import Image
    book = os.path.join(out, 'strips.json')
    # Pack into rows.
    W = max(2048, max(a.width for a, _, _ in shots))
    if sum((a.width + 2) * (a.height + 2) for a, _, _ in shots) > W * 11000:
        W = 4096
    x = y = row = 0
    place = []
    for a, ox, oy in shots:
        if x + a.width > W:
            x, y, row = 0, y + row + 2, 0
        place.append((x, y, a.width, a.height, ox, oy))
        x, row = x + a.width + 2, max(row, a.height)
    sheet = Image.new('RGBA', (W, y + row))
    for (a, _, _), q in zip(shots, place):
        sheet.paste(a, q[:2])
    sheet = sheet.crop((0, 0, max(q[0] + q[2] for q in place), y + row))
    name = f'{side}_{clip}.webp'
    if clip == 'idle':  # the first idle picture also stands on the card board
        a, ox, oy = shots[0]
        token = a.copy(); token.thumbnail((360, 360), Image.LANCZOS)
        token.save(os.path.join(out, f'{side}.webp'), quality=88, method=5)
    if max(sheet.size) > 16000:
        raise SystemExit(f'{name} is too tall for WebP: {sheet.size}')
    sheet.save(os.path.join(out, name), quality=84, method=5)
    with open(os.path.join(tempfile.gettempdir(), slug + '.lock'), 'w') as lock:  # clips may be rendered side by side
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = json.load(open(book)) if os.path.exists(book) else {}
        data = {'pitch': PITCH, 'clips': data.get('clips', {})}
        data['clips'][f'{side}_{clip}'] = {'file': name, 'ppm': ppm, 'fps': fps, 'frames': place}
        json.dump(data, open(book, 'w'), separators=(',', ':'))
    return name, sheet


def fit(slug):
    """Bring strips that were rendered finer than needed down to the right density, without rendering again."""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    folder = os.path.join(ROOT, 'assets', 'monsters', slug)
    ppm, out = density(json.load(open(os.path.join(folder, slug + '.json')))), os.path.join(folder, 'battle')
    for key, c in json.load(open(os.path.join(out, 'strips.json')))['clips'].items():
        s = ppm / c['ppm']
        if s > 0.97:
            continue
        im, shots = Image.open(os.path.join(out, c['file'])).convert('RGBA'), []
        for x, y, w, h, ox, oy in c['frames']:
            # Whole pixels in the new size: the picture sits on a slightly larger clear sheet first.
            nx, ny = math.floor(ox * s), math.floor(oy * s)
            nw, nh = math.ceil((ox + w) * s) - nx, math.ceil((oy + h) * s) - ny
            pad = Image.new('RGBA', (w + 8, h + 8)); pad.paste(im.crop((x, y, x + w, y + h)), (4, 4))
            x0, y0 = nx / s - ox + 4, ny / s - oy + 4
            a = pad.convert('RGBa').resize((nw, nh), Image.LANCZOS, box=(max(x0, 0), max(y0, 0), min(x0 + nw / s, w + 8), min(y0 + nh / s, h + 8))).convert('RGBA')
            shots.append((a, nx, ny))
        name, sheet = pack(out, slug, *key.split('_'), shots, ppm, c['fps'])
        print(slug, name, im.size, '->', sheet.size)


def strips(slug, ppm=0, spp=2, only=None, over=2):
    """Render every clip from both sides on a clear background, with its shadow, and pack each into one WebP.
    Pictures are drawn `over` times too large and scaled down: that gives clean outlines for the price of few samples."""
    import tempfile

    from PIL import Image
    folder = os.path.join(ROOT, 'assets', 'monsters', slug)
    info = json.load(open(os.path.join(folder, slug + '.json')))
    out = os.path.join(folder, 'battle')
    os.makedirs(out, exist_ok=True)
    ppm = ppm or density(info)
    t0 = time.time()
    for side in ('you', 'foe'):
        if only and not only.startswith(side):
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        light()
        rig, meshes, acts = monster(slug, side, at=(0, 0, 0))
        bpy.ops.mesh.primitive_plane_add(size=60)
        ground = bpy.context.object
        ground.is_shadow_catcher = True
        ground.data.materials.append(plain('ground', '#8f8272', 0, 0.9))
        setup(spp, clear=True)
        bpy.context.scene.cycles.use_adaptive_sampling = False
        bpy.context.scene.cycles.denoising_prefilter = 'FAST'  # with 2 samples: half the time of 4, no visible difference
        for clip in ('idle', 'attack', 'defend'):
            if only and only != f'{side}_{clip}':
                continue
            n, shots = round(info['clips'][clip]['seconds'] * 30), []
            for f in range(0, n + (0 if info['clips'][clip].get('loop') else 1), STEP[clip]):
                pose(rig, acts[clip], f)
                bpy.context.scene.frame_set(0)
                dg, lo, hi = bpy.context.evaluated_depsgraph_get(), np.full(2, 1e9), np.full(2, -1e9)
                for o in meshes:
                    e = o.evaluated_get(dg)
                    co = np.empty(len(e.data.vertices) * 3)
                    e.data.vertices.foreach_get('co', co)
                    m = np.array(e.matrix_world)
                    co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
                    if '_fx' in o.name:  # hidden effects are shrunk to a point inside the body: no harm to the box
                        shade = co
                    else:  # room for the shadow that the sun throws on the ground
                        z = np.maximum(co[:, 2:3], 0)
                        shade = np.vstack([co, np.hstack([co[:, :2] + z * np.array([[0.75, -0.55]]) / 0.95, z * 0])])
                    q = np.stack([shade @ np.array(VIEW[0]), shade @ np.array(VIEW[1])], 1)
                    lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
                lo, hi = np.maximum(lo - 0.12, (-9, -7)), np.minimum(hi + 0.12, (9, 9))
                w, h = (int(math.ceil(v * ppm / 2)) * 2 for v in hi - lo)
                mid = (lo + hi) / 2
                camera(max(w, h) / ppm if h > w else w / ppm, VIEW[0] * float(mid[0]) + VIEW[1] * float(mid[1]))
                bpy.context.scene.camera.data.sensor_fit = 'AUTO'
                p = os.path.join(tempfile.gettempdir(), f'{slug}_{side}_{clip}_{f}.png')
                dt = render(p, w * over, h * over)
                im = Image.open(p).convert('RGBa').resize((w, h), Image.BOX if over == 2 else Image.LANCZOS).convert('RGBA')
                im.putalpha(im.getchannel('A').point(lambda a: max(0, round((a - 16) * 255 / 239))))  # drop the faint haze on the ground
                os.remove(p)
                box = im.getchannel('A').point(lambda a: 255 if a > 5 else 0).getbbox() or (0, 0, 2, 2)
                # x, y: from the monster's own ground point to the picture's top left corner, in pixels, y down
                shots.append((im.crop(box), round(-w / 2 + mid[0] * ppm + box[0]), round(-h / 2 - mid[1] * ppm + box[1])))
                print(f'{side} {clip} {f}/{n} {w}x{h} {dt:.1f} s, {time.time() - t0:.0f} s so far', flush=True)
            name, sheet = pack(out, slug, side, clip, shots, ppm, 30 / STEP[clip])
            print(name, sheet.size, f'{os.path.getsize(os.path.join(out, name)) / 1e6:.2f} MB', flush=True)


if __name__ == '__main__':
    os.nice(5)
    pos = [a for a in sys.argv[1:] if '=' not in a]
    o = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
    g = lambda k, d: type(d)(o.get(k, d))
    if pos[0] == 'strips':
        strips(pos[1], g('ppm', 0), g('spp', 2), o.get('only'))
    elif pos[0] == 'fit':
        fit(pos[1])
    elif pos[0] in ('plate', 'look'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        kind = pos[1] if pos[0] == 'plate' else 'arena'
        board() if kind == 'board' else arena()
        light()
        camera(g('width', 13.0 if kind == 'board' else (20.0 if pos[0] == 'plate' else 13.0)))
        if pos[0] == 'look' and len(pos) > 6:
            for side, (slug, clip, f) in (('you', pos[1:4]), ('foe', pos[4:7])):
                rig, _, acts = monster(slug, side)
                pose(rig, acts[clip], int(f))
            bpy.context.scene.frame_set(0)
        setup(g('spp', 48 if pos[0] == 'plate' else 12))
        path = os.path.abspath(o.get('out', os.path.join(ROOT, 'assets/board' if pos[0] == 'plate' else 'build/look', kind + '.png')))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        print(path, f"{render(path, g('w', 2000 if pos[0] == 'plate' else 1280), g('h', (1320 if kind == 'board' else 2000) if pos[0] == 'plate' else 720)):.1f} s")
