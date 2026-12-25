"""Kasaguro, Blade in the Rain: an old umbrella that hops on one leg. A great canopy of oiled paper with a storm painted round it and the moon at its top, one eye,
one strong leg in a wooden shoe, two short arms of rope. It closes to strike: then the umbrella is a blade (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Yokai('kasaguro', 'Kasaguro, Blade in the Rain', attribute='WATER', type='Warrior', level=4, atk=1800, defense=1000, range='melee', reach=3.2, role='small', accent='#9fe0ff',
          lore='He asks for shelter in fair weather, and the innkeepers have learned to say yes. When the rain stops, it is not because the clouds have gone.')

# ---------------------------------------------------------------- the canopy: ribs that open and close about the crown
NR, ZT, LR = 12, 2.10, 1.04                                                 # ribs, height of the crown, length of a rib
OPEN = math.radians(61)                                                     # as modelled: angle of a rib from the upright
m.bone('hop', (0, 0, .02), (0, 0, .3), 'root')
m.bone('body', (0, 0, .92), (0, 0, 1.3), 'hop')
m.bone('top', (0, 0, ZT), (0, 0, ZT + .2), 'body')
RA = [2 * pi * (i + .5) / NR for i in range(NR)]
rib = lambda a, s: A(0, 0, ZT) + np.stack([s * sin(OPEN) * sin(a), -s * sin(OPEN) * cos(a), -s * cos(OPEN) + .10 * s * s - .10 * s], -1)
for i, a in enumerate(RA):
    m.bone(f'rib{i}', rib(np.array(a), np.array(.03)), rib(np.array(a), np.array(LR)), 'top')
EY = A(0, -.235, 1.33)
m.bone('eye', EY, EY + A(0, 0, .1), 'body'); m.bone('lid', EY + A(0, .02, 0), EY + A(.1, .02, 0), 'body')
m.bone('leg1', (0, 0, .92), (0, -.05, .52), 'body'); m.bone('leg2', (0, -.05, .52), (0, 0, .20), 'leg1'); m.bone('foot', (0, 0, .20), (0, -.2, .12), 'leg2')
AR = [(.235, -.02, 1.24), (.42, .0, 1.02), (.50, -.20, .84)]
m.bone('arm1.L', AR[0], AR[1], 'body'); m.bone('arm2.L', AR[1], AR[2], 'arm1.L'); m.bone('hand.L', AR[2], A(*AR[2]) + A(.02, -.12, -.03), 'arm2.L')
TG = spline(np.array([(0, -.12, 1.10), (0, -.30, 1.10), (.02, -.42, .98), (.0, -.46, .80), (-.03, -.56, .70)]), 6)
tong = m.chain('tong', [TG[i] for i in (3, 10, 17, 24)], 'body')
m.mirror_bones()


def canopy(t):
    a = np.arctan2(t.wx, -t.wy); r = np.hypot(t.wx, t.wy)
    up = t.n[:, 2] > 0
    q = r / (LR * sin(OPEN))
    u = a * .60
    wash(t, q, [(0, N2), (.5, N1), (1, N0)], INK, .35)
    # the storm: a sea that runs round the rim, seen best from above
    v = (1 - q) * .87
    d = surf(t, u, v, .305, .125, .60, 9, N0, P1, P2, lines=4, step=.052, relief=.010)
    for k in range(3):                                                      # rain, three slanting strokes in every second field
        f = ((a / (2 * pi) * NR * .5 + .16 * k + .10 * (v - .5) / .3) % 1 - .5) * 2 * pi / NR * 2 * r
        t.paint(N3, t.soft(.007 - np.abs(f)) * smoothstep(np.abs(v - .54 + .03 * k), .085, .06) * .9)
    ribs = np.abs(((a / (2 * pi) * NR) % 1) - .5 - 0) * 2 * pi / NR * r
    t.shade(.6, smoothstep(np.abs(ribs), .030, .0), INK).raise_(.006, t.soft(.012 - np.abs(ribs), .006))
    moon(t, 0, 0, .255, (t.wx, t.wy, up * 1.0))
    top_ = (t.wx, t.wy, up * 1.0)                                          # for his own side: a second eye on the back of the paper, asleep
    lid_ = stroke(t, [(-.21, .40), (-.10, .475), (.02, .49), (.12, .465), (.21, .40)], .050, top_, seed=4, dry=.1, taper=.5)
    for x_ in (-.13, 0, .13):
        lid_ = np.maximum(lid_, stroke(t, [(x_, .475), (x_ * 1.25, .56)], .030, top_, dry=.1))
    t.paint(P1, lid_).raise_(.006, lid_)
    hem(t, .030, v, .040)
    in_ = (~up) * 1.0                                                       # below: paper, its ribs, the light of a lamp
    t.paint(t.ramp(q, [(0, V0), (.45, V1), (1, '#f0a070')]), in_).paint(INK, t.soft(.011 - np.abs(ribs)) * in_)


M, NA = 11, NR * 8
q = np.linspace(.03, 1, M)
a = np.linspace(0, 2 * pi, NA, endpoint=False)
sag = np.abs(cos(a * NR / 2))                                               # 1 between, 0 on ... the ribs stand proud, the paper hangs between them
P = np.array([rib(a, np.full(NA, s * LR * 1.0)) for s in q])
hang = (1 - np.abs(sin((a - RA[0]) * NR / 2)) * 1.0)
mid = np.abs(sin((a - RA[0]) * NR / 2)) ** 1.3
P[..., 2] -= (mid[None] * .050 * q[:, None])
P[..., :2] *= (1 - .055 * mid[None] * q[:, None] ** 2)[..., None]
inn = P.copy(); inn[..., 2] -= .016; inn[..., :2] *= .985
g = sheet(P, inn, True)
f = (np.tile(np.tile(a, M), 2) / (2 * pi) * NR - .5) % NR
j, w1 = f.astype(int) % NR, f % 1
s = np.tile(np.repeat(q, NA), 2)
W = {f'rib{i}': ((j == i) * (1 - w1) + ((j + 1) % NR == i) * w1) * smoothstep(s, .02, .16) for i in range(NR)}
W['top'] = 1 - smoothstep(s, .02, .16)
g.w = ('map', W, 0)
m.add(g.brush(canopy))


def lac(c0, c1, c2):
    return lambda t: wash(t, t.n[:, 2], [(-1, c0), (.1, c1), (1, c2)], INK)


knob = turned([(.085, -.03), (.088, .02), (.060, .05), (.034, .10), (.040, .15), (.022, .20), (0, .215)], 20, 3).move(0, 0, ZT + .01)
m.add(knob.brush(lambda t: (wash(t, t.n[:, 2], [(-1, V0), (.1, V1), (1, V2)], V0), gold(t, t.band(t.z, .035, .022)))), 'top')


def trunk(t):
    """The body under the canopy: old paper wound round the pole, with the face."""
    a = np.arctan2(t.wx, -t.wy); z = t.wz; u = a * .22
    wash(t, z, [(.86, P0), (1.2, P1), (1.7, P2)], V0, .5)
    for k in range(6):                                                      # the folds of a closed umbrella
        fold(t, ((a + .5) / (2 * pi) * 6 - k + 3) % 6 * .23 - .60, .045, .25, .008)
    paper(t, 3, .4)
    d = np.hypot(t.wx / .165, (z - EY[2]) / .150)
    fr = t.wy < 0
    t.paint(V1, t.soft((1 - d) * .15) * fr).paint(INK, t.band(d * .15, .152, .020) * fr)
    t.paint(INK, stroke(t, [(-.22, 1.545), (-.05, 1.500), (.10, 1.515), (.21, 1.60)], .060, seed=3, dry=.4))      # the brow
    y0 = 1.105 + 1.4 * t.wx ** 2                                            # the mouth, from ear to ear
    h = .052 * np.sqrt(np.clip(1 - (t.wx / .19) ** 2, 0, 1))
    mth = t.soft(h - np.abs(z - y0)) * fr
    t.paint(INK, t.soft(h + .014 - np.abs(z - y0)) * fr * (np.abs(t.wx) < .205)).paint(V0, mth)
    for sx in range(-3, 4):                                                 # teeth as the brush gives them
        t.paint(P2, t.soft(.030 - np.abs(t.wx - sx * .052) * 1.9 - (y0 + h - z)) * mth)
    hem(t, .905, z, .05)


m.add(turned([(.0, .85), (.115, .86), (.185, .93), (.235, 1.10), (.245, 1.32), (.205, 1.62), (.120, 1.90), (.06, 2.07)], 36, 4, 'cloth').brush(trunk), 'body')
m.add(eye(.118, .20).move(*EY), 'eye')
lid = lid_shell((.136, .114, .136))
m.add(lid.rot(-20, 0, 0).rot(0, 9, 0).move(*(EY + A(0, .012, 0))).brush(lambda t: (wash(t, t.z, [(0, V0), (.15, V1)]), t.paint(INK, t.soft(.018 - t.z)))), 'lid')


def tongue(t):
    v = t.z / t.z.max()
    wash(t, v, [(0, V0), (.4, V1), (1, V2)], V0, .6)
    t.shade(.6, t.band(t.x, 0, .014, .016) * (t.y < .05) * (v < .93), V0).raise_(-.006, t.band(t.x, 0, .016, .016) * (v < .93))


g = sweep(TG, FRONT * .5 + UP, .072 * np.interp(np.linspace(0, 1, len(TG)), [0, .5, .85, .97, 1], [.8, 1, .95, .55, .2]), .020, .30, 14).use('skin')
m.add(chain_w(m, g, tong, np.interp(g.t, [0, .1, 1], [0, 0, 3])).brush(tongue))


def leg(t):
    """One leg: skin like night, a painted wave of a tattoo, bandages at the ankle."""
    wash(t, t.wz, [(.1, N0), (.5, N1), (.9, N2)], INK)
    a = np.arctan2(t.wx, -t.wy) * .10
    fans(t, a, t.wz, .062, t.soft(t.wz - .60) * t.soft(.84 - t.wz), N3, .8)
    k = t.soft(t.wz - .22) * t.soft(.44 - t.wz)
    t.paint(t.ramp(t.wz, [(.22, P0), (.44, P2)]), k).shade(.5, t.stripes(t.wz + .35 * a, .055, .14) * k, V0).raise_(.006, k)
    hem(t, .465, t.wz, .022)


L_ = fuse([tube([(0, 0, .96), (0, -.02, .74), (0, -.05, .52), (0, .005, .34), (0, 0, .20)], [(.135, .135), (.125, .13), (.090, .095), (.082, .092), (.060, .064)], 20, 5),
           tube([(0, .075, .175), (0, -.03, .17), (0, -.16, .155), (0, -.24, .145)], [(.062, .050), (.078, .055), (.095, .042), (.080, .030)], 18, 4)], .018, 4, 3600)
L_.p0 = L_.v.copy()
m.add(L_.brush(leg), bones=['body', 'leg1', 'leg2', 'foot'], power=6)


def wood(t):
    wash(t, t.n[:, 2], [(-1, INK), (.2, V0), (1, V1)], INK)
    gold(t, t.band(t.wz, .108, .010) * (np.abs(t.n[:, 2]) < .5))
    for sx in (1, -1):
        t.paint(P1, t.line([(0, -.20), (sx * .05, -.12), (sx * .095, -.02)], .028, 'top')).raise_(.006, t.line([(0, -.20), (sx * .05, -.12), (sx * .095, -.02)], .028, 'top'))


m.add(block((.22, .40, .042), bevel=.012).move(0, -.075, .112).use('bone').brush(wood), 'foot')
for y in (-.17, .03):
    m.add(block((.19, .055, .10), taper=1.0, bevel=.010).move(0, y, .050).use('bone').brush(wood), 'foot')


def ropep(t):
    rope(t, P0, P2, .075, line=V1)
    v = t.z / t.z.max()
    t.paint(N1, t.soft((v - .80) * .5)).paint(V1, t.band(v, .80, .035))


m.add(chain_w(m, tube([AR[0], (.34, .01, 1.15), AR[1], (.48, -.09, .92), AR[2]], [.040, .046, .048, .046, .044], 14, 5, sharp=180).use('cloth'), ['arm1.L', 'arm2.L'], 0).brush(ropep), bones=['arm1.L', 'arm2.L'], power=6, mirror=True)
fist = fuse([ball((.074, .080, .070), 16, 10).move(*(A(*AR[2]) + A(.005, -.055, -.02)))] + [tube([A(*AR[2]) + A(x, -.075, .035), A(*AR[2]) + A(x, -.140, .01), A(*AR[2]) + A(x, -.125, -.055)], .026, 8, 3) for x in (-.050, -.012, .026, .060)], .014, 3, 1500)
fist.p0 = fist.v.copy()
m.add(fist.brush(lambda t: wash(t, t.n[:, 2], [(-1, INK), (0, N1), (1, N2)], INK)), 'hand.L', mirror=True)

# ---------------------------------------------------------------- effects: water and ink
END = A(0, -3.0, .95)
fx_cut(m, 'fx_cut', END, unit(A(.9, -.15, .35)), A(0, -1, -.1), 1.35, .42, cols=('#eaf6ff', N3, N1))
fx_mist(m, 'fx_burst', END, .8, 7, 5, (N1, N2, N3), .6, .5)
fx_drops(m, 'fx_drops', END, 12, .95, .055, col=(N0, N3))
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .04, UP, 1.0, .18, (P1, N2), .75)
fx_ring(m, 'fx_pool', (0, 0, .03), UP, .85, .14, (P1, N2), .7)
fx_mist(m, 'fx_fog', (0, 0, .10), .95, 7, 2, (N1, N2, N3), .5, .14)
fx_drops(m, 'fx_splash', (0, -.95, 1.25), 12, .85, .050, 5, (N0, N3), (0, -.4, .3))

# ---------------------------------------------------------------- moves
FOOT = A(0, 0, .20)


def ribs(deg_=0.0, wave_=0.0, f=0.0):
    """Opens (+) or closes (-) all ribs by degrees from how they are built (61 from the upright)."""
    return {f'rib{i}': (-deg_ * cos(a) - 0, -deg_ * sin(a), 0) for i, a in enumerate(RA)}


SHUT = -37


def live_for(L, dg, foot=None, wob=2.0):
    """dg: {frame: degrees} of the ribs, foot: {frame: (y, z, tip)}; the ribs flutter a little one after the other."""
    x = sorted(dg); D = pchip(x, [dg[k] for k in x], np.arange(L + 1))
    ft = dict(foot or {}); ft.setdefault(0, (0, 0, 0)); ft.setdefault(L, (0, 0, 0)); y = sorted(ft)
    F = np.stack([pchip(y, [ft[k][i] for k in y], np.arange(L + 1)) for i in range(3)], 1)

    def live(a, f):
        for i, an in enumerate(RA):
            d = -(D[f] + wob * math.sin(2 * pi * f / 45 + i * 2 * pi / 3) * (1 - min(1, abs(D[f]) / 30)))
            a._set(f'rib{i}', Quaternion((cos(an), sin(an), 0), math.radians(d)))
        r = quat((F[f][2], 0, 0))
        a.reach('leg1', 'leg2', 'foot', FOOT + A(0, F[f][0], F[f][1]), (0, -1, 0), r)
    return live


m.stance({'body': dict(rot=(-19, 0, 0), loc=(0, .04, -.05)), 'arm1.L': (0, -8, 0), 'arm1.R': (0, 8, 0), 'arm2.L': (-25, 0, 0), 'arm2.R': (-25, 0, 0)})
SOFT = [dict(bones=tong, w=.5, gain=.9, amp=5, phase=.4, most=45)]
arms = lambda a1=(0, 0, 0), a2=(0, 0, 0): {**{k: v['rot'] for k, v in both('arm1', *a1).items()}, **{k: v['rot'] for k, v in both('arm2', *a2).items()}}
m.move('idle', 84, merge({0: {}, 21: {'body': dict(loc=(0, 0, -.045), rot=(2, 0, 3))}, 42: {'body': dict(loc=(0, 0, .015), rot=(0, 0, 0)), **arms((0, -6, 0))}, 63: {'body': dict(loc=(0, 0, -.045), rot=(2, 0, -3))}, 84: {}},
                         {f: {'lid': k} for f, k in ((50, (0, 0, 0)), (54, (42, 0, 0)), (59, (0, 0, 0)))}), live_for(84, {0: 0, 21: 3, 42: -4, 63: 3, 84: 0}), SOFT, loop=True, step=3)
HIT = 27
K = {0: {}, 9: {'body': dict(loc=(0, .10, -.30), rot=(16, 0, 0)), 'lid': (24, 0, 0), **arms((20, 10, 0), (-20, 0, 0))},
     17: {'body': dict(loc=(0, -.25, .62), rot=(-20, 0, 0)), 'lid': (0, 0, 0), **arms((0, -40, 0), (0, 0, 0)), 'leg1': (-10, 0, 0)},
     22: {'body': dict(loc=(0, -.62, .74), rot=(40, 0, 0)), **arms((60, 0, 0), (0, 0, 0))},
     HIT: {'body': dict(loc=(0, -1.18, .28), rot=(118, 0, 0)), 'lid': (-10, 0, 0), **arms((75, 10, 0), (20, 0, 0))},
     33: {'body': dict(loc=(0, -1.26, .24), rot=(119, 0, 0)), 'lid': (-10, 0, 0), **arms((75, 10, 0), (20, 0, 0))},
     42: {'body': dict(loc=(0, -.80, .10), rot=(30, 0, 0)), **arms((0, -30, 0))}, 52: {'body': dict(loc=(0, -.25, .02), rot=(-6, 0, 0))}, 64: {}}
K[HIT]['top'] = dict(rot=(0, 0, 0)); K[17]['top'] = dict(rot=(0, 0, 0))
for f, z in ((17, 0), (22, 140), (HIT, 280), (33, 360)):
    K.setdefault(f, {}).setdefault('top', {}); K[f]['top'] = dict(rot=(0, 0, z))
K[34] = {'top': dict(rot=(0, 0, 360))}; K[64]['top'] = dict(rot=(0, 0, 360))
show(K, 'fx_cut', (HIT - 3, .35, (0, 1.2, .2)), (HIT, 1.0, (0, 0, 0)), (HIT + 5, 1.08, (0, -.12, 0)), (HIT + 11, 0, (0, -.25, 0)))
show(K, 'fx_burst', (HIT, .3), (HIT + 6, 1.0, (0, 0, 0), (0, 0, 40)), (HIT + 13, 1.1, (0, 0, .1), (0, 0, 80)), (HIT + 18, 0, (0, 0, .2), (0, 0, 100)))
show(K, 'fx_drops', (HIT, .2), (HIT + 6, 1.0), (HIT + 11, 1.1, (0, 0, -.25)), (HIT + 14, 0, (0, 0, -.45)))
show(K, 'fx_ring', (HIT + 1, .2), (HIT + 7, 1.05), (HIT + 11, 1.2), (HIT + 14, 0))
show(K, 'fx_pool', (12, .2), (18, 1.0), (23, 1.2), (26, 0))
SM = {'scale': .45}
for f_ in (20, 34):
    for b_ in ('eye', 'lid'):
        K.setdefault(f_, {}).setdefault(b_, {})
        K[f_][b_] = {**(K[f_][b_] if isinstance(K[f_][b_], dict) else dict(rot=K[f_][b_])), **SM}
for f_ in (15, 41):
    for b_ in ('eye', 'lid'):
        K.setdefault(f_, {})[b_] = dict(scale=1.0)
m.move('attack', 64, K, live_for(64, {0: 0, 9: -8, 15: 10, 20: SHUT, 34: SHUT, 42: 16, 50: -4, 64: 0}, {9: (0, 0, 0), 12: (0, 0, 0), 17: (-.28, .48, 40), 22: (-.50, .72, 60), HIT: (-.62, .62, 84), 33: (-.70, .56, 84), 40: (-.55, .02, 10), 44: (-.55, 0, 0), 52: (-.30, .14, 14), 58: (0, 0, 0)}), SOFT, hit=HIT)
# Guard: it bows and holds the open canopy against the blow, spinning.
G = lambda z, y=0, r=95: {'body': dict(loc=(0, .16 + y, -.18), rot=(r, 0, 0)), 'top': dict(rot=(0, 0, z)), 'lid': (22, 0, 0), **arms((40, 20, 0), (-30, 0, 0))}
K = {0: {}, 5: {'body': dict(loc=(0, .06, .04), rot=(-12, 0, 0))}, 12: G(0), 24: G(120), 28: G(170, .14, 101), 36: G(260), 45: G(360), 46: {'top': dict(rot=(0, 0, 360))}, 54: {'body': dict(loc=(0, 0, .03), rot=(-6, 0, 0))}, 64: {'top': dict(rot=(0, 0, 360))}}
show(K, 'fx_splash', (26, .3), (32, 1.0), (38, 1.12, (0, -.1, -.3)), (42, 0, (0, -.1, -.55)))
show(K, 'fx_pool', (10, .3), (16, 1.0), (45, 1.1), (54, 0)); show(K, 'fx_fog', (8, .3), (16, 1.0, (0, 0, 0), (0, 0, 40)), (45, 1.05, (0, 0, 0), (0, 0, 120)), (54, 0, (0, 0, 0), (0, 0, 150)))
m.move('defend', 64, K, live_for(64, {0: 0, 5: -20, 12: 24, 45: 24, 54: -6, 64: 0}), SOFT, guard=(12, 46))
# Arrival: a closed umbrella falls out of the rain, stands on its point of shoe, and opens.
D = lambda z, r=0: {'body': dict(loc=(0, 0, z), rot=(r, 0, 0)), 'lid': (44, 0, 0), **arms((0, 38, 0), (10, 0, 0))}
K = {0: D(1.7), 13: D(-.02), 17: D(-.26, 6), 24: D(-.10), 33: {'body': dict(loc=(0, 0, .10), rot=(-14, 0, 0)), 'lid': (-10, 0, 0), **arms((0, -60, 0))}, 42: {'body': dict(loc=(0, 0, -.06), rot=(4, 0, 0)), 'lid': (0, 0, 0), **arms((0, -30, 0))}, 60: {}}
for f, z in ((0, -380), (13, -180), (24, -150), (33, 0), (60, 0)):
    K[f]['top'] = dict(rot=(0, 0, z))
show(K, 'fx_pool', (12, .2), (19, 1.1), (25, 1.4), (29, 0)); show(K, 'fx_drops', (29, .3, (0, 3.0, .6)), (35, 1.1, (0, 3.0, .6)), (41, 1.2, (0, 3.0, .2)), (45, 0, (0, 3.0, 0)))
show(K, 'fx_fog', (12, .3), (20, 1.0, (0, 0, 0), (0, 0, 30)), (36, 1.15, (0, 0, 0), (0, 0, 80)), (48, 0, (0, 0, .1), (0, 0, 110)))
for f_, v_ in ((0, .45), (25, .45), (31, 1.0), (60, 1.0)):
    for b_ in ('eye', 'lid'):
        q_ = K.setdefault(f_, {}).get(b_, {})
        K[f_][b_] = {**(q_ if isinstance(q_, dict) else dict(rot=q_)), 'scale': v_}
m.move('summon', 60, K, live_for(60, {0: SHUT, 25: SHUT, 33: 18, 42: -5, 60: 0}, {0: (0, 1.7, 0), 13: (0, 0, 0), 60: (0, 0, 0)}), SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=16, yaw=28, pitch=2, zoom=1.1), ao_tint='#2a2850', soft=1)
