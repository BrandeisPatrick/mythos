"""The card pictures of the deck Kitchen with its new dishes and machines: a dark kitchen of black brick and iron, and one light, the oven's.
field: the hearth and who stands in it. way: a card burns, an ingredient rolls out. make: the layers fall into their place. sign: served, though one part is only light."""
from art_fields import *
from art_spells import leafcard, rip
from art_ways import coin, frame, freeze
import ui

ui.DECKS.update(ui.NEW)
OVEN = dict(shadow='#1c1424', light='#ffe0b0', vignette=.35, bloom=.26, sat=.92)
EMBER, FIRE, PALE = '#d23c08', '#ff7a1e', '#ffd08a'


def dark_kitchen(sky=.35):
    stage(None); backdrop('#6a5c62', '#4a4658', '#5c5058'); world(sky * 1.6); GRADE.update(OVEN)


def bricks(y, x=(-12, 12), z=(-1, 14), size=(1.5, .62), arch=None, a='#5a4640', b='#2c2226', seed=3):
    """A wall of old bricks, each a little out of line; arch (x, z, r): an opening with straight sides below z."""
    q = np.random.RandomState(seed); g = Geo(); w, h = size
    for j in range(int((z[1] - z[0]) / h)):
        for i in range(int((x[1] - x[0]) / w) + 1):
            cx, cz = x[0] + (i + .5 * (j % 2)) * w, z[0] + (j + .5) * h
            if arch and (math.hypot(cx - arch[0], cz - arch[1]) < arch[2] + .62 if cz > arch[1] else abs(cx - arch[0]) < arch[2] + .85):
                continue
            g.box((cx, y + q.uniform(-.07, .07), cz - h / 2 + .03), (w * .95, .6, h * .90), 0, .07)
    geo(g, stone('brick', a, b, .9, 2.2, .7, cracks=.3), True, 40)
    k = y + .16; o = [(x[0], z[0]), (x[1], z[0]), (x[1], z[1]), (x[0], z[1])]           # the mortar behind them, with the same opening
    if arch:
        X, Z, R = arch; t = np.linspace(math.pi, 0, 49); inner = [(X - R, z[0])] + [(X + R * math.cos(q_), Z + R * math.sin(q_)) for q_ in t] + [(X + R, z[0])]
        o = [(x[0], z[0]), (x[0], z[1]), (x[1], z[1]), (x[1], z[0])] + inner[::-1]
    mesh([(u, k, v) for u, v in o], [tuple(range(len(o)))], solid('#1a1418', 1), False)


def planks(z=0.0, a='#6a4630', b='#34221c', y=(-7, 14)):
    """The heavy table."""
    g = Geo()
    for i in range(-9, 10):
        g.box((i * 1.35, sum(y) / 2, z - .3), (1.31, y[1] - y[0], .3), 0, .035)
    return geo(g, stone('oak', a, b, .7, 1.6, .5, cracks=.4), True, 40)


def forged_(h, rough=.5):
    """Iron of a kitchen, not chrome."""
    for m in {q.material for o in h['body'] for q in o.material_slots if q.material and q.material.name.startswith('metal')}:
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        for l in list(p.inputs['Roughness'].links):
            m.node_tree.links.remove(l)
        p.inputs['Roughness'].default_value = rough
    return h


def pull_apart(h, gaps, tilts=None):
    """Lifts the layers of Clubossus from each other: gaps for lay1 to lay8 and the cleaver."""
    freeze(h); B = h['rig'].pose.bones
    for i, up in enumerate(gaps):
        b = B['cleaver' if i == 8 else f'lay{i + 1}']; t = tilts[i] if tilts else (0, 0)
        b.matrix_basis = Matrix.Translation((0, up, 0)) @ Euler((math.radians(t[0]), 0, math.radians(t[1]))).to_matrix().to_4x4() @ b.matrix_basis
    bpy.context.view_layer.update(); return h


def of_light(h, bones, color, core, power):
    """All that hangs on these bones is not there yet: it is only light."""
    m = shine(color, power, .62, 'unborn'); nt, N, L = nodes(m); e = next(n for n in nt.nodes if n.type == 'EMISSION'); x = next(n for n in nt.nodes if n.type == 'MIX_SHADER')
    lw, c = N('ShaderNodeLayerWeight'), N('ShaderNodeValToRGB'); lw.inputs[0].default_value = .45; L(lw.outputs['Facing'], c.inputs[0]); L(c.outputs[0], e.inputs[0]); c.color_ramp.elements[0].color, c.color_ramp.elements[1].color = rgb(color), rgb(core)
    r = N('ShaderNodeMapRange'); L(lw.outputs['Facing'], r.inputs['Value']); r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .5, 1; L(r.outputs[0], x.inputs[0])
    for o in h['body']:
        names = [v.name for v in o.vertex_groups]
        on_ = np.array([bool(v.groups) and any(names[max(v.groups, key=lambda q: q.weight).group].startswith(b) for b in bones) for v in o.data.vertices])
        o.data.materials.append(m); k = len(o.data.materials) - 1
        for p in o.data.polygons:
            if on_[list(p.vertices)].all():
                p.material_index = k
    return h


@art
def field_kitchen():
    """Hallowed Ground: night in the kitchen. Small Tomatoad boils before the great hearth, and in its fire stands, black and huge, the feast it will be part of."""
    dark_kitchen(.30)
    camera((-.3, -6.0, .9), (.1, 2, 2.75), lens=33, focus=(-1.2, -.6, 1.4), f=6, roll=-2)
    X, Z, R = .55, 4.5, 5.0
    bricks(8, arch=(X, Z, R)); planks()
    g = Geo(); a = np.linspace(0, math.pi, 22)
    for i in range(21):                                                          # the iron lip of the hearth
        g.tube([(X + R * math.cos(t), 7.65, Z + R * math.sin(t)) for t in np.linspace(a[i], a[i + 1] - .012, 4)], .34, 10)
    for s in (-1, 1):
        g.tube([(X + s * R, 7.65, -.3), (X + s * R, 7.65, Z)], .34, 10)
    geo(g, solid('#2a262e', .42, .8), True, 50)
    m = shine(FIRE, 1.0); nt, N, L = nodes(m); e = next(n for n in nt.nodes if n.type == 'EMISSION'); c, s, r = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'); mr = N('ShaderNodeMapRange')
    L(c.outputs['Position'], s.inputs[0]); L(s.outputs['Z'], mr.inputs['Value']); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0, 10; L(mr.outputs[0], r.inputs[0]); L(r.outputs[0], e.inputs[0])
    q = r.color_ramp.elements; q[0].color, q[1].color = rgb('#ffc266'), rgb('#7a1c06'); k = q.new(.42); k.color = rgb('#f06a14')
    mesh([(-10, 13, -1), (12, 13, -1), (12, 13, 13), (-10, 13, 13)], [(0, 1, 2, 3)], m, False)
    b = hero('clubossus', 'idle', 0, at=(X + 1.0, 10.2, -1.0), face=16, size=2.0, glow=0, wear=0); soot = shine('#160a0a', 1)
    for o in b['body']:                                                          # nothing but an outline: a gleam on the cheese would look like a grin
        for q in o.material_slots:
            q.material = soot
    h = hero('tomatoad', 'idle', .4, face=20, size=.95, glow=1.0); stand(h, -1.35, .2, .0)
    lamp('AREA', (X, 7.0, 3.6), FIRE, 14, to=(-.6, -2, .5), size=5)
    lamp('AREA', (-4.2, -4.4, 3.4), '#ffd9b0', 3.2, to=(-1.2, 0, 1.2), size=1.8)
    lamp('AREA', (1, 1, 8), '#a8a4c0', 9, to=(1, 8, 7), size=5)


@art
def make_kitchen():
    """Stack It High: the ingredients come down one on the other round the glowing core, the lid and the cleaver last."""
    dark_kitchen(.35)
    camera((.5, -5.9, 1.35), (0, 0, 2.62), lens=31, focus=(0, -1.0, 2.4), f=6, roll=5)
    bricks(6.5, z=(-2, 13), a='#6e5248', b='#38292a'); planks()
    h = hero('clubossus', 'idle', 0, face=14, size=.96, glow=1.0)
    pull_apart(h, (.03, .06, .16, .30, .24, .10, .26, .34, .10), ((0, 0), (0, 0), (2, 3), (-3, 2), (4, -5), (0, 0), (-5, 6), (6, -9), (0, 0))); stand(h, 0, 0, .0)
    forged_(h); p = spot_of(h, 'lay4')
    lamp('POINT', (p.x, p.y, p.z - .1), FIRE, 2.6, size=.5); halo((0, 1.9, p.z + .2), 3.4, EMBER, .55, 1.6)
    lamp('AREA', (-3.4, -4.2, 4.2), '#ffe2bc', 4.6, to=(0, 0, 2.2), size=1.7)
    lamp('AREA', (3.2, 3.6, 4.6), '#ffb070', 9, to=(0, 0, 2.4), size=1.8); lamp('AREA', (-3.4, 2.6, 3), '#e8a884', 9, to=(0, 6.5, 3.4), size=3)


@art
def sign_kitchen():
    """Order Up!: Sandwyrm is served though an ingredient is missing; the upper half that nobody brought is made of light, and the trap stands open all the same."""
    dark_kitchen(.35)
    camera((-.3, -5.4, 1.75), (.0, 0, 1.95), lens=31, focus=(0, -1.2, 2.0), f=6, roll=-4); frame(.06, 0)
    bricks(7.5, z=(-2, 14), a='#5e4a46', b='#2e2428'); planks()
    h = hero('sandwyrm', 'idle', 0, face=-44, size=.82, glow=1.4); forged_(h); of_light(h, ('up',), '#ff5a0c', '#ff9c3c', 1.5)
    stand(h, .0, .5, .12)
    g = Geo(); g.lathe([(.01, .0), (2.0, .0), (2.3, .10), (2.32, .16), (2.25, .16), (1.95, .07), (.01, .07)], (0, .4, .02), 80); geo(g, solid('#3a363e', .35, .9), True, 40)
    w = spot_of(h, 'sun'); lamp('POINT', w + V3((.3, -.9, .1)), '#ffb04a', 2.2, size=.4); halo(w + V3((-.5, 1.6, .9)), 2.6, FIRE, .6, 1.8)
    lamp('AREA', (-3.4, -4.0, 3.6), '#ffe2bc', 4.2, to=(0, 0, 1.6), size=1.7); lamp('AREA', (3.4, 3.4, 5.0), '#ffb070', 9, to=(0, 0, 2.0), size=1.8); lamp('AREA', (2.5, 2.8, 4), '#c8a090', 7, to=(.6, 7.5, 3.4), size=3.5)


@art
def way_kitchen():
    """Everything in Its Place: at the foot of the emblem a card burns away, and out of the same fire comes what was missing: the wheel of cheese."""
    dark_kitchen(.35)
    camera((.3, -6.2, 1.5), (.1, 0, 2.5), lens=29.5, focus=(.2, -1.2, 2.3), f=6, roll=4); frame(.10, .01)
    bricks(6.5, z=(-2, 13), a='#5e4a46', b='#2e2428'); planks()
    coin('kitchen', (-.62, .9, 3.72), 1.22, face=6, tilt=-4, spin=4)
    leafcard((-1.25, -1.2, 1.45), (-14, -20, 12), 1.9, left=lambda v, f=rip(4, .42, -.5, .06): min(max(f(v), 0), .97), bend_=.10, edge=FIRE, power=7)
    halo((-1.75, -1.1, 1.5), 1.0, FIRE, .9, 2.0); sparks(26, (-2.3, -1.5, 1.3), (-1.3, -1.0, 3.0), '#ffa040', .014, 6, 3, (.25, 0, 1), .3, 4, near=2)
    h = hero('emmentail', 'idle', 0, face=-48, size=1.2, tilt=(-8, 12), glow=1.0); forged_(h); stand(h, .92, -1.2, .78)
    sweep([(-1.5, -1.0, .9), (-.5, -1.0, .45), (.6, -.6, .55), (1.9, -.3, 1.7)], [.2, .45, .5, .2], FIRE, 3.0, PALE, seed=3, alpha=.8)
    lamp('POINT', (-.3, -1.9, .7), FIRE, 2.4, size=.5)
    lamp('AREA', (-3.2, -4.4, 4.4), '#ffe2bc', 5, to=(0, 0, 2.6), size=1.7); lamp('AREA', (3.4, 2.6, 4.6), '#ffb070', 8, to=(.4, -.6, 2.4), size=1.8); lamp('AREA', (2.5, 2.4, 3.4), '#c8a090', 12, to=(.4, 6.5, 3.4), size=3.5)
