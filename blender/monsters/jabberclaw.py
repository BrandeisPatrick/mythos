"""Jabberclaw, Bell of the First Round: a boxing ring that has closed round its own bell. Canvas, four padded posts, twelve ropes, and over the canvas a bell of bronze under two
crossed arches. Its boast: whoever hears the first stroke is already between the ropes."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from sports_things import *

c = Thing('jabberclaw', 'Jabberclaw, Bell of the First Round', H=2.9, role='small', attribute='EARTH', level=3, atk=1300, defense=1900, accent='#f47b20', range='melee', reach=3.5,
          lore='The gym was sold, the lights went out, and nobody took the ring down. It still rings for the first round every night, and it has never had to ring for the second.')
c.bone('body', (0, 0, .30), (0, 0, .7), 'root')
B, PX, TOP = 1.20, 1.02, .46                                                 # half the platform, where the posts stand, height of the canvas


def skirt(t):
    lacquer(t)
    x = np.abs(t.n[:, 0]) > np.abs(t.n[:, 1])
    u = np.where(x, t.wy, t.wx)
    side = np.maximum(np.abs(t.n[:, 0]), np.abs(t.n[:, 1])) > .7
    k = np.cos(u / .15 * 2 * np.pi)
    t.shade(.35, smoothstep(k, .2, -.9) * side, LQ_LO).raise_(.010, k * side)
    e = t.soft(.058 - np.abs(((u / .30) % 1) - .5) * .30 * 1.0 - np.abs(t.wz - .21) * .55) * side
    ivory(t, e)
    gold(t, np.maximum(t.band(t.wz, .055, .035), t.band(t.wz, .365, .025)) * side)
    shine(t, .8)


def canvas(t):
    x, y = t.wx, t.wy
    r = np.hypot(x, y)
    n = t.noise(.07, 4, 2)
    t.paint(t.ramp(n * .2 + .5, [(0, '#c5b69e'), (1, IV_HI)])).raise_(.003, np.sin(x * 260) * np.sin(y * 260))
    lacquer(t, t.soft(.60 - r))
    gold(t, np.maximum(t.soft(.014 - np.abs(r - .60)), t.soft(.008 - np.abs(r - .645))))
    a = np.arctan2(x, -y)
    s = np.abs((a / (2 * np.pi) * 8) % 1 - .5) * 2
    gold(t, t.soft(.16 + .32 * np.clip(s - .5, 0, .5) * 2 - r))
    e = np.minimum(1.06 - np.abs(x), 1.06 - np.abs(y))
    lacquer(t, t.soft(.030 - np.abs(e - .02)))
    t.shade(.35, smoothstep(.16 - e, 0, .16), '#5a3a4a').shade(.4, t.hollow, '#3a2038')


put(c, firm(block((2 * B, 2 * B, .40), 1.03, .045, 2), 3).move(0, 0, .20), skirt, 'body', 'cloth')
put(c, firm(block((2 * B + .10, 2 * B + .10, .09), 1., .03, 2), 3).move(0, 0, .415), solid(gold), 'body', 'metal')
put(c, firm(block((2.26, 2.26, .05), 1., .014, 1), 3).move(0, 0, TOP + .003), canvas, 'body', 'cloth')

# ---------------------------------------------------------------- posts and pads
for i, (x, y) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
    col = lacquer if i % 2 == 0 else ivory
    at_ = A(x * PX, y * PX, 0)
    put(c, lathe([(0, TOP), (.115, TOP), (.12, TOP + .05), (.072, TOP + .10), (.066, 1.62), (.10, 1.66), (.105, 1.74), (.06, 1.80), (.0, 1.81)], 20, 1, 50).move(*at_), solid(gold), 'body', 'metal')
    q = -unit(A(x, y, 0))

    def pad(t, col=col):
        hide(t, *(((LQ_LO, LQ, LQ_HI),) if col is lacquer else ((IV_LO, IV, IV_HI),)))
        k = np.abs(((t.wz - .60) / .30) % 1 - .5) * .30
        t.shade(.6, t.soft(.008 - k), '#4a1810').raise_(.014, smoothstep(k, 0, .06))
        (ivory if col is lacquer else lacquer)(t, np.maximum(t.band(t.wz, .66, .035), t.band(t.wz, 1.49, .035)))
        light(t, .8, '#2a1030', .7, .10)
    g = tube([(0, 0, .58), (0, 0, .62), (0, 0, 1.08), (0, 0, 1.53), (0, 0, 1.57)], [(.13, .085), (.165, .115), (.165, .115), (.165, .115), (.13, .085)], 20, 3, cap='flat', up=tuple(q), sharp=60)
    put(c, g.move(*(at_ + q * .10)), pad, 'body', 'skin')

# ---------------------------------------------------------------- the ropes: three on every side, each side swings about its middle
SIDE = [((0, -1, 0), 'f'), ((1, 0, 0), 'l'), ((0, 1, 0), 'b'), ((-1, 0, 0), 'r')]


def rope(t):
    k = np.round((t.wz - .84) / .25)
    ivory(t)
    lacquer(t, (k == 1) * 1.)
    a = np.arctan2(t.wz - .84 - k * .25, np.where(np.abs(t.n[:, 0]) > np.abs(t.n[:, 1]), t.n[:, 0], t.n[:, 1]))
    u = np.where(np.abs(t.wx) > .99, t.wy, t.wx)
    w = np.abs((u / .075 + a / (2 * np.pi)) % 1 - .5) * 2
    t.shade(.5, smoothstep(w, .72, 1), '#4a2a38').raise_(.006, 1 - w)
    gold(t, t.soft(np.abs(u) - .80) * t.soft(.86 - np.abs(u)))
    light(t, .85, '#2a1038', .5, .08)


for n, s in SIDE:
    n = A(*n)
    e = np.cross((0, 0, 1), n)
    m0 = n * PX + A(0, 0, 1.09)
    c.bone('rope' + s, m0, m0 + n * .3, 'body')
    R_ = [tube([n * PX + e * u + A(0, 0, z) for u in np.linspace(-PX, PX, 19)], .036, 7, 1, sharp=180) for z in (.84, 1.09, 1.34)]
    g = fresh(join(R_))
    w = np.clip(1 - np.abs(g.v @ e) / (PX - .06), 0, 1) ** .9
    c.bend(g.use('cloth').surface('smooth').brush(rope), **{'rope' + s: w, 'body': 1 - w})

# ---------------------------------------------------------------- two crossed arches, the bell between them
for x, y in ((1, 1), (1, -1)):
    P = [A(x * PX, y * PX, 1.74), A(x * PX * 1.02, y * PX * 1.02, 2.10), A(x * .80, y * .80, 2.52), A(x * .40, y * .40, 2.76), A(0, 0, 2.83)]
    P = P + [p * A(-1, -1, 1) for p in P[-2::-1]]
    put(c, tube(P, [(.055, .070)] * 9, 8, 4, up=(x, -y, 0), sharp=60), lambda t: (lacquer(t), gold(t, t.soft(.030 - np.abs((t.z % .55) - .27))), shine(t, .9)), 'body', 'metal')
put(c, lathe([(0, 2.72), (.13, 2.73), (.17, 2.80), (.13, 2.90), (.05, 2.95), (.035, 3.06), (.075, 3.13), (.05, 3.21), (0, 3.24)], 28, 3, 180), solid(gold), 'body', 'metal')
HB = A(0, 0, 2.74)
c.bone('bell', HB, HB - A(0, 0, .5), 'body')


def bell(t):
    copper(t, lit=False)
    t.paint(t.ramp(t.n[:, 2] * .7 - t.n[:, 1] * .2, [(-.9, '#6a3a16'), (0, '#c98a3a'), (.9, '#ffdf9a')]))
    a, r = np.arctan2(t.wx, -t.wy), np.hypot(t.wx, t.wy)
    for z, w in ((1.70, .025), (1.76, .012), (2.18, .020), (2.23, .010)):
        t.paint(BRASS_HI, t.band(t.wz, z, w)).raise_(.008, t.band(t.wz, z, w))
    lacquer(t, t.band(t.wz, 1.90, .15))
    u = ((a / (2 * np.pi) * 12) % 1 - .5) * 2 * np.pi / 12 * r
    gold(t, t.soft(.055 - np.abs(u) * .9 - np.abs(t.wz - 1.90)))
    gold(t, np.maximum(t.band(t.wz, 1.815, .014), t.band(t.wz, 1.985, .014)))
    t.shade(.6, (t.n[:, 2] < -.2) * t.soft(.50 - r), '#2a0e08')
    light(t, .9, '#5a1a18', .7, .10)


put(c, lathe([(0, 2.42), (.40, 2.0), (.46, 1.70), (.50, 1.58), (.555, 1.54), (.60, 1.555), (.60, 1.60), (.53, 1.70), (.485, 1.88), (.455, 2.10), (.41, 2.28), (.30, 2.42), (.14, 2.49), (.09, 2.52), (.085, 2.62), (0, 2.66)], 52, 3, 60), bell, 'bell', 'metal')
c.bone('clapper', (0, 0, 2.30), (0, 0, 1.8), 'bell')
put(c, lathe([(0, 1.36), (.07, 1.37), (.115, 1.44), (.115, 1.51), (.06, 1.60), (.030, 1.70), (.028, 2.30), (0, 2.31)], 20, 2, 180), lambda t: t.paint(t.ramp(t.wz, [(1.36, '#fff6d8'), (1.6, '#ffce6a'), (1.9, '#c0701c')])), 'clapper', 'glow:#ffdc90')

# ---------------------------------------------------------------- light of the moves
HIT = A(0, -3.5, 1.0)
c.fx_ring('fx_hit', HIT, (0, -1, 0), 1.2, .24, marks=0)
c.fx_sparks('fx_spark', HIT, 1.4, 12, .14)
for i in range(2):
    c.fx_ring(f'fx_toll{i}', (0, 0, 1.75), (0, 0, 1), 1.0, .16, up=(0, -1, 0), marks=0)
c.fx_ring('fx_wall', (0, -1.75, 1.2), (0, -1, 0), 1.45, .2, marks=0)
c.fx_ring('fx_floor', (0, 0, .05), (0, 0, 1), 1.7, .2, up=(0, -1, 0), marks=0)
c.ready()
b = lambda y=0, z=0, x=0, r=0: {'body': dict(rot=(x, r, 0), loc=(0, y, z))}
swing = lambda k, q=1.9: merge({f: {'bell': (v, 0, 0)} for f, v in k.items()}, {f + 3: {'clapper': (-v * q * .5, 0, 0)} for f, v in k.items() if f < max(k)}, {0: {'clapper': (0, 0, 0)}, max(k): {'clapper': (0, 0, 0)}})
OUT = dict(f=A(0, -1, 0), l=A(1, 0, 0), b=A(0, 1, 0), r=A(-1, 0, 0))
ropes = lambda k, who='flbr': merge(*[{f: {'rope' + s: dict(loc=tuple(OUT[s] * v))} for f, v in k.items()} for s in who])
c.play('idle', 96, swing({0: 0, 12: 5, 36: -5, 60: 5, 84: -5, 96: 0}), ropes({0: 0, 24: .03, 48: 0, 72: .03, 96: 0}), {0: b(), 96: b()}, loop=True)
H, L = 32, 90
c.play('attack', L, {0: b(), 10: b(.10, -.02, -4), 15: b(.12, -.02, -5), 23: b(-1.1, 1.15, 14), 29: b(-1.78, .62, 38), H: b(-1.80, .05, 9), H + 4: b(-1.80, .16, 4), H + 8: b(-1.80, 0, 0), 60: b(-1.80), 70: b(-.9, .7, -8), 80: b(0, 0, 0), 84: b(0, .04), L: b()},
       ropes({0: 0, 12: -.32, 16: -.36, 26: .45, H: 1.25, H + 5: -.30, H + 11: .18, H + 17: -.08, 60: 0, L: 0}, 'f'), ropes({0: 0, 14: -.12, H: .25, H + 6: -.12, H + 12: .06, 60: 0, L: 0}, 'lbr'),
       swing({0: 0, 15: 30, 26: -34, H + 1: 38, H + 10: -34, H + 19: 26, H + 28: -16, 72: 9, L: 0}),
       c.show('fx_toll0', (H, .4, A(0, -1.8, 0)), (H + 14, 2.0, A(0, -1.8, 0)), (H + 18, (2.2, 2.2, .01), A(0, -1.8, 0))), c.show('fx_hit', (H, .3), (H + 7, 1.25), (H + 13, 1.6), (H + 18, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.25), (H + 17, .5)), hit=H)
# the ropes take the blow and give it back
c.play('defend', 64, {0: b(), 9: b(.05, -.03, -6), 44: b(.05, -.03, -6), 58: b(-.03), 64: b()}, ropes({0: 0, 9: .42, 13: .36, 24: .36, 27: -.10, 32: .44, 37: .34, 44: .36, 52: -.08, 58: .04, 64: 0}, 'f'), ropes({0: 0, 10: .14, 44: .14, 64: 0}, 'lbr'),
       swing({0: 0, 9: 14, 27: 14, 33: -12, 44: 8, 64: 0}), c.show('fx_wall', (9, .2), (15, 1.1), (18, 1.), (44, 1.), (50, .1)), guard=(12, 44))
L = 84
c.play('summon', L, {0: b(0, 5.6), 17: b(0, 0), 21: b(0, .16), 26: b(0, 0), L: b()}, ropes({0: .2, 17: .30, 23: -.22, 30: .14, 38: -.07, 48: 0, L: 0}), swing({0: 0, 17: 0, 25: 32, 35: -30, 45: 24, 55: -16, 66: 8, L: 0}),
       c.show('fx_floor', (17, .3), (28, 1.25), (36, 1.6), (41, .02)), c.show('fx_toll0', (28, .4), (42, 1.7), (47, (1.9, 1.9, .01))), c.show('fx_toll1', (38, .4), (52, 1.7), (57, (1.9, 1.9, .01))))
if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=10, zoom=1.07, shift=(-.029, -.072)))
