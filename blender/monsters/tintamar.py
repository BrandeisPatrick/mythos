"""Tintamar, the First Bell: an alarm that rang so hard that it cracked. A great bronze bell over a dial that lies on the ground, fire behind the cracks, two war hammers on its shoulders. To strike, the bell bursts and closes again."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('tintamar', 'Tintamar, the First Bell', H=3.0, role='medium', attribute='FIRE', type='Machine', level=6, atk=2500, defense=1700, accent='#ffb43c', range='melee', reach=3.8,
          lore='It was set for the morning of a battle that was called off. Nobody told it. It has rung in that morning every day since, and every day somebody loses.')
UP = A(0, 0, 1)
c.bone('body', (0, 0, .2), (0, 0, .8), 'root')
Z0 = .62                                                                  # the mouth of the bell
c.bone('bell', (0, 0, 2.55), (0, 0, 2.0), 'body')
c.bone('top', (0, 0, 2.5), (0, 0, 2.9), 'body')

# ---------------------------------------------------------------- the dial on the ground, in a toothed rim that turns
c.gear('rim', (0, 0, .20), UP, 1.58, 36, 'body', up=(0, -1, 0), thick=.20, bare=True, rim=1.9)


def floor_(t):
    r, a = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
    t.paint(t.ramp(r, [(.5, '#c9a25c'), (.9, ENAMEL), (1.4, '#fffaf0')]))
    t.paint(t.ramp(r, [(.0, '#fff0b0'), (.55, '#ffb04a'), (.95, ENAMEL)]), t.soft(.95 - r, .05))      # the fire of the bell lies on it
    for q in (1.02, 1.36):
        t.paint(BRASS, t.band(r, q, .03)).raise_(.008, t.band(r, q, .03))
    k = np.round(a / (np.pi / 30))
    t.paint(INK, t.soft(np.where(k % 5 == 0, .020, .009) - np.abs(a - k * np.pi / 30) * r) * t.band(r, 1.315, .05))
    h = np.round(a / (np.pi / 6)).astype(int) % 12
    da = a - np.round(a / (np.pi / 6)) * np.pi / 6
    u, v = r * np.sin(da), r * np.cos(da) - 1.17
    m = np.where(h % 3 == 0, t.soft((1 - np.abs(u) / .07 - np.abs(v) / .11) * .06), np.where(h % 3 == 1, t.soft(.018 - np.abs(u)), t.soft(.018 - np.abs(np.abs(u) - .045))) * t.soft(.085 - np.abs(v)))
    t.paint(INK, m).raise_(.004, m)


c.add(board(disc([(0, .03), (1.43, .03), (1.45, .0), (1.45, -.05), (0, -.05)], 72), (0, 0, .20), UP, (0, -1, 0)).use('bone').surface('smooth').brush(floor_), 'body')
for bn, kind, L_, h, w in (('hh', 'blade', 1.10, 10, 1.0), ('mm', 'blade', 1.46, 2, .85)):
    p = A(0, 0, .26 if bn == 'hh' else .31)
    c.bone(bn, p, p + UP * .15, 'body')
    c.axes[bn] = -UP
    c.add(board(hand(L_, kind, .04, w, eye=False).rot(y=30 * h), p, UP, (0, -1, 0)), bn)

# ---------------------------------------------------------------- the fire
c.bone('fire', (0, 0, 1.25), (0, 0, 1.6), 'body')


def ember(t):
    n = t.noise(.35, 3, 2, None, (1, 1, 1.8))
    t.paint(t.ramp(n + (1.6 - t.wz) * .5, [(-.9, '#e04a10'), (-.1, '#ff9a2a'), (.6, '#ffd060'), (1.1, '#fff4c8')]))


c.add(lathe([(0, .70), (.30, .72), (.62, .86), (.66, 1.10), (.56, 1.60), (.50, 1.95), (.30, 2.20), (0, 2.26)], 36, 3).use('glow:#ff9a30').surface('smooth').brush(ember), 'fire')

# ---------------------------------------------------------------- the bell in seven shards: every crack runs the same way on both of its sides
PO = [(1.16, 0.), (1.19, .04), (1.13, .12), (1.00, .28), (.90, .50), (.83, .80), (.78, 1.12), (.72, 1.36), (.58, 1.56), (.36, 1.68), (.12, 1.72)]
PI_ = [(1.06, 0.), (1.05, .04), (1.02, .12), (.90, .28), (.80, .50), (.73, .80), (.68, 1.12), (.62, 1.30), (.48, 1.46), (.28, 1.56), (.08, 1.60)]
prof_o, prof_i = spline(PO, 3), spline(PI_, 3)
NS = 7
rs = np.random.RandomState(11)
base = np.cumsum(rs.uniform(.75, 1.25, NS)); base = base / base[-1] * 2 * np.pi
zig = rs.uniform(-.21, .21, (NS, 9))
zig[:, -1] = 0


def crack(i, v):
    """Where crack i runs at the height v (0..1): a jagged line."""
    return base[i % NS] + 2 * np.pi * (i // NS) + np.interp(v, np.linspace(0, 1, 9), zig[i % NS])


def bronze(t):
    r, z, a = np.hypot(t.x, t.y), t.z - Z0, np.arctan2(t.x, -t.y)
    outside = smoothstep(t.n[:, 0] * t.x + t.n[:, 1] * t.y, .0, .1)
    v = t.noise(.6, 5, 2)
    t.paint(t.ramp(t.n[:, 2] * .8 + z * .25 + v * .15, [(-.8, '#24101a'), (.0, '#5a2a26'), (.7, '#965036'), (1.3, '#d98a60')]))
    for q, w in ((.10, .07), (.36, .035), (.44, .035), (1.22, .035), (1.30, .035)):
        k = t.band(z, q, w) * outside
        t.paint(BRASS, k).raise_(.012, k).light(.3, t.band(z, q + w * .2, w * .25) * outside)
    n = np.round(a / (np.pi / 12))                                        # the hours run round it in one row
    u = (a - n * np.pi / 12) * .80
    m = np.where(n % 2 == 0, t.soft((1 - np.abs(u) / .055 - np.abs(z - .84) / .125) * .05), t.soft(.012 - np.abs(u)) * t.soft(.075 - np.abs(z - .84))) * outside
    t.paint(BRASS_HI, m).raise_(.012, m)
    best = np.full(len(z), 9.)
    for i in range(NS):
        d = np.abs((a - crack(i, np.clip(z / 1.72, 0, 1)) + np.pi) % (2 * np.pi) - np.pi) * r
        best = np.minimum(best, d)
    t.paint(t.ramp(best, [(.0, '#ffe488'), (.030, '#ff9a24'), (.075, '#d8480e'), (.13, '#6a1c14')]), t.soft(.085 - best, .045))      # hot along the cracks
    t.paint('#ff9a30', (1 - outside) * .75)                               # inside it glows
    light(t, .86, '#5a1430', band=.04)


SH = []
M, A0 = len(prof_o), 9
for i in range(NS):
    grid = []
    for prof in (prof_o, prof_i):
        rows = []
        for (r, z) in prof:
            v = z / 1.72
            q0, q1 = crack(i, v) + .030 * (1 - .6 * v), crack(i + 1, v) - .030 * (1 - .6 * v)
            q = np.linspace(q0, q1, A0)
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
    ctr = d * .85 + A(0, 0, Z0 + .75)
    c.bone(bn, ctr, ctr + d * .3, 'bell')
    SH.append((bn, d, qm))
    c.add(fresh(g).use('metal').surface('smooth').brush(bronze), bn)

# ---------------------------------------------------------------- the crown, and two war hammers on long arms
c.add(fresh(lathe([(0, 2.24), (.20, 2.26), (.26, 2.32), (.24, 2.40), (.13, 2.46), (.11, 2.58), (.17, 2.62), (.17, 2.68), (.08, 2.74), (0, 2.76)], 28, 1, 45)).use('metal').surface('smooth').brush(brass), 'top')
c.add(hand(1.15, 'blade', .08, 1.0, eye=False).move(0, 0, 2.72), 'top')


def bow(t):
    brass(t)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#0b0e28'), (0, '#182046'), (1, '#3a5090')]), t.soft(.80 - np.abs(t.x) * 0 - t.z * 0) * t.soft(np.abs(t.n[:, 1]) - .35, .1))


HX = 1.52
c.add(tube([(0, 0, 2.52), (.50, 0, 2.66), (1.02, 0, 2.62), (HX, 0, 2.30), (HX + .34, 0, 1.92 + .5), (HX + .62, 0, 2.86)], [(.10, .12), (.095, .11), (.09, .105), (.085, .10), (.06, .07), (.003, .003)], 12, 7).use('metal').surface('smooth').brush(bow), 'top', mirror=True)      # the yoke runs out into two points
c.bone('ham.L', (HX, 0, 2.30), (HX, 0, 1.6), 'top')
c.add(tube([(HX, 0, 2.34), (HX, 0, 1.8), (HX, 0, 1.18)], [(.055, .065), (.05, .06), (.085, .10)], 10, 4).use('metal').surface('smooth').brush(brass), 'ham.L', mirror=True)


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
c.add(g.scale(1.22, 1.6, 1.6).move(HX + .06, 0, 1.12).use('metal').surface('smooth').brush(head), 'ham.L', mirror=True)

c.fx_ring('fx_ring', (0, 0, .05), (0, 0, 1), 1.9, .18, up=(0, -1, 0))
c.fx_ring('fx_boom', (0, 0, 1.3), (0, 0, 1), 1.6, .20, up=(0, -1, 0), marks=0)
c.fx_ring('fx_wall', (0, -2.0, 1.4), (0, -1, 0), 1.35, .16)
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


CLOSED = shards(.05)
L = 120
c.play('idle', L, c.ticks('mm', L, 6, 60), G({0: 0, L: 3}, 6), {0: {'hh': (0, 0, 0)}, L: {'hh': (0, 0, 0)}}, {f: {**sw(0, 3.0 * math.sin(2 * math.pi * 2 * f / L)), **hm(-4 - 4 * math.sin(2 * math.pi * 2 * f / L), -4 + 4 * math.sin(2 * math.pi * 2 * f / L))} for f in range(0, L + 1, 6)},
       {0: {**b(), **CLOSED, 'fire': dict(scale=1)}, 30: {'fire': dict(scale=1.03)}, 60: {**b(0, .03), 'fire': dict(scale=1)}, 90: {'fire': dict(scale=1.03)}, L: {**b(), **CLOSED, 'fire': dict(scale=1)}}, loop=True)

# left, right, and both at once: then it bursts
H, L = 48, 100
c.play('attack', L, c.run('mm', {0: 0, 44: 1080, 60: 1080, L: 1080}, 2), c.run('hh', {0: 0, 44: 90, 60: 90, L: 0}), G({0: 0, 20: -2, 48: 20, 64: 26, L: 30}, 2),
       {0: hm(-4), 8: hm(-34, -10), 13: hm(20, -30), 17: hm(-14, -38), 22: hm(-26, 20), 26: hm(-42, -16), 34: hm(-70, -70), 40: hm(-72, -72), 45: hm(24, 24), 50: hm(-18, -18), 62: hm(4), 74: hm(-10), 86: hm(-1), L: hm(-4)},
       {0: sw(), 13: sw(), 15: sw(0, 7), 19: sw(0, -3), 22: sw(0, 0), 24: sw(0, -7), 29: sw(0, 3), 34: sw(), L: sw()},
       {0: b(), 12: b(.05, .02), 26: b(-.25, .10), 38: b(-.55, .22, -6), 45: b(-1.15, .02, 5), H: b(-1.35, .02, 4), 62: b(-1.30, .03, 1), 80: b(-.40, .10, -2), 92: b(0, .01), L: b()},
       {0: CLOSED, 34: CLOSED, 42: shards(0), 45: CLOSED, H: shards(.55, .10, 22, 1.2), 53: shards(.95, .22, 46, 1.9), 62: shards(1.0, .20, 58, 1.8), 78: shards(.12, .02, 6), 82: shards(0), L: CLOSED},
       {0: {'fire': dict(scale=1)}, 40: {'fire': dict(scale=.86)}, H: {'fire': dict(scale=1.30)}, 56: {'fire': dict(scale=1.18)}, 82: {'fire': dict(scale=.98)}, L: {'fire': dict(scale=1)}},
       c.show('fx_boom', (H - 2, .4, (0, -1.3, 0)), (H + 6, 1.5, (0, -1.6, 0)), (H + 13, 1.9, (0, -1.7, 0)), (H + 18, .02, (0, -1.7, 0))),
       c.show('fx_hit', (H + 1, .3), (H + 7, 1.2), (H + 13, 1.5), (H + 18, .01)), c.show('fx_spark', (H, .3), (H + 7, 1.2), (H + 14, .5)), hit=H)

# it sets itself down over the fire, the hammers cross before it
c.play('defend', 66, c.run('mm', {0: 0, 12: -60, 48: -60, 66: 0}), {0: {'hh': (0, 0, 0)}, 66: {'hh': (0, 0, 0)}}, G({0: 0, 14: 3, 48: 12, 66: 15}, 3), {0: CLOSED, 66: CLOSED},
       {0: hm(-4), 13: {'ham.L': (-34, 8, -46), 'ham.R': (-34, -8, 46)}, 48: {'ham.L': (-34, 8, -46), 'ham.R': (-34, -8, 46)}, 66: hm(-4)},
       {f: dict(bell=dict(loc=(0, 0, z)), top=dict(loc=(0, 0, z)), fire=dict(scale=q)) for f, z, q in ((0, 0, 1), (12, -.33, .85), (48, -.33, .85), (58, .04, .97), (66, 0, 1))}, {0: b(), 66: b()},
       c.show('fx_wall', (11, .2), (16, 1.08), (19, 1.), (47, 1.), (53, .1)), guard=(15, 47))

# out of the dial on the ground the shards rise and close to a bell, and it rings
L = 96
far = {}
for i, (bn, q, a_) in enumerate(SH):
    f = 20 + 4 * i
    far = merge(far, {0: {bn: dict(loc=tuple(q * 1.5 + A(0, 0, -2.6)), rot=about(np.cross(UP, q), 150), scale=.002)}, f: {bn: dict(loc=tuple(q * 1.5 + A(0, 0, -2.6)), rot=about(np.cross(UP, q), 150), scale=.002)}, f + 10: {bn: dict(loc=tuple(q * .7 + A(0, 0, .35)), rot=about(np.cross(UP, q), 60), scale=1)}, f + 17: {bn: dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=1)}, L: {bn: dict(loc=(0, 0, 0), scale=1)}})
c.play('summon', L, c.run('mm', {0: -720, 60: 0, L: 0}, 2), {0: {'hh': (0, 0, 0)}, L: {'hh': (0, 0, 0)}}, G({0: -18, 62: 0, L: 0}, 2), far,
       {0: {**b(0, 3.0), 'fire': dict(scale=.05)}, 13: b(0, 0), 16: b(0, .05), 20: {**b(0, 0), 'fire': dict(scale=.05)}, 42: {'fire': dict(scale=.85)}, 66: {'fire': dict(scale=1.12)}, L: {**b(), 'fire': dict(scale=1)}},
       {0: hm(-4), 52: hm(-4), 61: hm(-62), 67: hm(22), 74: hm(-26), 84: hm(2), L: hm(-4)}, {0: sw(), 67: sw(), 70: sw(0, 5), 76: sw(0, -4), 84: sw(0, 2), L: sw()},
       c.show('fx_ring', (12, .3), (24, 1.1), (32, 1.4), (37, .02)), c.show('fx_boom', (67, .4), (77, 1.4), (84, 1.7), (89, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='attack', frame=48, yaw=28, pitch=8, zoom=1.1))
