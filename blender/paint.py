"""A monster as the picture of its card: in its own world, in the pose its maker chose, framed by itself.
  paint.py slug w [spp=14] [ar=.72] [any setting of FRAME: face= roll= clip= t= fill= ...]     -> build/scene/<slug>.png
  paint.py slug 480 ar=.667 spp=12 card=80      also as the picture of its card: assets/monsters/<slug>/<slug>_pic.webp
What the eye has corrected for single monsters stands in blender/paint.json: { slug: { face: 40, ... } }."""
import sys, os, math, time, json, re, ast
A = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, 'blender')
import art as a
from art import *
from art_next import scene
from battle import setup
from bpy_extras.object_utils import world_to_camera_view as seen
M = {m['slug']: m for m in json.load(open('assets/monsters/index.json'))}
slug, w = A[0], int(A[1]); K = dict(x.split('=') for x in A[2:]); s0 = time.time(); m = M[slug]
# deck: its ground, the light behind, the light on the edges
LIGHT = dict(Dragon=('dragon', '#ff7a24', '#ffb45a'), Magician=('magician', '#8f6bff', '#ffdf9a'), Fish=('fish', '#4fc4ff', '#9fe8ff'), Tech=('tech', '#28a8ff', '#ff5a4a'), Sports=('sports', '#ffb347', '#fff0c8'), Myth=('myth', '#ffc85a', '#fff0c0'),
    Undead=('undead', '#39c8c0', '#a8ffe6'), Garden=('garden', '#b8e04a', '#fff2a0'), Dino=('dino', '#ff9a4a', '#ffd9a0'), Shadow=('shadow', '#7a70ff', '#c9b8ff'), Candy=('candy', '#ff8fc4', '#fff0e0'), Clockwork=('clockwork', '#ff9a4a', '#ffd890'),
    Pixel=('arcade', '#2fd0ff', '#ff6ad0'), Racer=('racer', '#c8f030', '#5ad8ff'), Topology=('topology', '#a08cff', '#8ff5e8'), Trooper=('trooper', '#ff8a3a', '#d8e68a'), Starship=('starship', '#6a8cff', '#ffc0f0'), Bird=('bird', '#ffd08a', '#ffffff'),
    Egypt=('egypt', '#ffb63a', '#7ab8ff'), Norse=('norse', '#6ab8ff', '#ffc890'), Puppet=('puppet', '#ff5a8a', '#ffd9a0'), Hero=('hero', '#ff4aa0', '#5ad8ff'), Kitchen=('kitchen', '#ff9a5a', '#fff0c8'))
def chosen(slug):
    """The pose its maker painted the first card in: dict(clip, frame, yaw ...) in the monster's own file."""
    for root, _, files in os.walk('blender'):
        for f in files:
            if f != slug + '.py': continue
            for n in ast.walk(ast.parse(open(os.path.join(root, f)).read())):
                for k in getattr(n, 'keywords', []) if isinstance(n, ast.Call) else []:
                    if k.arg == 'card' and isinstance(k.value, ast.Call):
                        d = {}
                        for q in k.value.keywords:
                            try: d[q.arg] = ast.literal_eval(q.value)
                            except ValueError: pass
                        return d
    return {}
P, own = chosen(slug), (json.load(open('blender/paint.json')) if os.path.exists('blender/paint.json') else {}).get(slug, {})
clips = m['clips']; clip = P.get('clip', 'idle'); fps = 30
if clip not in clips: clip, P['frame'] = 'attack', clips['attack'].get('hit', 1) * .45 * fps
size, great = m['size'], m['level'] >= 7
long_ = size[1] / max(size[0], size[2] * .8)                                                                   # a shark, a snake, a car: it is shown more from the side
F = dict(rise=0., clip=clip, t=P.get('frame', 0) / fps, face=max(-60, min(60, P.get('yaw', 26))) if long_ < 1.35 else 52, roll=0., fill=1.12 if great else 1.0, low=.13, top=.94, over=1.16, eye=.3 if great else .42, sky=.35, dark=.5, halo=1.9, key=.52, rim=1.0, bits=10, lens=34., back='', edge='', ar=.72, spp=14, ground='', sx=0.)
# what is known by its whole shape is shown whole and upright, a little from above: a dish by its layers, a knot by its loops
own = {**dict(Kitchen=dict(face=22, roll=0, over=.9, rise=.2), Topology=dict(face=20, roll=0, over=.95, rise=.42)).get(m['deck'], {}), **own}
for d in (own, K): F.update({k: type(F[k])(v) for k, v in d.items() if k in F})
gr, back, edge = LIGHT[m['deck']]; gr, back, edge = F['ground'] or gr, F['back'] or back, F['edge'] or edge; AR = F['ar']
scene(gr, sky=F['sky'], dark=F['dark']); GRADE.update(finish=.8, vignette=.3, contrast=1.08, bloom=.24, sat=1.12)
r = bpy.context.scene.render; r.resolution_x, r.resolution_y = w, round(w / AR)
h = hero(slug, F['clip'], F['t'], face=F['face'], glow=.8); lo, hi = box_of(h); c = (lo + hi) / 2; H = hi.z - lo.z
def points():
    dg, l = bpy.context.evaluated_depsgraph_get(), []
    for o in h['body']:
        e = o.evaluated_get(dg); co = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[::7]
        l.append(co @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation))
    return np.concatenate(l)
def frame(roll):
    """The eye goes nearer or farther, up or down, until the figure fills its place. -> what part of the height it takes"""
    global cam, look, see, E_, dist
    Q = points(); near = float(np.percentile(Q[:, 1], 25)); see, look = max(H * 1.2, (hi.x - lo.x) / AR), c.copy()
    for _ in range(6):
        dist = see * F['lens'] / 36; E_ = Vector((look.x - .16 * dist, front - dist, max(.12, lo.z + H * F['eye'] * .6) + F['rise'] * dist))
        if cam: bpy.data.objects.remove(cam)
        cam = camera(E_, look, lens=F['lens'], focus=(look.x, near, look.z), f=8, roll=roll); bpy.context.view_layer.update()
        inv = np.array(cam.matrix_world.inverted()); q = (np.c_[Q, np.ones(len(Q))] @ inv.T)[:, :3]; k = F['lens'] / 36; x, y = q[:, 0] / -q[:, 2] * k, q[:, 1] / -q[:, 2] * k   # 0 the middle, .5 the upper edge
        x0, x1, y0, y1 = np.percentile(x, .3), np.percentile(x, 99.7), np.percentile(y, .2), np.percentile(y, 99.9); high, side = y1 - y0, x1 - x0
        s = max(high / ((F['top'] - F['low']) * F['fill']), side / (F['over'] * AR)); see *= s
        full = high / s; mx = (x0 + x1) / 2; my = y1 - (F['top'] - .5) * s if full > .62 else (y0 + y1) / 2 - .06 * s   # the head stays under the upper edge, what is too much goes at the feet; a flat one lies in the middle
        spill = max(0, side / s - AR * .96) / 2; mx += (1 if F['face'] >= 0 else -1) * (spill * 1.1 + (.02 * AR if spill else 0)) * s - F['sx'] * AR * s               # and at the tail, not at the head
        R3 = cam.matrix_world.to_3x3(); D = (look - E_).length; look = look + (R3 @ Vector((1, 0, 0)) * mx + R3 @ Vector((0, 1, 0)) * my) * D / k
    return full
cam = None; front = lo.y * .5 + c.y * .5
def turn(f):
    global lo, hi, c, H, front
    h['root'].rotation_euler.z = math.radians(f); F['face'] = f; bpy.context.view_layer.update(); lo, hi = box_of(h); c = (lo + hi) / 2; H = hi.z - lo.z; front = lo.y * .5 + c.y * .5
full = frame(F['roll'])
if full < .62 and not {'face', 'roll'} & {*own, *K}:                                                            # long and flat: more from the front or the side, and aslant
    sg, best = (1 if F['face'] >= 0 else -1), (0, F['face'], 0.)
    for f_ in (12, 34, 58):
        for r_ in (0, 14, 24):
            turn(sg * f_); v = frame(-sg * r_) - r_ * .004 - (.06 if f_ == 12 else 0)
            if v > best[0]: best = (v, sg * f_, -sg * r_)
    turn(best[1]); F['roll'] = float(best[2]); full = frame(F['roll'])
B = Vector((look.x, hi.y + H * .9, look.z + see * .1)); halo(B, see * 1.05, back, F['halo'], 1.3)
lamp('AREA', E_ + Vector((-see * .9, dist * .15, see * .9)), '#fff1dc', F['key'] * see * see, to=look, size=see * .5)      # key light, from upper left
lamp('AREA', (look.x + see * 1.1, hi.y + see * .5, look.z + see * .7), edge, F['rim'] * see * see, to=look, size=see * .4)   # edges
lamp('AREA', (look.x - see * 1.1, hi.y + see * .5, look.z + see * .4), back, F['rim'] * .8 * see * see, to=look, size=see * .4)
if F['bits']: sparks(F['bits'], (look.x - see * .7, lo.y - see * .1, look.z - see * .5), (look.x + see * .7, hi.y, look.z + see * .5), edge, .005 * see, 8, 5, (.3, 0, 1), .4, 4, near=1.2)
mist(.006, '#aab0d8')
setup(F['spp']); sc = bpy.context.scene; sc.cycles.volume_bounces, sc.cycles.volume_step_rate, sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = 0, 2, 4, 32
sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format, r.image_settings.color_depth = 'OPEN_EXR', '16'; r.resolution_x, r.resolution_y = w, round(w / AR); name = K.get('as', slug); os.makedirs('build/scene', exist_ok=True)
r.filepath = f'build/scene/{name}_{os.getpid()}.exr'; r.threads_mode, r.threads = 'FIXED', int(K.get('threads', 2))
bpy.ops.render.render(write_still=True); im = develop(r.filepath, w); im.save(f'build/scene/{name}.png'); os.remove(r.filepath)
if 'card' in K: im.convert('RGB').save(f'assets/monsters/{slug}/{slug}_pic.webp', quality=int(K['card']), method=6)   # the picture on its card; tools/pack.py puts it into the list
print('OK', slug, round(time.time() - s0), 's', {k: F[k] for k in ('clip', 't', 'face', 'roll')}, 'high', round(float(full), 2))
