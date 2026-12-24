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
    sk = solid('#3a1512', .38, .15)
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
    mesh(Vb, Fb, solid('#120504', .8), name='hide')


@art
def sign_dragon():
    """Call of the Elder Wyrm: she lifts the lance, and what she took for the mountain opens an eye."""
    stage(None, sky=.25); backdrop('#2a0805', '#0c0304')
    camera((-1.1, -7.6, 1.0), (.15, 6, 3.55), lens=36, focus=(-.5, 0, 2), f=3.4, roll=-4)
    dragon_eye((.95, 6.0, 4.75), A=4.4, B=2.5)
    d = hero('dravenna', 'attack', .6, face=24, size=1.0); place(d, (-.95, -.2, 0)); d['root'].location.z = -.78
    stones(0, 0, 0, color='#3a2420', seed=4, flat=.7, spots=[(-.9, 0, -.62, .85), (-2.6, .8, -1.4, 1.5), (.9, .7, -1.4, 1.35), (2.9, 1.6, -1.5, 1.7), (.2, -1.4, -1.6, .9), (-4.6, 2.5, -.9, 1.7), (4.9, 3, -.6, 1.6)])
    key((-.6, 1.6, 5.2), '#ff9a40', 9, (-.9, 0, 2.2), 1)
    key((1.8, 1.8, 2.0), '#ff7a2a', 7, (-.9, 0, 1.6), 1)
    key((-7, 0, 9), '#ff6a34', 26, (.5, 5.5, 5), 3)
    key((7.5, 1, 0), '#ff7a30', 14, (1.5, 5.5, 3.5), 3)
    key((-3.4, -4.4, 2.8), '#b4c6ff', 11, (-.9, 0, 1.8), 1.4)
    key((1.2, -4.6, 3.0), '#ffe0c0', 7, (-.9, 0, 2.0), 1.2)
    smoke((-4, 3.5, .3), 9, 3.6, '#1a0605', '#6a1c0c', .8, .8, 1.0); smoke((4.5, 3.2, .1), 9, 3.4, '#1a0605', '#7a240e', .8, .8, 4.0)
    sparks(100, (-5, -2, -1), (5, 5, 8), '#ff8a30', .011, 9, 3, (.25, 0, 1), .3, 4)


@art
def sign_garden():
    """Crimson Harvest: one turn on the heel, two blades, and every flower round her lets go of its petals."""
    stage('garden', sky=.5, dark=.45)
    c = camera((-.9, -4.9, .8), (.0, 0, 1.62), lens=33, focus=(0, -.3, 1.9), f=2.8, roll=9)
    h = loose(place(hero('mantissa', 'attack', .8, face=-20, size=1.32, tilt=(-4, 5)), (0, .1, 0)))
    g = np.random.RandomState(3)
    head, eye = joint(h, 'head'), c.location
    hoop = lambda a: Vector((math.cos(a) * 2.1, .1 + math.sin(a) * 1.8, 1.55 + 1.35 * math.sin(a + .75)))
    v, spots = (head - eye).normalized(), []
    for k in range(560):
        a = g.uniform(0, TAU)
        p = hoop(a) + Vector(g.normal(0, .15, 3)) * (1.9 if k % 4 == 0 else .8)
        q = p - eye
        off = (q - v * q.dot(v)).length / q.dot(v) * (head - eye).length
        if q.length > 1.9 and (off > .8 or p.y > .3):
            spots.append((p, hoop(a + .1) - hoop(a) + Vector(g.normal(0, .06, 3)), g.uniform(.5, 1.3)))
    petals(spots, .19, '#b3081f', '#ff1030', 2, .16)
    ring = [hoop(a) for a in np.linspace(-1.6, 4.5, 110)]
    ribbon(ring, 1.0, '#ff1030', '#ff9a9a', 1.3, 1.3, .6, .05, .9)
    ribbon(ring, .14, '#ff3048', '#fff0e8', 5, 1.2, 1.2, .03, .3)
    lamp('POINT', (.3, 1.9, 1.4), '#ff2a40', 5, size=.8)
    lamp('SPOT', (1.8, 4.5, 6), '#fff0d8', 34, to=(0, 0, 1.6), size=.3, angle=40)
    key((-3.4, -3.2, 3.2), '#eaffdf', 7.0, (0, 0, 1.8), 1.6)
    key((3.4, -2.4, .8), '#ff5a6a', 3, (0, 0, 1.5), 1.4)
    mist(.008, '#d8ffc8', hi=(20, 25, 8))


@art
def sign_dino():
    """Primal Fury: the first blow still glows in the air when the second is on its way."""
    stage('dino', sky=.22, dark=.45)
    camera((.35, -4.4, 1.0), (.0, 0, 2.0), lens=26, focus=(-.3, -1.6, 2.1), f=3.0, roll=-8)
    h = place(hero('spinarok', 'attack', 1.0, face=-20, size=1.5), (.55, 1.5, 0))
    old = lambda u: .55 * math.sin(math.pi * min(1, u * .94 + .04)) ** .7
    for i, k in enumerate((-1, 0, 1)):  # the first blow, behind him, going out
        c = curve([at_view(.98 + k * .10, .04 + k * .10, 9.5), at_view(.55 + k * .13, .30 + k * .10, 9), at_view(.0 + k * .13, .78 + k * .1, 9.5)], 50)
        ribbon(c, old, '#c02a06', '#ff9a3a', 2.4, 1.4, .1, .3, .9, side=-1, seed=i)
    for i, k in enumerate((-1, 0, 1)):  # the second, from his claws towards us
        c = curve([at_view(-.03 + k * .03, .42 + k * .085, 4.0), at_view(.38, .73 + k * .085, 2.5), at_view(.97 - k * .03, .84 + k * .075, 2.3)], 50)
        ribbon(c, lambda u: .17 * math.sin(math.pi * min(1, u * .92 + .06)) ** .8, '#ff4a08', '#fff6d8', 7, 1.5, .7, .1, .3, side=1, seed=i + 5)
    lamp('SPOT', (3, 6, 7), '#ffb060', 40, to=(0, .4, 1.8), size=.4, angle=44)
    key((-3.6, -4, 3.6), '#a8c0ff', 6, (0, -.6, 1.9), 1.8)
    key((2.6, -3.6, .4), '#ff7a30', 7, (0, -.6, 1.7), 1.4)
    stones(26, (-.3, -.3, .3), 2.8, .13, '#7a4a2a', 5, 1.0)
    sparks(90, (-4, -1, 0), (4, 5, 5), '#ffa040', .010, 9, 4, (.6, -.3, .5), .3, 4)
    mist(.012, '#ffb880', hi=(30, 40, 8))


@art
def sign_undead():
    """Grave Dominion: the king without a grave lifts his sword, and the strongest of the fallen tears itself out of the ground."""
    stage('undead', sky=.28, dark=.5)
    camera((.9, -4.6, .5), (.12, .6, 2.2), lens=27, focus=(-.9, 0, 2.2), f=3.0, roll=-7)
    h = loose(place(hero('hollowmere', 'attack', 1.4, face=24, size=1.2), (-.95, .05, 0)))
    reach(h, 'upper.R', 'fore.R', 'hand.R', joint(h, 'upper.R') + Vector((-.45, -.35, .9)), (-1, 0, 0))
    aim(h, 'hand.R', 'fire', joint(h, 'hand.R') + Vector((.0, -.05, 1)))
    m = place(hero('mammorth', 'idle', 1.0, face=-16, size=1.6), (1.45, 3.4, 0), 'skull'); m['root'].location.z = -.75
    dissolve(m, .2, 1.9, '#4dffb4', 3, inside=.35)
    lamp('SPOT', (1.5, 8, 9), '#7dffd0', 40, to=(.4, 3, 2), size=.4, angle=60)
    key((3.5, 0, .3), '#3dffa8', 9, (1.5, 3.6, 2.2), 1.5)
    key((-4, -3, 2.0), '#a8d8ff', 6, (-.8, 0, 2), 1.8)
    key((2.6, -3.8, 3.6), '#ffe0c0', 10, (-.9, 0, 2.2), 1.2)
    stones(26, (1.7, 2.6, 0), 2.3, .24, '#3a4a44', 6, .9)
    rays((1.7, 6.5, .8), 7, '#35f0a4', '#d8fff0', .9, 5, 2, 1.2, 2)
    for k in range(6):
        flame((.3 + k * .5, 2.4 + (k % 3) * .3, 0), rnd.uniform(.4, .9), .2, '#2fe39b', '#b8ffe0', 2.0, 8, k + 3)
    sparks(100, (-4, -1, 0), (4, 6, 6), '#6affc4', .010, 9, 3, (0, 0, 1), .3, 5)
    mist(.010, '#9affd8', hi=(20, 25, 5))


@art
def sign_magician():
    """Falling Constellation: he pulls the staff down, and the signs of the sky come loose like beads from a torn string."""
    stage('magician', sky=.42, dark=.5, turn=20)
    camera((-.9, -5.0, .55), (.25, 0, 2.15), lens=27, focus=(.5, -.2, 2.3), f=2.6, roll=8)
    h = loose(place(hero('vesper', 'attack', 1.1, face=-12, size=1.45), (.95, .2, 0)))
    reach(h, 'arm1.R', 'arm2.R', 'hand.R', joint(h, 'arm1.R') + Vector((-.65, -.45, .35)), (0, 0, -1))
    aim(h, 'hand.R', 'orb', joint(h, 'hand.R') + Vector((-.75, -.5, .75)))
    eye = bpy.context.scene.camera.location
    path = curve([at_view(1.05, -.12, 16), at_view(.62, .05, 11), at_view(.24, .24, 6.5), at_view(.15, .58, 3.3), at_view(.24, .80, 2.4)], 80)
    ribbon(path, lambda u: .9 - .55 * u, '#7a35ff', '#e8c8ff', .7, 1.6, .2, .1, .8)
    ribbon(path, lambda u: .08 - .03 * u, '#c890ff', '#ffffff', 4, 1.2, .1, .1)
    for i, (x, y, d, r) in enumerate(((.205, .665, 3.0, .50), (.115, .395, 4.7, .42), (.31, .215, 6.6, .42), (.52, .10, 9.0, .45), (.70, .045, 11.5, .48), (.86, -.0, 14, .5))):
        p = at_view(x, y, d)
        rune(p, r, eye + Vector((.9 * (-1) ** i, 0, .8)), (2, 0, 4, 1, 3, 5)[i], roll=(.2, -.35, .3, -.2, .4, 0)[i])
        up = (at_view(min(1, x + .30), y - .30, d + 3) - p).normalized()
        for k in range(4):
            a = Vector(rnd.normal(0, .2, 3)) * r * 2
            ribbon([p + up * r * 5.5 + a * 2, p + up * r * 2.5 + a, p], r * (1.7 - .4 * k), '#8a3cff' if k % 2 else '#ff5ad0', '#f0d8ff', 1.0, 1.8, 1.1, .02, .6, seed=i + k)
        halo(p, r * 2.2, '#9a4cff', .5, 2)
    lamp('SPOT', (3.5, 5, 6.5), '#c8a0ff', 60, to=(.8, .3, 1.8), size=.4, angle=40)
    lamp('POINT', at_view(.22, .60, 3.2), '#b060ff', 4, size=.5)
    key((-1.6, -4.4, 3.4), '#f4eeff', 7, (.9, .2, 2.4), 1.4)
    key((3.8, -2.6, 1.4), '#ff8ac8', 9, (.8, .3, 1.8), 1.4)
    sparks(60, (-5, 0, 0), (5, 9, 8), '#d8a8ff', .011, 9, 5, (.7, .4, .7), .15, 5)
    mist(.004, '#c0a0ff', hi=(20, 25, 7))


@art
def sign_fish():
    """Drowning Current: the leviathan is the whirlpool, and of the colossus only horns and hammer are left."""
    stage('fish', sky=.30, dark=.4, keep=('land', 'prop'))
    camera((.7, -6.0, 4.0), (.05, .9, 1.35), lens=28, focus=(0, -.4, .8), f=3.6, roll=-9)
    whirl((0, 0, .8), 12, 2.6, '#0b3f94')
    hero('maelstra', 'attack', 1.0, at=(-.5, 2.6, -.35), face=-2, size=1.95)
    g = loose(hero('gorrath', 'idle', .3, at=(.45, -1.0, -3.05), face=10, size=1.05, tilt=(-24, 14)))
    q = joint(g, 'head')
    reach(g, 'arm1.R', 'arm2.R', 'hand.R', q + Vector((-.9, -.2, .75)), (-1, 0, -.4))
    aim(g, 'hand.R', 'maul', joint(g, 'hand.R') + Vector((-.5, -.2, 1)))
    reach(g, 'arm1.L', 'arm2.L', 'hand.L', q + Vector((1.2, -.2, .35)), (1, 0, -.4))
    lamp('SPOT', (-2, 8, 9), '#a8e8ff', 70, to=(0, 1, 1.5), size=.4, angle=50)
    key((-5, -4, 5), '#d4f0ff', 12, (0, .8, 1.6), 2)
    key((4.5, -4, 3), '#ffd0a0', 9, (.3, -.5, .8), 1.6)
    lamp('POINT', (0, .2, .1), '#2fe6e0', 7, size=.6)
    for k in range(7):  # water thrown up along the turn
        a0 = k * .9
        c = [(math.cos(a0 + s * 1.5) * (1.7 + .9 * s + .1 * k), math.sin(a0 + s * 1.5) * (1.6 + .8 * s) + .1, .3 + .9 * math.sin(s * 2.6) * (.5 + .1 * k)) for s in np.linspace(0, 1, 30)]
        ribbon(c, lambda u: .3 * math.sin(math.pi * u) ** .7, '#7fd8ff', '#ffffff', 1.0, 1.1, .3, .3, 1, add=False, cover=.8, seed=k)
    sparks(150, (-3, -2.5, .3), (3, 3, 3.5), '#dff8ff', .014, 2.2, 1.6, (.6, .2, .6), .6, 4, near=2.6)
    mist(.008, '#b0e0ff', hi=(20, 25, 7))


@art
def sign_shadow():
    """Unseen Blade: the paper cat slips under a card; the tail and one eye are still to be seen, then nothing."""
    stage('shadow', sky=.26, dark=.32, turn=0)
    camera((-.8, -4.3, 1.15), (.1, 0, 1.22), lens=30, focus=(0, -1.2, .7), f=2.8, roll=9)
    orb((2.7, 12, 5.0), 2.3, '#c8d4ff', 1.5, '#ffffff'); halo((2.7, 11.8, 5.0), 7, '#6a80ff', .5, 2)
    card_back((-.05, .3, 1.52), 3.3, (37, -7, 10))
    h = loose(place(hero('inkit', 'attack', .3, face=-28, size=.98), (-.12, -.92, 0), 'head'))
    h['root'].location.z = -.16; bpy.context.view_layer.update()
    for i, t in enumerate(((1.0, -.2, .1), (1.0, -.1, .3), (.9, 0, .8), (.3, 0, 1), (-.1, 0, 1), (-.4, 0, 1))):
        n = f'tail{i + 1}'
        aim(h, n, f'tail{i + 2}' if i < 5 else 'brush1', joint(h, n) + Vector(t))
    lamp('SPOT', (3.5, 8, 7), '#b0c0ff', 70, to=(0, 0, .8), size=.3, angle=40)
    key((-3.2, -2.6, 5.5), '#c8d4ff', 7, (0, 0, 1.9), 1.2)
    lamp('SPOT', (-1.9, -3.6, .25), '#ffb090', 1.1, to=(-.3, -1.0, .42), size=.05, angle=16, blend=.9)
    for k in range(7):  # ink runs together under the card
        c = curve([(3.0, 1.2 - .2 * k, .2 + .12 * k), (1.5, .1 - .16 * k, .08 + .08 * k), (0, -.9 - .1 * k, .06 + .05 * k), (-1.9, -1.1 - .1 * k, .1 + .06 * k)], 40)
        ribbon(c, .26, '#06051a', '#1a1660', .5, 1.2, .3, .5, .9, add=False, cover=.95, seed=k)
    ribbon(curve([at_view(1.0, .60, 4.6), at_view(.62, .72, 3.6), at_view(.10, .70, 3.3)], 40), lambda u: .15 * math.sin(math.pi * u) ** .8, '#5a70ff', '#ffffff', 3, 1.6, .4, .3, .2, side=1)
    mist(.010, '#a0b0ff', hi=(20, 25, 5))


@art
def sign_arcade():
    """One More Life: the broken one is still on her knee when the new one steps out of her, block by block."""
    stage('arcade', sky=.32, dark=.45)
    camera((-.6, -4.0, .5), (.1, 0, 1.5), lens=29, focus=(.3, -.3, 1.6), f=2.8, roll=-7)
    a = place(hero('joystrix', 'summon', .25, face=-24, size=1.5), (-.85, -.35, 0))
    fade_to(a, '#26303c', .85)
    b = loose(place(hero('joystrix', 'idle', 1.0, face=16, size=1.7), (.5, .45, 0)))
    reach(b, 'upper.R', 'fore.R', 'hand.R', joint(b, 'upper.R') + Vector((-.42, -.4, .62)), (-1, 0, -.3))
    dissolve(b, .0, 1.1, '#35d0f2', 5, inside=.12)
    r = np.random.RandomState(4)
    spots = []
    for k in range(130):
        q = r.uniform(0, 1) ** .8
        p = np.array((.55 + 1.5 * q * r.uniform(.2, 1), .5 + r.normal(0, .35), .1 + r.uniform(0, 1.5) * (1 - .4 * q)))
        spots.append((np.round(p / .11) * .11, .05 * r.uniform(.6, 1.5) * (1 if q > .3 else .8)))
    boxes(spots[:90], solid('#1590b0', .25, .3, '#35d0f2', .7), None); boxes(spots[90:], solid('#ff2f8e', .3, .1, '#ff2f8e', 1.6), None)
    rays((.5, 1.4, 1.5), 3.6, '#35d0f2', '#e8fcff', .9, 5, 2, 1.3, 3)
    lamp('SPOT', (1.5, 5, 6), '#8ae8ff', 34, to=(.2, 0, 1.4), size=.4, angle=40)
    lamp('POINT', (.1, -.3, .5), '#35d0f2', 1.6, size=.5)
    key((-3.4, -3.2, 2.8), '#ffd0ea', 5, (0, 0, 1.4), 1.4)
    key((3.0, -3.4, 2.6), '#f0faff', 8, (.4, 0, 1.8), 1.4)
    mist(.009, '#90dcff', hi=(20, 25, 6))


@art
def sign_tech():
    """Core Salvage: he presses the heart of the fallen machine into his own chest, and behind him the last lamp goes out."""
    stage('tech', sky=.30, dark=.4)
    camera((.9, -4.3, .7), (.05, 0, 1.75), lens=28, focus=(-.35, -.4, 2.0), f=2.8, roll=6)
    t = hero('tyrannode', 'defend', .9, face=-30, size=1.45, at=(2.35, 3.3, -.3), tilt=(0, 10), dark=.30)
    all_of(t, lambda m: m.name.startswith('glow') and [n.inputs['Emission Strength'].__setattr__('default_value', .1) for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'])
    h = loose(place(hero('kaizuro', 'attack', 1.4, face=2, size=1.42), (-.35, 0, 0)))
    f_ = Vector((.25, -.97, 0))
    core = joint(h, 'neck') + Vector((0, 0, -.50)) + f_ * .52
    reach(h, 'upper.L', 'fore.L', 'hand.L', core + Vector((.22, -.02, -.04)), (1, -.2, -.5))
    reach(h, 'upper.R', 'fore.R', 'hand.R', joint(h, 'upper.R') + Vector((-.55, -.35, -.45)), (-1, .3, 0))
    aim(h, 'hand.R', 'blade', joint(h, 'hand.R') + Vector((-.42, -.40, -.75)))
    b0, b1 = joint(h, 'blade'), tip(h, 'blade')
    ribbon([b0, b1], .22, '#ff9a30', '#fff4d0', 2.6, 1.6, .0, .05)
    orb(core, .13, '#ff9a2a', 10, '#fff6d8')
    ringm = solid('#30363e', .3, .9)
    for q in (0, 60, 120):
        R = Matrix.Rotation(math.radians(q), 3, 'Y') @ Matrix.Rotation(math.radians(70), 3, 'X')
        tube([core + R @ Vector((math.cos(a) * .19, math.sin(a) * .19, 0)) for a in np.linspace(0, TAU, 40)], .018, ringm, 8)
    rays(core + Vector((0, .9, 0)), 3.4, '#ff8a20', '#fff4d0', 1.5, 6, 2.4, 1.6, 3); halo(core + f_ * .25, .55, '#ffb050', .9, 2.2)
    end = joint(t, 'chest') + Vector((-.4, -.6, -.3))
    for k in range(5):
        g_ = rnd.normal(0, .25, 3)
        c = curve([end + Vector(g_) * .8, end.lerp(core, .4) + Vector((0, -.2, -.9 + .22 * k)), core + Vector((.5, .25, -.5 + .16 * k)), core + Vector((.1, .1, 0))], 50)
        tube(c, .035 - .004 * k, solid('#15181d', .4, .3), 8)
        if k % 2 == 0:
            tube([p + Vector((0, -.03, .0)) for p in c], .014, shine('#ffb040', 5), 6); ribbon(c, .16, '#ff8a20', '#fff0c0', 1.4, 1.6, 1.4, .02)
    lamp('POINT', core + f_ * .5, '#ffa040', .9, size=.25)
    lamp('SPOT', (-3, 5, 6.5), '#7fd8ff', 36, to=(-.2, 0, 1.6), size=.4, angle=44)
    key((-3.6, -3.2, 3.2), '#a8d0ff', 2.6, (-.4, 0, 1.9), 1.6)
    key((4.2, -1.0, 3.6), '#5ab8ff', 9, (1.6, 2.2, 1.6), 1.6)
    sparks(60, (-2.5, -1, .3), (3, 3, 4), '#ffb050', .010, 9, 4, (.3, 0, .8), .5, 4)
    mist(.010, '#a8c8ff', hi=(20, 25, 6))


@art
def sign_sports():
    """Call the Champion: the fox leaves into the dark, slaps the glove, and the champion comes into the light."""
    stage('sports', sky=.9, dark=.8)
    camera((-.35, -4.6, .28), (.1, 0, 1.75), lens=26, focus=(.3, -.4, 2.0), f=2.8, roll=8)
    u = loose(place(hero('uppercroc', 'attack', .7, face=-72, size=1.45), (1.05, .5, 0)))
    k = loose(place(hero('kitsune', 'idle', .5, face=-38, size=1.35, dark=.18), (-1.0, -1.0, 0)))
    hit = Vector((-.62, -1.05, 2.30))
    reach(u, 'arm1.R', 'arm2.R', 'hand.R', hit + Vector((.30, .15, .0)), (0, 0, -1))
    reach(k, 'arm1.L', 'arm2.L', 'hand.L', hit + Vector((-.05, 0, -.12)), (1, .3, -1))
    rays(hit + Vector((0, .5, 0)), 2.2, '#ff9a30', '#ffffff', 1.6, 5, 2.4, 1.6, 2); halo(hit + Vector((-.05, -.45, 0)), .5, '#ffe8b8', 1.6, 2.4); rays(hit + Vector((-.05, -.4, 0)), .9, '#ffb050', '#ffffff', 2.4, 4, 3, 1.4, 7)
    lamp('POINT', hit + Vector((0, -.35, .1)), '#ffc070', .8, size=.3)
    lamp('SPOT', (3, 6, 8), '#ffe8c8', 55, to=(.7, .5, 2), size=.4, angle=40)
    lamp('SPOT', (-4, 7, 7), '#ff8a3a', 40, to=(0, 0, 1.5), size=.4, angle=40)
    key((2.4, -4.2, 3.4), '#fff4e4', 7, (.8, .6, 2.3), 1.6)
    key((-3.5, -3, 1.2), '#6a7cff', 4, (-.8, -.5, 1.2), 1.4)
    for x, y in ((.10, .10), (.80, .07)):  # the floodlights
        c0 = at_view(x, y, 15)
        for i in range(5):
            for j in range(3):
                orb(c0 + Vector((i * .42, 0, j * .42)), .16, '#ffe2b8', 7)
        halo(c0 + Vector((.8, 0, .4)), 3.4, '#ffb870', .5, 2)
    sparks(60, (-3, -1, 0), (3, 4, 4), '#ffb050', .012, 7, 2, (0, 0, 1), .8, 4)
    mist(.006, '#ffd0a0', hi=(20, 25, 7))


@art
def sign_myth():
    """The Seals of Dawn: he only has to stand one breath longer; four seals burn, the fifth catches light."""
    stage('myth', sky=.30, dark=.42)
    camera((-.95, -4.8, .45), (.12, 0, 2.15), lens=26, focus=(0, -.5, 1.8), f=3.2, roll=-6)
    h = loose(place(hero('heliandros', 'defend', .9, face=40, size=1.28), (-.45, .2, 0)))
    s0 = joint(h, 'hand.L')
    reach(h, 'upper.L', 'fore.L', 'hand.L', s0 + Vector((.25, .05, -.38)), (0, 0, -1))
    eye = bpy.context.scene.camera.location
    P = [at_view(x, y, 8.2) for x, y in ((.13, .33), (.25, .155), (.47, .085), (.69, .13), (.86, .29))]
    for i, p in enumerate(P):
        seal(p, 1.1, eye, 1 if i < 4 else .12, .2 * i)
        if i < 4:
            halo(p + (p - eye).normalized() * .3, 1.4, '#ffb040', .8, 2)
    rays(P[4] + (P[4] - eye).normalized() * .3, 1.9, '#ffb040', '#ffffff', 1.4, 5, 2, 1.4, 4)
    arc = curve([p + (p - eye).normalized() * .4 for p in P], 60)
    ribbon(arc, .30, '#ffa030', '#fff4d0', 2.0, 1.5, .1, .15, .3)
    d = Vector((-.92, -.10, -.36)).normalized()
    sh = joint(h, 'shield') + Vector((.25, -.4, .1))
    g = np.random.RandomState(8)
    spots = [(sh + Vector((q * 3.8 + .15, g.uniform(-.7, 1.2), q * 1.5 + g.uniform(-.8, .8))), d + Vector(g.normal(0, .04, 3)), .95) for q in g.uniform(.05, 1, 30)]
    spots = [s for s in spots if (s[0] - eye).length > 2.6 and s[0].z > .3]
    arrows(spots, 1.7)
    for p, dd, l in spots:
        ribbon([p - dd * l * 3.2, p - dd * l], .06, '#ffd8a0', '#ffffff', .8, 1.4, 1.2, .05)
    rays(sh + Vector((0, .3, 0)), 1.7, '#ffb040', '#ffffff', 1.8, 5, 2.4, 1.6, 5)
    lamp('POINT', sh + Vector((.3, -.4, .2)), '#ffc870', 1.8, size=.3)
    lamp('SPOT', (.5, 6, 7), '#ffd890', 60, to=(-.2, 0, 1.6), size=.4, angle=40)
    key((-3.8, -3.2, 3.0), '#a8c4ff', 9, (-.3, 0, 1.8), 1.6)
    key((1.0, -4.6, 2.6), '#ffe4c0', 6, (-.5, 0, 2.2), 1.4)
    sparks(60, tuple(sh + Vector((-.5, -.5, -.6))), tuple(sh + Vector((1.0, .5, .9))), '#ffd070', .010, 10, 4, (.7, -.2, .6), .7, 4)
    mist(.008, '#ffe0b0', hi=(20, 25, 7))


@art
def sign_candy():
    """Melting Crown: she pours, and the crown and the sword of the dawn bend like wax."""
    stage('candy', sky=.45, dark=.45)
    camera((-.55, -4.6, .8), (.05, 0, 1.95), lens=27, focus=(-.2, -.4, 1.8), f=2.8, roll=7)
    s = place(hero('solhart', 'defend', .9, face=26, size=1.12), (-.25, -.2, 0))
    r = {'sword': (joint(s, 'hand.R'), 1.1), 'plume': (joint(s, 'head') + Vector((0, 0, .25)), 1.6)}
    for sd in 'LR':
        for n in ('wing1', 'wing2', 'vane1', 'tip1', 'vane2', 'tip2', 'vane3', 'tip3', 'vane4', 'tip4'):
            if n + '.' + sd in s['rig'].pose.bones:
                r[n + '.' + sd] = (joint(s, 'wing1.' + sd), .8)
    frozen(s, droop(r))
    c = loose(place(hero('soufflara', 'attack', 1.4, face=-26, size=1.75), (1.35, 1.9, 0)))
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
    for k in range(12):  # what runs down from the head
        a = TAU * k / 12 + g.uniform(-.2, .2); L = g.uniform(.25, .7)
        q = [head + Vector((math.cos(a) * w, math.sin(a) * w, z)) for w, z in ((.05, .08), (.24, .0), (.33, -.18), (.36, -.18 - L * .5), (.37, -.18 - L))]
        q = curve(q, 30); tube(q, [.075 - .03 * u + .035 * max(0, (u - .8) / .2) * (1 if u < .97 else .4) for u in np.linspace(0, 1, len(q))], syrup, 12)
    halo(Vector(mid) + Vector((0, .3, 0)), 1.2, '#ff9a40', .5, 2)
    lamp('SPOT', (3, 6, 7.5), '#ffc0e0', 50, to=(0, 0, 1.8), size=.4, angle=44)
    lamp('POINT', head + Vector((.6, -.7, .8)), '#ff9a30', 1.2, size=.4)
    key((-3.6, -3.2, 3.0), '#d8d4ff', 4, (-.4, 0, 1.8), 1.6)
    key((3.0, -3.0, 3.6), '#ffe0c8', 10, (1.0, 1.4, 3.0), 1.4)
    sparks(40, (-1.5, -1, 1), (2, 1, 4), '#ffb050', .016, 4, 1.3, (0, 0, -1), .3, 4)
    mist(.006, '#ffc0e0', hi=(20, 25, 7))


@art
def sign_clockwork():
    """The Stopped Hour: she holds the hand of the great clock with both arms, and what was coming stays stuck half way."""
    stage('clockwork', sky=.30, dark=.4)
    camera((-.4, -5.0, .7), (.1, 0, 2.0), lens=27, focus=(-.3, -.5, 2.0), f=2.8, roll=-6)
    dial = Vector((.1, 2.2, 2.75))
    R = Matrix.Rotation(math.radians(-8), 3, 'Z')
    at = lambda a, q, y=0: dial + R @ Vector((math.sin(a) * q, y, math.cos(a) * q))
    brass, ivory, dark_ = solid('#a8683a', .25, .95), solid('#e8d4b0', .5, 0, '#ffd9a0', .30), solid('#241612', .4, .6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=2.9, depth=.12, location=dial + R @ Vector((0, .1, 0)), rotation=(math.radians(90), 0, math.radians(-8)))
    bpy.context.object.data.materials.append(ivory)
    for q, w, m in ((2.95, .17, brass), (2.05, .035, brass), (2.68, .03, brass)):
        tube([at(a, q, -.03) for a in np.linspace(0, TAU, 120)], w, m, 16)
    for k in range(60):
        a = TAU * k / 60
        tube([at(a, 2.6 if k % 5 else 2.12, -.02), at(a, 2.66, -.02)], .014 if k % 5 else .07, dark_, 8)
    for k in range(12):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.075, location=at(TAU * (k + .5) / 12, 2.95, -.18)); bpy.context.object.data.materials.append(brass); bpy.ops.object.shade_smooth()
    steel = solid('#e0a050', .22, .9, '#ffb060', .10)
    a0, a1 = Vector((.95, .75, 1.55)), Vector((-1.35, -.55, 4.45))  # the long hand, torn from the dial towards us
    hand = lambda u: a0.lerp(a1, u)
    eye = bpy.context.scene.camera.location
    plate([(-.2, .005), (-.17, .10), (-.12, .05), (-.06, .10), (0, .24), (.06, .10), (.10, .07), (.60, .055), (.64, .10), (.67, .055), (.70, .10), (.76, .23), (.82, .15), (.90, .05), (1.0, .003)], a0, a1, eye, .045, steel)
    ribbon([hand(u) + (hand(u) - eye).normalized() * .15 for u in np.linspace(-.15, 1.02, 30)], .75, '#b48cff', '#ffffff', 1.3, 1.6, .1, .05)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.24, location=a0); bpy.context.object.data.materials.append(brass); bpy.ops.object.shade_smooth()
    tube([at(math.radians(118), q, -.35) for q in (-.4, 0, .8, 1.5, 1.7)], [.05, .12, .12, .07, .005], solid('#3a2018', .25, .9), 14)
    h = loose(place(hero('gyrelle', 'idle', 1.0, face=6, size=1.5), (-.75, -.15, 0)))
    for n in ('ring0', 'ring1', 'ring2', 'pl0', 'pl1', 'pl2', 'sun'):
        h['rig'].pose.bones[n].scale = (.0001,) * 3
    reach(h, 'upper.R', 'fore.R', 'hand.R', hand(.80) + Vector((0, -.12, 0)), (-1, -.3, -.5))
    reach(h, 'upper.L', 'fore.L', 'hand.L', hand(.42) + Vector((0, -.14, 0)), (1, -.3, -.5))
    f = place(hero('frostvane', 'attack', .4, face=-40, size=1.4), (1.65, .5, 0)); f['root'].location.z = -1.0
    fade_to(f, '#9a90c8', .45)
    ringwave((1.65, .4, .12), 1.05, '#b48cff', .022, 6); ringwave((1.65, .4, .1), 1.25, '#b48cff', .012, 5)
    for k in range(9):
        a = TAU * k / 9
        tube([(1.65 + math.cos(a) * 1.05, .4 + math.sin(a) * 1.05, .1), (1.65 + math.cos(a) * 1.25, .4 + math.sin(a) * 1.25, .1)], .016, shine('#b48cff', 5), 6)
    lamp('SPOT', (-3, 6, 7), '#ffd0a0', 40, to=(0, 0, 1.8), size=.4, angle=44)
    key((-3.6, -3.4, 3.4), '#ffe8d0', 14, (-.7, 0, 2.2), 1.6)
    key((3.6, -3, 1.6), '#a890ff', 6, (1, 0, 1.4), 1.4)
    lamp('POINT', (1.6, .2, .35), '#b48cff', 1.2, size=.4)
    sparks(120, (-2.5, -1.5, .2), (3, 2, 4), '#ffd090', .013, 7, 1, seed=4)
    mist(.008, '#ffd8b0', hi=(20, 25, 6))
