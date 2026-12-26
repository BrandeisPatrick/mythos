"""Tintamar, the First Bell: an alarm that rang so hard that it cracked. A great bronze bell over a dial that lies on the ground, fire behind the cracks, two war hammers on its shoulders. To strike, the bell bursts and closes again."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('tintamar', 'Tintamar, the First Bell', H=3.5, role='medium', attribute='FIRE', type='Machine', level=6, atk=2500, defense=1700, accent='#ffb43c', range='melee', reach=3.8,
          lore='It was set for the morning of a battle that was called off. Nobody told it. It has rung in that morning every day since, and every day somebody loses.')
UP = A(0, 0, 1)
c.bone('body', (0, 0, .2), (0, 0, .8), 'root')
K = 1.34                                                                  # the bell is the boast
Z0 = .50                                                                  # the mouth of the bell
c.bone('bell', (0, 0, 2.95), (0, 0, 2.2), 'body')
c.bone('top', (0, 0, 2.9), (0, 0, 3.3), 'body')

# ---------------------------------------------------------------- the dial on the ground, in a toothed rim that turns
c.gear('rim', (0, 0, .20), UP, 1.86, 44, 'body', up=(0, -1, 0), thick=.15, bare=True, rim=1.5)


def floor_(t):
    r, a = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
    t.paint(t.ramp(r, [(.7, '#c9a25c'), (1.3, ENAMEL), (1.7, '#fffaf0')]))
    t.paint(t.ramp(r, [(.0, '#fff0b0'), (.9, '#ffb04a'), (1.32, ENAMEL)]), t.soft(1.32 - r, .05))      # the fire of the bell lies on it
    for q in (1.36, 1.705):
        t.paint(BRASS, t.band(r, q, .03)).raise_(.008, t.band(r, q, .03))
    k = np.round(a / (np.pi / 30))
    t.paint(INK, t.soft(np.where(k % 5 == 0, .020, .009) - np.abs(a - k * np.pi / 30) * r) * t.band(r, 1.655, .05))
    h = np.round(a / (np.pi / 6)).astype(int) % 12
    da = a - np.round(a / (np.pi / 6)) * np.pi / 6
    u, v = r * np.sin(da), r * np.cos(da) - 1.52
    m = np.where(h % 3 == 0, t.soft((1 - np.abs(u) / .07 - np.abs(v) / .11) * .06), np.where(h % 3 == 1, t.soft(.018 - np.abs(u)), t.soft(.018 - np.abs(np.abs(u) - .045))) * t.soft(.085 - np.abs(v)))
    t.paint(INK, m).raise_(.004, m)


c.add(board(disc([(0, .03), (1.72, .03), (1.74, .0), (1.74, -.05), (0, -.05)], 72), (0, 0, .20), UP, (0, -1, 0)).use('bone').surface('smooth').brush(floor_), 'body')
for bn, kind, L_, h, w in (('hh', 'blade', 1.42, 10, .8), ('mm', 'blade', 1.74, 2, .7)):
    p = A(0, 0, .26 if bn == 'hh' else .31)
    c.bone(bn, p, p + UP * .15, 'body')
    c.axes[bn] = -UP
    c.add(board(hand(L_, kind, .04, w, eye=False).rot(y=30 * h), p, UP, (0, -1, 0)), bn)

# ---------------------------------------------------------------- the fire
c.bone('fire', (0, 0, 1.25), (0, 0, 1.6), 'body')


def ember(t):
    n = t.noise(.35, 3, 2, None, (1, 1, 1.8))
    t.paint(t.ramp(n + (1.6 - t.wz) * .5, [(-.9, '#d83c0c'), (-.1, '#f87a18'), (.6, '#ffae30'), (1.2, '#ffd870')]))


c.add(lathe([(r_ * K, Z0 + z_ * K) for r_, z_ in ((0, .0), (.60, .0), (.84, .05), (.84, .16), (.74, .40), (.62, .95), (.55, 1.28), (.36, 1.48), (0, 1.54))], 36, 3).use('glow:#ff9a30').surface('smooth').brush(ember), 'fire')

# ---------------------------------------------------------------- the bell in seven shards: every crack runs the same way on both of its sides
PO = [(1.16, 0.), (1.19, .04), (1.13, .12), (1.00, .28), (.90, .50), (.83, .80), (.78, 1.12), (.72, 1.36), (.58, 1.56), (.36, 1.68), (.12, 1.72)]
PI_ = [(1.06, 0.), (1.05, .04), (1.02, .12), (.90, .28), (.80, .50), (.73, .80), (.68, 1.12), (.62, 1.30), (.48, 1.46), (.28, 1.56), (.08, 1.60)]
prof_o, prof_i = spline(PO, 3) * K, spline(PI_, 3) * K
NS = 7
rs = np.random.RandomState(11)
base = np.cumsum(rs.uniform(.75, 1.25, NS)); base = base / base[-1] * 2 * np.pi; base += .42 - base[-1]      # the last one is THE crack, before and a little to its left
zig = rs.uniform(-.21, .21, (NS, 9))
zig[:, -1] = 0
zig[-1] = [.02, -.10, .11, -.06, .13, -.03, .07, .0, 0]


def crack(i, v):
    """Where crack i runs at the height v (0..1): a jagged line."""
    return base[i % NS] + 2 * np.pi * (i // NS) + np.interp(v, np.linspace(0, 1, 9), zig[i % NS])


def gap(i, v):
    """Half the width of a crack in metres: only one of them gapes, from the rim up to the shoulder."""
    return .125 * np.clip(1 - v / .80, 0, 1) ** .7 + .0012 if i % NS == NS - 1 else .0012


def bronze(t):
    r, z, a = np.hypot(t.x, t.y) / K, (t.z - Z0) / K, np.arctan2(t.x, -t.y)
    outside = smoothstep(t.n[:, 0] * t.x + t.n[:, 1] * t.y, .0, .1)
    v = t.noise(.6, 5, 2)
    t.paint(t.ramp(t.n[:, 2] * .8 + z * .25 + v * .15, [(-.8, '#1a0e16'), (.0, '#3e2420'), (.7, '#6e4628'), (1.3, '#b98848')]))
    for q, w in ((.10, .07), (.36, .035), (.44, .035), (1.22, .035), (1.30, .035)):
        k = t.band(z, q, w) * outside
        t.paint(BRASS, k).raise_(.012, k).light(.3, t.band(z, q + w * .2, w * .25) * outside)
    n = np.round(a / (np.pi / 12))                                        # the hours run round it in one row
    u = (a - n * np.pi / 12) * .80
    m = np.where(n % 2 == 0, t.soft((1 - np.abs(u) / .055 - np.abs(z - .84) / .125) * .05), t.soft(.012 - np.abs(u)) * t.soft(.075 - np.abs(z - .84))) * outside
    t.paint(BRASS_HI, m).raise_(.012, m)
    v = np.clip(z / 1.72, 0, 1)
    d = np.abs((a - crack(NS - 1, v) + np.pi) % (2 * np.pi) - np.pi) * r * K - gap(NS - 1, v)
    heat = np.clip(1.12 - v / .80, 0, 1)
    t.paint('#2a0c14', t.soft(.16 - d, .10) * heat * .7)
    t.paint(t.ramp(d, [(.0, '#fff0a0'), (.030, '#ffb43a'), (.075, '#f0640e'), (.13, '#8a2414')]), t.soft(.10 * heat + .004 - d, .03) * (heat > 0))      # hot along the one crack
    t.paint('#ff9a30', (1 - outside) * .75)                               # inside it glows
    light(t, .86, '#5a1430', band=.04)


SH = []
M, A0 = len(prof_o), 11
QS = A(0, .02, .125, .25, .375, .5, .625, .75, .875, .98, 1)                # two tight rows at each border keep a closed seam dark and thin
for i in range(NS):
    grid = []
    for prof in (prof_o, prof_i):
        rows = []
        for (r, z) in prof:
            v = z / 1.72
            v = v / K
            q0, q1 = crack(i, v) + gap(i, v) / max(r, .3), crack(i + 1, v) - gap(i + 1, v) / max(r, .3)
            q = q0 + (q1 - q0) * QS
            rows.append(np.stack([r * np.sin(q), -r * np.cos(q), np.full(A0, z + Z0)], 1))
        grid.append(np.array(rows))
    v = np.concatenate([g.reshape(-1, 3) for g in grid])
    ix = lambda s, m, k: s * M * A0 + m * A0 + k
    f = []
    for m in range(M - 1):
        for k in range(A0 - 1):
            f.append((ix(0, m, k), ix(0, m, k + 1), ix(0, m + 1, k + 1), ix(0, m + 1, k)))
            f.append((ix(1, m, k + 1), ix(1, m, k), ix(1, m + 1, k), ix(1, m + 1, k + 1)))
        f.append((ix(0, m, 0), ix(0, m + 1, 0), ix(1, m + 1, 0), ix(1, m, 0)))
        f.append((ix(0, m + 1, A0 - 1), ix(0, m, A0 - 1), ix(1, m, A0 - 1), ix(1, m + 1, A0 - 1)))
    for k in range(A0 - 1):
        f.append((ix(0, 0, k + 1), ix(0, 0, k), ix(1, 0, k), ix(1, 0, k + 1)))
        f.append((ix(0, M - 1, k), ix(0, M - 1, k + 1), ix(1, M - 1, k + 1), ix(1, M - 1, k)))
    g = Geo(v, f, sharp=40)
    n = g.normals()
    mid = A0 // 2 + (M // 2) * A0
    if n[mid] @ (v[mid] * [1, 1, 0]) < 0:
        g.f = [q[::-1] for q in g.f]
    qm = (crack(i, .4) + crack(i + 1, .4)) / 2
    d = A(math.sin(qm), -math.cos(qm), 0)
    bn = f'shard{i}'
    ctr = d * 1.1 + A(0, 0, Z0 + 1.0)
    c.bone(bn, ctr, ctr + d * .3, 'bell')
    SH.append((bn, d, qm))
    c.add(fresh(g).use('metal').surface('smooth').brush(bronze), bn)

# ---------------------------------------------------------------- the crown, and two war hammers on long arms
c.add(fresh(lathe([(0, 2.74), (.24, 2.76), (.30, 2.82), (.27, 2.90), (.15, 2.96), (.12, 3.04), (.17, 3.08), (.17, 3.14), (.08, 3.20), (0, 3.22)], 28, 1, 45)).use('metal').surface('smooth').brush(brass), 'top')
c.add(hand(.95, 'blade', .07, 1.0, eye=False).move(0, 0, 3.18), 'top')


def bow(t):
    brass(t)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#0b0e28'), (0, '#182046'), (1, '#3a5090')]), t.soft(.80 - np.abs(t.x) * 0 - t.z * 0) * t.soft(np.abs(t.n[:, 1]) - .35, .1))


HX = 1.86
c.add(tube([(0, 0, 3.02), (.65, 0, 3.12), (1.30, 0, 3.02), (HX, 0, 2.68), (HX + .30, 0, 2.76), (HX + .52, 0, 3.12)], [(.072, .09), (.068, .085), (.064, .08), (.06, .075), (.045, .055), (.003, .003)], 12, 7).use('metal').surface('smooth').brush(bow), 'top', mirror=True)      # the yoke runs out into two points
c.bone('ham.L', (HX, 0, 2.68), (HX, 0, 2.0), 'top')
c.add(tube([(HX, 0, 2.72), (HX, 0, 2.1), (HX, 0, 1.40)], [(.042, .052), (.040, .050), (.075, .09)], 10, 4).use('metal').surface('smooth').brush(brass), 'ham.L', mirror=True)


def head(t):
    steel(t)
    t.paint(t.ramp(t.x, [(-.5, STEEL_LO), (.0, STEEL), (.6, STEEL_HI)]))
    for q in (-.26, .10):
        b = t.band(t.x, q, .06)
        t.paint(BRASS, b).raise_(.010, b)
    q = np.abs(t.x + .08) / .07 + np.abs(t.z) / .10
    m = t.soft((1 - q) * .05) * smoothstep(np.abs(t.n[:, 1]), .6, .9)
    t.paint(BRASS_HI, m).raise_(.008, m)


sec = [(1, .45), (.45, 1), (-.45, 1), (-1, .45), (-1, -.45), (-.45, -1), (.45, -1), (1, -.45)]
g = fresh(tube([(-.40, 0, 0), (-.38, 0, 0), (-.28, 0, 0), (.12, 0, 0), (.22, 0, 0), (.72, 0, 0)], [(.17, .17), (.20, .20), (.20, .20), (.17, .17), (.15, .15), (.004, .004)], res=1, section=sec, cap='flat', sharp=35))      # a blunt face for the bell, a spike for the enemy
c.add(g.scale(1.22, 1.6, 1.6).move(HX + .06, 0, 1.32).use('metal').surface('smooth').brush(head), 'ham.L', mirror=True)

c.fx_ring('fx_ring', (0, 0, .05), (0, 0, 1), 2.1, .18, up=(0, -1, 0))
c.fx_ring('fx_boom', (0, 0, 1.6), (0, 0, 1), 1.9, .20, up=(0, -1, 0), marks=0)
c.fx_ring('fx_wall', (0, -2.3, 1.7), (0, -1, 0), 1.6, .16)
c.fx_ring('fx_hit', (0, -3.5, 1.3), (0, -1, 0), .9, .15)
c.fx_sparks('fx_spark', (0, -3.5, 1.3), 1.2, 11, .13)
c.ready()

# ================================================================ movement
G = lambda k, e=3: c.train(['rim'], k, e)
b = lambda y=0, z=0, x=0: {'body': dict(loc=(0, y, z), rot=(x, 0, 0))}
hm = lambda l, r=None: {'ham.L': (0, l, 0), 'ham.R': (0, -(l if r is None else r), 0)}      # + : in towards the bell
sw = lambda x=0, y=0: {'bell': (x, y, 0)}


def shards(d, up=0., turn=0., ahead=0.):
    """The bell opens: every shard flies d metres outwards, turns, and those in front fly further."""
    out = {}
    for i, (bn, q, a) in enumerate(SH):
        k = d * (.85 + .3 * ((i * 7) % 5) / 4)
        out[bn] = dict(loc=tuple(q * k + A(0, -ahead * max(-q[1] + .35, 0), up * (.6 + .8 * ((i * 3) % 4) / 3))), rot=about(np.cross(UP, q), turn * (1 if i % 2 else .6)))
    return out


CLOSED = shards(0)
L = 120
c.play('idle', L, c.ticks('mm', L, 6, 60), G({0: 0, L: 3}, 6), {0: {'hh': (0, 0, 0)}, L: {'hh': (0, 0, 0)}}, {f: {**sw(0, 3.0 * math.sin(2 * math.pi * 2 * f / L)), **hm(-40 - 3 * math.sin(2 * math.pi * f / L), -40 + 3 * math.sin(2 * math.pi * f / L))} for f in range(0, L + 1, 6)},
       {0: {**b(), **CLOSED, 'fire': dict(scale=1)}, 30: {'fire': dict(scale=1.03)}, 60: {**b(0, .03), 'fire': dict(scale=1)}, 90: {'fire': dict(scale=1.03)}, L: {**b(), **CLOSED, 'fire': dict(scale=1)}}, loop=True)

# left, right, and both at once: then it bursts
H, L = 48, 100
c.play('attack', L, c.run('mm', {0: 0, 44: 1080, 60: 1080, L: 1080}, 2), c.run('hh', {0: 0, 44: 90, 60: 90, L: 0}), G({0: 0, 20: -2, 48: 20, 64: 26, L: 30}, 2),
       {0: hm(-40), 8: hm(-56, -40), 13: hm(3, -46), 17: hm(-20, -56), 22: hm(-40, 3), 26: hm(-52, -20), 34: hm(-74, -74), 40: hm(-76, -76), 45: hm(4, 4), 50: hm(-40, -40), 56: hm(-78), 66: hm(-52), 74: hm(-30), 84: hm(-44), L: hm(-40)},
       {0: sw(), 13: sw(), 15: sw(0, 7), 19: sw(0, -3), 22: sw(0, 0), 24: sw(0, -7), 29: sw(0, 3), 34: sw(), L: sw()},
       {0: b(), 12: b(.05, .02), 26: b(-.25, .10), 38: b(-.55, .22, -6), 45: b(-1.15, .02, 5), H: b(-1.35, .02, 5), H + 5: b(-1.28, .06, -5), H + 13: b(-1.18, .03, 1), 78: b(-.45, .10, -2), 92: b(0, .01), L: b()},
       {0: CLOSED, 34: CLOSED, 42: shards(0), 45: CLOSED, 46: shards(.30, .04, 10, .5), 47: shards(.62, .10, 22, 1.1), H: shards(.88, .16, 34, 1.6), H + 4: shards(.98, .24, 60, 1.5), H + 9: shards(.94, .22, 84, 1.25), H + 16: shards(.70, .12, 60, .7), H + 22: shards(.24, .04, 18, .15), H + 26: shards(0), L: CLOSED},   # farthest at the blow: what is hit stops them, and they come home
       {0: {'fire': dict(scale=1)}, 40: {'fire': dict(scale=.86)}, H: {'fire': dict(scale=1.22)}, H + 3: {'fire': dict(scale=1.34)}, H + 12: {'fire': dict(scale=1.16)}, H + 26: {'fire': dict(scale=.94)}, L: {'fire': dict(scale=1)}},
       c.show('fx_boom', (H - 2, .4, (0, -1.3, 0)), (H + 5, 1.15, (0, -1.3, 0)), (H + 9, 1.3, (0, -1.2, 0)), (H + 13, .02, (0, -1.2, 0))),
       c.show('fx_hit', (H + 1, .3, (0, -2.2, 0)), (H + 7, 1.2, (0, -2.2, 0)), (H + 13, 1.5, (0, -2.2, 0)), (H + 18, .01, (0, -2.2, 0))), c.show('fx_spark', (H, .3, (0, -2.2, 0)), (H + 7, 1.2, (0, -2.2, 0)), (H + 14, .5, (0, -2.2, 0))), hit=H)

# it sets itself down over the fire, the hammers cross before it
c.play('defend', 66, c.run('mm', {0: 0, 12: -60, 48: -60, 66: 0}), {0: {'hh': (0, 0, 0)}, 66: {'hh': (0, 0, 0)}}, G({0: 0, 14: 3, 48: 12, 66: 15}, 3), {0: CLOSED, 66: CLOSED},
       {0: hm(-40), 13: {'ham.L': (-34, 8, -46), 'ham.R': (-34, -8, 46)}, 48: {'ham.L': (-34, 8, -46), 'ham.R': (-34, -8, 46)}, 66: hm(-40)},
       {f: dict(bell=dict(loc=(0, 0, z)), top=dict(loc=(0, 0, z)), fire=dict(scale=q)) for f, z, q in ((0, 0, 1), (12, -.24, .9), (48, -.24, .9), (58, .04, .97), (66, 0, 1))}, {0: b(), 66: b()},
       c.show('fx_wall', (11, .2), (16, 1.08), (19, 1.), (47, 1.), (53, .1)), guard=(15, 47))

# out of the dial on the ground the shards rise and close to a bell, and it rings
L = 96
far = {}
for i, (bn, q, a_) in enumerate(SH):
    f = 20 + 4 * i
    far = merge(far, {0: {bn: dict(loc=tuple(q * .3 + A(0, 0, -1.25)), rot=about(np.cross(UP, q), 150), scale=.002)}, f: {bn: dict(loc=tuple(q * .3 + A(0, 0, -1.25)), rot=about(np.cross(UP, q), 150), scale=.002)}, f + 10: {bn: dict(loc=tuple(q * .8 + A(0, 0, .45)), rot=about(np.cross(UP, q), 60), scale=1)}, f + 17: {bn: dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=1)}, L: {bn: dict(loc=(0, 0, 0), scale=1)}})
c.play('summon', L, c.run('mm', {0: -720, 60: 0, L: 0}, 2), {0: {'hh': (0, 0, 0)}, L: {'hh': (0, 0, 0)}}, G({0: -18, 62: 0, L: 0}, 2), far,
       {0: {**b(0, 3.0), 'fire': dict(scale=.05)}, 13: b(0, 0), 16: b(0, .05), 20: {**b(0, 0), 'fire': dict(scale=.05)}, 42: {'fire': dict(scale=.85)}, 66: {'fire': dict(scale=1.12)}, L: {**b(), 'fire': dict(scale=1)}},
       {0: hm(0), 52: hm(0), 61: hm(-62), 67: hm(4), 74: hm(-30), 86: hm(-44), L: hm(-40)}, {0: sw(), 67: sw(), 70: sw(0, 5), 76: sw(0, -4), 84: sw(0, 2), L: sw()},
       c.show('fx_ring', (12, .3), (24, 1.1), (32, 1.4), (37, .02)), c.show('fx_boom', (67, .4), (77, 1.4), (84, 1.7), (89, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=33, pitch=3, zoom=1.24, shift=(.066, -.014)))
