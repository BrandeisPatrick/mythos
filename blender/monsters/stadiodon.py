"""Stadiodon, the Home Ground: a stadium that floats like a crown, and nothing else. A lit arcade outside, two tiers of seats inside, real turf, eight roof petals as the
points of the crown, four masts bent over the pitch, and between their floodlights the ball of light the whole ground is waiting for."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('stadiodon', 'Stadiodon, the Home Ground', H=4.6, role='ace', attribute='EARTH', type='Machine', level=8, atk=2800, defense=2900, accent='#f47b20', range='ranged',
          lore='Every team dreams of playing at home. One night the home ground rose from its foundations with every light burning, and since then it has never once been the visitor.')
c.info['deck'] = 'Sports'
IV_LO, IV, IV_HI = '#8b7c80', '#d9ccb4', '#fbf3e0'
LQ_LO, LQ, LQ_HI = '#7c2a0b', '#c9561a', '#f59a50'                    # the colour of the deck: deep warm orange lacquer
GLOW = 'glow:#ffb050'
Z0 = 2.0                                                                    # the turf
c.bone('body', (0, 0, Z0), (0, 0, Z0 + .6), 'root')
RAD = lambda a: A(math.sin(a), -math.cos(a), 0)                             # a = 0 looks at the rival


def polar(t):
    return np.hypot(t.wx, t.wy), np.arctan2(t.wx, -t.wy)


def ivory(t, tint='#6a3a50'):
    t.paint(t.ramp(t.n[:, 2] * .8 + t.noise(.25, 3, 2) * .12, [(-1, IV_LO), (0, IV), (1, IV_HI)]))
    return light(t, .72, tint, .6, .05)


def lacquer(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, LQ_LO), (0, LQ), (1.1, LQ_HI)]))
    return light(t, .7, '#5a1408', .7, .05)


def gold(t, m):
    t.paint(t.ramp(t.n[:, 2] * .7 - t.n[:, 1] * .2, [(-.9, BRASS_LO), (0, BRASS), (.9, BRASS_HI)]), m).raise_(.008, m)


def unlid(g, n):
    """A turned ring without the lids that lathe puts on its two ends."""
    q = lambda f: {int(i) // n for i in f}
    top = (len(g.v) - 1) // n if len(g.v) % n else len(g.v) // n
    g.f = [f for f in g.f if len(f) < 5 and len(q(f)) > 1 and max(f) < top * n]
    return g


def turn(rows, seg, paint, bone='body', mat='bone', res=1, sharp=40):
    g = lathe(rows, seg, res, sharp)
    if rows[0][0] > 0 and rows[-1][0] > 0:
        unlid(g, seg)
    c.add(fresh(g).use(mat).surface('smooth').brush(paint), bone)


# ---------------------------------------------------------------- the keel: slate hull, eight ivory ribs, a lantern at the bottom
KEEL = [(.0, .60), (.16, .62), (.30, .78), (.44, 1.02), (.72, 1.30), (1.08, 1.50), (1.40, 1.62), (1.52, 1.68)]


def hull(t):
    r, a = polar(t)
    h, rim, k = t.scales(a * .95, -t.wz * 1.3 - r * .5, .15, 1.0)
    t.paint(t.ramp(t.wz + h * .10, [(.6, LQ_LO), (1.3, LQ), (1.75, LQ_HI)]))
    t.shade(.25, k).shade(.65, rim, '#3a0e06').raise_(.012, h)
    light(t, .9, '#3a0e06', .6, 0)


turn(KEEL, 64, hull, res=3)
ribs = []
for i in range(8):
    q = RAD(math.pi / 8 * (2 * i + 1))
    ribs.append(tube([q * r + A(0, 0, z) for r, z in ((1.60, 1.74), (1.44, 1.56), (1.10, 1.41), (.75, 1.20), (.47, .94), (.34, .72), (.30, .52), (.17, .36))], [(.095, .075), (.09, .08), (.08, .08), (.07, .08), (.06, .07), (.05, .06), (.04, .045), (.012, .012)], 8, 4))
c.add(join(ribs).use('bone').surface('smooth').brush(lambda t: (ivory(t), gold(t, t.soft(.74 - t.wz)), gold(t, t.band(t.wz, 1.30, .05)))), 'body')
c.add(fresh(lathe([(0, .30), (.10, .33), (.17, .46), (.19, .58), (.12, .68), (0, .70)], 20, 2)).use(GLOW).surface('smooth').brush(lambda t: t.paint(t.ramp(t.wz, [(.3, '#fff6d0'), (.7, '#ff9a30')]))), 'body')

# ---------------------------------------------------------------- the outer wall: a base ring, one arcade of light, a cornice
N = 24
RW = lambda z: np.interp(z, [1.74, 2.58], [1.56, 1.86])                    # the wall leans outwards like a crown


def base(t):
    ivory(t)
    gold(t, t.band(t.wz, 1.70, .045))


turn([(1.40, 1.60), (1.62, 1.62), (1.68, 1.66), (1.68, 1.74), (1.62, 1.79), (1.50, 1.79)], 72, base)


def arcade(t):
    r, a = polar(t)
    u = ((a / (2 * np.pi / N) + .5) % 1 - .5) * 2 * np.pi / N * r
    z = t.wz - 1.80
    w, h = .135, .40
    d = np.where(z < h, w - np.abs(u), w - np.hypot(u, z - h))              # metres inside the arch
    lacquer(t)
    on = t.soft(d) * (z > .0)
    t.paint(t.ramp(z, [(0, '#fff3c4'), (.30, '#ffc25e'), (.56, '#e8781c')]), on)
    bars = np.maximum(t.soft(.008 - np.abs(u)), np.maximum(t.soft(.007 - np.abs(z - .20)), t.soft(.007 - np.abs(z - .40)))) * on
    t.paint('#3a1c18', bars)
    p = t.soft(.022 - np.hypot(u, z - .665))                                # one lamp over every arch
    t.paint('#ffe2a0', p)


turn([(RW(1.76) - .03, 1.76), (RW(2.56) - .03, 2.56)], 96, arcade, mat=GLOW)
P = []                                                                      # one moulding runs round the whole ground, arch after arch
for i in range(N):
    for u, z in ((-.180, .0), (-.175, .20), (-.170, .40), (-.120, .53), (0, .585), (.120, .53), (.170, .40), (.175, .20)):
        zz = 1.80 + z
        r = RW(zz) + .012
        P.append(RAD(2 * math.pi * i / N + u / r) * r + A(0, 0, zz))
P.append(P[0])
c.add(tube(P, .030, 5, 1).use('bone').surface('smooth').brush(ivory), 'body')
pier = []
for i in range(N):
    q = RAD(2 * math.pi * (i + .5) / N)
    pier.append(tube([q * (RW(z) + .015) + A(0, 0, z) for z in (1.74, 2.62)], [(.045, .05), (.055, .06)], 6, 1, cap='flat', up=tuple(q)))
c.add(join(pier).use('bone').surface('smooth').brush(lambda t: (ivory(t), gold(t, t.band(t.wz, 2.50, .05)))), 'body')


def cornice(t):
    r, a = polar(t)
    ivory(t)
    gold(t, t.band(t.wz, 2.665, .05) * t.soft(r - 1.7))
    k = np.abs(((a / (2 * np.pi / 48)) % 1) - .5) * 2
    t.paint(LQ, t.soft((.55 - k) * .06) * t.band(t.wz, 2.745, .045) * t.soft(r - 1.8))


turn([(1.78, 2.54), (1.93, 2.57), (1.97, 2.63), (1.94, 2.70), (2.03, 2.72), (2.06, 2.80), (2.02, 2.85), (1.86, 2.85), (1.80, 2.80)], 96, cornice)

# ---------------------------------------------------------------- inside: two tiers of seats, a balcony, the turf
def stands(t):
    r, a = polar(t)
    row = .046
    k = np.floor(r / row)
    f = r / row - k
    up = r > 1.36
    blocks = np.where(up, 32, 24)
    b = a / (2 * np.pi / blocks)
    s = np.floor(a * r / .040)
    q = np.abs(np.sin((s * 7.13 + k * 3.77 + 1) * 12.9898) * 43758.5453) % 1
    j = np.floor(b)
    t.paint(t.ramp(q + (f - .5) * .8, [(-.4, '#6e260c'), (.5, '#c9561a'), (1.4, '#f5a05a')]))
    pat = (((j + np.where(up, 0, 1)) % 4) == 0) & (((k % 8) > 1) & ((k % 8) < 7))
    t.paint(t.ramp(q, [(0, IV), (1, IV_HI)]), pat * 1.)                       # every fourth block carries an ivory field
    t.shade(.65, t.soft(.007 - f * row), '#3a0e06').raise_(.012, f * 1.)
    t.shade(.35, t.soft(.005 - np.abs((a * r / .040) % 1 - .5) * .040 + .0), '#3a0e06')
    lit = (q > .955) * 1.                                                    # forty thousand small lights
    t.paint('#ffe9ae', lit * (f > .3) * (np.abs((a * r / .040) % 1 - .5) < .3))
    aisle = t.soft(.020 - np.abs((b + .5) % 1 - .5) * (2 * np.pi / blocks) * r)
    t.paint(t.ramp(f, [(0, IV_LO), (1, IV_HI)]), aisle)


turn([(1.03, 2.06), (1.34, 2.27)], 96, stands, mat='skin')
turn([(1.40, 2.42), (1.83, 2.83)], 96, stands, mat='skin')


def balcony(t):
    r, a = polar(t)
    ivory(t)
    k = t.band(t.wz, 2.365, .055) * t.soft(1.375 - r)
    t.paint(LQ, k)
    u = np.abs((a / (2 * np.pi / 48)) % 1 - .5) * (2 * np.pi / 48) * 1.33
    t.paint('#ffe2a0', k * t.soft(.022 - np.hypot(u, t.wz - 2.365)))
    gold(t, t.soft(t.wz - 2.425) * t.soft(1.40 - r))


turn([(1.36, 2.24), (1.345, 2.31), (1.32, 2.33), (1.32, 2.43), (1.345, 2.445), (1.42, 2.44), (1.42, 2.40)], 96, balcony)
turn([(.98, 1.98), (.98, 2.075), (1.005, 2.09), (1.05, 2.085), (1.05, 2.04)], 80, lambda t: gold(t, 1.))


def turf(t):
    x, y = t.wx, t.wy
    n = t.noise(.05, 4, 2)
    s = np.floor((x + 10) / .165) % 2
    t.paint(t.ramp(n * .35 + s * .9, [(-.3, '#1c4a2c'), (.4, '#2f6b38'), (1.2, '#4f8f45')])).raise_(.006, t.noise(.018, 5, 1))
    X, Y = .74, .50
    w = .0085
    e = lambda d: t.soft(w - np.abs(d), .004)
    box = lambda x0, hx, hy: np.maximum(np.abs(np.abs(x) - x0) - hx, np.abs(y) - hy)
    L = np.maximum.reduce([e(np.maximum(np.abs(x) - X, np.abs(y) - Y)), e(x) * (np.abs(y) < Y), e(np.hypot(x, y) - .17), e(box(X - .11, .11, .27)) * (np.abs(x) < X), e(box(X - .045, .045, .13)) * (np.abs(x) < X), t.soft(.018 - np.hypot(x, y))])
    t.paint('#f6f1e0', L)
    t.light(.25, np.exp(-(np.hypot(x, y) / .55) ** 2), '#fff0c0').shade(.45, smoothstep(np.hypot(x, y), .75, 1.0), '#0a1a2a')


turn([(0, Z0), (.5, Z0), (1.0, Z0)], 64, turf, mat='hair')

# ---------------------------------------------------------------- the points of the crown: eight roof petals on hinges
LEAN, LP = math.radians(40), .98


def petalp(t):
    x, z, out = t.x, t.z / LP, t.y < 0
    half = np.interp(z, [0, .25, .55, .82, 1], [.60, .60, .46, .22, .0])
    e = half - np.abs(x)
    ivory(t)
    t.paint(t.ramp(z, [(0, LQ_LO), (.5, LQ), (1, '#e06a1c')]), t.soft(e - .085) * t.soft(t.z - .10))
    for k in (0, 1, 2):                                                       # ribs that run to the tip
        q = t.soft(.010 - np.abs(np.abs(x) - k * .155 * (1 - z ** 2))) * t.soft(e - .085) * t.soft(t.z - .10)
        gold(t, q)
    gold(t, t.soft(.013 - np.abs(e - .085)) * t.soft(t.z - .09))
    gold(t, t.band(t.z, .095, .025))
    gold(t, t.soft(z - .90))


for i in range(8):
    n = RAD(math.pi / 4 * i)
    at = n * 1.98 + A(0, 0, 2.80)
    d = n * math.sin(LEAN) + A(0, 0, math.cos(LEAN))
    c.bone(f'petal{i}', at, at + d * .5, 'body')
    c.axes[f'petal{i}'] = np.cross(n, A(0, 0, 1))                             # a positive turn closes it
    o = [(-.60, 0), (.60, 0), (.60, .24), (.47, .54), (.24, .80), (0, LP), (-.24, .80), (-.47, .54), (-.60, .24)]
    g = plate(o, .05, .05, rings=5, res=4)
    g.warp(lambda v: np.stack([v[:, 0], v[:, 1] + .22 * v[:, 0] ** 2 + .10 * v[:, 2] ** 2, v[:, 2]], 1))
    c.add(board(fresh(g), at, n * math.cos(LEAN) - A(0, 0, math.sin(LEAN)), d).use('bone').surface('smooth').brush(petalp), f'petal{i}')

# ---------------------------------------------------------------- four masts bent over the pitch, each with a great floodlight
def mastp(t):
    lacquer(t)
    for z in (.10, .62, 1.30, 1.98):
        gold(t, t.band(t.z, z, .06))


def housing(t):
    t.x, t.y, t.z = t.x / .74, t.y / .74, t.z / .74
    lacquer(t)
    e = np.minimum(.45 - np.abs(t.x), .325 - np.abs(t.z))
    gold(t, t.soft(.050 - e))
    back = t.soft(e - .085) * (t.y > .02)
    t.shade(.6, back * t.soft(.010 - np.abs((t.x / .085) % 1 - .5) * .085), '#3a0e06')          # cooling ribs
    k = t.soft(.105 - np.hypot(t.x, t.z)) * (t.y > .02)
    gold(t, k)


def lamps(t):
    t.x, t.y, t.z = t.x / .74, t.y / .74, t.z / .74
    t.paint(t.ramp(t.z, [(-.3, LQ_LO), (.3, LQ)]))
    u, v = (t.x / .235 + .5) % 1 - .5, (t.z / .235) % 1 - .5
    r = np.hypot(u, v) * .235
    f = (t.y < -.02) * (np.abs(t.x) < .35) * (np.abs(t.z) < .235)
    t.paint(BRASS, t.soft(.106 - r) * f)
    t.paint(t.ramp(r, [(0, '#ffffff'), (.05, '#fff6d8'), (.09, '#ffd88a')]), t.soft(.092 - r) * f)


for i in range(4):
    n = RAD(-math.pi / 8 + math.pi / 2 * i)
    pts = [n * r + A(0, 0, z) for r, z in ((1.92, 2.74), (2.16, 3.20), (2.20, 3.80), (1.96, 4.34), (1.56, 4.66))]
    c.bone(f'mast{i}', pts[0], pts[1], 'body')
    c.axes[f'mast{i}'] = np.cross(n, A(0, 0, 1))
    c.add(tube(pts, [(.105, .13), (.085, .11), (.07, .09), (.055, .075), (.045, .06)], 8, 5, up=tuple(np.cross(n, (0, 0, 1)))).use('bone').surface('smooth').brush(mastp), f'mast{i}')
    look = unit(A(0, 0, Z0 + .5) - pts[-1])
    at = pts[-1] + look * .06
    c.add(board(fresh(block((.80, .11, .55), 1., .025, 1)).scale(.74), at, look).use('glow:#fff0c8').surface('smooth').brush(lamps), f'mast{i}')
    c.add(board(fresh(block((.90, .10, .65), 1., .04, 2)).scale(.74), at - look * .085, look).use('metal').surface('smooth').brush(housing), f'mast{i}')

# ---------------------------------------------------------------- the ball of light over the kick-off spot, and its beam
OC = A(0, 0, 3.42)
c.bone('orb', OC, OC + A(0, 0, .3), 'body')
c.axes['orb'] = A(0, 0, 1)
PHI = (1 + 5 ** .5) / 2
ICO = np.array([unit(q) for a in (1, -1) for b in (PHI, -PHI) for q in ((0, a, b), (a, b, 0), (b, 0, a))])


def orbp(t):
    d = np.stack([t.x, t.y, t.z], 1)
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    q = np.sort(d @ ICO.T, 1)
    e = q[:, -1] - q[:, -2]                                                   # twelve panels, their seams
    t.paint(t.ramp(q[:, -1], [(.80, '#ffb84a'), (.92, '#ffe39a'), (1, '#fffdf0')]))
    t.paint('#b8651c', t.soft(.030 - e, .012))
    t.paint('#fffdf0', t.soft(.020 - np.abs(q[:, -1] - .955), .01) * .7)


c.add(fresh(ball(.30, 28, 18)).move(*OC).use('glow:#ffdc90').surface('smooth').brush(orbp), 'orb')
c.bone('fx_beam', (0, 0, Z0), (0, 0, Z0 + .5), 'body')
for r0, r1, al in ((.17, .62, .34), (.40, 1.10, .16)):
    g = lathe([(r0, 0), ((r0 + r1) / 2, 1.5), (r1, 3.0)], 32, 1)
    unlid(g, 32)
    g.col = np.ones((len(g.v), 4))
    c.add(g.use('fx:#ffe6a8').grad('#fff2cc', '#ffd98a', 'z', 0, 3.0, al, 0.).move(0, 0, Z0 + .01), 'fx_beam')

# ---------------------------------------------------------------- the light of the moves
HIT = A(0, -6.2, 1.4)
c.bone('fx_comet', (0, 0, 0), (0, 0, .4), 'root')
c.add(ball(.42, 20, 12).use('fx:#fff0c0').paint('#fffbe8', .95), 'fx_comet')
for r, L_, al, col in ((.40, 2.4, .75, '#ffe6a8'), (.62, 1.7, .32, '#ffb070')):
    g = tube([(0, 0, 0), (0, L_ * .4, .06), (0, L_, .22)], [r, r * .62, .02], 18, 4)
    g.col = np.ones((len(g.v), 4))
    c.add(g.use('fx:' + col).grad(col, col, 'y', 0, L_, al, 0.), 'fx_comet')
c.fx_ring('fx_hit', HIT, (0, -1, 0), 1.35, .24, marks=0)
c.fx_ring('fx_hit2', HIT, (0, -1, 0), .85, .30, marks=0)
c.fx_sparks('fx_spark', HIT, 1.7, 12, .16)
c.fx_ring('fx_wall', (0, -2.7, 2.2), (0, -1, 0), 2.0, .24, marks=0)
c.fx_ring('fx_floor', (0, 0, .05), (0, 0, 1), 2.6, .26, up=(0, -1, 0), marks=0)
c.base = {'body': (15, 0, 0)}                                                # it leans a little, so that one can look in
c.ready()

# ================================================================ movement
petals = lambda k, lag=0: merge(*[{min(f + (0 if f == 0 else lag * i), 999): {f'petal{i}': about(c.axes[f'petal{i}'], v)} for f, v in k.items()} for i in range(8)])
masts = lambda k: merge(*[{f: {f'mast{i}': about(c.axes[f'mast{i}'], v)} for f, v in k.items()} for i in range(4)])
b = lambda x=0, z=0, y=0, r=0: {'body': dict(rot=(x, r, 0), loc=(0, y, z))}
orb = lambda k: {f: {'orb': dict(rot=(0, 0, a), scale=s, loc=(0, 0, z))} for f, (a, s, z) in k.items()}

c.play('idle', 120, {0: b(), 30: b(1, .05, 0, 1), 60: b(0, .09), 90: b(-1, .05, 0, -1), 120: b()}, petals({0: 0, 60: -5, 120: 0}),
       orb({0: (0, 1, 0), 30: (90, 1.05, .05), 60: (180, 1, .09), 90: (270, 1.05, .05), 120: (360, 1, 0)}), {0: {'fx_beam': dict(scale=1)}, 60: {'fx_beam': dict(scale=(1.12, 1.12, 1))}, 120: {'fx_beam': dict(scale=1)}}, loop=True)

H, L = 44, 92
S0 = A(0, -1.05, 2.95)
c.play('attack', L, {0: b(), 14: b(-13, .12, .22), 25: b(-16, .16, .30), 32: b(30, -.05, -.35), 38: b(26, -.03, -.28), 56: b(20, 0, -.2), 74: b(-3, .05, 0), L: b()},
       masts({0: 0, 16: 12, 26: 15, 32: -14, 40: -8, 60: -4, L: 0}), petals({0: 0, 18: 22, 26: 26, 32: -22, 42: -14, 64: 0, L: 0}),
       orb({0: (0, 1, 0), 16: (160, 1.35, .10), 27: (420, 1.75, .14), 31: (480, 1.75, .1), 33: (500, HIDDEN, 0), 62: (520, HIDDEN, -.8), 78: (680, 1.12, .04), 84: (710, 1, 0), L: (720, 1, 0)}),
       {0: {'fx_beam': dict(scale=1)}, 20: {'fx_beam': dict(scale=(1.5, 1.5, 1.1))}, 31: {'fx_beam': dict(scale=(.3, .3, 1.2))}, 34: {'fx_beam': dict(scale=HIDDEN)}, 60: {'fx_beam': dict(scale=HIDDEN)}, 76: {'fx_beam': dict(scale=(1.2, 1.2, 1))}, L: {'fx_beam': dict(scale=1)}},
       c.show('fx_comet', (32, .8, S0), (38, 1.25, S0 + (HIT - S0) * .45 + A(0, 0, .22)), (H, 1.5, HIT), (H + 2, .1, HIT)),
       c.show('fx_hit', (H, .3), (H + 7, 1.25), (H + 14, 1.55), (H + 19, .01)), c.show('fx_hit2', (H + 3, .2), (H + 11, 1.3), (H + 18, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.25), (H + 17, .5)), hit=H)

# the roof closes over the stands and the crown is a shell
c.play('defend', 70, petals({0: 0, 9: 98, 13: 93, 50: 93, 62: -4, 70: 0}), masts({0: 0, 12: 9, 50: 9, 70: 0}),
       {0: b(), 10: b(14, -.28, .12), 14: b(12, -.24, .10), 50: b(12, -.24, .10), 62: b(-2, .04), 70: b()},
       orb({0: (0, 1, 0), 10: (60, .8, -.45), 50: (240, .8, -.45), 70: (360, 1, 0)}), c.show('fx_wall', (10, .2), (16, 1.1), (19, 1.), (50, 1.), (56, .1)), guard=(13, 50))

# closed like a bud it comes down; the petals open one after the other, the masts rise, the lights go on
L = 96
c.play('summon', L, {0: b(-15, 5.0), 16: b(-15, -.30), 23: b(-13, .12), 30: b(-10, 0), 64: b(5, .04), 78: b(0, 0), L: b()},
       petals({0: 93, 28: 93, 44: -10, 50: 0}, 2), {L: {f'petal{i}': (0, 0, 0) for i in range(8)}}, masts({0: 34, 40: 34, 58: -5, 66: 0, L: 0}),
       orb({0: (0, HIDDEN, -1.3), 52: (0, HIDDEN, -1.3), 66: (200, 1.35, .1), 76: (300, 1, 0), L: (360, 1, 0)}),
       {0: {'fx_beam': dict(scale=HIDDEN)}, 50: {'fx_beam': dict(scale=HIDDEN)}, 53: {'fx_beam': dict(scale=(.4, .4, .1))}, 64: {'fx_beam': dict(scale=(1.4, 1.4, 1.2))}, 78: {'fx_beam': dict(scale=1)}, L: {'fx_beam': dict(scale=1)}},
       c.show('fx_floor', (16, .3), (28, 1.25), (38, 1.6), (44, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=17, zoom=1.46, shift=(-.005, .053)))
