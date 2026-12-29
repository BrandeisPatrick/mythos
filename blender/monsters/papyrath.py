"""Papyrath, a real night moth, whole and dark; on its great wings lies the ceiling of a tomb: rows of golden stars on midnight blue, dawn along the hem."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('papyrath', 'Papyrath, Book of the Going Down', deck='Egypt', role='boss', attribute='DARK', type='Insect', level=7, atk=2600, defense=2600, accent='#ffb347', range='ranged',
           lore='The priests wrote every way out of the underworld on it and hung it up to dry. In the morning it had read itself and left by the shortest one.')
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, .10, 1.70), (0, -.20, 2.20), 'root'); m.bone('head', (0, -.26, 2.36), (0, -.40, 2.80), 'body')
AP = [(0, -.26, 2.42), (0, -.16, 2.14), (0, .0, 1.80), (0, .18, 1.40), (0, .34, 1.02), (0, .42, .72), (0, .42, .50)]
ab = m.chain('ab', [(0, .0, 1.80), (0, .26, 1.22), (0, .42, .50)], 'body')


def fur(t):                                                                 # velvet: dark, soft, a lighter edge on every ring
    f = t.q * 9; f = f - np.floor(f); a = np.arctan2(t.x, t.y)
    t.paint(t.ramp(np.clip(.25 + .45 * f + .25 * t.noise(.12, 3, 2), 0, 1), [(0, INK), (.55, '#15213f'), (1, '#3a3f74')]))
    ab_ = t.soft(t.s - .78, .05); t.shade(.7, ab_ * smoothstep(np.abs(f - .5), .38, .5), INK); t.raise_(.022, ab_ * f)
    ln = ab_ * t.soft(.012 - np.abs(f - .86) * t.L / 9); gold(t, ln, v=.40 + 0 * f)
    t.light(.30, (1 - ab_) * smoothstep(t.noise(.05, 6, 2), .55, .8), '#6d78b8')


m.ringed(AP, [(.22, .22), (.40, .37), (.42, .39), (.34, .33), (.25, .24), (.15, .15), (.01, .01)], fur, ['body'] + ab, 32, 8, up=(1, 0, 0))
# ---- the head: small, two dark bead eyes, a curled tongue, feelers like combs laid out sideways
HC = A(0, -.46, 2.56)
m.add(ball((.215, .20, .19), 26, 16).move(*HC).use('bone').surface('smooth').brush(lambda t: (t.paint(t.ramp(np.clip(.4 + .4 * t.n[:, 2] + .3 * (t.noise(.05, 3, 2) - .5), 0, 1), [(0, INK), (.5, '#15213f'), (1, '#3a3f74')])))), 'head')
for sx in (1, -1):
    m.add(ball((.085, .100, .100), 18, 12).move(sx * .165, -.545, 2.55).paint('#0b0a14').use('gem'), 'head')
    FP = np.array([(sx * .09, -.56, 2.70), (sx * .34, -.74, 2.96), (sx * .70, -.80, 3.10), (sx * 1.06, -.70, 3.06)])
    m.add(tube(FP, [.026, .022, .016, .003], 8, 6, sharp=180).paint('#3a2c1c').use('bone').surface('smooth'), 'head')
    c_ = spline(FP, 8); v = np.linspace(-1, 1, 7); w_ = .105 * sin(np.linspace(.12, pi, len(c_))) ** .7
    d_ = unit(A(sx * .25, .35, 1)); FN = np.stack([c_ + d_ * (w_ * q)[:, None] + A(0, .05, 0) * abs(q) for q in v], 1)
    s_ = np.linspace(0, 1.15, len(c_))

    def comb(t):
        f = ((t.x + np.abs(t.z) * .6) / .042) % 1; t.paint(t.ramp(f, [(0, '#1c1420'), (.5, '#8a6030'), (1, '#1c1420')])); t.raise_(.006, sin(f * pi))
    m.add(sheet(FN, np.stack([np.stack([s_, w_ * q], 1) for q in v], 1), .014).brush(comb), 'head')
m.add(tube([(0, -.62, 2.46), (0, -.76, 2.36), (0, -.76, 2.24), (0, -.66, 2.24), (0, -.67, 2.31)], [.022, .019, .016, .012, .003], 8, 5, sharp=180).paint('#3a2c1c').use('bone').surface('smooth'), 'head')
for k, q in (('a', [(.22, -.42, 2.10), (.52, -.86, 1.98), (.46, -1.10, 1.52), (.38, -1.20, 1.28)]), ('b', [(.28, -.28, 1.80), (.64, -.72, 1.56), (.58, -.94, 1.06), (.48, -1.02, .82)])):
    shank(m, k, q, .070, plant=False, teeth=(.7,), long=.7)


# ---- the wings: the painted ceiling of a tomb
def star(x, y, R):
    """Five points, positive inside, metres."""
    a = np.abs((np.arctan2(x, y) / (2 * pi) * 5 + .5) % 1 - .5) * 2 * pi / 5; r = np.hypot(x, y)
    px, py = r * sin(a), r * cos(a); c0, s0 = cos(math.radians(12)), sin(math.radians(12))
    return -((px * c0 + (py - R) * s0))


def heaven(t, size, dawn):
    f = np.clip(t.v / np.maximum(t.end, .1), 0, 1)
    e = np.minimum(np.minimum(t.v, t.end - t.v), np.minimum(t.u, t.WL - t.u))
    t.paint(t.ramp(np.clip(f + .07 * (t.noise(.5, 3, 2) - .5), 0, 1), [(0, '#060b20'), (.35, '#0f2357'), (.74, '#1a3f86'), (.90, '#43307a'), (1, '#8a3f5c')]))
    t.paint('#ff9a3a', dawn * smoothstep(t.end - t.v, .26, .03) * .85)
    r_ = np.floor(t.v / size); x = t.u / size + .5 * (r_ % 2); c = np.floor(x); sx_, sy_ = (x - c - .5) * size, (t.v / size - r_ - .5) * size
    R = size * .46 * (.80 + .20 * np.sin(c * 2.4 + r_ * 1.7)); on = t.soft(e - .10, .03) * t.soft(t.end - .30 - t.v, .05)
    d = star(sx_, -sy_, R); g = t.soft(d) * on
    t.paint('#ffb84a', .30 * on * smoothstep(np.hypot(sx_, sy_) / R, 1.3, .3)); gold(t, g, v=.80 + 0 * f); t.raise_(.014, g)
    ve = 0 * f                                                              # fine dark veins, fanned from the shoulder
    for q in (.16, .32, .48, .64, .80):
        ve = np.maximum(ve, t.soft(.007 - np.abs(t.k - q - .06 * f) * t.WL))
    t.shade(.55, ve * (1 - g), INK); t.raise_(.007, ve)
    h = t.soft(.028 - e); gold(t, h, v=.45 + 0 * f); t.raise_(.010, h)
    t.shade(.45, t.back, '#0a0820')


upper = lambda t: heaven(t, .300, 1.)
lower = lambda t: heaven(t, .255, 1.)
m.wing('wa', [(.24, .02, 2.36), (.88, .14, 3.02), (1.55, .30, 3.46), (2.15, .50, 3.62)], (0, 4, 9, 14, 20), (1.30, 2.00, 2.55, 2.40, .85), 0, upper, down=(0, .74, -.67), thick=.040, curve=.12, nv=13, split=.45, wide=.80)
m.wing('wb', [(.22, .16, 1.98), (.70, .34, 2.00), (1.18, .54, 1.94), (1.55, .74, 1.80)], (0, 3, 7, 12, 18), (1.55, 2.05, 2.75, 1.70, .60), 0, lower, down=(0, .82, -.57), thick=.036, curve=.10, nv=12, split=.45, wide=.86)

for i in range(4):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.85 + .28 * i, .65, .40, 48, i).move(0, 0, .5), f'fx_wave{i}')
for i in range(3):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(1.2 - .12 * i, 1.4, 2.8, .24, 48, phase=2.1 * i).move(0, 0, .5), f'fx_swirl{i}')
fxbone(m, 'fx_sun'); m.add(sunring(1.30, .24).move(0, 0, .5), 'fx_sun'); m.add(sunring(.92, .07, al=.75).move(0, 0, .5), 'fx_sun')
SG_ = [[[(.30 * cos(b), .30 * sin(b)) for b in np.linspace(0, 2 * pi, 24)], [(.09 * cos(b), .09 * sin(b)) for b in np.linspace(0, 2 * pi, 14)]],
       [[(.40 * (2 * k - 1), q + .07 * (abs((k * 4) % 1 - .5) * 4 - 1)) for k in np.linspace(0, 1, 17)] for q in (.18, 0, -.18)],
       [[(sin(b) * r, cos(b) * r) for b, r in zip(np.linspace(0, 2 * pi, 11), [.36, .15] * 5 + [.36])]]]
for i, ss in enumerate(SG_):
    fxbone(m, f'fx_sign{i}')
    for q in ss:
        P_ = np.array([(x, 0, z) for x, z in q]); c = cord(P_, np.tile(FRONT, (len(P_), 1)), .034, .3, False, None, '#fff2c0', 4, 'fx'); c.col[:, 3] = .95; c.sharp = 180; m.add(c.move(0, 0, .5), f'fx_sign{i}')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(18, .60, .046, i + 3).move(0, 0, .5), f'fx_grain{i}')
spread = lambda up=0, back=0: {**both('wa1', 0, -up, back), **both('wa2', 0, -up * .3, back * .4), **both('wb1', 0, -up * .7, back), **both('wb2', 0, -up * .2, back * .4)}
beat = lambda n, amp=10: [dict(bones=[w + d], axis='z', amp=amp * (1 if d == '.L' else -1), cycles=n, phase=p, lag=0) for w, p in (('wa1', 0), ('wb1', -.10)) for d in ('.L', '.R')]
tail = dict(bones=ab, axis='x', amp=4, cycles=1, lag=.15)
m.stance({'head': dict(rot=(-20, 0, 6), loc=(0, -.22, .12)), 'body': dict(rot=(30, 0, 3), loc=(0, .10, -.42)), **spread(14, 10), ab[0]: (8, 0, 0)})
m.clip('idle', 108, {0: {}, 54: {'body': dict(loc=(0, 0, .12), rot=(2, 0, -3)), 'head': (2, 0, -9)}, 108: {}}, wave=beat(2, 9) + [tail], loop=True)
ATT, HIT = 84, 48
OPEN = {'body': dict(loc=(0, .20, .45), rot=(-26, 0, 0)), 'head': (8, 0, -6), **spread(16, 14), ab[0]: (10, 0, 0)}
GUST = {'body': dict(loc=(0, -.25, .25), rot=(-8, 0, 0)), 'head': (-8, 0, -6), **spread(-4, -46), ab[0]: (-16, 0, 0), ab[1]: (-12, 0, 0)}
fx = {}; T_ = A(0, -6.2, 0)
for i in range(3):
    p0 = A((i - 1) * .95, -1.35, 2.3 + .25 * (i == 1)); f0 = 10 + 5 * i
    show(fx, f'fx_sign{i}', (f0, .1, to(p0)), (f0 + 6, 1.15, to(p0)), (34, 1.15, to(p0 + A(0, 0, .08))), (HIT - 1 + i, 1.8, to(T_ + A(0, .3 * i, 1.6)), (0, 40 * (i - 1), 0)), (HIT + 10, 2.2, to(T_ + A(0, .3 * i, 1.7)), (0, 65 * (i - 1), 0)), (HIT + 16, .05, to(T_ + A(0, 0, 1.6))))
    g0 = 36 + 2 * i
    show(fx, f'fx_swirl{i}', (g0, (1.2, 1.2, .1), to(T_)), (g0 + 9, (1, 1, 1), to(T_), (0, 0, 80)), (HIT + 10, (1.05, 1.05, .85), to(T_), (0, 0, 150)), (HIT + 18, (1.6, 1.6, .05), to(T_), (0, 0, 210)))
for i in range(4):
    show(fx, f'fx_wave{i}', (HIT - 8 + 3 * i, .5, to((0, -2.4 - 1.2 * i, .02))), (HIT - 3 + 3 * i, 1.05, to((0, -2.6 - 1.2 * i, .02))), (HIT + 6 + 3 * i, (1.4, 1.4, .5), to((0, -2.8 - 1.15 * i, .02))), (HIT + 11 + 3 * i, (1.6, 1.6, .03), to((0, -2.8 - 1.15 * i, .02))))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(T_ + A(0, 0, 1))), (HIT + 9, 1.5, to(T_ + A(0, 0, 1.6))), (HIT + 19, 1.9, to(T_ + A(0, 0, .9))), (HIT + 24, .05, to(T_)))
m.clip('attack', ATT, merged({14: OPEN, 33: OPEN, 42: GUST, 58: GUST}, fx), wave=[tail], hit=HIT)
DEF, GA, GB = 66, 14, 50
BOOK = {'body': dict(loc=(0, .15, .44), rot=(-26, 0, 0)), 'head': (0, 0, -4), **both('wa1', 0, 4, -58), **both('wa2', 0, 0, -34), **both('wb1', 0, 0, -52), **both('wb2', 0, 0, -30)}
BOO2 = {**BOOK, 'body': dict(loc=(0, .35, .38), rot=(-24, 0, 0))}
fx = {}; SPT = A(0, -2.15, 1.85)
show(fx, 'fx_sun', (GA - 1, .3, to(SPT)), (GA + 6, 1.0, to(SPT)), (GB - 2, 1.04, to(SPT)), (GB + 7, 1.3, to(SPT)), (GB + 8, .03, to(SPT)))
show(fx, 'fx_wave1', (8, .5, to((0, 0, .02))), (14, 1.3, to((0, 0, .02))), (23, (1.7, 1.7, .5), to((0, 0, .02))), (27, (1.9, 1.9, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: BOOK, 28: BOOK, 31: BOO2, 39: BOOK, GB: BOOK}, fx), guard=(GA, GB))
SUM = 66
SHUT = {'body': dict(loc=(0, .0, .34), rot=(-22, 0, 0)), 'head': (20, 0, -6), **both('wa1', 0, 12, -70), **both('wa2', 0, 6, -40), **both('wb1', 0, 4, -68), **both('wb2', 0, 4, -36)}
READ = {'body': dict(loc=(0, .0, .60), rot=(-26, 0, 0)), 'head': (6, 0, -6), **spread(18, 12)}
fx = {}
for i in range(3):
    show(fx, f'fx_swirl{i}', (3 + 3 * i, (1.2, 1.2, .1), to((0, .2, 0))), (17 + 3 * i, (1.2, 1.2, .9), to((0, .2, 0)), (0, 0, 100)), (34, (1.5, 1.5, 1.1), to((0, .2, 0)), (0, 0, 200)), (47, (2.2, 2.2, .05), to((0, .2, 0)), (0, 0, 260)))
m.clip('summon', SUM, merged({0: SHUT, 14: SHUT, 36: READ, 49: READ}, fx), wave=[tail])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=108, pitch=33, zoom=1.12), ao=0 if '--draft' in sys.argv else .5)
