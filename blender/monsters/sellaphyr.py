"""Sellaphyr, the Saddle: its wings are one sheet, Enneper's minimal surface. At every point it bends up one way and down the other by the same amount."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from topology import *

m = Topo('sellaphyr', 'Sellaphyr, Saddle Wing', attribute='WIND', level=4, atk=1800, defense=1200, range='melee', reach=3.2,
         lore='A sheet of skin pulled as tight as it will go, and no smaller sheet has that rim. The wind has nothing to hold on to.')

K, S, TIP = .80, 1.42, turn(-14)
C = np.array((0, .22, 1.22))
r = .135


def enneper(u, v):
    """x = u - u^3/3 + u v^2, y = v - v^3/3 + v u^2, z = u^2 - v^2"""
    return C + S * np.stack([u - u ** 3 / 3 + u * v * v, v - v ** 3 / 3 + v * u * u, u * u - v * v], -1) @ TIP.T


line = lambda v: enneper(0 * v, v) + TIP @ np.array((0, 0, .055))      # the spine lies on the line u = 0
v0, v1 = -.33, .56
tan = lambda v: unit(line(np.array(v + .01)) - line(np.array(v - .01)))
H = line(np.array(v0)) + np.array((0, -.58, .60))
HD = unit((0, 1, -.42))
tip = line(np.array(v1)) + np.array((0, .95, .10))
ahead = np.stack([H - HD * q + np.array((0, 0, -.35)) * q for q in np.linspace(1.6, 0, 40)])
way = Way(ahead, np.vstack([hermite(H, HD * .7, line(np.array(v0)), tan(v0) * .8), line(np.linspace(v0, v1, 200))[1:], hermite(line(np.array(v1)), tan(v1) * .9, tip, unit((0, 1, .7)) * .9)[1:]]),
          tip + np.multiply.outer(np.linspace(0, .3, 7), unit((0, 1, .7))), smooth=60)
L = way.L
rad = lambda s: r * (1.02 + .12 * np.exp(-((s - 1.0) / .4) ** 2)) * (1 - .84 * smoothstep(s, .9, L))

m.bone('body', C, C + (0, 0, .3), 'root')
m.spine(way, 24, 0, L - .02)
m.along(sweep(way, rad, -.05, L, 130, 22, tail=.04).brush(skin(rad, L, turns=0, phase=PI, half=1.2, every=0.25, around=6)))
P, F = way.at(0.)
F0 = np.array(F)
m.put_head(P, F, 'body', K, wears='saddle')
seam(m, way, rad, L, 0, PI, 1.2, .35)
blade(m, way, L - .08, .72)

for sx, e in ((1, '.L'), (-1, '.R')):
    W = enneper(sx * np.array([.08, .28, .50, .70, .86]), np.zeros(5))
    m.chain('wing', W, 'body', e)
rho, th = np.linspace(0.0, 1, 20), np.linspace(0, TAU, 120, endpoint=False)
def lobes(a):
    """How much of the endless surface it wears: far out to the sides, a little to the front, more to the back."""
    back = smoothstep(np.sin(a), -.5, .5)
    points = 1 - .17 * np.abs(np.sin(6 * a)) ** .7 * np.abs(np.cos(a)) ** 1.2      # between the ribs the edge draws in, every rib ends in a point
    return points * (np.abs(np.cos(a) / 1.06) ** 1.75 + np.abs(np.sin(a) / (.44 + .24 * back)) ** 1.75) ** (-1 / 1.75)



g = sheet(lambda q, a: enneper(np.maximum(q, .02) * lobes(a) * np.cos(a), np.maximum(q, .02) * lobes(a) * np.sin(a)), rho, th, wrap=True,
          thick=0)
th_ = .040 * np.sqrt(np.clip(1 - np.repeat(rho, 120) ** 6, 0, 1)) + .006          # two skins, rounded together at the rim
nn = g.normals()
U = (np.maximum(np.repeat(rho, 120), .02) * lobes(np.tile(th, 20)))[:, None] * np.stack([np.cos(np.tile(th, 20)), np.sin(np.tile(th, 20))], 1)
a, b = g.copy(), g.copy()
a.v, b.v = g.v + nn * th_[:, None] / 2, g.v - nn * th_[:, None] / 2
b.f = [q[::-1] for q in b.f]
n0 = len(a.v)
rim = [(19 * 120 + j, 19 * 120 + (j + 1) % 120, n0 + 19 * 120 + (j + 1) % 120, n0 + 19 * 120 + j) for j in range(120)]
two = Geo(np.vstack([a.v, b.v]), a.f + [tuple(i + n0 for i in q) for q in b.f] + rim, mat='bone', sharp=180).surface('smooth')
two.p0 = np.vstack([np.column_stack([U, U[:, 0] * 0]), np.column_stack([U, U[:, 0] * 0])])


def sail(t):
    """u and v are the lines of curvature of this surface, so the net is square everywhere on it."""
    u, v = t.x, t.y
    q, big = np.hypot(u, v), 1 + u * u + v * v                  # big: metres of skin for one unit of u or v
    a = np.arctan2(v, u)
    out = (lobes(a) - q) * big * S                              # metres to the rim
    border = (np.abs(u) - .46 - .35 * v * v - .045 * np.cos(11 * v)) * big * S * .9       # white wing tips beyond a line that follows the saddle
    white = t.soft(border, .004)
    lines, i, j, far = net(t, u, v, .2, .2, None, S * big, S * big)
    node_, halo = beads(t, v, .2, S * big, border, .030 + 0 * q, .08, out > .06)
    lay(t, white, lines * smoothstep(out, .02, .05), node_, border, tone=.25 + .55 * np.clip(q, 0, 1), halo=halo, focus=1 - smoothstep(q, .25, .5))
    rib = q * np.abs(a / (PI / 6) - np.round(a / (PI / 6))) * (PI / 6) * big * S        # the ribs of the wing
    bone_ = t.soft(.030 * (1.15 - np.clip(q, 0, 1)) - rib, .004) * smoothstep(q, .20, .32) * (np.abs(np.cos(a)) > .4)
    t.paint(t.ramp(q, [(.2, NIGHT), (.6, VIOLET), (1, '#5a47ad')]), bone_).raise_(.012, t.soft(.045 * (1.15 - np.clip(q, 0, 1)) - rib, .02) * smoothstep(q, .20, .32) * (np.abs(np.cos(a)) > .4))
    t.paint(MINT, t.soft(.017 - out, .004))
    t.shade(.5, np.exp(-(u / .10) ** 2), '#1a0a3a')


bones = [f'wing{i}{e}' for i in range(1, 5) for e in ('.L', '.R')]
mid = [f's{i}' for i in range(len(m.spines['s'][1])) if .35 < m.spines['s'][1][i] < L - 1.0][::2]
two.brush(sail)
W = m._weights(two.copy().skin(bones + mid, 3))
names = list(W)
two.w = ('given', names, np.stack([W[n] for n in names], 1))
two.fx = False
m.add(two)

m.stance({'jaw': (0, 0, 0)})
AT = m.spines['s'][1]


def pose(x, glide=0., amp=.035):
    off = np.zeros((len(AT), 3))
    off[:, 2] = amp * np.sin(TAU * (x - AT / 2.2)) * (.35 + 1.6 * smoothstep(AT, 1.2, L))
    sg = AT - glide * (1 - smoothstep(AT, .15, .9))             # only the neck shoots forward; the sheet holds its place on the back
    k = m.lay_spine('s', sg, off, scale=1 + .05 * np.sin(TAU * (x - AT / 1.2)))
    p, f = way.at(sg[0])
    return k | m.rigid_key('head', p + off[0], f, F0)


def flap(deg, lag=0.):
    """deg > 0: wings down."""
    k = {}
    for i, q in enumerate((.30, .34, .40, .46)):
        k |= both(f'wing{i + 1}', 0, deg * q * (1 - lag * i * .2), 0)
    return k


def idle(f, L_=72):
    x = f / L_
    k = pose(x, .05 * math.sin(TAU * x))
    k['body'] = dict(loc=(0, 0, .07 * math.sin(TAU * x + .9)), rot=(1.5 * math.sin(TAU * x), 0, 0))
    k['jaw'] = (.8 - .8 * math.cos(TAU * x), 0, 0)
    for i in range(4):
        k |= both(f'wing{i + 1}', 0, (5 + 2.2 * i) * math.sin(TAU * x - .55 * i), 0)
    return k | both('ear', 0, 0, 5 * math.sin(TAU * x)) | {'blade': (12 * math.sin(TAU * x - 2), 0, 0)}


def attack(f, L_=62):
    x = f / L_
    k = pose(x, float(kf(f, (0, 0), (14, -.12), (25, .55), (32, .5), (56, 0))), .035)
    k['body'] = dict(loc=(0, float(kf(f, (0, 0), (14, .7), (26, -1.9), (34, -1.8), (58, 0))), float(kf(f, (0, 0), (14, .65), (26, -.10), (36, .05), (58, 0)))),
                     rot=(float(kf(f, (0, 0), (14, -22), (22, 24), (28, 6), (36, -6), (58, 0))), 0, 0))
    k['jaw'] = (float(kf(f, (0, 0), (6, 0), (13, 40), (24, 42), (27, 36), (30, -4), (38, -4), (52, 0))), 0, 0)
    k |= flap(float(kf(f, (0, 0), (13, -32), (21, 58), (30, 20), (42, -14), (56, 0))))
    return k | both('ear', 0, 0, float(kf(f, (0, 0), (18, 20), (34, 18), (56, 0))))


def defend(f, L_=58):
    x, g_ = f / L_, float(kf(f, (0, 0), (11, 1), (41, 1), (56, 0)))
    k = pose(x, -.12 * g_)
    k['body'] = dict(rot=(-34 * g_, 0, 0), loc=(0, .30 * g_, .20 * g_))           # the sheet stands up before it like a sail
    twist(k, 'head', (30 * g_, 0, 0))
    k |= flap(-26 * g_)
    return k | both('ear', 0, 0, 20 * g_) | {'jaw': (-6 * g_, 0, 0)}


def summon(f, L_=64):
    g_ = float(kf(f, (0, 1), (46, 0), ease=lambda q: 1 - (1 - q) ** 2.2))
    k = pose(0, -.2 * g_)
    k['body'] = dict(rot=(25 * g_, 0, 260 * g_), loc=(1.0 * g_, 1.4 * g_, 2.3 * g_), scale=1 - .75 * g_ ** 2)
    return k | flap(float(kf(f, (0, -45), (16, 40), (28, -28), (40, 24), (52, -8), (64, 0))))


for i in range(2):
    m.light(f'fx_ring{i}', hoop(.55, .028 - .006 * i) + veil(.55, .7), (0, -3.4 - .3 * i, 1.5))
q = np.linspace(0, TAU, 121)                                    # the rim of the sheet as a line of light
m.light('fx_guard', tube(1.15 * (enneper(.75 * np.cos(q), .75 * np.sin(q)) - C) @ turn(-48).T, .020, 6, 1, cap='none').paint(MINT, .85).use('fx:' + MINT), C + (0, -.75, .35))

m.bake('idle', idle, 72, 3, loop=True)
m.bake('attack', attack, 62, 2, hit=26, fx=[dict(bone=f'fx_ring{i}', start=24 + 3 * i, peak=31 + 4 * i, end=44 + 4 * i, hold=36 + 4 * i, scale=1.2 - .3 * i) for i in range(2)])
m.bake('defend', defend, 58, 3, guard=(11, 41), fx=[dict(bone='fx_guard', start=6, peak=14, end=50, hold=39)])
m.bake('summon', summon, 64, 2)

if __name__ == '__main__':
    m.finish(ao=.30, card=dict(clip='attack', frame=16, yaw=36, pitch=4, zoom=1.35, fov=38))
