"""Joystrix, Combo Queen: the undefeated fighter of an arcade nobody can find. A closed helmet with a black visor, armoured headphones, a crest of
cyan hair combed hard to one side, a cropped jacket over a dark plated suit. Her fists sit in two gauntlets that are arcade control panels.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('joystrix', 'Joystrix, Combo Queen', H=1.8, build='f', deck='Arcade', role='small', attribute='WIND', type='Warrior', level=4,
          atk=1700, defense=1400, accent='#35d0f2', range='ranged', reach=4.6,
          lore='Every machine in the hall still shows her three letters at the top. '
               'Challengers hear the first two hits of the combo. Nobody has ever described the third.')
U = m.U
C0, C1, C2, C3 = '#0a4a6e', '#1597c9', '#35d0f2', '#b4f4ff'              # cyan, dark to light
INK, NAVY = '#0c1022', '#18224a'
MAG, YEL, ICE, SIL = '#ff2f8e', '#ffd02a', '#d8fbff', '#e4f3fa'
HAIR = ('#0a5a88', '#22bfe8', '#a8f2ff')
V = lambda x, y, z: A(x, y, z) * U
body = lambda k0, k1: (lambda c: ramp([(0, C0), (.45, C1), (1, C2)], (c.z - k0) / (k1 - k0)))


def cube(s, col, mat='bone', b=.16):
    s = (s,) * 3 if np.isscalar(s) else s
    return block(s, bevel=min(s) * b, seg=2, sharp=180).paint(col).use(mat)


def merged(gs):
    n, vs, fs, cs = 0, [], [], []
    for g in gs:
        vs.append(g.v); cs.append(g.col); fs += [tuple(i + n for i in q) for q in g.f]; n += len(g.v)
    return Geo(np.vstack(vs), fs, np.vstack(cs), gs[0].mat, 180)


def disc(r, h, seg=28, soft=.25):
    """A round button about Z: a flat cylinder with a rolled edge, foot at 0."""
    e = min(h, r) * soft
    return lathe([(0, 0), (r, 0), (r, h - e), (r - .3 * e, h - .3 * e), (r - e, h), (0, h)], seg, 1, 180)


m.hands(left=175, right=175)
m.suit(INK)
for k in (.30, .62):                                                     # light in the seams of the suit
    m.seam(lambda c, k=k: (c.th - k - .1) * 40, lambda c: c.leg + 1, .012, C2, .007, 'glow:' + C2)

# ---------------------------------------------------------------- helmet, headphones, crest of hair
F = m.helm((C0, C1, C2), eye='#ffe45a', slant=.46, slit=1.35, brow_=(INK, NAVY), visor=(INK, NAVY), crest=False, holes=False, keel=.085, muzzle=.075, jaw=.24)
F.seam(lambda c: c.z - 145.2 - .55 * c.ax, lambda c: lo(8.4 - c.ax, -c.y + 1), .078, C2, .012, 'glow:' + C2)       # a chevron of light over the mouth
F.seam(lambda c: c.z - 142.6 - .55 * c.ax, lambda c: lo(6.4 - c.ax, -c.y + 1), .078, MAG, .009, 'glow:' + MAG)
HC = m.HC
for q in (1, -1):
    o, e = HC + V(q * .40, .02, -.04), unit(A(q, .06, .10))
    fw = unit(FRONT - e * (FRONT @ e))
    m.add(lathe([(0, 0), (.26, 0), (.36, .03), (.385, .10), (.36, .17), (.30, .20), (0, .20)], 40, 2, 180).scale(U).aim(o, e, UP).grad(C0, C2, 'z').use('bone'), 'head')
    for r_, z_, w_, col, mt in ((.375, .10, .020, GOLD, 'metal'), (.285, .205, .026, C2 if q > 0 else MAG, 'glow:' + (C2 if q > 0 else MAG))):
        m.add(ring(r_ * U, w_ * U, 44, 8).aim(o + e * z_ * U, e).paint(col).use(mt), 'head')
    m.add(lathe([(0, .215), (.06, .235), (.10, .20), (.20, .185), (.245, .215), (.245, .19), (0, .17)], 36, 2, 180).scale(U).aim(o, e, UP).paint(NAVY).tint(SIL, lambda v, n, o=o: np.linalg.norm(v - o, axis=1) < .245 * U).use('metal'), 'head')
    for k, (up1, L, w_) in enumerate(((.62, .92, .27), (.18, .74, .23), (-.22, .52, .19))):          # swept blades behind each cup
        d = unit(A(q * .20, 1, up1))
        m.add(tone(petal(o + e * .09 * U + d * .22 * U, d, e, L * U, w_ * U, -8, bud(13, .7, .60, .55), .032 * U, -.14, 14, 22, .014), [(0, C0), (.5, C1), (1, C2)], NAVY, GOLD, .13, C3, .06).use('bone'), 'head')
t = np.linspace(-1, 1, 15)                                               # the band over the helmet
P = np.array([HC + V(.50 * sin(a * 1.42), .03, .10 + .60 * cos(a * 1.42) - .10) for a in t])
m.add(tube(P, [(.095 * U, .040 * U)] * 15, 14, 3, up=(0, 1, 0), sharp=180).paint(NAVY).use('bone'), 'head')
for y in (-.095, .095):
    m.add(cord(P + V(0, y, .0), P - HC, .014 * U, 1, False, None, GOLD), 'head')

rnd = np.random.default_rng(5)                                           # the crest: root line over the crown, thrown to her left
for row, (n, hi_, sx, W, dn) in enumerate(((11, .10, .74, .36, .70), (10, .20, .66, .32, .52), (8, .27, .50, .28, .30))):
    for i in range(n):
        s = (i + .5) / n
        y = -.40 + .82 * s
        base = m.skull(np.array([math.atan2(-.10, -y)]), np.array([math.acos(min(.99, math.hypot(.10, y) / .52))]), .05 * U)[0]
        j = rnd.uniform(-.05, .05, 4)
        fr = 1 - s
        P = spline(np.array([base - V(.03, 0, .05), base + V(.10, .02, .10 + hi_ * .7 + j[1] * .4), HC + V(sx * .62, y + .02 + .14 * s, .50 + hi_ * .85 + j[1] * .6),
                             HC + V(sx * .92 + j[2] * .7, y + .10 + .30 * s, .60 - .62 * dn + hi_ * .3 + j[3] * .6), HC + V(sx * 1.0 + .16 + j[0], y + .26 + .55 * s, .52 - .98 * dn + j[1])]), 5)
        m.add(lock(P, P - (HC + V(.15, .05, -.1)), W * U, .075 * U, HAIR, 5, 40 * row + i, .36, .5, .6), 'head')
for i in range(12):
    s = rnd.random(); y = -.38 + .8 * s
    P = spline(np.array([HC + V(-.02, y, .56), HC + V(.22, y, .84 + rnd.uniform(-.05, .05)), HC + V(.56, y + .12 * s, .66), HC + V(.86, y + .2 + .5 * s, .12 - .3 * rnd.random())]), 6)
    m.add(strand(P, .010 * U, HAIR, rnd.random()), 'head')
kn = HC + V(.06, .42, .36)
m._tail('tail', np.array([kn, kn + V(.16, .36, .10), kn + V(.42, .62, -.35), kn + V(.62, .74, -.95), kn + V(.66, .88, -1.65), kn + V(.88, 1.12, -2.30)]), .20 * U, HAIR, 4, 8)
m.add(lathe([(.10, 0), (.19, .02), (.21, .09), (.19, .16), (.10, .18), (.10, 0)], 28, 2, 180).scale(U).aim(kn + V(.02, .10, .03), A(.25, 1, .25)).paint(GOLD).use('metal'), 'head')

# ---------------------------------------------------------------- trunk: dark plate, cropped jacket, high collar
vee = lambda c: np.maximum(9 - c.ax, 0) * (c.y < 2)
bust = lambda c: 131 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 95 + .5 * vee(c), bust(c), c.trunk + 1), .020, lambda c: ramp([(0, INK), (1, NAVY)], (c.z - 95) / 32), GOLD, mat='bone')
for k in range(3):
    m.shell(lambda c, k=k: lo(c.z - (96.5 + 4.8 * k) + .30 * vee(c), (102.6 + 4.8 * k) - c.z - .30 * vee(c), c.trunk + 2), .036 + .006 * k,
            lambda c: ramp([(0, C0), (1, C2)], .5 - c.y / 30), GOLD, mat='bone', trim_r=.008, relax=6)
opening = lambda c: c.ax - 3.4 - .12 * np.maximum(c.z - 112, 0) - .012 * np.maximum(c.z - 122, 0) ** 2 + 60 * (c.y > 0)
m.shell(lambda c: lo(136.5 - c.z, c.z - 112.6 - .10 * c.ax, opening(c), c.trunk + 2.2), .070, body(110, 136), GOLD, mat='cloth', trim_r=.016, double=True, relax=10)
m.shell(lambda c: lo((.74 - c.up) * 29, c.arm + 2.5), .062, body(112, 138), GOLD, mat='cloth', trim_r=.016, double=True, lift=lambda c: .035 * smoothstep(c.up, .1, .6))
m.shell(lambda c: lo((c.up - .34) * 29, (.56 - c.up) * 29, c.arm + 1), .100, (SIL, '#ffffff'), None, mat='cloth', lift=lambda c: .035 * smoothstep(c.up, .1, .6))
m.gorget((INK, NAVY), 2, high=140.0, point=2.0)
a = np.linspace(-pi * .80, pi * .80, 61) + pi                            # the stand-up collar, open in front
nk = m.P['neck']
R = []
for q, (r0, z0) in enumerate(((.50, -.36), (.53, -.05), (.60, .26), (.68, .50), (.71, .52), (.70, .47), (.60, .20), (.50, -.05), (.44, -.34))):
    up1 = .55 + .45 * np.maximum(-cos(a), 0) ** .6
    R.append(np.stack([nk[0] + r0 * 1.10 * sin(a) * U, nk[1] + .04 * U - r0 * .92 * cos(a) * U, nk[2] + (z0 * (up1 if z0 > 0 else 1) - (.10 * np.maximum(cos(a), 0) if z0 < 0 else 0)) * U], 1))
G = np.array(R)
n_, k_ = G.shape[1], G.shape[0]
f = [(i * k_ + j, i * k_ + (j + 1) % k_, (i + 1) * k_ + (j + 1) % k_, (i + 1) * k_ + j) for i in range(n_ - 1) for j in range(k_)] + [tuple(range(k_))[::-1], tuple((n_ - 1) * k_ + j for j in range(k_))]
g = Geo(G.transpose(1, 0, 2).reshape(-1, 3), f, mat='cloth', sharp=180)
kk = np.tile(np.arange(k_), n_)
g.col[:, :3] = ramp([(0, C0), (.5, C1), (1, C2)], np.clip(kk / 3.5, 0, 1))
g.tint(NAVY, (kk >= 5) * 1.0)
if (g.normals()[kk == 1] * (g.v[kk == 1] - nk)).sum() < 0:
    g.f = [x[::-1] for x in g.f]
m.add(g, 'chest')
rim = np.vstack([G[:5, 0], G[4], G[4::-1, -1]])
m.add(cord(rim, np.tile(UP, (len(rim), 1)), .018 * U, 1, False, None, GOLD), 'chest')
p, nn, w = m.spot(0, 121)
m.jewel((p + nn * .035 * U, unit(nn + A(0, 0, .15)), w), .080, MAG, rays=0, tall=1.2)
for dz, col in ((0, C2), (-2.1, YEL)):
    m.draw([(q * 9.5, 116.6 + dz + 7.0 * q ** 1.3) for q in (.06, .15, .25, .35, .45, .55)], off=.034, r=.010, col=col, mirror=True, mat='glow:' + col)
# on the back: a great combo star in a ring
b0 = m.spot(0, 122.5, True)
bo, bn = b0[0] + b0[1] * .150 * U, unit(b0[1] + A(0, 0, .10))
a = np.arange(10) * pi / 5 + pi / 2
m.add(ring(.40 * U, .026 * U, 48, 8).aim(bo, bn).paint(GOLD).use('metal'), 'chest')
m.add(extrude([((.33 if i % 2 == 0 else .15) * U * cos(x), (.33 if i % 2 == 0 else .15) * U * sin(x)) for i, x in enumerate(a)], .05 * U, .012 * U, 1, 60).rot(90, 0, 0).aim(bo, bn, UP).paint(YEL).use('metal'), 'chest')

# ---------------------------------------------------------------- shoulders, legs, boots
for q, r_, ly in ((1, .47, 3), (-1, .38, 2)):
    n = '.L' if q > 0 else '.R'
    m.pauldron(q, r_, (C0, C2), ly, GOLD)
    c = m.P['shoulder'] * [q, 1, 1]
    e = unit(A(q * .62, 0, .80))
    o = c + V(q * .02, 0, -.10) + e * r_ * .80 * U
    m.add(disc(.17 * U, .06 * U).aim(o - e * .02 * U, e).paint(INK).use('bone'), 'upper' + n)
    m.add(ring(.175 * U, .020 * U, 36, 8).aim(o + e * .02 * U, e).paint(GOLD).use('metal'), 'upper' + n)
    col = YEL if q > 0 else MAG
    m.add(disc(.115 * U, .085 * U, soft=.6).aim(o + e * .02 * U, e).paint(col).use('glow:' + col), 'upper' + n)
out_ = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y))
m.shell(lambda c: lo((c.th - .16) * 40 + 5 * out_(c) - 5, (.80 - c.th) * 40, c.leg + 3), .034, lambda c: ramp([(0, C2), (.5, C1), (1, C0)], c.th), GOLD, mat='bone', double=True)
m.shoes(C1, SIL, shaft=.30, trim=GOLD)
m.shell(lambda c: lo((c.sh - .06) * 37 + 5 * out_(c), (.88 - c.sh) * 37, c.leg), .052, lambda c: ramp([(0, C2), (.5, C1), (1, C0)], c.sh), GOLD, mat='bone', double=True)
m.shell(lambda c: lo((c.sh - .52) * 37, (.68 - c.sh) * 37, c.leg), .085, (SIL, '#ffffff'), GOLD, mat='bone', trim_r=.009)
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n, np.array([.03]), np.array([0.]), np.array([.05 * U]))[0]
    e = unit(FRONT + UP * .12)
    m.add(disc(.20 * U, .09 * U).aim(o, e).grad(C0, C2, 'z').use('bone'), 'shin' + n)
    m.add(ring(.195 * U, .022 * U, 36, 8).aim(o + e * .07 * U, e).paint(GOLD).use('metal'), 'shin' + n)
    m.add(disc(.115 * U, .05 * U, soft=.6).aim(o + e * .08 * U, e).paint(MAG if q > 0 else YEL).use('glow:' + (MAG if q > 0 else YEL)), 'shin' + n)

# ---------------------------------------------------------------- belt with the combo meter, coat tails
m.skirt(103, 3.75, .85, gap=3.0, pleats=4, col=(C0, C1), inside=NAVY, off=.17, deep=.05, nb=12, seg=72, hem=lambda a: .20 + .80 * max(0, 1 - (abs(abs(a) - 2.52) / (1.05 if abs(a) < 2.52 else .60)) ** 1.5))
m.panel(0, 99.5, 1.35, .50, (INK, NAVY), inside=INK, off=.10, tip=.4)
for aa, L in ((-1.05, .90), (1.05, .90)):
    o = m.torso(np.array([aa]), 100.5, np.array([.12 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    m.add(tone(petal(o, -UP + r_ * .42, r_, L * U, .62 * U, 8, bud(13, .30, .62, .70), .032 * U, -.18, 14, 16, .016), [(0, C1), (.6, C2), (1, C2)], C0, GOLD, .12, C3, .05).use('bone'), f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}')
m.belt(101.5, .13, .080, INK, tilt=0, thick=.036)
for i, aa in enumerate(np.linspace(-1.32, 1.32, 9)):
    if i == 4:
        continue
    o = m.torso(np.array([aa]), 101.5, np.array([.135 * U]))[0]
    col = (C2, C2, C2, C2, C2, YEL, YEL, MAG, MAG)[i]
    m.add(cube((.115 * U, .050 * U, .135 * U), col, 'glow:' + col).aim(o, UP, A(sin(aa), -cos(aa), 0)), 'hips')
f_ = m.torso(np.zeros(1), 101.5, np.array([.13 * U]))[0]
m.add(cube((.44 * U, .10 * U, .30 * U), GOLD, 'metal').move(*f_), 'hips')
m.add(cube((.35 * U, .10 * U, .21 * U), INK, 'bone').move(*(f_ + V(0, -.02, 0))), 'hips')
for x, z in ((-.10, .04), (.10, .04), (-.05, -.02), (.05, -.02), (0, -.07), (0, -.02)):               # a small sign in blocks of light
    m.add(cube(.048 * U, C3, 'glow:' + C2).move(*(f_ + V(x, -.065, z))), 'hips')

# ---------------------------------------------------------------- the gauntlets
PRESS = []
FR = {}
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    E_, W_ = m.P['elbow'] * [q, 1, 1], m.P['wrist'] * [q, 1, 1]
    d = unit(W_ - E_); p = unit(A(q, 0, 0) - d * (d[0] * q)); s = np.cross(d, p)
    s = s if s[1] < 0 else -s                                            # towards her front
    at = lambda a, b, c, E_=E_, d=d, p=p, s=s: E_ + (d * a + p * b + s * c) * U
    FR[q] = (at, d, p, s)
    LEN = .93
    big = 1.0 if q > 0 else .92
    rows, qs = [], []
    a_ = np.linspace(0, 2 * pi, 40, endpoint=False)
    sq = lambda v: np.sign(v) * np.abs(v) ** .42
    for t, hb, hc in ((-.10, .10, .10), (-.12, .19, .20), (-.05, .235, .25), (.10, .25, .275), (.55, .275, .33), (1.02, .30, .39), (1.12, .30, .39), (1.15, .27, .36), (1.10, .20, .26), (.80, .15, .18)):
        rows.append(np.array([at(t, .06 + hb * big * sq(cos(x)), hc * big * sq(sin(x))) for x in a_])); qs.append(t)
    g = rings(rows)
    qq = np.repeat(qs, 40); g.col[:, :3] = ramp([(0, C0), (.55, C1), (1, C2)], qq / 1.1)
    inner = np.repeat(np.arange(10) >= 8, 40)
    m.add(g.tint(INK, inner * 1.0).use('bone'), 'fore' + n)
    for i, rr in ((3, .016), (6, .022)):
        P = rows[i]
        m.add(cord(P, P - P.mean(0), rr * U, 1, True, None, GOLD), 'fore' + n)
    P = np.array([at(.955, .06 + (.297 * big + .012) * sq(cos(x)), (.380 * big + .012) * sq(sin(x))) for x in a_])
    m.add(cord(P, P - P.mean(0), .022 * U, 1, True, None, C2 if q > 0 else MAG, mat='glow:' + (C2 if q > 0 else MAG)), 'fore' + n)
    top = .06 + .285 * big                                               # the control panel, a slab that rises towards the hand
    tilt = unit(p + d * -.10)
    o = at(.46, top + .055, 0)
    dd = unit(d - tilt * (d @ tilt))
    PW, PL = .80 * big, 1.30
    panel = lambda sx, sy, sz, col, mt, h=0.0, b=.18: cube((sx * U, sz * U, sy * U), col, mt, b).aim(o + tilt * h * U, dd, tilt)
    m.add(panel(PW, PL, .13, GOLD, 'metal', 0, .35), 'fore' + n)
    m.add(panel(PW - .02, PL - .02, .16, C1, 'bone', -.035, .35), 'fore' + n)
    m.add(panel(PW - .10, PL - .10, .13, INK, 'bone', .020, .30), 'fore' + n)
    pt = lambda a, c, h=.085, o=o, dd=dd, s=s, tilt=tilt: o + (dd * a + np.cross(tilt, dd) * (1 if np.cross(tilt, dd) @ s > 0 else -1) * c + tilt * h) * U
    def button(a, c, r, col, bone):
        m.add(ring(r * 1.16 * U, .022 * U, 28, 8).aim(pt(a, c), tilt).paint(SIL).use('metal'), 'fore' + n)
        m.add(disc(r * U, .070 * U, 28, .55).aim(pt(a, c), tilt).paint(col).use('glow:' + col), bone)
    if q > 0:
        for i, (a, c) in enumerate(((.34, -.17), (.42, .02), (.38, .21), (.11, -.17), (.19, .02), (.15, .21))):
            b = m.bone(f'press{i}', pt(a, c), pt(a, c, .2), 'fore' + n); PRESS.append((b, tilt))
            button(a, c, .078, (MAG, YEL, C2, C2, MAG, YEL)[i], b)
        js = pt(-.33, .0)                                                 # the joystick
        m.add(lathe([(0, 0), (.20, 0), (.20, .02), (.12, .06), (.055, .08), (0, .08)], 32, 2, 180).scale(U).aim(js, tilt).paint(SIL).use('metal'), 'fore' + n)
        jd = unit(tilt + d * -.25 + s * .12)
        m.add(rod(np.array([js, js + jd * .16 * U, js + jd * .32 * U]), .040 * U, 12).paint(SIL).use('metal'), 'fore' + n)
        m.add(ball(.135 * U, 24, 14).move(*(js + jd * .38 * U)).paint(MAG).use('gem'), 'fore' + n)
        m.add(cube((.62 * U, .16 * U, .40 * U), C1, 'bone', .3).aim(at(.86, -.27, 0), d, -p), 'fore' + n)          # the mouth the rounds come from
        m.add(cube((.50 * U, .085 * U, .10 * U), INK, 'bone', .3).aim(at(1.045, -.27, 0), d, -p), 'fore' + n)
        m.add(cube((.42 * U, .045 * U, .05 * U), C3, 'glow:' + C2, .3).aim(at(1.085, -.27, 0), d, -p), 'fore' + n)
    else:
        m.add(panel(PW - .24, .62, .13, NAVY, 'bone', .045, .20), 'fore' + n)                                       # a screen with a crown of blocks
        for a, c in [(y + 1, x) for y in range(-3, 4) for x in range(-3, 4) if abs(x) + abs(y) in (2, 3) or x == y == 0]:
            m.add(cube(.066 * U, YEL, 'glow:' + YEL).aim(o + (dd * (-.12 + .076 * a) + s * .080 * c + tilt * .115) * U, dd, tilt), 'fore' + n)
        for i, c in enumerate((-.21, 0, .21)):
            button(.46, c, .082, (C2, MAG, C2)[i], 'fore' + n)
        for i, c in enumerate((-.21, -.07, .07, .21)):
            col = (C2, C2, YEL, MAG)[i]
            m.add(cube((.10 * U, .05 * U, .10 * U), col, 'glow:' + col).aim(pt(-.48, c, .095), dd, tilt), 'fore' + n)
        for i in range(4):                                                # knuckles
            g_, ax, pn = m.grip[-1]
            m.add(cube((.115 * U, .12 * U, .13 * U), SIL if i % 2 else C2, 'bone', .3).aim(g_ - pn * .10 * U + ax * (.17 - .115 * i) * U + unit(g_ - W_) * .10 * U, unit(ax), -pn), 'hand' + n)

# ---------------------------------------------------------------- light: rounds, blocks, the ready bar, a screen of cells
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone('fx_' + n, p, p + unit(d) * L, 'root')


def pixels(R, n, s, col, al=.95, h=.02, col2=None):
    """A ring of square lights on the ground: the shock of this deck."""
    return merged([fxg(block((s, s, h), bevel=0).rot(0, 0, math.degrees(2 * pi * i / n)).move(R * cos(2 * pi * i / n), R * sin(2 * pi * i / n), h), col if i % 2 or not col2 else col2, al) for i in range(n)])


for i in range(2):
    fxb(f'floor{i}', (0, 0, .02))
    m.add(merged([pixels(.95, 28, .13, C3, .95, .02, C2), pixels(.72, 22, .085, C2, .8, .02, YEL)]), f'fx_floor{i}')
TGT = A(0, -4.6, 1.0)
NT = 3
for i in range(NT):
    r = (.25, .25, .40)[i]
    col, c2 = ((C2, C3), (YEL, '#fff2b0'), (MAG, '#ffb3d6'))[i]
    b = fxb(f'round{i}', (0, 0, .9))
    O = A(0, 0, .9)
    parts = [lathe([(0, -.04), (r * .8, -.045), (r, -.015), (r, .015), (r * .8, .045), (0, .04)], 32, 1, 180).paint(col, alpha=.95).use('fx')]
    parts += [fxg(disc_ring(r * 1.12, r * .24, 36, '#ffffff', c2, .98, .9, h), '#ffffff', .98) for h in (.052, -.052)]
    st = lathe([(0, .0), (.1, .0)], 5).v
    a = np.arange(10) * pi / 5
    parts.append(fxg(extrude([((.52 if k % 2 == 0 else .22) * r * cos(x), (.52 if k % 2 == 0 else .22) * r * sin(x)) for k, x in enumerate(a)], .13, 0).rot(90, 0, 0), '#ffffff', .98))
    for x, L, w_ in ((0, 1.0, .55), (.62, .65, .26), (-.62, .65, .26)):                                # its trail, straight back
        z = np.linspace(0, 1, 9)
        g = tube([A(x * r, .15 * r + L * r * 2.2 * v, 0) for v in z], [(w_ * r * (1 - v) ** .8 + .003, .05 * (1 - v) + .003) for v in z], 8, 1, sharp=180)
        v = np.clip((g.v[:, 1] - .15 * r) / (L * r * 2.2), 0, 1)
        g.col[:, :3] = mix('#ffffff', col, smoothstep(v, 0, .5)); g.col[:, 3] = .9 * (1 - v) ** 1.2
        parts.append(g.use('fx'))
    m.add(merged(parts).move(*O), b)
    b = fxb(f'hit{i}', TGT)
    k = (.62, .62, 1.05)[i]
    ax, top_ = unit(A(0, 1, .25)), unit(A(0, .12, 1))                    # one flash stands, one lies: something to see from every side
    m.add(merged([star(1.15 * k, 6, .24, '#ffffff', c2).aim(TGT, ax, UP), star(1.45 * k, 8, .26, '#ffffff', c2).aim(TGT, top_, FRONT), fxg(disc_ring(1.0 * k, .20 * k, 40, '#ffffff', col, .95, .3), '#ffffff', .95).aim(TGT, top_), fxg(disc_ring(.78 * k, .16 * k, 40, '#ffffff', col, .95, .3), '#ffffff', .95).aim(TGT, ax), ball(.17 * k, 14, 9).move(*TGT).paint('#ffffff', alpha=.97).use('fx')]), b)
BITS = []
for i in range(14):
    a = 2 * pi * i / 14
    dv = unit(A(cos(a) * .9, .35 + .5 * abs(sin(a * 2)), sin(a) * .8 + .35))
    b = fxb(f'bit{i}', TGT)
    m.add(fxg(block(.13 - .03 * (i % 3), bevel=.012, seg=1), (C2, MAG, YEL, '#ffffff')[i % 4], .97).move(*TGT), b)
    BITS.append((b, dv * (1 + .35 * (i % 3))))
b = fxb('flash', (0, 0, .9))
m.add(merged([star(.52, 4, .24, '#ffffff', C3).aim(A(0, 0, .9), A(0, -1, .3), UP), star(.62, 8, .26, '#ffffff', C3).aim(A(0, 0, .9), A(0, -.1, 1), FRONT), ball(.09, 12, 8).move(0, 0, .9).paint('#ffffff', alpha=.97).use('fx')]), b)

BAR = A(0, -.98, .42)                                                    # the ready bar: a frame and ten cells on an arc before her
NB = 10
arc = lambda t, R=1.0: A(math.sin(t) * R, .08 - math.cos(t) * R, 0)
b = fxb('bar', BAR)
P = np.array([arc(t, 1.02) for t in np.linspace(-.80, .80, 25)])


def ribbon(z0, z1, col, al, R=1.0, t0=-.80, t1=.80, n=25, th=.03):
    t = np.linspace(t0, t1, n)
    rows = []
    for x in t:
        e = A(math.sin(x), -math.cos(x), 0)
        o = A(0, .08, 0) + e * R
        rows.append([o + A(0, 0, z0), o + e * th + A(0, 0, z0), o + e * th + A(0, 0, z1), o + A(0, 0, z1)])
    v = np.array(rows).reshape(-1, 3)
    f = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n - 1) for j in range(4)] + [(3, 2, 1, 0), tuple((n - 1) * 4 + j for j in range(4))]
    return Geo(v, f, mat='fx', sharp=30).paint(col, alpha=al)


m.add(merged([ribbon(.24, .28, '#ffffff', .98), ribbon(.56, .60, '#ffffff', .98), ribbon(.24, .60, '#ffffff', .98, t0=-.84, t1=-.80, n=2), ribbon(.24, .60, '#ffffff', .98, t0=.80, t1=.84, n=2), ribbon(.28, .56, INK, .55, .985, th=.008)]), b)
CELL = []
for i in range(NB):
    t = -.80 + 1.60 * (i + .5) / NB
    col = C2 if i < 6 else YEL if i < 8 else MAG
    b = fxb(f'cell{i}', arc(t) + A(0, 0, .42))
    m.add(ribbon(.31, .53, col, .97, 1.0, t - .063, t + .063, 4, .055), b)
    CELL.append(b)
COLS = []
for i in range(9):                                                       # the screen of cells, nine columns
    t = math.radians(-64 + 16 * i)
    b = fxb(f'col{i}', arc(t, 1.18) + A(0, 0, .72))
    gs = []
    for j in range(5):
        if abs(i - 4) == 4 and j in (0, 4):
            continue
        z0 = .64 + .27 * j
        col = MAG if j == 1 + abs(i - 4) else C2
        lit_ = .42 if col == MAG else .17
        gs.append(ribbon(z0 + .02, z0 + .25, col, lit_, 1.18, t - .118, t + .118, 4, .012))
        for za, zb in ((.0, .022), (.248, .27)):
            gs.append(ribbon(z0 + za, z0 + zb, C3 if col == C2 else '#ffb3d6', .95, 1.175, t - .130, t + .130, 4, .03))
        for ta in (-.130, .112):
            gs.append(ribbon(z0 + .022, z0 + .248, C3 if col == C2 else '#ffb3d6', .95, 1.175, t + ta, t + ta + .018, 2, .03))
    m.add(merged(gs), b)
    COLS.append(b)
SP = A(0, -1.32, 1.42)
b = fxb('block', SP)
m.add(merged([star(.95, 6, .18, '#ffffff', C3).aim(SP, FRONT, UP), fxg(disc_ring(.62, .13, 40, '#ffffff', YEL, .95, .3), '#ffffff', .95).aim(SP, FRONT)]), b)

# ---------------------------------------------------------------- posture and moves
def arms(p, L, R, lp=(1, .1, -.25), rp=(-1, .5, -.3)):
    m.place(p, 'arm.L', L * U, lp); m.place(p, 'arm.R', R * U, rp)
    return p


READY = arms(m.fight(1, .20, .84, 30, 3, (0, .10)), A(.30, -1.30, 5.05), A(-1.02, -.62, 4.55), (1, .25, -.35), (-.7, 1, -.1))
READY['head'] = (-3, 4, -4)
m.stance(READY)
BREATH = arms(m.fight(1, .26, .84, 33, 4, (0, .10)), A(.28, -1.34, 5.12), A(-1.04, -.62, 4.50), (1, .25, -.35), (-.7, 1, -.1))
BREATH['head'] = (-1, -3, 6)
m.play('idle', 84, {0: READY, 21: BREATH, 42: READY, 63: BREATH}, m.blink({}, 30), loop=True, step=3)

ATT, H1, H2, H3, HIT = 74, 14, 23, 35, 43
def aim(dz, dp, r, y=-.25, turn=42, lean=8):
    p = m.fight(1, .34 + dp, .95, turn, lean, (0, y))
    return arms(p, A(.42, -2.0 + y, 5.25 + dz - .8 * dp), r, (1, .1, -.05), (-1, -.1, .35))


UP1 = aim(.05, 0, A(-.42, -1.25, 6.55)); UP3 = aim(.10, -.16, A(-.80, -.10, 7.30), .20, 58, -4)
DN1 = aim(-.05, .06, A(.34, -1.62, 5.80)); DN3 = aim(-.05, .34, A(.34, -1.98, 5.42), -.62, 30, 14)
KICK = aim(.38, .24, A(-.12, -1.45, 6.00), -.50, 34, 2)
COOL = arms(m.fight(1, .22, .75, 30, 4, (0, -.05)), A(.36, -1.60, 5.30), A(-1.02, -.55, 4.80), (1, .2, -.3), (-.8, 1, -.2))
MUZ = np.array(m._D(DN3, 'fore.L') @ Vector(FR[1][0](1.15, -.27, 0)))
K = m.blink({}, 60)
rest = A(0, 0, .9)
for i, (f0, f1, k) in enumerate(((H1, H1 + 8, 1), (H2, H2 + 8, 1), (H3, HIT, 1))):
    s0, s1 = tuple(MUZ - rest), tuple(TGT - rest)
    show(K, f'fx_round{i}', (f0 - 1, (.5, .3, .5), s0), (f0 + 1, k, tuple(MUZ * .8 + TGT * .2 - rest), (18, 0, 0)), (f1, k, s1, (18, 0, 0)))
    show(K, f'fx_hit{i}', (f1 - 1, .3), (f1 + 1, 1.1), (f1 + 4, (.95, .95, .95)), (f1 + (6 if i < 2 else 10), .1))
    for b, tl in (PRESS[(0, 4, 2)[i]], PRESS[(3, 1, 5)[i]]):
        for f, x in ((f0 - 2, 0), (f0, 1), (f0 + 2, 1), (f0 + 4, 0)):
            K.setdefault(f, {})[b] = dict(loc=tuple(-tl * .05 * U * x))
FL = np.array(m._D(DN3, 'fore.L') @ Vector(FR[1][0](.72, .50, 0)))
show(K, 'fx_flash', *[x for f0, k in ((H1, .7), (H2, .8), (H3, 1.35)) for x in ((f0 - 1, .05, tuple(FL - rest)), (f0 + 1, k, tuple(FL - rest)), (f0 + 4, .02, tuple(FL - rest)))])
show(K, 'fx_floor0', (H1 - 1, .3, (0, -.2, 0)), (H1 + 5, .9, (0, -.2, 0), (0, 0, 20)), (H1 + 9, (1.1, 1.1, 1), (0, -.2, 0), (0, 0, 30)))
show(K, 'fx_floor1', (H3 - 1, .3, (0, -.2, 0)), (H3 + 6, 1.2, (0, -.2, 0), (0, 0, -20)), (H3 + 12, (1.5, 1.5, 1), (0, -.2, 0), (0, 0, -34)))
for i, (b, dv) in enumerate(BITS):
    show(K, b, (HIT, .3, (0, 0, 0)), (HIT + 5, 1.3, tuple(dv * .75), (70, 40 * i, 60)), (HIT + 11, 1.1, tuple(dv * 1.15 - A(0, 0, .15)), (120, 40 * i, 120)), (HIT + 18, .1, tuple(dv * 1.35 - A(0, 0, .75)), (200, 40 * i, 200)))
m.play('attack', ATT, {H1 - 5: UP1, H1: DN1, H1 + 1: DN1, H2 - 4: UP1, H2: DN1, H2 + 1: DN1, H3 - 6: UP3, H3 - 3: UP3, H3: DN3, H3 + 2: DN3, H3 + 6: KICK, H3 + 14: KICK, 62: COOL}, K, step=1, hit=HIT)

DEF, GA, GB = 66, 13, 48
GUARD = arms(m.fight(1, .42, .95, 14, 6, (0, .10)), A(-.38, -1.18, 6.05), A(.38, -1.42, 5.92), (.9, -.35, -.7), (-.9, -.35, -.7))
PUSHED = arms(m.fight(1, .58, 1.0, 14, 2, (0, .32)), A(-.36, -.98, 5.88), A(.36, -1.20, 5.75), (.9, -.35, -.7), (-.9, -.35, -.7))
WIDE = arms(m.fight(1, .20, .85, 18, 0, (0, .10)), A(1.35, -.95, 5.35), A(-1.35, -.95, 5.35), (.8, .8, -.3), (-.8, .8, -.3))
K = m.blink({}, 27, 58, shut=.35)
show(K, 'fx_bar', (GA - 8, (.2, 1, 1)), (GA - 5, 1), (26, 1), (28, (1.05, 1.05, 1.12)), (32, 1), (GB, 1), (GB + 4, (.1, 1, 1)))
for i, b in enumerate(CELL):
    f0 = GA - 6 + i
    show(K, b, (f0, .1), (f0 + 2, 1.25), (f0 + 4, 1), (26, 1), (28, 1.18), (32, 1), (GB - 6 + (NB - i) // 2, 1), (GB - 3 + (NB - i) // 2, .05))
for i, b in enumerate(COLS):
    f0 = GA - 3 + abs(i - 4)
    e = arc(math.radians(-64 + 16 * i))
    hit_ = max(0, 1 - abs(i - 4) / 3)
    out = tuple(-e * [1, 1, 0] * -.0)
    psh = tuple(A(-math.sin(math.radians(-64 + 16 * i)), math.cos(math.radians(-64 + 16 * i)), 0) * .13 * hit_)
    show(K, b, (f0, (1, 1, .05)), (f0 + 3, (1, 1, 1.08)), (f0 + 5, 1), (26, 1, (0, 0, 0)), (28, 1, psh), (33, 1, (0, 0, 0)), (GB - 1 + abs(i - 4) // 2, 1), (GB + 3 + abs(i - 4) // 2, (1, 1, .04)))
show(K, 'fx_block', (25, .3), (28, 1.0), (32, 1.15), (36, .1))
show(K, 'fx_floor0', (GA - 3, .4), (GA + 4, 1.15, (0, 0, 0), (0, 0, 20)), (GA + 9, (1.35, 1.35, 1), (0, 0, 0), (0, 0, 32)))
show(K, 'fx_floor1', (27, .5), (33, 1.2, (0, 0, 0), (0, 0, -20)), (38, (1.4, 1.4, 1), (0, 0, 0), (0, 0, -32)))
m.play('defend', DEF, {6: WIDE, GA: GUARD, 25: GUARD, 28: PUSHED, 35: GUARD, GB: GUARD}, K, guard=(GA, GB))

# summon: down on one knee, one fist on the floor; she rises, and the gauntlets meet
SUM = 58


def kneel(drop, lean, head):
    p = m.fight(1, 1, 1, 14, lean)
    p['hips'] = dict(rot=(lean * .5, 0, -10), loc=(0, .10 * U, -drop * U))
    p['head'] = (head, 0, 4)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.42 * U, -1.45 * U, an), (.30, -1, .2), 8)
    m.place(p, 'leg.R', (-.40 * U, 1.70 * U, an + .16 * U), (-.18, -1, -.35), Euler([math.radians(a) for a in (52, 0, -8)], 'XYZ').to_quaternion())
    return p


FIST = arms(kneel(2.0, 44, 14), A(.75, -1.70, 3.10), A(-.75, -1.55, .95), (1, .4, .2), (-1, .3, .2))
WAKE = arms(kneel(1.95, 38, -22), A(.75, -1.70, 3.15), A(-.75, -1.50, .98), (1, .4, .2), (-1, .3, .2))
RISE = arms(m.fight(1, .30, .85, 20, 2, (0, .10)), A(1.55, -.60, 5.05), A(-1.55, -.60, 5.05), (.6, 1, -.2), (-.6, 1, -.2))
CLASH = arms(m.fight(1, .34, .85, 16, 6, (0, .10)), A(.30, -1.42, 5.55), A(-.30, -1.42, 5.55), (1, .1, -.1), (-1, .1, -.1))
CLASH['head'] = (6, 0, 0)
SHOW = arms(m.fight(1, .20, .75, 22, 0, (0, .10)), A(.42, -1.40, 5.55), A(-1.20, -.62, 5.00), (1, .2, -.3), (-.8, 1, -.1))
SHOW['head'] = (-10, 5, -6)
CL = A(0, -1.62, 5.60) * U
K = {}
show(K, 'fx_floor0', (2, .3), (9, 1.0, (0, 0, 0), (0, 0, 18)), (15, (1.35, 1.35, 1), (0, 0, 0), (0, 0, 32)))
show(K, 'fx_floor1', (31, .4), (37, 1.2, (0, 0, 0), (0, 0, -20)), (44, (1.6, 1.6, 1), (0, 0, 0), (0, 0, -34)))
show(K, 'fx_flash', (31, .2, tuple(CL - rest)), (33, 1.6, tuple(CL - rest)), (38, .05, tuple(CL - rest)))
for i, (b, dv) in enumerate(BITS):
    o = CL - TGT; dv = dv * [1, -1, 1]
    show(K, b, (32, .3, tuple(o)), (37, 1, tuple(o + dv * .5), (70, 40 * i, 60)), (42, .9, tuple(o + dv * .85 - A(0, 0, .10)), (120, 40 * i, 120)), (49, .1, tuple(o + dv * 1.0 - A(0, 0, .55)), (200, 40 * i, 200)))
for i, (b, tl) in enumerate(PRESS):
    for f, x in ((38 + 2 * i, 0), (40 + 2 * i, 1), (42 + 2 * i, 0)):
        K.setdefault(f, {})[b] = dict(loc=tuple(-tl * .05 * U * x))
m.play('summon', SUM, {0: FIST, 9: FIST, 15: WAKE, 25: RISE, 28: RISE, 32: CLASH, 35: CLASH, 44: SHOW, 48: SHOW, SUM: READY}, K, step=1)


# ---------------------------------------------------------------- fewer triangles where nobody sees them
def slim(g, n):
    if sum(len(f) - 2 for f in g.f) <= n:
        return
    v0, w0 = g.v.copy(), g.w
    g.decimate(n)
    if w0[0] == 'map':
        kd = KDTree(len(v0))
        for i, v in enumerate(v0):
            kd.insert(v, i)
        kd.balance()
        ix = np.array([kd.find(v)[1] for v in g.v])
        g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)


_obj = m._make_object


def _lean(name, parts):
    for g in parts:
        k = sum(len(f) - 2 for f in g.f)
        if g.fx:
            continue
        if g.mat == 'bone' and k > 8000:
            slim(g, 4200)
        elif g.mat == 'skin' and k > 2500:
            slim(g, int(k * .5))
        elif g.mat == 'metal' and 500 < k < 1600:
            slim(g, int(k * .62))
        elif g.mat in ('bone', 'cloth') and k > 1800:
            slim(g, int(k * .65))
    return _obj(name, parts)


m._make_object = _lean

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'top':
        m.preview(sys.argv[1], [('body', -135, 58), ('body', 45, 58), ('body', 8, -4), ('body', 90, 5)], None, 0, size=640)
    elif len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 3), ('body', 160, 8), ('head', 22, 1), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=-3, zoom=1.0), ao_tint='#1a2a5a', ao=0 if '--draft' in sys.argv else .5)
