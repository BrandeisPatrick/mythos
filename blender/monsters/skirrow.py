"""Skirrow, the scout of the deck Trooper: a long rifle, a short cape and one good eye for distance."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *

m = Trooper('skirrow', 'Skirrow, Eye of the First Line', '03', H=1.85, build='f', role='small', level=3, atk=1500, defense=1200, range='ranged',
            lore='She goes ahead of the line by a day and sends back one word at a time. So far the word has always been "come".')
U = m.U
SH = m.P['shoulder'][2] / U
CY = m.P['chest'][2]
m.armour(bulk=.98, shoulder=1.02, helmet=dict(flare=.7), hands=(110, 120), boots=.95)
m.cape_(cape_paint(m, size=.60, at=.55), length=2.75, width=1.34, flare=1.30, folds=4, off=.40, hem=lambda u: 1 - .16 * abs(u) ** 2 + .10 * (1 - abs(u)))

# ---- the listening mast behind the right shoulder
g = pod([(-.55 * U, .10 * U, .10 * U), (.30 * U, .10 * U, .10 * U), (.42 * U, .055 * U, .055 * U), (1.72 * U, .055 * U, .055 * U), (1.80 * U, .13 * U, .13 * U), (2.20 * U, .15 * U, .15 * U), (2.30 * U, .10 * U, .10 * U)], 20, 2.1, 1, .02 * U, None, (0, 0))


def mast(t):
    z = t.z / U
    coat(t, None, None, 'olive', t.soft((z - 1.76) * U))
    t.paint(STEEL, t.band(z, 1.08, 1.30) * 1.); t.paint(YELLOW, t.band(z, 1.45, .12)); t.paint(INK, t.band(z, 1.45, .035))
    t.paint(INK, t.band(z, 1.98, .06)); t.paint(INK, t.band(z, 2.10, .05)); groove(t, t.band(z, .05, .03) + t.band(z, .18, .03))


m.add(g.rot(x=-52, y=-16).move(-.46 * U, .66 * U, CY + .55 * U).use('bone').brush(mast), 'chest')

# ---- the long rifle
rec = barrel([(-1.02 * U, .075 * U, .22 * U, 0, -.05 * U), (-.92 * U, .085 * U, .25 * U, 0, -.05 * U), (-.35 * U, .085 * U, .13 * U, 0, .02 * U), (-.05 * U, .115 * U, .17 * U, 0, .03 * U), (.95 * U, .115 * U, .17 * U, 0, .03 * U), (1.55 * U, .095 * U, .125 * U, 0, .03 * U)], 24, 3.4, 4, .03 * U).move(0, 0, .16 * U)


def recp(t):
    z = t.z / U
    coat(t, -1.02 * U, 1.55 * U, 'olive', t.soft((-.50 - z) * U), rims=(1, 1), wear=.8)
    for q in (1, -1):
        t.paint(BONE, flank(t, q, .50 * U, .15 * U, y=.03 * U).letters('41')); t.paint(BONE, flank(t, q, .16 * U, .20 * U, y=.03 * U).sign())
        S = flank(t, q, 1.15 * U, U, y=.03 * U)
        for e in (-.18, -.06, .06, .18):
            k = S.box(e, 0, .035, .12, .015); t.paint(INK, k).raise_(-.006, k)
    t.paint(YELLOW, t.band(z, .86, .06)); groove(t, t.band(z, -.05, .02))


m.gun(rec.use('bone'), recp)
LB = 3.35 * U
bar = barrel([(1.45 * U, .062 * U, .062 * U), (LB - .50 * U, .055 * U, .055 * U), (LB - .46 * U, .105 * U, .105 * U), (LB, .105 * U, .105 * U)], 18, 2.1, 1, .02 * U, (0, 1)).move(0, 0, .19 * U)


def barp(t):
    steel(t); z = t.z - LB
    for e in (-.12, -.24, -.36):
        k = t.band(z, e * U, .045 * U); t.paint(INK, k).raise_(-.006, k)
    t.paint(YELLOW, t.band(z, -.62 * U, .07 * U)); inside(t)


m.gun(bar.use('metal'), barp)
sc = barrel([(-.10 * U, .09 * U, .09 * U), (.0, .10 * U, .10 * U), (.55 * U, .10 * U, .10 * U), (.68 * U, .15 * U, .15 * U), (.95 * U, .15 * U, .15 * U)], 22, 2.1, 1, .02 * U).move(0, 0, .47 * U)


def scp(t):
    z = t.z / U
    steel(t); t.paint(BONE, t.band(z, .60, .05)); r = np.hypot(t.x, t.y) / U
    e = t.soft((z - .955) * U + .001); t.paint(INK, e); t.paint(YELLOW_D, e * t.soft((.095 - r) * U)); t.paint('#ffd76a', e * t.soft((.035 - np.hypot(t.x / U + .03, t.y / U - .04)) * U))


m.gun(sc.use('metal'), scp)
m.gun(tube([(0, .02 * U, .08 * U), (0, .04 * U, -.30 * U)], [(.05 * U, .08 * U), (.05 * U, .075 * U)], 14, 3).paint(DARK).use('metal'))
m.clasp((0, -1.22 * U, .06 * U), (0, -1, 0), (0, 0, 1), (.7, .2, -1))
MZ = (0, -(LB + .02 * U), .19 * U)
m.muzzle(MZ, .07, .32); m.round_('slug', .035, .75); m.dust(6, r=.12); m.shockring('ring', 1.0, .18)


def aim(p, at, fwd, up=(0, 0, 1), pole=(-1, .6, -.7)):
    return m.wield(p, -1, at, fwd, up, pole)


def ready(b=0.):
    p = m.kneel(10 + 1.3 * b, 6, .02 * b)                                # her place is low: one knee down, the rifle over the other
    p['head'] = (-6, 0, 10)
    return aim(p, (-.62, -1.25, SH - 3.22 + .03 * b), (.88, -.46, .10 - .01 * b))


READY = ready(); m.stance(READY)
live = m.grip2()
m.play('idle', 90, {0: READY, 45: ready(1)}, live=live, loop=True, step=3)

K, SHOT, FLY = {}, 26, 6
CHEEK = (-.30, -.94, SH - .22 - .98)


def kneel(b=0., up=0.):
    p = m.kneel(5 - 6 * b, 26, .06 * b)
    p['head'] = dict(rot=(-4, -7, 14))
    return aim(p, (-.36, -.98 + .22 * b, SH - 2.02 + .06 * b), (.03, -1, .02 + .10 * b))


G = A(-.30 * U, -4.5 * U, (SH - 1.83) * U)
e = A(0, -6.4, 1.0)
show(K, 'fx_muzzle', (SHOT - 1, .25), (SHOT + 1, 1.), (SHOT + 3, .75), (SHOT + 6, .1))
m.fly(K, 'fx_slug', SHOT, SHOT + FLY, G, e)
m.puff(K, SHOT + FLY, (0, -6.4, .5), .55, 6, 16, .4, 1.0)
show(K, 'fx_ring', (SHOT + FLY, .15, (0, -6.4, .04)), (SHOT + FLY + 4, .6, (0, -6.4, .04)), (SHOT + FLY + 9, .8, (0, -6.4, .04)), (SHOT + FLY + 10, .01, (0, -6.4, .04)))
m.play('attack', 62, {12: kneel(), SHOT: kneel(), SHOT + 3: kneel(1.), SHOT + 11: kneel(), 44: kneel()}, K, live, step=1, hit=SHOT + FLY)

K = {}
LOW = aim(m.fight(-1, 1.75, .70, 48, 22), (-.55, -.70, SH - 2.75), (.80, -.50, .35))
LOWH = aim(m.fight(-1, 1.95, .70, 52, 28, (.0, .10)), (-.55, -.55, SH - 2.95), (.80, -.50, .35))
m.puff(K, 11, (0, 0, 0), .7, 6, 14)
m.play('defend', 58, {11: LOW, 26: LOW, 29: LOWH, 35: LOW, 44: LOW}, K, live, step=2, guard=(11, 44))

K = {}
RUN = aim(m.fight(1, 1.25, .85, 30, 30, (0, 4.2)), (-.50, 3.55, SH - 2.5), (.75, -.60, .15))
SLIDE = aim(m.fight(1, 1.45, 1.05, 34, 12, (0, .5)), (-.50, -.15, SH - 2.4), (.75, -.62, .10))
LOOK = kneel()
for i, f in enumerate((4, 9, 14)):
    m.puff(K, f, (0, (3.0 - i * 1.2) * U, 0), .5, 2, 12, first=2 * i)
m.play('summon', 58, {0: RUN, 15: SLIDE, 20: SLIDE, 31: LOOK, 41: LOOK, 58: READY}, K, live, step=2)

m.make(dict(clip='attack', frame=20, yaw=38, pitch=4, zoom=1.14))
