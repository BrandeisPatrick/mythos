"""Contact sheet of a monster's clips, to choose a strong pose.   poses.py slug [clips=attack,summon] [n=10] [faces=-35,20,60,120] [eye=.35] [px=170]   -> work_K/poses/<slug>.jpg"""
import sys, os, math, json, time
A = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, 'blender')
from art import *
from art import GRADE
import numpy as np
from PIL import Image, ImageDraw
slug = A[0]; K = dict(x.split('=') for x in A[1:]); clips = K.get('clips', 'attack,summon').split(','); n = int(K.get('n', 10)); faces = [float(x) for x in K.get('faces', '-35,20,60').split(',')]; px = int(K.get('px', 170)); eye = float(K.get('eye', .3)); up = math.radians(float(K.get('up', 0))); ts = [float(x) for x in K['t'].split(',')] if 't' in K else None; n = len(ts) if ts else n
M = {m['slug']: m for m in json.load(open('assets/monsters/index.json'))}[slug]; W = 'build/art/work_K/poses'; os.makedirs(W, exist_ok=True)
stage(None); bg = next(x for x in bpy.context.scene.world.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.35, .4, .5, 1); bg.inputs[1].default_value = 1
h = hero(slug, clips[0], 0, wear=0); st = h['rig'].animation_data.nla_tracks[0].strips[0]; acts = {a.name.split('.')[0].split('_')[0]: a for a in bpy.data.actions}
lamp('SUN', (0, 0, 5), '#fff4e0', 3.2, to=(1.5, 2, 1.5))
sc = bpy.context.scene; r = sc.render; setup(4); sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; r.resolution_x = r.resolution_y = px; r.image_settings.file_format = 'PNG'; r.threads_mode, r.threads = 'FIXED', 2; r.use_persistent_data = True
sc.view_settings.view_transform = 'Standard'
rows = []; t0 = time.time()
for c in clips:
    for f in faces:
        row = []
        for i in range(n):
            t = ts[i] if ts else M['clips'][c]['seconds'] * (i + .3) / n
            if st.action != acts[c]: st.action = acts[c]
            st.action_frame_start, st.action_frame_end = t * r.fps, t * r.fps + 1; h['root'].rotation_euler.z = math.radians(f); bpy.context.view_layer.update()
            lo, hi = box_of(h); m = (lo + hi) / 2; s = max(hi.z - lo.z, hi.x - lo.x, (.8 if not up else 1) * (hi.y - lo.y)) * (1.15 if not up else 1)
            if sc.camera: bpy.data.objects.remove(sc.camera)
            camera((m.x, m.y - s * 1.9 * math.cos(up), m.z + s * 1.9 * math.sin(up)) if up else (m.x, m.y - s * 1.9, lo.z + (hi.z - lo.z) * eye), m, lens=62)
            r.filepath = f'/tmp/pose_{slug}_{os.getpid()}.png'; bpy.ops.render.render(write_still=True)
            im = Image.open(r.filepath).convert('RGBA'); b = Image.new('RGBA', im.size, (86, 96, 110, 255)); b.alpha_composite(im); d = ImageDraw.Draw(b); d.text((3, 2), f'{c[:3]} {t:.2f} f{f:.0f}', fill='white'); row.append(b.convert('RGB'))
        rows.append(row)
S = Image.new('RGB', (n * px, len(rows) * px))
for y, row in enumerate(rows):
    for x, im in enumerate(row): S.paste(im, (x * px, y * px))
S.save(f'{W}/{K.get("as", slug)}.jpg', quality=85); print('OK', slug, S.size, round(time.time() - t0), 's')
