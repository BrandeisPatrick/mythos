"""Card pictures of the deck Topology with the dragons of the ladder (decks/line.py), and the shared Vault of Ages.
  /opt/blender-venv/bin/python blender/art.py field_topology [...] [draft=1 out=build/art]
Dark and calm: seen from above like the table, so that every loop can be counted; one light in mint, one idea in each."""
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


def lit(at, k=1.0):
    """One soft key, a violet edge from behind, a breath of mint: the same light for all three, so that the loops stand out by their own shadow."""
    x, y, z = at
    lamp('AREA', (x - 3.2 * k, y - 4.2 * k, z + 5.2 * k), '#fff4ee', 4.6 * k * k, to=at, size=1.5 * k)
    for s, c, p in ((1, '#a78cff', 26), (-1, '#8f7cff', 18)): lamp('SPOT', (x + s * 4.2 * k, y + 4.4 * k, z + 3.8 * k), c, p * k * k, to=at, size=.5, angle=60)


@art
def field_topology():
    """Hallowed Ground: the hall itself, and in its middle Nodurath rests, the greatest knot, round the light that belongs to the place."""
    scene('topology', sky=.40, dark=.50); GRADE.update(CALM); camera((0, -10.6, 7.0), (0, 0, 1.75), lens=36, focus=(0, -.6, 1.6), f=9)
    h = cast('nodurath', 'idle', 0, face=0, size=1.0, glow=1.3); stand(h, 0, 0, 0)
    halo((0, 3.4, 2.2), 5.2, '#8f78f0', .45, 1.8); lit((0, 0, 1.4), 1.35); lamp('POINT', (0, -.2, 1.3), '#5dffd0', 1.6, size=.4)
    frame(.03, zoom=1.16)


@art
def way_topology():
    """Unbroken Line: one is untied. The two rings of Catenyx slide out of each other, the line opens, and where they were joined there is light."""
    scene('topology', sky=.24, dark=.30); GRADE.update(CALM); camera((0, -6.6, 5.6), (0, 0, .95), lens=36, focus=(0, -.3, 1.0), f=8)
    h = cast('catenyx', 'untie', 1.04, face=0, size=1.25, glow=1.4); stand(h, 0, 0, 0)
    halo((.05, .9, 1.0), 1.1, '#3dffc0', .7, 2.2); lit((0, 0, 1.0)); lamp('POINT', (0, -.3, 1.2), '#5dffd0', .8, size=.25)
    frame(.06, zoom=1.32)


@art
def sign_topology():
    """Loose Ends: two dragons with one loop each, side by side, close enough to be tied."""
    scene('topology', sky=.24, dark=.30); GRADE.update(CALM); camera((0, -6.6, 5.6), (0, 0, .95), lens=36, focus=(0, -.3, 1.0), f=8)
    for s, x, y in (('torulon', -1.16, .25), ('strophane', 1.16, -.15)): stand(cast(s, 'idle', 0, face=0, size=.92, tilt=(12, 0), glow=1.4), x, y, .25)
    lit((0, 0, 1.2))
    frame(.10, zoom=1.36)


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
