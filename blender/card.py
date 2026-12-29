"""The card as a real object: a thin slab of board, bent by a hair; and the materials and the light that the signs and the seal are photographed with.
What is printed on it: press.py.
  /opt/blender-venv/bin/python blender/card.py
-> assets/cards/card.glb                 the slab, 1.866 x 2.72 x 0.05 (game units); materials front, back (with the edge)
"""
import math
import os
import sys

import bpy
import bmesh  # comes with bpy, and only after it

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui as u

OUT = os.path.join(u.ROOT, 'assets', 'cards'); TMP = os.path.join(u.ROOT, 'build', 'card')
W, H = 5.9, 8.6  # units of ui.py
TAU, MODE, beauty = u.TAU, 'lit', u.material
rect, relief, notch, hoop, dome, gem, drop, star, turn, move, circle, path, flip = u.rect, u.relief, u.notch, u.hoop, u.dome, u.gem, u.drop, u.star, u.turn, u.move, u.circle, u.path, u.flip

# colour (two shades, dirt), roughness, metal
KINDS = dict(silver=(('#d3d9e6', '#fbfcff', '#79819a'), .24, 1), gold=(('#ecbd6c', '#fff0c4', '#94601e'), .24, 1), tone=(('#2f3c98', '#2f3c98', '#141c5c'), .3, 0), pearl=(('#f3f5fb', '#ffffff', '#a9b1c8'), .3, 0), enamel=(None, .18, 0), gem=(None, .06, 0), field=(('#ffffff',) * 3, .4, 0))


def material(name):
    """The same materials as in the beauty picture, but showing one quality of the surface instead of light."""
    kind, _, col = name.partition(':')
    if name in bpy.data.materials: return bpy.data.materials[name]
    (shades, rough, metal), m = KINDS[kind], bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; nt.nodes.clear()
    def node(t, **kw):
        n = nt.nodes.new('ShaderNode' + t)
        for k, v in kw.items(): n.inputs[k].default_value = v
        return n
    em, out = node('Emission'), node('OutputMaterial'); L(em.outputs[0], out.inputs[0])
    if MODE == 'lit' and kind != 'field':  # clean, polished
        b = node('BsdfPrincipled', Roughness=max(rough - .06, .08), Metallic=metal); L(b.outputs[0], out.inputs[0]); em = b
        if not metal: b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .04
        if kind == 'gem': b.inputs['Emission Color'].default_value = u.lin(col); b.inputs['Emission Strength'].default_value = .55
    bevel = node('Bevel', Radius=.03); bevel.samples = 4; ao = node('AmbientOcclusion', Distance=.2); ao.samples = 4; L(bevel.outputs[0], ao.inputs['Normal'])
    if MODE == 'normal':
        a = node('VectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5); L(bevel.outputs[0], a.inputs[0]); L(a.outputs[0], em.inputs[0])
    elif MODE == 'orm':
        c = node('CombineColor'); L(ao.outputs['AO'], c.inputs[0]); c.inputs[2].default_value = metal
        n = node('TexNoise', Scale=6., Detail=6.); r = node('MapRange'); r.inputs['To Min'].default_value = rough - .06; r.inputs['To Max'].default_value = rough + .1; L(n.outputs[0], r.inputs[0]); L(r.outputs[0], c.inputs[1]); L(c.outputs[0], em.inputs[0])
    elif MODE == 'mask': em.inputs[0].default_value = (0, 0, 0, 1) if kind == 'field' else (1, 1, 1, 1)
    else:  # colour, or the field in the beauty picture: plain light and dark
        a, b, dirt = shades or (col, col, '#%02x%02x%02x' % tuple(int(int(col[i:i + 2], 16) * .35) for i in (1, 3, 5)))
        n = node('TexNoise', Scale=1.6, Detail=4.); x, y = node('Mix'), node('Mix'); x.data_type = y.data_type = 'RGBA'; r = node('MapRange'); r.inputs['From Min'].default_value = 0; r.inputs['From Max'].default_value = .5
        L(n.outputs[0], x.inputs[0]); x.inputs[6].default_value = u.lin(a); x.inputs[7].default_value = u.lin(b); L(ao.outputs['AO'], r.inputs[0]); L(r.outputs[0], y.inputs[0]); y.inputs[6].default_value = u.lin(dirt); L(x.outputs[2], y.inputs[7]); L(y.outputs[2], em.inputs[0])
        if MODE == 'lit' and kind != 'field': L(bevel.outputs[0], em.inputs['Normal'])
    return m


u.material = material


# ------------------------------------------------------------ the relief
def mesh(v, f, mat, z=0, smooth=False):
    me = bpy.data.meshes.new('part'); me.from_pydata(v, [], f); me.update()
    for p in me.polygons: p.use_smooth = smooth
    if sum(p.normal.z for p in me.polygons) < 0: me.flip_normals()
    return u.add(me, mat, z)
def ray(r0, r1, w, a, h=.16, z=.02, mat='gold', x=0, y=0, k=.35):  # cut like a gem: two faces that meet in a ridge; k: where it is widest
    m = r0 + (r1 - r0) * k; q = [(r0, 0, 0), (m, -w, 0), (r1, 0, 0), (m, w, 0), (m, 0, h), (r0 + (m - r0) * .5, 0, h * .8)]
    c, s_ = math.cos(a), math.sin(a); return mesh([(x + p * c - t * s_, y + p * s_ + t * c, e) for p, t, e in q], [(0, 1, 4, 5), (1, 2, 4), (2, 3, 4), (3, 0, 5, 4)], mat, z)
def tube(pts, r0, r1=None, z=.03, mat='gold', closed=False):  # a wire along points, thinner towards its end
    c = bpy.data.curves.new('part', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 3; s_ = c.splines.new('POLY'); s_.points.add(len(pts) - 1); s_.use_cyclic_u = closed; r1 = r0 if r1 is None else r1
    for i, (p, (x, y)) in enumerate(zip(s_.points, pts)): p.co = (x, y, 0, 1); p.radius = r0 + (r1 - r0) * i / max(len(pts) - 1, 1)
    return u.add(c, mat, z)


# ------------------------------------------------------------ the light
def studio(sc, k=1.):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; L = nt.links.new; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); se = nt.nodes.new('ShaderNodeSeparateXYZ'); ra = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1
    L(tc.outputs['Generated'], se.inputs[0]); L(se.outputs['Y'], mr.inputs[0]); L(mr.outputs[0], ra.inputs[0]); e = ra.color_ramp.elements
    for q, (p, c) in zip([e[0], e[1], e.new(.5), e.new(.62)], ((0, (.2, .18, .26, 1)), (1, (1.1, 1.05, 1., 1)), (.44, (.4, .36, .4, 1)), (.6, (1.5, 1.42, 1.3, 1)))): q.position = p; q.color = c
    L(ra.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .8 * k
    for x, y, z, size, p, c in ((-6, 7, 7, 3.5, 620, (1, .96, .9)), (7, -1, 4, 1.5, 120, (1, .75, .5)), (-2, -7, 5, 2, 90, (.6, .7, 1))):
        l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = p * k; l.color = c; o = bpy.data.objects.new('l', l); o.location = (x, y, z); sc.collection.objects.link(o); q = o.location.to_track_quat('Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q


# ------------------------------------------------------------ the slab
def slab(w=1.866, h=2.72, r=.095, t=.05, n=4, bend=.02):
    """Rings from the middle of the front over the edge to the middle of the back; the front looks up. Cut into strips, so that it can bend along its length."""
    def loop(i, z): return [(x, y, z) for x, y in rect(w - 2 * i, h - 2 * i, max(r - i, .01), n=n)]
    k = 4 * n; prof = [(.008, t / 2), (0, t / 2 - .008), (0, -t / 2 + .008), (.008, -t / 2)]
    v = [p for i, z in prof for p in loop(i, z)]; f = [(a * k + j, (a + 1) * k + j, (a + 1) * k + (j + 1) % k, a * k + (j + 1) % k) for a in range(len(prof) - 1) for j in range(k)]
    mats = [0 if a == 0 else 1 for a in range(len(prof) - 1) for _ in range(k)]
    f += [tuple(range(k)), tuple(range((len(prof) - 1) * k, len(prof) * k))[::-1]]; mats += [0, 1]
    me = bpy.data.meshes.new('card'); me.from_pydata(v, [], f); me.polygons.foreach_set('material_index', mats)
    b = bmesh.new(); b.from_mesh(me)
    for i in range(1, 6): bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=(0, h * (i / 6 - .5), 0), plane_no=(0, 1, 0))
    b.normal_update(); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); uv = me.uv_layers.new(name='uv')
    for p in me.polygons:
        for li in p.loop_indices: x, y, _ = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = ((x if p.material_index != 1 else -x) / w + .5, y / h + .5)
    for q in me.vertices: q.co.z += bend * (.5 - (2 * q.co.y / h) ** 2)
    me.update(); return me

def export():
    bpy.ops.wm.read_factory_settings(use_empty=True); me = slab()
    for n in ('front', 'back'): m = bpy.data.materials.new(n); m.use_nodes = True; me.materials.append(m)
    o = bpy.data.objects.new('card', me); bpy.context.scene.collection.objects.link(o); os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'card.glb'), export_format='GLB', export_yup=True, export_apply=True); print('slab', sum(len(p.vertices) - 2 for p in me.polygons), 'triangles')


if __name__ == '__main__': export()
