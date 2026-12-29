"""The card pictures of the deck Kitchen: six ingredients and the dishes made of them, in the last kitchen on the road. One thing in every picture, one lamp, one colour behind it.
field: a burger waits on the pass under the heat lamp. sign: the order bell, and two ingredients leap out of its light. way: a dish floats apart, layer by layer. make: Cook, the card that makes one dish of several ingredients: they fly up from the pan over the fire and come down as one."""
from art_fields import *
from art_spells import hold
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


def fire(seed=1, tongues=5, n=512, wide=1.0, lean=0.0, reach=(.55, .98), dim=0.0):
    """A sheet of painted fire, colour and cover: tongues that sway and thin out above, one glowing body below; from dim (a part of the height) downwards it sinks back to dark red."""
    g = np.random.RandomState(seed); w = int(n * wide); y, x = np.mgrid[1:0:n * 1j, 0:wide:w * 1j]; heat, gap, soft = np.zeros(x.shape), wide / tongues, .05 + .16 * np.clip(1 - y / .75, 0, 1)
    x = x + .012 * np.sin(23 * y + 9 * x + seed) + .007 * np.sin(51 * y - 17 * x)
    for k in range(tongues):
        mid = 1 - abs((k + .5) / tongues * 2 - 1) ** 2.2 * .45; c0, top, w0 = (k + .5 + g.uniform(-.2, .2)) * gap, g.uniform(*reach) * mid, gap * g.uniform(.66, .95)
        A, ph, f = g.uniform(.05, .11) * g.choice((-1, 1)), g.uniform(0, 1.2), g.uniform(4.6, 7.2); s = np.clip(y / top, 0, 1.3)
        c = c0 + lean * y + A * (np.sin(ph + f * y) - np.sin(ph)) * s; W = w0 * np.clip(1 - s, 0, None) ** .8 * (.74 + .36 * np.sin(np.pi * np.clip(s * 1.2 + .15, 0, 1))) + 1e-3
        heat += np.exp(np.clip(np.where(s < 1, 1 - np.abs(x - c) / W, -1), -1, 1) * (1 - .5 * s) / soft)      # many tongues melt into one where they are broad
    heat = soft * np.log(heat + 1e-9); step = lambda t, q=.10: (lambda k: k * k * (3 - 2 * k))(np.clip((heat - t) / q, 0, 1))[..., None]; cover = step(0, .08)[..., 0]
    heat = heat + .16 * np.clip(1 - np.abs(y - dim - .16) / .30, 0, 1) - 1.1 * np.clip((dim - y) / .34, 0, 1); c = np.zeros(x.shape + (3,)) + rgb('#a81c08')[:3]
    for col, t, q in (('#ea440c', .0, .16), ('#ff7a16', .16, .24), ('#ffa82e', .42, .26), ('#ffd466', .74, .26)): c = c * (1 - step(t, q)) + np.array(rgb(col)[:3]) * step(t, q)
    return np.dstack([c * (1 - .80 * np.clip((dim - y) / .30, 0, 1))[..., None], cover * (1 - .5 * np.clip(y, 0, 1) ** 2) * np.clip(np.minimum(x, wide - x) / .04, 0, 1)])[::-1]


def blaze(at, w, h, seed=1, tongues=5, power=1.5, lean=0.0, turn=0, cover=1.0, reach=(.55, .98), dim=-1.0):
    """Painted fire standing at `at` (the middle of its foot), turned to the camera."""
    px = fire(seed, tongues, 512, w / h, lean, reach, dim).astype(np.float32); H, W, _ = px.shape
    im = bpy.data.images.new('fire', W, H, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(px.ravel()); im.pack()
    m = shine('#ffffff', power, .5, 'fire'); nt, N, L = nodes(m); e, x = next(n for n in nt.nodes if n.type == 'EMISSION'), next(n for n in nt.nodes if n.type == 'MIX_SHADER'); t, k = N('ShaderNodeTexImage'), N('ShaderNodeMath')
    t.image, t.extension = im, 'CLIP'; L(t.outputs[0], e.inputs[0]); k.operation = 'MULTIPLY'; k.inputs[1].default_value = cover; L(t.outputs[1], k.inputs[0]); L(k.outputs[0], x.inputs[0])
    cam = bpy.context.scene.camera; right = (cam.matrix_world.to_3x3() if cam.matrix_world != Matrix() else cam.rotation_euler.to_matrix()) @ V3((1, 0, 0)); right = Matrix.Rotation(math.radians(turn), 3, 'Y') @ V3((right.x, right.y, 0)).normalized(); up = Matrix.Rotation(math.radians(turn), 3, 'Y') @ V3((0, 0, 1)); p = V3(at)
    o = mesh([p - right * w / 2, p + right * w / 2, p + right * w / 2 + up * h, p - right * w / 2 + up * h], [(0, 1, 2, 3)], m, False, 'fire'); uv = o.data.uv_layers.new(name='uv')
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
    return bare(front(o, 2))


def iron():
    """Old cast iron: nearly black, dull, worn bright where hands and spoons have been."""
    m = solid('#0c0c10', .46, .35); age(m, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), .9, 'metal'); return m


def pan(at, r=1.75, handle=-52, tilt=(0, 0), long=2.6):
    """A heavy black pan. handle: where its handle points (0 right, -90 to us); tilt: degrees about x and y."""
    g = Geo(); b = r * .80
    g.lathe([(.01, .0), (b * .94, .0), (b, .03), (r * .97, .44), (r, .50), (r * 1.03, .52), (r * 1.035, .48), (r * 1.00, .42), (b + .05, -.05), (b * .94, -.10), (.01, -.10)], (0, 0, 0), 110)
    a = math.radians(handle); d = V3((math.cos(a), math.sin(a), 0)); s = d.cross(V3((0, 0, 1)))
    rows = [(r * .985, .40, .23, .07), (r + .25, .47, .15, .06), (r + .6, .56, .125, .055), (r + long * .7, .72, .15, .065), (r + long, .80, .19, .07), (r + long + .12, .81, .12, .05)]
    V, F, n = [], [], 20
    for q, z, w, t in rows:
        for k in range(n): u = TAU * k / n; V.append(d * q + V3((0, 0, z)) + s * w * math.copysign(abs(math.cos(u)) ** .6, math.cos(u)) + V3((0, 0, t * math.copysign(abs(math.sin(u)) ** .8, math.sin(u)))))
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n)] + [tuple(range(n)), tuple((len(rows) - 1) * n + k for k in range(n))]
    m = iron(); o = geo(g, m, True, 40); h = mesh(V, F, m, name='handle'); q = h.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 2
    M = Matrix.Translation(V3(at)) @ Euler([math.radians(x) for x in (*tilt, 0)]).to_matrix().to_4x4()
    for x in (o, h): x.matrix_world = M @ x.matrix_world; front(x)
    return M


def toss(h, M=Matrix(), **parts):
    """Throws the layers of a dish: name of the bone = (x, y, z, turned about x, y, z), in the room of the pan M."""
    hold(h); rig = h['rig']; W = rig.matrix_world
    for n, (x, y, z, a, b, c) in parts.items():
        q = rig.pose.bones[n]; B = W @ q.matrix; p = B.translation.copy()
        q.matrix = W.inverted() @ M @ Matrix.Translation(p + V3((x, y, z))) @ Euler([math.radians(v) for v in (a, b, c)]).to_matrix().to_4x4() @ Matrix.Translation(-p) @ B
        bpy.context.view_layer.update()
    return h


def stove(x=0, lean=0.0, power=1.3, k=1.0):
    """The fire: a dark red wall of it far behind, the strong one round the pan, a low one before it. Its foot lies below the edge of the picture and is dark, for the name stands there."""
    blaze((x, 2.4, -5.2), 9.0, 10.0 * k, 3, 5, power * .40, lean, cover=.8, reach=(.74, .98), dim=.40); blaze((x + .1, .9, -4.6), 7.4, 7.6 * k, 6, 5, power, lean, reach=(.74, .97), dim=.46); blaze((x - .2, -1.9, -4.2), 6.6, 5.0, 14, 4, power * .9, lean * .5, reach=(.72, .95), dim=.62)
    halo((x, 1.2, .5), 2.6, '#ff8a2a', .55, 1.7)
    lamp('POINT', (x, -2.6, -.4), '#ff7a28', 2.2, size=.6); lamp('POINT', (x, 1.9, 2.0), '#ff9a40', 6, size=.8)


def rail(z=5.0, y=4.2):
    """What hangs on every kitchen wall: an iron rail with a ladle, a turner and a small pan, dark and far."""
    g = Geo(); g.tube([(-7, y, z), (7, y, z)], .06, 10)
    for x in (-2.75, -1.95): g.tube([(x, y, z + .05), (x, y - .1, z - .1), (x, y - .1, z - 1.7)], .045, 8)
    g.lathe([(.01, -.30), (.22, -.26), (.36, -.12), (.40, .06), (.36, .06), (.20, -.18), (.01, -.22)], (-2.75, y - .3, z - 1.85), 30); g.box((-1.95, y - .1, z - 2.4), (.46, .05, .80), 0, .04)
    return geo(g, solid('#8a5a3a', .35, .9), True, 40)


@art
def make_kitchen():
    """Cook: the pan has been swung over the fire, and everything that was in it flies up in one bow, bread, meat, cheese, bread, and comes down as one burger."""
    dark_kitchen(.20); camera((.3, -7.4, 3.5), (.12, 0, 2.05), lens=40, focus=(0, -.8, 1.7), f=8, roll=-5); frame(.05)
    bricks(5.0, z=(-6, 12), a='#3a3038', b='#1a161e'); rail(); pan((-.30, 0, .85), 1.80, -118, tilt=(6, -14)); stove(0, .10)
    h = food('cheeseburger', face=-14, size=.90); h['root'].location = (-.30, 0, .95); bpy.context.view_layer.update()
    toss(h, low1=(-.08, 0, .16, 6, -14, 0), meat2=(.02, 0, .66, 8, -4, 0), cheese3=(.26, 0, 1.06, 10, 12, 0), top4=(.80, 0, 1.70, 12, 34, 0))
    studio((0, 0, 2.2), 3.6, 5); vapour_((-1.05, .6, 2.5), 1.7, 5, .20)
    sparks(22, (-2, -1.5, .8), (2, 1.5, 4.6), '#ffb050', .012, 6, 2.2, (.4, 0, 1), .25, 4)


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
