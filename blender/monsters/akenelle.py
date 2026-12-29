"""Akenelle, a seed that would not wait to be planted: somebody looks out of the crack in its shell, it walks on its own roots, and one leaf carries a drop of dew.
Its two leaves are its rotor: it whirrs up, sails straight over him and comes down on his head."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from small import *

m = Wyrm('akenelle', 'Akenelle, the Restless Seed', deck='Garden', role='small', attribute='EARTH', type='Plant', level=4, atk=1500, defense=1700, accent='#7ac04a', range='melee', reach=3.0,
         lore='It has been offered eleven pots, a meadow and a view. It says it is only looking.')
BR, BR_D, BR_L, GR, GR_L, YE = '#8a5428', '#43230f', '#c98a48', '#2f7a3a', '#8fd05a', '#f2b030'
Z0 = .34; ZT = Z0 + 1.02
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', (0, 0, Z0), (0, 0, Z0 + .4), 'root'); m.bone('rotor', (0, 0, ZT + .10), (0, 0, ZT + .40), 'body')
for s_, q in (('.L', 1), ('.R', -1)): m.bone('leaf' + s_, (0, 0, ZT + .32), (q * .3, 0, ZT + .45), 'rotor')


def hull(t):
    a = np.arctan2(t.x, -t.y); z = t.z; f = np.abs(((a / (2 * pi) * 7 + .5) % 1) - .5) * 2
    t.paint(t.ramp(z, [(0, BR_D), (.5, BR), (1.1, BR_L)])); k = t.soft(.20 - f, .08); t.paint(YE, k * .8); t.raise_(-.014 * k)
    w = .30 * np.clip(1 - np.abs((z - .62) / .30) ** 1.8, 0, 1) + .030 * sin(z * 46) + .018 * sin(z * 23 + 1)      # the shell has burst open in front
    d = (w * 1.25 - np.abs(np.arctan2(sin(a), cos(a)))) * .45 * (np.abs(z - .62) < .31) - 1 * (np.abs(z - .62) >= .31)
    t.paint('#f0cf8a', t.soft(d + .030, .006)); t.paint('#1c2c14', t.soft(d, .006)); t.raise_(-.05 * t.soft(d, .01))


m.add(lathe([(.01, .0), (.20, .03), (.42, .18), (.50, .42), (.46, .68), (.30, .92), (.12, 1.06), (.01, 1.10)], 60, 6, 180).paint('#ffffff').use('bone').surface('smooth').brush(hull).move(0, 0, Z0), 'body')
m.bone('eyes', (0, -.44, Z0 + .63), (0, -.44, Z0 + .8), 'body')
for q in (1, -1):
    m.add(ball((.072, .05, .088), 20, 14).rot(0, q * 10, 0).move(q * .125, -.455, Z0 + .63).paint('#e6ff9a').use('glow:#a8f05a'), 'eyes'); m.add(ball((.030, .03, .050), 14, 10).move(q * .115, -.497, Z0 + .625).paint('#0c1a08'), 'eyes')
RD = []
for i in range(7):                                                           # it has pulled its own roots out of the ground and walks on them
    a = 2 * pi * (i + .5) / 7; d = A(sin(a), -cos(a), 0); s = A(cos(a), sin(a), 0) * (1 if i % 2 else -1); RD.append(d); o = d * .20 + UP * (Z0 + .04); m.bone(f'rt{i}', o, o + d * .3, 'body')
    R_ = [d * .16 + UP * (Z0 + .06), d * .44 + UP * (Z0 - .02), d * .60 + UP * .10 + s * .05, d * .80 + UP * .045 + s * .12, d * .92 + UP * .10 + s * .24, d * .84 + UP * .19 + s * .30, d * .76 + UP * .15 + s * .25]
    m.add(tube(R_, [.095, .085, .066, .050, .036, .024, .008], sides=12, res=4).grad('#a86a34', '#f2e0b0', 'z').surface('smooth'), f'rt{i}')
    m.add(tube([R_[2], R_[2] + d * .16 - s * .12 - UP * .05, R_[2] + d * .24 - s * .24 - UP * .06], [.034, .022, .005], sides=8, res=3).paint('#d8b070').surface('smooth'), f'rt{i}')
m.add(tube([(0, 0, ZT), (.03, -.04, ZT + .16), (0, 0, ZT + .34)], [.055, .045, .042], sides=14, res=4).grad(GR, GR_L, 'z').surface('smooth'), 'rotor')


def lf(q, L=.74, up=.42):
    Q = []
    for v in np.linspace(0, 1, 20):
        w_ = .25 * sin(pi * v ** .75) ** .85 + .004 if 0 < v < 1 else .004
        Q.append([(q * (.02 + L * v), w_ * u - .12 * v, ZT + .32 + up * v - .50 * v ** 2 + .10 * abs(u) ** 1.5 * sin(pi * v)) for u in np.linspace(-1, 1, 13)])
    return sheet2(Q, (0, 0, .018))


def leafart(t):
    x = np.abs(t.wx); y = np.abs(t.wy + .12 * (x - .02) / .74); t.paint(t.ramp(x, [(0, GR), (.35, '#4fa044'), (.74, GR_L)])); t.paint('#d6f0a0', t.soft(.013 - y, .005)); t.paint('#a9dc78', t.soft(.008 - np.abs(((x - y * .8) / .11) % 1 - .5) * .11, .004) * .8)


m.add(lf(1).paint('#ffffff').surface('smooth').brush(leafart), 'leaf.L'); m.add(lf(-1, .62, .62).paint('#ffffff').surface('smooth').brush(leafart), 'leaf.R')
m.add(tube([(0, 0, ZT + .32), (-.02, -.02, ZT + .46), (.05, -.06, ZT + .56), (.11, -.05, ZT + .50), (.07, -.05, ZT + .44)], [.040, .032, .025, .018, .008], sides=10, res=5).paint(GR_L).surface('smooth'), 'rotor')
m.add(ball((.060, .060, .050), 18, 12).move(.42, -.13, ZT + .445).paint('#d8f6ff').use('gem').surface('smooth'), 'leaf.L')      # a drop of dew

SOIL = ('#f0d8a0', '#a8743a', '#5a3416')
for i in range(2):
    fxbone(m, f'fx_soil{i}'); m.add(grains(16, .42, .045, i + 3, col=('#a8743a', '#6a3e1a')).move(0, 0, .5), f'fx_soil{i}')
fxbone(m, 'fx_wave'); m.add(sandring(.70, .42, .22, 40, 2, cols=('#6a3e1a', '#c08a4a')).move(0, 0, .5), 'fx_wave')
fx_ring(m, 'fx_wind', ('#f0ffd0', '#a8e070', '#5a9a3a'), .80, .16, .8)
fx_ring(m, 'fx_hit', ('#f8ffe0', '#a8f05a', '#3a8a2a'), .80, .30)

m.stance({})


def P(b, spin=0, legs=0, leaf=0, ls=1., lw=1., walk=0, eyes=(0, 0)):
    """spin: the rotor; legs: roots up (+) or down under it (-); leaf: leaves up (+) or down; walk: every other root lifts; eyes: where it looks."""
    p = {'body': b, 'rotor': (0, 0, spin), 'eyes': dict(loc=(eyes[0], 0, eyes[1]))}
    for i, d in enumerate(RD): p[f'rt{i}'] = dict(rot=about((d[1], -d[0], 0), legs + (walk if i % 2 else -walk)), scale=ls)
    for s_, q in (('.L', 1), ('.R', -1)): p['leaf' + s_] = dict(rot=(0, -q * leaf, 0), scale=lw)
    return p


m.clip('idle', 96, dense({0: P(body()), 14: P(body(0, .02, 0, (.99, .99, 1.02), roll=3), 8, 0, 8, eyes=(.03, 0)), 28: P(body(0, 0, 0, roll=3), 14, 0, -4, walk=5, eyes=(.035, 0)), 40: P(body(0, .02, 0, (.99, .99, 1.02), roll=-3), -4, 0, 8, eyes=(-.03, .01)), 56: P(body(0, 0, 0, roll=-3), -14, 0, -4, walk=-5, eyes=(-.035, .01)), 66: P(body(0, -.02, 0, (1.02, 1.02, .97)), -10, 2, -10),
                          72: P(body(0, .05, 0, (.98, .98, 1.04)), 40, -4, 16), 80: P(body(0, 0, 0), 4, 0, -6)}, 96), loop=True)

ATT, HIT = 70, 30                                                            # it ducks, the leaves whirr, it sails up and straight over him, puts its roots together and stamps on his head, twice
K = {0: P(body()), 7: P(body(.06, -.10, 6, (1.08, 1.08, .86)), -50, 10, -16), 12: P(body(.04, .10, 0, (.96, .96, 1.08)), 150, -10, -4), 18: P(body(-.55, 1.00, 12), 560, -34, 4, walk=4), 23: P(body(-1.50, 1.70, 10), 960, -44, 6), 26: P(body(-2.10, 1.90, -4, (.94, .94, 1.12)), 1180, -56, 30, .95), HIT: P(body(-2.34, .92, 6, (1.18, 1.18, .74)), 1330, 16, 44, 1.10),
     HIT + 3: P(body(-2.36, .84, 6, (1.24, 1.24, .66)), 1400, 24, 34, 1.12), HIT + 7: P(body(-2.34, 1.62, -4, (.93, .93, 1.14)), 1600, -54, 26, .95), HIT + 11: P(body(-2.38, .74, 8, (1.24, 1.24, .66)), 1740, 24, 44, 1.12), HIT + 16: P(body(-1.75, 1.45, -14, (.95, .95, 1.08)), 2060, -34, 6), HIT + 22: P(body(-.65, .62, -8), 2560, -14, 6, walk=-6), HIT + 28: P(body(-.14, .02, -2), 2800, 2, 14), HIT + 31: P(body(-.04, -.05, 0, (1.08, 1.08, .88)), 2850, 6, -16), HIT + 36: P(body(0, .02, 0), 2876, 0, 6), ATT: P(body(), 2880)}
fx = {}; HP = A(0, -2.55, 1.10)
show(fx, 'fx_wind', (10, .5, to((0, .04, .06))), (15, 1.2, to((0, 0, .06))), (21, 1.6, to((0, 0, .06))), (24, .03, to((0, 0, .06))))
show(fx, 'fx_hit', (HIT, .4, to(HP)), (HIT + 4, 1.25, to(HP)), (HIT + 7, 1.5, to(HP)), (HIT + 9, .5, to(HP - UP * .25)), (HIT + 12, 1.25, to(HP - UP * .25)), (HIT + 18, 1.6, to(HP - UP * .25)), (HIT + 21, .03, to(HP - UP * .25)))
for i in range(2):
    q = 1 - 2 * i; show(fx, f'fx_soil{i}', (HIT, .4, to(HP)), (HIT + 4, 1.1, to(HP + A(.35 * q, .1, .25)), (30, 0, 40)), (HIT + 10, 1.4, to(HP + A(.6 * q, .25, .0)), (70, 0, 80)), (HIT + 16, .05, to(HP + A(.75 * q, .3, -.8)), (120, 0, 120)))
m.clip('attack', ATT, merged(dense(K, ATT), fx), hit=HIT)

DEF, GA, GB = 64, 13, 47                                                     # it plants itself after all: down to the crack into the ground, and one leaf comes over it like a roof
D_ = lambda y=0, r=0, z=-.62, leaf=-62: P(body(y, z, r), 90, 34, leaf, .8, 1.38, eyes=(0, .02))
K = {0: P(body()), 5: P(body(0, .16, 0, (.96, .96, 1.08)), -20, 14, 18), 9: P(body(0, -.34, 0, (1.06, 1.06, .94)), 60, 26, -20, .9, 1.2), GA: D_(), 25: D_(0, 2), 30: D_(.12, -13, -.64, -74), 36: D_(.03, 4), 41: D_(.05, -3), GB: D_(), 53: P(body(0, .18, 0, (.95, .95, 1.10)), 30, -6, 24), 58: P(body(0, -.04, 0, (1.06, 1.06, .92)), 4, 4, -12), DEF: P(body())}
fx = {}
show(fx, 'fx_wave', (GA - 5, .6, to((0, 0, .02))), (GA, 1.15, to((0, 0, .02))), (GB - 2, (1.12, 1.12, .8), to((0, 0, .02))), (GB + 5, 1.5, to((0, 0, .02))), (GB + 9, (1.6, 1.6, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged(dense(K, DEF), fx), guard=(GA, GB))

SUM = 70                                                                     # two leaves come up out of the ground, look about, and then the rest jumps after them
U = lambda z, spin=0, leaf=0, s=1.: P(body(0, z, 0, s), spin, -50, leaf, .7)
K = {0: U(-1.95, -60, 30), 9: U(-1.36, -30, 34), 15: U(-1.34, 40, -8), 21: U(-1.34, -40, 10), 25: U(-1.55, 0, -20), 31: P(body(0, .80, 0, (.92, .92, 1.12)), 200, -34, -10), 37: P(body(0, .74, 0), 420, -20, 10), 43: P(body(0, -.08, 0, (1.14, 1.14, .82)), 520, 10, 22), 48: P(body(0, .06, 0, (.97, .97, 1.05)), 540, 0, -10), 53: P(body(0, 0, 0, roll=4), 540, 0, 6, eyes=(.035, 0)), 61: P(body(0, 0, 0, roll=-4), 540, 0, 4, eyes=(-.035, .01)), SUM: P(body(), 540)}
fx = {}
show(fx, 'fx_wave', (4, .4, to((0, 0, .02))), (10, .75, to((0, 0, .02))), (24, .8, to((0, 0, .02))), (30, 1.4, to((0, 0, .02))), (36, (1.8, 1.8, .5), to((0, 0, .02))), (40, (1.9, 1.9, .03), to((0, 0, .02))))
for i in range(2):
    q = 1 - 2 * i; show(fx, f'fx_soil{i}', (26, .5, to((0, 0, .15))), (31, 1.3, to((.25 * q, 0, .95)), (40, 0, 60)), (37, 1.6, to((.5 * q, 0, .75)), (90, 0, 130)), (44, .9, to((.7 * q, 0, .06)), (140, 0, 200)), (48, .03, to((.7 * q, 0, .05)), (140, 0, 200)))
show(fx, 'fx_wind', (31, .4, to((0, 0, .06))), (38, 1.1, to((0, 0, .06))), (44, 1.4, to((0, 0, .06))), (47, .03, to((0, 0, .06))))
m.clip('summon', SUM, merged(dense(K, SUM), fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=8, zoom=1.08), ao=0)
