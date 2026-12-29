"""Our own monsters alone on a clear background, seen by the camera of a picture and lit by its painted world.   Settings: pics.py
   /opt/blender-venv/bin/python build/art/work_K/stagecraft.py <picture> [k=1 size against the finished picture] [spp=40] [as=name]
   -> work_K/fig/<as>.png (RGBA: monsters and their shadow), <as>_mask.png (red: head, green: how near the ground, blue: near = light, alpha: body), <as>.json (where head, feet and horizon are in the picture)"""
import sys, os, math, json, time
A = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, 'blender'); sys.path.insert(0, 'build/art/work_K')
from art import *
import numpy as np
from PIL import Image
from bpy_extras.object_utils import world_to_camera_view as seen
import pics
name = A[0]; K = dict(x.split('=') for x in A[1:]); P = pics.PIC[name]; k = float(K.get('k', 1))
for q in filter(None, K.get('set', '').split(';')):     # single numbers from outside: set="mon.0.t:1.1;cam.wide:1.3"
    path, v = q.split(':'); o = P; *path, last = path.split('.')
    for x in path: o = o[int(x)] if isinstance(o, list) else o[x]
    o[last] = eval(v, {}) if v[0] in '-.0123456789([' else v
out = K.get('as', name); W = 'build/art/work_K/'; os.makedirs(W + 'fig', exist_ok=True); t0 = time.time()
stage(None); sc = bpy.context.scene; r = sc.render
w, h = P['size']; w, h = round(w * k), round(h * k)
C = P['cam']; r.resolution_x, r.resolution_y = w, h; H = []
def points(a):
    dg, l = bpy.context.evaluated_depsgraph_get(), []
    for o in a['body']:
        e = o.evaluated_get(dg); co = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', co); l.append(co.reshape(-1, 3)[::5] @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation))
    return np.concatenate(l)
def fitted(a, C):
    """The camera goes near or far and turns until the first monster takes its place: x middle, top and low as parts of the picture, wide: how much of the width at most. eye: height of the eye as part of the monster's height, side: how far it stands aside."""
    Q = points(a); lo, hi = Q.min(0), Q.max(0); HH = hi[2] - lo[2]; c = (lo + hi) / 2; look, d, len_ = Vector(c), HH * 2, C.get('lens', 30); cam = None; K_ = len_ / 36
    for i_ in range(34):
        eye = Vector((c[0] + C.get('side', 0) * d, c[1] - d, lo[2] + C.get('eye', .2) * HH + C.get('up', 0) * d))
        if cam: bpy.data.objects.remove(cam)
        cam = camera(eye, look, lens=len_, roll=C.get('roll', 0)); bpy.context.view_layer.update(); q = (np.c_[Q, np.ones(len(Q))] @ np.array(cam.matrix_world.inverted()).T)[:, :3]; z = np.maximum(-q[:, 2], .05); x, y = q[:, 0] / z * K_ * h / w + .5, .5 - q[:, 1] / z * K_
        x0, x1, y0, y1 = np.percentile(x, .2), np.percentile(x, 99.8), np.percentile(y, .1), np.percentile(y, 99.9); s = max((y1 - y0) / (C['low'] - C['top']), (x1 - x0) / C.get('wide', 1.0)); d *= 1 + max(-.3, min(.4, s - 1)) * (.7 if i_ < 12 else .4)
        dx, dy = (x0 + x1) / 2 - C.get('x', .5), (y0 - C['top'] if C.get('hang', 1) else (y0 + y1) / 2 - (C['top'] + C['low']) / 2); R = cam.matrix_world.to_3x3(); D = (look - eye).length; look = look + (R @ Vector((1, 0, 0)) * dx * w / h - R @ Vector((0, 1, 0)) * dy) * D / K_ * .85
    C.update(eye=tuple(eye), look=tuple(look)); return cam
for i, m in enumerate(P['mon']):
    a = hero(m['s'], m.get('c', 'idle'), m.get('t', 0), at=m.get('at', (0, 0, 0)), face=m.get('f', 0), size=m.get('z', 1), tilt=m.get('tilt', (0, 0)), glow=m.get('glow', .8), wear=m.get('wear', .7), dark=m.get('dark', 1), fx=m.get('fx', False), ghost=m.get('ghost'))
    if m.get('flip'): a['root'].scale.x *= -1
    H.append((m, a))
bpy.context.view_layer.update(); cam = camera(C['eye'], C['look'], lens=C.get('lens', 30), roll=C.get('roll', 0)) if 'look' in C else fitted(H[0][1], C)
if 'build' in P: P['build'](globals())
bpy.context.view_layer.update()
# --- the world's own light: the painting wrapped round the scene
nt, N, L = nodes(sc.world); bg = next(x for x in nt.nodes if x.type == 'BACKGROUND'); env = P.get('env', dict(k=1.0)); src = env.get('src') or W + f'world/{name}.png'
bpy.context.view_layer.update()
if os.path.exists(src):
    im = np.asarray(Image.open(src).convert('RGB').resize((96, round(96 * h / w)), Image.LANCZOS), np.float32) / 255; im = im ** 2.2; im = im / np.maximum(1.02 - im.max(2, keepdims=True), .16)   # paint back to light
    ih, iw = im.shape[:2]; ew, eh = 512, 256; u, v = np.meshgrid((np.arange(ew) + .5) / ew, (np.arange(eh) + .5) / eh); phi, th = (.5 - u) * TAU, (v - .5) * math.pi
    D = np.stack([np.cos(phi) * np.cos(th), np.sin(phi) * np.cos(th), np.sin(th)], -1) @ np.array(cam.matrix_world.to_3x3()); zz = -D[..., 2]; kk = C.get('lens', 30) / 36
    vv = np.stack([D[..., 0], D[..., 1]], -1) / np.maximum(zz, .15)[..., None] * kk; x, y = np.clip((vv[..., 0] * h / w + .5) * iw, 0, iw - 1), np.clip((.5 - vv[..., 1]) * ih, 0, ih - 1)
    e = im[y.astype(int), x.astype(int)]; b = np.clip((zz + .1) / .6, 0, 1)[..., None]; mean = im.mean((0, 1)); top, low = im[:ih // 5].mean((0, 1)), im[-ih // 5:].mean((0, 1)); q = (np.sin(th)[..., None] + 1) / 2
    e = e * b + (1 - b) * (top * q + low * (1 - q) + mean * .3) * env.get('back', .7)
    I = bpy.data.images.new('env', ew, eh, float_buffer=True); I.pixels.foreach_set(np.dstack([e, np.ones((eh, ew))]).astype(np.float32).ravel()); t, c = N('ShaderNodeTexEnvironment'), N('ShaderNodeTexCoord'); t.image = I; L(c.outputs['Generated'], t.inputs[0]); L(t.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = env.get('k', .55)
else: bg.inputs[0].default_value = rgb(env.get('color', '#8090a8')); bg.inputs[1].default_value = env.get('k', 1.0) * .6
for l in P.get('lamps', []): l = dict(l); lamp(l.pop('kind', 'AREA'), l.pop('at'), l.pop('c'), l.pop('p'), **l)
for az, el, col, pw in P.get('sun', []):   # az: 0 from us, 90 from the right, 180 from behind, -90 from the left; el: how high
    q = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))); lamp('SUN', q * 20, col, pw, to=(0, 0, 0), size=.8)
g = P.get('ground')
if g is not None:
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, g)); o = bpy.context.object; o.is_shadow_catcher = True; o.visible_shadow = False; o.data.materials.append(solid(P.get('floor', '#6a6058'), .9))
setup(int(K.get('spp', 40))); sc.cycles.max_bounces = 4; sc.cycles.sample_clamp_indirect = 3; r.film_transparent = True; r.threads_mode, r.threads = 'FIXED', int(K.get('threads', 3))
sc.view_settings.view_transform, sc.view_settings.exposure = 'Standard', 0; r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = 'OPEN_EXR', 'RGBA', '16'
tmp = f'/tmp/K_{out}_{os.getpid()}.exr'; r.filepath = tmp; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(tmp); a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]; os.remove(tmp)
al = np.clip(a[..., 3:], 0, 1); c = np.where(al > .003, a[..., :3] / np.maximum(al, .003), 0) * P.get('light', 1.0); c = np.maximum(c, 0)
lum = c.max(2, keepdims=True); c = c * np.where(lum > .7, (.7 + .3 * (1 - np.exp(-(lum - .7) / .55))) / np.maximum(lum, 1e-4), 1)                                                # strong light rolls off, colours stay clean
Image.fromarray((np.clip(np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), al]), 0, 1) * 255 + .5).astype(np.uint8)).save(W + f'fig/{out}.png')
# --- the map: head, ground, distance
dg = bpy.context.evaluated_depsgraph_get(); eye = np.array(cam.matrix_world.translation); ahead = np.array(cam.matrix_world.to_3x3() @ Vector((0, 0, -1))); info = {'cam': {q: [round(x, 3) for x in C[q]] for q in ('eye', 'look')}, 'mon': []}
for o in list(bpy.data.objects):
    if o.type == 'LIGHT' or (o.type == 'MESH' and o.is_shadow_catcher): bpy.data.objects.remove(o)
mt = bpy.data.materials.new('map'); nt, N, L = nodes(mt)
for n in list(nt.nodes): nt.nodes.remove(n)
at, em, ou = N('ShaderNodeAttribute'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); at.attribute_name = 'mapcol'; L(at.outputs['Color'], em.inputs[0]); L(em.outputs[0], ou.inputs[0])
al2 = []; dd = np.concatenate([(points(a_) - eye) @ ahead for m, a_ in H]); near, far = P.get('depth') or (float(np.percentile(dd, .5)), float(np.percentile(dd, 99.5))); info['depth'] = [round(near, 2), round(far, 2), round(1 - ((0 - eye) @ ahead - near) / (far - near), 3)]   # the last: how near the point 0 is, on the scale of the blue map
for m, a_ in H:
    lo, hi = box_of(a_); words_ = m.get('head', ['head', 'jaw', 'horn', 'ear', 'beak', 'mask', 'eye', 'muzzle', 'snout', 'mane']); pts = []
    for o in a_['body']:
        o.data = o.data.copy(); e = o.evaluated_get(dg); n = len(o.data.vertices); co = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation); gi = {g_.index for g_ in o.vertex_groups if any(x in g_.name.lower() for x in words_)}
        hd = np.zeros(n); 
        for v in o.data.vertices: hd[v.index] = sum(g_.weight for g_ in v.groups if g_.group in gi)
        if len(co) != n: co = co[:n]
        d = (co - eye) @ ahead; al2.append(d); q = o.data.attributes.new('mapcol', 'FLOAT_COLOR', 'POINT'); z0 = P['ground'] if g is not None else lo.z
        q.data.foreach_set('color', np.c_[np.clip(hd, 0, 1), np.clip(1 - (co[:, 2] - z0) / max((hi.z - lo.z) * .35, .01), 0, 1), np.clip(1 - (d - near) / max(far - near, 1e-3), 0, 1) if far else np.ones(n), np.ones(n)].astype(np.float32).ravel()); pts.append(co[hd > .5])
        for s in o.material_slots: s.link = 'DATA'
        o.data.materials.clear(); o.data.materials.append(mt)
    for f_ in a_['fx']: f_.hide_render = True
    p2 = lambda v: [round(x, 3) for x in (lambda s: (s.x, 1 - s.y, s.z))(seen(sc, cam, Vector(v)))]
    hp = np.concatenate(pts) if pts else np.zeros((0, 3)); info['mon'].append(dict(s=m['s'], low=p2(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)), head=p2(hp.mean(0)) if len(hp) else None, box=[p2(lo), p2(hi)], near=round(float(min(d.min() for d in al2)), 2), far=round(float(max(d.max() for d in al2)), 2), lo=[round(x, 2) for x in lo], hi=[round(x, 2) for x in hi]))
info['horizon'] = round(1 - seen(sc, cam, Vector((eye[0], eye[1] + 1e4, eye[2]))).y, 3)
if g is not None: info['ground'] = {str(d): p2((C['look'][0], d, g)) for d in (-2, 0, 2, 5, 10, 30)}
bg.inputs[1].default_value = 0; sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.use_adaptive_sampling = 6, False, False; tmp = f'/tmp/K_{out}_{os.getpid()}m.exr'; r.filepath = tmp; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(tmp); a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]; os.remove(tmp); al = np.clip(a[..., 3:], 0, 1)
Image.fromarray((np.clip(np.dstack([a[..., :3] / np.maximum(al, .01), al]), 0, 1) * 255 + .5).astype(np.uint8)).save(W + f'fig/{out}_mask.png')
if len(H) > 1:      # who is who: red the second monster, green the third
    for i, (m, a_) in enumerate(H):
        for o in a_['body']: q = o.data.attributes['mapcol']; n = len(o.data.vertices); q.data.foreach_set('color', np.tile(np.array((i == 1, i == 2, 0, 1), np.float32), n))
    tmp = f'/tmp/K_{out}_{os.getpid()}w.exr'; r.filepath = tmp; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(tmp); a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]; os.remove(tmp); Image.fromarray((np.clip(a[..., :3] / np.maximum(a[..., 3:], .01), 0, 1) * 255 + .5).astype(np.uint8)).save(W + f'fig/{out}_who.png')
txt = json.dumps(info, default=float); open(W + f'fig/{out}.json', 'w').write(txt); print('OK', out, (w, h), round(time.time() - t0), 's', txt)
