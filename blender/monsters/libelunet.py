"""Libelunet, a dragonfly of the Nile: a long banded body and four long wings of inlaid glass, laid out flat like a cross."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('libelunet', 'Libelunet, Lamp of the Black River', deck='Egypt', role='medium', attribute='WATER', type='Insect', level=5, atk=2200, defense=1700, accent='#5fe0cc', range='ranged',
           lore='The ferrymen follow it at night. It has never told them that it is only following the ferry.')
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, .05, 1.42), (0, -.40, 1.46), 'root'); m.bone('head', (0, -.52, 1.48), (0, -.85, 1.50), 'body')
th = beast([ball((.29, .42, .33), 32, 22).move(0, -.16, 1.44), ball((.19, .18, .20), 20, 14).move(0, -.50, 1.47)], .028, 6, 3600)


def thorax(t):
    lapis(t, np.clip(.45 + .45 * t.n[:, 2], 0, 1))
    breastplate(t, (0, -.60, 1.52), .16, .38, 24, 1.0, front=(0, .4, 1), up=(0, 1, .2))
    t.shade(.4, t.hollow, '#1a0a40')


m.add(th.brush(thorax), 'body')
m.helm((0, -.74, 1.48), .80, 'head', w=1.02, ml=.80, drop=.34, horn=1.05, rise=.36, tips=[(.62, .30, .30), (.74, .62, .22)], jaws=.80, spread_=.8, crest=0, gem=1.5, feel=0, eye='#ffe9a0')
for o_, d_, n_, L_, W_, b_ in (((.10, -.44, 1.72), (.72, .72, .30), (.1, -.3, 1), .74, .50, 24), ((.18, -.42, 1.58), (.95, .60, -.05), (.6, -.3, .8), .60, .44, 26)):
    plate_(m, o_, d_, n_, L_, W_, 'body', bend=b_, curl=20, mirror=True, thick=.034, stone_=REDS if L_ > .7 else None)
AP = [(0, .18, 1.44), (0, .40, 1.45), (0, .75, 1.44), (0, 1.15, 1.42), (0, 1.55, 1.41), (0, 1.95, 1.43), (0, 2.18, 1.47)]
ab = m.chain('ab', [AP[0], AP[2], AP[3], AP[4], AP[6]], 'body')


def reedtail(t):                                                            # painted like a papyrus stem: long calm links, gold at each knot, a lotus at the end
    k = t.q * 7; f = np.abs(k - np.round(k)) * t.L / 7
    lapis(t, .62 + .25 * t.n[:, 2])
    n = np.round(k); on = (n > 0) & (n < 6)
    gold(t, t.soft(.030 - f) * on); t.raise_(.010, t.soft(.030 - f, .01) * on)
    d = .052 - np.hypot(np.arctan2(t.y, t.x) * .10, (k - np.floor(k) - .5) * t.L / 7 * .55)
    d2 = .052 - np.hypot(np.arctan2(t.y, -t.x) * .10, (k - np.floor(k) - .5) * t.L / 7 * .55)
    for q in (d, d2):
        inlay(t, q, GREENS, t.soft(q + .012) * (k > 1) * (k < 6), .012)
    z = t.soft((t.q - .875) * t.L); a = np.arctan2(t.y, t.x) / (2 * pi) * 8
    inlay(t, np.minimum((.5 - np.abs(a - np.floor(a) - .5)) * .115, (t.q - .885) * t.L), [GREENS, REDS], z, .012, ((np.floor(a) % 2) + .5) / 2)


m.ringed(AP, [(.17, .17), (.205, .210), (.160, .165), (.140, .145), (.136, .140), (.205, .175), (.012, .012)], reedtail, ['body'] + ab, 24, 7, bead=.10, segs=7)
sickle(m, [(.07, 2.02, 1.45), (.30, 2.20, 1.47), (.36, 2.52, 1.48), (.10, 2.90, 1.46)], [.05, .10, .10, .003], (0, 0, 1), ab[-1], mirror=True, thick=.055)      # the tail ends in a pair of blades
for k, q in (('a', [(.14, -.38, 1.24), (.34, -.66, 1.10), (.30, -.82, .84), (.24, -.92, .68)]), ('b', [(.17, -.20, 1.20), (.42, -.30, 1.00), (.42, -.42, .70), (.34, -.52, .52)]), ('c', [(.16, .0, 1.20), (.42, .16, .98), (.46, .24, .64), (.40, .22, .44)])):
    m.leg(k, q, (.046, .040, .032, .012), plant=False, sides=10, bandat=.4)


def glass(t):                                                               # two rows of long panes, one stone near the tip as real dragonflies have it
    e = np.minimum(np.minimum(t.v, t.end - t.v), np.minimum(t.u, t.WL - t.u)); f = t.v / np.maximum(t.end, .05)
    w = t.WL / 9; row = f > .46; x = t.u / w + row * .5; c = np.floor(x)
    d = np.minimum(np.minimum((.5 - np.abs(x - c - .5)) * w, np.where(row, f - .46, .46 - f) * t.end), e - .018)
    k = t.u / t.WL
    inlay(t, d, [(TURQ0, TURQ, TURQ2), (LAP0, LAP, LAP2), (LAP, LAP2, LAP3)], 1., .015, np.where(row, .5, np.where(c % 3 == 1, .9, .1)))
    s_ = t.soft(.055 - np.abs(t.u - t.WL * .82)) * t.soft(.20 - t.v); inlay(t, np.minimum(.055 - np.abs(t.u - t.WL * .82), np.minimum(t.v - .02, .20 - t.v)), REDS, s_, .014)
    g = t.soft(.026 - e); gold(t, g); t.raise_(.007, g); n = t.soft(.045 - t.v); gold(t, n); t.raise_(.009, n)


m.wing('wa', [(.16, -.30, 1.70), (.75, -.36, 1.92), (1.40, -.16, 2.02), (1.95, .14, 1.98)], (0, 4, 10, 40), (.34, .54, .60, .48, .14), 0, glass, down=(0, .95, -.30), thick=.020, curve=.03, nv=8, wide=.78)
m.wing('wb', [(.16, .02, 1.68), (.70, .26, 1.84), (1.28, .60, 1.88), (1.78, 1.00, 1.80)], (0, 4, 10, 40), (.42, .66, .66, .50, .14), 0, glass, down=(0, .95, -.30), thick=.020, curve=.03, nv=8, wide=.78)

fxbone(m, 'fx_orb'); m.add(ball(.16, 20, 14).move(0, 0, .5).paint('#e8fff0', alpha=.95).use('fx'), 'fx_orb'); m.add(ball(.25, 20, 14).move(0, 0, .5).paint('#4fd8c4', alpha=.38).use('fx'), 'fx_orb')
for i in range(3):
    fxbone(m, f'fx_ring{i}'); m.add(sunring(.42 + .16 * i, .12, cols=('#d8fff0', '#3fc8b4')).move(0, 0, .5), f'fx_ring{i}')
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.70 + .2 * i, .5, .26, 44, i).move(0, 0, .5), f'fx_wave{i}')
fxbone(m, 'fx_sun'); m.add(sunring(.95, .17).move(0, 0, .5), 'fx_sun'); m.add(sunring(.68, .06, al=.75).move(0, 0, .5), 'fx_sun')
for i in range(2):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(.95, 1.3, 1.9, .16, 40, phase=pi * i).move(0, 0, .5), f'fx_swirl{i}')
    fxbone(m, f'fx_grain{i}'); m.add(grains(14, .42, .032, i + 3).move(0, 0, .5), f'fx_grain{i}')
flap = lambda a, b=0: {**both('wa1', 0, -a, b), **both('wa2', 0, -a * .3, 0), **both('wb1', 0, -a, b), **both('wb2', 0, -a * .3, 0)}
curl = lambda a: {n: (a, 0, 0) for n in ab}
legs = lambda a: {**both('ua', a, 0, 0), **both('ub', a, 0, 0), **both('uc', a, 0, 0)}
beat = lambda n, amp=9: [dict(bones=[w + d], axis='y', amp=amp * (-1 if d == '.L' else 1), cycles=n, phase=p, lag=0) for w, p in (('wa1', 0), ('wb1', -.5)) for d in ('.L', '.R')]
m.stance({'body': dict(rot=(12, 20, -8), loc=(0, 0, .12)), 'head': (-14, 0, 12), **flap(8), **curl(13)})
tail = dict(bones=ab, axis='x', amp=2.5, cycles=1, lag=.10)
m.clip('idle', 90, {0: {}, 45: {'body': dict(loc=(0, .03, .10), rot=(-2, 0, -4)), 'head': (2, 0, -12)}, 90: {}}, wave=beat(6) + [tail], loop=True)
ATT, HIT = 70, 40
GATHER = {'body': dict(loc=(0, .40, .45), rot=(-20, 0, 0)), 'head': (20, 0, -8), **flap(24, 10), **curl(-9), **legs(12)}
CAST = {'body': dict(loc=(0, -.45, .10), rot=(16, 0, 0)), 'head': (-14, 0, -8), **flap(-8, -30), **curl(5), **legs(-10)}
fx = {}; MO = A(0, -1.65, 1.62); T_ = A(0, -6.2, 1.35)
show(fx, 'fx_orb', (13, .1, to((0, -.95, 2.10))), (22, .85, to((0, -.98, 2.15))), (27, .95, to((0, -1.0, 2.10))), (31, 1.0, to(MO)), (HIT, 1.4, to(T_)), (HIT + 4, 1.8, to(T_)), (HIT + 7, .05, to(T_)))
for i in range(3):
    p = MO + (T_ - MO) * (.10 + .28 * i)
    show(fx, f'fx_ring{i}', (31 + 2 * i, .3, to(p)), (36 + 2 * i, 1.0, to(p)), (43 + 2 * i, 1.4, to(p)), (46 + 2 * i, .03, to(p)))
    show(fx, f'fx_wave{i}', (HIT + 2 * i, .4, to(T_ * [1, 1, 0])), (HIT + 6 + 2 * i, 1.1, to(T_ * [1, 1, 0])), (HIT + 14 + 2 * i, (1.5, 1.5, .5), to(T_ * [1, 1, 0])), (HIT + 18 + 2 * i, (1.7, 1.7, .03), to(T_ * [1, 1, 0])))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(T_)), (HIT + 8, 1.5, to(T_ + A(0, 0, .2))), (HIT + 17, 1.9, to(T_ - A(0, 0, .4))), (HIT + 21, .05, to(T_ - A(0, 0, .9))))
m.clip('attack', ATT, merged({16: GATHER, 26: GATHER, 32: CAST, 48: CAST}, fx), wave=beat(5, 7) + [tail], hit=HIT)
DEF, GA, GB = 60, 12, 45
FOLD = {'body': dict(loc=(0, .25, -.05), rot=(-10, 0, 0)), 'head': (10, 0, -6), **both('wa1', 0, 24, -72), **both('wa2', 0, 6, -30), **both('wb1', 0, 30, -96), **both('wb2', 0, 8, -34), **curl(-5)}
FOL2 = {**FOLD, 'body': dict(loc=(0, .45, -.08), rot=(-12, 0, 0))}
fx = {}; SPT = A(0, -1.75, 1.45)
show(fx, 'fx_sun', (GA - 2, .2, to(SPT)), (GA + 5, 1.0, to(SPT)), (GB - 2, 1.05, to(SPT)), (GB + 6, 1.35, to(SPT)), (GB + 7, .03, to(SPT)))
show(fx, 'fx_wave1', (8, .5, to((0, 0, .02))), (13, 1.1, to((0, 0, .02))), (21, (1.6, 1.6, .5), to((0, 0, .02))), (25, (1.8, 1.8, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: FOLD, 27: FOLD, 30: FOL2, 37: FOLD, GB: FOLD}, fx), guard=(GA, GB))
SUM = 62
LOW = {'body': dict(loc=(0, .2, -.72), rot=(6, 0, 0)), 'head': (16, 0, -8), **both('wa1', 0, 14, 62), **both('wb1', 0, 14, 40), **curl(-4), **legs(-20)}
HIGH = {'body': dict(loc=(0, .0, .50), rot=(-16, 0, 10)), 'head': (14, 0, -8), **flap(18), **curl(-7)}
fx = {}
for i in range(2):
    show(fx, f'fx_swirl{i}', (4 + 3 * i, (1, 1, .1), to((0, .1, 0))), (17 + 3 * i, (1.1, 1.1, .8), to((0, .1, 0)), (0, 0, 100)), (31, (1.35, 1.35, 1.1), to((0, .1, 0)), (0, 0, 200)), (43, (2, 2, .05), to((0, .1, 0)), (0, 0, 260)))
m.clip('summon', SUM, merged({0: LOW, 13: LOW, 33: HIGH, 45: HIGH}, fx), wave=beat(5, 8) + [tail])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=36, pitch=-9, zoom=1.34), ao=0 if '--draft' in sys.argv else .5)
