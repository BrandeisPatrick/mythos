"""Pictures of the decks Egypt and Norse: home ground, power, signature.
  /opt/blender-venv/bin/python blender/art.py field_egypt way_egypt sign_egypt field_norse way_norse sign_norse [draft=1 out=build/art]
Columns, ships and beasts come from blender/grounds/egypt.py and norse.py, signs and knots from blender/frieze.py: all our own drawings.
"""
import importlib.util
import math

import bmesh

from art import *
from art import GRADE, HERE, ROOT, TAU  # noqa: F401
import art_fields as F
import art_signs as S
import art_spells as P
import art_ways as W
import frieze as Z
import ui
from battle import plain, stone
from ground import Geo

ui.DECKS.update(ui.DECKS2)
V3 = Vector


# ------------------------------------------------------------------ helpers
def place_of(name):
    """The source of a battleground, for its columns, ships and paints."""
    sp = importlib.util.spec_from_file_location(f'ground_{name}', os.path.join(HERE, 'grounds', name + '.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def under(deck, sky=1.0, turn=0):
    """An empty scene under the sky of a battleground (the ground itself is packed in a way Blender cannot read)."""
    bg = stage(None, sky=sky); nt, N, L = nodes(bpy.context.scene.world); e, m, t = N('ShaderNodeTexEnvironment'), N('ShaderNodeMapping'), N('ShaderNodeTexCoord')
    e.image = bpy.data.images.load(os.path.abspath(os.path.join(ROOT, 'assets', 'grounds', deck, 'sky.webp'))); m.inputs['Rotation'].default_value[2] = math.radians(turn); L(t.outputs['Generated'], m.inputs[0]); L(m.outputs[0], e.inputs[0]); L(e.outputs[0], bg.inputs['Color']); return bg


class Put:
    """Stands in for the Ground of ground.py: shapes built for a battleground go straight into the picture. move: metres, size: factor."""
    def __init__(s, move=(0, 0, 0), size=1.0, turn=0): s.m = Matrix.Translation(move) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Scale(size, 4)

    def add(s, g, mat, part='prop', smooth=True, sharp=35, turn=True, ink=False, move=None):
        if not g.v: return None
        me = bpy.data.meshes.new('put'); me.from_pydata([tuple(map(float, v)) for v in g.v], [], g.f); me.materials.append(mat)
        if turn: b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
        o = link(bpy.data.objects.new('put', me)); o.matrix_world = s.m; return o


def flat(h, y, deep=.16):
    """Presses a hero into a wall at y: a relief."""
    e = link(bpy.data.objects.new('wall', None)); e.location = (0, y, 0); e.scale = (1, deep, 1); h['root'].parent = e; bpy.context.view_layer.update(); return h


def ridge(y, high, low, color, snow, seed=1, x=(-30, 30), n=130, rough=1.0):
    """A far range of mountains, snow on its shoulders."""
    X, V = np.meshgrid(np.linspace(*x, n), np.linspace(0, 1, 26)); q = lambda k, s_: Z.noise(X, V * 6 + s_, k, seed + s_)
    H = low + (high - low) * np.clip(.5 + .75 * (1 - 2 * np.abs(q(.12, 0) * 0 + Z.noise(X, X * 0, .13, seed))) * .6 + .3 * Z.noise(X, X * 0, .4, seed + 2) + .12 * Z.noise(X, X * 0, 1.1, seed + 3), .05, 1.4)
    g = Geo(); g.grid(np.stack([X + .8 * rough * q(.5, 1), y - (1 - V) * high * .9 + rough * q(.35, 2) * 1.4, H * V - 1], -1)); m = solid(color, .9); nt, N, L = nodes(m); p = next(n_ for n_ in nt.nodes if n_.type == 'BSDF_PRINCIPLED'); ge, s, r, x_, no, a = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeMix'), N('ShaderNodeTexNoise'), N('ShaderNodeMath')
    L(ge.outputs['Normal'], s.inputs[0]); L(ge.outputs['Position'], no.inputs['Vector']); no.inputs['Scale'].default_value = .9; a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .7; L(no.outputs[0], a.inputs[0]); L(s.outputs[2], a.inputs[2]); r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = .86, .98; L(a.outputs[0], r.inputs['Value']); x_.data_type = 'RGBA'; x_.inputs[6].default_value, x_.inputs[7].default_value = rgb(color), rgb(snow); L(r.outputs[0], x_.inputs[0]); L(x_.outputs[2], p.inputs['Base Color'])
    return F.geo(g, m)


def curl(at, wide, high, over, mat, seed=1, n=190, m=80, turn_=0):
    """A breaking wave that has turned to ice: it leans over to the right; long blades hang and stand at its crest."""
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m)); k = 1 + .08 * np.sin(u * 5 + seed) + .06 * np.sin(u * 11 + seed * 2) + .05 * Z.noise(u * wide, v * 0, 1.1, seed); a = v * 1.42 * math.pi / 1.55  # it rises, bends over and hooks down
    x = -over * 1.1 + over * (.10 * v + 1.55 * np.maximum(0, v - .28) ** 1.35) * k; z = high * np.sin(a * .72 + .02) ** .85 * k - high * .34 * np.maximum(0, v - .74) ** 1.2 * 3.0; f = .035 * high / 3 * np.sin(u * wide * 7 + 1.5 * Z.noise(u * wide, v * 3, 1.0, seed + 4) + v * 2.0) * np.sin(np.pi * np.clip(v * 1.05, 0, 1))  # frozen strands
    c, s = math.cos(math.radians(turn_)), math.sin(math.radians(turn_)); y = u * wide; put = lambda X, Y, H: np.stack([at[0] + X * c - Y * s, at[1] + X * s + Y * c, at[2] + H], -1); g = Geo(); g.grid(put(x + f, y, z)); g.grid(put(x - .22 - f, y, z - .05)[::-1]); q = np.random.RandomState(seed)
    for i in range(64):
        j = q.randint(1, n - 1); r = q.uniform(.93, 1); i_ = int(r * (m - 1)); p = put(x, y, z)[i_, j]; w = q.uniform(.04, .09) * high / 3; long = q.uniform(.25, .75) * high / 3; d = put(np.array(q.uniform(.25, .7)), np.array(q.uniform(-.15, .15)), np.array(-1.0)) - np.array(at); g.tube([p, p + d * long * .5, p + d * long], [w, w * .6, .004], 6)
    return F.geo(g, mat, True, 40)


def ice(color='#8fd4f0', deep='#1d5f94', rough=.12, glow=.12):
    """Clear thick ice: dark where one looks into it, light at its rims."""
    m = solid(color, rough); nt, N, L = nodes(m); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); w, x, g, b = N('ShaderNodeLayerWeight'), N('ShaderNodeMix'), N('ShaderNodeTexNoise'), N('ShaderNodeBump'); w.inputs[0].default_value = .42; x.data_type = 'RGBA'; x.inputs[6].default_value, x.inputs[7].default_value = rgb(deep), rgb('#eafaff'); L(w.outputs['Facing'], x.inputs[0]); L(x.outputs[2], p.inputs['Base Color']); L(x.outputs[2], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow
    g.inputs['Scale'].default_value, g.inputs['Detail'].default_value = 2.2, 4; b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .5, .12; L(g.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal']); return m


def plain_(h):
    """Takes away what a clip conjures up out of the body's own mesh (ice, sand): every corner that hangs on a bone fx_..."""
    for o in h['body']:
        bad = {g.index for g in o.vertex_groups if g.name.startswith('fx_')}; b = bmesh.new(); b.from_mesh(o.data); l = b.verts.layers.deform.active
        if l and bad: bmesh.ops.delete(b, geom=[v for v in b.verts if any(k in bad and w > .5 for k, w in v[l].items())], context='VERTS'); b.to_mesh(o.data)
        b.free()
    bpy.context.view_layer.update(); return h


# ------------------------------------------------------------------ Egypt
@art
def field_egypt():
    """House of Two Suns: a small scarab rolls his ball into the beam of the first sun; on the wall behind him stands what he will become, the scarab king."""
    under('egypt', .34)
    camera((-1.5, -5.4, .75), (.15, 0, 2.05), lens=29, focus=(0, -.4, 1.0), f=9, roll=3)
    E = place_of('egypt'); c = Z.Canvas(16, 12, '#ecc88e', 60); x, y = c.x - 8, c.y
    c.lay('#d8643a', Z.disc(x, y, 3.05, .1, 6.9)); c.lay('#f4b83a', Z.disc(x, y, 2.7, .1, 6.9)); c.lay('#ffd97a', Z.disc(x, y, 2.2, .1, 6.9))
    for i in range(6):
        for sg in (-1, 1): c.lay(('#c8502c', '#2a3cae')[i % 2], Z.sign(i + 3 * (sg > 0), (x - .4 - sg * 4.6) / .74, (y - 1.8 - i * 1.7) / .74))
    for u in (-5.6, -3.6, 4.4, 6.4): c.lay('#2a3cae', np.abs(x - u) - .05)
    E.leaves(c, 0, 1.0, 16, (E.LAPIS, E.TURQ)); k = Z.Skin(); k.wall((-8, 5), (8, 5), -.05, 12); k.add(Put(), c.material('wall', .85), smooth=False)
    b = flat(hero('khepharon', 'idle', .4, face=0, size=2.0, glow=3, wear=.5), 4.95, .13); lo, hi = box_of(b); b['root'].location.x += .1 - (lo.x + hi.x) / 2
    k = Z.Skin(); prof = [(1.32, 0), (1.36, .5), (1.2, .72), (1.12, 1.2), (1.24, 2.4), (1.22, 4.5), (1.14, 7.2), (1.0, 9.0), (.98, 9.7), (1.06, 10.3), (1.34, 11.4), (1.85, 12.5), (1.98, 12.75), (1.92, 13)]
    for x_, y_, t in ((-4.1, 2.6, .3), (4.5, 1.7, 2.6)): k.turned([(r * .72, h * .72) for r, h in prof], (x_, y_, 0), 48, turn=t)
    k.add(Put(), E.columns(), sharp=60)
    F.terrain(lambda X, Y: .02 + .10 * F.bumps(X, Y, .5, 3) + .012 * np.sin((X * .8 + Y * 1.6 + F.bumps(X, Y, .7, 5) * 2.4) * 9) + .5 * np.exp(-((X + 5) / 2) ** 2) + .35 * np.exp(-((X - 5) / 1.6) ** 2), stone('sand', '#c89a62', '#a87848', .95, .5, .12, cracks=0), (-14, 14), (-6, 6), 220)
    F.stand(hero('khepsol', 'idle', .5, face=50, size=1.22, glow=.8), .28, -.8, .02)
    lamp('SUN', (-6, -5, 9), '#ffe2b0', 1.9, to=(0, 2, 1.5), size=.12)
    lamp('SPOT', (-2.2, -1.0, 8.5), '#ffdf9a', 17, to=(.7, -.7, .4), size=.3, angle=19, blend=.7)
    S.key((3.6, -3.8, 2.2), '#86a4ff', 3.0, (.4, -.4, .9), 2); S.key((.5, 2.2, .8), '#ffb85a', 2.5, (.6, 5, 5.2), 1.5)
    F.shaft((-2.6, -1.6, 9.5), (.7, -.7, .02), .5, 1.1, '#ffe6a8', .20)
    sparks(34, (-1.4, -1.8, .2), (1.8, .8, 3.6), '#ffe2a0', .008, 5, 1, (0, 0, 1), .4, 4)
    GRADE.update(vignette=.32, sat=1.08, bloom=.28)


@art
def way_egypt():
    """Sleeper's Curse: she has broken the seal of the tomb; the mantis that slept behind it rises over her, and she turns to sand from the feet up."""
    under('egypt', .30); E = place_of('egypt')
    camera((-.5, -5.6, 1.15), (.18, 0, 1.55), lens=40, focus=(-.2, -.5, 1.5), f=5, roll=-5); W.frame(.05)
    k = Z.Skin(); k.wall((-7, 3.6), (7, 3.6), -.1, 10); c = Z.Canvas(14, 10, '#7c6484', 50); [c.lay('#4a3f78', Z.sign(i * 3 + j, (c.x - 1 - 2 * i) / .8, (c.y - 1.2 - 2 * j) / .8), .8) for i in range(7) for j in range(5)]; k.add(Put(), c.material('wall', .9), smooth=False)
    m = W.coin('egypt', (-.78, -.55, 1.55), .92, face=26, tilt=-3, spin=-6, glow=.1, colour='#5affe0'); W.breakage(m, (.72, .28), 200, 1.35, .10, 3, 3); W.breakage(m, (.70, .30), 120, .7, .06, 8, 1)
    h = F.stand(hero('dravenna', 'attack', .62, face=-30, size=1.02, glow=.3), .95, -.1, -.12)
    P.turned(P.mats_of(h), '#c9a57c', (.95, 0, 1.22), n=(-.15, 0, -1), soft=.10, rough=.42, edge='#4dffe0', power=2.4, light=1.1, line=.09)
    g = F.stand(hero('mantepher', 'idle', .4, face=14, size=1.22, glow=1), .25, 1.7, .35); F.shape(g, '#0f5a60', '#66ffe0', eyes='#ffffff', eye_power=5, p=1.7, power=.9, fade=(.3, 1.8))
    r = lambda x, y, z: W.on(m, x, y, z)
    sweep([r(.7, .3, .2), (.30, -1.0, 1.35), (1.1, -1.2, .85), (2.0, -.2, 1.0), (1.7, 1.0, 1.7)], [.10, .24, .30, .3, .1], '#1fd8c0', 1.9, '#c8fff2', seed=2)
    sweep([r(.6, -.1, .2), (.2, -1.2, .75), (1.1, -1.2, .30), (2.0, -.4, .50), (1.8, .8, .9)], [.10, .28, .34, .3, .1], '#1fd8c0', 1.7, '#a8ffec', seed=5)
    lamp('POINT', r(.8, .3, .55), '#4dffe0', 1.1, size=.3).visible_glossy = False
    S.key((-3.4, -4.2, 3.4), '#ffdca8', 3.4, (-.4, -.4, 1.5), 1.6); S.key((3.6, -3.4, 3.8), '#ffe0b8', 6, (1.0, 0, 1.9), 1.6); lamp('SPOT', (2.2, 3.0, 5.0), '#8a9cff', 26, to=(.8, 0, 1.6), size=.4, angle=50)
    lamp('SPOT', (-3, .5, 7), '#ffc878', 15, to=(0, 3.6, 2.4), size=.6, angle=52)
    F.terrain(lambda X, Y: -.05 + .10 * F.bumps(X, Y, .6, 3), stone('sand', '#8a6450', '#6a4a48', .95, .5, .2, cracks=0), (-10, 10), (-6, 4), 160)
    S.stones(9, (.1, -.5, 1.5), .9, .09, '#8a6a48', 4, .3, away=(1, -.8, .3)); sparks(30, (-.2, -1.2, .4), (2.2, .8, 2.8), '#ffd890', .010, 5, 3, (-.6, 0, .8), .5, 6)
    GRADE.update(vignette=.38, sat=1.1)


@art
def sign_egypt():
    """The Weighing: the scarab king lets go of the scale. In each bowl the strongest of one side, and both bowls fall."""
    under('egypt', .34); E = place_of('egypt')
    camera((.2, -7.4, 1.5), (.05, 0, 2.55), lens=35, focus=(0, -.6, 2.4), f=6, roll=-3); W.frame(.05)
    F.disc((0, 6.5, 5.6), 3.75, '#e0682c', .75); F.disc((0, 6.4, 5.55), 3.3, '#ffb244', .85)
    k = Z.Skin(); prof = [(1.24, 0), (1.22, 4.5), (1.14, 7.2), (1.0, 9.0), (.98, 9.7), (1.06, 10.3), (1.34, 11.4), (1.85, 12.5), (1.92, 13)]
    for x, t in ((-5.0, .5), (5.0, 2.2)): k.turned([(r * .8, h * .8 - 1) for r, h in prof], (x, 4.2, 0), 40, turn=t, v=[h / 13 for _, h in prof])
    k.add(Put(), E.columns(), sharp=60)
    b = F.stand(hero('khepharon', 'idle', .4, face=0, size=1.2, glow=1.6), 0, 1.7, -.85)
    gold = solid('#e8a838', .26, 1.0); dark = solid('#2a3cae', .3); g, q = Geo(), Geo(); A, B = np.array((-2.15, -.7, 3.86)), np.array((2.05, -.7, 4.22)); M = np.array((0, -.7, 4.42))
    g.tube([A + (-.12, 0, .16), A + (0, 0, .02), A * .55 + M * .45 + (0, 0, .12), M, B * .55 + M * .45 + (0, 0, .12), B + (0, 0, .02), B + (.12, 0, .16)], [.03, .07, .085, .12, .085, .07, .03], 14, 1, 6); q.blob(M, (.17, .17, .17), 1, 0, 12); g.tube([M, M + (0, 0, .5)], [.05, .03], 10)
    bowls = []
    for p, z, tilt in ((A, 1.42, 16), (B, 1.12, -14)):
        c = np.array((p[0] * 1.02, p[1], z)); R = np.array(Matrix.Rotation(math.radians(tilt), 3, 'Y')); at = lambda v: c + R @ np.array(v, float); r = .98
        prof = [(.05, -.34), (.5, -.28), (.86, -.10), (r, .06), (r + .03, .09), (r - .03, .10), (.82, -.04), (.48, -.20), (.05, -.26)]; g.grid([[at((u * math.cos(a), u * math.sin(a), h)) for a in np.linspace(0, TAU, 48, endpoint=False)] for u, h in prof], (False, True))
        for a in (.4, 2.5, 4.6): e = at((r * math.cos(a), r * math.sin(a), .08)); n = (e + p) / 2 + (.10 * math.sin(a * 3), 0, .05); g.tube([p, n, e], .022, 8, 1, 6)
        bowls.append((c, tilt))
    F.geo(g, gold, True, 50); F.geo(q, dark)
    l = F.stand(plain_(hero('drakhavn', 'attack', 2.45, face=40, size=.40, glow=.5)), bowls[0][0][0], bowls[0][0][1], bowls[0][0][2] - .12); r_ = F.stand(hero('cindermaw', 'attack', .5, face=-24, size=.46, glow=.5), bowls[1][0][0], bowls[1][0][1], bowls[1][0][2] - .12)
    for h, (c, t) in ((l, bowls[0]), (r_, bowls[1])): P.turned(P.mats_of(h), '#f0b850', (c[0], c[1], c[2] + .42), n=(0, 0, -1), soft=.10, rough=.4, scale=3, edge='#ffd060', power=5, light=1.5, line=.10)
    for (c, t), s_ in ((bowls[0], 1), (bowls[1], 4)):  # what they were runs out of the bowls as sand
        sweep([c + (0, -.55, .15), c + (.1, -.85, -.35), c + (.0, -.9, -1.5), c + (-.05, -.8, -3)], [.30, .34, .22, .14], '#ffb640', 2.6, '#fff0b8', seed=s_, alpha=.8)
    S.key((-3.6, -5, 4.6), '#fff0d0', 8, (0, .5, 2.8), 2); S.key((3.6, -4.4, 1.6), '#8ea6ff', 5, (0, .5, 2.4), 2); lamp('SPOT', (0, 5.0, 7.4), '#ffcf70', 42, to=(0, 1.2, 3.2), size=.5, angle=60); lamp('POINT', (0, -1.4, .4), '#ffb648', 1.6, size=.6).visible_glossy = False
    F.terrain(lambda X, Y: -1.5 + .25 * F.bumps(X, Y, .25, 3) + .10 * np.maximum(Y - 2, 0), stone('sand', '#94684e', '#74505a', .95, .5, .2, cracks=0), (-22, 22), (-6, 16), 200); sparks(30, (-3, -1.6, -.4), (3, .4, 3), '#ffd070', .010, 6, 3, (0, 0, -1), .3, 3)
    GRADE.update(vignette=.36, sat=1.08)


# ------------------------------------------------------------------ Norse
@art
def field_norse():
    """The Last Hall at night: a small smith on the ice lifts his hammer, and the northern lights over the fjord are the longship dragon, wings spread."""
    stage(None, sky=.8); backdrop('#5f86bc', '#0b1c4a', '#24508e'); N_ = place_of('norse')
    camera((1.3, -5.6, .8), (-.1, 0, 2.15), lens=29, focus=(-.1, -.3, 1.2), f=9, roll=-3)
    s = F.stand(plain_(hero('drakhavn', 'attack', 2.45, face=-48, size=4.0, glow=1)), 3.9, 18, 1.2); F.shape(s, '#125c74', '#8cffd0', eyes='#a8ffe0', eye_power=1.3, p=1.7, power=1.0, fade=(3.0, 8.0))
    for x, w, c, q in ((-8, 5.0, '#3fe0a8', 1), (-2.5, 4.0, '#5ab8ff', 4), (9, 5.0, '#9a7cff', 7)): sweep([(x, 24, 2), (x + 1.6, 24, 8), (x - .6, 24, 15), (x + 2.4, 24, 24)], [w * .7, w, w * .9, w * .5], c, .55, seed=q, alpha=.8)
    ridge(13, 4.4, 1.2, '#3c5a94', '#9cb8e0', 4)
    F.terrain(lambda X, Y: .03 + .12 * F.bumps(X, Y, .45, 3) + .9 * np.exp(-((X - 5) / 2) ** 2 - ((Y - 2) / 3) ** 2), stone('snow', '#8ea8cc', '#6c88b4', .9, .4, .12, cracks=0), (-22, 22), (-6, 13), 220)
    k = Z.Skin(); tim = N_.timber()  # the rib of an old ship
    for x, y, q in ((-3.75, 1.6, 1),): Z.beam(k, [(x, y, -.6), (x - .45 * q, y, 1.4), (x - .35 * q, y, 3.2), (x + .5 * q, y, 5.0), (x + 1.9 * q, y, 6.4)], [.30, .30, .28, .24, .16], [.34, .34, .32, .26, .16], (0, q, 0), 8, 16, (0, .6))
    k.add(Put(), tim, sharp=60)
    F.nod(F.stand(hero('ambolt', 'attack', .56, face=14, size=1.62, glow=1.2), -.5, -.45, -.16), 24)
    lamp('AREA', (0, 7, 9), '#7dffcc', 26, to=(0, 0, .5), size=6); S.key((-3.6, -4.0, 3.0), '#ffe0b4', 8, (-.5, -.4, 1.5), 1.6); S.key((4, -3, 3), '#90b8ff', 4, (0, 0, 1.1), 2)
    lamp('SUN', (4, -4, 7), '#a8c4ff', 1.1, to=(0, 2, 0), size=.4); sparks(46, (-4, -3, .2), (4, 4, 5), '#eef6ff', .013, 2.2, 1, (0, 0, -1), .4, 3)
    GRADE.update(vignette=.32, sat=1.1, bloom=.34)


@art
def way_norse():
    """Blood of Winter: the seal is split and the longship dragon is hurt; the red light runs back to him, and he strikes all the harder."""
    stage(None, sky=.7); backdrop('#a84a62', '#1a2450', '#4a3f78')
    camera((-1.0, -5.4, .85), (.05, 0, 1.5), lens=38, focus=(.1, -.8, 1.5), f=6, roll=5); W.frame(.05)
    F.disc((1.5, 13, 4.1), 2.6, '#ff5a4a', 1.5); ridge(11, 4.6, 1.2, '#33406e', '#b8a8c8', 6)
    h = F.stand(plain_(hero('drakhavn', 'attack', 2.0, face=-20, size=1.03, glow=1.4)), 1.0, 1.0, .0)
    m = W.coin('norse', (-.82, -.95, 1.12), .84, face=20, tilt=-6, spin=8, glow=.05, colour='#ff6a5a'); W.breakage(m, (-.15, .82), 262, 1.5, .10, 5, 3, mat=(shine('#ff3a34', 3.2), solid('#e8d0c8', .6)))
    q = np.random.RandomState(3); g = Geo()
    for i in range(17): a = -2.7 + i * .145 + q.uniform(-.05, .05); L_ = q.uniform(.25, .75); p, e = W.on(m, .95 * math.cos(a), .95 * math.sin(a), .0), W.on(m, (1 + L_) * math.cos(a), (1 + L_) * math.sin(a), q.uniform(-.1, .4)); g.tube([p, (p + e) / 2, e], [.13, .09, .004], 6)
    F.geo(g, ice(), True, 40)
    r = lambda x, y, z: W.on(m, x, y, z)
    sweep([(-2.1, -1.5, 1.2), (-.6, -1.6, 2.35), (.7, -.8, 3.15), (2.2, .5, 3.9)], [.10, .30, .42, .2], '#ff3038', 1.9, '#ffb8a0', seed=2)
    sweep([(-1.7, -1.9, .1), (-.2, -1.9, .55), (1.1, -1.5, 1.05), (2.6, -.4, 2.0)], [.10, .24, .34, .16], '#ff3038', 1.7, '#ffb8a0', seed=6)
    F.terrain(lambda X, Y: .02 + .12 * F.bumps(X, Y, .5, 3), stone('snow', '#7c88b0', '#5c6494', .9, .4, .15, cracks=0), (-22, 22), (-6, 11), 200)
    S.key((-3.6, -4.2, 3.4), '#dfeaff', 6, (.4, .3, 1.8), 1.6); lamp('SPOT', (3.0, 4.6, 4.4), '#ff6a54', 60, to=(.6, .4, 1.5), size=.4, angle=52); lamp('POINT', r(0, .2, .8), '#ff5a4a', 1.4, size=.3).visible_glossy = False; S.key((3.4, -3.6, 1.2), '#7890ff', 4, (.6, .2, 1.2), 1.6)
    sparks(34, (-2, -1.6, .2), (2.4, 1.5, 3), '#ffd8d0', .011, 4, 3, (.8, 0, .4), .4, 4); GRADE.update(vignette=.36, sat=1.1)


@art
def sign_norse():
    """The Long Winter: the wave of frost breaks over the table; the fire in the dragon's throat goes out, the bear with the rune stones is ice already: it spares neither side."""
    stage(None, sky=1.0); backdrop('#7fa8d8', '#16306c', '#3f70b0')
    camera((1.0, -6.6, .9), (.1, 0, 2.1), lens=33, focus=(.6, -.3, 1.9), f=7, roll=5); W.frame(.05)
    ridge(17, 6.5, 2.0, '#6a8cbc', '#e4f0ff', 4)
    curl((-.9, 3.6, -.2), 5.4, 5.6, 3.0, ice(glow=.05), 3)
    h = F.stand(hero('cindermaw', 'attack', 1.9, face=-48, size=1.38, glow=1.0), .72, .2, -.14); P.turned(P.mats_of(h), '#6fb4dc', (.72, 0, 1.55), n=(-.45, 0, -1), soft=.12, rough=.6, edge='#c8f2ff', power=1.5, light=1.15, line=.12)
    o = F.stand(hero('steinbjorn', 'idle', .5, face=30, size=.95, glow=.05), -1.25, .5, -.1); P.turned(P.mats_of(o), '#5f9ccc', (0, 0, -50), n=(0, 0, 1), soft=.1, rough=.1, light=1.5)
    F.terrain(lambda X, Y: .0 + .12 * F.bumps(X, Y, .5, 3), stone('snow', '#88a4cc', '#6484b4', .9, .4, .15, cracks=0), (-22, 22), (-6, 17), 200)
    q = np.random.RandomState(5); g = Geo()
    for i in range(20): x = q.uniform(-2.6, 1.0); y = q.uniform(-1.2, .9); k = q.uniform(.2, .5) * (1.1 - .35 * max(0, x)); g.tube([(x, y, -.1), (x + k * .35, y, k * .6), (x + k * .7, y, k * 1.1)], [.11, .075, .004], 6)
    F.geo(g, ice(glow=.05), True, 40)
    sweep([(-2.6, -1.4, 3.6), (-.9, -1.9, 2.9), (.6, -1.6, 1.2), (2.2, -1.0, .5)], [.3, .5, .45, .2], '#a8e4ff', .9, '#ffffff', seed=2, alpha=.6)
    S.key((-3.4, -4.6, 4.2), '#e8f6ff', 6, (0, .5, 1.8), 2); S.key((4.2, -3.6, 3.0), '#ffd0a8', 8, (1.2, 0, 1.8), 1.4); lamp('SPOT', (-.6, 7, 6), '#bfe8ff', 45, to=(0, 1.0, 2.2), size=.6, angle=56)
    sparks(60, (-3, -2.4, .2), (3, 2, 4.4), '#ffffff', .013, 2.6, 4, (1, -.1, -.5), .25, 3); GRADE.update(vignette=.3, sat=1.08, bloom=.30)
