"""Bell of Silence: a great dark bell hangs from a bowed yoke of ivory over the middle of the table. It is cracked, and the light is inside. It swings once; the tone runs out as a ring.
  /opt/blender-venv/bin/python blender/props/deed_hush.py && node blender/props/undead_pack.mjs deed_hush 1024 .9706"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '../decks')]
from undead import *

NIGHT, STEEL, DUSK, GOLD0, GOLD, GOLD1 = '#141a26', '#26303f', '#4a5a72', '#7a5a2a', '#c49a50', '#f0d596'
L0, L1, L2, L3 = '#26406e', '#5f93d8', '#a9d0ff', '#eef7ff'
m = Token('deed_hush', 'Bell of Silence', accent=L1); m.budget = 9000
PZ, LIP = 3.55, 2.18
m.bone('root', (0, 0, PZ + .5), (0, 0, PZ + .9)); m.bone('yoke', (0, 0, PZ), (0, 0, PZ + .4), 'root'); m.bone('bell', (0, 0, PZ), (0, 0, PZ - .5), 'yoke'); m.bone('tongue', (0, 0, PZ - .5), (0, 0, PZ - 1.2), 'bell')
ZT = PZ - LIP + .1
for k in ('a', 'b', 'c', 'd'): m.bone('tone_' + k, (0, 0, ZT), (0, 0, ZT + .3))

OUT = spline([(.02, 0, -.20), (.30, 0, -.21), (.53, 0, -.31), (.64, 0, -.55), (.69, 0, -.95), (.78, 0, -1.40), (.96, 0, -1.80), (1.20, 0, -2.08), (1.27, 0, -2.18)], 2)[:, [0, 2]]
OUT = np.vstack([OUT, [(1.22, -2.235), (1.14, -2.20)]])
IN = np.array([(1.14, -2.20), (.90, -1.80), (.70, -1.35), (.61, -.95), (.55, -.60), (.40, -.40), (.02, -.36)])
JAG = lambda z: .125 * np.interp(z, [-2.2, -1.96, -1.74, -1.50, -1.24, -1.02, -.8], [-.4, .9, -.7, .9, -.5, .5, 0])
GAP = lambda z: np.interp(z, [-2.24, -1.9, -1.4, -1.05, -.80], [.125, .105, .080, .048, 0.])
A0 = -.30                                                                  # where the crack is: a little beside the middle of the front


def shell(prof, n, inside):
    """A bell with a crack: the wall is one sheet round the axis whose two ends stand apart where it is torn."""
    k = np.linspace(0, 1, n); near = lambda x: np.exp(-(x / .10) ** 2)
    V, p0 = [], []
    for r, z in prof:
        a = A0 + 2 * pi * k + (JAG(z) + GAP(z)) * near(k) + (JAG(z) - GAP(z)) * near(1 - k)
        V.append(np.stack([r * np.sin(a), -r * np.cos(a), np.full(n, PZ + z)], 1)); p0.append(np.stack([2 * pi * k, np.full(n, r), np.full(n, z)], 1))
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n - 1)]
    g = Geo(np.vstack(V), f, sharp=180); g.p0 = np.vstack(p0); c = 5 * n + n // 2 if not inside else 3 * n + n // 2; o = g.v[c] * [1, 1, 0]
    if (g.normals()[c] @ o > 0) == inside: g.f = [q[::-1] for q in g.f]
    return g


def bronze(t):
    z, a = t.z, t.x
    t.paint(t.ramp(z, [(-2.2, NIGHT), (-1.5, STEEL), (-.7, STEEL), (-.2, DUSK)])).light(.18, t.stripes(a, 2 * pi / 24, .10) * (z > -1.30) * (z < -.62), DUSK)
    for z0, w in ((-2.17, .13), (-1.93, .035), (-1.40, .045), (-.56, .045), (-.30, .030)):
        t.paint(t.ramp(np.abs(z - z0) / w, [(0, GOLD1), (.5, GOLD)]), t.band(z, z0, w)).raise_(.012, t.band(z, z0, w))
    b = t.band(z, -1.665, .36); t.paint(t.ramp(z, [(-1.84, BONE1), (-1.5, BONE3)]), b).raise_(.008, b)      # a belt of ivory; in it the tone itself, three waves that run together
    for q, c in ((0, NIGHT), (2 * pi / 3, L0), (4 * pi / 3, NIGHT)): t.paint(c, b * t.soft(.016 - np.abs(z + 1.665 - .105 * np.sin(a * 9 + q))))
    d = np.minimum(a, 2 * pi - a) * t.y; w = smoothstep(-z, .74, 1.0)                                           # the edges of the crack: bright metal, and the light on it
    t.paint(L1, .75 * w * np.exp(-(d / .075) ** 2)).paint(L3, w * t.soft(.022 - d)); t.paint(NIGHT, (1 - w) * (z < -.62) * t.soft(.006 - d))
    t.shade(.35, t.hollow, VIOLET)


m.add(dens(shell(OUT, 49, False).paint('#ffffff').use('metal').brush(bronze), 1.25), 'bell')
m.add(dens(shell(IN, 33, True).paint('#ffffff').use('glow:' + L1).brush(lambda t: t.paint(t.ramp(t.z, [(-2.2, L0), (-1.85, L1), (-1.3, L2), (-.6, L1)]))), .5), 'bell')
g = lathe([(1e-4, -.45), (.035, -.46), (.040, -1.45), (.10, -1.62), (.25, -1.86), (.29, -2.06), (.22, -2.26), (.08, -2.40), (1e-4, -2.42)], 18, 1, 180).move(0, 0, PZ)
m.add(dens(g.paint('#ffffff').use('glow:' + L2).brush(lambda t: t.paint(t.ramp(t.wz - PZ, [(-2.4, L2), (-1.9, L3), (-1.5, L2)]))), .6), 'tongue')

# the yoke that carries it, bowed like a pair of wings, and the ring they meet in
k = np.linspace(-1, 1, 27); P = np.stack([1.42 * k, 0 * k, PZ + .16 + .16 * np.exp(-(k / .3) ** 2) - .46 * np.abs(k) ** 1.7 + .30 * np.abs(k) ** 6], 1)
g = sweep(P, A(0, -1, 0), (.12 + .15 * np.exp(-(k / .34) ** 2)) * (1 - np.abs(k) ** 5) + .004, .13 * (1 - np.abs(k) ** 2.4) + .004, 0, 12, 0, True, .85)


def horn(t):
    L = t.z.max(); k = np.abs(t.z / L * 2 - 1); W = (.12 + .15 * np.exp(-(k / .34) ** 2)) * (1 - k ** 5) + .004; e = W - np.abs(t.x)
    t.paint(t.ramp(k, [(0, BONE1), (.5, BONE2), (1, BONE3)])).paint(GOLD, smoothstep(k, .80, .815)).paint(NIGHT, t.soft(.010 - np.abs(k - .79) * L / 2))
    t.paint(NIGHT, t.soft(.013 - np.abs(e - .058)) * (k < .72)).paint(GOLD, t.soft(.024 - e) * (k < .79)).shade(.45, t.hollow, PLUM)


m.add(dens(g.paint('#ffffff').use('bone').brush(horn), 1.2), 'yoke')
m.add(dens(ring(.17, .055, 20, 9, sharp=180).rot(90, 0, 90).move(0, 0, PZ - .06).paint('#ffffff').use('metal').brush(lambda t: t.paint(t.ramp(t.wz, [(PZ - .3, GOLD0), (PZ + .1, GOLD1)]))), .8), 'bell')
m.add(dens(ball((.20, .17, .20), 16, 10).move(0, 0, PZ + .13).paint('#ffffff').use('metal').brush(lambda t: (t.paint(STEEL), t.paint(GOLD, t.band(t.wz, PZ + .13, .05)))), .8), 'yoke')

# the tone: rings whose outer and inner edge run at their own speed; where the inner one catches up, the ring is gone
n = 60; a = np.linspace(0, 2 * pi, n, endpoint=False); U_ = np.stack([np.sin(a), -np.cos(a), 0 * a], 1)
for o, i, h in (('tone_a', 'tone_b', .035), ('tone_c', 'tone_d', .025)):
    g = _stitch([U_ * 1.05 + [0, 0, ZT], U_ + [0, 0, ZT + h], U_ * .95 + [0, 0, ZT], U_ + [0, 0, ZT - h]], True, 180) if '_stitch' in globals() else rings([U_ * 1.05 + [0, 0, ZT], U_ + [0, 0, ZT + h], U_ * .95 + [0, 0, ZT], U_ + [0, 0, ZT - h], U_ * 1.05 + [0, 0, ZT]])
    r = np.linalg.norm(g.v[:, :2], axis=1); w = np.clip((r - .95) / .10, 0, 1); weigh(g, **{o: w, i: 1 - w})
    m.parts.append(dens(g.paint('#ffffff').use('glow:' + L2).brush(lambda t: t.paint('#7fb4f2')), .15)); m.parts[-1].fx = False

HIT, L = 17, 39                                                            # 30 a second; the packer makes .55 s and 1.26 s of it
Z = 1e-4
K = {0: {'root': dict(scale=Z, loc=(0, 0, .9)), 'yoke': (0, 0, 0), 'bell': (0, 0, 0), 'tongue': (0, 0, 0)}, 7: {'root': dict(scale=1.04, loc=(0, 0, 0)), 'yoke': (0, 3, 0), 'bell': (0, 24, 0), 'tongue': (0, 6, 0)}, 10: {'root': dict(scale=1., loc=(0, 0, 0)), 'yoke': (0, 4, 0), 'bell': (0, 31, 0), 'tongue': (0, 10, 0)},
     HIT: {'yoke': (0, -4, 0), 'bell': (0, -25, 0), 'tongue': (0, -9, 0)}, 20: {'bell': (0, -29, 0), 'tongue': (0, 6, 0)}, 28: {'root': dict(scale=1., loc=(0, 0, 0)), 'yoke': (0, 1, 0), 'bell': (0, 9, 0), 'tongue': (0, -4, 0)}, 35: {'bell': (0, -3, 0)}, L: {'root': dict(scale=Z, loc=(0, 0, 1.1)), 'yoke': (0, 0, 0), 'bell': (0, 0, 0), 'tongue': (0, 0, 0)}}


def tone(o, i, t0, ks):
    """ks: (frame, radius outside, radius inside)"""
    for b, c, f_ in ((o, 1, 1 / 1.05), (i, 2, 1 / .95)):
        K.setdefault(0, {})[b] = dict(scale=(Z, Z, Z)); K.setdefault(t0 - 1, {})[b] = dict(scale=(Z, Z, Z))
        for k in ks: K.setdefault(k[0], {})[b] = dict(scale=(k[c] * f_, 1. if k is not ks[-1] else .02, k[c] * f_))   # y runs along the bone, upwards
        K.setdefault(ks[-1][0] + 1, {})[b] = dict(scale=(Z, Z, Z)); K.setdefault(L, {})[b] = dict(scale=(Z, Z, Z))


tone('tone_a', 'tone_b', HIT, [(HIT, 1.35, 1.15), (21, 2.8, 2.45), (26, 4.1, 3.85), (32, 5.0, 5.0)])
tone('tone_c', 'tone_d', HIT + 4, [(HIT + 4, 1.3, 1.15), (25, 2.3, 2.12), (30, 3.3, 3.18), (35, 4.0, 4.0)])
m.stance({})
m.move('work', L, K, step=1, hit=HIT)
m.move('idle', 1, {0: {}}, step=1)                                          # the kit wants one; the packer leaves it out
if __name__ == '__main__':
    m.finish(out=os.path.join(HERE, '../../build/props/deed_hush'), texture=1024, card=None, ao_tint='#2a2f55', ao=.4, soft=0)
