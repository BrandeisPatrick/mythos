"""Barrowick, Shield of the Doorstep: a corgi, long and low, with fox ears and a round shield on its back. Small monster of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *



def fluff(d):
    return ruff(d, ((.86, .30, .26, .10), (.66, .24, .22, .14)), wide=(0, .17))


def cheeks(d):
    return cheekfur(d, .8, ((-.16, -.12, -.40, .60, .62, .16), (-.20, -.48, -.80, .50, .54, .12)))


d = Dog('barrowick', 'Barrowick, Shield of the Doorstep',
        dict(H=1.02, a=.56, D=.70, W=.315, tuck=1.0, leg=.115, fx=.20, hx=.20, paw=.150, neck=(.07, .40), neckr=.27, s=.415, ml=.30, mw=.33, mh=.23, mz=-.22, cheek=.50, ex=.44, ez=.05, er=.215, nose=.85, thigh=.95, brow=.6,
             fang=.35, fluff=fluff, cheeks=cheeks),
        role='small', attribute='EARTH', type='Beast', level=3, atk=1300, defense=2000, accent='#ffb65a', reach=2.6,
        lore='The house it was born to guard is long gone, and it still sleeps across the doorstep. Nobody taller than a chair has ever got past it, and nobody taller has asked twice.')


def body(t, c):
    r = c.rag * .035
    t.paint(t.ramp(c.back, [(0, CHESTNUT), (.45, RUST), (1, FOX)]))
    t.paint(UMBER, smoothstep(c.top, .5, 1) * smoothstep(.12 - c.ax, 0, .1) * .22)
    white = np.maximum.reduce([smoothstep(s_, -.03, .05) for s_ in (
        -(c.Y + .80) * .7 + r - .10 * (c.Z - .7), .40 - c.Z + r, (.25 - np.abs(c.Y + .60)) * .5 - (c.Z - .62) * .6 + r)])      # chest, belly and legs
    collar = smoothstep(.10 - np.abs(c.Y + .72 + .10 * (c.Z - .8)) + r * 1.6, -.02, .05) * smoothstep(c.Z, .6, .7)                # the white ring round the neck
    haunch = smoothstep(.36 - np.hypot((c.Y - .72) * .62, c.Z - .62) + r, -.02, .05)
    w = np.maximum(white * (1 - haunch * (c.Z > .28)), collar)
    t.paint(t.ramp(c.Z, [(0, CREAM), (.35, MILK), (1, MILK)]), w)
    t.paint(CREAM, c.under * .5)
    b = np.abs(t.wy / d.H - .16)                                                                # the strap that carries the shield
    s_ = t.soft(.045 - b, .003) * (c.Z > .2) * (1 - c.leg)
    c.strap = s_
    t.paint(t.ramp(b, [(0, RED), (.030, RED), (.036, RED_D), (.05, RED_D)]), s_).raise_(.007, s_)


def head(t, c):
    r = c.rag * .07
    t.paint(t.ramp(c.z, [(-.5, RUST), (.3, FOX), (1, RUST)]))
    blaze = .10 + .16 * smoothstep(-c.y, .7, 1.1) + .10 * smoothstep(c.z, .5, .9) - c.ax + r * .5
    muzz = np.maximum(-c.y - .98 + .3 * (-c.z - .15) + r, -.36 - c.z + r + .1 * smoothstep(-c.y, .5, .9))
    t.paint(MILK, smoothstep(np.maximum(np.where(c.y < .95, blaze - .34 * smoothstep(c.y, -.1, .9), -1), muzz), -.03, .05))
    t.paint(MILK, smoothstep(.13 - np.hypot(c.ax - .36, (c.z - .50) * 1.2) + r * .5, -.03, .05) * (c.y < 0) * .75)          # brow marks


d.coat(body, head, lip=UMBER)
d.eyes(iris='#8a4a1a', lid=RUST, slant=.20, open_=.58)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, FOX), (.7, RUST), (1, UMBER)]))
    q.paint(q.ramp(v, [(0, MILK), (.35, '#eeb596'), (.9, '#c98068')]), inner * smoothstep(.72 - np.abs(u) * 1.05 - .25 * v, 0, .12))


d.ear([(.70, .06, .46), (1.00, .06, .80), (1.22, .08, 1.12), (1.32, .12, 1.40)], (.36, .46, .38, .20), A(.40, -1, .1), ear, cup=.30)
d.collar(k=.34, tag=.125)


def tail(t, v, c):
    t.paint(t.ramp(v, [(0, RUST), (.6, FOX), (1, FOX)])).paint(MILK, smoothstep(v + c.rag * .06, .66, .76))


C = d.tail([(0, .44, .84), (0, .60, .94), (0, .72, 1.06), (0, .78, 1.22), (0, .76, 1.36)], (.075, .10, .125, .10, .02), tail, n=3)
# the shield: a round, domed board of painted wood with a brass rim, strapped behind the shoulders
SP = d.h(0, .16, .995)
SR = .36


def shield(t):
    q = np.hypot(t.x, t.z) / SR
    t.paint(t.ramp(q, [(0, RED_L), (.5, RED), (1, RED_D)]))
    an = np.arctan2(t.x, t.z)
    ray = t.soft((np.abs((an / (pi / 4)) % 1 - .5) - .27) * q * SR, .006) * (q > .30) * (q < .80)
    t.paint(CREAM, ray).raise_(.004, ray)
    for a_ in (.26, .84):
        t.paint(BRASS, t.band(q * SR, a_ * SR, .018)).raise_(.006, t.band(q * SR, a_ * SR, .018, .008))
    t.light(.22, np.exp(-((t.z / SR - .35) / .22) ** 2) * (1 - ray))


pl = lathe([(0, .10), (.15, .092), (.27, .055), (.345, .0), (.345, -.02), (0, -.02)], 48, 5, 180).rot(90, 0, 0)
pl.p0 = pl.v.copy()
up = unit(A(0, -.06, 1))
s_ = d.add(pl.use('bone').surface('smooth').brush(shield).aim(SP + up * .035, (0, -1, 0), up), 'body')
d.add(ring(.345, .026, 56, 12).aim(SP + up * .035, up, (0, -1, 0)).paint(BRASS).use('metal'), 'body')
d.add(ball((.062, .062, .040), 24, 12).aim(SP + up * .145, up).paint(BRASS_L).use('metal'), 'body')

# the helmet: a saucepan from the kitchen, worn a little askew, its handle to the back
HP = d.at(.05, .02, .93)
S = d.s
ax = unit(A(.16, -.10, 1))


COP, COP_L, COP_D = '#c8703c', '#f2ad72', '#7c3a1e'


def pan(t):
    q = t.z / S
    t.paint(t.ramp(q, [(-.1, COP_D), (.12, COP), (.45, COP), (.62, COP_L)]))
    k = t.band(q, .03, .11, .01)
    t.paint(COP_L, k).raise_(.006, k)
    t.shade(.4, t.band(q, .11, .03, .01), '#4a1a10')
    t.light(.30, np.exp(-((q - .40) / .06) ** 2), '#ffd9a8')


o = HP - ax * .30 * S
g = lathe([(.56, -.01), (.66, -.03), (.68, .03), (.625, .09), (.61, .50), (.56, .60), (.40, .645), (0, .65)], 36, 3, 180).scale(S)
g.p0 = g.v.copy()
d.add(g.use('metal').surface('smooth').brush(pan).aim(o, ax, (0, -1, 0)), 'head')
g = tube([o + A(.06, .56, .16) * S, o + A(.10, .90, .22) * S, o + A(.16, 1.42, .40) * S, o + A(.17, 1.62, .47) * S], [(.10 * S, .05 * S), (.075 * S, .045 * S), (.115 * S, .055 * S), (.09 * S, .05 * S)], 14, 5, sharp=180)
d.add(g.paint(UMBER).use('bone').surface('smooth').brush(lambda t: t.paint(CHESTNUT).light(.2, t.n[:, 2] > .8)), 'head')

d.rings(3)
d.ground()
d.ready({'body': dict(loc=(0, .03, -.045), rot=(7, 0, 0)), 'neck': (-10, 0, 5), 'head': (-2, 9, 9), 'chest': (3, 0, 4), 'pelvis': (-4, 0, 0)},
        {'fl': (.05, -.17, 0), 'fr': (-.05, -.10, 0), 'hl': (.02, .05, 0), 'hr': (-.02, -.04, 0)})
d.idle(84, look=10, wag=4, amp=13)
d.shake(63, amp=17)
d.entrance(63, high=.55)
# attack: a low charge, a full turn in the air with the shield outward, and the shoulder goes in
F = d.flight(13, 26, (0, -1.35), tuck=(0, -.06, .06), back=(40, 52))
d.play('attack', 64, {
    8: {'body': dict(loc=(0, .16, -.10), rot=(4, 0, -14)), 'neck': (6, 0, 0), 'head': (6, 0, 12), 'chest': (0, 0, -8)},
    13: {'body': dict(loc=(0, .05, -.08), rot=(-6, 0, -20)), 'neck': (0, 0, 0), 'head': (0, 0, 10), 'chest': (0, 0, -8)},
    18: {'body': dict(loc=(0, -.62, .32), rot=(-4, -34, 110)), 'neck': (4, 0, 10), 'chest': (0, 0, 8)},
    23: {'body': dict(loc=(0, -1.22, .30), rot=(4, -22, 290)), 'neck': (0, 0, 10), 'chest': (0, 0, 10), 'jaw': (0, 0, 0)},
    27: {'body': dict(loc=(0, -1.55, -.05), rot=(6, 0, 360)), 'neck': (-10, 0, 0), 'head': (-8, 0, 0), 'chest': (0, 0, 0), 'jaw': (30, 0, 0)},
    34: {'body': dict(loc=(0, -1.48, -.04), rot=(3, 0, 360)), 'neck': (-8, 0, 0), 'head': (-4, 0, 0), 'jaw': (18, 0, 0)},
    40: {'body': dict(loc=(0, -1.36, -.07), rot=(0, 0, 360)), 'neck': (2, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0)},
    46: {'body': dict(loc=(0, -.62, .16), rot=(4, 0, 360)), 'neck': (0, 0, 0)},
    53: {'body': dict(loc=(0, .04, -.06), rot=(-2, 0, 360)), 'neck': (4, 0, 0)},
    64: {'body': dict(rot=(0, 0, 360))},
}, F, bark=[26], burst=[(26, 0, -1.7, 1.15)], far=1.3, wide=1.25, hit=27, wag=dict(amp=12, cycles=2))

if __name__ == '__main__':
    d.finish(card=dict(clip='attack', frame=27, yaw=38, pitch=14, zoom=1.33, shift=(-0.049, -0.025)))
