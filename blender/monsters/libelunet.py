"""Libelunet, the barge of the sun: one black crescent of a hull, thin gold on its rail, and the sun for a cargo. No crew, no face, no oars."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('libelunet', 'Libelunet, Lamp of the Black River', deck='Egypt', role='medium', attribute='WATER', type='Machine', level=5, atk=2200, defense=1700, accent='#ffb347', range='ranged',
           lore='The ferrymen follow it at night. It has never told them that it is only following the ferry.')
Z = .95                                                                     # keel above the ground
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, 0, Z + .5), (0, -.5, Z + .5), 'root')
SC = A(0, .05, Z + 1.18); R = .61
m.bone('sun', SC, SC + A(0, 0, .4), 'body'); m.bone('disc', SC, SC + A(0, 0, .4), 'body')

# ---- the hull: rings of points along a crescent, prow at -y, tall and bent forward, stern rolled inwards
KEEL = spline(np.array([(0, -2.02, 2.86), (0, -2.30, 2.62), (0, -2.24, 2.02), (0, -1.90, 1.36), (0, -1.20, .82), (0, 0, .58), (0, 1.15, .80), (0, 1.76, 1.32), (0, 2.00, 1.96), (0, 1.84, 2.46), (0, 1.48, 2.50)], float), 8)
KEEL[:, 2] += Z - .15
n = len(KEEL); u = np.linspace(0, 1, n)
WB = np.interp(u, [0, .08, .18, .30, .42, .52, .62, .74, .84, .93, 1], [.0, .12, .19, .46, .76, .82, .74, .44, .20, .13, .0])      # half beam
DP = np.interp(u, [0, .08, .18, .30, .42, .52, .62, .74, .84, .93, 1], [.0, .12, .20, .34, .46, .50, .46, .34, .21, .14, .0])      # depth
WB, DP = (np.convolve(np.pad(q, 3, mode='edge'), np.ones(7) / 7, 'valid') for q in (WB, DP))
T = np.gradient(KEEL, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
N = np.stack([0 * u, -T[:, 2], T[:, 1]], 1); N *= np.sign(N[n // 2, 2])       # towards the deck
S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(KEEL, axis=0), axis=1))]); LEN = S[-1]
inner = smoothstep(WB, .16, .40)                                            # where the boat is wide it has a deck below the rail
sec = [('hull', a) for a in np.linspace(0, pi, 21)]
V, UV = [], []
for i in range(n):
    b, d = WB[i], DP[i]; ring_ = []
    for _, a in sec:                                                        # from the right rail round the keel to the left rail
        ring_.append((b * np.sign(cos(a)) * abs(cos(a)) ** .72, d * (1 - sin(a) ** .85), a / pi))
    dk = d * (1 - .42 * inner[i])
    for x_, z_, k_ in ((-.86, 1.0, 1.1), (-.80, 0, 1.2), (-.40, 0, 1.3), (0, 0, 1.4), (.40, 0, 1.5), (.80, 0, 1.6), (.86, 1.0, 1.7), (1., 1.0, 1.8)):
        ring_.append((b * x_, (d * (1.02 if z_ else 0) + (dk if not z_ else 0)) if z_ != 1.0 else d * 1.02, k_))
    V += [KEEL[i] + A(1, 0, 0) * x + N[i] * z for x, z, _ in ring_]; UV += [(k, 0, S[i]) for _, _, k in ring_]
c = len(ring_)
F = [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(n - 1) for j in range(c - 1)]
F += [tuple(range(c - 1))[::-1], tuple((n - 1) * c + j for j in range(c - 1))]
hull = Geo(V, F, mat='bone', sharp=50); hull.p0 = np.array(UV, float)
if (hull.normals()[(n // 2) * c + 10] @ A(0, 0, -1)) < 0:
    hull.f = [q[::-1] for q in hull.f]
hull.surface('smooth')


def wood(t):
    k, s = t.x, t.z; b = np.interp(s, S, WB); d = np.interp(s, S, DP)
    g = np.minimum(k, 1 - k) * (2.2 * b + 1.2 * d)                          # way down from the rail, metres
    out = k <= 1.04
    obsidian(t, .26 + .42 * t.n[:, 2] * (~out) + .30 * np.clip(1 - g / .5, 0, 1))
    f = g / .155; f = np.abs(f - np.floor(f) - .5); j = t.soft(.006 - (.5 - f) * .155) * out * t.soft(b - .24, .05); t.shade(.85, j, '#000000'); t.raise_(-.008, j)       # planks
    ridge(t, g - .055, .034, .014, out * 1.)                                # the rail, one line of gold from end to end
    mid = np.abs(s - LEN * .505); on = out * t.soft(1.05 - mid, .02) * t.soft(.085 - np.abs(g - .235))
    m_, sf = signs(t, s, g - .235 + .085 + 1.7, .17, 5, only=[0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]); gold(t, m_ * on, v=.45 + 0 * s); t.raise_(.010, sf * on)
    ends = np.maximum(t.soft(.40 - s, .02), t.soft(s - LEN + .40, .02)); gold(t, ends, v=.50 + .35 * t.n[:, 2])        # both ends are dipped in gold
    for e in (.52, LEN - .52):
        ridge(t, s - e, .030, .012)
    deck = (~out) * smoothstep(np.hypot(t.wx, t.wy - SC[1]), 1.45, .55); t.paint('#ff9a2e', deck * .75); t.light(.4, deck * deck, '#ffe9a0')


m.add(hull.brush(wood), 'body')

# ---- the sun, half sunk in the hull, before one great ring of gold
sb = ball(R, 32, 20); sb.col[:, :3] = ramp([(0, '#ff7f1a'), (.5, '#ffbe45'), (1, '#fff3c0')], (sb.v[:, 2] / R + 1) / 2)
m.add(sb.move(*SC).use('glow:#ffb347'), 'sun')
RR = .80
hoop = ring(RR, .052, 64, 10).rot(90, 0, 0)


def hoopart(t):
    gold(t, v=.50 + .28 * t.n[:, 2])


m.add(hoop.paint('#ffffff').use('metal').surface('smooth').brush(hoopart).move(*(SC + A(0, 0, .06))), 'disc')

# ---------------------------------------------------------------- effects
for i in range(3):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(1.05 + .25 * i, .70, .34, 44, i).move(0, 0, .5), f'fx_wave{i}')
    fxbone(m, f'fx_ring{i}'); m.add(sunring(.50 + .16 * i, .11).move(0, 0, .5), f'fx_ring{i}')
fxbone(m, 'fx_sun'); m.add(sunring(1.45, .20).move(0, 0, .5), 'fx_sun'); m.add(sunring(1.10, .07, al=.75).move(0, 0, .5), 'fx_sun')
fxbone(m, 'fx_shot'); g = ball(.40, 20, 14).paint('#fff0b8').use('fx'); g.col[:, 3] = .95; m.add(g.move(0, 0, .5), 'fx_shot'); g = ball(.62, 20, 14).paint('#ffb347').use('fx'); g.col[:, 3] = .35; m.add(g.move(0, 0, .5), 'fx_shot')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(14, .50, .036, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement: it rides on the air as on slow water
m.stance({'body': dict(rot=(-7, 4, -16), loc=(0, .10, .02))})
m.clip('idle', 110, {0: {}, 28: {'body': dict(loc=(0, 0, .09), rot=(3, -5, 1))}, 55: {'body': dict(loc=(0, 0, .02), rot=(6, 0, 3)), 'sun': dict(scale=1.06)}, 82: {'body': dict(loc=(0, 0, .09), rot=(2, 5, 1))}, 110: {}}, loop=True)
ATT, HIT = 70, 40
MO = SC + A(0, .1, .9); T_ = A(0, -6.2, 1.35)
REAR = {'body': dict(loc=(0, .65, .40), rot=(-17, -4, 16)), 'sun': dict(loc=(0, 0, .55), scale=1.25), 'disc': dict(loc=(0, 0, .40), scale=1.15)}
CAST = {'body': dict(loc=(0, .10, .05), rot=(15, -4, 16)), 'sun': dict(loc=(0, 0, .10), scale=.55), 'disc': dict(loc=(0, 0, .10), scale=1.25)}
fx = {}
show(fx, 'fx_shot', (27, .2, to(MO)), (30, 1.0, to(MO + A(0, -.6, .1))), (HIT, 1.1, to(T_)), (HIT + 3, 1.9, to(T_)), (HIT + 6, .03, to(T_)))
show(fx, 'fx_sun', (12, .2, to(SC + A(0, .55, 1.0))), (20, 1.0, to(SC + A(0, .55, 1.0))), (27, 1.15, to(SC + A(0, .4, 1.0))), (33, .03, to(SC + A(0, .2, .6))))
for i in range(3):
    show(fx, f'fx_ring{i}', (HIT + 2 * i, .4, to(T_)), (HIT + 5 + 2 * i, 1.3, to(T_)), (HIT + 12 + 2 * i, 1.9, to(T_)), (HIT + 15 + 2 * i, .03, to(T_)))
    show(fx, f'fx_wave{i}', (HIT + 1 + 2 * i, .4, to((0, T_[1], .02))), (HIT + 6 + 2 * i, 1.0, to((0, T_[1], .02))), (HIT + 14 + 2 * i, (1.4, 1.4, .5), to((0, T_[1], .02))), (HIT + 18 + 2 * i, (1.5, 1.5, .03), to((0, T_[1], .02))))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(T_)), (HIT + 7, 1.4, to(T_ + A(0, 0, .3))), (HIT + 15, 1.8, to(T_ - A(0, 0, .1))), (HIT + 19, .05, to(T_ - A(0, 0, .7))))
m.clip('attack', ATT, merged({16: REAR, 25: REAR, 32: CAST, 44: CAST}, fx), hit=HIT)
DEF, GA, GB = 60, 12, 45                                                    # broadside: the black hull is the shield, the sun lies behind it
SIDE = {'body': dict(loc=(0, .15, .10), rot=(7, -4, 100)), 'sun': dict(loc=(0, 0, -.18), scale=.85), 'disc': dict(loc=(0, 0, -.16), scale=.92)}
TILT = lambda a, y=.15: {**SIDE, 'body': dict(loc=(0, y, .16), rot=(7 + a, -4, 100))}
fx = {}; SPT = A(0, -1.85, 1.75)
show(fx, 'fx_sun', (GA - 2, .2, to(SPT)), (GA + 5, 1.0, to(SPT)), (GB - 2, 1.05, to(SPT)), (GB + 6, 1.35, to(SPT)), (GB + 7, .03, to(SPT)))
show(fx, 'fx_wave1', (8, .5, to((0, 0, .02))), (13, 1.2, to((0, 0, .02))), (21, (1.7, 1.7, .5), to((0, 0, .02))), (25, (1.9, 1.9, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: TILT(-14), 27: TILT(-14), 30: TILT(-24, .42), 37: TILT(-14), GB: TILT(-14)}, fx), guard=(GA, GB))
SUM = 62                                                                    # it comes sailing out of the dark, and the sun rises in it
FAR = {'body': dict(loc=(0, 3.4, -.05), rot=(5, -4, 14), scale=.05), 'sun': dict(scale=.10), 'disc': dict(scale=.6)}
COME = {'body': dict(loc=(0, 1.5, .10), rot=(-6, 4, 16)), 'sun': dict(scale=.25), 'disc': dict(scale=.8)}
DAWN = {'body': dict(loc=(0, 0, .12), rot=(-5, -4, 6)), 'sun': dict(loc=(0, 0, .22), scale=1.25), 'disc': dict(loc=(0, 0, .10), scale=1.10)}
fx = {}
show(fx, 'fx_wave0', (6, .5, to((0, 2.4, .02))), (14, 1.2, to((0, 1.5, .02))), (24, (1.7, 1.7, .5), to((0, .6, .02))), (28, (1.9, 1.9, .03), to((0, .3, .02))))
show(fx, 'fx_wave2', (18, .5, to((0, .6, .02))), (26, 1.2, to((0, .1, .02))), (36, (1.7, 1.7, .5), to((0, 0, .02))), (40, (1.9, 1.9, .03), to((0, 0, .02))))
show(fx, 'fx_sun', (26, .3, to(SC + A(0, .1, .2))), (35, 1.2, to(SC + A(0, .1, .3))), (45, 1.7, to(SC + A(0, .1, .3))), (49, .03, to(SC)))
m.clip('summon', SUM, merged({0: FAR, 4: FAR, 20: COME, 34: DAWN, 46: DAWN}, fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=42, pitch=-3, zoom=1.13), ao=0 if '--draft' in sys.argv else .5)
