"""The thirteen signature spells, one for each deck: the card its players wait for.
  /opt/blender-venv/bin/python blender/art.py sign_<deck> [draft=1 out=build/art]
First a few tools the kit does not have: bodies that can be bent by hand after a clip (loose, turn, reach), and soft light that is
painted rather than built (ribbon, rays, smoke; they face the camera, so call them after camera()).
"""
import math

from art import *


# ------------------------------------------------------------------ bodies bent by hand
def loose(h):
    """Keeps the pose of the clip but lets go of the clip, so that single bones can be moved; the clip's own effects vanish."""
    rig = h['rig']
    e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    M = {b.name: b.matrix_basis.copy() for b in e.pose.bones}
    rig.animation_data_clear()
    for b in rig.pose.bones:
        b.matrix_basis = M[b.name]
        if b.name.startswith('fx_'):
            b.scale = (.0001,) * 3
    bpy.context.view_layer.update()
    return h


def joint(h, name):
    b = h['rig'].pose.bones[name]
    return h['rig'].matrix_world @ b.head


def spin(h, name, R):
    """Turns a bone (and what hangs on it) by a rotation given in the world, round its own joint."""
    rig, b = h['rig'], h['rig'].pose.bones[name]
    W = rig.matrix_world
    p = W @ b.head
    b.matrix = W.inverted() @ (Matrix.Translation(p) @ R.to_4x4() @ Matrix.Translation(-p)) @ W @ b.matrix
    bpy.context.view_layer.update()


def turn(h, name, axis, deg):
    spin(h, name, Matrix.Rotation(math.radians(deg), 3, Vector(axis)))


def aim(h, name, child, target):
    """Turns a bone until its child joint points at a place."""
    a, c = joint(h, name), joint(h, child)
    spin(h, name, (c - a).rotation_difference(Vector(target) - a).to_matrix())


def reach(h, upper, fore, hand, target, pole=(0, 0, -1)):
    """An arm or a leg stretched to a place; pole: where the elbow or knee wants to go."""
    a, b, c, t = joint(h, upper), joint(h, fore), joint(h, hand), Vector(target)
    l1, l2 = (b - a).length, (c - b).length
    d = t - a
    D = min(d.length, (l1 + l2) * .995); d.normalize()
    x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    y = math.sqrt(max(l1 * l1 - x * x, 0))
    p = Vector(pole); p = (p - d * p.dot(d)).normalized()
    aim(h, upper, fore, a + d * x + p * y)
    aim(h, fore, hand, a + d * D)


def frozen(h, change=None):
    """The bodies as plain meshes in the world; change(points, name of the strongest bone of each) may move them."""
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in h['body']:
        e = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg)
        me.transform(e.matrix_world)
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        if change:
            g = [v.name for v in o.vertex_groups]
            who = np.array([g[max(v.groups, key=lambda q: q.weight).group] if v.groups else '' for v in me.vertices])
            me.vertices.foreach_set('co', change(co, who).ravel()); me.update()
        n = link(bpy.data.objects.new(o.name + '_still', me))
        out.append(n); o.hide_render = True
    return out


def all_of(h, f):
    """f on every material of a hero."""
    for m in {s.material for o in h['body'] for s in o.material_slots if s.material}:
        f(m)


def fade_to(h, color, k):
    """Mixes a hero's own colours with one colour (stone, ash, distance)."""
    def f(m):
        nt, N, L = nodes(m)
        p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if p and p.inputs['Base Color'].is_linked:
            x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[0].default_value = k; x.inputs[7].default_value = rgb(color)
            L(p.inputs['Base Color'].links[0].from_socket, x.inputs[6]); L(x.outputs[2], p.inputs['Base Color'])
            p.inputs['Metallic'].default_value *= 1 - k
            p.inputs['Emission Strength'].default_value *= 1 - k
    all_of(h, f)


# ------------------------------------------------------------------ painted light
def math_(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is not None:
            if hasattr(v, 'links') or hasattr(v, 'is_linked'):
                nt.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
    return n.outputs[0]


def paint(o, strength_of, color, core=None, power=3.0, add=True, name='paint', cover=1.0):
    """A material whose light (and cover) comes from strength_of(nt) -> a socket 0..1. add: light on top; else it also hides what is behind."""
    m = bpy.data.materials.new(name)
    nt, N, L = nodes(m)
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    s = strength_of(nt)
    out, e, t = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent')
    r = N('ShaderNodeValToRGB'); L(s, r.inputs[0])
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = rgb(color), rgb(core or color)
    r.color_ramp.elements[0].position = .35
    L(r.outputs[0], e.inputs[0])
    if add:
        x = N('ShaderNodeAddShader')
        L(math_(nt, 'MULTIPLY', s, power), e.inputs[1]); L(t.outputs[0], x.inputs[0]); L(e.outputs[0], x.inputs[1])
    else:
        x = N('ShaderNodeMixShader')
        e.inputs[1].default_value = power
        L(math_(nt, 'MULTIPLY', s, cover, True), x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2])
    L(x.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    o.data.materials.clear(); o.data.materials.append(m)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


def uv_of(nt):
    t, s = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(t.outputs['UV'], s.inputs[0])
    return s.outputs[0], s.outputs[1]


def noise_(nt, x, y, z=0.0, detail=5, rough=.55):
    c, n = nt.nodes.new('ShaderNodeCombineXYZ'), nt.nodes.new('ShaderNodeTexNoise')
    for i, v in enumerate((x, y, z)):
        if isinstance(v, (int, float)):
            c.inputs[i].default_value = v
        else:
            nt.links.new(v, c.inputs[i])
    nt.links.new(c.outputs[0], n.inputs['Vector'])
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = 1, detail, rough
    return n.outputs[0]


def curve(points, n=60):
    """A smooth path through a few points."""
    P = [np.array(p, float) for p in points]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        k = max(2, n // (len(P) - 3))
        for s in np.linspace(0, 1, k, endpoint=i == len(P) - 3):
            a, b, c, d = P[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3))
    return out


def ribbon(path, width, color, core='#ffffff', power=4.0, edge=1.6, tail=1.0, head=.06, streak=0.0, side=0, add=True, flat=None, cover=1.0, seed=0):
    """A band of light along a path, brightest at its end. width: a number or a function of 0..1. edge: how soft across; side 1 or -1: one
    sharp edge, the cut of a blade. streak 0..1: torn into threads. flat: the normal of the plane it lies in, else it faces the camera."""
    P = [Vector(p) for p in path]
    cam = bpy.context.scene.camera.location
    V, F, UV = [], [], []
    n = len(P)
    for i, p in enumerate(P):
        u = i / (n - 1)
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        a = d.cross(Vector(flat) if flat is not None else (cam - p)).normalized()
        w = (width(u) if callable(width) else width) * .5
        V += [p - a * w, p + a * w]; UV += [(u, 0), (u, 1)]
        if i:
            k = 2 * i; F.append((k - 2, k - 1, k + 1, k))
    o = mesh(V, F, shine(color), name='ribbon')
    l = o.data.uv_layers.new(name='uv')
    for q in o.data.loops:
        l.data[q.index].uv = UV[q.vertex_index]

    def s(nt):
        u, v = uv_of(nt)
        if side:
            q = v if side > 0 else math_(nt, 'SUBTRACT', 1, v)
            f = math_(nt, 'POWER', q, edge)
            f = math_(nt, 'MULTIPLY', f, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1, q), 14, True))
        else:
            q = math_(nt, 'SUBTRACT', 1, math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', math_(nt, 'MULTIPLY', v, 2), 1)))
            f = math_(nt, 'POWER', q, edge)
        f = math_(nt, 'MULTIPLY', f, math_(nt, 'POWER', math_(nt, 'MAXIMUM', u, 1e-4), tail))
        if head:
            f = math_(nt, 'MULTIPLY', f, math_(nt, 'DIVIDE', math_(nt, 'SUBTRACT', 1, u), head, True))
        if streak:
            k = noise_(nt, math_(nt, 'MULTIPLY', u, 2.5), math_(nt, 'MULTIPLY', v, 14), seed + 3.3)
            k = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', k, .36), 3.4, True)
            f = math_(nt, 'MULTIPLY', f, math_(nt, 'ADD', math_(nt, 'MULTIPLY', k, streak), 1 - streak))
        return f
    return paint(o, s, color, core, power, add, 'ribbon', cover)


def facing(at, w, h=None, roll=0.0):
    cam = bpy.context.scene.camera
    bpy.ops.mesh.primitive_plane_add(size=1, location=at)
    o = bpy.context.object
    o.rotation_euler = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')).to_euler()
    o.scale = (w, h or w, 1)
    return o


def rays(at, r, color, core='#ffffff', power=2.0, fine=6.0, hard=2.4, soft=1.4, seed=0.0, inner=0.0):
    """Light breaking out of one point in uneven rays."""
    def s(nt):
        u, v = uv_of(nt)
        x, y = math_(nt, 'SUBTRACT', math_(nt, 'MULTIPLY', u, 2), 1), math_(nt, 'SUBTRACT', math_(nt, 'MULTIPLY', v, 2), 1)
        d = math_(nt, 'SQRT', math_(nt, 'ADD', math_(nt, 'MULTIPLY', x, x), math_(nt, 'MULTIPLY', y, y)))
        d1 = math_(nt, 'MAXIMUM', d, .001)
        k = noise_(nt, math_(nt, 'MULTIPLY', math_(nt, 'DIVIDE', x, d1), fine), math_(nt, 'MULTIPLY', math_(nt, 'DIVIDE', y, d1), fine), seed, 3)
        k = math_(nt, 'POWER', math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', k, .3), 2.1, True), hard)
        f = math_(nt, 'POWER', math_(nt, 'SUBTRACT', 1, d, True), soft)
        if inner:
            f = math_(nt, 'MULTIPLY', f, math_(nt, 'DIVIDE', d, inner, True))
        return math_(nt, 'MULTIPLY', k, f)
    return paint(facing(at, 2 * r), s, color, core, power, True, 'rays')


def smoke(at, w, h, color, light=None, power=1.0, cover=1.0, seed=0.0, scale=2.2, thin=.45, roll=0, add=False):
    """A painted cloud: thick in the middle, torn at the rim; light: the colour of its thick parts."""
    def s(nt):
        u, v = uv_of(nt)
        x, y = math_(nt, 'SUBTRACT', math_(nt, 'MULTIPLY', u, 2), 1), math_(nt, 'SUBTRACT', math_(nt, 'MULTIPLY', v, 2), 1)
        d = math_(nt, 'SQRT', math_(nt, 'ADD', math_(nt, 'MULTIPLY', x, x), math_(nt, 'MULTIPLY', y, y)))
        k = noise_(nt, math_(nt, 'MULTIPLY', x, scale), math_(nt, 'MULTIPLY', y, scale * (h / w) if h < w else scale), seed, 7, .6)
        f = math_(nt, 'SUBTRACT', math_(nt, 'ADD', k, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1, d), .55)), thin + .35)
        return math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', f, 3.2, True), math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1, d, True), 3, True))
    return paint(facing(at, w, h, roll), s, color, light, power, add, 'smoke', cover)


def shot(eye, look, x, y, d):
    """The place that appears at x, y of the picture (0..1 from the upper left), d away from the camera."""
    c = bpy.context.scene.camera
    M = c.rotation_euler.to_matrix()
    k = 18 / c.data.lens
    v = Vector(((x * 2 - 1) * k * .875, (1 - y * 2) * k, -1))
    return c.location + M @ v * d


def at_view(x, y, d):
    return shot(None, None, x, y, d)


def dissolve(h, lo, hi, glow, power=5.0, axis='Z', scale=2.5, inside=.0, seed=0.0, sign=1):
    """A body that comes out of nothing: gone below lo, whole above hi, burning along the torn edge. inside: light of its own everywhere."""
    def f(m):
        nt, N, L = nodes(m)
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs['Surface'].is_linked:
            return
        src = out.inputs['Surface'].links[0].from_socket
        g, s, t, e, x, y, ad = (N('ShaderNode' + k) for k in ('NewGeometry', 'SeparateXYZ', 'BsdfTransparent', 'Emission', 'MixShader', 'MixShader', 'AddShader'))
        L(g.outputs['Position'], s.inputs[0])
        v = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', s.outputs[axis], lo), sign / (hi - lo) * sign)
        if sign < 0:
            v = math_(nt, 'SUBTRACT', 1, v)
        n = noise_(nt, math_(nt, 'MULTIPLY', s.outputs['X'], scale), math_(nt, 'MULTIPLY', s.outputs['Y'], scale), math_(nt, 'MULTIPLY', s.outputs['Z'], scale), 4)
        v = math_(nt, 'ADD', v, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n, .5), 1.1))
        e.inputs[0].default_value, e.inputs[1].default_value = rgb(glow), power
        L(math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', v, .0), 8, True), x.inputs[0])            # there or not
        L(math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', v, .12), 5, True), y.inputs[0])           # burning or whole
        L(e.outputs[0], y.inputs[1]); L(src, y.inputs[2]); L(t.outputs[0], x.inputs[1])
        last = y.outputs[0]
        if inside:
            w, z = N('ShaderNodeLayerWeight'), N('ShaderNodeEmission')
            w.inputs[0].default_value = .5
            z.inputs[0].default_value = rgb(glow)
            L(math_(nt, 'MULTIPLY', math_(nt, 'POWER', w.outputs['Facing'], 1.6), inside), z.inputs[1])
            L(last, ad.inputs[0]); L(z.outputs[0], ad.inputs[1]); last = ad.outputs[0]
        L(last, x.inputs[2]); L(x.outputs[0], out.inputs['Surface'])
    all_of(h, f)


def petals(spots, size, color, back=None, seed=1, glow=0.0):
    """Curved petals at (place, direction, size factor); mostly seen from the broad side."""
    g = np.random.RandomState(seed)
    V, F = [], []
    nu, nv = 7, 5
    for p, d, k in spots:
        d = Vector(d).normalized(); a = d.cross(Vector(g.normal(0, 1, 3))).normalized(); b = d.cross(a)
        s, bend, i = size * k * g.uniform(.7, 1.3), g.uniform(.2, .6), len(V)
        for u in np.linspace(0, 1, nu):
            w = .42 * math.sin(math.pi * min(u ** .75 * .93 + .04, 1)) ** .8
            for v in np.linspace(-1, 1, nv):
                V.append(tuple(Vector(p) + d * s * (u - .5) * 1.25 + a * s * w * v + b * s * (bend * (u - .5) ** 2 * 1.6 + .28 * w * v * v)))
        F += [(i + r * nv + c, i + r * nv + c + 1, i + (r + 1) * nv + c + 1, i + (r + 1) * nv + c) for r in range(nu - 1) for c in range(nv - 1)]
    m = solid(color, .42, 0, back or color, glow)
    return mesh(V, F, m, name='petals')


def place(h, at, bone='hips'):
    """Clips walk away from where they began: puts the hero so that a bone stands over a spot (its height stays)."""
    d = Vector(at) - joint(h, bone)
    h['root'].location += Vector((d.x, d.y, 0))
    bpy.context.view_layer.update()
    return h


def key(at, color, power, to, size=1.5):
    """An area lamp that is not seen in mirrors: eyes and polished metal stay clean."""
    o = lamp('AREA', at, color, power, to=to, size=size)
    o.visible_glossy = False
    return o


def stones(n, at, reach_, size=.3, color='#4b4038', seed=1, up=1.0, lo=None, away=None, flat=.8, glow=None, power=3.0, spots=None):
    """Broken rock with worn edges and a rough skin (the kit's rocks have flat faces). glow: light in its cracks. spots: places instead of chance."""
    g = np.random.RandomState(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1)
    o = bpy.context.object
    C = np.array([v.co for v in o.data.vertices]); T = np.array([p.vertices for p in o.data.polygons])
    bpy.data.objects.remove(o)
    V, F, i = [], [], 0
    for k in range(n if spots is None else len(spots)):
        if spots is None:
            d = g.normal(0, 1, 3); d[2] = abs(d[2]) * up
            if away is not None:
                d = d * .7 + np.array(away) * 1.2
            d /= np.linalg.norm(d); q = g.uniform(.12, 1) ** .7
            p, s = np.array(at, float) + d * reach_ * q, size * g.uniform(.35, 1.5) * (1.25 - .7 * q)
            if lo is not None:
                p[2] = max(p[2], lo)
        else:
            p, s = np.array(spots[k][:3], float), spots[k][3]
        r = np.full(len(C), 9.0)
        for _ in range(13):  # cut by planes, the cut edges a little round
            a = g.normal(0, 1, 3); a /= np.linalg.norm(a)
            c = C @ a
            r = -np.log(np.exp(-14 * r) + np.exp(-14 * np.where(c > .08, g.uniform(.62, 1.0) / np.maximum(c, .08), 9.0))) / 14
        w = g.uniform(1.5, 3.5, (4, 3)); ph = g.uniform(0, TAU, 4)
        r = r * (1 + .035 * sum(np.sin(C @ w[j] * 2.2 + ph[j]) for j in range(4)))
        R = np.array(Euler(g.uniform(0, TAU, 3)).to_matrix()); st = np.array([g.uniform(.8, 1.3), g.uniform(.8, 1.2), g.uniform(flat * .7, flat * 1.2)])
        V.append(p + ((C * r[:, None]) @ R.T * st) * s); F.append(T + i); i += len(C)
    m = solid(color, .8)
    nt, N, L = nodes(m)
    p = next(n_ for n_ in nt.nodes if n_.type == 'BSDF_PRINCIPLED')
    b, z, t = N('ShaderNodeBump'), N('ShaderNodeTexNoise'), N('ShaderNodeNewGeometry')
    L(t.outputs['Position'], z.inputs['Vector']); z.inputs['Scale'].default_value, z.inputs['Detail'].default_value, z.inputs['Roughness'].default_value = 3.5, 9, .65
    b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .55, .12
    L(z.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    c = N('ShaderNodeMix'); c.data_type = 'RGBA'; c.inputs[6].default_value = tuple(x * .45 for x in rgb(color)[:3]) + (1,); c.inputs[7].default_value = tuple(min(1, x * 1.5) for x in rgb(color)[:3]) + (1,)
    L(z.outputs[0], c.inputs[0]); L(c.outputs[2], p.inputs['Base Color'])
    if glow:
        k = math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', noise_(nt, *[math_(nt, 'MULTIPLY', q, 1.3) for q in sep_(nt, t.outputs['Position'])], 2), .5))
        L(math_(nt, 'MULTIPLY', math_(nt, 'POWER', math_(nt, 'SUBTRACT', 1, math_(nt, 'MULTIPLY', k, 26), True), 2), power), p.inputs['Emission Strength'])
        p.inputs['Emission Color'].default_value = rgb(glow)
    return mesh(np.concatenate(V), np.concatenate(F).tolist(), m, True, 'stones')


def sep_(nt, v):
    s = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(v, s.inputs[0])
    return s.outputs[0], s.outputs[1], s.outputs[2]


def rune(at, r, look, kind=0, color='#b45cff', roll=0.0, power=9.0, body='#2a1650'):
    """A round stone with one small constellation burning in it, facing a place."""
    GLYPH = (([(-.62, .30), (-.18, .58), (.10, .10), (.58, .28)], [(.10, .10), (-.10, -.62)]),
             ([(-.55, -.45), (-.40, .20), (.05, .60), (.48, .12), (.30, -.50)],),
             ([(-.60, .0), (-.10, .28), (.28, -.10), (.62, .22)], [(.28, -.10), (.10, -.60)], [(-.10, .28), (.0, .66)]),
             ([(0, .62), (-.42, .0), (.0, -.62), (.42, .0), (0, .62)],),
             ([(-.50, .50), (.0, .16), (.50, .50)], [(.0, .16), (.0, -.28), (-.40, -.55)], [(.0, -.28), (.42, -.50)]),
             ([(-.58, -.20), (-.20, .32), (.30, .40), (.55, -.05), (.18, -.46)],))
    at = Vector(at)
    R = (Vector(look) - at).to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')
    prof = [(0, .14), (.62, .14), (.70, .20), (.92, .20), (1.0, .10), (1.0, -.10), (.9, -.2), (0, -.2)]
    n = 56
    V = [at + R @ Vector((q * math.cos(TAU * k / n), q * math.sin(TAU * k / n), z)) * r for q, z in prof for k in range(n)]
    F = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(prof) - 1) for k in range(n)]
    o = mesh(V, F, solid(body, .25, .55), name='rune')
    o.modifiers.new('e', 'EDGE_SPLIT').split_angle = math.radians(40)
    g, hot = shine(color, power * .8), shine('#fff4ff', power * 1.3)
    for line in GLYPH[kind % len(GLYPH)]:
        P = [at + R @ Vector((x * .8, y * .8, .16)) * r for x, y in line]
        tube(P, .026 * r, g, 8)
        for i, p in enumerate(P):  # stars with four points
            s = (.17 if i % 2 else .12) * r
            q = [p + R @ Vector((math.cos(a) * w, math.sin(a) * w, .02 * r)) for a, w in ((TAU * j / 8, s if j % 2 == 0 else s * .3) for j in range(8))]
            mesh(q + [p + R @ Vector((0, 0, .05 * r))], [(j, (j + 1) % 8, 8) for j in range(8)], hot, False, 'star')
    tube([at + R @ Vector((.81 * math.cos(a), .81 * math.sin(a), .2)) * r for a in np.linspace(0, TAU, 60)], .024 * r, g, 8)
    return o


def whirl(at, r, deep, color='#1a5fc0'):
    """A sea that turns: a funnel with foam wound round it."""
    nr, na = 110, 260
    V, F = [], []
    for i in range(nr):
        q = .12 + (r - .12) * (i / (nr - 1)) ** 1.5
        for j in range(na):
            a = TAU * j / na
            tw = a + 2.6 * math.log(q)
            z = -deep * math.exp(-q / 1.25) * 1.6 + .10 * math.sin(3 * tw) * min(1, q) + .05 * math.sin(7 * tw + 1.3 * q) + .06 * math.sin(2.1 * q + 4 * a)
            V.append((at[0] + q * math.cos(a), at[1] + q * math.sin(a), at[2] + z))
    F = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr - 1) for j in range(na)]
    m = solid(color, .08)
    nt, N, L = nodes(m)
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Coat Weight'].default_value = .6
    x, y, z = sep_(nt, N('ShaderNodeNewGeometry').outputs['Position'])
    x, y = math_(nt, 'SUBTRACT', x, at[0]), math_(nt, 'SUBTRACT', y, at[1])
    q = math_(nt, 'SQRT', math_(nt, 'ADD', math_(nt, 'MULTIPLY', x, x), math_(nt, 'MULTIPLY', y, y)))
    lg = math_(nt, 'LOGARITHM', math_(nt, 'MAXIMUM', q, .05), math.e)
    a = math_(nt, 'ADD', math_(nt, 'ARCTAN2', y, x), math_(nt, 'MULTIPLY', lg, 2.6))
    f = noise_(nt, math_(nt, 'MULTIPLY', math_(nt, 'COSINE', a), 2.2), math_(nt, 'MULTIPLY', math_(nt, 'SINE', a), 2.2), math_(nt, 'MULTIPLY', lg, .9), 9, .68)
    foam = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', f, .53), 9, True)
    near = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.5, q), 1.2, True)
    c = N('ShaderNodeMix'); c.data_type = 'RGBA'; c.inputs[6].default_value = rgb(color); c.inputs[7].default_value = rgb('#e8fbff')
    L(foam, c.inputs[0]); L(c.outputs[2], p.inputs['Base Color'])
    L(math_(nt, 'ADD', math_(nt, 'MULTIPLY', foam, .85), .06), p.inputs['Roughness'])
    p.inputs['Emission Color'].default_value = rgb('#19d8e8')
    L(math_(nt, 'MULTIPLY', near, .5), p.inputs['Emission Strength'])
    b = N('ShaderNodeBump'); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .5, .15
    L(f, b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    return mesh(V, F, m, name='sea')


def card_back(at, h, turn_, image='back.webp'):
    """A card of the game, h high, seen from its back. turn_: degrees round x, y, z; 90, 0, 0 stands upright and faces the viewer."""
    im = bpy.data.images.load(os.path.abspath(os.path.join(ROOT, 'assets', 'cards', image)))
    W, H = im.size
    w, n, r = h * W / H, 8, h * .045
    P = [(sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0 + 90, n))]
    t = h * .006
    k = len(P)
    V = [(x, y, t) for x, y in P] + [(x, y, -t) for x, y in P]
    o = mesh(V, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], solid('#c9a24e', .3, .9), False, 'card')
    m = bpy.data.materials.new('back'); o.data.materials.append(m); o.data.polygons[0].material_index = 1
    nt, N, L = nodes(m)
    p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED')
    i = N('ShaderNodeTexImage'); i.image = im
    L(i.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value, p.inputs['Coat Weight'].default_value = .4, .5
    l = o.data.uv_layers.new(name='uv')
    for q in o.data.loops:
        x, y, _ = V[q.vertex_index]; l.data[q.index].uv = (x / w + .5, y / h + .5)
    o.location, o.rotation_euler = at, [math.radians(a) for a in turn_]
    return o


def boxes(spots, mat, seed=1, name='blocks', edge=.12):
    """Cubes with worn edges at (place, half its size); all turned alike when seed is None."""
    g = np.random.RandomState(seed or 0)
    V, F = [], []
    e = 1 - edge
    C, T = [], []
    for ax in range(3):
        for sg in (-1, 1):
            i = len(C)
            for a, b in ((-e, -e), (e, -e), (e, e), (-e, e)):
                v = [0, 0, 0]; v[ax] = sg; v[(ax + 1) % 3] = a; v[(ax + 2) % 3] = b; C.append(v)
            T.append((i, i + 1, i + 2, i + 3) if sg > 0 else (i + 3, i + 2, i + 1, i))
    C = np.array(C, float)
    def f_of(ax, sg): return (ax * 2 + (sg > 0)) * 4
    for ax in range(3):  # bevels between two faces
        b, c = (ax + 1) % 3, (ax + 2) % 3
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                q = [i for i in range(f_of(b, s1), f_of(b, s1) + 4) if C[i][c] * s2 > 0] + [i for i in range(f_of(c, s2), f_of(c, s2) + 4) if C[i][b] * s1 > 0]
                q = sorted(q, key=lambda i: C[i][ax]); T.append((q[0], q[1], q[3], q[2]))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                T.append(tuple(i for i in range(24) if C[i][0] * sx > 0 and C[i][1] * sy > 0 and C[i][2] * sz > 0))
    for p, s in spots:
        R = np.eye(3) if seed is None else np.array(Euler(g.normal(0, .5, 3)).to_matrix())
        i = len(V); V += [tuple(np.array(p) + R @ (c * s)) for c in C]; F += [tuple(i + j for j in t) for t in T]
    return mesh(V, F, mat, False, name)


def arrows(spots, size=1.0, wood='#6a4a30', tip='#c8d0dc', feather='#a03028', glow=None):
    """Arrows at (place of the tip, direction, length)."""
    w, t, f = solid(wood, .6), solid(tip, .25, .9, glow, 3 if glow else 0), solid(feather, .7)
    for p, d, l in spots:
        p, d = Vector(p), Vector(d).normalized()
        a = d.cross(Vector((.1, .3, 1))).normalized(); b = d.cross(a)
        tube([p - d * l, p - d * .1 * l], .012 * size, w, 8)
        tube([p - d * .16 * l, p - d * .13 * l, p], [.012 * size, .042 * size, .001], t, 6)
        V, F = [], []
        for k in range(3):
            q = a * math.cos(TAU * k / 3) + b * math.sin(TAU * k / 3); i = len(V)
            V += [p - d * l, p - d * l * 1.02 + q * .075 * size, p - d * l * .86 + q * .06 * size, p - d * l * .78]; F.append((i, i + 1, i + 2, i + 3))
        mesh(V, F, f, False, 'feather')


def seal(at, size, look, lit=1.0, roll=0.0):
    """One of the five Seals of Dawn from the table. lit: 0 asleep, 1 burning."""
    old, om = set(bpy.data.objects), set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'assets', 'cards', 'seal.glb'))
    new = [o for o in bpy.data.objects if o not in old]
    q = link(bpy.data.objects.new('seal', None))
    for o in new:
        if o.name.startswith('Icosphere'):
            bpy.data.objects.remove(o)
        elif o.parent is None:
            o.parent = q
    q.location, q.scale = at, (size,) * 3
    q.rotation_euler = ((Vector(look) - Vector(at)).to_track_quat('-Y', 'Z').to_matrix() @ Matrix.Rotation(roll, 3, 'Y')).to_euler()
    for m in set(bpy.data.materials) - om:
        p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not p:
            continue
        k = m.name.split('.')[0]
        if k == 'core':
            p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = rgb('#ffb040'), .15 + 9 * lit
        elif k == 'gold':
            p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = rgb('#ff9a20'), .02 + .45 * lit
        m.cycles.emission_sampling = 'NONE'
    return q


def droop(root_of, stiff=.5, k=.5):
    """For frozen(): what hangs on certain bones bends down like warm wax, the more the farther out. root_of: {part of a bone name: (joint, k)}."""
    def f(co, who):
        co = co.copy()
        for name, (p, kk) in root_of.items():
            i = np.array([w.startswith(name) for w in who])
            if i.any():
                d = co[i] - np.array(p)
                s = np.maximum(np.linalg.norm(d, axis=1) - stiff * .3, 0)
                shrink = 1 / (1 + kk * s * .55)
                n = d * shrink[:, None]
                n[:, 2] -= kk * s * s * .75
                n[:, 0] += .05 * np.sin(s * 7) * s
                co[i] = np.array(p) + n
        return co
    return f


def tip(h, bone):
    """The farthest point of what a bone carries: the end of a staff, a blade, a tail."""
    j, best, far = joint(h, bone), None, -1
    dg = bpy.context.evaluated_depsgraph_get()
    for o in h['body']:
        if bone not in o.vertex_groups:
            continue
        k = o.vertex_groups[bone].index
        e = o.evaluated_get(dg)
        for v, w in zip(o.data.vertices, e.data.vertices):
            if any(g.group == k and g.weight > .2 for g in v.groups):
                p = e.matrix_world @ w.co
                if (p - j).length > far:
                    best, far = p, (p - j).length
    return best


def point(h, bone, way):
    """Turns a hand until what it holds points a way."""
    j = joint(h, bone)
    spin(h, bone, (tip(h, bone) - j).rotation_difference(Vector(way)).to_matrix())


def plate(outline, a, b, face, thick, mat):
    """A flat piece of metal cut along (how far from a to b, half its width), its broad side to a place."""
    a, b = Vector(a), Vector(b)
    d = b - a; s = d.cross(Vector(face) - a).normalized(); n = s.cross(d).normalized()
    V, F, k = [], [], len(outline)
    for z, w_ in ((1, .72), (.35, 1), (-1, 1)):
        for sg in (1, -1):
            V += [a + d * u + s * w * w_ * sg + n * thick * z for u, w in outline]
    q = lambda z, sg, i: (z * 2 + sg) * k + i
    for i in range(k - 1):
        F.append((q(0, 0, i), q(0, 0, i + 1), q(0, 1, i + 1), q(0, 1, i)))
        for z in (0, 1):
            for sg in (0, 1):
                f = (q(z, sg, i), q(z + 1, sg, i), q(z + 1, sg, i + 1), q(z, sg, i + 1)); F.append(f if sg else f[::-1])
    return mesh(V, F, mat, False, 'plate')


def soil(color='#2a2a30', z=0.0, rough=.8, bump=.6, scale=1.2, wet=0.0):
    """Bare dark ground, no circles on it: earth, rock or wet stone."""
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 20, z))
    o = bpy.context.object
    m = solid(color, rough); o.data.materials.append(m)
    nt, N, L = nodes(m)
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    x, y, _ = sep_(nt, N('ShaderNodeNewGeometry').outputs['Position'])
    f = noise_(nt, math_(nt, 'MULTIPLY', x, scale), math_(nt, 'MULTIPLY', y, scale), 0, 10, .62)
    b = N('ShaderNodeBump'); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = bump, .35
    L(f, b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    if wet:
        L(math_(nt, 'SUBTRACT', rough, math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', .52, f), 6, True), wet)), p.inputs['Roughness'])
    return o


def haunt(h, lo, hi, glow, axis='X', power=1.6, scale=1.6):
    """One body, two states: his own colours beyond hi, burning ghost light before lo, torn between them."""
    def f(m):
        nt, N, L = nodes(m)
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs['Surface'].is_linked:
            return
        src = out.inputs['Surface'].links[0].from_socket
        P = dict(zip('XYZ', sep_(nt, N('ShaderNodeNewGeometry').outputs['Position'])))
        v = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', P[axis], lo), 1 / (hi - lo))
        n = noise_(nt, *[math_(nt, 'MULTIPLY', P[k], scale) for k in 'XYZ'], 5)
        v = math_(nt, 'ADD', v, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n, .5), 1.6))
        w, e, t, g, x = (N('ShaderNode' + k) for k in ('LayerWeight', 'Emission', 'BsdfTransparent', 'MixShader', 'MixShader'))
        w.inputs[0].default_value = .42
        e.inputs[0].default_value = rgb(glow)
        rim = math_(nt, 'POWER', w.outputs['Facing'], 1.5)
        edge = math_(nt, 'SUBTRACT', 1, math_(nt, 'MULTIPLY', math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', v, .5)), 5), True)
        L(math_(nt, 'ADD', math_(nt, 'MULTIPLY', rim, power), math_(nt, 'MULTIPLY', edge, 5)), e.inputs[1])
        L(math_(nt, 'ADD', math_(nt, 'MULTIPLY', rim, .6), .40, True), g.inputs[0]); L(t.outputs[0], g.inputs[1]); L(e.outputs[0], g.inputs[2])
        L(math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', v, .5), 9, True), x.inputs[0]); L(g.outputs[0], x.inputs[1]); L(src, x.inputs[2])
        L(x.outputs[0], out.inputs['Surface'])
    all_of(h, f)


def roses(spots, color='#a00a1c', seed=1, glow=0.0):
    """Rose heads at (place, way up, radius)."""
    g = np.random.RandomState(seed)
    C, T = [], []
    nu, nv = 8, 9
    for ring_ in range(6):  # from the bud outwards
        n = (3, 3, 4, 5, 5, 6)[ring_]; q = ring_ / 5
        for k in range(n):
            a0 = TAU * (k + ring_ * .37) / n + g.uniform(-.1, .1); i = len(C)
            for u in np.linspace(0, 1, nu):
                for v in np.linspace(-1, 1, nv):
                    a = a0 + v * (1.25 if ring_ < 2 else .95) * (.55 + .45 * math.sin(math.pi * min(1, u * .8 + .15)))
                    rad = (.10 + .16 * ring_) * (.35 + .65 * u ** .6) + .20 * q * u ** 4 + .02 * v
                    z = (-.35 + (.95 - .55 * q) * u - .22 * q * u ** 5) - .10 * v * v * u - .06 * abs(v) ** 6
                    C.append((math.cos(a) * rad, math.sin(a) * rad, z + .015 * math.sin(9 * a + ring_)))
            T += [(i + r * nv + c, i + r * nv + c + 1, i + (r + 1) * nv + c + 1, i + (r + 1) * nv + c) for r in range(nu - 1) for c in range(nv - 1)]
    C, T = np.array(C), np.array(T)
    V, F = [], []
    for i, (p, up, r) in enumerate(spots):
        R = np.array((Vector(up).to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(g.uniform(0, TAU), 3, 'Z')))
        V.append(np.array(p) + (C * r) @ R.T); F.append(T + i * len(C))
    m = solid(color, .5, 0, color, glow)
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Sheen Weight'].default_value = .4
    o = mesh(np.concatenate(V), np.concatenate(F).tolist(), m, True, 'roses')
    s = o.modifiers.new('thick', 'SOLIDIFY'); s.thickness = .012
    return o


def mirrored():
    """Swaps left and right in the whole finished scene (call it last): two pictures of one series must not share their layout."""
    S = Matrix.Diagonal((-1, 1, 1, 1))
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.parent is None]:
        M = S @ o.matrix_world
        o.matrix_world = M @ S if o.type in ('LIGHT', 'CAMERA') else M


# ------------------------------------------------------------------ the pictures
def dragon_eye(at, A=4.3, B=2.3, roll=12, color='#ffb020', rim='#ff4a10'):
    """The eye of something as big as a mountain: a burning ball in rows of dark scales."""
    g = np.random.RandomState(5)
    M = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(roll), 4, 'Y')
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=96, ring_count=48)
    o = bpy.context.object
    o.matrix_world = M @ Matrix.Translation((0, 1.7, 0)) @ Matrix.Diagonal((A * 1.04, 2.2, A * .86, 1))
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new('iris'); o.data.materials.append(m)
    nt, N, L = nodes(m)
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t, s = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ')
    L(t.outputs['Object'], s.inputs[0])
    x, z = s.outputs['X'], s.outputs['Z']
    r = math_(nt, 'SQRT', math_(nt, 'ADD', math_(nt, 'MULTIPLY', x, x), math_(nt, 'MULTIPLY', z, z)))
    r1 = math_(nt, 'MAXIMUM', r, .001)
    fib = noise_(nt, math_(nt, 'MULTIPLY', math_(nt, 'DIVIDE', x, r1), 15), math_(nt, 'MULTIPLY', math_(nt, 'DIVIDE', z, r1), 15), math_(nt, 'MULTIPLY', r, 2.2), 6, .65)
    q = math_(nt, 'ADD', math_(nt, 'MULTIPLY', r, .92), math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', fib, .5), .42))
    c = N('ShaderNodeValToRGB'); L(q, c.inputs[0])
    e = c.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .14, rgb('#7a1404'), 1.0, rgb('#0e0201')
    for pos, col in ((.24, rim), (.34, color), (.46, '#ffd860'), (.60, '#e8780c'), (.76, '#8a2204'), (.90, '#2a0602')):
        k = e.new(pos); k.color = rgb(col)
    # the slit: a tall lens
    slit = math_(nt, 'ADD', math_(nt, 'ABSOLUTE', math_(nt, 'MULTIPLY', x, 7.0)), math_(nt, 'POWER', math_(nt, 'ABSOLUTE', math_(nt, 'MULTIPLY', z, 1.75)), 2.0))
    open_ = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', slit, .80), 9, True)
    L(math_(nt, 'MULTIPLY', open_, 1.05), p.inputs['Emission Strength']); L(c.outputs[0], p.inputs['Emission Color'])
    p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value, p.inputs['Coat Weight'].default_value = rgb('#050101'), .08, 1
    m.cycles.emission_sampling = 'NONE'

    V, F = [], []
    rows = 15
    for k in range(rows):
        off = .10 + .0 + k * .36 + k * k * .016
        big = .30 + k * .055
        a0, b0 = A + off * 1.15, B + off
        per = TAU * (a0 + b0) / 2
        n = int(per / (big * 1.15))
        for i in range(n):
            t0 = TAU * (i + .5 * (k % 2)) / n + g.uniform(-.01, .01)
            st, ct = math.sin(t0), math.cos(t0)
            pos = Vector((a0 * ct, 0, b0 * st * abs(st) ** .35))
            out = Vector((ct * .75, 0, (abs(st) ** .7) * (1 if st > 0 else -1))).normalized()
            hgt = 1.15 * math.exp(-((k - 2.2) / 3.0) ** 2) + (1.1 if st > 0 else .35) * math.exp(-((k - 5) / 2.2) ** 2) * abs(st)   # lids and the brow stand out
            pos.y = .55 - hgt * 1.25 + k * .10
            nrm = Vector((0, -1, 0)); side = out.cross(nrm).normalized()
            nrm = (nrm + out * .28).normalized(); up = side.cross(nrm).normalized()
            up = up if up.dot(out) > 0 else -up
            L_, W_, j = big * g.uniform(1.15, 1.5), big * g.uniform(.62, .74), len(V)
            nu, nv = 6, 7
            for u in np.linspace(0, 1, nu):
                w = (1 - u ** 2.6) ** .75 + .02
                for v in np.linspace(-1, 1, nv):
                    lift = (.34 * (1 - v * v * .9) * (1 - .25 * u) + .14 * math.exp(-(v / .16) ** 2)) * big + u * big * .22
                    V.append(M @ (pos + up * L_ * (u - .35) + side * W_ * w * v + nrm * lift))
            F += [(j + r_ * nv + c_, j + r_ * nv + c_ + 1, j + (r_ + 1) * nv + c_ + 1, j + (r_ + 1) * nv + c_) for r_ in range(nu - 1) for c_ in range(nv - 1)]
    sk = solid('#5a3830', .40, .15)
    nt, N, L = nodes(sk)
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Coat Weight'].default_value = .35
    b, nz = N('ShaderNodeBump'), N('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value, b.inputs['Strength'].default_value = 5, 8, .5
    L(nz.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    mesh(V, F, sk, name='scales')
    # a dark skin behind the scales, with a hole for the eye
    Vb, Fb, nb = [], [], 96
    for j, (off, y) in enumerate(((-.02, .75), (3, .9), (12, 3.0))):
        for i in range(nb):
            t0 = TAU * i / nb; st, ct = math.sin(t0), math.cos(t0)
            Vb.append(M @ Vector(((A + off) * ct, y, (B + off) * st * abs(st) ** .35)))
    Fb = [(j * nb + i, j * nb + (i + 1) % nb, (j + 1) * nb + (i + 1) % nb, (j + 1) * nb + i) for j in range(2) for i in range(nb)]
    mesh(Vb, Fb, solid('#0a0707', .8), name='hide')


@art
def sign_dragon():
    """Call of the Elder Wyrm: she lifts the lance, and what she took for the mountain opens an eye."""
    stage(None, sky=.12); backdrop('#0c0c14', '#07070c')
    camera((-1.1, -7.3, 1.0), (.15, 6, 3.7), lens=37, focus=(-.7, 0, 2), f=5, roll=-4)
    dragon_eye((.95, 6.0, 4.75), A=4.4, B=2.5)
    d = hero('dravenna', 'attack', .6, face=24, size=1.05, glow=.5); place(d, (-.95, -.2, 0)); d['root'].location.z = -.74
    stones(0, 0, 0, color='#2c2828', seed=4, flat=.7, spots=[(-.72, -.1, -.50, .92), (-2.6, .8, -1.4, 1.5), (.9, .7, -1.4, 1.35), (2.9, 1.6, -1.5, 1.7), (.2, -1.4, -1.6, .9), (-4.6, 2.5, -.9, 1.7), (4.9, 3, -.6, 1.6)])
    for x, z, w in ((.9, 4.8, 22), (-1.6, 4.0, 9), (3.4, 5.4, 9)):  # the light of the eye on its own lids
        lamp('POINT', (x, 2.6, z), '#ff8a2c', w, size=1.0).visible_glossy = False
    key((-1.2, 2.2, 4.4), '#ffa040', 16, (-.9, 0, 2.2), 1)
    key((-8, 0, 11), '#a0a8e0', 34, (0, 5.5, 6), 3)
    key((-3.2, -4.2, 2.4), '#b4c6ff', 6, (-.9, 0, 1.8), 1.2)
    key((1.0, -4.6, 3.0), '#ffe0c0', 5, (-.9, 0, 2.0), 1.2)
    smoke((-4, 3.5, .3), 9, 3.4, '#0c0a0e', '#3a2018', .8, .8, 1.0); smoke((4.5, 3.2, .1), 9, 3.2, '#0c0a0e', '#44261a', .8, .8, 4.0)
    sparks(36, (-4, -2, -1), (5, 5, 8), '#ff9a40', .012, 9, 3, (.25, 0, 1), .3, 4)


@art
def sign_garden():
    """Crimson Harvest: her blade goes through the greatest of the roses, and all that is cut flies round her in one red arc."""
    stage('garden', sky=.07, dark=.25, keep=('land', 'prop')); soil('#141814')
    camera((-.55, -3.9, .95), (.05, 0, 1.95), lens=28, focus=(.3, -.5, 2.2), f=5, roll=7)
    h = loose(place(hero('mantissa', 'attack', .8, face=-32, size=1.72, glow=.1, dark=.75), (1.02, .5, 0))); h['root'].location.z = -.30; bpy.context.view_layer.update()
    sd = 'L' if joint(h, 'arm1.L').x < joint(h, 'arm1.R').x else 'R'
    s0 = joint(h, 'arm1.' + sd)
    reach(h, 'arm1.' + sd, 'arm2.' + sd, 'blade.' + sd, s0 + Vector((-.62, -.75, -.12)), (0, 0, -1))
    j = joint(h, 'blade.' + sd)
    big = at_view(.33, .50, 3.1)
    n_, best = (tip(h, 'blade.' + sd) - j).length, None
    for d_ in np.linspace(1.5, (j - bpy.context.scene.camera.location).length, 120):  # where along the line of sight the whole blade is seen, neither short nor cut
        q_ = at_view(.17, .55, d_); e_ = abs((q_ - j).length - n_)
        if best is None or e_ < best[0]:
            best = (e_, q_)
    point(h, 'blade.' + sd, best[1] - j)
    b1 = tip(h, 'blade.' + sd)
    g = np.random.RandomState(5)
    arc = curve([at_view(x, y, d) for x, y, d in ((-.12, .92, 2.0), (.08, .66, 2.4), (.24, .36, 3.4), (.47, .15, 5.0), (.74, .09, 6.6), (.97, .20, 7.6), (1.12, .40, 8.4))], 120)
    heads = [(big, Vector((-.35, -.8, .55)), .44)]
    for u, r, o in ((.09, .33, -.10), (.235, .30, .10), (.33, .30, -.12), (.42, .30, .12), (.52, .30, -.10), (.62, .30, .10), (.72, .30, -.10), (.82, .30, .08), (.92, .28, 0)):
        q = Vector(arc[int(u * (len(arc) - 1))]) + Vector((o, 0, -o))
        heads.append((q, Vector((g.uniform(-.6, .6), -.8, g.uniform(.2, .9))), r))
    roses(heads, '#a00c1e', 3, .05)
    spots = []
    for k in range(420):
        u = g.uniform(0, 1); i = int(u * (len(arc) - 2)); q = Vector(arc[i]); d = Vector(arc[i + 1]) - q
        sp = .10 + .20 * u
        spots.append((q + Vector(g.normal(0, sp, 3)), d.normalized() + Vector(g.normal(0, .4, 3)), g.uniform(.6, 1.4)))
    for k in range(46):  # the great one bursts where the blade goes through
        v = Vector(g.normal(0, 1, 3)); v.normalize(); spots.append((big + v * g.uniform(.38, .75), v, g.uniform(.6, 1.2)))
    eye = bpy.context.scene.camera.location
    def free(q, pad):  # nothing red between us and the blade
        for u in np.linspace(.1, 1, 14):
            m = j.lerp(b1, u); v = m - eye; t = (q - eye).dot(v) / v.dot(v)
            if t < 1.04 and (q - eye - v * t).length < pad * max(t, .2):
                return False
        return True
    spots = [x for x in spots if free(Vector(x[0]), .30)]
    petals(spots, .16, '#a80a1e', '#ff1030', 2, .10)
    sweep(arc[::17], [.3, .8, 1.0, 1.2, 1.3, 1.2, 1.0, .6][:len(arc[::17])], '#ff1a38', .8, '#ff6a78', 3)
    toward = (bpy.context.scene.camera.location - big).normalized()
    dg, P = bpy.context.evaluated_depsgraph_get(), []
    for o in h['body']:  # the outer edge of the blade itself, from its own points
        k = o.vertex_groups['blade.' + sd].index; e = o.evaluated_get(dg)
        P += [e.matrix_world @ w.co for v, w in zip(o.data.vertices, e.data.vertices) if any(q.group == k and q.weight > .5 for q in v.groups)]
    ax = (b1 - j); up = toward.cross(ax).normalized(); up = up if up.z > 0 else -up
    U = np.array([(p - j).dot(ax) / ax.dot(ax) for p in P]); H = np.array([(p - j).dot(up) for p in P]); edge = []
    for u in np.linspace(.22, .97, 16):
        near = np.where(np.abs(U - u) < .04)[0]
        if len(near):
            edge.append(P[near[np.argmax(H[near])]] + toward * .03)
    ribbon(curve(edge + [b1 + toward * .03], 70), lambda u: .075 * (1 - u) ** .35 + .008, '#f0dfb8', '#fffaf0', 1.5, .4, .0, .0, add=False)
    halo(big + Vector((0, -.4, 0)), .5, '#ff4050', .4, 2)
    lamp('POINT', big + Vector((.1, -.6, -.5)), '#ff5060', .5, size=.25)
    lamp('POINT', Vector(arc[55]) + Vector((0, -.6, 0)), '#ff3a50', 6, size=.4)
    lamp('SPOT', (3.0, 4.5, 5.5), '#e8ffe0', 30, to=(1, .4, 2.2), size=.3, angle=44)
    key((-.4, -4.2, 3.8), '#f0ffe8', 3.2, (1.0, .4, 2.7), 1.2)
    key((-3.0, -3.0, 4.0), '#ffe0d8', 1.2, (-.8, -.6, 2.0), 1.4)
    key((-3.4, 2.4, 3.6), '#c8d8ff', 8, (-.6, .2, 2.2), 1.4)
    mist(.004, '#98a098', hi=(20, 25, 7))


@art
def sign_dino():
    """Primal Fury: the first blow has gone through the stone in front of us, the second opens beside it."""
    stage('dino', sky=.14, dark=.35, keep=('land', 'prop')); soil('#2a2420')
    camera((.35, -4.0, 1.0), (.0, 0, 2.05), lens=27, focus=(-.35, -1.4, 2.4), f=4.5, roll=-7)
    h = place(hero('spinarok', 'attack', 1.0, face=-16, size=1.35, glow=.1), (.85, 1.2, 0)); h['root'].location.z = .62; loose(h); turn(h, 'neck1', (1, 0, 0), 14)
    # the slab, between us and him: its upper rim torn
    nx, nz, V, F = 90, 60, [], []
    g = np.random.RandomState(4); ph = g.uniform(0, TAU, 12)
    for i in range(nx + 1):
        x = -.15 + 1.3 * i / nx
        top = .43 + .10 * math.sin(3 * x + ph[0]) + .055 * math.sin(9 * x + ph[1]) + .03 * math.sin(23 * x + ph[2]) + .16 * (x - .5) ** 2
        for j in range(nz + 1):
            v = j / nz; y = top + (1.15 - top) * v
            n = sum(math.sin(x * w * 7 + ph[k]) * math.sin(y * w * 6 + ph[k + 5]) / w for k, w in enumerate((1, 2.1, 3.7, 6.1)))
            V.append(at_view(x, y, 2.75 + .07 * n + .5 * max(0, .06 - v) * 6))
    F = [(i * (nz + 1) + j, i * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j) for i in range(nx) for j in range(nz)]
    st = stones(1, (0, 30, -30), 0, .01, '#37302c').data.materials[0]
    mesh(V, F, st, name='slab')
    for i, (dx, w, power, part) in enumerate(((0, .38, 5, 1.0), (.30, .34, 4, .72))):
        P = [(.60 + dx, .33), (.50 + dx * .97, .47), (.36 + dx * .94, .64), (.17 + dx * .9, .84)]
        c = curve([at_view(x, y, 2.55 - .05 * k) for k, (x, y) in enumerate(P)], 70)
        c = c[:int(len(c) * part)]
        prof = lambda u, w=w, i=i: w * math.sin(math.pi * min(1, u * .94 + .03)) ** .75 * (1 + .16 * math.sin(23 * u + i) + .10 * math.sin(51 * u + 2 * i))
        ribbon([q + (q - bpy.context.scene.camera.location).normalized() * .06 for q in map(Vector, c)], lambda u: prof(u) * 1.7, '#0c0605', '#0c0605', .02, .7, .0, .0, 0, add=False)
        ribbon(c, prof, '#e02a04', '#ffc24a', 2.6, .5, .0, .02, .5, seed=i, add=False)
        ribbon(c, lambda u: prof(u) * .45, '#ff7a18', '#fff2c8', 3.2, 1.2, .0, .02, .4, seed=i + 4)
        eye_, chips = bpy.context.scene.camera.location, []
        for u in np.linspace(.12, .95, 34 if i == 0 else 22):  # broken rims, standing up
            q = Vector(c[int((len(c) - 1) * u)]); d_ = (Vector(c[min(len(c) - 1, int((len(c) - 1) * u) + 1)]) - Vector(c[max(0, int((len(c) - 1) * u) - 1)])).normalized()
            n_ = d_.cross(eye_ - q).normalized()
            for sg in (-1, 1):
                chips.append(tuple(q + n_ * sg * (prof(u) * .5 + g.uniform(.0, .05)) + d_ * g.uniform(-.04, .04)) + (g.uniform(.025, .075),))
        stones(0, 0, 0, color='#4a3a32', seed=i + 20, spots=chips)
        ribbon(c, lambda u: prof(u) * 2.6, '#ff4a10', '#ff9a40', .9, 2.0, .1, .05)
        for u in (.35, .7):
            q = Vector(c[int((len(c) - 1) * u)])
            lamp('POINT', q + (bpy.context.scene.camera.location - q).normalized() * .3, '#ff6a20', .8, size=.2)
            lamp('POINT', q + Vector((-.3, .8, .7)), '#ff6a20', .35, size=.3)
        for _ in range(0):  # cracks that run away from it
            u = g.uniform(.15, .9); q = Vector(c[int((len(c) - 1) * u)]); s_ = g.choice((-1, 1))
            R_ = bpy.context.scene.camera.rotation_euler.to_matrix(); d_ = R_ @ Vector((s_ * .8, .45 * s_ + g.uniform(-.5, .5), 0))
            p2 = [q]
            for _k in range(4):
                p2.append(p2[-1] + d_ * g.uniform(.06, .13) + R_ @ Vector((g.normal(0, .04), g.normal(0, .04), 0)))
            tube(p2, [.013, .010, .008, .005, .001], shine('#ff7a20', 5), 5)
    stones(16, at_view(.42, .52, 2.5), .8, .075, '#4a403a', 5, 1.0)
    lamp('SPOT', (3, 5, 6.5), '#ffe0c0', 26, to=(.1, .2, 2.2), size=.4, angle=44)
    key((-3.2, -2.6, 3.8), '#c8d0f0', 7, (-.2, -.6, 2.4), 1.2)
    sparks(36, (-2, -1.6, .5), (2, 1, 3), '#ffa040', .011, 9, 5, (.6, -.3, .5), .3, 4, near=1.8)
    mist(.006, '#a09890', hi=(30, 40, 8))


@art
def sign_undead():
    """Grave Dominion: the enemy's fallen paragon climbs out of the grave, and the dead king's hand is already over him."""
    stage('undead', sky=.10, dark=.30, keep=('land', 'prop')); soil('#1c1f20')
    camera((.35, -3.9, .95), (-.05, .1, 1.42), lens=28, focus=(-.5, -.4, 1.6), f=4.5, roll=-6)
    k = loose(place(hero('hollowmere', 'attack', .8, face=-52, size=1.36, glow=.10), (.95, .25, 0)))
    s = loose(place(hero('solhart', 'summon', .8, face=22, size=1.35, glow=.08, wear=.3), (-.62, -.25, 0))); s['root'].location.z = -1.45; bpy.context.view_layer.update()
    for n in ('wing1.L', 'wing1.R', 'wing2.L', 'wing2.R'):
        if n in s['rig'].pose.bones:
            s['rig'].pose.bones[n].scale = (.78,) * 3
    turn(s, 'waist', (1, .3, 0), 14); turn(s, 'neck', (1, .3, 0), 24)
    haunt(s, -1.15, -.40, '#3dffa8')
    head = joint(s, 'head')
    reach(k, 'upper.L', 'fore.L', 'hand.L', head + Vector((.05, -.30, .92)), (0, 0, -1))
    reach(k, 'upper.R', 'fore.R', 'hand.R', joint(k, 'upper.R') + Vector((-.25, .75, -.35)), (0, 1, 0)); aim(k, 'hand.R', 'fire', joint(k, 'hand.R') + Vector((-.5, .3, 1)))
    stones(0, 0, 0, color='#2c2e30', seed=7, flat=.6, spots=[(-1.75, -.3, .0, .55), (-1.35, -.95, -.05, .42), (-.55, -1.15, -.12, .45), (.25, -.95, -.05, .42), (.5, -.2, 0, .45), (-1.6, .5, .1, .6), (.1, .5, 0, .5), (-1.0, .9, .1, .5), (1.7, -1.7, -.35, .7)])
    lamp('POINT', (-.6, -.45, .15), '#35ffa0', 4, size=.4)
    lamp('POINT', (-.5, .75, .9), '#35ffa0', 3, size=.5)
    for i in range(4):
        x = -1.25 + .42 * i
        sweep([(x, -.1, -.1), (x - .1 + .1 * i, .1, .9), (x + .25 * math.sin(i * 2.2), .3, 2.2), (x + .4 * math.sin(i * 1.7 + 1), .4, 3.3)], [.3, .45, .4, .1], '#2fe39b', 1.8, '#d8fff0', i + 3)
    halo((-.55, 1.2, 1.4), 2.2, '#2fd894', .5, 2)
    lamp('SPOT', (3.0, 5, 6), '#a8b8e0', 40, to=(.8, .6, 2.2), size=.4, angle=44)
    key((-2.6, -3.8, 3.2), '#ffe4c4', 2.2, (-.3, -.3, 1.7), 1.2)
    key((2.4, -3.8, 3.0), '#b8c8f0', 5, (1.0, .6, 2.8), 1.2)
    sparks(26, (-1.6, -1, 0), (.8, 1, 3.5), '#8affd0', .011, 8, 3, (0, 0, 1), .3, 5)
    mist(.005, '#8a9498', hi=(20, 25, 5))


@art
def sign_magician():
    """Falling Constellation: he tears it out of the sky like a whip, and the first of its signs strikes right before us."""
    stage('magician', sky=.05, dark=.22, turn=20, keep=('land', 'prop')); soil('#17161c', wet=.4)
    camera((-.75, -3.7, .85), (.15, 0, 2.05), lens=28, focus=(.5, -.4, 2.4), f=5, roll=8)
    h = hero('vesper', 'attack', 1.1, face=-20, size=1.5, glow=.08, dark=.30)
    for m in {s.material for o in h['body'] for s in o.material_slots if s.material and s.material.name.startswith('metal')}:
        nt, N, L = nodes(m)
        p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        for l in list(p.inputs['Base Color'].links):
            nt.links.remove(l)
        p.inputs['Base Color'].default_value = rgb('#a87a30')
    h = loose(place(h, (.98, .35, 0)))
    reach(h, 'arm1.R', 'arm2.R', 'hand.R', joint(h, 'arm1.R') + Vector((-.70, -.5, .25)), (0, 0, -1))
    aim(h, 'hand.R', 'orb', joint(h, 'hand.R') + Vector((-.35, -.35, .8)))
    eye = bpy.context.scene.camera.location
    V = ((.335, .515, 2.85, .43), (.185, .235, 4.3, .36), (.32, .10, 6.2, .40), (.54, .055, 8.6, .44), (.77, .05, 12, .5))
    path = curve([at_view(1.10, -.02, 16)] + [at_view(x, y, d) for x, y, d, r in V[::-1]], 90)
    ribbon(path, lambda u: 2.4 - 1.75 * u, '#7a35ff', '#f0e0ff', 2.4, 2.0, .2, .02, .6)
    ribbon(path, lambda u: .16 - .09 * u, '#c890ff', '#ffffff', 7, 1.2, .1, .0)
    for i, (x, y, d, r) in enumerate(V):
        rune(at_view(x, y, d), r, eye + Vector((.5 * (-1) ** i, 0, .5)), (2, 0, 4, 1, 3)[i], roll=(.2, -.35, .3, -.2, .4)[i], power=8 if i == 0 else 6, body='#14101f')
    hit = at_view(.335, .515, 2.85); back = Vector((0, .45, 0))
    rays(hit + back, 1.75, '#a050ff', '#ffffff', 2.4, 5, 2.4, 1.5, 2); halo(hit + back, 1.0, '#c890ff', 1.2, 2)
    stones(0, 0, 0, color='#2c2a34', seed=5, flat=.8, spots=[tuple(at_view(.17, .80, 2.9)) + (.44,), tuple(at_view(.46, .82, 3.0)) + (.38,), tuple(at_view(.32, .92, 2.7)) + (.40,)])
    g = np.random.RandomState(3)
    bits = []
    for k in range(16):  # its lower rim splinters on the rock
        a = g.uniform(1.15 * math.pi, 1.85 * math.pi); q = g.uniform(.40, .72)
        bits.append((hit + bpy.context.scene.camera.rotation_euler.to_matrix() @ Vector((math.cos(a) * q, math.sin(a) * q * .8 - .03, g.uniform(.0, .35))), g.uniform(.02, .055)))
    boxes(bits[:10], solid('#14101f', .25, .55, '#b45cff', .5), 4, edge=.3); boxes(bits[10:], shine('#d8a8ff', 7), 5, edge=.3)
    sp = []
    for k in range(26):  # the ground flies where it strikes
        a = g.uniform(math.pi * .95, math.pi * 2.05); q = g.uniform(.20, .42)
        sp.append(tuple(at_view(.345 + math.cos(a) * q * .8, .49 - math.sin(a) * q * .62, g.uniform(2.2, 3.4))) + (g.uniform(.025, .085),))
    stones(0, 0, 0, color='#3a3644', seed=6, spots=sp)
    lamp('POINT', hit + Vector((.05, .15, -.35)), '#b070ff', 5, size=.3); lamp('POINT', hit + Vector((.45, .1, .35)), '#b070ff', 4, size=.3)
    lamp('SPOT', (3.0, 4.0, 5.0), '#c0a0ff', 40, to=(1, .3, 2.4), size=.3, angle=40)
    key((-2.6, 2.6, 4.6), '#a070ff', 14, (.9, .3, 2.8), .8)
    key((.3, -4.2, 3.4), '#fff0dc', 11, (1.0, .2, 2.8), 1.0)
    mist(.004, '#8c8c98', hi=(20, 25, 7))


@art
def sign_fish():
    """Drowning Current: in the throat of the whirlpool the brass king spins away on his back; his heart is the only fire in all the blue."""
    stage(None, sky=.25); backdrop('#0a1a30', '#22405c')
    camera((.05, -4.4, 6.6), (-.45, .75, -.15), lens=27, focus=(0, 0, .6), f=5, roll=-12)
    whirl((0, .1, 1.0), 14, 3.4, '#072a66')
    hero('maelstra', 'attack', 1.0, at=(-1.95, 4.1, .1), face=26, size=2.1, tilt=(16, 0), glow=.6)
    b = hero('boilerheart', 'attack', .8, at=(1.0, -2.05, -.05), face=38, size=.98, tilt=(-68, 8), glow=1.5)
    b = loose(b)
    f = spot_of(b, 'chest') if any('chest' in q.name for q in b['rig'].pose.bones) else Vector((0, .2, .6))
    for k in range(5):
        a0 = k * 1.27 + .3
        c = [((1.35 + 1.9 * s) * math.cos(a0 - 1.9 * s), .1 + (1.35 + 1.9 * s) * math.sin(a0 - 1.9 * s), -.35 + 1.35 * s ** .6) for s in np.linspace(1, 0, 7)]
        sweep(c, [.3, .7, .8, .7, .5, .3, .1], '#8adcf4', 1.0, '#ffffff', k + 2)
    lamp('SPOT', (-3, 6, 9), '#c8ecff', 60, to=(0, 0, .4), size=.4, angle=60)
    key((4.5, -3, 6), '#a8d8ff', 7, (0, 0, .8), 1.6)
    lamp('POINT', (.9, -1.0, 1.9), '#ff8a30', 3.2, size=.3)
    sparks(40, (-2.5, -2, .4), (2.5, 2.5, 3.0), '#dff8ff', .022, 1.6, 1.6, (.6, .2, .6), .6, 4, near=2.6)


@art
def sign_shadow():
    """Moonless Arrival: a card lifts like a trapdoor; in the dark below it one eye, outside it the last of a tail."""
    stage('shadow', sky=.09, dark=.30, turn=0, keep=('land', 'prop')); soil('#15161e', wet=.6)
    camera((-.18, -3.6, .50), (.36, 0, 1.22), lens=28, focus=(0, -.9, .8), f=5, roll=9)
    orb((3.4, 12, 5.0), 2.2, '#c8d4ff', 1.3, '#ffffff'); halo((3.4, 11.8, 5.0), 6, '#7a90ff', .35, 2)
    where, turn_, long_ = Vector((-.02, .50, 2.36)), (43, -6, 9), 3.1
    c = card_back(where, long_, turn_)
    R = Euler([math.radians(q) for q in turn_]).to_matrix(); w = c.dimensions.x
    a, b = (where + R @ Vector((sx * w * .5, -long_ * .5, 0)) for sx in (-1, 1))
    h = loose(place(hero('inkit', 'attack', .3, face=-68, size=1.47, glow=3, wear=.5, dark=.8), (-.22, -.32, 0), 'head'))
    h['root'].location.z = -.22; bpy.context.view_layer.update()
    for i, t in enumerate(((.7, -.9, .1), (.6, -.9, .15), (.5, -.8, .3), (.4, -.6, .6), (.2, -.4, 1), (0, -.2, 1))):
        n = f'tail{i + 1}'
        aim(h, n, f'tail{i + 2}' if i < 5 else 'brush1', joint(h, n) + Vector(t))
    lamp('SPOT', (3.2, 7, 5), '#c0ccff', 60, to=(.5, -.2, .4), size=.25, angle=40)  # the moon, through the gap
    key((-3.0, -2.2, 5.0), '#a8b8f0', 5, (0, .2, 2.2), 1.0)
    head = joint(h, 'head')
    lamp('SPOT', head + Vector((-1.5, -1.3, -.25)), '#ffe4d8', 1.7, to=head + Vector((-.16, -.1, .06)), size=.03, angle=14, blend=.9)
    ribbon([a.lerp(b, q) for q in np.linspace(-.12, 1.18, 40)], lambda u: .085 * math.sin(math.pi * u) ** .6 + .004, '#9ab0ff', '#ffffff', 6, 1.6, .0, .0)
    s = a.lerp(b, .93); rays(s, .7, '#a8baff', '#ffffff', 2.2, 3, 3, 1.6, 5); halo(s, .2, '#ffffff', 3, 2)
    mist(.005, '#8a90a8', hi=(20, 25, 5))


@art
def sign_arcade():
    """One More Life: the broken one is still on her knee when the new one steps out of her, block by block."""
    stage('arcade', sky=.10, dark=.35, keep=('land', 'prop')); soil('#14161e', wet=.6)
    camera((-.5, -3.5, .75), (.1, 0, 1.75), lens=28, focus=(.4, -.1, 2.1), f=4.5, roll=-7)
    a = loose(place(hero('joystrix', 'summon', .25, face=6, size=1.6, glow=.03), (-.72, -.45, 0))); a['root'].location.z = -.12; turn(a, 'neck', (1, 0, 0), -26); turn(a, 'head', (0, 0, 1), 22)
    fade_to(a, '#4a4e58', .9); dissolve(a, -.62, .25, '#35d0f2', 5, axis='X', sign=-1, scale=3.5)
    b = loose(place(hero('joystrix', 'attack', .8, face=14, size=2.05, glow=.9), (.52, .4, 0)))
    reach(b, 'upper.R', 'fore.R', 'hand.R', joint(b, 'upper.R') + Vector((-.50, -.5, .70)), (-1, 0, -.3))
    dissolve(b, .5, 1.9, '#35d0f2', 6, inside=.05)
    r = np.random.RandomState(4)
    spots = []
    for k in range(120):  # they fly from the old one into the new one
        q = r.uniform(0, 1)
        p = np.array((-.55, -.55, .9)) * (1 - q) + np.array((.6, .25, 1.0)) * q + r.normal(0, .16 + .18 * math.sin(math.pi * q), 3) + np.array((0, 0, .5 * math.sin(math.pi * q)))
        spots.append((np.round(p / .12) * .12, .066 * r.uniform(.6, 1.5)))
    boxes(spots[:78], solid('#17a0c4', .25, .2, '#35d0f2', 1.4), None); boxes(spots[78:100], solid('#2a2e38', .4, .3), None); boxes(spots[100:], solid('#ff2f8e', .3, .1, '#ff2f8e', 2.0), None)
    sweep([(-1.2, -.5, .5), (-.5, -.1, 1.3), (.3, .3, 1.2), (.9, .7, 2.2), (.8, .9, 3.6)], [.5, .8, 1.0, 1.1, .4], '#35d0f2', 2.2, '#f0fdff', 3)
    halo((.55, 1.2, 1.9), 2.4, '#35d0f2', .7, 1.8); rays((.55, 1.4, 1.7), 3.6, '#35d0f2', '#e8fcff', 1.2, 5, 2, 1.3, 3)
    lamp('SPOT', (1.8, 4.5, 5), '#c8f4ff', 36, to=(.4, .3, 1.9), size=.4, angle=40)
    lamp('POINT', (-.1, -.35, 1.0), '#35d0f2', 3.4, size=.4)
    key((-3.2, -2.6, 2.6), '#ffe0ec', 5, (-.7, -.2, 1.4), 1.2)
    key((1.6, -3.8, 3.0), '#ffffff', 5, (.5, .3, 2.6), 1.2)
    mist(.005, '#8a92a0', hi=(20, 25, 6))


@art
def sign_tech():
    """Core Salvage: he stands on the dead king of machines and holds up its heart; the light runs down his arm into the sword."""
    stage('tech', sky=.10, dark=.35, keep=('land', 'prop')); soil('#1a1c22', wet=.5)
    camera((.35, -4.0, .62), (.02, 0, 1.95), lens=28, focus=(-.1, -.2, 2.2), f=4.5, roll=5)
    t = hero('tyrannode', 'defend', .9, face=62, size=1.5, dark=.32, glow=.03, tilt=(0, 0))
    place(t, (.25, -.85, 0), 'head'); t['root'].location.z = -2.0; bpy.context.view_layer.update()
    h = loose(place(hero('kaizuro', 'attack', 1.4, face=6, size=1.32, glow=.5), (-.15, .25, 0))); h['root'].location.z = .62; bpy.context.view_layer.update()
    reach(h, 'upper.L', 'fore.L', 'hand.L', joint(h, 'upper.L') + Vector((.42, -.35, .85)), (1, 0, -.2))
    reach(h, 'upper.R', 'fore.R', 'hand.R', joint(h, 'upper.R') + Vector((-.55, -.35, -.35)), (-1, .3, 0))
    aim(h, 'hand.R', 'blade', joint(h, 'hand.R') + Vector((-.42, -.42, -.62)))
    core = joint(h, 'hand.L') + Vector((.06, -.10, .28))
    b0, b1 = joint(h, 'blade'), tip(h, 'blade')
    orb(core, .17, '#ff9a2a', 11, '#fff6d8')
    steel = solid('#2a2e36', .3, .9)
    for q in (0, 60, 120):
        R = Matrix.Rotation(math.radians(q), 3, 'Y') @ Matrix.Rotation(math.radians(70), 3, 'X')
        tube([core + R @ Vector((math.cos(a) * .25, math.sin(a) * .25, 0)) for a in np.linspace(0, TAU, 40)], .024, steel, 8)
    rays(core + Vector((0, .5, 0)), 2.6, '#ff8a20', '#fff4d0', 1.7, 6, 2.4, 1.6, 3); halo(core, .8, '#ffb050', 1.0, 2.2)
    arm = curve([core, joint(h, 'hand.L'), joint(h, 'fore.L') + Vector((0, -.12, 0)), joint(h, 'upper.L') + Vector((0, -.2, .05)), joint(h, 'neck') + Vector((0, -.34, -.25)), joint(h, 'upper.R') + Vector((0, -.22, .02)), joint(h, 'fore.R') + Vector((0, -.14, 0)), joint(h, 'hand.R') + Vector((0, -.08, 0)), b0], 80)
    ribbon(arm, .13, '#ff8a20', '#fff0c8', 3.4, 1.5, .0, .0)
    ribbon([b0, b1], .30, '#ff9a30', '#fff4d0', 4.2, 1.6, .0, .05)
    neck = joint(t, 'neck1')
    for k in range(5):
        g_ = Vector(rnd.normal(0, .14, 3))
        c = curve([core + Vector((.05, 0, -.2)), core + Vector((.35, -.1, -1.0)) + g_, core.lerp(neck, .7) + Vector((.45, -.35, -.2)) + g_, neck + g_], 50)
        c = c[:len(c) - (0, 14, 22, 0, 18)[k]]
        tube(c, .034 - .003 * k, solid('#101216', .4, .3), 8)
        if k in (1, 2, 4):
            halo(c[-1], .16, '#ffb050', 2, 2)
    lamp('POINT', core + Vector((-.15, -.35, -.1)), '#ff9a40', 5, size=.25)
    e = joint(t, 'head')
    lamp('SPOT', (-3, 5, 6.0), '#9ac0ff', 30, to=(-.1, .2, 2.0), size=.4, angle=44)
    key((-3.2, -3.4, 2.6), '#a8c0f0', .8, (-.2, 0, 2.2), 1.4)
    key((3.4, .8, 1.8), '#5ab8ff', 6, (.3, -.8, .5), 1.0)
    sparks(30, (-2.5, -1, .3), (3, 3, 4), '#ffb050', .011, 9, 5, (.3, 0, -.8), .4, 4)
    mist(.006, '#8a90a8', hi=(20, 25, 6))


@art
def sign_sports():
    """Call the Champion: the fox leaves into the dark, slaps the glove, and the champion comes into the light."""
    stage('sports', sky=.16, dark=.4, keep=('land', 'prop')); soil('#231d1c', wet=.3)
    camera((-.74, -4.0, .55), (-.24, 0, 2.05), lens=29, focus=(.5, -.4, 2.4), f=4.5, roll=8)
    u = loose(place(hero('uppercroc', 'summon', 1.6, face=-36, size=1.55, glow=.4), (.86, .45, 0)))
    turn(u, 'head', (math.cos(math.radians(36)), -math.sin(math.radians(36)), 0), 30)
    k = loose(place(hero('kitsune', 'idle', .5, face=-62, size=1.55, dark=.22, glow=.1), (-.98, -.62, 0))); k['root'].location.z = -.35; bpy.context.view_layer.update()
    for n in range(3):
        turn(k, f'tail{n}_1', (0, 0, 1), 95)
    hit = at_view(.335, .37, 3.0)
    reach(u, 'arm1.R', 'arm2.R', 'hand.R', hit + Vector((.36, .22, .0)), (0, 0, -1))
    reach(k, 'arm1.L', 'arm2.L', 'hand.L', hit + Vector((-.10, .05, -.16)), (1, .3, -1))
    rays(hit + Vector((0, .5, 0)), 2.8, '#7aa8ff', '#ffffff', 1.5, 5, 2.4, 1.5, 2)
    halo(hit + Vector((-.05, -.35, .05)), .36, '#f0f6ff', 1.6, 2.2); rays(hit + Vector((-.05, -.35, .05)), .9, '#a8c8ff', '#ffffff', 3, 4, 3, 1.3, 7)
    lamp('POINT', hit + Vector((-.05, -.45, .15)), '#dce8ff', 1.3, size=.3)
    for x, y in ((.62, .055), (.88, .10)):  # the floodlights
        c0 = at_view(x, y, 15)
        for i in range(5):
            for j in range(3):
                orb(c0 + Vector((i * .36, 0, j * .36)), .14, '#f0f6ff', 5)
        halo(c0 + Vector((.7, 0, .36)), 2.4, '#c8dcff', .4, 2)
    lamp('SPOT', (2.8, 4.5, 6), '#fff0dc', 34, to=(.9, .4, 2.4), size=.4, angle=40)
    lamp('SPOT', (-4, 4, 4), '#5a7cff', 26, to=(-1, -.5, 1.5), size=.4, angle=40)
    key((1.4, -4.2, 3.4), '#fff4e4', 2.6, (.9, .4, 2.8), 1.2)
    key((-3.4, -3, 1.6), '#7a8cff', 2.2, (-1, -.5, 1.5), 1.2)
    mist(.006, '#a09aa0', hi=(20, 25, 7))


@art
def sign_myth():
    """The Seals of Dawn: his wings are the wall, the arrows break on them, and over them the fifth seal catches light."""
    stage('myth', sky=.08, dark=.28, keep=('land', 'prop')); soil('#26221e')
    camera((0, -4.3, 1.0), (0, 0, 3.55), lens=28, focus=(0, -.3, 2.6), f=5)
    a = loose(place(hero('anubrax', 'attack', 1.6, face=0, size=1.52, glow=.1, wear=.5, dark=.5), (0, .1, 0)))
    for n in [b.name for b in a['rig'].pose.bones if any(k in b.name for k in ('staff', 'pan', 'beam', 'scale'))]:
        a['rig'].pose.bones[n].scale = (.0001,) * 3
    bpy.context.view_layer.update()
    turn(a, 'head', (1, 0, 0), 24)
    for sx, sd in ((-1, 'R'), (1, 'L')):  # both palms against what comes
        reach(a, 'arm1.' + sd, 'arm2.' + sd, 'hand.' + sd, joint(a, 'arm1.' + sd) + Vector((sx * .62, -.75, -.28)), (sx, .2, -1))
    stone = solid('#40382f', .8)
    for sx in (-1, 1):  # the gate
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.62, depth=9, location=(sx * 3.2, 2.2, 3)); bpy.context.object.data.materials.append(stone); bpy.ops.object.shade_smooth()
    halo((0, 3.4, 2.9), 4.2, '#ffa848', 1.0, 1.5); rays((0, 3.2, 3.0), 6.5, '#ffb040', '#fff4d8', 1.0, 4, 2, 1.2, 5)
    eye = bpy.context.scene.camera.location
    P = [at_view(x, y, 4.6) for x, y in ((.17, .335), (.29, .165), (.5, .095), (.71, .165), (.83, .335))]
    for i, p in enumerate(P):
        seal(p, .70, eye, .75 if i < 4 else .04, .2 * i)
        if i < 4:
            halo(p + Vector((0, .15, 0)), .95, '#ffb040', .9, 2)
    arc = curve([p + Vector((0, .1, 0)) for p in P], 60)
    ribbon(arc, .16, '#ffa030', '#fff4d0', 3.0, 1.5, .1, .12, .2)
    s = P[4] + Vector((-.20, -.14, .20)); orb(s, .035, '#ffe0a0', 14); rays(s, .7, '#ffc060', '#ffffff', 3, 4, 2.6, 1.5, 3)
    g = np.random.RandomState(12)
    spots = []
    for sx in (-1, 1):
        for k, (x, z) in enumerate(((1.25, 2.35), (1.75, 3.0), (1.95, 2.3))):
            t = Vector((sx * x, -.45, z)); d = Vector((sx * g.uniform(-.45, -.1), 1, g.uniform(.25, .6))).normalized()
            q = t + Vector((-sx * .1, -.12, 0))
            rays(q, .42, '#ffc060', '#ffffff', 1.4, 4, 2.6, 1.4, k + sx)
            spots.append((t - d * .35, d + Vector(g.normal(0, .12, 3)), .8))
            for _ in range(6):  # what is left of them
                v = Vector(g.normal(0, 1, 3)) + Vector((0, -1.2, .3)); v.normalize(); c = t + v * g.uniform(.15, .75)
                tube([c, c + Vector(g.normal(0, .10, 3))], .016, solid('#6a4c30', .6), 6)
            stones(3, t, .5, .035, '#c0c4cc', k + 7)
    spots += [(at_view(.17, .70, 2.6), Vector((-.1, 1, .45)), 1.1), (at_view(.86, .74, 2.6), Vector((-.1, 1, .5)), 1.1)]
    arrows(spots, 1.7, '#3a2c24', '#c8d0dc', '#5a2420')
    lamp('SPOT', (0, 5, 6), '#ffd890', 32, to=(0, .1, 2.6), size=.6, angle=60)
    key((-2.2, -4.0, 3.6), '#ffe9cc', 6, (0, 0, 3.5), .8)
    key((3.4, -3.4, 1.6), '#8aa0ff', 3.0, (0, 0, 2.2), 1.4)
    key((0, -1.8, 5.2), '#ffc060', 2.4, (0, -.1, 3), 1.0)
    mist(.004, '#a09a90', hi=(20, 25, 7))


@art
def sign_candy():
    """Melting Crown: she pours, and the crown and the sword of the dawn bend like wax."""
    stage('candy', sky=.12, dark=.35, keep=('land', 'prop')); soil('#221a20', wet=.4)
    camera((-.55, -4.1, .95), (.12, 0, 1.95), lens=30, focus=(-.2, -.4, 2.0), f=4.5, roll=7)
    s = place(hero('solhart', 'defend', .9, face=26, size=1.2, glow=.1, wear=.4), (-.25, -.2, 0))
    r = {'sword': (joint(s, 'hand.R'), 1.1), 'plume': (joint(s, 'head') + Vector((0, 0, .25)), 1.6)}
    for sd in 'LR':
        for n in ('wing1', 'wing2', 'vane1', 'tip1', 'vane2', 'tip2', 'vane3', 'tip3', 'vane4', 'tip4'):
            if n + '.' + sd in s['rig'].pose.bones:
                r[n + '.' + sd] = (joint(s, 'wing1.' + sd), .8)
    loose(s); turn(s, 'neck', (1, 0, 0), -14); turn(s, 'chest', (0, 1, 0), -7)
    frozen(s, droop(r))
    c = loose(place(hero('soufflara', 'attack', 1.4, face=-26, size=1.75, glow=.1, dark=.6), (1.35, 1.9, 0)))
    head = joint(s, 'head') + Vector((0, 0, .42))
    reach(c, 'upper.R', 'fore.R', 'hand.R', joint(c, 'upper.R') + Vector((-.25, -.95, .45)), (-1, 0, -.5))
    point(c, 'hand.R', head + Vector((.18, .1, 1.5)) - joint(c, 'hand.R'))
    e = tip(c, 'hand.R')
    syrup = solid('#a83c02', .06, 0, '#ff7a10', .5)
    next(n for n in syrup.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Coat Weight'].default_value = 1
    mid = e.lerp(head, .5); mid.x, mid.y = head.x * .8 + e.x * .2, head.y * .8 + e.y * .2
    p = curve([e + (joint(c, 'hand.R') - e) * .16, e, mid, head + Vector((0, 0, .1)), head + Vector((0, 0, -.05))], 60)
    tube(p, [.10 + .04 * math.sin(9 * u) ** 2 * u + .24 * max(0, (u - .82) / .18) ** 2 for u in np.linspace(0, 1, len(p))], syrup, 24)
    g = np.random.RandomState(6)
    gold = solid('#e09a20', .26, 1, '#ff9a20', .12)
    cr = head + Vector((0, 0, -.10))
    tube([cr + Vector((math.cos(a) * .40, math.sin(a) * .40, .03 * math.sin(3 * a))) for a in np.linspace(0, TAU, 60)], .055, gold, 12)
    ray = {0: (.30, 0), 1: (.10, .62), 2: (.06, .34), 3: (.34, 0), 4: (.08, .78), 5: (.05, .22), 6: (.24, 0), 7: (.09, .50), 8: (.05, .90)}
    for k, (up, down) in ray.items():  # no two rays alike: some still stand and lean, the others hang as thick drops
        a = TAU * k / 9 + .15; out = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-out.y, out.x, 0))
        if down:
            q = curve([cr + out * (.38 + b) + side * .05 * math.sin(k * 3 + z * 6) + Vector((0, 0, z)) for b, z in ((0, .02), (.07, up), (.12, -.05), (.12, -down * .6), (.13, -down))], 30)
            tube(q, [.085 - .035 * math.sin(math.pi * min(1, u * 1.15)) + .055 * math.exp(-((u - .93) / .07) ** 2) for u in np.linspace(0, .985, len(q))] , gold, 14)
            orb(Vector(q[-1]), .088, '#d8921c', 0); bpy.context.object.data.materials.clear(); bpy.context.object.data.materials.append(gold)
        else:
            q = curve([cr + out * (.39 + b) + side * c_ + Vector((0, 0, z)) for b, c_, z in ((0, 0, 0), (.03, .02, up * .55), (.10, .09, up * .95), (.20, .19, up * .98))], 24)
            tube(q, [.10 * (1 - u) ** .7 + .006 for u in np.linspace(0, 1, len(q))], gold, 14)
    for x, y, z, r_ in ((.62, -.35, -.95, .075), (-.60, -.42, -1.25, .06), (.52, -.5, -1.65, .05)):  # already falling
        p_ = cr + Vector((x, y, z)); tube([p_ + Vector((0, 0, t_ * r_)) for t_ in (-1, -.8, -.3, .3, 1.0, 1.9, 2.8)], [.01 * r_, .62 * r_, r_, .92 * r_, .5 * r_, .2 * r_, .01 * r_], gold, 14)
    for k in range(9):  # what runs down from the head
        a = TAU * k / 9 + g.uniform(-.2, .2); L = g.uniform(.25, .7)
        if -2.2 < a - TAU < -.5 or 4.0 < a < 5.6:
            continue
        q = [head + Vector((math.cos(a) * w, math.sin(a) * w, z)) for w, z in ((.05, .08), (.24, .0), (.33, -.18), (.36, -.18 - L * .5), (.37, -.18 - L))]
        q = curve(q, 30); tube(q, [.075 - .03 * u + .035 * max(0, (u - .8) / .2) * (1 if u < .97 else .4) for u in np.linspace(0, 1, len(q))], syrup, 12)
    halo(Vector(mid) + Vector((0, .3, 0)), 1.2, '#ff9a40', .5, 2)
    lamp('SPOT', (3, 6, 7.5), '#ffe0ec', 24, to=(0, 0, 1.8), size=.4, angle=44)
    lamp('POINT', head + Vector((.55, -.75, .7)), '#ff9a30', 2.4, size=.4)
    key((-3.6, -3.2, 3.0), '#d8d4ff', 4, (-.4, 0, 1.8), 1.6)
    key((3.0, -3.0, 3.6), '#ffe0c8', 2.8, (1.0, 1.4, 3.0), 1.4)
    sparks(40, (-1.5, -1, 1), (2, 1, 4), '#ffb050', .016, 4, 1.3, (0, 0, -1), .3, 4)
    mist(.005, '#a098a0', hi=(20, 25, 7))
    mirrored()


@art
def sign_clockwork():
    """The Stopped Hour: the circle in the floor is a clock; she rams its great hand in like a bolt, and what was coming stays half unborn."""
    stage(None, sky=.10); backdrop('#0e0c10', '#1a1620')
    soil('#241e1c', -.06)
    camera((.05, -4.2, 5.0), (-.12, .15, .75), lens=33, focus=(-.3, -.3, 1.8), f=5, roll=-9)
    dial = Vector((.35, .75, 0))
    at = lambda a, q, z=.03: dial + Vector((math.sin(a) * q, math.cos(a) * q, z))
    brass, ivory, dark_, glow = solid('#a8683a', .28, .95), solid('#3a322c', .45, .3), solid('#e0b070', .3, .8), shine('#b48cff', 7)
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=2.45, depth=.06, location=dial); bpy.context.object.data.materials.append(ivory)
    for q, w_, m in ((2.5, .13, brass), (1.62, .03, brass), (2.12, .022, glow), (2.33, .018, glow)):
        tube([at(a, q) for a in np.linspace(0, TAU, 120)], w_, m, 14)
    for k in range(60):
        a = TAU * k / 60
        tube([at(a, 2.06 if k % 5 else 1.70), at(a, 2.10 if k % 5 else 2.08)], .014 if k % 5 else .05, dark_ if k % 5 else glow, 8)
    lamp('POINT', dial + Vector((.2, .2, .35)), '#a878ff', 4, size=.5)
    root = dial + Vector((-.15, -.55, 0)); top = root + Vector((-.42, -.55, 2.75))
    eye = bpy.context.scene.camera.location
    steel = solid('#d8a050', .25, .9, '#ffb050', .05)
    plate([(-.02, .003), (.04, .09), (.11, .22), (.18, .31), (.25, .20), (.29, .08), (.38, .07), (.84, .075), (.88, .14), (.92, .075), (.96, .13), (1.0, .06), (1.06, .003)], root, top, eye, .05, steel)
    rays(root + Vector((0, -.05, .12)), 1.3, '#b48cff', '#ffffff', 2.0, 4, 2.4, 1.4, 4); halo(root + Vector((0, -.1, .1)), .5, '#e8d8ff', 2.0, 2)
    lamp('POINT', root + Vector((-.1, -.35, .4)), '#c8a0ff', 3, size=.3)
    g = np.random.RandomState(9)
    for k in range(6):  # the dial breaks in broad, uneven cracks
        a = TAU * k / 6 + g.uniform(-.25, .25); p_ = [root + Vector((0, 0, .045))]
        for _ in range(5):
            a += g.uniform(-.45, .45); p_.append(p_[-1] + Vector((math.cos(a), math.sin(a), 0)) * g.uniform(.14, .32))
        for w_, c_, z_ in ((.20, '#120e18', 0), (.09, '#b48cff', .006)):
            ribbon([Vector(q) + Vector((0, 0, z_)) for q in p_], lambda u: w_ * (1 - u) ** .7 * (1 + .5 * math.sin(17 * u + k)), c_, c_ if z_ == 0 else '#ffffff', .02 if z_ == 0 else 4, .4, .0, .0, flat=(0, 0, 1), add=z_ > 0)
    h = loose(place(hero('gyrelle', 'attack', .8, face=22, size=1.42, glow=.1, wear=.4, dark=.95), (-1.12, .05, 0)))
    for n in ('ring0', 'ring1', 'ring2', 'pl0', 'pl1', 'pl2', 'sun'):
        h['rig'].pose.bones[n].scale = (.0001,) * 3
    reach(h, 'upper.R', 'fore.R', 'hand.R', root.lerp(top, .80) + Vector((0, -.08, 0)), (-1, -.3, -.2))
    reach(h, 'upper.L', 'fore.L', 'hand.L', root.lerp(top, .56) + Vector((0, -.08, 0)), (0, -1, -.2))
    f = place(hero('frostvane', 'attack', .4, face=-80, size=1.45, glow=.2), (1.85, .95, 0)); f['root'].location.z = -1.25; bpy.context.view_layer.update()
    loose(f)
    for n in range(5):
        f['rig'].pose.bones[f'crest{n}'].scale = (.45,) * 3
    near = min('LR', key=lambda q: joint(f, 'arm2.' + q).y)  # the wing on our side has not come through yet
    f['rig'].pose.bones['arm1.' + near].scale = (.02,) * 3; bpy.context.view_layer.update()
    turn(f, 'arm1.' + 'RL'['RL'.index(near) - 1], (0, 0, 1), -62)  # the free wing swept back, clear of the head
    turn(f, 'head', (0, 1, 0), 8); turn(f, 'jaw', (0, 1, 0), -40)
    dissolve(f, -.1, .9, '#a890ff', 4, inside=.05)
    key((-4.2, 1.6, 4.2), '#a890ff', 16, (-1.1, 0, 2.2), 1.2)
    lamp('SPOT', (3.5, 4, 6), '#ffe0c0', 34, to=(0, .4, 1.2), size=.4, angle=50)
    key((-2.0, -4.4, 4.6), '#ffe0c8', 2.6, (-1.0, -.4, 2.2), 1.2)
    key((3.6, -2.4, 3.2), '#a8b8ff', 5, (1.0, .9, 1.4), 1.2)
    stones(16, root, 1.0, .06, '#6a5a50', 3, 1.0)
