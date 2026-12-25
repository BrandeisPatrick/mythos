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
EY = A(0, -.405, 1.30)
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
    t.shade(.5, smoothstep(rib, .020, 0), INK).light(.10, smoothstep(np.abs(rib - .045), .02, 0) * out, N3)
    drift(t, u, z, .62, .115, 3, mask=out * t.soft(z - 1.12) * smoothstep(np.abs(a), .75, 1.0) * smoothstep(np.abs(a), 2.45, 2.35), share=.9, fill=P1)
    surf(t, u, z, .80 + .13 * smoothstep(np.abs(a), 1.3, 2.2), .105, .46, 1, mask=out, step=.045, lines=4)
    mouth = np.maximum(zL(a) - z, z - zU(a)) * lens(a) + (1 - lens(a)) * .5   # the fire shines through the paper round the mouth
    g = smoothstep(np.where(z > ZM, z - zU(a), zL(a) - z), .11, .0) * (np.abs(a) < AM * .97) * out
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
    a = np.linspace(-pi, pi, 84, endpoint=False); a = a - .25 * sin(a) * 0
    q = np.linspace(0, 1, n)[:, None]
    z = zlo(a) * (1 - q) + zhi(a) * q
    P = lambda o: np.stack([(R_(z) - o) * sin(a), -(R_(z) - o) * cos(a), z], -1)
    g = sheet(P(0), P(.014), True)
    aa, zz = np.abs(np.arctan2(g.v[:, 0], -g.v[:, 1])), g.v[:, 2]
    e = .5 * smoothstep(aa, .6, AM); d = np.abs(zz - (ZM + .035 * np.minimum(aa / AM, 1.5) ** 2))
    w = (1 - e * smoothstep(d, .34, .04)) if top else e * smoothstep(d, .30, .04)
    g.w = ('map', {'up': w, 'core': 1 - w}, 0)
    return g.brush(skin)


m.add(half(lambda a: 0 * a + Z0, zL, False, 22))
m.add(half(zU, lambda a: 0 * a + Z0 + H, True, 30))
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
lid = ball((.143, .122, .143), 26, 14)                                       # the upper lid: half a shell that turns over the eye
keep = {i for i, v in enumerate(lid.v) if v[2] > -.004}
lid = Geo(lid.v, [f for f in lid.f if all(i in keep for i in f)], lid.col, 'cloth', 180).solidify(.010)
lid.p0 = lid.v.copy()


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


for i, P in enumerate(TL):
    k = np.linspace(0, 1, len(P)); f = (1, .78, .74)[i]
    g = sweep(P, A(0, -.6, 1) if i == 0 else A((0, .5, -.5)[i], -.7, .5), f * .185 * np.interp(k, [0, .25, .6, .9, 1], [.55, 1, .80, .30, .02]), f * .065 * np.interp(k, [0, .3, 1], [1, 1, .1]), .2, 14).use('cloth')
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
SOFT = [dict(bones=c, w=.40, gain=1.0, amp=5, phase=i * 1.3, most=50) for i, c in enumerate(tl)] + [dict(bones=[b + s for b in ('slv1', 'slv2', 'slv3')], w=.42, gain=.9, amp=3.5, phase=p, most=45) for s, p in (('.L', 0), ('.R', .9))] + [
    dict(bones=tong, w=.5, gain=.8, amp=4, phase=.4, most=40)]
SOFT = [dict(d, bones=[b if '.' not in b else b.replace('1.L', '1.L') for b in d['bones']]) for d in SOFT]
m.stance({'core': dict(rot=(0, 0, 0)), 'up': (-5, 0, 0)})
arms = lambda x=0, y=0, z=0, b=0: {**{k: v['rot'] for k, v in both('slv1', x, y, z).items()}, **{k: v['rot'] for k, v in both('slv2', x * .6 + b, y * .5, z * .5).items()}}
m.move('idle', 90, merge({0: {}, 45: {'core': dict(loc=(0, 0, .055), rot=(2, 0, 0)), 'up': (-4, 0, 0), **arms(0, -5, -4)}, 90: {}}, {f: {'lid': k} for f, k in ((60, (0, 0, 0)), (64, (40, 0, 0)), (69, (0, 0, 0)))}), soft=SOFT, loop=True, step=3)
K = {0: {}, 10: {'core': dict(loc=(0, .22, -.10), rot=(12, 0, -8), scale=(1.05, .90, 1.05)), 'up': (5, 0, 0), 'lid': (30, 0, 0), **arms(20, -20, 40)},
     24: {'core': dict(loc=(0, .42, .10), rot=(-22, 0, 6), scale=(.97, 1.06, .97)), 'up': (2, 0, 0), 'lid': (30, 0, 0), **arms(-10, -55, 35), 'tong1': (-40, 0, 0), 'tong2': (-60, 0, 0)},
     28: {'core': dict(loc=(0, -.35, .02), rot=(16, 0, 0), scale=(1, 1, 1)), 'up': (-34, 0, 0), 'lid': (-14, 0, 0), **arms(20, -62, -40), 'tong1': (28, 0, 0), 'tong2': (40, 0, 0)},
     38: {'core': dict(loc=(0, -.40, .02), rot=(13, 0, 0)), 'up': (-30, 0, 0), 'lid': (-14, 0, 0), **arms(14, -50, -34), 'tong1': (20, 0, 0), 'tong2': (24, 0, 0)},
     50: {'core': dict(loc=(0, -.1, -.03), rot=(4, 0, 0)), 'up': (3, 0, 0), 'lid': (30, 0, 0)}, 66: {}}
for i, (n, x, z) in enumerate(WISP):
    d = 2 * i
    show(K, n, (26 + d, .2, (0, 0, 0)), (28 + d, 1.0, (x * .5, -1.3, (z - .95) * .5 + .1)), (HIT + d, 1.1, (x * .25, -5.1, z - 1.05 + .15)), (HIT + 2 + d, 0, (0, -5.4, .3)))
show(K, 'fx_burst', (HIT - 1, .2), (HIT + 4, 1.0), (HIT + 12, 1.15), (HIT + 17, 0, (0, 0, .15), (0, 0, 60)))
show(K, 'fx_ring', (HIT, .2), (HIT + 6, 1.1), (HIT + 10, 1.25), (HIT + 13, 0))
show(K, 'fx_drops', (HIT, .2), (HIT + 6, 1.0), (HIT + 12, 1.1, (0, 0, -.2)), (HIT + 15, 0, (0, 0, -.4)))
m.move('attack', 66, K, soft=SOFT, hit=HIT)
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
    m.finish(card=dict(clip='attack', frame=37, yaw=28, pitch=2, zoom=1.12), ao_tint='#2a2850', soft=1)
