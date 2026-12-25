"""Hoplyon, Shield of the Temple: a broad hoplite of the temple guard. The helmet is a lion's face of gold with a full mane of gold locks; the same
lion looks out of the sun on his round shield and from his right shoulder. A white cloak hangs from the left shoulder, the spear is short.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Human('hoplyon', 'Hoplyon, Shield of the Temple', H=1.84, build=dict(BUILD['big'], mix=1.05, wide=1.13, heads=7.6, arm=1.05, legs=1.03), deck='Myth', role='small', attribute='LIGHT', type='Warrior', level=4,
          atk=1700, defense=1700, accent='#ffe08a', range='melee', reach=3.4,
          lore='The temple gave him a shield and asked whether he wanted a spear as well. '
               'He looked at the door, which was exactly as wide as the shield, and said that it would not be needed.')
m.budget = 120000
U = m.U
A0, A1, A2, A3 = '#94651a', '#dfaa34', '#f8cf5c', '#fff0b8'               # gold, dark to light
B0, B1 = '#5b3813', '#a86d1f'                                             # bronze
W0_, W1_ = '#cfc2a8', '#fffaf0'                                           # white cloth and enamel
SUIT = '#443f4c'
EDGE = '#ffdd80'
MANE = ('#7a4a10', '#dfa02c', '#ffe08a')
EYE = '#fff0a0'
gold = lambda t: ramp([(0, A0), (.35, A1), (.75, A2), (1, A3)], np.clip(t, 0, 1))
gs = lambda q, s: np.exp(-(q / s) ** 2)


# ---------------------------------------------------------------- the lion: one face, used four times
def lip(ax):
    return -.585 - .20 * sin(pi / 2 * np.clip(ax / .40, 0, 1)) - .10 * np.maximum(ax - .40, 0)


def relief(x, z):
    """How far the face stands out at x, z (half width of the face = 1)."""
    ax = np.abs(x)
    base = .62 * np.sqrt(np.maximum(1 - (x / 1.18) ** 2 - (z / 1.38) ** 2, .02)) ** 1.1
    bridge = .24 * np.exp(-(ax / (.185 + .13 * smoothstep(z, .15, .75))) ** 4) * smoothstep(z, -.35, -.1) * (1 - .85 * smoothstep(z, .30, .95))
    muzz = .56 * np.exp(-(ax / .44) ** 4) * np.exp(-(np.abs(z + .38) / .40) ** 3.2) + .12 * np.exp(-(ax / .30) ** 4) * gs(z + .02, .24)
    pads = .13 * gs(ax - .225, .170) * gs(z + .50, .18)
    phil = -.055 * gs(x, .030) * smoothstep(z, -.72, -.60) * smoothstep(z, -.26, -.34)
    chin = .26 * np.exp(-(ax / .30) ** 3) * gs(z + .92, .20)
    u = np.clip((ax - .10) / .68, 0, 1)
    brow = .21 * gs(z - (.34 + .30 * u ** 1.2), .085 + .02 * u) * smoothstep(ax, .04, .20) * smoothstep(ax, .98, .70)
    eye = -.13 * gs(ax - .42, .19) * gs(z - .235 - .20 * (ax - .42), .095)
    cheek = .15 * gs(ax - .72, .17) * gs(z - .02 + .5 * (ax - .72), .16) + .05 * gs(ax - .66, .16) * gs(z + .42, .22)
    fore = .055 * gs(ax - .20, .13) * gs(z - .78, .20) - .03 * gs(x, .035) * smoothstep(z, .45, .60) * smoothstep(z, 1.1, .8)
    return base + bridge + muzz + pads + phil + chin + brow + eye + cheek + fore


def lion(n=61, tint_=True, roar=0.0, cols=(A0, A1, A2, A3), deep='#5a3208'):
    """The face in its own frame: x to its left, y up, z outwards; half width 1. roar opens the mouth. g.jaw: 0 skull .. 1 jaw."""
    s = np.linspace(-1, 1, n); s = .55 * s + .45 * s ** 3 * .6 + .45 * .4 * s                       # finer in the middle
    s /= s[-1]
    k = int(n * 1.12)
    t = np.linspace(-1, 1, k)
    S, T = np.meshgrid(s, t)
    x, z = S * np.sqrt(1 - T ** 2 / 2), T * np.sqrt(1 - S ** 2 / 2) * 1.10
    x = x * (1 - .24 * smoothstep(-z, .10, 1.1) + .02 * smoothstep(z, .1, .8))
    ax = np.abs(x)
    zl = lip(ax)
    d = relief(x, z)
    groove = np.exp(-((z - zl) / (.030 * max(1, (61 / n) ** 1.3))) ** 2) * smoothstep(ax, .60, .44)
    dn = smoothstep(zl - z, 0, .05)                                       # 1 below the lip
    if not roar:
        d = d - .11 * groove
        z2 = z
    else:                                                                # the gap opens where the mouth line runs
        gape = roar * np.sqrt(np.maximum(1 - (ax / .60) ** 2, 0)) ** .8 + roar * .35
        z2 = z - gape * smoothstep(zl - z, .0, .16)
        inn = smoothstep(zl - z, .0, .045) * smoothstep(zl - z, .16, .115) * smoothstep(ax, .60, .46)
        d = d - .75 * inn + .10 * dn * smoothstep(ax, .6, .3) * 0
    v = np.stack([x, z2, d], -1).reshape(-1, 3)
    i = np.arange(n * k).reshape(k, n)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    rim = np.concatenate([i[0], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]])
    b = v[rim] * [1.0, 1.0, 1] - [0, 0, .20]
    m_ = len(rim); j = np.arange(m_); j2 = (j + 1) % m_
    f = np.vstack([f, np.stack([rim[j2], rim[j], len(v) + j, len(v) + j2], 1)])
    g = Geo(np.vstack([v, b]), f, mat='metal', sharp=180)
    h = np.concatenate([d.ravel(), np.zeros(m_)])
    sm = (relief(x, z) - .62 * np.sqrt(np.maximum(1 - (x / 1.18) ** 2 - (z / 1.38) ** 2, .02)) ** 1.1)
    c = np.clip(.42 + .28 * T + 1.0 * (sm - .10), 0, 1)
    col = np.vstack([ramp([(0, cols[0]), (.35, cols[1]), (.75, cols[2]), (1, cols[3])], c.ravel()), np.tile(rgb(cols[0]), (m_, 1))])
    dark = np.concatenate([(groove * .85 + .75 * gs(ax - .42, .17) * gs(z - .215 - .20 * (ax - .42), .075) + .6 * gs(x, .022) * smoothstep(z, -.68, -.60) * smoothstep(z, -.30, -.36)).ravel(), np.zeros(m_)])
    if roar:
        dark = np.concatenate([np.maximum(inn.ravel(), dark[:len(v)] * (1 - dn.ravel())), np.zeros(m_)])
    g.col[:, :3] = col
    g.tint(deep, np.clip(dark, 0, 1))
    g.jaw = np.concatenate([(smoothstep(zl - z, .0, .16)).ravel(), np.zeros(m_)])
    g.jaw[len(v):] = g.jaw[rim]
    return g


def lions_nose(cols=('#5e3510', '#b27a2c')):
    """The nose pad and two short round fangs, in the frame of lion()."""
    o = np.array([(-.17, .10), (-.10, .135), (.10, .135), (.17, .10), (.165, .03), (.07, -.055), (0, -.085), (-.07, -.055), (-.165, .03)])
    g = plate(o * 1.32, .05, .055, 5, 4, 180)                                # XZ plane, front -Y
    P = g.v.copy()
    x, z, y = P[:, 0], P[:, 2] - .155, -P[:, 1]
    g.v = np.stack([x, z, relief(0 * x, 0 * z - .16) - .055 * (x / .20) ** 2 + y + .30 * (z + .155) * -.4], 1)
    return g.grad(cols[0], cols[1], 'y').use('metal')


def seat(g, o, n, up, s):
    """Put a part of the lion's frame at o, looking along n; s metres to the unit."""
    n = unit(n); up = unit(np.asarray(up, float) - n * np.dot(n, up)); x = np.cross(up, n)
    g.v = g.v * s @ np.array([x, up, n]) + np.asarray(o, float)
    return g


m.hands(left=140, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
m.suit(SUIT)

# ---------------------------------------------------------------- helmet: the lion's face, its ears and its mane
LS = .515 * U                                                              # half width of the face
LO, LN = m.HC + A(0, -.13, -.02) * U, unit(A(0, -1, .02))
LU = unit(UP - LN * LN[2]); LX = np.cross(LU, LN)
at_ = lambda x, y, z=None: LO + LX * x * LS + LU * y * LS + LN * (relief(np.asarray(x, float), np.asarray(y, float)) if z is None else z) * LS
skull_ = ball((.44 * U, .42 * U, .52 * U), 24, 14).move(*(m.HC + A(0, .16, 0) * U)).paint(MANE[0]).use('bone')
m.add(skull_, 'head')
m.add(seat(lion(51), LO, LN, LU, LS), 'head')
m.add(seat(lions_nose(), LO, LN, LU, LS), 'head')
for q_, n_ in ((1, '.L'), (-1, '.R')):                                      # the eyes: narrow, level, lit from inside
    ex, ey_, sl = .42, .205, .30
    c = at_(q_ * ex, ey_)
    m.bone('eye' + n_, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 26, endpoint=False)
    ox = cos(t) * .19; oz = np.where(sin(t) > 0, .62, 1.0) * sin(t) * .082 * (1 - .35 * cos(t))
    P0 = np.array([at_(a, b) for a, b in zip(q_ * (ex + ox), ey_ + oz + sl * ox)])
    c0 = P0.mean(0)
    for k, cc, l in ((1.0, '#3a1c06', .012), (.80, EYE, .034), (.40, '#ffffff', .052)):      # one shape, three layers: rim, light, white heart
        P = np.vstack([c0 + (P0 - c0) * k, c0 + LN * .02 * LS]) + LN * l * LS
        f = [(i, (i + 1) % 26, 26) for i in range(26)]
        f = f if q_ > 0 else [x_[::-1] for x_ in f]
        m.add(Geo(P, f, sharp=180).paint(cc).use('bone' if k == 1 else 'glow:' + (EYE if k > .5 else '#ffffff')), 'eye' + n_)
def inlay(pts, r_=.016, lift=.012, col=EDGE):
    """A gold line laid on the lion's face through (x, y)."""
    q = spline(np.array([(a, b, 0) for a, b in pts], float), 6)
    P = at_(q[:, 0], q[:, 1], relief(q[:, 0], q[:, 1])[:, None] + lift) if False else np.array([at_(a, b) for a, b, _ in q]) + LN * lift * LS
    k_ = np.linspace(0, 1, len(P))
    m.add(cord(P, np.tile(LN, (len(P), 1)), r_ * LS * np.minimum(1, .3 + 4 * np.minimum(k_, 1 - k_)), .8, False, None, col, 6), 'head')


for q_ in (1, -1):
    inlay([(q_ * .09, .30), (q_ * .40, .475), (q_ * .74, .70), (q_ * .92, .74)], .024)            # the rolled edge of the brow plate
    inlay([(q_ * .13, .36), (q_ * .16, .62), (q_ * .12, .95)], .013)
    inlay([(q_ * .24, .02), (q_ * .48, -.02), (q_ * .72, -.20), (q_ * .74, -.52), (q_ * .60, -.80)], .016)     # the cheek plate
    for k_ in range(3):                                                     # whiskers, as short engraved lines
        inlay([(q_ * (.30 + .02 * k_), -.36 - .085 * k_), (q_ * .43, -.33 - .10 * k_), (q_ * .56, -.33 - .125 * k_)], .010, .006, B0)
    c = at_(q_ * .80, -.46)
    m.add(lathe([(0, .05 * U), (.034 * U, .042 * U), (.05 * U, .012 * U), (.05 * U, -.02 * U)], 18, 2, 180).aim(c, unit(LN + LX * q_ * .9), UP).paint(A2).use('metal'), 'head')
    f_ = np.array([at_(q_ * .27, -.74) + LN * .005 * U, at_(q_ * .272, -.83) + LN * .035 * U, at_(q_ * .265, -.92) + LN * .030 * U])
    m.add(rod(f_, np.array([.034, .027, .010]) * U, 10, 4).paint('#fff6e0').use('bone'), 'head')
mp = at_(0, -.6)
for b in ('mouth', 'shout'):
    m.bone(b, mp, mp + A(0, 0, .08 * U), 'head')
for q_ in (1, -1):                                                          # round ears
    o = m.HC + A(q_ * .45, .02, .40) * U
    d = unit(A(q_ * .95, .15, .62)); nr = unit(A(q_ * .25, -1, .15))
    for L, W, off, cc in ((.25, .27, 0, [(0, A1), (1, A2)]), (.18, .165, .030, [(0, B0), (1, B1)])):
        m.add(tone(petal(o + nr * off * U + d * off * 1.1 * U, d, nr, L * U, W * U, -6, bud(12, 0, .72, .45), .05 * U, .34, 18, 0), cc, None, EDGE if off == 0 else None, .15).use('metal'), 'head')

# the mane: rows of locks from the rim of the face, back over the skull and down on neck and shoulders
back = m.HC + A(0, .50, -.05) * U
MB = m.chain('mane', [back, back + A(0, .14, -.45) * U, back + A(0, .20, -.95) * U, back + A(0, .24, -1.45) * U], 'chest')          # the long locks lie on his back, the head turns above them
m.soft.append(dict(bones=MB, w=.5, gain=.4, amp=1.6, most=16))
rnd = np.random.default_rng(4)
HB = m.HC + A(0, .10, -.02) * U
rows_ = ((21, -.30, .56, .26, .80, 0.0), (19, .06, .70, .26, .92, .5), (17, .26, .78, .27, 1.0, 0.0), (15, .48, .80, .27, 1.0, .5), (10, .74, .74, .30, 1.0, 0.0))
for j, (n, back_, L0, Wd, fly, ph) in enumerate(rows_):
    for i in range(n):
        a = 2 * pi * (i + ph) / n                                           # 0 = top, round the face
        ca, sa = cos(a), sin(a)
        if ca < -.80 and j < 1:
            continue
        r = 1 - (.80 if ca > -.2 else .45) * smoothstep(back_, .30, .95) + (.10 if j == 0 else 0)
        o = HB + A(sa * .44 * r, -.18 + back_ * .78, ca * .50 * r - .02) * U
        out = unit(A(sa, .34 + 1.3 * max(back_, 0) + .75 * max(ca, 0) * (j > 0), ca + .18))
        down = smoothstep(ca, .55, -.75)
        L = L0 * U * (1 + .75 * down + .34 * (1 - down) * (j > 0)) * rnd.uniform(.94, 1.07)
        q = np.linspace(0, 1, 12)
        fall = A(sa * .10, .30 + .30 * back_ + .55 * (1 - down), -1.15 - .35 * back_)
        P = o + np.outer(q * L * (fly - .32 * q * down), out) + np.outer(q ** 1.9 * L * (.34 + .70 * down), fall)
        sd = np.cross(out, A(0, 1, .3)); P += np.outer(sin(q * pi * 1.3 + i) * .030 * U * q, unit(sd))
        P[:, 1] = np.maximum(P[:, 1], -.50 * U + 0 * q)
        nrm = P - (HB + A(0, .05, -.25) * U)
        g = lock(P, nrm, Wd * U, .080 * U, MANE, 4, seed=j * 40 + i, sheen=.30, taper=.30, root=.75, cup=-.20)
        if down > .35 and j >= 1:
            m.add(g, bones=['head', *MB] if ca < -.1 and abs(sa) < .75 else ['head', 'neck'], power=4)
        else:
            m.add(g, 'head')

m.gorget((A0, A2), 2, EDGE, high=140.2, point=2.4, wide=1.22, mat='metal')

# ---------------------------------------------------------------- cuirass: two calm shells
blob = lambda c, x, z, sx, sz: np.exp(-((c.ax - x) / sx) ** 2 - ((c.z - z) / sz) ** 2)
muscle = lambda c: np.where(c.y < 1, .060 * blob(c, 7.4, 121.0, 6.4, 5.0), .035 * blob(c, 7.5, 121, 5.5, 8.0))
breast = lambda c: c.z - 110.5 + .10 * np.maximum(10 - c.ax, 0) ** 1.25 * (c.y < 0) + .10 * np.maximum(10 - c.ax, 0) ** 1.2 * (c.y > 0)
m.shell(lambda c: lo(135.5 - c.z - .10 * np.maximum(c.ax - 9, 0) ** 1.3, breast(c), c.trunk + 1.2), .062, lambda c: gold(.22 + .55 * (c.z - 106) / 25 + 3.5 * muscle(c)), EDGE, mat='metal', lift=muscle, relax=40, trim_r=.016)
m.shell(lambda c: lo(114.0 - c.z, c.z - 97.5, c.trunk + 1.2), .036, lambda c: ramp([(0, W0_), (1, W1_)], .35 + .65 * (c.y < 2) * np.exp(-(c.ax / 9) ** 2)), None, mat='bone', relax=10)
for z in (109.0, 104.6, 100.4):
    m.seam(lambda c, z=z: c.z - z + .10 * np.maximum(9 - c.ax, 0) ** 1.1 * (c.y < 0), lambda c: c.trunk + 1, .046, EDGE, .010)
m.scroll(7.4, 121.5, 2.6, -40, 1.2, 1, mirror=True, off=.104, r=.0095, col=EDGE, back=True)
p, nn, w = m.spot(0, 122.6)
for i in range(12):                                                         # a small sun on the breast
    a_ = 2 * pi * i / 12
    x_ = unit(np.cross(UP, nn)); u_ = np.cross(nn, x_)
    d = x_ * cos(a_) + u_ * sin(a_)
    g = tone(petal(p + nn * .080 * U + d * .08 * U, d, nn, (.15 if i % 2 else .105) * U, .055 * U, 0, bud(8, .8, .7, .3), .020 * U, 0, 10), [(0, A1), (1, A3)]).use('metal')
    m._put(g, np.tile(w, (len(g.v), 1)))
m.jewel((p + nn * .080 * U, nn, w), .070, '#ff9412', EDGE)

# ---------------------------------------------------------------- arms: white sleeve, a long gold bracer; the lion on the right shoulder
m.shell(lambda c: lo((c.up - .02) * 29, (.70 - c.up) * 29, c.arm + 1.5), .036, lambda c: ramp([(0, W1_), (1, W0_)], c.up), EDGE, mat='cloth', lift=lambda c: .035 * cos(np.arctan2(c.y, c.x * c.q - 20) * 9) * smoothstep(c.up, .3, .6))
m.shell(lambda c: lo((c.fo - .10) * 24, (1.00 - c.fo) * 24, c.arm), .042, lambda c: gold(.85 - .55 * c.fo), EDGE, mat='metal', double=True, lift=lambda c: .035 * smoothstep(c.fo, .45, .12), trim_r=.015)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    m.pauldron(q_, .56 if q_ < 0 else .50, (A0, A2), 2 if q_ < 0 else 3, EDGE, None, 'metal', .84)
sc_ = m.P['shoulder'] * [-1, 1, 1]
sn = unit(A(-.92, -.42, .42))
m.add(seat(lion(27), sc_ + sn * .32 * U + UP * .07 * U, sn, UP, .30 * U), 'upper.R')
m.add(seat(lions_nose(), sc_ + sn * .32 * U + UP * .07 * U, sn, UP, .30 * U), 'upper.R')
for i in range(13):                                                         # its mane: a ring of flat golden flames
    a_ = 2 * pi * i / 13
    x_ = np.cross(unit(UP - sn * sn[2]), sn); u_ = np.cross(sn, x_)
    d = x_ * sin(a_) + u_ * cos(a_)
    m.add(tone(petal(sc_ + sn * .33 * U + UP * .07 * U + d * .22 * U, d - sn * .55, sn, .30 * U, .19 * U, 16, bud(7, .75, .8, .3), .045 * U, -.2, 10, 20), [(0, A0), (.6, A1), (1, A2)], None, EDGE, .13).use('metal'), 'upper.R').keep = True

# ---------------------------------------------------------------- legs
m.shoes(A1, '#4a3018', shaft=None, toe=A3, trim=EDGE)
m.shell(lambda c: lo((c.sh + .06) * 37 + 5.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.97 - c.sh) * 37, c.leg), .056, lambda c: gold(.95 - .70 * c.sh), EDGE, mat='metal', double=True, trim_r=.015, relax=8)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.05]), np.array([0.]), np.array([.060 * U]))[0]
    m.add(lathe([(0, .085 * U), (.10 * U, .070 * U), (.165 * U, .030 * U), (.185 * U, 0), (.16 * U, -.05 * U)], 32, 3, 180).scale(1, 1.12, 1).aim(o, FRONT, UP).grad(A1, A3, 'z').use('metal'), 'shin' + n_)
    m.add(ring(.178 * U, .015 * U, 36, 8, sharp=180).scale(1, 1.12, 1).aim(o + FRONT * .004 * U, FRONT, UP).paint(EDGE).use('metal'), 'shin' + n_)

# ---------------------------------------------------------------- tunic, eight broad strips, belt
m.skirt(100.5, 1.78, .70, pleats=16, col=(W0_, W1_), inside='#b9925c', trim=EDGE, off=.055, deep=.045, nb=12)
n = 12
for i in range(n):
    aa = 2 * pi * i / n; aa = aa if aa <= pi else aa - 2 * pi
    o = m.torso(np.array([aa]), 100.0, np.array([.135 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    g = petal(o, -UP + r_ * .40, r_, (1.12 if i % 2 == 0 else .96) * U, .40 * U, 2, bud(8, .12, .92, .30), .040 * U, -.14, 12, 0)
    m.add(tone(g, [(0, A0), (.5, A1), (1, A2)], None, EDGE, .13).use('metal'), f'sk{i}')
m.belt(101.8, .13, .115, '#7a4d24', EDGE, thick=.034)
f_ = m.torso(np.zeros(1), 101.4, np.array([.165 * U]))[0]
m.add(lathe([(0, .05 * U), (.13 * U, .045 * U), (.19 * U, .01 * U), (.18 * U, -.03 * U)], 32, 3, 180).aim(f_, FRONT, UP).paint(A1).use('metal'), 'hips')
m.add(ring(.185 * U, .018 * U, 36, 8, sharp=180).aim(f_, FRONT, UP).paint(EDGE).use('metal'), 'hips')
m.jewel((f_ + FRONT * .045 * U, FRONT, None), .078, '#ff9412', EDGE, bone='hips')


# ---------------------------------------------------------------- the cloak: from the left shoulder across the back, open over the right arm
def cloak(length=4.55, folds=6, bones=4):
    q, u = np.linspace(0, 1, 28), np.linspace(-1, 1, 69)
    th = .020 * U
    z1 = m.M(A(0, 0, 1.335))[2]
    yb = m.torso(pi, 126)[1] + .26 * U

    def pt(uu, qq, o):
        uu, qq = np.broadcast_arrays(np.asarray(uu, float), np.asarray(qq, float))
        x0 = .12 + .98 * uu                                                # the top edge runs from his left shoulder down to the right ribs
        x1 = .10 + 1.60 * uu
        k = qq ** .75
        x = (x0 + (x1 - x0) * k) * U
        dz = 1.05 * smoothstep(-uu, -.45, 1.0) * U                           # lower on the right
        L = length * (1 - .06 * np.abs(uu) ** 2) * U
        z = z1 - dz * (1 - qq) - qq * L + .10 * U * smoothstep(uu, .2, .9) * (1 - qq)
        side = smoothstep(uu, .55, 1.0)
        y = yb + (.26 * qq ** .5 + .56 * qq ** 1.4) * U - .52 * U * side * (1 - .4 * qq) - .30 * U * smoothstep(-uu, .6, 1.0) * (1 - .6 * qq)
        ph = np.maximum(uu * .5 + .5, 0) ** (1 + .25 * (1 - qq)) * folds * 2 * pi
        am = .080 * U * (.25 + .75 * qq ** .6)
        return np.stack([x + .03 * U * sin(ph) * qq, y + am * cos(ph) + o, z], -1)
    rows = [np.vstack([pt(u, a, th), pt(1.008, a, 0)[None], pt(u, a, -th)[::-1], pt(-1.008, a, 0)[None]]) for a in q]
    g = _stitch(rows, True, 180)
    k, n = len(rows[0]), len(u)
    uu = np.concatenate([np.tile(np.concatenate([u, [1], u[::-1], [-1]]), len(q)), [0, 0]])
    qq = np.concatenate([np.repeat(q, k), [0, 1]])
    out = np.concatenate([np.tile(np.concatenate([np.ones(n + 1, bool), np.zeros(k - n - 1, bool)]), len(q)), [True, True]])
    ph = np.maximum(uu * .5 + .5, 0) ** (1 + .25 * (1 - qq)) * folds * 2 * pi
    g.col[:, :3] = ramp([(0, W0_), (.55, '#f3ead6'), (1, W1_)], np.clip(.5 + .5 * cos(ph), 0, 1) * .75 + .25 * (1 - qq))
    g.col[~out, :3] = ramp([(0, A0), (1, A1)], np.clip(.4 + .4 * cos(ph[~out]), 0, 1))
    ch = {}
    for nm, x in (('capeL', .75), ('capeM', 0), ('capeR', -.75)):
        ch[nm] = m.chain(nm, [pt(x, v, 0) for v in np.linspace(.04, 1, bones + 1)], 'chest')
        m.soft.append(dict(bones=ch[nm], w=.36, gain=.9, amp=1.8, phase=x, most=42))

    def weights(uu, qq):
        f = np.clip((qq - .04) / .96, 0, 1) * bones
        Lw = {'capeL': np.clip(uu / .75, 0, 1), 'capeR': np.clip(-uu / .75, 0, 1)}
        Lw['capeM'] = 1 - Lw['capeL'] - Lw['capeR']
        w = {'chest': 1 - smoothstep(f, 0, .5)}
        for nm, C in ch.items():
            for i, b in enumerate(C):
                a = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)
                e = smoothstep(f, i + .5, i + 1.5) if i < bones - 1 else 0
                w[b] = a * (1 - e) * Lw[nm]
        t_ = sum(w.values())
        return {b: v / t_ for b, v in w.items()}
    g.w = ('map', weights(uu, qq), 0)
    m.add(g.use('cloth'))
    for P, uu, qq, r in ((pt(u, 1.0, 0), u, np.ones(69), .017), (pt(1.0, q, 0), np.ones(28), q, .015), (pt(-1.0, q, 0), -np.ones(28), q, .015), (pt(u, 0.0, 0), u, np.zeros(69), .020), (pt(u, .895, th * 1.1), u, np.full(69, .895), .013), (pt(u, .86, th * 1.1), u, np.full(69, .86), .007)):
        c = cord(P, np.tile(A(0, 1, .1), (len(P), 1)), r * U, 1, False, None, EDGE)
        c.w = ('map', weights(np.concatenate([np.repeat(uu, 6), uu[:1], uu[-1:]]), np.concatenate([np.repeat(qq, 6), qq[:1], qq[-1:]])), 0)
        m.add(c)
    return pt


cloak()
# the gathered cloth over the left shoulder, held by a round brooch on the chest
p0, n0, w0 = m.spot(8.5, 124.5)
sL = m.P['shoulder']
path = np.array([p0 + n0 * .17 * U, p0 + n0 * .23 * U + A(.16, 0, .26) * U, sL + A(-.07, -.20, .42) * U, sL + A(-.04, .12, .45) * U, sL + A(-.16, .44, .28) * U, sL + A(-.36, .62, -.02) * U, sL + A(-.44, .66, -.45) * U])
P = spline(path, 6)
T, S, N = frame_along(P, np.array([unit(q - (sL + A(-.10, .10, -.10) * U)) for q in P]))
q = np.linspace(0, 1, len(P))
wd = np.interp(q, (0, .15, .45, .75, 1), (.07, .20, .40, .50, .54)) * U
x = np.linspace(-1, 1, 33)
sheet = lambda o: [P + S * (a * wd)[:, None] + N * ((.10 * (1 - a * a) - .05 + .036 * cos(a * 3.5 * pi) * np.interp(q, (0, .2, .8, 1), (.7, 1, .8, .5)) + o) * U)[:, None] for a in x]
rows = np.array(sheet(.018) + sheet(-.018)[::-1]).transpose(1, 0, 2)
g = _stitch(list(rows), True, 180)
fold = np.concatenate([np.tile(np.concatenate([cos(x * 3.5 * pi), cos(x[::-1] * 3.5 * pi)]), len(P)), [0, 0]])
g.col[:, :3] = ramp([(0, W0_), (1, W1_)], .55 + .45 * fold)
m.add(g.use('cloth'), 'chest')
for a in (0, -1):
    m.add(cord(sheet(0)[a], N, .015 * U, 1, False, None, EDGE), 'chest')
m.jewel((p0 + n0 * .27 * U + A(.02, 0, .04) * U, unit(n0 + A(0, -.3, .1)), w0), .150, '#ff9412', EDGE, rays=12)

# ---------------------------------------------------------------- the spear: short, heavy, a broad round-shouldered blade
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
Bs = lambda *q: np.array([B(*x) for x in q])
BUTT, TIP = .72 / U, 1.18 / U
m.bone('spear', B(0, 0, .1), B(0, 0, 2.5), 'hand.R')
S_ = lambda g: m.add(g, 'spear')
SD = lambda prof, sg=24: lathe([(r * U, z * U) for r, z in prof], sg - 8, 1 if len(prof) < 6 else 2, 180).aim(g_, ax, side)
S_(rod(Bs((0, 0, -BUTT + .3), (0, 0, TIP - 1.45)), .052 * U, 16, 2).paint('#6b3f1c').use('skin'))
h = np.linspace(0, 1, 80)
S_(cord(g_ + np.outer(.056 * U * cos(h * 50), side) + np.outer(.056 * U * sin(h * 50), pn) + np.outer((-.50 + 1.0 * h) * U, ax), np.outer(cos(h * 50), side) + np.outer(sin(h * 50), pn), .016 * U, .8, False, None, W1_, 6, 'cloth'))
for z in (-1.35, -.60, .60, 1.9):
    S_(SD([(.050, z - .10), (.080, z - .07), (.090, z), (.080, z + .07), (.050, z + .10)]).paint(A2).use('metal'))
S_(SD([(0, -BUTT), (.040, -BUTT + .05), (.085, -BUTT + .22), (.095, -BUTT + .36), (.062, -BUTT + .52), (.055, -BUTT + .60)]).paint(A1).use('metal'))
z0 = TIP - 1.50
S_(SD([(.055, z0 - .25), (.095, z0 - .20), (.120, z0 - .06), (.095, z0 + .06), (.075, z0 + .22), (.03, z0 + .4)]).grad(A1, A3, tuple(ax)).use('metal'))
z = np.linspace(0, 1, 30)
bw = np.interp(z, (0, .08, .24, .55, .82, .94, .985, 1), (.09, .20, .285, .215, .110, .055, .026, .010))
bl = sweep(np.array([B(0, 0, z0 + .04 + 1.46 * q) for q in z]), pn, U * bw, U * np.maximum(.062 * (1 - z ** 3), .008), 0, 20, .020 * U * (1 - z), True, .85)
tone(bl, [(0, A1), (.30, A2), (.7, '#fff2c8'), (1, '#ffffff')], None, EDGE, .12)
S_(bl.use('metal'))
for s_ in (1, -1):
    t_ = np.linspace(0, 1, 16)
    hl = sweep(np.array([B(0, s_ * .066 * (1 - q ** 3 * .4), z0 + .26 + .80 * q) for q in t_]), pn * s_, U * .050 * sin(np.linspace(.15, pi - .02, 16)) ** .7, .014 * U, 0, 12)
    S_(tone(hl, [(0, '#ffc648'), (1, '#fffbe0')]).use('glow:#ffe08a'))

# ---------------------------------------------------------------- the shield: a sun with the lion's face, its rays are the mane
fw, fe = m.P['wrist'], m.P['elbow']
fd = unit(fw - fe)
SN = unit(np.cross(fd, A(0, 1, 0))); SN = SN if SN[0] > 0 else -SN
SC = fe + (fw - fe) * .62 + SN * .34 * U
up_ = -fd
sd = np.cross(up_, SN)
m.bone('shield', SC, SC + SN * .3 * U, 'fore.L')
H_ = lambda g: m.add(g, 'shield')
RS = 1.52
face_ = lambda r: .34 * (1 - (np.asarray(r) / RS) ** 2)
on_ = lambda r, t, h=0.0: SC + (sd * cos(t) + up_ * sin(t)) * r * U + SN * (float(face_(r)) + h) * U
rs = np.linspace(0, RS, 11)
disc = lathe([(r * U, float(face_(r)) * U) for r in rs[:-1]] + [(RS * U, 0), (RS * .985 * U, -.05 * U)] + [(r * U, float(face_(r) - .06) * U) for r in rs[-2::-3]], 64, 1, 180)
rad = np.hypot(disc.v[:, 0], disc.v[:, 1]) / U
disc.col[:, :3] = ramp([(0, A0), (.52, B1), (.565, '#e9dcc0'), (.80, W1_), (.835, W1_), (.85, A1), (1, A2)], rad / RS)
disc.tint('#7a4d24', (disc.normals()[:, 2] < -.2) * 1.0)
H_(disc.aim(SC, SN, up_).use('metal')).keep = True
a_ = np.linspace(0, 2 * pi, 60, endpoint=False)
for r, w_, c in ((RS * 1.0, .070, A2), (RS * .845, .024, EDGE)):
    H_(cord(np.array([on_(r, t, .012) for t in a_]), np.tile(SN, (60, 1)), w_ * U, .9, True, None, c, 6)).keep = True
n = 16
for i in range(n):                                                          # rays that curl like locks, long and short
    t = 2 * pi * i / n
    big = i % 2 == 0
    r0, r1 = RS * .34, RS * (.80 if big else .68)
    q = np.linspace(0, 1, 14)
    P = np.array([on_(r0 + (r1 - r0) * k, t + .16 * sin(k * pi * 1.1) - .10 * k, .030 + .05 * sin(pi * k)) for k in q])
    g = sweep(P, SN, U * (.180 if big else .140) * np.interp(q, (0, .30, .70, .92, 1), (.95, 1, .60, .22, .06)), .048 * U, 0, 10, .020 * U)
    H_(tone(g, [(0, A0), (.5, A1), (1, A2)] if big else [(0, A1), (1, A3)], None, EDGE, .13).use('metal'))
for i in range(12):                                                         # studs
    H_(ball((.045 * U, .045 * U, .030 * U), 12, 8).aim(on_(RS * .925, 2 * pi * (i + .5) / 12, .012), SN, up_).paint(A3).use('metal'))
H_(seat(lion(35), SC + SN * .30 * U, SN, up_, .56 * U))
H_(seat(lions_nose(), SC + SN * .30 * U, SN, up_, .56 * U))
for q_ in (1, -1):
    c = SC + SN * .30 * U + (sd * q_ * .42 + up_ * .205 + SN * float(relief(np.array(.42), np.array(.205)))) * .56 * U
    t = np.linspace(0, 2 * pi, 20, endpoint=False)
    x, y = cos(t) * .17, sin(t) * .068 + .30 * cos(t) * .17
    P = c + (np.outer(x * q_, sd) + np.outer(y, up_) + np.outer(np.full(20, .05), SN)) * .56 * U
    H_(Geo(np.vstack([P, c + SN * .035 * U]), [(i, (i + 1) % 20, 20)[::q_] for i in range(20)], sharp=180).paint('#ffe9a0').use('glow:#ffe08a'))
W0 = Matrix([list(SN), list(up_), list(np.cross(SN, up_))]).transposed()


def facing(n, u=UP):
    """True rotation that lets the shield look along n, its top towards u."""
    n = unit(n); u = unit(np.asarray(u, float) - n * np.dot(n, u))
    return (Matrix([list(n), list(u), list(np.cross(n, u))]).transposed() @ W0.transposed()).to_quaternion()


# ---------------------------------------------------------------- posture and moves
def arms(p, spear, along, palm=(1, -.3, 0), shield=None, look=(0, -1, 0), pole=(-.8, .5, -.7), lpole=(.9, .4, -.7), top=UP):
    """The spear hand at `spear`, the blade along `along`; the left wrist at `shield`, its lion looking to `look`."""
    m.hold(p, -1, spear, along, palm, pole)
    m.place(p, 'arm.L', shield, lpole)
    m._turn(p, 'shield', facing(look, top))
    n = unit(look); D_ = m._D(p, 'shield'); c = np.array(D_ @ Vector(SC))
    over = max((np.array(m._D(p, b) @ Vector(x)) - c) @ n + k * U for b, x, k in (('hand.L', m.grip[1][0], .27), ('fore.L', m.P['wrist'], .22), ('fore.L', m.P['elbow'], .24)))
    if over > 0:
        p['shield']['loc'] = tuple(m._D(p, 'fore.L').to_3x3().inverted() @ Vector(n * over))
    return p


READY = arms(m.stand(1, 8, 1.25, -10), A(-.56, -.30, 1.10), (-.10, -.06, 1), (1, -.35, 0), A(.50, -.26, .84), (.86, -.50, .06), lpole=(1, .5, -.2))
m.stance(READY)
BREATH = arms(m.stand(1, 9, 1.25, -2), A(-.56, -.30, 1.108), (-.10, -.06, 1), (1, -.35, 0), A(.505, -.265, .855), (.86, -.50, .06), lpole=(1, .5, -.2))
BREATH['hips']['loc'] = (.11 * U, 0, -.014 * U); BREATH['chest'] = (-1.6, 5, 6); BREATH['head'] = (-5, -2, 3)


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4, parent='root'):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, parent)


L0, L1, L2, L3 = '#a04c0c', '#f0a32c', '#ffd878', '#fff6d0'                 # light, dark to bright
RAY = (np.array([0, .10, .40, .75, .93, 1.0]), np.array([.70, 1, .80, .42, .18, .06]))
O, END = A(-.05, -1.75, 1.26), A(-.05, -2.95, 1.22)
AX = unit(END - O)
LOOK = unit(A(0, .30, 1))
fxb('fx_ray', O, AX, 1.0)                                                   # the thrust goes on as a blade of light
t = np.linspace(0, 1, 18)
k = np.interp(t, (0, .25, .55, .80, 1), (.02, .30, 1, .62, 0))
g = sweep(O + np.outer(t * 1.95, AX), UP, .085 * np.maximum(k, .01), .085 * np.maximum(k, .01), 0, 12); g.col[:, :3] = ramp([(0, '#ffffff'), (1, L2)], g.t)
m.add(g.use('glow:#fff0b8'), 'fx_ray')
g = sweep(O + np.outer(t * 1.85, AX), UP, .20 * np.maximum(k, .01), .20 * np.maximum(k, .01), 0, 14); g.col[:, :3] = ramp([(0, L2), (1, L1)], g.t); g.col[:, 3] = np.interp(g.t, (0, .7, 1), (.55, .45, .1))
m.add(g.use('fx'), 'fx_ray')
for i in range(4):                                                          # the blow: four claws of light
    n = fxb(f'fx_claw{i}', END + A(0, 0, .02 * i))
    x0 = (i - 1.5) * .34
    q = np.linspace(-1, 1, 22)
    LK = unit(A(0, -.25, 1)); 
    P = END + np.outer(x0 + .22 * q ** 2 * -1 + .30 * q, A(1, 0, 0)) + np.outer(q * (1.0 - .12 * abs(i - 1.5)), unit(A(0, 1, .55))) + np.outer(.16 * (1 - q ** 2), LK)
    w_ = .105 * (1 - np.abs(q) ** 2.2) ** .8 + .004
    g = sweep(P, LK, w_, w_ * .45, 0, 12)
    m.add(tone(g, [(0, L1), (.5, '#ffffff'), (1, L1)], None, L1, .25).use('glow:#ffe08a'), n)
fxb('fx_ring', END)
m.add(disc_ring(1.25, .16, 64, '#ffffff', L1, 1, .3).aim(END, LOOK, FRONT), 'fx_ring')
BP = A(.20, -1.30, 1.24)                                                    # where the shield strikes
fxb('fx_bash', BP, FRONT)
BN = unit(A(0, -1, .35))
m.add(disc_ring(.78, .15, 56, '#ffffff', L1, 1, .25).aim(BP, BN, UP), 'fx_bash')
for i in range(12):
    a_ = 2 * pi * i / 12
    d = A(cos(a_), 0, 0) + unit(UP - BN * BN[2]) * sin(a_)
    m.add(tone(petal(BP + d * .50, d, BN, .62 if i % 2 == 0 else .36, .13, 0, RAY, .04, 0, 8, 0, .02), [(0, L1), (1, L3)]).use('glow:#ffd56a'), 'fx_bash')
FLY = []
for i in range(10):
    n = fxb(f'fx_mote{i}', END)
    a_ = 2 * pi * i / 10 + .2
    FLY.append(unit(A(cos(a_), sin(a_) * .8, .35 + .45 * (i % 3))))
    m.add(lathe([(0, -.09), (.032, -.02), (.032, .02), (0, .09)], 10, 2, 180).aim(END, FLY[-1], UP).paint(L2).use('glow:#ffe6a0'), n)
# the guardian: a lion of light, its jaw on a bone of its own
GP = A(.02, -1.10, 1.58)                                                    # where it stands in front of him; at rest it waits small above his head
GC, GN = A(0, -.3, 3.4), unit(A(0, -1, .22))
OFF = GP - GC
GU = unit(UP - GN * GN[2])
GBIG = 3.0
GS = .60 / GBIG
fxb('fx_lion', GC, GN, .5)
hinge = GC + (GU * -.45 + GN * .10) * GS
fxb('fx_jaw', hinge, -GU, .4, 'fx_lion')
g = lion(39, roar=.42, cols=(L0, L1, L2, L3), deep='#5a1a04')
jaw = g.jaw.copy()
X_, Y_, Z_ = g.v.T; AX = np.abs(X_); up_half = 1 - np.clip(jaw * 3, 0, 1)
g.tint(L0, up_half * .95 * gs(AX - .44, .27) * gs(Y_ - .215 - .28 * (AX - .42), .115) * (Z_ > .2))          # deep sockets under a bright brow
g.tint(L3, up_half * smoothstep(AX, .05, .15) * gs(Y_ - (.40 + .30 * np.clip((AX - .10) / .68, 0, 1) ** 1.2), .055) * smoothstep(AX, .95, .75))
g.tint(L3, up_half * gs(AX - .70, .20) * gs(Y_ + .04 + .45 * (AX - .72), .055))
g.tint(L0, up_half * .8 * gs(AX - .62 - .30 * (Y_ + .35), .05) * smoothstep(Y_, -.62, -.45) * smoothstep(Y_, .0, -.12))
g.tint(L3, up_half * gs(X_, .11) * smoothstep(Y_, -.12, .05) * smoothstep(Y_, .75, .35))
g.tint(L0, .9 * smoothstep(np.hypot(X_ / 1.02, Y_ / 1.10), .86, 1.0) * up_half)
nv = len(g.v); m_ = 2 * (39 + int(39 * 1.12)) - 4; rim_ = np.arange(nv - m_, nv)      # close the back: his own side sees it from there
c_ = g.v[rim_].mean(0)
lay = [c_ + (g.v[rim_] - c_) * [k_, k_, 0] + [0, 0, g.v[rim_][:, 2].mean() - d_] for k_, d_ in ((.90, .16), (.55, .34))]
i_ = np.arange(m_); i2 = (i_ + 1) % m_
f_ = [tuple(q) for a, b in ((rim_, nv + i_), (nv + i_, nv + m_ + i_)) for q in np.stack([a[i2], a[i_], b[i_], b[i2]], 1)]
f_ += [(nv + m_ + b, nv + m_ + a, nv + 2 * m_) for a, b in zip(i_, i2)]
w0 = g.w; col_ = np.vstack([g.col, np.tile([*rgb(L1), 1], (m_, 1)), np.tile([*rgb(L2), 1], (m_, 1)), [[*rgb(L3), 1]]])
g = Geo(np.vstack([g.v, *lay, [[c_[0], c_[1], lay[1][:, 2].mean() - .04]]]), list(g.f) + f_, col_, sharp=180)
jaw = np.concatenate([jaw, jaw[rim_], jaw[rim_] * 0, [0]])
g = seat(g, GC, GN, GU, GS)
g.w = ('map', {'fx_lion': 1 - jaw, 'fx_jaw': jaw}, 0)
m.add(g.use('glow:#ffc24a'))
m.add(seat(lions_nose((L0, '#a8520c')), GC, GN, GU, GS).use('glow:#ffc24a'), 'fx_lion')
gx = np.cross(GU, GN)
lp = lambda x, y, z: GC + (gx * x + GU * y + GN * z) * GS
for q_ in (1, -1):
    c = lp(q_ * .42, .205, float(relief(np.array(.42), np.array(.205))) + .03)
    t = np.linspace(0, 2 * pi, 22, endpoint=False)
    P = c + (np.outer(q_ * cos(t) * .215, gx) + np.outer(np.where(sin(t) > 0, .055, .085) * sin(t) + .095 * cos(t), GU)) * GS
    m.add(Geo(np.vstack([P, c + GN * .03 * GS]), [(i, (i + 1) % 22, 22)[::q_] for i in range(22)], sharp=180).paint('#ffffff').use('glow:#ffc24a'), 'fx_lion')
    for pts, rr, cc in (([(.10, .33), (.40, .50), (.74, .73), (.95, .80)], .040, L3), ([(.13, .20), (.24, .09), (.27, -.06)], .026, L0), ([(.24, .24), (.36, .06), (.38, -.10)], .024, L0),
                        ([(.16, .46), (.20, .66), (.14, .92)], .022, L0), ([(.62, .02), (.74, -.18), (.72, -.44), (.60, -.62)], .026, L0), ([(.10, -.60), (.25, -.72), (.42, -.76), (.56, -.74)], .034, L3)):
        q = spline(np.array([(a * q_, b, 0) for a, b in pts]), 4)
        P = np.array([lp(a, b, float(relief(np.array(a), np.array(b))) + .015) for a, b, _ in q]); w_ = np.linspace(0, 1, len(P))
        m.add(cord(P, np.tile(GN, (len(P), 1)), rr * GS * np.minimum(1, .25 + 3.5 * np.minimum(w_, 1 - w_)), .6, False, None, cc, 5).use('glow:#ffc24a'), 'fx_lion')
    f_ = np.array([lp(q_ * .27, -.66, 1.02), lp(q_ * .275, -.80, 1.05), lp(q_ * .26, -.96, .98)])
    m.add(rod(f_, np.array([.062, .048, .014]) * GS, 10, 4).paint('#ffffff').use('glow:#ffc24a'), 'fx_lion')
    f_ = np.array([lp(q_ * .20, -1.22, .84), lp(q_ * .21, -1.10, .90), lp(q_ * .20, -.98, .88)])
    m.add(rod(f_, np.array([.050, .038, .012]) * GS, 10, 4).paint('#ffffff').use('glow:#ffc24a'), 'fx_jaw')
for j, (n, L, W, r0, back_) in enumerate(((14, .82, .46, .80, .05), (14, 1.10, .46, .82, -.18))):      # its mane: two rings of flame locks
    b = fxb(f'fx_mane{j}', GC, GN, .5)
    for i in range(n):
        a_ = 2 * pi * (i + .5 * j) / n
        d = gx * sin(a_) + GU * cos(a_)
        o = GC + (d * r0 * (1.0 if cos(a_) > -.3 else 1.10) + GN * back_) * GS
        q = np.linspace(0, 1, 9)
        ln = L * GS * (1 + .18 * (i % 2))
        P = o + np.outer(q * ln, d) + np.outer(.16 * ln * sin(q * pi * 1.2) * q, np.cross(GN, d)) - np.outer(q ** 1.7 * ln * .38, GN)
        g = sweep(P, GN, W * GS / 2 * np.interp(q, (0, .30, .70, .92, 1), (.8, 1, .58, .22, .05)), .05 * GS, -.12, 10, .03 * GS)
        m.add(tone(g, [(0, L0), (.45, L1), (1, L2)] if j == 0 else [(0, '#a8520c'), (.5, L0), (1, L1)], None, L2, .14).use('glow:#ffc24a'), b)
for j in range(2):
    fxb(f'fx_wave{j}', GC, GN)
    m.add(disc_ring(1.10 / GBIG, .12 / GBIG, 72, '#ffffff', L1, 1, .4).aim(GC + GN * .25 / GBIG, GN, UP), f'fx_wave{j}')
fxb('fx_floor', A(0, -.45, .02))
m.add(disc_ring(1.25, .09, 72, L2, L1, 1, .9).move(0, -.45, .02), 'fx_floor')
m.add(disc_ring(1.08, .03, 72, '#fff0bd', '#fff0bd', .9, .9).move(0, -.45, .022), 'fx_floor')



def showL(K, bone, *keys):
    """show() for the lion of light: true size and place, counted from where it stands before him."""
    out, at = [], (0, 0, 0)
    for f_, sc, *lo_ in keys:
        at = lo_[0] if lo_ else at
        out.append((f_, sc * GBIG, tuple(OFF + A(*at))))
    show(K, bone, *out)


m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 26, 70), loop=True, step=3)

# ---------------------------------------------------------------- attack: the shield strikes first, then the spear
ATT, BASH, HIT = 64, 16, 31
IN = (1, 0, -.15)
LOAD = arms(m.fight(1, .45, 1.05, 30, 6, (0, .25)), A(-.52, .16, 1.10), (.04, -1, .10), IN, A(.34, -.30, 1.16), (.35, -1, .10), pole=(-.9, .6, .1), lpole=(1, .3, -.6))
SLAM = arms(m.fight(1, .40, 1.15, 30, 12, (0, -1.0)), A(-.54, .12, 1.10), (.06, -1, .06), IN, A(.12, -1.02, 1.18), (.05, -1, .16), pole=(-.9, .6, .1), lpole=(1, .3, -.6))
COIL = arms(m.fight(1, .46, 1.15, 40, 9, (0, -.9)), A(-.46, .28, 1.24), (.10, -1, .02), IN, A(.32, -.72, 1.12), (.45, -1, .08), pole=(-.9, .6, .2), lpole=(1, .3, -.6))
LUNGE = arms(m.fight(-1, .82, 1.50, 56, 13, (0, -2.5)), A(-.10, -1.36, 1.24), (.02, -1, -.02), IN, A(.52, -.30, 1.02), (.92, -.40, .10), pole=(-.8, .3, -.5), lpole=(.8, .7, -.3))
HOLD = arms(m.fight(-1, .80, 1.50, 60, 14, (0, -2.55)), A(-.09, -1.40, 1.25), (.02, -1, -.01), IN, A(.54, -.28, 1.00), (.94, -.36, .10), pole=(-.8, .3, -.5), lpole=(.8, .7, -.3))
BACK = arms(m.fight(-1, .22, .75, 20, 4, (0, -.6)), A(-.52, -.46, 1.10), (-.10, -.55, .80), (1, -.2, .1), A(.46, -.46, .96), (.75, -.65, .06), lpole=(1, .4, -.4))
K = m.blink({}, 52)
show(K, 'fx_bash', (BASH - 2, .25), (BASH + 1, 1.05), (BASH + 5, 1.25), (BASH + 8, 0))
show(K, 'fx_ray', (HIT - 4, (.2, .4, .2)), (HIT, (1, 1, 1)), (HIT + 5, (1.1, 1.05, 1.1)), (HIT + 10, (.05, 1.1, .05)))
for i in range(4):
    show(K, f'fx_claw{i}', (HIT - 1 + i // 2, .2), (HIT + 3 + i // 2, 1.12), (HIT + 9, 1.05), (HIT + 14, (.15, .15, 1.2)))
show(K, 'fx_ring', (HIT, .25), (HIT + 6, 1.2), (HIT + 10, 1.4), (HIT + 13, 0))
for i, d in enumerate(FLY):
    s_ = 1.1 + .3 * (i % 3)
    show(K, f'fx_mote{i}', (HIT + 1, .5, (0, 0, 0)), (HIT + 7, 1.3, tuple(d * .9 * s_)), (HIT + 14, 1.0, tuple(d * 1.3 * s_)), (HIT + 20, 0, tuple(d * 1.5 * s_)))
m.play('attack', ATT, {9: LOAD, 11: LOAD, BASH: SLAM, BASH + 4: SLAM, HIT - 6: COIL, HIT - 1: LUNGE, HIT + 10: HOLD, 52: BACK}, K, hit=HIT)

# ---------------------------------------------------------------- defend: he kneels behind the shield and the lion of light roars
DEF, GA, GB = 68, 15, 49


def kneel(head, sink=2.35, lean=8, shield=A(.12, -.56, .86), look=(0, -1, .14), spear=A(-.46, -.20, 1.02), along=(-.05, -.55, .85), lp=(1, .1, -.5)):
    p = m.fight(1, sink, .46, 10, lean, (0, .05))
    m.place(p, 'leg.R', A(-.15, .40, m.P['ankle'][2] + .06), (-.25, -.6, -1), quat((40, 0, -10)))
    arms(p, spear, along, (1, -.2, .1), shield, look, pole=(-1, .4, -.1), lpole=lp)
    p['head'] = head
    return p


WALL, PUSH = kneel((-4, 0, 6)), kneel((-8, 0, 6), 2.45, 12, A(.12, -.52, .84))
K = m.blink({}, 57)
showL(K, 'fx_lion', (GA - 4, .35, (0, .3, -.25)), (GA + 2, 1.05, (0, 0, 0)), (GA + 6, 1.0), (24, .95, (0, .05, 0)), (29, 1.12, (0, -.10, .02)), (38, 1.06, (0, -.08, 0)), (GB, 1.0, (0, 0, 0)), (GB + 6, 0, (0, .1, .2)))
JS = 1
for f_, a_ in ((GA - 4, 1), (24, 1), (28, 0), (37, 0), (42, .8), (GB + 6, 1)):
    K.setdefault(f_, {})['fx_jaw'] = dict(scale=1, loc=tuple(GU * .40 * GS * a_))
K.setdefault(GA - 5, {})['fx_jaw'] = dict(scale=1, loc=tuple(GU * .40 * GS))
for j in range(2):
    showL(K, f'fx_mane{j}', (GA - 3 + j, .4, (0, .3, -.25)), (GA + 3 + j, 1.08, (0, 0, 0)), (GA + 7, 1.0), (24, .95, (0, .05, 0)), (29, 1.20 + .05 * j, (0, -.10, .02)), (38, 1.10, (0, -.08, 0)), (GB, 1.0, (0, 0, 0)), (GB + 6 - j, 0, (0, .1, .2)))
    showL(K, f'fx_wave{j}', (28 + 4 * j, .5, (0, 0, 0)), (34 + 4 * j, 1.35), (39 + 4 * j, 1.8), (42 + 4 * j, 0))
show(K, 'fx_floor', (GA - 5, .2), (GA + 3, 1.0), (30, 1.10), (36, 1.0), (GB, 1.0), (GB + 7, 0))
m.play('defend', DEF, {12: WALL, 25: WALL, 29: PUSH, 37: WALL, GB: WALL}, K, guard=(GA, GB))

# ---------------------------------------------------------------- summon: a statue on one knee; the eyes light, he rises and sets the spear down
SUM, SET = 60, 45
UPS = dict(spear=A(-.52, -.44, 1.02), along=(-.04, .01, 1))
BOW, WAKE = kneel((30, 0, 4), 2.35, 14, A(.30, -.52, .80), (.30, -1, .06), **UPS), kneel((-12, 0, 4), 2.30, 6, A(.30, -.52, .82), (.30, -1, .06), **UPS)
LIFT = arms(m.stand(1, 4, 1.25, -4), A(-.50, -.36, 1.44), (-.08, -.03, 1), (1, -.35, 0), A(.60, -.36, 1.02), (.80, -.60, .10), pole=(-1, .4, -.3), lpole=(1, .5, -.2))
LIFT['head'] = (-12, 0, 2); LIFT['chest'] = (-6, 5, 4)
DROP = arms(m.stand(1, 8, 1.25, -10), A(-.56, -.32, 1.05), (-.10, -.06, 1), (1, -.35, 0), A(.50, -.28, .80), (.86, -.50, .06), lpole=(1, .5, -.2))
DROP['hips']['loc'] = (.11 * U, 0, -.13 * U)
K = {}
for f_, v_ in ((1, .06), (13, .06), (18, 1.3), (26, 1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v_)), 'eye.R': dict(scale=(1, 1, v_))})
C0 = tuple(A(0, .40, 0))
S0, S1 = A(0, 1.95, -.45), A(0, 1.95, .55)                                  # the lion rises behind him
showL(K, 'fx_lion', (22, .3, tuple(S0)), (33, .92, tuple(S1)), (SET, .95, tuple(S1)), (SET + 8, 0, tuple(S1 + A(0, 0, .1))))
for f_, a_ in ((21, 1), (33, 1), (37, .1), (43, .1), (SET + 8, 1)):
    K.setdefault(f_, {})['fx_jaw'] = dict(scale=1, loc=tuple(GU * .40 * GS * a_))
for j in range(2):
    showL(K, f'fx_mane{j}', (22 + j, .3, tuple(S0)), (33 + j, .95, tuple(S1)), (38, 1.1, tuple(S1)), (SET, 1.0, tuple(S1)), (SET + 8 - j, 0, tuple(S1 + A(0, 0, .1))))
show(K, 'fx_floor', (SET - 1, .2, C0), (SET + 4, 1.05, C0), (SET + 9, 1.35, C0), (SET + 13, 0, C0))
for i, d in enumerate(FLY):
    b_ = A(-.55, -.45, .15) - END
    s_ = .7 + .2 * (i % 3)
    show(K, f'fx_mote{i}', (SET - 1, .4, tuple(b_)), (SET + 5, 1.0, tuple(b_ + d * .9 * s_)), (SET + 12, 0, tuple(b_ + d * 1.4 * s_)))
m.play('summon', SUM, {0: BOW, 14: BOW, 21: WAKE, 24: WAKE, 35: LIFT, 40: LIFT, SET: DROP, SUM: READY}, K)

# ---------------------------------------------------------------- leave out what can never be seen
def lighten(rays=22):
    """Rigid parts of one bone hide each other for good: drop the faces that are closed in on every side, and thin the densest pieces."""
    from mathutils.bvhtree import BVHTree
    m._dress()
    for f in m._forms:
        f._dress()
    m._forms.clear(); m._dress = lambda: None
    count = lambda: sum(len(q) - 2 for g in m.parts for q in g.f)
    k = np.arange(rays) + .5
    ph, th_ = np.arccos(1 - 2 * k / rays), np.pi * (1 + 5 ** .5) * k
    dirs = [Vector(q) for q in np.stack([cos(th_) * sin(ph), sin(th_) * sin(ph), cos(ph)], 1)]
    n0, groups = count(), {}
    for g in m.parts:
        if g.fx:
            continue
        if g.w[0] == 'map' and max(v.max() for v in g.w[1].values()) > .985 and max(np.ptp(v) for v in g.w[1].values()) < .02:
            g.w = ('rigid', [max(g.w[1], key=lambda q: g.w[1][q].max())], 0)
        if g.w[0] == 'rigid':
            groups.setdefault(g.w[1][0], []).append(g)
    def thin(g, n):
        """Fewer triangles for a soft part, its weights carried over from the nearest old points."""
        if sum(len(q) - 2 for q in g.f) <= n:
            return
        if g.w[0] == 'map':
            v0, w0_ = g.v.copy(), g.w[1]
            kd = KDTree(len(v0))
            for i, p in enumerate(v0):
                kd.insert(p, i)
            kd.balance()
            g.decimate(n)
            near = [kd.find_n(p, 3) for p in g.v]
            ix = np.array([[x[1] for x in q] for q in near]); ds = np.array([[1 / (x[2] + 1e-5) for x in q] for q in near]); ds /= ds.sum(1, keepdims=True)
            g.w = ('map', {b: (np.asarray(v)[ix] * ds).sum(1) for b, v in w0_.items()}, 0)
        else:
            g.decimate(n)

    dense = lambda g: sum(len(q) - 2 for q in g.f)
    big = max(dense(g) for g in m.parts if g.mat == 'metal' and g.w[0] == 'map' and 'spine' in g.w[1])     # the breastplate keeps its smooth shape
    for g in m.parts:
        if g.fx or getattr(g, 'keep', False):
            continue
        c_ = dense(g)
        if g.mat == 'cloth' and c_ > 5000:
            thin(g, int(c_ * .57))
        elif g.mat in ('metal', 'cloth') and c_ > 700 and c_ != big and g.w[0] == 'map':
            thin(g, int(c_ * .57))
        elif g.mat == 'metal' and c_ > 420 and g.w[0] == 'rigid' and g.w[1][0] in ('upper.L', 'upper.R', 'chest', 'neck', 'hand.R', 'spear', 'shield'):
            thin(g, int(c_ * .35))
        if g.mat == 'skin' and c_ > 5000:
            thin(g, 4000)
        elif g.mat == 'skin' and c_ > 3000:
            thin(g, 1300)
    for gs_ in groups.values():
        v, f, n = [], [], 0
        for g in gs_:
            v.append(g.v); f += [tuple(i + n for i in q) for q in g.f]; n += len(g.v)
        tr = BVHTree.FromPolygons([tuple(p) for p in np.vstack(v)], f)
        for g in gs_:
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
            if 0 < len(keep) < len(g.f):
                ids = sorted({i for q in keep for i in q}); mp_ = {i: j for j, i in enumerate(ids)}
                p0_ = g._p0()[ids]
                g.v, g.col, g.f = g.v[ids], g.col[ids], [tuple(mp_[i] for i in q) for q in keep]
                g.p0 = p0_
    print('  hidden triangles left out:', n0 - count())
    if '--count' in sys.argv:
        by = {}
        for g in m.parts:
            k_ = (g.mat, list(g.w[1])[0] if g.w[0] == 'rigid' else '*' + list(g.w[1])[0]); by[k_] = by.get(k_, 0) + sum(len(q) - 2 for q in g.f)
        print('   ', sorted(((v, k_) for k_, v in by.items()), reverse=True)[:22])
        for g in sorted(m.parts, key=lambda g: -len(g.f))[:28]:
            print('   ', sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[:3], np.round(g.v.mean(0), 2))
        for mt in ('hair', 'metal', 'bone', 'cloth', 'skin'):
            print('   ', mt, sum(len(q) - 2 for g in m.parts if g.mat == mt for q in g.f))


if '--draft' not in sys.argv or '--count' in sys.argv:
    lighten()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = [x for x in sys.argv[2:] if x[:2] != '--'] or ['']
        v = (('body', 25, 5), ('body', 160, 10), ((m.HC, .62), 25, 3), ((m.HC - A(0, 0, .35), .7), 0, 5), ((m.HC - A(0, 0, .35), .8), 30, 5))
        m.preview(sys.argv[1], [('body', 28, -4)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 640)
    else:
        m.finish(card=dict(clip='attack', frame=10, yaw=16, pitch=-5, zoom=1.36, shift=(-.04, -.01)), ao_tint='#5a3a2a', ao=0 if '--draft' in sys.argv else .5, soft=1)
