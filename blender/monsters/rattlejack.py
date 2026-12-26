"""Rattlejack, Card-Sharp: a slim gambler behind a porcelain mask with slit eyes and a curled brass moustache, a low flat hat, a cream waistcoat
trimmed with snakeskin, swallow tails, and a living rattlesnake over his shoulders. He fights with a fan of cards that bear his own signs.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('rattlejack', 'Rattlejack, Card-Sharp', H=2.26, build=dict(mix=.80, wide=.90, legs=1.11, jaw=.35, heads=7.5, arm=.97), attribute='DARK', type='Gambler', deck='Western', level=5,
          atk=2200, defense=1900, range='ranged', accent='#c4ff4a', lore='He never cheats. The snake counts the cards, and nobody has yet asked the snake.')
U = m.U
S0, S1, S2, S3 = '#8f7d5a', '#cdbd93', '#e9dcb9', '#fdf8ea'            # sand and cream, dark to light
INK, BR, BR2 = '#15100e', '#2a1a14', '#5a3622'
WI, WI2 = '#3a1220', '#7d2338'                                          # wine red lining
VEN, VEN2 = '#b8f53a', '#efffb8'                                        # venom green
CARD, BACK = '#fffaf0', '#5a1a2c'

m.hands(left=118, right=96)
m.suit(INK)
unit_rows = lambda M: M / (np.linalg.norm(M, axis=1, keepdims=True) + 1e-12)


def put(g, bone, mat=None):
    m.add(g if mat is None else g.use(mat), bone)


# ---------------------------------------------------------------- the cards
def rounded_card(w, h, r=.16, n=4):
    """Outline of a card with round corners, (x, y) round the origin."""
    q = r * w
    o = []
    for cx, cy, a0 in ((w / 2 - q, h / 2 - q, 0), (-w / 2 + q, h / 2 - q, 90), (-w / 2 + q, -h / 2 + q, 180), (w / 2 - q, -h / 2 + q, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, n)):
            o.append((cx + q * cos(a), cy + q * sin(a)))
    return np.array(o)


def plate2(o, z, col, mat='bone', side=1):
    """A flat shape in the XY plane at height z, looking along +Z (side 1) or -Z."""
    c = o.mean(0)
    v = np.vstack([np.column_stack([o, np.full(len(o), z)]), [[*c, z]]])
    k = len(o)
    f = [(i, (i + 1) % k, k) for i in range(k)]
    if k == 16:                                                          # a card: strips from side to side with corners of their own, so nothing pinches when it is rounded
        i = [12, 13, 14, 15, 0, 1, 2, 3]
        e = [(p, q, (7 if q < 8 else 23) - q, (7 if p < 8 else 23) - p) if (p < 8) == (q < 8) else (15, 0, 7, 8) for p, q in zip(i, i[1:])]
        v, f = v[np.array(e).ravel()], [tuple(range(4 * j, 4 * j + 4)) for j in range(7)]
    return Geo(v, f if side > 0 else [x[::-1] for x in f], mat=mat, sharp=180).paint(col).use(mat)


def signs(kind, R, n=30):
    """His four signs: the coil, the eye, the drop of venom, the sun. Lists of flat outlines."""
    a = np.linspace(0, 2 * pi, 24, endpoint=False)
    if kind == 0:                                                        # the coil: a spiral band
        t = np.linspace(0, 1, n)
        r, b = R * (.14 + .82 * t), t * 4.2 * pi
        w = R * .115 * np.minimum(1, 3 * (1 - t) + .15)
        ou, inn = np.stack([(r + w) * cos(b), (r + w) * sin(b)], 1), np.stack([(r - w) * cos(b), (r - w) * sin(b)], 1)
        return [np.array([ou[i], ou[i + 1], inn[i + 1], inn[i]]) for i in range(n - 1)]
    if kind == 1:                                                        # the eye with a slit
        x = np.linspace(-1, 1, 13)
        up = np.stack([x * R, .52 * R * (1 - x * x)], 1)
        lo_ = np.stack([x[::-1] * R, -.52 * R * (1 - x * x)], 1)
        ring_ = [np.array([p, q, q * .66, p * .66]) for o in (np.vstack([up[:-1], lo_[:-1]]),) for p, q in zip(o, np.roll(o, -1, 0))]
        return ring_ + [np.stack([.10 * R * cos(a[::2]), .36 * R * sin(a[::2])], 1)]
    if kind == 2:                                                        # the drop
        return [np.stack([R * .58 * sin(a) * (sin(a / 2)) ** .9, R * (-.18 - .74 * cos(a - pi) * 1.0)], 1)]
    return [np.stack([R * .42 * cos(a), R * .42 * sin(a)], 1)] + [np.array([(R * .56 * cos(b - .17), R * .56 * sin(b - .17)), (R * .56 * cos(b + .17), R * .56 * sin(b + .17)), (R * cos(b), R * sin(b))]) for b in a[::3]]


def card(w, h, kind, col=BR, glow=None):
    """A card in the XY plane, face to +Z: a body with a rim, a printed frame, one large sign, and a dark back with a coil."""
    o, t = rounded_card(w, h), .035 * w
    out = []
    b, ln = [], np.linalg.norm(np.roll(o, -1, 0) - o, axis=1)            # the long sides get points that move closer together towards the corners
    for i in range(len(o)):
        d, q = o[(i + 1) % len(o)] - o[i], np.array([1.5, 4, 9]) * .17 * w * .5 / ln[i]
        q = q[q < .4]
        b += [o[i] + d * x for x in ([0, *q, .5, *(1 - q[::-1])] if ln[i] > .3 * w else [0])]
    b = np.array(b)
    body = rings([np.column_stack([b * k, np.full(len(b), z)]) for k, z in ((.88, -t), (.97, -t), (1, -t * .5), (1, t * .5), (.97, t), (.88, t))], False)      # open: the printed plates close it
    e = t * .35
    if glow:
        out.append(body.paint(glow).use('glow:' + glow))
    else:
        out.append(body.paint(GOLD).use('metal'))
    out.append(plate2(o * .93, t + e, CARD))
    fr, fi = rounded_card(w * .82, h * .87), rounded_card(w * .77, h * .835)
    for i in range(len(fr)):
        j = (i + 1) % len(fr)
        out.append(Geo(np.column_stack([np.array([fr[i], fr[j], fi[j], fi[i]]), np.full(4, t + 2 * e)]), [(0, 1, 2, 3)], mat='bone', sharp=180).paint(col).use('bone'))
    ink = ('glow:' + glow) if glow else 'bone'
    for q in signs(kind, w * .33, 48 if glow else 30):
        g = plate2(q, t + 2.5 * e, col if not glow else glow, ink) if len(q) != 4 else Geo(np.column_stack([q, np.full(4, t + 2.5 * e)]), [(0, 1, 2, 3)], mat='bone', sharp=180).paint(col if not glow else glow).use(ink)
        if (g.normals()[:, 2]).sum() < 0:
            g.f = [x[::-1] for x in g.f]
        out.append(g)
    out.append(plate2(o * .93, -t - e, BACK, 'bone', -1))
    out.append(plate2(rounded_card(w * .74, h * .80), -t - 2 * e, GOLD, 'metal', -1))
    out.append(plate2(rounded_card(w * .68, h * .76), -t - 3 * e, WI, 'bone', -1))
    out.append(plate2(np.array([(0, h * .30), (-w * .26, 0), (0, -h * .30), (w * .26, 0)]), -t - 4 * e, GOLD, 'metal', -1))
    out.append(plate2(np.array([(0, h * .20), (-w * .17, 0), (0, -h * .20), (w * .17, 0)]), -t - 5 * e, BACK, 'bone', -1))
    return out


def deal(parts, at, nrm, up, bone):
    """Put a card at a point, its face along nrm, its top towards up."""
    n = unit(nrm); u = np.asarray(up, float); u = unit(u - n * (u @ n)); r = np.cross(u, n)
    M_ = np.stack([r, u, n], 1)
    for g in parts:
        h = g.copy()
        h.v = h.v @ M_.T + np.asarray(at, float)
        m.add(h, bone)


# ---- the mask: smooth porcelain, slit eyes, a brass moustache; behind it dark cloth and a braid
F = m.mask((S1, '#fffdf5'), eye=VEN, trim=GOLD, slant=.55, holes=1.0, side=1.25, lower=139.2, upper=162.5, keel=.060, muzzle=.022)
for q in (1, -1):
    t = np.linspace(0, 1, 14)
    x = .025 + .315 * t
    z = -.285 - .050 * sin(pi * t) + .055 * t ** 2.5
    P = np.array([m.HC + A(q * a_ * U, -(.50 - .30 * a_ ** 1.7) * U, b_ * U) for a_, b_ in zip(x, z)])
    c_ = P[-1] + A(-q * .030, 0, .036) * U                              # each end rolls into a small spiral
    b = np.linspace(-.8, 4.2, 14)
    P = np.vstack([P[:-1], [c_ + A(q * cos(k) * r_, 0, sin(k) * r_) * U for k, r_ in zip(b, np.linspace(.046, .014, 14))]])
    put(rod(P, np.interp(np.linspace(0, 1, len(P)), [0, .10, .35, .6, 1], [.020, .032, .024, .015, .012]) * U, 10, 1).paint(GOLD), 'head', 'metal')
F.draw([(-1.5, 143.6), (0, 143.1), (1.5, 143.6)], off=.045, r=.007, col=BR)
F.draw([(0, 161.5), (0, 157.6), (0, 155.4)], off=.045, r=.009, col=GOLD)
a_ = F.spot(0, 156.6)
m.jewel((a_[0] + a_[1] * .050 * U, a_[1], None), .050, VEN, GOLD, 0, 1.6, 'head')
kn = m.HC + A(0, .44, -.20) * U
m._tail('tail', [kn, kn + A(0, .16, -.16) * U, kn + A(.05, .24, -.70) * U, kn + A(-.03, .20, -1.35) * U, kn + A(.05, .26, -1.95) * U], .115 * U, ('#160d0a', '#3d2417', '#8a5a38'), 5, 6)
put(lathe([(.09 * U, -.05 * U), (.135 * U, -.045 * U), (.145 * U, 0), (.135 * U, .045 * U), (.09 * U, .05 * U)], 24, 2, 180).aim(kn + A(0, .10, -.10) * U, unit(A(0, .7, -.8)), UP).paint(GOLD), 'head', 'metal')


# ---- the hat: low, flat on top, a wide straight brim, a snakeskin band with a card in it
def skin_(u, v):
    """Diamond pattern of the snake, 0..1 (1 = dark), u round, v along, both in diamonds."""
    a, b = np.abs((u % 1) - .5) * 2, np.abs((v % 1) - .5) * 2
    return a + b


def hat():
    n = 72
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    ca, sa = -cos(a), sin(a)
    C = m.HC + A(0, .05, .285) * U
    tl = quat((-3, 9, 0))                                                # worn at an angle

    def r_(r, z, br=0.0):
        zz = z + br ** 1.6 * (.10 * np.abs(sa) ** 2.4 - .07 * np.abs(ca) ** 2.4)
        P = np.stack([r * sa, r * 1.08 * ca, zz + 0 * a], 1) * U
        return np.array([tl @ Vector(p) for p in P]) + C
    R1 = 1.02
    k_ = np.linspace(0, 1, 9)[1:]
    prof = [(.03, .325), (.20, .33), (.36, .335), (.445, .345), (.475, .335), (.488, .30), (.492, .18), (.500, .06), (.512, .025)]
    rows = [r_(r, z) for r, z in prof] + [r_(.512 + (R1 - .512) * k, .018, k) for k in k_] + [r_(R1 + .014, -.006, 1)]
    rows += [r_(.512 + (R1 - .512) * k, -.028, k) for k in k_[::-1]] + [r_(.50, -.028), r_(.47, .06), r_(.40, .22)]
    g = rings(rows)
    k = np.repeat(np.arange(len(rows)), n)
    g.col[:, :3] = ramp([(0, S1), (.5, S2), (1, S3)], np.where(k < 9, .9 - .5 * k / 9, .35 + .6 * (k - 9) / 9))
    g.tint(WI, (k >= 9 + 10) * 1.0)
    put(g, 'head', 'skin')
    e = r_(R1 + .014, -.006, 1)
    put(cord(e, e - C, .018 * U, 1, True, None, GOLD), 'head')
    lo_, hi_ = r_(.512, .05), r_(.500, .185)
    ou = lambda P, o: P + unit_rows((P - C) * [1, 1, 0]) * o * U
    bd = rings([lo_, ou(lo_, .020), ou(lo_ * .66 + hi_ * .34, .025), ou(lo_ * .34 + hi_ * .66, .025), ou(hi_, .020), hi_])
    row = np.repeat(np.arange(6), n)
    bd.paint(BR)
    put(bd, 'head', 'skin')
    for i in range(18):                                                  # diamonds of skin round the band
        b = 2 * pi * i / 18
        j = i * 4
        p = (ou(lo_, .028)[j] + ou(hi_, .028)[j]) / 2
        nn_ = unit((p - C) * [1, 1, 0]); sd = np.cross(UP, nn_)
        q_ = np.array([p + UP * .060 * U, p - sd * .080 * U, p - UP * .060 * U, p + sd * .080 * U, p + nn_ * .014 * U])
        put(Geo(q_, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat='bone', sharp=20).paint(S2 if i % 2 else '#b08f5c'), 'head', 'bone')
    for P in (lo_, hi_):
        P = ou(P, .022)
        put(cord(P, (P - C) * [1, 1, 0], .010 * U, 1, True, None, GOLD), 'head')
    p = r_(.55, .22)[54 - 36 - 6]                                         # a card tucked behind the band, on his left front
    nn_ = unit((p - C) * [1, 1, 0])
    deal(card(.24 * U, .36 * U, 2), p + UP * .05 * U, nn_ + UP * .12, UP + np.cross(UP, nn_) * .25, 'head')


hat()

# ---- shirt, waistcoat of cream lacquer with snakeskin lapels, sleeves with garters
m.shell(lambda c: lo(136.5 - c.z, c.z - 95, c.trunk + 2), .014, lambda c: ramp([(0, WI), (1, WI2)], (c.z - 95) / 40), None, mat='cloth')
m.shell(lambda c: lo((.93 - c.fo) * 24, c.arm + 2), .030, lambda c: ramp([(0, WI2), (.5, WI), (1, WI2)], c.ar), None, mat='cloth',
        lift=lambda c: .045 * np.exp(-((c.up - .35) / .22) ** 2) + .050 * np.exp(-((c.fo - .55) / .26) ** 2) + .010 * sin(np.arctan2(c.y, c.z - 128) * 8), relax=6)
vest = lambda c: lo(c.z - 93.5 - .55 * np.maximum(6 - c.ax, 0) * 0 + 1.0 * np.maximum(5.5 - np.abs(c.ax - 5.0), 0) * (c.y < 0) * .9, 131.5 - c.z - .05 * np.maximum(c.ax - 8, 0) ** 1.6, c.trunk + .5,
                    c.ax - .2 - .46 * np.maximum(c.z - 112, 0) + 60 * (c.y > 0))
m.shell(vest, .040, lambda c: ramp([(0, S1), (.5, S2), (1, S3)], (c.z - 92) / 38), GOLD, mat='bone', double=True, relax=8)
for q in (1, -1):                                                        # lapels of snakeskin that follow the edge of the waistcoat
    hits = [m.spot(q * x, z) for x, z in spline(np.array([(8.6, 133.0), (8.2, 127.5), (6.2, 121.0), (3.2, 114.5), (1.0, 110.8)]), 7)]
    LP, LN_, LW = (np.array([h[i] for h in hits]) for i in range(3))
    LP, LN_, LW = m._smooth_line(LP, LN_, LW, False, 8, .05 * U)
    e = np.linspace(0, 1, len(LP))
    wd = U * np.interp(e, [0, .12, .45, .85, 1], [.10, .17, .15, .085, .02])
    g = sweep(LP + LN_ * .085 * U, LN_, wd, .018 * U, -.10, 20)
    dk = skin_(g.u * .9 + .5, g.t * 6.5)
    g.paint('#d9bf86').tint('#f7e4aa', smoothstep(np.abs(dk - .95), .16, .05)).tint('#4a2c18', smoothstep(dk, .86, .74)).tint(BR, (~g.top) * 1.0)
    W_ = np.vstack([np.repeat(LW, 20, 0), LW[:1], LW[-1:]])
    m._put(g.use('skin'), W_)
    T_, S_, N_ = frame_along(LP, LN_)
    for sd in (1, -1):
        c = cord(LP + LN_ * .092 * U + S_ * (wd * sd * 1.0)[:, None], LN_, .010 * U, 1, False, LW)
        m._put(c, c.cordw)
for i in range(4):
    s_ = m.spot(1.6, 109.5 - 4.2 * i)
    m.stick(lathe([(0, .030 * U), (.026 * U, .024 * U), (.042 * U, .006 * U), (.044 * U, -.01 * U)], 16, 2, 180).paint(GOLD).use('metal'), (s_[0] + s_[1] * .055 * U, s_[1], s_[2]))
# the cravat: dark silk with a green stone
for q, (dx, dz, L) in enumerate(((-.10, -1, .44), (.10, -1, .40), (0, -1, .52))):
    o = m.spot(0, 134.0)
    d = unit(A(dx * 2.2, -.16, dz))
    g = petal(o[0] + A(0, -.05 - .012 * q, .02) * U, d, FRONT, L * U, .24 * U, 14, bud(12, .5, .5, .6), .035 * U, -.25, 12, 10)
    put(tone(g, [(0, WI), (1, WI2)], WI, GOLD, .12), 'chest', 'cloth')
m.jewel((m.spot(0, 134.0)[0] + A(0, -.095, .0) * U, unit(A(0, -1, .1)), None), .062, VEN, GOLD, rays=8, bone='chest')
m.gorget((WI, WI2), 1, GOLD, high=140.6, wide=.86, point=0, mat='cloth')
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    m.pauldron(q, .43, (S1, S3), 2, GOLD, gem=VEN)
m.shell(lambda c: lo((c.up - .62) * 29, (.76 - c.up) * 29, c.arm + 1), .092, S2, GOLD, mat='skin', trim_r=.010, relax=8)                       # garters
m.shell(lambda c: lo((c.fo - .66) * 24, (1.05 - c.fo) * 24, c.arm), .070, lambda c: ramp([(0, '#8a6138'), (1, BR)], .5 + .5 * sin(c.fo * 34)), GOLD, mat='skin', double=True, lift=lambda c: .030 * smoothstep(c.fo, 1.0, .62), relax=6)

# ---- trousers with a side stripe, pointed snakeskin boots, swallow tails, a belt with a case for the pack
m.shell(lambda c: lo(99 - c.z, (1.02 - c.sh) * 37, hi(c.leg, c.trunk) + 2), .022, lambda c: ramp([(0, WI), (1, BR)], (100 - c.z) / 90), None, mat='cloth', lift=lambda c: .020 * smoothstep(c.sh, -.2, .6), relax=8)
for q in (1, -1):                                                        # two pointed plates down each thigh, the upper one over the lower, dark trousers round them
    n_ = 'thigh' + ('.L' if q > 0 else '.R')
    for t_, L_, W_, of in ((.40, .98, .54, .050), (.10, .98, .68, .095)):
        o, e = m.limb(n_, np.array([t_, t_ + .3]), np.array([0., 0.]), np.array([of * U] * 2))
        d = unit(e - o)
        n0 = unit(FRONT + A(q * .42, 0, 0)); n0 = unit(n0 - d * (n0 @ d))
        g = petal(o + A(q * .05, 0, 0) * U, d, n0, L_ * U, W_ * U, -10, bud(14, .85, .55, .25), .032 * U, -.42, 18, 24, .02 * U)
        put(tone(g, [(0, S2), (1, S1)], BR2, GOLD, .10, '#5a3622', .13), n_, 'bone')
m.shoes('#6b4526', '#17100b', heel=.14, trim=GOLD, shaft=None)
m.shell(lambda c: lo((c.sh - .10) * 37 + 4.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), c.leg, (1.02 - c.sh) * 37), .052, lambda c: ramp([(0, S3), (1, S1)], c.sh), GOLD, mat='bone', double=True, relax=6)
for q in (1, -1):                                                        # knee guards like a snake's hood
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.09]), np.array([0.]), np.array([.045 * U]))[0]
    g = petal(o - UP * .20 * U, UP, FRONT, .46 * U, .36 * U, -12, bud(13, .6, .45, .6), .030 * U, -.30, 14, 24, .02 * U)
    put(tone(g, [(0, '#c9ab72'), (1, '#f3e2b4')], BR2, GOLD, .13, '#5a3622', .16), 'shin' + n_, 'bone')
    m.jewel((o + FRONT * .060 * U + UP * .06 * U, unit(FRONT + UP * .1), None), .042, VEN, GOLD, 0, 1.4, 'shin' + n_)
m.skirt(101, 3.9, 1.05, gap=2.5, pleats=5, col=(S1, S2), trim=GOLD, inside=WI2, off=.075, deep=.050, nb=12, seg=72,
        hem=lambda a: 1.0 - .50 * float(smoothstep(abs(a), 2.55, 1.25)) - .22 * float(smoothstep(abs(a), 2.70, 3.14)))
m.panel(0, 99.0, 1.75, .50, (WI, WI2), GOLD, off=.095, inside=WI)
b0 = m.belt(99.8, .10, .075, BR, GOLD, 1.5, .034)
put(rings([np.column_stack([rounded_card(.40 * U, .27 * U, .25) * k, np.full(16, z)]) for k, z in ((.9, -.02 * U), (1, 0), (1, .025 * U), (.86, .045 * U))], True).aim(b0[0] + A(0, .01, 0) * U, FRONT, UP).paint(GOLD), 'hips', 'metal')
m.jewel((b0[0] + A(0, -.045, 0) * U, FRONT, None), .055, VEN, GOLD, 0, .8, 'hips')
CP = m.torso(np.array([-1.35]), 94.5, np.array([.17 * U]))[0]
cn = A(sin(-1.35), -cos(-1.35), 0)
o = rounded_card(.36 * U, .44 * U, .2)
put(rings([np.column_stack([o * k, np.full(16, z)]) for k, z in ((.9, -.09 * U), (1, -.07 * U), (1, .07 * U), (.9, .09 * U))], True).aim(CP, cn, UP).grad(BR, BR2, 'z'), 'hips', 'skin')
for k in range(3):
    deal(card(.27 * U, .40 * U, k), CP + UP * (.12 + .02 * k) * U + cn * (.035 * k - .035) * U, cn, UP + np.cross(UP, cn) * (.10 * k - .10), 'hips')

# ---- the rattlesnake: tail on his right breast, over the nape, up again beside his left cheek; the front third moves on five bones
PT = np.array([(-.60, -.66, 3.02 - 2.0), (-.50, -.60, 1.36), (-.62, -.42, 1.72), (-.56, .06, 1.93), (-.10, .37, 1.96), (.44, .24, 1.96), (.76, -.16, 1.94), (.74, -.58, 1.78), (1.00, -.84, 1.86), (1.20, -.72, 2.20), (1.10, -.62, 2.50), (1.02, -.92, 2.62)])
base = m.M(A(0, 0, 1.12))[2] - 1.0 * U
sp = spline(PT * U + A(0, m.P['neck'][1], base), 7)
d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]); tt = d_ / d_[-1]
q = np.linspace(0, 1, 111)
SNP = np.stack([np.interp(q, tt, sp[:, i]) for i in range(3)], 1)
for _ in range(2):
    SNP[1:-1] = SNP[1:-1] * .5 + (SNP[:-2] + SNP[2:]) * .25
cen = A(0, m.P['neck'][1], 0)
nr = unit_rows((SNP - cen) * [1, 1, 0]) * .75 + UP * .66
r_ = np.interp(q, [0, .10, .30, .60, .82, .93, 1], [.045, .085, .145, .160, .130, .095, .080]) * U
sn = sweep(SNP, nr, r_, r_ * .92, 0, 28)
Lk = d_[-1] / (.34 * U)
dk = skin_(sn.u * .62 + .5, sn.t * Lk)
belly = ~sn.top
sn.col[:, :3] = ramp([(0, '#b08c54'), (.5, '#dcc48c'), (1, '#f3e6bf')], np.clip(.75 - .45 * np.abs(sn.u), 0, 1))
sn.tint('#f5dfa0', smoothstep(np.abs(dk - .92), .16, .05) * sn.top)
sn.tint('#4a2c18', smoothstep(dk, .86, .70) * sn.top)
sn.tint('#fff6dc', belly * .85)
K0 = 69                                                                  # from here on it is alive
cut = np.linspace(K0, 110, 6).round().astype(int)
SB = m.chain('snk', [SNP[i] for i in cut], 'chest')
TB = m.chain('rat', [SNP[21], SNP[10], SNP[0]], 'chest')


def snake_w(t):
    f = np.asarray(t) * 110
    w, rest = {}, np.ones_like(f, float)
    for i, b in enumerate(SB):
        a = smoothstep(f, cut[i] - 3.7, cut[i] + 3.7)
        e = smoothstep(f, cut[i + 1] - 3.7, cut[i + 1] + 3.7) if i < 4 else 0 * f
        w[b] = a * (1 - e)
    w[TB[0]] = smoothstep(f, 25, 17) * (1 - smoothstep(f, 14, 7)); w[TB[1]] = smoothstep(f, 14, 7)
    w['chest'] = np.clip(1 - sum(w.values()), 0, 1)
    return w


sn.w = ('map', snake_w(sn.t), 0)
m.add(sn.use('skin'))
# the rattle: six rings that grow smaller
td = unit(SNP[0] - SNP[3])
for i in range(6):
    p = SNP[0] + td * (.02 + .062 * i) * U
    k = 1 - .11 * i
    put(lathe([(0, -.036 * U), (.044 * k * U, -.030 * U), (.062 * k * U, 0), (.044 * k * U, .030 * U), (0, .036 * U)], 14, 2, 180).aim(p, td, FRONT).grad('#8a6138', '#ecd39a', 'z'), TB[1], 'bone')
# the head: broad jaws, a snub nose, heavy brows, slit eyes that glow, two teeth, a forked tongue
hp, hd = SNP[-1], unit(A(-.10, -1, -.06))
hu = unit(UP - hd * hd[2]); hs = np.cross(hd, hu)
H_ = lambda x, y, z: hp + (hs * x + hd * y + hu * z) * U * 1.22
up_ = sweep(np.array([H_(0, y, z) for y, z in ((-.10, .015), (0, .03), (.09, .045), (.18, .048), (.28, .036), (.36, .018), (.405, .005))]), hu, np.array([.060, .098, .148, .140, .100, .066, .026]) * U, np.array([.056, .064, .070, .066, .052, .038, .014]) * U, -.06, 18, .012 * U)
up_.col[:, :3] = ramp([(0, '#b08c54'), (1, '#efdcae')], np.clip(.9 - .6 * np.abs(up_.u), 0, 1))
up_.tint('#4a2c18', smoothstep(np.abs(up_.u), .30, .12) * smoothstep(up_.t, .75, .5) * up_.top)
put(up_, SB[4], 'skin')
m.bone('snjaw', H_(0, .02, -.02), H_(0, .34, -.06), SB[4])
jw = sweep(np.array([H_(0, y, z) for y, z in ((-.04, -.030), (.06, -.052), (.16, -.072), (.26, -.086), (.345, -.092))]), -hu, np.array([.070, .110, .100, .070, .026]) * U, np.array([.030, .036, .032, .026, .012]) * U, -.05, 14)
put(jw.paint('#fff1cf'), 'snjaw', 'skin')
mo = sweep(np.array([H_(0, y, z) for y, z in ((.0, -.010), (.12, -.020), (.24, -.026), (.32, -.030))]), hu, np.array([.075, .100, .070, .028]) * U, .022 * U, 0, 12)
put(mo.paint('#7d1530'), SB[4], 'cloth')
for s_ in (1, -1):
    put(rod(np.array([H_(s_ * .045, .315, .0), H_(s_ * .046, .325, -.045), H_(s_ * .044, .305, -.088)]), [.013 * U, .010 * U, .003 * U], 8, 3).paint('#ffffff'), SB[4], 'bone')
    put(ball((.030 * U, .034 * U, .026 * U), 14, 9).move(*H_(s_ * .098, .165, .062)).paint(VEN).use('glow:' + VEN), SB[4])
    put(rod(np.array([H_(s_ * .070, .06, .092), H_(s_ * .112, .155, .100), H_(s_ * .088, .262, .066)]), [.016 * U, .026 * U, .012 * U], 10, 3).paint('#8a6138'), SB[4], 'skin')
    put(rod(np.array([H_(0, .30, -.035), H_(s_ * .010, .43, -.045), H_(s_ * .045, .52, -.030)]), [.011 * U, .010 * U, .004 * U], 8, 3).paint('#c2183f'), 'snjaw', 'cloth')
m.soft.append(dict(bones=TB, w=.5, gain=.6, amp=5, cycles=3, axis=(0, 1, 0), phase=1, most=24))

# ---- the fan in his left hand and one card between the fingers of the right
gl, al, pl = m.grip[1]
fl = np.cross(al, pl)                                                    # where the left fingers point
m.bone('fan', gl, gl + al * .3 * U, 'hand.L')
for i in range(5):
    b = math.radians(-46 + 23 * i)
    d = al * cos(b) + fl * sin(b)
    deal(card(.46 * U, .69 * U, (0, 1, 2, 3, 0)[i]), gl + d * .55 * U + pl * (.036 * (2 - i)) * U, -pl, d, 'fan')
gr, ar, pr = m.grip[-1]
fr_ = np.cross(pr, ar)
m.bone('ace', gr + fr_ * .10 * U, gr + fr_ * .4 * U, 'hand.R')
deal(card(.46 * U, .69 * U, 1), gr + (ar * .34 + fr_ * .16) * U, -pr, ar + fr_ * .25, 'ace')


# ---------------------------------------------------------------- posture
h_ = lambda *x: A(*x) * m.H


def pose(p, l, la, lp, r, ra, rp, lo_=(1, .5, -.6), ro=(-1, .5, -.6)):
    """Left hand at l with the fan standing along la, its palm to lp; right hand the same."""
    m.hold(p, 1, h_(*l), la, lp, lo_)
    m.hold(p, -1, h_(*r), ra, rp, ro)
    return p


READY = pose(m.stand(-1, -8, 1.12, 8, .45), (.215, -.135, .570), (.35, -.25, .9), (-.35, .9, .15), (-.150, -.215, .720), (-.10, -.15, 1), (.25, .95, .1), (1, .6, -.5), (-1, .3, -.9))
READY['head'] = (-3, -5, 6)
m.stance(READY)

# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


END = A(0, -6.2, 1.35)
O = A(-.10, -1.05, 1.62)                                                 # where the cards leave his hand
WC = A(0, 0, 1.0)
CW, CH = .56, .84
for i in range(5):                                                       # the five thrown cards, each with a ribbon of light behind it
    n = fxb(f'fx_card{i}', O)
    deal(card(.46, .69, (0, 1, 2, 3, 0)[i], BR, VEN), O, (0, -.35, 1), (0, -1, 0), n)
    n = fxb(f'fx_trail{i}', O)
    t = np.linspace(0, 1, 10)
    g = sweep(O + np.outer(t * 1.9 + .25, A(0, 1, 0)), UP, .17 * (1 - t) ** .8 + .003, .010, 0, 8)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.25, VEN2), (1, VEN)], g.t); g.col[:, 3] = .85 * (1 - g.t)
    m.add(g.use('fx'), n)
fxb('fx_hit', END)                                                       # the hit: a burst of venom with his coil in it
FC = unit(A(0, 1, .35))
m.add(star(1.25, 10, .13, '#ffffff', VEN).aim(END, FC, UP), 'fx_hit')
m.add(ball(.26, 18, 11).move(*END).paint(VEN2).use('glow:' + VEN2), 'fx_hit')
fxb('fx_ring', END)
m.add(disc_ring(1.15, .20, 64, VEN2, VEN, 1, 0).aim(END, FC, UP), 'fx_ring')
FG = []
for i in range(4):                                                       # a bite of light: two fangs from above, two from below
    sx, sz = (1, -1)[i % 2], (1, 1, -1, -1)[i]
    c_ = END + A(.42 * sx, .10, .95 * sz)
    n = fxb(f'fx_fang{i}', c_)
    g = petal(c_, unit(A(-.10 * sx, 0, -sz)), FC, 1.0, .34, 0, bud(12, .95, .85, .25, .03), .10, 0, 12, 0, .05)
    g.col[:, :3] = ramp([(0, VEN), (.5, VEN2), (1, '#ffffff')], g.t); g.col[:, 3] = .95
    m.add(g.use('fx'), n)
    FG.append(sz)
DR = []
rnd = np.random.default_rng(2)
for i in range(8):                                                       # drops thrown off
    n = fxb(f'fx_drop{i}', END)
    b = 2 * pi * i / 8 + .2
    DR.append(A(cos(b), .35, sin(b) * .8 + .25))
    r = .055 + .02 * (i % 3)
    m.add(ball((r, r, r * 1.5), 10, 7).move(*END).paint(VEN).use('glow:' + VEN), n)
WALL = []
for i in range(9):                                                       # the round wall: nine tall cards
    b = math.radians(-84 + 21 * i)
    c_ = A(1.42 * sin(b), -1.42 * cos(b), .92)
    n = fxb(f'fx_wall{i}', c_)
    r = A(sin(b), -cos(b), 0)
    deal(card(.50, 1.62, (0, 1, 2, 3)[i % 4], BR, VEN), c_, r, UP, n)
    WALL.append((n, b, c_))
GC = A(0, -1.62, 1.05)
fxb('fx_guard', GC)
m.add(disc_ring(.95, .18, 64, '#ffffff', VEN, 1, 0).aim(GC, FRONT, UP), 'fx_guard')
m.add(star(1.0, 8, .09, '#ffffff', VEN).aim(GC + A(0, -.03, 0), FRONT, UP), 'fx_guard')
fxb('fx_floor', (0, 0, .03))
m.add(disc_ring(1.62, .10, 72, VEN2, VEN, .95, .1).move(0, 0, .03), 'fx_floor')
m.add(disc_ring(1.34, .34, 72, VEN, VEN, .45, 0).move(0, 0, .025), 'fx_floor')
for q_ in signs(0, 1.05, 100):
    m.add(Geo(np.column_stack([q_, np.full(4, .028)]), [(0, 1, 2, 3)], np.tile([*rgb(VEN2), .7], (4, 1)), 'fx', 180), 'fx_floor')
SHC = A(0, -.62, 1.36)
for i in range(7):                                                       # the arc of cards between his hands while he cuts the pack
    n = fxb(f'fx_cut{i}', SHC)
    deal(card(.30, .45, i % 4), SHC, (0, -1, .15), UP, n)


# ---------------------------------------------------------------- moves
curve = lambda f, t: float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f)))


def eyes(K, *k):
    for f, v in k:
        K.setdefault(f, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
    return K


def snake(K, *k):
    """(frame, forward, side, jaw): the living part of the snake leans out over five bones and opens its mouth."""
    for f, a, b, j in k:
        d = K.setdefault(f, {})
        for i, n in enumerate(SB):
            d[n] = (a * (1, 1, .6, -.5, -1.5)[i], b * .3, b)
        d['snjaw'] = (j, 0, 0)
    return K


BREATH = pose(m.stand(-1, -6, 1.12, -4, .45), (.218, -.137, .577), (.37, -.25, .9), (-.35, .9, .15), (-.150, -.220, .732), (-.13, -.15, 1), (.25, .95, .1), (1, .6, -.5), (-1, .3, -.9))
BREATH['head'] = (-4, 4, -5); BREATH['chest'] = (-1.5, -5, -4)
m.play('idle', 90, {0: READY, 45: BREATH}, snake(eyes({}, (0, 1), (34, 1), (37, .12), (41, 1), (90, 1)), (0, 0, 0, 0), (22, 3, 5, 0), (50, -3, -5, 4), (56, 4, -4, 16), (62, 0, -2, 0), (90, 0, 0, 0)), loop=True, step=3)

ATT, HIT = 66, 37
CUT = pose(m.stand(-1, 0, 1.15, 0, .4), (.085, -.255, .600), (.9, -.2, .3), (-.8, -.2, .2), (-.085, -.255, .600), (-.9, -.2, .3), (.8, -.2, .2))
CUT['head'] = (8, 0, 0)
WIND = pose(m.fight(1, .22, 1.05, 48, 4, (0, .10)), (.120, -.330, .700), (.4, -.5, .8), (-.3, .9, .2), (-.250, .110, .780), (-.3, .5, .8), (.3, .2, .9), (1, .4, -.6), (-1, .7, -.1))
THROW = pose(m.fight(-1, .42, 1.15, 44, 10, (0, -.35)), (.215, .020, .600), (.6, .2, .8), (-.3, .9, .2), (-.030, -.480, .700), (.1, -.9, .35), (.2, -.3, -.9), (1, .7, -.4), (-1, .3, -.5))
HOLD = pose(m.fight(-1, .40, 1.15, 46, 11, (0, -.37)), (.218, .030, .590), (.6, .2, .8), (-.3, .9, .2), (-.010, -.480, .665), (.25, -.9, .2), (.2, -.3, -.9), (1, .7, -.4), (-1, .3, -.5))
K = snake(eyes({}, (0, 1), (10, .6), (24, 1.0), (29, 1.4), (46, 1), (ATT, 1)), (0, 0, 0, 0), (14, -6, 3, 0), (23, -13, 4, 8), (29, 16, -6, 42), (38, 13, -6, 36), (50, 0, 0, 0), (ATT, 0, 0, 0))
for i in range(7):
    u = (i - 3) / 3
    ar_ = lambda k, h: (u * .30 * k, 0, h * (1 - u * u) * .34)
    show(K, f'fx_cut{i}', (5, .2, (0, 0, 0), (0, 0, 0)), (10, 1, ar_(1, 1), (0, 34 * u, 0)), (14, 1, ar_(1.15, 1.25), (0, 40 * u, 180)), (18, 1, ar_(1, 1), (0, 34 * u, 360)), (22, .15, (0, 0, 0), (0, 0, 360)))
K.setdefault(0, {})['ace'] = dict(scale=1)
for f_, v in ((27, 1), (28, .001), (54, .001), (59, 1), (ATT, 1)):
    K.setdefault(f_, {})['ace'] = dict(scale=v)
T0 = 27
for i in range(5):
    u = (i - 2) / 2
    a0 = O + A(.12 * u, 0, .04 * (1 - u * u))
    md = A(1.15 * u, -3.6, 1.72 + .10 * (1 - abs(u)))
    e_ = END + A(.10 * u, .12, .08 * u)
    t0 = T0 + int(abs(u) * 2)
    show(K, f'fx_card{i}', (t0, .35, tuple(a0 - O), (0, 0, 0)), (t0 + 4, 1.0, tuple(md - O), (6, 0, 330 + 30 * u)), (HIT + 1, .9, tuple(e_ - O), (10, 0, 720)), (HIT + 3, 0, tuple(e_ - O), (10, 0, 800)))
    dr = [unit(md - a0), unit(e_ - md)]
    an = [(-math.degrees(math.asin(d[2])), 0, math.degrees(math.atan2(d[0], -d[1]))) for d in dr]
    show(K, f'fx_trail{i}', (t0, .3, tuple(a0 - O), an[0]), (t0 + 4, 1.0, tuple(md - O), an[0]), (HIT + 1, 1.0, tuple(e_ - O), an[1]), (HIT + 6, (.05, .3, .05), tuple(e_ - O), an[1]))
show(K, 'fx_hit', (HIT, .2), (HIT + 3, 1.25), (HIT + 7, 1.0), (HIT + 12, 0))
show(K, 'fx_ring', (HIT + 1, .2), (HIT + 6, 1.3), (HIT + 11, 1.75), (HIT + 12, 0))
for i, sz in enumerate(FG):
    show(K, f'fx_fang{i}', (HIT - 3, .4, (0, 0, .45 * sz)), (HIT, 1.1, (0, 0, .35 * sz)), (HIT + 3, 1.15, (0, 0, -.42 * sz)), (HIT + 9, 1.05, (0, 0, -.36 * sz)), (HIT + 14, (.1, .1, 1), (0, 0, -.30 * sz)))
for i, d in enumerate(DR):
    show(K, f'fx_drop{i}', (HIT + 2, .4, (0, 0, 0)), (HIT + 8, 1.2, tuple(d * .85)), (HIT + 15, 1.0, tuple(d * 1.25 - A(0, 0, .30))), (HIT + 21, 0, tuple(d * 1.4 - A(0, 0, .85))))
m.play('attack', ATT, {8: CUT, 17: CUT, 24: WIND, 29: THROW, 40: HOLD, 45: HOLD}, K, hit=HIT)

DEF, GA, GB = 66, 15, 46
CALL = pose(m.fight(1, .34, 1.08, 14, 4, (0, .10)), (.235, -.255, .800), (.3, -.1, 1), (-.2, .95, .1), (-.235, -.255, .800), (-.3, -.1, 1), (.2, -1, .1), (1, .2, -.7), (-1, .2, -.7))
PRESS = pose(m.fight(1, .50, 1.12, 14, 9, (0, .26)), (.215, -.215, .770), (.3, -.1, 1), (-.2, .95, .1), (-.215, -.215, .770), (-.3, -.1, 1), (.2, -1, .1), (1, .2, -.7), (-1, .2, -.7))
K = snake(eyes({}, (0, 1), (GA, 1.3), (28, .5), (35, 1.2), (DEF, 1)), (0, 0, 0, 0), (12, -8, 0, 14), (28, -12, 0, 26), (34, 4, 0, 34), (GB, -4, 0, 8), (DEF, 0, 0, 0))
for i, (n, b, c_) in enumerate(WALL):
    t = GA - 8 + abs(i - 4)
    r = A(sin(b), -cos(b), 0)
    dg = math.degrees(b)
    show(K, n, (t, (.6, .6, .02), (0, 0, -.92), (0, 0, 180)), (t + 5, (1, 1, 1.08), (0, 0, .05), (0, 0, 30)), (t + 8, 1, (0, 0, 0), (0, 0, 0)), (28, 1, (0, 0, 0), (0, 0, 0)), (30 + abs(i - 4) // 2, 1.02, tuple(-r * .14), (0, 0, 0)),
         (37, 1, (0, 0, 0), (0, 0, 0)), (GB + abs(i - 4) // 2, 1, (0, 0, 0), (0, 0, 0)), (GB + 6 + abs(i - 4) // 2, (.5, .5, .02), (0, 0, -.92), (0, 0, -180)))
show(K, 'fx_floor', (6, .15, (0, 0, 0), (0, 0, 0)), (GA, 1.05, (0, 0, 0), (0, 0, 60)), (28, 1.0, (0, 0, 0), (0, 0, 120)), (GB, 1.0, (0, 0, 0), (0, 0, 200)), (GB + 9, 0, (0, 0, 0), (0, 0, 260)))
show(K, 'fx_guard', (28, .25), (31, 1.2), (37, 1.7), (38, 0))
m.play('defend', DEF, {11: CALL, 26: CALL, 30: PRESS, 37: CALL, GB: CALL}, K, guard=(GA, GB))

# ---- summon: he waits behind his brim in a whirl of cards; the snake wakes first, then he lifts the hat and shows the winning card
SUM = 63
BOW = pose(m.stand(1, 6, .95, 0, .4), (.205, -.095, .540), (.35, -.25, .9), (-.35, .9, .15), (-.080, -.205, .915), (.8, -.2, .5), (0, .9, -.5), (1, .6, -.5), (-1, -.2, -.7))
BOW['head'] = (25, 0, 3); BOW['neck'] = (13, 0, 0); BOW['chest'] = (6, 5, 5)
TIP = pose(m.stand(1, 4, 1.0, -4, .4), (.210, -.110, .550), (.35, -.25, .9), (-.35, .9, .15), (-.100, -.215, .960), (.8, -.2, .5), (0, .9, -.5), (1, .6, -.5), (-1, -.2, -.7))
TIP['head'] = (-5, 4, 5)
SHOW = pose(m.stand(-1, -6, 1.12, 6, .45), (.225, -.180, .640), (.35, -.25, .9), (-.35, .9, .15), (-.120, -.330, .800), (.05, -.1, 1), (.15, .98, .1), (1, .5, -.6), (-1, .2, -.8))
SHOW['head'] = (-6, -6, 4)
K = snake(eyes({}, (0, .05), (20, .05), (29, 1.45), (40, 1.1), (SUM, 1)), (0, 16, 10, 0), (9, 16, 10, 0), (20, -10, 0, 10), (28, 10, -4, 44), (38, 6, -3, 30), (48, 0, 0, 0), (SUM, 0, 0, 0))
for i, (n, b, c_) in enumerate(WALL):
    fr_ = []
    for f_, h, rad, sc in ((1, .15, 1.15, .30), (9, .45, 1.20, .42), (17, .85, 1.10, .46), (25, 1.35, .98, .46), (33, 1.95, 1.15, .40), (39, 2.5, 1.7, .02)):
        w = 2 * pi * i / 9 + f_ * .155
        p_ = A(rad * sin(w), -rad * cos(w), h + .10 * (i % 3))
        fr_.append((f_, sc if f_ < 39 else 0, tuple(p_ - c_), (0, 0, math.degrees(w - b))))
    show(K, n, *fr_)
show(K, 'fx_floor', (1, .5, (0, 0, 0), (0, 0, -40)), (12, .95, (0, 0, 0), (0, 0, 40)), (28, .85, (0, 0, 0), (0, 0, 140)), (38, 0, (0, 0, 0), (0, 0, 220)))
KC = A(-.27, -1.08, 2.0) - END
show(K, 'fx_ring', (42, .06, tuple(KC), (0, 0, 0)), (46, .42, tuple(KC), (0, 0, 0)), (52, .60, tuple(KC), (0, 0, 0)), (53, 0, tuple(KC), (0, 0, 0)))
m.play('summon', SUM, {0: BOW, 16: BOW, 28: TIP, 34: TIP, 43: SHOW, 51: SHOW, SUM: READY}, K)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', 160, 8), ('head', 18, 0), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=14, pitch=-2, zoom=1.0), ao_tint='#5a3a2a', ao=0 if '--draft' in sys.argv else .5)
