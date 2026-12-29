"""Aldermast, Elder of the Watch: a huge shaggy guardian dog who carries the whole kingdom of the backyard on his back: a tower, two flags and two
sleeping puppies on the captain's red mantle. Boss of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *


def fluff(d):
    out = ruff(d, ((.62, .32, .27, .12), (.44, .24, .23, .16)), wide=(0, .17, .31))
    for q in (1, -1):                                                         # the long hair of his flanks and thighs hangs like a skirt
        for y, z, L in ((-.30, .52, .30), (-.06, .50, .32), (.18, .50, .32), (.44, .54, .32), (.70, .56, .30)):
            out.append(d.spike((q * 3, y * d.a, z), (q * .10, .25, -1), L, .26, off=.13, frm=(-q, 0, 0)))
    return out + breeches(d, 1.4, ((.66, .20, .19), (.50, .19, .18)), x=.18)


d = Dog('aldermast', 'Aldermast, Elder of the Watch',
        dict(H=2.05, a=.60, D=.66, W=.42, tuck=.96, leg=.135, fx=.31, hx=.29, paw=.185, neck=(.16, .10), neckr=.36, s=.375, shoulder=1.15, thigh=1.12, bone=1.1, back=.02,
             ml=.42, mw=.43, mh=.32, mz=-.18, blunt=.98, flew=.72, sw=1.04, sh=.86, cheek=.52, ex=.45, ez=.10, er=.165, nose=1.05, jaw=1.15, fang=.5, fluff=fluff,
             cheeks=lambda d: cheekfur(d, .85, ((-.10, -.10, -.55, .60, .62, .16), (-.18, -.46, -.85, .55, .56, .14)))),
        role='ace', attribute='LIGHT', type='Beast', level=8, atk=3000, defense=2500, accent='#ffd27a', reach=4.2,
        lore='Every guardian of the pack learned to stand from him, and none has yet learned to stand as still. When he barks, bells answer in towns that have never heard his name.')


def body(t, c):
    r = c.rag * .04
    t.paint(t.ramp(c.back, [(-.4, CHESTNUT), (.3, RUST), (1, FOX)]))
    white = np.maximum.reduce([smoothstep(np.minimum((-c.Y - .58) * .9, .24 - c.ax) + r, -.04, .07), smoothstep(.25 - c.Z + r, -.03, .06)])
    t.paint(t.ramp(c.Z, [(0, CREAM), (.4, MILK), (1, MILK)]), white)
    t.paint(CREAM, c.under * .5)


def head(t, c):
    r = c.rag * .07
    t.paint(t.ramp(c.z, [(-.6, RUST), (.3, FOX), (1, RUST)]))
    blaze = .13 + .30 * smoothstep(-c.y, .70, 1.0) + .05 * smoothstep(c.z, .5, .9) - c.ax + r * .5
    muz = np.maximum(-c.y - 1.0 + r, -.52 - c.z + r)
    t.paint(MILK, smoothstep(np.maximum(np.where(c.y < .95, blaze - .34 * smoothstep(c.y, -.1, .9), -1), muz), -.03, .06))
    t.paint(UMBER, smoothstep(.27 - np.hypot((c.ax - .47), (c.z - .12) * 1.1) + r, -.06, .10) * (c.y < -.2) * (blaze < 0) * .75)
    t.paint(CREAM, smoothstep(.10 - np.hypot(c.ax - .36, (c.z - .46) * 1.5) + r * .4, -.02, .04) * (c.y < 0))


d.coat(body, head, lip='#3a1c18')
d.eyes(iris='#b8742a', lid=CHESTNUT, slant=.32, open_=.42)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, RUST), (.4, CHESTNUT), (1, UMBER)]))


d.ear([(.62, .14, .56), (.96, .12, .48), (1.12, .04, .10), (1.10, -.02, -.36), (1.00, -.04, -.74)], (.32, .44, .50, .44, .20),
      [A(.4, -.2, 1), A(.8, -.1, .7), A(1, -.1, .2), A(1, -.1, 0), A(1, -.1, 0)], ear, cup=-.24, t=.085, soft=dict(w=.40, z=.28, gain=1.0, amp=1.2, axis=(1, 0, 0), most=42))
d.collar(k=.62, width=.12, thick=.026, tag=.125)
d.tail([(0, .40, .80), (0, .62, .86), (0, .80, .98), (0, .94, 1.16), (0, .98, 1.38), (0, .86, 1.56)], (.10, .13, .17, .19, .16, .03),
       lambda t, v, c: t.paint(t.ramp(v, [(0, RUST), (1, FOX)])).paint(MILK, smoothstep(v + c.rag * .07, .70, .80)), n=5, soft=dict(w=.32, z=.30, gain=.9, amp=8, axis=(0, 0, 1), cycles=2, lag=.5, most=36))
H = d.H


def cloth(t, u, v):
    w, L = d.mantle_
    au = np.abs(u)
    t.paint(t.ramp(au, [(0, RED), (.55, RED), (1, RED_D)]))
    t.shade(.26, smoothstep(np.sin(t.z / L * 17 + 1), .2, 1) * smoothstep(au, .45, .9), '#4a0818')           # folds where it hangs
    e = np.minimum(np.minimum((1 - au) * w, (1 - v) * L), v * L)
    t.paint(BRASS_L, t.band(e, .075, .075, .005)).raise_(.012, t.band(e, .075, .075, .016))
    t.paint(BRASS, t.band(e, .165, .022, .004))
    R_ = .30
    pad, sun = SIGN((t.z - L * .52) / R_ * np.sign(t.x), (w * .60 - np.abs(t.x)) / R_)
    k = np.maximum(pad, sun)
    t.paint(BRASS_L, k).raise_(.009, k)
    t.light(.14, np.exp(-((au - .28) / .10) ** 2), '#ffb09a')


d.mantle(-.50, .66, 112, cloth, lift=.022, flare=.05, n=(20, 40), centre=.55)


# ---- the kingdom on his back: a toy tower of painted wood, two flags, and two of the small ones asleep beside it
TOP = lambda y: d.hit((0, y, 3), (0, 0, -1), 'body')[0] / H
yt = .17
z0 = TOP(yt)[2] + .020
at_ = d.h(0, yt, z0)


def stones(t):
    z, a_ = t.z / H, t.around()
    t.paint(t.ramp(z, [(0, SAND), (.5, CREAM), (.62, MILK)]))
    row = np.floor(z / .085)
    j = np.maximum(t.band(z % .085, .0, .010, .002), t.soft(.006 - np.abs(((a_ / H / .13 + (row % 2) * .5) % 1 - .5) * .13), .002)) * (np.abs(t.n[:, 2]) < .6)
    t.shade(.32, j, HOLLOW).raise_(-.008, j)
    fr = t.n[:, 1] < -.2
    door = np.where(z < .13, np.abs(t.x / H) - .055, np.hypot(t.x / H, z - .13) - .055)
    t.paint(BRASS, t.soft(.014 - door, .004) * fr).paint(CHESTNUT, t.soft(-door, .004) * fr)
    win = np.where(z < .36, np.maximum(np.abs(np.sin(np.arctan2(t.x, -t.y) * 2)) * .16 - .030, .30 - z), np.hypot(np.sin(np.arctan2(t.x, -t.y) * 2) * .16, z - .36) - .030)
    t.paint('#5a2a1e', t.soft(-win, .004))


g = lathe([(0, -.06), (.185, -.06), (.185, .02), (.165, .05), (.160, .40), (.195, .44), (.200, .52), (.170, .525), (.165, .47), (0, .47)], 40, 2, 180).scale(H)
g.p0 = g.v.copy()
d.ride(g.use('bone').surface('smooth').brush(stones).move(*at_), at=at_)
for i in range(7):                                                            # the battlements
    a_ = 2 * pi * (i + .5) / 7
    d.ride(block((.085 * H, .045 * H, .075 * H), bevel=.014 * H).rot(0, 0, math.degrees(a_)).move(sin(a_) * .182 * H, -cos(a_) * .182 * H, .555 * H).move(*at_).paint(MILK).use('bone').surface('smooth'), at=at_)


def roof(t):
    a_ = np.arctan2(t.x, t.y)
    t.paint(t.ramp(t.z / H, [(.5, RED_D), (.8, RED), (.95, RED_L)])).paint(CREAM, (np.abs((a_ / (pi / 4)) % 1 - .5) < .22) * 1.)


g = lathe([(0, .47), (.150, .48), (.158, .50), (.10, .66), (.035, .82), (.0, .86)], 32, 2, 180).scale(H)
g.p0 = g.v.copy()
d.ride(g.use('bone').surface('smooth').brush(roof).move(*at_), at=at_)
d.bone('kingdom', at_, at_ + A(0, 0, .3), 'body')


def flag(t, u, v):
    t.paint(t.ramp(v, [(0, RED_D), (.3, RED), (1, RED_L)]))
    pad, sun = SIGN(u * 1.15, (v - .42) * 2.4)
    t.paint(MILK, np.maximum(pad, sun))
    t.paint(MILK, t.soft(.035 - np.abs(v - .90), .01))


for name, x, y, z, hgt in (('flaga', 0, yt, z0 + .84, .34), ('flagb', 0, .56, TOP(.56)[2] + .0, .62)):
    P = d.h(x, y, z)
    d.ride(rod([P - A(0, 0, .04 * H), P + A(0, 0, hgt * H)], .014 * H, 10, 3).paint(BRASS).use('metal'), at=P if name == 'flagb' else at_)
    d.ride(ball(.028 * H, 14, 10).move(*(P + A(0, 0, hgt * H))).paint(BRASS_L).use('metal'), at=P if name == 'flagb' else at_)
    k = z + hgt - .13
    d.ribbon(name, [(x, y + .01, k), (x + .03, y + .13, k + .02), (x - .02, y + .26, k), (x + .03, y + .40, k + .02)], (.115, .115, .11, .10), flag, 'body', nrm=(1, 0, 0), n=3, thick=.008, soft=dict(w=.34, z=.26, gain=1.1, amp=9, axis=(0, 0, 1), cycles=2, lag=.9, most=50))
y1 = -.17
sleeper(d, (.05, y1, TOP(y1)[2] - .005), .205 * H, turn=38)
for q in (1,):                                                                # the other one sleeps on the slope of his flank
    P, n = d.hit(d.h(-3 * q, yt + .02, 1.6), (.94 * q, 0, -.34), 'body')
    sleeper(d, (-.20, yt + .20, TOP(yt + .2)[2] - .03), .185 * H, turn=-150, cols=(CHESTNUT, CREAM))
for q in (1, -1):                                                             # golden clasps that hold the mantle on the shoulders
    P, n = d.hit(d.h(q * 3, -.46 * d.a, .80), (-q, 0, 0), 'body')
    g = lathe([(0, -.02), (.10, -.02), (.112, .0), (.10, .018), (.05, .034), (0, .040)], 32, 2, 180).scale(H).rot(90, 0, 0)
    g.p0 = g.v.copy()

    def clasp(t):
        t.paint(t.ramp(t.z / H, [(-.1, BRASS_D), (0, BRASS), (.1, BRASS_L)]))
        pad, sun = SIGN(t.x / H / .098, (t.z / H + .03) / .098)
        t.paint('#7a2416', sun).raise_(-.008, sun)
    d.ride(g.brush(clasp).aim(P + n * .045 * H, (0, 0, 1), n).use('metal'), at=P)

d.rings(4, cols=('#fff0cf', '#ffd27a'), R=.42, w=.12)
d.ground(R=.95, w=.34, cols=('#fff0cf', '#e8a24a'))
d.ready({'body': dict(loc=(0, 0, -.035), rot=(3, 0, 0)), 'neck': (3, 0, 5), 'head': (0, 0, 10), 'chest': (0, 0, 2)},
        {'fl': (.03, -.16, 0), 'fr': (-.03, .02, 0), 'hl': (.03, .06, 0), 'hr': (-.03, -.08, 0)})
d.idle(99, look=8, wag=3, amp=11, breath=.014, twitch=60, pant=5)
d.shake(69, amp=7, low=.06, every=10, wide=1.4, down=10)
d.entrance(66, high=.26, start=.45)

# attack: he heaves himself up, comes down with both forepaws, and gives one bark that rolls over the field
F = {l: {} for l in FEET}
for l, q in (('fl', 1), ('fr', -1)):
    F[l] = {10: dict(w=1, g=(0, 0, 0)), 14: dict(w=0, c=(0, -.04, .08), p=25), 24: dict(w=0, c=(0, -.14 if q > 0 else -.04, .18 if q > 0 else .10), p=40), 28: dict(w=0, c=(0, -.14, .08), p=10, g=(0, 0, 0)),
            29: dict(g=(0, -.55, 0)), 32: dict(w=1, g=(0, -.55, 0), c=(0, 0, 0), p=0), 50: dict(w=1, g=(0, -.55, 0)), 54: dict(g=(0, -.27, .08)), 58: dict(g=(0, 0, 0))}
F['hl'] = {24: dict(g=(0, 0, 0)), 27: dict(g=(0, -.25, .05)), 30: dict(g=(0, -.50, 0)), 52: dict(g=(0, -.50, 0)), 56: dict(g=(0, -.24, .06)), 60: dict(g=(0, 0, 0))}
F['hr'] = {14: dict(g=(0, 0, 0)), 18: dict(g=(0, -.08, .05)), 22: dict(g=(0, -.14, 0)), 28: dict(g=(0, -.14, 0)), 31: dict(g=(0, -.34, .05)), 34: dict(g=(0, -.53, 0)), 55: dict(g=(0, -.53, 0)), 59: dict(g=(0, -.25, .06)), 63: dict(g=(0, 0, 0))}
d.play('attack', 78, {
    8: {'body': dict(loc=(0, .10, -.07), rot=(5, 0, 0)), 'neck': (8, 0, 0), 'head': (4, 0, 0)},
    16: {'body': dict(loc=(0, .06, .10), rot=(-18, 0, 0)), 'pelvis': (4, 0, 0), 'neck': (0, 0, 0), 'head': (8, 0, 0)},
    24: {'body': dict(loc=(0, -.06, .20), rot=(-30, 0, 3)), 'pelvis': (8, 0, 0), 'neck': (-4, 0, 0), 'head': (10, 0, 0), 'jaw': (14, 0, 0), 'chest': (-4, 0, 0)},
    32: {'body': dict(loc=(0, -.55, -.07), rot=(7, 0, 0)), 'pelvis': (0, 0, 0), 'neck': (8, 0, 0), 'head': (2, 0, 0), 'jaw': (0, 0, 0), 'chest': (2, 0, 0)},
    37: {'body': dict(loc=(0, -.60, -.02), rot=(-3, 0, 0)), 'neck': (-4, 0, 0), 'head': (-16, 0, 0), 'jaw': (30, 0, 0)},
    46: {'body': dict(loc=(0, -.55, -.02), rot=(-1, 0, 0)), 'neck': (0, 0, 0), 'head': (-8, 0, 0), 'jaw': (16, 0, 0)},
    56: {'body': dict(loc=(0, -.24, -.02), rot=(1, 0, 0)), 'neck': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0)},
    66: {'body': dict(loc=(0, .02, -.02), rot=(0, 0, 0)), 'neck': (2, 0, 0)}}, F,
    bark=[35], burst=[(32, 0, -1.10, 1.5)], far=3.6, wide=1.9, hit=34)

if __name__ == '__main__':
    d.finish(card=dict(clip='attack', frame=37, yaw=48, pitch=12, zoom=1.12, shift=(-0.071, -0.076)))
