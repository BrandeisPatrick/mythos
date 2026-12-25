"""Ordnar, the rocket battery of the deck Trooper: eight wheels, and a box of twelve heavy rockets as large as the truck."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper_machines import *

m = Machine('ordnar', 'Ordnar, Drum of the Long Barrage', '40', tall=3.2, role='medium', level=5, atk=2300, defense=1700, range='ranged',
            lore='It carries twelve rockets and its crew counts them aloud. Nobody has ever heard them arrive at the last number.')
m.hull(.8)
for i, y in enumerate((-1.72, -.74, .74, 1.72)):
    for q, n in ((1, '.L'), (-1, '.R')):
        m.wheel_(f'wheel{i}{n}', A(q * 1.02, y, .44), .44, .44, tyre=True)

# ---- the truck: a low blind wedge of armour in front, a flat bed, mudguards in one line
hull = slab([(-2.42, .62, .56, .60, .74), (-2.08, .74, .78, .46, 1.02), (-1.30, .76, .92, .44, 1.46), (-.52, .76, .92, .44, 1.50), (-.34, .74, .90, .46, 1.02), (1.96, .74, .90, .46, 1.02), (2.16, .70, .80, .58, .92)], .08, .020, 1)


def hp(t):
    top = t.soft(t.n[:, 2] - .30); nose = t.soft(-t.wy - 1.32) * top
    N = Stencil(t, (.40, -1.80, 1.2), (1, 0, 0), (0, 1, 0), .36, 'w', 9); t.paint(GRN_D, N.text(m.num) * nose)
    for k in range(4):                                                     # louvres on the other half of the nose
        b = Stencil(t, (-.40, -1.55 - .13 * k, 1.2), (1, 0, 0), (0, 1, 0), 1., 'w', 9).box(0, 0, .52, .06, .02) * nose; t.paint('#15181a', b).raise_(-.012, b)
    D = above(t, (0, -.92, 1.5)); r = D.ring(.40, 0, .19, .022); cut(t, r); t.paint(IVO, D.box(.40, 0, .16, .035, .01) * top); bolts(t, D, [(a, b) for a in (-.70, -.12) for b in (-.26, .26)], .018)
    S = stern(t, (0, 2.2, .74)); h, d = S.hazard(1.15, .14, .18); k = t.soft(t.wy - 2.0); t.paint('#e0a020', h * k); t.paint('#15181a', d * k)
    for q in (1, -1):
        F = flank_(t, q, (q * .9, -.92, .98)); t.paint(IVO, flank_(t, q, (q * .9, -.92, .96), .42).sign()); bolts(t, F, [(a, b) for a in (-.36, .36) for b in (.32, .24)], .018)


m.add(hull.use('stone').brush(armour(lambda t: t.soft(-t.wy - 1.32) * t.soft(t.wx - .08) * t.soft(.72 - t.wx) * t.soft(t.n[:, 2] - .2), lambda t: [t.band(t.wy, k, .018) for k in (-1.30, -.52)] + [t.band(t.wy, -1.95, .016) * t.soft(t.n[:, 2] - .3)], hp, dirt=.8)), 'hull')
for q in (1, -1):
    g = slab([(-2.30, .22, .20, .84, .94), (-2.10, .25, .23, .82, 1.08), (-.02, .25, .23, .82, 1.08), (2.10, .25, .23, .82, 1.08), (2.28, .22, .20, .84, .95)], .05, .016, 1).move(q * 1.03)
    m.add(g.use('stone').brush(armour(lambda t: t.band(t.wy, .0, .9), lambda t: [t.band(t.wy, k, .018) for k in (-1.23, -.45, .45, 1.23)], None, dirt=.98)), 'hull')
    ex = pipe([(q * .66, -.42, 1.40), (q * .66, -.34, 1.75), (q * .72, -.22, 2.02)], [.085, .09, .10], 14, 4, cap='flat')
    m.add(ex.use('metal').brush(lambda t: (t.paint(t.ramp(t.wz, [(1.4, '#3b4043'), (1.8, '#5c4a3a'), (2.0, '#1d1b1a')])), cut(t, t.stripes(t.z, .09, .25)))), 'hull')

# ---- the launcher: a turntable, two arms, the box
m.bone('table', (0, 1.02, 1.05), (0, 1.02, 1.5), 'hull')
HB = A(0, 1.55, 1.50)                                                       # the hinge at the back
m.bone('box', HB, HB + A(0, -.6, 0), 'table')
m.add(lathe([(.80, 1.02), (.84, 1.06), (.84, 1.16), (.72, 1.22), (0, 1.22)], 40, 1, 35).move(0, 1.02, 0).use('metal').brush(lambda t: (metal(t, GREY, 0.), cut(t, t.stripes(np.arctan2(t.x, t.y - .0) * .84, .12, .2) * t.band(t.wz, 1.11, .09)))), 'table')
for q in (1, -1):
    g = side_plate([(.55, 1.18), (.95, 1.62), (1.38, 1.72), (1.72, 1.62), (1.78, 1.36), (1.62, 1.18)], q * .62, .16, .02)
    m.add(g.use('stone').brush(armour(None, None, lambda t, q=q: bolts(t, Stencil(t, (1.55, 0, 1.50), (1, 0, 0), (0, 0, 1), 1., 'p', 9), [(0, 0)], .07), c=GREY, low=0.)), 'table')
BW, BH, Y0, Y1, Z0 = 1.06, 1.18, -1.72, 1.86, 1.62                          # half width, height, front, back, floor
box = slab([(Y0, BW - .03, BW - .03, Z0 + .03, Z0 + BH - .03), (Y0 + .10, BW, BW, Z0, Z0 + BH), (Y1 - .16, BW, BW, Z0, Z0 + BH), (Y1, BW - .08, BW - .08, Z0 + .08, Z0 + BH - .08)], .10, .022, 2)
CX = [(-1.5 + i) * .485 for i in range(4)]; CZ = [Z0 + BH / 2 + (j - 1) * .355 for j in range(3)]


def bp(t):
    top, fr = t.soft(t.n[:, 2] - .5), t.soft(-t.wy + Y0 + .05)
    F = Stencil(t, (0, Y0, 0), (1, 0, 0), (0, 0, 1), 1., 'w', 9)
    for x in CX:
        for z in CZ:
            d = F.disc(x, z, .160) * fr; t.paint('#0e1012', d); r = F.ring(x, z, .172, .022) * fr; t.paint(IVO, r)
    t.paint('#e0a020', (F.box(0, Z0 + BH / 2, 2 * BW, BH, .1) - F.box(0, Z0 + BH / 2, 2 * BW - .09, BH - .09, .06)) * fr)
    D = above(t, (0, .06, Z0 + BH)); t.paint(GRN_D, above(t, (0, -.42, Z0 + BH), 1.0).text(m.num) * top); t.paint(IVO, above(t, (0, 1.12, Z0 + BH), .62).sign() * top)
    for x in (-.485, 0., .485):
        cut(t, t.band(t.wx, x, .016) * top * t.soft(t.wy - .62), .005)
    for q in (1, -1):
        w = flank_(t, q, (q * BW, -.42, Z0 + BH / 2), .62); t.paint(GRN_D, w.text(m.num)); W = flank_(t, q, (q * BW, 0, Z0 + BH / 2))
        bolts(t, W, [(q * a, b) for a in (-1.50, -1.36, .34, .48, 1.42, 1.56) for b in (.42, -.42)], .020); t.paint(IVO_D, flank_(t, q, (q * BW, 1.02, Z0 + BH / 2 + .18), .20).letters('4021'))
        h, d = flank_(t, q, (q * BW, 1.02, Z0 + BH / 2 - .24)).hazard(.72, .13, .18); t.paint('#e0a020', h); t.paint('#15181a', d)


m.add(box.use('stone').brush(armour(lambda t: t.band(t.wy, -.42, 1.62) * (1 - t.soft(-t.wy + Y0 + .05)), lambda t: [t.band(t.wy, k, .022) for k in (-1.50, .39, .52, 1.62)], bp, low=.15)), 'box')
for i, x in enumerate(CX):                                                  # the rockets look out of their tubes
    for j, z in enumerate(CZ):
        g = lathe([(.128, .0), (.128, .10), (.115, .20), (.075, .32), (.025, .41), (0, .42)], 18, 2, 60).rot(x=90).move(x, Y0 + .10, z)

        def rk(t):
            k = -(t.wy - Y0) + .10
            t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#8d8570'), (.6, IVO), (1, '#fbf6e8')])); t.paint('#e8871a', t.soft(k - .30)); t.paint('#e0a020', t.band(k, .12, .035)); t.shade(.5, 1 - smoothstep(k, .0, .06), '#15181a')
        b = f'rk{i}{j}'; m.bone(b, (x, Y0 + .1, z), (x, Y0 - .2, z), 'box'); m.add(g.use('bone').brush(rk), b)
back = slab([(Y1 - .02, BW - .14, BW - .14, Z0 + .14, Z0 + BH - .14), (Y1 + .05, BW - .18, BW - .18, Z0 + .18, Z0 + BH - .18)], .05, .010)


def bk(t):
    metal(t, GREY, 0.); S = stern(t, (0, Y1, 0))
    for x in CX:
        for z in CZ:
            d = S.disc(-x, z, .125); t.paint('#ff9a24', d); t.paint('#ffd98a', S.disc(-x, z, .07)); t.paint('#15181a', S.ring(-x, z, .14, .030))


m.add(back.use('stone').brush(bk), 'box')
for q in (1, -1):                                                           # the lifting rams
    m.bone('ram' + ('.L' if q > 0 else '.R'), (q * .42, .35, 1.22), (q * .42, .35, 1.6), 'table')
    m.add(pipe([(q * .42, .35, 1.22), (q * .42, .12, 1.72)], .075, 14, 1).use('metal').brush(lambda t: (metal(t, GREY, 0.), t.paint('#c9d0cf', t.soft(t.z - .28)))), 'ram' + ('.L' if q > 0 else '.R'))

# ---- fire
m.dust(12, r=.20, col=('#7f7460', '#c2b697')); m.shockring('ring', 1.0, .14); m.shockring('ring2', 1.0, .2, '#ffd98a', '#c08a3a', .7)
ORDER = [(0, 2), (3, 2), (1, 2), (2, 2)]
for n_, (i, j) in enumerate(ORDER):
    b = f'fx_rocket{n_}'; m.bone(b, (0, 0, 0), (0, -.2, 0))
    m.add(lathe([(.09, -.55), (.115, -.45), (.115, .10), (.07, .26), (0, .38)], 14, 2, 60).rot(x=90).use('bone').brush(lambda t: (t.paint(IVO), t.paint('#e8871a', t.soft(-t.y - .2)))), b)
    for k, l, c, al in ((1., 1., '#ff9d2a', .35), (.5, .75, '#fff0c8', .9)):
        g = tube([(0, .5, 0), (0, .62, 0), (0, .5 + .5 * l, 0), (0, .5 + 1.25 * l, 0)], [.06 * k, .12 * k, .08 * k, 0], 12, 3, sharp=180).paint(c).use('fx'); g.col[:, 3] = al * (1 - .8 * smoothstep(g.v[:, 1], .6, 1.7)); m.add(g, b, fx=True)
UPA = -24.
m.stance({'table': (0, 0, 10), 'box': (UPA, 0, 0), 'ram.L': (-6, 0, 0), 'ram.R': (-6, 0, 0)})

K = {}; T(K, 'hull', {0: (0, 0, 0), 24: (.10, 0, 0, 0, 0, .010), 48: (0, 0, 0), 72: (-.10, 0, 0, 0, 0, .010), 96: (0, 0, 0)}); T(K, 'table', {0: (0, 0, 0), 48: (0, 0, -5), 96: (0, 0, 0)}); T(K, 'box', {0: (0, 0, 0), 48: (-1.5, 0, 0), 96: (0, 0, 0)})
m.move('idle', 96, K, loop=True, step=3)

K, S = {}, (20, 26, 32, 38)
T(K, 'table', {0: (0, 0, 0), 13: (0, 0, -10), 54: (0, 0, -10), 72: (0, 0, 0)})
bx, hu = {0: (0, 0, 0), 13: (4, 0, 0)}, {0: (0, 0, 0), 13: (0, 0, 0, 0, 0, -.03)}
ang = math.radians(UPA + 4)
for n_, (i, j) in enumerate(ORDER):
    f = S[n_]; bx.update({f: (4, 0, 0), f + 2: (1.2, 0, 0), f + 5: (4, 0, 0)}); hu.update({f: (0, 0, 0, 0, 0, -.03), f + 2: (-1.6, 0, 0, 0, .06, -.05), f + 5: (.3, 0, 0, 0, 0, -.03)})
    p = A(CX[i], Y0 + .1, CZ[j]) - HB; R = lambda v: A(v[0], v[1] * cos(ang) - v[2] * sin(ang), v[1] * sin(ang) + v[2] * cos(ang)) + HB
    s0 = R(p); d0 = A(0, -cos(ang), -sin(ang)); e = A((-.7, .6, -.2, .3)[n_], -7.0 + (.5, -.2, -.6, .2)[n_], .35); mid = s0 + d0 * 2.4; mid[2] = min(mid[2], 4.3)
    P = lambda u: (1 - u) ** 2 * s0 + 2 * u * (1 - u) * mid + u * u * e
    ks = []
    for q_ in range(0, 11):
        u = q_ / 10; d = unit(P(min(u + .02, 1)) - P(max(u - .02, 0))); ks.append((f + q_, 1, tuple(P(u)), (math.degrees(math.asin(d[2])) * -1, 0, math.degrees(math.atan2(d[0], -d[1])))))
    show(K, f'fx_rocket{n_}', *ks)
    K.setdefault(f, {})[f'rk{i}{j}'] = dict(scale=1.); K.setdefault(f + 1, {})[f'rk{i}{j}'] = dict(scale=.001); K.setdefault(60, {})[f'rk{i}{j}'] = dict(scale=.001); K.setdefault(68, {})[f'rk{i}{j}'] = dict(scale=1.)
    m.puff(K, f + 10, (e[0], e[1], .1), .75, 3, 18, .7, 1.2, first=3 * n_)
show(K, 'fx_ring', (S[0] + 10, .2, (0, -7, .04)), (S[0] + 16, 1.2, (0, -7, .04)), (S[0] + 25, 1.7, (0, -7, .04)), (S[0] + 26, .01, (0, -7, .04)))
show(K, 'fx_ring2', (S[3] + 10, .2, (0, -7, .04)), (S[3] + 16, 1.4, (0, -7, .04)), (S[3] + 25, 1.8, (0, -7, .04)), (S[3] + 26, .01, (0, -7, .04)))
bx.update({58: (4, 0, 0), 76: (0, 0, 0)}); hu.update({58: (0, 0, 0), 76: (0, 0, 0)}); T(K, 'box', bx); T(K, 'hull', hu)
m.move('attack', 76, K, step=1, hit=S[0] + 10)

K, GA, GB = {}, 15, 48                                                       # the box comes down like a lid, the truck sinks onto its axles
T(K, 'table', {0: (0, 0, 0), GA: (0, 0, -10), GB: (0, 0, -10), 66: (0, 0, 0)}); T(K, 'box', {0: (0, 0, 0), GA: (24, 0, 0), 28: (24, 0, 0), 31: (22.5, 0, 0), 38: (24, 0, 0), GB: (24, 0, 0), 66: (0, 0, 0)})
T(K, 'hull', {0: (0, 0, 0), GA: (0, 0, 0, 0, 0, -.13), 28: (0, 0, 0, 0, 0, -.13), 31: (-1.4, 0, 0, 0, .10, -.14), 38: (0, 0, 0, 0, 0, -.13), GB: (0, 0, 0, 0, 0, -.13), 66: (0, 0, 0)}); m.puff(K, GA - 2, (0, 0, 0), 2.1, 12, 18, .3, 1.)
m.move('defend', 66, K, step=2, guard=(GA, GB))

K = {}
T(K, 'table', {0: (0, 0, -10), 34: (0, 0, -10), 54: (0, 0, 0)}); T(K, 'box', {0: (24, 0, 0), 32: (24, 0, 0), 50: (-4, 0, 0), 58: (0, 0, 0)}); T(K, 'hull', {0: (-1, 0, 0), 20: (-.8, 0, 0), 28: (2.6, 0, 0, 0, 0, -.04), 35: (-.8, 0, 0), 42: (0, 0, 0)})
for i, f in enumerate((0, 8, 16)):
    m.puff(K, f, (0, 4.6 - 1.5 * i, 0), 1.5, 4, 18, .4, 1.1, first=4 * i)
m.move('summon', 66, K, way={0: -5.0, 22: -.5, 29: .15, 37: 0, 66: 0}, step=2)

m.make(dict(clip='idle', frame=0, yaw=54, pitch=-5, zoom=1.08))
