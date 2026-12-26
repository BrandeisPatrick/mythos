"""Sports: the pictures of the deck with its one team of eight (blender/decks/team.py). Orange, white and black only: a dark hall, warm white light, one idea in each picture.
They take the place of the pictures of the same name in art_renewed.py."""
import math

import bpy
from mathutils import Matrix, Vector

import art_renewed  # noqa: F401  (loaded first, so that the pictures below win)
from art import *
from art_spells import hold
from art_trooper import place
from art_ways import dye, frame
from art_x_hero import cast

WHITE, WARM, ORANGE = '#fff4e6', '#ffd2a0', '#f2560e'


def hall(sky=.5, low='#2a1206', high='#080607', mid='#140b08', **kw):
    """The ground of the deck under a black sky with an orange edge."""
    place('sports', sky=sky, keep=('floor', 'land'), **kw)
    backdrop(low, high, mid)
    GRADE.update(vignette=.3, bloom=.26, shadow='#1c1210', light='#fff4ee', tint='#fff0ea')


def put(h, bone, M):
    """Gives a bone (after hold()) this matrix in the world."""
    h['rig'].pose.bones[bone].matrix = h['rig'].matrix_world.inverted() @ M
    bpy.context.view_layer.update()


def turn_to(h, bone, a, b):
    """Turns a bone about its own root so that direction a becomes b."""
    M = h['rig'].matrix_world @ h['rig'].pose.bones[bone].matrix
    p, R = Matrix.Translation(M.translation), Vector(a).rotation_difference(Vector(b)).to_matrix().to_4x4()
    put(h, bone, p @ R @ p.inverted() @ M)


def reach(h, side, wrist, pole, carry=(), up=None):
    """The arm (side 'L' or 'R') brings its wrist to a point of the world, the elbow towards pole; what he carries comes along.
    up: a direction that shall stand upright in the end (the hand turns for it)."""
    W = h['rig'].matrix_world
    B = h['rig'].pose.bones
    at = lambda n: (W @ B[n + '.' + side].matrix).translation
    H0 = W @ B['hand.' + side].matrix
    M0 = {c: W @ B[c].matrix for c in carry}
    S, E, H, T = at('upper'), at('fore'), at('hand'), Vector(wrist)
    a, b, d = (E - S).length, (H - E).length, T - S
    D = min(d.length, (a + b) * .995)
    u = d.normalized()
    x = (a * a + D * D - b * b) / (2 * D)
    q = Vector(pole); q = (q - u * q.dot(u)).normalized()
    K = S + u * x + q * math.sqrt(max(a * a - x * x, 0))
    turn_to(h, 'upper.' + side, E - S, K - S)
    turn_to(h, 'fore.' + side, at('hand') - at('fore'), S + u * D - at('fore'))
    if up is not None:
        turn_to(h, 'hand.' + side, (W @ B['hand.' + side].matrix @ H0.inverted()).to_3x3() @ up, (0, 0, 1))
    H1 = W @ B['hand.' + side].matrix
    for c in carry:
        put(h, c, H1 @ H0.inverted() @ M0[c])
    return h


def fingers(h, side):
    """The direction from the wrist to the fingertips."""
    dg, n = bpy.context.evaluated_depsgraph_get(), 'hand.' + side
    w, P = spot_of(h, n), []
    for o in h['body']:
        if n in o.vertex_groups:
            g, e = o.vertex_groups[n].index, o.evaluated_get(dg)
            P += [e.matrix_world @ e.data.vertices[v.index].co for v in o.data.vertices if any(k.group == g and k.weight > .9 for k in v.groups)]
    return (max(P, key=lambda q: (q - w).length) - w).normalized()


def ring(at, r, w, color, power, tall=1.0, n=72, a0=0., a1=math.tau):
    """A smooth tube bent into an arc that faces the viewer."""
    return tube([(at[0] + r * math.cos(t), at[1], at[2] + r * tall * math.sin(t)) for t in (a0 + (a1 - a0) * i / n for i in range(n + 1))], w, shine(color, power), 12)


def star(at, r, power=5, color='#fff6e8', turn=0.):
    """The eight-rayed sign of the team, as light; faces the viewer."""
    P = [(0, 0)]
    for i in range(16):
        q, t = r * (1 if i % 4 == 0 else .62 if i % 4 == 2 else .17), math.tau * i / 16 + turn
        P.append((q * math.sin(t), q * math.cos(t)))
    o = mesh([(at[0] + x, at[1], at[2] + z) for x, z in P], [(0, i + 1, (i + 1) % 16 + 1) for i in range(16)], shine(color, power), False)
    o.visible_shadow = False
    return o


@art
def way_sports():
    """Fresh Legs: at the white line two of the team clap hands; the batter goes off, the sprinter comes on."""
    hall(sky=.35, dark=.22, at=(6, 6, 0))
    a = hold(cast('longshot', 'idle', .467, at=(-.72, 0, 0), face=48, size=.98, glow=.4, wear=0))
    b = hold(cast('quickstep', 'attack', .56, at=(.98, 0, 0), face=-58, size=1.03, glow=.4, wear=0))
    camera((-.05, -6.0, 1.15), (-.05, 0, 1.45), lens=38, focus=(0, 0, 1.4), f=9); frame(.09)
    b['root'].location += Vector((.84 - spot_of(b, 'hips').x, -spot_of(b, 'hips').y, 0)); bpy.context.view_layer.update()
    C = Vector((.05, .0, 2.33))
    for h, k, q in ((a, 'L', -1), (b, 'R', 1)):                                      # wrists apart, fingertips together
        reach(h, k, C + Vector((q * .10, 0, -.15)), (-q * .2, .4, -1), up=fingers(h, k))
        turn_to(h, 'hand.' + k, (0, 0, 1), (-q * .28, 0, 1))
    mesh([(-.07, -9, .012), (.09, -9, .012), (.09, 9, .012), (-.07, 9, .012)], [(0, 1, 2, 3)], solid('#fff4e6', .5, 0, '#fff0dc', .15), False)
    ring((.05, 5.5, 1.75), 2.35, .11, ORANGE, .95)
    halo((.05, 7, 1.9), 5.0, '#f2560e', .30, 1.4)
    star(C + Vector((0, .22, .05)), .52, 1.7); halo(C + Vector((0, .3, .05)), .75, '#ff8a3a', .5, 2)
    lamp('POINT', C + Vector((0, -.5, .2)), WARM, 1.6, size=.3)
    lamp('AREA', (-3.4, -4.2, 4.0), WHITE, 2.4, to=(-.6, 0, 1.3), size=2.4)
    lamp('AREA', (3.4, -4.2, 3.6), WHITE, 2.4, to=(.8, 0, 1.2), size=2.4)
    lamp('AREA', (0, 4.0, 4.4), '#ff8a40', 6, to=(0, 0, 1.6), size=2.5)


@art
def sign_sports():
    """Call the Champion: out of the tunnel, all light, the captain steps onto the pitch and lifts the cup."""
    hall(sky=.35, dark=.22, at=(0, 7, 0))
    x0, W_, H_ = .05, 1.72, 1.55
    arch = lambda k: [(x0 + (W_ + k) * math.cos(t), 0, H_ + (W_ + k) * math.sin(t)) for t in (math.pi * i / 40 for i in range(41))]
    door = lambda k: [(x0 + W_ + k, 0, -.1)] + arch(k) + [(x0 - W_ - k, 0, -.1)]
    V = [(x, 3.4, z) for x, _, z in door(0)]
    mesh(V, [list(range(len(V)))], shine('#ffd9ae', .75), False)
    for k, w, c, p in ((.16, .13, ORANGE, .85), (.42, .05, '#fff0dc', 1.1)):
        tube([(x, 3.2, z) for x, _, z in door(k)], w, shine(c, p), 12)
    h = hold(cast('overtime', 'summon', 33 / 30, at=(0, 0, 0), face=-14, size=.88, glow=.8, wear=0))
    for m in {q.material for o in h['body'] for q in o.material_slots if q.material and q.material.name.startswith('metal')}: dye(m, '#ffc2a4')
    p = spot_of(h, 'hips'); h['root'].location += Vector((.12 - p.x, -p.y, 0)); bpy.context.view_layer.update()
    S, U = spot_of(h, 'upper.R'), (spot_of(h, 'star') - spot_of(h, 'cup')).normalized()
    reach(h, 'R', S + Vector((-.30, -.10, .60)), (-1, .1, -.2), carry=('cup', 'star'), up=U)
    camera((-.15, -5.6, .85), (.0, 0, 1.62), lens=36, focus=(0, 0, 1.6), f=9); frame(.09)
    mesh([(x0 - W_, 3.4, .012), (x0 + W_, 3.4, .012), (x0 + W_ * 2.3, -4, .012), (x0 - W_ * 2.3, -4, .012)], [(0, 1, 2, 3)], shine('#ff9a50', .7, .22), False)
    lamp('AREA', (x0, 3.0, 2.4), '#ff7a3a', 5, to=(0, -1, .8), size=3)
    lamp('AREA', (-3.0, -4.4, 3.8), WHITE, 5.0, to=(0, 0, 1.5), size=2.2)
    lamp('AREA', (3.4, -3.6, 2.6), WHITE, 2.4, to=(.2, 0, 1.3), size=2)


@art
def field_sports():
    """Hallowed Ground: the arena at night, four masts throw their light on one spot; there stands the striker, her foot on the ball."""
    hall(sky=.35, dark=.25, at=(0, 6, 0))
    camera((0, -5.4, .95), (0, 0, 1.95), lens=30, focus=(0, 0, 1.2), f=12); frame(.05)
    # the stands: a bowl of smooth steps, each with a lit edge
    N_ = 64
    for i in range(6):
        r, z, c = 5.0 + .85 * i, .55 + .85 * i, '#e0560e'
        A_ = [math.pi * (.02 + .96 * j / N_) for j in range(N_ + 1)]
        for r0, z0, r1, z1, m in ((r, z - 1.05, r, z, solid(c, .6, 0, c, .16 + .02 * i)), (r, z, r + .85, z, solid('#0c0807', .8))):
            V = [(q * math.cos(t), q * 2.2 * math.sin(t), k) for q, k in ((r0, z0), (r1, z1)) for t in A_]
            mesh(V, [(j, j + 1, N_ + 2 + j, N_ + 1 + j) for j in range(N_)], m)
        tube([(r * math.cos(t), r * 2.2 * math.sin(t), z) for t in A_], .045, shine('#fff0e0' if i == 5 else '#ff7a2e', .8 if i == 5 else .20), 8)
    for x, y, z in ((-5.0, 11.5, 10.6), (-1.9, 13.5, 11.9), (1.9, 13.5, 11.9), (5.0, 11.5, 10.6)):
        tube([(x, y + .3, 0), (x, y + .3, z - .8)], .13, solid('#1a1412', .5), 12)
        d = (Vector((0, 0, 1)) - Vector((x, y, z))).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); u = s.cross(d)
        P = lambda a, b, k=0.: Vector((x, y, z)) + s * a + u * b + d * k
        mesh([P(-1.0, -.62), P(1.0, -.62), P(1.0, .62), P(-1.0, .62)], [(0, 1, 2, 3)], solid('#0c0908', .5), False)
        for a in (-.62, 0, .62):
            for b in (-.3, .3):
                c = P(a, b, .06)
                mesh([c + s * .24 * math.cos(t) + u * .24 * math.sin(t) for t in (math.tau * i / 24 for i in range(24))], [list(range(24))], shine('#fff4e4', 3.5), False)
        a0, a1 = P(0, 0, .3), Vector((0, 1.2, .0))
        n = (a1 - a0).cross(Vector((0, 1, 0))).normalized()
        o = mesh([a0 - n * .7, a0 + n * .7, a1 + n * 1.5, a1 - n * 1.5], [(0, 1, 2, 3)], shine('#ffc48a', .6, .12), False); o.visible_shadow = False
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1.95, fill_type='NGON', location=(0, .2, .012)); bpy.context.object.data.materials.append(shine('#ff9a50', .6, .35))
    V = [(r * math.cos(t), .2 + r * math.sin(t), .02) for r in (1.92, 2.05) for t in (math.tau * i / 96 for i in range(96))]
    mesh(V, [(i, (i + 1) % 96, 96 + (i + 1) % 96, 96 + i) for i in range(96)], shine('#fff4e6', .9), False)
    cast('kickstar', 'idle', 0, at=(0, 0, 0), face=-14, size=1.34, glow=.9, wear=0)
    lamp('SPOT', (-4, 6, 9), WARM, 13, to=(0, 0, 1), size=1, angle=30)
    lamp('SPOT', (4, 6, 9), WARM, 13, to=(0, 0, 1), size=1, angle=30)
    lamp('AREA', (-2.6, -4.6, 4.2), WHITE, 3.6, to=(0, 0, 1.2), size=2.2)
    lamp('AREA', (3.0, -4.2, 3.0), WHITE, 2.0, to=(0, 0, 1.2), size=2)
