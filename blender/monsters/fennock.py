"""Fennock, Shepherd of Storms: a brown border collie, low in the grass, who circles before he strikes. Medium monster of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *

d = Dog('fennock', 'Fennock, Shepherd of Storms',
        dict(H=1.50, a=.60, D=.54, W=.215, tuck=.82, leg=.068, fx=.150, hx=.140, paw=.088, neck=(.27, .15), neckr=.185, neckb=1.1, s=.225, ml=.72, mw=.31, mh=.25, blunt=.82, cheek=.42, ex=.42, ez=.11, er=.155, thigh=.90, fang=.35,
             fluff=lambda d: ruff(d, ((.80, .30, .19, .09), (.64, .26, .16, .14)), wide=(0, .12, .20)) + breeches(d, 1.15) + [d.spike((q * .15, 3, z), (0, .5, -1), .13, .085, off=.35, frm=(0, -1, 0)) for q in (1, -1) for z in (.40, .30)],
             cheeks=lambda d: cheekfur(d, .95)),
        role='medium', attribute='WIND', type='Beast', level=5, atk=2200, defense=1800, accent='#ffd9a0', reach=3.0,
        lore='He was given a flock of forty and a sky full of thunder, and brought both home before dark. The clouds over the valley still move in one line, and turn when he whistles.')
BROWN, DEEP = '#7a3c22', '#54281a'


def body(t, c):
    r = c.rag * .035
    t.paint(t.ramp(c.back, [(-.3, CHESTNUT), (.4, BROWN), (1, DEEP)]))
    ring_ = smoothstep(.17 - np.abs(c.Y + .74 + .22 * (c.Z - .85)) + r * 1.5, -.03, .05) * smoothstep(c.Z, .40, .55)
    white = np.maximum.reduce([ring_, smoothstep(.33 - c.Z + r, -.03, .05), smoothstep(-c.Y - .80 + r, -.03, .06), c.under * (c.Y < .4),
                               smoothstep(-c.Y - .20 + r, -.04, .08) * smoothstep(.56 - c.Z + r, -.03, .05)])
    t.paint(t.ramp(c.Z, [(0, CREAM), (.35, MILK), (1, MILK)]), white)
    ticks, k = t.spots(.07, .008, 5, vary=.6)
    t.paint(CHESTNUT, ticks * (c.Z < .22) * (c.Z > .09) * .55)                                         # freckles on the white legs


def head(t, c):
    r = c.rag * .07
    t.paint(t.ramp(c.z, [(-.5, CHESTNUT), (.3, BROWN), (1, DEEP)]))
    blaze = .085 + .24 * smoothstep(-c.y, .80, 1.05) + .05 * smoothstep(c.z, .6, .9) - c.ax + r * .5
    muz = np.maximum(-c.y - 1.12 + r, -.40 - c.z + .3 * (c.y > -.4) * -1 + r)
    t.paint(MILK, smoothstep(np.maximum(blaze * (c.y < .6), muz), -.03, .05))
    ticks, k = t.spots(.045, .006, 7, vary=.6)
    t.paint(CHESTNUT, ticks * smoothstep(-c.y, 1.0, 1.1) * .6)
    t.paint(FOX, smoothstep(.09 - np.hypot(c.ax - .33, (c.z - .43) * 1.4) + r * .4, -.02, .03) * (c.y < 0) * .9)


d.coat(body, head)
d.eyes(iris='#c0803a', lid=BROWN, slant=.38, open_=.34)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, BROWN), (1, DEEP)]))
    q.paint('#d29a78', inner * .75 * smoothstep(.75 - np.abs(u) - .3 * v, 0, .15))


d.ear([(.44, .08, .64), (.62, .10, .98), (.78, .02, 1.24), (.90, -.22, 1.26), (.96, -.40, 1.06)], (.34, .38, .32, .26, .14),
      [A(.35, -1, .1), A(.35, -1, .1), A(.35, -.8, -.4), A(.2, -.3, -1), A(.2, .2, -1)], ear, cup=.20, t=.055)
d.collar(k=.60, width=.105, tag=.10)
d.tail([(0, .40, .76), (0, .60, .80), (0, .78, .66), (0, .92, .50), (0, 1.08, .42), (0, 1.26, .46)], (.055, .080, .110, .125, .100, .02),
       lambda t, v, c: t.paint(t.ramp(v, [(0, DEEP), (.6, BROWN)])).paint(MILK, smoothstep(v + c.rag * .07, .66, .76)), n=5, soft=dict(w=.36, z=.28, gain=1.0, amp=8, axis=(0, 0, 1), cycles=2, lag=.55, most=42))


def cloth(t, u, v):
    w, L = d.mantle_
    t.paint(t.ramp(v, [(0, RED_D), (.4, RED), (1, RED)]))
    hem = (1 - np.abs(u)) * w * .55
    e = np.minimum((1 - v) * L * .75, 9)
    t.paint(MILK, t.band(e, .045, .022, .004)).raise_(.005, t.band(e, .045, .022, .01))
    m, k = t.spots(.115, .015, 3, vary=.05, jitter=.25)
    t.paint(MILK, m * smoothstep(e, .08, .10))
    t.light(.15, np.exp(-((v - .35) / .15) ** 2), '#ffb09a')


# the kerchief: a triangle that points down his back
d.mantle(-.70, -.46, 74, cloth, lift=.020, flare=.02, hem=lambda u: .62 * (1 - abs(u)) ** .9)

d.rings(3)
d.ground()
for i in range(2):
    claw(d, f'fx_c{i + 1}', .72 - .14 * i, (0, -2.30 - .06 * i, .62), tilt=(-30, 150)[i], a=(10, 175), cols=('#fffaf0', '#ffe0ae', '#c98a4a'), al=.65)
d.ready({'body': dict(loc=(0, .02, -.075), rot=(4, 0, 0)), 'neck': (0, 0, 6), 'head': (-2, 0, 12), 'chest': (0, 0, 3), 'pelvis': (-3, 0, 0)}, {'fl': (.03, -.16, 0), 'fr': (-.02, .06, 0), 'hl': (.02, .08, 0), 'hr': (-.02, -.12, 0)})
d.idle(90, look=14, wag=2, amp=8, nod=3)
d.shake(63, amp=16)
d.entrance(63, high=.62, start=.70)
# attack: he runs a half circle round the rival, low like the wind, and comes in from the side
F = {l: {} for l in FEET}
path = lambda f: (.62 * math.sin(pi * np.clip((f - 6) / 22, 0, 1) * 1.0) , -1.12 * smoothstep(f, 8, 30))
for i, l in enumerate(FEET):                                                 # a real gallop: each paw stands, lifts and reaches ahead
    t0 = 6 + (0, 2, 4, 6)[i]
    F[l][t0] = dict(g=(0, 0, 0), w=1)
    f = t0
    for q in range(3):
        a_, b_ = f, f + 6
        x, y = path(min(b_ + 3, 31))
        x0, y0 = F[l][a_]['g'][:2]
        F[l][a_ + 3] = dict(g=((x + x0) / 2, (y + y0) / 2, .14), p=25 if l[0] == 'h' else -10)
        F[l][b_] = dict(g=(x, y, 0), p=0)
        F[l][b_ + 1] = dict(g=(x, y, 0), p=0)
        f = b_ + 1
    F[l].update({f + 1: dict(g=(x, y, 0)), 46 + i: dict(g=(x, y, 0)), 50 + i: dict(g=(x * .5, y * .5, .12)), 54 + i: dict(g=(0, 0, 0))})
K = {4: {'body': dict(loc=(0, .08, -.05), rot=(2, 0, 8)), 'neck': (4, 0, 0), 'head': (0, 0, -8)}}
for f, z, yaw, roll in ((10, .02, 30, 6), (15, -.05, 24, 9), (20, .03, -6, 4), (25, -.05, -34, -8)):
    x, y = path(f)
    K[f] = {'body': dict(loc=(x, y, z), rot=(3 if z < 0 else -5, roll, yaw)), 'neck': (2, 0, -yaw * .3), 'head': (-2, 0, -yaw * .35), 'jaw': (8, 0, 0)}
K |= {30: {'body': dict(loc=(.05, -1.30, .10), rot=(-9, 0, -20)), 'neck': (-6, 0, 10), 'head': (-6, 0, 10), 'jaw': (32, 0, 0)},
      34: {'body': dict(loc=(0, -1.28, -.05), rot=(7, 0, -6)), 'neck': (4, 0, 0), 'head': (0, 0, 0), 'jaw': (4, 0, 0)},
      44: {'body': dict(loc=(0, -1.12, -.03), rot=(0, 0, 0)), 'neck': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0)},
      54: {'body': dict(loc=(0, -.40, .03), rot=(1, 0, 0))}, 61: {'body': dict(loc=(0, .02, -.03), rot=(0, 0, 0))}}
d.play('attack', 69, K, F, burst=[(12, .2, -.2, .7), (31, 0, -1.75, 1.0)], hit=30,
       extra={f: {'fx_c1': dict(scale=a_), 'fx_c2': dict(scale=b_)} for f, a_, b_ in ((26, HIDDEN, HIDDEN), (27, .25, HIDDEN), (29, .8, .25), (31, 1.0, .9), (36, 1.08, 1.06), (40, HIDDEN, 1.08), (42, HIDDEN, HIDDEN))})

if __name__ == '__main__':
    d.finish(card=dict(clip='attack', frame=30, yaw=50, pitch=7, zoom=1.1))
