"""Selkarth, a tomb scorpion: one low shield, a high arched tail with a golden sting, two broad claws. Every plate is paint."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('selkarth', 'Selkarth, Seal of the Tomb', deck='Egypt', role='small', attribute='EARTH', type='Insect', level=4, atk=1700, defense=1600, accent='#ffc63a', range='melee', reach=3.0,
           lore='The architects drew it over the door as a warning. It took up the post the same evening and has not asked for wages.')
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', (0, .10, .46), (0, -.25, .50), 'root'); m.bone('head', (0, -.36, .50), (0, -.60, .50), 'body')
# ---- the shield: flat and wide, the collar lies on its front
sh = beast([ball((.44, .40, .215), 36, 22).move(0, -.10, .50), ball((.40, .40, .20), 32, 20).move(0, .28, .48), ball((.27, .20, .15), 24, 14).move(0, -.44, .49)], .028, 7, 4400)


def shield(t):
    x, y, z = t.wx, t.wy, t.wz
    lapis(t, np.clip(.30 + .55 * t.n[:, 2] + .25 * (z - .4), 0, 1))
    # back plates: broad, calm, each with one gold edge
    for q in (.12, .36):
        d = y - q + .10 * (x / .4) ** 2
        ridge(t, d, .026, .012, (t.n[:, 2] > -.1) * 1.0)
        t.light(.25, t.soft(.05 - np.abs(d - .06), .03) * (t.n[:, 2] > .3), '#a8ccff')
    # the picture on its back: a winged sun
    c = -.0; r = np.hypot(x, (y - .24) * 1.0); up = (t.n[:, 2] > .2) * 1.0
    breastplate(t, (0, -.66, .56), .20, .36, 26, up, front=(0, .35, 1), up=(0, 1, 0))
    g = t.soft(.105 - r) * up; gold(t, g); inlay(t, .088 - r, REDS, t.soft(.09 - r) * up, .014)
    b = t.soft(-.35 - t.n[:, 2]); t.paint(SAND1, b)
    ridge(t, z - .455 - .02 * np.cos(x * 6), .026, .008, (np.abs(t.n[:, 2]) < .75) * 1.0)
    t.shade(.4, t.hollow, '#1a0a40')


m.add(sh.brush(shield), 'body')
m.helm((0, -.62, .58), .60, 'head', w=1.05, ml=.80, drop=.26, horn=1.35, rise=.42, tips=[(.92, .06, .34), (1.16, -.30, .56)], jaws=.85, crest=.14, feel=0)
for o_, d_, n_, L_, W_, b_ in (((.26, -.30, .66), (1, .55, .40), (0, -.1, 1), .66, .50, 28), ((.30, -.02, .64), (1, .70, .28), (0, -.1, 1), .58, .44, 28), ((.27, .24, .62), (.8, .95, .20), (0, 0, 1), .50, .38, 28)):
    plate_(m, o_, d_, n_, L_, W_, 'body', bend=b_, curl=24, mirror=True, thick=.032, stone_=None)
# ---- eight legs
for i, (y0, y1, x2, y2) in enumerate(((-.22, -.42, .92, -.62), (-.04, -.10, 1.04, -.16), (.16, .24, 1.04, .34), (.34, .56, .92, .84))):
    m.leg('abcd'[i], [(.30, y0, .46), (.62, y1, .72), (.86, (y1 + y2) / 2, .30), (x2, y2, .0)], (.070, .060, .046, .018), sides=10)
# ---- the tail: five swelling links, then the sting
TP = [(0, .40, .48), (0, .74, .50), (0, 1.06, .70), (0, 1.22, 1.06), (0, 1.16, 1.44), (0, .92, 1.72), (0, .58, 1.80)]
tb = m.chain('tail', TP[0:], 'body')


def tail(t):
    u = t.s / t.L * 6; f = np.abs(u - np.round(u)) * t.L / 6
    lapis(t, np.clip(.42 + .35 * t.q + .18 * t.n[:, 1], 0, 1))
    gold(t, t.soft(.030 - f)); t.raise_(.010, t.soft(.030 - f, .01))
    k = np.floor(u)
    out = np.clip(t.y / np.maximum(np.hypot(t.x, t.y), 1e-3), -1, 1)
    a = np.arctan2(t.x, t.y) * .16                                              # one stone on the back of each link, in the order of the family
    w = (u - k - .5) * t.L / 6
    for sg in (1, -1):
        aa = np.arctan2(t.y, sg * t.x) * .14
        d = .075 - np.hypot(aa, w * .9)
        inlay(t, d, THREE, t.soft(d + .012) * (.5 < u) * (u < 6), .014, ((k % 3) + .5) / 3)


m.ringed(TP, [(.27, .15), (.20, .145), (.155, .140), (.140, .135), (.130, .130), (.125, .125), (.105, .105)], tail, ['body'] + tb, 20, 6, bead=.24, segs=6)
SP = [(0, .62, 1.80), (0, .42, 1.78), (0, .24, 1.66), (0, .06, 1.40), (0, -.06, 1.04), (0, -.10, .80)]
m.bone('sting', SP[0], SP[3], tb[-1])


def sting(t):
    gold(t, v=.35 + .5 * t.q + .15 * t.n[:, 1])
    d = .085 - np.hypot(np.arctan2(t.y, -t.x) * .12, (t.s - .24)); d2 = .085 - np.hypot(np.arctan2(t.y, t.x) * .12, (t.s - .24))
    for q in (d, d2):
        inlay(t, q, REDS, t.soft(q + .012), .014)
    ridge(t, t.s - .06, .03, .008); t.paint('#fff4cc', t.soft((t.q - .80) * t.L))


m.ringed(SP, [.11, .225, .215, .125, .058, .003], sting, ['sting'], 24, 6, power=8)
# ---- the claws: an arm, and a hand that opens
m.leg('p', [(.30, -.40, .50), (.70, -.52, .60), (.74, -.92, .56)], (.085, .085, .080), plant=False, bandat=.5, foot=None)
for sx, d in ((1, '.L'), (-1, '.R')):
    m.bone('claw' + d, (sx * .74, -.92, .56), (sx * .60, -1.55, .56), 'lp' + d); m.bone('thumb' + d, (sx * .60, -1.16, .56), (sx * .42, -1.55, .56), 'claw' + d)
C1 = tube([(.74, -.84, .56), (.84, -1.06, .57), (.92, -1.40, .60), (.86, -1.80, .62), (.64, -2.10, .60), (.44, -2.20, .56)], [(.080, .080), (.235, .160), (.225, .150), (.135, .100), (.065, .055), (.005, .005)], 18, 5, up=(0, 0, 1), sharp=180)
C2 = tube([(.68, -1.14, .56), (.54, -1.36, .57), (.42, -1.64, .59), (.40, -1.90, .59), (.46, -2.08, .57)], [(.090, .075), (.105, .085), (.080, .065), (.042, .038), (.004, .004)], 14, 5, up=(0, 0, 1), sharp=180)


def claw(t):
    L = t.z.max()
    lapis(t, np.clip(.55 + .35 * t.n[:, 2], 0, 1))
    tip = t.soft(t.z - L * .60); gold(t, tip); ridge(t, t.z - L * .60, .028, .008)
    c = np.hypot(t.wx - .88 * np.sign(t.wx), t.wy + 1.28); d = .115 - c
    if L > .8:
        inlay(t, d, GREENS, t.soft(d + .014) * (np.abs(t.n[:, 2]) > .3), .016)


m.add(C1.paint('#ffffff').use('bone').surface('smooth').brush(claw), 'claw.L', mirror=True)
m.add(C2.paint('#ffffff').use('bone').surface('smooth').brush(claw), 'thumb.L', mirror=True)

# ---------------------------------------------------------------- effects
for i in range(3):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.60 + .20 * i, .45, .24, 40, i).move(0, 0, .5), f'fx_wave{i}')
fxbone(m, 'fx_arc'); m.add(crescent(1.15, -66, 60, .26, ('#fff2c0', '#ffc34a', '#d2762a'), 36, .85).move(0, 0, .5), 'fx_arc')
fxbone(m, 'fx_sun'); m.add(sunring(.75, .15).move(0, 0, .5), 'fx_sun'); m.add(sunring(.52, .05, al=.75).move(0, 0, .5), 'fx_sun')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(13, .38, .028, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement
arch = lambda a, last=0: {**{b: (v, 0, 0) for b, v in zip(tb, a)}, 'sting': (last, 0, 0)}
grip = lambda o: both('thumb', 0, 0, o)
m.stance({'head': (-8, 0, 8), 'body': dict(loc=(0, 0, .04)), 'up.L': (-34, 0, 26), 'lp.L': (-10, 0, -8), **grip(16)})
ALL = [k + d for k in 'abcd' for d in ('.L', '.R')]
m.clip('idle', 90, {0: {}, 45: {'body': dict(loc=(0, 0, .02)), **arch((-2, -2, -2, 1, 2, 2)), **grip(-8), 'head': (3, 0, 0)}, 90: {}}, loop=True)
ATT, HIT, D = 64, 30, 1.05


def step(k):
    return track({}, {1: (0, 0, 0), 12 + k: (0, 0, 0), 17 + k: (0, -D * .5, .14), 22 + k: (0, -D, 0), 44 + k: (0, -D, 0), 49 + k: (0, -D * .5, .12), 54 + k: (0, 0, 0), 62: (0, 0, 0)})


IK = {n: step(3 * ((i // 2 + i % 2) % 2)) for i, n in enumerate(ALL)}
BACKW = {'body': dict(loc=(0, .16, -.06), rot=(-5, 0, 0)), **arch((-10, -10, -8, -4, 0, 0), -14), **both('up', 0, 0, -8), **grip(26)}
STAB = {'body': dict(loc=(0, -D - .10, .02), rot=(12, 0, 0)), 'head': (-10, 0, 0), **arch((14, 20, 24, 20, 14, 8), -62), **both('up', 0, 0, 22), **grip(30)}
HOLD = {**STAB, 'body': dict(loc=(0, -D - .10, -.03), rot=(13, 0, 0))}
HOME = {'body': dict(loc=(0, -D * .5, .02)), **arch((2, 2, 2, 0, 0, 0)), **grip(8)}
fx = {}
HP = A(0, -2.55, .04)
show(fx, 'fx_arc', (HIT - 4, .55, to((0, -1.55, 1.05)), (0, 0, 90)), (HIT, 1.0, to((0, -1.75, .95)), (34, 0, 90)), (HIT + 6, 1.06, to((0, -1.75, .95)), (50, 0, 90)), (HIT + 11, (1.1, 1.1, .05), to((0, -1.75, .95)), (54, 0, 90)))
for i in range(3):
    show(fx, f'fx_wave{i}', (HIT + 2 * i, .35, to(HP)), (HIT + 5 + 2 * i, 1.0, to(HP)), (HIT + 12 + 2 * i, (1.5, 1.5, .5), to(HP)), (HIT + 16 + 2 * i, (1.7, 1.7, .03), to(HP)))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .4, to(HP + A(0, 0, .2))), (HIT + 7, 1.5, to(HP + A(0, 0, .6))), (HIT + 15, 1.8, to(HP + A(0, 0, .3))), (HIT + 19, .05, to(HP)))
m.clip('attack', ATT, merged({10: BACKW, 14: BACKW, 24: {**BACKW, 'body': dict(loc=(0, -D * .8, .06), rot=(-4, 0, 0))}, HIT: STAB, HIT + 8: HOLD, 40: HOLD, 51: HOME}, fx), ik=IK, hit=HIT)
DEF, GA, GB = 60, 12, 45
SHUT = {'body': dict(loc=(0, .06, -.12), rot=(-8, 0, 0)), **both('up', -10, 0, -30), **both('claw', 0, 0, -28), **grip(-10), **arch((-4, -2, 4, 6, 6, 4), -4)}
SH2 = {**SHUT, 'body': dict(loc=(0, .18, -.16), rot=(-9, 0, 0))}
fx = {}
SPT = A(0, -1.95, .80)
show(fx, 'fx_sun', (GA - 2, .2, to(SPT)), (GA + 5, 1.0, to(SPT)), (GB - 2, 1.05, to(SPT)), (GB + 6, 1.4, to(SPT)), (GB + 7, .03, to(SPT)))
show(fx, 'fx_wave1', (8, .5, to((0, 0, .02))), (14, 1.3, to((0, 0, .02))), (22, (1.8, 1.8, .5), to((0, 0, .02))), (26, (2, 2, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: SHUT, 26: SHUT, 29: SH2, 36: SHUT, GB: SHUT}, fx), guard=(GA, GB))
SUM = 62
FLAT = {'body': dict(loc=(0, .05, -.26)), **arch((38, 34, 30, 20, 0, -10), 0), **both('up', 0, 0, -16), **grip(-10)}
TALL = {'body': dict(loc=(0, .0, .07), rot=(-7, 0, 0)), **arch((-6, -6, -4, -2, 0, 0), 8), **both('up', -18, 0, 26), **grip(34)}
fx = {}
show(fx, 'fx_wave0', (18, .6, to((0, 0, .02))), (25, 1.6, to((0, 0, .02))), (34, (2.2, 2.2, .5), to((0, 0, .02))), (39, (2.4, 2.4, .03), to((0, 0, .02))))
show(fx, 'fx_sun', (26, .3, to((0, .6, 1.5))), (34, 1.0, to((0, .6, 1.5))), (43, 1.5, to((0, .6, 1.5))), (46, .03, to((0, .6, 1.5))))
m.clip('summon', SUM, merged({0: FLAT, 14: FLAT, 30: TALL, 43: TALL}, fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-8, pitch=4, zoom=1.22), ao=0 if '--draft' in sys.argv else .5)
