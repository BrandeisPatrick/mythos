"""Vespharia, a wasp of the royal guard: a banded body with a spear for a sting, four short inlaid wings, always in the air."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('vespharia', 'Vespharia, Lance of the Royal Tomb', deck='Egypt', role='medium', attribute='FIRE', type='Insect', level=6, atk=2500, defense=1600, accent='#ffc63a', range='melee', reach=3.6,
           lore='The seal on the door is only wax. She is the reason it has never been broken twice by the same person.')
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, .10, 1.75), (0, -.35, 1.90), 'root'); m.bone('head', (0, -.48, 1.98), (0, -.80, 2.05), 'body')
th = beast([ball((.40, .46, .40), 34, 24).move(0, -.12, 1.86), ball((.26, .24, .27), 22, 16).move(0, -.44, 1.96)], .034, 6, 4200)


def thorax(t):
    lapis(t, np.clip(.45 + .45 * t.n[:, 2], 0, 1))
    breastplate(t, (0, -.60, 2.02), .22, .44, 28, 1.0, front=(0, .4, 1), up=(0, 1, .2))
    r = np.hypot(t.wx, t.wy - .10); on = (t.n[:, 2] > .2) * 1.0
    gold(t, t.soft(.120 - r) * on); inlay(t, .098 - r, REDS, t.soft(.10 - r) * on, .016)
    t.shade(.4, t.hollow, '#1a0a40')


m.add(th.brush(thorax), 'body')
m.helm((0, -.70, 2.02), .82, 'head', w=.92, ml=.92, drop=.30, horn=1.25, rise=.62, jaws=.80, spread_=.75, crest=.17, feel=1.05)
for o_, d_, n_, L_, W_, b_ in (((.16, -.34, 2.16), (.80, .55, .42), (.2, -.3, 1), .82, .56, 26), ((.24, -.36, 1.98), (.95, .55, .02), (.6, -.3, .8), .70, .50, 28)):   # shoulder shells
    plate_(m, o_, d_, n_, L_, W_, 'body', bend=b_, curl=22, mirror=True, thick=.038, stone_=REDS if L_ > .8 else None)
AP = [(0, .20, 1.82), (0, .42, 1.84), (0, .76, 1.83), (0, 1.14, 1.75), (0, 1.48, 1.60), (0, 1.68, 1.46), (0, 1.76, 1.38)]
ab = m.chain('ab', [AP[0], AP[2], AP[4], AP[6]], 'body')


def drum(t):                                                                # broad bands of lapis and gold, each gold one with a row of stones
    k = t.s / .235; f = k - np.floor(k); g = t.soft((np.abs(f - .5) - .24) * .235) * t.soft(t.s - .24)
    lapis(t, .55 + .35 * t.n[:, 2] * 0 + .2 * (t.x > 0))
    gold(t, g); t.raise_(.012, g)
    b = t.soft(t.s - .20) * t.soft(.26 - t.s); gold(t, b)
    a = np.arctan2(t.y, t.x) * .30
    d = np.minimum(cells(a, t.s, .157, 9)[0], (np.abs(f - .5) - .29) * .235)
    inlay(t, d, [BLUES, GREENS], g * t.soft(d + .01), .013, ((np.floor(a / .157) % 2) + .5) / 2)


m.ringed(AP, [(.07, .07), (.165, .155), (.340, .320), (.370, .345), (.270, .255), (.130, .125), (.075, .075)], drum, ['body'] + ab, 32, 8)
sp = [(0, 1.68, 1.45), (0, 1.84, 1.31), (0, 2.12, 1.02), (0, 2.42, .62), (0, 2.62, .24)]
m.bone('lance', sp[0], sp[4], ab[-1])


def lance(t):
    gold(t, v=.35 + .6 * t.q)
    ridge(t, t.s - .16, .05, .016); t.paint('#fff4cc', t.soft((t.q - .66) * t.L))
    inlay(t, .045 - np.abs(t.s - .10), REDS, t.soft(.05 - np.abs(t.s - .10)), .012)
    for q in (.30, .38):
        ridge(t, t.s - q, .024, .008)


m.ringed(sp, [.095, .165, .125, .070, .003], lance, ['lance'], 20, 7)
for sx in (1, -1):                                                          # two barbs beside the lance
    sickle(m, [(sx * .08, 1.84, 1.34), (sx * .30, 1.98, 1.20), (sx * .36, 2.20, .96), (sx * .24, 2.44, .70)], [.05, .085, .075, .003], (sx * .3, .6, .7), 'lance', thick=.05)
for k, q, r in (('a', [(.20, -.36, 1.62), (.52, -.66, 1.52), (.50, -.86, 1.10), (.42, -1.00, .84)], .062), ('b', [(.24, -.12, 1.56), (.64, -.18, 1.40), (.66, -.30, .92), (.56, -.42, .64)], .064), ('c', [(.22, .10, 1.58), (.60, .32, 1.38), (.70, .44, .82), (.62, .40, .48)], .066)):
    m.leg(k, q, (r, r * .9, r * .68, .016), plant=False, sides=12, bandat=.4)


def pane(t):                                                                # few large stones between gold veins, like a window
    e = np.minimum(np.minimum(t.v, t.end - t.v), np.minimum(t.u, t.WL - t.u))
    w = t.WL / 6; c = np.floor(t.u / w); f = t.v / np.maximum(t.end, .05)
    lo_ = np.where(f < .40, f, np.where(f < .74, f - .40, f - .74)) * t.end; hi_ = np.where(f < .40, .40 - f, np.where(f < .74, .74 - f, 1 - f)) * t.end
    d = np.minimum(np.minimum((.5 - np.abs(t.u / w - c - .5)) * w, np.minimum(lo_, hi_)), e - .02)
    inlay(t, d, [BLUES, GREENS, REDS], 1., .017, np.where(f < .40, .5, np.where(f < .74, .1, np.where(c % 2 == 0, .1, .5))))
    g = t.soft(.030 - e); gold(t, g); t.raise_(.008, g); n = t.soft(.055 - t.v); gold(t, n); t.raise_(.010, n)


m.wing('wa', [(.24, -.16, 2.20), (.72, -.18, 2.62), (1.24, -.10, 2.80), (1.72, .04, 2.74)], (0, 10, 24, 58), (.62, .82, .94, .74, .20), 0, pane, down=(0, .80, -.60), thick=.024, curve=.05, nv=9, wide=.76)
m.wing('wb', [(.24, .12, 2.12), (.60, .22, 2.32), (.96, .36, 2.36), (1.26, .50, 2.26)], (0, 12, 28, 60), (.50, .66, .72, .56, .16), 0, pane, down=(0, .82, -.57), thick=.022, curve=.04, nv=9, wide=.80)

for i in range(3):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.70 + .18 * i, .5, .26, 44, i).move(0, 0, .5), f'fx_wave{i}')
    fxbone(m, f'fx_ring{i}'); m.add(sunring(.40 + .20 * i, .13).move(0, 0, .5), f'fx_ring{i}')
fxbone(m, 'fx_sun'); m.add(sunring(1.0, .18).move(0, 0, .5), 'fx_sun'); m.add(sunring(.72, .06, al=.75).move(0, 0, .5), 'fx_sun')
for i in range(2):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(.85, 1.3, 2.0, .16, 40, phase=pi * i).move(0, 0, .5), f'fx_swirl{i}')
    fxbone(m, f'fx_grain{i}'); m.add(grains(14, .42, .032, i + 3).move(0, 0, .5), f'fx_grain{i}')

flap = lambda a, b=0: {**both('wa1', 0, -a, b), **both('wa2', 0, -a * .4, 0), **both('wb1', 0, -a * .8, b), **both('wb2', 0, -a * .3, 0)}
curl = lambda a, l=0: {ab[0]: (a, 0, 0), ab[1]: (a, 0, 0), ab[2]: (a, 0, 0), 'lance': (l, 0, 0)}
legs = lambda a: {**both('ua', a, 0, 0), **both('ub', a, 0, 0), **both('uc', a, 0, 0)}


def beat(L, n, amp=11, frames=None):
    """Slow full beats of the wings, laid over the poses."""
    return [dict(bones=[w + d], axis='y', amp=amp * (-1 if d == '.L' else 1), cycles=n, phase=p, lag=0) for w, p in (('wa1', 0), ('wb1', -.12)) for d in ('.L', '.R')]


m.stance({'body': dict(rot=(-14, 0, -10), loc=(0, 0, .60)), 'head': (12, 0, 14), **flap(8), **{n: (-13, 0, 17) for n in ab}, 'lance': (-6, 0, 12), **legs(-8)})
bob = dict(bones=ab, axis='x', amp=2.5, cycles=1, lag=.12)
m.clip('idle', 90, {0: {}, 45: {'body': dict(loc=(0, 0, .09), rot=(-2, 0, 0)), 'head': (2, 0, -10), **legs(4)}, 90: {}}, wave=beat(90, 6) + [bob], loop=True)
ATT, HIT = 62, 30
RISE = {'body': dict(loc=(0, .45, .62), rot=(-14, 0, 0)), 'head': (16, 0, -4), **curl(8), **flap(16), **legs(14)}
AIM = {'body': dict(loc=(0, -.30, .80), rot=(-22, 0, 0)), 'head': (34, 0, -4), **curl(-14, 0), **flap(20, 14), **legs(20)}
STAB = {'body': dict(loc=(0, -1.85, -.15), rot=(-34, 0, 0)), 'head': (46, 0, -4), **curl(-8, 0), **flap(-6, 26), **legs(24)}
HELD = {**STAB, 'body': dict(loc=(0, -1.90, -.20), rot=(-36, 0, 0))}
AWAY = {'body': dict(loc=(0, -.70, .55), rot=(6, 0, 0)), 'head': (0, 0, 0), **curl(2), **flap(10)}
fx = {}; HP = A(0, -3.35, 1.10)
for i in range(3):
    show(fx, f'fx_ring{i}', (HIT - 1 + 2 * i, .3, to(HP + A(0, .5 - .3 * i, 0))), (HIT + 4 + 2 * i, 1.0, to(HP + A(0, .3 - .3 * i, 0))), (HIT + 11 + 2 * i, 1.4, to(HP - A(0, .3 * i, 0))), (HIT + 14 + 2 * i, .03, to(HP)))
    show(fx, f'fx_wave{i}', (HIT + 1 + 2 * i, .4, to((0, HP[1], .02))), (HIT + 6 + 2 * i, 1.1, to((0, HP[1], .02))), (HIT + 14 + 2 * i, (1.5, 1.5, .5), to((0, HP[1], .02))), (HIT + 18 + 2 * i, (1.7, 1.7, .03), to((0, HP[1], .02))))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(HP)), (HIT + 7, 1.4, to(HP + A(0, 0, .15))), (HIT + 15, 1.8, to(HP - A(0, 0, .25))), (HIT + 19, .05, to(HP - A(0, 0, .7))))
m.clip('attack', ATT, merged({11: RISE, 14: RISE, 22: AIM, HIT: STAB, HIT + 8: HELD, 50: AWAY}, fx), wave=beat(ATT, 5), hit=HIT)
DEF, GA, GB = 60, 12, 45
FOLD = {'body': dict(loc=(0, .12, .06), rot=(4, 0, 0)), 'head': (-4, 0, 0), **curl(6), **both('wa1', 0, 26, -74), **both('wa2', 0, 8, -32), **both('wb1', 0, 30, -58), **both('wb2', 0, 8, -20), **legs(-12)}
FOL2 = {**FOLD, 'body': dict(loc=(0, .34, .04), rot=(6, 0, 0))}
fx = {}; SPT = A(0, -1.75, 1.75)
show(fx, 'fx_sun', (GA - 2, .2, to(SPT)), (GA + 5, 1.0, to(SPT)), (GB - 2, 1.05, to(SPT)), (GB + 6, 1.35, to(SPT)), (GB + 7, .03, to(SPT)))
show(fx, 'fx_wave1', (8, .5, to((0, 0, .02))), (13, 1.1, to((0, 0, .02))), (21, (1.6, 1.6, .5), to((0, 0, .02))), (25, (1.8, 1.8, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: FOLD, 27: FOLD, 30: FOL2, 37: FOLD, GB: FOLD}, fx), guard=(GA, GB))
SUM = 64
SLEEP = {'body': dict(loc=(0, .0, -.45), rot=(10, 0, 0)), 'head': (22, 0, -6), **curl(-22, -8), **both('wa1', 0, 44, 40), **both('wb1', 0, 44, 30), **legs(-26)}
SOAR = {'body': dict(loc=(0, .0, .40), rot=(-14, 0, 0)), 'head': (14, 0, -6), **curl(4), **flap(18), **legs(8)}
fx = {}
for i in range(2):
    show(fx, f'fx_swirl{i}', (4 + 3 * i, (1, 1, .1), to((0, .2, 0))), (18 + 3 * i, (1.1, 1.1, .8), to((0, .2, 0)), (0, 0, 100)), (32, (1.35, 1.35, 1.1), to((0, .2, 0)), (0, 0, 200)), (45, (2, 2, .05), to((0, .2, 0)), (0, 0, 260)))
m.clip('summon', SUM, merged({0: SLEEP, 13: SLEEP, 34: SOAR, 46: SOAR}, fx), wave=beat(SUM, 5))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=17, yaw=34, pitch=-8, zoom=1.28), ao=0 if '--draft' in sys.argv else .5)
