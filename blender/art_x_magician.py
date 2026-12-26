"""The pictures of Magician with the monsters the deck has now, and the shared picture `mirror`. Read after the other art files, so it takes the place of the
scenes of the same names there.      /opt/blender-venv/bin/python blender/art.py mirror [draft=1 out=build/art]"""
import math

import art_signs
from art import *
from art import GRADE, TAU
from art_again import cast
from art_fields import bare, stand, trim
from art_next import BRIGHT, scene
from art_signs import smoke
from art_ways import coin, frame

V3 = Vector


def sigils(P, R, power, color='#c08cff', turn=14):
    """The runes of the deck as heavy stones that face us; each one larger and brighter than the last."""
    c = bpy.context.scene.camera.location
    for k, (p, r) in enumerate(zip(P, R)):
        art_signs.rune(p, r, c, k + 1, color, math.radians(turn * k), power[0] + (power[1] - power[0]) * k / max(len(P) - 1, 1))


def crack(at, reach, color, power=5, seed=2, arms=7, width=.05):
    """Broad uneven cracks of light that run out from a place on the floor."""
    g = np.random.RandomState(seed); m = shine(color, power)
    for i in range(arms):
        a = TAU * (i + g.uniform(-.25, .25)) / arms; p = V3(at); V, w = [], width * g.uniform(.7, 1.3); n = 7
        for k in range(n + 1):
            q = V3((math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0)) * w * (1 - k / n) ** .8
            V += [p + q, p - q]; a += g.uniform(-.45, .45); p = p + V3((math.cos(a), math.sin(a), 0)) * reach / n * g.uniform(.7, 1.3)
        bare(mesh(V, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)], m, False, 'crack'))


@art
def sign_magician():
    """Falling Constellation: the rival loses life for every rune. The great grimoire has opened over him, the runes fall out of it in one line, and the last and largest breaks on his shield."""
    scene('magician', sky=.95, dark=.72, at=(-3, 6, 0)); GRADE.update(BRIGHT); camera((.5, -6.4, .8), (.12, 0, 2.02), lens=39, focus=(.5, -.2, 1.7), f=9, roll=-4); trim(lambda x, y, z: not (z > 1.0 and y > 9 and abs(x + 3) < 12))
    b = cast('arcanthe', 'attack', 1.0, face=34, size=.84, glow=1.5, tilt=(8, 20)); stand(b, -.90, 1.5, 1.97)
    v = cast('murarin', 'defend', .8, face=-50, size=1.22, glow=.2); stand(v, 1.32, .55, -.05)
    S = [V3(q) for q in ((-.92, -.2, 3.02), (-.62, -.4, 2.62), (-.24, -.6, 2.12), (.26, -.85, 1.48))]
    sigils(S, (.17, .24, .33, .47), (3.0, 7.0))
    sweep([(-1.3, .3, 3.4), (-.7, -.2, 2.75), (-.2, -.4, 2.1), (.6, -.6, 1.2)], [.10, .5, .8, .5], '#9a5cff', 2.2, seed=3, alpha=.5)
    halo(S[-1] + V3((.34, .25, -.05)), 1.1, '#d8b0ff', 1.5, 2.2); crack((.45, -.7, .03), 1.6, '#b070ff', 3.0, 4, 5, .085); lamp('POINT', S[-1] + V3((.35, .1, .1)), '#c8a0ff', 3.4, size=.3); rocks(18, S[-1], 1.3, .09, mat=solid('#8a6ad0', .5), seed=5, lo=.05, away=(.4, -.5, .4))
    lamp('SPOT', (-3.5, -6, 7), '#fff0dc', 26, to=(-.6, .4, 2.6), size=.4, angle=46); lamp('AREA', (4, 4, 5), '#a070ff', 14, to=(1.2, .6, 1.8), size=1.6); lamp('AREA', (4, -5, 2.5), '#ffe8d8', 3.5, to=(1.5, 0, 1.4), size=2)
    frame(.08)


@art
def way_magician():
    """Arcane Rite: every spell leaves a rune. The wave of ink writes with its golden nib; behind the nib the runes stand in the air, each brighter than the one before."""
    scene('magician', sky=.95, dark=.75, at=(2, 5, 0)); GRADE.update(BRIGHT); camera((.1, -6.8, 1.15), (.05, 0, 1.95), lens=38, focus=(0, -.3, 1.8), f=8, roll=2); trim(lambda x, y, z: not (z > 1.0 and y > 10 and abs(x - 2) < 12))
    h = cast('blottle', 'idle', .5, face=62, size=.92, glow=1.0); stand(h, -.75, .45, .02)
    coin('magician', (1.18, -.75, .86), .60, face=-14, tilt=-10, glow=.3)
    A_ = [V3((-1.55 + 3.05 * t, -.25, 3.05 + .62 * math.sin(math.pi * (.12 + .80 * t)) - 1.0 * t ** 2.2)) for t in (.0, .27, .55, .86)]
    sigils(A_, (.24, .32, .41, .52), (2.4, 7.5))
    halo(A_[-1] + V3((0, .3, 0)), 1.0, '#c08cff', .7, 2.0); lamp('POINT', A_[-1] + V3((-.2, -.3, -.3)), '#c8a0ff', 2.6, size=.35)
    lamp('SPOT', (-3.5, -6, 7), '#fff0dc', 28, to=(-.2, 0, 1.6), size=.4, angle=44); lamp('AREA', (4, 4, 5), '#a070ff', 14, to=(0, .3, 2), size=1.6); lamp('AREA', (-4.5, 3, 3.5), '#c8b0ff', 8, to=(-.8, .4, 1.6), size=1.4)
    frame(.08)


def glass(c, rx, rz, face, color='#ff3aa8'):
    """A tall oval mirror in a dark gold frame. Returns the turn of its plane; its face looks along the plane's -y."""
    R = Euler((0, 0, math.radians(face))).to_matrix(); gold = solid('#7a5630', .3, 1); rim = lambda a_, b_, y=0: [c + R @ V3((a_ * math.cos(a), y, b_ * math.sin(a))) for a in np.linspace(0, TAU, 121)]
    for a_, b_, w in ((rx * 1.10, rz * 1.07, .12), (rx * 1.23, rz * 1.15, .05), (rx * 1.0, rz * 1.0, .04)): tube(rim(a_, b_), w, gold, 14)
    V = [c] + rim(rx, rz); mesh(V, [(0, i, i + 1) for i in range(1, 121)], solid('#1c0414', .16, .5, color, .55)); bare(tube(rim(rx * .97, rz * .975, -.04), .026, shine('#ff8ad0', 4.5), 10))
    return R


def out_of(h, at, n, mat):
    """What of a hero has come through a glass at `at` (its face looks along n), as one shape of light; the rest is taken away. -> its foremost point on the left"""
    dg = bpy.context.evaluated_depsgraph_get(); best = None
    for o in h['body']:
        me = o.evaluated_get(dg).data; M = o.evaluated_get(dg).matrix_world; P = [M @ v.co for v in me.vertices]; F = [tuple(q.vertices) for q in me.polygons if all((P[i] - at).dot(n) > .02 and P[i].x < at.x + .1 for i in q.vertices)]
        o.hide_render = True
        if not F: continue
        use = sorted({i for f in F for i in f}); new = {i: k for k, i in enumerate(use)}; bare(mesh([P[i] for i in use], [tuple(new[i] for i in f) for f in F], mat, name='through')); a = min((P[i] for i in use), key=lambda p: p.x)
        best = a if best is None or a.x < best.x else best
    return best


@art
def mirror():
    """Vengeful Mirror: one attacker, one mirror. His lance has gone into the glass, and the same lance comes back out of it as light and strikes him."""
    scene('shadow', sky=.25, dark=.4); GRADE.update(BRIGHT); camera((-.5, -6.2, 1.15), (-.12, 0, 1.95), lens=36, focus=(-.4, -.2, 1.9), f=8, roll=4)
    c = V3((1.35, .55, 2.05)); R = glass(c, 1.02, 1.78, -52)
    a = cast('lancerin', 'attack', 1.0, face=72, size=1.2, glow=.25); stand(a, -.62, .10, .02)
    b = cast('lancerin', 'attack', 1.0, face=-104, size=1.42, glow=.3); stand(b, .80, .10, .28)
    q = out_of(b, c, R @ V3((0, -1, 0)), shine('#ff58b8', 4.6)); p = c + R @ V3((.20, .30, .27))      # only his arm and his lance come out of the glass
    bare(tube([p, p.lerp(q, .7), q], [.42, .17, .02], shine('#ff3aa8', 1.8, .28), 24)); bare(tube([p, p.lerp(q, .8), q], [.055, .04, .01], shine('#ffffff', 7), 12))
    n = R @ V3((0, -1, 0)); g0 = p.lerp(q, (c + n * .04 - p).dot(n) / (q - p).dot(n))                 # rings run out in the glass from the place where it breaks through
    for r, w in ((.30, .032), (.52, .024), (.76, .015)): bare(tube([g0 + R @ V3((r * math.cos(t), -.03, r * math.sin(t))) for t in np.linspace(0, TAU, 70)], w, shine('#ffb0e0', 3.5), 8))
    halo(q, 1.25, '#ff6ac0', 2.0, 2.4); halo(q, .34, '#ffffff', 5, 1.6); rocks(18, q, 1.15, .07, mat=solid('#5a4a7a', .5), seed=4, away=(-.8, -.3, .3))
    lamp('POINT', q + V3((.25, -.45, .1)), '#ff6ac0', 3.2, size=.3); lamp('AREA', c + R @ V3((0, -.4, 0)), '#ff4ab4', 5, to=(-1.2, -.2, 1.6), size=1.6)
    lamp('AREA', (-4.4, -4.4, 4.2), '#cfd8ff', 9, to=(-1, 0, 1.8), size=2); lamp('AREA', (-3.5, 3.5, 4.5), '#8a9cff', 12, to=(-1, 0, 1.8), size=1.5)
    frame(.07)
