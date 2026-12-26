"""Hallowed Ground, one picture for every deck: a small monster stands on its home ground, and the place itself forms the boss.
  /opt/blender-venv/bin/python blender/art.py field_dragon [...] [draft=1 out=build/art]
The function named like the deck builds the place, its light and the boss, each time out of something else: smoke, stars, lamps, a fossil, a
reflection. HOMES says how the picture is developed. No two places share a camera, an hour, a light or a way to show the boss.
"""
import math

from art import *
from art import GRADE, ROOT, TAU  # noqa: F401
from battle import plain, stone
from ground import Geo, fbm, molten

V3 = Vector


# ------------------------------------------------------------------ helpers
def bare(o):
    """Seen by the camera only: no shadow, no light on others."""
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


def trim(*keep):
    """Keeps only those faces of the battleground's props for which all of keep(x, y, z) hold."""
    import bmesh
    for o in bpy.data.objects:
        if o.name.startswith('prop') and o.type == 'MESH':
            b = bmesh.new(); b.from_mesh(o.data); M = o.matrix_world
            bmesh.ops.delete(b, geom=[f for f in b.faces if not all(k(*(M @ f.calc_center_median())) for k in keep)], context='FACES')
            b.to_mesh(o.data); b.free()


def stand(h, x, y, z=0.0):
    """Puts a hero so that the middle of its body is over (x, y) and its lowest point at z, wherever its clip has carried it."""
    lo, hi = box_of(h); h['root'].location += V3((x - (lo.x + hi.x) / 2, y - (lo.y + hi.y) / 2, z - lo.z)); bpy.context.view_layer.update()
    return h


def nod(h, up=25, turn=0, bone='head'):
    """Lifts the head of a hero by some degrees and turns it (to its own left), whatever its clip says; the rest keeps the pose."""
    rig = h['rig']; bpy.context.view_layer.update()
    e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); keep = {b.name: b.matrix_basis.copy() for b in e.pose.bones}
    for t in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(t)
    for b in rig.pose.bones:
        b.matrix_basis = keep[b.name]
    bpy.context.view_layer.update()
    b = next((b for b in rig.pose.bones if b.name == bone), None) or next(b for b in rig.pose.bones if bone in b.name)
    back = rig.matrix_world.inverted().to_3x3() @ h['root'].matrix_world.to_3x3(); x, z = (back @ V3((1, 0, 0))).normalized(), (back @ V3((0, 0, 1))).normalized()
    R = Matrix.Rotation(math.radians(turn), 4, z) @ Matrix.Rotation(math.radians(-up), 4, x); p = Matrix.Translation(b.matrix.translation)
    b.matrix = p @ R @ p.inverted() @ b.matrix
    bpy.context.view_layer.update()
    return h


def aim(h, bone, child, to):
    """After nod(): swings one bone so that its child lies in a direction of the hero (x its left, -y before it, z up)."""
    rig = h['rig']; b, c = rig.pose.bones[bone], rig.pose.bones[child]
    d = (rig.matrix_world.inverted().to_3x3() @ h['root'].matrix_world.to_3x3() @ V3(to)).normalized(); p = Matrix.Translation(b.matrix.translation)
    b.matrix = p @ (c.matrix.translation - b.matrix.translation).rotation_difference(d).to_matrix().to_4x4() @ p.inverted() @ b.matrix; bpy.context.view_layer.update()
    return h


def without(h, bone):
    """Takes away the part of a body that hangs on one bone (a puddle, a prop)."""
    import bmesh
    for o in h['body']:
        k = o.vertex_groups.find(bone)
        if k >= 0:
            b = bmesh.new(); b.from_mesh(o.data); lay = b.verts.layers.deform.active
            bmesh.ops.delete(b, geom=[v for v in b.verts if v[lay].get(k, 0) > .5], context='VERTS'); b.to_mesh(o.data); b.free()
    return h


def geo(g, mat, smooth=True, sharp=None):
    o = mesh(g.v, g.f, mat, smooth)
    if sharp:
        o.data.set_sharp_from_angle(angle=math.radians(sharp))
    return o


def terrain(f, mat, x=(-8, 8), y=(-6, 12), n=160):
    """A sheet of ground whose height is f(x, y) for whole arrays."""
    X, Y = np.meshgrid(np.linspace(*x, n), np.linspace(*y, n))
    g = Geo(); g.grid(np.stack([X, Y, f(X, Y)], -1))
    return geo(g, mat)


def bumps(X, Y, k=1.0, seed=0, n=4):
    return fbm(np.stack([X * k, Y * k, X * 0 + seed], -1).astype(np.float32), n, seed)


def shape(h, core, rim, eyes=None, eye_power=6, fade=None, p=2.2, side=None, power=1.0, alpha=1.0, stars=None):
    """A hero becomes a shape of haze: flat colour, a soft bright edge (stronger towards side), glowing eyes, dissolving downwards
    between the two heights in fade. stars: a colour, for a body made of night sky."""
    for m in {s.material for o in h['body'] for s in o.material_slots if s.material}:
        nt, N, L = nodes(m)
        kind = m.name.split(':')[0].split('|')[0].split('.')[0]
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out, e, lw, g, x = (N('ShaderNode' + s) for s in ('OutputMaterial', 'Emission', 'LayerWeight', 'NewGeometry', 'Mix'))
        x.data_type = 'RGBA'; x.inputs[6].default_value, x.inputs[7].default_value = rgb(core), rgb(rim)
        lw.inputs[0].default_value = .5
        q = N('ShaderNodeMath'); q.operation = 'POWER'; L(lw.outputs['Facing'], q.inputs[0]); q.inputs[1].default_value = p
        fac = q.outputs[0]
        if side:
            d, s, k = N('ShaderNodeVectorMath'), N('ShaderNodeMapRange'), N('ShaderNodeMath')
            d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = V3(side).normalized(); L(g.outputs['Normal'], d.inputs[0])
            s.inputs['From Min'].default_value, s.inputs['From Max'].default_value, s.inputs['To Min'].default_value = -.2, .8, .06
            L(d.outputs['Value'], s.inputs['Value']); k.operation = 'MULTIPLY'; L(fac, k.inputs[0]); L(s.outputs[0], k.inputs[1]); fac = k.outputs[0]
        L(fac, x.inputs[0]); L(x.outputs[2], e.inputs[0]); e.inputs[1].default_value = power
        if eyes and kind == 'glow':
            for l in list(e.inputs[0].links):
                nt.links.remove(l)
            e.inputs[0].default_value, e.inputs[1].default_value = rgb(eyes), eye_power
        surf = e.outputs[0]
        if stars:
            c, vo, r, e2, ad = N('ShaderNodeTexCoord'), N('ShaderNodeTexVoronoi'), N('ShaderNodeMapRange'), N('ShaderNodeEmission'), N('ShaderNodeAddShader')
            L(g.outputs['Position'], vo.inputs['Vector']); vo.inputs['Scale'].default_value = 5.5
            r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .05, .16, 7, 0
            L(vo.outputs['Distance'], r.inputs['Value']); L(r.outputs[0], e2.inputs[1]); e2.inputs[0].default_value = rgb(stars)
            L(surf, ad.inputs[0]); L(e2.outputs[0], ad.inputs[1]); surf = ad.outputs[0]
        if fade or alpha < 1:
            s, r, t, y = N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader')
            L(g.outputs['Position'], s.inputs[0]); L(s.outputs['Z'], r.inputs['Value'])
            r.interpolation_type = 'SMOOTHSTEP'
            r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = fade or (-99, -98)
            r.inputs['To Max'].default_value = alpha
            L(r.outputs[0], y.inputs[0]); L(t.outputs[0], y.inputs[1]); L(surf, y.inputs[2]); surf = y.outputs[0]
        L(surf, out.inputs[0])
        m.cycles.emission_sampling = 'NONE'
    for o in h['body']:
        bare(o)
    return h


def caster(h):
    """A hero of whom only the shadow is there."""
    for o in h['body']:
        o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    return h


def only(light, lights=None, shades=None):
    """This lamp shines on these objects only / only these objects throw shadows in its light."""
    for objs, key in ((lights, 'receiver_collection'), (shades, 'blocker_collection')):
        if objs is not None:
            c = bpy.data.collections.new(key)
            for o in objs:
                c.objects.link(o)
            setattr(light.light_linking, key, c)
    return light


def shaft(a, b, r0, r1, color, power=.6, soft=1.6):
    """A ray of light in the air: brightest at a, gone at b. Call it after camera()."""
    a, b, eye = V3(a), V3(b), bpy.context.scene.camera.location
    s = (b - a).cross((a + b) / 2 - eye).normalized()
    o = mesh([a - s * r0, a + s * r0, b + s * r1, b - s * r1], [(0, 1, 2, 3)], shine(color, power), False, 'shaft')
    uv = o.data.uv_layers.new(name='uv')
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    nt, N, L = nodes(o.data.materials[0])
    e, out = next(n for n in nt.nodes if n.type == 'EMISSION'), next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    c, x, w, k, f, t, ad = (N('ShaderNode' + n) for n in ('TexCoord', 'SeparateXYZ', 'Math', 'Math', 'Math', 'BsdfTransparent', 'AddShader'))
    L(c.outputs['UV'], x.inputs[0])
    w.operation = 'PINGPONG'; w.inputs[1].default_value = .5; L(x.outputs['X'], w.inputs[0])
    k.operation = 'POWER'; k.inputs[1].default_value = soft; L(w.outputs[0], k.inputs[0])
    f.operation = 'MULTIPLY_ADD'; f.inputs[1].default_value, f.inputs[2].default_value = -1, 1; L(x.outputs['Y'], f.inputs[0])
    z = N('ShaderNodeMath'); z.operation = 'MULTIPLY'; L(k.outputs[0], z.inputs[0]); L(f.outputs[0], z.inputs[1])
    q = N('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = power * 2 ** soft; L(z.outputs[0], q.inputs[0])
    L(q.outputs[0], e.inputs[1]); L(t.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs[0])
    return bare(o)


def disc(at, r, color, power=1.5, spots=None, rough=.35):
    """A moon or a sun: a flat round light that faces the camera, with pale seas. Call it after camera()."""
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=r, fill_type='NGON', location=at)
    o = bpy.context.object; o.rotation_euler = bpy.context.scene.camera.rotation_euler
    m = shine(color, power); o.data.materials.append(m)
    if spots:
        nt, N, L = nodes(m); e = next(n for n in nt.nodes if n.type == 'EMISSION')
        c, n, r2 = N('ShaderNodeTexCoord'), N('ShaderNodeTexNoise'), N('ShaderNodeValToRGB')
        L(c.outputs['Object'], n.inputs['Vector']); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 2.2 / r, 8
        r2.color_ramp.elements[0].position, r2.color_ramp.elements[1].position = .5 - rough / 2, .5 + rough / 2
        r2.color_ramp.elements[0].color, r2.color_ramp.elements[1].color = rgb(spots), rgb(color)
        L(n.outputs['Fac'], r2.inputs[0]); L(r2.outputs[0], e.inputs[0])
    return bare(o)


def puffs(spots, mat, seed=1, rough=.22):
    """Clouds: blobs at (x, y, z, size)."""
    g = Geo()
    for k, (x, y, z, s) in enumerate(spots):
        g.blob((x, y, z), (s * 1.25, s * .8, s * .75), seed + k, rough, 18, 1.5)
    return geo(g, mat)


def haze_sheet(y, z, w, h, color, alpha=.6, seed=1, scale=.6):
    """A standing veil of mist with soft edges, across the picture at depth y."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, z), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.scale = (w, h, 1)
    m = shine(color, 1.0, .5); o.data.materials.append(m)
    nt, N, L = nodes(m)
    x = next(n for n in nt.nodes if n.type == 'MIX_SHADER')
    c, sp, k, no, mu = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMath'), N('ShaderNodeTexNoise'), N('ShaderNodeMath')
    g = N('ShaderNodeNewGeometry')
    L(c.outputs['UV'], sp.inputs[0]); k.operation = 'PINGPONG'; k.inputs[1].default_value = .5; L(sp.outputs['Y'], k.inputs[0])
    ad = N('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY'; ad.inputs[1].default_value = (.5, 1, 1.4); L(g.outputs['Position'], ad.inputs[0])
    L(ad.outputs[0], no.inputs['Vector']); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = scale, 5
    r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = .35, .7; L(no.outputs['Fac'], r.inputs['Value'])
    mu.operation = 'MULTIPLY'; L(k.outputs[0], mu.inputs[0]); L(r.outputs[0], mu.inputs[1])
    q = N('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = 2 * alpha; q.use_clamp = True; L(mu.outputs[0], q.inputs[0]); L(q.outputs[0], x.inputs[0])
    return bare(o)


def blades(n, at, r, h, mat, seed=1, w=.035, bend=.5):
    """Grass: thin bent leaves standing round a point."""
    q, V, F = np.random.RandomState(seed), [], []
    for _ in range(n):
        a, d, t = q.uniform(0, TAU), r * q.uniform(0, 1) ** .5, q.uniform(0, TAU)
        x, y, hh = at[0] + d * math.cos(a), at[1] + d * math.sin(a), h * q.uniform(.5, 1.1)
        i, b = len(V), bend * hh * q.uniform(.2, 1)
        for s in (0, .35, .7, 1):
            cx, cy, ww = x + b * s * s * math.cos(t), y + b * s * s * math.sin(t), w * (1 - s) + .002
            V += [(cx - ww * math.sin(t), cy + ww * math.cos(t), at[2] + hh * s), (cx + ww * math.sin(t), cy - ww * math.cos(t), at[2] + hh * s)]
        F += [(i + 2 * k, i + 2 * k + 1, i + 2 * k + 3, i + 2 * k + 2) for k in range(3)]
    return mesh(V, F, mat)


def frozen(h, keep=False):
    """The hero as it stands, as one lump of triangles in the world: points, triangles, their colours, which of them glow. The hero itself goes away."""
    dg = bpy.context.evaluated_depsgraph_get(); V, F, C, G, n = [], [], [], [], 0
    pics = {}
    for o in h['body']:
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); M = np.array(e.matrix_world)
        V.append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', t); F.append(t.reshape(-1, 3) + n); n += len(co) // 3
        lo = np.empty(len(t), int); me.loop_triangles.foreach_get('loops', lo); mi = np.empty(len(t) // 3, int); me.loop_triangles.foreach_get('material_index', mi)
        col = np.full((len(t) // 3, 3), .5)
        uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[lo].reshape(-1, 3, 2).mean(1)
        for k, s in enumerate(o.material_slots):
            nt = s.material.node_tree; im = next((q.image for q in nt.nodes if q.type == 'TEX_IMAGE' and q.image and q.image.colorspace_settings.name == 'sRGB'), None)
            pick = mi == k
            if s.material.name.startswith('glow:#'):
                col[pick] = rgb(s.material.name[5:12])[:3]
            elif im:
                if im.name not in pics:
                    a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); pics[im.name] = a.reshape(im.size[1], im.size[0], 4)
                a = pics[im.name]; q = uv[pick] % 1; col[pick] = a[(q[:, 1] * (a.shape[0] - 1)).astype(int), (q[:, 0] * (a.shape[1] - 1)).astype(int), :3] ** 2.2
        C.append(col); G.append(np.isin(mi, [k for k, s in enumerate(o.material_slots) if s.material.name.startswith('glow')])); e.to_mesh_clear()
    if not keep:
        for o in h['body'] + h['fx'] + [h['rig'], h['root']]:
            bpy.data.objects.remove(o)
    return tuple(np.concatenate(q) for q in (V, F, C, G))


def cut(lump, z):
    """Without everything that lies below height z."""
    V, F, C, G = lump; k = V[F][:, :, 2].min(1) > z
    return V, F[k], C[k], G[k]


def plus(lump, spots, seed=1):
    """With round lumps added at (x, y, z, size), to melt into the cloud."""
    g = Geo()
    for k, (x, y, z, r) in enumerate(spots):
        g.blob((x, y, z), (r, r, r * .9), seed + k, .15, 14)
    t = np.array([q for f in g.f for q in ((f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1))]); n = len(t)
    return np.concatenate([lump[0], np.array(g.v)]), np.concatenate([lump[1], t + len(lump[0])]), np.concatenate([lump[2], np.zeros((n, 3))]), np.concatenate([lump[3], np.zeros(n, bool)])


def embers(lump, color, power, grow=.1, where=None):
    """The shining parts of a lump alone (eyes, mouths, a heart), pushed out by grow so that they lie on its cloud."""
    V, F, C, G = lump; T3 = V[F[G]]
    if where:
        T3 = T3[[bool(where(*c)) for c in T3.mean(1)]]
    T3 = T3 + np.array((0, -grow, 0)); n = len(T3)
    return bare(mesh(T3.reshape(-1, 3).tolist(), np.arange(3 * n).reshape(-1, 3).tolist(), shine(color, power), False, 'embers'))


def seen(lump, wide, n):
    """A lump looked at from the front, as a grid n points across. Gives hit, depth 0..1, colour, and the size of one step when the grid is
    `wide` across; row 0 is the lowest."""
    from mathutils.bvhtree import BVHTree
    V, F, C = lump[:3]; lo, hi = V.min(0), V.max(0); s = (hi[0] - lo[0]) / n; m = int((hi[2] - lo[2]) / s) + 1
    t = BVHTree.FromPolygons(V.tolist(), F.tolist())
    hit, dep, col = np.zeros((m, n), bool), np.zeros((m, n)), np.zeros((m, n, 3))
    for j in range(m):
        for i in range(n):
            q, _, f, d = t.ray_cast(V3((lo[0] + (i + .5) * s, lo[1] - 1, lo[2] + (j + .5) * s)), V3((0, 1, 0)))
            if q is not None:
                hit[j, i], dep[j, i], col[j, i] = True, (d - 1) / (hi[1] - lo[1]), C[f]
    return hit, dep, col, wide / n


def outline(hit, tol=1.2, least=14):
    """The edges of a grid of hits as closed lines of few points (in grid steps), the longest first."""
    a = np.pad(hit, 1).astype(int); nxt = {}
    for j, i in np.argwhere(a[1:, :] != a[:-1, :]):
        p, q = (i, j + 1), (i + 1, j + 1); nxt.setdefault(p if a[j + 1, i] else q, []).append(q if a[j + 1, i] else p)
    for j, i in np.argwhere(a[:, 1:] != a[:, :-1]):
        p, q = (i + 1, j), (i + 1, j + 1); nxt.setdefault(q if a[j, i + 1] else p, []).append(p if a[j, i + 1] else q)
    loops = []
    while nxt:
        p = next(iter(nxt)); L = [p]
        while p in nxt:
            q = nxt[p].pop()
            if not nxt[p]:
                del nxt[p]
            p = q; L.append(p)
        if len(L) > least:
            loops.append(np.array(L, float) - 1)

    def thin(P):
        if len(P) < 3:
            return [P[0]]
        d = P[-1] - P[0]; l = np.linalg.norm(d); r = P - P[0]
        e = np.abs(r[:, 0] * d[1] - r[:, 1] * d[0]) / l if l > 1e-6 else np.linalg.norm(r, axis=1)
        k = int(e.argmax())
        return thin(P[:k + 1]) + thin(P[k:]) if e[k] > tol else [P[0]]
    return [np.array(thin(P)) for P in sorted(loops, key=len, reverse=True)]


def billow(p, cell, seed=0):
    """Round lumps side by side, 0..1, at points p."""
    q = p / cell; i0 = np.floor(q).astype(np.int64); best = np.full(len(p), 9.0)
    tab = np.random.RandomState(seed).rand(8192, 3)
    for d in np.ndindex(3, 3, 3):
        c = i0 + np.array(d) - 1
        o = tab[(c[:, 0] * 73856093 ^ c[:, 1] * 19349663 ^ c[:, 2] * 83492791) & 8191]
        best = np.minimum(best, ((c + o - q) ** 2).sum(1))
    return np.sqrt(np.clip(1 - best / 1.1, 0, 1))


def cloud(lump, mat, voxel=.06, puff=((.9, .30), (.4, .15), (.17, .06)), much=None, seed=0):
    """A body of smoke, steam or mist in the form of a lump: melted together, then swollen into round billows (size, height)."""
    o = mesh(lump[0], lump[1].tolist(), mat, True, 'cloud')
    md = o.modifiers.new('r', 'REMESH'); md.mode, md.voxel_size, md.use_smooth_shade = 'VOXEL', voxel, True
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    n = len(me.vertices); v, w = np.empty(n * 3), np.empty(n * 3); me.vertices.foreach_get('co', v); me.vertex_normals.foreach_get('vector', w)
    v, w = v.reshape(-1, 3), w.reshape(-1, 3)
    for k, (c, a) in enumerate(puff):
        z = np.clip((v[:, 2] - much[0]) / (much[1] - much[0]), 0, 1) if much and c > .25 else 0  # the high parts keep their form
        v = v + w * (a * (1 - .8 * z) * (billow(v, c, seed + k) - .35))[:, None]
    me.vertices.foreach_set('co', v.ravel()); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o


def vapour(color, glow=None, power=.0, soft=.35, edge=0):
    """What clouds are made of: dull, a little light passes through. edge: how far the rim dissolves into air, 0 to 1."""
    m = solid(color, 1.0); nt, N, L = nodes(m); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    p.inputs['Specular IOR Level'].default_value = 0
    t, x = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); t.inputs[0].default_value = rgb(color); x.inputs[0].default_value = soft
    L(p.outputs[0], x.inputs[1]); L(t.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs['Surface'])
    if edge:
        lw, no, r, a, tr, y, g = (N('ShaderNode' + q) for q in ('LayerWeight', 'TexNoise', 'MapRange', 'Math', 'BsdfTransparent', 'MixShader', 'NewGeometry'))
        L(g.outputs['Position'], no.inputs['Vector']); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 1.6, 7
        lw.inputs[0].default_value = .5; a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 1.1; L(no.outputs['Fac'], a.inputs[0]); L(lw.outputs['Facing'], a.inputs[2])
        r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 1.25 - .6 * edge, 1.5 - .3 * edge; L(a.outputs[0], r.inputs['Value'])
        L(r.outputs[0], y.inputs[0]); L(x.outputs[0], y.inputs[1]); L(tr.outputs[0], y.inputs[2]); L(y.outputs[0], out.inputs['Surface'])
    if glow:
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = rgb(glow), power
    return m


def steam(color, dense=3.0, seed=0.0, scale=1.0, glow=None, power=0.0):
    """Real steam that fills a closed mesh: torn by drifting noise, with gaps, thin where the body is thin."""
    m = bpy.data.materials.new('steam'); nt, N, L = nodes(m)
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out, v, g, st, a, b, r, k, q = (N('ShaderNode' + s) for s in ('OutputMaterial', 'VolumePrincipled', 'NewGeometry', 'Mapping', 'TexNoise', 'TexNoise', 'MapRange', 'Math', 'Math'))
    L(g.outputs['Position'], st.inputs[0]); st.inputs['Location'].default_value, st.inputs['Scale'].default_value, st.inputs['Rotation'].default_value = (seed, 0, 0), (1.25, 1.0, .75), (0, .5, 0)  # drawn out along the draught
    for n, sc, d, w in ((a, .95 * scale, 5, 1.4), (b, 3.2 * scale, 6, .8)):
        L(st.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Distortion'].default_value = sc, d, w
    k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = .55; L(b.outputs[0], k.inputs[0]); L(a.outputs[0], k.inputs[2])
    r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = .74, .99; L(k.outputs[0], r.inputs['Value'])
    q.operation = 'MULTIPLY'; q.inputs[1].default_value = dense; L(r.outputs[0], q.inputs[0]); L(q.outputs[0], v.inputs['Density'])
    v.inputs['Color'].default_value, v.inputs['Anisotropy'].default_value = rgb(color), .2
    if glow:
        v.inputs['Emission Color'].default_value, v.inputs['Emission Strength'].default_value = rgb(glow), power
    L(v.outputs[0], out.inputs['Volume'])
    return m


def world(power):
    next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value = power


# ------------------------------------------------------------------ the thirteen places
def dragon():
    """Caldera Nest, night, eruption: the smoke over the crater, lit from below, has the three heads of Tricoryx."""
    stage(None); backdrop('#240c0a', '#07060c', '#180a0e'); world(.35)
    camera((-.9, -5.2, .5), (.1, 0, 2.15), lens=30, focus=(0, -.4, .8), f=7, roll=-3)
    q = np.random.RandomState(4)
    L = frozen(hero('tricoryx', 'idle', .3, at=(.1, 9.0, .1), face=0, size=2.45))
    plume = [(q.normal(0, 1.3 + .10 * k), 10 + q.normal(0, .6), -1.2 + .32 * k, 1.3 + .02 * k) for k in range(18)]
    cloud(plus(cut(L, 2.6), plume), vapour('#4c4346', soft=.15, edge=.8), .042, ((1.0, .26), (.42, .17), (.2, .07), (.1, .04)), (3.5, 6.5))
    for k in range(7):  # torn wisps, drawn upwards
        x = -4.5 + 1.5 * k + q.normal(0, .4); sweep([(x, 8.2, 1.5), (x + q.normal(0, .8), 7.8, 5), (x + q.normal(.8, 1.2), 8.4, 10.5)], [1.2, 1.8, 2.6], '#7a2a18', .8, None, seed=k + 3, alpha=.55)
    embers(L, '#ffc03a', 7, .45, lambda x, y, z: z > 5.0)
    lamp('AREA', (0, 5.4, -.6), '#ff5414', 120, to=(0, 9.4, 5), size=8)
    lamp('AREA', (-9, 12, 6), '#ff4a1c', 50, to=(0, 9, 7), size=5); lamp('AREA', (8, 6, 13), '#8a94c8', 45, to=(0, 9, 7), size=5)
    halo((0, 15, 3), 13, '#e8380c', .75, 1.5)
    terrain(lambda X, Y: -1.4 + 0 * X, molten('lava', '#ffb040', '#e0380a', '#170c0b', .5, 6, .55), (-20, 20), (-5, 25), 4)
    terrain(lambda X, Y: np.maximum(.02 + .12 * bumps(X, Y, 1.4, 3) - np.clip(np.hypot(X * .8, Y * .75 + 1.5) - 2.4, 0, 9) * 1.6, -3), stone('ledge', '#1b1518', '#2f2326', .75, 2, .8), (-5, 5), (-6, 5))
    hero('quarrix', 'summon', 1.32, at=(-.1, 0, .02), face=38, size=1.15, glow=.5)
    lamp('SPOT', (.8, 5, 3), '#ff7a2a', 30, to=(0, 0, .8), size=.6, angle=50)
    lamp('AREA', (-3.6, -3.4, 2.6), '#c8ccff', 2.2, to=(0, 0, .8), size=1.6)
    sparks(40, (-4, -1, 0), (4, 7, 6), '#ff8a30', .014, 9, 3, (.3, 0, 1), .3, 4)


def constellation(h, at, wide, n=190, tol=2.4, color='#b9a8ff', star='#fff2d0', r=.045, line=.010, more=40):
    """A hero drawn in the night sky: stars of very different size, a few thin lines between them, star dust where the figure has folds."""
    hit, dep, col, s = seen(frozen(h), wide, n); g = np.random.RandomState(11)
    put = lambda q: V3((at[0] + (q[0] - n / 2) * s, at[1], at[2] + q[1] * s))
    S = []
    for P in outline(hit, tol)[:4]:
        for k, (a, b) in enumerate(zip(P, np.roll(P, -1, 0))):
            A, B = put(a), put(b); d = B - A
            if g.rand() < .8:
                S.append((A, 1.0))
            if d.length > .12 and g.rand() < .58:
                bare(tube([A + d * .10, B - d * .10], line, shine(color, 1.4, .8), 6))
    J = np.argwhere(hit & (np.abs(np.gradient(dep, axis=1)) > .06)); g.shuffle(J)
    S += [(put((i, j)), .6) for j, i in J[:more]]
    for p, z in S:
        k = min(r * z * math.exp(g.normal(0, .8)), .13); bare(orb(p, k, star, 6, '#ffffff'))
        if k > r * 1.7:
            halo(p, k * 5, color, .5, 2.4)
    k, e = Geo(), np.clip(np.abs(np.gradient(dep, axis=1)) * 5 + np.abs(np.gradient(dep, axis=0)) * 5, 0, 1)
    rim = hit & ~(np.roll(hit, 2, 0) & np.roll(hit, -2, 0) & np.roll(hit, 2, 1) & np.roll(hit, -2, 1))
    for j, i in np.argwhere(hit & ((e > .05) | rim | (g.rand(*hit.shape) < .10)) & (g.rand(*hit.shape) < .8)):
        p = put((i + .5, j + .5)) + V3((g.normal(0, .05), .1, g.normal(0, .05))); z = s * (.16 + .26 * max(e[j, i], .7 * rim[j, i])) * math.exp(g.normal(0, .45))
        k.box(p, (z, .01, z), r=0)
    bare(geo(k, shine(color, 1.7, .8), False))


def magician():
    """Tower of Hours, deep night: over the open book the stars join into the wings of the Bibliarch, and their light falls on the little one."""
    stage('magician', sky=.3, dark=.6, keep=())
    camera((.9, -5.6, 1.2), (-.05, 0, 1.75), lens=30, focus=(0, -.3, 1.0), f=8, roll=4)
    constellation(hero('bibliarch', 'idle', .3, face=0), (-2.2, 9.0, 1.7), 10.2)
    halo((-2.2, 11, 6.5), 9, '#6a48e0', .85, 1.3)
    tw, li = Geo(), Geo()  # the tower with its lit clock, far away
    x, y = 5.6, 20
    tw.lathe([(1.9, 0), (1.7, 7.2), (2.1, 7.5), (2.1, 10.6), (2.4, 10.9), (2.4, 11.2), (.05, 16.5)], (x, y, -4), 10); tw.lathe([(.6, 0), (.55, 3.6), (.8, 3.8), (.04, 6.4)], (x - 2.6, y, -1), 8)
    geo(tw, solid('#1a1240', .8, glow='#1a1240', power=.6), True, 30)
    disc((x - .15, y - 2.3, 5.1), 1.25, '#ffdf9a', 1.6); hands = Geo()
    for a, l in ((.0, 1.0), (1.05, .7)):
        hands.tube([(x - .15, y - 2.4, 5.1), (x - .15 + l * math.sin(a), y - 2.4, 5.1 + l * math.cos(a))], .07, 6)
    for k in range(12):
        a = TAU * k / 12; hands.blob((x - .15 + 1.05 * math.sin(a), y - 2.4, 5.1 + 1.05 * math.cos(a)), (.07, .05, .07), 1, 0, 6)
    geo(hands, solid('#1a1030', .8))
    for a, b in ((-.5, 1.2), (.5, 0), (-.3, -1.4)):
        li.box((x + a, y - 1.95, b), (.26, .1, .7), r=.02)
    geo(li, shine('#ffcf80', 2.0))
    page = lambda X: .42 * np.exp(-((np.abs(X) - 1.1) / .9) ** 2) - .42 * np.exp(-(X / .22) ** 2)
    ink, paper = Geo(), Geo()
    for k in range(14):  # a thick open book: many sheets, the edges a little uneven
        u = np.linspace(-2.7 - .02 * (k % 3), 2.7 + .02 * ((k + 1) % 3), 60); z = page(u) - .05 - .045 * k
        paper.grid(np.stack([np.stack([u, 0 * u + v, z], -1) for v in (-1.75 + .02 * (k % 2), 1.75)]))
    g = np.random.RandomState(2)
    for side in (-1, 1):
        for k in range(13):
            u = side * np.linspace(.42, g.uniform(1.7, 2.35), 24); v = 1.45 - k * .235
            ink.grid(np.stack([np.stack([u, 0 * u + v + q, page(u) - .035], -1) for q in (-.03, .03)]))
    geo(paper, stone('page', '#a8946c', '#d0bd94', .9, 2.0, .3, cracks=0)); geo(ink, solid('#3a2460', .7, glow='#8a5cff', power=.35))
    c = Geo(); c.box((0, 0, -1.0), (5.9, 3.9, .3), r=.08); geo(c, solid('#2a1440', .5), True, 30)
    stand(hero('morelin', 'summon', .87, face=22, size=1.62, glow=.6), -.45, -.2, .20)
    lamp('AREA', (-1.3, 6.5, 6.5), '#b4a0ff', 60, to=(-.3, 0, 1), size=4); lamp('SPOT', (-3.6, 3.5, 3.6), '#a894ff', 26, to=(-.45, 0, 1.2), size=.4, angle=40)
    lamp('AREA', (1.4, -4.6, 2.0), '#ffe0b0', 7, to=(-.5, 0, 1), size=1.6)


def fish():
    """Drowned Reef, from the sea floor: Thalgrim crosses the bright surface far above like the hull of a ship."""
    stage(None); backdrop('#02142c', '#0a5a9c', '#043a68'); world(.5)
    camera((.6, -4.6, .35), (0, 0, 2.1), lens=26, focus=(0, -.3, 1.1), f=8, roll=-6)
    top = V3((.1, 12.5, 12.5))
    ripples(12.5, (.1, 12), '#86e4ff', '#04589c', 14)
    shape(hero('thalgrim', 'summon', .87, at=(.1, 9.8, 5.3), face=0, size=2.5, tilt=(-30, 0)), '#021722', '#0f5870', '#4fd8d0', .5, None, 2.8)
    for k, (a, w) in enumerate(((-1.0, .8), (-.55, .5), (.5, .6), (.95, .9))):
        d = V3((math.sin(a), -.45, -math.cos(a))); shaft(top + d * 4 + V3((0, -3, 0)), top + d * 15 + V3((0, -3, 0)), w * .4, w * 2.0, '#a8f4ff', .16)
    terrain(lambda X, Y: .10 * bumps(X, Y, .8, 2) + .03 * np.sin(X * 6 + 3 * bumps(X, Y, .5, 7)), stone('sand', '#4f7f84', '#7fa8a0', .9, 1.2, .3, cracks=0), (-14, 14), (-6, 22), 200)
    nod(stand(hero('corallance', 'summon', 1.26, face=30, size=1.42, glow=.5), -.55, -.1, -.04), 24)
    lamp('SPOT', (.6, 4, 9), '#c4faff', 70, to=(0, 0, 1), size=.4, angle=30)
    lamp('AREA', (-3.0, -3.6, 1.4), '#bff0ff', 2.4, to=(-.5, 0, 1.2), size=2)
    g, q = Geo(), np.random.RandomState(12)  # a swarm, tiny beside him
    for _ in range(46):
        a = q.uniform(0, TAU); p = np.array((4.6 * math.cos(a) + q.normal(0, .5) + .2, 8 + q.normal(0, .8), 7.6 + 2.0 * math.sin(a) + q.normal(0, .35))); z = q.uniform(.15, .27); t = V3((-math.sin(a), .2, math.cos(a) * .5)).normalized()
        g.tube([p + np.array(t) * z * k for k in (1.3, .8, .1, -.7, -1.0, -1.6)], [z * .05, z * .34, z * .42, z * .14, z * .10, z * .45], 8, .45)
    geo(g, solid('#04202c', .6))
    corals(((-2.3, .9, 1.5, '#7a2430', 1), (2.2, .6, 1.2, '#7a2430', 2), (-1.7, -2.5, .8, '#04141c', 3), (2.0, -2.4, .8, '#04141c', 4)))


def ripples(z, at, light, deep, reach):
    """The surface of the water seen from below: a net of bright lines, brightest at a point, dark far from it."""
    o = mesh([(-60, -20, z), (60, -20, z), (60, 90, z), (-60, 90, z)], [(0, 1, 2, 3)], shine(light, 1), False)
    nt, N, L = nodes(o.data.materials[0]); e = next(n for n in nt.nodes if n.type == 'EMISSION')
    g, no, ad, vo, r, x, d, f, k, a = (N('ShaderNode' + q) for q in ('NewGeometry', 'TexNoise', 'VectorMath', 'TexVoronoi', 'MapRange', 'Mix', 'VectorMath', 'MapRange', 'Math', 'Math'))
    L(g.outputs['Position'], no.inputs['Vector']); no.inputs['Scale'].default_value = .5; ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = (2, 2, 0)
    L(no.outputs['Color'], ad.inputs[0]); L(g.outputs['Position'], ad.inputs[2]); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = .5; L(ad.outputs[0], vo.inputs['Vector'])
    r.inputs['From Max'].default_value, r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .55, 1, 0; r.interpolation_type = 'SMOOTHSTEP'; L(vo.outputs['Distance'], r.inputs['Value'])
    x.data_type = 'RGBA'; x.inputs[6].default_value, x.inputs[7].default_value = rgb(deep), rgb(light); L(r.outputs[0], x.inputs[0]); L(x.outputs[2], e.inputs[0])
    d.operation = 'DISTANCE'; d.inputs[1].default_value = (at[0], at[1], z); L(g.outputs['Position'], d.inputs[0])
    f.inputs['From Max'].default_value, f.inputs['To Min'].default_value, f.inputs['To Max'].default_value = reach, 1, 0; f.interpolation_type = 'SMOOTHERSTEP'; L(d.outputs['Value'], f.inputs['Value'])
    k.operation = 'MULTIPLY'; k.inputs[1].default_value = 1.25; L(f.outputs[0], k.inputs[0]); a.operation = 'ADD'; a.inputs[1].default_value = .12; L(k.outputs[0], a.inputs[0]); L(a.outputs[0], e.inputs[1])
    return bare(o)


def corals(spots):
    """Branching corals at (x, y, height, colour, seed)."""
    for x, y, hgt, c, seed in spots:
        g, q = Geo(), np.random.RandomState(seed)

        def grow(p, d, r, l, n):
            pts = [p]
            for _ in range(4):
                d = d + q.normal(0, .16, 3) + np.array((0, 0, .08)); d /= np.linalg.norm(d); p = p + d * l / 4; pts.append(p)
            g.tube(pts, np.linspace(r, r * .72, 5), 8, smooth=3)
            if n:
                for s in (-1, 1):
                    grow(p, d + np.array((s * .75, q.normal(0, .5), .15)), r * .72, l * .78, n - 1)
        for _ in range(3):
            grow(np.array((x + q.normal(0, .08), y + q.normal(0, .08), -.1)), np.array((q.normal(0, .4), q.normal(0, .3), 1.0)), hgt * .06, hgt * .42, 4)
        geo(g, solid(c, .7))


def tech():
    """Orbital Dock, lights out: the hangar lamps go on row by row, and Tyrannode looks down from the dock gate."""
    stage(None); backdrop('#05070c', '#020308'); world(.5)
    camera((.9, -5.2, .75), (0, 0, 1.85), lens=30, focus=(-.4, -.3, 1.4), f=8, roll=4)
    POSE = ('attack', .45, (0, 0, 0), 80); h1 = hero('tyrannode', *POSE); p = spot_of(h1, 'head'); EYE = (p.x + .06, p.z - .02)
    hit, dep, col, s = seen(frozen(h1), 11.0, 160); n = hit.shape[1]; q = np.random.RandomState(2)
    X0, Z0 = -1.55, 1.7; put = lambda i, j, y=8.0: (X0 + (i - n / 2) * s, y, Z0 + j * s)
    g = Geo()
    for i in range(-14, 15):  # the hull: tall plates
        for j in range(0, 9):
            g.box((i * 1.05, 8.4 + .06 * ((i * 7 + j * 3) % 3), -1.5 + j * 1.55), (1.0, .5, 1.5), r=.05)
    geo(g, solid('#39424c', .42, .8), True, 30)
    h2 = hero('tyrannode', *POSE); lo, hi = box_of(h2); k = 11.0 / (hi.x - lo.x); hold = link(bpy.data.objects.new('hold', None))  # its body: one flat, dim, even light
    h2['root'].parent = hold; hold.scale = (k, .03, k); hold.location = (X0 - k * (lo.x + hi.x) / 2, 8.16, Z0 - k * lo.z); shape(h2, '#125a7c', '#54d4fa', None, 6, None, 1.5)
    for m in {q_.material for o in h2['body'] for q_ in o.material_slots}:  # fine lines, brightest at the head
        nt, N, L = nodes(m); e = next(q_ for q_ in nt.nodes if q_.type == 'EMISSION')
        g_, sp, w, r, f, x = (N('ShaderNode' + q_) for q_ in ('NewGeometry', 'SeparateXYZ', 'Math', 'MapRange', 'MapRange', 'Math'))
        L(g_.outputs['Position'], sp.inputs[0]); w.operation = 'PINGPONG'; w.inputs[1].default_value = .075; L(sp.outputs['Z'], w.inputs[0])
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Min'].default_value = .025, .045, .12; L(w.outputs[0], r.inputs['Value'])
        f.interpolation_type = 'SMOOTHSTEP'; f.inputs['From Min'].default_value, f.inputs['From Max'].default_value, f.inputs['To Min'].default_value, f.inputs['To Max'].default_value = Z0 + .5, Z0 + 7.2, 0.35, 3.6; L(sp.outputs['Z'], f.inputs['Value'])
        x.operation = 'MULTIPLY'; L(r.outputs[0], x.inputs[0]); L(f.outputs[0], x.inputs[1]); L(x.outputs[0], e.inputs[1])
    eye = V3((X0 - k * (lo.x + hi.x) / 2 + k * EYE[0], 7.9, Z0 - k * lo.z + k * EYE[1])); bare(orb(eye, .13, '#ff9a30', 2.5, '#ffb050')); halo(eye, .55, '#ff7a1c', .4, 2)
    fins = Geo()
    for u in np.linspace(.14, .66, 11):  # the fins on its back
        i = int(u * n); j = int(np.argwhere(hit[:, i]).max()); a, b = put(i - 4, j - 5, 8.02), put(i + 4, j - 3, 8.02); t = put(i - 5, j + 5 + 9 * math.sin(math.pi * (u - .08) / .66), 8.02); fins.v += [a, b, t]; fins.f.append(tuple(range(len(fins.v) - 3, len(fins.v))))
    geo(fins, shine('#54d4fa', 1.2), False)
    round_, bulbs, off = Geo(), Geo(), Geo()
    for P in outline(hit, 1.2)[:1]:  # round lamps of different size along its edge
        P = np.vstack([P, P[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = 0
        while t < d[-1]:
            z_ = q.choice([1.0, 1.5, 2.3], p=[.5, .35, .15]); x, z = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1]); G_ = bulbs if z_ > 1.2 else round_; p = put(x, z, 7.95); m = len(G_.v)
            G_.lathe([(.062 * z_, 0), (.056 * z_, .05), (.02 * z_, .08)], (0, 0, 0), 14); G_.v[m:] = [(p[0] + a, p[1] - c, p[2] + b) for a, b, c in G_.v[m:]]
            t += 5.0 + 3.6 * z_
    for j in range(-2, 26):  # the lamps that are still dark
        for i in range(-9, 10):
            x, z = i * 1.05 + .5, .1 + j * .52; u, v = (x - X0) / s + n / 2, (z - Z0) / s
            if not (0 <= u < n and 0 <= v < hit.shape[0] and hit[int(v), int(u)]):
                off.tube([(x - .28, 8.05, z), (x + .28, 8.05, z)], .03, 6)
    geo(round_, shine('#c4f0ff', 4)); geo(bulbs, shine('#f4fdff', 7)); geo(off, shine('#24405a', .35))
    gate = Geo()  # the dock gate, dark, before the hull
    for x in (-6.3, 4.75):
        gate.box((x, 6.4, -.2), (1.3, 1.2, 12), r=.08)
        for k in range(8):
            gate.box((x - .5 * np.sign(x), 5.9, .4 + k * 1.3), (.5, .5, .5), r=.05)
    for k in range(5):
        gate.tube([(-4.6 - .1 * k, 6.0, 9.6 + .22 * k), (0, 6.0, 8.9 + .22 * k), (5.2, 6.0, 9.7 + .22 * k)], .07, 8, smooth=8)
    geo(gate, solid('#1c222a', .5, .7), True, 30); am = Geo()
    for x in (-5.6, 4.05):
        for k in range(9):
            am.box((x, 5.75, .5 + k * 1.05), (.07, .05, .55), r=0)
    geo(am, shine('#ff9a3c', 1.6))
    h = stand(hero('apix', 'attack', .88, face=34, size=1.42, glow=.9, wear=1.6), -1.15, -.5, .12)
    for m in {q_.material for o in h['body'] for q_ in o.material_slots}:
        p = next((k for k in m.node_tree.nodes if k.type == 'BSDF_PRINCIPLED'), None)
        if p and not p.inputs['Roughness'].is_linked:
            p.inputs['Roughness'].default_value = max(p.inputs['Roughness'].default_value, .42)
    deck_ = Geo()
    for i in range(-6, 7):
        for j in range(-3, 7):
            deck_.box((i * 1.2, j * 1.2, -.2), (1.17, 1.17, .2), r=.03)
    geo(deck_, stone('deck', '#0c0f14', '#161b22', .42, 1.6, .3, cracks=0), True, 30)
    lamp('AREA', (0, 7.0, 5), '#5cd4ff', 12, to=(-.5, 0, .5), size=5)
    for p, w in (((.6, 6.4, 5), 50), ((3.0, 2.6, 3.4), 60), ((-4.2, 2.2, 3.0), 60)):
        only(lamp('SPOT', p, '#5cdcff', w, to=(-1.15, -.5, 1.2), size=.8, angle=40), h['body'])
    lamp('AREA', (-3.0, -4.0, 2.6), '#ffffff', 5.0, to=(-.75, -.4, 1.2), size=1.8)


def sports():
    """Floodlit Stadium at night: the ball comes at us, the fox behind it, and the light throws Uppercroc on the empty stand."""
    stage(None); backdrop('#101a3a', '#04060e', '#0a1026'); world(.5)
    camera((-.6, -4.9, .55), (.1, 0, 1.75), lens=28, focus=(0, -.5, 1), f=8, roll=4)
    pitch = terrain(lambda X, Y: 0 * X, turf(), (-60, 60), (-10, 7.5), 4)
    w = solid('#e8f0e0', .9); band_ring((0, 6.2), 4.2, .14, w); mesh([(-60, 6.9, .006), (60, 6.9, .006), (60, 7.04, .006), (-60, 7.04, .006)], [(0, 1, 2, 3)], w, False)
    g, st = Geo(), Geo()
    for k in range(21):  # the stand: rows of concrete, rows of seats
        y, z = 8.4 + k * .62, .8 + k * .60; g.box((0, y + .3, z - 1.6), (46, .64, 1.6), r=.03)
        for i in range(-30, 31):
            if i % 10:
                st.box((i * .52, y + .16, z), (.40, .10, .36), r=.04)
    g.box((0, 7.9, -.2), (46, .3, 1.35), r=.03)
    place = [geo(g, stone('concrete', '#8a90a4', '#a8aec0', .85, 1.4, .5, cracks=.15), True, 30), geo(st, solid('#c86a30', .5), True, 30)]
    m, lampsg = Geo(), Geo()
    for x, z, t in ((-7.6, 15.4, .25), (9.4, 14.6, -.3)):  # two masts of light
        m.tube([(x, 22.5, 3), (x, 22.5, z + 1.4)], .16, 8); m.box((x, 22.4, z - .1), (3.1, .2, 2.2), turn=t * .5, r=.03)
        for i in range(5):
            for j in range(3):
                lampsg.blob((x + (i - 2) * .56, 22.2, z + .3 + j * .66), (.21, .1, .21), 1, 0, 8)
        halo((x, 21.8, z + 1), 6.5, '#a8c4ff', .55, 1.9); shaft((x, 21.6, z + 1), (x * .25, 2, .5), .8, 4.0, '#a8c0ff', .05)
    geo(m, solid('#1a2038', .5, .6)); geo(lampsg, shine('#f0f6ff', 9))
    h = stand(hero('kitsune', 'attack', .30, face=16, size=1.7, glow=.35), -1.0, -.4)
    b = caster(hero('uppercroc', 'summon', .9, at=(1.5, .6, 0), face=80, size=2.45))
    only(lamp('SPOT', (-1.6, -22, 1.6), '#ffd8a8', 640, to=(1.6, 9, 4.6), size=.10, angle=36, blend=1.0), place + [pitch], b['body'])
    lamp('SPOT', (3.0, 5, 5.5), '#cfe0ff', 15, to=(-1, -.4, 1.2), size=.3, angle=40); lamp('SPOT', (-3.6, 4, 4.5), '#cfe0ff', 10, to=(-1, -.4, 1.2), size=.3, angle=40)
    lamp('AREA', (-2.6, -4.2, 2.2), '#ffe8d0', 2.0, to=(-1, -.4, 1.1), size=1.6)


def turf():
    """Mown grass in broad stripes."""
    m = solid('#2f6a2c', .95); nt, N, L = nodes(m); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    g, s, k, x, no, y = (N('ShaderNode' + q) for q in ('NewGeometry', 'SeparateXYZ', 'Math', 'Mix', 'TexNoise', 'Mix'))
    L(g.outputs['Position'], s.inputs[0]); k.operation = 'PINGPONG'; k.inputs[1].default_value = 1.6; L(s.outputs['Y'], k.inputs[0])
    t = N('ShaderNodeMath'); t.operation = 'GREATER_THAN'; t.inputs[1].default_value = .8; L(k.outputs[0], t.inputs[0])
    x.data_type = y.data_type = 'RGBA'; x.inputs[6].default_value, x.inputs[7].default_value = rgb('#335a3a'), rgb('#456f48'); L(t.outputs[0], x.inputs[0])
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 26, 6; L(g.outputs['Position'], no.inputs['Vector'])
    y.blend_type = 'MULTIPLY'; y.inputs[0].default_value = .8; L(x.outputs[2], y.inputs[6]); L(no.outputs['Color'], y.inputs[7])
    v = N('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs['Scale'].default_value = 1.7; L(y.outputs[2], v.inputs[0]); L(v.outputs[0], p.inputs['Base Color'])
    b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .6; L(no.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    return m


def band_ring(c, r, w, mat, z=.008, n=160):
    V = [(c[0] + q * math.cos(a), c[1] + q * math.sin(a), z) for a in (TAU * k / n for k in range(n)) for q in (r - w / 2, r + w / 2)]
    return mesh(V, [(2 * k, 2 * k + 1, (2 * k + 3) % (2 * n), (2 * k + 2) % (2 * n)) for k in range(n)], mat, False)


def myth():
    """Temple Steps, first sun: the shadow that starts at the cub's own paws climbs the temple front as Anubrax, wings spread."""
    stage('myth', sky=.13, keep=(), turn=70)
    camera((-1.2, -5.2, .75), (.1, 0, 1.75), lens=30, focus=(0, -.3, .9), f=8, roll=3)
    g = Geo()
    for k in range(9):
        g.box((0, 2.0 + k * .45 + 4, -.35 + k * .17), (30, 8, .17), r=.03)
    for j in range(10):  # the wall, block by block
        for i in range(-5, 6):
            a, b = (max(-7.2, min(7.2, (i + .5 * (j % 2) + e) * 1.62)) for e in (-.5, .5))
            if b - a > .2:
                g.box(((a + b) / 2, 9.2, 1.0 + j * .97), (b - a - .015, 1.2, .96), r=.022)
    for i in range(-9, 10):  # the frieze
        for q in (-.17, 0, .17):
            g.box((i * .88 + q, 7.42, 9.40), (.10, .10, .52), r=.015)
    for x in (-6.6, -4.9, 4.9, 6.6):
        g.lathe([(.62, 0), (.62, .3), (.46, .5), (.40, 7.6), (.62, 8.0), (.62, 8.3)], (x, 8.2, 1.0), 40, wave=lambda a, h: 1 + .05 * np.cos(a * 16))
    g.box((0, 8.5, 9.3), (16, 2.2, .7), r=.05); g.box((0, 8.5, 10.0), (17.2, 2.6, .35), r=.05)
    k = len(g.v); g.v += [(x, y, z) for y in (7.3, 9.6) for x, z in ((-8.6, 10.35), (8.6, 10.35), (0, 13.3))]; g.f += [(k, k + 1, k + 2), (k + 5, k + 4, k + 3), (k, k + 2, k + 5, k + 3), (k + 1, k + 4, k + 5, k + 2)]
    wall = geo(g, stone('marble', '#c8b08a', '#ecdcc0', .8, .8, .5, cracks=.3), True, 30)
    fl = terrain(lambda X, Y: -.02 + .015 * bumps(X, Y, 2.0, 3), stone('pave', '#8a7a78', '#a89a94', .85, 1.0, .6, cracks=.5), (-14, 14), (-7, 8), 200)
    h = nod(stand(hero('gargolet', 'attack', .28, face=26, size=1.6, glow=1.4), .50, -.1), 20)
    b = caster(hero('anubrax', 'attack', .5, at=(.35, .1, 0), face=0, size=1.72))
    s = lamp('SPOT', (2.0, -22, 1.9), '#ffa860', 520, to=(-.2, 8.6, 5.2), size=.10, angle=34, blend=1.0); only(s, [wall, fl], b['body'])
    only(lamp('SUN', (0, 0, 9), '#ffb070', 2.6, to=V3((0, 0, 9)) + V3((.75, 1, -.25)), size=.10), h['body'], h['body'])
    lamp('SPOT', (1.6, 4.5, 3.6), '#ffd08a', 16, to=(-.4, 0, 1.2), size=.3, angle=40)
    lamp('AREA', (3.4, -3, 2.4), '#8f8cff', 2.0, to=(-.3, 0, .9), size=2)


def undead():
    """Lantern Graveyard, midnight: the mist round the lantern is Charonyx in his boat."""
    stage('undead', sky=.14, dark=.35, keep=('prop',))
    camera((-1.0, -5.2, .8), (.1, 0, 2.25), lens=30, focus=(0, -.3, 1.0), f=8, roll=-3)
    h = hero('charonyx', 'defend', 1.0, at=(.9, 8.0, 1.5), face=-12, size=2.35)
    lan = spot_of(h, 'lantern')
    shape(h, '#0f4a44', '#c4ffe6', '#f4ffd8', 5, (1.6, 4.2), 1.5, (-.6, -.3, .8), 1.25)
    halo((.9, 12, 6.5), 10, '#2f9a86', .75, 1.4)
    bare(orb(lan + V3((0, -.6, -.3)), .22, '#fff0b0', 9)); halo(lan + V3((0, -.8, -.3)), 2.4, '#ffe9a0', 1.1, 2.0)
    for k, (x, z, w) in enumerate(((-1, 2.4, 1.5), (1.0, 2.0, 1.9), (3.0, 2.6, 1.3))):  # the mist he is made of, drawn along
        sweep([(x - 6, 6.6, z - .5), (x - 1, 6.4, z + .2), (x + 5, 6.8, z - .3)], [w * .7, w, w * .8], '#6fd8bc', .55, None, seed=k + 2, alpha=.6)
    terrain(lambda X, Y: .42 * np.exp(-((X * .8 + .4) ** 2 + (Y * .7) ** 2) / 1.6) - .42 + .09 * bumps(X, Y, 1.3, 5), stone('earth', '#1a2220', '#33423c', .95, 2.2, .8, .12, 0), (-14, 14), (-6, 20), 200)
    g = Geo()
    for x, y, a, z in ((-2.5, 2.2, .12, 1.25), (2.3, 1.2, -.15, 1.15), (3.4, 3.6, .1, 1.3), (-3.9, 4.6, -.08, 1.4)):  # gravestones
        c = [(.42 * z, 0), (.42 * z, .72 * z)] + [(.42 * z * math.cos(t), .72 * z + .42 * z * math.sin(t)) for t in np.linspace(0, math.pi, 12)[1:-1]] + [(-.42 * z, .72 * z), (-.42 * z, 0)]
        rows = [[(x + u * k + v * a, y + d + .10 * v, -.35 + v) for u, v in c] for d, k in ((.0, .92), (.04, 1), (.20, 1), (.24, .92))]
        g.grid(rows, (False, True), (True, True))
    geo(g, stone('grave', '#2c3836', '#51625c', .85, 2.4, .7, .10, .5), True, 40)
    hero('skullip', 'summon', 1.35, at=(-.55, 0, 0), face=44, size=1.15, glow=.7)
    lamp('SPOT', (1.2, 6, 5), '#c8ffe4', 46, to=(-.5, 0, 1), size=.4, angle=46)
    lamp('AREA', (3.6, -3.2, 2.6), '#e8fff4', 2.4, to=(-.5, 0, 1), size=1.6)
    haze_sheet(3.0, .7, 18, 2.4, '#5fae9a', .6, 2); haze_sheet(5.5, 1.6, 22, 3.4, '#3f8678', .8, 3)


def leaves(lump, n, size, mats, seed=1, out=.12):
    """A lump grown over with leaves."""
    V, F, C = lump[:3]; q = np.random.RandomState(seed); T3 = V[F]
    nor = np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]); A = np.linalg.norm(nor, axis=1); nor /= A[:, None] + 1e-12
    f = q.choice(len(F), n, p=A / A.sum()); a, b = q.rand(2, n); s = a + b > 1; a[s], b[s] = 1 - a[s], 1 - b[s]
    P = T3[f, 0] + a[:, None] * (T3[f, 1] - T3[f, 0]) + b[:, None] * (T3[f, 2] - T3[f, 0]); N_ = nor[f]
    P = P + N_ * q.uniform(-.2, 1, n)[:, None] * out
    d = q.normal(0, 1, (n, 3)) + np.array((0, 0, -.7)) + N_ * .4; d /= np.linalg.norm(d, axis=1, keepdims=True)
    w = np.cross(d, N_ + q.normal(0, .5, (n, 3))); w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9; u = np.cross(w, d)
    S = size * np.exp(q.normal(0, .3, n))[:, None]
    quad = np.stack([P - d * S * .5, P + w * S * .30 + u * S * .08, P + d * S * .62, P - w * S * .30 + u * S * .08], 1)
    if mats is None:  # the colours of the monster itself, as leaves and blossoms
        kinds = {'#4fa83d': ('#2f6a28', '#467f2c', '#234c22', '#6a9a3a'), '#6a3cc0': ('#8a6ad0', '#6a48b8'), '#ffb8d0': ('#f4b4c8',), '#d8a040': ('#c89a40',)}
        near = np.array([rgb(k)[:3] for k in kinds]); near = near / np.linalg.norm(near, axis=1, keepdims=True); c = C[f] / (np.linalg.norm(C[f], axis=1, keepdims=True) + 1e-6)
        kind = (c @ near.T).argmax(1); names = [(k, x) for k, v in enumerate(kinds.values()) for x in v]; first = [next(i for i, x in enumerate(names) if x[0] == k) for k in range(4)]; many = np.array([len(v) for v in kinds.values()])
        which = np.array(first)[kind] + (q.randint(0, 999, n) % many[kind]); mats = [vapour(x[1], soft=.45) for x in names]
    else:
        which = q.randint(0, len(mats), n)
    for k, m in enumerate(mats):
        Q = quad[which == k]; mesh(Q.reshape(-1, 3).tolist(), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(len(Q))], m, False, 'leaves')


def garden():
    """Glass Garden, the sun low behind the old tree: its crown stands dark with glowing edges, and two gaps in it are the eyes of Sylvagrand."""
    stage(None); backdrop('#c89a5c', '#26485c', '#7c8c6a'); world(.42)
    camera((.8, -5.2, .55), (0, 0, 1.75), lens=30, focus=(-.4, -.3, 1.0), f=8, roll=-3)
    L = frozen(hero('sylvagrand', 'attack', .62, at=(.7, 8.5, -3.9), face=0, size=3.4))
    leaves(L, 110000, .17, [vapour(c, soft=.62) for c in ('#1c3a1c', '#234a20', '#17301a', '#2c5a24')])
    few = L[1][L[0][L[1]][:, :, 2].mean(1) > 1.5]; pick = np.random.RandomState(3).rand(len(few)) < .5
    leaves((L[0], few[pick], L[2][:pick.sum()]), 900, .20, [vapour(c, soft=.6, glow=c, power=.25) for c in ('#ff9ac0', '#a07ae0')], 5, .3)
    embers(L, '#ffd24a', 9, .3, lambda x, y, z: z > 4.2 and abs(x - .7) < 1.5)
    halo((3.1, 58, 25), 26, '#ffb850', .42, 1.8)
    q = np.random.RandomState(9)  # the park outside, pale in the morning air
    for y, c, h_ in ((34, '#7c8a62', 5.0), (27, '#46604c', 3.0)):
        puffs([(x * 2.6 + q.normal(0, .6), y, h_ * q.uniform(.55, 1.0), q.uniform(2.2, 3.4)) for x in range(-9, 10)], shine(c, .45), 3, .30)
    d = Geo()  # the ribs of the glass house
    for k in range(9):
        a = k * math.pi / 8; t = np.linspace(0, math.pi / 2, 24); d.tube(np.stack([14 * np.cos(t) * math.cos(a), 13 + 9 * np.cos(t) * math.sin(a), 12.5 * np.sin(t)], 1), .10, 8)
    for t in (.35, .7, 1.05):
        a = np.linspace(0, math.pi, 40); d.tube(np.stack([14 * math.cos(t) * np.cos(a), 13 + 9 * math.cos(t) * np.sin(a), 0 * a + 12.5 * math.sin(t)], 1), .07, 8)
    geo(d, solid('#2f4a40', .4, .6))
    lamp('SUN', (0, 0, 9), '#ffe2a0', 9, to=V3((0, 0, 9)) + V3((-.25, -1, -.62)), size=.10)
    lamp('AREA', (9, 12, 8), '#ffd890', 90, to=(.7, 8.5, 5), size=3); lamp('AREA', (-8, 12, 7), '#ffd890', 60, to=(.7, 8.5, 4), size=3)
    h = nod(stand(hero('bramblit', 'summon', 1.49, face=26, size=1.62, glow=.3), -1.0, -.1, .0), -2, 8)
    for q, a in (('L', 1), ('R', -1)):  # both paws up, like the giant
        aim(h, 'arm1.' + q, 'arm2.' + q, (a * .8, -.25, .9)); aim(h, 'arm2.' + q, 'hand.' + q, (a * .30, -.1, 1)); h['rig'].pose.bones['arm1.' + q].scale = (1.45,) * 3
    terrain(lambda X, Y: .06 * bumps(X, Y, .8, 2) - .03, stone('soil', '#0c140a', '#16200e', .95, 2, .5, cracks=0), (-12, 12), (-6, 16))
    blades(26000, (0, 2.6, 0), 7, .34, vapour('#345c24', soft=.6), 2, .013); blades(50, (-1.7, -3.0, -.3), .5, .9, solid('#0a1c0c', .6), 3, .05); blades(50, (2.2, -2.8, -.3), .5, .9, solid('#0a1c0c', .6), 4, .05)
    lamp('AREA', (-3.4, -3.8, 2.6), '#fff0d8', 3.0, to=(-.7, 0, 1), size=1.6)


def dino():
    """Fossil Canyon, last sun: right over the little one's helmet the old sail-back in the rock opens its jaws again."""
    stage(None); backdrop('#e09060', '#2c2c58', '#c8785a'); world(.22)
    camera((-1.0, -5.2, .6), (.1, 0, 1.75), lens=30, focus=(0, -.3, .9), f=8, roll=3)
    X, Z = np.meshgrid(np.linspace(-14, 8.6, 700), np.linspace(-1.5, 14.0, 520))
    bump = lambda X, Z: .5 * bumps(X, Z * .5, .22, 4) + .04 * np.sin(Z * 4 + 5 * bumps(X, Z, .3, 9)) + .035 * bumps(X, Z, 1.6, 6) + 1.6 * np.clip(X - 7.0, 0, 9) ** 2 + .8 * np.clip(Z - 12.0 + .5 * bumps(X, Z, .5, 3), 0, 9) ** 1.5
    g = Geo(); g.grid(np.stack([X, 7.5 + bump(X, Z) + layers(X, Z), Z], -1)); geo(g, stone('cliff', '#4e3426', '#7a563e', .95, 1.0, .7, cracks=.12))
    fossil(lambda x, z: 7.60 + float(bump(np.array([[x]]), np.array([[z]]))[0, 0]), (-2.55, -1.0), 1.75)
    q = np.random.RandomState(4); far = Geo()  # beyond the mouth of the canyon: pale tables of rock
    for x, y, w, z in ((11.5, 24, 4.0, 7.2), (20, 40, 6.0, 12.0), (14.0, 44, 4.0, 9.0)):
        far.lathe([(w * 1.25, 0), (w * 1.05, z * .45), (w * .92, z * .5), (w * .88, z * .92), (w * .8, z)], (x, y, -1), 28, wave=lambda a, h: 1 + .10 * np.sin(5 * a + 1) + .06 * np.sin(11 * a))
    geo(far, solid('#b06a50', 1, glow='#c87a5c', power=.35), True, 40)
    disc((30, 90, 19.0), 3.6, '#ffe0a0', 4); halo((30, 88, 19.0), 34, '#ff9a4a', .9, 1.9)
    terrain(lambda X, Y: .08 * bumps(X, Y, .9, 2) + .02 * bumps(X, Y, 5, 8), stone('dust', '#4a3024', '#6e4a34', .95, 1.6, .8, cracks=.15), (-16, 30), (-6, 60), 300)
    rocks(26, (0, 6.2, 0), 5.5, .20, .05, stone('scree', '#4e3426', '#7a563e', .95, 2, .5, cracks=0), 7)
    nod(stand(hero('domelet', 'attack', .30, face=44, size=1.22, glow=.4), .30, -.2), 34)
    lamp('SUN', (0, 0, 9), '#ffb070', 7.5, to=V3((0, 0, 9)) + V3((-1, .30, -.30)), size=.05)
    lamp('SPOT', (3.6, 3.4, 3.2), '#ffb878', 24, to=(.2, -.2, 1.2), size=.3, angle=40)
    lamp('AREA', (-3.0, -4.4, 2.4), '#c8c4ff', 3.0, to=(.2, 0, 1.0), size=2)


def layers(X, Z):
    """Beds of sandstone, some stand out, some have crumbled away; round the skeleton the rock has been laid bare and smooth."""
    h = Z * 1.5 + .12 * X + .8 * bumps(X, Z, .16, 21) + .25 * bumps(X, Z, .8, 22); i = np.floor(h); f = h - i
    q = np.random.RandomState(6).uniform(-.42, .30, 64); a, b = q[i.astype(int) % 64], q[(i.astype(int) + 1) % 64]
    t = np.clip((f - .82) / .18, 0, 1); bed = a + (b - a) * t * t * (3 - 2 * t)
    rough = .16 * bumps(X, Z * 2.2, 1.1, 23, 5) + .07 * np.abs(bumps(X * 1.0, Z * .35, 3.0, 24, 4))
    bare_ = np.exp(-(np.clip(np.hypot((X + 1.6) / 10.5, (Z - 5.4) / 6.0) - .72, 0, 9) / .16) ** 2)
    return (bed + rough) * (1 - .93 * bare_) + .10 * bare_


def fossil(depth, at, k):
    """The skeleton of Spinarok from the side, half sunk in a wall whose surface is y = depth(x, z). It looks to the right."""
    g = Geo(); P = lambda x, z, o=.0: (at[0] + x * k, depth(at[0] + x * k, at[1] + z * k) - o, at[1] + z * k)
    bone = lambda pts, r: g.tube([P(*p) for p in pts], np.array(r) * k, 12, smooth=5)
    back = [(-4.6, 1.5), (-3.6, 1.55), (-2.6, 2.0), (-1.6, 2.6), (-.4, 3.0), (.8, 3.05), (1.8, 3.2), (2.5, 3.75)]
    B = np.array(back); t = np.linspace(0, len(B) - 1, 34); L = np.stack([np.interp(t, range(len(B)), B[:, i]) for i in (0, 1)], 1)
    for i, (x, z) in enumerate(L):  # vertebrae and the tall spines of the sail
        r = .10 + .10 * math.sin(math.pi * i / 33); g.blob(P(x, z, .04), (r * k * 1.05, r * k, r * k * 1.25), i, .12, 10)
        u = (i - 9) / 20
        if 0 <= u <= 1:
            hgt = 3.3 * math.sin(math.pi * (u * .92 + .05)) ** .8; dx = (u - .5) * 1.1
            bone([(x, z + .1), (x + dx * .5, z + hgt * .55), (x + dx, z + hgt)], (.105, .085, .06))
        elif i > 1:
            bone([(x, z), (x - .06, z + .32)], (.06, .03))
        if 12 <= i <= 27:
            s = math.sin(math.pi * (i - 11) / 18); bone([(x, z - .1), (x + .28, z - .8 * s - .1), (x + .1, z - 1.75 * s - .1)], (.075, .065, .035))
    leg = lambda p, r: bone(p, r)
    leg([(-1.3, 2.3), (-.5, 1.1), (-1.2, .1), (-.7, -.75)], (.20, .15, .12, .10)); leg([(-.7, -.75), (-.1, -.85)], (.09, .04)); leg([(-.7, -.75), (-.25, -1.02)], (.09, .04))
    leg([(1.5, 2.6), (1.75, 1.7), (2.35, 1.35)], (.13, .10, .07))
    for q in ((2.75, 1.45), (2.75, 1.2), (2.55, 1.02)):
        leg([(2.35, 1.35), q], (.06, .02))
    # the skull: long jaws, open
    leg([(2.5, 3.85), (3.0, 4.22), (3.9, 4.12), (4.6, 3.93), (5.0, 3.72)], (.24, .38, .24, .15, .17)); leg([(2.75, 3.6), (3.4, 3.15), (4.6, 2.75)], (.16, .15, .09))
    for i in range(8):
        x = 3.35 + i * .2; leg([(x, 3.98 - i * .035), (x + .02, 3.66 - i * .035)], (.05, .008))
        if i < 7:
            leg([(x, 3.25 - i * .06), (x + .03, 3.5 - i * .06)], (.045, .008))
    geo(g, stone('fossil', '#e8d4ac', '#c8a878', .7, 2.0, .4, cracks=.5))
    e = P(3.12, 4.24, .40 * k); d = Geo(); d.blob(e, (.17 * k, .10 * k, .15 * k), 1, .05, 12); d.blob(P(3.62, 4.18, .33 * k), (.12 * k, .06 * k, .07 * k), 2, .05, 10); d.blob(P(4.45, 3.97, .20 * k), (.07 * k, .04 * k, .04 * k), 3, .05, 10)
    geo(d, solid('#140804', .9)); e = P(3.12, 4.24, .54 * k); bare(orb(e, .08 * k, '#ff6a14', 4, '#ff9a3c')); halo(e, .9 * k, '#ff5a14', .7, 2.2)


def shadow():
    """Moonlit Rooftops: the cat crouches in the moonlight, and the shadow at its paws climbs the paper wall as Onibara."""
    stage(None); backdrop('#141c44', '#05060f', '#0c1230'); world(.45)
    camera((-.5, -5.0, .75), (.15, 0, 1.55), lens=30, focus=(0, -.3, .8), f=8, roll=-4)
    ox = -1.3; W = 4.1  # the wall ends right of the middle; beyond it the night, a roof, the moon
    pm = stone('paper', '#aab8e0', '#c2cdf0', .95, .7, .10, cracks=0)
    paper = mesh([(ox - 9, 6, .3), (ox + W, 6, .3), (ox + W, 6, 12), (ox - 9, 6, 12)], [(0, 1, 2, 3)], pm, False)
    g = Geo()
    for i in range(-3, 3):
        g.box((ox + W - .12 - (i + 3) * 2.45, 5.9, .2), (.24, .2, 12), r=.02)
        g.box((ox + W - 1.34 - (i + 3) * 2.45, 5.95, .2), (.05, .1, 12), r=.01)
    for j in range(6):
        g.box((ox + W - 7.3, 5.95 if j else 5.9, .25 + j * 2.15), (14.6, .1 if j else .24, .05 if j else .26), r=.01)
    frame = geo(g, solid('#0b0d1e', .6), True, 30)
    f = Geo()
    for i in range(-10, 11):
        f.box((i * .74, 1.6, -.15), (.715, 8.8, .15), r=.02)
    boards = geo(f, stone('boards', '#2a2e4a', '#3c4264', .55, 2.4, .6, cracks=.25), True, 30)
    r = Geo()  # the next roof, tile by tile
    for i in range(15):
        x = 3.6 + i * .42; r.tube([(x, 9.0, 1.55 - .02 * i), (x + .1, 10.5, 2.5), (x + .2, 12.0, 3.9)], .17, 10, smooth=4)
        r.blob((x, 8.95, 1.55 - .02 * i), (.19, .08, .19), 1, 0, 8)
    r.tube([(3.3, 12, 4.4), (5, 12, 4.05), (11, 12, 4.0)], .26, 10, smooth=5); r.tube([(3.3, 9.1, 1.5), (3.22, 10.5, 2.75), (3.3, 12, 4.5), (3.15, 12.1, 5.0)], .20, 10, smooth=5)
    geo(r, solid('#1c2450', .42)); r = Geo(); r.box((7.5, 10.5, -3), (6, 1.5, 4.4), r=.02); geo(r, solid('#0c1026', .8), True, 30)
    m = V3((13.0, 26, 17.2)); disc(m, 2.1, '#eef2ff', 2.2, '#b4c2ee'); halo(m + V3((0, .5, 0)), 6.5, '#5a78e0', .7, 1.8)
    h = stand(without(hero('inkit', 'attack', .30, face=22, size=1.85, glow=.8), 'fx_pool'), .02, -.3)
    b = caster(hero('onibara', 'idle', .3, at=(-.1, .1, 0), face=0, size=2.05))
    s = lamp('SPOT', (3.4, -22, 2.3), '#b4c6ff', 430, to=(-1.4, 6, 4.6), size=.12, angle=40, blend=.9); only(s, [paper, frame, boards], b['body'])
    lamp('SPOT', (3.8, 5.5, 5.5), '#d4deff', 34, to=(0, 0, .7), size=.3, angle=40)
    lamp('AREA', (-3.4, -3.6, 2.6), '#c0ccff', 4.0, to=(0, 0, .7), size=1.6); lamp('AREA', (2.6, -4, .6), '#ff9a5a', .8, to=(.4, 0, .9), size=1)


def candy():
    """Sugar Palace, a lake of dark berry glaze: the little one touches it, and out of the mirror looks Marchipane."""
    stage('candy', sky=1.0, dark=3.2, keep=('prop',)); trim(lambda x, y, z: z > .1 and y > 9)
    camera((.6, -8.4, .95), (.05, 0, -.95), lens=30, focus=(0, -.6, .6), f=9, roll=3)
    b = hero('torteron', 'idle', .3, at=(-1.25, 2.4, -.42), face=62, size=1.95, wear=.5, glow=1.6); b['root'].scale.z = -1.95
    m = bpy.data.materials.new('glaze'); nt, N, L = nodes(m)
    for q in list(nt.nodes):
        nt.nodes.remove(q)
    paw = (.9, -.9, 0)
    out, t, gl, x, f, g, d, w, e, h, bu = (N('ShaderNode' + s) for s in ('OutputMaterial', 'BsdfRefraction', 'BsdfGlossy', 'MixShader', 'Fresnel', 'NewGeometry', 'VectorMath', 'Math', 'MapRange', 'Math', 'Bump'))
    d.operation = 'DISTANCE'; d.inputs[1].default_value = paw; L(g.outputs['Position'], d.inputs[0])
    w.operation = 'SINE'; k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 7.5; L(d.outputs['Value'], k.inputs[0]); L(k.outputs[0], w.inputs[0])
    e.inputs['From Min'].default_value, e.inputs['From Max'].default_value, e.inputs['To Min'].default_value, e.inputs['To Max'].default_value = .3, 2.9, 1, 0; L(d.outputs['Value'], e.inputs['Value'])
    h.operation = 'MULTIPLY'; L(w.outputs[0], h.inputs[0]); L(e.outputs[0], h.inputs[1]); L(h.outputs[0], bu.inputs['Height']); bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .5, .035
    t.inputs[0].default_value = rgb('#ffe4ec'); t.inputs['IOR'].default_value = 1.05; t.inputs['Roughness'].default_value = .0; gl.inputs['Roughness'].default_value = .04; f.inputs[0].default_value = 1.16
    for q in (t, gl):
        L(bu.outputs[0], q.inputs['Normal'])
    L(f.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(gl.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0])
    o = mesh([(-30, -12, 0), (30, -12, 0), (30, 15, 0), (-30, 15, 0)], [(0, 1, 2, 3)], m, False); o.visible_shadow = o.visible_diffuse = False
    mesh([(-60, 9, -40), (60, 9, -40), (60, 9, 0), (-60, 9, 0)], [(0, 1, 2, 3)], solid('#3a0c24', 1, glow='#5a1636', power=.55), False)
    haze_sheet(8.6, 1.9, 60, 6.5, '#e8a8c4', 1.0, 4, .12)  # pale air before the palace, so that the dark beast stands out
    h = stand(hero('jellop', 'attack', .30, face=52, size=1.6, glow=.15, dark=.05), .15, 0)
    lamp('AREA', (-5, -5, -2.5), '#fff0e0', 11, to=(-.5, 2, -3), size=2.5); lamp('AREA', (5, 4, -2), '#ff9ac8', 14, to=(-.5, 1.6, -3), size=2)
    lamp('SPOT', (.8, 6, 6), '#ffe0ec', 34, to=(0, 0, .6), size=.4, angle=46)
    lamp('AREA', (-3.4, -4.4, 2.4), '#fff0e6', 4.5, to=(0, 0, .6), size=2)
    for p in ((2.6, 3.2, 3.4), (-2.8, 3.0, 3.2)):  # a thin edge of light round the dark beast
        only(lamp('SPOT', p, '#ffb8d4', 260, to=(.15, 0, .7), size=.3, angle=40), h['body'])
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            o.visible_glossy = o.visible_transmission = False


def clockwork():
    """Steam Terminus: the engine's steam rises under the station roof, and a signal lamp burns in it: the heart of Boilerheart."""
    stage(None); backdrop('#141418', '#080a10'); world(.4)
    camera((-.8, -5.2, .7), (.05, 0, 2.3), lens=30, focus=(0, -.3, 1.1), f=8, roll=3)
    q = np.random.RandomState(8)
    L = frozen(hero('boilerheart', 'attack', .85, at=(.25, 9.0, .35), face=0, size=2.2))
    plume = [(q.normal(0, .5 + .09 * k), 9.4 + q.normal(0, .4), 1.6 + .22 * k, .8 + .03 * k) for k in range(12)] + [(s * (1.2 + .62 * k) + q.normal(0, .2), 9.6 + q.normal(0, .5), 2.9 - .16 * k + q.normal(0, .35), 1.0 + q.uniform(-.35, .25)) for s in (-1, 1) for k in range(9)]
    cloud(plus(cut(L, 3.4), plume), steam('#dfe6ec', 1.9), .17, ((.7, .20), (.30, .13), (.13, .055), (.07, .025)), (3.6, 5.2), 4)
    for x, a in ((-.17, -.35), (.67, .35)):  # two burning eyes, the only solid thing in it
        p = V3((x, 5.6, 6.35)); e = orb(p, .20, '#ff6a14', 10, '#ffd870'); e.scale = (1.35, .5, .62); e.rotation_euler = (0, -a, 0); bare(e); halo(p + V3((0, -.3, 0)), .75, '#ff4a0c', .8, 2.2)
    c = L[0][L[1][L[3]]].mean(1); c = c[(np.abs(c[:, 0]) < 1.6) & (c[:, 2] > 4.2) & (c[:, 2] < 6.8)]; heart = V3((c[:, 0].mean(), 7.0, c[:, 2].mean())); f = V3((0, c[:, 1].min() - 7.6, 0))
    f = f + V3((0, -1.0, -.15)); halo(heart + f, .9, '#ff7a24', 1.5, 1.6); halo(heart + f, 2.4, '#ff3c0c', .45, 1.9); lamp('POINT', heart + V3((-.2, -2.4, 0)), '#ff5a20', 1.6, size=.4)
    lamp('AREA', (-7, 12, 9), '#ffc890', 34, to=(0, 9, 6), size=4); lamp('AREA', (7, 7, 4), '#5a9ab0', 17, to=(0, 9, 6), size=3)
    e, d = Geo(), Geo()  # the engine below it, dark, seen from the front
    ring = lambda g, r0, r1, y0, y1, z: g.grid([[(r * math.cos(a), y, z + r * math.sin(a)) for a in np.linspace(0, TAU, 48, endpoint=False)] for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))], (True, True))
    ring(e, .0, 1.15, 5.6, 9, 1.25); ring(e, .95, 1.22, 5.45, 5.75, 1.25); ring(e, .30, .42, 5.4, 5.6, 1.25)
    for k in range(12):
        a = TAU * k / 12; e.blob((1.08 * math.cos(a), 5.43, 1.25 + 1.08 * math.sin(a)), (.05, .05, .05), 1, 0, 6)
    e.lathe([(.34, 0), (.30, .5), (.46, .75), (.46, .85)], (0, 6.4, 2.3), 32); e.box((0, 5.6, -.05), (3.3, .4, .42), r=.05)
    geo(e, solid('#6a4a38', .32, .9), True, 30)
    lamp('AREA', (-3.5, 2.5, 3.5), '#ffd0a0', 9, to=(0, 5.6, 1.2), size=1.5)
    for x in (-1.2, 1.2):
        bare(orb((x, 5.3, .55), .13, '#ffc878', 6)); halo((x, 5.2, .55), .7, '#ffb050', .7, 2)
    haze_sheet(6.6, 2.6, 16, 3.4, '#8a949c', .55, 3, .5); haze_sheet(4.6, .5, 14, 1.6, '#c89a70', .35, 5, .7)
    g = Geo()
    for y in (4.5, 8, 12, 17):  # the ribs of the station roof
        a = np.linspace(-.1, math.pi + .1, 40); g.tube(np.stack([8.2 * np.cos(a), 0 * a + y, 1.5 + 8.6 * np.sin(a)], 1), .16, 8)
    for x in (-.75, .75):
        g.box((x, 5, -.12), (.12, 24, .14), r=.02)
    geo(g, solid('#3a2a22', .4, .8))
    s = Geo()
    for k in range(-5, 20):
        s.box((0, k * .62, -.26), (2.4, .26, .13), r=.02)
    geo(s, stone('sleeper', '#241a14', '#3a2a20', .9, 2, .5, cracks=.3))
    terrain(lambda X, Y: -.25 + .05 * bumps(X, Y, 3, 2), stone('ballast', '#1c1816', '#38302a', .95, 5, 1, cracks=.6), (-12, 12), (-6, 18), 220)
    hero('tickit', 'summon', .93, at=(-.8, -.3, -.12), face=20, size=1.15, glow=.7)
    lamp('SPOT', (.4, 6, 5), '#ffb468', 40, to=(0, 0, 1), size=.4, angle=46)
    lamp('AREA', (-3.4, -3.4, 2.4), '#ffe6c8', 6.0, to=(-.8, 0, .9), size=2)


def scorpion(n=64, m=48):
    """The last boss as lit windows: two open claws, the tail and its sting high above. Kinds: 1 body, 2 sting, 3 eyes, 4 shade between the parts."""
    X, Z = np.meshgrid(np.arange(n), np.arange(m)); K = np.zeros((m, n), int)
    disc_ = lambda x, z, rx, rz=None: ((X - x) / rx) ** 2 + ((Z - z) / (rz or rx)) ** 2 <= 1

    def limb(P, r0, r1):
        P = np.array(P, float); t = np.linspace(0, len(P) - 1, 90); w = np.zeros((m, n), bool)
        for q in t:
            w |= disc_(np.interp(q, range(len(P)), P[:, 0]), np.interp(q, range(len(P)), P[:, 1]), r0 + (r1 - r0) * q / (len(P) - 1))
        return w
    path = np.array([(33, 17), (39, 20), (43.5, 25.5), (44, 32), (40.5, 38), (34, 41), (27.5, 39.5)])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    for k, t in enumerate(np.linspace(0, d[-1], 9)):  # the tail, joint by joint
        x, z = np.interp(t, d, path[:, 0]), np.interp(t, d, path[:, 1]); K[disc_(x, z, 2.75 - .06 * k)] = 1
    K[limb([(26, 39), (23, 36), (22.5, 31.5)], 3.0, .6)] = 2
    for s in (-1, 1):
        f = lambda x: 31.5 + s * x
        for a, b, c in (((7, 9), (13, 9.5), (17, 1)), ((6, 7), (10.5, 6.5), (12.5, 0)), ((4, 6), (6.5, 4), (7, 0))):
            K[limb([(f(a[0]), a[1]), (f(b[0]), b[1]), (f(c[0]), c[1])], 1.0, .7)] = 1
        K[limb([(f(7), 12), (f(15), 11.5), (f(21), 15)], 1.9, 2.2)] = 1
        claw = disc_(f(23.5), 23.5, 6.6, 8.2); u, v = (X - 31.5) * s - 23.0, Z - 21.5
        claw &= ~((v > 0) & (np.abs(u + .12 * v) < .8 + .30 * v)); K[claw] = 1
    K[disc_(31.5, 11.5, 9.6, 6.6)] = 1; K[(Z == 7) & (np.abs(X - 31.5) < 6)] = 4; K[(Z == 5) & (np.abs(X - 31.5) < 4)] = 4
    for x in (27.5, 35.5):
        K[(np.abs(X - x) < 1.6) & (np.abs(Z - 12.5) < 1.6)] = 3
    return K


def arcade():
    """Last Level, a city at night: the lit windows of the skyline are Hiscorion."""
    stage(None); backdrop('#5a2f8a', '#0c1138', '#2c2a7c'); world(1.0)
    camera((1.9, -5.0, .7), (.42, 0, 1.8), lens=28.5, focus=(0, -.3, 1.1), f=8, roll=-4)
    kinds = scorpion(); hit = kinds > 0; n = hit.shape[1]; s = 11.0 / n; q = np.random.RandomState(3)
    walls, win, roofs = Geo(), {}, []
    i = -10
    while i < n + 10:  # towers, each a few windows wide
        w = q.randint(9, 15)
        if i + 8 < n and i + 8 > 0:  # the gap between two towers goes where it cuts least of him
            w = min(range(8, 20), key=lambda k: hit[:, i + k - 1].sum() if i + k - 1 < n else 0) 
        y = 8 + q.uniform(-1.4, 1.2)
        cols = [c for c in range(i, i + w) if 0 <= c < n]
        top = max([int(np.argwhere(hit[:, c]).max()) if hit[:, c].any() else 0 for c in cols] + [q.randint(8, 22)]) + q.randint(1, 4)
        walls.box(((i + (w - 1) / 2 - n / 2) * s + .25, y + .6, -1), ((w - .8) * s, 1.2, 2.2 + top * s), r=.03)
        roofs.append(((i + (w - 1) / 2 - n / 2) * s, y + .6, 1.2 + top * s, (w - .8) * s))
        for c in range(i, i + w - 1):
            for j in range(-6, top - 1):
                inn = 0 <= c < n and 0 <= j < hit.shape[0] and hit[j, c]
                k = 'off'
                if inn:
                    k = ('', 'cyan', 'pink', 'gold', 'dark')[kinds[j, c]]
                elif q.rand() < .10:
                    k = 'dim'
                win.setdefault(k, Geo()).box(((c + .5 - n / 2) * s + .25, y - .02, 1.1 + j * s), (s * .66, .05, s * .72), r=0)
        i += w
    print({k: len(v.v) // 8 for k, v in win.items()})
    tops = Geo()
    for x, y, z, w in roofs:  # tanks, masts and warning lights on the roofs
        a = q.uniform(-.25, .25) * w
        if q.rand() < .5:
            walls.box((x + a, y, z), (.5, .5, .45), r=.03)
        h_ = q.uniform(.6, 1.6); walls.tube([(x - a, y, z), (x - a, y, z + h_)], .03, 6); tops.blob((x - a, y, z + h_), (.07, .07, .07), 1, 0, 6)
    geo(tops, shine('#ff4a6a', 6)); geo(walls, solid('#27346e', .4, .3), True, 30)
    for k, c, p in (('off', '#2c3a84', .8), ('dim', '#3a6ab0', .6), ('dark', '#1a4a90', .7), ('pink', '#ff3c9e', 3.5), ('gold', '#ffd23c', 4.0), ('cyan', '#3cd0ff', 2.4)):
        if k in win:
            geo(win[k], shine(c, p), False)
    r = Geo(); r.box((0, .6, -.5), (4.4, 4.0, .5), r=.04); r.box((0, 2.5, 0), (4.4, .2, .3), r=.03)
    geo(r, stone('roof', '#283260', '#3a467a', .5, 2, .3, cracks=.1), True, 30)
    stand(hero('joystrix', 'attack', 1.15, face=34, size=1.28, glow=.8), -.95, -.1)
    lamp('SPOT', (.4, 6, 5), '#6fe0ff', 40, to=(0, 0, 1), size=.4, angle=46)
    lamp('AREA', (-3.4, -3.4, 2.4), '#e6f6ff', 10, to=(0, 0, 1.2), size=2)
    lamp('AREA', (3.4, -1.6, 1.8), '#ff5cb8', 6, to=(0, 0, 1), size=2)


# ------------------------------------------------------------------ the table: the place, and how its picture is developed
HOMES = {
    'dragon': (dragon, dict()),
    'magician': (magician, dict()),
    'fish': (fish, dict(sat=1.25)),
    'tech': (tech, dict()),
    'sports': (sports, dict()),
    'myth': (myth, dict()),
    'undead': (undead, dict()),
    'garden': (garden, dict(sat=1.2)),
    'dino': (dino, dict()),
    'shadow': (shadow, dict()),
    'candy': (candy, dict()),
    'clockwork': (clockwork, dict()),
    'arcade': (arcade, dict()),
}


def home(deck):
    def paint():
        place, grade = HOMES[deck]
        place()
        GRADE.update(grade)
    paint.__name__, paint.__doc__ = f'field_{deck}', HOMES[deck][0].__doc__
    return art(paint)


for _deck in HOMES:
    home(_deck)
