"""Delvern, Lamp of the Low Road: a dachshund, long as a tunnel, with a miner's lantern on its tail. Small monster of the Puppy deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *

d = Dog('delvern', 'Delvern, Lamp of the Low Road',
        dict(H=.98, a=.92, D=.70, W=.225, tuck=.84, leg=.082, fx=.150, hx=.145, paw=.108, neck=(.17, .36), neckr=.185, neckb=1.1, s=.275, ml=.82, mw=.29, mh=.235, blunt=.80, flew=.15, cheek=.36, sw=.92, ex=.42, ez=.12, er=.160, thigh=.84, fang=.35, shag=.55, prow=.06),
        role='small', attribute='EARTH', type='Beast', level=4, atk=1700, defense=1300, accent='#ffc65a', reach=2.8,
        lore='The mine closed the year the lamps went out, and one lamp disagreed. Whoever is lost under the hill still sees a small light ahead, walking no faster than they can follow.')


def tan(t, m):
    t.paint(SAND, m).paint(CREAM, m * .35)


def body(t, c):
    r = c.rag * .02
    t.paint(t.ramp(c.back, [(-.6, CHESTNUT), (0, CHESTNUT), (.6, '#7a3a22'), (1, '#6a3020')]))
    bows = smoothstep(.085 - np.hypot(c.ax - .105, (c.Z - .60) * .8) + r, -.02, .03) * (c.Y < -.7)          # the two tan marks on the chest
    legs = smoothstep(.27 - c.Z + r + .04 * c.front, -.03, .05)
    seat = smoothstep(.10 - np.hypot(c.ax, (c.Z - .66) * .7) + r, -.02, .03) * smoothstep(t.n[:, 1], .3, .6)
    tan(t, np.maximum.reduce([bows, legs, seat, c.under * .8]))


def head(t, c):
    r = c.rag * .05
    t.paint(t.ramp(c.z, [(-.5, CHESTNUT), (.4, '#7a3a22'), (1, '#6a3020')]))
    side = np.minimum(-.10 - c.z + .10 * smoothstep(-c.y, .9, 1.5) + r, -c.y - .30 + r)
    cheek = .22 - np.hypot(c.ax - .62, c.z + .28) + r
    tan(t, smoothstep(np.maximum(side, cheek), -.03, .05))
    tan(t, smoothstep(.10 - np.hypot(c.ax - .33, (c.z - .43) * 1.4) + r * .5, -.02, .03) * (c.y < 0))


d.coat(body, head, tufts=.6, headtufts=.3)
d.eyes(iris='#8a4a1c', lid='#6a3020', slant=.36, open_=.36)


def ear(q, u, v, inner):
    q.paint(q.ramp(v, [(0, '#6a3020'), (.6, CHESTNUT), (1, '#7a3a22')]))
    q.paint('#d29a78', inner * .5)


d.ear([(.52, .10, .50), (.82, .12, .52), (1.00, .06, .14), (1.02, .00, -.36), (.98, -.04, -.76)], (.22, .36, .45, .46, .34),
      [A(.3, -.2, 1), A(.7, -.1, .8), A(1, -.1, .2), A(1, -.1, 0), A(1, -.1, 0)], ear, cup=-.20, t=.05, soft=dict(w=.40, z=.24, gain=1.2, amp=1.5, axis=(1, 0, 0), most=55))
d.collar(k=.60)
C = d.tail([(0, .66, .80), (0, .86, .88), (0, 1.04, 1.02), (0, 1.14, 1.22), (0, 1.16, 1.44), (0, 1.09, 1.62), (0, .98, 1.70)], (.075, .062, .052, .044, .036, .030, .022),
           lambda t, v, c: t.paint(t.ramp(v, [(0, '#6a3020'), (1, CHESTNUT)])), n=5, soft=dict(w=.55, z=.30, gain=.8, amp=5, axis=(0, 0, 1), cycles=2, lag=.45, most=30))

# the lantern: a brass cap and foot, four bars, a warm light behind them, hung from the tip of the tail
P = C[-2]
H = d.H
d.bone('lamp', P, P - A(0, 0, .30 * H), d.tails[-1])
top = P - A(0, 0, .075 * H)
d.add(ring(.050 * H, .012 * H, 28, 10).rot(0, 90, 0).move(*(P - A(0, 0, .034 * H))).paint(BRASS_L).use('metal'), 'lamp')
L = lambda prof, col, mat: d.add(lathe([(r * H, z * H) for r, z in prof], 26, 3, 180).move(*top).paint(col).use(mat), 'lamp')
L([(0, .0), (.030, -.004), (.050, -.030), (.098, -.060), (.104, -.076), (.090, -.084), (0, -.084)], BRASS, 'metal')
L([(0, -.080), (.060, -.084), (.074, -.130), (.074, -.180), (.060, -.222), (0, -.226)], '#ffd98a', 'glow:#ffc65a')
L([(0, -.216), (.090, -.220), (.104, -.232), (.104, -.254), (.080, -.272), (0, -.274)], BRASS, 'metal')
for i in range(4):
    a_ = pi / 4 + i * pi / 2
    x, y = cos(a_) * .086 * H, sin(a_) * .086 * H
    d.add(rod([top + A(x, y, -.075 * H), top + A(x * 1.08, y * 1.08, -.155 * H), top + A(x, y, -.232 * H)], .010 * H, 8, 4).paint(BRASS_D).use('metal'), 'lamp')
d.soft.append(dict(bones=['lamp'], w=.42, z=.14, gain=1.3, amp=4, axis=(1, 0, 0), cycles=2, most=60))

d.rings(3, cols=('#fff0cf', '#ffc65a'))
d.ground()
d.ground(name='fx_h', R=.8)
d.ready({'body': dict(loc=(0, 0, -.015)), 'neck': (-6, 0, 6), 'head': (6, 0, 10), 'chest': (-2, 0, 4), 'pelvis': (0, 0, 5)}, {'fl': (.02, -.09, 0), 'fr': (-.02, .04, 0), 'hl': (.02, .05, 0), 'hr': (-.02, -.07, 0)})
d.idle(90, look=12, wag=2, amp=8)
d.shake(63, amp=18, down=10)
d.entrance(63, high=.50, start=.60)
# attack: nose first into the floor, a run under the field, and up again below the rival
F = {l: {13 + (4 if l[0] == 'h' else 0): dict(w=1, g=(0, 0, 0), c=(0, 0, 0), p=0), 17 + (4 if l[0] == 'h' else 0): dict(w=0, c=(0, .08 if l[0] == 'h' else .10, .05), p=30), 24: dict(g=(0, 0, 0)), 26: dict(g=(0, -1.25, 0)), 36: dict(w=0, c=(0, .06 if l[0] == 'h' else -.10, .06), p=20),
          40 + (3 if l[0] == 'h' else 0): dict(w=1, g=(0, -1.25, 0), c=(0, 0, 0), p=0), 50 + (0 if l[0] == 'h' else 2): dict(w=1, g=(0, -1.25, 0)), 55: dict(w=.15, g=(0, -.6, .1), c=(0, 0, .06)), 60 + (2 if l[0] == 'h' else 0): dict(w=1, g=(0, 0, 0), c=(0, 0, 0))} for l in FEET}
d.play('attack', 72, {
    7: {'body': dict(loc=(0, .14, -.07), rot=(-4, 0, 0)), 'neck': (4, 0, 0), 'head': (8, 0, 0)},
    13: {'body': dict(loc=(0, -.02, .24), rot=(18, 0, 0)), 'chest': (16, 0, 0), 'neck': (22, 0, 0), 'head': (12, 0, 0)},
    18: {'body': dict(loc=(0, -.42, -.22), rot=(56, 0, 0)), 'chest': (10, 0, 0), 'pelvis': (-10, 0, 0), 'neck': (10, 0, 0), 'head': (4, 0, 0)},
    23: {'body': dict(loc=(0, -.72, -1.95), rot=(50, 0, 0)), 'chest': (0, 0, 0), 'pelvis': (0, 0, 0), 'neck': (0, 0, 0), 'head': (0, 0, 0)},
    27: {'body': dict(loc=(0, -.85, -1.95), rot=(-50, 0, 0)), 'neck': (4, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0)},
    33: {'body': dict(loc=(0, -1.12, .28), rot=(-56, 0, 0)), 'chest': (-8, 0, 0), 'neck': (6, 0, 0), 'head': (10, 0, 0), 'jaw': (32, 0, 0)},
    36: {'body': dict(loc=(0, -1.22, .42), rot=(-40, 0, 0)), 'chest': (0, 0, 0), 'neck': (6, 0, 0), 'head': (10, 0, 0), 'jaw': (24, 0, 0)},
    42: {'body': dict(loc=(0, -1.27, -.08), rot=(5, 0, 0)), 'neck': (4, 0, 0), 'head': (2, 0, 0), 'jaw': (0, 0, 0)},
    49: {'body': dict(loc=(0, -1.22, -.05), rot=(-1, 0, 0)), 'neck': (-2, 0, 0), 'head': (0, 0, 0)},
    55: {'body': dict(loc=(0, -.60, .16), rot=(3, 0, 0)), 'neck': (0, 0, 0)}, 62: {'body': dict(loc=(0, .03, -.05), rot=(-1, 0, 0)), 'neck': (3, 0, 0)}}, F,
    burst=[(16, 0, -1.35, .85), (30, 0, -1.55, 1.15, 'fx_h')], bark=[32], far=1.6, wide=1.2, ringz=.3, hit=33)

if __name__ == '__main__':
    d.finish(card=dict(clip='attack', frame=34, yaw=48, pitch=6, zoom=1.12, shift=(-.06, -.029)))
