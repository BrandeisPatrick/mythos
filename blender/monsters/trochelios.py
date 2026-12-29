"""Trochelios, a wheel that fell off the chariot of the sun and learned to fly: an eye for a hub, two marble wings, short flames on the rim.
It fights like a discus: it winds up, lies down flat on the air and saws straight into him, the eye upwards."""
import os
import sys
V = int(os.environ.get("V", "1"))
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from small import *

m = Wyrm('trochelios', 'Trochelios, the Wheel That Got Away', deck='Myth', role='small', attribute='LIGHT', type='Statue', level=4, atk=1500, defense=1400, accent='#f0b440', range='melee', reach=3.0,
         lore='It came off in the third bend above the sea. The chariot has limped ever since, and the sun is a little late in winter.')
MA, MA_D, GOLD, GOLD_D, OL = '#f4eff4', '#b9adc4', '#eaa62e', '#9a5a14', '#3f4628'
Z = .90; c = A(0, 0, Z); an = np.linspace(0, 2 * pi, 144, endpoint=False)
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', c, c + UP * .3, 'root'); m.bone('wheel', c, c + UP * .3, 'body')
for s_, q in (('.L', 1), ('.R', -1)): m.bone('wing' + s_, (q * .08, .17, Z + .02), (q * .4, .2, Z + .3), 'body')

prof = [(.045, .46), (.09, .49), (.09, .655), (.05, .69), (-.05, .69), (-.09, .655), (-.09, .49), (-.045, .46)]


def rim(t):
    """Gold with one dark band, and on it a running key pattern, drawn big."""
    r = np.hypot(t.wx, t.wz - Z); a = np.arctan2(t.wx, t.wz - Z); side = np.abs(t.n[:, 1]) > .7
    t.paint(t.ramp(r, [(.46, GOLD_D), (.53, GOLD), (.68, '#ffd27a')])); t.paint(OL, t.band(r, .573, .115, .004) * side)
    u = (a / (2 * pi) * 18) % 1; v = (r - .5255) / .095; L = lambda d, w=.085: t.soft(w - np.abs(d), .03)
    k = np.maximum.reduce([L(v - .10) * (u < .92), L(u - .08) * (v > .1) * (v < .9), L(v - .90) * (u > .05) * (u < .72), L(u - .68) * (v > .36) * (v < .92), L(v - .40) * (u > .34) * (u < .72), L(u - .92) * (v < .12)])
    t.paint(MA, k * side * (v > 0) * (v < 1))


m.add(grid([[(r * cos(a), y, Z + r * sin(a)) for a in an] for y, r in prof + prof[:1]], sharp=45).paint('#ffffff').use('bone').surface('smooth').brush(rim), 'wheel')
for k in range(8):
    a = pi * k / 4 + pi / 8; d = A(cos(a), 0, sin(a)); m.add(tube([c + d * .16, c + d * .32, c + d * .49], [.045, .033, .050], sides=12, res=3).grad('#ffffff', MA_D, 'z').use('stone').surface('smooth'), 'wheel')
for k in range(12):                                                          # flames all round: whichever way it turns, it burns
    a = pi * k / 6 + .26; d = A(cos(a), 0, sin(a)); s = A(-sin(a), 0, cos(a)); g = tube([c + d * .67, c + d * .76 - s * .035, c + d * .84 + s * .03, c + d * .90 + s * .085], [.058, .050, .028, .004], sides=10, res=4)
    r_ = np.hypot(g.v[:, 0], g.v[:, 2] - Z); g.col[:, :3] = ramp([(.68, '#e8641c'), (.90, '#ffd766')], r_); m.add(g.use('bone').surface('smooth'), 'wheel')
m.add(lathe([(.01, -.13), (.13, -.13), (.205, -.09), (.215, 0), (.205, .09), (.13, .13), (.01, .13)], 40, 3, 60).rot(90).move(*c).paint(GOLD).use('bone').surface('smooth'), 'body')


if V == 1:                                                                    # the hub: a rose of gold, eight petals in relief, turned with the wheel
    for q in (1, -1):
        for k in range(8):
            a = pi * k / 4; d = A(cos(a), 0, sin(a)); m.add(tube([c + d * .02 + A(0, -q * .165, 0), c + d * .09 + A(0, -q * .175, 0), c + d * .175 + A(0, -q * .125, 0)], [.022, .050, .010], sides=12, res=4).paint('#ffd27a' if k % 2 else OL).use('bone').surface('smooth'), 'wheel')
        m.add(ball((.045, .030, .045), 20, 12).move(0, -q * .18, Z).paint(MA).use('bone').surface('smooth'), 'wheel')
else:                                                                         # the axle it broke off with: a square stub of marble, a gold band round it, the pin still in it
    m.add(tube([c + A(0, .30, 0), c + A(0, -.10, 0), c + A(0, -.40, 0)], [.10, .10, .092], sides=4, res=2, cap='flat', sharp=30).grad(MA, MA_D, 'z').use('stone').surface('smooth'), 'body')
    for y in (-.20, .20): m.add(lathe([(.098, -.028), (.132, -.028), (.132, .028), (.098, .028), (.098, -.028)], 32, 1, 30).rot(90).move(*(c + A(0, y, 0))).paint(GOLD).use('bone').surface('smooth'), 'body')
    m.add(tube([c + A(-.13, -.31, .13), c + A(0, -.31, 0), c + A(.13, -.31, -.13)], [.026, .026, .026], sides=10, res=2).paint(OL).use('bone').surface('smooth'), 'body'); m.add(ball(.044, 16, 10).move(*(c + A(-.14, -.31, .14))).paint(GOLD).use('bone').surface('smooth'), 'body')
    for i, (x, z, r) in enumerate(((.03, .03, .036), (-.04, .01, .030), (.015, -.045, .028))): m.add(tube([c + A(x, -.38, z), c + A(x * 1.2, -.44, z * 1.2), c + A(x * 1.5, -.47 - .03 * i, z * 1.4)], [r, r * .8, .004], sides=6, res=2, sharp=30).paint(MA).use('stone'), 'body')      # splinters where it tore


def feather(o, d, Ln, w, col):
    d = unit(d); n = A(0, -1, .1); n = unit(n - d * n.dot(d)); s = np.cross(d, n); P = []
    for v in np.linspace(0, 1, 8):
        w_ = w * (sin(pi * min(v * .72 + .16, 1)) ** .7) * (1 if v < .93 else .45); p = A(*o) + d * Ln * v + n * (.05 * sin(v * 3)); P.append([p + s * w_ * cos(a) + n * .014 * sin(a) for a in np.linspace(0, 2 * pi, 8, endpoint=False)])
    P.append([np.mean(P[-1], 0) + d * w * .35] * 8); return grid(P, sharp=60, flip=True).paint(col).use('stone').surface('smooth')


for s_, q in (('.L', 1), ('.R', -1)):
    for row, (n_, L0, w0, y0) in enumerate(((6, 1.18, .105, .15), (5, .72, .088, .21))):
        for i in range(n_):
            a = math.radians(62 - 15 * i); m.add(feather((q * .08, y0 + .012 * i, Z + .02), (q * cos(a), .16, sin(a)), L0 * (1 - .10 * i), w0, '#ffffff' if row == 0 else '#f6d890'), 'wing' + s_)

SUN = ('#fff6d8', '#ffc84a', '#e8641c')
for i in range(6): fx_drop(m, f'fx_fire{i}', SUN, .55, .13)
fxbone(m, 'fx_sun'); m.add(sunring(.80, .16, cols=('#ffe9a0', '#f08a1c'), al=1.).move(0, 0, .5) + sunring(.42, .08, cols=('#ffe9a0', '#f08a1c'), al=1.).move(0, 0, .5), 'fx_sun')
fx_ring(m, 'fx_land', SUN, 1.0, .30)

m.stance({})


def P(b, spin=0, flap=0, back=0, ws=1., wl=(0, 0)):
    """spin: the wheel round its axle; flap: wings up (+) or down; back: wings folded to the back."""
    p = {'body': b, 'wheel': (0, spin, 0)}
    for s_, q in (('.L', 1), ('.R', -1)): p['wing' + s_] = dict(rot=(0, -q * flap, q * back), scale=ws, loc=(0, wl[0], wl[1]))
    return p


K = {}
for i in range(8): K[12 * i] = P(body(0, .07 if i % 2 else .02, 2, yaw=(0, 8, 12, 6, 0, -8, -12, -6)[i], roll=(0, 3, 0, -3)[i % 4]), 24 * i, 16 if i % 2 else -10)
K[96] = P(body(0, .02, 2), 0, -10)
m.clip('idle', 96, dense({f: {**p, 'wheel': (0, 14 * sin(2 * pi * f / 96), 0)} for f, p in K.items()} | {0: P(body(0, .02, 2), 0, -10)}, 96), loop=True)

ATT, HIT = 64, 28                                                            # it turns away like a thrower, lies down flat, and goes straight in; the wheel saws, the eye looks up
K = {0: P(body()), 8: P(body(.20, .06, -10, yaw=-58), -60, 24), 13: P(body(.16, .26, -52, yaw=20), 60, 10, 30), 17: P(body(-.20, .34, -80), 300, 0, 62, .9), 22: P(body(-1.05, .30, -84), 700, 0, 70, .85), HIT: P(body(-2.02, .24, -80, 1.05), 1220, 0, 70, .85),
     HIT + 5: P(body(-2.20, .30, -76, 1.05), 1660, 0, 66, .85), HIT + 9: P(body(-1.95, .52, -52), 1900, 20, 30), HIT + 15: P(body(-1.30, .72, -14), 2080, 40, 0), HIT + 21: P(body(-.72, .46, 0), 2130, -14), HIT + 27: P(body(-.26, .18, -4), 2150, 26), HIT + 32: P(body(-.04, .02, 3), 2160, -8), ATT: P(body(), 2160)}
fx = {}; HP = A(0, -2.85, 1.05)
for i in range(6):
    a = 2 * pi * i / 6; d = A(cos(a), 0, sin(a)); yy = -math.degrees(math.atan2(d[0], d[2]))
    show(fx, f'fx_fire{i}', (HIT, .4, to(HP + d * .15), (-90, yy, 0)), (HIT + 4, 1.1, to(HP + d * .65), (-90, yy, 0)), (HIT + 9, .85, to(HP + d * 1.05), (-90, yy, 0)), (HIT + 13, .03, to(HP + d * 1.2), (-90, yy, 0)))
m.clip('attack', ATT, merged(dense(K, ATT), fx), hit=HIT)

DEF, GA, GB = 62, 12, 46                                                     # it closes its wings before it, one over the other, like two shields of marble; behind them the wheel turns and burns
W = lambda y, r, sp, f=-22, s=1.12, c_=-146: P(body(y, -.06, r, s), sp, f, c_, 1.42, (-.44, -.34))
K = {0: P(body()), 5: P(body(.08, .12, -10), -30, 40, 30, 1.1), 8: P(body(.0, .06, 0, 1.06), 60, 10, -60, 1.3, (-.30, -.15)), GA: W(-.04, 4, 200), 24: W(-.04, 5, 780, -18), 29: W(.30, -20, 960, -30, (1.16, 1.0, 1.04), -132), 35: W(.12, 6, 1240, -16, 1.12, -152), 40: W(.10, 0, 1420), GB: W(.02, 4, 1640), 51: P(body(0, .10, -6, 1.08), 1720, 34, -40, 1.25, (-.2, 0)), 56: P(body(0, .02, 3), 1790, -16, 10, 1.02), DEF: P(body(), 1800)}
fx = {}; SP = A(0, -.95, .92)
show(fx, 'fx_sun', (GA - 2, .3, to(SP)), (GA + 4, 1.05, to(SP), (0, 60, 0)), (GB - 3, 1.1, to(SP), (0, 340, 0)), (GB + 4, 1.15, to(SP), (0, 400, 0)), (GB + 6, .03, to(SP), (0, 410, 0)))
m.clip('defend', DEF, merged(dense(K, DEF), fx), guard=(GA, GB))

SUM = 66                                                                     # it comes down out of the sky on beating wings, too fast, lands on its rim and wobbles like a coin until it stands
K = {0: P(body(.0, 3.3, 10), 0, 46), 5: P(body(0, 2.75, 6), 40, -26), 10: P(body(0, 2.10, 8), 90, 44), 15: P(body(0, 1.10, 6), 160, -20), 20: P(body(0, -.03, 0, (1.10, 1., .86)), 230, -34), 25: P(body(0, .20, 0, roll=9, yaw=24), 290, 34), 30: P(body(0, 0, -9, (1.04, 1., .95), yaw=-10, roll=-12), 330, -14),
     36: P(body(0, .03, 7, yaw=8, roll=9), 352, 18), 42: P(body(0, 0, -5, yaw=-5, roll=-6), 364, -6), 48: P(body(0, .02, 3, roll=4), 366, 30), 55: P(body(0, .03, 0), 362, 34), SUM: P(body(), 360)}
fx = {}
show(fx, 'fx_land', (20, .5, to((0, 0, .04))), (25, 1.3, to((0, 0, .04))), (31, 1.7, to((0, 0, .04))), (35, .03, to((0, 0, .04))))
show(fx, 'fx_sun', (46, .2, to((0, -.20, .82))), (52, 1.0, to((0, -.20, .82)), (0, 40, 0)), (59, 1.45, to((0, -.20, .82)), (0, 70, 0)), (63, .03, to((0, -.20, .82)), (0, 80, 0)))
m.clip('summon', SUM, merged(dense(K, SUM), fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=12, yaw=30, pitch=8, zoom=1.10), ao=0)
