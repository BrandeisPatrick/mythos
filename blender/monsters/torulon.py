"""Torulon, the Ring: a torus that holds its own tail. The body turns through its own mouth; to strike, it lets nothing go and rolls."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from topology import *

m = Topo('torulon', 'Torulon, Ring without End', attribute='DARK', level=3, atk=1200, defense=2000, range='melee', reach=2.6,
         lore='It bit its own tail to see where it ended, and has been going round the answer ever since.')

K, R, r = .66, .74, .235                                       # size of the head; the two radii of the torus
C = np.array((0, .10, 1.28))
ring_ = lambda q: C + R * np.stack([0 * q, -np.sin(q), np.cos(q)], -1)     # q: from the top towards the rival
way = Way(None, ring_(np.linspace(0, -TAU, 900)), normals=lambda P, T: P - C)
way.period = TAU * R
GAP = .44                                                      # radians between the neck and the tip that lies in the mouth
END = way.period - GAP * R
rad = lambda s: r * (1 - .72 * smoothstep(s, END - 1.25, END - .1)) * (1 - .34 * (1 - smoothstep(s, .1, .62)))

m.bone('body', C, C + (0, 0, .3), 'root')
m.spine(way, 26, 0, END)
g = sweep(way, rad, -.05, END, 230, 32, tail=.05)
m.along(g.brush(skin(rad, way.period, turns=1, phase=PI, half=1.2, every=way.period / 30, around=10)))

TILT = 5
F0 = np.stack([(1, 0, 0), (0, 1, 0), (0, 0, 1)], 1).astype(float)
P, F = way.at(0.)
HF = turn(TILT) @ np.array(F)                                  # columns: left, to the tail, up
HF = np.stack([(1, 0, 0), HF[:, 1], HF[:, 2]], 1)
m.put_head(P + (0, .02, -.01), HF, 'body', K, horns=.9)

for e, sx in (('.L', 1),):
    a = way.at(.42)[0]
    root = a + (sx * r * .72, 0, .02)
    m.bone('fin' + e, root, root + (.3, .1, .05), m.near('s', .42))
    f = fin([root, root + (.16, .03, .07), root + (.36, .13, .13), root + (.55, .30, .13), root + (.66, .47, .07)], [.10, .15, .15, .09, 0], .024, up=(0, 0, 1))
    m.add(f, 'fin' + e)
m.mirror_bones()
m.bones['fin.R'] = (m.bones['fin.R'][0], m.bones['fin.R'][1], m.near('s', .42))
g = m.parts[-1].mirrored()
g.p0 = m.parts[-1]._p0().copy()
m.add(g, 'fin.R')

m.stance({'jaw': (29, 0, 0)})
AT = m.spines['s'][1]


def pose(glide=0., pulse=0., breath=1.):
    return m.lay_spine('s', AT + glide, scale=1 + .05 * breath * np.sin(TAU * (pulse - AT / way.period * 2)))


def idle(f, L=96):
    x = f / L
    k = pose(.10 * math.sin(TAU * x), x)
    k['body'] = dict(loc=(0, 0, .06 * math.sin(TAU * x)), rot=(4 * math.sin(TAU * x), 0, 0))
    k['jaw'] = (1.5 - 1.5 * math.cos(TAU * x), 0, 0)
    k |= both('fin', 0, 12 * math.sin(TAU * x - .6), 0) | both('ear', 0, 0, 5 * math.sin(TAU * x))
    return k


def attack(f, L=64):
    x = f / L
    k = pose(0, x, 1)
    roll = float(kf(f, (0, 0), (14, -38), (30, 322), (38, 366), (48, 360), (64, 360)))
    y, z = float(kf(f, (0, 0), (14, .5), (27, -1.7), (34, -1.9), (62, 0))), float(kf(f, (0, 0), (14, .10), (22, .55), (29, -.10), (36, -.05), (62, 0)))
    k['body'] = dict(rot=(roll, 0, 0), loc=(0, y, z))
    k |= both('fin', 0, 0, float(kf(f, (0, 0), (12, 34), (34, 40), (60, 0)))) | both('ear', 0, 0, float(kf(f, (0, 0), (14, 24), (36, 20), (60, 0))))
    k['jaw'] = (float(kf(f, (0, 0), (12, 8), (40, 8), (60, 0))), 0, 0)
    return k


def defend(f, L=60):
    x = f / L
    g_ = float(kf(f, (0, 0), (12, 1), (42, 1), (58, 0)))
    k = pose(.0, x)
    k['body'] = dict(rot=(-12 * g_, 0, 72 * g_), loc=(0, .1 * g_, .05 * g_))
    k |= both('fin', 0, -30 * g_, 0) | both('ear', 0, 0, 18 * g_)
    k['head'] = dict(rot=(0, 0, -20 * g_))
    return k


def summon(f, L=66):
    x = f / L
    g_ = float(kf(f, (0, 1), (46, 0), ease=lambda q: 1 - (1 - q) ** 2.2))
    k = pose(0, x)
    k['body'] = dict(rot=(-540 * g_, 0, 0), loc=(0, 2.2 * g_, 1.2 * g_ * (1 - g_)), scale=1 - .85 * max(g_ - .4, 0) / .6)
    return k


for i in range(2):                                             # the wheel leaves two rings in the air, which open and fade
    m.light(f'fx_ring{i}', hoop(.8, .030 - .010 * i, MINT) + veil(.8, .72), (0, -3.1 - .3 * i, 1.25))
m.light('fx_guard', torus_net(.95, .20, 26, 6, .009), C + (0, -.75, 0))

m.bake('idle', idle, 96, 4, loop=True)
m.bake('attack', attack, 64, 1, hit=28, fx=[dict(bone='fx_ring0', start=26, peak=33, end=46, hold=38, scale=1.15), dict(bone='fx_ring1', start=30, peak=39, end=52, hold=44, scale=.9)])
m.bake('defend', defend, 60, 2, guard=(12, 42), fx=[dict(bone='fx_guard', start=6, peak=14, end=52, hold=40)])
m.bake('summon', summon, 66, 1)

if __name__ == '__main__':
    m.finish(ao=.30, card=dict(clip='idle', frame=20, yaw=38, pitch=14, zoom=1.28))
