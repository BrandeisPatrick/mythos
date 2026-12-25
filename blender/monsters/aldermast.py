"""Aldermast, Elder of the Watch: a great dane, tall as a horse, in the short red mantle of the captain. Boss of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *

d = Dog('aldermast', 'Aldermast, Elder of the Watch',
        dict(H=2.35, a=.50, D=.50, W=.20, tuck=.62, leg=.066, fx=.150, hx=.140, paw=.082, neck=(.20, .36), neckr=.150, neckb=1.30, s=.202, prow=-.02, hip=.70, shag=.40, blunt=1.0, shoulder=1.10, thigh=.96, bone=1.05, drop=.02,
             ml=.90, mw=.41, mh=.36, mz=-.14, flew=.70, sw=.90, sh=.80, cheek=.34, brow=1.15, ex=.42, ez=.10, er=.150, nose=1.15, jaw=1.15, chin=.7, fang=.4),
        role='ace', attribute='LIGHT', type='Beast', level=8, atk=3000, defense=2500, accent='#ffd27a', reach=4.2,
        lore='Every guardian of the pack learned to stand from him, and none has yet learned to stand as still. When he barks, bells answer in towns that have never heard his name.')
DARK = '#38201a'


def body(t, c):
    r = c.rag * .02
    t.paint(t.ramp(c.back, [(-1, RUST), (0, FOX), (.35, SAND), (1, '#d9a262')]))
    t.paint(CHESTNUT, smoothstep(.055 - c.ax + r, -.04, .05) * c.top * .55)
    t.paint(MILK, smoothstep(.095 - np.hypot(c.ax, (c.Z - .66) * .55) + r, -.02, .03) * (c.Y < -.7))          # the star on the chest
    t.paint(CREAM, np.maximum(c.under * .8, smoothstep(c.Y, .75, 1.0) * smoothstep(t.n[:, 1], .2, .7) * .35))
    t.paint(DARK, smoothstep(.085 - c.Z + r, -.02, .03) * .85)                                               # dark toes
    rib = np.exp(-((c.Y - .05) / .30) ** 2) * np.exp(-((c.back - .50) / .22) ** 2)
    t.light(.10, rib)
    q = np.exp(-(((c.Y + .42 + .25 * (c.Z - .75)) / .030) ** 2)) * smoothstep(c.Z, .55, .65) * (1 - c.front) * (1 - c.top)
    t.shade(.28, q, HOLLOW)                                                                                  # the line behind the shoulder
    q = np.exp(-(((c.Y - .42 + .35 * (c.Z - .7)) / .032) ** 2)) * smoothstep(c.Z, .52, .62) * (1 - c.top)
    t.shade(.30, q, HOLLOW)


def head(t, c):
    r = c.rag * .07
    t.paint(t.ramp(c.z, [(-.5, FOX), (.4, SAND), (1, FOX)]))
    mask = np.maximum(-c.y - .84 - .35 * np.clip(c.z, -.1, .6) + r, .20 - np.hypot(c.ax - .44, c.z - .10) + r * .8 - 3 * (c.y > -.3))
    t.paint(DARK, smoothstep(mask, -.06, .10) * .94)
    t.paint(CREAM, np.clip(np.exp(-(((c.ax - .37) / .11) ** 2 + ((c.z - .43) / .07) ** 2)) * (c.y < 0), 0, 1) * .8)
    t.shade(.35, np.exp(-(c.x / .035) ** 2) * smoothstep(c.z, .1, .4) * (c.y < -.2), HOLLOW)
    grey = smoothstep(-c.y, 1.25, 1.6) * smoothstep(-c.z, .30, .45)                                           # an old dog's silver chin
    t.paint(CREAM, grey * .7)


d.coat(body, head, tufts=.45, headtufts=.2, lip='#1c0f0d')
d.eyes(iris='#d08a2a', lid=DARK, slant=.38, open_=.32)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, RUST), (.3, CHESTNUT), (.9, DARK)]))
    q.paint(CHESTNUT, inner * .4)


d.ear([(.50, .12, .62), (.84, .10, .80), (1.10, -.04, .50), (1.12, -.12, -.02), (1.02, -.16, -.40)], (.22, .32, .36, .32, .14),
      [A(.3, -.3, 1), A(.7, -.2, .8), A(1, -.15, .2), A(1, -.1, 0), A(1, -.1, 0)], ear, cup=-.22, t=.05,
      soft=dict(w=.42, z=.26, gain=1.1, amp=1.2, axis=(1, 0, 0), most=45))
d.collar(k=.56, width=.10, thick=.016, tag=.080, bosses=0)
d.tail([(0, .34, .80), (0, .50, .855), (0, .68, .74), (0, .76, .58), (0, .86, .48), (0, .97, .47)], (.050, .046, .036, .028, .022, .010),
       lambda t, v, c: t.paint(t.ramp(v, [(0, SAND), (.6, RUST), (1, DARK)])), n=5, soft=dict(w=.34, z=.30, gain=1.0, amp=7, axis=(0, 0, 1), cycles=2, lag=.55, most=42))


def cloth(t, u, v):
    w, L = d.mantle_
    au = np.abs(u)
    t.paint(t.ramp(au, [(0, RED), (.6, RED), (1, RED_D)]))
    t.shade(.30, smoothstep(t.noise(.35, 2, 2, on=(t.x, t.y, t.z), stretch=(1, 1, 3)), .1, .9), '#4a0818')
    e = np.minimum(np.minimum((1 - au) * w, (1 - v) * L), v * L * 1.0)                                        # metres to the nearest hem
    t.paint(BRASS_L, t.band(e, .055, .050, .004)).raise_(.010, t.band(e, .055, .050, .014))
    t.paint(BRASS, t.band(e, .125, .014, .004))
    x, z = np.abs(t.x) - w * .60, (t.z - L * .50)                                                            # the sign, large on either side; up is towards the back
    a_, b_ = z / .20, -x / .20                                                                             # a_: to the rear, b_: up
    pad = 1 - smoothstep(np.hypot(a_ / .46, (b_ + .26 - .20 * np.abs(a_)) / .32), .9, 1.02)
    for q, h_, r1, r2 in ((-.52, .20, .16, .21), (-.18, .44, .16, .23), (.18, .44, .16, .23), (.52, .20, .16, .21)):
        pad = np.maximum(pad, 1 - smoothstep(np.hypot((a_ - q) / r1, (b_ - h_) / r2), .9, 1.06))
    dd, an = np.hypot(a_, b_), np.arctan2(a_, b_)
    sun = t.band(dd, 1.06, .07, .02) + smoothstep(dd, 1.18, 1.2) * (1 - smoothstep(dd, 1.36, 1.38)) * (np.abs((an / (pi / 9)) % 1 - .5) < .22)
    k = np.clip(np.maximum(pad, sun), 0, 1)
    t.paint(BRASS_L, k).raise_(.008, k)
    t.light(.16, np.exp(-((au - .25) / .12) ** 2), '#ffb09a')


d.mantle(-.72, .40, 108, cloth, lift=.020, flare=.045, hem=lambda u: .16 * (1 - u * u) - .02)

d.rings(4, cols=('#fff0cf', '#ffd27a'), R=.42, w=.12)
d.ground(R=.80, w=.28, cols=('#fff0cf', '#e8a24a'))
d.ready({'body': dict(loc=(0, 0, -.015), rot=(-3, 0, 0)), 'neck': (-4, 0, 5), 'head': (8, 0, 9), 'chest': (0, 0, 2)},
        {'fl': (.02, -.12, 0), 'fr': (-.02, .02, 0), 'hl': (.02, .07, 0), 'hr': (-.02, -.09, 0)})
d.idle(99, look=8, wag=2, amp=8, breath=.010, twitch=60)
d.shake(69, amp=11, low=.06, every=10, wide=1.4, down=12)
d.entrance(66, high=.34, start=.50)

# attack: he rises on his hind legs like a horse, comes down with both forepaws, and gives one bark that rolls over the field
F = {l: {} for l in FEET}
for l, q in (('fl', 1), ('fr', -1)):
    F[l] = {10: dict(w=1, g=(0, 0, 0)), 14: dict(w=0, c=(0, -.04, .10), p=30), 24: dict(w=0, c=(0, -.14 if q > 0 else -.02, .24 if q > 0 else .14), p=45), 28: dict(w=0, c=(0, -.16, .10), p=10, g=(0, 0, 0)),
            29: dict(g=(0, -.62, 0)), 32: dict(w=1, g=(0, -.62, 0), c=(0, 0, 0), p=0), 50: dict(w=1, g=(0, -.62, 0)), 54: dict(g=(0, -.30, .10)), 58: dict(g=(0, 0, 0))}
F['hl'] = {24: dict(g=(0, 0, 0)), 27: dict(g=(0, -.28, .06)), 30: dict(g=(0, -.56, 0)), 52: dict(g=(0, -.56, 0)), 56: dict(g=(0, -.26, .07)), 60: dict(g=(0, 0, 0))}
F['hr'] = {14: dict(g=(0, 0, 0)), 18: dict(g=(0, -.12, .06)), 22: dict(g=(0, -.20, 0)), 28: dict(g=(0, -.20, 0)), 31: dict(g=(0, -.40, .06)), 34: dict(g=(0, -.60, 0)), 55: dict(g=(0, -.60, 0)), 59: dict(g=(0, -.28, .07)), 63: dict(g=(0, 0, 0))}
d.play('attack', 78, {
    8: {'body': dict(loc=(0, .10, -.09), rot=(5, 0, 0)), 'neck': (8, 0, 0), 'head': (4, 0, 0)},
    16: {'body': dict(loc=(0, .06, .16), rot=(-30, 0, 0)), 'pelvis': (6, 0, 0), 'neck': (6, 0, 0), 'head': (18, 0, 0)},
    24: {'body': dict(loc=(0, -.10, .30), rot=(-47, 0, 4)), 'pelvis': (12, 0, 0), 'neck': (8, 0, 0), 'head': (28, 0, 0), 'jaw': (8, 0, 0), 'chest': (-6, 0, 0)},
    32: {'body': dict(loc=(0, -.62, -.08), rot=(9, 0, 0)), 'pelvis': (0, 0, 0), 'neck': (14, 0, 0), 'head': (4, 0, 0), 'jaw': (0, 0, 0), 'chest': (2, 0, 0)},
    37: {'body': dict(loc=(0, -.68, -.02), rot=(-3, 0, 0)), 'neck': (8, 0, 0), 'head': (-16, 0, 0), 'jaw': (30, 0, 0)},
    46: {'body': dict(loc=(0, -.62, -.02), rot=(-1, 0, 0)), 'neck': (4, 0, 0), 'head': (-8, 0, 0), 'jaw': (16, 0, 0)},
    56: {'body': dict(loc=(0, -.26, -.02), rot=(1, 0, 0)), 'neck': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0)},
    66: {'body': dict(loc=(0, .02, -.02), rot=(0, 0, 0)), 'neck': (2, 0, 0)}}, F,
    bark=[35], burst=[(32, 0, -1.15, 1.5)], far=3.6, wide=1.9, hit=34)

if __name__ == '__main__':
    d.finish(card=dict(clip='attack', frame=22, yaw=62, pitch=4, zoom=1.17, shift=(-.068, .016)))
