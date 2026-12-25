"""Mantepher, a mantis priest: tall linen-white wing cases like a robe, and two raptor arms striped like the crook of a king, each with a golden sickle."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('mantepher', 'Mantepher, Priest of the Two Crooks', deck='Egypt', role='medium', attribute='WIND', type='Insect', level=5, atk=2100, defense=2000, accent='#ffc63a', range='ranged',
           lore='It has been praying since the third dynasty. Nobody knows what for, but the reeds bow when it is about to finish.')
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, .35, 1.10), (0, .0, 1.16), 'root')
m.bone('chest', (0, .0, 1.16), (0, -.36, 1.92), 'body'); m.bone('head', (0, -.36, 1.92), (0, -.50, 2.30), 'chest')
ab = m.chain('ab', [(0, .35, 1.10), (0, .80, .98), (0, 1.30, .78)], 'body')


def belly(t):                                                               # below, sandstone plates; above, hidden by the robe, lapis
    lapis(t, .55 + .3 * t.n[:, 2])
    b = t.soft(-t.n[:, 2] + .05); f = (t.s / .155) % 1
    t.paint(t.ramp(f, [(0, SAND0), (.25, SAND1), (1, SAND2)]), b); t.raise_(.010, f * b)
    gold(t, t.soft((t.q - .93) * t.L))


m.ringed([(0, -.02, 1.14), (0, .22, 1.13), (0, .55, 1.06), (0, .95, .92), (0, 1.28, .76), (0, 1.44, .66)], [(.14, .15), (.225, .225), (.285, .265), (.245, .225), (.125, .115), (.01, .01)], belly, ['body'] + ab, 30, 6)


def stem(t):                                                                # the long breast: calm lapis, linen bands wound round its foot, the collar on top
    lapis(t, .35 + .6 * t.q)
    w = t.soft((.46 - t.q) * t.L); u = (t.s + .05 * np.sin(np.arctan2(t.x, t.y))) / .115; f = u - np.floor(u)
    t.paint(t.ramp(f, [(0, '#caa676'), (.2, LINEN), (1, '#fff8e8')]), w); t.raise_(.009, f * w)
    ridge(t, (t.q - .47) * t.L, .034, .010)
    v = (.985 - t.q) * t.L; t.r = np.hypot(t.x, t.y)
    collar(t, np.arctan2(t.x, t.y), np.clip(v, .001, .379), .38, t.soft(np.minimum(v, .38 - v)), n=26)


m.ringed([(0, .10, 1.06), (0, -.08, 1.28), (0, -.20, 1.55), (0, -.32, 1.82), (0, -.42, 2.04), (0, -.46, 2.14)], [(.19, .18), (.165, .155), (.135, .125), (.175, .155), (.165, .150), (.09, .09)], stem, ['body', 'chest'], 28, 7, up=(0, 1, 0))
m.helm((0, -.50, 2.28), .80, 'head', w=1.10, ml=.88, drop=.50, horn=1.1, rise=.75, tips=[(.52, .20, .78), (.40, .26, 1.42)], jaws=.30, spread_=.45, crest=.24, feel=1.0)
for k, q in (('b', [(.14, .02, 1.10), (.66, -.30, 1.46), (.92, -.52, .62), (1.02, -.66, .0)]), ('c', [(.16, .28, 1.08), (.66, .46, .96), (.98, .90, .46), (1.12, 1.10, .0)])):
    m.leg(k, q, (.080, .068, .050, .018), sides=14, bandat=.42)

# ---- the arms: coxa, a thick banded fore-arm, and the sickle that folds against it like a raptor's claw
Q = [A(.15, -.30, 1.88), A(.62, -.52, 1.46), A(.66, -1.02, 2.06)]
for sx, d in ((1, '.L'), (-1, '.R')):
    f = A(sx, 1, 1); m.bone('uarm' + d, Q[0] * f, Q[1] * f, 'chest'); m.bone('crook' + d, Q[1] * f, Q[2] * f, 'uarm' + d); m.bone('edge' + d, Q[2] * f, (Q[2] + A(0, -.3, .5)) * f, 'crook' + d)
ck = tube([Q[0], Q[0] * .5 + Q[1] * .5, Q[1], Q[1] * .72 + Q[2] * .28, Q[1] * .35 + Q[2] * .65, Q[2]], [.085, .11, .088, .150, .135, .085], 20, 6, sharp=180); CL = ck.p0[:, 2].max()


def forearm(t):                                                             # stripes at one place only: the thick fore-arm, blue and gold like a king's crook
    s = t.z; lapis(t, .5 + .3 * s / CL); e = .66
    st = t.soft(s - e - .10) * t.soft(CL - .14 - s); f = np.abs(((s - e) / .165) % 1 - .5); g = t.soft((f - .27) * .165) * st; gold(t, g); t.raise_(.010, g)
    c = t.soft(.065 - np.abs(s - e)); gold(t, c); t.raise_(.012, c); gold(t, t.soft(s - CL + .10))


m.add(ck.paint('#ffffff').use('bone').surface('smooth').brush(forearm), bones=['uarm.L', 'crook.L'], power=9, mirror=True)
sickle(m, [(.66, -.98, 2.02), (.72, -1.02, 2.46), (.74, -1.24, 2.86), (.72, -1.66, 3.02), (.66, -2.10, 2.86), (.60, -2.36, 2.48)], [.11, .17, .19, .16, .10, .004], (1, 0, .05), 'edge.L', mirror=True, thick=.075)
for o_, d_, n_, L_, W_, b_ in (((.10, -.26, 1.98), (.95, .45, .35), (0, -.2, 1), .88, .62, 34), ((.14, -.24, 1.80), (1, .45, -.10), (.4, -.2, .9), .72, .52, 32)):
    plate_(m, o_, d_, n_, L_, W_, 'chest', bend=b_, curl=24, mirror=True, thick=.040, stone_=REDS if L_ > .8 else None)


# ---- the robe: two long wing cases of linen white with one column of signs each, wide enough to be a mantle
def robe(t):
    e = np.minimum(np.minimum(t.v, t.end - t.v), np.minimum(t.u, t.WL - t.u))
    t.paint(t.ramp(t.v / 1.6, [(0, '#fff8e8'), (.6, LINEN), (1, '#e0c08c')]))
    pleats(t, t.u, .115, t.soft(t.v - .30) * t.soft(t.end - .34 - t.v), .008)
    plumage(t, t.u, -t.v, .135, 1.3, t.soft(.30 - t.v), rows=[BLUES, GREENS, BLUES])
    ridge(t, t.v - .30, .030, .010)
    c = t.u - t.WL * .50; column(t, c, -t.v, .205, t.soft(t.v - .30) * t.soft(t.end - .34 - t.v), '#ffe9b8', LAP, 6, .175)
    h = t.soft(t.v - t.end + .33); quills(t, t.u, t.v, t.WL / 5, t.end - .33, t.end, h, BLUES, REDS)
    ridge(t, t.v - t.end + .33, .030, .010)
    g = t.soft(.032 - e); gold(t, g); t.raise_(.008, g); t.shade(.45, t.back, '#6a2a3a')


m.wing('case', [(.03, .02, 1.40), (.24, .04, 1.43), (.46, .12, 1.30), (.58, .24, 1.10)], (0, 6, 12, 20), (1.62, 1.78, 1.66, 1.30), 0, robe, down=(0, .93, -.30), split=.6, curve=.17, nv=12, thick=.026)

# ---------------------------------------------------------------- effects
for i in range(3):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.70 + .22 * i, .5, .28, 44, i).move(0, 0, .5), f'fx_wave{i}')
    fxbone(m, f'fx_ring{i}'); m.add(sunring(.50 + .16 * i, .13).move(0, 0, .5), f'fx_ring{i}')
fxbone(m, 'fx_sun'); m.add(sunring(1.05, .18).move(0, 0, .5), 'fx_sun'); m.add(sunring(.76, .06, al=.75).move(0, 0, .5), 'fx_sun')
for i in range(2):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(.95, 1.3, 2.3, .18, 40, phase=pi * i).move(0, 0, .5), f'fx_swirl{i}')
    fxbone(m, f'fx_grain{i}'); m.add(grains(14, .45, .034, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement
arms = lambda up, el, inn=0, ed=0: {**both('uarm', -up, 0, inn), **both('crook', -el, 0, 0), **both('edge', -ed, 0, 0)}
case = lambda o, r=0: {**both('case1', r, 0, -o), **both('case2', 0, 0, -o * .3)}   # opens like a fan
m.stance({'head': (-4, 0, 14), 'chest': (6, 0, -10), 'uarm.L': (-14, 0, 6), 'uarm.R': (10, 0, 4), 'crook.R': (12, 0, 0), 'edge.L': (-10, 0, 0), **case(36, 0)})
sway = dict(bones=ab, axis='x', amp=2.5, cycles=1, lag=.15)
m.clip('idle', 100, {0: {}, 50: {'body': dict(loc=(0, 0, .02)), 'chest': (3, 0, -3), 'head': (-2, 0, -10), **arms(-4, 5), **case(5)}, 100: {}}, wave=[sway], loop=True)
ATT, HIT = 76, 42
LIFT = {'body': dict(loc=(0, .10, .04), rot=(-6, 0, 0)), 'chest': (-14, 0, 0), 'head': (12, 0, -6), **arms(44, 6, -6, -30), **case(14, 14)}
CROSS = {'body': dict(loc=(0, -.10, -.06), rot=(4, 0, 0)), 'chest': (16, 0, 0), 'head': (-16, 0, -6), **arms(-6, -44, -20), **case(-28, 0)}
SEND = {'body': dict(loc=(0, -.24, -.04), rot=(8, 0, 0)), 'chest': (20, 0, 0), 'head': (-24, 0, -6), **arms(18, -50, 10, 34), **case(24, 20)}
fx = {}
T_ = A(0, -6.2, 0); SU = A(0, -1.75, 1.95)
show(fx, 'fx_sun', (16, .1, to((0, -1.2, 2.75))), (24, .62, to((0, -1.25, 2.75))), (31, .75, to(SU)), (34, .8, to(SU)), (HIT, 1.35, to(T_ + A(0, 0, 1.45))), (HIT + 9, 1.7, to(T_ + A(0, 0, 1.45))), (HIT + 13, .03, to(T_)))
for i in range(3):
    p = SU + (T_ + A(0, 0, 1.45) - SU) * (.15 + .28 * i)
    show(fx, f'fx_ring{i}', (35 + 2 * i, .3, to(p)), (39 + 2 * i, 1.1, to(p)), (46 + 2 * i, 1.4, to(p)), (49 + 2 * i, .03, to(p)))
    show(fx, f'fx_wave{i}', (HIT + 2 * i, .4, to(T_)), (HIT + 6 + 2 * i, 1.1, to(T_)), (HIT + 14 + 2 * i, (1.6, 1.6, .5), to(T_)), (HIT + 18 + 2 * i, (1.8, 1.8, .03), to(T_)))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(T_ + A(0, 0, 1))), (HIT + 8, 1.5, to(T_ + A(0, 0, 1.5))), (HIT + 17, 1.9, to(T_ + A(0, 0, .9))), (HIT + 21, .05, to(T_)))
m.clip('attack', ATT, merged({14: LIFT, 22: LIFT, 30: CROSS, 33: CROSS, 38: SEND, 54: SEND}, fx), wave=[sway], hit=HIT)
DEF, GA, GB = 64, 13, 48
WARD = {'body': dict(loc=(0, .16, -.12), rot=(-2, 0, 0)), 'chest': (4, 0, 0), 'head': (-4, 0, -4), **arms(6, -6, -30, 10), **case(18, 8)}
WAR2 = {**WARD, 'body': dict(loc=(0, .30, -.18), rot=(-2, 0, 0))}
fx = {}
SPT = A(0, -2.05, 1.65)
show(fx, 'fx_sun', (GA - 2, .2, to(SPT)), (GA + 5, 1.0, to(SPT)), (GB - 2, 1.05, to(SPT)), (GB + 6, 1.35, to(SPT)), (GB + 7, .03, to(SPT)))
show(fx, 'fx_wave1', (8, .5, to((0, .2, .02))), (14, 1.2, to((0, .2, .02))), (22, (1.6, 1.6, .5), to((0, .2, .02))), (26, (1.8, 1.8, .03), to((0, .2, .02))))
m.clip('defend', DEF, merged({GA: WARD, 28: WARD, 31: WAR2, 39: WARD, GB: WARD}, fx), guard=(GA, GB))
SUM = 66
BOWED = {'body': dict(loc=(0, .10, -.34), rot=(6, 0, 0)), 'chest': (40, 0, 0), 'head': (18, 0, -8), **arms(30, 10, -10, 20), **case(-34, 0)}
OPEN = {'body': dict(loc=(0, .0, .07), rot=(-5, 0, 0)), 'chest': (-12, 0, 0), 'head': (12, 0, -8), **arms(40, -6, 22), **case(22, 22)}
fx = {}
for i in range(2):
    show(fx, f'fx_swirl{i}', (4 + 3 * i, (1.2, 1.2, .1), to((0, .3, 0))), (18 + 3 * i, (1.2, 1.2, .8), to((0, .3, 0)), (0, 0, 100)), (33, (1.4, 1.4, 1), to((0, .3, 0)), (0, 0, 200)), (45, (2, 2, .05), to((0, .3, 0)), (0, 0, 260)))
m.clip('summon', SUM, merged({0: BOWED, 15: BOWED, 35: OPEN, 48: OPEN}, fx), wave=[sway])

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=48, yaw=46, pitch=-9, zoom=1.24), ao=0 if '--draft' in sys.argv else .5)
