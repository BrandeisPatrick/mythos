"""Ursvald, a bear cub with a grown warrior's shield. It is far too big for him, so he uses it for what he knows: as a sledge.
He throws it down, jumps on it with his belly and shoots straight across the ice into him."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from small import *

m = Wyrm('ursvald', 'Ursvald, Shield and Sledge', deck='Norse', role='small', attribute='WATER', type='Beast', level=4, atk=1400, defense=1600, accent='#8fd0ff', range='melee', reach=3.0,
         lore='His father carried that shield through nine wars. Ursvald has carried it up the same hill nine times today.')
WH, ICE_, SL, DK = '#cfe2f7', '#6fa6da', '#5f86b4', '#26344c'
SC = A(0, .62, .74); SN = unit(A(0, .80, .60))
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', (0, .10, .40), (0, .10, .8), 'root'); m.bone('head', (0, -.20, .72), (0, -.5, .86), 'body'); m.bone('shield', SC, SC + SN * .3, 'body')
for s_, q in (('.L', 1), ('.R', -1)): m.bone('paw' + s_, (q * .28, -.24, .30), (q * .28, -.40, .12), 'body'); m.bone('foot' + s_, (q * .34, .26, .30), (q * .34, .30, .12), 'body')
g = fuse([ball((.52, .56, .50), 40, 26).move(0, .10, .50), ball((.36, .34, .32), 34, 22).move(0, -.34, .86), ball((.18, .17, .13), 24, 16).move(0, -.64, .79), *[ball((.125, .07, .12), 18, 14).move(q * .27, -.28, 1.15) for q in (1, -1)], ball(.11).move(0, .66, .50)], voxel=.022, smooth=10, tris=9000)


def fur(t):
    x = np.abs(t.wx); t.paint(t.ramp(t.wz + .35 * t.wy, [(-.2, ICE_), (.25, WH), (.9, WH)]))
    t.paint(SL, t.soft(.062 - np.hypot(x - .27, t.wz - 1.155), .01) * (t.wy < -.31)); t.paint(DK, t.soft(.052 - np.hypot(x * .8, (t.wz - .845) * 1.2), .008) * (t.wy < -.72)); t.shade(.7, t.soft(.008 - x, .004) * (t.wz > .72) * (t.wz < .83) * (t.wy < -.70), DK)


k = sm(((g.v[:, 1] - .10) * -.44 + (g.v[:, 2] - .5) * .36) / .568, .24, .44); g.w = ('map', {'head': k, 'body': 1 - k}, 0)
m.add(g.paint('#ffffff').surface('smooth').brush(fur))
for s_, q in (('.L', 1), ('.R', -1)):
    for n, r, p in (('paw', (.17, .22, .15), (q * .28, -.36, .14)), ('foot', (.17, .24, .16), (q * .34, .34, .15))): m.add(ball(r, 22, 14, sharp=180).move(*p).grad(SL, '#a9cbee', 'z').surface('smooth'), n + s_)
    wet_eye(m, 'head', (q * .165, -.635, .935), .050, look=(q * .4, -.9, .15), rim=DK)
X_ = A(1, 0, 0); Y_ = np.cross(SN, X_)
sh = lathe([(.01, -.03), (.44, -.02), (.50, .0), (.50, .045), (.44, .06), (.16, .085), (.15, .13), (.09, .17), (.01, .18)], 52, 3, 50)


def shield(t):
    r = np.hypot(t.x, t.y); a = np.arctan2(t.y, t.x); k = np.floor((a / (2 * pi) * 8) % 8) % 2
    t.paint('#3f78b8'); t.paint('#f2ead8', k * (r < .44)); t.paint(DK, t.soft(.010 - np.abs(sin(a * 4)) * r * .25, .004) * (r < .44)); t.paint('#e0903a', t.band(r, .30, .030, .004)); t.paint('#d8a24a', (r > .438) * 1.); t.paint('#d8a24a', (r < .165) * 1.); t.paint(DK, t.soft(.018 - np.hypot(((a / (2 * pi) * 12) % 1 - .5) * .25, r - .47), .004))


sh.p0 = sh.v.copy(); v = sh.v.copy(); sh.v = SC + np.outer(v[:, 0], X_) + np.outer(v[:, 1], Y_) + np.outer(v[:, 2], SN); m.add(sh.paint('#ffffff').surface('smooth').use('bone').brush(shield), 'shield')
R_ = [A(*p) * A(1.10, 1.06, 1) for p in ((.36, .50, .80), (.44, .14, .74), (.36, -.20, .62), (.14, -.42, .52), (-.14, -.44, .47), (-.40, -.18, .42), (-.50, .14, .44), (-.42, .44, .56))]
Q = spline(np.array(R_), 12); s0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N_ = np.cross(T, UP); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); B_ = np.cross(T, N_)
for k in range(2):
    a = s0 * 20 + pi * k; m.add(tube((Q + (N_ * cos(a)[:, None] + B_ * sin(a)[:, None]) * .026)[::2], .030, sides=8, res=2).paint(('#e0903a', '#8a4a1c')[k]).surface('smooth'), 'body')
m.add(lathe([(.01, -.03), (.085, -.02), (.085, .02), (.05, .04), (.01, .045)], 22, 2, 50).rot(90).move(0, -.50, .49).paint('#d8a24a').use('metal').surface('smooth'), 'body')

SNOW = ('#ffffff', '#cfe8ff', '#7ab8f0')
for i in range(2): fxbone(m, f'fx_snow{i}'); m.add(grains(18, .44, .055, i + 5, col=('#ffffff', '#cfe8ff')).move(0, 0, .5), f'fx_snow{i}')
fxbone(m, 'fx_wave'); m.add(sandring(.70, .42, .24, 40, 3, cols=('#8fc4f0', '#ffffff')).move(0, 0, .5), 'fx_wave')
fx_ring(m, 'fx_hit', SNOW, .80, .32)

m.stance({})
FLAT = dict(loc=(0, -.66, -.66), rot=(-127, 0, 0), scale=1.12)               # the shield under him, its boss on the ice
BACK = dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.)


def P(b, head=(0, 0, 0), shield=None, paws=(0, 0), feet=(0, 0), out=0):
    """paws, feet: swing forwards (+) left and right; out: all four spread to the side."""
    p = {'body': b, 'head': head, 'shield': shield or BACK}
    for i, (s_, q) in enumerate((('.L', 1), ('.R', -1))): p['paw' + s_] = (-paws[i], -q * out, 0); p['foot' + s_] = (-feet[i], -q * out, 0)
    return p


m.clip('idle', 96, dense({0: P(body()), 12: P(body(0, .01, 0, (1.01, 1.01, 1.02)), (0, 0, 12)), 26: P(body(), (4, 8, 16)), 38: P(body(0, .01, 0, (1.01, 1.01, 1.02)), (-6, 0, 0)), 50: P(body(0, 0, 2, roll=2), (-8, -8, -16)), 60: P(body(0, 0, 0), (0, 0, -6)), 66: P(body(0, .05, -5, (.98, .98, 1.04)), (-10, 0, 0), dict(loc=(0, .02, .07), rot=(-6, 0, 0), scale=1.)), 71: P(body(0, -.02, 2, (1.03, 1.03, .96)), (6, 0, 0)), 82: P(body(0, .01, 0), (0, 4, 6))}, 96), loop=True)

ATT, HIT = 74, 32
LIE = lambda y, r=8, yaw=0, z=.06, s=1.: P(body(y, z, r, s, yaw), (-22, 0, 0), FLAT, (62, 62), (-70, -70), 16)
K = {0: P(body()), 7: P(body(.12, -.04, -8, (1.04, 1.04, .94)), (-10, 0, 0)), 12: P(body(.10, .46, -18, (.96, .96, 1.06)), (-6, 0, 0), dict(loc=(0, -.30, .30), rot=(-70, 0, 0), scale=1.06), (40, 40), (20, 20)), 17: LIE(-.05, 6, z=.22), 20: LIE(-.22, 8, z=.04, s=(1.05, 1.05, .92)), 26: LIE(-1.05, 8), HIT: LIE(-1.98, 10),
     HIT + 3: LIE(-2.10, 14, s=(1.06, .94, 1.04)), HIT + 8: LIE(-1.85, -4, 60, .16), HIT + 16: LIE(-1.20, 2, 220, .05), HIT + 24: LIE(-.52, 0, 335, .05), HIT + 29: LIE(-.22, 0, 360, .05), HIT + 34: P(body(-.05, .40, -10, (.96, .96, 1.06), 360), (-8, 0, 0), dict(loc=(0, -.10, .34), rot=(-50, 0, 0), scale=1.04), (20, 20), (10, 10)), HIT + 38: P(body(0, -.03, 4, (1.06, 1.06, .92), 360), (8, 0, 0)), ATT: P(body(yaw=360))}
fx = {}; HP = A(0, -2.80, .95)
show(fx, 'fx_hit', (HIT, .4, to(HP), (80, 0, 0)), (HIT + 4, 1.2, to(HP), (80, 0, 0)), (HIT + 9, 1.5, to(HP), (80, 0, 0)), (HIT + 12, .03, to(HP), (80, 0, 0)))
show(fx, 'fx_snow0', (18, .3, to((0, .5, .10))), (23, .9, to((0, -.1, .22)), (90, 0, 0)), (29, 1.1, to((0, -.95, .25)), (200, 0, 0)), (34, .9, to((0, -1.3, .15)), (260, 0, 0)), (37, .03, to((0, -1.3, .1)), (260, 0, 0)))
show(fx, 'fx_snow1', (HIT, .4, to(HP - UP * .2)), (HIT + 5, 1.3, to(HP + UP * .15), (40, 0, 60)), (HIT + 12, 1.5, to(HP - UP * .15), (90, 0, 120)), (HIT + 18, .03, to(HP - UP * .7), (120, 0, 160)))
m.clip('attack', ATT, merged(dense(K, ATT), fx), hit=HIT)

DEF, GA, GB = 64, 12, 46                                                     # he turns his back on him: now the shield is in front, and there is nothing else to be seen
T_ = lambda y=0, r=10, z=-.04, h=26: P(body(y, z, r, (1.04, 1.04, .94), 180), (h, 0, 0), dict(loc=(0, .06, -.06), rot=(28, 0, 0), scale=1.34), (-10, -10), (10, 10))
K = {0: P(body()), 5: P(body(0, .16, 0, (.97, .97, 1.05), 70)), GA: T_(), 24: T_(0, 11), 29: T_(.26, 26, -.05, 34), 35: T_(.12, 6), 40: T_(.12, 12, h=-6), GB: T_(.08, 10, h=-4), 53: P(body(.02, .14, 0, (.97, .97, 1.05), 290)), 58: P(body(0, -.02, 2, (1.04, 1.04, .95), 360)), DEF: P(body(yaw=360))}
fx = {}; show(fx, 'fx_wave', (GA - 3, .5, to((0, 0, .02))), (GA + 3, 1.2, to((0, 0, .02))), (GA + 9, (1.6, 1.6, .5), to((0, 0, .02))), (GA + 12, (1.7, 1.7, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged(dense(K, DEF), fx), guard=(GA, GB))

SUM = 72                                                                     # he comes down the hill on it, turning and turning, falls off, and puts it on
K = {0: LIE(3.6, 2, -640, .60), 9: LIE(2.2, 4, -470, .24), 18: LIE(.95, 2, -260, .05), 27: LIE(.18, 0, -70, .05), 32: LIE(0, -2, -8, .05), 37: P(body(0, .55, -14, (.95, .95, 1.08)), (-10, 0, 0), dict(loc=(0, -.10, .40), rot=(-60, 0, 0), scale=1.05), (30, 30), (16, 16)), 42: P(body(0, -.04, 4, (1.10, 1.10, .88)), (10, 0, 0)), 47: P(body(0, .02, 0, roll=5), (0, 0, 20)), 52: P(body(0, 0, 0, roll=-5), (0, 0, -20)), 57: P(body(0, 0, 0, roll=3), (0, 0, 14)), 63: P(body(0, .01, -2), (-10, 0, 0))}
fx = {}
show(fx, 'fx_snow0', (6, .4, to((0, 2.9, .4))), (12, 1.0, to((0, 2.0, .25)), (90, 0, 90)), (20, 1.1, to((0, .9, .22)), (180, 0, 200)), (28, .9, to((0, .3, .18)), (220, 0, 260)), (33, .03, to((0, .2, .1)), (220, 0, 260)))
show(fx, 'fx_wave', (41, .5, to((0, 0, .02))), (46, 1.25, to((0, 0, .02))), (53, (1.7, 1.7, .5), to((0, 0, .02))), (57, (1.8, 1.8, .03), to((0, 0, .02))))
m.clip('summon', SUM, merged(dense(K, SUM), fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=32, pitch=8, zoom=1.08), ao=0)
