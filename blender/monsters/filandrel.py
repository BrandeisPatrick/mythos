"""Filandrel, the thread all the puppets hang on: it has stood up from its spool, twisted of three strands, and wears its needle for a head.
It does not bite, it sews: three quick stitches through him, a pull, and he is hemmed."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from small import *

m = Wyrm('filandrel', 'Filandrel, the Loose End', deck='Puppet', role='small', attribute='DARK', type='Puppet', level=4, atk=1400, defense=1600, accent='#a24ae8', range='melee', reach=3.0,
         lore='Every puppet in the house hangs on it. It knows that. It has begun to ask for things.')
BK, BK_L, VIO, VIO_D, STR, GOLD = '#1d1b22', '#44404e', '#7a28c8', '#34105c', '#b070f0', '#e8b85a'
C = A(0, .22, .46)
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', (0, 0, .05), (0, 0, .4), 'root'); m.bone('spool', C, C + UP * .3, 'body')
for q in (1, -1):
    d = lathe([(.02, .0), (.40, .0), (.445, .03), (.445, .085), (.40, .115), (.14, .10), (.12, .06), (.02, .06)], 52, 3, 50)

    def end(t):
        r = np.hypot(t.x, t.y); a = np.arctan2(t.y, t.x); t.paint(t.ramp(r, [(.1, BK), (.4, BK_L)])); o = t.z > .06; t.paint(GOLD, t.band(r, .36, .018, .004) * o); k = np.abs(((a / (2 * pi) * 8) % 1) - .5) * 2; t.paint(GOLD, t.soft(.13 * sin(pi * np.clip((r - .17) / .16, 0, 1)) - (1 - k) * r * .35, .004) * o * (r > .17) * (r < .33))
    d.p0 = d.v.copy(); m.add(d.rot(0, q * 90, 0).move(q * .28, C[1], C[2]).paint('#ffffff').use('bone').surface('smooth').brush(end), 'spool')


def thread(t):
    f = ((t.wx + .02 * np.arctan2(t.wy - C[1], t.wz - C[2]) / pi) / .045) % 1; t.paint(t.ramp(np.abs(f - .5) * 2, [(0, STR), (.55, VIO), (1, VIO_D)])).raise_(.012 * (1 - np.abs(f - .5) * 2))


m.add(tube([(x, C[1], C[2]) for x in (-.30, -.15, 0, .15, .30)], [.27, .305, .315, .305, .27], sides=44, res=5).paint('#ffffff').surface('smooth').brush(thread), 'spool')
KP = [A(*p) for p in ((.16, -.10, .52), (.30, -.32, .24), (.12, -.62, .075), (-.36, -.58, .075), (-.52, -.26, .085), (-.34, .02, .10), (-.62, .22, .30), (-.52, .16, .86), (-.16, -.06, 1.26), (.16, -.20, 1.62), (.06, -.42, 1.92), (-.10, -.66, 1.88))]
m.bone('lay', (0, -.2, .06), (0, -.2, .3), 'body'); N = ['n1', 'n2', 'n3', 'n4', 'n5']
for i, b in enumerate(N): m.bone(b, KP[6 + i], KP[7 + i], N[i - 1] if i else 'body')
P_ = spline(np.array(KP), 14); s0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]); T = np.gradient(P_, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
N0 = np.cross(T, A(.2, .1, 1)); N0 /= np.linalg.norm(N0, axis=1, keepdims=True) + 1e-9; B0 = np.cross(T, N0); w = np.interp(s0 / s0[-1], [0, .15, .8, .94, 1], [.028, .046, .046, .043, .036])
for k in range(3):
    a = s0 * 17 + 2 * pi * k / 3; Q = P_ + (N0 * cos(a)[:, None] + B0 * sin(a)[:, None]) * (w * .92)[:, None]; m.add(flow(tube(Q[::2], list(w[::2]), sides=7, res=2).paint((STR, VIO, '#8f3adc')[k]).surface('smooth'), KP, ['lay'] + N, [5.8, 7, 8, 9, 10], .45))
o = P_[-1]; d = unit(P_[-1] - P_[-6] + A(0, -.02, -.10)); side = unit(np.cross(d, UP)); up_ = np.cross(side, d); m.bone('needle', o - d * .02, o + d * .3, 'n5')
a = np.linspace(0, 2 * pi, 28, endpoint=False); m.add(tube([o + d * .02 + side * .050 * cos(x) + d * (.13 + .15 * sin(x)) for x in np.append(a, a[:3])], .026, sides=8, res=2).paint(GOLD).use('metal').surface('smooth'), 'needle')      # the eye of the needle is the eye of the snake
m.add(tube([o + d * .27, o + d * .42, o + d * .83, o + d * 1.05], [.052, .046, .028, .003], sides=12, res=4).grad('#fff0c0', GOLD, 'z').use('metal').surface('smooth'), 'needle')
m.add(ball(.040, 14, 10).move(*(o + d * .13)).paint('#ff5a7a').use('glow:#ff3a6a'), 'needle')
m.add(tube([o - d * .02, o + d * .10 + up_ * .02, o + d * .16 - up_ * .10, o + d * .08 - up_ * .22 + side * .06, o + d * .13 - up_ * .34], [.020, .018, .017, .015, .005], sides=7, res=5).paint(STR).surface('smooth'), 'needle')

TH = ('#f0dcff', '#b070f0', '#6a1ec0')
for i in range(3):                                                           # a stitch: a cross of thread
    fxbone(m, f'fx_x{i}'); g = None
    for q in (1, -1): b = tube([(-.24, 0, -.24 * q), (0, -.05, 0), (.24, 0, .24 * q)], [.022, .040, .022], 8, 5, sharp=180).paint(TH[0 if q > 0 else 1], alpha=1.).use('fx').move(0, 0, .5); g = b if g is None else g + b
    m.add(g, f'fx_x{i}')
fxbone(m, 'fx_line'); m.add(tube([(0, 0, 0), (0, .5, .06), (0, 1.0, 0)], [.018, .022, .018], 6, 4, sharp=180).paint(TH[1], alpha=1.).use('fx').move(0, 0, .5), 'fx_line')
fx_ring(m, 'fx_hit', TH, .70, .26); fx_ring(m, 'fx_land', TH, .85, .20, .8)
fxbone(m, 'fx_glint'); g = None
for q in range(4): x = pi * q / 4; b = tube([(-.20 * cos(x), 0, -.20 * sin(x)), (0, 0, 0), (.20 * cos(x), 0, .20 * sin(x))], [.002, .022 if q % 2 == 0 else .012, .002], 6, 3, sharp=180).paint('#fffbe0', alpha=1.).use('fx').move(0, 0, .5); g = b if g is None else g + b
m.add(g, 'fx_glint')

m.stance({})


def P(b, bend=(0, 0, 0, 0, 0), sway=0, needle=0, spool=0, lift=1., lay=1., sp=None, guard=None):
    """bend: each piece of the thread, + = towards him; sway: to the side; needle: its point up (-) or down; spool: how far it turns; lift: how much thread is out."""
    p = {'body': b, 'lay': dict(scale=lay), 'spool': sp or dict(loc=(0, 0, 0), rot=(spool, 0, 0), scale=1.), 'needle': (needle, 0, 0)}
    for i, (n, v) in enumerate(zip(N, bend)): p[n] = dict(rot=(v, sway * (1 - .25 * i), 0), scale=lift if i == 0 else 1.)
    if guard: p['n1'] = dict(rot=(0, 0, 0), scale=.12, loc=guard[0]); p['needle'] = dict(rot=guard[1], scale=9.5)
    else: p['n1'] = {**p['n1'], 'loc': (0, 0, 0)}; p['needle'] = dict(rot=(needle, 0, 0), scale=1.)
    return p


m.clip('idle', 96, dense({0: P(body()), 16: P(body(), (3, -4, 5, -4, 4), 5, 6, 6), 32: P(body(), (-3, 4, -4, 5, 0), 8, -4, 0), 48: P(body(), (3, -4, 4, -4, 4), 0, 8, -6), 52: P(body(), (3, -5, 5, -6, 8), -1, -14, -6), 56: P(body(), (3, -4, 4, -4, 4), -2, 10, -6), 72: P(body(), (-3, 4, -4, 5, 0), -8, -4, 0), 86: P(body(), (2, -3, 4, -3, 2), -4, 5, 3)}, 96), loop=True)

ATT, HIT = 72, 28                                                            # it draws back, and in goes the needle: three stitches, left, right and through the middle, and one hard pull
BK_ = (-16, -18, -14, -10, -6)
K = {0: P(body()), 7: P(body(.12, .02, -4), (-10, -12, -8, -6, 0), 0, -20, 60), 12: P(body(.16, .0, -6), BK_, 0, -34, 90), 17: P(body(-.40, .20, 2), (-12, -14, -8, 0, 0), 6, -40, -60), 23: P(body(-1.20, .16, 6), (-4, -8, -2, 6, 6), 8, -46, -240), HIT: P(body(-1.62, .04, 10), (14, 14, 14, 10, 0), 6, -44, -360),
     HIT + 3: P(body(-1.66, .02, 10), (16, 16, 15, 12, 0), 5, -46, -370), HIT + 6: P(body(-1.55, .05, 4), (2, 0, 2, 4, 4), -8, -40, -320), HIT + 9: P(body(-1.66, .02, 10), (15, 15, 15, 12, 0), -7, -44, -390), HIT + 12: P(body(-1.55, .05, 4), (0, -2, 0, 4, 4), 0, -38, -340), HIT + 15: P(body(-1.68, .02, 11), (17, 16, 16, 12, 0), 0, -46, -410),
     HIT + 20: P(body(-1.30, .06, -12), (-20, -20, -16, -10, -4), 0, -10, -200), HIT + 26: P(body(-.90, .22, -4), (-8, -8, -4, 0, 0), 4, 0, -120), HIT + 33: P(body(-.40, .06, 0), (4, 5, 4, 2, 0), -4, 8, -50), HIT + 39: P(body(-.05, .02, 0), (-2, -3, -2, 0, 0), 2, -4, -8), ATT: P(body())}
fx = {}
for i, (x, z, f) in enumerate(((.34, 1.30, HIT), (-.34, .95, HIT + 9), (.10, .62, HIT + 15))):
    p = A(x, -2.88, z); show(fx, f'fx_x{i}', (f, .3, to(p), (0, 40, 0)), (f + 2, 1.25, to(p), (0, 0, 0)), (HIT + 19, 1.05, to(p)), (HIT + 22, .55, to(p * A(.3, 1, 1) + UP * (.96 - z) * .7)), (HIT + 26, .03, to(A(0, -2.88, .96))))
show(fx, 'fx_line', (HIT + 1, 1., to((0, -2.85, 1.25)), (6, 0, 0)), (HIT + 14, 1., to((0, -2.85, 1.0)), (14, 0, 0)), (HIT + 19, 1.35, to((0, -2.85, .96)), (16, 0, 0)), (HIT + 23, 1.2, to((0, -2.4, 1.1)), (20, 0, 0)), (HIT + 26, .03, to((0, -2.1, 1.1)), (20, 0, 0)))
show(fx, 'fx_hit', (HIT, .4, to((.2, -2.85, 1.15)), (85, 0, 0)), (HIT + 4, 1.0, to((.2, -2.85, 1.15)), (85, 0, 0)), (HIT + 8, 1.2, to((.2, -2.85, 1.15)), (85, 0, 0)), (HIT + 10, .03, to((.2, -2.85, 1.15)), (85, 0, 0)), (HIT + 19, .5, to((0, -2.85, .96)), (85, 0, 0)), (HIT + 23, 1.3, to((0, -2.85, .96)), (85, 0, 0)), (HIT + 28, 1.6, to((0, -2.85, .96)), (85, 0, 0)), (HIT + 31, .03, to((0, -2.85, .96)), (85, 0, 0)))
m.clip('attack', ATT, merged(dense(K, ATT), fx), hit=HIT)

DEF, GA, GB = 64, 13, 47                                                     # it winds itself up: the thread is on the spool before he knows, and over it the needle stands guard, parries the blow and points at him again
S_ = lambda y=0, turn=0, nr=-20, nz=0, r=0, s=1.34: P(body(y, 0, r), (0, 0, 0, 0, 0), 0, 0, 0, .12, .12, dict(loc=(0, .10, .11), rot=(turn, 0, 0), scale=(1.12, s, s)), ((.56, -.50, .62), (nr, nz, 0)))
K = {0: P(body()), 5: P(body(.02, .02, -4), (-8, -8, -8, -6, 0), 0, -10, 120, .9, .8), GA: S_(0, 600, -30), 20: S_(0, 760, -10, 24), 25: S_(0, 860, -46, -14), 29: S_(.26, 700, 26, 40, -12), 33: S_(.34, 620, 10, 30, -6), 39: S_(.12, 860, -40, -20), GB: S_(.04, 1000, -24), 54: P(body(), (8, 8, 6, 4, 0), 4, 10, 1060, .95, .95), 59: P(body(), (-3, -3, -3, 0, 0), -2, -6, 1078), DEF: P(body(), spool=1080)}
fx = {}; show(fx, 'fx_land', (GA - 3, .5, to((0, -.2, .04))), (GA + 3, 1.1, to((0, -.2, .04))), (GA + 9, 1.4, to((0, -.2, .04))), (GA + 12, .03, to((0, -.2, .04))))
show(fx, 'fx_glint', (29, .5, to((.0, -1.05, 1.15)), (0, 0, 0)), (32, 1.8, to((.0, -1.05, 1.15)), (0, 45, 0)), (37, .03, to((.0, -1.05, 1.15)), (0, 90, 0)))
m.clip('defend', DEF, merged(dense(K, DEF), fx), guard=(GA, GB))

SUM = 72                                                                     # an old spool rolls in and falls still; then its end of the thread lifts, like a snake before a flute, and shows its needle
R_ = lambda y, turn, z=0: P(body(y, z, 0), (0, 0, 0, 0, 0), 0, 0, turn, .03, .03)
K = {0: R_(3.4, -520, .9), 7: R_(2.45, -400, .0), 11: R_(1.95, -330, .30), 16: R_(1.30, -235, 0), 27: R_(-.10, -20), 32: R_(.06, 10), 36: P(body(), (0, 0, 0, 0, 0), 0, 0, 0, .05, .5), 42: P(body(), (24, 20, 16, 10, 0), 14, 30, 30, .45, 1.), 48: P(body(), (12, 14, 10, 8, 0), -14, 20, 50, .75), 54: P(body(), (2, 3, 2, 0, 0), 10, -6, 30, 1.04), 61: P(body(), (-6, -6, -5, -4, 0), -4, -24, 8, 1.), 66: P(body(), (2, 2, 2, 0, 0), 0, 8, 0)}
fx = {}; ND = A(-.10, -1.42, 1.86)
show(fx, 'fx_land', (31, .4, to((0, 0, .04))), (37, 1.0, to((0, 0, .04))), (43, 1.3, to((0, 0, .04))), (46, .03, to((0, 0, .04))))
show(fx, 'fx_glint', (58, .3, to(ND), (0, 0, 0)), (62, 1.7, to(ND), (0, 45, 0)), (67, .03, to(ND), (0, 90, 0)))
m.clip('summon', SUM, merged(dense(K, SUM), fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=8, zoom=1.08), ao=0)
