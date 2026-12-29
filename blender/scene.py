"""A monster as an illustration: in its place, in the middle of a deed, close, lit like a film.  illus.py slug w spp [key=value ...]"""
import sys, os, math, time
A = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, 'blender')
import art as a, json
from art import *
from battle import setup
M = {m['slug']: m for m in json.load(open('assets/monsters/index.json'))}
from art_next import scene
slug, w, spp = A[0], int(A[1]), int(A[2]); K = dict(x.split('=') for x in A[3:]); g = lambda k, d: type(d)(K.get(k, d))
CAST = dict(  # ground, clip, second, turn, zoom (1 = the whole figure is as high as the picture), where to look (0 feet .. 1 top), side, eye height, light behind, edge light, roll
    cindermaw=('dragon', 'attack', .55, 32, 1.45, .66, 0.0, .3, '#ff7a24', '#ffb45a', -7),
    rhincora=('fish', 'attack', .5, 40, 1.3, .5, 0.0, .5, '#5fd0ff', '#9fe8ff', 8),
    cerbaros=('myth', 'attack', .5, 28, 1.25, .62, 0.0, .3, '#ffd27a', '#ffe2a0', -5),
    onibara=('shadow', 'attack', .5, 20, 1.5, .68, 0.0, .3, '#8a7dff', '#c9b8ff', -6),
    arcandre=('magician', 'attack', .5, 14, 1.3, .6, 0.0, .3, '#9a7bff', '#ffe2a0', 5),
    tricoryx=('dragon', 'attack', .5, 16, 1.2, .6, 0.0, .3, '#ff7a24', '#ffb45a', 0))
AR = float(K.get('ar', .72))  # width to height: .72 a card, 1.78 the wide picture of a deck
gr, clip, t, face, zoom, up, sx, eye, back, edge, roll = CAST[slug]
clip, t, face, zoom, up, sx, eye, roll = K.get('clip', clip), g('t', t), g('face', float(face)), g('zoom', zoom), g('up', up), g('sx', sx), g('eye', eye), g('roll', float(roll)); s0 = time.time()
scene(gr, sky=g('sky', .35), dark=g('dark', .5)); GRADE.update(finish=.8, vignette=.3, contrast=1.08, bloom=.24, sat=1.12)
h = hero(slug, clip, t, face=face, glow=.8); lo, hi = box_of(h); c = (lo + hi) / 2; H = hi.z - lo.z; R = max(H * 1.12, (hi.x - lo.x) * .82 / AR) if AR < 1 else max(H, (hi.x - lo.x) / 1.25) * AR / 1.2
see = R / zoom; lens = 34; dist = see * lens / 36; look = Vector((c.x + sx * see, c.y, lo.z + H * up)); front = lo.y * .5 + c.y * .5
E_ = Vector((c.x - .16 * dist, front - dist, max(.12, lo.z + H * eye * .6))); camera(E_, look, lens=lens, focus=(look.x, front, look.z), f=6, roll=roll)
B = Vector((look.x, hi.y + H * .9, look.z + H * .12)); halo(B, see * 1.05, back, g('halo', 2.2), 1.3)
rs = np.random.RandomState(3)
for k in range(int(K.get('rays', 0))):                                                             # rays of light from behind the figure
    q = k / 9 * TAU + rs.uniform(-.2, .2); d = Vector((math.cos(q), 0, math.sin(q))); W_ = see * rs.uniform(.1, .26); sweep([B + d * see * .2, B + d * see * .8, B + d * see * 1.7], [W_ * .3, W_ * .8, W_ * 1.5], back, 2.6, edge, seed=k + 1, alpha=.7)
lamp('AREA', E_ + Vector((-see * .9, dist * .15, see * .9)), '#fff1dc', g('key', .6) * see * see, to=look, size=see * .5)      # key light, from upper left
lamp('AREA', (look.x + see * 1.1, hi.y + see * .5, look.z + see * .7), edge, g('rim', .8) * see * see, to=look, size=see * .4)       # edges
lamp('AREA', (look.x - see * 1.1, hi.y + see * .5, look.z + see * .4), back, g('rim', .8) * .8 * see * see, to=look, size=see * .4)
if int(K.get('bits', 0)): sparks(int(K['bits']), (look.x - see * .7, lo.y - see * .1, look.z - see * .5), (look.x + see * .7, hi.y, look.z + see * .5), edge, .006 * see, 8, 5, (.3, 0, 1), .4, 4, near=1.2)
mist(.006, '#aab0d8')
setup(spp); sc = bpy.context.scene; sc.cycles.volume_bounces, sc.cycles.volume_step_rate, sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = 0, 2, 4, 32
sc.view_settings.view_transform = 'Standard'; r = sc.render; r.image_settings.file_format, r.image_settings.color_depth = 'OPEN_EXR', '16'; r.resolution_x, r.resolution_y = w, round(w / AR); r.filepath = f'build/scene/{K.get("as", slug)}.exr'
r.threads_mode, r.threads = 'FIXED', 2
bpy.ops.render.render(write_still=True); develop(r.filepath, w).save(f"build/scene/{K.get('as', slug)}.png"); print('OK', slug, round(time.time() - s0), 's', [round(v, 2) for v in (*lo, *hi)])
