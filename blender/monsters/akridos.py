"""Akridos, the scales of the last hour: pillar, beam and bowls are one massive black body. In one bowl lies a small sun, in the other stands a feather. No face."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *
from egypt import _seg

m = Insect('akridos', 'Akridos, Weigher of the Last Hour', deck='Egypt', role='small', attribute='WIND', type='Machine', level=4, atk=1800, defense=1100, accent='#ffb347', range='melee', reach=3.2,
           lore='It has weighed kings, thieves and one very surprised cat. Only the cat asked to see the feather.')
PZ = 2.36                                                                   # height of the pivot
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, 0, 1.0), (0, 0, 1.5), 'root'); m.bone('beam', (0, 0, PZ), (0, 0, PZ + .4), 'body')
m.bone('sun', (1.26, 0, 1.38), (1.26, 0, 1.6), 'beam'); m.bone('plume', (-1.26, 0, 1.10), (-1.26, 0, 1.5), 'beam')
for s_, d in ((1, '.L'), (-1, '.R')):
    m.bone('wing' + d, (s_ * .10, .20, 2.30), (s_ * .95, .38, 2.70), 'body')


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

# ---- the wings of an insect, honey-coloured, grown from the back of the pillar behind the bough: they hold it in the air
WS, WV = np.linspace(0, 1, 33), np.linspace(0, 1, 10)
WX = .10 + 2.02 * WS; WZ = 2.34 + 1.10 * sin(WS * 1.75) - .34 * WS ** 2.2
WC = np.interp(WS, [0, .06, .22, .45, .70, .86, .95, 1], [.16, .34, .72, 1.02, .98, .72, .40, .03]) * 1.05
WP = np.array([[(x + .10 * v * c, .21 + .34 * s_ ** 1.2 + .05 * c * sin(v * pi) + .010 * sin(v * 4 * pi), z - c * v) for v in WV] for s_, x, z, c in zip(WS, WX, WZ, WC)])
WU = np.array([[(x, c * v) for v in WV] for x, c in zip(WX, WC)])


def skin(t):
    s1 = (t.x - .10) / 2.02; c = np.maximum(np.interp(s1, WS, WC), .03); v = np.clip(t.z / c, 0, 1); d = t.z
    t.paint(t.ramp(np.clip(.10 + .85 * v + .10 * t.noise(.4, 4, 2), 0, 1), [(0, '#7a4116'), (.35, '#c98232'), (.75, '#efbd6a'), (1, '#f9dda0')]))
    t.paint('#2a6f80', .60 * smoothstep(s1, .66, 1.0))
    ve = 0 * d
    for a, w in ((.16, .013), (.36, .014), (.58, .013), (.80, .011)):      # four long veins, and a few cross veins between them
        ve = np.maximum(ve, t.soft(w - np.abs(v - a * smoothstep(s1, -.02, .30)) * c) * t.soft((.97 - s1) * 2))
    for a, lo, hi in ((.50, .16, .36), (.66, .36, .58), (.78, .16, .36), (.86, .58, .80)):      # a few slanting cross veins, far out only
        ve = np.maximum(ve, t.soft(.008 - np.abs(s1 - a - .30 * (v - lo)) * 1.7) * (v > lo) * (v < hi))
    t.paint('#241420', ve * .95); t.raise_(.006, ve)
    rim = t.soft(.045 - d) + t.soft(.016 - (c - d)) * (s1 < .97); gold(t, np.clip(rim, 0, 1), v=.45 + 0 * d); t.raise_(.008, np.clip(rim, 0, 1))


m.add(sheet(WP, WU, .018).brush(skin), 'wing.L', mirror=True)
m.add(ball((.075, .10, .12), 20, 12).move(.12, .15, 2.27).paint(OBS).use('bone').surface('smooth').brush(lambda t: obsidian(t, .4 + .3 * t.n[:, 2])), 'body', mirror=True)

# ---------------------------------------------------------------- effects
for i in range(2):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.62 + .16 * i, .45, .24, 40, i).move(0, 0, .5), f'fx_wave{i}')
    fxbone(m, f'fx_grain{i}'); m.add(grains(13, .40, .030, i + 3).move(0, 0, .5), f'fx_grain{i}')
fxbone(m, 'fx_sun'); m.add(sunring(.95, .16).move(0, 0, .5), 'fx_sun'); m.add(sunring(.68, .05, al=.75).move(0, 0, .5), 'fx_sun')

# ---------------------------------------------------------------- movement: it weighs, always
m.stance({'body': dict(rot=(5, 0, 20), loc=(0, 0, .12)), 'beam': (0, 11, 0)})
beat = lambda n, amp=9: [dict(bones=['wing' + d], axis='z', amp=amp * (1 if d == '.R' else -1), cycles=n) for d in ('.L', '.R')]
TURN = -40                                                                  # it rests turned by 40 degrees, so both players see its broad side; the moves turn it back
m.clip('idle', 100, {0: {}, 50: {'body': dict(loc=(0, 0, .08), rot=(-2, 0, 5)), 'beam': (0, -19, 0), 'sun': dict(scale=1.05)}, 100: {}}, wave=beat(5), loop=True)
ATT, HIT = 62, 29
# it turns its beam into the line of the blow, lets the sun sink behind it and hurls it over its own head down on him, as a flail
WAY = {0: 0, 7: -26, 13: -150, 17: -196, 20: -190, 23: -140, 26: -78, HIT: -20, 31: 12, 33: 27, 36: 20, 40: 4, 45: -16, 52: 6, ATT: 0}
LEAN = {0: 0, 10: 20, 17: 27, 26: 27, HIT: 14, 34: 6, 44: 0, ATT: 0}        # the plane of the swing leans to the side, so that the bowls pass beside the pillar
BODY = {0: {}, 7: {'body': dict(loc=(0, .16, .02), rot=(-3, 0, -54)), **both('wing', 0, 0, 14)}, 14: {'body': dict(loc=(0, .34, .24), rot=(-12, 0, -64 + TURN)), **both('wing', 0, 0, 34)}, 20: {'body': dict(loc=(0, .30, .30), rot=(-13, 0, -70 + TURN))}, 25: {'body': dict(loc=(0, -.95, .34), rot=(2, 0, -70 + TURN))}, HIT: {'body': dict(loc=(0, -1.82, -.02), rot=(13, 0, -70 + TURN))}, 32: {'body': dict(loc=(0, -1.90, -.07), rot=(16, 0, -70 + TURN))},
        39: {'body': dict(loc=(0, -1.55, .10), rot=(2, 0, -96)), **both('wing', 0, 0, 34)}, 47: {'body': dict(loc=(0, -.70, .16), rot=(-6, 0, -50)), **both('wing', 0, 0, 10)}, 55: {'body': dict(loc=(0, -.08, .04), rot=(-1, 0, 3))}, ATT: {}}
SUN = {0: 1, 14: 1.0, 24: 1.22, HIT: 1.40, 33: 1.28, 46: 1.06, ATT: 1}
K = dense(BODY, ATT); fr = np.arange(ATT + 1); cur = lambda t: pchip(sorted(t), [t[k] for k in sorted(t)], fr)
wy, ln, su = cur(WAY), cur(LEAN), cur(SUN)
for f in fr:
    K[f]['beam'] = dict(rot=tuple(deg(quat((ln[f], 0, 0)) @ quat((0, wy[f], 0))))); K[f]['sun'] = dict(scale=float(su[f]))
fx = {}; HP = A(0, -3.3, 1.35)
for i in range(2):
    q = 1 - 2 * i
    show(fx, f'fx_grain{i}', (HIT, .4, to(HP)), (HIT + 4, 1.2, to(HP + A(.25 * q, -.1, .25)), (0, 40 * q, 0)), (HIT + 10, 1.7, to(HP + A(.45 * q, -.2, .10)), (0, 80 * q, 0)), (HIT + 17, .05, to(HP + A(.6 * q, -.25, -.7)), (0, 110 * q, 0)))
m.clip('attack', ATT, merged(K, fx), hit=HIT)
DEF, GA, GB = 58, 11, 44                                                    # the beam stands level, both bowls a wall
EVEN = {'body': dict(loc=(0, .08, -.16), rot=(-8, 0, 20 + TURN)), 'beam': (0, -11, 0)}
EVE2 = {**EVEN, 'body': dict(loc=(0, .28, -.16), rot=(-14, 0, 20 + TURN))}
fx = {}; SPT = A(0, -1.35, 1.55)
show(fx, 'fx_sun', (GA - 2, .2, to(SPT)), (GA + 5, 1.25, to(SPT)), (GB - 2, 1.3, to(SPT)), (GB + 6, 1.6, to(SPT)), (GB + 7, .03, to(SPT)))
show(fx, 'fx_wave0', (8, .5, to((0, 0, .02))), (13, 1.3, to((0, 0, .02))), (21, (1.8, 1.8, .5), to((0, 0, .02))), (25, (2, 2, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: EVEN, 26: EVEN, 29: EVE2, 36: EVEN, GB: EVEN}, fx), guard=(GA, GB))
SUM = 60
DARK = {'body': dict(loc=(0, 0, .9), rot=(-5, 0, 200), scale=.05), 'beam': (0, 30, 0), 'sun': dict(scale=.1), 'plume': dict(scale=.1), **both('wing', 0, 0, 50)}
COME = {'body': dict(loc=(0, 0, -.12), rot=(-5, 0, 40)), 'beam': (0, -36, 0), 'sun': dict(scale=.4), 'plume': dict(scale=1), **both('wing', 0, 0, 40)}
WEIGH = {'body': dict(loc=(0, 0, .10), rot=(-5, 0, 4)), 'beam': (0, 10, 0), 'sun': dict(scale=1.3)}
fx = {}
show(fx, 'fx_wave1', (18, .5, to((0, 0, .02))), (24, 1.5, to((0, 0, .02))), (33, (2.1, 2.1, .5), to((0, 0, .02))), (38, (2.3, 2.3, .03), to((0, 0, .02))))
show(fx, 'fx_sun', (28, .3, to((1.2, 0, 1.3))), (36, 1.0, to((1.1, 0, 1.1))), (45, 1.4, to((1.1, 0, 1.1))), (48, .03, to((1.1, 0, 1.1))))
m.clip('summon', SUM, merged({0: DARK, 3: DARK, 20: COME, 34: WEIGH, 46: WEIGH}, fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=-6, zoom=1.10), ao=0 if '--draft' in sys.argv else .5)
