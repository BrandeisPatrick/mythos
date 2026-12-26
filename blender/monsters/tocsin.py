"""Tocsin, Bell of the Seventh Gate: a liver-spotted dalmatian with the alarm bell of the watch on its back. Medium monster of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *

d = Dog('tocsin', 'Tocsin, Bell of the Seventh Gate',
        dict(H=1.52, a=.52, D=.54, W=.225, tuck=.84, leg=.084, fx=.165, hx=.155, paw=.112, neck=(.12, .34), neckr=.185, neckb=1.18, s=.290, prow=.0, shoulder=1.05, thigh=.98, shag=.35,
             ml=.50, mw=.35, mh=.27, mz=-.18, blunt=.94, flew=.35, cheek=.42, sw=.96, ex=.43, ez=.08, er=.185, fang=.3, brow=.7),
        role='medium', attribute='THUNDER', type='Beast', level=6, atk=2400, defense=1900, accent='#ffc24a', range='ranged',
        lore='It has rung for fire, for flood and for war, and once for a wedding by mistake. The old gate is gone; the watch now stands wherever the bell does.')


def spots(t, size, r, seed, wob=.35):
    w = t.w + np.stack([t.noise(size * .7, seed + q, 1) for q in (1, 2, 3)], 1) * size * wob * .4       # round, but never drawn with a compass
    m, k = t.spots(size, r, seed, on=(w[:, 0], w[:, 1], w[:, 2]), vary=.45, jitter=.62, soft=.006)
    return m, k


def body(t, c):
    t.paint(t.ramp(c.Z, [(0, CREAM), (.4, MILK), (1, MILK)]))
    t.paint(CREAM, smoothstep(.45 - c.back, 0, .5) * .7)
    m, k = spots(t, .200, .066, 3)
    n, q = spots(t, .125, .036, 8)
    big = smoothstep(c.Z, .30, .48)
    col = t.pick(k, ['#7a3a22', CHESTNUT, '#83402a'])
    t.paint(col, m * big * (1 - .75 * c.under))
    t.paint(CHESTNUT, n * (1 - big) * (c.Z > .08))
    for y0, z0, tl, x_ in ((-.42, .75, .25, .030), (.42, .70, -.35, .032)):                       # the lines of shoulder and thigh
        t.shade(.24, np.exp(-(((c.Y - y0 + tl * (c.Z - z0)) / x_) ** 2)) * smoothstep(c.Z, .55, .65) * (1 - c.top) * (1 - c.front), HOLLOW)


def head(t, c):
    t.paint(t.ramp(c.z, [(-.5, CREAM), (.1, MILK), (1, MILK)]))
    m, k = spots(t, .118, .037, 21)
    n, q = spots(t, .075, .013, 5)
    muz = smoothstep(-c.y, .75, 1.0)
    t.paint(t.pick(k, ['#7a3a22', CHESTNUT]), m * (1 - muz) * (np.hypot(c.ax - .42, c.z - .10) > .24))
    patch = smoothstep(.30 - np.hypot((c.x - .46) * .9, c.z - .10) + c.rag * .05, -.03, .04) * (c.y < 0)       # one dark patch round the left eye
    t.paint(CHESTNUT, patch)
    t.paint(CHESTNUT, n * muz * (c.z > -.40) * .8)


d.coat(body, head, tufts=.25, headtufts=0, lip='#5a2a1e')
d.eyes(iris='#b06a24', lid=SAND, slant=.22, open_=.54)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, '#7a3a22'), (1, CHESTNUT)]))
    m, k = q.spots(.09, .017, 4, on=(q.x, q.z, 0 * q.x), vary=.4)
    q.paint(MILK, m * smoothstep(v, .15, .4) * .9 * (1 - inner))
    q.paint('#d29a78', inner * .5)


d.ear([(.50, .10, .60), (.82, .08, .74), (1.04, -.04, .42), (1.06, -.10, -.04), (.98, -.14, -.42)], (.22, .35, .40, .34, .12),
      [A(.3, -.3, 1), A(.7, -.2, .8), A(1, -.15, .2), A(1, -.1, 0), A(1, -.1, 0)], ear, cup=-.22, t=.05, soft=dict(w=.42, z=.25, gain=1.1, amp=1.2, axis=(1, 0, 0), most=48))
F_ = d.collar(k=.46, width=.105, thick=.018, tag=.090)


def tail(t, v, c):
    t.paint(MILK)
    m, k = t.spots(.13, .026, 6, on=(t.wx, t.wy, t.wz), vary=.4)
    t.paint(CHESTNUT, m)


d.tail([(0, .34, .82), (0, .50, .87), (0, .66, .88), (0, .82, .98), (0, .94, 1.16), (0, .98, 1.36)], (.052, .048, .038, .030, .022, .010), tail, n=5, soft=dict(w=.42, z=.30, gain=.9, amp=8, axis=(0, 0, 1), cycles=2, lag=.55, most=40))


# ---- the bell: a red saddle with a brass yoke, and the bell that swings in it
def cloth(t, u, v):
    w, L = d.mantle_
    au = np.abs(u)
    t.paint(t.ramp(au, [(0, RED_L), (.4, RED), (1, RED_D)]))
    e = np.minimum(np.minimum((1 - au) * w, (1 - v) * L), v * L)
    t.paint(MILK, t.band(e, .035, .018, .004)).raise_(.005, t.band(e, .035, .018, .01))
    t.light(.15, np.exp(-((au - .3) / .15) ** 2), '#ffb09a')


H = d.H
YB = -.02
d.mantle(-.40, .44, 80, cloth, lift=.016, flare=.012)
top = d.h(0, YB, 1.0)
arch = [(q * x, 0, z) for q, x, z in ((1, .215, -.13), (1, .245, .10), (1, .200, .32), (1, .080, .41))]
arch = arch + [(-x, y, z) for x, y, z in arch[::-1]]
g = tube([top + A(*p) * H for p in arch], [(.026 * H, .017 * H)] * len(arch), 12, 4, sharp=180, up=(0, 1, 0))
d.ride(g.paint(BRASS).use('metal'), at=top - A(0, 0, .02) * H)
for q in (1, -1):
    d.ride(ball(A(.040, .055, .055) * H, 18, 12).move(*(top + A(q * .225, 0, -.10) * H)).paint(BRASS_L).use('metal'), at=top - A(0, 0, .02) * H)
B0 = top + A(0, 0, .405) * H
d.bone('bell', B0, B0 - A(0, 0, .25 * H), 'body')
bell = lathe([(r * H, z * H) for r, z in ((0, .0), (.045, -.004), (.074, -.035), (.084, -.10), (.098, -.17), (.130, -.215), (.136, -.235), (.122, -.238), (.092, -.19), (.070, -.10), (0, -.05))], 32, 3, 180)
bell.scale(1.38).move(0, 0, -.03 * H)
bell.p0 = bell.v.copy()


def brass(t):
    z = (t.z / H + .03) / 1.38
    t.paint(t.ramp(z, [(-.24, BRASS_D), (-.15, BRASS), (0, BRASS_L)]))
    for z0 in (-.055, -.165, -.182):
        k = t.band(z, z0, .007, .002)
        t.shade(.55, k, '#5a2a10').raise_(-.005, k)
    x, zz = np.abs(t.x) / H / 1.38 / .036, (z + .112) / .036                                             # the paw, once on either side
    pad = 1 - smoothstep(np.hypot(x / .52, (zz + .30) / .38), .85, 1.05)
    for px, pz in ((.60, .12), (0, .42)):
        pad = np.maximum(pad, 1 - smoothstep(np.hypot((x - px) / .22, (zz - pz) / .28), .85, 1.08))
    pad = pad * (np.abs(t.n[:, 1]) > .35)
    t.paint('#7a2416', pad * .9).raise_(-.005, pad)
    t.paint('#4a2412', (t.n[:, 2] < -.2) * .8)


d.add(bell.brush(brass).move(*B0).use('metal'), 'bell')
d.add(ball(A(.034, .034, .034) * H, 16, 10).move(*(B0 + A(0, 0, -.355) * H)).paint(BRASS_D).use('metal'), 'bell')
d.soft.append(dict(bones=['bell'], w=.40, z=.10, gain=1.6, amp=3, axis=(1, 0, 0), cycles=2, most=38))

d.rings(4, cols=('#fff2cf', '#ffc24a'), R=.55, w=.16)
d.ground()
# the tone of the bell: two rings that spread flat from its rim
for i in range(2):
    P = B0 + A(0, 0, -.12 * H)
    d.bone(f'fx_t{i + 1}', P, P + A(0, 0, .3), 'root')
    g = disc_ring(.62 * H, .17 * H, 64, '#fff2cf', '#ffc24a', 0, 0)
    g.col[:, 3] = np.repeat([0, .55, 0], len(g.v) // 3)
    d.add(g.move(*P), f'fx_t{i + 1}')
d.ready({'body': dict(loc=(0, 0, -.012), rot=(-3, 0, 0)), 'neck': (-3, 0, 6), 'head': (4, -9, 10), 'chest': (0, 0, 2)}, {'fl': (.02, -.24, .30, 60), 'fr': (-.02, .0, 0), 'hl': (.03, .07, 0), 'hr': (-.03, -.08, 0)})
d.idle(90, look=10, wag=3, amp=9)
d.shake(66, amp=13, down=12)
d.entrance(63, high=.60, start=.62)


def tone(*f):
    X = {}
    for i, f0 in enumerate(f):
        for q, sc in ((f0 - 1, HIDDEN), (f0, .2), (f0 + 10, 1.25), (f0 + 17, 1.6), (f0 + 20, (1.7, .02, 1.7)), (f0 + 22, HIDDEN)):
            X.setdefault(q, {})[f'fx_t{i + 1}'] = dict(scale=sc)
    return X


# attack: he hops, the bell strikes, and the bark rides on its tone over the whole field
F = {l: {} for l in FEET}
for l in ('fl', 'fr'):
    F[l] = {10: dict(w=1, g=(0, 0, 0), c=(0, 0, 0), p=0), 13: dict(w=.1, c=(0, -.04, .06), p=15), 18: dict(w=0, c=(0, -.08, .12), p=30, g=(0, 0, 0)), 23: dict(g=(0, -.20, 0)), 25: dict(w=1, g=(0, -.20, 0), c=(0, 0, 0), p=0), 47: dict(g=(0, -.20, 0)), 51: dict(g=(0, -.10, .07)), 55: dict(g=(0, 0, 0))}
d.play('attack', 72, {
    7: {'body': dict(loc=(0, .10, -.08), rot=(4, 0, 0)), 'neck': (10, 0, 0), 'head': (8, 0, 0)},
    12: {'body': dict(loc=(0, .08, .00), rot=(-10, 0, 0)), 'neck': (4, 0, 0), 'head': (6, 0, 0)},
    18: {'body': dict(loc=(0, .02, .14), rot=(-26, 0, 0)), 'neck': (-4, 0, 0), 'head': (10, 0, 0), 'jaw': (6, 0, 0)},
    25: {'body': dict(loc=(0, -.17, -.08), rot=(7, 0, 0)), 'neck': (6, 0, 0), 'head': (2, 0, 0), 'jaw': (4, 0, 0)},
    29: {'body': dict(loc=(0, -.22, .00), rot=(-5, 0, 0)), 'neck': (-2, 0, 0), 'head': (-12, 0, 0), 'jaw': (30, 0, 0)},
    34: {'body': dict(loc=(0, -.18, -.03), rot=(-1, 0, 0)), 'neck': (2, 0, 0), 'head': (-4, 0, 0), 'jaw': (12, 0, 0)},
    38: {'body': dict(loc=(0, -.22, .00), rot=(-5, 0, 0)), 'neck': (-2, 0, 0), 'head': (-12, 0, 0), 'jaw': (28, 0, 0)},
    46: {'body': dict(loc=(0, -.17, -.02), rot=(0, 0, 0)), 'neck': (0, 0, 0), 'head': (-2, 0, 0), 'jaw': (4, 0, 0)},
    56: {'body': dict(loc=(0, -.02, -.02), rot=(0, 0, 0)), 'neck': (2, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0)}}, F,
    bark=[28], burst=[(25, 0, -.45, .8)], far=5.6, wide=1.7, ringz=-.3, hit=38, extra=tone(19, 27))

if __name__ == '__main__':
    d.finish(card=dict(clip='attack', frame=29, yaw=50, pitch=13, zoom=1.18, shift=(-0.110, -0.052)))
