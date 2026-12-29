"""Brunstock, Gate of the Pack: a bulldog, wide as a door and low in front, with red bands on his wrists. Medium monster of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *


d = Dog('brunstock', 'Brunstock, Gate of the Pack',
        dict(H=1.46, a=.56, D=.68, W=.355, tuck=.84, leg=.125, fx=.295, hx=.215, paw=.155, neck=(.16, .16), neckr=.30, s=.385, shoulder=1.25, drop=-.01, back=.02,
             ml=.13, mw=.50, mh=.36, mz=-.19, flew=1.05, sw=1.06, sh=.82, cheek=.54, ex=.48, ez=.13, er=.185, nose=1.05, jaw=1.45, jw=1.12, chin=2.0, fang=.6, shag=.6, thigh=1.12, brow=.9),
        role='medium', attribute='EARTH', type='Beast', level=5, atk=2100, defense=2300, accent='#ff8a5a', reach=2.9,
        lore='Three armies have asked him to move aside, each more politely than the last. The gate behind him was never locked; nobody has come near enough to find out.')


def body(t, c):
    r = c.rag * .035
    t.paint(t.ramp(c.back, [(0, RUST), (.4, RUST), (1, CHESTNUT)]))
    t.paint(CHESTNUT, smoothstep(.10 - c.ax + r, -.05, .08) * c.top * .45)
    saddle = np.minimum(1.15 - 1.05 * np.abs(c.Y - .30) - .55 * (1 - c.back) + r * 2, 1)
    w = np.maximum(1 - smoothstep(saddle, .30, .42), smoothstep(.34 - c.Z + r, -.03, .05))
    t.paint(t.ramp(c.Z, [(0, CREAM), (.4, MILK), (1, MILK)]), w)
    for y0 in (-.62, -.50, -.38):                                            # folds of the shoulder
        k = np.exp(-((c.Y - y0 - .22 * (c.Z - .7)) / .022) ** 2) * smoothstep(c.Z, .62, .72) * (1 - c.front) * smoothstep(-c.Y, .2, .4)
        t.shade(.38, k, HOLLOW).raise_(-.010, k)


def head(t, c):
    r = c.rag * .06
    t.paint(t.ramp(c.z, [(-.5, FOX), (.3, SAND), (1, FOX)]))
    blaze = .15 + .10 * smoothstep(c.z, .4, .9) + .30 * smoothstep(-c.z, -.1, .2) * smoothstep(-c.y, .6, .8) - c.ax + r
    muz = np.maximum(-c.y - .86 + .2 * (-c.z) + r, -.46 - c.z + r)
    t.paint(MILK, smoothstep(np.maximum(np.where(c.y < .95, blaze - .34 * smoothstep(c.y, -.1, .9), -1), muz), -.03, .06))
    dark = smoothstep(.34 - np.hypot(c.ax - .52, c.z - .12) + r, -.05, .1) * (c.y < 0)
    t.paint(CHESTNUT, dark * .75)
    ang = lambda v, a, w: np.exp(-((v - a) / w) ** 2)
    over = c.z - (.02 + .34 * np.clip(c.ax, 0, .5)) + .10 * np.cos(c.ax * 5)       # the fold above the nose, and two on the brow
    front = smoothstep(-c.y, .55, .75)
    for h_, k, lim in ((.20, .75, .42), (.44, .55, .40), (.60, .40, .34)):
        q = ang(c.z - .30 * c.ax, h_, .030) * (1 - smoothstep(c.ax, lim - .12, lim)) * front
        t.shade(k, q, UMBER).raise_(-.012, q)
        t.light(.20, ang(c.z - .30 * c.ax, h_ + .07, .035) * (1 - smoothstep(c.ax, lim - .12, lim)) * front)
    q = ang(np.hypot(c.ax - .30, (c.z + .30) * .9), .56, .030) * smoothstep(-c.y, .35, .6) * (c.z < .1) * (c.ax > .5)
    t.shade(.55, q, UMBER).raise_(-.010, q)


d.coat(body, head, lip='#3a1c18')
d.eyes(iris='#a8641e', lid=RUST, slant=.30, open_=.46)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, SAND), (.6, RUST), (1, CHESTNUT)]))
    q.paint('#c98068', inner * .6 * (1 - smoothstep(v, .3, .6)))


d.ear([(.62, .10, .52), (.92, .14, .74), (1.16, .02, .66), (1.22, -.10, .40)], (.24, .30, .26, .12), A(.3, -.75, .8), ear, cup=-.25, t=.06)
d.collar(k=.72, width=.125, thick=.028, tag=.115, bosses=6)
d.tail([(0, .48, .82), (0, .60, .88), (.03, .66, .94), (.06, .66, 1.01), (.05, .62, 1.04)], (.075, .07, .06, .045, .02),
       lambda t, v, c: t.paint(t.ramp(v, [(0, SAND), (1, MILK)])), n=3)

for k in (.60,):                                                            # the wrist bands, with one brass boss
    c, r = d.band('fore.L', d.EL, d.WR, k, .125, thick=.026)
    b = ball(A(1, 1, .6) * .060 * d.H / 1.5, 22, 12).aim(c + A(.25, -1, 0) / 1.03 * (r + .03 * d.H), (.25, -1, 0)).paint(BRASS).use('metal')
    d.add(b, 'fore.L', mirror=True)

# his gate: the garden gate itself, white pickets on two rails, strapped to his back
H = d.H
TOP = lambda x, y: d.hit((x * H, y * H, 3), (0, 0, -1), 'body')[0]
GP, tilt = (TOP(0, .10) + TOP(0, .10)) / 2 + A(0, 0, .085) * H, 3


def plank(seed):
    def fn(t):
        t.paint(t.ramp(t.z / H, [(-.5, CREAM), (.4, MILK)]))
        st = t.noise(.045, seed, 2, stretch=(1, 1, 9))
        t.shade(.16, smoothstep(st, .2, .9), HOLLOW).raise_(.003, -st)
        for z in (-.24, .20):
            t.paint(UMBER, 1 - smoothstep(np.hypot(t.x / H, t.z / H - z), .013, .018))
    return fn


for i, x in enumerate((-.30, -.15, 0, .15, .30)):                            # tips to the rear, the middle one the longest
    top_ = .44 - .5 * abs(x) ** 1.6
    o_ = [(-.062, -.40), (.062, -.40), (.062, top_ - .10), (0, top_), (-.062, top_ - .10)]
    g = extrude([(a_ * H, b_ * H) for a_, b_ in o_], .046 * H, bevel=.012 * H)
    g.p0 = g.v.copy()
    d.ride(g.use('bone').surface('smooth').brush(plank(i)).rot(-90 + tilt, 0, 0).move(*(GP + A(x, 0, .03) * H)), at=GP)
for y in (-.24, .20):
    g = block((.80 * H, .085 * H, .040 * H), bevel=.012 * H)
    d.ride(g.paint(SAND).use('bone').surface('smooth').move(*(GP + A(0, y, -.012) * H)), at=GP)
g = lathe([(0, -.02), (.115, -.02), (.128, .0), (.115, .018), (.06, .030), (0, .034)], 36, 2, 180).scale(H).rot(90, 0, 0)
g.p0 = g.v.copy()


def shieldplate(t):
    t.paint(t.ramp(t.z / H, [(-.1, BRASS_D), (0, BRASS), (.1, BRASS_L)]))
    pad, sun = SIGN(t.x / H / .112, (t.z / H + .02) / .112)
    k = np.maximum(pad, sun)
    t.paint('#7a2416', k).raise_(-.008, k)


d.ride(g.brush(shieldplate).aim(GP + A(0, -.02, .068) * H, (0, -1, 0), (0, 0, 1)).use('metal'), at=GP)

d.rings(3)
d.ground(R=1.0, w=.36, cols=('#ffe6bf', '#d8843c'))
d.ready({'body': dict(loc=(0, 0, -.045), rot=(5, 0, 0)), 'neck': (5, 0, 5), 'head': (0, 0, 9), 'chest': (0, 0, 2)},
        {'fl': (.05, -.14, 0), 'fr': (-.05, .03, 0), 'hl': (.03, .06, 0), 'hr': (-.02, -.06, 0)})
d.idle(90, look=8, wag=6, amp=14, breath=.018, pant=5)
d.shake(66, amp=11, low=.09, every=10, wide=1.3)
d.entrance(66, high=.38, start=.62)

# attack: he scrapes the floor, comes like a boulder, and the skull goes in with the floor shaking
F = {l: {} for l in FEET}
F['fr'] = {4: dict(g=(0, 0, 0)), 7: dict(g=(0, -.10, .08), p=-10), 10: dict(g=(0, .16, .01), p=20), 13: dict(g=(0, -.10, .08), p=-10), 16: dict(g=(0, .16, .01), p=20)}
F = d.flight(20, 31, (0, -1.10), tuck=(0, -.08, .05), back=(46, 58), feet=F)
d.play('attack', 69, {
    6: {'body': dict(loc=(0, .10, -.08), rot=(5, 0, 5)), 'neck': (14, 0, 0), 'head': (8, 0, -6), 'chest': (0, 2, 0)},
    16: {'body': dict(loc=(0, .20, -.11), rot=(7, 0, -3)), 'neck': (18, 0, 0), 'head': (10, 0, 0), 'chest': (0, -2, 0)},
    20: {'body': dict(loc=(0, .12, -.07), rot=(2, 0, 0)), 'neck': (16, 0, 0), 'head': (6, 0, 0)},
    26: {'body': dict(loc=(0, -.62, .12), rot=(-8, 0, 0)), 'neck': (18, 0, 0), 'head': (10, 0, 0)},
    31: {'body': dict(loc=(0, -1.32, -.09), rot=(10, 0, 0)), 'neck': (16, 0, 0), 'head': (4, 0, 0), 'jaw': (0, 0, 0)},
    35: {'body': dict(loc=(0, -1.30, -.02), rot=(-3, 0, 0)), 'neck': (-14, 0, 0), 'head': (-14, 0, 0), 'jaw': (26, 0, 0)},
    42: {'body': dict(loc=(0, -1.18, -.05), rot=(1, 0, 0)), 'neck': (-4, 0, 0), 'head': (-4, 0, 0), 'jaw': (10, 0, 0)},
    52: {'body': dict(loc=(0, -.52, .08), rot=(3, 0, 0)), 'neck': (2, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0)},
    59: {'body': dict(loc=(0, .03, -.06), rot=(-1, 0, 0)), 'neck': (4, 0, 0)}}, F,
    bark=[33], burst=[(31, 0, -1.75, 1.4)], far=1.6, wide=1.5, hit=31)

if __name__ == '__main__':
    d.finish(card=dict(clip='attack', frame=35, yaw=42, pitch=20, zoom=1.27, shift=(-0.080, -0.138)))
