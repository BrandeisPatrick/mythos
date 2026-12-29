"""Fennock, Shepherd of Storms: a brown border collie, low in the grass, who circles before he strikes. Medium monster of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *

d = Dog('fennock', 'Fennock, Shepherd of Storms',
        dict(H=1.46, a=.58, D=.58, W=.255, tuck=.95, leg=.088, fx=.180, hx=.170, paw=.118, neck=(.20, .20), neckr=.225, neckb=1.1, s=.305, ml=.52, mw=.32, mh=.25, mz=-.18, blunt=.84, cheek=.46, ex=.43, ez=.08, er=.185, thigh=.95, fang=.3, brow=.8,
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
    t.paint(MILK, smoothstep(np.maximum(np.where(c.y < .95, blaze - .34 * smoothstep(c.y, -.1, .9), -1), muz), -.03, .05))
    ticks, k = t.spots(.045, .006, 7, vary=.6)
    t.paint(CHESTNUT, ticks * smoothstep(-c.y, 1.0, 1.1) * .6)
    t.paint(FOX, smoothstep(.09 - np.hypot(c.ax - .33, (c.z - .43) * 1.4) + r * .4, -.02, .03) * (c.y < 0) * .9)


d.coat(body, head)
d.eyes(iris='#c0803a', lid=BROWN, slant=.26, open_=.50)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, BROWN), (1, DEEP)]))
    q.paint('#d29a78', inner * .75 * smoothstep(.75 - np.abs(u) - .3 * v, 0, .15))


d.ear([(.44, .08, .64), (.62, .10, .98), (.78, .02, 1.24), (.90, -.22, 1.26), (.96, -.40, 1.06)], (.34, .38, .32, .26, .14),
      [A(.35, -1, .1), A(.35, -1, .1), A(.35, -.8, -.4), A(.2, -.3, -1), A(.2, .2, -1)], ear, cup=.20, t=.055)
d.collar(k=.50, width=.105, tag=.105)
d.tail([(0, .40, .76), (0, .60, .80), (0, .78, .66), (0, .92, .50), (0, 1.08, .42), (0, 1.26, .46)], (.055, .080, .110, .125, .100, .02),
       lambda t, v, c: t.paint(t.ramp(v, [(0, DEEP), (.6, BROWN)])).paint(MILK, smoothstep(v + c.rag * .07, .66, .76)), n=5, soft=dict(w=.36, z=.28, gain=1.0, amp=8, axis=(0, 0, 1), cycles=2, lag=.55, most=42))


H = d.H
TOP = lambda x, y: d.hit((x * H, y * H, 3), (0, 0, -1), 'body')[0]


def quilt(t, u, v):
    """A patchwork blanket: large patches in the pack's colours, each a little puffed, with a red border."""
    w, L = d.mantle_
    e = np.minimum(np.minimum((1 - np.abs(u)) * w, (1 - v) * L), v * L)
    a_, b_ = t.x / (w * .40) + .5, t.z / (L / 4)
    i_, j_ = np.floor(a_), np.floor(b_)
    fa, fb = a_ - i_ - .5, b_ - j_ - .5
    n = ((i_ * 2 + j_ * 3) % 5).astype(int)
    C = np.array([rgb(q) for q in (CREAM, RED, FOX, MILK, CHESTNUT)], np.float32)
    t.paint(C[n])
    k = n == 3
    t.paint(RED, np.where(k, 1 - smoothstep(np.hypot(fa, fb), .20, .24), 0))                    # a round one here and there
    t.paint(CREAM, np.where(n == 1, 1 - smoothstep(np.abs(np.abs(fa) + np.abs(fb) - .26), .035, .06), 0))
    seam = np.maximum(np.abs(fa), np.abs(fb))
    t.shade(.42, smoothstep(seam, .43, .5), HOLLOW).raise_(.016, 1 - smoothstep(seam, .25, .5)).light(.12, 1 - smoothstep(seam, .0, .35))
    t.paint(RED, t.soft(.075 - e, .005)).raise_(.010, t.soft(.075 - e, .02))
    st = t.band(e, .040, .014, .004) * (np.abs((np.where(np.abs(u) * w > w - .076, t.z, t.x) / .085) % 1 - .5) < .28)
    t.paint(MILK, st)


d.mantle(-.56, .62, 92, quilt, lift=.024, flare=.035, thick=.014, n=(20, 34))
P = TOP(0, .02) + A(0, 0, .02) * H                                            # the toy lamb, sitting upright and wide awake
puffs = [ball((.125, .165, .115), 16, 12).move(0, .02, .11)] + [ball(.062, 10, 8).move(*q) for q in ((.09, -.07, .13), (-.09, -.07, .13), (.10, .06, .12), (-.10, .06, .12), (0, .15, .15), (.06, .13, .17), (-.06, .13, .17), (.05, 0, .20), (-.05, 0, .20), (0, -.09, .24), (0, .07, .21))]
g = fuse(puffs, voxel=.017, smooth=2, tris=1700).scale(H)
g.p0 = g.v.copy()
d.ride(g.rot(0, 0, 14).move(*P).paint(MILK).use('hair').surface('smooth').brush(lambda t: t.paint(MILK).shade(.45, t.hollow, HOLLOW)).tile(FUR, plain=True), at=P)
g = fuse([ball((.062, .070, .066), 16, 12).move(0, -.165, .225), ball((.042, .045, .036), 12, 8).move(0, -.215, .205), tube([(.05, -.150, .245), (.115, -.140, .235), (.150, -.135, .205)], [.022, .028, .012], 8, 3), tube([(-.05, -.150, .245), (-.115, -.140, .235), (-.150, -.135, .205)], [.022, .028, .012], 8, 3)], voxel=.010, smooth=2, tris=1000).scale(H)
g.p0 = g.v.copy()


def lamb(t):
    t.paint(UMBER)
    e = np.hypot(np.abs(t.x) / H - .036, t.z / H - .238) * (t.n[:, 1] < 0) + (t.n[:, 1] >= 0)
    t.paint(MILK, 1 - smoothstep(e, .014, .018)).paint(NOSE, 1 - smoothstep(e, .007, .011))


d.ride(g.rot(0, 0, 14).move(*P).paint(UMBER).use('hair').surface('smooth').brush(lamb).tile(FUR, plain=True), at=P)

d.rings(3)
d.ground()
for i in range(2):
    claw(d, f'fx_c{i + 1}', .72 - .14 * i, (0, -2.30 - .06 * i, .62), tilt=(-30, 150)[i], a=(10, 175), cols=('#fffaf0', '#ffe0ae', '#c98a4a'), al=.65)
d.ready({'body': dict(loc=(0, .05, -.11), rot=(10, 0, 0)), 'neck': (-8, 0, 6), 'head': (-4, 8, 12), 'chest': (4, 0, 3), 'pelvis': (-6, 0, 0)}, {'fl': (.04, -.24, 0), 'fr': (-.04, -.12, 0), 'hl': (.02, .06, 0), 'hr': (-.02, -.06, 0)})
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
    d.finish(card=dict(clip='attack', frame=30, yaw=50, pitch=11, zoom=1.09, shift=(-0.030, -0.030)))
