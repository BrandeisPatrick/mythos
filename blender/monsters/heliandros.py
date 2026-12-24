"""Heliandros, Bearer of the Dawn Spear: a tall hero sealed in golden armour. A crested helmet before a ring of sun rays, a muscled cuirass over
a white tunic, a honey-gold cloak, a round shield that is the sun itself and a spear whose blade holds the first light of the day.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('heliandros', 'Heliandros, Bearer of the Dawn Spear', H=2.6, build=dict(BUILD['m'], wide=BUILD['m']['wide'] * 1.06), deck='Myth', attribute='LIGHT', type='Warrior', level=5, atk=2100, defense=2200,
          accent='#ffc861', range='melee', reach=3.7,
          lore='He was given the first ray of the first morning and told to carry it no further than the next hill. '
               'That was nine thousand hills ago, and the night has yet to find him with his back turned.')
U = m.U
A0, A1, A2, A3 = '#7a4a10', '#d9961f', '#f6c445', '#ffe9a6'              # gold, dark to light
IV, IV2 = '#fff6e2', '#d8c4a0'                                            # tunic and enamel
C0, C1, C2 = '#8a2408', '#ee5a14', '#ffae55'                              # the dawn: plume, lining, gems
INK = '#1b1413'
EDGE = '#ffdc7a'
SUN = '#ff7600'
B0, B1, B2 = '#4a2a0e', '#9a5f1a', '#d08e2c'                              # old bronze under the bright gold
RAY = (np.array([0, .06, .30, .60, .85, 1.0]), np.array([.55, .90, .74, .46, .20, .07]))       # a sun ray: broad foot, straight taper, small round tip
gold = lambda t: ramp([(0, A0), (.45, A1), (1, A2)], np.clip(t, 0, 1))

m.hands(left=140, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the shaft lies where the closed fingers really meet
m.suit(INK)

# ---------------------------------------------------------------- helmet
F = m.helm((B0, B1, A1), eye='#fff0b0', slant=.40, slit=.98, brow_=(A1, A3), keel=.095, muzzle=.055, trim=EDGE, mat='metal', crest=False, holes=False, jaw=.24)
# cheek plates that leave a dark gap down the middle, and a long nose guard before it
F.shell(lambda c: lo(c.ax - .75 - .10 * np.maximum(147 - c.z, 0), 150.2 + .30 * c.ax - c.z, (1.22 - c.aa) * 9 - .30 * np.maximum(148 - c.z, 0), c.z - 138.2 + .10 * c.ax), .100, lambda c: ramp([(0, B1), (.5, A1), (1, A2)], (c.z - 139) / 12), EDGE, mat='metal', trim_r=.012, double=True)
F.shell(lambda c: lo((.62 + .045 * np.maximum(c.z - 149, 0)) - c.ax, c.z - 143.0, 162 - c.z), .136, lambda c: ramp([(0, A1), (1, A3)], (c.z - 143) / 18), EDGE, mat='metal', trim_r=.009)
F.shell(lambda c: lo(.95 + .10 * np.maximum(147 - c.z, 0) - c.ax, 149.5 - c.z, c.z - 139.6), .066, '#0a0705', None, mat='cloth')
F.scroll(6.6, 158.4, 1.7, 200, 1.2, 1, mirror=True, off=.052, r=.0080, col=EDGE)
F.scroll(5.6, 145.2, 1.7, 30, 1.2, -1, mirror=True, off=.112, r=.0075, col=EDGE)
for q_ in (1, -1):                                                       # a small sun at each temple
    c_ = m.HC + A(q_ * .455, .02, .03) * U
    n_ = unit(A(q_, -.10, .05))
    for i in range(14):
        a_ = 2 * pi * i / 14
        d_ = unit(np.cross(n_, UP)) * cos(a_) + UP * sin(a_)
        m.add(tone(petal(c_ + d_ * .07 * U, d_, n_, (.19 if i % 2 else .11) * U, .055 * U, 0, RAY, .022 * U, 0, 8, 0, .008), [(0, A1), (1, A3)]).use('metal'), 'head')
    m.jewel((c_ + n_ * .02 * U, n_, None), .078, SUN, EDGE, bone='head')

# the comb and the plume: locks that stand up from the brow and fall down the back
arcP = lambda th, r=0.0: m.HC + np.stack([0 * th, sin(th) * (.52 + r) + .01, cos(th) * (.565 + r)], -1) * U
th = np.radians(np.linspace(-46, 128, 40))
comb = arcP(th, .045)
cN = np.stack([0 * th, sin(th), cos(th)], -1)
m.add(sweep(comb, cN, .070 * U * (.55 + .45 * sin(np.linspace(.25, pi - .1, 40))), .060 * U, 0, 16).paint(A1).use('metal'), 'head')
for s_ in (1, -1):
    m.add(cord(comb + A(s_ * .058 * U, 0, .034 * U * 0) + cN * .045 * U, cN, .014 * U, 1, False, None, EDGE), 'head')
back = m.HC + A(0, .62, .10) * U
CR = m.chain('crest', [back, back + A(0, .16, -.62) * U, back + A(0, .20, -1.35) * U, back + A(0, .32, -2.05) * U], 'head')
m.soft.append(dict(bones=CR, w=.42, gain=.7, amp=2.2, most=34))
nl = 21
for i in range(nl):
    k = i / (nl - 1)
    t_ = math.radians(-44 + 168 * k)
    d = A(0, sin(t_), cos(t_))
    L = (np.interp(k, (0, .12, .45, .75, 1), (.40, .62, .80, .95, 1.35))) * U
    o = arcP(np.array(t_), .05)
    sweepb = A(0, 1, -.35 - 1.5 * k)
    for j, x in enumerate((-1, 1, 0)):
        if j == 2 and i % 2:
            continue
        q = np.linspace(0, 1, 9)
        P = o + np.outer(q * L * (1.0 if j < 2 else 1.08), d) + np.outer(q ** 1.9 * L * (.50 + .25 * k), unit(sweepb)) + np.outer(x * U * (.030 + .085 * sin(pi * q * .85)), A(1, 0, 0))
        if k > .7:                                                       # the last ones hang
            P[:, 2] -= (q ** 2) * (k - .7) * 1.6 * U
            P[:, 1] = np.minimum(P[:, 1], m.HC[1] + (.95 + .20 * q) * U)
        g = lock(P, A(x if x else 1, 0, .001), (.17 + .05 * k) * U, .060 * U, (C0, C1, C2), strands=4, seed=i * 3 + j)
        m.add(g, bones=['head', *CR] if k > .55 else ['head'], power=5)

# the sun behind the head
SC_, SN_ = m.HC + A(0, .50, .06) * U, unit(A(0, -1, .20))
su_ = unit(UP - SN_ * SN_[2])
sr_ = np.cross(su_, SN_)
for R, r, c in ((.80, .042, A2), (.70, .016, EDGE)):
    a_ = np.linspace(0, 2 * pi, 72, endpoint=False)
    P = SC_ + (np.outer(cos(a_), sr_) + np.outer(sin(a_), su_)) * R * U
    m.add(cord(P, np.tile(SN_, (72, 1)), r * U, .8, True, None, c, 10), 'head')
for i in range(16):
    a_ = 2 * pi * (i + .5) / 16
    d = sr_ * cos(a_) + su_ * sin(a_)
    big = i % 2 == 0
    if sin(a_) < -.80:
        continue
    m.add(tone(petal(SC_ + d * .82 * U, d, SN_, (.62 if big else .34) * U, (.19 if big else .13) * U, 0, RAY, .050 * U, 0, 12, 0, .020), [(0, B1), (.5, A1), (1, A3)], A0).use('metal'), 'head')
for a_ in (.35, pi - .35, pi / 2):                                       # stays that carry the ring
    d = sr_ * cos(a_) + su_ * sin(a_)
    m.add(rod(np.array([m.HC + d * .42 * U + A(0, .22, 0) * U, SC_ + d * .60 * U, SC_ + d * .79 * U]), .024 * U, 10, 4).paint(A1).use('metal'), 'head')

m.gorget((B1, A2), 2, EDGE, high=140.6, point=2.4, mat='metal')

# ---------------------------------------------------------------- the muscled cuirass
blob = lambda c, x, z, sx, sz: np.exp(-((c.ax - x) / sx) ** 2 - ((c.z - z) / sz) ** 2)
muscle = lambda c: np.where(c.y < 1, .050 * blob(c, 7.2, 121.5, 6.0, 4.6) + .022 * (blob(c, 3.3, 112.6, 2.7, 2.3) + blob(c, 3.2, 107.2, 2.6, 2.2) + blob(c, 3.0, 102.0, 2.4, 2.1)) + .014 * blob(c, 9.5, 108, 2.6, 6),
                             .030 * blob(c, 7.5, 121, 5.0, 7.0))
m.shell(lambda c: lo(130.6 - c.z - .12 * np.maximum(c.ax - 8, 0) ** 1.3, c.z - 97.4 + .30 * np.maximum(7 - c.ax, 0) * (c.y < 0), c.trunk + 1.2), .040,
        lambda c: ramp([(0, B0), (.45, B1), (.8, A1), (1, A2)], np.clip(.22 + .40 * (c.z - 97) / 33 + 8.5 * muscle(c), 0, 1)), EDGE, mat='metal', lift=muscle, double=True, relax=2)
m.draw([(.4, 117.4), (4.5, 115.8), (9.0, 116.8), (12.0, 119.6)], off=.060, r=.0085, col=B0, mirror=True)      # under the chest
m.draw([(0, 126), (0, 118), (0, 110), (0, 100.5)], off=.052, r=.0065, col=A0)
for z in (110.0, 104.7):
    m.draw([(.3, z), (3.2, z - .5), (6.0, z + .5)], off=.052, r=.0055, col=A0, mirror=True)
m.scroll(8.0, 123.4, 2.6, -40, 1.25, 1, mirror=True, off=.100, r=.0085, col=EDGE)
p, nn, w = m.spot(0, 124.6)
m.jewel((p + nn * .075 * U, unit(nn + A(0, 0, .1)), w), .074, SUN, EDGE, rays=12)
sunray = lambda c0, n0, up0, R0, R1, n, W, bone=None, wts=None, big=1.0: [
    (lambda g: m.add(g, bone) if bone else m._put(g, np.tile(wts, (len(g.v), 1))))(tone(petal(c0 + (np.cross(up0, n0) * cos(2 * pi * i / n) + up0 * sin(2 * pi * i / n)) * R0, np.cross(up0, n0) * cos(2 * pi * i / n) + up0 * sin(2 * pi * i / n), n0,
     (R1 - R0) * (1 if i % 2 == 0 else .68), W, 0, RAY, W * .30, 0, 8, 0, W * .12), [(0, A1), (1, A3)]).use('metal')) for i in range(n)]
sunray(p + nn * .070 * U, nn, unit(UP - nn * nn[2]), .115 * U, .29 * U, 16, .052 * U, wts=w)
# back: a great sun engraved between the shoulder blades
for z, x0 in ((122, 7.5), (114, 6.5), (107, 5.5)):
    m.draw([(x0 - 4.5, z - 2), (x0, z), (x0 + 4, z + 2.2)], back=True, mirror=True, off=.052, r=.0075, col=A0)

# ---------------------------------------------------------------- shoulders and arms
m.shell(lambda c: lo((c.up - .30) * 29, (.80 - c.up) * 29, c.arm + 1.5), .034, lambda c: ramp([(0, IV), (1, IV2)], c.up), EDGE, mat='cloth', lift=lambda c: .03 * cos(np.arctan2(c.y, c.x * c.q - 20) * 14) * smoothstep(c.up, .3, .6))
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    m.pauldron(q_, .60, (B0, A1), 3, EDGE, SUN, 'metal', .82)
    c_ = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .06, 0, .06) * U
    for i in range(5):                                                   # rays that fan over the outer edge
        a_ = math.radians(-64 + 32 * i)
        d = unit(A(q_ * cos(a_), sin(a_), -.50))
        m.add(tone(petal(c_ + d * .30 * U + UP * .16 * U, d, UP, (.50 + .10 * (i == 2)) * U, .26 * U, 44, bud(12, .75, .45, .55), .036 * U, -.18, 12, 24, .014), [(0, A0), (.6, A1), (1, A2)], A0, EDGE, .13, A3, .07).use('metal'), 'upper' + n_)
m.shell(lambda c: lo((c.fo - .16) * 24, (1.00 - c.fo) * 24, c.arm), .038, lambda c: ramp([(0, A2), (.5, A1), (1, B1)], c.fo), EDGE, mat='metal', double=True, lift=lambda c: .035 * smoothstep(c.fo, .45, .16))
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    if q_ < 0:
        o = m.limb('fore' + n_, np.array([.56]), np.array([.9]), np.array([.045 * U]))[0]
        nr = unit(o - (m.P['wrist'] * [q_, 1, 1] * .56 + m.P['elbow'] * [q_, 1, 1] * .44))
        m.jewel((o, nr, None), .052, SUN, EDGE, bone='fore' + n_)
    e = m.P['elbow'] * [q_, 1, 1]                                        # elbow cop
    m.add(tone(petal(e + A(q_ * .10, .16, .16) * U, unit(A(q_ * .25, .15, -1)), unit(A(q_ * .5, 1, 0)), .40 * U, .30 * U, 8, bud(12, .4, .5, .5), .030 * U, -.20, 14, 10, .010), [(0, A1), (1, A2)], A0, EDGE, .14).use('metal'), 'fore' + n_)

# ---------------------------------------------------------------- legs
m.shoes(A1, '#2a1712', shaft=None, toe=A3, trim=EDGE)
m.shell(lambda c: lo((c.th - .52) * 40, (.93 - c.th) * 40, c.leg + 3), .026, '#3a241a', EDGE, mat='skin')
m.shell(lambda c: lo((c.sh + .02) * 37 + 4.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.97 - c.sh) * 37, c.leg), .050, lambda c: ramp([(0, A2), (.4, A1), (1, B1)], c.sh), EDGE, mat='metal', double=True)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.10]), np.array([0.]), np.array([.075 * U]))[0]
    sunray(o, FRONT, UP, .075 * U, .24 * U, 14, .050 * U, 'shin' + n_)
    m.jewel((o + FRONT * .012 * U, FRONT, None), .072, SUN, EDGE, bone='shin' + n_)

# ---------------------------------------------------------------- tunic, strips, belt, cloak
m.skirt(100.5, 1.95, .62, pleats=20, col=(IV2, IV), inside='#b98d5a', trim=EDGE, off=.055, deep=.040, nb=12, pattern=lambda a, q: float(.80 < q < .87) * .9)
for row, (L, W_, z_, o_, c0) in enumerate(((1.22, .30, 99.5, .125, 0), (.70, .31, 100.4, .175, 1))):
    n = 14
    for i in range(n):
        aa = 2 * pi * (i + .5 * row) / n
        aa = aa if aa <= pi else aa - 2 * pi
        o = m.torso(np.array([aa]), z_, np.array([o_ * U]))[0]
        r_ = A(sin(aa), -cos(aa), 0)
        b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
        g = petal(o, -UP + r_ * .34, r_, L * U, W_ * U, 2, bud(9, .20, .90, .30), .026 * U, -.12, 12, 0)
        tone(g, [(0, B1), (.5, A1), (1, A2)] if row else [(0, C0), (.6, '#c23f22'), (1, C1)], None, EDGE, .16)
        m.add(g.use('metal' if row else 'skin'), b)
        if row == 0:
            d_ = unit(-UP + r_ * .34)
            m.add(ball((.040 * U, .040 * U, .026 * U), 12, 7).aim(o + d_ * L * .88 * U + r_ * .022 * U, r_, UP).paint(A3).use('metal'), b)
m.belt(101.6, .115, .105, '#4a2418', EDGE, thick=.032)
f_ = m.torso(np.zeros(1), 101.6, np.array([.165 * U]))[0]
sunray(f_, FRONT, UP, .11 * U, .28 * U, 16, .055 * U, 'hips')
m.jewel((f_ + FRONT * .010 * U, FRONT, None), .100, SUN, EDGE, bone='hips')
m.cape(('#7d450e', '#e39a24'), 4.9, 1.22, 1.15, 5, EDGE, 131.5, inside=C1, off=.30, hem=lambda u: 1 - .05 * abs(sin(u * pi * 2.5)), pattern=lambda u, q: .85 * float(.84 < q < .91 or (.93 < abs(u) and q > .05)))
for q_ in (1, -1):                                                       # brooches
    p, nn, w = m.spot(q_ * 11.0, 128.6)
    m.jewel((p + nn * .13 * U, unit(nn + A(0, -.4, .2)), w), .080, SUN, EDGE, rays=10)

# a great sun on his back holds the cloak: the first thing his own side sees of him
bk = m.torso(np.array([pi]), 121.5, np.array([.50 * U]))[0]
bn_ = unit(A(0, 1, .18)); bu_ = unit(UP - bn_ * bn_[2])
m.add(lathe([(0, .07 * U), (.20 * U, .065 * U), (.33 * U, .03 * U), (.38 * U, 0), (.33 * U, -.05 * U), (0, -.05 * U)], 40, 3, 180).aim(bk, bn_, bu_).paint(B1).use('metal'), 'chest')
a_ = np.linspace(0, 2 * pi, 48, endpoint=False)
for R, w_, c in ((.375, .030, A2), (.235, .014, EDGE)):
    P = bk + bn_ * (.012 if R > .3 else .058) * U + (np.outer(cos(a_), np.cross(bu_, bn_)) + np.outer(sin(a_), bu_)) * R * U
    m.add(cord(P, np.tile(bn_, (48, 1)), w_ * U, .9, True, None, c, 8), 'chest')
sunray(bk, bn_, bu_, .36 * U, .72 * U, 16, .130 * U, 'chest')
m.jewel((bk + bn_ * .060 * U, bn_, None), .150, SUN, EDGE, rays=12, bone='chest')

# ---------------------------------------------------------------- the dawn spear, along the grip of the right hand
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
Bs = lambda *q: np.array([B(*x) for x in q])
BUTT, TIP = 1.40 / U, 2.05 / U                                          # below and above the fist, in heads
m.bone('spear', B(0, 0, .1), B(0, 0, 2.5), 'hand.R')
S_ = lambda g: m.add(g, 'spear')
SD = lambda prof, sg=26: lathe([(r * U, z * U) for r, z in prof], sg - 6, 2, 180).aim(g_, ax, side)
S_(rod(Bs((0, 0, -BUTT + .55), (0, 0, TIP - 1.75)), .046 * U, 18, 2).paint('#4a1f16').use('skin'))
for z0, z1 in ((-.62, .62), ):                                          # the bound grip
    h = np.linspace(0, 1, 110)
    S_(cord(g_ + np.outer(.050 * U * cos(h * 64), side) + np.outer(.050 * U * sin(h * 64), pn) + np.outer((z0 + (z1 - z0) * h) * U, ax), np.outer(cos(h * 64), side) + np.outer(sin(h * 64), pn), .014 * U, .8, False, None, A1))
for z in (-BUTT + .62, -2.2, -.70, .70, 1.7, TIP - 1.80):
    S_(SD([(.040, z - .10), (.066, z - .07), (.075, z), (.066, z + .07), (.040, z + .10)]).paint(A2).use('metal'))
S_(SD([(0, -BUTT), (.030, -BUTT + .06), (.060, -BUTT + .26), (.085, -BUTT + .46), (.060, -BUTT + .56), (.045, -BUTT + .60)]).paint(A1).use('metal'))
# head: a sun ring that carries a long leaf blade with a glowing heart
z0 = TIP - 1.62
a_ = np.linspace(0, 2 * pi, 48, endpoint=False)
P = np.array([B(.20 * cos(t), 0, z0 + .20 * sin(t)) for t in a_])
S_(cord(P, np.tile(pn, (48, 1)), .036 * U, .9, True, None, A2, 10))
S_(ball((.115 * U, .075 * U, .115 * U), 22, 14).aim(B(0, 0, z0), ax, side).grad(C1, '#ffd98a', tuple(ax)).use('glow:#ffb45a'))
for i in range(10):
    t = 2 * pi * (i + .5) / 10
    if abs(sin(t)) > .93:
        continue
    d = side * cos(t) + ax * sin(t)
    S_(tone(petal(B(.21 * cos(t), 0, z0 + .21 * sin(t)), d, pn, (.34 if abs(cos(t)) > .8 else .18) * U, .11 * U, 0, RAY, .040 * U, 0, 10, 0, .012), [(0, A1), (1, A3)], None, EDGE, .14).use('metal'))
z = np.linspace(0, 1, 30)
bw = np.interp(z, (0, .06, .30, .62, .86, .96, 1), (.07, .115, .205, .165, .085, .035, .010))
bl = sweep(np.array([B(0, 0, z0 + .20 + 1.42 * q) for q in z]), pn, U * bw, U * np.maximum(.050 * (1 - z ** 3), .006), 0, 18, .030 * U * (1 - z), True, .85)
tone(bl, [(0, A1), (.25, A2), (.65, '#fff0bd'), (1, '#ffffff')], None, EDGE, .13)
S_(bl.use('metal'))
for s_ in (1, -1):
    hl = sweep(np.array([B(0, s_ * .060 * (1 - q ** 3), z0 + .34 + 1.0 * q) for q in np.linspace(0, 1, 18)]), pn * s_, U * .040 * sin(np.linspace(.15, pi - .02, 18)) ** .7, .012 * U, 0, 12)
    S_(tone(hl, [(0, '#ff8a3a'), (1, '#fff4c8')]).use('glow:#ffc069'))

# ---------------------------------------------------------------- the sun shield on the left forearm
fw, fe = m.P['wrist'], m.P['elbow']
fd = unit(fw - fe)
SN = unit(np.cross(fd, A(0, 1, 0))); SN = SN if SN[0] > 0 else -SN
SC = fe + (fw - fe) * .62 + SN * .34 * U
up_ = -fd
sd = np.cross(up_, SN)
m.bone('shield', SC, SC + SN * .3 * U, 'fore.L')
H_ = lambda g: m.add(g, 'shield')
RS = 1.28                                                                # radius in heads
face_ = lambda r: .26 * (1 - (np.asarray(r) / RS) ** 2)                  # the dome
on_ = lambda r, t, h=0.0: SC + (sd * cos(t) + up_ * sin(t)) * r * U + SN * (float(face_(r)) + h) * U
rs = np.linspace(0, RS, 13)
disc = lathe([(r * U, face_(r) * U) for r in rs[::-1]][::1] + [(0, -.05 * U), (RS * .5 * U, (face_(RS * .5) - .06) * U), (RS * .97 * U, -.05 * U)][::1], 72, 1, 180) if False else \
    lathe([(r * U, float(face_(r)) * U) for r in rs[:-1]] + [(RS * U, 0), (RS * .985 * U, -.045 * U)] + [(r * U, float(face_(r) - .05) * U) for r in rs[-2::-1]], 56, 1, 180)
rad = np.hypot(disc.v[:, 0], disc.v[:, 1]) / U
disc.col[:, :3] = ramp([(0, A1), (.36, B1), (.50, B0), (.52, IV2), (.80, IV), (.86, IV2), (.88, B0), (1, B1)], rad / RS)
disc.tint('#5a2a18', (disc.normals()[:, 2] < -.2) * 1.0)
H_(disc.aim(SC, SN, up_).use('metal'))
a_ = np.linspace(0, 2 * pi, 64, endpoint=False)
for r, w_, c in ((RS * 1.0, .058, A2), (RS * .87, .020, EDGE), (RS * .51, .026, EDGE), (RS * .30, .018, EDGE)):
    H_(cord(np.array([on_(r, t, .012) for t in a_]), np.tile(SN, (64, 1)), w_ * U, .9, True, None, c, 6))
for i in range(24):                                                      # studs in the outer band
    H_(ball((.034 * U, .034 * U, .024 * U), 12, 8).aim(on_(RS * .935, 2 * pi * i / 24, .02), SN, up_).paint(A3).use('metal'))
for i in range(16):                                                      # sixteen rays over the ivory
    t = 2 * pi * i / 16
    big = i % 2 == 0
    r0, r1 = RS * .50, RS * (.83 if big else .72)
    q = np.linspace(0, 1, 12)
    wob = 0 if big else .055
    P = np.array([on_(r0 + (r1 - r0) * k, t + wob * sin(k * 2 * pi), .018) for k in q])
    g = sweep(P, SN, U * (.105 if big else .075) * np.interp(q, (0, .25, .7, .93, 1), (.9, 1, .62, .25, .06)), .030 * U, 0, 14, .012 * U)
    H_(tone(g, [(0, A1), (1, A2)] if big else [(0, C1), (1, C2)], None, EDGE, .14).use('metal' if big else 'bone'))
for i in range(12):                                                      # petals round the heart
    t = 2 * pi * i / 12
    d = sd * cos(t) + up_ * sin(t)
    H_(tone(petal(on_(RS * .17, t, .02), d - SN * .10, SN, .24 * U, .12 * U, 0, RAY, .030 * U, 0, 12, 0, .012), [(0, A1), (1, A3)], None, EDGE, .14).use('metal'))
m.jewel((on_(0, 0, .015), SN, None), .20, SUN, EDGE, rays=0, bone='shield')
W0 = Matrix([list(SN), list(up_), list(np.cross(SN, up_))]).transposed()


def facing(n, u=UP):
    """True rotation that lets the shield look along n, its top towards u."""
    n = unit(n); u = unit(np.asarray(u, float) - n * np.dot(n, u))
    return (Matrix([list(n), list(u), list(np.cross(n, u))]).transposed() @ W0.transposed()).to_quaternion()


# ---------------------------------------------------------------- posture and moves
def arms(p, spear, along, palm=(1, -.3, 0), shield=None, look=(0, -1, 0), pole=(-.8, .5, -.7), lpole=(.9, .4, -.7)):
    """The spear hand at `spear`, the blade along `along`; the left wrist at `shield`, its sun looking to `look`."""
    m.hold(p, -1, spear, along, palm, pole)
    m.place(p, 'arm.L', shield, lpole)
    m._turn(p, 'shield', facing(look))
    # the whole forearm stays behind the shield, however it is turned
    n = unit(look); D_ = m._D(p, 'shield'); c = np.array(D_ @ Vector(SC))
    over = max((np.array(m._D(p, b) @ Vector(x)) - c) @ n + k * U for b, x, k in (('hand.L', m.grip[1][0], .27), ('fore.L', m.P['wrist'], .22), ('fore.L', m.P['elbow'], .24)))
    if over > 0:
        p['shield']['loc'] = tuple(m._D(p, 'fore.L').to_3x3().inverted() @ Vector(n * over))
    return p


READY = arms(m.stand(1, 10, 1.18, -12), A(-.70, -.26, 1.44), (-.12, .03, 1), (1, -.35, 0), A(.70, -.30, 1.24), (.93, -.36, .10), lpole=(1, .5, -.2))
m.stance(READY)
BREATH = arms(m.stand(1, 12, 1.18, -2), A(-.70, -.26, 1.455), (-.12, .03, 1), (1, -.35, 0), A(.71, -.31, 1.262), (.93, -.36, .10), lpole=(1, .5, -.2))
BREATH['hips']['loc'] = (.11 * U, 0, -.016 * U); BREATH['chest'] = (-1.8, 5, 6); BREATH['head'] = (-5, -2, 4)


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


O, END = A(-.05, -2.0, 1.46), A(-.05, -3.75, 1.42)
AX = unit(END - O)
ex, ey = unit(np.cross(AX, UP)), unit(np.cross(np.cross(AX, UP), AX))
LOOK = unit(A(0, .25, 1))                                                # flat effects look up at the battle camera


def beam(R, L, cols, n=14, prof=((0, .15), (.10, 1), (.55, .72), (1, 0))):
    """A blade of light along the thrust: round, pointed at its far end."""
    t = np.linspace(0, 1, 18)
    k = np.interp(t, *zip(*prof))
    g = sweep(O + np.outer(t * L, AX), UP, R * np.maximum(k, .01), R * np.maximum(k, .01), 0, n)
    g.col[:, :3] = ramp(cols, g.t)
    return g


fxb('fx_ray', O, AX, 1.0)
m.add(beam(.075, 2.75, [(0, '#ffffff'), (1, '#fff1c0')]).use('glow:#fff4cf'), 'fx_ray')
g = beam(.20, 2.55, [(0, '#ffe08a'), (.5, '#ffb43a'), (1, '#ff7a35')]); g.col[:, 3] = np.interp(g.t, (0, .7, 1), (.62, .50, .15))
m.add(g.use('fx'), 'fx_ray')
for k in range(3):                                                       # three ribbons of dawn wind round it
    n = fxb(f'fx_wind{k}', O, AX, 1.0)
    q = np.linspace(0, 1, 34)
    R = .10 + .30 * sin(pi * q ** .8) ** .9
    an = 2 * pi * 1.5 * q + 2 * pi * k / 3
    out_ = np.outer(cos(an), ex) + np.outer(sin(an), ey)
    g = sweep(O + np.outer(q * 1.9, AX) + out_ * R[:, None], out_, .075 * sin(np.linspace(.12, pi - .03, 34)) ** .8 + .004, .012, 0, 10)
    m.add(tone(g, [(0, '#ff5a30'), (.5, '#ffb347'), (1, '#fff3cc')]).use('bone'), n)
fxb('fx_sun', END)                                                       # the blow: a sun comes up
for i in range(16):
    a_ = 2 * pi * i / 16
    d = np.cross(LOOK, A(1, 0, 0)) * sin(a_) + A(1, 0, 0) * cos(a_)
    big = i % 2 == 0
    m.add(tone(petal(END + d * .50, d, LOOK, .95 if big else .58, .26 if big else .19, 0, RAY, .05, 0, 10, 0, .03), [(0, '#ffcf5a'), (.6, '#ffb02e'), (1, '#ff7a35')] if big else [(0, '#ff7a45'), (1, '#ffd08a')], None, '#fff3c4', .16).use('glow:#ffc24a'), 'fx_sun')
m.add(lathe([(0, .13), (.20, .12), (.40, .07), (.50, 0), (.40, -.06), (0, -.10)], 40, 3, 180).grad('#ffb02e', '#fff6d6', 'z', -.02, .12).aim(END, LOOK, FRONT).use('glow:#ffe9a8'), 'fx_sun')
fxb('fx_ring', END)
m.add(disc_ring(1.30, .16, 64, '#ffffff', '#ffb347', 1, .55).aim(END, LOOK, FRONT), 'fx_ring')
fxb('fx_ring2', END)
m.add(disc_ring(1.05, .07, 64, '#ff7a45', '#ff7a45', .95, .8).aim(END, LOOK, FRONT), 'fx_ring2')
FLY = []
for i in range(10):
    n = fxb(f'fx_mote{i}', END)
    a_ = 2 * pi * i / 10 + .2
    FLY.append(unit(A(cos(a_), sin(a_) * .8, .35 + .45 * (i % 3))))
    m.add(lathe([(0, -.10), (.035, -.02), (.035, .02), (0, .10)], 10, 2, 180).aim(END, FLY[-1], UP).paint('#ffe6a0').use('glow:#ffe6a0'), n)
GC = A(.06, -1.05, 1.42)                                                 # the heart of the guarding sun
GN = unit(A(0, -1, .22)); gu = unit(UP - GN * GN[2]); gs_ = np.cross(gu, GN)
fxb('fx_halo', GC, GN)
for i in range(20):
    a_ = 2 * pi * i / 20
    d = gs_ * cos(a_) + gu * sin(a_)
    big = i % 2 == 0
    m.add(tone(petal(GC + d * .78 + GN * -.17, d, GN, 1.02 if big else .66, .30 if big else .19, 0, RAY, .060, 0, 10, 0, .025), [(0, '#ffb02e'), (.6, '#ffcf5a'), (1, '#fff0bd')] if big else [(0, '#ff5a14'), (1, '#ffae55')], None, '#fff3c4', .15).use('glow:#ffc24a'), 'fx_halo')
fxb('fx_halo2', GC, GN)
m.add(disc_ring(1.02, .10, 72, '#fff6d6', '#ffb02e', 1, .9).aim(GC, GN, UP), 'fx_halo2')
fxb('fx_wave', GC, GN)
m.add(disc_ring(1.20, .12, 72, '#ffffff', '#ffb347', 1, .5).aim(GC + GN * .20, GN, UP), 'fx_wave')
fxb('fx_floor', A(0, -.55, .02))
m.add(disc_ring(1.35, .09, 72, '#ffcf5a', '#ff8a3a', 1, .9).move(0, -.55, .02), 'fx_floor')
m.add(disc_ring(1.18, .03, 72, '#fff0bd', '#fff0bd', .9, .9).move(0, -.55, .022), 'fx_floor')

m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 26, 70), loop=True, step=3)

# ---------------------------------------------------------------- attack: shield up, two running steps, one long thrust with the first ray of the day
ATT, HIT = 66, 30
IN = (1, 0, -.15)
COIL = arms(m.fight(1, .55, 1.0, 48, 8, (0, .55)), A(-.52, .42, 1.50), (.10, -1, .04), IN, A(.30, -.46, 1.42), (.30, -1, .12), pole=(-.9, .5, .3), lpole=(1, .2, -.5))
RUN = arms(m.fight(-1, .20, .62, 20, 13, (0, -.75)), A(-.56, -.02, 1.52), (.08, -1, .03), IN, A(.34, -.86, 1.46), (.25, -1, .12), pole=(-.9, .5, .3), lpole=(1, .2, -.5))
LUNGE = arms(m.fight(-1, .92, 1.42, 62, 13, (0, -2.0)), A(-.10, -1.74, 1.46), (.015, -1, -.01), IN, A(.62, -.10, 1.36), (.95, -.25, .15), pole=(-.8, .3, -.5), lpole=(.7, .8, -.3))
HOLD = arms(m.fight(-1, .88, 1.42, 66, 14, (0, -2.05)), A(-.09, -1.80, 1.48), (.02, -1, .01), IN, A(.66, -.06, 1.34), (.96, -.20, .15), pole=(-.8, .3, -.5), lpole=(.7, .8, -.3))
BACK = arms(m.fight(-1, .22, .70, 22, 4, (0, -.45)), A(-.62, -.42, 1.50), (-.10, -.62, .75), (1, -.2, .1), A(.58, -.52, 1.32), (.75, -.65, .10), lpole=(1, .3, -.4))
K = m.blink({}, 52)
show(K, 'fx_ray', (HIT - 4, (.2, .4, .2)), (HIT, (1, 1, 1)), (HIT + 5, (1.1, 1.05, 1.1)), (HIT + 11, (.05, 1.1, .05)))
for k in range(3):
    show(K, f'fx_wind{k}', (HIT - 4, (.5, .1, .5), (0, 0, 0), (0, 0, 0)), (HIT, (1, 1, 1), (0, 0, 0), (0, 70, 0)), (HIT + 8, (1.25, 1.05, 1.25), (0, 0, 0), (0, 160, 0)), (HIT + 13, (.08, 1.05, .08), (0, 0, 0), (0, 210, 0)))
show(K, 'fx_sun', (HIT - 1, .15, (0, 0, 0), (0, 0, 0)), (HIT + 3, 1.15, (0, 0, 0), (0, 0, 25)), (HIT + 11, 1.05, (0, 0, .05), (0, 0, 55)), (HIT + 17, 0, (0, 0, .1), (0, 0, 95)))
show(K, 'fx_ring', (HIT, .25), (HIT + 6, 1.30), (HIT + 10, 1.55), (HIT + 13, 0))
show(K, 'fx_ring2', (HIT + 2, .3), (HIT + 9, 1.35), (HIT + 14, 1.6), (HIT + 17, 0))
for i, d in enumerate(FLY):
    s_ = 1.2 + .35 * (i % 3)
    show(K, f'fx_mote{i}', (HIT + 1, .5, (0, 0, 0)), (HIT + 7, 1.4, tuple(d * .95 * s_)), (HIT + 15, 1.1, tuple(d * 1.4 * s_)), (HIT + 21, 0, tuple(d * 1.6 * s_)))
m.play('attack', ATT, {11: COIL, 15: COIL, 22: RUN, HIT - 1: LUNGE, HIT + 11: HOLD, 52: BACK}, K, hit=HIT)

# ---------------------------------------------------------------- defend: he sets his feet and the shield grows into the sun
DEF, GA, GB = 66, 15, 47
SPR = dict(palm=(1, -.1, .2), pole=(-1, .4, .1))
WALL = arms(m.fight(1, .72, 1.08, 34, 9, (0, .20)), A(-.60, .02, 1.42), (-.06, -.80, .60), look=(0, -1, .20), shield=A(.10, -.66, 1.30), lpole=(1, .1, -.5), **SPR)
PUSH = arms(m.fight(1, .84, 1.12, 36, 13, (0, .38)), A(-.60, .10, 1.34), (-.06, -.80, .60), look=(0, -1, .20), shield=A(.10, -.56, 1.24), lpole=(1, .1, -.5), **SPR)
FQ = facing(GN, gu)


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def grow(a, f):
    """The shield leaves the arm a little, turns to the rival and grows."""
    w = curve(f, {0: 0, 6: 0, GA - 1: 1, GB: 1, GB + 11: 0, DEF: 0})
    if w > 1e-3:
        q0, p0 = a.d('shield').to_quaternion(), a.at('shield', SC)
        push = .13 * math.exp(-((f - 30) / 2.4) ** 2)
        a.put('shield', p0.lerp(Vector(GC + A(0, push, 0)), w), q0.slerp(FQ, w), 1 + 1.15 * w + .10 * math.exp(-((f - GA) / 2.5) ** 2))


K = m.blink({}, 29, 57, shut=.35)
show(K, 'fx_halo', (GA - 4, .30, (0, 0, 0), (0, 0, 0)), (GA + 2, 1.06), (GA + 6, 1.0), (28, 1.0, (0, 0, 0), (0, 40, 0)), (31, 1.10, (0, .13, 0), (0, 46, 0)), (36, 1.0, (0, 0, 0), (0, 56, 0)), (GB, 1.0, (0, 0, 0), (0, 85, 0)), (GB + 7, 0, (0, 0, 0), (0, 110, 0)))
show(K, 'fx_halo2', (GA - 2, .5), (GA + 3, 1.0), (31, 1.08, (0, .13, 0)), (36, 1.0), (GB, 1.0), (GB + 6, 0))
show(K, 'fx_wave', (29, .5), (34, 1.25), (39, 1.65), (42, 0))
show(K, 'fx_floor', (GA - 5, .2), (GA + 3, 1.0), (31, 1.08), (36, 1.0), (GB, 1.0), (GB + 7, 0))
m.play('defend', DEF, {12: WALL, 27: WALL, 31: PUSH, 38: WALL, GB: WALL}, K, grow, guard=(GA, GB))


# ---------------------------------------------------------------- summon: he kneels behind the shield, the sun comes up behind him, he rises and lifts the spear
SUM, SET = 64, 48
KN = dict(palm=(1, -.35, 0), look=(.25, -1, .10), lpole=(1, .2, -.4))


def kneel(head):
    p = m.fight(1, 2.72, .50, 12, 12, (0, .10))
    m.place(p, 'leg.R', A(-.20, .60, .17), (-.25, -.6, -1), quat((38, 0, -12)))
    arms(p, A(-.66, -.44, 1.44), (-.03, .01, 1), shield=A(.34, -.62, .98), **KN)
    p['head'] = head
    return p


BOW, WAKE = kneel((34, 0, 4)), kneel((-14, 0, 4))
LIFT = arms(m.stand(1, 4, 1.18, -4), A(-.62, -.22, 2.42), (-.10, -.02, 1), (1, -.35, 0), A(.86, -.34, 1.42), (.80, -.60, .10), pole=(-1, .3, -.2), lpole=(1, .5, -.2))
LIFT['head'] = (-14, 0, 2); LIFT['chest'] = (-7, 5, 4)
DROP = arms(m.stand(1, 10, 1.18, -12), A(-.72, -.30, 1.44), (-.12, .03, 1), (1, -.35, 0), A(.72, -.34, 1.18), (.93, -.36, .10), lpole=(1, .5, -.2))
DROP['hips']['loc'] = (.11 * U, 0, -.13 * U)
K = m.blink({}, 57)
S0, S1 = tuple(A(0, 1.55, -.35)), tuple(A(0, 1.55, .55))
show(K, 'fx_halo', (20, .25, S0, (0, 0, 0)), (34, 1.0, S1, (0, 40, 0)), (46, 1.08, S1, (0, 70, 0)), (59, 0, S1, (0, 115, 0)))
show(K, 'fx_halo2', (24, .4, S0), (34, 1.0, S1), (46, 1.0, S1), (56, 0, S1))
C0 = tuple(A(0, .50, 0))
show(K, 'fx_floor', (14, .15, C0), (28, .95, C0), (SET, 1.0, C0), (54, 1.35, C0), (60, 0, C0))
for i, d in enumerate(FLY):
    b_ = A(0, -.05, .25) - END
    s_ = 1.1 + .25 * (i % 3)
    show(K, f'fx_mote{i}', (SET - 1, .4, tuple(b_)), (SET + 5, 1.2, tuple(b_ + d * .9 * s_)), (SET + 14, 0, tuple(b_ + d * 1.4 * s_)))
m.play('summon', SUM, {0: BOW, 15: BOW, 23: WAKE, 27: WAKE, 38: LIFT, 42: LIFT, SET: DROP, SUM: READY}, K)


# ---------------------------------------------------------------- leave out what can never be seen
def lighten(rays=26):
    """Rigid parts of one bone hide each other for good: drop the faces that are closed in on every side, and thin the densest pieces."""
    from mathutils.bvhtree import BVHTree
    m._dress()
    for f in m._forms:
        f._dress()
    m._forms.clear(); m._dress = lambda: None
    k = np.arange(rays) + .5
    ph, th_ = np.arccos(1 - 2 * k / rays), np.pi * (1 + 5 ** .5) * k
    dirs = [Vector(q) for q in np.stack([cos(th_) * sin(ph), sin(th_) * sin(ph), cos(ph)], 1)]
    n0, groups = sum(len(q) - 2 for g in m.parts for q in g.f), {}
    for g in m.parts:
        if g.w[0] == 'map' and list(g.w[1]) and max(np.ptp(v) for v in g.w[1].values()) < 1e-6 and max(v.max() for v in g.w[1].values()) > .999:
            b = max(g.w[1], key=lambda q: g.w[1][q].max())
            g.w = ('rigid', [b], 0)
        if g.w[0] == 'skin' and sum(len(q) - 2 for q in g.f) > 3000:
            g.decimate(1900)
        if g.w[0] == 'rigid' and not g.fx and not g.w[1][0].startswith('fx'):
            n = sum(len(q) - 2 for q in g.f)
            if n > 6000 and g.w[1][0] == 'head':
                g.decimate(3400)
            groups.setdefault(g.w[1][0], []).append(g)
    for gs in groups.values():
        v, f, n = [], [], 0
        for g in gs:
            v.append(g.v); f += [tuple(i + n for i in q) for q in g.f]; n += len(g.v)
        tr = BVHTree.FromPolygons([tuple(p) for p in np.vstack(v)], f)
        for g in gs:
            keep = []
            for q in g.f:
                p = g.v[list(q)]; c = p.mean(0)
                nn_ = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                l = np.linalg.norm(nn_)
                if l < 1e-13:
                    continue
                nn_ = Vector(nn_ / l)
                if not all(tr.ray_cast(Vector(x) + nn_ * .0012, d, 4)[0] is not None for x in (c, *(c + (p - c) * .8)) for d in dirs if d.dot(nn_) > .08):
                    keep.append(q)
            if len(keep) < len(g.f) and keep:
                ids = sorted({i for q in keep for i in q}); mp = {i: j for j, i in enumerate(ids)}
                p0 = g._p0()[ids]
                g.v, g.col, g.f = g.v[ids], g.col[ids], [tuple(mp[i] for i in q) for q in keep]
                g.p0 = p0
    print('  hidden triangles left out:', n0 - sum(len(q) - 2 for g in m.parts for q in g.f))


lighten()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 5), ('body', 160, 10), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='attack', frame=53, yaw=26, pitch=-3, zoom=1.35), ao_tint='#5a3a2a', ao=0 if '--draft' in sys.argv else .5)
