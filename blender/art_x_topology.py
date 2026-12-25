"""Card pictures of the deck Topology with its present dragons (Renewal in ART.md), and the shared Vault of Ages.
  /opt/blender-venv/bin/python blender/art.py field_topology [...] [draft=1 out=build/art]
Dark and calm: one dragon, one light in mint, the white hall only as a pale violet place behind."""
import math

import art_next  # noqa: F401  (loaded first, so that the pictures below win)
import art_spells  # noqa: F401
from art import *
from art_again import cast
from art_fields import bare, shape, stand
from art_next import badge, halve, loop, netted, own, scene, turned_out
from art_signs import card_back, curve
from art_ways import frame

V3 = Vector
CALM = dict(finish=.8, vignette=.42, contrast=1.06, bloom=.34)


@art
def field_topology():
    """Hallowed Ground: small Catenyx coils up in the hall; behind it, as large as the sky, the hall's own light is knotted into Nodurath."""
    scene('topology', sky=.34, dark=.42); GRADE.update(CALM)
    camera((-.4, -8.6, 1.0), (.35, 0, 3.9), lens=27, focus=(-1.0, -4.2, 1.6), f=9)
    h = cast('catenyx', 'idle', .6, face=26, size=.84, glow=1.4); stand(h, .35, -4.3, .30)
    b = cast('nodurath', 'attack', .80, face=-14, size=4.4, tilt=(48, 0)); shape(b, '#5a3fd0', '#f1ebff', eyes='#7dffd8', eye_power=5, p=1.5, power=.95, alpha=.9); stand(b, 1.7, 16, 3.5)
    halo((2.5, 24, 8.5), 13, '#8f78f0', .5, 1.8)
    lamp('AREA', (-4.5, -7.5, 4.6), '#fff4ee', 5.5, to=(.3, -4.2, 1.8), size=1.8); lamp('AREA', (2.2, -2.2, 3.8), '#7dffd8', 5, to=(-.6, -4.2, 1.8), size=1); lamp('SPOT', (-3.5, 1, 6), '#c8b4ff', 26, to=(-.8, -4.2, 1.8), size=.4, angle=45)
    frame(.05)


@art
def way_topology():
    """Unbroken Line: two of them side by side, and one line of light is threaded through both knots and through the crest between them."""
    scene('topology', sky=.26, dark=.34, at=(4, 6, -1.4)); GRADE.update(CALM); camera((-.5, -6.2, 1.55), (.1, 0, 2.0), lens=36, focus=(0, -.4, 1.9), f=6)
    badge('topology', (.10, -1.0, 1.30), .80, face=-6, tilt=-4, spin=0, glow=.14)
    for s, x, y, z, t, f, k in (('trefyrn', -1.22, .75, 1.72, .10, 30, .66), ('trefyrn', 1.42, 1.15, 1.80, .45, 22, .70)):
        stand(cast(s, 'idle', t, face=f, size=k, glow=1.2), x, y, z)
    p = curve([(-4.6, 1.6, 2.2), (-1.9, .95, 2.75), (-1.05, .35, 2.45), (-.45, -.75, 1.55), (.1, -1.16, 1.30), (.70, -.6, 1.60), (1.25, .60, 2.55), (2.1, 1.35, 3.0), (4.8, 2.4, 2.7)], 90)
    for r, cc, pw, al in ((.045, '#eafffa', 5, 1), (.11, '#3dffc0', 3, .7), (.24, '#24d0a8', 1.5, .28)): bare(tube(p, r, shine(cc, pw, al), 14))
    lamp('AREA', (-3.6, -5, 4.8), '#fff4ee', 4.2, to=(0, 0, 2.2), size=1.8); lamp('SPOT', (3.6, 5, 6.5), '#b8a0ff', 40, to=(.2, .6, 2.2), size=.4, angle=50); lamp('SPOT', (-4, 4.6, 6), '#b8a0ff', 30, to=(-.8, .4, 2.2), size=.4, angle=50)
    [lamp('POINT', q, '#5dffd0', .7, size=.3) for q in ((-1.6, -1.2, 1.5), (1.7, -.6, 1.7))]
    frame(.10)


VICTIM = ('ashkarion', 'attack', .5, 28)


@art
def sign_topology():
    """Inside Out: the one-sided band sinks over the rival's crimson dragon knight; what it has passed is turned inside out, light is dark. Trefyrn looks on from above."""
    # The two halves are never exactly alike in size: rays would skip the one behind the other.
    scene('topology', sky=.26, dark=.32, at=(-3, 8, -1.2)); GRADE.update(CALM); camera((.5, -5.2, 1.10), (.12, 0, 1.95), lens=36, focus=(0, -.2, 1.9), f=6, roll=4)
    s, c, t, f = VICTIM; at, n = V3((-.40, 0, 1.45)), Euler((math.radians(18), 0, math.radians(-42))).to_matrix() @ V3((0, 0, 1))
    a, b = (cast(s, c, t, face=f, size=k, glow=.5, dark=1.0) for k in (.84, .849)); own(a); own(b); [stand(q, -.45, .0, -.45) for q in (a, b)]; halve(a, at, -n, '#7dffd8', 1.6); turned_out(b); halve(b, at, n, '#d8fff2', .6)
    loop(at, 1.45, .17, .05, face=-42, tilt=18, mat=netted('#7dffd8', '#eafffa', .5, glow='#3dffc0', power=1.5)); lamp('POINT', at + V3((0, -1.2, .1)), '#7dffd8', .35, size=.4)
    h = cast('trefyrn', 'idle', .1, face=-24, size=.80, glow=1.4); stand(h, 1.80, 3.4, 2.95)
    lamp('AREA', (-3.5, -4.5, 4.0), '#fff0e4', 3.2, to=(-.1, 0, 1.0), size=1.6); lamp('SPOT', (3.2, 5.2, 6.5), '#b8a0ff', 40, to=(.6, 1, 2.6), size=.4, angle=55); lamp('SPOT', (-3.8, 4.4, 6), '#b8a0ff', 9, to=(-.3, 0, 2), size=.4, angle=50); lamp('AREA', (3.4, -2.6, 4.2), '#e8dcff', 4, to=(1.6, 2.4, 3.4), size=1.4)
    frame(.08)


@art
def draw():
    """Vault of Ages: the round vault in the floor stands open, and out of its light two cards rise, one beside the other. Nothing else."""
    stage(None); backdrop('#0a0a18', '#1d1838', '#141130'); GRADE.update(bloom=.42, vignette=.4)
    camera((0, -5.6, 1.75), (0, 0, 1.75), lens=36, focus=(0, -.2, 1.9), f=7)
    stone, gold = solid('#2a2740', .7), solid('#d9a748', .24, 1)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.02)); bpy.context.object.data.materials.append(stone); age(stone, next(q for q in stone.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), 1.2)
    at = V3((0, .2, 0))
    for r, w, m in ((1.72, .13, gold), (2.02, .05, gold), (1.42, .04, gold)): tube([at + V3((r * math.cos(a), r * math.sin(a), .03)) for a in np.linspace(0, TAU, 140)], w, m, 16)
    for k in range(24):
        a = TAU * k / 24; e = V3((math.cos(a), math.sin(a), 0)); tube([at + e * 1.80 + V3((0, 0, .06)), at + e * 1.98 + V3((0, 0, .06))], .035, gold, 8)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.40, depth=.02, location=at + V3((0, 0, .03))); bpy.context.object.data.materials.append(shine('#ffd58a', 7))
    for s in (-1, 1): card_back(V3((s * .80, -.35 - .12 * s, 2.12 + .10 * s)), 2.15, (84, s * 13, s * -10))
    halo((0, 1.1, 1.2), 3.4, '#ffb84d', 1.3, 2.2)
    sweep([(0, .7, .1), (0, .8, 1.8), (0, .9, 4.2)], [2.3, 2.0, 1.2], '#ffc060', 2.6, '#fff2cc', seed=2, alpha=.8)
    lamp('POINT', (0, .1, .35), '#ffc870', 9, size=.6); lamp('AREA', (-3.4, -5, 3.6), '#dfe4ff', 6.5, to=(0, 0, 2), size=2); lamp('AREA', (3.4, -5, 3.0), '#ffe6c0', 4.5, to=(0, 0, 2), size=2)
    [lamp('SPOT', (s * 2.6, 3.2, 4.4), '#ffcf80', 24, to=(s * .7, -.2, 2.1), size=.3, angle=45) for s in (-1, 1)]
    sparks(26, (-1.2, -.3, .4), (1.2, .8, 3.8), '#ffd890', .010, 8, 3, (0, 0, 1), .12, 3, near=2)
    frame(.05)
