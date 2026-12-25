"""The card pictures of the decks Bird and Puppy: field_ (the place forms the boss), way_ (the power acts on the emblem), sign_ (the signature card).
Both decks live in clear daylight: the light and dark of these pictures is blue shade against sun, never black."""
from art_fields import *
from art_ways import bend, coin, frame, freeze, soft
import ui

ui.DECKS.update(ui.NEW)  # coin() looks there for the enamel

KT = 1.0
SUNNY = dict(vignette=.22, contrast=1.05, sat=1.06, shadow='#1c3f7a', light='#fff0c8', bloom=.3)


# ------------------------------------------------------------------ helpers
def plume(at, long, wide, look, roll=0.0, curl=.25, colors=('#ffffff', '#8fd0f6', '#2f7cc0'), split=0.0):
    """One feather with its vane in two colours, its shaft and a tip; look: the way its flat side faces, roll: turned in that plane."""
    k = V3(look).normalized().to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')
    v, u = np.linspace(0, 1, 26), np.linspace(-1, 1, 9); P, F, M = [], [], []
    for a in v:
        w = wide * (min(1, max(0, a - .10) / .14) ** .6) * (1 - .3 * a) * min(1, (1.003 - a) / .26) ** .55 + .008
        for b in u:
            P.append(V3(at) + k @ V3((b * w * (1 if b > 0 else .7) + curl * long * (a - .5) ** 2, (a - .5) * long, curl * .6 * long * (a - .5) ** 2 - .16 * w * abs(b))))
    for i in range(len(v) - 1):
        for j in range(8):
            F.append((i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j)); e = v[i] + .06 * abs(u[j] + u[j + 1]); M.append(3 if j in (3, 4) and e < .8 and i < 21 and j == 4 else 0 if e < .52 else 1 if e < .80 else 2)
    o = mesh(P, F, solid(colors[0], .6), True, 'plume')
    for c in (*colors[1:], '#fff2d0'):
        o.data.materials.append(solid(c, .6))
    o.data.polygons.foreach_set('material_index', M); return o


def bough(points, r, seed=1, light='#c8915a', deep='#7a4a34'):
    """A branch of the nest, thick enough to stand on."""
    g = Geo(); n = len(points); g.tube(points, r if not np.isscalar(r) else [r * (1 - .35 * abs(2 * i / (n - 1) - 1) ** 3) for i in range(n)], 14, smooth=8)
    v = np.array(g.v); g.v = [tuple(q) for q in v + .06 * np.mean(r) * np.stack([bumps(v[:, 0], v[:, 2], 3, seed + i) for i in range(3)], 1)]
    return geo(g, stone('bough', light, deep, .8, 2.2, .5, cracks=.15))


def wind(paths, color='#dff2ff', power=1.1, alpha=.55, width=.5):
    """Air one can see: broad soft arcs."""
    for i, p in enumerate(paths):
        o = sweep(p, [width * .3, width, width * .7, width * .2][:len(p)] if len(p) == 4 else width, color, power, None, seed=i + 2, alpha=alpha); bare(o)


# ------------------------------------------------------------------ Bird
@art
def field_bird():
    """The Cloud Eyrie in the morning: the little one sits on the edge of the nest, and the cloud bank behind it opens the wings of the old condor."""
    stage(None); backdrop('#cfeafa', '#1c66b8', '#6cb8ea'); world(.42); GRADE.update(SUNNY)
    camera((.9, -5.4, .75), (.0, 0, 1.95), lens=30, focus=(-.2, -.4, 1.0), f=8, roll=3)
    q = np.random.RandomState(5)
    L = frozen(hero('kondorath', 'summon', .72, at=(1.5, 14, -1.7), face=-10, size=3.3))
    bank = [(x * 1.7 + q.normal(0, .4), 13 + q.normal(0, .7), -2.8 + q.uniform(-.4, .9) + .05 * x * x, q.uniform(1.4, 2.1)) for x in range(-6, 7)]
    cloud(plus(L, bank), vapour('#dfe8f6', soft=.2), .07, ((1.1, .20), (.5, .12), (.22, .05)), (3.0, 6.5))
    puffs([(x * 2.6 + q.normal(0, .6), 22 + q.normal(0, 1.5), -1.5 + q.uniform(-.6, 1.2), q.uniform(2.4, 3.6)) for x in range(-7, 8)], vapour('#b4cdea', soft=.3), 30, .2)
    lamp('SUN', (0, 0, 9), '#ffdca0', 3.0, to=V3((0, 0, 9)) + V3((-.95, .28, -.55)), size=.3)
    lamp('AREA', (-10, 4, 1), '#5c9cf0', 16, to=(0, 13, 5), size=9)
    N_ = [(-6, 34, 6.5, 2.2), (7.5, 30, 5.0, 1.9), (12.5, 44, 11, 3.0)]; r = Geo()  # other needles, pale with distance
    for x, y, h, w in N_:
        r.lathe([(w * 1.5, -8), (w, 0), (w * .72, h * .5), (w * .9, h * .74), (w * .95, h * .94), (w * .7, h), (.01, h * 1.02)], (x, y, 0), 30, wave=lambda a, t: 1 + .08 * np.sin(3 * a + 1) + .05 * np.sin(7 * a + 4 * t))
    geo(r, solid('#b8c8e4', 1, glow='#a8c8ea', power=.25))
    bough([(-4.6, .9, .05), (-2.2, .2, .32), (-.2, -.05, .30), (1.8, .1, .12), (4.4, .9, .38)], .30, 3)
    bough([(-4.2, -.7, -.35), (-1.2, -.5, -.28), (1.6, -.2, -.38), (4.6, -.6, .0)], .34, 5, '#a86f44', '#5e3c30')
    bough([(-3.6, 1.6, .5), (-1.4, .9, .08), (1.4, .7, .30), (3.6, 1.8, .9)], .20, 7, '#e0b070', '#9a6840')
    bough([(2.0, -2.2, -.7), (2.6, -1.7, .4), (3.4, -1.5, 1.5)], .13, 9, '#8a5a3c', '#4c3430')
    h = nod(stand(hero('alcyrix', 'idle', .5, face=38, size=1.35, glow=.4), -1.0, -.15, .55), 10, 0)
    lamp('SPOT', (3.0, 3.6, 4.0), '#ffe2a8', 14, to=(-.3, -.1, 1.4), size=.4, angle=36)
    lamp('AREA', (-3.0, -4.2, 2.6), '#e8f4ff', 3.2, to=(-.3, 0, 1.3), size=2)


@art
def way_bird():
    """Above the Storm: the emblem stands in the sky like a sun over the thunderheads; the small one shoots past it and past the fists that reach up out of the cloud."""
    stage(None); backdrop('#e8f4fc', '#1a5cae', '#74bcec'); world(.42); GRADE.update(SUNNY)
    camera((-.3, -6.2, 1.2), (0, 0, 2.05), lens=38, focus=(0, -.6, 2.2), f=6, roll=-7)
    q = np.random.RandomState(8)
    coin('bird', (.25, 1.0, 3.0), 1.25, face=4, tilt=-4, spin=-8)
    h = freeze(hero('alcyrix', 'attack', .92, at=(0, 0, 0), face=-58, size=1.45, tilt=(8, 0), glow=.3))
    lo, hi = box_of(h); h['root'].location += V3((-.45 - (lo.x + hi.x) / 2, -1.0 - (lo.y + hi.y) / 2, 1.55 - (lo.z + hi.z) / 2)); bpy.context.view_layer.update()
    wind([[(3.4, .2, 2.7), (2.2, -.4, 2.3), (1.0, -.8, 1.9), (.1, -1.0, 1.6)], [(3.3, -.2, 1.9), (2.2, -.6, 1.75), (1.1, -.9, 1.6), (.2, -1.0, 1.45)]], '#dff2ff', .9, .5, .42)
    storm = vapour('#44609c', soft=.25); pale = vapour('#8caadc', soft=.3)
    puffs([(x * .95 + q.normal(0, .2), 1.6 + q.normal(0, .4), .10 + q.uniform(-.2, .3), q.uniform(.7, 1.0)) for x in range(-5, 6)], pale, 3, .2)
    puffs([(x * .8 + q.normal(0, .2), -.4 + q.normal(0, .4), -.45 + q.uniform(-.2, .15) + .04 * x * x, q.uniform(.55, .8)) for x in range(-5, 6)], storm, 40, .22)
    puffs([(x * 2.4, 9 + q.normal(0, 1), .6 + q.uniform(-.5, .9), q.uniform(1.8, 2.8)) for x in range(-5, 6)], vapour('#b8d0ec', soft=.3), 60, .2)
    for slug, x, f in (('gorrath', 1.75, -20), ('bulwarq', -1.95, 25)):  # those it leaves below
        g = stand(hero(slug, 'attack', .55, face=f + 180, size=.7, glow=.05, dark=.3), x, .4, -1.05 if x > 0 else -.95)
    lamp('SUN', (0, 0, 9), '#ffe0a8', 2.8, to=V3((0, 0, 9)) + V3((-.7, .45, -.75)), size=.3)
    lamp('SPOT', (3.4, 4.5, 6), '#fff0c8', 30, to=(0, 0, 2.4), size=.4, angle=44)
    lamp('AREA', (-3.4, -4.6, 2.6), '#e6f2ff', 5, to=(0, 0, 2.2), size=2)
    lamp('AREA', (0, -2.2, -1.6), '#6a90e0', 1.6, to=(0, 0, .6), size=2)


@art
def sign_bird():
    """Feather Storm: one beat of the great wings, and the rivals before us go down behind shield and arm."""
    stage(None); backdrop('#d6eefa', '#2a6cb8', '#8ccaf0'); world(.42); GRADE.update(SUNNY)
    camera((.5, -6.4, .85), (.05, 0, 2.15), lens=37, focus=(0, .6, 2.6), f=6, roll=5)
    q = np.random.RandomState(2)
    h = hero('kondorath', 'attack', KT, at=(0, 0, 0), face=4, size=1.25, glow=.4)
    lo, hi = box_of(h); h['root'].location += V3((-(lo.x + hi.x) / 2, 1.6 - (lo.y + hi.y) / 2, 1.2 - lo.z)); bpy.context.view_layer.update()
    puffs([(x * 2.2, 9 + q.normal(0, 1), .8 + q.uniform(-.8, 1.0) + .10 * x * x, q.uniform(1.9, 2.7)) for x in range(-5, 6)], vapour('#b8d0ec', soft=.3), 12, .2)
    wind([[(-1.6, 1.4, 3.6), (-2.3, -.6, 2.7), (-1.5, -2.6, 1.6), (-.2, -4.2, .8)], [(1.7, 1.4, 3.7), (2.5, -.6, 2.9), (1.9, -2.6, 1.8), (.8, -4.2, .9)], [(-.4, .8, 1.5), (-.9, -.6, 1.4), (-.4, -2.4, 1.0), (.5, -4.0, .5)]], '#ffffff', 1.5, .5, .62)
    for x, y, z, l, r, look in ((-1.35, -1.9, 2.75, .95, 40, (.3, -1, .2)), (1.55, -2.1, 2.35, 1.05, -55, (-.4, -1, .3)), (.65, -2.7, 1.55, .8, 110, (.2, -1, .5)), (-1.75, -1.2, 1.7, .7, 75, (.5, -1, 0)), (1.95, -.6, 3.6, .75, -20, (-.2, -1, .1)), (-.45, -3.5, 1.05, .62, -80, (0, -1, .6)), (-2.2, .2, 3.7, .6, 15, (.4, -1, .2))):
        plume((x, y, z), l, l * .17, look, r)
    stand(hero('bulwarq', 'defend', .9, face=168, size=.80, glow=.15, dark=.8), -1.05, -1.7, -.35)
    stand(hero('gorrath', 'defend', .9, face=200, size=.62, glow=.05, dark=.7), 1.15, -1.5, -.25)
    terrain(lambda X, Y: .05 * bumps(X, Y, .8, 2) - .33, stone('reed', '#a88c5e', '#80683f', .9, 1.4, .4, cracks=.1), (-14, 14), (-8, 8))
    lamp('SUN', (0, 0, 9), '#ffe0a8', 3.0, to=V3((0, 0, 9)) + V3((-.6, .55, -.7)), size=.25)
    lamp('SPOT', (2.8, 6, 6.5), '#fff0c8', 22, to=(0, 1.4, 2.6), size=.4, angle=48)
    lamp('AREA', (-3.2, -5.0, 3.4), '#eaf4ff', 4.5, to=(0, 1.2, 2.8), size=2.4)
