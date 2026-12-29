"""Fiend: an idea for a new deck, three stills and an entrance. Demon kings of a burning throne: black stone skin over muscle, molten gold in the cracks, horns, torn banners for wings.
    /opt/blender-venv/bin/python blender/decks/new/fiend.py [small medium ace entrance] [w=900 spp=128 out=folder]   -> fiend_<name>.webp
Bodies: the soft volumes of blender/decks/dino.py; surfaces and camera: shells.py. x: own left, faces -y, z up."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
import bpy
import numpy as np
from mathutils import Matrix, Vector

import shells
from dino import Body, Ell, Limb, spline, two
from shells import A, OPT, TAU, bow, glowlamp, lamp, lin, mix, pipe, ramp, shoot, skin, smooth, wave

BLACK, COAL, BLOOD, RED, GOLD, HOT = '#0a0506', '#1c0a08', '#4a1408', '#c22a08', '#ff9a1c', '#ffd060'
unit = lambda v: A(v, float) / np.linalg.norm(v)


# ------------------------------------------------------------------ matter
def plain():
    """Horn, cloth, gold: takes colour and light from the points."""
    if 'plain' in bpy.data.materials: return bpy.data.materials['plain']
    m = bpy.data.materials.new('plain'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; p = nt.nodes['Principled BSDF']; c, g, n, b = N('ShaderNodeAttribute'), N('ShaderNodeAttribute'), N('ShaderNodeTexNoise'), N('ShaderNodeBump'); c.attribute_name, g.attribute_name = 'col', 'glow'
    L(c.outputs['Color'], p.inputs['Base Color']); L(c.outputs['Color'], p.inputs['Emission Color']); L(g.outputs['Fac'], p.inputs['Emission Strength']); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 22, 7; L(n.outputs[0], b.inputs['Height']); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .4, .02; L(b.outputs[0], p.inputs['Normal']); p.inputs['Roughness'].default_value = .58
    return m


shells.nacre = plain


def hide(scale=1.0):
    """Skin like cooled lava: dark plates, and where the point is hot (attribute heat) molten gold stands in the cracks."""
    k = f'hide{scale}'
    if k in bpy.data.materials: return bpy.data.materials[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; p = nt.nodes['Principled BSDF']

    def math_(op, a, b=None, clamp=False):
        q = N('ShaderNodeMath'); q.operation, q.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]
    tc, no, fine, w, vo, h = N('ShaderNodeTexCoord'), N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise'), N('ShaderNodeVectorMath'), N('ShaderNodeTexVoronoi'), N('ShaderNodeAttribute'); h.attribute_name = 'heat'
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 2.6 * scale, 5; fine.inputs['Scale'].default_value, fine.inputs['Detail'].default_value = 16 * scale, 8
    for q in (no, fine): L(tc.outputs['Object'], q.inputs['Vector'])
    w.operation = 'MULTIPLY_ADD'; L(no.outputs['Color'], w.inputs[0]); w.inputs[1].default_value = (.55 / scale,) * 3; L(tc.outputs['Object'], w.inputs[2]); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 2.7 * scale; L(w.outputs[0], vo.inputs['Vector']); d = vo.outputs['Distance']; heat = h.outputs['Fac']
    wide = math_('ADD', math_('MULTIPLY', heat, .10), .004); core = math_('SUBTRACT', 1, math_('DIVIDE', d, wide), True); core = math_('MULTIPLY', core, math_('MULTIPLY', math_('SUBTRACT', heat, .10, True), 1.6, True)); halo = math_('MULTIPLY', math_('SUBTRACT', 1, math_('DIVIDE', d, math_('MULTIPLY', wide, 3.2)), True), heat)
    r = N('ShaderNodeValToRGB'); L(core, r.inputs[0]); e = r.color_ramp.elements
    for q, (x, c) in zip((e[0], e[1], e.new(.30), e.new(.62)), ((0, '#000000'), (1, '#ffe08a'), (.22, '#d8380a'), (.55, GOLD))): q.position, q.color = x, (*lin(c), 1)
    L(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 2.6
    b = N('ShaderNodeValToRGB'); L(no.outputs[0], b.inputs[0]); e = b.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .32, .70, (*lin('#0b0607'), 1), (*lin('#3a120b'), 1); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(math_('MULTIPLY', halo, .8), x.inputs[0]); L(b.outputs[0], x.inputs[6]); x.inputs[7].default_value = (*lin('#8a1c06'), 1); L(x.outputs[2], p.inputs['Base Color'])
    hgt = math_('ADD', math_('MULTIPLY', math_('MINIMUM', d, .09), 6.0), math_('MULTIPLY', fine.outputs[0], .35)); bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .75, .045 / scale; L(hgt, bu.inputs['Height']); L(bu.outputs[0], p.inputs['Normal']); p.inputs['Roughness'].default_value = .40; p.inputs['Specular IOR Level'].default_value = .65
    return m


def flesh(prims, hot, h=.034, scale=1.0, base=.0):
    """The skin over all volumes. hot: (point, reach, strength) - where the fire inside comes near."""
    g = Body(*prims).lay(h, relax=8); me = bpy.data.meshes.new('body'); me.from_pydata(g.v.tolist(), [], [tuple(int(i) for i in f) for f in g.f]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); t = np.full(len(g.v), base)
    for p, r, s in hot: t = np.maximum(t, s * np.exp(-(np.linalg.norm(g.v - A(p, float), axis=1) / r) ** 2))
    a = me.attributes.new('heat', 'FLOAT', 'POINT'); a.data.foreach_set('value', t * (1 + .25 * wave(g.v[:, 0] * 3 + g.v[:, 1] * 2, g.v[:, 2] * 3, 3))); o = bpy.data.objects.new('body', me); bpy.context.scene.collection.objects.link(o); me.materials.append(hide(scale)); return o


def horn(path, r, tip=.10, power=.75, rings=11, n=120, flat=1.0, glow=1.6):
    """A horn or claw: black, ridged at the root, blood red further on, the point still glows."""
    P = spline(np.array(path, float), 40); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s /= s[-1]; t = np.linspace(0, 1, n); P = np.stack([np.interp(t, s, P[:, i]) for i in range(3)], 1)
    R = r * (1 - t) ** power * (1 + .07 * np.abs(np.sin(t * math.pi * rings)) ** .5 * (1 - t)) + .004; return pipe(P, R, ramp(t, (0, BLACK), (.45, COAL), (.72, '#5a1a0c'), (1 - tip, '#b8420c'), (1, HOT)), glow * smooth(t, 1 - 2.2 * tip, 1), 28, sec=(lambda a: 1 - (1 - flat) * np.abs(np.sin(a)) ** 2) if flat < 1 else None)


def limb(a, b, r, bulge=(0, 0, 0), k=.10, n=5):
    """Muscle between two joints; r: radii along it."""
    a, b, c = A(a, float), A(b, float), A(bulge, float); t = np.linspace(0, 1, len(r))[:, None]; return Limb(a + (b - a) * t + c * np.sin(math.pi * t), list(r), k=k)


def hand(w, d, side, nrm, size=1.0, curl=.5, spread=.30, claw=1.0, thumb=1, k=.05):
    """An open claw. d: where the fingers point, side: across the palm to the thumb, nrm: the way the palm looks. -> volumes, claws are set at once."""
    w, d = A(w, float), unit(d); side = A(side, float); side = unit(side - d * (side @ d)); nrm = np.cross(d, side) * np.sign(np.cross(d, side) @ A(nrm, float)); z = size; out = [Limb([w, w + d * .16 * z, w + d * .34 * z], [.095 * z, (.17 * z, .11 * z) if abs(side[2]) < .7 else (.12 * z, .16 * z), .14 * z], k=k * z)]
    for i in range(4):
        x = (1.5 - i) / 1.5; f = unit(d + side * x * spread); L = (.30, .34, .31, .25)[i] * z; p = [w + d * .30 * z + side * x * .125 * z]; q = f
        for j in range(3): q = unit(q + nrm * curl * (.35, .75, .85)[j]); p.append(p[-1] + q * L * (.95, .72, .5)[j])
        out.append(Limb(p, [.066 * z, .062 * z, .054 * z, .044 * z], k=.03 * z)); q2 = unit(q + nrm * curl * .7); horn([p[-1] - q * .09 * z, p[-1] + q * .12 * z * claw, p[-1] + q * .20 * z * claw + q2 * .18 * z * claw], .049 * z, rings=0, n=50)
    f = unit(d * .45 + side * thumb); p = [w + d * .12 * z + side * .08 * z * thumb]; q = f
    for j in range(2): q = unit(q + nrm * curl * .5 + d * .25); p.append(p[-1] + q * (.27, .20)[j] * z)
    out.append(Limb(p, [.078 * z, .068 * z, .050 * z], k=.04 * z)); horn([p[-1] - q * .05 * z, p[-1] + q * .14 * z * claw, p[-1] + unit(q + nrm * curl * .6) * .32 * z * claw], .053 * z, rings=0, n=50); return out


def foot(ankle, toe, size=1.0, spread=.42):
    a, t = A(ankle, float), A(toe, float); d = unit((t - a) * (1, 1, 0)); s = A((-d[1], d[0], 0)); ball = A((t[0], t[1], .15 * size)); out = [Limb([a, (a + ball) / 2 + d * .02, ball], [.125 * size, .115 * size, .15 * size], k=.08)]
    for x in (-1, 0, 1):
        q = unit(d + s * x * spread); e = ball + q * .30 * size; out.append(Limb([ball, ball + q * .16 * size + A((0, 0, .03)), e - A((0, 0, .06 * size))], [.11 * size, .10 * size, .075 * size], k=.05)); horn([e - q * .06 - A((0, 0, .05 * size)), e + q * .16 * size - A((0, 0, .02 * size)), e + q * .30 * size - A((0, 0, .135 * size))], .078 * size, rings=0, n=40)
    return out


def banner(pole, r, L, down, tongues=5, seed=1, wind=.22, u0=.10, first=.6, wide=.0):
    """A wing like a torn banner: a horn for a pole, and cloth that hangs from it in long burnt tongues."""
    if r: horn(pole, r, power=.55, rings=16, tip=.06)
    P = spline(np.array(pole, float), 60); n, m = 420, 120; u = np.linspace(u0, .985, n); s = np.linspace(0, 1, len(P)); T = np.stack([np.interp(u, s, P[:, i]) for i in range(3)], 1)[:, None]; v = np.linspace(0, 1, m)[None]; g = np.random.RandomState(seed); x = (u - u0) / (1 - u0) * tongues; i = np.floor(x).astype(int).clip(0, tongues - 1); f = x - i
    ln = g.uniform(.72, 1.0, tongues)[i] * (first + (1 - first) * np.sin(math.pi * np.clip(x / tongues, 0, 1) ** .8)); tooth = 1 - np.abs(f * 2 - 1) ** 1.6; tear = .10 * np.abs(((f * 7 + g.uniform(0, 1, tongues)[i]) % 1) - .5) * 2; H = (L * ln * (.34 + .66 * tooth - tear * (.3 + tooth)))[:, None]
    d = unit(down); side = unit(np.cross(d, unit(P[-1] - P[0]))); mid = ((i + .5) / tongues * (1 - u0) + u0); C = np.stack([np.interp(mid, s, P[:, j]) for j in range(3)], 1)[:, None]; pull = (v ** 1.8 * .55 * tooth[:, None])[..., None]; Q = T + (C - T) * pull + d * (H * v)[..., None]
    fold = np.sin(x[:, None] * TAU * .5 + v * 2.2 + seed) * .7 + np.sin(x[:, None] * TAU * 1.3 + v * 4) * .3; Q = Q + side * (wind * fold * (.12 + v ** 1.2))[..., None] + unit((P[-1] - P[0]) * (1, 1, 0)) * (wide * v ** 1.6 * L)[..., None]
    burn = smooth(v * H, H - .16 * L * .5, H); grain = .5 + .5 * wave(x[:, None] * 20, v * 9, seed); col = mix(ramp(v + 0 * H, (0, '#1a0807'), (.35, '#5a1409'), (1, '#33100a')), lin(BLACK), .55 * grain); col = mix(col, ramp(burn, (0, BLACK), (.55, BLACK), (.80, RED), (.93, GOLD), (1, HOT)), smooth(burn, .15, .4)); skin(Q, col, 1.5 * smooth(burn, .70, .95))


def molten(c, r, power=1.6, squash=(1, 1, 1)):
    u, v = np.linspace(0, math.pi, 60)[:, None], np.linspace(0, TAU, 90)[None]; B = np.stack([np.sin(u) * np.cos(v), np.sin(u) * np.sin(v), np.cos(u) + 0 * v], -1); n = wave(B[..., 0] * 6 + B[..., 1] * 5, B[..., 2] * 7, 8); skin(B * r * A(squash) * (1 + .05 * n[..., None]) + A(c, float), ramp(.5 + .5 * n, (0, RED), (.4, GOLD), (1, HOT)), power)


# ------------------------------------------------------------------ the king
CORE = A((0, -.50, 2.78))


def king():
    """The bodies of the ace; its own part, far too big: the crown of horns and the banners."""
    B = [Ell((0, .04, 1.86), (.40, .29, .30), k=.15), Limb([(0, .05, 1.90), (0, -.02, 2.20), (0, -.12, 2.55), (0, -.16, 2.90)], [(.34, .25), (.30, .22), (.48, .32), (.60, .36)], k=.12, up=(0, -1, 0)), Limb([(0, -.10, 3.05), (0, -.30, 3.32), (0, -.50, 3.46)], [.30, .20, .17], k=.12)]
    B += two(Ell((.30, -.38, 2.98), (.32, .17, .23), rot=(0, 14, 18), k=.06), Limb([(.12, -.24, 3.36), (.45, -.12, 3.30), (.80, -.10, 3.12)], [.16, .19, .17], k=.10), Limb([(.55, .10, 2.90), (.45, .06, 2.45), (.26, .06, 2.10)], [.20, .15, .09], k=.10), *[Ell((.115, -.30 + .03 * i, 2.40 - .16 * i), (.105, .065, .078), k=.035) for i in range(3)], Limb([(.34, -.22, 2.52), (.30, -.14, 2.24)], [.09, .07], k=.05), Ell((.90, -.10, 3.06), (.27, .27, .29), k=.09))
    B += [Ell(CORE + (0, -.02, .0), (.25, .34, .34), k=.05, cut=True)]
    for s, el, wr in ((1, (1.46, .02, 2.34), (1.52, -.78, 1.98)), (-1, (-1.42, .10, 2.30), (-1.66, -.42, 1.72))):                       # arms
        sh = A((s * .94, -.10, 3.02)); el, wr = A(el), A(wr); f = unit(wr - el); B += [limb(sh, el, (.22, .215, .18, .15)), limb(sh + (el - sh) * .25 + A((0, -.10, .02)), sh + (el - sh) * .85 + A((0, -.06, .02)), (.09, .145, .07), k=.05), limb(el, wr, (.15, .20, .165, .115, .10)), Ell(el + A((0, .06, 0)), (.14, .15, .14), k=.06)]; horn([el + A((0, .06, 0)), el + A((s * .10, .30, -.02)), el + A((s * .14, .58, .14))], .12, rings=5)
    B += hand((1.52, -.78, 1.98), (.10, -1, .10), (1, .1, .25), (0, 0, 1), 1.22, .55, .50, .8); B += hand((-1.66, -.42, 1.72), (-.12, -.55, -.80), (.55, -.8, .3), (1, .2, -.1), 1.22, .50, .42, .8)
    for hp, kn, an, to in (((.27, .02, 1.80), (.56, -.52, 1.16), (.62, .06, .46), (.66, -.40, 0)), ((-.27, .02, 1.80), (-.64, -.22, 1.08), (-.78, .46, .48), (-.86, .02, 0))):
        hp, kn, an = A(hp), A(kn), A(an); B += [limb(hp, kn, (.30, .33, .27, .19), (0, .03, 0), .14), Ell(kn + A((0, -.03, 0)), (.16, .15, .17), k=.06), limb(kn, an, (.17, .185, .13, .11), (0, .06, 0))] + foot(an, to, 1.25); horn([kn + A((0, -.10, 0)), kn + A((0, -.26, .10)), kn + A((0, -.34, .32))], .11, rings=3)
    # head: a long mask of stone, no mouth, a hard brow over two coals
    B += [Ell((0, -.62, 3.62), (.185, .24, .22), k=.08), Limb([(0, -.72, 3.60), (0, -.86, 3.45), (0, -.88, 3.27)], [(.165, .13), (.115, .10), (.045, .05)], k=.06, up=(0, -1, 0))] + two(Limb([(.02, -.90, 3.60), (.12, -.86, 3.665), (.20, -.70, 3.72)], [.035, .050, .045], k=.03), Limb([(.17, -.66, 3.55), (.13, -.82, 3.48), (.05, -.90, 3.36)], [.055, .050, .03], k=.04)) + two(Ell((.085, -.875, 3.575), (.062, .075, .032), rot=(0, -24, 0), k=.015, cut=True))
    flesh(B, [(CORE, .60, 1.0), ((1.55, -1.1, 2.0), .55, .85), ((-1.7, -.6, 1.4), .55, .85), ((.62, -.3, .2), .42, .55), ((-.8, .2, .2), .42, .55)], base=.09)
    for s in (1, -1): molten((s * .085, -.835, 3.572), .040, 3.0, (1.25, 1, .7))
    molten(CORE + A((0, .06, 0)), .235, 1.7, (1, .8, 1.15))
    for i in range(4):                                              # the ribs have opened round the heart
        for s in (1, -1): z = 3.10 - .20 * i; horn([(s * .40, -.36, z), (s * .44, -.66, z - .02), (s * (.26 + .02 * i), -.88, z - .06), (s * (.07 + .025 * i), -.90, z - .10)], .066 - .006 * i, rings=0, glow=.8)
    for s in (1, -1):                                               # the crown
        horn([(s * .15, -.58, 3.76), (s * .52, -.46, 3.98), (s * .92, -.38, 4.42), (s * .88, -.52, 5.02), (s * .60, -.72, 5.42)], .150, rings=18, power=.7)
        horn([(s * .10, -.62, 3.80), (s * .24, -.48, 4.12), (s * .40, -.40, 4.55), (s * .34, -.50, 4.95)], .095, rings=12); horn([(s * .20, -.50, 3.62), (s * .46, -.28, 3.60), (s * .72, -.20, 3.78), (s * .84, -.26, 4.04)], .085, rings=9)
        horn([(s * .92, -.05, 3.24), (s * 1.10, .04, 3.52), (s * 1.12, .06, 3.92)], .15, rings=6); horn([(s * 1.08, -.05, 3.10), (s * 1.38, .06, 3.28), (s * 1.52, .10, 3.58)], .11, rings=5)
    horn([(0, -.66, 3.82), (0, -.60, 4.14), (0, -.66, 4.62)], .085, rings=10)
    for s in (1, -1): banner([(s * .28, .30, 2.95), (s * .95, .80, 4.10), (s * 1.75, 1.10, 5.30), (s * 2.75, 1.10, 5.75), (s * 3.70, .85, 5.35)], .150, 4.9, (s * .02, .06, -1), 5, 3 + s, .22, .05)
    banner([(-.36, -.34, 1.98), (0, -.42, 1.93), (.36, -.34, 1.98)], 0, 1.55, (0, -.08, -1), 3, 5, .07, .0, .8); banner([(-.40, .32, 2.0), (0, .40, 1.96), (.40, .32, 2.0)], 0, 1.7, (0, .22, -1), 3, 6, .08, .0, .8)
    pipe(np.stack([.43 * np.cos(a := np.linspace(0, TAU, 90)), .02 - .33 * np.sin(a), 1.99 - .04 * np.sin(a)], 1), .045, '#c8741a', .15, 16)


def light(k=1.0):
    for q in bpy.context.scene.world.node_tree.nodes:
        if q.type == 'BACKGROUND': q.inputs[1].default_value = .30
        if q.type == 'VALTORGB':
            for e, c in zip(q.color_ramp.elements, ('#140808', '#2a1210', '#c85a30', '#5a3038', '#2a2838')): e.color = (*lin(c), 1)
    lamp((-4.5, -7, 6), (0, 0, 2.4), '#fff0ea', 1700 * k, 2.6); lamp((5, 4.5, 6), (0, 0, 2.6), '#ff7a30', 2200 * k, 2.2); lamp((-6, 4, 4), (0, 0, 2.6), '#ff5a20', 1500 * k, 2.2); lamp((4, -6, 1), (0, 0, 2), '#ffc0a0', 520 * k, 3)


def ace():
    """The king: horns like a crown, a molten heart, wings like torn banners."""
    king(); glowlamp((0, -.95, 2.75), GOLD, 40, .15); light(); shoot('fiend_ace', (-2.6, -11.5, .55), (0, 0, 2.6), 60)


# ------------------------------------------------------------------ the brute
def medium():
    """A winged brute, one arm far too big and burning."""
    B = [Ell((0, .35, 1.42), (.38, .32, .30), k=.14), Limb([(0, .38, 1.46), (.02, .12, 1.80), (.05, -.20, 2.10), (.06, -.38, 2.28)], [(.32, .26), (.36, .27), (.54, .36), (.52, .36)], k=.12, up=(0, -1, 0)), Limb([(.05, -.45, 2.38), (.0, -.75, 2.50), (-.08, -.98, 2.50)], [.32, .24, .18], k=.12)]
    B += [Limb([(.1, -.30, 2.55), (.5, -.25, 2.62), (.85, -.35, 2.45)], [.25, .32, .34], k=.14), Limb([(-.05, -.30, 2.52), (-.42, -.18, 2.50), (-.70, -.15, 2.32)], [.18, .19, .17], k=.10)]
    # the great arm: swings round towards us
    S, E, W = A((1.00, -.42, 2.34)), A((2.10, -.62, 1.98)), A((2.20, -1.10, 3.10)); B += [Ell(S, (.46, .44, .46), k=.12), limb(S, E, (.40, .44, .36, .30), k=.14), limb(S + A((.1, -.24, -.02)), E + A((-.1, -.22, .04)), (.16, .27, .12), k=.07), Ell(E, (.31, .33, .31), k=.10), limb(E, W, (.31, .45, .40, .30, .24), (.08, 0, .0), .14)]; B += hand(W, (-.22, -.28, 1), (-1, -.15, -.2), (-.3, -1, -.1), 2.35, .62, .62, .8); molten(W + A((-.10, -.38, .50)), .21, 2.0, (1.2, .5, 1.2))
    s2, e2, w2 = A((-.80, -.16, 2.22)), A((-1.22, .22, 1.74)), A((-1.42, -.36, 1.42)); B += [Ell(s2, (.22, .22, .24), k=.08), limb(s2, e2, (.18, .18, .14, .12)), limb(e2, w2, (.12, .155, .12, .085))]; B += hand(w2, (-.05, -.8, -.6), (.9, -.2, .2), (.2, .3, -1), 1.05, .5, .45)
    for hp, kn, an, to in (((.26, .33, 1.36), (.52, -.22, .86), (.58, .40, .38), (.62, -.02, 0)), ((-.26, .36, 1.36), (-.60, .20, .80), (-.62, .98, .42), (-.70, .60, 0))): hp, kn, an = A(hp), A(kn), A(an); B += [limb(hp, kn, (.29, .30, .24, .17), (0, .03, 0), .14), Ell(kn, (.145, .145, .15), k=.06), limb(kn, an, (.15, .17, .12, .10), (0, .05, 0))] + foot(an, to, 1.15); horn([kn + A((0, -.08, 0)), kn + A((0, -.24, .08)), kn + A((0, -.30, .28))], .09, rings=3)
    H = A((-.10, -1.12, 2.50)); B += [Ell(H, (.19, .24, .19), k=.08), Limb([H + (0, -.10, -.02), H + (0, -.27, -.10), H + (0, -.34, -.24)], [(.16, .12), (.12, .09), (.06, .05)], k=.05, up=(0, -1, 0)), Limb([H + (.03, -.27, .02), H + (.13, -.21, .085), H + (.20, -.05, .13)], [.035, .05, .045], k=.03), Limb([H + (-.03, -.27, .02), H + (-.13, -.21, .085), H + (-.20, -.05, .13)], [.035, .05, .045], k=.03), Ell(H + (.085, -.235, -.005), (.055, .07, .028), rot=(0, -24, 0), k=.015, cut=True), Ell(H + (-.085, -.235, -.005), (.055, .07, .028), rot=(0, 24, 0), k=.015, cut=True)]
    flesh(B, [(S, .6, .75), (E, .8, 1.0), (W, .8, 1.0), (W + A((-.15, -.3, .6)), .65, 1.0), ((.05, -.6, 2.0), .35, .5), (H + A((0, -.2, -.1)), .16, .4)], base=.09, scale=1.0)
    for s in (1, -1): molten(H + (s * .085, -.195, -.008), .036, 3.0, (1.25, 1, .7)); horn([H + (s * .13, .02, .13), H + (s * .40, .16, .30), H + (s * .56, .30, .70), H + (s * .42, .28, 1.12)], .115, rings=14); horn([H + (s * .07, .02, .17), H + (s * .14, .20, .42), H + (s * .16, .22, .74)], .07, rings=8)
    for i, (y, z, h) in enumerate(((-.42, 2.66, .55), (-.10, 2.50, .62), (.18, 2.22, .5), (.40, 1.92, .36))): horn([(.04, y, z - .06), (.04, y + .22 * h, z + .55 * h), (.04, y + .75 * h, z + .95 * h)], .13 * h + .03, rings=5)
    horn([(1.08, -.24, 2.68), (1.24, -.06, 3.08), (1.12, -.06, 3.55)], .20, rings=8); horn([(2.24, -.40, 1.80), (2.58, -.10, 1.72), (2.92, .16, 1.96)], .19, rings=6); horn([(2.45, -.62, 2.40), (2.78, -.42, 2.48), (3.0, -.36, 2.80)], .14, rings=6)
    for s, y in ((1, .0), (-1, .0)): banner([(s * .20, .05, 2.35), (s * .75, .80, 3.15), (s * 1.45, 1.35, 3.85), (s * 2.35, 1.55, 3.80), (s * 2.95, 1.45, 3.20)], .115, 2.9, (s * .16, .22, -1), 4, 7 + s, .18, .12)
    banner([(-.34, .02, 1.56), (0, -.04, 1.50), (.34, .02, 1.56)], 0, 1.0, (0, -.05, -1), 3, 9, .06, .0, .8)
    glowlamp(W + A((-.3, -1.0, .5)), GOLD, 45, .25); light(.85); shoot('fiend_medium', (-2.2, -9.2, .8), (.2, 0, 1.6), 60)


# ------------------------------------------------------------------ the hound
def small():
    """A horned imp hound, its mouth a furnace; the horns are longer than its back."""
    H = A((0, -1.52, 1.16)); B = [Limb([(0, .95, 1.10), (0, .55, 1.16), (0, .10, 1.08), (0, -.38, 1.00), (0, -.72, 1.04)], [(.20, .20), (.19, .19, .16), (.23, .22, .26), (.31, .30, .40), (.25, .26, .30)], k=.10), Limb([(0, -.66, 1.10), (0, -1.02, 1.24), (0, -1.36, 1.24)], [.26, .20, .165], k=.10), Limb([(0, 1.0, 1.14), (0, 1.45, 1.10), (0, 1.85, 1.38), (0, 1.95, 1.85), (0, 1.70, 2.22)], [.12, .085, .076, .076, .080], k=.08)]
    B += [Ell(H, (.185, .24, .17), k=.08), Limb([H + (0, -.12, .02), H + (0, -.40, .03), H + (0, -.66, -.01)], [(.145, .10, .07), (.11, .085, .05), (.075, .065, .04)], k=.05), Limb([H + (0, .05, -.13), H + (0, -.22, -.29), H + (0, -.46, -.45)], [(.125, .05), (.095, .042), (.055, .036)], k=.05)]
    B += two(Limb([H + (.03, -.34, .11), H + (.12, -.22, .14), H + (.17, -.02, .14)], [.03, .045, .045], k=.03), Ell((.24, -.42, 1.02), (.17, .28, .30), k=.09), Ell((.17, .72, 1.08), (.15, .27, .25), k=.09)) + two(Ell(H + (.125, -.215, .065), (.035, .065, .024), rot=(-14, 0, 0), k=.012, cut=True))
    for i in range(4): B += two(Limb([(.10, -.14 + .17 * i, .80 + .035 * i), (.30, -.18 + .17 * i, .98), (.26, -.10 + .17 * i, 1.20)], [.018, .026, .012], k=.02, cut=True))
    for sh, el, wr, to, z in (((.27, -.46, .98), (.40, -.22, .62), (.44, -.66, .28), (.46, -.98, 0), 1), ((-.27, -.46, .98), (-.46, -.10, .66), (-.50, -.30, .28), (-.52, -.60, 0), 1), ((.20, .80, 1.06), (.36, .42, .66), (.38, .98, .40), (.40, .72, 0), 1), ((-.20, .80, 1.06), (-.38, .62, .62), (-.42, 1.26, .40), (-.44, 1.00, 0), 1)): sh, el, wr = A(sh), A(el), A(wr); B += [limb(sh, el, (.17, .16, .11), k=.10), limb(el, wr, (.10, .10, .07, .062), k=.07)] + foot(wr, to, .72, .5)
    flesh(B, [((0, -.45, .90), .42, .95), (H + (0, -.25, -.22), .20, .8), ((0, .15, .95), .30, .6), ((0, 1.75, 2.1), .40, .8), ((.45, -.85, .05), .24, .6), ((-.5, -.5, .05), .24, .6)], h=.022, scale=1.35, base=.09)
    P = np.stack([0 * (u := np.linspace(0, 1, 40)), H[1] + .10 - .42 * u, H[2] - .055 - .13 * u], 1); pipe(P, .085 * (1 - .45 * u), ramp(u, (0, HOT), (.6, GOLD), (1, RED)), 2.2, 24, sec=lambda a: 1 + 0 * a)
    for s in (1, -1):
        molten(H + (s * .135, -.205, .062), .026, 3.0, (.8, 1.5, .7))
        for i in range(5): y = -.62 + .10 * i; L = (.16, .10, .13, .09, .08)[i]; horn([H + (s * (.045 + .014 * i), y, -.02), H + (s * (.05 + .014 * i), y - .005, -.02 - L * .6), H + (s * (.045 + .014 * i), y + .03, -.02 - L)], .021, rings=0, n=24, glow=.3); y2 = -.45 + .09 * i; horn([H + (s * (.035 + .012 * i), y2, -.43 + .068 * i), H + (s * (.038 + .012 * i), y2 - .02, -.36 + .068 * i), H + (s * (.034 + .012 * i), y2 - .005, -.31 + .068 * i)], .017, rings=0, n=24, glow=.3)
        horn([H + (s * .11, .02, .12), H + (s * .30, .16, .38), H + (s * .48, .62, .66), H + (s * .56, 1.25, .72), H + (s * .50, 1.80, 1.02)], .125, rings=22, power=.7, tip=.07); horn([H + (s * .15, .10, .02), H + (s * .30, .30, .06), H + (s * .40, .58, .22)], .065, rings=8)
    for i in range(7): y = -.95 + .27 * i; z = float(np.interp(y, [-1, -.6, 0, .5, 1], [1.40, 1.30, 1.28, 1.33, 1.28])); h = .30 + .10 * math.sin(i * .9); horn([(0, y, z - .05), (0, y + .10, z + h * .6), (0, y + .30, z + h)], .060, rings=4, n=50)
    horn([(0, 1.80, 2.04), (0, 1.58, 2.38), (0, 1.16, 2.52), (0, .74, 2.36)], .072, rings=0, flat=.6, tip=.25, power=.55); glowlamp(H + (0, -.62, -.22), GOLD, 7, .06)
    light(.45); shoot('fiend_small', (-5.2, -6.6, .75), (0, 0, 1.2), 60)


# ------------------------------------------------------------------ the entrance
def throne(x, crack=0.0, open_=0.0, seed=1):
    """A tall seat of black stone; crack: how far the fire inside has come through, open_: how far its halves have moved apart."""
    B = []
    for s in (1, -1):
        dx = x + s * (open_ - .06)
        B += [Limb([(dx + s * .45, .55, 0), (dx + s * .48, .60, 1.8), (dx + s * .40, .66, 3.1), (dx + s * .12, .70, 4.1)], [(.58, .32), (.56, .30), (.46, .26), (.16, .12)], k=.10, up=(0, -1, 0)), Limb([(dx + s * .80, .4, .10), (dx + s * .85, -.35, .95), (dx + s * .80, -.80, 1.05)], [(.22, .30), (.20, .20), (.17, .17)], k=.12), Limb([(dx + s * .82, -.62, 0), (dx + s * .82, -.66, 1.0)], [.22, .16], k=.10), Ell((dx + s * .40, -.05, .62), (.55, .62, .22), k=.10)]
    flesh(B, [((x, .1, 2.2), 1.9, crack), ((x, -.3, .8), 1.3, crack)], h=.05, scale=.8, base=.04)
    for s in (1, -1):
        dx = x + s * (open_ - .06)
        for i, (px, pz, qx, qz) in enumerate(((.62, 2.9, 1.15, 4.1), (.40, 3.4, .62, 4.9), (.85, 2.2, 1.45, 3.1))): horn([(dx + s * px, .66, pz), (dx + s * (px + .28), .74, pz + .35), (dx + s * qx, .68, qz)], .17 - .02 * i, rings=9, glow=1.4 * crack, tip=.08)


def entrance():
    """Closed: the empty throne. Opening: it cracks and an arm comes out first. There: the king has stood up."""
    from PIL import Image
    X, sc = (-7.7, -2.1, 5.9), bpy.context.scene; throne(X[0], .20, 0, 1); throne(X[1], .34, .42, 2)
    c = X[1]; S, E, W = A((c + .10, .15, 1.75)), A((c + 1.05, -.95, 2.15)), A((c + 1.10, -1.45, 3.20)); B = [limb(S, E, (.36, .40, .35, .28), k=.12), Ell(E, (.29, .29, .29), k=.08), limb(E, W, (.28, .38, .33, .24, .20), k=.12)] + hand(W, (-.30, -.28, 1), (-1, -.15, -.2), (-.3, -1, -.1), 2.1, .62, .62, .8); flesh(B, [(W, .9, 1.0), (E, .8, .9), (S, .8, 1.0)], base=.12); horn([E + A((.12, .10, -.05)), E + A((.44, .30, -.08)), E + A((.72, .45, .16))], .16, rings=5); molten(W + A((-.12, -.33, .44)), .19, 2.0, (1.2, .5, 1.2))
    a, b = np.linspace(-1, 1, 60)[:, None], np.linspace(0, 1, 160)[None]; q = np.abs(a) + .25 * wave(a * 4, b * 12, 6); skin(np.stack([c + .75 * a + 0 * b, .62 + 0 * a * b, -.05 + 4.0 * b + 0 * a], -1), ramp(np.clip(q + .55 * b ** 2, 0, 1), (0, HOT), (.25, GOLD), (.6, RED), (1, BLOOD)), 1.7 * (1 - .75 * smooth(q + .5 * b ** 2, .1, 1.0)))      # the fire behind the split
    glowlamp((c, -.7, 2.0), GOLD, 120, .5); glowlamp(W + A((-.3, -1.1, .4)), GOLD, 50, .3)
    g = np.random.RandomState(4); z = np.linspace(.95, 3.7, 15); w = np.sin(np.linspace(.15, math.pi, 15)); pipe(np.stack([X[0] + g.uniform(-.10, .10, 15), np.full(15, .24), z], 1), .035 * w + .004, HOT, 1.8, 8); glowlamp((X[0], -.4, 2.3), RED, 14, .2)
    old = set(sc.objects); king(); new = [o for o in sc.objects if o not in old]
    for o in new: o.matrix_world = Matrix.Translation((X[2], -.6, 0)) @ Matrix.Scale(.96, 4) @ Matrix.Rotation(math.radians(-10), 4, 'Z') @ o.matrix_world
    glowlamp((X[2], -1.6, 2.75), GOLD, 60, .2)
    g = np.linspace(-1, 1, 200); u, v = np.meshgrid(g * 30, g * 26 - 2, indexing='ij'); P = np.stack([u, v, .03 * wave(u * 1.6, v * 1.6, 5) - .03], -1); me = skin(P, '#140c0e'); me.data.materials.clear(); me.data.materials.append(plain()); mt = me.data.materials[0]
    for x, p in zip(X, (380, 800, 1500)): lamp((x, 6.5, 4.6), (x, 0, 2.2), '#ff6a28', p, 2.4)
    lamp((-10, -11, 8), (-2, 0, 2), '#ffe4d8', 2600, 4); lamp((9, -11, 7), (6, 0, 2.4), '#ffd8c4', 1700, 3)
    for q in sc.world.node_tree.nodes:
        if q.type == 'BACKGROUND': q.inputs[1].default_value = .10
        if q.type == 'VALTORGB':
            for e, cc in zip(q.color_ramp.elements, ('#140808', '#2a1210', '#7a3018', '#3a1a1c', '#141218')): e.color = (*lin(cc), 1)
    cam = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cam); sc.collection.objects.link(o); o.location = (0, -30, 1.5); o.rotation_euler = (Vector((0, 0, 2.65)) - o.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens, cam.clip_end = 54, 300; sc.camera = o
    k = float(OPT['w']) / 900; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(OPT['spp']); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.film_transparent = False; sc.render.resolution_x, sc.render.resolution_y = int(1600 * k), int(640 * k); sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Very High Contrast'; sc.view_settings.exposure = .35
    f = os.path.join(OPT['out'], 'e.png'); sc.render.filepath = f; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); Image.open(f).convert('RGB').save(os.path.join(OPT['out'], 'fiend_entrance.webp'), quality=92, method=6); os.remove(f)


if __name__ == '__main__':
    OPT.update(a.split('=', 1) for a in sys.argv[1:] if '=' in a); os.makedirs(OPT['out'], exist_ok=True)
    for k in [a for a in sys.argv[1:] if '=' not in a] or ['small', 'medium', 'ace', 'entrance']: shells.studio(); globals()[k]()
