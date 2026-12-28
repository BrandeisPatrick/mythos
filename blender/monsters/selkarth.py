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
# ---- eight legs: short, thick and smooth, each one soft form that runs out into a round toe
def limb(k, q, w):
    q = [A(*x) for x in q]
    for sx, d in ((1, '.L'), (-1, '.R')):
        f = A(sx, 1, 1)
        for i, n in enumerate('ulf'):
            m.bone(f'{n}{k}{d}', q[i] * f, q[i + 1] * f, f'{"ulf"[i - 1]}{k}{d}' if i else 'body')
        m.ik(k + d, (f'u{k}{d}', f'l{k}{d}', f'f{k}{d}'))
    P = [q[0], q[0] * .5 + q[1] * .5, q[1], q[1] * .5 + q[2] * .5, q[2], q[2] * .35 + q[3] * .65, q[3] + A(0, 0, w * .42)]
    g = tube(P, [w * .85, w * 1.10, w * .92, w * .95, w * .78, w * .66, w * .50], 16, 4, sharp=180); L = g.p0[:, 2].max()
    m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(lambda t: (enamel(t, .42 + .38 * t.n[:, 2], .3), t.light(.25, smoothstep(np.abs(t.n[:, 2] - .75), .2, 0), '#6fc4c8'), gold(t, t.soft(t.z - L * .90), v=.55 + 0 * t.z))), bones=[n + k + '.L' for n in 'ulf'], power=7, mirror=True)


for i, (y0, y1, x2, y2) in enumerate(((-.26, -.50, 1.00, -.78), (-.12, -.16, 1.16, -.24), (.02, .22, 1.16, .34), (.14, .54, 1.02, .92))):
    limb('abcd'[i], [(.26, y0, .43), (.56, y1, .74), (.78, (y1 + y2) / 2, .30), (x2 * .76, y2 * .90, .0)], .116)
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
C1 = tube([(.74, -.86, .56), (.82, -1.04, .57), (.86, -1.30, .59), (.84, -1.52, .60), (.74, -1.74, .59), (.58, -1.90, .57)], [(.080, .080), (.235, .185), (.240, .190), (.160, .130), (.100, .085), (.030, .028)], 18, 5, up=(0, 0, 1), sharp=180)
C2 = tube([(.70, -1.16, .56), (.56, -1.40, .57), (.47, -1.68, .59), (.44, -1.80, .59), (.50, -1.90, .57)], [(.095, .085), (.095, .085), (.080, .070), (.060, .052), (.026, .024)], 14, 5, up=(0, 0, 1), sharp=180)


def claw(t):
    L = t.z.max()
    enamel(t, .36 + .42 * t.n[:, 2] + .12 * t.noise(.3, 3, 1)); t.shade(.6, t.soft(t.z - L * .70, .10), INK)
    c = .10 - np.abs(np.abs(((t.z / .085) % 1) - .5) - .25); t.raise_(.004, c * t.soft(t.z - L * .4))
    ridge(t, t.z - .10, .016, .006)


m.add(C1.paint('#ffffff').use('bone').surface('smooth').brush(claw).tile('lacquer', plain=True), 'claw.L', mirror=True)
m.add(C2.paint('#ffffff').use('bone').surface('smooth').brush(claw).tile('lacquer', plain=True), 'thumb.L', mirror=True)

# ---------------------------------------------------------------- effects
for i in range(2):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.60 + .20 * i, .45, .24, 40, i).move(0, 0, .5), f'fx_wave{i}')
fxbone(m, 'fx_sun'); m.add(sunring(.75, .15).move(0, 0, .5), 'fx_sun'); m.add(sunring(.52, .05, al=.75).move(0, 0, .5), 'fx_sun')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(13, .38, .028, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement
arch = lambda a, last=0: {**{b: (v, 0, 0) for b, v in zip(tb, a)}, 'sting': (last, 0, 0)}
grip = lambda o: both('thumb', 0, 0, o)
m.stance({'head': (-8, 0, 8), 'body': dict(loc=(0, 0, .04)), 'up.L': (-34, 0, 26), 'lp.L': (-10, 0, -8), **grip(16)})
ALL = [k + d for k in 'abcd' for d in ('.L', '.R')]
m.clip('idle', 90, {0: {}, 45: {'body': dict(loc=(0, 0, .02)), **arch((-2, -2, -2, 1, 2, 2)), **grip(-8), 'head': (3, 0, 0)}, 90: {}}, loop=True)
ATT, HIT, D = 64, 30, 1.45


def step(k):
    return track({}, {1: (0, 0, 0), 9 + k: (0, 0, 0), 12 + k: (0, -D * .25, .15), 15 + k: (0, -D * .5, 0), 18 + k: (0, -D * .78, .13), 21 + k: (0, -D, 0), 44 + k: (0, -D, 0), 48 + k: (0, -D * .7, .13), 51 + k: (0, -D * .45, 0), 55 + k: (0, -D * .2, .12), 58 + k: (0, 0, 0), 63: (0, 0, 0)})


IK = {n: step(3 * ((i // 2 + i % 2) % 2)) for i, n in enumerate(ALL)}
REST = (11, 39, 68, 101, 131, 162, 236)                                      # which way the six links and the point of the sting look: 0 back, 90 up, 180 forward, 270 down


def whip(*a, pump=1.0):
    """The tail by the true direction of each link; it leads from its root, the bulb comes last."""
    d = [x - y for x, y in zip(a, REST)]; r = [d[0]] + [d[i] - d[i - 1] for i in range(1, 7)]
    return {**{b: (v, 0, 0) for b, v in zip(tb, r)}, 'sting': dict(rot=(r[6], 0, 0), scale=pump)}


open_, held = {**both('up', 0, 0, 20), **both('claw', 0, 0, 10), **grip(-20)}, {**both('up', -6, 0, -10), **both('claw', 0, 0, -14), **grip(14)}
B = lambda y, z=0, r=0: {'body': dict(loc=(0, y, z), rot=(r, 0, 0))}
UP_, HITS = (40, 62, 80, 92, 102, 112, 150), (78, 99, 121, 146, 167, 182, 208)
# it runs in low, holds him with both claws, and only then the tail whips over its back into him; the light goes through the sting twice
K = {0: whip(*REST), 7: {**B(.14, -.14, -3), **open_, **whip(4, 26, 50, 80, 110, 142, 214)}, 13: {**B(-D * .30, -.08, 2), **open_, **whip(10, 34, 60, 90, 118, 150, 220)}, 19: {**B(-D * .88, -.04, 4), **open_, **whip(26, 50, 72, 92, 112, 134, 190)}, 22: {**B(-D - .04, -.02, 0), **held, **whip(38, 60, 78, 90, 100, 110, 150)},
     24: {**B(-D + .02, .02, -5), **held, **whip(*UP_)}, 26: {**B(-D - .02, .04, -2), **held, **whip(58, 74, 86, 96, 104, 112, 146)}, 28: {**B(-D - .08, .06, 5), **held, **whip(74, 97, 116, 134, 147, 156, 174)}, HIT: {**B(-D - .14, .05, 10), **held, **whip(*HITS)}, 31: {**B(-D - .16, .02, 12), **held, **whip(79, 101, 125, 150, 172, 188, 217)},
     33: {**B(-D - .12, .01, 10), **held, **whip(77, 98, 120, 145, 166, 182, 210, pump=1.20)}, 35: {**B(-D - .15, .02, 11), **held, **whip(79, 100, 123, 148, 170, 185, 213, pump=.98)}, 37: {**B(-D - .10, .01, 9), **held, **whip(77, 98, 120, 145, 166, 182, 210, pump=1.18)}, 39: {**B(-D - .10, .02, 7), **held, **whip(74, 94, 114, 136, 156, 174, 206)},
     43: {**B(-D + .04, .04, -4), **open_, **whip(38, 58, 76, 90, 104, 120, 172)}, 49: {**B(-D * .66, .0, 2), **grip(4), **whip(16, 42, 68, 98, 126, 156, 228)}, 57: {**B(-D * .12, .02, 0), **whip(8, 36, 66, 100, 131, 163, 238)}, ATT: whip(*REST)}
fx = {}
HP = A(0, -3.15, 1.05)
for i, (f0, q) in enumerate(((HIT, 1), (HIT + 6, -1))):                      # a drop of light at each push
    show(fx, f'fx_grain{i}', (f0, .4, to(HP)), (f0 + 3, 1.0, to(HP + A(.1 * q, -.05, .12)), (0, 30, 0)), (f0 + 8, 1.45, to(HP + A(.2 * q, -.15, -.10)), (0, 60, 0)), (f0 + 14, .05, to(HP + A(.25 * q, -.2, -.75)), (0, 80, 0)))
m.clip('attack', ATT, merged(dense(K, ATT), fx), ik=IK, hit=HIT)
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
