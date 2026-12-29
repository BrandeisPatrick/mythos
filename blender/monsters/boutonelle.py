"""Boutonelle, a rosebud that ought to be asleep: a thorny stem in a coil, a head of petals, and two eyes that look out between them.
She strikes with her head: the petals close to a hard bud, the stem bends far back, and down it comes like a hammer."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from small import *

m = Wyrm('boutonelle', 'Boutonelle, Up Past Bedtime', deck='Garden', role='small', attribute='EARTH', type='Plant', level=4, atk=1700, defense=1300, accent='#d8324a', range='melee', reach=3.0,
         lore='Everybody says how lovely she will be once she opens. She has heard it, and she is not going to.')
GR, GR_D, GR_L, RED, RED_D, RED_L = '#2f7a3a', '#1d4a26', '#8fd05a', '#c4243c', '#5e0a1e', '#f4707a'
S_ = [A(*p) for p in ((.0, .42, .10), (.34, .30, .07), (.36, -.10, .07), (.04, -.24, .09), (-.26, -.02, .13), (-.18, .30, .30), (.06, .30, .66), (.12, .16, 1.00), (.02, -.06, 1.20))]
H = A(0, -.10, 1.40); AX = unit(A(0, -.80, .42)); X_ = A(1, 0, 0); Y_ = unit(np.cross(AX, X_))
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', (0, .08, .08), (0, .08, .4), 'root')
ST = ['st1', 'st2', 'st3', 'st4']
for i, b in enumerate(ST): m.bone(b, S_[4 + i], S_[5 + i], ST[i - 1] if i else 'body')
m.bone('head', S_[8], H + AX * .3, 'st4')
stem = tube(S_, [.030, .060, .072, .078, .078, .074, .068, .062, .066], sides=16, res=7).grad(GR_D, '#4a9a48', 'z').surface('smooth')
m.add(flow(stem, S_, ['body'] + ST + ['head'], [4.4, 5, 6, 7, 7.9]))
TH = []
for i, (p, d, b) in enumerate((((.345, .10, .12), (1, .2, .7), 'body'), ((-.16, -.17, .16), (-.4, -1, .8), 'body'), ((.20, -.20, .12), (.3, -1, .6), 'body'), ((-.21, .33, .42), (-1, .4, .3), 'st2'), ((.12, .33, .60), (.6, .8, .4), 'st2'), ((.05, .22, .92), (-.8, -.5, .3), 'st3'), ((.16, .20, .86), (1, -.4, .3), 'st3'))):
    d = unit(A(*d)); p = A(*p); m.bone(f'th{i}', p - d * .02, p + d * .1, b); TH.append(f'th{i}')
    m.add(tube([p, p + d * .07, p + d * .14 - UP * .03], [.034, .020, .003], sides=8, res=3).grad(RED_D, RED, 'z').use('bone').surface('smooth'), f'th{i}')


def put(g):
    """From the frame of the flower (z = the way it looks) to its place."""
    v = g.v.copy(); g.v = H + np.outer(v[:, 0], X_) + np.outer(v[:, 1], Y_) + np.outer(v[:, 2], AX); return g


def pet(a0, wid, R, z0, z1, open_, tip, c0, c1):
    P = []
    for v in np.linspace(0, 1, 13):
        z = z0 + (z1 - z0) * v; r = R * sin(pi * (.10 + .62 * v)) ** .8 + open_ * v ** 3; row = []
        for u in np.linspace(-1, 1, 15):
            w_ = wid * (sin(pi * min(.16 + .62 * v, .78)) if v < .82 else sin(pi * .668) * math.sqrt(max(1 - ((v - .82) / .185) ** 2, 0))); a = a0 + w_ * u; rr = r + .05 * abs(u) ** 2 * (1 if u > 0 else -.6) + tip * v ** 6
            row.append((rr * sin(a), rr * cos(a), z))
        P.append(row)
    g = sheet2(P, A(.93, .93, 1), 55); g.col[:, :3] = ramp([(z0, c0), (z1, c1)], g.v[:, 2]); return put(g).surface('smooth')


PET = []                                                                     # (bone, the axis it opens round)
for n, a0, args in [(f'pa{i}', 2 * pi * i / 5 + .30, (.80, .40, -.26, .46, .11, .06, RED_D, RED_L)) for i in range(5)] + [(f'pb{i}', 2 * pi * i / 4 + .80, (.86, .30, -.18, .50, .0, .02, RED_D, RED)) for i in range(4)]:
    rd = X_ * sin(a0) + Y_ * cos(a0); o = H + AX * args[2] + rd * .10; m.bone(n, o, o + AX * .3, 'head'); PET.append((n, unit(np.cross(AX, rd)))); m.add(pet(a0, *args), n)
m.add(put(ball((.25, .25, .30), 24, 16).move(0, 0, .08)).paint('#2a0410').surface('smooth'), 'head')
m.bone('eyes', H + AX * .30, H + AX * .5, 'head')
for q in (1, -1):                                                            # somebody looks out of it
    m.add(put(ball((.068, .092, .04), 18, 12).rot(0, 0, q * 24).move(q * .105, .03, .385)).paint('#ffe58a').use('glow:#ffb83a'), 'eyes'); m.add(put(ball((.024, .058, .03), 12, 8).rot(0, 0, q * 24).move(q * .098, .025, .412)).paint('#2a0410'), 'eyes')
for i in range(5):
    a0 = 2 * pi * i / 5; P = []
    for v in np.linspace(0, 1, 10):
        r = np.interp(v, [0, .3, .6, 1], [.08, .31, .42, .56]); z = -.33 + .36 * v - .16 * v ** 3; w_ = .44 * (1 - v) ** .7 * (.55 + v) + .004; P.append([(r * sin(a0 + w_ * u), r * cos(a0 + w_ * u), z) for u in np.linspace(-1, 1, 7)])
    m.add(put(sheet2(P, A(.93, .93, 1))).grad(GR, GR_L, 'z').surface('smooth'), 'head')
for s_, q in (('.L', 1), ('.R', -1)):
    m.bone('leaf' + s_, (q * .06, .20, .86), (q * .4, .1, .95), 'st3'); P = []
    for v in np.linspace(0, 1, 16):
        w_ = .16 * sin(pi * v ** .8) ** .85 + .004 if 0 < v < 1 else .004; P.append([(q * (.06 + .60 * v), .20 + w_ * u - .34 * v, .86 + .32 * v - .44 * v ** 2 + .08 * abs(u) * sin(pi * v)) for u in np.linspace(-1, 1, 11)])

    def leafart(t): x = np.abs(t.wx); y = np.abs(t.wy - .20 + .34 * (x - .06) / .60); t.paint(t.ramp(x, [(0, GR_D), (.4, GR), (.66, GR_L)])); t.paint('#a9dc78', t.soft(.012 - y, .005)); t.paint('#a9dc78', t.soft(.007 - np.abs(((x - y * .8) / .10) % 1 - .5) * .10, .004) * .7)
    m.add(sheet2(P, (0, 0, .015)).paint('#ffffff').surface('smooth').brush(leafart), 'leaf' + s_)

ROSE = ('#ffd0d4', '#f0506a', '#9a1430')
for i in range(8):                                                           # loose petals
    fxbone(m, f'fx_pet{i}'); m.add(ball((.11, .015, .15), 10, 8).move(0, 0, .5).paint(ROSE[1 if i % 2 else 0], alpha=.95).use('fx'), f'fx_pet{i}')
fx_ring(m, 'fx_hit', ('#ffe8ea', '#ff6a80', '#a01430'), .75, .32)
fx_ring(m, 'fx_land', ('#ffe8ea', '#ff8a9a', '#a01430'), .95, .20, .8)

m.stance({})


def P(b, bend=(0, 0, 0, 0), head=0, pets=0, eyes=1., thorns=1., leaf=0, inner=None, turn=0, stem=1., big=1.):
    """bend: each piece of the stem, + = towards him; pets: petals open (+) or shut (-); leaf: leaves swing to the front."""
    p = {'body': b, 'head': dict(rot=(head, 0, turn), scale=big), 'eyes': dict(loc=tuple(AX * (0 if eyes > .5 else -.20)), scale=(1, 1, max(eyes, .05)) if False else max(eyes, .05))}
    for n, v in zip(ST, bend): p[n] = (v, 0, 0) if n != 'st1' else dict(rot=(v, 0, 0), scale=stem, loc=(0, 0, 0) if stem == 1. else (.20, .02, -.05))
    for n, ax in PET: p[n] = about(ax, pets if n[1] == 'a' else (inner if inner is not None else pets * .8))
    for n in TH: p[n] = dict(scale=thorns)
    for s_, q in (('.L', 1), ('.R', -1)): p['leaf' + s_] = (0, 0, -q * leaf)
    return p


m.clip('idle', 96, dense({0: P(body()), 16: P(body(), (-3, 3, -4, 5), 0, 5, turn=10), 32: P(body(), (3, -4, 5, -3), -4, 0, turn=16, leaf=8), 44: P(body(), (0, 0, 0, 0), 0, -6, turn=0), 48: P(body(), (0, 0, 0, 0), 0, -10, .1), 52: P(body(), (0, 0, 0, 0), 0, -4), 66: P(body(), (-3, 4, -5, 5), 2, 6, turn=-14), 82: P(body(), (3, -4, 4, -3), 0, 0, turn=-12, leaf=8)}, 96), loop=True)

ATT, HIT = 68, 29
SH = -24
K = {0: P(body()), 7: P(body(.08, -.02, 0, (1.05, 1.05, .93)), (-14, -16, -18, -14), -10, SH, .1), 13: P(body(.12, .0, -6), (-22, -26, -30, -26), -20, SH, .1), 16: P(body(.10, .0, -8, (1.06, 1.06, .90)), (-24, -30, -34, -30), -24, SH, .1), 21: P(body(-.75, .42, 2, (.96, .96, 1.06)), (-22, -28, -30, -26), -20, SH, .1), 25: P(body(-1.35, .48, 8), (-6, -8, -4, 0), -4, SH, .1),
     HIT: P(body(-1.90, .58, 14, 1.12), (8, 12, 14, 12), 10, SH, .1), HIT + 3: P(body(-1.96, .46, 16, (1.18, 1.18, 1.02)), (12, 16, 18, 14), 12, SH, .1), HIT + 5: P(body(-1.92, .56, 8, 1.10), (4, 6, 6, 4), 2, SH, .1), HIT + 10: P(body(-1.62, .22, 2), (0, -4, -8, -6), -10, 26, 1.15), HIT + 14: P(body(-1.30, .24, 0), (-6, -6, -4, 0), 0, 10), HIT + 18: P(body(-.95, .0, 0, (1.05, 1.05, .94)), (4, 4, 4, 2)),
     HIT + 24: P(body(-.50, .24, 0), (-5, -5, -3, 0)), HIT + 29: P(body(-.10, .0, 0, (1.05, 1.05, .94)), (4, 5, 4, 3)), HIT + 34: P(body(), (-2, -2, -2, 0)), ATT: P(body())}
fx = {}; HP = A(0, -2.80, 1.0)
show(fx, 'fx_hit', (HIT, .4, to(HP), (20, 0, 0)), (HIT + 4, 1.25, to(HP), (20, 0, 0)), (HIT + 9, 1.55, to(HP), (20, 0, 0)), (HIT + 12, .03, to(HP), (20, 0, 0)))
for i in range(8):
    a = 2 * pi * i / 8; d = A(cos(a), .15, sin(a)); show(fx, f'fx_pet{i}', (HIT, .5, to(HP + d * .2), (0, 45 * i, 0)), (HIT + 6, 1.2, to(HP + d * .85), (90, 45 * i, 60)), (HIT + 15, 1.0, to(HP + d * 1.05 - UP * .35), (200, 45 * i, 140)), (HIT + 23, .03, to(HP + d * 1.1 - UP * .8), (300, 45 * i, 200)))
m.clip('attack', ATT, merged(dense(K, ATT), fx), hit=HIT)

DEF, GA, GB = 62, 12, 46                                                     # she sinks into her own coil, a fat bud shut tight, and round it every thorn of the coil grows long
D_ = lambda y=0, r=0, b=0, s=1.: P(body(y, 0, r, (1.16 * s, 1.16 * s, 1.08)), (b, b, b, b), -52, -22, .05, 3.0, 40, stem=.36, big=3.5)
K = {0: P(body()), 5: P(body(0, .03, 0, (.96, .96, 1.06)), (-6, -6, -6, -4), -8, 14, 1.1), GA: D_(), 25: D_(0, 0, 2), 29: D_(.22, -13, -12), 35: D_(.08, 4, 4), 41: D_(.08, -2, -2), GB: D_(), 53: P(body(0, .02, 0, (.97, .97, 1.05)), (-4, -4, -4, -2), -6, 16, 1.1, 1.3), DEF: P(body())}
fx = {}; show(fx, 'fx_land', (GA - 3, .5, to((0, 0, .04))), (GA + 3, 1.1, to((0, 0, .04))), (GA + 9, 1.4, to((0, 0, .04))), (GA + 12, .03, to((0, 0, .04))))
m.clip('defend', DEF, merged(dense(K, DEF), fx), guard=(GA, GB))

SUM = 80                                                                     # a whirl of petals, out of it a shut bud, and then it opens, petal after petal
K = {0: P(body(0, .0, 0, .03, yaw=-560), (0, 0, 0, 0), 0, SH, .05), 8: P(body(0, .05, 0, .12, yaw=-420), (6, 6, 6, 4), 0, SH, .05), 20: P(body(0, .10, 0, (.86, .86, 1.0), yaw=-120), (-4, -4, -4, -2), 0, SH, .05), 27: P(body(0, .0, 0, (1.06, 1.06, .93), yaw=0), (6, 7, 8, 6), 6, SH, .05), 33: P(body(0, .0, 0), (-3, -3, -3, 0), 0, SH, .05)}
for n in range(33, SUM + 1):
    p = dict(K[33]) if n == 33 else None
    if p: K[n] = p
K[52] = {'body': body(0, 0, 0)}; K[59] = {'body': body(0, .02, 0, (.98, .98, 1.03), yaw=150)}; K[69] = {'body': body(0, 0, 0, yaw=154)}; K[SUM] = P(body())      # open, she looks back over her shoulder at whoever called her
for j, (n, ax) in enumerate(PET):                                            # one after the other
    f0 = 34 + 1.6 * (j if n[1] == 'a' else j); K.setdefault(int(f0), {})[n] = about(ax, SH if n[1] == 'a' else SH * .8); K.setdefault(int(f0) + 6, {})[n] = about(ax, 12); K.setdefault(int(f0) + 11, {})[n] = about(ax, 0)
K.setdefault(46, {})['eyes'] = dict(loc=tuple(AX * -.20), scale=.05); K.setdefault(50, {})['eyes'] = dict(loc=(0, 0, 0), scale=1.15); K.setdefault(55, {})['eyes'] = dict(loc=(0, 0, 0), scale=1.)
K.setdefault(59, {})['head'] = dict(rot=(-8, 0, 14)); K.setdefault(64, {})['head'] = dict(rot=(-8, 0, -12)); K.setdefault(69, {})['head'] = dict(rot=(-6, 0, 4)); K.setdefault(63, {})['eyes'] = dict(loc=(0, 0, 0), scale=1.); K.setdefault(65, {})['eyes'] = dict(loc=tuple(AX * -.05), scale=.3); K.setdefault(67, {})['eyes'] = dict(loc=(0, 0, 0), scale=1.)
fx = {}
for i in range(8):
    a = 2 * pi * i / 8; q = lambda da, r, z: to((r * cos(a + da), r * sin(a + da), z)); show(fx, f'fx_pet{i}', (1, .4, q(0, 1.15, .15), (0, 0, 45 * i)), (8, 1.2, q(1.6, .95, .5), (60, 0, 45 * i + 90)), (16, 1.2, q(3.2, .70, .95), (120, 0, 45 * i + 180)), (24, .9, q(4.6, .42, 1.35), (180, 0, 45 * i + 260)), (28, .03, q(5.2, .2, 1.45), (200, 0, 45 * i + 290)))
show(fx, 'fx_land', (26, .4, to((0, 0, .04))), (32, 1.1, to((0, 0, .04))), (38, 1.4, to((0, 0, .04))), (41, .03, to((0, 0, .04))))
m.clip('summon', SUM, merged(dense(K, SUM), fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=8, zoom=1.10), ao=0)
