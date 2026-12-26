"""Arcwright, the coil tower of the deck Trooper: a tracked carrier under one great coil, crowned by a ring in which the thunder stands."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper_machines import *

m = Machine('arcwright', 'Arcwright, Tower of the Low Thunder', '47', tall=3.8, role='medium', attribute='THUNDER', level=5, atk=2200, defense=1800, range='ranged',
            lore='What it carries was made to weld ships. The crew learned long ago that it does not care what it joins, and nobody on board ever has to raise his voice above its hum.')
m.hull(.8)
m.bone('tower', (0, .05, 1.10), (0, .05, 1.6), 'hull')
m.bone('coil', (0, .05, 1.75), (0, .05, 2.4), 'tower')
m.bone('crown', (0, .05, 3.05), (0, .05, 3.4), 'coil')
m.tracks(.94, .52, (-1.42, 1.50), .84, links=34, n=3)

# ---- the carrier: a low wedge, its deck a turntable
hull = slab([(-1.50, .60, .60, .52, .64), (-1.24, .64, .70, .32, .84), (-.62, .64, 1.02, .30, 1.10), (1.10, .64, 1.02, .30, 1.10), (1.44, .62, .90, .38, 1.00), (1.56, .58, .76, .54, .84)], .08, .020)


def hp(t):
    top = t.soft(t.n[:, 2] - .35); D = above(t, (0, 1.16, 1.1))
    for q in (1, -1):
        b = D.box(q * .56, 0, .52, .36, .04); cut(t, np.clip(b - D.box(q * .56, 0, .47, .31, .03), 0, 1)); f = b * t.stripes(t.wx, .10, .5); t.paint('#15181a', b * .9); t.paint(GUN, f).raise_(.012, f)
    bolts(t, D, [(q * .92, k) for q in (1, -1) for k in (.10, .02, 1.40, 1.32)], .018)
    S = stern(t, (0, 1.6, .68)); h, d = S.hazard(1.0, .13, .18); k = t.soft(t.wy - 1.46); t.paint('#e0a020', h * k); t.paint('#15181a', d * k)
    N = Stencil(t, (.36, -1.05, .95), (1, 0, 0), (0, 1, 0), .34, 'w', 9); t.paint(GRN_D, N.text(m.num) * t.soft(-t.wy - .66) * top)


m.add(hull.use('stone').brush(armour(lambda t: t.soft(-t.wy - .66) * t.soft(t.wx - .08) * t.soft(.66 - t.wx) * t.soft(t.n[:, 2] - .2), lambda t: [t.band(t.wy, k, .018) * t.soft(t.n[:, 2] - .35) for k in (-.62, .86)], hp, dirt=.6)), 'hull')
for q in (1, -1):                                                         # the capacitors, lying along the flanks
    c = pod([(-.62, .17, .17), (-.54, .23, .23), (.54, .23, .23), (.62, .17, .17)], 26, 2., 1, .02, None, (0, 0)).rot(x=90).move(q * .80, .34, 1.30)

    def cap(t):
        t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, IVO_D), (.7, IVO), (1, '#f6f1e2')])); z = np.abs(t.z)
        t.paint(GUN_D, t.soft(z - .50)); k = t.band(z, .33, .05); t.paint('#e0a020', k); cut(t, t.band(z, .42, .014) + t.band(z, .24, .014))
        t.paint(GRN_D, Stencil(t, (q * .2, 0, 0), (0, 0, -q), (0, 1, 0), .20, deep=.3).text(m.num))
    m.add(c.use('bone').brush(cap), 'hull')

# ---- the tower: a foot with yokes, ceramic discs, the copper coil
foot = lathe([(.74, 1.06), (.78, 1.12), (.78, 1.24), (.56, 1.34), (.46, 1.56), (.46, 1.70), (0, 1.70)], 40, 1, 35).move(0, .05, 0)
m.add(foot.use('stone').brush(armour(None, lambda t: [t.stripes(np.arctan2(t.x, t.y - .0) * .78, .204, .10) * t.band(t.wz, 1.18, .12), t.band(t.wz, 1.45, .018)], c=GREY, low=.1)), 'tower')
prof = [(.36, 1.70)]
for i in range(4):
    z = 1.74 + .135 * i; r = .56 - .035 * i
    prof += [(.30, z), (r - .05, z + .015), (r, z + .045), (r - .05, z + .075), (.30, z + .100)]
prof += [(.34, 2.28), (.0, 2.28)]
m.add(lathe(prof, 40, 1, 40).move(0, .05, 0).use('bone').brush(lambda t: (t.paint(t.ramp(np.hypot(t.x, t.y - .0), [(.28, '#6d6453'), (.40, IVO_D), (.52, '#f6f1e2')])), t.shade(.25, 1 - np.clip(t.n[:, 2] * .5 + .5, 0, 1), '#3a3428'))), 'tower')
coil = lathe([(.40, 2.26), (.42, 2.30), (.43, 2.36), (.43, 3.02), (.36, 3.10), (.25, 3.18), (.20, 3.30), (0, 3.30)], 40, 2, 40).move(0, .05, 0)


def coilp(t):
    z = t.wz; k = t.band(z, 2.69, .64); w = t.stripes(z, .064, .60) * k
    metal(t, GREY, 0.); t.paint(t.ramp(t.n[:, 2] * .3 + .5 + .3 * np.sin(np.arctan2(t.x, t.y) + .8), [(0, '#6a3f1a'), (.5, '#b06f2c'), (1, '#e2a558')]), k)
    t.shade(.7, k - w, '#1c0f06').raise_(.012, w)
    for e in (2.36, 3.02):
        t.paint(IVO, t.band(z, e, .05)); cut(t, t.band(z, e + .032, .012))


m.add(coil.use('metal').brush(coilp), 'coil')
for i in range(3):                                                        # three struts hold the crown
    a = 2 * pi * i / 3 + pi / 3; d = A(sin(a), -cos(a), 0); o = A(0, .05, 0)
    g = pipe([o + d * .64 + UP * 1.22, o + d * .74 + UP * 1.75, o + d * .72 + UP * 2.6, o + d * .85 + UP * 3.47], [(.060, .085), (.055, .08), (.05, .07), (.04, .05)], 10, 4)
    m.add(g.use('stone').brush(armour(lambda t: t.band(t.z, 1.05, .30), lambda t: [t.band(t.z, k, .016) for k in (.45, .88, 1.22)], low=.1)), 'tower')
CZ = 3.62
tor = ring(.86, .165, 56, 18, sharp=180).move(0, .05, CZ)


def torp(t):
    a = np.arctan2(t.wx, -t.wy + .05); r = np.hypot(t.wx, t.wy - .05)
    metal(t, ('#3a444c', '#5d6973', '#a9b4ba'), 0.)
    for k in range(3):
        c = 2 * pi * k / 3 + pi / 3; e = np.abs(np.angle(np.exp(1j * (a - c)))) * .86
        t.paint(IVO, t.soft(.16 - e)); cut(t, t.band(e, .17, .016)); t.paint('#e0a020', t.band(e, .215, .03))
    inn = t.soft(.735 - r); t.paint('#ffb437', inn * .9)


m.add(tor.use('metal').brush(torp), 'crown')
m.lit(ball((.27, .27, .30), 26, 16).move(0, .05, CZ - .02), 'crown', '#fff2cc', '#f3a324', lambda t: np.clip(1 - np.abs(t.n[:, 1] * .7 + t.n[:, 2] * .6), 0, 1))
m.add(lathe([(.16, 3.26), (.24, 3.34), (.22, 3.42), (0, 3.42)], 26, 1, 40).move(0, .05, 0).use('metal').brush(lambda t: metal(t, GREY, 0.)), 'crown')
zz = [(.24, 0), (.36, .09), (.43, -.07), (.55, .07), (.62, -.05), (.72, .0)]
for i in range(3):                                                        # the thunder between core and ring
    a = 2 * pi * i / 3 + .25; d, e = A(sin(a), -cos(a), 0), A(cos(a), sin(a), 0)
    P = [A(0, .05, CZ) + d * r + e * k + UP * k * .8 for r, k in zz]
    m.lit(tube(P, [.045, .05, .045, .05, .04, .03], 6, 1, sharp=40), 'crown', '#ffe9b0', '#ffc24a')

# ---- light
OUT = 5.4
for i in range(6):                                                          # six jagged arcs, never the same: two or three stand at a time, one takes over from the other
    b = f'fx_bolt{i}'; m.bone(b, (0, 0, 0), (0, -.3, 0)); rs = np.random.RandomState(i + 11); u = np.concatenate([[0], (np.arange(1, 11) + rs.uniform(-.28, .28, 10)) / 11, [1]]); am = .36 * np.sin(pi * u) ** .55; sg = np.where(np.arange(12) % 2, 1, -1) * rs.uniform(.45, 1., 12); a_ = 2 * pi * i / 6
    P = np.stack([am * (sg * cos(a_) + .35 * rs.uniform(-1, 1, 12)), -u * OUT, am * (sg * sin(a_) + .35 * rs.uniform(-1, 1, 12))], 1)
    for r, c, al in ((.12, '#f08a1c', .60), (.052, '#fff0c0', 1.)):
        g = tube(P, r * (.55 + .45 * np.sin(pi * np.clip(u * .92 + .06, 0, 1))), 5, 1, sharp=180).paint(c).use('fx'); g.col[:, 3] = al; m.add(g, b, fx=True)
torn(m, 'spray', 1.5, 1.2, 7, FIRE_, seed=5)
for i in range(4):                                                          # the rings that climb the coil: thick, so that they are seen from above
    b = f'fx_climb{i}'; m.bone(b, (0, 0, 0), (0, 0, .2)); g = lathe([(.84, -.09), (1., 0), (.84, .09), (.78, 0), (.84, -.09)], 22, 1, 180).paint('#ffb43a').use('fx'); g.col[:, 3] = .92; m.add(g, b, fx=True)
m.bone('fx_ball', (0, 0, 0), (0, 0, .2))
for r, al, c in ((.24, .28, '#ff9f2e'), (.14, .55, '#ffc45a'), (.07, .95, '#fff0c8')):
    g = ball(r, 18, 12).paint(c).use('fx'); g.col[:, 3] = al; m.add(g, 'fx_ball', fx=True)
for i in range(3):
    m.shockring(f'hoop{i}', 1.0, .08, '#ffe3a0', '#ffb43a', .85)
m.dust(9, r=.18, col=('#7f7460', '#c2b697')); 
m.stance({'tower': (0, 0, 14)})

K = {}; T(K, 'hull', {0: (0, 0, 0), 48: (0, 0, 0, 0, 0, .012), 96: (0, 0, 0)}); T(K, 'crown', {0: (0, 0, 0), 32: (0, 0, 40), 64: (0, 0, 80), 96: (0, 0, 120)})      # the crown turns by a third: it looks the same again
m.move('idle', 96, K, loop=True, step=3)

K, ON, OFF_ = {}, 26, 46
T(K, 'tower', {0: (0, 0, 0), 14: (0, 0, -14), 56: (0, 0, -14), 72: (0, 0, 0)}); T(K, 'crown', {0: (0, 0, 0), ON: (0, 0, 120), 46: (0, 0, 240), 72: (0, 0, 360)})
T(K, 'hull', {0: (0, 0, 0), ON - 3: (2.2, 0, 0, 0, 0, -.03), ON + 1: (-4.0, 0, 0, 0, .10, .03), 38: (-2.0, 0, 0, 0, .06, 0), 46: (-1.2, 0, 0), 60: (0, 0, 0)}); T(K, 'coil', {0: (0, 0, 0), 20: (0, 0, 0, 0, 0, -.14), ON + 1: (0, 0, 0, 0, 0, .12), 58: (0, 0, 0)})
S0, E0 = A(0, -1.02, CZ), A(0, -7.0, CZ); D0 = E0 - S0
rx, k = -math.degrees(math.atan2(D0[2], -D0[1])), np.linalg.norm(D0) / OUT
for i, f in enumerate((1, 6, 11, 15)):                                      # rings of light climb the coil, each faster than the last, and run together in the crown
    n = 9 - i; show(K, f'fx_climb{i}', (f, .6, (0, .05, 1.5)), (f + 2, .98, (0, .05, 1.8)), (f + n - 2, .90, (0, .05, 2.95)), (f + n, 1.10, (0, .05, CZ)), (f + n + 2, .40, (0, .05, CZ)))
show(K, 'fx_ball', (12, .3, tuple(S0)), (ON - 3, 1.8, tuple(S0)), (ON + 2, 1.2, tuple(S0)), (OFF_ - 4, 1.0, tuple(S0)), (OFF_ + 3, .05, tuple(S0)))
for i, f in enumerate((ON - 2, ON, ON + 4, ON + 7, ON + 11, ON + 14)):      # each reaches out, swings a little, thins away while the next one is there
    sw = lambda f, i=i: (rx + 1.0 * sin(f * .35 + i), 0, 1.2 * cos(f * .30 + 2 * i))
    show(K, f'fx_bolt{i}', (f, (.25, k, .25), tuple(S0), sw(f)), (f + 2, (1, k, 1), tuple(S0), sw(f + 2)), (f + 4, (1.1, k, 1.1), tuple(S0), sw(f + 4)), (f + 7, (.12, k, .12), tuple(S0), sw(f + 7)))
burst(K, 'spray', ON + 3, (0, -7.0, .05), 1.1, 18)
m.move('attack', 74, K, step=1, hit=ON + 3)

K, GA, GB = {}, 14, 48
T(K, 'hull', {0: (0, 0, 0), GA: (0, 0, 0, 0, 0, -.07), 28: (0, 0, 0, 0, 0, -.07), 31: (-1.5, 0, 0, 0, .06, -.08), 38: (0, 0, 0, 0, 0, -.07), GB: (0, 0, 0, 0, 0, -.07), 64: (0, 0, 0)}); T(K, 'coil', {0: (0, 0, 0), GA: (0, 0, 0, 0, 0, -.16), GB: (0, 0, 0, 0, 0, -.16), 64: (0, 0, 0)}); T(K, 'crown', {0: (0, 0, 0), 32: (0, 0, 120), 64: (0, 0, 240)})
for i, (z, r) in enumerate(((.45, 1.9), (1.5, 1.7), (2.6, 1.35))):
    p = lambda dz=0.: (0, .05, z + dz)
    show(K, f'fx_hoop{i}', (GA - 5 + 2 * i, .1, (0, .05, 3.2)), (GA + 2 + 2 * i, r, p()), (28, r, p(.04)), (31, r * 1.07, p(-.05)), (38, r, p()), (GB, r, p(.03)), (GB + 6, .1, (0, .05, 3.2)))
m.move('defend', 64, K, step=2, guard=(GA, GB))

K = {}
T(K, 'hull', {0: (-1, 0, 0), 20: (-.8, 0, 0), 27: (2.4, 0, 0, 0, 0, -.03), 34: (-.6, 0, 0), 42: (0, 0, 0)}); T(K, 'coil', {0: (0, 0, 0, 0, 0, -.16), 30: (0, 0, 0, 0, 0, -.16), 46: (0, 0, 0, 0, 0, .05), 54: (0, 0, 0)}); T(K, 'tower', {0: (0, 0, -14), 30: (0, 0, -14), 56: (0, 0, 0)}); T(K, 'crown', {0: (0, 0, 0), 30: (0, 0, 0), 66: (0, 0, 120)})
for i, f in enumerate((0, 8, 16)):
    m.puff(K, f, (0, 4.0 - 1.4 * i, 0), 1.2, 3, 18, .4, 1.1, first=3 * i)
show(K, 'fx_hoop0', (46, .5, (0, .05, CZ)), (54, 1.5, (0, .05, CZ)), (62, 1.9, (0, .05, CZ)), (63, .01, (0, .05, CZ)))
m.move('summon', 66, K, way={0: -4.4, 22: -.4, 28: .12, 36: 0, 66: 0}, step=2)

m.make(dict(clip='idle', frame=0, yaw=34, pitch=-5, zoom=1.06))
