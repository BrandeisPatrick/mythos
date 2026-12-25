"""Chochinra, Lantern Wraith: a temple lantern that has burst open round its own fire. A roof with four horned corners for a helm, two burning slits under its brow, the paper
torn into fangs, and two arms of night in gauntlets of lacquer; below the waist it is only smoke (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Yokai('chochinra', 'Chochinra, Lantern Wraith', attribute='FIRE', type='Zombie', level=3, atk=1100, defense=1900, range='ranged', reach=6.2, role='small', accent='#ffb066',
          lore='It hung before the inn for a hundred years and was never once blown out. The night the last guest left, it unhooked itself and went to look for him.')

Z0, H, ZM, AM, NR = .60, 1.02, .98, 1.45, 10
Rs = lambda q: .215 + .205 * np.sin(pi * np.clip(q, 0, 1) ** .95) ** .62
R_ = lambda z: Rs((z - Z0) / H) + .020 * np.abs(sin(pi * NR * (z - Z0) / H)) ** .7
lens = lambda a: np.sqrt(np.clip(1 - (np.abs(a) / AM) ** 2.4, 0, 1))
tooth = lambda a, n, o: np.maximum(1 - np.abs(2 * ((a * n + o) % 1) - 1) * 1.15, 0) ** 1.2
zU = lambda a: ZM + .035 * np.abs(a / AM) ** 2 + .125 * lens(a) - .100 * tooth(a, 1.25, .5) * lens(a) ** .7
zL = lambda a: ZM + .035 * np.abs(a / AM) ** 2 - .115 * lens(a) + .070 * tooth(a, 1.25, 0) * lens(a) ** .7

# ---------------------------------------------------------------- bones
m.bone('core', (0, 0, ZM - .2), (0, 0, ZM), 'root')
m.bone('up', (0, .34, ZM), (0, .34, ZM + .3), 'core')
m.bone('cap', (0, 0, Z0 + H), (0, 0, Z0 + H + .2), 'up')
EY = A(0, -.385, 1.37)
m.bone('eye', EY, EY + A(0, 0, .12), 'up'); m.bone('lid', EY + A(0, .03, 0), EY + A(.12, .03, 0), 'up')
SL = spline(np.array([(.22, .06, 1.46), (.56, .10, 1.50), (.80, .04, 1.22), (.84, -.26, .98), (.86, -.46, .90)]), 6)
slv = m.chain('slv', [SL[i] for i in (2, 12, 21, 24)], 'up', '.L')
TL = [spline(np.array(q), 5) for q in ([(0, .02, .66), (.02, .06, .44), (-.04, .22, .24), (.05, .48, .12), (.02, .74, .20), (-.06, .86, .36)],
                                       [(.12, -.04, .66), (.17, -.08, .46), (.13, -.03, .28), (.22, .06, .14), (.34, .02, .10)],
                                       [(-.12, -.04, .66), (-.17, -.06, .44), (-.10, .00, .25), (-.19, .10, .10), (-.33, .10, .12)])]
tl = [m.chain(f'tail{i}_', [P[int(k)] for k in np.linspace(1, len(P) - 1, 4)], 'core') for i, P in enumerate(TL)]
m.mirror_bones()


# ---------------------------------------------------------------- paint
def skin(t):
    a = np.arctan2(t.wx, -t.wy)
    u, z, q = a * .42, t.wz, (t.wz - Z0) / H
    out = 1 - inner(t)
    wash(t, q, [(0, N0), (.45, N1), (.8, N2), (1, '#3b3880')], INK, .5)
    rib = np.abs(((q * NR) % 1 + .5) % 1 - .5) / NR * H                       # the hoops of bamboo, seen through the paper
    t.paint('#8a5a9a', smoothstep(np.abs(z - ZM), .50, .08) * smoothstep(np.abs(a), 2.6, .8) * out * .35)      # the lamp shines through the paper
    t.shade(.6, smoothstep(rib, .022, 0), INK).light(.10, smoothstep(np.abs(rib - .045), .02, 0) * out, N3)
    drift(t, u, z, .62, .115, 3, mask=out * t.soft(z - 1.12) * smoothstep(np.abs(a), .75, 1.0) * smoothstep(np.abs(a), 2.45, 2.35), share=.9, fill=P1)
    surf(t, u, z, .80 + .13 * smoothstep(np.abs(a), 1.3, 2.2), .105, .46, 1, mask=out, step=.045, lines=4)
    mouth = np.maximum(zL(a) - z, z - zU(a)) * lens(a) + (1 - lens(a)) * .5   # the fire shines through the paper round the mouth
    g = smoothstep(np.where(z > ZM, z - zU(a), zL(a) - z), .20, .0) * (np.abs(a) < AM * .97) * out
    t.paint(t.ramp(g, [(0, V1), (.6, V2), (1, G2)]), g * .92)
    t.paint(INK, t.soft(.013 - np.where(z > ZM, z - zU(a), zL(a) - z)) * (np.abs(a) < AM) * out * .85)
    for q_ in (1, -1):                                                       # two slits cut into the paper, burnt at the rim
        d_ = np.hypot((u * q_ - .150) / .115, (z - EY[2] - .30 * (u * q_ - .150)) / .040); t.paint(INK, t.soft((1.45 - d_) * .04) * (z > ZM) * (np.abs(a) < 1.2))
    t.paint(t.ramp(z, [(1.40, N1), (1.62, INK)]), t.soft(z - 1.50) * out)
    moon(t, 0, 1.31, .205, 'back')
    paper(t, 2, .5, N3)
    t.paint(t.ramp(smoothstep(np.abs(z - ZM), .5, 0), [(0, V0), (1, '#ff9a4a')]), 1 - out)


def lacquer(c0, c1, edge=G1):
    def fn(t):
        wash(t, t.n[:, 2], [(-.8, c0), (.2, c1), (1, hexmix(c1, N3, .35))], INK)
        r = np.hypot(t.wx, t.wy)
        gold(t, t.band(r, r.max() * .97, .018) * (t.n[:, 2] > .2))
        if r.max() > .27 and t.wz.max() > 1:                                     # seen from above: the moon's own colours, and the crest
            t.paint(V1, t.band(r, .205, .022))
            crest(t, 0, 0, .150, 'top', col=P1)
    return fn


# ---------------------------------------------------------------- the body: two halves of paper
def half(zlo, zhi, top, n):
    a = np.linspace(-pi, pi, 68, endpoint=False)
    q = np.linspace(0, 1, n)[:, None]
    z = zlo(a) * (1 - q) + zhi(a) * q
    P = lambda o: np.stack([(R_(z) - o) * sin(a), -(R_(z) - o) * cos(a), z], -1)
    g = sheet(P(0), P(.014), True)
    aa, zz = np.abs(np.arctan2(g.v[:, 0], -g.v[:, 1])), g.v[:, 2]
    e = .5 * smoothstep(aa, .6, AM); d = np.abs(zz - (ZM + .035 * np.minimum(aa / AM, 1.5) ** 2))
    w = (1 - e * smoothstep(d, .34, .04)) if top else e * smoothstep(d, .30, .04)
    g.w = ('map', {'up': w, 'core': 1 - w}, 0)
    return g.brush(skin)


m.add(half(lambda a: 0 * a + Z0, zL, False, 17))
m.add(half(zU, lambda a: 0 * a + Z0 + H, True, 25))
a = np.linspace(1.40, 2 * pi - 1.40, 34); q = np.linspace(.04, .96, 14)[:, None]       # the light inside
rr = R_(Z0 + H * q) * .90
P = np.stack([rr * sin(a), -rr * cos(a), (Z0 + H * q) + 0 * a], -1)
glow = sheet(P, P * [.96, .96, 1], False, mat='glow:#ff8a34')
g_ = turned([(0, 0), (.30, 0), (.30, .02), (0, .02)], 24, 1, 'glow:#ff8a34').move(0, 0, Z0 + .13)          # the bed of the fire
m.add(g_.brush(lambda t: t.paint(t.ramp(np.hypot(t.x, t.y), [(0, '#ffd98a'), (.14, '#ffa646'), (.30, '#e2482a')]))), 'core')
m.add(glow.brush(lambda t: t.paint(t.ramp(np.hypot(t.wz - ZM, t.wx * .5), [(0, '#ffd98a'), (.12, '#ffa646'), (.26, '#e2482a'), (.42, V0)]))), 'core')
for z, r, b, c in ((Z0, .225, 'core', (N0, N1)), (Z0 + H, .235, 'cap', (N0, N1))):          # two rims of lacquer
    s = 1 if z > 1 else -1
    pr = [(r * .1, z + s * .085), (r * .74, z + s * .082), (r * .86, z + s * .058), (r * 1.13, z + s * .050), (r * 1.20, z + s * .020), (r * 1.13, z - s * .014), (r * .5, z - s * .014)]
    m.add(turned(pr, 44, 2).brush(lacquer(*c)), b)
h = np.linspace(0, pi, 15)
m.add(tube(np.stack([.155 * cos(h), 0 * h, Z0 + H + .07 + .16 * sin(h)], 1), .024, 12, 2, sharp=180).use('bone').brush(lambda t: wash(t, t.n[:, 2], [(-1, V0), (0, V1), (1, V2)])), 'cap')
for q_ in (1, -1):
    a_ = q_ * .150 / .42 * .95; c = A(R_(EY[2]) * sin(a_), -R_(EY[2]) * cos(a_), EY[2])
    g = ball((.118, .030, .042), 18, 10); k_ = g.v[:, 0] * q_ / .118; g.v[:, 2] *= np.interp(k_, [-1, -.2, 1], [.5, 1.1, .8]); g.p0 = g.v.copy()
    m.add(g.use('glow:#ffb75e').brush(lambda t: t.paint(t.ramp(np.hypot(t.x / .118, t.z / .042), [(0, '#fff3cc'), (.5, '#ffc45e'), (1, '#e2562a')]))).rot(0, -q_ * 17, 0).rot(0, 0, math.degrees(a_)).move(*c), 'eye')


def browp(t):
    wash(t, t.n[:, 2], [(-.8, INK), (.2, N0), (1, N2)], INK); gold(t, t.soft(.018 - (t.z - t.x ** 2 * 1.1 + .055)))


# the brow: one hard beam of lacquer over both, bent up at its ends
x_ = np.linspace(-1, 1, 25); P = np.stack([.46 * sin(x_ * 1.15), -.47 * cos(x_ * 1.15), EY[2] + .055 + .135 * np.abs(x_) ** 1.25], 1)
g = sweep(P, np.stack([sin(x_ * 1.15) * .7, -cos(x_ * 1.15) * .7, 0 * x_ + .7], 1), np.interp(np.abs(x_), [0, .7, 1], [.052, .060, .02]), np.interp(np.abs(x_), [0, .8, 1], [.040, .036, .01]), .1, 12).use('bone')
m.add(g.brush(lambda t: (wash(t, t.wz, [(1.36, INK), (1.50, N1), (1.6, N2)], INK), gold(t, t.soft(-t.x - .034) + 0 * t.x))), 'lid')


def roofp(t):
    r = np.maximum(np.abs(t.x), np.abs(t.y)); a = np.arctan2(t.y, t.x); up = t.n[:, 2] > .05
    wash(t, t.z, [(-.05, N0), (.12, N1), (.34, N2)], INK, .5)
    side_ = np.where(np.abs(t.x) > np.abs(t.y), t.y, t.x); k = np.abs(((side_ / .092) % 1) - .5)
    t.shade(.55, smoothstep(k, .36, .5) * up, INK).raise_(.012, (1 - (2 * k) ** 2) * up)                     # tiles
    d = np.abs(np.abs(t.x) - np.abs(t.y)); t.paint(V1, t.soft(.030 - d) * up); gold(t, t.band(d, .036, .010) * up)                   # the four ridges
    e = t.soft(r - .565 + 0 * a); t.paint(V1, t.band(r, r.max() * .97, .03) * up); t.paint(V0, (~up) * 1.0)


# the roof: four sides, corners drawn out and up into horns
ring_, nr_ = 64, 9; b_ = np.linspace(0, 2 * pi, ring_, endpoint=False); cq = np.abs(sin(2 * b_ + pi / 2 * 0)); cq = np.abs(sin(2 * b_)) ** 5
sq_ = 1 / np.maximum(np.abs(cos(b_)), np.abs(sin(b_)))


def roof_pts(o):
    R = []
    for v in np.linspace(0, 1, nr_):
        r = .10 + .40 * v ** 1.1; ro = r * sq_ * (1 + .30 * cq * v ** 3)
        R.append(np.stack([(ro - o) * cos(b_), (ro - o) * sin(b_), .36 - .30 * v ** .62 + .24 * cq * v ** 4 - o], 1))
    return np.array(R)


g = sheet(roof_pts(0), roof_pts(.034), True, None, 180, 'bone'); g.p0 = g.v.copy()
m.add(g.move(0, .05, Z0 + H - .01).brush(roofp), 'cap')
m.add(turned([(0, -.02), (.12, -.02), (.13, .03), (.07, .07), (.085, .14), (.03, .24), (0, .36)], 18, 3, 'metal').move(0, .05, Z0 + H + .33).brush(lambda t: gold(t, 1 + 0 * t.x, relief=0)), 'cap')

def arm(t):
    v = t.z / t.z.max(); a = t.around()
    wash(t, v, [(0, N1), (.35, N0), (.62, INK)], INK, .5)
    for i in range(3):                                                       # smoke that has been drawn into an arm: three strokes
        t.paint((N3, P1, N3)[i], t.band(a, .07 * (i - 1) + .05 * np.sin(v * 9 + i), .014 * (1 - v)) * (v < .55) * .75)


k = np.linspace(0, 1, len(SL))
g = tube(SL[::3], np.interp(k[::3], [0, .22, .5, .75, 1], [.10, .150, .085, .098, .070]), 16, 2, sharp=180).use('cloth')
m.add(chain_w(m, g, slv[:2], np.interp(g.p0[:, 2] / g.p0[:, 2].max(), [0, .52, 1], [0, 1, 2])).brush(arm), mirror=True)
FD = unit(SL[-1] - SL[14])


def cuff(t):
    v = t.z / t.z.max(); wash(t, t.n[:, 2] + 0 * v, [(-1, INK), (0, N0), (1, N2)], INK)
    for q_ in (.05, .94):
        t.paint(V1, t.band(v * .36, q_ * .36, .036)); gold(t, t.band(v * .36, q_ * .36 + (.026 if q_ < .5 else -.026), .010))
    crest(t, 0, 0, .001, (t.x, t.y, 0 * t.x)); gold(t, t.band(np.abs(t.x), 0, .010) * (v > .1) * (v < .9))


W0 = SL[-1] - FD * .02
g = turned([(.098, 0), (.112, .015), (.098, .10), (.110, .20), (.165, .34), (.178, .36), (.160, .355), (.085, .20)], 18, 2, 'bone'); g.p0 = g.v.copy()
m.add(g.aim(W0, -FD, UP).brush(cuff), 'slv2.L', mirror=True)                  # a gauntlet that flares towards the elbow
m.add(claw(W0, unit(FD + A(-.15, 0, -.10)), A(-.25, 0, -1), 1.30, .34).use('bone').brush(claw_paint(W0, .31)), 'slv3.L', mirror=True)


def tailp(t):
    v = t.z / t.z.max()
    wash(t, v, [(0, N0), (.35, N1), (.7, N2), (.9, N3), (1, P1)], INK)
    a = np.arctan2(t.y, t.x)
    for i in range(3):                                                       # smoke that winds itself: three strokes round it
        f = ((a / (2 * pi) + v * 1.1 + i / 3) % 1 - .5) * .9
        t.paint((P1, N3, P1)[i], t.soft((.055 - .05 * v) * (1, .6, .5)[i] - np.abs(f) * .42) * (v > .06) * .75)


for i, P in enumerate(TL[:1]):
    k = np.linspace(0, 1, len(P)); f = 1.30
    P = P * [1.5, 1.15, 1] - np.outer(np.linspace(1, 0, len(P)) ** 2, [0, 0, .13]); g = tube(P[::3], np.interp(k[::3], [0, .2, .45, .75, 1], [.190, .185, .150, .085, .0]) + .0, 18, 3, sharp=180).use('cloth'); g.t = g.p0[:, 2] / g.p0[:, 2].max()
    m.add(chain_w(m, g, tl[i], np.interp(g.t, [0, .1, 1], [0, 0, 3])).brush(tailp))

# ---------------------------------------------------------------- fire of the dead, and mist
HIT = 33
WISP = []
for i, (x, z) in enumerate(((0, 1.35), (.75, 1.0), (-.75, 1.05))):
    n = fx_bone(m, f'fx_wisp{i}', (0, -.55, .95)); WISP.append((n, x, z))
    c = A(0, -.55, .95); s = (1.25, .85, .85)[i]
    q = np.linspace(0, 1, 13)
    for r, col, mat, al in ((.20, (V1, '#ff8a3a'), 'fx', .55), (.125, ('#ffb04a', '#ffe3a0'), 'glow:#ffb45a', 1)):
        g = tube(c + np.stack([.05 * sin(q * 6) * q, -r * 1.1 + q * r * 5.2, .05 * q * sin(q * 5 + 1)], 1) * s, list(s * r * np.sin(pi * np.clip(q * .82 + .10, 0, 1)) ** .8 * (1 - q) ** .7 * (q > 0)), 12, 1, sharp=180)
        g.col[:, :3] = ramp([(0, col[1]), (1, col[0])], smoothstep(g.v[:, 1], c[1] - .1, c[1] + .7 * s)); g.col[:, 3] = al
        m.add(g.use(mat), n, fx=True)
END = A(0, -6.0, 1.3)
fx_ring(m, 'fx_ring', END, A(0, .75, .55), .95, .20, ('#ffcf86', V1), .85)
fx_mist(m, 'fx_burst', END, .9, 7, 4, (V0, V1, '#ff9a4a'), .7, .5)
fx_drops(m, 'fx_drops', END, 11, 1.0, .055)
fx_mist(m, 'fx_fog', (0, 0, .12), 1.05, 7, 2, (N1, N2, N3), .6, .16)
fx_moon(m, 'fx_moon', A(0, -.95, 1.15), A(0, -1, .25), .72, .80)

# ---------------------------------------------------------------- moves
SOFT = [dict(bones=c, w=.40, gain=1.0, amp=5, phase=i * 1.3, most=50) for i, c in enumerate(tl)] + [dict(bones=['slv3' + s], w=.4, gain=.4, amp=3, phase=p, most=20) for s, p in (('.L', 0), ('.R', .9))]
SOFT = [dict(d, bones=[b if '.' not in b else b.replace('1.L', '1.L') for b in d['bones']]) for d in SOFT]
m.stance({'core': dict(rot=(-9, 4, 8)), 'up': (-13, 0, -4), 'tail0_1': (10, 0, 0), 'slv1.L': (-10, -6, 16), 'slv1.R': (0, 6, -20), 'slv2.L': (-34, 0, 6), 'slv2.R': (4, 0, -4)})
arms = lambda x=0, y=0, z=0, b=0: (lambda y: {**{k: v['rot'] for k, v in both('slv1', x, y, z).items()}, **{k: v['rot'] for k, v in both('slv2', x * .6 + b, y * .5, z * .5).items()}})(y * (.8 if y < 0 else 1.0))
m.move('idle', 90, merge({0: {}, 45: {'core': dict(loc=(0, 0, .055), rot=(2, 0, 0)), 'up': (-4, 0, 0), **arms(0, -5, -4)}, 90: {}}, {f: {'lid': k} for f, k in ((60, dict(loc=(0, 0, 0))), (64, dict(loc=(0, -.004, -.022))), (69, dict(loc=(0, 0, 0))))}), soft=SOFT, loop=True, step=3)
K = {0: {}, 10: {'core': dict(loc=(0, .22, -.10), rot=(12, 0, -8), scale=(1.05, .90, 1.05)), 'up': (5, 0, 0), 'lid': dict(loc=(0, -.004, -.020)), **arms(20, -20, 40)},
     24: {'core': dict(loc=(0, .42, .10), rot=(-22, 0, 6), scale=(.97, 1.06, .97)), 'up': (2, 0, 0), 'lid': dict(loc=(0, -.004, -.020)), **arms(-10, -55, 35)},
     28: {'core': dict(loc=(0, -.35, .02), rot=(16, 0, 0), scale=(1, 1, 1)), 'up': (-34, 0, 0), 'lid': dict(loc=(0, 0, .015)), **arms(20, -62, -40)},
     38: {'core': dict(loc=(0, -.40, .02), rot=(13, 0, 0)), 'up': (-30, 0, 0), 'lid': dict(loc=(0, 0, .015)), **arms(14, -50, -34)},
     50: {'core': dict(loc=(0, -.1, -.03), rot=(4, 0, 0)), 'up': (3, 0, 0), 'lid': dict(loc=(0, -.004, -.020))}, 66: {}}
for i, (n, x, z) in enumerate(WISP):
    d = 2 * i
    show(K, n, (26 + d, .2, (0, 0, 0)), (28 + d, 1.0, (x * .5, -1.3, (z - .95) * .5 + .1)), (HIT + d, 1.1, (x * .25, -5.1, z - 1.05 + .15)), (HIT + 2 + d, 0, (0, -5.4, .3)))
show(K, 'fx_burst', (HIT - 1, .2), (HIT + 4, 1.0), (HIT + 12, 1.15), (HIT + 17, 0, (0, 0, .15), (0, 0, 60)))
show(K, 'fx_ring', (HIT, .2), (HIT + 6, 1.1), (HIT + 10, 1.25), (HIT + 13, 0))
show(K, 'fx_drops', (HIT, .2), (HIT + 6, 1.0), (HIT + 12, 1.1, (0, 0, -.2)), (HIT + 15, 0, (0, 0, -.4)))
m.move('attack', 66, K, soft=SOFT, hit=HIT)
# It folds flat like a real lantern, behind a pale moon, and swings open again.
FL = {'core': dict(loc=(0, .10, .02), rot=(-8, 0, 0), scale=(1.10, .62, 1.10)), 'up': (6, 0, 0), 'lid': dict(loc=(0, -.006, -.035)), **arms(35, -30, -75, 0)}
FL2 = merge(dict([(0, FL)]))[0]; FL2['core'] = dict(loc=(0, .26, .04), rot=(-14, 0, 0), scale=(1.14, .56, 1.14))
K = {0: {}, 5: {'core': dict(loc=(0, 0, .10), scale=(.97, 1.06, .97)), 'up': (-12, 0, 0)}, 12: FL, 24: FL, 28: FL2, 36: FL, 44: FL, 52: {'core': dict(loc=(0, -.05, .06), scale=(.96, 1.08, .96)), 'up': (-20, 0, 0), 'lid': dict(loc=(0, 0, .010))}, 66: {}}
show(K, 'fx_moon', (8, .3, (0, .3, 0)), (14, 1.0, (0, 0, 0)), (27, .96), (31, 1.08), (37, 1.0), (45, 1.0), (52, 0, (0, .1, 0)))
show(K, 'fx_fog', (6, .3), (14, 1.0, (0, 0, 0), (0, 0, 40)), (44, 1.08, (0, 0, 0), (0, 0, 130)), (54, 0, (0, 0, 0), (0, 0, 170)))
m.move('defend', 66, K, soft=SOFT, guard=(12, 45))
S0 = {'core': dict(loc=(0, 0, -.50), rot=(0, 0, -70), scale=(1.05, .22, 1.05)), 'up': (6, 0, 0), 'lid': dict(loc=(0, -.006, -.035)), **arms(0, 40, 0)}
S1 = dict(S0); S1['core'] = dict(loc=(0, 0, -.46), rot=(0, 0, -60), scale=(1.05, .26, 1.05))
K = {0: S0, 16: S1, 28: {'core': dict(loc=(0, 0, .42), rot=(-6, 0, 30), scale=(.93, 1.16, .93)), 'up': (4, 0, 0), 'lid': dict(loc=(0, -.006, -.035)), **arms(0, -45, 0)},
     36: {'core': dict(loc=(0, -.05, .10), rot=(6, 0, 0), scale=(1.03, .96, 1.03)), 'up': (-30, 0, 0), 'lid': dict(loc=(0, 0, .015)), **arms(10, -60, -25)},
     44: {'core': dict(loc=(0, -.03, .12), rot=(3, 0, 0)), 'up': (-26, 0, 0), 'lid': dict(loc=(0, 0, .010)), **arms(8, -50, -20)}, 62: {}}
show(K, 'fx_fog', (2, .3), (14, 1.0, (0, 0, 0), (0, 0, 50)), (28, 1.15, (0, 0, 0), (0, 0, 120)), (42, 0, (0, 0, .1), (0, 0, 200)))
m.move('summon', 62, K, soft=SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=26, pitch=-3, zoom=1.1), ao_tint='#2a2850', soft=1)
