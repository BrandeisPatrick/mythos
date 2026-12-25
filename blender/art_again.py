"""The deck cards of Undead, Dino, Dragon, Tech and Magician once more, with the creatures these decks have now. Takes the place of the scenes of the same names in
art_fields.py, art_ways.py and art_signs.py (it is read after them).      /opt/blender-venv/bin/python blender/art.py way_undead [draft=1 out=build/art]
The heroes come from the files the game itself shows (<slug>_web.glb), so they are always the newest; nothing has to be built first."""
import math
import os
import subprocess

import art as kit
import art_signs
from art import *
from art import GRADE, TAU, spot_of  # noqa: F401
from art_fields import bare, disc, shaft, shape, stand, trim, haze_sheet, nod
from art_next import BRIGHT, UNPACK, own, scene, veil, bubble
from art_signs import smoke, curve
from art_ways import coin, frame, freeze, bend, reach

V3 = Vector
GRIP, WINGS, QUILL, FAN = .5, .5, .6, .8
ROAR, LIFT, MAW, EYE, CALL, TWIST = (.8, 1.05), .5, .4, art_signs.sign_dragon, ('summon', 1.4), 0


PLAIN = UNPACK.replace('await io.write', "for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) if (p.getMaterial()?.getName() !== 'fx' && p.getMaterial()?.getBaseColorTexture()) p.setAttribute('COLOR_0', null);\nawait io.write")  # there the game keeps wear and shade, not colour


def cast(slug, *a, **k):
    """hero() from the packed file of the game."""
    root = os.path.abspath(kit.ROOT); f, g = os.path.join(root, 'assets/monsters', slug, slug + '_web.glb'), os.path.join(root, 'build/unpacked/assets/monsters', slug, slug + '.glb')
    if not os.path.exists(g) or os.path.getmtime(g) < os.path.getmtime(f): os.makedirs(os.path.dirname(g), exist_ok=True); t = f'{g}.{os.getpid()}.glb'; subprocess.run(['node', '--input-type=module', '-e', PLAIN, f, t], check=True, cwd=root); os.replace(t, g)
    kit.ROOT = os.path.join(root, 'build/unpacked')
    try: return hero(slug, *a, **k)
    finally: kit.ROOT = root


def pit(at, r, light='#7fe6e6', power=1.6, seed=1, n=26):
    """A small grave that has just opened: a ring of thrown earth, light standing in it."""
    at = V3(at); earth = solid('#3b3a44', .9); g = np.random.RandomState(seed); V, F = [], []; m, q = 48, 9
    for j in range(q):
        t = j / (q - 1); rr = r * (.82 + .75 * t); h = r * .30 * math.sin(math.pi * t) ** .8
        for i in range(m): a = TAU * i / m; w = 1 + .10 * math.sin(3 * a + seed) + .05 * math.sin(7 * a + seed * 2); V.append(at + V3((rr * w * math.cos(a), rr * w * math.sin(a), h * (1 + .35 * math.sin(5 * a + seed * 3)) - .02)))
    F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(q - 1) for i in range(m)]; mesh(V, F, earth, name='earth')
    o = mesh([at + V3((r * .92 * math.cos(TAU * i / 40), r * .92 * math.sin(TAU * i / 40), .03)) for i in range(40)], [tuple(range(40))], shine(light, power), False, 'pit'); bare(o); lamp('POINT', at + V3((0, 0, r * .7)), light, r * r * 1.6, size=r * .4)
    shaft(at + V3((0, 0, .05)), at + V3((0, 0, r * 4.6)), r * .85, r * 1.25, light, .55, 1.3)
    rocks(n, at + V3((0, 0, .1)), r * 2.0, r * .13, up=1.3, mat=earth, seed=seed, lo=at.z + .03)


# ------------------------------------------------------------------ Undead
@art
def field_undead():
    """Hallowed Ground: little Taperling carries his light through the yard; the night over it has the shape of the headmistress."""
    scene('undead', sky=1.5, dark=1.15); GRADE.update(BRIGHT); camera((.9, -9.2, 1.0), (.2, 0, 3.9), lens=28, focus=(-1.2, -4.3, 1.2), f=9)
    h = cast('taperling', 'idle', .6, face=24, size=1.9, glow=1.2); stand(h, -.95, -4.3, .02); lamp('POINT', (-1.15, -4.7, 3.2), '#8ff0f0', .7, size=.2)
    b = cast('obsequia', 'idle', .5, face=14, size=6.0, glow=1.6); veil(b, '#4fb4bc', .40, .6); stand(b, 3.0, 19, -.6)
    lamp('AREA', (-5, -8, 5), '#fff4e4', 4.5, to=(-1.2, -4.3, 1.2), size=1.6); lamp('AREA', (-10, 8, 16), '#d8f4ff', 60, to=(2.6, 19, 9), size=4); lamp('AREA', (2, -2, 3.4), '#6fd0d8', 5, to=(-1.1, -4.3, 1.4), size=1)
    frame(.05)


@art
def way_undead():
    """Night Class: the harpist plays, and one after the other his pupils come up out of the ground, until three stand there."""
    scene('undead', sky=1.3, dark=1.0, at=(1, 3, 0)); GRADE.update(BRIGHT); camera((-.4, -6.6, 1.25), (.02, 0, 1.72), lens=38, focus=(0, -.4, 1.3), f=8, roll=-2)
    h = cast('threnold', 'attack', .7, face=-34, size=1.12, glow=1.0); stand(h, 1.62, .9, .0); c = coin('undead', (-.75, 1.5, 3.02), .80, face=-6, tilt=8, glow=.35, colour='#c8fbff')
    for s, x, y, z, k, t, f, r in (('taperling', -1.85, -.45, .02, 1.15, .5, 26, .40), ('hushby', -.86, -.95, -.12, 1.10, .6, 14, .40), ('ribbin', .20, -1.45, -.30, 1.0, .5, 10, .36)): pit((x, y, 0), r, seed=int(x * 9) + 30); q = cast(s, 'idle', t, face=f, size=k, glow=1.0); stand(q, x, y, z)
    lamp('AREA', (-4, -5, 5), '#fff2e0', 5.0, to=(-.4, -.4, 1.2), size=2); lamp('AREA', (3.5, 3.5, 4.5), '#7fdce8', 9, to=(.6, 0, 1.5), size=1.6); lamp('AREA', (3.5, -4.5, 3.5), '#ffffff', 2.6, to=(1.3, .6, 1.5), size=1.4)
    frame(.10)


@art
def sign_undead():
    """Raise the Yard: the headmistress lifts her key, and in every free place the ground opens."""
    scene('undead', sky=1.3, dark=1.0, at=(0, 5, 0)); GRADE.update(BRIGHT); camera((.5, -7.4, 1.0), (.0, 0, 2.12), lens=37, focus=(0, -.6, 1.6), f=8, roll=3)
    b = cast('obsequia', 'attack', .75, face=-10, size=1.18, glow=1.3); stand(b, .15, 1.9, .0)
    for s, x, y, z, k, t, f, r in (('fetchet', -1.25, -1.75, -.22, 1.12, .5, 28, .56), ('hushby', 1.12, -1.75, -.10, 1.05, .8, -20, .42), ('ribbin', 2.35, .5, .15, 1.1, .5, -24, .40)): pit((x, y, 0), r, seed=int(x * 7) + 40); q = cast(s, 'idle', t, face=f, size=k, glow=1.0); stand(q, x, y, z)
    halo((.1, 3.4, 3.7), 3.0, '#5fd0dc', .55, 1.8); lamp('AREA', (-4, -5.5, 5), '#fff2e0', 5.5, to=(0, 0, 1.6), size=2); lamp('AREA', (4, 4, 5), '#7fdce8', 9, to=(0, 1, 2), size=1.8)
    frame(.08)


# ------------------------------------------------------------------ Dino
def amber(at, size, seed=3, color='#f0921e', rim='#ffe6a0', body=.20):
    """A lump of old resin, clear in the middle, glowing at its edge."""
    from ground import Geo
    g = Geo(); g.blob((0, 0, 0), size, seed, .10, 48, 1.0); m = shine(color, 1.0); o = mesh([V3(at) + V3(v) for v in g.v], g.f, m, name='amber'); nt, N, L = nodes(m); e, out = next(n for n in nt.nodes if n.type == 'EMISSION'), next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lw, q, k, t, x, c, gl, y = (N('ShaderNode' + n) for n in ('LayerWeight', 'Math', 'Math', 'BsdfTransparent', 'MixShader', 'Mix', 'BsdfGlossy', 'MixShader')); lw.inputs[0].default_value = .5; q.operation = 'POWER'; q.inputs[1].default_value = 2.6; L(lw.outputs['Facing'], q.inputs[0]); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value, k.inputs[2].default_value = .72, body; L(q.outputs[0], k.inputs[0])
    c.data_type = 'RGBA'; c.inputs[6].default_value, c.inputs[7].default_value = rgb(color), rgb(rim); L(q.outputs[0], c.inputs[0]); L(c.outputs[2], e.inputs[0]); L(k.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); gl.inputs['Roughness'].default_value = .12; y.inputs[0].default_value = .07; L(x.outputs[0], y.inputs[1]); L(gl.outputs[0], y.inputs[2]); L(y.outputs[0], out.inputs[0]); return bare(o)


def crescent(at, r, a0, a1, wide, face, tilt, color, power=3.0, core='#fff2c8'):
    """One clean stroke of a claw or a jaw: thick in the middle, sharp at both ends."""
    R = Euler((math.radians(tilt[0]), math.radians(tilt[1]), math.radians(face))).to_matrix(); n = 60
    for k, c, p, al, lift in ((1.0, color, power * .55, .55, 0), (.55, core, power, 1.0, -.02)):
        V = []
        for i in range(n + 1): t = i / n; a = math.radians(a0 + (a1 - a0) * t); w = wide * k * math.sin(math.pi * t) ** .9 / 2; V += [V3(at) + R @ V3((q * math.cos(a), lift, q * math.sin(a))) for q in (r - w, r + w)]
        bare(mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], shine(c, p, al), name='crescent'))


@art
def field_dino():
    """Hallowed Ground: a young Domelet before a lump of amber as high as a house; in it, unharmed, the king of the river."""
    scene('dino', sky=1.2, dark=1.05); GRADE.update(BRIGHT); camera((-.5, -9.2, 1.0), (.2, 0, 3.8), lens=28, focus=(-1.2, -4.4, 1.2), f=9); trim(lambda x, y, z: not (y > 8 and abs(x - 2) < 13 and z > .3))
    h = cast('domelet', 'idle', .5, face=38, size=1.05, glow=.6); stand(h, -1.35, -4.3, .02); nod(h, 14)
    b = cast('spinarok', 'attack', .9, face=36, size=2.35, glow=1.2); veil(b, '#e8891e', .36, .7); stand(b, 2.6, 16, 1.3); amber((2.6, 16.4, 5.4), (8.4, 5.4, 7.2), 5, '#e87c12', '#ffdc90', .27)
    lamp('AREA', (-5, -8, 5), '#fff2dc', 4.5, to=(-1.3, -4.3, 1.2), size=1.6); lamp('AREA', (-9, 6, 15), '#ffe6b8', 90, to=(2.6, 16, 6), size=3); lamp('AREA', (1.4, -1.8, 3.0), '#ffb040', 6, to=(-1.2, -4.3, 1.3), size=1).visible_glossy = False; lamp('POINT', (3, 11.0, 1.5), '#ffb040', 5, size=1.0).visible_glossy = False
    frame(.05)


@art
def way_dino():
    """Crushing Advance: Tricerion comes straight through the wall that was to stop him; the crest rides before him like a ram."""
    scene('dino', sky=1.2, dark=1.0, at=(0, 4, 0)); GRADE.update(BRIGHT); camera((-1.3, -6.4, .75), (.1, 0, 1.75), lens=34, focus=(0, -.9, 1.4), f=7, roll=5)
    h = cast('tricerion', 'attack', .95, face=-24, size=1.22, glow=.5); stand(h, .55, 1.5, .02); c = coin('dino', (-1.28, -1.75, 1.02), .56, face=-16, tilt=-14, spin=14, glow=.15)
    wall = solid('#b98a5e', .85); rng = np.random.RandomState(4)
    for sg in (-1, 1):
        for i in range(3):
            for j in range(5 - i): bpy.ops.mesh.primitive_cube_add(size=1, location=(.25 + sg * (2.35 + i * .92 + .46 * (j % 2)) + rng.uniform(-.04, .04), .25 - .10 * i, .28 + j * .52)); o = bpy.context.object; o.scale = (.88, .60, .49); o.rotation_euler = (0, sg * (.10 if i == 0 else .02) * j * .5, rng.uniform(-.06, .06)); o.data.materials.append(wall); b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments = .06, 2
    for i in range(13):
        a, q = rng.uniform(.05, math.pi - .05), rng.uniform(2.1, 3.0); bpy.ops.mesh.primitive_cube_add(size=1, location=(.1 + q * math.cos(a) * 1.05, -.9 - rng.uniform(0, 1.5), 1.1 + q * math.sin(a) * .85)); o = bpy.context.object; s_ = rng.uniform(.18, .46); o.scale = (s_ * 1.4, s_, s_ * .85); o.rotation_euler = rng.uniform(0, 3, 3); o.data.materials.append(wall); b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments = .05, 2
    smoke((.2, 3.6, .9), 8.5, 3.4, '#d8b48c', '#f4dcb4', 1.0, .55, 2.0, 2.0, .42)
    lamp('SPOT', (-3.5, -6, 7), '#fff0d4', 34, to=(.1, 0, 1.4), size=.4, angle=42); lamp('AREA', (4, 3.5, 4.5), '#ffb860', 9, to=(.3, .8, 1.8), size=1.6); lamp('AREA', (3.5, -5, 2.5), '#ffe8d0', 3, to=(.2, 0, 1.5), size=2)
    frame(.08)


@art
def sign_dino():
    """Primal Fury: Regnath has bitten, and is already biting again: his second blow stands before him in amber light."""
    scene('dino', sky=1.15, dark=.95, at=(3, 5, 0)); GRADE.update(BRIGHT); camera((-.4, -6.6, .8), (.0, 0, 2.05), lens=33, focus=(0, 0, 2.0), f=8, roll=-5)
    a = cast('regnath', 'attack', ROAR[0], face=-42, size=1.0, glow=.6); stand(a, .72, .2, -.04); b = cast('regnath', 'attack', ROAR[1], face=-42, size=1.12, glow=.6); own(b); shape(b, '#ff8a1c', '#ffe9b0', p=1.6, power=1.0, alpha=.62); stand(b, -.75, 2.2, .30)
    for k in (0, 1): crescent((-.38 + .62 * k, -1.9, 1.55 + .34 * k), 1.5, 140, 232, .26, 0, (0, 20), '#ff9a24', 3.0)
    rocks(16, (-1.6, -.9, .3), 1.6, .11, mat=solid('#a87a50', .85), seed=6, lo=.02)
    lamp('SPOT', (-3.5, -5, 7), '#fff0d4', 30, to=(.6, .5, 2.0), size=.4, angle=42); lamp('AREA', (4, 4, 5), '#ffb860', 10, to=(1, 1, 2.2), size=1.6); lamp('AREA', (3, -5, 2.5), '#ffe8d0', 3, to=(.8, .6, 1.8), size=2)
    frame(.07)


# ------------------------------------------------------------------ Dragon
@art
def field_dragon():
    """Hallowed Ground: Kaivorn lifts the spear with the pearl, and the smoke over the mountain winds itself into his dragon."""
    scene('dragon', sky=1.5, dark=1.15); GRADE.update(BRIGHT); camera((-.5, -9.2, .95), (.2, 0, 3.9), lens=28, focus=(-1.2, -4.3, 1.4), f=9)
    h = cast('kaivorn', 'attack', LIFT, face=28, size=1.45, glow=.8); stand(h, -1.25, -4.3, .02)
    b = cast('shenlao', 'attack', .7, face=-26, size=4.4, glow=1.6); veil(b, '#ff7a34', .46, .85); stand(b, 2.4, 19, 3.6)
    lamp('AREA', (-5, -8, 5), '#fff0e0', 5, to=(-1.2, -4.3, 1.4), size=1.6); lamp('AREA', (-10, 6, 16), '#ffe0b0', 100, to=(2.4, 19, 9), size=3); lamp('AREA', (12, 10, 2), '#38c8a8', 40, to=(2.4, 19, 8), size=4); lamp('AREA', (1.4, -1.8, 3.2), '#ff9a50', 6, to=(-1.2, -4.3, 1.5), size=1)
    frame(.05)


@art
def way_dragon():
    """Wyrmblood: two flames were laid before the crest; one was enough, the other still burns, and Cindermaw is already there."""
    scene('dragon', sky=1.3, dark=1.0, at=(0, 4, 0)); GRADE.update(BRIGHT); camera((.3, -6.4, .95), (.0, 0, 2.05), lens=34, focus=(0, -.6, 1.7), f=7, roll=-3)
    h = cast('cindermaw', 'attack', MAW, face=-22, size=1.0, glow=.8); stand(h, .55, 1.9, .02); c = coin('dragon', (-.10, -1.45, .90), .60, face=-4, tilt=-8, glow=.15)
    dark = solid('#3c3038', .5, .3); gold_ = solid('#d8a040', .3, .9)
    for x in (-1.42, 1.42):
        tube([(x, -1.35, z) for z in (0, .06, .12, .30, .52, .62, .70)], [.30, .30, .16, .09, .14, .30, .34], dark, 32); tube([(x, -1.35, z) for z in (.68, .72)], [.35, .35], gold_, 32)
    flame((-1.42, -1.35, .70), 1.25, .24, '#ff8a24', '#ffe6a0', 3.2, 11, 3); lamp('POINT', (-1.42, -1.6, 1.3), '#ff9a40', 1.4, size=.2)
    smoke((1.46, -1.30, 1.30), .75, 1.35, '#8a7880', '#d8c8c8', 1.0, .55, 4.0, 2.4, .40)
    lamp('SPOT', (-3.5, -6, 7), '#fff0dc', 32, to=(.2, .6, 1.8), size=.4, angle=44); lamp('AREA', (4, 4, 5), '#ff7a38', 11, to=(.4, 1.6, 2.4), size=1.6); lamp('AREA', (3.5, -5, 3), '#ffe4d0', 3.4, to=(.2, 0, 1.7), size=2)
    frame(.08)


@art
def sign_dragon():
    """Call of the Elder Wyrm: Dravenna lifts her lance, and the mountain behind her opens an eye. The accepted scene, with her new armour."""
    old = art_signs.hero; art_signs.hero = lambda slug, clip, t, **k: cast(slug, *CALL, **{**k, 'face': k['face'] + TWIST})
    try: EYE()
    finally: art_signs.hero = old


# ------------------------------------------------------------------ Tech
@art
def field_tech():
    """Hallowed Ground: Lodegar on the landing field; over the city the lights gather into Polarion."""
    scene('tech', sky=2.2, dark=1.3); GRADE.update(BRIGHT); camera((-.5, -9.2, .95), (.2, 0, 3.8), lens=28, focus=(-1.2, -4.3, 1.2), f=9); trim(lambda x, y, z: not (z > 2.0 and y > 14 and abs(x) < 15))
    h = cast('lodegar', 'idle', .6, face=36, size=1.35, glow=1.4); stand(h, -1.25, -4.3, .02)
    b = cast('polarion', 'idle', .6, face=-40, size=3.9, glow=1.4); veil(b, '#3aa8e0', .30, .6); stand(b, 7.0, 20, 7.2); halo((3.4, 27, 10), 13, '#4aa8f0', .75, 1.4)
    lamp('AREA', (-5, -8, 5), '#ffffff', 5, to=(-1.1, -4.3, 1.2), size=1.6); lamp('AREA', (-10, 6, 16), '#e4f6ff', 110, to=(2.2, 20, 9), size=4); lamp('AREA', (1.4, -1.8, 3.2), '#5fd8ff', 7, to=(-1.1, -4.3, 1.3), size=1)
    frame(.05)


@art
def way_tech():
    """Iron Ascent: one and the same machine, turn after turn: small, larger, towering; every ring of light lifts it a step."""
    scene('tech', sky=2.0, dark=1.2, at=(2, 5, 0)); GRADE.update(BRIGHT); camera((-1.0, -7.0, .95), (.05, 0, 2.05), lens=34, focus=(-.2, -.3, 1.6), f=9, roll=3); trim(lambda x, y, z: not (z > .6 and y > 17 and abs(x - 2) < 15)); halo((1.6, 20, 5.5), 13, '#7cc8f8', .9, 1.3)
    for k, (x, y, z, s) in enumerate(((-1.62, -1.55, .10, .42), (-.62, -.20, .30, .74), (1.12, 1.55, .50, 1.32))):
        r = 1.15 * s; tube([(x, y, q) for q in (0, z * .7, z)], [r * 1.25, r * 1.25, r * 1.15], solid('#22262e', .3, .4), 64); bare(tube([(x + r * 1.27 * math.cos(a), y + r * 1.27 * math.sin(a), z * .72) for a in np.linspace(0, TAU, 90)], .022 + .012 * k, shine('#7fe8ff', 1.6 + 1.2 * k), 10)); h = cast('repulsar', 'idle', .5, face=-22, size=s, glow=1.0 + .5 * k); stand(h, x, y, z + .02)
    coin('tech', (1.10, -1.75, .88), .56, face=8, tilt=-10, glow=.05, colour='#a8f0ff')
    lamp('SPOT', (-4, -6, 7), '#ffffff', 40, to=(.2, .2, 1.8), size=.4, angle=46); lamp('AREA', (4, 4, 5.5), '#4fc8ff', 16, to=(.6, 1, 2.2), size=1.8); lamp('AREA', (3.5, -5, 3), '#dff4ff', 4, to=(.4, .4, 1.8), size=2)
    frame(.09)


@art
def sign_tech():
    """Core Salvage: the strongest machine has fallen and lies dark; the hand draws the core out of it and takes the light for itself."""
    scene('tech', sky=2.0, dark=1.15, at=(-3, 5, 0)); GRADE.update(BRIGHT); camera((-.3, -6.6, 1.1), (.05, 0, 1.85), lens=35, focus=(0, -.2, 1.6), f=8, roll=-4); trim(lambda x, y, z: not (z > .6 and y > 17 and abs(x + 3) < 15)); halo((.6, 20, 5), 13, '#7cc8f8', .9, 1.3)
    d = cast('repulsar', 'idle', .1, face=52, size=1.05, glow=.02, tilt=(-78, 0), dark=.7); stand(d, -1.25, .75, .0)
    p = cast('palmagon', 'attack', GRIP, face=-38, size=1.42, glow=1.6); stand(p, 1.22, .45, .02); q = V3((-.38, -.55, 2.12)); orb(q, .25, '#22b8f0', 2.6, '#c8f6ff'); halo(q + V3((0, .1, 0)), .8, '#4fd8ff', 1.0, 2.0); bare(tube([V3((-1.1, .3, .85)).lerp(q, t) for t in np.linspace(0, 1, 20)], [.16 - .09 * math.sin(math.pi * t) for t in np.linspace(0, 1, 20)], shine('#4fd8ff', 1.3, .4), 24)); lamp('POINT', q + V3((0, -.2, 0)), '#6fe6ff', 3.5, size=.25)
    for k, a in enumerate(((-1.15, .25, 1.0), (-.95, -.05, 1.35), (-.68, -.40, 1.72))): a = V3(a); n = (q - V3((-1.2, .3, .9))).normalized(); e = n.to_track_quat('Z', 'Y').to_matrix(); bare(tube([a + e @ V3((.36 * (1 - .2 * k) * math.cos(t), .36 * (1 - .2 * k) * math.sin(t), 0)) for t in np.linspace(0, TAU, 70)], .026, shine('#7fe8ff', 2.4), 10))
    lamp('SPOT', (-3, -6, 7), '#ffffff', 36, to=(.4, .2, 1.4), size=.4, angle=46); lamp('AREA', (4, 4, 5), '#4fc8ff', 14, to=(.6, .4, 1.8), size=1.6); lamp('AREA', (-4.5, 3, 3.5), '#8ab8ff', 9, to=(-1, .7, .8), size=1.4)
    frame(.09)


# ------------------------------------------------------------------ Magician
@art
def field_magician():
    """Hallowed Ground: Quartowl opens his covers under the great armillary; out of the night Folianix unfolds a thousand leaves."""
    scene('magician', sky=1.7, dark=1.15); GRADE.update(BRIGHT); camera((-.4, -9.2, 1.0), (.2, 0, 3.9), lens=28, focus=(-1.2, -4.3, 1.2), f=9); trim(lambda x, y, z: not (z > 1.0 and y > 14 and abs(x) < 13))
    h = cast('quartowl', 'attack', WINGS, face=26, size=1.35, glow=.8); stand(h, -1.05, -4.3, .02)
    b = cast('folianix', 'idle', .8, face=-12, size=4.6, glow=1.4); veil(b, '#8a5ae8', .34, .75); stand(b, 2.0, 20, 2.4); halo((2.0, 26, 9.5), 12, '#a06cff', .5, 1.5)
    lamp('AREA', (-5, -8, 5), '#fff2dc', 5, to=(-1.1, -4.3, 1.2), size=1.6); lamp('AREA', (-10, 6, 16), '#ffe6c0', 110, to=(2.0, 20, 9), size=4); lamp('AREA', (1.4, -1.8, 3.2), '#b48cff', 6, to=(-1.1, -4.3, 1.3), size=1)
    frame(.05)


@art
def way_magician():
    """Arcane Rite: Blottle writes one rune after the other into the air; each is larger and brighter than the last."""
    scene('magician', sky=1.5, dark=1.0, at=(2, 5, 0)); GRADE.update(BRIGHT); camera((.2, -6.6, 1.1), (.0, 0, 2.0), lens=35, focus=(0, -.4, 1.8), f=8, roll=3)
    h = cast('blottle', 'attack', QUILL, face=30, size=1.35, glow=.8); stand(h, -1.05, -.2, .02); coin('magician', (1.02, -.35, 1.12), .66, face=-14, tilt=-8, glow=.25)
    for k in range(5): a = math.radians(158 - 37 * k); p = V3((.12 + 1.62 * math.cos(a), -.55 - .05 * k, 2.10 + 1.42 * math.sin(a))); art_signs.rune(p, .19 + .065 * k, bpy.context.scene.camera.location, k, '#c08cff', 0, 3.0 + 1.5 * k)
    lamp('SPOT', (-3.5, -6, 7), '#fff0dc', 34, to=(-.2, 0, 1.5), size=.4, angle=44); lamp('AREA', (4, 4, 5), '#a070ff', 13, to=(0, .3, 2), size=1.6); lamp('AREA', (3.5, -5, 3), '#ffe8d8', 3.4, to=(.1, 0, 1.6), size=2); lamp('POINT', (.6, -1.1, 3.0), '#c09cff', 1.6, size=.4)
    frame(.08)


@art
def sign_magician():
    """Falling Constellation: Folianix shakes the runes out of the sky; one after the other they come down on the rival, the first already breaks on his shield."""
    scene('magician', sky=1.5, dark=.95, at=(-3, 6, 0)); GRADE.update(BRIGHT); camera((.4, -7.0, .95), (.0, 0, 2.15), lens=34, focus=(0, 0, 1.7), f=9, roll=-4); trim(lambda x, y, z: not (z > 1.0 and y > 14 and abs(x + 3) < 9))
    b = cast('folianix', 'attack', FAN, face=28, size=1.22, glow=1.2); stand(b, -1.75, 2.9, 1.75); v = cast('pavisard', 'defend', .8, face=-52, size=1.28, glow=.3); stand(v, 1.45, .3, .0); c = bpy.context.scene.camera.location
    S = [V3(q) for q in ((-.62, -.1, 4.02), (.02, -.35, 3.48), (.46, -.60, 2.76), (.62, -.85, 1.86))]
    for k, p in enumerate(S): art_signs.rune(p, .27 + .07 * k, c, k + 1, '#c08cff', 14 * k, 4 + 1.6 * k)
    for a, q in zip(S, S[1:]): bare(tube([a.lerp(q, t) for t in np.linspace(.12, .88, 12)], .018, shine('#f0dcff', 3), 8))
    halo(S[-1] + V3((.1, .1, -.05)), .95, '#c08cff', .55, 2.0); lamp('POINT', S[-1] + V3((.35, .1, .1)), '#c8a0ff', 1.6, size=.3); rocks(16, S[-1], 1.1, .08, mat=solid('#8a6ad0', .5), seed=5, lo=.05)
    lamp('SPOT', (-3.5, -6, 7), '#fff0dc', 34, to=(.3, .4, 1.8), size=.4, angle=48); lamp('AREA', (4, 4, 5), '#a070ff', 13, to=(.6, .6, 1.8), size=1.6); lamp('AREA', (4, -5, 2.5), '#ffe8d8', 4, to=(1.2, 0, 1.4), size=2)
    frame(.08)
