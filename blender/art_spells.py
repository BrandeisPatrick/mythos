"""Pictures of the thirteen ordinary spells and traps, painted with the kit in art.py (scenes and rules: ART.md)."""
from art import *
import math

V3 = Vector


# ------------------------------------------------------------------ helpers of these pictures
def hold(h):
    """Takes a hero out of its clip but keeps the pose, so that single bones can be turned with bend()."""
    rig = h['rig']
    bpy.context.view_layer.update()
    e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    M = {b.name: b.matrix_basis.copy() for b in e.pose.bones}
    rig.animation_data_clear()
    for b in rig.pose.bones:
        b.matrix_basis = M[b.name]
    bpy.context.view_layer.update()
    return h


def bend(h, bone, x=0, y=0, z=0):
    """Turns a bone about the world's axes, in degrees (after hold())."""
    rig = h['rig']
    b = rig.pose.bones[bone]
    R = Euler([math.radians(a) for a in (x, y, z)]).to_matrix().to_4x4()
    W = rig.matrix_world
    M = W @ b.matrix
    p = Matrix.Translation(M.translation)
    b.matrix = W.inverted() @ (p @ R @ p.inverted() @ M)
    bpy.context.view_layer.update()


def twist(h, bone, axis, deg):
    """Turns a bone about any axis through its root."""
    bend(h, bone, *(math.degrees(a) for a in Matrix.Rotation(math.radians(deg), 3, V3(axis)).to_euler()))


def shift(h, bone, by):
    """Moves a bone and all that hangs on it (after hold())."""
    rig = h['rig']; b = rig.pose.bones[bone]; W = rig.matrix_world
    b.matrix = W.inverted() @ (Matrix.Translation(by) @ W @ b.matrix)
    bpy.context.view_layer.update()


def flat_side(h, bone, a, d):
    """The direction in which a held blade is thinnest."""
    rig, P = h['rig'], []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in h['body']:
        if bone in o.vertex_groups:
            g = o.vertex_groups[bone].index; e = o.evaluated_get(dg)
            P += [e.matrix_world @ e.data.vertices[v.index].co - a for v in o.data.vertices if any(w.group == g and w.weight > .5 for w in v.groups)]
    P = np.array([q - d * q.dot(d) for q in P if q.dot(d) > .6])
    P -= P.mean(0)
    w, v = np.linalg.eigh(P.T @ P)
    n = [V3(v[:, k]) for k in range(3) if abs(V3(v[:, k]).dot(d)) < .7]
    x = max(n, key=lambda q: np.abs(P @ np.array(q)).max())
    return d.cross(x).normalized(), float(np.abs(P @ np.array(x)).max())


def plant(h, x, y, z=0.0, bone='hips'):
    """Sets a hero so that this bone is over (x, y) and its lowest point at height z, whatever its clip did."""
    p = spot_of(h, bone)
    lo, _ = box_of(h)
    h['root'].location += V3((x - p.x, y - p.y, z - lo.z))
    bpy.context.view_layer.update()
    return h


def mats_of(*hs):
    return {s.material for h in hs for o in h['body'] for s in o.material_slots if s.material}


def turned(mats, color, at, n=None, r=0.0, soft=.1, rough=.25, scale=1.6, edge=None, power=6, light=1.0, line=.25):
    """Half of the world changes its nature: beyond a plane (n: its direction) or inside a ball (radius r) materials turn to grey stone.
    edge: a colour that burns along the border."""
    for m in mats:
        nt, N, L = nodes(m)
        p = next((q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'), None)
        if not p:
            continue

        def math_(op, a, b=None, c=None):
            q = N('ShaderNodeMath'); q.operation = op
            for i, v in enumerate((a, b, c)):
                if v is not None:
                    L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v)
            return q.outputs[0]
        g, s, no = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'), N('ShaderNodeTexNoise')
        s.operation = 'SUBTRACT'; L(g.outputs['Position'], s.inputs[0]); s.inputs[1].default_value = at
        q = N('ShaderNodeVectorMath'); L(s.outputs[0], q.inputs[0])
        L(g.outputs['Position'], no.inputs['Vector']); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = scale, 5
        if n is not None:
            q.operation = 'DOT_PRODUCT'; q.inputs[1].default_value = V3(n).normalized(); d = q.outputs['Value']
        else:
            q.operation = 'LENGTH'; d = math_('SUBTRACT', float(r), q.outputs['Value'])
        d = math_('ADD', d, math_('MULTIPLY', math_('SUBTRACT', no.outputs[0], .5), float(rough * 2)))
        k = math_('ADD', math_('DIVIDE', d, float(soft)), .5)
        k.node.use_clamp = True
        # the old colour, only its light and dark, on stone
        x, bw, st = N('ShaderNodeMix'), N('ShaderNodeRGBToBW'), N('ShaderNodeMix')
        x.data_type = st.data_type = 'RGBA'
        ci = p.inputs['Base Color']
        old = ci.links[0].from_socket if ci.is_linked else None
        A = [i for i in x.inputs if i.type == 'RGBA']; B = [i for i in st.inputs if i.type == 'RGBA']
        st.blend_type = 'MULTIPLY'; st.inputs[0].default_value = 1
        B[0].default_value = rgb(color)
        if old:
            L(old, A[0]); L(old, bw.inputs[0])
            v = math_('MULTIPLY_ADD', bw.outputs[0], .55 * light, .42 * light)
        else:
            A[0].default_value = ci.default_value; v = math_('ADD', .6 * light, 0)
        fine = N('ShaderNodeTexNoise'); L(g.outputs['Position'], fine.inputs['Vector']); fine.inputs['Scale'].default_value, fine.inputs['Detail'].default_value = 9, 8
        v = math_('MULTIPLY', v, math_('MULTIPLY_ADD', fine.outputs[0], 1.1, .45))
        vo, vr = N('ShaderNodeTexVoronoi'), N('ShaderNodeMapRange'); vo.feature = 'DISTANCE_TO_EDGE'  # cracks in the stone
        wa = N('ShaderNodeVectorMath'); wa.operation = 'MULTIPLY_ADD'; L(no.outputs['Color'], wa.inputs[0]); wa.inputs[1].default_value = (.35,) * 3; L(g.outputs['Position'], wa.inputs[2])
        L(wa.outputs[0], vo.inputs['Vector']); vo.inputs['Scale'].default_value = 3.4; L(vo.outputs[0], vr.inputs[0])
        vr.inputs[2].default_value, vr.inputs[3].default_value = .028, .12
        v = math_('MULTIPLY', v, vr.outputs[0])
        L(v, B[1]); L(k, x.inputs[0]); L([o for o in st.outputs if o.type == 'RGBA'][0], A[1]); L([o for o in x.outputs if o.type == 'RGBA'][0], ci)
        for name, val in (('Metallic', 0.), ('Coat Weight', 0.), ('Roughness', .88)):
            i = p.inputs[name]; y = N('ShaderNodeMix')
            if i.is_linked:
                L(i.links[0].from_socket, y.inputs[2])
            else:
                y.inputs[2].default_value = i.default_value
            y.inputs[3].default_value = val; L(k, y.inputs[0]); L(y.outputs[0], i)
        es = p.inputs['Emission Strength']
        live = math_('MULTIPLY', math_('SUBTRACT', 1.0, k), es.links[0].from_socket if es.is_linked else es.default_value)
        if edge:
            b = math_('SUBTRACT', 1.0, math_('DIVIDE', math_('ABSOLUTE', d), float(line)))
            b.node.use_clamp = True
            ec = p.inputs['Emission Color']; z = N('ShaderNodeMix'); z.data_type = 'RGBA'
            C = [i for i in z.inputs if i.type == 'RGBA']
            L(ec.links[0].from_socket, C[0]) if ec.is_linked else setattr(C[0], 'default_value', ec.default_value)
            C[1].default_value = rgb(edge); L(b, z.inputs[0]); L([o for o in z.outputs if o.type == 'RGBA'][0], ec)
            live = math_('ADD', live, math_('MULTIPLY', math_('POWER', b, 2.0), float(power)))
        L(live, es)


def dye(mats, color, kind='cloth'):
    """Multiplies the colour of one kind of material."""
    for m in mats:
        if m.name.startswith(kind):
            nt, N, L = nodes(m); p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); i = p.inputs['Base Color']
            v = N('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; v.inputs[1].default_value = rgb(color)[:3]
            if i.is_linked:
                L(i.links[0].from_socket, v.inputs[0]); L(v.outputs[0], i)


def wash(mats, color, own=2.6, rim=3.5):
    """A body made of one colour of light: only its light and dark stays, and its outline burns."""
    for m in mats:
        nt, N, L = nodes(m)
        p = next((q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'), None)
        if not p:
            continue
        i, bw, v, lw, a = p.inputs['Base Color'], N('ShaderNodeRGBToBW'), N('ShaderNodeVectorMath'), N('ShaderNodeLayerWeight'), N('ShaderNodeMath')
        L(i.links[0].from_socket, bw.inputs[0]) if i.is_linked else setattr(bw.inputs[0], 'default_value', i.default_value)
        v.operation = 'MULTIPLY_ADD'; L(bw.outputs[0], v.inputs[0]); v.inputs[1].default_value = [own * c for c in rgb(color)[:3]]; v.inputs[2].default_value = [.12 * c for c in rgb(color)[:3]]
        L(v.outputs[0], i)
        lw.inputs[0].default_value = .4; a.operation = 'POWER'; L(lw.outputs['Facing'], a.inputs[0]); a.inputs[1].default_value = 3
        b = N('ShaderNodeMath'); b.operation = 'MULTIPLY'; L(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = rim
        for k in list(p.inputs['Emission Color'].links) + list(p.inputs['Emission Strength'].links):
            nt.links.remove(k)
        p.inputs['Emission Color'].default_value = rgb(color); L(b.outputs[0], p.inputs['Emission Strength'])


def cracks(mats, color, scale=2.2, width=.03, power=9, at=(0, 0, 0), n=(0, 0, 1), reach=1.0, dark='#2a1018'):
    """Glowing cracks over a body; they get thinner along n and are closed after `reach`."""
    for m in mats:
        nt, N, L = nodes(m)
        p = next((q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'), None)
        if not p:
            continue
        g, vo, no, mx = N('ShaderNodeNewGeometry'), N('ShaderNodeTexVoronoi'), N('ShaderNodeTexNoise'), N('ShaderNodeVectorMath')
        L(g.outputs['Position'], no.inputs['Vector']); no.inputs['Scale'].default_value = 3
        mx.operation = 'MULTIPLY_ADD'; L(no.outputs['Color'], mx.inputs[0]); mx.inputs[1].default_value = (.3,) * 3; L(g.outputs['Position'], mx.inputs[2])
        vo.feature = 'DISTANCE_TO_EDGE'; L(mx.outputs[0], vo.inputs['Vector']); vo.inputs['Scale'].default_value = scale
        s, d, r = N('ShaderNodeVectorMath'), N('ShaderNodeVectorMath'), N('ShaderNodeMapRange')
        s.operation, d.operation = 'SUBTRACT', 'DOT_PRODUCT'
        L(g.outputs['Position'], s.inputs[0]); s.inputs[1].default_value = at; L(s.outputs[0], d.inputs[0]); d.inputs[1].default_value = V3(n).normalized()
        L(d.outputs['Value'], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = 0, reach, width, .0001
        q = N('ShaderNodeMapRange'); L(vo.outputs[0], q.inputs[0]); q.inputs[1].default_value = 0; L(r.outputs[0], q.inputs[2]); q.inputs[3].default_value, q.inputs[4].default_value = 1, 0
        k = q.outputs[0]
        for sock, c in (('Emission Color', color), ('Base Color', dark)):
            i = p.inputs[sock]; z = N('ShaderNodeMix'); z.data_type = 'RGBA'
            C = [a for a in z.inputs if a.type == 'RGBA']
            L(i.links[0].from_socket, C[0]) if i.is_linked else setattr(C[0], 'default_value', i.default_value)
            C[1].default_value = rgb(c); L(k, z.inputs[0]); L([o for o in z.outputs if o.type == 'RGBA'][0], i)
        es = p.inputs['Emission Strength']; a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'
        L(k, a.inputs[0]); a.inputs[1].default_value = power
        L(es.links[0].from_socket, a.inputs[2]) if es.is_linked else setattr(a.inputs[2], 'default_value', es.default_value if p.inputs['Emission Color'].is_linked and 'glow' in m.name else 0)
        L(a.outputs[0], es)


def air(c0, c1, power=5.0, alpha=.8, soft=1.6, grain=3.0, start=.04, stretch=.25):
    """Light without a hard edge, for plume(): c0 at its root, c1 at its end, streaked along its way."""
    m = bpy.data.materials.new('air')
    nt, N, L = nodes(m)
    for q in list(nt.nodes):
        nt.nodes.remove(q)

    def math_(op, *a):
        q = N('ShaderNodeMath'); q.operation = op
        for i, v in enumerate(a):
            L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v)
        return q.outputs[0]
    out, e, t, x, at, lw, cr, no, co = (N('ShaderNode' + s) for s in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'MixShader', 'Attribute', 'LayerWeight', 'ValToRGB', 'TexNoise', 'CombineXYZ'))
    at.attribute_name = 'way'
    sp = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], sp.inputs[0])
    s, a = sp.outputs[0], sp.outputs[1]
    L(s, cr.inputs[0]); r = cr.color_ramp.elements; r[0].color, r[1].color = rgb(c0), rgb(c1); r[1].position = .7
    L(math_('MULTIPLY', s, grain * stretch * 4), co.inputs[0]); L(math_('MULTIPLY', math_('SINE', a), grain), co.inputs[1]); L(math_('MULTIPLY', math_('COSINE', a), grain), co.inputs[2])
    L(co.outputs[0], no.inputs['Vector']); no.inputs['Detail'].default_value = 3; no.inputs['Scale'].default_value = 1
    lw.inputs[0].default_value = .5
    f = math_('POWER', math_('SUBTRACT', 1.0, lw.outputs['Facing']), float(soft))
    end = math_('POWER', math_('SUBTRACT', 1.0, s), 1.3)
    beg = math_('MINIMUM', math_('DIVIDE', s, float(max(start, 1e-3))), 1.0)
    g = math_('MULTIPLY_ADD', no.outputs[0], 2.4, -.55); g.node.use_clamp = True
    k = math_('MULTIPLY', math_('MULTIPLY', math_('MULTIPLY', f, end), math_('MULTIPLY', beg, g)), float(alpha))
    L(cr.outputs[0], e.inputs[0]); e.inputs[1].default_value = power
    L(k, x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


def plume(path, radius, mat, n=24):
    """A tube whose skin knows how far along it is (for air())."""
    o = tube(path, radius, mat, n)
    a = o.data.attributes.new('way', 'FLOAT_VECTOR', 'POINT')
    k = len(path)
    a.data.foreach_set('vector', [q for i in range(k) for j in range(n) for q in (i / (k - 1), TAU * j / n, 0.)])
    o.visible_shadow = False
    return o


def curve(a, b, bow=(0, 0, 0), n=20):
    a, b, w = V3(a), V3(b), V3(bow)
    return [a.lerp(b, s) + w * (4 * s * (1 - s)) for s in np.linspace(0, 1, n)]


def magma(hot='#ffb25a', deep='#ff4a10', crust='#160807', scale=2.4, power=9, share=.5):
    """A burning crust: dark plates with fire between them."""
    m = bpy.data.materials.new('magma')
    nt, N, L = nodes(m)
    p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED')
    c, no, vo, mx, cr, st = (N('ShaderNode' + s) for s in ('TexCoord', 'TexNoise', 'TexVoronoi', 'VectorMath', 'ValToRGB', 'ValToRGB'))
    L(c.outputs['Object'], no.inputs['Vector']); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = scale * 1.3, 6
    mx.operation = 'MULTIPLY_ADD'; L(no.outputs['Color'], mx.inputs[0]); mx.inputs[1].default_value = (1.5 / scale,) * 3; L(c.outputs['Object'], mx.inputs[2])
    vo.feature = 'DISTANCE_TO_EDGE'; L(mx.outputs[0], vo.inputs['Vector']); vo.inputs['Scale'].default_value = scale
    L(vo.outputs[0], cr.inputs[0]); L(vo.outputs[0], st.inputs[0])
    e = cr.color_ramp.elements; e[0].color, e[1].color = rgb(hot), rgb(deep); e[1].position = .16 * share * 2
    e = st.color_ramp.elements; e[0].color, e[1].color = (1, 1, 1, 1), (.012, .012, .012, 1); e[1].position = .34 * share * 2
    y = N('ShaderNodeMath'); y.operation = 'MULTIPLY'; y.inputs[1].default_value = power; 
    w, wr, ww = N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'), N('ShaderNodeMath')  # some plates have cooled, others not
    L(c.outputs['Object'], w.inputs['Vector']); w.inputs['Scale'].default_value = scale * .7; L(w.outputs[0], wr.inputs[0])
    wr.inputs[1].default_value, wr.inputs[2].default_value, wr.inputs[3].default_value, wr.inputs[4].default_value = .38, .62, .15, 1.5
    ww.operation = 'MULTIPLY'; L(st.outputs[0], ww.inputs[0]); L(wr.outputs[0], ww.inputs[1]); L(ww.outputs[0], y.inputs[0])
    L(cr.outputs[0], p.inputs['Emission Color']); L(y.outputs[0], p.inputs['Emission Strength'])
    p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value = rgb(crust), .8
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .12; L(vo.outputs[0], bp.inputs['Height']); L(bp.outputs[0], p.inputs['Normal'])
    m.cycles.emission_sampling = 'NONE'
    return m


def boulder(at, r, mat, seed=1, rough=.18, stretch=(1, 1, 1)):
    from mathutils import noise
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=5, location=at)
    o = bpy.context.object
    for v in o.data.vertices:
        d = v.co.normalized()
        k = 1 + rough * (noise.noise(d * 1.6 + V3((seed * 3.1, 0, 0))) + .5 * noise.noise(d * 3.7 + V3((0, seed * 2.3, 0))))
        v.co = V3([d[i] * k * r * stretch[i] for i in range(3)])
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def comet(at, r, away, length, c0='#ffc060', c1='#ff3a10', power=6, tongues=14, seed=1, body=None, wide=1.0, mist_=.55, bare=False):
    """A burning stone with a fire that is dragged behind it."""
    g = np.random.RandomState(seed)
    at, away = V3(at), V3(away).normalized()
    boulder(at, r, body or magma(scale=2.2 / r, power=8), seed)
    u = away.cross(V3((.2, .9, .3))).normalized(); w = away.cross(u)
    s0 = -.15 if bare else 1.25  # bare: the fire begins behind the stone, its face stays free
    plume(curve(at - away * r * s0, at + away * length), [r * wide * q for q in np.interp(np.linspace(0, 1, 20), (0, .05, .13, .3, 1), (.2, .95, 1.3, 1.25, .5))], air(c0, c1, power * .7, mist_, 1.3, 3.5, .02))
    for k in range(tongues):
        a = TAU * k / tongues + g.uniform(-.2, .2)
        d = u * math.cos(a) + w * math.sin(a)
        l = length * g.uniform(.35, .95)
        P = ([at + away * r * .05 + d * r * .98] if bare else [at - away * r * .9 + d * r * .35, at - away * r * .35 + d * r * 1.02]) + [at + away * r * .6 + d * r * 1.12]
        P += [at + away * (r * .6 + l * s) + d * r * (1.12 - .75 * s) + (u * math.sin(5 * s + a) + w * math.cos(4 * s + a)) * r * .16 for s in np.linspace(.1, 1, 14)]
        R = r * g.uniform(.12, .26)
        plume(P, [R * q for q in np.interp(np.linspace(0, 1, len(P)), (0, .15, .35, 1), (.3, .9, 1, .08))], air(c0, c1, power * g.uniform(.8, 1.4), .9, 1.1, 2, .1), 12)


def vanish(h, *names):
    """Materials of a hero that are not seen in this picture."""
    for m in mats_of(h):
        if m.name.split('.')[0] in names:
            nt, N, L = nodes(m); t = N('ShaderNodeBsdfTransparent')
            L(t.outputs[0], next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL').inputs['Surface'])


def calm(h, k=1.0):
    """The shining parts of a hero shine less, so that a face or a dial stays readable."""
    for m in mats_of(h):
        if m.name.startswith('glow'):
            next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = k
    return h


def point(h, bone, along):
    """A place on the line of a bone (a blade), so far from its root."""
    rig = h['rig']; M = rig.matrix_world @ rig.pose.bones[bone].matrix
    return M.translation + (rig.matrix_world @ rig.pose.bones[bone].tail - M.translation).normalized() * along


def blade(h, bone='sword'):
    """Root and tip of what a hero holds: the farthest point of the mesh that hangs on this bone."""
    rig = h['rig']; a = (rig.matrix_world @ rig.pose.bones[bone].matrix).translation
    dg, best, tip = bpy.context.evaluated_depsgraph_get(), 0, a
    for o in h['body']:
        if bone not in o.vertex_groups:
            continue
        g = o.vertex_groups[bone].index; e = o.evaluated_get(dg)
        for v in o.data.vertices:
            if any(w.group == g and w.weight > .5 for w in v.groups):
                q = e.matrix_world @ e.data.vertices[v.index].co
                if (q - a).length > best:
                    best, tip = (q - a).length, q
    return a, tip


def picture(file, glow=0.0, rough=.4, dark=1.0):
    m = bpy.data.materials.new('picture')
    nt, N, L = nodes(m)
    p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED')
    im = N('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath(os.path.join(ROOT, 'assets', file)), check_existing=True)
    L(im.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value, p.inputs['Specular IOR Level'].default_value = rough, .12
    if glow:
        L(im.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow
    tint(m, dark)
    return m


def leafcard(at, rot, h=1.0, mat=None, back=None, left=None, right=None, bend_=0.0, twist=0.0, edge=None, power=8, nx=14, ny=40, curl=0.0):
    """One of our cards, whole or a torn piece of it. left / right: the border as functions of v (0 bottom to 1 top) in 0..1, None for the
    card's own edge. bend_: how far it bows, curl: how far the torn side rolls up. edge: a colour burning along the torn side."""
    w = h * 436 / 636
    rc = .05

    def inset(v):  # round corners
        y = min(v, 1 - v) * h / w
        return rc - math.sqrt(max(0, rc * rc - max(0, rc - y) ** 2)) if y < rc else 0
    R = Euler([math.radians(a) for a in rot]).to_matrix()
    V, F, U = [], [], []

    def point(u, v):
        x, z = (u - .5) * w, (v - .5) * h
        y = bend_ * h * ((u - .5) ** 2 * 1.4 + (v - .5) ** 2) + twist * h * (u - .5) * (v - .5)
        if curl:
            q = u if left else 1 - u
            f = max(0, 1 - q / .75) if left else max(0, 1 - q / .75)
            y += curl * h * f * f
        return V3(at) + R @ V3((x, y, z))
    for j in range(ny + 1):
        v = j / ny
        a = max(inset(v), left(v)) if left else inset(v)
        b = min(1 - inset(v), right(v)) if right else 1 - inset(v)
        for i in range(nx + 1):
            u = a + (b - a) * i / nx
            V.append(point(u, v)); U.append((u, v))
    n = nx + 1
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(ny) for i in range(nx)]
    o = mesh(V, F, mat or picture('cards/back.webp'), name='card')
    uv = o.data.uv_layers.new()
    for l in o.data.loops:
        uv.data[l.index].uv = U[l.vertex_index]
    o.data.materials.append(solid('#d8c08a', .4, .6))
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness, s.offset, s.material_offset_rim = .018 * h, 0, 1
    if edge:
        side = left or right
        P = [point(min(max(side(v), 0), 1), v) for v in np.linspace(0, 1, ny + 1)]
        tube(P, .008 * h, shine('#ffffff', power), 6); tube(P, .02 * h, shine(edge, power * .6, .4), 8)
    return o


def rip(seed=1, at=.5, slope=.25, rough=.07):
    """A torn line through a card as a function of its height."""
    g = np.random.RandomState(seed)
    Y = np.cumsum(np.r_[0, g.uniform(.6, 1.4, 13)]); Y /= Y[-1]
    X = at + slope * (Y - .5) + g.uniform(-rough, rough, 14)
    return lambda v: float(np.interp(v, Y, X))


def water(z, color='#0b4a52', size=60, rough=.05, scale=1.1, height=.09, rings=(), glow=None):
    """A sheet of moving water; rings: (x, y, height, wavelength, reach) where something went through it."""
    n = 420
    ax = np.sinh(np.linspace(-3.4, 3.4, n)) / math.sinh(3.4) * size / 2
    X, Y = np.meshgrid(ax, ax)
    r = np.random.RandomState(4); Z = np.zeros_like(X)
    for k in range(26):
        a, f = r.uniform(0, TAU), r.uniform(.8, 5.5) * scale
        Z += np.sin((X * math.cos(a) + Y * math.sin(a)) * f + r.uniform(0, TAU)) / f ** 1.05
    Z *= height / 2.2 / (1 + (np.hypot(X, Y) / 14) ** 2)
    for x, y, h, wl, reach in rings:
        d = np.hypot(X - x, Y - y)
        Z += h * np.cos(d * TAU / wl) * np.exp(-(d / reach) ** 1.4)
    V = np.stack([X, Y, Z + z], 2).reshape(-1, 3)
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    m = solid(color, rough, 0, glow, .25)
    p = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); p.inputs['Coat Weight'].default_value = 1; p.inputs['Coat Roughness'].default_value = .03
    return mesh(V, F, m, name='water')


def drops(n, at, reach, size=.05, up=1.2, color='#bff4f4', seed=1, mat=None, lo=0.0, hull=0.0):
    """Round drops of water flung out and up from a ring of radius hull."""
    g = np.random.RandomState(seed)
    mat = mat or wet(color)
    V, F = [], []
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=2); b = bpy.context.object
    bv = np.array([v.co[:] for v in b.data.vertices]); bf = [tuple(p.vertices) for p in b.data.polygons]
    bpy.data.objects.remove(b)
    for _ in range(n):
        a, q = g.uniform(0, TAU), g.uniform(.05, 1) ** .8
        d = V3((math.cos(a), math.sin(a), up * g.uniform(.5, 1.5)))
        p = V3(at) + V3((math.cos(a), math.sin(a), 0)) * hull + d * reach * q
        if bpy.context.scene.camera and (p - bpy.context.scene.camera.location).length < 3.9:
            continue
        p.z = max(p.z - reach * q * q * .55, lo)
        s = size * math.exp(g.normal(-.2, .55)) * (1.25 - .6 * q)
        R = np.array(d.to_track_quat('Z', 'Y').to_matrix()); i = len(V)
        V += [tuple(np.array(p) + R @ (c * (s, s, s * g.uniform(1, 2.2)))) for c in bv]
        F += [tuple(i + k for k in f) for f in bf]
    return mesh(V, F, mat, name='drops')


def wet(color='#bff4f4', alpha=.55):
    m = solid(color, .02)
    p = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED')
    p.inputs['Transmission Weight'].default_value, p.inputs['IOR'].default_value = alpha, 1.33
    p.inputs['Coat Weight'].default_value = 1
    p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = rgb(color), .05
    return m


def crown(at, r, h, n=26, color='#a8ece8', seed=1, lean=.45, grain=.03):
    """The crown of water round something that breaks through: a low wall that runs out into arms with beads, melted into one skin."""
    g = np.random.RandomState(seed)
    mat, parts = wet(color, .92), []

    def bead(p, w):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=w, location=p, segments=16, ring_count=10); parts.append(bpy.context.object)
    ph = g.uniform(0, TAU, 3)
    wall = lambda a: h * (.30 + .10 * math.sin(2 * a + ph[0]) + .07 * math.sin(5 * a + ph[1]))
    ring = lambda a, z, out: V3((at[0] + (r + out) * math.cos(a), at[1] + (r + out) * math.sin(a), at[2] + z))
    m, k = 180, 7
    V = [ring(TAU * q / m, wall(TAU * q / m) * j_ / k, lean * r * .28 * (j_ / k) ** 2 + w) for w in (-.035 * r, .035 * r) for j_ in range(k + 1) for q in range(m)]
    F = [(w * (k + 1) * m + j_ * m + q, w * (k + 1) * m + j_ * m + (q + 1) % m, w * (k + 1) * m + (j_ + 1) * m + (q + 1) % m, w * (k + 1) * m + (j_ + 1) * m + q) for w in (0, 1) for j_ in range(k) for q in range(m)]
    e = (k + 1) * m
    F += [(x + q, x + (q + 1) % m, x + e + (q + 1) % m, x + e + q) for x in (0, k * m) for q in range(m)]
    parts.append(mesh(V, F, mat))
    for q in range(n):
        a = TAU * (q + g.uniform(-.3, .3)) / n; l = h * g.uniform(.35, 1.0); w = r * g.uniform(.030, .05); b = g.uniform(-.12, .12)
        z0 = wall(a)
        P = [ring(a + b * t * t, z0 * .55 + (l + z0 * .45) * (t - .30 * t ** 3), lean * r * (.12 + .75 * t ** 1.5)) for t in np.linspace(0, 1, 14)]
        o = tube(P, [w * x for x in np.interp(np.linspace(0, 1, 14), (0, .2, .7, 1), (3.0, 1.7, .75, .7))], mat, 12); parts.append(o)
        bead(P[0], w * 2.9); bead(P[-1], w * g.uniform(1.4, 2.0))
        if g.uniform() < .55:
            bead(P[-1] + (P[-1] - P[-3]).normalized() * w * g.uniform(4.5, 8), w * g.uniform(.7, 1.2))
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[-1]
    bpy.ops.object.join()
    o = bpy.context.object
    o.data.materials.clear(); o.data.materials.append(mat)
    x = o.modifiers.new('r', 'REMESH'); x.mode, x.voxel_size, x.use_smooth_shade = 'VOXEL', grain, True
    x = o.modifiers.new('s', 'SMOOTH'); x.factor, x.iterations = .5, 7
    return o


def fissures(at, reach, color, n=9, width=.05, seed=1, power=10, z=.02, steps=9, bias=None):
    """Glowing cracks that run over the ground from a point."""
    g = np.random.RandomState(seed)

    def run(p, a, l, w, deep):
        P = [V3(p)]
        for k in range(steps):
            a += g.normal(0, .42)
            P.append(P[-1] + V3((math.cos(a), math.sin(a), 0)) * l / steps * g.uniform(.6, 1.4))
            if deep and g.uniform() < .3:
                run(P[-1], a + g.choice((-1, 1)) * g.uniform(.5, 1.1), l * .4, w * .6, deep - 1)
        W = [w * (1 - k / steps) ** .7 + .002 for k in range(steps + 1)]
        side = [((P[min(i + 1, steps)] - P[max(i - 1, 0)]).normalized().cross(V3((0, 0, 1)))) for i in range(steps + 1)]
        V = [q + s * w for q, s, w in zip(P, side, W)] + [q - s * w for q, s, w in zip(P, side, W)]
        mesh(V, [(i, i + 1, steps + 2 + i, steps + 1 + i) for i in range(steps)], glo, False)
    glo = shine(color, power)
    for k in range(n):
        a = TAU * k / n + g.uniform(-.3, .3) if bias is None else bias[0] + g.uniform(-bias[1], bias[1])
        run((at[0], at[1], z), a, reach * g.uniform(.6, 1.1), width * g.uniform(.6, 1.3), 1)


def lathe_(profile, at, rot, mat, n=96):
    """A turned body from (radius, height) points."""
    R = Euler([math.radians(a) for a in rot]).to_matrix()
    V = [V3(at) + R @ V3((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z)) for r, z in profile for i in range(n)]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(profile) - 1) for i in range(n)]
    return mesh(V, F, mat, name='lathe')


def unseen(o, k=0.0):
    """A lamp that lights but does not show as a white spot in shining things."""
    o.data.specular_factor = k
    return o


def stone_(color='#3c4650', rough=.9, k=1.4, scale=2.0):
    """Rough stone with grain, stains and a few broad cracks."""
    m = solid(color, rough); nt, N, L = nodes(m)
    p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED')
    c, no, vo, mx, r, v = (N('ShaderNode' + a) for a in ('NewGeometry', 'TexNoise', 'TexVoronoi', 'VectorMath', 'MapRange', 'VectorMath'))
    L(c.outputs['Position'], no.inputs['Vector']); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 1.6 * scale, 8
    mx.operation = 'MULTIPLY_ADD'; L(no.outputs['Color'], mx.inputs[0]); mx.inputs[1].default_value = (.8 / scale,) * 3; L(c.outputs['Position'], mx.inputs[2])
    vo.feature = 'DISTANCE_TO_EDGE'; L(mx.outputs[0], vo.inputs['Vector']); vo.inputs['Scale'].default_value = .55 * scale
    L(vo.outputs[0], r.inputs[0]); r.inputs[2].default_value, r.inputs[3].default_value = .05, .15
    v.operation = 'SCALE'; v.inputs[0].default_value = rgb(color)[:3]; L(r.outputs[0], v.inputs['Scale']); L(v.outputs[0], p.inputs['Base Color'])
    age(m, p, k)
    return m


def block(corners, z0, z1, mat, seed=1, shift=(0, 0, 0), rot=(0, 0, 0)):
    """A broken slab over a polygon: chipped edges, uneven faces."""
    from mathutils import noise
    n = len(corners); c = V3((sum(q[0] for q in corners) / n, sum(q[1] for q in corners) / n, (z0 + z1) / 2))
    V = [V3((x, y, z)) - c for z in (z0, z1) for x, y in corners]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh(V, F, mat, False, 'block')
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.bevel(b, geom=b.edges[:], offset=.035, segments=2, affect='EDGES')
    bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > .12], cuts=5, use_grid_fill=True)
    for v in b.verts:
        q = v.co * 2.3 + V3((seed * 3.7, 0, 0))
        v.co += v.co.normalized() * (.05 * noise.noise(q) + .035 * noise.noise(q * 3.1))
    b.to_mesh(o.data); b.free()
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    o.location, o.rotation_euler = c + V3(shift), [math.radians(a) for a in rot]
    return o


CALM = True
SIGNS = (((0, 0, 0, 1), (0, 1, .5, .6), (0, .3, -.45, .65)), ((-.4, 0, 0, .5), (0, .5, .4, 0), (0, .5, 0, 1)), ((-.4, .2, .4, .2), (0, 0, 0, 1), (-.4, 1, .4, .7)),
         ((-.4, 0, .4, 1), (.4, 0, 0, .5)), ((0, 0, 0, 1), (-.45, .5, 0, .85), (.45, .5, 0, .85)), ((-.35, 0, -.35, .8), (-.35, .8, .35, 1), (.35, 1, .35, .35)))


def engrave(a, d, side, out, length, n, size, color, power=7):
    """Our own small signs in a row along a blade; thinner and dimmer towards the tip."""
    for k in range(n):
        q = k / (n - 1); z = size * (1 - .35 * q); o = a + d * length * q + out
        m = shine(color, power * (1 - .6 * q))
        for x0, y0, x1, y1 in SIGNS[k % len(SIGNS)]:
            tube([o + side * x0 * z + d * y0 * z, o + side * x1 * z + d * y1 * z], .0065 * (1 - .3 * q), m, 6)


# ------------------------------------------------------------------ the pictures
@art
def equip():
    """Oathbound Blade: the steel ends at its usual length; the oath goes on as pure light."""
    stage('myth', sky=.07, dark=.25)
    h = hold(hero('solhart', 'summon', .9, face=2, glow=.35))
    bend(h, 'head', z=-14, x=6)
    camera((-.75, -3.5, 1.05), (-.22, 0, 2.62), lens=33, focus=(-.1, -.4, 2.3), f=5, roll=-14)
    o, tip = blade(h); d = (tip - o).normalized(); l = (tip - o).length
    n, wide = flat_side(h, 'sword', o, d)
    eye = V3(bpy.context.scene.camera.location) - (o + d * l * .6); eye = (eye - d * eye.dot(d)).normalized()
    twist(h, 'sword', d, math.degrees(n.angle(eye)) * (1 if n.cross(eye).dot(d) > 0 else -1))
    side = d.cross(eye).normalized(); print('wide', wide)
    engrave(o + d * .40, d, side, eye * .075, l * .50, 6, .15, '#ffb030', 7)

    def flat(x0, x1, w, mat, y):  # a blade of light, as wide as the steel, that ends in a clear point
        P = [(0, .0), (.10, .8), (.2, 1), (.72, .86), (1, 0)]
        V = [o + d * l * (x0 + (x1 - x0) * x) + side * w * z * g_ + eye * y for x, z in P for g_ in (-1, 1)]
        ob = mesh(V, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(4)], mat, False); ob.visible_shadow = False
    w = wide * .66
    flat(.72, 1.62, w, shine('#fff6dc', 9), .08)
    for q, al, z in ((1.7, .55, 3), (3.0, .3, 2)):
        plume([o + d * l * x for x in (.62, .85, 1.1, 1.4, 1.7)], [w * q * y for y in (.7, 1, 1, .8, .1)], air('#ffd98a', '#ffb850', z, al, 1.5, .3, .2), 24)
    halo(o + d * l * 1.25 + V3((0, .3, 0)), 1.1, '#ffb850', .55, 2.4)
    lamp('POINT', o + d * l * 1.35 + V3((.35, -.5, 0)), '#ffd49a', 3, size=.2)
    lamp('SPOT', (4.2, 3.6, 5), '#8fa8ff', 46, to=(0, 0, 1.8), size=.4, angle=46)
    lamp('SPOT', (-3.4, 3.4, 3.4), '#ffe0b0', 14, to=(0, 0, 2.0), size=.4, angle=46)
    lamp('AREA', (3.0, -3.6, 2.2), '#a8baff', 1.4, to=(0, 0, 2.1), size=2)
    sparks(30, (-2.2, -.6, 1.4), (1.6, 2, 5), '#ffd06a', .009, 9, 3, d, .2, 2)


@art
def smite():
    """Star of Ruin: it comes down on the strongest one. He has caught it on the shaft of his hammer, and he breaks: stone, and fire in all his cracks."""
    stage('arena', sky=.34, dark=.6)
    h = hold(hero('gorrath', 'defend', .8, face=20, size=1.06, glow=.0, tilt=(-6, -8))); plant(h, -.62, .45, 0)
    star = V3((1.02, -.22, 3.10)); away = V3((.52, .30, .80)).normalized()
    wash(mats_of(h), '#a4b6dc', 1.5, 0)                             # he is all cold stone, so that the fire is the only warm thing
    cracks(mats_of(h), '#ff5a10', 1.05, .045, 5, star - away * .2, -away, 2.0, '#2a1010')
    camera((-.05, -4.7, 1.0), (.08, .1, 2.28), lens=32, focus=(-.3, -.5, 2.4), f=5, roll=-5)
    boulder(star, .56, magma('#fff0c0', '#ff8a2a', '#5a1a08', scale=1.7, power=5, share=.62), 3)
    rays(star + V3((0, -.62, 0)), 1.45, '#ffb050')
    halo(star + V3((0, .5, 0)), 2.0, '#ff7a28', .9, 2.2); halo(star + V3((0, -.6, 0)), .62, '#fff0c8', .7, 2.2)
    side = V3((.80, 0, -.60))
    for k, (q, w, c, e) in enumerate(((0, 1.2, '#ff8a2c', '#fff0c0'), (.5, .7, '#ff4a14', '#ffb060'), (-.5, .7, '#ff4a14', '#ffb060'))):
        sweep([star - away * .1 + side * q * .7, star + away * 1.6 + side * q * .95, star + away * 4.6 + side * q * 1.6], [w * .85, w, w * .5], c, 3.2, e, seed=k + 1)
    lamp('POINT', star + V3((-.45, -.85, -.35)), '#ff9a48', 1.3, size=.3)
    lamp('AREA', (-4, -3.0, 3.4), '#a8c0ff', 6.5, to=(-.6, 0, 2.2), size=2.2)
    lamp('SPOT', (-2.8, 4.0, 5.0), '#a4b8ff', 44, to=(-.6, .3, 2.2), size=.4, angle=50)
    halo((-1.2, 6, 2.6), 5.6, '#6a84c8', 1.0, 1.2)
    st = stone_('#6a7694', .9, 1.4); g = np.random.RandomState(3)
    for k in range(22):                                             # what the star has already broken out of him
        q = star - away * g.uniform(.45, .9) + V3((g.uniform(-.2, .9), -.5 + g.normal(0, .2), g.uniform(-1.3, .3))); boulder(q, g.uniform(.05, .17), st, k + 1, .55, (1, .75, 1.2))
    sparks(34, (-2, -1, 1), (3, 3, 4), '#ff9a40', .010, 9, 6, -away, .15, 4, near=2)


@art
def mend():
    """Sacred Spring: the water leaps up on both sides of him and meets again above; it draws the sign of life, and he stands in it whole."""
    stage(None, sky=.6); backdrop('#0f5a5c', '#04161c', '#0c4048')
    camera((.5, -5.4, 1.3), (.0, 0, 2.02), lens=37, focus=(0, -.1, 2.0), f=6, roll=-4)
    water(.42, '#0c4a50', height=.05, rings=((0, .1, .07, .55, 2.6),))
    g = np.random.RandomState(7); S, mid = .098, 2.42
    heart = lambda t: V3((16 * math.sin(t) ** 3 * S * 1.04, 0, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * S + mid))
    flow = solid('#1f9c96', .05, 0, '#ffffff', 1); nt, N, L = nodes(flow); p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); p.inputs['Coat Weight'].default_value = 1
    lw, r, n, x, b, tc = (N('ShaderNode' + q) for q in ('LayerWeight', 'ValToRGB', 'TexNoise', 'Mapping', 'Bump', 'NewGeometry'))  # clear water: deep inside, white where it turns away, drawn out in threads
    lw.inputs[0].default_value = .5; e = r.color_ramp.elements; e[0].color, e[1].color = rgb('#0e5f62'), rgb('#d8fff8'); e[0].position, e[1].position = .08, .86; e.new(.5).color = rgb('#27b0a4')
    L(tc.outputs['Position'], x.inputs[0]); x.inputs['Scale'].default_value = (5, 5, 2.2); L(x.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 1.5, 3
    L(n.outputs[0], b.inputs['Height']); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .8, .12; L(b.outputs[0], p.inputs['Normal']); L(b.outputs[0], lw.inputs['Normal'])
    L(lw.outputs['Facing'], r.inputs[0]); L(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .95; flow.cycles.emission_sampling = 'NONE'
    d = bpy.data.metaballs.new('jet'); d.resolution = d.render_resolution = .045; d.threshold = .3; d.materials.append(flow); link(bpy.data.objects.new('jet', d)); beads = []
    for side in (-1, 1):
        for k in range(120):
            q = k / 119; t = side * math.pi * (1 - q) ** 1.05; c = heart(t); w = .235 - .10 * q
            e = d.elements.new(); e.co = c + V3((g.normal(0, .018), g.normal(0, .03), g.normal(0, .018))); e.radius = w * (1 + .16 * math.sin(17 * q + side) + .10 * g.normal())
            a = 21 * q + side; e = d.elements.new(); e.co = c + V3((.15 * math.cos(a), .15 * math.sin(a), .10 * math.cos(a))) * (1.2 - .5 * q); e.radius = .10 - .03 * q  # a second thread winds round it
            if k % 3 == 0 and k > 8:                                # what the bend throws off
                n = (c - V3((0, 0, mid + .1))).normalized(); beads.append((c + n * g.uniform(.16, .52) + V3((0, g.normal(0, .1), 0)), g.uniform(.02, .07)))
        P = [heart(side * math.pi * (1 - q)) + V3((0, .22, 0)) for q in np.linspace(0, 1, 9)]
        sweep(P, [.5, .7, .75, .7, .65, .6, .5, .4, .2], '#46e0cc', 1.8, '#eafffb', seed=3 + side, streak=.6, alpha=.75)
    for a in np.linspace(0, TAU, 26):                              # the foot of the jets, white with foam
        beads.append((V3((.42 * math.cos(a), .1 + .3 * math.sin(a), .47)), g.uniform(.06, .13)))
    for c, r in beads:
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=2, location=c); bpy.context.object.data.materials.append(flow); bpy.ops.object.shade_smooth()
    h = hold(hero('quarrix', 'summon', 1.3, face=-24, size=1.2, glow=.5)); plant(h, .02, 1.15, .74)
    bend(h, 'head', x=-14)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.0, depth=.5, location=(.02, 1.15, .38)); bpy.context.object.data.materials.append(stone_('#5a6a6c', .8))
    halo((0, 2.4, 2.35), 1.9, '#ffb0c4', .95, 1.3); halo((0, 5, 2.6), 5.0, '#3aa8a4', .6, 1.4)
    for k in range(9):                                              # the last drops leave him as rose light
        q = V3((g.uniform(-.8, .8), .5, 2.2 + g.uniform(0, 1.2))); w = g.uniform(.03, .055); orb(q, w, '#ff5a92', 5, '#ffd8e4'); halo(q, w * 3.4, '#ff4a86', .8, 2.2)
    lamp('SPOT', (-1.4, 4.6, 5.4), '#eafff8', 34, to=(0, .6, 2.0), size=.4, angle=50)
    lamp('AREA', (3.2, -3.8, 4.0), '#fff0e4', 3.2, to=(0, .4, 2.0), size=1.6)
    unseen(lamp('AREA', (-3.6, -2.6, 2.2), '#8ff0e4', 3.2, to=(0, .4, 1.8), size=2), .4)


@art
def burn():
    """Rain of Cinders: she conducts, and the burning drops fall at us."""
    stage('magician', sky=.3, dark=.6)
    h = hold(hero('pyrelle', 'attack', 1.4, at=(-.92, .6, 2.30), face=12, size=1.12, tilt=(10, 0), glow=.5))
    bend(h, 'head', x=14)
    for m in mats_of(h):
        k = m.name.split(':')[-1][:7]
        tint(m, .5 if k.startswith('#ff') else .8 if m.name.startswith('cloth') else .3 if m.name.startswith('skin') else 1)
    camera((.3, -4.4, 1.5), (.22, 1.0, 3.02), lens=26.5, focus=(.1, -1.7, 1.9), f=5, roll=8)
    away = V3((.55, .62, .60)).normalized()
    g = np.random.RandomState(8)
    comet((.25, -2.0, 1.78), .34, away, 3.6, '#ffb050', '#ff2a08', 3.2, 18, 2, magma('#ffe0a0', '#ff6a1a', '#0a0504', scale=4.2, power=4.5, share=.17), bare=True, mist_=.4)
    cam = bpy.context.scene.camera
    for k, (u, v, q, r) in enumerate(((-.62, -.30, 4.2, .15), (.60, -.38, 6.2, .13), (.12, .62, 7.0, .12), (.50, .72, 7.6, .11), (.80, .80, 6.6, .13), (-.82, .70, 7.2, .12), (-.86, .22, 6.6, .13), (.28, .36, 7.4, .10),
                                      (-.30, -.42, 7.0, .09), (.82, -.12, 7.4, .11), (-.15, .86, 7.8, .09), (-.55, .95, 7.4, .10), (.10, -.52, 7.8, .07), (-.80, -.08, 7.8, .08), (.36, .92, 8.0, .09))):  # places in the picture, distance, size
        p = V3(cam.location) + cam.rotation_euler.to_matrix() @ V3((u * .594, v * .679, -1)) * q
        comet(p, r, away, r * 12, '#ffb050', '#ff2a08', 4, 8, k + 4, magma('#ffe0a0', '#ff6a1a', '#0a0504', scale=1.9 / r, power=9 if q < 6.7 else 14, share=.2 if q < 6.7 else .4), bare=q < 6.7)
    for e in ('eye.L', 'eye.R'):
        q = h['rig'].matrix_world @ h['rig'].pose.bones[e].head; print('EYE', q, spot_of(h, e), spot_of(h, 'head')); q += (V3(cam.location) - q)  .normalized() * .24
        orb(q, .04, '#ff7a1a', 9, '#ffe0a0'); halo(q, .16, '#ff6a10', 1.2, 2.4)
    halo((-.4, 4.5, 4.6), 6.5, '#8f66ff', .75, 1.5)
    lamp('POINT', (.5, -1.0, 2.2), '#ff7a2a', .35, size=.4)
    lamp('AREA', (-4.6, -2.5, 4.2), '#c4b8ff', 13, to=(-1.0, .5, 3.6), size=2)
    lamp('AREA', (1.5, -3.5, 4.6), '#ffe0d0', 4, to=(-1.0, .5, 3.6), size=1.6)
    sparks(90, (-4, -1, 0), (4, 8, 8), '#ff9a40', .011, 9, 5, away, .15, 4)
    mist(.007, '#b08cff', hi=(30, 40, 14))


@art
def draw():
    """Vault of Ages: the doors open a hand's breadth, and the raven is out with two cards."""
    stage('clockwork', sky=.07, dark=.3)
    GRADE.update(bloom=.45)
    steel, gold = solid('#38445e', .32, .95), solid('#c9963c', .28, 1)
    y0 = 3.2
    for s in (-1, 1):
        R = Matrix.Translation((s * .34, y0, 2.6)) @ Matrix.Rotation(math.radians(s * 9), 4, 'Z')

        def part(rs, z0, z1, mat, a0=-90, a1=90, bev=.03):
            r0, r1 = rs; n = 72
            A = [math.radians((a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
            V = [R @ V3((s * r * math.cos(a), y, r * math.sin(a))) for y in (z0, z1) for r in (r0, r1) for a in A]
            m = n + 1; F = []
            for i in range(n):
                F += [(i, i + 1, m + i + 1, m + i), (2 * m + i, 2 * m + i + 1, 3 * m + i + 1, 3 * m + i), (i, i + 1, 2 * m + i + 1, 2 * m + i), (m + i, m + i + 1, 3 * m + i + 1, 3 * m + i)]
            F += [(0, m, 3 * m, 2 * m), (n, m + n, 3 * m + n, 2 * m + n)]
            o = mesh(V, F, mat, False)
            b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method = bev, 3, 'ANGLE'
        part((.02, 3.3), 0, .5, steel)
        for r0, r1 in ((3.0, 3.22), (2.1, 2.2), (1.0, 1.12)):
            part((r0, r1), -.12, .1, gold)
        for k in range(6):
            part((1.15, 2.08), -.07, .1, solid('#2b3650', .4, .9), -84 + 29 * k, -62 + 29 * k)
        for k in range(9):
            a = math.radians(-80 + 20 * k)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.12, location=R @ V3((s * 2.6 * math.cos(a), -.05, 2.6 * math.sin(a)))); bpy.context.object.data.materials.append(gold); bpy.ops.object.shade_smooth()
    mesh([(-.7, y0 + .7, -.8), (.7, y0 + .7, -.8), (.7, y0 + .7, 6), (-.7, y0 + .7, 6)], [(0, 1, 2, 3)], shine('#fff6e0', 9))
    for w, al, q in ((.62, .5, 4), (1.1, .25, 2.5), (1.9, .12, 1.6)):  # its edges run out to gold
        plume([(0, y0 + .55, z) for z in (-1.2, .5, 2.6, 4.6, 6.4)], [w * .5] * 5, air('#ffc050', '#ff9a20', q, al, 2.2, .3, .02), 24)
    h = hold(hero('tickit', 'attack', 1.5, face=-6, size=1.95, tilt=(34, 0)))
    plant(h, .3, -.3, .5, 'body')
    bend(h, 'head', x=-14, z=-40)
    calm(h, .35)
    camera((1.0, -4.8, 1.0), (.05, .6, 2.6), lens=32, focus=(.1, -.6, 2.6), f=3, roll=7)
    for f, rot, s in (('foot.L', (16, 24, 20), 1.0), ('foot.R', (12, -26, -12), 1.0)):
        p = spot_of(h, f)
        leafcard(p + V3((.30 if f[-1] == 'L' else -.30, -.12, -.36)), rot, s, picture('cards/back.webp', .12), bend_=.12)
    for k in range(9):
        a = V3((g_ := rnd.uniform(-.25, .25), y0, 2.4 + rnd.uniform(-2, 2.6)))
        plume([a, a + V3((g_ * 6, -5, rnd.uniform(-1, 1.6)))], [.12, .5], air('#ffd070', '#ffb040', .8, .35, 1.6, 2))
    lamp('AREA', (0, y0 - .2, 2.6), '#ffc864', 1.6, to=(0, -4, 2.2), size=1.0)
    lamp('AREA', (-4.4, -3.6, 3.6), '#9fb4ff', 5, to=(0, 0, 2.4), size=2.2)
    unseen(lamp('AREA', (3.6, -4.2, 3.6), '#ffe6c0', 6, to=(0, 0, 2.8), size=1.6), .2)
    unseen(lamp('SPOT', (2.2, -4.5, 3.2), '#ffd9a8', 7, to=(.3, -.3, 3.5), size=.3, angle=16), .1)
    sparks(80, (-2, -1, .5), (2, 3, 5), '#ffd070', .010, 9, 4, (0, -1, .2), .3, 2)
    mist(.006, '#ffd9a0', hi=(20, 25, 12))


@art
def revive():
    """Dawn of the Fallen: the sun rises behind the helmet, and one half of the statue is a warrior again."""
    stage('myth', sky=.10, dark=.3)
    h = hold(hero('heliandros', 'summon', .62, face=24, size=1.35, glow=.4)); plant(h, -.12, 0, 0)
    camera((.42, -2.95, 1.0), (.16, 0, 1.93), lens=33, focus=(.1, -.6, 1.9), f=5, roll=-5)
    dye(mats_of(h), '#c0281c')
    turned(mats_of(h), '#7c756c', (-.05, 0, 1.45), (-1, .1, -.35), soft=.05, rough=.16, scale=3.2, edge='#ff7a2a', power=6, light=.8, line=.05)
    eye = V3(bpy.context.scene.camera.location); q = spot_of(h, 'head'); D = 14.0; sun = eye + (q + V3((.06, 0, .05)) - eye).normalized() * D
    halo(sun, .165 * D, '#ffd9b4', 3.4, .3); halo(sun + V3((0, -.3, 0)), .42 * D, '#ff8a6a', .55, 2.0)
    lamp('SPOT', (1.6, 3.2, 3.4), '#ffb088', 30, to=(0, 0, 1.7), size=.3, angle=50)
    lamp('SPOT', (-2.8, 3.0, 3.2), '#ffc0a8', 22, to=(-.2, 0, 1.8), size=.3, angle=46)
    lamp('AREA', (3.2, -2.8, 2.6), '#ffc09a', 1.9, to=(.0, 0, 1.9), size=1.4)
    lamp('AREA', (-3.4, -2.8, 2.4), '#a8b4d0', 3.4, to=(-.4, 0, 1.6), size=2)
    st = stone_('#6a645c', .92, 1.5)
    for k, (x, y, z, r) in enumerate(((-.78, -1.35, 2.42, .13), (-1.0, -.8, 1.55, .15), (.62, -1.5, 2.55, .10), (-.35, -1.75, 1.30, .08), (.95, .2, 2.75, .13), (1.3, .8, 3.1, .12))):
        boulder((x, y, z), r, st, k + 2, .55, (1.25, .6, .9))
    rocks(34, (.0, .1, 2.0), 2.4, .05, .9, st, 5, away=(.9, .6, .8))


@art
def hush():
    """Bell of Silence: the great bell has spoken. The ring of sound has reached the elbow of the striker, and what it has passed is grey and stiff."""
    stage('shadow', sky=.25, dark=.4)
    o = hold(hero('onibara', 'attack', 1.25, face=-60, size=1.12, glow=.3)); plant(o, 1.5, .4, .12)
    dye(mats_of(o), '#a8a298')
    _, club = blade(o, 'club')
    top = V3((club.x + .55, club.y + .35, club.z - .30))  # under the club, a hand's breadth free
    c = V3((-.75, .9, 2.55)); elbow = spot_of(o, 'arm1.R'); r = (spot_of(o, 'arm2.R') - c).length + .12
    turned(mats_of(o), '#7a828c', spot_of(o, 'arm2.R') + V3((.02, 0, 0)), (-1, -.15, -.25), soft=.06, rough=.05, light=1.3, edge='#d8f4ff', power=6, line=.05)
    turned({m for m in bpy.data.materials if m.node_tree} - mats_of(o), '#6d747e', c, None, r, soft=.06, rough=.04, light=1.1, edge='#d8f4ff', power=5, line=.045)
    w = hold(hero('wraithel', 'attack', .6, face=24, size=.54, glow=1.6)); plant(w, top.x, top.y, 0, 'body')
    lo, hi = box_of(w); w['root'].location.z += top.z - hi.z
    bell, k = V3((-.62, 2.3, 3.55)), 1.62
    bronze = solid('#a87430', .3, .95); age(bronze, next(q for q in bronze.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), 1.3, 'metal')
    gold = solid('#e0a94e', .22, 1)
    pr = [(0, 1.32), (.18, 1.3), (.42, 1.2), (.60, 1.0), (.68, .7), (.72, .3), (.78, -.1), (.90, -.42), (1.08, -.62), (1.13, -.72), (1.06, -.76), (.94, -.6), (.74, -.2), (.6, .5), (0, .9)]
    rot = (-20, 10, 0); R = Euler([math.radians(a) for a in rot]).to_matrix()
    lathe_([(a * k, b * k) for a, b in pr], bell, rot, bronze, 160)
    for z, q, t in ((.93, .645, .03), (.80, .67, .02), (.10, .755, .03), (-.02, .775, .02), (-.50, .985, .03), (-.73, 1.12, .045)):
        tube([bell + R @ V3((q * math.cos(a), q * math.sin(a), z)) * k for a in np.linspace(0, TAU, 120)], t * k, gold, 12)
    for q in range(12):  # our signs round its belly
        a = TAU * q / 12; e = V3((math.cos(a), math.sin(a), 0)); u = R @ V3((-math.sin(a), math.cos(a), 0)); up = R @ V3((.06 * math.cos(a), .06 * math.sin(a), 1))
        for x0, y0, x1, y1 in SIGNS[q % 6]:
            tube([bell + R @ (e * (.735 + .0 * y0) + V3((0, 0, .27))) * k + (u * x + up * y) * .36 for x, y in ((x0, y0), (x1, y1))], .022, gold, 8)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.20 * k, location=bell + R @ V3((.12, 0, -.62)) * k); bpy.context.object.data.materials.append(gold); bpy.ops.object.shade_smooth()
    camera((-.05, -4.7, 1.55), (.02, 0, 1.72), lens=31.5, focus=(.6, -.6, 2.4), f=5, roll=4)
    m = bpy.data.materials.new('shell'); nt, N, L = nodes(m)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=128, ring_count=64); s = bpy.context.object; s.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    for q in list(nt.nodes): nt.nodes.remove(q)
    out, e, t, x, lw, a, y = (N('ShaderNode' + q) for q in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'AddShader', 'LayerWeight', 'Math', 'Math'))
    lw.inputs[0].default_value = .5; a.operation = 'POWER'; a.inputs[1].default_value = 11; L(lw.outputs['Facing'], a.inputs[0])
    y.operation = 'MULTIPLY'; y.inputs[1].default_value = 7; L(a.outputs[0], y.inputs[0]); L(y.outputs[0], e.inputs[1]); e.inputs[0].default_value = rgb('#a8e4ff')
    L(t.outputs[0], x.inputs[0]); L(e.outputs[0], x.inputs[1]); L(x.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'
    s.visible_shadow = s.visible_diffuse = s.visible_glossy = False
    halo((1.6, 8, 4.4), 6.5, '#9db4d8', .9, 1.4)
    lamp('SPOT', (-3.0, -2.2, 5.4), '#ffd9a0', 60, to=bell + V3((-.6, 0, -.4)), size=.5, angle=36)
    lamp('SPOT', (3.8, 3.6, 5.6), '#cfe0ff', 50, to=(1.2, 0, 2.2), size=.4, angle=50)
    lamp('AREA', (2.6, -4.2, 2.8), '#ffe2d0', 5, to=(1.2, -.2, 2.4), size=1.4)
    lamp('POINT', V3(top) + V3((-.5, -.9, -.1)), '#c8f4ff', .35, size=.3)
    mist(.004, '#a0a8b8', hi=(20, 25, 8))


@art
def gale():
    """Sundering Gale: one beat of the wings, seen from the floor, and the hidden cards are torn out of it."""
    stage('myth', sky=.09, dark=.3)
    GRADE.update(tint='#d6f2fb')
    h = hold(hero('zephrax', 'attack', .8, face=-14, size=1.3, glow=.4, tilt=(-4, 0)))
    plant(h, -.3, 1.4, 1.85)
    bend(h, 'neck1', x=8, z=8); bend(h, 'head', x=16, z=10)
    camera((.5, -4.6, .5), (0, 1.0, 3.0), lens=26, focus=(0, -.2, 2.8), f=5, roll=-8)
    q = rip(3, .5, .22, .06); back = picture('cards/back.webp', .45, dark=.95); shreds = [solid('#26408c', .5), solid('#d8b468', .4, .5), solid('#c8fff0', .5, 0, '#8dffd0', 3)]
    leafcard((.42, -2.1, 1.15), (14, -30, 26), 1.2, back, right=q, curl=-.25, bend_=.1, edge='#a8ffdc', power=14)
    leafcard((1.10, -2.0, 1.55), (-6, -4, -30), 1.2, back, left=q, curl=-.25, bend_=.1, edge='#a8ffdc', power=14)
    for p, rot, z in (((-1.75, -.4, 1.35), (40, 30, 30), .9), ((2.5, 1.2, 2.2), (-30, -40, 20), 1.0), ((-3.0, 3.4, 2.6), (60, 10, 50), 1.0), ((2.9, 4, 5.4), (20, 60, -30), 1.0)):
        leafcard(p, rot, z, back, bend_=.25, twist=.2)
    g = np.random.RandomState(9)
    for k in range(26):  # shreds out of the tear
        v = g.uniform(.05, .95); w = V3((.75 + g.uniform(-.4, .4), -1.9 + g.uniform(-.2, .8), .75 + 1.3 * v + g.normal(0, .2)))
        dd = g.uniform(.08, .2)
        mesh(
            [w + V3(q) * dd * .55 for q in (g.normal(0, 1, 3), g.normal(0, 1, 3), g.normal(0, 1, 3), g.normal(0, 1, 3))], [(0, 1, 2), (0, 2, 3)], shreds[k % 3], False)
    sweep([(-5, 4.6, 1.8), (-1.4, 4.6, 4.2), (1.2, 4.6, 5.6), (5, 4.6, 8.2)], [1.0, 3.6, 3.4, 1.4], '#9cc4bc', 1.5, '#eafff6', seed=5, streak=.3)
    halo((-.1, 4.8, 6.5), 3.0, '#c4e4dc', 1.1, 1.4)
    for k, (x, z, q) in enumerate(((-1.9, 5.3, 2.0), (2.0, 7.9, 2.1), (-3.4, 4.3, 1.4))):
        halo((x, 4.9 + .1 * k, z), q, '#a8d0c8', .7, 1.4)
    for k, (P, W, q) in enumerate((([(-2.5, .9, 3.9), (-2.1, -.8, 2.2), (-.3, -2.3, 1.05), (2.3, -2.3, .75)], [.3, .9, .75, .3], 1.5), ([(3.0, .9, 5.2), (2.3, -1.0, 3.2), (1.0, -1.75, 1.7), (-1.3, -2.0, .35)], [.3, 1.0, .8, .3], 1.3))):
        sweep(P, W, '#a8e8d4', q, '#f4fff8', seed=k + 2, streak=1.4, alpha=.45)
    lamp('SUN', (-3.4, -3.6, 5.0), '#fff4dc', 3.6, to=(0, 0, 0), size=.4)
    lamp('SPOT', (3.6, 5, 5.5), '#8fb0c8', 30, to=(0, 1.2, 3), size=.5, angle=50)
    lamp('AREA', (3.2, -3.8, 1.6), '#9ab0b8', 1.4, to=(0, 0, 2.6), size=2)
    lamp('SPOT', (3.4, -.2, 3.6), '#d8fff0', 9, to=(.8, -2.0, 1.4), size=.2, angle=40)
    lamp('SPOT', (-.6, -4.6, 2.6), '#dff4ff', 3.5, to=(.75, -2.0, 1.35), size=.3, angle=34)
    rocks(40, (0, .8, 0), 3.6, .07, 1.2, solid('#7a857f', .9), 3)
    mist(.010, '#c8fff4', hi=(20, 25, 10))


@art
def mirror():
    """Vengeful Mirror: the blow at the glass; the reflection has already left it and strikes first."""
    stage('shadow', sky=.06, dark=.3)
    GRADE.update(bloom=.45)
    c = V3((1.35, 1.2, 1.95)); F = -38
    R = Euler((0, 0, math.radians(F))).to_matrix()
    gold = solid('#6a4a2a', .3, 1)
    rim = lambda rx, rz, y=0: [c + R @ V3((rx * math.cos(a), y, rz * math.sin(a))) for a in np.linspace(0, TAU, 121)]
    for rx, rz, w in ((1.38, 2.0, .10), (1.24, 1.86, .05), (1.52, 2.14, .045)):
        tube(rim(rx, rz), w, gold, 12)
    V = [c] + rim(1.26, 1.88); mesh(V, [(0, i, i + 1) for i in range(1, 121)], solid('#16020e', .3, .2, '#ff2a9c', .09))
    a = hold(hero('shizuren', 'attack', .94, face=66, size=1.15)); plant(a, -.85, -.2, 0, 'chest')
    b = hold(hero('shizuren', 'attack', 1.0, face=-78, size=1.22)); plant(b, .85, .1, 0, 'chest')
    wash(mats_of(b), '#ff2f9e')
    camera((-.5, -5.0, 1.0), (-.05, 0, 1.75), lens=37, focus=(0, -.2, 1.9), f=3, roll=6)
    tube(rim(1.17, 1.79, -.02), .02, shine('#ff6ac0', 6), 8)
    tip = point(b, 'sword', 1.75)
    plume([point(b, 'sword', q) for q in (.1, .8, 1.5, 1.95)], [.03, .055, .05, .012], air('#ffffff', '#ffd0f0', 6, 1, .6, .2, .02), 12)
    halo(tip, .9, '#ff8ad0', 2.0, 2.6); halo(tip, .2, '#ffffff', 5, 1.6)
    for k in range(9):
        q = V3((rnd.normal(-.6, .5), -.3, rnd.normal(.2, .6))).normalized()
        plume([tip, tip + q * rnd.uniform(.4, 1.1)], [.035, .004], air('#ffffff', '#ff4ab4', 7, 1, .8, .5, .02), 8)
    g = np.random.RandomState(6); V, Fc = [], []
    for k in range(70):  # splinters of the glass
        q = c + R @ V3((g.uniform(-1.2, .9), -g.uniform(.1, 1.7), g.uniform(-1.5, 1.6))); z = g.uniform(.04, .17); i = len(V)
        E = np.array(Euler(g.uniform(0, TAU, 3)).to_matrix())
        V += [tuple(np.array(q) + E @ (np.array(v) * z)) for v in ((0, 0, 1.4), (-.45, 0, -.6), (.6, 0, -.3))]; Fc.append((i, i + 1, i + 2))
    mesh(V, Fc, solid('#ff9ad8', .08, .7, '#ff3aa8', .5), False, 'splinters')
    lamp('AREA', c + R @ V3((0, -.4, 0)), '#ff4ab4', 2.5, to=(-1.4, -1, 1.6), size=1.6)
    lamp('AREA', (-4.4, -3.4, 3.2), '#a0b8ff', 9, to=(-1, 0, 1.6), size=2)
    lamp('AREA', (2.4, -4.4, 2.6), '#ffb0e0', 5, to=(.4, 0, 1.7), size=1.6)
    mist(.010, '#ff9ae0', hi=(20, 25, 8))


@art
def pit():
    """Maw of the Deep: the light that called him down is the lantern of the one below. He falls back between the teeth."""
    stage(None)
    backdrop('#04121c', '#0a2c40', '#12506c')
    st = [stone_(c, .92, 1.5) for c in ('#46515a', '#3a444e', '#525a5e')]
    g = np.random.RandomState(12)
    nx, ny, h = 7, 7, 1.55
    G = {(i, j): ((i - 3.5) * h + (.5 * h if j % 2 else 0) + g.uniform(-.24, .24), (j - 2.6) * h + g.uniform(-.24, .24)) for i in range(nx + 1) for j in range(ny + 1)}
    for i in range(nx):
        for j in range(ny):
            C = [V3((*G[q], 0)) for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            m = sum(C, V3()) / 4; C = [m + (q - m) * .975 for q in C]
            d = math.hypot(m.x / 1.12, m.y - .55)
            if d < 1.95: continue
            k = max(0, 1 - (d - 1.95) / 1.5); a = math.atan2(m.y - .55, m.x)
            block([q[:2] for q in C], -.62, 0, st[(i * 3 + j) % 3], i * 9 + j, (.3 * k * math.cos(a), .3 * k * math.sin(a), k * g.uniform(.15, .5)),
                  (26 * k * math.sin(a) + g.normal(0, 3), -26 * k * math.cos(a) + g.normal(0, 3), g.normal(0, 4) * k))
    m = hold(hero('lanternmaw', 'attack', 1.0, size=2.2, dark=.6, glow=.3))
    m['root'].rotation_euler = (math.radians(-36), 0, math.radians(8)); m['root'].location = (.0, -1.2, -3.36)
    v = hold(hero('vectorion', 'attack', 1.15, size=1.0, glow=.35)); vanish(v, 'glow:#ffe23a', 'glow:#ffffff', 'glow:#b9f5ff')
    v['root'].rotation_euler = (Matrix.Rotation(math.radians(30), 3, 'Y') @ Matrix.Rotation(math.radians(-62), 3, 'X') @ Matrix.Rotation(math.radians(4), 3, 'Z')).to_euler()
    v['root'].location += V3((.12, -.3, 2.14)) - spot_of(v, 'hips')
    bpy.context.view_layer.update()
    for b_, x_ in (('thigh.L', -16), ('thigh.R', -34), ('shin.R', 24)):
        if b_ in v['rig'].pose.bones:
            bend(v, b_, x=x_)
    print('BONES', [b.name for b in v['rig'].pose.bones if b.name[:2] in ('th', 'sh', 'fo', 'le')])
    bpy.context.view_layer.update()
    camera((-.55, -5.2, 3.9), (.05, .3, 1.72), lens=33, focus=(.1, -.5, 2.0), f=5, roll=-5)
    ring = (spot_of(v, 'foot.L') + spot_of(v, 'foot.R')) / 2 + V3((0, .15, -.22)); T = Matrix.Rotation(math.radians(-16), 3, 'X') @ Matrix.Rotation(math.radians(8), 3, 'Y')
    lan = spot_of(m, 'flame'); halo(lan, 1.0, '#ffb04a', 2.2, 2.2); orb(lan, .13, '#ffc060', 9)
    for q, w, c, z in ((1.02, .026, '#ffd890', 6), (.90, .010, '#ffb04a', 4), (1.13, .010, '#ffb04a', 3)):
        tube([ring + T @ V3((q * math.cos(a), q * math.sin(a), 0)) for a in np.linspace(0, TAU, 140)], w, shine(c, z), 8)
    lamp('POINT', (.1, -.1, .95), '#ff4a1e', 9, size=.4)
    lamp('POINT', lan + V3((.2, -.5, .0)), '#ffc878', 4, size=.3)
    lamp('AREA', (-4, -3.4, 5.4), '#a4c8ec', 7, to=(0, 0, 1.2), size=2)
    lamp('SPOT', (2.6, 5, 5.5), '#7cb0e8', 44, to=(0, 0, 1.5), size=.4, angle=50)
    lamp('SPOT', (1.6, -4.6, 3.0), '#ffe0cc', 18, to=(.2, -.5, 2.9), size=.3, angle=24)
    halo((.2, 5, 2.4), 4.2, '#3f9cc8', .8, 1.5)  # deep water with light in it behind him
    for x, y, q in ((-1.75, -2.9, 1), (1.45, -2.9, 2)):  # dark and blurred in front
        boulder((x, y, 1.15), .42, stone_('#0c1014', .95), q, .5)
    rocks(26, (0, .4, .3), 2.6, .13, 1.4, st[0], 3)


def drape(h, color, seam, size=(6.4, 6.2), lift=(.15, 1.6), over=(0, 0), frames=26, n=120, hem=.10):
    """A heavy cloth that falls over a hero: held up along its right edge, as if the evening itself let it down. seam: the light of its hem.
    lift: how high over the top of the hero its middle and its right edge begin."""
    dg = bpy.context.evaluated_depsgraph_get(); lo, hi = box_of(h); V, F = [], []
    for o in h['body']:  # one closed skin of the hero, for the cloth to lie on
        e = o.evaluated_get(dg); me = e.to_mesh(); k = len(V); M = e.matrix_world
        V += [M @ v.co for v in me.vertices]; F += [tuple(k + i for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    b = mesh(V, F, solid('#000000')); r = b.modifiers.new('r', 'REMESH'); r.mode, r.voxel_size = 'VOXEL', .05
    bpy.context.view_layer.update(); skin = bpy.data.meshes.new_from_object(b.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(b)
    b = link(bpy.data.objects.new('skin', skin)); b.hide_render = True; b.modifiers.new('c', 'COLLISION'); b.collision.thickness_outer, b.collision.cloth_friction = .03, 18
    W, D = size; ny = int(n * D / W); V, U = [], []
    for j in range(ny + 1):
        for i in range(n + 1):
            u, v = i / n, j / ny
            V.append((over[0] + (u - .5) * W, over[1] + (v - .5) * D, hi.z + lift[0] + (lift[1] - lift[0]) * max(0, 2 * u - 1) ** 1.6 + .02 * math.sin(9 * u + 5 * v))); U.append((u, v))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(ny) for i in range(n)]
    m = solid(color, .62); nt, N, L = nodes(m); p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED')
    p.inputs['Sheen Weight'].default_value, p.inputs['Sheen Roughness'].default_value, p.inputs['Sheen Tint'].default_value = .6, .35, rgb('#aeb8ff')
    o = mesh(V, F, m, name='cloth'); uv = o.data.uv_layers.new(name='uv')
    for l in o.data.loops:
        uv.data[l.index].uv = U[l.vertex_index]
    t, s, x = N('ShaderNodeUVMap'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMix'); t.uv_map = 'uv'; L(t.outputs[0], s.inputs[0])

    def math_(op, a, b=None, clamp=False):
        q = N('ShaderNodeMath'); q.operation, q.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if v is not None:
                L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v)
        return q.outputs[0]
    near = lambda c, k: math_('MULTIPLY', math_('SUBTRACT', .5, math_('ABSOLUTE', math_('SUBTRACT', c, .5))), k)  # distance to the hem, in units
    d = math_('MINIMUM', near(s.outputs[0], W), near(s.outputs[1], D))
    k = math_('MULTIPLY', math_('SUBTRACT', hem, d), 40, True)
    x.data_type = 'RGBA'; L(k, x.inputs[0]); x.inputs[6].default_value, x.inputs[7].default_value = rgb(color), rgb('#ffcf7a'); L(x.outputs[2], p.inputs['Base Color'])
    p.inputs['Emission Color'].default_value = rgb(seam); L(math_('MULTIPLY', k, 2.6), p.inputs['Emission Strength'])
    pin = o.vertex_groups.new(name='pin'); pin.add([j * (n + 1) + i for j in range(ny + 1) for i in range(n - 2, n + 1)], 1, 'ADD')
    c = o.modifiers.new('cloth', 'CLOTH'); q = c.settings
    q.quality, q.mass, q.tension_stiffness, q.compression_stiffness, q.shear_stiffness, q.bending_stiffness, q.air_damping = 7, .5, 18, 18, 8, 1.2, 1.2
    q.vertex_group_mass = 'pin'; c.collision_settings.collision_quality, c.collision_settings.distance_min = 3, .02
    c.point_cache.frame_start, c.point_cache.frame_end = 1, frames
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); y = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    sc.frame_set(0); bpy.data.objects.remove(o); bpy.data.objects.remove(b)
    o = link(bpy.data.objects.new('cloth', y)); y.polygons.foreach_set('use_smooth', [True] * len(y.polygons))
    k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .02
    k = o.modifiers.new('s', 'SUBSURF'); k.levels = k.render_levels = 1
    return o


def rays(at, r, color, n=8):
    """A star of long thin points round a light, so that a ball of fire is a star at any size."""
    R = bpy.context.scene.camera.rotation_euler.to_matrix()
    for k in range(n):
        a = TAU * k / n + .2; l = r * (1 if k % 2 else .62); d, u = R @ V3((math.cos(a), math.sin(a), 0)), R @ V3((-math.sin(a), math.cos(a), 0))
        sweep([V3(at) + d * r * .10, V3(at) + d * l * .5, V3(at) + d * l], [r * .20, r * .11, .01], color, 5, '#ffffff', seed=k, streak=.2)


def lettered(path, width, up, mat, ink, size=.2, step=.42, seed=0, skip=0.0):
    """A strip of light with a row of signs on it (star, ring, moon, drops: nothing one could read), and two thin lines along its edges."""
    P = [V3(p) for p in path]; n = len(P); eye = bpy.context.scene.camera.location; V, F, U, way = [], [], [], [0.0]
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); u = V3(up); u = (u - d * u.dot(d)).normalized(); f = d.cross(u); f = f if f.dot(eye - p) > 0 else -f
        V += [p - u * width / 2, p + u * width / 2]; U.append((d, u, f)); way.append(way[-1] + (P[min(i + 1, n - 1)] - p).length)
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]
    o = mesh(V, F, mat, name='strip'); uv = o.data.uv_layers.new(name='uv')
    for l in o.data.loops:
        uv.data[l.index].uv = (l.vertex_index // 2 / (n - 1), l.vertex_index % 2)
    for s in (-1, 1):
        tube([p + u * s * width * .43 + f * .012 for p, (d, u, f) in zip(P, U)], .012, ink, 6)
    for k in range(int((way[-1] - skip) / step)):
        s = skip + (k + .5) * step; i = min(max(int(np.searchsorted(way, s)), 0), n - 1); (d, u, f), c = U[i], P[i]
        on = lambda x, y: c + (d * x + u * y) * size + f * .02
        kind = (k + seed) % 4
        if kind == 0:                                               # the four-pointed star that stands for a spell in this game
            mesh([on(0, 0)] + [on(math.sin(TAU * j / 8) * r, math.cos(TAU * j / 8) * r) for j, r in enumerate((1, .28) * 4)], [(0, j + 1, (j + 1) % 8 + 1) for j in range(8)], ink, False)
        elif kind == 1:
            tube([on(.62 * math.cos(a), .62 * math.sin(a)) for a in np.linspace(0, TAU, 30)], size * .13, ink, 8); mesh([on(.2 * math.cos(a), .2 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]], [tuple(range(12))], ink, False)
        elif kind == 2:
            A = np.linspace(.6, TAU - .6, 16); mesh([on(.8 * math.cos(a), .8 * math.sin(a)) for a in A] + [on(.30 + .62 * math.cos(a), .66 * math.sin(a)) for a in A[::-1]], [(j, j + 1, 30 - j, 31 - j) for j in range(15)], ink, False)
        else:
            for y in (-.6, 0, .6):
                mesh([on(.18 * math.cos(a), y + .18 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]], [tuple(range(12))], ink, False)
    return o


def burnt(color, hot, reach=.16, power=6, light=0.0, back=False):
    """For lettered(): a strip that has gone out; only its cut end still glows."""
    m = solid(color, .8); nt, N, L = nodes(m); p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED')
    t, s, r = N('ShaderNodeUVMap'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'); t.uv_map = 'uv'; L(t.outputs[0], s.inputs[0]); L(s.outputs[0], r.inputs[0])
    r.interpolation_type = 'SMOOTHSTEP'; r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = reach, power, light
    p.inputs['Emission Color'].default_value = rgb(hot); L(r.outputs[0], p.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'
    return m


@art
def deny():
    """Severed Word (trap): the rival's word came burning through the air; one dark blade has gone through it, and what lies behind the cut is ash."""
    stage(None); backdrop('#4a1226', '#12040c', '#3a0e22')
    h = hold(hero('kasaguro', 'attack', .6, face=6, size=1.95, glow=.8)); plant(h, .02, .35, -.35)
    for b in ('umb', 'canopy', 'sword', 'blade'):
        h['rig'].pose.bones[b].scale = (.001,) * 3
    bpy.context.view_layer.update()
    camera((.0, -4.9, 1.2), (.06, 0, 1.66), lens=41, focus=(0, -.6, 1.9), f=5, roll=9)
    a, b = V3((.30, -.86, 1.86)), V3((-.44, -1.35, .42))            # the blade: from his two hands down through the gap
    for q, to in (('R', a + (a - b).normalized() * .10), ('L', a + (a - b).normalized() * .34)):
        t = link(bpy.data.objects.new('goal', None)); t.location = to; c = h['rig'].pose.bones['fore.' + q].constraints.new('IK'); c.target, c.chain_count = t, 2
    d = (b - a).normalized(); s = d.cross(V3((0, -1, 0))).normalized(); n = 30; V = []
    for i in range(n):
        k = i / (n - 1); p = a + (b - a) * k + s * .10 * 4 * k * (1 - k) - s * .05; w = .20 * min(1, (1 - k) / .14) ** .7 + .002
        V += [p - s * w * .5, p + V3((0, -.035, 0)), p + s * w * .5, p + V3((0, .035, 0))]
    mesh(V, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)], solid('#120d16', .22, .9), False, 'blade')
    tube([V3(V[4 * i + 2]) + V3((0, -.01, 0)) for i in range(n)], .010, shine('#fff0f4', 7), 6)
    tube([a, a + (a - b).normalized() * .62], .045, solid('#2a1a20', .6), 12); tube([a - d * .02, a + d * .03], .13, solid('#c09a50', .3, .9), 24)
    live = shine('#ffc879', 2.6); ink = solid('#4a0818', .7)
    lettered(curve((.24, -.95, 1.50), (3.1, .3, 2.95), (.1, 0, -.35), 60), .78, (-.25, 0, 1), live, ink, .25, .52, 0, .10)
    fall = curve((-.46, -1.0, 1.22), (-2.7, -.9, .85), (0, 0, -.45), 60)
    lettered(fall, .78, (.55, -.2, 1), burnt('#8f7c88', '#ff7a4a', .12, 7), solid('#3c2f3a', .8), .25, .52, 2, .16)
    g = np.random.RandomState(8); st = solid('#a08c98', .8)
    for k in range(46):                                             # it falls to flakes
        p = fall[g.randint(12, 60)] + V3((g.normal(0, .12), g.normal(-.1, .12), -g.uniform(.1, .9))); z = g.uniform(.02, .075); R = Euler(g.uniform(0, TAU, 3)).to_matrix()
        mesh([p + R @ (V3(q) * z) for q in ((-1, -.7, 0), (.8, -1, .1), (1, .8, 0), (-.6, 1, -.1))], [(0, 1, 2, 3)], st, False)
    bend(h, 'head', x=8)
    sweep([(1.25, .1, 3.15), (1.05, -.7, 2.2), (.55, -1.2, 1.2), (-.25, -1.42, .45)], [.10, .55, .60, .12], '#ff6f92', 1.6, '#ffffff', seed=4, streak=1.4, alpha=.5)  # the way the blade has come
    halo((.1, 5, 2.7), 4.6, '#d0406a', .75, 1.4)
    lamp('AREA', (2.3, -2.2, 2.6), '#ffc27a', 3, to=(0, .2, 2.2), size=1.0)
    lamp('AREA', (-3.0, -4.4, 3.6), '#c8d4ff', 3, to=(0, .2, 2.0), size=1.6)
    lamp('SPOT', (-2.2, 4.6, 5.4), '#ff8aa8', 32, to=(0, .3, 2.2), size=.4, angle=46)
    lamp('SPOT', (2.8, 4.2, 5.0), '#ffc0a0', 22, to=(0, .3, 2.2), size=.4, angle=46)


@art
def dusk():
    """Curtain of Dusk: the evening falls over him like a heavy cloth; its last seam of gold is about to reach the ground, and only his outline is left."""
    stage(None); backdrop('#ffb868', '#141a44', '#c8607a')
    h = hold(hero('onibara', 'attack', .7, face=4, size=1.0, glow=.2)); plant(h, -.3, .4, 0)
    drape(h, '#2a3890', '#ffb040', frames=52)
    camera((-.3, -6.2, 1.0), (.0, .2, 2.05), lens=36, focus=(-.3, -.8, 2.0), f=6, roll=-4)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); bpy.context.object.data.materials.append(stone_('#2a2430', .9))
    halo((-1.2, 9, 1.8), 7, '#ffd08a', .9, 1.5)
    lamp('SPOT', (-4.5, 5, 3.2), '#ffb45a', 60, to=(-.3, .3, 1.6), size=.5, angle=50)
    lamp('SPOT', (4.5, 4, 5.5), '#8fa0ff', 34, to=(0, .3, 2.6), size=.5, angle=50)
    lamp('AREA', (-2.6, -5, 4.2), '#d8dcff', 6, to=(-.3, 0, 2.2), size=1.6)
    lamp('AREA', (2.8, -4, 1.2), '#ffcf98', 1.6, to=(-.3, 0, .8), size=1.4)


@art
def bolt():
    """Storm Needle: one white-hot needle of lightning goes down through one card on a stone table, and everything cracks from the hole."""
    stage(None); backdrop('#3c4a70', '#0c1024', '#232c50')
    top = 1.0; hit = V3((-.12, -.15, top))
    camera((.35, -4.7, 3.55), (.0, .1, 1.72), lens=35, focus=hit, f=6, roll=-5)
    st = stone_('#6a625c', .85, 1.5)
    block([(-2.7, -1.55), (2.5, -1.75), (2.9, 1.7), (-2.4, 1.9)], .55, top, st, 3)
    block([(-1.7, -1.0), (1.6, -1.1), (1.7, 1.2), (-1.6, 1.2)], -3, .6, st, 5)
    q = rip(5, .5, .10, .05); back = picture('cards/back.webp', .30, dark=1.0)
    for side in (0, 1):  # torn from the hole on, both halves lift off the stone
        leafcard(hit + V3((.05 if side else -.05, 0, .10)), (-90, 0, 20), 2.55, back, left=q if side else None, right=None if side else q, bend_=-.16, curl=-.05, edge='#cfe0ff', power=5)
    fissures((hit.x, hit.y), 2.6, '#dfe8ff', 8, .034, 6, 4, top + .035)
    fissures((hit.x, hit.y), .95, '#eef3ff', 6, .020, 11, 5, top + .20)
    sky = V3((1.25, .9, 6.2)); way = [hit, hit.lerp(sky, .30), hit.lerp(sky, .52) + V3((.10, 0, 0)), hit.lerp(sky, .56) + V3((-.07, 0, 0)), sky]
    tube(way, [.005, .020, .026, .024, .040], shine('#ffffff', 14), 12)
    for w, a in ((.045, .30), (.085, .10)):
        tube(way, [w * .3, w, w, w, w * 1.4], shine('#8fa8ff', 4, a), 16)
    g = np.random.RandomState(4)
    for k in range(4):
        p = way[1].lerp(way[4], g.uniform(.1, .8)); bolt_ = V3((g.choice((-1, 1)) * g.uniform(.5, 1.1), 0, -g.uniform(.2, .8)))
        spark_line(p, p + bolt_, .012, k)
    halo(hit + V3((0, -.2, .15)), .34, '#dfe8ff', 1.6, 2.4); halo((1.0, 4, 4.6), 4.4, '#8ea6ea', .6, 1.5)
    lamp('POINT', hit + V3((.1, -.25, .75)), '#dfe6ff', .55, size=.10)
    lamp('SPOT', (2.6, 3.4, 5.5), '#aebcff', 26, to=(0, 0, 1), size=.4, angle=50)
    lamp('AREA', (-3.2, -3.8, 4.2), '#ffe6cc', 5, to=(0, 0, 1), size=1.6)
    from art_signs import smoke
    for x, y, z, w, k in ((-2.6, 5.5, 4.6, 6.5, 1.2), (3.0, 6.0, 5.0, 6.0, 4.1), (-.2, 7.5, 2.0, 9.0, 7.7)):     # the storm it comes from
        smoke((x, y, z), w, w * .62, '#1c2342', '#6f82b8', .55, .9, k, 1.8, .40)
    rocks(30, hit, 1.7, .07, 1.5, st, 3, top)
    sparks(40, (-1.4, -1.4, 1.1), (1.4, 1.2, 2.6), '#dfe8ff', .006, 6, 6, (0, 0, 1), .45, 4, near=1.5)


def spark_line(a, b, r, seed):
    """A thin side branch of a lightning (the kit's bolt() is a picture in this file)."""
    g = np.random.RandomState(seed); P = [V3(a).lerp(V3(b), t) + V3(g.normal(0, .06, 3)) * (0 < t < 1) for t in np.linspace(0, 1, 8)]
    tube(P, [r * (1 - .8 * i / 7) for i in range(8)], shine('#e8f0ff', 9), 6)
