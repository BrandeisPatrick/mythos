"""Card pictures of the Tech and the Pixel deck with their new monsters: field_ (the home ground), way_ (the power of the deck), sign_ (its signature spell).
  /opt/blender-venv/bin/python blender/art.py field_tech way_tech sign_tech field_pixel way_pixel sign_pixel [draft=1 out=build/art]
Tech: night over the landing field, dark steel, one light: an arc, a core, a winding that fills with light. Pixel: the scenes of art_decks.py, played by the new figures.
"""
from art import *
from art_decks import CLOUD, HEART, S, V3, W, actor, picture_, tiles, meadow
from art_fields import bare, stand, trim
from art_trooper import place
from art_ways import coin, frame
from art_x_hero import cast

ICE, PALE = '#4fd0ff', '#dff8ff'
NIGHT = dict(vignette=.38, contrast=1.08, bloom=.34, sat=.95)


def city(sky=.9, dark=.8, at=(0, 5, 0)):
    place('tech', sky=sky, dark=dark, at=at); GRADE.update(NIGHT)


@art
def field_tech():
    """Hallowed Ground: over the landing field Axivorn throws open its wings, and every feather is a sword."""
    city(1.0, .8)
    camera((-.5, -6.4, .9), (.05, 0, 2.55), lens=31, focus=(0, .2, 2.2), f=8, roll=3); frame(.05)
    b = cast('polarion', 'idle', 32 / 30, face=-17, size=1.40, glow=1.0); stand(b, .02, .9, .02)
    halo((.1, 14, 5.6), 10, '#3f94dc', 1.0, 1.3)
    lamp('SPOT', (3.5, 6, 7), '#9ad8ff', 44, to=(.1, .9, 2.6), size=.4, angle=54); lamp('SPOT', (-3.5, 6, 6), '#7cc4ff', 24, to=(0, .9, 2.4), size=.4, angle=54)
    lamp('AREA', (-3.6, -5, 4), '#eef6ff', 15, to=(0, .6, 2.0), size=2.4); lamp('AREA', (4.2, -4, 2.4), '#d8f0ff', 10, to=(.4, .6, 2.4), size=1.8)


@art
def way_tech():
    """Iron Ascent: with every turn the light climbs one winding higher in the coil of the serpent, and burns brighter."""
    city(.7, .65, (2, 6, 0))
    camera((-.3, -4.5, .95), (.05, 0, 1.42), lens=36, focus=(0, -.4, 1.4), f=7, roll=-3); frame(.07)
    h = cast('solenake', 'attack', 25 / 30, face=40, size=1.12, glow=1.2, fx=True); stand(h, -.28, .2, .02)
    for k, z in enumerate((.16, .55, .94, 1.33)):
        r = 1.06 + .03 * k; bare(tube([(-.28 + r * math.cos(a), .25 + r * math.sin(a), z) for a in np.linspace(0, TAU, 110)], .008 + .010 * k, shine('#7fe8ff', .35 + 1.3 * k), 10))
    coin('tech', (.60, -1.30, .46), .36, face=-12, tilt=-8, glow=.12, colour='#a8f0ff')
    halo((0, 12, 3.4), 7.5, '#3f94dc', .85, 1.3); lamp('POINT', (-.2, .2, .9), ICE, 2.2, size=.3)
    lamp('SPOT', (3, 5, 6), '#9ad8ff', 24, to=(0, .2, 1.4), size=.4, angle=46); lamp('AREA', (-3.4, -4.4, 3.2), '#eef6ff', 18, to=(0, 0, 1.4), size=2)


@art
def sign_tech():
    """Core Salvage: the mine is dead, its plates lie dark on the field; the jaws above draw the last light out of it, and the star between them flares."""
    city(.75, .65, (-3, 6, 0))
    camera((-.3, -5.6, 1.05), (.05, 0, 1.85), lens=33, focus=(0, -.2, 2.0), f=7, roll=4); frame(.08)
    d = cast('palmagon', 'defeat', 1.6, face=20, size=.78, glow=.02, dark=.85); stand(d, 0, .35, .0)
    p = cast('repulsar', 'attack', 26 / 30, face=0, size=.80, glow=.30, fx=True); q = V3((.05, .1, 2.42)); lo, hi = box_of(p); p['root'].location += q - (lo + hi) / 2
    for o in p['fx']:                                                        # the star must not swallow the teeth that hold it
        for m in {x.material for x in o.material_slots if x.material}:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Strength'].default_value *= .38
                if n.type == 'EMISSION': n.inputs['Strength'].default_value *= .38
    lamp('POINT', q + V3((0, -.5, 0)), '#6fe6ff', 1.2, size=.3); halo(q + V3((0, .6, 0)), 1.5, ICE, .45, 2.0)
    g = np.random.RandomState(3)
    for k in range(7):                                                       # what is left in every plate runs up into the jaws
        a = k * TAU / 7 + .3; o = V3((.95 * math.cos(a), .35 + .75 * math.sin(a), .22)); bare(tube([o.lerp(V3((.05, .1, 1.35)), t) + V3((0, 0, -.32 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 18)], [.012 + .034 * t for t in np.linspace(0, 1, 18)], shine(ICE, 1.8, .7), 10))
    halo((0, 13, 3.4), 7, '#3a8ad0', .55, 1.5)
    lamp('SPOT', (3, 5, 6.5), '#9ad8ff', 32, to=(0, .3, 1.8), size=.4, angle=50); lamp('AREA', (-3.6, -4.6, 4), '#eef6ff', 14, to=(0, 0, 1.4), size=1.8)


# ------------------------------------------------------------------ Pixel
@art
def field_pixel():
    """Last Level: the runner leaps over the last gap, and behind the hills of blocks the first boss is already waiting before the square sun."""
    stage(None, sky=.55); backdrop('#ffd0a0', '#2038a8', '#50a0e8')
    camera((-1.4, -5.8, .95), (.1, 0, 2.1), lens=30, focus=(-.3, -.6, 1.4), f=9, roll=2)
    sun = [''.join('X' if math.hypot(i - 9.5, j - 9.5) < 10 else '.' for i in range(20)) for j in range(20)]; picture_(sun, (11.0, 21, 14.2), .54, {'X': shine('#ffd84a', 1.15)})
    for x, y, z, u in ((-6.2, 18, 9.6, .34), (8.6, 19, 11.2, .30), (-2.8, 20, 12.6, .26)): picture_(CLOUD, (x, y, z), u, {'X': solid('#f4fcff', .8, 0, '#d8f4ff', .35)})
    actor('draxelor', 'idle', .5, 8.0, 13, 6.3, face=-34, size=2.1, glow=1.6)
    M = [solid(c, .5) for c in ('#38c878', '#2fb46c', '#48d888')]; tiles(lambda X, Y: 0 if Y < 1.2 else min(5, 1 + (Y - 1.2) // 1.6 + (math.sin(X * .9) > .3) + (abs(X - 7) > 4)), M, (-10, 13), (1.5, 14), .5)
    meadow(('#1c3c8c', '#16307a'), -3); tiles(lambda X, Y: 0 if (X < .35 or X > 1.8) else -40, [solid(c, .5) for c in ('#1a9cc8', '#1788b4', '#22acd8')], (-5, 5), (-3.4, 1.2), .3)
    picture_(('.OOOO.', 'OOYYOO', 'OYYYYO', 'OYYYYO', 'OOYYOO', '.OOOO.'), (.92, -.5, 1.22), .075, {'O': solid('#ff9a1f', .3, .2, '#ff9a1f', .3), 'Y': solid('#ffe060', .3, .2, '#ffd23a', .6)})
    actor('lupixel', 'attack', 21 / 30, -.86, -.6, .08, face=34, size=.58, glow=1.0)
    lamp('SUN', (-5, -5, 8), '#fff4dc', 1.0, to=(0, 2, 0), size=.08); S.key((-3, -4.6, 2.8), '#e8fbff', 1.6, (0, -.4, 1.0), 1.8); S.key((-3, 6, 8), '#ffe8c0', 5, (2.2, 13, 5), 3)
    GRADE.update(vignette=.26, sat=1.1, bloom=.3)


@art
def way_pixel():
    """Twice Risen: the heart that was broken is put together again; one half is grey and dead, the other alight, and the walking fortress behind it already stands again."""
    stage(None, sky=.36); backdrop('#ff9ac0', '#101850', '#3c4cb0')
    actor('cubolossus', 'attack', 14 / 30, 1.35, 4.4, -.05, face=-24, size=1.10, glow=1.0); S.key((-3.0, -2.5, 5.5), '#d8f0ff', 6, (1.6, 4.6, 2.6), 2.5); mid = V3((-.42, -.75, 1.22)); base = link(bpy.data.objects.new('base', None)); base.location, base.rotation_euler = mid, Euler((math.radians(90), 0, math.radians(8))); bpy.context.view_layer.update()
    M, g, u = base.matrix_world, np.random.RandomState(5), .096; split = lambda j: (0, 1, 1, 0, -1, -1, 0, 1, 0, -1, 0, 1, 1, 0, -1, 0, 1, 0, 0)[j + 9]; lean = Matrix.Rotation(math.radians(9), 3, 'Z'); sets, seam = {}, []
    for i in range(-9, 10):
        for j in range(-9, 10):
            r = math.hypot(i, j)
            if r > 9.2: continue
            row, col = 5 - j, i + 5; on_ = 0 <= row < 10 and 0 <= col < 11 and HEART[row][col] == 'X'; kind = 'heart' if on_ else 'rim' if r > 7.7 else 'enamel'; dead = i < split(j) or (i == split(j) and j % 2 == 0); p, R = V3((i * u, j * u, {'heart': 1.1, 'rim': .9, 'enamel': 0}[kind] * u)), Matrix.Identity(3)
            if dead:
                p, R = lean @ (p + V3((0, .5, 0))) + V3((-.10, -.5, .05)), lean.copy(); q = max(0, (-i * .8 + j * .55) / 9 - .62)
                if q > 0 and not on_: p += V3((-q * g.uniform(.6, 2.4), q * g.uniform(.2, 1.6), g.uniform(0, 1.2) * q)); R = Euler(g.normal(0, .5, 3)).to_matrix()
            elif i in (split(j), split(j) + 1): seam.append(M @ V3((i * u - .55 * u, j * u, .02)))
            sets.setdefault((kind, dead), []).append((M @ p, u * .97, M.to_3x3() @ R))
    look = {'rim': ('#ffc040', .28, .6), 'enamel': ('#12a0d8', .3, 0, '#17a8d4', .12), 'heart': ('#ff5a86', .35, 0, '#ff3a70', .30)}; grey = {'rim': '#767b86', 'enamel': '#3c4350', 'heart': '#b0b5c0'}
    for (kind, dead), v in sets.items(): W.cubes(v, solid(grey[kind], .7) if dead else solid(*look[kind]))
    seam.sort(key=lambda p: p.z); tube(seam, .028, shine('#ffffff', 2.6), 8)
    camera((-.2, -5.6, 1.1), (.05, 0, 1.78), lens=38, focus=(0, -.3, 1.7), f=6, roll=-4); W.frame(.05); tiles(lambda X, Y: 0, [solid(c, .5) for c in ('#2a5cb8', '#244fa4', '#3068c8')], (-9, 9), (-4, 9), .5)
    S.key((-3.4, -4.6, 4.0), '#fff4ec', 2.4, (-.1, 0, 1.8), 1.8); S.key((3.8, -3.6, 3.0), '#a8ecff', 1.8, (.4, .4, 1.9), 1.8); lamp('SPOT', (1.6, 5, 5.6), '#8af0ff', 16, to=(.1, .6, 2.1), size=.4, angle=54); GRADE.update(vignette=.32, sat=1.1)


@art
def sign_pixel():
    """One More Life: the grey one is still down on the floor when the new one stands up out of him, block by block, bigger than before."""
    stage(None, sky=.36); backdrop('#ffc0e8', '#2a2488', '#b070e8')
    camera((-.4, -5.4, .9), (-.08, 0, 1.62), lens=40, focus=(.4, -.1, 2.0), f=6, roll=-5); W.frame(.05)
    a = actor('voxalier', 'attack', 1.1, -1.0, -.2, -.02, face=52, size=.44, glow=.03); S.dissolve(a, .8, 1.7, '#3cff7a', 3, sign=-1, scale=3); S.fade_to(a, '#6a7080', .9)
    b = actor('voxalier', 'idle', .0, .92, .8, -.02, face=-58, size=.92, glow=1.1); g = np.random.RandomState(4); sets = {0: [], 1: [], 2: []}
    for k in range(84): q = g.uniform(0, 1); p = np.array((-.85, -.5, .7)) * (1 - q) + np.array((.6, .3, 1.1)) * q + g.normal(0, .14 + .20 * math.sin(math.pi * q), 3) + np.array((0, 0, .55 * math.sin(math.pi * q))); sets[(0, 0, 1, 0, 2)[k % 5]].append((V3(np.round(p / .11) * .11), .10 * g.choice((.6, 1, 1)), Matrix.Identity(3)))
    for k, c in ((0, solid('#34e874', .3, 0, '#3cff7a', .4)), (1, solid('#f4fff8', .4, 0, '#d8ffe4', .3)), (2, solid('#ff5a86', .3, 0, '#ff3a70', .5))): W.cubes(sets[k], c)
    picture_(HEART, (-1.0, .9, 2.75), .10, {'X': solid('#ff4a7c', .3, 0, '#ff3a70', .55)}); picture_(('..X..', '..X..', 'XXXXX', '..X..', '..X..'), (-1.82, .9, 2.75), .085, {'X': solid('#ffffff', .4, 0, '#ffffff', .4)})
    sweep([(-1.3, -.4, .4), (-.6, -.3, 1.2), (.2, .1, 1.3), (.9, .4, 2.2), (1.0, .7, 3.4)], [.3, .5, .6, .6, .2], '#3cff7a', 1.3, '#e0ffe8', 3)
    tiles(lambda X, Y: 0, [solid(c, .5) for c in ('#2a5cb8', '#244fa4', '#3068c8')], (-9, 9), (-4, 9), .5); S.key((-3.4, -4.4, 3.6), '#fff4ec', 2.2, (0, 0, 1.7), 1.8); S.key((3.6, -3.8, 3.2), '#d0f4ff', 2.0, (.7, .3, 2.1), 1.8); lamp('SPOT', (.6, 5, 5.6), '#8af0ff', 16, to=(.4, .5, 2.1), size=.4, angle=54); GRADE.update(vignette=.32, sat=1.1)

