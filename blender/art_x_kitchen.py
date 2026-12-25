"""The card pictures of the deck Kitchen: six ingredients and the dishes made of them, in the last kitchen on the road. One thing in every picture, one lamp, one colour behind it.
field: a burger waits on the pass under the heat lamp. sign: the order bell, and two ingredients leap out of its light. way: a dish floats apart, layer by layer. make: everything, stacked."""
from art_fields import *
from art_ways import frame, freeze

FOOD = dict(shadow='#1c1820', light='#ffe8c4', vignette=.32, bloom=.20, sat=.95, contrast=1.0, finish=.62)
FIRE, PALE = '#ff8a2a', '#ffe0a0'


def dark_kitchen(sky=.35):
    stage(None); backdrop('#6a5c62', '#4a4658', '#5c5058'); world(sky * 1.6); GRADE.update(FOOD)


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


def food(slug, t=0.0, clip='idle', **k):
    """Food is not worn and does not shine by itself."""
    return hero(slug, clip, t, wear=0, glow=.4, **k)


def float_(h, **up):
    """Lifts single layers: name of the bone = (metres up, tilt to the side, tilt to us, turn)."""
    freeze(h)
    for n, (z, a, b, c) in up.items():
        q = h['rig'].pose.bones[n]; q.matrix_basis = Matrix.Translation((0, z, 0)) @ Euler((math.radians(b), math.radians(c), math.radians(a))).to_matrix().to_4x4() @ q.matrix_basis
    bpy.context.view_layer.update(); return h


def studio(at, key=4.6, rim=4, warm='#fff4e6', edge='#ffcfa0'):
    """The light of food photography: one large soft window from the front left, a warm edge from behind on both sides."""
    x, y, z = at; lamp('AREA', (x - 3.4, y - 4.2, z + 2.2), warm, key, to=at, size=2.6); lamp('AREA', (x + 3.4, y + 3.0, z + 2.4), edge, rim, to=at, size=1.8); lamp('AREA', (x - 3.2, y + 3.0, z + 1.6), edge, rim * .55, to=at, size=1.8)


def vapour_(at, h, seed=1, k=.30):
    """One calm curl of steam."""
    x, y, z = at; sweep([(x, y, z), (x + .34, y, z + h * .30), (x - .12, y, z + h * .62), (x + .30, y, z + h)], [.18, .46, .44, .12], '#fff0dc', .9, None, seed, .5, k)


@art
def field_kitchen():
    """Hallowed Ground: the pass, where the kitchen hands its work to the world. One great copper lamp keeps it warm; under it waits the House Burger."""
    dark_kitchen(.30)
    camera((-.25, -6.6, 1.75), (0, 0, 1.95), lens=36, focus=(0, -1.0, 1.0), f=6, roll=0)
    bricks(5.5, z=(-2, 12), a='#6e5044', b='#38282a'); planks(a='#7a5236', b='#3e281e')
    g = Geo(); g.lathe([(.10, 1.75), (.16, 1.62), (.26, 1.42), (.72, 1.10), (1.24, .52), (1.44, .0), (1.38, .0), (1.18, .48), (.68, 1.02), (.01, 1.2)], (0, .1, 2.95), 80); g.tube([(0, .1, 4.6), (0, .1, 9)], .05, 10)      # one great copper lamp
    geo(g, solid('#a85a30', .32, .9), True, 50); orb((0, .1, 3.22), .36, '#ffc060', 4, '#fff4d8'); halo((0, -.2, 2.95), 1.7, FIRE, .35, 2.0); lamp('SPOT', (0, .1, 3.1), '#ffdcae', 6.5, to=(0, -.1, .4), size=.5, angle=96, blend=.8)
    stand(food('burger', face=-14, size=1.0), 0, -.1, .02)
    lamp('AREA', (-3.4, -4.6, 2.6), '#fff2e4', 3.4, to=(0, 0, .9), size=2.4); lamp('AREA', (0, 3.2, 1.2), '#ffb070', 4, to=(0, 5.5, 2.0), size=3)


@art
def make_kitchen():
    """Stack It High: everything the kitchen has, one on the other; Clubossus, fresh from the stove."""
    dark_kitchen(.30)
    camera((-.35, -7.4, 1.15), (.12, 0, 1.98), lens=41, focus=(0, -1.2, 2.0), f=7, roll=-2)
    bricks(5.5, z=(-2, 13), a='#45434c', b='#201f28'); planks(a='#6a4834', b='#33241e'); halo((0, 2.2, 2.6), 3.6, '#ff8a3a', .55, 1.6)
    stand(food('clubossus', face=-26, size=1.0), .06, 0, .02); vapour_((-.05, .2, 3.45), 1.2, 3, .40); studio((0, 0, 1.9), 7.0, 5)


@art
def sign_kitchen():
    """Order Up!: the bell has been struck, and out of its light leap the two ingredients that were missing."""
    dark_kitchen(.34)
    camera((-.2, -7.2, 1.7), (0, 0, 2.35), lens=33, focus=(0, -.8, 1.6), f=7, roll=0); frame(.055, 0)
    bricks(5.5, z=(-2, 13), a='#5a2c34', b='#2e161e'); planks(a='#5e3c2a', b='#2e1e1a')
    g = Geo(); g.lathe([(.01, 1.32), (.5, 1.27), (.95, 1.08), (1.24, .74), (1.36, .40), (1.46, .30), (1.48, .24), (1.42, .22)], (0, -.3, .0), 90); g.lathe([(.01, 1.58), (.13, 1.56), (.18, 1.48), (.12, 1.40), (.07, 1.36), (.07, 1.26), (.01, 1.26)], (0, -.3, 0), 40); geo(g, solid('#d9a040', .22, .96), True, 50)
    g = Geo(); g.lathe([(.01, .20), (1.5, .20), (1.62, .15), (1.66, .06), (1.62, .0), (.01, .0)], (0, -.3, .0), 90); geo(g, solid('#1c1618', .35, .3), True, 50)
    halo((0, 2.4, 2.9), 2.9, '#ffb04a', .60, 1.7)
    for x, w in ((-1.0, .85), (1.0, .85)):
        sweep([(x * .10, .3, 1.5), (x * .45, .3, 2.1), (x * .95, .2, 2.8), (x * 1.25, .2, 3.3)], [w * .15, w * .6, w * .8, w * .35], FIRE, 2.2, PALE, int(4 + x), .8, .55)
    stand(food('tomato', face=6, size=.80, tilt=(24, -10)), -1.12, -.5, 2.45); stand(food('lettuce', face=-8, size=.76, tilt=(58, 10)), 1.12, -.5, 2.45)
    studio((0, 0, 2.2), 6.4, 4.5); lamp('POINT', (0, -.6, 2.2), '#ffd090', .8, size=.4)


@art
def way_kitchen():
    """Everything in Its Place: the dish opens in the air, bread, cheese, meat, bread, and every part is whole again."""
    dark_kitchen(.36)
    camera((.0, -8.0, 2.3), (0, 0, 2.10), lens=39, focus=(0, -1.0, 2.2), f=8, roll=0); frame(.06, 0)
    bricks(5.5, z=(-2, 13), a='#39505a', b='#1c2a32'); planks(a='#5a4234', b='#2a201c')
    h = food('cheeseburger', face=-12, size=1.0); float_(h, meat2=(.62, 3, 4, 0), cheese3=(1.42, -5, 6, 0), top4=(2.10, 5, -7, 0)); stand(h, 0, 0, .10)
    halo((0, 2.6, 2.9), 2.7, '#ffc070', .45, 1.6); studio((0, 0, 2.0), 6.6, 4.5)
