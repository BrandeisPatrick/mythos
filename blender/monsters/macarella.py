"""Macarella, Duchess of Layers: a court lady sealed in porcelain and dark lacquer. A mask with cold lights under a tower of piped cream, a dress of
four great macaron tiers that can climb and close round her like a shell, a war fan of wafer blades, and four gold-edged discs that hang behind her.
The tiers ride on their own bones (`dress`), so do the blades of the fan (`fan`) and the discs (`halo`).
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('macarella', 'Macarella, Duchess of Layers', H=2.4, build='f', skin='#ffe3d2', deck='Candy', role='medium', attribute='LIGHT', type='Spellcaster',
          level=5, atk=2000, defense=2200, accent='#c8fff2', range='ranged',
          lore='At her court nobody has ever seen a blade drawn. They have only heard the fan close, and counted the empty chairs.')
U = m.U
P0, P1, P2, P3 = '#c2538a', '#ff8fbe', '#ffb8d8', '#ffe0ed'
K0, K1, K2 = '#2a0c18', '#5a1d36', '#a34a6c'
IV, IV2 = '#fffaf2', '#ecccc8'
W0, W1, W2 = '#a5642a', '#dc9c4c', '#f9dca0'
INK, MINT, HOT = '#211018', '#9ff5e2', '#fffbe8'
glz = lambda c0=P0, c1=P1, c2=P2: [(0, c0), (.5, c1), (1, c2)]


# ---------------------------------------------------------------- pieces
def whip(P, r, lobes=5, turns=2.2, amp=.11, c0='#e3a9bb', c1='#fffaf2', nrm=None, per=3):
    """Cream turned by a star nozzle along P."""
    P = np.asarray(P, float)
    n, k = len(P), lobes * per
    r = np.broadcast_to(np.asarray(r, float), n)
    T, S, N = frame_along(P, UP if nrm is None else nrm)
    a = np.arange(k) * 2 * pi / k
    w = .5 + .5 * cos(lobes * a)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= d[-1]
    R = []
    for i in range(n):
        b = a + 2 * pi * turns * d[i]
        q = r[i] * (1 - amp + 2 * amp * w)
        R.append(P[i] + np.outer(q * cos(b), S[i]) + np.outer(q * sin(b), N[i]))
    g = rings(R, True)
    g.col[:, :3] = mix(c0, c1, smoothstep(np.concatenate([np.tile(w, n), [1, 1]]), .0, .75))
    return g.use('bone')


def macaron(R, h, n=48, feet=26, shell=(P0, P1, P2), cream=(IV2, IV), foot=P3, hole=0.0, gold=True, rows=2):
    """Two smooth shells with ruffled feet and cream between them, round +Z, its foot at z = 0. -> [(part, material)]"""
    a = np.arange(n) * 2 * pi / n
    ruf = .5 + .5 * cos(feet * a) if n >= feet * 2 else 0 * a
    if n < feet * 3:
        ruf = np.arange(n) % 2 * 1.0
    pr = [(.55, 1.0, 0), (.76, .975, 0), (.90, .90, 0), (.975, .80, 0), (.995, .69, 0), (1.03, .635, 1), (1.035, .590, 1), (.99, .560, .5),
          (.99, .440, .5), (1.035, .410, 1), (1.03, .365, 1), (.995, .31, 0), (.975, .20, 0), (.90, .10, 0), (.76, .025, 0), (.55, 0, 0)]
    f = lambda r, z, q: np.stack([(R * r + q * .016 * R ** .5 * U ** .5 * (ruf - .5)) * cos(a), (R * r + q * .016 * R ** .5 * U ** .5 * (ruf - .5)) * sin(a), np.full(n, h * z)], 1)
    out = []
    for part in (pr[:8], pr[8:]):
        g = rings([f(*q) for q in part], hole < .01)
        t = np.concatenate([np.repeat([q[1] for q in part], n), [part[0][1], part[-1][1]] if hole < .01 else []])
        fo = np.concatenate([np.repeat([q[2] for q in part], n), [0, 0] if hole < .01 else []])
        g.col[:, :3] = ramp([(0, shell[0]), (.45, shell[1]), (1, shell[2])], np.clip(.25 + .75 * np.abs(t - .5) * 2 if part is pr[8:] else .2 + .9 * (t - .5) * 2, 0, 1) * (1 if part[0][1] > .5 else .75))
        g.tint(foot, smoothstep(fo, .3, 1) * .85)
        out.append(g.use('bone'))
    g = rings([np.stack([R * r * cos(a), R * r * sin(a), np.full(n, h * z)], 1) for r, z in ((.90, .57), (.965, .55), (.985, .50), (.965, .45), (.90, .43))])
    out.append(g.paint(cream[1]).tint(cream[0], lambda v, n_: smoothstep(np.abs(v[:, 2] / h - .5), .02, .06)).use('bone'))
    if gold:
        out.append(ring(R * 1.0, .016 * U if gold is True else gold, max(28, n * 2 // 3), 6).move(0, 0, h * .5).paint(GOLD).use('metal'))
    return out


# ---------------------------------------------------------------- the woman (nothing below the hips is ever seen)
m.hands(left=40, right=138, spread=.3)
m.shell(lambda c: lo(c.headless, 140.4 - c.z, c.z - 78), .006, INK, None, mat='skin', relax=1)
F = m.mask((K0, '#6a2443'), eye=MINT, slant=.50, lower=138.8, upper=162.5, side=1.18, holes=1.0, jaw=.36, keel=.055)
at = lambda x, y, z: m.HC + A(x, y, z) * U
F.scroll(5.0, 146.2, 1.35, 60, 1.25, 1, mirror=True, off=.060, r=.0075)          # gold tendrils on the cheeks
F.scroll(4.8, 157.2, 1.15, 200, 1.2, 1, mirror=True, off=.056, r=.0070)
F.draw([(0, 141.2), (.0, 143.5), (0, 146.0)], off=.058, r=.013)
F.draw([(4.6, 143.4), (2.6, 145.6), (.0, 146.4), (-2.6, 145.6), (-4.6, 143.4)], off=.058, r=.010)
F.draw([(.5, 154.0), (.9, 156.0), (2.6, 158.6)], mirror=True, off=.056, r=.009)
a_ = F.spot(0, 157.6)
m.jewel((a_[0] + a_[1] * .050 * U, a_[1], None), .058, MINT, GOLD, 0, 1.5, 'head')
# the back of the head and the tower of cream
g = ball((.46 * U, .50 * U, .50 * U), 30, 18).move(*at(0, .10, .06))
g.f = [f for f in g.f if np.mean(g.v[list(f)][:, 1]) > m.HC[1] - .16 * U]
m.add(g.paint(IV2).use('bone'), 'head')
t = np.linspace(0, 1, 160)
an = 2 * pi * 3.55 * t + pi * .5
rr = (.455 * (1 - t) ** .82 + .035)
zz = .28 + 1.62 * t ** .92
P = np.stack([m.HC[0] + rr * cos(an) * U, m.HC[1] + (.10 + .16 * t ** 1.5 - rr * sin(an) * 1.08) * U, m.HC[2] + zz * U], 1)
out = P - np.stack([0 * t + m.HC[0], P[:, 1] * 0 + m.HC[1] + .12 * U, P[:, 2]], 1)
m.add(whip(P, U * (.245 * (1 - t) ** .62 + .050) * np.minimum(1, .35 + 9 * t) * np.maximum(1 - np.maximum(t - .93, 0) / .07 * .9, .1), 5, 12, .105, nrm=out, per=3), 'head')
m.add(tube([at(0, .12, .25), at(0, .16, .9), at(0, .24, 1.6)], [.42 * U, .26 * U, .08 * U], 20, 4, sharp=180).paint(IV2).use('bone'), 'head')
for q_ in (1, -1):                                                       # two long turned locks beside the mask
    t2 = np.linspace(0, 1, 60)
    a2 = 2 * pi * 2.6 * t2 * q_
    r2 = .055 + .03 * sin(pi * t2)
    P = np.stack([m.HC[0] + q_ * (.47 + .10 * t2 ** .7) * U + r2 * cos(a2) * U, m.HC[1] + (.10 - .06 * t2) * U + r2 * sin(a2) * U, m.HC[2] + (.22 - 1.42 * t2) * U], 1)
    m.add(whip(P, U * .092 * np.minimum(1, .5 + 3 * t2) * np.maximum(1 - t2 ** 3 * .88, .1), 4, 5, .12, nrm=A(0, -1, 0)), 'head')
# the crown: a gold band, flames of gold and pearls
b_ = np.linspace(-1.75, 1.75, 42)
Pc = np.array([at(.485 * sin(x), .05 - .50 * cos(x), .335 + .05 * cos(x)) for x in b_])
m.add(cord(Pc, Pc - at(0, .05, .3), .034 * U, .7, False, None, GOLD, 8), 'head')
for i, x in enumerate(np.linspace(-1.45, 1.45, 9)):
    o = at(.500 * sin(x), .05 - .515 * cos(x), .34 + .05 * cos(x))
    d = unit(A(sin(x), -cos(x), 0))
    L = .24 + .30 * cos(x) ** 2 * (1 if i % 2 == 0 else .55)
    m.add(tone(petal(o, UP + d * .22, d, L * U, .16 * U, -14, bud(10, .8, .45, .40), .022 * U, -.22, 10, 10, .012), [(0, '#a8741c'), (.5, GOLD), (1, '#fff0b8')], '#8a5a14').use('metal'), 'head')
    m.add(ball(.050 * U if i % 2 == 0 else .038 * U, 14, 9).move(*(o + d * .045 * U + UP * .02 * U)).paint('#fff6f4').use('gem'), 'head')
o = at(0, -.475, .42)
m.jewel((o + A(0, -.05, .02) * U, unit(A(0, -1, .22)), None), .080, MINT, GOLD, 0, 1.35, bone='head')

# ---- high collar: wafer-thin gold-edged leaves behind the head, a dark gorget
m.gorget((K0, K2), 2, high=140.6, point=3.4)
for k, x in enumerate((-2.25, -1.75, -1.25, 1.25, 1.75, 2.25)):
    x_ = pi + (x - np.sign(x) * 1.25) * 1.0 + np.sign(x) * .22
    d = A(sin(x_), -cos(x_), 0)
    o = m.P['neck'] + A(0, .02, -.12) * U + d * .40 * U
    L = (1.05, .92, .74)[[2.25, 1.75, 1.25].index(abs(x)) * -1 + 2]
    m.add(tone(petal(o, UP + d * .62, d, L * U, .46 * U, -10, bud(13, .75, .5, .55), .024 * U, -.24, 14, 12, .012), [(0, P0), (.5, P1), (1, P2)], K1, GOLD, .10, P3, .04).use('bone'), 'chest')
# ---- the bodice: pink plate, a dark laced front, gold work
bust = lambda c: 130.5 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 94, bust(c), c.trunk + 1), .024, lambda c: ramp(glz(), (c.z - 94) / 34), GOLD, mat='bone', double=True, relax=10)
m.shell(lambda c: lo(3.0 + .17 * np.maximum(c.z - 100, 0) - c.ax, bust(c) - 2.6, c.z - 93, -c.y + 1), .050, lambda c: ramp([(0, K0), (.6, K1), (1, K2)], (c.z - 96) / 30), GOLD, mat='bone', relax=12)
for i in range(6):
    z = 119.5 - 4.2 * i
    w_ = 2.0 + .15 * max(z - 100, 0)
    for s_ in (1, -1):
        m.draw([(-w_ * s_, z), (0, z - 1.8), (w_ * s_, z - 3.6)], off=.062 + .006 * (s_ > 0), r=.0095, col=IV, mat='cloth', taper=False)
m.scroll(9.6, 117.5, 2.4, -60, 1.25, 1, mirror=True, off=.040, r=.0085)
m.scroll(8.2, 104.5, 1.8, 100, 1.2, 1, mirror=True, off=.040, r=.0080)
m.scroll(5.2, 118.0, 3.0, -60, 1.25, 1, mirror=True, back=True, off=.040, r=.0085)
p_, n_, w_ = m.spot(0, 124.0)
m.jewel((p_ + n_ * .060 * U, unit(n_ + A(0, 0, .15)), w_), .070, MINT, GOLD, 10, 1.25)
# ---- arms: long dark gloves, pink plates, macaron shoulders
m.shell(lambda c: lo((c.up - .30) * 29, (.80 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp(glz(), 1 - c.up), GOLD, mat='bone')
m.shell(lambda c: lo((c.up - .92 + .05 * cos(np.arctan2(c.x * c.q - 30, -c.y) * 2)) * 29, (1.04 - c.fo) * 24, c.arm), .024, lambda c: ramp([(0, K2), (.5, K1), (1, K0)], c.fo), GOLD, mat='skin')
m.shell(lambda c: lo((c.fo - .46) * 24, (.98 - c.fo) * 24, c.arm), .046, lambda c: ramp(glz(), 1 - c.fo), GOLD, mat='bone', double=True, lift=lambda c: .035 * smoothstep(c.fo, .75, .46))
for q_ in (1, -1):
    n = '.L' if q_ > 0 else '.R'
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .07, 0, -.04) * U
    e = unit(A(q_ * .62, -.05, .80))
    for g in macaron(.44 * U, .40 * U, 44, 22, (K0, K1, K2), foot=P2, gold=.022 * U):
        m.add(g.move(0, 0, -.02 * U).aim(c, e, FRONT), 'upper' + n)
    m.jewel((c + e * .385 * U, e, None), .105, '#fff0f0', GOLD, 8, bone='upper' + n)
    for k, (an_, L) in enumerate(((-46, .54), (46, .54), (0, .70))):       # wafer leaves under the shoulder
        d = unit(A(q_ * cos(math.radians(an_)), sin(math.radians(an_)), -.95))
        m.add(tone(petal(c + d * .22 * U, d, unit(A(q_, 0, .45)), L * U, .34 * U, 18, bud(12, .55, .5, .5), .024 * U, -.22, 12, 16, .010), [(0, P0), (.5, P1), (1, P2)], P0, GOLD, .12, P3, .05).use('bone'), 'upper' + n)

# ---------------------------------------------------------------- the dress: four macaron tiers
y0 = m.P['waist'][1]
ZW = m.torso(np.zeros(1), 99.0, np.zeros(1))[0][2]
HT = [.88, .98, 1.08, 1.16]                                              # heights in heads, from the waist down
kz = (ZW - .07 * U) / (sum(HT) * U - .20 * U * 3)
HT = [h * kz * U for h in HT]
RT = [.86 * U, 1.22 * U, 1.56 * U, 1.90 * U]
ZF, z = [], ZW
for h in HT:
    z -= h
    ZF.append(z)
    z += .20 * U
TIER = []
SH_ = ((P0, P1, P2), (P1, P2, P3), (P0, P1, P2), (P1, P2, P3))
for i, (h, R, z) in enumerate(zip(HT, RT, ZF)):
    b = m.bone(f'tier{i}', (0, y0, z), (0, y0, z + h), 'root')
    TIER.append(b)
    put = lambda g: m.add(g.move(0, y0, z), b)
    n = (52, 64, 76, 88)[i]
    for g in macaron(R, h, n, n // 2, SH_[i], gold=.020 * U):
        put(g)
    np_ = (10, 12, 14, 16)[i]                                            # pearls on the cream, swags of gold and a leaf at every knot
    for k in range(np_):
        aa = 2 * pi * (k + .5) / np_ - pi / 2
        put(ball(.052 * U, 12, 8).move(R * 1.005 * cos(aa), R * 1.005 * sin(aa), h * .5).paint('#fff6f4').use('gem'))
    ns = (6, 8, 8, 10)[i]
    sf = lambda x, q: (R * np.interp(q, [.60, .69, .80, .90, .975], [1.0, .997, .978, .905, .765]) + .018 * U)
    for k in range(ns):
        x = np.linspace(0, 1, 11)
        q = .885 - .185 * sin(pi * x) ** .85
        aa = 2 * pi * (k + x) / ns - pi / 2
        r_ = sf(x, q)
        P = np.stack([r_ * cos(aa), r_ * sin(aa), h * q], 1)
        put(cord(P, np.stack([cos(aa), sin(aa), 0 * aa + .4], 1), .0135 * U, 1, False, None, GOLD, 6))
    # armour over the shells: dark lacquer leaves that bend over the edge, the ones in front and behind the largest
    npl = (6, 8, 8, 10)[i]
    for k in range(npl):
        a0 = 2 * pi * k / npl - pi / 2
        big = k % (npl // 2) == 0
        d = A(cos(a0), sin(a0), 0)
        qs = np.linspace(0, 1, 20)
        zq = np.interp(qs, [0, .30, .55, 1], [.985, .90, .74, .16 if big else .46])      # down over the edge, close to the shell
        rq = np.interp(zq, [.10, .20, .33, .42, .58, .69, .80, .90, .975, 1.0], [.93, .985, 1.03, 1.035, 1.035, 1.0, .980, .907, .77, .66]) * R + .030 * U + .040 * U * np.exp(-((zq - .48) / .20) ** 2)
        for _ in range(3):
            rq[1:-1] = (rq[:-2] + 2 * rq[1:-1] + rq[2:]) / 4
        P = np.outer(rq, d) + np.outer(zq * h, UP)
        T_ = np.gradient(P, axis=0)
        N_ = np.cross(T_, np.cross(UP, d)); N_ = N_ * np.sign((N_ @ (d + UP * .3)))[:, None]
        wd = (.30 if big else .19) * min(R, 1.5 * U) * np.interp(qs, [0, .12, .5, .75, .92, 1], [.45, .72, 1, .86, .42, .04])
        g = sweep(P, N_, wd, .016 * U, -np.minimum(wd / R * 1.15, .6), 14, .012 * U)
        put(tone(g, [(0, K0), (.4, K1), (1, K2)], K0, GOLD, .12, P1, .035).use('bone'))
        jp = d * (float(np.interp(.76, zq[::-1], rq[::-1])) + .025 * U) + UP * h * .76
        rj = (.105 if big else .058) * U
        put(lathe([(0, -.4 * rj), (1.2 * rj, -.4 * rj), (1.32 * rj, 0), (1.05 * rj, .22 * rj), (0, .1 * rj)], 18, 2, 180).aim(jp, unit(d + UP * .35), UP).paint(GOLD).use('metal'))
        put(lathe([(rj, .05 * rj), (.92 * rj, .32 * rj), (.6 * rj, .58 * rj), (0, .68 * rj)], 16, 2, 180).aim(jp, unit(d + UP * .35), UP).paint(MINT if big else '#fff0ee').use('gem'))
m.belt(98.6, .10, .070, '#4a1626', tilt=0, thick=.034)
o = m.torso(np.zeros(1), 98.6, np.array([.13 * U]))[0]
m.jewel((o, FRONT, None), .100, MINT, GOLD, 12, bone='hips')
for i, aa in enumerate((-.75, .75, -1.5, 1.5, -2.25, 2.25, pi)):          # a peplum of dark leaves over the first tier
    o = m.torso(np.array([aa]), 98.6, np.array([.11 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    m.add(tone(petal(o, -UP * .75 + r_ * .85, unit(r_ + UP * .8), .74 * U, .50 * U, 38, bud(13, .6, .75, .5), .028 * U, -.22, 14, 10, .012), [(0, K0), (.5, K1), (1, K2)], K0, GOLD, .11, P1, .04).use('bone'), 'hips')

# ---------------------------------------------------------------- the war fan: nine wafer blades on their own bones
g_, ax, pn = m.grip[-1]
sd_ = np.cross(ax, pn)
B = lambda x, y, z: g_ + sd_ * x * U + pn * y * U + ax * z * U
NF, FL = 9, 1.95
m.add(tube([B(0, 0, -.30), B(0, 0, 0), B(0, 0, .24)], [.045 * U, .040 * U, .050 * U], 12, 4, sharp=180).paint(K1).use('bone'), 'hand.R')
PIV = B(0, 0, .26)
m.add(lathe([(0, -.20 * U), (.075 * U, -.20 * U), (.105 * U, -.16 * U), (.085 * U, 0), (.105 * U, .16 * U), (.075 * U, .20 * U), (0, .21 * U)], 22, 2, 180).aim(PIV, pn, ax).paint(GOLD).use('metal'), 'hand.R')
m.add(ball(.055 * U, 12, 8).move(*B(0, 0, -.33)).paint(GOLD).use('metal'), 'hand.R')
for i in range(NF):                                                      # all modelled along the grip; the bones spread them
    lay_ = (i - (NF - 1) / 2) * .040 * U
    o = PIV + pn * lay_
    m.bone(f'blade{i}', o, o + ax * .5 * U, 'hand.R')
    s0 = bud(12, .25, .16, .86)
    g = petal(o + ax * .02 * U, ax, pn, FL * U, .56 * U, 0, s0, .030 * U, 0, 12, 0)
    g.col[:, :3] = ramp([(0, W0), (.45, W1), (.70, W2), (.74, P1), (1, P2)], g.t)
    m.add(tone_ := g.use('bone'), f'blade{i}')
    e = .0095 * U
    t_, w_ = s0
    edge = np.vstack([[o + ax * (.02 + FL * a) * U + sd_ * (.28 * b - .004) * U for a, b in zip(t_, w_)], [o + ax * (.02 + FL * a) * U - sd_ * (.28 * b - .004) * U for a, b in zip(t_[::-1], w_[::-1])]])
    m.add(cord(edge, np.tile(pn, (len(edge), 1)), e, .8, False, None, GOLD, 5), f'blade{i}')
    m.add(cord(np.array([o + ax * z * U for z in (.02, .7, 1.35)]), np.tile(pn, (3, 1)), np.array([.020, .015, .008]) * U, .75, False, None, GOLD, 6), f'blade{i}')
    for z in (.66, .92, 1.18):                                      # wafer ribs
        w0 = float(np.interp(z / FL, t_, w_)) * .25
        for s_ in (1, -1):
            m.add(cord(np.array([o + (ax * (z - s_ * w0 * .55) - sd_ * w0) * U, o + ax * z * U, o + (ax * (z + s_ * w0 * .55) + sd_ * w0) * U]), np.tile(pn, (3, 1)), .0215 * U, .9, False, None, W2, 5, 'bone'), f'blade{i}')

# ---------------------------------------------------------------- the discs
ND = 4
DC = A(0, 2.2, 1.0)                                                      # modelled out of the way, brought home by halo()
for i in range(ND):
    c = DC + A(0, .8 * i, 0)
    m.bone(f'disc{i}', c, c + UP * .3, 'root')
    for g in macaron(.40 * U, .27 * U, 44, 22, SH_[i % 2] if i % 2 else (K0, K1, K2), foot=(P2, P3)[i % 2], gold=False):
        m.add(g.move(0, 0, -.135 * U).move(*c), f'disc{i}')
    k = 40                                                               # a rolled gold edge with round teeth
    aa = np.arange(k) * 2 * pi / k
    r_ = .44 + .045 * (.5 + .5 * cos(10 * aa))
    m.add(cord(c + np.stack([r_ * cos(aa), r_ * sin(aa), 0 * aa], 1) * U, np.tile(UP, (k, 1)), .032 * U, .6, True, None, GOLD, 6), f'disc{i}')
    for s_ in (1, -1):
        m.add(ball((.09 * U, .09 * U, .05 * U), 14, 8).move(*(c + UP * s_ * .135 * U)).paint(MINT).use('gem'), f'disc{i}')

# ---------------------------------------------------------------- posture
k_ = m.H / 2.5
S_ = lambda *p: A(*p) * k_


def arms(p, along, grip, palm, left=None, lalong=(.6, -.8, .2), lpalm=(0, -.2, -1), pole=(-.8, .5, -.7), lpole=(1, .4, -.5)):
    m.hold(p, -1, grip, along, palm, pole)
    if left is not None:
        m.hold(p, 1, left, lalong, lpalm, lpole)
    return p


def lady(turn=0, head=0, at=(0, 0), low=0.0, bend=0):
    p = m.stand(1, turn, .8, head, .5, at)
    h = p['hips']; h['loc'] = (h['loc'][0], h['loc'][1], h['loc'][2] - low * U)
    p['chest'] = tuple(A(*p['chest']) + A(bend, 0, 0))
    return p


READY = arms(lady(-8, 6), (.10, -.25, 1), S_(-.44, -.52, 1.50), (.25, -1, -.2), S_(.66, -.34, 1.20), (.5, -.85, .1))
READY['head'] = tuple(A(*READY['head']) + A(-5, 0, 0))
BR = arms(lady(-5, 11), (.16, -.28, 1), S_(-.45, -.53, 1.535), (.25, -1, -.2), S_(.67, -.36, 1.23), (.5, -.85, .1))
BR['head'] = tuple(A(*BR['head']) + A(-6, 0, 0)); BR['hips']['loc'] = (.11 * U, 0, -.015 * U)
OPEN, SHUT = 17.0, .8                                                    # degrees between two blades


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def fan(a, deg_):
    for i in range(NF):
        a._set(f'blade{i}', Quaternion(Vector(pn), math.radians((i - (NF - 1) / 2) * deg_)) @ a.st.get(f'blade{i}', Quaternion()).inverted())


HS = [(-1, 72), (-1, 34), (1, 34), (1, 72)]                              # the halo: side and angle from the top
HZ = m.P['chest'][2] + .62 * U


def home(i, a, sway=0.0, R=2.02):
    """Place and turn of disc i in the halo behind the shoulders."""
    q_, an_ = HS[i]
    x = math.radians(q_ * an_)
    C = a.at('chest', A(0, m.P['chest'][1] + .80 * U, HZ))
    return np.array(C) + A(sin(x) * R, .02, cos(x) * R * .92 + sway) * U


FACEQ = lambda sp=0.0, tilt=0.0: quat((90 + tilt, 0, 0)) @ quat((0, 0, sp))      # a disc that looks forward


def put(a, b, pos, W, sc=1):
    a.put(b, Vector(pos), W, sc if np.isscalar(sc) else tuple(sc))


# closed: the tiers climb, stand on each other and meet over her head
SK = [1.72, 1.62, 1.55, 1.45]                                            # how much taller each becomes
SR = [1.50, 1.18, 1.00, .90]                                             # and how wide
SZ, z = [0] * 4, .02
for i in (3, 2, 1, 0):
    SZ[i] = z
    z += HT[i] * SK[i] - .06 * U
TOP = z


def dress(a, f, w=0.0, spin=0.0, lag=1.5, twist=0.0):
    """The tiers follow the hips, the lower the later. w: 0 a dress, 1 a closed shell. twist: every other tier turns against its neighbours."""
    tab = m.track['tab']
    lc, rt = tab.get(('hips', 'loc')), tab.get(('hips', 'rot'))
    for i in range(4):
        g = max(f - lag * i, 0)
        g0, g1 = int(g), min(int(g) + 1, len(rt) - 1)
        L = lc[g0] * (1 - g % 1) + lc[g1] * (g % 1)
        R = rt[g0] * (1 - g % 1) + rt[g1] * (g % 1)
        k = 1 - .22 * i
        wi = min(1, max(0, w * 1.45 - .15 * (3 - i)))                     # from the bottom up
        wi = wi * wi * (3 - 2 * wi)
        dz = max(0, -L[2] - .03 * U)
        zf = ZF[i] * (1 - dz / ZW) + .012 * U * (3 - i)
        ov = 1 + .10 * sin(pi * wi) * (w < 1)
        pos = A(L[0] * k * (1 - wi), y0 + L[1] * k * (1 - wi), zf * (1 - wi) + SZ[i] * wi)
        W = quat((R[0] * .30 * k * (1 - wi), R[1] * .55 * k * (1 - wi), R[2] * (1 - .1 * i) + spin + twist * (1 if i % 2 else -1)))
        r_ = (1 + (SR[i] - 1) * wi) * ov
        put(a, f'tier{i}', pos, W, (r_, (1 - dz / ZW) * (1 - wi) + SK[i] * wi, r_))


def idle_live(a, f):
    s = 2 * pi * f / 90
    fan(a, OPEN + 1.2 * sin(s))
    dress(a, f, lag=0)
    for i in range(ND):
        put(a, f'disc{i}', home(i, a, .05 * sin(s + i * 1.3)), FACEQ(90 * f / 90 * (1 if i % 2 else -1) * 4 / 1 % 360, 0))


# the stance must hold the open fan, the halo and the dress as well: take them from the first frame of idle
_base = {k: v for k, v in READY.items()}
m.stance(READY)


def settle():
    a = Act(m, 2, {}, None)
    a.P = {b: [quat(k.get('rot', (0, 0, 0)) if isinstance(k, dict) else k), Vector((k.get('loc', (0, 0, 0)) if isinstance(k, dict) else (0, 0, 0))), (1, 1, 1)] for b, k in {}.items()}
    a.D = {}
    m.track = dict(tab={('hips', 'loc'): np.array([READY['hips']['loc']] * 3, float), ('hips', 'rot'): np.array([READY['hips']['rot']] * 3, float)})
    idle_live(a, 0)
    out = {}
    for b, (q, l, sc) in a.P.items():
        if b.startswith(('tier', 'disc', 'blade')):
            out[b] = dict(rot=deg(q), loc=tuple(l), scale=tuple(sc))
    return out


FIRST = settle()
PM = dict(READY); PM.update({b: dict(rot=k['rot'], loc=k['loc']) for b, k in FIRST.items()})
m.stance(PM)
m.pose0 = READY



# ---------------------------------------------------------------- effects: light
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


ATT, HIT = 78, 41
END = A(0, -6.2, 1.35)
GO, FLY = (22, 27, 31, 35), 6                                            # when each disc leaves, and how long it flies
TO = [END + A(*q) for q in ((-.55, 0, .30), (.55, 0, .05), (-.25, 0, -.45), (0, 0, .10))]
for i in range(ND):
    fxb(f'fx_tr{i}', A(0, 4, 1), A(0, -1, 0))
    for d in (A(1, 0, 0), A(0, 0, 1)):
        o = A(0, 4, 1)
        w = .34 if d[0] else .10
        m.add(Geo(np.array([o - A(0, .30, 0), o + d * w, o + A(0, 2.1, 0), o - d * w]), [(0, 1, 2, 3)], np.array([[1, 1, 1, .9], [*rgb(MINT), .75], [*rgb(MINT), 0], [*rgb(MINT), .75]]), mat='fx', sharp=180), f'fx_tr{i}')
    k = 1.0 if i < 3 else 1.9
    fxb(f'fx_st{i}', TO[i])
    m.add(star(1.0 * k, 6 if i == 3 else 4, .13, '#ffffff', MINT).aim(TO[i], (0, .8, .6), UP).move(0, .15, .12), f'fx_st{i}')
    fxb(f'fx_rg{i}', TO[i])
    m.add(disc_ring(.68 * k, .11 * k, 60, '#ffffff', '#ff9fc8', 1, 0).aim(TO[i], (0, 1, .5), UP), f'fx_rg{i}')
for k in range(2):                                                       # the sweep of the pirouette
    fxb(f'fx_sw{k}', A(0, 0, 1.38 + .22 * k))
    g = crescent(1.62 + .22 * k, -95, 60, .42, ('#ffffff', MINT, '#ff9fc8'), 44, .9).rot(0, 0, 180 * k).move(0, 0, 1.38 + .22 * k)
    m.add(g, f'fx_sw{k}')
FC = END
AXF = unit(A(0, .80, .60))
ux, uy = A(1, 0, 0), np.cross(AXF, A(1, 0, 0))
for j in range(2):                                                       # a flower of sugar light opens where the last one strikes
    n = fxb(f'fx_fl{j}', FC, AXF)
    np2 = (8, 8)[j]
    for i in range(np2):
        b = 2 * pi * (i + .5 * j) / np2
        d = ux * cos(b) + uy * sin(b)
        g = petal(FC + d * .08 + AXF * .05 * j, unit(d + AXF * (.30 + .55 * j)), AXF, (1.30, .86)[j], (.62, .46)[j], -18, bud(12, .35, .35, .60), .035, .22, 12, 26)
        g.col[:, :3] = ramp([(0, P0), (.45, (P1, P2)[j]), (1, '#ffffff')], g.t)
        m.add(g.use('gem'), n)
fxb('fx_pearls', FC)
for i, d in enumerate(fib(16)):
    d = unit(d * [1, .7, 1] + A(0, .15, .25))
    m.add(ball((.085, .06, .07)[i % 3], 12, 8).move(*(FC + d)).paint((MINT, '#fff6f4', P1)[i % 3]).use('gem'), 'fx_pearls')
fxb('fx_wave', A(0, -6.2, .04))
m.add(disc_ring(1.0, .15, 72, '#ffffff', MINT, .95, 0).move(0, -6.2, .04), 'fx_wave')
fxb('fx_ground', A(0, 0, .04))
m.add(disc_ring(1.0, .13, 72, '#ffffff', MINT, .95, 0).move(0, 0, .04), 'fx_ground')
# the lid that closes the shell
LR = 1.50 * .84 * RT[0]
fxb('fx_lid', A(0, y0, TOP))
a = np.arange(48) * 2 * pi / 48
g = rings([np.stack([LR * r_ * cos(a), LR * r_ * sin(a), np.full(48, z_)], 1) for r_, z_ in ((.80, -.05), (1.0, -.02), (1.04, .02), (1.03, .06), (1.0, .10), (.97, .20), (.88, .32), (.72, .42), (.48, .49), (.22, .52))])
g.col[:, :3] = ramp(glz(P0, P1, P2), np.repeat(np.linspace(0, 1, 10), 48))
m.add(g.move(0, y0, TOP).use('bone'), 'fx_lid')
for r_, z_, th in ((1.045, .035, .020), (.50, .49, .012)):
    m.add(ring(LR * r_, th, 48, 6).move(0, y0, TOP + z_).paint(GOLD).use('metal'), 'fx_lid')
for k in range(8):
    b = 2 * pi * k / 8
    d = A(sin(b), -cos(b), 0)
    m.add(tone(petal(A(0, y0, TOP + .53) + d * .06, d, UP, LR * .95, LR * .42, 58, bud(12, .6, .45, .5), .012, -.2, 12, 0, .008), [(0, K2), (.5, K1), (1, K0)], K0, GOLD, .11, P1, .04).use('bone'), 'fx_lid')
m.add(lathe([(0, 0), (.10, 0), (.12, .03), (.06, .07), (.05, .12), (.10, .18), (.12, .25), (.07, .32), (0, .345)], 24, 2, 180).move(0, y0, TOP + .52).paint(GOLD).use('metal'), 'fx_lid')
m.add(ball(.075, 14, 9).move(0, y0, TOP + .90).paint(MINT).use('gem'), 'fx_lid')

# ---------------------------------------------------------------- moves
m.play('idle', 90, {0: READY, 45: BR}, m.blink({}, 33, 72), idle_live, loop=True, step=3)

lerp = lambda a, b, t: np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
ss = lambda f, a, b: float(smoothstep(f, a, b))


def orbit(i, th, R, z):
    x = math.radians(90 * i + th)
    return A(R * sin(x), y0 - R * cos(x), z)


def turnq(t, th):
    """From facing forward in the halo (t = 0) to lying flat (t = 1)."""
    return FACEQ(th).slerp(quat((0, 0, th)), t)


COIL = arms(lady(26, -8, low=.10), (.55, -.35, .75), S_(.10, -.62, 1.42), (-.2, .9, .3), S_(.46, -.50, 1.30), (-.4, -.9, .1), (0, .3, -1), (-.9, -.1, -.7))
WIDE = arms(lady(0, 0, low=-.02, bend=-6), (-.85, -.40, .40), S_(-.74, -.20, 1.62), (.2, .2, -1), S_(.80, -.10, 1.70), (.9, -.2, .3), (0, .2, -1), (-.4, .6, -.7), (.4, .6, -.7))
AIM = arms(lady(-24, 14, (0, -.30), .12, 10), (.10, -1, .14), S_(-.16, -.98, 1.60), (.2, .1, -1), S_(.72, .16, 1.48), (.8, .2, .4), (0, 0, -1), (-.8, .2, -.6))
AIM2 = arms(lady(-26, 15, (0, -.34), .14, 11), (.10, -1, .20), S_(-.15, -1.00, 1.63), (.2, .1, -1), S_(.74, .18, 1.46), (.8, .2, .4), (0, 0, -1), (-.8, .2, -.6))
YAW = {0: 0, 9: -42, 13: -30, 36: 720, 38: 720, ATT: 720}
FAN_A = {0: OPEN, 7: SHUT, 12: SHUT, 16: OPEN * 1.08, 34: OPEN, 38: SHUT, 58: SHUT, 63: OPEN * 1.08, 67: OPEN, ATT: OPEN}


def attack_live(a, f):
    yaw = curve(f, YAW)
    fan(a, curve(f, FAN_A))
    dress(a, f, spin=.0)
    # the body turns as a whole; the lower tiers arrive a little later
    a._set('root', quat((0, 0, yaw)))
    for i in range(4):
        q = a.P[f'tier{i}'][0]
        a._set(f'tier{i}', quat((0, 0, curve(max(f - 1.0 * (i + 1), 0), YAW) - yaw)) @ q)
    for i in range(ND):
        t0, t1 = GO[i], GO[i] + FLY
        th = 9 * f + 20 * max(f - 12, 0)
        w = ss(f, 8, 16)
        def ring_(g):
            return orbit(i, curve(g, YAW) * .9 + 40, (1.0 + .42 * ss(g, 10, 22)) * 3.35 * U, 1.40)
        if f <= t0:
            put(a, f'disc{i}', lerp(home(i, a), ring_(f), w), turnq(w, th), 1 + .25 * w)
        elif f <= t1:
            t = (f - t0) / FLY
            p0 = ring_(t0)
            side = np.sign(p0[0] + 1e-6) * 1.0 * sin(pi * t)
            pos = lerp(p0, TO[i], t ** 1.25) + A(side, 0, .25 * sin(pi * t))
            put(a, f'disc{i}', pos, quat((0, 18 * sin(pi * t), th)), 1.3)
            nx = lerp(p0, TO[i], min(t + .08, 1) ** 1.25) + A(np.sign(p0[0] + 1e-6) * sin(pi * min(t + .08, 1)), 0, .25 * sin(pi * min(t + .08, 1)))
            d = nx - pos if t < 1 else TO[i] - p0
            put(a, f'fx_tr{i}', pos, A_dir(d), (1, max(min(t * 1.6, 1) * 1.15, .05), 1))
        elif f < 58 + 2 * i:
            put(a, f'disc{i}', TO[i], quat((0, 0, th)), max(.001, 1.3 * (1 - (f - t1) / 2)))
        else:
            g = f - 58 - 2 * i
            put(a, f'disc{i}', home(i, a), FACEQ(4 * f), min(1, ss(g, 0, 7) * 1.0 + .12 * sin(pi * min(g / 9, 1))) if g > 0 else .001)


def A_dir(d):
    """Turn a streak (which flies towards -Y) into the direction d."""
    return Vector((0, -1, 0)).rotation_difference(Vector(unit(d)))


K = m.blink({}, 60)
for i in range(ND):
    f = GO[i] + FLY
    show(K, f'fx_tr{i}', (GO[i] + 1, 1), (f, 1), (f + 1, 0))
    show(K, f'fx_st{i}', (f - 1, .3), (f + 1, 1.15), (f + 5, .7), (f + 7, 0))
    show(K, f'fx_rg{i}', (f, .3), (f + 5, 1.2), (f + 8, 1.5), (f + 10, 0))
for k in range(2):
    show(K, f'fx_sw{k}', (13 + 2 * k, .55), (18 + 2 * k, 1.0), (32, 1.06), (36, .9), (38, 0))
for j in range(2):
    show(K, f'fx_fl{j}', (HIT - 1 + j, (.35, .5, .35), (0, 0, 0), (0, 0, 0)), (HIT + 4 + j, (1.12, .8, 1.12)), (HIT + 9, (1, .9, 1)), (HIT + 15, (1.05, .7, 1.05)), (HIT + 21, (.06, .3, .06)))
show(K, 'fx_pearls', (HIT, .35, (0, 0, 0), (0, 0, 0)), (HIT + 5, 1.25, (0, 0, .1)), (HIT + 11, 1.65, (0, 0, -.05), (0, 20, 0)), (HIT + 18, 1.7, (0, 0, -.7), (0, 40, 0)), (HIT + 20, 0))
show(K, 'fx_wave', (HIT, .4), (HIT + 6, 1.6), (HIT + 12, 2.1), (HIT + 14, 0))
m.play('attack', ATT, {9: COIL, 16: WIDE, 33: WIDE, 39: AIM, 54: AIM2}, K, attack_live, hit=HIT)

DEF, GA, GB = 72, 17, 50
HIDE = arms(lady(0, 0, low=1.88, bend=3), (.04, -.06, 1), S_(-.07, -.36, .78), (.6, .8, 0), S_(.10, -.40, .72), (-.9, -.2, .3), (0, .9, .2), (-1, .1, -.6), (1, .1, -.6))
HIDE['neck'] = (3, 0, 0); HIDE['head'] = (9, 0, 0)
LIFT = arms(lady(-4, 0, low=-.05, bend=-5), (.05, -.10, 1), S_(-.30, -.52, 1.70), (.6, -.7, 0), S_(.40, -.50, 1.66), (-.3, -.3, 1), (0, -.9, 0))


def shell_live(W_, FAN_, YR, twist):
    """Defence and entrance: the tiers climb and part, the discs circle the closed shell."""
    def live(a, f):
        w = curve(f, W_)
        fan(a, curve(f, FAN_))
        dress(a, f, w, twist=curve(f, twist))
        c = curve(f, YR)                                                 # how far the discs are on their round
        for i in range(ND):
            th = 7 * f
            p1 = orbit(i, 6.5 * f + 45, 3.05 * U, .62 + .72 * (i % 2))
            put(a, f'disc{i}', lerp(home(i, a), p1, c) + A(0, 0, .35) * sin(pi * c), turnq(c, th * c + 4 * f * (1 - c)), 1 + .30 * c)
    return live


W_D = {0: 0, 4: 0, 15: 1, GB: 1, GB + 13: 0, DEF: 0}
K = m.blink({}, 60)
show(K, 'fx_lid', (9, .15, (0, 0, 1.5), (0, 0, 0)), (13, .9, (0, 0, .75), (0, 0, 60)), (17, 1.0, (0, 0, -.02), (0, 0, 120)), (20, 1.0, (0, 0, 0), (0, 0, 120)), (30, 1.0, (0, 0, 0), (0, 0, 120)), (33, 1.03, (0, 0, .07), (0, 0, 128)), (38, 1.0, (0, 0, 0), (0, 0, 120)),
     (GB, 1.0, (0, 0, 0), (0, 0, 120)), (GB + 5, .85, (0, 0, .8), (0, 0, 180)), (GB + 9, .10, (0, 0, 1.3), (0, 0, 220)))
show(K, 'fx_ground', (14, .6), (19, 1.20), (30, 1.10), (34, 1.38), (40, 1.15), (GB, 1.15), (GB + 6, 0))
m.play('defend', DEF, {5: LIFT, 13: HIDE, GB: HIDE, GB + 11: LIFT}, K,
       shell_live(W_D, {0: OPEN, 6: SHUT, GB + 8: SHUT, GB + 14: OPEN * 1.08, GB + 18: OPEN, DEF: OPEN}, {0: 0, 4: 0, 14: 1, GB + 3: 1, GB + 16: 0, DEF: 0}, {0: 0, 5: 0, 15: 90, 29: 90, 32: 101, 36: 85, 41: 90, GB: 90, GB + 13: 180, DEF: 180}), guard=(GA, GB))

# summon: the closed shell turns open tier by tier and becomes her dress; the fan snaps open, the discs rise into their halo
SUM = 64
PROUD = arms(lady(-6, 4, low=-.04, bend=-7), (.25, -.35, 1), S_(-.36, -.66, 1.66), (.3, -1, -.1), S_(.66, -.20, 1.36), (.7, -.7, .3), (0, -.4, -1))
PROUD['head'] = (-10, 0, 0)
E2 = ('eye.L', 'eye.R')
K = {0: {e: dict(scale=(1, .10, 1)) for e in E2}, 28: {e: dict(scale=(1, .10, 1)) for e in E2}, 36: {e: dict(scale=(1.08, 1.35, 1.08)) for e in E2}, 48: {e: dict(scale=1) for e in E2}}
show(K, 'fx_lid', (0, 1.0, (0, 0, 0), (0, 0, 0)), (8, 1.0, (0, 0, 0), (0, 0, 0)), (14, .95, (0, 0, .55), (0, 0, 80)), (20, .12, (0, 0, 1.25), (0, 0, 170)))
show(K, 'fx_ground', (8, .8), (16, 1.25), (30, 1.45), (38, 0))
m.play('summon', SUM, {0: HIDE, 12: HIDE, 33: LIFT, 43: PROUD, 50: PROUD, SUM: READY}, K,
       shell_live({0: 1, 9: 1, 33: 0, SUM: 0}, {0: SHUT, 38: SHUT, 42: OPEN * 1.12, 46: OPEN, SUM: OPEN}, {0: 1, 24: 1, 44: 0, SUM: 0}, {0: 0, 8: 0, 33: 180, SUM: 180}))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 22, 4), ('body', 155, 10), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='summon', frame=48, yaw=24, pitch=1, zoom=1.06, shift=(-.02, .005)), ao_tint='#7a2a4a', ao=0 if '--draft' in sys.argv else .5)
