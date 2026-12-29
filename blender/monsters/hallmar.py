"""Hallmar, Voice of the North: a copper husky in the harness of a lost sledge, whose howl brings the frost. Boss of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *


def fluff(d):
    out = ruff(d, ((.86, .30, .19, .10), (.72, .28, .18, .13), (.58, .22, .15, .16)), wide=(0, .14, .26)) + breeches(d, 1.15)
    for q in (1, -1):                                                         # the mantle of the neck, lying back over the shoulders
        for y, z, dz, L in ((-.62, .97, -.25, .30), (-.52, .82, -.50, .30), (-.44, .66, -.75, .26)):
            out.append(d.spike((q * 3, y * d.a / .58, z), (q * .1, .9, dz), L, .20, off=.12, frm=(-q, 0, 0)))
    return out


d = Dog('hallmar', 'Hallmar, Voice of the North',
        dict(H=1.95, a=.60, D=.58, W=.31, tuck=.90, leg=.105, fx=.215, hx=.205, paw=.135, neck=(.12, .32), neckr=.275, neckb=1.1, s=.305, ml=.50, mw=.34, mh=.265, mz=-.18, blunt=.88, cheek=.50, ex=.43, ez=.09, er=.170, thigh=1.02, bone=1.08, brow=.9,
             fang=.45, fluff=fluff, cheeks=lambda d: cheekfur(d, 1.05)),
        role='ace', attribute='WATER', type='Beast', level=7, atk=2700, defense=2400, accent='#9fdcff', range='ranged',
        lore='The sledge went through the ice with everything it carried, and he pulled the rope until there was nothing left to pull. On still nights he calls the others, and the frost answers for them.')
COPPER, DARK = '#a8532a', '#6e331f'
ICE = ('#f2fbff', '#a6dcff')


def body(t, c):
    r = c.rag * .035
    t.paint(t.ramp(c.back, [(-.2, FOX), (.35, COPPER), (1, DARK)]))
    side = c.back - .33 - .10 * np.cos(c.Y * 3) + r * 1.6
    white = np.maximum.reduce([1 - smoothstep(side, -.05, .07), smoothstep(np.minimum((-c.Y - .60) * 1.2, .26 - c.ax) + r, -.03, .05), smoothstep(.40 - c.Z + r, -.04, .05)])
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
d.eyes(iris='#7cc8ee', ring='#1d4a6a', lid=DARK, slant=.30, open_=.46)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, COPPER), (1, DARK)]))
    q.paint(q.ramp(v, [(0, MILK), (.6, '#f0c8a8'), (1, '#c98068')]), inner * smoothstep(.72 - np.abs(u) * 1.05 - .22 * v, 0, .12))


d.ear([(.44, .04, .66), (.56, .02, .98), (.64, .00, 1.30), (.68, .00, 1.58)], (.34, .35, .26, .13), A(.30, -1, .1), ear, cup=.30, t=.065)
d.collar(k=.50, width=.105, thick=.020, tag=.092)
d.tail([(0, .36, .80), (0, .56, .90), (0, .74, 1.02), (0, .82, 1.24), (0, .72, 1.44), (0, .52, 1.52), (0, .38, 1.44)], (.06, .090, .130, .150, .140, .095, .02),
       lambda t, v, c: t.paint(t.ramp(v, [(0, DARK), (.6, COPPER)])).paint(MILK, np.maximum(smoothstep(v + c.rag * .06, .74, .84), smoothstep(np.cos(np.arctan2(t.x, -t.y)) + c.rag * .25, .45, .75))), n=5,
       soft=dict(w=.40, z=.30, gain=.9, amp=6, axis=(0, 0, 1), cycles=2, lag=.5, most=36))
for q in (1, -1):                                                             # brass rings where the traces meet the yoke and the girth
    for y in (-.25, .12):
        P, n = d.hit(d.h(q * 3, y * d.a, .70 - .04 * y), (-q, 0, 0), 'body')
        d.ride(ring(.040 * d.H, .011 * d.H, 28, 10).aim(P + n * .016 * d.H, n, (0, 0, 1)).paint(BRASS).use('metal'), at=P)

# the sledge: red runners that curl up in front, five slats, and a rolled blanket with a parcel tied on it
H = d.H
TOP = lambda x, y: d.hit((x * H, y * H, 3), (0, 0, -1), 'body')[0]
SP = TOP(0, .16) + A(0, 0, .075) * H
for q in (1, -1):
    g = tube([SP + A(q * .215, y, z) * H for y, z in ((.44, .0), (.10, -.015), (-.24, .0), (-.42, .07), (-.47, .20), (-.38, .27), (-.31, .22))], .026 * H, 12, 6, sharp=180)
    d.ride(g.paint(RED).use('bone').surface('smooth'), at=SP)


def slat(t):
    t.paint(t.ramp(t.x / H, [(-.26, FOX), (0, SAND), (.26, FOX)]))
    st = t.noise(.05, 4, 2, stretch=(8, 1, 1))
    t.shade(.2, smoothstep(st, .2, .9), HOLLOW)
    t.paint(BRASS, 1 - smoothstep(np.hypot(np.abs(t.x) / H - .215, t.y / H), .016, .022))


for y in (-.26, -.09, .08, .25, .42):
    g = block((.52 * H, .115 * H, .034 * H), bevel=.013 * H)
    d.ride(g.use('bone').surface('smooth').brush(slat).move(*(SP + A(0, y, .052) * H)), at=SP)


def roll(t):
    z = t.z / H
    t.paint(MILK)
    for a_ in (-.17, .17):
        t.paint(RED, t.band(z, a_, .07, .006))
    r_ = np.hypot(t.x, t.y) / H
    t.paint(RED, (np.abs(t.n[:, 2]) > .75) * (np.abs((r_ / .042) % 1 - .5) < .2))
    k = np.maximum(t.band(z, -.08, .028, .004), t.band(z, .08, .028, .004))
    t.paint(CHESTNUT, k).raise_(-.012, k).shade(.35, t.hollow, HOLLOW)


g = tube([(0, 0, -.255), (0, 0, .255)], .112, 28, 8, sharp=180).scale(H)
g.p0 = g.v.copy()
d.ride(g.use('cloth').surface('smooth').brush(roll).rot(0, 90, 0).move(*(SP + A(0, -.12, .175) * H)), at=SP)


def parcel(t):
    t.paint(t.ramp(t.z / H, [(-.1, RUST), (.1, FOX)]))
    k = np.maximum(t.soft(.024 - np.abs(t.x / H), .004), t.soft(.024 - np.abs(t.y / H), .004))
    t.paint(RED, k).raise_(.008, k)


P = SP + A(0, .20, .165) * H
g = block((.30 * H, .26 * H, .19 * H), bevel=.028 * H, seg=3)
d.ride(g.use('bone').surface('smooth').brush(parcel).move(*P), at=SP)
for q in (1, -1):                                                             # its bow
    g = tube([P + A(0, 0, .10) * H, P + A(q * .075, .02, .165) * H, P + A(q * .125, 0, .125) * H, P + A(q * .05, -.01, .10) * H], [(.018 * H, .012 * H), (.034 * H, .012 * H), (.036 * H, .012 * H), (.016 * H, .012 * H)], 10, 4, sharp=180)
    d.ride(g.paint(RED_L).use('cloth').surface('smooth'), at=SP)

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
d.ready({'body': dict(loc=(0, 0, -.015), rot=(-3, 0, 0)), 'neck': (-9, 0, 6), 'head': (-9, 0, 12), 'jaw': (9, 0, 0), 'chest': (-2, 0, 2)}, {'fl': (.03, -.15, 0), 'fr': (-.03, .03, 0), 'hl': (.03, .07, 0), 'hr': (-.03, -.09, 0)})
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
    19: {'body': dict(loc=(0, .12, -.03), rot=(-9, 0, 0)), 'chest': (-5, 0, 0), 'neck': (-10, 0, 0), 'head': (-20, 0, 0), 'jaw': (12, 0, 0)},
    27: {'body': dict(loc=(0, .13, -.02), rot=(-10, 0, 0)), 'chest': (-6, 0, 0), 'neck': (-12, 0, 0), 'head': (-23, 0, 0), 'jaw': (24, 0, 0)},
    33: {'body': dict(loc=(0, -.12, -.07), rot=(5, 0, 0)), 'chest': (2, 0, 0), 'neck': (15, 0, 0), 'head': (4, 0, 0), 'jaw': (32, 0, 0)},
    46: {'body': dict(loc=(0, -.13, -.06), rot=(4, 0, 0)), 'chest': (2, 0, 0), 'neck': (13, 0, 0), 'head': (4, 0, 0), 'jaw': (28, 0, 0)},
    56: {'body': dict(loc=(0, -.10, -.04), rot=(2, 0, 0)), 'chest': (0, 0, 0), 'neck': (2, 0, 0), 'head': (0, 0, 0), 'jaw': (4, 0, 0)},
    69: {'body': dict(loc=(0, .01, -.015), rot=(0, 0, 0)), 'neck': (2, 0, 0), 'jaw': (0, 0, 0)}}, F,
    bark=[31], burst=[(36, 0, -2.6, 1.2)], far=5.2, wide=1.8, ringz=-.5, hit=42, extra=X)

if __name__ == '__main__':
    d.finish(card=dict(clip='attack', frame=37, yaw=56, pitch=16, zoom=1.19, shift=(-0.069, -0.028)))
