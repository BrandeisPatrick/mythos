"""Simple shapes, fine finish. The card as a real object: a thin slab with a gilded edge, a raised metal frame on the front, a sun medallion on the back.
The relief is modelled in full (as in ui.py), then taken off as pictures, so that a card in the game costs a few hundred triangles.
  /opt/blender-venv/bin/python blender/card.py [front ace back slab show ...] [spp=32]
-> assets/cards/card.glb                         the slab, 1.866 x 2.72 x 0.05 (game units); materials front, back, edge
   assets/cards/<front|ace|back>.webp            colour; on the fronts only the metal is opaque, the field and the picture show through, darker in the corners
   assets/cards/<name>_n.webp, <name>_m.webp     normals; occlusion, roughness, metal
   assets/cards/<front|ace|back>_lit.webp        the same with studio light, for cards on the flat screen
   build/card/show.png                           some of them on a table
"""
import math
import os
import sys

import bpy
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui as u

OUT = os.path.join(u.ROOT, 'assets', 'cards'); TMP = os.path.join(u.ROOT, 'build', 'card')
W, H, PX = 5.9, 8.6, 148  # units of ui.py; pixels a unit while rendering, halved afterwards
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
def ring(a, b, h, z=0, mat='gold', bevel=.03): return relief([a, b], h, z, mat, bevel)
def mesh(v, f, mat, z=0, smooth=False):
    me = bpy.data.meshes.new('part'); me.from_pydata(v, [], f); me.update()
    for p in me.polygons: p.use_smooth = smooth
    if sum(p.normal.z for p in me.polygons) < 0: me.flip_normals()
    return u.add(me, mat, z)
def ray(r0, r1, w, a, h=.16, z=.02, mat='gold', x=0, y=0, k=.35):  # cut like a gem: two faces that meet in a ridge; k: where it is widest
    m = r0 + (r1 - r0) * k; q = [(r0, 0, 0), (m, -w, 0), (r1, 0, 0), (m, w, 0), (m, 0, h), (r0 + (m - r0) * .5, 0, h * .8)]
    c, s_ = math.cos(a), math.sin(a); return mesh([(x + p * c - t * s_, y + p * s_ + t * c, e) for p, t, e in q], [(0, 1, 4, 5), (1, 2, 4), (2, 3, 4), (3, 0, 5, 4)], mat, z)
def leaf(L, w, x, y, a, h=.13, z=.02, mat='gold', bend=.0, n=9):  # a leaf with a rib, bent to one side
    v, f, t = [], [], a; px, py = x, y
    for i in range(n + 1):
        q = i / n; b = w / 2 * math.sin(math.pi * min(q * 1.02 + .02, 1) ** .7); c, s_ = math.cos(t), math.sin(t); v += [(px - s_ * b, py + c * b, 0), (px, py, h * math.sin(math.pi * (q * .85 + .12))), (px + s_ * b, py - c * b, 0)]
        px += L / n * c; py += L / n * s_; t += bend / n
    for i in range(n): a0 = 3 * i; f += [(a0, a0 + 1, a0 + 4, a0 + 3), (a0 + 1, a0 + 2, a0 + 5, a0 + 4)]
    return mesh(v, f, mat, z, True)
def tube(pts, r0, r1=None, z=.03, mat='gold', closed=False):  # a wire along points, thinner towards its end
    c = bpy.data.curves.new('part', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 3; s_ = c.splines.new('POLY'); s_.points.add(len(pts) - 1); s_.use_cyclic_u = closed; r1 = r0 if r1 is None else r1
    for i, (p, (x, y)) in enumerate(zip(s_.points, pts)): p.co = (x, y, 0, 1); p.radius = r0 + (r1 - r0) * i / max(len(pts) - 1, 1)
    return u.add(c, mat, z)
def setting(x, y, R, col, z=.06, n=8, mat='silver'):  # a stone in its collar
    hoop(R * 1.24, R * .4, R * .7, mat, x, y, z); gem(R * 1.05, f'gem:{col}', x, y, z + .04, n, .72)
def rim(mat):  # one smooth rounded band and a fine line inside it
    ring(rect(W, H, .4), rect(W - .36, H - .36, .24), .34, 0, mat, .12); ring(rect(W - .46, H - .46, .2), rect(W - .51, H - .51, .18), .12, 0, mat, .012)

def front(ace=False):
    """Common: silver, the picture in a window. Boss: gold, the picture fills the card, a small sun round the level."""
    mat = 'gold' if ace else 'silver'; relief(rect(W - .1, H - .1, .3), .04, -.04, 'field', .005); rim(mat)
    if not ace: w, h, y = 4.98, 6.62, .52; ring(rect(w, h, .22, 0, y), rect(w - .13, h - .13, .17, 0, y), .2, 0, mat, .03)
    y = -3.5; relief(rect(4.98, .84, .42, 0, y), .16, 0, 'pearl', .06); ring(rect(5.06, .92, .46, 0, y), rect(4.92, .78, .39, 0, y), .24, 0, mat, .03); relief(rect(.045, .46, .02, 0, y), .2, 0, mat, .01)  # the values
    x, y = -2.0, 3.23
    if ace: [ray(.55, 1.12 if i % 2 == 0 else .9, .17 if i % 2 == 0 else .12, i * TAU / 16, .2, .1, mat, x, y, .2) for i in range(16)]
    relief(circle(.64, x, y, 72), .2, .06, 'field', .04); hoop(.63, .15, .34, mat, x, y, .08)  # the level

def back():
    """A sun on night-blue enamel."""
    relief(rect(W - .1, H - .1, .3), .04, -.04, 'enamel:#1b2570', .005); rim('silver')
    for i in range(120):  # light engraved into the enamel
        a = i * TAU / 120; c, s_ = abs(math.cos(a)), abs(math.sin(a)); R = min(2.6 / max(c, 1e-6), 3.95 / max(s_, 1e-6)); tube([(2.2 * math.cos(a), 2.2 * math.sin(a)), (R * math.cos(a), R * math.sin(a))], .016, z=.004, mat='tone')
    relief(circle(2.16, n=160), .08, 0, 'enamel:#3346b8', .02); hoop(2.16, .12, .22, 'gold'); hoop(2.0, .035, .1, 'gold', z=.05)
    for i in range(16): ray(.8, 2.62 if i % 4 == 0 else 1.86 if i % 2 == 0 else 1.45, .33 if i % 2 == 0 else .2, i * TAU / 16, .34 if i % 2 == 0 else .2, .05, k=.16)
    hoop(.96, .17, .38, 'gold', z=.06); relief(circle(.9, n=96), .16, .06, 'enamel:#f4f6fd', .02)
    for i in range(16): ray(.15, .8 if i % 2 == 0 else .54, .13 if i % 2 == 0 else .09, i * TAU / 16, .17, .22, k=.32)
    setting(0, 0, .32, '#ffb53a', .34, 10, 'gold')


PIECES = dict(front=front, ace=lambda: front(True), back=back)


# ------------------------------------------------------------ pictures of it
def shoot(name, mode, spp):
    global MODE
    f = os.path.join(TMP, f'{name}_{mode}.png')
    MODE = mode; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; PIECES[name](); r = sc.render
    r.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = mode == 'lit'; sc.cycles.max_bounces = 2; r.film_transparent = True; r.filter_size = 1.2
    r.resolution_x, r.resolution_y = round(W * PX), round(H * PX); sc.view_settings.view_transform = 'Raw' if mode in ('normal', 'orm', 'mask') else 'Standard'
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = H; o = bpy.data.objects.new('c', cam); o.location.z = 10; sc.collection.objects.link(o); sc.camera = o
    if mode == 'lit': studio(sc)
    f = os.path.join(TMP, f'{name}_{mode}.png'); r.filepath = f; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True)
    im = Image.open(f).convert('RGBA'); return np.asarray(im, np.float32) / 255

def studio(sc, k=1.):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; L = nt.links.new; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); se = nt.nodes.new('ShaderNodeSeparateXYZ'); ra = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1
    L(tc.outputs['Generated'], se.inputs[0]); L(se.outputs['Y'], mr.inputs[0]); L(mr.outputs[0], ra.inputs[0]); e = ra.color_ramp.elements
    for q, (p, c) in zip([e[0], e[1], e.new(.5), e.new(.62)], ((0, (.2, .18, .26, 1)), (1, (1.1, 1.05, 1., 1)), (.44, (.4, .36, .4, 1)), (.6, (1.5, 1.42, 1.3, 1)))): q.position = p; q.color = c
    L(ra.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .8 * k
    for x, y, z, size, p, c in ((-6, 7, 7, 3.5, 620, (1, .96, .9)), (7, -1, 4, 1.5, 120, (1, .75, .5)), (-2, -7, 5, 2, 90, (.6, .7, 1))):
        l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = p * k; l.color = c; o = bpy.data.objects.new('l', l); o.location = (x, y, z); sc.collection.objects.link(o); q = o.location.to_track_quat('Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q

def save(a, name, q=86):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, name + '.webp'); im.save(f, quality=q, method=6, alpha_quality=90, exact=True); print(name, im.size, os.path.getsize(f) // 1024, 'KB', flush=True)

def pictures(name, spp):
    n, orm, col, lit = (shoot(name, m, s) for m, s in (('normal', spp), ('orm', spp), ('color', spp), ('lit', spp * 2)))
    a = n[..., 3:]; save(np.where(a > .5, n[..., :3], np.array([.5, .5, 1])), name + '_n', 90); save(np.where(a > .5, orm[..., :3], np.array([1, .3, 1])), name + '_m', 80)
    if name == 'back': save(col[..., :3], name); save(np.dstack([lit[..., :3], lit[..., 3]]), name + '_lit'); return
    mask = shoot(name, 'mask', 16)[..., :1]; shade = (1 - mask) * (1 - orm[..., :1]) * .62  # the dark that the metal throws on the field
    al = np.clip(mask + shade, 0, 1)
    for src, out in ((col, name), (lit, name + '_lit')): save(np.dstack([src[..., :3] * mask / np.maximum(al, 1e-3), al * src[..., 3:]]), out)


# ------------------------------------------------------------ the slab
def slab(w=1.866, h=2.72, r=.115, t=.05, n=7):
    """Rings from the middle of the front over the edge to the middle of the back; the front looks up."""
    def loop(i, z): return [(x, y, z) for x, y in rect(w - 2 * i, h - 2 * i, max(r - i, .01), n=n)]
    k = 4 * n; prof = [(.045, t / 2), (.012, t / 2), (.003, t / 2 - .006), (0, t / 2 - .014), (0, -t / 2 + .014), (.003, -t / 2 + .006), (.012, -t / 2), (.045, -t / 2)]
    v = [p for i, z in prof for p in loop(i, z)]; f = [(a * k + j, (a + 1) * k + j, (a + 1) * k + (j + 1) % k, a * k + (j + 1) % k) for a in range(len(prof) - 1) for j in range(k)]
    mats = [0 if a == 0 else 1 if a == len(prof) - 2 else 2 for a in range(len(prof) - 1) for _ in range(k)]
    f += [tuple(range(k)), tuple(range((len(prof) - 1) * k, len(prof) * k))[::-1]]; mats += [0, 1]
    me = bpy.data.meshes.new('card'); me.from_pydata(v, [], f); me.polygons.foreach_set('material_index', mats); me.polygons.foreach_set('use_smooth', [True] * len(f)); uv = me.uv_layers.new(name='uv')
    for p in me.polygons:
        for li in p.loop_indices: x, y, z = v[me.loops[li].vertex_index]; uv.data[li].uv = ((x if mats[p.index] != 1 else -x) / w + .5, y / h + .5)
    me.update(); return me

def export():
    bpy.ops.wm.read_factory_settings(use_empty=True); me = slab()
    for n in ('front', 'back', 'edge'): m = bpy.data.materials.new(n); m.use_nodes = True; me.materials.append(m)
    o = bpy.data.objects.new('card', me); bpy.context.scene.collection.objects.link(o); os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'card.glb'), export_format='GLB', export_yup=True, export_apply=True); print('slab', len(me.polygons), 'faces')


if __name__ == '__main__':
    o = dict(a.split('=') for a in sys.argv[1:] if '=' in a); names = [a for a in sys.argv[1:] if '=' not in a] or ['slab', *PIECES]; os.makedirs(TMP, exist_ok=True)
    for n in names: export() if n == 'slab' else pictures(n, int(o.get('spp', 32)))
