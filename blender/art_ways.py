"""The deck powers: way_<deck>. The deck's emblem is there as a heavy medal of bronze, enamel and ivory, and the power acts on it."""
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import ui
from art import *
from battle import nodes, rgb

V3 = Vector


# ------------------------------------------------------------------ the medal and the puppets
def coin(deck, at, size=1.0, face=0, tilt=0, spin=0, glow=0.0, rim='bronze', colour=None):
    """The emblem as a real relief (the same shapes as in blender/ui.py), so that it stays sharp however near we come.
    face 0 looks at the viewer, tilt lets it look down (below 0: up), spin turns it in its own plane, glow lights the sign from inside."""
    seen = set(bpy.data.objects)
    ui.medal(0, 0, ui.DECKS[deck], deck, 1.0, rim)
    ui.lathe([(1e-4, -.17), (.98, -.17), (1.07, -.13), (1.1, -.05), (1.1, .01)], rim)
    for m in bpy.data.materials:
        if m.name.startswith('gem:#ffc850'):                       # the four rivets: dull old gold, they must not outshine the sign
            p = m.node_tree.nodes['Principled BSDF']
            p.inputs['Base Color'].default_value, p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value = rgb('#8a6428'), 1, .45
            p.inputs['Emission Strength'].default_value = p.inputs['Coat Weight'].default_value = 0
    root = link(bpy.data.objects.new('coin', None))
    new = [o for o in bpy.data.objects if o not in seen and o is not root]
    for o in new:
        o.parent = root
    root.location, root.scale = at, (size,) * 3
    root.rotation_euler = (Euler((math.radians(90 + tilt), 0, math.radians(face))).to_matrix() @ Matrix.Rotation(math.radians(spin), 3, 'Z')).to_euler()
    if glow:
        m = bpy.data.materials['ivory'].copy(); m.name = 'ivory_lit'
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = rgb(colour or '#ffffff'), glow
        m.cycles.emission_sampling = 'NONE'
        for o in new:
            if o.data.materials and o.data.materials[0].name == 'ivory':
                o.data.materials[0] = m
    bpy.context.view_layer.update()
    root['parts'] = [o.name for o in new]
    return root


def frame(up=0.0, right=0.0, zoom=1.0):
    """Moves the picture on the film (parts of the height), so that all that matters lies above the card's name."""
    c = bpy.context.scene.camera.data
    c.shift_y, c.shift_x, c.lens = -up, -right, c.lens * zoom


def dye(m, color):
    """Multiplies the colour of a material (its base only) by a colour or a number."""
    nt, N, L = nodes(m)
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b, v = p.inputs['Base Color'], N('ShaderNodeVectorMath')
    v.operation, v.inputs[1].default_value = 'MULTIPLY', (color,) * 3 if not isinstance(color, str) else rgb(color)[:3]
    if b.is_linked:
        L(b.links[0].from_socket, v.inputs[0])
    else:
        v.inputs[0].default_value = tuple(b.default_value)[:3]
    L(v.outputs[0], b)


def on(c, x, y, z=0):
    """A point on a coin: x right, y up on its face, z out of it."""
    return c.matrix_world @ V3((x, y, z))


def freeze(h):
    """Keeps the pose and lets go of the animation, so that single bones can be turned."""
    rig = h['rig']
    e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    B = {b.name: b.matrix_basis.copy() for b in e.pose.bones}
    for t in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(t)
    for b in rig.pose.bones:
        b.matrix_basis = B[b.name]
    bpy.context.view_layer.update()
    return h


def bend(h, bone, axis, deg):
    """Turns a bone (after freeze) about a direction of the world, at its own root."""
    rig = h['rig']
    b = rig.pose.bones[bone]
    ax = (rig.matrix_world.to_3x3().inverted() @ V3(axis)).normalized()
    p = b.head.copy()
    b.matrix = Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-p) @ b.matrix
    bpy.context.view_layer.update()


def reach(h, bone, at, chain=2, pole=None):
    """Lets an arm or a leg end at a point: `bone` is the last long one (the forearm)."""
    t = link(bpy.data.objects.new('goal', None)); t.location = at
    c = h['rig'].pose.bones[bone].constraints.new('IK')
    c.target, c.chain_count = t, chain
    if pole is not None:
        q = link(bpy.data.objects.new('pole', None)); q.location = pole
        c.pole_target = q
    bpy.context.view_layer.update()

RUNES = (  # our own signs: rings, hooks, points and bars, like nothing one can spell
    'M50 6 L50 34 M50 34 C76 34 76 74 50 74 C24 74 24 34 50 34 Z M42 54 L58 54 M26 88 L42 82 M74 88 L58 82',
    'M68 12 C28 14 28 66 68 68 M50 40 L84 40 M30 90 L74 90 M52 78 L52 98',
    'M50 8 L72 34 L50 60 L28 34 Z M50 60 L50 96 M32 78 C40 88 60 88 68 78',
    'M20 26 C34 6 66 6 80 26 M50 14 L50 58 M50 58 C66 58 66 82 50 82 C34 82 34 58 50 58 Z',
    'M50 50 C58 42 66 52 58 62 C46 74 28 60 34 40 C42 16 78 20 80 50 M22 84 L44 96',
    'M16 36 C30 60 70 60 84 36 M50 54 L50 72 M50 72 C62 72 62 92 50 92 C38 92 38 72 50 72 Z M50 14 L50 34',
    'M18 40 C34 20 44 60 60 40 C70 28 78 34 82 40 M18 66 C34 46 44 86 60 66 C70 54 78 60 82 66 M50 6 L50 20',
    'M50 20 C80 20 80 80 50 80 C20 80 20 20 50 20 Z M50 4 L50 34 M50 66 L50 96')


def rune(k, at, size, color, power=8, turn=None):
    """A written sign of light that faces the camera (or lies as `turn` says)."""
    R = turn or bpy.context.scene.camera.rotation_euler.to_matrix()
    m = shine(color, power)
    for line in ui.path(RUNES[int(k) % len(RUNES)] + ' ', .01):
        P = [V3((x * size, y * size, 0)) for x, y in line]
        if len(P) == 2:
            P = [P[0] + (P[1] - P[0]) * t for t in (0, .25, .5, .75, 1)]
        n = len(P) - 1
        tube([V3(at) + R @ q for q in P], [size * (.018 + .026 * math.sin(math.pi * i / n) ** .5) for i in range(n + 1)], m, 8)


def shell(c, r0, r1, z, a0, a1, thick, mat, edge=None, n=14):
    """A curved plate of armour round the middle of a coin, from angle a0 to a1; edge: the material of a line of light along its inside."""
    V, F = [], []
    for a in np.linspace(a0, a1, n):
        for r, q in ((r0, 0), (r1, -.10), (r1, -.10 - thick), (r0, -thick)):
            V.append(on(c, r * math.cos(a), r * math.sin(a), z + q))
    for i in range(n - 1):
        F += [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for k in range(4)]
    F += [(3, 2, 1, 0), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]
    o = mesh(V, F, mat, False, 'plate')
    b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments = .025, 3
    if edge:
        tube([on(c, (r0 + .05) * math.cos(a), (r0 + .05) * math.sin(a), z + .012) for a in np.linspace(a0 + .06, a1 - .06, n)], .012, edge, 8)
    return o


def soft(color, power=3.0, alpha=.6, edge=1.4, grain=9.0):
    """Light without a hard outline: it fades towards the edge of its shape and flickers inside. For fire and streams."""
    m = bpy.data.materials.new('soft')
    nt, N, L = nodes(m)
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out, e, t, x, lw, a, b, n, c, g = (N('ShaderNode' + s) for s in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'MixShader', 'LayerWeight', 'Math', 'Math', 'TexNoise', 'TexCoord', 'MapRange'))
    lw.inputs[0].default_value = .5
    a.operation = 'SUBTRACT'; a.inputs[0].default_value = 1; L(lw.outputs['Facing'], a.inputs[1])
    b.operation = 'POWER'; b.inputs[1].default_value = edge; L(a.outputs[0], b.inputs[0])
    L(c.outputs['Object'], n.inputs['Vector']); n.inputs['Scale'].default_value = grain
    L(n.outputs[0], g.inputs['Value'])
    for k, v in (('From Min', .36), ('From Max', .62), ('To Min', .3 * alpha), ('To Max', alpha)):
        g.inputs[k].default_value = v
    f = N('ShaderNodeMath'); f.operation = 'MULTIPLY'; L(b.outputs[0], f.inputs[0]); L(g.outputs[0], f.inputs[1])
    e.inputs[0].default_value, e.inputs[1].default_value = rgb(color), power
    L(f.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


def teardrop(at, h, w, lean=(0, 0), seed=1, colors=('#ff5a14', '#ff9a2c', '#fff0c0'), power=5):
    """One single flame: hulls inside each other, round below and drawn out to a tongue above, with two small tongues at its side."""
    at, g = V3(at), np.random.RandomState(seed)
    T = np.linspace(0, 1, 40)
    prof = lambda t: (math.sin(math.pi * t ** .62) ** 1.15) * (1 - t) ** .25 + .0015
    way = lambda t, k: at + V3((lean[0] * t * t + .10 * h * math.sin(5.2 * t + k) * t, lean[1] * t * t, h * t))
    for k, (f, u, c, al, pw) in enumerate(((1, 1, colors[0], .22, .6), (.84, .9, colors[0], .4, .8), (.62, .74, colors[1], .55, 1), (.36, .5, colors[2], 1, 1.3))):
        tube([way(t * u, .6) for t in T], [w * f * prof(t) for t in T], soft(c, power * pw * 1.2, min(1, al * 1.8), 1.1, 6), 32)
    for k in range(3):
        u, a = g.uniform(.45, .8), g.uniform(-1, 1)
        tube([way(t * u, .6 + a) + V3((a * w * (.7 + .5 * t), 0, .1 * h)) for t in T], [w * .3 * prof(t) for t in T], shine(colors[k % 2], power * .8, .45), 16)


def glint(at, r, color='#ffffff', power=14):
    """Light caught by an edge: a thin star with four rays, facing the camera."""
    R = bpy.context.scene.camera.rotation_euler.to_matrix() @ Matrix.Rotation(.3, 3, 'Z')
    P = [V3(at) + R @ V3((q * math.cos(a), q * math.sin(a), 0)) for a, q in ((TAU * k / 8, (r if k % 4 == 0 else r * .62) if k % 2 == 0 else r * .045) for k in range(8))]
    mesh([V3(at)] + P, [(0, k + 1, (k + 1) % 8 + 1) for k in range(8)], shine(color, power), False, 'glint')


def blade(a, b, width, bow, mat, side=(0, -1, 0), n=24):
    """A slim curved blade with a ridge, from the guard a to the point b; bow: how far it is bent."""
    a, b = V3(a), V3(b)
    d = (b - a).normalized(); s = d.cross(V3(side)).normalized(); q = s.cross(d)
    V, F = [], []
    for i in range(n):
        t = i / (n - 1)
        p = a + (b - a) * t + s * bow * 4 * t * (1 - t)
        w = width * min(1, (1 - t) / .16) ** .7 + .001
        V += [p + s * w * .5, p + q * w * .11, p - s * w * .5, p - q * w * .11]
    for i in range(n - 1):
        F += [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for k in range(4)]
    return mesh(V, F, mat, False, 'blade')


def amber(core='#ff9a1a', rim='#8a2c00', power=.30):
    """Honey: light gathers in the middle, the edges are deep and dark, the surface is wet."""
    m = solid(rim, .06)
    nt, N, L = nodes(m)
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    lw, r = N('ShaderNodeLayerWeight'), N('ShaderNodeValToRGB')
    lw.inputs[0].default_value = .45
    L(lw.outputs['Facing'], r.inputs[0])
    e = r.color_ramp.elements
    e[0].color, e[1].color = rgb(core), rgb(rim); e[0].position, e[1].position = .05, .75
    L(r.outputs[0], p.inputs['Emission Color']); L(r.outputs[0], p.inputs['Base Color'])
    p.inputs['Emission Strength'].default_value = power
    p.inputs['Coat Weight'].default_value, p.inputs['Coat Roughness'].default_value = 1, .02
    m.cycles.emission_sampling = 'NONE'
    return m


def syrup(blobs, mat, res=.035):
    """Something thick that runs together: a list of (point, radius)."""
    d = bpy.data.metaballs.new('syrup'); d.resolution, d.render_resolution, d.threshold = res, res, .3
    for p, r in blobs:
        e = d.elements.new(); e.co, e.radius = V3(p), r
    d.materials.append(mat)
    return link(bpy.data.objects.new(f'syrup{len(bpy.data.objects)}', d))


def thread(a, b, sag, r, mat, thin=.16):
    """A thread pulled out of something sticky: thick at both ends, thin in the middle."""
    a, b = V3(a), V3(b)
    T = np.linspace(0, 1, 28)
    return tube([a + (b - a) * t - V3((0, 0, sag * 4 * t * (1 - t))) for t in T], [r * (thin + (1 - thin) * abs(2 * t - 1) ** 2.6) for t in T], mat, 14)


def spiral(a, b, turns, r, wire, mat, squeeze=1.0, n=None):
    """A coil spring from a to b."""
    a, b = V3(a), V3(b)
    d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u)
    n = n or int(turns * 28)
    return tube([a + (b - a) * (i / n) + (u * math.cos(TAU * turns * i / n) + w * math.sin(TAU * turns * i / n)) * r for i in range(n + 1)], wire, mat, 12)


def cubes(items, mat, soft_=.12):
    """Many small blocks as one mesh: (middle, edge length, 3 x 3 turn)."""
    V, F = [], []
    for p, s, R in items:
        i = len(V)
        V += [V3(p) + R @ V3((x * s / 2, y * s / 2, z * s / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        F += [(i + a, i + b, i + c, i + d) for a, b, c, d in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    o = mesh(V, F, mat, False, 'cubes')
    b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments = items[0][1] * soft_, 2
    return o


def water(low='#0a2f7a', mid='#1a86d8', high='#9af2ff', h=3.6):
    """Thick water: dark below, light shining through where it is thin and high; the edges mirror the sky."""
    m = bpy.data.materials.new('water')
    nt, N, L = nodes(m)
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    g, s, k, r, n, b = (N('ShaderNode' + q) for q in ('NewGeometry', 'SeparateXYZ', 'MapRange', 'ValToRGB', 'TexNoise', 'Bump'))
    L(g.outputs['Position'], s.inputs[0]); L(s.outputs['Z'], k.inputs['Value']); k.inputs['From Max'].default_value = h
    L(k.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].color, e[1].color = rgb(low), rgb(high); q = e.new(.55); q.color = rgb(mid)
    L(r.outputs[0], p.inputs['Base Color']); L(r.outputs[0], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value, p.inputs['Roughness'].default_value = .22, .07
    p.inputs['Coat Weight'].default_value, p.inputs['Coat Roughness'].default_value = 1, .03
    v = N('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; v.inputs[1].default_value = (2.2, 5, 1.1)
    L(g.outputs['Position'], v.inputs[0]); L(v.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 1.6, 3
    L(n.outputs[0], b.inputs['Height']); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .5, .12
    L(b.outputs[0], p.inputs['Normal'])
    m.cycles.emission_sampling = 'NONE'
    return m


def balls(items, mat):
    """Foam and drops: many small balls (middle, radius) as one mesh."""
    ico = [(-.526, 0, .851), (.526, 0, .851), (-.526, 0, -.851), (.526, 0, -.851), (0, .851, .526), (0, .851, -.526), (0, -.851, .526), (0, -.851, -.526), (.851, .526, 0), (-.851, .526, 0), (.851, -.526, 0), (-.851, -.526, 0)]
    tri = [(0, 4, 1), (0, 9, 4), (9, 5, 4), (4, 5, 8), (4, 8, 1), (8, 10, 1), (8, 3, 10), (5, 3, 8), (5, 2, 3), (2, 7, 3), (7, 10, 3), (7, 6, 10), (7, 11, 6), (11, 0, 6), (0, 1, 6), (6, 1, 10), (9, 0, 11), (9, 11, 2), (9, 2, 5), (7, 2, 11)]
    V, F = [], []
    for p, r in items:
        i = len(V)
        V += [V3(p) + V3(c) * r for c in ico]
        F += [tuple(i + k for k in f) for f in tri]
    o = mesh(V, F, mat, name='balls')
    b = o.modifiers.new('s', 'SUBSURF'); b.levels = b.render_levels = 1
    return o


def bloom(at, r, facing, mat, open_=1.0, seed=1, rings=((5, .34, .95), (6, .62, .62), (7, .92, .28), (8, 1.15, -.05))):
    """An opening rose of cupped petals. facing: where it looks; each ring: how many petals, how long, how upright (1) or spread (0)."""
    g = np.random.RandomState(seed)
    Q = V3(facing).to_track_quat('Z', 'Y').to_matrix()
    V, F, nu, nv = [], [], 11, 12
    for k, (n, size, up) in enumerate(rings):
        for i in range(n):
            a0 = TAU * (i + .5 * k) / n + g.normal(0, .07)
            up_ = up / open_ + g.normal(0, .05)
            i0 = len(V)
            for b in range(nv):
                v = b / (nv - 1)
                for c in range(nu):
                    u = 2 * c / (nu - 1) - 1
                    w = (.95 * TAU / n) * (1.0 - .30 * v ** 3)            # petals of a ring overlap
                    a = a0 + u * w * .62
                    tip = v * (1 - .13 * abs(u) ** 3 + .05 * (1 - abs(u)) ** 2)
                    out = size * (.10 + .72 * tip * (1.15 - .75 * up_)) + .10 * size * tip ** 5 * (1.6 - up_)
                    z = size * (.95 * tip * (.35 + .65 * up_) - .22 * tip ** 6 * (1.5 - up_)) - .10 * k + .05 * u * (i % 2 * 2 - 1)
                    out += .05 * size * u * u
                    V.append(V3(at) + Q @ (V3((out * math.cos(a), out * math.sin(a), z)) * r))
            F += [(i0 + b * nu + c, i0 + b * nu + c + 1, i0 + (b + 1) * nu + c + 1, i0 + (b + 1) * nu + c) for b in range(nv - 1) for c in range(nu - 1)]
    o = mesh(V, F, mat, name='bloom')
    d = o.modifiers.new('d', 'SOLIDIFY'); d.thickness = .018 * r
    d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1
    return o


def bramble(path, r, bark, thorn, vein=None, seed=1, every=5, grow=1.0):
    """A thorny shoot along a path (points, already smooth); vein: the material of the light that runs along it."""
    g = np.random.RandomState(seed)
    P = [V3(p) for p in path]; n = len(P)
    R = [r * (1 - .55 * grow * i / n) * (1 + .10 * math.sin(i * 1.3)) for i in range(n)]
    tube(P, R, bark, 14)
    eye = bpy.context.scene.camera.location
    for i in range(2, n - 2, every):
        d = (P[i + 1] - P[i - 1]).normalized()
        o = d.orthogonal().normalized(); o.rotate(Matrix.Rotation(g.uniform(0, TAU), 3, d))
        L = R[i] * g.uniform(2.2, 3.4)
        tube([P[i] + o * R[i] * .7 + (o * L + d * L * .5 * t) * t for t in (0, .25, .5, .75, 1)], [R[i] * f for f in (.62, .40, .23, .1, .004)], thorn, 10)
    if vein:
        tube([p + (eye - p).normalized() * q * 1.10 for p, q in zip(P, R)], [q * .12 for q in R], vein, 8)


def smooth(points, n=60):
    """A soft curve through points."""
    P = [V3(p) for p in points]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(n):
        t = i / (n - 1) * (len(P) - 3); k = min(int(t), len(P) - 4); t -= k
        a, b, c, d = P[k:k + 4]
        out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def boulders(*a, rough=.35, **k):
    """rocks(), but split and worn like real stone instead of cut like dice."""
    o = rocks(*a, **k)
    size = a[3] if len(a) > 3 else k.get('size', .2)
    m = o.data.materials[0]
    if 'aged' not in m:
        m['aged'] = 1; age(m, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), 1.4)
    b = o.modifiers.new('s', 'SUBSURF'); b.subdivision_type, b.levels, b.render_levels = 'SIMPLE', 3, 3
    for scale, f in ((1.1, 1), (.35, .35)):
        t = bpy.data.textures.new('stone', 'VORONOI' if f == 1 else 'CLOUDS'); t.noise_scale = size * scale * 1.6
        d = o.modifiers.new('d', 'DISPLACE'); d.texture, d.strength, d.mid_level, d.texture_coords = t, size * rough * f * 1.6, .5, 'GLOBAL'
    return o


def splinters(n, lo, hi, size, mat, towards=(0, -1, .3), seed=1):
    """Long broken pieces of wood that fly in one direction."""
    g = np.random.RandomState(seed)
    V, F = [], []
    for _ in range(n):
        p = V3(g.uniform(lo, hi)); d = (V3(towards) + V3(g.normal(0, .6, 3))).normalized()
        a = d.orthogonal().normalized(); a.rotate(Matrix.Rotation(g.uniform(0, TAU), 3, d)); b = d.cross(a)
        L, w, t = size * g.uniform(.6, 1.7), size * g.uniform(.12, .28), size * .07
        i = len(V)
        V += [p + d * x + a * y + b * z for z in (-t, t) for x, y in ((-L * g.uniform(.6, 1), -w), (-L * .7, 0), (-L * g.uniform(.6, 1), w), (L * g.uniform(.5, .9), w), (L, g.uniform(-.5, .5) * w), (L * g.uniform(.4, .8), -w))]
        F += [(i + 5, i + 4, i + 3, i + 2, i + 1, i), tuple(range(i + 6, i + 12))] + [(i + k, i + (k + 1) % 6, i + 6 + (k + 1) % 6, i + 6 + k) for k in range(6)]
    return mesh(V, F, mat, False, 'splinters')


def cracks(at, reach_, mat, n=9, w=.05, seed=1, z=.012):
    """Cracks that run over the ground from a point."""
    g = np.random.RandomState(seed)
    for k in range(n):
        a = TAU * k / n + g.uniform(-.25, .25)
        P, p, L = [], V3((at[0], at[1], z)), reach_ * g.uniform(.5, 1.1)
        for i in range(12):
            P.append(p.copy()); a += g.normal(0, .28)
            p += V3((math.cos(a), math.sin(a), 0)) * L / 12
        q = [w * (1 - i / 12) * g.uniform(.6, 1.2) + .002 for i in range(12)]
        V = [P[i] + V3((-math.sin(a), math.cos(a), 0)) * q[i] * s for i in range(12) for s in (-1, 1)]
        mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(11)], mat, False, 'crack')


def breakage(c, start, angle, length, w=.045, seed=1, forks=2, z=.205, mat=None):
    """A real crack over the face of a coin: broad and jagged, dark, with a light broken edge beside it."""
    g = np.random.RandomState(seed)
    mat = mat or (solid('#0c0705', 1), solid('#d8b98a', .7))
    x, y, a, P = start[0], start[1], math.radians(angle), []
    for i in range(11):
        P.append((x, y)); b = a + g.normal(0, .55); d = length / 10 * g.uniform(.6, 1.4)
        x += math.cos(b) * d; y += math.sin(b) * d
    W = [w * (1 - i / 10.5) * g.uniform(.6, 1.3) for i in range(11)]
    n = V3((-math.sin(a), math.cos(a), 0))
    for m, off, f, dz in ((mat[1], .55, .55, -.004), (mat[0], 0, 1, 0)):
        V = [on(c, *(V3((px, py, z + dz)) + n * (q * f * s_ + w * off * (1 - i / 11)))) for i, ((px, py), q) in enumerate(zip(P, W)) for s_ in (-.5, .5)]
        mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(10)], m, False, 'crack')
    for k in range(forks):
        i = g.randint(2, 7)
        breakage(c, P[i], angle + g.choice([-1, 1]) * g.uniform(35, 65), length * .4, w * .6, seed + 7 + k, 0, z, mat)


def cut(c, angle, off, side, slip=(0, 0, 0), fill='gold'):
    """Leaves only one side (1 or -1) of a coin along a line on its face (angle in degrees, off from the middle) and shifts it by slip."""
    import bmesh
    a = math.radians(angle)
    co, no = V3((-math.sin(a) * off, math.cos(a) * off, 0)), V3((-math.sin(a), math.cos(a), 0))
    dg = bpy.context.evaluated_depsgraph_get()
    for name in list(c['parts']):
        o = bpy.data.objects[name]
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        B, T = bmesh.new(), o.matrix_local.copy()
        B.from_mesh(me); B.transform(T)
        r = bmesh.ops.bisect_plane(B, geom=B.verts[:] + B.edges[:] + B.faces[:], plane_co=co, plane_no=no * side, clear_inner=True)
        bmesh.ops.holes_fill(B, edges=[e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)])
        B.transform(T.inverted()); B.to_mesh(me); B.free()
        q = link(bpy.data.objects.new(name + '_cut', me)); q.parent = c
        q.matrix_local = Matrix.Translation(slip) @ T
        bpy.data.objects.remove(o)


def tablet(at, R, s, k, light, power, frame, slab):
    """A small clay tablet in a frame with three signs; the light of the signs tells how old it is."""
    def box(w, h, d, m, z):
        o = cubes([(V3((0, 0, 0)), 1, Matrix.Identity(3))], m, .0)
        o.modifiers.clear()
        o.matrix_world = Matrix.Translation(V3(at) + R @ V3((0, 0, z))) @ R.to_4x4() @ Matrix.Diagonal((w, h, d, 1))
        b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments = .12, 3
        return o
    box(s * .86, s * 1.36, s * .16, frame, 0); box(s * .70, s * 1.20, s * .16, slab, s * .02)
    for i in range(3):
        rune(k + i * 3, V3(at) + R @ V3((0, s * (.37 - .37 * i), s * .115)), s * .36, light, power, R)


def calm(k):
    """Sets how strongly the glowing parts of all monsters shine (hero() gives them 5)."""
    for m in bpy.data.materials:
        if m.name.startswith('glow') and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    n.inputs['Emission Strength'].default_value = k


def fan_fire(c, n=70, far=4.2, seed=1, colors=('#ff3a0c', '#ff6a18', '#ffc060'), power=3, r=.042, open_=.25):
    """A stream of fire that runs against a coin and splits on it to all sides; the side towards the camera stays open (open_),
    so that the emblem is seen."""
    g = np.random.RandomState(seed)
    M = c.matrix_world
    eye = (M.inverted() @ bpy.context.scene.camera.location); eye.z = 0; eye.normalize()
    k = 0
    while k < n:
        a, q, s = g.uniform(0, TAU), g.uniform(.0, 1), g.uniform(.8, 1.25)
        if math.cos(a) * eye.x + math.sin(a) * eye.y > open_ or g.uniform() > .5 + .5 * abs(math.sin(a * 2 + seed)):
            continue
        k += 1
        d0 = g.uniform(.25, 1) * far
        w1, w2, w3 = g.uniform(-.3, .3), g.uniform(-.14, .14), g.uniform(-.4, .4)
        P, R = [], []
        big = g.uniform(.35, 1.0) ** 2 * 4.2
        for t in np.linspace(0, 1, 30):
            d = d0 * (1 - t / .55) if t < .55 else 0
            near = max(0, 1 - d / 1.1)
            rho = .35 + .75 * q + near ** 2 * (1.22 - .35 - .75 * q) + max(0, t - .55) * 1.5 * s
            z = .1 + d if t < .55 else .1 - 5.2 * (t - .55) ** 1.4 * s
            b = a + w1 * math.sin(7 * t + a) + w3 * t
            P.append(M @ V3((rho * math.cos(b), rho * math.sin(b) + w2 * math.sin(8 * t + a), z)))
            R.append(r * big * (math.sin(math.pi * min(1, t + .03)) ** .8) * (1 - .5 * t) + .002)
        tube(P, R, soft(colors[2] if k % 5 == 0 else colors[k % 2], power * g.uniform(.6, 1.6), g.uniform(.45, 1), 1.3, 5), 12)


@art
def way_dragon():
    """Wyrmblood: a great one costs one tribute instead of two; on the rim of the emblem one flame burns, the other is only smoke."""
    stage('dragon', sky=.07, dark=.35, at=(6.5, 0, 0))
    GRADE['flip'] = True                                            # the sign is the same from both sides
    h = hero('cindermaw', 'attack', 1.0, at=(1.35, 2.0, -.95), face=-24, size=1.75, glow=.35)
    c = coin('dragon', (-.45, -1.4, 1.62), .80, face=16, tilt=-4, spin=-9)
    for o in c['parts']:
        o = bpy.data.objects[o]
        if o.data.materials[0].name.startswith('enamel'):
            o.data.materials[0] = solid('#6e0f0e', .35)
    reach(h, 'arm2.R', on(c, .46, 1.08, .1))
    reach(h, 'arm2.L', on(c, 1.14, .15, .2))
    camera((-1.0, -6.2, 1.0), (.2, 0, 2.2), lens=47, focus=(-.2, -1.2, 1.9), f=5, roll=-7)
    frame(.05)
    p, q = on(c, -.08, 1.10, .02), on(c, -.70, .86, .02)
    teardrop(p, .95, .15, (.10, 0), 1, ('#ff4a10', '#ff8a24', '#fff0c0'), 6)
    for k, (dx, w) in enumerate(((0, .075), (.05, .05), (-.04, .055))):
        P = smooth([q + V3(d) for d in ((dx, 0, .02), (.07 + dx, 0, .28), (-.07 - dx, 0, .60), (.10 + dx * 2, 0, .95), (-.04 - dx * 3, 0, 1.4))], 40)
        tube(P, [w * (.25 + 1.6 * t) * (1 - t) ** .5 + .002 for t in np.linspace(0, 1, 40)], soft('#aeb4c4', .55, .6, 1.1, 5), 14)
    orb(q + V3((0, 0, .02)), .03, '#ff4a1a', 3, '#ffa050')
    lamp('POINT', p + V3((0, -.35, .45)), '#ff8a3a', 1.8, size=.2)
    halo((.9, 6, 3.8), 3.4, '#a08c80', .55, 1.4)                    # one paler place of smoke behind the head
    lamp('AREA', (-3.5, -4.5, 4.5), '#ffe2d0', 9, to=(.3, -.5, 2.8), size=1.4)
    lamp('SPOT', (3.5, 6, 6), '#ff7a4a', 44, to=(.5, 0, 2.6), size=.4, angle=50)
    sparks(24, (-2, -2, 1), (2, 2, 4.5), '#ff8a30', .009, 8, 4, (0, 0, 1), .25, 4)
    mist(.004, '#988c88', hi=(30, 40, 14))


@art
def way_myth():
    """Unbroken Wall: fire splits on the shield that carries the emblem, over it and under it; behind it stands one who does not move."""
    stage('myth', sky=.08, dark=.35, at=(7, 0, 0))
    hero('gorrath', 'attack', .3, at=(1.02, 1.15, .22), face=-10, size=1.5, glow=.12, dark=.55)
    c = coin('myth', (-.32, -.75, 1.72), .86, face=-32, tilt=-2)
    camera((-.6, -6.0, 1.0), (.15, 0, 2.15), lens=42, focus=(-.1, -.5, 1.9), f=5, roll=6)
    frame(.05)
    fan_fire(c, 34, 2.4, seed=3, power=2.6, r=.034, open_=-.55)
    r_ = lambda x, y, z: on(c, x, y, z)
    sweep([r_(-1.2, .2, 4.4), r_(-1.0, .5, 2.2), r_(-.85, 1.05, .8), r_(-.95, 1.9, .1), r_(-1.0, 3.2, -.4)], [.7, .95, .7, .75, .4], '#ff5a14', 4.2, '#ffd890', seed=1)
    sweep([r_(-1.1, .1, 3.4), r_(-.9, .6, 1.5), r_(-.6, 1.25, .4), r_(-.5, 2.3, -.3)], [.25, .4, .3, .15], '#ffa040', 5, '#fff2d0', seed=6)
    sweep([r_(-1.2, -.2, 4.4), r_(-.9, -.4, 2.2), r_(-.35, -1.08, .55), r_(.55, -1.45, -.25), r_(1.7, -1.7, -1.6)], [.7, .95, .75, .8, .5], '#ff5a14', 4.2, '#ffd890', seed=2)
    sweep([r_(-1.0, -.1, 3.4), r_(-.8, -.55, 1.5), r_(-.1, -1.22, .25), r_(.9, -1.5, -.7)], [.25, .4, .35, .2], '#ffa040', 5, '#fff2d0', seed=7)
    lamp('POINT', r_(-.9, .9, 1.4), '#ff7a2a', 2.2, size=.4)
    lamp('POINT', r_(-.9, -.9, 1.4), '#ff7a2a', 1.4, size=.4)
    lamp('AREA', (4, -4, 4.5), '#8fb0ff', 4.5, to=(1, .5, 2.4), size=2)
    lamp('AREA', (.5, -5, 3.4), '#fff0d8', 1.4, to=(-.2, -.3, 1.8), size=1.2)
    lamp('SPOT', (3.0, 5, 6.5), '#a8c0ff', 40, to=(.8, .5, 2.4), size=.4, angle=50)
    sparks(26, (-2, -2, .8), (2, 2, 4.2), '#ffa040', .010, 8, 5, (1, .2, .2), .4, 4)
    mist(.004, '#9098a8', hi=(20, 25, 12))


@art
def way_undead():
    """Restless Dead: the emblem is a leaning gravestone, and out of the broken earth before it somebody bursts, back again."""
    stage('undead', sky=.14, dark=.3, at=(7, 0, 0))
    coin('undead', (.56, 1.0, 1.58), 1.25, face=-10, tilt=-4, spin=-15)
    for m in bpy.data.materials:                                   # the sign stays behind the pale bones
        if m.name.startswith('ivory'):
            dye(m, '#f0ead8')
    hero('skullip', 'summon', 1.0, at=(-.02, -.8, -.92), face=-66, size=1.45, glow=.10)
    for m in bpy.data.materials:                                   # his mane stays a dark ghost behind the skull
        if m.name.startswith('glow'):
            dye(m, .16)
    camera((-.3, -4.9, 2.0), (.05, 0, 1.25), lens=40, focus=(-.2, -.9, 1.2), f=5, roll=-5)
    frame(.10)
    soil = solid('#2c2420', .95)
    g = np.random.RandomState(4)
    for k in range(15):                                             # the rim of the hole: earth and slabs pushed up and outwards
        a = TAU * k / 15 + g.uniform(-.1, .1)
        boulders(5, (-.38 + math.cos(a) * .95, -.7 + math.sin(a) * .66, .02), .30, g.uniform(.20, .32), .5, soil, 20 + k)
    boulders(34, (-.35, -1.0, .0), 1.7, .10, .55, soil, 5)
    boulders(120, (0, .1, -.12), 3.2, .15, .10, soil, 12)
    boulders(34, (.55, .95, .1), 1.3, .19, .3, soil, 14)
    boulders(4, (.9, -2.9, -.1), .6, .24, .2, solid('#0b0d10', .9), 8)
    lamp('POINT', (-.4, -.6, .10), '#2affa8', 2.4, size=.25)
    lamp('POINT', (.1, .35, .5), '#2affa8', 1.0, size=.25)
    lamp('AREA', (-3.2, -4, 3.4), '#ffe6cc', 4.2, to=(-.4, -.8, 1.3), size=1.2)
    lamp('SPOT', (2.8, 4.5, 6.0), '#c8dcff', 34, to=(0, 0, 1.4), size=.4, angle=46)
    sparks(26, (-1.2, -1.4, .4), (1.2, .2, 3), '#6affc4', .009, 7, 6, (0, 0, 1), .2, 5, near=2)
    mist(.004, '#8c94a4', hi=(20, 25, 5))


@art
def way_shadow():
    """Veiled Blade: the blade has already struck; a cut of light runs through the emblem, and the fan closes before the face."""
    stage('shadow', sky=.22, dark=.45, at=(7, 0, 0))
    h = freeze(hero('corvaine', 'defend', .2, at=(-.62, -.2, -.45), face=16, size=1.15, glow=1.6))
    reach(h, 'arm2.R', spot_of(h, 'arm2.R') + V3((.10, -.10, -.70)))
    bend(h, 'hand.R', (1, 0, 0), -26)
    A, off, slip = -32, .16, (.13, -.05, .03)
    for side in (1, -1):
        c = coin('shadow', (.62, .9, 2.95), 1.22, face=-6, tilt=2, spin=0, glow=.9, colour='#dcd8ff')
        cut(c, A, off, side, slip if side > 0 else (0, 0, 0))
    camera((-.1, -4.9, 1.5), (0, 0, 2.55), lens=38, focus=(.2, .3, 2.6), f=5, roll=-5)
    frame(.04, -.06, .97)
    a = math.radians(A)
    line = [on(c, -math.sin(a) * (off + .035) + math.cos(a) * t, math.cos(a) * (off + .035) + math.sin(a) * t, .16) for t in np.linspace(-1.75, 1.75, 40)]
    tube(line, [.013 * math.sin(math.pi * i / 39) ** .5 + .001 for i in range(40)], shine('#ffffff', 6), 8)
    glint(on(c, math.cos(a) * 1.35 - math.sin(a) * off, math.sin(a) * 1.35 + math.cos(a) * off, .3), .24, '#ffffff', 6)
    lamp('SPOT', (-2.5, 5, 6.5), '#a8a4ff', 34, to=(-.4, 0, 2.4), size=.4, angle=46)
    lamp('AREA', (3.5, -3.5, 3), '#9aa4ff', 2.0, to=(0, 0, 2.5), size=1.6)
    lamp('AREA', (-2.5, -4, 3.4), '#ffe0d8', 2.4, to=(0, 0, 2.8), size=1.2)
    halo((.62, 1.9, 2.95), 2.6, '#6a62ff', .5, 1.8)
    mist(.005, '#9a9ab8', hi=(20, 25, 9))


@art
def way_sports():
    """Fresh Legs: the emblem is the relay baton; the tired one sinks back and has thrown it, the fresh one takes it at the top of the leap."""
    stage('sports', sky=.22, dark=.45, at=(7, 2, -1))
    b = freeze(hero('boundra', 'attack', 1.05, at=(-3.15, .35, -1.62), face=52, size=1.25, dark=.6, glow=.3))
    h = freeze(hero('strikara', 'attack', 1.0, at=(2.05, .75, .42), face=-46, size=1.55, glow=.6))
    c = coin('sports', (.0, -.2, 2.52), .74, face=-14, tilt=12, spin=-24)
    for x in (b, h):
        x['rig'].pose.bones['ball'].scale = (.001,) * 3
    bend(h, 'spine', (0, 1, 0), -18)                                # the body lies in the diagonal, one knee comes up
    bend(h, 'thigh.L', (1, 0, 0), -62); bend(h, 'shin.L', (1, 0, 0), 70)
    bend(h, 'thigh.R', (0, 1, 0), -20)
    reach(h, 'fore.R', on(c, .55, .98, .05))
    reach(b, 'arm2.R', on(c, -.75, -.95, .1))
    camera((-.3, -5.0, .8), (0, 0, 2.15), lens=37, focus=(.1, -.1, 2.3), f=5, roll=-6)
    frame(.03)
    sweep([(-1.75, -.5, .9), (-1.0, .1, 1.55), (-.1, .25, 2.4), (.9, .5, 3.4)], [.5, 1.0, 1.3, .7], '#ff7a22', 3.0, '#ffe0a0', seed=2)
    lamp('SPOT', (3.5, 3.5, 7), '#fff0d8', 60, to=(.8, .5, 2.6), size=.3, angle=40)
    lamp('AREA', (3.5, -3.5, 4.5), '#ffe8d0', 4, to=(.7, .4, 2.6), size=1.4)
    lamp('AREA', (-4, 1.5, 2.5), '#4a78ff', 6, to=(-1.3, -.4, 1.2), size=1.6)
    lamp('AREA', (-2, -4, 4.5), '#ffe8d0', 1.4, to=(-.1, -.2, 2.2), size=1)
    sparks(26, (-2, -1, .5), (2, 2, 4), '#ffc080', .009, 7, 6, (1, 0, 1), .15, 5, near=2)
    mist(.005, '#a8a8b8', hi=(20, 25, 12))


@art
def way_magician():
    """Arcane Rite: tablets circle the emblem, each larger and brighter than the last; the newest just leaps out of it."""
    stage('magician', sky=.16, dark=.35, at=(7, 0, 0))
    h = freeze(hero('ozymar', 'summon', .8, at=(-.12, .75, -1.02), face=-4, size=1.7, glow=.5))
    for k in range(3):                                             # his own tablets stay out of the picture
        h['rig'].pose.bones[f'tab{k}'].scale = (.001,) * 3
    for k in ('frame', 'sandb', 'sandn', 'sandw'):
        h['rig'].pose.bones[k].scale = (.001,) * 3
    at = V3((-.02, -.2, 1.58))
    c = coin('magician', at, .80, face=-6, tilt=-4, spin=10)
    q = V3((.86, -.9, 2.62))
    bend(h, 'head', (1, 0, 0), 16); bend(h, 'head', (0, 0, 1), 20)
    reach(h, 'arm2.R', on(c, -.50, 1.02, .25))
    camera((-.2, -5.2, 2.9), (.02, 0, 2.02), lens=40, focus=(.1, -.2, 1.9), f=5, roll=-5)
    frame(.08)
    frame_, slab = solid('#c9a56a', .5), solid('#3a2470', .5)
    turn = Euler((.62, -.26, 0)).to_matrix()
    look = bpy.context.scene.camera.rotation_euler.to_matrix()
    n = 6
    for k in range(n):
        a = 2.75 + 3.3 * k / (n - 1)
        g = k / (n - 1)
        tablet(at + V3((0, 0, .16)) + turn @ V3((1.16 * math.cos(a), 1.16 * math.sin(a) * .72, 0)), look @ Euler((.15 * math.sin(a), .45 * math.cos(a), .2 * math.sin(2 * a))).to_matrix(), .24 + .15 * g, k,
               '#ffcf80' if g > .6 else '#c8a0ff', .5 + 6 * g ** 2, frame_, slab)
    P = on(c, .62, .70, .15)
    sweep([P, P.lerp(q, .5) + V3((.08, 0, .10)), q], [.18, .5, .45], '#ffb050', 4, '#fff0c8', seed=3)
    tablet(q, look @ Euler((-.25, .35, -.22)).to_matrix(), .50, 4, '#fff2d0', 7, solid('#ffe6b0', .4, 0, '#ffb450', .8), solid('#6a4090', .4, 0, '#c070ff', .35))
    lamp('POINT', q + V3((-.35, .3, -.1)), '#ffc070', 1.6, size=.2)
    lamp('SPOT', (-2.6, -4.2, 4.6), '#ffe4cc', 15, to=spot_of(h, 'head'), size=.5, angle=20)
    lamp('AREA', (-3.2, -3.5, 2.2), '#ffe4cc', 1.8, to=(0, 0, 1.6), size=1.2)
    lamp('SPOT', (1.8, 5, 6.5), '#9a7aff', 30, to=(-.4, .5, 2.6), size=.4, angle=50)
    sparks(22, (-1.5, -1.5, 1), (2, 1.5, 3.6), '#ffd090', .008, 7, 3, (.4, 0, 1), .3, 4, near=2)
    mist(.003, '#9a94b0', hi=(20, 25, 9))


@art
def way_candy():
    """Honeyed Chains: the bat sticks to the emblem, and the honey pulls threads."""
    stage('candy', sky=.22, dark=.25, at=(7, 0, 0))
    h = hero('clobberack', 'attack', 1.5, at=(2.0, -.1, -.62), face=-14, size=1.16)
    rig = h['rig']; e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones['bat']
    lo, hi = rig.matrix_world @ e.head, rig.matrix_world @ e.tail
    shift = V3((.16, -.15, 2.62)) - hi                               # the end of the bat goes exactly here
    h['root'].location += shift; lo += shift; hi += shift
    bpy.context.view_layer.update()
    c = coin('candy', hi + V3((-1.52, .35, .10)), .92, face=16, tilt=-2, spin=-10)
    camera((-.1, -5.2, 1.0), (-.06, 0, 2.18), lens=35, focus=(-.3, .3, 2.3), f=5, roll=26)
    frame(.13, -.02, .86)
    honey = amber()
    g = np.random.RandomState(4)
    # a crust on the right half of the emblem, running down over the rim
    B = []
    for k in range(16):
        a, r = g.uniform(-1.0, 1.15), g.uniform(.84, 1.08)
        B.append((on(c, r * math.cos(a), r * math.sin(a), .13 if r < .9 else .16), g.uniform(.09, .14)))
    for x, y, n in ((.80, -.66, 7),):
        B += [(on(c, x, y - .075 * i, .15), .13 * (1 - .06 * i) + (.05 if i == n - 1 else 0)) for i in range(n)]
    syrup(B, honey)
    for k, (a, r, t, sag, q) in enumerate(((.62, .92, .98, .10, .13), (.02, .98, .86, .20, .15), (-.62, .98, .70, .30, .12))):    # three thick strands
        P, Q = on(c, r * math.cos(a), r * math.sin(a), .16), lo + (hi - lo) * t
        thread(P, Q, sag, q, honey, .42)
        syrup([(P, q * 1.9), (P + (Q - P) * .06, q * 1.6), (Q, q * 1.9), (Q + (P - Q) * .06, q * 1.6)], honey, .025)
    lamp('AREA', (-3.5, -4.5, 4), '#fff0e0', 4.5, to=(-.4, 0, 2.0), size=1.8)
    lamp('AREA', (4, -3, 2.5), '#ffb0d0', 5, to=(.8, 0, 1.8), size=2)
    lamp('SPOT', (.5, 5, 5.5), '#ffd48a', 22, to=(-.3, .3, 2.2), size=.4, angle=50)
    mist(.004, '#ffc8dc', hi=(20, 25, 9))


@art
def way_clockwork():
    """Gathering Hour: the emblem is the flywheel; she waits beside it, the spring pressed tight, the hand just before twelve."""
    stage('clockwork', sky=.09, dark=.22, at=(7, 0, -.5))
    h = hero('pistonne', 'attack', .6, at=(1.35, -.1, 0), face=-52, size=1.3)
    calm(2.5)
    c = coin('clockwork', (-.75, .5, 2.15), .82, face=14, tilt=0, spin=0)
    k = .82
    wheel = [ui.relief([ui.gear(24, 2.25, 2.0), ui.circle(1.72)], .26, -.12, 'bronze', .03)]
    wheel += [ui.relief(ui.turn(ui.rect(.16, .8, .02, 0, 1.4), TAU * i / 6 + .26), .14, -.1, 'iron', .02) for i in range(6)]
    wheel += [ui.relief(ui.rect(.05, .16 if i % 3 else .26, .01, *[1.86 * f(TAU * i / 12) for f in (math.sin, math.cos)]) if i % 6 == 0 else ui.circle(.045, 1.86 * math.sin(TAU * i / 12), 1.86 * math.cos(TAU * i / 12)), .05, .13, 'gold', .01) for i in range(12)]
    for o in wheel:
        o.parent = c
    a = math.radians(13)
    P = [on(c, 1.12 * math.sin(a), 1.12 * math.cos(a), .2), on(c, 1.98 * math.sin(a), 1.98 * math.cos(a), .2)]
    tube([P[0], P[0].lerp(P[1], .7), P[0].lerp(P[1], .72), P[1]], [.035, .05, .11, .004], solid('#ff5a20', .3, 0, '#ff5a20', 4), 12)
    a, b = spot_of(h, 'fore.L'), spot_of(h, 'upper.L')            # round the forearm, behind the raised fist
    b = a + (b - a).normalized() * .62
    spiral(a, b, 7, .25, .036, solid('#ff7a30', .25, .6, '#ff4a10', 1.4))
    d = (b - a).normalized()
    for q in (a, b):
        tube([q - d * .03, q + d * .03], .32, solid('#c08a4a', .25, 1), 32)
    lamp('POINT', a.lerp(b, .5) + V3((0, -.5, 0)), '#ff6a2a', .5, size=.2)
    camera((.05, -5.0, 1.1), (.1, 0, 2.15), lens=39, focus=(-.1, -.1, 2.1), f=5, roll=-6)
    frame(.07, .02, .95)
    lamp('AREA', (3.5, -4.5, 4), '#ffe6cc', 6, to=(.4, 0, 1.8), size=1.8)
    lamp('AREA', (-4, -3, 2.5), '#6a9aff', 3, to=(-.5, 0, 1.6), size=2)
    lamp('SPOT', (1, 5, 6.5), '#ffc89a', 40, to=(0, 0, 1.8), size=.4, angle=50)
    mist(.004, '#a09a98', hi=(20, 25, 9))


@art
def way_tech():
    """Iron Ascent: the emblem is the reactor in the chest; the armour closes round it in three steps, the outer plates still arriving."""
    stage('tech', sky=.16, dark=.35, at=(7, 0, -1))
    h = hero('ignis07', 'summon', .8, at=(0, 0, 0), face=-9, size=1.55, glow=.7)
    p = spot_of(h, 'turbine')
    c = coin('tech', p + V3((-.03, -.16, -.13)), .50, face=-10, tilt=4, glow=.7, colour='#6ff0ff', rim='steel')
    camera((-1.0, -5.6, 3.3), (p.x + .10, 0, p.z + .02), lens=45, focus=p, f=5, roll=5)
    frame(.05)
    plate = [solid('#9aa6b4', .32, .85), solid('#6d7683', .36, .85), solid('#3a404a', .42, .85)]
    for m in plate:
        age(m, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), .9, 'metal')
    edge = [shine('#5fe8ff', 2.6), shine('#38c8ea', 1.0), None]
    g = np.random.RandomState(6)
    for step, (r, z, w, n) in enumerate(((1.16, .10, .24, 8), (1.55, .22, .30, 8), (2.05, .50, .40, 8))):
        for k in range(n):
            a0 = TAU * k / n + .52 * step
            away = (0, .05, 1)[step] * g.uniform(.05, .42)          # the outer ring has not arrived yet
            if abs((a0 + .4) % TAU - math.pi / 2) < .62:
                continue                                           # the head stays free
            shell(c, r + away, r + away + w, z + away * 1.6, a0 + .05, a0 + TAU / n - .05 - .1 * step, .08, plate[step], edge[step])
    lamp('POINT', on(c, 0, 0, 1.3), '#5ff0ff', .45, size=.35)
    lamp('SPOT', (2.8, 4.5, 6.5), '#a8d4ff', 60, to=(0, 0, 3.0), size=.4, angle=50)
    lamp('SPOT', (-3.5, 3.5, 4.5), '#6aa0ff', 30, to=(0, 0, 2.6), size=.4, angle=50)
    lamp('SPOT', (-1.6, -4.5, 5.2), '#ffe6d0', 14, to=spot_of(h, 'eye'), size=.3, angle=15)
    mist(.004, '#a0a8b8', hi=(20, 25, 12))


@art
def way_dino():
    """Crushing Advance: the foot stamps the emblem into the ground so that it cracks, and the shield that stood in the way bursts."""
    stage('dino', sky=.05, dark=.14, at=(7, 0, 0))
    GRADE['flip'] = True                                            # the sign is the same from both sides
    h = freeze(hero('tricerion', 'attack', .3, at=(-.35, 1.15, 0), face=26, size=1.25, glow=1.0))
    c = coin('dino', (-.62, -1.05, .82), .82, face=-6, tilt=-22, spin=-10)
    for m in bpy.data.materials:
        if m.name.startswith('ivory'):
            dye(m, '#e6d8b8')
        elif m.name.startswith('enamel'):
            dye(m, .30)
    reach(h, 'arm2.R', on(c, .1, .96, 0) + V3((0, 0, .33)))
    camera((-.6, -6.0, 1.0), (.1, 0, 1.75), lens=41, focus=(-.3, -1.0, 1.2), f=5, roll=-8)
    frame(.15, -.03, .92)
    breakage(c, (.12, .98), -108, 1.25, .085, 3, 3)
    breakage(c, (-.02, 1.0), -160, .8, .06, 8, 1)
    cracks((-.6, -1.4), 1.9, solid('#080504', 1), 8, .06, 4)
    soil = solid('#4a3424', .95)
    boulders(34, (-.65, -.95, 0), 1.15, .17, .22, soil, 8)
    boulders(60, (-.5, -.6, .1), 2.6, .09, .8, soil, 3)
    splinters(17, (-1.8, -2.4, .9), (1.7, -.8, 1.9), .19, solid('#8a5a32', .6), (.3, -1, .5), 16)
    splinters(9, (-1.6, -2.4, .9), (1.6, -.8, 1.8), .14, solid('#aab0bc', .3, .9), (.3, -1, .5), 19)
    for x, z, r, k in ((1.0, 2.3, 2.6, .55), (2.2, 1.5, 2.0, .45), (.0, 1.4, 2.0, .40), (1.9, 3.0, 1.5, .3)):    # one light cloud of dust behind the head
        halo((x, 3.3, z), r, '#a9a4a8', k * .85, 1.4)
    lamp('SPOT', (3.5, 5, 6), '#ffd8a8', 40, to=(0, 0, 1.6), size=.4, angle=50)
    lamp('AREA', (-4.6, -2.2, 4.6), '#ffe8cc', 3.5, to=(0, -.5, 1.4), size=1.8)
    lamp('SPOT', (-2.2, -4.5, 3.6), '#ffe8cc', 16, to=on(c, .1, 1.1, .1), size=.4, angle=24)
    lamp('SPOT', (3.4, -4.4, 3.8), '#ffe2c0', 24, to=(1.0, -.4, 2.5), size=.6, angle=30)
    mist(.004, '#a89c90', hi=(20, 25, 6))


@art
def way_arcade():
    """Twice Risen: the emblem has burst into blocks, one half grey, one half lit; the builder's own arm flies back together with it."""
    stage('arcade', sky=.2, dark=.5, at=(7, 0, 0), turn=70)
    h = freeze(hero('blockard', 'attack', .35, at=(1.72, .85, -.7), face=-20, size=1.5, glow=1.6))
    a0, a1, a2 = (spot_of(h, n) for n in ('upper.R', 'fore.R', 'hand.R'))
    for n in ('fore.R',):
        h['rig'].pose.bones[n].scale = (.001,) * 3
    base = link(bpy.data.objects.new('base', None))
    base.location, base.rotation_euler = (-.62, -.1, 2.3), Euler((math.radians(90), 0, math.radians(-4)))
    bpy.context.view_layer.update()
    M, g, u = base.matrix_world, np.random.RandomState(5), .125
    heart = ('.XX.XX.', 'XXXXXXX', 'XXXXXXX', '.XXXXX.', '..XXX..', '...X...')
    sets = {}
    for i in range(-9, 10):
        for j in range(-9, 10):
            r = math.hypot(i, j)
            if r > 9.2:
                continue
            row, col = 3 - j, i + 3
            on_ = 0 <= row < 6 and 0 <= col < 7 and heart[row][col] == 'X'
            kind = 'heart' if on_ else 'rim' if r > 7.6 else 'gold' if r > 6.7 else 'enamel'
            z = {'heart': .9, 'rim': .9, 'gold': .5, 'enamel': 0}[kind]
            p, R, s = V3((i * u, j * u, z * u)), Matrix.Identity(3), u * .97
            dead = i * .85 - j * .15 < -.4                          # the left half has gone out
            out = max(0, (-i * .85 - j * .5) / 9 - .22)
            if out > 0:
                q = out * g.uniform(.4, 2.4) * (.35 if on_ else 1)
                p += V3((i / 9 * q * 1.5, j / 9 * q * 1.3 - q * .25, q * g.uniform(-.5, 1.6)))
                R = Euler(g.normal(0, 1.3 * min(1, q * 2), 3)).to_matrix()
            sets.setdefault((kind, dead), []).append((M @ p, s, M.to_3x3() @ R))
    look = {'rim': ('#c08a4a', .28, .95), 'gold': ('#ffcf6a', .25, .9), 'enamel': ('#17a8d4', .3, 0), 'heart': ('#fff4e0', .4, 0)}
    grey = {'rim': '#5a5c62', 'gold': '#6c6e74', 'enamel': '#23262c', 'heart': '#8f9299'}
    for (kind, dead), items in sets.items():
        c, ro, me = look[kind]
        cubes(items, solid(grey[kind], .7) if dead else solid(c, ro, me, *(('#ffe8c8', .35) if kind == 'heart' else ('#17a8d4', .12) if kind == 'enamel' else ())))
    # the arm: blocks on their way from the emblem to the shoulder; the nearer, the more it is an arm again
    arm, lit = [], []
    goal = V3((.25, -.45, 1.8))
    for k in range(64):
        t = g.uniform(0, 1)
        p = a0.lerp(goal, t) + V3(g.normal(0, .05 + .16 * t, 3))
        (lit if k % 6 == 0 else arm).append((p, .15 * (1.25 - .55 * t) * g.uniform(.7, 1.15), (M.to_3x3() @ Euler(g.normal(0, .15 + 1.0 * t, 3)).to_matrix())))
    cubes(arm, solid('#2f8fb8', .35, .2)); cubes(lit, solid('#ffe9b0', .3, 0, '#ffdf90', 2.5))
    camera((-.3, -4.9, 1.0), (.2, 0, 2.2), lens=41, focus=(-.3, 0, 2.2), f=5, roll=-6)
    frame(.05, .0, .95)
    sweep([goal + V3((-.5, .3, -.2)), goal.lerp(a0, .5) + V3((0, .25, .15)), a0 + V3((.1, .2, .1))], [.3, .8, .6], '#4ae0ff', 2.6, '#e8fbff', seed=4)
    lamp('POINT', goal.lerp(a0, .5) + V3((.1, -.9, .2)), '#8feaff', .8, size=.3)
    lamp('AREA', (-3, -4.5, 4.5), '#ffeedd', 3.5, to=(-.1, 0, 2.2), size=1.6)
    lamp('SPOT', (2, 5, 6), '#4ae0ff', 34, to=(.6, 0, 2.4), size=.4, angle=50)
    lamp('SPOT', (-3, 4, 5), '#ff6ac8', 14, to=(-.4, 0, 2.2), size=.4, angle=50)
    mist(.004, '#98a0b8', hi=(20, 25, 9))


@art
def way_fish():
    """Endless Tide: the wave breaks over the emblem; one falls back into it, the next one already rides out."""
    stage('fish', sky=.4, dark=.5, at=(7, 0, 0))
    # the wave: a cross-section that curls over, swept along a line that comes towards us on the right
    turn, foot = Matrix.Rotation(math.radians(-27), 3, 'Z'), V3((.5, .75, .25))

    def wave(u, t):
        """u along the wave (0 far left, 1 near right), t from the back over the crest to the lip."""
        size, roll = .98 + .48 * u ** 1.4, 1.75 - .35 * u
        if t < .4:
            q = t / .4
            p = V3((0, 2.4 - 2.0 * q, 3.2 * q ** 1.7 - .2))
        else:
            q = (t - .4) / .6
            a, r = math.pi / 2 + q * roll, 1.35 - .30 * q
            p = V3((0, .4 + r * math.cos(a), 1.65 + r * math.sin(a)))
        x = -4.6 + 8.4 * u
        ripple = .045 * math.sin(7 * x + 6 * t) + .03 * math.sin(15 * x - 13 * t)
        return foot + turn @ V3((x + .3 * math.sin(4 * t + x), (p.y + ripple) * size, (p.z + ripple) * size))
    nx, nt_ = 110, 70
    V = [wave(i / (nx - 1), j / (nt_ - 1)) for i in range(nx) for j in range(nt_)]
    F = [(i * nt_ + j, i * nt_ + j + 1, (i + 1) * nt_ + j + 1, (i + 1) * nt_ + j) for i in range(nx - 1) for j in range(nt_ - 1)]
    wet = water(h=4.2)
    mesh(V, F, wet, name='wave')
    g = np.random.RandomState(3)
    foam = []                                                       # one closed, soft edge of foam rolls over the lip
    for k in range(150):
        u = k / 149
        a, b = wave(u, .965), wave(u, 1.0)
        d = (b - a).normalized()
        lump = .5 + .5 * math.sin(23 * u) * math.sin(61 * u + 1)
        foam.append((b, .20 + .07 * lump))
        foam.append((b + d * (.10 + .14 * lump) + V3(g.normal(0, .025, 3)), .15 + .07 * lump))
        foam.append((a - d * .06 + V3(g.normal(0, .03, 3)), .13 + .05 * g.uniform()))
        if k % 5 == 0:
            foam.append((b + d * (.30 + .22 * g.uniform()) + V3((0, 0, -.05)), g.uniform(.10, .17)))
    white = solid('#e6f3f8', .7, 0, '#9fdcf0', .10); age(white, next(n for n in white.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), .8)
    syrup(foam, white, .04)
    coin('fish', (-.15, -.1, 1.42), 1.02, face=2, tilt=-6, spin=-14)
    hero('corallance', 'attack', .9, at=(2.5, 1.1, 1.95), face=-46, size=1.25)
    hero('razorfin', 'defend', .9, at=(-1.35, -1.45, .2), face=-60, size=.95, tilt=(0, 48), dark=.9)
    calm(2)
    camera((-.2, -5.6, .9), (.05, 0, 2.1), lens=40, focus=(0, -.3, 1.9), f=5, roll=7)
    frame(.05, .06, .87)
    drops = [(V3((g.uniform(-2.5, 2.5), g.uniform(-2.2, .4), g.uniform(.3, 3.8))), .012 + .05 * g.uniform() ** 3) for _ in range(60)]
    balls(drops, solid('#cfefff', .08))
    lamp('SPOT', (1.5, 5.5, 6), '#aef4ff', 60, to=(0, .5, 2), size=.4, angle=55)
    lamp('AREA', (-3.5, -4.5, 4), '#fff0dc', 5, to=(0, 0, 1.9), size=1.6)
    lamp('AREA', (4, -3, 2), '#4a9aff', 3, to=(.8, 0, 2), size=2)
    mist(.006, '#a8e4ff', hi=(20, 25, 9))


@art
def way_garden():
    """Blood Thorns: thorns have drained a knight's shield until it is grey and empty; its life runs red past the emblem into one opening flower."""
    stage('garden', sky=.22, dark=.28, at=(7, 0, 0))
    c = coin('garden', (.0, 0, 2.05), 1.0, face=-10, tilt=-4, spin=8)
    for m in bpy.data.materials:
        if m.name.startswith('ivory'):
            dye(m, '#cdb994')
        elif m.name.startswith('enamel'):
            dye(m, .55)
    camera((.1, -5.0, 1.4), (.0, 0, 2.15), lens=37, focus=(-.2, -.4, 2.1), f=5, roll=-6)
    frame(.09, .04, .90)
    # the shield of the one who pays
    S = link(bpy.data.objects.new('shield', None))
    S.location, S.rotation_euler, S.scale = (1.0, -.75, 1.05), (Euler((math.radians(74), math.radians(0), math.radians(-24))).to_matrix() @ Matrix.Rotation(math.radians(-22), 3, 'Z')).to_euler(), (.72,) * 3
    kite = 'M50 4 C62 13 78 16 90 15 C90 54 78 82 50 98 C22 82 10 54 10 15 C22 16 38 13 50 4 Z'
    inner = 'M50 17 C60 24 70 27 80 27 C79 54 70 74 50 86 C30 74 21 54 20 27 C30 27 40 24 50 17 Z'
    dead, dull = solid('#8d8f90', .75, .35), solid('#55585a', .9)
    for d, z, h_, m in ((kite, 0, .16, dead), (inner, .10, .09, dull), ('M46 20 L54 20 L54 84 L46 84 Z', .17, .06, dead), ('M22 42 L78 42 L77 50 L23 50 Z', .17, .06, dead)):
        o = ui.relief(ui.path(d, .021), h_, z, 'steel', .03); o.data.materials[0] = m; o.parent = S
    bpy.context.view_layer.update()
    at = lambda x, y, z: S.matrix_world @ V3((x, y, z))
    bark, thorn, vein = solid('#2b4420', .6), solid('#7a4a34', .5), shine('#ff1020', 3.2)
    petal = solid('#8e0618', .55, 0, '#ff1020', .05)
    for m, k in ((bark, 1.6), (thorn, 1.0), (petal, .9), (dead, 1.3), (dull, 1.3)):
        age(m, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), k)
    head = V3((-.80, -.95, 3.12)); look = V3((.42, -1, .12))
    wind = lambda a0, a1, n, w, f: [on(c, (1.03 + w * math.cos(f * a)) * math.cos(a), (1.03 + w * math.cos(f * a)) * math.sin(a), w * math.sin(f * a) - .02) for a in np.linspace(a0, a1, n)]
    bramble(smooth([at(.9, -.25, .0), at(.5, .15, .40), at(-.1, .28, .42), at(-.75, .55, .2)] + wind(-.35, 2.7, 24, .26, 4) + [head + V3((.05, .55, -.75)), head + V3((-.05, .15, -.1))], 140), .115, bark, thorn, None, 1, 5, .3)
    bramble(smooth([at(-.9, -.75, -.1), at(-.3, -.42, .40), at(.45, -.30, .36), at(.98, .25, -.1), on(c, 1.35, .75, -.2)] + wind(.55, -3.9, 30, .24, 5) + [on(c, -1.35, .55, .2), head + V3((-.25, .4, -.55))], 140), .10, bark, thorn, None, 2, 5, .3)
    bramble(smooth([(-2.6, .9, 1.5), (-1.7, .5, 1.05)] + wind(3.5, 5.3, 20, .27, 4) + [at(-.2, .1, -.3), at(.5, -.1, -.4)], 110), .085, bark, thorn, None, 3, 4, .5)
    bloom(head, .64, look, petal, rings=((4, .30, 1.0), (5, .50, .85), (6, .72, .62), (7, .95, .38), (8, 1.15, .1)))
    orb(head + look.normalized() * .14, .08, '#ff5a4a', 3, '#ffd0a0')
    # what flows: one stream from the broken shield round the emblem into the flower, brighter on its way
    way = [at(.35, -.2, .5), on(c, .98, -.55, .42)] + [on(c, 1.17 * math.cos(a), 1.17 * math.sin(a), .40) for a in np.linspace(-.2, 2.05, 6)] + [head + V3((.12, -.25, -.05))]
    sweep(way, [.10, .16, .18, .20, .22, .25, .28, .30, .22], '#ff1424', 5, '#ffb0a0', seed=3, n=140)
    tube(smooth(way, 90), [.008 + .024 * i / 89 for i in range(90)], shine('#ff3a3a', 6), 10)
    lamp('POINT', head + look * .6, '#ff4a48', .5, size=.15)
    breakage(S, (.35, .75), -115, 1.5, .10, 5, 3, .27)
    lamp('SPOT', (-3.5, -4.5, 4.2), '#fff0dc', 20, to=(-.1, 0, 2.3), size=1.0, angle=32)
    lamp('AREA', (3.5, -3, 3), '#d8e4ff', 2.0, to=(1.2, -.5, 1.2), size=1.4)
    lamp('SPOT', (1, 5.5, 6), '#d8ffb0', 45, to=(.2, .2, 2.0), size=.4, angle=50)
    sparks(24, (-2, -1.5, 1), (2, 2, 4), '#ff5a5a', .008, 6, 3, (-1, 0, 1), .3, 5, near=2)
    mist(.005, '#a4b0a8', hi=(20, 25, 9))
