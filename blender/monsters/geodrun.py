"""Geodrun, Hammer of the Hollow Hill: the warrior who wears Quarrix. The broad brow and the blunt horns of the hatchling on the casque, its open geode as a
shell on his back, and a hammer whose head is one cut stone with agate rings on both faces."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

duel()

E = STONE
m = Knight('geodrun', 'Geodrun, Hammer of the Hollow Hill', H=2.65, build=dict(mix=1.22, wide=1.42, legs=1.0, jaw=1.0, heads=8.3, arm=1.28), deck='Dragon', role='medium', attribute='EARTH', type='Warrior', level=5, atk=1900, defense=2500, accent='#ffb53e', range='melee', reach=3.3,
           lore='The hill was hollow, and what had been inside it was gone. He took the last piece of the wall, put a handle to it, and went to ask where it had gone and whether it needed anything.')
U, P = m.U, m.P
human.Form.__init__.__defaults__ = (76, 44)
m.hands(left=150, right=150)
armour(m, E, trim=GOLD1, shoulders=.84, layers=1, mark=False, off_=.008, keel=1.25)
regalia(m, E, 1.12, (), trim=GOLD1, gem=E['k2'], hips=1.35, elbow=0)
for q, s_ in ((1, 'upper.L'), (-1, 'upper.R')):                                                # the hill grows out of his shoulders
    for i, (x, y, dx, dy, dz, h, r) in enumerate(((.22, .06, .50, .30, 1, 1.55, .27), (.52, -.12, 1.0, -.05, .75, 1.05, .20), (-.04, .26, .10, .85, .95, .95, .19))):
        m.add(gem_(P['shoulder'] * [q, 1, 1] + A(q * x, y, .42 - .3 * x) * U, A(q * dx, dy, dz), h * U, r * U, E, i + 3 * (q > 0)), s_)
dragon_helm(m, E, [([(.38, -.02, .34), (.70, .10, .42), (.92, -.04, .66), (.94, -.26, .90)], .130), ([(.41, .16, .04), (.66, .30, .04), (.80, .44, -.08)], .085)], eye=E['eye'], hornpaint=horn((E['deep'], '#7a4a30', IV1, IV2), 4), long=.92, brow=1.35)
m.add(curve_horn([m.HC + A(0, y, z) * U for y, z in ((-.66, .26), (-.78, .42), (-.74, .60))], .075 * U, 10, 5).brush(horn((E['deep'], '#7a4a30', IV1, IV2), 3)), 'head')

# ---------------------------------------------------------------- the geode on his back
C = A(0, P['chest'][1] + .50 * U, P['chest'][2] + .02 * U)
R = A(.92, .52, 1.22) * U


def shell_(t):
    d = (t.w - C) / R
    up = sm(t.n[:, 2] * .6 + t.n[:, 1] * .4, -.6, .8)
    t.paint(t.ramp(up, [(0, C0), (.4, C1), (.75, C2), (1, C3)]))
    e = 1 - np.hypot(d[:, 0] / .60, (d[:, 2] - .10) / .66)
    r, rim, n = tiles(t, np.arctan2(d[:, 0], d[:, 2]) / (2 * pi) * 16, e / -.30, 5)            # great scales in rings round the hollow
    k = sm(e, .0, -.10)
    t.shade(.6, rim * k, '#3a0424').light(.26, sm(r, .55, .95) * k, '#ff9c84').raise_(.012, r * k)
    agate(t, e * .62 * U, E, .085 * U, (t.n[:, 1] > .05) * 1.)


m.add(ball(tuple(R), 34, 20).move(*C).use('bone').surface('smooth').tile('lacquer', plain=True).brush(shell_), 'chest')
for i, (x, z, dx, dz, h, r) in enumerate(((0, .10, .04, .75, 1.35, .24), (.22, -.12, .50, .10, .85, .17), (-.24, -.06, -.55, .30, .92, .18))):
    m.add(gem_(C + A(x, .46, z) * U, A(dx, 1, dz), h * U, r * U, E, i), 'chest')


def cracks(t, v, q):
    a = np.arctan2(t.wx, -(t.wy - P['hips'][1]))
    y = np.abs(v - 1.18 - .10 * np.abs(((a / (2 * pi) * 10) % 1) - .5) * 2)
    w = sm(y, .045, .025)
    t.shade(.5, sm(y, .09, .03), '#3a0418').paint(t.ramp(v, [(1.1, E['k1']), (1.3, E['k3'])]), w).raise_(-.006, w)


scale_kilt(m, E, length=1.20, flare=.62, gap=2.2, over=cracks, trim=GOLD1, off=.08, rows=.24, n=15)
at = m.belt(101.0, .13, .08, E['deep'], trim=GOLD1, thick=.04)

# ---------------------------------------------------------------- the hammer
G, AX, PN = m.grip[-1]
FW = unit(np.cross(AX, PN))
bp = lambda a, f, s=0: G + (AX * a + FW * f + PN * s) * U


def sh(t):
    y = (t.z / (.55 * U)) % 1
    t.paint(t.ramp(y, [(0, '#3a1220'), (.5, '#7a3a24'), (1, '#4a1a1e')])).paint(GOLD1, t.soft(.09 - y, .01)).raise_(.006, y < .09)


HD, HL_, HR = 2.9, 1.30, .86
m.add(tube([bp(-2.0, 0), bp(-.6, 0), bp(1.4, 0), bp(HD + .75, 0)], .075 * U, 12, 5, sharp=180).use('bone').surface('smooth').brush(sh), 'hand.R')
prof = [(0, -HL_), (HR * .80, -HL_), (HR * .98, -HL_ + .10), (HR, -HL_ + .30), (HR * .90, 0), (HR, HL_ - .30), (HR * .98, HL_ - .10), (HR * .80, HL_), (0, HL_)]


def stone(t):
    k = t.z / (HL_ * U); rad = np.hypot(t.x, t.y) / (HR * U)
    face = np.abs(k) > .96
    t.paint(t.ramp(.5 * t.n[:, 2] + .5, [(.0, C0), (.45, C1), (.8, C2), (1, C3)]))
    b = sm(np.abs(np.abs(k) - .66), .085, .065)
    t.paint(t.ramp(t.n[:, 2], [(-.6, '#a8641e'), (.6, GOLD1)]), b).raise_(.008, b)
    veins(t, None, E, .30, 9, .030, mask=sm(np.abs(k), .52, .42), wob=.03)
    agate(t, (.86 - rad) * HR * U, E, .072 * U, face * 1.)


m.add(lathe([(r * U, z * U) for r, z in prof], 26, 3, 180).aim(bp(HD, 0), FW, AX).use('bone').surface('smooth').tile('stone', plain=True).brush(stone), 'hand.R')
m.add(gem_(bp(HD + .50, 0), AX, .62 * U, .17 * U, E, 5), 'hand.R')

# ---------------------------------------------------------------- posture
SH = P['shoulder'][2] / U


def two(p, at, al, palm, g2=None, pole=(-.9, .6, -.5), pl=(.9, .4, -.7)):
    al = unit(al); h = A(*at) * U
    m.hold(p, -1, h, al, palm, pole)
    if g2 is not None:
        m.hold(p, 1, h + al * g2 * U, al, -np.asarray(palm, float), pl)
    return p


def ready(b=0.):
    p = m.fight(1, .42 - .04 * b, 1.55, 38, 12)
    p['head'] = (-14, 0, 14)
    return two(p, (-1.15, -.55, SH - 1.75 + .03 * b), (-.62, .42, .66), (.75, -.3, .55), -1.35, (-1, .4, -.4), (.9, .4, -.6))


READY = ready(); m.stance(READY)
IC = (E['k3'], E['k2'], E['k1'])
for i in range(4):
    fx_shards(m, f'fx_s{i}', IC, 6, .42 + .08 * i, .72 + .26 * i, 30 + i)
fx_ring(m, 'fx_ring', IC, 1.0)
for i in range(3):
    fx_shards(m, f'fx_w{i}', IC, 5, .42, 1.35 + .40 * (i == 1), 40 + i, lean=.25)
m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 30, 74), loop=True, step=3)

ATT, HIT = 70, 34
UP1 = two(m.fight(1, .25, 1.0, 40, -4, at=(0, .15)), (-.55, .10, SH + .75), (-.10, .75, .65), (.9, .1, -.2), -1.0, (-1, .1, .4), (.9, -.3, .3))
UP2 = two(m.fight(1, .20, 1.0, 44, -8, at=(0, .20)), (-.45, .25, SH + .95), (-.05, .92, .38), (.9, .1, -.2), -1.0, (-1, .1, .4), (.9, -.3, .3))
MID = two(m.fight(1, .55, 1.2, 20, 14, at=(0, -.55)), (-.35, -1.45, SH + .45), (.0, -.70, .72), (.95, .1, .1), -1.0)
DN = two(m.fight(1, 1.05, 1.5, 14, 46, at=(0, -.95)), (-.22, -2.25, SH - 3.45), (.03, -.62, -.78), (.98, .05, -.1), -1.0)
DN2 = two(m.fight(1, 1.02, 1.5, 14, 44, at=(0, -.93)), (-.22, -2.23, SH - 3.40), (.03, -.62, -.78), (.98, .05, -.1), -1.0)
K = {}
HP = -(2.25 + .62 * HD) * U
for i in range(4):
    p_ = (((-1) ** i) * .18, HP - .10 - .52 * i, 0); f = HIT + 2 * i
    show(K, f'fx_s{i}', (f, (.7, .1, .7), off(p_)), (f + 4, 1.08, off(p_)), (f + 7, 1, off(p_)), (f + 15, 1, off(p_)), (f + 21, (1, .02, 1), off(p_)))
show(K, 'fx_ring', (HIT, .4, off((0, HP, .03))), (HIT + 10, 1.9, off((0, HP, .03))), (HIT + 15, 2.1, off((0, HP, -.05))))
m.play('attack', ATT, {13: UP1, 25: UP2, 30: MID, HIT: DN, 48: DN2}, K, step=1, hit=HIT)

DEF = 64
def guard(b=0.):
    p = m.fight(1, .85, 1.0, 20, 18)
    return two(p, (-.55, -1.55, SH - 2.45 - .03 * b), (.12, -.10, .98), (.9, -.4, 0), -.75, pl=(.9, .3, -.5))


K = {}
for i in range(3):
    a = math.radians((i - 1) * 36); p_ = (1.75 * sin(a), .05 - 1.75 * cos(a), 0); q = 9 + 2 * abs(i - 1)
    show(K, f'fx_w{i}', (q, (.6, .05, .6), off(p_)), (q + 5, 1.06, off(p_)), (q + 8, 1, off(p_)), (46, 1, off(p_)), (53, (1, .02, 1), off(p_)))
m.play('defend', DEF, {11: guard(), 46: guard(1)}, K, guard=(14, 46))

SUM = 66
CURL = two(m.fight(1, 1.0, .85, 10, 34), (-.45, -1.55, SH - 3.05), (.05, -.15, .98), (.9, -.4, 0), -.7)
BIG = two(m.fight(1, .12, 1.15, 10, -4), (-1.25, -.45, SH + .55), (-.10, -.10, 1), (.9, -.4, 0), None)
m.hold(BIG, 1, A(1.35, -.75, SH - 1.0) * U, (.2, -.3, .9), (-.2, -.9, .3), (.9, .5, -.6))
K = {0: {'root': dict(loc=(0, 0, -2.9))}, 6: {'root': dict(loc=(0, 0, -2.7))}, 24: {'root': dict(loc=(0, 0, 0))}}
show(K, 'fx_ring', (8, .5, off((0, 0, .03))), (22, 1.7, off((0, 0, .03))), (28, 1.9, off((0, 0, -.05))))
for i in range(3):
    a = 2 * pi * i / 3 + .5; p_ = (1.15 * cos(a), .1 + 1.1 * sin(a), 0)
    show(K, f'fx_w{i}', (4 + 2 * i, (.5, .05, .5), off(p_)), (11 + 2 * i, .60, off(p_)), (44, .58, off(p_)), (52, (.6, .02, .6), off(p_)))
m.play('summon', SUM, {0: CURL, 27: CURL, 42: BIG, 52: BIG, SUM: READY}, K, step=1)

slim(m)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-8, zoom=1.0), ao_tint='#3a1030')
