"""Goalgrim, Keeper of the Last Line: a bear in full goalkeeper's harness. Leg pads like tower shields, a cage before the face, the blocker on one
arm, the great mitt on the other, and a stick as broad as an axe. Replaces bullmitt. Cover monster of the Sports deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Champ('goalgrim', 'Goalgrim, Keeper of the Last Line', role='small', attribute='WATER', type='Beast', level=4,
          atk=1600, defense=1600, accent=ORANGE, range='ranged',
          lore='In nineteen seasons he let nothing pass. Nothing came back out either, and the strikers have learned to shoot from far away and run.')
HIP, CH, NB = V3(0, .14, .80), V3(0, -.04, 1.26), V3(0, -.24, 1.52)
HD = V3(0, -.40, 1.60)
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', HIP, HIP + (0, -.05, .20), 'root')
m.bone('chest', HIP + (0, -.05, .20), NB, 'hips')
m.bone('neck', NB, HD, 'chest')
m.bone('head', HD, HD + (0, -.35, 0), 'neck')
m.limb('leg', [(.27, .12, .80), (.42, -.18, .50), (.44, .06, .15), (.44, -.24, .04)], 'hips', (.15, -1, 0))
m.limb('arm', [(.44, -.08, 1.36), (.76, .08, 1.10), (.78, -.32, .96), (.78, -.52, .90)], 'chest', (.6, 1, -.1), foot=False)

P_ = [tube([HIP + (0, .08, -.10), HIP + (0, .02, .10), CH + (0, .06, .0), CH + (0, .0, .20), NB + (0, .06, .02)], [(.27, .25), (.31, .28), (.40, .33), (.42, .30), (.24, .22)], 22, 6),
      tube([NB + (0, .10, -.04), HD + (0, .06, .02)], [.22, .20], 16, 5)]
for q in (1, -1):
    f = V3(q, 1, 1)
    P_.append(tube([V3(.20, .12, .84) * f, V3(.34, -.04, .66) * f, V3(.42, -.16, .50) * f], [(.18, .22), (.18, .21), (.135, .14)], 16, 6, up=(0, -1, 0)))
    P_.append(tube([V3(.42, -.16, .52) * f, V3(.44, -.02, .32) * f, V3(.44, .05, .14) * f], [.14, .135, .115], 14, 5))
    P_.append(ball((.13, .20, .09), 14, 10).move(*(V3(.44, -.05, .08) * f)))
    P_.append(tube([V3(.24, -.02, 1.36) * f, V3(.46, -.07, 1.38) * f, V3(.64, .02, 1.22) * f, V3(.76, .08, 1.10) * f], [.21, .205, .16, .125], 16, 6))
    P_.append(tube([V3(.76, .08, 1.11) * f, V3(.79, -.12, 1.04) * f, V3(.78, -.32, .96) * f], [.125, .135, .10], 14, 6))
g = m.melt(P_, voxel=.026, smooth=6, tris=6000)


def fur(t):
    """Dark bear's coat in long strokes, warm at the edge."""
    x, y, z = t.wx, t.wy, t.wz
    t.paint(t.ramp(t.n[:, 2] * .7 + (z - .8) * .5, [(-.9, '#1c1020'), (0, '#3a2028'), (.6, '#5c342c'), (1.1, '#8a5238')]))
    s_ = t.noise(.030, 3, 2, on=(x, y, z), stretch=(1, 1, 9))
    t.shade(.22, smoothstep(-s_, .1, .8), '#120a1c').light(.08, smoothstep(s_, .2, .9), '#ffb070').raise_(.006, s_)
    t.shade(.55, t.hollow, '#120a1c')


m.body(g.paint('#ffffff').use('skin').surface('smooth').tile('fur', plain=True).brush(fur), ['hips', 'chest', 'neck', 'head'] + [f'{a}{i}.{k}' for a in ('leg', 'arm') for i in (1, 2, 3) for k in 'LR'])


def pad(cols, trim, rolls=0, sign=None, num=None):
    """Stitched leather over foam: long rolls beside each other, a seam between them, the edge bound."""
    def pat(t, u, v, e):
        if rolls:
            k = np.abs(((u + 1) / 2 * rolls) % 1 - .5) * 2
            t.shade(.55, smoothstep(k, .82, 1), cols[0]).light(.10, smoothstep(k, .4, 0)).raise_(.016, 1 - k ** 3)
        if sign:
            sign(t, u, v, e)
    return forged(cols, trim, .022, pat=pat, shadow='#4a1420')


def bands_(t, u, v, e):
    for a, w, c in ((.30, .060, INK), (.30, .034, CHALK), (.74, .045, INK)):
        t.paint(c, t.soft(w - np.abs(v - a - .06 * np.abs(u)), .004))


# breast: one broad pad with the sign, a plate on the back with the number, a roll of a collar
def crest(t, u, v, e):
    d = np.abs(v - .50 - .26 * np.abs(u))
    t.paint(INK, t.soft(.085 - d, .005)).paint(CHALK, t.soft(.055 - d, .005))
    t.paint(INK, t.soft(.018 - np.abs(v - .30 - .26 * np.abs(u)), .004))


def front(t, u, v, e):
    crest(t, u, v, e)
    kickoff(t, (0, .56), .21, on=(u * .62, 0 * v, v))


m.wrap(HIP + (0, -.02, .06), NB + (0, -.02, -.02), (0, -1, .25), lambda v: 62 + 26 * smoothstep(v, .2, .8), pad(ORANGE3, INK3, 0, front), lift=.03, bulge=.05, flare=(.02, .05), tip=(.08, .02), thick=.045, n=(12, 20), mat='skin', tile_='leather')


def backno(t, u, v, e):
    t.paint(INK, t.soft(.05 - np.abs(v - .16), .005)).paint(CHALK, t.soft(.025 - np.abs(v - .16), .005))
    number(t, '5', (0, .54), .44, on=(u * .62, v * 0, v))


m.wrap(HIP + (0, .06, .04), NB + (0, .08, .0), (0, 1, .35), lambda v: 66 + 22 * smoothstep(v, .2, .8), pad(ORANGE3, INK3, 0, backno), lift=.03, bulge=.05, flare=(.02, .04), thick=.045, n=(12, 20), mat='skin', tile_='leather')
for q in (1, -1):
    f = V3(q, 1, 1)
    # shoulder: a great curved cap that runs out to a point behind the arm
    m.wrap(V3(.30, -.05, 1.46) * f, V3(.78, .10, 1.14) * f, V3(.38 * q, -.05, 1), 104, pad(ORANGE3, GOLD3, 0, bands_), lift=.055, bulge=.075, tip=(.02, .16), flare=(.03, .10), thick=.050, n=(12, 17), mat='bone', tile_='lacquer')

    # the leg pads: tower shields of three rolls, broad above the knee, with a wing at the outer side
    def legs_(t, u, v, e):
        bands_(t, u, v, e)
        d = np.abs(v - .54 - .10 * np.abs(u))
        t.paint(ORANGE, t.soft(.075 - d, .005))
    a0, a1 = V3(.44, -.10, .08) * f, V3(.44, -.24, .92) * f
    m.wrap(a0, a1, V3(.10 * q, -1, .06), lambda v: 80 - 6 * abs(v - .4), pad(CHALK3, ORANGE3, 3, legs_), lift=.045, bulge=.045, flare=(.05, .10), tip=(.0, .10), thick=.085, n=(15, 19), mat='skin', tile_='leather', bone=f'leg2.{"L" if q > 0 else "R"}', least=.17)
    foot = tube([V3(.44, .08, .08) * f, V3(.44, -.12, .08) * f, V3(.44, -.33, .07) * f], [(.12, .075), (.135, .08), (.12, .06)], 14, 4)
    cl = [tube([V3(.44 + x, -.36, .07) * f, V3(.44 + x * 1.15, -.45, .085) * f, V3(.44 + x * 1.25, -.53, .02) * f], [.036, .032, .004], 8, 3) for x in (-.08, 0, .08)]
    k_ = 'L' if q > 0 else 'R'
    m.add(foot.paint('#ffffff').use('skin').surface('smooth').tile('fur', plain=True).brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#1c1020'), (0, '#3a2028'), (1, '#8a5238')])).shade(.5, t.hollow, '#120a1c')), f'leg3.{k_}')
    m.add(join(cl).paint('#f2e2c4').use('bone').surface('smooth').tile('bone', plain=True), f'leg3.{k_}')

# the breeches: one broad guard over the seat, down to the thighs
m.wrap(HIP + (0, .10, .16), HIP + (0, .02, -.22), (0, 1, .1), 112, pad(INK3, ORANGE3, 0, lambda t, u, v, e: t.paint(ORANGE, t.soft(.05 - np.abs(np.abs(u) - .62), .006)).paint(CHALK, t.soft(.02 - np.abs(np.abs(u) - .62), .006))), lift=.035, bulge=.04, tip=(0, .06), flare=(0, .05), thick=.040, n=(10, 24), mat='skin', tile_='leather')

# ---------------------------------------------------------------- the left hand: the mitt, a wide catching jaw of leather
W = V3(.78, -.40, .93)
o = [(-.20, -.10), (-.26, .10), (-.24, .30), (-.13, .43), (.02, .47), (.17, .43), (.28, .31), (.31, .14), (.24, -.04), (.12, -.15), (-.06, -.17)]


def mitt_(t):
    x, z, y = t.x, t.z, t.y
    fr = t.n[:, 1] < -.1
    t.paint(t.ramp(t.n[:, 2] * .6 + z, [(-.6, ORANGE3[0]), (.1, ORANGE3[1]), (.7, ORANGE3[2])]))
    a = np.arctan2(x - .02, z + .10)
    r = np.hypot(x - .02, z + .10)
    k = np.abs((a / .42) % 1 - .5) * 2
    t.shade(.6, smoothstep(k, .84, 1) * (r > .26), '#4a1420').raise_(.012, (1 - k ** 4) * (r > .26))
    web = t.soft(.105 - np.abs(x + .155 - .25 * (z - .2)), .005) * (z > .16) * fr
    t.paint(INK, web)
    for q_ in (1, -1):
        t.paint(CHALK, web * t.soft(.009 - np.abs(((x + q_ * z) / .075) % 1 - .5) * .075, .003))
    palm = 1 - smoothstep(np.hypot((x - .05) / .20, (z - .06) / .17), .92, 1.04)
    t.paint(t.ramp(z, [(-.12, ORANGE3[0]), (.22, '#d8611a')]), palm * fr * (1 - web)).raise_(-.012, palm * fr)
    e = np.abs(np.hypot((x - .05) / .20, (z - .06) / .17) - .98)
    t.paint(CHALK, t.soft(.030 - e, .015) * fr * (1 - web) * t.stripes(a, .22, .55, soft=.01))
    kickoff(t, (0, .16), .13, 'back', on=(-x, y, z))
    t.shade(.5, t.hollow, '#4a1420')


g = plate(o, .10, .13, rings=6, res=3)
g.warp(lambda v: v + np.stack([0 * v[:, 0], -.75 * (np.hypot(v[:, 0], v[:, 2] - .14)) ** 2, 0 * v[:, 0]], 1))
g.p0 = g.v.copy()
m.add(g.scale(1.12).rot(-8, 0, 14).move(*(W + (.02, -.06, .02))).paint('#ffffff').use('skin').surface('smooth').tile('leather', plain=True).brush(mitt_), 'arm3.L')
m.wrap(V3(.77, .02, 1.08), V3(.78, -.34, .95), V3(.35, .1, 1), 100, pad(INK3, ORANGE3), lift=.030, bulge=.03, flare=(.04, .05), thick=.035, n=(8, 14), mat='skin', tile_='leather')

# ---------------------------------------------------------------- the right hand: the blocker, a shield on the back of the fist, and the stick
W2 = V3(-.78, -.40, .93)


def board(t):
    x, z = t.x, t.z
    e = np.minimum(.165 + .02 * z - np.abs(x), .30 - np.abs(z)) + .010
    t.paint(t.ramp(t.n[:, 2] * .5 + z * 1.2, [(-.6, CHALK3[0]), (0, CHALK3[1]), (.6, CHALK3[2])]))
    d = np.abs(z - .06 - .5 * np.abs(x))
    t.paint(ORANGE, t.soft(.050 - d, .004)).paint(INK, t.soft(.020 - np.abs(z + .06 - .5 * np.abs(x)), .004))
    t.paint(INK, t.soft(.026 - e, .004)).raise_(.008, t.soft(.026 - e, .008)).shade(.5, t.hollow, '#4a1420')


g = block((.34, .085, .60), bevel=.035, seg=3)
g.p0 = g.v.copy()
g.warp(lambda v: v + np.stack([0 * v[:, 0], 1.3 * v[:, 0] ** 2 + .35 * np.maximum(v[:, 2], 0) ** 2, 0 * v[:, 0]], 1))
m.add(g.rot(-16, 0, -10).move(*(W2 + (-.02, -.13, .03))).paint('#ffffff').use('skin').surface('smooth').tile('leather', plain=True).brush(board), 'arm3.R')
fist_ = fuse([ball((.095, .10, .10), 14, 10).move(*(W2 + (0, .0, 0)))] + [tube([W2 + V3(.02, -.09, -.055 + .037 * i), W2 + V3(.10, -.05, -.055 + .037 * i)], [.028, .024], 8, 2) for i in range(4)], voxel=.017, smooth=2, tris=700)
m.add(fist_.paint(INK).use('skin').surface('smooth').tile('leather', plain=True), 'arm3.R')
# the stick: a shaft with a broad paddle and a blade like an axe, held across the body
SA, SB = W2 + (.06, .02, .0), None
dn = unit(V3(.62, -.72, -.31))
m.bone('stick', SA, SA + dn * .4, 'arm3.R')
S1, S0 = SA + dn * 1.02, SA - dn * .62
pr = [(-.035, -.62), (.035, -.62), (.035, .10), (.075, .18), (.080, .86), (.30, 1.00), (.34, 1.10), (.10, 1.16), (-.075, 1.10), (-.075, .18), (-.035, .10)]


def wood(t):
    x, z = t.x, t.z
    t.paint(t.ramp(t.n[:, 0] * .4 + x * 2, [(-.5, '#7a4a28'), (0, '#c98a4c'), (.5, '#f0c48a')]))
    s_ = t.noise(.03, 5, 2, stretch=(1, 1, 9))
    t.shade(.22, smoothstep(s_, .2, .9), '#5a2a1c')
    t.paint(INK, t.soft(z - .94 + .3 * x, .004)).paint(ORANGE, t.soft(.030 - np.abs(z - .90 + .3 * x), .004))
    t.paint(CHALK, (z < -.34) * (np.abs((z / .055 + x * 4) % 1 - .5) < .36) * 1.).paint(ORANGE, t.soft(.05 - np.abs(z - .34), .004)).paint(ORANGE, t.soft(.05 - np.abs(z - .52), .004)).shade(.4, t.hollow, DUSK)


g = extrude(pr, .055, bevel=.014)
g.p0 = g.v.copy()
m.add(g.aim(SA, dn, (-.2, -.6, 1)).paint('#ffffff').use('bone').surface('smooth').tile('bark', plain=True).brush(wood), 'stick')

# ---------------------------------------------------------------- the head: a bear's skull in a mask, eyes behind the cage
at = lambda x, y, z: HD + V3(x, y, z)
skull = fuse([ball((.200, .205, .180), 20, 14).move(*at(0, -.03, .06)), tube([at(0, -.12, .0), at(0, -.26, -.03), at(0, -.37, -.045)], [(.135, .11), (.095, .085), (.072, .062)], 14, 5),
              *[ball((.10, .10, .10), 12, 8).move(*at(q * .13, .0, -.03)) for q in (1, -1)]], voxel=.020, smooth=4, tris=2200)


def face(t):
    fur(t)
    x, y, z = np.abs(t.wx), t.wy - HD[1], t.wz - HD[2]
    t.paint('#0c0710', 1 - smoothstep(np.hypot(x / .036, np.hypot(y + .43, (z + .02)) / .030), .8, 1.1))
    t.paint('#0c0710', smoothstep(-y, .08, .14) * smoothstep(z, -.05, 0) * (z < .13) * .9)


m.add(skull.paint('#ffffff').use('skin').surface('smooth').tile('fur', plain=True).brush(face), 'head')
m.tree = BVHTree.FromPolygons([tuple(p) for p in skull.v], skull.f)


def helm(t, u, v, e):
    """Three stripes over the crown that run together at the brow."""
    a = np.abs(u)
    t.paint(CHALK, t.soft(.105 - a, .006)).paint(INK, t.soft(.060 - a, .006))
    t.paint(INK, t.soft(.030 - np.abs(a - .62 + .25 * v), .006)).paint(CHALK, t.soft(.030 - np.abs(a - .52 + .25 * v), .006))


# the mask: one shell from the brow over the crown, with a peak that shades the eyes, and cheek guards
m.wrap(at(0, -.24, .035), at(0, .17, .035), (0, 0, 1), lambda v: 96, forged(ORANGE3, GOLD3, .016, pat=helm, shadow='#5a1420'), lift=.026, bulge=.01, tip=(.075, .06), flare=(.055, .03), thick=.026, n=(15, 25), mat='bone', tile_='lacquer', bone='head', turn=0)
for q in (1, -1):                                                             # round ears through the shell, and a fin from the brow over the crown
    e_ = plate([(-.075, -.02), (.075, -.02), (.085, .06), (.045, .125), (-.045, .125), (-.085, .06)], .045, -.02, rings=3, res=3)
    e_.p0 = e_.v.copy()
    m.add(e_.rot(-10, q * 24, q * -18).move(*at(q * .175, .035, .215)).paint('#ffffff').use('skin').surface('smooth').tile('fur', plain=True).brush(lambda t: t.paint('#4a2a28').paint('#1c1020', (1 - smoothstep(np.hypot(t.x / .05, (t.z - .05) / .05), .8, 1.1)) * (t.n[:, 1] < 0))), 'head')
fin = extrude([(-.30, .02), (-.16, .10), (.02, .155), (.22, .175), (.40, .12), (.27, .055), (.20, -.03), (0, .03), (-.18, .0)], .045, bevel=.014)
fin.p0 = fin.v.copy()
m.add(fin.rot(0, 0, 90).move(*at(0, -.0, .235)).paint('#ffffff').use('bone').surface('smooth').tile('lacquer', plain=True).brush(lambda t: t.paint(t.ramp(t.z, [(0, CHALK3[0]), (.10, CHALK), (.18, '#ffffff')])).paint(ORANGE, t.soft(.020 - np.abs(t.z - .06 - .15 * t.x), .004))), 'head')
bars = []
for z, r_, y_ in ((-.005, .205, -.30), (-.065, .200, -.33), (-.125, .180, -.32)):
    bars.append(tube([at(-r_, -.06, z + .01), at(-r_ * .78, y_ * .72, z), at(-r_ * .34, y_ - .155, z), at(r_ * .34, y_ - .155, z), at(r_ * .78, y_ * .72, z), at(r_, -.06, z + .01)], .0145, 8, 5))
for x in (-.075, .075):
    bars.append(tube([at(x, -.27, .085), at(x * 1.05, y_ - .125, .02), at(x * 1.0, -.485, -.065), at(x * .9, -.455, -.13), at(x * .8, -.34, -.175)], .0145, 8, 4))
bars.append(tube([at(-.185, -.05, -.12), at(-.10, -.27, -.175), at(.10, -.27, -.175), at(.185, -.05, -.12)], .022, 8, 5))
m.add(join(bars).paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#8a93a8'), (0, '#dfe5ee'), (1, '#ffffff')])).shade(.5, t.hollow, INK)), 'head')
m.slit('head', at(.088, -.215, .052), (.42, -.90, .05), .056, slant=26, glow='#ffd54a', h=.34, lift=.012)
teeth = [tube([at(q * .035, -.40, -.085), at(q * .040, -.415, -.12), at(q * .036, -.405, -.155)], [.014, .012, .002], 8, 2) for q in (1, -1)]
m.add(join(teeth).paint('#fff2d8').use('bone').surface('smooth').tile('bone', plain=True), 'head')

# ---------------------------------------------------------------- light: the puck with its tail of fire, the net
PK = V3(0, -1.15, .95)
m.bone('fx_puck', PK, PK + (0, 0, .3), 'root')
g = lathe([(0, -.05), (.12, -.05), (.135, -.03), (.135, .03), (.12, .05), (0, .05)], 24, 1, 60)
m.add(g.move(*PK).paint(INK, alpha=1).use('fx'), 'fx_puck', fx=True)
for i in range(5):
    k = i / 4
    m.add(ball((.17 - .10 * k, .26, .13 - .08 * k), 12, 8).move(*(PK + (0, .10 + .26 * i, .0))).paint(mix('#fff1b0', '#ff5a18', k), alpha=.60 - .42 * k).use('fx'), 'fx_puck', fx=True)
cut(m, 'fx_swing', (-.10, -1.0, .85), .95, (70, 250), .20, 0)
shock(m, 'fx_hit', (0, -6.3, .95), .8, flat=False)
shock(m, 'fx_floor', (0, -.35, .04), .95)
m.bone('fx_ward', (0, -1.0, 1.0), (0, -1.0, 1.4), 'root')
net(m, 'fx_ward', (0, -1.0, 1.0), 2.3, 1.8)

m.soft = []
m.ready({'hips': dict(rot=(7, 0, -8), loc=(0, 0, -.03)), 'chest': (7, 0, 10), 'neck': (-4, 0, 0), 'head': (-4, 0, 2)},
        {'legL': (.10, -.10, 0), 'legR': (-.10, .10, 0), 'armL': dict(c=(.10, -.10, .22), r=(-16, 0, 10)), 'armR': dict(c=(.02, .0, .02), r=(0, 0, 0))})
m.play('idle', 84, {21: {'hips': dict(loc=(.02, 0, -.025)), 'chest': (-2, 0, 0), 'head': (2, 0, 5)}, 42: {'hips': dict(loc=(.045, 0, 0), rot=(0, 1.5, 0)), 'chest': (0, 0, 2), 'head': (0, 0, 9)}, 63: {'hips': dict(loc=(-.02, 0, -.025)), 'chest': (-2, 0, -1), 'head': (2, 0, -3)}},
       {'armL': {42: dict(c=(0, -.03, .05), r=(-6, 0, 0))}, 'armR': {42: dict(c=(0, 0, .02), r=(3, 0, 0))}}, loop=True)
AT = {10: {'hips': dict(loc=(.05, .10, -.10), rot=(2, 0, -16)), 'chest': (4, 0, -26), 'head': (0, 0, 32)},
      15: {'hips': dict(loc=(.05, .11, -.11), rot=(2, 0, -18)), 'chest': (4, 0, -28), 'head': (0, 0, 34)},
      20: {'hips': dict(loc=(-.02, -.14, -.12), rot=(8, 0, 10)), 'chest': (9, 0, 14), 'head': (0, 0, -16)},
      26: {'hips': dict(loc=(-.04, -.18, -.09), rot=(6, 0, 16)), 'chest': (4, 0, 22), 'head': (0, 0, -26)},
      38: {'hips': dict(loc=(-.03, -.14, -.07), rot=(4, 0, 12)), 'chest': (2, 0, 16), 'head': (0, 0, -20)},
      52: {'hips': dict(loc=(0, 0, -.02), rot=(0, 0, 0)), 'chest': (0, 0, 0), 'head': (0, 0, 0)}}
m.play('attack', 63, AT, {'legL': {14: dict(g=(0, 0, 0)), 18: dict(g=(.02, -.16, .10)), 21: dict(g=(.02, -.30, 0)), 40: dict(g=(.02, -.30, 0)), 46: dict(g=(.01, -.14, .08)), 51: dict(g=(0, 0, 0))},
       'armR': {10: dict(c=(-.26, .34, .40), r=(60, 0, 20)), 15: dict(c=(-.28, .38, .46), r=(70, 0, 24)), 20: dict(c=(.30, -.22, .06), r=(-24, 0, 0)), 26: dict(c=(.50, -.22, .22), r=(-60, 0, -20)), 38: dict(c=(.40, -.16, .16), r=(-40, 0, -14)), 52: dict(c=(0, 0, 0), r=(0, 0, 0))},
       'armL': {10: dict(c=(.0, -.10, .10)), 20: dict(c=(.14, .22, .06)), 38: dict(c=(.12, .18, .06)), 52: dict(c=(0, 0, 0))}},
       merge(show('fx_swing', (18, .4), (21, 1), (26, 1.05), (29, (1.1, .02, 1.1))), show('fx_puck', (19, .7, (0, .1, -.6)), (21, 1, (0, -.5, -.35)), (31, 1.25, (0, -5.0, .1)), (33, .5, (0, -5.5, .1))),
             show('fx_hit', (31, .2), (38, 1.1), (43, (1.25, 1.25, .02)))), hit=32)
m.play('defend', 60, {7: {'hips': dict(loc=(0, .02, -.24), rot=(4, 0, 6)), 'chest': (8, 0, -8), 'neck': (6, 0, 0), 'head': (4, 0, 0)}, 12: {'hips': dict(loc=(0, .06, -.27), rot=(4, 0, 6)), 'chest': (9, 0, -8), 'neck': (6, 0, 0), 'head': (4, 0, 0)},
                      38: {'hips': dict(loc=(0, .02, -.24), rot=(4, 0, 6)), 'chest': (8, 0, -8), 'neck': (6, 0, 0), 'head': (4, 0, 0)}, 48: {'hips': dict(loc=(0, -.01, .02)), 'chest': (-3, 0, 0), 'neck': (0, 0, 0), 'head': (-3, 0, 0)}},
       {'legL': {6: dict(g=(-.12, .02, 0)), 40: dict(g=(-.12, .02, 0))}, 'legR': {6: dict(g=(.12, -.14, 0)), 40: dict(g=(.12, -.14, 0))},
        'armL': {7: dict(c=(-.34, -.16, .24), r=(-20, 0, 20)), 38: dict(c=(-.34, -.16, .24), r=(-20, 0, 20))}, 'armR': {7: dict(c=(.26, -.12, .20), r=(-10, 0, -10)), 38: dict(c=(.26, -.12, .20), r=(-10, 0, -10))}},
       merge(show('fx_ward', (8, .2), (13, 1), (36, 1), (41, (1.05, .02, 1.05))), show('fx_floor', (8, .2), (16, 1.1), (21, (1.2, .02, 1.2)))), guard=(7, 38))
m.play('summon', 60, {0: {'hips': dict(loc=(0, .06, -.32), rot=(22, 0, 8)), 'chest': (26, 0, -10), 'neck': (18, 0, 0), 'head': (16, 0, 0)}, 14: {'hips': dict(loc=(0, .06, -.34), rot=(23, 0, 8)), 'chest': (27, 0, -10), 'neck': (18, 0, 0), 'head': (16, 0, 0)},
                      25: {'hips': dict(loc=(0, .02, .05), rot=(-8, 0, 6)), 'chest': (-14, 0, -8), 'neck': (-10, 0, 0), 'head': (-12, 0, 0)}, 38: {'hips': dict(loc=(0, .02, .03), rot=(-6, 0, 6)), 'chest': (-11, 0, -8), 'neck': (-8, 0, 0), 'head': (-10, 0, 0)},
                      49: {'hips': dict(loc=(0, 0, -.05)), 'chest': (2, 0, 0), 'neck': (0, 0, 0), 'head': (0, 0, 0)}},
       {'armL': {0: dict(c=(-.20, -.06, .10)), 14: dict(c=(-.20, -.06, .10)), 25: dict(c=(.24, .10, .34), r=(-20, 0, -20)), 38: dict(c=(.22, .08, .30), r=(-18, 0, -18))}, 'armR': {0: dict(c=(.20, -.06, .06)), 14: dict(c=(.20, -.06, .06)), 25: dict(c=(-.20, .10, .30), r=(-50, 0, 20)), 38: dict(c=(-.18, .08, .26), r=(-46, 0, 18))}},
       show('fx_floor', (22, .2), (33, 1.4), (39, (1.55, .02, 1.55))))

if __name__ == '__main__':
    m.finish(card=dict(clip="idle", frame=0, yaw=28, pitch=-5, zoom=1.50, shift=(.023, .003)), soft=0)
