"""Saguardian, Sentry of the Dry Wall: a cactus and nothing else. One colossal ribbed globe like a morning star (Echinocactus grusonii, the golden barrel), a long amber
thorn on every knot of its ribs, on the crown one flower that glows. It rolls, it leaps, it fires its thorns."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('saguardian', 'Saguardian, Sentry of the Dry Wall', deck='Garden', role='small', attribute='EARTH', type='Plant', level=3, atk=1400, defense=2000, accent='#ffae2a',
            range='melee', reach=3.4, lore='The wall fell a hundred years ago and nobody told it. It drinks once a year, flowers for one night, and has never let anything through.')
N, R, H, ZC = 16, .80, .74, .80                                                # ribs, half width, half height, height of the middle
C0_ = A_(0, 0, ZC)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('ball', C0_, C0_ + UP * .4, 'root')                                     # turns about its middle: that is how it rolls
A = Actor(m, arms=(), legs=())
G = ('#04140f', '#0a2c20', '#16503a', '#3f8a58')


def rad(a, u):
    """Radius of the globe: ribs with a round back and a deep furrow. u: height -1..1."""
    k = np.abs(((a * N / (2 * pi)) + .5) % 1 - .5) * 2                          # 0 on the back of a rib, 1 in the furrow
    dep = .24 * np.sqrt(np.maximum(1 - u * u, 0)) ** .7
    return 1 - dep * smoothstep(k, .10, 1.) ** 1.25


NA, NU = N * 7, 34
th = np.linspace(.10, pi - .12, NU)
rings = []
for q in th:
    a = np.linspace(0, 2 * pi, NA, endpoint=False)
    s_ = np.sin(q) ** .86
    r = rad(a, np.cos(q)) * s_ * R
    top = -.13 * np.exp(-(q / .34) ** 2)                                        # the crown lies in a hollow
    rings.append(np.stack([r * np.sin(a), -r * np.cos(a), np.full(NA, ZC + H * np.cos(q) + top)], 1))
rings = [np.array([[0, 0, rings[0][0, 2] - .01]])] + rings + [np.array([[0, 0, ZC - H - .0]])]
from forge import _stitch
globe = _stitch(rings, False, 180)
if ((globe.normals() * (globe.v - C0_)).sum(1)).mean() < 0:
    globe.f = [q[::-1] for q in globe.f]
ROWS = [(.40, 0), (.78, 1), (1.14, 0), (1.50, 1), (1.88, 0)]         # polar angle of the knots, on every second rib in turn


def skin(t):
    p = np.stack([t.wx, t.wy, t.wz], 1) - C0_
    a = np.arctan2(p[:, 0], -p[:, 1]); q = np.arccos(np.clip(p[:, 2] / H, -1, 1))
    k = np.abs(((a * N / (2 * pi)) + .5) % 1 - .5) * 2
    s_ = np.sin(q)
    t.paint(t.ramp(-np.cos(q) * -.5 + .5, [(0, G[1]), (.55, G[2]), (1, G[3])]))
    t.shade(.92, smoothstep(k, .30, .92), G[0]).light(.34, smoothstep(-k, -.26, -.02) * smoothstep(s_, .2, .5), '#c9e89a')
    n = t.noise(.10, 6, 2)
    t.shade(.22, smoothstep(n, .1, .7), G[0])
    b = np.abs((q / .075 + .35 * k) % 1 - .5)                                   # fine growth lines across the ribs
    t.shade(.20, smoothstep(b, .36, .5) * (1 - smoothstep(k, .5, .9)), G[0])
    i = np.round(a * N / (2 * pi)).astype(int) % N
    dx = (((a * N / (2 * pi)) + .5) % 1 - .5) * 2 * pi / N * R * s_
    for q0, odd in ROWS:                                                        # the knots: woolly gold cushions, a star of short thorns painted round each
        d = np.hypot(dx, (q - q0) * (R + H) / 2); on = (i % 2 == odd)
        w = np.arctan2(dx, q - q0)
        star = smoothstep(np.cos(w * 7), .55, .85) * smoothstep(-d, -.115, -.05)
        t.shade(.55, np.exp(-(d / .085) ** 2) * on, G[0]).paint('#e8b850', star * on * .95).paint('#fff0b8', t.soft(.034 - d, .006) * on).raise_(.014, t.soft(.036 - d, .02) * on)
    t.paint(t.ramp(q, [(.10, '#fff0b8'), (.30, '#c98a2a')]), smoothstep(-q, -.34, -.22) * .95)       # wool on the crown
    t.shade(.6, smoothstep(q, 2.35, 3.0), '#1a120a').shade(.6, smoothstep(t.hollow, .3, .95), G[0])


m.add(globe.paint('#ffffff').use('cloth').surface('smooth').brush(skin), 'ball')

# ---- the long thorns, amber with a dark root, bent a little upwards; two ribs' worth on one piece
AMBER = lambda b: bladeart(b, ('#3a1206', '#b8560c', '#ffae2a', '#ffe9a8'), None)
Q = []
for q0, odd in ROWS:
    for i in range(odd, N, 2):
        a = 2 * pi * i / N
        s_ = math.sin(q0) ** .86
        n_ = unit(A_(math.sin(a) * math.sin(q0) / R, -math.cos(a) * math.sin(q0) / R, math.cos(q0) / H))
        p = C0_ + A_(math.sin(a) * s_ * R, -math.cos(a) * s_ * R, H * math.cos(q0))
        L = (.62 if q0 > .5 else .40) * (.80 + .25 * math.sin(q0)) * (1 if (i + int(q0 * 10)) % 3 else .82)
        if q0 > 2:
            L *= .30
        b = m.bone(f'th{len(Q)}', p - n_ * .05, p + n_ * .2, 'ball')
        A.hinge[b] = (tuple(unit(np.cross(n_, UP) + 1e-4)), 0, 'none', 0)
        bend_ = UP * .10 * L * (q0 < 2)
        g = tube([p - n_ * .05, p + n_ * L * .35, p + n_ * L * .7 + bend_ * .5, p + n_ * L + bend_ * 1.6], [.052, .040, .024, .002], 7, 4, sharp=180)
        z = np.clip(((g.v - p) @ n_) / L, 0, 1)
        g.col[:, :3] = mix('#6a2408', '#ffb52e', smoothstep(z, .02, .34)) * (1 - smoothstep(z, .55, 1.)[:, None]) + rgb('#ffefb0') * smoothstep(z, .55, 1.)[:, None]
        Q.append((b, p, n_, L, g))
for b, p, n_, L, g in Q:
    m.add(g.use('bone').surface('smooth'), b)

# ---- the flower: deep crimson outside, gold inside, a heart of light
FC = A_(0, 0, ZC + H + .02)
m.bone('flower', FC, FC + UP * .2, 'ball')
for ring_, (n_, L, W, tl, cols) in enumerate(((9, .66, .27, .62, ('#4a0618', '#a81432', '#f0563a')), (8, .46, .19, 1.5, ('#7a1a0a', '#f08a1e', '#ffe07a')))):
    for i in range(n_):
        a = 2 * pi * (i + .5 * ring_) / n_
        d = A_(sin(a), -cos(a), 0); w_ = unit(d + UP * tl); nn = unit(UP - w_ * w_[2])
        o = FC + d * .07
        P = [o, o + w_ * L * .5, o + w_ * L * .97 - nn * .04]
        b = m.bone(f'fl{ring_}_{i}', o, P[1], 'flower')
        A.hinge[b] = (tuple(np.cross(d, UP)), (-38, -20)[ring_], 'petal', 8)
        m.add(strip(P, nn, W, 'lotus', cup=3.2, thick=.014, n=8, k=5).use('cloth').brush(petalart(L, W, cols, lines=5)), b)
hb = ball((.10, .10, .085), 16, 10).move(*(FC + UP * .09)); hb.col[:, :3] = mix('#ffd45a', '#e07a10', smoothstep(FC[2] + .19 - hb.v[:, 2], 0, .14))
m.add(hb.use('glow:#ffc23a'), 'flower')

# ---- effects
HITP = A_(0, -3.0, 0)
fxbone(m, 'fx_ring', HITP + UP * .04); m.add(fxring(1.25, .24, '#fff3c4', '#ffb52a', .85).move(*(HITP + UP * .04)), 'fx_ring')
fxbone(m, 'fx_guard', (0, 0, .04)); m.add(fxring(1.55, .18, '#fff3c4', '#ffb52a', .7).move(0, 0, .04), 'fx_guard')
SHOT = []
for i in range(10):
    a = 2 * pi * (i + .5) / 10
    d = unit(A_(sin(a), -cos(a), .55))
    b = fxbone(m, f'fx_shot{i}', HITP + UP * .7)
    g = tube([HITP + UP * .7 + d * q for q in (0, .2, .42, .62)], [.012, .045, .03, .002], 7, 3, sharp=180)
    m.add(g.paint('#ffb52e').use('glow:#ffb52e'), b); SHOT.append((b, d))
PET = petals_fx(m, 'pet', (0, 0, 1.6), 8, .20, .10, petalart(.20, .10, ('#a81432', '#f0563a', '#ffb07a'), lines=4), 'petal')

# ---- moves: it weighs a ton; it breathes, it rolls, it leaps
for b, *_ in Q:
    A.hinge.pop(b)
thorns = lambda k: {f'*{b}': (k, k, k) for b, *_ in Q}
A.ready = {'ball': (-9, 7, 14), '@ball': (0, 0, 0), '*ball': (1, 1, 1), '%petal': (0, 0, 0), 'flower': (0, 0, 0), '*flower': (1, 1, 1)} | thorns(1.)
A.play('idle', 96, {24: {'*ball': (1.015, 1.015, .985), 'ball': (-8, 8, 15)}, 48: {'*ball': (.985, .985, 1.02), 'ball': (-10, 5, 12), '%petal': (.10, 0, 0)}, 72: {'*ball': (1.012, 1.012, .99), 'ball': (-9, 6, 15)}}, loop=True, step=4)
HIT = 27
K = {}
show(K, 'fx_ring', (HIT - 1, .2), (HIT + 7, 1.0), (HIT + 15, 1.3), (HIT + 20, .02))
for i, (b, d) in enumerate(SHOT):
    show(K, b, (HIT, .3), (HIT + 4, 1.0, tuple(d * .7)), (HIT + 14, 1.0, tuple(d * 1.9 - UP * .3)), (HIT + 20, .1, tuple(d * 2.3 - UP * .8)))
zz = lambda y, z, a, sq=1.: {'@ball': (0, y, z), 'ball': (a, 0, 0), '*ball': (2 - sq if sq < 1 else 1 / sq ** .5, 2 - sq if sq < 1 else 1 / sq ** .5, sq)}
A.play('attack', 74, {8: zz(.45, -.05, 25, .92) | {'%petal': (1, 0, 0)}, 15: zz(-.8, .95, -110, 1.04) | {'%petal': (1, 0, 0)}, 21: zz(-2.0, 1.25, -245, 1.04) | {'%petal': (1, 0, 0)}, HIT: zz(-2.75, -.08, -352, .84) | thorns(1.25) | {'%petal': (.4, 0, 0)}, 33: zz(-2.75, .10, -362, 1.05) | thorns(1.1), 39: zz(-2.70, 0, -360, 1.),
                      46: zz(-2.3, .55, -330), 54: zz(-1.2, .72, -170), 63: zz(-.1, -.03, 0, .95), 74: {}}, hit=HIT, fxkeys=K)
K = {}
show(K, 'fx_guard', (8, .4), (17, 1.0), (30, .94), (46, 1.0), (54, .02))
g_ = {'ball': (0, 0, 60), '@ball': (0, 0, -.06), '*ball': (1.07, 1.07, .92), '%petal': (1.05, 0, 0), '*flower': (.85, .85, .7)} | thorns(1.42)
A.play('defend', 64, {12: g_, 20: g_ | {'@ball': (0, .10, -.06), 'ball': (6, 0, 66)}, 46: g_ | {'ball': (0, 0, 96)}, 64: {}}, guard=(12, 47), fxkeys=K)
K = {}
show(K, 'fx_guard', (21, .3), (30, 1.0), (40, 1.25), (46, .02))
fly(K, PET, 42, 64, far=1.0, fall=.8)
A.play('summon', 66, {0: {'*root': .45, '@ball': (0, 1.6, 2.6), 'ball': (300, 0, 0), '%petal': (1.1, 0, 0)} | thorns(.2), 12: {'*root': .9, '@ball': (0, .8, 1.5), 'ball': (150, 0, 0), '%petal': (1.1, 0, 0)} | thorns(.3), 21: {'*root': 1., '@ball': (0, 0, -.10), 'ball': (0, 0, 0), '*ball': (1.14, 1.14, .80), '%petal': (1.1, 0, 0)} | thorns(.3),
                      28: {'*root': 1., '@ball': (0, 0, .10), 'ball': (0, 0, 0), '*ball': (.96, .96, 1.06), '%petal': (1.1, 0, 0)} | thorns(.6), 35: {'*root': 1., '%petal': (1.05, 0, 0)} | thorns(1.35), 42: {'*root': 1., '%petal': (.6, 0, 0)}, 50: {'*root': 1., '%petal': (-.12, 0, 0), '*flower': (1.12, 1.12, 1.12)}, 66: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=20, pitch=26, zoom=1.12, fov=40), ao_tint='#04140f', ao=.5)
