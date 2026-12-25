"""Card pictures of the deck Shadow with its present monsters (Renewal in ART.md): Moonless Arrival with the veiled giant, and the shared Bell of Silence with the empty armour.
field_shadow and way_shadow show Chochinra, Kohakura and Shizuren, who have not changed: they stay in art_renewed.py."""
import math

import numpy as np

import art_renewed  # noqa: F401  (loaded first, so that the pictures below win)
import art_spells  # noqa: F401
from art import *
from art_again import cast
from art_renewed import disc
from art_signs import card_back
from art_spells import blade, hold, lathe_, SIGNS, turned, mats_of, V3
from art_trooper import place
from art_ways import frame


def set_blade(h, bone, grip, way, edge, size):
    """Puts a blade that hangs on a bone of its own where the picture needs it: grip and direction in the world, its edge as far as possible towards `edge`."""
    rig, b = h['rig'], h['rig'].pose.bones[bone]; d = V3(way).normalized(); e = V3(edge); e = (e - d * e.dot(d)).normalized()
    A, B = Matrix((V3((0, 0, -1)), V3((1, 0, 0)), V3((0, -1, 0)))).transposed(), Matrix((d, e, d.cross(e))).transposed()  # as built it hangs down, the edge to its left
    rest = b.bone.matrix_local; b.matrix = rig.matrix_world.inverted() @ Matrix.Translation(grip) @ (B @ A.transposed()).to_4x4() @ Matrix.Scale(size, 4) @ Matrix.Translation(-rest.translation) @ rest
    bpy.context.view_layer.update()


@art
def sign_shadow():
    """Moonless Arrival: before the great moon stands the veiled one and lays a card on the roof without a sound; from under its edge a small lantern looks out."""
    place('shadow', sky=.16, dark=.34, at=(0, 6, 0)); GRADE.update(vignette=.42, bloom=.32)
    camera((-.15, -4.6, .80), (.05, 0, 1.72), lens=31, focus=(.1, -.4, 1.4), f=6, roll=-3); frame(.07)
    disc((1.0, 15, 8.0), 4.3, shine('#d8deff', .95)); halo((1.0, 14.6, 8.0), 7.5, '#7a90ff', .30, 2)
    cast('shikigon', 'attack', .32, at=(.62, 1.75, -.75), face=-14, size=1.10, glow=1.6, dark=.85)
    card_back(Vector((-.10, -.55, 1.12)), 1.75, (30, 12, -12))
    cast('chochinra', 'idle', .5, at=(-.62, -.72, -.06), face=22, size=.50, glow=1.7)
    lamp('POINT', (-.55, -1.1, .50), '#ffa850', 1.3, size=.15); lamp('POINT', (-.15, -.4, .45), '#ff9a48', 1.2, size=.2); halo((-.55, -.4, .5), .8, '#ff9a48', .5, 2)
    lamp('SPOT', (3.8, 5.5, 7), '#b8c6ff', 48, to=(.5, 1.6, 2.6), size=.4, angle=45); lamp('SPOT', (-3.4, 5, 6), '#b8c6ff', 30, to=(.4, 1.6, 2.4), size=.4, angle=45)
    lamp('AREA', (-2.8, -3.6, 3.8), '#c8ccff', 5.5, to=(.4, 1.2, 2.6), size=1.5); lamp('AREA', (3.2, -3.2, 2.4), '#a0b0ff', 2.4, to=(.2, .6, 1.4), size=1.5)
    mist(.005, '#8a98d8', lo=(-20, 6, -1), hi=(20, 13, 5))


@art
def hush():
    """Bell of Silence: the great bell has spoken. Where its ring has passed, the armour is grey, its fire is stone, and the blade stands still in the air above the small one."""
    place('shadow', sky=.22, dark=.4); GRADE.update(vignette=.42, bloom=.32)
    o = hold(cast('onibara', 'attack', 1.135, at=(1.42, .85, 0), face=-52, size=.96, glow=.9)); set_blade(o, 'blade', (.92, -.42, 2.62), (-.87, -.02, -.36), (-.3, 0, -1), 1.02)
    a, tip = blade(o, 'blade'); c = V3((-.55, .7, 2.30)); r = 1.98
    turned(mats_of(o), '#8a929c', c, None, r, soft=.06, rough=.05, light=1.25, edge='#d8f4ff', power=6, line=.05)
    w = cast('hushby', 'attack', .4, at=(-.75, -.35, 0), face=18, size=.98, glow=1.2)
    bell, k = V3((-.75, 3.0, 3.35)), 1.62
    bronze = solid('#a87430', .3, .95); age(bronze, next(q for q in bronze.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), 1.3, 'metal'); gold = solid('#e0a94e', .22, 1)
    pr = [(0, 1.32), (.18, 1.3), (.42, 1.2), (.60, 1.0), (.68, .7), (.72, .3), (.78, -.1), (.90, -.42), (1.08, -.62), (1.13, -.72), (1.06, -.76), (.94, -.6), (.74, -.2), (.6, .5), (0, .9)]
    rot = (-16, 12, 0); R = Euler([math.radians(q) for q in rot]).to_matrix(); lathe_([(p * k, q * k) for p, q in pr], bell, rot, bronze, 160)
    for z, q, t in ((.93, .645, .03), (.80, .67, .02), (.10, .755, .03), (-.02, .775, .02), (-.50, .985, .03), (-.73, 1.12, .045)):
        tube([bell + R @ V3((q * math.cos(x), q * math.sin(x), z)) * k for x in np.linspace(0, TAU, 120)], t * k, gold, 12)
    for q in range(12):  # our signs round its belly
        x = TAU * q / 12; e = V3((math.cos(x), math.sin(x), 0)); u = R @ V3((-math.sin(x), math.cos(x), 0)); up = R @ V3((.06 * math.cos(x), .06 * math.sin(x), 1))
        for x0, y0, x1, y1 in SIGNS[q % 6]: tube([bell + R @ (e * .735 + V3((0, 0, .27))) * k + (u * i + up * j) * .36 for i, j in ((x0, y0), (x1, y1))], .022, gold, 8)
    camera((-.05, -5.2, 1.35), (.10, 0, 1.95), lens=31, focus=(.2, -.1, 2.0), f=6, roll=3); frame(.03)
    m = bpy.data.materials.new('shell'); nt, N, L = nodes(m)  # the ring of sound: a bubble whose rim alone shines
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=128, ring_count=64); s = bpy.context.object; s.data.materials.append(m); bpy.ops.object.shade_smooth()
    for q in list(nt.nodes): nt.nodes.remove(q)
    out, e, t, x, lw, p, y = (N('ShaderNode' + q) for q in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'AddShader', 'LayerWeight', 'Math', 'Math'))
    lw.inputs[0].default_value = .5; p.operation = 'POWER'; p.inputs[1].default_value = 11; L(lw.outputs['Facing'], p.inputs[0]); y.operation = 'MULTIPLY'; y.inputs[1].default_value = 7; L(p.outputs[0], y.inputs[0]); L(y.outputs[0], e.inputs[1]); e.inputs[0].default_value = rgb('#a8e4ff')
    L(t.outputs[0], x.inputs[0]); L(e.outputs[0], x.inputs[1]); L(x.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'; s.visible_shadow = s.visible_diffuse = s.visible_glossy = False
    halo((1.8, 9, 4.6), 6.5, '#9db4d8', .8, 1.4)
    lamp('SPOT', (-3.2, -2.0, 5.6), '#ffd9a0', 50, to=bell + V3((-.4, 0, -.4)), size=.5, angle=36); lamp('SPOT', (4.0, 4.2, 5.8), '#cfe0ff', 50, to=(1.3, .6, 2.4), size=.4, angle=50)
    lamp('AREA', (2.8, -4.2, 3.2), '#ffe2d0', 5.5, to=(1.2, .4, 2.4), size=1.4); lamp('AREA', (-2.4, -3.6, 1.8), '#c8f4ff', 2.6, to=(-.7, -.3, .9), size=1)
    print('BLADE', tuple(a), tuple(tip))
