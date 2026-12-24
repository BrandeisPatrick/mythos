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
    face 0 looks at the viewer, tilt leans it back, spin turns it in its own plane, glow lights the sign from inside."""
    seen = set(bpy.data.objects)
    ui.medal(0, 0, ui.DECKS[deck], deck, 1.0, rim)
    ui.lathe([(1e-4, -.17), (.98, -.17), (1.07, -.13), (1.1, -.05), (1.1, .01)], rim)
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
        tube([p + (eye - p).normalized() * q * .92 for p, q in zip(P, R)], [q * .22 for q in R], vein, 8)


def smooth(points, n=60):
    """A soft curve through points."""
    P = [V3(p) for p in points]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(n):
        t = i / (n - 1) * (len(P) - 3); k = min(int(t), len(P) - 4); t -= k
        a, b, c, d = P[k:k + 4]
        out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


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
    """Wyrmblood: the claw closes round the emblem, one flame burns before it."""
    stage('dragon', sky=.2, dark=.5)
    h = hero('cindermaw', 'attack', 1.0, at=(1.45, 2.0, -.75), face=-24, size=1.75)
    c = coin('dragon', (-.35, -1.5, 1.4), .74, face=20, tilt=-6, spin=-12)
    reach(h, 'arm2.R', on(c, -.35, 1.15, .1))
    reach(h, 'arm2.L', on(c, 1.12, .5, .22))
    camera((-1.0, -6.4, .9), (.2, 0, 2.15), lens=46, focus=(-.2, -1.2, 1.6), f=4, roll=-7)
    teardrop((-1.02, -2.4, .5), 1.0, .17, (.12, 0))
    lamp('POINT', (-1.0, -2.6, 1.2), '#ff9a4a', .9, size=.2)
    lamp('AREA', (-3.5, -4.5, 4.5), '#ffe2d8', 8, to=(.3, -.5, 2.6), size=1.6)
    lamp('AREA', (4.5, -1.5, 1.5), '#7a8cff', 3, to=(1.2, .5, 2.4), size=2)
    lamp('SPOT', (3.5, 6, 6), '#ff5a2a', 40, to=(.5, 0, 2.6), size=.4, angle=50)
    sparks(50, (-3, -2, 0), (3, 4, 5), '#ff8a30', .009, 9, 3, (0, 0, 1), .4, 4)
    mist(.008, '#ffb590', hi=(30, 40, 14))


@art
def way_myth():
    """Unbroken Wall: fire breaks on the shield that carries the emblem."""
    stage('myth', sky=.2, dark=.5)
    hero('gorrath', 'attack', .3, at=(1.4, 1.3, -.06), face=-16, size=1.52)
    c = coin('myth', (-.3, -.75, 1.3), .92, face=-34, tilt=-3)
    camera((-.6, -6.3, .9), (.15, 0, 1.95), lens=41, focus=(-.1, -.5, 1.5), f=3.4, roll=6)
    fan_fire(c, 125, 4.5, seed=3)
    lamp('AREA', (4, -4, 4.5), '#a8c4ff', 9, to=(1, 0, 2), size=2)
    lamp('AREA', (.5, -5, 3), '#fff0d8', 1.6, to=(-.2, -.3, 1.4), size=1.5)
    lamp('SPOT', (2.5, 5, 6), '#8fb4ff', 24, to=(.8, .5, 2), size=.4, angle=50)
    lamp('POINT', on(c, -.6, -.6, 1.2), '#ff7a2a', 1.4, size=.4)
    sparks(90, (-3, -2, 0), (3, 3, 4.5), '#ffa040', .010, 9, 4, (1, .2, .3), .5, 4)
    mist(.008, '#ffe0b0', hi=(20, 25, 12))


@art
def way_undead():
    """Restless Dead: the emblem is a sunken gravestone, and beneath it somebody digs himself out."""
    stage('undead', sky=.3, dark=.55)
    coin('undead', (-.6, .9, 1.22), 1.28, face=12, tilt=8, spin=13)
    hero('skullip', 'summon', .8, at=(.85, -1.1, -.05), face=-42, size=1.3)
    calm(1.6)
    camera((-.75, -5.8, .55), (.05, 0, 1.4), lens=45, focus=(.0, -1.3, .8), f=4, roll=5)
    halo((1.6, 9, 5.0), 3.4, '#6affd0', 1.0, 2.0)
    lamp('SPOT', (2.5, 6, 6.5), '#7dffd0', 34, to=(0, 0, 1.0), size=.4, angle=46)
    lamp('AREA', (-4, -4, 2.6), '#ffe6cc', 3.0, to=(0, 0, 1.0), size=1.6)
    lamp('AREA', (3.5, -4, 3), '#4affc0', 1.6, to=(0, -1, .8), size=1.6)
    lamp('POINT', (.2, -.4, .35), '#3affb8', 1.4, size=.3)
    rocks(40, (.3, -.8, 0), 1.9, .08, 1.2, solid('#3a4a40', .9), 5)
    sparks(60, (-3, -1, 0), (3, 5, 4), '#6affc4', .009, 8, 2, (0, 0, 1), .4, 5)
    mist(.010, '#9affd8', hi=(20, 25, 5))


@art
def way_shadow():
    """Veiled Blade: the emblem rises like a moon behind the fan; one glint, two eyes."""
    stage('shadow', sky=.25, dark=.45)
    hero('corvaine', 'summon', .8, at=(.75, 0, -.45), face=-10, size=1.0)
    coin('shadow', (-.66, 1.5, 4.12), 1.32, face=-4, tilt=6, spin=34, glow=1.3, colour='#dcd8ff')
    camera((.0, -5.4, 1.7), (.05, 0, 2.95), lens=44, focus=(.2, -.4, 2.6), f=3.4, roll=-7)
    blade((1.3, .55, 2.3), (1.55, .3, 4.3), .15, -.09, solid('#5a62a8', .25, 1))
    glint((1.56, .2, 3.9), .26, '#dfe4ff', 7)
    lamp('AREA', (3.6, 1.5, 5.0), '#e4e8ff', .5, to=(1.5, .4, 3.6), size=.6)
    halo((-.45, 2.2, 3.75), 3.0, '#6a62ff', .8, 1.8)
    lamp('SPOT', (-2.5, 5, 6.5), '#a8a4ff', 34, to=(.3, 0, 2.4), size=.4, angle=46)
    lamp('AREA', (3.5, -3.5, 3), '#9aa4ff', 2.6, to=(.4, 0, 2.5), size=1.6)
    lamp('AREA', (-2, -4, 3.4), '#ffd0c8', 1.6, to=(.3, 0, 2.6), size=1.2)
    sparks(26, (-3, -1, 1), (3, 5, 5), '#c8c4ff', .008, 7, 1, (0, 0, 1), .4, 5)
    mist(.008, '#a8a4ff', hi=(20, 25, 7))


@art
def way_sports():
    """Fresh Legs: one leaves into the dark, the next one flies into the light."""
    stage('sports', sky=.3, dark=.55)
    hero('boundra', 'attack', 1.05, at=(1.75, -.9, -1.15), face=-66, size=1.2, dark=.5)
    hero('strikara', 'attack', 1.0, at=(1.95, .9, -.6), face=-34, size=1.75)
    coin('sports', (-.2, 2.6, 3.3), 1.25, face=6, tilt=0, spin=-8)
    calm(2)
    camera((-.3, -6.2, .8), (0, 0, 2.05), lens=43, focus=(.8, 0, 2.0), f=3.4, roll=-7)
    lamp('SPOT', (4.5, 3.5, 6.5), '#fff0d8', 50, to=(.8, .3, 1.8), size=.3, angle=40)
    lamp('AREA', (4, -4, 3), '#ffe0c0', 4, to=(.8, .5, 2.4), size=1.6)
    lamp('AREA', (-4, 1, 3), '#4a78ff', 7, to=(-1.3, 0, 1.6), size=1.6)
    lamp('AREA', (-2, -4, 4.5), '#ffe8d0', 2.2, to=(-.2, 2.4, 3.2), size=1)
    sparks(50, (-3, -1, 0), (3, 5, 5), '#ffd0a0', .010, 8, 2, (1, 0, .3), .4, 5)
    mist(.010, '#ffd8b0', hi=(20, 25, 9))


@art
def way_magician():
    """Arcane Rite: the apprentice writes in the air, and the signs circle the emblem."""
    stage('magician', sky=.2, dark=.4)
    h = freeze(hero('pyrelle', 'attack', .3, at=(-.85, -1.4, .15), face=40, size=1.35))
    h['rig'].pose.bones['book'].scale = (.001,) * 3
    calm(2.5)
    at = V3((.5, .6, 2.5))
    coin('magician', at, .95, face=-8, tilt=-10, spin=10, glow=.4, colour='#e6d4ff')
    camera((-.2, -6.0, 3.2), (.05, 0, 1.8), lens=44, focus=(0, -.8, 1.9), f=3.4, roll=-6)
    turn = Euler((.42, -.36, 0)).to_matrix()
    for r, n, s, w, seed in ((1.42, 6, .44, .006, 3), (2.05, 8, .62, .008, 8)):
        tube([at + turn @ V3((r * math.cos(a), r * math.sin(a), 0)) for a in np.linspace(0, TAU, 160)], w, shine('#a77bff', 4), 8)
        for k in range(n):
            a = TAU * k / n + seed
            rune(k * 3 + seed, at + turn @ V3((r * math.cos(a), r * math.sin(a), 0)), s, '#ffa050' if k % 4 == 0 else '#dcc0ff', 6)
    rune(4, (.98, -2.2, 1.35), .66, '#ffb468', 5)
    lamp('AREA', (-4, -4, 4.5), '#ffd2b0', 4, to=(-.6, -.8, 1.2), size=1.6)
    lamp('AREA', (4, -3, 2), '#8a5aff', 4, to=(0, 0, 1.6), size=2)
    lamp('SPOT', (1.5, 5, 6), '#b48aff', 26, to=(0, 0, 1.6), size=.4, angle=50)
    sparks(50, (-3, -2, 0), (3, 4, 5), '#d0a0ff', .008, 8, 1, (0, 0, 1), .4, 4)
    mist(.006, '#c8a8ff', hi=(20, 25, 9))


@art
def way_candy():
    """Honeyed Chains: the bat sticks to the emblem, and the honey pulls threads."""
    stage('candy', sky=1.5, dark=1.5)
    h = hero('clobberack', 'attack', 1.5, at=(1.78, .0, -.1), face=-10, size=1.3)
    rig = h['rig']; e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones['bat']
    lo, hi = rig.matrix_world @ e.head, rig.matrix_world @ e.tail
    c = coin('candy', (-1.0, .75, 2.4), 1.02, face=20, tilt=-2, spin=-10)
    camera((-.1, -6.0, 1.2), (.05, 0, 2.0), lens=42, focus=(-.3, .3, 2.2), f=3.6, roll=6)
    honey = solid('#ff9a12', .07, 0, '#ff7a08', .35)
    g = np.random.RandomState(4)
    # a crust on the right half of the emblem, running down over the rim
    B = []
    for k in range(46):
        a, r = g.uniform(-1.0, 1.15), g.uniform(.84, 1.08)
        B.append((on(c, r * math.cos(a), r * math.sin(a), .13 if r < .9 else .16), g.uniform(.10, .19)))
    for x, y, n in ((.95, -.35, 9), (.72, -.72, 11), (.45, -.95, 6)):
        B += [(on(c, x, y - .075 * i, .15), .13 * (1 - .06 * i) + (.05 if i == n - 1 else 0)) for i in range(n)]
    syrup(B, honey)
    syrup([(lo + (hi - lo) * t + V3(g.normal(0, .07, 3)), g.uniform(.13, .24)) for t in g.uniform(.62, 1.02, 26)], honey)
    for k in range(20):
        a, r, t = g.uniform(-1.0, 1.1), g.uniform(.72, 1.05), g.uniform(.6, 1.0)
        thread(on(c, r * math.cos(a), r * math.sin(a), .14), lo + (hi - lo) * t + V3(g.normal(0, .06, 3)), g.uniform(.04, .38), g.uniform(.03, .09), honey)
    lamp('AREA', (-3.5, -4.5, 4), '#fff0e0', 7, to=(-.4, 0, 2.0), size=1.8)
    lamp('AREA', (4, -3, 2.5), '#ffb0d0', 5, to=(.8, 0, 1.8), size=2)
    lamp('SPOT', (.5, 5, 5.5), '#ffd48a', 50, to=(-.3, .3, 2.2), size=.4, angle=50)
    mist(.004, '#ffc8dc', hi=(20, 25, 9))


@art
def way_clockwork():
    """Gathering Hour: the emblem is the flywheel; she waits beside it, the spring pressed tight, the hand just before twelve."""
    stage('clockwork', sky=.3, dark=.5)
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
    a, b = on(c, 1.0, -.35, .2), spot_of(h, 'hand.R') + V3((.02, -.12, .06))
    spiral(a, b, 7, .2, .032, solid('#ff7a30', .25, .6, '#ff4a10', 1.4))
    d = (b - a).normalized()
    for q in (a, b):
        tube([q - d * .03, q + d * .03], .27, solid('#c08a4a', .25, 1), 32)
    lamp('POINT', a.lerp(b, .5) + V3((0, -.5, 0)), '#ff6a2a', .5, size=.2)
    camera((.1, -6.0, 1.2), (.05, 0, 1.95), lens=42, focus=(-.3, 0, 2.0), f=3.8, roll=-6)
    lamp('AREA', (3.5, -4.5, 4), '#ffe6cc', 6, to=(.4, 0, 1.8), size=1.8)
    lamp('AREA', (-4, -3, 2.5), '#6a9aff', 3, to=(-.5, 0, 1.6), size=2)
    lamp('SPOT', (1, 5, 6.5), '#ffb07a', 40, to=(0, 0, 1.8), size=.4, angle=50)
    mist(.008, '#ffd8b8', hi=(20, 25, 9))


@art
def way_tech():
    """Iron Ascent: the emblem is the reactor in the chest, and the armour grows outwards in three steps."""
    stage('tech', sky=.3, dark=.5)
    hero('ignis07', 'summon', .8, at=(0, 0, 0), face=-14, size=1.6)
    calm(2)
    c = coin('tech', (-.30, -1.5, 2.75), .74, face=-16, tilt=-4, glow=.9, colour='#7df4ff', rim='steel')
    camera((-2.4, -5.4, 1.2), (.0, 0, 3.0), lens=44, focus=(-.3, -1.4, 2.8), f=3.6, roll=8)
    plate, edge = solid('#8d98a6', .25, .85), shine('#5ff0ff', 4)
    for step, (r, z, w, n, m) in enumerate(((.92, .08, .17, 6, 6), (1.26, .42, .22, 6, 5), (1.68, .85, .30, 8, 5))):
        for k in range(m):
            a0 = TAU * k / n + 2.2 - step * .35
            shell(c, r, r + w, z + (.25 * k / m if step else 0), a0 + .05, a0 + TAU / n - .05, .07, plate, edge)
    lamp('POINT', (-.1, -.9, 1.9), '#5ff0ff', 1.6, size=.3)
    lamp('AREA', (-4, -4, 5), '#eaf4ff', 3, to=(0, 0, 2.8), size=1.8)
    lamp('SPOT', (3, 5, 6.5), '#6ab8ff', 40, to=(0, 0, 2.8), size=.4, angle=46)
    sparks(40, (-3, -2, 1), (3, 3, 5), '#8ff6ff', .008, 8, 2, (0, -1, 0), .4, 4)
    mist(.005, '#bfe4ff', hi=(20, 25, 9))


@art
def way_dino():
    """Trample: the foot stamps the emblem into the ground, and a shield bursts."""
    stage('dino', sky=.45, dark=.65)
    h = freeze(hero('tricerion', 'attack', .3, at=(-.25, 1.15, 0), face=34, size=1.2))
    c = coin('dino', (-.75, -1.0, .60), .85, face=-6, tilt=36, spin=-8)
    reach(h, 'arm2.R', on(c, .1, .95, .1) + V3((0, 0, .32)))
    camera((-.6, -6.0, 1.3), (.1, 0, 1.75), lens=40, focus=(-.3, -1.2, 1.2), f=3.6, roll=-8)
    lamp('SPOT', (3.5, 5, 6), '#ffc070', 50, to=(0, 0, 1.6), size=.4, angle=50)
    lamp('AREA', (-4, -4, 3.5), '#ffe2c0', 6, to=(0, -.5, 1.6), size=1.8)
    lamp('AREA', (4, -3, 1.6), '#7aa0ff', 2, to=(0, 0, 1.4), size=2)
    rocks(70, (-.5, -.4, .1), 2.6, .12, .8, solid('#8a6446', .85), 3)
    mist(.012, '#ffd0a0', hi=(20, 25, 6))


@art
def way_arcade():
    """Defy Death: the emblem has burst into blocks; the builder sets the last one back. One heart dark, one bright."""
    stage('arcade', sky=.35, dark=.6)
    h = freeze(hero('blockard', 'idle', 0, at=(1.25, .75, 0), face=-42, size=1.2))
    calm(2)
    base = link(bpy.data.objects.new('base', None))
    base.location, base.rotation_euler = (-.55, 0, 2.25), Euler((math.radians(90), 0, math.radians(12)))
    bpy.context.view_layer.update()
    M, g, u = base.matrix_world, np.random.RandomState(5), .125
    heart = ('.XX.XX.', 'XXXXXXX', 'XXXXXXX', '.XXXXX.', '..XXX..', '...X...')
    sets = {'rim': [], 'gold': [], 'enamel': [], 'heart': []}
    last = None
    for i in range(-9, 10):
        for j in range(-9, 10):
            r = math.hypot(i, j)
            if r > 9.2:
                continue
            row, col = 2 - j + 1, i + 3
            on_ = 0 <= row < 6 and 0 <= col < 7 and heart[row][col] == 'X'
            kind = 'heart' if on_ else 'rim' if r > 7.6 else 'gold' if r > 6.7 else 'enamel'
            z = {'heart': .8, 'rim': .9, 'gold': .5, 'enamel': 0}[kind]
            if on_ and (row, col) == (2, 6):
                last = V3((i * u, j * u, z * u)); continue
            p, R, s = V3((i * u, j * u, z * u)), Matrix.Identity(3), u * .97
            out = max(0, (-j * .75 - i * .65) / 9 - .28)          # the lower left corner is still in pieces
            if out > 0 and not on_:
                q = out * g.uniform(.5, 2.6)
                p += V3((i / 9 * q * 1.6, j / 9 * q * 1.4, q * g.uniform(-.6, 1.8)))
                R = Euler(g.normal(0, 1.4 * min(1, q * 2), 3)).to_matrix()
            sets[kind].append((M @ p, s, M.to_3x3() @ R))
    cubes(sets['rim'], solid('#b0783a', .28, .95)); cubes(sets['gold'], solid('#ffcf6a', .25, .9))
    cubes(sets['enamel'], solid('#1fb4dc', .25)); cubes(sets['heart'], solid('#fff4e0', .4, 0, '#fff0d8', .12))
    goal = M @ (last + V3((.40, .06, .45)))
    reach(h, 'fore.L', goal + V3((.12, .1, -.1)))
    cubes([(goal, u * 1.5, M.to_3x3() @ Euler((.3, .4, .2)).to_matrix())], solid('#ffffff', .3, 0, '#fff0b0', 5))
    dark = [(V3((-1.52 + (c - 3) * .16, .9, 4.02 + (2 - r) * .16)) + V3(g.normal(0, .02, 3)), .15, Euler(g.normal(0, .12, 3)).to_matrix()) for r in range(6) for c in range(7) if heart[r][c] == 'X' and (r, c) not in ((0, 5), (1, 6), (3, 4))]
    cubes(dark, solid('#3a4658', .5))
    camera((-.3, -6.0, 1.3), (.05, 0, 2.05), lens=43, focus=(-.3, 0, 2.2), f=3.6, roll=-6)
    lamp('AREA', (-3.5, -4.5, 4.5), '#e8f6ff', 5, to=(-.3, 0, 2.1), size=1.6)
    lamp('AREA', (4, -3, 3), '#ff7ad0', 3, to=(.8, .5, 2), size=2)
    lamp('SPOT', (.5, 5, 6), '#4ae0ff', 40, to=(.2, 0, 2.2), size=.4, angle=50)
    mist(.006, '#9ae8ff', hi=(20, 25, 9))


@art
def way_fish():
    """Endless Tide: the wave breaks over the emblem; one falls back into it, the next one already rides out."""
    stage('fish', sky=.45, dark=.6)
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
    foam = []
    for k in range(64):                                             # the lip tears into fingers of water
        u = (k + g.uniform(.1, .9)) / 64
        a, b = wave(u, .97), wave(u, 1.0)
        d = (b - a).normalized() * g.uniform(.2, .6)
        P = [b - d * .25 + d * t + V3((0, 0, -.35 * t * t)) for t in np.linspace(0, 1, 12)]
        tube(P, [.10 * (1 - t) ** .7 + .012 for t in np.linspace(0, 1, 12)], wet, 10)
        foam += [(P[g.randint(12)] + V3(g.normal(0, .07, 3)), g.uniform(.02, .08)) for _ in range(9)]
        foam += [(b + V3(g.normal(0, .09, 3)), g.uniform(.03, .11)) for _ in range(6)]
    balls(foam, solid('#eefaff', .35))
    coin('fish', (-.15, -.1, 1.42), 1.02, face=2, tilt=-6, spin=-14)
    hero('corallance', 'attack', .9, at=(2.5, 1.1, 1.95), face=-46, size=1.25)
    hero('razorfin', 'defend', .9, at=(-1.35, -1.45, .2), face=-60, size=.95, tilt=(0, 48), dark=.9)
    calm(2)
    camera((-.2, -6.0, 1.0), (.05, 0, 1.95), lens=42, focus=(0, -.3, 1.9), f=3.8, roll=7)
    drops = [(V3((g.uniform(-2.5, 2.5), g.uniform(-2.2, .4), g.uniform(.3, 3.8))), .012 + .05 * g.uniform() ** 3) for _ in range(150)]
    balls(drops, solid('#cfefff', .08))
    lamp('SPOT', (1.5, 5.5, 6), '#aef4ff', 60, to=(0, .5, 2), size=.4, angle=55)
    lamp('AREA', (-3.5, -4.5, 4), '#fff0dc', 5, to=(0, 0, 1.9), size=1.6)
    lamp('AREA', (4, -3, 2), '#4a9aff', 3, to=(.8, 0, 2), size=2)
    mist(.006, '#a8e4ff', hi=(20, 25, 9))


@art
def way_garden():
    """Blood Thorns: thorns grip the emblem and the captive behind it; what they draw from him runs red into one opening flower."""
    stage('garden', sky=.35, dark=.55)
    hero('solhart', 'defend', .9, at=(1.15, 2.2, .75), face=-24, size=1.25, dark=.5)
    c = coin('garden', (.0, 0, 1.6), 1.0, face=-12, tilt=-4, spin=8)
    camera((.1, -6.0, 1.5), (.0, 0, 2.0), lens=43, focus=(-.2, -.5, 2.1), f=3.6, roll=-5)
    bark, thorn, vein = solid('#2f4a20', .5), solid('#6a3a2a', .4), shine('#ff2a3a', 6)
    head = V3((-.95, -1.5, 2.95))
    wind = lambda a0, a1, n, w, f, z=0: [on(c, (1.03 + w * math.cos(f * a)) * math.cos(a), (1.03 + w * math.cos(f * a)) * math.sin(a), w * math.sin(f * a) - .02 + z) for a in np.linspace(a0, a1, n)]
    bramble(smooth([(1.6, 1.6, 1.0), (1.5, 1.2, 1.5)] + wind(-.35, 3.0, 26, .25, 5) + [head + V3((.15, .5, -1.0)), head + V3((.02, .1, -.15))], 130), .13, bark, thorn, vein, 1, 5, .4)
    bramble(smooth([(2.2, .8, -.1), (1.3, .5, .3)] + wind(-1.0, -5.2, 32, .23, 5) + [on(c, .2, 1.5, .3)], 130), .11, bark, thorn, vein, 2, 5)
    bramble(smooth([(-1.9, .6, -.1), (-1.2, .3, .6)] + wind(3.6, .9, 22, .27, 4) + [on(c, 1.2, 1.1, .4)], 110), .09, bark, thorn, None, 3, 5)
    bramble(smooth([(2.3, 1.6, .2), (.8, 1.3, 1.5), (1.9, 1.2, 2.1), (.8, 1.5, 2.7), (1.7, 1.3, 3.2)], 90), .11, bark, thorn, vein, 4, 6)
    bloom(head, .70, V3((.45, -1, .25)), solid('#a80a20', .5, 0, '#ff1020', .10), rings=((4, .30, 1.0), (5, .50, .85), (6, .72, .62), (7, .95, .38), (8, 1.15, .1)))
    orb(head + V3((.45, -1, .25)).normalized() * .12, .09, '#ff5a4a', 4, '#ffd0a0')
    lamp('POINT', head + V3((.35, -1, .3)) * .55, '#ff5a50', .25, size=.15)
    lamp('AREA', (-4, -4.5, 4.5), '#fff0dc', 5, to=(-.2, 0, 2.0), size=1.6)
    lamp('AREA', (4, -3, 2), '#7affc0', 2, to=(.5, 0, 1.8), size=2)
    lamp('SPOT', (1, 5.5, 6), '#d8ffb0', 45, to=(.2, .5, 1.8), size=.4, angle=50)
    sparks(40, (-3, -1, 0), (3, 4, 4.5), '#ff6a6a', .008, 6, 1, (0, 0, 1), .5, 5)
    mist(.008, '#c8ffc8', hi=(20, 25, 9))
