"""Card pictures of older decks, painted again with their present monsters: Clockwork (timepieces), Fish (sharks), Shadow (yokai).
They take the place of the pictures of the same name in art_fields.py, art_ways.py and art_signs.py, whose monsters have retired."""
import math

import numpy as np
from mathutils import Vector

import art_fields  # noqa: F401  (loaded first, so that the pictures below win)
import art_next as show
from art import *
from art_signs import card_back, soil, whirl
from art_trooper import place
from art_ways import coin, frame


def disc(at, r, mat, face=(90, 0, 0)):
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=r, fill_type='NGON', location=at, rotation=[math.radians(q) for q in face]); o = bpy.context.object; o.data.materials.append(mat); return o


def dial(at, r, tilt, ring, mark, face, power=3.0):
    """A clock face with twelve strokes. tilt 0 lies flat, 90 stands up and looks at us."""
    R = Matrix.Rotation(math.radians(tilt), 3, 'X'); P = lambda a, q, h=0.0: Vector(at) + R @ Vector((q * math.sin(a), q * math.cos(a), h))
    if face: mesh([P(TAU * i / 96, r) for i in range(96)], [list(range(96))[::-1]], face, False)
    for q, w in ((r, .06), (r * .72, .02)): tube([P(TAU * i / 96, q * 1.0, .02) for i in range(97)], w * r / 2.2, shine(ring, power), 10)
    for k in range(12): tube([P(TAU * k / 12, r * (.80 if k % 3 else .76), .03), P(TAU * k / 12, r * .93, .03)], (.028 if k % 3 else .055) * r / 2.2, shine(mark, power), 8)
    return P


# ------------------------------------------------------------------ Clockwork
@art
def field_clockwork():
    """Hallowed Ground: a small longcase clock keeps the platform; the great tower behind it has eyes, wings and the same hour."""
    place('clockwork', sky=.7, dark=.8, at=(-2, 4, 0)); GRADE.update(vignette=.4, bloom=.3)
    hero('pendulux', 'attack', .6, at=(-.62, .1, 0), face=22, size=1.0, glow=.9)
    hero('campanorex', 'idle', .4, at=(4.4, 27, -2.5), face=-10, size=4.1, glow=2.6, dark=.62, wear=0)
    camera((.3, -4.4, .7), (.25, 2, 1.75), lens=32, focus=(-.6, 0, 1.2), f=6, roll=2); frame(.05)
    mist(.010, '#ffcf9a', lo=(-40, 12, -4), hi=(45, 24, 9), glow='#8a6a60')
    lamp('AREA', (-5, 15, 15), '#cfd8ff', 48, to=(4.2, 27, 10), size=5); lamp('AREA', (10, 17, 8), '#ffb870', 16, to=(4.2, 27, 9), size=4)
    lamp('AREA', (-3, -3.2, 3.2), '#fff0d8', 5.5, to=(-.6, 0, 1.2), size=1.6); lamp('AREA', (2.6, 2.4, 3.0), '#ffc890', 3, to=(-.6, 0, 1.3), size=1.3)
    sparks(16, (-2, 0, .4), (3, 6, 3.6), '#ffd890', .009, 4, 1, seed=4, near=2.4)


@art
def way_clockwork():
    """Gathering Hour: the serpent of the hourglass waits, coiled round its sand; every turn of the wheel makes the light stronger."""
    place('clockwork', sky=.4, dark=.6, at=(5, 6, 0)); GRADE.update(vignette=.4, bloom=.32)
    coin('clockwork', (.52, .7, 2.25), .92, face=-8, tilt=5)
    hero('clepsamir', 'idle', .5, at=(-.72, -.1, 0), face=26, size=.98, glow=1.1)
    camera((0, -5.3, .95), (0, 0, 1.62), lens=37, focus=(-.3, 0, 1.6), f=6, roll=-3); frame(.04)
    for r, z, w, p in ((.95, .22, .13, 1.4), (1.08, .72, .17, 2.0), (1.22, 1.32, .23, 2.8)):  # three hours, each brighter
        sweep([(-.72 + r * math.cos(a), -.1 + r * math.sin(a), z + .10 * i) for i, a in enumerate(np.linspace(math.radians(150), math.radians(395), 8))], [.05, w * .7, w, w, w, w, w * .7, .05], '#ffb040', p, '#fff0c0', seed=int(z * 10))
    halo((.4, 8, 3), 5, '#ffc070', .35, 1.5)
    lamp('SPOT', (2.8, 3.4, 6), '#ffd090', 24, to=(0, .2, 1.8), size=.3, angle=45); lamp('AREA', (-3, -3.6, 3.4), '#fff0dc', 5, to=(-.6, 0, 1.4), size=1.6); lamp('AREA', (3.2, -3.4, 3.4), '#cfd8ff', 2.4, to=(.6, .4, 2), size=1.5)
    sparks(24, (-1.8, -.6, .3), (1.6, 1.2, 3.2), '#ffd880', .010, 6, 1, seed=5, near=2.6)


@art
def sign_clockwork():
    """The Stopped Hour: the circle through which the rival calls is a clock; the lion holds its hand down with one paw, and what was coming stays half unborn."""
    place('clockwork', sky=.16, dark=.32, at=(0, 5, 0)); GRADE.update(vignette=.45, bloom=.32)
    P = dial((.55, .9, .04), 2.35, 0, '#a98cff', '#e0d4ff', solid('#241c2e', .5), 3.2)
    f = hero('frostvane', 'summon', .9, at=(1.45, 2.0, -1.2), face=-30, size=.98, glow=.4, ghost='#b8a0ff')
    hero('horleon', 'attack', 1.55, at=(-2.3, .55, 0), face=62, size=.88, glow=.9)
    camera((-.15, -4.5, 2.7), (.05, .3, 1.05), lens=33, focus=(-.7, 0, 1.3), f=6, roll=-6); frame(.05)
    hand = [P(math.radians(300), .55, .13), P(math.radians(120), 1.95, .13)]; tube([hand[0], hand[0].lerp(hand[1], .7), hand[0].lerp(hand[1], .82), hand[1]], [.07, .10, .24, .01], solid('#ffb840', .3, .3, '#ff9a20', .9), 4); orb(tuple(P(0, 0, .12)), .22, '#ffc060', 1.6, '#ffd890')
    lamp('POINT', tuple(P(0, .3, .5)), '#a080ff', 4, size=.5)
    lamp('SPOT', (-3.0, 3.4, 5.5), '#ffd098', 34, to=(-.8, .2, 1.2), size=.4, angle=45); lamp('AREA', (-2.6, -3.8, 3.6), '#fff0dc', 6, to=(-.8, .2, 1.2), size=1.6); lamp('AREA', (3.6, -2, 3.2), '#a8a0ff', 5, to=(1, 1.4, 1.5), size=1.5)
    sparks(18, (-.6, 0, .2), (2.4, 2.4, 2.6), '#cbb8ff', .010, 5, 1, seed=5, near=2.6)


# ------------------------------------------------------------------ Fish, the sharks
def water(low='#04203c', mid='#0d5c94', high='#7fd4f0'): backdrop(low, high, mid)


@art
def field_fish():
    """Hallowed Ground: a carpet shark guards the reef; far above, before the bright surface, the first of all sharks passes over."""
    place('fish', sky=.55, dark=.8, at=(-2, 5, 0)); water(); GRADE.update(vignette=.4, bloom=.32)
    hero('shagrune', 'attack', .55, at=(-.5, .2, .55), face=34, size=1.0, glow=.6, tilt=(34, 0))
    camera((.3, -4.3, .55), (.2, 2, 2.05), lens=29, focus=(-.5, 0, .8), f=6, roll=-3); frame(.02)
    g = hero('megalorn', 'idle', .6, at=(2.6, 16, 9.0), face=62, size=1.95, glow=.1, dark=.10, wear=0, tilt=(8, -10))
    halo((2.0, 24, 14.5), 13, '#c8f4ff', 1.5, 1.5); halo((-4, 26, 12), 9, '#58c8ee', .6, 1.5)
    for i, (x, w) in enumerate(((-4.2, 1.2), (-1.6, .8), (5.4, 1.3), (8.0, .9))): sweep([(x * .8 + 2, 14, 17), (x * .9 + 1, 12, 9), (x, 10, 0)], [w, w * 1.4, w * 1.6], '#a8ecff', .55, seed=i + 2)
    mist(.006, '#4aa8d8', lo=(-30, 6, -3), hi=(30, 26, 12), glow='#0c4a7c')
    lamp('SPOT', (1.5, 3.5, 8), '#d8f8ff', 40, to=(-.4, .2, .6), size=.6, angle=45); lamp('AREA', (-2.8, -3.4, 3.0), '#e8f8ff', 6, to=(-.5, 0, .8), size=1.6); lamp('AREA', (3, -2, 1.4), '#ff9a78', 2.2, to=(-.2, 0, .6), size=1.2)
    sparks(34, (-2.2, -.4, .3), (3, 6, 4.6), '#d8f8ff', .016, 1.6, 1, seed=4, near=2.4)


@art
def way_fish():
    """Endless Tide: the hammerhead sinks away, and the next wave already carries the sawshark in."""
    place('fish', sky=.5, dark=.7, at=(4, 8, -1)); water('#052642', '#8adcf4', '#1470a8'); GRADE.update(vignette=.4, bloom=.3)
    coin('fish', (.0, .3, 1.72), .84, face=-4, tilt=6)
    hero('malleor', 'idle', .5, at=(-.30, -.1, .98), face=-50, size=.60, glow=.3, tilt=(30, 150), dark=.85)
    hero('serrath', 'attack', .7, at=(1.25, .5, 2.62), face=-42, size=.92, glow=.7, tilt=(24, -8))
    camera((0, -5.3, 1.2), (0, 0, 1.75), lens=37, focus=(0, -.1, 1.9), f=6, roll=-6); frame(.03)
    sweep([(3.8, 3, 3.9), (2.4, 1.8, 3.6), (.6, 1.2, 3.1), (-1.2, 1.4, 2.6), (-2.8, 2, 1.6)], [.9, 1.5, 1.8, 1.4, .5], '#3fb4e8', 1.5, '#f0fcff', seed=2); sweep([(3.4, 1, 1.0), (1.6, .8, .7), (-.4, .8, .45), (-2.6, 1.2, .5)], [.4, .9, 1.0, .4], '#2a94d0', 1.2, '#e8faff', seed=6)
    halo((1.5, 8, 5), 6, '#b8f0ff', .6, 1.5)
    lamp('SPOT', (3.0, 3.0, 7), '#e0f8ff', 32, to=(.8, .2, 2.4), size=.4, angle=45); lamp('AREA', (2.6, -3.8, 3.8), '#fff4ec', 5.5, to=(.6, 0, 2.2), size=1.6); lamp('AREA', (-3.4, -2.8, 2), '#7ac8f0', 3.4, to=(-.8, -.2, .8), size=1.5)
    sparks(40, (-2.0, -.4, .2), (2.0, 1.6, 3.6), '#e8fbff', .018, 1.8, 1, seed=5, near=2.6)


@art
def sign_fish():
    """Drowning Current: the whirlpool takes one rival back; along its wall the great shark swims round, all teeth."""
    stage(None, sky=.3); backdrop('#06203c', '#2c6c98'); GRADE.update(vignette=.42, bloom=.3)
    camera((.05, -4.4, 6.4), (-.25, .75, -.05), lens=27, focus=(0, -.6, .6), f=5, roll=-10)
    whirl((0, .1, 1.0), 14, 3.4, '#0a3a80')
    hero('megalorn', 'attack', 1.1, at=(-2.35, 3.7, .7), face=34, size=.74, tilt=(20, -14), glow=.3)
    hero('hoplyon', 'defend', .5, at=(.85, -1.1, .45), face=30, size=1.12, tilt=(-58, 20), glow=.8)
    for k in range(5):
        a0 = k * 1.27 + .3; sweep([((1.35 + 1.9 * s) * math.cos(a0 - 1.9 * s), .1 + (1.35 + 1.9 * s) * math.sin(a0 - 1.9 * s), -.35 + 1.35 * s ** .6) for s in np.linspace(1, 0, 7)], [.3, .7, .8, .7, .5, .3, .1], '#8adcf4', 1.1, '#ffffff', k + 2)
    lamp('SPOT', (-3, 6, 9), '#d8f2ff', 60, to=(0, 0, .4), size=.4, angle=60); lamp('AREA', (4.5, -3, 6), '#e0f0ff', 9, to=(-.6, 1.2, .9), size=1.6); lamp('AREA', (.5, -4, 5), '#ffe4c0', 4, to=(.9, -1.2, .6), size=1.2)
    sparks(40, (-2.5, -2, .4), (2.5, 2.5, 3.0), '#e8fbff', .022, 1.6, 1.6, (.6, .2, .6), .6, 4, near=2.6)


# ------------------------------------------------------------------ Shadow, the yokai
@art
def field_shadow():
    """Hallowed Ground: a paper lantern lights the roof; on the lit paper wall behind it nine tails unfold."""
    place('shadow', sky=.55, dark=.6, at=(-3, 5, 0)); GRADE.update(vignette=.42, bloom=.3)
    camera((.25, -4.4, .75), (.2, 2, 1.85), lens=32, focus=(-.6, 0, 1.0), f=7, roll=-2); frame(.04)
    y, x0, x1, z1 = 9.0, -2.9, 6.9, 7.6; paper = shine('#ffd8a0', .85); mesh([(x0, y, -.2), (x1, y, -.2), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], paper, False)
    wood = solid('#1c1626', .6); q = 9.2 / 13.4; near = lambda x, z: (.25 + (x - .25) * q, 4.8, .75 + (z - .75) * q)  # the bars stand before the fox, but in line with the paper as we see it
    for i in range(6): x = x0 + (x1 - x0) * i / 5; tube([near(x, -.2), near(x, z1)], .05 if i % 5 else .14, wood, 4)
    for j in range(5): z = -.1 + (z1 + .1) * j / 4; tube([near(x0, z), near(x1, z)], .05 if j % 4 else .14, wood, 4)
    k = hero('kohakura', 'idle', .5, at=(1.75, y - .30, .10), face=-90, size=1.12, dark=.0, glow=0, wear=0); k['root'].scale = (1.32,) * 3; k['root'].rotation_euler[2] = math.radians(18)
    m = shine('#1c1230', .35)
    for o in k['body']: o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    k['root'].location = (1.9, y - 2.4, .1)
    hero('chochinra', 'idle', .5, at=(-.72, .0, .15), face=24, size=.80, glow=1.6)
    lamp('POINT', (-.7, -.6, 1.0), '#ffb060', 1.6, size=.3); lamp('AREA', (-3, -3.0, 3.4), '#b8c4ff', 5, to=(-.7, 0, .9), size=1.6); lamp('AREA', (1.5, 4.6, 2.6), '#ffc880', 9, to=(-.4, 0, .8), size=2.2)


@art
def way_shadow():
    """Veiled Blade: the swordswoman has turned; one thin line of moonlight runs through the sign, and its upper half begins to slide."""
    place('shadow', sky=.35, dark=.5, at=(4, 6, 0)); GRADE.update(vignette=.42, bloom=.32)
    coin('shadow', (.42, .5, 2.12), .95, face=-6, tilt=5)
    hero('shizuren', 'attack', .72, at=(-1.02, .45, 0), face=30, size=1.05, glow=.7)
    camera((0, -5.2, .95), (0, 0, 1.72), lens=37, focus=(-.3, -.1, 1.8), f=6, roll=5); frame(.03)
    a, b = Vector((-1.7, -.25, 1.0)), Vector((2.15, -.05, 3.45)); tube([a.lerp(b, q) for q in np.linspace(0, 1, 21)], [.004 + .022 * math.sin(math.pi * q) for q in np.linspace(0, 1, 21)], shine('#f4f6ff', 7), 8)
    sweep([a.lerp(b, q) + Vector((.05, .1, -.16 * math.sin(math.pi * q))) for q in np.linspace(0, 1, 7)], [.05, .3, .5, .55, .5, .3, .05], '#8a9cff', 1.8, '#ffffff', seed=3)
    disc((-2.6, 14, 6.2), 2.3, shine('#e4e8ff', 1.1)); halo((-2.6, 13.8, 6.2), 5, '#8a9cff', .35, 2)
    lamp('SPOT', (-2.4, 3.6, 6), '#c0ccff', 34, to=(-.4, 0, 1.8), size=.3, angle=45); lamp('AREA', (-3, -3.8, 3.4), '#f4ecff', 5.5, to=(-.7, -.2, 1.7), size=1.6); lamp('AREA', (3.2, -3.2, 3.2), '#ff8a78', 2.6, to=(.4, .4, 2), size=1.4)
    sparks(20, (-1.4, -.3, 1), (2.0, .8, 3.4), '#d0d8ff', .009, 6, 5, (1, 0, .6), .15, 5, near=2.6)


@art
def sign_shadow():
    """Moonless Arrival: the many-armed one lays a card on the roof without a sound; from under its edge a small lantern looks out."""
    place('shadow', sky=.14, dark=.34, at=(0, 6, 0)); GRADE.update(vignette=.45, bloom=.34)
    camera((-.1, -4.3, .85), (.05, 0, 1.55), lens=31, focus=(.1, -.7, .9), f=6, roll=-4); frame(.04)
    hero('shikigon', 'idle', .6, at=(.55, 2.1, -.1), face=-10, size=1.12, glow=1.3, dark=.5)
    card_back(Vector((.22, -.55, 1.28)), 1.95, (34, 10, -14))
    hero('chochinra', 'idle', .5, at=(-.42, -.75, .02), face=20, size=.52, glow=1.8)
    lamp('POINT', (-.35, -1.1, .55), '#ffa850', 1.5, size=.15); lamp('POINT', (.1, -.4, .5), '#ff9a48', 1.2, size=.2); halo((-.35, -.4, .55), .8, '#ff9a48', .6, 2)
    disc((-3.2, 14, 6.4), 1.9, shine('#d8deff', 1.0)); halo((-3.2, 13.8, 6.4), 5, '#7a90ff', .35, 2)
    lamp('SPOT', (-3.4, 5, 7), '#b8c6ff', 46, to=(.3, 1.4, 2.2), size=.4, angle=45); lamp('AREA', (3.2, -3.2, 4.4), '#c8ccff', 5, to=(.3, .4, 1.8), size=1.5); lamp('AREA', (-2.8, -3.6, 3.4), '#a0b0ff', 2.6, to=(.2, 1, 2), size=1.5)


# ------------------------------------------------------------------ Sports, the animals of the kit bag
@art
def field_sports():
    """Hallowed Ground: the little crab of the first round has the whole court to itself; over the stands, in the floodlights, the captain of champions."""
    place('sports', sky=.8, dark=.85, at=(-3, 3, 0)); GRADE.update(vignette=.4, bloom=.3)
    hero('jabberclaw', 'idle', .5, at=(-.52, .3, 0), face=22, size=.74, glow=.8)
    hero('grandslam', 'idle', .5, at=(4.4, 25, 1.2), face=-14, size=2.9, glow=2.0, dark=.55, wear=0); lamp('AREA', (-4, 13, 14), '#b8c8ff', 42, to=(4.4, 25, 8), size=4); lamp('AREA', (12, 17, 12), '#ff9a50', 26, to=(4.4, 25, 8), size=4)
    camera((.3, -4.3, .7), (.25, 2, 1.75), lens=32, focus=(-.6, 0, .9), f=6, roll=2); frame(.05)
    halo((-3.4, 36, 15), 7, '#e8f0ff', 1.6, 2); halo((13.5, 36, 15), 7, '#e8f0ff', 1.6, 2); halo((4.6, 42, 8), 15, '#8aa0e8', .55, 1.5)
    mist(.005, '#b8c4ff', lo=(-40, 12, -2), hi=(45, 21, 12), glow='#40508a')
    lamp('SPOT', (-3.5, 5, 9), '#eef2ff', 44, to=(-.5, 0, .8), size=.5, angle=40); lamp('AREA', (-2.8, -3.4, 3.2), '#fff2e0', 5.5, to=(-.6, 0, .8), size=1.6); lamp('AREA', (3, 1.5, 3), '#ff9a50', 5, to=(-.4, 0, .9), size=1.3)


@art
def way_sports():
    """Fresh Legs: the hound of the last lap is spent and lets the medal go; the racket bird takes it on the fly."""
    place('sports', sky=.55, dark=.7, at=(6, 6, 0)); GRADE.update(vignette=.4, bloom=.3)
    coin('sports', (-.16, .3, 1.60), .76, face=-6, tilt=6, spin=-14)
    hero('laceron', 'defend', .9, at=(-1.05, -.25, -.12), face=38, size=.84, glow=.4)
    hero('volanta', 'attack', .75, at=(1.12, .15, 1.86), face=-24, size=.76, glow=.8, tilt=(-6, -10))
    camera((0, -5.3, 1.0), (0, 0, 1.78), lens=37, focus=(0, -.1, 1.9), f=6, roll=-6); frame(.03)
    sweep([(-2.6, 1.2, .5), (-1.2, .9, 1.2), (.2, 1.0, 2.2), (1.7, 1.3, 3.5)], [.25, .8, 1.0, .5], '#ff8a34', 2.4, '#ffe8c8', seed=2)
    halo((1, 8, 4.5), 6, '#a8b8f0', .5, 1.5)
    lamp('SPOT', (3.0, 3.4, 7), '#fff0d8', 32, to=(.6, .3, 2.4), size=.3, angle=45); lamp('AREA', (2.8, -3.6, 4.0), '#fff0e0', 5, to=(.7, 0, 2.4), size=1.5); lamp('AREA', (-3.4, -3.0, 2.6), '#c8d4ff', 4, to=(-.9, -.2, .9), size=1.6)
    sparks(22, (-1.6, -.2, .5), (2, 1.4, 3.6), '#ffd8a0', .009, 6, 5, (1, 0, 1), .15, 5, near=2.6)


@art
def sign_sports():
    """Call the Champion: the players' tunnel stands open, all light; the small hedgehog steps aside, and the breaker of lines comes out at full charge."""
    place('sports', sky=.30, dark=.42, at=(0, 7, 0)); GRADE.update(vignette=.44, bloom=.32)
    arch = lambda r, w: [(.55 + w * math.cos(t), 0, 1.9 + r * math.sin(t)) for t in np.linspace(0, math.pi, 25)]
    V = [(x, 5.2, z) for x, _, z in [(.55 + 2.0, 0, -.1)] + arch(1.75, 2.0) + [(.55 - 2.0, 0, -.1)]]; mesh(V, [list(range(len(V)))], shine('#ffe4b8', 1.25), False)
    for k, w, c, p in ((2.18, .16, '#ff8a30', 2.6), (2.46, .05, '#ffe0b0', 3)): tube([(.55 + k, 5.0, -.1)] + [(x, 5.0, z) for x, _, z in arch(k - .25, k)] + [(.55 - k, 5.0, -.1)], w, shine(c, p), 10)
    hero('blitzhorn', 'attack', .62, at=(.72, 1.6, 0), face=-16, size=1.12, glow=.9)
    hero('fairquill', 'idle', .5, at=(-1.12, -.45, 0), face=62, size=.66, glow=.5)
    camera((-.25, -4.7, .85), (.1, 0, 1.45), lens=33, focus=(.3, 0, 1.2), f=6, roll=-4); frame(.05)
    for i, x in enumerate((-1.1, .1, 1.3, 2.5)): sweep([(.55 + (x - .55) * .5, 4.8, 1.5), (x, 2.5, .8), (.55 + (x - .55) * 1.7, .2, .05)], [.3, .7, 1.1], '#ffd9a0', .8, seed=i + 2)
    lamp('AREA', (.55, 4.6, 2.2), '#ffd8a0', 26, to=(.3, 0, 1.0), size=3); lamp('AREA', (-2.4, -3.8, 3.2), '#fff2e4', 6, to=(.3, .2, 1.1), size=1.6); lamp('AREA', (3.4, -2.8, 2.6), '#a8b8ff', 3.6, to=(.6, .2, 1.1), size=1.5)
    sparks(18, (-1.4, -.2, .2), (2.4, 3, 2.6), '#ffe0b0', .010, 5, 1, seed=6, near=2.6)


# ------------------------------------------------------------------ Puppet: the rival's monsters on strings
def strings(h, ends, names):
    """A thread from each end to a bone of the monster, as far as it has such a bone."""
    for e, n in zip(ends, names):
        try: show.thread_(e, spot_of(h, n))
        except StopIteration: print('no bone', n)


@art
def way_puppet():
    """Pulled Strings: the crest is the cross in the puppeteer's hand; its threads have the lion of the rival by the paws and lift him out of his leap."""
    show.scene('puppet', sky=2.2, dark=1.0, at=(0, 3, -.6)); show.house((0, 3, -.6), .62); GRADE.update(show.BRIGHT)
    camera((.7, -5.9, .75), (.05, 0, 2.05), lens=36, focus=(0, 0, 1.6), f=7, roll=-4)
    h = hero('trileon', 'attack', .55, at=(1.0, .5, -.55), face=-30, size=1.02, glow=.5, dark=1.1)
    c = show.badge('puppet', (-.50, -.45, 3.32), .74, face=6, tilt=18, spin=-8, glow=.25)
    strings(h, [c.matrix_world @ Vector((x, y, .1)) for x, y in ((.55, -.50), (-.45, -.62), (.15, -.78), (.80, -.10))], ('fpaw.L', 'fpaw.R', 'head', 'hips'))
    lamp('SPOT', (-2.6, -4.5, 7.5), '#ffe2b4', 26, to=(.3, .4, 1.4), size=.3, angle=34); lamp('AREA', (3.5, 2.5, 4.5), '#ff9a6a', 7, to=(.4, .4, 1.6), size=1.6); lamp('AREA', (-3.5, -4.5, 2.5), '#ffe8d8', 3.0, to=(0, .4, 1.4), size=1.6)
    frame(.04)


@art
def sign_puppet():
    """The Show Goes On: the hand behind the curtain leans over the stage and lets two of the rival's own beasts fly at each other."""
    show.scene('puppet', sky=1.7, dark=.8, at=(0, 4.5, -.6)); show.house((0, 4.5, -.6), .45); GRADE.update(show.BRIGHT)
    camera((-.10, -6.7, .9), (.12, 0, 2.05), lens=36, focus=(0, 0, 1.4), f=8, roll=3)
    hero('maestrigon', 'idle', .8, at=(.12, 2.7, .35), face=0, size=1.12, glow=.9, dark=.62)
    a = hero('trileon', 'attack', .80, at=(-2.35, .25, -.45), face=66, size=.88, glow=.4, dark=1.05); b = hero('polarion', 'defend', .8, at=(1.95, .3, -.40), face=-62, size=.60, glow=.7, dark=1.1)
    strings(a, ((-1.0, 1.2, 3.55), (-1.3, 1.2, 3.5), (-.8, 1.2, 3.6)), ('fpaw.L', 'fpaw.R', 'head')); strings(b, ((1.2, 1.2, 3.6), (1.5, 1.2, 3.55)), ('head', 'neck'))
    halo((.12, .1, 1.35), .7, '#ffd08a', 1.1, 2.0); sparks(24, (-.5, -.5, .9), (.8, .5, 2.0), '#ffd08a', .014, 6, 3, (0, 0, 1), .8, 4, near=2)
    lamp('SPOT', (0, -4.0, 8.5), '#ffe6c0', 34, to=(0, 0, 1.0), size=.3, angle=36); lamp('AREA', (4, 3, 4), '#ff8f7a', 6, to=(.6, 0, 1.4), size=1.6); lamp('AREA', (-4, 3, 4), '#9aa4ff', 6, to=(-.8, 0, 1.4), size=1.6)
    frame(.05)
