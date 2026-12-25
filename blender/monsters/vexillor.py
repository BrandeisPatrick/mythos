"""Vexillor, the command crawler of the deck Trooper: four tracks, a plough as wide as the road, and one mast that the whole line can see."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper_machines import *
from forge import _stitch

m = Machine('vexillor', 'Vexillor, Mast of the Ninth Line', '09', tall=3.2, role='medium', level=6, atk=2400, defense=1800, range='melee', reach=3.2,
            lore='Eight crawlers carried this mast before it. When the banner moves forward the line moves forward, and the banner has no other gear.')
m.hull(.9)
m.tracks(1.06, .50, (-2.02, -.12), .84, links=30, n=2, tag='a'); m.tracks(1.06, .50, (.14, 2.04), .84, links=30, n=2, tag='b')

# ---- the hull: a long wedge between the tracks that spreads out above them
hull = slab([(-2.16, .62, .56, .56, .92), (-1.86, .72, .92, .46, 1.20), (-.40, .74, 1.22, .44, 1.46), (1.90, .74, 1.22, .44, 1.46), (2.24, .66, .98, .60, 1.26)], .10, .022, 1)


def hp(t):
    top = t.soft(t.n[:, 2] - .3)
    t.paint(GRN_D, Stencil(t, (0, -1.02, 1.35), (1, 0, 0), (0, 1, 0), .56, 'w', 9).text(m.num) * top)
    D = above(t, (0, 1.98, 1.46)); b = D.box(0, -.02, 1.5, .24, .04); cut(t, np.clip(b - D.box(0, -.02, 1.45, .19, .03), 0, 1)); f = b * t.stripes(t.wx, .11, .5); t.paint('#15181a', b * .9); t.paint(GUN, f).raise_(.012, f)
    for q in (1, -1):
        F = flank_(t, q, (q * 1.1, .7, 1.22)); bolts(t, F, [(q * a, k) for a in (-1.04, -.90, .30, .44, 1.0, 1.14) for k in (.11, -.11)], .017)
    S = stern(t, (0, 2.3, .92)); h, d = S.hazard(1.1, .16, .2); k = t.soft(t.wy - 2.12); t.paint('#e0a020', h * k); t.paint('#15181a', d * k)


m.add(hull.use('stone').brush(armour(lambda t: t.band(t.wy, -1.02, .78) * t.soft(t.n[:, 2] - .3), lambda t: [t.band(t.wy, k, .020) for k in (-1.43, -.61, .10, 1.10)], hp, dirt=.7)), 'hull')

# ---- the tower: two blind steps of armour
tow = slab([(-.18, .54, .40, 1.40, 1.86), (.16, .74, .60, 1.40, 2.34), (1.34, .74, .60, 1.40, 2.34), (1.66, .62, .50, 1.40, 2.02)], .10, .022, 1)


def tp(t):
    top = t.soft(t.n[:, 2] - .4)
    for q in (1, -1):
        t.paint(GRN_D, flank_(t, q, (q * .68, .74, 1.86), .52).text(m.num)); F = flank_(t, q, (q * .68, .74, 1.86)); bolts(t, F, [(a, b) for a in (-.52, .52) for b in (.34, -.34)], .020)
    D = above(t, (0, 1.02, 2.34)); r = D.ring(0, 0, .22, .022); cut(t, r); t.paint(IVO, D.box(0, 0, .18, .04, .01) * top); bolts(t, D, [(a, b) for a in (-.44, .44) for b in (-.18, .18)], .018)
    S = stern(t, (0, 1.6, 1.72)); b = S.box(0, 0, .62, .34, .04); f = b * t.stripes(t.wz, .085, .5); t.paint('#15181a', b); t.paint(GUN, f).raise_(.012, f)


m.add(tow.use('stone').brush(armour(lambda t: t.band(t.wy, .74, .84) * t.soft(np.abs(t.n[:, 0]) - .5), lambda t: [t.band(t.wy, k, .018) for k in (.32, 1.16)], tp, low=.15)), 'hull')
for q in (1, -1):                                                         # exhausts, and lockers on the shoulders
    m.add(pipe([(q * .92, 1.52, 1.42), (q * .92, 1.56, 1.90), (q * .96, 1.74, 2.26)], [.09, .095, .105], 14, 4, cap='flat').use('metal').brush(lambda t: (t.paint(t.ramp(t.wz, [(1.4, '#3b4043'), (1.9, '#5c4a3a'), (2.2, '#1d1b1a')])), cut(t, t.stripes(t.z, .09, .25)))), 'hull')
    m.add(slab([(.20, .15, .13, 1.44, 1.72), (1.18, .15, .13, 1.44, 1.72)], .03, .014, 1).move(q * .98).use('stone').brush(armour(None, lambda t: [t.band(t.wy, k, .018) for k in (.52, .86)], lambda t, q=q: (t.paint(IVO, flank_(t, q, (q * 1.12, .69, 1.58), .20).sign())), c=GREY, low=0.)), 'hull')

# ---- the plough: a bent blade in two wings, drawn as rows across the machine
m.bone('plough', (0, -1.95, .62), (0, -2.5, .62), 'hull')
XS = np.linspace(-1.50, 1.50, 17); rows = []
YF = lambda x: -3.02 + .46 * abs(x)
for x in XS:
    y, up = YF(x), .10 * abs(x)
    fr = [(-.10, .08), (.06, .30), (.12, .58), (.07, .90 + up), (-.06, 1.12 + up)]
    rows.append(np.array([(x, y + a, z) for a, z in fr] + [(x, y + a + .13, z) for a, z in fr[::-1]]))
pl = _stitch(rows, True, 30).bevel(.012, 1, 40)


def pp(t):
    F = t.soft(-t.n[:, 1] - .2); u, z = t.wx, t.wz
    metal(t, GREY, .1); iv = t.band(z, .70, .40) * F; t.paint(GRN, t.soft(z - .32) * F); t.paint(t.ramp(z, [(.5, IVO_D), (.9, IVO)]), iv * t.soft(np.abs(u) - .12))
    k = iv * t.soft(np.abs(u) - .12) * t.stripes(u * np.sign(u) + z * .8, .36, .5); t.paint('#15181a', k); t.paint('#e0a020', (iv * t.soft(np.abs(u) - .12) - k) * 1.)
    for e in (.49, .91):
        cut(t, t.band(z, e, .020) * F)
    B = 1 - t.soft(-t.n[:, 1] + .1); r = t.stripes(u, .42, .22) * B; t.paint(GUN, r).raise_(.016, r)
    worn(t, z - .08, 4, 3.); worn(t, np.abs(u) + 9 * (F < .5), 7, 1.)
    bolts(t, Stencil(t, (0, -3, 1.04), (1, 0, 0), (0, 0, 1), 1., 'w', 9), [(q * a, 0) for q in (1, -1) for a in (.25, .55, .85, 1.15)], .022)


m.add(pl.use('metal').brush(pp), 'plough')
for q in (1, -1):
    m.add(pipe([(q * .46, -1.86, .74), (q * .56, -2.62, .56)], .10, 14, 1).use('metal').brush(lambda t: (metal(t, GREY, 0.), t.paint('#e0a020', t.band(t.z, .30, .07)))), 'plough')

# ---- the mast: a lattice of four legs, twice as high as the crawler
MY, M0, M1 = .06, 1.80, 5.00
m.bone('mast', (0, MY + .30, 2.20), (0, MY + .30, 2.7), 'hull')
R0, R1 = .24, .085; hw = lambda z: R0 + (R1 - R0) * (z - M0) / (M1 - M0)
MC = A(0, MY + .30, 0); ZS = np.linspace(M0, M1, 8); cr = [(1, 1), (-1, 1), (-1, -1), (1, -1)]; P = lambda c, z: MC + A(c[0] * hw(z), c[1] * hw(z), z)
legs = [pipe([P(c, M0), P(c, M1)], [.040, .026], 8, 1) for c in cr]
lat = [pipe([P(cr[j], ZS[i]), P(cr[(j + 1) % 4], ZS[i + 1])] if (i + j) % 2 else [P(cr[(j + 1) % 4], ZS[i]), P(cr[j], ZS[i + 1])], .017, 5, 1) for i in range(7) for j in range(4)]
m.add(many(legs).use('metal').brush(lambda t: (metal(t, GREY, 0.), t.paint(IVO, t.stripes(t.wz, .92, .5) * t.soft(t.wz - 2.5)))), 'mast')
m.add(many(lat).use('metal').brush(lambda t: metal(t, (GRN_D, GRN, GRN_L), 0.)), 'mast')
foot_ = slab([(MC[1] - .36, .36, .30, 2.28, 2.44), (MC[1] + .36, .36, .30, 2.28, 2.44)], .04, .014)
m.add(foot_.use('metal').brush(lambda t: (metal(t, GREY, 0.), bolts(t, above(t, (0, MC[1], 2.44)), [(a, b) for a in (-.24, .24) for b in (-.24, .24)], .022))), 'hull')
m.lit(lathe([(.10, 5.12), (.135, 5.18), (.135, 5.34), (.09, 5.42), (0, 5.44)], 24, 1, 50).move(*MC), 'mast', '#fff0c4', '#f0a024', lambda t: np.clip(np.abs(t.wz - 5.26) / .16, 0, 1))      # the one light
m.add(lathe([(0, 4.98), (.16, 4.98), (.17, 5.03), (.14, 5.12), (0, 5.12)], 24, 1, 40).move(*MC).use('metal').brush(lambda t: metal(t, GREY, 0.)), 'mast')
# the ear of the line: a long bent grid that never stops turning
RZ = 4.62
m.bone('radar', MC + A(0, 0, RZ), MC + A(0, 0, RZ + .3), 'mast')
an = np.linspace(-.95, .95, 13); g = _stitch([np.array([(1.02 * sin(a), .62 - 1.02 * cos(a) + d, z) for d, z in ((0, RZ - .18), (0, RZ + .18), (.05, RZ + .18), (.05, RZ - .18))]) for a in an], True, 40)
m.add(g.move(MC[0], MC[1] + .0, 0).use('stone').brush(lambda t: (metal(t, (GRN_D, GRN, GRN_L), 0.), t.paint('#15181a', t.stripes(t.x, .125, .42) * t.band(t.z, RZ, .27)), t.paint(IVO, t.soft(np.abs(t.x) - .64)))), 'radar')

# ---- the banner on its yard, in front of the mast
YZ, YY = 4.18, MC[1] - .34
m.add(pipe([(-.66, YY, YZ), (.66, YY, YZ)], .035, 10, 2, cap='flat').use('metal').brush(lambda t: (metal(t, GREY, 0.), t.paint(IVO, t.soft(np.abs(t.wx) - .56)))), 'mast')
m.add(many([pipe([(q * .10, MC[1], YZ), (q * .10, YY, YZ)], .025, 8, 1) for q in (1, -1)]).use('metal').brush(lambda t: metal(t, GREY, 0.)), 'mast')
BNS = []
for i in range(3):
    z = YZ - .02 - .50 * i; m.bone(f'ban{i}', (0, YY, z), (0, YY, z - .48), f'ban{i-1}' if i else 'mast'); BNS.append(f'ban{i}')
nz = 14
br = [np.array([(x, YY - .012 + .035 * sin(5 * x + 1), z) for x in np.linspace(-.52, .52, 9)]) for z in np.linspace(YZ, YZ - 1.50, nz)]
for i, r in enumerate(br):                                                  # it ends in two tails
    r[:, 2] -= .30 * np.abs(r[:, 0] / .52) * smoothstep(i / (nz - 1), .5, 1.)
ban = loft(br).solidify(.022)


def bnp(t):
    t.paint(t.ramp(t.wz, [(YZ - 1.7, '#c8690f'), (YZ, '#ee9a1e')])); t.shade(.25, .5 + .5 * np.sin(5 * t.wx + 1), '#8a3f0c')
    S = lambda s: Stencil(t, (0, YY, YZ - .62), (1, 0, 0), (0, 0, 1), s, 'w', 9); t.paint(GRN_D, S(.92).sign()); t.paint(GRN_D, t.band(np.abs(t.wx), .46, .035)); t.paint(GRN_D, t.band(t.wz, YZ - .10, .04))


m.add(ban.use('cloth').brush(bnp), bones=BNS)

# ---- dust, light
m.dust(16, r=.21, col=('#7f7460', '#c2b697')); m.shockring('ring', 1.0, .14); m.shockring('ring2', 1.0, .2, '#ffd98a', '#c08a3a', .7)
m.stance({'plough': (0, 0, 0)})


def live(L, turns):
    def fn(a, f):
        a._set('radar', quat((0, 0, (360. * turns * f / L + 180) % 360 - 180)))
    return fn


def wave(K, L, amp=4., n=2, base=()):
    """The banner swings; base = {frame: degrees it is blown back}."""
    fr = np.arange(0, L + 1, 6); fr = np.unique(np.append(fr, L)); b = dict(base) or {0: 0, L: 0}; ks = sorted(b)
    for f in fr:
        w = float(np.interp(f, ks, [b[k] for k in ks]))
        for i in range(3):
            K.setdefault(int(f), {})[f'ban{i}'] = dict(rot=(w * (.5, .8, 1.)[i] + amp * (.5, 1, 1.5)[i] * (sin(2 * pi * n * f / L - .9 * i) + sin(.9 * i)), 0, 0))


K = {}; T(K, 'hull', {0: (0, 0, 0), 24: (.12, 0, 0, 0, 0, .010), 48: (0, 0, 0), 72: (-.12, 0, 0, 0, 0, .010), 96: (0, 0, 0)}); T(K, 'mast', {0: (0, 0, 0), 24: (.5, .4, 0), 72: (-.5, -.4, 0), 96: (0, 0, 0)}); wave(K, 96)
m.move('idle', 96, K, live=live(96, 1), loop=True, step=3)

K, HIT = {}, 30                                                             # it backs, lowers the plough, and drives through
T(K, 'hull', {0: (0, 0, 0), 12: (1.4, 0, 0), 20: (-2.0, 0, 0), HIT: (3.0, 0, 0, 0, 0, -.03), HIT + 6: (-1.0, 0, 0), HIT + 14: (0, 0, 0), 72: (0, 0, 0)})
T(K, 'plough', {0: (0, 0, 0), 12: (-13, 0, 0, 0, 0, .06), 22: (-13, 0, 0, 0, 0, .06), HIT - 1: (1, 0, 0, 0, -.04, -.01), HIT + 4: (-19, 0, 0, 0, -.12, .10), HIT + 14: (-8, 0, 0), 60: (0, 0, 0)})
T(K, 'mast', {0: (0, 0, 0), 12: (4, 0, 0), 21: (-7, 0, 0), HIT: (-3, 0, 0), HIT + 5: (11, 0, 0), HIT + 12: (-4, 0, 0), HIT + 19: (2, 0, 0), 60: (0, 0, 0)}); wave(K, 72, 3., 2, {0: 0, 12: -14, 20: 0, 30: 0, 37: -38, 47: 0, 56: -10, 72: 0})
impact(m, K, HIT, (0, -5.0), 1.6, 12)
m.move('attack', 72, K, way={0: 0, 12: -.6, 18: -.45, HIT: 2.0, HIT + 10: 2.2, HIT + 14: 2.2, 64: 0, 72: 0}, live=live(72, 1), step=1, hit=HIT)

K, GA, GB = {}, 15, 48                                                      # the plough comes up as a wall, the mast calls the line
T(K, 'plough', {0: (0, 0, 0), GA: (-9, 0, 0, 0, -.05, .52), 28: (-9, 0, 0, 0, -.05, .52), 31: (-6, 0, 0, 0, .12, .50), 38: (-9, 0, 0, 0, -.05, .52), GB: (-9, 0, 0, 0, -.05, .52), 66: (0, 0, 0)})
T(K, 'hull', {0: (0, 0, 0), GA: (-.6, 0, 0, 0, 0, -.05), 28: (-.6, 0, 0, 0, 0, -.05), 31: (-1.8, 0, 0, 0, .10, -.05), 38: (-.6, 0, 0, 0, 0, -.05), GB: (-.6, 0, 0, 0, 0, -.05), 66: (0, 0, 0)}); T(K, 'mast', {0: (0, 0, 0), GA: (0, 0, 0), 30: (0, 0, 0), 33: (4, 0, 0), 40: (-1.5, 0, 0), GB: (0, 0, 0), 66: (0, 0, 0)}); wave(K, 66, 4., 2)
z0 = (0, 0, 0); c = lambda z: (0, MC[1], z)
show(K, 'fx_ring2', (GA - 4, .25, c(5.2)), (GA + 3, 1.5, c(3.4)), (GA + 10, 2.9, c(.3)), (GA + 16, 3.2, c(.04)), (GA + 18, .01, c(.04))); show(K, 'fx_ring', (31, .25, c(5.2)), (37, 1.5, c(3.4)), (43, 2.9, c(.3)), (48, 3.2, c(.04)), (50, .01, c(.04)))
m.puff(K, GA - 2, (0, -.6, 0), 2.4, 16, 18, .3, 1.)
m.move('defend', 66, K, live=live(66, 1), step=2, guard=(GA, GB))

K = {}                                                                      # it drives in with the mast laid back, then the mast rises
T(K, 'hull', {0: (-1, 0, 0), 20: (-.8, 0, 0), 28: (2.4, 0, 0, 0, 0, -.03), 35: (-.7, 0, 0), 42: (0, 0, 0), 72: (0, 0, 0)}); T(K, 'mast', {0: (-74, 0, 0), 28: (-74, 0, 0), 46: (6, 0, 0), 53: (-3, 0, 0), 60: (0, 0, 0)}); T(K, 'plough', {0: (-9, 0, 0, 0, 0, .10), 30: (-9, 0, 0, 0, 0, .10), 40: (0, 0, 0)})
wave(K, 72, 3., 2, {0: 0, 28: 0, 38: -22, 50: 0, 56: -8, 72: 0})
for i, f in enumerate((0, 8, 17)):
    m.puff(K, f, (0, 4.6 - 1.6 * i, 0), 1.6, 5, 18, .4, 1.1, first=5 * i)
m.move('summon', 72, K, way={0: -5.0, 22: -.5, 29: .15, 37: 0, 72: 0}, live=live(72, 1), step=2)
m.make(dict(clip='idle', frame=0, yaw=36, pitch=-6, zoom=1.10))
