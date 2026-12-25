"""Hallmar, Voice of the North: a copper husky in the harness of a lost sledge, whose howl brings the frost. Boss of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *


def fluff(d):
    out = ruff(d, ((.86, .30, .19, .10), (.72, .28, .18, .13), (.58, .22, .15, .16)), wide=(0, .12, .21)) + breeches(d, 1.15)
    for q in (1, -1):                                                         # the mantle of the neck, lying back over the shoulders
        for y, z, dz, L in ((-.62, .97, -.25, .30), (-.52, .82, -.50, .30), (-.44, .66, -.75, .26)):
            out.append(d.spike((q * 3, y * d.a / .58, z), (q * .1, .9, dz), L, .20, off=.12, frm=(-q, 0, 0)))
    return out


d = Dog('hallmar', 'Hallmar, Voice of the North',
        dict(H=2.10, a=.58, D=.55, W=.245, tuck=.84, leg=.082, fx=.165, hx=.155, paw=.105, neck=(.17, .32), neckr=.225, neckb=1.12, s=.245, ml=.60, mw=.33, mh=.265, blunt=.86, cheek=.48, ex=.42, ez=.11, er=.150, thigh=1.0, bone=1.08,
             fang=.45, fluff=fluff, cheeks=lambda d: cheekfur(d, 1.05)),
        role='ace', attribute='WATER', type='Beast', level=7, atk=2700, defense=2400, accent='#9fdcff', range='ranged',
        lore='The sledge went through the ice with everything it carried, and he pulled the rope until there was nothing left to pull. On still nights he calls the others, and the frost answers for them.')
COPPER, DARK = '#a8532a', '#6e331f'
ICE = ('#f2fbff', '#a6dcff')


def body(t, c):
    r = c.rag * .035
    t.paint(t.ramp(c.back, [(-.2, FOX), (.35, COPPER), (1, DARK)]))
    side = c.back - .33 - .10 * np.cos(c.Y * 3) + r * 1.6
    white = np.maximum.reduce([1 - smoothstep(side, -.05, .07), smoothstep(np.minimum((-c.Y - .60) * 1.2, .205 - c.ax) + r, -.03, .05), smoothstep(.40 - c.Z + r, -.04, .05)])
    outer = smoothstep(t.n[:, 0] * np.sign(t.wx), .45, .85) * c.leg * smoothstep(c.Z, .14, .30)
    white = np.maximum(white * (1 - .8 * outer), smoothstep(t.n[:, 1], .5, .85) * (c.Z > .35) * smoothstep(c.Y, .8, .95))
    t.paint(t.ramp(c.Z, [(0, CREAM), (.35, MILK), (1, MILK)]), white)
    # the harness is painted on the coat: a yoke round the shoulders, a girth, and the two traces along the flanks
    z, H = c.Z, d.H
    yoke = np.abs(c.Y + .26 + .55 * (z - .72)) * d.a
    girth = np.abs(c.Y - .12) * d.a
    trace = np.abs(z - (.70 - .04 * c.Y))
    k1 = t.soft((.038 - yoke) * H, .005) * smoothstep(z, .36, .40)
    k2 = t.soft((.034 - girth) * H, .005) * (z > .35)
    k3 = t.soft((.026 - trace) * H, .005) * smoothstep(c.Y, -.24, -.20) * (1 - smoothstep(c.Y, .84, .88)) * (t.n[:, 1] < .7) * smoothstep(c.ax, .06, .09)
    k = np.maximum.reduce([k1, k2, k3])
    e = np.where(k1 > .5, yoke / .038, np.where(k2 > .5, girth / .034, trace / .026))
    t.paint(t.ramp(e, [(0, RED_L), (.4, RED), (1, RED_D)]), k)
    t.paint(BRASS_L, k * np.exp(-((e - .70) / .10) ** 2))
    t.raise_(.014, k)
    c.rag, c.fine = c.rag * (1 - k), c.fine * (1 - k)


def head(t, c):
    r = c.rag * .07
    t.paint(t.ramp(c.z, [(-.3, COPPER), (.3, COPPER), (1, DARK)]))
    face = np.maximum.reduce([-.10 - c.z + .50 * np.clip(c.ax - .35, 0, 1) - .25 * (c.y > .15) + r,                      # the white mask with its two tongues over the eyes
                              .17 - np.hypot((c.ax - .30) * 1.1, (c.z - .40) * .62) + r * .6 - 2 * (c.y > 0),
                              np.minimum(-c.y - .84 + r, .09 + 0 * c.z)])
    bar = np.minimum(.075 - c.ax + r * .3, c.z + .02)                                                                    # the dark stroke down the brow
    m = smoothstep(face, -.03, .05) * (1 - smoothstep(bar, -.02, .04))
    t.paint(MILK, m)


d.coat(body, head)
d.eyes(iris='#7cc8ee', ring='#1d4a6a', lid=DARK, slant=.40, open_=.36)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, COPPER), (1, DARK)]))
    q.paint(q.ramp(v, [(0, MILK), (.6, '#f0c8a8'), (1, '#c98068')]), inner * smoothstep(.72 - np.abs(u) * 1.05 - .22 * v, 0, .12))


d.ear([(.44, .04, .66), (.56, .02, .98), (.64, .00, 1.30), (.68, .00, 1.58)], (.34, .35, .26, .13), A(.30, -1, .1), ear, cup=.30, t=.065)
d.collar(k=.66, width=.105, thick=.020, tag=.092)
d.tail([(0, .36, .80), (0, .56, .90), (0, .74, 1.02), (0, .82, 1.24), (0, .72, 1.44), (0, .52, 1.52), (0, .38, 1.44)], (.06, .090, .130, .150, .140, .095, .02),
       lambda t, v, c: t.paint(t.ramp(v, [(0, DARK), (.6, COPPER)])).paint(MILK, np.maximum(smoothstep(v + c.rag * .06, .74, .84), smoothstep(np.cos(np.arctan2(t.x, -t.y)) + c.rag * .25, .45, .75))), n=5,
       soft=dict(w=.40, z=.30, gain=.9, amp=6, axis=(0, 0, 1), cycles=2, lag=.5, most=36))
for q in (1, -1):                                                             # brass rings where the traces meet the yoke and the girth
    for y in (-.25, .12):
        P, n = d.hit(d.h(q * 3, y * d.a, .70 - .04 * y), (-q, 0, 0), 'body')
        d.ride(ring(.040 * d.H, .011 * d.H, 28, 10).aim(P + n * .016 * d.H, n, (0, 0, 1)).paint(BRASS).use('metal'), at=P)

d.rings(4, cols=ICE, R=.50, w=.17)
d.ground(cols=ICE, R=.9, w=.40, al=.5)
# frost: a crown of blunt ice that grows out of the floor where the howl arrives
rnd = np.random.default_rng(7)
for i in range(3):
    P = d.h(0, -2.15 - .62 * i, 0)
    d.bone(f'fx_i{i + 1}', P, P + A(0, 0, .3), 'root')
    n = 7 + 2 * i
    for j in range(n):
        a_ = 2 * pi * j / n + .3 * i
        R_, h_ = (.20 + .10 * i) * d.H * rnd.uniform(.75, 1.1), (.20 + .11 * i) * d.H * rnd.uniform(.7, 1.15)
        b = P + A(cos(a_) * R_, sin(a_) * R_ * .75, -.02)
        g = tube([b, b + A(cos(a_) * h_ * .18, sin(a_) * h_ * .18, h_ * .55), b + A(cos(a_) * h_ * .40, sin(a_) * h_ * .40, h_)], [h_ * .19, h_ * .17, h_ * .035], 7, 3, sharp=30)
        g.grad(ICE[1], ICE[0], 'z', a0=.75, a1=.55).use('fx')
        d.add(g, f'fx_i{i + 1}')
d.ready({'body': dict(loc=(0, 0, -.015), rot=(-1, 0, 0)), 'neck': (-4, 0, 6), 'head': (6, 0, 10), 'chest': (0, 0, 2)}, {'fl': (.02, -.13, 0), 'fr': (-.02, .03, 0), 'hl': (.02, .07, 0), 'hr': (-.02, -.09, 0)})
d.idle(96, look=9, wag=2, amp=7, breath=.013, twitch=58)
d.shake(69, amp=13, low=.07, every=9, wide=1.3)
d.entrance(66, high=.48, start=.55)

# attack: he gathers his breath, lifts his head to the sky, and lets the howl fall over the field
X = {}
for i, f0 in enumerate((36, 39, 42)):
    for f, sc in ((f0 - 1, HIDDEN), (f0, .15), (f0 + 5, 1.08), (f0 + 8, 1.0), (60 + i, 1.0), (66 + i, (1.05, .03, 1.05)), (68 + i, HIDDEN)):
        X.setdefault(f, {})[f'fx_i{i + 1}'] = dict(scale=sc)
F = {l: {} for l in FEET}
F['fl'] = {4: dict(g=(0, 0, 0)), 8: dict(g=(0, .06, .07)), 12: dict(g=(0, .12, 0)), 27: dict(g=(0, .12, 0)), 30: dict(g=(0, -.06, .12), p=10), 33: dict(g=(0, -.20, 0), p=0), 58: dict(g=(0, -.20, 0)), 63: dict(g=(0, -.10, .07)), 68: dict(g=(0, 0, 0))}
d.play('attack', 81, {
    9: {'body': dict(loc=(0, .10, -.06), rot=(3, 0, 0)), 'neck': (14, 0, -4), 'head': (12, 0, -6), 'jaw': (0, 0, 0)},
    19: {'body': dict(loc=(0, .12, -.03), rot=(-9, 0, 0)), 'chest': (-5, 0, 0), 'neck': (-20, 0, 0), 'head': (-34, 0, 0), 'jaw': (12, 0, 0)},
    27: {'body': dict(loc=(0, .13, -.02), rot=(-10, 0, 0)), 'chest': (-6, 0, 0), 'neck': (-22, 0, 0), 'head': (-38, 0, 0), 'jaw': (24, 0, 0)},
    33: {'body': dict(loc=(0, -.12, -.07), rot=(5, 0, 0)), 'chest': (2, 0, 0), 'neck': (6, 0, 0), 'head': (-8, 0, 0), 'jaw': (32, 0, 0)},
    46: {'body': dict(loc=(0, -.13, -.06), rot=(4, 0, 0)), 'chest': (2, 0, 0), 'neck': (4, 0, 0), 'head': (-6, 0, 0), 'jaw': (28, 0, 0)},
    56: {'body': dict(loc=(0, -.10, -.04), rot=(2, 0, 0)), 'chest': (0, 0, 0), 'neck': (2, 0, 0), 'head': (0, 0, 0), 'jaw': (4, 0, 0)},
    69: {'body': dict(loc=(0, .01, -.015), rot=(0, 0, 0)), 'neck': (2, 0, 0), 'jaw': (0, 0, 0)}}, F,
    bark=[31], burst=[(36, 0, -2.6, 1.2)], far=5.2, wide=1.8, ringz=-.5, hit=42, extra=X)

if __name__ == '__main__':
    d.finish(card=dict(clip='attack', frame=26, yaw=38, pitch=4, zoom=1.18, shift=(-.028, -.018)))
