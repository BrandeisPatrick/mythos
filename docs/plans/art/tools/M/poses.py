"""Contact sheet of a monster: which second of which clip, seen from where.
  /opt/blender-venv/bin/python build/art/work_M/poses.py <slug> [clips=attack:8,summon:6] [views=20/5,60/-15] [w=230]   -> build/art/work_M/pose_<slug>.jpg
views: how far the monster turns (0 looks at us) / how high the eye stands in degrees."""
import sys, os, math, json
A = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, 'blender'); sys.path.insert(0, 'build/art/work_M')
from art import *
from battle import setup
from PIL import Image, ImageDraw
slug = A[0]; K = dict(x.split('=', 1) for x in A[1:]); w = int(K.get('w', 230))
m = {q['slug']: q for q in json.load(open('assets/monsters/index.json'))}[slug]; D = m['clips']
stage(None, sky=.55); backdrop('#5a6070', '#c8d0dc')
h = hero(slug, 'idle', 0, glow=float(K.get('glow', .8)), fx='fx' in K); rig = h['rig']
acts = {a.name.split('.')[0].split('_')[0]: a for a in bpy.data.actions}
def pose(clip, t):
    ad = rig.animation_data
    for k in list(ad.nla_tracks): ad.nla_tracks.remove(k)
    st = ad.nla_tracks.new().strips.new('pose', 0, acts[clip]); f = t * bpy.context.scene.render.fps
    st.action_frame_start, st.action_frame_end, st.extrapolation = f, f + 1, 'HOLD'; bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
sun = lamp('SUN', (0, 0, 9), '#fff2e0', 3.2, to=(1.5, 4, 2)); setup(10); sc = bpy.context.scene; sc.cycles.max_bounces = 2; r = sc.render; r.resolution_x = r.resolution_y = w; r.threads_mode, r.threads = 'FIXED', 3
r.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Standard'
rows = []
for c in K.get('clips', 'attack:8,summon:6').split(','):
    n, k = c.split(':'); T = [float(x) for x in k.split('+')] if '+' in k or '.' in k else [D[n]['seconds'] * i / (int(k) - 1) for i in range(int(k))]; rows += [(n, t) for t in T]
views = [tuple(map(float, v.split('/'))) for v in K.get('views', '20/5,60/-15').split(',')]
S = Image.new('RGB', (w * len(rows), w * len(views))); d = ImageDraw.Draw(S)
for i, (n, t) in enumerate(rows):
    pose(n, t)
    for j, (f, p) in enumerate(views):
        h['root'].rotation_euler.z = math.radians(f); bpy.context.view_layer.update(); lo, hi = box_of(h); c = (lo + hi) / 2; R = max(hi.x - lo.x, hi.z - lo.z, (hi.y - lo.y) * .6) * 1.25
        q = math.radians(p); D_ = R * 1.6; e = c + Vector((0, -math.cos(q), math.sin(q))) * D_
        if sc.camera: bpy.data.objects.remove(sc.camera)
        camera(e, c, lens=50); r.filepath = f'/tmp/pose_{os.getpid()}.png'; bpy.ops.render.render(write_still=True); S.paste(Image.open(r.filepath).convert('RGB'), (i * w, j * w)); d.text((i * w + 4, j * w + 4), f'{n} {t:.2f}  {f:.0f}/{p:.0f}', fill='#ff0')
S.save(f'build/art/work_M/pose_{slug}{K.get("tag", "")}.jpg', quality=85); print('OK', S.size)
