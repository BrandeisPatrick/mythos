"""Akridos, the scales of the last hour: pillar, beam and bowls are one massive black body. In one bowl lies a small sun, in the other stands a feather. No face."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('akridos', 'Akridos, Weigher of the Last Hour', deck='Egypt', role='small', attribute='WIND', type='Machine', level=4, atk=1800, defense=1100, accent='#ffb347', range='melee', reach=3.2,
           lore='It has weighed kings, thieves and one very surprised cat. Only the cat asked to see the feather.')
PZ = 2.36                                                                   # height of the pivot
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, 0, 1.0), (0, 0, 1.5), 'root'); m.bone('beam', (0, 0, PZ), (0, 0, PZ + .4), 'body')
m.bone('sun', (1.26, 0, 1.38), (1.26, 0, 1.6), 'beam'); m.bone('plume', (-1.26, 0, 1.10), (-1.26, 0, 1.5), 'beam')


# ---- the pillar: a cut stone, narrow at the waist, with a pointed foot that never touches the ground
def pillar(t):
    u, z, s_ = side(t); w = np.maximum(np.abs(t.wx), np.abs(t.wy))
    obsidian(t, .24 + .28 * (z - .3) / 2.5 + .25 * t.n[:, 2])
    ridge(t, w - np.abs(u) - .050, .015, .008, s_ * (z > .42) * (z < 2.80))
    k = s_ * t.soft(z - .56) * t.soft(1.98 - z); g, sf = signs(t, u + .14, z, .28, 4, only=[0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]); k = k * t.soft(.14 - np.abs(u)); gold(t, g * k, v=.45 + 0 * u); t.raise_(-.012, sf * k)


m.add(box(.40, 2.83, .36, .155).brush(pillar), 'body')
m.add(box(.06, .37, .05, .43).brush(lambda t: (obsidian(t, .3), ridge(t, t.wz - .335, .018, .008))), 'body')

# ---- the beam: one bough that leaves the pivot, bows over and comes round below to carry the bowl
arm = [(0, 0, 2.36), (.50, 0, 2.56), (1.10, 0, 2.60), (1.62, 0, 2.30), (1.86, 0, 1.72), (1.70, 0, 1.12), (1.26, 0, .84)]
full = [tuple(A(-1, 1, 1) * p) for p in arm[:0:-1]] + arm
rad = [.165, .125, .110, .105, .115, .15]
bg = tube(full, [(r * 1.0, r * 1.55) for r in rad[::-1]] + [(.21, .30)] + [(r * 1.0, r * 1.55) for r in rad], 20, 7, up=(0, 1, 0), sharp=180); BL = bg.p0[:, 2].max()


def bough(t):
    obsidian(t, .34 + .36 * t.n[:, 2]); s = np.abs(t.z - BL / 2)
    ridge(t, np.abs(t.y if np.ptp(t.y) > np.ptp(t.x) else t.x) - .10, .016, .007, t.soft(BL / 2 - .45 - s) * t.soft(s - .30))
    for e in (.27, BL / 2 - .42):
        ridge(t, s - e, .024, .010)


m.add(bg.paint('#ffffff').use('bone').surface('smooth').brush(bough), 'beam')
# the pillar goes on through the beam and ends in a golden point
m.add(box(2.86, 3.24, .150, .006).paint('#ffffff').use('metal').brush(lambda t: gold(t, v=np.clip(.30 + 1.2 * (t.wz - 2.86) + .15 * t.n[:, 2], 0, 1))), 'body')

# ---- the bowls, grown from the ends of the bough
for sx in (1, -1):
    bw = lathe([(0, .02), (.24, .05), (.42, .18), (.50, .42), (.53, .46), (.47, .46), (.38, .24), (.20, .13), (0, .11)], 44, 3, 180)

    def bowl(t, sx=sx):
        r = np.hypot(t.x, t.y); inside = (t.z > .08 + .9 * np.maximum(r - .1, 0) ** 1.3) & (r < .47)
        obsidian(t, .30 + .5 * t.z); ridge(t, t.z - .445, .040, .012); ridge(t, t.z - .33, .012, .006, (~inside) * 1.)
        if sx > 0:
            t.paint('#ff9a2e', inside * .8 * t.soft(.44 - t.z))
    m.add(bw.paint('#ffffff').use('bone').surface('smooth').brush(bowl).move(sx * 1.26, 0, .80), 'beam')
sb = ball(.40, 28, 18); sb.col[:, :3] = ramp([(0, '#ff7f1a'), (.5, '#ffbe45'), (1, '#fff3c0')], (sb.v[:, 2] / .40 + 1) / 2)
m.add(sb.move(1.26, 0, 1.38).use('glow:#ffb347'), 'sun')
# ---- the feather: tall, its tip bowed over
FL = 1.22
fe = petal((-1.26, 0, .96), (0, 0, 1), (0, -1, 0), FL, .50, 6, bud(24, .35, .42, .55), .045, .10, 26, curl=8)
fe.v[:, 0] += .16 * np.clip((fe.v[:, 2] - 1.40) / .8, 0, 1) ** 2


def barbs(t):
    k = t.z / FL; t.paint(t.ramp(k, [(0, '#0c1c46'), (.5, '#1f56a0'), (1, '#58c0c8')]))
    f = ((t.z - np.abs(t.x) * 1.1) / .075) % 1; c = smoothstep(np.abs(f - .5), .32, .5); t.shade(.55, c, '#050a20'); t.raise_(-.006, c)
    q = t.soft(.018 * (1.2 - k) - np.abs(t.x)); gold(t, q, v=.65 + 0 * k); t.raise_(.012, q)


m.add(fe.paint('#ffffff').use('bone').surface('smooth').brush(barbs), 'plume')

# ---------------------------------------------------------------- effects
for i in range(2):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.62 + .16 * i, .45, .24, 40, i).move(0, 0, .5), f'fx_wave{i}')
    fxbone(m, f'fx_grain{i}'); m.add(grains(13, .40, .030, i + 3).move(0, 0, .5), f'fx_grain{i}')
fxbone(m, 'fx_arc'); m.add(crescent(1.55, -80, 60, .34, ('#fff2c0', '#ffc34a', '#d2762a'), 40, .85).rot(0, 90, 0).move(0, 0, .5), 'fx_arc')
fxbone(m, 'fx_sun'); m.add(sunring(.95, .16).move(0, 0, .5), 'fx_sun'); m.add(sunring(.68, .05, al=.75).move(0, 0, .5), 'fx_sun')

# ---------------------------------------------------------------- movement: it weighs, always
m.stance({'body': dict(rot=(5, 0, -20), loc=(0, 0, .12)), 'beam': (0, 11, 0)})
m.clip('idle', 100, {0: {}, 50: {'body': dict(loc=(0, 0, .08), rot=(-2, 0, 5)), 'beam': (0, -19, 0), 'sun': dict(scale=1.05)}, 100: {}}, loop=True)
ATT, HIT = 62, 29                                                           # it draws the sun back, then swings it round like a flail
WIND = {'body': dict(loc=(0, .35, .25), rot=(-10, 0, 75)), 'beam': (0, -8, 0)}
SWING = {'body': dict(loc=(0, -1.75, -.05), rot=(10, 0, -85)), 'beam': (0, 9, 0), 'sun': dict(scale=1.35)}
OVER = {'body': dict(loc=(0, -1.70, .0), rot=(6, 0, -115)), 'beam': (0, 5, 0), 'sun': dict(scale=1.2)}
fx = {}; HP = A(0, -3.05, 1.15)
show(fx, 'fx_sun', (HIT, .3, to(HP)), (HIT + 5, 1.1, to(HP)), (HIT + 11, 1.6, to(HP)), (HIT + 14, .03, to(HP)))
for i in range(2):
    show(fx, f'fx_wave{i}', (HIT + 2 * i, .5, to((0, HP[1], .02))), (HIT + 6 + 2 * i, 1.4, to((0, HP[1], .02))), (HIT + 14 + 2 * i, (1.9, 1.9, .5), to((0, HP[1], .02))), (HIT + 18 + 2 * i, (2.1, 2.1, .03), to((0, HP[1], .02))))
    show(fx, f'fx_grain{i}', (HIT, .4, to(HP)), (HIT + 7, 1.4, to(HP + A(0, 0, .2))), (HIT + 15, 1.8, to(HP)), (HIT + 19, .05, to(HP - A(0, 0, .6))))
m.clip('attack', ATT, merged({13: WIND, 18: WIND, HIT: SWING, HIT + 7: OVER, 50: {'body': dict(loc=(0, -.25, .10), rot=(0, 0, 12))}}, fx), hit=HIT)
DEF, GA, GB = 58, 11, 44                                                    # the beam stands level, both bowls a wall
EVEN = {'body': dict(loc=(0, .08, -.16), rot=(-8, 0, 20)), 'beam': (0, -11, 0)}
EVE2 = {**EVEN, 'body': dict(loc=(0, .28, -.16), rot=(-14, 0, 20))}
fx = {}; SPT = A(0, -1.35, 1.55)
show(fx, 'fx_sun', (GA - 2, .2, to(SPT)), (GA + 5, 1.25, to(SPT)), (GB - 2, 1.3, to(SPT)), (GB + 6, 1.6, to(SPT)), (GB + 7, .03, to(SPT)))
show(fx, 'fx_wave0', (8, .5, to((0, 0, .02))), (13, 1.3, to((0, 0, .02))), (21, (1.8, 1.8, .5), to((0, 0, .02))), (25, (2, 2, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: EVEN, 26: EVEN, 29: EVE2, 36: EVEN, GB: EVEN}, fx), guard=(GA, GB))
SUM = 60
DARK = {'body': dict(loc=(0, 0, .9), rot=(-5, 0, 200), scale=.05), 'beam': (0, 30, 0), 'sun': dict(scale=.1), 'plume': dict(scale=.1)}
COME = {'body': dict(loc=(0, 0, -.12), rot=(-5, 0, 40)), 'beam': (0, -36, 0), 'sun': dict(scale=.4), 'plume': dict(scale=1)}
WEIGH = {'body': dict(loc=(0, 0, .10), rot=(-5, 0, 14)), 'beam': (0, 10, 0), 'sun': dict(scale=1.3)}
fx = {}
show(fx, 'fx_wave1', (18, .5, to((0, 0, .02))), (24, 1.5, to((0, 0, .02))), (33, (2.1, 2.1, .5), to((0, 0, .02))), (38, (2.3, 2.3, .03), to((0, 0, .02))))
show(fx, 'fx_sun', (28, .3, to((1.2, 0, 1.3))), (36, 1.0, to((1.1, 0, 1.1))), (45, 1.4, to((1.1, 0, 1.1))), (48, .03, to((1.1, 0, 1.1))))
m.clip('summon', SUM, merged({0: DARK, 3: DARK, 20: COME, 34: WEIGH, 46: WEIGH}, fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=-6, zoom=1.10), ao=0 if '--draft' in sys.argv else .5)
