"""Mantepher, a real mantis of dark enamel; its two arms end in huge sickles of black obsidian with a burning edge."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('mantepher', 'Mantepher, Priest of the Two Crooks', deck='Egypt', role='medium', attribute='WIND', type='Insect', level=5, atk=2100, defense=2000, accent='#ffb347', range='ranged',
           lore='It has been praying since the third dynasty. Nobody knows what for, but the reeds bow when it is about to finish.')
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, .35, 1.10), (0, .0, 1.16), 'root')
m.bone('chest', (0, .0, 1.16), (0, -.36, 1.92), 'body'); m.bone('head', (0, -.36, 1.92), (0, -.50, 2.30), 'chest')
ab = m.chain('ab', [(0, .35, 1.10), (0, .80, .98), (0, 1.30, .78)], 'body')


def belly(t):
    f = t.q * 8; f = f - np.floor(f); enamel(t, .20 + .34 * np.clip(t.n[:, 2], 0, 1) + .22 * f); t.raise_(.018, f)
    t.shade(.8, t.soft(.014 - np.minimum(f, 1 - f) * t.L / 8), INK); gold(t, t.soft(.006 - np.abs(1 - f - .12) * t.L / 8), v=.35 + 0 * f)


m.ringed([(0, -.02, 1.14), (0, .22, 1.13), (0, .55, 1.06), (0, .95, .92), (0, 1.32, .76), (0, 1.56, .64)], [(.13, .14), (.20, .20), (.25, .23), (.22, .20), (.13, .12), (.01, .01)], belly, ['body'] + ab, 30, 7)


def stem(t):                                                                # the long neck shield, keeled, wider where the arms begin
    a = np.arctan2(t.x, t.y); enamel(t, .30 + .30 * t.q + .22 * np.cos(a))
    k = t.soft(.012 - np.abs(t.x)) * (t.y > 0); t.light(.5, k, '#7fd0d2'); t.raise_(.012, k)


m.ringed([(0, .10, 1.06), (0, -.08, 1.28), (0, -.20, 1.55), (0, -.32, 1.82), (0, -.42, 2.04), (0, -.46, 2.14)], [(.17, .16), (.135, .125), (.115, .105), (.165, .140), (.130, .120), (.06, .06)], stem, ['body', 'chest'], 26, 7, up=(0, 1, 0))
# ---- the head: a small triangle, two great dark eyes at its corners, thin feelers
HC = A(0, -.52, 2.24)
hd = beast([ball((.25, .12, .115), 26, 16).move(*(HC + A(0, 0, .04))), ball((.095, .10, .20), 18, 12).rot(-24, 0, 0).move(*(HC + A(0, -.07, -.12)))], .018, 5, 1800)
m.add(hd.brush(lambda t: (enamel(t, .46 + .34 * t.n[:, 2]), t.shade(.7, t.soft(.007 - np.abs(t.wz - HC[2] + .17)), INK))).tile('lacquer', plain=True), 'head')
for sx in (1, -1):
    eb = ball((.095, .115, .135), 20, 14).rot(0, sx * 24, 0).move(*(HC + A(sx * .225, -.03, .075)))
    m.add(eb.use('gem').grad('#0a1020', '#2a6a78', lo=HC[2] - .08, hi=HC[2] + .22), 'head')
    m.add(tube([HC + A(sx * .05, -.09, .12), HC + A(sx * .16, -.34, .44), HC + A(sx * .38, -.44, .72), HC + A(sx * .74, -.36, .84)], [.015, .012, .009, .002], 7, 6, sharp=180).paint('#8a6030').use('bone').surface('smooth'), 'head')
for k, q in (('b', [(.12, .02, 1.10), (.62, -.32, 1.52), (.94, -.56, .34), (1.06, -.76, .0)]), ('c', [(.14, .28, 1.08), (.64, .50, 1.40), (1.02, .98, .34), (1.18, 1.24, .0)])):
    shank(m, k, q, .072, teeth=(.5, .8), long=.7)

# ---- the arms: a slim upper arm, a thorned fore-arm, and the sickle: the largest thing on it
Q = [A(.13, -.30, 1.88), A(.62, -.52, 1.46), A(.66, -1.02, 2.06)]
for sx, d in ((1, '.L'), (-1, '.R')):
    f = A(sx, 1, 1); m.bone('uarm' + d, Q[0] * f, Q[1] * f, 'chest'); m.bone('crook' + d, Q[1] * f, Q[2] * f, 'uarm' + d); m.bone('edge' + d, Q[2] * f, (Q[2] + A(0, -.3, .5)) * f, 'crook' + d)
chit = lambda t: enamel(t, .42 + .36 * t.n[:, 2])
m.add(tube([Q[0], Q[0] * .5 + Q[1] * .5, Q[1]], [.085, .125, .080], 14, 5, sharp=180).paint('#ffffff').use('bone').surface('smooth').brush(chit), 'uarm.L', mirror=True)
m.add(tube([Q[1], Q[1] * .65 + Q[2] * .35, Q[2]], [.080, .150, .085], 16, 6, sharp=180).paint('#ffffff').use('bone').surface('smooth').brush(chit), 'crook.L', mirror=True)
for u in (.25, .45, .65, .85):
    b = Q[1] * (1 - u) + Q[2] * u; m.add(tube([b, b + A(0, -.10, .13), b + A(0, -.13, .24)], [.050, .032, .002], 7, 2, sharp=180).paint(NIGHT).use('bone').surface('smooth'), 'crook.L', mirror=True)
BP = spline(np.array([(.66, -.94, 1.94), (.72, -.96, 2.52), (.75, -1.20, 3.06), (.74, -1.72, 3.32), (.68, -2.30, 3.14), (.62, -2.66, 2.56)]), 8)
BW = np.interp(np.linspace(0, 1, len(BP)), np.linspace(0, 1, 6), [.10, .20, .25, .22, .13, .004])
BT, BS, BN = frame_along(BP, (1, 0, .05))
if np.sum(BS * np.gradient(BT, axis=0)) < 0:
    BS = -BS
bs = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(BP, axis=0), axis=1))]); BLN = bs[-1]
ks = np.array([-1, -.6, -.1, .5, 1.])
bl = sheet(np.stack([BP + BS * (BW * k)[:, None] for k in ks], 1), np.stack([np.stack([BW * k, bs], 1) for k in ks], 1), np.outer(np.clip(BW / BW.max() * 1.5, .03, 1), np.array([.4, .95, 1, .6, .10]) * .085), 'bone')


def blade(t):                                                               # knapped black glass, brighter towards the edge, one line of gold on its back
    w = np.interp(t.z, bs, BW); obsidian(t, .34 + .30 * t.x / np.maximum(w, .02))
    ridge(t, t.x + w * .72, .020, .008, t.soft(BLN * .86 - t.z))
    t.paint('#ff9a2e', smoothstep(t.x / np.maximum(w, .02), .40, .95) * .85)


m.add(bl.brush(blade).tile('lacquer', plain=True), 'edge.L', mirror=True)
ep = BP + BS * (BW * 1.0)[:, None]
eg = tube(ep[3:], np.interp(np.linspace(0, 1, len(ep) - 3), [0, .12, .8, 1], [.004, .026, .020, .003]), 8, 1, sharp=180); eg.col[:, :3] = rgb('#ffd98a')
m.add(eg.use('glow:#ffb347'), 'edge.L', mirror=True)


# ---- the wing cases: two long dark leaves along the back
def robe(t):
    e = np.minimum(np.minimum(t.v, t.end - t.v), np.minimum(t.u, t.WL - t.u)); f = t.v / np.maximum(t.end, .1)
    enamel(t, .78 - .50 * f + .10 * t.noise(.4, 3, 2), .8)
    mid = t.soft(.010 - np.abs(t.u - t.WL * .46)); d = (t.v - np.abs(t.u - t.WL * .46) * 1.3) / .125; d = np.abs(d - np.floor(d) - .5)
    ve = np.maximum(mid, t.soft(.006 - (.5 - d) * .125)); t.shade(.6, ve, INK); t.raise_(.007, ve)
    g = t.soft(.014 - e); gold(t, g, v=.45 + 0 * f); t.raise_(.006, g); t.paint('#7a4a22', t.back * .8)


m.wing('case', [(.03, .02, 1.40), (.20, .04, 1.42), (.36, .12, 1.33), (.46, .24, 1.18)], (0, 3, 6, 10), (1.62, 1.86, 1.74, 1.30), 0, robe, down=(0, .93, -.30), split=.6, curve=.15, nv=12, thick=.026)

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
    m.finish(card=dict(clip='summon', frame=48, yaw=46, pitch=-6, zoom=1.10), ao=0 if '--draft' in sys.argv else .5)
