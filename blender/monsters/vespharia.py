"""Vespharia, an obelisk that is a lance: one black needle with a golden point, cut slantwise three times, the light of the tomb in the cuts. No face, no limbs."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('vespharia', 'Vespharia, Lance of the Royal Tomb', deck='Egypt', role='medium', attribute='FIRE', type='Rock', level=6, atk=2500, defense=1600, accent='#ffb347', range='melee', reach=3.6,
           lore='The seal on the door is only wax. She is the reason it has never been broken twice by the same person.')
Z0, Z1, W0, W1 = .85, 4.45, .70, .40                                       # the shaft: foot, shoulder, half widths
TIP = Z1 + .92
half = lambda z: W0 + (W1 - W0) * (z - Z0) / (Z1 - Z0)
MID = 2.4
m.bone('root', (0, 0, 0), (0, 0, .4)); m.bone('body', (0, 0, MID), (0, 0, MID + .8), 'root')
CUTS = [(1.72, .20, -.13), (2.78, -.18, .12), (3.72, .13, .10)]             # height in the middle, slope over x and y at the corner
GAP = .115
CORN = [(1, -1), (1, 1), (-1, 1), (-1, -1)]


def plane(cut, up):
    """The four corners of a slanting cut, a little above or below it."""
    z, a, b = cut; out = []
    for sx, sy in CORN:
        h = z + (GAP / 2 if up else -GAP / 2) + a * sx + b * sy; w = half(h); out.append((sx * w, sy * w, h))
    return out


def stone_(t):
    u, z, s_ = side(t); w = half(z); front = np.abs(t.n[:, 1]) > np.abs(t.n[:, 0])
    obsidian(t, .22 + .36 * (z - Z0) / (Z1 - Z0) + .20 * t.n[:, 2])
    e = w - np.abs(u)
    ridge(t, e - .075, .020, .010, s_ * 1.)                                 # one thin line along each edge
    k = s_ * t.soft(.20 - np.abs(u)) * t.soft(z - Z0 - .30) * t.soft(Z1 - .16 - z)
    g, sf = signs(t, u + .20, z, .40, 2, only=[0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]); gold(t, g * k, v=.42 + .30 * (z - Z0) / (Z1 - Z0)); t.raise_(-.016, sf * k)
    d = (~(s_ > 0)) * 1.; t.paint('#ffb84a', d * .85)                       # the cut faces take the light


names = ['foot', 'low', 'high', 'top']
rows = [[(sx * W0, sy * W0, Z0) for sx, sy in CORN]]
blocks = []
for i in range(4):
    lo = rows[0] if i == 0 else plane(CUTS[i - 1], True)
    hi = plane(CUTS[i], False) if i < 3 else [(sx * W1, sy * W1, Z1) for sx, sy in CORN]
    c = A(*np.mean(np.array(lo + hi), 0)); m.bone(names[i], (0, 0, c[2]), (0, 0, c[2] + .4), 'body')
    g = Geo(lo + hi, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)], mat='bone', sharp=30).surface('smooth')
    m.add(g.brush(stone_), names[i])
# the light inside: one slim needle of fire, seen only through the cuts
m.add(box(Z0 + .2, Z1 - .1, half(Z0) * .66, half(Z1) * .66).paint('#ffc45a').use('glow:#ffb347'), 'body')


def point(t):
    u, z, s_ = side(t); q = (z - Z1) / (TIP - Z1)
    gold(t, v=np.clip(.30 + .5 * q + .15 * t.n[:, 2], 0, 1)); ln = t.soft(.016 - np.abs(z - Z1 - .10)); t.paint(OBS0, ln); t.raise_(-.010, ln)


m.add(box(Z1 + .035, TIP, W1 + .015, .010).paint('#ffffff').use('metal').brush(point), 'top')
# its foot is broken off as from a pedestal: a blunt black point with one line of gold
m.add(box(Z0 - .62, Z0 - .05, .10, W0 * .90).brush(lambda t: (obsidian(t, .30), ridge(t, t.wz - Z0 + .13, .022, .010))), 'foot')

# ---------------------------------------------------------------- effects
for i in range(3):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.80 + .22 * i, .58, .34, 44, i).move(0, 0, .5), f'fx_wave{i}')
    fxbone(m, f'fx_ring{i}'); m.add(sunring(.55 + .22 * i, .14).move(0, 0, .5), f'fx_ring{i}')
fxbone(m, 'fx_sun'); m.add(sunring(1.25, .20).move(0, 0, .5), 'fx_sun'); m.add(sunring(.92, .06, al=.75).move(0, 0, .5), 'fx_sun')
for i in range(2):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(.95, 1.3, 2.6, .20, 40, phase=pi * i).move(0, 0, .5), f'fx_swirl{i}')
    fxbone(m, f'fx_grain{i}'); m.add(grains(14, .50, .038, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement
turn = lambda a, b, c, d, gap=0.: {n: dict(rot=(0, 0, r), loc=(0, 0, gap * k)) for n, r, k in zip(names, (a, b, c, d), (-1.5, -.5, .5, 1.5))}
m.stance({'body': dict(rot=(13, 5, -20), loc=(0, .15, .22)), **turn(0, 0, 0, 0)})
m.clip('idle', 110, {0: {}, 55: {'body': dict(loc=(0, 0, .13), rot=(-3, -2, 7)), **turn(-7, 6, -6, 8, .045)}, 110: {}}, loop=True)
ATT, HIT = 66, 32                                                           # it rises, levels itself at the rival and drives home, turning like a drill
RISE = {'body': dict(loc=(0, .9, .95), rot=(-22, -5, 20)), **turn(0, 0, 0, 0, .05)}
AIM = {'body': dict(loc=(0, 1.35, .70), rot=(74, -5, 20)), **turn(0, 90, 0, 90, .10)}
STAB = {'body': dict(loc=(0, -1.35, -.45), rot=(84, -5, 20)), **turn(90, 270, 90, 270, -.02)}
HOLD = {'body': dict(loc=(0, -1.40, -.48), rot=(85, -5, 20)), **turn(90, 270, 90, 270, .10)}
BACK = {'body': dict(loc=(0, .30, .55), rot=(20, -5, 20)), **turn(90, 360, 90, 360, 0)}
END = {**turn(90, 360, 90, 360, 0)}
fx = {}; HP = A(0, -4.0, 1.75)
for i in range(3):
    show(fx, f'fx_ring{i}', (HIT - 1 + 2 * i, .3, to(HP + A(0, .5 - .3 * i, 0))), (HIT + 4 + 2 * i, 1.0, to(HP + A(0, .3 - .3 * i, 0))), (HIT + 11 + 2 * i, 1.5, to(HP - A(0, .3 * i, 0))), (HIT + 14 + 2 * i, .03, to(HP)))
    show(fx, f'fx_wave{i}', (HIT + 1 + 2 * i, .4, to((0, HP[1], .02))), (HIT + 6 + 2 * i, 1.1, to((0, HP[1], .02))), (HIT + 14 + 2 * i, (1.5, 1.5, .5), to((0, HP[1], .02))), (HIT + 18 + 2 * i, (1.7, 1.7, .03), to((0, HP[1], .02))))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(HP)), (HIT + 7, 1.4, to(HP + A(0, 0, .15))), (HIT + 15, 1.8, to(HP - A(0, 0, .25))), (HIT + 19, .05, to(HP - A(0, 0, 1.1))))
m.clip('attack', ATT, merged({11: RISE, 14: RISE, 24: AIM, 27: AIM, HIT: STAB, HIT + 9: HOLD, 54: BACK}, fx), hit=HIT)
DEF, GA, GB = 60, 12, 45                                                    # it plants itself upright, shut, broadside like a door
SHUT = {'body': dict(loc=(0, .05, -.33), rot=(-13, -5, 65)), **turn(0, 0, 0, 0, -.035)}
SHU2 = {**SHUT, 'body': dict(loc=(0, .30, -.33), rot=(-19, -5, 65))}
fx = {}; SPT = A(0, -1.75, 2.3)
show(fx, 'fx_sun', (GA - 2, .2, to(SPT)), (GA + 5, 1.0, to(SPT)), (GB - 2, 1.05, to(SPT)), (GB + 6, 1.35, to(SPT)), (GB + 7, .03, to(SPT)))
show(fx, 'fx_wave1', (8, .5, to((0, 0, .02))), (13, 1.1, to((0, 0, .02))), (21, (1.6, 1.6, .5), to((0, 0, .02))), (25, (1.8, 1.8, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: SHUT, 27: SHUT, 30: SHU2, 37: SHUT, GB: SHUT}, fx), guard=(GA, GB))
SUM = 64                                                                    # it falls from the sky, block after block
SKY = {'body': dict(loc=(0, 0, 3.4), rot=(-13, -5, 200), scale=.05), **turn(0, 120, 240, 360, 1.0)}
FALL = {'body': dict(loc=(0, 0, 1.7), rot=(-13, -5, 90)), **turn(0, 60, 120, 180, .70)}
LAND = {'body': dict(loc=(0, 0, -.28), rot=(-13, -5, 20)), **turn(0, 0, 0, 0, -.02)}
fx = {}
for i in range(2):
    show(fx, f'fx_swirl{i}', (4 + 3 * i, (1, 1, .1), to((0, 0, 0))), (18 + 3 * i, (1.1, 1.1, 1.0), to((0, 0, 0)), (0, 0, 100)), (32, (1.35, 1.35, 1.3), to((0, 0, 0)), (0, 0, 200)), (43, (2, 2, .05), to((0, 0, 0)), (0, 0, 260)))
for i in range(2):
    show(fx, f'fx_wave{i}', (30 + 2 * i, .4, to((0, 0, .02))), (35 + 2 * i, 1.3, to((0, 0, .02))), (45 + 2 * i, (1.9, 1.9, .5), to((0, 0, .02))), (49 + 2 * i, (2.1, 2.1, .03), to((0, 0, .02))))
m.clip('summon', SUM, merged({0: SKY, 4: SKY, 18: FALL, 30: LAND, 42: LAND}, fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=-10, zoom=.90), ao=0 if '--draft' in sys.argv else .5)
