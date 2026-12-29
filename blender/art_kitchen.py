"""The card pictures of the deck Kitchen: warm morning light in the Corner Kitchen, coral and cream."""
from art_bird_puppy import SUNNY, wind
from art_fields import *
from art_ways import coin, freeze
import ui

ui.DECKS.update(ui.NEW)
WARM = {**SUNNY, 'shadow': '#5a2a3a', 'light': '#fff6e4'}


def checked(z=0.0, a='#f4e6cc', b='#e58a72', c='#cf5642', size=1.1, turn=20):
    """The cloth of the deck, laid over the counter."""
    m = solid(a, .85); nt, N, L = nodes(m); p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); g, mp, s = N('ShaderNodeNewGeometry'), N('ShaderNodeMapping'), N('ShaderNodeSeparateXYZ')
    mp.inputs['Rotation'].default_value[2] = math.radians(turn); mp.inputs['Scale'].default_value = (1 / size,) * 3; L(g.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], s.inputs[0]); half = []
    for k in 'XY':
        f, o = N('ShaderNodeMath'), N('ShaderNodeMath'); f.operation, o.operation = 'FRACT', 'GREATER_THAN'; o.inputs[1].default_value = .5; L(s.outputs[k], f.inputs[0]); L(f.outputs[0], o.inputs[0]); half.append(o)
    add, r = N('ShaderNodeMath'), N('ShaderNodeValToRGB'); L(half[0].outputs[0], add.inputs[0]); L(half[1].outputs[0], add.inputs[1]); dv = N('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 2; L(add.outputs[0], dv.inputs[0]); L(dv.outputs[0], r.inputs[0])
    e = r.color_ramp; e.interpolation = 'CONSTANT'; q = e.elements; q[0].color, q[1].position, q[1].color = rgb(a), .75, rgb(c); k = q.new(.25); k.color = rgb(b); L(r.outputs[0], p.inputs['Base Color'])
    return terrain(lambda X, Y: z + .035 * bumps(X, Y, .45, 3), m, (-16, 16), (-7, 14), 160)


def kitchen_wall(y=13, window=(4.5, 7.2), color='#f4dcc0'):
    """The far wall, pale, with a sunny window; everything there is soft and large."""
    mesh([(-30, y, -4), (30, y, -4), (30, y, 26), (-30, y, 26)], [(0, 1, 2, 3)], solid(color, 1), False); mesh([(-30, y - .1, -4), (30, y - .1, -4), (30, y - .1, 2.4), (-30, y - .1, 2.4)], [(0, 1, 2, 3)], solid('#e07860', .9), False)
    g = Geo(); g.box((0, y - .3, 2.3), (60, .5, .4), 0, .1)
    if window:
        x, z = window; w, h = 2.5, 3.4; mesh([(x - w, y - .15, z - h), (x + w, y - .15, z - h), (x + w, y - .15, z + h), (x - w, y - .15, z + h)], [(0, 1, 2, 3)], shine('#cfeaf8', 1.1), False)
        for a, b, r in (((x - w, z - h), (x - w, z + h), .22), ((x + w, z - h), (x + w, z + h), .22), ((x, z - h), (x, z + h), .13), ((x - w - .4, z - h), (x + w + .4, z - h), .3), ((x - w, z + h), (x + w, z + h), .22), ((x - w, z), (x + w, z), .13)): g.tube([(a[0], y - .35, a[1]), (b[0], y - .35, b[1])], r, 8)
    geo(g, solid('#fff6e6', .7), True, 40)


def morning(key=3.0, way=(-.8, .4, -.7), front=2.6, at=(0, 0, 1.4)):
    lamp('SUN', (0, 0, 9), '#ffe8c4', key, to=V3((0, 0, 9)) + V3(way), size=.25); lamp('AREA', (-3.4, -4.8, 3.0), '#fff2e0', front, to=at, size=2.4)


def basket(at, r, h, color='#c8904c', deep='#8a5830'):
    """A wide basket of woven straw, its rim twisted."""
    x, y, z = at; g = Geo(); a = np.linspace(0, TAU, 145); rows = 7
    for i in range(rows):
        q = r * (.74 + .26 * (i / (rows - 1)) ** .8); s_ = 1 if i % 2 else -1; w = .045 * s_ * np.sin(a * 18); g.tube(np.stack([x + (q + w) * np.cos(a), y + (q + w) * np.sin(a), a * 0 + z + .09 + h * .86 * i / (rows - 1)], -1), h * .085, 8)
    for i in range(36): t = i * TAU / 36 + TAU / 72; g.tube([(x + r * k * math.cos(t), y + r * k * math.sin(t), z + v * h) for k, v in ((.73, .02), (.86, .3), (.97, .65), (1.0, .95))], .035, 6)
    geo(g, stone('straw', color, deep, .8, 3, .3, cracks=0)); g = Geo()
    for k in range(3): g.tube(np.stack([x + (r + .07 * np.cos(a * 14 + k * TAU / 3)) * np.cos(a), y + (r + .07 * np.cos(a * 14 + k * TAU / 3)) * np.sin(a), z + h + .07 * np.sin(a * 14 + k * TAU / 3)], -1), .07, 8)
    geo(g, stone('straw2', '#e8b46c', '#b07840', .8, 3, .3, cracks=0)); g = Geo(); g.lathe([(r * .9, h * .55), (.01, h * .55)], (x, y, z), 40); geo(g, solid('#6a4028', .9))


def half_loaf(z, up, r=1.75, at=(0, 0), tilt=0.0):
    """One half of a round loaf; up: the crumb looks upwards."""
    s_ = 1 if up else -1; c, w = Geo(), Geo(); c.lathe([(.01, -.62 * s_), (r * .55, -.60 * s_), (r * .86, -.44 * s_), (r * 1.0, -.18 * s_), (r * .985, -.02 * s_)][::s_], (0, 0, 0), 60, wave=lambda a, h: 1 + .012 * np.sin(a * 5) + .01 * np.sin(a * 9 + 1)); w.lathe([(r * .985, -.02 * s_), (r * .93, .035 * s_), (.01, .05 * s_)][::s_], (0, 0, 0), 60)
    for o in (geo(c, stone('crust', '#d08a3c', '#a8602a', .6, 1.6, .25, cracks=0)), geo(w, stone('crumb', '#fbe8c0', '#ecd09a', .95, 4, .4, cracks=0))): o.location, o.rotation_euler = (*at, z), (0, math.radians(tilt), 0)


@art
def field_kitchen():
    """The Corner Kitchen in the morning: the little loaf holds up its shield, and the steam over the red pan takes the shape of the giant that is still to be made."""
    stage(None); backdrop('#e4ecf2', '#c4d4e4', '#d8e4ec'); world(.42); GRADE.update(WARM)
    camera((-.8, -5.3, .7), (.1, 0, 1.85), lens=30, focus=(-.6, -.4, .8), f=8, roll=-3); kitchen_wall(16, None)
    mesh([(-30, 15.6, -4), (30, 15.6, -4), (30, 15.6, 26), (-30, 15.6, 26)], [(0, 1, 2, 3)], solid('#4c94a8', 1), False)
    q = np.random.RandomState(4); L = frozen(hero('clubossus', 'attack', .4, at=(1.0, 9.0, 1.9), face=10, size=2.2))
    cloud(plus(L, [(1.25 + q.normal(0, .8), 9 + q.normal(0, .4), .4 + .22 * k, 1.0) for k in range(7)]), vapour('#e4e2e4', soft=.2), .055, ((.8, .10), (.35, .06), (.16, .03)), (1.5, 4))
    g = Geo(); g.lathe([(2.6, 0), (2.9, .25), (3.0, 1.35), (3.15, 1.5), (3.0, 1.62), (2.8, 1.5), (2.7, .8), (.01, .7)], (1.25, 8.6, -.05), 60); g.tube([(4.15, 8.2, .9), (4.95, 7.9, 1.1), (5.05, 8.7, 1.15), (4.95, 9.4, 1.1), (4.15, 9.2, .9)], .16, 10, smooth=4); geo(g, solid('#d84430', .28), True, 50)
    checked()
    for slug, clip, t, x, y, f, k in (('emmentail', 'attack', .3, .02, .55, 34, .95), ('porkullis', 'attack', 1.2, 1.42, .35, 8, .98), ('tomatoad', 'attack', .9, .42, -1.15, 16, .80), ('loafric', 'summon', .9, -1.22, -.55, 26, 1.0)):
        stand(hero(slug, clip, t, face=f, size=k, glow=.3), x, y, .92 if slug == 'emmentail' else .02)
    morning(2.4, (-.85, .25, -.6), 1.6, (-1.0, 0, 1)); lamp('AREA', (-7, 5, 5), '#ffe4c0', 9, to=(.9, 9, 4), size=4); lamp('SPOT', (2.8, 3.8, 4.4), '#ffe8b8', 9, to=(-.8, 0, 1), size=.4, angle=36)


@art
def way_kitchen():
    """Everything in its Place: before the emblem stands the basket; two sit in it already, cheese and tomato jump in."""
    stage(None); backdrop('#e8ecf0', '#ccd8e4', '#dce4ec'); world(.5); GRADE.update(WARM)
    camera((.4, -6.6, 1.0), (0, 0, 2.05), lens=37, focus=(0, -.8, 1.6), f=6, roll=5); kitchen_wall(13, (-4.6, 7.4)); checked()
    coin('kitchen', (.10, 2.3, 3.35), 1.42, face=-4, tilt=-3, spin=5)
    basket((0, -.35, 0), 1.62, .74)
    for slug, clip, t, x, y, z, f, k, tilt in (('porkullis', 'attack', 1.2, .66, -.25, .42, 14, .84, 0), ('loafric', 'summon', .9, -.70, -.35, .42, 14, .92, 0), ('emmentail', 'attack', .3, -1.28, -.6, 2.05, 48, .82, -16), ('tomatoad', 'attack', .3, 1.30, -.8, 1.95, -34, .72, -14)):
        stand(hero(slug, clip, t, face=f, size=k, tilt=(tilt, 0), glow=.3), x, y, z)
    wind([[(-2.5, -.2, .7), (-2.3, -.3, 1.6), (-1.9, -.4, 2.1), (-1.5, -.5, 2.3)], [(2.5, -.4, .5), (2.35, -.5, 1.3), (2.0, -.6, 1.8), (1.6, -.7, 2.05)]], '#fff6de', .9, .5, .28)
    morning(2.3, (-.7, .45, -.75), 1.8, (0, -.6, 1.6)); lamp('SPOT', (3.2, 3.6, 5.5), '#fff2dc', 7, to=(0, -.4, 1.8), size=.4, angle=46)


@art
def sign_kitchen():
    """The great sandwich: toast, ham, patty and salad come down one on the other, the pick with the olive last; the arms already hold on to the board."""
    stage(None); backdrop('#e8ecf0', '#ccd8e4', '#dce4ec'); world(.5); GRADE.update(WARM)
    camera((-.9, -7.6, .9), (.05, 0, 1.72), lens=42, focus=(0, -.8, 2.0), f=7, roll=-5); kitchen_wall(13, (3.4, 5.6), '#58a0b0'); checked()
    h = freeze(hero('clubossus', 'summon', 1.30, face=-20, size=.92, glow=.3)); b = next(b for b in h['rig'].pose.bones if any(k in b.name for k in ('pick', 'olive', 'spear'))); print('PICK', b.name); b.matrix = Matrix.Translation(h['rig'].matrix_world.to_3x3().inverted() @ V3((0, 0, -1.15))) @ b.matrix; bpy.context.view_layer.update(); lo, hi = box_of(h); h['root'].location += V3((.05 - (lo.x + hi.x) / 2, -.2 - (lo.y + hi.y) / 2, .02 - lo.z)); bpy.context.view_layer.update()
    for x, y, s, k in ((-1.7, -.6, .7, .35), (1.7, -.4, .8, .35), (0, .9, 1.1, .3)):  # flour puffs up where it lands
        halo((x, y, .35), s, '#fff2dc', k, 1.3)
    morning(2.3, (-.7, .45, -.75), 1.9, (0, -.6, 2.0)); lamp('SPOT', (3.2, 3.6, 6.5), '#fff2dc', 9, to=(0, -.2, 2.6), size=.4, angle=50)


@art
def make_kitchen():
    """Stack It High: between two halves of a loaf the ingredients leap onto each other, ham below, then cheese, the tomato on top."""
    stage(None); backdrop('#e8ecf0', '#ccd8e4', '#dce4ec'); world(.5); GRADE.update(WARM)
    camera((.7, -7.4, 1.5), (0, 0, 2.3), lens=35.5, focus=(0, -.8, 1.9), f=7, roll=6); kitchen_wall(13, (-4.2, 6.6), '#6cae9c'); checked()
    half_loaf(.60, True, 1.62); half_loaf(4.72, False, 1.5, (.1, 0), -9)
    for slug, clip, t, x, z, f, k, tilt in (('porkullis', 'attack', 1.2, 0, .62, 26, .98, 0), ('emmentail', 'attack', .3, -.12, 2.02, -32, .92, -6), ('tomatoad', 'attack', .3, .10, 3.12, 20, .84, -10)):
        stand(hero(slug, clip, t, face=f, size=k, tilt=(tilt, 0), glow=.3), x, -.15, z)
    wind([[(-1.9, -.3, .9), (-2.0, -.4, 1.8), (-1.8, -.4, 2.7), (-1.3, -.4, 3.4)], [(1.9, -.3, .8), (2.05, -.4, 1.7), (1.85, -.4, 2.6), (1.4, -.4, 3.3)]], '#fff6de', 1.0, .5, .30)
    morning(2.3, (-.7, .45, -.75), 1.9, (0, -.6, 1.9)); lamp('SPOT', (3.2, 3.6, 6.0), '#fff2dc', 8, to=(0, -.2, 2.2), size=.4, angle=50)
