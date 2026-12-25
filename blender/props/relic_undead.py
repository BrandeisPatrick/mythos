"""Night Class: a grave as slim as a church window has opened its two doors, and a ghost pupil in a scholar's cap comes up with a lantern, ready to serve.
  /opt/blender-venv/bin/python blender/props/relic_undead.py && node blender/props/undead_pack.mjs relic_undead 512"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '../decks')]
from undead import *

m = Token('relic_undead', 'Night Class', accent=TEAL); m.budget = 6000
HX = .50
m.bone('root', (0, 0, 0), (0, 0, .1))
m.bone('door.L', (HX, 0, .05), (HX, .3, .05), 'root'); m.bone('door.R', (-HX, 0, .05), (-HX, .3, .05), 'root')
m.bone('ghost', (0, .10, .0), (0, .08, .35), 'root'); m.bone('chest', (0, .06, .42), (0, .0, .70), 'ghost'); m.bone('head', (0, .0, .72), (0, -.02, 1.0), 'chest')
SH, HD = A(-.17, -.04, .62), A(-.50, -.20, .80)
m.bone('arm', SH, HD, 'chest'); m.bone('lamp', HD, HD - UP * .2, 'arm'); m.bone('tassel', (.17, -.13, 1.07), (.20, -.15, .90), 'head')

# the grave: a frame of dark stone in the shape of a lancet, night inside
HALF = [(0, -.54), (.47, -.54), (.47, .08), (.42, .29), (.29, .50), (0, .70)]
OUTL = np.array(HALF + [(-x, y) for x, y in HALF[-2:0:-1]], float)
r_ = spline(np.array([(x, y, .035) for x, y in HALF[1:]]), 2); loop = np.vstack([r_, [(-x, y, z) for x, y, z in r_[-2::-1]]])
m.add(dens(tube(np.vstack([loop, loop[:1]]), .050, 6, 1, sharp=180).paint('#ffffff').use('stone').brush(lambda t: (t.paint(t.ramp(t.wz, [(0, INK0), (.08, INK2)])), t.paint(BONE2, smoothstep(t.wz, .070, .078)))), 1.), 'root')
g = extrude(OUTL, .01, 0); v = np.asarray(g.v); g.v = np.column_stack([v[:, 0], v[:, 2], .012 - v[:, 1]])
m.add(dens(g.paint('#ffffff').use('cloth').brush(lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wy - .1), [(0, TEAL0), (.30, INK0)]))), .7), 'root')


def door(q):
    g = extrude([(q * x * .97, y * .96) for x, y in HALF], .045, .010, 1); v = np.asarray(g.v); g.v = np.column_stack([v[:, 0], v[:, 2], .075 - v[:, 1]]); g.p0 = np.column_stack([np.abs(v[:, 0]), v[:, 2], -v[:, 1]]); return g


def wood(t):
    x, y = t.x, t.y; W = np.interp(y, [-.53, .08, .28, .48, .67], [.455, .455, .405, .28, 0.])
    e = np.minimum.reduce([W - x, x, y + .515]); t.paint(t.ramp(y, [(-.55, INK1), (.7, INK2)])).paint(BONE2, t.soft(.030 - e))
    t.paint(TEAL, t.soft(.007 - np.abs(e - .062))).shade(.3, t.hollow, VIOLET)


for q, n_ in ((1, 'door.L'), (-1, 'door.R')): m.add(dens(door(q).paint('#ffffff').use('stone').brush(wood), 1.), n_)

# the pupil: one sheet, swelling out of the dark like smoke and falling in folds from the shoulders
prof = [(.0, .16, .035), (.06, .16, .08), (.15, .15, .17), (.26, .125, .262), (.38, .09, .288), (.50, .055, .255), (.61, .02, .215), (.70, .0, .165), (.76, -.012, .160), (.84, -.022, .196), (.93, -.028, .205), (1.01, -.026, .165), (1.06, -.02, .09), (1.075, -.018, .004)]
S = spline(np.array([(z, y, r * (1.16 if z < .72 else 1.08)) for z, y, r in prof]), 2); nu = 32; a = np.linspace(-pi, pi, nu, endpoint=False); rows, p0 = [], []
for z, y, r in S:
    k = np.interp(z, [.02, .2, .45, .66], [0, 1, .8, 0]); w = 1 + .085 * k * np.cos(a * 8 + z * 3)
    rows.append(np.stack([r * w * np.sin(a) * 1.04, y - r * w * np.cos(a) * .94, np.full(nu, z)], 1)); p0.append(np.stack([a, np.full(nu, r), np.full(nu, z)], 1))
g = rings(rows); g.p0 = np.vstack(p0)
if g.normals()[nu * 12][1] > 0: g.f = [f[::-1] for f in g.f]


def linen(t):
    z = t.wz; a = np.arctan2(t.wx / 1.04, (np.interp(z, S[:, 0], S[:, 1]) - t.wy) / .94); x = a * .215      # from the true place: no seam
    t.paint(t.ramp(z, [(0, TEAL0), (.10, TEAL1), (.24, BONE1), (.45, BONE2), (.8, BONE3)])).shade(.50, smoothstep(np.cos(a * 8 + z * 3), .1, -.95) * smoothstep(z, .08, .22) * smoothstep(.66 - z, 0, .15), PLUM)
    for q in (1, -1):                                                      # two calm lids, lowered
        u = x - q * .083; t.paint(INK0, t.soft(.016 - np.abs(z - (.885 - .028 * np.sqrt(np.clip(1 - (u / .052) ** 2, 0, 1))))) * (np.abs(u) < .052))
    b = np.arctan2(np.sin(a - pi), np.cos(a - pi)) * .24; sign(t, -b, z - .42, .20, area=(np.abs(b) < .2) * 1., frame=INK2, glow=TEAL, ground=INK1)
    t.shade(.4, t.hollow, PLUM)


def body(g):
    z = g.v[:, 2]; h = smoothstep(z, .68, .78); c = smoothstep(z, .28, .55); weigh(g, ghost=(1 - c) * (1 - h), chest=c * (1 - h), head=h); g.fx = False; m.parts.append(g)


body(dens(g.paint('#ffffff').use('cloth').brush(linen), 1.7))
g = ring(.195, .048, 26, 8, sharp=180).scale(1.04, .98, .85).rot(5, 0, 0).move(0, -.006, .715); m.add(dens(g.paint('#ffffff').use('cloth').brush(lambda t: (t.paint(INK2), t.paint(TEAL, t.stripes(np.arctan2(t.wx, t.wy), 2 * pi / 6, .30)))), 1.), 'chest')
# the scholar's cap, seen from above the clearest sign there is
C = A(0, -.035, 1.10)
sq = [(-.255, -.255), (.255, -.255), (.255, .255), (-.255, .255)]; g = extrude(sq, .032, .009); v = np.asarray(g.v); g.v = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]]); g.p0 = np.array(g.v); g.rot(0, 0, 45).rot(-9, 0, 0).move(*C)
m.add(dens(g.paint('#ffffff').use('cloth').brush(lambda t: (t.paint(INK1), t.paint(BONE2, t.soft(.020 - (.255 - np.maximum(np.abs(t.x), np.abs(t.y))))), t.paint(TEAL, t.soft(.030 - np.hypot(t.x, t.y)) * (t.z > 0)))), 1.2), 'head')
m.add(dens(tube([C - UP * .115, C - UP * .034], [.212, .190], 20, 1, cap='flat', sharp=180).paint(INK0).use('cloth').brush(lambda t: t.paint(INK0)), .6), 'head')
T0 = C + A(.262, -.115, .018); m.bones['tassel'] = (T0, T0 - UP * .2, 'head')
g = tube([C + UP * .024, C + A(.13, -.055, .036), T0 + UP * .012, T0 - UP * .05, T0 - UP * .10, T0 - UP * .19], [.010, .010, .012, .013, .026, .034], 7, 1, sharp=180); w = smoothstep(-(g.v[:, 2] - T0[2]), 0, .04); weigh(g, tassel=w, head=1 - w); g.fx = False
m.parts.append(dens(g.paint('#ffffff').use('cloth').brush(lambda t: (t.paint(TEAL), t.paint(BONE2, t.band(t.wz, T0[2] - .085, .018)))), .8))

# one sleeve holds up the lantern, the other lies on the heart
sl = lambda t: t.paint(t.ramp(t.wz, [(.45, BONE1), (.8, BONE3)])).shade(.4, t.hollow, PLUM)
m.add(dens(tube([SH + A(.07, .02, -.02), SH + A(-.07, -.03, -.02), (SH + HD) / 2 + A(-.05, -.02, -.035), HD + A(.03, .01, -.01), HD + A(-.015, 0, .012)], [.075, .085, .080, .062, .018], 10, 2, sharp=180).paint('#ffffff').use('cloth').brush(sl), 1.), bones=['chest', 'arm'], power=5)
m.add(dens(tube([(.17, -.02, .60), (.27, -.12, .50), (.19, -.245, .505), (.04, -.262, .55), (.0, -.262, .56)], [.07, .080, .072, .055, .014], 10, 2, sharp=180).paint('#ffffff').use('cloth').brush(sl), 1.), 'chest')
LC = HD - UP * .24; BIG = 1.28
ir = lambda t: (t.paint(INK1), t.paint(BONE2, np.maximum(t.band(t.wz, LC[2] + .13, .018), t.band(t.wz, LC[2] - .150, .018))))
m.add(dens(many([lathe([(1e-4, .175), (.018, .17), (.030, .145), (.085, .115), (.088, .095), (1e-4, .080)], 12, 1, 50), lathe([(1e-4, -.105), (.100, -.108), (.100, -.130), (.06, -.150), (1e-4, -.152)], 12, 1, 50), ring(.036, .009, 10, 5, sharp=180).rot(90, 0, 0).move(0, 0, .20)] + [tube([(.083 * sin(b), .083 * cos(b), -.11), (.083 * sin(b), .083 * cos(b), .09)], .010, 5, 1) for b in np.arange(4) * pi / 2 + pi / 4]).scale(BIG).move(*LC).paint('#ffffff').use('metal').brush(ir), .9), 'lamp')
m.add(dens(lathe([(1e-4, -.105), (.045, -.10), (.072, -.055), (.066, .0), (.036, .045), (1e-4, .082)], 12, 1, 180).scale(BIG * 1.12).move(*LC).paint('#ffffff').use('glow:' + TEAL2).brush(lambda t: t.paint(t.ramp(t.wz - LC[2], [(-.12, TEAL), (-.03, TEAL3), (.10, TEAL2)]))), .8), 'lamp')

# ---------------------------------------------------------------- moves
Z, OPEN = 1e-4, 122


def doors(d): return {'door.L': (0, d, 0), 'door.R': (0, -d, 0)}
def key(*ds): return {k: v for d in ds for k, v in d.items()}


REST = key(doors(OPEN), {'root': dict(scale=1), 'ghost': dict(scale=1, loc=(0, 0, 0), rot=(0, 0, 0)), 'chest': (0, 0, 0), 'head': (0, 0, 0), 'arm': (0, 0, 0), 'lamp': dict(rot=(0, 0, 0), scale=1), 'tassel': (0, 0, 0)})
m.stance({})
m.move('rise', 18, {0: key(REST, doors(0), {'root': dict(scale=Z), 'ghost': dict(scale=(.3, .02, .3), loc=(0, 0, 0))}), 4: {'root': dict(scale=1), **doors(4)}, 7: {'ghost': dict(scale=(.3, .02, .3), loc=(0, 0, 0))}, 11: {**doors(OPEN + 10), 'chest': (-8, 0, 0), 'arm': (0, -30, 0), 'lamp': dict(rot=(0, 20, 0), scale=.4)},
                    14: {'ghost': dict(scale=(.95, 1.10, .95), loc=(0, 0, 0)), 'head': (-6, 0, 0), **doors(OPEN - 3)}, 18: REST}, step=1)
L = 120
sw = lambda s: {'ghost': dict(rot=(0, 2.2 * s, 0), loc=(0, 0, 0), scale=1), 'chest': (0, 2.6 * s, 3 * s), 'head': (0, -2.5 * s, -3 * s), 'lamp': dict(rot=(0, -9 * s, 0), scale=1), 'tassel': (0, -8 * s, 0)}
m.move('idle', L, {0: key(REST, sw(0)), 30: sw(1), 60: sw(0), 90: sw(-1), L: key(REST, sw(0))}, loop=True, step=5)
m.move('work', 24, {0: REST, 7: {'chest': (24, 0, 0), 'head': (16, 0, 0), 'arm': (-6, 26, 0), 'lamp': dict(rot=(-20, -20, 0), scale=1.35), 'tassel': (-30, 0, 0), **doors(OPEN + 8)}, 13: {'chest': (24, 0, 0), 'head': (18, 0, 0), 'arm': (-6, 28, 0), 'lamp': dict(rot=(-20, -20, 0), scale=1.35), 'tassel': (-34, 0, 0)}, 24: REST}, step=1)
if __name__ == '__main__':
    m.finish(out=os.path.join(HERE, '../../build/props/relic_undead'), texture=1024, card=None, ao_tint='#3a2f63', ao=.45, soft=0)
