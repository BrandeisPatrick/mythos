"""Akridos, a temple locust: one long body under two folded cases of papyrus, and a pair of great springing legs."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('akridos', 'Akridos, Herald of the Eighth Plague', deck='Egypt', role='small', attribute='WIND', type='Insect', level=4, atk=1800, defense=1100, accent='#ffc63a', range='melee', reach=3.2,
           lore='It is only the herald. It comes a day early, eats nothing, and asks politely how many fields there are.')
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, .20, .86), (0, -.30, .92), 'root'); m.bone('head', (0, -.52, .96), (0, -.80, 1.0), 'body')
ab = m.chain('ab', [(0, .20, .86), (0, .75, .84), (0, 1.30, .80)], 'body')


def trunk(t):
    lapis(t, .50 + .35 * t.n[:, 2])
    b = t.soft(-t.n[:, 2] + .05); f = (t.s / .135) % 1
    t.paint(t.ramp(f, [(0, SAND0), (.25, SAND1), (1, SAND2)]), b); t.raise_(.009, f * b)
    gold(t, t.soft(t.s - t.L + .13))


m.ringed([(0, -.62, .97), (0, -.35, .95), (0, .05, .88), (0, .50, .85), (0, .95, .83), (0, 1.25, .81), (0, 1.42, .80)], [(.15, .17), (.235, .265), (.245, .255), (.215, .220), (.165, .170), (.090, .095), (.008, .008)], trunk, ['body'] + ab, 28, 6)
# ---- the saddle on its neck carries the collar
sd = ball((.285, .36, .315), 34, 22)
sd.v[:, 2] = np.where(sd.v[:, 2] < 0, sd.v[:, 2] * .80, sd.v[:, 2]); sd.p0 = sd.v.copy()


def saddle(t):
    lapis(t, np.clip(.45 + 1.3 * t.z, 0, 1))
    breastplate(t, (0, -.74, 1.08), .20, .42, 24, 1.0, front=(0, .3, 1), up=(0, 1, 0))
    g = t.soft(.030 - np.abs(t.x)) * t.soft(t.y - .12) * (t.z > 0); gold(t, g); t.raise_(.008, g)


m.add(sd.use('bone').surface('smooth').brush(saddle).move(0, -.32, 1.0), 'body')
m.helm((0, -.74, 1.04), .72, 'head', w=.98, ml=.62, drop=.52, horn=1.15, rise=.62, tips=[(.82, .10, .12), (.74, -.34, -.10)], jaws=.55, spread_=.7, crest=.26, gem=1.05, feel=1.15, eye='#ffe9a0')
for o_, d_, n_, L_, W_, b_ in (((.10, -.46, 1.28), (.62, .72, .42), (.1, -.4, 1), .74, .50, 26), ((.20, -.44, 1.12), (.95, .60, .05), (.6, -.3, .8), .60, .42, 26)):
    plate_(m, o_, d_, n_, L_, W_, 'body', bend=b_, curl=22, mirror=True, thick=.032, stone_=REDS if L_ > .7 else None)
for k, q in (('a', [(.17, -.42, .84), (.60, -.84, 1.02), (.86, -1.18, .46), (.98, -1.34, .0)]), ('b', [(.18, -.10, .80), (.72, .0, .98), (1.00, .06, .42), (1.12, .08, .0)])):
    m.leg(k, q, (.062, .054, .042, .016), sides=12, bandat=.45)
# ---- the springing legs: a thigh like a club, painted with a feather pattern as real locusts wear it
H = [(.20, .22, .82), (.62, .92, 1.46), (.82, 1.34, .56), (.90, 1.68, .0)]


def spring(t):
    L = [np.linalg.norm(A(*b) - A(*a)) for a, b in zip(H[:-1], H[1:])]; z = t.z
    lapis(t, .5 + .3 * t.n[:, 2])
    th = t.soft(z - .12) * t.soft(L[0] * .80 - z)
    u = np.abs(np.arctan2(t.x, t.y)); u = np.minimum(u, pi - u) * .13
    f = ((z + u * 1.1) / .115) % 1; d = (.5 - np.abs(f - .5)) * .115
    k = np.floor((z + u * 1.1) / .115)
    inlay(t, np.minimum(d, .095 - u), THREE, th * t.soft(.105 - u), .013, ((k % 3) + .5) / 3)
    for q in (L[0] - .07, L[0] + .07):
        ridge(t, z - q, .030, .010)
    gold(t, t.soft(z - L[0] - L[1] * .55))


m.leg('h', H, (.120, .066, .044, .012), art=spring, spur=0, sides=18)
g = m.parts[-1]
for g in m.parts[-2:]:                                                       # swell the thigh
    s = g.p0[:, 2]; c = np.exp(-((s - .36) / .20) ** 2)
    a, b = A(*H[0]) * [np.sign(g.v[:, 0].mean()), 1, 1], A(*H[1]) * [np.sign(g.v[:, 0].mean()), 1, 1]
    e = b - a; k = np.clip(((g.v - a) @ e) / (e @ e), 0, 1)[:, None]; ax = a + k * e
    g.v = ax + (g.v - ax) * (1 + .95 * c)[:, None] if True else g.v


sickle(m, [(.62, .96, 1.46), (.78, 1.22, 1.30), (.90, 1.44, 1.04), (.97, 1.56, .74)], [.03, .11, .09, .003], (1, .1, 0), 'lh.L', mirror=True, thick=.045, back=-1)
# ---- the cases: papyrus with a column of signs, folded like a roof; under them two fans, shown only in flight
def leafcase(t):
    e = np.minimum(np.minimum(t.v, t.end - t.v), np.minimum(t.u, t.WL - t.u))
    t.paint(t.ramp(t.v / 1.5, [(0, '#fff0cc'), (.6, '#f0d8a4'), (1, '#d8b276')]))
    column(t, t.u - t.WL * .5, -t.v, .185, t.soft(t.v - .16) * t.soft(t.end - .30 - t.v), '#fff4d8', LAP, 9, .155)
    h = t.soft(t.v - t.end + .28); lapis(dye(t, h), .6 + 0 * t.v); bands(t, t.v, t.end - .16, 1, .034, .012)
    ridge(t, t.v - t.end + .28, .026, .009)
    g = t.soft(.026 - e); gold(t, g); t.raise_(.008, g); t.shade(.4, t.back, '#6a2a3a')


m.wing('case', [(.02, -.06, 1.235), (.14, -.06, 1.20), (.25, -.04, 1.10), (.30, .0, .96)], (0, 3, 5, 6), (1.42, 1.52, 1.48, 1.30), 0, leafcase, down=(0, .985, -.10), split=.6, curve=.05, nv=11, thick=.020)


def fan(t):
    quills(t, t.u, t.v, t.WL / 7, .20, t.end, t.soft(t.v - .20), REDS, GREENS)
    g = t.soft(.21 - t.v); gold(t, g); t.raise_(.006, g)


m.wing('fan', [(.12, .0, 1.12), (.50, .10, 1.24), (.95, .26, 1.26), (1.35, .44, 1.18)], (0, 16, 36, 66), (.95, 1.10, 1.05, .65), 7, fan, down=(0, 1, -.10), thick=.018, nv=8)

for i in range(2):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.62 + .1 * i, .45, .24, 40, i).move(0, 0, .5), f'fx_wave{i}')
    fxbone(m, f'fx_grain{i}'); m.add(grains(13, .38, .028, i + 3).move(0, 0, .5), f'fx_grain{i}')
    fxbone(m, f'fx_arc{i}'); m.add(crescent(.95 + .2 * i, -66, 60, .24, ('#fff2c0', '#ffc34a', '#d2762a'), 36, .85).move(0, 0, .5), f'fx_arc{i}')
fxbone(m, 'fx_sun'); m.add(sunring(.78, .15).move(0, 0, .5), 'fx_sun'); m.add(sunring(.55, .05, al=.75).move(0, 0, .5), 'fx_sun')

shut = both('fan1', 0, 0, 0, scale=.02)
fanned = lambda up=0, k=1.0: {**both('fan1', 0, -up, 0, scale=k), **both('fan2', 0, -up * .5, 0)}
cases = lambda o, r=0: both('case1', r, 0, -o)
m.stance({'head': (-8, 0, 12), **shut})
sway = dict(bones=ab, axis='x', amp=2, cycles=2, lag=.1)
m.clip('idle', 90, {0: {}, 45: {'body': dict(loc=(0, 0, .025), rot=(-1.5, 0, 0)), 'head': (4, 0, -10)}, 90: {}}, wave=[sway], loop=True)
ATT, HIT, D = 62, 29, 2.0
DUCK = {'body': dict(loc=(0, .10, -.22), rot=(-6, 0, 0)), 'head': (4, 0, -6)}
hind = {**both('uh', 60, 0, 0), **both('lh', -46, 0, 0)}
FLY = {'body': dict(loc=(0, -D * .5, 1.05), rot=(-10, 0, 0)), 'head': (8, 0, -6), **cases(44, 12), **fanned(14), **hind, **both('ua', 30, 0, 0), **both('ub', 24, 0, 0)}
KICK = {'body': dict(loc=(0, -D, .46), rot=(22, 0, 0)), 'head': (-16, 0, -6), **cases(50, 18), **fanned(-6), **hind, **both('ua', -58, 0, 0), **both('la', -40, 0, 0), **both('ub', -20, 0, 0)}
LAND = {'body': dict(loc=(0, -D, -.10), rot=(4, 0, 0)), 'head': (-4, 0, -6), **cases(16, 4), **fanned(0, .6)}
HOP = {'body': dict(loc=(0, -D * .45, .50), rot=(-4, 0, 0)), **cases(30, 8), **fanned(12, .9), **both('uh', 24, 0, 0)}
hold = {0: 1, 11: 1, 14: 0, 31: 0, 35: 1, 42: 1, 45: 0, 51: 0, 55: 1}
IK = {k + d: track(hold, {2: (0, 0, 0), 12: (0, 0, 0), 16: (0, -D, 0), 43: (0, -D, 0), 46: (0, 0, 0), 58: (0, 0, 0)}) for k in 'abh' for d in ('.L', '.R')}
fx = {}
HP = A(0, -D - 1.1, .75)
show(fx, 'fx_wave0', (10, .4, to((0, .4, .02))), (13, 1.2, to((0, .4, .02))), (17, (1.7, 1.7, .5), to((0, .4, .02))), (19, (1.9, 1.9, .03), to((0, .4, .02))))
show(fx, 'fx_wave1', (33, .4, to((0, -D, .02))), (37, 1.2, to((0, -D, .02))), (45, (1.7, 1.7, .5), to((0, -D, .02))), (49, (1.9, 1.9, .03), to((0, -D, .02))))
for i in range(2):
    show(fx, f'fx_arc{i}', (HIT - 3 + i, .55, to(HP + A(.3 - .6 * i, .3, .1)), (0, 0, 90)), (HIT + 1 + i, 1.0, to(HP + A(.3 - .6 * i, 0, 0)), (28, 0, 90)), (HIT + 7 + i, 1.06, to(HP + A(.3 - .6 * i, 0, 0)), (46, 0, 90)), (HIT + 11 + i, (1.1, 1.1, .05), to(HP), (50, 0, 90)))
    show(fx, f'fx_grain{i}', (HIT, .4, to(HP)), (HIT + 7, 1.4, to(HP + A(0, 0, .15))), (HIT + 15, 1.8, to(HP - A(0, 0, .2))), (HIT + 19, .05, to(HP - A(0, 0, .6))))
m.clip('attack', ATT, merged({9: DUCK, 12: DUCK, 20: FLY, HIT: KICK, 36: LAND, 42: LAND, 49: HOP, 57: {'body': dict(loc=(0, 0, -.06)), **shut}}, fx), wave=[sway], ik=IK, hit=HIT)
DEF, GA, GB = 58, 11, 44
GUARD = {'body': dict(loc=(0, .10, -.14), rot=(10, 0, 0)), 'head': (-4, 0, -4), **both('case1', 0, 0, -40), **both('fan1', 0, 16, -96), **both('fan2', 0, 6, -30)}
GU2 = {**GUARD, 'body': dict(loc=(0, .24, -.18), rot=(10, 0, 0))}
fx = {}; SPT = A(0, -1.55, 1.0)
show(fx, 'fx_sun', (GA - 2, .2, to(SPT)), (GA + 5, 1.05, to(SPT)), (GB - 2, 1.08, to(SPT)), (GB + 6, 1.4, to(SPT)), (GB + 7, .03, to(SPT)))
show(fx, 'fx_wave0', (8, .5, to((0, .2, .02))), (13, 1.3, to((0, .2, .02))), (21, (1.8, 1.8, .5), to((0, .2, .02))), (25, (2, 2, .03), to((0, .2, .02))))
m.clip('defend', DEF, merged({5: both('fan1', 0, 0, 0, scale=.05), GA: GUARD, 26: GUARD, 29: GU2, 36: GUARD, GB: GUARD, 53: both('fan1', 0, 0, 0, scale=.05)}, fx), guard=(GA, GB))
SUM = 60
DROP = {'body': dict(loc=(0, .35, 1.5), rot=(-8, 0, 0)), 'head': (6, 0, -6), **cases(50, 16), **fanned(24), **both('uh', 40, 0, 0), **both('ua', 20, 0, 0)}
LOWD = {'body': dict(loc=(0, 0, -.24), rot=(4, 0, 0)), 'head': (6, 0, -6), **cases(36, 10), **fanned(-4)}
PROUD = {'body': dict(loc=(0, 0, .08), rot=(-7, 0, 0)), 'head': (6, 0, -6), **cases(34, 8), **fanned(8)}
fx = {}
show(fx, 'fx_wave1', (20, .5, to((0, .2, .02))), (25, 1.6, to((0, .2, .02))), (34, (2.2, 2.2, .5), to((0, .2, .02))), (39, (2.4, 2.4, .03), to((0, .2, .02))))
m.clip('summon', SUM, merged({0: DROP, 10: {**DROP, 'body': dict(loc=(0, .25, 1.1), rot=(-8, 0, 0)), **fanned(-14)}, 21: LOWD, 32: PROUD, 45: PROUD, 54: both('fan1', 0, 0, 0, scale=.05)}, fx), wave=[sway], ik={k + d: {0: 0, 14: 0, 20: 1} for k in 'abh' for d in ('.L', '.R')})

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=21, yaw=42, pitch=-10, zoom=1.20), ao=0 if '--draft' in sys.argv else .5)
