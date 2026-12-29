"""Chochinra, Lantern Wraith: a big paper lantern split by a torn mouth, with a fire inside. One body, one eye, one tongue, two sleeves, a tail of mist;
the sea on its paper, the clouds and the moon on its back are all painted (decks/yokai.py)."""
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
TP = spline(np.array([(0, -.05, .86), (0, -.36, .90), (.01, -.56, .80), (.03, -.66, .58), (.02, -.72, .36), (-.02, -.88, .27)]), 6)
tong = m.chain('tong', [TP[i] for i in (3, 11, 17, 23, 30)], 'core')
SL = spline(np.array([(.24, .02, 1.57), (.47, .03, 1.52), (.68, .03, 1.24), (.77, -.02, .90), (.90, -.05, .58)]), 6)
slv = m.chain('slv', [SL[i] for i in (2, 9, 16, 24)], 'cap', '.L')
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
    d = np.hypot(u / .185, (z - EY[2]) / .165)                                # the socket: vermilion, with a stroke of ink for a brow
    t.paint(V1, t.soft((1 - d) * .16) * (z > ZM) * (np.abs(a) < 1)).paint(INK, t.band(d * .16, .165, .022) * (z > ZM) * (np.abs(a) < 1)).raise_(.010, t.band(d * .16, .16, .04, .012) * (np.abs(a) < 1))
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
m.add(glow.brush(lambda t: t.paint(t.ramp(np.hypot(t.wz - ZM, t.wx * .5), [(0, '#ffd98a'), (.12, '#ffa646'), (.26, '#e2482a'), (.42, V0)]))), 'core')
for z, r, b, c in ((Z0, .225, 'core', (N0, N1)), (Z0 + H, .235, 'cap', (N0, N1))):          # two rims of lacquer
    s = 1 if z > 1 else -1
    pr = [(r * .1, z + s * .085), (r * .74, z + s * .082), (r * .86, z + s * .058), (r * 1.13, z + s * .050), (r * 1.20, z + s * .020), (r * 1.13, z - s * .014), (r * .5, z - s * .014)]
    m.add(turned(pr, 44, 2).brush(lacquer(*c)), b)
h = np.linspace(0, pi, 15)
m.add(tube(np.stack([.155 * cos(h), 0 * h, Z0 + H + .07 + .16 * sin(h)], 1), .024, 12, 2, sharp=180).use('bone').brush(lambda t: wash(t, t.n[:, 2], [(-1, V0), (0, V1), (1, V2)])), 'cap')
m.add(eye(.125).move(*EY), 'eye')
lid = lid_shell((.143, .122, .143))


def lidp(t):
    wash(t, t.z, [(0, V0), (.15, V1)])
    t.paint(INK, t.soft(.020 - t.z))


m.add(lid.rot(-24, 0, 0).move(*(EY + A(0, .012, 0))).brush(lidp), 'lid')


def tongue(t):
    v = t.z / t.z.max()
    wash(t, v, [(0, V0), (.4, V1), (1, V2)], V0, .6)
    t.shade(.6, t.band(t.x, 0, .018, .02) * (t.y < .05) * (v < .93), V0).raise_(-.008, t.band(t.x, 0, .02, .02) * (v < .93))
    for i, s in enumerate((-1, 1)):
        t.light(.35, t.band(t.x, s * .058, .016, .012) * (t.y < .05), P1)


g = sweep(TP, FRONT * .5 + UP, .105 * np.interp(np.linspace(0, 1, len(TP)), [0, .5, .85, .97, 1], [.8, 1, .95, .55, .2]), .026, .30, 16).use('skin')
m.add(chain_w(m, g, tong, np.interp(g.t, [0, .1, 1], [0, 0, 4])).brush(tongue))


def sleeve(t):
    L = t.z.max(); v = t.z / L
    under = t.y > .05
    wash(t, v, [(0, N0), (.35, N1), (.75, N2), (1, '#5b58ae')], INK)
    brocade(t, t.x, t.z, .11, smoothstep(v, .1, .3) * (v < .60), N3, .30)
    fans(t, t.x, L - t.z, .070, t.soft(t.z - .66 * L) * ~under, P1, .85)
    for z, w, c in ((.655 * L, .022, V1), (.985 * L, .040, V1)):
        t.paint(c, t.band(t.z, z, w)).raise_(.005, t.band(t.z, z, w))
    t.paint(t.ramp(v, [(0, V0), (1, V1)]), under * 1.0)


k = np.linspace(0, 1, len(SL))
g = sweep(SL, A(.55, -.45, .7), .030 + .135 * smoothstep(k, .0, .85), .022 + .016 * k, -.30, 18).use('cloth')
g = chain_w(m, g, slv, np.interp(g.t, [0, .08, 1], [0, 0, 3]))
m.add(g.brush(sleeve), mirror=True)


def tailp(t):
    v = t.z / t.z.max()
    wash(t, v, [(0, N0), (.35, N1), (.7, N2), (.9, N3), (1, P1)], INK)
    for i, s in enumerate((-.35, .1, .5)):
        w = np.abs(t.x).max()
        t.paint((P1, N0, P1)[i], t.band(t.x, w * (s + .22 * np.sin(v * 7 + i * 2)), .020 * (1 - v)) * (v > .10) * .8)


for i, P in enumerate(TL[:1]):
    k = np.linspace(0, 1, len(P)); f = 1.30
    g = sweep(P, A(0, -.6, 1) if i == 0 else A((0, .5, -.5)[i], -.7, .5), f * .185 * np.interp(k, [0, .25, .6, .9, 1], [.55, 1, .80, .30, .02]), f * .065 * np.interp(k, [0, .3, 1], [1, 1, .1]), .2, 14).use('cloth')
    m.add(chain_w(m, g, tl[i], np.interp(g.t, [0, .1, 1], [0, 0, 3])).brush(tailp))

# ---------------------------------------------------------------- fire of the dead, and mist
def sheet_(P, w, a):
    """A ribbon of flame that stands upright and leans outwards; hot below, red at its upper edge."""
    U_ = np.stack([.35 * sin(a), -.35 * cos(a), 0 * a + .94], 1)
    k = (-1, -.45, .25, 1); n = len(P)
    V_ = np.vstack([P + U_ * (x * w)[:, None] for x in k])
    c = np.vstack([np.column_stack([np.tile(rgb(col), (n, 1)), al * np.minimum(1, 6 * np.minimum(np.linspace(0, 1, n), 1 - np.linspace(0, 1, n)))]) for col, al in (('#ffcf80', .0), ('#fff0b8', .95), ('#ff9a48', .85), ('#d8443a', .0))])
    return Geo(V_, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(3) for j in range(n - 1)], c, mat='fx', sharp=180)


HIT = 33
OUT_ = A(0, -.62, 1.08)                                                    # its mouth
END = A(0, -6.1, 1.2)


def tongue(P, r, cols, al, side=9):
    """One tongue of flame along points P: fat in front, torn to a thin end behind."""
    q = np.linspace(0, 1, len(P))
    g = tube(P, list(r * np.sin(pi * np.clip(q * .80 + .13, 0, 1)) ** .75 * (1 - q) ** .8 * (q > 0)), side, 1, sharp=180)
    g.col[:, :3] = ramp([(0, cols[0]), (.45, cols[1]), (1, cols[2])], np.repeat(q, side)[:len(g.v)] if len(g.v) == side * len(P) else np.clip((g.v[:, 1] - P[0][1]) / (P[-1][1] - P[0][1] + 1e-9), 0, 1))
    g.col[:, 3] = al
    return g.use('fx')


fx_bone(m, 'fx_ghost', OUT_, FRONT)                                        # ONE ghost flame, as large as the lantern: a round head with two dark eyes, and three tails
q = np.linspace(0, 1, 11)
for x, z, L_, r, k in ((0, .0, 1.75, .46, 0), (.20, .16, 1.45, .24, 1.6), (-.22, .10, 1.55, .24, 3.1)):
    P_ = OUT_ + np.stack([x * smoothstep(q, 0, .5) + .13 * q * sin(q * 6 + k), -.42 + L_ * q, z * smoothstep(q, 0, .5) + .13 * q * sin(q * 5 + k + 1)], 1)
    m.add(tongue(P_, r, ('#ffd487', '#ff9a48', '#e0483a'), .80), 'fx_ghost')
P_ = OUT_ + np.stack([0 * q, -.50 + 1.15 * q, .02 + .06 * q * sin(q * 6)], 1)
m.add(tongue(P_, .30, ('#fffbe2', '#fff0b8', '#ffc265'), .97), 'fx_ghost')
for e in (1, -1):
    m.add(tube([OUT_ + A(e * .13, -.02, .33), OUT_ + A(e * .17, -.14, .29), OUT_ + A(e * .15, -.27, .19)], [.015, .060, .015], 7, 3, sharp=180).paint('#3a1420').use('fx'), 'fx_ghost')
WRAP = []
for i in range(3):                                                        # and round him it winds upwards in three tongues
    n = fx_bone(m, f'fx_wrap{i}', END * [1, 1, 0]); WRAP.append(n)
    q = np.linspace(0, 1, 15); a_ = 2 * pi * i / 3 + q * 3.7
    P_ = END * [1, 1, 0] + np.stack([(.95 - .25 * q) * sin(a_), -(.95 - .25 * q) * cos(a_), .10 + 2.35 * q ** 1.1], 1)
    w_ = .30 * np.sin(pi * np.clip(q, .03, .985)) ** .7
    g = sheet_(P_, w_, a_)
    m.add(g, n)
fx_mist(m, 'fx_fog', (0, 0, .12), 1.05, 7, 2, (N1, N2, N3), .6, .16)
fx_moon(m, 'fx_moon', A(0, -.95, 1.15), A(0, -1, .25), .72, .80)

# ---------------------------------------------------------------- moves
SOFT = [dict(bones=c, w=.40, gain=1.0, amp=5, phase=i * 1.3, most=50) for i, c in enumerate(tl)] + [dict(bones=[b + s for b in ('slv1', 'slv2', 'slv3')], w=.42, gain=.9, amp=3.5, phase=p, most=45) for s, p in (('.L', 0), ('.R', .9))] + [
    dict(bones=tong, w=.5, gain=.8, amp=4, phase=.4, most=40)]
SOFT = [dict(d, bones=[b if '.' not in b else b.replace('1.L', '1.L') for b in d['bones']]) for d in SOFT]
m.stance({'core': dict(rot=(-17, 0, 0)), 'up': (-6, 0, 0), 'tail0_1': (17, 0, 0), **both('slv1', 0, -46, -14), **both('slv2', 0, -16, 0)})
arms = lambda x=0, y=0, z=0, b=0: (lambda y: {**{k: v['rot'] for k, v in both('slv1', x, y, z).items()}, **{k: v['rot'] for k, v in both('slv2', x * .6 + b, y * .5, z * .5).items()}})(y * (.35 if y < 0 else 1.5))
m.move('idle', 90, merge({0: {}, 45: {'core': dict(loc=(0, 0, .055), rot=(2, 0, 0)), 'up': (-4, 0, 0), **arms(0, -5, -4)}, 90: {}}, {f: {'lid': k} for f, k in ((60, (0, 0, 0)), (64, (40, 0, 0)), (69, (0, 0, 0)))}), soft=SOFT, loop=True, step=3)
# A bellows: it folds up over its breath, springs open and blows out one great ghost flame. That throws it back, and it swings on its handle until it hangs still.
TOP_ = Z0 + H + .12 - (ZM - .2)                                            # from its middle up to the handle
hang_ = lambda a, y=0., sc=(1, 1, 1): dict(rot=(a, 0, 0), loc=(0, y + TOP_ * math.sin(math.radians(a)), -TOP_ * (1 - math.cos(math.radians(a)))), scale=sc)
SHUTL = {'lid': (30, 0, 0), 'tong1': (-50, 0, 0), 'tong2': (-70, 0, 0)}
K = {0: {}, 6: {'core': dict(loc=(0, .06, .04), rot=(-4, 0, 0), scale=(.98, 1.05, .98)), 'up': (-10, 0, 0), 'lid': (0, 0, 0), **arms(0, -30, -10)},
     14: {'core': dict(loc=(0, .16, -.12), rot=(-6, 0, -5), scale=(1.17, .47, 1.17)), 'up': (6, 0, 0), **SHUTL, **arms(20, 5, 30)}, 19: {'core': dict(loc=(0, .20, -.12), rot=(-9, 0, 3), scale=(1.20, .43, 1.20)), 'up': (6, 0, 0), **SHUTL, **arms(20, 10, 34)},
     HIT - 8: {'core': dict(loc=(0, .24, -.13), rot=(-12, 0, 0), scale=(1.22, .40, 1.22)), 'up': (6, 0, 0), **SHUTL, **arms(22, 12, 36)},
     HIT - 5: {'core': dict(loc=(0, -.34, .08), rot=(16, 0, 0), scale=(.90, 1.30, .90)), 'up': (-38, 0, 0), 'lid': (-14, 0, 0), **arms(20, -60, -40), 'tong1': (26, 0, 0), 'tong2': (36, 0, 0)},
     HIT - 2: {'core': dict(loc=(0, -.12, .06), rot=(10, 0, 0), scale=(.95, 1.14, .95)), 'up': (-34, 0, 0), 'lid': (-14, 0, 0), **arms(20, -66, -46), 'tong1': (22, 0, 0), 'tong2': (30, 0, 0)},
     HIT + 2: {'core': hang_(-24, .42, (1.03, .95, 1.03)), 'up': (-16, 0, 0), 'lid': (-10, 0, 0), **arms(4, -40, -30), 'tong1': (10, 0, 0), 'tong2': (10, 0, 0)}, HIT + 9: {'core': hang_(17, .40), 'up': (-6, 0, 0), 'lid': (10, 0, 0), **arms(0, -18, 0), 'tong1': (0, 0, 0), 'tong2': (0, 0, 0)},
     HIT + 16: {'core': hang_(-11, .28), 'up': (-4, 0, 0), 'lid': (0, 0, 0)}, HIT + 23: {'core': hang_(6, .12), 'up': (0, 0, 0)}, 66: {}}
for f, k, y, z, r in ((HIT - 6, (.35, .30, .35), .10, 0, 0), (HIT - 5, (.80, .70, .80), -.45, .02, 0), (HIT - 4, (1.0, 1.0, 1.0), -1.35, .06, 20), (HIT - 2, (1.05, 1.05, 1.05), -3.25, .12, 60), (HIT, (1.05, .95, 1.05), -5.05, .10, 95), (HIT + 1, (.95, .60, .95), -5.45, .08, 110), (HIT + 2, .02, -5.5, .06, 120)):
    K.setdefault(f, {}).update(fx_ghost=dict(scale=k, loc=(0, y, z), rot=(0, 8 * math.sin(math.radians(r * 3)), 0)))
K.setdefault(HIT - 7, {})['fx_ghost'] = dict(scale=HIDDEN, loc=(0, .1, 0)); K.setdefault(HIT + 3, {})['fx_ghost'] = dict(scale=HIDDEN, loc=(0, -5.5, 0))
for i, n in enumerate(WRAP):
    show(K, n, (HIT, (1.1, 1.1, .12), (0, 0, 0), (0, 0, 0)), (HIT + 4, (1.05, 1.05, .85), (0, 0, 0), (0, 0, -60)), (HIT + 9, (.95, .95, 1.05), (0, 0, .05), (0, 0, -115)), (HIT + 14, (.65, .65, 1.15), (0, 0, .30), (0, 0, -150)), (HIT + 18, (.10, .10, .8), (0, 0, 1.2), (0, 0, -170)))
m.move('attack', 66, K, soft=SOFT, step=1, hit=HIT)
# It folds flat like a real lantern, behind a pale moon, and swings open again.
FL = {'core': dict(loc=(0, .10, .02), rot=(-8, 0, 0), scale=(1.10, .62, 1.10)), 'up': (6, 0, 0), 'lid': (38, 0, 0), **arms(35, -30, -75, 0), 'tong1': (-50, 0, 0), 'tong2': (-70, 0, 0)}
FL2 = merge(dict([(0, FL)]))[0]; FL2['core'] = dict(loc=(0, .26, .04), rot=(-14, 0, 0), scale=(1.14, .56, 1.14))
K = {0: {}, 5: {'core': dict(loc=(0, 0, .10), scale=(.97, 1.06, .97)), 'up': (-12, 0, 0)}, 12: FL, 24: FL, 28: FL2, 36: FL, 44: FL, 52: {'core': dict(loc=(0, -.05, .06), scale=(.96, 1.08, .96)), 'up': (-20, 0, 0), 'lid': (-10, 0, 0)}, 66: {}}
show(K, 'fx_moon', (8, .3, (0, .3, 0)), (14, 1.0, (0, 0, 0)), (27, .96), (31, 1.08), (37, 1.0), (45, 1.0), (52, 0, (0, .1, 0)))
show(K, 'fx_fog', (6, .3), (14, 1.0, (0, 0, 0), (0, 0, 40)), (44, 1.08, (0, 0, 0), (0, 0, 130)), (54, 0, (0, 0, 0), (0, 0, 170)))
m.move('defend', 66, K, soft=SOFT, guard=(12, 45))
S0 = {'core': dict(loc=(0, 0, -.50), rot=(0, 0, -70), scale=(1.05, .22, 1.05)), 'up': (6, 0, 0), 'lid': (38, 0, 0), **arms(0, 40, 0), 'tong1': (-70, 0, 0), 'tong2': (-80, 0, 0)}
S1 = dict(S0); S1['core'] = dict(loc=(0, 0, -.46), rot=(0, 0, -60), scale=(1.05, .26, 1.05))
K = {0: S0, 16: S1, 28: {'core': dict(loc=(0, 0, .42), rot=(-6, 0, 30), scale=(.93, 1.16, .93)), 'up': (4, 0, 0), 'lid': (38, 0, 0), **arms(0, -45, 0)},
     36: {'core': dict(loc=(0, -.05, .10), rot=(6, 0, 0), scale=(1.03, .96, 1.03)), 'up': (-30, 0, 0), 'lid': (-14, 0, 0), **arms(10, -60, -25), 'tong1': (20, 0, 0)},
     44: {'core': dict(loc=(0, -.03, .12), rot=(3, 0, 0)), 'up': (-26, 0, 0), 'lid': (-10, 0, 0), **arms(8, -50, -20)}, 62: {}}
show(K, 'fx_fog', (2, .3), (14, 1.0, (0, 0, 0), (0, 0, 50)), (28, 1.15, (0, 0, 0), (0, 0, 120)), (42, 0, (0, 0, .1), (0, 0, 200)))
m.move('summon', 62, K, soft=SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=3, zoom=1.0), ao_tint='#2a2850', soft=1)
