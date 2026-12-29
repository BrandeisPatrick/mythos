"""Step 1 of 2: Blender gives form, line and shadow as passes (nothing here is a picture yet).
  /opt/blender-venv/bin/python build/art/work_T/shoot.py <shot> [w=960] [k=2] [spp=6] [out=build/art/work_T/pass] [any=setting]
  /opt/blender-venv/bin/python build/art/work_T/shoot.py poses <slug> clips=attack:8,summon:6 views=20:5,60:5 [w=200] [lens=35]
A shot stands in shots.py: who (slug, clip, t, face, at, size, tilt, bend), camera (eye, look, lens, roll), light (sun, rim, deed), extra(kit) for things of the place.
Passes in <out>/<shot>.npz: col (own colour), n (normal, seen from the camera), z (distance), id, kind, ao, key / rim / deed / fill (light by itself), a (coverage);
and in <out>/<shot>.json where the named points are in the picture."""
import sys, os, json, time, math
A = sys.argv[1:]; sys.argv = sys.argv[:1]
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.abspath(os.path.join(HERE, '..', '..', '..')); os.chdir(LAB)
sys.path[:0] = [os.path.join(LAB, 'blender'), HERE]
import numpy as np, bpy
from mathutils import Vector, Euler, Matrix
import art as kit
from bpy_extras.object_utils import world_to_camera_view
from battle import nodes, rgb
kit.dress = lambda *a, **k: None                                                       # no surfaces: the light is drawn later
_figure = kit.figure
def model(slug):
    """The file a picture was made with is kept in models/: clips of the game may change, the picture can still be made again."""
    import shutil; p = os.path.join(HERE, 'models', slug + '.glb'); os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): shutil.copy(_figure(slug), p)
    return p
kit.figure = model
KINDS = dict(metal=1, gem=2, bone=3, skin=4, cloth=5, hair=6, face=7, glow=8, stone=9, water=10, flat=11)

def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.world = bpy.data.worlds.new('w'); sc.render.fps = 24
    nt, N, L = nodes(sc.world); bg = next((n for n in nt.nodes if n.type == 'BACKGROUND'), None) or N('ShaderNodeBackground'); bg.inputs[1].default_value = 0
    return sc

def bare(m, ident, soft=.55):
    """A material becomes white clay that writes down what it is: its own colour, its kind, its number, how deep it lies."""
    nt, N, L = nodes(m); out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None) or N('ShaderNodeOutputMaterial'); p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    kind = m.get('kind') or KINDS.get(m.name.split(':')[0].split('|')[0].split('.')[0], 0); src, val, nrm, alp, em = None, (.5, .5, .5, 1), None, None, None
    if p:
        i = p.inputs['Base Color']; src, val = (i.links[0].from_socket if i.is_linked else None), tuple(i.default_value)
        if p.inputs['Normal'].is_linked: nrm = p.inputs['Normal'].links[0].from_socket
        if p.inputs['Alpha'].is_linked and m.get('cut'): alp = p.inputs['Alpha'].links[0].from_socket
        e = p.inputs['Emission Color']; pw = p.inputs['Emission Strength'].default_value
        if pw > 0 and e.is_linked: em = e.links[0].from_socket
        elif pw > 0 and max(tuple(e.default_value)[:3]) > .02 and not e.is_linked: em = tuple(e.default_value)
    else:
        e = next((n for n in nt.nodes if n.type == 'EMISSION'), None)
        if e: i = e.inputs[0]; src, val = (i.links[0].from_socket if i.is_linked else None), tuple(i.default_value); kind = kind or 8
    for n in nt.nodes:
        if n.type == 'NORMAL_MAP': n.inputs['Strength'].default_value = soft
    d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); g = N('ShaderNodeNewGeometry')
    if nrm: L(nrm, d.inputs['Normal'])
    def aov(name, v, const=None, color=True):
        o = N('ShaderNodeOutputAOV'); o.aov_name = name; s = o.inputs['Color' if color else 'Value']
        if v is not None: L(v, s)
        else: s.default_value = const
    aov('col', src, val)
    if em is not None and not isinstance(em, tuple): aov('emi', em)
    else: aov('emi', None, em or (0, 0, 0, 1))
    vt = N('ShaderNodeVectorTransform'); vt.vector_type, vt.convert_from, vt.convert_to = 'NORMAL', 'WORLD', 'CAMERA'; L(g.outputs['Normal'], vt.inputs[0]); aov('nrm', vt.outputs[0])
    if nrm: v2 = N('ShaderNodeVectorTransform'); v2.vector_type, v2.convert_from, v2.convert_to = 'NORMAL', 'WORLD', 'CAMERA'; L(nrm, v2.inputs[0]); aov('nrb', v2.outputs[0])
    else: aov('nrb', vt.outputs[0])
    cd = N('ShaderNodeCameraData'); aov('dep', cd.outputs['View Z Depth'], color=False); ao = N('ShaderNodeAmbientOcclusion'); ao.samples, ao.inputs['Distance'].default_value = 4, .55
    c = N('ShaderNodeCombineColor'); c.inputs[0].default_value, c.inputs[1].default_value = ident / 64, kind / 16; L(ao.outputs['AO'], c.inputs[2]); aov('tag', c.outputs[0])
    if alp: t, x = N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); L(alp, x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(d.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0])
    else: L(d.outputs[0], out.inputs[0])

def bend(h, B):
    """Turns single bones further than the clip does: {part of the bone's name: (x, y, z) in degrees, in the bone's own axes}."""
    if not B: return
    rig = h['rig']; sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); M = {b.name: b.matrix_basis.copy() for b in rig.evaluated_get(dg).pose.bones}
    ad = rig.animation_data
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    for b in rig.pose.bones: b.matrix_basis = M[b.name]
    for k, r in B.items():
        hit = [b for b in rig.pose.bones if b.name == k] or [b for b in rig.pose.bones if k in b.name]
        if isinstance(r, dict):                                                                                                                     # dict(by=(x, y, z)): moved by so much in the world
            for b in hit: bpy.context.view_layer.update(); m = rig.matrix_world @ b.matrix; m.translation += Vector(r['by']); b.matrix = rig.matrix_world.inverted() @ m
            continue
        for b in hit: b.matrix_basis = b.matrix_basis @ Euler([math.radians(q) for q in r[:3]]).to_matrix().to_4x4() @ (Matrix.Scale(r[3], 4) if len(r) > 3 else Matrix())
    bpy.context.view_layer.update()

def fast(sc, spp):
    import addon_utils; addon_utils.enable('cycles'); r, c = sc.render, sc.cycles; r.engine = 'CYCLES'; c.device, c.samples, c.use_adaptive_sampling, c.use_denoising = 'CPU', spp, False, False
    c.max_bounces = c.diffuse_bounces = c.glossy_bounces = 0; c.transparent_max_bounces = 16; c.pixel_filter_type = 'BOX'; r.film_transparent = True; r.threads_mode, r.threads = 'FIXED', int(K.get('threads', 3)); r.use_persistent_data = False
    v = bpy.context.view_layer
    for n, t in (('col', 'COLOR'), ('emi', 'COLOR'), ('nrm', 'COLOR'), ('nrb', 'COLOR'), ('tag', 'COLOR'), ('dep', 'VALUE')): q = v.aovs.add(); q.name, q.type = n, t
    for g in ('key', 'rim', 'deed', 'fill'): v.lightgroups.add(name=g)

def sun(d, group, power=math.pi, soft=.01):
    """d: where the light comes from."""
    o = kit.lamp('SUN', Vector(d) * 50, power=power, to=(0, 0, 0), size=soft); o.lightgroup = group; return o

def points(h):
    dg, l = bpy.context.evaluated_depsgraph_get(), []
    for o in h['body']:
        e = o.evaluated_get(dg); co = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', co); l.append(co.reshape(-1, 3)[::5] @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation))
    return np.concatenate(l)
def fit(cam, C, H, ar):
    """The eye stays where it is; it is turned and its lens is changed until the figure (or some of its bones) lies in the middle (x, y) with that size (1 = as high as the picture)."""
    x, y, size, *who = C['fit']; Q = points(H[who[0]] if who and who[0] in H else next(iter(H.values()))) if len(who) < 2 else np.array([tuple(kit.spot_of(H[who[0]], b)) for b in who[1:]]); look, lens = Vector(C['look']), C.get('lens', 30)
    for _ in range(9):
        bpy.data.objects.remove(cam); cam = kit.camera(C['eye'], look, lens=lens, roll=C.get('roll', 0)); bpy.context.view_layer.update(); inv = np.array(cam.matrix_world.inverted()); q = (np.c_[Q, np.ones(len(Q))] @ inv.T)[:, :3]; k = lens / 36; d = np.maximum(-q[:, 2], .25); u, v = q[:, 0] / d * k, q[:, 1] / d * k
        u0, u1, v0, v1 = np.percentile(u, 1), np.percentile(u, 99), np.percentile(v, 1), np.percentile(v, 99); s = max(v1 - v0, (u1 - u0) / max(ar, .667) * .95) / size; R3 = cam.matrix_world.to_3x3(); D = (look - Vector(C['eye'])).length; mx, my = (u0 + u1) / 2 - (x - .5) * ar * 1.0 * (s if _ < 6 else 1), (v0 + v1) / 2 - (.5 - y) * (s if _ < 6 else 1)
        look = look + (R3 @ Vector((1, 0, 0)) * mx + R3 @ Vector((0, 1, 0)) * my) * D / k * .8; lens = float(np.clip(lens / s ** .8, 9, 120))
    print('FIT lens', round(lens, 1), 'look', [round(q, 2) for q in look]); return cam
def shot(name, over):
    from shots import SHOTS
    S = dict(SHOTS[name]); w, k, spp = int(K.get('w', S.get('w', 960))), float(K.get('k', 2)), int(K.get('spp', 6)); ar = S.get('ar', 2 / 3); sc = clean(); H = {}
    if S.get('extra'): S['extra'](kit, S)
    for m in list(bpy.data.materials): bare(m, 60 if not m.get('id') else int(m['id']))
    done = set(bpy.data.materials); n = 1
    for q in S.get('who', []):
        q = dict(q); B = q.pop('bend', None); tag = q.pop('as', q['slug']); lit = q.pop('lit', True); h = H[tag] = kit.hero(q.pop('slug'), q.pop('clip', 'idle'), q.pop('t', 0), **q); bend(h, B); n0 = n
        for m in list(bpy.data.materials):
            if m not in done: done.add(m); bare(m, n, S.get('bump', .55)); n += 1
        h['ids'] = [n0, n - 1]
    C = S['cam']; cam = kit.camera(C['eye'], C['look'], lens=C.get('lens', 30), roll=C.get('roll', 0)); cam.data.shift_x, cam.data.shift_y = C.get('shift', (0, 0))
    if ar > 1: cam.data.sensor_fit = 'VERTICAL'
    bpy.context.view_layer.update()
    if C.get('fit'): cam = fit(cam, C, H, ar)
    R = cam.matrix_world.to_3x3()
    def way(d): return R @ Vector(d) if len(d) == 3 else Vector(d[:3])                                                                        # lights are given as the camera sees them: x right, y up, z towards us
    L = S.get('light', {})
    if L.get('key'): sun(way(L['key']), 'key')
    if L.get('rim'): sun(way(L['rim']), 'rim')
    for p in L.get('deed', []):
        o = kit.lamp('POINT', (0, 0, 0), power=p.get('power', 1), size=p.get('size', .1)); o.location = H[p['bone'][0]] and kit.spot_of(H[p['bone'][0]], p['bone'][1]) + Vector(p.get('off', (0, 0, 0))) if 'bone' in p else p['at']; o.lightgroup = 'deed'
    fast(sc, spp); bpy.context.view_layer.update(); r = sc.render; r.resolution_x, r.resolution_y = round(w * k), round(w * k / ar)
    r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format, r.image_settings.color_depth, r.image_settings.exr_codec = 'OPEN_EXR_MULTILAYER', '16', 'ZIPS'
    out = K.get('out', os.path.join(HERE, 'pass')); os.makedirs(out, exist_ok=True); r.filepath = os.path.join(out, name + '.exr'); t = time.time(); bpy.ops.render.render(write_still=True)
    P = {}; see = lambda v: (lambda q: [q.x, 1 - q.y, q.z])(world_to_camera_view(sc, cam, Vector(v)))
    for tag, h in H.items():
        P[tag] = {b.name: see(kit.spot_of(h, b.name)) for b in h['rig'].pose.bones}
        lo, hi = kit.box_of(h); P[tag]['_ids'] = h['ids']; P[tag]['_world'] = {b.name: [round(q, 3) for q in kit.spot_of(h, b.name)] for b in h['rig'].pose.bones}; P[tag]['_box'] = [list(lo), list(hi)]
    P['marks'] = {a: see(v) for a, v in S.get('marks', {}).items()}; json.dump(P, open(os.path.join(out, name + '.json'), 'w'))
    print('SHOT', name, r.resolution_x, r.resolution_y, 'render', round(time.time() - t, 1), 's, all', round(time.time() - T0, 1), 's', flush=True)

def poses(slug):
    """A sheet of a monster's moves from several sides, small, to choose from: poses/<slug>.png, rows are views, columns are times."""
    from PIL import Image, ImageDraw
    w = int(K.get('w', 200)); V = [tuple(float(q) for q in v.split(':')) for v in K.get('views', '25:8').split(',')]; rows = []
    M = {m['slug']: m for m in json.load(open('assets/monsters/index.json'))}[slug]
    for cl in K.get('clips', 'attack:8').split(','):
        c, n = cl.split(':')[:2]; sec = M['clips'][c]['seconds']; T = [float(q) for q in cl.split(':')[2:]] or [sec * (i + .5) / int(n) for i in range(int(n))]
        for t in T:
            sc = clean(); h = kit.hero(slug, c, t); lo, hi = kit.box_of(h); m = (lo + hi) / 2; s = max(hi - lo); lens = float(K.get('lens', 35))
            for q in list(bpy.data.materials): bare(q, 1)
            fast(sc, 3); r = sc.render; r.resolution_x = r.resolution_y = w; r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGBA'; ims = []
            for m_ in list(bpy.data.materials):                                                                # the look for the sheet: own colour, a little light
                nt, N, L = nodes(m_); o = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL' and x.is_active_output); a = next(x for x in nt.nodes if x.type == 'OUTPUT_AOV' and x.aov_name == 'col').inputs['Color']; e = N('ShaderNodeEmission'); lw = N('ShaderNodeLayerWeight'); mu = N('ShaderNodeVectorMath'); mu.operation = 'SCALE'
                if a.is_linked: L(a.links[0].from_socket, mu.inputs[0])
                else: mu.inputs[0].default_value = tuple(a.default_value)[:3]
                iv = N('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.25; L(lw.outputs['Facing'], iv.inputs[1]); L(iv.outputs[0], mu.inputs['Scale']); L(mu.outputs[0], e.inputs[0]); L(e.outputs[0], o.inputs[0])
            for yaw, up in V:
                h['root'].rotation_euler.z = math.radians(yaw); bpy.context.view_layer.update(); lo, hi = kit.box_of(h); m = (lo + hi) / 2; s = max(hi - lo) * float(K.get('fit', 1.0)); d = s * lens / 36 * 1.15; e = m + Vector((0, -math.cos(math.radians(up)) * d, math.sin(math.radians(up)) * d))
                cam = kit.camera(e, m, lens=lens); r.filepath = f'/tmp/_pose_{os.getpid()}.png'; bpy.ops.render.render(write_still=True); im = Image.open(r.filepath).convert('RGBA'); bg = Image.new('RGBA', im.size, '#7d8794'); bg.alpha_composite(im); ImageDraw.Draw(bg).text((3, 3), f'{c} {t:.2f} {yaw:.0f}/{up:.0f}', fill='white'); ims.append(bg.convert('RGB')); bpy.data.objects.remove(cam)
            rows.append(ims)
    s = Image.new('RGB', (w * len(rows), w * len(V)))
    for i, ims in enumerate(rows):
        for j, im in enumerate(ims): s.paste(im, (i * w, j * w))
    os.makedirs(os.path.join(HERE, 'poses'), exist_ok=True); s.save(os.path.join(HERE, 'poses', slug + K.get('tag', '') + '.png')); print('POSES', slug, len(rows), 'x', len(V), round(time.time() - T0, 1), 's', flush=True)

if __name__ == '__main__':
    T0 = time.time(); K = dict(a.split('=', 1) for a in A if '=' in a); names = [a for a in A if '=' not in a]
    if names[0] == 'poses': [poses(s) for s in names[1:]]
    else:
        for n in names: shot(n, K)
