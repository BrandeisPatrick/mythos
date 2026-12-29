"""Emmentail: a wheel of cheese, and nothing else. An iron hoop with seven scythes was driven round it, one wedge is already gone, and the light of the cellar
fire shines out of the cut."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('emmentail', 'Emmentail, the Rolling Blade', deck='Kitchen', role='normal', attribute='WIND', type='Beast', level=3,
            atk=1300, defense=900, accent='#ff8a1e', range='melee', reach=3.0,
            lore='The cellar stood shut for a hundred years, and the wheel ripened. Whoever opened the door only heard it start to roll.')
ZC, R, HW = 1.28, .74, .25                                                       # height of the axle, radius, half the thickness
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, 0, ZC), (0, 0, ZC + .4), 'root')
m.bone('wheel', (0, 0, ZC), (0, 0, ZC + .4), 'hips')
m.bone('fx_burst', (0, -2.6, .9), (0, -2.6, 1.3), 'root')
m.bone('fx_shock', (0, -2.3, .02), (0, -2.3, .3), 'root')
m.bone('fx_ward', (0, 0, .02), (0, 0, .4), 'root')

# the wheel lies flat while it is made: its axis is z; the missing wedge opens towards -y and a little up (after it is stood on edge)
A0, A1 = math.radians(-90 + 22), math.radians(270 - 44)
arc_ = [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(A0, A1, 78)]
cut_ = lambda a, n: [(R * u * math.cos(a), R * u * math.sin(a)) for u in np.linspace(0, 1, n)]
o = np.array(arc_[:-1] + cut_(A1, 14)[::-1][:-1] + cut_(A0, 14)[:-1])
r_ = .055
pr = [(0, 0, HW), (.35, 0, HW * 1.03), (.7, 0, HW * 1.02), (.93, 0, HW)]
g = Geo(*(lambda q: (q.v, q.f))(slab(o, pr + [(1, 0, HW - r_), (1, 0, HW * .3), (1, 0, -HW * .3), (1, 0, -HW + r_), (.93, 0, -HW), (.7, 0, -HW * 1.02), (.35, 0, -HW * 1.03), (0, 0, -HW)])), sharp=180)
P = lambda a, u: (R * u * math.cos(math.radians(a)), R * u * math.sin(math.radians(a)))
HOLES = []
for a, sg, L in ((math.degrees(A0), 1, ((.55, .10, .105), (.80, -.08, .085), (.33, -.12, .070))), (math.degrees(A1), -1, ((.60, -.07, .115), (.84, .11, .070), (.36, .12, .085)))):      # on the two cut faces
    for u, z, r in L:
        HOLES.append((*P(a - sg * 4, u), z, r))
for a, u, r in ((60, .55, .13), (130, .70, .10), (200, .50, .085), (20, .74, .075), (95, .30, .075), (165, .30, .06)):           # and on the flat sides
    for s in (1, -1):
        HOLES.append((*P(a if s > 0 else 150 - a, u), s * (HW + r * .25), r))
g = carve(g, HOLES, .0225, 7000, 3)


def cheese_p(t):
    q, a = np.hypot(t.x, t.y), np.degrees(np.arctan2(t.y, t.x))
    flat, rim = smoothstep(np.abs(t.n[:, 0]), .55, .85), t.soft(q - R + .035, .012)
    da = lambda b: np.abs((a - math.degrees(b) + 180) % 360 - 180) * math.pi / 180 * q
    face = np.maximum(t.soft(.055 - da(A0), .012), t.soft(.055 - da(A1), .012)) * t.soft(R - .02 - q, .01) * (1 - flat)
    v = t.noise(.40, 3, 3)
    # rind: washed and smoked, dark brown, lighter where hands turned it
    t.paint(t.ramp(v * .6 + q / R * -.35, [(-.8, '#3a180a'), (-.35, '#6a3112'), (0, '#9a5420'), (.35, '#c07a30')]))
    c = np.abs(t.noise(.20, 6, 2))
    t.shade(.4, t.soft(.045 - c, .03), '#2a1006').raise_(-.005, t.soft(.045 - c, .035))
    for r0 in (.90, .30):                                                          # rings pressed by the mould
        b = t.band(q, R * r0, .022, .005) * flat
        t.shade(.6, b, '#2a1006').raise_(-.012, b)
    n = 24
    k = np.abs((np.radians(a) / (2 * np.pi) * n) % 1 - .5) * 2 * np.pi / n * R
    d = t.soft(.026 - np.abs(k * q / R - .0) - np.abs(q - R * .80) * .35, .005) * flat
    t.paint('#2a1006', d * .75).raise_(-.010, d)
    # the paste: deep amber, brighter towards the heart
    t.paint(t.ramp(q / R + t.noise(.18, 4, 2) * .06, [(0, '#ffc24a'), (.4, '#f2a224'), (.82, '#d98018'), (.93, '#a8540f'), (1, '#5a280c')]), face)
    m_, _ = t.spots(.13, .013, 6, vary=.8, jitter=.95)
    t.shade(.6, m_ * face, '#8a3c08').raise_(-.008, m_ * face)
    for x, y, z, r in HOLES:
        dd = np.sqrt((t.x - x) ** 2 + (t.y - y) ** 2 + (t.z - z) ** 2) - r
        i = t.soft(.018 - np.abs(dd), .007)
        ins = i * np.clip(-dd / .02 + .8, 0, 1)
        t.paint(t.ramp((R * .9 - q) / R, [(0, '#8a3c08'), (.5, '#d97a12'), (.9, '#ffb02e')]), ins * .92)
        t.light(.35, t.soft(.030 - np.abs(dd - .012), .012) * (1 - i), '#ffe09a')
    t.shade(.4, t.hollow * (1 - face * .6), '#2a1006')


# stood on edge, the axle along x: the cut looks forward and up
STAND = lambda g: g.rot(0, 90, 0).rot(-62, 0, 0).move(0, 0, ZC)
m.add(STAND(satin(g, cheese_p)), 'wheel')
# the light in the heart
c_ = ball((.115, .115, HW * .80), 22, 14)
m.add(STAND(c_.paint('#ff9a1e').tint('#fff0b0', smoothstep(np.abs(c_.v[:, 2]), .16, .02)).use('glow:' + OVEN)), 'wheel')

# the hoop and its scythes
n = 96
aa = np.linspace(A0 + .02, A1 - .02, n)
v = []
for a in aa:
    for rr, z in ((R + .002, -.085), (R + .040, -.090), (R + .050, -.055), (R + .050, .055), (R + .040, .090), (R + .002, .085)):
        v.append((rr * math.cos(a), rr * math.sin(a), z))
hoop = Geo(v, [(i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + (j + 1) % 6, i * 6 + (j + 1) % 6) for i in range(n - 1) for j in range(6)] + [tuple(range(6))[::-1], tuple((n - 1) * 6 + j for j in range(6))], sharp=40)
if hoop.normals()[6 * 40 + 3] @ np.array((math.cos(aa[40]), math.sin(aa[40]), 0)) < 0:
    hoop.f = [q[::-1] for q in hoop.f]


def hoop_p(t):
    forged(t)
    a = np.arctan2(t.y, t.x)
    k = (np.degrees(a - A0) % 360) / (math.degrees(A1 - A0) / 14)
    d = np.hypot(((k % 1) - .5) * math.degrees(A1 - A0) / 14 * math.pi / 180 * R, t.z)
    r = t.soft(.026 - d, .004)
    t.paint('#b87a3a', r).raise_(.010, r)


m.add(STAND(iron(hoop, hoop_p)), 'wheel')
bo = np.array([(-.10, -.02), (.12, -.02), (.135, .06), (.10, .17), (.03, .27), (-.08, .355), (-.21, .40), (-.10, .29), (-.055, .20), (-.055, .10)])


def scythe_p(t):
    d_, _ = t._way(t.x, t.z, bo[2:7], False, 4)
    t.light(.85, t.soft(.030 - d_, .010), '#fff0e0')


NB = 7
for i in range(NB):
    a = A0 + (A1 - A0) * (i + .5) / NB
    b = np.array(spline(np.vstack([bo, bo[:1]]), 2))[:-1]
    s = extrude(b, .050, 0, 1)
    s.v[:, 1] *= np.interp(s.v[:, 2], [0, .12, .40], [1.3, .8, .25])
    s.p0 = s.v.copy()
    s = iron(s.scale(1.15), scythe_p)
    s.p0 = s.p0 / 1.15
    s.v = s.v[:, [2, 0, 1]]                                                      # out along the radius, swept along the rim
    s.move(R + .04, 0, 0).rot(0, 0, math.degrees(a))
    m.add(STAND(s), 'wheel')
# the axle: a boss and a spike on both sides
for s in (1, -1):
    ax_ = lathe([(0, .30), (.028, .20), (.045, .09), (.085, .065), (.135, .045), (.15, .01), (.15, -.02), (0, -.02)], 20, 1).move(0, 0, HW * 1.02)
    if s < 0:
        ax_.rot(180, 0, 0)
    m.add(STAND(iron(ax_, lambda t: t.paint('#b87a3a', t.band(np.hypot(t.x, t.y), .118, .014, .004)))), 'wheel')

crumbs(m, 'fx_burst', (0, -2.6, .9), 12, .95, .075, ('#f2a224', '#ffc24a', '#6a3112'), .9)
shock(m, 'fx_shock', (0, -2.3, .02), .8, .06, '#ffb03a')
cloche(m, 'fx_ward', (0, 0, .02), 1.45)

# ---- moves: it hangs a hand above the ground and wants to roll
m.stance({'hips': dict(loc=(0, 0, .04), rot=(0, 9, -26))})
T_ = lambda a: {'wheel': (a, 0, 0)}
m.clip('idle', 96, {0: {}, 24: merge(T_(7), {'hips': dict(loc=(0, 0, .03))}), 48: merge(T_(0), {'hips': dict(loc=(0, 0, .05), rot=(0, -2, 0))}), 72: merge(T_(-7), {'hips': dict(loc=(0, 0, .02))}), 96: {}}, loop=True)
D = 1.75
K = {}
for f, a in ((5, -30), (9, -48), (12, 40), (14, 150), (16, 280), (18, 410), (20, 540), (22, 670), (24, 800), (26, 920), (29, 1040), (33, 1130), (38, 1180), (43, 1120), (47, 1010), (51, 900), (55, 810), (60, 740), (65, 720)):
    K[f] = T_(a)
at_ = lambda f, y, z, r=(0, -9, 26): K.__setitem__(f, merge(K[f], {'hips': dict(loc=(0, y, z), rot=r)}))
at_(9, .30, -.05, (0, -5, 20)), at_(16, .24, -.06), at_(20, -.9, -.06), at_(24, -D, -.04), at_(26, -D - .15, .16), at_(33, -D - .1, -.06), at_(38, -D, -.06), at_(51, -.35, -.05), at_(60, 0, -.02, (0, 0, 0))
m.clip('attack', 72, K, fx=[dict(bone='fx_burst', start=22, peak=32, hold=34, end=42), dict(bone='fx_shock', start=23, peak=32, hold=33, end=41, scale=1.2)], hit=23)
side = lambda y, a: merge(T_(a), {'hips': dict(loc=(0, y, -.05), rot=(0, -9, -64))})
m.clip('defend', 54, {8: side(0, 60), 20: side(.08, 130), 30: side(.04, 60), 38: side(0, 20)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
K = {0: merge(T_(-1000), {'hips': dict(loc=(0, 1.2, 3.2), rot=(0, -9, 26))}), 9: merge(T_(-880), {'hips': dict(loc=(0, 1.1, -.06), rot=(0, -9, 26))}), 13: merge(T_(-760), {'hips': dict(loc=(0, .9, .35))}), 17: merge(T_(-640), {'hips': dict(loc=(0, .65, -.06))})}
for f, a in ((3, -960), (6, -920), (21, -510), (25, -390), (29, -270), (33, -160), (38, -70), (44, 14), (50, -5)):
    K[f] = T_(a)
K[29] = merge(K[29], {'hips': dict(loc=(0, .15, -.05))})
K[38] = merge(K[38], {'hips': dict(loc=(0, 0, -.03), rot=(0, -4, 10))})
m.clip('summon', 60, K)
fl = {'hips': dict(loc=(.10, 0, -ZC + .32), rot=(0, 76, 0)), 'wheel': (50, 0, 0)}
m.clip('defeat', 52, {8: {'hips': dict(loc=(0, .05, .10), rot=(0, -20, 0))}, 14: {'hips': dict(loc=(0, 0, -.20), rot=(0, 20, 0))}, 23: fl, 27: merge(fl, {'hips': dict(loc=(.1, 0, -ZC + .42), rot=(0, 66, 0))}), 32: fl, 52: fl})

if __name__ == '__main__':
    if '--art' in sys.argv:
        import battle
        battle.soften = lambda *a, **k: None
    m.finish(card=dict(clip='idle', frame=0, yaw=38, pitch=-4, zoom=1.08, fov=38, shift=(-.02, 0)))
