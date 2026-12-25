"""Khepharon, the scarab that became king: a reared beetle with a death mask, his wing cases open like a mantle, jewelled wings, and the sun between two horns."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('khepharon', 'Khepharon, Pharaoh Beneath the Sand', deck='Egypt', role='boss', attribute='LIGHT', type='Insect', level=8, atk=3000, defense=2500, accent='#ffc63a', range='ranged',
           lore='They buried a king and sealed the door. What opened it again from the inside had kept the mask, the beard and the opinion that the sun belongs to it.')
HD = A(0, -.62, 2.84); MK = 1.52
m.bone('root', (0, 0, 0), (0, 0, .4)); m.bone('body', (0, .50, 1.10), (0, .05, 1.90), 'root'); m.bone('chest', (0, .05, 1.90), (0, -.30, 2.50), 'body'); m.bone('head', (0, -.30, 2.50), HD + A(0, 0, .5), 'chest')
bd = beast([ball((.68, .66, 1.02), 40, 28).rot(-24, 0, 0).move(0, .42, 1.22), ball((.74, .56, .56), 36, 24).move(0, -.02, 2.04), ball((.40, .36, .40), 24, 18).move(0, -.26, 2.42)], .055, 8, 9000)


def torso(t):
    x, y, z = t.wx, t.wy, t.wz
    lapis(t, np.clip(.10 + (z - .2) / 2.4 * .8 + .12 * t.n[:, 2], 0, 1))
    # belly plates of sandstone with one column of signs, shoulders calm
    fr = -t.n[:, 1]
    b = t.soft(.50 - .10 * np.abs(z - 1.2) - np.abs(x)) * t.soft(fr - .25) * t.soft(1.86 - z)
    f = (z / .27) % 1; t.paint(t.ramp(f, [(0, '#0a1440'), (.22, LAP0), (1, LAP)]), b); t.raise_(.016, f * b)
    ed = np.abs(np.abs(x) - .50 + .10 * np.abs(z - 1.2)); ridge(t, ed, .046, .014, t.soft(fr - .25) * t.soft(1.86 - z))
    gold(t, b * t.soft(.075 - np.abs(x)) * t.soft(f * .27 - .05)); ridge(t, np.abs(x) - .085, .022, .010, b)
    breastplate(t, (0, -.42, 2.62), .30, .66, 30, 1.0)
    t.shade(.4, t.hollow, '#1a0a40')


m.add(bd.brush(torso), bones=['body', 'chest'], power=5)
royal(m, HD, MK)

# ---- horns that hold the sun
hp = [(.22, -.50, 3.28), (.62, -.38, 3.38), (.92, -.30, 3.78), (.90, -.34, 4.32), (.66, -.44, 4.74)]
hn = tube(hp, [.12, .135, .11, .07, .006], 22, 7, sharp=180); HL = hn.p0[:, 2].max()
m.add(hn.paint('#ffffff').use('bone').surface('smooth').brush(lambda t: (t.paint(t.ramp(t.z / HL, [(0, LAP0), (.45, LAP), (.62, GOLD1), (1, GOLD2)])), [ridge(t, t.z - q * HL, .05, .014) for q in (.12, .24, .52)])), 'head', mirror=True)
SUNR = .43; SC = A(0, -.42, 3.90)
m.bone('sun', SC, SC + A(0, 0, .3), 'head')
sn = lathe([(0, -.085), (SUNR * .5, -.085), (SUNR * .84, -.085), (SUNR * .96, -.06), (SUNR, 0), (SUNR * .96, .06), (SUNR * .84, .085), (SUNR * .5, .085), (0, .085)], 48, 1, 180).rot(90, 0, 0)
m.add(sn.use('bone').surface('smooth').brush(lambda t: sun(t, np.hypot(t.x, t.y), SUNR)).move(*SC), 'sun')
for sy in (1, -1):
    m.add(lathe([(0, 0), (SUNR * .30, 0), (SUNR * .44, -.0), (SUNR * .40, .03), (0, .045)], 32, 1, 180).rot(90 * sy, 0, 0).move(*(SC + A(0, -.088 * sy, 0))).paint('#ffb84a').use('glow:#ffb84a'), 'sun')


# ---- the wing cases, opened: a mantle of lapis that stands out from the shoulders
def mantle(t):
    e = np.minimum(np.minimum(t.v, t.end - t.v), np.minimum(t.u, t.WL - t.u))
    lapis(t, 1 - .8 * t.v / 2.2)
    f = t.u / .20; g = np.abs(f - np.floor(f) - .5)
    gr = t.soft(.018 - (.5 - g) * .20) * t.soft(t.v - .72) * t.soft(t.end - .12 - t.v); t.shade(.65, gr, '#0a0a3a'); t.raise_(-.014, gr)
    plumage(t, t.u, -t.v, .20, 1.3, t.soft(.66 - t.v), rows=[GREENS, REDS, BLUES, GREENS])
    ridge(t, t.v - .66, .050, .016)
    gg = t.soft(.065 - e); gold(t, gg); t.raise_(.014, t.soft(.065 - e, .015))
    t.paint(t.ramp(t.v / 2.2, [(0, '#a83a1c'), (1, CARN0)]), t.back * t.soft(e - .065))


m.wing('case', [(.16, .30, 2.42), (.52, .34, 2.44), (.92, .42, 2.22), (1.14, .56, 1.86)], (0, 8, 14, 22), (2.05, 2.30, 2.10, 1.50), 0, mantle, parent='chest', down=(0, .60, -.80), split=.6, curve=.46, nv=14, thick=.05)


# ---- the wings: nine broad feathers each
def pinion(t):
    top = .42 * t.end; low = t.soft(t.v - top)
    quills(t, t.u, t.v, t.WL / 9, top, t.end, low, BLUES, GREENS)
    plumage(t, t.u, -t.v, .235, 1.3, 1 - low, rows=[REDS, BLUES, GREENS])
    ridge(t, t.v - top, .050, .016)
    n = t.soft(.085 - t.v); gold(t, n); t.raise_(.016, n)


m.wing('wing', [(.36, .24, 2.40), (.88, .40, 2.90), (1.50, .62, 3.12), (2.05, .86, 2.96)], (0, 14, 34, 66), (1.25, 1.65, 1.80, 1.15), 9, pinion, parent='chest', down=(0, .72, -.70), thick=.05, split=.45, curve=.12, nv=11)

# ---- legs: four carry him, two are raised to receive
m.leg('b', [(.62, .10, 1.26), (1.30, -.42, 1.62), (1.52, -.72, .62), (1.62, -.92, .0)], (.165, .135, .100, .035), sides=16)
m.leg('c', [(.62, .72, .92), (1.24, 1.20, 1.24), (1.50, 1.62, .50), (1.60, 1.84, .0)], (.170, .140, .100, .035), sides=16)
m.leg('a', [(.62, -.20, 2.16), (1.22, -.42, 1.72), (1.28, -1.02, 2.00), (1.28, -1.24, 2.16)], (.165, .150, .135, .100), parent='chest', plant=False, sides=16)
# his fore-legs end in the sickle blades of a king; over the shoulders three shells of armour on each side, a red stone on the breast
sickle(m, [(1.29, -1.10, 2.04), (1.34, -1.34, 2.46), (1.30, -1.66, 2.82), (1.16, -2.08, 2.98), (.98, -2.52, 2.86)], [.13, .20, .22, .15, .006], (1, 0, .1), 'fa.L', mirror=True, thick=.085)
for o_, d_, n_, L_, W_, b_, c_ in (((.40, -.12, 2.52), (1, .06, .42), (-.3, -.25, 1), 1.18, .84, 30, 24), ((.50, -.16, 2.34), (1, -.02, .02), (.1, -.35, 1), 1.02, .76, 34, 18), ((.52, -.20, 2.14), (1, -.10, -.42), (.5, -.45, .8), .84, .64, 30, 14)):
    plate_(m, o_, d_, n_, L_, W_, 'chest', bend=b_, curl=c_, mirror=True, thick=.055, stone_=REDS if L_ > 1.1 else None)
GEM = A(0, -.665, 1.80)
m.add(lathe([(0, -.05), (.20, -.05), (.235, 0), (.215, .045), (.17, .05), (0, .02)], 30, 2, 180).aim(GEM, (0, -1, .28), UP).use('metal').surface('smooth').brush(lambda t: gold(t)), 'chest')
facets(m, GEM + A(0, -.035, .01), (.165, .075, .165), 'chest', (CARN0, CARN, CARN2), 12, 6)

# ---------------------------------------------------------------- effects
for i in range(4):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.95 + .30 * i, .7, .44, 48, i).move(0, 0, .5), f'fx_wave{i}')
for i in range(3):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(1.25 - .12 * i, 1.35, 3.0, .26, 48, phase=2.1 * i).move(0, 0, .5), f'fx_swirl{i}')
fxbone(m, 'fx_sun'); m.add(sunring(1.35, .26).move(0, 0, .5), 'fx_sun'); m.add(sunring(.95, .08, al=.75).move(0, 0, .5), 'fx_sun')
for i in range(14):
    a = 2 * pi * i / 14; P_ = np.array([(1.42 * cos(a) * k, 0, 1.42 * sin(a) * k) for k in (1.0, 1.06, 1.12, 1.18)])
    c = cord(P_, np.tile(FRONT, (4, 1)), .032, .3, False, None, '#fff2c0', 4, 'fx'); c.col[:, 3] = .9; c.sharp = 180; m.add(c.move(0, 0, .5), 'fx_sun')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(18, .70, .052, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement
wings = lambda up=0, back=0: {**both('wing1', 0, -up, back), **both('wing2', 0, -up * .4, back * .4)}
cases = lambda o, r=0: {**both('case1', r, 0, -o), **both('case2', 0, 0, -o * .3)}
arms = lambda up, el, w=0: {**both('ua', -up, 0, w), **both('la', -el, 0, 0)}
m.stance({'head': (-6, 0, 8), 'chest': (4, 0, -4), 'ua.L': (-10, 0, 8), 'la.L': (-4, 0, 0), 'ua.R': (-26, 0, 6), 'la.R': (-14, 0, 0), **wings(46, -20), **cases(10)})
m.clip('idle', 110, {0: {}, 55: {'body': dict(loc=(0, 0, .03)), 'chest': (-2, 0, -2), 'head': (2, 0, -9), **wings(5, 3), **cases(4), **arms(5, 4)}, 110: {}}, loop=True)
ATT, HIT = 88, 48
CALL = {'body': dict(loc=(0, .10, .10), rot=(-7, 0, 0)), 'chest': (-8, 0, 0), 'head': (4, 0, -6), **wings(10, 6), **cases(20, 8), **arms(26, 4, -14)}
JUDGE = {'body': dict(loc=(0, -.22, -.10), rot=(9, 0, 0)), 'chest': (10, 0, 0), 'head': (-8, 0, -6), **wings(-50, 0), **cases(2, -4), **arms(6, -26, -10)}
fx = {}
T_ = A(0, -5.2, 0)
for i in range(3):
    f0 = 34 + 2 * i
    show(fx, f'fx_swirl{i}', (f0, (1.2, 1.2, .1), to(T_)), (f0 + 9, (1, 1, 1), to(T_), (0, 0, 80)), (HIT + 10, (1.05, 1.05, .85), to(T_), (0, 0, 150)), (HIT + 19, (1.6, 1.6, .05), to(T_), (0, 0, 210)))
show(fx, 'fx_sun', (14, .1, to(SC + A(0, -.1, 0))), (24, .70, to(SC + A(0, -.1, .1))), (32, .78, to(SC + A(0, -.5, .2)), (0, 25, 0)), (HIT, 1.1, to(T_ + A(0, .4, 1.7)), (0, 70, 0)), (HIT + 12, 1.35, to(T_ + A(0, .4, 1.7)), (0, 90, 0)), (HIT + 17, .03, to(T_)))
for i in range(4):
    show(fx, f'fx_wave{i}', (HIT + 2 * i, .4, to(T_)), (HIT + 6 + 2 * i, 1.0, to(T_)), (HIT + 16 + 2 * i, (1.5, 1.5, .5), to(T_)), (HIT + 21 + 2 * i, (1.7, 1.7, .03), to(T_)))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(T_ + A(0, 0, 1))), (HIT + 9, 1.5, to(T_ + A(0, 0, 1.7))), (HIT + 20, 1.9, to(T_ + A(0, 0, 1))), (HIT + 25, .05, to(T_)))
m.clip('attack', ATT, merged({15: CALL, 30: CALL, 42: JUDGE, 62: JUDGE}, fx), hit=HIT)
DEF, GA, GB = 68, 14, 51
COVER = {'body': dict(loc=(0, .14, -.18), rot=(2, 0, 0)), 'chest': (4, 0, 0), 'head': (-4, 0, -4), **both('wing1', 0, 78, -62), **both('wing2', 0, 10, -40), **cases(6), **arms(6, 10, -14)}
COV2 = {**COVER, 'body': dict(loc=(0, .30, -.26), rot=(2, 0, 0))}
fx = {}
SPT = A(0, -2.45, 1.95)
show(fx, 'fx_sun', (GA - 1, .3, to(SPT), (0, 0, 0)), (GA + 6, 1.05, to(SPT), (0, 12, 0)), (GB - 2, 1.08, to(SPT), (0, 45, 0)), (GB + 7, 1.35, to(SPT), (0, 52, 0)), (GB + 8, .03, to(SPT)))
show(fx, 'fx_wave2', (8, .5, to((0, 0, .02))), (15, 1.4, to((0, 0, .02))), (25, (1.8, 1.8, .5), to((0, 0, .02))), (29, (2, 2, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: COVER, 29: COVER, 32: COV2, 40: COVER, GB: COVER}, fx), guard=(GA, GB))
SUM = 66
TOMB = {'body': dict(loc=(0, .10, -.55), rot=(8, 0, 0)), 'chest': (16, 0, 0), 'head': (14, 0, -6), **both('wing1', 0, 86, 80), **both('wing2', 0, 10, 40), **cases(-14, -6), **arms(-24, 34, -26)}
RISEN = {'body': dict(loc=(0, .0, .12), rot=(-6, 0, 0)), 'chest': (-7, 0, 0), 'head': (3, 0, -6), **wings(8, -4), **cases(22, 8), **arms(26, 6, 26)}
fx = {}
for i in range(3):
    show(fx, f'fx_swirl{i}', (3 + 3 * i, (1.5, 1.5, .1), to((0, .3, 0))), (17 + 3 * i, (1.5, 1.5, .9), to((0, .3, 0)), (0, 0, 100)), (34, (1.8, 1.8, 1.1), to((0, .3, 0)), (0, 0, 200)), (47, (2.5, 2.5, .05), to((0, .3, 0)), (0, 0, 260)))
show(fx, 'fx_wave3', (26, .6, to((0, 0, .02))), (34, 1.4, to((0, 0, .02))), (45, (1.9, 1.9, .5), to((0, 0, .02))), (50, (2.1, 2.1, .03), to((0, 0, .02))))
m.clip('summon', SUM, merged({0: TOMB, 15: TOMB, 36: RISEN, 49: RISEN}, fx))

grow(m, 1.2)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=26, pitch=-8, zoom=1.22), ao=0 if '--draft' in sys.argv else .5)
