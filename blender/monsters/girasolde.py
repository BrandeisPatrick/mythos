"""Girasolde, Cobra of the Long Day: a black cobra whose hood is the open sunflower. The coil lies on the ground, the neck stands up in one clean curve, and round it two
rings of golden blades flare when it means to strike. It spits the sun it has been watching."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('girasolde', 'Girasolde, Cobra of the Long Day', deck='Garden', role='medium', attribute='LIGHT', type='Plant', level=5, atk=2200, defense=1700, accent='#ffb030',
            range='ranged', reach=6.0, lore='It follows the sun all day, and in the evening it gives the light back.')
K_ = np.array([(1.55, 1.05, .10), (1.20, .10, .12), (.35, -.42, .15), (-.70, -.25, .17), (-1.10, .55, .18), (-.45, 1.20, .19), (.50, 1.05, .22), (.80, .42, .36), (.35, .10, .62), (-.12, .22, 1.05), (-.20, .40, 1.62), (-.08, .30, 2.22), (0, -.05, 2.66), (0, -.42, 2.78)])
R_ = [.02, .09, .135, .165, .185, .20, .205, .205, .20, .20, .20, .19, .165, .13]
S_, NX = A_(-.05, .34, 2.10), unit((0, -1, .10))
fr = D.Frame(A_(0, -.66, 2.86), .92, -16)
m.bone('root', (0, 0, 0), (0, 0, .2))
TL = m.bone('tail', K_[2], K_[0], 'root')
SPN = []
for i, k in enumerate((7, 8, 9, 10, 11, 12)):
    SPN.append(m.bone(f'sp{i}', K_[k], K_[k + 1], SPN[-1] if SPN else 'root'))
m.bone('head', K_[13], fr(0, .5, .1), SPN[-1]); m.bone('jaw', fr(0, -.16, -.08), fr(0, .5, -.12), 'head')
m.bone('hood', S_, S_ + NX * .3, SPN[4])
A = Actor(m, arms=(), legs=())
DK = ('#020403', '#0a1a12', '#1c3c26')

# ---- the body, one clean tube
g = tube(K_, R_, 24, 7, sharp=180)
P_ = spline(K_, 7); d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]); at = lambda k: d_[min(k * 7, len(d_) - 1)]
z_ = np.clip(g.p0[:, 2], 0, d_[-1]); w = {}
w['tail'] = 1 - smoothstep(z_, at(0), at(3)); left = 1 - w['tail']
stops = [at(k) for k in (7, 8, 9, 10, 11, 12, 13)]
prev = np.ones(len(z_))
names = ['root', *SPN]
for i, b in enumerate(names):
    a = prev; n_ = smoothstep(z_, stops[i] - .16, stops[i] + .16) if i < len(SPN) else 0 * z_
    w[b] = left * (a - n_ if i < len(SPN) else a); prev = n_
g.w = ('map', w, 0)


def skin(t):
    a = np.arctan2(t.y, t.x); r, rim, n, rib = leafscales(t, a * 12 / (2 * pi), t.z / .115)
    t.paint(t.ramp(t.n[:, 2], [(-1, DK[0]), (.2, DK[1]), (1, DK[2])])).shade(.7, rim, '#010202').light(.22, smoothstep(r, .55, .95), '#7aa860').raise_(.010, r)
    f = smoothstep(-t.n[:, 1], .30, .55) * smoothstep(t.wz, .75, 1.0); y = (t.z / .13) % 1
    t.paint(t.ramp(y, [(0, '#8a5a14'), (.2, '#e8c878'), (1, '#fff0c0')]), f).shade(.5, smoothstep(y, .9, 1) * f, '#3a2408').raise_(.012, y * f)
    y_ = np.abs((t.z / .58) % 1 - .5); e_ = np.arccos(np.clip(t.n[:, 2], -1, 1))      # along the back a row of golden petals, each with a seed: the flower goes on in the snake
    q_ = 1 - (y_ / .34) ** 1.6 - (e_ / .95) ** 1.6; on = (r_body(t) > .15) * (1 - f)
    t.paint('#7a3a08', smoothstep(q_, -.16, -.04) * on * .8).paint(t.ramp(q_, [(0, '#d88a14'), (.6, '#ffc638')]), smoothstep(q_, -.02, .08) * on).paint('#2a1406', smoothstep(q_, .80, .86) * on)
    t.shade(.6, smoothstep(t.hollow, .3, .95), '#010202')


r_body = lambda t: np.hypot(t.x, t.y)


g = matt(g).brush(skin)
m.add(g)

# ---- the hood: the flower, wide at the shoulders, narrow below; every blade on its hinge
X = A_(1, 0, 0); Y = np.cross(X, NX); Y = Y if Y[2] > 0 else -Y
dsc = lathe([(0, -.10), (.40, -.09), (.52, 0), (.46, .07), (.2, .08), (0, .08)], 44, 3, 180); dsc.v[:, 1] *= 1.45
m.add(matt(dsc.aim(S_, NX, tuple(Y))).brush(lambda t: (florets(.60)(t), t.paint(t.ramp(np.hypot(t.x, t.y), [(0, '#0a2016'), (.6, '#1c4a2c')]), smoothstep(t.n[:, 1], -.1, .3)).paint('#d88a14', smoothstep(np.abs(np.sin(np.arctan2(t.y, t.x) * 8.5)), .35, .6) * smoothstep(np.hypot(t.x, t.y), .16, .30) * smoothstep(t.n[:, 1], .1, .4)))), 'hood')
def SUNB(b):
    base = bladeart(b, ('#4a1204', '#c8580a', '#f0900f', '#ffb41e'), '#ffd46a', wide=.014, ribs=0)

    def fn(t):
        base(t); k = np.abs((t.x / np.interp(t.z, b[1], b[2]) * 2.5) % 1 - .5) * 2; t.shade(.38, smoothstep(k, .72, 1) * smoothstep(t.z / b[0], .05, .3) * smoothstep(-t.z / b[0], -.95, -.7), '#7a2404')      # long fine veins
        t.light(.38, smoothstep(t.n[:, 1], .0, .5), '#ffc83a')          # the back catches less light in the duel, so it is painted a little brighter
    return fn



for k, (n_, w_, tl, sh) in enumerate(((9, .345, .06, 84), (8, .27, .32, 70))):
    for i in range(n_):
        a = 2 * pi * (i + .5 * k) / n_; c = cos(a)
        L = (1.02 + .42 * math.exp(-((abs(math.sin(a)) - .92) / .32) ** 2) * (1 if c > -.35 else .5) - .42 * max(0, -c)) * (1 if not k else .70)
        d = around(a, X, Y); o = S_ + X * sin(a) * .40 + Y * c * .62 + NX * (.02 + .05 * k); u = unit(d + NX * tl)
        b = m.bone(f'ray{k}_{i}', o, o + u * .3, 'hood'); A.hinge[b] = (tuple(np.cross(d, NX)), sh, 'ray', 7)
        pt = blade([o + u * L * f_ + NX * .09 * f_ for f_ in (0, .30, .60, .82, .94, .985, 1)], w_, .032, up=tuple(NX), art=SUNB, prof=(.46, .82, 1., .92, .66, .36, .06), res=4, sides=10).use('cloth'); pt.sharp = 180; m.add(pt, b)      # one soft cushion, no hard ridge

# ---- the head of a cobra: broad, flat, two long fangs
SK = [(-.46, .06, (.14, .05), (.20, .00), (.17, -.08), (.10, -.12), -.13), (-.20, .150, (.20, .13), (.30, .02), (.26, -.10), (.15, -.13), -.12), (.06, .175, (.19, .155), (.285, .05), (.24, -.09), (.15, -.11), -.09),
      (.32, .150, (.145, .135), (.215, .05), (.20, -.07), (.13, -.08), -.06), (.56, .110, (.115, .10), (.165, .03), (.16, -.065), (.10, -.07), -.05), (.74, .06, (.08, .05), (.115, .00), (.11, -.07), (.07, -.075), -.065), (.80, .00, (.04, -.005), (.05, -.02), (.04, -.06), (.02, -.065), -.062)]
JW = [(-.30, -.05, (.13, -.06), (.19, -.10), (.15, -.16), (.08, -.18), -.185), (0, -.08, (.16, -.08), (.21, -.115), (.16, -.18), (.08, -.195), -.20), (.30, -.07, (.13, -.065), (.175, -.095), (.13, -.15), (.07, -.165), -.17), (.58, -.07, (.09, -.065), (.125, -.09), (.09, -.13), (.05, -.14), -.145), (.70, -.08, (.04, -.08), (.05, -.095), (.04, -.12), (.02, -.125), -.126)]


def face(t, x, f, z):
    q = np.interp(f, [-.4, .0, .4, .8], [.03, .09, .055, .01])
    t.paint('#e8a024', smoothstep(q - np.abs(x), -.01, .01) * smoothstep(t.n @ fr.z, .1, .4) * .95)


helmhead(m, fr, SK, JW, cols=('#020403', '#0a1a12', '#143222', '#2c5a38'), over=face, eye=(.235, .20, .085), eyel=.17, eyeh=.062, fall=20, tris=4200, throat=('#8a5a14', '#d8b868', '#fff0c0'), mouth='#5a0a18')
for q in (1, -1):
    thorn(m, fr(q * .10, .60, -.05), fr.dir(q * .05, .10, -1), .32, .026, 'head', bend=tuple(-fr.f * .10), cols=('#d8b868', '#fff0d0', '#ffffff'))

# ---- effects: the sun it spits, and the flower of light where it lands
MO = fr(0, .55, -.12)
AIM = A_(0, -6.1, .55)
SPIT = []
for i in range(7):
    b = fxbone(m, f'fx_spit{i}', MO); r = (.15, .11, .09, .10, .07, .08, .06)[i]
    m.add(alight(ball((r, r * 1.35, r), 14, 9).move(*MO), '#fff6d0', '#ffa01e', MO + A_(0, -.05, .03), r * 1.4), b); SPIT.append(b)
fxbone(m, 'fx_sun', S_ + NX * .3, NX); m.add(fxring(1.65, .18, '#fff0b0', '#ffb52a', .75).aim(S_ + NX * .3, NX, UP), 'fx_sun')
fxbone(m, 'fx_guard', (0, .2, .04)); m.add(fxring(1.75, .18, '#fff0b0', '#ffb52a', .7).move(0, .2, .04), 'fx_guard')
GOLD = petals_fx(m, 'gold', AIM, 10, .34, .15, petalart(.34, .15, ('#a8480a', '#ffb514', '#ffe982'), lines=5), 'ray')

SUNF = ('#fffbe0', '#ffd24a', '#ff9a1e')
TR = [comet(m, f'fx_tail{i}', MO, 1.25, .20, SUNF) for i in range(5)]
BLOOM = sunburst(m, 'fx_bloom', AIM + UP * .75, .95, SUNF)

# ---- moves: it sways; it rears; it strikes
sp = lambda *a: {f'sp{i}': v if isinstance(v, tuple) else (v, 0, 0) for i, v in enumerate(a)}
A.ready = sp(0, 0, 0, 0, 0, 0) | {'root': (0, 0, 38), '@root': (0, 0, 0), 'tail': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (44, 0, 0), 'hood': (5, 0, 0), '%ray': (0, 0, 0)}      # it stands turned to the diagonal: one seat of the board sees the round face, the other the round golden back
A.play('idle', 108, {27: sp((0, 2, 2), (0, 3, 2), (1, 2, 1), (1, -2, 0), (0, -3, 1), 0) | {'head': (-2, -2, 5), 'jaw': (30, 0, 0), '%ray': (.05, 0, 0), 'tail': (0, 0, 5)}, 54: sp((2, 0, 0), (2, 0, 0), (2, 0, 0), (-1, 0, 0), (-2, 0, 0), 0) | {'head': (-2, 0, 0), 'jaw': (18, 0, 0), '%ray': (-.05, 0, 0), 'tail': (0, 0, -3)},
                     81: sp((0, -2, -2), (0, -3, -2), (1, -2, -1), (1, 2, 0), (0, 3, -1), 0) | {'head': (-2, 2, -5), 'jaw': (34, 0, 0), '%ray': (.05, 0, 0), 'tail': (0, 0, 5)}}, loop=True, blink=(40, 92), step=4)
HIT = 36
rear = sp(-6, -10, -14, -12, 6, 10) | {'head': (10, 0, 0), 'hood': (0, 0, 0), 'root': (0, 0, 0), 'jaw': (10, 0, 0), '%ray': (-.24, 0, 0), 'tail': (0, 0, 14)}
strike = sp(10, 20, 24, 14, -10, -18) | {'root': (0, 0, 0), 'hood': (0, 0, 0), 'head': (-22, 0, 0), 'jaw': (58, 0, 0), '%ray': (-.34, 0, 0), 'tail': (0, 0, -10)}
K = {}
show(K, 'fx_sun', (8, .4, (0, .3, .1), (-12, 0, 0)), (18, 1.0, (0, .5, .1), (-20, 0, 0)), (23, .5, (0, .2, .1), (-8, 0, 0)), (26, .02))
S0 = A_(0, -.95, -.30)                                                       # where the mouth is when it strikes
for i, b in enumerate(SPIT[:5]):                                             # five seeds of sun, each with its tail, one after another
    f0 = 25 + i; to = AIM + UP * .75 + A_(.34 * math.sin(i * 2.4), 0, .26 * math.cos(i * 2.4)) - MO; size = 2.4 * .11 / (.15, .11, .09, .10, .07)[i]; n = 10
    way = [S0 + (to - S0) * (j / n) + UP * .55 * 4 * (j / n) * (1 - j / n) for j in range(n + 1)]
    show(K, b, (f0, .3 * size, tuple(way[0])), *[(f0 + j, size * min(1, .45 + .28 * j), tuple(way[j])) for j in range(1, n + 1)], (f0 + n + 2, .02, tuple(way[-1])))
    v = [unit(way[min(j + 1, n)] - way[max(j - 1, 0)]) for j in range(n + 1)]
    show(K, TR[i], (f0, .05, tuple(way[0])), *[(f0 + j, (1, min(1, .15 * j), 1) if j < n else (.7, .5, .7), tuple(way[j]), (-math.degrees(math.asin(v[j][2])), 0, math.degrees(math.atan2(v[j][0], -v[j][1])))) for j in range(1, n + 1)], (f0 + n + 2, .02, tuple(way[-1])))
show(K, BLOOM, (HIT - 1, .15, (0, 0, 0), (0, 0, 0)), (HIT + 2, .8, (0, 0, 0), (0, 0, 14)), (HIT + 5, 1.15, (0, 0, .05), (0, 0, 26)), (HIT + 10, 1.02, (0, 0, .08), (0, 0, 38)), (HIT + 15, .6, (0, 0, .1), (0, 0, 50)), (HIT + 18, .02, (0, 0, .1), (0, 0, 56)))
fly(K, GOLD, HIT + 1, HIT + 30, at=UP * .6, far=1.5, fall=1.1, size=1.7)
A.play('attack', 82, {14: rear, 20: rear | {'%ray': (-.30, 0, 0)}, 25: strike, 29: strike | sp(8, 17, 20, 11, -10, -16) | {'jaw': (50, 0, 0)}, 34: strike | {'jaw': (60, 0, 0)}, 40: strike | sp(7, 15, 18, 10, -8, -14) | {'jaw': (48, 0, 0)}, 47: sp(4, 8, 9, 5, -4, -8) | {'root': (0, 0, 10), 'jaw': (30, 0, 0), '%ray': (-.20, 0, 0), 'head': (-10, 0, 0)}, 66: sp(-2, -2, -2, -2, 0, 0) | {'jaw': (20, 0, 0)}}, hit=HIT, fxkeys=gone(K, 82))
g_ = sp(2, 8, 8, 2, -4, 2) | {'root': (0, 0, 20), 'head': (14, 0, 0), 'jaw': (0, 0, 0), 'hood': (6, 0, 0), '%ray': (.92, 0, 0), 'tail': (0, 0, 22)}
K = {}
show(K, 'fx_guard', (8, .4), (17, 1.0), (32, .94), (50, 1.0), (58, .02))
A.play('defend', 70, {13: g_, 22: g_ | {'sp0': (-1, 0, 0)}, 50: g_, 61: {'%ray': (-.10, 0, 0), 'jaw': (30, 0, 0)}}, guard=(13, 51), fxkeys=K)
K = {}
show(K, 'fx_guard', (0, .3), (14, 1.0), (28, .9), (40, 1.2), (47, .02))
fly(K, GOLD, 42, 72, at=S_ - AIM, far=1.5, fall=.9)
bud = sp(10, 18, 20, 10, 0, 4) | {'head': (14, 0, 0), 'jaw': (0, 0, 0), '%ray': (1.02, 0, 0), 'tail': (0, 0, 30)}
A.play('summon', 78, {0: bud | {'*root': .05, 'root': (0, 0, -200)}, 12: bud | {'*root': .60, 'root': (0, 0, -120)}, 28: bud | {'*root': 1., 'root': (0, 0, 0)}, 42: sp(0, -4, -6, -4, 4, 4) | {'*root': 1., '%ray': (.75, 0, 0), 'root': (0, 0, 12), 'jaw': (0, 0, 0), 'head': (8, 0, 0)},
                      50: rear | {'*root': 1., 'root': (0, 0, 24), 'jaw': (54, 0, 0), '%ray': (-.30, 0, 0)}, 60: rear | {'*root': 1., 'root': (0, 0, 32), 'jaw': (56, 0, 0), '%ray': (-.24, 0, 0)}, 78: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=62, pitch=-4, zoom=1.12, fov=36), ao_tint='#0a1210', ao=.5)
