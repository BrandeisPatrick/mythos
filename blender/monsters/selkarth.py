"""Selkarth, a real scorpion of black enamel; the bulb of its sting is a drop of light. No mask, no plates: the living animal, whole."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('selkarth', 'Selkarth, Seal of the Tomb', deck='Egypt', role='small', attribute='EARTH', type='Insect', level=4, atk=1700, defense=1600, accent='#ffb347', range='melee', reach=3.0,
           lore='The architects drew it over the door as a warning. It took up the post the same evening and has not asked for wages.')
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', (0, .10, .46), (0, -.25, .50), 'root'); m.bone('head', (0, -.36, .50), (0, -.60, .50), 'body')
# ---- the shield of the head, two bead eyes on it, two small jaws
def shield(t):
    x, y, z = t.wx, t.wy, t.wz
    enamel(t, .30 + .42 * t.n[:, 2])
    mid = t.soft(.010 - np.abs(x)) * (t.n[:, 2] > 0) * t.soft(y + .62); t.shade(.8, mid, INK); t.raise_(-.010, mid)
    for q in (.16, .30):                                                    # keels that run to the front corners
        d = np.abs(np.abs(x) - q * np.interp(y, [-.70, -.10], [.55, 1.])); t.light(.35, t.soft(.018 - d, .015) * (t.n[:, 2] > .2), '#6fc4c8'); t.raise_(.010, t.soft(.016 - d, .015) * (t.n[:, 2] > .2))
    t.paint(t.ramp(np.clip(-t.n[:, 2], 0, 1), [(0, NIGHT), (1, '#2a2338')]), t.soft(-.35 - t.n[:, 2]))


m.add(beast([ball((.37, .34, .17), 34, 20).move(0, -.32, .51), ball((.27, .16, .12), 24, 14).move(0, -.56, .50)], .024, 5, 2600).brush(shield).tile('lacquer', plain=True), 'body')
for sx in (1, -1):
    m.add(ball((.030, .036, .030), 12, 8).move(sx * .050, -.44, .675).paint('#0a0508').use('gem'), 'body')
    m.add(tube([(sx * .09, -.62, .47), (sx * .11, -.76, .46), (sx * .07, -.86, .42)], [.060, .058, .004], 10, 4, sharp=180).paint(NIGHT).use('bone').surface('smooth'), 'head')


# ---- the back: seven overlapping rings
def back(t):
    f = t.q * 7; f = f - np.floor(f)
    up = np.clip(t.n[:, 2], 0, 1)
    enamel(t, .16 + .40 * up + .22 * f * up); t.raise_(.020, f)
    t.shade(.85, t.soft(.016 - np.minimum(f, 1 - f) * t.L / 7), INK)
    g = t.soft(.007 - np.abs(1 - f - .11) * t.L / 7) * (up > .15); gold(t, g, v=.35 + 0 * f)
    t.paint('#2a2338', t.soft(-.4 - t.n[:, 2]))


m.ringed([(0, -.20, .50), (0, .0, .51), (0, .25, .51), (0, .48, .50), (0, .66, .49)], [(.36, .16), (.42, .20), (.41, .20), (.31, .17), (.18, .13)], back, ['body'], 32, 9)
# ---- eight legs
for i, (y0, y1, x2, y2) in enumerate(((-.26, -.50, 1.00, -.78), (-.12, -.16, 1.16, -.24), (.02, .22, 1.16, .34), (.14, .54, 1.02, .92))):
    shank(m, 'abcd'[i], [(.28, y0, .44), (.62, y1, .78), (.90, (y1 + y2) / 2, .28), (x2, y2, .0)], .066, teeth=(.55, .9), long=.8)
# ---- the tail: five swelling links
TP = [(0, .50, .50), (0, .80, .56), (0, 1.10, .80), (0, 1.26, 1.20), (0, 1.18, 1.62), (0, .90, 1.94), (0, .54, 2.06)]
tb = m.chain('tail', TP, 'body')


def tail(t):
    u = t.s / t.L * 6; f = np.abs(u - np.round(u)) * t.L / 6
    a = np.arctan2(t.x, t.y)
    enamel(t, .34 + .30 * np.cos(a) + .12 * t.q)
    k = np.abs(np.abs(a) - .62); r = t.soft(.020 - k * .12, .012) * t.soft(f - .05, .03); t.light(.45, r, '#7fd0d2'); t.raise_(.014, r)      # keels along each link
    t.shade(.8, t.soft(.020 - f), INK); gold(t, t.soft(.007 - np.abs(f - .040)), v=.4 + 0 * f)


m.ringed(TP, [(.18, .14), (.175, .160), (.170, .165), (.165, .160), (.160, .155), (.150, .145), (.110, .105)], tail, ['body'] + tb, 20, 6, bead=.32, segs=6)
# ---- the sting: a bulb of light held by a black hook
SP = [(0, .54, 2.06), (0, .36, 2.08), (0, .16, 1.98), (0, .0, 1.74), (0, -.08, 1.44), (0, -.06, 1.16)]
m.bone('sting', SP[0], SP[3], tb[-1])
BC = A(0, .24, 2.03); BD = unit(A(0, -.86, -.50))
dr = ball((.255, .255, .33), 26, 18); dr.col[:, :3] = ramp([(0, '#fff6d8'), (.55, '#ffcf62'), (1, '#ff8f24')], np.abs(dr.v[:, 2]) / .33)
m.add(dr.aim(BC, BD, UP).use('glow:#ffb347'), 'sting')
for a_ in (0, 90, 180, 270):                                                # four thin black ribs clasp the light
    c_, s2 = cos(math.radians(a_ + 45)), sin(math.radians(a_ + 45))
    p_ = np.array([(c_ * .272 * sin(b), s2 * .272 * sin(b), -.345 * cos(b)) for b in np.linspace(.25, pi - .35, 12)])
    X = unit(np.cross(BD, (1, 0, 0)))
    m.add(tube(np.array([BC + A(1, 0, 0) * x + X * y + BD * z for x, y, z in p_]), [.034] * 12, 8, 1, sharp=180).paint(NIGHT).use('bone').surface('smooth'), 'sting')
m.ringed([SP[2] + A(0, -.05, -.10), SP[3], SP[4], SP[5]], [.150, .105, .055, .003], lambda t: (enamel(t, .45 + .2 * t.n[:, 1]), gold(t, t.soft(t.s - t.L * .72), v=.6 + 0 * t.s)), ['sting'], 18, 6, power=8)
# ---- the claws: an arm, and a hand that opens
shank_ = [(.28, -.46, .50), (.72, -.60, .62), (.74, -.92, .56)]
for sx, d in ((1, '.L'), (-1, '.R')):
    f = A(sx, 1, 1); m.bone('up' + d, A(*shank_[0]) * f, A(*shank_[1]) * f, 'body'); m.bone('lp' + d, A(*shank_[1]) * f, A(*shank_[2]) * f, 'up' + d)
    m.bone('claw' + d, (sx * .74, -.92, .56), (sx * .60, -1.55, .56), 'lp' + d); m.bone('thumb' + d, (sx * .60, -1.16, .56), (sx * .42, -1.55, .56), 'claw' + d)
arm = lambda t: enamel(t, .40 + .36 * t.n[:, 2])
m.add(tube([shank_[0], A(*shank_[0]) * .5 + A(*shank_[1]) * .5, shank_[1]], [.075, .110, .085], 14, 5, sharp=180).paint('#ffffff').use('bone').surface('smooth').brush(arm), 'up.L', mirror=True)
m.add(tube([shank_[1], A(*shank_[1]) * .5 + A(*shank_[2]) * .5, shank_[2]], [.085, .125, .080], 14, 5, sharp=180).paint('#ffffff').use('bone').surface('smooth').brush(arm), 'lp.L', mirror=True)
C1 = tube([(.74, -.86, .56), (.82, -1.04, .57), (.86, -1.30, .59), (.84, -1.58, .61), (.72, -1.92, .60), (.50, -2.18, .56)], [(.070, .070), (.200, .150), (.195, .150), (.110, .090), (.070, .060), (.004, .004)], 18, 5, up=(0, 0, 1), sharp=180)
C2 = tube([(.70, -1.16, .56), (.56, -1.40, .57), (.47, -1.68, .59), (.43, -1.94, .59), (.46, -2.12, .57)], [(.085, .075), (.080, .070), (.062, .055), (.044, .038), (.004, .004)], 14, 5, up=(0, 0, 1), sharp=180)


def claw(t):
    L = t.z.max()
    enamel(t, .36 + .42 * t.n[:, 2] + .12 * t.noise(.3, 3, 1)); t.shade(.6, t.soft(t.z - L * .70, .10), INK)
    c = .10 - np.abs(np.abs(((t.z / .085) % 1) - .5) - .25); t.raise_(.004, c * t.soft(t.z - L * .4))
    ridge(t, t.z - .10, .016, .006)


m.add(C1.paint('#ffffff').use('bone').surface('smooth').brush(claw).tile('lacquer', plain=True), 'claw.L', mirror=True)
m.add(C2.paint('#ffffff').use('bone').surface('smooth').brush(claw).tile('lacquer', plain=True), 'thumb.L', mirror=True)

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
FLAT = {'body': dict(loc=(0, .05, -.26)), **arch((28, 24, 20, 12, 0, -10), 0), **both('up', 0, 0, -16), **grip(-10)}
TALL = {'body': dict(loc=(0, .0, .07), rot=(-7, 0, 0)), **arch((-6, -6, -4, -2, 0, 0), 8), **both('up', -18, 0, 26), **grip(34)}
fx = {}
show(fx, 'fx_wave0', (18, .6, to((0, 0, .02))), (25, 1.6, to((0, 0, .02))), (34, (2.2, 2.2, .5), to((0, 0, .02))), (39, (2.4, 2.4, .03), to((0, 0, .02))))
show(fx, 'fx_sun', (26, .3, to((0, .3, 1.95))), (34, 1.0, to((0, .3, 1.95))), (43, 1.5, to((0, .3, 1.95))), (46, .03, to((0, .3, 1.95))))
m.clip('summon', SUM, merged({0: FLAT, 14: FLAT, 30: TALL, 43: TALL}, fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-36, pitch=8, zoom=1.18), ao=0 if '--draft' in sys.argv else .5)
