"""Kinaro, Runner of the Red Scarf: a shiba with a curled tail and a scarf that never hangs still. Small monster of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *

d = Dog('kinaro', 'Kinaro, Runner of the Red Scarf',
        dict(H=1.04, a=.48, D=.60, W=.275, tuck=.98, leg=.100, fx=.185, hx=.185, paw=.135, neck=(.06, .40), neckr=.245, s=.41, ml=.28, mw=.32, mh=.23, mz=-.22, cheek=.54, ex=.44, ez=.05, er=.210, nose=.85, thigh=.92, brow=.6,
             fang=.35, fluff=lambda d: ruff(d, ((.82, .26, .24, .08), (.64, .20, .20, .12)), wide=(0, .15)), cheeks=lambda d: cheekfur(d, .8, ((-.16, -.12, -.40, .60, .62, .16), (-.20, -.48, -.80, .50, .54, .12)))),
        role='small', attribute='FIRE', type='Beast', level=4, atk=1800, defense=1200, accent='#ff7a4a', reach=2.7,
        lore='The scarf was a present from the last village it saved, and the one before that had given it the name. It is always one village ahead of its thanks.')


def body(t, c):
    r = c.rag * .03
    t.paint(t.ramp(c.back, [(-.6, FOX), (.2, RUST), (1, RUST)]))
    t.paint(CHESTNUT, smoothstep(.13 - c.ax + r * 2, -.05, .09) * c.top * .55)
    chest = smoothstep(np.minimum((-c.Y - .62) * 1.2, .175 - c.ax) + r, -.03, .05)
    belly = smoothstep(.17 - c.back + r * 2, -.04, .06) * (1 - c.leg)
    inner = np.maximum(smoothstep(-t.n[:, 0] * np.sign(t.wx), .05, .45), smoothstep(t.n[:, 1], .5, .85) * (c.Z < .32) * .9) * (c.Z < .60)
    sock = smoothstep(.12 - c.Z + r, -.03, .05)
    seat = smoothstep(t.n[:, 1], .55, .85) * smoothstep(c.Y, .8, .95) * (c.Z > .4)
    t.paint(MILK, np.maximum.reduce([chest, belly, inner, sock, seat]))


def head(t, c):
    r = c.rag * .07
    t.paint(t.ramp(c.z, [(-.4, FOX), (.3, RUST), (1, CHESTNUT)]))
    cheek = np.maximum(-.16 - c.z + .30 * np.clip(c.ax - .35, 0, 1) + r, 0)                         # the white cheeks of the breed
    low = smoothstep(-.12 - c.z + .34 * np.clip(c.ax - .4, 0, 1) - .10 * (c.y > .1) + r, -.03, .05)
    side = smoothstep(-c.y, .74, .9) * smoothstep(c.ax - .13 + r * .5 + .10 * (c.z < -.1), -.03, .05) * smoothstep(-.06 - c.z + r, -.05, .05)
    t.paint(MILK, np.maximum(low, side))
    t.paint(MILK, smoothstep(.12 - np.hypot(c.ax - .31, (c.z - .43) * 1.5) + r * .4, -.03, .04) * (c.y < 0))


d.coat(body, head)
d.eyes(iris='#7a3f16', lid=RUST, slant=.22, open_=.58)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, RUST), (1, CHESTNUT)]))
    q.paint(q.ramp(v, [(0, MILK), (.5, '#eeb596'), (1, '#c98068')]), inner * smoothstep(.70 - np.abs(u) * 1.05 - .2 * v, 0, .12))


d.ear([(.56, .02, .60), (.76, .0, .88), (.90, -.04, 1.12), (.96, -.06, 1.28)], (.38, .38, .28, .15), A(.40, -1, .1), ear, cup=.28, t=.065)
d.collar(k=.34, tag=.12)


def tail(t, v, c):
    a_ = np.arctan2(t.x, -t.y)
    t.paint(t.ramp(v, [(0, RUST), (.7, FOX), (1, FOX)]))
    t.paint(MILK, np.maximum(smoothstep(np.cos(a_) * d.tside + c.rag * .25, .15, .45), smoothstep(v + c.rag * .06, .84, .92)))


d.tside = 1
d.tail([(0, .34, .82), (0, .50, .94), (.01, .58, 1.12), (.03, .48, 1.28), (.05, .30, 1.28), (.07, .22, 1.13), (.08, .29, 1.03)], (.07, .10, .125, .13, .12, .085, .02), tail, n=4,
       soft=dict(w=.6, z=.32, gain=.7, amp=5, axis=(0, 0, 1), cycles=3, lag=.4, most=24))


def cloth(t, u, v):
    t.paint(t.ramp(v, [(0, RED_D), (.25, RED), (1, RED_L)]))
    t.shade(.28, smoothstep(np.sin(u * 5 + v * 4), .3, 1), '#4a0818')
    for a_, b_ in ((.80, .045), (.90, .045)):
        t.paint(MILK, t.soft(b_ / 2 - np.abs(v - a_), .008))
    t.shade(.4, np.exp(-((np.abs(u) - .93) / .06) ** 2), '#4a0818')


# the scarf: knotted behind the collar, two ends in the wind
K = d.collarF_(pi, .035, .03)
d.ride(ball(A(.085, .070, .060) * d.H, 22, 14).move(*K).paint(RED).brush(lambda t: t.shade(.4, smoothstep(np.sin(t.x * 60 + t.z * 40), .4, 1), '#4a0818')).use('cloth').surface('smooth'), at=K)
kx, ky, kz = K / d.H
par = 'neck'
d.ribbon('scarfa', [(kx + .02, ky, kz), (kx + .13, ky + .14, kz + .10), (kx + .22, ky + .34, kz + .08), (kx + .28, ky + .56, kz + .16), (kx + .36, ky + .80, kz + .10)], (.040, .075, .085, .09, .09), cloth, par)
d.ribbon('scarfb', [(kx - .02, ky, kz), (kx - .12, ky + .12, kz + .05), (kx - .22, ky + .28, kz + .00), (kx - .29, ky + .44, kz + .07), (kx - .37, ky + .60, kz + .02)], (.040, .070, .08, .085, .085), cloth, par, n=3)

# the sword: a big wooden spoon, carried across the jaws
M = d.at(0, -.70 - d.b['ml'] * .62, d.b['mz'] - d.b['mh'] + .01)
X = d.H


def wood(t):
    t.paint(t.ramp(t.x / X, [(-.7, CHESTNUT), (-.2, RUST), (.5, SAND), (1, SAND)]))
    st = t.noise(.05, 3, 2, stretch=(7, 1, 1))
    t.shade(.22, smoothstep(st, .2, .8), HOLLOW)
    for x in (-.50, -.43):
        t.paint(RED, t.band(t.x, x * X, .035 * X, .004))
    t.shade(.4, smoothstep(.115 - np.hypot((t.x / X - .72) * .72, t.z / X), 0, .03) * (t.n[:, 1] < -.2), HOLLOW)


g = fuse([tube([(-.60, 0, 0), (-.30, 0, .01), (.20, 0, 0), (.60, 0, 0)], [.034, .026, .024, .040], 14, 6), ball((.185, .050, .135), 22, 14).move(.72, 0, 0)], voxel=.013, smooth=3, tris=1500)
g.warp(lambda v: v + np.stack([0 * v[:, 0], -.10 * np.maximum(np.abs(v[:, 0]) - .2, 0) ** 1.5 * 0 + .055 * np.exp(-((v[:, 0] - .72) / .12) ** 2 - (v[:, 2] / .085) ** 2) * (v[:, 1] < 0), 0 * v[:, 0]], 1))
g.scale(X); g.p0 = g.v.copy()
d.add(g.use('bone').surface('smooth').brush(wood).rot(0, -9, 0).move(*M), 'head')

d.rings(3)
d.ground()
# three claw marks, one behind the other
for i, R_ in enumerate((.66, .54, .42)):
    claw(d, f'fx_c{i + 1}', R_, (.05, -2.30 - .04 * i, .62), tilt=-35)
d.ready({'body': dict(loc=(0, .02, -.02), rot=(-3, 0, 0)), 'neck': (-4, 0, 6), 'head': (4, -9, 10), 'jaw': (7, 0, 0)}, {'fl': (.03, -.06, 0), 'fr': (-.02, -.27, .31, 62), 'hl': (.04, .05, 0), 'hr': (-.04, -.06, 0)})
d.idle(84, look=12, wag=4, amp=8)
d.shake(63, amp=17)
d.entrance(63, high=.85, start=.80, bark=False)
# attack: two quick side bounds, then a high pounce with the claws first
F = {l: {} for l in FEET}
for l in FEET:
    k = 1 if l[0] == 'h' else 0
    F[l] = {3 + k: dict(g=(0, 0, 0), w=1), 6 + k: dict(g=(.22, -.10, .10)), 9 + k: dict(g=(.42, -.22, 0)), 11 + k: dict(g=(.42, -.22, 0)), 15 + k: dict(g=(0, -.40, .12)), 19 + k: dict(g=(-.40, -.55, 0)), 21 + k: dict(g=(-.40, -.55, 0), w=1, c=(0, 0, 0)),
            26: dict(w=0, c=(0, -.20 if k == 0 else .12, .20 if k == 0 else .06), p=40 if k == 0 else 30, g=(-.40, -.55, 0)), 31 + 3 * k: dict(g=(0, -1.30, 0)), 32 + 3 * k: dict(w=1, g=(0, -1.30, 0), c=(0, 0, 0), p=0),
            43 + 2 * (1 - k): dict(w=1, g=(0, -1.30, 0)), 49: dict(w=.2, c=(0, 0, .08), g=(0, -.7, .15)), 54 + 2 * (1 - k): dict(g=(0, 0, 0), w=1, c=(0, 0, 0))}
d.play('attack', 66, {
    5: {'body': dict(loc=(.10, -.02, -.04), rot=(2, 8, -8)), 'head': (0, 0, 6)},
    10: {'body': dict(loc=(.42, -.20, -.09), rot=(3, 10, 14)), 'neck': (4, 0, -8), 'head': (4, 0, -6)},
    15: {'body': dict(loc=(.02, -.38, .06), rot=(0, -6, 4)), 'head': (0, 0, 0)},
    20: {'body': dict(loc=(-.40, -.52, -.12), rot=(4, -10, -16)), 'neck': (4, 0, 10), 'head': (4, 0, 6)},
    26: {'body': dict(loc=(-.22, -.95, .52), rot=(-28, 0, -6)), 'neck': (10, 0, 20), 'head': (12, 0, 42), 'jaw': (0, 0, 0)},
    31: {'body': dict(loc=(0, -1.38, .02), rot=(12, 0, 4)), 'neck': (-2, 0, -20), 'head': (0, 0, -45), 'jaw': (0, 0, 0)},
    36: {'body': dict(loc=(0, -1.36, -.10), rot=(5, 0, 2)), 'neck': (-2, 0, -16), 'head': (0, 0, -34), 'jaw': (0, 0, 0)},
    43: {'body': dict(loc=(0, -1.28, -.06), rot=(0, 0, 0)), 'neck': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0)},
    49: {'body': dict(loc=(0, -.65, .26), rot=(4, 0, 0))}, 56: {'body': dict(loc=(0, .03, -.06), rot=(-1, 0, 0)), 'neck': (3, 0, 0)}}, F,
    burst=[(32, 0, -1.6, .9)], hit=30, extra={f: {f'fx_c{i + 1}': dict(scale=q, loc=(0, -.12 * k_, -.10 * k_)) for i in (0,)} for f, q, k_ in ((26, HIDDEN, 0), (27, .25, 0), (30, 1.0, 1), (35, 1.10, 2), (40, (HIDDEN,) * 3, 2.4))}
    | {f: {f'fx_c2': dict(scale=q), 'fx_c3': dict(scale=q)} for f, q in ((28, HIDDEN), (29, .25), (32, 1.0), (37, 1.08), (42, HIDDEN))})

if __name__ == '__main__':
    d.finish(card=dict(clip='attack', frame=26, yaw=40, pitch=5, zoom=1.23, shift=(-0.008, 0.023)))
