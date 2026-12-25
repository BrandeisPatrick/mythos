"""Nymphaedra, Lotus Warden: the lotus itself (Nelumbo nucifera). One huge pale flower, half open, a warm light in its heart, floating on its one great leaf. The leaf is its
shield, the petals are its blades. No figure, no face; it only opens and closes."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('nymphaedra', 'Nymphaedra, Lotus Warden', deck='Garden', role='small', attribute='WATER', type='Plant', level=3, atk=1000, defense=2100, accent='#8fe9ff',
            range='melee', reach=3.2, lore='The pond has had no owner since the monastery drowned, yet every evening one flower closes and every morning it is a little nearer to the gate. Those who come to pick it hear the water close behind them.')
VIO, VIO2 = '#2a1030', '#6a2f5c'
G0, G1, G2, G3 = '#04160f', '#0b3322', '#1b5a36', '#4a8a4c'
PALE2 = '#b9d49a'
m.bone('root', (0, 0, 0), (0, 0, .15))
ZP = .24                                                                       # it floats a hand above the floor
m.bone('pad', (0, 0, ZP), (0, 0, ZP + .3), 'root')
FC = A_(0, 0, ZP + .20)
m.bone('flower', FC, FC + UP * .4, 'root')
A = Actor(m, arms=(), legs=())


# ---- pads
def pad_outline(R, slit=.10):
    def f(a):
        b = pi - np.abs(a)                                                  # 0 in the slit, which lies behind the stalk
        w = smoothstep(b, slit * .35, slit * 2.2)
        return R * (.10 + .90 * w) * (1 + .015 * np.sin(np.abs(a) * 9))
    return f


def padart(R, n=19):
    """Upper side waxed green with pale forking veins and a bronze rim, under side violet with thick ribs."""
    def fn(t):
        r, a = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
        q = r / R
        up = t.soft(t.y, .05)
        t.paint(t.ramp(q, [(0, G3), (.12, G2), (.45, G1), (.80, '#2a7a32'), (1, '#4d8f38')]))
        u = a * n / (2 * pi)
        d1 = np.abs(((u + .5) % 1) - .5) * 2 * pi / n * r
        fork = smoothstep(q, .42, .92) * .25                                # every vein forks half way out
        d2 = np.abs(np.abs(((u + .5) % 1) - .5) - fork) * 2 * pi / n * r
        w = .010 * np.clip(1.25 - q, .25, 1) * (R / .5) ** .5
        v = np.maximum(t.soft(w - d1, .002) * (q < .45), t.soft(w * .8 - d2, .002) * (q >= .42))
        d = np.minimum(np.where(q < .45, d1, 9), np.where(q >= .42, d2, 9))
        t.shade(.38, np.exp(-(d / (.030 * R / .5)) ** 2) * up, G0).light(.14, smoothstep(d, .02, .06) * up * smoothstep(q, .1, .4), '#dff59a')
        t.paint(PALE2, v * up * .85).raise_(.004, v)
        t.paint(t.ramp(q, [(0, '#c86a94'), (.5, VIO2), (1, VIO)]), (1 - up))
        t.paint('#e59abb', (1 - up) * np.maximum(v, t.soft(w * 1.5 - d, .003))).raise_(.012, (1 - up) * t.soft(w * 1.6 - d, .008))
        t.paint('#8c4a5c', t.soft(q - .955, .012) * .9)
        s, k = t.spots(.13, .012, 8, on=(t.x, t.z, t.z * 0), vary=.8)
        drop = s * up * (q > .2) * (q < .9) * (k > .45)
        t.paint('#dffaff', drop * .75).raise_(.006, drop)                   # drops of water stand on the wax
    return fn


def pad(R, at, nrm, tip, bone, cup=.35, seg=64, thick=.03, wave=None):
    """A round pad about `at`; tip: the way its midrib points."""
    n, d = unit(nrm), unit(tip)
    o = pad_outline(R)
    ly = Lay([A_(*at), A_(*at) + d * R], n, cup=cup, wave=wave, W=R * 2)
    g = disc(o, ly, n, 7, seg, thick)
    m.add(g.brush(padart(R)), bone)
    return g


pad(1.42, (0, 0, ZP), UP, (0, -1, 0), 'pad', cup=.16, seg=84, thick=.07, wave=(.035, 1.1))

# ---- the flower: four rings of petals, ivory with a breath of rose, the inner ones still shut round the light
LOT = lambda t: (.34 + .66 * np.sin(pi / 2 * np.clip(t / .52, 0, 1)) ** 1.2) * np.maximum(1 - (np.maximum(t - .52, 0) / .48) ** 2.3, 0) ** .72


def lotusart(L, W, rose=0.):
    zz = np.linspace(0, 1, 80); ww = np.maximum(LOT(zz), .02) * W / 2

    def fn(t):
        q, ax = t.z / L, np.abs(t.x)
        inn = t.soft(t.y, .05)                                                 # the hollow side looks to the light
        w = np.interp(q, zz, ww); sl = np.interp(q, zz, np.gradient(ww, zz * L)); e = (w - ax) / np.sqrt(1 + sl ** 2)
        t.paint(t.ramp(q + .05 * (ax / W), [(0, '#8fae72'), (.10, '#efe6cc'), (.50, '#fbf3ea'), (.80, '#f3cfd6'), (1.02, '#c8608a')]))
        t.paint(t.ramp(q, [(0, '#ffc45a'), (.28, '#ffe6b0'), (.62, '#fff6ea'), (.9, '#f6d6dc'), (1.02, '#d27a9c')]), inn)     # lit from below by the heart
        u = t.x / (w + .03) * 5.5
        k = np.abs((u + .5) % 1 - .5)
        ln = (1 - smoothstep(k, .03, .11)) * smoothstep(-q, -.96, -.7)
        t.shade(.34, ln, '#b0708a').raise_(.006, smoothstep(k, 0, .3))
        t.shade(.20, smoothstep(ax / (w + .01), .55, 1.) * (1 - inn), '#9a6a90').shade(.35, (1 - inn) * smoothstep(-q, -.35, 0), '#6a7a5a')
        t.paint('#c04a7c', t.soft(.013 - e, .006) * smoothstep(q, .30, .6) * .85)
        t.shade(.55, smoothstep(t.hollow, .3, .95), '#6a3a5a')
    return fn


def petal(b, o, d, L, W, tl, curl, cup, th=.026, n=14, k=9):
    """tl: how far the petal stands up, 0 flat .. 90 upright."""
    a = math.radians(tl)
    w0 = unit(d * cos(a) + UP * sin(a))
    nn = unit(UP * cos(a) - d * sin(a))                                        # the hollow side
    P = [o, o + w0 * L * .34 - nn * L * .07, o + w0 * L * .70 - nn * L * .04, o + w0 * L + nn * L * curl]
    lay = Lay(P, nn, cup, None, 0, W)
    m.add(strip(lay, nn, W, LOT, thick=th, n=n, k=k).use('cloth').brush(lotusart(lay.L, W)), b)


for ring_, (n_, L, W, tl, r0, shut, curl, cup) in enumerate(((9, 1.22, .62, 17, .20, 66, .05, 1.15), (8, 1.20, .60, 39, .17, 44, .08, 1.35), (7, 1.02, .52, 57, .13, 27, .09, 1.7), (5, .62, .38, 66, .12, 18, .08, 2.3))):
    for i in range(n_):
        a = 2 * pi * (i + .5 * (ring_ % 2)) / n_ + .1 * ring_
        d = A_(sin(a), -cos(a), 0)
        o = FC + d * r0 + UP * (.02 + .035 * ring_)
        b = m.bone(f'pt{ring_}_{i}', o, o + d * .2, 'flower')
        A.hinge[b] = (tuple(np.cross(d, UP)), shut, f'r{ring_}', 7)
        petal(b, o, d, L * (1 + .04 * (i % 2)), W, tl, curl, cup)

m.add(tube([FC + A_(0, -.02, -.34), FC - UP * .16, FC + UP * .10], [.13, .16, .24], 16, 4).paint('#ffffff').use('cloth').surface('smooth').brush(lambda t: t.paint(t.ramp(t.wz, [(ZP - .1, VIO), (ZP + .1, G2), (ZP + .3, '#8fae72')])).shade(.4, smoothstep(np.abs(((np.arctan2(t.y, t.x) * 9 / pi) % 1) - .5), .3, .5), G0)), 'flower')

# ---- the heart: the seed pod with its rings of holes, gold stamens round it, and the light
HC = FC + UP * .34
pod = lathe([(0, -.16), (.09, -.14), (.15, .0), (.215, .13), (.21, .165), (.12, .175), (0, .175)], 28, 3, 180).move(*HC)


def podart(t):
    r = np.hypot(t.wx, t.wy); a = np.arctan2(t.wy, t.wx)
    t.paint(t.ramp(t.wz - HC[2], [(-.15, '#6a7a1e'), (.05, '#d8a82a'), (.17, '#ffe07a')]))
    for R_, k in ((.150, 9), (.075, 5)):
        c = np.abs((a * k / (2 * pi)) % 1 - .5) * 2 * pi / k * R_
        d = np.hypot(r - R_, c)
        t.paint('#8a4a0a', (1 - smoothstep(d, .016, .022)) * (t.n[:, 2] > .5))
    t.shade(.4, smoothstep(t.hollow, .3, .95), '#6a3a08')


m.add(pod.paint('#ffffff').use('cloth').surface('smooth').brush(podart), 'flower')
LC = HC + UP * .42
m.bone('light', LC, LC + UP * .1, 'flower')
g = ball(.15, 22, 14).move(*LC); g.col[:, :3] = mix('#fff6d0', '#ffb83a', smoothstep(np.linalg.norm(g.v - LC - A_(-.03, -.06, .04), axis=1), .02, .17))
m.add(g.use('glow:#ffc85a'), 'light')
S = None
for i in range(26):
    a = 2 * pi * i / 26; d = A_(sin(a), -cos(a), 0); h = .30 + .05 * (i % 3)
    q = tube([HC + d * .10 - UP * .10, HC + d * .24 + UP * h * .25, HC + d * .30 + UP * h * .85], [.008, .008, .020], 5, 3)
    q.col[:, :3] = mix('#c98a1e', '#ffe28a', smoothstep(q.v[:, 2], HC[2], HC[2] + .22)); S = q if S is None else S + q
m.add(S.use('bone').surface('smooth'), 'flower')

# ---- effects: rings of water, petals like blades, small pads that come up round it
HITP = A_(0, -3.1, 0)
fxbone(m, 'fx_ring', HITP + UP * .04); m.add(fxring(1.2, .20, '#f2fdff', '#8fe9ff', .8).move(*(HITP + UP * .04)), 'fx_ring')
fxbone(m, 'fx_w1', (0, 0, .03)); m.add(fxring(1.65, .13, '#f2fdff', '#8fe9ff', .7).move(0, 0, .03), 'fx_w1')
fxbone(m, 'fx_w2', (0, 0, .035)); m.add(fxring(2.0, .10, '#f2fdff', '#8fe9ff', .55).move(0, 0, .035), 'fx_w2')
BL = []
for i in range(9):                                                             # nine petals that cut through the air
    a = 2 * pi * i / 9; d = A_(sin(a), -.2, cos(a))
    b = fxbone(m, f'fx_blade{i}', FC + UP * .5, (0, -1, 0))
    c = FC + UP * .5
    g = strip([c + A_(0, .30, 0), c + A_(0, 0, .03), c - A_(0, .36, 0)], UP, .24, LOT, cup=2.2, thick=.016, n=8, k=5).use('cloth')
    m.add(g.brush(lotusart(.66, .24)), b); BL.append((b, unit(d) * [1, 1, .75]))
PADS = []
for i in range(5):
    a = 2 * pi * (i + .5) / 5
    p = A_(sin(a) * 1.95, -cos(a) * 1.95, .06)
    fxbone(m, f'fx_pad{i}', p); pad(.34, p, UP, (sin(a), -cos(a), 0), f'fx_pad{i}', cup=.6, seg=30, thick=.02); PADS.append(f'fx_pad{i}')
PET = petals_fx(m, 'pet', FC + UP * .9, 7, .24, .10, petalart(.24, .10, ('#efe6cc', '#fbf3ea', '#d27a9c'), lines=4), 'lotus')

# ---- moves: it floats and turns slowly; it opens to strike and closes to guard
op = lambda a, b=None, c=None, d=None: {'%r0': (a, 0, 0), '%r1': (a if b is None else b, 0, 0), '%r2': (a if c is None else c, 0, 0), '%r3': (a if d is None else d, 0, 0)}
A.ready = {'@root': (0, 0, 0), 'root': (0, 0, 0), 'pad': (0, 0, 0), '@pad': (0, 0, 0), 'flower': (20, 0, 0), '@flower': (0, .10, .16), '*light': (1, 1, 1), '@light': (0, 0, 0)} | op(0)
A.play('idle', 120, {30: {'@root': (0, 0, .035), 'flower': (19, 2, 5), 'pad': (1.2, 1.2, -3), '*light': (1.1, 1.1, 1.1)} | op(-.05, -.04), 60: {'@root': (0, 0, .0), 'flower': (21, 0, 9), 'pad': (0, 0, -5), '@light': (0, 0, .03)} | op(.06, .10, .10, .12), 90: {'@root': (0, 0, .035), 'flower': (19, -2, 5), 'pad': (-1.2, -1.2, -3), '*light': (1.1, 1.1, 1.1)} | op(-.05, -.04)}, loop=True, step=4)
HIT = 27
K = {}
for i, (b, d) in enumerate(BL):
    f0 = 20 + i % 3
    to = HITP + UP * .7 - (FC + UP * .5)
    show(K, b, (f0, .3, tuple(d * .30)), (f0 + 3, 1.0, tuple(d * .62 + to * .30), (0, 50 * i, 0)), (f0 + 7, 1.05, tuple(d * .30 + to), (0, 50 * i + 60, 0)), (f0 + 13, .8, tuple(d * .55 + to * 1.18 - UP * .25), (20, 50 * i + 110, 0)), (f0 + 18, .05, tuple(d * .8 + to * 1.25 - UP * .6), (40, 50 * i + 140, 0)))
show(K, 'fx_ring', (HIT - 1, .2), (HIT + 6, 1.0), (HIT + 14, 1.35), (HIT + 19, .02))
show(K, 'fx_w1', (6, .5), (15, 1.0), (22, 1.2), (27, .02))
coil = {'@root': (0, .28, .05), 'flower': (-14, 0, -110), 'pad': (-6, 0, 30), '*light': (.7, .7, .7)} | op(.85)
burst = {'@root': (0, -.75, .62), 'flower': (50, 0, 20), 'pad': (16, 0, -20), '*light': (1.35, 1.35, 1.35)} | op(-.25, -.42, -.7, -1.3)
A.play('attack', 74, {12: coil, 16: coil, 23: burst, 36: burst | {'flower': (48, 0, 44)}, 56: {'@root': (0, -.10, .06), 'flower': (20, 0, 8)} | op(.10)}, hit=HIT, fxkeys=K)
K = {}
for i, b in enumerate(PADS):
    show(K, b, (6 + i, .1), (14 + i, 1.0), (50, 1.0), (58 + i, .05))
show(K, 'fx_w1', (8, .4), (17, 1.0), (31, .95), (50, 1.0), (58, .02)); show(K, 'fx_w2', (11, .4), (21, 1.0), (36, .95), (50, 1.05), (59, .02))
g_ = {'@pad': (0, -1.02, 1.12), 'pad': (74, 0, 0), '@flower': (0, .16, -.02), 'flower': (0, 0, 40), '*light': (.6, .6, .6), '@light': (0, 0, -.10)} | op(1.)            # the leaf stands up as a shield, the flower shuts behind it
A.play('defend', 70, {13: g_, 22: g_ | {'@pad': (0, -.96, 1.12), 'pad': (71, 0, 6)}, 51: g_}, guard=(13, 52), fxkeys=K)
K = {}
for i, b in enumerate(PADS):
    show(K, b, (2 + 2 * i, .1), (12 + 2 * i, 1.0), (38, 1.0), (46 + i, .05))
show(K, 'fx_w1', (0, .3), (14, 1.0), (24, 1.2), (30, .02)); show(K, 'fx_w2', (30, .4), (42, 1.0), (50, 1.15), (56, .02))
fly(K, PET, 46, 72, far=1.2, fall=.8)
bud = op(1.) | {'*light': (.4, .4, .4)}
A.play('summon', 74, {0: bud | {'@root': (0, 0, -.18), '*pad': (.10, .10, .10), '*flower': (.05, .05, .05), 'flower': (0, 0, -160)}, 14: bud | {'@root': (0, 0, -.10), '*pad': (.95, .95, .95), '*flower': (.12, .12, .12), 'flower': (0, 0, -140)}, 32: bud | {'*pad': (1, 1, 1), '*flower': (1.02, 1.02, 1.06), 'flower': (0, 0, -60)}, 38: bud | {'*pad': (1, 1, 1), '*flower': (1, 1, 1), 'flower': (0, 0, -40)},
                      52: op(-.10, -.10, -.15, -.35) | {'*pad': (1, 1, 1), '*flower': (1, 1, 1), 'flower': (17, 0, 6), '*light': (1.3, 1.3, 1.3)}, 74: {'*pad': (1, 1, 1), '*flower': (1, 1, 1)}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=24, pitch=16, zoom=1.24, fov=40), ao_tint='#1c0f24', ao=.5)
